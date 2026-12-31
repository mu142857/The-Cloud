extends Node
## 真跑一遍换场景。--terminal_trip_test：大厅 → 站台 → 大厅；坐地铁落在车门、买票上车；折跃来 → 坐电梯到 6 层 → 砂岩星。
## --terminal_doors_test：八扇门挨个：从里面走出来、站到门前、提示对、走进去、进了门里才黑、换到那边；猫那扇只看它睁眼；再试一次换不过去的。
## 那边落地、再回来归 test/far_trip.gd 查，这里不管。存档要隔开：HOME=/tmp/terminal_home planets/tools/gt_headless.sh …
## 挂在 root 上，换场景不丢。走的都是游戏里按 E 之后的那几个函数。日志里看 TERMINAL_TRIP 通过，和 SCRIPT ERROR 是不是 0。
## 参数名以 test 结尾，砂岩星那边就不读也不写真的存档。
const T := "res://planets/scenes/oscar_terminal.tscn"
const P := "res://planets/scenes/oscar_terminal_platform.tscn"
const LIFT := preload("res://planets/scripts/oscar_terminal/lift.gd")
const FAR := preload("res://planets/scripts/oscar_terminal/far.gd")
const FARE := preload("res://planets/scripts/oscar_metro/fare.gd")

var bad := []
var _step := ""


func _ready() -> void:
	name = "TripCheck"
	process_mode = Node.PROCESS_MODE_ALWAYS
	if "--terminal_doors_test" in OS.get_cmdline_user_args():
		_doors()
	else:
		_run()


func _now() -> Node:
	return get_tree().current_scene


func ok(yes: bool, words: String) -> void:
	print("TRIP ", "好  " if yes else "不对  ", _step, "：", words)
	if not yes:
		bad.append(_step + "：" + words)


func _until(test: Callable, seconds: float) -> bool:
	var left := seconds
	while left > 0.0:
		if test.call():
			return true
		await get_tree().process_frame
		left -= get_process_delta_time()
	return test.call()


## 等换到 path，并且能走了。
func _arrive(path: String, seconds := 12.0) -> bool:
	var there: bool = await _until(func() -> bool: return _now() != null and _now().scene_file_path == path and _now().is_node_ready(), seconds)
	ok(there, "换到 " + path.get_file())
	if there and path.contains("oscar_terminal"):
		await get_tree().process_frame
		ok(await _until(func() -> bool: return not _now().busy, 8.0), "落地以后能走")
	return there


func _go(path: String) -> bool:
	get_tree().change_scene_to_file(path)
	await get_tree().process_frame
	await get_tree().process_frame
	return await _arrive(path)


func _prompts(where: Node, floor_y: float) -> void:
	var was := I18n.lang
	for code: String in ["en", "zh", "fr"]:
		I18n.lang = code
		where._refresh()
		ok(where.prompt.visible and Rect2(4, floor_y + 1.0, 472, 270.0 - floor_y - 1.0).encloses(where.prompt.get_rect()), "%s 提示「%s」" % [code, where.prompt.text])
	I18n.lang = was
	where._refresh()


func _here(id: String) -> void:
	var got: Dictionary = DevWarp._find_here()
	ok(not got.is_empty() and str(got.room.id) == id, "开发地图认出 %s，得到 %s" % [id, got.get("room", {}).get("id", "没有")])


func _run() -> void:
	if get_tree().has_meta(LIFT.TICKET):
		get_tree().remove_meta(LIFT.TICKET)
	_step = "大厅"
	if not await _arrive(T):
		return _end()
	_here("terminal_1")
	ok(_now()._spot() == "platform", "站台门口有提示")
	_prompts(_now(), 240.0)
	_now().in_cab = true
	_now().cab.pick = 1
	_now()._choose(6)
	ok(not _now().ticket and _now().cab.pick == 6, "没有票，6 层也按得亮")
	_now().in_cab = false

	_step = "大厅到站台"
	get_tree().change_scene_to_file(T)
	await get_tree().process_frame
	await get_tree().process_frame
	await _arrive(T)
	_now()._act("platform")
	if not await _arrive(P):
		return _end()
	var p := _now()
	ok(absf(p.hero.position.x - 118.0) < 3.0 and p.hero.ground == 218.0, "落在大厅门口 %s" % p.hero.position)
	ok(p._spot() == "hall", "门口有提示")
	_prompts(p, 218.0)
	_here("terminal_hall")
	for one: Array in [[248.0, "kiosk", ""], [592.0, "train", "terminal_platform"], [420.0, "", ""]]:
		await p._walk(one[0])
		await get_tree().process_frame
		ok(p._spot() == one[1], "走到 %d 是「%s」" % [one[0], one[1]])
		if one[1] != "":
			_prompts(p, 218.0)
		if one[2] != "":
			_here(one[2])

	_step = "站台到大厅"
	p._act("hall")
	if not await _arrive(T):
		return _end()
	ok(_now().hall.floor_at == 1 and absf(_now().hero.position.x - 952.0) < 3.0 and _now().hero.ground == 240.0, "落在 1 层站台门口 %s" % _now().hero.position)

	_step = "坐地铁来"
	get_tree().set_meta(&"oscar_by_train", true)
	await _go(P)
	p = _now()
	ok(absf(p.hero.position.x - 592.0) < 1.0 and p.cam.position.x == 520.0, "落在车门，镜头左沿 %d" % (p.cam.position.x - 240))
	ok(not get_tree().has_meta(&"oscar_by_train"), "标记读完就删")
	ok(FARE.open_stop("terminal"), "地铁那边开了这一站")
	if FARE.open_stop("terminal"):
		ok(FARE.buy("terminal", "central"), "买到票")
		_prompts(p, 218.0)
		p._act("train")
		if await _until(func() -> bool: return _now() != null and _now().scene_file_path == FARE.TRAIN, 8.0):
			ok(true, "刷票上车")
			await get_tree().create_timer(0.5).timeout
		else:
			ok(false, "刷票上车")
	FARE.trip = {}

	_step = "折跃来"
	get_tree().set_meta(&"oscar_terminal_entry", "warp")
	await _go(T)
	var t := _now()
	ok(t.hall.floor_at == 2, "掉在 2 层")
	_here("terminal_2")

	_step = "去 6 层"
	t.hero.stand(t.hall.lob + 300.0, 240.0)
	await t._enter()
	t._choose(6)
	ok(t.cab.pick == 6, "按得亮 6 层")
	await t._ride(6)
	ok(t.hall.floor_at == 6 and not t.busy, "到了 6 层")
	_here("terminal_6")
	await t._walk(t.hero, 396.0)
	ok(t._spot() != "portal", "离门还远的时候不出提示")
	await t._walk(t.hero, 372.0)
	ok(t._spot() == "portal", "门前有提示")
	_prompts(t, 240.0)
	_step = "去砂岩星"
	await _enter_door("canyon")
	if _now().scene_file_path.ends_with("sand_town.tscn"):
		await get_tree().create_timer(3.0).timeout
		ok(_now().save_to == "", "没碰真的存档")
		ok(not get_tree().has_meta(&"sand_from_oscar"), "那头读走了标记")
	_end()


## 按 E 走进去，每一帧看着：人还在门外的时候画面不许黑，全黑以前不许换场景。
func _enter_door(id: String) -> void:
	var seen := {"early": false, "dark": 0.0, "deep": false}
	var look := func() -> void:
		var t := _now()                # 不从外头带进来：换完场景它就没了
		if t == null or t.scene_file_path != T:
			return
		if t.veil.modulate.a > 0.01 and not t.hall.walker_in:
			seen.early = true
		seen.dark = maxf(seen.dark, t.veil.modulate.a)
		seen.deep = seen.deep or t.hall.walker_in and t.hero.view == t.BODY.BACK
	get_tree().process_frame.connect(look)
	_now()._act("portal")
	var there: String = FAR.PLACES[id].scene
	var got: bool = await _until(func() -> bool: return _now() != null and _now().scene_file_path == there, 40.0)
	get_tree().process_frame.disconnect(look)
	ok(got, "换到 " + there.get_file())
	ok(seen.deep and not seen.early and seen.dark > 0.95, "进了门里才黑，全黑才换 %s" % seen)


func _doors() -> void:
	if not await _arrive(T):
		return _end()
	for f in range(3, 7):
		for door: Dictionary in LIFT.data().floors[str(f)].doors:
			var id: String = door.id
			_step = "从 %s 回来" % id
			get_tree().set_meta(&"oscar_terminal_entry", "back:" + id)
			await _go(T)
			var t := _now()
			ok(not get_tree().has_meta(&"oscar_terminal_entry"), "标记读完就删")
			ok(t.hall.floor_at == f and absf(t.hero.position.x - door.x) < 4.0, "站在 %d 层那扇门前 %s" % [f, t.hero.position])
			ok(t.hero.view == t.BODY.SIDE and t.hero.z_index == 0 and not t.hall.walker_in and t.hero.visible and t.veil.modulate.a < 0.05, "人在门外，画面亮着")
			await get_tree().create_timer(0.6).timeout
			ok(absf(t.hero.position.y - float(door.foot)) <= 4.0, "脚踩在 %d 行，门前是 %d" % [t.hero.position.y, door.foot])
			ok(t._spot() == "portal", "门前有提示")
			_prompts(t, 248.0)
			_here("terminal_" + id)
			await _slope(t, door)
			await t._walk(t.hero, float(door.x) - 12.0)
			_step = "进 " + id
			if not FAR.open(id):
				t._act("portal")
				ok(await _until(func() -> bool: return not t.busy, 3.0), "手还回来了")
				await get_tree().create_timer(0.4).timeout
				ok(_now() == t and t.hall._wink > 0.0 and t.prompt.visible and not t.prompt.text.contains("E  "), "还在站里，猫睁着一只眼，提示「%s」" % t.prompt.text)
				await get_tree().create_timer(2.4).timeout
				ok(t.hall._wink < 0.0 and t.prompt.text.begins_with("E  "), "猫又睡了，提示换回「%s」" % t.prompt.text)
				continue
			if id == "snow":               # 换不过去的那一回：从门里走回来，站在门前，还能走
				t._shut = true
				t._act("portal")
				ok(await _until(func() -> bool: return t.hall.walker_in, 6.0) and await _until(func() -> bool: return not t.busy, 6.0), "没去成，走回来了")
				ok(_now() == t and t.hero.view == t.BODY.SIDE and not t.hall.walker_in and t.veil.modulate.a < 0.05 and t._spot() == "portal", "站在门前，画面亮着")
				t._shut = false
			await _enter_door(id)
	_end()


## 从门的一边走到另一边，每一帧看触手：扒住的尖不许陷进去、不许悬空。
func _slope(t: Node, door: Dictionary) -> void:
	var worst := [0.0, 0.0]
	var look := func() -> void:
		for l in t.hero.legs:
			if l.st == t.BODY.GRIP:
				var off: float = l.tip.y - t.hall.foot(l.tip.x)
				worst[0] = maxf(worst[0], off)
				worst[1] = minf(worst[1], off)
	get_tree().process_frame.connect(look)
	for x: float in [door.x - 120.0, door.x + 120.0, float(door.x)]:
		await t._walk(t.hero, clampf(x, 34.0, t.hall.wide - 34.0))
	get_tree().process_frame.disconnect(look)
	ok(worst[0] <= 1.5 and worst[1] >= -4.0, "走过去走回来，触手最多陷 %.1f 格、悬 %.1f 格" % [worst[0], -worst[1]])


func _end() -> void:
	print("TERMINAL_TRIP ", "通过" if bad.is_empty() else "没过 " + str(bad))
	get_tree().quit()
