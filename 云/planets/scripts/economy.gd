extends RefCounted
## 《云》Steam 版的经济规则：两种钱、银行、买卖、偷、对方的反应、存档。纯规则，不画界面，不碰节点。
## 数据全在 data/economy.json，设计和理由在 ../云/docs/经济系统.md，自测在 economy_selftest.gd。
##
## 作者 12-09：「有货币，但玩家明面上看不见」「每件物品在每个地方有一个价值 1～5」；
## 作者 12-24：「我觉得可以有星际银行，就是可以兑换货币，这个星球就流行两种货币。」
## 作者 12-24 又定：钱是看得见的实物，不显示数字；砂岩星球「可以简单一些」；钱「是一个丰富世界的细节，不是重点」。
## 所以这里的规则比砂岩星球用到的多：撕通知、盖章、私下换钱、登记姓名、换帽子掀抽屉，它都不用，样板在 economy.json 的 later，留给后面的星球。
##
## 用法：
##   var eco := preload("res://planets/scripts/economy.gd").new()
##   eco.new_game("canyon", {"blue_stone": 1})
##   eco.react_item("cloth_seller", "blue_stone")              → 给他看一眼："eyes_lit"
##   eco.sell("cloth_seller", "blue_stone")                    → 卖给他，他拿陶片付
##   eco.buy("dage", "ration", {"coin": 1})                    → 买；第三个参数是玩家摆到台面上的东西，钱和东西可以混着摆
##   eco.exchange("bank", "gravel")                            → 银行换钱
## 会改东西的函数都返回 {"ok": bool, "why": 没成的原因, "react": 反应的名字, …}；ok 为 false 时什么都没动。
## why == "gift"：要给出去的是别人送的东西，先弹警告（返回里有 gifts），玩家点了确定再带 confirmed = true 调一次。
## 反应的名字用 line(人, 名字, 语言) 换成一句话。
##
## 偷来的：包里那一格带 "stolen": true。标记跟着东西走，离开你的包就没了：卖掉、换出去、用掉以后就跟你无关，换回来的是干净的。
## 被帝国警察抓到（作者 12-24 定：只扣下偷来的，摆在查人的桌上，能再偷回来；别的不丢、不重来）：
##   eco.seize("集市 鼓楼")                                    → 偷来的全拿走，摆到这张桌上，返回 {"ok", "taken": {物品: 个数}}
##   eco.on_table("集市 鼓楼")                                 → 桌上现在有什么 {物品: 个数}，顺序固定，照着摆就行
##   eco.take_back("集市 鼓楼", "jar")                         → 从桌上拿回一个，仍算偷来的（包满了返回 why = "bag_full"）
## 桌子的名字随便起，同一张桌一直用同一个就行；桌上的东西跟着存档走，离开星球再回来还在。人被送到哪儿不归这里管。
##
## 「点」：藏起来的价值，永远不给玩家看（show_numbers 打开才有数字）。一串陶片 1 点，一枚新钱 4 点。

signal changed                       # 包、钱、谁的摊子上少了什么，成了一笔就叫一声。main.gd 听见就存档

signal full                          # 装不下，整个退回去了。coat.gd 听见就让主角拉开大衣看一眼、摇摇头

const DATA := "res://planets/data/economy.json"
const LATE_MOST := 2                  # 同一个早上最多几家不出摊

var data: Dictionary
var s: Dictionary        # 全部状态，只有字典、数组、整数、字符串，可以直接存


func _init(d := {}) -> void:
	data = _ints(d if not d.is_empty() else JSON.parse_string(FileAccess.get_file_as_string(DATA)))


## JSON 读出来的数全是小数，换回整数
static func _ints(v: Variant) -> Variant:
	match typeof(v):
		TYPE_FLOAT:
			return int(v) if v == floorf(v) else v
		TYPE_ARRAY:
			return v.map(func(x): return _ints(x))
		TYPE_DICTIONARY:
			var out := {}
			for k in v: out[k] = _ints(v[k])
			return out
	return v


# ================================================================ 开局、换星球、存档
func new_game(planet: String, bag := {}) -> void:
	s = {"version": data.version, "planet": planet, "bag": [], "fuel": 0, "ink": data.stamp.ink, "places": {}}
	for id in bag: _put(id, bag[id])
	_land()


## 第一次到一颗星球，把那里的人和银行摆好；存档之后数据里新加的人也在这里补上
func _land() -> void:
	var p := planet()
	if not s.places.has(s.planet): s.places[s.planet] = {"people": {}}
	var here: Dictionary = s.places[s.planet]
	if not here.has("tables"): here.tables = {}
	for pid in p.get("people", {}):
		var who: Dictionary = p.people[pid]
		if not here.people.has(pid):
			here.people[pid] = {"purse": who.get("purse", {}).duplicate(), "stock": who.get("stock", {}).duplicate(),
				"carries": who.get("carries", {}).duplicate(), "bought": {}}
		# 老档也补进随身物。掏空后保留标记，读档、换星和早市都不能重领。
		var him: Dictionary = here.people[pid]
		# 旧档只补新货一次，卖光的旧货保持原样。
		if who.has("new_shelf") and not him.has("shelf_added"):
			for id in who.new_shelf:
				if not him.stock.has(id): him.stock[id] = who.stock[id]
			him.shelf_added = true
		if who.has("pocket") and not him.has("packed"):
			him.carries.merge(who.pocket)
			him["packed"] = true
	if p.get("bank") != null and not here.has("bank"):
		here.bank = {"drawer": p.bank.drawer.duplicate(), "notice": "up" if p.bank.get("notice", false) else "", "hat": "bank", "got": 0, "turn": 0}


## 换过货的那几家（pickings.json 的 ten_goods）：并进人的那张表，已经开了张的当场换上。extra 只给一回，记在 given 里，拿走就没了。law.gd 每次重摆都叫，叫几遍都一样
func restyle(pl: String, people: Dictionary) -> void:
	for pid: String in people:
		var want: Dictionary = _ints(people[pid])
		data.planets[pl].people[pid].merge(want, true)
		var him: Dictionary = s.places.get(pl, {}).get("people", {}).get(pid, {})
		if him.is_empty() or him.has("given"): continue
		him["given"] = want.get("extra", {}).duplicate()
		for id: String in him.given: him.carries[id] = int(him.carries.get(id, 0)) + int(him.given[id])
		if him.stock.is_empty(): continue                 # 刚给她偷光的，等明早
		for id: String in want.get("purse", {}): him.purse[id] = mini(int(him.purse.get(id, 0)), int(want.purse[id]))
		for id: String in want.get("stock", {}): him.stock[id] = maxi(int(him.stock.get(id, 0)), int(want.stock[id]))


## 天亮进货（睡醒的时候 day.gd 叫）：每个人的货和钱包，少了的补回数据里写的数，多的不动。
## 数据里 once 列着的不补：全星球就那么几件，拿走就没了。只能偷的（carries）也不动。收过几件（bought）清掉，第二天他接着收
func restock() -> void:
	if s.planet == "canyon":
		var counter: Dictionary = s.places.canyon.get("counter",{})
		for item in ["jar","clay_bowl"]: counter.erase("sale_"+item)
		counter.erase("supper")
		if counter.has("shipment"): counter.shipment.ready = true
	var once: Array = planet().get("once", [])
	var off: Array = planet().get("people", {}).keys().filter(func(q): return int(has(q).get("dry", 0)) > 0 and has(q).stock.is_empty())
	off.sort_custom(func(a, b): return int(has(a).dry) < int(has(b).dry))
	off = off.slice(0, LATE_MOST)                     # 三家都偷空了，最后那家照样来，免得早上整条街没人
	for pid in planet().get("people", {}):
		var him: Dictionary = has(pid)
		var dry: bool = pid in off
		him.erase("guarded")
		him.erase("dry")
		him.erase("late")
		if dry:                                       # 昨天被她偷光了：早上不出摊，货等他来了再补
			him["late"] = true
			him.bought.clear()
			continue
		_fill(pid, once)
		him.bought.clear()
	changed.emit()


func _fill(pid: String, once: Array) -> void:
	for box in ["stock", "purse"]:
		var full: Dictionary = who(pid).get(box, {})
		var now: Dictionary = has(pid)[box]
		for id in full:
			if not id in once: now[id] = maxi(int(now.get(id, 0)), int(full[id]))


## 货被她偷光了，记一笔（dry = 当天第几个偷空的）：明天早上他不出摊，晌午才来（law.gd 的 _late）。花钱买光的不记
func emptied(pid: String) -> void:
	if not has(pid).stock.is_empty(): return
	var n := 0
	for q in planet().get("people", {}): n = maxi(n, int(has(q).get("dry", 0)))
	has(pid)["dry"] = n + 1

## 今天还没来的
func late(pid: String) -> bool:
	return bool(s.places.get(s.planet, {}).get("people", {}).get(pid, {}).get("late", false))

## 来了：带着新货
func arrive(pid: String) -> void:
	has(pid).erase("late")
	_fill(pid, planet().get("once", []))
	changed.emit()


## 走：烧够了才飞得起来。通知被撕过的，走了以后会补贴一张新的（撕不下来）。
func travel(to: String) -> Dictionary:
	var need: int = planet().get("fuel_to_leave", 0)
	if not data.planets.has(to) or to == s.planet: return _no("nowhere")
	if s.fuel < need: return _no("no_fuel")
	s.fuel -= need
	var b := bank()
	if b.get("notice", "") == "gone": b.notice = "again"
	s.planet = to
	_land()
	return {"ok": true}


func to_save() -> Dictionary:
	return s.duplicate(true)


## 读档。数据里已经删掉的东西会丢掉，不会让游戏崩。存档坏了返回 false，原来的状态不动。
func from_save(d: Variant) -> bool:
	if typeof(d) != TYPE_DICTIONARY: return false
	for k in ["version", "planet", "bag", "fuel", "ink", "places"]:
		if not d.has(k): return false
	if not d.bag is Array or not d.places is Dictionary or not (d.version is float or d.version is int): return false
	if d.version > data.version or not data.planets.has(d.planet): return false
	s = _ints(d)
	s.bag = s.bag.filter(func(e): return e is Dictionary and data.items.has(e.get("id", "")) and e.get("n", 0) is int and e.n > 0)
	for pl in s.places.values():
		for box in pl.get("tables", {}).values():
			for id in box.keys():
				if not data.items.has(id): box.erase(id)
	_land()
	return true


# ================================================================ 查
func planet() -> Dictionary:
	return data.planets[s.planet]

func who(pid: String) -> Dictionary:
	return planet().get("people", {}).get(pid, {})

## 这个人现在的钱包（purse）、摊上的货（stock）、只能偷的（carries）、收过什么（bought）
func has(pid: String) -> Dictionary:
	return s.places[s.planet].people[pid]

func bank() -> Dictionary:
	return s.places[s.planet].get("bank", {})

func is_money(id: String) -> bool:
	return id in data.money

func is_local(pid: String) -> bool:
	return who(pid).get("kind") == "local"

## 包里有几个。gifts = true 时连别人送的也算
func count(id: String, gifts := true) -> int:
	var n := 0
	for e in s.bag:
		if e.id == id and (gifts or not e.has("from")): n += e.n
	return n

## 包里有几个是偷来的
func count_stolen(id: String) -> int:
	return s.bag.reduce(func(a, e): return a + (e.n if e.id == id and e.has("stolen") else 0), 0)

## 包里所有偷来的 {物品: 个数}，顺序固定
func stolen() -> Dictionary:
	var box := {}
	for e in s.bag:
		if e.has("stolen"): box[e.id] = e.n
	return _in_order(box)

func capacity() -> int:
	var counter: Dictionary = s.places.get("canyon",{}).get("counter",{})
	return int(data.bag.slots)+(2 if counter.get("lining",false) else 0)

func slots_used() -> int:
	var n := 0
	var piles := {}                              # 偷来的和干净的叠在一起算，不多占格子
	for e in s.bag:
		if e.has("from"): n += 1
		else: piles[e.id] = piles.get(e.id, 0) + e.n
	for id in piles: n += ceili(float(piles[id]) / data.bag.stack.get(id, 1))
	return n

func text(d: Dictionary, lang := "zh") -> String:
	return d.get(lang, d.get("zh", ""))

func item_name(id: String, lang := "zh") -> String:
	return text(data.items[id].name, lang)

## 反应换成一句话。pid 写 "bag" 就是包自己的提示（警告、放不下）
func line(pid: String, react: String, lang := "zh") -> String:
	var set_: Dictionary = data.lines["bag"] if pid == "bag" else data.lines["local" if is_local(pid) else "official"]
	return text(set_.get(react, data.lines.bag.get(react, {})), lang)

## 物品描述下面那几行「了解到的信息」。flags 传游戏自己的 flag 表
func learned(id: String, flags: Dictionary, lang := "zh") -> Array:
	return data.items[id].get("learn", []).filter(func(l): return flags.get(l.flag, false)).map(func(l): return text(l, lang))

## 他愿意为这件东西出几点（0 = 不要）。already：这一次已经摆了几件同样的
## 同一样东西收过一件就少出 1 点，收够 max 件就不要了：同一个人不能反复卖
func bid(pid: String, id: String, already := 0) -> int:
	var w := who(pid)
	if w.is_empty() or not is_local(pid) or is_money(id): return 0
	var base: int = data.items[id].get("value", {}).get(s.planet, 0) + w.get("likes", {}).get(id, 0)     # 别人不要的，也可能有一个人喜欢
	if base == 0: return 0
	var seen: int = has(pid).bought.get(id, 0) + already
	if seen >= w.get("max", {}).get(id, data.want_max): return 0
	return maxi(0, mini(5, base) - seen)

## 他要几点才肯卖。比他收的时候多 1 点，所以在同一颗星球上倒手不赚
func ask(pid: String, id: String) -> int:
	return who(pid).get("asks", {}).get(id, data.items[id].get("value", {}).get(s.planet, 0) + 1)

## 摆出来的这一堆，他觉得值几点。返回 {"pts", "refused": [他不收的]}
func worth(pid: String, give: Dictionary) -> Dictionary:
	var pts := 0
	var refused := []
	for id in give:
		for i in give[id]:
			var v: int = who(pid).takes.get(id, 0) if is_money(id) else bid(pid, id, i)
			if v == 0:
				if not id in refused: refused.append(id)
			pts += v
	return {"pts": pts, "refused": refused}

## 给他看一件东西：不要 / 一般 / 可以 / 多看两眼 / 眼睛亮了
func react_item(pid: String, id: String) -> String:
	if is_money(id): return "nod" if who(pid).takes.has(id) else "refused"
	return ["shrug", "frown", "frown", "nod", "look_twice", "eyes_lit"][bid(pid, id)]

## 买东西时台面上摆了这些，他的脸色：refused 有他不收的 / far 差得远 / near 差一点 / deal 行 / too_much 给多了
func react_offer(pid: String, id: String, give: Dictionary) -> String:
	var w := worth(pid, give)
	if not w.refused.is_empty(): return "refused"
	var over: int = w.pts - ask(pid, id)
	if over < 0: return "near" if over == -1 else "far"
	return "too_much" if over >= 2 else "deal"

## 包里的东西全摆上够不够买。ok = 不动别人送的也够；with_gifts = 连别人送的算上才够
func can_pay(pid: String, id: String) -> Dictionary:
	var pts := [0, 0]
	for g in 2:
		var all := {}
		for e in s.bag:
			if g == 1 or not e.has("from"): all[e.id] = all.get(e.id, 0) + e.n
		pts[g] = worth(pid, all).pts
	var need := ask(pid, id)
	return {"ok": pts[0] >= need, "with_gifts": pts[1] >= need}

## 只用钱买，该摆多少出来：先用本地钱，不够再看新钱，不动别人送的。返回的直接交给 buy()；买不起、他没在卖，都是空的
func cash_for(pid: String, id: String) -> Dictionary:
	if has(pid).stock.get(id, 0) < 1: return {}
	var kinds: Array = data.money.filter(func(m): return who(pid).takes.has(m))
	for m in kinds:
		var n := ceili(float(ask(pid, id)) / who(pid).takes[m])
		if n > 0 and count(m, false) >= n: return {m: n}
	return {}

## 价钱的字。默认空的（玩家看不见数），show_numbers 打开才有
func price_tag(pid: String, id: String) -> String:
	return str(ask(pid, id)) if data.show_numbers else ""


# ================================================================ 买、卖
## 买：give 是玩家摆出来的 {物品: 个数}，钱和东西能混着摆。给多了，本地人用陶片找零，窗口不找
func buy(pid: String, id: String, give: Dictionary, confirmed := false) -> Dictionary:
	var stock: Dictionary = has(pid).stock
	if stock.get(id, 0) < 1: return _no("not_selling")
	var react := react_offer(pid, id, give)
	if react in ["refused", "far", "near"]: return _no(react, {"refused": worth(pid, give).refused})
	var bad := _check(give, confirmed)
	if not bad.is_empty(): return bad
	var over: int = worth(pid, give).pts - ask(pid, id)
	var back := {}
	var small = planet().get("change")
	if is_local(pid) and small != null and over > 0:
		var n := mini(floori(float(over) / who(pid).takes[small]), has(pid).purse.get(small, 0))
		if n > 0: back = {small: n}
	return _do(func():
		s["paid"] = true
		_hand_over(pid, give)
		_add(stock, id, -1)
		_put(id, 1)
		for m in back:
			_add(has(pid).purse, m, -back[m])
			_put(m, back[m])
		, {"react": react, "change": back})

## 卖一件。平时付陶片；want_coin = 要新钱：只有他真想要（5 点）才肯动那一枚交税的钱
func sell(pid: String, id: String, want_coin := false, confirmed := false) -> Dictionary:
	var pts := bid(pid, id)
	if pts == 0: return _no("refused")
	var purse: Dictionary = has(pid).purse
	var pay := {}
	if want_coin:
		if pts < 5: return _no("keep_coin")
		if purse.get("coin", 0) < 1: return _no("broke")
		pay.coin = 1
		pts -= who(pid).takes.coin
	var small: String = planet().change
	var n := floori(float(pts) / who(pid).takes[small])
	if n > purse.get(small, 0): return _no("broke")
	if n > 0: pay[small] = n
	var bad := _check({id: 1}, confirmed)
	if not bad.is_empty(): return bad
	return _do(func():
		_hand_over(pid, {id: 1})
		for m in pay:
			_add(purse, m, -pay[m])
			_put(m, pay[m])
		, {"react": "deal", "paid": pay})


# ================================================================ 换钱
## where："bank" 或者某个人。现在能用的换法（撕了通知、盖了章以后会多出来）
func rates(where: String) -> Array:
	var list: Array = planet().bank.rates if where == "bank" else who(where).get("swaps", [])
	var now := "notice_gone" if bank().get("notice", "") == "gone" else "normal"
	return list.filter(func(r): return r.when in ["any", now])

## 柜台上怎么摆给玩家看：左边一堆，右边几枚。label 只有 show_numbers 打开才有字
func rate_piles(r: Dictionary) -> Dictionary:
	return {"give": {r.give: r.n}, "get": {r.get("get"): r.m}, "label": "%d → %d" % [r.n, r.m] if data.show_numbers else ""}

## 换 times 次。银行的钱从抽屉里出，抽屉空了就没有了
func exchange(where: String, rate_id: String, times := 1, confirmed := false) -> Dictionary:
	var found := rates(where).filter(func(r): return r.id == rate_id)
	if found.is_empty() or times < 1: return _no("refused")
	var at_bank := where == "bank"
	if at_bank and bank().hat != "bank": return _no("other_hat")
	var r: Dictionary = found[0]
	var out: String = r.get("get")
	var box: Dictionary = bank().drawer if at_bank else has(where).purse
	if box.get(out, 0) < r.m * times: return _no("drawer_empty" if at_bank else "broke")
	var give := {r.give: r.n * times}
	var bad := _check(give, confirmed)
	if not bad.is_empty(): return bad
	var res := _do(func():
		_take(give)
		if not at_bank: _add(box, r.give, r.n * times)      # 银行收的陶片倒在后院当碎石，不再出来
		_add(box, out, -r.m * times)
		_put(out, r.m * times)
		if at_bank:
			bank().got += r.m * times
			if r.id == "old_board" and planet().bank.get("queue", false): _queue(r, times)
		, {"react": "deal"})
	if res.ok and at_bank: res.ask_name = bank().got >= planet().bank.get("ask_name_at", 999)     # 换多了要登记姓名（逃犯！）
	return res

## 撕了通知，全村也来换：玩家换一次，后面排队的人也换一次，轮流来
func _queue(r: Dictionary, times: int) -> void:
	var locals: Array = planet().people.keys().filter(func(p): return is_local(p))
	var b := bank()
	for i in times:
		for k in locals.size():
			var pid: String = locals[(b.turn + k) % locals.size()]
			var purse: Dictionary = has(pid).purse
			if purse.get(r.give, 0) < r.n or b.drawer.get(r.get("get"), 0) < r.m: continue
			_add(purse, r.give, -r.n)
			_add(b.drawer, r.get("get"), -r.m)
			_add(purse, r.get("get"), r.m)
			b.turn = (b.turn + k + 1) % locals.size()
			break


## 柜台只在开局检查。一次摸包里可以冒险再拿，离开后店主会护着包到明早。
func guarding(pid: String) -> bool:
	return bool(has(pid).get("guarded", false))

func guard_pocket(pid: String, notify := true) -> void:
	if not who(pid).has("pocket") or guarding(pid): return
	has(pid)["guarded"] = true
	# 空手被抓也要触发存档。得手则由 _do 在验过容量后统一通知。
	if notify: changed.emit()


# ================================================================ 小偷的办法
## 他身上有什么能偷：钱包、摊上的货、随身的东西。给偷窃小游戏摆进包里用，w 重量，v 藏着的价值
func steal_list(pid: String) -> Array:
	var out := []
	for part in ["purse", "stock", "carries"]:
		for id in has(pid)[part]:
			var v: int = who(pid).takes.get(id, 1) if is_money(id) else data.items[id].get("value", {}).get(s.planet, 0)
			out.append({"id": id, "n": has(pid)[part][id], "w": data.items[id].weight, "v": clampi(v, 0, 5)})
	return out

## 偷到手（小游戏成功以后调）。偷走的就是他真有的，他的钱包也真的空了
func steal(pid: String, id: String, n := 1) -> Dictionary:
	for part in ["purse", "stock", "carries"]:
		var box: Dictionary = has(pid)[part]
		if n > 0 and box.get(id, 0) >= n:
			return _do(func():
				_add(box, id, -n)
				_put(id, n, true)
				guard_pocket(pid, false)
				, {})
	return _no("not_there")

## 被帝国警察抓到：偷来的全扣下，摆到 table 这张桌上。没偷东西也算成功，taken 是空的
## only：只扣这一样、只扣一件，别的留着（law.gd：布裹着偷来的）
func seize(table: String, only := "") -> Dictionary:
	var taken := stolen()
	if only != "" and not taken.is_empty() and count(only) > 0:      # 布就是布，偷的、买的、换的都裹得住。有偷来的先收偷来的
		taken = {only: 1}
		var mine: Array = s.bag.filter(func(e): return e.id == only)
		var theirs: Array = mine.filter(func(e): return e.has("stolen"))
		(mine if theirs.is_empty() else theirs)[0].n -= 1
		s.bag = s.bag.filter(func(e): return e.n > 0)
	else: s.bag = s.bag.filter(func(e): return not e.has("stolen"))
	var tables: Dictionary = s.places[s.planet].tables
	if not taken.is_empty() and not tables.has(table): tables[table] = {}
	for id in taken: _add(tables[table], id, taken[id])
	if not taken.is_empty(): changed.emit()
	return {"ok": true, "taken": taken}

## 这张桌上现在有什么 {物品: 个数}，顺序固定，读档以后也一样。拿到的是一份抄本，改它没用
func on_table(table: String) -> Dictionary:
	return _in_order(s.places[s.planet].tables.get(table, {}))

## 从桌上偷回来。还算偷来的，再被抓到还会扣下
func take_back(table: String, id: String, n := 1) -> Dictionary:
	if n < 1 or on_table(table).get(id, 0) < n: return _no("not_there")
	return _do(func():
		var tables: Dictionary = s.places[s.planet].tables
		_add(tables[table], id, -n)
		if tables[table].is_empty(): tables.erase(table)
		_put(id, n, true)
		, {})

## 税吏换帽子：bank = 坐在银行这边，tax = 转过去收税（这时抽屉没人看）
func set_hat(hat: String) -> void:
	assert(hat in ["bank", "tax"])
	bank().hat = hat

func rob_drawer(n := 1) -> Dictionary:
	if bank().hat == "bank": return _no("watching")
	if n < 1 or bank().drawer.get("coin", 0) < n: return _no("not_there")
	return _do(func():
		_add(bank().drawer, "coin", -n)
		_put("coin", n, true)
		, {})

## 撕通知（银行数据里写了 notice 的星球才有）。只能撕一次，补贴的那张撕不下来
func tear_notice() -> Dictionary:
	if bank().get("notice", "") != "up": return _no("not_there")
	return _do(func():
		bank().notice = "gone"
		_put("notice", 1, true)
		, {})

## 盖章：陶片 → 有效的陶片，税单 → 已缴。墨是有数的
func stamp(id: String, confirmed := false) -> Dictionary:
	if count(data.stamp.tool) < 1 or not data.stamp.makes.has(id): return _no("not_there")
	if s.ink < 1: return _no("no_ink")
	var bad := _check({id: 1}, confirmed)
	if not bad.is_empty(): return bad
	var hot := count_stolen(id) > 0              # 盖了章还是那件东西，标记不变
	return _do(func():
		_take({id: 1})
		_put(data.stamp.makes[id], 1, hot)
		s.ink -= 1
		, {})


## 小职员自己拿着章，把她包里能盖的全盖一回。不费墨、不用章在包里
func stamp_all() -> Dictionary:
	return _do(func():
		for id: String in data.stamp.makes:
			for hot: bool in [false, true]:
				var n := 0
				for e in s.bag: if e.id == id and not e.has("from") and e.has("stolen") == hot: n += int(e.n)
				if n == 0: continue
				s.bag = s.bag.filter(func(e): return not (e.id == id and not e.has("from") and e.has("stolen") == hot))
				_put(data.stamp.makes[id], n, hot)
		, {})

# ================================================================ 包
## 别人送的：记下谁送的、当时说的话。卖、换、烧、丢之前都会先警告
func gift(id: String, from: Dictionary, quote: Dictionary) -> Dictionary:
	return _do(func(): s.bag.append({"id": id, "n": 1, "from": from, "quote": quote}), {})

## 路上随便捡的（碎陶片）。不值钱，只能烧，所以不怕捡多
func pick_free(id: String, n := 1) -> Dictionary:
	if n < 1 or not id in planet().get("free", []): return _no("not_there")
	return _do(func(): _put(id, n), {})

## 捡起地上摆着的一件（桥底下那只罐子）
func find(id: String) -> Dictionary:
	return _do(func(): _put(id, 1), {})

## 买不起，他把卖不掉的给她：没偷过他、在这儿花过钱的才有，一家一回（spared）。不动他摊上的货
func can_spare(pid: String) -> bool:
	return bool(s.get("paid", false)) and is_local(pid) and not has(pid).has("spared")

func spare(pid: String, id: String) -> Dictionary:
	if not can_spare(pid): return _no("not_there")
	return _do(func():
		has(pid)["spared"] = true
		_put(id, 1)
		, {})

## 拿一件换一件：他写了 swaps 的才肯。能换返回 [给他什么, 换到什么]，不能是空的
func can_swap(pid: String) -> Array:
	var all: Dictionary = who(pid).get("swaps", {})
	for id in all: if count(id, false) > 0 and has(pid).stock.get(all[id], 0) > 0: return [id, all[id]]
	return []

func swap(pid: String) -> Dictionary:
	var q := can_swap(pid)
	if q.is_empty(): return _no("not_there")
	return _do(func():
		_take({q[0]: 1})
		_add(has(pid).stock, q[1], -1)
		_put(q[1], 1)
		, {"got": q[1]})

## 烧：什么都能烧，越重火越旺（作者 12-09：只要是物品，都能烧）
func burn(id: String, n := 1, confirmed := false) -> Dictionary:
	var bad := _check({id: n}, confirmed)
	if not bad.is_empty(): return bad
	return _do(func():
		_take({id: n})
		s.fuel += data.items[id].weight * n
		, {})

## 看包时挑到第 k 条里的一个，烧掉（brazier.gd）。烧哪条就是哪条，偷来的、别人送的都不会拿错。gone = 这一条烧完了。weigh = false：火盆已经满了，东西照烧，斤两不加
func burn_at(k: int, confirmed := false, weigh := true) -> Dictionary:
	if k < 0 or k >= s.bag.size(): return _no("not_enough")
	var e: Dictionary = s.bag[k]
	if e.has("from") and not confirmed: return _no("gift", {"gifts": [e]})
	var last: bool = int(e.n) <= 1
	var w: int = data.items[e.id].weight
	return _do(func():
		if last: s.bag.remove_at(k)
		else: s.bag[k].n -= 1
		if weigh: s.fuel += w
		, {"gone": last})

## 当场被逮住：东西还回他那儿
func put_back(pid: String, id: String, n := 1) -> Dictionary:
	if n < 1 or count(id, false) < n: return _no("not_enough")
	return _do(func():
		_take({id: n})
		_add(has(pid).stock, id, n)
		, {})

func drop(id: String, n := 1, confirmed := false) -> Dictionary:
	var bad := _check({id: n}, confirmed)
	if not bad.is_empty(): return bad
	return _do(func(): _take({id: n}), {})


## 看包时把第 k 条里的一个放到地上（coat.gd）。放哪条就是哪条，偷来的、别人送的都不会拿错。what = 放下的那一个，gone = 这一条放空了
func lay(k: int) -> Dictionary:
	if k < 0 or k >= s.bag.size(): return _no("not_enough")
	var one: Dictionary = s.bag[k].duplicate(true)
	one.erase("n")
	var last: bool = int(s.bag[k].n) <= 1
	return _do(func():
		if last: s.bag.remove_at(k)
		else: s.bag[k].n -= 1
		, {"what": one, "gone": last})

## 从地上捡回来：原来是偷来的、别人送的，还是
func lift_up(what: Dictionary) -> Dictionary:
	if not data.items.has(what.get("id", "")): return _no("not_there")
	return _do(func():
		if what.has("from"): s.bag.append(_ints({"id": what.id, "n": 1, "from": what.from, "quote": what.get("quote", {})}))
		else: _put(what.id, 1, what.has("stolen"))
		, {})

# ================================================================ 里面用的
func _no(why: String, more := {}) -> Dictionary:
	var out := {"ok": false, "why": why, "react": why}
	out.merge(more)
	return out

## 包里够不够；要动到别人送的，没确认就拦下来
func _check(give: Dictionary, confirmed: bool) -> Dictionary:
	var gifts := []
	for id in give:
		if give[id] < 1 or count(id) < give[id]: return _no("not_enough")
		var short: int = give[id] - count(id, false)
		for e in s.bag:
			if short > 0 and e.id == id and e.has("from"):
				gifts.append(e)
				short -= 1
	return {} if gifts.is_empty() or confirmed else _no("gift", {"gifts": gifts})

## 先做，做完包装不下就整个退回去：要么全成，要么什么都没动
func _do(work: Callable, result: Dictionary) -> Dictionary:
	var before := s.duplicate(true)
	var used := slots_used()
	work.call()
	if slots_used() > maxi(used, capacity()):
		s = before
		full.emit()
		return _no("bag_full")
	result.ok = true
	changed.emit()
	return result

## 东西交给他：钱进钱包，东西上他的摊（后悔了能买回来，也能偷回来）
func _hand_over(pid: String, give: Dictionary) -> void:
	_take(give)
	for id in give:
		if is_money(id):
			_add(has(pid).purse, id, give[id])
		else:
			_add(has(pid).stock, id, give[id])
			_add(has(pid).bought, id, give[id])

func _put(id: String, n: int, stolen := false) -> void:
	for e in s.bag:
		if e.id == id and not e.has("from") and e.has("stolen") == stolen:
			e.n += n
			return
	s.bag.append({"id": id, "n": n, "stolen": true} if stolen else {"id": id, "n": n})

## 从包里拿走：先出手偷来的，再拿普通的，不够才动别人送的（_check 已经问过了）
func _take(give: Dictionary) -> void:
	for id in give:
		var left: int = give[id]
		for turn in 3:
			for e in s.bag:
				if left > 0 and e.id == id and turn == (2 if e.has("from") else 0 if e.has("stolen") else 1):
					var k := mini(left, e.n)
					e.n -= k
					left -= k
	s.bag = s.bag.filter(func(e): return e.n > 0)

## 照 economy.json 里 items 的先后排好（存档读回来，字典的顺序会变）
func _in_order(box: Dictionary) -> Dictionary:
	var out := {}
	for id in data.items:
		if box.has(id): out[id] = box[id]
	return out

static func _add(box: Dictionary, id: String, n: int) -> void:
	box[id] = box.get(id, 0) + n
	if box[id] <= 0: box.erase(id)
