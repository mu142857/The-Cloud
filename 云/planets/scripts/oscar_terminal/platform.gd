extends Node2D
## 折跃站的地铁站台。左头的门通 1 层大厅，车门、售票机、读卡器和金融街站台同一套数：脚下 218，车门 592，宽 760。
## 从大厅下来：换场景前写 oscar_terminal_from_hall，落在大厅门口；坐地铁来：ride.gd 写 oscar_by_train，落在车门。
## 图和尺寸是 tools/oscar_terminal/stop.py 一起出的：art/oscar/terminal/platform/ 和 data/oscar_terminal_platform.json。
## 前后：对面站台 .40、铁柱 .65、拱廊和地、车、大厅和站务室 .40、左头那面墙、机器、人、地上的影子、前景 1.25。
const BODY := preload("res://planets/scripts/oscar_terminal/body.gd")
const HALL := preload("res://planets/scripts/oscar_terminal/hall.gd")
const LIFT := preload("res://planets/scripts/oscar_terminal/lift.gd")
const RIDER := preload("res://planets/scripts/oscar_terminal/rider.gd")
const FARE := preload("res://planets/scripts/oscar_metro/fare.gd")
const KIOSK := preload("res://planets/scripts/oscar_metro/kiosk.gd")
const READER := preload("res://planets/scripts/oscar_metro/reader.gd")
const BAG := preload("res://planets/scripts/oscar_bag.gd")
const CAR := preload("res://art/flashback/train_car.png")
const LEFT := preload("res://art/flashback/train_door_l.png")
const RIGHT := preload("res://art/flashback/train_door_r.png")
const BOOK := "res://planets/data/oscar_terminal_platform.json"
const TERMINAL := "res://planets/scenes/oscar_terminal.tscn"
const ENTRY := &"oscar_terminal_entry"
const FROM_HALL := &"oscar_terminal_from_hall"
const FLOOR_Y := 218.0
const DOOR_X := 592.0
const WIDTH := 760.0
const INSIDE := 210.0                  # 走进大厅门的时候脚在哪一行
const MIRROR := 227.0                  # 铜线往下才有影子
## 站台上等车的：[哪一层的第几位, x]。用的是那一层现成的帧图。
const WAITING := [["4", 3, 404.0]]

var hero := BODY.new()
var cam := Camera2D.new()
var hud := CanvasLayer.new()
var prompt := Label.new()
var veil := ColorRect.new()
var bag := BAG.new()
var kiosk := KIOSK.new()
var reader := READER.new()
var sound := AudioStreamPlayer.new()
var busy := false
var walk_to := NAN
var book: Dictionary
var people: Array[RIDER] = []
var _left := Sprite2D.new()
var _right := Sprite2D.new()
var _planes: Array = []                # [图, 倍率, 镜头 0 时贴在屏幕第几列]
var _rooms: Array = []                 # [图, 尺寸]
var _mirror := ColorRect.new()
var _foot: Sprite2D


func _ready() -> void:
	if not GameSettings.loaded:
		GameSettings.load_and_apply()
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--lang="):
			I18n.lang = I18n.match_locale(arg.trim_prefix("--lang="))
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	book = JSON.parse_string(FileAccess.get_file_as_string(BOOK))
	var menu := preload("res://planets/scripts/planet_pause.gd").new()
	menu.escape_reserved = func(): return busy
	add_child(menu)
	_build()
	var tree := get_tree()
	var from_hall := tree.has_meta(FROM_HALL)
	for key: StringName in [FROM_HALL, &"oscar_by_train"]:
		if tree.has_meta(key):
			tree.remove_meta(key)
	var at := float(book.door) if from_hall else DOOR_X
	var placed := OS.is_debug_build() and tree.has_meta("dev_warp_x")
	if placed:
		at = float(tree.get_meta("dev_warp_x"))
		tree.remove_meta("dev_warp_x")
	hero.bounds = Vector2(30, WIDTH - 34.0)
	hero.ground = FLOOR_Y
	hero.position = Vector2(at, FLOOR_Y)          # 入树的时候会记住脚下，先落位
	add_child(hero)
	hero.set_light({"amb": "#8fae9c", "amb_amt": 0.24, "key": "#ece6c8", "key_amt": 0.2, "lamp": "#ffcd82", "lamps": book.lamps})
	_mirror.position.y = MIRROR
	_mirror.size = Vector2(480, 270 - MIRROR)
	_mirror.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var skin := ShaderMaterial.new()
	skin.shader = preload("res://planets/scripts/oscar_terminal/floor.gdshader")
	skin.set_shader_parameter("top", MIRROR)
	_mirror.material = skin
	add_child(_mirror)
	_planes.append([_pic("front"), float(book.front[1]), float(book.front[0])])
	cam.position = Vector2(_look(), 135)
	add_child(cam)
	_make_ui()
	sound.bus = "SFX"
	sound.volume_db = -10
	add_child(sound)
	bag.can = func() -> bool: return not busy and not kiosk.busy()
	add_child(bag)
	_follow()
	_refresh()
	if from_hall and not placed:
		_come_in()


func _pic(name_: String, at := Vector2.ZERO) -> Sprite2D:
	var s := Sprite2D.new()
	s.centered = false
	s.texture = HALL.art("platform/" + name_)
	s.position = at
	add_child(s)
	return s


func _build() -> void:
	for one: String in ["far", "mid"]:
		_planes.append([_pic(one), float(book[one][1]), float(book[one][0])])
	_pic("stage")
	var name_box: Array = book.sign
	_words(name_box, func() -> String: return FARE.stop_name("terminal"), Color("#d8dcc6"))
	var train := Node2D.new()
	train.position = Vector2(DOOR_X + 42, 85)
	train.scale.x = -1
	add_child(train)
	var car := Sprite2D.new()
	car.texture = CAR
	car.region_rect = Rect2(0, 0, 343, CAR.get_height())      # 车尾只画到墙角，墙盖在前面
	_left.texture = LEFT
	_right.texture = RIGHT
	for one: Sprite2D in [car, _left, _right]:
		one.centered = false
		one.region_enabled = true
		train.add_child(one)
	_set_doors(0.0)
	for r: Dictionary in book.rooms:
		var room := _pic(r.img)
		room.region_enabled = true
		_rooms.append([room, r])
	_pic("wall")
	_words(book.exit, func() -> String: return I18n.row_text(["Station Hall", "大厅", "Hall"]), Color("#fbe6b8"))
	_pic("post", Vector2(book.post[0], book.post[1]))
	kiosk.from = "terminal"
	kiosk.position = Vector2(book.booth, FLOOR_Y)
	add_child(kiosk)
	reader.from = "terminal"
	reader.position = Vector2(DOOR_X + 33, 178)
	add_child(reader)
	kiosk._tex = HALL.art("platform/kiosk")       # 这一站自己的颜色：墨绿壳子、铜边
	reader._tex = HALL.art("platform/reader")
	for one: Array in WAITING:
		var card: Dictionary = LIFT.data().floors[one[0]].people[one[1]]
		var who := RIDER.new()
		who.position = Vector2(one[2], FLOOR_Y)
		who.setup(card.who, card, HALL.art(str(card.tex).trim_suffix(".png")))
		add_child(who)
		people.append(who)
	_foot = Sprite2D.new()
	_foot.centered = false
	_foot.texture = HALL.art("cab/foot")
	add_child(_foot)


func _words(box: Array, say: Callable, ink: Color) -> void:
	var label := Label.new()
	label.theme = UITheme.get_theme()
	label.text = say.call()
	$PlanetPause.language_changed.connect(func(_code): label.text = say.call())
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	label.add_theme_color_override("font_color", ink)
	label.position = Vector2(box[0], box[1])
	label.size = Vector2(box[2], box[3])
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(label)


func _set_doors(k: float) -> void:
	var w := roundi(18 * k)
	_left.visible = w > 0
	_right.visible = w > 0
	if w > 0:
		_left.region_rect = Rect2(18 - w, 0, w, 96)
		_right.region_rect = Rect2(0, 0, w, 96)
		_left.position = Vector2(24, 22)
		_right.position = Vector2(60 - w, 22)


func _make_ui() -> void:
	add_child(hud)
	hud.layer = 6
	prompt.theme = UITheme.get_theme()
	prompt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	prompt.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	prompt.add_theme_color_override("font_color", Color("#ffe1a2"))
	prompt.add_theme_stylebox_override("normal", UITheme.box(Color("#10191fea")))
	prompt.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud.add_child(prompt)
	veil.size = Vector2(480, 270)
	veil.color = Color("#0d141b")
	veil.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud.add_child(veil)
	create_tween().tween_property(veil, "modulate:a", 0.0, 0.32)


# ---------------------------------------------------------------- 每一帧
func _process(delta: float) -> void:
	hero.dir = 0
	kiosk.look(hero.position.x)
	if DevWarp.visible:
		return
	for one in people:
		one.step(minf(delta, 0.05))
	if not is_nan(walk_to):
		hero.dir = signi(int(signf(walk_to - hero.position.x)))
	elif not busy and not bag.shown:
		hero.dir = int(Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT)) - int(Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT))
		hero.fast = Input.is_key_pressed(KEY_SHIFT)
	else:
		hero.vel = 0.0
	cam.position.x = roundf(move_toward(cam.position.x, _look(), 510 * delta))
	_follow()
	_refresh()


func _look() -> float:
	return clampf(roundf(hero.position.x), 240.0, WIDTH - 240.0)


func _follow() -> void:
	var left := cam.position.x - 240.0
	for one: Array in _planes:
		one[0].position.x = left + one[2] - roundf(left * one[1])
	for one: Array in _rooms:
		var s: Sprite2D = one[0]
		var r: Dictionary = one[1]
		var wide := s.texture.get_width()
		var a := maxf(0.0, r.x - r.half - left)
		var b := minf(480.0, r.x + r.half - left)
		s.visible = b > a
		if s.visible:
			var x: float = 240.0 - wide / 2 - roundf((left - r.x + 240.0) * r.rate)
			s.region_rect = Rect2(a - x, 0, b - a, s.texture.get_height())
			s.position = Vector2(left + a, r.y)
	_mirror.position.x = left
	_foot.visible = hero.visible
	_foot.modulate.a = hero.modulate.a
	_foot.position = Vector2(roundf(hero.position.x) - 28, hero.ground - 3)


func _walk(x: float) -> void:
	walk_to = x
	hero.fast = false
	var last := hero.position.x
	while absf(hero.position.x - x) > 1.5 and (hero.position.x - x) * (last - x) > 0.0:
		last = hero.position.x
		await get_tree().process_frame
	walk_to = NAN
	hero.vel = 0.0


## 正着、背着迈一步。
func _sink(to: float, seconds: float) -> void:
	hero.march = true
	var from := hero.ground
	var t := 0.0
	while t < seconds:
		await get_tree().process_frame
		t += get_process_delta_time()
		hero.rise(roundf(lerpf(from, to, smoothstep(0.0, 1.0, minf(1.0, t / seconds)))))
	hero.march = false


func _come_in() -> void:
	busy = true
	hero.stand(float(book.door), INSIDE)
	hero.view = BODY.FRONT
	await _sink(FLOOR_Y, 0.4)
	await get_tree().create_timer(0.12).timeout
	hero.view = BODY.SIDE
	hero.facing = 1
	busy = false


# ---------------------------------------------------------------- 提示和按键
func _spot() -> String:
	var x := hero.position.x
	if kiosk.near(x):
		return "kiosk"
	if absf(x - float(book.door)) <= 50.0:
		return "hall"
	return "train" if absf(x - DOOR_X) <= 54.0 else ""


func _refresh() -> void:
	var words := ""
	if not busy and not kiosk.busy():
		match _spot():
			"kiosk":
				words = "E  " + kiosk.label()
			"hall":
				words = "E  " + I18n.row_text(["Station Hall", "大厅", "Hall"])
			"train":
				var to: String = FARE.ticket_to("terminal")
				words = I18n.row_text(["E  Choose a stop", "E  选站上车", "E  Choisir l’arrêt"]) if to == "" else I18n.row_text(["E  Board for %s", "E  刷票上车  去%s", "E  Monter : %s"]) % FARE.stop_name(to)
	prompt.visible = words != ""
	if words == prompt.text or words == "":
		return
	prompt.text = words
	prompt.size = Vector2(ceilf(UITheme.font().get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x) + 20, 22)
	prompt.position = Vector2(roundf(240 - prompt.size.x * 0.5), 244)


func _unhandled_input(event: InputEvent) -> void:
	if busy or DevWarp.visible or kiosk.busy():
		return
	var spot := ""
	var key := event as InputEventKey
	if key != null and key.pressed and not key.echo and key.keycode in [KEY_E, KEY_F, KEY_SPACE, KEY_ENTER, KEY_Z]:
		spot = _spot()
	var tap := event as InputEventMouseButton
	if tap != null and tap.pressed and tap.button_index == MOUSE_BUTTON_LEFT:
		var here := _spot()
		var box := Rect2()
		match here:
			"kiosk": box = kiosk.box()
			"hall": box = Rect2(float(book.door) - 50, 92, 100, 126)
			"train": box = Rect2(DOOR_X - 22, 100, 44, 120)
		if here != "" and (prompt.get_rect().has_point(tap.position) or box.has_point(tap.position + Vector2(cam.position.x - 240, 0))):
			spot = here
	if spot != "":
		get_viewport().set_input_as_handled()
		_act(spot)


func _act(spot: String) -> void:
	busy = true
	match spot:
		"kiosk":
			await kiosk.open()
		"hall":
			if await _go_up():
				return
		"train":
			if await kiosk.fetch():        # 没票就在原地开线路图，买完接着上车
				var held: Dictionary = FARE.ticket.duplicate()
				if await _board(await reader.punch()):
					return
				FARE.ticket = held
	busy = false


## 走到门正中，背过身进去，暗下来，换成 1 层大厅。
func _go_up() -> bool:
	await _walk(float(book.door))
	hero.view = BODY.BACK
	await get_tree().create_timer(0.12).timeout
	create_tween().tween_property(veil, "modulate:a", 1.0, 0.36).set_delay(0.14)
	await _sink(INSIDE, 0.5)
	get_tree().set_meta(ENTRY, "metro")
	if get_tree().change_scene_to_file(TERMINAL) == OK:
		return true
	get_tree().remove_meta(ENTRY)
	veil.modulate.a = 0.0
	hero.rise(FLOOR_Y)
	hero.view = BODY.SIDE
	return false


func _board(to: String) -> bool:
	var clip: AudioStream = FARE.sound("doors")
	if clip != null:
		sound.stream = clip
		sound.play()
	var tween := create_tween()
	tween.tween_method(_set_doors, 0.0, 1.0, 0.4)
	tween.tween_property(hero, "modulate:a", 0.0, 0.25)
	tween.tween_property(veil, "modulate:a", 1.0, 0.35)
	await tween.finished
	if FARE.ride(self, "terminal", to):
		return true
	_set_doors(0.0)
	veil.modulate.a = 0.0
	hero.modulate.a = 1.0
	return false
