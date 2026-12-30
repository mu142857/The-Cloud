extends SceneTree
## 地铁四站两两十二趟，无窗口真坐一遍：开线路图、按方向键选站、付钱收票、打孔、上车、坐到站、走到门口按 E 下车，看落在哪。
## zsh planets/tools/gt_headless.sh 400 日志 -s res://planets/tools/oscar_metro_rides.gd -- --ride_test [--only=terminal]
## 日志里十二行 RIDE，最后一行「完，出错 0」，SCRIPT ERROR 是 0 才算过。
const STOPS := ["central", "visit", "law", "terminal"]
const KEYS := {"up": KEY_UP, "down": KEY_DOWN, "left": KEY_LEFT, "right": KEY_RIGHT}

var fare: GDScript
var bad := 0


func _initialize() -> void:
	_all.call_deferred()


func _frames(n: int) -> void:
	for i in n:
		await process_frame


func _press(panel: Control, code: int) -> void:
	var e := InputEventKey.new()
	e.keycode = code
	e.pressed = true
	panel._input(e)


## 按住、松开一个键，和真键盘一样走 Input
func _hold(code: int, down: bool) -> void:
	var e := InputEventKey.new()
	e.keycode = code
	e.pressed = down
	Input.parse_input_event(e)


## 从没选中的状态，最少按几下、按哪几个键能选到。真的按在界面上。
func _choose(panel: Control, to: String) -> Array:
	var tries := [[]]
	while not tries.is_empty():
		var path: Array = tries.pop_front()
		panel.pick = ""
		for k: String in path:
			_press(panel, KEYS[k])
		if panel.pick == to:
			return path
		if path.size() < 3:
			for k: String in KEYS:
				tries.append(path + [k])
	return ["选不到"]


func _all() -> void:
	await _frames(5)
	fare = load("res://planets/scripts/oscar_metro/fare.gd")
	var only := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--only="):
			only = a.trim_prefix("--only=")
	for a: String in STOPS:
		for b: String in STOPS:
			if a != b and (only == "" or only in [a, b]):
				await _one(a, b)
	print("RIDE 完，出错 %d" % bad)
	quit(1 if bad > 0 else 0)


func _one(a: String, b: String) -> void:
	var stage := Node2D.new()                                  # 空台子，只放一台售票机和读卡器
	root.add_child(stage)
	if current_scene:
		current_scene.queue_free()
	current_scene = stage
	await _frames(2)
	fare._demo = 300
	fare.ticket = {}
	var kiosk: Node2D = load("res://planets/scripts/oscar_metro/kiosk.gd").new()
	var reader: Node2D = load("res://planets/scripts/oscar_metro/reader.gd").new()
	kiosk.from = a
	reader.from = a
	stage.add_child(kiosk)
	stage.add_child(reader)
	kiosk.open()
	while kiosk.panel._shown < 1.0:
		await process_frame
	var keys := _choose(kiosk.panel, b)
	for i in 1200:                                             # 按一下付钱，票吐出来再按一下收走
		if kiosk.panel == null:
			break
		if i % 40 == 0:
			_press(kiosk.panel, KEY_E)
		await process_frame
	var paid: int = 300 - fare.money()
	var to: String = await reader.punch()
	var began: bool = to == b and fare.ride(stage, a, b)
	await _frames(4)
	var car := current_scene
	if not began or car == null or not car.get("_riding"):
		bad += 1
		print("RIDE %s → %s 没上成车：票去 %s，付了 %d" % [a, b, to, paid])
		return
	var trip: float = car.outside.data.total
	var way: int = car.outside.way
	var out: Object = car.outside
	var seen := 0
	var black := 0
	while car.t < trip + 0.9:
		await process_frame
		if out._marks.has("terminal") and out._marks["terminal"].visible:
			seen += 1
		if out._covered():
			black += 1
	var rest: float = absf(out.gone - out.data.end)
	var clock := 0
	_hold(KEY_RIGHT, true)                                     # 上车站的地方够不着门，真按着方向键走过去
	while not car._at_door() and clock < 240:
		clock += 1
		await process_frame
	_hold(KEY_RIGHT, false)
	await _frames(2)
	clock = 0
	car._act()
	while is_instance_valid(car) and current_scene == car and clock < 240:
		clock += 1
		await process_frame
	await _frames(3)
	var now := current_scene
	var hero: Node2D = now.get("hero") if now else null
	var cam: Variant = now.get("cam") if now else null
	var left := "?"
	if cam is Camera2D:
		left = str(cam.position.x - 240.0)
	var right_place: bool = now != null and hero != null and now.scene_file_path == fare.SCENES[b] and not has_meta(&"oscar_by_train")
	if not right_place or rest > 0.01 or paid != fare.price(a, b) or keys == ["选不到"]:
		bad += 1
	print("RIDE %s → %s 按 %s 付 %d %d 秒 往%s 停偏 %.2f 塔露面 %.1f 秒 隧道 %.1f 秒 下车在 %s x=%s 镜头左沿 %s %s" % [a, b, "".join(keys.map(func(k: String) -> String: return {"up": "↑", "down": "↓", "left": "←", "right": "→"}.get(k, k))), paid, int(trip), "右" if way > 0 else "左", rest, seen / 60.0, black / 60.0, now.scene_file_path.get_file() if now else "无", str(hero.position.x) if hero else "?", left, "对" if right_place else "不对"])
