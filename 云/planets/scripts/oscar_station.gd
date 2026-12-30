extends Node2D
## 奥斯卡星公共线，2026-12-28。作者指定地铁止于探监区，监区和出逃由本2兔负责。
## 各站独立场景让开发地图始终能标出当前站。站台试乘不读写正篇进度或钱包。
## 坐车一律先在售票机买票，再刷票进车厢，买票、票、车厢都在 scripts/oscar_metro/（接法见 docs/奥斯卡地铁_接线.md）。

const PIX := preload("res://planets/scripts/pixel_draw.gd")
const MALL := "res://planets/scenes/oscar_mall.tscn"
const DIALOG := preload("res://scripts/story_dialogue.gd")
const HALL := preload("res://planets/scripts/oscar_hall.gd")
const FARE := preload("res://planets/scripts/oscar_metro/fare.gd")
const HERO := preload("res://planets/scripts/oscar_hero.gd")
const BAG := preload("res://planets/scripts/oscar_bag.gd")
const KIOSK := preload("res://planets/scripts/oscar_metro/kiosk.gd")
const READER := preload("res://planets/scripts/oscar_metro/reader.gd")
const CAR := preload("res://art/flashback/train_car.png")
const LEFT := preload("res://art/flashback/train_door_l.png")
const RIGHT := preload("res://art/flashback/train_door_r.png")
const OFFICER := preload("res://art/characters/empire_cha/empire_cha.png")
const RAIN := preload("res://audio/sfx/rain_loop.wav")
const BELL := preload("res://audio/sfx/bell_soft.wav")
const RAIL := preload("res://audio/sfx/rail_tap.wav")
const SEND := preload("res://audio/sfx/phone_send.wav")
const FLOOR_Y := 218.0
const DOOR_X := 312.0
const VISIT_END := 1370.0
## 商业城站台宽 760，车门在 592。左头是出站门，门里四级台阶上到平台，往左拐出去就是商业城。
const CENTRAL_DOOR := 592.0
const CENTRAL_WIDTH := 760.0
const BOARD_X := 674.0
const EXIT_X := 110.0
## 出站：在台阶前站定，一级一级往上，每级往右让 6，到平台再转身往左，走到拐角。
const STEP_X := 98.0
const STEP_WIDE := 6.0
const STEP_TIME := 0.46
const CORNER_X := 72.0
## 每一级踩在哪一行，最后是平台。
const TREADS := [200.0, 189.0, 178.0, 162.0]
const SESSION := &"oscar_visit_message"
const STOPS := {
	"train": DOOR_X,
	"desk": 527.0,
	"ticket": 686.0,
	"flowers": 849.0,
	"one": 1031.0,
	"two": 1161.0,
	"three": 1291.0,
	"wall": 1390.0
}
const NAMES := {
	"visit": ["Visiting Hall", "探监区", "Parloir"],
	"central": ["Financial Street", "金融街", "Rue de la Finance"],
	"desk": ["Visitor check-in", "探监登记", "Accueil du parloir"],
	"ticket": ["Ticket dispenser", "取号机", "Distributeur de tickets"],
	"flowers": ["Flowers", "长椅上的花", "Bouquet sur le banc"],
	"one": ["Phone 01", "一号机", "Téléphone 01"],
	"two": ["Phone 02", "二号机", "Téléphone 02"],
	"three": ["Phone 03", "三号机", "Téléphone 03"],
	"wall": ["Restricted area", "隔离墙", "Zone interdite"],
	"exit": ["Exit", "出站", "Sortie"],
	"board": ["KAKA", "卡卡币行情屏", "Cours du KAKA"],
	"clerk": ["Clerk", "登记员", "Agent"],
	"self": ["You", "你", "Vous"],
	"record": ["Recording", "你的留言", "Votre message"]
}
const MESSAGES := [
	["Don't wait for daylight. Go tonight.", "别等天亮，今晚就走。", "N’attends pas l’aube. Pars ce soir."],
	["We made it out.", "我们逃出来了。", "On a réussi à sortir."]
]

@export var central := false

var hero := HERO.new()
var bag := BAG.new()
var cam := Camera2D.new()
var dialog := DIALOG.new()
var hud := CanvasLayer.new()
var prompt := KeyTag.new()
var ways: Array[KeyTag] = [KeyTag.new(), KeyTag.new()]      # 画面外还有东西的那一边，贴着边写一句
var hall := HALL.new()
var train := Node2D.new()
var left_leaf := Sprite2D.new()
var right_leaf := Sprite2D.new()
var _guard_air: Node2D
var clerk: Sprite2D
var veil := ColorRect.new()
var sound := AudioStreamPlayer.new()
var weather := Node2D.new()
var clock := 0.0
var busy := false
var target := ""
var visit := {"registered": false, "message": -1}
var cancel_option := -1
var exchange: Node2D
var from_mall := false
var kiosk := KIOSK.new()
var reader := READER.new()
var door_x: float:
	get: return CENTRAL_DOOR if central else DOOR_X
## 出站、回来时主角自己走。tread：-1 平地，0 到 2 台阶，3 平台。led 是领到哪儿了。
var inside := false
var tread := -1
var walk_to := NAN
var led := Vector2.ZERO
var led_face := 1


func _ready() -> void:
	if not GameSettings.loaded:
		GameSettings.load_and_apply()
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--lang="):
			I18n.lang = I18n.match_locale(arg.trim_prefix("--lang="))
	var menu := preload("res://planets/scripts/planet_pause.gd").new()
	menu.escape_reserved = func(): return busy or is_instance_valid(exchange)
	add_child(menu)
	# 只在这一局的两个站台间保留，关闭游戏即清空。
	if not get_tree().has_meta(SESSION):
		get_tree().set_meta(SESSION, visit)
	visit = get_tree().get_meta(SESSION)
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	add_child(hall)
	hall.build(central, FLOOR_Y)
	_make_train()
	if central:
		_sign("central", 430, 24, 106)
		add_child(hall.wall)
		_sign("exit", 84, 22, 52).add_theme_color_override("font_color", Color("#fbe6b8"))
	else:
		_sign("visit", 74, 45, 136)
		_make_hall()
	add_child(hall.nearby)
	weather.draw.connect(_lights)
	add_child(weather)
	_make_gate()
	hero.bounds = Vector2(30, CENTRAL_WIDTH - 34.0 if central else VISIT_END)
	hero.solid_fn = func(p: Vector2) -> bool: return p.y >= _ground()
	from_mall = get_tree().has_meta(&"oscar_from_mall")
	if from_mall:
		get_tree().remove_meta(&"oscar_from_mall")
	hero.position = Vector2(door_x, FLOOR_Y)
	# Hero 入树时会记住脚下坐标，F6 必须在这之前落位。
	if OS.is_debug_build() and get_tree().has_meta("dev_warp_x"):
		hero.position.x = float(get_tree().get_meta("dev_warp_x"))
		get_tree().remove_meta("dev_warp_x")
	add_child(hero)
	if central:
		add_child(hall.door)
	hero.set_light(
		{
			"amb": "#9db5c5",
			"amb_amt": 0.25,
			"key": "#e7e7ce",
			"key_amt": 0.22,
			"lamp": "#ffcd82",
			"lamps":
			# 壁灯、门厅里漏出来的暖光、售票机的屏、拱窗中间的壁灯、车门、行情板。
			[
				[30, 110, 140],
				[190, 110, 140],
				[112, 140, 110, "#f2bd74"],
				[248, 156, 74, "#e8c48c"],
				[471, 80, 170],
				[592, 142, 97],
				[716, 110, 130]
			] if central else [
				[312, 142, 97],
				[523, 118, 157],
				[814, 118, 176, "#afd6df"],
				[1038, 117, 101, "#92a8bf"],
				[1168, 117, 107, "#adc3d2"],
				[1298, 117, 118, "#b4d7e1"]
			]
		}
	)
	if central and from_mall:
		hero.position.x = CORNER_X
	cam.position = Vector2(_look_at(hero.position.x), 135)
	add_child(cam)
	add_child(hud)
	_make_ui()
	sound.bus = "SFX"
	sound.volume_db = -10
	add_child(sound)
	bag.can = func() -> bool: return not busy and not inside and is_nan(walk_to) and not kiosk.busy() and not is_instance_valid(exchange)
	add_child(bag)
	_refresh_prompt()
	if central and from_mall:
		_come_down()


func _name_of(key: String) -> String:
	return I18n.row_text(NAMES[key])


func _sign(key: String, x: int, y: int, width: int) -> Label:
	var label := Label.new()
	label.theme = UITheme.get_theme()
	label.text = _name_of(key)
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.add_theme_color_override("font_color", Color("#d7b283") if central else Color("#ded4be"))
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(label)
	var box := Rect2(x, y, width, 18)
	UITheme.seat(label, box)
	$PlanetPause.language_changed.connect(func(_code):
		label.text = _name_of(key)
		UITheme.seat(label, box))
	return label


## 售票机和读卡器，加在主角之前，主角走在机器前面。探监区那台换成这一站的冷灰，靠在车门右边的墩子上。
func _make_gate() -> void:
	kiosk.from = "central" if central else "visit"
	reader.from = kiosk.from
	kiosk.position = Vector2(248 if central else 383, FLOOR_Y)
	reader.position = Vector2(door_x + 33, 178)
	add_child(kiosk)
	add_child(reader)
	if not central:
		kiosk._tex = HALL.art(HALL.ART + "visit/kiosk.png")
		reader._tex = HALL.art(HALL.ART + "visit/reader.png")


func _make_train() -> void:
	train.position = Vector2(door_x + 42, 85)
	train.scale.x = -1
	add_child(train)
	var car := Sprite2D.new()
	car.centered = false
	car.texture = CAR
	if central:
		# 出站门那面墙在车前面，墙上的窄窗是透的，车尾只画到墙角。
		car.region_enabled = true
		car.region_rect = Rect2(0, 0, 343, CAR.get_height())
	train.add_child(car)
	left_leaf.texture = LEFT
	right_leaf.texture = RIGHT
	for leaf in [left_leaf, right_leaf]:
		leaf.centered = false
		leaf.region_enabled = true
		train.add_child(leaf)
	_set_doors(0)


func _set_doors(fraction: float) -> void:
	var w := roundi(18 * fraction)
	left_leaf.visible = w > 0
	right_leaf.visible = w > 0
	if w > 0:
		left_leaf.region_rect = Rect2(18 - w, 0, w, 96)
		right_leaf.region_rect = Rect2(0, 0, w, 96)
		left_leaf.position = Vector2(24, 22)
		right_leaf.position = Vector2(60 - w, 22)


func _make_hall() -> void:
	_sign("desk", 444, 51, 144)
	clerk = Sprite2D.new()
	clerk.texture = OFFICER
	clerk.centered = false
	clerk.flip_h = true
	clerk.region_enabled = true
	clerk.region_rect = Rect2(0, 0, 80, 42)
	clerk.position = Vector2(495, 111)
	add_child(clerk)
	_guard_air = preload("res://planets/scripts/guard_air.gd").new()
	add_child(_guard_air)
	var rain := AudioStreamPlayer.new()
	rain.stream = RAIN
	rain.bus = "SFX"
	rain.volume_db = -21.0
	add_child(rain)
	rain.play()


func _make_ui() -> void:
	for one: KeyTag in ways:
		hud.add_child(one)
	hud.add_child(prompt)
	hud.add_child(dialog)
	veil.size = Vector2(480, 270)
	veil.color = Color("#0d141b")
	veil.mouse_filter = Control.MOUSE_FILTER_IGNORE
	veil.modulate.a = 0.0
	hud.add_child(veil)
	var by_train := get_tree().has_meta(&"oscar_by_train")
	if by_train:
		get_tree().remove_meta(&"oscar_by_train")
	if by_train or from_mall:
		veil.modulate.a = 1.0
		create_tween().tween_property(veil, "modulate:a", 0.0, 0.32)


func _lights() -> void:
	if hero.visible:
		# 上台阶时影子跟着脚走，窄一些。
		var y := _ground()
		var wide := 15.0 if inside else 24.0
		var dark := hero.modulate.a * (0.45 if inside else 1.0)
		weather.draw_rect(
			Rect2(hero.position.x - wide, y - 1, wide * 2.0, 2), Color(0.01, 0.02, 0.04, 0.66 * dark)
		)
		weather.draw_rect(
			Rect2(hero.position.x - wide * 0.66, y - 2, wide * 1.32, 2), Color(0.01, 0.02, 0.04, 0.42 * dark)
		)
	if central:
		for i in 5:
			var h := 1 + int(fposmod(clock * 5 + i * 1.7, 8))
			weather.draw_rect(Rect2(709 + i * 4, 148 - h, 2, h), Color("#e4aa5e"))
		return
	if visit.registered and int(visit.message) < 0:
		var pulse := 0.65 + 0.35 * sin(clock * 4.0)
		weather.draw_rect(Rect2(1325, 62, 4, 3), Color(0.5, 1, 0.74, pulse))
		PIX.disc(weather, Vector2(1327, 63), 6, Color(0.4, 1, 0.69, 0.12 * pulse))


func _process(delta: float) -> void:
	clock += delta
	if not central:
		const IDLE := [0, 0, 0, 0, 0, 1, 1, 1, 2, 2, 2, 0]
		clerk.region_rect.position.x = 80 * IDLE[int(clock * 10) % IDLE.size()]
		_guard_air.step(delta, hero, [clerk], true)
	weather.queue_redraw()
	if inside or not is_nan(walk_to):
		_tidy(delta)
	kiosk.look(hero.position.x)
	hero.dir = 0
	if busy or DevWarp.visible or bag.shown:
		for one: KeyTag in ways:
			one.hide()
		if not is_nan(walk_to) and not DevWarp.visible:
			hero.dir = signi(int(signf(walk_to - hero.position.x)))
			_move_camera(delta)
		elif not hero.puppet:
			hero.vel = 0.0
		hall.follow(cam.position.x - 240, clock)
		return
	var right := Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT)
	var left := Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT)
	hero.dir = int(right) - int(left)
	hero.fast = Input.is_key_pressed(KEY_SHIFT)
	_move_camera(delta)
	hall.follow(cam.position.x - 240, clock)
	_refresh_prompt()


func _look_at(x: float) -> float:
	if central:
		return clampf(x, 240, CENTRAL_WIDTH - 240.0)
	return clampf(x + lerpf(-72, 24, smoothstep(312.0, 480.0, x)), 240, 1200)


func _move_camera(delta: float) -> void:
	cam.position.x = roundf(move_toward(cam.position.x, _look_at(hero.position.x), 510 * delta))


func _nearest(x: float) -> String:
	if kiosk.near(x):
		return "kiosk"
	if central:
		if x >= BOARD_X:
			return "board"
		if absf(x - EXIT_X) <= 50.0:
			return "exit"
		return "train" if absf(x - door_x) <= 54 else ""
	var found := ""
	var best := 62.0
	for key: String in STOPS:
		var distance := absf(x - float(STOPS[key]))
		if distance < best:
			best = distance
			found = key
	return found


func _refresh_prompt() -> void:
	target = _nearest(hero.position.x)
	var ticket: String = FARE.ticket_to(kiosk.from)
	var words := ""
	if target == "train":
		words = (
			I18n.row_text(["E  Choose a stop", "E  选站上车", "E  Choisir l’arrêt"])
			if ticket == ""
			else I18n.row_text(["E  Board for %s", "E  刷票上车  去%s", "E  Monter : %s"]) % FARE.stop_name(ticket)
		)
	elif target == "kiosk":
		words = "E  " + kiosk.label()
	elif target != "":
		words = "E  " + _name_of(target)
	prompt.text = words
	prompt.visible = words != "" and not busy
	if prompt.visible:
		prompt.under(_place_of(target) - cam.position.x + 240.0, FLOOR_Y)
	_show_ways()


## 能碰的那样东西在站台的哪儿，提示挂在它底下。
func _place_of(key: String) -> float:
	match key:
		"kiosk": return kiosk.position.x
		"train": return door_x
		"exit": return EXIT_X
		"board": return BOARD_X + 41.0
	return float(STOPS[key])


## 左右两边指路：那样东西还在画面外才写，走到看得见就收掉。
func _show_ways() -> void:
	var metro: Array = ["Metro", "地铁", "Métro"] if central else ["Train", "列车", "Train"]
	var left := cam.position.x - 240.0
	var says := ["", ""]
	if door_x < left:
		says[0] = "←  " + I18n.row_text(metro)
	elif central and EXIT_X < left:
		says[0] = "←  " + _name_of("exit")
	if door_x > left + 480.0:
		says[1] = I18n.row_text(metro) + "  →"
	elif not central and STOPS.three > left + 480.0:
		says[1] = (I18n.row_text(["Phone 03", "三号机", "Téléphone 03"]) if visit.registered and int(visit.message) == -1 else I18n.row_text(["Visiting hall", "探监大厅", "Parloir"])) + "  →"
	for i in 2:
		ways[i].text = says[i]
		ways[i].edge(i * 2 - 1, FLOOR_Y + 7.0)
		ways[i].visible = says[i] != "" and not busy and not (prompt.visible and prompt.get_rect().grow(6).intersects(ways[i].get_rect()))


func _unhandled_input(event: InputEvent) -> void:
	if DevWarp.visible:
		return
	if is_instance_valid(exchange):
		exchange.handle(event)
		get_viewport().set_input_as_handled()
		return
	# 买票的界面自己接输入；主角自己走的时候什么都不接。
	if kiosk.busy() or inside or not is_nan(walk_to):
		return
	if not busy and event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and event.pressed:
		var spot := _nearest(hero.position.x)
		var at: Vector2 = event.position + Vector2(cam.position.x - 240, 0)
		var box := Rect2()
		match spot:
			"train": box = Rect2(door_x - 22, 100, 44, 120)
			"kiosk": box = kiosk.box()
			"exit": box = Rect2(58, 66, 104, 154)
			"board": box = Rect2(676, 37, 78, 145)
		# 探监区原来只认键盘，这里只给车门和售票机加上点击。
		if box.has_area() and (box.has_point(at) or prompt.get_rect().has_point(event.position)):
			_interact(spot)
			get_viewport().set_input_as_handled()
			return
	var key := event as InputEventKey
	if busy:
		if key != null and key.keycode == KEY_ESCAPE and key.pressed and not key.echo:
			if dialog.menu_open() and cancel_option >= 0:
				# 走普通的收起动画，避免把上一组选项留在画面上。
				dialog._menu_choose(cancel_option)
			elif dialog.is_open():
				dialog.confirm()
		elif key != null and key.keycode == KEY_F:
			var mapped := key.duplicate() as InputEventKey
			mapped.keycode = KEY_E
			dialog.handle_input(mapped)
		else:
			dialog.handle_input(event)
	elif (
		key != null
		and key.pressed
		and not key.echo
		and key.keycode in [KEY_E, KEY_F, KEY_SPACE, KEY_ENTER, KEY_Z]
	):
		var spot := _nearest(hero.position.x)
		if spot != "":
			_interact(spot)


func _choose(options: Array) -> int:
	cancel_option = options.size() - 1
	var choice := await dialog.choose_line(options)
	cancel_option = -1
	return choice


func _play(stream: AudioStream) -> void:
	sound.stream = stream
	sound.play()


func _say(who: String, words: Array) -> void:
	var x := hero.position.x
	var y := 145.0
	if who == "clerk":
		x = 536
		y = 104
	elif STOPS.has(who):
		x = float(STOPS[who])
		y = 111
	var anchor := Vector2(x - cam.position.x + 240, y)
	var color := UITheme.ACCENT if who == "self" else UITheme.WARM
	await dialog.say(_name_of(who), color, I18n.row_text(words), func(): return anchor)


func _interact(spot: String) -> void:
	busy = true
	hero.vel = 0.0
	hero.dir = 0
	prompt.hide()
	match spot:
		"kiosk":
			await kiosk.open()
		"train":
			# 没票就在车门口打开同一张线路图，买完接着打孔上车；按 Esc 留在站台。
			if await kiosk.fetch():
				var held: Dictionary = FARE.ticket.duplicate()
				if await _board(await reader.punch()):
					return
				FARE.ticket = held
		"exit":
			if await _go_up():
				return
		"board":
			exchange = preload("res://planets/scripts/oscar_exchange.gd").new()
			hud.add_child(exchange)
			exchange.clicked.connect(func(): _play(RAIL))
			_play(BELL)
			await exchange.closed
			sound.stop()
			exchange.queue_free()
			exchange = null
		"desk":
			await _desk()
		"ticket":
			await _say(
				"ticket",
				(
					[
						"Visitor 03. Inmate number pending.",
						"访客编号 03。服刑人员编号待分配。",
						"Visiteur 03. Matricule du détenu en attente."
					]
					if visit.registered
					else [
						"Please register at the window on the left.",
						"请先到左侧窗口登记。",
						"Veuillez vous inscrire au guichet à gauche."
					]
				)
			)
		"flowers":
			await _say(
				"flowers",
				[
					"The card says, “For the day you get out.”",
					"卡片上写着「等你出来那天」。",
					"Sur la carte, « Pour le jour de ta sortie. »"
				]
			)
			await _say(
				"self",
				[
					"They're paper. They'll keep.",
					"是纸做的。放得住。",
					"Elles sont en papier. Elles tiendront."
				]
			)
		"one":
			await _say(
				"one",
				[
					"Calls last five minutes. The first minute is a reminder that calls last five minutes.",
					"通话限时五分钟。第一分钟用于播报通话限时五分钟。",
					"Durée des appels, cinq minutes. La première minute sert à annoncer cette limite."
				]
			)
		"two":
			await _say(
				"two",
				[
					"Height marks on the glass. Beside the highest one, “Taller than Dad.”",
					"玻璃上画着一道道身高线。最高的那道旁边写着「超过爸爸了」。",
					"Des traits sur la vitre. Tout en haut, « Plus grand que papa. »"
				]
			)
		"three":
			await _phone()
		"wall":
			await _say(
				"wall",
				[
					"Visitors stop here. No access to the prison. Trains depart to the left.",
					"探监区到此为止。监区封闭。乘车请往左。",
					"Fin du parloir. Prison inaccessible. Trains à gauche."
				]
			)
	dialog.close_box()
	busy = false
	prompt.show()
	_refresh_prompt()


func _desk() -> void:
	if visit.registered:
		await _say(
			"clerk",
			[
				"Number 03. Still no sign of you on the other side.",
				"三号。里头那个你，还是没来。",
				"Numéro 03. De l’autre côté, vous manquez toujours à l’appel."
			]
		)
		return
	await _say("clerk", ["Who are you here to see?", "你来探谁？", "Vous venez voir qui ?"])
	var answer := await _choose(
		[
			I18n.row_text(["Myself.", "我自己。", "Moi."]),
			I18n.row_text(["Can I get through here?", "这里能过去吗？", "Je peux passer par ici ?"]),
			I18n.row_text(["Never mind.", "先不登记。", "Laisser tomber."])
		]
	)
	if answer == 1:
		await _say(
			"clerk",
			[
				"Only your voice gets through. The phones are on your right.",
				"只有声音能过去。电话在右边。",
				"Seule votre voix peut passer. Téléphones à droite."
			]
		)
	elif answer == 0:
		visit.registered = true
		_play(BELL)
		await _say(
			"clerk",
			[
				"Your name is here. You never checked in.",
				"有你名字。一直没来报到。",
				"Votre nom est là. Vous ne vous êtes jamais présenté au greffe."
			]
		)
		await _say(
			"clerk",
			[
				"Phone 03. You can leave yourself a message.",
				"三号机。可以给自己留句话。",
				"Téléphone 03. Vous pouvez vous laisser un message."
			]
		)


func _phone() -> void:
	if not visit.registered:
		await _say(
			"three",
			[
				"Please check in at the window on the left.",
				"请先到左边的探监窗口登记。",
				"Inscription au guichet à gauche."
			]
		)
		return
	if int(visit.message) >= 0:
		await _say("record", MESSAGES[int(visit.message)])
		await _say("three", ["Not yet delivered.", "对方尚未收听。", "Message non écouté."])
		return
	await _say(
		"three",
		[
			"The person you are visiting hasn't arrived yet. Leave a message after the tone.",
			"您探望的人还没到。请在提示音后留言。",
			"La personne attendue n’est pas encore là. Laissez un message après le bip."
		]
	)
	_play(BELL)
	var options := [
		I18n.row_text(MESSAGES[0]),
		I18n.row_text(MESSAGES[1]),
		I18n.row_text(["Hang up.", "挂断。", "Raccrocher."])
	]
	var choice := await _choose(options)
	if choice in [0, 1]:
		visit.message = choice
		_play(SEND)
		await _say(
			"three",
			[
				"Saved. We'll play it when you arrive.",
				"已保存。等您到了，我们就放给您听。",
				"Enregistré. On vous le fera écouter à votre arrivée."
			]
		)


## 脚下的地有多高。门厅的台阶正对着镜头，每一级横着都一样高，所以整条地一起换。
func _ground() -> float:
	return FLOOR_Y if tread < 0 else float(TREADS[tread])


## 主角自己走到 x（平地）。
func _walk(x: float) -> void:
	walk_to = x
	hero.fast = false
	var last := hero.position.x
	while absf(hero.position.x - x) > 1.5 and (hero.position.x - x) * (last - x) > 0.0:
		last = hero.position.x
		await get_tree().process_frame
	walk_to = NAN
	hero.vel = 0.0


## 领着主角在平台上横着走。
func _lead(x: float, seconds: float, face: int) -> void:
	led_face = face
	var tween := create_tween()
	tween.tween_property(self, "led:x", x, seconds).set_trans(Tween.TRANS_SINE)
	await tween.finished


## 上或者下一级，六条触手分两拨换过去。往上是身子先提起来，脚再落到那一级；
## 往下是身子先蹲下去，脚再跟上，不然触手会被拉成直的一长条。
func _step(to: int, x: float) -> void:
	var up := to > tread
	var y := FLOOR_Y if to < 0 else float(TREADS[to])
	var tween := create_tween().set_parallel()
	tween.tween_property(self, "led:x", x, STEP_TIME)
	tween.tween_property(self, "led:y", y - 6.0 if up else y + 4.0, 0.3).set_trans(Tween.TRANS_SINE)
	await get_tree().create_timer(0.08 if up else 0.15).timeout
	tread = to
	_reach(0)
	await get_tree().create_timer(0.1).timeout
	_reach(1)
	await tween.finished


func _reach(half: int) -> void:
	for i in hero.legs.size():
		if i % 2 == half:
			_plant(hero.legs[i])


## 自己走的这段地方窄，触手不许拖在身后：离根超过 10 就收回来重新落，抬在空中的也跟着身子带，
## 带到离根 14 以内。同时最多抬三条，除非已经拖得很远。
func _tidy(delta: float) -> void:
	var air := 0
	for leg: Hero.Leg in hero.legs:
		if leg.st != Hero.GRIP:
			air += 1
	for leg: Hero.Leg in hero.legs:
		var root := hero.position.x + leg.root.x * hero.facing
		if leg.st == Hero.GRIP:
			var far := absf(leg.tip.x - root)
			if far > 14.0 or (far > 10.0 and air < 3):
				_plant(leg)
				air += 1
			continue
		if leg.st == Hero.GROPE or absf(leg.goal.x - root) > 30.0:
			_plant(leg)
		leg.from.x = move_toward(leg.from.x, clampf(leg.from.x, root - 14.0, root + 14.0), 240.0 * delta)


## 把一条触手抬起来，落到根附近：横着走时落在前面一点，上下台阶时往自己那侧撇一点。
func _plant(leg: Hero.Leg) -> void:
	var root := hero.position.x + leg.root.x * hero.facing
	var way := float(hero.facing)
	var x := root + clampf(hero.vel * 0.2, -12.0, 12.0) + way * leg.want * 0.15
	if absf(hero.vel) < 20.0:
		way = signf(leg.root.x * hero.facing + 0.1)
		x = root + way * (leg.want * 0.22 + 3.0)
	leg.from = leg.tip
	leg.goal = Vector2(x, _ground() - 1.0)
	leg.probe = leg.goal + Vector2(-way * 3.0, -1.0)
	leg.t = 0.0
	leg.dur = 0.18
	leg.st = Hero.REACH


## 主角在门厅里时听 led 的，排到过路的人后面，再盖上门框和扶手；出来就排回去，自己走。
func _go_inside(yes: bool) -> void:
	inside = yes
	hall.door.visible = yes
	if yes:
		hero.lead = func() -> Array: return [led, led_face, false, 0.0, NAN]
	else:
		hero.lead = Callable()
		hero.puppet = false
		hero.dir = 0
		hero.vel = 0.0
	for one: Node in [weather, hero, hall.door]:
		move_child(one, -1)
		if yes:
			move_child(one, hall.nearby.get_index())


## 出站：走上台阶，到平台转身往左，走进拐角的暖光里。一路 busy 都是真的，暂停菜单打不开，也不会再响应一次。
func _go_up() -> bool:
	await _walk(STEP_X)
	led = Vector2(hero.position.x, FLOOR_Y)
	led_face = 1
	hero.puppet = true                    # 先标上，触手从现在扒着的地方接着走，不重新摆
	_go_inside(true)
	for i in TREADS.size():
		await _step(i, STEP_X + STEP_WIDE * (i + 1))
	led_face = -1
	hero.facing = -1
	_reach(0)
	await get_tree().create_timer(0.1).timeout
	_reach(1)
	await get_tree().create_timer(0.12).timeout
	var tween := create_tween()
	tween.tween_property(hero, "modulate:a", 0.0, 0.42).set_delay(0.66)
	tween.parallel().tween_property(veil, "modulate:a", 1.0, 0.46).set_delay(0.8)
	_lead(CORNER_X, 1.15, -1)
	await tween.finished
	var tree := get_tree()
	tree.set_meta(&"oscar_mall_entry", "mall_c0r2/地铁口")
	if tree.change_scene_to_file(MALL) == OK:
		return true
	tree.remove_meta(&"oscar_mall_entry")
	hero.modulate.a = 1.0
	veil.modulate.a = 0.0
	await _go_down()
	return false


## 从商业城回来：从拐角走出来，下台阶，踩到地上才能自己走。
func _come_down() -> void:
	busy = true
	prompt.hide()
	hero.modulate.a = 0.0
	create_tween().tween_property(hero, "modulate:a", 1.0, 0.4)
	await _go_down()
	busy = false
	prompt.show()
	_refresh_prompt()


func _go_down() -> void:
	tread = TREADS.size() - 1
	led = Vector2(CORNER_X, _ground())
	led_face = 1
	if not inside:
		_go_inside(true)
	await _lead(STEP_X, 0.6, 1)
	for i in range(tread - 1, -2, -1):
		await _step(i, led.x + STEP_WIDE)
	_go_inside(false)


## 开门上车，进车厢场景。
func _board(to: String) -> bool:
	var clip: AudioStream = FARE.sound("doors")
	if clip != null:
		_play(clip)
	var tween := create_tween()
	tween.tween_method(_set_doors, 0.0, 1.0, 0.4)
	tween.tween_property(hero, "modulate:a", 0.0, 0.25)
	tween.tween_property(veil, "modulate:a", 1.0, 0.35)
	await tween.finished
	if FARE.ride(self, kiosk.from, to):
		return true
	_set_doors(0)
	veil.modulate.a = 0.0
	hero.modulate.a = 1.0
	return false
