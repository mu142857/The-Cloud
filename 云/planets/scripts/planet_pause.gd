extends CanvasLayer
## 2026-12-29 星球探索的 Esc。只接没人用掉的 Esc，暂停时只让设置接受输入。
## 使用主线设置文件。星球的环境声和警哨有独立混音，这里调总音量。
signal language_changed(code: String)
signal resumed

var escape_reserved: Callable
var _title := Label.new()
var _language := Label.new()
var _languages := {}
var _volume := Label.new()
var _slider := HSlider.new()
var _percent := Label.new()
var _fullscreen := Button.new()
var _resume := Button.new()
var _dirty := false

func _ready() -> void:
	name = "PlanetPause"
	process_mode = Node.PROCESS_MODE_ALWAYS
	layer = 130
	hide()
	var shade := ColorRect.new()
	shade.color = Color("110f20a8")
	shade.theme = UITheme.get_theme()
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(shade)
	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	shade.add_child(center)
	var panel := PanelContainer.new()
	panel.custom_minimum_size.x = 290
	panel.add_theme_stylebox_override("panel", UITheme.box(Color("211f30fa"), Color("ad8264"), 1, Vector4(14, 10, 14, 12)))
	center.add_child(panel)
	var rows := VBoxContainer.new()
	rows.add_theme_constant_override("separation", 8)
	panel.add_child(rows)
	_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_title.add_theme_color_override("font_color", Color("f7cb89"))
	_title.add_theme_font_size_override("font_size", 28)
	rows.add_child(_title)
	var languages := HBoxContainer.new()
	rows.add_child(languages)
	languages.add_child(_language)
	var group := ButtonGroup.new()
	for code in ["zh", "en", "fr"]:
		var b := Button.new()
		b.text = I18n.LANG_NAMES[code]
		b.toggle_mode = true
		b.button_group = group
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.pressed.connect(_choose_language.bind(code))
		languages.add_child(b)
		_languages[code] = b
	var sound := HBoxContainer.new()
	rows.add_child(sound)
	sound.add_child(_volume)
	_slider.max_value = 100
	_slider.step = 1
	_slider.custom_minimum_size.y = 18
	_slider.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_slider.value_changed.connect(_change_volume)
	sound.add_child(_slider)
	_percent.custom_minimum_size.x = 36
	_percent.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	sound.add_child(_percent)
	_fullscreen.visible = not OS.has_feature("web")
	_fullscreen.pressed.connect(_toggle_fullscreen)
	rows.add_child(_fullscreen)
	_resume.pressed.connect(_close)
	rows.add_child(_resume)

func _escape(event: InputEvent) -> bool:
	return event is InputEventKey and event.pressed and not event.echo and (event.keycode == KEY_ESCAPE or event.physical_keycode == KEY_ESCAPE)

func _unhandled_input(event: InputEvent) -> void:
	if not _escape(event) or get_tree().paused or DevWarp.visible: return
	if escape_reserved.is_valid() and escape_reserved.call(): return
	get_viewport().set_input_as_handled()
	get_tree().paused = true
	_slider.set_value_no_signal(roundf(GameSettings.vol_master * 100.0))
	_percent.text = "%d%%" % int(_slider.value)
	_refresh()
	show()
	_resume.grab_focus()

func _input(event: InputEvent) -> void:
	if not visible or DevWarp.visible: return
	if _escape(event):
		get_viewport().set_input_as_handled()
		_close()
	elif event is InputEventKey and (event.keycode == KEY_F6 or event.physical_keycode == KEY_QUOTELEFT):
		get_viewport().set_input_as_handled()

func _refresh() -> void:
	_title.text = I18n.row_text(["Paused", "已暂停", "Pause"])
	_language.text = I18n.t("language")
	_languages[I18n.lang].set_pressed_no_signal(true)
	_volume.text = I18n.t("vol_master")
	_fullscreen.text = I18n.t("fullscreen") + "   " + I18n.t("on" if _is_fullscreen() else "off")
	_resume.text = I18n.t("continue") + "   [Esc]"

func _choose_language(code: String) -> void:
	GameSettings.set_lang(code, true)
	language_changed.emit(code)
	_dirty = true
	_refresh()

func _change_volume(value: float) -> void:
	_percent.text = "%d%%" % int(value)
	GameSettings.vol_master = value / 100.0
	GameSettings.apply_audio()
	_dirty = true

func _is_fullscreen() -> bool:
	return get_window().mode in [Window.MODE_FULLSCREEN, Window.MODE_EXCLUSIVE_FULLSCREEN]

func _toggle_fullscreen() -> void:
	GameSettings.fullscreen = not _is_fullscreen()
	GameSettings.apply_window()
	_dirty = true
	_refresh()

func _close() -> void:
	if not visible: return
	hide()
	if _dirty:
		GameSettings.save()
		_dirty = false
	get_tree().paused = false
	resumed.emit()

func _exit_tree() -> void:
	if visible: _close()
