extends Node
## 天走起来：早上开头，每清掉一台大机器往下走一段，一段最少待几分钟，没到先欠着；三台清完走到傍晚，停住。
## 这时候去客栈二楼能睡一觉，醒来是早上；以后天自己走，几分钟一段，走到傍晚停住，再睡再来；出过门又走进客栈，就一口气到傍晚。
## 睡醒还做两件：摊子进货（economy.gd 的 restock），算这天是不是「换地方」的日子（_other）。
## 时辰表在 ../云/docs/砂岩星球/时辰表.md，数和总开关在 data/day.json。main.gd 建一个。
## 分两步：先是光（sky，air.gd、sun.gd、街上的影子、炉火跟着它慢慢走），光走完了 main.part 才换，人、摊子、飞碟照 main.part 换班。
## 换班：各看各的，离镜头两屏以外才换；她刚换了地方（进出门、上下暗渠）的那两秒，出了镜头就换（sees）。没换完的隔一会儿再问。
## 关着的时候 sees 一直说没看见，main.set_part() 照旧一下全换（自测、--part= 用）。

const FILE := "res://planets/data/day.json"
const EVERY := 0.4                    # 隔多久看一眼
const VIEW := Vector2(480, 270)

static var _book := {}
var main: Node
var on := false
var sky := "noon"                     # 光在哪一段
var _step := 0                        # 光走到第几段
var _since := 0.0                     # 睡过以后，这一段过了几秒
var _left := 0.0
var _calm := 0.0                      # 镜头和手还给她几秒了
var _behind := false                  # 还有没换班的
var _moved := 0.0                     # 刚换了地方，还算几秒
var _out := false                     # 睡醒以后出过客栈的门了
var _place := []                      # 她在哪一间、在不在屋里

static func book() -> Dictionary:
	if _book.is_empty(): _book = JSON.parse_string(FileAccess.get_file_as_string(FILE))
	return _book

## 从晌午往傍晚走了几成：灯、窗、天的那张图照它
static func deg(p: String) -> float:
	return float(book()["光"][p]["几成"])

## p 这一段的数。own 里写了的用自己的，没写的在晌午和傍晚中间。table = air_new.json 或 sun.json 的「时段」
static func light(table: Dictionary, p: String) -> Dictionary:
	var own: Dictionary = book()["光"][p]
	var row := {}
	for key in table.noon: row[key] = own[key] if own.has(key) else mix(table.noon[key], table.evening[key], deg(p))
	return row

static func mix(a: Variant, b: Variant, k: float) -> Variant:
	if a is Array:
		var out := []
		for i in a.size(): out.append(mix(a[i], b[i], k))
		return out
	if a is String: return "#" + Color(a).lerp(Color(b), k).to_html(false) if k > 0.0 and k < 1.0 else a if k <= 0.0 else b
	return lerpf(a, b, k)

## 读完存档、进区域以前叫。返回一开始是哪一段。照存档记的那一段；老存档没记过，清掉几台就是第几段
func begin(planet: String) -> String:
	var args := Array(OS.get_cmdline_user_args())
	on = bool(book()["走"]) and main.newlook and planet == "sand" and (main.save_to != "" or "--day" in args) and not args.any(func(a): return a.begins_with("--part="))
	if not on: return main.part
	var kept := int(main.memory.get("day", -1))          # -1 = 老存档没记过：照清了几台算
	_step = maxi(kept, 0) if _slept() else _cleared() if kept < 0 else mini(kept, _cleared())
	main.memory["day"] = _step
	sky = _name(_step)
	_other()
	return sky

func _cleared() -> int:
	return book()["大机器"].filter(func(f): return main.memory.opened.has(f)).size()

func _slept() -> bool:
	return int(main.memory.get("slept", 0)) > 0

## 第三、五、七天有几个人换地方：立几个标记，world.json 里的人、crowd.gd 自己看
func _other() -> void:
	var odd := _slept() and int(main.memory.slept) % 2 == 0
	var need: Dictionary = book()["隔天"]
	main.set_flag("slept_once", _slept())      # 第二天起天天都在的（茶馆二楼听书的）。不进存档
	for k: String in need: main.set_flag(k, odd and (need[k] == "" or main.flag(str(need[k]))))
	var grow: Dictionary = book().get("攒着", {})      # 每天多一点：到了第几天、又先做过那件事，立起来以后天天在
	for k: String in grow:
		if k.begins_with("_"): continue
		var after := str(grow[k][1])
		var done: bool = not (main.memory.get("pots", []) as Array).is_empty() if after == "pots" else main.flag(after)      # pots 不是标记，是拉过的坯
		main.set_flag(k, done and int(main.memory.get("slept", 0)) + 1 >= int(grow[k][0]))

## 该走到第几段了
func _due() -> int:
	if _slept(): return mini(_step + int(_since >= float(book()["几分钟一段"]) * 60.0), 3)
	return mini(_step + int(_since >= float(book()["最少几分钟"]) * 60.0), _cleared())

## 三台都清了（睡过以后：醒来又出过门、过了晌午了），她走进客栈，天还落在后头：不让她干等，一口气补到傍晚
func _rush() -> bool:
	var inn := str(book()["补到傍晚"]["在哪屋"])
	var town: Node = main.area.town
	var here: bool = town != null and town.houses.has(inn) and town.inside(inn)
	if not here: _out = true
	return here and (_out and _step >= 2 if _slept() else _cleared() >= 3) and (_step < 3 or main.air.turning())

func _name(n: int) -> String:
	return str(book()["段"][n])

## 这一块的人照哪一段站
func part_in(block: String) -> String:
	return "noon" if on and block in book()["照晌午"] else str(main.part)

## 换班的时候 r 还算看得见吗。黑着屏的时候什么都看不见
func sees(r: Rect2, more := 0.0) -> bool:
	if not on or main.fade.modulate.a >= 0.95: return false
	var far: Array = book()["刚换地方" if _moved > 0.0 else "离开多远"]
	return Rect2(main.cam_pos, VIEW).grow_individual(far[0] + more, far[1], far[0] + more, far[1]).intersects(r)

func _process(dt: float) -> void:
	if not on or main.area == null or not main.area.stream: return
	_moved -= dt
	if not main.air.turning(): _since += dt
	var place := [main.area.room_at(main.player.position).home, main.area.town != null and main.area.town.indoors(main.player.feet())]
	if place != _place:
		if not _place.is_empty(): _moved = 2.0
		_place = place
	_left -= dt
	if _left > 0.0 or main.busy and main.fade.modulate.a < 0.95: return
	_left = EVERY
	if _rush() and _quiet():                          # 正变到一半也行，从这会儿接着变
		if _step < 3: _walk(3)
		main.air.pace(float(book()["补到傍晚"]["几秒"]))
		return                                        # 光下一拍才动，人等光走完
	if main.air.turning(): return
	if sky != main.part:                              # 光走完了，轮到人
		main.part = sky
		_behind = true
	if _step < _due():
		_calm = _calm + EVERY if _free() and _quiet() else 0.0
		if _calm >= _last("再等", 0.0): _walk()
	if _behind and _quiet(): _behind = _swap()

## 镜头和手都还给她了，那台大机器也不在镜头里了
func _free() -> bool:
	var at: Array = [INF, INF] if _slept() else _last("在哪", [INF, INF])
	return not main.busy and not main.player.frozen and main.people.law._cam_v.length() < 3.0 and main.area.opens.peek().z <= 0.0 \
		and not Rect2(main.cam_pos, VIEW).has_point(main.area.book.home_at + Vector2(at[0], at[1]))

## 没在被追、被拎着，没在偷、没在说话
func _quiet() -> bool:
	return not main.player.carried and main.people.law.at_stall.is_empty() and main.air.press <= 0.0

## 最后清掉的那台，在 key 那张表里写的是什么
func _last(key: String, none: Variant) -> Variant:
	for i in range(main.memory.opened.size() - 1, -1, -1): if book()[key].has(main.memory.opened[i]): return book()[key][main.memory.opened[i]]
	return none

## 光往下走一段；写了 to 就直接走到那一段
func _walk(to := -1) -> void:
	_calm = 0.0
	_since = 0.0
	_step = _step + 1 if to < 0 else to
	main.memory["day"] = _step
	main.save_soon()
	sky = _name(_step)
	main.air.pace(float(book()["变多久"]))          # 从下一拍开始，air.gd 自己看 sky

## 看不见的都换掉。返回还有没有剩下的
func _swap() -> bool:
	var left: bool = main.area.town != null and main.area.town.set_part()
	left = main.people.turn_over() or left
	left = main.people.law.turn_over() or left
	for c in main.area.crowds: left = c.turn_over() or left
	return left

# ---------------------------------------------------------------- 睡一觉（inn_bed.gd）
## 三台都清完、天走到傍晚停住了
func bedtime() -> bool:
	return on and _cleared() >= 3 and _step >= 3 and sky == main.part

## 睡醒了：黑着屏的时候叫，天和人一下换成早上
func wake() -> void:
	main.memory["slept"] = int(main.memory.get("slept", 0)) + 1
	main.memory["day"] = 0
	_step = 0
	_since = 0.0
	_out = false
	_behind = false
	if main.eco != null and is_instance_valid(main.people) and is_instance_valid(main.people.law): main.people.law._restock_ten()      # 先换货单再进货，不然多等一天
	if main.eco != null: main.eco.restock()
	_other()
	sky = _name(0)
	if main.area.shifts != null: main.area.shifts.dawn()      # 有几家等看得见了才开
	main.set_part(sky)
	main.air.set_part(sky, true)
