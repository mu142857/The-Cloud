extends Node2D
## 飞碟早上趴着睡的窝，搭在屋顶上，一整天都在。law.gd 给会睡的每只建一个，挂在区域底下，坐标是镇坐标。图没到就不建，飞碟照旧巡逻。
## 飞碟在里头的时候用「后」「前」两张把它夹在中间，走了换成「空」一张。太阳爬到机身上那层亮、起飞时掉下来的草屑，也在这儿画。
## 睡着、醒、起飞在 drone.gd 的 SLEEP。图和坐标 → art/newlook/nest/（件.json）。

const KIT := "res://planets/art/newlook/nest/"
const CELL := 0.1

var spec: Dictionary                   # 件.json 里它那一条
var kit: Dictionary
var top: Vector2 = Vector2.ZERO        # 窝心正下方那块顶子，世界坐标
var lamp: Vector2 = Vector2.ZERO       # 睡着时灯心在哪
var full: bool = false                 # 飞碟在里头
var sun: float = -1.0                  # 太阳爬到机身上几秒了
var glow: float = 0.0                  # 那层亮露几成
var on: Vector2 = Vector2.ZERO         # 机身的灯心现在在哪
var straw: float = -1.0                # 草屑掉了几秒

var main: Node
var _gone: String = ""                 # 飞碟清掉了记的那一条
var _pics: Dictionary = {}
var _back: Node2D
var _front: Node2D
var _lit: Node2D

static func has(id: String) -> bool:
	if not FileAccess.file_exists(KIT + "件.json"): return false
	var all: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(KIT + "件.json"))
	if not all["窝"].has(id): return false
	var n: String = str(all["窝"][id]["图"])
	return ["%s_后" % n, "%s_前" % n, "%s_空" % n, "机身_晒", "草屑"].all(func(p: String) -> bool: return ResourceLoader.exists(KIT + p + ".png"))

func build(m: Node, id: String, gone: String = "") -> void:
	main = m
	_gone = gone
	var area: Node2D = main.area
	kit = JSON.parse_string(FileAccess.get_file_as_string(KIT + "件.json"))
	spec = kit["窝"][id]
	name = "Nest_" + str(spec["图"])
	for k: String in ["后", "前", "空"]: _pics[k] = load("%s%s_%s.png" % [KIT, spec["图"], k])
	for k: String in ["机身_晒", "草屑"]: _pics[k] = load(KIT + k + ".png")
	top = area.book.home_at + area.v(spec["顶"])
	lamp = area.book.home_at + area.v(spec["灯心"])
	var wall: int = area.chen_z - (int(area.town.Z.player) - int(area.town.Z.wall) if area.town else 4)      # 和房子一层，压在屋顶前头
	_back = _canvas(wall, _draw_back)
	_lit = _canvas(area.chen_z + 6, _draw_lit)
	(_lit.material as CanvasItemMaterial).blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_front = _canvas(area.chen_z + 7, _draw_front)

func _canvas(z: int, fn: Callable) -> Node2D:
	var n: Node2D = Node2D.new()
	n.z_index = z
	n.material = CanvasItemMaterial.new()                    # 自己带一份材质，air.gd 就不来染它
	n.draw.connect(fn)
	add_child(n)
	return n

func _process(dt: float) -> void:
	if straw >= 0.0:
		straw += dt
		if straw >= CELL * float(kit["草屑"]["格"]): straw = -1.0
	visible = Rect2(main.area.origin, Vector2(480, 270)).grow(160.0).has_point(top)
	if not visible:
		if not full and _gone != "" and main.flag(_gone): queue_free()      # 清掉了，看不见的时候把窝收走
		return
	var tint: Vector3 = main.air._tints.get("lit", Vector3.ONE) if is_instance_valid(main.air) and main.air.on else Vector3.ONE
	for n: Node2D in [_back, _front]: n.modulate = Color(tint.x, tint.y, tint.z)
	for n: Node2D in [_back, _lit, _front]: n.queue_redraw()

func _draw_back() -> void:
	_back.draw_texture(_pics["后" if full else "空"], top - Vector2(42, 33))

func _draw_lit() -> void:
	if sun < 0.0 or glow <= 0.0: return
	var q: Dictionary = kit["晒"]
	var size: Vector2 = main.area.v(q["格宽高"])
	_cel(_lit, "机身_晒", mini(int(sun / CELL), int(q["格"]) - 1), size, on.round() - main.area.v(q["灯心"]), Color(1, 1, 1, glow))

func _draw_front() -> void:
	if full: _front.draw_texture(_pics["前"], top - Vector2(42, 33))
	if straw >= 0.0: _cel(_front, "草屑", int(straw / CELL), main.area.v(kit["草屑"]["格宽高"]), top - Vector2(55, 34), Color.WHITE)

## 一张图里横着或者折行排的第 i 格
func _cel(c: Node2D, pic: String, i: int, size: Vector2, at: Vector2, ink: Color) -> void:
	var tex: Texture2D = _pics[pic]
	var cols: int = maxi(int(tex.get_width() / size.x), 1)
	c.draw_texture_rect_region(tex, Rect2(at, size), Rect2(Vector2(i % cols, i / cols) * size, size), ink)
