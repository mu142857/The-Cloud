extends SceneTree
## 金融街三家打工，各自动玩三遍，无窗口：只用键盘玩完、只用鼠标玩完、中途按 X 走。按键和鼠标都是真的发事件，不直接叫函数。
## zsh planets/tools/gt_headless.sh 400 日志 -s res://planets/tools/oscar_jobs_check.gd
## 最后一行「JOBS 完，出错 0」，SCRIPT ERROR 是 0 才算过。只查一家：后面加 -- --only=canteen
const AT := "res://planets/scripts/oscar_mall/jobs/"

var bad := 0
var held := 0
var beat := 0.0
var layer := CanvasLayer.new()


func _initialize() -> void:
	_all.call_deferred()


func _ok(yes: bool, words: String) -> void:
	if not yes:
		bad += 1
	print("JOBS ", "好  " if yes else "不对  ", words)


func _all() -> void:
	await process_frame
	root.add_child(layer)
	var only := ""
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--only="):
			only = arg.trim_prefix("--only=")
	for one: String in ["canteen", "shoes", "auction"]:
		if (only != "" and one != only) or not ResourceLoader.exists(AT + one + ".gd"):
			continue
		for lang: String in ["zh", "en", "fr"]:
			I18n.lang = lang
			await _play(one, ["key", "mouse", "quit"][["zh", "en", "fr"].find(lang)])
	print("JOBS 完，出错 %d" % bad)
	quit(1 if bad > 0 else 0)


func _play(one: String, how: String) -> void:
	var job: Control = load(AT + one + ".gd").new()
	layer.add_child(job)
	var got := {"n": 0, "pay": -1}
	job.done.connect(func(pay: int) -> void:
		got.n += 1
		got.pay = pay)
	job.open({})
	beat = 0.0
	var sec := 0.0
	var seen := {}
	while got.n == 0 and sec < 180.0:
		await process_frame
		var dt := root.get_process_delta_time()
		sec += dt
		beat += dt
		seen[job.mode] = true
		if how == "quit" and sec > 14.0:
			_tap(KEY_X)
			how = "gone"
		elif how != "gone":
			call("_" + one, job, how == "mouse", dt)
	_key(0)
	await process_frame
	await process_frame
	_ok(got.n == 1, "%s %s：%.0f 秒收工，挣 %d，走过 %s" % [one, how, sec, got.pay, ", ".join(seen.keys())])
	_ok(got.pay > 0 if how != "gone" else got.pay >= 0, "%s %s：工钱" % [one, how])
	_ok(sec < 125.0, "%s %s：两分钟以内" % [one, how])
	_ok(not job.visible, "%s %s：收下去了" % [one, how])
	job.queue_free()
	await process_frame


# ---------------------------------------------------------------- 手

## 换着按住一个方向键，0 是都松开。
func _key(way: int) -> void:
	if way == held:
		return
	for pair: Array in [[held, false], [way, true]]:
		if pair[0] != 0:
			_send(KEY_LEFT if pair[0] < 0 else KEY_RIGHT, pair[1])
	held = way


func _send(code: Key, on: bool) -> void:
	var e := InputEventKey.new()
	e.keycode = code
	e.physical_keycode = code
	e.pressed = on
	Input.parse_input_event(e)


func _tap(code: Key) -> void:
	_send(code, true)
	_send(code, false)


func _move(at: Vector2) -> void:
	var e := InputEventMouseMotion.new()
	e.position = root.get_final_transform() * at
	e.global_position = e.position
	Input.parse_input_event(e)


func _click(at: Vector2) -> void:
	for on in [true, false]:
		var e := InputEventMouseButton.new()
		e.button_index = MOUSE_BUTTON_LEFT
		e.position = root.get_final_transform() * at
		e.global_position = e.position
		e.pressed = on
		Input.parse_input_event(e)


# ---------------------------------------------------------------- 三家各怎么玩

func _canteen(job: Control, mouse: bool, _dt: float) -> void:
	if job.mode != "shake":
		_key(0)
		return
	var left: int = job._left()
	if left <= 1:
		_key(0)
		if beat > 0.7:
			beat = 0.0
			if mouse:
				_click(job.hint.get_rect().get_center())
			else:
				_tap(KEY_E)
	elif mouse:
		_move(Vector2(240.0 + 34.0 * sin(job.clock * 12.0), 150))
		beat = 0.0
	else:
		_key(1 if fmod(job.clock, 0.46) < 0.23 else -1)
		beat = 0.0


## 来回擦。山羊缩过脚以后放轻。鼠标那遍盯着头一块还没亮的地方左右拉。
func _shoes(job: Control, mouse: bool, _dt: float) -> void:
	if not job.mode in ["rub", "beg"]:
		_key(0)
		return
	var soft: bool = job.who == "goat" and job.winced
	if mouse:
		var foot: Object = job.feet[job.cur]
		var shape: Dictionary = job.info.foot[foot.kind]
		var first := 0
		for i in foot.wear.size():
			if foot.wear[i] < 1.0:
				first = i
				break
		var wide: float = shape.box[2] - shape.box[0]
		_move(foot.at + Vector2((shape.box[0] + shape.box[2]) / 2.0 + wide * 0.42 * sin(job.t * (4.5 if soft else 7.5)), shape.bits[first][1]))
	elif soft:
		_key(0 if fmod(job.clock, 0.4) < 0.16 else 1 if fmod(job.clock, 0.8) < 0.4 else -1)
	else:
		_key(1 if fmod(job.clock, 0.56) < 0.28 else -1)


## 看他的样子，到舍不得了就不举。鼠标那遍中间两件故意举过头，要走到「收回去」。
func _auction(job: Control, mouse: bool, _dt: float) -> void:
	if job.mode != "wait" or job.t < 0.55:
		beat = 0.0
		return
	if beat > 0.1 and (job.mood < 4 or mouse and job.no in [1, 2]):
		beat = 0.0
		if mouse:
			_click(Vector2(200, 150))
		else:
			_tap(KEY_E)
