extends Control
## 漫画分镜屏保（2026-12-24）：scenes/screensaver.tscn。
## 作者：「我特别喜欢这种漫画是风格分镜，然后有不同的场景和角色在屏幕动，有没有可能把把我的整个屏幕换成这样风格的
## 漫画分镜屏保，目前游戏里面已经有足够多的场景了，角色要么就是这个主角，要么就是没有人，场景待机就可以」。
##
## 怎么做的：
##   每个场景（SCENES 里列的小样场景，原样实例化，不抄不改）放进一个 480×270 的 SubViewport 里自己跑。
##   一格 = 从某个场景的画面里裁一块，按整数倍硬边放大，切圆角（screensaver_panel.gdshader）。
##   同一个场景可以被两格用：一格看全景，一格跟着主角看特写，就是作者截图里那种并排。
##   场景里原来的晨藏起来、停掉，只留着当「镜头跟着谁」的那个点：没人的场景它慢慢左右挪，有主角的场景它贴着主角。
##   主角直接用 scripts/hero.gd（以后主角换画法，这里跟着变）。分支上没有 hero.gd 时所有场景都没人，不报错。
##   隔 CYCLE 秒换一次版式和场景。多块屏幕时窗口铺满所有屏幕，每块屏幕各排一版。
##
## 当 Windows 屏保用：导出预设「Windows 屏保」（带 screensaver 特性，project.godot 里 run/main_scene.screensaver 指到这里），
## 导出的 exe 改名 .scr。Windows 传的参数：/s 正常放；/p 是设置窗口里的小预览，/c 是「设置」按钮，这两种直接退出。
## 动鼠标、点鼠标、按任何键退出。
##
## 命令行（-- 后面）：--keep  动鼠标按键都不退出（看效果、录样片用）；--cycle=20  几秒换一次；--seed=3；--layout=2  只用第几个版式；--size=1920x1080  窗口大小（要带 --keep）；--all  每个场景一格都放主角（检查用）。
## 录样片：godot --path . --resolution 1920x1080 --write-movie out.avi --fixed-fps 20 --quit-after 600 res://scenes/screensaver.tscn -- --keep

const BG := Color(0.09, 0.09, 0.1)
const VW := 480
const VH := 270
const GROUND := 229.0
const FADE := 0.7

## 场景、主角站进去时染的颜色（主角的图是峡谷白天的颜色，暗的场景里压一压）、要藏掉的节点（别的人和动物、跟着晨的影子和气泡）
const SCENES := [
	["res://scenes/canyon_test.tscn", Color(1, 1, 1), []],
	["res://scenes/snowfield_test.tscn", Color(0.9, 0.88, 0.98), []],
	["res://scenes/snowfield_icefall_test.tscn", Color(0.9, 0.88, 0.98), []],
	["res://scenes/snow_upper_test.tscn", Color(0.9, 0.88, 0.98), []],
	["res://scenes/fungal_claude_test.tscn", Color(0.97, 0.9, 0.97), []],
	["res://scenes/fungal_codex_test.tscn", Color(0.97, 0.9, 0.97), ["FootShadow"]],
	["res://scenes/fungal_town_ruin_test.tscn", Color(0.97, 0.9, 0.97), ["FootShadow"]],
	["res://scenes/cloud_test.tscn", Color(0.7, 0.58, 0.74), []],
	["res://scenes/forest_test.tscn", Color(0.42, 0.55, 0.52), ["Deer", "Snake"]],
	["res://scenes/river_test.tscn", Color(0.42, 0.5, 0.68), []],
	["res://scenes/underwater_test.tscn", Color(0.36, 0.52, 0.64), ["ChenBubbles"]],
	["res://scenes/city_test.tscn", Color(0.45, 0.5, 0.55), ["Far/Crowd", "MidFar/Crowd", "Mid/Crowd", "Main/CrowdBack", "Main/CrowdMid", "MainNear/Crowd", "Passers"]],
]

## 版式：每格 [x, y, 宽, 高（占屏幕的几分之几）, 第几个场景, "w" 全景 / "c" 跟着主角的特写]；hero = 哪个场景里有主角
const LAYOUTS := [
	{"hero": 0, "panels": [[0, 0, 0.29, 0.55, 0, "c"], [0.29, 0, 0.71, 0.55, 0, "w"], [0, 0.55, 0.4, 0.45, 1, "w"], [0.4, 0.55, 0.27, 0.45, 2, "w"], [0.67, 0.55, 0.33, 0.45, 3, "w"]]},
	{"hero": 1, "panels": [[0, 0, 0.22, 1, 0, "w"], [0.22, 0, 0.78, 0.47, 1, "w"], [0.22, 0.47, 0.3, 0.53, 1, "c"], [0.52, 0.47, 0.48, 0.53, 2, "w"]]},
	{"hero": 2, "panels": [[0, 0, 0.36, 0.42, 0, "w"], [0.36, 0, 0.64, 0.42, 1, "w"], [0, 0.42, 0.62, 0.58, 2, "w"], [0.62, 0.42, 0.38, 0.58, 2, "c"]]},
	{"hero": 0, "panels": [[0, 0, 0.46, 0.6, 0, "w"], [0, 0.6, 0.2, 0.4, 0, "c"], [0.2, 0.6, 0.26, 0.4, 1, "w"], [0.46, 0, 0.24, 1, 2, "w"], [0.7, 0, 0.3, 0.38, 3, "w"], [0.7, 0.38, 0.3, 0.62, 4, "w"]]},
]
## 竖着放的屏幕
const TALL := {"hero": 1, "panels": [[0, 0, 1, 0.24, 0, "w"], [0, 0.24, 0.42, 0.3, 1, "c"], [0.42, 0.24, 0.58, 0.3, 1, "w"], [0, 0.54, 1, 0.22, 2, "w"], [0, 0.76, 0.55, 0.24, 3, "w"], [0.55, 0.76, 0.45, 0.24, 4, "w"]]}

var _rng := RandomNumberGenerator.new()
var _keep := false
var _cycle := 80.0
var _only := -1
var _size := Vector2i.ZERO
var _all := false
var _screens: Array = []       # 每块屏幕：{rect, worlds, panels, last}
var _t := 0.0
var _phase := "in"             # in 出现 / show / out 收起
var _pt := 0.0
var _moved := 0.0
var _armed := 0.0
var _hero_script: Script
var _shader: Shader = preload("res://scripts/screensaver_panel.gdshader")
var _bag: Array = []
var _laid := Vector2i.ZERO      # 排版时窗口多大；窗口变了（刚切成全屏）就重排


func _init() -> void:
	for a in OS.get_cmdline_args():
		var s := a.to_lower()
		if s.begins_with("/p") or s.begins_with("/c"):
			_phase = "quit"


func _ready() -> void:
	if _phase == "quit":
		get_tree().quit()
		return
	_rng.randomize()
	for a in OS.get_cmdline_user_args():
		if a == "--keep":
			_keep = true
		elif a.begins_with("--cycle="):
			_cycle = float(a.trim_prefix("--cycle="))
		elif a.begins_with("--seed="):
			_rng.seed = int(a.trim_prefix("--seed="))
		elif a.begins_with("--layout="):
			_only = int(a.trim_prefix("--layout="))
		elif a.begins_with("--size="):
			_size = Vector2i(int(a.trim_prefix("--size=").get_slice("x", 0)), int(a.trim_prefix("--size=").get_slice("x", 1)))
		elif a == "--all":
			_all = true
	if ResourceLoader.exists("res://scripts/hero.gd"):
		_hero_script = load("res://scripts/hero.gd")
	AudioServer.set_bus_mute(0, true)
	RenderingServer.set_default_clear_color(BG)
	var win := get_window()
	win.content_scale_mode = Window.CONTENT_SCALE_MODE_DISABLED
	win.content_scale_factor = 1.0
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var rects := _cover_screens(win)
	if not _keep:
		Input.mouse_mode = Input.MOUSE_MODE_HIDDEN
	for r: Rect2i in rects:
		_screens.append({"rect": r, "worlds": [], "panels": [], "last": -1})
	_deal.call_deferred()
	win.size_changed.connect(func() -> void: _laid = Vector2i(-1, -1))


## 一块屏幕：全屏。多块屏幕：一个无边框窗口铺满所有屏幕，返回每块屏幕在窗口里的位置
func _cover_screens(win: Window) -> Array:
	var n := DisplayServer.get_screen_count()
	if _keep or n <= 1 or DisplayServer.get_name() == "headless":
		if not _keep:
			win.mode = Window.MODE_FULLSCREEN
		elif _size.x > 0:
			win.mode = Window.MODE_WINDOWED
			win.size = _size
		return [Rect2i()]          # 空的 = 跟着窗口大小
	var all := Rect2i(DisplayServer.screen_get_position(0), DisplayServer.screen_get_size(0))
	for i in range(1, n):
		all = all.merge(Rect2i(DisplayServer.screen_get_position(i), DisplayServer.screen_get_size(i)))
	win.mode = Window.MODE_WINDOWED
	win.borderless = true
	win.always_on_top = true
	win.position = all.position
	win.size = all.size
	var out := []
	for i in n:
		out.append(Rect2i(DisplayServer.screen_get_position(i) - all.position, DisplayServer.screen_get_size(i)))
	return out


func _rect_of(s: Dictionary) -> Rect2i:
	var r: Rect2i = s["rect"]
	return r if r.size.x > 0 else Rect2i(Vector2i.ZERO, get_window().size)


## 从没用过的场景里抽一个，抽完一轮再洗牌
func _draw_scene() -> Array:
	if _bag.is_empty():
		_bag = SCENES.duplicate()
		for i in range(_bag.size() - 1, 0, -1):
			var j := _rng.randi_range(0, i)
			var tmp = _bag[i]
			_bag[i] = _bag[j]
			_bag[j] = tmp
	return _bag.pop_back()


## 给每块屏幕换一版：收掉旧的，挑版式，起场景，排格子
func _deal() -> void:
	_laid = get_window().size
	for s: Dictionary in _screens:
		for p: Dictionary in s["panels"]:
			(p["node"] as Node).queue_free()
		for w: Dictionary in s["worlds"]:
			(w["vp"] as Node).queue_free()
		s["panels"] = []
		s["worlds"] = []
		var rect := _rect_of(s)
		var lay: Dictionary = TALL
		var mirror := false
		if rect.size.x >= rect.size.y:
			var k := _only
			while k < 0 or k == s["last"]:
				k = _rng.randi_range(0, LAYOUTS.size() - 1)
			s["last"] = k
			lay = LAYOUTS[k % LAYOUTS.size()]
			mirror = _rng.randf() < 0.5 and _only < 0
		if _all:                                      # 检查用：每个场景一格，都放上主角
			lay = {"hero": -2, "panels": []}
			for i in SCENES.size():
				lay["panels"].append([(i % 4) / 4.0, (i / 4) / 3.0, 0.25, 1.0 / 3.0, i, "w"])
			_bag = SCENES.duplicate()
			_bag.reverse()
		var count := 0
		for p: Array in lay["panels"]:
			count = maxi(count, int(p[4]) + 1)
		for i in count:
			s["worlds"].append(_make_world(_draw_scene(), (i == int(lay["hero"]) or _all) and _hero_script != null))
		var m := roundf(rect.size.y * 0.024)          # 屏幕边上留多少
		var g := roundf(rect.size.y * 0.013)          # 格子之间留多少
		var inner := Rect2(Vector2(rect.position) + Vector2(m, m), Vector2(rect.size) - Vector2(m, m) * 2.0)
		var i := 0
		for p: Array in lay["panels"]:
			var x: float = (1.0 - p[0] - p[2]) if mirror else p[0]
			var r := Rect2(inner.position + Vector2(x, p[1]) * inner.size, Vector2(p[2], p[3]) * inner.size).grow(-g * 0.5)
			s["panels"].append(_make_panel(r, s["worlds"][p[4]], p[5] == "c", rect.size.y, i))
			i += 1
	_phase = "in"
	_pt = 0.0
	_t = 0.0


func _make_world(def: Array, with_hero: bool) -> Dictionary:
	var vp := SubViewport.new()
	vp.size = Vector2i(VW, VH)
	vp.disable_3d = true
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	vp.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	add_child(vp)
	var scene: Node = (load(def[0]) as PackedScene).instantiate()
	var chen: Node2D = scene.get_node_or_null("Chen")
	var x0 := _rng.randf_range(260.0, 700.0)
	if chen != null:
		chen.position.x = roundf(x0)
	vp.add_child(scene)
	var w := {"vp": vp, "scene": scene, "chen": chen, "hero": null, "x0": x0, "t": _rng.randf() * 100.0, "wait": 2.0, "dir": 0}
	for path: String in def[2]:
		var extra := scene.get_node_or_null(path)
		if extra != null:
			extra.process_mode = Node.PROCESS_MODE_DISABLED
			if extra is CanvasLayer:
				(extra as CanvasLayer).visible = false
			elif extra is CanvasItem:
				(extra as CanvasItem).visible = false
	if chen == null:
		return w
	chen.visible = false
	chen.process_mode = Node.PROCESS_MODE_DISABLED
	if with_hero:
		var ground: Callable = chen.ground_fn
		var hero: Node2D = _hero_script.new()
		hero.solid_fn = func(p: Vector2) -> bool: return p.y >= float(ground.call(p.x))
		hero.bounds = Vector2(x0 - 320.0, x0 + 320.0)
		hero.position = Vector2(x0, float(ground.call(x0)))
		hero.modulate = def[1]
		chen.add_sibling(hero)
		w["hero"] = hero
		w["wait"] = _rng.randf_range(1.5, 4.0)
	return w


func _make_panel(r: Rect2, w: Dictionary, close: bool, screen_h: float, order: int) -> Dictionary:
	# 整数倍放大：全景尽量把 480×270 用满；特写再大一倍多
	var k := maxi(1, ceili(maxf(r.size.x / VW, r.size.y / VH)))
	if close:
		k = maxi(k + 1, roundi(screen_h / 180.0))
	elif w["hero"] == null and r.size.x / r.size.y < 1.2 and r.size.y / float(k) > 200.0:
		k += 1                                     # 竖条、方格：别把整个高度都塞进去，近一点
	var size := (r.size / float(k)).floor() * float(k)
	var node := ColorRect.new()
	node.position = (r.position + (r.size - size) * 0.5).round()
	node.size = size
	node.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var mat := ShaderMaterial.new()
	mat.shader = _shader
	mat.set_shader_parameter("tex", (w["vp"] as SubViewport).get_texture())
	mat.set_shader_parameter("size_px", size)
	mat.set_shader_parameter("radius", roundf(screen_h * 0.011))
	mat.set_shader_parameter("fade", 0.0)
	node.material = mat
	add_child(node)
	var view := size / float(k)
	# 全景：地面落在格子下面四分之一多一点的地方；左右随便偏一点，两格看同一个场景时不至于一模一样
	var at := Vector2((VW - view.x) * _rng.randf_range(0.3, 0.7), clampf(GROUND + view.y * 0.2 - view.y, 0.0, VH - view.y)).round()
	if w["hero"] != null and not close:
		at.x = roundf((VW - view.x) * 0.5)
	return {"node": node, "mat": mat, "world": w, "close": close, "view": view, "at": at, "order": order, "snap": true}


func _process(delta: float) -> void:
	if _phase == "quit":
		return
	_armed += delta
	if _laid != get_window().size:
		_deal()
	_t += delta
	_pt += delta
	for s: Dictionary in _screens:
		for w: Dictionary in s["worlds"]:
			_run_world(w, delta)
		for p: Dictionary in s["panels"]:
			_run_panel(p, delta)
	var n := 0
	for s: Dictionary in _screens:
		n = maxi(n, s["panels"].size())
	var whole := FADE + 0.18 * n
	if _phase == "in" and _pt > whole:
		_phase = "show"
	elif _phase == "show" and _t > _cycle:
		_phase = "out"
		_pt = 0.0
	elif _phase == "out" and _pt > whole:
		_deal()


## 没人的场景：镜头很慢地左右挪。有主角：走一段、停一会儿、再走，镜头跟着
func _run_world(w: Dictionary, delta: float) -> void:
	var chen: Node2D = w["chen"]
	if chen == null:
		return
	w["t"] += delta
	var hero: Node2D = w["hero"]
	if hero == null:
		chen.position.x = w["x0"] + 46.0 * sin(w["t"] * 0.045)
		return
	w["wait"] -= delta
	if w["wait"] <= 0.0:
		if w["dir"] == 0:
			var off: float = hero.position.x - w["x0"]
			w["dir"] = -1 if off > 200.0 else (1 if off < -200.0 else (1 if _rng.randf() < 0.6 else -1))
			w["wait"] = _rng.randf_range(4.0, 9.0)
		else:
			w["dir"] = 0
			w["wait"] = _rng.randf_range(4.0, 10.0)
	hero.dir = w["dir"]
	chen.position.x = roundf(hero.position.x)
	chen.facing = hero.facing


func _run_panel(p: Dictionary, delta: float) -> void:
	var mat: ShaderMaterial = p["mat"]
	var view: Vector2 = p["view"]
	var at: Vector2 = p["at"]
	var hero: Node2D = p["world"]["hero"]
	if p["close"] and hero != null:
		# 特写：框住帽子到触手；跟得松一点，像手持的镜头
		var c: Vector2 = hero.get_global_transform_with_canvas().origin + Vector2(float(hero.facing) * view.x * 0.12, -30.0)
		var goal := (c - view * 0.5).clamp(Vector2.ZERO, Vector2(VW, VH) - view)
		at = goal if p["snap"] else at.lerp(goal, 1.0 - exp(-2.2 * delta))
		p["snap"] = false
		p["at"] = at
	var a := at.round()
	mat.set_shader_parameter("crop", Vector4(a.x / VW, a.y / VH, view.x / VW, view.y / VH))
	var f := 1.0
	var lag: float = 0.18 * p["order"]
	if _phase == "in":
		f = clampf((_pt - lag) / FADE, 0.0, 1.0)
	elif _phase == "out":
		f = 1.0 - clampf((_pt - lag) / FADE, 0.0, 1.0)
	mat.set_shader_parameter("fade", f * f * (3.0 - 2.0 * f))


func _input(e: InputEvent) -> void:
	if _keep or _phase == "quit":
		if e is InputEventKey and e.pressed and e.keycode == KEY_ESCAPE:
			get_tree().quit()
		return
	if _armed < 0.8:              # 刚起来时系统会补发一两个鼠标事件
		return
	if e is InputEventMouseMotion:
		_moved += (e as InputEventMouseMotion).relative.length()
		if _moved < 12.0:
			return
	elif not (e is InputEventKey or e is InputEventMouseButton or e is InputEventJoypadButton or e is InputEventScreenTouch):
		return
	_phase = "quit"
	get_tree().quit()
