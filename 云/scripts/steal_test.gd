extends Node
## 偷窃原型单独试玩（12-09）：scenes/steal_test.tscn。编辑器里打开这个场景按 F6，或
##   godot --path . scenes/steal_test.tscn
## 玩法、操作见 scripts/steal.gd 文件头；设计见 docs/小偷玩法_设计.md。
## 命令行（-- 后面）：--auto  自动玩（自己扔石子、挑性价比最好的打），一轮结束打一行 STEAL_QA 然后退出。
##                    --scale=1  窗口开成几倍（1～3，2 = 960×540；4 = 最大化，默认）。截图时默认 2。
##                    --size=1920x1009  截图时窗口开成这么大（看不是整数倍的窗口）。
##                    --shot=目录  在几个时刻各截一张图（QA 看画面用），窗口在屏幕外；启动时再加 --position -6000,-6000 就完全看不见。
##                    --wrist=目录  截手腕；--slap=目录  截他伸手进来摸；--lie=目录  截前后矛盾；--smooth  量手腕转得匀不匀；--fit  量对话文字放不放得下；--loop  买、偷、结算、回市集走一整圈（这三个可以 --headless）。
##                    --talk=目录  让摊主把每句话说一遍并逐帧截图；--lang=zh/en/fr  这一次用哪种语言（不存）。
## 作者 12-23（换了电脑以后）：「全屏但是窗口化啊，我还要干别的事情呢」→ 默认开成最大化的普通窗口：有标题栏、不置顶。
## 不改、不存玩家的设置。启动时加 --maximized，免得先闪一下全屏。
##   - / = 键：窗口 1～3 倍、最大化；M 键：静音 / 取消静音；Esc：缩到任务栏。
## 编辑器开着「嵌入游戏窗口」时窗口大小由编辑器管，这里改不了。

const STEAL := preload("res://scripts/steal.gd")
const MEET := preload("res://scripts/steal_meet.gd")
const MAX_SCALE := 4          # 这一档 = 最大化

var _g   # steal.gd（不写类型：要读它脚本里的变量）
var _auto := false
var _hidden := false          # --shot：窗口放到屏幕外面，不抢焦点（作者 12-23：「怎么一开就开两个窗口」）
var _scale := MAX_SCALE
var _shot_size := Vector2i(960, 540)


func _ready() -> void:
	GameSettings.load_and_apply()
	_auto = "--auto" in OS.get_cmdline_user_args()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--scale="):
			_scale = clampi(int(a.trim_prefix("--scale=")), 1, MAX_SCALE)
			_shot_size = Vector2i(480, 270) * _scale
		elif a.begins_with("--size="):
			var wh := a.trim_prefix("--size=").split("x")
			_shot_size = Vector2i(int(wh[0]), int(wh[1]))
		elif a.begins_with("--shot="):
			_hidden = true
			_shots.call_deferred(a.trim_prefix("--shot="))
		elif a.begins_with("--talk="):
			_hidden = true
			_talk.call_deferred(a.trim_prefix("--talk="))
		elif a.begins_with("--wrist="):
			_hidden = true
			_wrists.call_deferred(a.trim_prefix("--wrist="))
		elif a.begins_with("--slap="):
			_hidden = true
			_slap.call_deferred(a.trim_prefix("--slap="))
		elif a.begins_with("--lie="):
			_hidden = true
			_lie.call_deferred(a.trim_prefix("--lie="))
		elif a == "--smooth":
			_smooth.call_deferred()
		elif a == "--loop":
			_loop.call_deferred()
		elif a == "--fit":
			_fit.call_deferred()
		elif a.begins_with("--lang="):       # 只给 QA 看别的语言，不存
			I18n.lang = a.trim_prefix("--lang=")
	_small_window.call_deferred()
	var layer := CanvasLayer.new()
	add_child(layer)
	_g = STEAL.new()
	_g.name = "steal"
	_g._auto = _auto
	_g.skip_meet = _hidden and not Array(OS.get_cmdline_user_args()).any(func(a): return str(a).begins_with("--shot="))      # 只看某一处的截图：跳过市集
	layer.add_child(_g)
	_g.finished.connect(_on_finished)
	_g.start_standalone()


func _shots(dir: String) -> void:
	var at := {"0a": 0.5, "0b": 1.7, "1a": 2.15, "1b": 2.45, "1c": 2.75, "1d": 3.05, "1e": 3.35, "2play": 5.2, "3play": 6.6, "4play": 8.1, "5play": 9.4, "6play": 11.0, "7play": 15.0, "8play": 27.0}
	var t0 := 0.0
	for k in at:
		await get_tree().create_timer(at[k] - t0).timeout
		t0 = at[k]
		if k == "0b":                        # 市集里选「偷」
			_g._meet.choose(1)
		if not _auto and k == "2play":       # 不自动玩时摆个姿势：瞄着瓶子
			_g._aim = -1.389
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%s.png" % [dir, k])
		print("STEAL_SHOT %s gaze=%s mouse=%s win=%s" % [k, _g._gaze, DisplayServer.mouse_get_position(), get_window().position])


## --wrist=目录：从左到右瞄一遍，再往左上发射一次，每一步截包口那一块（看手腕有没有断开）
func _wrists(dir: String) -> void:
	await get_tree().create_timer(2.0).timeout
	for k in 7:
		_g._aim = lerpf(_g.AIM_MIN, _g.AIM_MAX, k / 6.0)
		await get_tree().create_timer(0.4).timeout
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/a%d.png" % [dir, k])
	_g._aim = -2.6
	await get_tree().create_timer(0.3).timeout
	_g._fire()
	for k in 24:
		await get_tree().create_timer(0.05).timeout
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/f%02d.png" % [dir, k])
	get_tree().quit()


## --lie=目录：把六道会再问的题都试一遍，先答一个，再问时一次对得上、一次改口；最后真的走一遍流程截图
func _lie(dir: String) -> void:
	await get_tree().create_timer(1.5).timeout
	_g.set_process(false)
	var n := 0
	for q in _g._talk["questions"]:
		if not q.has("again"):
			continue
		for lie in [false, true]:
			_g._beliefs.clear()
			_g._facts.clear()
			_g._said.clear()
			_g._attn = 0.6
			_g._chat_n = 1
			_g._q = q
			_g._opts = q["opts"].duplicate()
			_g._sel = 0
			_g._choose(false)
			var early: bool = _g._ask_again()      # 太早不该问
			_g._chat_n = 1 + _g.AGAIN_GAP
			var asked: bool = _g._ask_again()
			_g._open_pick()
			for k in _g._opts.size():
				if _g._opts[k].has("lie") == lie:
					_g._sel = k
			_g._choose(false)
			_g._chat_t = 1.0
			_g._chat_tick(0.0)
			var ok: bool = not early and asked and absf(_g._attn - (0.25 if lie else 0.95)) < 0.01 and (_g._talk["liar"] in _g._beliefs) == lie
			n += int(not ok)
			print("STEAL_LIE %s 改口=%s %s %s" % [q["id"], lie, "对" if ok else "错", _g._say])
	print("STEAL_LIE 错 %d" % n)
	_g._new_round()
	_g.set_process(true)
	var shot := 0
	var was := ""
	while _g._again_n == 0 or _g._chat != "gap":
		await get_tree().create_timer(0.1).timeout
		if _g._chat == "pick" and _g._chat_t > 0.6:
			if _g._again_n > 0:
				for k in _g._opts.size():
					if _g._opts[k].has("lie"):
						_g._sel = k
			await _snap_to("%s/%d_pick.png" % [dir, shot], _g._again_n > 0)
			_g._choose(false)
		if _g._chat != was and _g._again_n > 0:
			was = _g._chat
			await get_tree().create_timer(0.6 if was == "react" else 0.05).timeout
			await _snap_to("%s/%d_%s.png" % [dir, shot, was], true)
			shot += 1
	get_tree().quit()


func _snap_to(path: String, on: bool) -> void:
	if on:
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(path)


## --smooth：各个角度各发一次，每帧（按 60 帧算）看手套转得匀不匀，可以 --headless。
## 抽 = 往一边转了又马上往回转；back = 这样来回了几次，turn = 一帧最多转多少度，jump = 手腕一帧最多比手多跑多远
func _smooth() -> void:
	_g.set_process(false)
	_g.mode = "play"
	var back := 0
	var turn := 0.0
	var jump := 0.0
	for k in 180:                  # 60 个角度 × 不按 / 按左 / 按右
		_g._aim = lerpf(_g.AIM_MIN, _g.AIM_MAX, (k % 60) / 59.0)
		_g._steer = [0.0, -1.0, 1.0][k / 60]
		_g._reset_hook()
		_g._hand_a = _g._aim
		_g._fire()
		var last: float = _g._hand_a
		var sign_was := 0.0
		var flips := 0
		while _g._hook != "idle":
			var w: Vector2 = _g._wrist()
			_g._hook_tick(1.0 / 60.0)
			_g._hand_tick(1.0 / 60.0)
			if _g._hook != "idle":
				jump = maxf(jump, w.distance_to(_g._wrist()) - 520.0 / 60.0)
			var d: float = rad_to_deg(_g._hand_a - last)
			last = _g._hand_a
			turn = maxf(turn, absf(d))
			if absf(d) > 1.5:
				if sign_was != 0.0 and signf(d) != sign_was and _g._bounces < 2:
					flips += 1
					if flips > 1:         # 刚过弯就抓到东西：往回收时倒着转一次，是应该的
						back += 1
				sign_was = signf(d)
		for it in _g._items:
			it["taken"] = false
		for i in _g._items.size():
			_g._items[i]["pos"] = _g.ITEMS[i]["pos"]
	# 偏多少：往上直着打，飞 150 像素，按右和按左差多远
	for sd in [0.0, -1.0, 1.0]:
		for it in _g._items:
			it["taken"] = true
		_g._aim = -PI / 2.0
		_g._reset_hook()
		_g._fire()
		_g._steer = sd
		while _g._hook == "out" and _g._len < 150.0:
			_g._hook_tick(1.0 / 60.0)
		print("STEAL_STEER %d 偏 %.1f 像素，拐 %.1f 度" % [sd, _g._tip.x - _g.WRIST.x, rad_to_deg(_g._dir.angle()) + 90.0])
	print("STEAL_SMOOTH back=%d turn=%.0f jump=%.1f" % [back, turn, jump])
	get_tree().quit()


## --loop：走完整一圈，可以 --headless：买两次 → 偷 → 手里抓着东西时时间到 → 结算 → 回市集 → 再偷。
## 每帧看有没有硬切：手和两边面板一帧最多挪多远，拉开的进度有没有跳
func _loop() -> void:
	var seen: Array = []
	var jump := 0.0
	var was_tip: Vector2 = _g._tip
	var was_side := 0.0
	var was_enter := 0.0
	var bought := 0
	var laps := 0
	var t := 0.0
	while t < 60.0 and not (laps == 1 and _g.mode == "play" and _g._phase_t > 0.3):
		await get_tree().process_frame
		var dt := get_process_delta_time()
		t += dt
		if seen.is_empty() or seen.back() != _g.mode:
			seen.append(_g.mode)
			if _g.mode == "play":
				_g._time = 6.0
		match _g.mode:
			"meet":
				if _g._meet._st == "pick" and _g._meet._st_t > 0.3:
					_g._meet.choose(0 if bought < 2 else 1)
					bought += 1
			"play":
				if _g._hook == "idle" and _g._time < 5.0:
					_g._aim = -1.389
					_g._fire()
				if _g._hook == "back" and _g._held >= 0 and _g._path.size() == 1 and _g._tip.y < 200.0:
					_g._time = 0.0
			"result":
				if _g._phase_t > 0.8:
					laps += 1
					_g._go_back()
		if _g.mode in ["play", "settle"] and _g._phase_t > dt * 2.0:
			jump = maxf(jump, was_tip.distance_to(_g._tip) / maxf(dt, 0.001) / 60.0)
		jump = maxf(jump, absf(_g._side - was_side) * 96.0 if _g.mode == "settle" else 0.0)
		if _g.mode in ["enter", "leave"] and absf(_g._enter - was_enter) > 0.05:
			print("STEAL_LOOP 拉开的进度跳了 ", was_enter, " → ", _g._enter)
		was_tip = _g._tip
		was_side = _g._side
		was_enter = _g._enter
	print("STEAL_LOOP %s 买=%d 偷到=%d 每帧最多挪 %.1f 像素" % [" ".join(seen), mini(bought, 2), _g._loot.size(), jump])
	get_tree().quit()


## --slap=目录：走神条放空 → 他伸手进来；朝他的手出手，第一次挣脱，之后不挣；再让他早点抽走
func _slap(dir: String) -> void:
	await get_tree().create_timer(1.8).timeout
	_g._attn = 0.0
	var n := 0
	var log := []
	var was := ""
	for k in 220:
		await get_tree().create_timer(0.05).timeout
		if _g._reach == "feel" and _g._hook == "idle":
			_g._aim = clampf((_g._rp - _g.WRIST).angle(), _g.AIM_MIN, _g.AIM_MAX)
			_g._fire()
		if _g._hook == "caught" and was != "caught" and _g._held < 0:      # 手里塞一件，看带着东西逃和被拿回去
			_g._held = _g._touched
		if _g._hook == "caught" and _g._touched == 1 and k % 3 == 0:
			_g._tug_key(1 if _g._tug_side < 0 else -1)
		if _g._hook != was:
			log.append("%s%d" % [_g._hook, _g._held])
		was = _g._hook
		if _g._reach != "" and k % 2 == 0:
			await _snap_to("%s/%03d_%s_%s.png" % [dir, n, _g._reach, _g._hook], true)
			n += 1
		elif n > 0 and _g._reach == "":
			break
	print("STEAL_REACH touched=%d loot=%s %s" % [_g._touched, _g._loot, " ".join(log)])
	get_tree().quit()


## --fit：量每种语言的选项、问话、结算能不能放进框里（不开窗口也能跑：--headless）
func _fit() -> void:
	var bad := 0
	for li in 3:
		var one := func(t: Array, lim: float, what: String) -> int:
			var w: float = _g._font.get_string_size(t[li], HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x
			if w > lim:
				print("STEAL_FIT %s %d>%d %s" % [what, w, lim, t[li]])
			for ch: String in t[li]:
				if not _g._font.has_char(ch.unicode_at(0)):
					print("STEAL_FIT 缺字 %s %s" % [ch, t[li]])
			return int(w > lim)
		for k in ["hello", "back", "sold", "more"]:
			bad += one.call(MEET.TXT[k], 474.0 - MEET.SAY_X - 14.0, "市集的话")
		for k in ["buy", "steal"]:
			bad += one.call(MEET.TXT[k], MEET.MENU.size.x - 21.0, "买 / 偷")
		bad += one.call(MEET.TXT["radish"], 56.0, "买到")
		var says: Array = _g._talk["reach"] + _g.MUTTER
		var opts: Array = _g._talk["topics"].duplicate()
		says += _g._talk["again_ok"]
		for k in ["feel", "take", "done", "free", "lose"]:
			for row in _g._talk[k]:
				bad += one.call(row, 170.0, "包里飘的字")
		for k in ["nudge", "enter", "grab", "fine"]:
			bad += one.call(_g.TXT[k], 78.0, "按键提示")
		bad += one.call(_g._talk["liar"], 290.0, "结算")
		for q in _g._talk["questions"]:
			says.append(q["q"])
			if q.has("again"):
				says.append(q["again"])
				for o in q["opts"]:
					for row in _g._talk["again_bad"]:
						says.append([0, 1, 2].map(func(i): return row[i] % o["t"][i]))
			opts.append_array(q["opts"])
		for o in opts:
			bad += one.call(o["t"], _g.OPT.size.x - 12.0, "选项")
			says.append(o["r"])
			if o.has("act") and not _g.ACTS.has(o["act"]):
				print("STEAL_FIT 没有这个动作 ", o["act"])
			if o.has("belief"):
				bad += one.call(o["belief"], 290.0, "结算")
		for r in says:
			var rows: Array = _g._wrap(r[li], 140.0)
			if rows.size() > 3:
				bad += 1
				print("STEAL_FIT 话太长 ", rows)
	print("STEAL_FIT bad=%d" % bad)
	get_tree().quit()


## --talk=目录：让他把每句话说一遍，每 0.1 秒截一张立绘（QA 看嘴用），窗口在屏幕外
func _talk(dir: String) -> void:
	await get_tree().create_timer(2.0).timeout
	var n := 0
	for lines: Array in [_g.HAWK, _g.MUTTER]:
		for k in lines.size():
			_g._say = I18n.row_text(lines[k])
			_g._say_t = 0.0
			_g._play((_g.HAWK_ACT if lines == _g.HAWK else _g.MUTTER_ACT)[k])
			if lines == _g.MUTTER:
				_g._react_t = 1.6
			while _g._say != "" and _g._say_t < _g._say.length() * _g._say_step() + 0.9:
				await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().get_region(Rect2i(0, 0, 960, 170)).save_png("%s/t%03d.png" % [dir, n])       # 存图要时间，实际间隔比 0.1 秒长一点
				print("STEAL_TALK %d jaw=%d expr=%d act=%s pose=%s %s" % [n, _g._jaw(), _g._expr(), _g._act, _g._pose, _g._say])
				n += 1
				await get_tree().create_timer(0.1).timeout
	get_tree().quit()


func _on_finished() -> void:
	if not _auto:
		return
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shot="):
			await get_tree().create_timer(0.4).timeout
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png(a.trim_prefix("--shot=") + "/8result.png")
	var names: Array = []
	var total := 0
	for idx in _g._loot:
		names.append(_g._items[idx]["id"])
		total += int(_g._items[idx]["v"])
	print("STEAL_QA end=%s loot=%s value=%d touched=%d time_left=%.1f" % [_g._end, ",".join(names), total, _g._touched, _g._time])
	get_tree().quit()


func _small_window() -> void:
	if Engine.is_embedded_in_editor():
		return
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
	if _hidden:
		DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS, true)
		DisplayServer.window_set_size(_shot_size)
		DisplayServer.window_set_position(Vector2i(-6000, -6000))
		return
	var size := Vector2i(480, 270) * mini(_scale, 2 if _scale == MAX_SCALE else 3)      # 最大化时：还原以后是 2 倍
	DisplayServer.window_set_size(size)
	var scr := DisplayServer.screen_get_usable_rect(DisplayServer.window_get_current_screen())
	DisplayServer.window_set_position(scr.position + (scr.size - size) / 2)
	if _scale == MAX_SCALE:
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_MAXIMIZED)


func _unhandled_input(event: InputEvent) -> void:
	var ke := event as InputEventKey
	if ke == null or not ke.pressed or ke.echo:
		return
	match ke.keycode:
		KEY_MINUS, KEY_KP_SUBTRACT:
			_scale = maxi(1, _scale - 1)
			_small_window()
		KEY_EQUAL, KEY_KP_ADD:
			_scale = mini(MAX_SCALE, _scale + 1)
			_small_window()
		KEY_ESCAPE:          # 藏起来：缩到任务栏
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_MINIMIZED)
		KEY_M:
			var bus := AudioServer.get_bus_index("Master")
			AudioServer.set_bus_mute(bus, not AudioServer.is_bus_mute(bus))
