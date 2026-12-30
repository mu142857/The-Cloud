extends "res://planets/scripts/planet_scene.gd"
## 《云》Steam 版入口：管区域、镜头、门、flag 和提示。有哪些星球、区域，门怎么连，都在 data/world.json。
##
## 键位：←/→ 或 A/D 走，Shift 快走，空格 / Z / K 跳，↑/↓ 或 W/S 爬梯，平台上 ↓ 落下去，X / J 躲（章鱼怪），E 进门（没梯子时 ↑ 也行），E 操作机关，B 看包，
## Tab 换路牌语言（中 / 英 / 法），Esc 暂停并打开设置。
## 启动参数（放在 -- 后面）：--planet=sand 陶瓦镇的「槐树下」，--planet=canyon 旧的谷底（不写 = 雪原）；--area=<id> 从哪个区域开始，--entry=<节点>；
## --look=chen / octo 换主角的样子；--part=noon 一天里的哪一段（现在只有晌午）；--nopatrol 不放巡逻的人；
## --hidetest 测躲藏（全部一起测用 tools/selftest.sh）；
## --selftest 自测全部区域后退出，加 --planet= 只测那颗星球。

const AIR_SCRIPT := preload("res://planets/scripts/air.gd")
const AREA_SCRIPT := preload("res://planets/scripts/area.gd")
const PLAYER_SCRIPT := preload("res://planets/scripts/player.gd")
const PEOPLE_SCRIPT := preload("res://planets/scripts/people.gd")
const WORLDMAP := preload("res://planets/scripts/worldmap.gd")
const LOCKS := "res://planets/data/maps/sand_locks.json"      # 堵着的路，tools/locks_make.py 出的
const SAVE := preload("res://planets/scripts/save.gd")
const DAY := preload("res://planets/scripts/day.gd")
const ROOM_SOUND := preload("res://planets/scripts/room_sound.gd")
## 玩家的样子（写法看 look.gd）。哪颗星球用哪个写在 world.json 的 look；启动参数 --look=chen 可以临时换
const LOOKS := {"chen": preload("res://planets/scripts/look_chen.gd"), "octo": preload("res://planets/scripts/look_octo.gd")}
const UI_TEXT := preload("res://planets/scripts/steal_text.gd")
const VIEW := Vector2(480, 270)
const WORLD := "res://planets/data/world.json"
## 每颗星球落在人身上的光（world.json 里 env 写名字）。字段看 look_chen.gd；canyon 抄自 ../云/scripts/canyon_test.gd 的 CANYON_ENV：
## 天光淡紫，斗篷暗部往那边偏一点；左上方的斜阳给一道暖的受光边。
const ENVS := {
	"canyon": {"tint": Color(0.72, 0.66, 0.82), "tint_amt": 0.16, "rim": Color(1.0, 0.84, 0.62), "rim_amt": 0.34,
		"dir": Vector2(-0.75, -0.65), "back": 0.0, "halo": Color(1.0, 0.92, 0.86)},
}
## 人在屏幕里的位置（和 Codex 测试场景一样：脚底在 (200, 203)；高低跟着地方变，看 area.foot_at()），镜头跟随的平滑时间
const FOOT_X := 200.0
const CAM_SMOOTH := 0.12

@export var planet := ""             # 从哪颗星球开始。空 = world.json 的 start；scenes/sand.tscn 写的是 sand，编辑器里打开它按 F6 直接进陶瓦镇
@export var newlook := false         # 陶瓦镇大太阳逆光的新样子。现在只有背景，地面、房子、光以后也挂在这个开关上。--newlook 或者 scenes/sand_new.tscn 打开
var world: Dictionary
var planet_of := {}                  # 区域 → 星球
var flags := {}
var area: Node2D
var player: CharacterBody2D       # 移动在 player.gd，长相在 player.look
var cam := Camera2D.new()
var cam_pos := Vector2.ZERO          # 镜头左上角（浮点，平滑用）
var _cam_elapsed := 0.0              # 自上次画面更新以来，角色实际走过的物理时间
var _following_x := false
var ui := CanvasLayer.new()
var prompt := Label.new()
var focus: Node2D
var dev_keys := false
var hint := Label.new()              # 左下角的键位提示，见 hint_text()
var look_name := ""
var people: Node                     # 谁在场，people.gd
var air: Node                        # 光和空气，air.gd
var eco: RefCounted                  # 包和买卖，economy.gd。整个游戏就这一份，law.gd 建
var patrols: Array[Node2D] = []      # 现在在场的巡逻的人
var patrol_on := true
var residents: Array[Node2D] = []    # 现在在场的居民，不抓人
var clock := 0.0                     # 开始玩了多少秒
var save_to := SAVE.FILE               # 存档写到哪。空 = 不读也不写（自测）
var memory := {"props": {}, "patched": {}, "opened": []}      # opened = 打通了哪些路，进存档；KEPT 那几样也进。 要一直记得的事：哪件小物件被拿走、挪到哪了，哪栋的屋顶补好了（town.gd 写）。以后存档存这个
var part := "noon"                   # 一天四段：morning / noon / afternoon / evening。陶瓦镇只做了晌午，集市四段都有；换一段叫 set_part()。平时天自己往下走，归 day.gd
var day: Node                        # 天走起来（day.gd，数和开关在 data/day.json）
var fade := ColorRect.new()
var busy := false
var words: Dictionary

func _ready() -> void:
	_bind_keys()
	words = JSON.parse_string(FileAccess.get_file_as_string("res://planets/data/wayfinding.json"))
	world = JSON.parse_string(FileAccess.get_file_as_string(WORLD))
	words.merge(world.words)
	for p in world.planets:
		for a in world.planets[p].areas: planet_of[a] = p
	for a in OS.get_cmdline_user_args():       # 换一份大地图（自测用假的大地图）：--map=res://…json
		if a.begins_with("--map="): world.planets.sand.map = a.substr(6)
	day = DAY.new()
	day.name = "Day"
	day.main = self
	add_child(day)
	people = PEOPLE_SCRIPT.new()
	people.name = "People"
	people.main = self
	add_child(people)
	air = AIR_SCRIPT.new()                 # 光和空气，--noair 关掉
	add_child(air)
	player = PLAYER_SCRIPT.new()
	player.name = "Player"
	add_child(player)
	setup_pause(people, player)
	_wear(str(world.planets[world.start].look))
	cam.name = "Camera"
	add_child(cam)
	cam.make_current()
	add_child(ui)
	prompt.add_theme_font_override("font", UI_TEXT.font())
	prompt.add_theme_font_size_override("font_size", UI_TEXT.SIZE)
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
	focus = preload("res://planets/scripts/interaction_focus.gd").new()
	focus.main = self
	ui.add_child(focus)
	hint.add_theme_font_override("font", UI_TEXT.font())
	hint.add_theme_font_size_override("font_size", UI_TEXT.SIZE)
	hint.add_theme_color_override("font_color", Color8(246, 227, 199))
	hint.add_theme_color_override("font_outline_color", Color8(25, 24, 40))
	hint.add_theme_constant_override("outline_size", 3)
	hint.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	hint.size.x = VIEW.x - 16
	hint.position.x = 8
	hint.hide()
	ui.add_child(hint)
	fade.color = Color.BLACK
	fade.size = VIEW
	fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	fade.modulate.a = 0.0
	ui.add_child(fade)
	var args := OS.get_cmdline_user_args()
	dev_keys = OS.is_debug_build() and Array(args).any(func(arg): return arg.get_slice("=", 0) in ["--dev", "--warp_open", "--warp_btn"])
	if Array(args).any(func(x): return x.get_slice("=", 0).ends_with("test") or x.begins_with("--probe")): save_to = ""
	load_save()
	var sound: Node = ROOM_SOUND.new()
	sound.main = self
	add_child(sound)
	if planet == "": planet = str(world.start)
	if "--newlook" in args: newlook = true
	for a in args:
		if a.begins_with("--planet="): planet = a.substr(9)
	if not world.planets.has(planet):
		push_error("没有星球 %s，有的是 %s" % [planet, world.planets.keys()])
		planet = str(world.start)
	var start := str(world.planets[planet].start)
	var entry := str(world.planets[planet].entry)
	for a in args:
		if a.begins_with("--area="):
			start = a.substr(7)
			entry = ""
		if a.begins_with("--entry="): entry = a.substr(8)
		if a.begins_with("--part="): part = a.substr(7)
	# F6 的地块入口在加载前解析，室内还需要同步门和碰撞状态。
	var dev_house := ""
	if OS.is_debug_build() and scene_file_path.get_file() in ["sand_town.tscn", "oscar_mall.tscn"] and get_tree().has_meta("cloud_entry"):
		entry = str(get_tree().get_meta("cloud_entry"))
		get_tree().remove_meta("cloud_entry")
		if get_tree().has_meta("cloud_house"):
			dev_house = str(get_tree().get_meta("cloud_house"))
			get_tree().remove_meta("cloud_house")
	var hidetest: bool = Array(args).any(func(x): return x.begins_with("--hidetest"))
	patrol_on = not ("--nopatrol" in args or "--selftest" in args or hidetest or Array(args).any(func(x): return x.begins_with("--towntest") or x.begins_with("--streamtest") or x.begins_with("--ringtest") or x.begins_with("--touchtest")))
	part = day.begin(planet)
	var counters := newlook and planet=="sand" and not is_west_intro()
	if counters:
		# 缸婆在槐树下摆摊时朝着街对面的拉坯铺，回家仍照原来的朝向。
		for resident in world.planets.sand.residents:
			if resident.get("name")=="缸婆" and resident.at==516: resident.facing = 1
		world.planets.sand.residents.append({"area":"sand_shaichang","name":"折跃商人","who":"sand_teller",
			"at":1160,"y":280,"facing":-1,"act":"suspense","times":1,"idle":3})
	load_area(start, entry)
	if dev_house != "" and area.town and area.town.houses.has(dev_house):
		area.town.enter(dev_house)
		snap_cam()
		# 粮水铺开局正对着看守。F6 选他低头数粮的时刻进屋，留出躲藏时间。
		if dev_house == "sand_huaishu/liang":
			for guard in patrols:
				if guard.kind == "tally":
					var pose: Dictionary = guard.snapshot()
					pose.step = guard.TALLY
					pose._st = 0.0
					guard.restore(pose, 0.0)
	if counters and area.town:
		(load("res://planets/scripts/shops/town.gd") as GDScript).new().setup(self, true)
	if "--selftest" in args:
		call_deferred("selftest")
	for a in args:
		if not a.begins_with("--towntest"): continue
		var t: Node = load("res://planets/scripts/town_selftest.gd").new()
		t.main = self
		add_child(t)
		t.call_deferred("run")
	if Array(args).any(func(x): return x.begins_with("--streamtest")):
		var t: Node = load("res://planets/scripts/stream_selftest.gd").new()
		t.main = self
		add_child(t)
		t.call_deferred("run")
	if Array(args).any(func(x): return x.begins_with("--ringtest")):
		var t: Node = load("res://planets/scripts/ring_selftest.gd").new()
		t.main = self
		add_child(t)
		t.call_deferred("run")
	if Array(args).any(func(x): return x.begins_with("--touchtest")):
		var t: Node = load("res://planets/scripts/touch_selftest.gd").new()
		t.main = self
		add_child(t)
		t.call_deferred("run")
	if hidetest:
		var t: Node = load("res://planets/scripts/hide_selftest.gd").new()
		t.main = self
		add_child(t)
		t.call_deferred("run")
	for a in args:
		if a.begins_with("--probe="): call_deferred("probe", a.substr(8))

## 调试：--area=<id> --entry=<节点> --probe=right（或 left / up / down），按住 90 帧，打印位置和碰到的东西。
func probe(key: String) -> void:
	player.sim_on = true
	for f in ["pass", "badge", "fanoff", "coldheat"]: flags[f] = true
	await _frames(20)
	player.sim = {key: true}
	for i in 90:
		await get_tree().physics_frame
		if i % 10 == 0:
			var hits := PackedStringArray()
			for j in player.get_slide_collision_count():
				var c := player.get_slide_collision(j)
				hits.append("%s n=%s" % [(c.get_collider() as Node).name, c.get_normal().round()])
			print("PROBE f=%d pos=%s state=%s stood=%d hits=%s" % [i, player.position, player.state, player.stood, hits])
	get_tree().quit()

func dev_map_room(rooms: Array, path: String) -> String:
	if not area or not area.stream: return ""
	var inside := ""
	if area.town:
		for id in area.town.houses:
			if area.town.inside(id):
				inside = area.town.real(id)
				break
	var best := INF
	var found := ""
	for r in rooms:
		if r.get("scene") != path or r.get("house", "") != inside: continue
		# 环形地图两端也有相同门牌。楼层比水平距离优先。
		for suffix in ["", "@e", "@w"]:
			var key: String = area.key(str(r.entry).replace("/", suffix + "/"))
			if not area.nodes.has(key): continue
			var diff: Vector2 = area.v(area.nodes[key]) - player.feet()
			diff.y *= 2.0
			if diff.length_squared() < best:
				best = diff.length_squared()
				found = r.id
	return found

func is_west_intro() -> bool: return false

func _bind_keys() -> void:
	var keys := {
		"left": [KEY_LEFT, KEY_A], "right": [KEY_RIGHT, KEY_D], "up": [KEY_UP, KEY_W], "down": [KEY_DOWN, KEY_S],
		"jump": [KEY_SPACE, KEY_Z, KEY_K], "run": [KEY_SHIFT], "hide": [KEY_X, KEY_J], "interact": [KEY_E], "lang": [KEY_TAB], "bag": [KEY_B],
	}
	for action in keys:
		if not InputMap.has_action(action): InputMap.add_action(action)
		for k in keys[action]:
			var ev := InputEventKey.new()
			ev.physical_keycode = k
			InputMap.action_add_event(action, ev)
	var pad := InputEventJoypadButton.new()                # 手柄：现在只有看包有键，别的动作都还没配
	pad.button_index = JOY_BUTTON_Y
	InputMap.action_add_event("bag", pad)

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

const KEPT := ["bridge_jar", "mud_rim", "pump_loose", "net_rim", "jar_talk", "hand_gave", "bell_knots", "noodle", "pots", "laid", "coat_seen", "candy_day", "fire_met", "brake_off", "goose_day", "finds"]      # memory 里跟着包一起存的：早上路上多出来、还没碰过的东西、鹅是第几觉领回菜摊的、大秤的闸绳解了几道、桥底下的罐子拿走没有、泥袋推到坡上没有、大喝水的滤网松了几回、是不是跟着她落在西沿、糖嫂的糖拿到第几觉、岔渠底的罐口下回说第几句、菜窖那只手给到第几样、老瘪的铃松了几道、咚伯吃过面没有
var _unsaved := false

func load_save() -> void:
	if eco != null and not eco.changed.is_connected(save_soon): eco.changed.connect(save_soon)
	if save_to == "":                      # 自测：路全是通的，走路、看图那些才跑得完。要测堵着的加 --locks
		if not "--locks" in OS.get_cmdline_user_args(): for q in WORLDMAP.read(LOCKS).locks: flags[str(q.requires)] = true
		return
	var disk: Dictionary = SAVE.read(save_to)
	var got: Variant = disk.get("opened", [])
	for k: String in KEPT: memory.erase(k)
	memory["slept"] = int(disk.get("slept", 0))       # 在客栈睡过几觉。睡过以后天自己走，走到第几段一直记着，-1 = 没记过（day.gd）
	memory["day"] = int(disk.day) if disk.get("day") is float else -1
	memory.opened = got.map(func(k): return str(k)) if got is Array else []
	if eco != null and eco.from_save(disk.get("economy")):
		var kept: Variant = disk.get("kept", {})
		if kept is Dictionary: for k: String in KEPT: if kept.has(k): memory[k] = kept[k]
	else:                                    # 旧存档没有包：照新开局。捡过的礼物当时没存进包，放回原地让她再捡；路一条不少
		memory.opened = memory.opened.filter(func(k): return not k.begins_with("gift_"))
	for k in memory.opened: flags[k] = true

## 打通了一条路（opens.gd）：记下来，马上存
func open_up(key: String) -> void:
	set_flag(key, true)
	if not memory.opened.has(key): memory.opened.append(key)
	save_game()

## 写档只有这一处。路、包和钱、地上捡过什么，每次都一起写，不会地上没了包里也没有
func save_game() -> void:
	_unsaved = false
	if save_to == "": return
	var part := {"opened": memory.opened, "kept": {}}
	for k: String in KEPT: if memory.has(k): part.kept[k] = memory[k]
	if eco != null: part["economy"] = eco.to_save()
	if int(memory.get("slept", 0)) > 0: part["slept"] = memory.slept
	if int(memory.get("day", -1)) >= 0: part["day"] = memory.day
	if not SAVE.write(part, save_to): push_warning("存档没写成：" + save_to)

## 这一帧做完再写：捡一件东西，先进包、再记「地上没了」，两样都改好了才存。包一变自己会叫（economy.gd 的 changed），只改 memory 的要自己叫一声
func save_soon() -> void:
	if _unsaved or save_to == "": return
	_unsaved = true
	(func(): if _unsaved: save_game()).call_deferred()

# ---------------------------------------------------------------- 区域
## 这个区域是不是大地图（星球写了 map：很多块拼成的一整片）
func map_of(id: String) -> String:
	return str(world.planets.get(planet_of.get(id, ""), {}).get("map", ""))

func area_exists(id: String) -> bool:
	return map_of(id) != "" or FileAccess.file_exists("res://planets/art/areas/%s/walk.json" % id)

func read_book(id: String) -> Dictionary:
	if map_of(id) != "": return WORLDMAP.merge(WORLDMAP.read(map_of(id)), newlook)
	return JSON.parse_string(FileAccess.get_file_as_string("res://planets/art/areas/%s/walk.json" % id))

## 这个区域有哪些门：[{at, to, entry, requires?, oneway?}]。星球有 links 就只认 links，没有就用 walk.json 自己的 doors。
func doors_of(id: String) -> Array:
	var planet: Dictionary = world.planets.get(planet_of.get(id, ""), {})
	if not planet.has("links"): return read_book(id).get("doors", [])
	var out := []
	for l in planet.links:
		if not l.get("open", true): continue
		for ends in ([[l.a, l.b]] if l.get("oneway", false) else [[l.a, l.b], [l.b, l.a]]):
			var from: PackedStringArray = str(ends[0]).split(".")
			var to: PackedStringArray = str(ends[1]).split(".")
			if from[0] == id:
				out.append({"at": from[1], "to": to[0], "entry": to[1],
					"requires": str(l.get("requires", "")), "oneway": bool(l.get("oneway", false))})
	return out

func load_area(id: String, entry: String) -> void:
	if not area_exists(id):
		push_error("没有区域 %s，改从 %s 开始" % [id, world.planets[world.start].start])
		id = str(world.planets[world.start].start)
	if area:
		save_soon()
		remove_child(area)
		area.queue_free()
	area = AREA_SCRIPT.new()
	area.build(id, self)
	# F6 的店面落点和街上的门牌共用一份坐标。没有室内的店只到门前。
	if OS.is_debug_build() and id == "oscar_mall":
		for sign: Array in get("facts").signs:
			area.nodes["sign/" + str(sign[3])] = [roundf((sign[0] + sign[1]) * 0.5), sign[2]]
	if _kept != null: for l in area.layers: _kept[l.texture] = true
	add_child(area)
	move_child(area, 0)
	player.area = area
	player.z_index = area.chen_z
	if newlook: area.add_child((load("res://planets/scripts/sack.gd") as GDScript).new())      # 粮行的吊粮袋，没有粮行那块的地图它自己走掉
	if newlook: area.add_child((load("res://planets/scripts/grain_shop.gd") as GDScript).new())      # 粮水铺的干粮
	if newlook: area.add_child((load("res://planets/scripts/drum.gd") as GDScript).new())      # 鼓楼的鼓，先建：老瘪的铃要跟它的拍子
	if newlook: area.add_child((load("res://planets/scripts/junk_bell.gd") as GDScript).new())      # 老瘪棚里的铜铃
	if newlook: area.add_child((load("res://planets/scripts/candy_cap.gd") as GDScript).new())      # 糖嫂的糖、盖盖的帽子
	if newlook: area.add_child((load("res://planets/scripts/kid_candy.gd") as GDScript).new())      # 拿糖跟小渠换一句话
	if newlook: area.add_child((load("res://planets/scripts/pipe_ear.gd") as GDScript).new())      # 岔渠底的罐口
	if newlook: area.add_child((load("res://planets/scripts/jar_line.gd") as GDScript).new())      # 水铺门口排队的罐子
	if newlook: area.add_child((load("res://planets/scripts/cellar_hand.gd") as GDScript).new())      # 菜窖墙洞里那只手
	if newlook: area.add_child((load("res://planets/scripts/noodle.gd") as GDScript).new())      # 一碗热面，从面铺端到鼓楼
	if newlook and area.stream: area.add_child((load("res://planets/scripts/morning.gd") as GDScript).new())      # 早上才生的灶火、直烟柱
	if newlook: area.add_child((load("res://planets/scripts/inn_bed.gd") as GDScript).new())      # 客栈二楼的地铺，傍晚能睡一觉
	if newlook: area.add_child((load("res://planets/scripts/pot_wheel.gd") as GDScript).new())      # 满姨铺子里的转盘，能拉坯
	if newlook: area.add_child((load("res://planets/scripts/my_pots.gd") as GDScript).new())      # 拉好的那几只，过一段天在顶姐头上、缸婆跟前
	if newlook: area.add_child((load("res://planets/scripts/gang_bell.gd") as GDScript).new())      # 铜铃给缸婆，数完一遍摇一下
	if newlook: area.add_child((load("res://planets/scripts/gang_jar.gd") as GDScript).new())      # 罐子给缸婆，换陶片。排在她的铃后面
	if newlook: area.add_child((load("res://planets/scripts/steam_wave.gd") as GDScript).new())      # 头一天进面铺，蒸姨摇摇漏勺
	if newlook: area.add_child((load("res://planets/scripts/nook.gd") as GDScript).new())      # 没人叫你去的地方：鸽子窝、风筝、大树后头
	var wear := str(world.planets.get(planet_of.get(id, ""), {}).get("look", "chen"))
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--look=") and LOOKS.has(a.substr(7)): wear = a.substr(7)
	_wear(wear)
	area.add_child((load("res://planets/scripts/coat.gd") as GDScript).new())      # 看包：拉开大衣。要问主角有没有这个姿势，所以排在换样子后头
	if newlook: area.add_child((load("res://planets/scripts/rubble.gd") as GDScript).new())      # 飞船西边推不动的塌石
	if newlook: area.add_child((load("res://planets/scripts/vines.gd") as GDScript).new())      # 凉沟最靠前的大藤，走过碰到会荡
	if newlook: area.add_child((load("res://planets/scripts/brazier.gd") as GDScript).new())      # 飞船边的火盆，看包挑一样扔进去。data/brazier.json 的 on 能整个关掉
	if newlook: area.add_child((load("res://planets/scripts/finds.gd") as GDScript).new())      # 睡过一觉，打通了的路上多几样东西
	if newlook: area.add_child((load("res://planets/scripts/extra_pack.gd") as GDScript).new())      # 把干粮放在数哥脚边，他多数出一包，抱回去还了
	if newlook: area.add_child((load("res://planets/scripts/tale_stop.gd") as GDScript).new())      # 说书的卖关子时，在台前变一下身
	if newlook: area.add_child((load("res://planets/scripts/goose_home.gd") as GDScript).new())      # 换地方的日子：拿着菜把鹅领回菜摊
	if newlook: area.add_child((load("res://planets/scripts/pairs.gd") as GDScript).new())      # 挨着的两个人有来有往
	if newlook: area.add_child((load("res://planets/scripts/stall_shift.gd") as GDScript).new())      # 看得见的摊子当面收、当面开
	if newlook: area.add_child((load("res://planets/scripts/nap_pick.gd") as GDScript).new())      # 换地方的日子傍晚：茶馆二楼，快手睡着了，怀里一串陶片
	if newlook: area.add_child((load("res://planets/scripts/warp.gd") as GDScript).new())      # 晒场西头的旧折跃机，去奥斯卡星折跃站、从那边回来
	player.look.set_env(ENVS.get(str(world.planets.get(planet_of.get(id, ""), {}).get("env", "")), {}))
	if area.stream:
		area.stream.sheets_for = people.sheets
		area.stream.block_on.connect(people.block_on)
		area.stream.block_off.connect(people.block_off)
	enter_at(entry if entry != "" and area.nodes.has(area.key(entry)) else str(area.book.spawn))
	people.reset()
	snap_cam()

## 镜头直接到位；大地图上把这里的图等齐（会停一下，只在进星球、传送时用）
func snap_cam() -> void:
	if area.gou: area.gou.settle()
	_cam_elapsed = 0.0
	_following_x = false
	cam_pos = _cam_target()
	if area.stream:
		area.stream.finish(Rect2(cam_pos.round(), VIEW))
		people.flush()
	_apply_cam(0.0)
	if area.gou: area.gou.finish()
	area.opens.finish(cam_pos + VIEW / 2)

func _wear(n: String) -> void:
	if n == look_name: return
	look_name = n
	var new_octo := n == "octo" and "--newocto" in OS.get_cmdline_user_args()      # 章鱼贴地的新画法还没做完，默认不用，见 PROJECT.md
	var old_octo := n == "octo" and "--old-octo" in OS.get_cmdline_user_args()      # 主角换成穿大衣的那版了，这个开关换回老章鱼
	player.set_look((load("res://planets/scripts/look_octo_new.gd") if new_octo else LOOKS[n] if old_octo or n != "octo" or not newlook else load("res://planets/scripts/look_hero.gd")).new())
	if n == "octo":
		player.look.seen_fn = func() -> bool: return patrols.any(func(p): return p.in_sight(player.position))
		player.look.watcher_fn = func() -> float:
			var best := NAN              # 260 像素以内最近的那个
			for p in patrols:
				var d := absf(p.position.x - player.position.x)
				if d < 260.0 and (is_nan(best) or d < absf(best - player.position.x)): best = p.position.x
			var ufo: Node2D = people.law.drone if is_instance_valid(people.law.drone) else null          # 飞碟也算
			if is_nan(best) and ufo and ufo.press > 0.1: best = ufo.at.x
			return best

## 一天四段的接口：换一段 = 这一段的人上场，其余的下场。world.json 里每个人可以写 when（["noon"] 这样），不写就一直在。
## 这里是一下全换，自测和 --part= 用。玩的时候天自己往下走，看不见的才换，见 day.gd。
func set_part(p: String) -> void:
	part = p
	if area.town: area.town.set_part()
	for c in area.crowds: c.reset()
	people.reset()

## 光在哪一段。天自己走的时候光先变，变完了人才换（day.gd）
func light_part() -> String:
	return day.sky if day.on else part

## 启动参数 --who=rest:sand_dozer,pace:sand_pacer 临时换长相，不用改 world.json
func who(spec: Dictionary) -> Dictionary:
	for a in OS.get_cmdline_user_args():
		if not a.begins_with("--who="): continue
		for part in a.substr(6).split(","):
			if part.get_slice(":", 0) == spec.kind:
				spec = spec.duplicate()
				spec.who = part.get_slice(":", 1)
	return spec

## 把人放到节点上。门开在没有地面的梯子头上时（换层井、供暖站），直接抓着梯子，不会一进门就掉下去
func enter_at(key: String) -> void:
	key = area.key(key)
	var at: Vector2 = area.v(area.nodes[key])
	player.place(at + Vector2(0, -1))
	for l in area.ladders:
		for end in ["a", "b"]:
			if l[end] == key and not l["top_floor" if absf(at.y - l.top.y) < absf(at.y - l.bottom.y) else "bottom_floor"]:
				player._grab(l)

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
	var p: Vector2 = player.position + people.law.cam_off          # 走到摊前时往摊主那边挪一点
	var to := _cam_at(p, area.town.lean(p.x - FOOT_X, VIEW.x) if newlook and area.town else 0.0)          # 进了屋往屋子正中收
	var q: Vector3 = area.opens.peek()                             # 刚打通一条路：动静在屏幕外头，镜头挪过去看着它放完，再回来
	return to if q.z <= 0.0 else to.lerp(area.cam_at(Vector2(q.x - VIEW.x / 2 + FOOT_X, q.y - VIEW.y / 2 + area.foot_at(Vector2(q.x, q.y))), FOOT_X, VIEW), q.z)

func _cam_at(p: Vector2, dx := 0.0) -> Vector2:
	var to: Vector2 = area.cam_at(p, FOOT_X, VIEW, dx)
	return area.gou.cam(to, p) if area.gou else to                # 凉沟：从黑道钻出来那一下滑过去，出口台上往下看一眼

func _apply_cam(dt: float) -> void:
	var origin := cam_pos.round()
	# 匀速跟拍时只把人和镜头的间距取整，避免两者轮流跨过半像素。
	# 到地图边缘、进屋或看机关时，镜头有自己的目标，仍按世界坐标取整。
	if _following_x:
		origin.x = roundf(player.position.x) - roundf(player.position.x - cam_pos.x)
	cam.position = origin + VIEW / 2
	cam.force_update_scroll()
	area.sync_parallax(origin)
	if area.stream:
		area.stream.also = _also(origin)
		area.stream.tick(Rect2(origin, VIEW), player.feet(), dt)

## 除了镜头里的，还有哪些地方要先备好：绕圈时接缝那一头的同一处；离路口 300 像素以内，路口通到的那一处
func _also(origin: Vector2) -> Array[Rect2]:
	var out: Array[Rect2] = []
	var ring: Dictionary = area.ring_at(origin.x + VIEW.x / 2)
	if ring.wrap: out.append(Rect2(origin + Vector2(ring.w if origin.x - ring.x0 < ring.w / 2.0 else -ring.w, 0), VIEW))
	for g in area.gates:
		if absf(g.pos.x - player.position.x) < 300.0 and absf(g.pos.y - player.position.y) < 300.0: out.append(Rect2(_cam_at(g.to).round(), VIEW))
	var q: Vector3 = area.opens.peek()                             # 镜头要挪过去看的那一片
	if q.z > 0.0: out.append(Rect2(Vector2(q.x, q.y) - VIEW / 2, VIEW))
	return out

# ---------------------------------------------------------------- 绕一圈、往里走
const PAST := 64.0                   # 走过接缝多远才挪。来回踩着接缝不会一直挪

## 能绕圈的地图：走过接缝一小段，把她和镜头一起挪回去一整圈。两头的图、路、人都一样，所以看不出来
func _wrap(past := PAST) -> void:
	if area.stream == null or player.state == "climb" or player.look.hide_state() != player.look.FREE or area.near_fork(): return
	var ring: Dictionary = area.ring_at(player.position.x)
	if not ring.wrap: return
	var at: float = player.position.x - ring.x0
	var dx: float = -ring.w if at > ring.w + past else ring.w if at < -past else 0.0
	if dx == 0.0: return
	player.hop_ring(dx)
	cam_pos.x += dx
	area.laps -= int(signf(dx))

## 跟前的路口现在按哪个键走：{gate, key "up" / "down" / "interact"}。没有路口返回空。
## ↑ 还管爬梯子、进屋，↓ 还管下梯子、选路、跳下平台、出屋：挨在一起时谁离得近算谁的，一样近就让给它们，路口改用 E。
func gate_now() -> Dictionary:
	if area.stream == null or busy or player.state != "ground" or player.locked: return {}
	var f: Vector2 = player.feet()
	var g: Dictionary = area.gate_near(f)
	if g.is_empty() or not allowed(g.requires) or people.law.shut(g): return {}
	var mine := absf(g.pos.x - f.x)
	var other := INF
	var l: Dictionary = area.ladder_at(player.position, g.dir)
	if not l.is_empty(): other = absf(area.ladder_x(l, clampf(f.y, l.top.y, l.bottom.y)) - f.x)
	var id: String = area.town.door_at(f) if g.dir < 0 else area.town.way_out(f)
	if id != "":
		for d in area.town.houses[id].doors: other = minf(other, absf(d.x - f.x))
	if g.dir > 0 and player.down_does() in ["stair", "fork", "drop", "cross"]: other = 0.0
	return {"gate": g, "key": "interact" if other <= mine else "up" if g.dir < 0 else "down"}

const MOUTH := preload("res://planets/scripts/mouth.gd")
const DUST := Color8(214, 184, 158)  # 走进远处时蒙上来的那层土色

## 顺着路口走到另一圈：她往里走几步淡进土色里，那一头再走出来。那边的图早就在后台备好了，不用等
func travel(g: Dictionary) -> void:
	if busy: return
	busy = true
	player.frozen = true
	var two: Array = MOUTH.pair(self, g)
	if not two.is_empty():                                 # 新画面里画了洞口的：照着洞口收黑、张开（mouth.gd）
		var m := MOUTH.new()
		ui.add_child(m)
		m.start(self, g, two)
		return
	var black := fade.color
	fade.color = DUST
	var tw := create_tween().set_parallel().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tw.tween_property(fade, "modulate:a", 1.0, 0.5)
	tw.tween_property(player, "modulate:a", 0.0, 0.4)
	await tw.finished
	player.place(g.to + Vector2(0, -1))
	player.wait_key = "up" if g.dir < 0 else "down"       # 键还没松：那一头就算挨着梯子也不抓
	area.laps = 0
	snap_cam()
	tw = create_tween().set_parallel().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tw.tween_property(fade, "modulate:a", 0.0, 0.6)
	tw.tween_property(player, "modulate:a", 1.0, 0.45)
	await tw.finished
	fade.color = black
	player.frozen = false
	busy = false

## mouth.gd 叫的。全黑的那一下：她到了那一头，往里站 inward 那么远
func land(g: Dictionary, inward: Vector2) -> void:
	player.place(g.to + inward + Vector2(0, -1))
	player.wait_key = "up" if g.dir < 0 else "down"
	area.laps = 0
	snap_cam()

## 张开到一半，她能走了
func landed() -> void:
	player.frozen = false
	busy = false

func _physics_process(dt: float) -> void:
	clock += dt
	_cam_elapsed += dt
	if area: _wrap()
	people.tick()
	if area == null or area.town == null: return
	var way := gate_now()
	if not way.is_empty() and player.axis() == 0 and (player.tapped(way.key) or player.tapped("interact")):
		travel(way.gate)
		player.wait_key = way.key
	elif player.state == "ground" and not player.locked and not busy:
		var into: String = area.town.door_at(player.feet())
		var out: String = area.town.way_out(player.feet())
		if into != "" and (player.tapped("up") and area.ladder_at(player.position, -1).is_empty() and (player.axis() == 0 or player.up_does() == "") or player.tapped("interact")):      # 按着左右往台阶走时，↑ 是上台阶
			area.town.enter(into)
			player.wait_key = "up"
		elif out != "" and player.tapped("down") and area.ladder_at(player.position, 1).is_empty():
			area.town.leave(out)
			player.wait_key = "down"          # 桥洞里的屋子门口是木廊：这一下只管出门，不接着落下去
	area.town.tick(dt, player)

func _process(dt: float) -> void:
	if area == null: return
	# 高刷新率下同一个物理帧可能画两次，第二次不能让镜头单独往前走。
	var elapsed := _cam_elapsed if newlook else dt
	_cam_elapsed = 0.0
	if elapsed > 0.0:
		var target := _cam_target()
		_following_x = newlook and not player.carried and absf(player.velocity.x) > 1.0 and absf(target.x - player.position.x + FOOT_X) < 0.01
		cam_pos = cam_pos.lerp(target, 1.0 - exp(-elapsed / CAM_SMOOTH))
	_apply_cam(dt)
	_update_prompt()
	if busy or player.sim_on or player.locked or player.stun > 0.0 or Engine.get_physics_frames()<=player.consumed_until: return
	if Input.is_action_just_pressed("lang"):
		lang = (lang + 1) % 3
		GameSettings.set_lang(LANGUAGES[lang])
	if player.hands: return                                # 拉着大衣看包，E 是放下
	var door: Dictionary = area.door_near(player.position)
	var act: Dictionary = _act_here()
	var wants_door: bool = Input.is_action_just_pressed("interact") and act.is_empty() or \
		(Input.is_action_just_pressed("up") and area.ladder_at(player.position, -1).is_empty())
	if wants_door and not door.is_empty(): use_door(door)
	if Input.is_action_just_pressed("interact") and not act.is_empty(): use_action(act)

func use_door(door: Dictionary) -> void:
	if player.state != "air" and allowed(door.requires) and area_exists(door.to): go(door)

func use_action(act: Dictionary) -> void:
	if act.kind == "": set_flag(act.flag, not flag(act.flag))
	elif player.state == "ground": area.opens.press(act)

func word(k: String) -> String:
	return str(words[k][lang]) if words.has(k) else k

func _door_label(d: Dictionary) -> String:
	var goal: String = d.to
	var dest: String = d.entry
	if goal == "snow_orefold" and area.id == goal:
		goal = "upper" if area.v(area.nodes[dest]).y < player.position.y else "lower"
	elif goal == "snow_stair":
		goal = "east" if dest.begins_with("east") else "west"
	elif goal in ["snow_solarium", "snow_quarters"] and words.has(dest):
		goal = dest
	if words.has("%s.%s" % [d.to, dest]): goal = "%s.%s" % [d.to, dest]
	var s := "E  " + word(goal)
	if not allowed(d.requires):
		s += "  /  " + word("locked" if d.requires == "badge" else "scanned")
	elif d.oneway:
		s += "  /  " + word("oneway")
	return s

## 调试键位和物件旁的提示共用各机关的可用判定。
const LOCAL_ACTIONS := ["粮水铺", "老瘪的铃", "糖嫂的糖", "小渠的糖", "罐口", "排队的罐子", "菜窖的手", "一碗热面", "缸婆的铃", "给缸婆的罐子", "客栈的铺盖", "快手的怀里", "路上的东西", "没人叫你去", "看包", "折跃机"]

func hint_sources() -> Array:
	var sources: Array = [people.law]
	for n in LOCAL_ACTIONS:
		var node := area.get_node_or_null(NodePath(n))
		if node: sources.append(node)
	sources.append_array(area.unders)
	if area.gou: sources.append(area.gou)
	return sources

## 只给开发者和自测的完整键位表
func hint_text() -> String:
	if area.has_node("Tether"):
		var step: String = area.get_node("Tether").bridge_hint()
		if step!="": return word(step)
	if player.hands and area.has_node("看包"): return "   ".join(area.get_node("看包").hints())
	if area.has_node("拉坯") and area.get_node("拉坯").quiet(): return ""          # 站在转盘跟前、扶着泥，一个字都不出
	var out := PackedStringArray()
	if player.look.can_hide():
		if player.look.hide_state() == player.look.HIDDEN: return "   ".join(PackedStringArray([word("hint_hidden")]) + (area.get_node("排队的罐子").hints() if area.has_node("排队的罐子") else PackedStringArray()))          # 变成罐子排着队，也能伸手
		out.append(word("hint_free"))
	var down: String = player.down_does()
	if down != "": out.append(word("hint_" + ("fork" if down == "cross" else down)))
	var up: String = player.up_does()
	if up != "": out.append(word("hint_%s_up" % up))
	if area.town and not player.locked and area.town.door_at(player.feet()) != "": out.append(word("hint_enter"))
	if area.town and not player.locked and down == "" and area.town.way_out(player.feet()) != "": out.append(word("hint_leave"))
	var way := gate_now()
	if not way.is_empty():
		# 只给已经打通的路标出另一头。与梯子重合时沿用实际判定的 E 键。
		if words.has(way.gate.goal):
			var key := "E" if way.key == "interact" else "↑" if way.key == "up" else "↓"
			out.append(key + " " + word(way.gate.goal))
		else:
			out.append(word(("hint_in" if way.gate.dir < 0 else "hint_out") + ("_e" if way.key == "interact" else "")))
	for source in hint_sources(): out.append_array(source.hints())
	if area.has_node("看包") and area.get_node("看包").hushing():      # 装不下：主角自己拉开大衣看，不出字
		var full := out.find(word("bag_full"))
		if full >= 0: out.remove_at(full)
	return "   ".join(out)

## 按住的那几件（推缸、抬板子、打结、拽绳子）。跟前有机关，E 就归机关：捡东西那几样（coat.gd、big_scale.gd……）自己先问 area.action_near()。
## 别的也按 E 的事（门、摊子、桌子、人）和机关要隔开，站在一处够不着两样
func act_held() -> bool:
	return player._held("interact")

## 跟前的机关。和区域的门在同一处的（雪原矿洞的 strike）：先归机关，开过了 E 才是进门
func _act_here() -> Dictionary:
	var a: Dictionary = area.action_near(player.position)
	return {} if not a.is_empty() and flag(a.flag) and not area.door_near(player.position).is_empty() else a

func _update_prompt() -> void:
	var say := ""
	var d: Dictionary = area.door_near(player.position)
	var a: Dictionary = _act_here()
	if not d.is_empty() and a.is_empty(): say = _door_label(d)
	if not a.is_empty() and a.kind != "":
		var why: String = area.opens.why_not(a, player.position)
		if why == "side" and a.get("reel") and not a.get("tried", false): why = "try"         # 堵着的那头也能按：东西晃一下，这才知道得从另一头来
		say = "E  " + word(a.kind) if why == "" else "E  " + word("wrong_try") if why == "try" else word("wrong_side" if why == "side" else why)
	elif not a.is_empty(): say = "E  " + word(a.flag) + ("  ON" if flag(a.flag) else "")
	if dev_keys:
		var keys := hint_text()
		if hint.text != keys:
			hint.text = keys
			hint.size.y = 0
			hint.position.y = VIEW.y - 5 - hint.get_minimum_size().y
	hint.visible = dev_keys and not hint.text.is_empty() and not busy
	focus.refresh(self, a, d, say)

# ---------------------------------------------------------------- 自测（headless）
## 每个区域：出生点站得住；镜头走到四角每层图都盖得住；每条地面路两个方向都走得通、脚在路上；每架梯子上下爬得通；
## 每个门口站得住；每扇门真的过一次。最后从星球的出发点一路走着（不瞬移）去每个区域再走回来（只测有 links 的星球）。
var fails := 0
var checks := 0

func _ok(cond: bool, what: String) -> void:
	checks += 1
	if not cond:
		fails += 1
		print("FAIL ", what)

func _frames(n: int) -> void:
	for i in n: await get_tree().physics_frame

var _kept: Variant = null            # 自测来回过几百次门：读过的背景留着，不每次重读。平时是 null，走了就放掉

func selftest() -> void:
	player.sim_on = true
	_kept = {}
	for f in ["pass", "badge", "fanoff", "coldheat"]: flags[f] = true
	var planets: Array = world.planets.keys()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--planet="): planets = [a.substr(9)]
	var incoming := {}   # 区域 → 别的区域的门把人送进来的入口节点
	for src in planet_of:
		for d in doors_of(src):
			if not incoming.has(str(d.to)): incoming[str(d.to)] = []
			incoming[str(d.to)].append(str(d.entry))
	for planet in planets:
		for id in world.planets[planet].areas:
			await _area_test(id, incoming.get(id, []))
	for planet in planets:
		if world.planets[planet].has("links"): await _tour_test(planet)
	print("SELFTEST %s checks=%d fails=%d" % ["PASS" if fails == 0 else "FAIL", checks, fails])
	get_tree().quit(0 if fails == 0 else 1)

func _area_test(id: String, incoming: Array) -> void:
	load_area(id, "")
	await _frames(40)
	_ok(player.is_on_floor(), "%s spawn %s 没站在地上 pos=%s" % [id, area.book.spawn, player.position])
	_cover_test(id)
	for i in area.floor_paths.size():
		await _walk_test(id, i, false)
		await _walk_test(id, i, true)
	for f in area.forks:
		await _fork_test(id, f)
	for l in area.ladders:
		await _ladder_test(id, l)
	for i in area.floor_paths.size():
		if area.floor_paths[i].kind == "platform": await _drop_test(id, i)
	# 从别处进门落在这里：每个门口节点都要站得住（或者挂在没有地面的梯子头上）
	var spots := {}
	for d in area.doors: spots[d.at] = true
	for e in incoming: spots[e] = true
	for key in spots:
		_ok(area.nodes.has(key), "%s 门口节点 %s 不存在" % [id, key])
		if area.nodes.has(key): await _stand_test(id, key)
	# 每扇门真的过一次：站到门口、认得出这扇门、淡出换区域淡入、在那头落到入口
	var doors: Array = area.doors.duplicate()
	for d in doors:
		if not area_exists(d.to):
			print("NOTE %s 门 %s → %s 还没接进新工程（别的星球）" % [id, d.at, d.to])
			continue
		load_area(id, d.at)
		await _frames(2)
		_ok(area.door_near(player.position).get("at", "") == d.at, "%s 门 %s 站在门口认不出" % [id, d.at])
		await go(d)
		await _frames(2)
		var want: Vector2 = area.v(area.nodes.get(d.entry, [-999, -999]))
		_ok(area.id == d.to and fade.modulate.a < 0.01 and player.state != "air" and player.position.distance_to(want) <= 8.0,
			"%s 门 %s → %s.%s 过不去，人在 %s %s %s" % [id, d.at, d.to, d.entry, area.id, player.position.round(), player.state])
	load_area(id, "")
	print("AREA %s paths=%d ladders=%d doors=%d" % [id, area.floor_paths.size(), area.ladders.size(), area.doors.size()])

## 镜头走到区域四角，每层图都要盖满 480×270，不然会露出空白
func _cover_test(id: String) -> void:
	var was: Vector2 = area.origin
	for box: Rect2 in ([Rect2(Vector2.ZERO, area.size_px)] if area.stream == null else area.book.rooms.map(func(r): return r.frame)):
		var end: Vector2 = box.position + (box.size - VIEW).max(Vector2.ZERO)
		for corner in [box.position, end, Vector2(end.x, box.position.y), Vector2(box.position.x, end.y), ((box.position + end) / 2).round()]:
			area.sync_parallax(corner)
			for i in area.layers.size():
				var spr: Sprite2D = area.layers[i]
				if not spr.is_visible_in_tree() or spr.name == &"小集市": continue          # 镇上的 8 层和原来的远景，哪套在用才查哪套
				var have := Rect2(spr.position, spr.region_rect.size if spr.region_enabled else spr.texture.get_size())
				if i >= area._plain and str(spr.name) != "天色":          # 8 层背景里只有天是满的，山和地上头本来就空着
					have.position.y = corner.y
					have.size.y = VIEW.y
					if area.backdrop and spr in area.backdrop.pics and area.backdrop.spans(area.backdrop.pics.find(spr), corner.x, corner.x + VIEW.x): continue
				_ok(have.encloses(Rect2(corner, VIEW)), "%s 图层 %s 盖不满：镜头在 %s，图在 %s" % [id, spr.name, corner, have])
	area.sync_parallax(was)

func _stand_test(id: String, key: String) -> void:
	player.sim = {}
	enter_at(key)
	await _frames(30)
	var at: Vector2 = area.v(area.nodes[key])
	_ok(player.state != "air" and player.position.distance_to(at) <= 8.0,
		"%s 门口 %s 站不住，落到 %s" % [id, key, player.position.round()])

# ---- 从出发点走着去每个区域再回来
## 整颗星球的图：站在「区域.节点」，能沿哪条路 / 梯子 / 门到哪个「区域.节点」
func _graph(planet: String) -> Dictionary:
	var g := {}
	for id in world.planets[planet].areas:
		var b := read_book(id)
		for i in b.paths.size():
			var p: Dictionary = b.paths[i]
			for ends in [[p.a, p.b], [p.b, p.a]]:
				_edge(g, id + "." + str(ends[0]), {"to": id + "." + str(ends[1]), "path": p})
		for w in b.get("gates", []): _edge(g, id + "." + str(w.at), {"to": id + "." + str(w.to), "gate": w})
		for m in b.get("moves", []):
			_edge(g, id + "." + str(m.a), {"to": id + "." + str(m.b), "move": m})
		for d in doors_of(id):
			_edge(g, id + "." + d.at, {"to": d.to + "." + d.entry, "door": d.at, "goal": d.to, "entry": d.entry})
	return g

func _edge(g: Dictionary, from: String, e: Dictionary) -> void:
	if not g.has(from): g[from] = []
	g[from].append(e)

## 最少步数的走法；goal 是区域名就算到了那个区域任何一处
func _route(g: Dictionary, from: String, goal: String) -> Array:
	var back := {from: []}
	var queue := [from]
	while not queue.is_empty():
		var at: String = queue.pop_front()
		if at == goal or at.get_slice(".", 0) == goal:
			var out := []
			while not back[at].is_empty():
				out.push_front(back[at][1])
				at = back[at][0]
			return out
		for e in g.get(at, []):
			if not back.has(e.to):
				back[e.to] = [at, e]
				queue.append(e.to)
	return []

func _tour_test(planet: String) -> void:
	var p: Dictionary = world.planets[planet]
	var home := "%s.%s" % [p.start, p.entry]
	var g := _graph(planet)
	load_area(p.start, p.entry)
	await _frames(20)
	for id in p.areas:
		if id == p.start: continue
		var there := _route(g, home, id)
		var steps := there.duplicate()
		if there.is_empty():
			_ok(false, "从 %s 没有路去 %s" % [home, id])
			continue
		var back := _route(g, there[-1].to, home)
		_ok(not back.is_empty(), "从 %s 没有路回 %s" % [id, home])
		steps.append_array(back)
		var names := PackedStringArray([home])
		var ok := true
		for e in steps:
			names.append(e.to)
			ok = await _travel(e)
			if not ok: break
		_ok(ok, "从 %s 走去 %s 再回来，卡在 → %s，人在 %s %s %s" % [home, id, names[-1], area.id, player.position.round(), player.state])
		if not ok:
			load_area(p.start, p.entry)
			await _frames(20)
		print("TOUR %s 来回 %d 步：%s" % [id, steps.size(), " → ".join(names)])

	await _every_edge_test(planet, g, home)

## 从 from 出发能到的地方：{节点: [上一个节点, 那一步]}，近的排前面
func _reach(g: Dictionary, from: String) -> Dictionary:
	var back := {from: []}
	var queue := [from]
	while not queue.is_empty():
		var at: String = queue.pop_front()
		for e in g.get(at, []):
			if back.has(e.to): continue
			back[e.to] = [at, e]
			queue.append(e.to)
	return back

## 从出发点开始一直走，不瞬移，直到每条路、每架梯子、每扇门的两个方向都走过一遍（折返石阶的拐弯只有连着走才测得到）。
## mine(从哪, 那一步) = 只要求走这些，路过别的不算；不写就是全部
func _every_edge_test(planet: String, g: Dictionary, home: String, mine := Callable()) -> void:
	var left := {}
	for from in g:
		for e in g[from]: if not mine.is_valid() or mine.call(from, e): left[[from, e]] = true
	var total := left.size()
	var at := home
	load_area(at.get_slice(".", 0), at.get_slice(".", 1))
	await _frames(20)
	while not left.is_empty():
		# 离得最近、还没走过的一步；走过去的路上经过的也算
		var best := []
		var back := _reach(g, at)
		for n in back:
			for e in g.get(n, []):
				if left.has([n, e]):
					best = [e]
					break
			if best.is_empty(): continue
			var to: String = n
			while not back[to].is_empty():
				best.push_front(back[to][1])
				to = back[to][0]
			break
		if best.is_empty(): break
		for e in best:
			var was := player.position
			var ok := await _travel(e)
			_ok(ok, "%s 连着走 %s → %s 走不通，从 %s 出发，人在 %s %s %s" % [planet, at, e.to, was.round(), area.id, player.position.round(), player.state])
			left.erase([at, e])
			at = e.to
			if not ok:
				load_area(at.get_slice(".", 0), at.get_slice(".", 1))
				await _frames(20)
	_ok(left.is_empty(), "%s 有 %d 步从 %s 走不到" % [planet, left.size(), home])
	print("TOUR %s 不瞬移连着走：%d 步（每条路、梯子、门两个方向）剩 %d" % [planet, total, left.size()])

## 走一步：从现在站的地方，像玩家一样按键，走到这条路 / 梯子 / 门的那一头
func _travel(e: Dictionary) -> bool:
	if e.has("door"):
		var d: Dictionary = area.door_near(player.position)
		if d.get("at", "") != e.door or player.state == "air": return false
		await go(d)
		await _frames(4)
		return area.id == e.goal and player.state != "air"
	var to: Vector2 = area.v(area.nodes[e.to.get_slice(".", 1)])
	if e.has("move"): return await _travel_move(e.move)
	if e.has("gate"):                                # 两圈之间的路口：按它提示的键，等淡出淡入完
		var way := gate_now()
		if way.is_empty() or way.gate.at != e.gate.at: return false
		player.sim = {way.key: true}
		await _frames(2)
		player.sim = {}
		for i in 200:
			await get_tree().physics_frame
			if not busy: break
		await _frames(12)
		return player.state == "ground" and player.position.distance_to(to) <= 9.0
	if e.path.kind in ["ladder", "lift"]:
		var key := "up" if to.y < player.position.y else "down"
		player.sim = {key: true}
		for i in 900:
			await get_tree().physics_frame
			if player.state == "ground" and absf(player.position.y - to.y) <= 3.0: break
		player.sim = {}
		await _frames(4)
		return player.position.distance_to(to) <= 10.0
	for i in area.floor_paths.size():
		var fp: Dictionary = area.floor_paths[i]
		if fp.a == e.path.a and fp.b == e.path.b:
			var from: String = fp.a if e.to.get_slice(".", 1) == fp.b else fp.b
			await _walk_to(to, area.fork_hint(i, from))
			return player.is_on_floor() and (player.position + Vector2(0, player.sink)).distance_to(to) <= 9.0
	return false

## walk.json 的 moves：不是沿着一条路走的一步，从节点 a 到 b。how = jump 从 fx 跳到 tx / drop 在 fx 按 ↓ 落下去 / enter、leave 进出门 / indoor 在屋里走 / step 隔一条小缝走过去 / fall 从边上走出去掉下去
func _travel_move(m: Dictionary) -> bool:
	var to: Vector2 = area.v(area.nodes[m.b])
	match m.how:
		"jump":
			for i in 4:
				if await jump(m, i): return true
				if absf(player.feet().y - area.v(area.nodes[m.a]).y) > 4.0: return false
			return false
		"drop":
			await _walk_to(Vector2(m.fx, 0), _hint(m))
			player.sim = {"down": true}
			if area.is_stairs(player.on_path): player.sim["jump"] = true      # 台阶上：↓ 是走下去，↓ + 跳才是穿过去
			await _frames(3)
			player.sim = {}
			for i in 120:
				await get_tree().physics_frame
				if i > 6 and player.state == "ground": break
		"fall":                                  # 从敞着的边上走出去，落到下面
			await _walk_to(area.v(area.nodes[m.a]), "")
			player.sim = {"right" if to.x > player.position.x else "left": true}
			var edge := player.position.y
			for i in 60:                             # 边上有一帧半空、下一帧又搭住的，要真掉下去了才算
				await get_tree().physics_frame
				if player.state != "ground" and player.position.y > edge + 4.0: break
			player.sim = {}
			for i in 180:
				await get_tree().physics_frame
				if player.state == "ground": break
		"enter", "leave":
			player.sim = {"up" if m.how == "enter" else "down": true}
			await _frames(3)
			player.sim = {}
			await _frames(4)
			if area.town.houses.values().any(func(h): return h.inside) != (m.how == "enter"): return false
	await _walk_to(to, "")
	return player.is_on_floor() and player.feet().distance_to(to) <= 9.0

## 一跳，第 n 种起跳点（0～3）。两条线上下叠着 12 像素以上的：站在底下直着往上跳，每次往里挪一点；
## 没叠着的：从边上退开几像素助跑，按住方向到快落地（过了 tx 再 8 像素松手；落脚的地方窄就写 past）
func jump(m: Dictionary, n: int) -> bool:
	var to: Vector2 = area.v(area.nodes[m.b])
	var over: bool = m.span[1] - m.span[0] >= 12.0
	var dir := signf(m.tx - m.fx)
	var key := ""
	var hint := _hint(m)
	if over: await _walk_to(Vector2(clampf(m.tx, m.span[0] + 3.0 + n * 3.0, m.span[1] - 3.0 - n * 3.0), 0), hint)
	else:
		key = "right" if dir > 0 else "left" if dir < 0 else ""
		await _walk_to(Vector2(m.fx - dir * n * 6.0, 0), hint)
	player.sim = {"jump": true}
	if key != "": player.sim[key] = true
	await _frames(12)
	for i in 120:
		await get_tree().physics_frame
		if key != "" and (m.tx - player.position.x) * dir < -float(m.get("past", 8.0)): player.sim.erase(key)
		if player.state == "ground": break
	player.sim = {}
	await _frames(4)
	if player.state != "ground": return false
	await _walk_to(to, "")
	return player.is_on_floor() and player.feet().distance_to(to) <= 9.0

## 跳、落的那条路要在分岔口选的（on = 从哪条路上）：起步时要按住哪个键
func _hint(m: Dictionary) -> String:
	if m.has("on"):
		for i in area.floor_paths.size(): if [area.floor_paths[i].a, area.floor_paths[i].b] == m.on: return area.fork_hint(i, m.a)
	return ""

## 走到 x 停稳；hint = 分岔口要按住的 ↑ / ↓
func _walk_to(to: Vector2, hint: String) -> void:
	var from := player.position.x
	for i in int(absf(to.x - from) / player.RUN_SPEED * 90.0) + 240:
		var left := to.x - player.position.x
		var brake: float = player.velocity.x * player.velocity.x * player.DECEL_TIME / (2.0 * player.RUN_SPEED)
		player.sim = {}
		if absf(left) > brake + 2.0:
			player.sim["right" if left > 0 else "left"] = true
			if not hint.is_empty() and absf(player.position.x - from) <= 16.0: player.sim[hint] = true
		elif absf(player.velocity.x) < 1.0: break
		await get_tree().physics_frame
	player.sim = {}
	await _frames(4)

func _walk_test(id: String, idx: int, reverse: bool) -> void:
	var p: Dictionary = area.floor_paths[idx].duplicate()
	var pts: Array = p.points.duplicate()
	if reverse:
		pts.reverse()
		p.a = area.floor_paths[idx].b
		p.b = area.floor_paths[idx].a
	var a: Vector2 = pts[0]
	var b: Vector2 = pts[pts.size() - 1]
	if absf(b.x - a.x) < 4.0: return
	player.place(a + Vector2(0, -1.0))
	player.sim = {}
	await _frames(12)
	var key := "right" if b.x > a.x else "left"
	var hint: String = area.fork_hint(idx, p.a)
	player.sim = {key: true}
	if not hint.is_empty(): player.sim[hint] = true
	var limit := int(absf(b.x - a.x) / player.RUN_SPEED * 60.0 * 2.0) + 90
	var reached := false
	for i in limit:
		await get_tree().physics_frame
		if absf(player.position.x - a.x) > 14.0: player.sim.erase(hint)
		if absf(player.position.x - b.x) <= 9.0 or (b.x > a.x and player.position.x >= b.x) or (b.x < a.x and player.position.x <= b.x):
			reached = true
			break
	player.sim = {}
	await _frames(6)
	_ok(reached, "%s 路 %s→%s(%s) 走不到头，停在 %s" % [id, p.a, p.b, p.kind, player.position.round()])
	if reached:
		var feet: float = player.position.y + player.sink
		if p.b in area.book.get("open_ends", []) and (player.position.x - b.x) * signf(b.x - a.x) > -5.0: return      # 敞着的头：刹车刹过了，正往下掉，本来就该这样
		_ok(player.is_on_floor() and absf(feet - area.foot_y(idx, Vector2(player.position.x, b.y))) <= 4.0,      # 过了头一两步就看接着的那条路
			"%s 路 %s→%s 走到头脚不在路上 pos=%s 目标=%s" % [id, p.a, p.b, player.position.round(), b])

## 平台：站在两头和中间，只点一下 ↓，要落到下面那层站稳（正好在梯子口就是爬着下）。底下没有地面的地方按了不许掉下去
func _drop_test(id: String, idx: int) -> void:
	var fp: Dictionary = area.floor_paths[idx]
	var a: Vector2 = fp.points[0]
	var b: Vector2 = fp.points[-1]
	for k in [0.0, 0.12, 0.5, 0.88, 1.0]:
		var x := roundf(lerpf(a.x, b.x, k))
		var y: float = area.path_y(idx, x, a.y)
		area.release_forks()
		player.sim = {}
		player.place(Vector2(x, y - 1.0))
		await _frames(12)
		if player.stood != idx: continue                    # 端点上接着别的路，站的不是这段平台
		var below: bool = area.floors_at(x).any(func(q): return q > y + 14.0)
		var from := player.position
		var walks: bool = player.down_does() in ["stair", "fork"]      # 台阶口：按住 ↓ 是自己走下台阶，不是落下去
		player.sim = {"down": true}
		await _frames(120 if walks else 3)
		player.sim = {}
		await _frames(3)
		if player.state == "climb":
			player.sim = {"down": true}
			for i in 600:
				await get_tree().physics_frame
				if player.state != "climb": break
			player.sim = {}
		await _frames(90)
		if below:
			_ok(player.is_on_floor() and player.position.y > from.y + 8.0 and (walks or absf(player.position.x - x) < 10.0),
				"%s 平台 %s→%s 站在 x=%d 按 ↓ 下不来，人在 %s" % [id, fp.a, fp.b, x, player.position.round()])
		elif walks: _ok(player.is_on_floor(), "%s 平台 %s→%s 站在 x=%d 按 ↓ 走下台阶掉下去了" % [id, fp.a, fp.b, x])
		else:
			print("NOTE %s 平台 %s→%s x=%d 底下没有地面，↓ 不落" % [id, fp.a, fp.b, x])
			_ok(player.position.distance_to(from) < 2.0, "%s 平台 %s→%s x=%d 底下是空的还掉下去了" % [id, fp.a, fp.b, x])

## 分岔口：站在每条路上、离节点 0~12 像素的地方，按住 ↑ 或 ↓ 往路里走，不许从两条路中间掉下去
func _fork_test(id: String, f: Dictionary) -> void:
	var low := -INF
	for i in f.paths:
		for dx in range(0, 60, 4): low = maxf(low, area.path_y(i, f.pos.x + f.dir * dx, f.pos.y))
	for i in f.paths:
		for dx in range(0, 13, 3):
			var x: float = f.pos.x + f.dir * dx
			for hint in ["up", "down"]:
				area.release_forks()
				player.sim = {}
				player.place(f.pos + Vector2(0, -200))      # 先离开岔口：上一趟关着的那条要等一帧才真的开
				await _frames(2)
				player.place(Vector2(x, area.path_y(i, x, f.pos.y)))
				player._board(i)
				player.lift = 0.0
				player.stood = i
				await _frames(6)
				player.sim = {hint: true, ("right" if f.dir > 0 else "left"): true}
				await _frames(14)
				player.sim = {}
				await _frames(16)
				_ok(player.is_on_floor() and player.position.y <= low + 4.0, "%s 分岔口 %s 站在 %s→%s 离节点 %d 按 %s 掉下去了，人在 %s" %
					[id, f.node, area.floor_paths[i].a, area.floor_paths[i].b, dx, hint, player.position.round()])

func _ladder_test(id: String, l: Dictionary) -> void:
	var top: Vector2 = l.top
	var bottom: Vector2 = l.bottom
	player.place(bottom + Vector2(0, -1))
	if not l.get("bottom_floor", true): player._grab(l)
	player.sim = {}
	await _frames(8)
	player.sim = {"up": true}
	var limit := int((bottom.y - top.y) / player.CLIMB_SPEED * 60.0 * 1.6) + 60
	for i in limit:
		await get_tree().physics_frame
		if player.state != "climb" and player.position.y <= top.y + 2.0: break
	player.sim = {}
	await _frames(10)
	_ok(player.position.distance_to(top) <= 10.0, "%s 梯子 %s↔%s 往上爬不到顶，停在 %s 顶=%s" % [id, l.a, l.b, player.position.round(), top])
	player.place(top + Vector2(0, -1))
	if not l.get("top_floor", true): player._grab(l)
	await _frames(8)
	player.sim = {"down": true}
	for i in limit:
		await get_tree().physics_frame
		if player.state != "climb" and player.position.y >= bottom.y - 2.0: break
	player.sim = {}
	await _frames(10)
	_ok(player.position.distance_to(bottom) <= 10.0, "%s 梯子 %s↔%s 往下爬不到底，停在 %s 底=%s" % [id, l.a, l.b, player.position.round(), bottom])
