extends Node
## 能绕圈、能往里走的自测（headless），用 tools/ringmap_make.py 造的假地图：
##   --planet=sand --map=res://planets/test/ringmap/map.json --ringtest=lap / far / seam / road
## lap 近的那圈左右各绕两圈多；far 远的那圈一样，再踩着接缝来回走；seam 接缝上看不看得出来、人和东西跟不跟得过来；road 路口按 ↑ 往里、↓ 往外，和梯子、门挨着时谁先。

var main: Node
var p: CharacterBody2D
var look: Node2D
var a: Node2D
var st: Node2D
var town: Node2D
var _last := 0

func ok(cond: bool, what: String) -> void:
	main._ok(cond, "绕圈 " + what)

## 图没读完的时候按真实时间走，和 stream_selftest.gd 一样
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
	a = main.area
	st = a.stream
	town = a.town
	var only := ""
	for x in OS.get_cmdline_user_args(): if x.begins_with("--ringtest="): only = x.substr(11)
	await f(20)
	if only in ["", "lap"]: await _laps(0)
	if only in ["", "far"]:
		await _laps(1)
		await _astride()
	if only in ["", "seam"]:
		await _look_same()
		await _things()
		await _folk()
	if only in ["", "road"]: await _roads()
	print("SELFTEST %s checks=%d fails=%d" % ["PASS" if main.fails == 0 else "FAIL", main.checks, main.fails])
	get_tree().quit(0 if main.fails == 0 else 1)

func put(pos: Vector2) -> void:
	p.sim = {}
	p.place(pos)
	main.snap_cam()
	await f(4)
	await until(func(): return not st.busy(), 8.0)
	await f(16)

func ring(k := 0) -> Dictionary:
	return a.book.rings[k]

func tap(key: String) -> void:
	p.sim = {key: true}
	await f(2)
	p.sim = {}
	await f(2)

# ---------------------------------------------------------------- 挪回去那一下，屏幕上有没有变
## 屏幕里现在有什么：每样东西的图、离镜头左上角多远、多透明
func _seen() -> Array:
	var cam: Vector2 = main.cam_pos.round()
	var view := Rect2(cam, Vector2(480, 270))
	var out := []
	for box in [st, town]:
		for s in box.get_children():
			if s.is_queued_for_deletion() or not s.visible or s.modulate.a == 0.0: continue
			if Rect2(s.position, s.texture.get_size()).intersects(view): out.append("%s %s %.2f z%d" % [s.get_meta("path", s.texture.resource_path).get_file(), (s.position - cam).round(), s.modulate.a, s.z_index])
	for s in a.layers:
		var at: Vector2 = cam - s.position
		if s.region_enabled: at.x = fposmod(at.x, s.texture.get_width())
		out.append("远景 %s %s" % [s.name, at.round()])
	for who in main.residents + main.patrols:
		if view.grow(40).has_point(who.position): out.append("人 %s %s %d" % [who.name, (who.position - cam).round(), who.facing])
	out.append("她 %s" % (p.position - cam).round())
	out.sort()
	return out

func _look_same() -> void:
	var r := ring()
	var places := 0
	for y in [400.0, 180.0, 515.0]:             # 街面、上街、地下，接缝都要接得上
		for side in [1, -1]:
			var x: float = r.x0 + r.w + 58.0 if side > 0 else r.x0 - 58.0
			await put(Vector2(x, r.home_at.y + y - 3))
			ok(p.state == "ground" and absf(p.position.x - x) < 1.0, "接缝外面 %d、高 %d 站不住，人在 %s" % [side * 58, y, p.position.round()])
			var was: Array = _seen()
			var on: String = a.floor_paths[p.on_path].uid if p.on_path >= 0 else "空"
			main._wrap(50.0)
			main.people.tick()
			main._apply_cam(0.0)
			var now: Array = _seen()
			ok(absf(p.position.x - (x - side * r.w)) < 1.0, "没挪回去")
			ok(was == now, "高 %d、往%s挪回去时屏幕上变了：%s → %s" % [y, "左" if side > 0 else "右", was.filter(func(q): return not q in now), now.filter(func(q): return not q in was)])
			ok(p.on_path >= 0 and a.floor_paths[p.on_path].uid == on, "挪回去以后脚下换了一条路")
			var before := p.position
			await f(6)
			ok(p.state == "ground" and p.position.distance_to(before) < 1.5 and st.stats.late == 0, "挪回去以后没站稳或者图没到（%d）" % st.stats.late)
			places += was.size()
	ok(places > 60, "屏幕上没几样东西，等于没查")
	print("RING 接缝六个地方挪回去前后，屏幕上 %d 样东西全对得上" % places)

# ---------------------------------------------------------------- 绕好几圈
func _laps(k: int) -> void:
	var r := ring(k)
	for dir in [1, -1]:
		await put(Vector2(r.x0 + r.w / 2.0, a.floor_y(r.x0 + r.w / 2.0, r.home_at.y + 380, 200.0) - 3))
		a.laps = 0
		st.stats.late = 0
		var gone := 0.0
		var last := p.position
		var cam: Vector2 = main.cam_pos
		var bad := {}
		var stuck := 0
		while absf(gone) < r.w * 2.4 and stuck < 60:
			p.sim = {("right" if dir > 0 else "left"): true, "run": true}
			await f(1)
			var step := p.position.x - last.x
			if absf(step) > r.w / 2.0: step += r.w * -signf(step)
			var move: Vector2 = main.cam_pos - cam
			if absf(move.x) > r.w / 2.0: move.x += r.w * -signf(move.x)
			gone += step
			stuck = stuck + 1 if absf(step) < 0.5 else 0
			if p.state != "ground": bad["脚离地"] = p.position.round()
			if absf(step) > 6.0 or absf(p.position.y - last.y) > 9.0: bad["人跳了一下"] = p.position.round()
			if move.length() > 9.0: bad["镜头跳了一下"] = p.position.round()
			if p.position.x < r.x0 - 70.0 or p.position.x > r.x0 + r.w + 70.0: bad["跑出圈外"] = p.position.round()
			last = p.position
			cam = main.cam_pos
		p.sim = {}
		ok(stuck < 60 and signf(gone) == dir, "第 %d 圈往%s跑卡在 %s" % [k, "右" if dir > 0 else "左", p.position.round()])
		ok(absi(a.laps) >= 2, "跑了 2.4 圈只挪过 %d 次" % a.laps)
		ok(bad.is_empty(), "跑圈时 %s" % bad)
		ok(st.stats.late == 0, "跑圈时有 %d 次图还没到" % st.stats.late)
	main._cover_test("绕圈")
	print("RING 第 %d 圈往左往右跑了两圈多，没有停顿" % k)

## 踩着接缝来回走，不许一直挪
func _astride() -> void:
	var r := ring()
	await put(Vector2(r.x0 + r.w - 20, r.home_at.y + 395))
	a.laps = 0
	for i in 8:
		p.sim = {"right" if i % 2 == 0 else "left": true}
		await f(16)
	p.sim = {}
	ok(a.laps == 0, "踩着接缝来回走，挪了 %d 次" % a.laps)

# ---------------------------------------------------------------- 东西、房子、躲
func _things() -> void:
	var r := ring()
	var home: Vector2 = r.home_at
	# 门开着的时候挪：缸婆家离接缝近，从左边绕过来
	await put(home + Vector2(66, 398))
	await tap("up")
	await f(40)
	ok(town.houses["town0/gang"].inside and town.houses["town0@e/gang"].inside and town.houses["town0@e/gang"].open == 1.0, "房子的副本没有跟着开")
	await tap("down")
	await f(40)
	ok(not town.houses["town0/gang"].inside and town.houses["town0@e/gang"].open == 0.0, "房子的副本没有跟着关")
	# 在接缝外面那份缸婆家里，躲在补好的缸旁边：变成它，名字是真的那件
	await put(home + Vector2(r.w + 58, 398))
	await tap("up")
	await f(40)
	ok(p.position.x > r.x0 + r.w and town.houses["town0/gang"].inside, "接缝外面那份门进不去")
	await tap("hide")
	ok(await until(func(): return look.state == look.HIDDEN, 2.0), "在副本旁边躲不成")
	ok(str(look.last.get("id", "")) == "town0/补好的缸", "在副本旁边变成了 %s" % look.last)
	await f(30)
	ok(p.position.x > r.x0 + r.w, "躲着的时候不该挪")
	await tap("hide")
	ok(await until(func(): return look.state == look.FREE, 2.0), "躲完出不来")
	await tap("down")
	await f(30)
	# 拿走、放到别处：真的和副本一起
	town.take("town0/补好的缸")
	ok(not town.has_prop("town0/补好的缸") and not town.has_prop("town0@e/补好的缸"), "拿走以后副本还在")
	town.put("town0/补好的缸", Vector2(r.x0 + r.w + 90, home.y + 365))          # 放在接缝外面，等于放在圈头
	await until(func(): return not st.busy(), 5.0)
	await f(5)
	var at: Array = [town.props[town._index["town0/补好的缸"]].spec.at[0], town.props[town._index["town0@e/补好的缸"]].spec.at[0]]
	ok(absf(at[0] - r.x0 - 90) < 1.0 and absf(at[1] - at[0] - r.w) < 1.0, "放在接缝外面，换算错了 %s" % [at])
	await put(home + Vector2(100, 398))
	ok(town.props[town._index["town0/补好的缸"]].node != null, "绕回来看不见刚放下的缸")

# ---------------------------------------------------------------- 人
func _folk() -> void:
	main.patrol_on = true
	main.set_part(main.part)
	var r := ring()
	var home: Vector2 = r.home_at
	# 站在圈头往左看，圈尾那个人要在跟前（人只有一个，站到离她近的那边）
	await put(home + Vector2(20, 398))
	await f(5)
	var g: Node2D = null
	for q in main.patrols: g = q
	var walker: Node2D = null
	for q in main.residents: if q.spec.name == "过缝": walker = q
	ok(g != null and walker != null, "接缝那头的人没上场")
	if g == null or walker == null: return
	ok(absf(g.position.x - (r.x0 - 40)) < 3.0 and absf(walker.position.x - r.x0) < 130.0, "接缝那头的人没站过来：%s %s" % [g.position, walker.position])
	# 他看得见接缝这边的她，追过来；她绕着圈跑，两个人的距离不许跳
	ok(await until(func(): return g.state == g.CHASING, 12.0), "隔着接缝看不见她")
	var gap := absf(g.position.x - p.position.x)
	var jump := 0.0
	var hops: int = a.laps
	p.hop_ring(r.w)                           # 换到另一头，画面上还是同一个地方
	main.cam_pos.x += r.w
	await f(2)
	ok(absf(g.position.x - p.position.x) < 110.0, "她在另一头，追她的人没跟过来，隔了 %d" % absf(g.position.x - p.position.x))
	gap = absf(g.position.x - p.position.x)
	for i in 50:
		p.sim = {"right": true}
		await f(1)
		var now := absf(g.position.x - p.position.x)
		jump = maxf(jump, absf(now - gap))
		gap = now
	p.sim = {}
	ok(a.laps != hops and jump < 6.0, "追着跑过接缝，两个人的距离跳了 %.1f（挪了 %d 次）" % [jump, a.laps - hops])
	await put(home + Vector2(700, 398))
	await f(60 * 30)                          # 远了人会下场，在场下接着走回去
	await put(home + Vector2(300, 398))
	var c: Dictionary = main.people.cast.filter(func(q): return q.kind == "patrols")[0]
	ok(c.node != null and c.node.state == c.node.CALM, "追丢了没回去")
	if c.node != null: ok(absf(fposmod(c.node.position.x - r.x0, r.w) - (r.w - 40)) < 3.0, "回错了地方 %s" % c.node.position)
	main.patrol_on = false
	main.set_part(main.part)
	print("RING 人只有一个，隔着接缝看得见、追得过来、回得去")

# ---------------------------------------------------------------- 路口
func node(n: String) -> Vector2:
	return a.v(a.nodes[n])

func on_far() -> bool:
	return a.ring_at(p.position.x).name == "far"

func _roads() -> void:
	# 旁边什么都没有的路口：有提示；↑ 进去，↓ 出来，来回都站得稳、图是好的、远景盖得满
	await put(node("road1/D") + Vector2(6, -2))
	ok(main.hint_text().contains(main.word("hint_in")), "路口没提示怎么往里走（%s）" % main.hint_text())
	for trip in 3:
		st.stats.late = 0
		var seen := 0.0
		p.sim = {"up": true}
		for i in 30:
			await f(1)
			seen = maxf(seen, main.fade.modulate.a)
		p.sim = {"right": true}                                      # 走进去的路上乱按，不许动
		ok(await until(func(): return not main.busy, 4.0), "往里走卡住了")
		p.sim = {}
		ok(on_far() and p.position.distance_to(node("far1/D")) < 14.0 and p.state == "ground", "按 ↑ 没到远的那一圈，人在 %s" % p.position.round())
		ok(seen > 0.1 and main.fade.modulate.a == 0.0 and p.modulate.a == 1.0 and main.fade.color == Color.BLACK, "过场没做完整")
		ok(st.stats.late == 0, "到了那边有 %d 次图还没到" % st.stats.late)
		await put(node("far1/D") + Vector2(-4, -2))
		ok(main.hint_text().contains(main.word("hint_out")), "远的那边没提示怎么出来（%s）" % main.hint_text())
		await tap("down")
		ok(await until(func(): return not main.busy, 4.0) and p.position.distance_to(node("road1/D")) < 14.0, "按 ↓ 没回来，人在 %s" % p.position.round())
		await put(node("road1/D") + Vector2(6, -2))
	# 走着的时候按 ↑、躲着、跳在空中：都不进去
	p.sim = {"right": true, "up": true}
	await f(4)
	p.sim = {}
	await f(10)
	ok(not main.busy and not on_far(), "边走边按 ↑ 也进去了")
	await put(node("road1/D") + Vector2(0, -2))
	await tap("hide")
	await until(func(): return look.state == look.HIDDEN, 2.0)
	await tap("up")
	await f(20)
	ok(not main.busy and not on_far(), "躲着按 ↑ 也进去了")
	await tap("hide")
	await until(func(): return look.state == look.FREE, 2.0)
	await put(node("road1/D") + Vector2(40, -2))
	await tap("up")
	await f(10)
	ok(not main.busy and not on_far(), "离路口 40 像素也进去了")

	# 离梯子 12 像素的路口：谁近算谁的
	var g := node("road2/G")
	var u := node("road2/U")
	for c in [[g, "in"], [g + Vector2(6, 0), "in"], [u, "climb"], [u + Vector2(-5, 0), "climb"], [u + Vector2(5, 0), "climb"], [u + Vector2(7, 0), "in"]]:
		await put(c[0] + Vector2(0, -2))
		var hint: String = main.hint_text()
		p.sim = {"up": true}
		await f(4)
		var got := "in" if main.busy else "climb" if p.state == "climb" else "没反应"
		p.sim = {}
		ok(got == c[1], "离梯子 %d、离路口 %d 按 ↑：%s，应该 %s" % [absf(c[0].x - u.x), absf(c[0].x - g.x), got, c[1]])
		ok(hint.contains(main.word("hint_in")) == (c[1] == "in"), "离梯子 %d 的提示和实际不一样：%s" % [absf(c[0].x - u.x), hint])
		await until(func(): return not main.busy, 4.0)
	# 站在梯子正中，路口改用 E
	await put(u + Vector2(0, -2))
	ok(main.hint_text().contains(main.word("hint_in_e")), "梯子占了 ↑，没提示用 E（%s）" % main.hint_text())
	await tap("interact")
	ok(await until(func(): return not main.busy, 4.0) and on_far(), "梯子旁边按 E 进不去")
	# 出来时一直按着 ↓ / 进去时一直按着 ↑：到了那头挨着梯子也不许抓
	p.sim = {"down": true}
	await until(func(): return main.busy, 1.0)
	await until(func(): return not main.busy, 4.0)
	await f(30)
	ok(not on_far() and p.state == "ground", "一直按着 ↓ 出来以后 %s" % p.state)
	p.sim = {}
	await put(g + Vector2(0, -2))
	p.sim = {"up": true}
	await until(func(): return main.busy, 1.0)
	await until(func(): return not main.busy, 4.0)
	await f(40)
	ok(on_far() and p.state == "ground" and not main.busy, "一直按着 ↑ 进去以后 %s，人在 %s" % [p.state, p.position.round()])
	p.sim = {}

	# 正对着门：↑ 是进屋，E 是往里走
	await put(node("town0/缸婆家门口") + Vector2(0, -2))
	var both: String = main.hint_text()
	ok(both.contains(main.word("hint_enter")) and both.contains(main.word("hint_in_e")), "门口的两样提示不全：%s" % both)
	await tap("up")
	ok(town.houses["town0/gang"].inside and not main.busy, "门口按 ↑ 应该进屋")
	await f(30)
	await tap("down")
	await f(30)
	await tap("interact")
	ok(await until(func(): return not main.busy, 4.0) and on_far(), "门口按 E 没往里走")
	print("RING 路口来回都通；和梯子、门挨着时不打架")
