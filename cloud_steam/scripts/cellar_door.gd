extends Node2D
## 水窖后门：暗渠最底下往西走到头是一扇木门，从里头闩着。从集市水井那边下去，拔掉门闩推开，两边就一直通着。
## 门这头在水窖，那头在暗渠，两处各画一扇。数 → data/drone.json 的 door。law.gd 建，main.gate_now() 来问 shut()。图是 云/art/sand_town/门/水窖后门/ 的（tools/sand_town/门/水窖后门.py），拷到 PIC、CELLS 那两处。

const DATA := "res://data/drone.json"
const PIC := "res://art/newlook/cellar_door.png"
const CELLS := "res://art/newlook/cellar_door.json"
var law: Node
var main: Node
var area: Node2D
var spec: Dictionary
var open := 0.0                        # 门开了几成
var _at: Array[Vector2] = []           # 门槛正中：里头那扇、外头那扇，世界坐标
var _act := {}
var _bar := 0.0                        # 门闩抽出来几成
var _going := false
var _pic: Texture2D
var _cells := {}                       # 每格多大、门槛在格里哪儿、哪几格抽闩、哪几格推开

func build(l: Node) -> void:
	law = l
	main = l.main
	area = main.area
	name = "CellarDoor"
	spec = (JSON.parse_string(FileAccess.get_file_as_string(DATA)) as Dictionary).door
	if ResourceLoader.exists(PIC) and FileAccess.file_exists(CELLS):
		_pic = load(PIC)
		_cells = JSON.parse_string(FileAccess.get_file_as_string(CELLS))
	z_index = area.chen_z - int(area.town.Z.player) + int(area.town.Z.out_prop) - 1
	for k in ["open_from", "shut_from"]: _at.append(area.v(area.nodes[area.key(str(spec[k]))]))
	if main.flag(spec.flag):
		open = 1.0
		_bar = 1.0
		return
	if _pic == null: return
	_act = {"at": "", "pos": _at[0], "flag": str(spec.flag), "kind": "拔掉门闩", "other": _at[1], "run": "door", "pic": {}, "pic_at": Vector2.ZERO, "by": self}
	area.actions.append(_act)

## 从哪边都走不过去：门还闩着。图没有的时候不挡，免得撞上一堵看不见的墙
func shut(gate: Dictionary) -> bool:
	return _pic != null and open < 1.0 and _at.any(func(p): return gate.pos.distance_to(p) < 4.0)

func why_not(_a: Dictionary) -> String:
	return "barred" if main.player.position.distance_to(_at[1]) < main.player.position.distance_to(_at[0]) else ""

func run(_what: String) -> bool:
	if _going: return false
	_going = true
	main.player.frozen = true
	law.sfx("wood_knock")
	return true

func _exit_tree() -> void:
	if _going and is_instance_valid(main): main.player.frozen = false

## 门闩抽出来 0.4 秒，停一下，推开 0.8 秒
func _process(dt: float) -> void:
	if _going:
		if _bar < 1.0: _bar = minf(_bar + dt / 0.55, 1.0)
		else: open = minf(open + dt / 0.8, 1.0)
		queue_redraw()
		if open >= 1.0:
			_going = false
			main.player.frozen = false
			area.actions.erase(_act)
			main.open_up(spec.flag)

## 第 k 成放到 cells 里哪一格
static func _pick(cells: Array, k: float) -> int:
	return int(cells[mini(int(k * cells.size()), cells.size() - 1)])

func _draw() -> void:
	if _pic == null: return
	var cell := Vector2(_cells.cell[0], _cells.cell[1])
	for i in 2:
		var side: Dictionary = _cells[["in", "out"][i]]
		var f := int(side.shut)
		if open > 0.0: f = _pick(side.push, open)
		elif _bar > 0.0 and side.has("bar"): f = _pick(side.bar, _bar)
		draw_texture_rect_region(_pic, Rect2((_at[i] + area.v(side.shift) - area.v(_cells.anchor)).round(), cell), Rect2(Vector2(f * cell.x, float(side.y)), cell))
