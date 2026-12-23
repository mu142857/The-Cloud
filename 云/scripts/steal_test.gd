extends Node
## 偷窃原型单独试玩（12-09）：scenes/steal_test.tscn。编辑器里打开这个场景按 F6，或
##   godot --path . scenes/steal_test.tscn
## 玩法、操作见 scripts/steal.gd 文件头；设计见 docs/小偷玩法_设计.md。
## 命令行（-- 后面）：--auto  自动玩（自己扔石子、挑性价比最好的打），一轮结束打一行 STEAL_QA 然后退出。
##                    --scale=1  窗口开成几倍（1～3，2 = 960×540；4 = 最大化，默认）。截图时默认 2。
##                    --size=1920x1009  截图时窗口开成这么大（看不是整数倍的窗口）。
##                    --shot=目录  在几个时刻各截一张图（QA 看画面用），窗口在屏幕外；启动时再加 --position -6000,-6000 就完全看不见。
##                    --talk=目录  让摊主把每句话说一遍并逐帧截图；--lang=zh/en/fr  这一次用哪种语言（不存）。
## 作者 12-23（换了电脑以后）：「全屏但是窗口化啊，我还要干别的事情呢」→ 默认开成最大化的普通窗口：有标题栏、不置顶。
## 不改、不存玩家的设置。启动时加 --maximized，免得先闪一下全屏。
##   - / = 键：窗口 1～3 倍、最大化；M 键：静音 / 取消静音；Esc：缩到任务栏。
## 编辑器开着「嵌入游戏窗口」时窗口大小由编辑器管，这里改不了。

const STEAL := preload("res://scripts/steal.gd")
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
		elif a.begins_with("--lang="):       # 只给 QA 看别的语言，不存
			I18n.lang = a.trim_prefix("--lang=")
	_small_window.call_deferred()
	var layer := CanvasLayer.new()
	add_child(layer)
	_g = STEAL.new()
	_g.name = "steal"
	_g._auto = _auto
	layer.add_child(_g)
	_g.finished.connect(_on_finished)
	_g.start_standalone()


func _shots(dir: String) -> void:
	var at := {"1zip": 0.5, "2play": 2.2, "3play": 3.6, "4play": 5.1, "5play": 6.4, "6play": 8.0, "7play": 12.0, "8play": 24.0}
	var t0 := 0.0
	for k in at:
		await get_tree().create_timer(at[k] - t0).timeout
		t0 = at[k]
		if not _auto and k == "2play":       # 不自动玩时摆个姿势：瞄着瓶子、正在蓄力
			_g._aim = -1.389
			_g._charging = true
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%s.png" % [dir, k])
		print("STEAL_SHOT %s gaze=%s mouse=%s win=%s" % [k, _g._gaze, DisplayServer.mouse_get_position(), get_window().position])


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
	print("STEAL_QA end=%s loot=%s value=%d strikes=%d time_left=%.1f" % [_g._end, ",".join(names), total, _g._strikes, _g._time])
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
