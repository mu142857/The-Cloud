extends Node2D
## 主角在各个场景里的光照试玩（2026-12-25）：scenes/hero_light_test.tscn，编辑器里打开按 F6。
## 作者：「可以做一个游戏内的光照效果了，这个应该是根据不同场景有不同的效果……给游戏内角色加上一个符合对应颜色和气氛的光影 mask」。
##   ←→ / A D 走，Shift 快走；1～6 换第二章的场景（河岸、市集、楼梯间、旧街、水下仓库、南桥）；[ ] 挨个换全部场景
##   （第二章六个之后是别的星球的小样：峡谷、雪原、菌林、云上、森林、河边、水底、城市）；L 开 / 关光照（对比用）；
##   - / = 窗口大小；R 回到起点；Esc 退出。
## 第二章的房间是 scripts/room_stage.gd 照 room.json 原样搭的（没有剧本、没有 NPC），主角踩的是 room.json 的 ground。
## 别的星球直接实例化 scenes/<名字>_test.tscn：里面的晨藏起来停掉，只当镜头跟的那个点（屏保也是这么用的），主角踩晨的 ground_fn。
## 每个场景的光在 data/hero_light.json（格式见 scripts/hero.gd 的 set_light）。
## 命令行（-- 后面）：--room=market --x=300  从哪个场景、哪里开始；--nolight  不开光照；
##   --film=目录 --do=1@0,0@6,-1@8 --secs=12  按时间表走并每 0.05 秒存一张图；--lang=zh/en/fr。

const ROOM_GD := preload("res://scripts/room_stage.gd")
const ROOMS := ["river_bank", "market", "stairwell", "oldstreet", "warehouse", "southbridge"]
## 别的星球的小样：名字（scenes/<名字>_test.tscn，也是 data/hero_light.json 里的键）、要藏掉的节点（别的人和动物、跟着晨的东西）
const SCENES := [["canyon", []], ["canyon_slot", []], ["snowfield", []], ["snowfield_icefall", []], ["snow_upper", []],
	["fungal_claude", []], ["fungal_codex", ["FootShadow"]], ["fungal_town_ruin", ["FootShadow"]], ["cloud", []],
	["forest", ["Deer", "Snake"]], ["river", []], ["underwater", ["ChenBubbles"]],
	["city", ["Far/Crowd", "MidFar/Crowd", "Mid/Crowd", "Main/CrowdBack", "Main/CrowdMid", "MainNear/Crowd", "Passers"]]]
const HINT := {"zh": "←→ 走   1-6 / [ ] 换场景   L 光照开关", "en": "←→ move   1-6 / [ ] scene   L lighting on/off", "fr": "←→ marcher   1-6 / [ ] lieu   L lumière oui/non"}

var hero: Hero
var stage: Node2D                  # 第二章的房间（room_stage），或者 null
var scene: Node                    # 别的星球的小样，或者 null
var chen: Node2D                   # 小样里藏起来的晨：镜头跟着它
var _room := "river_bank"
var _lit := true
var _scale := 2
var _cam := Vector2.ZERO
var _script: Array = []
var _film := ""
var _secs := 12.0
var _x := NAN
var _t := 0.0
var _shot := 0
var _lab: Label


func _ready() -> void:
	GameSettings.load_and_apply()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--film="):
			_film = a.trim_prefix("--film=")
		elif a.begins_with("--secs="):
			_secs = float(a.trim_prefix("--secs="))
		elif a.begins_with("--lang="):
			I18n.lang = a.trim_prefix("--lang=")
		elif a.begins_with("--room="):
			_room = a.trim_prefix("--room=")
		elif a.begins_with("--x="):
			_x = float(a.trim_prefix("--x="))
		elif a == "--nolight":
			_lit = false
		elif a.begins_with("--do="):
			for s in a.trim_prefix("--do=").split(","):
				_script.append([float(s.get_slice("@", 1)), int(s.get_slice("@", 0))])
	var ui := CanvasLayer.new()
	add_child(ui)
	_lab = Label.new()
	_lab.theme = UITheme.get_theme()
	_lab.add_theme_color_override("font_outline_color", Color("#14181c"))
	_lab.add_theme_constant_override("outline_size", 2)
	_lab.position = Vector2(8, 250)
	_lab.text = HINT.get(I18n.lang, HINT["en"])
	_lab.visible = _film == ""
	ui.add_child(_lab)
	_enter(_room, _x)
	if _film != "":
		DirAccess.make_dir_recursive_absolute(_film)
		get_window().mode = Window.MODE_WINDOWED
		get_window().size = Vector2i(480, 270)
	else:
		_window.call_deferred()


func _window() -> void:
	if DisplayServer.get_name() == "headless":
		return
	get_window().mode = Window.MODE_WINDOWED
	get_window().size = Vector2i(480, 270) * _scale


func _names() -> Array:
	var out: Array = ROOMS.duplicate()
	for d: Array in SCENES:
		out.append(d[0])
	return out


func _enter(room: String, at := NAN) -> void:
	for n: Node in [stage, scene, hero]:
		if n != null:
			n.queue_free()
	stage = null
	scene = null
	chen = null
	_room = room
	get_viewport().canvas_transform = Transform2D.IDENTITY
	hero = _new_hero()
	if room in ROOMS:
		stage = ROOM_GD.new()
		add_child(stage)
		stage.setup(room, null)
		var walls: Vector2 = stage.walls()
		var st := stage                          # 换场景的那一帧 stage 已经没了，旧的主角还会再走一步
		hero.solid_fn = func(p: Vector2) -> bool: return p.y >= st.ground_y(p.x)
		hero.bounds = walls + Vector2(14, -14)
		var x: float = walls.x + 90.0 if is_nan(at) else stage.origin.x + at
		hero.position = Vector2(x, stage.ground_y(x))
		add_child(hero)
		_cam = _cam_goal()
	else:
		var hide: Array = []
		for d: Array in SCENES:
			if d[0] == room:
				hide = d[1]
		scene = (load("res://scenes/%s_test.tscn" % room) as PackedScene).instantiate()
		chen = scene.get_node("Chen")
		var x := 400.0 if is_nan(at) else at
		chen.position.x = x
		add_child(scene)
		for path: String in hide:
			_hide(scene.get_node_or_null(path))
		var ground: Callable = chen.ground_fn
		_hide(chen)
		scene.set_process_input(false)
		scene.set_process_unhandled_input(false)
		scene.set_process_unhandled_key_input(false)
		hero.solid_fn = func(p: Vector2) -> bool: return p.y >= float(ground.call(p.x))
		hero.position = Vector2(x, float(ground.call(x)))
		chen.add_sibling(hero)
	_light()


func _new_hero() -> Hero:              # hero_hide_test.gd 换成会躲的那个
	return Hero.new()


func _hide(n: Node) -> void:
	if n == null:
		return
	n.process_mode = Node.PROCESS_MODE_DISABLED
	if n is CanvasLayer:
		(n as CanvasLayer).visible = false
	elif n is CanvasItem:
		(n as CanvasItem).visible = false


func _light() -> void:
	if not _lit:
		hero.set_light({})
	elif stage != null:
		hero.set_light(Hero.light_for(_room, stage.env), stage.origin)
	else:
		hero.set_light(Hero.light_for(_room))


func _cam_goal() -> Vector2:
	return Vector2(stage.clamp_cam_x(hero.position.x + hero.facing * 30.0), stage.cam_y())


func _process(delta: float) -> void:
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
	if stage != null:
		_cam = _cam.lerp(_cam_goal(), 1.0 - exp(-delta * 4.0))
		var c := _cam.round()
		stage.update(delta, c)
		get_viewport().canvas_transform = Transform2D(0.0, Vector2(240, 135) - c)
	else:
		chen.position.x = hero.position.x         # 小样自己的镜头跟着晨
		chen.set("facing", hero.facing)
	if _film != "" and _t >= _shot * 0.05:
		_save(_shot)
		_shot += 1
	if _film != "" and _t > _secs:
		get_tree().quit()


func _save(i: int) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%04d.png" % [_film, i])


func _unhandled_key_input(e: InputEvent) -> void:
	if not e.pressed or e.echo:
		return
	match e.keycode:
		KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6:
			_enter(ROOMS[e.keycode - KEY_1])
		KEY_BRACKETLEFT, KEY_BRACKETRIGHT:
			var all := _names()
			_enter(all[posmod(all.find(_room) + (1 if e.keycode == KEY_BRACKETRIGHT else -1), all.size())])
		KEY_L:
			_lit = not _lit
			_light()
		KEY_R:
			_enter(_room)
		KEY_MINUS, KEY_EQUAL:
			_scale = clampi(_scale + (1 if e.keycode == KEY_EQUAL else -1), 1, 4)
			_window()
		KEY_ESCAPE:
			get_tree().quit()
