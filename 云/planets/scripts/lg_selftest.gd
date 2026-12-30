extends RefCounted
## 凉沟自测：--towntest=lg --newlook --planet=sand
## 图都在、大小对；每个地方镜头不出框、不缺图；四间屋进得去出得来；从黑道钻出来镜头滑过去不跳；没开闸走不过去；
## 变傍晚、走出去、再天亮；摇绞盘两边的水照同一张表落；木盆关着停在闸前、开着一路漂到陶瓦镇；吊篮落进去、坐到底、跳出来、叫过来；来回跑节点不涨。
## 走每条路、每一跳、上下梯子、进屋走一遍另外有六份：--towntest=walk --in=gou 分三段（lg_walk0～2），steps 分两份（lg_steps0～1），room 一份（lg_room）。

var t: Node
var main: Node
var p: CharacterBody2D
var a: Node2D
var u: Node2D
var g: Node

func run(test: Node) -> void:
	t = test
	main = t.main
	p = t.p
	a = main.area
	u = a.unders[0]
	g = a.gou
	t.ok(main.newlook, "这一份要加 --newlook")
	t.ok(main.save_to == "", "自测不该写真的存档")
	t.ok(g != null and u.sluice != null and u.boats[-1].has("rim"), "凉沟没接上")
	if g == null: return
	_pics()
	await _parallax()
	await _places()
	await _rooms()
	await _market_sky()
	await _slide()
	await _shut()
	await _tub_shut()
	await _winch()
	await _tub_open()
	await _basket()
	await _evening()
	await _laps()

func _go(n: String) -> void:
	p.sim = {}
	main.enter_at(n)
	main.snap_cam()
	await t.f(20)
	await t.until(func(): return not a.stream.busy(), 6.0)
	await t.get_tree().process_frame

## 沟坐标
func _me() -> Vector2:
	return p.position - g.at

func _eye() -> Vector2:
	return a.origin - g.at

func _tap(k: String) -> void:
	p.sim = {k: true}
	await t.f(2)
	p.sim = {}

# ---------------------------------------------------------------- 图、地方、屋里
func _pics() -> void:
	for i in g.items:
		t.ok(ResourceLoader.exists(i.path), "没有这张图 %s" % i.path)
		if not i.node is Sprite2D or not ResourceLoader.exists(i.path): continue
		var s: Vector2 = load(i.path).get_size()
		var cells := int(i.get("q", {}).get("cells", i.node.vframes))
		var width: float = 960.0 if i in g._dune else i.size.x
		t.ok(s == Vector2(width, i.size.y * cells), "%s 是 %s，数里写的 %s × %d 格" % [i.path.get_file(), s, i.size, cells])
	for m in [g._masks.open, g._masks.shut, g._out_mask]: t.ok(m.node.material == null and m.node.clip_children == CanvasItem.CLIP_CHILDREN_ONLY, "罩子挂了材质，罩不住")

# 沿菜台梯子走过原来的 y=745 开关，再原路返回。竹槽不能自己滑出视口。
func _parallax() -> void:
	# 长藤跨三张图，从沟口到沟底都要在同一像素接上。
	var vine: Array = []
	for key in ["沟口_10_前景远", "半腰_10_前景远", "沟底_10_前景远"]:
		vine.append(g._front.filter(func(i): return i.q.n == key).front())
	for y in range(0, 2700, 31):
		var cam := Vector2(1000 + y % 310, y)
		var joint: Vector2 = g.place(vine[1], cam)
		t.ok(g.place(vine[0], cam) + Vector2(-1970, 363) == joint and joint + Vector2(0, 1040) == g.place(vine[2], cam), "长藤断在 %s" % cam)
	await _go("sand_lg_kou/菜台二梯口")
	var trough: Dictionary = g._front.filter(func(i): return i.q.n == "半腰_10_竹槽").front()
	var start := _eye()
	var at: Vector2 = trough.node.position - start
	var deepest := start.y
	for key in ["down", "up"]:
		p.sim = {key: true}
		for j in 77:
			await t.f(1)
			var eye := _eye()
			deepest = maxf(deepest, eye.y)
			var error: Vector2 = trough.node.position - eye - at + (eye - start) * 1.25
			t.ok(trough.node.visible and trough.node.modulate.a == 1.0 and error.length() <= 1.0, "竹槽跳位 %s" % eye)
		p.sim = {}
		await t.f(5)
	t.ok(deepest > 745.0 and _eye().y < 745.0, "菜台梯子没有往返跨过原来的切换点")

	await _go("sand_lg_di/空洞口")
	var bank := 0
	for i in g._front:
		if not g.BANK.has(i.q.n): continue
		bank += 1
		var eye := _eye()
		var pos: Vector2 = g.place(i, eye) - eye
		var delta := Vector2(20, -20)
		var moved: Vector2 = g.place(i, eye + delta) - eye - delta
		t.ok(pos.y > 203 and pos.y + i.size.y >= 270, "瀑底石块挡人或露底 %s" % i.q.n)
		t.ok(i.speed.x > 1 and moved == pos - delta * float(i.speed.x), "近岸没有双轴视差 %s" % i.q.n)
	t.ok(bank == 8, "瀑底两道近岸缺图")

func _places() -> void:
	var n := 0
	for k in a.nodes:
		if not str(k).begins_with("sand_lg_") or str(k).ends_with("里") and a.town.houses.values().any(func(h): return h.spec.get("inner", false) and str(k).contains(str(h.spec.get("name", "?")))): continue
		main.enter_at(k)
		main.snap_cam()
		await t.f(3)
		g.late = 0
		a.stream.stats.late = 0
		await t.f(4)
		n += 1
		var room: Dictionary = a.room_at(p.position)
		t.ok(str(room.name).begins_with("凉沟"), "%s 算在了 %s" % [k, room.name])
		t.ok(room.frame.encloses(Rect2(a.origin, main.VIEW)), "%s 镜头 %s 出了框" % [k, _eye()])
		t.ok(g.late == 0 and a.stream.stats.late == 0, "%s 缺图：凉沟 %d 块 %d" % [k, g.late, a.stream.stats.late])
		t.ok(p.position.distance_to(a.v(a.nodes[k])) < 60.0, "%s 站不住，人到了 %s" % [k, _me()])
	print("TOWN 凉沟 %d 个地方都站过" % n)

func _rooms() -> void:
	var lamps: Array = g._lamps.map(func(i): return i.node)      # 傍晚才亮的灯和屋里，现在是晌午
	for id in a.town.houses:
		if not str(id).begins_with("sand_lg_"): continue
		var h: Dictionary = a.town.houses[id]
		p.place(h.doors[0] - Vector2(0, 2))
		main.snap_cam()
		await t.f(30)
		for w in h.inner: t.ok(not w.visible, "人在外面，%s 屋里的东西露在外头" % id)
		await _tap("up")
		t.ok(await t.until(func(): return h.open >= 1.0, 3.0), "%s 进不去" % id)
		await t.f(20)
		for w in h.inner: t.ok(w.visible != (w in lamps or w.name == "点着的灯"), "进了 %s，屋里的 %s %s" % [id, w.name, "没出来" if not w.visible else "晌午就亮了"])
		t.ok(g._cover == 0.0 and g._front.all(func(i): return not i.node.visible), "进了 %s，前景还挡着" % id)
		await t.f(20)
		await _tap("down")
		t.ok(await t.until(func(): return h.open <= 0.0, 3.0), "%s 出不来" % id)

# ---------------------------------------------------------------- 黑道口
func _market_sky() -> void:
	for spot in ["sand_ji_s2/糖铺门口", "sand_ji_s3/鼓楼踏脚"]:
		await _go(spot)
		var sky: Sprite2D = a.backdrop.sky.pics["天"]
		var cloud: Sprite2D = a.backdrop.sky.pics["尘河"]
		var view := Rect2(a.origin, main.VIEW)
		t.ok(sky.visible and (sky.transform * sky.get_rect()).encloses(view), "%s 天底图露边" % spot)
		t.ok(cloud.position.x + cloud.offset.x == a.origin.x, "%s 吊篮带着云挪了" % spot)
	await _go("sand_lg_an/上洞口")
	t.ok(g._curtain[1].node.offset.x - g._curtain[0].node.offset.x >= 36, "门帘没分开")
	await _go("sand_lg_di/泉眼")
	await t.f(12)
	t.ok(g._curtain.all(func(i): return i.node.offset.x == 0.0), "离开后门帘没归位")

func _slide() -> void:
	p.sim = {}
	p.place(g.at + Vector2(840, 1896))
	main.snap_cam()
	await t.f(20)
	t.ok(g.out == 0.0 and g._eyes[0].visible and _eye().x <= 520.5, "黑道里看见图外头了，镜头在 %s" % _eye())
	for key in ["right", "left"]:
		g.late = 0
		var fast := 0.0
		var back := 0.0
		var secs := 0.0
		var last := _eye()
		var was: float = g._t
		p.sim = {key: true}
		for i in 60 * 6:
			await t.get_tree().process_frame
			var dt: float = g._t - was
			was = g._t
			var move: float = _eye().x - last.x
			last = _eye()
			if dt <= 0.0: continue
			fast = maxf(fast, (absf(move) - 1.0) / maxf(dt, 1.0 / 60.0))
			back = maxf(back, -move if key == "right" else move)
			if g.out > 0.0 and g.out < 1.0: secs += dt
			if _me().x > 1200.0 and key == "right" or _me().x < 760.0 and key == "left": break
		p.sim = {}
		t.ok(fast < 1000.0 and back <= 1.0, "往%s钻，镜头一秒最快挪 %.0f，往回退过 %.0f" % [key, fast, back])
		t.ok(absf(secs - 0.9) < 0.12, "往%s钻，眼睛习惯了 %.2f 秒" % [key, secs])
		t.ok(g.late == 0, "往%s钻，缺图 %d 次" % [key, g.late])
		await t.f(40)
		if key == "right": t.ok(g.out == 1.0 and _eye().x >= 999.0 and not g._eyes[0].visible, "出来了镜头还在 %s" % _eye())
		else: t.ok(g.out == 0.0 and _eye().x <= 520.5, "退回去了镜头在 %s" % _eye())
	# 站在尖上不动：往下看一眼；一走就回来
	await _go("sand_lg_yao/出口台尖")
	await t.f(110)
	var y0: float = a.cam_at(p.position, main.FOOT_X, main.VIEW).y - g.at.y
	t.ok(absf(_eye().y - y0 - float(g.spec.peek.down)) <= 2.0, "站在出口台尖上，镜头往下挪了 %.0f" % (_eye().y - y0))
	p.sim = {"left": true}
	await t.f(70)
	p.sim = {}
	t.ok(g.peek == 0.0, "走开了镜头还低着")

# ---------------------------------------------------------------- 闸关着
func _shut() -> void:
	for q in [["sand_qu_x4/下东口", "right", 1.0], ["sand_lg_an/闸口", "left", -1.0]]:
		await _go(q[0])
		var x0: float = a.v(a.nodes[a.key(q[0])]).x
		p.sim = {q[1]: true, "run": true}
		await t.f(90)
		p.sim = {}
		t.ok((p.position.x - x0) * q[2] < 14.0, "闸没开，从%s走过去了 %.0f" % [q[0], p.position.x - x0])
	t.ok(not g.low() and g.sunk() == 0, "闸没开，沟里的水已经低了")

func _sit(what: String) -> bool:
	var b: Dictionary = u.boats[-1]
	b.free = false
	b.x = b.home
	b.v = 0.0
	b.w = 0.0
	p.sim = {}
	var x: float = u.at.x + b.home
	p.place(Vector2(x, a.floor_y(x, u.at.y + 730.0, 60.0) - 2.0))
	main.snap_cam()
	await t.f(30)
	t.ok(main.hint_text().contains(main.word("hint_tub")), "%s，泉眼的盆边没提示" % what)
	await _tap("up")
	await t.f(40)
	t.ok(u.riding(), "%s，泉眼的盆坐不上去" % what)
	return u.riding()

## 一路漂。返回 [停在哪, 一帧跳过几次, 缺图几次]
func _drift(secs: float) -> Array:
	g.late = 0
	a.stream.stats.late = 0
	var jumpy := 0
	var last := p.position
	for i in int(secs * 60):
		await t.f(1)
		if a.stream.busy(): OS.delay_msec(4)
		if not u.riding(): break
		if (p.position - last).length() > 9.0: jumpy += 1
		last = p.position
	await t.f(50)
	return [p.position.x - u.at.x, jumpy, g.late + a.stream.stats.late]

func _tub_shut() -> void:
	if not await _sit("闸关着"): return
	var got: Array = await _drift(25.0)
	t.ok(not u.riding() and p.state == "ground" and absf(got[0] - float(u._far.stop)) < 70.0, "闸关着，盆漂到 %.0f 才放人下来，该在 %s" % [got[0], u._far.stop])
	t.ok(got[1] == 0 and got[2] == 0, "闸关着漂，跳了 %d 下，缺图 %d 次" % [got[1], got[2]])

func _tub_open() -> void:
	if not await _sit("闸开了"): return
	var got: Array = await _drift(60.0)
	t.ok(not u.riding() and p.state == "ground" and absf(got[0] - float(u.spec.tub.path[-1][0])) < 60.0, "闸开了，盆停在 %.0f，没漂到陶瓦镇底下" % got[0])
	t.ok(got[1] == 0 and got[2] == 0, "从泉眼漂到头，跳了 %d 下，缺图 %d 次" % [got[1], got[2]])

# ---------------------------------------------------------------- 绞盘
func _winch() -> void:
	await _go("sand_lg_an/绞盘")
	var act: Dictionary = a.action_near(p.position)
	t.ok(act.get("run", "") == "sluice", "绞盘跟前没有可按的")
	main._update_prompt()
	t.ok(main.prompt.text.contains(main.word("摇绞盘")), "绞盘的提示写的是 %s" % main.prompt.text)
	var tub: Dictionary = u.boats[-1]            # 盆正漂到闸前：浪过去了要跟进来
	tub.free = true
	tub.x = float(u._far.stop)
	t.ok(a.opens.press(act) and p.frozen and not a.opens.press(act), "绞盘摇不动，或者能连着摇")
	var s: Node2D = u.sluice
	var shine: Sprite2D = s.nodes["开闸水光"]
	for water in g._anim:
		if water.q.n in ["水道_水面", "水道_水面_满"]:
			t.ok(shine.z_index > water.node.z_index and shine.z_index < a.chen_z, "水光被水面截断或遮住人")
	var board: Sprite2D = s.nodes["闸板"]
	var seen := {}
	var table: Array = g.spec.water.fall
	while s.opening() and seen.size() < 60:
		await t.get_tree().process_frame
		var b: int = s.beat()
		if b < 0: break
		seen[b] = true
		t.ok(board.position.y + board.offset.y == s.spec.pics["闸板"].at[1], "第 %d 拍吊绳露到黑道里" % b)
		t.ok(g.sunk() == (int(table[b]) if b < table.size() else 0) and g.low() == (b >= table.size()), "第 %d 拍沟里的水落了 %d" % [b, g.sunk()])
		t.ok(absf(g.sunk() - (7.0 - s.head())) <= 1.6 or g.low(), "第 %d 拍两边的水差得多：沟里 %d，闸那边 %.1f" % [b, g.sunk(), 7.0 - s.head()])
		if g._masks.shut.on or g._masks.open.on: t.ok(g._masks.open.node.visible == g.low() and g._masks.shut.node.visible != g.low(), "第 %d 拍两组水一起画，或者都没画" % b)
		if b < 10: t.ok(tub.x == float(u._far.stop), "第 %d 拍盆就动了" % b)
	t.ok(seen.size() == 25, "一共放了 %d 拍，该是 25 拍" % seen.size())
	await t.f(5)
	t.ok(main.flag("lg_sluice") and not p.frozen and g.low() and tub.x < float(u._far.stop), "开完了：记没记、人能不能动、水低没低、盆进没进来，有一样不对")
	t.ok(a.action_near(p.position).get("run", "") != "sluice", "开过了还能再摇")
	p.sim = {"left": true, "run": true}          # 从底下走回陶瓦镇那边
	var past: bool = await t.until(func(): return _me().x < -60.0, 5.0)
	p.sim = {}
	t.ok(past, "闸开了还走不过去，停在 %s" % _me())
	await t.f(130)
	t.ok(not g._leaves.visible or g._swept > 100.0, "开闸以后漂叶没给冲走")

# ---------------------------------------------------------------- 菜筐
## 等它上来，落进去，一路坐到鼓楼顶，跳出来，再把它叫下来
func _basket() -> void:
	var l: Node2D = g.lift
	if not main.flag("pump_gone"): main.open_up("pump_gone")      # 没水的时候吊篮不动
	await _go("sand_lg_di/脚蹬口")
	# 筐还在下面时走出板头，草席接住人，能沿脚蹬爬回来。
	var ledge := p.position
	t.ok(await t.until(func(): return l.s > 250.0, 20.0), "吊篮没离开码头")
	p.sim = {"right": true}
	await t.f(15)
	p.sim = {}
	await t.f(45)
	t.ok(p.state == "ground" and not p.carried and absf(_me().y - l.spot.mat.y) < 5.0, "板头失足没落到草席上，人在 %s" % _me())
	p.sim = {"left": true}
	await t.until(func(): return p.position.x <= ledge.x + 5.0, 1.0)
	p.sim = {}
	await t.f(14)
	p.sim = {"up": true}
	await t.f(82)
	p.sim = {}
	await t.f(5)
	t.ok(p.state == "ground" and p.position.distance_to(ledge) < 4.0, "落到草席上爬不回脚蹬口")
	# 从板上按 ↑ 叫筐，再靠玩家自己的速度越过板头，不能直接把人放在筐口。
	if l.at_call() == 0: await _tap("up")
	t.ok(await t.until(func(): return l.side == 0 and l.wait > 1.0, 40.0), "吊篮上不来")
	p.sim = {"right": true, "jump": true}
	await t.f(23)
	p.sim = {}
	var boarded: bool = await t.until(func(): return l.on, 2.0)
	t.ok(boarded and p.carried, "从码头跳不进吊篮，人在 %s" % _me())
	if not boarded: return
	g.late = 0
	a.stream.stats.late = 0
	var last := p.position
	var eye: Vector2 = a.origin
	var jumpy := 0
	var jerk := 0.0
	for i in 60 * 40:
		await t.f(1)
		if a.stream.busy(): OS.delay_msec(4)
		if l.side == 1: break
		if (p.position - last).length() > 9.0: jumpy += 1
		jerk = maxf(jerk, (a.origin - eye).length())
		last = p.position
		eye = a.origin
	t.ok(l.side == 1 and l.on, "坐不到底，筐在 %.0f" % l.s)
	t.ok(jumpy == 0 and jerk < 14.0, "坐下去：人跳了 %d 下，镜头一帧最多挪 %.0f" % [jumpy, jerk])
	t.ok(g.late == 0 and a.stream.stats.late == 0, "坐下去：缺图，凉沟 %d 块 %d" % [g.late, a.stream.stats.late])
	t.ok(str(a.room_at(p.position).name) == "集市", "坐到底下了，算在 %s" % a.room_at(p.position).name)
	var roof: Array = l.spot.calls.filter(func(c): return int(c[2]) == 1)[0]
	p.sim = {"left" if float(roof[0]) < l.mid() else "right": true}
	await t.f(2)
	p.sim["jump"] = true
	await t.f(16)
	p.sim = {}
	t.ok(await t.until(func(): return p.state == "ground", 3.0) and not p.carried and not l.inside(), "从吊篮里跳不出来，人在 %s" % _me())
	# 筐走了以后站在鼓楼顶叫它
	p.place(l.position + Vector2(roof[0], float(roof[1]) - 2.0))
	main.snap_cam()
	t.ok(await t.until(func(): return l.at_call() == 1, 20.0) and main.hint_text().contains(main.word("hint_basket_call")), "筐不在，鼓楼顶没提示叫它")
	await _tap("up")
	t.ok(await t.until(func(): return l.side == 1 and l.s == l.long, 20.0), "筐叫不下来")

# ---------------------------------------------------------------- 来回跑
# ---------------------------------------------------------------- 傍晚
## 七秒慢慢变过去，哪一帧都有天；变完白天那两张放掉、灯亮；进屋灯跟着前墙淡；走出凉沟颜色不跳，换回镇上的；天亮了原样回来
func _evening() -> void:
	var air: Node = main.air
	var slow: float = air.spec["过渡"]
	await _go("sand_lg_yao/姐妹家门前")
	t.ok(_lit() == Vector3.ONE and _plain(), "白天凉沟的颜色变了：%s" % _lit())
	t.ok(g._swaps.size() == 3 and g._swaps.values().all(func(s): return s[1].tex == null and not s[1].node.visible) and g._lamps.all(func(i): return i.tex == null and not i.node.visible), "白天就读了傍晚的图")
	air.spec["过渡"] = 4.0
	main.set_part("evening")
	await t.f(2)
	var last := _lit()
	var jump := 0.0
	var hole := 0
	var sky: Array = g._swaps["1_亮缝"]
	while air.turning():
		await t.get_tree().process_frame
		jump = maxf(jump, _lit().distance_to(last))
		last = _lit()
		if not (sky[0].node.visible and sky[0].tex) and not (sky[1].node.visible and sky[1].tex): hole += 1
	t.ok(jump < 0.05 and hole == 0, "变傍晚：颜色一帧最多跳 %.3f，有 %d 帧没有天" % [jump, hole])
	await t.f(20)
	t.ok(g.night == 1.0 and sky[0].tex == null and sky[1].tex != null and sky[1].node.visible, "变完了白天那张天没放掉，或者傍晚那张没出来")
	_right("姐妹家")
	var mine: Array = g._lamps.filter(func(i): return i.q.get("fades", "") == "sand_lg_yao/jie")
	t.ok(mine.size() == 1 and mine.all(func(i): return i.node.visible and i.tex != null and i.node.self_modulate.a == 1.0), "姐妹家的窗没亮")
	p.place(a.town.houses["sand_lg_yao/jie"].doors[0] - Vector2(0, 2))
	a.town.enter("sand_lg_yao/jie")
	await t.f(60)
	t.ok(mine.all(func(i): return not i.node.visible), "进了姐妹家，墙上的灯光没跟着淡")
	t.ok(_eve_room("_jie") == [4, 4], "进了姐妹家，傍晚的屋里没全露出来 %s" % [_eve_room("_jie")])
	t.ok(_eve_room("_cong")[1] == 0 and _eve_room("_lao")[1] == 0, "进的是姐妹家，别家的屋里也露了")
	a.town.take("sand_lg_yao/姐妹的线筐")
	await t.f(4)
	t.ok(_eve_room("_jie") == [4, 3], "线筐拿走了，傍晚那张还留着")
	var was: Vector2 = mine_at("_jie_姐妹的线筐")
	a.town.put("sand_lg_yao/姐妹的线筐", was, "sand_lg_yao/jie")
	a.town.leave("sand_lg_yao/jie")
	await t.f(60)
	t.ok(_eve_room("_jie") == [4, 0], "出了姐妹家，傍晚的屋里还露着 %s" % [_eve_room("_jie")])
	for n in ["sand_lg_kou/葡萄桥", "sand_lg_di/泉眼", "sand_lg_di/盆码头", "sand_lg_di/空洞里头", "sand_lg_an/泉眼洞门口"]:
		await _go(n)
		await t.f(10)
		g.late = 0
		await t.f(4)
		t.ok(g.late == 0, "傍晚 %s 缺图 %d" % [n, g.late])
		_right(n)
	# 走出去：往西进暗渠、坐筐往下，每一像素变多少
	for q in [["往西", Vector2(1300, 2035), Vector2(-1, 0), 1700], ["坐筐往下", Vector2(2200, 2040), Vector2(0, 1), 1000]]:
		var most := 0.0
		for i in q[3]:
			var c: Vector2 = q[1] + q[2] * i
			most = maxf(most, maxf(absf(g.share(c) - g.share(c + q[2])), (g.tones_at(c)["近"] as Vector3).distance_to(g.tones_at(c + q[2])["近"])))
		t.ok(most < 0.012 and g.share(q[1]) == 1.0 and g.share(q[1] + q[2] * q[3]) == 0.0, "%s走出凉沟，颜色一像素跳了 %.3f，或者没换回去" % [q[0], most])
	main.enter_at("面铺门口")
	main.snap_cam()
	await t.f(20)
	t.ok(_lit() == air.now["亮"] and g.items.all(func(i): return i.tex == null), "回到镇上，颜色还是凉沟的，或者图没放掉")
	main.set_part("noon")
	await t.f(2)
	t.ok(await t.until(func(): return g.night == 0.0 and not air.turning(), 9.0), "天没亮回来")
	air.spec["过渡"] = slow
	await _go("sand_lg_yao/姐妹家门前")
	t.ok(g.night == 0.0 and _lit() == Vector3.ONE and _plain() and sky[0].node.visible and sky[0].tex != null and sky[1].tex == null, "天亮了凉沟没换回来")

## 这间屋傍晚的图：[一共几张, 现在露着几张]
func _eve_room(who: String) -> Array:
	var on: Array = g._lamps.filter(func(i): return str(i.node.name).begins_with("屋" + who) and not i.q.has("没点灯"))
	return [on.size(), on.filter(func(i): return i.node.visible and i.tex != null and i.node.modulate.a == 1.0 and i.node.self_modulate.a == 1.0).size()]

func mine_at(who: String) -> Vector2:
	return g.at + g._lamps.filter(func(i): return str(i.node.name) == "屋" + who)[0].at

func _lit() -> Vector3:
	return main.air.mats.world.get_shader_parameter("lit")

func _plain() -> bool:
	return g._toned.all(func(q): return Color(q[0].self_modulate, 1.0).is_equal_approx(Color.WHITE))

## 材质乘的 × 自己补的 = 该有的颜色
func _right(where: String) -> void:
	var want: Dictionary = g.tones_at(_eye())
	var m: ShaderMaterial = main.air.mats.world
	var base: Vector3 = m.get_shader_parameter("below" if main.air.home != a.book.home_at else "lit")
	t.ok(base.distance_to(want["近"]) < 0.004, "%s 的「近」是 %s，该是 %s" % [where, base, want["近"]])
	t.ok((main.air.mats.front.get_shader_parameter("front_mul") as Vector3).distance_to(want["前"]) < 0.004, "%s 的前景颜色不对" % where)
	for q in g._toned:
		var c: Color = q[0].self_modulate
		var tint := Vector3.ONE if q[0].name in g.OUTER_SKY else base
		t.ok((tint * Vector3(c.r, c.g, c.b)).distance_to(want[q[1]]) < 0.004, "%s 的 %s 颜色不对" % [where, q[0].name])

func _laps() -> void:
	var base := 0
	for lap in 6:
		for n in ["sand_lg_kou/葡萄桥", "sand_lg_di/泉眼", "sand_lg_di/盆码头", "sand_qu_s1/上西口", "面铺门口"]:
			main.enter_at(n)
			main.snap_cam()
			await t.f(10)
		var now := int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT))
		if lap == 1: base = now
		if lap == 5: t.ok(now <= base + 2, "来回跑节点从 %d 涨到 %d" % [base, now])
	await t.f(10)
	t.ok(g.items.all(func(i): return i.tex == null), "人在陶瓦镇，凉沟的图还占着内存：%s" % [g.items.filter(func(i): return i.tex != null).map(func(i): return i.path.get_file())])
	print("TOWN 凉沟：绞盘、木盆、菜筐都走通，来回六趟节点 %d" % base)
