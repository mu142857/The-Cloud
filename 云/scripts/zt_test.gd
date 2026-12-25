extends Node2D
## 猫娘星球 13 澡堂（zt）大池子的试玩：scenes/zt_test.tscn，编辑器里打开按 F6（2026-12-25）。
## 作者在场景图的池子上批注：「这里我需要你在游戏里面，做一个入水和出水特效」。
##   ←→ / A D 走，Shift 快走；R 回到起点；- / = 窗口大小；Esc 退出。
## 场景是 tools/cat_planet/zt/bath_art.py 出的分层图（art/cat_planet/zt/layers/，坐标在 pos.json）。
## 主角是 scripts/hero.gd 原样的，没改它：池子只是 solid_fn 里的一个坑，两头各三级台阶，主角自己用触手走下去。
##
## 水（scripts/zt_water.gd）：水面是一排两格宽的水柱，每根自己上下弹，再把高低传给左右两根，所以水花、涟漪、船头浪都是同一套东西算出来的。
##   入水  脚碰到水面的那一下起一小圈水花；腰下去的时候两边翻起一片水冠，升到顶碎成大小不一的水滴落回水面。水面被身子压下去再弹回来，涟漪一直传到池子两头，鸭子跟着晃。
##   水里  水画两遍：主角后面一遍、前面半透明一遍，所以泡在水里的那一截是隔着水看的颜色。身子两边贴着一小段白沫，走起来前面拱起一道浪，脚边冒泡。
##         在水里走得慢（只是把给主角的时间乘了 WADE，没动它的速度常数）。
##   出水  腰出水的时候大衣下摆挂着一片水帘往下掉；上了岸头两秒滴得密，后面越来越稀；水滴落在地上溅一下，留下湿印子，湿印子十来秒干掉。主角身上先暗一点，慢慢干回来。
## 牌子「目前有 0 人」在主角下水的时候翻成 1，出来翻回 0。池边那个大个子被水花溅到会往后缩一下。
## 命令行（-- 后面）：--x=300 从哪里开始；--film=目录 --do=1@0,0@6,-1@8 --secs=12 按时间表走并每 0.05 秒存一张图。

const WATER_GD := preload("res://scripts/zt_water.gd")
const DIR := "res://art/cat_planet/zt/layers/"
const WADE := 0.62                 # 在水里走，时间过得慢多少
const VIEW := Vector2(480, 270)

var hero: Hero
var water: Node2D
var pos: Dictionary
var _npc: Sprite2D
var _npc_home := Vector2.ZERO
var _npc_t := 9.0
var _digit: Label
var _count := 0
var _flip := 9.0
var _cam := 0.0
var _scale := 2
var _script: Array = []
var _film := ""
var _secs := 12.0
var _x := 250.0
var _t := 0.0
var _shot := 0
var _wet := 0.0


func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--film="):
			_film = a.trim_prefix("--film=")
		elif a.begins_with("--secs="):
			_secs = float(a.trim_prefix("--secs="))
		elif a.begins_with("--x="):
			_x = float(a.trim_prefix("--x="))
		elif a.begins_with("--do="):
			for s in a.trim_prefix("--do=").split(","):
				_script.append([float(s.get_slice("@", 1)), int(s.get_slice("@", 0))])
	pos = JSON.parse_string(FileAccess.get_file_as_string(DIR + "pos.json"))
	var bg := Sprite2D.new()
	bg.texture = load(DIR + "bg.png")
	bg.centered = false
	add_child(bg)
	_digit = Label.new()
	_digit.add_theme_font_override("font", load("res://fonts/PixelFont.ttf"))
	_digit.add_theme_font_size_override("font_size", 12)
	_digit.add_theme_color_override("font_color", Color8(240, 226, 190))
	_digit.position = Vector2(pos["digit"][0], pos["digit"][1]) + Vector2(0, -2)
	_digit.pivot_offset = Vector2(4, 9)
	_digit.text = "0"
	add_child(_digit)
	water = WATER_GD.new()
	water.setup(pos, load(DIR + "water.png"), load(DIR + "duck.png"))
	add_child(water)
	add_child(water.back)
	_npc = Sprite2D.new()
	_npc.texture = load(DIR + "npc.png")
	_npc.centered = false
	_npc_home = Vector2(pos["npc"][0], pos["npc"][1])
	_npc.position = _npc_home
	add_child(_npc)
	hero = Hero.new()
	hero.solid_fn = _solid
	hero.bounds = Vector2(24, float(pos["size"][0]) - 24)
	hero.position = Vector2(_x, float(pos["floor"]))
	add_child(hero)
	hero.set_process(false)                  # 时间由这里给：在水里慢一点
	add_child(water.front)
	var steam := Sprite2D.new()
	steam.texture = load(DIR + "steam.png")
	steam.centered = false
	add_child(steam)
	water.splashed.connect(_on_splash)
	_cam = clampf(_x - 240.0, 0.0, float(pos["size"][0]) - VIEW.x)
	if _film != "":
		DirAccess.make_dir_recursive_absolute(_film)
		get_window().mode = Window.MODE_WINDOWED
		get_window().size = Vector2i(VIEW)
	else:
		_window.call_deferred()


func _window() -> void:
	if DisplayServer.get_name() == "headless":
		return
	get_window().mode = Window.MODE_WINDOWED
	get_window().size = Vector2i(VIEW) * _scale


## 地面：池子外面是 floor；池子里两头各三级台阶，中间是池底
func ground_y(x: float) -> float:
	var x0: float = pos["pool"][0]
	var x1: float = pos["pool"][1]
	if x < x0 or x > x1:
		return pos["floor"]
	var d := minf(x - x0, x1 - x)
	for s: Array in pos["steps"]:
		if d < float(s[1]):
			return s[2]
	return pos["bottom"]


func _solid(p: Vector2) -> bool:
	return p.y >= ground_y(p.x)


func _process(delta: float) -> void:
	delta = minf(delta, 0.05)
	_t += delta
	if _film != "":
		for s: Array in _script:
			if _t >= s[0]:
				hero.dir = s[1]
	else:
		var l := Input.is_action_pressed("ui_left") or Input.is_key_pressed(KEY_A)
		var r := Input.is_action_pressed("ui_right") or Input.is_key_pressed(KEY_D)
		hero.dir = int(r) - int(l)
		hero.fast = Input.is_key_pressed(KEY_SHIFT)
	var deep: float = water.depth_at(hero.position)
	var slow := lerpf(1.0, WADE, clampf(deep / 24.0, 0.0, 1.0))
	hero.step(delta * slow)
	hero._paint()
	water.feed(hero.position, hero.vel * slow, delta)
	# 身上湿的：暗一点、偏青一点，出水以后慢慢干
	_wet = maxf(_wet - delta / 9.0, clampf(deep / 30.0, 0.0, 1.0))
	hero.modulate = Color.WHITE.lerp(Color(0.80, 0.86, 0.90), _wet * 0.8)
	# 牌子
	var n := 1 if deep > 3.0 else 0
	if n != _count:
		_count = n
		_flip = 0.0
	_flip += delta
	if _flip < 0.3:
		_digit.scale.y = absf(cos(_flip / 0.3 * PI))
		if _flip > 0.15:
			_digit.text = str(_count)
	else:
		_digit.scale.y = 1.0
		_digit.text = str(_count)
	# 大个子被溅到往后缩一下
	_npc_t += delta
	var k := exp(-_npc_t * 5.0)
	_npc.position = _npc_home + Vector2(round(-4.0 * k), round(-2.0 * k * absf(sin(_npc_t * 22.0))))
	# 镜头
	var goal := clampf(hero.position.x + hero.facing * 30.0 - 240.0, 0.0, float(pos["size"][0]) - VIEW.x)
	_cam = lerpf(_cam, goal, 1.0 - exp(-delta * 4.0))
	get_viewport().canvas_transform = Transform2D(0.0, Vector2(-round(_cam), 0))
	if _film != "" and _t >= _shot * 0.05:
		_save(_shot)
		_shot += 1
	if _film != "" and _t > _secs:
		get_tree().quit()


func _on_splash(at: Vector2, power: float) -> void:
	if power > 0.5 and absf(at.x - (_npc_home.x + 60.0)) < 150.0:
		_npc_t = 0.0


func _save(i: int) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%04d.png" % [_film, i])


func _unhandled_key_input(e: InputEvent) -> void:
	if not e.pressed or e.echo:
		return
	match e.keycode:
		KEY_R:
			get_tree().reload_current_scene()
		KEY_MINUS, KEY_EQUAL:
			_scale = clampi(_scale + (1 if e.keycode == KEY_EQUAL else -1), 1, 4)
			_window()
		KEY_ESCAPE:
			get_tree().quit()
