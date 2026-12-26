extends Node2D
## sand_new 的荒野序章。只在灯边记进度，不写陶瓦镇的物品或剧情旗子。
const ROUTE := preload("res://scripts/wilds/route.gd")
const GROUND := preload("res://scripts/wilds/ground.gd")
const PAINT := preload("res://scripts/wilds/paint.gd")
const PLAYER := preload("res://scripts/player.gd")
const HERO := preload("res://scripts/look_hero.gd")
const SAVE := preload("res://scripts/save.gd")
const SLOT := "user://sand_wilds_v1.json"
const TOWN := "res://scenes/sand_arrival.tscn"
const WORDS := {
	"start": ["往右走，去陶瓦镇  →", "Head east to town  →", "Vers le village  →"],
	"keys": ["A / D 走    Shift 跑    空格 跳    X 变身", "A / D Walk    Shift Run    Space Jump    X Hide", "A / D Marcher   Shift Courir   Espace Sauter   X Se cacher"],
	"hide": ["光扫来前，停下按 X 变身", "Stop and press X before the beam hits", "Arrête-toi et appuie sur X avant le faisceau"],
	"wait": ["等最后一道光过去，再按 X", "Wait for the last beam, then press X", "Attends le dernier faisceau, puis appuie sur X"],
	"out": ["X  变回来", "X  Come out", "X  Reprendre forme"],
	"dog": ["猎犬会追跑过的脚印。变身，等它走远", "Hounds track running footsteps. Hide and wait.", "Les chiens suivent tes traces. Cache-toi."],
	"eye": ["等眼睛合上，再穿过去", "Cross when the eye closes", "Passe quand l’œil se ferme"],
	"down": ["按住 ↓ 走桥下，或等哨兵闭眼", "Hold ↓ for the lower path or wait for the blink", "Maintiens ↓ ou attends que l’œil se ferme"],
	"wire": ["空格  跳过绊索", "Space  Jump the tripwire", "Espace  Sauter le câble"],
	"winch": ["按住 E 升起铁闸", "Hold E to lift the gate", "Maintiens E pour lever la grille"],
	"carrier": ["运输舰正在放出巡逻队", "Carrier deploying scouts", "Le transporteur lâche ses éclaireurs"],
	"death": ["被发现了", "Spotted", "Repéré"],
	"saved": ["已保存", "Saved", "Sauvegardé"],
	"failed": ["本次进度未能写入磁盘", "Could not save to disk", "Échec de la sauvegarde"],
	"gap": ["穿过岩缝  →", "Through the gap  →", "Par la faille  →"],
	"replay": ["试走", "Replay", "Rejouer"],
	"town": ["陶瓦镇", "Tile Town", "Village des tuiles"]
}
@export var replay := false
var route := ROUTE.new()
var area: GROUND
var player: PLAYER
var hero: HERO
var cam: Camera2D
var paint: PAINT
var air: Node
var people: Node
var newlook := true
var lang := 0
var clock := 0.0
var returning := false
var finished := false
var death := 0.0
var title_time := 0.0
var hint := ""
var flash := 0.0
var danger := 0.0
var noise := 0.0
var dust: Array[Vector3] = []
var origin := Vector2.ZERO
var follow := Vector2.ZERO
var saved := true
var _last_step := 0.0
var _step_i := 0
var _hum: AudioStreamPlayer
var _wind: AudioStreamPlayer
var _sounds: Array[AudioStreamPlayer] = []
var _sound_i := 0
var _assets := {}
var slot := SLOT
var checking := false
var _crossing := false

func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	checking = "--wildtest" in args
	if checking: slot = "user://wilds_probe_%d.json" % OS.get_process_id()
	lang = 0 if OS.get_locale_language().begins_with("zh") else (2 if OS.get_locale_language().begins_with("fr") else 1)
	var start := 0 if replay or checking else clampi(int(SAVE.read(slot).get("lamp", 0)), 0, ROUTE.STAGES.size())
	if start == ROUTE.STAGES.size():
		returning = true
		call_deferred("_enter_town")
		return
	area = GROUND.new()
	player = PLAYER.new()
	hero = HERO.new()
	cam = Camera2D.new()
	paint = PAINT.new()
	_bind()
	add_child(area)
	area.setup(self)
	add_child(player)
	player.set_physics_process(false)
	player.area = area
	player.set_look(hero)
	player.z_index = 3
	add_child(cam)
	cam.make_current()
	add_child(paint)
	paint.setup(self)
	for i in 6:
		var fx := AudioStreamPlayer.new()
		add_child(fx)
		_sounds.append(fx)
	_wind = _loop("amb_wind", -15.0)
	_hum = _loop("drone_hum", -60.0)
	_respawn(start)
	if checking: load("res://scripts/wilds/check.gd").new().run(self)

func _bind() -> void:
	var keys := {"left":[KEY_A,KEY_LEFT], "right":[KEY_D,KEY_RIGHT], "jump":[KEY_SPACE,KEY_K,KEY_Z],
		"down":[KEY_DOWN,KEY_S], "hide":[KEY_X,KEY_J], "run":[KEY_SHIFT], "interact":[KEY_E], "lang":[KEY_TAB]}
	for action in keys:
		if not InputMap.has_action(action): InputMap.add_action(action)
		for key in keys[action]:
			var ev := InputEventKey.new()
			ev.physical_keycode = key
			if not InputMap.action_has_event(action, ev): InputMap.action_add_event(action, ev)

func _loop(id: String, db: float) -> AudioStreamPlayer:
	var a := AudioStreamPlayer.new()
	a.stream = load("res://audio/sfx/" + id + ".wav")
	a.volume_db = db
	add_child(a)
	a.finished.connect(a.play.bind(0.0))
	a.play()
	return a

func sound(id: String, db := -10.0, pitch := 1.0) -> void:
	if not _assets.has(id): _assets[id] = load("res://audio/sfx/" + id + ".wav")
	var s := _sounds[_sound_i]
	_sound_i = (_sound_i + 1) % _sounds.size()
	s.stream = _assets[id]
	s.volume_db = db
	s.pitch_scale = pitch
	s.play()

func _save(at: int) -> void:
	saved = replay or SAVE.write({"lamp":at},slot)
	title_time = 3.0
	sound("clay_bell", -8.0)

func _respawn(index: int) -> void:
	route.reset(index)
	var x := route.checkpoint()
	player.place(Vector2(x, route.ground(x)))
	player.state = "ground"
	player.facing = 1
	player.stood = 0
	player.on_path = 0
	player.frozen = false
	player.sim.clear()
	player._sim_prev.clear()
	hero._on = false
	death = 0.0
	danger = 0.0
	noise = 0.0
	dust.clear()
	hint = ""
	_last_step = x
	title_time = 2.6
	flash = 1.0
	follow = Vector2(x - 172, player.position.y - 206)
	_camera(0.0)

func _camera(dt: float) -> void:
	var at := player.position
	var goal := Vector2(at.x - 172, route.ground(at.x) - 206.0)
	follow = follow.lerp(goal, 1.0 - exp(-dt / 0.11))
	origin = Vector2(roundf(at.x) - roundf(at.x - follow.x), roundf(follow.y))
	cam.position = origin + Vector2(240,135)
	cam.force_update_scroll()

func _walk(dt: float) -> void:
	var p := player
	p._hide_keys()
	var dir := p.axis()
	var run := p.held("run")
	var pace := 174.0 if run else 112.0
	if route.depth(p.position.x) > 0: pace = 82.0
	p.velocity.x = move_toward(p.velocity.x, pace * dir, dt * (920.0 if dir == 0 else 655.0))
	if dir != 0: p.facing = dir
	if p.state == "ground" and p.tapped("jump"):
		p.velocity.y = -314.0
		p.state = "air"
	var old := p.position.x
	var x := maxf(route.checkpoint() - 110, old + p.velocity.x * dt)
	var branch := route.fork(x)
	if p.state == "ground" and branch >= 0 and p.held("down"): route.lower = branch
	if absf(x - route.lower) > 370: route.lower = -1.0
	for q in route.hazards:
		if q.clear or q.kind != "g" or absf(q.x - x) > 95: continue
		if x > q.x - 22:
			x = q.x - 22
			p.velocity.x = 0
		if x > q.x - 83 and p.held("interact") and p.state == "ground":
			if q.progress == 0: sound("lift_creak")
			q.progress += dt / 1.4
			if q.progress >= 1.0:
				q.clear = true
				sound("hatch_close")
	p.position.x = x
	var y := route.ground(x)
	if p.state == "air":
		p.velocity.y += dt * 960.0
		p.position.y += p.velocity.y * dt
		if p.position.y >= y:
			p.state = "ground"
			p.velocity.y = 0
			sound("step_沙3", -10.0)
	if p.state == "ground":
		p.position.y = y
		if absf(x - _last_step) > 27.0 and absf(p.velocity.x) > 2.0:
			_last_step = x
			_step_i = (_step_i + 1) % 5
			sound(("step_木" if route.stage >= 10 and route.depth(x) == 0 else "step_沙") + str(_step_i), -15.0 if run else -21.0)
			dust.append(Vector3(x,y,clock))
			if run: noise = 1.0
	while not dust.is_empty() and clock - dust[0].z > 2.0: dust.pop_front()
	p.stood = 0 if p.state == "ground" else -1
	p.look.tick(dt)
	if p.sim_on: p._sim_prev = p.sim.duplicate()

func _die() -> void:
	if death > 0: return
	death = 1.15
	player.frozen = true
	player.velocity = Vector2.ZERO
	_hum.volume_db = -48
	sound("nav_alert", -5.0, 0.81)

func _search(dt: float) -> void:
	var p := player.feet()
	var intensity := 0.0
	var alarm := 0.0
	var nearby := ""
	var nearest := INF
	var cloaked := hero.disguised()
	var wait_here := false
	for q in route.hazards:
		if q.clear or q.stage != route.stage: continue
		var dx: float = q.x - p.x
		var k: String = q.kind
		if q.time < 0 and dx <= (415 if k == "c" else 340):
			q.time = 0.0
			if k in ["s","c","p"]: sound("ear_bell", -9.0, 0.7 if k == "c" else 1.0)
			elif k == "d": sound("ear_sniff", -6.0)
		if q.time < 0: continue
		q.time += dt
		if dx < -360:
			q.clear = true
			continue
		if k == "j" and absf(dx) < 9 and p.y > route.ground(p.x) - 15:
			_die()
			return
		if k == "d" and noise > 0 and not dust.is_empty() and q.time < 3.7:
			var track: float = clampf(dust.back().x - q.x, -300.0, 132.0)
			if q.time < (294.0 - track)/103.0:
				q.noise = true
				q.track = track
		if cloaked and dx >= -135 and not route.safe_to_leave(q):
			wait_here = true
		var dark := true
		var caught := false
		for lamp in route.patrol(q):
			var away := absf(p.x - float(lamp[1]))
			if k in ["s","p","c","d"] and lamp[1] >= p.x - lamp[3] - 8 and dx > -135: wait_here = true
			intensity = maxf(intensity, 1.0 - smoothstep(64, 386, away))
			if lamp[4] and away < 175: dark = false
			if not cloaked and route.exposed(lamp, p):
				caught = true
				if k != "d": hero.in_light()
		if k in ["e","b"] and q.hit != dark:
			if not dark and absf(dx) < 190: sound("ear_bell", -16.0, 1.35)
			q.hit = dark
		var period: float = {"s":8.8, "p":11.0, "d":9.4, "c":12.6}.get(k, INF)
		if q.time >= period and dx > 0:
			q.time = 0.0
			q.noise = false
			sound("ear_sniff" if k == "d" else "ear_bell", -12.0)
		q.lock = clampf(q.lock + dt * (1.0 / 0.32 if caught else -5.0), 0.0, 1.0)
		alarm = maxf(alarm, q.lock)
		if q.lock >= 1.0:
			_die()
			return
		if absf(dx) < nearest and dx > -130:
			nearest = absf(dx)
			nearby = {"s":"hide","d":"dog","e":"eye","b":"eye","c":"carrier","g":"winch","j":"wire","p":"hide"}[k]
			if k in ["s","p","d","c"] and dark and q.time > 6.0: nearby = ""
			if k == "g" and dx > 84: nearby = ""
			if k == "j" and dx > 200: nearby = ""
	if route.fork(p.x) > 0: nearby = "down"
	if route.depth(p.x) > 42: nearby = ""
	if route.stage == 0 and p.x < 590: nearby = "start"
	if cloaked: nearby = "wait" if wait_here else "out"
	if p.x > route.end_x - 445: nearby = "gap"
	hint = nearby
	danger = move_toward(danger, maxf(intensity * 0.56, alarm), dt * 3)
	_hum.volume_db = lerpf(-56.0,-9.0, danger)
	_hum.pitch_scale = 0.7 + danger * 0.46
	_wind.volume_db = -14.0 - 12 * danger

func _physics_process(dt: float) -> void:
	if returning: return
	clock += dt
	if Input.is_action_just_pressed("lang"): lang = (lang + 1) % 3
	title_time = maxf(0, title_time - dt)
	noise = maxf(0, noise - dt * 0.65)
	if finished:
		flash = minf(1, flash + dt / 1.8)
		_wind.volume_db = -14 - flash * 44
		if flash >= 1.0 and not _crossing:
			_crossing = true
			call_deferred("_enter_town")
	elif death > 0:
		death -= dt
		if death <= 0.0: _respawn(route.stage)
	else:
		flash = maxf(0.0, flash - dt * 2.2)
		_walk(dt)
		_camera(dt)
		_search(dt)
		if death <= 0 and player.position.x >= route.checkpoint() + ROUTE.SPAN:
			if route.stage == ROUTE.STAGES.size() - 1:
				finished = true
				player.frozen = true
				_save(ROUTE.STAGES.size())
			else:
				route.stage += 1
				_save(route.stage)
	paint.refresh()

func _enter_town() -> void:
	get_tree().change_scene_to_file(TOWN)
