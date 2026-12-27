extends Node
## 章鱼怪躲藏的自测（headless）：main.gd 收到 --hidetest 时建这个节点跑。按键全走 player.sim，和真的按键同一条路。

var main: Node
var p: CharacterBody2D
var look: Node2D
var spots := 0
var kinds := {}

func f(n: int) -> void:
	for i in n: await get_tree().physics_frame

func ok(cond: bool, what: String) -> void:
	main._ok(cond, "躲藏 " + what)

func at(area: String, node: String, dx := 0.0) -> void:
	if main.area.id != area: main.load_area(area, node)
	p.sim = {}
	main.enter_at(node)
	if dx != 0.0:
		var y: float = main.area.follow(-1, main.area.v(main.area.nodes[node]), dx)
		p.place(Vector2(p.position.x + dx, y - 12.0))
	await f(24)

## 点一下键
func tap(keys: Array, hold := {}) -> void:
	p.sim = hold.duplicate()
	for k in keys: p.sim[k] = true
	await f(3)
	p.sim = hold.duplicate()

func run() -> void:
	p = main.player
	p.sim_on = true
	look = p.look
	# 分两份同时跑：--hidetest=move 躲藏、按键、爬梯、墙；--hidetest=patrol 巡逻的人；只写 --hidetest 就全测
	var args := OS.get_cmdline_user_args()
	if "--hidetest=ground" in args:           # 触手贴地、影子、环境光
		await load("res://planets/scripts/ground_selftest.gd").new().run(self)
		print("SELFTEST %s checks=%d fails=%d" % ["PASS" if main.fails == 0 else "FAIL", main.checks, main.fails])
		get_tree().quit(0 if main.fails == 0 else 1)
		return
	if not "--hidetest=patrol" in args:
		await _every_spot()
		await _keys()
		await _walls()
	if not "--hidetest=move" in args: await _guard()
	print("SELFTEST %s checks=%d fails=%d" % ["PASS" if main.fails == 0 else "FAIL", main.checks, main.fails])
	get_tree().quit(0 if main.fails == 0 else 1)

# ---------------------------------------------------------------- 每个区域，每个节点和每条路的中间都躲一次
func _every_spot() -> void:
	for id in main.world.planets.canyon.areas:
		main.load_area(id, "")
		var places: Array[Vector2] = []
		for fp in main.area.floor_paths:
			var a: Vector2 = fp.points[0]
			var b: Vector2 = fp.points[-1]
			for x in [a.x, (a.x + b.x) / 2, b.x]:
				var q := Vector2(roundf(x), main.area.path_y(main.area.floor_paths.find(fp), x, a.y))
				if not places.any(func(o): return o.distance_to(q) < 12.0): places.append(q)
		var n := 0
		kinds = {}
		for q in places:
			p.sim = {}
			p.place(q + Vector2(0, -10))
			await f(30)
			if p.state != "ground":
				ok(false, "%s (%d,%d) 没站住" % [id, q.x, q.y])
				continue
			if await _once("%s (%d,%d)" % [id, q.x, q.y]): n += 1
		spots += n
		ok(n >= 3, "%s 只躲成 %d 次" % [id, n])
		print("HIDE %s 试了 %d 个地方，躲成 %d 次，变成 %s" % [id, places.size(), n, kinds])

func _once(where: String) -> bool:
	var from := p.position
	await tap(["hide"])
	var t := 3
	while look.state == look.CURLING and t < 120:
		await f(1)
		t += 1
	var good: bool = look.state == look.HIDDEN and look.disguised()
	ok(good and t >= 60 and t <= 75, "%s 没躲成（状态 %d，%d 帧）" % [where, look.state, t])
	if not good: return false
	ok(p.position.distance_to(from) < 1.5, "%s 躲的时候挪了 %s" % [where, p.position - from])
	var kind: String = look.last.kind
	kinds[kind] = int(kinds.get(kind, 0)) + 1
	# 伪装要有东西、贴着地：正中间那几列最低的不透明像素离脚底不超过 3 像素
	var im: Image = look._rest[0].get_image()
	var u := im.get_used_rect()
	ok(u.size.x >= 8 and u.size.y >= 6, "%s 变出来的东西太小 %s" % [where, u])
	var gap := 99
	for x in range(u.position.x, u.end.x):
		for y in range(im.get_height() - 1, -1, -1):
			if im.get_pixel(x, y).a > 0.5:
				gap = mini(gap, absi(y - look._pad - look.MIMIC.FY - look._drop(x - look.MIMIC.FX)))
				break
	ok(gap <= 3, "%s 伪装离地 %d 像素" % [where, gap])
	await f(20)
	ok(look.state == look.HIDDEN, "%s 自己跑出来了" % where)
	await tap(["hide"])
	await f(36)
	ok(look.state == look.FREE and not p.locked and p.position.distance_to(from) < 1.5, "%s 再按一次没出来" % where)
	return true

# ---------------------------------------------------------------- ↓ 只管往下，躲是另一个键
func _keys() -> void:
	# 普通地面：点、按住、跑着按，什么都不发生，也没有往下的提示
	await at("canyon", "landing")
	var from := p.position
	ok(p.down_does() == "" and main.hint_text() == main.word("hint_free"), "普通地面不该有往下的提示：" + main.hint_text())
	await tap(["down"])
	await f(20)
	p.sim = {"down": true}
	await f(80)
	ok(look.state == look.FREE and p.position.distance_to(from) < 1.0 and p.state == "ground", "普通地面按 ↓ 应该什么都不发生")
	p.sim = {"down": true, "right": true}
	await f(40)
	p.sim = {}
	ok(look.state == look.FREE and p.position.x > from.x + 50.0, "按着 ↓ 应该照样能走")

	# 梯子口：↓ 下梯子；梯子上不能躲；梯子口能躲
	await at("canyon_windstairs", "winch")
	ok(main.hint_text().contains(main.word("hint_ladder")), "梯子口没提示下梯子：" + main.hint_text())
	await tap(["hide"])
	await f(80)
	ok(look.state == look.HIDDEN and p.state == "ground", "梯子口按 X 应该躲")
	ok(main.hint_text() == main.word("hint_hidden"), "躲着的提示不对：" + main.hint_text())
	await tap(["down"])
	await f(20)
	ok(look.state == look.HIDDEN and p.state == "ground", "躲着的时候 ↓ 不该有反应")
	await tap(["hide"])
	await f(40)
	p.sim = {"down": true}
	await f(30)
	ok(p.state == "climb" and look.state == look.FREE, "梯子口按 ↓ 应该下梯子")
	p.sim = {}
	await f(3)
	await tap(["hide"])
	await f(10)
	ok(look.state == look.FREE and p.state == "climb", "梯子上不能躲")
	await _climb_frames()

	# 平台：站着有提示，点一下 ↓ 落下去；躲是躲、不会落；跑着也落得下去；落下去以后一直按着不会接着穿
	await at("canyon_foldshore", "drying", -40)
	from = p.position
	ok(p.down_does() == "drop" and main.hint_text().contains(main.word("hint_drop")), "平台上没提示跳下去：" + main.hint_text())
	await tap(["hide"])
	await f(80)
	ok(look.state == look.HIDDEN and p.position.distance_to(from) < 1.5, "平台上按 X 应该躲在平台上")
	await tap(["hide"])
	await f(40)
	p.sim = {"down": true}
	await f(90)
	ok(p.is_on_floor() and p.position.y > from.y + 30.0 and look.state == look.FREE, "平台上按 ↓ 没落下去 %s" % p.position)
	await at("canyon_foldshore", "drying", -60)
	p.sim = {"right": true}
	await f(12)
	await tap(["down"], {"right": true})
	await f(60)
	p.sim = {}
	ok(p.is_on_floor() and p.position.y > from.y + 30.0, "跑着按 ↓ 没落下去 %s" % p.position)
	for both in [["down", "jump"], ["jump"]]:             # 跳和 ↓ 同一帧按：往下；先跳、蓄力时再按 ↓：也往下，不会先蹦一下
		await at("canyon_foldshore", "drying", -40)
		await tap(both)
		if both.size() == 1: await tap(["down"])
		var up := p.position.y
		for i in 60:
			await f(1)
			up = minf(up, p.position.y)
		ok(p.position.y > from.y + 30.0 and up > from.y - 2.0, "跳和 ↓ 一起按应该往下 %s 最高 %.0f" % [p.position, up])

	# 岔口：按着 ↓ 走下面那条
	for d in [40, 24, 8, 0]:            # 离岔口多远开始按着 ↓
		await at("canyon_colorhouse", "turn", -100)
		p.sim = {"right": true}
		while p.position.x < 423 - d: await f(1)
		var down_there: bool = main.area.floor_paths[p.on_path].b != "low"
		ok(["hint_fork", "hint_stair"].any(func(k): return main.hint_text().contains(main.word(k + ("" if down_there else "_up")))), "岔口前 %d 像素没提示：%s" % [d, main.hint_text()])
		p.sim["down"] = true
		await f(70)
		p.sim = {}
		await f(10)
		ok(p.position.x > 470 and p.position.y > 215, "岔口前 %d 像素按 ↓ 没走下面 %s" % [d, p.position])
	await at("canyon_colorhouse", "turn", 6)
	p.sim = {"down": true}              # 先按 ↓ 再按 →：也算选路
	await f(5)
	p.sim["right"] = true
	await f(50)
	ok(p.position.x > 460 and p.position.y > 215, "岔口 ↓ 再 → 没走下面 %s" % p.position)

	await _way_down()

	# 跑着按 X：停在原地躲好，手没松也不出来，松开再按才出来
	await at("canyon", "landing")
	p.sim = {"right": true}
	await f(40)
	p.sim["hide"] = true
	await f(1)
	var x := p.position.x
	await f(100)
	ok(look.state == look.HIDDEN and absf(p.position.x - x) < 1.5, "跑着按 X 应该停在原地躲好，手没松也不出来")
	p.sim = {"right": true}
	await f(20)
	ok(look.state == look.HIDDEN, "右键一直没松过，不该出来")
	p.sim = {}
	await f(4)
	p.sim = {"right": true}
	await f(60)
	ok(look.state == look.FREE and p.position.x > x + 20.0, "松开再按右应该出来接着走")

	await at("canyon", "landing")
	p.sim = {"hide": true}
	await f(200)
	ok(look.state == look.HIDDEN, "按住 X 不放应该一直躲着")
	p.sim = {}

	await at("canyon", "landing")
	p.sim = {"jump": true}
	await f(4)
	ok(p.motion() == "crouch", "起跳要先蓄力，现在是 " + p.motion())
	p.sim["hide"] = true
	var top := p.position.y
	var frames := {}
	for i in 70:
		await f(1)
		top = minf(top, p.position.y)
		frames[look.frame] = true
		if i == 6: p.sim.erase("hide")
		if i == 12: p.sim["hide"] = true
		if i == 14: p.sim.erase("hide")
		if look.state != look.FREE: ok(false, "空中 / 蓄力时躲成了（第 %d 帧）" % i)
	var h := 228.0 - top
	ok(h > 44.0 and h < 53.0 and p.is_on_floor(), "跳的高度不对：%.1f" % h)
	for k in [26, 27, 28, 29, 30, 31, 32, 33]: ok(frames.has(k), "跳的时候少了第 %d 帧" % k)
	print("HIDE 跳 %.1f 像素，按键规则测完" % h)

	# 跑着落地：压扁 32 → 起步第二帧 21 → 走的第一帧 8，每帧 6 个物理帧
	await at("canyon", "west", 40)
	p.sim = {"right": true}
	await f(40)
	p.sim["jump"] = true
	var runs := []
	for i in 75:
		await f(1)
		if runs.is_empty() or runs[-1][0] != look.frame: runs.append([look.frame, 0])
		runs[-1][1] += 1
	p.sim = {}
	var k0 := runs.find_custom(func(r): return r[0] == 32)
	ok(k0 >= 0 and runs.slice(k0, k0 + 3).map(func(r): return r[0]) == [32, 21, 8] and runs.slice(k0, k0 + 3).all(func(r): return r[1] == 6), "跑着落地的帧不对 %s" % [runs])

	# 走着上坡、下坡要换成对应的图
	for c in [["canyon_windstairs", "well", 1, "up"], ["canyon_windstairs", "step", -1, "down"]]:
		await at(c[0], c[1])
		p.sim = {"right" if c[2] > 0 else "left": true}
		var seen := {}
		for i in 110:
			await f(1)
			seen[look.level] = true
		p.sim = {}
		ok(seen.has(1) if c[3] == "up" else seen.has(-1), "%s 走坡没换%s坡的图 %s" % [c[1], "上" if c[3] == "up" else "下", seen.keys()])

## 梯子上：往上 134→139 循环、往下倒着、每帧 100 毫秒；停手 0.3 秒内收到 134，接着挂 140～143；不再借起跳的帧
func _climb_frames() -> void:
	var a: Dictionary = look._anims
	for key in ["up", "down"]:
		main.load_area("canyon_windstairs", "winch")
		var l: Dictionary = main.area.ladders[0]
		p.place(l.bottom if key == "up" else l.top)
		p._grab(l)
		p.sim = {key: true}
		var run := []
		for i in 80:
			await f(1)
			if run.is_empty() or run[-1][0] != look.frame: run.append([look.frame, 0])
			run[-1][1] += 1
		var want: Array = a.climb.frames.map(func(k): return int(k))
		if key == "down": want = [want[0]] + want.slice(1).duplicate().map(func(k): return want[0] + want[-1] + 1 - k)
		var got: Array = run.slice(0, 13).map(func(r): return r[0])
		ok(got.size() == 13 and range(13).all(func(i): return got[i] == want[i % 6]), "爬梯 %s 的帧不对 %s" % [key, got])
		ok(run.slice(1, 12).all(func(r): return r[1] == 6), "爬梯 %s 不是每帧 100 毫秒 %s" % [key, run])
		p.sim = {}
		await f(24)
		var hang := {}
		for i in 60:
			hang[look.frame] = true
			await f(1)
		ok(p.state == "climb" and hang.keys().all(func(k): return float(k) in a.climb_hang.frames) and hang.size() >= 4, "挂着的帧不对 %s" % [hang.keys()])
	print("HIDE 爬梯用的是 climb / climb_hang")

# ---------------------------------------------------------------- 每个能上去的地方都下得来
## 五个区域每条路、每架梯子的两头：像不知道路的玩家那样，看提示做事，从那儿往下走到地面（walk）上。
## 只会三件事：提示里有 ↓ 就按；没有就往下坡那边走；走不动了就掉头。
func _way_down() -> void:
	for id in main.world.planets.canyon.areas:
		main.load_area(id, "")
		var high := {}
		for fp in main.area.floor_paths:
			var dy: float = main.area.nodes[fp.b][1] - main.area.nodes[fp.a][1]
			if fp.kind == "platform" or (fp.kind == "stairs" and dy > 0): high[fp.a] = true
			if fp.kind == "platform" or (fp.kind == "stairs" and dy < 0): high[fp.b] = true
		for l in main.area.ladders: high[l.a if main.area.nodes[l.a][1] < main.area.nodes[l.b][1] else l.b] = true
		if id == "canyon_foldshore": high["crest"] = true         # 岸顶，全图最高
		var tried := 0
		for n in high:
			main.enter_at(n)
			p.sim = {}
			await f(20)
			var start := p.position
			var dir := 0
			var stuck := 0
			var best := p.position.y
			for i in 60 * 20:
				if p.state == "climb":
					p.sim = {"down": true}
				elif p.down_does() == "stair" or main.area.is_stairs(p.on_path) and p.wait_key == "":      # 台阶：按住 ↓ 自己走下去
					p.sim = {"down": true}
				elif p.down_does() != "" and i % 2 == 0:
					p.sim = {"down": true}
					if p.down_does() == "fork" and dir != 0: p.sim["right" if dir > 0 else "left"] = true
				else:
					if dir == 0:
						var l: float = main.area.follow(p.on_path, p.feet(), -20.0)
						var r: float = main.area.follow(p.on_path, p.feet(), 20.0)
						dir = 1 if r >= l else -1
					p.sim = {"right" if dir > 0 else "left": true}
				var was := p.position
				await f(1)
				best = maxf(best, p.position.y)
				stuck = stuck + 1 if p.position.distance_to(was) < 0.3 and p.state == "ground" else 0
				if stuck > 10:
					dir = -dir
					stuck = 0
				if best > start.y + 20.0 and p.state == "ground" and main.area.floor_paths[p.on_path].kind == "walk": break
			p.sim = {}
			tried += 1
			var down: bool = best > start.y + 20.0 and p.state == "ground" and main.area.floor_paths[p.on_path].kind == "walk"
			ok(down, "%s.%s 上去了下不来，人在 %s" % [id, n, p.position.round()])
		if tried > 0: print("HIDE %s 高处 %d 个点，试完" % [id, tried])

# ---------------------------------------------------------------- 死胡同：冲着看不见的墙跑和跳，不许翻过去掉下去
func _walls() -> void:
	for id in main.world.planets.canyon.areas:
		main.load_area(id, "")
		var count := {}
		for fp in main.area.floor_paths:
			for n in [fp.a, fp.b]: count[n] = int(count.get(n, 0)) + 1
		for fp in main.area.floor_paths:
			for n in [fp.a, fp.b]:
				if n in main.area.book.get("open_ends", []) or (count[n] != 1 and not n in main.area.book.get("fold_walls", [])): continue
				var e: Vector2 = main.area.v(main.area.nodes[n])
				var inner: Vector2 = fp.points[1] if n == fp.a else fp.points[-2]
				main.enter_at(n)
				await f(10)
				p.sim = {"right" if e.x > inner.x else "left": true, "run": true}
				var low := -INF
				for i in 110:
					if i % 40 == 0: p.sim["jump"] = true
					if i % 40 == 35: p.sim.erase("jump")
					await f(1)
					low = maxf(low, p.position.y)
				p.sim = {}
				await f(20)
				ok(low < e.y + 12.0 and absf(p.position.x - e.x) < 16.0, "%s.%s 的墙跳得过去，人在 %s 最低 %d" % [id, n, p.position.round(), low])

# ---------------------------------------------------------------- 巡逻的人
var g: Node2D                        # 正在测的那个人
var misses := 0

## 重新进谷底，只留要测的那种人，她站到离他 dx 的地方（正 = 他面朝的那边）
func _meet(kind: String, dx: float) -> void:
	p.sim = {}
	main.load_area("canyon", "west")
	for q in main.patrols.duplicate():
		if q.kind == kind: g = q
		else:
			main.patrols.erase(q)
			q.queue_free()
	misses = 0
	await _until(func(): return g.eyes_open() and (g._st < 0.1 or kind == "pace"), 12.0)
	p.place(Vector2(g.position.x + dx * g.gaze(), 215))
	await _until(func(): return p.state == "ground", 1.0)

func _until(what: Callable, secs: float) -> bool:
	for i in int(secs * 60):
		if what.call(): return true
		await f(1)
	return what.call()

func _guard() -> void:
	main.patrol_on = true
	look.failed.connect(func(): misses += 1)
	main.load_area("canyon", "landing")
	var kinds_here: Array = main.patrols.map(func(q): return q.kind)
	kinds_here.sort()
	ok(kinds_here == ["guard", "pace", "rest"], "谷底应该三种人各一个 %s" % [kinds_here])
	# 出发点和两头的门口，谁都看不到；三个人的视线不叠在一起，一次只对付一个
	for q in main.patrols:
		for n in ["landing", "west", "east"]:
			var x: float = main.area.nodes[n][0]
			ok(x < q.home.x - q.rule.reach or x > q.home.y + q.rule.reach or q.kind == "rest", "%s 站在 %s 就会被看见" % [q.kind, n])
	for k in ["rest", "pace", "guard"]: await _one_kind(k)
	await _own_habits()
	await _residents()

	# 躲着的时候换区域再回来，不留尾巴
	main.load_area("canyon", "west")
	p.place(Vector2(100, 215))
	await f(20)
	await tap(["hide"])
	await f(20)
	main.load_area("canyon_slot", "west")
	await f(30)
	ok(look.state == look.FREE and not p.locked and p.is_on_floor() and main.patrols.is_empty(), "换区域没恢复原样")
	print("HIDE 巡逻的人测完")

func _one_kind(k: String) -> void:
	# 1. 被发现：站在面前不动 → 先愣 react 秒 → 认出来 → 追 → 追上弹开
	await _meet(k, 70.0)
	var t := 0
	while g.state == g.CALM and t < 60:
		await f(1)
		t += 1
	ok(g.state == g.NOTICE, "%s 没看见站在面前的人（状态 %d）" % [k, g.state])
	t = 0
	var had: float = g.sus * g.rule.react                        # 落地那几帧他已经看见了
	while g.state == g.NOTICE and t < 120:
		await f(1)
		t += 1
	ok(g.state == g.ALERT and absf(t / 60.0 + had - g.rule.react) < 0.05, "%s 反应时间不对 %.2f" % [k, t / 60.0 + had])
	await tap(["hide"])
	var ever := false
	for i in 40:
		await f(1)
		ever = ever or look.disguised()
	ok(misses == 1 and not ever and look.state == look.FREE, "%s 看着的时候居然躲成了" % k)
	ok(await _until(func(): return g.state == g.STUNNED, 5.0), "%s 站着不动没被追上" % k)
	var x := p.position.x
	var side := signf(x - g.position.x)
	await f(40)
	ok((p.position.x - x) * side > 20.0 and p.is_on_floor() and not p.locked and p.stun <= 0.0, "%s 追上以后没弹开" % k)

	# 2. 露个脸就走开：反应时间里离开视线，不会追
	await _meet(k, 105.0)
	await f(8)
	ok(g.state == g.NOTICE and g.sus > 0.0, "%s 露脸没起疑" % k)
	p.place(Vector2(g.position.x + 160.0 * g.gaze(), 215))
	var chased := false
	for i in 90:
		await f(1)
		chased = chased or g.state in [g.ALERT, g.CHASING]
	ok(not chased and g.state == g.CALM and g.sus == 0.0, "%s 只露了一下脸就追过来了" % k)

	# 3. 蜷到一半被看见：弹回来。蜷好了才睁眼 / 转过来：认不出，从旁边过去、看好几轮都认不出
	await _meet(k, 160.0)
	await tap(["hide"])
	await f(12)
	ok(look.state == look.CURLING, "%s 看不到的地方应该能开始蜷" % k)
	p.position.x = g.position.x + 60.0 * g.gaze()
	await f(3)
	ok(misses == 1 and look.state == look.OPENING, "%s 蜷到一半被看见没弹回来" % k)
	await _meet(k, 160.0)
	await tap(["hide"])
	await f(80)
	ok(look.state == look.HIDDEN, "%s 看不到的地方应该躲成" % k)
	p.position.x = g.position.x + 40.0 * g.gaze() if k != "pace" else (g.home.x + g.home.y) / 2
	var calm := true
	var looked := 0
	var crossed := 0
	var was := signf(g.position.x - p.position.x)
	for i in 60 * 30:
		await f(1)
		calm = calm and g.state == g.CALM
		if g.in_sight(p.position): looked += 1
		var now := signf(g.position.x - p.position.x)
		if now != 0.0 and now != was:
			crossed += 1
			was = now
	ok(calm and looked > 120 and look.state == look.HIDDEN and (k != "pace" or crossed >= 2), "%s 躲好了还是被认出来 / 他没看过来（看着 %d 帧，走过 %d 趟）" % [k, looked, crossed])
	print("HIDE %s 盯着伪装看了 %.0f 秒，走过 %d 趟，认出来 = %s" % [k, looked / 60.0, crossed, not calm])

	# 4. 甩掉：被追了就跑，很快追丢，回到原来的地方接着做原来的事；跑远了再躲，也找不到
	for then_hide in [false, true]:
		await _meet(k, 60.0)
		ok(await _until(func(): return g.state == g.CHASING, 3.0), "%s 没追" % k)
		var dir := signf(p.position.x - g.position.x)
		p.sim = {"right" if dir > 0 else "left": true}
		t = 0
		while g.state == g.CHASING and t < 300:
			await f(1)
			t += 1
		p.sim = {}
		ok(g.state == g.SEARCH and t < 120, "%s 跑了 %.1f 秒还没甩掉" % [k, t / 60.0])
		if then_hide:
			await f(14)
			await tap(["hide"])
		else:
			p.place(Vector2(40 if g.home.x > 500 else 900, 215))
		var home: bool = await _until(func(): return g.state == g.CALM, 10.0)
		ok(home and g.position.x >= g.home.x - 1 and g.position.x <= g.home.y + 1 and g.step == g.FIRST[k], "%s 追丢了没回去接着做原来的事 %s" % [k, g.position])
		if then_hide: ok(look.state == look.HIDDEN, "%s 甩开以后躲不成" % k)

	# 5. 躲过去：从左边走到右边，只看他现在看不看得见，不被追
	await _pass(k)

## 像玩家一样从左走到右，每种人的过法：
##   休息：趁他闭眼跑近，躲着让他看一轮，等他又闭上眼再跑过去
##   踱步：跟在他背后，他走到头停下时躲好，让他从身上走过去，再往反方向跑
##   站岗：趁他看那边跑到他背后躲好，让他看一轮；他再转头的那一下（两边都看不见）从他身边溜过去
func _pass(k: String) -> void:
	p.sim = {}
	main.load_area("canyon", "west")
	for q in main.patrols.duplicate():
		if q.kind == k: g = q
		else:
			main.patrols.erase(q)
			q.queue_free()
	p.place(Vector2(g.home.x - 150.0, 215))
	var scare := [false]
	var watch := func() -> void: scare[0] = scare[0] or g.state in [g.ALERT, g.CHASING, g.STUNNED]
	get_tree().physics_frame.connect(watch)
	var away: Callable                       # 他现在开始不看这边
	var stop: float
	match k:
		"rest":
			away = func(): return g.step == g.SLEEP and g._st < 0.1
			stop = g.home.x - 60.0
		"pace":
			away = func(): return g.step == g.WALK and g.gaze() > 0 and g.position.x < g.home.x + 20.0
			stop = g.home.y - 50.0
		"guard":
			away = func(): return g.step == g.HOLD and g.gaze() > 0 and g._st < 0.1
			stop = g.home.x - 50.0
	ok(await _until(away, 15.0), "%s 等不到他看别处" % k)
	if k == "pace":
		p.sim = {"right": true}
		while p.position.x < g.home.x - 30.0: await f(1)
		p.sim = {}
		await _until(func(): return g.position.x > stop + 30.0, 10.0)
	p.sim = {"right": true}
	while p.position.x < stop - 11.0: await f(1)
	p.sim = {}
	await f(14)
	await tap(["hide"])
	await _until(func(): return look.state == look.HIDDEN, 2.0)
	ok(look.state == look.HIDDEN, "%s 跑到跟前没躲成（%.0f，他在 %.0f）" % [k, p.position.x, g.position.x])
	ok(await _until(func(): return g.in_sight(p.position), 15.0), "%s 躲着的时候他没看过来" % k)
	ok(await _until(away if k != "pace" else func(): return g.position.x < p.position.x - 16.0, 15.0), "%s 等不到他看完" % k)
	await tap(["hide"])
	await _until(func(): return look.state == look.FREE, 1.0)
	if k == "guard": await _until(func(): return g.step == g.PRE and g._st > g.rule.pre - 0.12, 5.0)
	p.sim = {"right": true, "run": true}
	var goal: float = minf(g.home.y + 130.0, 930.0)
	await _until(func(): return p.position.x >= goal, 3.0)
	p.sim = {}
	get_tree().physics_frame.disconnect(watch)
	ok(p.position.x >= goal and not scare[0], "%s 躲不过去，人在 %.0f，惊动了他 %s" % [k, p.position.x, scare[0]])
	print("HIDE %s 从左边躲过去了" % k)

## 三种人自己的规矩
func _own_habits() -> void:
	p.sim = {}
	main.load_area("canyon", "west")
	await f(2)
	g = main.patrols[0]
	var log := {}
	for q in main.patrols: log[q.kind] = []
	for i in 60 * 20:
		for q in main.patrols:
			var l: Array = log[q.kind]
			var now := [q.step, q.facing * q.look.head() if q.step in [q.HOLD, q.WALK, q.PAUSE] else 0, q.position.x, q._sight().x > 0.0]
			if l.is_empty() or l[-1][0] != now[0] or l[-1][1] != now[1]: l.append(now + [0])
			l[-1][4] += 1
			l[-1][3] = now[3]
			if q.kind != "pace" and q.position.x != q.home.x: ok(false, "%s 不该走动" % q.kind)
		await f(1)
	var steps := func(k: String) -> Array: return log[k].map(func(r): return r[0])
	ok(steps.call("rest").slice(0, 4) == [g.SLEEP, g.STIR, g.WATCH, g.SLEEP], "休息的顺序不对 %s" % [steps.call("rest")])
	var shut := 0
	for r in log.rest: shut += r[4] if r[0] != g.WATCH else 0
	ok(shut > 60 * 20 * 0.6, "休息的人大部分时间应该闭着眼，现在 %.0f%%" % (shut / 12.0))
	ok(log.rest[1][3] and log.rest[1][4] >= 48, "抬头前没有预兆")
	ok(steps.call("pace").slice(0, 4) == [g.WALK, g.PAUSE, g.TURN, g.AFTER], "踱步走到头应该停一下再转身 %s" % [steps.call("pace")])
	ok(log.pace[1][1] == log.pace[0][1] and log.pace[4][1] == -log.pace[1][1] and log.pace[1][4] >= 48, "踱步的停顿应该在转身之前")
	ok(steps.call("guard").slice(0, 4) == [g.HOLD, g.PRE, g.TURN, g.HOLD] and log.guard[1][4] >= 30, "站岗转头前没停顿 %s" % [steps.call("guard")])
	ok(log.guard[0][1] == -log.guard[3][1], "站岗的人没转头")
	# 有专门的转头图时：往两边转都要经过「脸朝镜头」那一帧，不能一下跳过去
	for q in main.patrols:
		if q.kind != "guard" or not q.look.book.anims.has("idle_back"): continue
		for round in 2:
			ok(await _until(func(): return q.step == q.TURN and q._st > 0.1, 10.0) and not q.look.has_eyes(), "站岗的人转头没经过正脸（第 %d 帧）" % q.look.frame)
			await _until(func(): return q.step == q.HOLD, 2.0)
	# 头上的记号不压到头（帽子弹起来、杆子竖着也不压）：每个状态下，记号最低一格离这一帧的头顶至少 6 格
	for q in main.patrols:
		for s in [q.CALM, q.NOTICE, q.ALERT, q.CHASING, q.SEARCH, q.STUNNED]:
			q.sus = 0.0
			q._after = q.CALM
			q._go(s)
			if s == q.CALM: q._next(q.SLEEP)
			var gap := 99.0
			for i in 60:
				q.look.play(q._pose(0.0), q.facing, 1.0 / 60.0)
				q.dots.clear()
				q._mark("?", q.INK)
				for d in q.dots: gap = minf(gap, float(q.look.book.tops[q.look.frame]) - q.look._foot.y - 1 - d[0].end.y)
			ok(gap >= 6.0, "%s 状态 %d 头上的记号离头顶只有 %d 格" % [q.kind, s, gap])

## 居民：都在、都在做自己的事、只有背筐的走动；她大摇大摆站在旁边也没人管
func _residents() -> void:
	main.load_area("canyon", "west")
	for q in main.patrols: q.queue_free()
	main.patrols.clear()
	await f(2)
	ok(main.residents.size() == 3, "谷底应该有三个居民，现在 %d 个" % main.residents.size())
	misses = 0
	for r in main.residents:
		p.place(Vector2(r.position.x + 20.0 * r.facing, 215))
		await f(30)
		var at: Vector2 = p.position
		var seen := {}
		var lo := INF
		var hi := -INF
		var turns := 0
		var last: int = r.facing
		var spun := 0
		var where: float = r.position.x
		for i in 60 * (16 if r.spec.has("from") else 9):
			await f(1)
			seen[r.look._anim] = true
			lo = minf(lo, r.position.x)
			hi = maxf(hi, r.position.x)
			if r.step == r.TURN:
				spun += 1
				if r.position.x != where: ok(false, "%s 转身的时候挪了" % r.name)
			where = r.position.x
			if r.facing != last:
				turns += 1
				ok(absi(spun - 72) <= 1 and r.look.book.anims.has("turn"), "%s 转身应该放满 1.2 秒再翻面，只放了 %d 帧" % [r.name, spun])
				spun = 0
			last = r.facing
			if r.position.y != roundf(float(r.ground_fn.call(r.position.x))) + 1: ok(false, "%s 没踩在地上" % r.name)
		ok(seen.has("idle") and seen.has(str(r.spec.act)), "%s 没做自己的事 %s" % [r.name, seen.keys()])
		if r.spec.has("from"):
			ok(seen.has("walk") and turns >= 1 and lo >= r.spec.from - 1 and hi <= r.spec.to + 1 and hi - lo > 60.0, "%s 走的范围不对 %d～%d 转身 %d 次" % [r.name, lo, hi, turns])
		else: ok(lo == hi and seen.size() == 2, "%s 不该走动" % r.name)
		ok(p.position == at and not p.locked and not look.seen_fn.call() and misses == 0, "%s 不该管她" % r.name)
