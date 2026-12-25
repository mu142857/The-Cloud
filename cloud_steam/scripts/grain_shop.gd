extends Node2D
## 粮水铺粮袋堆上的干粮。大个弯腰摸缸的时候看不见人，走到粮袋边按 E 拿一包；出了门才算到手。
## 当场被他撞上：这一趟拿的都放回粮袋上，人撞出门。钱和别的东西不动。
## 摆几包看 economy.json 里他还有几包，买走的、偷走的都少一包。偷成过一回：存档记 robbed_dage，下回他每次直起腰都先回头看一眼（patrol.gd 的 wise）。
## 他怎么走怎么数在 patrol.gd 的 tally，站哪几处写在 data/world.json。main.gd 的 load_area() 里建，没有粮水铺的地图自己走掉。
## 图：tools/ration_make.py 出的，三包并排。

const PIC := "res://art/newlook/grain/干粮.png"
const HOUSE := "sand_huaishu/liang"
const WHO := "dage"
const WHAT := "ration"
const FLAG := "robbed_dage"
const REACH := Vector2(716.0, 737.0)             # 站在哪一段够得着：门口（738 起）不算，不和进出门抢 E
const FLOOR := 180.0
const SPOTS := [Vector2(724, 118), Vector2(735, 118), Vector2(730, 112)]      # 底下两包、上头一包，先拿上头的
const FLY := 0.3

var area: Node2D
var main: Node
var _tex: Texture2D
var _guard: Node2D                               # 大个
var _mine := 0                                   # 这一趟拿了几包，还没出门
var _t := 9.0                                    # 刚拿的那包飞了几秒
var _from := Vector2.ZERO
var _which := 0
var _full := 0.0                                 # 包满了，提示换一句，还剩几秒
var _was := -1

func _ready() -> void:
	area = get_parent() as Node2D
	main = area.main
	if area.town == null or not area.town.houses.has(HOUSE) or not ResourceLoader.exists(PIC):
		queue_free()
		return
	name = "粮水铺"
	_tex = load(PIC)
	position = area.book.home_at
	z_index = int(area.chen_z) - int(area.town.Z.player) + int(area.town.Z.in_prop)
	draw.connect(_draw_all)

## 还摆着几包。他不在铺子里（傍晚收摊）就不摆，没人看着白拿没意思
func _left() -> int:
	if not is_instance_valid(_guard): return 0
	return clampi(int(main.people.law.eco.has(WHO).stock.get(WHAT, 0)), 0, SPOTS.size())

func near() -> bool:
	if _tex == null or not area.town.inside(HOUSE) or main.busy or _left() <= 0: return false
	var p: CharacterBody2D = main.player
	if p.state != "ground" or p.locked or p.frozen or p.stun > 0.0: return false
	var f: Vector2 = p.feet() - position
	return f.x >= REACH.x and f.x <= REACH.y and absf(f.y - FLOOR) < 8.0

func hints() -> PackedStringArray:
	return PackedStringArray([main.word("bag_full" if _full > 0.0 else "hint_pick")]) if near() else PackedStringArray()

func _physics_process(dt: float) -> void:
	if _tex == null: return
	_full = maxf(_full - dt, 0.0)
	_t += dt
	_watch()
	if near() and main.player.tapped("interact"): _grab()
	if _mine > 0 and not area.town.inside(HOUSE):              # 带出门了
		_mine = 0
		if not main.flag(FLAG): main.open_up(FLAG)
		else: main.save_game()
	var n := _left()
	if n != _was or _t < FLY + 0.1:
		_was = n
		queue_redraw()

func _grab() -> void:
	var law: Node = main.people.law
	var i := _left() - 1
	if not law.eco.steal(WHO, WHAT).ok:
		_full = 2.0
		return
	_mine += 1
	_which = i
	_from = SPOTS[i]
	_t = 0.0
	law.sfx("pickup")

## 找到大个，告诉他被偷过没有；他一上场就接上「撞上她」
func _watch() -> void:
	if not is_instance_valid(_guard) or _guard.is_queued_for_deletion():
		_guard = null
		for n in main.patrols:                                  # 不写类型：里头可能有刚收走的
			if is_instance_valid(n) and not n.is_queued_for_deletion() and str(n.kind) == "tally": _guard = n
		if _guard == null: return
		_guard.caught.connect(_caught)
	_guard.wise = main.flag(FLAG)

func _caught() -> void:
	if _mine > 0:
		main.people.law.eco.put_back(WHO, WHAT, _mine)
		main.people.law.sfx("pat")
		_mine = 0
	if area.town.inside(HOUSE): area.town.leave(HOUSE)

func _draw_all() -> void:
	for i in _left(): _pack(i, SPOTS[i], 1.0)
	if _t < FLY:                                                # 刚拿的那包：划一道弧进她怀里
		var u := _t / FLY
		var to: Vector2 = main.player.position - position + Vector2(-5, -24)
		_pack(_which, (_from.lerp(to, u) + Vector2(0, -10.0 * sin(u * PI))).round(), 1.0 - smoothstep(0.75, 1.0, u))

func _pack(i: int, at: Vector2, a: float) -> void:
	draw_texture_rect_region(_tex, Rect2(at, Vector2(10, 7)), Rect2(i * 10, 0, 10, 7), Color(1, 1, 1, a))
