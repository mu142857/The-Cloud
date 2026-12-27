extends RefCounted
## 章鱼踩没踩在地上（headless）：--hidetest=ground --newocto --planet=sand，hide_selftest.gd 叫它。看的是真的画出来的那张图（look.img）。
##   碎瓦坡、台阶、屋脊头、街上各站一次：触手贴着地、不插进地里、影子在地面上；跑过碎瓦坡和台阶：每次落脚发的点都在地面上；
##   停下晃、落地沉、站久了摸；太阳、屋里、地窖、树荫颜色不同；变身读的原图颜色没变；草盖在她前面。

const RIG := preload("res://planets/scripts/octo_rig.gd")
const GROUND := preload("res://planets/scripts/ground.gd")
var t                             # hide_selftest.gd
var p
var look
var main

func run(by: Node) -> void:
	t = by
	main = t.main
	p = main.player
	look = p.look
	t.ok(look.has_signal("touched"), "这份测的是新画法，要加 --newocto")
	if not look.has_signal("touched"): return
	for c in [["碎瓦坡朝下", "sand_yaopo/坡顶", 150, 0], ["碎瓦坡朝上", "sand_yaopo/坡顶", 190, -1], ["碎瓦坡下半截", "sand_yaopo/坡顶", 400, 1],
			["台阶", "sand_yaopo/窑口", -60, -1], ["屋脊头", "sand_yaopo/窑棚顶右", -3, 1], ["下街", "sand_huaishu/下街西口", 120, 1]]:
		await _stand(c)
	await _steps()
	await _weight()
	await _air()
	await _lights()
	await _cost()
	await _thread()

func at(node: String, dx: float) -> void:
	p.sim = {}
	var n: String = main.area.key(node)
	main.enter_at(n)
	if dx != 0.0:
		if node.ends_with("窑口"):                        # 台阶和街在这里分岔，指名站到台阶上
			for fp in main.area.floor_paths.size():
				var q: Dictionary = main.area.floor_paths[fp]
				if q.kind == "stairs" and n in [q.a, q.b]:
					var x: float = main.area.nodes[n][0] + dx
					p.place(Vector2(x, main.area.path_y(fp, x, main.area.nodes[n][1]) - 3.0))
		else: p.place(Vector2(p.position.x + dx, main.area.follow(-1, main.area.v(main.area.nodes[n]), dx) - 6.0))
	await t.f(50)

## 图里每一列最低的像素离画出来的地面几像素（负 = 插进地里），悬空的列记 INF
func _gaps() -> Dictionary:
	look._wait_pic()
	var g: PackedFloat32Array = look._look_down()
	var left: bool = p.facing < 0
	var out := {}
	for x in RIG.W:
		var c: int = (RIG.W - 1 - x if left else x) - RIG.FX + look.HALF
		if c < 0 or c >= g.size(): continue
		for y in range(RIG.H - 1, -1, -1):
			if look.img.get_pixel(x, y).a > 0.5:
				out[c - look.HALF] = [g[c] + RIG.FY - y - 1.0 if g[c] != INF else INF, y - RIG.FY]
				break
	return out

func _stand(c: Array) -> void:
	await at(c[1], c[2])
	if c[3] != 0:
		p.sim = {"left" if c[3] < 0 else "right": true}
		await t.f(2)
		p.sim = {}
		await t.f(70)
	var touch := 0
	var sunk := 0.0
	var hang := 0
	var gaps := _gaps()
	for dx in gaps:
		var d: float = gaps[dx][0]
		if d == INF: hang = maxi(hang, gaps[dx][1])
		elif d <= 1.0: touch += 1
		if d != INF: sunk = minf(sunk, d)
	t.ok(p.state == "ground" and touch >= (12 if c[0] in ["台阶", "屋脊头"] else 22), "%s：贴着地的只有 %d 列" % [c[0], touch])
	t.ok(sunk >= -5.0, "%s：插进地里 %d 像素" % [c[0], -sunk])
	if c[0] == "屋脊头": t.ok(hang >= 6, "屋脊头：没有触手搭下来（%d）" % hang)
	var g: PackedFloat32Array = look._look_down()
	var dark := 0
	for x in RIG.W:
		var i: int = (RIG.W - 1 - x if p.facing < 0 else x) - RIG.FX + look.HALF
		if i < 0 or i >= g.size() or g[i] == INF: continue
		var y := int(g[i]) + RIG.FY
		if y < RIG.H and y > 0 and look.shade_img.get_pixel(x, y).a > 0.1:
			dark += 1
			if look.shade_img.get_pixel(x, y - 1).a > 0.0: t.ok(false, "%s：影子飘在地面上头" % c[0])
	t.ok(look._shade.visible and dark >= 14, "%s：影子只有 %d 列" % [c[0], dark])
	var soft := 0
	for y in RIG.H: for x in RIG.W: if not look.img.get_pixel(x, y).a in [0.0, 1.0]: soft += 1
	t.ok(soft == 0, "%s：有 %d 个半透明像素" % [c[0], soft])
	print("GROUND %s：坡 %d 级，贴地 %d 列，最深 %d，搭下去 %d，影子 %d 列" % [c[0], look._tilt, touch, -sunk, hang, dark])

func _steps() -> void:
	for c in [["碎瓦坡", "sand_yaopo/坡顶", 60, {"right": true}], ["台阶", "sand_yaopo/窑口", -30, {"left": true, "up": true}]]:
		await at(c[1], c[2])
		var hits := []
		var on := func(q: Vector2, kind: String, _power: float) -> void: if kind == "step": hits.append(q)
		look.touched.connect(on)
		p.sim = c[3]
		var worst := 0.0
		for i in 80:
			var n := hits.size()
			await t.f(1)
			for q in hits.slice(n):
				var want: float = GROUND.line(main.area, p.feet(), p.stood if p.stood >= 0 else p.on_path, 60)[roundi(q.x) - roundi(p.feet().x) + 60]
				worst = maxf(worst, absf(want - q.y) if want != INF else 0.0)
		look.touched.disconnect(on)
		p.sim = {}
		t.ok(hits.size() >= 10 and worst <= 8.0, "%s：落脚点 %d 个，离地最多 %.1f" % [c[0], hits.size(), worst])
		print("GROUND 跑过%s：落脚 %d 次，点离地面最多 %.1f 像素" % [c[0], hits.size(), worst])

## 停下：settle；站久了：pat 或 feel
func _weight() -> void:
	await at("sand_yaopo/坡顶", 60)
	p.sim = {"right": true}
	await t.f(50)
	p.sim = {}
	var seen := {}
	for i in 90:
		await t.f(1)
		seen[look._anim] = true
	t.ok(seen.has("settle"), "停下来没有晃 %s" % [seen.keys()])
	look._bored = 0.0
	for i in 60:
		await t.f(1)
		seen[look._anim] = true
	t.ok(seen.has("pat") or seen.has("feel"), "站久了没伸触手去摸 %s" % [seen.keys()])

## 跳：影子留在地上、变小变淡；落地压扁再沉一下
func _air() -> void:
	await at("sand_yaopo/坡顶", 150)
	var ground: Array = _ink()
	p.sim = {"jump": true}
	var least := ground
	var seen := {}
	for i in 90:
		await t.f(1)
		seen[look._anim] = true
		if i == 10: p.sim = {}
		if p.state == "air" and look._shade.visible:
			var k := _ink()
			if k[0] < least[0]: least = k
	t.ok(least[0] < ground[0] * 0.6 and least[1] < ground[1], "跳起来影子没变小变淡：地上 %s 空中 %s" % [ground, least])
	t.ok(seen.has("jump_land") and seen.has("land_rest"), "落地没压扁再弹 %s" % [seen.keys()])
	print("GROUND 跳：影子 地上 %s → 最高处 %s（黑的总量，列数）" % [ground, least])

func _ink() -> Array:
	look._wait_pic()
	var sum := 0.0
	var cols := 0
	for x in RIG.W:
		var had := false
		for y in RIG.H:
			var a: float = look.shade_img.get_pixel(x, y).a
			sum += a
			had = had or a > 0.0
		cols += int(had)
	return [snappedf(sum, 0.1), cols]

## 四种光颜色不一样；变身读的原图不受影响
func _lights() -> void:
	look._wait_pic()               # 后台那张画完再借它的数据，不然偶尔撞上
	var tones := {}
	for k in ["sun", "shade", "room", "cellar"]:
		look._light = look.LIGHTS[k].duplicate()
		look._light["floor"] = look._floor
		var c := Vector3.ZERO
		var n := 0
		var im: Image = look._rig.paint(look._light, false)
		for y in range(20, 60): for x in range(40, 90):
			var q := im.get_pixel(x, y)
			if q.a > 0.5:
				c += Vector3(q.r, q.g, q.b)
				n += 1
		tones[k] = c / maxf(n, 1)
	for a in tones: for b in tones: if a < b: t.ok(tones[a].distance_to(tones[b]) > 0.02, "%s 和 %s 看不出差别" % [a, b])
	await at("sand_huaishu/下街西口", 520)
	await t.f(40)
	t.ok(look._place() == "shade", "老槐树底下不算树荫（%s，块里 x %d）" % [look._place(), p.position.x - main.area.nodes[main.area.key("sand_huaishu/下街西口")][0]])
	var own := {}
	for c in RIG.META.data.colors: own[Color8(int(c[0]), int(c[1]), int(c[2])).to_rgba32()] = true
	var ball: Image = look._ball(look._curl()[-1])
	var odd := 0
	for y in ball.get_height(): for x in ball.get_width(): if ball.get_pixel(x, y).a > 0.5 and not own.has(ball.get_pixel(x, y).to_rgba32()): odd += 1
	t.ok(odd == 0, "变身用的那一团沾了环境光：%d 个像素" % odd)
	await at("sand_yaopo/坡顶", 200)
	if ResourceLoader.exists("res://planets/art/areas/sand_yaopo/feet.png"):
		await t.f(60)
		t.ok(look._feet.get_child_count() > 0 and look._feet.z_index > p.z_index, "脚边的草和碎瓦没盖在她前面")
	print("GROUND 光：%s" % [tones])

## 图是后台线程画的，和开着窗口时同一条路：跑、跳、转身、躲一遍，贴图始终是那两张，画出来的和当场另画一遍的一模一样
func _thread() -> void:
	await at("sand_yaopo/坡顶", 60)
	look._done.clear()
	var tex := [look._spr.texture, look._shade.texture]
	var seen := {}
	var swapped := 0
	var wrong := 0
	for c in [[{"right": true}, 60], [{"right": true, "jump": true}, 50], [{"left": true}, 40], [{}, 60], [{"hide": true}, 2], [{}, 90], [{"left": true}, 40], [{}, 40]]:
		p.sim = c[0]
		for i in c[1]:
			await t.f(1)
			if tex != [look._spr.texture, look._shade.texture]: swapped += 1
			if look._pic < 0: continue
			look._wait_pic()
			seen[hash(look.img.get_data())] = true
			var again: Array = look._render(RIG.new(), look._pic_job)
			if again[0].get_data() != look.img.get_data() or again[1].get_data() != look.shade_img.get_data(): wrong += 1
	t.ok(swapped == 0, "贴图被换成新的 %d 次" % swapped)
	t.ok(seen.size() >= 20, "后台画图：换过的图只有 %d 张" % seen.size())
	t.ok(wrong == 0, "后台画的和当场画的不一样：%d 张" % wrong)
	print("GROUND 后台画图：跑、跳、转身、躲、出来，换了 %d 张图，贴图一直是同两张" % seen.size())

## 画一张要多久（只报数，机器忙的时候不算错）
func _cost() -> void:
	var us := []
	p.sim = {"right": true}
	for i in 60:
		look._done.clear()
		look._drawn = 0
		var a := Time.get_ticks_usec()
		look._refresh(0.1, true)
		look._wait_pic()
		us.append(Time.get_ticks_usec() - a)
		await t.f(1)
	p.sim = {}
	us.sort()
	print("GROUND 画一张 中位 %.1f 毫秒，最慢 %.1f 毫秒" % [us[30] / 1000.0, us[-1] / 1000.0])
