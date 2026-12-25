extends Node2D
## 窑坡底下的焦叔。飞碟堵着大烟囱的时候，烟从窑口砌死的砖缝里倒冒出来，他蹲在窑口拿扇子扇：扇一下，烟缩回去一下，又冒。
## 飞碟清掉以后，他坐回棚子底下的小床上歇着，砖缝里不冒烟了，拱门底下透出一点火光，忽明忽暗，拱圈的砖缝也漏一点。
## 他还是 world.json 里那个居民（resident.gd），这里只趁她看不见的时候挪他的位置、换他平时放的动作。没有 fan / rest 这两段图就不管他。
## 数在 data/lid.json 的 jiao，坐标是镇坐标。lid.gd 建。

const VIEW := Vector2(480, 270)
const DOWN := 13                               # 图里第几格是扇子扇到底

var lid: Node2D
var main: Node
var area: Node2D
var spec := {}
var man: Node2D
var push := 0.0                                # 刚扇过这一下还剩几秒：烟缩回去、先不冒
var _was := -1
var _fire := Node2D.new()
var _lines := Node2D.new()                     # 拱圈砖缝里漏的，画在前墙上头
var _clock := 0.0
var _cell := -1

func build(l: Node2D) -> void:
	lid = l
	main = l.main
	area = l.area
	spec = l.spec.jiao
	name = "Jiao"
	var z0: int = int(area.chen_z) - int(area.town.Z.player)
	_fire.z_index = z0 + int(area.town.Z.in_prop)      # 屋里那面墙上头、前墙后头：拱门的边和门槛自己会挡
	_lines.z_index = z0 + int(area.town.Z.out_prop)
	_fire.draw.connect(_draw_fire)
	_lines.draw.connect(_draw_lines)
	for n: Node2D in [_fire, _lines]:
		var add := CanvasItemMaterial.new()
		add.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
		n.material = add
		add_child(n)
		if area.town.houses.has(str(spec.house)): area.town.fade_with(str(spec.house), n)      # 进了窑，前墙淡掉，它也淡掉

## 这会儿他该做什么：堵着 = fan，清掉以后 = rest，大秤还没倒 = 空的，照平常
func want() -> String:
	return "rest" if main.flag(str(lid.spec.flag)) else "fan" if main.flag(str(lid.spec.after)) else ""

## 正蹲在窑口扇
func fanning() -> bool:
	return is_instance_valid(man) and str(man.get_meta("lid", "")) == "fan"

func _process(dt: float) -> void:
	_clock += dt
	push = maxf(push - dt, 0.0)
	_find()
	if is_instance_valid(man):
		var w: String = want()
		if w != "" and str(man.get_meta("lid", "")) != w and man.look.book.anims.has(w) and _unseen(w): _put(w)
		var now: int = int(man.look.frame)
		if fanning() and now == DOWN and _was != DOWN: push = float(spec.back)
		_was = now
	var c: int = int(_clock * 10.0) if want() == "rest" else -1
	if c == _cell: return
	_cell = c
	_fire.queue_redraw()
	_lines.queue_redraw()

func _find() -> void:
	if is_instance_valid(man): return
	man = null
	for n: Variant in main.residents: if is_instance_valid(n) and str(n.spec.get("who", "")) == str(spec.who): man = n

func _spot(w: String) -> Vector2:
	return lid.home + Vector2(float(spec[w][0]), float(spec[w][1]))

## 他现在站的地方、要去的地方，都不在画面里
func _unseen(w: String) -> bool:
	if main.fade.modulate.a >= 0.95: return true
	var v: Rect2 = Rect2(area.origin, VIEW).grow_individual(50.0, 10.0, 50.0, 70.0)
	return not v.has_point(man.position) and not v.has_point(_spot(w) + Vector2(man._off, 0))

func _put(w: String) -> void:
	if not man.has_meta("lid_spec"): man.set_meta("lid_spec", man.spec)
	var s: Dictionary = (man.get_meta("lid_spec") as Dictionary).duplicate()
	var at: Vector2 = _spot(w)
	s["at"] = at.x
	s["y"] = at.y
	s["base"] = w
	s["facing"] = 1
	if w == "fan": s.erase("act")                  # 一直扇，不伸脖子看饭
	man.spec = s
	man.led = {}
	man.facing = 1
	man._x = at.x + man._off
	man._st = 0.0
	man.step = man.IDLE
	man.look._anim = ""
	man.ground_fn = area.ground_line(Vector2(man._x, area.floor_y(man._x, at.y, 30.0)))
	man._stand()
	man.set_meta("lid", w)

## 砖缝里每秒往外冒几小团。刚扇过的那一下不冒
func seep() -> float:
	return 0.0 if push > 0.0 or want() != "fan" else float(spec.seep)

func seam(k: int) -> Vector2:
	var all: Array = spec.seams
	return Vector2(float(all[k % all.size()][0]), float(all[k % all.size()][1]))

## 这一格火有多旺：慢慢起伏，偶尔往下一暗
func _glow() -> float:
	var u: float = _cell * 0.1
	var k: float = 0.8 + 0.14 * sin(u * 2.3) + 0.1 * sin(u * 5.9 + 1.0)
	if fposmod(sin(floorf(u * 3.0) * 12.9898) * 43758.5453, 1.0) < 0.16: k -= 0.24
	return k * lerpf(float(spec.fire.day), float(spec.fire.dusk), main.air.dusk() if is_instance_valid(main.air) else 0.0)      # 跟着天光慢慢走，换段那一下不跳

## 贴着拱门底的一窝火光：两边低、中间高，上沿一格一格地舔。由外到里四层，越靠底越亮。底下多画一点，门槛在前头挡着
const HEAT: Array[Color] = [Color(0.10, 0.03, 0.01), Color(0.24, 0.07, 0.015), Color(0.30, 0.15, 0.03), Color(0.26, 0.24, 0.10)]
func _draw_fire() -> void:
	if _cell < 0: return
	var f: Dictionary = spec.fire
	var k: float = _glow()
	var x0 := int(f.x[0])
	var n: int = int(f.x[1]) - x0
	for x: int in n:
		var u: float = (x + 0.5) / n
		var arc: float = pow(sin(PI * u), 0.8)
		var foot: float = roundf(lerpf(float(f.foot[0]), float(f.foot[1]), u))
		var lick: float = 0.5 + 0.5 * sin(x * 1.1 + floorf(_cell / 2.0) * 1.7) * sin(x * 0.53 - floorf(_cell / 3.0) * 1.3)
		for i: int in 4:
			var h: float = roundf(float(f.high) * k * arc * ([1.45, 0.95, 0.55, 0.24][i] + [0.0, 0.3, 0.22, 0.1][i] * lick))
			if h >= 1.0: _fire.draw_rect(Rect2(x0 + x, foot - h, 1, h + 1.0), Color(HEAT[i].r * k, HEAT[i].g * k, HEAT[i].b * k))

## 拱圈的砖缝：越低的越亮，各闪各的
func _draw_lines() -> void:
	if _cell < 0: return
	var all: Array = spec.fire.joints
	for i: int in all.size():
		var low: float = clampf((float(all[i][1]) - 350.0) / 20.0, 0.4, 1.0)
		var k: float = _glow() * low * (0.75 + 0.25 * sin(_cell * 0.45 + i * 2.1))
		_lines.draw_rect(Rect2(float(all[i][0]), float(all[i][1]), 2, 1), Color(0.9 * k, 0.42 * k, 0.1 * k))
