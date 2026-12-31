extends SceneTree
## 金融街九家店真按键走一遍，无窗口：
## zsh planets/tools/gt_headless.sh 400 日志 -s res://planets/tools/oscar_shops_check.gd -- --shops_test
## 九家各开一次、话说完、关掉；买一样、喝一样、卖一样、办卡，每次对钱数；开着的时候不能走、不能开背包、Esc 不弹暂停；最后主角能正常走。
## 三家各偷：空手收手、偷一样、护包以后再选偷、拿了一样又被攥住（东西和钱全还回去）；最后不递参数包开一次砂岩星的，看还是不是原来那样。
## 保安：没偷东西走过去没事；藏进大衣也没事；抱着走过会追；换一层、躲进人堆甩掉，自己走回去；抓到一次对清买的、偷的、钱数；从失物台拿回来；重进金融街追的状态是干净的。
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
	shops.guards.reset()                     # 上一家偷的还抱在手里，别让来回走的那只搅进来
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
	Engine.time_scale = 3.0
	for id: String in ["antique", "hats", "club"]:
		await _rob(id)
	await _cool()
	await _guards()
	Engine.time_scale = 1.0
	await _after()
	_measure()
	Engine.time_scale = 3.0
	await _sand()
	await _again()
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


# ---------------------------------------------------------------- 偷
## 等到 yes() 是真的，最多 sec 秒（真的秒）
func _until(yes: Callable, sec := 12.0) -> bool:
	var end := Time.get_ticks_msec() + int(sec * 1000.0)
	while Time.get_ticks_msec() < end:
		if yes.call():
			return true
		await process_frame
	return yes.call()


## 光标先停在「偷窃」上，等他走神（或者趁他正看着）按下去，等包拉开
func _open_bag(id: String, wait_blind: bool) -> Control:
	await _choose_only("steal")
	if not wait_blind:
		shops.keepers.settle(id)
	if wait_blind:
		var off: bool = await _until(func() -> bool: return shops.keepers.blind(id))
		_ok(off, "%s 选单开着，他也会走神：%s" % [id, shops.box._say])
	await _key(KEY_E)
	if shops.mode != "steal":
		_ok(false, "%s 没打开包，停在 %s" % [id, shops.mode])
		return null
	var game: Control = shops.theft.game
	var cue: String = game.cue
	_ok(cue == ("blind" if wait_blind else "stare"), "%s 打开包，开场是 %s，走神 %.2f" % [id, cue, game.first_attn])
	await _until(func() -> bool: return game.mode == "play")
	game._attn = 1.0                         # 检查的时候别让他自己伸手进来搅局
	game._self_in = INF
	return game


func _choose_only(what: String) -> void:
	for i in 7:
		if shops._menu[shops.box.pick] == what:
			return
		await _key(KEY_RIGHT)


## 找一个打得中的角度伸手，等手收回来
func _shoot(game: Control, wait_home := true) -> bool:
	var a: float = game.AIM_MIN
	while a <= game.AIM_MAX:
		var hits: Array = [-0.012, 0.0, 0.012].map(func(e: float) -> int: return game._trace(Vector2.from_angle(a + e), game.MAX_BOUNCE + 1, 0.0).hit)
		if hits[1] >= 0 and hits[0] == hits[1] and hits[2] == hits[1]:
			game._aim = a
			game._hand_a = a
			await _key(KEY_SPACE)
			if wait_home:
				await _until(func() -> bool: return game._hook == "idle" or game.mode != "play")
			return true
		a += 0.0174533
	return false


## 收手、看完结算，回到街上
func _quit_bag(game: Control) -> void:
	await _key(KEY_X)
	await _until(func() -> bool: return game.mode == "result")
	await _until(func() -> bool: return game._phase_t > 0.6)
	await _key(KEY_SPACE)
	await _until(func() -> bool: return shops.mode != "steal")
	await _wait(2)


func _purse() -> Array:
	return [fare.money(), stash.stolen.duplicate(), stash.taken.duplicate()]


func _rob(id: String) -> void:
	stash.clear()
	await _visit(id)
	# 空手收手
	var game: Control = await _open_bag(id, true)
	if game == null:
		return
	var n: int = (book.shop(id).steal.things as Array).size()
	_ok(game._items.size() == n and game._dividers.size() == (book.shop(id).steal.straps as Array).size(), "%s 包里 %d 样，隔层 %d 条" % [id, game._items.size(), game._dividers.size()])
	_ok(not mall.bag.shown and mall.player.hands and not paused, "%s 偷的时候主角不能走" % id)
	var was := _purse()
	await _quit_bag(game)
	_ok(shops.mode == "menu" and not stash.wary.has(id) and _purse() == was, "%s 空手收手，回到选项，他没起疑" % id)
	# 偷一样
	game = await _open_bag(id, true)
	if game == null:
		return
	var hit: bool = await _shoot(game)
	_ok(hit and game._took.size() == 1, "%s 摸到 %s" % [id, game._took])
	var got: Array = game._took.duplicate()
	await _quit_bag(game)
	var cash := 0
	for t: String in got:
		cash += int(book.thing(t).get("cash", 0))
	_ok(fare.money() == was[0] + cash and stash.stolen.size() == got.filter(func(t: String) -> bool: return not book.thing(t).has("cash")).size(), "%s 得手：钱 %d → %d，偷来的 %s" % [id, was[0], fare.money(), stash.stolen])
	_ok(shops.mode == "line" and stash.wary.has(id), "%s 他说：%s" % [id, shops.box._say])
	await _hear("menu")
	# 护着包
	await _choose_only("steal")
	await _key(KEY_E)
	_ok(shops.mode == "line" and shops.theft == null and shops._row == book.shop(id).steal.guard, "%s 护着包再选偷：%s" % [id, shops.box._say])
	await _hear("menu")
	await _wait(130)
	_ok(not shops.keepers.blind(id) and shops.keepers.guards(id), "%s 护着包的时候不走神" % id)
	# 拿了一样又被攥住
	stash.relax(id)
	was = _purse()
	game = await _open_bag(id, false)
	if game == null:
		return
	await _shoot(game)
	var had: int = game._took.size()
	await _shoot(game, false)
	await _until(func() -> bool: return game._hook == "out", 1.0)
	game._reach_in()                         # 他的手先伸进来，才攥得住人
	game._catch()
	await _until(func() -> bool: return shops.mode != "steal")
	await _wait(2)
	_ok(had == 1 and _purse() == was, "%s 拿了 %d 样又被攥住：全还回去了，钱 %d" % [id, had, fare.money()])
	_ok(shops.mode == "line" and shops._row == book.shop(id).steal.chat.caught and stash.wary.has(id), "%s 当场抓住：%s" % [id, shops.box._say])
	await _hear("menu")
	await _leave()
	_ok(not shops.open and not mall.player.hands, "%s 关掉了" % id)
	fare.pay(fare.money() - 300)


## 过几分钟他就松下来
func _cool() -> void:
	stash.alarm("club")
	stash.wary.club = 0.2
	await _until(func() -> bool: return not stash.wary.has("club"), 3.0)
	_ok(not stash.wary.has("club") and stash.gone_from("club").is_empty(), "时间到了，他松开包，东西也补上了")
	stash.clear()


# ---------------------------------------------------------------- 保安
func _guard(x: int) -> Dictionary:
	return shops.guards.list.filter(func(g: Dictionary) -> bool: return int(g.home.x) == x)[0]


## 站到他眼前，手里抱着偷来的，等他追起来
func _provoke(g: Dictionary, x: float, id := "man_jar") -> bool:
	shops.guards.reset()
	await _go(x, g.home.y)
	stash.stolen[id] = 1
	shops.guards.hold([id])
	var seen := {}
	var look := func() -> bool:
		seen[g.st] = true
		return g.st == "chase"
	var yes: bool = await _until(look, 6.0)
	_ok(yes and seen.has("doubt") and seen.has("shout"), "抱着%s站在他眼前：%s" % [book.thing(id).name[0], seen.keys()])
	return yes


## 走回岗位：一步一步走，不许跳
func _walks_home(g: Dictionary) -> void:
	var was := [float(g.x), 0.0]
	var end := Time.get_ticks_msec() + 25000
	while Time.get_ticks_msec() < end and not (g.st == "post" and g.turn <= 0.0):
		await physics_frame
		was[1] = maxf(was[1], absf(g.x - was[0]))
		was[0] = float(g.x)
	_ok(g.st == "post" and g.x == g.home.x and was[1] < 9.0, "走回岗位，一次最多挪 %.1f 格，停在 %s" % [was[1], shops.guards._cell(g)])


func _guards() -> void:
	var men: Node = shops.guards
	stash.clear()
	var twice: Array = mall.crowd.spec.stand.filter(func(q: Array) -> bool: return men.list.any(func(g: Dictionary) -> bool: return absf(float(q[1]) - g.home.x) < 20.0 and int(q[2]) == int(g.home.y)))
	_ok(men.list.size() == 6 and twice.is_empty(), "保安 %d 只，原来那几只路人不再画" % men.list.size())
	var hall := _guard(640)
	# 没偷东西
	await _go(600, 1750)
	var odd := [false]
	for i in 60:
		await physics_frame
		odd[0] = odd[0] or hall.st != "post"
	await _key(KEY_LEFT, 25)
	_ok(not odd[0] and hall.st == "post", "没偷东西，在他眼前站着、走过，他不理")
	# 站定藏进大衣
	await _go(620, 1590)
	stash.stolen["man_jar"] = 1
	men.hold(["man_jar", "ribbon"])
	await _wait(4)
	_ok(men.held == "man_jar" and men._goods.visible, "刚偷完，抱着最贵的那样")
	var t0 := Engine.get_physics_frames()
	await _until(func() -> bool: return men.held == "", 5.0)
	_ok(men.held == "" and stash.stolen.has("man_jar"), "站定 %.1f 秒，放进大衣，东西还在身上" % ((Engine.get_physics_frames() - t0) / 60.0))
	await _go(600, 1750)
	await _wait(40)
	_ok(hall.st == "post", "放进大衣以后站在他眼前，他看不出来")
	# 店开着，保安停住
	if await _provoke(hall, 520.0):
		shops.open = true
		shops.mode = "line"
		var was: float = hall.x
		await _wait(12)
		_ok(hall.x == was, "店开着的时候他停住")
		shops.close()
		# 换一层
		await _go(620, 1590)
		var yes: bool = await _until(func() -> bool: return hall.st == "lost", 5.0)
		_ok(yes and men._row == book.all().guard.lost, "换了一层，跟丢了：%s" % men.box._say)
		await _walks_home(hall)
	# 躲进人堆
	var street := _guard(1692)
	if await _provoke(street, 1580.0):
		await _go(1402, 1380)
		_ok(men._in_crowd(), "站进人堆")
		var yes: bool = await _until(func() -> bool: return street.st in ["lost", "grab"], 8.0)
		_ok(yes and street.st == "lost" and absf(street.x - 1402.0) > 38.0, "人堆里不动三秒，跟丢了，他停在 %d 格外" % absf(street.x - 1402.0))
		await _walks_home(street)
	# 被抓
	stash.clear()
	stash.add("ribbon")
	stash.stolen["top_hat"] = 1
	var cash: int = fare.money()
	if await _provoke(hall, 540.0):
		var yes: bool = await _until(func() -> bool: return not men.catching.is_empty(), 8.0)
		_ok(yes and mall.busy, "站着不跑，被抓住了：%s" % men.box._say)
		await _until(func() -> bool: return not mall.busy, 8.0)
		var p: Node2D = mall.player
		_ok(absf(p.position.x - 330.0) < 6.0 and absf(p.position.y - 1750.0) < 3.0, "人在地铁口 %s，他站旁边：%s" % [p.position, men.box._say])
		_ok(stash.stolen.is_empty() and stash.lost == {"top_hat": 1, "man_jar": 1} and stash.bought == {"ribbon": 1} and fare.money() == cash, "偷来的收走 %s，买的还在 %s，钱 %d" % [stash.lost, stash.bought, fare.money()])
		await _until(func() -> bool: return men.catching.is_empty(), 8.0)
		_ok(mall.fade.modulate.a == 0.0 and not p.sim_on and not p.locked, "画面亮了，能走")
	# 失物台
	men.reset()
	var clerk := _guard(4120)
	await _go(4050, 1590)
	_ok(shops.near() == "desk" and shops.hint().begins_with("E"), "失物台：%s" % shops.hint())
	await _until(func() -> bool: return clerk.turn <= 0.0 and clerk.face != clerk.side and fposmod(men.clock, 6.6) < 4.4, 12.0)
	await _key(KEY_E)
	_ok(stash.stolen == {"man_jar": 1} and stash.lost == {"top_hat": 1} and clerk.st == "post", "他看别处的时候拿回罐子")
	men.held = ""
	await _until(func() -> bool: return clerk.turn <= 0.0 and clerk.face == clerk.side and fposmod(men.clock, 6.6) < 2.4, 12.0)
	await _key(KEY_E)
	_ok(clerk.st in ["shout", "chase"] and stash.lost.is_empty(), "他看着的时候伸手，当场就喊：%s" % men.box._say)
	men.reset()
	stash.clear()


## 追到一半走掉再回来：没人在追，主角能走
func _again() -> void:
	await _provoke(_guard(640), 520.0)
	change_scene_to_file(SCENE)
	await _wait(12)
	mall = current_scene
	shops = mall.shops
	_ok(not shops.guards.hunting() and shops.guards.held == "" and not mall.busy and mall.fade.modulate.a < 1.0, "重进金融街，没人在追")
	stash.clear()
	await _after()


## 砂岩星的：不递 kit，隔层、问答、手都该是原来那套；被攥住没挣开也不收场。替街上那边的是 steal.gd 自己的空壳，不碰存档
func _sand() -> void:
	var code: GDScript = load("res://planets/scripts/steal_game.gd")
	var street: Node = (load("res://planets/scripts/oscar_mall/shops/steal.gd") as GDScript).new()
	mall.add_child(street)
	street.main.cam = mall.cam
	street.main.lang = 0
	street.eco.name = {"zh": "卖菜的", "en": "Greens", "fr": "Légumes"}
	for t: String in ["coin", "clay_bowl"]:
		street.eco.things.append({"id": t, "n": 1, "w": 1, "v": 1})
		street.eco.data.items[t] = {"name": {"zh": t, "en": t, "fr": t}}
	var game: Control = code.new()
	game.law = street
	game.owner_id = "greens_seller"
	mall.ui.add_child(game)
	game.open()
	await _until(func() -> bool: return game.mode == "play")
	_ok(game.kit.is_empty() and game.mode == "play" and game._talk == code.talk_of("greens_seller"), "砂岩星：打开了，问答是原来的")
	_ok(game._dividers.slice(0, 2) == Array(code.DIVIDERS), "砂岩星：包里那两条皮带还在，共 %d 条" % game._dividers.size())
	game._reach_in()
	await _until(func() -> bool: return game._reach == "feel", 6.0)
	await _key(KEY_SPACE)
	game._catch()
	await _until(func() -> bool: return game._hook != "caught", 6.0)
	_ok(game.mode == "play" and game._end == "", "砂岩星：没挣开，他只把东西拿回去，接着偷")
	await _until(func() -> bool: return game._hook == "idle", 6.0)
	var shut := [false]
	game.closed.connect(func() -> void: shut[0] = true)
	await _key(KEY_X)
	await _until(func() -> bool: return game.mode == "result")
	await _until(func() -> bool: return game._phase_t > 0.6)
	await _key(KEY_SPACE)
	await _until(func() -> bool: return shut[0])
	_ok(shut[0] and game._end == "end_quit", "砂岩星：收手，关掉了")
	game.queue_free()
	street.queue_free()
	Engine.time_scale = 1.0
	await _wait(3)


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
			if s.has("steal"):
				says.append_array(book.all().guard.values().slice(0, 4))
				says.append_array([s.steal.blind, s.steal.after, s.steal.guard, s.steal.chat.caught, s.steal.chat.mutter])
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
