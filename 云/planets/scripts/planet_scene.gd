extends Node2D
## 2026-12-26 旧工程的像素设置只用在星球场景。返回正篇时恢复它进场前的窗口参数。
var _display_before: Dictionary
const LANGUAGES := ["zh", "en", "fr"]
var lang := 0

func setup_pause(people: Node, player: Node) -> void:
	if not GameSettings.loaded: GameSettings.load_and_apply()
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--lang="): GameSettings.set_lang(I18n.match_locale(arg.trim_prefix("--lang=")))
	lang = LANGUAGES.find(I18n.lang)
	var menu := preload("res://planets/scripts/planet_pause.gd").new()
	# 摊前谈话和偷窃在 _unhandled_key_input 里处理 Esc，不能再打开暂停。
	menu.escape_reserved = func(): return is_instance_valid(people.law.talk) or is_instance_valid(people.law.game)
	menu.language_changed.connect(func(code): lang = LANGUAGES.find(code))
	menu.resumed.connect(player.consume_interaction)
	add_child(menu)

func _enter_tree() -> void:
	var window := get_window()
	_display_before = {
		"content_scale_mode": window.content_scale_mode,
		"content_scale_stretch": window.content_scale_stretch,
		"snap_2d_transforms_to_pixel": window.snap_2d_transforms_to_pixel,
		"snap_2d_vertices_to_pixel": window.snap_2d_vertices_to_pixel,
	}
	window.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	window.content_scale_stretch = Window.CONTENT_SCALE_STRETCH_INTEGER
	window.snap_2d_transforms_to_pixel = true
	window.snap_2d_vertices_to_pixel = true

func _exit_tree() -> void:
	var window := get_window()
	for key in _display_before:
		window.set(key, _display_before[key])
