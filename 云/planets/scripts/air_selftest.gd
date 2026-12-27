extends Node
## 光和空气的自测：--airtest（放在 -- 后面，要 --planet=sand）。headless 就能跑，画面好不好看它不管。
##   该有材质的都有、四段的数推对了没有、慢慢变不硬切、换到一半又换不跳、连图都不碰、来回跑几十趟节点不增长、每 0.1 秒那一下花多久。

const LAPS := 30

var main: Node
var air: Node
var bad := 0
var _t := 0

## 打出刚做完的这一步用了多久
func lap(what: String) -> void:
	print("AIR %s：%.1f 秒" % [what, (Time.get_ticks_msec() - _t) / 1000.0])
	_t = Time.get_ticks_msec()

func check(ok: bool, what: String) -> void:
	if ok: return
	bad += 1
	print("FAIL ", what)

func frames(n: int) -> void:
	for i in n: await get_tree().process_frame

## 把她放到 home 坐标 x 那里的地上，图等齐
func go(x: float) -> void:
	var w: float = x + main.area.book.home_at.x
	main.player.place(Vector2(w, main.area.floor_y(w, main.area.book.home_at.y + 380.0, 300.0) - 1.0))
	main.snap_cam()
	await frames(3)

func count(n: Node) -> int:
	var c := 1
	for q in n.get_children(): c += count(q)
	return c

## 场景里看得见的图，有没有漏挂材质的
func bare() -> Array:
	var out := []
	for at in [main.area.stream, main.area.town]:
		for n in at.get_children(): if n is Sprite2D and n.material == null: out.append(n.name)
	for l in main.area.layers: if l.material == null: out.append(l.name)
	for p in main.residents + main.patrols: if p.look._spr.material == null: out.append(p.name)
	for s in ["_spr", "_shade", "_fake"]: if main.player.look.get(s) and main.player.look.get(s).material == null: out.append(s)
	return out

## 暗渠：和镇子在同一圈里，自己是一间房，整间算地底下；出来要换回去
func sewer() -> void:
	var rooms: Array = main.area.book.rooms.filter(func(r): return r.name == "暗渠")
	check(rooms.size() == 1, "地图里找不到暗渠那间房")
	if rooms.is_empty(): return
	var r: Rect2 = rooms[0].rect
	var x := r.get_center().x
	var ys: Array = main.area.floors_at(x).filter(func(y): return y > r.position.y and y < r.end.y)
	check(not ys.is_empty(), "暗渠中间没有地面")
	if ys.is_empty(): return
	main.player.place(Vector2(x, ys[0] - 1.0))
	main.snap_cam()
	await frames(20)
	check(main.area.room_at(main.player.feet()).name == "暗渠", "没进到暗渠")
	check(air.home == rooms[0].home and air.home != main.area.book.home_at, "暗渠里还按地面的位置算光：%s" % air.home)
	check(air.under(main.player.feet()) == 1.0, "暗渠里没算成地底下")
	check(bare().is_empty(), "暗渠没挂上材质：%s" % [bare()])
	if air.sun: check(air.sun.home == main.area.book.home_at, "进了暗渠，太阳光把那儿当成槐树下了")
	await go(560.0)
	await frames(10)
	check(air.home == main.area.book.home_at, "从暗渠出来没换回来")

## 太阳光接进游戏的那一半：面铺的窗、屋里、小物件
func sunny() -> void:
	var sun: Node = air.sun
	var town: Node2D = main.area.town
	var id: String = town.houses.keys().filter(func(k): return k.ends_with("/mian"))[0]
	var h: Dictionary = town.houses[id]
	await go(370.0)
	await frames(30)
	check(h.front != null and sun._walls.has(h.front), "面铺的前墙没挂窗光")
	check(h.room != null and h.room.material in sun._rooms.values(), "面铺屋里没用屋里的光")
	check(air._waiting.is_empty(), "还有 %d 件小物件没等到影子图" % air._waiting.size())
	var hung: Array = town.props.filter(func(p): return p.node != null and p.node.material in sun._mats.values())
	check(hung.size() > 3, "小物件只挂上 %d 件" % hung.size())
	# 新接的两条路：长斜板和坑壁梯子身后都是崖，背阴；上到晒场就晒得到
	for q in [[Vector2(1033, 95), 0.35, 0.65, "长斜板半腰"], [Vector2(1200, 10), 0.0, 0.2, "晒场上面"], [Vector2(3559, 600), 0.35, 0.65, "坑壁梯子"], [Vector2(3545, 561), 0.35, 0.65, "黑洞口的土台"], [Vector2(4440, 396), 0.0, 0.2, "赶集路"]]:
		main.player.place(main.area.book.home_at + q[0])
		main.snap_cam()
		await frames(20)
		var d: float = sun.shade_at(q[0] - Vector2(0, 22))
		check(d >= q[1] and d <= q[2], "%s的暗度是 %.2f，应该在 %.2f～%.2f" % [q[3], d, q[1], q[2]])
	var skies: Array = main.area.layers.filter(func(l): return str(l.name).get_slice("_", 0) in ["天", "高台", "尘河", "沙墙", "近沙", "空气"])
	check(skies.size() == 7 and skies.all(func(l): return not l in sun._backs.map(func(q): return q[0])), "天已经有傍晚那张图了，不该再乘颜色")
	await go(370.0)
	await frames(30)
	town.enter(id)
	await frames(60)
	check(main.player.look._spr.material.get_shader_parameter("indoor") == 1.0, "进了面铺，身上还是外面的光")
	await go(560.0)
	await frames(60)
	check(main.player.look._spr.material.get_shader_parameter("indoor") == 0.0, "出了面铺没换回来")
	var many: int = main.residents.size() + main.patrols.size()
	print("AIR 太阳光：挂了 %d 件小物件、%d 面墙、%d 间屋、%d 个投影子的（区域里 %d 个人）、%d 种材质" % [hung.size(), sun._walls.size(), sun._rooms.size(), sun.bodies.size(), many, sun._mats.size()])

## 太阳光按块开：填好的块归它，没填的照平常的画法，交界慢慢换
func edge() -> void:
	var sun: Node = air.sun
	var home: Vector2 = main.area.book.home_at
	# 房子：填好的块里，新画面有前墙的都登记了，烘好的图也在
	for id in main.area.town.houses:
		var h: String = main.area.town.real(id)
		if sun.has_block(h.get_slice("/", 0)) and ResourceLoader.exists("res://planets/art/newlook/areas/%s/houses/%s/前墙.png" % [h.get_slice("/", 0), h.get_slice("/", 1)]):
			check(sun.has_house(h), "%s 换了新图，窗和灯没登记" % h)
	for h in sun.book["屋"]: check(ResourceLoader.exists(sun.house_sheet(h)) and sun._sheets.has(sun._house_key(h)), "%s 的光没烘，或者没导入" % h)
	check(sun.house_sheet("sand_huaishu/gang") != sun.house_sheet("sand_qu_s2/gang"), "两个 gang 用了同一张")
	# 过渡：赶集路走到集市口
	var y := 400.0
	check(sun.cover_at(Vector2(5100, y)) == 1.0 and sun.cover_at(Vector2(5241, y)) == 0.0, "赶集路 %.2f，集市 %.2f" % [sun.cover_at(Vector2(5100, y)), sun.cover_at(Vector2(5241, y))])
	var last := 1.0
	for x in range(5100, 5260):
		var k: float = sun.cover_at(Vector2(x, y))
		check(k <= last and last - k < 0.03, "交界 x=%d 跳了 %.3f" % [x, last - k])
		last = k
	check(sun.cover_at(Vector2(-2000, y)) == 1.0, "镇子西头不该淡")
	for q in [[5080.0, true], [5760.0, false]]:
		await go(q[0])
		await frames(20)
		sun.rec = []
		sun._shadows(sun._cam())
		var many: int = sun.rec.size()
		var mine: int = sun.rec.filter(func(r): return r[1] == main.player.look._spr.texture).size()
		sun.rec = null
		check((mine > 0) == q[1] and (q[1] or many == 0), "x=%d 影子不对：她 %d 个，一共 %d 个" % [q[0], mine, many])
	# 没填的地方乘的颜色和 air.gd 一样；光柱归谁
	var m: ShaderMaterial = main.player.look._spr.material
	check(m.get_shader_parameter("plain_lit") == air.now["亮"] and (m.get_shader_parameter("bare") as PackedVector4Array).size() == 4, "平常的画法没推给她")
	check(air.sun_at(home + Vector2(900, 450)) and not air.sun_at(home + Vector2(6000, 400)), "光柱归谁画，答错了")
	# 每人两张图的：有「_素」的用素的，画好的那张留着换
	var two := 0
	for p in main.residents + main.patrols:
		var l: Node = p.look
		if not l.has_method("bare_sheet") or not ResourceLoader.exists(l.bare_path(l.who)) or not l._spr.material in sun._mats.values(): continue
		two += 1
		check(l._spr.texture == l.bare_sheet() and l._spr.material.get_shader_parameter("has_painted") == true, "%s 有素图没用上，会压暗两遍" % l.who)
	print("AIR 按块开：%d 栋屋，没填 %d 块，两张图的 %d 人" % [sun.book["屋"].size(), sun.bare.size(), two])
	await go(560.0)
	await frames(10)

func run() -> void:
	_t = Time.get_ticks_msec()
	# 不依赖当次启动的帧顺序，模拟主角在第一次绑定区域前询问风力。
	var unbound: Node = air.get_script().new()
	check(unbound.under(Vector2.ZERO) == 0.0, "还没绑定区域时应按地上算")
	unbound.free()
	main.patrol_on = true
	main.people.reset()
	await frames(10)
	check(air.on, "进了砂岩星球，光没有打开")
	var args := OS.get_cmdline_user_args()
	check(("--newlook" in args) == air.spec.has("时段照"), "新旧画面用错了参数")
	check(("--newlook" in args and not "--nosun" in args) == (air.sun != null), "太阳光该开没开，或者不该开开了")
	await go(560.0)
	check(bare().is_empty(), "槐树下没挂上材质：%s" % [bare()])
	var old: bool = not air.spec["图"].is_empty()            # 新画面（--newlook）没有光照图、只有两段
	check(not old or air.lights().size() >= 1, "槐树下没有光照图")
	check(not old or air.shade_at(main.area.book.home_at + Vector2(640, 380)) > 0.5, "树底下不暗")
	if air.sun: check(air.sun.bodies.size() > 3 and air.sun.bodies.any(func(b): return b.spr == main.player.look._spr), "太阳光没挂到人身上：%d 个" % air.sun.bodies.size())
	var raw: Image = main.area.town.houses.values().filter(func(h): return h.body != null)[0].body.texture.get_image()
	var before: int = hash(raw.get_data()) if raw else 0

	if air.sun:
		await sunny()
		await edge()
	lap("进场")
	# 四段：每一段慢慢变过去，中间没有哪一格跳得太多
	var most := 0.0
	var slow: float = air.spec["过渡"]
	var turns: Array = ["afternoon", "evening", "morning", "noon"] if old else ["evening", "noon"]
	for p in turns:
		if p != turns[0]: air.spec["过渡"] = 1.5          # 头一段照真的 7 秒走，后面的快点
		var want_s: float = air.spec["过渡"]
		main.set_part(p)
		var last: Vector3 = air.now["亮"]
		var t := 0
		await frames(2)
		while air.turning() and t < 900:
			await get_tree().process_frame
			t += 1
			if p == turns[0]: most = maxf(most, (air.now["亮"] as Vector3).distance_to(last))
			last = air.now["亮"]
		check(absf(t / 60.0 - want_s) < 0.5, "换到 %s 用了 %.1f 秒" % [p, t / 60.0])
		var want: Array = air.spec["时段"][p]["亮"]
		check((air.now["亮"] as Vector3).is_equal_approx(Vector3(want[0], want[1], want[2])), "%s 的颜色没到位" % p)
		check((air.mats.world.get_shader_parameter("lit") as Vector3).is_equal_approx(air.now["亮"]), "%s 的颜色没推给材质" % p)
		check(bare().is_empty(), "%s 有没挂上材质的：%s" % [p, bare()])
	check(most < 0.02, "换段的时候有一格跳了 %.3f" % most)

	lap("换四段")
	# 换到一半又换
	air.spec["过渡"] = slow
	main.set_part("evening")
	await frames(90)
	main.set_part("morning")
	var last2: Vector3 = air.now["亮"]
	var jump := 0.0
	for i in 700:
		await get_tree().process_frame
		jump = maxf(jump, (air.now["亮"] as Vector3).distance_to(last2))
		last2 = air.now["亮"]
		if not air.turning() and air.part_now() == ("morning" if old else "noon"): break
	check(air.part_now() == ("morning" if old else "noon") and not air.turning(), "换到一半又换，没换到早上")
	check(jump < 0.05, "换到一半又换，跳了 %.3f" % jump)
	main.set_part("noon")
	air.set_part("noon", true)
	await frames(5)

	lap("换到一半又换")
	# 来回跑：窑坡和槐树下之间
	await go(560.0)
	await go(2400.0)
	check(bare().is_empty(), "窑坡没挂上材质：%s" % [bare()])
	check(not old or air.lights().size() >= 1, "窑坡没有光照图")
	var lit := 0
	air.life[0].call_flock()
	for i in 30:
		await get_tree().process_frame
		lit = maxi(lit, air.life[0].drawn)
	await go(560.0)
	var n0 := count(main.area) + count(air)
	var lights0: int = air.lights().size()
	var top := 0
	for i in LAPS:
		await go(2400.0)
		if i % 4 == 0: main.set_part(air.PARTS[(i / 4) % 4])
		top = maxi(top, count(main.area) + count(air))
		await go(560.0)
	main.set_part("noon")
	air.set_part("noon", true)
	await frames(10)
	var n1 := count(main.area) + count(air)
	check(absi(n1 - n0) <= 3, "跑了 %d 趟，节点从 %d 变成 %d" % [LAPS, n0, n1])
	check(air.lights().size() == lights0, "跑了 %d 趟，光照图从 %d 张变成 %d 张" % [LAPS, lights0, air.lights().size()])
	check(bare().is_empty(), "跑完有没挂上材质的：%s" % [bare()])
	var now_: Image = main.area.town.houses.values().filter(func(h): return h.body != null)[0].body.texture.get_image()
	check(now_ == null or hash(now_.get_data()) == before, "房子的图被改了")

	if main.area.stream: await sewer()
	lap("来回跑")
	var us: Array = air.stats.beat_us.duplicate()
	us.sort()
	print("AIR 自己的节点 %d 个，材质 %d 份；跑 %d 趟节点 %d → %d（路上最多 %d）；每 0.1 秒那一下一般 %.2f 毫秒，百分之 99 在 %.2f 毫秒以内；换段一格最多变 %.4f" % [count(air) - 1,
		air.mats.size() + air._far.size(), LAPS, n0, n1, top, us[us.size() / 2] / 1000.0, us[us.size() * 99 / 100] / 1000.0, most])
	print("SELFTEST %s" % ("PASS" if bad == 0 else "FAIL %d" % bad))
	get_tree().quit(0 if bad == 0 else 1)
