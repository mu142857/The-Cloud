extends Node
## 大地图边走边加载的自测（headless），用 tools/bigmap_make.py 造的假地图：
##   --planet=sand --map=res://planets/test/bigmap/map.json --streamtest=run / turn / edge
## run 从最西头跑到最东头；turn 来回折返、进出加载范围、东西记不记得住；edge 块边上躲、进屋、追人、爬梯。
## 加载还没完的时候按真实时间走（一帧至少 1/60 秒），不然游戏跑得比真的快很多倍，会冤枉加载太慢。

var main: Node
var p: CharacterBody2D
var look: Node2D
var st: Node2D
var town: Node2D
var _last := 0

func ok(cond: bool, what: String) -> void:
	main._ok(cond, "大地图 " + what)

func f(n: int) -> void:
	for i in n:
		await get_tree().physics_frame
		if st.busy(): OS.delay_usec(clampi(16667 - (st.now() - _last), 0, 16667))
		_last = st.now()

func until(what: Callable, secs: float) -> bool:
	for i in int(secs * 60):
		if what.call(): return true
		await f(1)
	return what.call()

func run() -> void:
	p = main.player
	p.sim_on = true
	look = p.look
	st = main.area.stream
	town = main.area.town
	var only := ""
	for a in OS.get_cmdline_user_args(): if a.begins_with("--streamtest="): only = a.substr(13)
	await f(20)
	if only == "run": await _run()
	if only == "turn": await _turn()
	if only == "edge": await _edge()
	_sane("最后")
	print("SELFTEST %s checks=%d fails=%d" % ["PASS" if main.fails == 0 else "FAIL", main.checks, main.fails])
	get_tree().quit(0 if main.fails == 0 else 1)

## 直接到 node，图等齐
func at(node: String) -> void:
	p.sim = {}
	main.enter_at(node)
	main.snap_cam()
	await f(20)

func put_at(x: float, y: float) -> void:
	p.sim = {}
	p.place(Vector2(x, y))
	main.snap_cam()
	await f(20)

func block(id: String) -> int:
	for k in st.blocks.size(): if st.blocks[k].id == id: return k
	return -1

## 开着的块和场上的东西对得上：没有该放没放的、没有重复的、内存数得对
func _sane(when: String) -> void:
	var layers := 0
	var want := {}
	for k in st.blocks.size():
		var b: Dictionary = st.blocks[k]
		layers += b.sprites.size()
		if b.state == st.OFF:
			ok(b.sprites.is_empty() and b.held.is_empty() and town.houses_in(k).all(func(h): return town.houses[h].nodes.is_empty())
				and town.props_in(k).all(func(i): return town.props[i].node == null), "%s：%s 放掉了还留着东西" % [when, b.id])
		for s in b.sprites: want[s.path] = s.node.texture
		for h in b.held: want[h[0]] = h[1]
	ok(st.get_children().filter(func(n): return not n.is_queued_for_deletion()).size() == layers, "%s：背景节点数不对" % when)
	for s in town.get_children(): if not s.is_queued_for_deletion(): want[s.get_meta("path")] = s.texture
	var bytes := 0
	for t in want.values(): bytes += t.get_width() * t.get_height() * 4
	ok(bytes == st.stats.bytes and st._refs.size() == want.size(), "%s：内存数得不对 %d / %d" % [when, bytes, st.stats.bytes])

# ---------------------------------------------------------------- 从头跑到尾
func _run() -> void:
	var t0 := Time.get_ticks_msec()
	main.load_area("sand", "road0/L")
	print("STREAM 进这颗星球要停 %d 毫秒（拼 %d 块、%d 条路，读脚边的图）" % [Time.get_ticks_msec() - t0, main.area.book.blocks.size(), main.area.floor_paths.size()])
	st = main.area.stream
	town = main.area.town
	await at("road0/L")
	st.stats.late = 0
	st.stats.tick_us.clear()
	st.stats.load_ms.clear()
	var last := p.position
	var last_cam: Vector2 = main.cam_pos
	var air := 0
	var jumpy := 0
	var cam_jump := 0
	var worst_frame := 0
	p.sim = {"right": true, "run": true}
	var goal: float = main.area.size_px.x - 40.0
	var stuck := 0
	var frames := 0
	while p.position.x < goal and stuck < 60:
		await f(1)
		frames += 1
		stuck = stuck + 1 if p.position.x - last.x < 0.5 else 0
		if p.state != "ground": air += 1
		if absf(p.position.y - last.y) > 9.0 or absf(p.position.x - last.x) > 6.0: jumpy += 1
		if (main.cam_pos - last_cam).length() > 9.0: cam_jump += 1
		last = p.position
		last_cam = main.cam_pos
	p.sim = {}
	ok(p.position.x >= goal, "从头跑到尾，停在 %s（%s）" % [p.position.round(), st.blocks[maxi(st.block_at(p.position), 0)].id])
	ok(air <= frames / 100, "跑的时候有 %d / %d 帧脚不在地上" % [air, frames])
	ok(jumpy == 0, "有 %d 帧人一下子挪了一大截" % jumpy)
	ok(cam_jump == 0, "有 %d 帧镜头一下子挪了一大截" % cam_jump)
	ok(st.stats.late == 0, "有 %d 次块进了画面图还没到" % st.stats.late)
	_report("从头跑到尾 %d 秒" % (frames / 60))
	for n in main.area.book.welds: ok(not main.area.nodes.has(n), "接缝 %s 没焊好" % n)
	# 远景从最左最上到最右最下都盖得住；每块自己的层也要盖满这一块的宽
	main._cover_test("大地图")

func _report(what: String) -> void:
	var t: Array = st.stats.tick_us.duplicate()
	var l: Array = st.stats.load_ms.duplicate()
	t.sort()
	l.sort()
	if l.is_empty(): l = [0]
	print("STREAM %s：读了 %d 块，一块从开始读到挂好 中位 %d 毫秒、最慢 %d 毫秒；每帧管加载 中位 %.2f、99%% %.2f、最慢 %.2f 毫秒；最多同时 %d 块、图 %.0f MB" % [what, st.stats.load_ms.size(),
		l[l.size() / 2], l[-1], t[t.size() / 2] / 1000.0, t[int(t.size() * 0.99)] / 1000.0, t[-1] / 1000.0, st.stats.peak_blocks, st.stats.peak_bytes / 1048576.0])

# ---------------------------------------------------------------- 折返、记得住
func _turn() -> void:
	# 在一条接缝两边来回跑，每次刚好够到隔壁：不许反复读和放
	await put_at(1440.0 * 9 + 700, main.area.floor_y(1440.0 * 9 + 700, 900.0, 900.0) - 2)
	st.stats.late = 0
	var before: int = st.stats.loads
	for i in 6:
		p.sim = {"right" if i % 2 == 0 else "left": true, "run": true}
		await f(70)
	ok(st.stats.loads - before <= 4, "原地来回跑六趟，块读了 %d 次" % (st.stats.loads - before))
	# 大幅度来回：每趟都跑出加载范围
	for i in 4:
		p.sim = {"right" if i % 2 == 0 else "left": true, "run": true}
		await f(620)
		_sane("折返第 %d 趟" % i)
	p.sim = {}
	ok(st.stats.late == 0, "折返时有 %d 次块进了画面图还没到" % st.stats.late)
	# 刚开始读就走：读到一半的不许挂上来
	await at("road0/L")
	var far := Rect2(1440.0 * 15, 900, 480, 270)
	var here := Rect2(main.cam_pos.round(), Vector2(480, 270))
	for i in 12:
		st.tick(far if i % 2 == 0 else here, p.feet(), 0.0)
		if i % 3 == 0: await get_tree().process_frame
	await until(func(): return not st.busy(), 10.0)
	await f(5)
	_sane("读到一半就走")
	ok(st.is_on(block("road0")), "走开又回来，脚下这块没读好")

	# 东西被拿走、挪到别的块：走远再回来、换区域再回来都还是那样
	await at("town10/下街西口")
	town.take("town10/等着补的缸")
	var goal := Vector2(1440.0 * 11 + 90, 640.0 + 400 - 38)
	town.put("town10/大水缸", goal)
	await until(func(): return not st.busy(), 5.0)
	for round_i in 3:
		var gone: Dictionary = town.props[town._index["town10/等着补的缸"]]
		var moved: Dictionary = town.props[town._index["town10/大水缸"]]
		await put_at(goal.x - 30, goal.y + 30)
		ok(gone.node == null and not town.has_prop("town10/等着补的缸"), "拿走的缸又回来了（第 %d 次）" % round_i)
		ok(moved.node != null and moved.node.position == goal and moved.k == block("town11"), "挪过去的水缸不在新地方（第 %d 次）" % round_i)
		ok(town.nearest(p.feet(), main.area.ground_fn(p.feet())).get("spec", {}).get("id", "") == "town10/大水缸", "挪过去的水缸认不出、变不了（第 %d 次）" % round_i)
		if round_i == 0:
			await at("road0/L")
			ok(moved.node == null, "走远了水缸的图没放掉")
		if round_i == 1:
			main.load_area("canyon", "west")
			await get_tree().physics_frame
			main.load_area("sand", "")
			st = main.area.stream
			town = main.area.town
	# 刚挪好、图还在读的时候又拿走
	await at("town10/下街西口")
	town.put("town10/大水缸", Vector2(1440.0 * 10 + 60, 640.0 + 362))
	town.take("town10/大水缸")
	await f(30)
	ok(town.props[town._index["town10/大水缸"]].node == null, "拿走以后图又冒出来了")
	_sane("挪东西")
	await _folk()

func _who(kind: String, who: String, n := 0) -> Dictionary:
	return main.people.cast.filter(func(c): return c.kind == kind and c.spec.who == who)[n]

## 人：走远了下场，回来时在说得通的地方
func _folk() -> void:
	await put_at(1440.0 * 2 - 300, 900.0 + 397)
	var c := _who("residents", "sand_porter")
	ok(c.blocks.size() == 2 and c.node != null, "过缝的人应该挂在两块上、在场")
	var crossed := {}
	for i in 60 * 60:
		await f(1)
		crossed[st.block_at(c.node.position + Vector2(0, -10))] = true
		if absf(c.node.position.y - 1300) > 6.0 or crossed.size() == 2 and c.node.position.x < 1440.0 * 2 - 40: break       # 走过去又走回来
	ok(crossed.size() == 2 and absf(c.node.position.y - 1300) <= 6.0, "过缝的人没有稳稳走过接缝，在 %s" % c.node.position)
	for away in [0.2, 100.0]:
		if away < 10: ok(await until(func(): return absf(c.node.position.x - c.spec.at) > 90.0, 60.0), "过缝的人不走动")      # 离出发点远一点，才分得出是接着走还是重新来
		var x: float = c.node.position.x
		var t: float = main.clock
		await at("road8/L")
		ok(c.node == null and main.residents.all(func(r): return is_instance_valid(r) and r.position.x > 5000), "走远了，人没下场")
		main.clock += away
		await put_at(1440.0 * 2 - 300, 900.0 + 397)
		ok(c.node != null and c.node.position.x >= c.spec.from - 1 and c.node.position.x <= c.spec.to + 1 and absf(c.node.position.y - 1300) <= 6.0, "回来以后过缝的人不在他的路上")
		var most: float = c.node.look.book.walk * (main.clock - t) + 8.0
		if away < 10: ok(absf(c.node.position.x - x) <= most, "才走开 %.1f 秒，人就挪了 %d 像素" % [main.clock - t, absf(c.node.position.x - x)])
	ok(main.residents.size() == 3, "人数不对：%d" % main.residents.size())

# ---------------------------------------------------------------- 块边上
func _edge() -> void:
	var seam := 1440.0 * 2
	var y := 900.0 + 400
	# 正好踩在接缝上、左右一点点：躲得成，变出来的没有黑洞、没有半边是空的
	for dx in [-60, -20, -4, 0, 4, 20, 60]:
		await put_at(seam + dx, y - 3)
		ok(p.state == "ground", "接缝旁 %d 像素站不住" % dx)
		p.sim = {"hide": true}
		await f(3)
		p.sim = {}
		ok(await until(func(): return look.state == look.HIDDEN, 2.0), "接缝旁 %d 像素躲不成" % dx)
		var im: Image = look._rest[0].get_image()
		var used := im.get_used_rect()
		ok(used.size.x >= 8 and used.size.y >= 6 and _solid(im, used), "接缝旁 %d 像素变出来的缺一块 %s" % [dx, used])
		p.sim = {"hide": true}
		await f(3)
		p.sim = {}
		ok(await until(func(): return look.state == look.FREE, 1.5), "接缝旁 %d 像素躲完出不来" % dx)
	# 两块各自离接缝最近的房子：进去，前墙淡掉；出来走到隔壁块，前墙回来；走远再回来，房子还是关着的
	for id in ["town1/shu", "town2/gang", "town11/gang"]:
		var h: Dictionary = town.houses[id]
		var r: Array = h.spec.rooms[0]
		await put_at(h.spec.enter, r[3] - 3.0)
		p.sim = {"up": true}
		await f(3)
		p.sim = {}
		await f(40)
		ok(h.inside and h.open == 1.0 and h.walls.all(func(w): return not w.visible), "%s 进不去或者前墙没淡掉" % id)
		var left: bool = town.nearest_exit(h, r) < 0
		p.sim = {"left" if left else "right": true}
		await f(120)
		p.sim = {}
		await f(40)
		ok(not h.inside and h.open == 0.0 and h.walls.all(func(w): return w.visible and w.modulate.a == 1.0), "%s 走出来前墙没回来" % id)
	await put_at(town.houses["town2/mian"].spec.enter, y - 3)
	var walls: int = town.houses["town2/mian"].walls.size()
	p.sim = {"up": true}
	await f(3)
	p.sim = {}
	await f(40)
	await at("cave14/M")
	ok(not town.houses["town2/mian"].inside and town.houses["town2/mian"].body == null, "人走了，屋子还开着")
	await put_at(town.houses["town2/mian"].spec.enter, y - 3)
	var m: Dictionary = town.houses["town2/mian"]
	ok(m.front != null and m.front.visible and m.open == 0.0 and m.walls.size() == walls, "回来以后面铺的前墙不对（跟着淡的本来 %d 件，现在 %d 件）" % [walls, m.walls.size()])
	# 顺着跨块的梯子一直爬到地洞，再爬上来
	await at("road3/D")
	st.stats.late = 0
	p.sim = {"down": true}
	var low: Vector2 = main.area.v(main.area.nodes["cave3/D"])
	ok(await until(func(): return p.state == "ground" and p.position.distance_to(low) < 8.0, 40.0), "爬不到地洞，人在 %s %s" % [p.position.round(), p.state])
	p.sim = {}
	await f(5)
	p.sim = {"up": true}
	ok(await until(func(): return p.state == "ground" and p.position.y < low.y - 500, 40.0), "从地洞爬不上来")
	p.sim = {}
	ok(st.stats.late == 0, "爬梯子时有 %d 次图还没到" % st.stats.late)
	# 街上的前景：下了地窖淡掉，回来又有
	await at("town2/下街西口")
	var fr: Dictionary = st.blocks[block("town2")].sprites.filter(func(s): return s.below > 0.0)[0]
	ok(fr.node.visible and fr.a == 1.0, "站在街上前景应该在")
	await put_at(1440.0 * 2 + 700, 900.0 + 505)
	await f(20)
	ok(not fr.node.visible, "下了地窖前景还飘着（脚在 %s）" % p.position)
	await at("town2/下街西口")
	await f(20)
	ok(fr.a == 1.0, "回到街上前景没回来")
	# 看守追过接缝：追得上来、不瞬移；甩掉以后走远，回来时他已经在原位
	main.patrol_on = true
	main.set_part(main.part)
	await put_at(1440.0 * 11 + 40, 640.0 + 397)
	var c := _who("patrols", "sand_sentry")
	var g: Node2D = c.node
	ok(await until(func(): return g.state == g.CHASING, 12.0), "接缝那边的人没被看见")
	var gx: float = g.position.x
	var hop := 0.0
	p.sim = {"right": true}
	for i in 150:
		await f(1)
		if i == 12: p.sim = {}
		hop = maxf(hop, absf(g.position.x - gx))
		gx = g.position.x
		if g.position.x > 1440.0 * 11 + 20: break
	p.sim = {}
	ok(g.position.x > 1440.0 * 11 and hop <= 3.0, "看守追不过接缝，停在 %d，一帧最多挪 %.1f" % [g.position.x, hop])
	await at("road4/L")
	ok(c.node == null and main.patrols.is_empty(), "走远了看守没下场")
	await put_at(1440.0 * 10 + 700, 640.0 + 397)
	ok(c.node != null and c.node.state in [c.node.SEARCH, c.node.BACK] and c.node.position.x > gx - 40.0, "马上回来，看守应该还在追出去的那边找人")
	await at("road4/L")
	main.clock += 40.0
	await put_at(1440.0 * 10 + 700, 640.0 + 397)
	g = c.node
	ok(g != null and g.state == g.CALM and g.position.x == g.home.x, "过了半分多钟，看守还没回到原位")

func _solid(im: Image, u: Rect2i) -> bool:
	for x in range(u.position.x + 2, u.end.x - 2):
		var seen := false
		for y in range(u.position.y, u.end.y):
			var c := im.get_pixel(x, y)
			if c.a > 0.5:
				seen = true
				if c.r + c.g + c.b < 0.1: return false
		if not seen: return false
	return true
