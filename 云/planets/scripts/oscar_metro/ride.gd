extends Node2D
## 奥斯卡星地铁的车厢，2026-12-29。作者：「然后呢，你就可以进入车站的车厢，然后呢，窗外过一些动画，然后呢，你就到了下一站，
## 就有点像空洞骑士的鹿角站」「车厢就是之前的颜色就行了，因为它是同一列车」。
## 车厢是作者的 art/home_train/car.png，只把两扇门裁成能开的，颜色一格没改。
## 上车 → 关门 → 离站 → 隧道 → 天色变过去 → 进站 → 开门，走到门口按 E 下车。行车 12.6 秒，按住空格快进到进站。
## 从哪到哪读 fare.gd 的 trip。直接打开这个场景时没有 trip，就进试坐的小站台（trial.gd），买票上车一整套都能走。
const FARE := preload("res://planets/scripts/oscar_metro/fare.gd")
const HERO := preload("res://planets/scripts/oscar_hero.gd")
const BAG := preload("res://planets/scripts/oscar_bag.gd")
const OUTSIDE := preload("res://planets/scripts/oscar_metro/outside.gd")
const RIDERS := preload("res://planets/scripts/oscar_metro/riders.gd")
const SWEEP := preload("res://planets/scripts/oscar_metro/sweep.gdshader")
const FLOOR_Y := 228.0
const DOORS := [52.0, 346.0]
const SEAT_Y := 205.0                # 坐下时脚底该在的高度：大衣下摆刚好搭在椅面上，触手垂下来
const START := -1.35                 # 门还开着
const SHUT := Vector2(-0.70, -0.15)
const RUSH := 4.0
## 灯闪：[第几秒, 多久, 暗多少]
const BLINKS := [[4.10, 0.06, 0.34], [4.24, 0.05, 0.22], [4.38, 0.12, 0.40], [8.70, 0.05, 0.20]]

var from := ""
var to := ""
var t := START
var outside := OUTSIDE.new()
var riders := RIDERS.new()
var hero := HERO.new()
var bag := BAG.new()
var leaves: Array[Sprite2D] = []
var straps := Node2D.new()
var light := Sprite2D.new()
var drops := Node2D.new()
var dim := ColorRect.new()
var veil := ColorRect.new()
var hud := CanvasLayer.new()
var prompt := Label.new()
var plate := Label.new()
var rail := AudioStreamPlayer.new()
var tube := AudioStreamPlayer.new()
var rain := AudioStreamPlayer.new()
var voice := AudioStreamPlayer.new()
var rush := 1.0
var seat := -1.0                     # 坐在哪张椅子，-1 = 站着
var sit := 0.0                       # 0 站 1 坐
var _stood := Vector2.ZERO
var _moving := false                 # 正在坐下 / 起来
var _open := 1.0
var _busy := false
var _held := 0.0                     # 手指按在车厢上多久
var _finger := Vector2.INF
var _said := {}
var _told := 0.0                     # 提示露面多久了
var _riding := false


func _ready() -> void:
	if not GameSettings.loaded:
		GameSettings.load_and_apply()
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--lang="):
			I18n.lang = I18n.match_locale(arg.trim_prefix("--lang="))
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	if not FARE.trip.has("from"):
		add_child(preload("res://planets/scripts/oscar_metro/trial.gd").new())
		set_process(false)
		set_process_unhandled_input(false)
		return
	_riding = true
	from = FARE.trip.from
	to = FARE.trip.to
	add_child(preload("res://planets/scripts/planet_pause.gd").new())
	$PlanetPause.language_changed.connect(func(_code: String) -> void: _words())
	add_child(outside)
	outside.setup(from, to)
	_car()
	hero.bounds = Vector2(34, 464)
	hero.solid_fn = func(p: Vector2) -> bool: return p.y >= FLOOR_Y
	hero.position = Vector2(DOORS[0], FLOOR_Y)
	add_child(hero)
	hero.set_light({
		"amb": "#c7a47c", "amb_amt": 0.30, "key": "#ffd8a0", "key_amt": 0.16, "dir": [0.0, -1.0],
		"lamp": "#ffc070", "lamp_gain": 0.35, "lamp_fill": 0.4, "lamps": [[-999, 120, 150]]
	})
	dim.color = Color(0.02, 0.015, 0.02, 0.0)
	dim.position = Vector2(0, 110)
	dim.size = Vector2(480, 149)
	dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(dim)
	_hud()
	_sounds()
	bag.can = func() -> bool: return not _busy and not _moving and t > 0.2
	add_child(bag)
	_guest()


## 留给以后：第一次坐法务部直达商业城的车，会遇见大奥斯卡和律师（docs/奥斯卡总站.md「车厢里唯一的空座」）。
## 那段做的时候在这里挂上去：空座是 riders.free_seats()，坐下时看 seat，要拦住下车就把 _busy 设成 true。现在什么都不做。
func _guest() -> void:
	pass


func _sprite(name: String) -> Sprite2D:
	var s := Sprite2D.new()
	s.centered = false
	s.texture = FARE.art(name)
	add_child(s)
	return s


func _car() -> void:
	# 门板在车壁后面，往两边滑进墙里
	for i in 4:
		var leaf := _sprite("leaves")
		leaf.region_enabled = true
		leaf.region_rect = Rect2(i * 18, 0, 18, 95)
		leaves.append(leaf)
	_sprite("car_open")
	_sprite("glass_open")
	drops.draw.connect(_draw_drops)
	add_child(drops)
	light = _sprite("sweep")
	var paint := ShaderMaterial.new()
	paint.shader = SWEEP
	light.material = paint
	straps.position.y = 127
	straps.draw.connect(_draw_straps)
	add_child(straps)
	riders.setup(from, to)
	riders.way = outside.way
	add_child(riders)
	_doors()


func _doors() -> void:
	var w := roundf(16.0 * _open)
	for i in 4:
		var hole: float = [34.0, 328.0][i / 2]
		leaves[i].position = Vector2(hole + (18.0 + w if i % 2 == 1 else -w), 132)


func _hud() -> void:
	add_child(hud)
	for label: Label in [prompt, plate]:
		label.theme = UITheme.get_theme()
		label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		label.add_theme_stylebox_override("normal", UITheme.box(Color("#10191fea")))
		label.add_theme_color_override("font_color", Color("#ffe1a2"))
		label.mouse_filter = Control.MOUSE_FILTER_IGNORE
		label.modulate.a = 0.0
		hud.add_child(label)
	veil.size = Vector2(480, 270)
	veil.color = Color("#0d141b")
	veil.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud.add_child(veil)
	create_tween().tween_property(veil, "modulate:a", 0.0, 0.4)
	_words()


func _write(label: Label, words: String, y: float) -> void:
	if label.text == words:
		return
	label.text = words
	label.size = Vector2(ceilf(UITheme.font().get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x) + 20, 22)
	label.position = Vector2(roundf(240 - label.size.x * 0.5), y)


func _words() -> void:
	_write(plate, I18n.row_text(["Next stop: %s", "下一站  %s", "Prochain arrêt : %s"]) % FARE.stop_name(to), 12)


# ---------------------------------------------------------------- 声音

func _sounds() -> void:
	for pair: Array in [[rail, "rail"], [tube, "tube"], [voice, ""], [rain, ""]]:
		var p: AudioStreamPlayer = pair[0]
		p.bus = "SFX"
		add_child(p)
		if pair[1] != "":
			_loop(p, FARE.sound(pair[1]))
	voice.volume_db = -8.0
	if from == "law" or to == "law":
		_loop(rain, preload("res://audio/sfx/rain_loop.wav"))


func _loop(p: AudioStreamPlayer, clip: AudioStream) -> void:
	if clip == null:
		return
	if clip is AudioStreamWAV and clip.loop_mode == AudioStreamWAV.LOOP_DISABLED:
		clip = clip.duplicate()
		clip.loop_mode = AudioStreamWAV.LOOP_FORWARD
		clip.loop_begin = 0
		clip.loop_end = int(clip.get_length() * clip.mix_rate)
	p.stream = clip
	p.volume_db = -60.0
	p.play()


func _say(name: String) -> void:
	var clip: AudioStream = FARE.sound(name)
	if clip != null:
		voice.stream = clip
		voice.play()


func _once(at: float, name: String) -> void:
	if t >= at and not _said.has(name + str(at)):
		_said[name + str(at)] = true
		_say(name)


func _mix(delta: float) -> void:
	var air := 1.0 - veil.modulate.a
	var deep: float = outside.inside()
	for pair: Array in [
		[rail, outside.speed * 0.42 * (1.0 - deep * 0.45)],
		[tube, outside.speed * 0.5 * deep],
		[rain, outside.rain() * 0.16 * (1.0 - deep * 0.85)]
	]:
		var p: AudioStreamPlayer = pair[0]
		if p.playing:
			p.volume_db = linear_to_db(maxf(0.001, lerpf(db_to_linear(p.volume_db), pair[1] * air, 1.0 - exp(-delta * 7.0))))
			if p == rail:
				p.pitch_scale = 0.72 + 0.28 * outside.speed


func _exit_tree() -> void:
	for p: AudioStreamPlayer in [rail, tube, rain, voice]:
		p.stop()


# ---------------------------------------------------------------- 走时间

func _arrived() -> bool:
	return t >= outside.data.total + 0.75


func _process(delta: float) -> void:
	if DevWarp.visible:
		return
	var total: float = outside.data.total
	# 快进：按住空格，或者手指按住车顶以上的窗外。进站那几秒总是原速
	var hold := Input.is_key_pressed(KEY_SPACE) or (_finger.y < 112.0 and _held > 0.2)
	var want := RUSH if hold and t > 0.0 and t < total - outside.data.tb - 0.5 else 1.0
	rush = move_toward(rush, want, delta * 9.0)
	t += delta * rush
	if _finger != Vector2.INF:
		_held += delta
	outside.at(clampf(t, 0.0, total))
	outside.time = t
	if t < SHUT.y + 0.1:
		_open = 1.0 - smoothstep(SHUT.x, SHUT.y, t)
	elif t > total:
		_open = smoothstep(total + 0.2, total + 0.75, t)
	_doors()
	_once(SHUT.x, "doors")
	_once(total + 0.2, "doors")
	_once(total - 2.6, "chime")
	var lamps: Array = outside.lamps()
	(light.material as ShaderMaterial).set_shader_parameter("lamps", lamps[0])
	(light.material as ShaderMaterial).set_shader_parameter("tint", lamps[1])
	riders.pull = outside.pull()
	riders.step(delta * rush, outside.speed, lamps)
	straps.queue_redraw()
	drops.queue_redraw()
	_hero_light(lamps)
	var dark := 0.0
	for b: Array in BLINKS:
		var when: float = b[0] + outside.data.late / outside.data.speed      # 往左开晚一点进隧道，灯也晚一点闪
		if t >= when and t < when + b[1]:
			dark = b[2]
	dim.color.a = dark
	_walk(delta)
	_tell(delta)
	_mix(delta)


func _hero_light(lamps: Array) -> void:
	if hero._lamps.is_empty():
		return
	var best := Vector3(-999, 0, 0)
	for l: Vector3 in lamps[0]:
		if l.y > 0.0 and absf(l.x - hero.position.x) < absf(best.x - hero.position.x):
			best = l
	hero._lamps[0].at = Vector2(best.x, hero.position.y - 46.0)
	hero._lamps[0].r = 40.0 + 110.0 * best.y
	hero._lamps[0].col = lamps[1]


func _walk(delta: float) -> void:
	if seat >= 0.0 or _moving:
		# 坐下、起来：身子走一道小弧，触手松开，坐稳以后垂在椅子前面，跟着车晃
		sit = move_toward(sit, 1.0 if seat >= 0.0 else 0.0, delta / 0.42)
		var k := smoothstep(0.0, 1.0, sit)
		var spot := _stood.lerp(Vector2(_seat_x, SEAT_Y), k) - Vector2(0, sin(k * PI) * 9.0)
		if sit <= 0.0:
			_moving = false
			hero.follow(Vector2(spot.x, FLOOR_Y), 1, false)
			hero.puppet = false
			hero.vel = 0.0
			hero.dir = 0
		else:
			hero.follow(spot, 1, true, 0.0, FLOOR_Y)
			_moving = sit < 1.0
		return
	hero.dir = 0
	if _busy or bag.shown:
		return
	if t < SHUT.x - 0.05:                                         # 刚上车：自己往里走两步
		hero.dir = 1
		hero.fast = false
		return
	var right := Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT)
	var left := Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT)
	hero.dir = int(right) - int(left)
	hero.fast = Input.is_key_pressed(KEY_SHIFT)
	if hero.dir == 0 and _finger != Vector2.INF and _finger.y >= 112.0 and _held > 0.12 and absf(_finger.x - hero.position.x) > 16.0:
		hero.dir = signi(int(_finger.x - hero.position.x))


var _seat_x := 0.0


func _free_seat() -> float:
	for x: float in riders.free_seats():
		if absf(x - hero.position.x) <= 24.0:
			return x
	return -1.0


func _at_door() -> bool:
	return absf(hero.position.x - DOORS[0]) <= 30.0 or absf(hero.position.x - DOORS[1]) <= 30.0


func _act() -> void:
	if _busy or _moving or t < 0.0:
		return
	if seat >= 0.0:
		seat = -1.0
		_moving = true
		_stood = Vector2(_seat_x + 4.0, FLOOR_Y)
	elif _arrived() and _at_door():
		_get_off()
	elif _free_seat() >= 0.0:
		_stood = hero.position
		_seat_x = _free_seat()
		seat = _seat_x
		_moving = true


func _tell(delta: float) -> void:
	var words := ""
	if _busy or _moving or t < 0.2:
		pass
	elif _arrived():
		if seat >= 0.0:
			words = I18n.row_text(["E  Stand up", "E  起身", "E  Se lever"])
		elif _at_door():
			words = I18n.row_text(["E  %s", "E  下车  %s", "E  Descendre : %s"]) % FARE.stop_name(to)
		else:
			words = I18n.row_text(["← →  To the doors", "← →  走到门口", "← →  Vers les portes"])
	elif t < outside.data.total - outside.data.tb:
		if seat >= 0.0:
			words = I18n.row_text(["Hold Space  Skip ahead", "按住空格  快进", "Maintenir Espace  Avancer"])
		elif _free_seat() >= 0.0:
			words = I18n.row_text(["E  Sit", "E  坐下", "E  S’asseoir"])
		elif _told < 3.5:
			words = I18n.row_text(["Hold Space  Skip ahead", "按住空格  快进", "Maintenir Espace  Avancer"])
	# 坐下以后提示留三秒就收掉，窗外不该一直盖着字
	if words != prompt.text and words != "":
		_told = 0.0
	_told += delta
	if words != "":
		_write(prompt, words, 236)
	var show_it := words != "" and (_arrived() or seat < 0.0 or _told < 3.0)
	prompt.modulate.a = move_toward(prompt.modulate.a, 1.0 if show_it else 0.0, delta * 5.0)
	var next: bool = outside.past > outside.data.dark[1] - 60.0 and t < outside.data.total - 3.2
	plate.modulate.a = move_toward(plate.modulate.a, 1.0 if next else 0.0, delta * 3.0)


func _get_off() -> void:
	_busy = true
	hero.dir = 0
	var tween := create_tween()
	tween.tween_property(veil, "modulate:a", 1.0, 0.45)
	await tween.finished
	var tree := get_tree()
	var trial := bool(FARE.trip.get("trial", false))
	var kept: Dictionary = FARE.trip
	if trial:
		FARE.trip = {"trial_at": to}
		tree.reload_current_scene()
		return
	FARE.trip = {}
	tree.set_meta(&"oscar_by_train", true)
	if tree.change_scene_to_file(FARE.SCENES[to]) == OK:
		return
	tree.remove_meta(&"oscar_by_train")
	FARE.trip = kept
	veil.modulate.a = 0.0
	_busy = false


func _unhandled_input(event: InputEvent) -> void:
	if DevWarp.visible:
		return
	var key := event as InputEventKey
	if key != null:
		if key.pressed and not key.echo and key.keycode in [KEY_E, KEY_F, KEY_ENTER, KEY_Z]:
			_act()
			get_viewport().set_input_as_handled()
		return
	var tap := event as InputEventMouseButton
	if tap != null and tap.button_index == MOUSE_BUTTON_LEFT:
		if tap.pressed:
			_finger = tap.position
			_held = 0.0
			if prompt.modulate.a > 0.5 and prompt.get_rect().grow(4).has_point(tap.position):
				_finger = Vector2.INF
				_act()
			elif tap.position.y > 120.0 and absf(tap.position.x - hero.position.x) <= 24.0:
				_act()
		else:
			_finger = Vector2.INF
	elif event is InputEventMouseMotion and _finger != Vector2.INF:
		_finger = event.position


## 吊环：上头钉着，越往下被带得越远，起步往后甩，刹车往前甩。
func _draw_straps() -> void:
	for band: Array in [[0, 5, 0], [5, 4, 1], [9, 5, 2]]:
		var off := RIDERS.lean(band[2], riders.pull)
		straps.draw_texture_rect_region(RIDERS.STRAPS, Rect2(off, band[0], 480, band[1]), Rect2(480 * riders.frame(), band[0], 480, band[1]))


## 玻璃上的雨：一道道往后斜着淌，只画在窗框里。
func _draw_drops() -> void:
	var wet: float = outside.rain()
	if wet <= 0.05:
		return
	var n := 0
	for w: Array in outside.data.windows:
		var door: bool = w[1] - w[0] < 13
		if door and _open > 0.0:
			continue
		var box := Rect2(w[0], 142 if door else 139, w[1] - w[0], 34 if door else 28)
		for i in (2 if door else 6):
			n += 1
			if OUTSIDE.dice(n, 6.0) > wet:
				continue
			var y := fposmod(OUTSIDE.dice(n, 7.0) * 50.0 + t * (9.0 + 16.0 * OUTSIDE.dice(n, 8.0)), 50.0) - 8.0
			var lean := 0.15 + 1.1 * float(outside.speed) * outside.way
			var x := OUTSIDE.dice(n, 9.0) * (box.size.x + 26.0) - (0.0 if outside.way > 0 else 20.0) - y * lean
			var long := 3 + int(5.0 * OUTSIDE.dice(n, 10.0))
			for j in long:
				var p := Vector2(roundf(x - j * lean), roundf(y + j)) + box.position
				if box.has_point(p):
					drops.draw_rect(Rect2(p, Vector2.ONE), Color(0.72, 0.84, 0.79, 0.55 if j == long - 1 else 0.24))
