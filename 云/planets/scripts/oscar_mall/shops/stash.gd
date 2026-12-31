extends RefCounted
## 身上有什么：金融街买来的、偷来的。背包（oscar_bag.gd）画的、典当行收的，问的都是这里。
## 和演示余额一样只活在这次开游戏里，不碰存档。钱不在这儿，钱只走 oscar_metro/fare.gd。
const BOOK := preload("res://planets/scripts/oscar_mall/shops/book.gd")

static var bought := {}               # 东西 → 几样
static var stolen := {}               # 同一样东西，买的和偷的分开记：保安只收偷来的
static var taken := {}                # 只有一件的东西，已经到过手
static var card := 0                  # 会员卡还能用几次


static func add(id: String, hot := false) -> void:
	var where := stolen if hot else bought
	where[id] = int(where.get(id, 0)) + 1
	if BOOK.thing(id).get("once", false):
		taken[id] = true
	if id == "member":
		card = int(BOOK.thing(id).times)


## 先交偷来的那件。
static func drop(id: String) -> bool:
	for where: Dictionary in [stolen, bought]:
		if where.has(id):
			where[id] = int(where[id]) - 1
			if int(where[id]) <= 0:
				where.erase(id)
			return true
	return false


static func count(id: String) -> int:
	return int(bought.get(id, 0)) + int(stolen.get(id, 0))


## 典当行收的：一件一格，偷来的排前面。会员卡、现钱不收。
static func pawnable() -> Array[String]:
	var out: Array[String] = []
	for where: Dictionary in [stolen, bought]:
		for id: String in where:
			if BOOK.thing(id).has("pawn"):
				for i in int(where[id]):
					out.append(id)
	return out


## 买这样东西实际付多少。会员打九十九折，一次最多省 99。
static func price(id: String) -> int:
	var tag := int(BOOK.thing(id).tag)
	if card <= 0 or id == "member":
		return tag
	var how: Dictionary = BOOK.thing("member")
	return tag - mini(int(how.cap), int(tag * float(how.off)))


## 付完钱叫一次：这一单真的省到了才算用掉一次。
static func punch(id: String) -> void:
	if price(id) < int(BOOK.thing(id).tag):
		card -= 1
		if card <= 0:
			bought.erase("member")


## 给背包的格子，写法和律师袍那条一样（名字依次是 英、中、法）。按 E 看一句关于它的话。
static func rows(look: Callable) -> Array:
	var out := []
	for where: Dictionary in [stolen, bought]:
		for id: String in where:
			var n: Array = BOOK.thing(id).name
			var mine := where
			out.append({
				"id": id, "name": [n[1], n[0], n[2]], "use": ["", "", ""], "undo": ["", "", ""], "n": int(where[id]), "hot": is_same(where, stolen),
				"have": func() -> bool: return mine.has(id),
				"on": func() -> bool: return false,
				"act": func() -> void: look.call(id),
			})
	return out


## 自测用：清空。
static func clear() -> void:
	bought.clear()
	stolen.clear()
	taken.clear()
	card = 0
