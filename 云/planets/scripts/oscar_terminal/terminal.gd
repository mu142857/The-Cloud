extends Node2D
## 奥斯卡星第四站，星际折跃站。六层厅，一部电梯。接线和还空着的地方见 docs/奥斯卡折跃站_接线.md。
## 直接按 F6 打开就能走，从 1 层地铁口起。进来之前写一个标记，换别的入口：
##   get_tree().set_meta(&"oscar_terminal_entry", "warp")    从砂岩星折跃过来，2 层，从接收机里掉下来
##   get_tree().set_meta(&"oscar_terminal_entry", "metro")   从地铁站台进来，1 层
##   get_tree().set_meta(&"oscar_terminal_entry", "back:snow")   从别的星球回来，从那扇门里走出来，站在门前
## 3 到 6 层有八扇门，一扇一颗星球，都不用票。去哪、能不能去只问 far.gd 的 open(id)、go(tree, id)。
## 命令行：--floor=4 直接到那层；--warp；--back=snow；--lift_check 六层互相都坐一遍，对完就退；
## --terminal_trip_test 大厅、站台换着场景真走一遍；--terminal_doors_test 八扇门挨个走进去、走出来（都在 trip_check.gd）。
const LIFT := preload("res://planets/scripts/oscar_terminal/lift.gd")
const HALL := preload("res://planets/scripts/oscar_terminal/hall.gd")
const CAB := preload("res://planets/scripts/oscar_terminal/cab.gd")
const BODY := preload("res://planets/scripts/oscar_terminal/body.gd")
const RIDER := preload("res://planets/scripts/oscar_terminal/rider.gd")
const DEPART := preload("res://planets/scripts/oscar_terminal/depart.gd")
const FAR := preload("res://planets/scripts/oscar_terminal/far.gd")
const DIALOG := preload("res://scripts/story_dialogue.gd")
const BAG := preload("res://planets/scripts/oscar_bag.gd")
const ROBE := preload("res://planets/scripts/oscar_robe.gd")
const FARE := preload("res://planets/scripts/oscar_metro/fare.gd")
const BELL := preload("res://audio/sfx/bell_soft.wav")
const TAP := preload("res://audio/sfx/rail_tap.wav")
const TALK := "res://planets/data/oscar_terminal_talk.json"
const ENTRY := &"oscar_terminal_entry"
const FROM_HALL := &"oscar_terminal_from_hall"
## 1 层那扇站台门通到哪个场景。空着的时候门前没有提示。
const PLATFORM := "res://planets/scenes/oscar_terminal_platform.tscn"
const PLATFORM_X := 952.0
## 接机牌上写的字，依次是英、中、法。牌子里头宽 50 格。
const PICKUP := ["Maury", "莫里", "Maury"]
## 说话时对话框指着头顶多高。没写的用帧图的高；6 层门里那位只剩两条腿，上头全是光点。
const TALL := {"6/stilt": 40.0}
## 门：站多近算在门前；提示上写什么，依次是英、中、法。
const PORTAL_NEAR := 34.0
const PORTALS := {
	"forest": ["To the Forest", "去森林", "Vers la forêt"],
	"river": ["To the Riverbank", "去河岸", "Vers le rivage"],
	"reed": ["To the Reed Fields", "去芦苇地", "Vers la roselière"],
	"fungal": ["To the Fungal Grounds", "去真菌地", "Vers les terres fongiques"],
	"cat": ["To the Catfolk World", "去猫娘星", "Vers le monde des chats"],
	"snow": ["To the Snowfield", "去雪原", "Vers la plaine de neige"],
	"cloud": ["To the Cloud Deck", "去云层", "Vers la mer de nuages"],
	"canyon": ["To the Sandstone Planet", "去砂岩星", "Vers la planète de grès"],
}
## 还去不了的那扇：门口睡着一只猫。
const ASLEEP := ["The cat is asleep", "猫睡着了", "Le chat dort"]
const FEET := 240.0
const INSIDE := 232.0
const FAST := 4.0                      # 按住空格，电梯快几倍
const STOP_ODDS := 0.6                 # 路过的层有人上下的时候，几成会停
const NAMES := {
	1: ["Metro", "地铁口", "Métro"],
	2: ["Arrivals", "接收大厅", "Arrivées"],
	3: ["Tickets", "柜台", "Guichets"],
	4: ["Waiting Hall", "候车厅", "Salle d’attente"],
	5: ["Night Gallery", "过夜廊", "Galerie de nuit"],
	6: ["Departures", "出发口", "Départs"],
}

signal ticked(delta: float)

var lift := LIFT.new()
var hall := HALL.new()
var cab := CAB.new()
var hero := BODY.new()
var cam := Camera2D.new()
var hud := CanvasLayer.new()
var prompt := KeyTag.new()
var pickup := Label.new()
var dialog := DIALOG.new()
var veil := ColorRect.new()
var bag := BAG.new()
var sound := AudioStreamPlayer.new()
var talk := {}
var busy := false
var in_cab := false
var ready_to_pick := false             # 站在轿厢里，可以选层
var riding := false
var car_here := false                  # 轿厢停在这层
var walk_to := NAN
var look_at_lift := false
var ticket: bool:
	get: return is_inside_tree() and get_tree().has_meta(LIFT.TICKET)      # 换场景那一帧已经不在树里了
var _hush := 0.0                       # 「猫睡着了」还挂几秒
var _door := 0                         # 折门开合的编号，新的一次顶掉旧的
var _swift := 1.0                      # 检查的时候整个跑快一点
var _checking := false
var _shut := false                     # 自测用：当场景换不过去
var _hop := false                      # 检查的时候不等人慢慢走
var _stops := 0


func _ready() -> void:
	if not GameSettings.loaded:
		GameSettings.load_and_apply()
	var args := OS.get_cmdline_user_args()
	for arg in args:
		if arg.begins_with("--lang="):
			I18n.lang = I18n.match_locale(arg.trim_prefix("--lang="))
	if "--ticket" in args:
		get_tree().set_meta(LIFT.TICKET, true)
	var menu := preload("res://planets/scripts/planet_pause.gd").new()
	menu.escape_reserved = func(): return busy
	add_child(menu)
	menu.language_changed.connect(func(_code): _refresh())
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	talk = JSON.parse_string(FileAccess.get_file_as_string(TALK))
	var entry := str(get_tree().get_meta(ENTRY, "warp" if "--warp" in args else "metro"))
	if get_tree().has_meta(ENTRY):
		get_tree().remove_meta(ENTRY)
	if entry == "warp":                # 折跃票都是来回的
		get_tree().set_meta(LIFT.TICKET, true)
	for arg in args:
		if arg.begins_with("--back="):
			entry = "back:" + arg.trim_prefix("--back=")
	var back := _find_portal(entry.trim_prefix("back:")) if entry.begins_with("back:") else {}
	var first := 2 if entry == "warp" else int(back.floor) if not back.is_empty() else 1
	for arg in args:
		if arg.begins_with("--floor="):
			first = clampi(int(arg.trim_prefix("--floor=")), 1, 6)
	# 开发地图只会给一个横坐标，所以把层数写在前头：40346 就是 4 层的 346。
	var warp_x := NAN
	if OS.is_debug_build() and get_tree().has_meta("dev_warp_x"):
		warp_x = float(get_tree().get_meta("dev_warp_x"))
		get_tree().remove_meta("dev_warp_x")
		if warp_x >= 10000.0:
			first = clampi(int(warp_x / 10000.0), 1, 6)
			warp_x = fmod(warp_x, 10000.0)
	lift.put(first)
	hall.lift = lift
	cab.lift = lift
	hall.walker = hero
	hero.slope = hall.foot
	add_child(hall)
	hero.position = Vector2(PLATFORM_X, FEET)
	if first > 1:
		hero.position.x = LIFT.data().floors[str(first)].lob + 240.0 + 170.0 * float(LIFT.data().floors[str(first)].side)
	if not is_nan(warp_x):
		hero.position.x = warp_x
	add_child(hero)
	add_child(cab)
	pickup.theme = UITheme.get_theme()
	pickup.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	pickup.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	pickup.add_theme_color_override("font_color", Color("#3a2b22"))
	pickup.size = Vector2(50, 18)
	pickup.position = Vector2(LIFT.data().sign[0] - 25, LIFT.data().sign[1] - 9)
	pickup.z_index = HALL.Z.SHADE
	add_child(pickup)
	_open(first)
	hero.stand(hero.position.x, hall.foot(hero.position.x), hero.facing)      # 落在坡上的，一上来就踩着坡
	hero.ground = FEET
	if not back.is_empty() and first == int(back.floor) and is_nan(warp_x):
		_stand_inside(back.door)
	add_child(cam)
	cam.position = Vector2(_look() + 240.0, 135)
	add_child(hud)
	_make_ui()
	sound.bus = "SFX"
	sound.volume_db = -10
	add_child(sound)
	bag.can = func() -> bool: return not busy and not in_cab
	add_child(bag)
	hall.follow(cam.position.x - 240)
	if ("--terminal_trip_test" in args or "--terminal_doors_test" in args) and not get_tree().root.has_node("TripCheck"):
		get_tree().root.add_child.call_deferred(preload("res://planets/scripts/oscar_terminal/trip_check.gd").new())
	if entry == "warp" or not back.is_empty():      # 那头是白着过来的，这头从白里亮出来
		veil.color = Color.WHITE
	if "--lift_check" in args:
		_check()
	elif "--leap_dump" in args:
		_leap_dump(args)
	elif entry == "warp" and first == 2:
		_fall_in()
	elif not back.is_empty() and first == int(back.floor) and is_nan(warp_x):
		_come_out(back.door)
	elif first == 1 and is_nan(warp_x):
		_come_in()


func _make_ui() -> void:
	hud.layer = 6
	hud.add_child(prompt)
	hud.add_child(dialog)
	veil.size = Vector2(480, 270)
	veil.color = Color("#0d141b")
	veil.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud.add_child(veil)
	create_tween().tween_property(veil, "modulate:a", 0.0, 0.32)
	_refresh()


## 换到第 f 层的厅。
func _open(f: int) -> void:
	hall.build(f, _taken(f))
	hero.bounds = Vector2(30, hall.wide - 30.0)
	hero.set_light(hall.light())
	pickup.visible = f == 4
	pickup.text = I18n.row_text(PICKUP)


## 原来等在那层的那位，这会儿是不是在车里。
func _taken(f: int) -> bool:
	var info: Dictionary = LIFT.data().floors[str(f)]
	return info.has("wait") and cab.riders.any(func(one: RIDER) -> bool: return one.who == info.wait.who)


# ---------------------------------------------------------------- 每一帧
func _process(delta: float) -> void:
	hero.dir = 0
	cab.hero.dir = 0
	if DevWarp.visible:
		return
	var quick := riding and Input.is_key_pressed(KEY_SPACE)
	var left := minf(delta, 0.05) * _swift * (FAST if quick else 1.0)
	while left > 0.0:                  # 快进是多走几小步，不是一步迈大
		var d := minf(left, 1.0 / 60.0)
		left -= d
		lift.step(d, in_cab)
		if in_cab or cab.bar > -1000.0:
			cab.step(d)
		ticked.emit(d)
	cab.ticket = ticket
	hall.visible = not (in_cab and cab.bar <= -1000.0)
	if hall.visible:
		hall.step(minf(delta, 0.05))
	var who := cab.hero if in_cab else hero
	if not is_nan(walk_to):
		who.dir = signi(int(signf(walk_to - who.position.x)))
	elif not busy and not in_cab and not bag.shown:
		who.dir = int(Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT)) - int(Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT))
		who.fast = Input.is_key_pressed(KEY_SHIFT)
	elif who.dir == 0 and not who.puppet:
		who.vel = 0.0
	cam.position.x = roundf(move_toward(cam.position.x, _look() + 240.0, 510 * delta))
	hall.follow(cam.position.x - 240)
	_hush = maxf(0.0, _hush - delta)
	_refresh()


func _look() -> float:
	return hall.lob if look_at_lift else clampf(roundf(hero.position.x) - 240.0, 0, hall.wide - 480.0)


func _wait(seconds: float) -> void:
	while seconds > 0.0:
		seconds -= await ticked


## 按时间从 0 到 1 走一段，每一小步叫一次。
func _over(seconds: float, each: Callable) -> void:
	var t := 0.0
	while t < seconds:
		t += await ticked
		each.call(minf(1.0, t / seconds))


func _walk(who: BODY, x: float) -> void:
	if _hop:
		who.stand(x, who.ground, who.facing)
		return
	walk_to = x
	who.fast = false
	var last := who.position.x
	while absf(who.position.x - x) > 1.5 and (who.position.x - x) * (last - x) > 0.0:
		last = who.position.x
		await ticked
	walk_to = NAN
	who.vel = 0.0


func _play(stream: AudioStream, pitch := 1.0) -> void:
	if stream != null and not _checking:
		sound.stream = stream
		sound.pitch_scale = pitch
		sound.play()


# ---------------------------------------------------------------- 提示
func _spot() -> String:
	if in_cab:
		return "pick" if ready_to_pick else ""
	var x := hero.position.x
	if absf(x - hall.lob - 240.0) <= 74.0:
		return "lift"
	if hall.floor_at == 1 and PLATFORM != "" and absf(x - PLATFORM_X) <= 54.0:
		return "platform"
	if not _portal(x).is_empty():
		return "portal"
	var one := _beside(x)
	return "talk" if one != null else ""


## 站在哪扇门前。门里正站着人的，再远一点是和他说话，所以那扇要走近些。
func _portal(x: float) -> Dictionary:
	for one: Dictionary in hall.doors():
		if absf(x - one.x) <= (26.0 if _ahead(one) != null else PORTAL_NEAR):
			return one
	return {}


## 哪层、哪扇：{floor, door}。没有这颗星球就是空的。
func _find_portal(id: String) -> Dictionary:
	for f in range(1, 7):
		for one: Dictionary in LIFT.data().floors[str(f)].get("doors", []):
			if one.id == id:
				return {"floor": f, "door": one}
	return {}


## 正站在这扇门里的旅客。
func _ahead(door: Dictionary) -> RIDER:
	for one in hall.people:
		if one.visible and absf(one.position.x - door.x) < 20.0:
			return one
	return null


## 身边说得上话的那位。台词还空着的，当没有。
func _beside(x: float) -> RIDER:
	var best: RIDER = null
	var all := hall.people.duplicate()
	if hall.waiting != null:
		all.append(hall.waiting)
	for one: RIDER in all:
		if one.visible and absf(one.position.x - x) < 44.0 and not _lines(one.who).is_empty():
			if best == null or absf(one.position.x - x) < absf(best.position.x - x):
				best = one
	return best


## 这层这位要说的话，一句是 [谁说, 英, 中, 法]，谁是 "them" 或 "self"。
func _lines(who: String) -> Array:
	var card: Dictionary = talk.get(str(hall.floor_at), {}).get(who, {})
	return card.get("lines", []).filter(func(row: Array) -> bool: return row.size() > 3 and I18n.row_text(row.slice(1)).strip_edges() != "")


func _refresh() -> void:
	var words := ""
	var pick := _spot()
	if riding:
		words = I18n.row_text(["Hold Space  Speed up", "按住空格  快进", "Espace (maintenir)  Accélérer"])
	elif not busy:
		match pick:
			"pick":
				var there := I18n.row_text(["Go", "出发", "Partir"]) if cab.pick != lift.floor_at else I18n.row_text(["Get off", "下车", "Sortir"])
				words = "↑ ↓   %d  %s     E  %s" % [cab.pick, I18n.row_text(NAMES[cab.pick]), there]
			"lift":
				words = "E  " + I18n.row_text(["Lift", "电梯", "Ascenseur"])
			"platform":
				words = "E  " + I18n.row_text(["Platform", "站台", "Quai"])
			"portal":
				var id: String = _portal(hero.position.x).id
				words = I18n.row_text(ASLEEP) if _hush > 0.0 and id == "cat" else "E  " + I18n.row_text(PORTALS[id])
			"talk":
				words = "E  " + I18n.row_text(["Talk", "说话", "Parler"])
	prompt.visible = words != ""
	if words == "":
		return
	prompt.text = words
	var at := _under(pick)
	if riding or is_nan(at):
		prompt.rest(FEET + 7.0)
	else:
		prompt.under(at, FEET + 2.0 if pick == "portal" else FEET)      # 雪和沙铺到 248 行，提示从 249 行挂起


## 那样东西在屏幕的哪一列。电梯里选楼层挂在按钮盘底下。
func _under(spot: String) -> float:
	var left := cam.position.x - 240.0
	match spot:
		"lift": return hall.lob + 240.0 - left
		"platform": return PLATFORM_X - left
		"portal": return float(_portal(hero.position.x).x) - left
		"talk": return _beside(hero.position.x).position.x - left
		"pick": return (CAB.button(1).get_center().x + CAB.button(6).get_center().x) * 0.5
	return NAN


func _unhandled_input(event: InputEvent) -> void:
	if DevWarp.visible:
		return
	var key := event as InputEventKey
	if dialog.is_open():
		if key != null and key.keycode == KEY_F:
			key = key.duplicate()
			key.keycode = KEY_E
			dialog.handle_input(key)
		else:
			dialog.handle_input(event)
		return
	if busy or not is_nan(walk_to):
		return
	var spot := _spot()
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and event.pressed:
		if spot == "pick":
			for f in range(1, 7):      # 按钮很小，点的时候往外放宽一圈
				if CAB.button(f).grow_individual(6, 0, 6, 0).has_point(event.position):
					_choose(f)
					return
		if spot != "" and prompt.get_rect().has_point(event.position):
			_act(spot)
		return
	if key == null or not key.pressed or key.echo:
		return
	if spot == "pick":
		if key.keycode in [KEY_UP, KEY_W]:
			_choose(cab.pick + 1)
		elif key.keycode in [KEY_DOWN, KEY_S]:
			_choose(cab.pick - 1)
		elif key.keycode >= KEY_1 and key.keycode <= KEY_6:
			_choose(key.keycode - KEY_0)
	if key.keycode in [KEY_E, KEY_F, KEY_SPACE, KEY_ENTER, KEY_Z] and spot != "":
		_act(spot)


func _choose(f: int) -> void:
	if f < 1 or f > 6:
		return
	if not LIFT.can(f, ticket):
		_play(TAP, 0.7)
		_no_ticket()
		return
	if f != cab.pick:
		cab.pick = f
		_play(TAP)


func _act(spot: String) -> void:
	match spot:
		"lift":
			_enter()
		"pick":
			if cab.pick == lift.floor_at:
				_leave()
			else:
				_ride(cab.pick)
		"talk":
			_chat(_beside(hero.position.x))
		"platform":
			_go_down()
		"portal":
			_go_through(_portal(hero.position.x))


# ---------------------------------------------------------------- 去站台、去别的星球
## 走到门正中，背过身进去，暗下来，换成站台。
func _go_down() -> void:
	busy = true
	await _walk(hero, PLATFORM_X)
	hero.view = BODY.BACK
	await _wait(0.12)
	hall.walker_in = true
	veil.color = Color("#0d141b")
	create_tween().tween_property(veil, "modulate:a", 1.0, 0.36).set_delay(0.14)
	await _sink(hero, INSIDE, 0.5)
	get_tree().set_meta(FROM_HALL, true)
	if get_tree().change_scene_to_file(PLATFORM) == OK:
		return
	get_tree().remove_meta(FROM_HALL)
	veil.modulate.a = 0.0
	hall.walker_in = false
	hero.rise(FEET)
	hero.view = BODY.SIDE
	busy = false


## 走到门正中按 E：背过身，迈过门槛，人在门里站住了画面才白，全白了才换场景。
## 走法、秒数和 tools/oscar_terminal/doorway.py 的离线预览一样。没去成就从门里走回来。
func _go_through(door: Dictionary) -> void:
	if door.is_empty():
		return
	busy = true
	if not FAR.open(door.id):          # 猫还睡着：让开一点，看它睁一只眼
		if absf(hero.position.x - door.x - 24.0) > 14.0:
			await _walk(hero, door.x + 24.0)
		hero.facing = -1
		if door.id == "cat":
			hall.wink()
			_hush = 2.2
		_play(TAP, 0.6)
		busy = false
		return
	var ahead := _ahead(door)
	if ahead != null:
		await _dissolve(ahead)
	await _walk(hero, door.x)
	var there: String = FAR.PLACES[door.id].scene
	var plain := DisplayServer.get_name() == "headless"      # 无窗口的时候没有后台读场景
	if not plain:                      # 背过身就开始读，黑下来的时候多半读好了
		ResourceLoader.load_threaded_request(there)
	hero.view = BODY.BACK
	await _wait(0.12)
	await _cross(door, true)
	await _wait(0.18)
	veil.color = Color.WHITE           # 那边落地是从白里亮出来，这边也白，过门中间不跳
	await _over(0.36, func(u: float) -> void: veil.modulate.a = u)
	await _wait(0.06)
	var kept: Resource = null if plain else ResourceLoader.load_threaded_get(there)      # 拿在手里，go() 里那一下就不用再读
	if not _shut and FAR.go(get_tree(), door.id):
		return
	kept = null
	await _over(0.3, func(u: float) -> void: veil.modulate.a = 1.0 - u)
	await _come_out(door)


## 门里那位先散完，从头往下。
func _dissolve(who: RIDER) -> void:
	var dots := DEPART.new()
	dots.z_index = HALL.Z.MOTE
	add_child(dots)
	var tall := float(who.card.h)
	who.material = DEPART.skin(Vector2(who.card.w, tall))
	_play(BELL)
	await _over(0.7, func(u: float) -> void:
		var row := roundf(lerpf(tall * 0.4, tall + 2.0, u))
		who.material.set_shader_parameter("gone", row)
		dots.puff(who.position + Vector2(0, float(who.card.oy) + row), 12.0, 34.0, get_process_delta_time()))
	who.hide()
	get_tree().create_timer(1.4).timeout.connect(dots.queue_free)


## 迈过门槛。脚从门前那一行挪到门里那一行，过了门洞的底边就换到墙后头，门框、雪、水自然挡在前面。
func _cross(door: Dictionary, inward: bool) -> void:
	var near := float(door.foot)
	var deep := float(door.deep)
	hero.ground = near if inward else deep
	hero.march = true
	await _over(0.62, func(u: float) -> void:
		var k := smoothstep(0.0, 1.0, u)
		var y := roundf(lerpf(near, deep, k) if inward else lerpf(deep, near, k))
		hero.rise(y)
		_behind(y <= float(door.edge) + 3.0 and (inward or u < 1.0))
		if hall.walker_in:             # 门洞没多宽，摊开的触手往里收
			hero.gather(18.0, get_process_delta_time()))
	hero.march = false


## 人在墙后头（门里）还是墙前头。
func _behind(yes: bool) -> void:
	hall.walker_in = yes
	hero.z_index = HALL.Z.INDOOR if yes else HALL.Z.HERO
	hero.slope = Callable() if yes else hall.foot


func _stand_inside(door: Dictionary) -> void:
	var ahead := _ahead(door)          # 从这扇门里出来的时候，原来站在门里那位已经走了
	if ahead != null:
		ahead.hide()
	_behind(true)
	hero.stand(door.x, door.deep)
	hero.view = BODY.FRONT


## 从门里走出来，站到门前。
func _come_out(door: Dictionary) -> void:
	busy = true
	_stand_inside(door)
	await _wait(0.3)
	await _cross(door, false)
	_behind(false)
	hero.ground = FEET
	hero.perch()
	await _wait(0.12)
	hero.view = BODY.SIDE
	hero.facing = 1
	busy = false


## 开发地图认自己在哪：层数写在前头，和 dev_warp.json 里的 x 一样。
func dev_map_x() -> float:
	return hall.floor_at * 10000.0 + hero.position.x


# ---------------------------------------------------------------- 说话
func _chat(one: RIDER) -> void:
	busy = true
	hero.facing = 1 if one.position.x > hero.position.x else -1
	await _say_all(talk[str(hall.floor_at)][one.who], _lines(one.who), one)
	busy = false


func _say_all(card: Dictionary, lines: Array, one: RIDER) -> void:
	for row: Array in lines:
		var mine: bool = row[0] == "self"
		var at := _above(null if mine else one, mine)
		var named: String = I18n.row_text(["You", "你", "Vous"]) if mine else I18n.row_text(card.get("name", [""]))
		await dialog.say(named, UITheme.ACCENT if mine else UITheme.WARM, I18n.row_text(row.slice(1)), func(): return at)
	dialog.close_box()


## 对话框的尖角落在哪（屏幕坐标）。one 是说话的那位，mine 是主角自己；都不是就是电梯在说，指着按钮。
func _above(one: RIDER, mine: bool) -> Vector2:
	if in_cab:
		return Vector2(cab.hero.position.x, FEET - 72.0) if mine else CAB.button(6).get_center() - Vector2(0, 8)
	var from: Node2D = hero if one == null else one
	var tall := 66.0 if one == null else float(TALL.get("%d/%s" % [hall.floor_at, one.who], minf(110.0, -float(one.card.oy))))
	return Vector2(from.position.x - cam.position.x + 240.0, from.position.y - tall - 6.0)


## 没有回程票按顶层。那句提示归作者写，空着就只响一下。
func _no_ticket() -> void:
	var card: Dictionary = talk.get("no_ticket", {})
	var lines: Array = card.get("lines", []).filter(func(row: Array) -> bool: return row.size() > 3 and I18n.row_text(row.slice(1)).strip_edges() != "")
	if lines.is_empty():
		return
	busy = true
	await _say_all(card, lines, null)
	busy = false


# ---------------------------------------------------------------- 电梯
## 折门开、关。开是快起慢停，关是慢起慢停。
func _gate(to: float, seconds: float) -> void:
	_door += 1
	var mine := _door
	var from := lift.open
	var t := 0.0
	_play(FARE.sound("doors"), 1.15)
	while t < seconds and mine == _door:
		t += await ticked
		if mine == _door:
			var u := minf(1.0, t / seconds)
			lift.open = lerpf(from, to, 1.0 - pow(1.0 - u, 3.0) if to > from else smoothstep(0.0, 1.0, u))


## 按了电梯：车从旁边那层过来，主角一边走到门边等；门开，走到正中，背过身进去；铜门横扫，换成轿厢里。
func _enter() -> void:
	busy = true
	look_at_lift = true
	var middle := hall.lob + 240.0
	if not car_here:
		var y := LIFT.level_y(hall.floor_at)
		var from := 1.0 if hall.floor_at == 6 else -1.0
		lift.open = 0.0
		var side := -82.0 if hero.position.x < middle else 82.0
		_walk(hero, middle + side)
		await _over(2.3, func(u: float) -> void: lift.y = y + from * 320.0 * pow(1.0 - u, 2.2))
		lift.put(hall.floor_at)
		lift.bob.v = 30.0
		car_here = true
		cab.roll()
		_reset_outside()
		_play(BELL)
		while not is_nan(walk_to):
			await ticked
		await _wait(0.2)
	if lift.open < 1.0:
		await _gate(1.0, 0.52)
	_door += 1
	await _wait(0.1)
	await _walk(hero, middle)
	while absf(cam.position.x - 240.0 - hall.lob) > 0.5:
		await ticked
	await _wait(0.1)
	hero.view = BODY.BACK
	await _wait(0.15)
	hall.walker_in = true
	hero.z_index = HALL.Z.INDOOR
	await _sink(hero, INSIDE, 0.44)
	await _wait(0.05)
	cab.hero.view = BODY.FRONT
	cab.hero.z_index = CAB.Z.HERO
	cab.hero.stand(240, FEET)
	await _sweep(true)
	in_cab = true
	hero.wake(false)
	await _wait(0.2)
	cab.hero.view = BODY.SIDE
	await _walk(cab.hero, float(LIFT.data().ride.under))
	cab.hero.facing = -1
	cab.pick = lift.floor_at
	ready_to_pick = true
	busy = false


## 正着、背着迈一步：脚只高几格，手脚照走路动。
func _sink(who: BODY, to: float, seconds: float) -> void:
	var from := who.ground
	who.march = true
	await _over(seconds, func(u: float) -> void: who.rise(roundf(lerpf(from, to, smoothstep(0.0, 1.0, u)))))
	who.march = false


## 铜门横扫。进去是从左往右，左边露出轿厢；出来是从右往左，右边露出厅。门板正好盖住那条边。
func _sweep(inward: bool) -> void:
	var r: Dictionary = LIFT.data().ride
	var wide := float(r.wide)
	var x := -40.0
	cab.bar_flip = not inward
	hero.wake(true)
	_play(FARE.sound("doors"))
	while x < 480.0 + wide:
		x += float(r.sweep) * await ticked
		if inward:
			lift.open = 1.0 - smoothstep(0.0, 1.0, (x - 90.0) / 300.0)
			cab.bar = x - wide
			cab.show_to(clampf(x - 8.0, 0.0, 480.0))
		else:
			cab.bar = 480.0 - x
			cab.show_to(480.0 - clampf(x - 8.0, 0.0, 480.0))
	cab.bar = -1000.0
	cab.show_to(480.0 if inward else 0.0)


## 从这层开到 f 层，中间也许停一次。
func _ride(f: int) -> void:
	busy = true
	ready_to_pick = false
	riding = true
	_play(TAP)
	await _wait(0.25)
	var halt := _halfway(lift.floor_at, f)
	if halt > 0:
		await _go(halt)
		await _swap_people(halt)
		_stops += 1
	await _go(f)
	riding = false
	cab.pick = f
	_open(f)
	await _leave()


func _go(f: int) -> void:
	cab.jolt()
	lift.start(f)
	while lift.trip != null:
		await ticked
	_play(BELL)
	await _wait(0.3)


## 中途停哪层：那层得有人要上，或者车里有人要下。
func _halfway(a: int, b: int) -> int:
	if absi(a - b) < 2 or randf() > STOP_ODDS:
		return 0
	var able := []
	for f in range(mini(a, b) + 1, maxi(a, b)):
		if cab.leaver() != null or (_boarder(f) != null and not is_nan(cab.free_spot())):
			able.append(f)
	return 0 if able.is_empty() else able.pick_random()


func _boarder(f: int) -> RIDER:
	for one: RIDER in cab.outside[f]:
		if not one.aboard and one.who == LIFT.data().floors[str(f)].get("wait", {}).get("who", ""):
			return one
	return null


## 先下后上。下的人走出门洞，上的人走到空出来的位置。
func _swap_people(f: int) -> void:
	await _gate(1.0, 0.52)
	await _wait(0.15)
	var off: RIDER = cab.leaver()
	var on := _boarder(f)
	if off != null:
		cab.get_off(off, f)
		while off.aboard or off.position.x > 206.0:
			await ticked
	var spot: float = cab.free_spot()
	if on != null and not is_nan(spot):
		cab.get_on(on, spot)
		while not on.aboard or on.position.x > 206.0:
			await ticked
	await _gate(0.0, 0.44)
	while on != null and not on.path.is_empty():
		await ticked
	if on != null and on.aboard:
		on.flip = false
		on.act()
	for one: RIDER in cab.riders:      # 坐过了站的那只睁眼看看
		if one.who == "bat":
			one.act()
	await _wait(0.3)


## 门开，走到正中，背过身出去；铜门扫回来；厅里正面走出来。门在身后自己关上，人已经能走了。
func _leave() -> void:
	busy = true
	ready_to_pick = false
	look_at_lift = true
	cam.position.x = hall.lob + 240.0
	hall.follow(hall.lob)
	hall.walker_in = true
	hero.stand(hall.lob + 240.0, INSIDE)
	hero.view = BODY.FRONT
	hero.z_index = HALL.Z.INDOOR
	await _gate(1.0, 0.52)
	await _wait(0.1)
	await _walk(cab.hero, 240.0)
	await _wait(0.1)
	cab.hero.view = BODY.BACK
	await _wait(0.15)
	cab.hero.z_index = CAB.Z.HERO_OUT
	await _sink(cab.hero, INSIDE, 0.44)
	hall.visible = true
	in_cab = false
	await _sweep(false)
	await _wait(0.12)
	await _sink(hero, FEET, 0.4)
	hall.walker_in = false
	hero.z_index = HALL.Z.HERO
	hero.view = BODY.SIDE
	hero.facing = int(LIFT.data().floors[str(hall.floor_at)].side)
	look_at_lift = false
	busy = false
	_after()


func _after() -> void:
	var mine := _door
	await _wait(0.5)
	if mine == _door and not busy:
		await _gate(0.0, 0.44)
		# 门关上，这车人就走了。下回叫来的是另一车。
		if not busy:
			car_here = false


func _reset_outside() -> void:
	for f in range(1, 7):
		cab.clear_out(f)


# ---------------------------------------------------------------- 两个入口
func _come_in() -> void:
	busy = true
	hall.walker_in = true
	hero.stand(PLATFORM_X, INSIDE)
	hero.view = BODY.FRONT
	await _sink(hero, FEET, 0.4)
	hall.walker_in = false
	await _wait(0.12)
	hero.view = BODY.SIDE
	hero.facing = -1
	busy = false


## 从接收机里掉下来，砸进行李山后头，再从箱子里翻出来，落到楼面上。
func _fall_in() -> void:
	busy = true
	hero.stand(300, FEET)
	hero.wake(false)
	cam.position.x = _look() + 240.0
	var info: Dictionary = LIFT.data().drops
	var doll := Sprite2D.new()
	doll.centered = false
	doll.texture = HALL.art("2/hero_fall")
	doll.z_index = HALL.Z.DROP
	doll.region_enabled = true
	add_child(doll)
	await _wait(0.5)
	var top := float(info.mouth[1])
	var y := top - doll.texture.get_height()
	var v := 70.0
	while y < 196.0:
		var d: float = await ticked
		v += 430.0 * d
		y += v * d
		var cut := maxf(0.0, top - roundf(y))
		var tall := minf(doll.texture.get_height(), 236.0 - roundf(y))
		doll.region_rect = Rect2(0, cut, doll.texture.get_width(), maxf(0.0, tall - cut))
		doll.position = Vector2(300 - float(info.hero[0]), roundf(y) + cut)
	doll.queue_free()
	hall.thump(70.0)
	await _wait(0.9)
	hall.thump(24.0)
	hero.z_index = HALL.Z.DROP
	hero.ground = FEET
	hero.wake(true)
	var from := Vector2(330, 236)
	var to := Vector2(446, FEET - 1)
	hero.leap(from, to)
	await _over(0.86, func(u: float) -> void:
		var at := from.lerp(to, u) - Vector2(0, 132.0 * 4.0 * u * (1.0 - u))
		if u > 0.46:
			hero.z_index = HALL.Z.HERO
		if u < 1.0:
			hero.soar(at.round(), u)
		else:
			hero.land(to))
	await _wait(0.4)
	hero.puppet = false
	hero.vel = 0.0
	busy = false


# ---------------------------------------------------------------- 检查
## 六层两两坐一遍，三十趟，走的是游戏里真的那几个函数。时间和离线算的对一遍，开关和空台词也看一眼。
func _check() -> void:
	busy = true
	_checking = true
	var bad := []
	var worst := 0.0
	var sheet: Dictionary = LIFT.data().check
	for key: String in sheet:
		var trip := LIFT.plan(int(key[0]), int(key[2]))
		for i in sheet[key].size():
			worst = maxf(worst, absf(trip.y((i * 30 + 1) / 60.0) - float(sheet[key][i])))
	if worst > 0.6:
		bad.append("和离线预览差 %.2f 格" % worst)
	for f in range(1, 7):
		if not LIFT.can(f, false):
			bad.append("%d 层还要票" % f)
	bad.append_array(_wide_prompts())
	var stale := {}                    # 画出来的裁剪和现在的对不上的旅客
	var seen_folk := [0]
	var look := func() -> void:
		var folk: Array = cab.riders.duplicate()
		for f: int in cab.outside:
			folk.append_array(cab.outside[f])
		for one: RIDER in folk:
			if one.is_visible_in_tree():
				seen_folk[0] += 1
				if not one.fresh():
					stale[one.who] = int(stale.get(one.who, 0)) + 1
	get_tree().process_frame.connect(look)
	await _wait(0.1)
	# 先照平时的速度走一趟：走到门边、进去、上到 3 层、出来。
	hero.stand(LIFT.data().floors["1"].lob + 420.0, FEET)
	await _enter()
	if absf(cab.hero.position.x - float(LIFT.data().ride.under)) > 3.0:
		bad.append("进了轿厢没走到灯底下")
	await _ride(3)
	if hall.floor_at != 3 or absf(hero.position.x - hall.lob - 240.0) > 3.0 or hero.ground != FEET:
		bad.append("照平时走，没从 3 层出来")
	_hop = true
	_swift = 3.0
	var route := []
	for a in range(1, 7):              # 每一对都来回一次，首尾接得上
		for b in range(a + 1, 7):
			route.append([a, b])
	var seen := {}
	for pair: Array in route:
		for leg: Array in [[pair[0], pair[1]], [pair[1], pair[0]]]:
			if lift.floor_at != leg[0] or hall.floor_at != leg[0]:
				await _enter()
				await _ride(leg[0])
			while _door_moving():
				await ticked
			await _enter()
			if not in_cab or not ready_to_pick or cab.pick != leg[0]:
				bad.append("%d 层没坐进去" % leg[0])
			await _ride(leg[1])
			if in_cab or hall.floor_at != leg[1] or lift.floor_at != leg[1] or absf(lift.y - LIFT.level_y(leg[1])) > 0.01:
				bad.append("%d 到 %d 没到" % leg)
			if hero.ground != FEET or not hero.visible or cab.visible or hero.view != BODY.SIDE:
				bad.append("%d 到 %d 出门以后样子不对" % leg)
			seen["%d-%d" % leg] = true
	var said: Array = await _check_talk()
	bad.append_array(said[1])
	get_tree().process_frame.disconnect(look)
	if not stale.is_empty() or seen_folk[0] == 0:
		bad.append("旅客还画着旧的裁剪 %s" % stale)
	_swift = 1.0
	var worn := ROBE.worn
	var fps := Engine.max_fps
	var longest := 0.0
	for robe: bool in [false, true]:   # 大衣、律师袍，快机器、慢机器，各翻一次
		for rate: int in [60, 20]:
			ROBE.worn = robe
			Engine.max_fps = rate
			var got: Array = await _watch_fall()
			longest = maxf(longest, got[0])
			for one: String in got[1]:
				bad.append("%s、一秒 %d 帧翻出来：%s" % ["律师袍" if robe else "大衣", rate, one])
	ROBE.worn = worn
	Engine.max_fps = fps
	print("LIFT_CHECK 坐了 %d 对，中途停了 %d 次，和离线预览最多差 %.2f 格；台词量了 %d 句；旅客裁剪看了 %d 次；翻出来时触手最长 %.0f 格" % [seen.size(), _stops, worst, said[0], seen_folk[0], longest])
	print("LIFT_CHECK ", "通过" if bad.is_empty() and seen.size() == 30 else "没过 " + str(bad))
	get_tree().quit(0 if bad.is_empty() else 1)


## 说话。每层每位：有台词的走近了一定说得上，清空的不出提示；电梯、站台、折跃门前面不被说话抢走。
## 三种语言每一句都真的摆一次对话框：整个在屏幕里，尖角对着说话的那位。返回 [量了几句, 不对的]。
func _check_talk() -> Array:
	var bad := {}
	var count := 0
	var was := I18n.lang
	busy = false
	for f in range(1, 7):
		_open(f)
		var all := hall.people.duplicate()
		if hall.waiting != null:
			all.append(hall.waiting)
		var reached := {}
		for x in range(30, int(hall.wide) - 30, 2):
			hero.position.x = x
			var spot := _spot()
			var due := ""
			if absf(x - hall.lob - 240.0) <= 74.0:
				due = "lift"
			elif f == 1 and absf(x - PLATFORM_X) <= 54.0:
				due = "platform"
			elif not _portal(x).is_empty():
				due = "portal"
			if due != "" and spot != due:
				bad["%d 层 %d 该是 %s，出了 %s" % [f, x, due, spot]] = true
			if spot == "talk":
				var who := _beside(x)
				if not reached.has(who):
					reached[who] = []
				reached[who].append(x)
		for one: RIDER in all:
			var card: Dictionary = talk.get(str(f), {}).get(one.who, {})
			var kept: Array = card.get("lines", [])
			if not kept.is_empty() and reached.get(one, []).size() < 5:      # 至少连着十来格能说上话
				bad["%d 层 %s 有台词，走近了说不上" % [f, one.who]] = true
			hero.position.x = one.position.x if reached.get(one, []).is_empty() else float(reached[one][0])
			if not card.is_empty():
				card["lines"] = [["them", "", "", ""]]
				if _beside(hero.position.x) == one:
					bad["%d 层 %s 台词空着也出提示" % [f, one.who]] = true
				card["lines"] = kept
			if reached.get(one, []).is_empty():
				continue
			for x: float in [reached[one][0], reached[one][-1]]:              # 站在能说话的最左、最右各看一遍
				hero.stand(x, FEET)
				cam.position.x = _look() + 240.0
				for code: String in ["en", "zh", "fr"]:
					I18n.lang = code
					for row: Array in _lines(one.who):
						var mine: bool = row[0] == "self"
						var at := _above(null if mine else one, mine)
						dialog._show_line(I18n.row_text(["You", "你", "Vous"]) if mine else I18n.row_text(card.get("name", [""])), UITheme.WARM, I18n.row_text(row.slice(1)), func(): return at, false)
						await get_tree().process_frame
						dialog._place_box()
						count += 1
						var box := Rect2(dialog._box.position, dialog._box.size)
						if not Rect2(2, 2, 476, 266).encloses(box):
							bad["%d 层 %s %s 对话框出屏 %s" % [f, one.who, code, box]] = true
						if not dialog._tail.visible or absf(dialog._tail.position.x + 2.0 - at.x) > 6.0 or absf(dialog._tail.position.y + 5.0 - at.y) > 3.0:
							bad["%d 层 %s %s 尖角没对着人，差 %s" % [f, one.who, code, dialog._tail.position + Vector2(2, 5) - at]] = true
				dialog.close_box()
	_open(4)
	for code: String in ["en", "zh", "fr"]:
		I18n.lang = code
		if UITheme.font().get_string_size(I18n.row_text(PICKUP), HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x > 48.0:
			bad["接机牌 %s 放不下" % code] = true
	I18n.lang = was
	busy = true
	return [count, bad.keys()]


## 三种语言里每一句提示都放得进屏幕，也不压着脚。
func _wide_prompts() -> Array:
	var bad := []
	var was := I18n.lang
	var kept := [busy, in_cab, ready_to_pick, riding, cab.pick, hero.position]
	for code: String in ["en", "zh", "fr"]:
		I18n.lang = code
		for f in range(0, 8):          # 0 是电梯门口，1 到 6 是选层，7 是坐着的时候
			busy = false
			riding = f == 7
			in_cab = f > 0
			ready_to_pick = f > 0
			cab.pick = clampi(f, 1, 6)
			hero.position.x = hall.lob + 240.0
			_refresh()
			var box := prompt.get_rect()
			if not prompt.visible or not Rect2(4, FEET + 1.0, 472, 270.0 - FEET - 1.0).encloses(box):
				bad.append("%s 提示「%s」放不下 %s" % [code, prompt.text, box])
	busy = false
	riding = false
	in_cab = false
	var here := hall.floor_at
	for f in range(3, 7):              # 每扇门，猫那扇再看一眼「猫睡着了」
		_open(f)
		for door: Dictionary in hall.doors():
			hero.position.x = door.x
			cam.position.x = _look() + 240.0
			for code: String in ["en", "zh", "fr"]:
				I18n.lang = code
				for hush: float in [0.0, 1.0]:
					_hush = hush
					_refresh()
					var box := prompt.get_rect()
					if not prompt.visible or not Rect2(4, 249, 472, 21).encloses(box) or absf(box.get_center().x - (door.x - cam.position.x + 240.0)) > 1.5 and box.position.x > 6.5 and box.end.x < 473.5:
						bad.append("%s 门 %s 提示「%s」不对 %s" % [code, door.id, prompt.text, box])
	_hush = 0.0
	_open(here)
	I18n.lang = was
	busy = kept[0]
	in_cab = kept[1]
	ready_to_pick = kept[2]
	riding = kept[3]
	cab.pick = kept[4]
	hero.position = kept[5]
	_refresh()
	return bad


## 从接收机掉下来、翻出行李山，每一帧都看：触手不拉长、不被画布切平、一直有脚，落地那一帧六条都踩着。
func _watch_fall() -> Array:
	var bad := {}
	var far := [0.0]
	var landed := [false]
	lift.put(2)
	_open(2)
	hero.stand(446, FEET)
	await _wait(0.3)
	var usual := hero._im.get_used_rect().end.y + int(hero._pos.y)      # 平时站着，触手最低画到哪
	var look := func() -> void:
		if not hero.visible or not hero.puppet:
			return
		for l in hero.legs:
			far[0] = maxf(far[0], hero._root(l).distance_to(l.nodes[BODY.N - 1]))
		var ink := hero._im.get_used_rect()
		if hero._air >= 0.0 and hero._air < 0.08:      # 还整个藏在行李山后头
			return
		if ink.end.y > BODY.CH - 4 or ink.position.x < 2 or ink.end.x > BODY.CW - 2:
			bad["触手贴着画布边 %s" % ink] = true
		if ink.size.y < 4 or ink.size.x < 16:
			bad["看不见脚 %s，在 %.2f" % [ink, hero._air]] = true
		var low := int(hero._pos.y) + ink.end.y - usual
		if low > 1:
			bad["触手扎进地里 %d 格，在 %.2f" % [low, hero._air]] = true
		if hero._air < 0.0:
			var held := hero.legs.filter(func(l: BODY.Leg) -> bool: return l.st == BODY.GRIP and absf(l.tip.y - FEET) < 2.0).size()
			if held < 6 or absi(low) > 1:
				bad["%s脚没踩着地，踩住 %d 条，比平时站着低 %d 格" % ["" if landed[0] else "落地那一帧", held, low]] = true
			landed[0] = true
	get_tree().process_frame.connect(look)
	await _fall_in()
	get_tree().process_frame.disconnect(look)
	if far[0] > BODY.REACH_MAX:
		bad["触手拉到 %.0f 格长" % far[0]] = true
	if not landed[0]:
		bad["没看见落地"] = true
	if hero.puppet or not hero.visible or hero.z_index != HALL.Z.HERO or hero.position.distance_to(Vector2(446, FEET)) > 6.0:
		bad["没站到楼面上，在 %s" % hero.position] = true
	return [far[0], bad.keys()]


## 翻出行李山那一段，每一帧把触手的格子和大衣用的哪一格存下来，给 tools/oscar_terminal/leap.py 拼图。
func _leap_dump(args: PackedStringArray) -> void:
	_checking = true
	var dir := "user://leap/"
	for arg in args:
		if arg.begins_with("--to="):
			dir = arg.trim_prefix("--to=")
	DirAccess.make_dir_recursive_absolute(dir)
	var rows := []
	var clock := [0.0]
	var keep := func() -> void:
		if hero.visible and hero.puppet:
			clock[0] += get_process_delta_time()
			hero._im.save_png(dir.path_join("%03d.png" % rows.size()))
			var r := hero._spr.region_rect
			rows.append({"t": clock[0], "at": [hero._pos.x, hero._pos.y], "tex": hero._spr.texture.resource_path, "r": [r.position.x, r.position.y, r.size.x, r.size.y],
				"spr": [hero._spr.position.x, hero._spr.position.y], "sway": hero._hem_x * hero.facing, "push": [hero._push.x, hero._push.y], "belt": hero._coat.get_shader_parameter("belt"), "hem": hero._coat.get_shader_parameter("hem"), "z": hero.z_index, "u": hero._air, "cam": cam.position.x - 240})
	get_tree().process_frame.connect(keep)
	await _fall_in()
	hero.puppet = true
	await _wait(0.2)
	FileAccess.open(dir.path_join("rows.json"), FileAccess.WRITE).store_string(JSON.stringify(rows))
	print("LEAP ", rows.size())
	get_tree().quit()


func _door_moving() -> bool:
	return lift.open > 0.0 and lift.open < 1.0
