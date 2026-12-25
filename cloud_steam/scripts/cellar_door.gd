extends Node2D
## 水窖后门：暗渠最底下往西走到头是一扇木门，从里头闩着。从集市水井那边下去，拔掉门闩推开，两边就一直通着。
## 门这头在水窖，那头在暗渠，两处各画一扇。数 → data/drone.json 的 door。law.gd 建，main.gate_now() 来问 shut()。现在是色块，等图。

const DATA := "res://data/drone.json"
var law: Node
var main: Node
var area: Node2D
var spec: Dictionary
var open := 0.0                        # 门开了几成
var _at: Array[Vector2] = []           # 门槛正中：里头那扇、外头那扇，世界坐标
var _act := {}
var _bar := 0.0                        # 门闩抽出来几成
var _going := false

func build(l: Node) -> void:
	law = l
	main = l.main
	area = main.area
	name = "CellarDoor"
	spec = (JSON.parse_string(FileAccess.get_file_as_string(DATA)) as Dictionary).door
	z_index = area.chen_z - int(area.town.Z.player) + int(area.town.Z.out_prop) - 1
	for k in ["open_from", "shut_from"]: _at.append(area.v(area.nodes[area.key(str(spec[k]))]))
	if main.flag(spec.flag):
		open = 1.0
		_bar = 1.0
		return
	_act = {"at": "", "pos": _at[0], "flag": str(spec.flag), "kind": "拔掉门闩", "other": _at[1], "run": "door", "pic": {}, "pic_at": Vector2.ZERO, "by": self}
	area.actions.append(_act)

## 从哪边都走不过去：门还闩着
func shut(gate: Dictionary) -> bool:
	return open < 1.0 and _at.any(func(p): return gate.pos.distance_to(p) < 4.0)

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

func _draw() -> void:
	for i in 2:
		var p := _at[i]
		var k := smoothstep(0.0, 1.0, open)
		draw_rect(Rect2(p + Vector2(-24, -62), Vector2(48, 62)), Color("4a2e24"))          # 门框
		draw_rect(Rect2(p + Vector2(-24, -62), Vector2(48, 3)), Color("8a5a40"))
		draw_rect(Rect2(p + Vector2(-20, -58), Vector2(40, 58)), Color("170d0e"))          # 门后头
		var w := roundf(40.0 * (1.0 - 0.8 * k))                                             # 往里推，正面看是一点点变窄
		draw_rect(Rect2(p + Vector2(-20, -58), Vector2(w, 58)), Color("7a4c36").darkened(0.35 * k))
		for j in 4: draw_rect(Rect2(p + Vector2(-20 + roundf(w * (j + 1) / 4.0) - 1, -58), Vector2(1, 58)), Color("4a2e24"))
		draw_rect(Rect2(p + Vector2(-20, -58), Vector2(w, 1)), Color("a87450"))
		if i == 0:                                                                          # 里头这面有门闩
			var x := roundf(26.0 * _bar)
			if _bar < 1.0: draw_rect(Rect2(p + Vector2(-26 + x, -32), Vector2(52, 6)), Color("a87450"))
			for s in [-16, 12]: draw_rect(Rect2(p + Vector2(s, -35), Vector2(3, 12)), Color("33211f"))
			if _bar >= 1.0: draw_rect(Rect2(p + Vector2(27, -44), Vector2(5, 44)), Color("a87450"))      # 抽出来的靠在旁边
		elif open < 1.0:                                                                    # 外头这面门缝里漏着井口的光
			draw_rect(Rect2(p + Vector2(18, -56), Vector2(1, 54)), Color("f0c890"))
			draw_rect(Rect2(p + Vector2(-18, -1), Vector2(36, 1)), Color("f0c890"))
