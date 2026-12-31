extends SceneTree
## 金融街九家店真按键走一遍，无窗口：
## zsh planets/tools/gt_headless.sh 240 日志 -s res://planets/tools/oscar_shops_check.gd -- --shops_test
## 九家各开一次、话说完、关掉；买一样、喝一样、卖一样、办卡，每次对钱数；开着的时候不能走、不能开背包、Esc 不弹暂停；最后主角能正常走。
## 三种语言的牌子都量一遍，不出屏幕。最后一行「SHOPS 完，出错 0」，SCRIPT ERROR 是 0 才算过。
const SCENE := "res://planets/scenes/oscar_mall.tscn"

var bad := 0
var mall: Node
var shops: Node
var book: GDScript
var stash: GDScript
var fare: GDScript


func _initialize() -> void:
	_all.call_deferred()


func _ok(yes: bool, words: String) -> void:
	if not yes:
		bad += 1
	print("SHOPS ", "好  " if yes else "不对  ", words)


func _wait(n := 3) -> void:
	for i in n:
		await process_frame
		await physics_frame


func _key(code: Key, hold := 1) -> void:
	for down: bool in [true, false]:
		var e := InputEventKey.new()
		e.physical_keycode = code
		e.keycode = code
		e.pressed = down
		Input.parse_input_event(e)
		await _wait(hold if down else 2)


func _go(x: float, y: float) -> void:
	mall.player.place(Vector2(x, y))
	await _wait(12)


func _visit(id: String, gap := 0.0) -> bool:
	var at: Array = book.shop(id).at
	await _go(float(book.all().cast.shops[id].stand) + gap, at[1])
	if shops.near() != id:
		_ok(false, "%s：站到跟前没认出来（%s，%s）" % [id, mall.player.position, mall.player.state])
		return false
	await _key(KEY_E)
	for i in 50:
		if shops.mode != "":
			break
		await physics_frame
	await _wait(2)
	return shops.open and shops.mode == "menu"


## 光标挪到某一项按下去
func _choose(what: String) -> void:
	for i in 6:
		if shops._menu[shops.box.pick] == what:
			break
		await _key(KEY_RIGHT)
	await _key(KEY_E)
	if shops.mode == "menu" and shops._menu[shops.box.pick] == what:
		await _key(KEY_E)


## 一直按 E 把话听完
func _hear(until: String) -> void:
	for i in 14:
		if shops.mode == until or not shops.open:
			return
		await _key(KEY_E)


func _leave() -> void:
	for i in 4:
		if shops.open:
			await _key(KEY_X)
	await _wait(3)


func _all() -> void:
	await process_frame
	change_scene_to_file(SCENE)
	await _wait(12)
	mall = current_scene
	shops = mall.shops
	book = load("res://planets/scripts/oscar_mall/shops/book.gd")
	stash = load("res://planets/scripts/oscar_mall/shops/stash.gd")
	fare = load("res://planets/scripts/oscar_metro/fare.gd")
	stash.clear()
	await _nine()
	await _trade()
	await _pawn()
	await _member()
	await _after()
	_measure()
	print("SHOPS 完，出错 %d" % bad)
	quit(1 if bad > 0 else 0)


func _nine() -> void:
	for id: String in book.all().shops:
		var yes: bool = await _visit(id)
		_ok(yes, "%s 打开，选项 %s" % [id, shops._menu])
		if not yes:
			await _leave()
			continue
		var was: float = mall.player.position.x
		await _key(KEY_RIGHT, 12)
		await _key(KEY_B)
		_ok(absf(mall.player.position.x - was) < 0.5 and not mall.bag.shown and mall.player.hands, "%s 开着的时候不能走、不能开背包" % id)
		await _choose("talk")
		await _hear("menu")
		_ok(shops.mode == "menu", "%s 说完话回到选项" % id)
		await _key(KEY_ESCAPE)
		await _wait(3)
		_ok(not shops.open and not paused and not mall.player.hands and not mall.player.sim_on, "%s Esc 关掉，没弹暂停" % id)
	# 正站在店主身上：先挪开半步
	var at: Array = book.shop("hats").at
	var yes: bool = await _visit("hats", float(at[0]) - float(book.all().cast.shops.hats.stand))
	_ok(yes and absf(mall.player.position.x - float(at[0])) >= 20.0, "站在店主身上按 E，先挪到旁边 %d 格" % absf(mall.player.position.x - float(at[0])))
	await _leave()


func _trade() -> void:
	var had: int = fare.money()
	await _visit("antique")
	await _choose("trade")
	_ok(shops.mode == "trade", "古董店拿出 %s" % shops.box.good.get("id"))
	await _key(KEY_E)
	_ok(fare.money() == had and stash.count("man_jar") == 0 and shops.mode == "line", "钱不够：没扣钱，没拿到东西")
	await _hear("trade")
	await _leave()
	await _visit("hats")
	await _choose("trade")
	for i in 3:
		if shops.box.good.id == "ribbon":
			break
		await _key(KEY_RIGHT)
	await _key(KEY_E)
	_ok(fare.money() == had - 120 and stash.count("ribbon") == 1, "买绸带：%d → %d" % [had, fare.money()])
	await _hear("trade")
	await _leave()
	await _visit("soap")
	await _choose("trade")
	await _key(KEY_E)
	_ok(fare.money() == had - 220 and stash.count("sample") == 0, "小样 100，剩 %d" % fare.money())
	for i in 4:
		if shops.mode == "inner":
			break
		await _key(KEY_E)
	_ok(shops.box.inner != "", "喝完：%s" % shops.box.inner)
	await _leave()


func _pawn() -> void:
	var had: int = fare.money()
	await _visit("pawn")
	await _choose("sell")
	await _wait(20)
	_ok(shops.mode == "counter" and shops.counter.goods.has("ribbon"), "柜台上摆着 %s" % [shops.counter.goods if shops.counter else null])
	await _key(KEY_E)
	_ok(fare.money() == had + 30 and stash.count("ribbon") == 0, "卖绸带：%d → %d" % [had, fare.money()])
	await _key(KEY_X)
	await _wait(24)
	_ok(shops.mode == "menu" and shops.counter == null, "离开柜台回到选项")
	await _choose("sell")
	_ok(shops.mode == "line", "空手去卖，他只说一句")
	await _leave()


func _member() -> void:
	fare.pay(-20000)
	var had: int = fare.money()
	await _visit("member")
	await _choose("trade")
	await _key(KEY_E)
	_ok(fare.money() == had - 9999 and stash.card == 99, "办卡：%d → %d，还能用 %d 次" % [had, fare.money(), stash.card])
	await _hear("menu")
	await _leave()
	had = fare.money()
	await _visit("antique")
	await _choose("trade")
	await _key(KEY_E)
	_ok(fare.money() == had - 2970 and stash.count("man_jar") == 1 and stash.card == 98, "罐子打九十九折：%d → %d" % [had, fare.money()])
	await _hear("trade")
	_ok(shops.box.good.get("id") != "man_jar", "罐子只有一只，卖掉就没了")
	await _leave()
	await _key(KEY_B)
	_ok(mall.bag.shown and mall.bag._mine().size() == 2, "背包里 %d 样" % mall.bag._mine().size())
	await _key(KEY_E)
	_ok(mall.bag._note != "", "按 E 看一句")
	await _key(KEY_B)
	fare.pay(fare.money() - 300)
	stash.clear()


func _after() -> void:
	await _go(1000, 1380)
	var was: float = mall.player.position.x
	await _key(KEY_RIGHT, 20)
	_ok(mall.player.position.x > was + 10.0, "关掉以后能走，走了 %d" % (mall.player.position.x - was))


## 牌子和话框，三种语言：左右不出屏幕，话框不盖过头顶太多行
func _measure() -> void:
	var i18n_was: String = I18n.lang
	for l: String in book.LANGS:
		I18n.lang = l
		for id: String in book.all().shops:
			var s: Dictionary = book.shop(id)
			var w := 40.0
			for m: String in s.menu:
				w += book.wide(book.line(book.all().menu[m])) + 12.0
			var says := [s.hello] + (s.talk as Array).map(func(q: Array) -> Array: return q[1])
			for k: String in ["sold", "poor", "empty", "shut"]:
				if s.has(k):
					says.append(s[k])
			var most := 0
			for q: Array in says:
				most = maxi(most, book.fold(book.line(q), 204.0).size())
			var top := 203.0 - float(book.all().cast.shops[id].top) - 8.0
			_ok(w <= 468.0 and most * 16.0 + 7.0 <= top - 4.0, "%s %s：选项宽 %d，话最多 %d 行" % [l, id, w, most])
			for t: String in s.sell:
				var row: float = 46.0 + maxf(book.wide(book.line(book.thing(t).name)) + 14.0 + book.wide(book.cash(book.thing(t).tag)), 79.0 + book.wide(book.word("buy")) + book.wide(book.word("back")))
				_ok(row <= 468.0, "%s %s 的牌子宽 %d" % [l, t, row])
		var q: Dictionary = book.shop("pawn")
		for t: String in book.all().things:
			var pawn: Variant = book.thing(t).get("pawn")
			if pawn != null and book.fold(book.line(q.offer).format({"pawn": book.cash(pawn)}), 116.0).size() > 4:
				_ok(false, "%s 当铺报价太长 %s" % [l, t])
		_ok(book.fold(book.line(q.sold), 116.0).size() <= 4 and book.fold(book.line(q.robe), 116.0).size() <= 4, "%s 当铺的话放得下" % l)
	I18n.lang = i18n_was
