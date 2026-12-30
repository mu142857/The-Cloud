extends Node
## 能进屋的镇子的自测（headless）：main.gd 收到 --towntest 时建这个节点跑。按键全走 player.sim，和真的按键同一条路。
## 分几份同时跑：--towntest=walk 每条路、每一跳两个方向，再连着走遍；roof 每个高处随便站在哪都下得来；room 进出屋、看守；hide 躲。
## 不另外写就只管「槐树下」；加 --rest 管镇子其余的块，--in=qu 管暗渠，--in=ji 管赶集路和集市。
## 新画面才有的凉沟用 --in=gou（要加 --newlook），闸先当成开了的，不然底下那条路走不过去；绞盘、木盆、菜筐在 lg_selftest.gd。
## --towntest=seam 查块和块的接头、出镇的两头、瓜棚上的瞌叔；under 查暗渠的光、暗和木盆；long 从陶瓦镇一口气跑到集市东口；ways 查集市每一屏都能换层、棚顶 / 桥洞 / 河床三条路走通；market 查摊子四段开合、路人，量最挤处画多少东西、一帧多久。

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
	if id.begins_with("sand_lg_"): return "gou"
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

## 走路那份太长，按地方切：这一片的地方从西到东排好，切成几段，一段差不多一样多
var _stretch := {}
func _here(n: String) -> bool:
	if slice.y == 1 or not where in ["ji", "rest", "gou"]: return _named(n)
	if _stretch.is_empty():
		var a: Node2D = main.area
		var all: Array = a.nodes.keys().filter(func(k): return place_of(k.get_slice("/", 0)) == where)
		all.sort_custom(func(k, q): return a.nodes[k][0] < a.nodes[q][0])
		for i in all.size(): if i * slice.y / all.size() == slice.x: _stretch[all[i]] = true
	return _stretch.has(n)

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
	if "joins" in only: await _joins()
	if "kiln" in only: await _kiln_crossings()
	if "pause" in only: await _pause()
	if main.area.gou and ("walk" in only or "steps" in only): main.open_up("lg_sluice")
	if only.is_empty() or "walk" in only: await _walk()
	if only.is_empty() or "roof" in only: await _roof()
	if only.is_empty() or "room" in only: await _rooms()
	if only.is_empty() or "hide" in only: await _hide()
	if only.is_empty() or "seam" in only: await _seams()
	if only.is_empty() or "under" in only: await _under()
	if only.is_empty() or "steps" in only: await _climbs()
	if "jing" in only: await _scenery()
	if "sky" in only: _sky()
	if "newlook" in only: await _newlook()
	if "newground" in only: await _newground()
	if "view" in only: await load("res://planets/scripts/view_selftest.gd").new().run(self)
	if "front" in only: await load("res://planets/scripts/front_selftest.gd").new().run(self)
	if "fang" in only: await load("res://planets/scripts/fang_selftest.gd").new().run(self)
	if "zha" in only: await load("res://planets/scripts/zha_selftest.gd").new().run(self)
	if "nest" in only: await _nest()
	if "pond" in only: await _pond()
	if "bell" in only: await _old_bell()
	if "goose" in only: await _goose()
	if "toprope" in only: await _top_rope()
	if "cong" in only: await _cong()
	if "lidwest" in only or "lideast" in only or "kilndoor" in only: await _kiln_lid("lidwest" in only, "kilndoor" in only)
	if "chime" in only or "chimego" in only: await _chime("chimego" in only)
	if "bar" in only: await _cistern()
	if "ford" in only: await _ford()
	if "tub" in only: await _tub_input()
	for route in ["pump", "pumpmud", "pumpmix", "pumploose"]:
		if route in only: await _pump(route)
	if "lg" in only: await load("res://planets/scripts/lg_selftest.gd").new().run(self)
	if "vat" in only: await _vat()
	if "wheel" in only: await _wheel()
	if "locks" in only: await load("res://planets/scripts/locks_selftest.gd").new().run(self)
	if "foot" in only: await _foot()
	if "long" in only: await _long()
	if "ways" in only: await _ways()
	if "market" in only: await _market()
	print("SELFTEST %s checks=%d fails=%d" % ["PASS" if main.fails == 0 else "FAIL", main.checks, main.fails])
	get_tree().quit(0 if main.fails == 0 else 1)

## --towntest=pause。投递真实按键，暂停中 physics_frame 仍发信号，但时钟、主角和镜头应停住。
func _pause() -> void:
	var menu := main.get_node("PlanetPause")
	var esc := InputEventKey.new()
	esc.keycode = KEY_ESCAPE
	esc.physical_keycode = KEY_ESCAPE
	esc.pressed = true
	p.sim = {"right": true}
	await f(4)
	var before := [main.clock, p.position, main.cam_pos]
	get_viewport().push_input(esc, true)
	await f(6)
	ok(menu.visible and get_tree().paused, "Esc 没有打开设置")
	ok(before == [main.clock, p.position, main.cam_pos], "暂停期间游戏继续走")
	esc.echo = true
	get_viewport().push_input(esc, true)
	ok(menu.visible and get_tree().paused, "长按 Esc 重复切换")
	esc.echo = false
	get_viewport().push_input(esc, true)
	p.sim = {}
	await f(3)
	ok(not menu.visible and not get_tree().paused and main.clock > before[0], "Esc 没有恢复游戏")
	get_viewport().push_input(esc, true)
	ok(menu._resume.has_focus(), "继续按钮没有键盘焦点")
	var original := GameSettings.lang
	var volume := GameSettings.vol_master
	for code in ["en", "fr", "zh", original]:
		await f(2)
		var center: Vector2 = menu._languages[code].get_global_rect().get_center()
		_vat_click(center, true)
		_vat_click(center, false)
		ok(get_tree().paused and main.LANGUAGES[main.lang] == code and I18n.lang == code, "设置切换语言失败 " + code)
		ok(Rect2(Vector2.ZERO, main.VIEW).encloses(menu._resume.get_global_rect()), "继续按钮出了屏幕 " + code)
	menu._slider.value = 37
	ok(is_equal_approx(GameSettings.vol_master, 0.37) and get_tree().paused, "音量未生效")
	menu._slider.value = roundf(volume * 100)
	await f(2)
	var button: Vector2 = menu._resume.get_global_rect().get_center()
	_vat_click(button, true)
	_vat_click(button, false)
	ok(not menu.visible and not get_tree().paused, "继续按钮没有恢复游戏")

## --towntest=vat --newlook --locks。实际投递鼠标事件，按着缸身推，中途停一次再推到底。
func _vat_click(at: Vector2, down: bool) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = MOUSE_BUTTON_LEFT
	e.position = at
	e.global_position = at
	e.pressed = down
	main.get_viewport().push_input(e,true)

func _vat() -> void:
	var ear: Node2D = main.people.law.big_ear
	var available: bool = main.area.gou != null and main.save_to == "" and not main.flag("ear_gone")
	ok(available,"水帘台需要新版地图、测试存档和未清掉的大耳朵")
	if not available: return
	# 镇子自测默认不开巡逻，只补本次要测的机器。
	if not is_instance_valid(ear):
		ear = load("res://planets/scripts/big_ear.gd").new()
		main.area.add_child(ear)
		ear.build(main.people.law)
		main.people.law.big_ear = ear
	main.enter_at("sand_lg_yao/水帘台右")
	main.snap_cam()
	p.sim_on = false
	await f(45)
	var vat: Dictionary = ear._vat
	var at: Vector2 = ear.home + Vector2(vat.x,ear._vat_top()+6) - main.area.origin
	ok(main.focus.box.has_point(at),"站在台阶口点得到缸沿")
	_vat_click(at,true)
	await f(151)
	ok(ear.moving_hold() and vat.x < ear.all.vat.x-32,"移过普通点击距离后还在推")
	_vat_click(at,false)
	await f(3)
	var stop: float = vat.x
	await f(15)
	ok(not p.frozen and not ear.moving_hold() and vat.x==stop,"松手能停")
	at = ear.home + Vector2(vat.x,ear._vat_top()+20) - main.area.origin
	_vat_click(at,true)
	await f(265)
	_vat_click(at,false)
	await f(32)
	ok(ear._under() and vat.full and vat.ring==0 and not p.frozen,"推到底，满缸接水不响")
	var plug: Vector2 = ear.home + Vector2(vat.x+11,ear.all.vat.y-7) - main.area.origin
	ok(main._act_here().get("run")=="plug" and main.focus.box.has_point(plug),"不挪脚就够得着塞子")
	_vat_click(plug,true)
	_vat_click(plug,false)
	await f(45)
	ok(not vat.full and vat.spill>0 and vat.ring==0,"水没放完不响")
	ok(await until(func(): return vat.ring>=1,3.0) and not main.flag("ear_gone"),"头一响不直接清掉")
	ok(await until(func(): return main.flag("ear_gone"),15.0) and vat.ring>=ear.all.vat.ring,"空缸连响，引它爬下来")
	ok(await until(func(): return ear.gone,18.0) and not is_instance_valid(ear._wall),"爬下楼梯扣缸")
	ok(main.area.ladders.any(func(l): return l.get("requires")=="ear_gone"),"藤可以爬了")
	p.sim_on = true

## --towntest=wheel --newlook --locks。右边接手，拖泥，松开后用键盘继续。满包的陶罐留在铺内。
func _wheel() -> void:
	var w: Node2D = main.area.get_node_or_null("拉坯")
	ok(w != null and main.save_to == "", "拉坯需要新版地图和测试存档")
	if not w or main.save_to != "": return
	main.enter_at("拉坯铺门口")
	main.snap_cam()
	await f(15)
	p.sim = {"up": true}
	await f(3)
	p.sim = {}
	await f(60)
	ok(town.inside(w.HOUSE), "没有进拉坯铺")
	var home: Vector2 = w.position
	p.sim = {"left": true}
	await until(func(): return p.feet().x < home.x + 709, 1.5)
	p.sim = {}
	await f(40)
	ok(w.near() and w.clay.spin > 0 and not w.on, "走到盘右边没看见盘子转")
	p.sim_on = false
	var grip := func(down: bool):
		var e := InputEventMouseButton.new()
		e.position = (home + Vector2(686, 374) - main.area.origin).round()
		e.button_index = MOUSE_BUTTON_LEFT
		e.pressed = down
		get_viewport().push_input(e, true)
	grip.call(true)
	await f(75)
	ok(w.on and absf(p.feet().x - home.x - w.STAND) < 2 and not p.lead, "点泥后没有自己绕到左边站稳")
	for side in [-1, 1]:
		var e := InputEventMouseMotion.new()
		e.position = Vector2(w._drag + 8 * side, 180)
		get_viewport().push_input(e, true)
		await f(4)
		ok(w.clay.push == side, "泥没有跟着拖动")
	grip.call(false)
	await f(3)
	ok(w.clay.push == 0, "松开鼠标还在使劲")
	p.sim_on = true
	p.sim = {"interact": true}
	await f(2)
	p.sim = {}
	await f(6)
	ok(not w.on and not p.frozen and not p.lead and w.pots().is_empty(), "撒手后仍被锁住或提前拿了成品")
	p.sim = {"interact": true}
	await f(3)
	p.sim = {}
	await f(12)
	ok(w.on, "不能接着扶")
	# 只快进泥的生长。收手、取物、重新进屋和读档仍走实机。
	var eco: RefCounted = main.eco
	for i in eco.capacity():
		if eco.slots_used() >= eco.capacity(): break
		eco.find("cloth")
	ok(eco.slots_used() == eco.capacity(), "没放满衣袋")
	var before: int = eco.count("jar")
	var disk := "user://pot_test_%d.json" % Time.get_ticks_usec()
	main.save_to = disk
	w.clay.tall = 40
	w.clay._finish()
	await f(195)
	ok(w.pots().size() == 1 and not w.on and eco.count("jar") == before and main.memory.laid.size() == 1, "满包时丢了成品或者重复领取")
	main.load_save()
	main.save_to = ""
	DirAccess.remove_absolute(disk)
	main.load_area("sand", "拉坯铺门口")
	town = main.area.town
	await f(30)
	var coat: Node = main.area.get_node("看包")
	ok(main.memory.laid.size() == 1 and not coat._same_side(main.memory.laid[0]), "读档后陶罐丢失或掉到街上")
	p.sim = {"up": true}
	await f(3)
	p.sim = {}
	await f(65)
	main.player.place(home + Vector2(630, 398))
	await f(12)
	ok(coat._by() >= 0, "进屋后够不到留下的陶罐")
	for i in 40:
		if eco.slots_used() < eco.capacity(): break
		eco.lay(eco.s.bag.size() - 1)
	p.sim = {"interact": true}
	await f(3)
	p.sim = {}
	await f(10)
	ok(eco.count("jar") == before + 1 and main.memory.laid.is_empty(), "腾位后不能拿回陶罐")

# ---------------------------------------------------------------- 背景和跨块的大图
func _scenery() -> void:
	var a: Node2D = main.area
	var b: Node2D = a.backdrop
	var home: Vector2 = a.book.home_at
	# 8 层的位置照接入说明里的式子，镜头走到哪都盖满一屏
	for x in range(-2060, 3661, 130): for y in range(-290, 481, 70):
		var cam := Vector2(x, y)
		b.sync(home + cam, cam, 1.0)
		for i in b.pics.size():
			var l: Dictionary = b.spec.layers[i]
			var want := Vector2(l.at[0] - roundf((x + 2060) * l.speed[0]), l.at[1] - roundf((y - 199) * l.speed[1]))
			var got: Vector2 = b.pics[i].position - home - cam
			var w: int = l.size[0]
			if l.get("loop", false): want.x = -fposmod(-want.x, w)
			var size: Vector2 = b.pics[i].region_rect.size
			if got != want or got.x > 0 or got.x + size.x < 480 or l.name == "天色" and (got.y > 0 or got.y + size.y < 270): ok(false, "背景 %s 镜头在 %s 摆在 %s，该在 %s，图 %s" % [l.name, cam, got, want, size])
	ok(b.a == 1.0 and b.things.size() == 5, "背景没全露，或者牛车不是 5 辆")
	# 往东出镇：慢慢换成原来的远景，不会两套都没有
	for x in range(3660, 4100, 20):
		a.sync_parallax(home + Vector2(x, 199))
		ok(b.a == clampf((3980.0 - x) / 320.0, 0.0, 1.0) and b.visible == (b.a > 0.0) and a.layers[0].visible == (b.a < 1.0), "镜头在 %d，新背景露 %.2f" % [x, b.a])
	a.sync_parallax(a.v(a.nodes["sand_qu_s1/上西口"]) - Vector2(240, 200))
	ok(not b.visible and a.layers[0].visible, "暗渠里不该有镇上的背景")

	# 从坡顶一路跑进土坑再跑回来：坡后面的两层和最前面的剪影一直在，过块的边不断、不跳
	var s: Node2D = a.stream
	var slope: Array = s.wides.filter(func(w): return w.spec.pic.contains("/坡/"))
	ok(slope.size() == 3, "碎瓦坡该有三层，有 %d" % slope.size())
	main.enter_at("sand_yaopo/坡顶")
	main.snap_cam()
	await f(30)
	var late: int = s.stats.late
	for key in ["right", "left"]:
		p.sim = {key: true, "run": true}
		var were := {}
		var cam := a.origin as Vector2
		for i in 60 * 9:
			await f(1)
			var move: Vector2 = a.origin - cam
			cam = a.origin
			for w in slope:
				var on: bool = w.node != null
				var at: Vector2 = s._wide_at(w, cam)
				if Rect2(cam, main.VIEW).intersects(Rect2(at, w.size)) and not on: ok(false, "%s 该看得见却没有，镜头在 %s" % [w.spec.pic, cam - home])
				if not on: continue
				var scr: Vector2 = w.node.position - cam
				if were.has(w.path): ok(absf(scr.x - were[w.path] + move.x * w.ratio.x) <= 1.0, "%s 跳了一下：镜头挪 %.0f，它在屏幕上从 %.0f 到 %.0f" % [w.spec.pic, move.x, were[w.path], scr.x])
				were[w.path] = scr.x
		if key == "right": ok(p.position.x - home.x > 3100.0, "没跑到土坑，人在 %s" % (p.position - home))
	p.sim = {}
	ok(s.stats.late == late, "跑着的时候有 %d 帧图没到" % (s.stats.late - late))

	# 最前面的剪影按街换；贴在外墙上的东西进屋时淡掉，只淡这一栋的
	var one := func(n: String) -> Dictionary: return s.wides.filter(func(w): return w.path.ends_with("/%s.png" % n))[0]
	for w in s.wides: if w.spec.over[0] == "最前": ok(w.spec.fade_y[3] <= w.at.y + w.size.y - home.y - 270.0, "%s 的平底会露出来" % w.path)
	for q in [["漂姐家门口", 1.0, 0.0], ["面铺门口", 0.0, 1.0], ["泥场梯脚", 0.0, 0.0]]:
		main.enter_at(q[0])
		main.snap_cam()
		await f(40)
		ok(one.call("最前_上街").a == q[1] and one.call("最前_树下").a == q[2], "%s 最前面的剪影不对：上街 %s 树下 %s，镜头 %s" % [q[0], one.call("最前_上街").a, one.call("最前_树下").a, a.origin - home])
	for q in [["缸婆家门口", "gang", "缸婆_墙_gang", "缸婆_墙_mian"], ["面铺门口", "mian", "缸婆_墙_mian", "缸婆_墙_gang"], ["拉坯铺门口", "pi", "屋影_拉坯铺", "拉坯铺_墙_yan"]]:
		main.enter_at(q[0])
		main.snap_cam()
		await f(10)
		var id: String = "sand_huaishu/" + q[1]
		var off: Sprite2D = one.call(q[2]).node
		var stay: Sprite2D = one.call(q[3]).node
		ok(off.visible and off.modulate.a == 1.0, "%s 在外面就看不见" % q[2])
		p.sim = {"up": true}
		await f(3)
		p.sim = {}
		ok(await until(func(): return town.houses[id].open >= 1.0, 3.0), "%s 进不去" % q[0])
		ok(not off.visible and stay.visible and stay.modulate.a == 1.0, "进了 %s，%s 没淡掉，或者 %s 也跟着没了" % [q[0], q[2], q[3]])
		town.leave(id)
		await f(60)
		ok(off.visible and off.modulate.a == 1.0, "出来以后 %s 没回来" % q[2])

	# 次序：先到后到不一定，叠出来要一样
	for n in range(1, s.over.get_child_count()):
		ok(int(s.over.get_child(n - 1).get_meta("order")) < int(s.over.get_child(n).get_meta("order")), "跨块的图次序乱了")

	print("TOWN 背景 8 层、跨块的图 %d 张" % s.wides.size())
	await _laps()

# ---------------------------------------------------------------- 新背景（--newlook）
func _sky() -> void:
	var a: Node2D = main.area
	var b: Node2D = a.backdrop
	var home: Vector2 = a.book.home_at
	var cloud: Sprite2D = b.sky.pics["尘河"]
	var width := cloud.region_rect.size.x
	for cam in [Vector2(-2060,181),Vector2(3500,230),Vector2(6100,-230)]:
		for sec in [0.0,2.0,151.0,1140.0]:
			b.sky.sync(home+cam,cam,false,0.0,0.0,Color.WHITE,sec)
			var u: float = cloud.material.get_shader_parameter("cloud_x")
			ok(cloud.visible and cloud.position-home-cam==Vector2(0,-44) and is_equal_approx(u*width,fposmod(300.0-sec*2.0,width*2.0)), "云跟着镜头跑了 %s %s" % [cam,sec])
			ok(a.SKY.sun(cam,false,0.0).x==331,"太阳和天底图没有对齐")
	# 固定时间，镜头折返、升降都不能换采样列；固定镜头，尘河和空气都要往右走。
	for sec in [0.0, 2.0, 1141.0]:
		for cam in [Vector2(4480, 61), Vector2(4920, 389), Vector2(4480, 61)]:
			b.sky.sync(home + cam, cam, false, 1.0, 1.0, Color.WHITE, sec)
			var canvas: Sprite2D = b.sky.pics["天"]
			var high: Vector2 = canvas.material.get_shader_parameter("wisps")
			ok(canvas.visible and canvas.position.x + canvas.offset.x == home.x + cam.x and high.x == fposmod(-roundf(sec * 0.75), 2.0 * canvas.region_rect.size.x), "薄云跟着镜头跑了 %s" % cam)
			for name_ in ["尘河", "空气"]:
				var w: Sprite2D = b.sky.pics[name_]
				var band: float = a.SKY.SAND_BAND.y - a.SKY.SAND_BAND.x if name_ == "近沙" else w.region_rect.size.x
				var drift: Array = a.SKY.WIND[name_]
				var col: float = w.material.get_shader_parameter("cloud_x") * w.region_rect.size.x
				var origin := Vector2(0, -66 if name_ == "近沙" else -44)
				ok(w.visible and w.position + w.offset - home - cam == origin and is_equal_approx(col, fposmod(drift[1] - sec * drift[0], 2.0 * band)), "%s 随镜头移动 %s %s" % [name_, cam, sec])
	# 两片天同时只有一片；尘河贯穿整段；光从哪来走一路不跳
	var last := Vector2.INF
	for x in range(-2060, 10361, 4):
		var at: Vector2 = a.SKY.light(Vector2(x, 181), false, 0.0)
		if last != Vector2.INF and at.distance_to(last) > 4.0: ok(false, "镜头 %d，光的方向跳了 %.1f" % [x, at.distance_to(last)])
		last = at
		if x % 80 != 20: continue
		b.sync(home + Vector2(x, 181), Vector2(x, 181), 1.0)
		if b.sky.pics["天"].visible == b.sky.pics["天_东"].visible or not b.sky.pics["尘河"].visible: ok(false, "镜头 %d，天不对" % x)
	ok(a.SKY.sun(Vector2(-2060, 181), false, 0.0) == Vector2(331, 92) and a.SKY.sun(Vector2(4500, 181), false, 1.0) == Vector2(331, 146), "太阳不在图里画的地方")
	ok(a.SKY.shadow(4500.0, false) == 1.0 and a.SKY.shadow(4500.0, true) == 1.0, "走到旧沙墙时影子变了")
	for x in [3740, 4499, 4500, 4939, 4940, 5480, 4940, 4500]:
		var cam := Vector2(x, 168)
		b.sync(home + cam, cam, 1.0)
		ok(b.sky.pics["天"].visible and not b.sky.pics["天_东"].visible and not b.sky.pics["沙墙"].visible and not b.sky.pics["近沙"].visible, "镜头 %d 触发了换天" % x)
	ok(a.SKY.rise(5700.0, false) == 0.0 and a.SKY.rise(6400.0, false) == 83.0 and a.SKY.rise(9000.0, false) == 83.0 and a.SKY.rise(9000.0, true) == 0.0, "集市的街往上爬，远景的镜头没跟着补")

func _newlook() -> void:
	var a: Node2D = main.area
	var b: Node2D = a.backdrop
	var s: Node2D = a.stream
	var home: Vector2 = a.book.home_at
	ok(main.newlook and b.spec.layers.size() == 26 and b.sky.pics.size() == 7 and s.back_state == s.ON and b.pics.all(func(q): return q.texture == null or Vector2(q.texture.get_size()) == a.v(b.spec.layers[b.pics.find(q)].size)), "开了 --newlook，背景不是新的 26 层（7 层是天），或者图没到")
	for pic in b.pics:
		if pic in b.sky.pics.values(): continue
		if pic.name in ["河谷", "谷西"]:
			ok(pic.material is ShaderMaterial and pic.material.shader == b.VALLEY_EDGE and pic.material.get_shader_parameter("blend_width") == b.VALLEY_BLEND, "%s 没有和赶集路的远景过渡" % pic.name)
		else:
			ok(pic.material is CanvasItemMaterial and pic.material.blend_mode == CanvasItemMaterial.BLEND_MODE_MIX, "%s 应该普通叠加" % pic.name)
	# 镜头走到哪都不露底、不露边。天是满的而且盖满一屏，就不会露底；别的层，左右盖满，图的上下两条边要么在画面外、要么那一行是空的、要么被前面的层挡住
	var im := {}
	for q in b.pics:
		im[q] = (load(str(b.spec.layers[b.pics.find(q)].pic)) as Texture2D).get_image()      # 离得远的几张这会儿没读进来，单独读
		if im[q].is_compressed(): im[q].decompress()
	var solid := func(q: Sprite2D, x: int, y: int) -> bool:
		return x >= 0 and y >= 0 and x < im[q].get_width() and y < im[q].get_height() and im[q].get_pixel(x, y).a > 0.5
	for sky in [b.sky.pics["天"], b.sky.pics["天_东"]]: ok(range(0, im[sky].get_height()).all(func(y): return range(0, im[sky].get_width(), 3).all(func(x): return solid.call(sky, x, y))), "天上有洞")
	var shots := 0
	for x in range(-2060, 10361, 180): for y in range(-290, 481, 55):
		var cam := Vector2(x, y)
		b.sync(home + cam, cam, 1.0)
		shots += 1
		for i in b.pics.size():
			var l: Dictionary = b.spec.layers[i]
			var q: Sprite2D = b.pics[i]
			var got: Vector2 = q.position - home - cam
			var size: Vector2 = q.region_rect.size
			if not q.visible: continue
			if l.get("sky", false):          # 天的几层左右都要盖满，天还要盖到画面顶。镜头很低时天的底边差一两行，那几行得让前头的山坡整行挡死
				if got.x > 0 or got.x + size.x < 480 or str(l.name).begins_with("天") and got.y > 0: ok(false, "%s 盖不满，镜头在 %s，图在 %s" % [l.name, cam, got])
				if str(l.name).begins_with("天") and got.y + size.y < 270:
					var open := 0
					for low in range(int(got.y + size.y), 270): for px in range(0, 480, 2):
						var shut := false
						for j in range(b.pics.size() - 1, i, -1):          # 从最前头往后找，天自己的几层和正在淡掉的不算
							var w: Sprite2D = b.pics[j]
							if b.spec.layers[j].get("sky", false) or not w.visible or w.self_modulate.a < 1.0: continue
							if solid.call(w, px - int(w.position.x - home.x - cam.x), low - int(w.position.y - home.y - cam.y)):
								shut = true
								break
						if not shut: open += 1
					if open > 0: ok(false, "%s 底下露空 %d 格，镜头在 %s，图在 %s" % [l.name, open, cam, got])
				continue
			if got != Vector2(l.at[0] - roundf((x + 2060) * l.speed[0]), l.at[1] - roundf((y - 181) * l.speed[1])): ok(false, "%s 镜头在 %s 摆在 %s" % [l.name, cam, got])
			if l.has("until") or l.has("from") or l.name == "石拱": continue       # 小集市就一座、河谷只有一张，不用盖满（河谷的左边和冒出来那一下，底下另外查）
			if not b.spans(i, home.x + x, home.x + x + 480.0): ok(false, "%s 盖不满，镜头在 %s，图在 %s" % [l.name, cam, got])
			for row in [0, int(size.y) - 1]:
				var sy := int(got.y) + int(row)
				var out: bool = sy < 1 or sy > 268
				if out: continue
				for sx in range(0, 480, 4):
					if not solid.call(q, sx - int(got.x), row) or not solid.call(q, sx - int(got.x) + 3, row): continue
					if row == 0: continue          # 山尖、烟囱顶本来就在第一行
					var hid := false
					for j in range(i + 1, b.pics.size()):
						if not b.pics[j].visible: continue
						var o: Vector2 = b.pics[j].position - home - cam
						if solid.call(b.pics[j], sx - int(o.x), sy - int(o.y)): hid = true
					if not hid:
						ok(false, "%s 露出平平的%s边，镜头在 %s，屏幕 (%d, %d)" % [l.name, "上" if row == 0 else "下", cam, sx, sy])
						break
	ok(b.a == 1.0, "背景没全露")
	_sky()

	# 会动的：包括按时段行动的河谷小件，照说明里的式子走
	ok(b.things.size() == 43, "会动的该有 43 件，有 %d" % b.things.size())
	var folk: Array = b.things.filter(func(c): return c.spec.has("road") and c.spec.get("fades", false))
	ok(folk.size() == 6, "桥上赶路的该有 6 件")
	var carts: Array = b.things.filter(func(c): return c.spec.get("road", "") == "路" and c.spec.dx == 0)
	var sand: Array = b.things.filter(func(c): return c.spec.has("road") and c.spec.dx != 0)
	for t in range(0, 400, 7):
		for c in b.things:
			b.place(c, t)
			var n: Sprite2D = c.node
			var clock := float(t)
			if c.spec.has("when"):
				var window: Array = c.spec.when
				var phase: float = t - window[0]
				clock = floorf(phase / window[2]) * window[1] + minf(fposmod(phase, window[2]), window[1])
			var expected := posmod(int(c.spec.start) + floori(clock * 1000.0 / c.spec.ms + .001), int(c.spec.cells))
			if n.frame != expected: ok(false, "%s 帧不对" % c.spec.pic)
			if c.spec.has("orbit"):
				var o: Dictionary = c.spec.orbit
				var k: float = TAU * (o.start + t / o.sec)
				var want := Vector2(o.at[0] + o.r[0] * cos(k) - 3.5, o.at[1] + o.r[1] * sin(k) - 2.0)
				if n.position.distance_to(want) > 1.5 or (n.z_index < 0) != (sin(k) < 0.0) or n.flip_h != (sin(k) > 0.0): ok(false, "第 %d 秒远鸟飞错了：%s，该在 %s" % [t, n.position, want])
		for i in carts.size():
			var gap: float = sand[i].node.position.x - carts[i].node.position.x
			if gap != sand[i].spec.dx or sand[i].node.get_index() > carts[i].node.get_index(): ok(false, "第 %d 秒沙没跟着车，或者画到了车前面" % t)
			if carts[i].node.position.x < carts[i].spec.from or carts[i].node.position.x > carts[i].spec.to: ok(false, "车走出了路")
	for c in carts:                              # 往左的往左、往右的往右，每秒 5 像素
		b.place(c, c.spec.when[0] + 1.0)
		var x0: float = c.node.position.x
		b.place(c, c.spec.when[0] + 11.0)
		ok(c.node.position.x - x0 == (50.0 if c.spec.flip else -50.0), "车 10 秒走了 %s" % (c.node.position.x - x0))
	for c in folk:                               # 桥上的：从一头走到另一头，脚一直在桥面上
		var span: float = c.spec.to - c.spec.from
		for t in range(0, int(span / c.spec.speed) + 20, 3):
			b.place(c, t)
			var foot: float = c.node.position.y + c.spec.h - 1.0
			var x: float = c.node.position.x
			var line: float = b._road_y(c.road, x + c.spec.mid)
			if absf(foot - line) > 1.0 or x < c.spec.from or x > c.spec.to: ok(false, "%s 第 %d 秒离了桥，在 (%d, %d)，桥面 %.1f" % [c.spec.pic.get_file(), t, x, foot, line])
	# 跨过原来的切换位置，远处的街和人都留在原处。
	for x in [4200, 4335, 4460, 4939, 4940, 4220]:
		b.sync(home + Vector2(x, 181), Vector2(x, 181), 1.0)
		for c in b.things:
			ok(c.node.self_modulate.a == 1.0, "镜头在 %d，%s 被淡掉了" % [x, c.spec.pic.get_file()])
		for layer in b.pics:
			if str(layer.name) in ["沙尘", "河谷", "路东"]:
				ok(layer.visible and layer.self_modulate.a == 1.0, "镜头在 %d，%s 换景了" % [x, layer.name])

	# 新背景一路铺到集市最东头，只有凉沟的沟口那一段看不见它：到那儿整套放掉。再从集市跑回镇子，一路都得在、不缺图
	main.enter_at("sand_lg_kou/葡萄桥")
	main.snap_cam()
	await f(20)
	ok(s.back_state == s.OFF and not b.visible and b.pics.all(func(q): return q.texture == null), "人在凉沟沟口，新背景还占着内存")
	main.enter_at("sand_ji_s2/大台阶口")
	main.snap_cam()
	await f(10)
	ok(s.back_state == s.ON and b.visible and not b.missing(Rect2(a.origin, main.VIEW)), "回到集市，新背景没读回来")
	s.stats.late = 0
	s.stats.tick_us.clear()
	p.sim = {"left": true, "run": true}
	var gone := 0
	for i in 60 * 36:
		await f(1)
		if b.missing(Rect2(a.origin, main.VIEW)) or not b.visible: gone += 1
		if p.position.x - home.x < 4300.0: break
	p.sim = {}
	ok(p.position.x - home.x < 4300.0, "从集市没跑回赶集路，停在 %.0f" % (p.position.x - home.x))
	ok(gone == 0 and s.stats.late == 0, "从集市跑回镇子，背景有 %d 帧不在，缺图 %d 帧" % [gone, s.stats.late])
	var us: Array = s.stats.tick_us
	us.sort()
	print("TOWN 新背景 %d 个镜头位置；从集市跑回镇子，主线程管图最慢一帧 %.1f 毫秒" % [shots, us[-1] / 1000.0])
	await _laps()

## 来回跨块：节点不能越积越多
func _laps() -> void:
	var a: Node2D = main.area
	var base := {}
	for lap in 7:
		for n in ["sand_zhenxi/装车台左", "面铺门口", "sand_yaopo/坡顶", "sand_tukeng/坑底", "sand_ji_s3/挂铺二右", "sand_qu_s2/深井口", "漂姐家门口"]:
			if not a.nodes.has(a.key(n)):
				ok(false, "没有地方叫 " + n)
				continue
			main.enter_at(n)
			main.snap_cam()
			await f(12)
			var now := [Performance.get_monitor(Performance.OBJECT_NODE_COUNT), Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)]
			if lap == 1: base[n] = now
			if lap == 6: ok(now[0] <= base[n][0] + 2 and now[1] <= base[n][1], "在 %s，第二趟有 %s 个节点（没挂上的 %s），第七趟 %s" % [n, base[n][0], base[n][1], now])
	print("TOWN 来回七趟节点数 %s" % [base.values()])

# ---------------------------------------------------------------- 新样子的地面（--newlook）
func _newground() -> void:
	var a: Node2D = main.area
	var s: Node2D = a.stream
	ok(main.newlook, "这一份要加 --newlook")
	# 跨块的图：照左上来光画的影子一张都不许在，光柱三张都是加法（镇西那块的光柱是空图，jing_make.py 不出）
	var beams := 0
	for w in s.wides:
		var n: String = w.path.get_file().get_basename()
		ok(w.spec.get("look", "new") == "new", "%s 是旧样子的" % w.path)
		ok(not (n in ["崖影", "树影", "剖影", "墙根"] or n.begins_with("屋影_") or n.contains("_影") and not n.begins_with("影_") and not str(w.path).contains("/渠/") or n.contains("_沉")), "旧影子 %s 还叠着" % n)
		if n.begins_with("光柱") and not str(w.path).contains("/渠/"): beams += 1
	ok(beams == 3, "镇上的光柱该有 3 张，有 %d" % beams)
	# 傍晚：井口的光变橙，它落在地上、水上的那块亮跟着换成橙的那张；天亮了收掉
	var eve: Array = s.wides.filter(func(w): return w.spec.has("eve"))
	ok(eve.size() >= 15, "傍晚换的光斑只有 %d 张" % eve.size())
	var had: String = main.part
	for part in ["evening", "noon"]:
		for n in ["泥场梯脚", "sand_qu_x4/水塘东"]:
			main.enter_at(n)
			main.snap_cam()
			main.set_part(part)
			await until(func(): return not a.stream.busy(), 6.0)
			await until(func(): return not main.air.on or main.air.dusk() == float(part == "evening"), 20.0)
			await f(2)
			var seen := 0
			for w in s.wides:
				if w.node and w.spec.has("eve"):
					seen += 1
					ok(w.node.visible == (part == "evening" and main.air.on), "%s 的 %s 在不在不对" % [part, w.path.get_file()])
				if w.node and w.spec.has("keep") and main.air.on: ok(absf(w.node.modulate.b - (main.air.sun.spec["时段"]["evening"]["柱光"][2] if part == "evening" and main.air.sun else 1.0)) < 0.01, "%s 的波光颜色不对" % part)
			ok(seen > 0, "%s 边上一张光斑都没读进来" % n)
	main.set_part(had)
	await until(func(): return not main.air.turning(), 20.0)
	# 走到每个地方：该换的图换了，没影子，画面不缺图
	var swapped := {}
	for n in ["sand_zhenxi/飞船", "sand_zhenxi/装车台左", "面铺门口", "漂姐家门口", "sand_yaopo/坡顶", "sand_yaopo/旧土洞东", "sand_tukeng/坑底", "sand_tukeng/瓜地口", "sand_ganji/沟底", "sand_ganji/路东头"]:
		main.enter_at(n)
		main.snap_cam()
		await f(30)
		for b in s.blocks:
			if b.state != s.ON: continue
			for path: String in b.sprites.map(func(q): return q.path) + s._refs.keys():
				var fresh: String = path.replace("res://planets/art/areas/", "res://planets/art/newlook/areas/")
				if path.begins_with("res://planets/art/areas/") and ResourceLoader.exists(fresh): ok(false, "%s 有新图，画的还是旧的" % path)
				if path.begins_with("res://planets/art/newlook/areas/"): swapped[path] = true
		for w in s.wides:
			if w.node and w.spec.get("add", false): ok(w.node.visible == (w.spec.has("keep") or not main.air.sun_at(w.at + w.size / 2.0)), "%s 和太阳光叠了两层，或者两边都没画" % w.path)
			if w.node and w.spec.get("add", false): ok(w.node.material is CanvasItemMaterial and w.node.material.blend_mode == CanvasItemMaterial.BLEND_MODE_ADD, "%s 不是加法" % w.path)
	for q in ["sand_huaishu/main", "sand_huaishu/cliff", "sand_zhenxi/main", "sand_zhenxi/cliff", "sand_zhenxi/lower", "sand_yaopo/main", "sand_yaopo/cliff", "sand_tukeng/main", "sand_tukeng/cliff", "sand_ganji/main", "sand_ganji/cliff", "sand_ganji/lower", "sand_ganji/props/沟里的筐"]:
		ok(swapped.has("res://planets/art/newlook/areas/%s.png" % q), "新的 %s 一次也没画出来" % q)
	ok(s.look("res://planets/art/areas/sand_yaopo/feet.png").contains("/newlook/") and s.look("res://planets/art/areas/sand_ji_s1/main.png").contains("/newlook/") and s.look("res://planets/art/areas/sand_ji_s1/没有这张.png") == "res://planets/art/areas/sand_ji_s1/没有这张.png", "没画新图的地方该用原来的")
	for q in town.props:
		if q.shadow and str(q.spec.get("house", "")) == "": ok(q.shadow.texture == null, "%s 的旧影子还在" % q.spec.id)
	ok(a.touches[0].tex.resource_path.begins_with("res://planets/art/newlook/"), "碎瓦坡的草和罐子还是旧图")
	# 走近集市：远处的小集市淡掉，底下垫的那张没有它，贴在上面的牛车不跟着淡
	var i_sand: int = a.backdrop.spec.layers.find_custom(func(l): return l.has("fade_x"))
	var sand: Sprite2D = a.backdrop.pics[i_sand]
	for q in [["sand_tukeng/瓜地口", 1.0], ["sand_ganji/沟东沿", 0.0], ["sand_ganji/路西头", 1.0]]:
		main.enter_at(q[0])
		main.snap_cam()
		await f(5)
		ok(absf(sand.self_modulate.a - q[1]) < 0.01 and sand.modulate.a == 1.0 and a.backdrop.a == 1.0, "%s 远处的小集市露 %.2f，该是 %.0f" % [q[0], sand.self_modulate.a, q[1]])
	# 从飞船跑到瓜地：图都在露脸之前读好
	main.enter_at("sand_zhenxi/飞船")
	main.snap_cam()
	await f(60)
	s.stats.late = 0
	p.sim = {"right": true, "run": true}
	var x0: float = p.position.x
	for i in 60 * 30:
		await f(1)
		if p.position.x - a.book.home_at.x > 1300.0: break
	p.sim = {}
	ok(p.position.x > x0 + 1500.0 and s.stats.late == 0, "一路跑过去缺图 %d 帧，跑到 %.0f" % [s.stats.late, p.position.x - a.book.home_at.x])
	print("TOWN 新地面：换了 %d 张，跨块的 %d 张" % [swapped.size(), s.wides.size()])

# ---------------------------------------------------------------- 脚底在屏幕上多高
func _foot() -> void:
	var a: Node2D = main.area
	var home: Vector2 = a.book.home_at
	for q in [["sand_zhenxi/飞船", 224], ["sand_zhenxi/装车台左", 224], ["sand_zhenxi/车马店门口", 224], ["sand_zhenxi/沟里", 203], ["下街西口", 203], ["漂姐家门口", 203], ["面铺门口", 203], ["sand_yaopo/窑口", 203], ["sand_yaopo/老窑井脚", 203], ["sand_yaopo/坑西沿", 224], ["sand_yaopo/旧土洞东", 203], ["sand_tukeng/坑底", 203], ["sand_tukeng/瓜地口", 224],
			["sand_ganji/路西头", 224], ["sand_ganji/沟东沿", 224], ["sand_ji_s2/糖铺门口", 203], ["sand_ji_x3/驴坡脚", 203], ["sand_qu_s1/上西口", 203]]:
		main.enter_at(q[0])
		main.snap_cam()
		await f(30)
		var want: float = q[1]
		ok(absf(a.foot_at(p.position) - want) < 0.6, "%s 脚底该在 %d，是 %.1f" % [q[0], want, a.foot_at(p.position)])
		var free: Rect2 = a.cam_box(p.position)
		var y: float = p.position.y - want
		if y > free.position.y and y < free.end.y - 270.0: ok(absf(p.position.y - main.cam_pos.round().y - want) <= 1.5, "%s 人在屏幕上的高度是 %.1f" % [q[0], p.position.y - main.cam_pos.y])
	# 变得有多陡：人挪 1 像素，脚底高度最多跟着变 0.4 像素
	for x in range(-2050, 5600, 5): for y in range(100, 780, 40):
		var at := home + Vector2(x, y)
		var now: float = a.foot_at(at)
		if absf(a.foot_at(at + Vector2(1, 0)) - now) > 0.2 or absf(a.foot_at(at + Vector2(0, 1)) - now) > 0.4: ok(false, "脚底高度在 %s 变得太急" % (at - home))
	# 走过、快走过每一处交界：镜头不跳，比人多挪的不超过 1 像素；停在中间镜头也停得住
	var most := 0.0
	var extra := 0.0
	for way in [["sand_zhenxi/车马店口", 8.0], ["下街西口", -900.0], ["窑口_东", 2700.0], ["sand_yaopo/坑西沿", 2300.0], ["sand_ganji/沟东沿", 5700.0], ["sand_ji_s1/车棚梯脚", 4900.0]]:
		for fast in [false, true]:
			if way[0] == "窑口_东":
				p.place(Vector2(home.x + 2250.0, a.floor_y(home.x + 2250.0, home.y + 250.0, 160.0) - 1.0))
			else: main.enter_at(way[0])
			main.snap_cam()
			await f(20)
			var goal: float = home.x + way[1]
			var dir := signf(goal - p.position.x)
			var cam: Vector2 = main.cam_pos
			var feet := p.position
			var peak := 0.0
			for i in 60 * 12:
				p.sim = {("right" if dir > 0 else "left"): true, "run": fast}
				if not fast: p.sim.erase("run")
				await get_tree().process_frame
				var step: Vector2 = main.cam_pos - cam
				peak = maxf(peak, p.position.distance_to(feet))
				most = maxf(most, step.length())
				extra = maxf(extra, step.length() - peak)
				cam = main.cam_pos
				feet = p.position
				if (goal - p.position.x) * dir <= 0.0: break
			ok((goal - p.position.x) * dir <= 0.0, "从 %s 走不到 %.0f，停在 %s" % [way[0], way[1], p.position - home])
			p.sim = {}
	ok(most <= 6.0 and extra <= 1.0, "镜头一帧挪了 %.1f 像素，比人一帧最多挪的还多 %.1f" % [most, extra])
	p.place(Vector2(home.x - 360.0, a.floor_y(home.x - 360.0, home.y + 400.0, 40.0) - 1.0))
	main.snap_cam()
	await f(60)
	var rest: Vector2 = main.cam_pos
	await f(60)
	ok(main.cam_pos.distance_to(rest) < 0.05 and absf(a.foot_at(p.position) - 213.5) < 8.0, "站在交界中间，镜头自己还在动")
	print("TOWN 交界六处来回：镜头一帧最多挪 %.2f 像素" % most)

# ---------------------------------------------------------------- 走
func _walk() -> void:
	main._cover_test(ID)
	# 屋里的楼板、梯子要真的进了屋才有，留给最后连着走的那一遍
	for i in main.area.floor_paths.size():
		if main.area.floor_paths[i].house != "" or not _here(main.area.floor_paths[i].a): continue
		await main._walk_test(ID, i, false)
		await main._walk_test(ID, i, true)
	for x in main.area.forks: if _here(str(x.node)): await main._fork_test(ID, x)
	for l in main.area.ladders: if l.house == "" and _here(l.a): await main._ladder_test(ID, l)
	# 每一跳：从好几个地方起跳都要跳得到，只有一个准点才跳得上的不算
	for m in main.area.book.moves:
		if m.how != "jump" or not _here(m.a): continue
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
	if slice.x > 0 or where == "gou": from = names.filter(func(n): return _here(n.trim_prefix(ID + ".")))[0].trim_prefix(ID + ".")
	await main._every_edge_test("sand", g, "%s.%s" % [ID, from], func(from: String, _e): return _here(from.trim_prefix(ID + ".")))

# ---------------------------------------------------------------- 像真人一样上下台阶和梯子
## 每道台阶、每架梯子的两头，按得早、按得晚、只按 ↑ / ↓、快走、跳着来，都要到得了那一头。
## 只按左右照旧从台阶前面走过去；松手就停；台阶上跳起来落回台阶，按着 ↓ 跳能穿下去。脚不许一下子挪很远
var _skips := {}
var _tries := 0
func _climbs() -> void:
	var a: Node2D = main.area
	var seen := {}
	var turn := [0]                              # 凉沟的台阶挤在一块里，按块切不匀：一头台阶、一架梯子轮着分
	var mine := func(n: String) -> bool:
		if where != "gou": return _named(n)
		if place_of(n.get_slice("/", 0)) != where: return false
		turn[0] += 1
		return (turn[0] - 1) % slice.y == slice.x
	var n := 0
	for c in a._steps_at.values(): for s in c:
		var tag := "%d%s" % [s.path, s.key]
		if seen.has(tag) or not s.stairs: continue
		seen[tag] = true
		if not mine.call(a.book.blocks[a.floor_paths[s.path].block].id + "/"): continue
		n += 1
		await _climb_step(s)
	for l in a.ladders:
		if l.house != "" or l.kind != "ladder" or not mine.call(l.a): continue
		for key in ["up", "down"]: await _climb_ladder(l, key)
	print("TOWN 台阶 %d 头、梯子，一共试了 %d 趟；没试的 %s" % [n, _tries, _skips])

## 从 at 往 dir 那边，最多退 want 像素还走得到的地方有多远
func _room_for(idx: int, at: Vector2, dir: int, want: int) -> int:
	var y := at.y
	for i in range(1, want + 1):
		var was := y
		y = main.area.floor_y(at.x + dir * i, y, 3.0)
		if not main.area.floors_at(at.x + dir * i).any(func(q): return absf(q - was) <= 3.0): return i - 1
	return want

## 从 at 往 dir 那边沿着地走 n 像素，那儿地有多高
func _ground(at: Vector2, dir: int, n: int) -> float:
	var y := at.y
	for i in range(1, n + 1): y = main.area.floor_y(at.x + dir * i, y, 3.0)
	return y

func _stand(x: float, y: float) -> void:
	p.sim = {}
	main.area.release_forks()
	p.place(Vector2(x, y - 200.0))               # 先离开：上一趟关着的路要等一帧才真的开
	await f(2)
	p.place(Vector2(x, main.area.floor_y(x, y, 40.0) - 1.0))
	p.lift = 0.0
	await f(10)

## 走一趟。go = 每帧按什么键（参数是第几帧）；到 to 附近算到。返回 "" 或者哪里不对
func _trip(go: Callable, to: Vector2, frames: int, jumps := false) -> String:
	_tries += 1
	var was: float = p.position.y + p.sink + p.lift
	var why := ""
	var off := 0
	for i in frames:
		p.sim = go.call(i)
		await f(1)
		if p.state == "air": off += 1
		var now: float = p.position.y + p.sink + p.lift
		var limit: float = 9.0 + absf(p.velocity.x) / 60.0 * 1.8 + (8.0 if p.state != "ground" else 0.0)
		if absf(now - was) > limit and why == "": why = "脚一下子挪了 %.1f 像素，在 %s" % [now - was, p.position.round()]
		if not jumps and p.state == "air" and p.drop_t > 0.0 and why == "": why = "当成从平台落下去了，在 %s" % p.position.round()
		was = now
		if p.state != "climb" and absf(p.feet().y - to.y) <= 4.0 and absf(p.position.x - to.x) <= 14.0: break
		if i > 20 and p.state == "ground" and p.sim.is_empty() == false and absf(p.feet().y - to.y) <= 6.0 and absf(p.position.x - to.x) <= 34.0 and absf(p.velocity.x) < 1.0: break      # 快走刹车刹过了一点
		if i > 20 and main.area.is_stairs(p.on_path) and absf(p.velocity.x) < 1.0 and p.position.distance_to(to) <= 24.0: break      # 到的地方还接着一道台阶，刹过了一点就在那道上
		if i == frames - 1: why = "没到，人在 %s %s，速度 %d，%d 帧里离地 %d 帧" % [p.position.round(), p.state, p.velocity.x, frames, off]
	p.sim = {}
	await f(14)
	if why == "" and p.state != "ground": why = "到了又掉下去，人在 %s" % p.position.round()
	return why

func _skip(why: String) -> void: _skips[why] = int(_skips.get(why, 0)) + 1

func _climb_step(s: Dictionary) -> void:
	var a: Node2D = main.area
	var fp: Dictionary = a.floor_paths[s.path]
	var to: Vector2 = a.step_end(s.path, s.key)
	var way := "right" if s.dir > 0 else "left"
	var name := "台阶 %s→%s 从 %s 那头按 %s" % [fp.a, fp.b, s.pos.round(), s.key]
	var frames := int(absf(to.x - s.pos.x) / 150.0 * 60.0 * 1.7) + 150
	for side in [-1, 1]:                          # 只按 ↑ / ↓，站在这一头的两边
		for far in [35, 12, 0]:
			if far == 0 and side > 0: continue
			var x: float = s.pos.x + side * far
			if _room_for(-1, s.pos, side, far) < far and side != s.dir: _skip("那一边没有地"); continue
			await _stand(x, _ground(s.pos, side, far))
			var pick: Dictionary = a.step_near(p.feet(), p.on_path, s.key, p.facing)
			var on: bool = p.on_path == s.path
			if not on and (pick.is_empty() or pick.path != s.path) or a.is_stairs(p.on_path) and not on or not a.ladder_near(p.feet(), p.on_path, -1 if s.key == "up" else 1, 40.0).is_empty(): _skip("旁边有更近的台阶或梯子"); continue
			if not on: ok(main.hint_text().contains(main.word("hint_stair" + ("_up" if s.key == "up" else ""))), "%s 站在 %d 没有提示：%s" % [name, side * far, main.hint_text()])
			var why := await _trip(func(_i): return {s.key: true}, to, frames)
			ok(why == "", "%s 站在 %d 只按这一个键：%s" % [name, side * far, why])
	var room := _room_for(-1, s.pos, -s.dir, 170)
	var fork: Dictionary = {}
	for x in a._near(a._forks_at, s.pos.x): if s.path in x.paths and x.pos.distance_to(s.pos) < 1.0 and x.dir == s.dir: fork = x
	if room < 56: _skip("没有助跑的地方")
	elif not fork.is_empty():
		for run in [false, true]:
			for early in [40, 20, -20]:
				for jump in [false, true]:
					if jump and early != 20: continue
					var hop: int = 30 if s.key == "up" else 110 if run else 70      # 往下的要早点跳，正好落在台阶口
					if jump and room < hop + 45: _skip("跳着来的没有助跑"); continue
					if jump and absf(_ground(s.pos, -s.dir, 60) - s.pos.y) > 12.0: _skip("助跑是坡，跳多远说不准"); continue
					if early > 0 and a._near(a._ladders_at, s.pos.x).any(func(l): return (s.pos.x - l.bottom.x) * s.dir > 0.0 and (s.pos.x - l.bottom.x) * s.dir < 48.0 and absf((l.bottom.y if s.key == "up" else l.top.y) - s.pos.y) < 12.0): _skip("台阶前面紧挨着梯子，先碰到梯子"); continue
					var off := mini(room - 4, 160 if jump else 104)
					await _stand(s.pos.x - s.dir * off, _ground(s.pos, -s.dir, off))
					var near: Dictionary = a.fork_ahead(s.pos - Vector2(s.dir * 6.0, 0), -1, s.dir, s.key)
					if near.get("fork", -1) != fork.i: _skip("前后还有别的岔口"); continue
					var st := {"hit": false, "n": 0}
					var why := await _trip(func(_i):
						var k := {way: true, "run": run}
						if (s.pos.x - p.position.x) * s.dir <= early: st.hit = true
						if st.hit: st.n += 1
						if st.hit and (early < 0 or st.n < 6): k[s.key] = true      # 早按的那几趟，点一下就松手
						if jump and (s.pos.x - p.position.x) * s.dir <= hop and p.position.x * s.dir < s.pos.x * s.dir + 20.0:
							k["jump"] = true
							if (s.pos.x - p.position.x) * s.dir <= 50.0: k[s.key] = true
						if (to.x - p.position.x) * s.dir < 8.0: k.erase(way)
						return k, to, frames, jump)
					ok(why == "", "%s %s走，离 %d 才按%s：%s" % [name, "快" if run else "", early, "、跳着来" if jump else "", why])
		var flat := -1                             # 只按左右：从台阶前面走过去
		for i in fork.paths: if i != s.path and (flat < 0 or absf(fork.slopes[fork.paths.find(i)]) < absf(fork.slopes[fork.paths.find(flat)])): flat = i
		if absf(fork.slopes[fork.paths.find(flat)]) < absf(fork.slopes[fork.paths.find(s.path)]):
			await _stand(s.pos.x - s.dir * mini(room - 4, 104), _ground(s.pos, -s.dir, mini(room - 4, 104)))
			for i in 90:
				p.sim = {way: (p.position.x - s.pos.x) * s.dir < 34.0}
				await f(1)
			ok(p.on_path != s.path, "%s 只按左右也走上台阶了，人在 %s" % [name, p.position.round()])
	# 走到一半松手就停；跳起来落回台阶；按着 ↓ 跳就穿下去
	var mid := lerpf(s.pos.x, to.x, 0.5)
	if s.key == "down" or absf(to.x - s.pos.x) < 90.0: return
	p.sim = {}
	a.release_forks()
	p.place(Vector2(mid, a.path_y(s.path, mid, s.pos.y) - 2.0))
	await f(12)
	if p.on_path != s.path: _skip("半腰被别的路挡着"); return
	p.sim = {"up": true}
	await f(6)
	p.sim = {}
	await f(20)
	var at := p.position
	ok(at.y < a.path_y(s.path, mid, s.pos.y) and absf(at.x - mid) < 40.0, "%s 半腰点一下 ↑，人在 %s" % [name, at])
	await f(20)
	ok(p.position.distance_to(at) < 0.6, "%s 松手没停住" % name)
	p.sim = {"jump": true}
	await f(10)
	p.sim = {}
	await until(func(): return p.state == "ground", 2.0)
	ok(p.on_path == s.path, "%s 半腰原地跳，没落回台阶，人在 %s" % [name, p.position.round()])
	if a.floor_below(p.feet()):
		at = p.position
		p.sim = {"jump": true, "down": true}
		await f(4)
		p.sim = {}
		await f(4)
		await until(func(): return p.state == "ground", 3.0)
		ok(p.on_path != s.path and p.position.y > at.y + 10.0, "%s 按着 ↓ 跳，没穿下去，人在 %s" % [name, p.position.round()])

func _climb_ladder(l: Dictionary, key: String) -> void:
	var a: Node2D = main.area
	var from: Vector2 = l.bottom if key == "up" else l.top
	var to: Vector2 = l.top if key == "up" else l.bottom
	if not l.get("bottom_floor" if key == "up" else "top_floor", true): return
	var name := "梯子 %s↔%s 按 %s" % [l.a, l.b, key]
	var frames := int(absf(to.y - from.y) / 72.0 * 60.0 * 1.4) + 150
	var d := -1 if key == "up" else 1
	for side in [-1, 1]:
		var room := _room_for(-1, from, side, 100)
		if room < 24: _skip("梯子那一边没有地"); continue
		var far := mini(35, room - 4)
		await _stand(from.x + side * far, _ground(from, side, far))
		var got: Dictionary = a.ladder_near(p.feet(), p.on_path, d, 40.0)
		var s: Dictionary = a.step_near(p.feet(), p.on_path, key, p.facing)
		if key == "up" and town.door_at(p.feet()) != "": _skip("按键的地方正好是门口")
		elif got.is_empty() or got.ladder != l or a.is_stairs(p.on_path) or key == "down" and a.is_platform(p.on_path) or not s.is_empty() and absf(s.pos.x - p.position.x) < far: _skip("旁边有更近的，或者 ↓ 是落下平台")
		else:
			var why := await _trip(func(_i): return {key: true}, to, frames)
			ok(why == "", "%s 站在 %d 只按这一个键：%s" % [name, side * far, why])
		if room < 60: _skip("梯子没有助跑的地方"); continue
		var way := "left" if side > 0 else "right"
		if not a.fork_ahead(from + Vector2(side * 20.0, 0), -1, -side, key).is_empty(): _skip("梯子和岔口挨着，左右 + 键是选路"); continue
		for early in [40, 20, -20]:
			if key == "down" and a.is_platform(p.on_path): _skip("平台上走着按 ↓"); break
			if early < 0 and _room_for(-1, from, -side, 60) < 60: _skip("梯子过去没有地"); continue
			var by := Vector2(from.x + side * early, _ground(from, side, early) if early > 0 else _ground(from, -side, -early))
			if key == "up" and town.door_at(by) != "" or key == "down" and town.way_out(by) != "": _skip("按键的地方正好是门口"); continue
			await _stand(from.x + side * mini(room - 4, 90), _ground(from, side, mini(room - 4, 90)))
			var st := {"hit": false, "up": false}
			var why := await _trip(func(_i):
				if (p.position.x - from.x) * side <= early: st.hit = true
				if p.state == "climb": st.up = true
				var k := {} if st.up else {way: true}
				if st.hit: k[key] = true
				return k, to, frames)
			ok(why == "", "%s 走着，离 %d 才按：%s" % [name, early, why])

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
				var walks: bool = p.down_does() in ["stair", "fork"]      # 台阶口：按住就自己走下去
				p.sim = {"down": true}
				await f(3)
				if not walks: p.sim = {}
				if p.state == "climb": p.sim = {"down": true}
				await until(func(): return p.state == "ground" and p.position.y > from.y + 8.0, 6.0)
				p.sim = {}
				await f(6)
				# 台阶上下两段接头的地方，脚后跟会搭在下半段上：那是能走下去的台阶，也算下得来
				var stairs: bool = walks and p.position.y > from.y + 3.0 or a.floor_paths.any(func(q): return q.kind == "stairs" and p.position.distance_to(q.points[-1]) < 10.0)
				# 分岔口和打叉的地方：换到低的那条上了，高低只差一点点
				if p.on_path != i and p.on_path >= 0 and a.floor_paths[p.on_path].kind != "platform": stairs = true
				ok(p.state == "ground" and (stairs or p.position.y > from.y + 8.0), "站在 %s→%s x=%d 按 ↓ 下不来，人在 %s" % [fp.a, fp.b, x, p.position.round()])
			x += 24.0
	print("TOWN 高处站了 %d 个地方，都下得来" % n)

# ---------------------------------------------------------------- 进出屋
func _rooms() -> void:
	var lamps: Array = main.area.gou._lamps.map(func(i): return i.node) if main.area.gou else []      # 凉沟墙上傍晚才亮的灯，晌午本来就不画
	var whole := func(h: Dictionary) -> bool: return h.walls.all(func(w): return w in lamps or w.visible and w.modulate.a == 1.0)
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
			ok(h.open == 0.0 and whole.call(h), "%s 没人进去，前墙应该在" % id)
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
			ok(not h.inside and h.open == 0.0 and whole.call(h), "%s 出来以后前墙没恢复（%.2f）" % [id, h.open])
	if where in ["qu", "ji", "gou"]: return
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
	ok(await until(func(): return g.state == g.CALM and g.position.x >= g.home.x and g.position.x <= g.home.y, 12.0), "看守没回到原位")
	# 躲着就认不出：趁他看别处进去躲好，等他看过来
	p.place(Vector2(float(h.spec.enter), r[3] - 3.0))
	await f(12)
	await until(func(): return g.step == g.TALLY and g._st < 0.1, 12.0)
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

## 同一个交点，走后面的路要被挡住，走屋顶必须在前。停下来再走也不能换层。
func _kiln_crossings() -> void:
	var a: Node2D = main.area
	var origin: Vector2 = a.v(a.nodes[Y+"窑口"]) - Vector2(338,662)
	for route in [
			["上街东口",210,312,274,"down","up",int(a.stream.z_of.lower)-1],
			["窑棚顶左",209,340,274,"right","left",a.chen_z],
			["坯棚门口",912,1040,989,"right","left",int(a.stream.z_of.main)],
			["窑背脚",911,989,966,"right","left",a.chen_z]]:
		var idx: int = a.floor_paths.find_custom(func(fp): return fp.a == a.key(Y+route[0]))
		ok(idx >= 0, "找不到窑坡的路 "+route[0])
		if idx < 0: continue
		for reverse in [false,true]:
			var x: float = origin.x + route[2 if reverse else 1]
			var end: float = origin.x + route[1 if reverse else 2]
			var key: String = route[5 if reverse else 4]
			for fast in [false,true]:
				await _stand(x,a.path_y(idx,x,origin.y))
				main.snap_cam()
				var keys := {key:true, "run":fast}
				var why := ""
				var pause_pending: bool = not fast
				for i in 150:
					p.sim = keys
					await f(1)
					if pause_pending and absf(p.position.x - origin.x - route[3]) < 3:
						p.sim = {}
						await f(12)
						pause_pending = false
					if p.on_path != idx or p.z_index + look.z_index != route[6]:
						why = "在 %s 换到 %s，画层 %s" % [p.feet()-origin,p.on_path,p.z_index + look.z_index]
						break
					if (p.position.x - end) * (-1 if reverse else 1) >= -5: break
					if i == 149: why = "没走到"
				p.sim = {}
				ok(not pause_pending and why == "", "窑坡 %s 按 %s 快走 %s %s" % [route[0],key,fast,why])

	# 从后面起跳，落在前面的顶上，再按下回到原路。
	for pair in [["上街东口","窑棚顶左",282],["坯棚门口","窑背脚",983]]:
		var rear: int = a.floor_paths.find_custom(func(fp): return fp.a == a.key(Y+pair[0]))
		var x: float = origin.x + pair[2]
		await _stand(x,a.path_y(rear,x,origin.y))
		main.snap_cam()
		await f(8)
		ok(p.on_path == rear and look.z_index < 0, "没站到后面 "+pair[0])
		_kiln_shadow(true,pair[0])
		p.sim = {"jump":true}
		await f(24)
		p.sim = {}
		await f(32)
		ok(p.on_path >= 0 and a.floor_paths[p.on_path].a == Y+pair[1] and look.z_index == 0, "没跳上 "+pair[1])
		_kiln_shadow(false,pair[1])
		await _press_once("down",15)
		ok(p.on_path == rear and look.z_index < 0, "没落回 "+pair[0])
		_kiln_shadow(true,pair[0]+"落回")
		if main.air.sun and look.has_method("hide_now"):
			look.hide_now()
			await f(100)
			ok(look.disguised(), "后面没变身 "+pair[0])
			_kiln_shadow(true,pair[0]+"伪装")
			look.cancel_hide()

## 查实际画出的脚影。只查角色的 z 会漏掉太阳单独绘制的投影。
func _kiln_shadow(behind: bool, where_: String) -> void:
	var sun: Node2D = main.air.sun
	if not sun: return
	sun.rec = []
	sun._shadows(sun._cam())
	var pad: Node2D = sun._rear.get(sun._flat)
	var drawn: bool = pad != null and sun.rec.any(func(r): return r[0] == pad.get_canvas_item())
	sun.rec = null
	ok(drawn == behind and (not behind or pad.z_index == p.z_index + look.z_index), "脚影层错了 "+where_)

## --towntest=joins。由合图后的真实接头取点，覆盖没写同名节点的街界。
func _joins() -> void:
	var a: Node2D = main.area
	if a.gou: main.open_up("lg_sluice")
	await f(3)
	for name in a.book.welds.values():
		var joint: Vector2 = a.v(a.nodes[name])
		var sides := {}
		for i in a.floor_paths.size():
			var road: Dictionary = a.floor_paths[i]
			if name not in [road.a, road.b]: continue
			var start: bool = road.a == name
			var points: Array = road.points
			ok(points[0 if start else -1] == joint, "%s 碰撞线没接上" % name)
			var dx: float = points[-1 if start else 0].x - joint.x
			var side := signi(roundi(dx))
			if side == 0 or sides.has(side): continue
			var x := joint.x + side * minf(24.0, absf(dx))
			sides[side] = Vector2(x, a.path_y(i, x, joint.y))
		ok(sides.has(-1) and sides.has(1), "%s 街面没有左右接通" % name)
		if not sides.has(-1) or not sides.has(1): continue
		for side in [-1, 1]:
			var src: Vector2 = sides[-side]
			await _stand(src.x, src.y)
			main.snap_cam()
			var keys := {("right" if side > 0 else "left"): true, "run": true}
			var why := await _trip(func(_i): return keys, sides[side], 65)
			ok(why == "" and (p.position.x - joint.x) * side > 0, "%s 方向 %d %s" % [name, side, why])
	print("JOINS 街界 ", a.book.welds.size())
	var count := 0
	for link in a.book.paths:
		if "~" not in str(link.get("uid", "")): continue
		count += 1
		for rev in [false, true]:
			var src: Vector2 = a.v(a.nodes[link.b if rev else link.a])
			var dst: Vector2 = a.v(a.nodes[link.a if rev else link.b])
			await _stand(src.x, src.y)
			main.snap_cam()
			var keys := {}
			if link.kind == "ladder": keys["up" if dst.y < src.y else "down"] = true
			else:
				keys["left" if dst.x < src.x else "right"] = true
				keys.run = true
				if link.kind == "stairs": keys["up" if dst.y < src.y else "down"] = true
			var why := await _trip(func(_i): return keys, dst, int(src.distance_to(dst)) + 120)
			ok(why == "", "%s 反向 %s %s" % [link.uid, rev, why])
	print("JOINS 跨块通路 ", count)
	if not a.gou: return
	# 暗室上层的梯口紧贴画面顶端。短牌靠侧边，长牌在脚下。
	for width in [110, 172, 410]:
		var feet := Vector2(280, 69)
		var size := Vector2(width, 19)
		var badge := Rect2(main.focus._badge_at(feet - Vector2(0, 70), size, feet, 62, main.VIEW), size)
		ok(Rect2(Vector2.ZERO, main.VIEW).encloses(badge) and not badge.intersects(a.stream.player_box(feet)), "桥墩梯顶的字牌压住帽子或越界")
	main.enter_at("sand_lg_yao/姥姥家顶右")
	main.snap_cam()
	await f(12)
	var vines: Node = a.get_node("凉沟的藤")
	var nest: Array = vines._layers["近"].vines.filter(func(g): return g.d.name == "鸟窝")
	ok(nest.size() == 1 and nest[0].seen and nest[0].alpha < 0.1, "姥姥家梯口的鸟窝挡人")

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
	# 地图的两头：走到头停住，挡着她的是画出来的东西
	for e in [[Z + "西边", "left", "sand_lan_xi"], ["sand_ji_s5/东口", "right", "sand_lan_dong"]]:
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
		ok(p.state == "ground" and gap < 24.0, "地图两头的 %s 停在离挡路的东西 %d 像素的地方" % [e[0], gap])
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

## 出镇往东一口气跑：赶集路、集市的街面、东岸，再从河床跑一趟
func _long() -> void:
	var a: Node2D = main.area
	for n in [T + "东边", "sand_ganji/路东头"]:
		var k: String = a.key(n)
		var sides := {}
		for fp in a.floor_paths: if k in [fp.a, fp.b]: sides[fp.points[0].x + fp.points[-1].x > a.nodes[k][0] * 2.0] = true
		ok(sides.size() == 2, "接头 %s 只有一边有路" % n)
	var lines := [[T + "东边", "sand_ji_s5/东口"], ["sand_ji_s5/东口", T + "东边"], [_spot("坡脚"), _spot("东坡脚")], [_spot("东坡脚"), _spot("坡脚")]]
	for i in lines.size(): if i % slice.y == slice.x: await _line(a.key(lines[i][0]), a.key(lines[i][1]), "")
	print("TOWN 陶瓦镇东边到集市东口、河床一头到另一头，都一口气跑通")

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
	# 井口的光：晌午在正下面，早上往右、下午往左，傍晚没有；走进去人变亮。新画面里短井盖住了，只剩地上一片碎光，光柱看深井的
	var short: Vector2 = pos.call("sand_qu_x1/短井脚")
	var foot: Vector2 = pos.call("sand_qu_x2/深井脚") if u.painted else short
	p.place(foot + Vector2(-140, -2))
	main.snap_cam()
	await f(4)
	for t in [["morning", 34.0], ["noon", 0.0], ["afternoon", -34.0]]:
		main.set_part(t[0])
		await f(2)
		await get_tree().process_frame
		ok(u.light_at(foot + Vector2(t[1], -14)) > 0.3, "%s 井底下没有光" % t[0])
		if t[1] != 0.0: ok(u.light_at(foot + Vector2(-t[1], -14)) == 0.0, "%s 的光没斜" % t[0])
	main.set_part("evening")
	await f(2)
	await get_tree().process_frame
	ok(u.light_at(short + Vector2(0, -14)) == 0.0 and u.light_at(u.at + Vector2(2150, 780)) > 0.5, "傍晚应该只剩灯")
	main.set_part("noon")
	p.place(foot + Vector2(-140, -2))
	main.snap_cam()
	await f(60)
	var dim: float = look.modulate.r
	var sunny: bool = main.air and main.air.sun_at(p.position)      # 太阳光管的块里，人多亮在着色器里，modulate 固定是 1，改问太阳光这儿照不照得到
	var beam := func() -> bool: return main.air.sun.in_beam(p.position - Vector2(0, 14) - main.air.sun.home)
	if sunny: ok(not beam.call(), "光外头也算照着")
	p.place(foot + Vector2(-24, -2))
	await f(60)
	if sunny: ok(beam.call() and look.modulate.r == 1.0, "走进光里没照着，或者又压暗了一遍（%.2f）" % look.modulate.r)
	else: ok(look.modulate.r > dim + (0.04 if u.painted else 0.1), "走进光里人没变亮（%.2f → %.2f）" % [dim, look.modulate.r])
	# 变身以后跟着旁边一起暗，不然一眼就认出来。新画面里东西的图本来就画暗了，不再压
	p.place(short + Vector2(-140, -2))
	await f(40)
	if await _once("暗处"):
		await f(40)
		ok(absf(look.modulate.r - (1.0 if u.painted else 1.0 - u.dark_at(p.position - Vector2(0, 14)))) < 0.08, "暗处变了身还亮着（%.2f）" % look.modulate.r)
		await _leave()
	# 每只盆：坐上去不管，一路漂到渠尾自己下来，一路图都在、盆和人不跳
	var st: Node2D = a.stream
	for b in u.boats.duplicate():
		p.sim = {}
		var y: float = u.at.y + u._y(u.spec.tub.path, b.home)
		var stop: float = u._end(b)                               # 泉眼那只：闸关着，漂到闸前就到头了
		p.place(Vector2(u.at.x + b.home + 10, a.floor_y(u.at.x + b.home + 10, y - 14.0, 26.0) - 2.0))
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
		ok(not u.riding() and p.state == "ground" and absf(p.position.x - u.at.x - stop) < 70.0, "从 x=%d 漂下来停在 %s" % [b.home, p.position - u.at])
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
	print("TOWN 暗渠：光和暗对；%d 只盆都漂得到头；半路 %d 处都下得来" % [u.boats.size(), n])

func where_is(n: String) -> String:
	return place_of(n.get_slice("/", 0))

# ---------------------------------------------------------------- 集市：换层、三条路
## 三条路从西口到东口：中间不许踩上街面（桥洞那条连河床也不许踩）
const WAYS := {
	"棚顶": ["西口", "车棚梯脚", "车棚梯顶", "桥头棚右", "糖铺顶左", "布庄顶左", "罐子铺顶左", "鼓楼梯脚", "鼓楼顶右", "客栈顶右", "粮行顶左", "小板车棚右", "东桥头岔", "东口"],
	"桥洞": ["西口", "桥头岔", "坡中台", "剃头摊东", "木廊一中", "折中", "台阶中台", "木廊二东", "驴坡顶", "茶馆台阶脚", "东坡中台", "东桥头岔", "东口"],
	"河床": ["西口", "桥头岔", "坡中台", "坡脚", "牲口市口", "水井", "驴坡脚", "旧货滩东", "东坡脚", "东坡中台", "东桥头岔", "东口"]}

## 集市的地方叫什么名字，换成大地图里的编号（两块接上的地方只留一个名字，按位置找）
func _spot(n: String) -> String:
	for b in main.area.book.blocks:
		if not str(b.id).begins_with("sand_ji_"): continue
		var w: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://planets/art/areas/%s/walk.json" % b.id))
		if not w.nodes.has(n): continue
		var at: Vector2 = b.rect.position + main.area.v(w.nodes[n])
		for k in main.area.nodes: if main.area.v(main.area.nodes[k]).distance_to(at) < 9.0: return k
	return ""

func _layer(i: int) -> String:
	var fp: Dictionary = main.area.floor_paths[i]
	var b := str(main.area.book.blocks[fp.block].id)
	if fp.house != "" or not b.begins_with("sand_ji_"): return ""
	var y: float = (fp.points[0].y + fp.points[-1].y) / 2.0 - main.area.book.blocks[fp.block].rect.position.y
	if fp.kind == "stairs": return "台阶"
	if "_s" in b: return "街面" if fp.kind == "walk" else "桥洞" if y > 680.0 else "棚顶"
	if "x5" in b: return "菜窖"
	return "桥洞" if fp.kind == "platform" else "水窖" if y > 700.0 else "河床"

func _ways() -> void:
	var a: Node2D = main.area
	var g: Dictionary = main._graph(ID)
	var on := {}                              # 地方 → 它在哪几层
	for i in a.floor_paths.size():
		var l := _layer(i)
		if l != "": for n in [a.floor_paths[i].a, a.floor_paths[i].b]: on.get_or_add(n, {})[l] = true
	# 每一层、每一屏（她左右各 240）都有换层的地方：梯子、台阶、跳上去；平台按 ↓ 到处都行，不算进来
	var doors := {}
	for l in a.ladders: for e in [[l.a, l.top.x], [l.b, l.bottom.x]]: for k in on.get(e[0], {}): doors.get_or_add(k, []).append(e[1])
	for i in a.floor_paths.size():
		var fp: Dictionary = a.floor_paths[i]
		if fp.kind == "stairs": for e in [[fp.a, fp.points[0].x], [fp.b, fp.points[-1].x]]: for k in on.get(e[0], {}): doors.get_or_add(k, []).append(e[1])
	for m in a.book.moves:
		if m.how != "jump" or not on.has(m.a) or not on.has(m.b) or on[m.a].keys().any(func(k): return on[m.b].has(k)): continue
		for e in [[m.a, m.fx], [m.b, m.tx]]: for k in on[e[0]]: doors.get_or_add(k, []).append(e[1])
	for want in ["街面", "桥洞", "河床", "棚顶"]:
		var worst := [0.0, 0.0]
		for i in a.floor_paths.size():
			if _layer(i) != want: continue
			var x: float = minf(a.floor_paths[i].points[0].x, a.floor_paths[i].points[-1].x)
			while x <= maxf(a.floor_paths[i].points[0].x, a.floor_paths[i].points[-1].x):
				var near: float = doors.get(want, []).map(func(d): return absf(d - x)).min()
				if near > worst[0]: worst = [near, x]
				x += 10.0
		ok(worst[0] <= 240.0, "%s 站在 x=%d，最近的换层口要走 %d 像素，一屏里看不到" % [want, worst[1], worst[0]])
		print("TOWN %s：离换层的口子最远 %d 像素" % [want, worst[0]])
	for name_ in WAYS:
		if WAYS.keys().find(name_) % slice.y != slice.x: continue
		var stops: Array = WAYS[name_].map(_spot)
		main.enter_at(stops[0])
		main.snap_cam()
		await f(30)
		var at: String = stops[0]
		var good := true
		var n := 0
		for i in range(1, stops.size()):
			# 中间几段只许走自己这一层的地方
			var lim := {}
			for from in g:
				var ls: Dictionary = on.get(from.get_slice(".", 1), {})
				var bad: bool = ls.has("街面") or (name_ == "桥洞" and ls.has("河床"))
				if not bad or from == ID + "." + at or from == ID + "." + stops[i] or i <= 1 or i >= stops.size() - 2: lim[from] = g[from]
			var back: Dictionary = main._reach(lim, ID + "." + at)
			var to: String = ID + "." + stops[i]
			if not back.has(to):
				ok(false, "%s：从 %s 到 %s 不踩街面走不过去" % [name_, at, stops[i]])
				good = false
				break
			var steps := []
			while not back[to].is_empty():
				steps.push_front(back[to][1])
				to = back[to][0]
			for e in steps:
				n += 1
				good = await main._travel(e)
				ok(good, "%s：走到 %s 卡住了，人在 %s" % [name_, e.to, p.position.round()])
				if not good: break
			if not good: break
			at = stops[i]
		if good: print("TOWN %s：从西口走到东口，%d 步，走通了" % [name_, n])

# ---------------------------------------------------------------- 集市：摊子、路人
func _market() -> void:
	var a: Node2D = main.area
	var c: Node2D = a.crowds[0]
	var at := func(n: String) -> Vector2: return a.v(a.nodes[n])
	var stalls: Array = town.props.filter(func(q): return q.spec.has("when"))
	var shut := {}
	for q in stalls: shut.get_or_add(str(q.spec.id).get_file().trim_suffix("_收"), []).append(q)      # 名字前面带着块名
	ok(main.newlook or shut.size() == 30, "该有 30 个摊子，现在 %d" % shut.size())
	# 新画面：十九张摊子的货是跨块的图（when）；换段的时候慢慢出来、慢慢没有。旧摊子都让开了
	var goods: Array = a.stream.wides.filter(func(w): return w.spec.has("when"))
	var kinds := {}          # 会晃的摊子拆成两张：不动的架子、挂着的
	for w in goods: kinds[w.spec.layer] = true
	ok(kinds.size() == (19 if main.newlook else 0), "新摊子该有 19 张，现在 %d" % kinds.size())
	if main.newlook: for n in ["卖布的", "卖伞的", "灯笼", "板车上的瓜"]: ok(not shut.has("摊_" + n), "旧的 %s 还叠着" % n)
	# 桥底下五个摊子原来没有收摊的样子，新画面才有（sand_new.json 的 more）
	for n in ["地上一块布", "代写信的窗口", "牛和羊", "草药担子", "旧货布一"]:
		var two: Array = shut.get("摊_" + n, [])
		ok(two.size() == (2 if main.newlook else 1), "摊_%s 该有 %d 张，有 %d" % [n, 2 if main.newlook else 1, two.size()])
		if two.size() == 2: for part in ["morning", "noon", "afternoon", "evening"]: ok((part in two[0].spec.when) != (part in two[1].spec.when), "摊_%s %s 两张都在或者都不在" % [n, part])
	# 站在街上，那把大伞不许停在半透明
	if main.newlook:
		p.place(at.call("sand_ji_s3/伞架右") - Vector2(0, 2))
		main.snap_cam()
		await until(func(): return not a.stream.busy(), 6.0)
		p.place(at.call("sand_ji_s3/下货口") - Vector2(0, 2))
		main.snap_cam()
		await f(3)
		for w in a.stream.wides: if str(w.path).get_file() == "前景_伞_动.png": ok(w.a == 1.0, "街上那把伞露了 %.2f" % w.a)
	var tinted := 0
	# 四段：开着的那张和收了的那张不会一起出现，图都换对了，换的时候人不动
	for part in ["morning", "noon", "evening", "afternoon"]:
		for spot in ["sand_ji_s1/水铺梯脚", "sand_ji_s2/活板二", "sand_ji_s3/下货口", "sand_ji_s4/茶馆台阶口", "sand_ji_x3/小井", "sand_ji_x4/旧货滩东"]:
			p.place(at.call(spot) - Vector2(0, 2))
			main.snap_cam()
			await until(func(): return not a.stream.busy(), 6.0)
			if spot == "sand_ji_s1/水铺梯脚":
				await f(10)
				var was := p.position
				main.set_part(part)
				await until(func(): return not a.stream.busy(), 6.0)
				ok(p.position.distance_to(was) < 1.0, "换到 %s 人动了" % part)
			for q in stalls:
				if q.k < 0 or a.stream.blocks[q.k].state != a.stream.ON: continue
				ok((q.node != null) == (part in q.spec.when), "%s 的 %s 图不对" % [part, q.spec.id])
			if not main.newlook: continue
			await until(func(): return goods.all(func(w): return w.open == float(part in w.spec.when) or w.state == a.stream.LOADING or w.state == a.stream.OFF), 3.0)
			for w in goods: if w.node: ok(w.node.visible == (part in w.spec.when and w.a > 0.0), "%s 的 %s 开没开不对" % [part, w.path.get_file()])
			# 傍晚：后排的剪影乘到说好的颜色，比平常那样乘更暗，点着的灯笼不乘
			if part != "evening" or not main.air.on: continue
			await until(func(): return main.air.dusk() == 1.0, 9.0)
			await f(2)
			var lit: Array = main.air.spec["时段"]["evening"]["亮"]
			for w in a.stream.wides:
				if not w.node or not w.spec.has("dusk"): continue
				tinted += 1
				ok(absf(w.node.modulate.r * lit[0] - w.spec.dusk[0]) < 0.01 and absf(w.node.modulate.b * lit[2] - w.spec.dusk[2]) < 0.01, "%s 傍晚的颜色不对" % w.path.get_file())
		var folk: int = main.people.cast.filter(func(e): return e.spec.area.begins_with("sand_ji_")).size()
		print("TOWN %s：开着 %d 个摊，有名字的 %d 个，路人 %d 个" % [part, stalls.filter(func(q): return part in q.spec.when and not str(q.spec.id).ends_with("_收")).size(), folk, c.people.size()])
	ok(tinted > 0 or not main.newlook or not main.air.on, "傍晚一张后排都没看到")
	# 收了摊架子还在：每个棚顶脚下都有画
	for i in a.floor_paths.size():
		var fp: Dictionary = a.floor_paths[i]
		if _layer(i) != "棚顶" or absf(fp.points[0].y - fp.points[-1].y) > 100.0: continue
		var mid: Vector2 = ((fp.points[0] + fp.points[-1]) / 2.0).round()
		p.place(mid - Vector2(0, 2))
		main.snap_cam()
		await until(func(): return not a.stream.busy(), 6.0)
		ok(footed(Vector2i(mid)), "%s→%s 脚下没有画" % [fp.a, fp.b])
	# 路人：脚踩在地上；进了屋，门前的跟着前墙淡掉
	p.place(at.call("sand_ji_s2/糖铺门口") - Vector2(0, 2))
	main.snap_cam()
	await f(20)
	var front := func() -> int: return c._pool.filter(func(s): return s.visible and s.position.x + 36 > c.at.x * 0.0 + 1450.0 and s.position.x + 36 < 1610.0 and s.position.y > 500.0).size()
	ok(front.call() > 0, "糖铺门前该有人")
	p.sim = {"up": true}
	await f(3)
	p.sim = {}
	await f(50)
	ok(front.call() == 0, "进了糖铺，门前还有 %d 个路人挡着" % front.call())
	for q in c.people:
		var y: float = c.at.y + c._y(q.line, q.x0)
		ok(absf(a.floor_y(c.at.x + q.x0, y, 12.0) - y) < 2.0, "路人 x=%d 没踩在地上" % q.x0) if absf(a.floor_y(c.at.x + q.x0, y, 12.0) - y) >= 2.0 else null
	# 下午，警察也在：从西头扫到东头，找最挤的一屏，量画多少东西、一帧多久
	main.patrol_on = true
	main.set_part("afternoon")
	var best := {"n": 0}
	for g in c.spec.flow:                     # 沿着每一段有人的路走一遍
		var x: float = g.a + 40.0
		while x < g.b:
			p.place(c.at + Vector2(x, c._y(g.line, x) - 2.0))
			main.snap_cam()
			await until(func(): return not a.stream.busy(), 6.0)
			await f(12)
			await get_tree().process_frame
			var got := _count()
			if got.n > best.n:
				best = got
				best["at"] = p.position
			x += 120.0
	for w in [["最挤的一屏", best.at], ["没人的一屏（赶集路）", a.v(a.nodes["sand_ganji/沟东沿"])]]:
		p.place(w[1] - Vector2(0, 2))
		main.snap_cam()
		await until(func(): return not a.stream.busy(), 6.0)
		await f(30)
		c.tick_us.clear()
		var us := []
		for i in 400:
			var t := Time.get_ticks_usec()
			await get_tree().process_frame
			us.append(Time.get_ticks_usec() - t)
		us.sort()
		c.tick_us.sort()
		var got := _count()
		print("TOWN %s %s：路人 %d、有名字的 %d、警察 %d，一共 %d 张图；一帧 CPU 中位数 %.2f 毫秒、最慢的 1%% %.2f 毫秒，其中路人 %.2f 毫秒" % [w[0], (w[1] - c.at).round(), got.crowd, got.folk, got.police, got.n, us[200] / 1000.0, us[396] / 1000.0, c.tick_us[c.tick_us.size() / 2] / 1000.0])
		if w[0] == "最挤的一屏":
			ok(got.crowd >= 8, "最挤的一屏只有 %d 个路人" % got.crowd)
			ok(us[200] < 8000, "最挤的一屏一帧要 %.1f 毫秒" % (us[200] / 1000.0))
	main.patrol_on = false

## 脚下 q 这一点往下 4 像素里有没有画着能踩的东西：地形、棚架、房子的屋身和前墙（新房子的屋檐画在前墙那张上）。后面那几排远房子不算。fang 也用
func footed(q: Vector2i) -> bool:
	var on := []
	for s in main.area.stream.solid(Rect2(q, Vector2(1, 4))): if not str(s.path).get_file().begins_with("后"): on.append([town._rgba(s.node, s.path), Vector2i(s.at)])
	for h in town.houses.values(): for s in [h.body, h.front]: if s: on.append([town._rgba(s), Vector2i(s.position)])
	for e in on:
		for d in 4:
			var at: Vector2i = q + Vector2i(0, d) - e[1]
			if Rect2i(Vector2i.ZERO, e[0].get_size()).has_point(at) and e[0].get_pixelv(at).a > 0.5: return true
	return false

## 镜头里现在画着多少张图
func _count() -> Dictionary:
	var view := Rect2(main.area.origin, Vector2(480, 270))
	var out := {"n": 0, "crowd": 0, "folk": 0, "police": 0}
	for s in main.area.find_children("*", "Sprite2D", true, false):
		if not s.is_visible_in_tree() or s.texture == null or not (s.get_global_transform() * s.get_rect()).intersects(view): continue
		out.n += 1
		var up: Node = s.get_parent()
		if up in main.area.crowds: out.crowd += 1
		elif up.get_parent() in main.residents: out.folk += 1
		elif up.get_parent() in main.patrols: out.police += 1
	return out

func _press_once(key := "interact", wait := 6) -> void:
	p.sim = {key: true}
	await f(2)
	p.sim = {}
	await f(wait)

# --towntest=nest --newlook --planet=sand。捡、还、换的整段都从外头按键走。
func _nest() -> void:
	if main.save_to != "" or not main.area.has_node("没人叫你去"):
		ok(false, "石缝自测要用隔离存档和新画面")
		return
	var nook: Node = main.area.get_node("没人叫你去")
	var eco: RefCounted = main.people.law.eco
	var stream: Node = main.area.stream
	var count: int = stream.wides.size()
	main.enter_at("sand_lg_di/空洞口")
	main.snap_cam()
	await f(36)
	ok(not nook._carry.is_empty(), "初到空洞没看见叼东西的鸽子")
	p.sim = {"left": true}
	ok(await until(func(): return main.gate_now().has("key"), 3.0), "沿着鸽子的方向找不到石缝")
	p.sim = {}
	await f(16)
	await _press_once("interact", 110)
	ok(nook.where() == "石缝" and stream.wides.size() == count + 1, "没进石缝或没借到伪装底图")
	p.sim = {"left": true}
	await f(59)
	p.sim = {}
	await f(20)
	ok(nook._by_nest(), "没走到窝前")
	var before: Array = eco.s.bag.duplicate(true)
	for i in eco.capacity() - eco.slots_used(): eco.gift("coin", {"zh": "测试"}, {})
	await _press_once()
	ok(not main.flag("nook_stone") and eco.count("blue_stone") == 0 and nook._full > 0, "包满了还拿走蓝石头")
	eco.s.bag = before
	await f(124)
	eco.find("copper_bead")
	eco.find("spring")
	eco.gift("coin", {"zh": "测试"}, {})
	await _press_once("interact", 32)
	ok(nook._offerings() == ["blue_stone", "copper_bead", "spring"], "漏了亮东西或把礼物也算进去了")
	await _press_once("up")
	ok(nook._offer == "spring" and eco.count("spring") == 1, "预览误扣东西")
	await _press_once("down")
	await _press_once("interact", 45)
	ok(not nook._robbed() and not main.flag("nook_stone") and eco.count("blue_stone") == 0 and eco.count("copper_bead") == 1, "还蓝石头却花了别的东西")
	await _press_once("interact", 32)
	await _press_once("down")
	p.sim = {"right": true}
	await f(61)
	p.sim = {}
	await f(18)
	ok(nook._offer == "" and eco.count("copper_bead") == 1, "离开窝仍在出价")
	await _press_once("interact", 110)
	ok(nook.where() == "" and nook._flock.size() == 3 and stream.wides.size() == count and stream._wide_count == count, "追出来的鸽子或退还底图不对")
	await _press_once("interact", 110)
	p.sim = {"left": true}
	await f(59)
	p.sim = {}
	await f(20)
	await _press_once("down")
	await _press_once("interact", 50)
	ok(nook._swapped() == "copper_bead" and nook._flock.is_empty(), "交了铜珠子鸽子还在追")
	await _press_once()
	ok(eco.count("blue_stone") == 1 and eco.count("spring") == 1 and eco.count("coin") == 1 and eco.count("copper_bead") == 0, "成交后重复扣或扣错了")

# --towntest=pump / pumpmud / pumpmix / pumploose 分别开新局，加 --newlook --planet=sand --locks。
func _pump_action(what: String) -> void:
	var a: Dictionary = main._act_here()
	ok(a.get("run") == what, "塌井走到跟前没法操作 " + what)
	if a.get("run") != what: return
	var target: Rect2 = a.by.action_rect_at(what)
	ok(target.has_point(a.pos - Vector2(0, 6)) or target.has_point(a.other - Vector2(0, 6)), "点不到" + what)
	main.use_action(a)
	await f(6)

func _pump(route: String) -> void:
	main.patrol_on = true
	main.set_part(main.part)
	var d: Node2D = main.people.law.drinker
	var eco: RefCounted = main.people.law.eco
	if main.save_to != "" or not main.newlook or not is_instance_valid(d) or d.choked():
		ok(false, "塌井自测要用隔离存档、--newlook 和 --locks")
		return
	var home: Vector2 = main.area.book.home_at
	main.enter_at("sand_qu_s4/塌井西沿")
	main.snap_cam()
	if route in ["pumpmud", "pumpmix"]:
		ok(eco.lift_up({"id": "wet_mud", "stolen": true}).ok, "没带泥袋")
	await f(35)
	ok(Rect2(main.area.origin, main.VIEW).grow(-20).has_point(home + Vector2(4500, -1466)), "站在桥上看不见管口")
	if route in ["pumpmud", "pumpmix"]:
		await until(func(): return d.beat() > 3.15, 3.0)
		await _pump_action("mud")
		ok(await until(func(): return d._bag.get("st") == "lie", 1.0), "错过吸气却没停在网前")
		ok(await until(func(): return d._bag.get("st") == "back", 2.0), "吐气没有退还泥袋")
		ok(await until(func(): return d._bag.is_empty(), 3.2), "坡上接不回泥袋")
		ok(not d.choked() and main.memory.has("mud_rim") and eco.count("wet_mud") == 0, "推早了丢失或复制了稀泥")
		if route == "pumpmix": await until(func(): return d.beat() > 0.7 and d.beat() < 1.0, 2.0)
	if route == "pumpmud":
		await until(func(): return d.beat() > 9.2, 1.0)
		await _pump_action("mud")
		await f(64)
		ok(main.flag("pump_fed") and not main.memory.has("mud_rim") and not d._net_off(), "第二次没喂进去")
	elif route == "pumploose":
		for i in 3:
			if i: await until(func(): return d.beat() < 0.2, 10.0)
			p.sim = {"down": true}
			ok(await until(func(): return d._pin >= 0.0, 2.0), "第 %d 次吸到网上没弹出销钉" % (i + 1))
			p.sim = {}
			ok(int(main.memory.get("pump_loose", 0)) == i + 1, "松扣数不对")
			ok(await until(func(): return not p.carried, 3.5), "没回到西沿")
			ok(not main.busy and not p.frozen and d._net_off() == (i == 2), "抱网脱身的时机不对")
		ok(main.memory.get("net_rim", false), "滤网没跟着落在西沿")
	else:
		p.sim = {"down": true}
		await f(46)
		p.sim = {}
		await f(15)
		ok((p.feet() - home).distance_to(Vector2(4444, -1483)) < 18.0, "从桥上没走到石头后")
		if route == "pump":
			await until(func(): return d.beat() > 2.78, 2.0)
			p.sim = {"right": true}
			await f(24)
			p.sim = {}
			await _pump_action("net")
			ok(p.frozen and d._twist >= 0.0, "没拽住堵着的网")
			p.sim = {"left": true}
			await f(24)
			p.sim = {}
			ok(not p.frozen and not d._net_off() and d.caught_n == 0, "发现卡住往回走没能及时撤手")
		else: await until(func(): return d.beat() > 3.2, 2.0)
		ok(d._wad == "in" and d._lift == 0.0, "堵着水草就弹起了铜环")
		ok(await until(func(): return d._coughing(), 0.7) and d._lift == 0.0, "没看见咳水草")
		ok(await until(func(): return d._lift > 0.05, 0.6) and not d._coughing(), "咳完扣环没翻起来")
		p.sim = {"right": true}
		await f(25)
		p.sim = {}
		await _pump_action("net")
		await f(30)
		ok(d._net_off() and not p.frozen and not main.flag("pump_fed"), "拆网和吞石没分开")
		if route == "pumpmix":
			ok(await until(func(): return p.carried, 1.0), "没被吹回来")
			ok(await until(func(): return not p.carried, 3.0), "没能站起来")
			await f(6)
			ok(not main.memory.has("mud_rim") and main.memory.get("laid", []).size() == 1, "改走拆网时没留下推回来的袋子")
			p.sim = {"interact": true}
			await f(2)
			p.sim = {}
			await f(40)
			ok(eco.count_stolen("wet_mud") == 1 and main.memory.laid.is_empty(), "不能原地捡回泥袋，或捡回后丢了来历")
	ok(await until(func(): return d.gone, 12.0), "机器没瘫下去")
	ok(main.flag("pump_gone") and d._walls.is_empty() and not p.frozen, "机关结束没放人")
	p.sim = {"right": true}
	ok(await until(func(): return p.feet().x > home.x + 4745.0, 4.0), "没走过东沿")
	p.sim = {}

# --towntest=pond --newlook --planet=sand --locks。上层过路，下层跟跳，两次跳之间换岸。
func _pond() -> void:
	var u: Node2D = main.area.unders[0]
	if main.save_to != "" or not u.has_node("黑水塘"):
		ok(false, "黑水塘自测要隔离存档和新画面")
		return
	var pond := u.get_node("黑水塘")
	var eco: RefCounted = main.people.law.eco
	var home: Vector2 = main.area.book.home_at
	var before: int = eco.count("shard")
	var laid := func(): return main.memory.get("laid", []).filter(func(q): return q.id == "shard")
	main.enter_at("sand_qu_x4/渠头")
	main.snap_cam()
	await f(30)
	await _press_once("up")
	ok(u.riding(), "没能从渠头坐上木盆")
	ok(await until(func(): return p.feet().x - home.x < 4300, 6.5), "木盆没漂到水塘上方")
	await _press_once("jump", 55)
	ok(not u.riding() and pond.turns == 0 and not pond._near, "上面跳下木盆惊动了下面的鱼")
	main.enter_at("sand_qu_x4/水塘边右")
	main.snap_cam()
	await f(10)
	p.sim = {"left": true}
	var showed := false
	for i in 70:
		await f(1)
		if pond.school.any(func(q): return q.air > 0): showed = true
	p.sim = {}
	await f(55)
	ok(showed and pond.turns == 0 and laid.call().is_empty(), "初见没示范，或者只走路也发陶片")
	await _press_once("jump", 34)
	ok(pond.turns == 1 and not pond._lead.is_empty() and pond.school.any(func(q): return q.air > 0), "轻跳没有鱼出水")
	ok(not main.flag(pond.GIVEN) and laid.call().is_empty(), "第一跳就丢下陶片")
	await f(44)
	main.enter_at("sand_qu_x3/水塘边左")
	main.snap_cam()
	await f(14)
	p.sim = {"jump": true}
	await f(28)
	p.sim = {}
	ok(await until(func(): return pond.turns == 2, 1.0), "换岸后长跳没接上")
	ok(await until(func(): return not pond._throw.is_empty(), 4.5), "没看到鱼把陶片顶上岸")
	if pond._throw.is_empty(): return
	ok(absf(pond._throw.from.x - pond._throw.to.x) < 115 and laid.call().is_empty(), "隔着整塘扔陶片，或者没落地就能捡")
	await f(60)
	ok(laid.call().size() == 1 and main.memory.opened.has(pond.GIVEN), "没有同时记下陶片和已经送过")
	if laid.call().size() != 1: return
	var to: Array = laid.call()[0].at
	p.sim = {"right": true}
	ok(await until(func(): return p.feet().x - home.x >= to[0] - 10, 1.0), "走不到陶片旁")
	p.sim = {}
	await f(20)
	ok(absf(p.feet().y - home.y - to[1]) < 1.5, "陶片没落在可走的岸上")
	var saved: Array = eco.s.bag.duplicate(true)
	for i in eco.capacity() - eco.slots_used(): eco.gift("coin", {"zh": "测试"}, {})
	await _press_once()
	ok(eco.slots_used() == eco.capacity() and laid.call().size() == 1 and eco.count("shard") == before, "满包吞了陶片")
	eco.s.bag = saved
	await f(90)
	await _press_once("interact", 45)
	ok(laid.call().is_empty() and eco.count("shard") == before + 1, "腾出空位后不能捡")
	for i in 3: await _press_once("jump", 30)
	await f(160)
	ok(pond.turns >= 4 and not p.locked and not p.frozen, "领过后不能继续玩")
	ok(laid.call().is_empty() and eco.count("shard") == before + 1, "连跳刷陶片")

# --towntest=tub --newlook --planet=sand。提前离船、绕行、收起提示后的点选。
func _tub_input() -> void:
	var u: Node2D = main.area.unders[0]
	if main.save_to != "" or not u.painted:
		ok(false, "木盆操作自测要隔离存档和新画面")
		return
	main.enter_at("sand_qu_x4/渠头")
	main.snap_cam()
	await f(30)
	await _press_once("up")
	ok(u.riding() and u._hop < 1 and main.prompt.visible, "跳进盆时没提示下来")
	await _press_once("down", 60)
	ok(not u.riding() and p.state == "ground", "刚上盆时点的下来被吞了")
	# 沿渠下行，换一处停着的盆。全程走实际的点击判定。
	var b: Dictionary = u.boats[1]
	var x: float = u.at.x + b.home
	p.place(Vector2(x, main.area.floor_y(x, u.at.y + u._top(b.home) - 10, 24) - 2))
	main.snap_cam()
	p.sim_on = false
	await f(28)
	var at: Vector2 = u.at + b.node.position - main.area.origin
	_vat_click(at, true)
	_vat_click(at, false)
	await f(55)
	ok(u.riding() and main.prompt.self_modulate.a == 1, "点木盆上不去或刚坐稳说明就没了")
	await f(136)
	ok(main.prompt.self_modulate.a == 0 and main.focus._hit(main.focus.badge.get_center()).is_empty(), "长途漂流时字牌还在挡画面或截点击")
	var ev := InputEventMouseMotion.new()
	ev.position = p.position - main.area.origin
	ev.relative = Vector2(5, 5)
	main.get_viewport().push_input(ev, true)
	await f(5)
	ok(main.prompt.self_modulate.a == 1, "动鼠标不能找回下船提示")
	ok(await until(func(): return u.riding() and u.bypass(u._ride) >= 11.9, 5.0), "两只木盆在同一条线上穿过")
	ok(u.riding() and p.position.y > u.at.y + u._top(b.x) + 8, "人没有跟着盆绕行")
	await f(200)
	at = p.position - main.area.origin
	ok(main.prompt.self_modulate.a == 0 and main.focus._hit(at).get("cmd") == "down", "说明收起后不能直接点盆下来")
	_vat_click(at, true)
	_vat_click(at, false)
	await f(56)
	ok(not u.riding() and p.state == "ground" and main.prompt.self_modulate.a == 1, "点盆没落岸或下船后别的提示也消失")
	p.sim_on = true

## --towntest=bar --newlook --locks。点门缝试闩，从井口爬下，站在动作范围边缘开门，再点两面门板。
func _cistern() -> void:
	main.patrol_on = true
	main.set_part(main.part)
	var cd: Node2D = main.people.law.cellar
	if main.save_to != "" or not is_instance_valid(cd) or cd.open > 0:
		ok(false, "水窖自测要隔离存档、--newlook 和 --locks")
		return
	main.enter_at("sand_qu_x1/窖水路口")
	main.snap_cam()
	await f(25)
	p.sim_on = false
	var outside: Vector2 = cd._at[1] - Vector2(22, 32)
	var at: Vector2 = outside - main.area.origin
	ok(main.focus._hit(at).get("cmd") == "action" and main.gate_now().is_empty(), "点不到门缝或能绕过闩")
	_vat_click(at, true)
	_vat_click(at, false)
	await f(6)
	ok(cd._pushed < 0.0 and main.focus.buttons.is_empty(), "推门时还在提示重按")
	p.sim_on = true
	p.sim = {"right": true}
	await f(4)
	p.sim = {}
	await f(16)
	ok(cd._pushed > 3.5 and not p.frozen, "手没碰到门就离开还在敲门")
	main.enter_at("sand_qu_x1/窖水路口")
	main.snap_cam()
	await f(25)
	p.sim_on = false
	at = outside - main.area.origin
	_vat_click(at, true)
	_vat_click(at, false)
	await f(60)
	ok(cd.why_not(cd._try) == "barred" and cd.open == 0 and not p.frozen, "外推没见闩或推开了")
	p.sim_on = true
	main.enter_at("sand_ji_x2/水井")
	main.snap_cam()
	await f(25)
	p.sim = {"down": true}
	await f(200)
	p.sim = {}
	await f(20)
	ok(p.state == "ground" and absf(p.feet().y - cd._at[0].y) < 3.0, "从井口下不到水窖")
	p.sim = {"left": true}
	await f(28)
	p.sim = {}
	await f(20)
	ok(main._act_here().get("run") == "door" and absf(p.feet().x - cd._at[0].x) > 12.0, "没走到原先开闩却进不去的地方")
	var a: Dictionary = main._act_here()
	if a.is_empty(): return
	main.use_action(a)
	await f(36)
	ok(cd._bar > 0 and cd._bar < 1 and cd.open == 0 and p.frozen, "没先抽闩")
	ok(await until(func(): return cd.open == 1.0 and not p.frozen, 2.0), "门没打开或人卡住了")
	ok(main.flag(cd.spec.flag) and not main.gate_now().is_empty(), "抽闩后原地进不去")
	p.sim_on = false
	await f(12)
	for i in 2:
		at = (cd._at[0] - Vector2(10, 33) if i == 0 else outside) - main.area.origin
		ok(main.focus._hit(at).get("cmd") == "interact", "开了门点不到门板")
		_vat_click(at, true)
		_vat_click(at, false)
		await f(95)
		ok(p.feet().distance_to(cd._at[1-i]) < 3.0 and not main.busy and not p.frozen, "从水窖门走不到对面")
	p.sim_on = true

## --towntest=ford --newlook。淘家西边，两条路叠在一起。上路不沾水，坡头能踩水，能原路上岸。
func _ford() -> void:
	var u: Node2D = main.area.unders[0]
	if main.save_to != "" or not u.painted:
		ok(false, "浅滩自测要隔离存档和新画面")
		return
	var w: Node2D = main.area.underfoot.water
	var h: Vector2 = main.area.book.home_at
	var tile: Sprite2D = u._ford
	var im := tile.texture.get_image()
	if im.is_compressed(): im.decompress()
	# 沿木盆路径检查船底。图的两端由近岸挡住，中间透出的每一列都要有水。
	for x in range(2420, 2590):
		var local: Vector2 = h + Vector2(x, 0) - u.at
		local.y = u._top(local.x) + 8.0
		var q := Vector2i((local - tile.position).round())
		for k in tile.vframes:
			ok(im.get_pixel(q.x, q.y + k * im.get_height() / tile.vframes).a > 0.5, "木盆底下断水 %d 第%d格" % [x, k])
	for slope in [false, true]:
		main.enter_at("sand_qu_x2/淘家门口")
		main.snap_cam()
		await f(25)
		w.wet = 0
		p.sim = {"left": true, "down": slope}
		await f(114)
		ok(w._wading == slope and (w.wet > 0) == slope, "上路和坡道的水没分开")
		if slope: ok(not w.rings.is_empty(), "下坡踏水没有涟漪")
		await f(30)
		p.sim = {}
		await f(12)
		ok(not w._wading and (p.feet().y - h.y > -1100) == slope, "浅滩过后走错层")
	w.wet = 0
	p.sim = {"right": true, "up": true}
	await f(100)
	p.sim = {}
	await f(12)
	ok(w.wet > 0 and absf(p.feet().y - h.y + 1140) < 2, "浅滩不能沿原路回来")

## --towntest=bell --newlook --locks。真按键进门、搭手、松绳、退回去重试。从门边点绳结与铃口。
func _old_bell() -> void:
	main.patrol_on = true
	main.set_part("afternoon")
	if main.save_to != "" or not main.newlook or not main.area.has_node("老瘪的铃"):
		ok(false, "取铃自测要隔离存档、--newlook 和 --locks")
		return
	var bell: Node2D = main.area.get_node("老瘪的铃")
	var drum: Node2D = main.area.get_node("鼓声")
	var eco: RefCounted = main.people.law.eco
	main.enter_at("sand_ji_x3/老瘪的棚门口")
	main.snap_cam()
	await f(36)
	var count: int = eco.count(bell.WHAT)
	var stock: int = bell._stock()
	await _press_once("interact", 68)
	ok(bell.near() and bell._ear == 0 and bell.done == 0, "进门按键误拉了绳，或门边够不到")
	if not bell.near(): return
	var hook: Vector2 = bell.position + Vector2(bell.BELL_X, bell.BEAM)
	var here := func(v: Vector2) -> String: return main.focus._hit(v - main.area.origin).get("cmd", "")
	ok(here.call(hook + Vector2(0, 7)) == "interact" and here.call(p.feet() - Vector2(0, 8)) == "down", "松绳和出去的点击目标混了")
	ok(await until(func(): return bell._beat > 7.3 and bell._beat < 7.6, 9.0), "没等到抡槌")
	await _press_once()
	ok(bell._rested and bell.done == 0 and bell._ear == 0, "搭手提前松绳或惊动了他")
	await until(func(): return bell._beat > 0.3 and bell._beat < 0.4, 2.0)
	await _press_once()
	ok(bell.done == 1 and main.memory.get(bell.KNOTS) == 1, "第一道没松开")
	await _press_once()
	ok(bell._ear > 0.0 and bell.done == 1, "一次鼓敲松两道")
	await f(86)
	await _press_once()
	ok(bell.state == bell.GRAB, "连着失误老瘪没收铃")
	await f(40)
	ok(bell.done == 0 and not main.memory.has(bell.KNOTS), "老瘪没缠回去，或多退了一步")
	ok(await until(func(): return bell.near(), 5.0), "铃没有自己挂回来")
	# 咚伯慢敲时，常规第二声的提前判定区恰好落在慢拍第一声的尾巴。
	drum.call_out(2)
	await f(72)
	await _press_once()
	await f(11)
	await _press_once()
	ok(bell._ear > 0.0 and bell.done == 1, "慢拍尾巴凭空多了一声")
	await f(175)
	drum.call_out(2)
	await f(72)
	p.sim_on = false
	var target: Vector2 = hook + Vector2(0, 13) - main.area.origin
	_vat_click(target, true)
	_vat_click(target, false)
	await f(28)
	ok(bell.done == 2 and bell._slid == bell.SLIP[2], "没有逐道垂下")
	var saved: Array = eco.s.bag.duplicate(true)
	for i in eco.capacity() - eco.slots_used(): eco.gift("coin", {"zh":"测试"}, {})
	await f(104)
	target = hook + Vector2(0, 32) - main.area.origin
	_vat_click(target, true)
	_vat_click(target, false)
	await f(10)
	ok(bell._full > 0.0 and bell._stock() == stock and bell.done == 2, "满包时丢铃或丢进度")
	eco.s.bag = saved
	p.sim_on = true
	await _press_once("down", 68)
	await _press_once("interact", 68)
	ok(bell.near() and bell.done == 2 and not bell._stuffed, "重进棚丢掉绳结进度")
	drum.call_out(1)
	await f(72)
	p.sim_on = false
	target = hook + Vector2(0, 32) - main.area.origin
	_vat_click(target, true)
	_vat_click(target, false)
	await f(46)
	ok(eco.count(bell.WHAT) == count + 1 and bell._stock() == stock - 1 and main.flag(bell.FLAG) and not main.memory.has(bell.KNOTS), "铜铃入包与摘空不同步")
	p.sim_on = true
	await _press_once("down", 68)
	await _press_once("interact", 68)
	ok(bell._stuffed and bell.near() and bell.done == 0, "回来没换上塞布的铃")

## --towntest=chime 或 chimego，配 --newlook --locks。带铃和罐子经过缸婆，先走开再回来。
func _chime(go: bool) -> void:
	if main.save_to != "" or not main.newlook or not main.area.has_node("缸婆的铃"):
		ok(false, "交铃自测要隔离存档、--newlook 和 --locks")
		return
	main.enter_at("拉坯铺门口")
	main.set_part("noon")
	var b: Node2D = main.area.get_node("缸婆的铃")
	var jar: Node2D = main.area.get_node("给缸婆的罐子")
	var eco: RefCounted = main.people.law.eco
	ok(eco.steal("laobie", b.WHAT).ok and not main.flag("ear_gone"), "要带着铃、大耳朵还没走")
	eco.find("jar")
	var money: int = eco.count("shard")
	var jars: int = eco.count("jar")
	main.snap_cam()
	await f(30)
	if not is_instance_valid(b.her):
		ok(false, "晌午找不到缸婆")
		return
	p.sim = {"left": true}
	await until(func(): return p.feet().x - b.her.position.x < 50, 5.0)
	p.sim = {}
	await f(25)
	ok(not b.near() and b._palm == -1.0 and eco.count(b.WHAT) == 1, "大耳朵还在就收铃")
	main.open_up("ear_gone")
	if go: main.open_up("bell_stuffed")
	await f(8)
	ok(b._palm > -b.STOP and b._palm < 0.0 and b._muffled() == go, "过门时反复从头叮，或塞布状态不对")
	await f(66)
	ok(b.near() and not jar.near() and b._palm > 0.6 and b.her.look.frame in b.CURL, "没有伸手招呼，或罐子抢了铃")
	p.sim = {"right": true}
	await f(29)
	p.sim = {}
	await f(36)
	ok(b._palm == -1.0 and b._back < 0.0 and eco.count(b.WHAT) == 1, "经过不递也被收走，或没收手")
	p.sim = {"left": true}
	await until(func(): return b.near(), 2.0)
	p.sim = {}
	if go:
		await f(9)
		await _press_once()
		p.sim = {"right": true}
		await f(12)
		ok(not b._contact and b._give >= b.TAKE[0] and b._mute, "提前离开铃或手在追人")
	else:
		await f(68)
		var tip: Vector2 = b.her.position + Vector2(b.PALM.x * b.her.facing, b.PALM.y)
		var point: Vector2 = tip - main.area.origin
		ok(main.focus._hit(point).get("cmd", "") == "interact", "点不到缸婆手心")
		p.sim_on = false
		_vat_click(point, true)
		_vat_click(point, false)
		await f(8)
		p.sim_on = true
		ok(b._contact and b._held_out and b._give > 0.3, "已经伸手还要缩回去重来")
	ok(main.flag(b.FLAG) and eco.count(b.WHAT) == 0 and eco.count("shard") == money + 4 and eco.count("jar") == jars, "交铃没有只结一笔，或顺手把罐子也卖了")
	ok(not jar.near() and not main.busy, "交铃时又弹出了交易")
	await f(90)
	p.sim = {}
	ok(b._contact != go and b._give >= b.PAY, "离开还在接钱，或原地接钱没伸手")
	ok(await until(func(): return b._ring >= 0.0, 2.0), "收完铃没有摇给人听")
	await f(88)
	ok(b._give < 0.0 and not b.near() and eco.count("shard") == money + 4 and eco.count("jar") == jars, "收尾重复结算")
	if go: return
	const SIGNS := preload("res://planets/scripts/pickings.gd")
	var keys: Rect2 = main.prompt.get_rect().grow(5)
	var foot: Vector2 = (b.her.position - main.area.origin).round()
	var hat := Rect2(p.feet() - main.area.origin - Vector2(18, 67), Vector2(36, 29))
	var box: Rect2 = SIGNS.UI_TEXT.bubble_rect(main.word("gang_bell"), foot - Vector2(0, 48))
	var clear: Rect2 = SIGNS._say_space(box, foot, hat, keys)
	ok(not clear.intersects(hat) and not clear.intersects(keys) and clear.position.y >= 4, "摇完铃的一句话盖住了帽子或按键")
	var low: Rect2 = SIGNS._say_space(Rect2(10, 5, 290, 32), Vector2(115, 86), Rect2(130, 20, 36, 29), Rect2(30, 4, 215, 19))
	ok(low.position.y > 86 and low.end.y <= 266, "没有给屏幕上沿的人留出说话的位置")

## --towntest=goose --newlook --locks。第三天从鼓楼出发，空手、递菜、故意跑过头、两处贪嘴、回访。
func _goose() -> void:
	if main.save_to != "" or not main.newlook or not main.area.has_node("领鹅"):
		ok(false, "领鹅自测要隔离存档和 --newlook")
		return
	main.memory.slept = 2
	main.day._other()
	main.set_part("noon")
	main.enter_at("sand_ji_s3/鼓楼踏脚")
	main.snap_cam()
	var g: Node2D = main.area.get_node("领鹅")
	var eco: RefCounted = main.eco
	await f(34)
	ok(g._alive() and g.step == g.WAIT, "第三天晌午鹅没有在鼓楼等")
	if not g._alive(): return
	p.sim = {"right": true}
	await f(104)
	p.sim = {}
	await f(52)
	ok(g.step == g.WAIT and g._offer == 0.0 and absf(g._x() - g._her_x()) < g.NOTICE, "空手经过不该把鹅带走")
	ok(eco.find("greens").ok, "没装进菜")
	ok(await until(func(): return g.step == g.BITE, 3.0), "站定面对鹅没有举菜、伸嘴")
	await f(62)
	ok(eco.count("greens") == 1 and g.step == g.FOLLOW, "啄掉一角不该扣掉整把菜")
	p.sim = {"right": true}
	await until(func(): return g._her_x() - g._x() >= 132, 1.6)
	p.sim = {}
	await f(36)
	ok(g.step in [g.SULK, g.SHOUT, g.LOST] and g._offer == 0, "跑太远它没有停下来叫")
	p.sim = {"left": true}
	await f(5)
	p.sim = {}
	await f(14)
	ok(g._her_x() - g._x() > g.LOSE and p.facing < 0, "没在原先要走回去的距离回头")
	# 追赶途中正好经过筐。手里的菜还在抖，它啄一下就该继续跟来。
	ok(await until(func(): return g.step == g.LURE, 2.0) and g._which == 0, "追回时没有在菜筐边停步")
	ok(await until(func(): return g.step == g.BITE, 2.0), "回头招呼，鹅没来追菜")
	await f(60)
	p.sim = {"right": true}
	for j in 520:
		await f(1)
		if g.step == g.LURE: break
		p.sim = {"right": true} if g._her_x() - g._x() < 91 else {}
	ok(g.step == g.LURE and g._which == 1, "没有到水盆喝水")
	p.sim = {"left": true}
	await f(8)
	p.sim = {}
	ok(await until(func(): return g.step == g.BITE, 2.2), "水盆边没能提前叫回")
	await f(60)
	ok(g._met.size() == 2 and eco.count("greens") == 1, "折返重复啄或丢了菜")
	p.sim = {"right": true}
	await until(func(): return g._her_x() >= 8852, 2.0)
	p.sim = {}
	ok(await until(func(): return g.step == g.DONE, 5.0) and main.memory.get("goose_day") == 2, "没回摊叫一声")
	main.set_part("afternoon")
	await f(40)
	ok(g._alive() and g.step == g.DONE and absf(g._x() - g.STREET[1]) < 1.0, "下午回来又要从鼓楼领一遍")
	main.memory.slept = 4
	main.day._other()
	main.set_part("noon")
	await f(40)
	ok(g._alive() and g.step == g.WAIT and g._x() < g.HOME, "下个换地方的日子一开始就算领过")

## --towntest=lidwest 或 lideast --newlook --locks，分别从窑背和坑西沿往门洞推。kilndoor 查上下两层的构图。
func _kiln_lid(west: bool, back_door: bool) -> void:
	var law: Node = main.people.law
	if main.save_to != "" or not main.newlook or main.flag("yao_lid_gone") or is_instance_valid(law.lid):
		ok(false, "窑坡自测要隔离存档、新画面和未打通的路")
		return
	main.enter_at("sand_yaopo/凉了的窑后门口" if back_door else "sand_yaopo/窑背顶" if west else "sand_yaopo/坡顶")
	main.open_up("ji_scale_gone")
	main.set_part("afternoon")
	main.snap_cam()
	# 普通镇子自测关闭巡逻，只放回这两件。
	var lid: Node2D = load("res://planets/scripts/lid.gd").new()
	main.area.add_child(lid)
	lid.build(law)
	law.lid = lid
	var drone: Node2D = load("res://planets/scripts/drone.gd").new()
	main.area.add_child(drone)
	drone.build(law, lid.spec.saucer)
	law.drones.append(drone)
	await f(30)
	ok(lid.state == lid.ROUND and lid.jars.size() == 2 and lid._drone == drone, "没坐上烟囱或两边缺罐")
	if lid.jars.size() != 2: return
	if back_door:
		var kiln: Dictionary = town.houses["sand_yaopo/yao"]
		var lip := kiln.body.get_node_or_null("窑坡压顶瓦") as Node2D
		ok(lip != null and lip.z_index < 0, "上坡盖住了后门")
		for inside in [false, true, false]:
			if kiln.inside != inside: await _press_once("down" if kiln.inside else "interact", 65)
			ok(kiln.inside == inside, "龙窑后门进出失败")
			ok(main.area.origin.y > lid.home.y + lid.spec.rim, "下层镜头切到飞碟")
			ok((p.feet() - main.area.origin).y < 225, "窑内脚底贴着画面下沿")
		p.sim = {"left": true}
		await f(44)
		p.sim = {}
		ok(p.feet().x < kiln.doors[-1].x - 60 and lid.look_up() <= 0, "走下坡时又跟着烟囱抬头")
		p.place(lid.home + Vector2(2370, 122))
		lid.t = float(lid.spec.rise[0])
		main.snap_cam()
		await f(74)
		var lens_y: float = lid.home.y + lid.lens().y - main.area.origin.y
		ok(lid.lamp() > 0.9 and lens_y >= 56, "上层照灯时飞碟天线出画")
		ok((p.feet() - main.area.origin).y < 265, "上层照灯时脚底出画")
		return
	var j: Dictionary = lid.jars[0 if west else 1]
	var walk := "right" if west else "left"
	p.sim = {("left" if west else "right"): true}
	await f(47 if west else 42)
	p.sim = {}
	await f(12)
	p.sim = {walk: true}
	ok(await until(func(): return j.at == "push", 1.0), "走到手边不能推罐")
	ok(await until(func(): return j.at == "in", 1.9), "罐子在两层路面交界失手了")
	await f(20)
	p.sim = {}
	await f(10)
	var offset: float = p.feet().x - lid.home.x - j.x
	ok(offset * j.side > j.w / 2.0 + 6 and lid._at_vent(p.feet()), "推到底没给第二只罐留位置")
	var mouth: Vector2 = lid.home + lid._v(lid.spec.door) - main.area.origin
	ok(mouth.y < 260 and lid.lens().y + lid.home.y - main.area.origin.y > 32, "门洞或飞碟在画外")
	ok(main.area.mimic_source(p.feet()).get("prop_id", "").ends_with(lid.spec.jars[0 if west else 1].prop), "没学会刚推进去的罐子")
	ok(lid._plugs() == 1 and not main.flag("yao_lid_gone"), "只用一只就顶住了")
	ok(await until(func(): return lid._wick(j.side) == 5, 0.7) and lid._wick(-j.side) == 2, "实罐没亮或另一孔没露帽子")
	ok(await until(func(): return lid._wick(j.side) == 9, 1.4), "影子没缩成罐")
	if west:
		# 第一次没看懂，等烟把一只罐子吹回来。躲过灯再走，整个过程不重置。
		ok(await until(func(): return j.at == "fly", 4.0) and not main.flag("yao_lid_gone"), "单罐不回弹")
		ok(await until(func(): return j.at == "out" and lid.t > 1.35, 1.8) and is_equal_approx(j.home, j.x), "没滚回脚边")
		await _press_once("hide")
		ok(await until(func(): return lid.t > 5.65, 4.6) and not p.carried, "没躲过照灯")
		await _press_once("hide", 57)
		p.sim = {walk: true}
		ok(await until(func(): return j.at == "in", 2.3), "第二次不能推进去")
		await f(20)
		p.sim = {}
		await f(10)
	else:
		# 反应慢一点，看到罐往外退才缩起来。
		ok(await until(func(): return lid.state == lid.BUILD and j.slip > 1.0, 2.0), "烟没把罐顶动")
	await _press_once("hide")
	ok(await until(func(): return lid.state == lid.HOLD, 4.0) and lid._plugs() == 2, "变成罐子没挡住烟")
	ok(lid._paired and lid._wick(1) >= 2 and lid._wick(1) == lid._wick(-1), "顶住后火眼没一起亮")
	ok(await until(func(): return lid.state == lid.POP, 3.0) and not main.flag("yao_lid_gone"), "飞碟没弹起来或过早存档")
	ok(await until(func(): return main.flag("yao_lid_gone"), 4.3), "没落地")
	ok(lid._walls.is_empty() and lid.jars.is_empty() and not town.mimic_model.is_valid(), "没拆墙或没归还道具")
	await _press_once("hide", 60)
	p.sim = {walk: true}
	await f(54)
	p.sim = {}
	ok((p.feet().x - lid.home.x - lid.spec.door[0]) * j.side < -30, "烟散了还是过不去")
	# 解完谜从两头各试一次。停在门槛上，原地就能过去，回来不能炸第二回。
	main.enter_at("sand_yaopo/老窑井脚" if west else "sand_qu_x2/旧渠西头")
	main.snap_cam()
	var wall: Node2D = lid.wall
	var near_door: Vector2 = wall._foot(wall.book.kiln if west else wall.book.drain)
	var far_door: Vector2 = wall._foot(wall.book.drain if west else wall.book.kiln)
	p.sim = {"left": true} if west else {"right": true}
	await f(14)
	if not west: p.sim = {}
	await f(6)
	ok(wall._seams > 0 and wall.t < 0 and not main.flag("yao_wall_seen"), "没先透火就炸开了")
	await f(4)
	p.sim = {}
	await f(68)
	ok(main.flag("yao_wall_seen") and wall._cell == int(wall.book.kiln.open), "砖墙没开")
	ok(p.look._soot > 0.0, "没沾上灰")
	ok(not main.gate_now().is_empty() and p.feet().distance_to(near_door) < 13, "给气浪打出了门口")
	await _press_once()
	await f(125)
	ok(p.feet().distance_to(far_door) < 12 and not main.gate_now().is_empty(), "没从另一头出来")
	await _press_once()
	await f(125)
	ok(p.feet().distance_to(near_door) < 12 and wall.t > 4 and not main.gate_now().is_empty(), "回不去或重复炸墙")

# --towntest=toprope --newlook --locks --planet=sand。趁灯还在桥上先拽一下，松手，再接住。
func _top_rope() -> void:
	var law: Node = main.people.law
	if main.save_to != "" or not main.newlook or is_instance_valid(law.slider_top) or main.flag("top_knot"):
		ok(false, "吊桥用未通路的隔离档，只放回上面一只滑子")
		return
	var a: Node2D = main.area
	var s: Node2D = law._slide(a, "top")
	law.slider_top = s
	main.enter_at("sand_lg_kou/西沟口")
	main.snap_cam()
	p.sim = {"right": true}
	await f(12)
	p.sim = {}
	await f(12)
	var x: Dictionary = main._act_here()
	ok(x.get("flag") == "top_knot" and not s.can_tie(), "西沟口走不到绳桩或滑子没在外面")
	if x.is_empty(): return
	var loop: Vector2 = a.opens._hook() - a.origin
	ok(main.focus._hit(loop).get("cmd") == "action", "够不着粗绳上的活套")
	p.sim = {"interact": true}
	main.use_action(x)
	await f(66)
	ok(p.frozen and s._recoil != 0 and not main.flag("top_knot"), "第一把没拽动灯或直接打死结了")
	p.sim = {}
	await f(5)
	ok(not p.frozen and a.opens._left > 0 and not main.flag("top_knot"), "松手没放开人或活套掉了")
	ok(await until(func(): return s.can_tie(), 1.8), "松手以后滑子没有退回去")
	# 刻意错过五秒。灯再出来时，也能接着上一次收紧。
	await f(350)
	ok(not s.can_tie() and a.opens._left > 0, "出洞后活套没留住")
	p.sim = {"interact": true}
	if main._act_here().is_empty(): return
	main.use_action(main._act_here())
	ok(await until(func(): return main.flag("top_knot"), 2.2), "接不住套")
	p.sim = {}
	await f(10)
	ok(s.tied and not p.frozen and not main.flag("top_bridge"), "打结与放桥没分开")
	ok(await until(func(): return s.at.x > 1040, 5.6) and s.span().is_empty(), "打好结还隔着绳抓人")
	var call: Dictionary = main._act_here()
	ok(call.get("flag") == "top_bridge" and call.spec.has("call"), "西头不能叫葱爷")
	if call.is_empty(): return
	main.use_action(call)
	ok(await until(func(): return main.flag("top_bridge"), 9.0), "葱爷没放桥")
	p.sim = {"right": true}
	var east: Vector2 = a.v(a.nodes["sand_lg_kou/吊桥东头"])
	ok(await until(func(): return p.feet().x >= east.x, 11.8) and p.state == "ground" and s.caught_n == 0, "没走到东头")
	p.sim = {}

# --towntest=cong --newlook --locks --planet=sand。从葡萄桥一边下屋顶，先遇葱爷，再进屋。
func _cong() -> void:
	var law: Node = main.people.law
	if main.save_to != "" or not main.newlook or is_instance_valid(law.slider_top) or main.flag("top_knot"):
		ok(false, "葱家用未通路的隔离档")
		return
	var a: Node2D = main.area
	law.slider_top = law._slide(a, "top")
	main.enter_at("sand_lg_kou/葱家顶梯脚")
	main.snap_cam()
	await f(12)
	p.sim = {"right": true}
	await f(32)
	p.sim = {"down": true}
	await f(67)
	p.sim = {"left": true}
	ok(await until(func(): return not main._act_here().is_empty(), 1.3), "梯脚走来见不到葱爷")
	p.sim = {}
	await f(12)
	var x: Dictionary = main._act_here()
	ok(x.has("speaker") and p.position.x > x.speaker.x, "要绕到门左侧才有按键")
	if not x.has("speaker"): return
	ok(main.focus._hit(x.speaker - a.origin - Vector2(0, 16)).get("cmd") == "action", "点葱爷没反应")
	main.use_action(x)
	await f(42)
	ok(p.facing == -1 and x.reel.state == "refuse" and not p.frozen and not main.flag("top_bridge"), "没打结就给放了或没回应")
	p.sim = {"left": true}
	await f(27)
	p.sim = {}
	await f(15)
	ok(not town.door_at(p.feet()).is_empty() and main._act_here().is_empty(), "进屋和放绳抢按键")
	ok(a.opens.peek().z == 0.0, "已经走开镜头还追灯")
	await _press_once("interact", 56)
	ok(town.indoors(p.feet()), "在葱家门口按键没能进屋")
	await _press_once("down", 68)
	ok(not town.indoors(p.feet()), "出不了葱家")
	main.open_up("top_knot")
	await f(12)
	p.sim = {"right": true}
	await f(24)
	p.sim = {}
	await f(15)
	ok(main._act_here() == x, "出来以后叫不到葱爷")
	if main._act_here() != x: return
	main.use_action(x)
	await f(42)
	ok(p.facing == -1 and p.frozen, "朝错方向招手")
	ok(await until(func(): return main.flag("top_bridge"), 8.0) and not p.frozen, "东头放桥没完成")
