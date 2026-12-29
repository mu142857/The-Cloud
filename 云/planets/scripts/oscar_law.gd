extends Node2D
## 2026-12-29 · 法务部三屏。沿用旧雨城的街、路灯、湿地、晨和人群。
## 只在这里给逆行的律师一只皮包、一份可以查的案卷。照着设计稿从右边站口出来。
## 本段是站台试乘。收据是案卷里的样张，未接收钱、任务或正式存档。
const CENTRAL := "res://planets/scenes/oscar_central.tscn"
const PRINTER := preload("res://planets/art/oscar/law/dispenser.png")
const GATE := preload("res://planets/art/oscar/law/metro.png")
const BAG := preload("res://planets/art/oscar/law/file.png")
const SUIT := preload("res://art/city/hood_100.png")
const SLIDE := preload("res://audio/sfx/paper_slide.wav")
const STAMP := preload("res://audio/sfx/card_beep.wav")
const OPEN := preload("res://audio/sfx/page_turn.wav")
const RAIL := preload("res://audio/sfx/rail_tap.wav")
const ENV := preload("res://scripts/env_light.gd")
const CASE := &"oscar_law_receipts"
const WEST := 80.0
const EAST := 1370.0
const LAMP := 370.0
const ACT := [KEY_E,KEY_SPACE,KEY_Z,KEY_F,KEY_ENTER]

@onready var chen: Node2D = $Chen
@onready var cam: Camera2D = $Camera
var gates := Node2D.new()
var counsel := Node2D.new()
var suit := Sprite2D.new()
var papers := Node2D.new()
var hud := CanvasLayer.new()
var label := Label.new()
var casebook := preload("res://planets/scripts/oscar_receipts.gd").new()
var fade := ColorRect.new()
var fx := AudioStreamPlayer.new()
var rain := AudioStreamPlayer.new()
var lawyer_x := 1090.0
var stride := 0.0
var tick := 0.0
var heading_out := false
var boarding := false
var focus := ""
var passed_lamp := false
var waiting := 0.0

func _ready() -> void:
	if not GameSettings.loaded: GameSettings.load_and_apply()
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--lang="): I18n.lang = I18n.match_locale(arg.trim_prefix("--lang="))
	chen.ground_fn = func(_x): return 228.0
	chen.set_env("city",func(c): return ENV.polygon_shafts(c,$Shafts))
	chen.position = Vector2(1257,229)
	chen._set_facing(-1)
	cam.position = Vector2(1200,175)
	# 先画人和街口，再罩同一盏灯。只让湿地取像一次，连票夹也有倒影。
	add_child(gates)
	move_child(gates,$Shafts.get_index())
	gates.draw.connect(_gatelines)
	add_child(counsel)
	move_child(counsel,$Shafts.get_index())
	# 同一条路上的慢行者从律师身后经过，不会在玩家读档案时挡住皮包。
	move_child($MainNear,counsel.get_index())
	counsel.position = Vector2(lawyer_x,227)
	counsel.add_child(suit)
	suit.texture = SUIT
	suit.hframes = 8
	suit.vframes = 10
	suit.position = Vector2(0,-49)
	suit.flip_h = true
	var dye := ShaderMaterial.new()
	dye.shader = preload("res://scripts/city_crowd_ramp.gdshader")
	dye.set_shader_parameter("lo",Color("101621"))
	dye.set_shader_parameter("hi",Color("445062"))
	dye.set_shader_parameter("rim",Color("97b5bc"))
	suit.material = dye
	counsel.add_child(papers)
	papers.draw.connect(_folio)
	process_priority = 5
	DevWarp.visibility_changed.connect(_map_toggle)
	hud.layer = 15
	add_child(hud)
	hud.add_child(label)
	label.theme = UITheme.get_theme()
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	label.add_theme_stylebox_override("normal",UITheme.box(Color("10191fea")))
	label.add_theme_color_override("font_color",Color("ffe1a2"))
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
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
	fx.bus = "SFX"
	fx.volume_db = -12
	add_child(fx)
	rain.stream = preload("res://audio/sfx/rain_loop.wav")
	rain.bus = "SFX"
	rain.volume_db = -20
	add_child(rain)
	rain.play()

func _exit_tree() -> void:
	fx.stop()
	rain.stop()

func _gatelines() -> void:
	for x: float in [WEST,EAST]:
		gates.draw_texture(GATE,Vector2(x-60,75))
		var nameplate := I18n.row_text(["Metro","地铁","Métro"] if x==WEST else ["Legal","法务部","Droit"])
		gates.draw_string(UITheme.font(),Vector2(x-45,106),nameplate,HORIZONTAL_ALIGNMENT_CENTER,90,14,Color("e8c694"))

	gates.draw_texture(PRINTER,Vector2(1271,157))
	var h := roundi(18*smoothstep(0.28,0.91,tick))
	gates.draw_rect(Rect2(1280,187,16,h),Color("c4dad5"))
	if h > 5: gates.draw_rect(Rect2(1282,189,12,2),Color("649098"))
	if h > 12:
		gates.draw_rect(Rect2(1283,193,10,1),Color("46727b"))
		gates.draw_rect(Rect2(1283,196,7,1),Color("46727b"))

func _folio() -> void:
	var bob := 1 if suit.frame in [1,2,5,6] else 0
	papers.draw_rect(Rect2(-16,0,29,2),Color("10111dbd"))
	var flash := fposmod(tick,2.1)
	var raise := roundi(5.0*smoothstep(0,0.2,flash)*(1.0-smoothstep(0.65,0.95,flash)))
	papers.draw_texture(BAG,Vector2(-29,-62+bob-raise))
	# 暖表盘从卷宗后探出。右向的人群全是冷色，只有这只表的反光和票根同色。
	var wrist := Vector2(-13,-69+bob-raise)
	# 手指勾住提梁，手腕和提梁一起抬高。
	papers.draw_line(Vector2(-1,-50+bob),wrist,Color("212738"),8)
	papers.draw_line(Vector2(-3,-52+bob),wrist,Color("4c5869"),4)
	papers.draw_line(wrist,Vector2(-8,-62+bob-raise),Color("514342"),6)
	papers.draw_line(Vector2(-12,-64+bob-raise),Vector2(-6,-62+bob-raise),Color("ae8065"),3)
	papers.draw_circle(wrist,4,Color("9b613f"))
	papers.draw_circle(wrist,3,Color("ffd395"))
	papers.draw_line(wrist,wrist+Vector2(-2,-1),Color("643527"))
	if flash>0.24 and flash<0.42:
		papers.draw_rect(Rect2(wrist.x-6,wrist.y-1,13,1),Color("ffe8be"))
		papers.draw_rect(Rect2(wrist.x,wrist.y-5,1,9),Color("ffe8be"))

func _process(dt: float) -> void:
	# 镜头只在这三屏里跟人。碰到街口不许从另一边绕回来。
	var x := clampf(chen.position.x,38,1402)
	chen.position.x = x
	var target := clampf(x+chen.facing*36.0,240,1200)
	cam.position.x = lerpf(cam.position.x,target,1-exp(-4.0*dt))
	var wet: ShaderMaterial = $Wet/Rect.material
	wet.set_shader_parameter("cam_left",cam.position.x-240)
	wet.set_shader_parameter("chen_x",x-cam.position.x+240)
	if boarding or DevWarp.visible or casebook.visible: return
	var left := Input.is_action_pressed("ui_left") or Input.is_key_pressed(KEY_A)
	var right := Input.is_action_pressed("ui_right") or Input.is_key_pressed(KEY_D)
	chen.input_enabled = not ((x <= 38 and left and not right) or (x >= 1402 and right and not left))
	if not chen.input_enabled: chen._vel = 0
	if tick < 0.92: gates.queue_redraw()
	if tick < 0.28 and tick + dt >= 0.28: _sound(SLIDE)
	tick += dt
	if x <= 1210: heading_out = true
	if x <= 235: passed_lamp = true
	# 往左去核对案卷。没跟上就停下来对表，跑过头也可以折返。查完才去车站。
	waiting = maxf(0,waiting-dt)
	var end := 158.0 if casebook.locked or passed_lamp else LAMP
	var speed := 102.0 if x < lawyer_x else 78.0
	# 在他身旁松手读提示，他也停下来等。跑在前面则让他继续追到灯下。
	var checking := _near_case() and x >= lawyer_x and not left and not right
	var keep_up := casebook.locked or (not checking and x < lawyer_x+196)
	if heading_out and lawyer_x > end and waiting <= 0.0 and keep_up:
		var step := minf(lawyer_x-end,speed*dt)
		lawyer_x -= step
		stride += step
		suit.frame = floori(stride*8/39.58)%8
	else:
		suit.frame = 0
	counsel.position.x = roundf(lawyer_x)
	papers.queue_redraw()
	_prompt()

func _near_case() -> bool:
	return absf(chen.position.x-lawyer_x) <= 66

func _near_gate() -> bool:
	return absf(chen.position.x-EAST) <= 54 or absf(chen.position.x-WEST) <= 54

func _near_printer() -> bool:
	return absf(chen.position.x-1290) <= 47

func _prompt() -> void:
	var x := chen.position.x
	focus = ""
	if _near_case(): focus = "file"
	if _near_printer(): focus = "ticket"
	if _near_gate():
		var gate_x := WEST if x < 720 else EAST
		var other_x := lawyer_x if focus == "file" else 1290.0
		if focus == "" or absf(x-gate_x) < absf(x-other_x): focus = "gate"
	label.visible = focus != ""
	if not label.visible: return
	var words: String
	match focus:
		"gate": words = I18n.row_text(["Metro to Commerce","地铁去商业城","Métro pour le centre commercial"])
		"ticket": words = I18n.row_text(["Arrival receipt","到站收据","Reçu d'arrivée"])
		"file": words = I18n.row_text(["Copy R-07","存根 R-07","Souche R-07"] if casebook.locked else ["Case file","查看案卷","Voir le dossier"])
	label.text = "E  " + words
	var w := ceilf(UITheme.font().get_string_size(label.text,HORIZONTAL_ALIGNMENT_LEFT,-1,14).x) + 20
	label.size = Vector2(w,23)
	var sx := (lawyer_x if focus=="file" else x)-cam.position.x+240
	label.position = Vector2(roundf(clampf(sx-w*0.5,8,472-w)),226)

func _sound(clip: AudioStream) -> void:
	fx.stream = clip
	fx.play()

func _filed() -> void:
	get_tree().set_meta(CASE,true)
	_sound(STAMP)

func _close() -> void:
	waiting = 0.9
	chen.input_enabled = true
	_sound(OPEN)
	_prompt()

func _map_toggle() -> void:
	casebook.set_process(not DevWarp.visible)
	if DevWarp.visible:
		casebook.grip = INF
		chen.input_enabled = false
		chen._vel = 0
	else:
		chen.input_enabled = not (boarding or casebook.visible)

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT or what == NOTIFICATION_PAUSED:
		casebook.grip = INF

func _unhandled_input(event: InputEvent) -> void:
	if boarding or DevWarp.visible: return
	if casebook.visible:
		casebook.handle(event)
		get_viewport().set_input_as_handled()
		return
	var spot := focus
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		var at: Vector2 = event.position + Vector2(cam.position.x-240,40)
		if not label.visible or not label.get_rect().has_point(event.position):
			spot = ""
			if _near_case() and Rect2(lawyer_x-38,123,69,107).has_point(at): spot = "file"
			elif _near_printer() and Rect2(1271,157,41,72).has_point(at): spot = "ticket"
			elif _near_gate() and (Rect2(WEST-60,75,120,155).has_point(at) or Rect2(EAST-60,75,120,155).has_point(at)): spot = "gate"
	elif not (event is InputEventKey and event.pressed and not event.echo and event.keycode in ACT): return
	if spot == "": return
	get_viewport().set_input_as_handled()
	chen.input_enabled = false
	chen._vel = 0
	label.hide()
	if spot != "gate":
		_sound(OPEN)
		casebook.unfold(spot=="ticket")
	else:
		_return_train()

func _return_train() -> void:
	boarding = true
	_sound(RAIL)
	await create_tween().tween_property(fade,"modulate:a",1,0.45).finished
	var tree := get_tree()
	tree.set_meta(&"oscar_by_train",true)
	if tree.change_scene_to_file(CENTRAL)==OK: return
	tree.remove_meta(&"oscar_by_train")
	fade.modulate.a = 0.0
	boarding = false
	chen.input_enabled = true
