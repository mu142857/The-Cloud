extends RefCounted
## 新画面换了新图的房子自测：--towntest=fang --newlook --planet=sand
## 图和位置都换了；贴着旧墙的几层不在了；屋顶走线底下真的有画；从街西头的矮墙一路跳到拉坯铺屋顶，再走过瓦匠家的圆拱；
## 晒场七匹染布都在晃；上街墙根地上那几件，进哪栋哪栋的淡；
## 补瓦：洞漏下来的光、桌子凳子上的光一起没；照着光的小物件离了原位就不亮，变成它的时候也不带光。
## 走每条路、上下梯子、进出每扇门、高处下得来，由 walk / steps / room / roof 加 --newlook 查，这里不重复。

var t: Node
var main: Node
var p: CharacterBody2D
var a: Node2D
var town: Node2D
var home: Vector2

func run(test: Node) -> void:
	t = test
	main = t.main
	p = t.p
	a = main.area
	town = a.town
	home = a.book.home_at
	t.ok(main.newlook, "这一份要加 --newlook")
	var fresh: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(str(main.WORLDMAP.read(main.map_of(a.id)).fresh))).blocks
	for block in fresh: for h in fresh[block].get("houses", {}): await _house(block, h, fresh[block].houses[h])
	await _roofs(fresh)
	await _hop()
	await _outside_ladders()
	await _light()
	await _cloth()

func _at(n: String) -> void:
	main.enter_at(n)
	main.snap_cam()
	await t.f(30)
	await t.until(func(): return not a.stream.busy(), 6.0)

func _house(block: String, id: String, f: Dictionary) -> void:
	var h: Dictionary = town.houses[block + "/" + id]
	p.place(h.doors[0] - Vector2(0, 2))
	main.snap_cam()
	await t.f(30)
	await t.until(func(): return not a.stream.busy(), 6.0)
	var o: Vector2 = a.book.blocks[int(h.spec.block)].rect.position
	for part in ["body", "room", "front"]:
		var s: Sprite2D = h[part]
		t.ok(s != null and str(s.get_meta("path")).begins_with("res://art/newlook/") and s.position == o + a.v(f.at), "%s 的 %s 不是新图，或者没摆在 %s" % [h.spec.name, part, f.at])
	for w in a.stream.wides:
		var n: String = w.path.get_file().get_basename()
		if str(w.path).contains("/新/"): continue          # 照新房子重画的，留着
		t.ok(not (n.ends_with("_墙_" + id) or n.begins_with("屋里_%s_" % id) or n.ends_with("_沉_" + id) or n.ends_with("_影_" + id) or id == "pu" and n == "通铺_墙" or id == "che" and n == "车马店_墙"), "%s 换了新图，贴着旧墙画的 %s 还在" % [h.spec.name, n])

## 靠在墙外头的梯子，人在屋里抓不到：楼上楼下都试。瓦匠家的长梯进屋跟着前墙淡掉；出了屋照样能爬
func _outside_ladders() -> void:
	var n := 0
	for l in a.ladders:
		if l.house != "" or not main.allowed(l.requires if l.kind == "ladder" else ("lift" if l.requires.is_empty() else l.requires)): continue
		for id in town.houses:
			if town.real(id) != id: continue
			var h: Dictionary = town.houses[id]
			var there := false
			for y in range(int(l.top.y) + 20, int(l.bottom.y) + 1, 20):
				var q := Vector2(a.ladder_x(l, y), y)
				if not town.in_rooms(h, q): continue
				n += 1
				if not there:                        # 那一块开着才算得出在不在屋里
					there = true
					p.place(h.doors[0] - Vector2(0, 2))
					main.snap_cam()
					await t.f(10)
					await t.until(func(): return not a.stream.busy(), 6.0)
				t.ok(not a.ladder_at(q, -1).is_empty(), "%s → %s 在外面也抓不到" % [l.a, l.b])
				town.enter(id)
				for dir in [-1, 1]:
					var got: Dictionary = a.ladder_at(q, dir)
					t.ok(got.is_empty() or got.house != "", "在 %s 里抓得到外头的梯子 %s → %s" % [h.spec.name, l.a, l.b])
				town.leave(id)
	t.ok(n >= 3, "只试了 %d 处，瓦匠家的长梯没试到" % n)
	await _at("sand_huaishu/瓦匠家门口")
	var long: Dictionary = town.props.filter(func(q): return str(q.spec.id) == "瓦匠家靠墙的长梯")[0]
	t.ok(long.node != null and long.node.visible, "人在街上，看不见瓦匠家的长梯")
	town.enter("sand_huaishu/yan")
	await t.f(60)
	t.ok(long.node != null and not long.node.visible, "进了瓦匠家，墙外的长梯没淡掉")
	town.leave("sand_huaishu/yan")
	await t.f(60)
	t.ok(long.node.visible and long.node.modulate.a == 1.0, "出了瓦匠家，长梯没回来")

## 新加的、挪过的屋顶走线，每隔 6 像素看一眼，脚下 3 像素里要有画
func _roofs(fresh: Dictionary) -> void:
	var n := 0
	for block in fresh:
		var o := Vector2.ZERO
		for b in a.book.blocks: if b.id == block: o = b.rect.position
		for g in fresh[block].get("paths", []):
			if g.kind != "platform": continue
			var pts: Array = g.points.map(func(q): return o + a.v(q))
			p.place(pts[0] - Vector2(-4, 2))
			main.snap_cam()
			await t.f(20)
			await t.until(func(): return not a.stream.busy(), 6.0)
			for x in range(int(pts[0].x) + 2, int(pts[-1].x) - 2, 6):
				var y := 0.0
				for i in pts.size() - 1: if x >= pts[i].x and x <= pts[i + 1].x: y = lerpf(pts[i].y, pts[i + 1].y, (x - pts[i].x) / (pts[i + 1].x - pts[i].x))
				n += 1
				t.ok(_solid(Vector2i(x, roundi(y))), "%s→%s 在 %d 脚下没有画" % [g.a, g.b, x - o.x])
	t.ok(n > 60, "只看了 %d 处屋顶" % n)

func _solid(q: Vector2i) -> bool:
	for d in range(0, 4):
		for h in town.houses.values():
			if h.body and _hit(town._rgba(h.body), q + Vector2i(0, d) - Vector2i(h.body.position)): return true
		for s in a.stream.solid(Rect2(q, Vector2(2, 6))): if _hit(town._rgba(s.node, s.path), q + Vector2i(0, d) - Vector2i(s.at)): return true
		for w in a.stream.wides: if w.node and w.ratio.x == 1.0 and _hit(town._rgba(w.node, w.path), q + Vector2i(0, d) - Vector2i(w.node.position)): return true
	return false

func _hit(im: Image, q: Vector2i) -> bool:
	return Rect2i(Vector2i.ZERO, im.get_size()).has_point(q) and im.get_pixelv(q).a > 0.5

## 街西头的矮墙 → 缸婆家 → 横杆 → 面铺 → 瓦坯垛 → 槐树粗枝 → 大台阶 → 拉坯铺 → 屋顶梯脚 → 瓦匠家的圆拱 → 竹架
func _hop() -> void:
	var at := "矮墙右"
	await _at(at)
	for n in ["缸婆檐左", "缸婆檐右", "横板左", "面铺檐左", "面铺檐右", "瓦坯垛左", "瓦坯垛右", "树枝左", "树枝右", "大台阶中段", "拉坯铺顶左", "屋顶梯脚", "瓦匠檐左", "瓦匠脊", "瓦匠梯顶", "竹架左"]:
		var from := _full(at)
		var to := _full(n)
		var m: Array = a.book.moves.filter(func(q): return q.a == from and q.b == to)
		if not m.is_empty(): t.ok(await main._travel_move(m[0]), "从 %s 到不了 %s，人在 %s" % [at, n, (p.position - home).round()])
		else:
			await main._walk_to(a.v(a.nodes[to]), "")
			t.ok(p.is_on_floor() and p.feet().distance_to(a.v(a.nodes[to])) <= 9.0, "从 %s 走不到 %s，人在 %s" % [at, n, (p.position - home).round()])
		at = n

func _full(n: String) -> String:
	return str(a.book.home) + "/" + n

func _light() -> void:
	await _at("面铺门口")
	var mian: Dictionary = town.houses["sand_huaishu/mian"]
	t.ok(mian.leak != null and mian.mended != null and mian.leak.visible and not mian.mended.visible, "没补瓦，光该漏下来")
	var got := {}
	for n in ["面铺门口", "缸婆家门口", "拉坯铺门口"]:
		await _at(n)
		for q in town.props:
			if q.lit == null: continue
			got[str(q.spec.id).get_file()] = true
			t.ok(q.lit.visible and q.lit.position == q.node.position and q.lit.get_index() > q.node.get_index(), "%s 在原位，光该盖在上面" % q.spec.id)
			t.ok(not str(q.node.get_meta("path")).ends_with("_光.png") and town._image(q).get_size() == town._rgba(q.node).get_used_rect().size, "变成 %s 会带着光" % q.spec.id)
	t.ok(got.size() == 13, "照着光的小物件该有 13 件，有 %s" % [got.keys()])
	await _at("面铺门口")
	var desk: Dictionary = town.props[town._index["sand_huaishu/小职员的桌子"]]
	var jar: Dictionary = town.props[town._index["sand_huaishu/面缸"]]
	town.patch("sand_huaishu/mian", true)
	t.ok(not mian.leak.visible and mian.mended.visible and not desk.lit.visible and jar.lit.visible, "补上瓦：漏光和桌上的光该没，面缸照的是灶火该还在")
	town.patch("sand_huaishu/mian", false)
	t.ok(mian.leak.visible and not mian.mended.visible and desk.lit.visible, "瓦又破了，光该回来")
	town.shove(jar.spec.id, jar.born + Vector2(8, 0))
	t.ok(not jar.lit.visible, "面缸推开了，身上还带着光")
	town.shove(jar.spec.id, jar.born)
	t.ok(jar.lit.visible, "面缸推回原位，光该回来")
	# 走远再回来，光还对
	town.patch("sand_huaishu/mian", true)
	await _at("sand_zhenxi/飞船")
	await _at("面铺门口")
	desk = town.props[town._index["sand_huaishu/小职员的桌子"]]
	t.ok(desk.lit != null and not desk.lit.visible and mian.leak != null and not mian.leak.visible, "补好的瓦，走远再回来又破了")
	town.patch("sand_huaishu/mian", false)

## 晒场的染布：七匹都在，各晃各的，绳和杆不动。上街墙根那几件进屋跟着淡
func _cloth() -> void:
	p.place(home + Vector2(1170, 2))
	main.snap_cam()
	await t.f(30)
	await t.until(func(): return not a.stream.busy(), 6.0)
	var all: Array = a.stream.wides.filter(func(w): return str(w.path).get_file().begins_with("染布") and not str(w.path).contains("/前/"))      # 前景里也有一匹
	t.ok(all.size() == 7, "染布该有 7 匹，有 %d 匹" % all.size())
	t.ok(a.stream.wides.any(func(w): return str(w.path).ends_with("白布的绳和杆.png") and w.node and w.node.visible), "白布的绳和杆没画")
	var seen := {}
	for i in 120:
		for w in all: if w.node: seen.get_or_add(w.path, {})[w.node.frame] = true
		await t.f(1)
	for w in all: t.ok(seen.get(w.path, {}).keys().size() == 5 and w.node.visible, "%s 两秒里放了 %s，该来回放 5 格" % [w.path.get_file(), seen.get(w.path, {}).keys()])
	for q in [["粮水铺门口", "sand_huaishu/liang", "粮仓_墙_liang"], ["驼叔家门口", "sand_huaishu/tuo", "粮仓_墙_tuo"], ["赶鸟人家门口", "sand_huaishu/shu", "鸽子房_墙_shu"]]:
		await _at(q[0])
		var bit: Dictionary = a.stream.wides.filter(func(w): return str(w.path).get_file() == q[2] + ".png")[0]
		t.ok(bit.node and bit.node.visible and bit.node.modulate.a == 1.0, "%s 没画出来" % q[2])
		p.sim = {"up": true}
		await t.f(3)
		p.sim = {}
		t.ok(await t.until(func(): return town.houses[q[1]].open >= 1.0, 3.0), "%s 进不去" % q[0])
		t.ok(not bit.node.visible, "进了%s，墙根那几件还挡在前面" % town.houses[q[1]].spec.name)
		town.leave(q[1])
		await t.f(60)
