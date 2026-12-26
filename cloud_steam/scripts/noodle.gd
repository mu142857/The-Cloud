extends Node2D
## 一碗热面。睡过一觉以后，蒸姨肯把面端给她带走；端到鼓楼给咚伯（敲鼓的），他就欠她一回鼓。规矩在 ../云/docs/砂岩星球/做法_一碗热面.md，数和字在 data/noodle.json。
## 端着：跑不快（player.brim），硬按 Shift 洒一点、凉得快。变身的时候碗搁在脚边。被飞碟抓了碗就摔了。碗上的热气就是钟，不写数字。
## 给咚伯：热的一口喝干，头一回送一张通勤卡；温的也吃；凉的不接，端回去蒸姨给热。干粮也收，嚼半天，只敲一下。
## 吃过以后在鼓楼底下朝他挥一挥：她走到楼底下，他先举起槌子朝她晃；她挥回去，他就举着等，她进了老瘪的棚才敲。晌午他睡着，爬起来先磕两下槌子，老瘪当是要下雨，抱着货跑进棚；等她也进了棚，鼓才一下一下敲（drum.gd 的 call_out），铃归 junk_bell.gd。
##   换人：把晌午站那儿的收掉，按下午的写法重排一个，不改 world.json。她走远了 people.turn_over() 自己换回来。
## 热气照 ../云/tools/sand_town/一碗热面.py 的算法：每一口气看它离开碗那一刻她走没走，站着是一缕一缕，走着是一截一截留在后头。画在她后面，不挡脸。
## 记在 memory.noodle：sec 端着的那碗几秒了（没有 = 没端），met 见过他，owe 他欠着，hot 喝过热的，card 卡给了，bowls 留在他那儿几只碗。
## 她端碗、递碗、挥手是 look_hero.gd 的 carrying()、wave_up()，碗底在哪问 bowl_at()。咚伯的 noodle_hot / noodle_warm / ration / get_up / lie_down / refuse，老瘪的 run，这些图有了自己会用上；没有就先拿现成动作凑。main.gd 的 load_area() 里建，没有面铺和鼓楼的地图自己走掉。

const DATA := "res://data/noodle.json"
const PIC := "res://art/newlook/noodle/碗.png"
const FONT := preload("res://fonts/PixelFont_ui.ttf")
const EMPTY := "res://art/newlook/noodle/空碗.png"      # 横三格：平的、槌头压着歪、晃回来
const POT := Vector2(26, 18)
const POT_FOOT := Vector2(12, 17)
const EVERY := 3                         # 敲几回看一次空碗
const CELL := Vector2(22, 18)
const FOOT := Vector2(9, 17)             # 碗底正中在一格里的哪
const FALL := 420.0                      # 碎片、洒的汤、掉的碗往下掉多快
const RIM := 9.0                         # 碗口离碗底多高
const TOWER := "sand_ji_s3"
const JUNK := "sand_ji_x3"
const GU := "sand_ji_s3/gu"
const BIE := "sand_ji_x3/bie"
const DRUMMER := "sand_drummer"
const COOK := "sand_zhengyi"
const JUNKMAN := "sand_junkman"
const RUN_FOR := 6.0                     # 老瘪从旧货堆跑到棚门口要几秒
const TURN := 0.1                        # 起跑前转身那一格
const DROP := 0.2                        # 变身的时候碗从手里落到地上几秒
const TICK := 0.05                       # 热气多久算一回
const STEAM := Color8(255, 240, 214)
const RISE := 26.0
const BACK := 100.0
const PUFF := 0.3
const W := 232                           # 热气那张图多大，碗口在 (W/2, H-8)
const H := 72
const BITS := [Color8(255, 240, 192), Color8(237, 192, 108), Color8(176, 106, 76), Color8(141, 74, 56), Color8(102, 48, 42)]

var area: Node2D
var main: Node
var law: Node
var q: Dictionary
var mem: Dictionary
var _tex: Texture2D
var _home: Vector2 = Vector2.ZERO        # 鼓楼那块的左上角
var _where: Vector2 = Vector2.ZERO       # 碗底正中在哪
var _rock: float = 9.0                   # 碗落地几秒了，晃一晃
var _down: bool = false                  # 搁在脚边
var _by: String = ""                     # 腾出手做别的（拧水嘴）：down 正往下搁，lie 搁着，bend 弯腰去端
var _by_t: float = 0.0
var _hands: Array[Dictionary] = []       # 手里接着做哪几段：{how, sec, t}，名字照 look_hero.carrying()。空的 = 端着就一直 hold
var _held: bool = false                  # 正往外递，碗还没离手
var _empty: Vector2 = Vector2.INF         # 自己吃完搁在地上的空碗，她走远了才收
var _coming: float = 0.0                 # 面还没递到手上，还差几秒
var _slept_was: int = 0
var _busy: float = 0.0                   # 递来递去的这几秒，别的键不管
var _eat: float = 0.0
var _still: float = 0.0
var _hail: float = 0.0                   # 他举着槌子招呼她几秒了
var _cd: float = 0.0
var _later: Array[Dictionary] = []       # {t, f}
var _fly: Dictionary = {}                # 正递着的碗：{a, b, t, sec, full}
var _his: Dictionary = {}                # 他手里、脚边那只：{at, full}
var _dish: Dictionary = {}               # 他手上那碗还热着：{him, sec, t, beats, at}，热气跟着它
var _mine: Dictionary = {}               # 自己吃空了的那只，还在手里：{t}
var _bits: Array[Dictionary] = []
var _talk: Array[Dictionary] = []        # {s, at, t}
var _call: Dictionary = {}               # 晌午叫他：{n, st, t, in, part}
var _bubble: Node2D
var _pot: Node2D                         # 他脚边那只空碗，挂在他身上，画在他后头
var _pot_tex: Texture2D
var _glance: float = -1.0                # 他看空碗、闻面味几秒了，-1 = 没有
var _beats: int = 0                      # 在她眼前敲完几回了
var _was_act: bool = false
var _sniffed: bool = false               # 她这一趟走过，闻过了
var _front: Node2D                       # 她手里那只，画在她前头
var _trail: PackedVector2Array = PackedVector2Array()      # 碗口每 TICK 秒在哪，末一个最新
var _clock: float = 0.0
var _next: float = 0.0
var _px: PackedByteArray
var _blank: PackedByteArray
var _mist: ImageTexture
var _mist_at: Vector2 = Vector2.ZERO
var _misty: bool = false

func _ready() -> void:
	area = get_parent() as Node2D
	main = area.main
	law = main.people.law
	_home = main.people.corner(TOWER)
	if area.stream == null or area.town == null or _home == Vector2.INF or main.people.corner("sand_huaishu") == Vector2.INF or not area.town.houses.has(BIE) or not ResourceLoader.exists(PIC):
		queue_free()
		return
	name = "一碗热面"
	q = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	_tex = load(PIC)
	if ResourceLoader.exists(EMPTY): _pot_tex = load(EMPTY)
	var kept: Variant = main.memory.get("noodle")
	mem = kept if kept is Dictionary else {}
	z_index = int(area.chen_z)
	_front = Node2D.new()
	_front.z_index = 1
	_front.draw.connect(_draw_front)
	add_child(_front)
	_bubble = Node2D.new()
	_bubble.draw.connect(_draw_say)
	main.ui.add_child(_bubble)
	_blank.resize(W * H * 2)
	for i in W * H: _blank[i * 2] = 255
	_mist = ImageTexture.create_from_image(Image.create_from_data(W, H, false, Image.FORMAT_LA8, _blank))
	process_physics_priority = 13          # 等她走完这一帧
	process_priority = 13                  # 等她这一帧的图定下来，再问碗在哪
	_where = _hand()
	_slept_was = int(main.memory.get("slept", 0))

func _exit_tree() -> void:
	if is_instance_valid(_bubble): _bubble.queue_free()
	if is_instance_valid(main) and is_instance_valid(main.player): main.player.brim = false

# ================================================================ 现在怎么样
func _slept() -> bool:
	return int(main.memory.get("slept", 0)) > 0

func holding() -> bool:
	return mem.has("sec") and _coming <= 0.0

func _w(k: String) -> String:
	return str(q.words[k][main.lang])

func _item(id: String) -> String:
	return str(law.eco.item_name(id, ["zh", "en", "fr"][main.lang]))

func _keep() -> void:
	main.memory["noodle"] = mem
	main.save_soon()

func _after(sec: float, f: Callable) -> void:
	_later.append({"t": sec, "f": f})

func _say(k: String, who: Node2D) -> void:
	_talk.append({"s": _w(k), "at": who, "t": 0.0})

## 场上这一位，离她够近、在同一间屋里。没有就是 null
func _beside(who: String, far: float) -> Node2D:
	var f: Vector2 = main.player.feet()
	for n in main.residents:               # 不写类型：里头可能有刚收走的
		if not is_instance_valid(n) or n.is_queued_for_deletion() or str(n.spec.who) != who: continue
		if absf(n.position.x - f.x) > far or absf(n.position.y - f.y) > 16.0 or n.spec.has("house") != bool(area.town.indoors(f)): continue
		return n
	return null

func _on_stage(who: String) -> Node2D:
	for n in main.residents:
		if is_instance_valid(n) and not n.is_queued_for_deletion() and str(n.spec.who) == who: return n
	return null

func _can(n: Node2D, anim: String) -> bool:
	return is_instance_valid(n) and n.look.book.anims.has(anim)

func _lead(n: Node2D, anim: String, plain: String = "") -> void:
	var a: String = anim if _can(n, anim) else plain
	if a != "" and _can(n, a): n.lead(a, n.facing)

func _let(n: Node2D) -> void:
	if not is_instance_valid(n) or n.led.is_empty(): return
	n.led = {}
	n._next(n.IDLE)

func _free(at_counter := false) -> bool:
	var p: CharacterBody2D = main.player
	return (at_counter or not main.busy and not p.frozen) and _busy <= 0.0 and p.state == "ground" and not p.locked and not p.carried and p.stun <= 0.0 and p.look.can_hide() and p.look.hide_state() == p.look.FREE

## 脚边没有别的要按 E 的
func _alone() -> bool:
	if not main.gate_now().is_empty() or not area.action_near(main.player.position).is_empty() or not area.door_near(main.player.position).is_empty() or area.town.door_at(main.player.feet()) != "": return false
	if not law.table_here().is_empty() or not law.stall_here().is_empty(): return false
	if not law.hints().is_empty(): return false
	for u: Node in area.unders: if not u.hints().is_empty(): return false
	for n: Node in area.get_children(): if n != self and n.has_method("hints") and not n.hints().is_empty(): return false      # 别处也用 E 的，那边先
	return true

## 拿什么付：先钱，再菜，再盐，再罐子（自己拉的也行）。付不起是空的
func _price() -> Dictionary:
	for m: String in law.eco.who(str(q.shop)).takes:
		var n: int = ceili(float(law.eco.ask(str(q.shop), "noodles")) / float(law.eco.who(str(q.shop)).takes[m]))
		if n > 0 and law.eco.count(m, false) >= n: return {m: n}
	for id: String in q.swap: if law.eco.count(id, false) > 0: return {id: 1}
	return {}

## 现在按 E 是做什么
func _act() -> String:
	if not _slept() or not _free(): return ""
	if _beside(COOK, 44.0) != null and law.table_here().is_empty():
		if not holding(): return "buy"
		return "heat" if float(mem.sec) >= float(q.hot) else ""
	if _beside(DRUMMER, 34.0) != null and (_call.is_empty() or str(_call.st) == "after"):
		if holding(): return "give"
		if mem.get("met", false) and law.eco.count("ration", false) > 0: return "ration"
	if not holding() and mem.get("owe", false) and _under() and _cd <= 0.0 and (_call.is_empty() or str(_call.st) == "after") and _alone(): return "wave"
	if holding() and mem.get("met", false) and _still > 0.8 and _alone(): return "eat"      # 没见过咚伯就不提，免得当成是给自己买的
	return ""

func _under() -> bool:
	var f: Vector2 = main.player.feet()
	var spec: Dictionary = _spec(DRUMMER, "act")
	if spec.is_empty() or area.town.indoors(f): return false
	var low: float = f.y - float(spec.y)
	return absf(f.x - float(spec.at)) < float(q.wave.near) and low > float(q.wave.under[0]) and low < float(q.wave.under[1])

func near() -> bool:
	return _act() != ""

func hints() -> PackedStringArray:
	var a: String = _act()
	if a == "": return PackedStringArray()
	if a != "buy": return PackedStringArray([_w(a)])
	var pay: Dictionary = _price()
	if pay.is_empty(): return PackedStringArray([_w("buy").get_slice("，", 0).get_slice(" for", 0).get_slice(" contre", 0)])
	var id: String = pay.keys()[0]
	return PackedStringArray([_w("buy") + ("" if main.lang == 0 else " ") + _item(id) + (" ×%d" % pay[id] if int(pay[id]) > 1 else "")])

# ================================================================ 按下去
func _press(a: String) -> void:
	match a:
		"buy":
			var counter: Node = main.ui.get_node_or_null("镇上买卖")
			var pay := _price()
			if counter==null or pay.is_empty(): _buy()
			else:
				var id: String = pay.keys()[0]
				var ask := "拿%s × %d 换碗热面，端走吗？" % [_item(id),pay[id]]
				counter.offer_handoff(_beside(COOK,44.0),ask,_buy)
		"heat": _heat()
		"give": _give(_beside(DRUMMER, 34.0))
		"ration": _ration(_beside(DRUMMER, 34.0))
		"wave": _wave()

func can_order(cook: Node2D, at_counter := false) -> bool:
	return _slept() and _free(at_counter) and not holding() and _beside(COOK,44.0)==cook

func serve_order(cook: Node2D) -> void:
	_serve(cook,0.9)

func _buy() -> void:
	var cook: Node2D = _beside(COOK, 44.0)
	var pay: Dictionary = _price()
	if pay.is_empty():
		if _talk.is_empty(): _say("poor", cook)
		return
	if not law.eco._do(func() -> void: law.eco._hand_over(str(q.shop), pay), {}).ok: return
	law.sfx("pickup")
	_serve(cook, 0.9)

func _heat() -> void:
	var cook: Node2D = _beside(COOK, 44.0)
	_pass(_lap(cook), 0.4)
	_serve(cook, 1.7)

## 她舀一碗，递过来
func _serve(cook: Node2D, wait: float) -> void:
	_busy = wait + 0.4
	_coming = wait + 0.33                      # 先记到账上：这一秒里换了地方，面也不丢
	mem["sec"] = 0.0
	_trail.clear()
	_keep()
	_lead(cook, "scoop")
	_after(wait - 0.15, func() -> void:                 # 手先伸出去等着，接住了收回怀里
		_face(cook)
		_hands.assign([{"how": "give", "sec": 0.5, "t": 0.0}, {"how": "take", "sec": 0.2, "t": 0.0}]))
	_after(wait, func() -> void:
		law.sfx("bowl_set")
		_toss(_lap(cook), _hand(), true, 0.35)
		_fly["mine"] = true)
	_after(wait + 0.8, func() -> void: _let(cook))

func _face(n: Node2D) -> void:
	if is_instance_valid(n) and main.player.state == "ground" and absf(n.position.x - main.player.position.x) > 4.0: main.player.facing = 1 if n.position.x > main.player.position.x else -1

## 递出去：胳膊先伸到头，碗才离手，手再收回来。一共 sec 秒到那边
func _pass(to: Vector2, sec: float) -> void:
	_held = true
	_hands.assign([{"how": "give", "sec": 0.3, "t": 0.0}, {"how": "take", "sec": 0.2, "t": 0.0}])
	_after(0.15, func() -> void:
		if not _held: return
		_held = false
		_toss(_hand(), to, true, sec - 0.15))

func _lap(n: Node2D) -> Vector2:
	return n.position + Vector2(16 * n.facing, -16) if is_instance_valid(n) else _where

func _give(him: Node2D) -> void:
	var sec: float = float(mem.sec)
	mem["met"] = true
	if sec >= float(q.warm):
		_busy = 1.0
		_lead(him, "refuse")
		_after(1.4, func() -> void: _let(him))
		if _talk.is_empty(): _say("cold", him)
		return
	var hot: bool = sec < float(q.hot)
	var had: bool = mem.get("hot", false)
	mem.erase("sec")
	mem["owe"] = true
	mem["bowls"] = int(mem.get("bowls", 0)) + 1
	if hot: mem["hot"] = true
	_keep()
	_face(him)
	_dish = {"him": null, "sec": sec, "t": 0.0, "beats": [], "at": _where}      # 热气跟着碗过去
	var end: float = _dine(him, "noodle_hot" if hot else "noodle_warm", sec)
	_busy = end + 0.3
	_after(end, func() -> void:
		law.sfx("bowl_set")
		_his = {"at": _side(him), "full": false}
		_dish = {}
		if hot: _card(him)
		else: _say("warm_again" if had else "warm", him))

## 他接过去吃完，一共几秒。图里 take = 第几拍起碗在他手上，empty = 第几拍空了，bowl = 每一拍碗底离脚底多远（碗已经画在图里，这里只管热气）
## 晌午他躺着：碗搁在床边，他闻着味起来（get_up），端起来喝（noodle_hot_bed / noodle_warm_bed），再躺回去（lie_down）
func _dine(him: Node2D, anim: String, sec: float) -> float:
	var bed: bool = him.spec.has("house")
	if bed: anim += "_bed"                                 # 弯腰从地上端起来，喝完弯腰放回去
	var drawn: bool = _can(him, anim) and (not bed or _can(him, "get_up"))
	var wait: float = 0.0
	if bed:
		var at: Vector2 = _side(him)
		_pass(at, 0.4)
		_after(0.4, func() -> void:
			law.sfx("bowl_set")
			_his = {"at": at, "full": true}
			_dish = {"him": him, "sec": sec, "t": 0.0, "beats": [], "at": at})
		wait = 1.4
		if drawn:
			_after(wait, func() -> void: _lead(him, "get_up"))
			wait += him.look.length("get_up")
	else: _pass(_lap(him), 0.4)
	if not drawn:                                           # 图还没装：碗摆着，听他喝
		if not bed:
			_lead(him, "idle")
			_after(0.4, func() -> void: _his = {"at": _lap(him), "full": true})
		_after(wait + 1.0, func() -> void: law.sfx("slurp"))
		_after(wait + 2.0, func() -> void:
			_his["full"] = false
			_dish = {})
		_after(wait + 2.6, func() -> void: _let(him))
		return wait + 2.6
	var how: Dictionary = him.look.book.anims[anim]
	_after(wait, func() -> void: _lead(him, anim))
	_after(wait + int(how.take) * 0.1, func() -> void:
		_his = {}
		_dish = {"him": him, "sec": sec, "t": int(how.take) * 0.1, "beats": how.get("bowl", []), "at": _side(him) if bed else _lap(him)})
	_after(wait + maxi(int(how.empty) - 5, 0) * 0.1, func() -> void: law.sfx("slurp"))
	_after(wait + int(how.empty) * 0.1, func() -> void: _dish = {})
	wait += him.look.length(anim)
	_after(wait, func() -> void:
		if bed and _can(him, "lie_down"): _lead(him, "lie_down")
		else: _let(him))
	if bed and _can(him, "lie_down"): _after(wait + him.look.length("lie_down"), func() -> void: _let(him))
	return wait

## 通勤卡只给一回。包满了先欠着，下回再给他面的时候补
func _card(him: Node2D) -> void:
	if mem.get("card", false): return
	if not law.eco.find("commute_card").ok:
		_say("full", him)
		return
	mem["card"] = true
	_keep()
	law.sfx("pickup")
	_talk.append({"s": "+ " + _item("commute_card"), "at": main.player, "t": 0.0})

func _side(him: Node2D) -> Vector2:
	return him.position + Vector2((30 if him.spec.has("house") else -22) * him.facing, 0) if is_instance_valid(him) else Vector2(_his.get("at", _where))      # 晌午放床前头：后头是他的枕头

func _ration(him: Node2D) -> void:
	if not law.eco._do(func() -> void: law.eco._take({"ration": 1}), {}).ok: return
	_busy = 4.6
	law.sfx("pat")
	if not him.spec.has("house"): _lead(him, "ration", "idle")
	for i in 4: _after(1.2 + 0.7 * i, func() -> void: law.sfx("crumbs"))      # 嚼得慢
	_after(4.1, func() -> void:
		_let(him)
		_drum(1))

func _wave() -> void:
	var p: CharacterBody2D = main.player
	_cd = 6.0
	_busy = 0.9
	if p.look.has_method("wave_up"): p.look.wave_up()
	elif p.look.has_method("reach_up"): p.look.reach_up(p.feet() + Vector2(6 * p.facing, -66), 0.8)
	_after(0.9, func() -> void: _drum(3))

## 被抓起来、被浪卷走、被机器吸住：都是别处把她提着，又不让她动。睡觉也是，那个不算。滑子盯住她没碰她，三只都不算
func _nabbed() -> bool:
	if law.carrying != null: return true
	return main.player.carried and (main.busy or main.player.frozen) and not (area.has_node("客栈的铺盖") and area.get_node("客栈的铺盖")._t >= 0.0)

## 面当场就没了（账先记上），碗在眼前弹出去，翻个个儿，砸到地上才碎、才响。搁在脚边的原地碎
func _smash(low: bool) -> void:
	var from: Vector2 = _fly_at() if _fly.has("drop") else _where
	var falling: bool = _fly.has("drop")
	mem.erase("sec")
	_hands.clear()
	_fly = {}
	_keep()
	if low and not falling: return _shatter(from)
	var up: float = 0.0 if falling else 70.0
	var floor_: float = maxf(area.floor_y(from.x, from.y, 60.0), from.y)
	_fly = {"a": from, "b": Vector2(from.x, floor_), "t": 0.0, "sec": (up + sqrt(up * up + 2.0 * FALL * (floor_ - from.y))) / FALL, "full": true, "smash": true, "up": up, "way": float(main.player.facing)}
	if up > 0.0:                                             # 翻过去那一下，汤先洒出来
		_after(up / FALL, func() -> void:
			if not _fly.has("smash"): return
			_fly["full"] = false
			var at: Vector2 = _fly_at() - Vector2(0, RIM)
			for i in 6: _bits.append({"p": at + Vector2(randf_range(-6, 6), 0), "v": Vector2(18.0 * float(_fly.way) + randf_range(-28, 28), randf_range(-45, -5)), "t": 0.0, "c": BITS[i % 2], "w": 1 if i % 3 else 2, "y": float(_fly.b.y)}))

func _shatter(at: Vector2) -> void:
	law.sfx("cup_clink")
	var floor_: float = area.floor_y(at.x, at.y, 60.0)
	for i in 14: _bits.append({"p": at + Vector2(randf_range(-7, 7), randf_range(-9, 0)), "v": Vector2(randf_range(-55, 55), randf_range(-90, -20)), "t": 0.0, "c": BITS[i % BITS.size()], "w": 2 if i % 3 else 3, "y": floor_})

func _spill() -> void:
	mem.sec = float(mem.sec) + float(q.spill)
	_hands.assign([{"how": "spill", "sec": 0.45, "t": 0.0}])
	law.sfx("lift_drip")
	for i in 5: _bits.append({"p": _where + Vector2(randf_range(-6, 6), -RIM), "v": Vector2(main.player.velocity.x * 0.4 + randf_range(-20, 20), randf_range(-60, -25)), "t": 0.0, "c": BITS[i % 2], "w": 1, "y": area.floor_y(_where.x, _where.y, 60.0)})

func _toss(a: Vector2, b: Vector2, full: bool, sec: float) -> void:
	_fly = {"a": a, "b": b, "t": 0.0, "sec": sec, "full": full}

# ================================================================ 他敲
## 他要是正当班，当场敲；晌午得先爬起来
func _drum(n: int) -> void:
	var spec: Dictionary = _spec(DRUMMER, "act")
	if spec.is_empty() or not area.has_node("鼓声"): return
	var him: Node2D = _on_stage(DRUMMER)
	if him != null and str(him.spec.get("act", "")) == "drum":      # 正当班：举着槌子等，她进了棚才敲
		_let(him)
		him._next(him.IDLE)
		area.get_node("鼓声").stand = Vector2(float(spec.at), float(spec.y) - 33.0)
		_call = {"n": n, "st": "wait", "t": 0.0, "in": 0.0, "part": str(main.part), "day": true}
		return
	var up: bool = not _call.is_empty() and str(_call.st) == "after"      # 他还站在鼓边上没回去
	_call = {"n": n, "st": "wait" if up else "up", "t": 0.0, "in": 0.0, "part": str(main.part)}

## 举着两根槌子，隔一会儿晃一晃。t = 举了几秒
func _raise(him: Node2D, t: float) -> void:
	if not is_instance_valid(him) or not him.led.is_empty() or him.spec.has("house"): return
	var u: float = fmod(t, 2.4)
	him.startle([[6 if u < 1.0 and int(u / 0.2) % 2 == 1 else 3, 99]], 0.0)

func _lower(him: Node2D) -> void:
	if not is_instance_valid(him) or him._jolt.is_empty(): return
	him._jolt = []
	him._next(him.IDLE)

## 他欠着一回鼓，她走到楼底下：他先举起槌子朝她晃，磕两下边，等她挥回去。他在头顶上三百多像素，屏幕里看不见，所以头一回站住了镜头抬上去看他一眼，往后她自己仰头看
func _beckon(dt: float) -> void:
	var him: Node2D = _on_stage(DRUMMER)
	var on: bool = _call.is_empty() and mem.get("owe", false) and not holding() and _busy <= 0.0 and _cd <= 0.0 and _under() and him != null and str(him.spec.get("act", "")) == "drum"
	if not on:
		if _hail > 0.0:
			_hail = 0.0
			if _call.is_empty() and _busy <= 0.0: _lower(him)      # 她走开了，放下来接着敲；挥过手的一直举着
		return
	if _hail <= 0.0: him._next(him.IDLE)
	var was: float = _hail
	_hail += dt
	_raise(him, _hail)
	for at: float in [0.5, 0.8]: if was < at and _hail >= at: law.sfx("wood_knock")
	if main.player.look.has_method("gaze"): main.player.look.gaze(him.position + Vector2(0, -40))
	if not mem.get("seen_up", false) and _still > 0.35 and area.opens._looking.is_empty():
		mem["seen_up"] = true
		_keep()
		area.opens._looking = {"at": him.position + Vector2(0, -20), "from": 0.0, "till": 2.0, "t": 0.0}

## 不看字也知道面是给他的：脚边一直搁着只空碗，敲完一回，他拿槌头压住碗往里瞧一眼，空的；她端着面从楼下走过，他耳朵转过来，探头闻。
## 都挑他歇着的时候放，歇的那几秒照样往下数，鼓点不乱。头一回闻，她站住了镜头抬上去看他一眼
func _hint_at(dt: float) -> void:
	var him: Node2D = _on_stage(DRUMMER)
	if him != null and not him.spec.has("house") and _pot_tex != null and not is_instance_valid(_pot):
		_pot = Node2D.new()
		_pot.show_behind_parent = true
		_pot.draw.connect(_draw_pot)
		him.add_child(_pot)
	if is_instance_valid(_pot): _pot.queue_redraw()
	var under: bool = holding() and _under()
	if not under: _sniffed = false
	var on: bool = him != null and str(him.spec.get("act", "")) == "drum" and _call.is_empty() and _hail <= 0.0 and _busy <= 0.0 and _dish.is_empty() and him._jolt.is_empty()
	if _glance >= 0.0:
		if not on or not str(him.led.get("anim", "")) in ["look_bowl", "sniff"]:      # 被别的事打断了，那边管他
			if him != null and str(him.led.get("anim", "")) in ["look_bowl", "sniff"]: _let(him)
			_glance = -1.0
			return
		_glance += dt
		him._st += dt
		if _glance < him.look.length(str(him.led.anim)): return
		_glance = -1.0
		him.led = {}
		him.look._anim = ""
		return
	if not on or not him.led.is_empty():
		_was_act = false
		return
	var acts: bool = him.step == him.ACT
	var done: bool = _was_act and not acts
	_was_act = acts
	if acts: return
	var look_up: bool = not mem.get("seen_up", false) and _still > 0.35 and area.opens._looking.is_empty()
	if under and (look_up or not _sniffed) and float(him._st) < 3.0 and _can(him, "sniff"):
		_sniffed = true
		_glance = 0.0
		him.lead("sniff", him.facing)
		if look_up:
			mem["seen_up"] = true                             # 和招手那一次合起来，镜头只抬一回
			_keep()
			area.opens._looking = {"at": him.position + Vector2(0, -20), "from": 0.0, "till": 2.0, "t": 0.0}
	elif done and _can(him, "look_bowl") and not law.unseen(him.position):
		if _beats % EVERY == 0:
			_glance = 0.0
			him.lead("look_bowl", him.facing)
		_beats += 1

func _draw_pot() -> void:
	var him: Node2D = _pot.get_parent() as Node2D
	if him == null or him.spec.has("house"): return
	var cell: int = 0
	if str(him.led.get("anim", "")) == "look_bowl":
		var dish: Array = him.look.book.anims.look_bowl.dish
		cell = int(dish[clampi(int(maxf(_glance, 0.0) * 10.0), 0, dish.size() - 1)])
	_pot.draw_set_transform(Vector2(-22 * him.facing, 0), 0.0, Vector2(him.facing, 1))
	_pot.draw_texture_rect_region(_pot_tex, Rect2(-POT_FOOT, POT), Rect2(cell * POT.x, 0, POT.x, POT.y))

## world.json 里他不在晌午那一条，换成星球坐标。key = 要有哪一项（敲鼓的要 act，棚里的要 house）
func _spec(who: String, key: String) -> Dictionary:
	var all: Array = main.world.planets.get(main.planet_of.get(area.id, ""), {}).get("residents", [])
	for s: Dictionary in all:
		if str(s.who) != who or not s.has(key) or "noon" in s.get("when", []): continue
		var at: Vector2 = main.people.corner(str(s.area))
		if at == Vector2.INF: return {}
		var out: Dictionary = s.duplicate()
		out.at = float(s.at) + at.x
		out.y = float(s.y) + at.y
		if out.has("house"): out.house = "%s/%s" % [s.area, s.house]
		return out
	return {}

## 场上的这一位收掉，按 spec 重排一个
func _swap(who: String, spec: Dictionary) -> void:
	var people: Node = main.people
	for c: Dictionary in people.cast.duplicate():
		if str(c.kind) != "residents" or str(c.spec.who) != who: continue
		people._coming.erase(c)
		main.residents.erase(c.node)
		people._free(c)
		people.cast.erase(c)
	people._join(spec, "residents", spec.hash())

func _call_to(st: String) -> void:
	_call.st = st
	_call.t = 0.0

func _calling(dt: float) -> void:
	if _call.is_empty(): return
	var drum: Node = area.get_node("鼓声")
	if str(main.part) != str(_call.part):         # 天往下走了，人都换过了
		_call_off()
		drum.stand = Vector2.INF
		_call = {}
		return
	var was: float = float(_call.t)
	_call.t += dt
	var t: float = float(_call.t)
	match str(_call.st):
		"up":
			if t < 0.9 or area.town.inside(GU): return           # 她还在屋里就先不起来，不然人当着面没了
			var spec: Dictionary = _spec(DRUMMER, "act")
			for k: String in ["act", "times", "idle"]: spec.erase(k)      # 不照平常那样一直敲，哪一下敲听这里的
			_swap(DRUMMER, spec)
			drum.stand = Vector2(float(spec.at), float(spec.y) - 33.0)
			_call_to("clack")
		"clack":                                             # 槌子在鼓边上磕两下：老瘪听见这个就当要下雨
			for at: float in [0.5, 0.95]: if was < at and t >= at: law.sfx("wood_knock")
			if was < 0.55 and t >= 0.55:                     # 触角先弹起来
				var n: Node2D = _on_stage(JUNKMAN)
				if n != null and not n.spec.has("house"): _lead(n, "listen")
			if t >= 1.4: _call_to("run")
		"run": _hurry(dt)
		"in": _settle(dt)
		"wait":
			_call["in"] = float(_call["in"]) + dt if area.town.inside(BIE) else 0.0
			_raise(_on_stage(DRUMMER), t)
			if float(_call["in"]) >= float(q.settle):
				_lower(_on_stage(DRUMMER))
				drum.call_out(int(_call.n))
				_call_to("hit")
			elif t > float(q.patience) and (int(_call.n) > 1 or _call.has("day")):      # 她一直没去：放下槌子。鼓还欠着，再挥就是
				_lower(_on_stage(DRUMMER))
				_over(drum)
		"hit":
			var him: Node2D = _on_stage(DRUMMER)
			if him != null and str(him.spec.get("house", "")) == "":
				if drum.due() <= 0.3 and drum.due() + dt > 0.3: _lead(him, "drum")      # 槌子落在第 0.3 秒，和声音对上
				elif drum.due() <= 1.6 and drum.due() + dt > 1.6:
					_lead(him, "idle")
					if him.READY.has(DRUMMER): him.led["up"] = 0.0      # 先举起来，绷着
			if not drum.calling():
				_let(him)
				_over(drum)
		"after":
			if t < 15.0 or area.town.inside(BIE) or area.town.inside(GU): return
			_call.t = 13.0                                   # 换不动就隔两秒再试
			for who: String in [DRUMMER, JUNKMAN]:
				var n: Node2D = _on_stage(who)
				if n != null and not law.unseen(n.position): return
			if not main.people.turn_over():
				drum.stand = Vector2.INF
				_call = {}

## 敲完了，或者等不来她了。当班的接着敲他自己的；晌午爬起来的，没人看见的时候再回去躺下
func _over(drum: Node) -> void:
	if not _call.has("day"): return _call_to("after")
	drum.stand = Vector2.INF
	_call = {}

## 老瘪抱着货跑进棚：从旧货堆一路跑到棚门口，推门进去，跑到他坐的地方坐下。她看不看着都一样跑，不半路换位置
func _hurry(dt: float) -> void:
	var inside: Dictionary = _spec(JUNKMAN, "house")
	var n: Node2D = _on_stage(JUNKMAN)
	if inside.is_empty() or n != null and n.spec.has("house"): return _call_to("wait")
	var door: float = float(area.town.houses[BIE].doors[0].x)
	var way: Dictionary = area.town.houses[BIE].get("way", {})
	var hole: Rect2 = way.doors[0].hole if not way.is_empty() else Rect2(door, 0, 0, 0)
	var gone: float = hole.end.x + 20.0 if not way.is_empty() else door      # 跑到这儿，整个人都进了门框
	var runs: bool = n != null and str(n.spec.area) == JUNK and _can(n, "run")
	if runs:
		if _can(n, "turn") and float(_call.get("turn", 0.0)) < TURN:      # 先把身子转过来，原地不动
			if not _call.has("turn"): n.lead("turn", 1)
			_call["turn"] = float(_call.get("turn", 0.0)) + dt
			return
		if str(n.led.get("anim", "")) != "run": n.lead("run", 1)
		if not _hushed(): n._x = move_toward(n._x, gone, float(q.run) * dt)      # 停在门框里也得接着裁
		_veil(n, door)
		_ajar(n._x > hole.position.x - 35.0 - 0.3 * float(q.run))      # 他身前伸出 35，门要 0.3 秒才推开
		if not way.is_empty(): _trim(n, hole.end.x)
		if absf(n._x - gone) >= 1.0: return
	elif float(_call.t) < RUN_FOR or n != null and not law.unseen(n.position): return      # 那一块没开着、他坐在缸婆那儿：过这么久当他到了
	_swap(JUNKMAN, inside)
	main.people.flush()
	n = _on_stage(JUNKMAN)
	if runs and n != null and _can(n, "run"):
		n._x = door
		n.lead("run", 1 if float(inside.at) > door else -1)
		n._stand()
		_veil(n, door)
	_call_to("in")

## 进了门，跑到他坐的地方
func _settle(dt: float) -> void:
	if _hushed(): return
	var n: Node2D = _on_stage(JUNKMAN)
	if n == null or not n.spec.has("house") or str(n.led.get("anim", "")) != "run":
		_ajar(false)
		return _call_to("wait")
	var door: float = float(area.town.houses[BIE].doors[0].x)
	n._x = move_toward(n._x, float(n.spec.at), float(q.run) * dt)
	_veil(n, door)
	_ajar(absf(n._x - door) < 20.0)
	if absf(n._x - float(n.spec.at)) < 0.5: _sit(n)

## 坐下，照平常那样理货
func _sit(n: Node2D) -> void:
	n._x = float(n.spec.at)
	n.modulate.a = 1.0
	_let(n)
	n.facing = int(n.spec.get("facing", 1))

## 她在棚里的时候前墙是敞着的：他跑过墙跟前就跟着墙一起没了（路人也是这样），到门口再露出来。墙关着就一直看得见
func _veil(n: Node2D, door: float) -> void:
	var h: Dictionary = area.town.houses[BIE]
	var off: float = 0.0
	if n.spec.has("house"): off = 1.0 - smoothstep(2.0, 16.0, absf(n._x - door))
	elif h.has("way"): off = smoothstep(h.way.box.position.x - 44.0, h.way.box.position.x - 14.0, n._x)
	n.modulate.a = 1.0 - off * smoothstep(0.0, 1.0, float(h.hush))

## 过了门框右边的那一截不画：他是一点点进去的，不是一下没了。人的那格图每个物理帧都重新摆，这里等它摆完再裁
func _trim(n: Node2D, edge: float) -> void:
	var s: Sprite2D = n.look._spr
	var r: Rect2 = s.region_rect
	r.size.x = clampf(roundf(edge - n.position.x - s.position.x), 1.0, r.size.x)
	s.region_rect = r

func _ajar(on: bool) -> void:
	var h: Dictionary = area.town.houses[BIE]
	if not h.has("way"): return
	if on and not h.way.doors[0].get("guest", false): _creak(Vector2(h.doors[0].x, h.doors[0].y))
	h.way.doors[0].guest = on

## 他推门那一下，比她自己开门轻，离远了听不见
func _creak(at: Vector2) -> void:
	var far: float = main.player.feet().distance_to(at)
	if DisplayServer.get_name() == "headless" or far > 420.0: return
	var a: AudioStreamPlayer = AudioStreamPlayer.new()
	a.stream = load("res://audio/sfx/wood_knock.wav")
	a.volume_db = lerpf(-14.0, -30.0, far / 420.0)
	a.pitch_scale = 0.85
	add_child(a)
	a.play()
	a.finished.connect(a.queue_free)

## 飞碟到了跟前，居民都站着不动，他也停下
func _hushed() -> bool:
	return main.air != null and main.air.hush >= 0.6

## 天往下走了、叫到一半：别留下一个原地跑步的
func _call_off() -> void:
	_ajar(false)
	_lower(_on_stage(DRUMMER))
	var n: Node2D = _on_stage(JUNKMAN)
	if n == null or not str(n.led.get("anim", "")) in ["run", "turn", "listen"] or not str(_call.st) in ["clack", "run", "in"]: return
	if n.spec.has("house"): _sit(n)
	else:
		n.modulate.a = 1.0
		_let(n)

# ================================================================ 每帧
func _hand() -> Vector2:
	var l: Node2D = main.player.look
	if l.has_method("bowl_at"):
		var at: Vector2 = l.bowl_at()
		if at != Vector2.INF: return to_local(at)
	return main.player.feet() + Vector2(15 * main.player.facing, -15)

## 碗这会儿在她手里
func _in_hand() -> bool:
	return holding() and not _down and not _fly.get("mine", false) or _held or not _mine.is_empty()

## 正从地上端起来，手还没够着碗
func _on_floor() -> bool:
	return not _hands.is_empty() and str(_hands[0].how) == "up" and float(_hands[0].t) < 0.15

## 手里该是哪一段，每个物理帧问一次
func _handle(dt: float) -> void:
	var p: CharacterBody2D = main.player
	if not _hands.is_empty():
		var h: Dictionary = _hands[0]
		h.t += dt
		if float(h.t) >= float(h.sec): _hands.pop_front()
		elif str(h.how) in ["up", "down"] and (p.axis() != 0 or p.state != "ground"): _hands.pop_front()      # 她要走，不蹲着
	if not p.look.has_method("carrying") or p.look.disguised(): return
	if not _hands.is_empty(): p.look.carrying(str(_hands[0].how), float(_hands[0].t))
	elif _in_hand(): p.look.carrying("hold")

func _process(_dt: float) -> void:
	if _in_hand() and not _on_floor(): _where = _hand()
	if not _fly.is_empty() and not _dish.is_empty() and not is_instance_valid(_dish.him): _dish.at = _fly_at()
	elif _held and not _dish.is_empty(): _dish.at = _where
	_front.queue_redraw()

func _fly_at() -> Vector2:
	if _fly.has("smash"):
		var t: float = minf(float(_fly.t), float(_fly.sec))
		return Vector2(_fly.a.x + 18.0 * float(_fly.way) * t, _fly.a.y - float(_fly.up) * t + FALL / 2.0 * t * t)
	if _fly.has("drop"):                                    # 手一松：往前送一点，越落越快
		var k: float = minf(float(_fly.t) / float(_fly.sec), 1.0)
		return Vector2(lerpf(_fly.a.x, _where.x, 1.0 - (1.0 - k) * (1.0 - k)), lerpf(_fly.a.y, _where.y, k * k))
	var u: float = smoothstep(0.0, 1.0, float(_fly.t) / float(_fly.sec))
	return Vector2(_fly.a).lerp(_hand() if _fly.get("mine", false) else Vector2(_fly.b), u) - Vector2(0, 6.0 * sin(u * PI))

func _physics_process(dt: float) -> void:
	_clock += dt
	_busy = maxf(_busy - dt, 0.0)
	_coming = maxf(_coming - dt, 0.0)
	if int(main.memory.get("slept", 0)) != _slept_was:      # 睡了一觉，面早凉了
		_slept_was = int(main.memory.get("slept", 0))
		if mem.has("sec"): mem.sec = maxf(float(mem.sec), float(q.warm))
	_cd = maxf(_cd - dt, 0.0)
	for l: Dictionary in _later: l.t -= dt
	var due: Array = _later.filter(func(l: Dictionary) -> bool: return float(l.t) <= 0.0)
	_later = _later.filter(func(l: Dictionary) -> bool: return float(l.t) > 0.0)
	for l: Dictionary in due: (l.f as Callable).call()
	var p: CharacterBody2D = main.player
	_still = _still + dt if p.state == "ground" and absf(p.velocity.x) < 4.0 else 0.0
	p.brim = holding()
	_front.z_index = 3 if str(p.look.get("_ride")) == "sit" else 1      # 坐在吊篮里：碗搁在筐沿上，压过筐外那层手和触手（look_hero.gd 的 _ahead 高 2 层）
	if holding(): _carry(dt)
	else:
		_down = false
		_by = ""
	_handle(dt)
	if not _dish.is_empty():
		_dish.t += dt
		_dish.sec += dt
	if not _fly.is_empty():
		_fly.t += dt
		if float(_fly.t) >= float(_fly.sec):
			if _fly.has("drop"):
				_rock = 0.0
				law.sfx("bowl_set")
			var broke: bool = _fly.has("smash")
			var at: Vector2 = _fly_at()
			_fly = {}
			if broke: _shatter(at)
	_rock += dt
	if not _mine.is_empty():
		_mine.t += dt
		if float(_mine.t) >= 1.05 or float(_mine.t) > 0.1 and (p.axis() != 0 or p.state != "ground"): _set_down()
	if _empty != Vector2.INF and law.unseen(_empty): _empty = Vector2.INF
	for b: Dictionary in _bits:
		b.t += dt
		b.v += Vector2(0, FALL * dt)
		b.p += b.v * dt
		if b.p.y >= float(b.y):
			b.p.y = float(b.y)
			b.v = Vector2(b.v.x * 0.5, -b.v.y * 0.25) if absf(b.v.y) > 40.0 else Vector2.ZERO
	_bits = _bits.filter(func(b: Dictionary) -> bool: return float(b.t) < 2.0)
	_meet()
	var a: String = _act()
	if a != "eat" or not p._held("interact"): _eat = 0.0
	if a == "eat":
		if p._held("interact"): _eat += dt
		if _eat >= 0.6: _eat_it()
	elif a != "" and p.tapped("interact"): _press(a)
	_calling(dt)
	_beckon(dt)
	_hint_at(dt)
	if not _talk.is_empty():
		_talk[0].t += dt
		if float(_talk[0].t) > 2.8 or not is_instance_valid(_talk[0].at): _talk.pop_front()
	_next -= dt
	if _next <= 0.0:
		_next = TICK
		_puff()
	queue_redraw()
	_front.queue_redraw()
	_bubble.queue_redraw()

## 要用两只手（big_scale.gd 拧水嘴）：蹲下，把碗搁在她脸朝的那边。返回过几秒她站直了、能动手
func lay_by() -> float:
	if not holding() or _down or not _fly.is_empty(): return 0.0
	_by = "down"
	_by_t = 0.0
	_hands.assign([{"how": "down", "sec": 0.6, "t": 0.0}])
	return 0.75

## 做完了，弯腰端起来。先让她脸朝着碗。返回几秒端好
func take_up() -> float:
	if _by != "lie": return 0.0
	_by = "bend"
	_by_t = 0.0
	_hands.assign([{"how": "down", "sec": 0.5, "t": 0.0}])
	return 0.85

func _lay(dt: float) -> void:
	if _by == "": return
	_by_t += dt
	if _by == "down" and _by_t >= 0.48:
		var at: Vector2 = _hand()
		_by = "lie"
		_hands.clear()
		_where = Vector2(at.x, area.floor_y(at.x, main.player.feet().y, 14.0))
		_down = true
		_rock = 0.0
		law.sfx("bowl_set")
	elif _by == "bend" and _by_t >= 0.35: _by = ""            # 手够着碗了，往下和变回来那次一样端起来

func _carry(dt: float) -> void:
	var p: CharacterBody2D = main.player
	if not main.busy: mem.sec = float(mem.sec) + dt
	_lay(dt)
	var hid: bool = _by in ["lie", "bend"] or p.look.can_hide() and p.look.hide_state() != p.look.FREE
	if hid and not _down:                               # 搁到脚边，和她变成的东西挨着
		var from: Vector2 = _where
		_where = p.feet() + Vector2((12 if p.carried else 27) * p.facing, 0)
		if not p.carried: _where.y = area.floor_y(_where.x, _where.y, 14.0)
		_hands.clear()
		_toss(from, _where, true, DROP)                  # 变身不等它：她照样当场缩，碗自己落
		_fly["drop"] = true
	elif _down and not hid:                             # 变回来：蹲下端起来；挪开过的就捞回手里
		var gap: Vector2 = _where - p.feet() - Vector2(p.look.aside() if p.look.has_method("aside") else 0.0, 0)      # 身子挪开几格画的时候，照画出来的身子算
		var air: bool = _fly.has("drop")                 # 还没落地就弹回来了：半空里捞住
		var from: Vector2 = _fly_at() if air else _where
		_fly = {}
		_rock = 9.0
		if not air and absf(gap.x) > 14.0 and absf(gap.x) < 36.0 and absf(gap.y) < 10.0 and p.state == "ground":
			p.facing = 1 if gap.x > 0.0 else -1
			_hands.assign([{"how": "up", "sec": 0.5, "t": 0.0}])
		else:
			_toss(from, _hand(), true, 0.25)
			_fly["mine"] = true
	elif _down and p.carried and _by == "": _where = p.feet() + Vector2(12 * p.facing, 0)      # 蹲在吊篮里：碗跟着筐走
	_down = hid
	if _nabbed():
		_down = false
		_by = ""
		return _smash(hid)
	if p.carried: _by = ""
	if not _down and not _on_floor(): _where = _hand()
	if p._held("run") and p.axis() != 0 and p.state == "ground" and not _down and _cd <= 0.0 and not main.busy:
		_cd = float(q.spill_every)
		_spill()

func _eat_it() -> void:
	mem.erase("sec")
	_keep()
	_eat = 0.0
	_busy = 1.2
	_mine = {"t": 0.0}
	_hands.assign([{"how": "hold", "sec": 0.7, "t": 0.0}, {"how": "down", "sec": 0.5, "t": 0.0}])
	law.sfx("slurp")

## 吃空的碗搁在地上
func _set_down() -> void:
	var at: Vector2 = _hand()
	_mine = {}
	_empty = Vector2(at.x, area.floor_y(at.x, main.player.feet().y, 60.0))
	law.sfx("bowl_set")

## 头一回走到他跟前，他自己说
func _meet() -> void:
	if mem.get("met", false) or not _slept() or not _free() or holding(): return
	var him: Node2D = _beside(DRUMMER, 46.0)
	if him == null or str(him.spec.get("base", "")) == "lie": return
	mem["met"] = true
	_keep()
	_say("met", him)

# ================================================================ 热气
static func _noise(v: float, seed_: float = 0.0) -> float:
	return sin(v + seed_) * 0.55 + sin(v * 2.3 + seed_ * 1.7 + 1.3) * 0.3 + sin(v * 4.1 + seed_ * 0.6 + 4.0) * 0.15

## 端了几秒 → 一缕一项：[从碗口哪儿起, 多高, 多粗, 断几成]
func _body(sec: float) -> Array:
	var hot: float = float(q.hot)
	if sec < hot:
		var k: float = sec / hot
		var gap: float = maxf(0.0, (sec - hot + 15.0) / 15.0)
		var out: Array = []
		for r: Array in [[-4.0, 27.0, 1.9, 0.55], [4.0, 32.0, 2.1, 0.8], [0.0, 42.0, 2.7, 9.0]]:
			if k < float(r[3]): out.append([r[0], float(r[1]) * (1.0 - 0.3 * k), float(r[2]) * (1.0 - 0.55 * k), gap])
		return out
	if sec < float(q.warm): return [[0.0, 25.0 - 8.0 * (sec - hot) / (float(q.warm) - hot), 0.5, 0.0]]
	return []

## 多少秒前碗口在哪
func _ago(sec: float) -> Vector2:
	var k: float = sec / TICK
	var n: int = _trail.size() - 1
	var i: int = maxi(n - int(k), 0)
	return _trail[i].lerp(_trail[maxi(i - 1, 0)], fmod(k, 1.0))

func _pace(ago: float) -> float:
	return minf(absf(_ago(ago).x - _ago(ago + 0.12).x) / 13.0, 1.0)

func _left(ago: float) -> float:
	var gone: float = _trail[_trail.size() - 1].x - _ago(ago).x
	return BACK * (1.0 - exp(-absf(gone) * 0.5 / BACK)) * signf(gone)

## 上下走的时候（跳、爬、坐筐）气留在原处一点
func _low(ago: float) -> float:
	return clampf(_ago(ago).y - _trail[_trail.size() - 1].y, -10.0, 10.0)

func _dot(x: float, y: float, r: float, v: float) -> void:
	var cx: int = roundi(x) + W / 2
	var cy: int = roundi(y) + H - 8
	var n: int = int(r)
	for j in range(maxi(cy - n, 0), mini(cy + n, H - 1) + 1):
		for i in range(maxi(cx - n, 0), mini(cx + n, W - 1) + 1):
			var d: float = Vector2(i - cx, j - cy).length()
			if d > r and d > 0.0: continue
			var a: int = int(255.0 * (v if d <= maxf(r * 0.6, 0.4) else v * 0.55))
			var at: int = (j * W + i) * 2 + 1
			if _px[at] < a: _px[at] = a

func _dish_at() -> Vector2:
	var him: Node2D = _dish.him if is_instance_valid(_dish.get("him")) else null
	var k: int = int(float(_dish.t) * 10.0)
	if him != null and k < _dish.beats.size() and _dish.beats[k] is Array: return him.position + Vector2(float(_dish.beats[k][0]) * him.facing, float(_dish.beats[k][1]))
	return _dish.at

func _puff() -> void:
	var sec: float = float(mem.get("sec", 9999.0)) if holding() else float(_dish.get("sec", 9999.0))
	var body: Array = _body(sec)
	if body.is_empty():
		_misty = false
		return
	var rim: Vector2 = (_fly_at() if _fly.has("drop") else _where if holding() else _dish_at()) - Vector2(0, RIM)
	if not _trail.is_empty() and _trail[_trail.size() - 1].distance_to(rim) > 60.0: _trail.clear()      # 换地方了
	_trail.append(rim)
	if _trail.size() > 48: _trail = _trail.slice(-48)
	_px = _blank.duplicate()
	var t: float = _clock
	for n in body.size():
		var tall: float = float(body[n][1])
		var gap: float = float(body[n][3])
		for i in int(tall):
			var u: float = i / tall
			var ago: float = u * tall / RISE
			var born: float = t - ago
			var on: float = minf((_noise(born * 4.6 + n * 1.9, 3.0) + 0.8 - 0.75 * gap) / 0.3, 1.0) if gap > 0.0 and u > 0.1 else 1.0
			var side: float = _left(ago)
			on = minf(on, minf(1.0 - 1.4 * _pace(ago), 1.0 - absf(side) / 14.0))
			if on <= 0.0: continue
			var x: float = float(body[n][0]) * (1.0 - 0.5 * u) - side + _noise(born * 3.4, n * 2.1 + 1.0) * (0.6 + 4.6 * u)
			var r: float = maxf(float(body[n][2]) * pow(sin(PI * minf(0.18 + u * 0.82, 1.0)), 0.7) * (1.0 + 0.4 * _noise(born * 5.3, n + 7.0)) * on, 0.3)
			_dot(x, _low(ago) - 1.0 - tall * u, r, 0.74 if u < 0.5 else 0.56 if u < 0.78 else 0.36)
	var much: float = 0.0
	for r: Array in body: much += float(r[2]) / 6.7
	var life: float = 1.1 + 0.5 * much
	for k in range(int((t - life) / PUFF) - 1, int(t / PUFF) + 2):
		var s: float = k * 7.7
		var mid: float = t - (k + 0.25 * _noise(s + 3.1, 1.0)) * PUFF
		var half: float = 0.1 + 0.025 * _noise(s + 15.5, 5.0)
		if mid > life + half or mid < -half or _pace(maxf(mid, 0.0)) < 0.4 or _noise(s + 6.2, 2.0) < float(body[0][3]) - 0.7: continue
		for i in range(-8, 9):                              # 一截：中间粗两头尖
			var ago: float = mid + half * i / 8.0
			var u: float = ago / life
			if u < 0.0 or u >= 1.0: continue
			var y: float = _low(ago) - 1.0 - 30.0 * pow(u, 1.25) - (3.0 * _noise(s + 9.3, 3.0) + 2.2 * sin(i * 0.45 + _noise(s + 18.6, 6.0) * 3.0)) * minf(u * 2.0, 1.0)
			var r: float = (1.3 + 2.2 * sin(PI * minf(0.15 + u * 0.75, 1.0)) + 0.5 * _noise(s + 12.4, 4.0)) * (1.0 - pow(i / 9.0, 2.0)) * (0.35 + 0.65 * much)
			_dot(-_left(ago), y, maxf(r, 0.4), 0.7 * pow(1.0 - u, 0.6))
	_mist.update(Image.create_from_data(W, H, false, Image.FORMAT_LA8, _px))
	_mist_at = rim.round() - Vector2(W / 2.0, H - 8)
	_misty = true

# ================================================================ 画
func _bowl(on: Node2D, at: Vector2, full: bool, tip: float = 0.0) -> void:
	var o: Vector2 = (at - FOOT).round()
	var x: float = 0.0 if full else CELL.x
	if tip == 0.0: return on.draw_texture_rect_region(_tex, Rect2(o, CELL), Rect2(x, 0, CELL.x, CELL.y))
	for y in int(CELL.y): on.draw_texture_rect_region(_tex, Rect2(o + Vector2(roundf(tip * minf((FOOT.y - y) / RIM, 1.4)), y), Vector2(CELL.x, 1)), Rect2(x, y, CELL.x, 1))      # 洒的时候碗口往前歪，一行一行错开


func _draw() -> void:
	if _misty: draw_texture(_mist, _mist_at, STEAM)
	if holding() and (_down and _fly.is_empty() or _on_floor()): _bowl(self, _where, true, 1.6 * sin(_rock * 30.0) * exp(-_rock * 9.0) if _rock < 0.5 else 0.0)      # 落地晃两下
	if _empty != Vector2.INF: _bowl(self, _empty, false)
	if not _his.is_empty() and not (is_instance_valid(_pot) and not bool(_his.full)): _bowl(self, _his.at, bool(_his.full))      # 吃空了搁回脚边：那儿本来就有一只，见 _draw_pot()
	elif _pot_tex == null and int(mem.get("bowls", 0)) > 0:                      # 上回那只空碗还在鼓边上
		var him: Node2D = _on_stage(DRUMMER)
		if him != null and not him.spec.has("house"): _bowl(self, _side(him), false)
	for b: Dictionary in _bits: draw_rect(Rect2(Vector2(b.p).round() - Vector2(0, float(b.w)), Vector2(b.w, mini(int(b.w), 2))), Color(b.c, 1.0 - smoothstep(1.3, 2.0, float(b.t))))

func _draw_front() -> void:
	if _in_hand() and not _on_floor(): _bowl(_front, _hand(), _mine.is_empty(), main.player.look.bowl_tip() if main.player.look.has_method("bowl_tip") else 0.0)
	if _fly.has("smash"): _tumble()
	elif not _fly.is_empty(): _bowl(_front, _fly_at(), bool(_fly.full))

## 弹出去的碗：先歪过去，过了最高点就扣过来，越落越正
func _tumble() -> void:
	var t: float = float(_fly.t)
	var top: float = float(_fly.up) / FALL
	var at: Vector2 = _fly_at()
	if t < top or top == 0.0: return _bowl(_front, at, bool(_fly.full), 7.0 * float(_fly.way) * (t / top if top > 0.0 else 0.0))
	_front.draw_set_transform(Vector2(0, 2.0 * at.y - RIM).round(), 0.0, Vector2(1, -1))      # 绕着碗的正中翻
	_bowl(_front, at, false, -7.0 * float(_fly.way) * (1.0 - smoothstep(top, float(_fly.sec), t)))
	_front.draw_set_transform(Vector2.ZERO)

func _draw_say() -> void:
	if _talk.is_empty() or not is_instance_valid(_talk[0].at): return
	var t: float = float(_talk[0].t)
	var a: float = clampf(minf(t * 5.0, (2.8 - t) * 3.0), 0.0, 1.0)
	var s: String = str(_talk[0].s)
	var head: Vector2 = ((_talk[0].at as Node2D).position + Vector2(0, -60) - main.cam_pos).round()
	var w: float = FONT.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x + 14.0
	var r: Rect2 = Rect2(clampf(roundf(head.x - w / 2.0), 6.0, 474.0 - w), clampf(head.y - 22.0, 4.0, 236.0), w, 18)
	_bubble.draw_rect(r, Color(Color8(25, 24, 40), 0.88 * a))
	_bubble.draw_rect(r.grow(-0.5), Color(Color8(246, 227, 199), 0.27 * a), false, 1.0)
	_bubble.draw_string(FONT, r.position + Vector2(7, 2 + FONT.get_ascent(12)), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Color(Color8(246, 227, 199), a))
