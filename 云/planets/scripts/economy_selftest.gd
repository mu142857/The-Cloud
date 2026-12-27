extends SceneTree
## 经济规则的自测（headless，不开窗口）：
##   tools/economy_test.sh
## 分两份同时跑：now = 砂岩星球现在的样子（平常买卖）；later = 用样板星球顶替它，测留给后面星球的招（economy.json 的 later）。
## 两份的最后一行都是 ECO PASS … fails=0 才算过；没有这一行 = 没跑完，也算没过。
##
## 查五件事：1 数据没写错、三语齐全；2 没有能无限赚钱的兑换圈；3 没钱时总能往前走；4 存档读回来一样；5 各条规则和砂岩星球的例子。
## 第 2 件用三种办法互相印证：算汇率圈、算每样东西倒手赚不赚、让机器人拼命赚到赚不动为止。
## 每种检查都先故意放一个坏数据进去，确认它真的查得出来。

const Eco := preload("res://planets/scripts/economy.gd")
const LANGS := ["zh", "en", "fr"]

var later := false       # true = 换上 economy.json 里 later 的样板星球，测留给后面星球的招
var checks := 0
var fails := 0
var rng := RandomNumberGenerator.new()


func _init() -> void:
	rng.seed = 20261224
	later = "--later" in OS.get_cmdline_user_args()
	for part in [_data, _loops, _robots, _never_stuck, _save, _police] + ([_two_planets, _rules] if later else [_simple, _story]):
		var t0 := Time.get_ticks_msec()
		part.call()
		print("ECO 用时 %s %.1f 秒" % [part.get_method(), (Time.get_ticks_msec() - t0) / 1000.0])
	print("ECO %s checks=%d fails=%d" % ["PASS" if fails == 0 else "FAIL", checks, fails])
	quit(0 if fails == 0 else 1)


func ok(cond: bool, what: String) -> void:
	checks += 1
	if not cond:
		fails += 1
		print("FAIL ", what)


## 现在要测的那份数据
func _d() -> Dictionary:
	var d: Dictionary = Eco.new().data
	if later:
		d.planets.canyon = d.later.planet
		for id in d.later.value: d.items[id].value.canyon = d.later.value[id]
	return d

## 故意把一样东西卖便宜，看查不查得出来
func _cheap(d: Dictionary) -> void:
	if later: d.planets.canyon.people.clerk.asks.clean_water = 3
	else: d.planets.canyon.people.cloth_seller.asks = {"cloth": 1}


# ================================================================ 1 数据
func _data() -> void:
	var e := Eco.new(_d())
	var d: Dictionary = e.data
	var n := _langs(d, "")
	ok(n >= 80, "三语的字只找到 %d 组" % n)
	for id in d.items:
		var it: Dictionary = d.items[id]
		ok(it.has("name") and it.has("desc"), "%s 没有名字或描述" % id)
		ok(it.weight in range(1, 6), "%s 重量不在 1～5" % id)
		for p in it.get("value", {}):
			ok(d.planets.has(p) and it.value[p] in range(1, 6), "%s 在 %s 的价值不对" % [id, p])
	var ids := func(box: Dictionary, at: String) -> void:
		for id in box: ok(d.items.has(id), "%s 写了没有的东西 %s" % [at, id])
	for p in d.planets:
		var pl: Dictionary = d.planets[p]
		ok(pl.has("name"), "%s 没有名字" % p)
		if pl.get("todo", false): continue
		for pid in pl.people:
			var w: Dictionary = pl.people[pid]
			ok(w.has("name") and w.kind in ["local", "official"], "%s 没名字或身份" % pid)
			for part in ["takes", "purse", "stock", "asks", "carries", "likes", "max"]: ids.call(w.get(part, {}), pid)
			for k in w.takes: ok(k in d.money, "%s 的 takes 里 %s 不是钱" % [pid, k])
			if w.kind == "local": ok(w.takes.has(pl.change), "%s 不收找零用的钱" % pid)
		for r in pl.bank.rates:
			ids.call({r.give: 1, r["get"]: 1}, "银行 " + r.id)
			ok(pl.bank.rate_words.has(r.id), "汇率 %s 没有说明" % r.id)
	for react in ["shrug", "frown", "nod", "look_twice", "eyes_lit", "refused", "far", "near", "deal", "too_much", "broke", "keep_coin"]:
		ok(d.lines.local.has(react), "本地人缺反应 " + react)
	for react in ["shrug", "refused", "far", "near", "deal", "too_much", "drawer_empty", "other_hat", "watching", "ask_name"]:
		ok(d.lines.official.has(react), "窗口缺反应 " + react)
	ok(not d.show_numbers, "默认不该显示数字")
	# 查得出来吗：删掉一句法语
	var bad: Dictionary = d.duplicate(true)
	bad.items.coin.name.erase("fr")
	ok(_missing(bad).size() == 1, "故意删一句法语，没查出来")


func _langs(v: Variant, at: String) -> int:
	for m in _missing(v): ok(false, "缺字 " + m)
	return _count_texts(v)

func _count_texts(v: Variant) -> int:
	if typeof(v) == TYPE_DICTIONARY:
		if v.has("zh"): return 1
		return v.values().reduce(func(a, x): return a + _count_texts(x), 0)
	if typeof(v) == TYPE_ARRAY: return v.reduce(func(a, x): return a + _count_texts(x), 0)
	return 0

## 有一种语言就得三种都有、都不空
func _missing(v: Variant, at := "") -> Array:
	var out := []
	if typeof(v) == TYPE_DICTIONARY:
		if LANGS.any(func(l): return v.has(l)):
			for l in LANGS:
				if str(v.get(l, "")).strip_edges() == "": out.append("%s.%s" % [at, l])
		else:
			for k in v: out.append_array(_missing(v[k], at + "." + str(k)))
	elif typeof(v) == TYPE_ARRAY:
		for i in v.size(): out.append_array(_missing(v[i], "%s[%d]" % [at, i]))
	return out


# ================================================================ 2 兑换圈和倒手
## 所有星球的换法放进一张图，找「绕一圈回来变多」的路。返回最赚的一圈乘出来是几倍（小于 1 = 越换越少）
func _best_cycle(d: Dictionary, tricks: bool) -> float:
	var m: Array = d.money
	var best := {}
	for a in m:
		best[a] = {}
		for b in m: best[a][b] = 0.0
	var edge := func(a: String, b: String, k: float) -> void: best[a][b] = maxf(best[a][b], k)
	for p in d.planets.values():
		if p.get("todo", false): continue
		var list: Array = p.bank.rates.duplicate()
		for w in p.people.values():
			list.append_array(w.get("swaps", []))
			if w.kind == "local":                    # 付大钱找小钱，也等于换了一次
				for a in w.takes:
					if a != p.change: edge.call(a, p.change, float(w.takes[a]) / w.takes[p.change])
		for r in list:
			if tricks or not r.get("trick", false): edge.call(r.give, r["get"], float(r.m) / r.n)
	for round_ in m.size():
		for a in m:
			for b in m:
				for c in m: best[a][b] = maxf(best[a][b], best[a][c] * best[c][b])
	return m.map(func(a): return best[a][a]).max()

## 一颗星球上，买来再转手卖给任何人，最多赚几点（≤0 = 不赚）；换钱也按点算
func _best_flip(d: Dictionary, planet: String) -> int:
	var e := Eco.new(d)
	e.new_game(planet)
	var people: Dictionary = e.planet().people
	var best := -99
	for seller in people:
		for id in people[seller].get("stock", {}):
			if e.ask(seller, id) == 0:
				ok(people.keys().all(func(b): return e.bid(b, id) == 0), "白给的 %s 有人收" % id)
				continue
			for buyer in people: best = maxi(best, e.bid(buyer, id) - e.ask(seller, id))
	var pt := func(m: String) -> int: return people.values().map(func(w): return w.takes.get(m, 0)).max()
	var list: Array = e.planet().bank.rates.duplicate()
	for w in people.values(): list.append_array(w.get("swaps", []))
	for r in list:
		if not r.get("trick", false): best = maxi(best, pt.call(r["get"]) * r.m - pt.call(r.give) * r.n)
	return best

func _loops() -> void:
	var d := _d()
	var k := _best_cycle(d, false)
	ok(k < 1.0, "平时有换钱圈能赚：%.2f 倍" % k)
	ok(_best_flip(d, "canyon") <= 0, "倒手能赚 %d 点" % _best_flip(d, "canyon"))
	print("ECO 平时最好的一圈：换回来剩 %.2f 倍；同一颗星球倒手最多赚 %d 点" % [k, _best_flip(d, "canyon")])
	# 撕了通知以后故意让人赚一笔，靠抽屉见底收住（机器人那里查）。能赚的换法必须全是银行抽屉出钱
	if later: ok(_best_cycle(d, true) > 1.0, "撕了通知也没得赚，这一招就没意思了")
	else: ok(_best_cycle(d, true) < 1.0, "砂岩星球不该有能赚的换法")
	for p in d.planets.values():
		for w in p.get("people", {}).values():
			for r in w.get("swaps", []): ok(not r.get("trick", false), "个人不该有能赚的换法")
	# 查得出来吗
	var bad: Dictionary = d.duplicate(true)
	bad.planets.canyon.bank.rates[0].n = 3
	ok(_best_cycle(bad, false) > 1.0, "故意把 6 换 1 改成 3 换 1，没查出来")
	bad = d.duplicate(true)
	_cheap(bad)
	ok(_best_flip(bad, "canyon") > 0, "故意把一样东西卖便宜，没查出来")


# ================================================================ 机器人
## 世界上一共有几枚新钱：包里 + 所有人身上 + 所有抽屉 + 警察桌上
func _coins(e) -> int:
	var n: int = e.count("coin")
	for pl in e.s.places.values():
		n += pl.get("bank", {"drawer": {}}).drawer.get("coin", 0)
		for h in pl.people.values(): n += h.purse.get("coin", 0)
		for box in pl.tables.values(): n += box.get("coin", 0)
	return n

## 每样东西最多能卖几点：钱按本地人认的算，东西按最想要的人第一次出的价算（同样两件可以卖给两个人，所以不打折）
func _worths(e) -> Dictionary:
	var out := {}
	var people: Dictionary = e.planet().people
	for id in e.data.items:
		out[id] = people.keys().map(func(p): return people[p].takes.get(id, 0) if e.is_money(id) else e.bid(p, id)).max()
	return out

func _wealth(e, worths: Dictionary) -> int:
	return e.s.bag.reduce(func(a, it): return a + worths[it.id] * it.n, 0)

## 老实做买卖（不偷不撕不盖章）150 步，手里的东西有没有哪一步变得更值钱
func _honest_gain(e) -> bool:
	var worths := _worths(e)
	var w0 := _wealth(e, worths)
	for i in 150:
		var mv: Array = _moves(e, false)
		_run(e, mv[rng.randi() % mv.size()])
		var w1 := _wealth(e, worths)
		if w1 > w0: return true
		w0 = w1
	return false

## 现在能做的所有动作，每个是 [函数名, 参数…]。crime = 算不算上偷、撕、盖章、被警察抓
func _moves(e, crime: bool) -> Array:
	var out := []
	var ids: Array = e.s.bag.map(func(b): return b.id)
	var people: Dictionary = e.planet().people
	for r in e.rates("bank"): out.append(["exchange", "bank", r.id])
	for pid in people:
		for r in e.rates(pid): out.append(["exchange", pid, r.id])
		for id in ids:
			if e.bid(pid, id) > 0: out.append_array([["sell", pid, id], ["sell", pid, id, true]])
		for id in e.has(pid).stock:
			var need: int = e.ask(pid, id)
			out.append(["buy", pid, id, {}])
			for m in ids:
				var v: int = people[pid].takes.get(m, 0) if e.is_money(m) else e.bid(pid, m)
				if v > 0:
					var n := ceili(float(need) / v)
					if n > 0: out.append(["buy", pid, id, {m: n}])
		if crime:
			for part in ["purse", "stock", "carries"]:
				for id in e.has(pid)[part]: out.append(["steal", pid, id])
	if crime:
		out.append_array([["tear_notice"], ["set_hat", "tax"], ["set_hat", "bank"], ["rob_drawer"]])
		for id in e.data.stamp.makes: out.append(["stamp", id])
		out.append(["seize", "桌"])
		for id in e.on_table("桌"): out.append(["take_back", "桌", id])
	return out

func _run(e, m: Array) -> bool:
	var r = e.callv(m[0], m.slice(1))
	return r == null or r.ok

func _new(bag := {}, slots := 16) -> RefCounted:
	var e := Eco.new(_d())
	e.data.bag.slots = slots
	e.new_game("canyon", bag)
	return e

## 一局专挑赚的做 1500 步（做亏了十次有九次退回去重来）：最多到手几点、最后一次创新高是第几步、新钱的总数有没有变过
func _greedy(k: int) -> Dictionary:
	var r := RandomNumberGenerator.new()
	r.seed = 7000 + k
	var e := _new({}, 999)
	var coins := _coins(e)
	var worths := _worths(e)
	var out := {"top": 0, "last": 0, "kept": true}
	var mv := []
	var had := 0
	for i in 1500:
		if mv.is_empty():                           # 列一次动作很费时间：列一次，打乱，挨个试完再列；过期的动作规则自己会挡住
			mv = _moves(e, true)
			for k2 in range(mv.size() - 1, 0, -1):
				var j := r.randi() % (k2 + 1)
				var x = mv[k2]
				mv[k2] = mv[j]
				mv[j] = x
		var was: Dictionary = e.s.duplicate(true)
		if not _run(e, mv.pop_back()): continue
		if _coins(e) != coins: out.kept = false
		var w := _wealth(e, worths)
		if w < had and r.randi() % 10 > 0:
			e.s = was
			continue
		had = w
		if w > out.top:
			out.top = w
			out.last = i
	return out

func _robots() -> void:
	# 老实做买卖：随便怎么换，手里的东西只会越来越不值钱
	var bag := {"coin": 5, "shard": 20, "blue_stone": 1, "river_water": 2, "music_box": 1}
	for round_ in 40: ok(not _honest_gain(_new(bag, 999)), "老实做买卖也赚了")
	var caught := 0
	for round_ in 10:                          # 查得出来吗：故意把一样东西卖便宜
		var e := _new(bag, 999)
		_cheap(e.data)
		if _honest_gain(e): caught += 1
	ok(caught > 0, "故意把一样东西卖便宜，机器人没发现能赚")
	# 什么招都用：只要还能多赚就一直做，看会不会停、最多赚多少
	var res := range(40).map(_greedy)
	var most: int = res.map(func(x): return x.top).max()
	var longest: int = res.map(func(x): return x.last).max()
	ok(res.all(func(x): return x.kept), "新钱凭空变多或变少了")
	# 顶在哪：把全星球的钱、货、抽屉加起来，一点不多一点不少
	var e := _new({}, 999)
	var worths := _worths(e)
	var all: int = e.bank().drawer.coin * worths.coin
	for pid in e.planet().people:
		for part in ["purse", "stock", "carries"]:
			for id in e.has(pid)[part]: all += e.has(pid)[part][id] * worths[id]
	if later:                                  # 有印章：盖一下能凭空多出几点，墨用完为止；所以还要看它会不会停
		all += int(e.data.stamp.ink) * 5
		ok(longest < 1400, "一直到最后还在赚，可能没有顶")
	ok(most <= all, "赚的 %d 超过了整颗星球有的 %d" % [most, all])
	ok(most > all / 2, "机器人太笨，只搜到 %d / %d，查不出漏洞" % [most, all])
	print("ECO 机器人把这颗星球搜刮干净，最多到手 %d 点，全星球一共 %d 点" % [most, all])
	if not later: return
	# 只靠撕通知（不偷别人钱包）能换到几枚
	e = _new({"shard": 60}, 999)
	e.tear_notice()
	while e.exchange("bank", "old_board").ok: pass
	ok(e.count("coin") == 4 and e.bank().drawer.is_empty(), "撕通知换到 %d 枚" % e.count("coin"))
	print("ECO 撕了通知，陶片管够，也只换得到 %d 枚新钱，另外 4 枚被排队的人换走了" % e.count("coin"))


# ================================================================ 两颗星球来回跑
## 假造一颗「试验星」：水便宜，陶片值钱，也有银行。只在测试里有
func _pair() -> Dictionary:
	var d := _d()
	var t: Dictionary = d.planets.canyon.duplicate(true)
	t.free = []
	t.people.erase("elder")
	t.people.clerk.stock = {"river_water": 6}
	t.people.clerk.asks = {"river_water": 4}
	t.people.mender.takes.shard = 2
	t.people.mender.takes.coin = 8
	d.planets.test = t
	d.items.river_water.value.test = 2
	d.items.blue_stone.value.test = 5
	d.items.clay_bowl.value.test = 4
	d.bag.slots = 999
	return d

func _two_planets() -> void:
	var d := _pair()
	ok(_best_cycle(d, false) < 1.0, "两颗星球连起来有换钱圈")
	var bad: Dictionary = d.duplicate(true)
	bad.planets.test.bank.rates.append({"id": "leak", "give": "coin", "n": 1, "get": "shard", "m": 8, "when": "any"})
	ok(_best_cycle(bad, false) > 1.0, "那边一枚换 8 串、这边 6 串换一枚，这个漏洞没查出来")
	# 两地倒货：每趟把能卖的都卖了，再拿新钱进水、进碗。看能不能一直赚
	var e := Eco.new(d)
	e.new_game("canyon", {"coin": 4})
	e._land()
	var all := 0
	var best := 0
	var best_trip := 0
	for trip in 30:
		for pid in e.planet().people:
			for id in e.s.bag.map(func(b): return b.id):
				while e.sell(pid, id).ok: pass
		while e.exchange("bank", "gravel").ok: pass
		for pid in e.planet().people:
			for id in e.has(pid).stock.keys():
				for m in ["shard", "coin"]:
					if id in ["river_water", "clay_bowl"]:
						while e.buy(pid, id, {m: ceili(float(e.ask(pid, id)) / e.who(pid).takes.get(m, 99))}).ok: pass
		var have: int = e.count("coin") * 4 + e.count("shard") + e.count("river_water") * 5 + e.count("clay_bowl") * 4
		all = maxi(all, have)
		if have > best:
			best = have
			best_trip = trip
		e.pick_free("shard_scrap", 3)
		e.burn("shard_scrap", 3)
		e.s.fuel = int(e.planet().get("fuel_to_leave", 0))        # 这里只看差价，火直接给够
		ok(e.travel("test" if e.s.planet == "canyon" else "canyon").ok, "第 %d 趟飞不走" % trip)
	ok(best > 16, "两地差价一点都赚不到，这一招就没意思了")
	ok(best_trip < 15, "来回跑到第 %d 趟还在赚" % best_trip)
	print("ECO 两地倒货：本钱 16 点，最多滚到 %d 点，第 %d 趟以后就没人要了" % [best, best_trip + 1])


# ================================================================ 3 不会卡死
func _never_stuck() -> void:
	for round_ in 300:
		var e := _new({"coin": rng.randi() % 3} if round_ % 2 == 0 else {})
		for i in rng.randi() % 60:
			var mv: Array = _moves(e, round_ % 3 > 0)
			_run(e, mv[rng.randi() % mv.size()])
		if round_ % 2 == 0: e.s.bag.clear()                       # 一半的情况：东西全丢光了
		if round_ % 5 == 0: while e.slots_used() < 16: e.s.bag.append({"id": "roof_tile", "n": 1, "from": {}, "quote": {}})
		# 不花钱、不动别人送的：腾一格，捡碎陶片，烧，飞走
		var n := 0
		while not e.travel("river").ok and n < 40:
			n += 1
			if e.pick_free("shard_scrap").ok: e.burn("shard_scrap")
			else:
				for b in e.s.bag:
					if not b.has("from"):
						e.drop(b.id)
						break
				if e.s.bag.all(func(b): return b.has("from")): e.burn(e.s.bag[0].id, 1, true)    # 满包都是礼物：得舍得烧一件
		ok(e.s.planet == "river", "第 %d 次卡在砂岩星球走不了" % round_)
	# 摊上每样东西，不花钱也有办法拿到（偷）
	var e := _new({}, 999)
	for pid in e.planet().people:
		for id in e.has(pid).stock.keys(): ok(e.steal(pid, id).ok, "%s 的 %s 只能花钱买" % [pid, id])
	print("ECO 300 种烂摊子，全都飞得走")


# ================================================================ 4 存档
func _save() -> void:
	for round_ in 60:
		var a := _new({"coin": 3, "shard": 9, "blue_stone": 1})
		a.gift("spring", {"zh": "修东西的", "en": "The Mender", "fr": "L'atelier"}, {"zh": "拿着。", "en": "Take it.", "fr": "Prenez."})
		for i in rng.randi() % 80:
			var mv: Array = _moves(a, true)
			_run(a, mv[rng.randi() % mv.size()])
		var file := JSON.stringify(a.to_save())
		var b := Eco.new(_d())
		ok(b.from_save(JSON.parse_string(file)), "读不回来")
		ok(a.s == b.s and JSON.stringify(b.to_save()) == file, "读回来不一样")
		for i in 20:                                              # 接着玩，两边还得一样
			var mv: Array = _moves(a, true)
			var m: Array = mv[rng.randi() % mv.size()]
			ok(_run(a, m) == _run(b, m), "读档以后同一个动作结果不同 %s" % [m])
		ok(a.s == b.s, "读档接着玩，走样了")
	var e := _new({"coin": 2})
	var before := JSON.stringify(e.s)
	for junk in [null, 3, {}, {"version": 1}, {"version": 99, "planet": "canyon", "bag": [], "fuel": 0, "ink": 0, "places": {}},
			{"version": 1, "planet": "没有这颗", "bag": [], "fuel": 0, "ink": 0, "places": {}}]:
		ok(not e.from_save(junk) and JSON.stringify(e.s) == before, "坏存档没挡住 %s" % [junk])
	var old: Dictionary = e.to_save()
	old.bag.append({"id": "以后删掉的东西", "n": 2})
	ok(e.from_save(old) and JSON.stringify(e.s) == before, "存档里有已经删掉的东西，没处理好")
	old = e.to_save()
	var late: String = e.planet().people.keys()[-1]               # 旧存档里还没有这个人
	old.places.canyon.people.erase(late)
	ok(e.from_save(old) and e.has(late).purse == e.who(late).purse, "数据里新加的人没补上")


# ================================================================ 偷来的、被扣下、拿回来（作者 12-24 定）
func _police() -> void:
	var local: String = "potter" if later else "manyi"                  # 收陶片、卖陶碗的人
	var gift := func(e) -> void: e.gift("spring", {"zh": "修东西的", "en": "The Mender", "fr": "L'atelier"}, {"zh": "拿着。", "en": "Take it.", "fr": "Prenez."})
	# 1 包记得住哪些是偷来的，标记离开包就没了
	var e := _new({"shard": 5, "clay_bowl": 1})
	ok(e.steal(local, "shard", 3).ok and e.steal(local, "clay_bowl").ok, "偷不到")
	ok(e.count("shard") == 8 and e.count_stolen("shard") == 3 and e.count_stolen("clay_bowl") == 1, "没记住哪些是偷来的")
	ok(e.slots_used() == 4, "偷来的多占了格子：%d" % e.slots_used())
	ok(e.buy(local, "clay_bowl", {"shard": 2}).ok and e.count_stolen("shard") == 1 and e.count_stolen("clay_bowl") == 1, "没先花偷来的，或者买来的也算偷")
	ok(e.sell(local, "clay_bowl").ok and e.count_stolen("clay_bowl") == 0 and e.count_stolen("shard") == 1, "卖掉以后标记没跟着走，或者卖来的钱也算偷")
	ok(e.buy(local, "clay_bowl", {"shard": 2}).ok and e.count_stolen("clay_bowl") == 0 and e.count_stolen("shard") == 0, "买回来的还算偷")
	# 2 扣下：只拿偷来的，自己的、别人送的一样不少
	e = _new({"shard": 5})
	gift.call(e)
	var was := JSON.stringify(e.s)
	ok(e.seize("甲").taken.is_empty() and JSON.stringify(e.s) == was, "什么都没偷，也被扣了东西")
	e.steal(local, "shard", 3)
	e.steal(local, "clay_bowl", 2)
	ok(e.seize("甲").taken == {"shard": 3, "clay_bowl": 2}, "扣下的不对")
	ok(e.count("shard") == 5 and e.count("clay_bowl") == 0 and e.count("spring") == 1, "扣多了或者扣少了")
	ok(e.on_table("甲") == {"shard": 3, "clay_bowl": 2} and e.on_table("乙").is_empty(), "没摆到该摆的桌上")
	# 拿回来：仍算偷来的，再被抓还会扣
	ok(e.take_back("甲", "clay_bowl").ok and e.count_stolen("clay_bowl") == 1 and e.on_table("甲").clay_bowl == 1, "拿回来的不算偷来的")
	ok(e.take_back("甲", "clay_bowl", 2).why == "not_there" and e.take_back("乙", "shard").why == "not_there" and e.take_back("甲", "shard", -1).why == "not_there", "桌上没有的也拿到了")
	ok(e.seize("乙").taken == {"clay_bowl": 1} and e.on_table("甲") == {"shard": 3, "clay_bowl": 1}, "第二次被抓，两张桌子混了")
	ok(e.seize("乙").taken.is_empty() and e.on_table("乙") == {"clay_bowl": 1}, "空手再被抓，桌上的东西变了")
	e.on_table("甲").clear()
	ok(e.on_table("甲").size() == 2, "看一眼桌子，把桌上的东西改了")
	# 3 存档记得住包、标记和桌上的东西；飞走再回来也还在
	e.take_back("甲", "shard")
	var b := Eco.new(_d())
	ok(b.from_save(JSON.parse_string(JSON.stringify(e.to_save()))) and b.s == e.s, "存档读回来不一样")
	ok(b.on_table("甲").keys() == e.on_table("甲").keys() and e.on_table("甲").keys() == ["shard", "clay_bowl"], "读档以后桌上的顺序变了")
	ok(b.stolen() == {"shard": 1}, "包里偷来的列得不对")
	ok(b.count_stolen("shard") == 1 and b.count("shard") == 6 and b.on_table("甲") == {"shard": 2, "clay_bowl": 1} and b.on_table("乙") == {"clay_bowl": 1}, "存档丢了标记或桌上的东西")
	b.s.fuel = 30
	b.travel("river")
	ok(b.on_table("甲").is_empty() and b.seize("甲").taken == {"shard": 1}, "别的星球看得见这颗的桌子，或者标记没跟着飞走")
	b.travel("canyon")
	ok(b.on_table("甲") == {"shard": 2, "clay_bowl": 1}, "飞走再回来，桌上的东西没了")
	var old: Dictionary = e.to_save()
	old.places.canyon.tables["甲"]["以后删掉的东西"] = 1
	ok(b.from_save(old) and b.on_table("甲") == e.on_table("甲"), "桌上有已经删掉的东西，没处理好")
	old.places.canyon.erase("tables")
	ok(b.from_save(old) and b.on_table("甲").is_empty() and b.seize("甲").ok, "没有桌子的旧存档读不了")
	# 包满了拿不回来，东西还在桌上
	e = _new()
	e.steal(local, "clay_bowl")
	e.seize("甲")
	e.s.bag = [{"id": "roof_tile", "n": 16}]
	was = JSON.stringify(e.s)
	ok(e.take_back("甲", "clay_bowl").why == "bag_full" and JSON.stringify(e.s) == was, "包满了，桌上的东西没退回去")
	if not later: return
	# 抽屉里的钱、撕下来的通知也算偷来的；盖了章还是那件东西
	e = _new({"shard": 1})
	e.set_hat("tax")
	e.rob_drawer(2)
	e.tear_notice()
	e.steal("clerk", "stamp")
	e.stamp("shard")
	ok(e.count_stolen("stamped_shard") == 0 and e.steal("elder", "shard").ok and e.stamp("shard").ok and e.count_stolen("stamped_shard") == 1, "盖章以后标记不对")
	ok(e.seize("甲").taken == {"coin": 2, "notice": 1, "stamp": 1, "stamped_shard": 1} and e.count("stamped_shard") == 1, "抽屉、通知、印章没算偷来的")


# ================================================================ 5 规则一条一条
## 砂岩星球只有平常的买卖：本地人陶片、新钱都收，外面来的东西只收新钱，银行一大堆换一枚。别的招一样都不该露头
func _simple() -> void:
	var e := _new({"shard": 24, "coin": 1})
	ok(e.rates("bank").map(func(r): return r.id) == ["gravel"], "银行不止一种换法")
	for pid in e.planet().people:
		ok(e.who(pid).get("place", "").contains(" "), "%s 没写在哪儿" % pid)
		ok(e.rates(pid).is_empty(), "%s 还在私下换钱" % pid)
		ok(e.has(pid).carries.is_empty() and not e.has(pid).stock.has("tax_bill"), "%s 身上还有印章或税单" % pid)
		ok(not e.has(pid).purse.has("coin"), "%s 有新钱：现在新钱应该全在抽屉里" % pid)
		if e.is_local(pid): ok(e.who(pid).takes == {"shard": 1, "coin": 4, "stamped_shard": 2}, "%s 收的钱和别人不一样" % pid)
	ok(e.planet().people.has(e.planet().bank.clerk), "银行没有人")
	ok(e.buy("manyi", "jar", {"shard": 3}).ok and e.buy("dage", "ration", {"shard": 9}).why == "refused" and e.buy("dage", "ration", {"coin": 1}).ok, "谁收什么钱不对")
	ok(not e.exchange("bank", "gravel", 3).get("ask_name", false) and e.count("coin") == 3, "换钱还要登记姓名")
	var was := JSON.stringify(e.s)
	ok(e.tear_notice().why == "not_there" and JSON.stringify(e.s) == was and e.rates("bank").size() == 1, "砂岩星球不该有通知可撕")
	# 只有一个人喜欢的东西：别人不要，他要，买回来也不赚
	e = _new({"commute_card": 1})
	ok(e.planet().people.keys().filter(func(p): return e.bid(p, "commute_card") > 0) == ["laobie"], "通勤卡该只有老瘪收")
	ok(e.sell("laobie", "commute_card").paid == {"shard": 1} and e.ask("laobie", "commute_card") == 1, "通勤卡的价不对")
	# 只用钱买：先用本地钱，不够才用新钱，不动别人送的；摆出来的一定买得成
	e = _new({"shard": 3, "coin": 1, "greens": 2})
	ok(e.cash_for("manyi", "jar") == {"shard": 3} and e.cash_for("cloth_seller", "cloth") == {"coin": 1} and e.cash_for("dage", "ration") == {"coin": 1}, "该付多少钱不对")
	ok(e.cash_for("manyi", "cloth").is_empty() and _new({"shard": 9}).cash_for("dage", "ration").is_empty(), "他不卖的、付不起的也说能买")
	for pid in e.planet().people:
		for id in e.has(pid).stock.keys():
			var rich := _new({"shard": 9, "coin": 2})
			ok(rich.buy(pid, id, rich.cash_for(pid, id)).ok, "%s 的 %s 照着付还买不成" % [pid, id])
	e = _new()
	e.gift("coin", {"zh": "满姨", "en": "Auntie Man", "fr": "Tante Man"}, {"zh": "拿着。", "en": "Take it.", "fr": "Prenez."})
	ok(e.cash_for("dage", "ration").is_empty(), "买东西动了别人送的钱")
	# 拿东西换东西，一片陶片都不用
	e = _new({"greens": 1})
	ok(e.buy("zhengyi", "noodles", {"greens": 1}).ok and e.count("noodles") == 1, "一把菜换不到一碗面")


func _rules() -> void:
	# 谁收什么
	var e := _new({"shard": 12, "coin": 3, "river_water": 1, "blue_stone": 1})
	ok(e.buy("clerk", "ration", {"shard": 12}).why == "refused", "窗口收了陶片")
	ok(e.buy("clerk", "ration", {"river_water": 1}).why == "refused", "窗口收了东西")
	ok(e.buy("clerk", "clean_water", {"coin": 1}).why == "far", "一枚就买到了水")
	ok(e.buy("clerk", "ration", {"coin": 1}).ok and e.count("coin") == 2 and e.count("ration") == 1, "买不到干粮")
	ok(e.buy("potter", "clay_bowl", {"shard": 1}).why == "near", "差一点的反应不对")
	var r: Dictionary = e.buy("potter", "clay_bowl", {"coin": 1})
	ok(r.ok and r.react == "too_much" and r.change == {"shard": 2} and e.count("shard") == 14, "没找零 %s" % [r])
	r = e.buy("mender", "spring", {"blue_stone": 1})               # 拿东西换，也找零
	ok(r.ok and r.change == {"shard": 1} and e.has("mender").stock.blue_stone == 1, "以物易物不对 %s" % [r])
	ok(e.buy("mender", "blue_stone", {"shard": 5}).ok, "卖掉的买不回来")
	# 卖、要新钱、看腻了、没钱了
	e = _new({"river_water": 3, "music_box": 1, "clean_water": 2})
	ok(e.react_item("elder", "river_water") == "eyes_lit" and e.react_item("clerk", "river_water") == "shrug", "看东西的反应不对")
	r = e.sell("elder", "river_water", true)
	ok(r.ok and r.paid == {"coin": 1, "shard": 1}, "要新钱没给 %s" % [r])
	ok(e.react_item("elder", "river_water") == "look_twice", "第二瓶还一样稀罕")
	ok(e.sell("elder", "river_water", true).why == "keep_coin", "不够稀罕也给了新钱")
	ok(e.sell("elder", "river_water").paid == {"shard": 4} and e.sell("elder", "river_water").why == "refused", "第三瓶还收")
	ok(e.sell("elder", "clean_water").ok and e.sell("elder", "music_box").why == "broke", "钱包空了还付得出")
	# 银行
	e = _new({"shard": 14})
	r = e.exchange("bank", "gravel", 2)
	ok(r.ok and e.count("coin") == 2 and e.count("shard") == 2 and not r.ask_name, "银行按碎石收，不对 %s" % [r])
	ok(e.exchange("bank", "gravel").why == "not_enough" and e.exchange("bank", "old_board").why == "refused", "银行不该换")
	e = _new({"shard": 60})
	ok(e.exchange("bank", "gravel", 3).ask_name, "换了 3 枚没要登记")
	e.set_hat("tax")
	ok(e.exchange("bank", "gravel").why == "other_hat" and e.rob_drawer(5).ok and e.rob_drawer().why == "not_there", "帽子、抽屉不对")
	e.set_hat("bank")
	ok(e.rob_drawer().why == "watching" and e.exchange("bank", "gravel").why == "drawer_empty", "抽屉空了还能换")
	# 通知
	e = _new({"shard": 8})
	ok(e.tear_notice().ok and not e.tear_notice().ok and e.count("notice") == 1, "撕通知")
	ok(e.rates("elder").is_empty(), "都能去银行换了，私下还有人换")
	ok(e.exchange("bank", "old_board").ok and e.bank().drawer.coin == 6 and e.has("potter").purse == {"shard": 8, "coin": 1}, "排队的人没换到")
	e.s.fuel = 30
	e.travel("river")
	e.travel("canyon")
	ok(e.rates("bank").all(func(x): return x.id != "old_board") and not e.tear_notice().ok, "走了一趟，通知没补上")
	# 印章
	e = _new({"shard": 5})
	ok(e.stamp("shard").why == "not_there" and e.steal("clerk", "stamp").ok, "没章也能盖")
	ok(e.buy("elder", "tax_bill", {}).ok and e.stamp("tax_bill").ok, "税单要不来")
	ok(e.sell("elder", "tax_paid", true).ok and e.sell("mender", "tax_paid").why == "not_enough", "盖好的税单不对")
	ok(e.stamp("shard").ok and e.stamp("shard").ok and e.stamp("shard").ok and e.stamp("shard").why == "no_ink", "墨不对")
	ok(e.exchange("bank", "stamped", 3).ok and e.count("coin") == 4, "盖章的陶片换不了")
	# 偷了他，他就真没有了
	e = _new({"blue_stone": 1})
	ok(e.steal("potter", "shard", 10).ok and e.sell("potter", "blue_stone").why == "broke", "钱包偷空了还付得出")
	# 别人送的
	e = _new({"coin": 1})
	e.gift("coin", {"zh": "老人家", "en": "The Old One", "fr": "L'ancêtre"}, {"zh": "别拿去交税。", "en": "Not for the tax.", "fr": "Pas pour l'impôt."})
	ok(e.can_pay("clerk", "ration") == {"ok": true, "with_gifts": true} and e.can_pay("clerk", "clean_water") == {"ok": false, "with_gifts": true}, "能不能付，没分开算礼物")
	ok(e.buy("clerk", "ration", {"coin": 1}).ok and e.count("coin") == 1, "有普通的钱，先动了礼物")
	r = e.buy("clerk", "ration", {"coin": 1})
	ok(r.why == "gift" and r.gifts[0].quote.zh == "别拿去交税。" and e.count("coin") == 1, "礼物没警告 %s" % [r])
	ok(e.burn("coin").why == "gift" and e.drop("coin").why == "gift" and e.count("coin") == 1, "烧、丢礼物没警告")
	ok(e.buy("clerk", "ration", {"coin": 1}, true).ok and e.count("coin") == 0, "确认了还不让给")
	ok(e.line("bag", "gift", "fr") != "" and e.line("clerk", "other_hat", "en").begins_with("\"For"), "反应的句子取不出来")
	# 包满：要么全成，要么什么都没动
	e = _new({"coin": 10, "roof_tile": 15})
	var was := JSON.stringify(e.s)
	ok(e.buy("clerk", "ration", {"coin": 1}).why == "bag_full" and JSON.stringify(e.s) == was, "包满了没退干净")
	ok(e.count("coin") == 10 and e.slots_used() == 16, "包满的数不对")
	# 乱来的参数
	ok(not e.exchange("bank", "gravel", -1).ok and not e.steal("clerk", "ration", -1).ok and not e.burn("coin", 0).ok and not e.buy("clerk", "ration", {"coin": -4}).ok and JSON.stringify(e.s) == was, "负数没挡住")
	# 数字开关
	ok(e.price_tag("clerk", "ration") == "" and e.rate_piles(e.rates("bank")[0]) == {"give": {"shard": 6}, "get": {"coin": 1}, "label": ""}, "默认露了数字")
	e.data.show_numbers = true
	ok(e.price_tag("clerk", "ration") == "4" and e.rate_piles(e.rates("bank")[0]).label == "6 → 1", "打开开关没有数字")
	# 了解到的信息
	ok(e.learned("coin", {}).is_empty() and e.learned("coin", {"know_coin_tax": true}, "zh") == ["税只收这个。"], "了解到的信息不对")


# ================================================================ 砂岩星球的完整例子（和 docs/经济系统.md 里写的一样）
func _story() -> void:
	var e := _new({"river_water": 2, "blue_stone": 1, "commute_card": 1})
	var show := func(what: String) -> void:
		print("ECO 例子 %s ｜ 包里：%s" % [what, "、".join(e.s.bag.map(func(b): return "%s×%d" % [e.item_name(b.id), b.n]))])
	show.call("降落")
	ok(e.react_item("manyi", "commute_card") == "shrug" and e.buy("dage", "ration", {"river_water": 1}).why == "refused", "例子 0")
	ok(e.sell("cloth_seller", "blue_stone").ok, "例子 1")
	show.call("集市：蓝石头卖给卖布的")
	ok(e.sell("healer", "river_water").ok, "例子 2")
	show.call("药铺：一瓶河水卖给郎中")
	ok(e.sell("laobie", "commute_card").ok, "例子 3")
	show.call("旧货滩：通勤卡卖给老瘪")
	ok(e.buy("greens_seller", "greens", {"shard": 3}).ok, "例子 4")
	show.call("主街：买一把菜")
	ok(e.buy("zhengyi", "noodles", {"greens": 1}).ok, "例子 5")
	show.call("回镇上：拿菜跟蒸姨换一碗面")
	ok(e.exchange("bank", "gravel").ok and not e.exchange("bank", "gravel").ok, "例子 6")
	show.call("银行：换一枚新钱")
	ok(e.buy("dage", "ration", {"coin": 1}).ok, "例子 7")
	show.call("粮水铺：一枚新钱买一包干粮")
	ok(e.pick_free("shard_scrap", 12).ok and e.burn("shard_scrap", 12).ok and e.travel("river").ok, "例子 8")
	show.call("捡碎陶片烧了，飞走")
