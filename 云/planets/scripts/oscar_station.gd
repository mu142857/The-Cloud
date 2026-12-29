extends Node2D
## 奥斯卡星公共线，2026-12-28。作者指定地铁止于探监区，监区和出逃由本2兔负责。
## 各站独立场景让开发地图始终能标出当前站。站台试乘不读写正篇进度或钱包。

const VISIT := "res://planets/scenes/oscar_visit.tscn"
const LAW := "res://planets/scenes/oscar_law.tscn"
const CENTRAL := "res://planets/scenes/oscar_central.tscn"
const DIALOG := preload("res://scripts/story_dialogue.gd")
const HALL := preload("res://planets/scripts/oscar_hall.gd")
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
	"central": ["Commerce District", "商业城", "Centre commercial"],
	"desk": ["Visitor check-in", "探监登记", "Accueil du parloir"],
	"ticket": ["Ticket dispenser", "取号机", "Distributeur de tickets"],
	"flowers": ["Flowers", "长椅上的花", "Bouquet sur le banc"],
	"one": ["Phone 01", "一号机", "Téléphone 01"],
	"two": ["Phone 02", "二号机", "Téléphone 02"],
	"three": ["Phone 03", "三号机", "Téléphone 03"],
	"wall": ["Restricted area", "隔离墙", "Zone interdite"],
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

var hero := Hero.new()
var cam := Camera2D.new()
var dialog := DIALOG.new()
var hud := CanvasLayer.new()
var prompt := Label.new()
var hall := HALL.new()
var train := Node2D.new()
var left_leaf := Sprite2D.new()
var right_leaf := Sprite2D.new()
var clerk: Sprite2D
var veil := ColorRect.new()
var sound := AudioStreamPlayer.new()
var weather := Node2D.new()
var clock := 0.0
var busy := false
var target := ""
var visit := {"registered": false, "message": -1}
var destination: String:
	get: return _name_of("visit" if central else "central")
var cancel_option := -1
var exchange: Node2D


func _ready() -> void:
	if not GameSettings.loaded:
		GameSettings.load_and_apply()
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--lang="):
			I18n.lang = I18n.match_locale(arg.trim_prefix("--lang="))
	# 只在这一局的两个站台间保留，关闭游戏即清空。
	if not get_tree().has_meta(SESSION):
		get_tree().set_meta(SESSION, visit)
	visit = get_tree().get_meta(SESSION)
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	add_child(hall)
	hall.build(central, FLOOR_Y)
	_make_train()
	_sign(_name_of("central" if central else "visit"), 74, 45, 136)
	if not central:
		_make_hall()
	weather.draw.connect(_lights)
	add_child(weather)
	hero.bounds = Vector2(30, 446 if central else VISIT_END)
	hero.solid_fn = func(p: Vector2) -> bool: return p.y >= FLOOR_Y
	hero.position = Vector2(DOOR_X, FLOOR_Y)
	add_child(hero)
	hero.set_light(
		{
			"amb": "#9db5c5",
			"amb_amt": 0.25,
			"key": "#e7e7ce",
			"key_amt": 0.22,
			"lamp": "#ffcd82",
			"lamps":
			[
				[312, 142, 97],
				[523, 118, 157],
				[814, 118, 176, "#afd6df"],
				[1038, 117, 101, "#92a8bf"],
				[1168, 117, 107, "#adc3d2"],
				[1298, 117, 118, "#b4d7e1"]
			]
		}
	)
	cam.position = Vector2(240, 135)
	add_child(cam)
	add_child(hud)
	_make_ui()
	sound.bus = "SFX"
	sound.volume_db = -10
	add_child(sound)
	_refresh_prompt()


func _name_of(key: String) -> String:
	return I18n.row_text(NAMES[key])


func _sign(words: String, x: int, y: int, width: int) -> void:
	var label := Label.new()
	label.theme = UITheme.get_theme()
	label.text = words
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	label.add_theme_color_override("font_color", Color("#d7b283"))
	label.position = Vector2(x, y)
	label.size = Vector2(width, 18)
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(label)


func _make_train() -> void:
	train.position = Vector2(DOOR_X + 42, 85)
	train.scale.x = -1
	add_child(train)
	var car := Sprite2D.new()
	car.centered = false
	car.texture = HALL.art("coach")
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
	_sign(_name_of("desk"), 444, 51, 144)
	clerk = Sprite2D.new()
	clerk.texture = OFFICER
	clerk.centered = false
	clerk.flip_h = true
	clerk.region_enabled = true
	clerk.region_rect = Rect2(0, 0, 80, 42)
	clerk.position = Vector2(495, 111)
	clerk.modulate = Color("#c8b7ad")
	add_child(clerk)
	var rain := AudioStreamPlayer.new()
	rain.stream = RAIN
	rain.bus = "SFX"
	rain.volume_db = -21.0
	add_child(rain)
	rain.play()


func _make_ui() -> void:
	prompt.theme = UITheme.get_theme()
	prompt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	prompt.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	prompt.add_theme_color_override("font_color", Color("#ffe1a2"))
	prompt.add_theme_stylebox_override("normal", UITheme.box(Color("#10191fea")))
	prompt.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud.add_child(prompt)
	hud.add_child(dialog)
	veil.size = Vector2(480, 270)
	veil.color = Color("#0d141b")
	veil.mouse_filter = Control.MOUSE_FILTER_IGNORE
	veil.modulate.a = 0.0
	hud.add_child(veil)
	if get_tree().has_meta(&"oscar_by_train"):
		get_tree().remove_meta(&"oscar_by_train")
		veil.modulate.a = 1.0
		create_tween().tween_property(veil, "modulate:a", 0.0, 0.32)


func _lights() -> void:
	if hero.visible:
		weather.draw_rect(
			Rect2(hero.position.x - 24, FLOOR_Y - 1, 48, 2), Color(0.01, 0.02, 0.04, 0.66)
		)
		weather.draw_rect(
			Rect2(hero.position.x - 16, FLOOR_Y - 2, 32, 2), Color(0.01, 0.02, 0.04, 0.42)
		)
	if central:
		for i in 5:
			var h := 1 + int(fposmod(clock * 5 + i * 1.7, 8))
			weather.draw_rect(Rect2(429 + i * 4, 148 - h, 2, h), Color("#e4aa5e"))
		return
	if visit.registered and int(visit.message) < 0:
		var pulse := 0.65 + 0.35 * sin(clock * 4.0)
		weather.draw_rect(Rect2(1325, 62, 4, 3), Color(0.5, 1, 0.74, pulse))
		weather.draw_circle(Vector2(1327, 63), 6, Color(0.4, 1, 0.69, 0.12 * pulse))


func _process(delta: float) -> void:
	clock += delta
	if not central:
		const IDLE := [0, 0, 0, 0, 0, 1, 1, 1, 2, 2, 2, 0]
		clerk.region_rect.position.x = 80 * IDLE[int(clock * 10) % IDLE.size()]
	weather.queue_redraw()
	hero.dir = 0
	if busy or DevWarp.visible:
		hall.follow(cam.position.x - 240, clock)
		hero.vel = 0.0
		return
	var right := Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT)
	var left := Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT)
	hero.dir = int(right) - int(left)
	hero.fast = Input.is_key_pressed(KEY_SHIFT)
	if not central:
		var lead := lerpf(-72, 24, smoothstep(312.0, 480.0, hero.position.x))
		var dest := clampf(hero.position.x + lead, 240, 1200)
		cam.position.x = roundf(move_toward(cam.position.x, dest, 510 * delta))
	hall.follow(cam.position.x - 240, clock)
	_refresh_prompt()


func _nearest(x: float) -> String:
	if central:
		if x >= 394:
			return "board"
		return "train" if absf(x - DOOR_X) <= 54 else ""
	var found := ""
	var best := 62.0
	for key: String in STOPS:
		var distance := absf(x - float(STOPS[key]))
		if distance < best:
			best = distance
			found = key
	return found


func _refresh_prompt() -> void:
	var next := _nearest(hero.position.x)
	if next == target and not prompt.text.is_empty():
		return
	target = next
	var words: String
	if target == "train" and central:
		words = I18n.row_text(["← →  Walk     E  Choose a stop", "← →  走动     E  选择车站", "← →  Marcher     E  Choisir une station"])
	elif target == "train":
		words = (
			I18n.row_text(
				[
					"← →  Walk     E  Ride to %s",
					"← →  走动     E  乘车去%s",
					"← →  Marcher     E  Train pour %s"
				]
			)
			% destination
		)
	elif target != "":
		words = "E  " + _name_of(target)
	elif central:
		words = I18n.row_text(["Metro","地铁","Métro"])
		words = ("←  " if hero.position.x > DOOR_X else "→  ") + words
	elif hero.position.x < 250:
		words = I18n.row_text(["→  Train to %s", "→  前往%s的列车", "→  Train pour %s"]) % destination
	elif visit.registered and int(visit.message) == -1:
		words = I18n.row_text(["→  Phone 03", "→  三号机", "→  Téléphone 03"])
	else:
		words = I18n.row_text(
			["←  Train    →  Visiting hall", "←  列车    →  探监大厅", "←  Train    →  Parloir"]
		)
	prompt.text = words
	prompt.size = Vector2(
		ceilf(UITheme.font().get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x) + 20, 22
	)
	prompt.position = Vector2(roundf(240 - prompt.size.x * 0.5), 232)


func _unhandled_input(event: InputEvent) -> void:
	if DevWarp.visible:
		return
	if is_instance_valid(exchange):
		exchange.handle(event)
		get_viewport().set_input_as_handled()
		return
	if central and not busy and event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and event.pressed:
		if _nearest(hero.position.x) == "train" and (Rect2(290,100,44,120).has_point(event.position) or prompt.get_rect().has_point(event.position)):
			_interact("train")
			get_viewport().set_input_as_handled()
			return
		if _nearest(hero.position.x) == "board" and Rect2(396,37,78,145).has_point(event.position):
			_interact("board")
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
		"train":
			var stops := [I18n.row_text(["Ride to %s", "乘车去%s", "Train pour %s"]) % destination]
			if central:
				stops.append(I18n.row_text(["Ride to Legal", "乘车去法务部", "Train pour le service juridique"]))
			stops.append(I18n.row_text(["Stay here", "留在本站", "Rester ici"]))
			var ride := await _choose(stops)
			if ride >= 0 and ride < stops.size()-1:
				var departed := await _ride(LAW if ride == 1 else (VISIT if central else CENTRAL))
				if departed:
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


func _ride(to: String) -> bool:
	_play(RAIL)
	hero.hide()
	var tween := create_tween()
	tween.tween_method(_set_doors, 0.0, 1.0, 0.36)
	tween.tween_property(train, "position:x", -20.0, 0.84).set_trans(Tween.TRANS_QUAD).set_ease(
		Tween.EASE_IN
	)
	tween.parallel().tween_property(veil, "modulate:a", 1.0, 0.46).set_delay(0.38)
	await tween.finished
	var tree := get_tree()
	tree.set_meta(&"oscar_by_train", true)
	if tree.change_scene_to_file(to) == OK:
		return true
	tree.remove_meta(&"oscar_by_train")
	train.position.x = DOOR_X + 42
	_set_doors(0)
	veil.modulate.a = 0.0
	hero.show()
	return false
