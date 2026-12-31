extends Node2D
## 星球最高法院里头，2026-12-30：候审长廊、法庭，两间在一个场景里，走小门换。图是 tools/oscar_court/rooms.py 拆的，位置都在 court.json 里。
## 这一步只有走、看、门、灯，和陆龟缩头：主角一站到木台后面他就缩回去，走远了再伸出来。打官司还没做。
## 正门出去回街上，留一个 oscar_from_court，街上照它让主角站在门口。直接打开这个场景也行，从正门进来。
const HERO := preload("res://planets/scripts/oscar_hero.gd")
const FRONT := preload("res://planets/scripts/oscar_court/front.gd")
const WET := preload("res://scripts/city_wet.gdshader")
const ART := "res://planets/art/oscar/court/"
const LAW := "res://planets/scenes/oscar_law.tscn"
const FROM := &"oscar_from_court"
const LATCH := preload("res://planets/art/oscar/metro/sfx/shut.wav")
const COIN := preload("res://planets/art/oscar/metro/sfx/coin.wav")
const ACT := [KEY_E, KEY_SPACE, KEY_Z, KEY_F, KEY_ENTER]
const HALL := 0
const COURT := 1
const DOORS := {"gate": "hall_gate", "small": "hall_door", "back": "court_door"}
const WORDS := {
	"gate": ["Outside", "出去", "Sortir"], "small": ["Courtroom", "法庭", "Salle d’audience"], "back": ["Waiting hall", "候审长廊", "Salle d’attente"],
	"on": ["Light on", "开灯", "Allumer"], "off": ["Light off", "关灯", "Éteindre"],
}
const METER := -32.0                   # 投币表在它那盏灯左边多远
const NIGHT := Color(0.66, 0.70, 0.72)  # 灯灭了，灯下的人暗多少
const GLOW := "#d8dcae"
## 陆龟那张图：0 到 3 伸着喘气，4 到 10 一格格缩进去，11 是缩着喘气
const IN_FIRST := 4
const IN_LAST := 10

var info: Dictionary
var part := HALL
var rooms: Array[Node2D] = [Node2D.new(), Node2D.new()]
var hero := HERO.new()
var cam := Camera2D.new()
var hud := CanvasLayer.new()
var label := KeyTag.new()
var veil := ColorRect.new()
var fx := AudioStreamPlayer.new()
var air := AudioStreamPlayer.new()
var pocket := preload("res://planets/scripts/oscar_bag.gd").new()
var doors := {}                        # 名字 → 门扇那张图
var lamps: Array[Dictionary] = []      # {x, base 平时亮不亮, on, k 亮几成, pic}
var folk: Array[Sprite2D] = []
var moods: Array[Dictionary] = []
var judge: Sprite2D
var clerks: Sprite2D                   # 奥斯卡的律师团最前一排，吸气时高一行
var stacks: Array[Sprite2D] = []       # 最前面的卷宗，比走道快一点
var wets: Array[ColorRect] = []
var busy := true
var focus := ""
var led := Vector2.ZERO
var clock := 0.0
var tuck := 0.0                        # 陆龟缩到第几格
var tucked := false
var stare := 0.0
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	if not GameSettings.loaded:
		GameSettings.load_and_apply()
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--lang="):
			I18n.lang = I18n.match_locale(arg.trim_prefix("--lang="))
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_rng.seed = 23
	var read: Variant = JSON.parse_string(FileAccess.get_file_as_string(ART + "court.json"))
	info = read if read is Dictionary else {}
	var menu := preload("res://planets/scripts/planet_pause.gd").new()
	menu.escape_reserved = func() -> bool: return busy
	menu.language_changed.connect(func(_code: String) -> void: _prompt())
	add_child(menu)
	_build()
	hero.z_index = 1
	hero.facing = -1
	hero.solid_fn = func(p: Vector2) -> bool: return p.y >= _floor(p.x)
	hero.position = Vector2(_door_x("gate"), _floor(0.0) - 1.0)
	add_child(hero)
	add_child(cam)
	cam.make_current()
	add_child(hud)
	label.hide()
	hud.add_child(label)
	veil.size = Vector2(480, 270)
	veil.color = Color("#0d141b")
	veil.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud.add_child(veil)
	fx.bus = "SFX"
	fx.volume_db = -9.0
	add_child(fx)
	_air()
	pocket.can = func() -> bool: return not busy
	add_child(pocket)
	_come_in("gate")


# ---------------------------------------------------------------- 搭

static func art(name: String) -> Texture2D:
	var path := ART + name + ".png"
	if ResourceLoader.exists(path):
		return load(path)
	return ImageTexture.create_from_image(Image.load_from_file(ProjectSettings.globalize_path(path)))      # 还没导入过的新图


func _pic(name: String, on: Node2D, z: int, at := Vector2.INF) -> Sprite2D:
	var one: Dictionary = info[name]
	var s := Sprite2D.new()
	s.name = name
	s.centered = false
	s.texture = art(name)
	s.z_index = z
	s.position = at if at != Vector2.INF else Vector2(one.at[0], one.at[1]) if one.has("at") else Vector2.ZERO
	if one.has("cell"):
		s.hframes = s.texture.get_width() / int(one.cell[0])
	on.add_child(s)
	return s


func _build() -> void:
	for one: Node2D in rooms:
		add_child(one)
	for id: String in DOORS:
		doors[id] = _pic(DOORS[id], rooms[COURT if id == "back" else HALL], -12)
	_pic("hall", rooms[HALL], -10)
	_pic("court", rooms[COURT], -10)
	for i in 4:
		var one: Dictionary = info["hall_lamp_%d" % i]
		var s := _pic("hall_lamp_%d" % i, rooms[HALL], -9)
		var how := CanvasItemMaterial.new()                         # 平时亮着的存的是「灭掉少多少」，平时灭着的存的是「点亮多多少」
		how.blend_mode = CanvasItemMaterial.BLEND_MODE_SUB if one.on else CanvasItemMaterial.BLEND_MODE_ADD
		s.material = how
		lamps.append({"x": float(one.x), "base": bool(one.on), "on": bool(one.on), "k": 1.0 if one.on else 0.0, "pic": s})
	_pic("hall_files", rooms[HALL], -3)
	judge = _pic("court_judge", rooms[COURT], -8)
	clerks = _pic("court_defence", rooms[COURT], -8)
	for part_: int in [HALL, COURT]:
		for name_: String in info[["hall_folk", "court_folk"][part_]]:
			var s := _pic(name_, rooms[part_], -2)
			s.set_meta("lamp", int(info[name_].lamp))
			folk.append(s)
			moods.append(FRONT.mood(_rng, 0.62 if name_.ends_with("sleeper") else 0.42))
	_pic("court_rail", rooms[COURT], -1)
	_pic("court_dock", rooms[COURT], 2)
	for spot: Array in [[HALL, 330.0], [HALL, 1010.0], [COURT, 560.0]]:
		var s := _pic("near", rooms[spot[0]], 12, Vector2(spot[1], 214))
		s.set_meta("x", spot[1])
		stacks.append(s)
	var pit: Array = info.court.pit
	_wet(rooms[HALL], 0.0, info.hall.wide, info.hall.floor)
	_wet(rooms[COURT], 0.0, pit[0] - 2.0, info.court.floor)
	_wet(rooms[COURT], pit[0], pit[1], pit[2] + 2.0)
	_wet(rooms[COURT], pit[1] + 2.0, info.court.wide, info.court.floor)
	_show_lamps()


## 地面照出人和灯。和街上同一面镜子，淡得多；镜轴是那一段地面的上沿。
func _wet(on: Node2D, a: float, b: float, top: float) -> void:
	var r := ColorRect.new()
	r.position = Vector2(a, top + 2.0)
	r.size = Vector2(b - a, 270.0 - top - 2.0)
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	r.z_index = 5
	var m := ShaderMaterial.new()
	m.shader = WET
	for pair: Array in [["ground", top - 1.0], ["refl_near", 0.26], ["refl_far", 0.06], ["floor_keep", 0.80], ["ripple", 1.0], ["streak", 0.0]]:
		m.set_shader_parameter(pair[0], pair[1])
	r.material = m
	on.add_child(r)
	wets.append(r)


func _air() -> void:
	air.bus = "SFX"
	add_child(air)
	var clip := preload("res://audio/sfx/rain_loop.wav").duplicate() as AudioStreamWAV      # 雨隔着墙，很小声
	if clip.loop_mode == AudioStreamWAV.LOOP_DISABLED:
		clip.loop_mode = AudioStreamWAV.LOOP_FORWARD
		clip.loop_begin = 0
		clip.loop_end = int(clip.get_length() * clip.mix_rate)
	air.stream = clip
	air.volume_db = -60.0
	air.play()


func _exit_tree() -> void:
	air.stop()
	fx.stop()


# ---------------------------------------------------------------- 尺寸

func _wide() -> float:
	return float(info[["hall", "court"][part]].wide)


## 脚下第一格实地。法庭当中有个浅坑，木台站在坑里。
func _floor(x: float) -> float:
	if part == HALL:
		return float(info.hall.floor)
	var pit: Array = info.court.pit
	return float(pit[2]) if x >= pit[0] and x < pit[1] else float(info.court.floor)


func _door_x(id: String) -> float:
	return float(info.where[{"gate": "gate", "small": "small", "back": "court_door"}[id]])


# ---------------------------------------------------------------- 走时间

func _process(dt: float) -> void:
	if DevWarp.visible:
		return
	clock += dt
	var x := hero.position.x
	cam.position = Vector2(lerpf(cam.position.x, _aim(), 1.0 - exp(-4.0 * dt)), 135)
	_follow_cam()
	for i in folk.size():
		if folk[i].is_visible_in_tree():
			FRONT.stir(folk[i], moods[i], _rng, dt)
	_judging(dt, x)
	air.volume_db = lerpf(air.volume_db, linear_to_db(maxf(0.001, (0.05 if part == HALL else 0.018) * (1.0 - veil.modulate.a))), 1.0 - exp(-dt * 3.0))
	if hero.puppet:
		_tidy(dt)
	if busy or pocket.shown:
		if not hero.puppet and is_nan(_walk_to):
			hero.dir = 0
			hero.vel = 0.0
		elif not is_nan(_walk_to):
			hero.dir = signi(int(_walk_to - x))
		return
	var left := Input.is_action_pressed("ui_left") or Input.is_key_pressed(KEY_A)
	var right := Input.is_action_pressed("ui_right") or Input.is_key_pressed(KEY_D)
	hero.dir = int(right) - int(left)
	hero.fast = Input.is_key_pressed(KEY_SHIFT)
	_prompt()


func _aim() -> float:
	return clampf(hero.position.x + hero.facing * 36.0, 240.0, _wide() - 240.0)


func _follow_cam() -> void:
	var edge := cam.position.x - 240.0
	for s: Sprite2D in stacks:
		s.position.x = roundf(float(s.get_meta("x")) - edge * 0.35)
	for r: ColorRect in wets:
		(r.material as ShaderMaterial).set_shader_parameter("cam_left", edge)


## 陆龟：有人站到木台后面，他看两眼，缩回去；走远了再慢慢伸出来。
func _judging(dt: float, x: float) -> void:
	if part != COURT:
		return
	clerks.visible = fmod(clock, 3.0) > 1.5
	var off := absf(x - float(info.court.dock))
	stare = stare + dt if off < 34.0 and not busy else 0.0
	if stare > 0.7:
		tucked = true
	elif off > 96.0:
		tucked = false
	var full := float(IN_LAST - IN_FIRST + 1)
	tuck = move_toward(tuck, full if tucked else 0.0, dt / (0.10 if tucked else 0.19))
	if tuck <= 0.0:
		judge.frame = int(clock / 0.7) % 4
	elif tuck >= full:
		judge.frame = IN_LAST + int(clock / 1.1) % 2
	else:
		judge.frame = IN_FIRST + clampi(int(tuck), 0, IN_LAST - IN_FIRST)


# ---------------------------------------------------------------- 灯

func _show_lamps() -> void:
	for l: Dictionary in lamps:
		(l.pic as Sprite2D).modulate.a = 1.0 - l.k if l.base else l.k
		(l.pic as Sprite2D).visible = (l.pic as Sprite2D).modulate.a > 0.0
	for s: Sprite2D in folk:
		var i := int(s.get_meta("lamp"))
		if i >= 0 and part == HALL:
			s.modulate = NIGHT.lerp(Color.WHITE, lamps[i].k) if lamps[i].base else Color.WHITE.lerp(Color(1.4, 1.4, 1.3), lamps[i].k)


## 主角身上的光：走进走出慢慢变，hero.gd 管。灯灭了就把那一盏的圈收掉。
func _light_hero() -> void:
	var list: Array = []
	if part == HALL:
		for l: Dictionary in lamps:
			list.append([l.x, 158, 80])
		list.append([848, 158, 78])
		list.append([_door_x("small"), 150, 46])
	else:
		list = [[info.court.dock, 164, 84], [_door_x("back"), 158, 70]]
	hero.set_light({"amb": "#66736f", "amb_amt": 0.85, "key": "#c8d4d0", "key_amt": 0, "dir": [0, -1], "band": 2, "shade": 0, "lamp": GLOW, "lamp_fill": 0.5, "lamps": list})
	_lit()


func _lit() -> void:
	if part == HALL:
		for i in lamps.size():
			hero._lamps[i].r = 80.0 if lamps[i].on else 1.0


## 拨一下投币表：先闪两下再亮，灭是一下子。
func _switch(i: int) -> void:
	var l := lamps[i]
	l.on = not l.on
	_sound(COIN)
	_lit()
	if l.has("tween") and l.tween.is_valid():
		l.tween.kill()
	var t := create_tween()
	l.tween = t
	var way: Array = [[0.75, 0.05], [0.2, 0.09], [0.6, 0.05], [0.4, 0.06], [1.0, 0.12]] if l.on else [[0.3, 0.05], [0.0, 0.14]]
	var from: float = l.k
	for stop: Array in way:
		t.tween_method(_burn.bind(i), from, float(stop[0]), float(stop[1]))
		from = stop[0]
	_prompt()


func _burn(k: float, i: int) -> void:
	lamps[i].k = k
	_show_lamps()


# ---------------------------------------------------------------- 提示和输入

func _spots() -> Array:
	if part == COURT:
		return [["back", _door_x("back"), 30.0]]
	var out: Array = [["gate", _door_x("gate"), 32.0], ["small", _door_x("small"), 30.0]]
	for i in lamps.size():
		out.append(["lamp%d" % i, lamps[i].x + METER, 30.0])
	return out


func _prompt() -> void:
	focus = ""
	var at := 0.0
	var best := INF
	if not busy:
		for one: Array in _spots():
			var off := absf(hero.position.x - float(one[1]))
			if off <= one[2] and off < best:
				best = off
				focus = one[0]
				at = one[1]
	label.visible = focus != "" and not DevWarp.visible and not pocket.shown
	if focus == "":
		return
	var key := focus
	if key.begins_with("lamp"):
		key = "off" if lamps[int(key.right(1))].on else "on"
	label.text = "E  " + I18n.row_text(WORDS[key])
	label.under(at - cam.position.x + 240.0, _floor(at))


func _unhandled_input(event: InputEvent) -> void:
	if busy or DevWarp.visible or pocket.shown:
		return
	var spot := focus
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		if not (label.visible and label.get_rect().has_point(event.position)):
			var at: Vector2 = event.position + cam.position - Vector2(240, 135)
			var box := Rect2(-28, 110, 56, 118)
			if spot.begins_with("lamp"):
				box = Rect2(-12, 116, 24, 40)
			for one: Array in _spots():
				if one[0] == spot:
					box.position.x += one[1]
			if spot == "" or not box.has_point(at):
				return
	elif not (event is InputEventKey and event.pressed and not event.echo and event.keycode in ACT):
		return
	if spot == "":
		return
	get_viewport().set_input_as_handled()
	_act(spot)


func _act(spot: String) -> void:
	if spot.begins_with("lamp"):
		_switch(int(spot.right(1)))
	else:
		_go_through(spot)


func _sound(clip: AudioStream) -> void:
	fx.stream = clip
	fx.play()


# ---------------------------------------------------------------- 门

var _walk_to := NAN


func _walk(x: float) -> void:
	_walk_to = x
	hero.fast = false
	var last := hero.position.x
	while absf(hero.position.x - x) > 1.5 and (hero.position.x - x) * (last - x) > 0.0:
		last = hero.position.x
		await get_tree().process_frame
	_walk_to = NAN
	hero.dir = 0
	hero.vel = 0.0


func _swing(id: String, open: bool) -> void:
	_sound(LATCH)
	for f: int in ([1, 2, 3, 4] if open else [3, 2, 1, 0]):
		await get_tree().create_timer(0.075).timeout
		doors[id].frame = f


## 走到门正中，门开，触手收拢，排到墙后面，人走进暗处。
func _go_through(id: String) -> void:
	busy = true
	label.hide()
	await _walk(_door_x(id))
	await _swing(id, true)
	await _hold()
	var t := create_tween()
	t.tween_property(hero, "modulate:a", 0.0, 0.32)
	t.parallel().tween_property(veil, "modulate:a", 1.0, 0.38).set_delay(0.1)
	await t.finished
	if id == "gate":
		get_tree().set_meta(FROM, true)
		if get_tree().change_scene_to_file(LAW) == OK:
			return
		get_tree().remove_meta(FROM)
		_come_in("gate")
		return
	doors[id].frame = 0
	_come_in("back" if id == "small" else "small")


## 从这扇门里出来：门开着，人从里头走到屋里，门在身后合上。
func _come_in(id: String) -> void:
	busy = true
	part = COURT if id == "back" else HALL
	for i in 2:
		rooms[i].visible = i == part
	var x := _door_x(id)
	hero.bounds = Vector2(26, _wide() - 22)
	led = Vector2(x, _floor(x) - 1.0)
	hero.facing = 1 if id == "small" else -1
	hero.puppet = false
	hero.lead = Callable()
	hero.position = led
	hero.place(led)
	_light_hero()
	_show_lamps()
	tuck = 0.0
	tucked = false
	hero.modulate.a = 0.0
	hero.z_index = -11
	hero.puppet = true
	hero.lead = _led
	cam.position = Vector2(_aim(), 135)
	_follow_cam()
	doors[id].frame = 4
	for i in 2:
		await get_tree().process_frame
	await _hold()
	var t := create_tween()
	t.tween_property(veil, "modulate:a", 0.0, 0.34)
	t.parallel().tween_property(hero, "modulate:a", 1.0, 0.3)
	await t.finished
	hero.z_index = 1
	hero.lead = Callable()
	hero.puppet = false
	hero.dir = 0
	hero.vel = 0.0
	await _swing(id, false)
	busy = false
	_prompt()


func _led() -> Array:
	return [led, hero.facing, false, 0.0, NAN]


## 门洞比张开的触手窄：先把六条收到身子底下，再排到墙后面。写法和街上（oscar_law.gd）一样。
func _hold() -> void:
	led = Vector2(hero.position.x, _floor(hero.position.x) - 1.0)
	hero.puppet = true
	hero.lead = _led
	for half in 2:
		for i in hero.legs.size():
			if i % 2 == half:
				_plant(hero.legs[i])
		await get_tree().create_timer(0.1).timeout
	for i in 45:
		var all := true
		for leg: Hero.Leg in hero.legs:
			if leg.st != Hero.GRIP or absf(leg.tip.x - led.x) > 17.0:
				all = false
		if all:
			break
		await get_tree().process_frame
	hero.z_index = -11


func _tidy(dt: float) -> void:
	for leg: Hero.Leg in hero.legs:
		var root := hero.position.x + leg.root.x * hero.facing
		if leg.st == Hero.GRIP:
			if absf(leg.tip.x - root) > 12.0:
				_plant(leg)
			continue
		if leg.st == Hero.GROPE or absf(leg.goal.x - root) > 24.0:
			_plant(leg)
		leg.from.x = move_toward(leg.from.x, clampf(leg.from.x, root - 14.0, root + 14.0), 240.0 * dt)


func _plant(leg: Hero.Leg) -> void:
	var root := hero.position.x + leg.root.x * hero.facing
	var way := signf(leg.root.x * hero.facing + 0.1)
	var x := root + way * (leg.want * 0.12 + 1.0)
	leg.from = leg.tip
	leg.goal = Vector2(x, _floor(x) - 1.0)
	leg.probe = leg.goal + Vector2(-way * 3.0, -1.0)
	leg.t = 0.0
	leg.dur = 0.18
	leg.st = Hero.REACH
