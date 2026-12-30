extends "res://scripts/hero_hide_test.gd"
## 开场样片：出逃那一夜，灰城街上（2026-12-25）。scenes/escape_intro_test.tscn，编辑器里打开按 F6，自己会演一遍。
## Lyu：「母星就是监狱星，他就是在监狱星球出生的，在监狱星生活了一辈子，然后被抓进去的前一天晚上，他准备出逃，去往别的行星」
## 「会有一段从监狱星球逃离出来的动画」。
## 这里只是整段开场里的一个镜头，拿来看方向：雨夜，他在一排路灯底下赶路，迎面来了巡警，他站到两盏路灯正中间装成第三盏；
## 巡警走过去，觉得不对，回头盯着看了一会儿，走了；他顶着路灯的样子踮脚挪了几步，再变回来跑掉。
## 没有新画的图：街是 scenes/city_test.tscn（人群藏掉，宵禁），主角是 scripts/hero_octo.gd 的「装路灯」，
## 巡警是 art/characters/empire_xun_nan（tools/empire_folk_art.py）现成的走、停、转身、探头看。
## 命令行（-- 后面）：--film=目录  每帧存一张图，演完退出（配 --fixed-fps 30）。

const COP_SHEET := preload("res://art/characters/empire_xun_nan/empire_xun_nan.png")
const COP_JSON := "res://art/characters/empire_xun_nan/empire_xun_nan.json"
const START_X := 268.0
const POST_X := 490.0               # 两盏路灯（370、610）正中间，这一段墙上没有亮着的小屏
const COP_WALK := 26.0              # json 里的 walk：每帧 2.6 像素，脚不滑
const LAMP_X := 130.5               # 路灯每 240 一盏
const COP_DARK := Color(0.40, 0.46, 0.50)        # 巡警在两盏灯之间的颜色；走到灯下亮回来
const COP_LIT := Color(0.80, 0.88, 0.92)

enum { RUN, POSE, PASS, STARE, LEAVE, CREEP, OUT, END }

var _guard_air := preload("res://planets/scripts/guard_air.gd").new()
var _cop := Sprite2D.new()
var _anims := {}
var _anim := ""
var _af := 0.0
var _cop_face := -1                 # 巡警朝哪边
var _beat := RUN
var _bt := 0.0                      # 这一拍演了多久
var _frame_i := 0
var _out := ""
var _queue: Array = []              # 巡警接下来要放的动作
var _beam := Polygon2D.new()        # 高处扫下来的探照灯
var _beam_x := INF


func _ready() -> void:
	_room = "city"
	_x = START_X
	_force = "lamp"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--film="):
			_out = a.trim_prefix("--film=")
	super()
	_film = ""
	_lab.visible = false
	if _out != "":
		DirAccess.make_dir_recursive_absolute(_out)
		get_window().mode = Window.MODE_WINDOWED
		get_window().size = Vector2i(480, 270)
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(COP_JSON))
	_anims = data["anims"]
	_cop.texture = COP_SHEET
	_cop.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	var iron := ShaderMaterial.new()
	iron.shader = preload("res://scripts/guard_eye.gdshader")
	_cop.material = iron
	_cop.hframes = 10
	_cop.vframes = 10
	_cop.centered = false
	_cop.offset = Vector2(-36, -63)
	_cop.position = Vector2(START_X + 430.0, hero.position.y)
	hero.add_sibling(_cop)
	add_child(_guard_air)
	hero.get_parent().move_child(_cop, hero.get_index())      # 巡警在他后面一层
	_play("walk")
	# 探照灯：和路灯的光锥一个画法（加色、上亮下淡），从右上方的高处斜着打下来（顶在画面外面），慢慢扫过整条街
	var add := CanvasItemMaterial.new()
	add.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_beam.material = add
	_beam.polygon = PackedVector2Array([Vector2(104, -260), Vector2(142, -260), Vector2(30, 0), Vector2(-30, 0)])
	var c := Color(0.78, 0.86, 0.9)
	_beam.vertex_colors = PackedColorArray([Color(c, 0.13), Color(c, 0.13), Color(c, 0.07), Color(c, 0.07)])
	_beam.visible = false
	hero.add_sibling(_beam)
	# 湿街面的镜子读的是屏幕；主角自己的着色器先读过一次，那一份里没有他，所以镜子里照不出他。镜子前面再拷一次。
	var copy := BackBufferCopy.new()
	copy.copy_mode = BackBufferCopy.COPY_MODE_VIEWPORT
	var wet: Node = scene.get_node("Wet")
	wet.add_child(copy)
	wet.move_child(copy, 0)


func _play(a: String) -> void:
	_anim = a
	_af = 0.0


func _process(delta: float) -> void:
	_guard_air.step(delta, hero, [_cop])
	_t += delta
	_bt += delta
	var h := hero as HeroOcto
	var gap := _cop.position.x - h.position.x
	match _beat:
		RUN:                                # 赶路；巡警从对面过来
			h.dir = 1 if h.position.x < POST_X - 8.0 else 0
			if h.dir == 0 and absf(h.vel) < 1.0:
				_toggle()
				_next(POSE)
		POSE:                               # 装路灯，探照灯扫过去，巡警走近、走过去
			if _bt > 1.2 and _beam_x == INF:
				_beam_x = h.position.x + 300.0
			if gap < -30.0:
				_queue = ["stop", "turn"]
				_next(PASS)
		PASS:                               # 巡警停下、回头
			if _queue.is_empty() and _anim == "idle":
				_seen = true
				_queue = ["notice", "idle", "idle", "watch"]
				_next(STARE)
		STARE:                              # 盯着看；他一动不敢动
			if _queue.is_empty() and _anim == "idle":
				_queue = ["turn"]
				_next(LEAVE)
		LEAVE:                              # 巡警转回去，走远
			if _queue.is_empty() and _anim == "idle":
				_seen = false
				_play("walk_back")
			if _anim == "walk_back" and _bt > 3.6:
				_play("walk")
			if gap < -150.0:
				_next(CREEP)
		CREEP:                              # 顶着路灯的样子踮脚挪
			h.sneak = 1 if _bt < 3.2 else 0
			if _bt > 3.8:
				_toggle()
				_next(OUT)
		OUT:                                # 变回来，跑
			if h.state == HeroHide.FREE:
				h.dir = 1
				h.fast = true
			if _bt > 4.6:
				_next(END)
		END:
			if _out != "":
				get_tree().quit()
	_cop_step(delta)
	if _beam_x != INF:
		_beam_x -= 70.0 * delta
		_beam.visible = true
		_beam.position = Vector2(roundf(_beam_x), hero.position.y)
	chen.position.x = hero.position.x         # 街景自己的镜头跟着晨
	chen.set("facing", hero.facing)
	_eye_spr.visible = false
	if _out != "":
		_shoot(_frame_i)
		_frame_i += 1


func _next(b: int) -> void:
	_beat = b
	_bt = 0.0


## 巡警：照 json 里的帧表放，100ms 一帧；走的那几个动作每帧往前 2.6 像素
func _cop_step(delta: float) -> void:
	var fr: Array = _anims[_anim]["frames"]
	_af += delta * 10.0
	if _af >= fr.size():
		if _anims[_anim]["loop"] and _queue.is_empty():
			_af = fmod(_af, fr.size())
		else:
			if _anim == "turn":                 # 后三帧已经朝另一边了：放完翻面
				_cop_face = -_cop_face
			_play(_queue.pop_front() if not _queue.is_empty() else "idle")
			fr = _anims[_anim]["frames"]
	elif not _queue.is_empty() and _anim in ["walk", "idle"] and _queue[0] != "idle" and int(_af) == 0 and _anim == "walk":
		_play(_queue.pop_front())               # 走到一步的头上再停
		fr = _anims[_anim]["frames"]
	if _anim in ["walk", "walk_back"]:
		_cop.position.x += _cop_face * COP_WALK * delta
	_cop.frame = int(fr[mini(int(_af), fr.size() - 1)])
	_cop.scale.x = _cop_face
	var d := absf(fposmod(_cop.position.x - LAMP_X + 120.0, 240.0) - 120.0)      # 离最近那盏灯多远
	_cop.modulate = COP_DARK.lerp(COP_LIT, clampf(1.0 - (d - 14.0) / 30.0, 0.0, 1.0))


func _shoot(i: int) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%04d.png" % [_out, i])


func _unhandled_key_input(e: InputEvent) -> void:
	if e.pressed and e.keycode == KEY_ESCAPE:
		get_tree().quit()
