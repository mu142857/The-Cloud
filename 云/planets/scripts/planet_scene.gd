extends Node2D
## 2026-12-26 旧工程的像素设置只用在星球场景。返回正篇时恢复它进场前的窗口参数。
var _display_before: Dictionary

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
