extends Node2D
## 2026-12-29 · 法务部三屏。沿用旧雨城的街、路灯、湿地和人群，主角是章鱼，和别的站一样。
## 只在这里给逆行的律师一只皮包、一份可以查的案卷。照着设计稿从右边站口出来。
## 本段是站台试乘。收据是案卷里的样张，未接收钱、任务或正式存档。
## 街两头各有一台售票机，买了票在门柱上打孔，走台阶进地铁口，坐车厢走（planets/docs/奥斯卡地铁_接线.md）。
## 两个地铁口、街中段的见习律师事务所都长在近墙里（tools/oscar_law_gate.py），墙站在行人后面，图和层次见 docs/奥斯卡法务部/接线.md。
## 走台阶、收触手的写法和商业城出站（oscar_station.gd）一样。
const FARE := preload("res://planets/scripts/oscar_metro/fare.gd")
const HERO := preload("res://planets/scripts/oscar_hero.gd")
const POCKET := preload("res://planets/scripts/oscar_bag.gd")
const KIOSK := preload("res://planets/scripts/oscar_metro/kiosk.gd")
const READER := preload("res://planets/scripts/oscar_metro/reader.gd")
## 街上的行人，每 960 格后排、中排各多少个。想疏一点密一点就改这两个数。
const BACK_ROW := 16
const MID_ROW := 12
## 往西多出来的 960：公正雕像、星球最高法院（oscar_court/front.gd）。走上台阶以后 up 是真的，tread 是站在第几级。
const COURT := preload("res://planets/scripts/oscar_court/front.gd")
const WALKERS := preload("res://planets/scripts/oscar_court/walkers.gd")
const HALL := "res://planets/scenes/oscar_court.tscn"
const CLIMB := 0.32                  # 法院台阶一级多久
const LAW := "res://planets/art/oscar/law/"
const OFFICE := "res://planets/scenes/oscar_office.tscn"
const NOTICE := 508.0          # 事务所窗台底下贴的招聘启事，点了才看
const SUIT := preload("res://art/city/hood_100.png")
const STAND := preload("res://planets/art/oscar/law/lawyer_stand.png")      # 停下来：两只脚都踩着地
const SLIDE := preload("res://audio/sfx/paper_slide.wav")
const STAMP := preload("res://audio/sfx/card_beep.wav")
const OPEN := preload("res://audio/sfx/page_turn.wav")
const LATCH := preload("res://planets/art/oscar/metro/sfx/shut.wav")
const RAIL := preload("res://audio/sfx/rail_tap.wav")
const CASE := &"oscar_law_receipts"
const PLACE := &"oscar_law_place"     # 进事务所前律师走到哪，出来接着走
const WEST := 92.0
const EAST := 1370.0
const LAMP := 370.0
const PRINT := 1276.0
const LAST := 192.0                  # 律师最后停在西口门柱旁边
## 第一格实地。脚尖落在它上面一行 228，也就是湿地倒影翻过去的那一行。
const GROUND := 229.0
## 西口、东口各一套：售票机脚下的中点，挂在门柱上的读卡器。
const KIOSKS := [264.0,1194.0]
const READERS := [36.0,1426.0]
## 地铁口的台阶：两级，再上平台，每个数是那一级第一格实地。平台往街的尽头那边接着一道往下的楼梯。
const TREADS := [219.0,209.0,195.0]
const STEP_TIME := 0.46
const STREET := Vector2(-922,1402)   # 街上左右能走到哪
const FOOT := 10.0                   # 起步在中线往街心多少格：门洞那一边没有挡脚的矮墙，上三级一共再挪 4 格
const STAIR := 14.0                  # 楼梯从中线往外多少格开始，每 8 格降 6 格
const PIT := 32.0                    # 走到这里人已经淡掉了
## 事务所：门洞 433 到 483，中线 458；门槛石 214。门扇往里开，五格。
const DOOR := 458.0
const DOORSTEP := 214.0
const DIM := Color(0.42,0.42,0.42)      # 读卡器贴在暗墙上，打孔那一下才亮
const ACT := [KEY_E,KEY_SPACE,KEY_Z,KEY_F,KEY_ENTER]

@onready var cam: Camera2D = $Camera
var hero := HERO.new()
var pocket := POCKET.new()             # 随身的小栏，按 B
var kiosks: Array[Node2D] = []
var readers: Array[Node2D] = []
var rooms := Node2D.new()              # 门洞里面
var leaf := Sprite2D.new()             # 事务所的门扇
var wall := Node2D.new()               # 三段墙，盖在走进去的主角前面
var crowds := Parallax2D.new()         # 两排行人和街上的雨，走在墙前面
var desk := Node2D.new()
var counsel := Node2D.new()
var suit := Sprite2D.new()
var papers := Node2D.new()
var grip := Sprite2D.new()
var feet := Node2D.new()
var satchel: Texture2D
## 他走路用作者那张图的第三排：垂着手提包。HAND 是每一格里那只手的位置，tools/oscar_law_case.py 从作者的图里量出来的。
const CARRY := 16
const HAND := [Vector2i(34,48),Vector2i(35,49),Vector2i(35,49),Vector2i(35,49),Vector2i(34,48),Vector2i(33,49),Vector2i(33,49),Vector2i(33,49),Vector2i(34,49)]      # 最后一个是站着的
var hud := CanvasLayer.new()
var label := KeyTag.new()
var casebook := preload("res://planets/scripts/oscar_receipts.gd").new()
var fade := ColorRect.new()
var fx := AudioStreamPlayer.new()
var rain := AudioStreamPlayer.new()
var lawyer_x := 1090.0
var stride := 0.0
var gait := 8                     # 走到第几格；8 = 站着
var tick := 0.0
var heading_out := false
var boarding := false
var buying := false
var focus := ""
var passed_lamp := false
var waiting := 0.0
## 进出地铁口时主角听 led 的。tread：-1 平地，0、1 台阶，2 平台。walk_to：自己走到哪。
var tread := -1
var led := Vector2.ZERO
var led_face := 1
var walk_to := NAN
var steps: Array = TREADS              # 正在走哪一处的台阶
var spot_x := EAST                     # 正在进出的那个口的中线
var pieces := {}
var printer: Texture2D
var office_open := false
var notice := Label.new()
var notice_t := 0.0
var notice_x := NOTICE               # 小框挂在哪样东西旁边
var notice_off := 0.0
var court := COURT.new()
var up := false                      # 站在法院的台阶上
var climbing := false
var holding := false                 # 从西口出来：镜头先停在原来的地方，人走开了再跟
var hold_x := NAN                    # 出来以后站在哪
var held := 0.0
var lift_v := 0.0

func _enter_tree() -> void:
	# 行人在自己的 _ready 里就排好了，得赶在那之前写。
	$Main/CrowdBack.count = BACK_ROW
	$Main/CrowdMid.count = MID_ROW

func _ready() -> void:
	if not GameSettings.loaded: GameSettings.load_and_apply()
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--lang="): I18n.lang = I18n.match_locale(arg.trim_prefix("--lang="))
	var menu := preload("res://planets/scripts/planet_pause.gd").new()
	menu.escape_reserved = func(): return casebook.visible or buying or boarding
	menu.language_changed.connect(func(_code):
		wall.queue_redraw()
		court.write())
	add_child(menu)
	# 雨城场景自带的晨撤掉，章鱼站在同一层：路灯的光柱前面，湿地倒影后面。
	$Chen.hide()
	$Chen.queue_free()
	hero.bounds = STREET
	hero.solid_fn = func(p: Vector2) -> bool: return p.y >= _floor(p.x)
	var warp := OS.is_debug_build() and get_tree().has_meta("dev_warp_x")
	var spawn_x := EAST
	if warp:
		spawn_x = float(get_tree().get_meta("dev_warp_x"))
		get_tree().remove_meta("dev_warp_x")
	hero.position = Vector2(spawn_x, GROUND-1.0)
	hero.facing = -1
	add_child(hero)
	move_child(hero,$Shafts.get_index()+1)
	hero.set_light(_lamps())
	cam.position = Vector2(clampf(spawn_x, -720 if spawn_x < 0.0 else 240, 1200),175.0-_rise(spawn_x,GROUND-1.0))
	office_open = ResourceLoader.exists(OFFICE)
	for one: String in ["gate_west_in","gate_east_in","office_in","office_door","gate_west","gate_east","office_front"]: pieces[one] = _art(LAW+one+".png")
	printer = _art(LAW+"dispenser_wall.png")
	# 从后往前：门里、门扇、墙、靠墙的机器、行人和雨、律师、灯光。走进门里的主角夹在门扇和墙中间。
	# 作者的街每 960 格重复一次，墙只有一份，所以不能放进 Main：把行人和雨挪到墙前面一层一样的里去。
	crowds.scroll_scale = $Main.scroll_scale
	crowds.repeat_size = $Main.repeat_size
	crowds.repeat_times = $Main.repeat_times
	rooms.draw.connect(_draw_rooms)
	wall.draw.connect(_draw_wall)
	leaf.texture = pieces.office_door
	leaf.hframes = 5
	leaf.centered = false
	leaf.position = Vector2(433,82)
	desk.draw.connect(_slip)
	for i in 2:
		var kiosk := KIOSK.new()
		kiosk.from = "law"
		kiosk.position = Vector2(KIOSKS[i],219)
		kiosk.reach = 56.0
		kiosks.append(kiosk)
		var reader := READER.new()
		reader.from = "law"
		reader.position = Vector2(READERS[i],186)
		reader.modulate = DIM
		readers.append(reader)
	court.build()
	var lines: Array = []                                             # 三排行人，街上的和门洞里的
	for one: Array in [[$Main/CrowdBack,8],[$Main/CrowdMid,6],[$MainNear/Crowd,0]]:
		for inside: bool in [true,false]:
			var line := WALKERS.new()
			line.setup(one[0],one[1],inside,cam,TREADS)
			lines.append(line)
	var row: Array = [rooms,leaf,court.door,lines[0],lines[2],lines[4],wall,court.way,court.base,court.behind,court.ahead]
	row.append_array(readers)
	row.append(desk)
	row.append_array(kiosks)
	row.append(lines[1])
	row.append(lines[3])
	row.append(crowds)
	row.append(lines[5])                                              # 最近那排从律师后面过，读档案时不会挡住皮包
	row.append(counsel)
	for node: Node in row:
		add_child(node)
		move_child(node,$Shafts.get_index())
	for kiosk in kiosks: kiosk._tex = _art(LAW+"kiosk_wall.png")      # 嵌墙的那台，格子和 kiosk_law 一样
	for one: String in ["CrowdBack","CrowdMid","Rain","LampRain"]: $Main.get_node(one).reparent(crowds,false)
	_only_once()
	counsel.position = Vector2(lawyer_x,227)
	feet.draw.connect(_shade)
	counsel.add_child(feet)
	counsel.add_child(suit)
	suit.texture = SUIT
	_pose(8)
	suit.position = Vector2(0,-49)
	suit.flip_h = true
	var dye := ShaderMaterial.new()
	dye.shader = preload("res://scripts/city_crowd_ramp.gdshader")
	dye.set_shader_parameter("lo",Color("101621"))
	dye.set_shader_parameter("hi",Color("445062"))
	dye.set_shader_parameter("rim",Color("97b5bc"))
	suit.material = dye
	counsel.add_child(papers)
	satchel = _art(LAW+"file_walk.png")
	papers.draw.connect(_folio)
	counsel.add_child(grip)                                           # 作者画的那只手，再盖回提手上面
	grip.texture = SUIT
	grip.material = dye
	grip.flip_h = true
	grip.centered = false
	grip.region_enabled = true
	grip.modulate = Color(1.4,1.4,1.4)
	_grip_bag()
	process_priority = 5
	DevWarp.visibility_changed.connect(_map_toggle)
	hud.layer = 15
	add_child(hud)
	pocket.can = func() -> bool: return not boarding and not buying and not casebook.visible and is_nan(walk_to) and not hero.puppet
	add_child(pocket)
	pieces.office_notice = _art("res://planets/art/oscar/office/notice.png")
	hud.add_child(notice)
	notice.theme = UITheme.get_theme()
	notice.add_theme_stylebox_override("normal",UITheme.box(Color("10191ff2")))
	notice.add_theme_color_override("font_color",Color("d5dfd6"))
	notice.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	notice.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	notice.mouse_filter = Control.MOUSE_FILTER_IGNORE
	notice.hide()
	hud.add_child(label)
	hud.add_child(casebook)
	casebook.hide()
	casebook.closed.connect(_close)
	casebook.rustle.connect(_sound.bind(SLIDE))
	casebook.matched.connect(_filed)
	if get_tree().has_meta(CASE):
		casebook.locked = true
		casebook.offset_y = 0
		casebook.paper_y = 0
		casebook.press = 1
		lawyer_x = LAMP
	hud.add_child(fade)
	fade.size = Vector2(480,270)
	fade.color = Color("0d141b")
	fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	fade.modulate.a = 0.0
	if get_tree().has_meta(&"oscar_by_train"):
		get_tree().remove_meta(&"oscar_by_train")
		fade.modulate.a = 1.0
		create_tween().tween_property(fade,"modulate:a",0.0,0.32)
	if warp and absf(spawn_x-COURT.C) < 60.0: _on_deck()
	if get_tree().has_meta(&"oscar_from_court"):
		get_tree().remove_meta(&"oscar_from_court")
		_back_at_court()
	elif get_tree().has_meta(&"oscar_from_office"):
		get_tree().remove_meta(&"oscar_from_office")
		_back_on_street()
	elif not warp: _arrive()
	if get_tree().has_meta(PLACE): get_tree().remove_meta(PLACE)
	fx.bus = "SFX"
	fx.volume_db = -12
	add_child(fx)
	rain.stream = preload("res://audio/sfx/rain_loop.wav")
	rain.bus = "SFX"
	rain.volume_db = -20
	add_child(rain)
	rain.play()

## 灯：路灯隔 240 一盏，雕像那里换成它自己的泛光灯（照得宽），台阶上是柱脚的地灯，从下往上照。走进走出慢慢变，hero.gd 管。
func _lamps() -> Dictionary:
	var light := Hero.light_for("city").duplicate()
	light.repeat = 0
	light.lamps = []
	for i in range(-4,6):
		if i != -1: light.lamps.append([130+240*i,160,76])
	for x: float in [-149.0,-104.0,-59.0]: light.lamps.append([x,160,76])
	for x: float in COURT.FEET_LAMPS: light.lamps.append([x,178,62])
	light.lamps.append([COURT.C-7.0,112,56,"#d6dcb4"])
	return light

## 作者的灯光每 960 格重复一次。西头那一屏多出来的那盏（正好在雕像身上）和售货机的光不要：不重复的单放一层。
func _only_once() -> void:
	for one: Array in [[$Shafts,["Cone3"]],[$Glow,["G6","G7","G8","G9"]]]:
		var alone := Node2D.new()
		add_child(alone)
		move_child(alone,one[0].get_index())
		for name_: String in one[1]: one[0].get_node(name_).reparent(alone,false)
	for name_: String in ["Rain","LampRain"]: (crowds.get_node(name_).material as ShaderMaterial).shader = preload("res://planets/scripts/oscar_court/rain.gdshader")
	# 上台阶时镜头抬过了远处那几层的上沿，把最上面一行接着往上铺
	for name_: String in ["Ridge","Far","MidFar","Mid"]:
		var top := Sprite2D.new()
		top.texture = (get_node(name_+"/Sprite") as Sprite2D).texture
		top.centered = false
		top.region_enabled = true
		top.region_rect = Rect2(0,0,960,1)
		top.position.y = -20
		top.scale.y = 20
		get_node(name_).add_child(top)
		get_node(name_).move_child(top,1)

func _exit_tree() -> void:
	fx.stop()
	rain.stop()

func _art(path: String) -> Texture2D:
	if ResourceLoader.exists(path): return load(path)
	return ImageTexture.create_from_image(Image.load_from_file(ProjectSettings.globalize_path(path)))   # 还没导入过的新图

func _draw_rooms() -> void:
	rooms.draw_texture(pieces.gate_west_in,Vector2(46,36))
	rooms.draw_texture(pieces.gate_east_in,Vector2(1328,36))
	rooms.draw_texture(pieces.office_in,Vector2(433,82))

func _draw_wall() -> void:
	wall.draw_texture(pieces.gate_west,Vector2(0,36))
	wall.draw_texture(pieces.office_front,Vector2(392,36))
	wall.draw_texture(pieces.office_notice,Vector2(NOTICE-12.0,168))
	wall.draw_texture(pieces.gate_east,Vector2(1150,36))
	var font := UITheme.font()
	var nameplate := I18n.row_text(["Law St Metro","法务街地铁","M° Avocats"])      # 两个口都能进站，写一样的。铜牌只有 82 宽，英法文用短的
	for x: float in [WEST,EAST]:
		wall.draw_string(font,Vector2(x-45,91),nameplate,HORIZONTAL_ALIGNMENT_CENTER,90,14,Color("857249"))
	for line: Array in [
			[["Trainee","见习律师","Cabinet des"],Vector2(421,57),74,"626b60"],
			[["Law Office","事务所","stagiaires"],Vector2(421,71),74,"626b60"],
			[["Law Office","见习律师事务所","Cabinet"],Vector2(495,121),104,"2b3533"]]:      # 写在玻璃上的，屋里看是反的
		wall.draw_string(font,line[1],I18n.row_text(line[0]),HORIZONTAL_ALIGNMENT_CENTER,line[2],14,Color(line[3]))

func _slip() -> void:
	desk.draw_texture(printer,Vector2(PRINT-19.0,148))
	var h := roundi(18*smoothstep(0.28,0.91,tick))
	desk.draw_rect(Rect2(PRINT-10.0,178,16,h),Color("5c6a67"))
	if h > 5: desk.draw_rect(Rect2(PRINT-8.0,180,12,2),Color("344244"))
	if h > 12:
		desk.draw_rect(Rect2(PRINT-7.0,184,10,1),Color("344244"))
		desk.draw_rect(Rect2(PRINT-7.0,187,7,1),Color("344244"))

# 皮包提在朝我们这一侧：提手挂在作者画的那只手里，手指盖住提手。包的位置只从手上取，不另算。不另画手。
func _grip_bag() -> void:
	var at: Vector2i = HAND[gait]
	grip.texture = suit.texture
	grip.region_rect = Rect2(at.x-1,at.y,5,4) if gait == 8 else Rect2(gait*72+at.x-1,200+at.y,5,4)
	grip.position = Vector2(32-at.x,at.y-99)
	papers.queue_redraw()

func _pose(f: int) -> void:
	gait = f
	suit.texture = STAND if f == 8 else SUIT
	suit.frame = 0
	suit.hframes = 1 if f == 8 else 8
	suit.vframes = 1 if f == 8 else 10
	suit.frame = 0 if f == 8 else CARRY+f

func _folio() -> void:
	var at: Vector2i = HAND[gait]
	papers.draw_texture(satchel,Vector2(25-at.x,at.y-97),Color(0.80,0.78,0.80))

func _shade() -> void:
	feet.draw_rect(Rect2(-16,0,29,2),Color("10111dbd"))

func _process(dt: float) -> void:
	# 镜头只在这三屏里跟人。碰到街口不许从另一边绕回来。
	var x := hero.position.x
	var target := clampf(x+hero.facing*36.0,-720,1200)
	if holding and not boarding:
		if is_nan(hold_x): hold_x = x
		elif absf(x-hold_x) > 8.0: holding = false
	held = move_toward(held,1.0 if holding else 0.0,0.9*dt)
	if held > 0.0: target = lerpf(target,clampf(target,240,1200),smoothstep(0.0,1.0,held))
	cam.position.x = lerpf(cam.position.x,target,1-exp(-4.0*dt))
	_lift(dt)
	court.tick(dt)
	_hold_notice(dt)
	var wet: ShaderMaterial = $Wet/Rect.material
	wet.set_shader_parameter("cam_left",cam.position.x-240)
	wet.set_shader_parameter("chen_x",x-cam.position.x+240)
	# 镜头抬起来，湿地的镜轴跟着往下走
	var edge := GROUND-1.0-cam.position.y+135.0
	wet.set_shader_parameter("ground",edge)
	$Wet/Rect.offset_top = edge+5.0
	for one: String in ["Rain","LampRain"]: (crowds.get_node(one).material as ShaderMaterial).set_shader_parameter("cam_left",cam.position.x-240)
	for kiosk in kiosks: kiosk.look(x)
	hero.dir = 0 if is_nan(walk_to) else signi(int(walk_to-x))
	if hero.puppet: _tidy(dt)
	if not is_nan(walk_to): return
	if boarding or buying or climbing or DevWarp.visible or casebook.visible or pocket.shown:
		hero.vel = 0.0
		return
	if _way_up() != 0:
		_climb(_way_up())
		return
	var left := Input.is_action_pressed("ui_left") or Input.is_key_pressed(KEY_A)
	var right := Input.is_action_pressed("ui_right") or Input.is_key_pressed(KEY_D)
	hero.dir = int(right)-int(left)
	hero.fast = Input.is_key_pressed(KEY_SHIFT)
	if tick < 0.92: desk.queue_redraw()
	if tick < 0.28 and tick + dt >= 0.28: _sound(SLIDE)
	tick += dt
	if x <= 1210: heading_out = true
	if x <= 235: passed_lamp = true
	# 往左去核对案卷。没跟上就停下来等，跑过头也可以折返。查完才去车站。
	waiting = maxf(0,waiting-dt)
	var end := LAST if casebook.locked or passed_lamp else LAMP
	# 章鱼平走每秒 72（晨是 150），他也按同样的比例放慢，追不追得上和原来一样。
	var speed := 49.0 if x < lawyer_x else 37.5
	# 在他身旁松手读提示，他也停下来等。跑在前面则让他继续追到灯下。
	var checking := _near_case() and x >= lawyer_x and not left and not right
	var keep_up := casebook.locked or (not checking and x < lawyer_x+196)
	if heading_out and lawyer_x > end and waiting <= 0.0 and keep_up:
		var step := minf(lawyer_x-end,speed*dt)
		lawyer_x -= step
		stride += step
		_pose(floori(stride*8/45.3)%8)
	else:
		_pose(8)
	counsel.position.x = roundf(lawyer_x)
	_grip_bag()
	_prompt()

func _near_case() -> bool:
	return absf(hero.position.x-lawyer_x) <= 66

func _near_gate() -> bool:
	return absf(hero.position.x-_gate()) <= 54

func _near_printer() -> bool:
	return absf(hero.position.x-PRINT) <= 47

func _near_kiosk() -> bool:
	return kiosks[_side()].near(hero.position.x)

func _near_notice() -> bool:
	return absf(hero.position.x-NOTICE) <= 25

# 招聘启事：看一会儿自己收，走开也收。
func _read_notice() -> void:
	notice_x = NOTICE
	notice_off = 0.0
	_read(I18n.row_text(["Qualified lawyers wanted.\nNo degree required.\nNo experience required.\nReading an advantage.","诚聘专业律师\n无学历要求\n无经验要求\n识字优先","Recherche avocats qualifiés.\nSans diplôme.\nSans expérience.\nSavoir lire est un plus."]))

func _read(words: String) -> void:
	notice.text = words
	var wide := 0.0
	for line: String in notice.text.split("\n"):
		wide = maxf(wide,UITheme.font().get_string_size(line,HORIZONTAL_ALIGNMENT_LEFT,-1,14).x)
	notice.size = Vector2(ceilf(wide)+26,20+17*notice.text.count("\n")+17)
	notice_t = 5.0
	_hold_notice(0.0)

func _read_statue() -> void:
	notice_x = COURT.STATUE
	_read(I18n.row_text(["Statue of Justice.\nGift of Oscar.\nScales calibrated by Oscar.","公正女神像。\n奥斯卡捐赠。\n秤由奥斯卡校准。","Statue de la Justice.\nDon d’Oscar.\nBalance étalonnée par Oscar."]))
	notice_off = 52.0+notice.size.x*0.5                               # 摆在像的旁边，不挡着它
	_hold_notice(0.0)

func _hold_notice(dt: float) -> void:
	notice_t = maxf(0,notice_t-dt)
	notice.visible = notice_t > 0.0 and absf(hero.position.x-notice_x) <= 60 and not casebook.visible and not DevWarp.visible
	notice.position = Vector2(roundf(clampf(notice_x+notice_off-cam.position.x+240-notice.size.x*0.5,8,472-notice.size.x)),30)

func _near_office() -> bool:
	return absf(hero.position.x-DOOR) <= 32

# 0 是西口，1 是东口。
func _side() -> int:
	return 0 if hero.position.x < 720 else 1

func _gate() -> float:
	return WEST if _side() == 0 else EAST

func _prompt() -> void:
	var x := hero.position.x
	focus = ""
	# 几样挨在一起时认最近的。
	var best := INF
	for spot: Array in [["file",_near_case(),lawyer_x],["ticket",_near_printer(),PRINT],["kiosk",_near_kiosk(),KIOSKS[_side()]],["gate",_near_gate(),_gate()],["office",_near_office(),DOOR],["notice",_near_notice(),NOTICE],
			["statue",not up and absf(x-COURT.STATUE) <= 44,COURT.STATUE],["side",not up and absf(x-COURT.SIDE) <= 26,COURT.SIDE],
			["steps",not up and _at_steps(),COURT.C],["court",_at_door(),COURT.C],["down",up and tread == 7 and not _at_door(),COURT.C]]:
		if spot[1] and absf(x-spot[2]) < best:
			best = absf(x-spot[2])
			focus = spot[0]
	label.visible = focus != ""
	if not label.visible: return
	var words: String
	match focus:
		"gate":
			var to: String = FARE.ticket_to("law")
			if to == "": words = I18n.row_text(["Choose a stop","选站坐地铁","Choisir l’arrêt"])
			else: words = I18n.row_text(["Board for %s","刷票上车  去%s","Monter : %s"]) % FARE.stop_name(to)
		"kiosk": words = kiosks[_side()].label()
		"office": words = I18n.row_text(["Trainee law office","见习律师事务所","Cabinet des stagiaires"] if office_open else ["Office closed","事务所没开门","Cabinet fermé"])
		"notice": words = I18n.row_text(["Job notice","招聘启事","Offre d'emploi"])
		"ticket": words = I18n.row_text(["Arrival receipt","到站收据","Reçu d'arrivée"])
		"statue": words = I18n.row_text(["Statue of Justice","公正女神像","Statue de la Justice"])
		"side": words = I18n.row_text(["Side door  Locked","侧门  锁着","Porte latérale  Fermée"])
		"court": words = I18n.row_text(COURT.NAME)
		"steps": words = I18n.row_text(["Up the steps","上台阶","Monter"])
		"down": words = I18n.row_text(["Down the steps","下台阶","Descendre"])
		"file": words = I18n.row_text(["Copy R-07","存根 R-07","Souche R-07"] if casebook.locked else ["Case file","查看案卷","Voir le dossier"])
	label.text = {"steps":"↑  ","down":"↓  "}.get(focus,"E  ") + words
	# 挂在那样东西正下方，不跟着主角。
	var at: float = {"file":lawyer_x,"ticket":PRINT,"kiosk":KIOSKS[_side()],"gate":_gate(),"office":DOOR,"notice":NOTICE,"statue":COURT.STATUE,"side":COURT.SIDE,"steps":COURT.C,"court":COURT.C,"down":COURT.C}[focus]
	label.under(at-cam.position.x+240.0,(COURT.DECK+6.0 if up else GROUND)-cam.position.y+135.0)

func _sound(clip: AudioStream) -> void:
	fx.stream = clip
	fx.play()

func _filed() -> void:
	get_tree().set_meta(CASE,true)
	_sound(STAMP)

func _close() -> void:
	waiting = 0.9
	_sound(OPEN)
	_prompt()

func _map_toggle() -> void:
	casebook.set_process(not DevWarp.visible)
	if DevWarp.visible: casebook.grip = INF

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT or what == NOTIFICATION_PAUSED:
		casebook.grip = INF

func _unhandled_input(event: InputEvent) -> void:
	if boarding or buying or climbing or DevWarp.visible: return
	if casebook.visible:
		casebook.handle(event)
		get_viewport().set_input_as_handled()
		return
	var spot := focus
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		var at: Vector2 = event.position + cam.position - Vector2(240,135)
		if not label.visible or not label.get_rect().has_point(event.position):
			spot = ""
			if _near_case() and Rect2(lawyer_x-38,123,69,107).has_point(at): spot = "file"
			elif _near_printer() and Rect2(PRINT-19.0,148,41,72).has_point(at): spot = "ticket"
			elif _near_kiosk() and kiosks[_side()].box().has_point(at): spot = "kiosk"
			elif _near_gate() and Rect2(_gate()-46,78,92,150).has_point(at): spot = "gate"
			elif _near_office() and Rect2(DOOR-25,82,50,146).has_point(at): spot = "office"
			elif _near_notice() and Rect2(NOTICE-18.0,162,36,44).has_point(at): spot = "notice"
			elif focus == "statue" and Rect2(-180,24,130,194).has_point(at): spot = "statue"
			elif focus == "side" and Rect2(COURT.SIDE-25,120,50,98).has_point(at): spot = "side"
			elif focus == "steps" and Rect2(COURT.C-165,COURT.DECK,330,48).has_point(at): spot = "steps"
			elif focus == "court" and Rect2(COURT.C-26,62,52,108).has_point(at): spot = "court"
			elif focus == "down" and Rect2(COURT.C-165,COURT.DECK,330,48).has_point(at): spot = "down"
	elif not (event is InputEventKey and event.pressed and not event.echo and event.keycode in ACT): return
	if spot == "": return
	get_viewport().set_input_as_handled()
	if spot == "notice":
		_sound(OPEN)
		_read_notice()
		return
	if spot == "statue":
		_sound(OPEN)
		_read_statue()
		return
	if spot == "side":
		_sound(LATCH)
		return
	hero.dir = 0
	hero.vel = 0.0
	label.hide()
	match spot:
		"gate": _board()
		"kiosk": _buy()
		"office": _enter_office()
		"court": _enter_court()
		"steps": _climb(1,true)
		"down": _climb(-1,true)
		_:
			_sound(OPEN)
			casebook.unfold(spot=="ticket")

func _buy() -> void:
	buying = true
	await kiosks[_side()].open()
	buying = false
	_prompt()

# x 那里脚下的地有多高。台阶正对着镜头，每一级横着一样高，一起换；平台外头那道楼梯是侧着的，跟着 x 往下。
func _floor(x: float) -> float:
	if tread < 0: return GROUND
	if up: return float(steps[tread])
	var out := (x-spot_x)*_far()-STAIR
	return float(steps[tread])+(6.0*mini(int(out/8.0),3) if tread == 2 and out > 0.0 else 0.0)

# 拐角在门的哪一边：西口在左，东口在右，都是街的尽头那边。
func _far() -> int:
	return -1 if _side() == 0 else 1

func _walk(x: float) -> void:
	walk_to = x
	hero.fast = false
	var last := hero.position.x
	while absf(hero.position.x-x) > 1.5 and (hero.position.x-x)*(last-x) > 0.0:
		last = hero.position.x
		await get_tree().process_frame
	walk_to = NAN
	hero.dir = 0
	hero.vel = 0.0

# 在门里转身。触手的根跟着翻过来，六条都留在原来那一侧，不从身子底下穿过去。
func _turn(face: int) -> void:
	if face != hero.facing:
		for leg: Hero.Leg in hero.legs: leg.root.x = -leg.root.x
	hero.facing = face
	led_face = face

# 在平台上横着走，过了 STAIR 就顺着楼梯往下。
func _lead(x: float, seconds: float, face: int) -> void:
	_turn(face)
	var tween := create_tween()
	tween.tween_method(func(at: float): led = Vector2(at,_deck(at)),led.x,x,seconds)
	await tween.finished

func _deck(x: float) -> float:
	if steps.size() != TREADS.size(): return float(steps[tread])-1.0
	return float(steps[tread])-1.0+0.75*maxf(0.0,(x-spot_x)*_far()-STAIR-2.0)

# 上或者下一级，六条触手分两拨换过去。往上是身子先提起来，脚再落到那一级；往下是脚先够到，身子再沉。
func _step(to: int, x: float, time := STEP_TIME) -> void:
	var rise := to > tread
	var quick := time/STEP_TIME
	var y := (GROUND if to < 0 else float(steps[to]))-1.0
	var tween := create_tween().set_parallel()
	tween.tween_property(self,"led:x",x,time)
	tween.tween_property(self,"led:y",y-(2.0 if up else 6.0) if rise else y,0.3*quick).set_delay(0.0 if rise else 0.12*quick).set_trans(Tween.TRANS_SINE)
	if rise: await get_tree().create_timer(0.12*quick).timeout
	tread = to
	_reach(0)
	await get_tree().create_timer(0.13*quick).timeout
	_reach(1)
	await tween.finished

func _reach(half: int) -> void:
	for i in hero.legs.size():
		if i % 2 == half: _plant(hero.legs[i])

# 门洞里地方窄，触手不许拖在身后：太远了就收回来重新落，抬在空中的跟着身子带。同时最多抬三条，除非已经拖得很远。
# 横着走时放宽，步子迈得开；站着和上下台阶收紧。
func _tidy(dt: float) -> void:
	var near := 20.0 if absf(hero.vel) > 20.0 else 10.0
	var air := 0
	for leg: Hero.Leg in hero.legs:
		if leg.st != Hero.GRIP: air += 1
	for leg: Hero.Leg in hero.legs:
		var root := hero.position.x+leg.root.x*hero.facing
		if leg.st == Hero.GRIP:
			var off := absf(leg.tip.x-root)
			if off > near+6.0 or (off > near and air < 3):
				_plant(leg)
				air += 1
			continue
		if leg.st == Hero.GROPE or absf(leg.goal.x-root) > 34.0: _plant(leg)
		leg.from.x = move_toward(leg.from.x,clampf(leg.from.x,root-near-4.0,root+near+4.0),240.0*dt)

# 抬起一条，落到根附近：横着走落在前面一点，站着和上下台阶往自己那侧撇一点。
func _plant(leg: Hero.Leg) -> void:
	var root := hero.position.x+leg.root.x*hero.facing
	var way := float(hero.facing)
	var x := root+clampf(hero.vel*0.34,-20.0,20.0)+way*leg.want*0.2
	if absf(hero.vel) < 20.0:
		way = signf(leg.root.x*hero.facing+0.1)
		x = root+way*(leg.want*0.16+2.0)
	leg.from = leg.tip
	leg.goal = Vector2(x,_floor(x)-1.0)
	leg.probe = leg.goal+Vector2(-way*3.0,-1.0)
	leg.t = 0.0
	leg.dur = 0.18
	leg.st = Hero.REACH

# 换层以前等六条触手都落稳，而且都在门洞的宽度里。早一步换，还搭在门外的那几截会被墙从中间切断。
func _settle() -> void:
	for i in 45:
		var tucked := true
		for leg: Hero.Leg in hero.legs:
			if leg.st != Hero.GRIP or absf(leg.tip.x-led.x) > 23.0: tucked = false
		if tucked: return
		await get_tree().process_frame

# 从街上被领进门：先原地把触手收拢，再排到墙后面。
func _hold() -> void:
	led = Vector2(hero.position.x,_floor(hero.position.x)-1.0)
	led_face = hero.facing
	hero.puppet = true                    # 先标上，触手从现在扒着的地方接着走，不重新摆
	hero.lead = func() -> Array: return [led,led_face,false,0.0,NAN]
	_reach(0)
	await get_tree().create_timer(0.1).timeout
	_reach(1)
	await _settle()
	_go_inside(true)

# 在门里时夹在门扇和墙之间，行人从他前面过；出来就排回路灯的光柱前面，自己走。
func _go_inside(yes: bool) -> void:
	move_child(hero,-1)
	if yes:
		move_child(hero,wall.get_index())
		hero.lead = func() -> Array: return [led,led_face,false,0.0,NAN]
		return
	move_child(hero,$Shafts.get_index()+1)
	hero.lead = Callable()
	hero.puppet = false
	hero.dir = 0
	hero.vel = 0.0

# 走上台阶，到平台转身，顺着楼梯往光里下去。
func _go_in() -> void:
	spot_x = _gate()
	steps = TREADS
	var far := _far()
	await _walk(spot_x-far*FOOT)
	await _hold()
	_turn(-far)
	for i in TREADS.size(): await _step(i,spot_x-far*[11.0,12.5,14.0][i])
	await _lead(led.x,0.16,far)
	var tween := create_tween()
	tween.tween_property(hero,"modulate:a",0.0,0.42).set_delay(0.52)
	tween.parallel().tween_property(fade,"modulate:a",1.0,0.46).set_delay(0.66)
	_lead(spot_x+far*PIT,0.95,far)
	await tween.finished

# 从楼梯走上来，下台阶，触手都踩到街上才能自己走。
func _come_out() -> void:
	spot_x = _gate()
	steps = TREADS
	var far := _far()
	tread = TREADS.size()-1
	led = Vector2(spot_x+far*PIT,_deck(spot_x+far*PIT))
	led_face = -far
	hero.modulate.a = 0.0
	create_tween().tween_property(hero,"modulate:a",1.0,0.4)
	_go_inside(true)
	await _lead(spot_x-far*14.0,0.95,-far)
	for i in range(tread-1,-2,-1): await _step(i,spot_x-far*[FOOT,11.0,12.5][i+1])
	await _settle()
	_go_inside(false)

func _arrive() -> void:
	boarding = true
	_stay()
	label.hide()
	await _come_out()
	boarding = false
	_prompt()

# 门扇往里开、往外合。合页在左，把手在右。
func _swing(open: bool) -> void:
	_sound(LATCH)
	for f: int in ([1,2,3,4] if open else [3,2,1,0]):
		await get_tree().create_timer(0.07).timeout
		leaf.frame = f

# 推开事务所的门进去。那边的场景还没有，或者换不过去，人就留在街上，什么都不变。
func _enter_office() -> void:
	boarding = true
	if not office_open:
		_sound(LATCH)
		for dx: float in [1.0,0.0,1.0,0.0]:
			leaf.position.x = 433.0+dx
			await get_tree().create_timer(0.05).timeout
		boarding = false
		_prompt()
		return
	await _walk(DOOR)
	await _swing(true)
	spot_x = DOOR
	steps = [DOORSTEP]
	await _hold()
	await _step(0,DOOR)
	var tween := create_tween()
	tween.tween_property(hero,"modulate:a",0.0,0.3)
	tween.parallel().tween_property(fade,"modulate:a",1.0,0.36).set_delay(0.1)
	await tween.finished
	get_tree().set_meta(PLACE,[lawyer_x,passed_lamp])
	if get_tree().change_scene_to_file(OFFICE) == OK: return
	get_tree().remove_meta(PLACE)
	office_open = false
	await _leave_office()

# 从事务所出来：门开着，人从里面走到街上，门在身后合上。律师还在原来的地方。
func _back_on_street() -> void:
	hero.position = Vector2(DOOR,GROUND-1.0)
	cam.position.x = DOOR+36.0
	if get_tree().has_meta(PLACE):
		var was: Array = get_tree().get_meta(PLACE)
		lawyer_x = was[0]
		passed_lamp = was[1]
		counsel.position.x = roundf(lawyer_x)
	heading_out = true
	tick = 1.0                            # 出票机早就吐完纸了
	fade.modulate.a = 1.0
	_leave_office()

func _leave_office() -> void:
	boarding = true
	label.hide()
	spot_x = DOOR
	steps = [DOORSTEP]
	tread = 0
	led = Vector2(DOOR,DOORSTEP-1.0)
	led_face = 1
	leaf.frame = 4
	hero.modulate.a = 0.0
	_go_inside(true)
	var tween := create_tween()
	tween.tween_property(fade,"modulate:a",0.0,0.32)
	tween.parallel().tween_property(hero,"modulate:a",1.0,0.3)
	await tween.finished
	await _step(-1,DOOR)
	await _settle()
	_go_inside(false)
	await _swing(false)
	boarding = false
	_prompt()

# 手里没票，就在门口打开和售票机同一张线路图；买完接着打孔、走台阶进去坐车。按 Esc 就留在街上。
func _board() -> void:
	boarding = true
	if not await kiosks[_side()].fetch():
		boarding = false
		_prompt()
		return
	var ticket: Dictionary = FARE.ticket.duplicate()
	readers[_side()].modulate = Color.WHITE
	var to: String = await readers[_side()].punch()
	readers[_side()].modulate = DIM
	_sound(RAIL)
	await _go_in()
	if FARE.ride(self,"law",to): return
	FARE.ticket = ticket                                          # 没走成，票还在手里，人从里面走出来
	create_tween().tween_property(fade,"modulate:a",0.0,0.32)
	_arrive()

# ---------------------------------------------------------------- 往西：雕像、台阶、法院的门

# 从西口出来时镜头停在原来的地方，等人自己走开了再往西跟。
func _stay() -> void:
	if _side() == 0:
		holding = true
		hold_x = NAN
		if hero.modulate.a <= 0.0 or fade.modulate.a >= 1.0: held = 1.0

# 镜头抬多高，只看人在哪：走近雕像抬 26，走开放下；上台阶再抬，到门前一共 52。中间过一道弹簧，两段接成一条，起头和收尾都是慢的。
func _rise(x: float, feet: float) -> float:
	var near := smoothstep(20.0,-84.0,x)*(1.0-smoothstep(-124.0,-230.0,x))
	return 26.0*near+52.0*smoothstep(0.0,1.0,(GROUND-1.0-feet)/(GROUND-COURT.DECK)) if x < 60.0 else 0.0

func _lift(dt: float) -> void:
	var sole := GROUND-1.0
	if up or climbing: sole = led.y if hero.puppet else float(steps[tread])-1.0
	var to := 175.0-_rise(hero.position.x,sole)
	dt = minf(dt,0.05)
	lift_v += ((to-cam.position.y)*81.0-lift_v*18.0)*dt
	cam.position.y += lift_v*dt
	if absf(to-cam.position.y) < 0.05 and absf(lift_v) < 0.5:
		cam.position.y = to
		lift_v = 0.0

func _at_steps() -> bool:
	return hero.position.x >= COURT.STAIR.x and hero.position.x <= COURT.STAIR.y

func _at_door() -> bool:
	return up and tread == 7 and absf(hero.position.x-COURT.C) <= 30.0

# 按着上下：1 往上，-1 往下，0 没有台阶可走。
func _way_up() -> int:
	if Input.is_action_pressed("ui_up") or Input.is_key_pressed(KEY_W): return 1 if (up and tread < 7) or (not up and _at_steps()) else 0
	if Input.is_action_pressed("ui_down") or Input.is_key_pressed(KEY_S): return -1 if up else 0
	return 0

# 一级一级走，按着就接着走，松手就停在那一级上，左右照样能走。all：一口气走到头。脚踩的高度就是那一级的踏口。
func _climb(way: int, all := false) -> void:
	climbing = true
	label.hide()
	hero.dir = 0
	hero.vel = 0.0
	if not up:
		tread = -1
		steps = court.treads
		move_child(hero,court.ahead.get_index()-(1 if hero.get_index() < court.ahead.get_index() else 0))
	led = Vector2(hero.position.x,_floor(hero.position.x)-1.0)
	up = true
	led_face = hero.facing
	hero.puppet = true
	hero.lead = func() -> Array: return [led,led_face,false,0.0,NAN]
	while true:
		var to := tread+way
		var side := int(Input.is_action_pressed("ui_right") or Input.is_key_pressed(KEY_D))-int(Input.is_action_pressed("ui_left") or Input.is_key_pressed(KEY_A))
		var x := led.x+side*14.0
		if all: x = move_toward(led.x,COURT.C,18.0) if way > 0 else led.x
		if absf(x-led.x) > 1.0: _turn(signi(int(signf(x-led.x))))
		if way > 0: court.sort(float(steps[to]))
		await _step(to,clampf(x,COURT.STAIR.x,COURT.STAIR.y),CLIMB)
		court.sort(float(steps[to]) if to >= 0 else INF)
		if to < 0 or to == 7: break
		if not all and _way_up() != way: break
	if all and way > 0 and absf(led.x-COURT.C) > 2.0: await _lead(COURT.C,absf(led.x-COURT.C)/70.0,signi(int(COURT.C-led.x)))
	_let_go()
	climbing = false
	_prompt()

# 松开主角，让他自己站着走。
func _let_go() -> void:
	up = tread >= 0
	hero.bounds = COURT.STAIR if up else STREET
	if up:
		move_child(hero,court.ahead.get_index()-(1 if hero.get_index() < court.ahead.get_index() else 0))
		court.sort(float(steps[tread]))
	else: move_child(hero,$Shafts.get_index()+(0 if hero.get_index() < $Shafts.get_index() else 1))
	hero.lead = Callable()
	hero.puppet = false
	hero.dir = 0
	hero.vel = 0.0

# 直接站到门前平台上。
func _on_deck() -> void:
	steps = court.treads
	tread = 7
	led = Vector2(COURT.C,COURT.DECK-1.0)
	hero.position = led
	_let_go()
	hero.place(led)
	cam.position = Vector2(COURT.C,175.0-_rise(led.x,led.y))
	heading_out = true
	tick = 1.0

# 两扇门往里开，台阶上的光跟着铺宽。闸杆先落下去。
func _gate_open(open: bool) -> void:
	if open:
		_sound(STAMP)
		court.arms.frame = 1
		await get_tree().create_timer(0.16).timeout
	_sound(LATCH)
	create_tween().tween_property(court.spill,"modulate:a",1.0 if open else 0.0,0.32)
	for f: int in ([1,2,3,4] if open else [3,2,1,0]):
		await get_tree().create_timer(0.08).timeout
		court.door.frame = f
	if not open: court.arms.frame = 0

func _enter_court() -> void:
	boarding = true
	if not ResourceLoader.exists(HALL):
		_sound(LATCH)
		boarding = false
		_prompt()
		return
	await _walk(COURT.C)
	await _gate_open(true)
	await _hold()
	var tween := create_tween()
	tween.tween_property(hero,"modulate:a",0.0,0.34)
	tween.parallel().tween_property(fade,"modulate:a",1.0,0.4).set_delay(0.1)
	await tween.finished
	get_tree().set_meta(PLACE,[lawyer_x,passed_lamp])
	if get_tree().change_scene_to_file(HALL) == OK: return
	get_tree().remove_meta(PLACE)
	await _leave_court()

# 从法院出来：门开着，人从里头走到平台上，门在身后合上。
func _back_at_court() -> void:
	if get_tree().has_meta(PLACE):
		var was: Array = get_tree().get_meta(PLACE)
		lawyer_x = was[0]
		passed_lamp = was[1]
		counsel.position.x = roundf(lawyer_x)
	_on_deck()
	fade.modulate.a = 1.0
	court.door.frame = 4
	court.arms.frame = 1
	court.spill.modulate.a = 1.0
	_leave_court()

func _leave_court() -> void:
	boarding = true
	label.hide()
	led = Vector2(COURT.C,COURT.DECK-1.0)
	led_face = hero.facing
	hero.puppet = true
	hero.modulate.a = 0.0
	_go_inside(true)
	var tween := create_tween()
	tween.tween_property(fade,"modulate:a",0.0,0.32)
	tween.parallel().tween_property(hero,"modulate:a",1.0,0.3)
	await tween.finished
	_let_go()
	await _gate_open(false)
	boarding = false
	_prompt()
