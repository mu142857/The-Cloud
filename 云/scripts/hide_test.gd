extends Node
## 章鱼怪躲藏的独立试玩（2026-12-23）：scenes/hide_test.tscn，编辑器里打开按 F6，或
##   godot --path . scenes/hide_test.tscn
## 作者：「只要躲到没有人的地方，就可以直接躲起来，变成物品的颜色和样子……一个通用的算法」。
## 场地直接用七个现成的场景（一行没改），每换一个地方，能变的东西都是算法自己从主层贴图里认出来的。
##   ←→ / A D 走（Shift 快）；空格 / Z / K 跳（松手早跳得低）；↓ / S 躲起来，再按一次或者一走就出来；1～8 换地方；
##   - / = 窗口大小；Esc 缩到任务栏。
## 第 8 个地方是坡：现成的七个场景都是平地（最陡 5°），看不出爬坡，所以把红土峡谷那张主层图一列一列往上挪，拼出一个
##   15° → 30° → 平顶 → 30° → 15° 的土坡（_hill()，运行时现拼，不存图）。
## 命令行（-- 后面）：--room=3  从第几个地方开始；--at=300  站在哪；--lang=zh/en/fr  这次用哪种语言；--scale=1～4  窗口倍数；
##   （有几个场景自己也认 --x / --qa / --shots，所以这里换了名字。）
##   --noguard  不放巡逻的人；--qa  在七个地方各躲几次，再测跳、坡、被看见 / 被追 / 躲开，打 HIDE_QA 后退出（参数写 --hideqa；
##              只测一部分：--hideqa=rooms,jump,slope,air,guard 里挑）。
##   --film=目录 --every=6 --count=60 --do=hide@0.5,out@4,right@5,jump@5.5,drop@5.8,stop@6  按时间表操作并连拍（窗口在屏幕外）。

##   --trace=目录 --do=…  不开窗口也能看动作：headless 跑一遍时间表，每一帧她在哪、是第几帧图、镜头在哪记到 目录/trace.json，
##              主层图存成 目录/main.png；tools/octo_art.py --preview 拿去拼 GIF。时间表里再加一个 quit@秒。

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
	["res://scenes/canyon_test.tscn", 180, Vector2(700, 900), "keeper"],
]
const HILL := 7                     # 哪一个地方是坡
## 坡：[从 x 到 x, 度数]，正 = 往右是上坡
const HILL_PARTS := [[250, 320, 15.0], [320, 420, 30.0], [500, 600, -30.0], [600, 670, -15.0]]
const HINT := {
	"zh": "←→ 走   空格 跳   ↓ 躲起来   1~8 换地方",
	"en": "←→ move   Space jump   ↓ hide   1-8 change place",
	"fr": "←→ marcher   Espace sauter   ↓ se cacher   1-8 changer de lieu",
}
const HINT_IN := {
	"zh": "←→ 或 ↓ 出来",
	"en": "←→ or ↓ to come out",
	"fr": "←→ ou ↓ pour sortir",
}

const JUMP_KEYS := [KEY_SPACE, KEY_Z, KEY_K]

var room := 0
var host: Node
var chen
var octo
var guard
var _scale := 2
var _hidden_win := false
var _qa_parts := "-"                # "-" 不测；"" 全测；"rooms,jump,slope,air,guard" 里挑几样
var _no_guard := false
var _start_x := NAN
var _label: Label
var _press_t := 0.0
var _let_go := false          # 躲起来以后方向键松开过没有


func _ready() -> void:
	GameSettings.load_and_apply()
	var args := OS.get_cmdline_user_args()
	var shots := ""
	var trace := ""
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
		elif a.begins_with("--trace="):
			trace = a.trim_prefix("--trace=")
		elif a == "--hideqa" or a.begins_with("--hideqa="):
			_hidden_win = true
			_qa_parts = a.trim_prefix("--hideqa").trim_prefix("=")
		for k in ["every", "count", "do"]:
			if a.begins_with("--%s=" % k):
				opt[k] = a.trim_prefix("--%s=" % k)
	InputMap.action_erase_events("ui_accept")     # 好几个场景自己把空格当「自动走」（展示模式），这里空格是跳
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
	if trace != "":
		_run_trace.call_deferred(trace, String(opt["do"]))
	if _qa_parts != "-":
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
	if i == HILL:
		_hill(spr)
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


## 每一列往上抬多少（960 宽一圈）
func _hill_lift() -> PackedFloat32Array:
	var up := PackedFloat32Array()
	up.resize(960)
	var h := 0.0
	for x in 960:
		var k := 0.0
		for s in range(-10, 11):              # 坡和平地之间磨圆一点
			for p: Array in HILL_PARTS:
				if x + s >= p[0] and x + s < p[1]:
					k += tan(deg_to_rad(p[2])) / 21.0
		h += k
		up[x] = h
	return up


func _hill(spr: Sprite2D) -> void:
	var up := _hill_lift()
	var im := spr.texture.get_image()
	if im.is_compressed():
		im.decompress()
	im.convert(Image.FORMAT_RGBA8)
	var out := Image.create_empty(im.get_width(), im.get_height(), false, Image.FORMAT_RGBA8)
	var hh := im.get_height()
	for x in im.get_width():
		var d := int(roundf(up[x % 960]))
		for y in hh:
			var sy := y + d
			if sy >= hh:                      # 底下空出来的：岩层对折着往下铺
				sy = hh - 1 - (sy - hh) % 30 if (sy - hh) / 30 % 2 == 0 else hh - 30 + (sy - hh) % 30
			out.set_pixel(x, y, im.get_pixel(x, sy))
	spr.texture = ImageTexture.create_from_image(out)
	var flat: Callable = chen.ground_fn
	chen.ground_fn = func(x: float) -> float: return float(flat.call(x)) - up[posmod(int(roundf(x)), 960)]
	chen._snap()
	host.get_node("Sand").visible = false     # 贴地的风沙不认识坡


func _process(delta: float) -> void:
	var inside: bool = octo.state == octo.HIDDEN
	_label.text = (HINT_IN if inside else HINT).get(I18n.lang, HINT["en"])
	_press_t += delta
	# 伪装着的时候一按左右就出来。跑着躲进来、方向键还没松的不算：得先松开，再按一下
	var dir := Input.is_action_pressed("ui_left") or Input.is_action_pressed("ui_right") or Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_D)
	if octo.state == octo.FREE:
		_let_go = false
	elif not dir:
		_let_go = true
	elif inside and _let_go and _press_t > 0.4:
		octo.come_out()


func toggle() -> void:
	_press_t = 0.0
	if octo.state == octo.FREE:
		octo.hide_now()
	elif octo.state == octo.HIDDEN:
		octo.come_out()


func _input(event: InputEvent) -> void:
	var ke := event as InputEventKey
	if ke == null or ke.echo:
		return
	if ke.keycode in JUMP_KEYS:
		if ke.pressed:
			octo.jump_press()
		else:
			octo.jump_release()
		get_viewport().set_input_as_handled()
		return
	if not ke.pressed:
		return
	match ke.keycode:
		KEY_DOWN, KEY_S:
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
			_act(todo.pop_front()[1])
		if f % every == 0:
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("%s/s%03d.png" % [dir, n])
			n += 1
		f += 1
	get_tree().quit()


func _act(what: String) -> void:
	match what:
		"hide", "out":
			toggle()
		"left", "right":
			chen.auto_dir = -1.0 if what == "left" else 1.0
		"fast", "slow":                        # 按住 / 松开 Shift
			_tap(KEY_SHIFT, what == "fast")
		"jump":
			octo.jump_press()
		"drop":
			octo.jump_release()
		"stop":
			chen.auto_dir = 0.0
		_:
			if what.begins_with("room"):
				enter(int(what.trim_prefix("room")) - 1)


func _run_trace(dir: String, plan: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	octo.src.save_png(dir + "/main.png")
	var todo: Array = []
	for s in plan.split(",", false):
		todo.append([float(s.get_slice("@", 1)), s.get_slice("@", 0)])
	var t := 0.0
	var rows: Array = []
	var fakes := {}
	while todo.size() > 0:
		await get_tree().process_frame
		t += get_process_delta_time()
		while todo.size() > 0 and t >= todo[0][0]:
			_act(todo.pop_front()[1])
		var fake := ""
		if octo._fake.visible:                 # 伪装的图也存下来
			var tex: Texture2D = octo._fake.texture
			if not fakes.has(tex):
				fakes[tex] = "fake%d.png" % fakes.size()
				tex.get_image().save_png(dir + "/" + fakes[tex])
			fake = fakes[tex]
		rows.append([octo.position.x, octo.position.y, octo.frame, chen.facing, host.get_node("Camera").position.x, fake])
	var f := FileAccess.open(dir + "/trace.json", FileAccess.WRITE)
	f.store_string(JSON.stringify({"dt": get_process_delta_time(), "rows": rows}))
	f.close()
	get_tree().quit()


func _wait(sec: float) -> void:
	await get_tree().create_timer(sec).timeout


func _tap(code: Key, down: bool) -> void:
	var e := InputEventKey.new()
	e.keycode = code
	e.physical_keycode = code
	e.pressed = down
	Input.parse_input_event(e)


## 真的按键：按住 → 跑着的时候按 S，人要停在原地蜷起来、一直躲着；松手再按 S 出来，也不许自己走
func _qa_drift(i: int) -> int:
	var bad := 0
	chen.position.x = ROOMS[i][1]
	await _wait(0.1)
	_tap(KEY_RIGHT, true)
	await _wait(0.6)
	var ran: float = chen.position.x - float(ROOMS[i][1])
	for step: String in ["躲", "出来", "再躲"]:
		if step == "出来":
			_tap(KEY_RIGHT, false)
			await _wait(0.3)
		var x0: float = chen.position.x
		_tap(KEY_S, true)
		await _wait(0.05)
		_tap(KEY_S, false)
		await _wait(1.6)
		var want: int = octo.FREE if step == "出来" else octo.HIDDEN
		if absf(chen.position.x - x0) > 3.0 or octo.state != want or ran < 20.0:
			bad += 1
			print("HIDE_QA 漂移 room=%d %s：先跑了 %d，按 S 后又挪了 %d 像素，状态 %d（应该 %d）" % [i + 1, step, ran, chen.position.x - x0, octo.state, want])
	_tap(KEY_RIGHT, true)               # 松过手再按方向键：要能出来接着走
	await _wait(1.2)
	if octo.state != octo.FREE or chen._vel < 100.0:
		bad += 1
		print("HIDE_QA 按方向键没出来 room=%d 状态 %d" % [i + 1, octo.state])
	_tap(KEY_RIGHT, false)
	await _wait(0.4)
	return bad


## 按住 key 多久 → {top 最高, sec 从按下到落地, frames 依次放了哪些帧, floor 有没有钻到地里, hid 空中按 S 躲成了没有}
func _qa_leap(key: Key, hold: float) -> Dictionary:
	var r := {"top": 0.0, "sec": 0.0, "frames": [], "floor": true, "hid": false, "short": 0}
	var t := 0.0
	var since := 0.0
	var asked := false
	_tap(key, true)
	while t < 2.0:
		await get_tree().process_frame
		var d := get_process_delta_time()
		t += d
		since += d
		if t >= hold and hold > 0.0:
			_tap(key, false)
			hold = 0.0
		r["top"] = maxf(r["top"], octo.height())
		if octo.height() < 0.0:
			r["floor"] = false
		if r["frames"].is_empty() or r["frames"][-1] != octo.frame:
			if r["frames"].size() > 1 and since < 0.099 - d and octo.jump == octo.AIR:
				r["short"] += 1                 # 有一帧没放满 100ms（落地那一下除外）
			r["frames"].append(octo.frame)
			since = 0.0
		if octo.airborne() and not asked and octo.height() > 5.0:
			asked = true
			_tap(KEY_S, true)
			await get_tree().process_frame
			_tap(KEY_S, false)
		if octo.state != octo.FREE:
			r["hid"] = true
		if asked and octo.jump == octo.GROUNDED:
			break
	r["sec"] = t
	return r


func _qa_jump() -> int:
	var bad := 0
	var say := func(ok: bool, what: String) -> int:
		if not ok:
			print("HIDE_QA 跳 ", what)
		return 0 if ok else 1
	_no_guard = true
	enter(4)
	await _wait(0.3)
	for key: Key in JUMP_KEYS:
		var a: Dictionary = await _qa_leap(key, 0.5)
		await _wait(0.2)
		print("HIDE_QA 跳 %s 按住：高 %d，%.2f 秒，帧 %s" % [OS.get_keycode_string(key), a["top"], a["sec"], a["frames"]])
		bad += say.call(a["top"] > 44.0 and a["top"] < 53.0 and a["sec"] < 1.1, "高度或时间不对 %s" % a)
		bad += say.call(a["floor"] and not a["hid"] and a["short"] == 0, "钻地 / 空中躲成了 / 有帧没放满 %s" % a)
		for f in [25, 26, 27, 28, 29, 30, 31, 32, 33]:
			bad += say.call(f in a["frames"], "少了第 %d 帧 %s" % [f, a["frames"]])
	var b: Dictionary = await _qa_leap(KEY_SPACE, 0.05)
	print("HIDE_QA 跳 点一下：高 %d，%.2f 秒，帧 %s" % [b["top"], b["sec"], b["frames"]])
	bad += say.call(b["top"] > 4.0 and b["top"] < 20.0, "点一下应该跳得低 %s" % b)
	bad += say.call(b["short"] == 0 and not b["hid"], "点一下 %s" % b)
	await _wait(0.3)
	# 跑着跳：横着照走，落地接着跑
	_tap(KEY_RIGHT, true)
	await _wait(0.6)
	var x0: float = chen.position.x
	var c: Dictionary = await _qa_leap(KEY_SPACE, 0.5)
	await _wait(0.1)
	bad += say.call(chen.position.x - x0 > 90.0 and octo.frame >= 8 and octo.frame <= 13 and absf(octo.height()) < 0.5, "跑着跳 走了 %d，落地是第 %d 帧" % [chen.position.x - x0, octo.frame])
	_tap(KEY_RIGHT, false)
	bad += say.call(not c["hid"], "跑着跳的时候躲成了")
	await _wait(0.5)
	# 空格不再是躲；落地以后马上可以躲；躲着按跳没反应
	bad += say.call(octo.state == octo.FREE, "按空格躲起来了")
	_tap(KEY_S, true)
	_tap(KEY_S, false)
	await _wait(1.4)
	bad += say.call(octo.state == octo.HIDDEN, "落地以后躲不成")
	_tap(KEY_SPACE, true)
	await _wait(0.3)
	_tap(KEY_SPACE, false)
	bad += say.call(octo.state == octo.HIDDEN and octo.height() == 0.0, "躲着的时候跳起来了")
	return bad


## 坡：从左走到右再走回来。姿势一次只换一级、走到第几帧不乱、陡坡用陡坡的图、平地用平地的图；坡上也能跳、能躲
func _qa_slope() -> int:
	var bad := 0
	_no_guard = true
	enter(HILL)
	await _wait(0.2)
	for dir in [1, -1]:
		chen.position.x = 180.0 if dir > 0 else 740.0
		await _wait(0.2)
		chen.auto_dir = float(dir)
		var seen := {}
		var last_lv: int = octo.slope
		var last_frame: int = octo.frame
		var last_i: int = -1
		var worst := 0.0
		var flips := 0
		while (740.0 - chen.position.x) * dir > 0.0 if dir > 0 else chen.position.x > 180.0:
			await get_tree().process_frame
			var real: float = octo._slope_deg()
			seen[octo.slope] = true
			if absi(octo.slope - last_lv) > 1:
				bad += 1
				print("HIDE_QA 坡 一下跳了两级 x=%d %d → %d" % [chen.position.x, last_lv, octo.slope])
			if octo.slope != last_lv:
				flips += 1
				if octo.frame == last_frame:
					bad += 1
			var run: Array = octo._list("run")
			var i := run.find(float(octo.frame)) if run[0] is float else run.find(octo.frame)
			if i >= 0:
				if last_i >= 0 and i != last_i and i != (last_i + 1) % 6:
					bad += 1
					print("HIDE_QA 坡 走到一半跳帧 x=%d %d → %d" % [chen.position.x, last_i, i])
				last_i = i
			worst = maxf(worst, absf(real - [-30.0, -15.0, 0.0, 15.0, 30.0][octo.slope + 2]))
			last_lv = octo.slope
			last_frame = octo.frame
		chen.auto_dir = 0.0
		await _wait(0.5)
		print("HIDE_QA 坡 往%s走：用到的级 %s，换了 %d 次，图和真坡最多差 %d°" % ["右" if dir > 0 else "左", seen.keys(), flips, worst])
		if seen.size() != 5 or flips != 8 or octo.slope != 0:
			bad += 1
			print("HIDE_QA 坡 级数不对，停下以后 slope=%d" % octo.slope)
	# 停在陡坡上：站着、转身、跳、躲
	chen.position.x = 370.0
	chen._set_facing(1)
	await _wait(0.6)
	var up: int = octo.slope
	chen._set_facing(-1)
	await _wait(0.1)
	var down: int = octo.slope
	var j: Dictionary = await _qa_leap(KEY_SPACE, 0.5)
	await _wait(0.3)
	octo.hide_now()
	await _wait(1.4)
	var ok: bool = up == 2 and down == -2 and j["top"] > 44.0 and j["floor"] and octo.state == octo.HIDDEN
	print("HIDE_QA 坡 站在陡坡上 朝上=%d 朝下=%d 跳高=%d 躲成=%s" % [up, down, j["top"], octo.state == octo.HIDDEN])
	return bad + (0 if ok else 1)


## 跳在空中也会被看见、被追上
func _qa_air_seen() -> bool:
	_no_guard = false
	enter(0)
	var got := [0]
	guard.caught.connect(func(): got[0] += 1)
	guard._x = chen.position.x + 60
	guard.facing = -1
	guard.home = Vector2(chen.position.x - 100, chen.position.x + 100)
	guard.state = guard.STUNNED           # 先愣着，等她离地了再睁眼
	guard._t = -9.0
	octo.jump_press()
	await _wait(0.25)
	var up: bool = octo.airborne()
	guard._go(guard.PATROL)
	await get_tree().process_frame
	await get_tree().process_frame
	var saw: bool = up and octo.airborne() and guard.state == guard.ALERT
	guard._x = chen.position.x + 14.0     # 追到跟前，她又跳起来
	guard._go(guard.CHASING)
	await _wait(0.7)
	octo.jump_release()
	octo.jump_press()
	await _wait(0.2)
	guard._go(guard.CHASING)
	var n: int = got[0]
	await get_tree().process_frame
	await get_tree().process_frame
	var hit: bool = octo.airborne() and got[0] > n
	octo.jump_release()
	print("HIDE_QA 空中被看见=%s 空中被追上=%s" % [saw, hit])
	return saw and hit


func _qa() -> void:
	var bad := 0
	var parts := _qa_parts.split(",", false)
	var on := func(p: String) -> bool: return parts.is_empty() or p in parts
	for i in (ROOMS.size() if on.call("rooms") else 0):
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
		bad += await _qa_drift(i)
	for lang: String in HINT:                 # 提示放不放得下（三种语言）
		for h: Dictionary in [HINT, HINT_IN]:
			var wide: float = _label.get_theme_font("font").get_string_size(h[lang], HORIZONTAL_ALIGNMENT_LEFT, -1, _label.get_theme_font_size("font_size")).x
			if wide > 464.0:
				bad += 1
				print("HIDE_QA 提示太长 %s %d 像素" % [lang, wide])
	if on.call("jump"):
		bad += await _qa_jump()
	if on.call("slope"):
		bad += await _qa_slope()
	if on.call("air") and not await _qa_air_seen():
		bad += 1
	if not on.call("guard"):
		print("HIDE_QA ", "PASS" if bad == 0 else "FAIL")
		get_tree().quit(0 if bad == 0 else 1)
		return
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
