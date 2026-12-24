extends Node
## 能进屋的镇子的自测（headless）：main.gd 收到 --towntest 时建这个节点跑。按键全走 player.sim，和真的按键同一条路。
## 分几份同时跑：--towntest=walk 每条路、每一跳两个方向，再连着走遍；roof 每个高处随便站在哪都下得来；room 进出屋、看守；hide 躲。
## 不另外写就只管「槐树下」；加 --rest 管镇子其余的块，--in=qu 管暗渠，--in=ji 管赶集路和集市。
## --towntest=seam 查块和块的接头、出镇的两头、瓜棚上的瞌叔；under 查暗渠的光、暗和木盆。

const ID := "sand"                   # 整颗星球是一个区域；各块里的名字前面带块名

var main: Node
var p: CharacterBody2D
var look: Node2D
var town: Node2D
var where := "home"                  # 这一份管哪片：home 槐树下 / rest 陶瓦镇其余的块 / qu 暗渠 / ji 赶集路和集市
var rest := false                    # true = 不是「槐树下」

func place_of(id: String) -> String:
	if id == main.area.book.home: return "home"
	if id.begins_with("sand_qu_"): return "qu"
	return "ji" if id.begins_with("sand_ji_") or id == "sand_ganji" else "rest"

## --slice=0/3：这一片的块按顺序切成三段，只管第一段
var slice := Vector2i(0, 1)
var _mine := {}
func _in(k: int) -> bool:
	return _named(main.area.book.blocks[k].id + "/")

## 名字前面的块名归不归这一份管
func _named(n: String) -> bool:
	if _mine.is_empty():
		var all: Array = main.area.book.blocks.map(func(b): return b.id).filter(func(b): return place_of(b) == where)
		for i in all.size(): if i * slice.y / all.size() == slice.x: _mine[all[i]] = true
	return _mine.has(n.get_slice("/", 0))

func f(n: int) -> void:
	for i in n: await get_tree().physics_frame

func ok(cond: bool, what: String) -> void:
	main._ok(cond, "镇子 " + what)

func until(what: Callable, secs: float) -> bool:
	for i in int(secs * 60):
		if what.call(): return true
		await f(1)
	return what.call()

func run() -> void:
	p = main.player
	p.sim_on = true
	look = p.look
	town = main.area.town
	await f(10)
	var only := PackedStringArray()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--towntest"): only = a.trim_prefix("--towntest").trim_prefix("=").split(",", false)
		if a == "--rest": where = "rest"
		if a.begins_with("--in="): where = a.substr(5)
		if a.begins_with("--slice="): slice = Vector2i(int(a.substr(8).get_slice("/", 0)), int(a.get_slice("/", 1)))
	rest = where != "home"
	if only.is_empty() or "walk" in only: await _walk()
	if only.is_empty() or "roof" in only: await _roof()
	if only.is_empty() or "room" in only: await _rooms()
	if only.is_empty() or "hide" in only: await _hide()
	if only.is_empty() or "seam" in only: await _seams()
	if only.is_empty() or "under" in only: await _under()
	print("SELFTEST %s checks=%d fails=%d" % ["PASS" if main.fails == 0 else "FAIL", main.checks, main.fails])
	get_tree().quit(0 if main.fails == 0 else 1)

# ---------------------------------------------------------------- 走
func _walk() -> void:
	main._cover_test(ID)
	# 屋里的楼板、梯子要真的进了屋才有，留给最后连着走的那一遍
	for i in main.area.floor_paths.size():
		if main.area.floor_paths[i].house != "" or not _in(main.area.floor_paths[i].block): continue
		await main._walk_test(ID, i, false)
		await main._walk_test(ID, i, true)
	for x in main.area.forks: if _named(str(x.node)): await main._fork_test(ID, x)
	for l in main.area.ladders: if l.house == "" and _named(l.a): await main._ladder_test(ID, l)
	# 每一跳：从好几个地方起跳都要跳得到，只有一个准点才跳得上的不算
	for m in main.area.book.moves:
		if m.how != "jump" or not _in(m.block): continue
		var good := 0
		for n in 4:
			main.enter_at(m.a)
			p.sim = {}
			await f(12)
			if await main.jump(m, n): good += 1
		ok(good >= 2, "%s → %s 只有 %d/%d 个起跳点跳得到" % [m.a, m.b, good, 4])
		if good < 4: print("NOTE %s → %s 起跳点 %d/%d 行" % [m.a, m.b, good, 4])
	# 从任意一处到另外每一处：先在图上查，再从出发点不瞬移地把每一步都走一遍（走不通的会报）
	var g: Dictionary = main._graph("sand")
	var names: Array = g.keys()
	ok(names.size() == main.area.nodes.size(), "有 %d 个地方没有路" % (main.area.nodes.size() - names.size()))
	var cut := 0
	for a in names if slice.x == 0 else []:                      # 分段的只查一遍
		var to: Dictionary = main._reach(g, a)
		for b in names:
			if not to.has(b):
				cut += 1
				if cut < 6: print("FAIL 从 %s 到不了 %s" % [a, b])
	ok(cut == 0, "%d 对地方走不通" % cut)
	if slice.x == 0: print("TOWN %d 个地方，任意两处之间 %d 对都查过" % [names.size(), names.size() * (names.size() - 1)])
	var from: String = main.area.key(str(main.area.book.spawn))                 # 分段的从自己那一段开头走起，不从飞船那儿一路跑过来
	if slice.x > 0: from = names.filter(func(n): return _named(n.trim_prefix(ID + ".")))[0].trim_prefix(ID + ".")
	await main._every_edge_test("sand", g, "%s.%s" % [ID, from], func(from: String, _e): return _named(from.trim_prefix(ID + ".")))

# ---------------------------------------------------------------- 每个高处都下得来
## 每条比街面高的路，每隔 24 像素站一次：点 ↓ 能落就落，落不了就往两头走下去。最后都要脚踩在比原来低的地面上
func _roof() -> void:
	var a: Node2D = main.area
	var n := 0
	for i in a.floor_paths.size():
		var fp: Dictionary = a.floor_paths[i]
		if fp.kind != "platform" or not _in(fp.block): continue
		var lo: float = minf(fp.points[0].x, fp.points[-1].x)
		var hi: float = maxf(fp.points[0].x, fp.points[-1].x)
		var x := lo + 4.0
		while x <= hi - 4.0:
			p.sim = {}
			a.release_forks()
			p.place(Vector2(x, a.path_y(i, x, fp.points[0].y) - 2.0))
			await f(14)
			var from := p.position
			if p.state == "ground" and p.on_path == i:
				n += 1
				if p.down_does() == "":            # 离岔口几步远、两条路只差一点点：落不下去，走两步就下来了（屏幕上也没有提示）
					var near_end: float = lo if x - lo < hi - x else hi
					ok(absf(near_end - x) < 64.0, "站在 %s→%s x=%d 按 ↓ 没反应" % [fp.a, fp.b, x])
					x += 24.0
					continue
				p.sim = {"down": true}
				await f(3)
				p.sim = {}
				if p.state == "climb": p.sim = {"down": true}
				await until(func(): return p.state == "ground" and p.position.y > from.y + 8.0, 6.0)
				p.sim = {}
				await f(6)
				# 台阶上下两段接头的地方，脚后跟会搭在下半段上：那是能走下去的台阶，也算下得来
				var stairs: bool = a.floor_paths.any(func(q): return q.kind == "stairs" and p.position.distance_to(q.points[-1]) < 10.0)
				# 分岔口和打叉的地方：换到低的那条上了，高低只差一点点
				if p.on_path != i and p.on_path >= 0 and a.floor_paths[p.on_path].kind != "platform": stairs = true
				ok(p.state == "ground" and (stairs or p.position.y > from.y + 8.0), "站在 %s→%s x=%d 按 ↓ 下不来，人在 %s" % [fp.a, fp.b, x, p.position.round()])
			x += 24.0
	print("TOWN 高处站了 %d 个地方，都下得来" % n)

# ---------------------------------------------------------------- 进出屋
func _rooms() -> void:
	for id in town.houses:
		var h: Dictionary = town.houses[id]
		if not _in(h.spec.block): continue
		var places := []                     # [那一间, 从哪进]
		if h.doors.is_empty(): for r in h.spec.rooms: places.append([r, Vector2((r[0] + r[2]) / 2.0, r[3])])
		else: for d in h.doors: places.append([h.spec.rooms[0], d])
		for place in places:
			var r: Array = place[0]
			var mid: float = place[1].x
			var ground: float = place[1].y
			main.enter_at(str(main.area.book.spawn))
			await f(40)
			ok(h.open == 0.0 and h.walls.all(func(w): return w.visible and w.modulate.a == 1.0), "%s 没人进去，前墙应该在" % id)
			p.place(Vector2(mid, ground - 3.0))
			await f(20)
			await until(func(): return not main.area.stream.busy(), 5.0)       # 人是直接挪过来的，不是走来的；不开窗口时帧跑得比真的时间快，等图读完再查
			if h.spec.has("enter"):
				ok(not h.inside and h.open == 0.0, "%s 只是路过门口，不该算进屋" % id)
				ok(main.hint_text().contains(main.word("hint_enter")), "%s 门口没提示怎么进" % id)
				p.sim = {"up": true}          # 按住不放：门边就是楼梯的也不许一进门就爬上去
				await f(20)
				ok(p.state == "ground", "%s 一进门就爬上楼梯了" % id)
				p.sim = {}
			h.open = 0.0 if not h.spec.has("enter") else h.open
			var last := -1.0
			var steps := 0
			for i in 60:
				await f(1)
				ok(h.open >= last, "%s 前墙淡着淡着又回来了" % id) if h.open < last else null
				if h.open != last: steps += 1
				last = h.open
			ok(h.open == 1.0 and h.walls.all(func(w): return not w.visible) and (steps >= 3 or h.spec.has("enter")), "%s 进屋以后前墙没淡掉（%.2f）" % [id, h.open])
			ok(h.room != null and h.room.visible, "%s 看不见屋里" % id)
			for who in main.residents:         # 坐在门前街上的人跟着前墙一起淡，屋里的人不淡
				if str(who.spec.get("fades", "")) == id: ok(not who.visible, "进了 %s，门前的%s还挡着" % [id, who.spec.name])
				if str(who.spec.get("house", "")) == id: ok(who.visible and who.modulate.a == 1.0, "进了 %s，看不见屋里的%s" % [id, who.spec.name])
			if h.spec.has("enter"):           # 在门口按 ↓ 出去，再进来
				await main._walk_to(Vector2(mid, ground), "")
				p.sim = {"down": true}
				await f(3)
				p.sim = {}
				ok(not h.inside and p.state == "ground", "%s 门口按 ↓ 出不去" % id)
				await f(5)
				ok(h.open > 0.0 and h.open < 1.0, "%s 前墙是一下子蹦回来的，不是慢慢的" % id)
				p.sim = {"up": true}
				await f(3)
				p.sim = {}
				await f(40)
				ok(h.inside and h.open == 1.0, "%s 出去以后进不来了" % id)
			# 走出去（不瞬移）：往出口那边走，走出范围前墙就回来
			var left: bool = mid - r[0] <= r[2] - mid if not h.doors.is_empty() else town.nearest_exit(h, r) < 0
			var out: Vector2 = Vector2(r[0] - 14.0 if left else r[2] + 14.0, ground)
			out.y = main.area.floor_y(out.x, out.y, 40.0)
			if absf(main.area.floor_y(out.x, out.y, 12.0) - out.y) < 12.0 and main.area.floor_y(out.x, -999.0, 9999.0) != -999.0:
				p.sim = {"left" if left else "right": true}
				await until(func(): return not town.in_rooms(h, p.feet()), 4.0)
				p.sim = {}
			else: ok(false, "%s 旁边没有地方走出去" % id)
			await f(50)
			ok(not h.inside and h.open == 0.0 and h.walls.all(func(w): return w.visible and w.modulate.a == 1.0), "%s 出来以后前墙没恢复（%.2f）" % [id, h.open])
	if where in ["qu", "ji"]: return
	# 从街这头跑到那头，一扇门都不按：一栋都不许开
	for line in [["下街西口", "下街东口"], ["上街西口", "上街东口"]]:
		main.enter_at(line[0])
		await f(10)
		var opened := false
		var goal: Vector2 = main.area.v(main.area.nodes[main.area.key(line[1])])
		p.sim = {"right": true}
		opened = await until(func(): return town.houses.values().any(func(h): return h.inside) or p.position.x > goal.x - 10.0, 14.0) and p.position.x <= goal.x - 10.0
		p.sim = {}
		ok(not opened and p.position.x > goal.x - 14.0, "%s 跑到 %s：半路进了屋或者没跑到，人在 %s" % [line[0], line[1], p.position.round()])
	if rest: return
	await _sentry()
	# 一天四段的接口：现在只有晌午有人；换到别的一段人都下场，换回来又都在
	var folk := func(c): return c.kind != "police" and place_of(c.spec.area) in ["home", "rest"]      # 警察一天四段都在，另外有 law_town 管
	var n: int = main.people.cast.filter(folk).size()
	main.set_part("morning")
	await f(3)
	ok(n == 19 and main.people.cast.filter(folk).is_empty(), "晌午镇上该有 19 个（连牛）（现在 %d），早上该没人" % n)
	main.set_part("noon")
	await f(3)
	var here := func(c): return c.spec.area == "sand_huaishu"
	ok(main.people.cast.filter(folk).size() == n and main.people.cast.filter(here).size() == 13 and main.people.cast.filter(here).all(func(c): return c.node != null), "换回晌午，人没回来")

## 大个：街上走来走去、站在门口都看不见；进了屋才看得见；跑出门就不追
func _sentry() -> void:
	main.patrol_on = true
	main.set_part(main.part)
	var g: Node2D = null
	for q in main.patrols: if q.room_fn.is_valid(): g = q
	if g == null:
		ok(false, "粮水铺里没有看守")
		return
	var id := str(main.people.specs("patrols")[0].house)
	var h: Dictionary = town.houses[id]
	var r: Array = h.spec.rooms[0]
	p.place(Vector2(r[0] - 40.0, r[3] - 3.0))
	await f(20)
	for key in ["right", "left"]:
		p.sim = {key: true}
		for i in 60 * 3:
			await f(1)
			if p.position.x > r[2] + 30.0 or p.position.x < r[0] - 30.0:
				if i > 60: break
			if g.state != g.CALM or g.in_sight(p.position):
				ok(false, "街上路过被看守看见了 x=%d" % p.position.x)
				break
		p.sim = {}
		await f(20)
	ok(g.state == g.CALM, "路过两趟以后看守应该没反应")
	p.place(Vector2(float(h.spec.enter), r[3] - 3.0))
	await f(12)
	p.sim = {"up": true}
	await f(2)
	p.sim = {}
	ok(await until(func(): return g.state == g.CHASING, 12.0), "进了屋一直站着，看守应该发现")
	p.place(Vector2(r[2] + 30.0, r[3] - 3.0))
	ok(await until(func(): return g.state in [g.SEARCH, g.BACK, g.CALM], 2.0), "出了门看守还在追")
	ok(await until(func(): return g.state == g.CALM and g.position.x == g.home.x, 12.0), "看守没回到原位")
	# 躲着就认不出：趁他看别处进去躲好，等他看过来
	p.place(Vector2(float(h.spec.enter), r[3] - 3.0))
	await f(12)
	await until(func(): return g.step == g.HOLD and g._st < 0.1 and signi(int(p.position.x - g.position.x)) != g.gaze(), 12.0)
	p.sim = {"up": true}
	await f(2)
	p.sim = {}
	await f(2)
	p.sim = {"hide": true}
	await f(3)
	p.sim = {}
	ok(await until(func(): return look.state == look.HIDDEN, 2.0), "屋里躲不成")
	ok(await until(func(): return g.in_sight(p.position), 12.0) and g.state == g.CALM, "屋里躲着还被看守认出来")
	print("TOWN 看守只看得见进屋的人")

# ---------------------------------------------------------------- 躲
## 每件能变的小物件：站在它旁边躲，变出来的就是它（离得更近的另一件也行，但必须是小物件）；街面、屋顶、地下都要有
func _hide() -> void:
	var zones := {"street": {}, "roof": {}, "under": {}, "indoor": {}}
	var have := {"street": 0, "roof": 0, "under": 0, "indoor": 0}
	for q in town.props:
		if not q.spec.get("mimic", true) or not _in(q.spec.block): continue
		have[str(q.spec.zone)] += 1
		if q.node == null:                  # 那一块还没加载：先过去等图到
			p.place(Vector2(q.spec.at[0], q.spec.at[1]))
			main.snap_cam()
			await until(func(): return q.node != null, 5.0)
		var im: Image = town._image(q)
		var foot := Vector2(float(q.spec.at[0]) + im.get_width() / 2.0, float(q.spec.at[1]) + im.get_height())
		if not rest:
			main.enter_at(str(main.area.book.spawn))
			await f(30)
		p.place(foot + Vector2(0, -3))
		var home := str(q.spec.get("house", ""))
		if home != "": town.enter(home)
		await f(40)
		if not town.shown(q):
			ok(q.spec.has("fades"), "%s 站在旁边也看不见它" % q.spec.id)
			continue
		var want: Dictionary = town.nearest(p.feet(), main.area.ground_fn(p.feet()))
		ok(not want.is_empty() and p.state == "ground", "%s 站在旁边认不出它" % q.spec.id)
		if want.is_empty(): continue
		if not await _once(str(q.spec.id)): continue
		ok(look.last.kind == "prop" and look.last.id == str(want.spec.id), "%s 旁边变成了 %s" % [q.spec.id, look.last.get("id", look.last.kind)])
		# 变出来的颜色都是那件东西自己的，没有混进墙
		ok(_own_colors(look._rest[0].get_image(), town._image(want)), "%s 变出来混进了别的颜色" % want.spec.id)
		zones[str(q.spec.zone)][str(want.spec.id)] = true
		await _leave()
	# 旁边没有东西的地方：变成脚下那种地面 / 屋顶的鼓包
	var bare := 0
	for fp in main.area.floor_paths:
		if fp.house != "" or not _in(fp.block): continue
		var x: float = roundf((fp.points[0].x + fp.points[-1].x) / 2.0)
		p.place(Vector2(x, main.area.path_y(main.area.floor_paths.find(fp), x, fp.points[0].y) - 2.0))
		main.snap_cam()
		await f(30 if rest else 14)
		if p.state != "ground" or not town.nearest(p.feet(), main.area.ground_fn(p.feet())).is_empty(): continue
		if await _once("%s→%s" % [fp.a, fp.b]):
			bare += 1
			ok(_no_hole(look._rest[0].get_image()), "%s→%s 的鼓包里露出黑洞" % [fp.a, fp.b])
			ok(look.last.kind == "ground", "%s→%s 旁边没东西，应该变成地面" % [fp.a, fp.b])
			await _leave()
	for z in zones: ok(zones[z].size() >= mini(3, have[z]), "%s 只变成过 %d 种东西" % [z, zones[z].size()])
	print("TOWN 变成过：街面 %d 种，屋顶 %d 种，地下 %d 种，屋里 %d 种；空地上 %d 处" % [zones.street.size(), zones.roof.size(), zones.under.size(), zones.indoor.size(), bare])

func _once(where: String) -> bool:
	p.sim = {"hide": true}
	await f(3)
	p.sim = {}
	var good: bool = await until(func(): return look.state == look.HIDDEN, 2.0)
	var u: Rect2i = look._rest[0].get_image().get_used_rect() if good else Rect2i()
	ok(good and u.size.x >= 8 and u.size.y >= 6, "%s 没躲成 %s" % [where, u])
	return good

func _leave() -> void:
	p.sim = {"hide": true}
	await f(3)
	p.sim = {}
	ok(await until(func(): return look.state == look.FREE, 1.5), "躲完出不来")

func _own_colors(got: Image, src: Image) -> bool:
	var have := {}
	for y in src.get_height():
		for x in src.get_width():
			if src.get_pixel(x, y).a > 0.5: have[src.get_pixel(x, y).to_rgba32() | 255] = true
	for y in got.get_height():
		for x in got.get_width():
			var c := got.get_pixel(x, y)
			if c.a > 0.5 and not have.has(c.to_rgba32() | 255): return false
	return true

func _no_hole(im: Image) -> bool:
	for y in im.get_height():
		for x in im.get_width():
			var c := im.get_pixel(x, y)
			if c.a > 0.5 and c.r + c.g + c.b < 0.1: return false
	return true

# ---------------------------------------------------------------- 块和块的接头
## 按住方向从 a 一直到 b，每一帧都看：脚在地上、没有一下子挪一大截、镜头没有跳、跟前的图都到了。hint = 起步时在分岔口按住的键
func _line(a: String, b: String, hint := "", fast := true) -> void:
	var st: Node2D = main.area.stream
	p.sim = {}
	main.area.release_forks()
	p.place(main.area.v(main.area.nodes[a]) + Vector2(0, -1))
	main.snap_cam()
	await f(30)
	st.stats.late = 0
	var goal: Vector2 = main.area.v(main.area.nodes[b])
	var from := p.position
	var dir := signf(goal.x - from.x)
	var last := p.position
	var cam: Vector2 = main.cam_pos
	var bad := {}
	for i in int(absf(goal.x - from.x) / 60.0 * 60.0) + 120:
		p.sim = {("right" if dir > 0 else "left"): true}
		if fast: p.sim["run"] = true
		if hint != "" and absf(p.position.x - from.x) < 16.0: p.sim[hint] = true
		await f(1)
		if st.busy(): OS.delay_msec(4)
		if p.state != "ground": bad["脚离地"] = p.position.round()
		if absf(p.position.y - last.y) > 9.0 or absf(p.position.x - last.x) > 6.0: bad["人跳了一下"] = p.position.round()
		if (main.cam_pos - cam).length() > 9.0: bad["镜头跳了一下"] = p.position.round()
		last = p.position
		cam = main.cam_pos
		if (goal.x - p.position.x) * dir <= 0.0: break
	p.sim = {}
	ok((goal.x - p.position.x) * dir <= 0.0 and absf(p.feet().y - goal.y) < 12.0, "%s 一路跑到 %s，停在 %s" % [a, b, p.position.round()])
	ok(bad.is_empty(), "%s → %s 路上 %s" % [a, b, bad])
	ok(st.stats.late == 0, "%s → %s 有 %d 次图还没到" % [a, b, st.stats.late])
	await f(20)

const Z := "sand_zhenxi/"
const H := "sand_huaishu/"
const Y := "sand_yaopo/"
const T := "sand_tukeng/"

func _seams() -> void:
	var a: Node2D = main.area
	# 设计说好的八个接头：两边都有路接上，两块的名字指的是同一个点
	for n in ["下街西口", "下街东口", "上街西口", "上街东口", "晒场台阶口", "通铺脊右", "水洞口", "旧土洞口"]:
		var k: String = a.key(n)
		var sides := {}
		for fp in a.floor_paths: if k in [fp.a, fp.b]: sides[fp.points[0].x + fp.points[-1].x > a.nodes[k][0] * 2.0] = true
		ok(sides.size() == 2, "接头 %s 只有一边有路" % n)
	# 街面从镇子最西头跑到最东头、再跑回来；上街、地下、棚顶、晒场各跑一个来回
	for l in [[Z + "西边", T + "东边"], [Z + "绳梯顶", Y + "窑口"], [Z + "沟里", T + "坑里洞口"], [Y + "晒场口", Y + "坡顶"], [H + "晒场台阶口", Y + "晒场口"]]:
		for way in [[l[0], l[1]], [l[1], l[0]]]:
			var from: String = a.key(way[0])
			var to: String = a.key(way[1])
			var hint := ""
			if way[0] == Y + "窑口" or way == [H + "晒场台阶口", Y + "晒场口"]: hint = "up"
			if way[0] == Y + "晒场口" and way[1] == H + "晒场台阶口": hint = "down"
			await _line(from, to, hint)
	# 出镇的两头：走到头停住，挡着她的是画出来的东西
	for e in [[Z + "西边", "left", "sand_lan_xi"], [T + "东边", "right", "sand_lan_dong"]]:
		p.place(a.v(a.nodes[e[0]]) + Vector2(0, -1))
		main.snap_cam()
		await f(30)
		p.sim = {e[1]: true, "run": true, "jump": true}
		await f(120)
		p.sim = {}
		await f(40)
		var b: Dictionary = a.book.blocks.filter(func(q): return q.id == e[2])[0]
		var im: Image = load(b.dir + "lower.png").get_image()
		var side: int = b.rect.end.x - 6 if e[1] == "left" else b.rect.position.x + 6
		var gap := absf(p.position.x - side)
		ok(p.state == "ground" and gap < 24.0, "出镇的 %s 停在离挡路的东西 %d 像素的地方" % [e[0], gap])
		var top := int(p.position.y - 100.0 - b.rect.position.y)
		# 塌下来的土、草垛都是斜着往上收的：从脚边到头顶上面，每一层往里 45 像素之内都得有东西
		for y in range(top + 20, top + 96, 8):
			var x: int = side - int(b.rect.position.x)
			var deep := 0
			while deep < 45 and im.get_pixel(x, y).a <= 0.5:
				x += -1 if e[1] == "left" else 1
				deep += 1
			ok(deep < 45, "%s 挡路的东西在高 %d 处是空的" % [e[0], top + 100 - y])
	await _dozer()
	print("TOWN 八个接头来回都跑过；两头走到头停得住")

## 瞌叔睡在瓜棚上：街上来回走都不理；爬上去、等他醒，会追；怎么追都不走出瓜棚；她跳下去就算了
func _dozer() -> void:
	main.patrol_on = true
	main.set_part(main.part)
	var a: Node2D = main.area
	p.place(a.v(a.nodes[T + "瓜棚梯脚"]) + Vector2(-60, -2))
	main.snap_cam()
	await until(func(): return main.patrols.any(func(q): return q.kind == "rest"), 5.0)
	var g: Node2D = null
	for q in main.patrols: if q.kind == "rest": g = q
	if g == null:
		ok(false, "瞌叔不在瓜棚上")
		return
	for i in 60 * 10:
		p.sim = {"right" if i / 90 % 2 == 0 else "left": true}
		await f(1)
		if g.state != g.CALM: break
	p.sim = {}
	ok(g.state == g.CALM, "瓜棚底下走路把瞌叔吵醒了")
	p.place(a.v(a.nodes[T + "瓜棚右"]) + Vector2(-14, -2))
	var worst := 0.0
	var chased := false
	for i in 60 * 14:
		await f(1)
		worst = maxf(worst, absf(g.position.y - a.nodes[T + "瓜棚右"][1]))
		if g.state == g.CHASING: chased = true
		if g.state == g.STUNNED: break
	ok(chased, "爬上瓜棚站在瞌叔跟前，他没追")
	p.place(a.v(a.nodes[T + "瓜地口"]) + Vector2(0, -2))
	ok(await until(func(): return g.state == g.CALM and absf(g.position.x - g.home.x) < 2.0, 12.0), "她下去以后瞌叔没回去睡")
	ok(worst < 4.0, "瞌叔追人追到半空去了（%d）" % worst)

# ---------------------------------------------------------------- 暗渠：光、暗、木盆
func _under() -> void:
	var a: Node2D = main.area
	var u: Node2D = a.unders[0]
	var pos := func(n: String) -> Vector2: return a.v(a.nodes[a.key(n)])
	# 底下是暗的，地面上不暗；梯子、出口、门口、岔口比旁边亮
	ok(u.dark_at(pos.call("sand_qu_s1/上西口") - Vector2(0, 20)) == 0.0, "地面上也暗了")
	ok(u.dark_at(pos.call("sand_qu_x1/渠尾") - Vector2(0, 40)) > 0.4, "水边不暗")
	for n in ["sand_qu_x1/下西口", "sand_qu_x1/短井脚", "sand_qu_x1/窖水路口", "sand_qu_x2/深井脚", "sand_qu_x3/歇脚井脚", "sand_qu_x3/岔渠", "sand_qu_x3/岔渠底", "sand_qu_x4/塌井坡脚", "sand_qu_x2/淘家门口"]:
		ok(u.dark_at(pos.call(n) - Vector2(0, 20)) < 0.36, "%s 太暗，看不清（%.2f）" % [n, u.dark_at(pos.call(n) - Vector2(0, 20))])
	for l in a.ladders:
		if where_is(l.a) != "qu" or l.house != "": continue
		var y: float = l.top.y + 20.0
		while y < l.bottom.y:
			ok(u.dark_at(Vector2(l.top.x, y)) < 0.36, "梯子 %s 在高 %d 太暗" % [l.a, y])
			y += 24.0
	# 井口的光：晌午在正下面，早上往右、下午往左，傍晚没有；走进去人变亮
	var foot: Vector2 = pos.call("sand_qu_x1/短井脚")
	p.place(foot + Vector2(-140, -2))
	main.snap_cam()
	await f(4)
	for t in [["morning", 34.0], ["noon", 0.0], ["afternoon", -34.0]]:
		main.set_part(t[0])
		await f(2)
		await get_tree().process_frame
		ok(u.light_at(foot + Vector2(t[1], -14)) > 0.3, "%s 短井底下没有光" % t[0])
		if t[1] != 0.0: ok(u.light_at(foot + Vector2(-t[1], -14)) == 0.0, "%s 的光没斜" % t[0])
	main.set_part("evening")
	await f(2)
	await get_tree().process_frame
	ok(u.light_at(foot + Vector2(0, -14)) == 0.0 and u.light_at(u.at + Vector2(2150, 780)) > 0.5, "傍晚应该只剩灯")
	main.set_part("noon")
	p.place(foot + Vector2(-140, -2))
	main.snap_cam()
	await f(60)
	var dim: float = look.modulate.r
	p.place(foot + Vector2(-24, -2))
	await f(60)
	ok(look.modulate.r > dim + 0.1, "走进光里人没变亮（%.2f → %.2f）" % [dim, look.modulate.r])
	# 变身以后跟着旁边一起暗，不然一眼就认出来
	p.place(foot + Vector2(-140, -2))
	await f(40)
	if await _once("暗处"):
		await f(40)
		ok(absf(look.modulate.r - (1.0 - u.dark_at(p.position - Vector2(0, 14)))) < 0.08, "暗处变了身还亮着（%.2f）" % look.modulate.r)
		await _leave()
	# 每只盆：坐上去不管，一路漂到渠尾自己下来，一路图都在、盆和人不跳
	var st: Node2D = a.stream
	for b in u.boats.duplicate():
		p.sim = {}
		var y: float = u.at.y + u._y(u.spec.tub.path, b.home)
		p.place(Vector2(u.at.x + b.home + 10, a.floor_y(u.at.x + b.home + 10, y - 8.0, 20.0) - 2.0))
		main.snap_cam()
		await f(30)
		ok(main.hint_text().contains(main.word("hint_tub")), "盆边没提示怎么坐")
		p.sim = {"up": true}
		await f(2)
		p.sim = {}
		await f(40)
		ok(u.riding() and main.hint_text() == main.word("hint_tub_off") or main.hint_text().contains(main.word("hint_tub_off")), "x=%d 的盆坐不上去" % b.home)
		st.stats.late = 0
		var last := p.position
		var jumpy := 0
		for i in 60 * 40:
			await f(1)
			if st.busy(): OS.delay_msec(4)
			if not u.riding(): break
			if (p.position - last).length() > 9.0: jumpy += 1
			last = p.position
		await f(50)
		ok(not u.riding() and p.state == "ground" and absf(p.position.x - u.at.x - 560.0) < 60.0, "从 x=%d 漂下来停在 %s" % [b.home, p.position - u.at])
		ok(jumpy == 0 and st.stats.late == 0, "从 x=%d 漂下来跳了 %d 下，图晚了 %d 次" % [b.home, jumpy, st.stats.late])
		await f(200)
	# 半路随时下得来：跳、↓ 都行，下来站在水边的路上
	var n := 0
	for k in 14:
		var b: Dictionary = u.boats[0]
		p.sim = {}
		b.free = false
		b.x = b.home
		b.v = 0.0
		p.place(Vector2(u.at.x + b.home, a.floor_y(u.at.x + b.home, u.at.y + 760.0, 20.0) - 2.0))
		main.snap_cam()
		await f(16)
		p.sim = {"up": true}
		await f(2)
		p.sim = {}
		await f(30)
		b.x = b.home - 40.0 - k * 290.0
		await f(20)
		p.sim = {"jump" if k % 2 == 0 else "down": true}
		await f(2)
		p.sim = {}
		await f(50)
		var good: bool = not u.riding() and p.state == "ground" and absf(p.feet().y - u.at.y - u._y(u.spec.tub.path, p.position.x - u.at.x)) < 24.0
		ok(good, "漂到 x=%d 下不来，人在 %s %s" % [b.home - 40 - k * 290, p.position - u.at, p.state])
		if good: n += 1
	print("TOWN 暗渠：光和暗对；四只盆都漂得到头；半路 %d 处都下得来" % n)

func where_is(n: String) -> String:
	return place_of(n.get_slice("/", 0))
