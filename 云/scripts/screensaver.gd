extends Control
## 漫画分镜屏保（2026-12-24，12-25 改成十多格）：scenes/screensaver.tscn。
## 作者 12-24：「我特别喜欢这种漫画是风格分镜，然后有不同的场景和角色在屏幕动，有没有可能把把我的整个屏幕换成这样风格的
## 漫画分镜屏保，目前游戏里面已经有足够多的场景了，角色要么就是这个主角，要么就是没有人，场景待机就可以」。
## 作者 12-25：「只有一个屏幕有小人，但是可以是小人从一个地方走了一段时间以后，到达另一个框，框可以多一点……
## 可以放十多个框了，所有的场景都可以在里面」（格子大小照他截图里聊天中间那张图：1080 的屏幕上大约 536×335）。
##
## 怎么做的：
##   每个场景（SCENES 里列的小样场景，原样实例化，不抄不改）放进一个 480×270 的 SubViewport 里自己跑。
##   一格 = 从一个场景的画面里裁一块，按整数倍硬边放大，切圆角（screensaver_panel.gdshader）。一格一个场景。
##   版式是现排的：一行一行排，行高、每格宽度都随机一点，所以大小不一、上下错开。1080 的屏幕大约 3 行 13 格。
##   场景里原来的晨藏起来、停掉，只留着当「镜头看哪」的那个点，很慢地左右挪。
##   主角全屏幕只有一个，直接用 scripts/hero.gd（以后主角换画法，这里跟着变）：从一格的边上走进来，走到中间可能停一会儿，
##   从另一边走出去，然后出现在这一行的下一格里接着走；走到行尾换一行。分支上没有 hero.gd 时就没有人，不报错。
##   隔 CYCLE 秒、等主角走出格子以后换一次版式和场景。多块屏幕时窗口铺满所有屏幕，每块屏幕各排一版，主角还是只有一个。
##
## 当 Windows 屏保用：导出预设「Windows 屏保」（带 screensaver 特性，project.godot 里 run/main_scene.screensaver 指到这里），
## 导出的 exe 改名 .scr。Windows 传的参数：/s 正常放；/p 是设置窗口里的小预览，/c 是「设置」按钮，这两种直接退出。
## 动鼠标、点鼠标、按任何键退出。
##
## 命令行（-- 后面）：--keep  动鼠标按键都不退出（看效果、录样片用）；--cycle=20  几秒换一次；--seed=3；
##   --size=1920x1080  窗口大小（要带 --keep）；--all  每个场景一格（检查用）；--fps  每 5 秒打一次帧率；--only=river,underwater  只放这几个场景（检查用）。
## 录样片：godot --path . --write-movie out.avi --fixed-fps 20 --quit-after 600 res://scenes/screensaver.tscn -- --keep

const BG := Color(0.09, 0.09, 0.1)
const VW := 480
const VH := 270
const GROUND := 229.0
const FADE := 0.7

## 场景、主角站进去时染的颜色（主角的图是峡谷白天的颜色，暗的场景里压一压）、要藏掉的节点（别的人和动物、跟着晨的影子和气泡）。
## 最后一项是主角的场景光用哪一套（data/hero_light.json，见 hero.gd 的 light_for）：先按场景名（文件名去掉 _test）找，没有再按这一项找；
## 都没有就退回前面那个染色。
## 前 13 个是横着走的小样（有 Chen 节点和 ground_fn，主角能进去走）；后面是带门和楼梯的街区，只当风景。
## 街区里画着居民的四个没放（snow_spindle、snow_orefold、snow_quarters、fungal_weighhouse）：人是画在图里的，藏不掉。
const SCENES := [
	["res://scenes/canyon_test.tscn", Color(1, 1, 1), [], "canyon"],
	["res://scenes/canyon_slot_test.tscn", Color(0.9, 0.86, 0.9), [], "canyon"],
	["res://scenes/snowfield_test.tscn", Color(0.9, 0.88, 0.98), [], "snowfield"],
	["res://scenes/snowfield_icefall_test.tscn", Color(0.9, 0.88, 0.98), [], "snowfield"],
	["res://scenes/snow_upper_test.tscn", Color(0.9, 0.88, 0.98), [], "snowfield"],
	["res://scenes/fungal_claude_test.tscn", Color(0.97, 0.9, 0.97), [], "fungal"],
	["res://scenes/fungal_codex_test.tscn", Color(0.97, 0.9, 0.97), ["FootShadow"], "fungal"],
	["res://scenes/fungal_town_ruin_test.tscn", Color(0.97, 0.9, 0.97), ["FootShadow"], "fungal"],
	["res://scenes/cloud_test.tscn", Color(0.7, 0.58, 0.74), [], "cloud"],
	["res://scenes/forest_test.tscn", Color(0.42, 0.55, 0.52), ["Deer", "Snake"], "forest"],
	["res://scenes/river_test.tscn", Color(0.42, 0.5, 0.68), [], "river"],
	["res://scenes/underwater_test.tscn", Color(0.36, 0.52, 0.64), ["ChenBubbles"], "underwater"],
	["res://scenes/city_test.tscn", Color(0.45, 0.5, 0.55), ["Far/Crowd", "MidFar/Crowd", "Mid/Crowd", "Main/CrowdBack", "Main/CrowdMid", "MainNear/Crowd", "Passers"], "city"],
	["res://scenes/canyon_foldshore_test.tscn", Color(1, 1, 1), [], ""],
	["res://scenes/canyon_colorhouse_test.tscn", Color(1, 1, 1), [], ""],
	["res://scenes/canyon_windstairs_test.tscn", Color(1, 1, 1), [], ""],
	["res://scenes/fungal_bellworks_test.tscn", Color(1, 1, 1), [], ""],
	["res://scenes/fungal_dropwell_test.tscn", Color(1, 1, 1), [], ""],
	["res://scenes/fungal_raftloft_test.tscn", Color(1, 1, 1), [], ""],
	["res://scenes/snow_fan_test.tscn", Color(1, 1, 1), [], ""],
	["res://scenes/snow_heat_test.tscn", Color(1, 1, 1), [], ""],
	["res://scenes/snow_power_test.tscn", Color(1, 1, 1), [], ""],
	["res://scenes/snow_stair_test.tscn", Color(1, 1, 1), [], ""],
	["res://scenes/snow_waste_test.tscn", Color(1, 1, 1), [], ""],
	["res://scenes/snow_deepvein_test.tscn", Color(1, 1, 1), [], ""],
	["res://scenes/snow_solarium_test.tscn", Color(1, 1, 1), [], ""],
]

var _rng := RandomNumberGenerator.new()
var _keep := false
var _cycle := 150.0
var _fps := false
var _pick := PackedStringArray()
var _size := Vector2i.ZERO
var _all := false
var _screens: Array = []       # 每块屏幕：{rect, worlds, panels}
var _t := 0.0
var _phase := "in"             # in 出现 / show / out 收起
var _pt := 0.0
var _moved := 0.0
var _armed := 0.0
var _hero_script: Script
var _shader: Shader = preload("res://scripts/screensaver_panel.gdshader")
var _bag: Array = []
var _hero: Node2D
var _hero_panel: Dictionary = {}
var _hero_dir := 1
var _hero_wait := 3.0
var _hero_stop := -1.0
var _hero_pause := 0.0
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
		elif a == "--fps":
			_fps = true
		elif a.begins_with("--only="):
			_pick = a.trim_prefix("--only=").split(",")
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
		_screens.append({"rect": r, "worlds": [], "panels": []})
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
		if not _pick.is_empty():                      # 检查用：只放点名的这几个
			_bag = _bag.filter(func(d: Array) -> bool: return _pick.has((d[0] as String).get_file().get_basename().trim_suffix("_test")))
		for i in range(_bag.size() - 1, 0, -1):
			var j := _rng.randi_range(0, i)
			var tmp = _bag[i]
			_bag[i] = _bag[j]
			_bag[j] = tmp
	return _bag.pop_back()


## 一块屏幕排成几行几格：每格 [x, y, 宽, 高]，都是占屏幕的几分之几
func _layout(size: Vector2) -> Array:
	var out := []
	if _all:
		var cols := ceili(sqrt(float(SCENES.size())))
		var rows_n := ceili(SCENES.size() / float(cols))
		for i in SCENES.size():
			out.append([(i % cols) / float(cols), (i / cols) / float(rows_n), 1.0 / cols, 1.0 / rows_n, i / cols])
		return out
	var rows := maxi(2, roundi(3.0 * size.y / size.x * 16.0 / 9.0))
	var hs := []
	var sum := 0.0
	for r in rows:
		hs.append(_rng.randf_range(0.85, 1.2))
		sum += hs[r]
	var y := 0.0
	var last_n := 0
	for r in rows:
		var h: float = hs[r] / sum
		# 一行几格：格子平均宽高比 1.5 左右；相邻两行格数不一样，竖缝才错得开
		var n := maxi(2, roundi(size.x / (size.y * h * 1.45) + _rng.randf_range(-0.6, 0.6)))
		if n == last_n:
			n += 1 if _rng.randf() < 0.5 or n <= 2 else -1
		last_n = n
		var ws := []
		var wsum := 0.0
		for i in n:
			ws.append(_rng.randf_range(1.0, 2.3) if _rng.randf() < 0.75 else _rng.randf_range(0.75, 1.0))
			wsum += ws[i]
		var x := 0.0
		for i in n:
			var w: float = ws[i] / wsum
			out.append([x, y, w, h, r])
			x += w
		y += h
	return out


## 给每块屏幕换一版：收掉旧的，排格子，每格起一个场景
func _deal() -> void:
	_laid = get_window().size
	_drop_hero()
	_bag.clear()
	for s: Dictionary in _screens:
		for p: Dictionary in s["panels"]:
			(p["node"] as Node).queue_free()
		for w: Dictionary in s["worlds"]:
			(w["vp"] as Node).queue_free()
		s["panels"] = []
		s["worlds"] = []
		var rect := _rect_of(s)
		var m := roundf(rect.size.y * 0.02)           # 屏幕边上留多少
		var g := roundf(rect.size.y * 0.012)          # 格子之间留多少
		var inner := Rect2(Vector2(rect.position) + Vector2(m, m), Vector2(rect.size) - Vector2(m, m) * 2.0)
		var i := 0
		if _all:
			_bag = SCENES.duplicate()
			_bag.reverse()
		for p: Array in _layout(inner.size):
			var r := Rect2(inner.position + Vector2(p[0], p[1]) * inner.size, Vector2(p[2], p[3]) * inner.size).grow(-g * 0.5)
			var w := _make_world(_draw_scene())
			s["worlds"].append(w)
			var panel := _make_panel(r, w, rect.size.y, i)
			panel["row"] = p[4]
			panel["screen"] = _screens.find(s)
			s["panels"].append(panel)
			i += 1
	_phase = "in"
	_pt = 0.0
	_t = 0.0
	_hero_wait = FADE + 2.5


func _make_world(def: Array) -> Dictionary:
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
	var w := {"vp": vp, "scene": scene, "chen": chen, "tint": def[1], "room": (def[0] as String).get_file().get_basename().trim_suffix("_test"), "env": def[3], "x0": x0, "t": _rng.randf() * 100.0, "ground": Callable()}
	for path: String in def[2]:
		_hide(scene.get_node_or_null(path))
	if chen != null:
		w["ground"] = chen.ground_fn
		_hide(chen)
	else:
		# 带门和楼梯的街区：晨是脚本自己建的一张图，头顶的提示也是；都藏掉，镜头就停在开场的地方
		for k: String in ["chen", "marker"]:
			var n = scene.get(k)
			if n is Node:
				_hide(n)
		scene.set_process_input(false)
		scene.set_process_unhandled_input(false)
		scene.set_process_unhandled_key_input(false)
	return w


func _hide(n: Node) -> void:
	if n == null:
		return
	n.process_mode = Node.PROCESS_MODE_DISABLED
	if n is CanvasLayer:
		(n as CanvasLayer).visible = false
	elif n is CanvasItem:
		(n as CanvasItem).visible = false


func _make_panel(r: Rect2, w: Dictionary, screen_h: float, order: int) -> Dictionary:
	# 整数倍放大：1080 的屏幕放大 2 倍；窄的格子再大一倍，看得近一点
	var k := maxi(1, roundi(screen_h / 540.0))
	if not _all and r.size.x / r.size.y < 1.15:
		k += 1
	k = maxi(k, ceili(maxf(r.size.x / VW, r.size.y / VH)))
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
	# 地面落在格子下面五分之一多一点的地方；左右随便偏一点
	var at := Vector2((VW - view.x) * _rng.randf_range(0.15, 0.85), clampf(GROUND + view.y * 0.22 - view.y, 0.0, VH - view.y)).round()
	if not (w["ground"] as Callable).is_valid():
		at.y = roundf((VH - view.y) * _rng.randf_range(0.3, 0.7))      # 街区：路不一定在底下，取中间一块
	if _all:                                      # 检查用：整个画面都看
		at = Vector2.ZERO
		view = Vector2(VW, VH)
	mat.set_shader_parameter("crop", Vector4(at.x / VW, at.y / VH, view.x / VW, view.y / VH))
	return {"node": node, "mat": mat, "world": w, "view": view, "at": at, "order": order, "rect": Rect2(node.position, size)}


func _process(delta: float) -> void:
	if _phase == "quit":
		return
	_armed += delta
	if _laid != get_window().size:
		_deal()
	_t += delta
	_pt += delta
	if _fps and Engine.get_process_frames() % 300 == 0:
		print("SCREENSAVER_FPS %.1f" % Engine.get_frames_per_second())
	var n := 0
	for s: Dictionary in _screens:
		for w: Dictionary in s["worlds"]:
			var chen: Node2D = w["chen"]
			if chen != null:                      # 镜头很慢地左右挪
				w["t"] += delta
				chen.position.x = w["x0"] + 40.0 * sin(w["t"] * 0.04)
		n = maxi(n, s["panels"].size())
	var whole := FADE + 0.07 * n
	var f_in := _phase == "in"
	if _phase != "show":
		for s: Dictionary in _screens:
			for p: Dictionary in s["panels"]:
				var f := clampf((_pt - 0.07 * p["order"]) / FADE, 0.0, 1.0)
				f = f * f * (3.0 - 2.0 * f)
				(p["mat"] as ShaderMaterial).set_shader_parameter("fade", f if f_in else 1.0 - f)
	if _phase == "in" and _pt > whole:
		_phase = "show"
	elif _phase == "show":
		_run_hero(delta)
		if _t > _cycle and _hero == null:
			_phase = "out"
			_pt = 0.0
	elif _phase == "out" and _pt > whole:
		_deal()


## ---------- 主角：全屏幕只有一个，从一格走到下一格 ----------

func _drop_hero() -> void:
	if _hero != null:
		_hero.queue_free()
	_hero = null
	_hero_panel = {}


## 能走人的格子（场景有地面）
func _walkable() -> Array:
	var out := []
	for s: Dictionary in _screens:
		for p: Dictionary in s["panels"]:
			if (p["world"]["ground"] as Callable).is_valid():
				out.append(p)
	return out


## 下一格：同一块屏幕同一行里，顺着走的方向最近的那格；走到行尾就换一行（有时掉头）
func _next_panel() -> Dictionary:
	var all := _walkable()
	if all.is_empty():
		return {}
	if _hero_panel.is_empty():
		return all[_rng.randi_range(0, all.size() - 1)]
	var best := {}
	var cx: float = (_hero_panel["rect"] as Rect2).get_center().x
	for p: Dictionary in all:
		if p["screen"] != _hero_panel["screen"] or p["row"] != _hero_panel["row"] or p == _hero_panel:
			continue
		var d: float = ((p["rect"] as Rect2).get_center().x - cx) * _hero_dir
		if d > 0.0 and (best.is_empty() or d < best["d"]):
			best = {"p": p, "d": d}
	if not best.is_empty():
		return best["p"]
	var others := all.filter(func(p: Dictionary) -> bool: return p["screen"] != _hero_panel["screen"] or p["row"] != _hero_panel["row"])
	if others.is_empty():
		others = all
	if _rng.randf() < 0.35:
		_hero_dir = -_hero_dir
	# 换行以后从那一行的头上进：顺着走的方向最靠后的那格
	var pick: Dictionary = others[_rng.randi_range(0, others.size() - 1)]
	for p: Dictionary in others:
		if p["screen"] == pick["screen"] and p["row"] == pick["row"] and ((p["rect"] as Rect2).position.x - (pick["rect"] as Rect2).position.x) * _hero_dir < 0.0:
			pick = p
	return pick


## 这一格现在看到的是世界里的哪一段（左、右）
func _span(p: Dictionary) -> Vector2:
	var vp: SubViewport = p["world"]["vp"]
	var left: float = (vp.canvas_transform.affine_inverse() * Vector2(p["at"])).x
	return Vector2(left, left + (p["view"] as Vector2).x)


func _run_hero(delta: float) -> void:
	if _hero_script == null:
		return
	if _hero == null:
		_hero_wait -= delta
		if _hero_wait > 0.0 or _t > _cycle:
			return
		var p := _next_panel()
		if p.is_empty():
			return
		_hero_panel = p
		var w: Dictionary = p["world"]
		var ground: Callable = w["ground"]
		var span := _span(p)
		var x := span.x - 46.0 if _hero_dir > 0 else span.y + 46.0
		_hero = _hero_script.new()
		_hero.solid_fn = func(q: Vector2) -> bool: return q.y >= float(ground.call(q.x))
		_hero.position = Vector2(x, float(ground.call(x)))
		var lit := {}
		if _hero.has_method("set_light"):
			lit = _hero_script.light_for(w["room"], w["env"])
		if lit.is_empty():
			_hero.modulate = w["tint"]
		_hero.facing = _hero_dir
		(w["chen"] as Node2D).add_sibling(_hero)
		if not lit.is_empty():
			_hero.set_light(lit)
		_hero.dir = _hero_dir
		# 多半会在格子中间某处停一会儿，东张西望，再接着走
		_hero_stop = _rng.randf_range(0.3, 0.7) if _rng.randf() < 0.7 else -1.0
		_hero_pause = 0.0
		return
	var sp := _span(_hero_panel)
	var along: float = (_hero.position.x - sp.x) / (sp.y - sp.x)
	if _hero_dir < 0:
		along = 1.0 - along
	if _hero_pause > 0.0:
		_hero_pause -= delta
		_hero.dir = 0 if _hero_pause > 0.0 else _hero_dir
	elif _hero_stop > 0.0 and along >= _hero_stop:
		_hero_stop = -1.0
		_hero_pause = _rng.randf_range(3.0, 7.0)
		_hero.dir = 0
	else:
		_hero.dir = _hero_dir
	if _hero.position.x < sp.x - 60.0 or _hero.position.x > sp.y + 60.0:
		_hero.queue_free()
		_hero = null
		_hero_wait = _rng.randf_range(0.4, 1.2)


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
