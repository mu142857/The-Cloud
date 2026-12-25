extends Node2D
## 澡堂池子的水（2026-12-25），给 scripts/zt_test.gd 用；讲解在那边的文件头。
## 用法：setup(pos, 水的图, 鸭子的图)；把 back 加在主角后面、front 加在主角前面；每帧 feed(主角脚底, 主角速度, delta)。
## pos 是 art/cat_planet/zt/layers/pos.json。ground 是「这一列的地面在哪一行」，水滴落地用。

signal splashed(at: Vector2, power: float)

const COL := 2                     # 一根水柱几格宽
const TENSION := 0.028             # 水柱往回弹多快
const DAMP := 0.030                # 晃动消得多快
const SPREAD := 0.22               # 高低往两边传多少
const GRAV := 420.0
const HALF := 10.0                 # 主角身子半宽
const HI := [Color8(228, 240, 230), Color8(196, 226, 216), Color8(150, 200, 196)]
const WET := Color8(60, 52, 70)


class Layer:
	extends Node2D
	var fn: Callable

	func _draw() -> void:
		fn.call(self)


var back := Layer.new()
var front := Layer.new()

var _x0 := 0.0
var _x1 := 0.0
var _surf := 0.0
var _bottom := 0.0
var _floor := 0.0
var _pos: Dictionary
var _tex: Texture2D
var _duck: Texture2D
var _n := 0
var _h := PackedFloat32Array()     # 每根水柱比平的水面高多少
var _v := PackedFloat32Array()
var _acc := 0.0
var _t := 0.0
var _parts: Array[Dictionary] = [] # {p, v, life, size, col, kind}  kind: 0 水花 1 身上滴的 2 泡 3 落地溅的
var _wet := PackedFloat32Array()   # 地上每一格有多湿
var _ducks: Array[Dictionary] = []
var _deep := 0.0
var _deep_max := 0.0
var _drip := 0.0
var _hero := Vector2.ZERO
var _in := false
var _waist := false
var _rng := RandomNumberGenerator.new()
var _bub := 0.0


func setup(pos: Dictionary, tex: Texture2D, duck: Texture2D) -> void:
	_pos = pos
	_tex = tex
	_duck = duck
	_x0 = pos["pool"][0]
	_x1 = pos["pool"][1]
	_surf = pos["surface"]
	_bottom = pos["bottom"]
	_floor = pos["floor"]
	_n = int((_x1 - _x0 + 1.0) / COL)
	_h.resize(_n)
	_v.resize(_n)
	_wet.resize(int(pos["size"][0]))
	_rng.seed = 13
	for d: Array in pos["ducks"]:
		_ducks.append({"x": float(d[0]), "vx": 0.0, "y": 0.0})
	back.fn = _draw_back
	front.fn = _draw_front
	back.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	front.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST


func _col(x: float) -> int:
	return clampi(int((x - _x0) / COL), 0, _n - 1)


func _inside(x: float) -> bool:
	return x >= _x0 and x <= _x1


## 这一列的水面现在在哪一行
func surface_y(x: float) -> float:
	var i := _col(x)
	return _surf - roundf(_h[i] + 0.55 * sin(x * 0.11 + _t * 1.4) * sin(x * 0.037 - _t * 0.6))


## 脚底在水面下多深（不在池子里是 0）
func depth_at(p: Vector2) -> float:
	return maxf(0.0, p.y - _surf) if _inside(p.x) else 0.0


func _ground(x: float) -> float:
	if not _inside(x):
		return _floor
	var d := minf(x - _x0, _x1 - x)
	for s: Array in _pos["steps"]:
		if d < float(s[1]):
			return s[2]
	return _bottom


func push(x: float, width: float, amount: float) -> void:
	for i in range(_col(x - width), _col(x + width) + 1):
		var u := 1.0 - absf((_x0 + i * COL) - x) / (width + 1.0)
		_v[i] += amount * maxf(u, 0.0)


func splash(at: Vector2, power: float) -> void:
	push(at.x, 9.0, -3.2 * power)                       # 中间砸下去
	push(at.x - 13.0, 5.0, 2.4 * power)                 # 两边翻起来
	push(at.x + 13.0, 5.0, 2.4 * power)
	for k in int(10 + 30 * power):
		var side := -1.0 if k % 2 == 0 else 1.0
		_parts.append({"p": at + Vector2(side * _rng.randf_range(3, 12), -1), "life": 2.0, "kind": 0,
			"v": Vector2(side * _rng.randf_range(10, 40 + 60 * power), -_rng.randf_range(55, 95 + 110 * power)),
			"size": 2 if _rng.randf() < 0.3 else 1, "col": HI[_rng.randi() % 3]})
	splashed.emit(at, power)


func feed(hero: Vector2, vel: float, delta: float) -> void:
	_t += delta
	var deep := depth_at(hero)
	var here := Vector2(hero.x, _surf)
	# 入水：脚尖一下，腰一下
	if deep > 0.5 and not _in:
		_in = true
		splash(here, 0.55)
	if deep > 20.0 and not _waist:
		_waist = true
		splash(here, 1.0)
	if deep < 12.0:
		_waist = false
	# 出水：带起一片水
	if deep <= 0.0 and _in:
		_in = false
		splash(Vector2(clampf(hero.x, _x0 + 4, _x1 - 4), _surf), 0.45)
		_drip = clampf(_deep_max / 30.0, 0.25, 1.0) * 5.0
		_deep_max = 0.0
	_deep_max = maxf(_deep_max, deep)
	# 身子往下沉、往上起，水面跟着让
	push(hero.x, HALF, -(deep - _deep) * 0.16)
	_deep = deep
	_hero = hero
	# 船头浪：前面拱起来，后面陷下去
	if deep > 5.0 and absf(vel) > 4.0:
		var k := absf(vel) / 72.0 * minf(deep, 26.0) / 26.0
		push(hero.x + signf(vel) * 13.0, 5.0, 0.30 * k)
		push(hero.x - signf(vel) * 12.0, 5.0, -0.20 * k)
	# 泡
	_bub -= delta * (1.0 + absf(vel) / 30.0) if deep > 12.0 else 0.0
	if _bub < 0.0 and deep > 12.0:
		_bub = _rng.randf_range(0.25, 0.9)
		_parts.append({"p": Vector2(hero.x + _rng.randf_range(-9, 9), hero.y - _rng.randf_range(1, 9)), "life": 4.0, "kind": 2,
			"v": Vector2(0, -_rng.randf_range(14, 24)), "size": 1, "col": HI[1], "ph": _rng.randf() * TAU})
	# 出水以后身上往下滴，越滴越稀；走过的地方是湿的
	if _drip > 0.0 and deep <= 0.0:
		_drip -= delta
		var rate := 26.0 * pow(maxf(_drip, 0.0) / 5.0, 1.6) + 1.2
		if _rng.randf() < rate * delta:
			_parts.append({"p": hero + Vector2(_rng.randf_range(-11, 11), -_rng.randf_range(4, 30)), "life": 2.0, "kind": 1,
				"v": Vector2(vel * 0.25, _rng.randf_range(0, 20)), "size": 1, "col": HI[_rng.randi() % 2 + 1]})
		if _drip > 1.5:
			_soak(hero.x, 7.0, 0.9 * minf(1.0, _drip / 3.0))
	# 水柱
	_acc += delta
	while _acc >= 1.0 / 60.0:
		_acc -= 1.0 / 60.0
		_sim()
	_move_parts(delta)
	for i in _wet.size():
		if _wet[i] > 0.0:
			_wet[i] = maxf(0.0, _wet[i] - delta / 12.0)
	for d in _ducks:
		var i := _col(d["x"] + 6.0)
		var slope := _h[mini(i + 3, _n - 1)] - _h[maxi(i - 3, 0)]
		d["vx"] = d["vx"] * (1.0 - 1.5 * delta) - slope * 14.0 * delta
		d["x"] = clampf(d["x"] + d["vx"] * delta, _x0 + 40.0, _x1 - 54.0)
	back.queue_redraw()
	front.queue_redraw()


func _soak(x: float, half: float, amount: float) -> void:
	if _inside(x):
		return
	for i in range(int(x - half), int(x + half) + 1):
		if i >= 0 and i < _wet.size() and not _inside(i):
			_wet[i] = maxf(_wet[i], amount * (0.55 + 0.45 * float((i * 7) % 5 != 0)))


func _sim() -> void:
	for i in _n:
		_v[i] += -TENSION * _h[i] - DAMP * _v[i]
		_h[i] = clampf(_h[i] + _v[i], -14.0, 16.0)
	for pass_ in 3:
		for i in _n:
			if i > 0:
				var l := SPREAD * (_h[i] - _h[i - 1])
				_v[i - 1] += l * 0.5
				_h[i - 1] += l * 0.5
			if i < _n - 1:
				var r := SPREAD * (_h[i] - _h[i + 1])
				_v[i + 1] += r * 0.5
				_h[i + 1] += r * 0.5


func _move_parts(delta: float) -> void:
	var keep: Array[Dictionary] = []
	for q in _parts:
		q["life"] -= delta
		var p: Vector2 = q["p"]
		var v: Vector2 = q["v"]
		if q["kind"] == 2:                               # 泡：晃着往上，到水面破掉
			p += Vector2(sin(_t * 5.0 + q["ph"]) * 6.0, v.y) * delta
			if p.y <= surface_y(p.x) + 1.0:
				push(p.x, 2.0, 0.35)
				continue
		elif q["kind"] == 3:                             # 落地溅起来的小点
			v.y += GRAV * delta
			p += v * delta
		else:
			v.y += GRAV * delta
			p += v * delta
			if v.y > 0.0 and _inside(p.x) and p.y >= surface_y(p.x):
				push(p.x, 2.0, -0.5 if q["kind"] == 0 else -0.3)   # 落回水里：一个小圈
				continue
			if v.y > 0.0 and p.y >= _ground(p.x):
				_soak(p.x, 1.5 if q["kind"] == 1 else 2.5, 1.0)
				for side: float in [-1.0, 1.0]:
					keep.append({"p": Vector2(p.x, _ground(p.x) - 1.0), "v": Vector2(side * _rng.randf_range(8, 20), -_rng.randf_range(20, 38)),
						"life": 0.22, "kind": 3, "size": 1, "col": q["col"]})
				continue
		q["p"] = p
		q["v"] = v
		if q["life"] > 0.0:
			keep.append(q)
	_parts = keep


func _draw_back(ci: Node2D) -> void:
	var th := float(_tex.get_height())
	for i in _n:
		var x := _x0 + i * COL
		var top := surface_y(x)
		ci.draw_texture_rect_region(_tex, Rect2(x, top, COL, _bottom - top), Rect2(i * COL, 0, COL, th), Color(1, 1, 1, 0.84))
	for d in _ducks:
		var y := surface_y(d["x"] + 6.0)
		ci.draw_texture(_duck, Vector2(roundf(d["x"]), y - float(_pos["duck_origin"][1])))
	for i in _wet.size():                               # 地上的湿印子
		if _wet[i] > 0.04:
			ci.draw_rect(Rect2(i, _floor, 1, 1), Color(WET, 0.55 * minf(1.0, _wet[i] * 1.6)))
			if _wet[i] > 0.5 and (i * 13) % 7 < 2:
				ci.draw_rect(Rect2(i, _floor, 1, 1), Color(HI[1], 0.5))      # 还没干的地方反一点光


func _draw_front(ci: Node2D) -> void:
	var th := float(_tex.get_height())
	var drift := int(_t * 5.0)
	for i in _n:
		var x := _x0 + i * COL
		var top := surface_y(x)
		ci.draw_texture_rect_region(_tex, Rect2(x, top, COL, _bottom - top), Rect2(i * COL, 0, COL, th), Color(1, 1, 1, 0.52))
		var up := _h[i] > 1.5 or absf(_v[i]) > 0.25
		if up or posmod(i * COL + drift, 11) >= 3:     # 水面一条亮线，平的时候断断续续，动的时候整条亮
			ci.draw_rect(Rect2(x, top, COL, 1), HI[0] if up else HI[1])
		if posmod(i * COL - drift, 17) < 8:
			ci.draw_rect(Rect2(x, top + 1, COL, 1), Color(HI[2], 0.7))
	if _deep > 2.0:                                     # 身子两边贴着的白沫
		for side: float in [-1.0, 1.0]:
			var fx := _hero.x + side * (HALF - 1.0)
			var fy := surface_y(fx)
			ci.draw_rect(Rect2(roundf(fx) - 1, fy, 3, 1), HI[0])
			ci.draw_rect(Rect2(roundf(fx + side * 3.0), fy + (1 if int(_t * 6.0) % 2 == 0 else 0), 2, 1), HI[0])
	for q in _parts:
		var p: Vector2 = q["p"]
		var s: int = q["size"]
		if q["kind"] == 1:                              # 滴下来的水拉成一道
			ci.draw_rect(Rect2(roundf(p.x), roundf(p.y) - 1, 1, 2), q["col"])
		else:
			ci.draw_rect(Rect2(roundf(p.x), roundf(p.y), s, s), q["col"])
