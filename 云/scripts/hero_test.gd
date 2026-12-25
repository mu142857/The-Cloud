extends Node2D
## 主角走路的独立试玩（2026-12-24）：scenes/hero_test.tscn，编辑器里打开按 F6。
##   ←→ / A D 走，Shift 快走；- / = 窗口大小；R 回到起点；Esc 退出。
## 场地用红土峡谷的图，地面一列一列挪出坡、台阶、沟（运行时现拼，不存图），石头也是实的，看触手怎么找落脚点。
## 命令行（-- 后面）：--film=目录 --do=1@0,0@6,-1@8 --secs=12  按时间表走并每 0.05 秒存一张图；--heroqa  来回走一趟，打 HERO_QA 后退出；--lang=zh/en/fr。

const HINT := {"zh": "←→ 走   Shift 快走   R 回到起点", "en": "←→ move   Shift faster   R restart", "fr": "←→ marcher   Maj plus vite   R recommencer"}
const W := 1440
const START := 70.0
## 地面抬多高：[x, 高]，中间直线连；同一个 x 写两次 = 竖直的一面
const LIFT := [[0, 0], [250, 0], [330, 26], [395, 26], [395, 40], [430, 40], [430, 56], [470, 56], [470, 70], [590, 70], [590, -60], [622, -60], [622, 66],
	[700, 62], [700, 44], [738, 44], [738, 26], [790, 26], [880, -6], [960, -6], [960, 12], [984, 12], [984, -6], [1010, -6], [1010, 20], [1030, 20], [1030, -6], [1440, 0]]

var hero: Hero
var top := PackedFloat32Array()
var _scale := 2
var _cam := 0.0
var _layers: Array = []
var _script: Array = []
var _film := ""
var _secs := 12.0
var _qa := false
var _t := 0.0
var _shot := 0
var _seen := {"far": 0.0, "air": 0, "ticks": 0, "slip": 0.0}
var _last := {}
var _dir := 0
var _since := 0.0


func _ready() -> void:
	GameSettings.load_and_apply()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--film="):
			_film = a.trim_prefix("--film=")
		elif a.begins_with("--secs="):
			_secs = float(a.trim_prefix("--secs="))
		elif a.begins_with("--lang="):
			I18n.lang = a.trim_prefix("--lang=")
		elif a == "--heroqa":
			_qa = true
			_secs = 40.0
			_script = [[0.0, 1], [18.5, 0], [21.0, -1]]
		elif a.begins_with("--do="):
			for s in a.trim_prefix("--do=").split(","):
				_script.append([float(s.get_slice("@", 1)), int(s.get_slice("@", 0))])
	for d in [["sky", 0.0], ["far", 0.15], ["midfar", 0.3], ["mid", 0.5]]:
		var s := Sprite2D.new()
		s.texture = load("res://art/canyon/%s.png" % d[0])
		s.centered = false
		s.region_enabled = true
		s.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
		add_child(s)
		_layers.append([s, d[1]])
	_ground()
	hero = Hero.new()
	hero.solid_fn = func(p: Vector2) -> bool: return p.y >= top[clampi(int(roundf(p.x)), 0, W - 1)]
	hero.bounds = Vector2(24, W - 24)
	hero.position = Vector2(START, 220)
	add_child(hero)
	var ui := CanvasLayer.new()
	add_child(ui)
	var lab := Label.new()
	lab.theme = UITheme.get_theme()
	lab.add_theme_color_override("font_outline_color", Color("#14181c"))
	lab.add_theme_constant_override("outline_size", 2)
	lab.position = Vector2(8, 250)
	lab.text = HINT.get(I18n.lang, HINT["en"])
	lab.visible = _film == ""
	ui.add_child(lab)
	if _film != "":
		DirAccess.make_dir_recursive_absolute(_film)
		get_window().mode = Window.MODE_WINDOWED
		get_window().size = Vector2i(480, 270)
	elif not _qa:
		_window.call_deferred()


func _window() -> void:
	if DisplayServer.get_name() == "headless":
		return
	get_window().mode = Window.MODE_WINDOWED
	get_window().size = Vector2i(480, 270) * _scale


func _lift(x: int) -> float:
	for i in range(LIFT.size() - 1, 0, -1):
		var a: Array = LIFT[i - 1]
		var b: Array = LIFT[i]
		if x >= a[0] and b[0] > a[0]:
			return lerpf(a[1], b[1], (x - a[0]) / float(b[0] - a[0]))
	return 0.0


## 峡谷主层一列一列抬起来；底下空出来的把岩层对折着往下铺
func _ground() -> void:
	var src := (load("res://art/canyon/main.png") as Texture2D).get_image()
	if src.is_compressed():
		src.decompress()
	src.convert(Image.FORMAT_RGBA8)
	var hh := src.get_height()
	var out := Image.create_empty(W, hh, false, Image.FORMAT_RGBA8)
	var raw := PackedFloat32Array()
	raw.resize(W)
	for x in W:
		var sx := x % src.get_width()
		var up := int(roundf(_lift(x)))
		raw[x] = hh
		for y in hh:
			var sy := y + up
			if sy < 0:
				continue
			if sy >= hh:
				sy = hh - 1 - (sy - hh) % 30 if (sy - hh) / 30 % 2 == 0 else hh - 30 + (sy - hh) % 30
			var c := src.get_pixel(sx, sy)
			out.set_pixel(x, y, c)
		while raw[x] > 0 and out.get_pixel(x, int(raw[x]) - 1).a > 0.5:      # 从地底往上数到第一处空的：石头算实的，枯枝不算
			raw[x] -= 1
		raw[x] += up                                  # 先按没抬的算，下面磨掉一两格宽的刺
	top.resize(W)
	for x in W:
		var near: Array[float] = []
		for k in range(-4, 5):
			near.append(raw[clampi(x + k, 0, W - 1)])
		near.sort()
		top[x] = near[4] - roundf(_lift(x))
	var s := Sprite2D.new()
	s.texture = ImageTexture.create_from_image(out)
	s.centered = false
	add_child(s)
	_layers.append([s, 1.0])


func _process(delta: float) -> void:
	_t += delta
	if _film != "" or _qa:
		for s: Array in _script:
			if _t >= s[0]:
				hero.dir = s[1]
	else:
		var l := Input.is_action_pressed("ui_left") or Input.is_key_pressed(KEY_A)
		var r := Input.is_action_pressed("ui_right") or Input.is_key_pressed(KEY_D)
		hero.dir = int(r) - int(l)
		hero.fast = Input.is_key_pressed(KEY_SHIFT)
	_camera()
	if _qa:
		_check()
	if _film != "" and _t >= _shot * 0.05:
		_save(_shot)
		_shot += 1
	if (_film != "" or _qa) and _t > _secs:
		if _qa:
			var ok: bool = _seen["far"] > 1100.0 and hero.position.x < 300.0 and _seen["slip"] == 0.0 and is_equal_approx(_seen["slow"], Hero.SPEED) and is_equal_approx(_seen["quick"], Hero.SPEED) and _seen["buried"] == 0
			print("HERO_QA %s %s end=%s" % ["PASSED" if ok else "FAILED", _seen, hero.position])
		get_tree().quit()


func _camera() -> void:
	_cam = clampf(roundf(hero.position.x) - 220.0, 0.0, W - 480.0)
	for l: Array in _layers:
		var s: Sprite2D = l[0]
		if l[1] < 1.0:
			s.region_rect = Rect2(roundf(_cam * l[1]), 0, 480, 270)
	get_viewport().canvas_transform = Transform2D(0.0, Vector2(-_cam, 0))
	for l: Array in _layers:
		(l[0] as Sprite2D).position.x = _cam if l[1] < 1.0 else 0.0


func _save(i: int) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%04d.png" % [_film, i])


## 起步以后每一帧走的路必须一样长；扒住的不许滑；身子不许埋进土里；同时在找的不许太多
func _check() -> void:
	_seen["ticks"] += 1
	if hero.dir != _dir:
		_dir = hero.dir
		_since = 0.0
	_since += get_process_delta_time()
	if _dir != 0 and _since > Hero.START_TIME + 0.05 and hero.position.x > 30.0 and hero.position.x < W - 30.0:
		_seen["slow"] = minf(_seen.get("slow", INF), absf(hero.vel))
		_seen["quick"] = maxf(_seen.get("quick", 0.0), absf(hero.vel))
	_seen["jolt"] = maxf(_seen.get("jolt", 0.0), absf(hero._vy))
	_seen["far"] = maxf(_seen["far"], hero.position.x)
	var n := 0
	for i in hero.legs.size():
		var l = hero.legs[i]
		if l.st != Hero.GRIP:
			n += 1
			_last.erase(i)
		else:
			if _last.has(i):
				_seen["slip"] = maxf(_seen["slip"], l.tip.distance_to(_last[i]))
			_last[i] = l.tip
	_seen["air"] = maxi(_seen["air"], n)
	_seen["buried"] = int(_seen.get("buried", 0)) + int(hero.solid_fn.call(hero.position + Vector2(0, -20)))
	if _seen["ticks"] % 300 == 0:
		print("t=%.1f x=%d y=%d busy=%d" % [_t, hero.position.x, hero.position.y, n])


func _unhandled_key_input(e: InputEvent) -> void:
	if not e.pressed or e.echo:
		return
	match e.keycode:
		KEY_R:
			hero.place(Vector2(START, 220))
		KEY_MINUS, KEY_EQUAL:
			_scale = clampi(_scale + (1 if e.keycode == KEY_EQUAL else -1), 1, 4)
			_window()
		KEY_ESCAPE:
			get_tree().quit()
