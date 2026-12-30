extends Node
## 真跑一遍换场景：大厅 → 站台 → 大厅；坐地铁落在车门、买票上车；没票上不了 6 层；折跃来 → 有票 → 6 层 → 砂岩星。
## 挂在 root 上，换场景不丢。走的都是游戏里按 E 之后的那几个函数。日志里看 TERMINAL_TRIP 通过，和 SCRIPT ERROR 是不是 0。
## 参数名以 test 结尾，砂岩星那边就不读也不写真的存档。
const T := "res://planets/scenes/oscar_terminal.tscn"
const P := "res://planets/scenes/oscar_terminal_platform.tscn"
const LIFT := preload("res://planets/scripts/oscar_terminal/lift.gd")
const FARE := preload("res://planets/scripts/oscar_metro/fare.gd")

var bad := []
var _step := ""


func _ready() -> void:
	name = "TripCheck"
	process_mode = Node.PROCESS_MODE_ALWAYS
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
	ok(not LIFT.can(6, _now().ticket), "坐地铁来的没有回程票")
	_now().in_cab = true
	_now().cab.pick = 1
	_now()._choose(6)
	ok(_now().cab.pick == 1, "没票按不亮 6 层")
	await _until(func() -> bool: return not _now().busy or _now().dialog.is_open(), 1.0)
	if _now().dialog.is_open():
		_now().dialog.close_box()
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
	ok(t.hall.floor_at == 2 and t.ticket, "掉在 2 层，手里有回程票")
	_here("terminal_2")

	_step = "去 6 层"
	t.hero.stand(t.hall.lob + 300.0, 240.0)
	await t._enter()
	t._choose(6)
	ok(t.cab.pick == 6, "有票按得亮 6 层")
	await t._ride(6)
	ok(t.hall.floor_at == 6 and not t.busy, "到了 6 层")
	_here("terminal_6")
	await t._walk(t.hero, 396.0)
	ok(t._spot() != "depart", "离门还远的时候不出折跃的提示")
	await t._walk(t.hero, 372.0)
	ok(t._spot() == "depart", "门前有提示")
	_prompts(t, 240.0)
	var code := preload("res://planets/scripts/oscar_terminal/depart.gd").melt(t.hero._view.material.shader).code
	ok(code.count("void fragment()") == 1 and code.count("going(COLOR") == 1 and code.count("{") == code.count("}"), "散掉的那几行接上了")

	_step = "回砂岩星"
	t._act("depart")
	if await _until(func() -> bool: return _now() != null and _now().scene_file_path.ends_with("sand_town.tscn"), 40.0):
		ok(true, "换到 sand_town")
		ok(not get_tree().has_meta(LIFT.TICKET), "回程票用掉了")
		await get_tree().create_timer(3.0).timeout
		ok(_now().save_to == "", "没碰真的存档")
		ok(not get_tree().has_meta(&"sand_from_oscar"), "那头读走了标记")
	else:
		ok(false, "换到 sand_town")
	_end()


func _end() -> void:
	print("TERMINAL_TRIP ", "通过" if bad.is_empty() else "没过 " + str(bad))
	get_tree().quit()
