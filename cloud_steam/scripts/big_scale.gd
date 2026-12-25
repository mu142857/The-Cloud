extends Node2D
## 大秤：趴在集市牌坊上的帝国机器，把要进集市的东西一袋袋过秤，一袋也不放，路就堵死了。清掉它，集市才通。设计在 ../云/docs/砂岩星球/玩法_第一段.md 第二节。
## 数 → data/drone.json 的 scale / tap / brake（tools/drone_data.py 抄的，别手改）。law.gd 建，挂在区域底下。坐标全是镇坐标（槐树下左上角 0,0）。
##
## 它不追、不抓，22 秒一轮：一袋重，秤砣升一点；两袋重，秤砣碰到爪子，它晃一下。木闸拖着，太慢，砸不开。两个办法：
##   水嘴：把手装上、拧开，水灌满盘上的空缸，越来越重，木闸冒烟、断开，盘子砸到底。把手找卖水的：买 / 偷 / 拿一只陶罐换（桥底下有一只）。
##   闸绳：从背后那头解开。轮子当场空转、秤砣往下坠，它慌了，扔开手上的去抓那两袋（data/drone.json 的 brake.react），没有闸，秤砣直接冲上去。
## 两边最后是同一段：秤砣砸中爪子 → 爪子弹开 → 身子往西歪、顺梁滑下来 → 落地 → 眼睛闪三下灭 → 路通了。
##
## 存档只看 ji_scale_gone：有它就直接摆残骸。水嘴开了、闸绳松了，没演完就退出的，回来接着演（她走到跟前才演）。
## 残骸顶上能踩：一条平台，写在 data/maps/sand_new.json 的 sand_ji_s1 里，requires 就是 ji_scale_gone。水嘴、闸绳那两下按键塞进 area.actions，从 opens.gd 转过来叫 run()。
## 现在全是色块。换图：把 云/art/sand_town/大秤/零件/ 整个文件夹拷成 art/newlook/scale/ 再导入，零件.json 和 25 张图齐了就全部换成图（_draw_kit 起），少一张就还是色块。

const DATA := "res://data/drone.json"
const HUES := "res://data/drone_look.json"
const JAR := "res://art/newlook/areas/sand_ganji/props/掉在路上的罐.png"
const KIT := "res://art/newlook/scale/"
const FONT := preload("res://fonts/PixelFont_ui.ttf")
const NEAR := 460.0                    # 她离这么近才演「倒下来」
const QUEUE := ["两袋它都晃。", "Two sacks and it wobbles.", "Deux sacs, et elle vacille."]
const EDGE := Vector2(5992, 399)       # 袋子从哪儿抓起来、放回哪儿
const HOOK := Vector2(6036, 240)       # 小钩从肚子底下伸出来的地方
## 西岸排队、桥头、主街在它没了以前、以后各有多挤：[早上, 晌午, 下午, 傍晚]；a、b 是最西、最东站到哪
const BEFORE := {"西岸排队": {"crowd": [3, 2, 3, 3], "b": 630.0}, "桥头": {"crowd": [1, 1, 1, 1], "a": 970.0}, "西半条街": {"crowd": [2, 1, 2, 1]}}
const AFTER := {"西岸排队": {"crowd": [1, 1, 1, 1]}, "桥头": {"crowd": [3, 2, 3, 2]}, "西半条街": {"crowd": [3, 2, 4, 2]}}
const QUAKE := [[0.0, 2], [0.05, -2], [0.1, 2], [0.15, 1], [0.2, 1], [0.25, -1], [1.1, 3], [1.15, 3], [1.2, -3], [1.25, 3], [1.3, -1], [1.35, -1], [1.4, -1]]          # 倒的时候镜头上下抖：[第几秒, 几像素]
## 没事的时候眼睛 8 秒一圈：[秒, 往右看多少, 往下看多少, 睁多少]。看盘 → 扫过排队的 → 扫到桥头 → 回来 → 眨一下
const GAZE := [[0.0, -0.32, 0.95, 0.72], [1.5, -0.32, 0.95, 0.72], [2.1, -0.95, 0.42, 0.8], [3.0, -0.98, 0.3, 0.8], [3.3, -0.9, 0.46, 0.8], [3.9, -0.9, 0.46, 0.78], [5.2, 0.92, 0.4, 0.76], [6.0, 0.92, 0.4, 0.74], [6.5, -0.32, 0.95, 0.72], [7.0, -0.32, 0.95, 0.72], [7.1, -0.32, 0.95, 0.3], [7.2, -0.32, 0.95, 0.04], [7.3, -0.32, 0.95, 0.4], [7.4, -0.32, 0.95, 0.72], [8.0, -0.32, 0.95, 0.72]]
enum { WORK, FILL, SNAP, REACT, SLAM, FALL, GONE }

var law: Node
var main: Node
var area: Node2D
var all: Dictionary
var spec: Dictionary
var hue := {}
var home := Vector2.ZERO
var state := WORK
var lift := 0.0                        # 秤砣升了几像素（盘子就降几像素）
var water := 0.0                       # 缸里几成水
var acts: Array[Dictionary] = []

var _t := 0.0                          # 这一轮第几秒
var _st := 0.0
var _clock := 0.0
var _free := false                     # 木闸没了
var _spin := 0.0                       # 倒了以后车轮慢慢转
var _watched := 0.0                    # 她在跟前看了几秒
var _said := false
var _say_t := 9.0
var _look := 0.0                       # 还看她几秒
var _met := false
var _clang := 9.0                      # 「当」过去几秒
var _shook := QUAKE.size()
var _wall: StaticBody2D
var _front: Node2D
var _over: Node2D                      # 身子和坛子：盖在眼睛上面，眼皮才遮得住
var _fore: Node2D                      # 铁链：人的前面
var _kit := {}                         # 零件.json 的「件」。空的 = 图还没齐，画色块
var _pics := {}
var _seen := 9.0                       # 她走到跟前几秒了
var _bubble: Node2D
var _sent := false                     # 通了以后的样子换上没有：路人、搬过来的水缸。她走开以后才换
var _loose := -1.0                     # 木闸掉下来几秒了，-1 = 还顶着
var _held := [0, Vector2.ZERO]         # 松闸那一下手上正拿着的袋子
var _lift0 := 0.0
var _full := 0.0                       # 包满了捡不动：还说几秒

func build(l: Node) -> void:
	law = l
	main = l.main
	area = main.area
	name = "BigScale"
	home = area.book.home_at
	position = home
	all = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	spec = all.scale
	var look: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(HUES))
	for k in look["色"]: hue[k] = Color(str(look["色"][k]))
	z_index = area.chen_z - int(area.town.Z.player) + int(area.town.Z.out_prop)
	_front = Node2D.new()                                     # 眼睛一直是亮的，自己带材质，air.gd 不来染
	_front.material = CanvasItemMaterial.new()
	_front.draw.connect(_draw_eye)
	add_child(_front)
	_over = Node2D.new()
	_over.draw.connect(_draw_over)
	_fore = Node2D.new()
	_fore.draw.connect(_draw_fore)
	_fore.z_index = int(area.town.Z.player) - int(area.town.Z.out_prop) + 1
	for n in [_over, _fore]:
		n.use_parent_material = true
		add_child(n)
	_read_kit()
	_bubble = Node2D.new()
	_bubble.draw.connect(_draw_say)
	main.ui.add_child(_bubble)
	if main.flag(spec.flag):
		_gone()
		_sent = true
	else:
		_wall = StaticBody2D.new()
		_wall.collision_layer = 2
		_wall.collision_mask = 0
		var box := RectangleShape2D.new()
		var w: Array = spec.wall
		box.size = Vector2(w[2] - w[0], w[3] - w[1])
		var cs := CollisionShape2D.new()
		cs.shape = box
		cs.position = Vector2(w[0] + w[2], w[1] + w[3]) / 2.0
		_wall.add_child(cs)
		add_child(_wall)
		_free = main.flag(all.brake.flag)
		if _free: _loose = 9.0
		if main.flag(all.tap.flag): _go(FILL)                 # 已经在灌了，闸绳不用再解
		else: _act(all.tap.flag, "装上拧开", Vector2(all.tap.roof.xy[0], all.tap.roof.xy[1]), "tap")
		if not _free and state == WORK: _act(all.brake.flag, "解开闸绳", Vector2(all.brake.xy[0], all.brake.xy[1]), "brake")
	_people(AFTER if state == GONE else BEFORE)
	stock()

func _exit_tree() -> void:
	if is_instance_valid(_bubble): _bubble.queue_free()

func _act(flag: String, kind: String, at: Vector2, run_: String) -> void:
	acts.append({"at": "", "pos": home + at, "flag": flag, "kind": kind, "other": Vector2(INF, INF), "run": run_, "pic": {}, "pic_at": Vector2.ZERO, "by": self})
	area.actions.append(acts[-1])

func _let_loose() -> void:
	_free = true
	if _loose < 0.0: _loose = 0.0

func _drop_acts() -> void:
	for a in acts: area.actions.erase(a)
	acts.clear()

func _go(s: int) -> void:
	state = s
	_st = 0.0

func _people(how: Dictionary) -> void:
	for c in area.crowds:
		c.over = how
		c.reset()

# ================================================================ 她能做的
## opens.gd 问：现在差什么。空的就是能按，不空就把这个词显示出来
func why_not(a: Dictionary) -> String:
	return "need_handle" if a.run == "tap" and law.eco.count(all.tap.item) < 1 else ""

func run(what: String) -> bool:
	if state != WORK: return false
	if what == "tap":
		if not law.eco.drop(all.tap.item, 1, true).ok: return false
		law.sfx("screw_dish")
		_go(FILL)
	else:
		law.sfx("rope_throw")
		_held = _bag()
		_lift0 = lift
		_let_loose()
		_go(REACT)
	main.open_up(all[what].flag)
	_drop_acts()                                          # 一头动了手，另一头就不再问，免得按了没反应
	stock()
	return true

## 卖水的摊上有什么。大秤还在、她没有把手、水嘴也没装上：他那儿总有一只，不会卡死
func stock() -> void:
	var box: Dictionary = law.eco.has(all.tap.seller.id).stock
	var item: String = all.tap.item
	if state == GONE:
		box.erase(item)
		if not box.has("clean_water"): box["clean_water"] = 3
	elif main.flag(all.tap.flag) or law.eco.count(item) > 0: box.erase(item)
	else: box[item] = 1

func stall() -> Dictionary:
	var q: Dictionary = all.tap.seller
	var o: Vector2 = main.people.corner(q.area)
	return {"id": "%s/%s" % [q.area, q.id], "owner": str(q.id), "at": o.x + q.at, "y": o.y + q.y, "stand": o.x + q.stand, "bag": o + Vector2(q.bag[0], q.bag[1])}

## 卖水的开口说哪一句（data/stall_talk.json 里的名字）
func greeting() -> String:
	return "free" if state == GONE else "hello" if law.eco.has(all.tap.seller.id).stock.has(all.tap.item) else "empty"

# ---- 桥底下那只罐子
func _jar_at() -> Vector2:
	return home + Vector2(all.tap.jar.xy[0], all.tap.jar.xy[1])

func _jar_here() -> bool:
	return state != GONE and not main.memory.get("bridge_jar", false)

func near_jar() -> bool:
	var f: Vector2 = main.player.feet()
	return _jar_here() and absf(f.x - _jar_at().x) < 16.0 and absf(f.y - _jar_at().y) < 12.0

func take_jar() -> void:
	if law.eco.find(all.tap.jar.item).ok:
		main.memory["bridge_jar"] = true
		law.sfx("pickup")
	else: _full = 2.0

# ================================================================ 每帧
func _physics_process(dt: float) -> void:
	_clock += dt
	_st += dt
	_clang += dt
	_say_t += dt
	_full = maxf(_full - dt, 0.0)
	if _loose >= 0.0: _loose += dt
	var p: Vector2 = main.player.feet() - home
	var gap := absf(p.x - float(spec.at))
	var here: bool = gap < NEAR and p.y > 100.0 and p.y < 520.0
	# 拿走又弄丢了，走远再回来还有一只
	if main.memory.get("bridge_jar", false) and absf(p.x - float(all.tap.jar.xy[0])) > 700.0 and law.eco.count(all.tap.jar.item) < 1 and law.eco.count(all.tap.item) < 1: main.memory["bridge_jar"] = false
	if state == GONE:
		if _st > 3.0: _spin += dt * 0.35 * smoothstep(3.0, 6.0, _st)
		if not _sent and gap > 900.0:
			_sent = true
			_people(AFTER)
		return
	stock()
	# 她走到跟前：看她一眼，又看回秤盘
	if gap < 170.0 and here and not _met:
		_met = true
		_look = 2.0
		_seen = 0.0
	elif gap > 280.0: _met = false
	_look = maxf(_look - dt, 0.0)
	if not _kit.is_empty() and state < FALL and _seen < 0.5 and _seen + dt >= 0.5: law.sfx("tools_clink")          # 链子抖起来
	_seen += dt
	match state:
		WORK: _work(dt, here)
		FILL:
			if not here and water <= 0.0:                     # 读档回来的：等她走近
				_st = 0.0
				return
			water = clampf((_st - 0.6) / float(spec.fill.sec), 0.0, 1.0)
			if not _calm(): _t += dt
			lift = maxf(_idle(_t), float(spec.fill.to) * water)
			if water >= 1.0 and here: _go(SNAP)                 # 拧开就跑掉的：水满着，等她回来看得见了再断
		SNAP:
			if _st >= float(spec.fill.snap):
				_let_loose()
				law.sfx("wood_knock")
				_lift0 = lift
				_go(SLAM)
		REACT:
			if not here: _st = minf(_st, 2.5)                 # 同上：两袋举在半空，等她
			_react(dt)
		SLAM:
			var k := minf(_st / float(spec.fill.slam), 1.0)
			lift = lerpf(_lift0, float(spec.travel), k * k)
			if k >= 1.0: _hit()
		FALL:
			while _shook < QUAKE.size() and _st >= QUAKE[_shook][0]:
				main.cam_pos.y += float(QUAKE[_shook][1])
				_shook += 1
			if _st >= float(spec.fall[-1].t): _down()

## 过秤，一轮一轮
func _work(dt: float, here: bool) -> void:
	var was := _t
	_t += dt
	if _free:                                      # 闸松了没演完就退出的：回来等她走近，直接去抓那两袋
		lift = 0.0
		_t = 7.0
		if here:
			_held = [0, Vector2.ZERO]
			_go(REACT)
			_st = 0.8
		return
	if was < 13.0 and _t >= 13.0:
		_clang = 0.0
		if here: law.sfx("tools_clink")
	_t = fposmod(_t, float(spec.idle[-1].t))
	lift = _idle(_t)
	if here and absf(main.player.position.x - home.x - float(spec.at)) < 300.0: _watched += dt
	if not _said and _watched > 22.0 and _t > 14.6 and _t < 15.6:
		_said = true
		_say_t = 0.0

## 闸绳一松：0 秤砣坠一截、轮子空转半圈 → 0.3 身子一抖，瞪着轮子 → 0.8 扔开手上的，去抓那两袋 → 2.6 砸在盘上
func _react(dt: float) -> void:
	var was := _st - dt
	var on: Array = all.brake.react
	var sag := -8.0 * (1.0 - exp(-_st * 14.0) * cos(_st * 26.0))
	lift = lerpf(_lift0, sag, smoothstep(0.0, 0.2, _st)) if _st < float(on[2].t) else lerpf(-8.0, 0.0, smoothstep(float(on[2].t), 2.0, _st))
	if was < 0.12 and _st >= 0.12: law.sfx("tools_clink")
	if was < float(on[1].t) and _st >= float(on[1].t): _clang = 0.0
	if _st >= float(on[3].t):
		_lift0 = lift
		_go(SLAM)

## 手上没有袋子的那两截
func _calm() -> bool:
	return _t >= 6.0 and _t < 9.0 or _t >= 16.0

## 这一轮第 t 秒秤砣升多少
func _idle(t: float) -> float:
	var a := 0.0
	var steps: Array = spec.idle
	for i in steps.size():
		if t < float(steps[i].t): break
		a = lerpf(a, float(steps[i].get("travel", 0.0)), smoothstep(0.0, 1.0, (t - float(steps[i].t)) / float(steps[i].get("in", 0.2))))
	return a

func _hit() -> void:
	lift = float(spec.travel)
	_clang = 0.0
	_shook = 0
	law.sfx("tools_clink")
	_drop_acts()
	_go(FALL)
	for c in area.crowds: if c.has_method("leave"): c.leave("西岸排队", "西半条街", float(spec.fall[-1].t))          # 堵着的人往集市里走

func _down() -> void:
	main.open_up(spec.flag)
	_gone()
	stock()

func _gone() -> void:
	if state != FALL: _st = 9.0                # 读档进来的：早就倒好了。刚倒的接着往下数，土还没落完
	state = GONE
	lift = float(spec.travel)
	_loose = 9.0
	_drop_acts()
	if _wall: _wall.queue_free()
	_wall = null

## 镜头该抬几像素：走近了慢慢抬，倒了以后放平。她在水窖那一层的时候不抬
func look_up() -> float:
	if state == GONE: return 0.0
	var d: Vector2 = main.player.position - home - Vector2(float(spec.at), 396)
	return 25.0 * (1.0 - smoothstep(170.0, 400.0, absf(d.x))) * (1.0 - smoothstep(120.0, 220.0, absf(d.y)))

func hints() -> PackedStringArray:
	return PackedStringArray([main.word("bag_full" if _full > 0.0 else "hint_pick")]) if near_jar() else PackedStringArray()

# ================================================================ 画：图没齐的时候用的色块，换图在最底下
func _process(_dt: float) -> void:
	var mid: float = area.origin.x + 240.0 - home.x
	visible = absf(mid - float(spec.at)) < 560.0 or absf(mid - float(all.tap.jar.xy[0])) < 300.0
	if visible:
		queue_redraw()
		for n in [_front, _over, _fore]: n.queue_redraw()
	if not _kit.is_empty(): _hide_arch()
	_bubble.queue_redraw()

func _r(x: float, y: float, w: float, h: float, c: String) -> void:
	draw_rect(Rect2(roundf(x), roundf(y), w, h), hue[c])

## 身子现在 [挪到哪, 歪几度, 压扁几成]
func _pose() -> Array:
	var at := Vector2(float(spec.at), 202)
	if state < FALL:
		var jolt := 0.0
		if _clang < 0.9: jolt = -0.05 * exp(-_clang * 5.0) * cos(_clang * 22.0)
		return [at, jolt, 1.0]
	var floor_ := float(spec.wreck.y)
	if _st < 0.1: return [at, 0.0, 1.0]
	if _st < 0.6: return [at + Vector2(-6, 2) * smoothstep(0.1, 0.6, _st), -0.21 * smoothstep(0.1, 0.6, _st), 1.0]
	var k := clampf((_st - 0.6) / 0.5, 0.0, 1.0)
	var flat := lerpf(1.0, 0.55, smoothstep(1.1, 1.24, _st))
	var hop := -6.0 * sin((_st - 1.1) / 0.25 * PI) if _st > 1.1 and _st < 1.35 else 0.0
	return [Vector2(lerpf(at.x - 6.0, float(spec.wreck.x), k), lerpf(at.y + 2.0, floor_ - 42.0 * flat, k * k) + hop), lerpf(-0.21, 0.0, k * k), flat]

## 松开的东西掉多远了：从 t0 秒起自由落体，最多掉 most
func _drop(t0: float, most: float) -> float:
	return minf(330.0 * pow(maxf(_st - t0, 0.0), 2.0), most) if state >= FALL else 0.0

func _draw() -> void:
	if _jar_here():
		var t: Texture2D = load(JAR)
		draw_texture(t, Vector2(all.tap.jar.xy[0], all.tap.jar.xy[1]) - Vector2(floorf(t.get_width() / 2.0), t.get_height() - 1))
	if not _kit.is_empty():
		_draw_kit()
		return
	_draw_trough()
	if state >= FALL: for i in 4: _r(6016 + i * 9, 243, 2, 9, "深")               # 梁上四道爪印
	_draw_legs()
	_draw_wheel(_spin + lift / float(spec.wheel_r) + (PI * smoothstep(0.0, 0.5, _st) if state == REACT else 0.0))
	_draw_pan()
	_draw_claw()
	var q := _pose()
	draw_set_transform(q[0], q[1])
	_dome(q[2])
	draw_set_transform(Vector2.ZERO)
	if state < SLAM: _draw_hook()
	if state >= FALL and _st < 3.0: _draw_dust()
	_draw_moved()

## 通了以后，卖水的把缸搬过来，傍晚顶上晒着碗
func _draw_moved() -> void:
	if state == GONE and _sent:
		_r(5884, 371, 22, 28, "锈亮")                              # 卖水的把缸搬过来了
		_r(5882, 367, 26, 5, "锈")
		if main.part == "evening": for i in 7: _r(5936 + i * 14, 347, 9, 4, "沙亮" if i % 2 else "锈亮")      # 傍晚顶上晒着碗

## 两条腿：倒的时候先弯，再折下去，最后两截压在身子底下露出头
func _draw_legs() -> void:
	var bend := 10.0 * smoothstep(0.1, 0.6, _st) if state >= FALL else 0.0
	var k := pow(clampf((_st - 0.6) / 0.5, 0.0, 1.0), 2.0) if state >= FALL else 0.0
	for q in [[5972.0, 5910.0, 390.0], [6114.0, 6034.0, 386.0]]:
		var x := lerpf(q[0] - bend, q[1], k)
		var top := lerpf(232.0, q[2], k)
		var w := roundf(lerpf(16.0, 26.0, k))
		var mid := lerpf(292.0, 397.0, k)
		_r(x, top, w, mid - top, "面")
		_r(x + bend * 0.5 * (1.0 - k), mid, w - 2.0, 399.0 - mid, "中")
		_r(x, top, 3, 399.0 - top, "边")
		_r(x - 3, 394, w + 6.0, 6, "面")
	for i in 5:                                               # 垂到地上的铁链，看得出过不去；倒了就一节节堆在地上
		var x := 5996.0 + i * 24.0
		if absf(x - float(spec.pan.x)) < 34.0 or absf(x - float(spec.weight.x)) < 14.0: continue
		for y in range(246, 396, 5):
			var down := _drop(0.1 + i * 0.05, 395.0 - y)
			var heap := 1.0 if down >= 395.0 - y and state >= FALL else 0.0
			_r(x + (1.0 if y % 2 else 0.0) + roundf(sin(_clock * 0.8 + i) * (y - 246) / 90.0) * (1.0 - heap) + heap * (y % 17 - 8), y + down - heap * (y % 3), 2, 4 - 2 * heap, "深" if y % 2 else "边")

func _draw_wheel(turn: float) -> void:
	var c := Vector2(spec.wheel[0], spec.wheel[1])
	var r := float(spec.wheel_r)
	draw_arc(c, r - 1.5, 0, TAU, 40, hue["锈"], 4.0)
	draw_arc(c, r, 0, TAU, 40, hue["锈亮"], 1.0)
	for i in 4: draw_line(c - Vector2.from_angle(turn + i * PI / 4.0) * (r - 3.0), c + Vector2.from_angle(turn + i * PI / 4.0) * (r - 3.0), hue["锈"], 2.0)
	_r(c.x - 3, c.y - 3, 6, 6, "深")
	_r(c.x - 1, float(spec.beam_y), 2, c.y - float(spec.beam_y), "深")
	var fell := minf(330.0 * _loose * _loose, 396.0) if _loose >= 0.0 else 0.0          # 木闸：顶着轮子西边，绳子拉到东边柱子的桩上。松了就掉在地上
	_r(c.x - r - 9, minf(c.y - 12 + fell, 373.0), 7, 26, "锈亮")
	var cleat := Vector2(all.brake.cleat[0], all.brake.cleat[1])
	var rope := PackedVector2Array()
	for p: Vector2 in [c + Vector2(-r - 6, 13), c + Vector2(0, r + 12), cleat + Vector2(-40, -6), cleat]: rope.append(Vector2(p.x, minf(p.y + fell, 398.0)))
	draw_polyline(rope, hue["钉"], 1.0)
	_r(cleat.x - 2, cleat.y - 3, 4, 7, "边亮")
	_draw_smoke(c, r)

func _draw_smoke(c: Vector2, r: float) -> void:
	if lift > 20.0 and _loose < 0.0:                       # 冒烟
		for i in 9:
			var a := fposmod(_clock * 0.9 + i / 9.0, 1.0)
			draw_rect(Rect2(roundf(c.x - r - 6 + sin(a * 5.0 + i) * 4.0 * a), roundf(c.y - 10 - 34.0 * a), 2.0 + floorf(a * 4.0), 2.0 + floorf(a * 3.0)), Color(hue["沙亮"], (1.0 - a) * 0.55 * smoothstep(20.0, 34.0, lift)))

## 秤盘、绳、秤砣、盘上的缸和袋子。爪子一弹开绳子就松了，全掉在地上，一直留着
func _draw_pan() -> void:
	var px := float(spec.pan.x)
	var py := roundf(float(spec.pan.y) + lift)
	py += _drop(0.1, 392.0 - py)
	var wx := float(spec.weight.x)
	var wy := roundf(float(spec.weight.top) - lift)
	wy += _drop(0.12, 371.0 - wy)
	var y0 := float(spec.wheel[1])
	var r := float(spec.wheel_r)
	var slack := _drop(0.1, 104.0)                             # 绳子从轮子上滑下来，堆在盘子和秤砣上
	draw_line(Vector2(px, y0 + slack), Vector2(px, maxf(py - 30, y0 + slack)), hue["钉"], 1.0)
	for s in [-1.0, 1.0]: draw_line(Vector2(px, minf(py - 30 + slack, py)), Vector2(px + s * 26.0, py), hue["钉"], 1.0)
	draw_line(Vector2(px + r * 2.0, minf(y0 + slack, wy)), Vector2(wx, wy), hue["钉"], 1.0)
	_r(px - 28, py, 56, 3, "边亮")
	_r(px - 26, py + 3, 52, 4, "面")
	_r(wx - 11, wy, 22, 28, "中")
	_r(wx - 11, wy, 22, 3, "边亮")
	_r(wx - 11, wy, 3, 28, "边")
	if state < FALL:                                         # 过桥的水缸
		_r(px - 26, py - 28, 22, 28, "锈亮")
		_r(px - 28, py - 32, 26, 5, "锈")
		_r(px - 24, py - 28, 3, 26, "边亮")
		if water > 0.0: draw_rect(Rect2(px - 26, roundf(py - 31.0), 22, 2), Color("e9b98a", water))
	else:                                                     # 砸碎了：几块陶片散开
		for i in 6: _r(px - 26 + i * 5 + minf(_st, 0.3) * (i - 2.5) * 40.0, minf(py - 4 - (i % 3) * 5.0 * maxf(1.0 - _st * 2.0, 0.0), 395.0), 5, 4, "锈亮")
	_draw_sacks()

## 砸到底那一下，盘上的两袋一前一后滑出盘沿，往东滚两圈停在地上。她走开以后跟碎坛子一起收走
func _draw_slid() -> void:
	if state < FALL or _sent or main.flag(all.tap.flag): return
	var edge: float = float(spec.pan.x) + float(spec.pan.w) / 2.0
	var top: float = float(spec.pan.y) + float(spec.travel)
	for q: Array in [[0.0, 23.0, 3.0, 6118.0], [0.14, 14.0, 0.0, 6096.0]]:         # [第几秒动, 原来离盘心多远, 垫高几像素, 停在哪]
		var t: float = maxf(_st - float(q[0]), 0.0)
		var from: float = float(spec.pan.x) + float(q[1])
		var x: float = lerpf(from, float(q[3]), 1.0 - pow(1.0 - minf(t / 1.1, 1.0), 2.4))
		var over: float = smoothstep(edge - 4.0, edge + 8.0, x)                      # 出了盘沿才往下掉
		var y: float = lerpf(top - float(q[2]), 401.0, over * over) - 5.0 * absf(sin(clampf((x - edge - 8.0) / 22.0, 0.0, 1.0) * PI))
		var k: float = (1.0 - pow(1.0 - minf(floorf(t * 10.0) / 11.0, 1.0), 2.4)) * TAU     # 位置是平滑的，样子十分之一秒一换
		draw_set_transform(Vector2(roundf(x - 1.0), roundf(y - 9.0)), k)
		_sack(Vector2(1, 9), 1)
	draw_set_transform(Vector2.ZERO)

func _draw_sacks() -> void:
	_draw_slid()
	if state == REACT and _held[0] > 0:                        # 扔开的那一袋
		if _st < 0.8: _sack(_held[1], _held[0])
		else:
			var k := minf((_st - 0.8) / 0.45, 1.0)
			_sack((_held[1] as Vector2).lerp(EDGE + Vector2(-26, 0), k) - Vector2(0, 14.0 * sin(k * PI)), _held[0])
	var b := _bag()
	if b[0] > 0: _sack(b[1], b[0])

func _sack(at: Vector2, n: int) -> void:
	for i in n:
		_r(at.x - 11 + i * 9, at.y - 17 - i * 3, 20, 17, "沙暗")
		_r(at.x - 11 + i * 9, at.y - 17 - i * 3, 20, 2, "沙亮")
		_r(at.x - 3 + i * 9, at.y - 21 - i * 3, 5, 4, "锈")

## 袋子在哪：[几袋, 袋底]。0 = 没有
func _bag() -> Array:
	var on := Vector2(float(spec.pan.x) + 14.0, float(spec.pan.y) + lift)
	if state >= FALL: return [0, on]                            # 滑下去了，见 _draw_slid()
	if state == SLAM: return [0 if water > 0.0 or main.flag(all.tap.flag) else 2, on]
	if state == SNAP: return [0, on]
	if state == REACT: return [0, on] if _st < 0.8 else [2, _carry((_st - 0.8) / 1.8, on)]
	for q in [[0.0, 2.0, 4.5, 6.0, 1], [9.0, 11.0, 14.5, 16.0, 2]]:
		if _t < q[0] or _t >= q[3]: continue
		if _t < q[1]: return [q[4], _carry((_t - q[0]) / (q[1] - q[0]), on)]
		if _t < q[2]: return [q[4], on]
		return [q[4], _carry(1.0 - (_t - q[2]) / (q[3] - q[2]), on)]
	return [0, on]

## 从地上提起来、挪过去、放到盘上
func _carry(k: float, on: Vector2) -> Vector2:
	var top := 322.0
	if k < 0.3: return EDGE
	if k < 0.6: return EDGE.lerp(Vector2(EDGE.x, top), smoothstep(0.3, 0.6, k))
	if k < 0.85: return Vector2(lerpf(EDGE.x, on.x, smoothstep(0.6, 0.85, k)), top)
	return Vector2(on.x, lerpf(top, on.y, smoothstep(0.85, 1.0, k)))

func _draw_hook() -> void:
	var b := _bag()
	if state == REACT and _st < 0.8: b = _held
	var to := HOOK + Vector2(0, 26)
	if b[0] > 0:
		var grab: Vector2 = b[1] + Vector2(0, -20)
		var k := 1.0
		if state == REACT: k = smoothstep(0.8, 1.25, _st) if _st >= 0.8 else 1.0
		elif _t < 2.0: k = smoothstep(0.0, 0.55, _t)
		elif _t >= 2.0 and _t < 4.5: k = 1.0 - 0.65 * smoothstep(2.0, 2.4, _t) * (1.0 - smoothstep(4.1, 4.5, _t))
		elif _t >= 5.5 and _t < 6.0: k = 1.0 - smoothstep(5.6, 6.0, _t)
		elif _t >= 9.0 and _t < 11.0: k = smoothstep(9.0, 9.55, _t)
		elif _t >= 11.0 and _t < 14.5: k = 1.0 - 0.65 * smoothstep(11.0, 11.4, _t) * (1.0 - smoothstep(14.1, 14.5, _t))
		elif _t >= 15.5: k = 1.0 - smoothstep(15.6, 16.0, _t)
		to = to.lerp(grab, k)
	var knee := Vector2((HOOK.x + to.x) / 2.0 + 10.0, (HOOK.y + to.y) / 2.0)
	draw_polyline(PackedVector2Array([HOOK, knee, to]), hue["面"], 4.0)
	draw_polyline(PackedVector2Array([HOOK + Vector2(-1, 0), knee + Vector2(-1, -1), to + Vector2(-1, 0)]), hue["边"], 1.0)
	_r(to.x - 6, to.y - 2, 12, 3, "深")
	_r(to.x - 6, to.y, 2, 6, "深")
	_r(to.x + 4, to.y, 2, 6, "深")

## 扣着轮轴的爪子：「当」一下松 2 像素又扣紧；最后弹开，断在地上
func _draw_claw() -> void:
	var c := Vector2(spec.claw[0], spec.claw[1])
	var slip := 2.0 if _clang < 0.18 and state < FALL else 0.0
	var root := Vector2(c.x + 4, 236)
	if state >= FALL:
		c += Vector2(20, -26) * smoothstep(0.1, 0.22, _st)
		var down := _drop(0.3, 395.0 - c.y)
		c.y += down
		root = Vector2(c.x + 4.0 + 14.0 * smoothstep(0.3, 0.7, _st), minf(236.0 + down * 1.3, 394.0))
	draw_polyline(PackedVector2Array([root, Vector2(c.x + 8, lerpf(root.y, c.y, 0.55)), c + Vector2(slip, -2)]), hue["面"], 6.0)
	_r(c.x - 8 + slip, c.y - 4, 12, 4, "边亮")
	_r(c.x - 8 + slip, c.y - 2, 3, 6, "面")

## 倒扣的大锅。squash = 压扁几成（残骸）
func _dome(squash: float) -> void:
	for j in 84:
		var y := -42 + j
		if squash < 1.0 and j % 9 >= int(9.0 * squash + 0.5): continue
		var u := j / 83.0
		var w := 75.0 * (sqrt(1.0 - pow(1.0 - minf(u / 0.72, 1.0), 2.0)) if u < 0.72 else 1.0 - 0.3 * pow((u - 0.72) / 0.28, 2.0))
		var at := roundf(y * squash)
		_r(-w, at, w * 2.0, 1, "面" if u < 0.55 else "中" if u < 0.8 else "深")
		_r(-w, at, 3, 1, "边亮" if u < 0.4 else "边")
		_r(w - 3, at, 3, 1, "边" if u < 0.5 else "深")
	_r(-24, roundf(-42 * squash), 48, 1, "边亮")
	for x in range(-66, 70, 12): _r(x, roundf(18 * squash), 2, 2, "钉")
	_r(24, roundf(-24 * squash), 24, 11, "锈")
	_r(24, roundf(-24 * squash), 24, 1, "锈亮")
	draw_circle(Vector2(0, roundf(8 * squash)), 19 * squash + 1.0, hue["深"])          # 眼窝，灯灭了露出来的就是它
	draw_circle(Vector2(0, roundf(8 * squash)), 15 * squash, hue["中"])

func _draw_eye() -> void:
	if not _kit.is_empty():
		_kit_eye()
		return
	var glow := 1.0
	var q := _pose()
	if state == GONE: return
	if state == FALL and _st > 1.3: glow = 1.0 if _st < 1.9 and fmod(_st - 1.3, 0.2) < 0.1 else 0.0
	if glow <= 0.0: return
	_front.draw_set_transform(q[0] + Vector2(0, 8.0 * q[2]).rotated(q[1]), q[1], Vector2(1, 1) * lerpf(1.0, 0.75, (1.0 - q[2]) / 0.45))
	_front.draw_circle(Vector2.ZERO, 19, hue["深"])
	_front.draw_circle(Vector2.ZERO, 17, hue["圈"])
	_front.draw_circle(Vector2.ZERO, 14, hue["眼暗"])
	var scared := smoothstep(0.3, 0.4, _st) if state == REACT else 1.0 if state == SLAM or state == FALL else 0.0          # 瞪大了
	_front.draw_circle(Vector2.ZERO, 12.0 + 2.0 * scared, hue["眼"])
	var see := Vector2(float(spec.pan.x), float(spec.pan.y) + lift)
	if state == REACT and _st > 0.3 and _st < 1.1: see = Vector2(spec.wheel[0], spec.wheel[1])
	elif _look > 0.0 and state < REACT: see = main.player.position - home - Vector2(0, 24)
	var d: Vector2 = (see - (q[0] as Vector2)).normalized() * 6.0
	_front.draw_circle(d.round(), 5.0 - 1.5 * scared, hue["瞳"])
	_front.draw_rect(Rect2(d.round() + Vector2(1, -3), Vector2(2, 2)), hue["亮"])

## 屋顶水嘴、陶水槽、水
func _draw_trough() -> void:
	var a := Vector2(all.tap.trough[0][0], all.tap.trough[0][1])
	var b := Vector2(all.tap.trough[1][0], all.tap.trough[1][1])
	_draw_spout()
	if state >= FALL and _st > 0.75:                            # 倒下来砸断了半截，断的那截掉在地上
		var cut := a.lerp(b, 0.45)
		var down := _drop(0.75, 94.0)
		var tail := Vector2(b.x, minf(b.y + down * 1.1, 397.0))
		draw_line(cut + Vector2(0, down), tail, hue["锈"], 5.0)
		b = cut
	draw_line(a + Vector2(0, 2), b + Vector2(0, 2), hue["锈"], 5.0)
	draw_line(a, b, hue["锈亮"], 1.0)
	_draw_water(a, b)

## 水铺屋檐上的立管和嘴
func _draw_spout() -> void:
	var roof := Vector2(all.tap.roof.xy[0], all.tap.roof.xy[1])
	_r(roof.x + 2, roof.y - 20, 4, 21, "锈")                   # 立管和嘴
	_r(roof.x + 4, roof.y - 20, 9, 4, "锈亮")
	_r(roof.x + 10, roof.y - 16, 3, 5, "锈")
	if main.flag(all.tap.flag): _r(roof.x + 1, roof.y - 25, 8, 3, "边亮")

func _draw_water(a: Vector2, b: Vector2) -> void:
	if state != FILL: return
	var roof := Vector2(all.tap.roof.xy[0], all.tap.roof.xy[1])
	var run_ := clampf(_st / 0.6, 0.0, 1.0)
	_r(roof.x + 11, roof.y - 11, 2, minf(_st * 90.0, 14.0), "亮")
	draw_line(a + Vector2(0, -1), a.lerp(b, run_) + Vector2(0, -1), Color("f2d8b4"), 2.0)
	if run_ >= 1.0:
		var top := float(spec.pan.y) + lift - 30.0
		for i in 3: draw_line(b + Vector2(i, 0), Vector2(b.x + 1 + i, top), Color("f2d8b4" if i % 2 == int(_clock * 10.0) % 2 else "d9a878"), 1.0)

func _draw_dust() -> void:
	if _st > 0.0 and _st < 0.5:                                  # 砸中：火星
		for i in 12:
			var v := Vector2.from_angle(-PI * (i + 0.5) / 12.0) * (60.0 + 50.0 * fposmod(i * 0.618, 1.0))
			draw_rect(Rect2((Vector2(spec.claw[0], spec.claw[1]) + v * _st + Vector2(0, 160.0 * _st * _st)).round(), Vector2(1, 2)), hue["眼"])
	var t := _st - 1.1
	if t <= 0.0: return
	for i in 40:                                                # 落地：一圈土往两边滚
		var s := fposmod(i * 0.618, 1.0)
		var side := -1.0 if i % 2 else 1.0
		var x := float(spec.wreck.x) + side * (40.0 + (30.0 + 70.0 * s) * (1.0 - exp(-t * 3.0)))
		var y := float(spec.wreck.y) - (6.0 + 26.0 * fposmod(i * 0.377, 1.0)) * (1.0 - exp(-t * 4.0))
		var big := 3.0 + 6.0 * minf(t * 2.0, 1.0) * s
		draw_rect(Rect2(roundf(x - big / 2.0), roundf(y - big / 2.0), roundf(big), roundf(big)), Color(hue["沙亮" if i % 3 else "沙暗"], clampf(1.2 - t, 0.0, 1.0) * 0.7))

# ---- 排队的说一句
func _draw_say() -> void:
	if _say_t > 3.0 or _say_t < 0.0: return
	var a := minf(minf(_say_t * 5.0, (3.0 - _say_t) * 3.0), 1.0)
	var s: String = QUEUE[main.lang]
	var x := 5905.0
	for c in area.crowds:
		for p in c.people:
			var at: float = c.at.x + p.x0 - home.x
			if p.x0 == p.x1 and at > 5700.0 and at < 5956.0 and absf(at - 5905.0) < absf(x - 5905.0) + 60.0: x = at
	var head: Vector2 = (home + Vector2(x, 336) - main.cam_pos).round()
	var w := FONT.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x + 14.0
	var r := Rect2(clampf(roundf(head.x - w / 2.0), 6.0, 474.0 - w), head.y - 22.0, w, 18)
	_bubble.draw_rect(r, Color(Color8(25, 24, 40), 0.88 * a))
	_bubble.draw_rect(r.grow(-0.5), Color(Color8(246, 227, 199), 0.27 * a), false, 1.0)
	_bubble.draw_string(FONT, r.position + Vector2(7, 2 + FONT.get_ascent(12)), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Color(Color8(246, 227, 199), a))

# ================================================================ 换成图：零件.json 的 at 就是镇坐标，和这里一样
## 从后到前：牌坊 → 槽绳 → 小钩 → 腿 → 桩、闸绳 → 水槽 → 车轮 → 秤砣、秤绳 → 吊架、木闸 → 缸、秤盘 → 爪 → 烟 →（_front）眼 →（_over）身、坛子 → 人 →（_fore）铁链
func _read_kit() -> void:
	if not FileAccess.file_exists(KIT + "零件.json"): return
	var book: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(KIT + "零件.json"))["件"]
	for k in book:
		if not ResourceLoader.exists(KIT + str(book[k]["图"])): return
	for k in book: _pics[k] = load(KIT + str(book[k]["图"]))
	_kit = book

## 零件 what 的第 i 格，挪开 off
func _put(on: CanvasItem, what: String, i := 0, off := Vector2.ZERO) -> void:
	var q: Dictionary = _kit[what]
	var cell := Vector2(q["格"][0], q["格"][1])
	var cols := int(q["列"])
	i = clampi(i, 0, int(q["几格"]) - 1)
	on.draw_texture_rect_region(_pics[what], Rect2((Vector2(q.at[0], q.at[1]) + off).round(), cell), Rect2(Vector2(i % cols, i / cols) * cell, cell))

## 一串数里离 v 最近的是第几个
func _near(list: Array, v: float) -> int:
	var best := 0
	for i in list.size(): if absf(float(list[i]) - v) < absf(float(list[best]) - v): best = i
	return best

## 倒到第几格，最后一格一直留着（读档进来 _st 从 9 起，直接是最后一格）。一格多少毫秒写在 零件.json 里
func _fall_i() -> int:
	var q: Dictionary = _kit["倒_后"]
	return mini(int(_st * 1000.0 / float(q["毫秒"])), int(q["几格"]) - 1)

## 喘气往下沉几像素：4 秒一口，沉的那一截挂着的东西一起沉。秤砣升到一半以上梁再弯一点
func _sag() -> int:
	return (1 if cos(TAU * _clock / 4.0) < 0.0 else 0) + (1 if lift > float(spec.travel) / 2.0 else 0)

## 她走近以后链子抖到第几格，-1 = 没在抖
func _rattle() -> int:
	var i := int((_seen - 0.5) * 1000.0 / float(_kit["铁链_抖"]["毫秒"]))
	return i if _seen >= 0.5 and i < int(_kit["铁链_抖"]["几格"]) and state < FALL else -1

func _wheel_i(turn: float) -> int:
	return posmod(roundi(turn / TAU * float(_kit["车轮"]["几格"])), int(_kit["车轮"]["几格"]))

func _draw_kit() -> void:
	_draw_spout()
	if state >= FALL:
		var i := _fall_i()
		var now: Dictionary = _kit["倒_后"]["逐格"][i]
		var arch := "牌坊_爪印" if now["爪印"] else "牌坊_压弯"
		var hung := Vector2(0, float(now["轮和吊架往下"]))
		_put(self, arch, _near(_kit[arch]["弯"], float(now["弯"])))
		_put(self, "吊架", 0, hung)
		_put(self, "车轮", _wheel_i(_spin + float(spec.travel) / float(spec.wheel_r)), hung)
		if _sent: _wreck_swept(i)
		else: _put(self, "倒_后", i)
		_draw_slid()
		_draw_moved()
		return
	var sag := Vector2(0, _sag())
	var r := _rattle()
	_put(self, "牌坊_压弯", _near(_kit["牌坊_压弯"]["弯"], 5.0 + sag.y))
	_put(self, "槽绳")
	if _bag()[0] < 1 and not (state == REACT and _st < 0.8): _put(self, "小钩", 0, sag)
	_put(self, "腿_西", 0, Vector2(-float(_kit["铁链_抖"]["腿往西拽"][r]) if r >= 0 else 0.0, 0))
	_put(self, "腿_东")
	_put(self, "桩")
	var c := Vector2(spec.wheel[0], spec.wheel[1])
	var fell := minf(330.0 * _loose * _loose, 396.0) if _loose >= 0.0 else 0.0
	if _loose < 0.0: _put(self, "闸绳")
	else:                                                      # 解开了，掉在地上
		var rope := PackedVector2Array()
		for p: Vector2 in [Vector2(6028, 304), Vector2(6090, 334), Vector2(6146, 350)]: rope.append(Vector2(p.x, minf(p.y + fell, 398.0)))
		draw_polyline(rope, hue["钉"], 1.0)
	_put(self, "水槽")
	_put(self, "车轮", _wheel_i(lift / float(spec.wheel_r) + (PI * smoothstep(0.0, 0.5, _st) if state == REACT else 0.0)), sag)
	var up := roundf(lift)
	var turn: Array = _kit["秤砣"]["扭"]
	_put(self, "秤砣", _near(turn, 0.16 * sin(TAU * _clock / 8.0)), sag + Vector2(0, -up))
	_ropes(sag, up)
	_put(self, "吊架", 0, sag)
	_put(self, "木闸", 0, Vector2(0, minf(fell, 92.0)) if _loose >= 0.0 else sag)
	_draw_smoke(c, float(spec.wheel_r))
	var pan := sag + Vector2(0, up)
	_put(self, "盘上的缸", 0, pan)
	if water > 0.0: draw_rect(Rect2(6008, roundf(313.0 + pan.y), 14, 2), Color("e9b98a", water))
	_put(self, "秤盘", 0, pan)
	_draw_sacks()
	if state < SLAM and (_bag()[0] > 0 or state == REACT and _st < 0.8): _draw_hook()          # 伸出去抓袋子的胳膊还没有图
	var a := Vector2(all.tap.trough[0][0], all.tap.trough[0][1])
	_draw_water(a, Vector2(all.tap.trough[1][0], all.tap.trough[1][1]))
	_put(self, "爪", _near(_kit["爪"]["松"], 2.0 if _clang < 0.18 else 0.0), sag)
	_put(self, "烟", int(_clock * 1000.0 / float(_kit["烟"]["毫秒"])) % int(_kit["烟"]["几格"]))

## 秤绳：图是没升没降时的样子。盘子那边往下接一截，秤砣那边从底下收掉一截
func _ropes(sag: Vector2, up: float) -> void:
	var q: Dictionary = _kit["秤绳"]
	var at := Vector2(q.at[0], q.at[1]) + sag
	var h := float(q["格"][1])
	var tall := clampf(h - up, 22.0, h)
	draw_texture_rect_region(_pics["秤绳"], Rect2(at, Vector2(22, h)), Rect2(0, 0, 22, h))
	draw_texture_rect_region(_pics["秤绳"], Rect2(at + Vector2(22, 0), Vector2(22, tall)), Rect2(22, 0, 22, tall))
	if up > 0.0: draw_rect(Rect2(at + Vector2(0, 42), Vector2(2, up)), Color8(107, 65, 46))
	elif up < 0.0: draw_rect(Rect2(at + Vector2(42, h), Vector2(2, -up)), Color8(107, 65, 46))

## 卖水的把缸搬到 5884 以前，碎坛子收走：残骸图从 5906 往东才画
func _wreck_swept(i: int) -> void:
	var q: Dictionary = _kit["倒_后"]
	var cell := Vector2(q["格"][0], q["格"][1])
	var cut := 5906.0 - float(q.at[0])
	draw_texture_rect_region(_pics["倒_后"], Rect2(Vector2(q.at[0] + cut, q.at[1]), cell - Vector2(cut, 0)), Rect2(Vector2(i % int(q["列"]), i / int(q["列"])) * cell + Vector2(cut, 0), cell - Vector2(cut, 0)))

## 眼睛现在 [往右看多少, 往下看多少, 睁多少, 瞳孔]
func _gaze() -> Array:
	var from := Vector2(6050, 210)
	if state == REACT and _st > 0.3 or state == SLAM or state == SNAP:          # 瞪大了：先看轮子，再看盘
		var d := (Vector2(spec.wheel[0], spec.wheel[1]) if state == REACT and _st < 1.1 else Vector2(float(spec.pan.x), float(spec.pan.y) + lift)) - from
		return [d.normalized().x, d.normalized().y, 0.96, 0.55]
	if _look > 0.0 and state < REACT:
		var d: Vector2 = (main.player.position - home - Vector2(0, 24) - from).normalized()
		return [d.x, d.y, 0.96, 0.55]
	if _bag()[0] > 0 or state == FILL: return [-0.32, 0.95, 0.72, 1.0]
	var t := fposmod(_clock, 8.0)
	for i in range(1, GAZE.size()):
		if t > GAZE[i][0]: continue
		var k: float = (t - GAZE[i - 1][0]) / (GAZE[i][0] - GAZE[i - 1][0])
		return [lerpf(GAZE[i - 1][1], GAZE[i][1], k), lerpf(GAZE[i - 1][2], GAZE[i][2], k), lerpf(GAZE[i - 1][3], GAZE[i][3], k), 1.0]
	return [-0.32, 0.95, 0.72, 1.0]

func _kit_eye() -> void:
	if state >= FALL: return                                   # 倒下来的图里自己带着眼睛
	var g := _gaze()
	var rows: Array = _kit["眼"]["行"]
	var row := 0
	for i in rows.size(): if absf(rows[i][0] - g[1]) + absf(rows[i][1] - g[3]) * 9.0 < absf(rows[row][0] - g[1]) + absf(rows[row][1] - g[3]) * 9.0: row = i
	_put(_front, "眼", row * int(_kit["眼"]["列"]) + clampi(roundi((g[0] + 1.0) / 0.25), 0, 8), Vector2(0, _sag()))

func _draw_over() -> void:
	if _kit.is_empty() or state >= FALL: return
	_put(_over, "身_眼窝是空的", _near(_kit["身_眼窝是空的"]["睁"], _gaze()[2]), Vector2(0, _sag()))
	_put(_over, "坛子", 0, Vector2(0, _sag()))

func _draw_fore() -> void:
	if _kit.is_empty(): return
	if state >= FALL:
		_put(_fore, "倒_前", _fall_i())
		return
	var r := _rattle()
	if r >= 0: _put(_fore, "铁链_抖", r)
	else: _put(_fore, "铁链_平时", int(_clock * 1000.0 / float(_kit["铁链_平时"]["毫秒"])) % int(_kit["铁链_平时"]["几格"]))

## 地图上原来那座牌坊收起来，换成会弯的这张
func _hide_arch() -> void:
	for w in area.stream.wides:
		if str(w.spec.layer) == "牌坊" and is_instance_valid(w.node): w.node.visible = false
