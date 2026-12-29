extends Node2D
## 活气：烟囱的烟、面铺锅上的白气、偶尔飞过的一群鸟、飘过去的草籽、光束里的尘。air.gd 建两个：远的画在世界后面，近的画在人前面。
## 每 0.1 秒重画一次。位置全是「现在第几秒」的函数（只有鸟记着什么时候飞的，草籽跟着风，走了多远是 air.gd 攒的），所以走远了不用管。和 tools/air_look.py 的同名函数算法一样。

const CELL := 40
const MID := [206.0, 236.0]          # 烟、汽那两行大概多亮：图只能乘颜色，用它换算「混进空气的颜色」

const INDOOR := preload("res://planets/scripts/indoor.gd")
var air: Node
var near := false
var drawn := 0                       # 这一格画了几样，自测看
var _puff: Texture2D
var _motes := {}
var _flock := {}                     # {t0, y, n, dir}
var _flight: Node2D
var _wait := 12.0                    # 下一群鸟还有几秒
var _rng := RandomNumberGenerator.new()

func _ready() -> void:
	_puff = load("res://planets/art/air/puff.png")
	if near: _motes = JSON.parse_string(FileAccess.get_file_as_string("res://planets/art/air/motes.json"))
	else:
		_flight = Node2D.new()
		add_child(_flight)
		_flight.draw.connect(_birds)
	set_process(false)

# 扇翅仍用烟尘的节拍，整群的位置每帧跟着天空走。脚下的路和镜头不改变飞速。
func _process(_dt: float) -> void:
	var go: float = (air.main.clock - _flock.t0) * air.spec["鸟"]["快"]
	var x := -20.0 + go if _flock.dir > 0 else 500.0 - go
	_flight.global_position = air.main.area.origin + Vector2(roundf(x), _flock.y)

func beat() -> void:
	position = air.home
	if not near:
		_fly()
		if not _flock.is_empty(): _flight.queue_redraw()
	queue_redraw()

func _fly() -> void:
	var b: Dictionary = air.spec["鸟"]
	var t: float = air.main.clock
	if not _flock.is_empty():
		if t - _flock.t0 > 560.0 / float(b["快"]):
			_flock = {}
			_flight.hide()
			set_process(false)
		return
	_wait -= float(air.spec["一格"])
	if _wait > 0.0: return
	_wait = _rng.randf_range(b["隔"][0], b["隔"][1])
	call_flock()

func call_flock() -> void:
	var b: Dictionary = air.spec["鸟"]
	_flock = {"t0": air.main.clock, "y": roundf(_rng.randf_range(b["高"][0], b["高"][1])), "n": _rng.randi_range(b["几只"][0], b["几只"][1]), "dir": 1 if _rng.randf() < 0.5 else -1}
	_process(0.0)
	_flight.show()
	_flight.queue_redraw()
	set_process(true)

func _cam() -> Vector2:
	return air.main.area.origin - air.home

static func _h(n: float) -> float:
	var v := sin(n * 12.9898) * 43758.5453
	return v - floorf(v)

static func _fr(v: float) -> float:
	return v - floorf(v)

func _draw() -> void:
	drawn = 0
	if air == null or not air.on: return
	var t: float = air.seconds()
	var cam := _cam()
	for s in air.spec["烟"]: if bool(s.get("远", false)) != near: _smoke(s, t, cam)
	if near:
		_dust(t, cam)
		_crack(t, cam)
		_seeds(t, cam)
	elif not _flock.is_empty(): drawn += int(_flock.n)

func _smoke(s: Dictionary, t: float, cam: Vector2) -> void:
	var at := Vector2(s["在"][0], s["在"][1])
	if not Rect2(cam, Vector2(480, 270)).intersects(Rect2(at.x - 20, at.y - s["升"] - 30, float(s["飘"]) + 50, float(s["升"]) + 50)): return
	var row := 0 if s["色"] == "烟" else 1
	var now: Dictionary = air.now
	var tone: Vector3 = now["远"] if s.get("远", false) else (now["亮"] as Vector3).lerp(now["暗"], now["底"] * 0.8)
	var num := int(s["颗"])
	var clear := _clear(cam)
	var ages := []
	for i in num: ages.append([_fr(t / s["命"] + float(i) / num), i])
	ages.sort_custom(func(p, q): return p[0] > q[0])           # 老的在后面
	for e in ages:
		var a: float = e[0]
		var n: float = floorf(t / s["命"] + float(e[1]) / num) * 7.0 + e[1]
		var p := at + Vector2(s["飘"] * pow(a, 1.35) + (_h(n) - 0.5) * 14.0 * a, -s["升"] * (1.0 - pow(1.0 - a, 1.8)) + (_h(n + 3.0) - 0.5) * 10.0 * a)
		var big: float = s["大"][0] + (s["大"][1] - s["大"][0]) * pow(a, 0.8)
		var k := clampi(roundi((big - 3.0) / 2.0 + maxf(0.0, a - 0.72) * 14.0), 0, 7) if row == 0 else clampi(int(a * 8.0), 0, 7)
		var fog := 0.15 + 0.5 * a
		var c: Vector3 = tone * (1.0 - fog) + now["气色"] / MID[row] * fog
		draw_texture_rect_region(_puff, Rect2(p.floor() - Vector2(20, 20), Vector2(CELL, CELL)), Rect2(k * CELL, row * CELL, CELL, CELL),
			Color(c.x, c.y, c.z, (0.80 if row == 0 else 0.62) * (1.0 - floorf(a * 5.0) / 5.0 * 0.7) * _over(clear, p)))
		drawn += 1

const WING := [[-1, 0, 0, 0, -1], [0, 0, 0, 0, 0], [1, 0, 0, 0, 1], [0, 0, 0, 0, 0]]

func _birds() -> void:
	if _flock.is_empty(): return
	var t: float = air.seconds()
	var c := Color(str(air.spec["鸟"]["色"])) * Color(air.now["远"].x, air.now["远"].y, air.now["远"].z)
	for i in int(_flock.n):
		var side := (i + 1) / 2 * (1 if i % 2 else -1)
		var p: Vector2 = Vector2((-absi(side) * 9 + _h(i) * 5.0) * _flock.dir, side * 5 + _h(i + 9) * 4.0).floor()
		var up: Array = WING[int(floorf(t * 5.0 + _h(i + 4) * 4.0)) % 4]
		for dx in 5: _flight.draw_rect(Rect2(p.x + dx - 2, p.y + up[dx], 1, 1), c)

## 前墙开着的屋子：[里面从哪到哪, 墙没了几成]。前面这一层的草籽、烟到了那儿就淡掉，不然看着是飘在屋里的
func _clear(cam: Vector2) -> Array:
	var out := []
	var area: Node2D = air.main.area
	if near and area.town: for h in area.town.opened(cam + air.home + Vector2(240, 135)):
		var r: Rect2 = area.town.span(h)
		out.append([Rect2(r.position - air.home, r.size), INDOOR.dark_of(h)])      # 这里画的都是镇坐标
	return out

static func _over(clear: Array, p: Vector2) -> float:
	var k := 1.0
	for q in clear: if q[0].has_point(p): k = minf(k, 1.0 - float(q[1]))
	return k

## 光束里的尘：每颗从光束里随便一处冒出来，慢慢往上飘一小段
func _dust(t: float, cam: Vector2) -> void:
	var now: Dictionary = air.now
	if now["束"] <= 0.05: return
	var life: float = air.spec["光尘"]["命"]
	var num := int(air.spec["光尘"]["颗"])
	var c := Color(now["束色"].x / 255.0, now["束色"].y / 255.0, now["束色"].z / 255.0)
	for l in air.lights():
		var pts: Array = _motes.get(l.id, {}).get(air.part_now(), [])
		if pts.is_empty(): continue
		for i in num:
			var u := t / life + float(i) / num
			var age := _fr(u)
			var n := floorf(u) * 13.0 + i
			var q: Array = pts[int(_h(n) * pts.size())]
			var p: Vector2 = l.move + Vector2(floorf(q[0] + 2.0 * sin(age * 3.0 + n)), floorf(q[1] - 9.0 * age))
			if age <= 0.08 or age >= 0.92 or not Rect2(cam, Vector2(480, 270)).has_point(p): continue
			draw_rect(Rect2(p, Vector2.ONE), Color(c, (0.8 if q[2] > 1 else 0.55) * minf(now["束"], 1.0)))
			drawn += 1

## 石缝漏下来的一线光里的灰（air_new.json「缝尘」）：慢慢往下沉，左右晃一点，两头淡。画在黑道压暗那层上头，不跟着变暗，
## 所以人在崖外头、洞还盖着的时候要自己收掉
func _crack(t: float, cam: Vector2) -> void:
	for q: Dictionary in air.spec.get("缝尘", []):
		if not q["开"]: continue
		var a := Vector2(q["从"][0], q["从"][1])
		var b := Vector2(q["到"][0], q["到"][1])
		if not Rect2(cam, Vector2(480, 270)).intersects(Rect2(a, Vector2.ZERO).expand(b).grow(8.0)): continue
		var gou: Node = air.main.area.gou
		var seen: float = 1.0 - smoothstep(0.55, 1.0, float(gou.face)) if gou else 1.0
		if seen <= 0.0: continue
		var c := Color8(int(q["色"][0]), int(q["色"][1]), int(q["色"][2])).lerp(Color8(int(q["晚色"][0]), int(q["晚色"][1]), int(q["晚色"][2])), float(air.dusk()))
		for i in int(q["颗"]):
			var u := t / float(q["命"]) + float(i) / float(q["颗"])
			var age := _fr(u)
			var n := floorf(u) * 13.0 + i
			var s := 0.04 + 0.84 * _h(n) + 0.10 * age          # 在光里从上往下几成
			var w := lerpf(float(q["宽"][0]), float(q["宽"][1]), s) * 0.5
			var p := a.lerp(b, s) + Vector2(clampf((_h(n + 7.0) - 0.5) * w * 2.0 + sin(age * 3.0 + n), -w, w), 0.0)
			var k := floorf(sin(age * PI) * 4.0 + 0.5) / 4.0 * float(q["透"][1] if _h(n + 3.0) > 0.6 else q["透"][0]) * seen
			if k <= 0.0: continue
			draw_rect(Rect2(p.floor(), Vector2.ONE), Color(c, k))
			drawn += 1

func _seeds(t: float, cam: Vector2) -> void:
	var k: Dictionary = air.spec["草籽"]
	var c := Color8(255, 248, 228) * lerpf(1.0, 0.8, air.now["底"])
	var clear := _clear(cam)
	for i in int(k["颗"]):
		var x := floorf(fposmod(_h(i + 20) * 560.0 + air.blown * lerpf(k["快"][0], k["快"][1], _h(i)) - (cam.x + air.lap) * 0.9, 560.0) - 40.0) + cam.x
		var y := floorf(60.0 + _h(i + 31) * 150.0 + 9.0 * sin(t * 0.7 + i * 2) - 4.0 * sin(t * 1.9 + i)) + cam.y
		if air.under(Vector2(x, y + 6.0)) > 0.0 or y > air.ground_y(x) - 6.0: continue
		var k_ := _over(clear, Vector2(x, y))
		draw_rect(Rect2(x, y, 1, 1), Color(c, 0.9 * k_))
		draw_rect(Rect2(x, y - 1, 1, 1), Color(c, 0.5 * k_))
		draw_rect(Rect2(x + 1, y - 1, 1, 1), Color(c, 0.35))
		drawn += 1
