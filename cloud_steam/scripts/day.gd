extends Node
## 天走起来：早上开头，每清掉一台大机器往下走一段，到傍晚。数和总开关都在 data/day.json。main.gd 建一个。
## 颜色归 air.gd、sun.gd（pace 走多久，几成走到哪儿），这里只管什么时候走、谁什么时候换班。
## 换班：人、摊子、飞碟各看各的，出了镜头才换（sees）。没换完的隔一会儿再问一遍，一直站着不走就一直不换。
## 关着的时候 sees 一直说没看见，main.set_part() 照旧一下全换（自测、--part= 用）。

const FILE := "res://data/day.json"
const EVERY := 0.4                    # 隔多久看一眼
const VIEW := Vector2(480, 270)

static var _book := {}
var main: Node
var on := false
var _left := 0.0
var _calm := 0.0                      # 镜头和手还给她几秒了
var _behind := false                  # 还有没换班的

static func book() -> Dictionary:
	if _book.is_empty(): _book = JSON.parse_string(FileAccess.get_file_as_string(FILE))
	return _book

## 读完存档、进区域以前叫。返回一开始是哪一段。存档里记的和清掉几台算出来的，取晚的那个：旧存档没记，就照几台算
func begin(planet: String) -> String:
	var args := Array(OS.get_cmdline_user_args())
	on = bool(book()["走"]) and main.newlook and planet == "sand" and (main.save_to != "" or "--day" in args) and not args.any(func(a): return a.begins_with("--part="))
	if not on: return main.part
	return str(book()["段"][maxi(book()["段"].find(main.memory.get("day", "")), _due())])

func _due() -> int:
	return book()["大机器"].filter(func(f): return main.memory.opened.has(f)).size()

## 这一块的人照哪一段站
func part_in(block: String) -> String:
	return "noon" if on and block in book()["照晌午"] else str(main.part)

## 镜头里（加上边上一圈）看得见 r 吗。黑着屏的时候什么都看不见
func sees(r: Rect2, more := 0.0) -> bool:
	return on and main.fade.modulate.a < 0.95 and Rect2(main.cam_pos, VIEW).grow(float(book()["离开多远"]) + more).intersects(r)

func _process(dt: float) -> void:
	if not on or main.area == null or not main.area.stream: return
	_left -= dt
	if _left > 0.0: return
	_left = EVERY
	var at: int = book()["段"].find(main.part)
	if at < _due() and not main.air.turning():
		_calm = _calm + EVERY if _free() else 0.0
		if _calm >= _wait(): _walk(str(book()["段"][at + 1]))
	if _behind: _behind = _swap()

## 镜头和手都还给她了
func _free() -> bool:
	var law: Node = main.people.law
	return not main.busy and not main.player.frozen and not main.player.carried and law.at_stall.is_empty() and law._cam_v.length() < 3.0 and main.area.opens.peek().z <= 0.0

func _wait() -> float:
	var last := 0.0
	for f in main.memory.opened: if book()["再等"].has(f): last = float(book()["再等"][f])          # opened 按清掉的先后排，最后那台说了算
	return last

func _walk(p: String) -> void:
	_calm = 0.0
	main.part = p
	main.memory["day"] = p
	main.save_soon()
	main.air.pace(float(book()["变多久"]))          # 颜色从下一拍开始，air.gd 自己看 main.part
	_behind = true

## 看不见的都换掉。返回还有没有剩下的
func _swap() -> bool:
	var left: bool = main.area.town != null and main.area.town.set_part()
	left = main.people.turn_over() or left
	left = main.people.law.turn_over() or left
	for c in main.area.crowds: left = c.turn_over() or left
	return left
