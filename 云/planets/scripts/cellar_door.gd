extends Node2D
## 水窖后门：暗渠最底下往西走到头是一扇木门，从里头闩着。从集市水井那边下去，拔掉门闩推开，两边就一直通着。
## 从暗渠那头推：门板顶一下又弹回来，门缝的光宽一格，就门闩横着的那一段不亮；这时候才告诉她是从里头闩着。
## 门后头有东西：大喝水的每吼起来一声，里头这扇跟着咚咚跳两下，门闩跳起来又落下。
## 门这头在水窖，那头在暗渠，两处各画一扇。数 → data/drone.json 的 door。law.gd 建，main.gate_now() 来问 shut()。图是 云/art/sand_town/门/水窖后门/ 的（tools/sand_town/门/水窖后门.py），拷到 PIC、CELLS 那两处。

const DATA := "res://planets/data/drone.json"
const ARCH := preload("res://planets/art/newlook/cistern_arch.png")
const PIC := "res://planets/art/newlook/cellar_door.png"
const CELLS := "res://planets/art/newlook/cellar_door.json"
const JOLT := [[0.0, 0.12], [0.24, 0.32]]          # 推一下，哪几段工夫门板是顶开一点的
const SLIT := [[20, 6], [26, 2], [34, 5], [39, 10]]          # 外头那扇门缝的光：第几行起、几行。28 到 33 是门闩挡着
const SLIT_X := 31
var law: Node
var main: Node
var area: Node2D
var spec: Dictionary
var open := 0.0                        # 门开了几成
var _at: Array[Vector2] = []           # 门槛正中：里头那扇、外头那扇，世界坐标
var _well := Vector2.INF
var _act := {}
var _try := {}                         # 外头那扇：推推看
var _hop := 9.0                        # 跟着吼声跳，跳了几秒了
var _roared := true                    # 上一帧在不在吼。先当在吼：走到跟前正吼到一半的，等下一声
var _pushed := 9.0                     # 外头推了几秒了。她先伸手，所以从负的数起，0 = 顶上门板
var _pull := 0.0                       # 里头抽闩抽了几秒了，也从负的数起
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
	z_index = area.chen_z - 1  # 门镶在渠底土前面，仍在人后面
	for k in ["open_from", "shut_from"]: _at.append(area.v(area.nodes[area.key(str(spec[k]))]))
	if _pic != null:
		if main.newlook: _well = area.v(area.nodes["sand_ji_x2/水井"])
		# 站位在门旁。门板才是鼠标目标，抽完闩留在原地就能进去。
		for g: Dictionary in area.gates:
			var i := _at.find(g.pos)
			if i < 0: continue
			g.focus_rect = _door_box(i)
			g.reach = 17.0
	if main.flag(spec.flag):
		open = 1.0
		_bar = 1.0
		return
	if _pic == null: return
	_act = {"at": "", "pos": _at[0], "flag": str(spec.flag), "kind": "拔掉门闩", "other": _at[0], "run": "door", "pic": {}, "pic_at": Vector2.ZERO, "by": self}
	_try = {"at": "", "pos": _at[1], "flag": str(spec.flag), "kind": "wrong_try", "other": _at[1], "run": "try", "pic": {}, "pic_at": Vector2.ZERO, "by": self}
	area.actions.append(_act)
	area.actions.append(_try)

## 从哪边都走不过去：门还闩着。图没有的时候不挡，免得撞上一堵看不见的墙
func shut(gate: Dictionary) -> bool:
	return _pic != null and open < 1.0 and _at.any(func(p): return gate.pos.distance_to(p) < 4.0)

func _threshold(i: int) -> Vector2:
	return (_at[i] + area.v(_cells[["in", "out"][i]].shift)).round()

func _door_box(i: int) -> Rect2:
	return Rect2(_threshold(i) - Vector2(19, 54), Vector2(38, 54))

func action_rect_at(what: String) -> Rect2:
	return _door_box(1 if what == "try" else 0)

func why_not(a: Dictionary) -> String:
	return "barred" if a.run == "try" and _pushed > 0.5 and _pushed < 3.5 else ""

func run(what: String) -> bool:
	if _going: return false
	if what == "try":
		if _pushed < 0.6: return false
		_try.hide_prompt = true
		_pushed = -maxf(_lead(), 0.001)
		return false
	_going = true
	main.player.frozen = true
	_pull = -maxf(_lead(), 0.001)
	return true

## 她伸手要多久，门和门闩等她够到了再动。老主角没有这套动作，不等
func _lead() -> float:
	var look: Node2D = main.player.look
	return float(look.WORK_LEAD) if look.has_method("work") else 0.0

## 抽闩、推推看的样子，每个物理帧叫一次，不叫就收
func _physics_process(_dt: float) -> void:
	var lead: float = _lead()
	if lead <= 0.0: return
	var p: CharacterBody2D = main.player
	if _going: p.look.work("cellar_bar", _pull + lead, _at[0])
	elif _pushed < 1.0 and _at_door(): p.look.work("cellar_try", _pushed + lead, _at[1])

func _at_door() -> bool:
	var p: CharacterBody2D = main.player
	return p.state == "ground" and p.axis() == 0 and p.position.distance_to(_at[1]) < 20.0

func _exit_tree() -> void:
	if _going and is_instance_valid(main): main.player.frozen = false

## 一声吼只跳一回。门开了、正在抽闩、外头正推着、不在画面里，都不跳
func _shudder(dt: float) -> void:
	var was: float = _hop
	_hop += dt
	if was < 0.6: queue_redraw()
	var now: bool = law.roaring()
	var starts: bool = now and not _roared
	_roared = now
	if _pic == null or open > 0.0 or _going:
		_hop = 9.0
		return
	if was < JOLT[1][0] and _hop >= JOLT[1][0]: law.sfx("wood_knock")
	if not starts or _pushed < 0.6 or not Rect2(main.cam_pos, main.VIEW).has_point(_at[0] + Vector2(0, -20)): return
	_hop = 0.0
	law.sfx("wood_knock")

## 她先伸手 0.3 秒，门闩抽出来 0.55 秒，推开 0.8 秒
func _process(dt: float) -> void:
	var was: float = _pushed
	_pushed += dt
	if was < 0.0 and not _at_door(): _pushed = 9.0                    # 手还没够到就走开了：不算
	elif was < 0.0 and _pushed >= 0.0: law.sfx("wood_knock")
	if was < JOLT[1][0] and _pushed >= JOLT[1][0] and _pushed < 1.0: law.sfx("small_click")          # 门闩磕一下
	if was < 0.6:
		if _pushed >= 0.5: _try.hide_prompt = false
		queue_redraw()
	_shudder(dt)
	if _going:
		var before: float = _pull
		_pull += dt
		if _pull < 0.0: return
		if before < 0.0: law.sfx("wood_knock")
		if _bar < 1.0:
			_bar = minf(_bar + dt / 0.55, 1.0)
			if _bar == 1.0: law.sfx("small_click")
		else: open = minf(open + dt / 0.8, 1.0)
		queue_redraw()
		if open >= 1.0:
			_going = false
			main.player.frozen = false
			area.actions.erase(_act)
			area.actions.erase(_try)
			main.open_up(spec.flag)

## 第 k 成放到 cells 里哪一格
static func _pick(cells: Array, k: float) -> int:
	return int(cells[mini(int(k * cells.size()), cells.size() - 1)])

func _draw() -> void:
	if _pic == null: return
	var cell := Vector2(_cells.cell[0], _cells.cell[1])
	if _well != Vector2.INF:
		draw_texture_rect_region(ARCH, Rect2(_well.round() - Vector2(27, 35), Vector2(13, 12)), Rect2(64, 2, 13, 12))
	for i in 2:
		var side: Dictionary = _cells[["in", "out"][i]]
		var f := int(side.shut)
		if open > 0.0: f = _pick(side.push, open)
		elif _bar > 0.0 and side.has("bar"): f = _pick(side.bar, _bar)
		elif i == 0 and JOLT.any(func(q: Array) -> bool: return _hop >= q[0] and _hop < q[1]): f = int(side.bar[0])      # 门闩跳起来那一格
		var at := _threshold(i)
		var o: Vector2 = at - area.v(_cells.anchor)
		if main.newlook:
			draw_texture_rect_region(ARCH, Rect2(at - Vector2(30, 61), Vector2(60, 64)), Rect2(0, 0, 60, 64))
		var struck := i == 1 and open == 0.0 and JOLT.any(func(q: Array) -> bool: return _pushed >= q[0] and _pushed < q[1])
		if struck: o.x -= 1
		draw_texture_rect_region(_pic, Rect2(o, cell), Rect2(Vector2(f * cell.x, float(side.y)), cell))
		if struck:
			# 顶开两次，光在横闩那一截断掉。闩的影子留在墙上，板子弹回去。
			for q: Array in SLIT:
				draw_rect(Rect2(o + Vector2(SLIT_X, q[0]), Vector2(3, q[1])), Color("ffda8a"))
			draw_rect(Rect2(o + Vector2(15, 29), Vector2(30, 4)), Color("1e0e17a2"))
			draw_rect(Rect2(o + Vector2(14, 33), Vector2(32, 1)), Color("f8aa538a"))
		if not main.newlook: continue
		if i == 1 and _pushed >= 0.0 and _pushed < 0.6:
			for j in 2:
				var fall := (_pushed - float(JOLT[j][0])) / 0.34
				if fall < 0.0 or fall >= 1.0: continue
				for k in 5:
					var dust := Vector2(k * 7 - 13 + (j - 0.5) * 6 * fall, -37 - k % 3 * 3 + 41 * fall * fall)
					draw_rect(Rect2(at + dust.round(), Vector2(1 + k % 2, 1)), Color("e7b169", 1.0 - fall))
		# 暗渠里看见灯色，井底洒进青绿水光，门缝越大铺得越宽。
		var width := 4 if struck else roundi(open * 15)
		if width > 0:
			var light := Color("f5b459") if i == 1 else Color("a3dcbd")
			for y in 6:
				light.a = (0.48 - 0.08 * y)
				draw_rect(Rect2(at + Vector2(3 - width - y * 2, y), Vector2(width + y, 1)), light)
