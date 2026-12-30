extends RefCounted
## 新画面的暗渠自测：--towntest=zha --newlook --planet=sand
## 地面、水、东头都换了（再往东是凉沟，见 lg_selftest.gd）；远处的天露得出来；换了地方站的人站对了；
## 7 号水闸：关着漏水，开一次 2.4 秒，每一拍板、浪头、水在哪都照位置.json，闸外的水 0.9 秒匀着落 7 像素，盆第 10 拍才动，漂出画面以后回到泉眼；
## 开了就一直开着，走远放掉图、回来还是开的。光、暗、坐盆由 under 加 --newlook 查，这里不重复。

var t: Node
var main: Node
var p: CharacterBody2D
var a: Node2D
var u: Node2D
var s: Node2D

func run(test: Node) -> void:
	t = test
	main = t.main
	p = t.p
	a = main.area
	u = a.unders[0]
	t.ok(main.newlook, "这一份要加 --newlook")
	t.ok(main.save_to == "", "自测不该写真的存档")
	t.ok(u.painted and u.sluice != null, "暗渠没读 sand_qu_new.json")
	s = u.sluice
	for part in ["morning", "noon", "afternoon", "evening"]:          # 淘家窗里那盏灯一天到晚亮着
		main.set_part(part)
		await t.f(2)
		await t.get_tree().process_frame
		t.ok(u.light_at(u.at + Vector2(2151, 790)) > 0.8, "%s 淘家的灯没亮" % part)
	main.set_part("noon")
	await _look()
	await _folk()
	await _open()
	await _after()

func _at(x: float) -> void:
	p.place(Vector2(u.at.x + x, a.floor_y(u.at.x + x, u.at.y + 740.0, 60.0) - 2.0))
	main.snap_cam()
	await t.f(30)
	await t.until(func(): return not a.stream.busy(), 6.0)
	await t.get_tree().process_frame

# ---------------------------------------------------------------- 地面、水、天
func _look() -> void:
	var seen := {}
	for x in range(300, 4760, 240):
		await _at(x)
		for b in a.stream.blocks:
			if not str(b.id).begins_with("sand_qu_") or b.state != a.stream.ON: continue
			for n in b.sprites:
				t.ok(str(n.path).begins_with("res://planets/art/newlook/"), "%s 还是旧图 %s" % [b.id, n.path])
		for w in a.stream.wides:
			if not str(w.path).contains("/新/渠/"): continue
			var view := Rect2(main.cam_pos, main.VIEW)
			var due: bool = view.intersects(Rect2(w.at, w.size)) and a.stream._wide_due(w, main.cam_pos) > 0.0
			if due: seen[w.path] = true
			t.ok(not due or w.node != null and w.node.visible, "镜头在 %d，%s 没画出来" % [x, w.path.get_file()])
	t.ok(seen.size() > 24, "底下一路只看见 %d 张" % seen.size())      # 连波光一共 28 张；光柱归太阳光画，不算
	main.enter_at("sand_qu_s1/上西口")
	main.snap_cam()
	await t.f(30)
	await t.until(func(): return a.stream.back_state == a.stream.ON, 6.0)
	await t.f(4)
	t.ok(a.backdrop.visible, "上头看不到远处的天")

func _folk() -> void:
	for q in a.book.folk:
		main.set_part(q.when[0])
		var o := Vector2.ZERO
		for b in a.book.blocks: if b.id == q.area: o = b.rect.position
		p.place(o + Vector2(float(q.at) + 60.0, float(q.y) - 6.0))
		main.snap_cam()
		await t.f(40)
		await t.until(func(): return not a.stream.busy(), 6.0)
		var near: Array = a.get_children().filter(func(n): return n is Node2D and n.get("spec") is Dictionary and str(n.spec.get("name", "")) == q.name)
		t.ok(near.any(func(n): return absf(n.position.x - o.x - q.at) < 3.0 and absf(n.position.y - o.y - q.y) < 4.0), "%s %s 该站在 %s 的 (%s, %s)，人在 %s" % [q.name, q.when[0], q.area, q.at, q.y, near.map(func(n): return n.position - o)])
	main.set_part("noon")

# ---------------------------------------------------------------- 开闸
func _open() -> void:
	await _at(4700)
	await t.until(func(): return s.nodes.values().all(func(n): return n.texture != null), 6.0)
	for n in s.ORDER: t.ok(s.nodes[n].texture != null, "水闸的 %s 没读进来" % n)
	t.ok(not s.is_open() and s.head() == 7.0 and s.lifted() == 0.0 and s.rise(4700.0) == 0.0, "一上来闸不是关的")
	_only(["闸板", "漏水"], "关着")
	var up0: float = s.nodes["闸板"].position.y
	t.ok(s.pull() and not s.pull(), "摇不动，或者开着的时候还能再摇")
	t.ok(p.frozen, "开闸那一下人该站着看")
	var tub: Dictionary = u.boats[-1]            # 泉眼那只，没人坐，正漂到闸前让闸挡着
	tub.free = true
	tub.x = float(u._far.stop)
	var from: float = tub.x
	var last: float = s.head()
	var seen := {}
	var ticks := 0
	while s.opening() and ticks < 400:
		await t.get_tree().process_frame
		ticks += 1
		var b: int = s.beat()
		if b < 0: break
		seen[b] = true
		var now: float = s._t
		t.ok(is_equal_approx(s.head(), maxf(7.0 * (1.0 - now / 0.9), 0.0)) and s.head() <= last, "第 %.2f 秒闸外的水高 %.2f" % [now, s.head()])
		last = s.head()
		t.ok(s.nodes["闸板"].position.y == up0 - float(s.spec.up[b]), "第 %d 拍闸板提了 %s" % [b, up0 - s.nodes["闸板"].position.y])
		t.ok(s.nodes["浪头"].visible == (b >= 2 and b < 20) and (not s.nodes["浪头"].visible or s.nodes["浪头"].position == a.v(s.spec.crest[b - 2])), "第 %d 拍浪头不对" % b)
		t.ok(s.nodes["涨水"].visible == (b >= 3 and b < 15) and s.nodes["退水"].visible == (b >= 15), "第 %d 拍涨水、退水不对" % b)
		t.ok(not s.nodes["漏水"].visible, "第 %d 拍板缝还在漏" % b)
		t.ok(s._back.visible == (b < 20) and s._fore.visible == (b < 20), "第 %d 拍漏水、泥石、叶子的收尾不对" % b)
		if b < 10: t.ok(tub.x == from, "第 %d 拍盆就动了" % b)
		t.ok(p.frozen == (now < 2.4), "第 %.2f 秒人该%s" % [now, "站着" if now < 2.4 else "能动了"])
		t.ok(s.is_open() == (now >= 2.4), "第 %.2f 秒记没记住开了，不对" % now)
	t.ok(seen.size() == 25, "一共放了 %d 拍，该是 25 拍" % seen.size())
	t.ok(tub.x < from, "浪过去了盆没跟来")

func _after() -> void:
	var tub: Dictionary = u.boats[-1]
	await t.get_tree().process_frame
	t.ok(s.is_open() and not s.opening() and not s.pull() and s.head() == 0.0 and not p.frozen, "开完了状态不对")
	_only(["闸板", "开闸光", "开闸水光"] if not s.by_sun() else ["闸板", "开闸水光"], "开了以后")
	t.ok(s.by_sun() == (main.air != null and main.air.sun != null), "开闸的光归谁画，不对")
	await t.until(func(): return not tub.free, 30.0)
	t.ok(not tub.free and tub.x == tub.home and u.boats.size() == u.spec.tub.berths.size() + 1, "漂走的那只盆没回泉眼")
	main.enter_at("面铺门口")
	main.snap_cam()
	await t.f(60)
	t.ok(s.nodes.values().all(func(n): return n.texture == null), "走远了水闸的图还占着内存")
	await _at(4700)
	await t.until(func(): return s.nodes["闸板"].texture != null, 6.0)
	t.ok(s.is_open() and s.nodes["闸板"].position.y == s.spec.pics["闸板"].at[1] - 92.0, "走远再回来，闸又关上了")
	print("TOWN 水闸：25 拍都对，开了就一直开着")

func _only(names: Array, when: String) -> void:
	for n in s.ORDER: t.ok(s.nodes[n].visible == (n in names), "%s的时候 %s %s" % [when, n, "不该画" if s.nodes[n].visible else "没画"])
	t.ok(not s._back.visible and not s._fore.visible, "%s的时候还画着开闸头一秒的东西" % when)
