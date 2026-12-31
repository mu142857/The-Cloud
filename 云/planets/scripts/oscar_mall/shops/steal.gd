extends Node
## 金融街的偷窃：开的就是 planets/scripts/steal_game.gd，这里替它演「街上的 law」，把这家店的包、话、脸、手装成一包（kit）递进去。
## 东西先攥在这儿，出来了才算数：抓个正着就全还回去；带出来的进身上（stash.gd，记成偷来的），现钱直接进 fare.gd。
signal over(how: String, took: Array, felt: int)      # 怎么收的场（end_quit、end_all、end_time、caught）、带出来什么、被他摸到几次

const GAME := preload("res://planets/scripts/steal_game.gd")
const SAID := preload("res://planets/scripts/steal_text.gd")
const BOOK := preload("res://planets/scripts/oscar_mall/shops/book.gd")
const BUST := preload("res://planets/scripts/oscar_mall/shops/bust.gd")
const STASH := preload("res://planets/scripts/oscar_mall/shops/stash.gd")
const FARE := preload("res://planets/scripts/oscar_metro/fare.gd")
## 开场走神几成：他看不见你的时候 / 他正看着你
const ATTN := {"blind": 0.95, "stare": 0.42}

## steal_game.gd 问街上的那几样
class Street:
	var newlook := true                      # 手套、袖子用新画面那套
	var lang := 0
	var cam: Node2D
	var air: Node = null
	var part := ""

## steal_game.gd 问包里有什么、偷到了记哪儿
class Pocket:
	var data := {"items": {}}
	var s := {"places": {}}
	var things: Array = []
	var took: Array = []
	var name := {}

	func who(_id: String) -> Dictionary:
		return {"name": name}

	func steal_list(_id: String) -> Array:
		return things

	func is_money(id: String) -> bool:
		return BOOK.thing(id).has("cash")

	func steal(_who: String, id: String) -> Dictionary:
		took.append(id)
		return {"ok": true}

	func guard_pocket(_id: String) -> void:
		pass

var id := ""
var game: Control
var main := Street.new()
var eco := Pocket.new()
var pickings: Node = null


## on_top：把界面放到黑幕底下（shops.gd 的 _on_top）
func start(k: String, blind: bool, cam: Node2D, on_top: Callable) -> void:
	name = "偷窃"
	id = k
	var q: Dictionary = BOOK.shop(k).steal
	main.lang = maxi(0, BOOK.LANGS.find(I18n.lang))
	main.cam = cam
	eco.name = _dict(BOOK.shop(k).who)
	var icons := {}
	var at := {}
	for i in (q.things as Array).size():
		var t: String = q.things[i]
		if STASH.gone_from(k).has(t) or STASH.taken.has(t):
			continue
		var how: Dictionary = BOOK.thing(t)
		eco.things.append({"id": t, "n": 1, "w": int(how.w), "v": int(how.get("cash", how.get("pawn", 0)))})
		eco.data.items[t] = {"name": _dict(how.name)}
		icons[t] = BOOK.pic(BOOK.ART + "货_%s.png" % t)
		at[t] = Vector2(q.spots[i][0], q.spots[i][1])
	game = GAME.new()
	game.name = "偷窃界面"
	game.law = self
	game.owner_id = k
	game.cue = "blind" if blind else "stare"
	game.first_attn = ATTN[game.cue]
	game.rule = _rule(q)
	game.kit = {
		"talk": _talk(q.chat), "mutter": _row(q.chat.mutter), "strict": true,
		"tex": {"bag_inside": BOOK.pic(BOOK.ART + "偷/%s/包.png" % k), "reach": BOOK.pic(BOOK.ART + "偷/%s/手.png" % k)},
		"items": icons, "at": at,
		"straps": (q.straps as Array).map(func(r: Array) -> Rect2: return Rect2(r[0], r[1], r[2], r[3])),
		"face": BUST.new(k),
	}
	game.closed.connect(_closed)
	on_top.call(game)
	game.open()


## 偷到一半换了语言：已经说出口的那句不动，后面的都换
func relang() -> void:
	main.lang = maxi(0, BOOK.LANGS.find(I18n.lang))
	SAID.lang = main.lang


## 一碰就响的写在东西上，几秒、手什么时候伸进来写在店上
func _rule(q: Dictionary) -> Dictionary:
	var out: Dictionary = (q.rule as Dictionary).duplicate(true)
	var noise := {}
	for t: String in q.things:
		if BOOK.thing(t).has("noise"):
			noise[t] = float(BOOK.thing(t).noise)
	out["noise"] = noise
	return out


## 数据里一句是中、英、法，偷窃界面那边是英、中、法。弯引号换成直的（英法文里它占一个汉字宽）
static func _row(t: Array) -> Array:
	var plain := func(s: String) -> String: return s.replace("’", "'").replace("“", "\"").replace("”", "\"").replace("…", "...")
	return [plain.call(t[1]), t[0], plain.call(t[2])]


static func _dict(t: Array) -> Dictionary:
	return {"zh": t[0], "en": _row(t)[0], "fr": _row(t)[2]}


static func _answer(o: Array) -> Dictionary:
	var out := {"t": _row(o[0]), "r": _row(o[1]), "d": float(o[2]), "act": "show" if float(o[2]) > 0.0 else "listen"}
	if o.size() > 3:
		out["inspect"] = str(o[3])
	return out


static func _talk(c: Dictionary) -> Dictionary:
	var out := {"questions": [], "topics": (c.topics as Array).map(_answer), "take": [_row(c.caught)], "lose": (c.feel as Array).map(_row), "reach": (c.look as Array).map(_row)}
	for k: String in ["feel", "done", "free"]:
		out[k] = (c[k] as Array).map(_row)
	for i in (c.ask as Array).size():
		out.questions.append({"id": "q%d" % i, "q": _row(c.ask[i][0]), "opts": (c.ask[i][1] as Array).map(_answer)})
	return out


func _closed() -> void:
	var how: String = game._end
	var felt: int = game._touched
	game.queue_free()
	game = null
	if how == "caught":
		eco.took.clear()
	for t: String in eco.took:
		STASH.steal(id, t)
		if eco.is_money(t):
			FARE.pay(-int(BOOK.thing(t).cash))
	over.emit(how, eco.took, felt)


func _exit_tree() -> void:
	if is_instance_valid(game):
		game.queue_free()
