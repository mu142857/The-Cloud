extends Node2D
## 区域里运行时画的小效果，一种一个节点，area.gd 按 walk.json 的 effects 建。都是从旧工程搬来的，硬边像素。
##   sand          贴地被风从左往右吹的沙，隔 5~11 秒来一阵大的（云/scripts/canyon_test.gd 的 SandDrift）
##   slot_light    狭缝顶上斜着漏下来的光尘（云/scripts/canyon_slot_test.gd）
##   sifting       筛布底下漏的细沙；ration_water / assay_water  水槽和净水盂，跟着 publicwater 变（云/scripts/canyon_*_test.gd）

const KINDS := ["sand", "slot_light", "sifting", "ration_water", "assay_water"]
const VIEW := Vector2(480, 270)
const SAND_MAX := 70
const SAND := [Color(0.88, 0.76, 0.62, 0.45), Color(0.8, 0.66, 0.56, 0.4), Color(0.92, 0.82, 0.7, 0.35)]

var area: Node2D
var spec: Dictionary
var t := 0.0
var _p: Array[Dictionary] = []
var _rng := RandomNumberGenerator.new()
var _gust := 0.0
var _next_gust := 6.0
var _acc := 0.0

func _ready() -> void:
	_rng.seed = 1202

func _process(dt: float) -> void:
	t += dt
	if spec.kind == "sand": _sand(dt)
	queue_redraw()

func _draw() -> void:
	match str(spec.kind):
		"sand":
			for p in _p:
				var c: Color = p.c
				c.a *= clampf(minf(p.age / 0.4, (p.life - p.age) / 0.8), 0.0, 1.0)
				draw_rect(Rect2(roundf(p.x), roundf(p.y), p.len, 1), c)
		"slot_light": _slot_light()
		"sifting":
			var at: Vector2 = area.v(spec.p)
			var wh: Vector2 = area.v(spec.size)
			for j in 12:
				var age := fposmod(t * (0.16 + float(j % 5) * 0.016) + j * 0.177, 1.0)
				var pos := at + Vector2(wh.x * (age * 0.5 + 0.13 * sin(age * 5 + j)), wh.y * age)
				draw_rect(Rect2(pos.round(), Vector2(2 if j % 5 == 0 else 1, 1)), Color8(184, 130, 99, roundi(120 * (1 - age))))
		"ration_water", "assay_water": _water()

# ---------------------------------------------------------------- 风沙
## 每颗沙记着自己离地多高，跟着脚下那层地面起伏走（谷底是平的，故岸和天阶有坡、有好几层）。
func _sand(dt: float) -> void:
	if _p.is_empty() and t <= dt * 1.5:
		for i in 24: _spawn(true)
	_next_gust -= dt
	if _next_gust <= 0.0:
		_gust = 1.0
		_next_gust = _rng.randf_range(5.0, 11.0)
	_gust = maxf(0.0, _gust - dt * 0.45)
	_acc += dt * (6.0 + 22.0 * _gust)
	while _acc >= 1.0:
		_acc -= 1.0
		_spawn(false)
	var k := 1.0 + 1.3 * _gust
	for p in _p:
		p.age += dt
		p.x += p.v * k * dt
		p.gy = area.floor_y(p.x, p.gy, 12.0)
		p.y = p.gy - p.h + 1.5 * sin(p.age * 2.2 + p.ph) - p.age * 1.2
	_p = _p.filter(func(p): return p.age < p.life and p.y < p.gy + 1.0)

func _spawn(anywhere: bool) -> void:
	if _p.size() >= SAND_MAX: return
	var o: Vector2 = area.origin
	var x := o.x - 10.0 + (_rng.randf_range(0.0, 500.0) if anywhere else _rng.randf_range(-20.0, 60.0))
	var on: Array = area.floors_at(x).filter(func(y): return y > o.y and y < o.y + VIEW.y + 20.0)
	if on.is_empty(): return
	var gy: float = on[_rng.randi() % on.size()]
	var h := _rng.randf_range(10.0, 60.0) if _rng.randf() < 0.18 else _rng.randf_range(0.0, 9.0)
	_p.append({"x": x, "y": gy - h, "gy": gy, "h": h, "v": _rng.randf_range(28.0, 60.0), "ph": _rng.randf() * TAU,
		"len": [1, 1, 2, 2, 3][_rng.randi() % 5], "c": SAND[_rng.randi() % SAND.size()],
		"life": _rng.randf_range(2.0, 5.0), "age": 0.0})

# ---------------------------------------------------------------- 狭缝的光
## 光尘挂在 0.38 层的天缝上，下端止于路面后方，近侧的崖和人画在它上面。
func _slot_light() -> void:
	var o: Vector2 = area.origin
	for anchor in [165.0, 624.0, 882.0]:
		var rx := fposmod(anchor - o.x * 0.38, 960.0)
		for off in [-960.0, 0.0]:
			var sx: float = rx + off
			if sx > VIEW.x + 14.0 or sx + 218.0 * 0.83 + 23.0 < 0.0: continue
			for j in 6:
				var y0 := roundf(218.0 * j / 6.0)
				var y1 := roundf(218.0 * (j + 1) / 6.0)
				for k in 3:
					var m: float = [1.0, 0.64, 0.31][k]
					var w0 := (14.0 + 0.037 * y0) * m
					var w1 := (14.0 + 0.037 * y1) * m
					draw_colored_polygon(PackedVector2Array([
						o + Vector2(roundf(sx + 0.83 * y0 - w0), y0), o + Vector2(roundf(sx + 0.83 * y0 + w0), y0),
						o + Vector2(roundf(sx + 0.83 * y1 + w1), y1), o + Vector2(roundf(sx + 0.83 * y1 - w1), y1)]),
						Color8(255, 221, 164, roundi((1.0 - j * 0.116) * float([24, 17, 12][k]))))

# ---------------------------------------------------------------- 水
func _water() -> void:
	var wh: Vector2 = area.v(spec.size)
	var q: Vector2 = ((area.v(spec.p) as Vector2) - wh / 2).round()
	var open: bool = area.main.flag("publicwater")
	if open != (spec.kind == "ration_water"):       # 水要么在公共石槽里，要么在验色房的净水盂里
		draw_line(q + Vector2(4, wh.y), q + Vector2(wh.x - 4, wh.y), Color8(145, 106, 91), 1)
		return
	draw_colored_polygon(PackedVector2Array([q + Vector2(1, 1), q + Vector2(wh.x - 3, 0), q + Vector2(wh.x, 1),
		q + Vector2(wh.x - 3, wh.y), q + Vector2(4, wh.y)]), Color8(136, 158, 150))
	var off := roundf((0.5 + 0.5 * sin(t * 0.6)) * wh.x * 0.22)
	draw_line(q + Vector2(2 + off, 1), q + Vector2(wh.x * 0.54 + off, 1), Color8(211, 199, 162), 1)
