extends Node2D
## 车马店边上那扇小门（4）。镇上这头推不动：板晃一下，一条牛尾巴从门缝里扫出来。暗渠那头有头牛卧着，屁股顶着门。
## 门边长着水草：拔一把扔到它嘴前，它闻见了，站起来走开去吃，门自己松开，两边一直通着。
## 数 → data/stable_door.json（坐标是镇坐标）。图 → tools/sand_town/门/车马店后门.py（在 云/ 里）。law.gd 建，law.shut() 来问。和水窖后门（cellar_door.gd）一个路数。

const DATA := "res://planets/data/stable_door.json"
const PIC := "res://planets/art/newlook/stable_door.png"
const CELLS := "res://planets/art/newlook/stable_door.json"
const DOOR := preload("res://planets/scripts/door.gd")
const FOOT := Vector2(50, 64)          # 牛那一格里，脚底正中
var law: Node
var main: Node
var area: Node2D
var spec: Dictionary
var cells: Dictionary
var t := -1.0                          # 喂了几秒，-1 = 没在喂
var pushed := 9.0                      # 镇上那头推了几秒了
var nudged := 9.0                      # 暗渠那头推它几秒了
var clock := 0.0
var _at: Array[Vector2] = []           # 两头的路口，世界坐标
var _zero := Vector2.ZERO              # 镇坐标加上它 = 世界坐标
var _acts: Array[Dictionary] = []
var _pic: Texture2D
var _seen := []
var _cued := 0

func build(l: Node) -> void:
	law = l
	main = l.main
	area = main.area
	name = "StableDoor"
	if not ResourceLoader.exists(PIC) or not FileAccess.file_exists(CELLS): return
	spec = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	cells = (JSON.parse_string(FileAccess.get_file_as_string(CELLS)) as Dictionary).cells
	for k in ["shut_from", "open_from"]:
		var key: String = area.key(str(spec[k]))
		if not area.nodes.has(key): return
		_at.append(area.v(area.nodes[key]))
	_zero = _at[0] - area.v(spec.shut_at)
	_pic = load(PIC)
	z_index = area.chen_z - int(area.town.Z.player) + int(area.town.Z.out_prop) + 1
	if gone(): return
	_act("wrong_try", _at[0] + Vector2(spec.push_dx, 0), "push")
	_act("wrong_try", _at[1], "nudge")
	_act("拔把草喂它", _town(spec.pull), "feed")

func _act(kind: String, at: Vector2, what: String) -> void:
	var a := {"at": "", "pos": at, "flag": str(spec.flag), "kind": kind, "other": at, "run": what, "pic": {}, "pic_at": Vector2.ZERO, "by": self}
	_acts.append(a)
	area.actions.append(a)

func _town(p: Array) -> Vector2: return area.v(p) + _zero

func gone() -> bool: return main.flag(str(spec.flag))

## 从哪边都走不过去。图没有的时候不挡
func shut(gate: Dictionary) -> bool:
	return _pic != null and not gone() and _at.any(func(p): return gate.pos.distance_to(p) < 4.0)

func why_not(_a: Dictionary) -> String: return ""

func run(what: String) -> bool:
	if t >= 0.0: return false
	match what:
		"push":
			if pushed < 1.2: return false
			pushed = 0.0
			law.sfx("wood_knock")
		"nudge":
			if nudged < 1.0: return false
			nudged = 0.0
			law.sfx("pat")
		"feed":
			t = 0.0
			_cued = 0
			main.player.frozen = true
			main.player.velocity = Vector2.ZERO
			main.player.facing = -1
			if main.player.look.has_method("reach_up"): main.player.look.reach_up(_town(spec.grass) + Vector2(0, -8), 0.5)
	return false                          # 推推看不算打通；喂草自己记旗子

func _exit_tree() -> void:
	if t >= 0.0 and t < float(spec.free) and is_instance_valid(main): main.player.frozen = false

func _process(dt: float) -> void:
	if _pic == null: return
	clock += dt
	pushed += dt
	nudged += dt
	if t >= 0.0:
		t += dt
		var cue: Array = spec.cue
		while _cued < cue.size() and t >= float(cue[_cued][0]):
			law.sfx(str(cue[_cued][1]))
			_cued += 1
		if t >= float(spec.free) and not gone():
			main.player.frozen = false
			for a in _acts: area.actions.erase(a)
			main.open_up(str(spec.flag))
	var now := _show()
	if now == _seen: return
	_seen = now
	queue_redraw()

## 一段 [[第几秒起, 第几格], …] 里，这会儿是第几格
static func _pick(list: Array, at: float) -> int:
	var out := int(list[0][1])
	for q: Array in list: if at >= float(q[0]): out = int(q[1])
	return out

## 牛这会儿第几格、走出去几格。先站起来，再走，走到了低头吃
func cow() -> Vector2:
	var end: float = float(spec.rise[-1][0]) + float(spec.walk.sec)
	var u := t if t >= 0.0 else INF if gone() else -1.0
	if u < 0.0:
		if nudged < 0.5: return Vector2(4 + int(nudged * 10.0) % 2, 0)       # 推它：哼一声，不起来
		return Vector2(_pick(spec.sleep, fmod(clock, float(spec.sleep_len))), 0)
	if u < float(spec.rise[-1][0]): return Vector2(_pick(spec.rise, u), 0)
	if u < end:
		var n := int((u - float(spec.rise[-1][0])) * 10.0)
		return Vector2(100 + n % 12, roundf(n * 1.4))
	return Vector2(_pick(spec.eat, fmod(clock, float(spec.eat_len))), roundf(float(spec.walk.sec) * 14.0))

## 尾巴第几格，-1 = 缩在里头。推一下就扫一下；没人推，隔一阵也自己扫一下
func tail() -> int:
	if t >= 0.0 or gone(): return -1
	var u := pushed - 0.22 if pushed < 1.2 else fmod(clock, float(spec.tail_every))
	return int(u * 10.0) if u >= 0.0 and u < 0.7 else -1

func _show() -> Array:
	var c := cow()
	var wall := 1.0                       # 她在店里的时候前墙让开了，门板跟着那一块墙走
	var h: Dictionary = area.town.houses.get(str(spec.house), {})
	if h.has("way") and h.open > 0.0:
		wall = 0.0 if h.open >= 1.0 else 1.0 - DOOR.gone(DOOR._off(_town(spec.town) + Vector2(6, 20), h.way.from) / DOOR.reach(h), DOOR.front(h))
	var swing := 0.0 if t < 0.0 and not gone() else 1.0 if t < 0.0 else clampf((t - float(spec.swing[0])) / float(spec.swing[1]), 0.0, 1.0)
	return [int(c.x), int(c.y), tail(), snappedf(wall, 0.02), mini(int(swing * 5.0), 4), int(pushed < 0.16 or pushed > 0.3 and pushed < 0.4), int(clock * 1.6) % 2, t >= 0.35 or gone(), int(nudged < 0.12)]

func _cell(n: String, i: int, at: Vector2, a := 1.0) -> void:
	var c: Array = cells[n][i]
	draw_texture_rect_region(_pic, Rect2(at.round(), Vector2(c[2], c[3])), Rect2(c[0], c[1], c[2], c[3]), Color(1, 1, 1, a))

func _draw() -> void:
	if _pic == null or _seen.is_empty(): return
	var open := int(_seen[4])
	if _seen[3] > 0.0 and open < 4:
		_cell("town", _seen[5] if open == 0 else 0, _town(spec.town), _seen[3])
		if _seen[2] >= 0: _cell("tail", _seen[2], _town(spec.tail), _seen[3])
	_cell("leaf", open, _town(spec.leaf))
	_cell("grass", 2 if _seen[7] else _seen[6], _town(spec.grass) - Vector2(12, 19))
	if _seen[7]: _cell("bunch", 0, _town(spec.bunch))
	var at: Vector2 = _town(spec.cow) + Vector2(int(_seen[1]) - int(_seen[8]), 0)
	for q: Array in spec.shade: draw_rect(Rect2(at + Vector2(q[0], q[1]), Vector2(q[2], 1)), Color(0.24, 0.08, 0.08, 0.42))      # 身子底下的影子
	if _seen[0] >= 100: _walk(int(_seen[0]) - 100, at)
	else: _cell("cow", _seen[0], at - FOOT)

func _walk(k: int, at: Vector2) -> void: _cell("walk", k, at - FOOT)
