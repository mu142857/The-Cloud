extends Node2D
## 奥斯卡星法务部雨街上的「见习律师事务所」，2026-12-29；12-30 起能一单接一单地做。
## 推门进来 → 坐到桌后 → 拉绳开灯 → 客户进门坐下 → 听他说 → 凭据摊开自己翻（bench_*.gd）→ 给答复 → 领三百。
## 做完以后起身、留下都行；再拉一次灯绳就是叫下一位。一单怎么走全在 CASES 里那份表上，这里只管一步一步演。
## 直接打开这个场景也能从头做完。回街上之前留一个 oscar_from_office，街上照它决定主角站哪。
## 钱只走 FARE.pay()，不碰正篇存档。图和尺寸都从 kit.gd 拿。
signal pushed

const KIT := preload("res://planets/scripts/oscar_office/kit.gd")
const BODY := preload("res://planets/scripts/oscar_office/body.gd")
const STREET := preload("res://planets/scripts/oscar_office/street.gd")
const CLIENT := preload("res://planets/scripts/oscar_office/client.gd")
const BENCH := preload("res://planets/scripts/oscar_office/bench.gd")
const DIALOG := preload("res://scripts/story_dialogue.gd")
const FARE := preload("res://planets/scripts/oscar_metro/fare.gd")
const ROBE := preload("res://planets/scripts/oscar_robe.gd")
const HIRE := preload("res://planets/scripts/oscar_office/hire.gd")
const BAG := preload("res://planets/scripts/oscar_bag.gd")
## 按顺序一单一单来，做过的不再来，钱也就不会重复领。要加单，照 case_198.gd 写一份放进来。
const CASES := [
	preload("res://planets/scripts/oscar_office/case_198.gd"),
	preload("res://planets/scripts/oscar_office/case_umbrella.gd"),
]
const LAW := "res://planets/scenes/oscar_law.tscn"
const FLOOR_Y := 228.0
const SEAT_Y := 208.0                # 坐下时脚底该在的高度：手刚好搭在桌面上
const DOOR_X := 592.0
const LAMP_X := 238.0
const CORD := Vector2(248, 181)       # 灯绳的绳头。坐着时一条触手翻过桌沿来捏，站着时用手
const STOOL_X := 155.0
const PUSH_ALL := 216.0              # 椅子一共要推多远，停在客户旁边
const PUSH_ONE := 27.0
const BEHIND := 48.0                 # 推椅子时身子离椅子多远
const SCOOT := 8.0                   # 客户往边上让多少
const TILTS := {0: 1, -4: 2, -8: 3, 4: 4, 8: 5}      # 灯歪几度 → back / desk / lamp 用第几张，0 是关灯
const NIGHT := Color(0.42, 0.50, 0.52)
const LANGS := {"en": 0, "zh": 1, "fr": 2}
const SIGN := ["Trainee", "见习律师", "Stagiaire"]
const CLIENT_NAME := ["Client", "客户", "Client"]
const SELF_NAME := ["You", "你", "Vous"]
## 屋里能碰的小东西：[名字, 站在哪能碰, 点哪儿, 提示, 看见什么]。最后一项空着就只动不说话。
const THINGS := [
	["shelf", 70.0, Rect2(12, 34, 116, 190), ["Files", "卷宗", "Dossiers"], ["This whole row: \"Former Trainee v. the Firm\".", "这一排全是「前任见习律师诉本所」。", "Toute la rangée : « Ancien stagiaire c/ le cabinet »."]],
	["drawer", 184.0, Rect2(172, 200, 42, 26), ["Drawer", "抽屉", "Tiroir"], ["A stack of badges. One day each.", "一沓工牌，每张都只写了一天。", "Une pile de badges. Un jour chacun."]],
	["phone", 204.0, Rect2(183, 172, 31, 19), ["Phone", "电话", "Téléphone"], ["\"There are 41 lawyers ahead of you.\"", "「您前面还有 41 位律师。」", "« Il y a 41 avocats avant vous. »"]],
	["lamp", 220.0, Rect2(221, 146, 36, 44), ["Lamp", "台灯", "Lampe"], []],
	["sheets", 276.0, Rect2(), ["Papers", "晾着的纸", "Papiers"], []],
	["blinds", 346.0, Rect2(346, 54, 130, 36), ["Blinds", "百叶", "Stores"], []],
	["cactus", 382.0, Rect2(371, 146, 18, 25), ["Cactus", "仙人掌", "Cactus"], ["The only thing here the firm didn't issue.", "屋里只有它不是公司发的。", "La seule chose que le cabinet n'a pas fournie."]],
	["radiator", 416.0, Rect2(370, 181, 84, 47), ["Radiator", "暖气片", "Radiateur"], []],
	["bucket", 500.0, Rect2(490, 208, 22, 21), ["Bucket", "水桶", "Seau"], []],
	["robe", 526.0, Rect2(506, 102, 42, 106), ["Gown", "律师袍", "Robe"], ["One size. Worn 214 times.", "均码。已穿 214 人次。", "Taille unique. Portée 214 fois."]],
	["clock", 540.0, Rect2(506, 45, 31, 31), ["Clock", "钟", "Horloge"], ["Stopped. They still use it to mark you late.", "钟停了，迟到还是照它算。", "Arrêtée. Elle sert encore à noter les retards."]],
	["tube", -1.0, Rect2(134, 15, 90, 42), [], []],
]

const NEXT := ["Next client", "叫下一位", "Client suivant"]
## 先关掉的热点：公用的袍子现在穿在招聘的人身上，后来归了主角，墙上只剩空挂钩。字留着，挂回去的时候从这里拿掉就行。
const OFF := ["robe"]
## 桶里插着那把伞以后，水桶改叫它。
const GIFT := [["Umbrella", "伞", "Parapluie"], ["Free. Best left shut.", "免费的。最好别撑开。", "Gratuit. À ne pas ouvrir."]]

static var done := 0                  # 做完几单了。只活在这次开游戏里，不进存档

var room: Dictionary
var case := {}                        # case_198.gd 那样的一份表，里头的常量全在这
var cam := Camera2D.new()
var view := 160.0                     # 镜头左边在屋里哪儿
var look := NAN                       # 镜头要盯哪儿（左边），NAN = 跟着主角
var street := STREET.new()
var glass: Sprite2D
var back: Sprite2D
var blinds: Sprite2D
var tube: Sprite2D
var door: Sprite2D
var spill: Sprite2D
var shade_hero: Sprite2D
var shade_client: Sprite2D
var stool: Sprite2D
var bare: Sprite2D                    # 椅子上没人的时候，灯直接照着椅面
var bare_k := 0.0
var hook: Sprite2D                    # 空挂钩，盖在 back 上
var badge: Sprite2D                   # 招聘的人留在桌上的工牌，坐下时收起来
var hire: HIRE                        # 第一次进门才有，演完就没了
var bag := BAG.new()
var desk: Sprite2D
var drawer: Sprite2D
var phone: Sprite2D
var lamp: Sprite2D
var heap: Sprite2D
var gift: Sprite2D                    # 第二位客户留下的伞，插在水桶里
var chair: Sprite2D
var near: Sprite2D
var sheets: Array[Sprite2D] = []
var marks := Node2D.new()             # 桌前的牌子、滴下来的水
var hero := BODY.new()
var client := CLIENT.new()
var trainee: Sprite2D
var hud := CanvasLayer.new()
var bench: BENCH
var dialog := DIALOG.new()
var prompt := KeyTag.new()
var note := Label.new()
var veil := ColorRect.new()
var players: Array[AudioStreamPlayer] = []
var rain := AudioStreamPlayer.new()
var buzz := AudioStreamPlayer.new()

var clock := 0.0
var lit := false
var sway := 0.0                       # 台灯歪了几度
var sway_v := 0.0
var pull := 0.0                       # 灯绳还拽着多久
var reach := 0.0                      # 站着的时候，手还举在灯绳边上多久
var cord_in := 0.0                    # 还差多久够到绳头，够到了才拽
var swing := 0.0                      # 坏灯管摆到几弧度
var swing_v := 0.0
var flick := 0.0
var next_flick := 3.0
var turns: Array[Vector2] = []        # 每张纸：x 摆到几弧度，y 多快
var open := 1.0                       # 门开了几成
var open_to := 1.0
var slats := 0.0
var slats_to := 0.0
var phone_t := 0.0
var drawer_t := 0.0
var drawer_at := 0.0
var drip := 0.8
var note_t := 0.0
var shade := 0.0
var phase := "enter"                  # enter 刚进门 / free 自己走 / case 演着 / push 推椅子 / leave 出门
var seated := false
var sit := 0.0
var moving := false
var stood := Vector2.ZERO
var face := 1
var dx := 0.0                         # 椅子推出去多远
var push_t := -1.0
var push_from := 0.0
var scooted := false
var aside := 0.0                      # 客户那把椅子跟着挪了多远
var bell := 1.0                       # 屋里那把伞还有多久响一声
var speaking := ""
var pose := Vector2i(-1, -1)          # 演到哪句时主角的样子，-1 = 坐着喘气
var errand := ""                      # 点了远处的东西：走过去再动手
var finger := Vector2.INF
var held := 0.0
var told := 0.0
var step_x := 0.0


func _ready() -> void:
	if not GameSettings.loaded:
		GameSettings.load_and_apply()
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--lang="):
			I18n.lang = I18n.match_locale(arg.trim_prefix("--lang="))
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	room = KIT.data().room
	add_child(preload("res://planets/scripts/planet_pause.gd").new())
	$PlanetPause.language_changed.connect(func(_code: String) -> void: _words())
	_build()
	_hud()
	_sounds()
	_take_up(mini(done, CASES.size() - 1))
	ROBE.wake()
	if done > 0:
		_as_left()
	elif not ROBE.hired:
		lit = true
		hire = HIRE.new()
		add_child(hire)
		hire.setup(self)
		view = hire.HOLD
		cam.position.x = view + 240.0
	bag.can = func() -> bool: return phase == "free" and hire == null and not moving and not bench.is_open() and not dialog.is_open() and not dialog.menu_open()
	add_child(bag)
	_words()
	_show()
	create_tween().tween_property(veil, "modulate:a", 0.0, 0.4)


func _add(node: CanvasItem, z: int) -> void:
	node.z_index = z
	add_child(node)


func _build() -> void:
	_add(street, -10)
	glass = KIT.sprite("glass", {"cell": [130, 112], "cols": 1}, Vector2(346, 54))
	_add(glass, -9)
	back = KIT.sprite("back", room.back)
	_add(back, -8)
	hook = KIT.sprite("hook", KIT.data().hire.hook)
	_add(hook, -8)
	blinds = KIT.sprite("blinds", room.blinds)
	_add(blinds, -7)
	for i in room.sheets.at.size():
		var one := KIT.sprite("sheets", room.sheets, Vector2(room.sheets.at[i][0], room.sheets.at[i][1]))
		sheets.append(one)
		turns.append(Vector2.ZERO)
		_add(one, -7)
	tube = KIT.sprite("tube", room.tube)
	_add(tube, -7)
	door = KIT.sprite("door", room.door)
	_add(door, -7)
	spill = KIT.sprite("spill", room.spill)
	_add(spill, -6)
	shade_hero = KIT.sprite("shade_hero")
	_add(shade_hero, -6)
	shade_client = KIT.sprite("shade_client")
	_add(shade_client, -6)
	trainee = KIT.sprite("trainee", KIT.data().people.trainee)
	trainee.hide()
	_add(trainee, -1)
	stool = KIT.sprite("stool", room.stool)
	_add(stool, 0)
	bare = KIT.sprite("hire_stool", KIT.data().hire.stool)
	_add(bare, 0)
	hero.bounds = Vector2(34, 604)
	hero.solid_fn = func(p: Vector2) -> bool: return p.y >= FLOOR_Y
	hero.position = Vector2(DOOR_X, FLOOR_Y)
	hero.facing = -1
	_add(hero, 1)
	hero.set_light({
		"amb": "#86908c", "amb_amt": 0.9, "key": "#c4d2ce", "key_amt": 0.05, "dir": [0.6, -0.8], "shade": 0.18,
		"lamp": "#f6e6bc", "lamp_gain": 0.30, "lamp_fill": 0.55, "lamps": [[LAMP_X, 172, 150]]
	})
	desk = KIT.sprite("desk", room.desk)
	_add(desk, 2)
	marks.draw.connect(_draw_marks)
	_add(marks, 2)
	drawer = KIT.sprite("drawer", room.drawer)
	_add(drawer, 3)
	phone = KIT.sprite("phone", room.phone)
	_add(phone, 3)
	lamp = KIT.sprite("lamp", room.lamp)
	_add(lamp, 3)
	heap = KIT.sprite("heap", room.heap)
	heap.hide()
	_add(heap, 3)
	gift = KIT.sprite("gift", KIT.data().people.gift)
	gift.hide()
	_add(gift, -6)
	chair = KIT.sprite("chair", room.chair)
	_add(chair, 5)
	client.hide()
	_add(client, 6)
	near = KIT.sprite("near", room.near)
	_add(near, 12)
	cam.position = Vector2(view + 240, 135)
	add_child(cam)
	cam.make_current()


## 翻到第几单：谁来、墙上谁的影子、用哪张桌面。
func _take_up(i: int) -> void:
	case = CASES[i].get_script_constant_map()
	client.setup(case.CLIENT)
	shade_client.texture = KIT.art(case.SHADE)
	if bench != null:
		bench.queue_free()
	bench = case.TABLE.new()
	bench.play = sfx
	hud.add_child(bench)
	hud.move_child(bench, 0)


func _more() -> bool:
	return done < CASES.size()


## 做完出去过又回来：屋子还是走的时候那样。
func _as_left() -> void:
	lit = true
	gift.visible = done >= 2
	var before: Dictionary = CASES[done - 1].get_script_constant_map()
	if before.AFTER != "squeeze":
		return
	# 第一单：客户还挤在自己那半边等人
	client.setup(before.CLIENT)
	shade_client.texture = KIT.art(before.SHADE)
	aside = -SCOOT
	dx = PUSH_ALL
	scooted = true
	stool.z_index = 7
	client.mood = 1
	client.spot -= SCOOT
	client.show()
	client.play("squeeze")
	_pile(3)


func _hud() -> void:
	add_child(hud)
	for one: Control in [prompt, note]:
		one.modulate.a = 0.0
		hud.add_child(one)
	note.theme = UITheme.get_theme()
	note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	note.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	note.add_theme_stylebox_override("normal", UITheme.box(Color("#10191fea")))
	note.add_theme_color_override("font_color", Color("#d5dfd6"))
	note.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud.add_child(dialog)
	dialog.sfx = sfx
	veil.size = Vector2(480, 270)
	veil.color = Color("#0d141b")
	veil.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud.add_child(veil)


func _words() -> void:
	glass.region_rect.position.y = 112.0 * int(LANGS.get(I18n.lang, 0))
	note_t = 0.0
	marks.queue_redraw()


# ---------------------------------------------------------------- 声音

func _sounds() -> void:
	for i in 6:
		var p := AudioStreamPlayer.new()
		p.bus = "SFX"
		add_child(p)
		players.append(p)
	for pair: Array in [[rain, "rain_loop"], [buzz, "tube_buzz"]]:
		var p: AudioStreamPlayer = pair[0]
		p.bus = "SFX"
		add_child(p)
		var clip := KIT.sound(pair[1])
		if clip == null:
			continue
		if clip is AudioStreamWAV and clip.loop_mode == AudioStreamWAV.LOOP_DISABLED:
			clip = clip.duplicate()
			clip.loop_mode = AudioStreamWAV.LOOP_FORWARD
			clip.loop_begin = 0
			clip.loop_end = int(clip.get_length() * clip.mix_rate)
		p.stream = clip
		p.volume_db = -60.0
		p.play()


func sfx(name: String, db := -8.0, pitch := 1.0) -> void:
	var clip := KIT.sound(name)
	if clip == null:
		return
	var use := players[0]
	for p in players:
		if not p.playing:
			use = p
			break
	use.stream = clip
	use.volume_db = db
	use.pitch_scale = pitch
	use.play()


func _mix(delta: float) -> void:
	var air := 1.0 - veil.modulate.a
	# 雨隔着玻璃闷闷的，门一开就涌进来
	for pair: Array in [[rain, 0.075 + 0.15 * open], [buzz, 0.05 if flick > 0.0 else 0.016]]:
		var p: AudioStreamPlayer = pair[0]
		if p.playing:
			p.volume_db = linear_to_db(maxf(0.001, lerpf(db_to_linear(p.volume_db), pair[1] * air, 1.0 - exp(-delta * 6.0))))


func _exit_tree() -> void:
	for p in players:
		p.stop()
	rain.stop()
	buzz.stop()


# ---------------------------------------------------------------- 走时间

func _process(delta: float) -> void:
	if DevWarp.visible:
		return
	clock += delta
	if finger != Vector2.INF:
		held += delta
	street.cam = view
	street.step(delta)
	_things_move(delta)
	_body(delta)
	if phase == "push":
		_pushing(delta)
	if client.visible and not client.going:
		if speaking == "client" and not dialog.is_typing() and client.act in ["talk", "talk0", "talk1"]:
			client.rest()
		client.step(delta)
	_ringing(delta)
	_camera(delta)
	_show()
	_tell(delta)
	_mix(delta)


## 伞撑着，计价器在屋里也一直响，不等人说完话。
func _ringing(delta: float) -> void:
	if not client.visible or client.mood not in case.get("BELL", []) or bench.is_open():
		return
	bell -= delta
	if bell <= 0.0:
		bell = 2.5
		sfx("ding", -19)


func _camera(delta: float) -> void:
	var follow := is_nan(look) and hire == null
	var want := look
	if is_nan(look):
		want = hire.cam_at(hero.position.x) if hire != null else clampf(hero.position.x - 240.0, 0.0, 160.0)
	view = lerpf(view, want, 1.0 - exp(-delta * (4.5 if follow else 2.4)))
	cam.position.x = roundf(view) + 240.0


## 吊着的、能晃的，都是弹回去的，不是放固定动画。
func _things_move(delta: float) -> void:
	sway_v += (-sway * 74.0 - sway_v * 2.6) * delta
	sway += sway_v * delta
	pull = maxf(0.0, pull - delta)
	reach = maxf(0.0, reach - delta)
	if cord_in > 0.0:
		cord_in -= delta
		if cord_in <= 0.0:
			_tug()
	hero.grip = CORD if seated and dx == 0.0 and (cord_in > 0.0 or pull > 0.0) else hire.grip if hire != null else Vector2.INF
	phone.z_index = 5 if seated and dx == 0.0 else 3        # 够灯绳的触手从电话后头过
	swing_v += (-swing * 30.0 - swing_v * 0.9 + sin(clock * 0.7) * 0.02) * delta
	swing = clampf(swing + swing_v * delta, -0.12, 0.12)
	for i in turns.size():
		var breeze := sin(clock * 0.9 + i * 0.8) * 0.5 + open * (sin(clock * 6.0 + i * 1.7) * 3.0 - 3.4)
		var s := turns[i]
		s.y += (-s.x * 38.0 - s.y * 2.2 + breeze) * delta
		s.x = clampf(s.x + s.y * delta, -0.4, 0.4)
		turns[i] = s
	flick = maxf(0.0, flick - delta)
	next_flick -= delta
	if next_flick <= 0.0:
		flick = randf_range(0.05, 0.16)
		next_flick = randf_range(0.12, 0.3) if randf() < 0.45 else randf_range(3.0, 7.0)
		sfx("tube_tick", -24, randf_range(0.9, 1.15))
	var was := open
	open = move_toward(open, open_to, delta / (0.55 if open_to > open else 0.7))
	if was > 0.0 and open <= 0.0:
		sfx("door_shut", -9)
		swing_v += 0.10
	if was != open:
		for i in turns.size():
			turns[i].y -= (open - was) * (1.4 + 0.4 * i)
	slats = move_toward(slats, slats_to, delta / 0.1)
	phone_t = maxf(0.0, phone_t - delta)
	drawer_t = maxf(0.0, drawer_t - delta)
	drawer_at = move_toward(drawer_at, 3.0 if drawer_t > 0.0 else 0.0, delta / 0.06)
	note_t = maxf(0.0, note_t - delta)
	drip -= delta
	if drip <= -0.62:
		drip = randf_range(1.6, 3.4)
		sfx("drip", -25, randf_range(0.9, 1.1))
	bare_k = move_toward(bare_k, 1.0 if lit and dx == 0.0 and not seated and sit < 0.6 and (hire == null or not hire.seated) else 0.0, delta * 6.0)
	shade = move_toward(shade, 1.0 if seated and dx == 0.0 and lit else 0.0, delta * 3.0)


func _show() -> void:
	var tilt := 0
	if absf(sway) > 2.0:
		tilt = (4 if absf(sway) < 6.0 else 8) * int(signf(sway))
	var i: int = TILTS[tilt] if lit else 0
	back.region_rect = KIT.cell(room.back, i)
	hook.region_rect = KIT.cell(KIT.data().hire.hook, i)
	bare.modulate.a = bare_k if lit else 0.0
	desk.region_rect = KIT.cell(room.desk, i)
	lamp.region_rect = KIT.cell(room.lamp, (7 if lit else 6) if pull > 0.0 else i)
	var on := 1 if lit else 0
	blinds.region_rect = KIT.cell(room.blinds, on * 5 + int(slats))
	near.region_rect = KIT.cell(room.near, on)
	near.position.x = -roundf(view * 0.12)
	chair.region_rect = KIT.cell(room.chair, on)
	chair.position.x = float(room.chair.at[0]) + roundf(aside)
	var sway_i := clampi(roundi(swing / 0.033) + 3, 0, 6)
	tube.region_rect = KIT.cell(room.tube, 14 + on if flick > 0.0 and absf(swing) < 0.02 else on * 7 + sway_i)
	for n in sheets.size():
		sheets[n].region_rect = KIT.cell(room.sheets, n * 18 + on * 9 + clampi(roundi(turns[n].x / 0.09) + 4, 0, 8))
	door.region_rect = KIT.cell(room.door, roundi(smoothstep(0.0, 1.0, open) * 4.0))
	spill.modulate.a = smoothstep(0.1, 1.0, open)
	phone.region_rect = KIT.cell(room.phone, on * 3 + (0 if phone_t <= 0.0 else 1 if phone_t < 0.1 or phone_t > 1.9 else 2))
	drawer.visible = drawer_at > 0.4
	drawer.region_rect = KIT.cell(room.drawer, on * 3 + clampi(roundi(drawer_at) - 1, 0, 2))
	var at := roundi(dx / float(room.stool.step))
	var cols := int(room.stool.cols)
	stool.region_rect = KIT.cell(room.stool, at + (cols if push_t >= 0.0 and push_t < 0.3 else 0))
	stool.position = Vector2(roundf(STOOL_X + dx) - float(room.stool.off), float(room.stool.top))
	shade_hero.modulate.a = shade
	shade_hero.position.x = -roundf(sway * 0.8)
	shade_client.modulate.a = 1.0 if lit and client.visible and not client.going and client.act not in ["sit", "down"] and absf(client.spot - float(client.info.seat)) < 40.0 else 0.0
	shade_client.position.x = roundf(client.spot - float(client.info.seat)) - roundf(sway * 0.8)
	var tint := Color.WHITE if lit else NIGHT
	for s: Sprite2D in [stool, heap, gift]:
		s.modulate = tint
	client.modulate = Color(tint, client.modulate.a)
	marks.queue_redraw()


func _draw_marks() -> void:
	var words: String = SIGN[int(LANGS.get(I18n.lang, 0))]
	var font := UITheme.font()
	var wide := font.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x
	marks.draw_string(font, Vector2(roundf(248 - wide * 0.5), 216), words, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color("1d2526") if lit else Color("12191a"))
	# 接头上先鼓出一滴，坠下来，掉进桶里
	if drip < 0.5:
		var fall := maxf(0.0, -drip)
		var y := minf(28.0 + 470.0 * fall * fall, 208.0)
		marks.draw_rect(Rect2(501, roundf(y), 1, 2 + int(minf(4.0, fall * 9.0))), Color(0.62, 0.74, 0.73, 0.75))


# ---------------------------------------------------------------- 主角

func _body(delta: float) -> void:
	hero.lamp(lit)
	if seated or moving:
		sit = move_toward(sit, 1.0 if seated else 0.0, delta / 0.42)
		var k := smoothstep(0.0, 1.0, sit)
		var spot := stood.lerp(Vector2(STOOL_X + dx, SEAT_Y), k) - Vector2(0, sin(k * PI) * 11.0)
		if sit <= 0.0:
			moving = false
			hero.pose = Vector2i(-1, -1)
			hero.follow(Vector2(spot.x, FLOOR_Y), face, false)
			if phase != "push":
				hero.puppet = false
				hero.vel = 0.0
				hero.dir = 0
				hero.z_index = 1
		else:
			hero.follow(spot, face, true, 0.0, FLOOR_Y)
			if seated and moving and sit >= 1.0:
				moving = false
				_landed()
			hero.pose = _sitting() if sit > 0.55 else Vector2i(-1, -1)
			hero.z_index = 9 if dx > 0.0 or phase == "push" else (4 if sit > 0.55 else 1)
		return
	hero.dir = 0
	if phase == "enter":
		var stop := 556.0 if hire == null else hire.ENTER      # 有人在招聘：一直走进画面
		hero.dir = -1 if hero.position.x > stop else 0
		if hero.position.x < 574.0:
			open_to = 0.0
		if hero.position.x <= stop:
			phase = "free"
		return
	if phase == "hire":
		hero.dir = hire.way()
		return
	if phase != "free" or bag.shown:
		return
	if hire == null and hero.z_index == 4 and (hero.position.x > 352.0 or hero.dir != 0 or absf(hero.vel) > 1.0):
		hero.z_index = 1                     # 招聘那段他站在桌子前头，之后照旧从桌子、椅子后头走
	var right := Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT)
	var left := Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT)
	hero.dir = int(right) - int(left)
	hero.pose = Vector2i(29, 11 if pull > 0.0 else 10) if reach > 0.0 and hero.dir == 0 else Vector2i(-1, -1)
	hero.fast = Input.is_key_pressed(KEY_SHIFT)
	if hero.dir != 0:
		errand = ""
	elif errand != "":
		var goal := _place_of(errand)
		if absf(goal - hero.position.x) <= 5.0:
			var name := errand
			errand = ""
			_do(name)
		else:
			hero.dir = signi(int(signf(goal - hero.position.x)))
	elif finger != Vector2.INF and held > 0.16:
		var gap := finger.x + roundf(view) - hero.position.x
		if absf(gap) > 14.0:
			hero.dir = signi(int(signf(gap)))
	step_x += absf(hero.vel) * delta
	if step_x > 26.0:
		step_x = 0.0
		sfx("tap", -27, randf_range(0.8, 0.95))


## 坐着的时候什么样：演到哪句用哪格，平时手搭着桌子喘气，偶尔抬眼。
func _sitting() -> Vector2i:
	if pose.x >= 0:
		return pose
	var i := int(clock / 0.1)
	if dx > 0.0:
		return Vector2i(13, [0, 0, 1, 1][(i / 4) % 4])
	return Vector2i(10, [0, 0, 1, 2, 2, 1, 0, 3][(i / 4) % 8])


func _landed() -> void:
	sfx("seat", -11)
	sway_v += 9.0 if dx == 0.0 else 62.0
	swing_v += 0.03 if dx == 0.0 else 0.12
	if badge != null:                        # 工牌正好在手底下，收起来
		var gone := create_tween()
		gone.tween_property(badge, "modulate:a", 0.0, 0.2)
		gone.tween_callback(badge.queue_free)
		badge = null


## 招聘的人出了门：椅子归主角，桌子那边让过去了。
func hired(card: Sprite2D) -> void:
	hire = null
	badge = card
	hero.bounds.x = 34.0


func _sit_down() -> void:
	stood = Vector2(hero.position.x, FLOOR_Y)
	face = 1 if dx == 0.0 else -1
	seated = true
	moving = true
	if lit and done == 0 and phase == "free":
		_work()


func _stand_up() -> void:
	look = NAN
	seated = false
	moving = true
	stood = Vector2(STOOL_X + dx + (0.0 if dx == 0.0 else 34.0), FLOOR_Y)
	face = 1


# ---------------------------------------------------------------- 碰东西

func _place_of(name: String) -> float:
	match name:
		"clerk": return HIRE.TALK_X + 26.0
		"seat": return STOOL_X + dx + (0.0 if dx == 0.0 else 26.0)
		"door": return DOOR_X - 2.0
	for one: Array in THINGS:
		if one[0] == name:
			return one[1]
	return hero.position.x


## 站在这儿按 E 会碰到什么。椅子和门最要紧，别的比谁近。
func _near_me() -> String:
	var x := hero.position.x
	if hire != null and hire.near(x):
		return "clerk"
	if absf(x - DOOR_X) <= 20.0:
		return "door" if hire == null or hire.state == "wait" else ""
	if absf(x - _place_of("seat")) <= 18.0:
		return "seat"
	var best := ""
	var far := 15.0
	for one: Array in THINGS:
		if one[1] >= 0.0 and one[0] not in OFF and absf(x - one[1]) < far:
			far = absf(x - one[1])
			best = one[0]
	return best


func _do(name: String) -> void:
	match name:
		"clerk":
			hire.begin()
		"seat":
			_sit_down()
		"door":
			_leave()
		_:
			_touch(name)


func _touch(name: String) -> void:
	match name:
		"lamp":
			_lamp()
		"phone":
			if phone_t <= 0.0:
				phone_t = 2.0
				sfx("phone_up", -12)
		"drawer":
			drawer_t = 2.4
			sfx("drawer", -10)
		"sheets":
			for i in turns.size():
				turns[i].y += 1.6 - 0.3 * absf(i - 5.0)
			sfx("paper_slide", -18, 1.2)
		"blinds":
			slats_to = 0.0 if slats_to > 0.0 else 4.0
			sfx("blinds", -13)
		"radiator":
			sfx("pipe_dull", -12)
		"bucket":
			sfx("water_drop", -14)
		"tube":
			swing_v += 0.5
			flick = 0.14
			sfx("tube_tick", -14)
		"robe":
			sfx("pat", -18, 0.8)
		"shelf":
			sfx("paper_slide", -18, 0.8)
	for one: Array in THINGS:
		var says: Array = one[4]
		if name == "bucket" and gift.visible:
			says = GIFT[1]
		if one[0] == name and not says.is_empty():
			_write(note, I18n.row_text(says), 0)
			var box: Rect2 = one[2]
			note.position = Vector2(clampf(roundf(box.get_center().x - view - note.size.x * 0.5), 4, 476 - note.size.x), clampf(box.position.y - 26, 6, 200)).round()
			note_t = 2.8


## 灯亮着、还有单子没做：拉一下就是叫下一位。不然就是开灯关灯。
func _lamp() -> void:
	if lit and done > 0 and _more() and phase == "free":
		_call_next()
	else:
		_switch()


## 灯绳：拽下去，弹回来，灯头跟着晃两下。
func _switch() -> void:
	if pull > 0.0 or cord_in > 0.0:
		return
	cord_in = 0.16
	if not seated:
		reach = 0.5
		hero.facing = 1


## 够到了，拽。
func _tug() -> void:
	pull = 0.16
	lit = not lit
	sway_v += 26.0
	sfx("cord", -6, 1.0 if lit else 0.9)


func _write(label: Label, words: String, y: float) -> void:
	if label.text != words:
		label.text = words
		label.size = Vector2(ceilf(UITheme.font().get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x) + 20, 22)
	label.position = Vector2(roundf(240 - label.size.x * 0.5), y)


## 提示挂在哪样东西底下。只是教走路的时候没有东西，返回 NAN。
func _under() -> float:
	if phase == "push":
		return _place_of("seat")
	if seated:
		return LAMP_X if phase == "free" and (not lit or _calls()) else hero.position.x
	var name := "clerk" if phase == "hire" else _near_me()
	if name == "":
		return NAN
	for one: Array in THINGS:
		if one[0] == name and one[2].has_area():
			return one[2].get_center().x
	return _place_of(name)


func _tell(delta: float) -> void:
	var words := ""
	told += delta
	if bench.is_open() or moving or bag.shown:
		pass
	elif phase == "hire":
		words = hire.prompt()
	elif phase == "push":
		if push_t < 0.0 and dx < PUSH_ALL and hero.puppet and not seated:
			words = I18n.row_text(["→  Push the chair", "→  推椅子", "→  Pousser la chaise"])
	elif phase == "free":
		if seated:
			if not lit and dx == 0.0:
				words = I18n.row_text(["E  Turn on the lamp to call a client", "E  开灯接待客户", "E  Allumer pour faire entrer le client"]) if _more() else I18n.row_text(["E  Light", "E  开灯", "E  Allumer"])
			elif _calls():
				words = I18n.row_text(["E  Next client     ←  →   Stand up", "E  叫下一位     ←  →   起身", "E  Client suivant     ←  →   Se lever"])
			else:
				words = I18n.row_text(["E  Stand up", "E  起身", "E  Se lever"])
		elif errand == "":
			var name := _near_me()
			if name == "clerk":
				words = hire.prompt()
			elif name == "seat":
				words = I18n.row_text(["E  Sit in as a trainee lawyer", "E  坐下当见习律师", "E  Prendre la place du stagiaire"]) if done == 0 else I18n.row_text(["E  Sit", "E  坐下", "E  S'asseoir"])
			elif name == "door":
				words = I18n.row_text(["E  Leave", "E  出门", "E  Sortir"])
			elif name != "":
				for one: Array in THINGS:
					if one[0] == name:
						words = "E  " + I18n.row_text(NEXT if name == "lamp" and lit and done > 0 and _more() else GIFT[0] if name == "bucket" and gift.visible else one[3])
			elif told < 5.0:
				words = I18n.row_text(["← →  Walk", "← →  走", "← →  Marcher"])
	if words != "":
		prompt.text = words
		var at := _under()
		if is_nan(at):
			prompt.rest(FLOOR_Y + 7.0)
		else:
			prompt.under(at - roundf(view), FLOOR_Y)
	prompt.modulate.a = move_toward(prompt.modulate.a, 1.0 if words != "" else 0.0, delta * 6.0)
	note.modulate.a = move_toward(note.modulate.a, 1.0 if note_t > 0.0 and not dialog.is_open() and not bench.is_open() else 0.0, delta * 6.0)


# ---------------------------------------------------------------- 演一单

func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds, false).timeout


func _pile(i: int) -> void:
	heap.visible = i >= 0
	if i >= 0:
		heap.region_rect = KIT.cell(room.heap, i)


## 坐在自己那边、灯亮着、还有下一位。
func _calls() -> bool:
	return lit and seated and dx == 0.0 and done > 0 and _more()


## 再拉一次灯绳。灯灭了再亮，就是叫下一位；屋里还乱着的话，趁黑把椅子搬回去，前一位也走了。
func _call_next() -> void:
	if pull > 0.0:
		return
	phase = "case"
	errand = ""
	finger = Vector2.INF
	hero.dir = 0
	note_t = 0.0
	_switch()
	if seated and dx == 0.0 and not client.visible and not trainee.visible:
		await _wait(0.5)
		_switch()
		_work()
		return
	await _wait(0.35)
	var dark := create_tween()
	dark.tween_property(veil, "modulate:a", 1.0, 0.4)
	await dark.finished
	if dx > 0.0:
		sfx("chair_scrape", -13, 0.95)
		await _wait(0.55)
		sfx("chair_scrape", -15, 1.05)
		await _wait(0.45)
	if client.visible:
		for i in 3:
			sfx("flap_step", -17 - i * 3)
			await _wait(0.22)
		sfx("door_shut", -12)
	_tidy()
	await _wait(0.6)
	_switch()
	create_tween().tween_property(veil, "modulate:a", 0.0, 0.3)
	_work()


## 屋子归位，主角坐回自己那边。只在全黑的时候叫。
func _tidy() -> void:
	client.hide()
	trainee.hide()
	_pile(-1)
	dx = 0.0
	push_t = -1.0
	scooted = false
	aside = 0.0
	stool.z_index = 0
	open = 0.0
	open_to = 0.0
	stood = Vector2(STOOL_X, FLOOR_Y)
	face = 1
	seated = true
	moving = false
	sit = 1.0
	look = 4.0
	view = 4.0


func _work() -> void:
	phase = "case"
	look = 4.0
	_take_up(done)
	await _wait(1.3)
	await _come_in()
	for one: Array in case.STEPS:
		match one[0]:
			"act": await _act_out(one[1])
			"say": await _say(one[1], one[2], one[3] if one.size() > 3 else null)
			"bench": await _spread()
			"ask": await _ask(one[1])
			"pay": await _pay()
			"slips": await _two_slips()
			"chair": await _bring_chair()
			"next": await _next_one()
			"hush": await _hush(one[1])
			"walk": await _walk_off(one[1])
			"pass": await _pass_window()
	dialog.close_box()
	done += 1
	look = NAN if not seated else look
	phase = "free"


## 客户：敲两下，自己推门，一步一步走到椅子跟前坐下。
func _come_in() -> void:
	sfx("knock", -9)
	await _wait(0.75)
	look = 120.0
	open_to = 1.0
	sfx("door_open", -10)
	await _wait(0.5)
	client.stride(0.0)
	client.modulate.a = 0.0
	client.show()
	create_tween().tween_property(client, "modulate:a", 1.0, 0.25)
	var t := 0.0
	var foot := 0.0
	while true:
		await get_tree().process_frame
		if DevWarp.visible or get_tree().paused:
			continue
		var delta := get_process_delta_time()
		t += delta
		foot += delta
		if foot > (0.4 if case.CLIENT == "pelican" else 0.3):
			foot = 0.0
			sfx("flap_step" if case.CLIENT == "pelican" else "boots", -17, randf_range(0.92, 1.08))
		if t > 1.1:
			open_to = 0.0
		if t > 2.4:
			look = 4.0
		if client.stride(t):
			break
	client.spot = float(client.info.seat)
	client.play("sit", true)
	await _wait(0.4)
	sfx("chair_creak", -11)
	sway_v += 12.0
	await _wait(client.length("sit") - 0.3)
	client.rest()
	await _wait(0.5)


func _act_out(name: String) -> void:
	client.play(name, true)
	_cues(case.get("CUES", {}).get(name, []))
	if name == "take":
		# 从喉囊里一把一把掏出来，堆到灯底下
		sfx("pouch", -7)
		await _wait(0.7)
		_pile(0)
		client.mood = 1
		sfx("paper_slap", -8, 0.9)
		sway_v -= 14.0
		await _wait(client.length(name) - 0.6)
	elif name == "drop":
		await _wait(0.5)
		gift.show()
		await _wait(client.length(name) - 0.5)
	else:
		await _wait(client.length(name) + (0.1 if name != "down" else 0.0))
	client.mood = int(case.MOODS.get(name, client.mood))
	# 伞扣在桌上、人刚跳下来：停在最后一格，接着就是下一样
	if name not in ["down", "offer"]:
		client.rest()
		await _wait(0.25)


## 动作里第几秒出什么声：[几秒, 名字, 多响, 音高]。
func _cues(list: Array) -> void:
	var t := 0.0
	for one: Array in list:
		await _wait(one[0] - t)
		t = one[0]
		sfx(one[1], one[2], one[3])
		if one[1] == "brolly_open":
			sway_v += 22.0
			for i in turns.size():
				turns[i].y -= 0.9


func _hush(seconds: float) -> void:
	dialog.close_box()
	client.rest()
	await _wait(seconds)


## 客户自己走：镜头跟着，快到门口门先开，走出去门再关上。
func _walk_off(route: String) -> void:
	dialog.close_box()
	var all := client.path(route).size() * 0.1
	var away: bool = client.path(route)[-1] > 230.0
	var t := 0.0
	var foot := 0.0
	look = 160.0 if away else 110.0
	while true:
		await get_tree().process_frame
		if DevWarp.visible or get_tree().paused:
			continue
		var delta := get_process_delta_time()
		t += delta
		foot += delta
		if foot > 0.3:
			foot = 0.0
			sfx("boots", -17, randf_range(0.92, 1.08))
		if away and t > all - 1.1 and open_to == 0.0:
			open_to = 1.0
			sfx("door_open", -10)
		if client.stride(t, route):
			break
	if not away:
		return
	var tween := create_tween()
	tween.tween_property(client, "modulate:a", 0.0, 0.25)
	await tween.finished
	client.hide()
	await _wait(0.4)
	open_to = 0.0
	await _wait(0.8)


## 她从窗外走过去，没打伞。画面这时候已经交给玩家了，不用等她走完。
func _pass_window() -> void:
	look = 4.0
	await _wait(0.6)
	street.pass_by()
	await _wait(3.4)


func _say(who: String, words: Array, how: Variant = null) -> void:
	speaking = who
	if who == "client":
		if how is String:
			client.play(how)
		else:
			client.talk()
	elif how is Array:
		pose = Vector2i(how[0], how[1])
	var mine := who == "self"
	var anchor := func() -> Vector2:
		var tip: Array = case.MOUTH[mini(client.mood, case.MOUTH.size() - 1)]
		return Vector2(hero.position.x - view, 144) if mine else Vector2(client.spot + tip[0] - view, tip[1])
	await dialog.say(I18n.row_text(SELF_NAME if mine else CLIENT_NAME), UITheme.ACCENT if mine else UITheme.WARM, I18n.row_text(words), anchor)
	speaking = ""
	pose = Vector2i(-1, -1)
	if not mine:
		client.rest()


func _spread() -> void:
	client.play("peer")
	await _wait(0.5)
	bench.lay_out(case.BENCH)
	await bench.done
	if case.MOODS.has("bench"):
		client.mood = int(case.MOODS.bench)      # 桌面还挡着的时候就换好，抬头看见的已经是收了伞的她
		client.rest()
	bench.close()
	if heap.visible:
		_pile(1)
	await _wait(0.55)
	client.rest()


func _ask(options: Array) -> void:
	while true:
		var lines := []
		for one: Array in options:
			lines.append(I18n.row_text(one[0]))
		var pick := await dialog.choose_line(lines)
		var then: Array = options[pick][1]
		match then[0]:
			"end":
				return
			"say":
				await _say("client", then[1], then[2] if then.size() > 2 else null)
			"act":
				dialog.close_box()
				await _act_out(then[1])
			"renew":
				bench.renew()
				await bench.done
				bench.close()
				client.play("fret")
				await _wait(1.0)
				client.rest()


## 抽屉自己弹开，「叮」一声，三百。
func _pay() -> void:
	await _wait(0.35)
	drawer_t = 2.2
	sfx("till", -7)
	sway_v += 10.0
	pose = Vector2i(10, 4)
	FARE.pay(-int(case.PAY))
	await _wait(0.4)
	_write(note, "+" + FARE.cash(case.PAY), 0)
	note.position = Vector2(roundf(205 - view - note.size.x * 0.5), 148)
	note_t = 1.6
	await _wait(1.7)
	pose = Vector2i(-1, -1)


func _two_slips() -> void:
	client.play("lay", true)
	await _wait(0.45)
	_pile(3)
	sfx("paper_slap", -12, 1.1)
	await _wait(0.5)
	bench.slips()
	await bench.done
	bench.close()
	client.rest()
	await _wait(1.1)


## 主角下来，绕到椅子后头，剩下的交给玩家：一下一下往右推。
func _bring_chair() -> void:
	dialog.close_box()
	await _wait(0.3)
	phase = "push"
	look = NAN
	stool.z_index = 7
	seated = false
	moving = true
	stood = Vector2(STOOL_X - BEHIND, FLOOR_Y)
	face = 1
	await pushed
	# 椅子到位。客户已经让出半边，主角跳上去，两个人都往前看
	await _wait(0.35)
	stood = Vector2(hero.position.x, FLOOR_Y)
	face = -1
	phase = "case"
	seated = true
	moving = true
	look = 112.0
	await _wait(0.44)
	client.play("squeeze")
	sfx("chair_creak", -9, 0.9)
	await _wait(3.6)


func _wants_push() -> bool:
	for key: Key in [KEY_D, KEY_RIGHT, KEY_E, KEY_F, KEY_ENTER, KEY_Z, KEY_SPACE]:
		if Input.is_key_pressed(key):
			return true
	return finger != Vector2.INF and finger.x + view > hero.position.x - 8.0


## 椅子腿卡着地，使上劲才蹿出去一截，停住，再来一下。
func _pushing(delta: float) -> void:
	if moving or seated:
		return
	if push_t < 0.0:
		hero.pose = Vector2i(29, 5)
		if dx < PUSH_ALL and _wants_push():
			push_t = 0.0
			push_from = dx
			sfx("chair_scrape", -6, randf_range(0.93, 1.07))
			sway_v += 17.0 if int(dx / PUSH_ONE) % 2 == 0 else -17.0
	else:
		push_t += delta
		var k := clampf((push_t - 0.10) / 0.38, 0.0, 1.0)
		dx = minf(push_from + PUSH_ONE * (1.0 - pow(1.0 - k, 2.2)), PUSH_ALL)
		hero.pose = Vector2i(29, 5 + clampi(int(push_t / 0.1), 0, 4))
		if dx > 150.0 and not scooted:
			scooted = true
			_scoot()
		if push_t >= 0.60:
			push_t = -1.0
			if dx >= PUSH_ALL - 0.5:
				dx = PUSH_ALL
				pushed.emit()
	hero.z_index = 9
	hero.follow(Vector2(STOOL_X + dx - BEHIND, FLOOR_Y), 1, false)


## 客户连人带椅子往边上挪了挪。
func _scoot() -> void:
	client.play("hitch", true)
	sfx("chair_scrape", -11, 1.35)
	var tween := create_tween()
	tween.tween_property(client, "spot", client.spot - SCOOT, 0.5).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tween.parallel().tween_property(self, "aside", -SCOOT, 0.5).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	await _wait(client.length("hitch"))
	client.rest()


## 门开了。下一位见习律师迈进来半步，看见两个人都坐在客户那边，脚停在半空。
func _next_one() -> void:
	look = 160.0
	await _wait(0.9)
	sfx("knock", -10, 0.95)
	await _wait(0.9)
	open_to = 1.0
	sfx("door_open", -9)
	await _wait(0.55)
	trainee.modulate = Color(0.45, 0.5, 0.5, 0.0)
	trainee.show()
	_trainee(0.0, 8)
	create_tween().tween_property(trainee, "modulate", Color.WHITE, 0.35)
	await _wait(0.45)
	for i in 5:
		_trainee((i + 1) * 5.6, [1, 2, 3, 4, 5][i])
		if i % 2 == 0:
			sfx("tap", -18, 0.8)
		await _wait(0.1)
	_trainee(28.0, 5)                          # 前脚抬着，停在半空
	await _wait(0.5)
	client.play("turn", true)
	pose = Vector2i(21, 6)
	await _wait(0.25)
	pose = Vector2i(21, 7)
	await _wait(0.9)
	_trainee(28.0, 8)                          # 把脚放下来
	await _wait(1.2)


func _trainee(into: float, frame: int) -> void:
	var info: Dictionary = KIT.data().people.trainee
	trainee.region_rect = KIT.cell(info, frame)
	trainee.position = Vector2(DOOR_X - 2.0 - into - float(info.foot[0]), FLOOR_Y - float(info.foot[1]))


# ---------------------------------------------------------------- 出门

func _leave() -> void:
	phase = "leave"
	hero.dir = 0
	open_to = 1.0
	sfx("door_open", -10)
	var tween := create_tween()
	tween.tween_interval(0.25)
	tween.tween_property(veil, "modulate:a", 1.0, 0.45)
	await tween.finished
	var tree := get_tree()
	tree.set_meta(&"oscar_from_office", true)
	if tree.change_scene_to_file(LAW) == OK:
		return
	# 换不过去：门关回来，人还在屋里
	tree.remove_meta(&"oscar_from_office")
	open_to = 0.0
	veil.modulate.a = 0.0
	phase = "free"


# ---------------------------------------------------------------- 输入

func _unhandled_input(event: InputEvent) -> void:
	if DevWarp.visible or phase in ["enter", "leave"]:
		return
	if event is InputEventMouseMotion:
		if finger != Vector2.INF:
			finger = event.position
		if not bench.is_open():
			_brush(event)
	elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		finger = event.position if event.pressed else Vector2.INF
		held = 0.0
	if bench.is_open():
		bench.handle(event)
		get_viewport().set_input_as_handled()
		return
	if dialog.is_open() or dialog.menu_open():
		var key := event as InputEventKey
		if key != null and key.keycode == KEY_F:
			var mapped := key.duplicate() as InputEventKey
			mapped.keycode = KEY_E
			dialog.handle_input(mapped)
		else:
			dialog.handle_input(event)
		return
	if phase == "hire":
		if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and event.pressed or event is InputEventKey and event.pressed and not event.echo and event.keycode in [KEY_E, KEY_F, KEY_ENTER, KEY_KP_ENTER, KEY_Z, KEY_SPACE]:
			hire.press()
		return
	if phase != "free":
		return
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode in [KEY_E, KEY_F, KEY_ENTER, KEY_KP_ENTER, KEY_Z, KEY_SPACE]:
			_act()
		elif seated and not moving and event.keycode in [KEY_A, KEY_D, KEY_LEFT, KEY_RIGHT]:
			_stand_up()
	elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and event.pressed:
		_tap(event.position)


func _act() -> void:
	if moving:
		return
	if seated:
		if _calls():
			_call_next()
		elif lit or dx > 0.0:
			_stand_up()
		else:
			_switch()
			if _more():
				_work()
		return
	var name := _near_me()
	if name != "":
		errand = ""
		_do(name)


func _tap(at: Vector2) -> void:
	if prompt.modulate.a > 0.5 and prompt.get_rect().grow(4).has_point(at):
		finger = Vector2.INF
		_act()
		return
	var p := at + Vector2(roundf(view), 0)
	if seated:
		if lit and dx == 0.0 and Rect2(221, 140, 38, 50).has_point(p):
			_lamp()
		elif _calls():
			if hero.position.distance_to(p + Vector2(0, 30)) < 34.0 or p.y > 214.0:
				_stand_up()
		elif Rect2(214, 140, 48, 52).has_point(p) or hero.position.distance_to(p + Vector2(0, 30)) < 34.0:
			_act()
		return
	errand = ""
	if hire != null and hire.tap(p):
		return
	if Rect2(562, 72, 60, 158).has_point(p):
		errand = "door"
	elif Rect2(STOOL_X + dx - 30, 160, 46, 70).has_point(p):
		errand = "seat"
	else:
		for one: Array in THINGS:
			if one[0] not in OFF and (one[2] as Rect2).has_point(p):
				_touch(one[0])
				finger = Vector2.INF
				return
	if errand != "":
		finger = Vector2.INF


## 手指、鼠标扫过晾着的纸和坏灯管，它们跟着晃。
func _brush(event: InputEventMouseMotion) -> void:
	var p := event.position + Vector2(roundf(view), 0)
	for i in sheets.size():
		if Rect2(sheets[i].position, Vector2(36, 32)).has_point(p):
			turns[i].y = clampf(turns[i].y - event.relative.x * 0.12, -3.0, 3.0)
