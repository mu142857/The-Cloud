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

func run() -> void:
	_t = Time.get_ticks_msec()
	main.patrol_on = true
	main.people.reset()
	await frames(10)
	check(air.on, "进了砂岩星球，光没有打开")
	await go(560.0)
	check(bare().is_empty(), "槐树下没挂上材质：%s" % [bare()])
	check(air.lights().size() >= 1, "槐树下没有光照图")
	check(air.shade_at(main.area.book.home_at + Vector2(640, 380)) > 0.5, "树底下不暗")
	var raw: Image = main.area.town.houses.values().filter(func(h): return h.body != null)[0].body.texture.get_image()
	var before: int = hash(raw.get_data()) if raw else 0

	lap("进场")
	# 四段：每一段慢慢变过去，中间没有哪一格跳得太多
	var most := 0.0
	var slow: float = air.spec["过渡"]
	for p in ["afternoon", "evening", "morning", "noon"]:
		if p != "afternoon": air.spec["过渡"] = 1.5          # 头一段照真的 7 秒走，后面的快点
		var want_s: float = air.spec["过渡"]
		main.set_part(p)
		var last: Vector3 = air.now["亮"]
		var t := 0
		await frames(2)
		while air.turning() and t < 900:
			await get_tree().process_frame
			t += 1
			if p == "afternoon": most = maxf(most, (air.now["亮"] as Vector3).distance_to(last))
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
		if not air.turning() and air.part_now() == "morning": break
	check(air.part_now() == "morning" and not air.turning(), "换到一半又换，没换到早上")
	check(jump < 0.05, "换到一半又换，跳了 %.3f" % jump)
	main.set_part("noon")
	air.set_part("noon", true)
	await frames(5)

	lap("换到一半又换")
	# 来回跑：窑坡和槐树下之间
	await go(560.0)
	await go(2400.0)
	check(bare().is_empty(), "窑坡没挂上材质：%s" % [bare()])
	check(air.lights().size() >= 1, "窑坡没有光照图")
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

	lap("来回跑")
	var us: Array = air.stats.beat_us.duplicate()
	us.sort()
	print("AIR 自己的节点 %d 个，材质 %d 份；跑 %d 趟节点 %d → %d（路上最多 %d）；每 0.1 秒那一下一般 %.2f 毫秒，百分之 99 在 %.2f 毫秒以内；换段一格最多变 %.4f" % [count(air) - 1,
		air.mats.size() + air._far.size(), LAPS, n0, n1, top, us[us.size() / 2] / 1000.0, us[us.size() * 99 / 100] / 1000.0, most])
	print("SELFTEST %s" % ("PASS" if bad == 0 else "FAIL %d" % bad))
	get_tree().quit(0 if bad == 0 else 1)
