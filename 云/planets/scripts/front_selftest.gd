extends RefCounted
## 新样子的前景（--newlook）自测。两份：
##   --towntest=front --newlook  十三段都在、旧的让开了；平时会晃、错开着晃；她走过草和布带一下；进屋全淡掉；下地窖、上坡顶街不飘在半空；
##                               门口、梯子两头、落脚点没被挡；从飞船走到下街东头，她被挡住过半不超过 0.5 秒；一帧多久
##   --lawtest=front --newlook   警察的眼睛和身前那一块不许被挡住超过 0.3 秒（她走着、她变成东西躲着都算），只淡挡着的那一件，他走开就回来
## 挡没挡是拿真的图一个像素一个像素数的，不用 stream.gd 自己那份粗格子。

const HALF := 0.5
var t: Node                          # town_selftest 或 law_selftest：借它的 f / ok / until
var main: Node
var p: CharacterBody2D
var a: Node2D
var s: Node2D
var home: Vector2
var _pics := {}

func _from(test: Node) -> void:
	t = test
	main = t.main
	p = t.p
	a = main.area
	s = a.stream
	home = a.book.home_at

func pieces() -> Array:
	return s.wides.filter(func(w): return w.spec.has("solid"))

func _pic(w: Dictionary) -> Image:
	if not _pics.has(w.path): _pics[w.path] = Image.load_from_file(ProjectSettings.globalize_path(w.path))
	return _pics[w.path]

## 这一件自己图里 (x, y) 这一点实不实。现画的（hang）看每一件零件这会儿挪了几格
func _hard(w: Dictionary, x: int, y: int) -> bool:
	if not w.spec.has("hang"): return _pic(w).get_pixel(x + (w.node.frame * int(w.size.x) if w.spec.has("cells") else 0), y).a > 0.0
	if w.path.get_file() == "大秤_动.png" and x >= 16 and x < 198 and y >= 286:
		var ledge := {"path": "res://planets/art/newlook/秤架挑台.png"}
		if _pic(ledge).get_pixel(x - 16, y - 286).a > 0.0: return true
	for n in w.node._off.size():
		var b: Dictionary = w.spec.hang.bits[n]
		var j := y - int(b.at[1])
		if j < 0 or j >= int(b.cell[3]) or b.kind == "兜": continue
		var i: int = x - int(b.at[0]) - w.node._off[n][j]
		if i >= 0 and i < int(b.cell[2]) and _pic(w).get_pixel(int(b.cell[0]) + i, int(b.cell[1]) + j).a > 0.0: return true
	return false

## 世界里这一块被前景挡住几成：[几成, 挡得最多的是谁]。淡到一半以下的不算挡。raw = 不算给她和警察透开的那一小块
func covered(r: Rect2, raw := false) -> Array:
	var on: Array = pieces().filter(func(w): return w.node and w.node.visible and w.node.modulate.a > HALF and Rect2(w.node.position, w.size).intersects(r))
	if on.is_empty(): return [0.0, ""]
	var n := 0
	var hit := 0
	var by := {}
	for y in range(0, int(r.size.y), 2): for x in range(0, int(r.size.x), 2):
		n += 1
		if not raw and s.veil_at(r.position + Vector2(x, y)) <= HALF: continue
		for w in on:
			var q: Vector2 = r.position + Vector2(x, y) - w.node.position
			if q.x < 0 or q.y < 0 or q.x >= w.size.x or q.y >= w.size.y: continue
			if not _hard(w, int(q.x), int(q.y)): continue
			hit += 1
			by[_name(w)] = by.get(_name(w), 0) + 1
			break
	var most := ""
	for k in by: if most == "" or by[k] > by[most]: most = k
	return [hit / float(n), most]

func _name(w: Dictionary) -> String:
	return w.path.get_file().get_basename()

func _me() -> Rect2:
	# 帽子、脸、大衣要看得清。透开的边是软的，最外一圈不算
	return Rect2(p.feet() + Vector2(-10, -60), Vector2(20, 54))

## 站到这一片 x 处的地上（镇子坐标）
func _stand(x: float, y: float) -> void:
	p.place(Vector2(home.x + x, a.floor_y(home.x + x, home.y + y, 60.0) - 1.0))
	main.snap_cam()

# ---------------------------------------------------------------- 镇子那一份
func run(test: Node) -> void:
	_from(test)
	t.ok(main.newlook, "这一份要加 --newlook")
	var all := pieces()
	var count := {}
	for w in all: count[w.spec.part] = count.get(w.spec.part, 0) + 1
	for k in ["镇西", "下街", "屋顶", "上街", "晒场", "窑坡", "土坑", "地下", "老窑", "暗渠", "暗上", "赶集", "集市"]: t.ok(count.has(k), "%s 的前景没接上" % k)
	t.ok(s.wides.all(func(w): return not w.path.get_file().begins_with("最前")), "旧的剪影还叠着")
	for w in all: t.ok((Vector2(_pic(w).get_size()) == a.v(w.spec.sheet) if w.spec.has("sheet") else w.size == Vector2(_pic(w).get_width() / float(w.spec.get("cells", 1)), _pic(w).get_height())), "%s 的大小和图对不上" % w.path)
	for n in ["sand_zhenxi/飞船", "漂姐家门口", "sand_ganji/路西头", "上街东口", "sand_tukeng/瓜地口", "sand_yaopo/老窑井脚", "sand_qu_x1/渠尾", "sand_qu_s2/深井口"]:
		main.enter_at(n)
		main.snap_cam()
		await t.f(30)
		t.ok(all.any(func(w): return w.node and w.node.visible and w.node.modulate.a > 0.9 and Rect2(a.origin, main.VIEW).intersects(Rect2(w.node.position, w.size))), "%s 一件前景都看不见" % n)
		for b in s.blocks: for q in b.sprites: if b.id in ["sand_zhenxi", "sand_huaishu", "sand_tukeng"]: t.ok(not q.path.ends_with("/front.png"), "%s 旧的草还叠着" % b.id)
	await _sways()
	await _kicks()
	await _rooms()
	_camera_passes()
	await _clear()
	await _walk()

## 风一阵一阵：过来时一件接一件荡起来，过去了静下来，静的时候最多挪一格。快进着看两阵，不用真的等
func _sways() -> void:
	main.enter_at("sand_ji_s2/大台阶口")
	main.snap_cam()
	await t.f(30)
	await t.until(func(): return not s.busy(), 6.0)
	var on: Array = s.wides.filter(func(w): return w.node and w.spec.has("hang") and Rect2(a.origin, main.VIEW).intersects(Rect2(w.node.position, w.size)))
	t.ok(on.size() >= 5, "集市这一屏会晃的只有 %d 件" % on.size())
	var most := {}                       # 哪件 → 每一拍挪得最多的几格
	var was: float = main.clock
	for i in 300:
		for w in on:
			w.node.blow(was + i * 0.1, 1.0)
			var top := 0
			for n in w.node._off.size(): if w.spec.hang.bits[n].kind != "兜": for d in w.node._off[n]: top = maxi(top, absi(d))
			most.get_or_add(_name(w), []).append(top)
	var firsts := {}
	for k in most:
		var line: Array = most[k]
		if line.max() < 2: continue             # 本来就只挪一格的小件
		firsts[line.find(line.max())] = true
		t.ok(line.count(0) + line.count(1) >= line.size() / 3, "%s 三十秒里静不下来" % k)
	t.ok(firsts.size() >= 2, "几件一起晃，没有先后")
	for w in on: w.node.blow(-1.0, 0.0)
	for w in on: for n in w.node._off.size(): if w.spec.hang.bits[n].kind != "兜": t.ok(Array(w.node._off[n]).max() == 0, "%s 没有风还歪着" % _name(w))

## 草和近处的布：走过去带一下，往左走反过来；站着不动不带；走远了再来还能带
func _kicks() -> void:
	for w in pieces().filter(func(q): return q.spec.has("kick")):
		var y: float = {"镇西": 390.0, "下街": 385.0}.get(w.spec.part, 0.0)
		if y == 0.0: continue
		var x := INF                         # 她站在哪，这件的中间正好在她身上
		for k in range(-1940, 1430, 4):
			var cam: Vector2 = main._cam_at(Vector2(home.x + k, a.floor_y(home.x + k, home.y + y, 60.0) - 1.0)).round()
			if s._wide_due(w, cam) > 0.9 and absf(s._wide_at(w, cam).x + w.size.x / 2.0 - home.x - k) < 4.0: x = k
		if x == INF:
			t.ok(false, "%s 走到哪都碰不到" % _name(w))
			continue
		for dir in [1, -1]:
			_stand(x - 100.0 * dir, y)
			await t.f(30)
			var times := 0
			var was := -1.0
			var cells := {}
			p.sim = {("right" if dir > 0 else "left"): true}
			for i in 60 * 5:
				await t.get_tree().process_frame
				if w.kick >= 0.0 and was < 0.0: times += 1
				if w.kick >= 0.0:
					cells[w.node.frame] = true
					if w.dir != dir: t.ok(false, "%s 带的方向反了" % _name(w))
				was = w.kick
				if (p.position.x - home.x - x) * dir > 100.0 and w.kick < 0.0: break
			p.sim = {}
			t.ok(times == 1 and cells.has(6 if dir > 0 else 0), "%s 往%s走过去带了 %d 次，放了 %s" % [_name(w), "右" if dir > 0 else "左", times, cells.keys()])
		_stand(x, y)
		await t.f(90)
		t.ok(w.kick < 0.0, "站着不动，%s 自己被带了" % _name(w))

## 进屋：不管哪件，0.25 秒内全淡掉；出来 0.4 秒内都回来
func _rooms() -> void:
	for q in [["缸婆家门口", "sand_huaishu/gang"], ["面铺门口", "sand_huaishu/mian"], ["拉坯铺门口", "sand_huaishu/pi"], ["瓦匠家门口", "sand_huaishu/yan"], ["sand_zhenxi/车马店门口", "sand_zhenxi/che"]]:
		main.enter_at(q[0])
		main.snap_cam()
		await t.f(30)
		var lit: Array = pieces().filter(func(w): return w.node and w.node.visible)
		t.town.enter(q[1])
		await t.f(15)
		var left: Array = pieces().filter(func(w): return w.node and w.node.visible)
		t.ok(left.is_empty(), "进了 %s，前景还挡着：%s" % [q[1], left.map(_name)])
		t.town.leave(q[1])
		await t.f(24)
		t.ok(lit.all(func(w): return w.node and w.cover == 1.0), "从 %s 出来，前景没回来" % q[1])
	# 仍然按双轴视差投影。花栏在上街有根，下街面铺前不能看到三根柱子的截口。
	for n in ["泥窖梯脚", "水洞口", "旧土洞口", "sand_zhenxi/沟里", "漂姐家门口", "面铺门口", "sand_zhenxi/台子左", "sand_ji_s3/鼓楼踏脚"]:
		main.enter_at(n)
		main.snap_cam()
		await t.f(20)
		for w in pieces():
			var speed := float(w.spec.speed)
			var screen: Vector2 = w.at - w.ref - ((a.origin - w.ref) * speed + Vector2(0.5,0.5)).floor()
			if not Rect2(Vector2.ZERO,main.VIEW).intersects(Rect2(screen,w.size)): continue
			t.ok(speed > 1 and w.node != null and w.node.position - a.origin == screen, "%s 的 %s 没按实际深度连续投影" % [n, _name(w)])
			var spare := minf(-screen.y - w.cuts.x, screen.y + w.cuts.y - main.VIEW.y)
			if spare <= 0:
				t.ok(w.a == 0 and not w.node.visible, "%s 露出了 %s 的切边" % [n, _name(w)])
			elif spare >= 24:
				t.ok(w.a == 1 and w.node.visible, "%s 的 %s 无故淡掉" % [n, _name(w)])
			if _name(w) == "花栏" and n in ["漂姐家门口", "面铺门口"]:
				t.ok(w.node.visible == (n == "漂姐家门口"), "花栏在 %s 的显隐不对" % n)

## 三张截图的镜头。从原来的街道走到断口会露出来的位置，再倒回去。
## 跑实际的投影和节点显隐，直接检查图的边和人物，不能靠关掉整件来通过。
func _camera_passes() -> void:
	main._following_x = false
	for q in [["花栏", 294, -23, 145, 215], ["竹匾_翻", 1434, -23, 101, 203], ["织巢枝_动", 1200, -193, -233, 220]]:
		var w: Dictionary = pieces().filter(func(item): return _name(item) == q[0]).front()
		var hang: bool = q[0] == "织巢枝_动"
		var start := int(q[2])
		var end := int(q[3])
		var step := signi(end - start)
		var line := range(start, end + step, step)
		var back := line.duplicate()
		back.reverse()
		var opacity := {}
		var safe := true
		var yielded := false
		var same := true
		s.finish(Rect2(home + Vector2(q[1], start), main.VIEW))
		for y in line + back:
			main.cam_pos = home + Vector2(q[1], y)
			p.place(main.cam_pos + Vector2(200, lerpf(203.0, q[4], inverse_lerp(start, end, y))))
			main._apply_cam(0.0)
			if w.node == null:
				safe = false
				break
			var shown: float = w.node.modulate.a if w.node.visible else 0.0
			var top: float = w.node.position.y - a.origin.y
			if hang:
				safe = safe and top <= 0 and shown > 0.9
			else:
				if top + w.size.y <= main.VIEW.y: safe = safe and shown == 0.0
				if q[0] == "竹匾_翻" and y == 28:
					yielded = top + w.size.y > main.VIEW.y and shown > 0.9 and covered(_me(), true)[0] > 0.0 and covered(_me())[0] == 0.0
			if opacity.has(y): same = same and opacity[y] == shown
			opacity[y] = shown
		t.ok(safe and opacity.get(start, 0.0) > 0.5, "%s 换层时露了切边或原地不见了" % q[0])
		t.ok(same, "%s 同一个镜头往返显隐不同" % q[0])
		if not hang: t.ok(opacity.get(end, 1.0) == 0.0, "%s 下层还看得见" % q[0])
		if q[0] == "竹匾_翻": t.ok(yielded, "竹匾没有只在她身上透开")

## 站在每个有名字的地方（门口、梯子两头、落脚点），检查从帽子到脚有没有被挡。
func _clear() -> void:
	var n := 0
	for k: String in a.nodes.keys():
		if not k.get_slice("/", 0) in ["sand_zhenxi", "sand_huaishu", "sand_ganji", "sand_yaopo", "sand_shaichang", "sand_tukeng"] and not k.begins_with("sand_qu_") and not k.begins_with("sand_ji_") or k.contains("@"): continue
		main.enter_at(k)
		main.snap_cam()
		await t.f(12)
		if p.position.distance_to(a.v(a.nodes[k])) > 8.0: continue       # 屋里的楼板，进了屋才有
		n += 1
		var c := covered(_me())
		t.ok(c[0] == 0.0, "站在 %s 被 %s 挡住 %d%%" % [k, c[1], c[0] * 100.0])
	t.ok(n > 40, "只看了 %d 个地方" % n)
	print("TOWN 前景：看了 %d 个站的地方" % n)

## 从飞船一路走到下街东头
func _walk() -> void:
	main.enter_at("sand_zhenxi/飞船")
	main.snap_cam()
	await t.f(60)
	s.stats.late = 0
	s.stats.tick_us.clear()
	var run_ := 0
	var most := 0
	var by := ""
	p.sim = {"right": true}
	for i in 60 * 60:
		await t.f(1)
		var c := covered(_me())
		run_ = run_ + 1 if c[0] > 0.5 else 0
		if run_ > most:
			most = run_
			by = c[1]
		if p.position.x - home.x > 1300.0: break
	p.sim = {}
	t.ok(p.position.x - home.x > 1300.0, "没走到下街东头，停在 %.0f" % (p.position.x - home.x))
	t.ok(most <= 30, "一路上她被 %s 挡住过半 %.2f 秒" % [by, most / 60.0])
	t.ok(s.stats.late == 0, "一路走过去缺图 %d 帧" % s.stats.late)
	var us: Array = s.stats.tick_us
	us.sort()
	t.ok(us[us.size() / 2] < 1500, "管图平常一帧就要 %.2f 毫秒" % (us[us.size() / 2] / 1000.0))
	print("TOWN 前景：从飞船走到下街东头，被挡住过半最久 %.2f 秒（%s）；主线程管图一帧平常 %.2f 毫秒，最慢 %.2f" % [most / 60.0, by, us[us.size() / 2] / 1000.0, us[-1] / 1000.0])

# ---------------------------------------------------------------- 警察那一份
## 早上在飞船跟前走，下午坐在桥头，晚上在车马店门前走。她从旁边来回走，再变成东西原地躲一阵
func run_law(test: Node) -> void:
	_from(test)
	t.ok(main.newlook, "这一份要加 --newlook")
	var o0: Vector2 = main.people.corner("sand_zhenxi")
	for q in [["morning", 60.0, 760.0, 80], ["afternoon", 1250.0, 1750.0, 40], ["evening", 1000.0, 1700.0, 60]]:
		await t.fresh(q[0], o0.x + q[1] + 60.0, o0.y + 404.0)
		t.law.truce = 9999.0
		t.ok(await t.until(func(): return t.who("车马店的警察") != null, 4.0), "%s 警察没上场" % q[0])
		var c: Node2D = t.who("车马店的警察")
		if c == null: continue
		var dir := 1
		var got := {"most": 0, "by": "", "run": 0, "hid": {}, "alone": true, "x": INF}
		for i in 60 * int(q[3]):
			p.sim = {("right" if dir > 0 else "left"): true}
			await t.f(1)
			if (p.position.x - o0.x - (q[2] if dir > 0 else q[1])) * dir > 0.0: dir = -dir
			_look_at(c, got)
		p.sim = {}
		t.ok(got.most <= 18, "%s 警察被 %s 挡住 %.2f 秒" % [q[0], got.by, got.most / 60.0])
		t.ok(got.alone, "%s 有一件整个淡掉了，不是只透开一小块" % q[0])
		print("LAW 前景 %s：他的脸最久被挡 %.2f 秒；透开过的 %s" % [q[0], got.most / 60.0, got.hid.keys()])
		if q[0] != "morning": continue
		t.ok(got.hid.has("船壳圈"), "船壳圈一次也没透开，这一段没测到东西")
		if got.x == INF: continue
		# 变成东西躲在刚才挡住他的那个地方
		p.place(Vector2(got.x, a.floor_y(got.x, o0.y + 390.0, 60.0) - 1.0))
		main.snap_cam()
		await t.f(30)
		await t.hide_quietly()
		t.law.truce = 9999.0
		t.ok(p.look.hide_state() != p.look.FREE, "没躲起来")
		got.most = 0
		got.run = 0
		for i in 60 * 40:
			await t.f(1)
			_look_at(c, got)
		t.ok(got.most <= 18, "她躲着的时候，警察被 %s 挡住 %.2f 秒" % [got.by, got.most / 60.0])
		# 他走开（整个收走），0.3 秒多一点就都回来
		main.patrol_on = false
		main.people.reset()
		await t.f(24)
		t.ok(pieces().all(func(w): return w.node == null or w.cover == 1.0), "警察走了，前景没回来")
		main.patrol_on = true
	print("LAW 前景 测完")

func _look_at(c: Node2D, got: Dictionary) -> void:
	if not is_instance_valid(c) or not Rect2(a.origin, main.VIEW).grow(-12.0).has_point(c.position - Vector2(0, 30)):
		got.run = 0
		return
	var eye: Vector2 = c.position + (c.look.eye(c.facing) if c.look.has_eyes() else Vector2(0, -33))
	var worst: Array = [0.0, ""]
	for r in [Rect2(eye - Vector2(8, 7), Vector2(17, 14)), Rect2(c.position + Vector2(9 if c.gaze() > 0 else -27, -30), Vector2(18, 14))]:
		var q := covered(r)
		if q[0] > worst[0]: worst = q
		var bare := covered(r, true)
		if bare[0] > 0.3 and q[0] < 0.1:
			if not got.hid.has(bare[1]) and bare[1] == "船壳圈": got.x = p.position.x
			got.hid[bare[1]] = true
	got.run = got.run + 1 if worst[0] > 0.3 else 0
	if got.run > got.most:
		got.most = got.run
		got.by = worst[1]
	if pieces().any(func(w): return w.node and w.state == s.ON and w.cover < 1.0): got.alone = false
