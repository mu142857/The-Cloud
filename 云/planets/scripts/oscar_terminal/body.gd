extends "res://planets/scripts/oscar_hero.gd"
## 折跃站里的主角：走路照旧，多了正面和背影（进出电梯用），多了往下沉一沉。
## 正面是 hero.png 第 19 行；背影是 tools/oscar_terminal/export.py 照正面推出来的，大衣和律师袍各一张。
enum { SIDE, FRONT, BACK }
const FACE := preload("res://planets/art/hero/hero.png")
const ART := "res://planets/art/oscar/terminal/"
const HALL := preload("res://planets/scripts/oscar_hall.gd")

var view := SIDE
var ground := 240.0                    # 脚踩在哪一行
var sag := 0                           # 电梯一动，身子往下沉几格
var march := false                     # 正着、背着走那几步：人没有横着挪，手脚照走路动
var dip := 0.0                         # 落地那一下，身子压下去几格；触手的根跟着沉，尖不动
var _dip_t := -1.0
var _air := -1.0                       # 正在空中，走到几成；-1 就是没跳
var _spots := PackedVector2Array()     # 六条触手各自要落在哪一格
var _backs := {}
var _shade: Sprite2D


func _init() -> void:
	solid_fn = func(p: Vector2) -> bool: return p.y >= ground


## 影子落在身后的板墙上，不落到地上。
func shade(on: bool, side := 1.0) -> void:
	if _shade == null:
		_shade = Sprite2D.new()
		_shade.texture = _vp.get_texture()
		_shade.centered = false
		_shade.modulate = Color(0.03, 0.02, 0.01, 0.36)
		_shade.region_enabled = true
		_shade.region_rect = Rect2(0, 0, CW, CO.y - 7)
		add_child(_shade)
		move_child(_shade, _view.get_index())
	_shade.visible = on
	_shade.position = Vector2(5.0 * side, 5.0) - Vector2(CO)


## 往里、往外走一步：在画面上只是脚高了几格，整个人一起挪，触手不重新找地方。
func rise(y: float) -> void:
	var d := y - ground
	ground = y
	_y += d
	_goal_y += d
	for l in legs:
		l.tip.y += d
		l.from.y += d
		l.probe.y += d
		l.goal.y += d
		for i in l.nodes.size():
			l.nodes[i].y += d
	_place_node()


# ---------------------------------------------------------------- 跳
## 一秒走好几百格，触手自己追不上，所以空中不让它追：每一步整条跟着身子挪，只在身子旁边慢半拍地换姿势。
## 起跳收在身下往后甩，最高点散开，往下落的时候先伸下去，踩住早就挑好的那几格。
func leap(from: Vector2, to: Vector2) -> void:
	_spots.clear()
	follow(from, facing, true, 0.0, ground)
	_air = 0.0
	for l in legs:
		_spots.append(Vector2(to.x + l.root.x * facing * 2.6, ground - 1.0))
		l.tip = _root(l) + _pose(l, _spots.size() - 1)
		l.nodes.fill(l.tip)
	for i in 12:
		_limp(0.05)
	_place_node()


func soar(at: Vector2, u: float) -> void:
	var d := at - Vector2(_x, _y)
	for l in legs:
		l.tip += d
		for i in N:
			l.nodes[i] += d
	_air = u
	follow(at, facing, true, 0.0, ground)


## 落地：脚已经在地上了，不再一条条去摸。
func land(at: Vector2) -> void:
	soar(at, 1.0)
	_air = -1.0
	follow(at, facing, false)
	for i in legs.size():
		var l := legs[i]
		l.st = GRIP
		l.t = 0.0
		l.tip = _spots[i]
		l.goal = l.tip
		l.from = l.tip
		l.probe = l.tip
		for j in N:                    # 最后这一步身子往下挪了好几格，别把触手带进地里
			l.nodes[j].y = minf(l.nodes[j].y, ground - _rad(j / float(N - 1)) + 0.2)
	_next_feel = _idle_t + 1.2
	_dip_t = 0.0


## 空中这会儿，这条触手的尖该在根的哪边。
func _pose(l: Leg, i: int) -> Vector2:
	var w := _air * 2.0 - 1.0
	var out := l.root.x * facing / 9.0
	var low := 13.0 if _on else 0.0    # 袍子长，触手要多伸出来一截才看得见
	var tuck := Vector2(-9.0 * facing + out * 9.0, 25.0 + low + sin(l.seed * 2.0) * 3.0)
	var open_ := Vector2(out * 25.0 + sin(l.seed) * 2.0, 16.0 + low + (1.0 - absf(out)) * 10.0)
	var down := _reach(l, i)
	down.x += (out * 9.0 + sin(l.seed * 3.0) * 3.0) * (1.0 - smoothstep(0.55, 0.95, w))
	return tuck.lerp(open_, smoothstep(-0.7, -0.05, w)).lerp(down, smoothstep(0.05, 0.6, w))


## 往落点够，够不到就先伸到自己那么长，不抻成一根棍。
func _reach(l: Leg, i: int) -> Vector2:
	return (_spots[i] - _root(l)).limit_length(27.0 + (12.0 if _on else 0.0) + l.want * 0.14)


func _limp(delta: float) -> void:
	if _air < 0.0:
		super(delta)
		return
	var w := _air * 2.0 - 1.0
	var bow := 8.0 - 2.0 * smoothstep(0.7, 1.0, w)
	var floor_ := ground - 1.0 - 10.0 * (1.0 - smoothstep(0.0, 0.12, _air))      # 还在行李山后头，别从箱子底下漏出来
	for i in legs.size():
		var l := legs[i]
		var r := _root(l)
		l.st = GROPE
		l.t = 0.0
		l.tip = r + (l.tip - r).lerp(_pose(l, i), 1.0 - exp(-delta * 18.0))
		l.tip = l.tip.lerp(r + _reach(l, i), smoothstep(0.86, 1.0, _air))
		l.tip.y = minf(l.tip.y, floor_)
		if l.tip.y > ground - 7.0:         # 快碰着地了，尖往上翘，不往地里勾
			l.st = GRIP
		var v := l.tip - r
		var side := signf(l.root.x * facing + 0.1)
		var c1 := r + Vector2(v.x * 0.1 + side * bow, v.y * 0.42)
		var c2 := l.tip + Vector2(-v.x * 0.15 - side * bow * 0.7, -v.y * 0.3)
		var k := 1.0 - exp(-delta * 26.0)
		for j in N:
			var u := j / float(N - 1)
			var p := r.bezier_interpolate(c1, c2, l.tip, u)
			p.x += sin(_clock * 8.0 + l.seed + u * 5.0) * 1.8 * sin(u * PI)
			if p.y < _y - 11.0 + (17.0 if _on else 0.0):
				p.x = clampf(p.x, _x - 11.0, _x + 11.0)
			p = l.nodes[j].lerp(p, k)
			p.y = minf(p.y, floor_ - _rad(u) + 1.2)
			l.nodes[j] = p
		l.nodes[0] = r
		l.nodes[N - 1] = l.tip
	_cloth(delta, 0)


func _cloth(delta: float, landed: int) -> void:
	super(delta, landed)
	if _dip_t < 0.0:
		return
	_dip_t += delta
	var t := _dip_t - 0.07
	dip = 3.0 if _on else 5.0
	dip *= smoothstep(-0.07, 0.0, t) if t < 0.0 else exp(-t * 9.0) * cos(t * 13.0)
	if _dip_t > 0.6:
		_dip_t = -1.0
		dip = 0.0


func _bend(l: Leg, delta: float) -> void:
	_bob += dip
	super(l, delta)
	_bob -= dip


## 直接放到某处。
func stand(x: float, y: float, face := 1) -> void:
	ground = y
	puppet = false
	carried = false
	dir = 0
	facing = face
	position = Vector2(x, y)
	place(position)


## 不在画面里的时候不走也不画。
func wake(on: bool) -> void:
	visible = on
	process_mode = Node.PROCESS_MODE_INHERIT if on else Node.PROCESS_MODE_DISABLED
	_vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS if on else SubViewport.UPDATE_DISABLED


func _back() -> Texture2D:
	var name_ := "robe_back_" + ROBE.HOOD if ROBE.worn else "hero_back"
	if not _backs.has(name_):
		_backs[name_] = HALL.art(ART + name_ + ".png")
	return _backs[name_]


func _paint() -> void:
	var was := [facing, vel, _bob]
	_bob += sag + dip
	if view != SIDE:
		facing = 1
	if march:
		vel = 30.0
		_walked += 44.0 * get_process_delta_time()
	super()
	facing = was[0]
	vel = was[1]
	_bob = was[2]
	if view == SIDE:
		return
	var top := 0 if view == BACK else 19 * TALL
	_spr.texture = _back() if view == BACK else ROBE.art("robe") if ROBE.worn else FACE
	if _spr.region_rect.size.y < TALL:
		_spr.position.y -= TALL - FRAME.y
	_spr.region_rect = Rect2(_spr.region_rect.position.x, top, FRAME.x, TALL)
	_coat.set_shader_parameter("belt", top + 45.0)
	_coat.set_shader_parameter("hem", top + (64.0 if ROBE.worn else 58.0))
