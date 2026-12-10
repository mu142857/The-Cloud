extends Node2D
## 《云》Steam 版入口：管区域、镜头、门、flag 和提示。现在只有冰脉城十个区域。
##
## 键位：←/→ 或 A/D 走，Shift 快走，空格 / Z / K 跳，↑/↓ 或 W/S 爬梯，E 进门（没梯子时 ↑ 也行），Q 操作开关，
## Tab 换路牌语言（中 / 英 / 法）。
## 启动参数（放在 -- 后面）：--area=<id> 从哪个区域开始，--entry=<节点>；--selftest 跑十个区域的走通自测后退出。

const AREA_SCRIPT := preload("res://scripts/area.gd")
const CHEN_SCRIPT := preload("res://scripts/chen.gd")
const FONT := preload("res://fonts/PixelFont_ui.ttf")
const VIEW := Vector2(480, 270)
const START_AREA := "snow_spindle"
const AREAS := ["snow_spindle", "snow_quarters", "snow_solarium", "snow_stair", "snow_orefold",
	"snow_deepvein", "snow_fan", "snow_heat", "snow_power", "snow_waste"]
## 晨在屏幕里的位置（和 Codex 测试场景一样：脚底在 (200, 203)），镜头跟随的平滑时间
const FOOT_ON_SCREEN := Vector2(200, 203)
const CAM_SMOOTH := 0.12

var flags := {}
var area: Node2D
var chen: CharacterBody2D
var cam := Camera2D.new()
var cam_pos := Vector2.ZERO          # 镜头左上角（浮点，平滑用）
var ui := CanvasLayer.new()
var prompt := Label.new()
var fade := ColorRect.new()
var busy := false
var lang := 0
var words: Dictionary

func _ready() -> void:
	_bind_keys()
	words = JSON.parse_string(FileAccess.get_file_as_string("res://data/wayfinding.json"))
	lang = 0 if OS.get_locale_language().begins_with("zh") else (2 if OS.get_locale_language().begins_with("fr") else 1)
	chen = CHEN_SCRIPT.new()
	chen.name = "Chen"
	add_child(chen)
	cam.name = "Camera"
	add_child(cam)
	cam.make_current()
	add_child(ui)
	prompt.add_theme_font_override("font", FONT)
	prompt.add_theme_font_size_override("font_size", 12)
	prompt.add_theme_color_override("font_color", Color8(246, 227, 199))
	var box := StyleBoxFlat.new()
	box.bg_color = Color8(25, 24, 40, 225)
	box.content_margin_left = 6
	box.content_margin_right = 6
	box.content_margin_top = 2
	box.content_margin_bottom = 3
	prompt.add_theme_stylebox_override("normal", box)
	prompt.hide()
	ui.add_child(prompt)
	fade.color = Color.BLACK
	fade.size = VIEW
	fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	fade.modulate.a = 0.0
	ui.add_child(fade)
	var args := OS.get_cmdline_user_args()
	var start := START_AREA
	var entry := ""
	for a in args:
		if a.begins_with("--area="): start = a.substr(7)
		if a.begins_with("--entry="): entry = a.substr(8)
	load_area(start, entry)
	if "--selftest" in args:
		call_deferred("selftest")
	for a in args:
		if a.begins_with("--probe="): call_deferred("probe", a.substr(8))

## 调试：--area=<id> --entry=<节点> --probe=right（或 left / up / down），按住 90 帧，打印位置和碰到的东西。
func probe(key: String) -> void:
	chen.sim_on = true
	for f in ["pass", "badge", "fanoff", "coldheat"]: flags[f] = true
	await _frames(20)
	chen.sim = {key: true}
	for i in 90:
		await get_tree().physics_frame
		if i % 10 == 0:
			var hits := PackedStringArray()
			for j in chen.get_slide_collision_count():
				var c := chen.get_slide_collision(j)
				hits.append("%s n=%s" % [(c.get_collider() as Node).name, c.get_normal().round()])
			print("PROBE f=%d pos=%s state=%s stood=%d hits=%s" % [i, chen.position, chen.state, chen.stood, hits])
	get_tree().quit()

func _bind_keys() -> void:
	var keys := {
		"left": [KEY_LEFT, KEY_A], "right": [KEY_RIGHT, KEY_D], "up": [KEY_UP, KEY_W], "down": [KEY_DOWN, KEY_S],
		"jump": [KEY_SPACE, KEY_Z, KEY_K], "run": [KEY_SHIFT], "interact": [KEY_E], "use": [KEY_Q], "lang": [KEY_TAB],
	}
	for action in keys:
		if not InputMap.has_action(action): InputMap.add_action(action)
		for k in keys[action]:
			var ev := InputEventKey.new()
			ev.physical_keycode = k
			InputMap.action_add_event(action, ev)

# ---------------------------------------------------------------- flag
func flag(key: String) -> bool:
	return bool(flags.get(key, false))

func allowed(key: String) -> bool:
	match key:
		"", "always": return true
		"scanned": return flag("pass") or flag("poweroff")
		"lift": return flag("pass") and not flag("poweroff")
		"work": return flag("badge") or flag("pass") or flag("poweroff")
		_: return flag(key)

func set_flag(key: String, on: bool) -> void:
	flags[key] = on
	if area: area.refresh_gates()

# ---------------------------------------------------------------- 区域
func load_area(id: String, entry: String) -> void:
	if area:
		remove_child(area)
		area.queue_free()
	area = AREA_SCRIPT.new()
	area.build(id, self)
	add_child(area)
	move_child(area, 0)
	chen.area = area
	chen.z_index = area.chen_z
	var key: String = entry if area.nodes.has(entry) else str(area.book.spawn)
	chen.place(area.v(area.nodes[key]) + Vector2(0, -1))
	cam_pos = _cam_target()
	_apply_cam()

func go(door: Dictionary) -> void:
	if busy: return
	busy = true
	var tw := create_tween()
	tw.tween_property(fade, "modulate:a", 1.0, 0.25).set_trans(Tween.TRANS_SINE)
	await tw.finished
	load_area(str(door.to), str(door.entry))
	tw = create_tween()
	tw.tween_property(fade, "modulate:a", 0.0, 0.3).set_trans(Tween.TRANS_SINE)
	await tw.finished
	busy = false

# ---------------------------------------------------------------- 镜头
func _cam_target() -> Vector2:
	var t: Vector2 = chen.position - FOOT_ON_SCREEN
	var limit: Vector2 = (area.size_px - VIEW).max(Vector2.ZERO)
	return t.clamp(Vector2.ZERO, limit)

func _apply_cam() -> void:
	var origin := cam_pos.round()
	cam.position = origin + VIEW / 2
	cam.force_update_scroll()
	area.sync_parallax(origin)

func _process(dt: float) -> void:
	if area == null: return
	var k := 1.0 - exp(-dt / CAM_SMOOTH)
	cam_pos = cam_pos.lerp(_cam_target(), k)
	_apply_cam()
	_update_prompt()
	if busy or chen.sim_on: return
	if Input.is_action_just_pressed("lang"):
		lang = (lang + 1) % 3
	var door: Dictionary = area.door_near(chen.position)
	var wants_door: bool = Input.is_action_just_pressed("interact") or \
		(Input.is_action_just_pressed("up") and area.ladder_at(chen.position, -1).is_empty())
	if wants_door and not door.is_empty() and chen.state != "air":
		if allowed(door.requires): go(door)
	var act: Dictionary = area.action_near(chen.position)
	if Input.is_action_just_pressed("use") and not act.is_empty():
		set_flag(act.flag, not flag(act.flag))

func word(k: String) -> String:
	return str(words[k][lang]) if words.has(k) else k

func _door_label(d: Dictionary) -> String:
	var goal: String = d.to
	var dest: String = d.entry
	if goal == "snow_orefold" and area.id == goal:
		goal = "upper" if area.v(area.nodes[dest]).y < chen.position.y else "lower"
	elif goal == "snow_stair":
		goal = "east" if dest.begins_with("east") else "west"
	elif goal in ["snow_solarium", "snow_quarters"] and words.has(dest):
		goal = dest
	var s := "E  " + word(goal)
	if not allowed(d.requires):
		s += "  /  " + word("locked" if d.requires == "badge" else "scanned")
	elif d.oneway:
		s += "  /  " + word("oneway")
	return s

func _update_prompt() -> void:
	var lines := PackedStringArray()
	var d: Dictionary = area.door_near(chen.position)
	if not d.is_empty(): lines.append(_door_label(d))
	var a: Dictionary = area.action_near(chen.position)
	if not a.is_empty(): lines.append("Q  " + word(a.flag) + ("  ON" if flag(a.flag) else ""))
	if lines.is_empty() or busy:
		prompt.hide()
		return
	prompt.text = "     ".join(lines)
	prompt.show()
	prompt.reset_size()
	var screen: Vector2 = chen.position - cam_pos.round()
	prompt.position = Vector2(clampf(roundf(screen.x - prompt.size.x / 2), 4, VIEW.x - prompt.size.x - 4),
		clampf(roundf(screen.y - 84), 4, VIEW.y - 24))

# ---------------------------------------------------------------- 自测（headless）
## 每个区域：出生点站得住；每条地面路从 a 走到 b 走得通、脚在路上；每架梯子上下爬得通；每扇门的目的地存在。
var fails := 0
var checks := 0

func _ok(cond: bool, what: String) -> void:
	checks += 1
	if not cond:
		fails += 1
		print("FAIL ", what)

func _frames(n: int) -> void:
	for i in n: await get_tree().physics_frame

func selftest() -> void:
	chen.sim_on = true
	for f in ["pass", "badge", "fanoff", "coldheat"]: flags[f] = true
	var incoming := {}   # 区域 → 别的区域的门把人送进来的入口节点
	for src in AREAS:
		var b: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://art/areas/%s/walk.json" % src))
		for d in b.get("doors", []):
			if not incoming.has(str(d.to)): incoming[str(d.to)] = []
			incoming[str(d.to)].append(str(d.entry))
	for id in AREAS:
		load_area(id, "")
		await _frames(40)
		_ok(chen.is_on_floor(), "%s spawn %s 没站在地上 pos=%s" % [id, area.book.spawn, chen.position])
		for i in area.floor_paths.size():
			await _walk_test(id, i)
		for l in area.ladders:
			await _ladder_test(id, l)
		for d in area.doors:
			var path := "res://art/areas/%s/walk.json" % d.to
			if not FileAccess.file_exists(path):
				print("NOTE %s 门 %s → %s 还没接进新工程（别的星球）" % [id, d.at, d.to])
				continue
			var other: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
			_ok(other.nodes.has(d.entry), "%s 门 %s → %s.%s 入口节点不存在" % [id, d.at, d.to, d.entry])
		# 从别处进门落在这里：每个门口节点都要站得住（或者挂在没有地面的梯子头上）
		var spots := {}
		for d in area.doors: spots[d.at] = true
		for e in incoming.get(id, []): spots[e] = true
		for key in spots:
			if not area.nodes.has(key): continue
			var at: Vector2 = area.v(area.nodes[key])
			chen.sim = {}
			chen.place(at + Vector2(0, -1))
			for l in area.ladders:
				for end in ["a", "b"]:
					if l[end] == key and not l.get("top_floor" if at.y <= (l.top as Vector2).y + 1 else "bottom_floor", true):
						chen._grab(l)
			await _frames(30)
			_ok((chen.is_on_floor() or chen.state == "climb") and chen.position.distance_to(at) <= 8.0,
				"%s 门口 %s 站不住，落到 %s" % [id, key, chen.position.round()])
		print("AREA %s paths=%d ladders=%d doors=%d" % [id, area.floor_paths.size(), area.ladders.size(), area.doors.size()])
	# 真的走一次门：淡出、换区域、淡入
	load_area("snow_spindle", "")
	await _frames(10)
	var d0: Dictionary = area.doors[0]
	await go(d0)
	_ok(area.id == d0.to and fade.modulate.a < 0.01, "过门后不在 %s" % d0.to)
	print("SELFTEST %s checks=%d fails=%d" % ["PASS" if fails == 0 else "FAIL", checks, fails])
	get_tree().quit(0 if fails == 0 else 1)

func _walk_test(id: String, idx: int) -> void:
	var p: Dictionary = area.floor_paths[idx]
	var pts: Array = p.points
	var a: Vector2 = pts[0]
	var b: Vector2 = pts[pts.size() - 1]
	if absf(b.x - a.x) < 4.0: return
	chen.place(a + Vector2(0, -1.0))
	chen.sim = {}
	await _frames(12)
	var key := "right" if b.x > a.x else "left"
	var hint: String = area.fork_hint(idx, p.a)
	chen.sim = {key: true}
	if not hint.is_empty(): chen.sim[hint] = true
	var limit := int(absf(b.x - a.x) / chen.RUN_SPEED * 60.0 * 2.0) + 90
	var reached := false
	for i in limit:
		await get_tree().physics_frame
		if absf(chen.position.x - a.x) > 14.0: chen.sim.erase(hint)
		if absf(chen.position.x - b.x) <= 9.0 or (b.x > a.x and chen.position.x >= b.x) or (b.x < a.x and chen.position.x <= b.x):
			reached = true
			break
	chen.sim = {}
	await _frames(6)
	_ok(reached, "%s 路 %s→%s(%s) 走不到头，停在 %s" % [id, p.a, p.b, p.kind, chen.position.round()])
	if reached:
		_ok(chen.is_on_floor() and absf(chen.position.y - b.y) <= 8.0,
			"%s 路 %s→%s 走到头脚不在路上 pos=%s 目标=%s" % [id, p.a, p.b, chen.position.round(), b])

func _ladder_test(id: String, l: Dictionary) -> void:
	var top: Vector2 = l.top
	var bottom: Vector2 = l.bottom
	chen.place(bottom + Vector2(0, -1))
	if not l.get("bottom_floor", true): chen._grab(l)
	chen.sim = {}
	await _frames(8)
	chen.sim = {"up": true}
	var limit := int((bottom.y - top.y) / chen.CLIMB_SPEED * 60.0 * 1.6) + 60
	for i in limit:
		await get_tree().physics_frame
		if chen.state != "climb" and chen.position.y <= top.y + 2.0: break
	chen.sim = {}
	await _frames(10)
	_ok(chen.position.distance_to(top) <= 10.0, "%s 梯子 %s↔%s 往上爬不到顶，停在 %s 顶=%s" % [id, l.a, l.b, chen.position.round(), top])
	chen.place(top + Vector2(0, -1))
	if not l.get("top_floor", true): chen._grab(l)
	await _frames(8)
	chen.sim = {"down": true}
	for i in limit:
		await get_tree().physics_frame
		if chen.state != "climb" and chen.position.y >= bottom.y - 2.0: break
	chen.sim = {}
	await _frames(10)
	_ok(chen.position.distance_to(bottom) <= 10.0, "%s 梯子 %s↔%s 往下爬不到底，停在 %s 底=%s" % [id, l.a, l.b, chen.position.round(), bottom])
