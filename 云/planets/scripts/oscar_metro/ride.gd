extends Node2D
## 奥斯卡星地铁的车厢，2026-12-29；2026-12-30 车厢里重画（docs/奥斯卡地铁/车厢重画/说明.md），流程没动。
## 作者：「然后呢，你就可以进入车站的车厢，然后呢，窗外过一些动画，然后呢，你就到了下一站，就有点像空洞骑士的鹿角站」
## 上车 → 关门 → 离站 → 隧道 → 天色变过去 → 进站 → 开门，走到右边那扇门口按 E 下车。相邻两站 32 秒，隔一站 42 秒，一路越开越快再慢下来；按住空格快进到进站。
## 车厢宽 720，镜头跟着主角在 0 到 240 之间走。停在 240 时窗外和站台开场那一屏一格不差，门正好在下车的地方。
## 车厢里的图是数据，灯在 car.gdshaderinc 里现打；装箱用 tools/oscar_car/bake.py，位置在 car.json。
## 从哪到哪读 fare.gd 的 trip。直接打开这个场景时没有 trip，就进试坐的小站台（trial.gd），买票上车一整套都能走。
const FARE := preload("res://planets/scripts/oscar_metro/fare.gd")
const HERO := preload("res://planets/scripts/oscar_hero.gd")
const ROBE := preload("res://planets/scripts/oscar_robe.gd")
const BAG := preload("res://planets/scripts/oscar_bag.gd")
const OUTSIDE := preload("res://planets/scripts/oscar_metro/outside.gd")
const RIDERS := preload("res://planets/scripts/oscar_metro/riders.gd")
const PAINT := preload("res://planets/scripts/oscar_metro/car.gdshader")
const MIRROR := preload("res://planets/scripts/oscar_metro/mirror.gdshader")
const GLINT := preload("res://planets/scripts/oscar_metro/glint.gdshader")
const SHINE := preload("res://planets/scripts/oscar_metro/shine.gdshader")
const CAR := "res://planets/art/oscar/metro/car/car.json"
const FLOOR_Y := 228.0
const DOOR := 552.0                  # 只开右边这扇。左边那扇上头是线路灯条
const HOLE := Rect2(525, 82, 54, 146)
const SPOTS := [84.0, 263.0, 390.0, 637.0]      # 四扇窗的中线
const FAR := 240.0                   # 镜头最右
const NEAR := 1.35                   # 近景比车厢快多少，镜头在 130 时和定调图一样
const SEAT_Y := 210.0                # 坐下时脚底该在的高度：大衣下摆刚好搭在椅面上，触手垂下来
const START := -1.35                 # 门还开着
const SHUT := Vector2(-0.70, -0.15)
const RUSH := 4.0
const LIT := Color8(249, 224, 160)   # 牌子上的字、线路灯条上亮着的灯

var from := ""
var to := ""
var t := START
var outside := OUTSIDE.new()
var riders := RIDERS.new()
var hero := HERO.new()
var bag := BAG.new()
var car := {}
var cam := FAR
var eye := Camera2D.new()
var gate := Control.new()            # 门洞：门扇滑出去的部分不画
var leaves: Array[Sprite2D] = []
var straps := Node2D.new()
var pane := Node2D.new()
var ghost := Node2D.new()
var self_ghost := Sprite2D.new()
var drops := Node2D.new()
var beads: Sprite2D
var board := Node2D.new()
var shadow := Node2D.new()
var shine := ColorRect.new()
var drip := Node2D.new()
var near: Sprite2D
var veil := ColorRect.new()
var hud := CanvasLayer.new()
var prompt := Label.new()
var rail := AudioStreamPlayer.new()
var tube := AudioStreamPlayer.new()
var hum := AudioStreamPlayer.new()    # 快起来才听见的第二层轮轨声
var wind := AudioStreamPlayer.new()
var rain := AudioStreamPlayer.new()
var voice := AudioStreamPlayer.new()
var rush := 1.0
var power := 1.0                     # 棚顶灯的电压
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
var _paint: ShaderMaterial           # 车厢、门、拉环
var _paint_folk: ShaderMaterial
var _paint_near: ShaderMaterial
var _paint_ghost: ShaderMaterial
var _paint_glint: ShaderMaterial
var _paint_shine: ShaderMaterial
var _straps: Texture2D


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
	car = JSON.parse_string(FileAccess.get_file_as_string(CAR))
	eye.anchor_mode = Camera2D.ANCHOR_MODE_FIXED_TOP_LEFT
	add_child(eye)
	add_child(outside)
	outside.setup(from, to)
	_materials()
	_glass()
	_car()
	hero.bounds = Vector2(44, 676)
	hero.solid_fn = func(p: Vector2) -> bool: return p.y >= FLOOR_Y
	hero.position = Vector2(DOOR, FLOOR_Y)
	hero.facing = -1
	add_child(hero)
	hero.set_light({
		"amb": "#b08e66", "amb_amt": 0.34, "key": "#ffd8a0", "key_amt": 0.12, "dir": [0.0, -1.0],
		"lamp": "#ffc070", "lamp_gain": 0.35, "lamp_fill": 0.4, "lamps": []
	})
	for l: Array in car.lamps:                                     # 棚顶亮着的几盏，最后一格留给车外最近的灯
		if l[1] > 0.0:
			hero._lamps.append({"at": Vector2(l[0], 104), "r": 150.0 * l[1], "col": Color("#ffc070")})
	hero._lamps.append({"at": Vector2(-999, 0), "r": 1.0, "col": Color.WHITE})
	_front()
	_hud()
	_sounds()
	bag.can = func() -> bool: return not _busy and not _moving and t > 0.2
	add_child(bag)
	_look(0.0)
	_guest()


## 留给以后：第一次坐法务部直达商业城的车，会遇见大奥斯卡和律师（docs/奥斯卡总站.md「车厢里唯一的空座」）。
## 那段做的时候在这里挂上去：空座是 riders.free_seats()（靠窗那张长椅），坐下时看 seat，要拦住下车就把 _busy 设成 true。现在什么都不做。
func _guest() -> void:
	pass


func _sprite(name: String, paint: Material = null, y := 0.0, on: Node = self) -> Sprite2D:
	var s := Sprite2D.new()
	s.centered = false
	s.texture = FARE.art("car/" + name)
	s.material = paint
	s.position.y = y
	if paint == _paint or paint == _paint_near:                    # 数据图上下两半，画的是上半
		s.region_enabled = true
		s.region_rect = Rect2(0, 0, s.texture.get_width(), s.texture.get_height() / 2.0)
	on.add_child(s)
	return s


func _node(node: Node2D, draw: Callable, paint: Material = null) -> void:
	node.draw.connect(draw)
	node.material = paint
	add_child(node)


func _shader(shader: Shader) -> ShaderMaterial:
	var paint := ShaderMaterial.new()
	paint.shader = shader
	if shader == PAINT or shader == MIRROR:
		paint.set_shader_parameter("ramps", FARE.art("car/lut"))
	return paint


func _materials() -> void:
	_paint = _shader(PAINT)
	_paint.set_shader_parameter("ground", true)
	_paint_folk = _shader(PAINT)
	_paint_near = _shader(PAINT)
	_paint_near.set_shader_parameter("gain", 0.8)
	_paint_ghost = _shader(MIRROR)
	_paint_glint = _shader(GLINT)
	_paint_shine = _shader(SHINE)
	var bulbs := PackedVector2Array()
	for l: Array in car.lamps:
		if l[1] > 0.0:
			bulbs.append(Vector2(l[0], l[1]))
	_paint_shine.set_shader_parameter("bulbs", bulbs)
	if from == "law" or to == "law":                               # 湿伞底下、律师脚边的水
		_paint_shine.set_shader_parameter("pools", PackedVector3Array([Vector3(car.drip[0], 17, 9), Vector3(62, 15, 8), Vector3(600, 12, 14)]))


## 窗玻璃：压暗一点、映出车里、挂着雨。都画在车厢后面，从窗洞里看见。
func _glass() -> void:
	_node(pane, _draw_pane)
	_sprite("mirror_bars", _paint_glint, 56)
	riders.setup(from, to, car)
	riders.way = outside.way
	_node(ghost, _draw_ghost, _paint_ghost)
	ghost.position = Vector2(19, -13)
	self_ghost.centered = false
	self_ghost.material = _paint_glint
	add_child(self_ghost)
	_sprite("mirror_lamps", _paint_glint, 56)
	beads = _sprite("beads", null, 56)
	_node(drops, _draw_drops)


func _car() -> void:
	# 门扇在车壁后面，往两边滑进墙里
	gate.position = HOLE.position
	gate.size = HOLE.size
	gate.clip_contents = true
	gate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(gate)
	for i in 2:
		var leaf := _sprite("leaf", _paint, 0.0, gate)
		leaf.region_rect = Rect2(i * 27, 0, 27, HOLE.size.y)
		leaves.append(leaf)
	_sprite("body", _paint)
	_node(board, _draw_board)
	riders.material = _paint_folk
	add_child(riders)
	_doors()


## 主角前面的东西：拉环、地上的影子和反光、水滴、近景。
func _front() -> void:
	_straps = FARE.art("car/straps")
	_node(straps, _draw_straps, _paint_folk)
	_node(shadow, _draw_shadow)
	shine.position.y = 231
	shine.size = Vector2(480, 39)
	shine.material = _paint_shine
	shine.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(shine)
	_node(drip, _draw_drip)
	near = _sprite("near_law" if riders.lawyers else "near_zoo", _paint_near)


func _slide() -> float:
	return roundf(24.0 * _open)


func _doors() -> void:
	leaves[0].position.x = -_slide()
	leaves[1].position.x = 27.0 + _slide()


## 镜头平滑地跟着主角，窗外、近景照自己的倍率挪。
func _look(delta: float) -> void:
	var want := clampf(hero.position.x - 240.0, 0.0, FAR)
	cam = want if delta <= 0.0 or absf(want - cam) < 0.3 else lerpf(cam, want, 1.0 - exp(-delta * 5.0))
	var x := roundf(cam)
	eye.position.x = x
	eye.force_update_scroll()
	outside.position.x = x
	outside.look = x - FAR
	shine.position.x = x
	near.position.x = x - roundf((x - 130.0) * NEAR)
	_paint_shine.set_shader_parameter("cam", x)


func _hud() -> void:
	add_child(hud)
	for label: Label in [prompt]:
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


func _write(label: Label, words: String, y: float) -> void:
	if label.text == words:
		return
	label.text = words
	label.size = Vector2(ceilf(UITheme.font().get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x) + 20, 22)
	label.position = Vector2(roundf(240 - label.size.x * 0.5), y)


# ---------------------------------------------------------------- 声音

func _sounds() -> void:
	for pair: Array in [[rail, "rail"], [hum, "rail"], [tube, "tube"], [voice, ""], [rain, ""], [wind, ""]]:
		var p: AudioStreamPlayer = pair[0]
		p.bus = "SFX"
		add_child(p)
		if pair[1] != "":
			_loop(p, FARE.sound(pair[1]))
	voice.volume_db = -8.0
	_loop(wind, preload("res://planets/audio/sfx/amb_wind.wav"))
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
	# 轮轨声两层：慢的一层从停到半速，快的一层从三成速度接上来，中间一段两层叠着，换过去听不出接头
	var go: float = outside.speed
	var low := smoothstep(0.0, 0.08, go) * (1.0 - 0.75 * smoothstep(0.35, 0.8, go))
	var high := smoothstep(0.25, 0.75, go)
	rail.pitch_scale = 0.6 + 0.9 * minf(go, 0.7)
	hum.pitch_scale = 1.05 + 0.85 * go
	tube.pitch_scale = 0.8 + 0.45 * go
	wind.pitch_scale = 0.9 + 0.5 * go
	for pair: Array in [
		[rail, low * 0.42 * (1.0 - deep * 0.35)],
		[hum, high * 0.30 * (1.0 - deep * 0.25)],
		[tube, smoothstep(0.0, 0.5, go) * 0.5 * deep],
		[wind, smoothstep(0.35, 1.0, go) * 0.30 * (1.0 - deep * 0.4)],
		[rain, outside.rain() * 0.16 * (1.0 - deep * 0.85)]
	]:
		var p: AudioStreamPlayer = pair[0]
		if p.playing:
			p.volume_db = linear_to_db(maxf(0.001, lerpf(db_to_linear(p.volume_db), pair[1] * air, 1.0 - exp(-delta * 7.0))))


func _exit_tree() -> void:
	for p: AudioStreamPlayer in [rail, hum, tube, wind, rain, voice]:
		p.stop()


# ---------------------------------------------------------------- 走时间

func _arrived() -> bool:
	return t >= outside.data.total + 0.75


func _process(delta: float) -> void:
	if DevWarp.visible:
		return
	var total: float = outside.data.total
	# 快进：按住空格，或者手指按住上半边。进站那几秒总是原速
	var hold := Input.is_key_pressed(KEY_SPACE) or (_finger.y < 112.0 and _held > 0.2)
	var want := RUSH if hold and t > 0.0 and t < total - outside.data.calm else 1.0
	rush = move_toward(rush, want, delta * 9.0)
	t += delta * rush
	if _finger != Vector2.INF:
		_held += delta
	if t < SHUT.y + 0.1:
		_open = 1.0 - smoothstep(SHUT.x, SHUT.y, t)
	elif t > total:
		_open = smoothstep(total + 0.2, total + 0.75, t)
	_doors()
	_once(SHUT.x, "doors")
	_once(total + 0.2, "doors")
	_once(total - 2.6, "chime")
	power = 1.0
	for b: Array in outside.data.blinks:                             # 刚进隧道灯闪两下：[第几秒, 多久, 暗多少]
		if t >= b[0] and t < b[0] + b[1]:
			power = 1.0 - b[2]
	_walk(delta)
	_look(delta)
	outside.rush = rush
	outside.at(clampf(t, 0.0, total))                              # 先定镜头再画窗外，两边才在同一格
	outside.time = t
	riders.pull = outside.pull()
	riders.shake = outside.shake()
	riders.step(delta * rush, outside.speed)
	_glow()
	for node: Node2D in [straps, drops, pane, ghost, board, shadow, drip]:
		node.queue_redraw()
	_tell(delta)
	_mix(delta)


## 灯：车外的跟着窗外走，棚顶的一直在。车厢、人、玻璃、主角都从这里拿。
func _glow() -> void:
	var spots := []                                                 # 车外太快时，灯改从每扇窗稳稳照进来
	for x: float in SPOTS:
		spots.append(x - roundf(cam))
	var lamps: Array = outside.lamps(spots)
	var out := PackedVector3Array()
	var best := Vector3(-999, 0, 0)
	for l: Vector3 in lamps[0]:
		var one := Vector3(l.x + roundf(cam), l.y * (1.0 if l.z > 16.5 else 1.7), l.z)
		out.append(one)
		if l.y > 0.0 and absf(one.x - hero.position.x) < absf(best.x - hero.position.x):
			best = one
	for paint: ShaderMaterial in [_paint, _paint_folk, _paint_near, _paint_ghost]:
		paint.set_shader_parameter("lamps", out)
		paint.set_shader_parameter("power", power)
	var dark: float = outside.gloom()
	_dark = dark
	_paint_ghost.set_shader_parameter("strength", 0.15 + 0.40 * dark)
	_paint_glint.set_shader_parameter("strength", 0.15 + 0.40 * dark)
	_paint_glint.set_shader_parameter("power", power)
	_paint_shine.set_shader_parameter("power", power)
	beads.modulate.a = clampf(outside.rain(), 0.0, 1.0)
	# 主角映在玻璃里的后脑勺，往右错开、高一点，和别人一样
	var back := "car/robe_back" if ROBE.worn else "car/hero_back"
	if self_ghost.get_meta(&"name", "") != back:
		self_ghost.set_meta(&"name", back)
		self_ghost.texture = FARE.art(back)
	self_ghost.flip_h = hero.facing < 0
	self_ghost.position = hero.position + Vector2(25.0 - (38.0 if hero.facing < 0 else 41.0), -83.0)
	var last: Dictionary = hero._lamps[-1]
	last.at = Vector2(best.x, hero.position.y - 46.0)
	last.r = 40.0 + 110.0 * minf(best.y, 1.0)
	last.col = lamps[1]


var _dark := 0.0


func _walk(delta: float) -> void:
	if seat >= 0.0 or _moving:
		# 坐下、起来：身子走一道小弧，触手松开，坐稳以后垂在椅子前面，跟着车晃
		sit = move_toward(sit, 1.0 if seat >= 0.0 else 0.0, delta / 0.42)
		var k := smoothstep(0.0, 1.0, sit)
		var spot := _stood.lerp(Vector2(_seat_x, SEAT_Y), k) - Vector2(0, sin(k * PI) * 9.0)
		if sit <= 0.0:
			_moving = false
			hero.follow(Vector2(spot.x, FLOOR_Y), hero.facing, false)
			hero.puppet = false
			hero.vel = 0.0
			hero.dir = 0
		else:
			hero.follow(spot, hero.facing, true, 0.0, FLOOR_Y)
			_moving = sit < 1.0
		return
	hero.dir = 0
	if _busy or bag.shown:
		return
	if t < SHUT.x - 0.05:                                         # 刚上车：自己往里走两步
		hero.dir = -1
		hero.fast = false
		return
	var right := Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT)
	var left := Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT)
	hero.dir = int(right) - int(left)
	hero.fast = Input.is_key_pressed(KEY_SHIFT)
	if hero.dir == 0 and _finger != Vector2.INF and _finger.y >= 112.0 and _held > 0.12 and absf(_finger.x + cam - hero.position.x) > 16.0:
		hero.dir = signi(int(_finger.x + cam - hero.position.x))


var _seat_x := 0.0


## 够得着的空座里最近的那个
func _free_seat() -> float:
	var best := -1.0
	for x: float in riders.free_seats():
		if absf(x - hero.position.x) <= 24.0 and (best < 0.0 or absf(x - hero.position.x) < absf(best - hero.position.x)):
			best = x
	return best


func _at_door() -> bool:
	return absf(hero.position.x - DOOR) <= 30.0


func _act() -> void:
	if _busy or _moving or t < 0.0:
		return
	if seat >= 0.0:
		seat = -1.0
		_moving = true
		_stood = Vector2(_seat_x, FLOOR_Y)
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
	elif t < outside.data.total - outside.data.calm:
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


func _get_off() -> void:
	_busy = true
	hero.dir = 0
	while absf(cam - FAR) > 0.5:                                    # 镜头先回到和站台对得上的那一格
		await get_tree().process_frame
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
			elif tap.position.y > 120.0 and absf(tap.position.x + cam - hero.position.x) <= 24.0:
				_act()
		else:
			_finger = Vector2.INF
	elif event is InputEventMouseMotion and _finger != Vector2.INF:
		_finger = event.position


## 拉环：皮带钉在横杆上，越往下甩得越远。每根慢半拍，不齐着晃。图里是竖直的，一行行错开画。
func _draw_straps() -> void:
	var y0: float = car.rail - 1.0
	for i in car.straps.size():
		var x: float = car.straps[i][0]
		var n: int = car.straps[i][1]
		var a: float = 2.6 * sin(riders.clock * 5.2 * outside.way + i * 0.55) + 0.78 * sin(riders.clock * 8.3 + i * 1.7) + (riders.pull * 0.8 + riders.shake * 0.16) * 7.0
		straps.draw_texture_rect_region(_straps, Rect2(x - 2, y0, 5, 5), Rect2(x - 2, 0, 5, 5))
		var y := 0
		while y < n - 11:
			var off := roundf(a * pow(float(y) / n, 1.15))
			var from_y := y
			while y < n - 11 and roundf(a * pow(float(y) / n, 1.15)) == off:
				y += 1
			straps.draw_texture_rect_region(_straps, Rect2(x + off - 1, y0 + 5 + from_y, 2, y - from_y), Rect2(x - 1, 5 + from_y, 2, y - from_y))
		# 环挂在皮带最下面那一格上，跟着那一格走；按甩到底的位置画，车一晃就和皮带错开
		var tip := roundf(a * pow(float(n - 12) / n, 1.15))
		straps.draw_texture_rect_region(_straps, Rect2(x + tip - 6, y0 + n - 8, 13, 13), Rect2(x - 6, n - 8, 13, 13))


func _draw_ghost() -> void:
	riders.paint(ghost)


## 玻璃本身：外面越黑，压得越暗。开着的门洞里没有玻璃，跟着门扇走。
func _draw_pane() -> void:
	var a := 0.04 + 0.34 * _dark
	var tint := Color(0.0157 / a, 0.0235 / a, 0.0235 / a, a)
	pane.draw_rect(Rect2(0, 58, HOLE.position.x, 104), tint)
	pane.draw_rect(Rect2(HOLE.end.x, 58, car.w - HOLE.end.x, 104), tint)
	pane.draw_rect(Rect2(HOLE.position.x + 5 - _slide(), 94, 16, 65), tint)
	pane.draw_rect(Rect2(HOLE.position.x + 33 + _slide(), 94, 16, 65), tint)


## 玻璃上一道道往后淌的水，只画在窗框里。停着的雨珠在 beads.png。
func _draw_drops() -> void:
	var wet: float = clampf(outside.rain(), 0.0, 1.0)
	if wet <= 0.05:
		return
	var k := 0
	for w: Array in car.wins:
		for i in int((w[1] - w[0]) / 9.0):
			k += 1
			var y := fposmod(OUTSIDE.dice(k, 6.0) * 130.0 + t * (12.0 + 18.0 * OUTSIDE.dice(k, 7.0)), 130.0) + 48.0
			# 车越快，风把水吹得越平：一行一段短横，接着上一行，不断开
			var slant: float = 0.12 + (0.9 * minf(1.0, outside.fast / 320.0) + 5.0 * smoothstep(300.0, 2600.0, outside.fast)) * outside.way * (0.7 + 0.4 * OUTSIDE.dice(k, 8.0))
			var long := 5 + int(10.0 * OUTSIDE.dice(k, 10.0))
			var rows := maxi(2, int(long / maxf(1.0, absf(slant) * 0.45)))
			var x: float = w[0] - 10.0 + OUTSIDE.dice(k, 9.0) * (w[1] - w[0] + 50.0) - clampf((y - 60.0) * slant * 0.5, -60.0, 60.0)
			for j in rows:
				var x0 := roundf(minf(x + j * slant, x + (j + 1) * slant))
				var x1 := maxf(x0 + 1.0, roundf(maxf(x + j * slant, x + (j + 1) * slant)))
				x0 = maxf(x0, w[0] + 5.0)
				x1 = minf(x1, w[1] - 5.0)
				var row := roundf(y - j)
				if x1 > x0 and row >= 60.0 and row < 162.0:
					drops.draw_rect(Rect2(x0, row, x1 - x0, 1), Color(0.66, 0.776, 0.73, (0.62 if j == 0 else 0.30 * (1.0 - float(j) / rows)) * wet))


## 右门上的「下一站」，左门上的线路灯条。整句放得下就一直亮着，放不下就轮流亮「下一站」和站名。
func _draw_board() -> void:
	var glow := Color(LIT, 1.0).darkened((1.0 - power) * 0.8)
	var font := UITheme.font()
	var stop := FARE.stop_name(to)
	var words := stop
	var alpha := 1.0
	if t < outside.data.total:
		var next := I18n.row_text(["Next stop", "下一站", "Prochain arrêt"])
		words = next + "  " + stop
		if font.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x > 104.0:
			var beat := fposmod(t - START, 5.0)
			words = next if beat < 2.0 else stop
			alpha = clampf(minf(minf(beat, absf(beat - 2.0)), 5.0 - beat) / 0.25, 0.0, 1.0)
	var wide := font.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x
	board.draw_string(font, Vector2(roundf(DOOR - wide * 0.5), 57.0 + roundf(font.get_ascent(14))), words, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color(glow, alpha))
	# 灯条上三粒灯是这趟车走的那一排站（outside.line）。去法务街的折跃线只有两站，用中间和右边两粒
	var row: Array = outside.line
	var x0: float = car.doors[0] + 36.0 * (row.find(from) + 2 - row.size())
	var x1: float = car.doors[0] + 36.0 * (row.find(to) + 2 - row.size())
	var mid := roundf(lerpf(x0, x1, outside.gone / outside.data.end))
	board.draw_rect(Rect2(minf(x0, mid), 63, absf(mid - x0), 2), Color("#c3913d").darkened((1.0 - power) * 0.8))
	for x: float in [x0, x1]:
		if x == x1 and t < outside.data.total and fposmod(t, 1.0) > 0.5:      # 要到的那站一亮一灭，到了就常亮
			continue
		for y in 5:
			var half: float = [1.0, 2.0, 2.0, 2.0, 1.0][y]
			board.draw_rect(Rect2(x - half, 62 + y, half * 2.0 + 1.0, 1), glow)


## 脚底下的影子，在反光之前画。
func _draw_shadow() -> void:
	var all := riders.shadows()
	all.append([390.0, 52.0])
	if seat < 0.0 and not _moving:
		all.append([hero.position.x, 30.0])
	for one: Array in all:
		for i in 4:
			var half: float = roundf(one[1] * [1.0, 0.9, 0.8, 0.5][i])
			shadow.draw_rect(Rect2(roundf(one[0]) - half, FLOOR_Y + 1 + i, half * 2.0, 1), Color(0, 0, 0, 0.38))


## 挂着的湿伞：伞尖攒一滴，掉下去，地上一圈。
func _draw_drip() -> void:
	if not riders.lawyers:
		return
	var x: float = car.drip[0]
	var ground := FLOOR_Y + 9.0
	var u := fposmod(t, 1.15)
	var y: float = car.drip[2] + (pow(u - 0.55, 2.0) * 900.0 if u > 0.55 else 0.0)
	if y < ground:
		drip.draw_rect(Rect2(x, roundf(y), 1, 1 if u < 0.55 else 3), Color8(167, 193, 184))
	elif u < 1.1:
		var w := 3 + int((u - 0.72) * 22.0)
		var far := maxi(1, w - 4)
		drip.draw_rect(Rect2(x - far, ground - 1, far * 2 + 1, 1), Color(0.73, 0.84, 0.8, 0.4))
		drip.draw_rect(Rect2(x - w + 1, ground + 1, w * 2 - 1, 1), Color(0.73, 0.84, 0.8, 0.4))
