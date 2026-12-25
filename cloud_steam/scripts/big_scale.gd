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
## 图在 art/newlook/scale/，从 云/art/sand_town/大秤/零件/ 整个拷来的，零件.json 的 at 就是镇坐标，和这里一样。袋子是从 粮袋二 上裁下来的一只。
## 倒下来的最后一格和残骸图差一只碎坛子：她还看得见的时候一直留着最后一格，走远了（_sent）才换成残骸。白天、傍晚两张也只在看不见、或者黑着场的时候换。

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
const QUAKE := [[0.0, 2], [0.05, -2], [0.1, 2], [0.15, -1], [0.2, 1], [0.25, -1], [1.05, 2], [1.1, -2], [1.15, 2], [1.2, -1], [1.25, 4], [1.3, -4], [1.35, 4], [1.4, -1], [1.45, 1], [1.5, -1]]          # 倒的时候镜头上下抖：[第几秒, 几像素]，抄自 零件.json 的 震
const CRASH := [[1.05, "wood_knock"], [1.25, "hatch_close"], [1.27, "tools_clink"], [2.06, "cup_clink"]]          # 西头着地、东头砸下来、坛子碎。都是拿别的声音顶的
## 没事的时候眼睛 8 秒一圈：[秒, 往右看多少, 往下看多少, 睁多少]。看盘 → 扫过排队的 → 扫到桥头 → 回来 → 眨一下
const GAZE := [[0.0, -0.32, 0.95, 0.72], [1.5, -0.32, 0.95, 0.72], [2.1, -0.95, 0.42, 0.8], [3.0, -0.98, 0.3, 0.8], [3.3, -0.9, 0.46, 0.8], [3.9, -0.9, 0.46, 0.78], [5.2, 0.92, 0.4, 0.76], [6.0, 0.92, 0.4, 0.74], [6.5, -0.32, 0.95, 0.72], [7.0, -0.32, 0.95, 0.72], [7.1, -0.32, 0.95, 0.3], [7.2, -0.32, 0.95, 0.04], [7.3, -0.32, 0.95, 0.4], [7.4, -0.32, 0.95, 0.72], [8.0, -0.32, 0.95, 0.72]]
const NET := Color(0.7, 0.66, 0.66)     # 最前头那张链子网压暗一档，不抢后头的
const DUST := [Color8(240, 194, 152), Color8(214, 160, 126), Color8(178, 126, 104)]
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
var _kit: Dictionary = {}              # 零件.json 的「件」
var _wreck: String = ""                # 残骸用哪张：残骸_白天 / 残骸_傍晚。空的 = 还站着，或者倒下来的最后一格还留着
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
	_kit = JSON.parse_string(FileAccess.get_file_as_string(KIT + "零件.json"))["件"]
	for k: String in _kit: _pics[k] = load(KIT + str(_kit[k]["图"]))
	_pics["袋"] = load(KIT + "袋.png")
	_front = Node2D.new()                                     # 眼睛一直是亮的，自己带材质，air.gd 不来染
	_front.material = CanvasItemMaterial.new()
	_front.draw.connect(_draw_glow)
	add_child(_front)
	_over = Node2D.new()
	_over.draw.connect(_draw_over)
	_fore = Node2D.new()
	_fore.draw.connect(_draw_fore)
	_fore.z_index = int(area.town.Z.player) - int(area.town.Z.out_prop) + 1
	for n in [_over, _fore]:
		n.use_parent_material = true
		add_child(n)
	_bubble = Node2D.new()
	_bubble.draw.connect(_draw_say)
	main.ui.add_child(_bubble)
	if main.flag(spec.flag):
		_gone()
		_sent = true
		_dress()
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
	if main.memory.get("bridge_jar", false) and absf(p.x - float(all.tap.jar.xy[0])) > 700.0 and law.eco.count(all.tap.jar.item) < 1 and law.eco.count(all.tap.item) < 1: main.memory["bridge_jar"] = false      # 不用存：读档以后走远了再算一遍
	if state == GONE:
		if _st > 3.0: _spin += dt * 0.35 * smoothstep(3.0, 6.0, _st)
		if not _sent and gap > 900.0:
			_sent = true
			_people(AFTER)
			_dress()
		elif _sent and (gap > 700.0 or main.fade.modulate.a > 0.95): _dress()
		return
	stock()
	# 她走到跟前：看她一眼，又看回秤盘
	if gap < 170.0 and here and not _met:
		_met = true
		_look = 2.0
		_seen = 0.0
	elif gap > 280.0: _met = false
	_look = maxf(_look - dt, 0.0)
	if _look > 0.0 and state < REACT and main.player.look.has_method("gaze"): main.player.look.gaze(home + Vector2(6050, 210))          # 它盯着她，她也抬头看它；不叫了自己低头
	if state < FALL and _seen < 0.5 and _seen + dt >= 0.5: law.sfx("tools_clink")          # 链子抖起来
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
			for q: Array in CRASH: if _st - dt < float(q[0]) and _st >= float(q[0]): law.sfx(str(q[1]))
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

## 残骸穿哪一身：白天烟囱上晾着布，傍晚搁着板晒碗
func _dress() -> void:
	_wreck = "残骸_傍晚" if main.part == "evening" else "残骸_白天"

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

# ================================================================ 画
func _process(_dt: float) -> void:
	var mid: float = area.origin.x + 240.0 - home.x
	visible = absf(mid - float(spec.at)) < 560.0 or absf(mid - float(all.tap.jar.xy[0])) < 300.0
	if visible:
		queue_redraw()
		for n in [_front, _over, _fore]: n.queue_redraw()
	_hide_arch()
	_bubble.queue_redraw()

func _r(x: float, y: float, w: float, h: float, c: String) -> void:
	draw_rect(Rect2(roundf(x), roundf(y), w, h), hue[c])

func _draw() -> void:
	if _jar_here():
		var t: Texture2D = load(JAR)
		draw_texture(t, Vector2(all.tap.jar.xy[0], all.tap.jar.xy[1]) - Vector2(floorf(t.get_width() / 2.0), t.get_height() - 1))
	if _wreck != "": _draw_wreck()
	elif state >= FALL: _draw_fall()
	else: _draw_whole()

## 砸到底那一下，盘上的两袋一前一后滑出盘沿，往东滚两圈停在地上。她走开以后跟碎坛子一起收走
func _draw_slid() -> void:
	if state < FALL or _wreck != "" or main.flag(all.tap.flag): return
	var edge: float = float(spec.pan.x) + float(spec.pan.w) / 2.0
	var top: float = float(spec.pan.y) + float(spec.travel)
	for q: Array in [[0.0, 23.0, 3.0, 6118.0], [0.14, 14.0, 0.0, 6096.0]]:         # [第几秒动, 原来离盘心多远, 垫高几像素, 停在哪]
		var t: float = maxf(_st - float(q[0]), 0.0)
		var from: float = float(spec.pan.x) + float(q[1])
		var x: float = lerpf(from, float(q[3]), 1.0 - pow(1.0 - minf(t / 1.1, 1.0), 2.4))
		var over: float = smoothstep(edge - 4.0, edge + 8.0, x)                      # 出了盘沿才往下掉
		var y: float = lerpf(top - float(q[2]), 399.0, over * over) - 5.0 * absf(sin(clampf((x - edge - 8.0) / 22.0, 0.0, 1.0) * PI))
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
	for i in n: draw_texture(_pics["袋"], (at + Vector2(-11 + i * 9, -15 - i * 3)).round())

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
## 零件 what 的第 i 格，挪开 off。part：只画这一格里的哪一块，不写就是整格
func _put(on: CanvasItem, what: String, i := 0, off := Vector2.ZERO, ink := Color.WHITE, part := Rect2()) -> void:
	var q: Dictionary = _kit[what]
	var cell := Vector2(q["格"][0], q["格"][1])
	var cols := int(q["列"])
	i = clampi(i, 0, int(q["几格"]) - 1)
	if part.size == Vector2.ZERO: part = Rect2(Vector2.ZERO, cell)
	on.draw_texture_rect_region(_pics[what], Rect2((Vector2(q.at[0], q.at[1]) + off).round() + part.position, part.size), Rect2(Vector2(i % cols, i / cols) * cell + part.position, part.size), ink)

## 一直循环的那种，这会儿放到第几格
func _turn(what: String) -> int:
	return int(_clock * 1000.0 / float(_kit[what]["毫秒"])) % int(_kit[what]["几格"])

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

## 水铺屋檐上的水嘴：没把手的时候隔三秒滴一滴；拧开以后水顺着槽下来
func _draw_tap() -> void:
	var open_: bool = main.flag(all.tap.flag)
	var i: int = 0
	if open_: i = 4 if state != FILL else clampi(1 + int(_st * 10.0), 1, 4)
	if state == GONE and open_: i = 1                          # 大秤没了，槽也断了：拧上了
	_put(self, "水嘴", i)
	if not open_:
		var d: int = int(fposmod(_clock, 3.0) * 1000.0 / float(_kit["滴水"]["毫秒"]))
		if d < int(_kit["滴水"]["几格"]): _put(self, "滴水", d)

## 槽里的水和落进缸里那一股。rim：缸口在哪一行，水落到那儿为止
func _draw_stream(rim: float) -> void:
	if water <= 0.0 and state != FILL or not main.flag(all.tap.flag): return
	var t: float = _st - 0.15 if state == FILL else 9.0
	var q: Dictionary = _kit["流水"]
	var ahead: int = int(t * 1000.0 / float(_kit["流水_出头"]["毫秒"]))
	if t < 0.0: return
	if ahead < int(_kit["流水_出头"]["几格"]): _put(self, "流水_出头", ahead)
	else: _put(self, "流水", _turn("流水"), Vector2.ZERO, Color.WHITE, Rect2(0, 0, float(q["格"][0]), clampf(rim - float(q.at[1]), 1.0, float(q["格"][1]))))

## 木闸和闸绳。灌水那条路：越拖越冒烟，裂开，断成两截掉下去；解绳那条路：绳子松了，整块掉在地上
func _draw_brake(sag: Vector2) -> void:
	var smoke: float = smoothstep(20.0, 34.0, lift) if _loose < 0.0 else maxf(1.0 - _loose * 2.0, 0.0) if main.flag(all.tap.flag) else 0.0
	if main.flag(all.brake.flag):
		var fell: float = minf(330.0 * _loose * _loose, 396.0) if _loose >= 0.0 else 0.0
		var rope: PackedVector2Array = PackedVector2Array()
		for p: Vector2 in [Vector2(6028, 304), Vector2(6090, 334), Vector2(6146, 350)]: rope.append(Vector2(p.x, minf(p.y + fell, 398.0)))
		draw_polyline(rope, Color8(107, 65, 46), 1.0)
		_put(self, "木闸", 0, Vector2(0, minf(fell, 92.0)))
	elif _loose < 0.0: _put(self, "木闸_带绳", 3 if state == SNAP else 1 + _turn("流水") % 2 if lift > 20.0 else 0, sag)
	else:
		var down: float = 330.0 * _loose * _loose
		if down >= 46.0: _put(self, "木闸_带绳", 5)
		else:                                                    # 上半截还挂着，下半截带着绳子掉
			_put(self, "木闸_带绳", 4, Vector2.ZERO, Color.WHITE, Rect2(0, 0, 140, 38))
			_put(self, "木闸_带绳", 4, Vector2(0, down), Color.WHITE, Rect2(0, 38, 140, 106))
	if smoke > 0.0: _put(self, "闸烟", _turn("闸烟"), Vector2(0, -20.0 * maxf(_loose, 0.0)), Color(1, 1, 1, smoke))

## 过桥的水缸：空、三成、七成、满，满了就往外溢
func _jug_i() -> int:
	return 0 if water < 0.15 else 1 if water < 0.5 else 2 if water < 0.95 else 3 if water < 1.0 else 4 + int(_clock * 10.0) % 4

## 还趴在牌坊上的时候
func _draw_whole() -> void:
	_draw_tap()
	var sag := Vector2(0, _sag())
	var r := _rattle()
	_put(self, "牌坊_压弯", _near(_kit["牌坊_压弯"]["弯"], 5.0 + sag.y))
	_put(self, "槽绳")
	if _bag()[0] < 1 and not (state == REACT and _st < 0.8): _put(self, "小钩", 0, sag)
	_put(self, "腿_西", 0, Vector2(-float(_kit["铁链_抖"]["腿往西拽"][r]) if r >= 0 else 0.0, 0))
	_put(self, "腿_东")
	_put(self, "桩")
	_put(self, "水槽")
	_put(self, "车轮", _wheel_i(lift / float(spec.wheel_r) + (PI * smoothstep(0.0, 0.5, _st) if state == REACT else 0.0)), sag)
	var up := roundf(lift)
	_put(self, "秤砣", _near(_kit["秤砣"]["扭"], 0.16 * sin(TAU * _clock / 8.0)), sag + Vector2(0, -up))
	_ropes(sag, up)
	_put(self, "吊架", 0, sag)
	_draw_brake(sag)
	var pan := sag + Vector2(0, up)
	_draw_stream(float(_kit["过桥的水缸"].at[1]) + pan.y + 2.0)
	_put(self, "过桥的水缸", _jug_i(), pan)
	_put(self, "秤盘", 0, pan)
	_draw_sacks()
	if state < SLAM and (_bag()[0] > 0 or state == REACT and _st < 0.8): _draw_hook()          # 伸出去抓袋子的胳膊还没有图
	_put(self, "爪", _near(_kit["爪"]["松"], 2.0 if _clang < 0.18 else 0.0), sag)
	_put(self, "烟", _turn("烟"))

## 牌坊、吊架、车轮：倒的时候、倒了以后都在。返回倒到第几格
func _draw_gate() -> int:
	var i: int = _fall_i()
	var now: Dictionary = _kit["倒_后"]["逐格"][i]
	var arch: String = "牌坊_爪印" if now["爪印"] else "牌坊_压弯"
	var hung := Vector2(0, float(now["轮和吊架往下"]))
	_draw_tap()
	_put(self, arch, _near(_kit[arch]["弯"], float(now["弯"])))
	_put(self, "吊架", 0, hung)
	_put(self, "车轮", _wheel_i(_spin + float(spec.travel) / float(spec.wheel_r)), hung)
	return i

func _draw_fall() -> void:
	_put(self, "倒_后", _draw_gate())
	_draw_slid()
	if _st > 1.5 and _st < 11.0: _draw_haze()

func _draw_wreck() -> void:
	_draw_gate()
	_put(self, _wreck)

## 图里的灰在最后一格正好散完：接着还有几缕从弯管子里冒、几粒土往下落，十来秒才没
func _draw_haze() -> void:
	var fade: float = smoothstep(1.5, 2.6, _st) * (1.0 - smoothstep(6.0, 11.0, _st))
	var beat: float = floorf(_st * 10.0) / 10.0
	for i: int in 26:
		var s: float = fposmod(i * 0.618, 1.0)
		var a: float = fposmod(beat * (0.16 + 0.1 * s) + i * 0.377, 1.0)
		var k: float = fade * sin(PI * a)
		if k < 0.15: continue
		var big: float = 1.0 + floorf(3.0 * k * (0.5 + s))
		var at: Vector2 = Vector2(6056 + 10.0 * sin(a * 4.0 + i) + 16.0 * a, 348.0 - 60.0 * a) if i % 3 == 0 else Vector2(5880.0 + 262.0 * s + 8.0 * sin(a * 3.0 + i), 396.0 - 34.0 * a * (0.4 + s))
		draw_rect(Rect2(at.round(), Vector2(big, maxf(big - 1.0, 1.0))), Color(Color8(222, 168, 130) if i % 3 else Color8(176, 128, 108), 0.5 * k))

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

## 自己发亮、不跟着时段变色的：平时是眼睛，倒了以后是残骸上的天光和水光。倒下来那一段的图里自己带着眼睛
func _draw_glow() -> void:
	if _wreck != "": _put(_front, _wreck + "_亮处", 0, Vector2.ZERO, Color.WHITE, Rect2(0, 0, 60, 38))          # 只要坛子里的水光：右边那一牙在眼睛里，它已经灭了
	if state >= FALL: return
	var g := _gaze()
	var rows: Array = _kit["眼"]["行"]
	var row := 0
	for i in rows.size(): if absf(rows[i][0] - g[1]) + absf(rows[i][1] - g[3]) * 9.0 < absf(rows[row][0] - g[1]) + absf(rows[row][1] - g[3]) * 9.0: row = i
	_put(_front, "眼", row * int(_kit["眼"]["列"]) + clampi(roundi((g[0] + 1.0) / 0.25), 0, 8), Vector2(0, _sag()))

func _draw_over() -> void:
	if state >= FALL: return
	_put(_over, "身_眼窝是空的", _near(_kit["身_眼窝是空的"]["睁"], _gaze()[2]), Vector2(0, _sag()))
	_put(_over, "坛子", 0, Vector2(0, _sag()))

func _draw_fore() -> void:
	if _wreck != "": return
	if state >= FALL:
		_put(_fore, "倒_前", _fall_i(), Vector2.ZERO, NET)
		_draw_shove()
		return
	var r := _rattle()
	if r >= 0: _put(_fore, "铁链_抖", r, Vector2.ZERO, NET)
	else: _put(_fore, "铁链_平时", int(_clock * 1000.0 / float(_kit["铁链_平时"]["毫秒"])) % int(_kit["铁链_平时"]["几格"]), Vector2.ZERO, NET)

## 两吨铁砸下来，地上的土往两边推开：一圈矮的，贴着地，盖住脚一秒多，自己缩没了。画在人前面
func _draw_shove() -> void:
	var beat: float = floorf(_st * 10.0) / 10.0
	if beat < 1.0 or beat > 3.6: return
	for i: int in 40:
		var s: float = fposmod(i * 0.618, 1.0)
		var side: float = -1.0 if i % 2 == 0 else 1.0
		var a: float = (beat - (1.05 if side < 0.0 else 1.25) - 0.12 * fposmod(i * 0.37, 1.0)) / (1.35 + 0.8 * s)          # 西头先着地，东头晚 0.2 秒
		if a <= 0.0 or a >= 1.0: continue
		var r: float = roundf((5.0 + 6.0 * fposmod(i * 0.29, 1.0)) * minf(0.45 + a * 5.0, 1.0) * (1.0 - smoothstep(0.5, 1.0, a)))
		if r < 1.0: continue
		var x: float = roundf(6010.0 + side * (88.0 + 34.0 * fposmod(i * 0.43, 1.0) + 74.0 * s * (1.0 - pow(1.0 - a, 3.0))))
		var top: float = roundf(401.0 - r * (0.9 + 0.7 * fposmod(i * 0.71, 1.0)) - 5.0 * a * s)
		for row: int in int(r) * 2:                                                                  # 一团，边上是碎的：越散洞越多。上头亮、底下暗，几团深浅错开
			var half: float = sqrt(maxf(r * r - pow(row + 0.5 - r, 2.0), 0.0))
			if top + row > 401.0: break
			var n: int = int(ceilf(half * 2.0 / 3.0))
			for c: int in n:
				var g: float = fposmod(sin(i * 12.9 + row / 2 * 78.2 + c * 37.7) * 43758.5, 1.0)
				var rim: float = absf((c + 0.5) / n * 2.0 - 1.0)
				if g < maxf(rim * 0.75 - 0.2, 0.0) + smoothstep(0.35, 1.0, a) * 0.75: continue
				_fore.draw_rect(Rect2(roundf(x - half + c * 3.0 + g * 2.0), top + row, 3, 1), DUST[clampi(int((row / r + g * 0.7 + (i % 3) * 0.3) * 1.3), 0, 2)])

## 地图上原来那座牌坊收起来，换成会弯的这张
func _hide_arch() -> void:
	for w in area.stream.wides:
		if str(w.spec.layer) == "牌坊" and is_instance_valid(w.node): w.node.visible = false
