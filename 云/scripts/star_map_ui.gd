extends Control
## 星际地图的界面（2026-12-25）：整屏 480×270。中间是太阳，九颗星球各在自己的轨道上自转，飞船绕着现在这颗星球转。
## 方向键 / WASD 或鼠标挑一颗，E / 空格 / 回车 / 点一下 = 出发：飞船离开轨道，绕开太阳飞过去，绕上那颗星球，落下去，画面黑掉。
## 挑的是现在这颗 = 直接落下去。不能降落的星球框是灰的，按了只闷响一声、名字后面写一句。
## 燃料（12-25 作者要的）：上面正中一条燃料条（画法照 scripts/fuel_bar.gd：小火苗、1 像素暗轨道、3 像素琥珀色填充、右边一个数）。
##   光标放到一颗星球上：条上要烧掉的那一段变成一闪一闪的玫瑰色，那颗星球底下写「火苗 -45」。
##   不够：数字和框变成玫瑰色，名字后面写「燃料不够」，按了只闷响一声。出发以后燃料跟着飞的进度一点点降下去。
##   选项 free = true：这一次不算燃料（剧情里送你一程的时候用），条和数字都不画。
##
##   var ui: Control = preload("res://scripts/star_map_ui.gd").new()
##   add_child(ui)
##   var id: String = await ui.play({"allowed": ["forest", "river"]})   # 不给 allowed = 按 data/star_map.json 的 land
##   选项：allowed（能降落的星球 id）、sfx（Callable(name, db, pitch)，不给就自己放 audio/sfx/ 里的）、
##         auto（自动选这一颗，自测 / 自动玩用）、stay（到了以后不黑屏：试玩场景连着飞几颗用）
## 返回选的星球 id；这时 StoryState 里的 star_at 已经是它了（scripts/star_map.gd 的 arrive）。
## 画法：星球、太阳、飞船都是 tools/star_map_art.py 出的图（art/star_map/），这里只管摆、播帧和飞。
##   星球的受光方向在出图时就按它相对太阳的位置算好了，所以这里不能随便挪星球，要挪改 data 再重出图。
##   虚线、框、轨道是代码画的整格像素，不转图、不缩放。

signal done(id: String)

const STAR_MAP := preload("res://scripts/star_map.gd")
const DIR := "res://art/star_map/"
const SFX_DIR := "res://audio/sfx/"
const VIEW := Vector2(480, 270)
const CELL := 64
const FRAMES := 64
const SHIP_CELL := 17
const ORBIT_C := Color(0.62, 0.64, 0.86, 0.2)
const LINE_C := Color("#d9c9a0")
const SEL_C := Color("#e8dcb0")
const LOCK_C := Color("#7c86a0")
const FLAME := preload("res://art/level1/icon_flame.png")
const C_DIM := Color("3a4a46")          # 下面四个颜色和 fuel_bar.gd 一样
const C_AMBER := Color("f0b860")
const C_TICK := Color("ea8aa0")
const C_LOW := Color("e0607a")
const BAR_W := 84.0
const BAR_Y := 11.0
const TXT := {
	"keys": ["Arrows choose   E go", "方向键 选   E 出发", "Flèches Choisir   E Partir"],
	"no_land": ["no landing", "无法降落", "atterrissage impossible"],
	"here": ["in orbit", "现在在这里", "en orbite"],
	"no_fuel": ["not enough fuel", "燃料不够", "pas assez de carburant"],
}

var _planets: Array = []               # [{id, pos, r, tex, speed, phase, ring}]
var _allowed := {}
var _use_allowed := false
var _sel := 0
var _at := 0
var _mode := "pick"                    # pick / fly / orbit_in / land / out
var _t := 0.0
var _mt := 0.0                         # 这一段过了多久
var _ship := Vector2.ZERO
var _ship_dir := 0
var _ship_behind := false
var _ship_show := true
var _orbit_a := 0.0
var _path: Array[Vector2] = []         # 飞的那条线（三个点的贝塞尔）
var _fly_len := 1.0
var _fly_time := 2.0
var _trail: Array = []                 # [[pos, age]]
var _target := 0
var _thud_t := 0.0
var _ping_t := -1.0
var _sfx: Callable
var _stay := false
var _auto := ""
var _auto_t := 0.0
var _free := false
var _fuel_show := 0.0                  # 条上现在画的数（飞的时候慢慢降）
var _fuel_from := 0
var _fuel_to := 0
var _fuel_lbl: Label
var _cost_lbl: Label
var _cost_at := Vector2.ZERO

var _sky: TextureRect
var _far: TextureRect
var _near: TextureRect
var _twinkle: TextureRect
var _stage: Control
var _orbits: Control
var _name: Label
var _keys: Label
var _black: ColorRect
var _sun_tex: Texture2D
var _ship_tex: Texture2D
var _dot_tex: ImageTexture


func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	size = VIEW
	mouse_filter = Control.MOUSE_FILTER_STOP
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	theme = UITheme.get_theme()
	_sky = _layer("sky.png")
	_far = _layer("stars_far.png")
	_twinkle = _layer("stars_twinkle.png")
	_near = _layer("stars_near.png")
	var dot := Image.create(2, 2, false, Image.FORMAT_RGBA8)
	dot.fill(Color.WHITE)
	_dot_tex = ImageTexture.create_from_image(dot)
	_sun_tex = load(DIR + "sun.png")
	_ship_tex = load(DIR + "ship.png")
	for p in STAR_MAP.planets():
		var id := str(p["id"])
		_planets.append({"id": id, "pos": STAR_MAP.pos(id), "r": float(p.get("r", 12)), "tex": load(DIR + "planet_%s.png" % id),
			"speed": 5.0 + float(hash(id) % 40) / 10.0, "phase": hash(id) % FRAMES, "ring": id in ["home", "cat"]})
	_orbits = Control.new()
	_orbits.size = VIEW
	_orbits.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_orbits.draw.connect(_draw_orbits)
	add_child(_orbits)
	_stage = Control.new()
	_stage.size = VIEW
	_stage.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_stage.draw.connect(_draw_stage)
	add_child(_stage)
	_name = _label(Vector2(0, 236), HORIZONTAL_ALIGNMENT_CENTER, UITheme.TEXT)
	_keys = _label(Vector2(0, 252), HORIZONTAL_ALIGNMENT_CENTER, Color(UITheme.TEXT_DIM, 0.7))
	_keys.text = _tx("keys")
	_fuel_lbl = _label(Vector2(VIEW.x * 0.5 + BAR_W * 0.5 + 5, BAR_Y - 9), HORIZONTAL_ALIGNMENT_LEFT, UITheme.WARM)
	_cost_lbl = _label(Vector2.ZERO, HORIZONTAL_ALIGNMENT_LEFT, UITheme.WARM)
	_cost_lbl.size = Vector2(60, 16)
	_fuel_show = float(STAR_MAP.fuel())
	_black = ColorRect.new()
	_black.color = Color("#08080a")
	_black.size = VIEW
	_black.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_black)
	_at = _index(STAR_MAP.at())
	_sel = _at
	_orbit_a = 0.6
	_park()
	_retext()
	create_tween().tween_property(_black, "color:a", 0.0, 0.7)


func _layer(file: String) -> TextureRect:
	var r := TextureRect.new()
	r.texture = load(DIR + file)
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(r)
	return r


func _label(at: Vector2, align: int, c: Color) -> Label:
	var l := Label.new()
	l.position = at
	l.size = Vector2(VIEW.x, 16)
	l.horizontal_alignment = align
	l.add_theme_font_size_override("font_size", 14)
	l.add_theme_color_override("font_color", c)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(l)
	return l


func _tx(k: String) -> String:
	return I18n.row_text(TXT[k])


func _index(id: String) -> int:
	for i in _planets.size():
		if _planets[i]["id"] == id:
			return i
	return 0


## 开始挑。返回选的星球 id
func play(opts := {}) -> String:
	if opts.has("allowed"):
		_use_allowed = true
		for a in opts["allowed"]:
			_allowed[str(a)] = true
	_sfx = opts.get("sfx", Callable())
	_stay = bool(opts.get("stay", false))
	_free = bool(opts.get("free", false))
	_auto = str(opts.get("auto", ""))
	_retext()
	var id: String = await done
	return id


## F8「跳过」：不飞了，直接算选了第一颗能降落的
func dev_skip() -> void:
	for i in _planets.size():
		if can_land(i) and can_afford(i):
			STAR_MAP.arrive(_planets[i]["id"])
			done.emit(_planets[i]["id"])
			return


func cost_to(i: int) -> int:
	return 0 if _free else STAR_MAP.cost(_planets[_at]["id"], _planets[i]["id"])


func can_afford(i: int) -> bool:
	return cost_to(i) <= STAR_MAP.fuel()


func can_land(i: int) -> bool:
	var id: String = _planets[i]["id"]
	if _use_allowed:
		return _allowed.has(id)
	return STAR_MAP.land_scene(id) != ""


# ---------------------------------------------------------------- 每帧
func _process(dt: float) -> void:
	_t += dt
	_mt += dt
	_thud_t = maxf(0.0, _thud_t - dt)
	if _ping_t >= 0.0:
		_ping_t += dt
		if _ping_t > 0.6:
			_ping_t = -1.0
	for tr in _trail:
		tr[1] += dt
	while not _trail.is_empty() and _trail[0][1] > 1.4:
		_trail.pop_front()
	_twinkle.modulate.a = 0.45 + 0.4 * sin(_t * 2.3)
	var want: Vector2 = (VIEW * 0.5 - _planets[_sel]["pos"]) * 0.012   # 近处的星星跟着光标挪一两格
	_near.position = _near.position.lerp(want, minf(1.0, dt * 3.0)).round() if _near.position.distance_to(want) > 1.0 else _near.position
	match _mode:
		"pick":
			_orbit_a += dt * 1.15
			_park()
			if _auto != "":
				_auto_t += dt
				if _auto_t > 1.0 and _sel != _index(_auto):
					_set_sel(_index(_auto))
				elif _auto_t > 2.2:
					_auto = ""
					_choose()
		"fly":
			var k := clampf(_mt / _fly_time, 0.0, 1.0)
			var e := k * k * (3.0 - 2.0 * k)
			var was := _ship
			_fuel_show = lerpf(float(_fuel_from), float(_fuel_to), e)
			_ship = _bezier(e)
			var tan := _bezier(minf(e + 0.02, 1.0)) - _bezier(maxf(e - 0.02, 0.0))
			_ship_dir = _dir16(tan)
			_ship_behind = false
			if _trail.is_empty() or (_trail[-1][0] as Vector2).distance_to(_ship) >= 5.0:
				_trail.append([was.round(), 0.0])
			if k >= 1.0:
				_fuel_show = float(_fuel_to)
				_at = _target
				STAR_MAP.arrive(_planets[_at]["id"])
				_orbit_a = _enter_angle()
				_mode = "orbit_in"
				_mt = 0.0
				_sound("nav_beep", -10.0, 1.2)
				_retext()
		"orbit_in":
			_orbit_a += dt * 1.6
			_park()
			if _mt > (2.4 if _stay else 1.5):
				if _stay:
					_mode = "pick"
					done.emit(_planets[_at]["id"])
				else:
					_begin_land()
		"land":
			var c: Vector2 = _planets[_at]["pos"]
			var k2 := clampf(_mt / 0.7, 0.0, 1.0)
			_ship = _land_from.lerp(c, k2 * k2)
			_ship_dir = _dir16(c - _land_from)
			_ship_behind = false
			_ship_show = k2 < 0.82
			if k2 >= 0.82 and _ping_t < 0.0 and _mode == "land" and not _pinged:
				_pinged = true
				_ping_t = 0.0
				_sound("small_click", -8.0, 0.8)
			if _mt > 1.2:
				_mode = "out"
				_mt = 0.0
				var tw := create_tween()
				tw.tween_property(_black, "color:a", 1.0, 0.8)
				tw.tween_callback(func(): done.emit(_planets[_at]["id"]))
	_stage.queue_redraw()


var _land_from := Vector2.ZERO
var _pinged := false


func _begin_land() -> void:
	STAR_MAP.arrive(_planets[_at]["id"])
	_mode = "land"
	_mt = 0.0
	_pinged = false
	_land_from = _ship
	_sound("ship_whoosh", -10.0, 1.1)


func _orbit_r(i: int) -> float:
	return _planets[i]["r"] + (13.0 if _planets[i]["ring"] else 7.0)


## 停着的时候：绕着现在这颗星球转（椭圆和轨道一样压扁；转到后半圈时在星球后面）
func _park() -> void:
	var c: Vector2 = _planets[_at]["pos"]
	var r := _orbit_r(_at)
	var k := float(STAR_MAP.data().get("tilt", 0.42))
	_ship = c + Vector2(cos(_orbit_a) * r, sin(_orbit_a) * r * k)
	_ship_dir = _dir16(Vector2(-sin(_orbit_a), cos(_orbit_a) * k))
	_ship_behind = sin(_orbit_a) < 0.0
	_ship_show = true


func _dir16(v: Vector2) -> int:
	if v.length_squared() < 0.0001:
		return _ship_dir
	return posmod(roundi(v.angle() / TAU * 16.0), 16)


## 从 a 飞到 b 的线：中间那个点往背着太阳的一侧推，离太阳越近推得越多（不从太阳上穿过去）
func _make_path(a: Vector2, b: Vector2) -> Array[Vector2]:
	var mid := (a + b) * 0.5
	var along := (b - a).normalized()
	var side := Vector2(-along.y, along.x)
	var sun := STAR_MAP.sun()
	if side.dot(mid - sun) < 0.0:
		side = -side
	var push := (b - a).length() * 0.14 + maxf(0.0, 62.0 - mid.distance_to(sun)) * 1.5
	return [a, mid + side * push, b]


func _bezier(k: float) -> Vector2:
	var a := _path[0].lerp(_path[1], k)
	var b := _path[1].lerp(_path[2], k)
	return a.lerp(b, k)


func _path_to(i: int, from: Vector2) -> Array[Vector2]:
	var c: Vector2 = _planets[i]["pos"]
	var r := _orbit_r(i)
	var k := float(STAR_MAP.data().get("tilt", 0.42))
	var side := -1.0 if from.x < c.x else 1.0          # 从哪边来就进哪边的轨道
	return _make_path(from, c + Vector2(side * r, 0.0) * Vector2(1, k))


func _enter_angle() -> float:
	return PI if _ship.x < _planets[_at]["pos"].x else 0.0


# ---------------------------------------------------------------- 画
## 轨道：一圈挨着的整格小点，淡淡的一条线。只画一次（单独一层，不跟着每帧重画）
func _draw_orbits() -> void:
	var sun := STAR_MAP.sun()
	var k := float(STAR_MAP.data().get("tilt", 0.42))
	for p in STAR_MAP.planets():
		var o := float(p.get("orbit", 0))
		var n := int(o * 2.3)
		var last := Vector2(-99, -99)
		for j in n:
			var a := TAU * float(j) / float(n)
			var q := (sun + Vector2(cos(a) * o, sin(a) * o * k)).round()
			if q != last and j % 3 != 2:               # 每三格空一格：一条细虚线
				_px(_orbits, q, ORBIT_C)
			last = q


func _draw_stage() -> void:
	var d := _stage
	var sun := STAR_MAP.sun()
	d.draw_texture_rect_region(_sun_tex, Rect2(sun - Vector2(32, 32), Vector2(CELL, CELL)),
		Rect2(float(int(_t * 5.0) % 6) * CELL, 0, CELL, CELL))
	# 预览的虚线（挑的时候）：从飞船现在这颗到光标那颗，小点顺着方向走
	if _mode == "pick" and _sel != _at:
		var pth := _path_to(_sel, _planets[_at]["pos"])
		_dots(d, pth, Color((LINE_C if can_afford(_sel) else C_LOW) if can_land(_sel) else LOCK_C, 0.9), 8.0, fmod(_t * 10.0, 8.0), _orbit_r(_at))
	# 飞过的尾迹
	for tr in _trail:
		var a2 := clampf(1.0 - float(tr[1]) / 1.4, 0.0, 1.0)
		_px(d, tr[0], Color(LINE_C, a2 * 0.85), 2.0 if a2 > 0.45 else 1.0)
	if _ship_show and _ship_behind:
		_draw_ship(d)
	# 星球：从上往下画（下面的离我们近，压在上面的前面）
	var order := range(_planets.size())
	order.sort_custom(func(a, b): return _planets[a]["pos"].y < _planets[b]["pos"].y)
	for i in order:
		var pl: Dictionary = _planets[i]
		var f := (int(_t * float(pl["speed"])) + int(pl["phase"])) % FRAMES
		d.draw_texture_rect_region(pl["tex"], Rect2((pl["pos"] as Vector2) - Vector2(32, 32), Vector2(CELL, CELL)),
			Rect2(f * CELL, STAR_MAP.row(pl["id"]) * CELL, CELL, CELL))
	# 落下去的那一下：星球边上一圈往外散的小点
	if _ping_t >= 0.0:
		var c: Vector2 = _planets[_at]["pos"]
		var rr := float(_planets[_at]["r"]) + 2.0 + _ping_t * 22.0
		for j in 20:
			var a3 := TAU * float(j) / 20.0
			_px(d, (c + Vector2(cos(a3), sin(a3)) * rr).round(), Color(SEL_C, 1.0 - _ping_t / 0.6))
	if _ship_show and not _ship_behind:
		_draw_ship(d)
	if _mode == "pick":
		_draw_reticle(d, _sel)
	_draw_fuel(d)


## 一格像素（轨道、虚线、尾迹、落地那一圈都用它）
func _px(d: Control, at: Vector2, c: Color, w := 1.0) -> void:
	d.draw_texture_rect(_dot_tex, Rect2(at, Vector2(w, w)), false, c)


func _draw_ship(d: Control) -> void:
	var row := 0
	if _mode in ["fly", "land"]:
		row = 1 + int(_t * 14.0) % 2
	d.draw_texture_rect_region(_ship_tex, Rect2(_ship.round() - Vector2(8, 8), Vector2(SHIP_CELL, SHIP_CELL)),
		Rect2(_ship_dir * SHIP_CELL, row * SHIP_CELL, SHIP_CELL, SHIP_CELL))


## 沿贝塞尔每隔 gap 像素一个点；skip = 起点附近不画（飞船绕着的那一圈里）
func _dots(d: Control, pth: Array[Vector2], c: Color, gap: float, phase: float, skip: float) -> void:
	_path = pth
	var prev := pth[0]
	var acc := -phase
	for s in range(1, 121):
		var p := _bezier(float(s) / 120.0)
		acc += prev.distance_to(p)
		prev = p
		if acc >= gap:
			acc -= gap
			if p.distance_to(pth[0]) > skip and p.distance_to(pth[2]) > 3.0:
				_px(d, p.round(), c, 2.0)


## 选中的框：四个角各一个小折角，一秒两下一张一合
func _draw_reticle(d: Control, i: int) -> void:
	var c: Vector2 = _planets[i]["pos"]
	var ok := can_land(i)
	var h := float(_planets[i]["r"]) + (5.0 if not _planets[i]["ring"] else 9.0) + (1.0 if int(_t * 2.0) % 2 == 0 else 0.0)
	var col := (SEL_C if can_afford(i) else C_LOW) if ok else LOCK_C
	var off := Vector2(roundf(sin(_thud_t * 40.0) * 2.0), 0) if _thud_t > 0.0 else Vector2.ZERO
	for sx in [-1.0, 1.0]:
		for sy in [-1.0, 1.0]:
			var corner: Vector2 = (c + Vector2(sx * h, sy * h) + off).round()
			d.draw_rect(Rect2(corner + Vector2(-2 if sx > 0 else 0, 0), Vector2(3, 1)), col)
			d.draw_rect(Rect2(corner + Vector2(0, -2 if sy > 0 else 0), Vector2(1, 3)), col)


func _retext() -> void:
	if _name == null:
		return
	var id: String = _planets[_sel]["id"]
	var s := STAR_MAP.name_of(id)
	if _mode == "pick":
		if not can_land(_sel):
			s += "   " + _tx("no_land")
		elif not can_afford(_sel):
			s += "   " + _tx("no_fuel")
		elif _sel == _at:
			s += "   " + _tx("here")
	_name.text = s
	_name.add_theme_color_override("font_color", LOCK_C if not can_land(_sel) else (C_LOW if not can_afford(_sel) and _mode == "pick" else UITheme.TEXT))
	if _mode == "pick":
		_fuel_show = float(STAR_MAP.fuel())
	_place_cost()
	_keys.text = _tx("keys")
	_keys.visible = _mode == "pick"


## 光标那颗星球底下的「火苗 -45」：能降落、不是现在这颗才写；太靠下就挪到星球上面
func _place_cost() -> void:
	var c := cost_to(_sel)
	_cost_lbl.visible = _mode == "pick" and not _free and _sel != _at and can_land(_sel)
	if not _cost_lbl.visible:
		return
	_cost_lbl.text = "-%d" % c
	_cost_lbl.add_theme_color_override("font_color", UITheme.WARM if can_afford(_sel) else C_LOW)
	var p: Vector2 = _planets[_sel]["pos"]
	var h := float(_planets[_sel]["r"]) + (9.0 if not _planets[_sel]["ring"] else 13.0)
	var w := UITheme.font().get_string_size(_cost_lbl.text, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x + 10.0
	var y := p.y + h if p.y + h + 16.0 < 232.0 else p.y - h - 15.0
	_cost_at = Vector2(roundf(p.x - w * 0.5), roundf(y))
	_cost_lbl.position = _cost_at + Vector2(10, 0)


## 上面正中的燃料条
func _draw_fuel(d: Control) -> void:
	if _free:
		_fuel_lbl.visible = false
		return
	var mx := float(STAR_MAP.fuel_max())
	var x0 := roundf(VIEW.x * 0.5 - BAR_W * 0.5)
	d.draw_texture(FLAME, Vector2(x0 - 11, BAR_Y - 6))
	d.draw_rect(Rect2(x0, BAR_Y, BAR_W, 1), C_DIM)
	var have := clampf(_fuel_show / mx, 0.0, 1.0)
	var fill := roundf(BAR_W * have)
	var aiming := _mode == "pick" and _sel != _at and can_land(_sel)
	var spend := minf(roundf(BAR_W * float(cost_to(_sel)) / mx), fill) if aiming else 0.0
	var enough := can_afford(_sel)
	var blink := int(_t * 3.0) % 2 == 0
	if aiming and not enough:                           # 不够：整条一闪一闪变玫瑰色
		d.draw_rect(Rect2(x0, BAR_Y - 1, fill, 3), C_LOW if blink else C_AMBER)
	else:
		d.draw_rect(Rect2(x0, BAR_Y - 1, fill - spend, 3), C_AMBER)
		if spend > 0.0:                                 # 这一趟要烧掉的那一段
			d.draw_rect(Rect2(x0 + fill - spend, BAR_Y - 1, spend, 3), C_TICK if blink else Color(C_TICK, 0.45))
	_fuel_lbl.text = str(int(round(_fuel_show)))
	if _cost_lbl.visible:
		d.draw_texture(FLAME, _cost_at + Vector2(0, 3))


# ---------------------------------------------------------------- 操作
func _set_sel(i: int) -> void:
	if i == _sel or i < 0:
		return
	_sel = i
	_sound("tick", -12.0, 1.0)
	_retext()


## 往一个方向找最近的一颗：方向对得越正、离得越近越优先
func _step(dir: Vector2) -> void:
	var best := -1
	var best_s := 1e9
	var from: Vector2 = _planets[_sel]["pos"]
	for i in _planets.size():
		if i == _sel:
			continue
		var v: Vector2 = (_planets[i]["pos"] as Vector2) - from
		var along := v.dot(dir)
		if along <= 4.0:
			continue
		var across := absf(v.dot(Vector2(-dir.y, dir.x)))
		if across > along * 2.2:
			continue
		var s := along + across * 2.0
		if s < best_s:
			best_s = s
			best = i
	_set_sel(best)


func _hit(p: Vector2) -> int:
	var best := -1
	var bd := 1e9
	for i in _planets.size():
		var dd := p.distance_to(_planets[i]["pos"])
		if dd <= float(_planets[i]["r"]) + 7.0 and dd < bd:
			bd = dd
			best = i
	return best


func _choose() -> void:
	if _mode != "pick":
		return
	if not can_land(_sel) or not can_afford(_sel):
		_thud_t = 0.35
		_sound("thud", -10.0, 0.9)
		return
	_sound("flight_select", -8.0, 1.0)
	_keys.visible = false
	if _sel == _at:
		_begin_land()
		_retext()
		return
	_fuel_from = STAR_MAP.fuel()
	_fuel_to = _fuel_from - cost_to(_sel)
	if not _free:
		STAR_MAP.set_fuel(_fuel_to)             # 出发那一下就扣（存档里的数是对的），条上跟着飞的进度慢慢降
	_target = _sel
	_path = _path_to(_sel, _ship)
	_fly_len = _path[0].distance_to(_path[1]) + _path[1].distance_to(_path[2])
	_fly_time = clampf(_fly_len / 62.0, 1.6, 3.6)
	_mode = "fly"
	_mt = 0.0
	_trail.clear()
	_sound("engine_boost", -12.0, 1.0)
	_retext()


func _input(event: InputEvent) -> void:
	if not is_visible_in_tree():
		return
	var vp := get_viewport()
	if event is InputEventKey and event.pressed and not event.echo:
		if _mode == "pick" and _auto == "":
			var k: int = event.keycode
			if k in [KEY_LEFT, KEY_A]:
				_step(Vector2.LEFT)
			elif k in [KEY_RIGHT, KEY_D]:
				_step(Vector2.RIGHT)
			elif k in [KEY_UP, KEY_W]:
				_step(Vector2.UP)
			elif k in [KEY_DOWN, KEY_S]:
				_step(Vector2.DOWN)
			elif k in [KEY_E, KEY_SPACE, KEY_ENTER, KEY_KP_ENTER, KEY_Z]:
				_choose()
			else:
				return
		vp.set_input_as_handled()
		return
	if _mode != "pick" or _auto != "":
		return
	if event is InputEventMouseMotion:
		var i := _hit(event.position)
		if i >= 0:
			_set_sel(i)
		return
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		var i := _hit(event.position)
		if i >= 0:
			_set_sel(i)
			_choose()
		vp.set_input_as_handled()


func _sound(n: String, db: float, pitch := 1.0) -> void:
	if _sfx.is_valid():
		_sfx.call(n, db, pitch)
		return
	var path := SFX_DIR + n + ".wav"
	if not ResourceLoader.exists(path):
		return
	var pl := AudioStreamPlayer.new()
	pl.stream = load(path)
	pl.volume_db = db
	pl.pitch_scale = pitch
	pl.bus = "SFX" if AudioServer.get_bus_index("SFX") >= 0 else "Master"
	add_child(pl)
	pl.finished.connect(pl.queue_free)
	pl.play()
