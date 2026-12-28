extends Node2D
## 菜窖墙洞里那只手。看不见是谁，只有一只手。图和三句话是 sand-houses 给的（云/art/sand_town/沙漠房子/待审/没人叫你去/件_集市.json）。
## 头一回：她走近了，指头扒上洞沿，伸出来递一根腌菜，晃着催。按 E 接。
## 以后：摊开手，两根指头一勾一勾。按 E 放一样小东西上去，放哪样提示里写着，从最不值钱的挑起，偷来的也收；用得上的（把手、弹簧、石头、铃、泥袋、钱）不会拿去放。
##   手缩回去摸一阵，按次序递出来：勺、铜珠子、鱼干、一只袜子，每样一回，给完竖个拇指。四样都给过了，以后只有腌菜。给到第几样存在 memory.hand_gave，跟包一起存。
## 没给就走开、或者晾着它：勾三下，缩回去。等她走开几步背过身，它伸出来摸筐里的萝卜；她一回头，它停住，慢慢缩回去。
## 图没装好就不建。main.gd 的 load_area() 里建，没有菜窖的地图自己走掉。

const KIT := "res://planets/art/newlook/cellar/"
const AT := Vector2(10480, 503)          # 图的左上角（镇坐标）
const CELL := Vector2(60, 64)
const STAND := Vector2(10500, 570)       # 她站在哪够得着
const REACH := 24.0
const SEE := 74.0                        # 走到这么近，指头扒出来
const LEFT := 96.0                       # 走开这么远，再回来算下一次
const PALM := Vector2(17, 41)            # 摊开的手心、递东西的指尖，在一格里的哪
const TIP := Vector2(27, 53)
const GIFTS := ["pickle", "wooden_spoon", "copper_bead", "dried_fish", "odd_sock"]      # 头一样是白送的。扣子全星球只有一颗，在布摊的包里，这儿不给
const STRIP := ["pickle", "wooden_spoon", "button", "dried_fish", "odd_sock"]      # 菜窖_换来的东西.png 一格一格是什么。不在里头的用包里的图标
const SPARE := ["shard_scrap", "notice", "roof_tile", "clay_bowl", "tax_bill", "salt", "greens", "shard", "cloth", "melon_strip", "ration", "candy"]
const WAIT := 7.0                        # 摊着手等几秒
const FLY := 0.3
const GIVE := 0.55                       # 她递过来，第几秒落到它手心；捧着手接，第几秒落到她手里（look_hero.gd 的 handing）
const TAKE := 0.65

var area: Node2D
var main: Node
var law: Node
var _tex: Texture2D
var _things: Texture2D
var _st: String = "in"                   # in 没人 / out 伸出来 / offer 递着 / ask 摊着 / dig 缩回去摸 / back 递出来 / wait 捏着等她捧住 / thumb 拇指 / hook 勾三下 / sulk 等她走 / rob 摸萝卜 / froze 被看见 / slow 慢慢缩 / gone 这一趟完了
var _t: float = 0.0
var _cell: int = 0
var _hold: String = ""                   # 手里捏着的（图里没画的那几样）
var _fly: Dictionary = {}                # {id, a, b, t}
var _full: float = 0.0
var _land: float = FLY                   # 她给的这一样第几秒落到手心
var _put: String = ""                    # 她递过来的是哪样，落下来以后在手心里搁一下

func _ready() -> void:
	area = get_parent() as Node2D
	main = area.main
	law = main.people.law
	if area.stream == null or area.town == null or main.people.corner("sand_ji_x5") == Vector2.INF or not ResourceLoader.exists(KIT + "菜窖_手.png") or not ResourceLoader.exists(KIT + "菜窖_换来的东西.png"):
		queue_free()
		return
	name = "菜窖的手"
	_tex = load(KIT + "菜窖_手.png")
	_things = load(KIT + "菜窖_换来的东西.png")
	position = area.book.home_at
	z_index = int(area.chen_z) + 1

func _gave() -> int:
	return int(main.memory.get("hand_gave", 0))

## 拿她包里哪一样：不算别人送的
func _spare() -> String:
	for id: String in SPARE: if law.eco.count(id, false) > 0: return id
	return ""

func _next_gift() -> String:
	return GIFTS[_gave()] if _gave() < GIFTS.size() else GIFTS[0]

func _far() -> float:
	var f: Vector2 = main.player.feet() - position
	return absf(f.x - STAND.x) if absf(f.y - STAND.y) < 24.0 else INF

func _looking() -> bool:
	return (position.x + STAND.x - main.player.position.x) * main.player.facing > 0.0

func _free() -> bool:
	var p: CharacterBody2D = main.player
	return not main.busy and p.state == "ground" and not p.locked and not p.frozen and p.stun <= 0.0

func near() -> bool:
	return _st in ["offer", "ask"] and _far() <= REACH and _free() and main.gate_now().is_empty() and area.action_near(main.player.position).is_empty()

func focus_rect() -> Rect2:
	return Rect2(position + AT + PALM - Vector2(10, 9), Vector2(20, 18))

func hints() -> PackedStringArray:
	if not near(): return PackedStringArray()
	if _full > 0.0: return PackedStringArray([main.word("bag_full")])
	if _st == "offer": return PackedStringArray([main.word("hint_hand_take")])
	var id: String = _spare()
	return PackedStringArray([main.word("hint_hand_give") + " " + law.eco.item_name(id, ["zh", "en", "fr"][main.lang])]) if id != "" else PackedStringArray()

func _go(st: String) -> void:
	_st = st
	_t = 0.0

func _physics_process(dt: float) -> void:
	_full = maxf(_full - dt, 0.0)
	if not _fly.is_empty():
		_fly.t += dt
		if float(_fly.t) >= FLY: _fly = {}
	var far: float = _far()
	if _st == "in" and far > 300.0: return
	var was: float = _t
	_t += dt
	if near() and main.player.tapped("interact"): _press()
	match _st:
		"in":
			_cell = 0
			if far < SEE and _free(): _go("out")
		"out":
			_cell = 1 if _t < 0.5 else 2 if _gave() == 0 else 7
			if was < 0.05 and _t >= 0.05: law.sfx("pat")
			if _t >= 0.6: _go("offer" if _gave() == 0 else "ask")
		"offer":                                                  # 晃两下，停一停
			_cell = [3, 4, 3, 5][int(_t * 10.0) % 4] if fmod(_t, 1.6) < 0.8 else 3
			if far > LEFT: _go("draw")
		"ask":
			_cell = [6, 7][int(_t * 5.0) % 2] if fmod(_t, 1.8) < 0.8 else 6
			if far > SEE + 8.0 or _t > WAIT: _go("hook")
		"draw":                                                   # 腌菜还攥着，收回去
			_cell = 2 if _t < 0.15 else 1
			if _t >= 0.35: _go("gone")
		"put":                                                    # 东西落到手心里，停一下，攥住
			_cell = 6 if _t < _land + 0.15 else 7
			if was < _land and _t >= _land: law.sfx("pat")
			if _t >= _land + 0.3:
				_put = ""
				_go("dig")
		"dig":
			_cell = 1 if _t < 0.15 or _t > 1.25 else 0
			if was < 0.35 and _t >= 0.35 or was < 0.8 and _t >= 0.8: law.sfx("crumbs")
			if _t >= 1.4: _go("back")
		"back":                                                   # 递出来；画里手上就是腌菜，别的捏在指尖
			var plain: bool = _hold == GIFTS[0]
			_cell = 1 if _t < 0.1 else (2 if _t < 0.25 else 3) if plain else 9
			if _t >= 0.6: _pass()
		"wait": if _t >= TAKE:                                    # 她捧住了才松手
			_hold = ""
			law.sfx("pickup")
			_go("thumb")
		"thumb":
			_cell = 9 if _t < 0.25 else 8 if _t < 1.3 else 1
			if _t >= 1.45: _go("gone")
		"hook":                                                   # 勾三下
			_cell = [7, 6][int(_t * 5.0) % 2] if _t < 1.2 else 1
			if _t >= 1.4: _go("sulk")
		"sulk":
			_cell = 0
			if far < SEE - 20.0 and _t > 2.5 and _free(): _go("out")      # 又凑回来了：再给一次
			elif far > 44.0 and far < 400.0 and not _looking() and _t > 0.8: _go("rob")
			elif far == INF: _go("gone")
		"rob":
			_cell = 1 if _t < 0.3 else 9 if _t < 1.0 else 10 if _t < 1.6 else 1 if _t < 1.8 else 0
			if was < 1.0 and _t >= 1.0: law.sfx("crumbs")
			if _looking() and far < 400.0 and _cell in [9, 10]: _go("froze")
			elif _t >= 1.8: _go("gone")
		"froze": if _t >= 0.9: _go("slow")                        # 一动不动，格子停在被看见的那一格
		"slow":
			if _t >= 0.5: _cell = 1
			if _t >= 1.3: _go("gone")
		"gone":
			_cell = 0
			if far > LEFT + 60.0: _go("in")
	queue_redraw()

func _press() -> void:
	if _st == "offer":
		if not law.eco.find(GIFTS[0]).ok:
			_full = 2.0
			return
		main.memory["hand_gave"] = 1
		main.save_soon()
		_hold = GIFTS[0]
		return _pass()
	var id: String = _spare()
	if id == "": return
	var gift: String = _next_gift()
	if not law.eco._do(func() -> void:                        # 先换好，后头都是演的，走开了也不丢
		law.eco._take({id: 1})
		law.eco._put(gift, 1)
		, {}).ok:
		_full = 2.0
		return
	main.memory["hand_gave"] = mini(_gave() + 1, GIFTS.size())
	main.save_soon()
	var pic: Array = _pic(id)
	_put = id if main.player.look.has_method("handing") and pic[0] != null else ""
	_land = GIVE if _put != "" else FLY
	if _put != "": main.player.look.handing(position + AT + PALM, pic[0], pic[1], true)
	else: _toss(id, PALM, false)
	_go("put")
	_hold = gift

## 把捏着的给她。她在跟前站着：捧着手接，它捏到她接住为止。走开了、没有这套动作、东西没有图：照旧飞过去
func _pass() -> void:
	var pic: Array = _pic(_hold)
	if main.player.look.has_method("handing") and pic[0] != null and _far() <= REACH + 8.0 and _free():
		main.player.look.handing(position + _tip(), pic[0], pic[1], false)
		return _go("wait")
	_toss(_hold, TIP, true)
	_hold = ""
	law.sfx("pickup")
	_go("thumb")

## 捏着的东西底边在哪：包里的图标没有留白，往上提一点，贴住指头
func _tip() -> Vector2:
	return AT + TIP + Vector2(0, 9 if _hold in STRIP else 5)

## 这样东西的图、裁哪一块（四周空的不要）。没有图：[null, …]
func _pic(id: String) -> Array:
	var i: int = STRIP.find(id)
	var t: Texture2D = _things if i >= 0 else law.icon(id)
	if t == null: return [null, Rect2()]
	var from: Vector2i = Vector2i(i * 16, 0) if i >= 0 else Vector2i.ZERO
	var im: Image = t.get_image()
	if im.is_compressed(): im.decompress()
	var used: Rect2i = im.get_region(Rect2i(from, Vector2i(16, 16) if i >= 0 else im.get_size())).get_used_rect()
	return [t, Rect2(used.position + from, used.size)]

## 东西飞过去：hers = 朝她飞
func _toss(id: String, spot: Vector2, hers: bool) -> void:
	var there: Vector2 = AT + spot + Vector2(0, 4)
	var me: Vector2 = main.player.feet() - position + Vector2(0, -16)
	_fly = {"id": id, "a": there if hers else me, "b": me if hers else there, "t": 0.0}

func _icon(id: String, foot: Vector2, a: float = 1.0) -> void:
	var i: int = STRIP.find(id)
	if i >= 0: draw_texture_rect_region(_things, Rect2((foot - Vector2(8, 14)).round(), Vector2(16, 16)), Rect2(i * 16, 0, 16, 16), Color(1, 1, 1, a))
	else: law._put_icon(self, id, foot, a)

func _draw() -> void:
	if _st in ["back", "wait"] and _hold != GIFTS[0] and _cell == 9: _icon(_hold, _tip())      # 画在手后头：指头捏着
	if _cell > 0: draw_texture_rect_region(_tex, Rect2(AT, CELL), Rect2(_cell * CELL.x, 0, CELL.x, CELL.y))
	if _st == "put" and _put != "" and _t >= _land and _cell == 6: _icon(_put, AT + PALM + Vector2(0, 4))      # 搁在手心里，攥住就看不见了
	if _fly.is_empty(): return
	var u: float = clampf(float(_fly.t) / FLY, 0.0, 1.0)
	_icon(str(_fly.id), Vector2(_fly.a).lerp(_fly.b, u) - Vector2(0, 40.0 * u * (1.0 - u)), 1.0 - smoothstep(0.85, 1.0, u))
