extends Node2D
## 大秤：趴在集市牌坊上的帝国机器，把要进集市的东西一袋袋过秤，一袋也不放，路就堵死了。清掉它，集市才通。设计在 ../云/docs/砂岩星球/玩法_第一段.md 第二节。
## 数 → data/drone.json 的 scale / tap / brake（tools/drone_data.py 抄的，别手改）。law.gd 建，挂在区域底下。坐标全是镇坐标（槐树下左上角 0,0）。
##
## 它不追、不抓，22 秒一轮：一袋重，秤砣升一点；两袋重，秤砣碰到爪子，它晃一下。木闸拖着，太慢，砸不开。两个办法：
##   水嘴：把手装上、拧开，水灌满盘上的空缸，越来越重，木闸冒烟、断开，盘子砸到底。把手找卖水的：买 / 偷 / 拿一只陶罐换（桥底下有一只）。
##   闸绳：从背后那头解，绕了三道（ROPE）。盘上有袋子绳子就绷着，拽不动；盘空了绳子耷拉下来，按住解一道，它马上抓袋子来压，两回中间歇得越来越短。
##     袋子落盘手还没松：绳子一绷把她扯倒，绕回去一道。第三道一松，轮子当场空转、秤砣往下坠，它慌了，扔开手上的去抓那两袋（data/drone.json 的 brake.react），没有闸，秤砣直接冲上去。
## 两边最后是同一段：秤砣砸中爪子 → 爪子弹开 → 身子往西歪、顺梁滑下来 → 落地 → 眼睛闪三下灭 → 路通了。
##
## 存档只看 ji_scale_gone：有它就直接摆残骸。水嘴开了、闸绳松了，没演完就退出的，回来接着演（她走到跟前才演）。
## 残骸顶上能踩：一条平台，写在 data/maps/sand_new.json 的 sand_ji_s1 里，requires 就是 ji_scale_gone。水嘴、闸绳那两下按键塞进 area.actions，从 opens.gd 转过来叫 run()。
## 图在 art/newlook/scale/，从 云/art/sand_town/大秤/零件/ 整个拷来的，零件.json 的 at 就是镇坐标，和这里一样。小钩、小爪、袋子是 云/tools/sand_town/大秤/钩.py 出的，时间表和 _bag()、_arm() 一样，改一边要改另一边。倒_前、倒_后 拷过来以后要再跑一次 tools/scale_dust.py（灰的左边）。
## 倒下来的最后一格和残骸图差一只碎坛子：她还看得见的时候一直留着最后一格，走远了（_sent）才换成残骸。白天、傍晚两张也只在看不见、或者黑着场的时候换。

const DATA := "res://planets/data/drone.json"
const HUES := "res://planets/data/drone_look.json"
const JAR := "res://planets/art/newlook/areas/sand_ganji/props/掉在路上的罐.png"
const KIT := "res://planets/art/newlook/scale/"
const PIXEL_TURN := preload("res://planets/scripts/pixel_turn.gd")
const UI_TEXT := preload("res://planets/scripts/steal_text.gd")
const NEAR := 460.0                    # 她离这么近才演「倒下来」
const QUEUE := ["两袋它都晃。", "Two sacks and it wobbles.", "Deux sacs, et elle vacille."]
const EDGE := Vector2(5992, 399)       # 袋子从哪儿抓起来、放回哪儿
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
var _leant := 9.0                      # 她顶着它走，过去几秒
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
var _held := [0, Vector2.ZERO, 0]      # 松闸那一下手上正拿着的袋子，见 _bag()
var _held_arm: Array = ["", 0, false]  # 那时候胳膊伸到哪一格，见 _arm()；袋子是不是攥在手里（不是就在盘上）
var _lift0 := 0.0
var _full := 0.0                       # 包满了捡不动：还说几秒
var _wrest: Dictionary = {}            # 她在拧水嘴，端着面就多 lay、up（搁碗、端碗还剩几秒）：{how "slip" 拧不动 / "turn" 拧得动, t 第几秒，负的 = 还在走过去, walk 走了几秒}
var _untie: Dictionary = {}            # 她在解闸绳：{st go 走过去 / pull 拽着 / snap 被扯倒 / end 端碗, t, walk, hard 一上来就绷着, a 从哪摔的}
var _off := 0                          # 解开几道了
var _slips := 0                        # 被扯倒几回了
var _ta := 0.0                         # 画胳膊用的 _t：它手快的时候也是十分之一秒换一格
var _ta_left := 0.0
var _hurry := false                    # 刚松了一道：赶着去抓袋子
var _fuss := 9.0                       # 松了一道几秒了：瞪轮子、看绳子
var _slack := 1.0                      # 绳子耷拉几成，0 = 绷直
var _slack_v := 0.0
var _strain := 9.0                    # 拉不动时，沿绳回传到秤盘的那一下
var _twang := 9.0                      # 绳子绷直那一下几秒了：弹着抖
var _tail := 0.0                       # 桩上垂下来的绳头长出几像素
var _drop := 0.0                       # 松了几道，秤砣坠下去一点
var _drop_v := 0.0
var _whirl := 0.0                      # 轮子空转过去多少
var _dribble := 9.0                    # 打滑以后多滴的那一滴，几秒了
## 解闸绳：站哪、一道按住几秒、几道、两回中间快几倍（解了 0、1、2 道）、拽一把几秒、最多绕回去几回
const ROPE := {"stand": 6170.0, "pull": 1.1, "turns": 3, "pace": [1.0, 1.8, 3.0], "yank": 0.55, "back": 3}
## 绷着的绳子从木闸到桩走过哪些点（量的 木闸_带绳.png）
const TAUT := [[6028, 306], [6033, 310], [6039, 315], [6045, 319], [6051, 322], [6063, 327], [6075, 331], [6087, 334], [6099, 337], [6111, 341], [6123, 344], [6135, 347], [6146, 350]]
const HEMP := [Color8(156, 109, 73), Color8(107, 65, 46), Color8(123, 78, 54)]
const REST := 5916.0                   # 拧水嘴站哪：方头杆左边 17 格（look_hero.gd 的 twisting）
const LONG := {"slip": 1.15, "turn": 0.8}
const ROD := [Color8(119, 91, 76), Color8(206, 142, 92), Color8(236, 178, 116)]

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
		else:                                                 # 上回解到第几道，接着解
			_off = clampi(int(main.memory.get("brake_off", 0)), 0, int(ROPE.turns) - 1)
			_tail = 12.0 * _off
			_drop = -2.5 * _off
			_whirl = PI * _off
		if main.flag(all.tap.flag): _go(FILL)                 # 已经在灌了，闸绳不用再解
		else: _act(all.tap.flag, "装上拧开", Vector2(all.tap.roof.xy[0], all.tap.roof.xy[1]), "tap")
		if not _free and state == WORK: _act(all.brake.flag, "解开闸绳", Vector2(all.brake.xy[0], all.brake.xy[1]), "brake")
	_people(AFTER if state == GONE else BEFORE)
	stock()

func _exit_tree() -> void:
	if is_instance_valid(_bubble): _bubble.queue_free()
	if is_instance_valid(main) and is_instance_valid(main.player):
		_let_her()
		_let_go()

func _act(flag: String, kind: String, at: Vector2, run_: String) -> void:
	acts.append({"at": "", "pos": home + at, "flag": flag, "kind": kind, "other": Vector2(INF, INF), "run": run_, "pic": {}, "pic_at": Vector2.ZERO, "by": self})
	# 从梯子走来先到拧握把的站位。也能在这里按 E，不必踩进水嘴里。
	if run_ == "tap": acts[-1].other = home + Vector2(REST, at.y)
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
func why_not(_a: Dictionary) -> String:
	return ""

func run(what: String) -> bool:
	if state != WORK: return false
	if what == "tap":                                     # 没把手也能拧：打滑，方头杆转半圈又弹回来，看得出差一个套得上去的东西
		var p: CharacterBody2D = main.player
		if not _wrest.is_empty() or p.frozen or p.carried or p.look.disguised(): return false
		_wrest = {"how": "turn" if law.eco.count(all.tap.item) > 0 else "slip", "t": -1.0, "walk": 0.0}
		p.frozen = true
		return true
	var her: CharacterBody2D = main.player
	if not _wrest.is_empty() or not _untie.is_empty() or her.frozen or her.carried or main.busy or her.look.disguised(): return false
	_untie = {"st": "go", "t": 0.0, "walk": 0.0, "hard": false}
	her.frozen = true
	return true

## 解了几道存着，退出去再来不用从头解
func _keep() -> void:
	main.memory["brake_off"] = _off
	main.save_soon()

## 最后一道松开了
func _undone() -> void:
	law.sfx("rope_throw")
	_held = _bag()
	_held_arm = _arm()
	_held_arm.append(_held[0] > 0 and (_held_arm[1] < 21 or _held_arm[1] >= (45 if _held[0] == 1 else 55)))
	_lift0 = lift
	_let_loose()
	_go(REACT)
	main.memory.erase("brake_off")
	_done("brake")

func _done(what: String) -> void:
	main.open_up(all[what].flag)
	_drop_acts()                                          # 一头动了手，另一头就不再问，免得按了没反应
	stock()

## 走到杆子左边站好，脸朝右，拧。时间照 look_hero.gd 的两段：0.1 秒握住；拧不动的 0.4 秒打滑，拧得动的 0.1 秒把手套上去、水嘴自己接着转三格
func _wresting(dt: float) -> void:
	var p: CharacterBody2D = main.player
	if p.carried:                                         # 半路让飞碟提走了，松不松开归它管
		p.lead = 0
		_wrest = {}
		return
	if float(_wrest.t) < 0.0:
		if not _walked(_wrest, REST, dt): return
		if not _wrest.has("lay"):                         # 端着面：碗先搁在背后那边，前头是水嘴和槽
			var soup: Node = _soup()
			if soup != null and soup.holding(): p.facing = -1
			_wrest.lay = float(soup.lay_by()) if soup != null else 0.0
		_wrest.lay -= dt
		if float(_wrest.lay) > 0.0: return
		p.facing = 1
		_wrest.t = 0.0
	var was: float = float(_wrest.t)
	_wrest.t += dt
	var t: float = float(_wrest.t)
	if p.look.has_method("twisting") and not _wrest.has("up"): p.look.twisting(str(_wrest.how), t)
	if str(_wrest.how) == "slip" and was < 0.4 and t >= 0.4:
		law.sfx("lid_clink")
		_dribble = 0.0
	if str(_wrest.how) == "turn" and was < 0.1 and t >= 0.1:
		if state == WORK and law.eco.drop(all.tap.item, 1, true).ok:
			law.sfx("screw_dish")
			_go(FILL)
			_done("tap")
	if t < float(LONG[_wrest.how]): return
	if not _wrest.has("up"):
		var soup: Node = _soup()
		_wrest.up = float(soup.take_up()) if soup != null else 0.0
		if float(_wrest.up) > 0.0: p.facing = -1
	_wrest.up -= dt
	if float(_wrest.up) <= 0.0: _let_her()

## 自己走到 x 站好，站稳了才是 true
func _walked(q: Dictionary, x: float, dt: float) -> bool:
	var p: CharacterBody2D = main.player
	var left: float = home.x + x - p.position.x
	q.walk += dt
	var brake: float = p.velocity.x * p.velocity.x * p.DECEL_TIME / (2.0 * p.RUN_SPEED)
	p.lead = int(signf(left)) if absf(left) > brake + 2.0 and float(q.walk) < 1.5 else 0
	if p.lead != 0 or absf(p.velocity.x) > 1.0: return false
	p.position.x = move_toward(p.position.x, home.x + x, 40.0 * dt)
	return absf(home.x + x - p.position.x) <= 0.5 or float(q.walk) >= 2.0

# ---------------------------------------------------------------- 解闸绳
## 盘上搁着袋子：轮子往下坠，绳子绷着
func _loaded() -> bool:
	var s: Array = spec.idle
	return _t >= float(s[1].t) and _t < float(s[2].t) or _t >= float(s[4].t) and _t < float(s[6].t)

## 还有几秒袋子落盘。小钩还没伸出去的时候是 9
func _until() -> float:
	if _loaded(): return 0.0
	var next: float = float(spec.idle[1].t)
	if _t >= float(spec.idle[6].t): next += float(spec.idle[-1].t)
	elif _t >= float(spec.idle[2].t): next = float(spec.idle[4].t)
	return (next - _t) / _rate() if next - _t < 2.0 else 9.0

## 这会儿它的手快几倍。盘上搁着的时候照旧，它要看清楚
func _rate() -> float:
	if _loaded(): return 1.0
	if _hurry: return 6.0 if _calm() else 2.0
	return float(ROPE.pace[clampi(_off, 0, 2)])

func _grip() -> Vector2:
	return home + Vector2(all.brake.cleat[0], all.brake.cleat[1]) + Vector2(2, 2)

func _untying(dt: float) -> void:
	var p: CharacterBody2D = main.player
	if p.carried and _untie.st != "snap":                 # 半路让飞碟提走了，松不松开归它管
		p.lead = 0
		_untie = {}
		return
	match str(_untie.st):
		"go":
			if not _walked(_untie, float(ROPE.stand), dt): return
			if not _untie.has("lay"):                         # 端着面：碗先搁在背后那边
				var soup: Node = _soup()
				if soup != null and soup.holding(): p.facing = 1
				_untie.lay = float(soup.lay_by()) if soup != null else 0.0
			_untie.lay -= dt
			if float(_untie.lay) > 0.0: return
			p.facing = -1
			_untie.st = "pull"
			_untie.t = 0.0
			_untie.hard = _loaded()
		"pull": _pulling(dt)
		"snap": _snapped(dt)
		"end":
			if not _untie.has("up"):
				var soup: Node = _soup()
				_untie.up = float(soup.take_up()) if soup != null else 0.0
				if float(_untie.up) > 0.0: p.facing = 1
			_untie.up -= dt
			if float(_untie.up) <= 0.0: _let_go()

func _pulling(dt: float) -> void:
	var p: CharacterBody2D = main.player
	var was: float = _untie.t
	_untie.t += dt
	var t: float = _untie.t
	if _untie.hard:                                       # 绷着：使多大劲都不动，手自己松开
		if t < 0.6: p.look.hauling(_grip(), smoothstep(0.1, 0.3, t))
		if was < 0.3 and t >= 0.3:
			_twang = 0.0
			_strain = 0.0
			law.sfx("wood_knock")
		if t >= 0.8: _untie.st = "end"
		return
	if _loaded():                                         # 袋子落盘了，手还在绳上
		_slips += 1
		if _off > 0 and _slips <= int(ROPE.back):
			_off -= 1
			_keep()
		_untie.st = "snap"
		_untie.t = 0.0
		_untie.a = p.position
		_twang = 0.0
		_look = 2.5
		law.sfx("rope_throw")
		law.sfx("tools_clink")
		main.busy = true
		p.look.cancel_hide()
		p.locked = false
		p.velocity = Vector2.ZERO
		p.carried = true
		p.carry_fn = Callable()
		return
	var yank: float = float(ROPE.yank)
	p.look.hauling(_grip(), 0.3 + 0.7 * absf(sin(PI * t / yank)))
	if was <= 0.0 or fmod(was, yank) > fmod(t, yank): law.sfx("chair_drag")
	if t >= float(ROPE.pull):
		_off += 1
		_untie.st = "end"
		if _off >= int(ROPE.turns):
			_undone()
			return
		_keep()
		_fuss = 0.0
		_clang = 0.0
		_seen = 0.5                                        # 链子跟着抖一阵
		_hurry = true
		law.sfx("rope_throw")
		law.sfx("tools_clink")
	elif t > 0.25 and not main.act_held(): _untie.st = "end"

## 绳子一绷：先被扯过去半步，手脱了，往后一屁股坐下，扶正帽子起来
func _snapped(dt: float) -> void:
	var p: CharacterBody2D = main.player
	_untie.t += dt
	var t: float = _untie.t
	var x: float = _untie.a.x - 6.0 * smoothstep(0.0, 0.12, t)
	var sat: float = t - 0.12
	if sat > 0.0:
		x += 22.0 * (1.0 - pow(1.0 - minf(sat / 0.4, 1.0), 2.0))
		p.look.tumbled()
		if sat - dt <= 0.0: law.sfx("pat")
	else: p.look.hauling(_grip(), 0.0)
	p.position = Vector2(x, area.floor_y(x, _untie.a.y, 24.0) - 0.5)
	p.look.tick(dt)
	var up: bool = sat > 0.4 and (p._held("left") or p._held("right") or p._held("jump") or p._held("hide"))
	if sat < 1.2 and not up: return
	_unseat()
	_untie.st = "end"

func _unseat() -> void:
	var p: CharacterBody2D = main.player
	p.carried = false
	p.carry_fn = Callable()
	p.place(p.position)
	main.busy = false

func _let_go() -> void:
	if _untie.is_empty(): return
	if _untie.st == "snap": _unseat()
	_untie = {}
	main.player.lead = 0
	main.player.frozen = false

## 绳子、绳头、秤砣、轮子跟着松紧动，每帧
func _loosen(dt: float) -> void:
	_fuss += dt
	_twang += dt
	_strain += dt
	var pulls: bool = _untie.get("st", "") == "pull" and not _untie.hard
	var gone: float = float(_untie.t) / float(ROPE.pull) if pulls else 0.0
	var tight: bool = _loaded() if state == WORK else not main.flag(all.brake.flag)          # 解开了就一直耷拉着掉下去
	var want: float = 0.0 if tight else minf(_until() / 0.5, 1.0) * (0.55 if pulls else 1.0)
	_slack_v += ((900.0 if tight else 120.0) * (want - _slack) - (48.0 if tight else 9.0) * _slack_v) * dt
	_slack += _slack_v * dt
	if _slack < 0.0:
		_slack = 0.0
		_slack_v = 0.0
	_tail = move_toward(_tail, 12.0 * (minf(_off, 2) + 0.8 * gone), (60.0 if _twang > 0.4 else 200.0) * dt)
	_drop_v += (260.0 * ((-2.5 * _off if state == WORK else 0.0) - _drop) - 11.0 * _drop_v) * dt
	_drop += _drop_v * dt
	_whirl = lerpf(_whirl, PI * minf(_off, 2), 1.0 - exp(-dt * 7.0))

## 她端着的那碗面（noodle.gd）
func _soup() -> Node:
	return area.get_node_or_null("一碗热面")

func _let_her() -> void:
	if _wrest.is_empty(): return
	_wrest = {}
	main.player.lead = 0
	main.player.frozen = false

## 方头杆转到半圈里的几成：使劲那两下跟着手转，一打滑弹回来，抖两下
func _rod() -> float:
	if str(_wrest.get("how", "")) != "slip": return 0.0
	var t: float = float(_wrest.t)
	return smoothstep(0.2, 0.4, t) if t < 0.4 else maxf(exp(-(t - 0.4) * 12.0) * cos((t - 0.4) * 38.0), 0.0)

## 卖水的摊上有什么。大秤还在、她没有把手、水嘴也没装上：他那儿总有一只，不会卡死
func stock() -> void:
	var box: Dictionary = law.eco.has(all.tap.seller.id).stock
	var item: String = all.tap.item
	if state == GONE:
		box.erase(item)
	elif main.flag(all.tap.flag) or law.eco.count(item) > 0: box.erase(item)
	else: box[item] = 1

func stall() -> Dictionary:
	var q: Dictionary = all.tap.seller
	var o: Vector2 = main.people.corner(q.area)
	return {"id": "%s/%s" % [q.area, q.id], "owner": str(q.id), "at": o.x + q.at, "y": o.y + q.y, "stand": o.x + q.stand, "bag": o + Vector2(q.bag[0], q.bag[1])}

## 卖水的开口说哪一句（data/stall_talk.json 里的名字）
func greeting() -> String:
	var box: Dictionary = law.eco.has(all.tap.seller.id).stock
	if not box.has("clean_water"): return "handle_only" if box.has(all.tap.item) else "empty"
	return "free" if state == GONE else "hello" if box.has(all.tap.item) else "water_only"

# ---- 桥底下那只罐子
func _jar_at() -> Vector2:
	return home + Vector2(all.tap.jar.xy[0], all.tap.jar.xy[1])

func _jar_here() -> bool:
	return state != GONE and not main.memory.get("bridge_jar", false)

func near_jar() -> bool:
	var f: Vector2 = main.player.feet()
	return _jar_here() and absf(f.x - _jar_at().x) < 16.0 and absf(f.y - _jar_at().y) < 12.0 and area.action_near(main.player.position).is_empty()      # 旁边就是拽绳子的地方，那儿 E 归绳子；罐子站到它西边拿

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
	_dribble += dt
	for a: Dictionary in acts: if a.run == "tap": a.kind = "装上拧开" if law.eco.count(all.tap.item) > 0 else "拧拧看"
	if not _wrest.is_empty(): _wresting(dt)
	if not _untie.is_empty(): _untying(dt)
	if state < SLAM: _loosen(dt)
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
	_shoved(p, dt)
	_look = maxf(_look - dt, 0.0)
	if _look > 0.0 and state < REACT and main.player.look.has_method("gaze"): main.player.look.gaze(home + Vector2(6050, 210))          # 它盯着她，她也抬头看它；不叫了自己低头
	if state < FALL and _seen < 0.5 and _seen + dt >= 0.5: law.sfx("tools_clink")          # 链子抖起来
	if _strain < 1.15 and gap < NEAR and main.player.look.has_method("gaze"):
		main.player.look.gaze(home + Vector2(6028, 300))
	_seen += dt
	match state:
		WORK: _work(dt, here)
		FILL:
			if not here and water <= 0.0:                     # 读档回来的：等她走近
				_st = 0.0
				return
			water = clampf((_st - 0.6) / float(spec.fill.sec), 0.0, 1.0)
			if not _calm(): _t += dt
			_ta = _t
			lift = maxf(_rest(), float(spec.fill.to) * water)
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

## 她空手顶上去：链子哗啦抖一阵，眼睛转下来看她一眼，又看回秤盘。秤砣不动
func _shoved(p: Vector2, dt: float) -> void:
	_leant += dt
	var her: CharacterBody2D = main.player
	if state != WORK or _leant < 3.0 or her.carried or her.frozen or main.busy or p.y < float(spec.wall[1]) or p.y > float(spec.wall[3]) + 10.0: return
	var way: float = signf(float(her.axis()))
	var edge: float = float(spec.wall[0]) - p.x if way > 0.0 else p.x - float(spec.wall[2])
	if way == 0.0 or edge < -4.0 or edge > 16.0 or absf(her.velocity.x) > 40.0: return
	_leant = 0.0
	_look = maxf(_look, 1.3)
	_seen = 0.5                                                # 链子从头抖一阵
	law.sfx("tools_clink")

## 过秤，一轮一轮
func _work(dt: float, here: bool) -> void:
	var was := _t
	_t += dt * _rate()
	if _free:                                      # 闸松了没演完就退出的：回来等她走近，直接去抓那两袋
		lift = 0.0
		_t = 7.0
		_ta = _t
		if here:
			_held = [0, Vector2.ZERO, 0]
			_held_arm = ["", 0, false]
			_go(REACT)
			_st = 0.8
		return
	if was < 13.0 and _t >= 13.0:
		_clang = 0.0
		if here: law.sfx("tools_clink")
	_t = fposmod(_t, float(spec.idle[-1].t))
	lift = _rest()
	if _loaded(): _hurry = false
	_ta_left -= dt
	if _rate() == 1.0 or _ta_left <= 0.0:
		_ta = _t
		_ta_left = 0.1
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

## 松过几道，空着的时候秤砣低一点；两袋压上去照样碰得到爪子
func _rest() -> float:
	var up: float = _idle(_t)
	return up + _drop * (1.0 - clampf(up / float(spec.travel), 0.0, 1.0))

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
	law.let_see(Vector2(120.0 if main.player.position.x - home.x < float(spec.at) else -150.0, 0.0), 2.0)      # 牌坊底下空了，等着的人往里走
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
		var cell := Vector2(_kit["袋_一"]["格"][0], _kit["袋_一"]["格"][1])
		PIXEL_TURN.spin(self, _pics["袋_一"], Rect2(Vector2(cell.x, 0), cell), Vector2(13, 14), Vector2(roundf(x - 1.0), roundf(y - 9.0)), k)

## 松闸的时候扔开的那一袋：攥在手里的往西抡出去；搁在盘上的，盘子一跳，从前沿滚下来（画在盘子前面）。落地歪一下，一直在那儿，等它倒下来压住
func _draw_flung(front: bool) -> void:
	if state < REACT or _held[0] < 1 or front == bool(_held_arm[2]): return
	var k: float = clampf((floorf(_st * 10.0) / 10.0 - 0.4) / 0.5, 0.0, 1.0) if state == REACT else 1.0
	var to: Vector2 = Vector2(6052, 399) if front else EDGE + Vector2(-26, 0)
	var from: Vector2 = Vector2(float(spec.pan.x) + 14.0, float(spec.pan.y) + lift + _sag()) if front else _gripped(_held_arm)
	var lean: int = _held[2] if k <= 0.0 else 1 if k < 1.0 or state == REACT and _st < 1.1 else 0
	_sack(Vector2(lerpf(from.x, to.x, k), lerpf(from.y, to.y, k * k) - 18.0 * sin(k * PI)), _held[0], lean)

## 两回中间，地上等着过秤的：刚放回去的慢慢收走，下一份慢慢搁上来，不是一下没了、一下有了
func _draw_waiting() -> void:
	if state == WORK or state == FILL: if _arm()[0] != "": return
	if state != REACT or _st < 0.8:
		var last: bool = _ta >= 16.0
		var u: float = (_ta - 16.0) / 6.0 if last else (_ta - 6.0) / 3.0
		if u >= 0.0 and u <= 1.0 and _held[0] < 1:
			var gone: float = 1.0 - smoothstep(0.15, 0.4, u)
			var next: float = smoothstep(0.6, 0.85, u)
			var fade: float = 1.0 - smoothstep(0.0, 0.3, _st) if state == REACT else 1.0
			if gone > 0.0: _sack(EDGE, 2 if last else 1, 0, gone * fade)
			if next > 0.0: _sack(EDGE, 1 if last else 2, 0, next * (fade if last else 1.0))
			if state == REACT and not last and next > 0.0: return
	if state == REACT and _st < 0.8: _sack(EDGE, 2, 0, smoothstep(0.1, 0.7, _st))          # 它慌了要抓的那两袋

func _draw_sacks() -> void:
	_draw_slid()
	_draw_waiting()
	_draw_flung(false)
	var b := _bag()
	if b[0] > 0: _sack(b[1], b[0], b[2])

## 袋底正中放在 at。lean：-1 往右甩，1 往左拖
func _sack(at: Vector2, n: int, lean := 0, a := 1.0) -> void:
	var what: String = "袋_一" if n < 2 else "袋_两"
	var q: Dictionary = _kit[what]
	_cell(what, lean + 1, at - Vector2(q["心"][0], q["心"][1]), a)

## 零件里的第 i 格，左上角放在 at（_put 是放在 零件.json 写的地方）
func _cell(what: String, i: int, at: Vector2, a := 1.0) -> void:
	var q: Dictionary = _kit[what]
	var size: Vector2 = Vector2(q["格"][0], q["格"][1])
	var row: int = floori(i / float(q["列"]))
	draw_texture_rect_region(_pics[what], Rect2(at.round(), size), Rect2(Vector2(i - row * int(q["列"]), row) * size, size), Color(1, 1, 1, a))

## 胳膊现在放哪张的第几格。空的 = 收在肚子底下
func _arm() -> Array:
	if state == SLAM and not main.flag(all.tap.flag): return ["小钩_两袋", 20 + int(_st * 10.0)]          # 刚放上盘，松手
	if state >= SNAP and state != REACT: return ["", 0]
	if state == REACT:
		if _st >= 0.8: return ["小钩_两袋", mini(int((_st - 0.8) / 1.8 * 20.0), 19)]
		var from: int = _held_arm[1]
		if _held_arm[0] == "" or _st < 0.4: return _held_arm
		var k: float = (_st - 0.4) / 0.4
		var last: int = int(_kit[_held_arm[0]]["几格"]) - 1
		if from <= 8: return [_held_arm[0], int(from * (1.0 - k))]              # 还在地上：从来的路缩回去
		if from >= last - 6: return [_held_arm[0], from + int((last - from) * k)]
		return [_held_arm[0], [24, 25, last, 0][clampi(int(k * 4.0), 0, 3)]]          # 举在半空：直接收上去
	if _ta < 6.0: return ["小钩_一袋", mini(int(_ta * 10.0), 59)]
	if _ta >= 9.0 and _ta < 16.0: return ["小钩_两袋", mini(int((_ta - 9.0) * 10.0), 69)]
	return ["", 0]

## 袋子：[几袋, 袋底在哪, 怎么歪]。0 = 没有。拿在手里的时候一格一格跟着爪子，放在盘上跟着盘子
func _bag() -> Array:
	var on := Vector2(float(spec.pan.x) + 14.0, float(spec.pan.y) + lift + _sag())
	if state >= FALL: return [0, on, 0]                         # 滑下去了，见 _draw_slid()
	if state == SLAM: return [0 if water > 0.0 or main.flag(all.tap.flag) else 2, on, 0]
	if state == SNAP or state == REACT and _st < 0.8: return [0, on, 0]
	var a: Array = _arm()
	if a[0] == "": return [0, on, 0]
	var n: int = 1 if a[0] == "小钩_一袋" else 2
	if state != REACT and a[1] >= 20 and a[1] < (45 if n == 1 else 55): return [n, on, 0]
	var f: Dictionary = _kit[a[0]]["逐格"][a[1]]
	return [n, _gripped(a), int(f["歪"])]

## 攥在爪子里的袋子，袋底在哪。爪子跟着它的身子一起一伏，提离了地的袋子也一样；还搁在地上的不动
func _gripped(a: Array) -> Vector2:
	var f: Dictionary = _kit[a[0]]["逐格"][a[1]]
	return Vector2(f["袋"][0], minf(float(f["袋"][1]) + _sag(), EDGE.y))

func _draw_arm(sag: Vector2) -> void:
	var a: Array = _arm()
	if a[0] == "": _put(self, "小钩_收着", 0, sag)
	else: _put(self, a[0], a[1], sag)

## 爪子夹在袋子外面、秤盘后面
func _draw_claw(sag: Vector2) -> void:
	var a: Array = _arm()
	var rest: Dictionary = _kit["小钩_收着"]
	var at: Array = rest["收着的爪"]
	var i: int = int(rest["爪格"])
	if a[0] != "":
		var f: Dictionary = _kit[a[0]]["逐格"][a[1]]
		at = f["爪"]
		i = 0 if state == REACT and _st >= 0.4 and _st < 0.8 and _held_arm[2] else int(f["爪格"])      # 扔的时候张到最开
	var q: Dictionary = _kit["小爪"]
	_cell("小爪", i, Vector2(at[0], at[1]) - Vector2(q["心"][0], q["心"][1]) + sag)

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
	UI_TEXT.bubble(_bubble, s, head - Vector2(0, 4), a)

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
		if _dribble < 1.0: d = int(_dribble * 1000.0 / float(_kit["滴水"]["毫秒"]))
		if d < int(_kit["滴水"]["几格"]): _put(self, "滴水", d)
		var turn: float = _rod()
		if turn > 0.05:                                       # 方头转过去：亮的那一面从右边让到左边，转到斜角时宽出一格
			var o: Vector2 = Vector2(_kit["水嘴"].at[0], _kit["水嘴"].at[1]) + Vector2(26, 11)
			var edge: int = 3 - roundi(turn * 3.0)
			for k in 4: draw_rect(Rect2(o + Vector2(k, 1), Vector2.ONE), ROD[0] if k < edge else ROD[1])
			if turn > 0.25 and turn < 0.8:
				draw_rect(Rect2(o + Vector2(4, 0), Vector2.ONE), ROD[2])
				draw_rect(Rect2(o + Vector2(4, 1), Vector2.ONE), ROD[1])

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
		_draw_rope(0.0, fell)
		_draw_coils(fell)
		_put(self, "木闸", 0, Vector2(0, minf(fell, 92.0)))
	elif _loose < 0.0 and state != SNAP and (_slack > 0.04 or _twang < 0.7):      # 耷拉着、弹着：木闸是图，绳子自己画
		_put(self, "木闸", 0, sag)
		_draw_rope(sag.y, 0.0)
		_draw_coils()
	elif _loose < 0.0:
		_put(self, "木闸_带绳", 3 if state == SNAP else 1 + _turn("流水") % 2 if lift > 20.0 else 0, sag)
		_draw_coils()
	else:
		var down: float = 330.0 * _loose * _loose
		_draw_coils()
		if down >= 46.0: _put(self, "木闸_带绳", 5)
		else:                                                    # 上半截还挂着，下半截带着绳子掉
			_put(self, "木闸_带绳", 4, Vector2.ZERO, Color.WHITE, Rect2(0, 0, 140, 38))
			_put(self, "木闸_带绳", 4, Vector2(0, down), Color.WHITE, Rect2(0, 38, 140, 106))
	if smoke > 0.0: _put(self, "闸烟", _turn("闸烟"), Vector2(0, -20.0 * maxf(_loose, 0.0)), Color(1, 1, 1, smoke))

## 木闸到桩的那根绳子：绷着的样子往下坠一截。fell：木闸掉下去几像素了
func _draw_rope(down: float, fell: float) -> void:
	var from: float = float(TAUT[0][0])
	var wide: float = float(TAUT[-1][0]) - from
	var deep: float = _slack * (10.0 + 5.0 * minf(_off, 2))
	var hum: float = 3.0 * sin(_twang * 70.0) * exp(-6.0 * _twang)
	var i: int = 0
	var last: int = -1
	for x: int in range(int(from), int(from + wide) + 1):
		if x > int(TAUT[i + 1][0]) and i < TAUT.size() - 2: i += 1
		var u: float = (x - from) / wide
		var y: float = lerpf(float(TAUT[i][1]), float(TAUT[i + 1][1]), (x - float(TAUT[i][0])) / (float(TAUT[i + 1][0]) - float(TAUT[i][0])))
		var at: int = roundi(minf(y + down * (1.0 - u) + deep * 4.0 * u * (1.0 - u) + hum * sin(PI * u) + fell, 398.0))
		var top: int = at if last < 0 else mini(at, last + 1) if at > last else at
		var tall: int = maxi(at - top + 1, 1) if last < 0 or at >= last else maxi(last - at, 1)
		draw_rect(Rect2(x, top, 1, tall), HEMP[2 if sin(x * 0.13) > 0.45 else 1])
		# 绷着试拽：一股震动从手边传到轮子，眼神跟过去。
		if _strain < 0.5 and absf(u - 1.0 + _strain * 2.0) < 0.065:
			draw_rect(Rect2(x, at - 1, 1, 2), Color("f7c584"))
		last = at

## 桩上还绕着几道，和松出来垂着的绳头
func _draw_coils(fell := 0.0) -> void:
	var left := int(ROPE.turns) - _off
	var pulling: bool = _untie.get("st", "") == "pull" and not _untie.hard
	var progress := clampf(float(_untie.t) / float(ROPE.pull), 0, 1) if pulling else 0.0
	# 闩桩上的横木托住三道绳结，抽掉以后还留在桩上。
	draw_rect(Rect2(6135,346,21,6), Color("33181a"))
	draw_rect(Rect2(6136,347,19,3), Color("83462a"))
	draw_rect(Rect2(6136,346,17,1), Color("be8050"))
	draw_rect(Rect2(6153,348,1,2), Color("442122"))
	for i in left:
		var active := i == left - 1
		var at := Vector2(6138 + 6 * i, 349)
		var loop := 3.0 + (5.0 if active else 2.0) * clampf(_slack,0,1)
		if active:
			at.x += roundf(progress * 7.0)
			loop += progress * 8.0
		var tip := at + Vector2(roundf(_slack * sin(_clock * 4 + i)), roundf(loop))
		var ink := Color("472021")
		PIXEL_TURN.bar(self, at - Vector2(2,3), tip, 3, ink)
		PIXEL_TURN.bar(self, at - Vector2(1,3), tip, 2, Color("c9763b"))
		PIXEL_TURN.bar(self, at + Vector2(2,-3), tip + Vector2.RIGHT, 2, ink)
		PIXEL_TURN.bar(self, at + Vector2(2,-3), tip, 1, Color("ffcb79"))
		draw_rect(Rect2(at - Vector2(2,1), Vector2(5,3)), ink)
		draw_rect(Rect2(at - Vector2(2,1), Vector2(4,2)), Color("f4a84d"))
		draw_rect(Rect2(tip, Vector2(2,3)), Color("b23b23"))
		draw_rect(Rect2(tip, Vector2(1,2)), Color("ff9950"))
	var x0: float = 6146.0
	for k: int in roundi(_tail):                              # 接着图里那截往下长，越往下晃得越多
		var x1: float = x0 + roundf(1.4 * sin(_clock * 1.7) * k / 24.0)
		draw_rect(Rect2(x1, minf(366.0 + k + roundf(fell), 398.0), 1, 1), HEMP[2])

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
	_put(self, "腿_西", 0, Vector2(-float(_kit["铁链_抖"]["腿往西拽"][r]) if r >= 0 else 0.0, 0))
	_put(self, "腿_东")
	_draw_arm(sag)
	_put(self, "桩")
	_put(self, "水槽")
	_put(self, "车轮", _wheel_i(lift / float(spec.wheel_r) + _whirl + (PI * smoothstep(0.0, 0.5, _st) if state == REACT else 0.0)), sag)
	var up := roundf(lift)
	_put(self, "秤砣", _near(_kit["秤砣"]["扭"], 0.16 * sin(TAU * _clock / 8.0)), sag + Vector2(0, -up))
	_ropes(sag, up)
	_put(self, "吊架", 0, sag)
	_draw_brake(sag)
	var pan := sag + Vector2(0, up)
	_draw_stream(float(_kit["过桥的水缸"].at[1]) + pan.y + 2.0)
	_put(self, "过桥的水缸", _jug_i(), pan)
	_draw_sacks()
	_draw_claw(sag)
	_put(self, "秤盘", 0, pan)
	_draw_flung(true)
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
	_put(self, "车轮", _wheel_i(_spin + _whirl + float(spec.travel) / float(spec.wheel_r)), hung)
	return i

func _draw_fall() -> void:
	var i: int = _draw_gate()
	_draw_waiting()
	_draw_flung(false)
	_draw_flung(true)
	_put(self, "倒_后", i)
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
	if state == WORK and _fuss < 1.7:                                            # 松了一道：先瞪轮子，再看绳子那头
		var d: Vector2 = ((Vector2(spec.wheel[0], spec.wheel[1]) if _fuss < 0.9 else Vector2(all.brake.cleat[0], all.brake.cleat[1])) - from).normalized()
		return [d.x, d.y, 0.96, 0.55]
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

func jar_rect() -> Rect2:
	var size: Vector2 = (load(JAR) as Texture2D).get_size()
	return Rect2(_jar_at() - Vector2(floorf(size.x / 2), size.y - 1), size)

func tap_rect() -> Rect2:
	var q: Dictionary = _kit["水嘴"]
	return Rect2(home + Vector2(q.at[0], q.at[1]), Vector2(q["格"][0], q["格"][1]))

func brake_rect() -> Rect2:
	return Rect2(_grip() - Vector2(17,12), Vector2(32,36))
