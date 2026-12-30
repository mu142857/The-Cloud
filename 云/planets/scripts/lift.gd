extends Node2D
## 吊篮：水罐当配重，自己一上一下运货。趁它到齐平跳进去，坐着走，跳出来；跳空了落在下面：两扇会让路的草席帘子，和右边一只固定的小兜。
##   【接进凉沟了（lianggou.gd 的 _build_lift），还没在 Godot 里跑过，跑过了删掉这句。】手感在 tools/lift_sim.py 里调的，算法一段段对应，改一边要改另一边。
##   手感的数、摆在哪、哪几只轮子、绳子怎么绕 → data/lift.json。多一只就在 places 里多写一项，不用改这里。
##   零件 → 图.png、件.json（云/tools/sand_town/凉沟/吊篮/画.py 出的）。
##   小兜是一座没有板的软吊桥（hang.gd 的 Bridge），两扇帘子也由它报沉多少，都挂在 hang.things 里，所以人画低几像素归 hang.gd 管。
##
## 用法：var l := LIFT.new(); 放人的那一层.add_child(l); l.build(area, "凉沟码头", 零件文件夹, 沟的 (0,0) 在世界哪里, hang, 架子放哪层 z)
## 人：只用 player 的位置、速度和 carried / carry_fn，不认长相。外形要是有 in_basket(缩了几成, 离筐底多高) 就叫它，没有就放旧章鱼的格子。
## 警察：unseen() = 她在筐里、草帘盖严了，灯照下来看不见。

signal sound(what: String, loud: float)          # 一下子的声音，loud 0～1
signal boarded
signal left_basket

const WIND := preload("res://planets/scripts/wind.gd")
const DATA := "res://planets/data/lift.json"
const HANG := preload("res://planets/scripts/hang.gd")
const GUEST := preload("res://planets/scripts/lift_guest.gd")
const EDGE := 60.0                               # 镜头外多远还画
const FRONT := 28.0                              # 筐口半宽，歪的时候按它算
const ROPE_DARK := Color8(107, 66, 40)
const ROPE_MID := Color8(140, 92, 54)
const ROPE_LIT := Color8(186, 136, 84)
const ROPE_EDGE := Color8(222, 180, 122)         # 粗绳朝太阳的那条边
const ROPE_DEEP := Color8(78, 45, 31)            # 拉木杆的那根，最细最暗
const WATER_DARK := Color8(196, 170, 132)
const WATER := Color8(236, 214, 172)
const WATER_LIT := Color8(255, 246, 214)
const SUN_X := 2655.0                            # 绳子朝哪边亮
const JUMP_V := 310.0                            # 和 player.gd 的 JUMP_V、RUN_SPEED、GRAVITY 一样
const RUN := 150.0
const FALL_G := 980.0
const DRY := Color(1.2, 1.15, 1.08)               # 没水沾着，轮子晒得发白

var area: Node2D
var main: Node
var player: CharacterBody2D
var hang: Node2D
var mat: Mat
var voice := Voices.new()
var spot := {}                                   # places 里的这一项
var r := {}                                      # rules
var parts := {}
var tex: Texture2D
var long := 0.0
var _back := Node2D.new()                        # 架子、轮子、筐的后壁、货：在人后面
var _front := Node2D.new()                       # 草帘、筐的前帮、草席兜：在人前面

# 机器
var s := 0.0                                     # 放出去多长绳：0 = 齐平，long = 到底
var v := 0.0
var side := 0                                    # 停在哪头（走着的时候是刚离开的那头）
var goal := 0
var wait := 0.0                                  # 还要停多久
var warn := 0.0                                  # 刹车抬起来了，还要绷多久才动
var called := false
var lever := 0.0
# 筐：绳头底下挂着的一个重物
var b := 0.0                                     # 上下弹了几像素
var bv := 0.0
var x := 0.0                                     # 往旁边荡几像素
var xv := 0.0
var a := 0.0                                     # 歪几像素
var av := 0.0
var bend := 0.0                                  # 梁头弯了几像素
var bendv := 0.0
var slack := 4.0
var hum := 0.0
var jx := 0.0
var jv := 0.0
var t := 0.0
var cargo := 0                                   # 装的什么：0 往上走的粮，1 往下走的菜
var crushed := 0                                 # 瓜烂了
var bell := 0.0                                  # 铃晃了几度
var bellv := 0.0
var tug := 0.0                                   # 拉手正被往下拉
var near := false                                # 她在拉手跟前
# 人
var daze := 0.0                                  # 跳歪了、砸狠了：还要多久才站得稳
var on := false                                  # 站在筐底上了
var guest := 0.0                                 # 别人坐在筐里，1 = 坐着。见 lift_guest.gd
var falling := false                             # 刚进筐口，还没落到底
var rx := 0.0                                    # 站在筐里哪儿
var rv := 0.0
var up := 0.0                                    # 离筐底还有多高
var upv := 0.0
var crouch := 0.0                                # 缩了几成
var cover := 0.0                                 # 草帘盖了几成
var shut := 0.0                                  # 盖严了多久
var wind := 0.0                                  # 起跳前蹲一下
var pass_t := 0.0                                # 刚跳出来，这么久不再接她
var was := -999.0                                # 上一步脚离筐底多高（负的 = 在上面）
var grains: Array = []                           # [位置, 速度, 还剩几秒, 颜色]
var rng := RandomNumberGenerator.new()
var stats := {"us": []}
var _seen := false
var dry := false                                 # 渠里没水：罐子是空的，筐停在上头不动。看 places 里的 needs
var _dry_pic: Texture2D
var _tilt := Vector2.ZERO                          # 空罐子翻过来第几格、翻得多快
var _landed := true                              # 这一滴已经落进罐子了
var _in_t := 0.0                                 # 没水时，她在筐里站稳几秒了

func build(ar: Node2D, place_name: String, folder: String, at: Vector2, hanging: Node2D = null, back_z := 0) -> void:
	area = ar
	main = ar.main
	player = main.player
	hang = hanging
	process_physics_priority = -5                # 先算筐，player 再按它站
	var book: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	r = book.rules
	spot = place_of(book.places, place_name)
	position = at + Vector2(spot.move[0], spot.move[1])
	parts = JSON.parse_string(FileAccess.get_file_as_string(folder + "/件.json")).parts
	tex = load(folder + "/图.png")
	long = float(spot.long)
	if spot.has("needs") and ResourceLoader.exists(folder + "/干.png"): _dry_pic = load(folder + "/干.png")
	side = 1 if str(spot.get("start", "bottom")) == "bottom" else 0
	goal = side
	s = long * side
	wait = float(r.stay[side])
	slack = float(r.slack)
	_back.name = "后"
	_back.z_index = back_z
	_back.draw.connect(_draw_back)
	add_child(_back)
	_front.name = "前"
	_front.z_index = 1
	_front.draw.connect(_draw_front)
	add_child(_front)
	voice.name = "声音"
	add_child(voice)
	voice.host = main
	voice.build(book.sounds)
	if spot.has("guest"):
		var g: Node = GUEST.new()
		g.lift = self
		g.q = spot.guest
		g.name = "坐吊篮的人"
		add_child(g)
	if spot.has("mat") and hang:
		mat = Mat.new()
		mat.host = hang
		mat.lift = self
		mat.r = book.mat
		mat.take(spot.mat, Vector2(spot.move[0], spot.move[1]))
		hang.things.append(mat)

## 「like」= 照着哪一处搬过来，「move」= 整套挪多少，别的写了什么就换什么，写 null 就是不要那一样
static func place_of(places: Dictionary, n: String) -> Dictionary:
	var own: Dictionary = places[n]
	var out: Dictionary = place_of(places, own.like) if own.has("like") else {"move": [0, 0]}
	for k: String in own:
		if own[k] == null: out.erase(k)
		else: out[k] = own[k]
	return out

# ---------------------------------------------------------------- 问它的
func soft() -> float: return 1.0 + s / float(r.len)
func rest() -> float: return float(r.sink) * (1.0 if on or guest > 0.0 else 0.0) * soft()
func floor_y() -> float: return float(spot.floor) + s + b
func mid() -> float: return float(spot.x) + x
func inside() -> bool: return on or falling
## 缩在筐里、草帘盖严了：从上头照下来看不见
func unseen() -> bool: return on and cover > 0.92
func water() -> float: return clampf(wait / float(r.stay[0]), 0.0, 1.0) if side == 0 and wait > 0.0 else 0.0
func fill() -> float: return 1.0 if side == 1 and wait > 0.35 else 0.0

## 站在哪一头的绞盘边：0 上、1 下、-1 不在
func at_call() -> int:
	if inside() or player.state != "ground" or player.carried or player.locked or player.frozen: return -1
	for c: Array in spot.get("calls", []):
		var d := player.position - position - Vector2(c[0], c[1])
		if absf(d.x) < 18.0 and absf(d.y) < 14.0 and can_call(int(c[2])): return int(c[2])
	return -1

## 她不在筐里，筐没停在这头，也还没被叫过。已经在往这头走的也能叫，催它快点
func can_call(to: int) -> bool:
	if inside() or (called and goal == to): return false
	if dry: return to == 1 and tug <= 0.0          # 底下能拉铃，拉了也不来
	return not (side == to and s == long * to and (wait > 0.0 or warn > 0.0))

## 站在那一头叫它过来：走着的掉头，停着的不等水满
func call_to(to: int) -> void:
	if not can_call(to): return
	if dry:
		bellv += float(r.bell.pull)
		tug = 1.0
		hum = float(r.hum_most)
		_say("陶铃")
		return
	if wait > 0.0:
		wait = 0.0
		warn = float(r.warn)
		_say("绷紧")
	elif v != 0.0 and goal != to:
		_jolt(60.0)
		hum = float(r.hum_most)
	goal = to
	called = true
	bellv += float(r.bell.pull)
	tug = 1.0
	_say("刹车松开")
	_say("陶铃")

func _say(what: String, loud := 1.0) -> void:
	sound.emit(what, loud)
	if _seen or inside(): voice.hit(what, loud)

# ---------------------------------------------------------------- 每个物理帧
func _physics_process(dt: float) -> void:
	var t0 := Time.get_ticks_usec()
	if spot.has("needs") and dry == main.flag(str(spot.needs)): _water_gone(not dry)
	var view := Rect2(main.cam_pos - position, main.VIEW).grow(EDGE)
	var here := view.intersects(_box())
	if here and not _seen: _greet(view)
	_seen = here
	var from: Vector2 = player.feet() - position
	near = not inside() and player.state == "ground" and absf(from.x - float(spot.calls[0][0])) < float(r.bell.near) and absf(from.y - float(spot.calls[0][1])) < 14.0 if spot.has("bell") else false
	_people(dt)
	step(dt)
	if mat: mat.gates(dt)
	visible = here
	if here:
		_dust(dt)
		_back.queue_redraw()
		_front.queue_redraw()
	elif not grains.is_empty(): grains.clear()
	var heard := 1.0 if here or inside() else 0.0
	# 轮子、罐子、水管都在上头：绳放得越长听得越远，轮子声顺着绳子还传得下来一点
	var far := 1.0 - smoothstep(240.0, 900.0, absf(from.y - float(spot.rope[1])))
	voice.want("滑轮", absf(v) / 146.0 * heard * maxf(far, 0.35 if inside() else 0.12), 0.75 + 0.35 * minf(absf(v) / 146.0, 1.6))
	voice.want("绳子吱呀", clampf(absf(xv) / 34.0 + absf(bv) / 60.0, 0.0, 1.0) * heard)
	voice.want("接水", fill() * heard * far, 1.3 - 0.4 * clampf(wait / float(r.stay[1]), 0.0, 1.0))      # 罐子越满，音越高
	voice.want("放水", sqrt(water()) * heard * far)
	if spot.has("dry"):
		if dry: _drip(far)
		_tilting(dt)
	voice.want("风", clampf(s / long * 1.3, 0.0, 1.0) if on else 0.0)
	stats.us.append(Time.get_ticks_usec() - t0)
	if stats.us.size() > 20000: stats.us = stats.us.slice(10000)

## 从架子顶到筐底、到兜
func _box() -> Rect2:
	var rect := Rect2(float(spot.x) - 60.0, float(spot.rope[1]) - 40.0, 120.0, floor_y() - float(spot.rope[1]) + 60.0)
	if spot.has("box"): rect = rect.merge(Rect2(spot.box[0], spot.box[1], spot.box[2], spot.box[3]))
	return rect

## 她刚走近，筐又不在这一屏：挪到再过几秒就上来的地方，免得干等。看得见的时候绝不挪
func _greet(view: Rect2) -> void:
	if dry or not spot.has("greet") or inside() or view.has_point(Vector2(mid(), floor_y() - 30.0)): return
	var f := player.position.y - position.y
	if absf(f - float(spot.floor)) > 200.0 or s < float(spot.greet): return
	s = float(spot.greet)
	v = -float(r.up[0])
	side = 1
	goal = 0
	wait = 0.0
	warn = 0.0
	lever = 1.0

func step(dt: float) -> void:
	t += dt
	daze = maxf(daze - dt, 0.0)
	var v0 := v
	_engine(dt)
	var acc := (v - v0) / dt
	# 上下弹：绳头怎么加速，筐晚半拍跟上，所以起步先坠一点、到头冲过一点再回来
	var load_n := 1.0 if on or guest > 0.0 else 0.0
	var w := float(r.freq) / sqrt((1.0 + float(r.heavy) * load_n) * soft()) * TAU
	bv += (-w * w * (b - rest()) - 2.0 * float(r.damp) * w * bv - acc) * dt
	b += bv * dt
	var most := float(r.most)
	if absf(b - rest()) > most:
		b = rest() + clampf(b - rest(), -most, most)
		bv *= 0.3
	# 荡：绳越长荡得越慢
	w = sqrt(float(r.g) / (floor_y() + 20.0 - float(spot.rope[1])))
	# 风：平时自己轻轻晃，一阵风过来往右推，和布、草、沙是同一阵
	var gust := float(r.wind) * (0.35 * sin(t * 0.7) + 1.8 * WIND.gust(WIND.now, position.x + mid()) * WIND.still) * w * w
	xv += (-w * w * x - 2.0 * float(r.sway_damp) * w * xv + gust) * dt
	x = clampf(x + xv * dt, -float(r.sway_most), float(r.sway_most))
	if spot.has("wall") and floor_y() > float(spot.wall[0]) and floor_y() < float(spot.wall[1]) and x < float(spot.wall[2]):      # 齐平时往里荡，磕在码头板上
		if xv < -9.0:
			_say("碰到码头", clampf(-xv / 60.0, 0.1, 1.0))
			_jolt(xv * 0.3)
		x = float(spot.wall[2])
		xv = maxf(-xv * 0.35, 0.0)
	if mat and mat.held and absf(x) > float(r.gate.hold):         # 夹在两扇帘子中间
		x = signf(x) * float(r.gate.hold)
		xv *= -0.2
	var q: Vector2
	if spot.has("bell"):
		if can_call(0) and fmod(t, float(r.bell.every)) < dt: bellv += float(r.bell.nudge) * (2.0 if near else 1.0)
		q = HANG.Thing.spring(Vector2(bell, bellv), 0.0, r.bell.freq, r.bell.damp, dt)
		bell = clampf(q.x, -36.0, 36.0)
		bellv = q.y
		tug = maxf(tug - dt / 0.45, 0.0)
	q = HANG.Thing.spring(Vector2(a, av), float(r.lean) * rx / float(r.room) * load_n - clampf(xv * 0.03, -1.2, 1.2), r.lean_freq, r.lean_damp, dt)
	a = clampf(q.x, -4.6, 4.6)
	av = q.y
	# 绳子吃多少劲 → 横着那段垂多少、梁头弯多少
	var pull := clampf(0.55 + 0.55 * load_n + (b - rest()) * 0.11 + 0.5 * lever, 0.05, 3.0)
	slack += (maxf(float(r.slack) * exp(-float(r.taut) * pull), 0.3) - slack) * minf(dt * 16.0, 1.0)
	q = HANG.Thing.spring(Vector2(bend, bendv), float(r.bend) * (pull - 0.55), r.bend_freq, r.bend_damp, dt)
	bend = clampf(q.x, -1.4, 2.4)
	bendv = q.y
	hum *= exp(-float(r.hum_slow) * dt)
	q = HANG.Thing.spring(Vector2(jx, jv - acc * 0.004), 0.0, 0.8, 0.08, dt)
	jx = q.x
	jv = q.y

## 水罐这台机器：停着等水 → 刹车抬起、绳子绷直 → 走 → 快到头刹车，最后咬死那一下
func _engine(dt: float) -> void:
	if dry:
		_stuck(dt)
		return
	if wait > 0.0:
		wait -= dt
		lever = maxf(lever - dt / 0.10, 0.0)
		if wait <= 0.0:
			goal = 1 - side
			warn = float(r.warn)
			_say("刹车松开")
			_say("绷紧")
		return
	if warn > 0.0:
		var last := warn
		warn -= dt
		lever = minf(lever + dt / 0.30, 1.0)
		var bite := float(r.warn) - 0.30
		if last > bite and warn <= bite:         # 刹车一离开鼓，绳子吃上劲：架子吱一声，筐挪一下
			_jolt(38.0)
			bv += -10.0 if side == 1 else 7.0
		return
	var to := long * goal
	var way := 1.0 if to > s else -1.0
	var fast := float(r.call) if called else 1.0
	var top := float((r.down if way > 0.0 else r.up)[1 if on else 0]) * fast
	var go := float(r.go) * (maxf(2.2, fast) if v * way < 0.0 else fast)
	v = move_toward(v, way * top, go * dt)
	var most := sqrt(2.0 * float(r.stop) * fast * absf(to - s)) + float(r.bite)
	if v * way > most: v = way * most
	s += v * dt
	if (s < 0.0 or s > long) and v * way < 0.0:  # 快到头被叫回去，来不及掉头：到头为止
		s = clampf(s, 0.0, long)
		v = 0.0
		return
	if (to - s) * way > 0.0: return
	s = to
	var k := absf(v)
	v = 0.0
	side = goal
	called = false
	wait = float(r.stay[side])
	_say("到头一顿")
	_swap()
	_jolt(k * 1.5 * (1.5 if on else 1.0))
	xv += k * 0.28

## 水没了：筐停在上头，刹车咬着。水回来：罐子里有水了，照常放水、往下走
func _water_gone(on_: bool) -> void:
	dry = on_
	wait = 0.0 if dry else float(r.stay[0])
	if not dry: return
	s = 0.0
	v = 0.0
	side = 0
	goal = 0
	warn = 0.0
	called = false
	cargo = 1
	crushed = 0

## 陶管攒出来的那一滴，落进空罐子的那一刻响一声。画在 _draw_jar()
func _drip(far: float) -> void:
	var u := fmod(t, float(spot.dry.drip))
	var y := float(spot.jar.top) + (long - s) / float(spot.jar.per)
	var lands := 490.0 * u * u >= y - float(spot.jar.spout[1])
	if lands and not _landed and far > 0.0: _say("滴水", far)
	_landed = lands

## 她一坠，罐绳一扯，空罐子轻，在提梁里翻过来，罐口朝着她，看得见干的罐底；她走了再翻回去。晃两下才停
func _tilting(dt: float) -> void:
	if not spot.dry.has("tip"): return
	var q: Dictionary = spot.dry.tip
	var to: float = float(q.hold) if dry and s > 0.0 and _in_t > float(r.slip_wait) else 0.0
	if _tilt.x == to and _tilt.y == 0.0: return
	if _tilt.x != to and _tilt.y == 0.0: _say("空罐子翻")
	var w: float = TAU * float(q.freq)
	var was: float = _tilt.x
	_tilt.y += (w * w * (to - _tilt.x) - 2.0 * float(q.damp) * w * _tilt.y) * dt
	_tilt.x += _tilt.y * dt
	var last: float = float(q.cells) - 1.0
	if _tilt.x < 0.0 or _tilt.x > last:                 # 正过来磕在提梁上；翻过头被绳络兜住
		if absf(_tilt.y) > 3.0: _say("空罐子磕")
		_tilt.x = clampf(_tilt.x, 0.0, last)
		_tilt.y *= -0.25
	if to > 0.0 and was < 3.0 and _tilt.x >= 3.0:
		_crumbs(Vector2(float(spot.jar.x) - 8.0, float(spot.jar.top) + (long - s) / float(spot.jar.per) + 6.0), 5)      # 干水垢掉出来
	if absf(_tilt.x - to) < 0.04 and absf(_tilt.y) < 0.2: _tilt = Vector2(to, 0.0)

## 没水：人站稳了，她的分量把刹车拽滑了一下，筐坠几像素，轮子转一点又咬住，干木头上掉渣。她走了慢慢收回去
func _stuck(dt: float) -> void:
	_in_t = _in_t + dt if on else 0.0
	var to := float(r.slip) if _in_t > float(r.slip_wait) else 0.0
	lever = move_toward(lever, 0.5 if v > 0.0 else 0.0, dt / 0.1)
	if s == to: return
	var way := signf(to - s)
	if s == 0.0 and v == 0.0: _say("绷紧", 0.8)
	v = move_toward(v, way * (60.0 if way > 0.0 else 14.0), 240.0 * dt)
	s += v * dt
	if (to - s) * way > 0.0: return
	s = to
	if way > 0.0:
		_say("咬住")
		_jolt(v * 1.2)
		xv += v * 0.2
		for q: Dictionary in spot.wheels: _crumbs(Vector2(q.at[0], float(q.at[1]) + 6.0), 3)
		if spot.has("drum"): _crumbs(Vector2(spot.drum.at[0], float(spot.drum.at[1]) + 14.0), 6)
	v = 0.0

func _crumbs(at: Vector2, n: int) -> void:
	if not _seen: return
	for i in n: grains.append([at + Vector2(rng.randf_range(-6.0, 6.0), rng.randf_range(-3.0, 3.0)), Vector2(rng.randf_range(-6.0, 6.0), rng.randf_range(0.0, 14.0)), rng.randf_range(0.5, 1.0), HANG.DUST[rng.randi() % HANG.DUST.size()]])

## 到头换货：上去的是粮，下来的是菜，烂了的也清掉。只在看不见的那头换；看得见的那头要有人搬，还没有
func _swap() -> void:
	if inside() or guest > 0.0 or Rect2(main.cam_pos - position, main.VIEW).grow(40.0).has_point(Vector2(mid(), floor_y() - 20.0)): return
	cargo = 1 - side
	crushed = 0

## 架子吃了一下：梁头一颤，绳子嗡一下，绑绳里掉灰
func _jolt(k: float) -> void:
	bendv += k * 0.22
	hum = minf(hum + absf(k) * float(r.hum), float(r.hum_most))
	if not _seen or absf(k) <= float(r.dust) * 0.5: return
	for p: Array in spot.jolt:
		for i in int(clampf(absf(k) / float(r.dust), 0.5, 2.4) * 2.0):
			grains.append([Vector2(float(p[0]) + rng.randf_range(-5.0, 5.0), float(p[1]) + 5.0), Vector2(rng.randf_range(-6.0, 6.0), rng.randf_range(0.0, 14.0)), rng.randf_range(0.6, 1.2), HANG.DUST[rng.randi() % HANG.DUST.size()]])

func _dust(dt: float) -> void:
	for i in range(grains.size() - 1, -1, -1):
		var g: Array = grains[i]
		g[1].y += 260.0 * dt
		g[0] += g[1] * dt
		g[2] -= dt
		if g[2] <= 0.0: grains.remove_at(i)

# ---------------------------------------------------------------- 人
func _people(dt: float) -> void:
	pass_t = maxf(pass_t - dt, 0.0)
	if inside():
		if not player.carried or player.carry_fn != Callable(self, "_hold"): _drop_her()      # 半路被别的事接走了（被抓、过场）
		else: _ride(dt)
		return
	crouch = 0.0
	cover = 0.0
	daze = 0.0
	var f: Vector2 = player.feet() - position
	var last := was
	was = f.y - floor_y()
	if mat and player.state == "ground" and not player.carried: _on_mat(f)
	if player.carried or player.state != "air" or pass_t > 0.0:
		if player.state == "ground" and player.tapped("up") and player.axis() == 0:
			var c := at_call()
			if c >= 0: call_to(c)
		return
	if player.velocity.y > 0.0 and absf(f.x - mid()) < float(r.mouth) and last <= -float(r.rim) + 4.0 and was > -float(r.rim):
		_enter(f)
		return
	if absf(f.x - mid()) < float(r.side) and was > -float(r.rim) + 8.0 and was < 40.0:      # 撞在筐帮上
		var out := 1.0 if f.x > mid() else -1.0
		if player.velocity.x * out < -20.0:
			xv += player.velocity.x * float(r.push)
			_say("撞上筐帮", clampf(absf(player.velocity.x) / 150.0, 0.2, 1.0))
		player.position.x = position.x + mid() + out * float(r.side)
		player.velocity.x = out * 26.0
	if spot.has("stay"):                         # 冲过头了：撞在拉木杆的斜绳上，顺着落进兜里
		var p0: Array = spot.stay[0]
		var p1: Array = spot.stay[1]
		if f.y > float(p0[1]) and f.y < float(p1[1]) + 20.0 and f.x > float(p0[0]) - 60.0 and f.x < float(p1[0]) + 24.0:
			var edge := lerpf(p0[0], p1[0], clampf((f.y - 20.0 - float(p0[1])) / (float(p1[1]) - float(p0[1])), 0.0, 1.0)) - 9.0
			if f.x > edge:
				player.position.x = position.x + edge
				player.velocity.x = minf(player.velocity.x, 0.0) - 20.0

## 站在帘子和兜上：两头走不出去；筐快到了就往边上让
func _on_mat(f: Vector2) -> void:
	var m: Dictionary = spot.mat
	if f.x < float(m.left) - 4.0 or f.x > float(m.x1) or absf(f.y - float(m.y)) > 14.0: return
	var to := mat.aside(f.x)
	if to != 0: player.velocity.x = to * float(r.gate.aside)
	var keep := clampf(f.x, float(m.left) + 3.0, float(m.x1) - 8.0)
	if keep == f.x: return
	player.position.x += keep - f.x
	player.velocity.x = 0.0

func _enter(f: Vector2) -> void:
	falling = true
	up = -was
	upv = player.velocity.y
	rx = f.x - mid()
	rv = player.velocity.x
	player.carried = true
	player.carry_fn = _hold
	boarded.emit()

func _ride(dt: float) -> void:
	if falling:
		upv += FALL_G * dt
		up -= (upv - v - bv) * dt
		if up > 0.0: return
		up = 0.0
		falling = false
		on = true
		var way := 1.0 if rx > 0.0 else -1.0
		var hard := upv > float(r.hard)
		if hard or absf(rx) > float(r.edge):         # 跳歪了、砸狠了：站不住
			daze = float(r.daze)
			xv += float(r.shove) * way
			av += 60.0 * way
			_say("站不住")
		if hard and crushed == 0:
			crushed = 1
			_say("瓜砸烂")
		rx = clampf(rx, -float(r.room), float(r.room))
		bv += (upv - v - bv) * float(r.land)
		xv += rv * float(r.push)
		rv = 0.0
		_say("砸进筐", clampf(upv / 420.0, 0.2, 1.0))
		if not dry: _say("绷紧", clampf(upv / 420.0, 0.2, 0.8))      # 没水的时候等坠那一下再吱
		_jolt(upv * 0.5)
		return
	if daze > 0.0:
		rv = 0.0
		return
	var low: bool = player.held("hide") or player.held("down")
	crouch = move_toward(crouch, 1.0 if low else 0.0, dt / 0.22)
	var old := cover
	cover = clampf(cover + (dt if low and crouch > 0.5 else -dt) / float(r.hide), 0.0, 1.0)
	if old == 0.0 and cover > 0.0: _say("拉草帘")
	shut = shut + dt if cover >= 1.0 else 0.0
	if low: rx = move_toward(rx, clampf(rx, r.tuck[0], r.tuck[1]), 40.0 * dt)      # 往中间缩，帘子才盖得住
	if player.tapped("jump") and cover == 0.0 and wind <= 0.0: wind = 0.1
	if wind > 0.0:
		wind -= dt
		if wind <= 0.0:
			_leap()
			return
	var dir := 0.0 if low else float(player.axis())
	if dir != 0.0: player.facing = int(dir)
	var dv := move_toward(rv, dir * float(r.walk_v), 500.0 * dt) - rv
	rv += dv
	xv -= dv * float(r.walk)
	var room := float(r.room)
	if absf(rx + rv * dt) > room: rv = 0.0
	rx = clampf(rx + rv * dt, -room, room)

## 蹬出去：筐被往下、往后推一把；人一走，筐又弹上来
func _leap() -> void:
	var dir := float(player.axis())
	var at := Vector2(mid() + rx, floor_y() - 1.0)
	_drop_her()
	player.place(position + at)
	player.velocity = Vector2(dir * RUN, -JUMP_V + minf(v, 0.0) * 0.5)
	player.buffer_t = 0.0
	player.coyote_t = 0.0
	bv += JUMP_V * float(r.kick)
	xv -= dir * RUN * float(r.push)
	pass_t = 0.25
	was = 0.0
	_say("蹬出去")
	_jolt(JUMP_V * 0.4)
	left_basket.emit()

func _exit_tree() -> void:
	if is_instance_valid(player) and inside(): _drop_her()              # 换星球、关游戏：别让她一直吊着

## 她给挪到别处去了（传送、爬起来重来）：放人
func let_go() -> void:
	if inside() and player.feet().distance_to(position + Vector2(mid() + rx, floor_y())) > 80.0: _drop_her()

func _drop_her() -> void:
	on = false
	falling = false
	crouch = 0.0
	cover = 0.0
	wind = 0.0
	daze = 0.0
	rv = 0.0
	if player.carry_fn == Callable(self, "_hold"):
		player.carried = false
		player.carry_fn = Callable()

## player 每帧叫：站在哪、放哪一格
func _hold() -> void:
	var lift_y := up if falling else 0.0
	var low := maxf(crouch, 0.3 * minf(daze * 4.0, 1.0))         # 站不住的时候身子一矮
	player.position = position + Vector2(roundf(mid()) + roundf(rx), floor_y_drawn() + _skew(rx) - roundf(lift_y))
	if player.look == null: return
	if player.look.has_method("basket_feel"): player.look.basket_feel(rx, x, xv, a, v + bv)      # 筐怎么荡、怎么歪：手扶着沿，身子慢半拍
	if player.look.has_method("in_basket"): player.look.in_basket(low, lift_y)
	elif player.look.has_method("_play"): player.look._play("jump_fall" if falling else "jump_crouch" if wind > 0.0 else "curl" if crouch > 0.3 else "idle", 0)

## 盖严了：每隔几秒把帘子掀开一条缝，左右看一眼。返回帽包第几格
func _peek() -> int:
	var u := fmod(shut, float(r.peek[0])) - float(r.peek[1])
	if u < 0.0 or u > 1.2: return 1
	return 2 if u < 0.1 or u > 1.1 else 3 if u < 0.6 else 4

func floor_y_drawn() -> float: return float(spot.floor) + roundf(s + b)
func mid_drawn() -> float: return float(spot.x) + roundf(x)
func _skew(q: float) -> float: return roundf(a * q / FRONT)

# ---------------------------------------------------------------- 画。顺序和 tools/lift_paint.py 一样
func _cell(d: Node2D, k: String, at: Vector2, i := 0, tone := Color.WHITE) -> void:
	var c: Array = parts[k].cell
	d.draw_texture_rect_region(tex, Rect2(at, Vector2(c[2], c[3])), Rect2(float(c[0]) + posmod(i, int(parts[k].cells)) * float(c[2]), c[1], c[2], c[3]), tone)

func _at(k: String) -> Vector2: return Vector2(parts[k].at[0], parts[k].at[1])

func _wheel(k: String, at: Vector2, angle: float) -> void:
	_cell(_back, k, at.round() + _at(k), roundi(angle / TAU * float(parts[k].cells)), DRY if dry else Color.WHITE)

## 歪着的：一列一列往下错，挨着一样高的并成一块
func _slant(d: Node2D, k: String, move: Vector2, i := 0) -> void:
	var c: Array = parts[k].cell
	var at := _at(k) + move
	var cx := float(spot.x) + roundf(x)
	var from := 0
	var width := int(c[2])
	var u0 := float(c[0]) + posmod(i, int(parts[k].cells)) * width
	while from < width:
		var dy := _skew(at.x + from - cx)
		var to := from + 1
		while to < width and _skew(at.x + to - cx) == dy: to += 1
		d.draw_texture_rect_region(tex, Rect2(at.x + from, at.y + dy, to - from, c[3]), Rect2(u0 + from, c[1], to - from, c[3]))
		from = to

## 绳子：折线，一格挨一格，拐弯处边挨着边。同一列（行）的并成一段画。粗绳的亮面上有搓出来的纹，跟着放出去的绳长走
func _rope(pts: PackedVector2Array, thick: int, deep := false) -> void:
	var done := 0                                # 前面画了多少格，纹路接着数
	var view := Rect2(main.cam_pos - position, main.VIEW).grow(4.0)
	for i in pts.size() - 1:
		var p := pts[i].round()
		var q := pts[i + 1].round()
		var flat := absf(q.x - p.x) > absf(q.y - p.y)
		var n := int(maxf(absf(q.x - p.x), absf(q.y - p.y)))
		var from := 0
		while from <= n:
			var at := p.lerp(q, float(from) / maxf(n, 1.0)).round()
			var to := from
			while to < n:
				var next := p.lerp(q, float(to + 1) / maxf(n, 1.0)).round()
				if (next.y != at.y) if flat else (next.x != at.x): break
				to += 1
			var end := p.lerp(q, float(to) / maxf(n, 1.0)).round()
			var box := Rect2(at.min(end), (end - at).abs() + Vector2.ONE)
			if to < n:                           # 往下一段拐的那一格补上，不断开
				if flat: box = box.grow_side(SIDE_RIGHT if q.x > p.x else SIDE_LEFT, 1.0)
				else: box = box.grow_side(SIDE_BOTTOM if q.y > p.y else SIDE_TOP, 1.0)
			if not view.intersects(box.grow(1.0)): pass
			elif thick == 1: _back.draw_rect(box, ROPE_DEEP if deep else ROPE_MID)
			else:                                # 粗 3：中间走纹，朝太阳一条亮边，另一边暗；粗 2 没有亮边
				var side_way := Vector2.DOWN if flat else Vector2.LEFT if at.x < SUN_X else Vector2.RIGHT
				if thick == 2 and not flat: side_way = Vector2.RIGHT
				_back.draw_rect(Rect2(box.position + side_way, box.size), ROPE_DARK)
				if thick == 3: _back.draw_rect(Rect2(box.position - side_way, box.size), ROPE_EDGE)
				_back.draw_rect(box, ROPE_LIT)
				_twist(at, (end - at).sign(), to - from, done + from, view)
			from = to + 1
		done += n

## 七格一股：四格亮、三格暗一档
func _twist(at: Vector2, way: Vector2, n: int, count: int, view: Rect2) -> void:
	var i := posmod(4 - count - int(s), 7) - 7
	while i <= n:
		var p := at + way * maxi(i, 0)
		var q := at + way * mini(i + 2, n)
		if i + 2 >= 0 and (view.has_point(p) or view.has_point(q)): _back.draw_rect(Rect2(p.min(q), (q - p).abs() + Vector2.ONE), ROPE_MID)
		i += 7

func _pull(k: String) -> int: return roundi(lever * (int(parts[k].cells) - 1))
func _still(d: Node2D, k: String) -> void: _cell(d, k, _at(k))
## 绕在轮子上的那一段绳，纹跟着绳走
func _turn(k: String, at: Vector2, walked: float) -> void: _cell(_back, k, at.round() + _at(k), floori(walked))

func _draw_back() -> void:
	var dip := roundf(bend)
	for k: String in spot.still.back: _still(_back, k)
	if dry and _dry_pic: _back.draw_texture_rect_region(_dry_pic, Rect2(spot.dry.at[0], spot.dry.at[1], spot.dry.pipe[2], spot.dry.pipe[3]), Rect2(spot.dry.pipe[0], spot.dry.pipe[1], spot.dry.pipe[2], spot.dry.pipe[3]))
	if dry and _wide(): _soak(spot.dry.wet)
	var d: Dictionary = spot.get("drum", {})
	var hub := Vector2(d.at[0], d.at[1]) if not d.is_empty() else Vector2.ZERO
	if not d.is_empty():
		_wheel(d.rim, hub, s / float(d.per))
		_cell(_back, spot.shoe, _at(spot.shoe), _pull(spot.shoe))
	for q: Dictionary in spot.wheels:
		var at := Vector2(q.at[0], float(q.at[1]) + (dip if q.has("bend") else 0.0))
		_wheel(q.part, at, s / float(q.per))
		if q.has("wrap"): _turn(q.wrap, at, s * float(q.get("crawl", 1.0)))
	for q: Dictionary in spot.ropes: _line(q, dip)
	if spot.has("jar"): _draw_jar(spot.jar)
	if not d.is_empty():
		_turn(d.wrap, hub, s)
		_wheel(d.part, hub, s / float(d.per))
	for k: String in spot.still.front: _still(_back, k)
	if not d.is_empty():
		_cell(_back, spot.lever, _at(spot.lever), _pull(spot.lever))
		_wheel(d.spool, hub, s / float(d.per))
	for q: Dictionary in spot.get("ropes_front", []): _line(q, dip)
	if spot.has("bell"): _draw_bell(spot.bell)
	# 主绳、横担、两边的绳、筐的后壁、货
	var fy := floor_y_drawn()
	var cx := float(spot.x) + roundf(x)
	var ring := fy - float(spot.ring)
	var top := Vector2(spot.rope[0], float(spot.rope[1]) + dip)
	var n := maxi(int((ring - top.y) / 10.0), 2)
	var shake := hum * minf((ring - top.y) / 90.0, 1.0)
	var line := PackedVector2Array()
	for i in n + 1:
		var u := i / float(n)
		line.append(Vector2(top.x + roundf(x) * u + shake * sin(u * PI) * sin(t * 40.0), lerpf(top.y, ring, u)))
	_rope(line, 3)
	for q in [-23.0, 23.0]: _rope(PackedVector2Array([Vector2(cx, ring), Vector2(cx + q, ring + 8.0 + _skew(q))]), 1)
	for q in [-25.0, 25.0]: _rope(PackedVector2Array([Vector2(cx + q, ring + 11.0 + _skew(q)), Vector2(cx + q, fy - 26.0 + _skew(q))]), 1)
	_cell(_back, "铁环", Vector2(cx - 7.0, ring - 7.0), clampi(roundi(-roundf(x) * 7.0 / maxf(ring - top.y, 1.0)), -3, 3) + 3)      # 绳斜，结也跟着斜
	var move := _basket_move(fy)
	_slant(_back, "筐后", move)
	_slant(_back, "横担", move)
	_slant(_back, "货", move, cargo * 2 + crushed)
	for g: Array in grains: _back.draw_rect(Rect2(g[0].round(), Vector2.ONE), g[3])
	for k: String in spot.still.get("set", []):  # 摆在码头板上的，跟着板沉
		var at := _at(k)
		_cell(_back, k, at + Vector2(0.0, float(hang.sag_at(position + Vector2(at.x + 15.0, float(spot.floor)))) if hang else 0.0))

## 架子上固定的一段绳：两头一条直线，不吃劲就垂下来
func _line(q: Dictionary, dip: float) -> void:
	var p := Vector2(q.pts[0][0], q.pts[0][1])
	var e := Vector2(q.pts[1][0], float(q.pts[1][1]) + (dip if q.has("bend") else 0.0))
	var h := slack * float(q.get("sag", 0.0))
	var pts := PackedVector2Array()
	for i in (11 if h > 0.0 else 2):
		var u := i / (10.0 if h > 0.0 else 1.0)
		pts.append(p.lerp(e, u) + Vector2(0.0, 4.0 * h * u * (1.0 - u) + (hum * 0.6 * sin(u * PI) * sin(t * 52.0) if h > 0.0 else 0.0)))
	_rope(pts, int(q.thick), q.has("dark"))

## 铃和拉手。拉手的绳绕过短木，另一头拴在弯杆上：往下一拉，弯杆抬起来，闸就松了
func _draw_bell(q: Dictionary) -> void:
	var down := roundf(float(r.bell.down) * sin(minf(tug, 1.0) * PI))
	var lit := 1 if near and can_call(0) else 0
	var half := int(parts["铃"].cells) / 2
	var k := clampi(roundi(bell / 9.0), -(half / 2), half / 2) + half / 2
	var top := Vector2(q.cord[0][0], q.cord[0][1])
	var grip := Vector2(q.grip[0], q.grip[1])
	var end: Array = q.ends[_pull(spot.lever)]                   # 杆头这一格在哪，绳就到哪，不另算
	_rope(PackedVector2Array([top, Vector2(end[0], end[1])]), 1)
	_still(_back, q.frame)
	var hand := grip + Vector2(roundf(bell * 0.03), down)      # 绳头和拉手是同一点：铃晃，绳和拉手一起偏
	_rope(PackedVector2Array([Vector2(grip.x, top.y), hand]), 1)
	_cell(_back, "铃", Vector2(q.at[0], q.at[1]) + _at("铃"), k + half * lit)
	_cell(_back, "拉手", hand + _at("拉手"), lit)

## 零件是按 x 2650、筐底 2262 画的，挪到现在的地方
func _basket_move(fy: float) -> Vector2: return Vector2(float(spot.x) - 2650.0 + roundf(x), fy - 2262.0)

func _draw_front() -> void:
	var fy := floor_y_drawn()
	var move := _basket_move(fy)
	var k := roundi(cover * (int(parts["草帘"].cells) - 1))
	var most := int(parts["草帘"].cells) - 1
	var hat := Vector2(mid_drawn() + roundf(rx), fy + _skew(rx))         # 帘子底下的人：跟着她站的地方走
	if k > 0: _slant(_front, "草帘", move, k)
	if k >= most - 1: _cell(_front, "帽包", hat + _at("帽包"), 0 if k < most else _peek())
	_slant(_front, "筐前", move)
	if k == most: _cell(_front, "衣角", hat + _at("衣角"))
	for q in [-25.0, 25.0]:
		var at := Vector2(float(spot.x) + roundf(x) + q - (1.0 if q > 0.0 else 0.0), fy - 28.0 + _skew(q) + (3.0 if q < 0.0 else 0.0))
		_front.draw_rect(Rect2(at, Vector2(2, 4)), ROPE_LIT)
		_front.draw_rect(Rect2(at + Vector2(0, 4), Vector2(2, 1)), ROPE_DARK)
	for q: String in spot.still.get("over", []): _still(_front, q)
	if not mat: return
	mat.show_on(_front, tex, parts[spot.mat.part].cell)
	for i in 2:
		var w: Wing = mat.wings[i]
		var name_of: String = ["席左", "席右"][i]
		var cells := int(parts[name_of].cells)
		_cell(_front, name_of, Vector2(w.hx, w.y) + _at(name_of), clampi(roundi(w.deg / 8.0) + cells / 2, 0, cells - 1))

## 干.png 是带翘罐子和湿印的那张（旧图没导入新的之前，照旧画）
func _wide() -> bool: return _dry_pic != null and _dry_pic.get_width() > 100 and spot.dry.has("tip")

## 陶管上的湿印，一颗水从崖洞口顺着滑到管口，再滴下去：看得见水是打哪边来的
func _soak(q: Dictionary) -> void:
	var c: Array = q.cell
	_back.draw_texture_rect_region(_dry_pic, Rect2(q.at[0], q.at[1], c[2], c[3]), Rect2(c[0], c[1], c[2], c[3]))
	var u := (fmod(t, float(spot.dry.drip)) - float(spot.dry.drip)) / float(q.run) + 1.0
	if u < 0.0: return
	var path: Array = q.path
	var k := u * u * (3.0 - 2.0 * u) * (path.size() - 1.0)
	var i := mini(int(k), path.size() - 2)
	var at := Vector2(path[i][0], path[i][1]).lerp(Vector2(path[i + 1][0], path[i + 1][1]), k - i).floor()
	_dot(at.x, at.y - 1.0, WATER)
	_dot(at.x, at.y, WATER_LIT, 2.0)

func _draw_jar(q: Dictionary) -> void:
	var y := float(q.top) + (long - s) / float(q.per)
	if dry and _wide(): y -= roundf(float(spot.dry.tip.up) * _tilt.x / float(spot.dry.tip.hold))
	var px := float(q.x) + jx
	for l: Array in q.lines: _rope(PackedVector2Array([Vector2(l[0], l[1]), Vector2(px + float(l[2]), y - 19.0)]), 1)
	if fill() > 0.0: _fall(Vector2(q.spout[0], q.spout[1]), Vector2(px, y).round() + Vector2.ONE)
	_wheel(q.block, Vector2(px, y - 19.0), s / float(q.block_per))
	_turn(q.wrap, Vector2(px, y - 19.0), s * 0.2)
	var tips := dry and _wide()
	if tips:
		var c: Array = spot.dry.tip.cell
		_back.draw_texture_rect_region(_dry_pic, Rect2(Vector2(px, y).round() + Vector2(spot.dry.tip.off[0], spot.dry.tip.off[1]), Vector2(c[2], c[3])), Rect2(float(c[0]) + clampi(roundi(_tilt.x), 0, int(spot.dry.tip.cells) - 1) * float(c[2]), c[1], c[2], c[3]))
	else: _cell(_back, q.part, Vector2(px, y).round() + _at(q.part))
	if dry and spot.has("dry"):
		var c: Array = spot.dry.jar
		if _dry_pic and not tips: _back.draw_texture_rect_region(_dry_pic, Rect2(Vector2(px, y).round() + _at(q.part), Vector2(c[2], c[3])), Rect2(c[0], c[1], c[2], c[3]))
		var u := fmod(t, float(spot.dry.drip))      # 管口攒出一滴，落进空罐子
		var fall := 490.0 * u * u
		if fall < y - float(q.spout[1]): _dot(roundf(float(q.spout[0]) - 2.0 - 4.0 * u), float(q.spout[1]) + 14.0 + fall * (1.0 - 14.0 / (y - float(q.spout[1]))), WATER_LIT, 2.0)
	if water() > 0.0: _pour(roundf(px), roundf(y) + float(q.drain), float(q.get("hit", 0.0)), water())

func _dot(px: float, py: float, c: Color, high := 1.0) -> void: _back.draw_rect(Rect2(px, py, 1.0, high), c)

## 管口到罐口：一小股弯着落进去
func _fall(from: Vector2, to: Vector2) -> void:
	var n := maxi(int(to.y - from.y), 1)
	for i in n + 1:
		var px := roundf(lerpf(from.x, to.x, sqrt(i / float(n))) + 0.4 * sin(i * 0.9 - t * 14.0))
		_dot(px, from.y + i, WATER_LIT)
		_dot(px + 1.0, from.y + i, WATER)

## 罐底放出来的水：刚出来拧在一起，越往下分得越开、断得越碎。hit：打在木杆上溅开，再从杆底下滴进草席里。快放完时只剩中间一股
func _pour(px: float, y0: float, hit: float, k: float) -> void:
	var w := 3 if k > 0.66 else 2 if k > 0.33 else 1
	for i in maxi(int(hit - y0) if hit > 0.0 else 64, 1):
		var u := i / 64.0
		for n in w:
			var j := -1 if n == 2 else n
			if u > 0.22 and sin(i * 0.5 - t * 24.0 + j * 2.1) < (u - 0.22) * 2.2 - 0.9: continue
			_dot(px + roundf(j * (1.0 + 5.0 * u * u) + 0.8 * sin(i * 0.3 - t * 13.0 + j) * minf(u * 5.0, 1.0)), y0 + i, WATER_LIT if j == 0 else WATER if j == 1 else WATER_DARK)
	if hit <= 0.0: return
	for i in 3 * w:                              # 溅起来的
		var u := fposmod(t * 2.3 + i * 0.37, 1.0)
		var far := (-1.0 if i % 2 == 1 else 1.0) * (3 + (i * 5) % 9)
		_dot(px + roundf(far * u), hit - 1.0 - roundf((3 + (i * 7) % 5) * 4.0 * u * (1.0 - u)) + roundf(5.0 * u * u), WATER_LIT if u < 0.5 else WATER)
	_back.draw_rect(Rect2(px - 2.0, hit - 1.0, 5.0, 1.0), WATER_LIT if sin(t * 30.0) > 0.0 else WATER)
	for i in 3:
		var u := fposmod(t * 1.5 + i * 0.41, 1.0)
		_dot(px - 5.0 + i * 5.0, hit + 6.0 + roundf(9.0 * u * u), WATER, 2.0 if u < 0.5 else 1.0)

# ================================================================ 接人的地方
## 一扇草席帘子，绕着铰转，deg 往下为正。平时弹在平的地方；筐的外形碰到它就把它推开，推到刚好不碰为止，筐过去它自己弹回来
class Wing:
	var hx := 0.0
	var y := 0.0
	var way := 1.0
	var n := 39.0
	var deg := 0.0
	var v := 0.0
	var from := 1.0                      # 这一趟往哪边推：1 往下，-1 往上
	var shut := true
	var g := {}
	## 帘子转到 to 度，碰不碰筐
	func hit(to: float, l: Node2D) -> bool:
		var c := cos(deg_to_rad(to))
		var e := sin(deg_to_rad(to)) * from
		var f: float = l.floor_y()
		var m: float = l.mid()
		var low := float(g.under) if from > 0.0 else 0.0           # 从上头来，先碰着的是筐底的木条
		var tall := float(g.tall)
		var q := 9.0
		while q <= n:
			var over := f + low - (y + q * e)          # 这一点比筐底高多少
			if over > 0.0 and over < tall + low:
				var w := lerpf(g.bottom, g.rim, minf(over / 14.0, 1.0)) if over <= float(l.r.rim) else float(g.cord) if over < tall - 10.0 else float(g.yoke) * clampf((tall - over) / 10.0, 0.1, 1.0)
				if (hx + way * q * c - m) * -way < w: return true
			q += 5.0
		return false
	## load_n 0～1：人站得离尖多近；kick 砸下来多快。返回这一下是不是刚被筐碰到
	func step(dt: float, l: Node2D, load_n: float, kick: float) -> bool:
		var f: float = l.floor_y()
		var most := float(g.most)
		if f + float(g.under) < y and deg > -3.0: from = 1.0      # 还歪着的时候不换边：筐还没让出来
		elif f - float(g.tall) > y and deg < 3.0: from = -1.0
		v += kick * float(g.hit) * 10.0
		var last := deg
		var q: Vector2 = HANG.Thing.spring(Vector2(deg, v), float(g.man) * load_n, g.freq, g.damp, dt)
		deg = q.x
		v = q.y
		var need := 0.0
		if f - float(g.tall) - n < y and y < f + float(g.under) + n:
			need = clampf(last * from, 0.0, most)    # 从上一刻的角度起：叠着就往外推，不叠就一格格往回收，收到再收就碰上为止
			if hit(need, l):
				while need < most and hit(need, l): need += 1.0
			else:
				while need > 0.0 and not hit(maxf(need - 1.0, 0.0), l): need = maxf(need - 1.0, 0.0)
		var fresh := need > 0.0 and shut
		shut = need == 0.0
		if need > 0.0 and deg * from < need:
			v = clampf((need * from - deg) / dt, -420.0, 420.0)
			deg = need * from
		deg = clampf(deg, -most, most)
		return fresh
	func at(px: float) -> float: return y + clampf((px - hx) * way, 0.0, n + 3.0) * tan(deg_to_rad(clampf(deg, -45.0, 45.0)))

## 左边两扇帘子（筐从中间过），右边一只固定的小兜。沉多少由 hang.gd 每帧问；图由 lift.gd 画，因为它要挡在人和筐的前面。
## 走线（walk）：帘子那一段是平的，高低只在画的时候挪
class Mat extends "res://planets/scripts/hang.gd".Bridge:
	const STRAW: Array[Color] = [Color8(186, 136, 84), Color8(140, 92, 54), Color8(222, 180, 122)]
	var m := {}
	var lift: Node2D
	var wings: Array[Wing] = []
	var held := false                    # 筐正夹在两扇中间
	var move := Vector2.ZERO             # hang.gd 用的是整张地图的坐标，lift.gd 的节点已经挪过了
	func take(spec: Dictionary, by: Vector2) -> void:
		move = by
		m = spec.duplicate(true)
		m.x0 += by.x
		m.x1 += by.x
		m.y += by.y
		m.left += by.x
		var pts := []
		for i in 9:
			var px := lerpf(m.x0, m.x1, i / 8.0)
			pts.append([px, curve(px)])
		d = {"name": "草席兜", "x0": m.x0, "x1": m.x1, "line": pts, "planks": [], "dangle": [], "hangers": [], "deck_c": [], "ink": ["6b4228", "ba8854"]}
		setup()
		box = box.merge(Rect2(float(m.left) - 4.0, float(m.y) - 44.0, float(m.x0) - float(m.left), 90.0))
		for i in 2:
			var w := Wing.new()
			w.hx = float(spec.gate[i])
			w.y = float(spec.y)
			w.way = 1.0 if i == 0 else -1.0
			w.n = float(spec.long)
			w.g = lift.r.gate
			wings.append(w)
	func rule() -> String: return "草席兜"
	func on_wing(px: float) -> bool: return px >= float(m.left) and px < float(m.x0)
	func curve(px: float) -> float:
		return float(m.y) + float(m.sag) * pow(maxf(sin(PI * clampf((px - float(m.x0)) / (float(m.x1) - float(m.x0)), 0.0, 1.0)), 0.0), 0.8)
	func floor_y(px: float) -> float: return float(m.y) if on_wing(px) else super(px)
	## 中缝两边各十几像素从一扇慢慢换到另一扇，不会一脚高一脚低
	func sag(px: float) -> float:
		if not on_wing(px): return super(px)
		var at_x := px - move.x
		if at_x < wings[0].hx: return 0.0
		return lerpf(wings[0].at(at_x), wings[1].at(at_x), clampf((at_x - (wings[0].hx + wings[1].hx) / 2.0) / 26.0 + 0.5, 0.0, 1.0)) - wings[0].y
	func stand(px: float) -> int: return roundi((float(m.y) if on_wing(px) else line(px)) + sag(px))
	func step(dt: float) -> bool:
		for b: HANG.Body in host.who:
			if b.hit > 0.0 and absf(b.y - floor_y(b.x)) < 3.0: lift._say("落进草席", clampf(b.hit / 420.0, 0.2, 1.0))
		return super(dt)
	func gates(dt: float) -> void:
		var her: HANG.Body = host.me
		var px := her.x - move.x
		var standing: bool = her.ground and on_wing(her.x) and absf(her.y - float(m.y)) < 14.0
		var half := (wings[0].hx + wings[1].hx) / 2.0
		var fresh := false
		held = false
		for w in wings:
			var k := clampf((px - w.hx) * w.way / w.n, 0.0, 1.0) * clampf((half - px) * w.way / 16.0 + 0.5, 0.0, 1.0) if standing else 0.0
			if w.step(dt, lift, k, her.hit * k): fresh = true
			if not w.shut: held = true
		if not fresh: return
		lift._say("扫过草席", clampf(absf(lift.v) / 150.0, 0.2, 1.0))
		lift.hum = minf(lift.hum + 0.4, float(lift.r.hum_most))
		var rng: RandomNumberGenerator = lift.rng
		for w in wings:
			for i in 4: lift.grains.append([Vector2(w.hx + w.way * rng.randf_range(10.0, 34.0), w.y + rng.randf_range(-3.0, 14.0)), Vector2(rng.randf_range(-14.0, 14.0), rng.randf_range(-20.0, 40.0)), rng.randf_range(0.6, 1.2), STRAW[rng.randi() % STRAW.size()]])
	## 筐快到了，站在 px（沟坐标）的人往哪边让：-1、1，0 = 不用。筐越快让得越早
	func aside(px: float) -> int:
		if px < wings[0].hx - 4.0 or px > wings[1].hx + 22.0 or lift.v == 0.0: return 0
		var off: float = lift.floor_y() - wings[0].y
		var far: float = float(lift.r.gate.early) * absf(lift.v)
		var tall := float(lift.r.gate.tall)
		if lift.v > 0.0 and (off < -far - 50.0 or off > tall) or lift.v < 0.0 and (off < -6.0 or off > tall + far): return 0
		return -1 if px < lift.mid() else 1
	func paint_back() -> void: pass
	func paint() -> void: pass
	func show_on(node: Node2D, sheet: Texture2D, c: Array) -> void:
		var from := 0
		var width := int(c[2])
		while from < width:
			var y := roundi(curve(x0 + from) + super.sag(x0 + from))
			var to := from + 1
			while to < width and roundi(curve(x0 + to) + super.sag(x0 + to)) == y: to += 1
			node.draw_texture_rect_region(sheet, Rect2(x0 + from - move.x, y - int(m.row) - move.y, to - from, c[3]), Rect2(float(c[0]) + from, c[1], to - from, c[3]))
			from = to

# ================================================================ 声音
## 循环的一直放着、只改大小，等功率淡入淡出；一下子的每次新开一个，换下来的旧的淡掉，不硬切。file 空着就什么都不做
class Voices extends Node:
	var host: Node                       # 喇叭挂在 main 上：换地图时慢慢收，不跟着吊篮一起断
	var book := {}
	var loops := {}                      # 名字 -> {node, now, to}
	var shots := {}                      # 名字 -> 正在响的那个
	func build(q: Dictionary) -> void:
		for k: String in q:
			if k.begins_with("_") or str(q[k].get("file", "")) == "" or DisplayServer.get_name() == "headless" or not ResourceLoader.exists(str(q[k].file)): continue
			book[k] = q[k]
			if q[k].has("loop"): loops[k] = {"node": _new(k, -80.0), "now": 0.0, "to": 0.0}
	func _exit_tree() -> void:
		var all: Array = shots.values()
		for k: String in loops: all.append(loops[k].node)
		for p: Variant in all:
			if is_instance_valid(p) and p.is_inside_tree(): _fade(p, 0.4)
		loops.clear()
		shots.clear()
	func _fade(p: AudioStreamPlayer, sec: float) -> void:
		var tw := p.create_tween()
		tw.tween_property(p, "volume_db", -60.0, sec)
		tw.tween_callback(p.queue_free)
	func _new(k: String, db: float) -> AudioStreamPlayer:
		var p := AudioStreamPlayer.new()
		p.stream = load(str(book[k].file))
		if book[k].has("loop"):
			var w: AudioStreamWAV = (p.stream as AudioStreamWAV).duplicate()
			w.loop_mode = AudioStreamWAV.LOOP_FORWARD
			w.loop_end = int(w.get_length() * w.mix_rate)
			p.stream = w
		p.volume_db = db
		host.add_child(p)
		if not book[k].has("loop"): p.play()          # 循环的等要响了再放
		return p
	func want(k: String, loud: float, pitch := 1.0) -> void:
		if not loops.has(k): return
		loops[k].to = clampf(loud, 0.0, 1.0)
		if loud > 0.0: loops[k].node.pitch_scale = pitch
	func hit(k: String, loud: float) -> void:
		if not book.has(k) or loops.has(k): return
		var old: Variant = shots.get(k)          # 放完的已经没了，写死类型会报错
		if is_instance_valid(old): _fade(old, float(book[k].fade))
		var p := _new(k, float(book[k].loud) + linear_to_db(maxf(loud, 0.05)))
		p.finished.connect(p.queue_free)
		shots[k] = p
	func _process(dt: float) -> void:
		for k: String in loops:
			var l: Dictionary = loops[k]
			l.now = move_toward(l.now, l.to, dt / float(book[k].fade))
			if l.now > 0.0 and not l.node.playing: l.node.play(randf() * l.node.stream.get_length())
			elif l.now <= 0.0 and l.node.playing: l.node.stop()
			l.node.volume_db = float(book[k].loud) + linear_to_db(maxf(sin(l.now * PI / 2.0), 0.0001))
