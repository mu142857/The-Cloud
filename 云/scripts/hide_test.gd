extends Node
## 章鱼怪躲藏的独立试玩（2026-12-23）：scenes/hide_test.tscn，编辑器里打开按 F6，或
##   godot --path . scenes/hide_test.tscn
## 作者：「只要躲到没有人的地方，就可以直接躲起来，变成物品的颜色和样子……一个通用的算法」。
## 场地直接用七个现成的场景（一行没改），每换一个地方，能变的东西都是算法自己从主层贴图里认出来的。
##   ←→ / A D 走（Shift 快）；↓ / S / 空格 躲起来，再按一次或者一走就出来；1～7 换地方；- / = 窗口大小；Esc 缩到任务栏。
## 命令行（-- 后面）：--room=3  从第几个地方开始；--at=300  站在哪；--lang=zh/en/fr  这次用哪种语言；--scale=1～4  窗口倍数；
##   （有几个场景自己也认 --x / --qa / --shots，所以这里换了名字。）
##   --noguard  不放巡逻的人；--qa  在七个地方各躲几次，再测被看见 / 被追 / 躲开，打 HIDE_QA 后退出。
##   --film=目录 --every=6 --count=60 --do=hide@0.5,out@4,right@5,stop@6  按时间表操作并连拍（窗口在屏幕外）。

const OCTO := preload("res://scripts/octo.gd")
const GUARD := preload("res://scripts/hide_guard.gd")
## [场景, 开场站在哪, 巡逻的左右两头, 巡逻的人, 主层节点]
const ROOMS := [
	["res://scenes/snow_upper_test.tscn", 262, Vector2(420, 640), "postman"],
	["res://scenes/fungal_town_ruin_test.tscn", 200, Vector2(330, 560), "keeper"],
	["res://scenes/fungal_claude_test.tscn", 560, Vector2(700, 900), "postman"],
	["res://scenes/fungal_codex_test.tscn", 500, Vector2(620, 860), "keeper"],
	["res://scenes/canyon_test.tscn", 180, Vector2(300, 520), "keeper"],
	["res://scenes/forest_test.tscn", 600, Vector2(720, 900), "postman"],
	["res://scenes/city_test.tscn", 690, Vector2(800, 960), "keeper"],
]
const HINT := {
	"zh": "←→ 走   ↓ 躲起来   1~7 换地方",
	"en": "←→ move   ↓ hide   1-7 change place",
	"fr": "←→ marcher   ↓ se cacher   1-7 changer de lieu",
}
const HINT_IN := {
	"zh": "←→ 或 ↓ 出来",
	"en": "←→ or ↓ to come out",
	"fr": "←→ ou ↓ pour sortir",
}

var room := 0
var host: Node
var chen
var octo
var guard
var _scale := 2
var _hidden_win := false
var _no_guard := false
var _start_x := NAN
var _label: Label
var _press_t := 0.0


func _ready() -> void:
	GameSettings.load_and_apply()
	var args := OS.get_cmdline_user_args()
	var shots := ""
	var opt := {"every": 6, "count": 60, "do": ""}
	for a in args:
		if a.begins_with("--room="):
			room = clampi(int(a.trim_prefix("--room=")) - 1, 0, ROOMS.size() - 1)
		elif a.begins_with("--at="):
			_start_x = float(a.trim_prefix("--at="))
		elif a.begins_with("--scale="):
			_scale = clampi(int(a.trim_prefix("--scale=")), 1, 4)
		elif a.begins_with("--lang="):
			I18n.lang = a.trim_prefix("--lang=")
		elif a == "--noguard":
			_no_guard = true
		elif a.begins_with("--film="):
			shots = a.trim_prefix("--film=")
			_hidden_win = true
		elif a == "--hideqa":
			_hidden_win = true
		for k in ["every", "count", "do"]:
			if a.begins_with("--%s=" % k):
				opt[k] = a.trim_prefix("--%s=" % k)
	_window.call_deferred()
	var ui := CanvasLayer.new()
	ui.layer = 50
	add_child(ui)
	_label = Label.new()
	_label.theme = UITheme.get_theme()
	_label.add_theme_color_override("font_outline_color", Color("#14181c"))
	_label.add_theme_constant_override("outline_size", 2)
	_label.position = Vector2(8, 250)
	ui.add_child(_label)
	enter(room)
	if shots != "":
		_run_shots.call_deferred(shots, int(opt["every"]), int(opt["count"]), String(opt["do"]))
	if "--hideqa" in args:
		_qa.call_deferred()


func enter(i: int) -> void:
	room = i
	if host != null:
		host.free()
	var R: Array = ROOMS[i]
	host = (load(R[0]) as PackedScene).instantiate()
	chen = host.get_node("Chen")
	chen.position.x = R[1] if is_nan(_start_x) else _start_x
	_start_x = NAN
	add_child(host)
	move_child(host, 0)
	var main: Node = host.get_node("Main")
	for n in host.find_children("*Crowd*", "", true, false) + host.find_children("*Passer*", "", true, false):
		n.queue_free()                  # 城市：夜里没有人的街（有人的地方本来就躲不了）
	var spr: Sprite2D = main.get_node("Sprite")
	octo = OCTO.new()
	octo.chen = chen
	octo.src = spr.texture.get_image()
	if octo.src.is_compressed():
		octo.src.decompress()
	octo.src.convert(Image.FORMAT_RGBA8)
	octo.src_off = spr.position - (spr.region_rect.position if spr.region_enabled else Vector2.ZERO)
	octo.seen_fn = func() -> bool: return guard != null and guard.in_sight(octo.position.x)
	octo.watcher_fn = func() -> float: return guard.position.x if guard != null and absf(guard.position.x - octo.position.x) < 260.0 else NAN
	host.add_child(octo)
	host.move_child(octo, chen.get_index() + 1)
	guard = null
	if not _no_guard:
		guard = GUARD.new()
		guard.octo = octo
		guard.ground_fn = chen.ground_fn
		guard.sheet = load("res://art/characters/%s/%s.png" % [R[3], R[3]])
		guard.home = R[2]
		guard.position.x = (R[2] as Vector2).x + 60
		host.add_child(guard)
		host.move_child(guard, octo.get_index() + 1)


func _process(delta: float) -> void:
	var inside: bool = octo.state == octo.HIDDEN
	_label.text = (HINT_IN if inside else HINT).get(I18n.lang, HINT["en"])
	_press_t += delta
	# 伪装着的时候一按左右就出来（按住 0.15 秒，免得刚松手的键误触）
	if inside and _press_t > 0.4 and (Input.is_action_pressed("ui_left") or Input.is_action_pressed("ui_right") or Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_D)):
		octo.come_out()


func toggle() -> void:
	_press_t = 0.0
	if octo.state == octo.FREE:
		octo.hide_now()
	elif octo.state == octo.HIDDEN:
		octo.come_out()


func _input(event: InputEvent) -> void:
	var ke := event as InputEventKey
	if ke == null or not ke.pressed or ke.echo:
		return
	match ke.keycode:
		KEY_DOWN, KEY_S, KEY_SPACE:
			toggle()
			get_viewport().set_input_as_handled()
		KEY_MINUS, KEY_KP_SUBTRACT:
			_scale = maxi(1, _scale - 1)
			_window()
		KEY_EQUAL, KEY_KP_ADD:
			_scale = mini(4, _scale + 1)
			_window()
		KEY_ESCAPE:
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_MINIMIZED)
		_:
			if ke.keycode >= KEY_1 and ke.keycode < KEY_1 + ROOMS.size():
				enter(ke.keycode - KEY_1)


## 和偷窃试玩一样：左下角小窗口、置顶，不改玩家的设置
func _window() -> void:
	if Engine.is_embedded_in_editor() or DisplayServer.get_name() == "headless":
		return
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
	var size := Vector2i(480, 270) * _scale
	DisplayServer.window_set_size(size)
	if _hidden_win:
		DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS, true)
		DisplayServer.window_set_position(Vector2i(-6000, -6000))
		return
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_ALWAYS_ON_TOP, true)
	var scr := DisplayServer.screen_get_usable_rect(DisplayServer.window_get_current_screen())
	DisplayServer.window_set_position(Vector2i(scr.position.x + 24, scr.end.y - size.y - 24))


# ===================================================================== QA
func _run_shots(dir: String, every: int, count: int, plan: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var todo: Array = []
	for s in plan.split(",", false):
		todo.append([float(s.get_slice("@", 1)), s.get_slice("@", 0)])
	var t := 0.0
	var f := 0
	var n := 0
	while n < count:
		await get_tree().process_frame
		t += get_process_delta_time()
		while todo.size() > 0 and t >= todo[0][0]:
			var what: String = todo.pop_front()[1]
			match what:
				"hide", "out":
					toggle()
				"left", "right":
					chen.auto_dir = -1.0 if what == "left" else 1.0
				"stop":
					chen.auto_dir = 0.0
				_:
					if what.begins_with("room"):
						enter(int(what.trim_prefix("room")) - 1)
		if f % every == 0:
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("%s/s%03d.png" % [dir, n])
			n += 1
		f += 1
	get_tree().quit()


func _wait(sec: float) -> void:
	await get_tree().create_timer(sec).timeout


func _qa() -> void:
	var bad := 0
	for i in ROOMS.size():
		_no_guard = true
		enter(i)
		var w: int = octo.src.get_width()
		var kinds := {"prop": 0, "ground": 0}
		for k in 12:
			chen.position.x = roundf(w * (k + 0.5) / 12.0)
			await _wait(0.05)
			var t0 := Time.get_ticks_usec()
			octo.hide_now()
			var ms := (Time.get_ticks_usec() - t0) / 1000.0
			var u: Rect2i = (octo.last["img"] as Image).get_used_rect()
			kinds[octo.last["kind"]] += 1
			if u.size.x > 58 or u.size.y > 50 or u.size.x < 4 or u.size.y < 5:
				bad += 1
				print("HIDE_QA 大小不对 room=%d x=%d %s" % [i + 1, chen.position.x, u])
			if u.end.y != octo.MIMIC.FY + 1:
				bad += 1
				print("HIDE_QA 没踩在地上 room=%d x=%d %s" % [i + 1, chen.position.x, u])
			if k == 0:
				await _wait(1.3)
				if octo.state != octo.HIDDEN:
					bad += 1
					print("HIDE_QA 没变完 room=%d" % (i + 1))
				octo.come_out()
				await _wait(0.8)
				if octo.state != octo.FREE or not chen.input_enabled:
					bad += 1
					print("HIDE_QA 没恢复 room=%d" % (i + 1))
			else:
				octo.state = octo.FREE
				octo._tuck()
				chen.input_enabled = true
			if ms > 200.0:
				print("HIDE_QA 慢 room=%d x=%d %.0f ms" % [i + 1, chen.position.x, ms])
		print("HIDE_QA room=%d 变成东西 %d 次，变成地面 %d 次" % [i + 1, kinds["prop"], kinds["ground"]])
	# 有人的情况
	_no_guard = false
	enter(0)
	var got := [0]
	guard.caught.connect(func(): got[0] += 1)
	guard._x = chen.position.x + 60
	guard.facing = -1
	guard.home = Vector2(chen.position.x - 100, chen.position.x + 100)
	await _wait(0.1)
	octo.hide_now()
	await _wait(1.3)
	var a: bool = octo.state == octo.FREE and guard.state in [guard.ALERT, guard.CHASING, guard.STUNNED]
	await _wait(1.5)
	var b: bool = got[0] >= 1
	guard._x = chen.position.x + 230      # 跑出视线再躲
	guard._go(guard.CHASING)
	octo.hide_now()
	await _wait(1.2)
	var c: bool = octo.state == octo.HIDDEN
	var n: int = got[0]
	await _wait(9.0)                      # 他走过来找、从面前走过去，认不出
	var d: bool = octo.state == octo.HIDDEN and got[0] == n and guard.state in [guard.PATROL, guard.REST, guard.SEARCH]
	print("HIDE_QA 被看着躲不成=%s 追上=%s 视线外躲成=%s 走过认不出=%s" % [a, b, c, d])
	print("HIDE_QA ", "PASS" if bad == 0 and a and b and c and d else "FAIL")
	get_tree().quit(0 if bad == 0 and a and b and c and d else 1)
