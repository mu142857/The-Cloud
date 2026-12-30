extends Node2D
## 试坐用的小站台：直接打开 planets/scenes/oscar_metro.tscn 就在这里。选站买票 → 刷票 → 上车 → 到下一站又回到这里，四站之间十二个方向随便坐。
## 正式的站台不用它，那边的接法写在 docs/奥斯卡地铁_接线.md。这里的 _interact 就是接法的样子，可以照抄。
const FARE := preload("res://planets/scripts/oscar_metro/fare.gd")
const OUTSIDE := preload("res://planets/scripts/oscar_metro/outside.gd")
const KIOSK := preload("res://planets/scripts/oscar_metro/kiosk.gd")
const READER := preload("res://planets/scripts/oscar_metro/reader.gd")
const FLOOR_Y := 218.0
const DOOR_X := 312.0

var here := "central"
var hero := preload("res://planets/scripts/oscar_hero.gd").new()
var kiosk := KIOSK.new()
var reader := READER.new()
var train := Node2D.new()
var left := Sprite2D.new()
var right := Sprite2D.new()
var prompt := Label.new()
var veil := ColorRect.new()
var back := OUTSIDE.new()
var busy := false
var _voice := AudioStreamPlayer.new()


func _ready() -> void:
	here = str(FARE.trip.get("trial_at", "central"))
	FARE.trip = {}
	var menu := preload("res://planets/scripts/planet_pause.gd").new()
	menu.escape_reserved = func() -> bool: return busy
	add_child(menu)
	add_child(back)
	back.setup(here, "law" if here == "central" else "central")
	train.position = Vector2(DOOR_X + 42, 85)
	train.scale.x = -1
	add_child(train)
	for pair: Array in [[Sprite2D.new(), "train_car"], [left, "train_door_l"], [right, "train_door_r"]]:
		var s: Sprite2D = pair[0]
		s.centered = false
		s.texture = load("res://art/flashback/%s.png" % pair[1])
		s.region_enabled = pair[1] != "train_car"
		train.add_child(s)
	_doors(0.0)
	var ground := Sprite2D.new()                                  # 站台的地面盖住车轮
	ground.centered = false
	ground.texture = FARE.art("stop_" + here)
	ground.region_enabled = true
	ground.region_rect = Rect2(0, 212, 480, 58)
	ground.position.y = 212
	add_child(ground)
	kiosk.from = here
	kiosk.position = Vector2(126, FLOOR_Y)
	add_child(kiosk)
	reader.from = here
	reader.position = Vector2(368, 178)
	add_child(reader)
	hero.bounds = Vector2(30, 440)
	hero.solid_fn = func(p: Vector2) -> bool: return p.y >= FLOOR_Y
	hero.position = Vector2(210, FLOOR_Y)
	add_child(hero)
	var hud := CanvasLayer.new()
	add_child(hud)
	prompt.theme = UITheme.get_theme()
	prompt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	prompt.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	prompt.add_theme_stylebox_override("normal", UITheme.box(Color("#10191fea")))
	prompt.add_theme_color_override("font_color", Color("#ffe1a2"))
	prompt.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud.add_child(prompt)
	veil.size = Vector2(480, 270)
	veil.color = Color("#0d141b")
	veil.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud.add_child(veil)
	create_tween().tween_property(veil, "modulate:a", 0.0, 0.35)
	_voice.bus = "SFX"
	_voice.volume_db = -9.0
	add_child(_voice)


func _doors(k: float) -> void:
	var w := roundi(18 * k)
	left.visible = w > 0
	right.visible = w > 0
	if w > 0:
		left.region_rect = Rect2(18 - w, 0, w, 96)
		right.region_rect = Rect2(0, 0, w, 96)
		left.position = Vector2(24, 22)
		right.position = Vector2(60 - w, 22)


func _spot() -> String:
	if absf(hero.position.x - DOOR_X) <= 44.0:
		return "train"
	return "kiosk" if kiosk.near(hero.position.x) else ""


func _process(delta: float) -> void:
	var now: float = back.time + delta                            # 车停着，雨和探照灯不能停
	back.at(0.0)
	back.time = now
	kiosk.look(hero.position.x)
	hero.dir = 0
	prompt.visible = not busy
	if busy or DevWarp.visible:
		hero.vel = 0.0
		return
	hero.dir = int(Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT)) - int(Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT))
	hero.fast = Input.is_key_pressed(KEY_SHIFT)
	var to: String = FARE.ticket_to(here)
	var words: String
	if _spot() == "kiosk":
		words = "E  " + kiosk.label()
	elif _spot() == "train":
		words = I18n.row_text(["E  Board for %s", "E  刷票上车  去%s", "E  Monter : %s"]) % FARE.stop_name(to) if to != "" else I18n.row_text(["E  Choose a stop", "E  选站上车", "E  Choisir l’arrêt"])
	else:
		words = I18n.row_text(["%s     ← →  Walk", "%s     ← →  走动", "%s     ← →  Marcher"]) % FARE.stop_name(here)
	prompt.text = words
	prompt.size = Vector2(ceilf(UITheme.font().get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x) + 20, 22)
	prompt.position = Vector2(roundf(240 - prompt.size.x * 0.5), 238)


func _unhandled_input(event: InputEvent) -> void:
	if busy or DevWarp.visible:
		return
	var spot := ""
	var key := event as InputEventKey
	if key != null and key.pressed and not key.echo and key.keycode in [KEY_E, KEY_F, KEY_SPACE, KEY_ENTER, KEY_Z]:
		spot = _spot()
	var tap := event as InputEventMouseButton
	if tap != null and tap.pressed and tap.button_index == MOUSE_BUTTON_LEFT:
		if prompt.get_rect().has_point(tap.position):
			spot = _spot()
		elif kiosk.box().has_point(tap.position) and kiosk.near(hero.position.x):
			spot = "kiosk"
		elif Rect2(DOOR_X - 22, 100, 44, 120).has_point(tap.position) and _spot() == "train":
			spot = "train"
	if spot != "":
		get_viewport().set_input_as_handled()
		_interact(spot)


func _interact(spot: String) -> void:
	busy = true
	if spot == "kiosk":
		await kiosk.open()
	elif await kiosk.fetch():                                      # 没票就先开线路图，买完接着上车
		var held: Dictionary = FARE.ticket.duplicate()
		await _board(await reader.punch())
		if FARE.trip.is_empty():                                   # 没走成，票还在手里
			FARE.ticket = held
	busy = false


func _board(to: String) -> void:
	var clip: AudioStream = FARE.sound("doors")
	if clip != null:
		_voice.stream = clip
		_voice.play()
	var tween := create_tween()
	tween.tween_method(_doors, 0.0, 1.0, 0.4)
	tween.tween_property(hero, "modulate:a", 0.0, 0.25)
	tween.tween_property(veil, "modulate:a", 1.0, 0.35)
	await tween.finished
	if not FARE.ride(self, here, to, true):
		_doors(0.0)
		veil.modulate.a = 0.0
		hero.modulate.a = 1.0
