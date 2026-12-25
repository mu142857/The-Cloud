extends Node2D
## 吊篮：水罐当配重，自己一上一下运货。趁它到齐平跳进去，坐着走，跳出来；跳空了落在下面的草席兜里。
##   【还没接进游戏，也一次都没在 Godot 里跑过。】手感在 tools/lift_sim.py 里调的，算法一段段对应，改一边要改另一边。
##   手感的数、摆在哪、哪几只轮子、绳子怎么绕 → data/lift.json。多一只就在 places 里多写一项，不用改这里。
##   零件 → 图.png、件.json（云/tools/sand_town/凉沟/吊篮/画.py 出的）。
##   草席兜就是一座没有板的软吊桥，直接用 hang.gd 的 Bridge，挂进它的 things，所以踩上去沉多少、人画低几像素都归它管。
##
## 用法：var l := LIFT.new(); 放人的那一层.add_child(l); l.build(area, "凉沟码头", 零件文件夹, 沟的 (0,0) 在世界哪里, hang, 架子放哪层 z)
## 人：只用 player 的位置、速度和 carried / carry_fn，不认长相。外形要是有 in_basket(缩了几成, 离筐底多高) 就叫它，没有就放旧章鱼的格子。
## 警察：unseen() = 她在筐里、草帘盖严了，灯照下来看不见。

signal sound(what: String, loud: float)          # 一下子的声音，loud 0～1
signal boarded
signal left_basket

const DATA := "res://data/lift.json"
const HANG := preload("res://scripts/hang.gd")
const EDGE := 60.0                               # 镜头外多远还画
const FRONT := 28.0                              # 筐口半宽，歪的时候按它算
const ROPE_DARK := Color8(107, 66, 40)
const ROPE_MID := Color8(140, 92, 54)
const ROPE_LIT := Color8(186, 136, 84)
const WATER_DARK := Color8(196, 170, 132)
const WATER := Color8(236, 214, 172)
const WATER_LIT := Color8(255, 246, 214)
const SUN_X := 2652.0                            # 绳子朝哪边亮
const JUMP_V := 310.0                            # 和 player.gd 的 JUMP_V、RUN_SPEED、GRAVITY 一样
const RUN := 150.0
const FALL_G := 980.0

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
# 人
var on := false                                  # 站在筐底上了
var falling := false                             # 刚进筐口，还没落到底
var rx := 0.0                                    # 站在筐里哪儿
var rv := 0.0
var up := 0.0                                    # 离筐底还有多高
var upv := 0.0
var crouch := 0.0                                # 缩了几成
var cover := 0.0                                 # 草帘盖了几成
var wind := 0.0                                  # 起跳前蹲一下
var pass_t := 0.0                                # 刚跳出来，这么久不再接她
var was := -999.0                                # 上一步脚离筐底多高（负的 = 在上面）
var grains: Array = []                           # [位置, 速度, 还剩几秒, 颜色]
var rng := RandomNumberGenerator.new()
var stats := {"us": []}
var _seen := false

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
	voice.build(book.sounds)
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
func rest() -> float: return float(r.sink) * (1.0 if on else 0.0) * soft()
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

func can_call(to: int) -> bool:
	return not inside() and not (goal == to and (wait > 0.0 or warn > 0.0 or v != 0.0))

## 站在那一头叫它过来：走着的掉头，停着的不等水满
func call_to(to: int) -> void:
	if not can_call(to): return
	if wait > 0.0:
		wait = 0.0
		warn = float(r.warn)
		_say("绷紧")
	elif v != 0.0:
		_jolt(60.0)
		hum = float(r.hum_most)
	goal = to
	called = true
	_say("刹车松开")

func _say(what: String, loud := 1.0) -> void:
	sound.emit(what, loud)
	if _seen or inside(): voice.hit(what, loud)

# ---------------------------------------------------------------- 每个物理帧
func _physics_process(dt: float) -> void:
	var t0 := Time.get_ticks_usec()
	var view := Rect2(main.cam_pos - position, main.VIEW).grow(EDGE)
	var here := view.intersects(_box())
	if here and not _seen: _greet(view)
	_seen = here
	_people(dt)
	step(dt)
	visible = here
	if here:
		_dust(dt)
		_back.queue_redraw()
		_front.queue_redraw()
	elif not grains.is_empty(): grains.clear()
	var near := 1.0 if here or inside() else 0.0
	voice.want("滑轮", absf(v) / 146.0 * near)
	voice.want("绳子吱呀", clampf(absf(xv) / 34.0 + absf(bv) / 60.0, 0.0, 1.0) * near)
	voice.want("接水", fill() * near)
	voice.want("放水", water() * near)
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
	if not spot.has("greet") or inside() or view.has_point(Vector2(mid(), floor_y() - 30.0)): return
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
	var v0 := v
	_engine(dt)
	var acc := (v - v0) / dt
	# 上下弹：绳头怎么加速，筐晚半拍跟上，所以起步先坠一点、到头冲过一点再回来
	var load_n := 1.0 if on else 0.0
	var w := float(r.freq) / sqrt((1.0 + float(r.heavy) * load_n) * soft()) * TAU
	bv += (-w * w * (b - rest()) - 2.0 * float(r.damp) * w * bv - acc) * dt
	b += bv * dt
	var most := float(r.most)
	if absf(b - rest()) > most:
		b = rest() + clampf(b - rest(), -most, most)
		bv *= 0.3
	# 荡：绳越长荡得越慢
	w = sqrt(float(r.g) / (floor_y() + 20.0 - float(spot.rope[1])))
	var gust := float(r.wind) * (sin(t * 0.7) + 0.6 * sin(t * 1.13 + 2.0)) * w * w
	xv += (-w * w * x - 2.0 * float(r.sway_damp) * w * xv + gust) * dt
	x = clampf(x + xv * dt, -float(r.sway_most), float(r.sway_most))
	if spot.has("wall") and floor_y() > float(spot.wall[0]) and floor_y() < float(spot.wall[1]) and x < float(spot.wall[2]):      # 齐平时往里荡，磕在码头板上
		if xv < -9.0:
			_say("碰到码头", clampf(-xv / 60.0, 0.1, 1.0))
			_jolt(xv * 0.3)
		x = float(spot.wall[2])
		xv = maxf(-xv * 0.35, 0.0)
	var q: Vector2 = HANG.Thing.spring(Vector2(a, av), float(r.lean) * rx / float(r.room) * load_n - clampf(xv * 0.03, -1.2, 1.2), r.lean_freq, r.lean_damp, dt)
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
	var go := float(r.go) * (2.2 if v * way < 0.0 else fast)
	v = move_toward(v, way * top, go * dt)
	var most := sqrt(2.0 * float(r.stop) * absf(to - s)) + float(r.bite)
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
	_jolt(k * 1.5 * (1.5 if on else 1.0))
	xv += k * 0.28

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
	var f: Vector2 = player.feet() - position
	var last := was
	was = f.y - floor_y()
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

func _enter(f: Vector2) -> void:
	falling = true
	up = -was
	upv = player.velocity.y
	rx = clampf(f.x - mid(), -float(r.room), float(r.room))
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
		bv += (upv - v - bv) * float(r.land)
		xv += rv * float(r.push)
		rv = 0.0
		_say("砸进筐", clampf(upv / 420.0, 0.2, 1.0))
		_jolt(upv * 0.5)
		return
	var low: bool = player.held("hide") or player.held("down")
	crouch = move_toward(crouch, 1.0 if low else 0.0, dt / 0.22)
	var old := cover
	cover = clampf(cover + (dt if low and crouch > 0.5 else -dt) / float(r.hide), 0.0, 1.0)
	if old == 0.0 and cover > 0.0: _say("拉草帘")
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

func _drop_her() -> void:
	on = false
	falling = false
	crouch = 0.0
	cover = 0.0
	wind = 0.0
	rv = 0.0
	if player.carry_fn == Callable(self, "_hold"):
		player.carried = false
		player.carry_fn = Callable()

## player 每帧叫：站在哪、放哪一格
func _hold() -> void:
	var lift_y := up if falling else 0.0
	player.position = position + Vector2(roundf(mid()) + roundf(rx), floor_y_drawn() + _skew(rx) - roundf(lift_y))
	if player.look == null: return
	if player.look.has_method("in_basket"): player.look.in_basket(crouch, lift_y)
	elif player.look.has_method("_play"): player.look._play("jump_fall" if falling else "jump_crouch" if wind > 0.0 else "curl" if crouch > 0.3 else "idle", 0)

func floor_y_drawn() -> float: return float(spot.floor) + roundf(s + b)
func _skew(q: float) -> float: return roundf(a * q / FRONT)

# ---------------------------------------------------------------- 画。顺序和 tools/lift_paint.py 一样
func _cell(d: Node2D, k: String, at: Vector2, i := 0) -> void:
	var c: Array = parts[k].cell
	d.draw_texture_rect_region(tex, Rect2(at, Vector2(c[2], c[3])), Rect2(float(c[0]) + posmod(i, int(parts[k].cells)) * float(c[2]), c[1], c[2], c[3]))

func _at(k: String) -> Vector2: return Vector2(parts[k].at[0], parts[k].at[1])

func _wheel(k: String, at: Vector2, angle: float) -> void:
	_cell(_back, k, at.round() + _at(k), roundi(angle / TAU * float(parts[k].cells)))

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
func _rope(pts: PackedVector2Array, thick: int) -> void:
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
			elif thick == 1: _back.draw_rect(box, ROPE_MID)
			elif flat:
				_back.draw_rect(box, ROPE_LIT)
				_back.draw_rect(Rect2(box.position + Vector2.DOWN, box.size), ROPE_DARK)
				_twist(at, (end - at).sign(), to - from, done + from, view)
			else:
				var lit_right := at.x < SUN_X
				_back.draw_rect(box, ROPE_DARK if lit_right else ROPE_LIT)
				_back.draw_rect(Rect2(box.position + Vector2.RIGHT, box.size), ROPE_LIT if lit_right else ROPE_DARK)
				_twist(at + (Vector2.RIGHT if lit_right else Vector2.ZERO), (end - at).sign(), to - from, done + from, view)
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

func _draw_back() -> void:
	var dip := roundf(bend)
	for k: String in spot.still.back: _cell(_back, k, _at(k))
	for q: Dictionary in spot.wheels: _wheel(q.part, Vector2(q.at[0], float(q.at[1]) + (dip if q.has("bend") else 0.0)), s / float(q.per))
	for q: Dictionary in spot.ropes:
		var pts := PackedVector2Array()
		var p := Vector2(q.pts[0][0], q.pts[0][1])
		var e := Vector2(q.pts[1][0], float(q.pts[1][1]) + (dip if q.has("bend") else 0.0))
		var h := slack * float(q.get("sag", 0.0))
		for i in (11 if h > 0.0 else 2):
			var u := i / (10.0 if h > 0.0 else 1.0)
			pts.append(p.lerp(e, u) + Vector2(0.0, 4.0 * h * u * (1.0 - u) + (hum * 0.6 * sin(u * PI) * sin(t * 52.0) if h > 0.0 else 0.0)))
		_rope(pts, int(q.thick))
	if spot.has("jar"): _draw_jar(spot.jar)
	if spot.has("drum"): _wheel(spot.drum.part, Vector2(spot.drum.at[0], spot.drum.at[1]), s / float(spot.drum.per))
	for k: String in spot.still.front: _cell(_back, k, _at(k))
	if spot.has("lever"): _cell(_back, spot.lever, _at(spot.lever), roundi(lever * (int(parts[spot.lever].cells) - 1)))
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
	_rope(line, 2)
	for q in [-23.0, 23.0]: _rope(PackedVector2Array([Vector2(cx, ring), Vector2(cx + q, ring + 8.0 + _skew(q))]), 1)
	for q in [-25.0, 25.0]: _rope(PackedVector2Array([Vector2(cx + q, ring + 11.0 + _skew(q)), Vector2(cx + q, fy - 26.0 + _skew(q))]), 1)
	var move := _basket_move(fy)
	for k in ["筐后", "横担", "货"]: _slant(_back, k, move)
	for g: Array in grains: _back.draw_rect(Rect2(g[0].round(), Vector2.ONE), g[3])

## 零件是按 x 2650、筐底 2262 画的，挪到现在的地方
func _basket_move(fy: float) -> Vector2: return Vector2(float(spot.x) - 2650.0 + roundf(x), fy - 2262.0)

func _draw_front() -> void:
	var fy := floor_y_drawn()
	var move := _basket_move(fy)
	var k := roundi(cover * (int(parts["草帘"].cells) - 1))
	if k > 0: _slant(_front, "草帘", move, k)
	_slant(_front, "筐前", move)
	for q in [-25.0, 25.0]:
		var at := Vector2(float(spot.x) + roundf(x) + q - (1.0 if q > 0.0 else 0.0), fy - 28.0 + _skew(q) + (3.0 if q < 0.0 else 0.0))
		_front.draw_rect(Rect2(at, Vector2(2, 4)), ROPE_LIT)
		_front.draw_rect(Rect2(at + Vector2(0, 4), Vector2(2, 1)), ROPE_DARK)
	if mat: mat.show_on(_front, tex, parts[spot.mat.part].cell)

func _draw_jar(q: Dictionary) -> void:
	var y := float(q.top) + (long - s) / float(q.per)
	var px := float(q.x) + jx
	for l: Array in q.lines: _rope(PackedVector2Array([Vector2(l[0], l[1]), Vector2(px + float(l[2]), y - 19.0)]), 1)
	if fill() > 0.0: _pour(Vector2(q.spout[0], q.spout[1]), roundi(y) + 1, fill(), false)
	_wheel(q.block, Vector2(px, y - 19.0), s / float(q.block_per))
	_cell(_back, q.part, Vector2(px, y).round() + _at(q.part))
	if water() > 0.0: _pour(Vector2(px, y + float(q.drain)).round(), roundi(y + float(q.drain)) + 64, water(), true)

## 一股水。粗的 3 像素，快没了剩 1 像素。loose：下面没有东西接，越往下越细，最后散成几粒落下去
func _pour(from: Vector2, bottom: int, k: float, loose: bool) -> void:
	var w := 3 if k > 0.66 else 2 if k > 0.33 else 1
	var n := maxi(bottom - int(from.y), 1)
	var cut := int(n * (0.35 + 0.3 * minf(k * 1.6, 1.0))) if loose else n
	for i in cut:
		var u := i / float(n)
		var wide := maxi(1, w - int(u * 3.0)) if loose else w
		var y := from.y + i
		var px := from.x + (roundf(0.7 * sin(y * 0.19 - t * 15.0)) if loose and u > 0.15 else 0.0) - wide / 2
		_back.draw_rect(Rect2(px, y, wide, 1), WATER)
		_back.draw_rect(Rect2(px + (1 if wide > 1 else 0), y, 1, 1), WATER_LIT)
		if wide > 2: _back.draw_rect(Rect2(px + 2, y, 1, 1), WATER_DARK)
	if not loose: return
	for i in 5:
		var u := fposmod(t * 1.7 + i * 0.2, 1.0)
		_back.draw_rect(Rect2(from.x + roundf(sin(i * 2.4) * (1.0 + 3.0 * u)), from.y + cut - 3 + roundf((n - cut + 26) * u * u + 4.0 * u), 1, 2 if u < 0.6 else 1), WATER if u < 0.7 else WATER_DARK)

# ================================================================ 接菜的草席兜
## 一座没有板的软吊桥。沉多少由 hang.gd 每帧算；图由 lift.gd 画，因为它要挡在人和筐的前面
class Mat extends "res://scripts/hang.gd".Bridge:
	var m := {}
	var lift: Node2D
	func step(dt: float) -> bool:
		for b: HANG.Body in host.who:
			if b.hit > 0.0 and b.x > x0 and b.x < x1 and absf(b.y - line(b.x)) < 3.0: lift._say("落进草席", clampf(b.hit / 420.0, 0.2, 1.0))
		return super(dt)
	var move := Vector2.ZERO             # hang.gd 用的是整张地图的坐标，lift.gd 的节点已经挪过了
	func take(q: Dictionary, by: Vector2) -> void:
		move = by
		m = q.duplicate()
		m.x0 += by.x
		m.x1 += by.x
		m.y += by.y
		var pts := []
		for i in 13:
			var px := lerpf(m.x0, m.x1, i / 12.0)
			pts.append([px, curve(px)])
		d = {"x0": m.x0, "x1": m.x1, "line": pts, "planks": [], "dangle": [], "hangers": [], "deck_c": [], "ink": ["6b4228", "ba8854"]}
		setup()
	func rule() -> String: return "草席兜"
	func curve(px: float) -> float:
		return float(m.y) + float(m.sag) * pow(maxf(sin(PI * clampf((px - float(m.x0)) / (float(m.x1) - float(m.x0)), 0.0, 1.0)), 0.0), 0.8)
	func stand(px: float) -> int: return roundi(line(px) + sag(px))
	func paint_back() -> void: pass
	func paint() -> void: pass
	func show_on(node: Node2D, sheet: Texture2D, c: Array) -> void:
		var from := 0
		var width := int(c[2])
		while from < width:
			var y := roundi(curve(x0 + from) + sag(x0 + from))
			var to := from + 1
			while to < width and roundi(curve(x0 + to) + sag(x0 + to)) == y: to += 1
			node.draw_texture_rect_region(sheet, Rect2(x0 + from - move.x, y - int(m.row) - move.y, to - from, c[3]), Rect2(float(c[0]) + from, c[1], to - from, c[3]))
			from = to

# ================================================================ 声音
## 循环的一直放着、只改大小，等功率淡入淡出；一下子的每次新开一个，换下来的旧的淡掉，不硬切。file 空着就什么都不做
class Voices extends Node:
	var book := {}
	var loops := {}                      # 名字 -> {node, now, to}
	var shots := {}                      # 名字 -> 正在响的那个
	func build(q: Dictionary) -> void:
		for k: String in q:
			if k.begins_with("_") or str(q[k].get("file", "")) == "": continue
			book[k] = q[k]
			if q[k].has("loop"): loops[k] = {"node": _new(k, -80.0), "now": 0.0, "to": 0.0}
	func _new(k: String, db: float) -> AudioStreamPlayer:
		var p := AudioStreamPlayer.new()
		p.stream = load(str(book[k].file))
		p.volume_db = db
		add_child(p)
		p.play()
		return p
	func want(k: String, loud: float) -> void:
		if loops.has(k): loops[k].to = clampf(loud, 0.0, 1.0)
	func hit(k: String, loud: float) -> void:
		if not book.has(k) or loops.has(k): return
		var old: AudioStreamPlayer = shots.get(k)
		if is_instance_valid(old):
			var tw := create_tween()
			tw.tween_property(old, "volume_db", -60.0, float(book[k].fade))
			tw.tween_callback(old.queue_free)
		var p := _new(k, float(book[k].loud) + linear_to_db(maxf(loud, 0.05)))
		p.finished.connect(p.queue_free)
		shots[k] = p
	func _process(dt: float) -> void:
		for k: String in loops:
			var l: Dictionary = loops[k]
			l.now = move_toward(l.now, l.to, dt / float(book[k].fade))
			l.node.volume_db = float(book[k].loud) + linear_to_db(maxf(sin(l.now * PI / 2.0), 0.0001))
