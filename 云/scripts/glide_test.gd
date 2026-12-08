extends Node
## 弹射滑翔原型单独试玩（12-08）：scenes/glide_test.tscn。编辑器里打开这个场景按 F6，或
##   godot --path . scenes/glide_test.tscn
## 玩法、操作见 scripts/launch_glide.gd 文件头；设计见 docs/弹射滑翔_原型.md。
## 命令行（-- 后面）：--auto  自动玩（自己弹、自己踩、自己买改装），看能不能一路飞过去；飞过去打一行 GLIDE_QA 然后退出。
##                    --scale=2  窗口开成几倍（默认 1 = 480×270）。
## 12-08 作者「我在办公室，我需要窗口自动缩到很小来进行这个测试」：这个试玩场景不管设置里是不是全屏，
## 一律开成小窗口（默认 1 倍 480×270），放在屏幕右下角；不改、不存玩家的设置。
##   - / = 键：窗口 1～4 倍切换；M 键：静音 / 取消静音（Master 总线）。
## 编辑器里如果开着「嵌入游戏窗口」（Game 标签页里跑），窗口大小由编辑器管，这里改不了——那时在 Game 标签页里调，或关掉嵌入。

const GLIDE := preload("res://scripts/launch_glide.gd")

var _g   # launch_glide.gd（不写类型：要读它的 mode / runs 这些脚本里的变量）
var _auto := false
var _t := 0.0
var _scale := 1


func _ready() -> void:
	GameSettings.load_and_apply()
	_auto = "--auto" in OS.get_cmdline_user_args()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--scale="):
			_scale = clampi(int(a.trim_prefix("--scale=")), 1, 4)
	_small_window.call_deferred()
	var layer := CanvasLayer.new()
	add_child(layer)
	_g = GLIDE.new()
	_g.name = "launch_glide"
	_g._auto = _auto
	layer.add_child(_g)
	_g.start_standalone()


func _process(delta: float) -> void:
	if not _auto:
		return
	_t += delta
	if _g.mode == "win" or _t > 600.0:
		print("GLIDE_QA mode=%s runs=%d best_m=%d parts=%d levels=%s t=%.1f" % [_g.mode, _g.runs, int(_g.best / 5.0), _g.parts, str(_g.levels), _t])
		get_tree().quit()


## 小窗口：480×270 × 倍数，放在当前屏幕右下角（留 24 像素边）
func _small_window() -> void:
	if Engine.is_embedded_in_editor():
		return
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
	var size := Vector2i(480, 270) * _scale
	DisplayServer.window_set_size(size)
	var scr := DisplayServer.screen_get_usable_rect(DisplayServer.window_get_current_screen())
	DisplayServer.window_set_position(scr.position + scr.size - size - Vector2i(24, 24))


func _unhandled_input(event: InputEvent) -> void:
	var ke := event as InputEventKey
	if ke == null or not ke.pressed or ke.echo:
		return
	match ke.keycode:
		KEY_MINUS, KEY_KP_SUBTRACT:
			_scale = maxi(1, _scale - 1)
			_small_window()
		KEY_EQUAL, KEY_KP_ADD:
			_scale = mini(4, _scale + 1)
			_small_window()
		KEY_M:
			var bus := AudioServer.get_bus_index("Master")
			AudioServer.set_bus_mute(bus, not AudioServer.is_bus_mute(bus))
