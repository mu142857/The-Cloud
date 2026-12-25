extends Node2D
## 窑坡底下的焦叔。飞碟堵着大烟囱的时候，烟从窑口砌死的砖缝里倒冒出来，他蹲在窑口拿扇子扇：扇一下，烟缩回去一下，又冒。
## 飞碟清掉以后，他坐回棚子底下的小床上歇着，砖缝里不冒烟了，透出一点火光。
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
var _tex: Texture2D
var _clock := 0.0
var _cell := -1

func build(l: Node2D) -> void:
	lid = l
	main = l.main
	area = l.area
	spec = l.spec.jiao
	name = "Jiao"
	if not ResourceLoader.exists(str(spec.fire.pic)):
		_fire.free()                               # 还没挂上去，不放掉就漏了
		return
	_tex = load(str(spec.fire.pic))
	_fire.z_index = int(area.chen_z) - int(area.town.Z.player) + int(area.town.Z.body)      # 砖上头、前墙后头：拱门的边自己会挡
	var add := CanvasItemMaterial.new()
	add.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_fire.material = add
	_fire.draw.connect(_draw_fire)
	add_child(_fire)
	var house: String = str(spec.house)
	if area.town.houses.has(house): area.town.fade_with(house, _fire)      # 进了窑，前墙淡掉，它也淡掉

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
	if _tex == null: return
	var c: int = int(_clock * 10.0) % 12 if want() == "rest" else -1
	if c == _cell: return
	_cell = c
	_fire.queue_redraw()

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

## 火光从砖墙底下透上来：借窑上火眼那张光晕的上半截，按拱门的宽窄裁
func _draw_fire() -> void:
	if _cell < 0: return
	var f: Dictionary = spec.fire
	var cut := Rect2(float(f.cut[0]) + _cell * float(f.wide), float(f.cut[1]), float(f.cut[2]), float(f.cut[3]))
	var k: float = float(f.dusk if main.part == "evening" else f.day)
	_fire.draw_texture_rect_region(_tex, Rect2(Vector2(float(f.at[0]), float(f.at[1])), cut.size), cut, Color(k, k, k))
