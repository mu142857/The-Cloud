extends Node2D
## 缸婆收罐子：不偷的人头一回挣到陶片的地方。包里有陶罐，站到她跟前按 E，她从裂缝里伸手接过去，掏出陶片给她；
##   罐子收进缸里，她从头再数一遍，数到末了愣一下，竖起手指点两点，拿陶片敲两下缸：多出来一只，高兴。
## 普通陶罐与柜台按同一个八折价结算。只有偷来的罐子时仍走原来的私下交易。
## 她钱包里要留够买铜铃的那几串，铃还没给就不拿来买罐子，不然铃递不出去。包里有铃、她要铃的时候，E 归铃（gang_bell.gd）。
## 递的几秒和站的地方跟 gang_bell.gd 一样，图也是那几格。main.gd 的 load_area() 里建，排在 gang_bell.gd 后面。

const LEDGER := preload("res://planets/scripts/shops/ledger.gd")
var ledger: LEDGER
const HER := "sand_counter"
const WHO := "gangpo"
const WHAT := "jar"
const JAR := preload("res://planets/art/steal/item_jar.png")
const BELL := "copper_bell"
const BELL_FLAG := "gang_bell_given"
const FRONT := [-16.0, 50.0]              # 站在她身前这一段里
const HEAR := 320.0
const PALM := Vector2(31, -12)            # 接东西的时候手心，从脚底算，图朝右
const CRACK := Vector2(8, -14)            # 裂缝口，陶片从这儿出来
const TAKE := [0.55, 0.9, 1.65]           # 罐子离手、落到手心、收进缸里
const PAY := 1.75                         # 头一串陶片什么时候出来
const FLY := 0.35
const JOY := [[1, 3], [2, 5], [3, 1], [2, 1], [3, 1], [2, 3], [7, 2], [5, 1], [7, 2], [5, 1], [2, 4]]      # [图里第几格, 停几拍]，一拍 0.1 秒：愣一下，抬头竖着手指，点两点，敲两下缸
const TAPS := [1.6, 1.9]                  # 高兴到第几秒敲上

var area: Node2D
var main: Node
var law: Node
var her: Node2D
var _look_in := 0.0
var _give := -1.0                         # 递了几秒，-1 = 没在递
var _paid := 0
var _contact := false                     # 提前走开就由缸婆收完，不让钱和罐子追着人跑
var _palm := Vector2.ZERO
var _count := -1.0                        # 重数了几秒
var _joy := -1.0                          # 高兴了几秒

func _ready() -> void:
	area = get_parent() as Node2D
	main = area.main
	law = main.people.law
	ledger = LEDGER.new(law.eco)
	if area.stream == null or area.town == null or main.people.corner("sand_huaishu") == Vector2.INF:
		queue_free()
		return
	name = "给缸婆的罐子"
	z_index = int(area.chen_z) + 1

func _alive() -> bool: return is_instance_valid(her) and not her.is_queued_for_deletion()

func _find() -> void:
	if _alive(): return
	her = null
	_give = -1.0
	_count = -1.0
	_joy = -1.0
	for n: Variant in main.residents:                          # 里头可能有刚收走的，先看活不活
		if is_instance_valid(n) and not n.is_queued_for_deletion() and str(n.spec.who) == HER: her = n
	if her != null and main.air != null and main.air.mats.has("prop"): material = main.air.mats.indoor if her.spec.has("house") else main.air.mats.prop

func _same_room() -> bool:
	var f: Vector2 = main.player.feet()
	if not her.spec.has("house"): return not area.town.indoors(f)
	return area.town.indoors(f) and absf(f.x - her.position.x) < HEAR and absf(f.y - her.position.y) < 60.0

## 她肯出几串。0 = 今天不要了，或者剩下的要留着买铃
func _price() -> int:
	if ledger.clean(WHAT)>0:
		return floori(ledger.offer(WHO,WHAT)/100.0) if ledger.can_pay(WHO,WHAT,not main.flag(BELL_FLAG)) else 0
	if law.eco.count_stolen(WHAT)==0: return 0
	var n: int = floori(float(law.eco.bid(WHO, WHAT)) / law.eco.who(WHO).takes["shard"])
	var keep: int = 0 if main.flag(BELL_FLAG) else floori(float(law.eco.bid(WHO, BELL)) / law.eco.who(WHO).takes["shard"])
	return n if n > 0 and int(law.eco.has(WHO).purse.get("shard", 0)) - n >= keep else 0

func near() -> bool:
	if not _alive() or _give >= 0.0 or _count >= 0.0 or _joy >= 0.0 or not her.at_ease() or her.ducking(): return false
	if law.eco.count(WHAT) < 1 or _price() < 1: return false
	var p: CharacterBody2D = main.player
	if main.busy or p.state != "ground" or p.locked or p.frozen or p.carried or p.hands or p.brim or p.stun > 0.0 or p.look.disguised(): return false
	var d: Vector2 = p.feet() - her.position
	if absf(d.y) > 16.0 or d.x * her.facing < FRONT[0] or d.x * her.facing > FRONT[1] or not _same_room(): return false
	var bell: Node = area.get_node_or_null("缸婆的铃")
	if bell != null and (bell._offers() or bell._give >= 0.0 or bell._speak >= 0.0 or bell._ring >= 0.0): return false      # 铃先
	return main.gate_now().is_empty() and area.action_near(p.position).is_empty() and area.door_near(p.position).is_empty() and area.town.door_at(p.feet()) == ""

func focus_rect() -> Rect2:
	return Rect2(her.position - Vector2(20, 58), Vector2(40, 58))

func hints() -> PackedStringArray:
	return PackedStringArray([main.word("hint_jar_give")]) if near() else PackedStringArray()

func _offer_text() -> String:
	if ledger.clean(WHAT)>0:
		return ["这只罐子，我出 %d 元。卖吗？","%d for this jar. Deal?","%d pour cette jarre ?"][main.lang] % ledger.offer(WHO,WHAT)
	return ["这只来路不明的罐子，给你 %d 串。卖吗？","Stolen jar. %d strings?", "Jarre volée. %d chapelets ?"][main.lang] % _price()

func _show_jar() -> void:
	var p: CharacterBody2D = main.player
	p.facing = -her.facing
	if not p.look.has_method("carrying"): return
	p.look.stand_aside(her.position.x + 54.0 * her.facing)
	var reach := _give - TAKE[0] + 0.2
	if reach < 0.0: p.look.carrying("hold")
	elif reach < 0.5: p.look.carrying("give", reach)
	elif reach < 0.7: p.look.carrying("take", reach - 0.5)
	elif _give >= PAY - 0.2: p.look.carrying("take", maxf(0.0, _give - PAY - FLY))

func _hand_it() -> void:
	if ledger.clean(WHAT)>0:
		var deal := ledger.trade(WHO,WHAT,true,not main.flag(BELL_FLAG))
		if not deal.ok: return
		_paid = floori(float(deal.amount)/100.0)
	else:
		var got: Dictionary = law.eco.sell(WHO, WHAT, false, false)
		if not got.ok: return
		_paid = int(got.paid.get("shard", 0))
	_give = 0.0
	_contact = true
	_palm = _on_her(Vector2(36, -18))
	her._jolt = []
	her._next(her.IDLE)                                        # 正数到一半的也停下，不然放开她那一下像是数完了一遍，铃会跟着摇
	her.lead("reach", her.facing)
	_show_jar()

func _physics_process(dt: float) -> void:
	_look_in -= dt
	if _look_in <= 0.0 or not _alive():
		_look_in = 0.5
		_find()
	if not _alive(): return queue_redraw()
	if main.air != null and float(main.air.hush) >= 0.6 or her.ducking(): return      # 飞碟在头顶：谁都不动
	var counter: Node = main.ui.get_node_or_null("镇上买卖")
	if near() and main.player.tapped("interact"):
		if counter==null: _hand_it()
		else: counter.offer_handoff(her,_offer_text(),_hand_it)
	if counter!=null and counter.handoff==_hand_it: _show_jar()
	if _give >= 0.0: _giving(dt)
	elif _count >= 0.0:
		_count += dt
		if _count >= her.look.length("count"):
			_count = -1.0
			_joy = 0.0
			_release()
			her.startle(JOY, 0.0)
	elif _joy >= 0.0:
		var was := _joy
		_joy += dt
		if her._jolt.is_empty(): _joy = -1.0
		else:
			for beat: float in TAPS: if was < beat and _joy >= beat and main.player.feet().distance_to(her.position) < HEAR * 0.7 and _same_room(): law.sfx("jar_thump")
	queue_redraw()

func _giving(dt: float) -> void:
	var was := _give
	_give += dt
	if _contact:
		var p: CharacterBody2D = main.player
		if p.state != "ground" or absf(p.velocity.x)>2.0 or p.facing!= -her.facing or p.brim or main.busy or not _same_room():
			_contact = false
			_give = maxf(_give,TAKE[0])
		else:
			_show_jar()
	if was < TAKE[1] and _give >= TAKE[1]: law.sfx("pat")
	if was < TAKE[2] and _give >= TAKE[2]: law.sfx("jar_thump")      # 落进缸底
	for i in _paid: if _contact and was < PAY + 0.12 * i and _give >= PAY + 0.12 * i: law.sfx("pickup" if i == _paid - 1 else "pat")
	if _give < maxf(PAY + 0.12 * _paid + FLY, 2.2): return
	_give = -1.0
	_count = 0.0
	her.lead("count", her.facing)

func _release() -> void:
	her.led = {}
	her._next(her.IDLE)

func _exit_tree() -> void:
	if _alive() and (_give >= 0.0 or _count >= 0.0): _release()

# ================================================================ 画
func _on_her(p: Vector2) -> Vector2: return her.position + Vector2(p.x * her.facing, p.y) - position

func _arc(a: Vector2, b: Vector2, u: float) -> Vector2: return a.lerp(b, u) - Vector2(0, 40.0 * u * (1.0 - u))

func _jar(foot: Vector2, opacity := 1.0) -> void:
	draw_texture(JAR, foot.round() - Vector2(11,26), Color(1,1,1,opacity))

func _draw() -> void:
	if not _alive(): return
	if _give < 0.0:
		var counter: Node = main.ui.get_node_or_null("镇上买卖")
		if counter==null or counter.handoff!=_hand_it: return
	if _give < TAKE[0] or (_contact and _give >= PAY):
		var hand: Vector2 = main.player.look.bowl_at() if main.player.look.has_method("bowl_at") else Vector2.INF
		if hand.is_finite(): _palm = to_local(hand)
		elif _give < 0.0: return
	if _give < TAKE[0]: _jar(_palm)
	elif _give < TAKE[1]: _jar(_arc(_palm, _on_her(PALM), (_give - TAKE[0]) / FLY))
	elif _give < TAKE[2]:
		var tuck := smoothstep(TAKE[2]-0.3, TAKE[2], _give)
		_jar(_on_her(PALM.lerp(CRACK,tuck)), 1.0-smoothstep(0.7,1.0,tuck))
	if not _contact: return
	for i in _paid:
		var u: float = (_give - PAY - 0.12 * i) / FLY
		if u > 0.0 and u < 1.0: law._put_icon(self, "shard", _arc(_on_her(CRACK), _palm, u), 1.0 - smoothstep(0.85, 1.0, u))
