extends Node
## 警察和偷窃小游戏的自测（headless），在试手场地里跑：--planet=sand --map=res://data/maps/police_yard.json --lawtest=<哪一份>
##   sight  看见 / 看不见、看着的时候变没用、低头和午睡的空当、两个人看的方向错开、回头前有预兆
##   chase  换层甩掉、变成东西凑近也认不出、露馅马上追、哨声只叫附近的、跟丢以后回得了岗
##   caught 抓到只丢偷来的、画面不跳、东西拿得回来；走远再回来（换块）警察不乱
##   ways   棚顶、后巷、正面变身，三种过法各真的按键走一遍
##   town   真的陶瓦镇里那一个（--planet=sand，不带 --map）：四段各在哪、晌午睡着凑近没事、坡上往两边抓
##   market 真的集市里四段警察各在哪、居民反复上下场节点不涨；rob 三个摊子各偷一次；pinch 街上被抓送到桥头再把东西拿回来；jiway0～2 棚顶 / 桥洞 / 河床带着警察从西口走到东口
##   front  新前景挡没挡住警察（front_selftest.gd，要加 --newlook）
##   race   不算自测，量数：从被看见到被抓几秒、最晚多久反应过来还跑得掉
##   trap   不算自测，量数：梯子在警察身后、死胡同、两头都有警察，这三种跑不跑得掉（环境变量 TRAP=梯子 / 死路 / 两头）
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
	law.truce = 99.0
	await f(12)
	law.truce = 0.0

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
	if which in ["town", "race", "trap", "market", "rob", "pinch"]: await call("_" + which)
	if which == "front": await load("res://scripts/front_selftest.gd").new().run_law(self)
	if which.begins_with("jiway"): await _jiway(int(which.substr(5)))
	for part in ["sight", "chase", "caught", "ways", "steal"]:
		if which == "" or which == part: await call("_" + part)
	print("SELFTEST %s checks=%d fails=%d" % ["PASS" if main.checks > 0 and main.fails == 0 else "FAIL", main.checks, main.fails])
	get_tree().quit(0 if main.fails == 0 else 1)

# ---------------------------------------------------------------- 看
## 近处有东西响：看一眼就接着做自己的事
func _noise() -> void:
	# 查人的朝左坐着，右边 50 像素响一声；她在左边远处
	await fresh("noon", 100)
	var c := who("查人的")
	await wind_to("查人的", c.HOLD)
	var t0: float = c.beat.t
	law.noise(Vector2(520, 300), 60.0)
	await f(3)
	ok(c.facing == 1 and c.state == c.CALM and c.peek > 0.0, "响了没扭头看")
	law.noise(Vector2(420, 300), 60.0)
	await f(3)
	ok(c.facing == 1, "一声接一声，被钉着来回扭头")
	ok(c.beat.t - t0 < 0.1, "扭头看的时候时间表还在走")
	ok(await until(func(): return c.peek <= 0.0, 1.5), "看个没完")
	await f(2)
	ok(c.facing == -1 and c.state == c.CALM and absf(c._x - 470.0) < 0.5 and law.whistles == 0, "看完没回去做自己的事")
	law.noise(Vector2(520, 300), 60.0)
	ok(c.peek <= 0.0, "几秒里又看了一次")
	await until(func(): return c._bored <= 0.0, 8.0)
	law.noise(Vector2(640, 300), 60.0)
	law.noise(Vector2(470, 200), 60.0)
	law.noise(Vector2(470, 404), 60.0)
	ok(c.peek <= 0.0, "太远的、隔一层的也听见了")
	# 走着的一组：听见的停下，同伴跟着停，看完两个人还隔 34
	await wind_to("一队甲", c.WALK)
	var m := who("一队甲")
	var n := who("一队乙")
	law.noise(m.position + Vector2(40, -1), 60.0)
	var at: float = m._x
	await f(40)
	ok(absf(m._x - at) < 0.5 and absf(m._x - n._x - 34.0) < 0.5, "巡逻的没停，或者散了")
	await f(60)
	ok(m.state == m.CALM and absf(m._x - n._x - 34.0) < 0.5 and absf(m._x - at) > 1.0, "看完没接着走")
	# 她就在响的那边、没躲：照样看见
	await fresh("noon", 530)
	c = who("查人的")
	await wind_to("查人的", c.HOLD)
	law.noise(Vector2(520, 300), 60.0)
	ok(await until(func(): return c.state == c.NOTICE, 0.5), "扭头看了却没看见她")
	# 睡着的不理
	await fresh("afternoon", 100)
	c = who("查人的")
	await until(func(): return c.step == c.NAP, 3.0)
	law.noise(Vector2(500, 300), 200.0)
	await f(5)
	ok(c.step == c.NAP and c.peek <= 0.0, "睡着的被响声弄醒了")
	print("LAW 响声 测完")

func _sight() -> void:
	await _noise()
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
	law.beats["一队"].t = 0.0
	await f(2)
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
	ok(await until(func(): return g.state == g.WHISTLE, 3.0), "管事的没喊人")
	ok(await until(func(): return g.state == g.CHASING and absf(g._x - g.home.x) > 4.0, 3.0), "管事的没站起来走过来")
	await tap("down")
	ok(await until(func(): return g.state == g.CALM and absf(g._x - g.home.x) < 1.0, 12.0), "她出了屋，管事的没坐回去 %d" % g.state)
	print("LAW 管事的活动范围 ", g.bounds, " 坐在 ", g.home.x)
	ok(g.bounds.y - g.bounds.x < 140.0, "管事的能走出屋 %s" % g.bounds)
	# 赖在屋里不走：被他抓住，照样送到外面；他自己回得了屋
	p.place(Vector2(2640, 299))
	await f(20)
	await tap("up")
	ok(await until(func(): return law.carrying == g, 12.0), "赖在屋里没被抓（状态 %d）" % g.state)
	ok(await until(func(): return law.carrying == null, 9.0) and absf(p.position.x - law.outs[0].at.x) < 3.0, "没从屋里送出来 %s" % p.position)
	ok(await until(func(): return who("管事的") == null or who("管事的").state == g.CALM, 40.0), "管事的没回屋")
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
		await _go_x(300.0 if way == "up" else 260.0)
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
		_look_pair()
		var na: float = main.fade.modulate.a
		if na < 0.97 and a < 0.97:
			worst[0] = maxf(worst[0], main.cam_pos.distance_to(cam))
			worst[1] = maxf(worst[1], p.position.distance_to(at))
		worst[2] = maxf(worst[2], absf(na - a))
		cam = main.cam_pos
		at = p.position
		a = na
	return worst

## 被拖着的每一帧：两张图攥住的点叠在一起、放的是配对的那一格、脚底齐平
var pairs := {}
func _look_pair() -> void:
	var o: Node2D = law.carrying
	if o == null or not p.carried or o.look.book.grip[o.look.frame] == null: return
	var at: Array = o.look.at()
	var a: Dictionary = look._anims[law.HELD_AS[at[0]]]
	var i: int = at[1] - (2 if at[0] == "grab" else 0)
	var g: Array = a.grip[i]
	var h: Array = o.look.book.grip[o.look.frame]
	var hand := o.position + Vector2((h[0] - 36) * o.facing, h[1] - 64)
	var her := p.position + Vector2((g[0] - 48) * p.facing, g[1] - 60)
	pairs["%s%d" % [at[0], o.facing]] = int(pairs.get("%s%d" % [at[0], o.facing], 0)) + 1
	# 坡上：她的脚照着自己脚下的地挪了几像素（law._settle），按挪过的比；最多 4 像素
	var dy: float = law._settle(o, p.position.x)
	hand.y += dy
	if hand.distance_to(her) > 0.6 or look.frame != int(a.frames[i]) or p.facing != o.facing or absf(p.position.y + 1.0 - o.position.y - dy) > 1.1:
		ok(false, "拖着的两张图没对上 %s 手 %s 她 %s 帧 %d/%d" % [at, hand, her, look.frame, a.frames[i]])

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
		ok(await until(func(): return p.carried, 1.0) and c.z_index > main.area.chen_z, "拎着的手被她盖住了")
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
		# 去桌子那儿一件件拿回来（这里先不让他看见，只查拿得回）
		law.beats["一队"].t = 0.0
		law.truce = 60.0
		p.place(Vector2(444, 299))
		await f(20)
		ok(main.word("hint_table") in main.hint_text(), "站在桌边没提示")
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
	# 往右抓、往左抓都对得上
	await fresh("noon", 520)
	law.catch_her(who("查人的"))
	var w2 := await _smooth_until(func(): return law.carrying == null, 9.0)
	ok(w2[0] < 9.0 and w2[1] < 9.0, "往右抓的时候画面跳了 %s" % [w2])
	print("LAW 对上的格子 ", pairs)
	for k in ["grab", "carry", "putdown"]: for s in [-1, 1]: ok(pairs.has("%s%d" % [k, s]) or k == "putdown" and s == 1, "没看到 %s 朝 %d" % [k, s])
	# 拖到一半换时段：当场放开，不会从此动不了
	for wait in [5, 30, 100, 150, 200]:
		await fresh("noon", 380)
		law.catch_her(who("查人的"))
		await f(wait)
		main.set_part("morning")
		await f(90)
		ok(not p.frozen and not p.carried and not main.busy and law.carrying == null and main.fade.modulate.a == 0.0 and p.state == "ground", "拖到第 %d 帧换时段以后卡住了" % wait)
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
		await _go_x(300.0 if way == "up" else 260.0)
		for k in [[way, 200.0 if way == "up" else 404.0], ["", 2450.0 if way == "up" else 2490.0], ["down" if way == "up" else "up", 300.0]]:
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
			if o.step != o.BUSY and absf(d) < 34.0 and (d < 0.0 or look.state == look.HIDDEN): risk = true      # 别贴着人走、贴着人出来
		if look.state == look.HIDDEN:
			p.sim = {}
			if not risk:
				await tap("hide")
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

## 三个摊主的问答：和萝卜摊主那套格式一样，字放得下、字库里都有
func _check_talks(g: Control) -> void:
	var old: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(g.TALK_PATH))
	var wide := func(t: String) -> float: return g._font.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x
	var room := [0.0, 0, 0.0]                    # 选项多宽、他的话几行、包里飘的字多宽：都不超过原来那套里最长的
	for id in ["radish", "jar_seller", "cloth_seller", "greens_seller"]:
		var tk: Dictionary = g.talk_of(id)
		ok((tk == old) == (id == "radish"), "%s 用的不是自己的问答" % id)
		var picks: Array = tk.topics.duplicate()
		var says: Array = tk.reach + tk.again_ok
		var bad := []
		for q in tk.questions:
			picks += q.opts
			says.append(q.q)
			if q.has("again"):
				says.append(q.again)
				for o in q.opts: for r in tk.again_bad: says.append([0, 1, 2].map(func(i): return r[i] % str(o.t[i]).trim_suffix("。").trim_suffix(".")))
			if q.opts.size() != 3 or not g.ACTS.has(q.act) or (q.has("need") and not tk.questions.any(func(k): return k.opts.any(func(o): return o.get("set", "") == q.need))): bad.append(q.id)
		for o in picks:
			says.append(o.r)
			if not g.ACTS.has(o.act): bad.append(o.act)
			for t in o.t:
				if id == "radish": room[0] = maxf(room[0], wide.call(t))
				elif wide.call(t) > room[0]: bad.append("选项太长 %s %d > %d" % [t, wide.call(t), room[0]])
		for r in says: for t in r:
			var n: int = g._wrap(t, 140.0).size()
			if id == "radish": room[1] = maxi(room[1], n)
			elif n > room[1]: bad.append("话太长 %s %d 行" % [t, n])
		for k in ["feel", "take", "done", "free", "lose"]: for r in tk[k]: for t in r:
			if id == "radish": room[2] = maxf(room[2], wide.call(t))
			elif wide.call(t) > room[2]: bad.append("飘的字太长 %s %d > %d" % [t, wide.call(t), room[2]])
		if id != "radish":
			var all := JSON.stringify(tk)
			for w in ["萝卜", "radis", "Radis", "废钱"]: if w in all: bad.append("还在聊 " + w)
			for ch in all: if ch.unicode_at(0) > 32 and not g._font.has_char(ch.unicode_at(0)): bad.append("字库没有 " + ch)
		ok(bad.is_empty(), "%s 的问答：%s" % [id, bad])
	print("LAW 问答 原来那套最长：选项 %d，话 %d 行，飘字 %d" % room)

func _steal() -> void:
	await fresh("noon", 1352)
	ok(main.word("hint_stall") in main.hint_text(), "摊前没提示")
	await _at_stall()
	law.eco.new_game("canyon", {"shard": 8})
	var w := await _smooth_until(func(): return law.talk != null and law.talk._st == "pick", 6.0)
	ok(law.talk != null and w[0] < 5.0 and w[2] == 0.0, "走近摊主时镜头跳了 %s" % [w])
	ok(absf(p.position.x - 1366.0) < 5.0 and p.facing == 1, "没站到摊前 %s" % p.position)
	ok(main.eco == law.eco, "main.eco 没接上")
	ok(await until(func(): return main._cam_at(p.position).distance_to(main._cam_target()) > 15.0, 2.0), "镜头没滑到两个人中间")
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
	_check_talks(g)
	ok(g._tex.portrait_head.resource_path.contains("/jar_seller/") and g._tex.portrait_bg.resource_path.contains("/jar_seller/"), "半身像不是卖罐子的自己的")
	for id in ["shard", "jar", "clay_bowl", "salt", "cloth", "greens", "melon_strip"]:
		var t: Texture2D = law.icon(id)
		ok(t != null and t.get_width() <= 9 and t.get_height() <= 9 and ResourceLoader.exists("res://art/steal/item_%s.png" % id), "缺图标或者太大 %s" % id)
	for who_id in ["jar_seller", "cloth_seller", "greens_seller"]:
		for l in 3:
			var nm: String = g.PLATES[who_id][l]
			ok(g.bar_room(nm, l) >= 24.0, "走神条被名字挤没了 %s 剩 %.0f" % [nm, g.bar_room(nm, l)])
			print("LAW 走神条 ", nm, " 剩 ", g.bar_room(nm, l))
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
		for one in ["jar_seller", "cloth_seller", "greens_seller", "谁都行"]:
			tk.stall = {"owner": one}
			for k in ["hello", "sold", "poor", "empty", "full"]: ok(tk._len(tk.line(k)) < 300.0 and tk.line(k) != "", "字太长 %s" % tk.line(k))
		tk.free()
	print("LAW 偷 测完")

func _open_bag() -> void:
	await _at_stall()
	await until(func(): return law.talk != null and law.talk._st == "pick", 6.0)
	law.talk.choose(1)
	await until(func(): return law.game != null and law.game.mode == "play", 6.0)

# ---------------------------------------------------------------- 真的陶瓦镇
func _town() -> void:
	if main.area.book.get("cast", {}) != {}: return
	var o0: Vector2 = main.people.corner("sand_zhenxi")
	var cop := "车马店的警察"
	for k in [["morning", 450, "walk"], ["afternoon", 1478, "sit"], ["evening", 1300, "walk"], ["noon", 1168, "nap"]]:
		await fresh(k[0], o0.x + k[1] + 160.0, o0.y + 402.0)
		ok(await until(func(): return who(cop) != null, 4.0), "%s 没上场" % k[0])
		var c := who(cop)
		if c == null: continue
		ok(c.act == k[2] and absf(c._x - o0.x - k[1]) < 170.0, "%s 不在该在的地方 %s %.0f" % [k[0], c.act, c._x - o0.x])
		ok(absf(c.position.y - 1.0 - o0.y - (343.0 if k[0] == "noon" else 404.0)) < 8.0, "%s 站错了层 %.0f" % [k[0], c.position.y - o0.y])
	ok(law.tables.size() == 2 and law.outs.size() == 2 and law._flags.size() == 9 and law._indoor_seats.size() == 1, "桌子、落点、旗子、屋里的凳子不对 %s" % [[law.tables.size(), law.outs.size(), law._flags, law._indoor_seats]])
	# 晌午：真的按键进屋、爬上楼、走到他跟前站着，再从他面前走过去
	await fresh("noon", o0.x + 1100.0, o0.y + 408.0)
	await tap("up")
	await f(40)
	await _go_x(o0.x + 1128.0)
	p.sim = {"up": true}
	await until(func(): return absf(p.position.y - o0.y - 343.0) < 3.0 and p.state == "ground", 4.0)
	p.sim = {}
	var c := who(cop)
	for x in [1150.0, 1230.0, 1146.0]:
		await _go_x(o0.x + x)
		await f(150)
	ok(absf(p.position.y - o0.y - 343.0) < 3.0 and c.state == c.CALM and c.step == c.NAP and law.whistles == 0, "楼上凑近看，把他吵醒了 状态 %d 她在 %s" % [c.state, p.position - o0])
	# 坡上抓：她在上坡、在下坡，两边坡各一次
	await fresh("afternoon", o0.x + 1300.0, o0.y + 405.0)
	c = who(cop)
	for k in [[1560, 1540], [1540, 1560], [1890, 1908], [1908, 1890], [1440, 1420]]:
		c._go(c.BACK)
		var y: float = main.area.floors_at(o0.x + k[0]).reduce(func(a, b): return maxf(a, b if b < o0.y + 560.0 else a), 0.0)
		c.ground_fn = main.area.ground_line(Vector2(o0.x + k[0], y))
		c._x = o0.x + k[0]
		c.bounds = Vector2(o0.x + 1200, o0.x + 1950)
		c._stand()
		p.place(Vector2(o0.x + k[1], float(c.ground_fn.call(o0.x + k[1])) - 1.0))
		main.snap_cam()
		law.truce = 99.0
		law.catch_her(c)
		var deep := 0.0
		var hop := 0.0
		var when := ""
		var turned := false
		var toward := signi(k[1] - k[0])
		var was := p.position
		var first := true
		for i in 700:
			await f(1)
			if law.carrying == null: break
			if main.fade.modulate.a < 0.97:
				if not first and p.position.distance_to(was) > hop:
					hop = p.position.distance_to(was)
					when = "第 %d 帧 %s %s" % [i, c.look.at(), p.position - was]
				if i == 40: turned = c.facing != toward
				first = false
				deep = maxf(deep, p.position.y - float(c.ground_fn.call(p.position.x)))
			else: first = true
			was = p.position
		ok(law.carrying == null and deep < 6.0 and hop < 9.0, "坡上从 %s 抓：陷进地里 %.1f，一帧最多跳 %.1f" % [k, deep, hop])
		ok(absf(p.position.x - o0.x - 60.0) < 3.0, "坡上抓完没送到飞船旁边 %.0f" % (p.position.x - o0.x))
		print("LAW 坡 ", k, " 陷 %.1f 跳 %.1f" % [deep, hop], " 从脚边滑过去了 " if turned else " 原地抓 ", when)
		ok(turned == (k in [[1560, 1540], [1890, 1908]]), "坡上从 %s 抓，朝向不对" % [k])
		await f(60)
	print("LAW 镇子 测完")

# ---------------------------------------------------------------- 量数，不算自测
func _race() -> void:
	ok(true, "")
	var c: Node2D
	for d in ([40, 60, 80, 100, 125] if OS.get_environment("RACE") == "" else [int(OS.get_environment("RACE"))]):
		await fresh("noon", 470.0 - d)
		await wind_to("查人的", who("查人的").HOLD)
		var t := 0
		while who("查人的").state == who("查人的").CALM and t < 200:
			await f(1)
			t += 1
		var a := 0
		while law.carrying == null and a < 900:
			await f(1)
			a += 1
		var row := "站着不动 %.2f 秒被抓" % (a / 60.0)
		await until(func(): return law.carrying == null, 9.0)
		for way in ["快走上梯子", "快走一直跑", "走上梯子"]:
			var last := -1.0
			for r in range(10, 45):
				await fresh("noon", 470.0 - d)
				await wind_to("查人的", who("查人的").HOLD)
				c = who("查人的")
				await until(func(): return c.state != c.CALM, 3.0)
				await f(r * 6)
				if law.carrying != null: break
				p.sim = {"left": true}
				if way != "走上梯子": p.sim["run"] = true
				var safe := false
				for i in 420:
					await f(1)
					if way != "快走一直跑" and p.state != "climb" and absf(p.position.x - 300.0) < 7.0: p.sim = {"up": true}
					if law.carrying != null: break
					if c.state in [c.GO, c.SEARCH, c.LEAN]:
						safe = true
						break
				p.sim = {}
				if law.carrying != null:
					await until(func(): return law.carrying == null, 9.0)
				if not safe: break
				last = r * 0.1
			row += "；%s 最晚 %.1f 秒" % [way, last]
		print("LAW 量 离他 %d：%s" % [d, row])

## 把一个警察摆到 x、朝 facing 站着
func _put(id: String, x: float, facing: int) -> Node2D:
	await wind_to(id, who(id).HOLD, facing)
	var c := who(id)
	c._ring = x - c.beat.x_of(c.who_i)
	c._x = x
	c._stand()
	return c

## 她站在 x，警察站在 cops（[名字, 在哪, 朝哪]）。被看见以后等 r 秒，往右冲，离面前的警察 leap 像素时起跳（0 = 不跳；away = 往左跑到墙根）；ladder：到了梯子就爬
func _dash(x: float, cops: Array, r: float, leap: float, ladder := false, away := false) -> bool:
	await fresh("noon", x)
	law.truce = 99.0
	var on: Array = []
	for k in cops: on.append(await _put(k[0], k[1], k[2]))
	for o in law.police(): if not o in on: o.process_mode = Node.PROCESS_MODE_DISABLED
	p.place(Vector2(x, 299.0))
	law.truce = 0.0
	var c: Node2D = on[0]
	if not await until(func(): return on.any(func(o): return o.state != o.CALM), 3.0): return true
	await f(roundi(r * 60.0))
	var quiet := 0
	p.sim = {"left" if away else "right": true, "run": true}
	for i in 480:
		if law.carrying != null: break
		if leap > 0.0 and c._x > p.position.x and c._x - p.position.x < leap: p.sim["jump"] = true
		if ladder and p.state != "climb" and absf(p.position.x - 300.0) < 7.0: p.sim = {"up": true}
		await f(1)
		quiet = quiet + 1 if on.all(func(o): return not o.state in [o.NOTICE, o.ALERT, o.WHISTLE, o.CHASING]) else 0
		if quiet > 60 and i > 90: break
	p.sim = {}
	var ok_ := law.carrying == null
	if not ok_: await until(func(): return law.carrying == null, 9.0)
	return ok_

func _trap() -> void:
	ok(true, "")
	var kind := OS.get_environment("TRAP")
	var a := "查人的"
	var b := "一队甲"
	var rows := []
	if kind == "晚跳":                     # 他已经要追过来了，再跳过他头顶
		for d in [60, 80, 125]:
			var line := ""
			for r in [1.2, 1.5, 1.7, 2.0]:
				var ways := ""
				for leap in [80.0, 95.0, 110.0, 130.0, 160.0]: if await _dash(68.0, [[a, 68.0 + d, -1]], r, leap): ways += "跳%d " % leap
				line += "  %.1f秒:%s" % [r, ways if ways != "" else "×"]
			print("LAW 困 死路晚跳，离他 %d" % d, line)
	if kind == "多宽":                     # 身后留多长，光往回跑就甩得掉
		for d in [40, 80, 125]:
			var line := ""
			for r in [0.3, 0.6, 1.0, 1.4]:
				var need := -1
				for w in range(20, 420, 20):
					if await _dash(8.0 + w, [[a, 8.0 + w + d, -1]], r, 0.0, false, true):
						need = w
						break
				line += "  %.1f秒动身:%d" % [r, need]
			print("LAW 困 身后要多长，离他 %d" % d, line)
	for d in [40, 80, 125]:
		if kind == "梯子": for far in [50, 150]: rows.append(["梯子在他身后 %d，她离他 %d" % [far, d], 300.0 - far - d, [[a, 300.0 - far, -1]], true])
		if kind == "死路": for w in [10, 60]: rows.append(["身后 %d 是墙，她离他 %d" % [w, d], 8.0 + w, [[a, 8.0 + w + d, -1]], false])
		if kind == "两头":
			rows.append(["两头各离 %d，没梯子" % d, 1000.0, [[a, 1000.0 + d, -1], [b, 1000.0 - d, 1]], false])
			rows.append(["两头各离 %d，梯子在中间，离她 0" % d, 300.0, [[a, 300.0 + d, -1], [b, 300.0 - d, 1]], true])
	for k in rows:
		if k[1] < 8.0: continue
		var line := ""
		for r in [0.3, 0.6, 0.9, 1.2, 1.5, 1.8, 2.1]:
			var ways := ""
			for leap in [0.0, 50.0, 70.0, 95.0]:
				if k[3] and kind == "两头" and leap > 0.0: continue
				if await _dash(k[1], k[2], r, leap, k[3]): ways += "冲" if leap == 0.0 else "跳%d" % leap
			line += "  %.1f秒:%s" % [r, ways if ways != "" else "×"]
		print("LAW 困 ", k[0], line)

# ---------------------------------------------------------------- 真的集市
const DUTY := {                          # 每一段该有谁、在哪一块、在哪一段路上、在做什么
	"morning": [["桥头查人的", "sand_ji_s1", 1118, 1118, "sit"], ["鼓楼查人的", "sand_ji_s3", 345, 345, "stand"], ["西街巡逻甲", "sand_ji_s2", 20, 640, "walk"], ["西街巡逻乙", "sand_ji_s2", 20, 640, "walk"]],
	"noon": [["桥头查人的", "sand_ji_s1", 1118, 1118, "nap"], ["鼓楼查人的", "sand_ji_s3", 345, 345, "busy"]],
	"afternoon": [["桥头查人的", "sand_ji_s1", 1118, 1118, "sit"], ["鼓楼查人的", "sand_ji_s3", 345, 345, "stand"], ["西街巡逻甲", "sand_ji_s2", 20, 640, "walk"], ["西街巡逻乙", "sand_ji_s2", 20, 640, "walk"],
		["东街巡逻甲", "sand_ji_s3", 605, 1085, "walk"], ["东街巡逻乙", "sand_ji_s3", 605, 1085, "walk"]],
	"evening": []}

## 街面在 x 处多高：从卖罐子的脚下顺着地走过去，不会认成棚顶
var _line := Callable()
func _street(x: float) -> float:
	if not _line.is_valid():
		var o: Vector2 = main.people.corner("sand_ji_s2")
		_line = main.area.ground_line(o + Vector2(244, 601))
	return _line.call(x)

func _market() -> void:
	var on_duty: int = main.people.cast.filter(func(c): return c.kind == "police").size()
	print("LAW 集市 一开始在册 ", on_duty)
	# 正等着重画的时候换时段：旧的桌子不能再画一次（会刷一串「Drawing is only allowed」，日志里有 ERROR 就算没过）
	for part in DUTY:
		for n in [law._desks, law._icons, law._indoor]: if is_instance_valid(n): n.queue_redraw()
		main.set_part(part)
		await f(3)
	for part in DUTY:
		await fresh(part, main.people.corner("sand_ji_s2").x + 900.0, _street(main.people.corner("sand_ji_s2").x + 900.0))
		var names: Array = main.people.cast.filter(func(c): return c.kind == "police" and str(c.spec.area).begins_with("sand_ji")).map(func(c): return c.spec.id)
		var want: Array = DUTY[part].map(func(d): return d[0])
		names.sort()
		want.sort()
		ok(names == want, "%s 集市该有 %s，现在 %s" % [part, want, names])
		for d in DUTY[part]:
			var o: Vector2 = main.people.corner(d[1])
			var x: float = o.x + (d[2] + d[3]) / 2.0
			await fresh(part, x, _street(x))
			law.truce = 99.0
			ok(await until(func(): return who(d[0]) != null, 3.0), "%s %s 没上场" % [part, d[0]])
			var c := who(d[0])
			if c == null: continue
			ok(c._x >= o.x + d[2] - 40.0 and c._x <= o.x + d[3] + 40.0 and c.act == d[4], "%s %s 在 %.0f，%s" % [part, d[0], c._x - o.x, c.act])
			ok(absf(c.position.y - 1.0 - _street(c._x)) < 2.0, "%s %s 没站在街面上，差 %.0f" % [part, d[0], c.position.y - 1.0 - _street(c._x)])
			if part == "afternoon": print("LAW 集市 %s 能走 %.0f～%.0f，街面 %.0f" % [d[0], c.bounds.x - o.x, c.bounds.y - o.x, c.position.y - o.y])
	await _folk()
	print("LAW 集市的警察 测完")

## 居民反复上下场：换时段十轮，再走远走回来六趟，节点和孤儿节点（造了没挂上的）都不涨；坐着的人有小凳，跟着他一起放掉
func _folk() -> void:
	var here: float = main.people.corner("sand_ji_s2").x + 400.0
	var far: float = main.people.corner("sand_ji_s5").x + 300.0
	var count := func() -> Array: return [int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)), int(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT))]
	await fresh("noon", here, _street(here))
	var sat: Array = main.residents.filter(func(r): return r.spec.has("seat"))
	ok(sat.size() >= 2 and sat.size() < main.residents.size() and main.residents.all(func(r): return r.has_node("Seat") == r.spec.has("seat")), "该坐的没有小凳，或者站着的也有")
	var stools: Array = sat.map(func(r): return r.get_node("Seat"))
	for turn in ["换时段", "走远再回来"]:
		var was := []
		var times := 0
		for i in (11 if turn == "换时段" else 7):
			if turn == "换时段": for part in ["afternoon", "evening", "morning", "noon"]:
				main.set_part(part)
				times += main.residents.size()
				await f(2)
			else:
				var old: Array = main.residents.duplicate()
				for x in [far, here]:
					p.place(Vector2(x, _street(x) - 1.0))
					main.snap_cam()
					await f(20)
				times += old.filter(func(r): return not is_instance_valid(r)).size()
			await f(20)
			if i == 0: was = count.call()              # 第一轮不算：有些东西头一次用才造
		var now: Array = count.call()
		ok(times > 20, "%s：居民没怎么上下场，只有 %d 人次" % [turn, times])
		ok(now[0] <= was[0] and now[1] <= was[1], "%s：上下场 %d 人次，节点 %d → %d，孤儿节点 %d → %d" % [turn, times, was[0], now[0], was[1], now[1]])
		print("LAW 居民%s %d 人次：节点 %d → %d，孤儿节点 %d → %d" % [turn, times, was[0], now[0], was[1], now[1]])
	ok(stools.all(func(q): return not is_instance_valid(q)), "人走了小凳还在")

## 三个摊子：晌午街上没有巡逻，各走近、开包，偷到两件就收手（一整轮在试手场地里测过了）
func _rob() -> void:
	for owner in ["jar_seller", "cloth_seller", "greens_seller"]:
		await fresh("noon", main.people.corner("sand_ji_s2").x + 300.0, _street(main.people.corner("sand_ji_s2").x + 300.0))
		var s: Dictionary = law.stalls.filter(func(q): return q.owner == owner)[0]
		p.place(Vector2(s.stand - 12.0, _street(s.stand - 12.0) - 1.0))
		main.snap_cam()
		await f(20)
		ok(main.word("hint_stall") in main.hint_text(), "%s 摊前没提示" % owner)
		var man: Array = main.residents.filter(func(r): return absf(r.position.x - s.at) < 4.0)
		ok(man.size() == 1, "%s 摊后面没有人" % owner)
		await tap("interact")
		ok(await until(func(): return law.talk != null and law.talk._st == "pick", 6.0), "%s 走不到摊前，在 %s" % [owner, p.position])
		if law.talk == null: continue
		law.talk.choose(1)
		ok(await until(func(): return law.game != null and law.game.mode == "play", 6.0), "%s 包没打开" % owner)
		var g: Control = law.game
		if g == null: continue
		ok(g._talk == g.talk_of(owner) and g._talk.has("liar") and g._items.size() > 0, "%s 的问答或者货不对" % owner)
		g._auto = true
		ok(await until(func(): return g._took.size() >= 2 or g.mode == "result", 60.0) and g._took.size() > 0, "%s 什么都没偷到" % owner)
		for id in g._took: ok(law.eco.count_stolen(id) > 0, "%s 的 %s 没记成偷来的" % [owner, id])
		if g.mode != "result": g._finish("end_quit")
		ok(await until(func(): return g.mode == "result", 5.0), "%s 收手没停" % owner)
		print("LAW 集市 %s 偷到 %s" % [owner, g._took])
		await f(40)
		g._go_back()
		ok(await until(func(): return law.game == null and not main.busy, 4.0) and not p.frozen, "%s 偷完回不到街上" % owner)
	print("LAW 集市的摊子 测完")

func _pinch() -> void:
	# 每个能抓人的地方：偷了东西被抓 → 送到桥头 → 东西在桥头桌上，趁他睡着拿回来
	for k in [["西街巡逻甲", "afternoon"], ["东街巡逻乙", "afternoon"], ["鼓楼查人的", "afternoon"], ["桥头查人的", "afternoon"], ["桥头查人的", "noon"]]:
		var d: Array = DUTY[k[1]].filter(func(q): return q[0] == k[0])[0]
		var o: Vector2 = main.people.corner(d[1])
		var x: float = o.x + (d[2] + d[3]) / 2.0
		await fresh(k[1], x, _street(x))
		law.truce = 99.0
		await until(func(): return who(k[0]) != null, 3.0)
		var c := who(k[0])
		p.place(Vector2(c._x + 30.0 * c.facing, _street(c._x + 30.0 * c.facing) - 1.0))
		main.snap_cam()
		_loot()
		law.catch_her(c)
		var w := await _smooth_until(func(): return law.carrying == null, 9.0)
		ok(w[0] < 9.0 and w[1] < 9.0 and w[2] < 0.12, "%s 抓走时画面跳了：镜头 %.1f 人 %.1f 土色 %.2f" % [k[0], w[0], w[1], w[2]])
		var out: Dictionary = law.out_of("集市主街")
		ok(absf(p.position.x - out.at.x) < 3.0 and absf(p.position.y - out.at.y) < 6.0 and not p.frozen and not main.busy, "%s 没送到桥头外面，在 %s，该在 %s" % [k[0], p.position, out.at])
		ok(main.area.stream.is_on(main.area.stream.block_at(p.position + Vector2(0, -10))), "%s 送到的地方图还没到" % k[0])
		var t: Dictionary = law.table_of("集市主街")
		ok(law.eco.on_table(t.key) == {"jar": 1, "clay_bowl": 1, "salt": 1}, "%s 桌上不对 %s" % [k[0], law.eco.on_table(t.key)])
		await f(300)
		ok(law.carrying == null and p.state == "ground", "%s 放下以后又出事了" % k[0])
		if k[1] != "noon": continue
		# 晌午他在桌子后面睡：走过去按键拿，一件件拿光，他不醒
		await until(func(): return who(k[0]) == null or who(k[0]).state == c.CALM, 60.0)
		p.place(Vector2(t.rect.position.x - 8.0, _street(t.rect.position.x - 8.0) - 1.0))
		main.snap_cam()
		await f(20)
		ok(main.word("hint_table") in main.hint_text(), "桥头桌边没提示")
		for i in 3:
			await tap("interact")
			await f(60)
		ok(law.eco.on_table(t.key).is_empty() and law.whistles == 0, "没拿光 %s，吹哨 %d" % [law.eco.on_table(t.key), law.whistles])
	print("LAW 集市被抓 测完")

var _seen_log := {}
var _met := {}                           # 走这一趟时，每个警察离她最近的时候横着差多远
var _watching := false
func _watch(tag: String) -> void:
	_watching = true
	while _watching:
		for o in law.police():
			_met[o.id] = minf(_met.get(o.id, INF), absf(o.position.x - p.position.x))
			if o.state != o.CALM: _seen_log["%s 被%s看见" % [tag, o.id]] = p.position.round()
		await f(1)

## 三条路带着警察走：借 town_selftest.gd 的走法（中间不许踩街面）。只走下午：下午人最多，早上那几个人下午也在同样的地方
func _jiway(i: int) -> void:
	var t: Node = load("res://scripts/town_selftest.gd").new()
	main.add_child(t)
	t.set("main", main)
	t.p = p
	t.look = look
	t.town = main.area.town
	t.slice = Vector2i(i, 3)
	for part in ["afternoon"]:
		main.set_part(part)
		law.truce = 0.0
		var tag: String = "%s %s" % [part, t.WAYS.keys()[i]]
		_met.clear()
		_watch(tag)
		await t._ways()
		_watching = false
		await f(2)
		# 每个该在岗的都真的从他脚下（头顶）过去了，不然「没被看见」不算数
		for d in DUTY[part]: ok(_met.get(d[0], INF) < 60.0, "%s 没从%s那儿经过 %s" % [tag, d[0], _met])
		ok(law.whistles == 0 and law.caught_n == 0, "%s 吹了 %d 次哨，抓了 %d 次" % [tag, law.whistles, law.caught_n])
	ok(_seen_log.is_empty(), "走着走着被看见了 %s" % _seen_log)
	print("LAW 集市 ", t.WAYS.keys()[i], " 带着警察走通")
