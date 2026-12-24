extends Node
## 警察和偷窃小游戏的自测（headless），在试手场地里跑：--planet=sand --map=res://data/maps/police_yard.json --lawtest=<哪一份>
##   sight  看见 / 看不见、看着的时候变没用、低头和午睡的空当、两个人看的方向错开、回头前有预兆
##   chase  换层甩掉、变成东西凑近也认不出、露馅马上追、哨声只叫附近的、跟丢以后回得了岗
##   caught 抓到只丢偷来的、画面不跳、东西拿得回来；走远再回来（换块）警察不乱
##   ways   棚顶、后巷、正面变身，三种过法各真的按键走一遍
##   steal  走近、说话、买、偷、收手、包满、被警察看见，全程不黑不跳
## 按键走 player.sim，和真的按键同一条路。

const EAST := 2560.0
var main: Node
var law: Node
var p: CharacterBody2D
var look: Node2D

func f(n: int) -> void:
	for i in n: await get_tree().physics_frame

func ok(cond: bool, what: String) -> void:
	main._ok(cond, "警察 " + what)

func until(what: Callable, secs: float) -> bool:
	for i in int(secs * 60.0):
		if what.call(): return true
		await f(1)
	return what.call()

func tap(k: String) -> void:
	p.sim[k] = true
	await f(2)
	p.sim.erase(k)
	await f(1)

func who(id: String) -> Node2D:
	for o in law.police(): if o.id == id: return o
	return null

## 重来：换到某一段，人站到 x，在街上（或者别的高度）
func fresh(part: String, x: float, y := 300.0) -> void:
	main.busy = false
	p.sim = {}
	p.frozen = false
	p.carried = false
	main.part = part
	p.place(Vector2(x, y - 1.0))
	law.eco.new_game("canyon")
	main.people.reset()
	main.snap_cam()
	law.truce = 0.0
	await f(12)

## 把某个守岗的人拨到 step 这一段的开头
func wind_to(id: String, step: int, facing := 0) -> void:
	var b: RefCounted = who(id).beat
	for s in b.segs:
		if s.steps[0] == step and (facing == 0 or s.faces[0] == facing):
			b.t = s.from + 0.001
			break
	await f(2)

func hide_quietly() -> void:
	law.truce = 99.0
	for o in law.police(): o.set_process(true)
	var was: Callable = look.seen_fn
	look.seen_fn = func() -> bool: return false
	await tap("hide")
	await until(func(): return look.disguised() and look.state == look.HIDDEN, 2.0)
	look.seen_fn = was
	law.truce = 0.0

func run() -> void:
	p = main.player
	p.sim_on = true
	look = p.look
	var which := ""
	for a in OS.get_cmdline_user_args(): if a.begins_with("--lawtest="): which = a.substr(10)
	for part in ["sight", "chase", "caught", "ways", "steal"]:
		if which == "" or which == part: await call("_" + part)
	print("SELFTEST %s checks=%d fails=%d" % ["PASS" if main.checks > 0 and main.fails == 0 else "FAIL", main.checks, main.fails])
	get_tree().quit(0 if main.fails == 0 else 1)

# ---------------------------------------------------------------- 看
func _sight() -> void:
	await fresh("noon", 100)
	ok(law.police().map(func(o): return o.id).size() >= 3 and who("查人的") != null and who("一队甲") != null, "晌午该有查人的和一队 %s" % [law.police().map(func(o): return o.id)])
	var c := who("查人的")
	# 站在他面前：停下盯 → 认出来 → 吹哨 → 追 → 抓
	await wind_to("查人的", c.HOLD)
	p.place(Vector2(370, 299))
	var log := []
	var t := 0
	while t < 400 and law.carrying == null:
		if log.is_empty() or log[-1][0] != c.state: log.append([c.state, t])
		await f(1)
		t += 1
	ok(log.map(func(e): return e[0]).slice(0, 5) == [c.CALM, c.NOTICE, c.ALERT, c.WHISTLE, c.CHASING], "被看见以后的顺序不对 %s" % [log])
	var warn: float = (log[4][1] - log[1][1]) / 60.0 if log.size() > 4 else 0.0
	ok(warn > 1.2 and warn < 2.0, "从停下到追该有一秒多，现在 %.2f" % warn)
	ok(law.carrying == c, "站着不动居然没被抓")
	await until(func(): return law.carrying == null, 8.0)

	# 先变好了再被看：一直不动就一直没事
	await fresh("noon", 372)
	await hide_quietly()
	c = who("查人的")
	await wind_to("查人的", c.HOLD)
	var calm := true
	for i in 600:
		await f(1)
		calm = calm and c.state == c.CALM
	ok(look.disguised() and c.in_sight(p.position) or c.step != c.HOLD, "他应该正看着这件东西")
	ok(calm and look.state == look.HIDDEN, "变好了不动，十秒里还是被认出来了")

	# 正看着的时候变：没用
	await fresh("noon", 372)
	c = who("查人的")
	await wind_to("查人的", c.HOLD)
	await tap("hide")
	var ever := false
	for i in 80:
		await f(1)
		ever = ever or look.disguised()
	ok(not ever and c.state != c.CALM, "看着的时候居然变成了")

	# 露一下脸就退开：他走过来看一眼，不吹哨，再回去
	await fresh("noon", 372)
	c = who("查人的")
	await wind_to("查人的", c.HOLD)
	var n: int = law.whistles
	ok(await until(func(): return c.state == c.NOTICE and c.sus > 0.4, 2.0), "露脸他没停下来")
	p.place(Vector2(60, 299))
	ok(await until(func(): return c.state == c.GO, 2.0) and not c.hurry, "没看清该走过来看一眼（状态 %d）" % c.state)
	ok(await until(func(): return c.state == c.CALM, 25.0) and law.whistles == n and absf(c._x - 470.0) < 1.0, "看完没回去 状态 %d x=%.0f" % [c.state, c._x])

	# 背后看不见；坐着的低头盖章时面前走过去也看不见
	await fresh("noon", 580)
	c = who("查人的")
	who("一队甲").beat.t = 0.0
	law.truce = 0.0
	await wind_to("查人的", c.HOLD)
	await f(90)
	ok(c.state == c.CALM, "站在背后被看见了")
	await wind_to("查人的", c.BUSY)
	p.place(Vector2(400, 299))
	await f(int(c.rule.stamp * 60.0) - 20)
	ok(c.state == c.CALM and c.step == c.BUSY, "低头盖章的时候看见了")
	ok(await until(func(): return c.state == c.NOTICE, 1.5), "抬起头来面前站着人，没看见")

	# 午睡：走到跟前也不醒，附近吹哨才醒
	await fresh("afternoon", 440)
	c = who("查人的")
	await f(180)
	ok(c.state == c.CALM and c.step == c.NAP, "午睡的人被走路吵醒了")
	p.place(Vector2(60, 299))
	law.whistle(who("一队甲"), 700.0)
	ok(c.state == c.WAKE, "附近吹哨没吵醒他")

	# 两个一组：隔 34 像素并排；一整圈里看的方向错开；转头前那半秒两边都停着
	await fresh("noon", 60)
	var a := who("一队甲")
	var b := who("一队乙")
	var apart := 0
	var gap_ok := true
	var both_turn := 0
	law.truce = 9999.0
	for i in int(a.beat.total * 60.0):
		await f(1)
		if a.state != a.CALM: continue
		gap_ok = gap_ok and absf(a._x - b._x - 34.0) < 0.6
		if a.facing != b.facing: apart += 1
		if a.step == a.TURN and b.step == b.TURN: both_turn += 1
	ok(gap_ok, "两个人没并排")
	ok(apart > 300 and both_turn == 0, "两个人看的方向没错开 %d %d" % [apart, both_turn])
	ok(a.home.x == 620.0 and a.beat.x_of(1) >= 619.0, "走出了自己那一段")

	# 管事的不出屋：在门外看不见；进了屋看得见
	await fresh("noon", 2700)
	var g := who("管事的")
	ok(g != null, "屋里没有管事的")
	await f(120)
	ok(g.state == g.CALM, "管事的隔着墙看见了")
	p.place(Vector2(2640, 299))
	await f(20)
	await tap("up")
	ok(await until(func(): return g.state != g.CALM, 6.0), "进了屋管事的没看见")
	ok(g.bounds.y - g.bounds.x < 140.0, "管事的能走出屋 %s" % g.bounds)
	print("LAW 看 测完")

# ---------------------------------------------------------------- 追、甩掉、找
func _chased(x: float) -> Node2D:
	await fresh("noon", x)
	var c := who("查人的")
	await wind_to("查人的", c.HOLD)
	await until(func(): return c.state == c.CHASING, 4.0)
	return c

func _chase() -> void:
	# 往上、往下换一层
	for way in ["up", "down"]:
		var c := await _chased(345)
		await _go_x(300.0 if way == "up" else 340.0)
		p.sim = {way: true}
		var got := await until(func(): return p.state == "ground" and absf(p.position.y - (200.0 if way == "up" else 404.0)) < 4.0, 4.0)
		p.sim = {}
		ok(got and law.caught_n == 0 or got and law.carrying == null, "%s 换层没跑掉 %s" % [way, p.position])
		ok(await until(func(): return c.state in [c.GO, c.SEARCH], 3.0), "%s 换了层还在追（状态 %d）" % [way, c.state])
		var seen := {}
		var high := 0.0
		for i in 1800:
			await f(1)
			seen[c.state] = true
			high = maxf(high, absf(c.position.y - 301.0))
			if c.state == c.CALM: break
		ok(seen.has(c.GIVEUP) and c.state == c.CALM and absf(c._x - 470.0) < 1.0, "%s 甩掉以后没松肩膀、没回岗 %s x=%.0f" % [way, seen.keys(), c._x])
		ok(high < 2.0, "%s 警察离开了街面" % way)

	# 先跑出视线，变成东西：他凑到跟前看，也认不出
	var c := await _chased(345)
	p.sim = {"left": true, "run": true}
	await until(func(): return absf(p.position.x - c._x) > 230.0 or p.position.x < 40.0, 4.0)
	p.sim = {}
	await f(6)
	await tap("hide")
	await until(func(): return look.state == look.HIDDEN, 1.5)
	ok(look.disguised(), "跑出视线以后没变成 dx=%.0f" % (p.position.x - c._x))
	var near := INF
	var bent := false
	for i in 1500:
		await f(1)
		near = minf(near, absf(c._x - p.position.x))
		bent = bent or c.state == c.LEAN and c.leaning and absf(c._x - p.position.x) < 30.0
		if c.state == c.CALM: break
	ok(bent and near < 28.0, "没有凑近看她变的东西（最近 %.0f）" % near)
	ok(c.state == c.CALM and look.state == look.HIDDEN and law.carrying == null, "没露馅却出事了 状态 %d" % c.state)

	# 正凑着看的时候出来：马上追，抓住
	c = await _chased(345)
	p.sim = {"left": true, "run": true}
	await until(func(): return absf(p.position.x - c._x) > 230.0 or p.position.x < 40.0, 4.0)
	p.sim = {}
	await f(6)
	await tap("hide")
	ok(await until(func(): return c.state == c.LEAN and c.leaning and absf(c._x - p.position.x) < 30.0, 15.0), "没凑过来")
	var n: int = law.whistles
	await tap("hide")
	ok(await until(func(): return law.carrying == c, 3.0), "在他鼻子底下出来都没被抓（状态 %d）" % c.state)
	ok(law.whistles == n, "已经在找了，不用再吹一次")
	await until(func(): return law.carrying == null, 8.0)

	# 哨声：近的来，远的不来，别的层不来；来的人自己不再吹
	await fresh("noon", 345)
	c = who("查人的")
	law.beats["一队"].t = 0.0
	law.beats["一队"].still = 0.0
	await f(1)
	var a := who("一队甲")
	var b := who("一队乙")
	n = law.whistles
	ok(absf(a._x - c._x) < 320.0, "一队该在听得到的地方 %.0f" % a._x)
	await wind_to("查人的", c.HOLD)
	await until(func(): return law.whistles > n, 4.0)
	var far := who("二队甲")
	ok(a.state == a.GO and b.state == b.GO and a.called, "附近的没过来 %d %d" % [a.state, b.state])
	ok(far == null or far.state == far.CALM, "远处的也来了")
	p.place(Vector2(700, 200))              # 人不见了：在棚顶上
	await f(400)
	ok(law.whistles == n + 1, "被叫来的又吹了一次")
	ok(await until(func(): return [c, a, b].all(func(o): return o.state == o.CALM), 40.0), "找完没回去 %s" % [[c, a, b].map(func(o): return [o.state, roundi(o._x)])])
	ok(absf(a._x - b._x - 34.0) < 0.6, "回去以后没并排")
	# 不同层听不到
	await fresh("noon", 60)
	c = who("查人的")
	a = who("一队甲")
	law.beats["一队"].t = 0.0
	await f(1)
	var ground: Callable = c.ground_fn
	c.ground_fn = func(_x): return 200.0
	law.whistle(a, 600.0)
	ok(c.state == c.CALM, "别的层也听到了")
	c.ground_fn = ground

	# 三十次乱跑乱按：不卡死，不走出边界
	seed(7)
	await fresh("noon", 900)
	for i in 30:
		p.sim = {["left", "right"].pick_random(): true}
		if randf() < 0.3: p.sim["run"] = true
		await f(randi_range(20, 60))
		if randf() < 0.4: await tap("hide")
		for o in law.police(): if o.state != o.HELD: ok(o._x >= o.bounds.x - 1.0 and o._x <= o.bounds.y + 1.0, "%s 走出了边界" % o.id)
	p.sim = {}
	await until(func(): return law.carrying == null, 8.0)
	p.place(Vector2(1400, 403))
	ok(await until(func(): return law.police().all(func(o): return o.state == o.CALM), 60.0), "乱跑以后有人回不去 %s" % [law.police().map(func(o): return [o.id, o.state, roundi(o._x)])])
	print("LAW 追 测完")

func _go_x(x: float) -> void:
	await main._walk_to(Vector2(x, 0), "")

# ---------------------------------------------------------------- 被抓
## 一路盯着画面：除了土色全盖住的那一下，镜头、人都不许跳
func _smooth_until(what: Callable, secs: float) -> Array:
	var worst := [0.0, 0.0, 0.0]
	var cam: Vector2 = main.cam_pos
	var at := p.position
	var a: float = main.fade.modulate.a
	for i in int(secs * 60.0):
		if what.call(): break
		await f(1)
		var na: float = main.fade.modulate.a
		if na < 0.97 and a < 0.97:
			worst[0] = maxf(worst[0], main.cam_pos.distance_to(cam))
			worst[1] = maxf(worst[1], p.position.distance_to(at))
		worst[2] = maxf(worst[2], absf(na - a))
		cam = main.cam_pos
		at = p.position
		a = na
	return worst

func _loot() -> void:
	var e: RefCounted = law.eco
	e.new_game("canyon", {"blue_stone": 1, "jar": 1, "shard": 2})
	for id in ["jar", "clay_bowl", "salt"]: ok(e.steal("jar_seller", id).ok, "偷不到 %s" % id)

func _caught() -> void:
	for near in [false, true]:
		await fresh("noon", 380)
		var c := who("查人的")
		if near:                                    # 落点就在跟前：一路拎过去，不蒙土色
			law.outs[0].at.x = 420.0
		await wind_to("查人的", c.HOLD)
		_loot()
		var e: RefCounted = law.eco
		ok(await until(func(): return law.carrying != null, 6.0), "没被抓")
		var w := await _smooth_until(func(): return law.carrying == null, 9.0)
		ok(w[0] < 9.0 and w[1] < 9.0 and w[2] < 0.12, "被拎走时画面跳了：镜头 %.1f 人 %.1f 土色 %.2f" % w)
		var key: String = law.tables[0].key
		ok(e.count("jar") == 1 and e.count("blue_stone") == 1 and e.count("shard") == 2 and e.count("clay_bowl") == 0 and e.count("salt") == 0, "扣错了东西 %s" % [e.s.bag])
		ok(e.on_table(key) == {"jar": 1, "clay_bowl": 1, "salt": 1}, "桌上不对 %s" % e.on_table(key))
		ok(absf(p.position.x - law.outs[0].at.x) < 3.0 and not p.frozen and not p.carried and not main.busy, "没放好 %s" % p.position)
		await f(20)
		ok(p.state == "ground" and main.fade.modulate.a == 0.0, "放下以后没站住")
		if near: continue
		# 他走开之前不会马上又抓
		await f(200)
		ok(law.carrying == null and c.state in [c.BACK, c.CALM, c.GIVEUP], "刚放下又被盯上 %d" % c.state)
		ok(await until(func(): return c.state == c.CALM, 30.0), "送完人没回岗")
		# 去桌子那儿一件件拿回来（他面朝西，从棚顶绕到他背后）
		law.beats["一队"].t = 0.0
		law.truce = 60.0
		p.place(Vector2(556, 299))
		await f(20)
		ok(main.word("hint_table") in law.hints(), "站在桌边没提示")
		for i in 3:
			await tap("interact")
			await f(5)
		ok(e.on_table(key).is_empty() and e.count("jar") == 2 and e.count_stolen("jar") == 1 and law.hints().is_empty(), "没拿回来 %s" % [e.s.bag])
		# 再被抓，又扣下
		law.truce = 0.0
		c = who("查人的")
		await wind_to("查人的", c.HOLD)
		p.place(Vector2(380, 299))
		ok(await until(func(): return law.carrying != null, 6.0), "第二次没被抓")
		await until(func(): return law.carrying == null, 9.0)
		ok(e.count_stolen("jar") == 0 and e.count("jar") == 1 and e.on_table(key).size() == 3, "第二次没扣下")
	# 什么都没偷：照样送走，什么都不丢
	await fresh("noon", 380)
	law.eco.new_game("canyon", {"jar": 1})
	await wind_to("查人的", who("查人的").HOLD)
	await until(func(): return law.carrying != null, 6.0)
	await until(func(): return law.carrying == null, 9.0)
	ok(law.eco.count("jar") == 1 and law.eco.on_table(law.tables[0].key).is_empty(), "没偷东西也被扣了")

	# 走远再回来：一队下场，时间照走，回来还是并排、还在自己那段；正追着的回了岗
	for busy_now in [false, true]:
		await fresh("noon", 345 if busy_now else 60)
		if busy_now: await until(func(): return who("查人的").state == who("查人的").CHASING, 5.0)
		var t0: float = law.beats["一队"].t
		p.place(Vector2(4200, 299))
		ok(await until(func(): return who("查人的") == null and who("一队甲") == null, 8.0), "走远了没下场 %s" % [law.police().map(func(o): return o.id)])
		await f(600)
		p.place(Vector2(200, 199))
		ok(await until(func(): return who("一队甲") != null and who("一队乙") != null and who("查人的") != null, 8.0), "回来了没上场")
		await f(5)
		var a := who("一队甲")
		var b := who("一队乙")
		ok(law.beats["一队"].t > t0 + 9.0, "不在的时候时间没走")
		ok(a.state == a.CALM and absf(a._x - b._x - 34.0) < 0.6 and absf(a._x - a.beat.x_of(0)) < 1.0, "回来以后队形乱了 %.0f %.0f" % [a._x, b._x])
		ok(who("查人的").state == who("查人的").CALM and absf(who("查人的")._x - 470.0) < 1.0, "查人的没回岗")
	# 换一天里的一段
	main.set_part("evening")
	await f(5)
	ok(law.police().is_empty(), "傍晚该一个都没有")
	main.set_part("morning")
	await f(5)
	ok(who("一队甲") != null and who("二队甲") == null and who("查人的").act == "stand", "早上的人不对")
	print("LAW 抓 测完")

# ---------------------------------------------------------------- 三种过法
func _ways() -> void:
	var n: int = law.whistles
	for way in ["up", "down"]:
		await fresh("noon", 100)
		var c := who("查人的")
		await _go_x(300.0 if way == "up" else 340.0)
		for k in [[way, 200.0 if way == "up" else 404.0], ["", 2450.0 if way == "up" else 2410.0], ["down" if way == "up" else "up", 300.0]]:
			if k[0] == "":
				await _go_x(k[1])
				continue
			p.sim = {k[0]: true}
			await until(func(): return p.state == "ground" and absf(p.position.y - k[1]) < 3.0, 5.0)
			p.sim = {}
			await f(4)
		await _go_x(EAST)
		ok(absf(p.position.x - EAST) < 8.0 and absf(p.position.y - 300.0) < 3.0, "%s 这条路没走通，停在 %s" % [way, p.position])
		ok(law.whistles == n and law.caught_n == 0 and c != null, "%s 这条路上被看见了" % way)
		print("LAW %s 走通" % ("棚顶" if way == "up" else "后巷"))
	await _front()

## 正面：看着他们的朝向走走停停。会照到自己就变，走过去了再出来
func _front() -> void:
	await fresh("noon", 160)
	var hides := 0
	var t := 0
	while p.position.x < EAST and t < 60 * 240 and law.carrying == null:
		await f(1)
		t += 1
		var risk := false
		for o in law.police():
			if o.room_fn.is_valid(): continue
			var d: float = p.position.x - o._x                       # 她在他哪边
			var ahead: bool = d * o.facing > 0.0
			var turns: bool = o.step in [o.PAUSE, o.TURN]
			if ahead and absf(d) < 215.0 and not (o.step == o.BUSY and _left(o) > 1.35): risk = true
			if not ahead and absf(d) < 150.0 and (turns or _next_turn(o) < 1.5): risk = true
			if not ahead and absf(d) < 26.0 and d < 0.0: risk = true      # 别从背后贴上去
		if look.state == look.HIDDEN:
			p.sim = {}
			if not risk: await tap("hide")
		elif look.state == look.FREE:
			if risk and p.state == "ground":
				p.sim = {"hide": true}
				hides += 1
				await f(2)
				p.sim = {}
			else: p.sim = {"right": true, "run": true}
	p.sim = {}
	ok(p.position.x >= EAST - 2.0 and law.caught_n == 0, "正面没走通，停在 %s（%d 秒，变了 %d 次，被抓 %d）" % [p.position, t / 60, hides, law.caught_n])
	print("LAW 正面走通：%d 秒，变了 %d 次，吹哨 %d 次" % [t / 60, hides, law.whistles])

func _left(o: Node2D) -> float:
	var s: Dictionary = o.beat._seg()
	return s.sec - (fposmod(o.beat.t, o.beat.total) - s.from)

## 还有几秒他会转头
func _next_turn(o: Node2D) -> float:
	var b: RefCounted = o.beat
	var at := fposmod(b.t, b.total)
	var best := INF
	for s in b.segs: if s.steps[o.who_i] == o.TURN: best = minf(best, fposmod(s.from - at, b.total))
	return best

# ---------------------------------------------------------------- 偷
func _at_stall() -> void:
	law.beats["一队"].t = 0.0
	law.beats["二队"].t = law.beats["二队"].total * 0.3
	p.place(Vector2(1352, 299))
	main.snap_cam()
	await f(15)
	await tap("interact")

func _steal() -> void:
	await fresh("noon", 1352)
	ok(main.word("hint_stall") in law.hints(), "摊前没提示")
	await _at_stall()
	law.eco.new_game("canyon", {"shard": 8})
	var w := await _smooth_until(func(): return law.talk != null and law.talk._st == "pick", 6.0)
	ok(law.talk != null and w[0] < 5.0 and w[2] == 0.0, "走近摊主时镜头跳了 %s" % [w])
	ok(absf(p.position.x - 1366.0) < 5.0 and p.facing == 1, "没站到摊前 %s" % p.position)
	law.talk.choose(0)
	await until(func(): return law.talk._st == "pick", 6.0)
	ok(law.eco.s.bag.any(func(b): return b.id != "shard" and not b.has("stolen")), "买不到东西 %s" % [law.eco.s.bag])
	law.talk.choose(2)
	ok(await until(func(): return not main.busy, 3.0) and not p.frozen and law.talk == null, "走不开")

	# 偷一整轮：自动瞄
	await _at_stall()
	await until(func(): return law.talk != null and law.talk._st == "pick", 6.0)
	law.eco.new_game("canyon", {"jar": 1})
	law.talk.choose(1)
	var walked: float = who("一队甲").beat.t
	w = await _smooth_until(func(): return law.game != null, 3.0)
	var g: Control = law.game
	ok(g != null and g._enter < 0.1 and g.mode == "enter" and w[0] < 5.0, "拉链没从眼前的画面开始拉")
	ok(g._world.world_2d == main.get_viewport().world_2d and g._eye_cam.position.distance_to(main.cam.position) < 0.01, "拉链上的画面不是眼前这条街")
	g._auto = true
	var last: float = g._enter
	var jump := 0.0
	await until(func():
		jump = maxf(jump, absf(g._enter - last))
		last = g._enter
		return g.mode == "play", 4.0)
	ok(jump < 0.05, "拉开的时候跳了 %.2f" % jump)
	law.truce = 0.0
	# 偷的时候警察照走；这一轮先不让他们看见，只看偷
	law.beats["一队"].segs[0].sec = law.beats["一队"].segs[0].sec
	for o in law.police(): o.rule.reach = 1.0
	for o in law.police(): o.rule.near = 0.0
	ok(await until(func(): return g.mode == "result", 75.0), "一轮没结束 %s" % g.mode)
	ok(who("一队甲") == null or who("一队甲").beat.t > walked + 5.0, "偷的时候街上停了")
	ok(g._took.size() > 0, "自动玩什么都没偷到")
	for id in g._took: ok(law.eco.count_stolen(id) > 0, "%s 没记成偷来的" % id)
	ok(law.eco.count("jar", true) - law.eco.count_stolen("jar") == 1, "自己的罐子也记成偷来的了")
	await f(40)
	g._go_back()
	w = await _smooth_until(func(): return law.game == null, 4.0)
	ok(law.game == null and not main.busy and not p.frozen and main.fade.modulate.a == 0.0, "偷完回不到街上")
	await f(60)
	ok(law.cam_off.length() < 1.0, "镜头没回来 %s" % law.cam_off)
	print("LAW 偷到 ", law.eco.s.bag)

	# 自己的包满了：掉回去，不丢、不算偷到
	await fresh("noon", 1352)
	await _open_bag()
	g = law.game
	for i in 16: law.eco.gift("blue_stone", {}, {})
	g._held = 0
	g._hook_home()
	ok(g._took.is_empty() and not g._items[0].taken and g._items[0].pos == g._items[0].home, "包满了还能偷")
	g._finish("end_quit")
	ok(await until(func(): return g.mode == "result", 3.0), "收手没停")
	g._phase_t = 1.0
	g._go_back()
	await until(func(): return law.game == null, 4.0)

	# 偷的时候警察走过来看见了：先提醒，再把手抽出来，回到街上他正在追
	await fresh("noon", 1352)
	await _open_bag()
	g = law.game
	ok(law.eco.steal("jar_seller", "jar").ok, "")
	var a := who("一队甲")
	for s in a.beat.segs:                         # 拨到快走到东头，面朝这边
		if s.faces[0] == 1 and s.steps[0] == a.WALK and s.u1 > 1290.0: a.beat.t = s.from + maxf(0.0, s.sec - 7.0)
	var t := 0
	var warned := -1
	var out := -1
	while t < 1500 and law.game != null:
		if warned < 0 and g.danger == 1: warned = t
		if out < 0 and g.danger == 2: out = t
		await f(1)
		t += 1
	ok(warned >= 0 and out - warned > 60, "被看见之前没提醒 %d %d" % [warned, out])
	ok(law.game == null and t - out < 90 and not p.frozen, "被看见以后 %d 帧才回到街上" % (t - out))
	ok(a.state in [a.ALERT, a.WHISTLE, a.CHASING] and law.carrying == null, "回到街上他该正要追（状态 %d）" % a.state)
	ok(await until(func(): return law.carrying != null, 6.0), "站着不跑没被抓")
	await until(func(): return law.carrying == null, 9.0)
	ok(law.eco.count_stolen("jar") == 0 and law.eco.on_table(law.tables[0].key) == {"jar": 1}, "偷来的没扣下")
	# 三种语言都放得下
	for l in 3:
		main.lang = l
		var tk: Node2D = law.TALK.new()
		tk.law = law
		tk.stall = law.stalls[0]
		for k in tk.TXT: ok(tk._len(tk.TXT[k][l]) < 200.0, "字太长 %s" % tk.TXT[k][l])
		tk.free()
	print("LAW 偷 测完")

func _open_bag() -> void:
	await _at_stall()
	await until(func(): return law.talk != null and law.talk._st == "pick", 6.0)
	law.talk.choose(1)
	await until(func(): return law.game != null and law.game.mode == "play", 6.0)
