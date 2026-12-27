extends Node
## 太阳光的自测：Godot --headless --path . --script res://planets/test/lighting.gd -- --suntest。不开窗口，画面好不好看它不管。
##   十个地方都走一遍：挂没挂上、影子图和眼睛看到的对不对得上、长短影子换得顺不顺、推东西、跳、换段不跳、来回几十趟节点不增长、每帧花多久。

var main: Node
var sun: Node
var checks := 0
var fails := 0

func _ready() -> void:
	main = get_parent()
	sun = main.sun
	main.walker.sim_on = true
	run()

func check(ok: bool, what: String) -> void:
	checks += 1
	if ok: return
	fails += 1
	if fails < 25: print("FAIL ", what)

func frames(n: int) -> void:
	for i in n: await get_tree().physics_frame

func count(n: Node) -> int:
	var c := 1
	for q in n.get_children(): c += count(q)
	return c

func run() -> void:
	await frames(5)
	# 挂上了没有
	check(main.walker.look._spr.material != null, "章鱼没有材质")
	for f in main.folk: check(f.look._spr.material is ShaderMaterial, "%s 没有材质" % f.look.who)
	check(main.crowd.material is ShaderMaterial, "路人没有材质")
	for t in main.things: check(t.material is ShaderMaterial, "小东西没有材质")
	check(sun._mats.size() < 12, "材质太多：%d 份" % sun._mats.size())
	check(sun.bodies.size() == 21, "投影子的有 %d 个，应该 21" % sun.bodies.size())
	# 影子图
	main.go("镇西开阔地")
	await frames(3)
	check(sun.shade_at(Vector2(-1508, 380)) < 0.2, "空地上是暗的 %.2f" % sun.shade_at(Vector2(-1508, 380)))
	check(sun.shade_at(Vector2(-1415, 380)) > 0.4, "树干后面不暗 %.2f" % sun.shade_at(Vector2(-1415, 380)))
	check(sun._long_at(Vector2(-1500, 405)) == 1.0, "开阔地的影子不是长的")
	main.go("下街")
	await frames(3)
	check(is_equal_approx(snappedf(sun.shade_at(Vector2(100, 380)), 0.1), 0.5), "下街墙根底下不暗")
	check(sun.shade_at(Vector2(196, 380)) < 0.2, "下街漏光的地方是暗的 %.2f" % sun.shade_at(Vector2(196, 380)))
	check(sun._long_at(Vector2(196, 401)) == 0.0, "下街的影子是长的")
	# 赶集路：地是起伏的，沙尘贴着走；车顶、门板、沟底是短影子，出了边慢慢换
	main.go("赶集路")
	await frames(3)
	for q in [[4120, 410, 1.0], [4440, 396, 1.0], [4300, 370, 0.0], [4680, 412, 0.0], [4640, 447, 0.0], [5040, 358, 0.0], [5150, 401, 1.0], [5240, 408, 0.0]]:
		main.walker.at.x = q[0]
		main._cam_f = q[0] - 240.0
		main._move_camera(0.0)
		sun._near()
		check(absf(sun._long_at(Vector2(q[0], q[1])) - q[2]) < 0.1, "赶集路 (%d, %d) 的长影子有 %.2f 成，应该 %.0f" % [q[0], q[1], sun._long_at(Vector2(q[0], q[1])), q[2]])
	main.go("赶集路")
	await frames(3)
	var jump := 0.0
	for x in range(4040, 5300): jump = maxf(jump, absf(sun._long_at(Vector2(x + 1, 405)) - sun._long_at(Vector2(x, 405))))
	check(jump < 0.1, "长短影子换的时候一下跳了 %.2f" % jump)
	check(sun._line.size() == 10 and Array(sun._line).any(func(v): return absf(v.x - 4460) < 1 and absf(v.y - 396.0) < 1.0), "沙尘没贴着赶集路的地")
	check(not sun.book["块"].sand_lan_dong["框"][0] < 5240, "拦头的草垛还在旧位置")
	main.go("旧土洞")
	await frames(3)
	check(sun.in_beam(Vector2(3183, 616)), "光柱落地的地方不亮")
	check(not sun.in_beam(Vector2(3000, 616)), "洞里暗的地方说是光柱")
	check(sun._on.sand_tukeng.beams.size() == 1, "洞里没有光柱")
	# 每个地方：她站的那儿该晒到的晒到，该背阴的背阴
	for q in [["镇西开阔地", -1800, 0.0, 0.2], ["镇西开阔地", -1650, 0.5, 1.0], ["河沟", -240, 0.35, 0.65], ["下街", 700, 0.35, 0.65], ["旧水道", 1100, 0.85, 1.0], ["旧水道", -60, 0.2, 0.5], ["断撑木", 1662, 0.2, 0.5], ["断撑木", 1880, 0.8, 1.0], ["老窑", 2352, 0.15, 0.5], ["碎瓦坡", 2880, 0.0, 0.1], ["碎瓦坡", 2200, 0.35, 0.65], ["土坑", 3480, 0.35, 0.65], ["瓜地", 3860, 0.0, 0.1], ["赶集路", 4440, 0.0, 0.1], ["赶集路", 4250, 0.3, 1.0], ["赶集路", 4680, 0.0, 0.3], ["沟底", 4640, 0.35, 0.85], ["赶集路", 5045, 0.3, 1.0]]:
		main.go(q[0])
		main.walker.at.x = q[1]
		main._cam_f = q[1] - 240.0
		main._move_camera(0.0)
		main._blocks()
		await frames(2)
		var d: float = sun.shade_at(Vector2(q[1], main.floor_at(q[1]) - 22))
		check(d >= q[2] and d <= q[3], "%s x %d 的暗度是 %.2f，应该在 %.2f～%.2f" % [q[0], q[1], d, q[2], q[3]])
	for q in [[870, "旧水道"], [1366, "旧水道"], [2072, "老窑"], [3178, "旧土洞"]]:
		main.go(q[1])
		await frames(2)
		check(range(-30, 31).any(func(i): return sun.in_beam(Vector2(q[0] + i, main.floor_at(q[0]) - 14))), "x %d 的光柱没落到地上" % q[0])
	# 暗渠上层：沙地上长影子，井筒通天，塌井的坑背阴；路上哪儿沙尘都贴着地
	for q in [["渠上", 200, 0.0, 0.1], ["渠上", 1500, 0.0, 0.1], ["渠上", 1965, 0.3, 1.0], ["渠上", 3160, 0.2, 1.0], ["渠上", 4300, 0.0, 0.1], ["渠上", 4740, 0.35, 0.7]]:
		main.go(q[0])
		main.walker.at.x = q[1] + 640.0
		main._cam_f = q[1] + 400.0
		main._move_camera(0.0)
		main._blocks()
		await frames(2)
		var y: float = main.floor_at(q[1] + 640.0)
		var d: float = sun.shade_at(Vector2(q[1] + 640.0, y - 22))
		check(d >= q[2] and d <= q[3], "暗渠地上 x %d 的暗度是 %.2f，应该在 %.2f～%.2f" % [q[1], d, q[2], q[3]])
		check(sun._long_at(Vector2(q[1] + 640.0, y)) == 1.0, "暗渠地上 x %d 的影子不是长的" % q[1])
	for x in range(640, 5200, 40):
		var some: PackedVector2Array = sun._some(PackedVector2Array(sun.book["处"][0]["脚"].map(sun._v)), x)
		check(some[0].x <= maxf(x, 664) and some[-1].x >= minf(x + 480, 5416), "暗渠地上 镜头 %d 的沙尘接不上地" % x)
	main.go("渠上")
	main._cam_f = 4300.0
	main._move_camera(0.0)
	main._blocks()
	await frames(2)
	check(sun._long_at(Vector2(4540, -1454)) == 0.0, "塌井里的影子是长的")
	check(sun.shade_at(Vector2(1540, -1480)) < 0.9, "通天的井筒里是黑的")
	# 暗渠下层：六口井各不一样，梯子不亮，绿光跟着水闸走
	for q in [["暗渠", 900, 800, true], ["暗渠", 1190, 820, true], ["暗渠", 1816, 800, true], ["旧渠", 1810, 640, true], ["暗渠", 2300, 800, true], ["暗渠", 2862, 780, true], ["暗渠", 2800, 780, false], ["暗渠", 3390, 760, true], ["暗渠", 4240, 740, true], ["暗渠", 600, 820, false], ["暗渠", 180, 800, false]]:
		main.go(q[0])
		main.walker.at = Vector2(q[1] + 640.0, main.floor_at(q[1] + 640.0))
		main._cam_f = q[1] + 400.0
		main._move_camera(0.0)
		main._blocks()
		await frames(2)
		var lit: bool = range(-14, 15).any(func(i): return sun.in_beam(Vector2(q[1] + 640 + i, q[2] - 1960))) if q[3] else sun.in_beam(Vector2(q[1] + 640, q[2] - 1960))
		check(lit == q[3], "暗渠 x %d：%s" % [q[1], "该有光柱，没有" if q[3] else "不该有光柱，有"])
	check(sun.shade_at(Vector2(1240, -1140)) > 0.6 and sun.shade_at(Vector2(1346, -1171)) < 0.45, "暗渠里灯边上不比别处亮")
	main.walker.at.x = 5300.0
	main._cam_f = 5060.0
	main._move_camera(0.0)
	main._blocks()
	await frames(2)
	var green: Array = sun._on.sand_qu_x4.beams.filter(func(n): return n.get_meta("switch", "") == "水闸")
	check(green.size() == 1 and float(green[0].material.get_shader_parameter("power")) == 0.0, "水闸没开绿光就亮了")
	main._gate = 1.0
	await frames(90)
	check(float(green[0].material.get_shader_parameter("power")) == 1.0, "水闸开了绿光没亮")
	main._gate = 0.0
	await frames(90)
	# 水里的倒影：站在渠边有，在旧渠上没有
	for q in [["暗渠", 2040.0, 1], ["旧渠", 2450.0, 0]]:
		main.go(q[0])
		main.walker.at.x = q[1]
		main._cam_f = q[1] - 240.0
		main._move_camera(0.0)
		main._blocks()
		await frames(2)
		sun.rec = []
		sun._shadows(main.cam)
		var dips: Array = sun._wet().map(func(w): return w.dips.values()).reduce(func(a, b): return a + b, []).map(func(d): return d.get_canvas_item())
		check(mini(sun.rec.filter(func(r): return r[0] in dips and r[1] == main.walker.look._spr.texture).size(), 1) == q[2], "%s 水里的倒影不对" % q[0])
		sun.rec = null
	# 屋子：傍晚窗子亮，进屋跟着前墙淡，屋里的人不投长影子
	main.go("下街")
	await frames(3)
	var win: ColorRect = sun._walls[main._wall]
	check(not win.visible, "晌午窗子就亮了")
	sun.set_part("evening", true)
	await frames(2)
	check(win.visible and float(win.material.get_shader_parameter("evening")) == 1.0, "傍晚窗子没亮")
	main.walker.at.x = 370.0
	main._in = true
	await frames(30)
	check(not win.visible, "前墙淡掉了，窗光还在")
	check(main.walker.look._spr.material.get_shader_parameter("indoor") == 1.0, "进了屋，身上还是外面的光")
	check(sun._my_room == 1.0, "屋里还有沙尘")
	main._in = false
	await frames(30)
	check(win.visible and main.walker.look._spr.material.get_shader_parameter("indoor") == 0.0, "出了屋没换回来")
	check(main.cook.look._spr.material.get_shader_parameter("indoor") == 1.0, "铺子里的人不是屋里的光")
	sun.set_part("noon", true)
	# 没填光的块：那里没有影子，走近慢慢淡；清掉就回来
	main.go("镇西开阔地")
	await frames(3)
	var feet: Vector2 = main.walker.at
	var shown := func() -> int:
		sun._near()
		sun.rec = []
		sun._shadows(main.cam)
		var n: int = sun.rec.filter(func(r): return r[1] == main.walker.look._spr.texture).size()
		sun.rec = null
		return n
	check(shown.call() > 0, "开阔地上没有长影子")
	sun.bare.append(Rect2(feet.x - 30.0, feet.y - 200.0, 400.0, 400.0))
	check(sun.cover_at(feet) == 0.0 and shown.call() == 0, "没填光的块里还有影子")
	check(absf(sun.cover_at(feet - Vector2(60, 0)) - 0.5) < 0.01 and sun.cover_at(feet - Vector2(91, 0)) == 1.0, "交界 60 像素没有慢慢换")
	sun.bare.clear()
	check(shown.call() > 0, "填好了影子没回来")
	# 太阳的位置和背景的天对得上：画着的圆心在图里 (331, 92 + 104)
	for p in main.PLACES:
		main.go(p)
		await frames(2)
		var s: Vector2 = sun.sun_on_screen(main.cam)
		for n in ["天", "天_东"]: if main.sky.pics[n].visible: check((main.sky.pics[n].position - main.home - main.cam + Vector2(331, (92 if n == "天" else 88) + 104)).distance_to(s) < 1.01, "%s 太阳和天错开了" % p)
	# 走过去、跳、推；每帧花多久
	for p in main.PLACES:
		main.go(p)
		var us: Array = []
		var most := 0
		var push0: Array = main.things.map(func(t): return t.position.x)
		var high := false
		for i in 700:
			var w: Dictionary = main.walker.sim
			w.right = i % 600 < 330
			w.left = not w.right
			w.jump = i % 97 < 12
			w.run = i > 500
			await get_tree().process_frame
			us.append(sun.stats.us)
			most = maxi(most, sun.stats.drawn)
			high = high or main.walker.state == "air"
		us.sort()
		print("SUN %s：同屏最多 %d 个，每帧 中位 %d 微秒，95%% %d，最慢 %d" % [p, most, us[us.size() / 2], us[us.size() * 95 / 100], us[-1]])
		check(us[us.size() / 2] < 1000, "%s 每帧超过 1 毫秒" % p)
		check(high, "%s 没跳起来" % p)
		check(range(3).any(func(k): return main.things[k].position.x != push0[k]), "%s 没推动东西" % p)
		main.walker.sim = {}
	# 二十一个全挤在一屏里
	main.go("旧土洞")
	await frames(3)
	check(sun.stats.drawn >= 20, "挤满的一屏只有 %d 个" % sun.stats.drawn)
	var each: Array = []                 # 五十帧一小段连着跑。电脑忙的时候会被别的程序打断，所以看中位和最快的一段
	for i in 60:
		var t0 := Time.get_ticks_usec()
		for k in 50: sun._process(1.0 / 60.0)
		each.append((Time.get_ticks_usec() - t0) / 50.0)
		if i % 6 == 5: await get_tree().process_frame
	each.sort()
	print("SUN 一屏 %d 个连着跑：最快 %d 微秒，中位 %d，最慢的一段 %d" % [sun.stats.drawn, each[0], each[30], each[-1]])
	check(each[30] < 1000.0, "一屏二十来个，每帧超过 1 毫秒")
	# 换段：慢慢变，换到一半又换也不跳
	main.go("镇西开阔地")
	sun.set_part("evening")
	var last: Vector2 = sun.sun_on_screen(main.cam)
	var step := 0.0
	var t := 0
	while sun.turning() and t < 900:
		await get_tree().process_frame
		t += 1
		if t == 200: sun.set_part("noon")
		if t == 320: sun.set_part("evening")
		var v: Vector2 = sun.sun_on_screen(main.cam)
		step = maxf(step, v.distance_to(last))
		last = v
	check(sun.part_now() == "evening" and not sun.turning(), "没换到傍晚")
	check(step < 2.1 and step > 0.0, "换段的时候太阳一下跳了 %.2f 像素" % step)
	check(last == main.sky.sun(main.cam, false, 1.0) and last.y - main.sky.sun(main.cam, false, 0.0).y == roundf(54.0 + main.sky.sink(main.cam, false)), "傍晚太阳不在该在的地方 %s" % last)
	sun.set_part("morning", true)
	check(sun.part_now() == "morning" and float(sun.now["夜"]) < 0.5, "早上的颜色不对")
	# 来回换地方，节点和材质不涨
	main.go("镇西开阔地")
	await frames(5)
	var n0 := count(main)
	var m0: int = sun._mats.size()
	var o0: int = sun._on.size()
	for i in 60:
		main.go(main.PLACES[i % main.PLACES.size()])
		await frames(2)
	main.go("镇西开阔地")
	await frames(5)
	check(count(main) == n0, "节点从 %d 涨到 %d" % [n0, count(main)])
	check(sun._mats.size() == m0 and sun._on.size() == o0, "材质或块没收干净")
	# 人没了，影子跟着没
	main.folk[0].node.queue_free()
	main.folk.remove_at(0)
	await frames(3)
	check(sun.bodies.size() == 20, "人走了还记着")
	print("SELFTEST %s checks=%d fails=%d" % ["PASS" if fails == 0 else "FAIL", checks, fails])
	get_tree().quit(1 if fails else 0)
