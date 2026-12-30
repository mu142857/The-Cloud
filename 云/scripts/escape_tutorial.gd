extends "res://scripts/hero_hide_test.gd"
## 第一段教程：出逃那一夜，灰城街上躲巡警（2026-12-25）。scenes/escape_tutorial.tscn，编辑器里打开按 F6，自己玩。
## Lyu 看了样片（scripts/escape_intro_test.gd，自己演的那一段）：「对呀这一段就是第一段关于躲避警察的一个教程我觉得就可以」。
## 这里把那一段做成玩家自己走：←→ / A D 走，Shift 快走，↓ / S 装成路灯 / 变回来，装着的时候按 ←→ 踮脚挪。
##
## Lyu 12-25 又定了教程的四步：「先是藏，然后是跑，然后是脱离危险以后的偷，然后又是跑和藏，这就是核心机制了」。
##   同一句里还定了先后：先是撞破城墙的 CG、飞船滑行停下，章鱼下来以后才是这段教程（CG 另一边在做）。
##   教程到底在哪（城里这条街，还是墙外的森林）他还没说。所以和地点有关的东西都收在最上面「地点」那一组里，换地方改那里。
##
## 怎么教（画面里不写字。Lyu：「整个这些中文字，便签……都去掉」）：
##   头顶冒出来的小键帽（只有箭头和符号，没有字）：站着不动 → ←→；巡警的灯快照到了 → ↓；有人追 → ⇧ →；站到摊主跟前 → 空格。
##     每一样玩家自己做过就不再出来。
##   巡警面罩里有一盏灯，照到哪就是看得见哪（scripts/escape_cop.gd）：不用另外画「视线」。
## 四步：
##   一 藏  迎面来一个巡警。装成路灯，他走过去、觉得不对、回头盯着看（这时候一动就露馅）、边走边回头地走远。和样片是同一出戏。
##   二 跑  他走出去一段，回头一数，路灯多了一盏：一愣、吹哨、跑回来。这时候装着也没用，按住 Shift 跑。他披着披肩跑不久，追一阵就喘着放弃了。
##   三 偷  前面站着一个挎篮子的（摊主）。走到跟前按空格，进现成的偷盗小游戏（scripts/steal.gd，一点没改，跳过它自己的市集开场）。
##   四 再跑再藏  偷完他喊起来：巡警从后面跑来，前面又走来一个。在摊主眼皮底下（VEND_SEE 以内）装成什么都没用，他会指给巡警；
##         先跑出他看得见的地方，再装起来，等两个巡警都过去。
## 被抓到（没装好的时候站在灯里、被追上）：巡警一把攥住，黑一下，回到这一步的开头，别的都不丢。
##   这个后果是做教程的时候先选的最简单的一种，照着作者 12-24 给砂岩星球定的「被抓到只是送到这一片外面，不重来」；Lyu 还没专门给这里定过。
## 走到头：他跑出画面，淡到全黑，发 finished。next_scene 不空而且文件在，就切过去（现在教程后面接什么还没定）。
##   还没接进正篇：main.gd / level_forest.gd 一行没动。
## 命令行（-- 后面）：--next=res://scenes/xxx.tscn  演完切到哪；--auto  自己玩一遍；--auto=caught  第一步先故意被抓一次；
##   --from=run / steal / flee  从第几步开始（调试）；--steal_secs=8  偷盗小游戏只玩这么多秒（录样片用）；
##   --film=目录  每帧存一张图，演完退出（配 --fixed-fps 30）；--tutqa  自己玩一遍，被抓过、或者 400 秒没走完就报错退出。

signal finished

# ---- 地点：换地方改这一组（场景要像 scenes/city_test.tscn 那样：有 Chen 节点、Chen 有 ground_fn，镜头跟着 Chen）
const PLACE := "city"               # scenes/<名字>_test.tscn，也是 data/hero_light.json 里的键
const POSE := "lamp"                # 在这里装成什么（scripts/hero_octo.gd / hero_pose.gd 里的姿势名；空 = 让他自己按地形挑）
const START_X := 268.0
const WET_FIX := true               # 灰城的湿街面要在镜子前面多拷一次屏幕，不然镜子里照不出主角
const LAMP_EVERY := 240.0           # 路灯隔多远一盏、第一盏在哪（摊主站到灯底下才看得清）；没有灯就写 0
const LAMP_AT := 130.5
const SEARCHLIGHT := true           # 高处扫下来的探照灯（只是气氛，照到不算）
# ---- 人：巡警的新画法另有人在试，换图改这两行（帧表格式见 scripts/escape_cop.gd）
const COP_SHEET := preload("res://art/characters/empire_xun_nan/empire_xun_nan.png")
const COP_JSON := "res://art/characters/empire_xun_nan/empire_xun_nan.json"
const VENDOR := preload("res://art/characters/vendor/vendor.png")       # 40×52 一帧，待机 0～3，图里朝右，脚底 (16, 51)
const STEAL := preload("res://scripts/steal.gd")

const A_TRIGGER := 62.0             # 从起点走出这么远，第一步的巡警从对面出来
const TIRE := 6.0                   # 第二步他最多追多久
const VEND_AHEAD := 330.0           # 追的人放弃以后，摊主站在他前面多远
const VEND_SEE := 140.0             # 偷完以后摊主左右看得见多远
const END_AFTER := 620.0            # 过了摊主再走这么远就算走完

enum { PLAY, CAUGHT, BLACK, DONE, GAME }
enum { HIDE, RUN, STEAL_B, FLEE, OUT }
enum { A_WAIT, A_COME, A_PASS, A_STARE, A_LEAVE, A_COUNT, A_CHASE, A_TIRED, A_GONE, F_COME, F_SEEK }

var next_scene := ""                # 教程后面接什么还没定；有了就填，或者用 --next=

var _mode := PLAY
var _mt := 0.0
var _beat := HIDE
var _guard_air := preload("res://planets/scripts/guard_air.gd").new()
var _cop_a := EscapeCop.new()
var _cop_b := EscapeCop.new()
var _a := A_WAIT
var _at := 0.0
var _ck_x := START_X                # 这一步被抓了回到哪
var _vend := Sprite2D.new()
var _vend_x := 0.0
var _mark := Sprite2D.new()         # 摊主头上的「!」
var _mark_t := 0.0
var _pointed := false               # 摊主把他指给巡警了
var _game: Control                  # 偷盗小游戏
var _game_layer: CanvasLayer
var _game_over := false
var _steal_secs := 0.0
var _catcher: EscapeCop
var _fade := ColorRect.new()
var _dark := 1.0                    # 开场从全黑淡进来
var _dark_to := 0.0
var _beam := Polygon2D.new()        # 高处扫下来的探照灯
var _beam_x := INF
var _frame_i := 0
var _out := ""
var _auto := ""
var _from := ""
var _qa := false
var _caught_n := 0
var _hid_n := 0                     # 装好过几次
var _moved := 0.0
var _crept := 0.0
var _ran := 0.0                     # 按着 Shift 跑过多远
var _last_x := 0.0
var _idle := 0.0
var _down := false                  # 这一帧按了 ↓
var _use := false                   # 这一帧按了空格
var _keys := {}                     # 名字 -> Sprite2D
var _wait := 0.0


func _ready() -> void:
	_room = PLACE
	_x = START_X
	_force = POSE
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--film="):
			_out = a.trim_prefix("--film=")
		elif a.begins_with("--next="):
			next_scene = a.trim_prefix("--next=")
		elif a == "--auto" or a == "--tutqa":
			_auto = "clean"
			_qa = a == "--tutqa"
		elif a.begins_with("--auto="):
			_auto = a.trim_prefix("--auto=")
		elif a.begins_with("--from="):
			_from = a.trim_prefix("--from=")
		elif a.begins_with("--steal_secs="):
			_steal_secs = float(a.trim_prefix("--steal_secs="))
	_scale = 3
	super()
	_film = ""
	_lab.visible = false
	_eye_spr.visible = false
	if _out != "":
		DirAccess.make_dir_recursive_absolute(_out)
		get_window().mode = Window.MODE_WINDOWED
		get_window().size = Vector2i(480, 270)
	for c: EscapeCop in [_cop_a, _cop_b]:
		c.setup(COP_SHEET, COP_JSON)
		c.visible = false
	_vend.texture = VENDOR
	_vend.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_vend.hframes = 15
	_vend.centered = false
	_vend.offset = Vector2(-16, -51)
	_vend.visible = false
	_make_mark()
	# 探照灯：和路灯的光锥一个画法，从右上方的高处斜着打下来（顶在画面外面）
	var add := CanvasItemMaterial.new()
	add.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_beam.material = add
	_beam.polygon = PackedVector2Array([Vector2(104, -260), Vector2(142, -260), Vector2(30, 0), Vector2(-30, 0)])
	var c := Color(0.78, 0.86, 0.9)
	_beam.vertex_colors = PackedColorArray([Color(c, 0.13), Color(c, 0.13), Color(c, 0.07), Color(c, 0.07)])
	_beam.visible = false
	_make_keys()
	add_child(_guard_air)
	_ready_scene()
	var ui := CanvasLayer.new()
	ui.layer = 50
	add_child(ui)
	_fade.color = Color(0.031, 0.031, 0.039)                    # 和启动画面一个底色
	_fade.set_anchors_preset(Control.PRESET_FULL_RECT)
	_fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ui.add_child(_fade)
	match _from:                                # 调试：从后面几步开始
		"run":
			_beat = RUN
			_ck_x = START_X + 260.0
			_restart()
		"steal":
			_begin_steal(START_X + 40.0)
		"flee":
			_begin_steal(START_X + 40.0)
			_beat = FLEE
			_restart()


## 主角和街是 _enter 搭的，每次重搭以后：主角的设置、巡警、摊主、探照灯、镜子前面那一份拷贝、键帽都要重新挂上去
func _ready_scene() -> void:
	var h := hero as HeroHide
	h.bounds = Vector2(START_X - 110.0, INF)
	h.seen_fn = _watched
	h.hid.connect(func() -> void: _hid_n += 1)
	_last_x = h.position.x
	for n: Node in [_vend, _cop_a, _cop_b]:       # 都在他后面一层
		hero.add_sibling(n)
		hero.get_parent().move_child(n, hero.get_index())
	for n: Node in [_beam, _mark] + _keys.values():
		hero.add_sibling(n)
	if WET_FIX:
		var copy := BackBufferCopy.new()
		copy.copy_mode = BackBufferCopy.COPY_MODE_VIEWPORT
		var wet: Node = scene.get_node("Wet")
		wet.add_child(copy)
		wet.move_child(copy, 0)


func _enter(room: String, at := NAN) -> void:
	for n: Node in [_cop_a, _cop_b, _beam, _vend, _mark] + _keys.values():      # 别跟着旧的街一起删掉
		if n.get_parent() != null:
			n.get_parent().remove_child(n)
	super(room, at)


# ===================================================================== 每一帧
func _process(delta: float) -> void:
	_guard_air.step(delta, hero, [_cop_a, _cop_b])
	delta = minf(delta, 0.05)
	_t += delta
	_mt += delta
	var h := hero as HeroOcto
	var left := false
	var right := false
	var shift := false
	if _mode == PLAY:
		if _auto != "":
			var b := _bot(h)
			right = b[0]
			_down = b[1]
			shift = b[2]
			_use = b[3]
		else:
			left = Input.is_action_pressed("ui_left") or Input.is_key_pressed(KEY_A)
			right = Input.is_action_pressed("ui_right") or Input.is_key_pressed(KEY_D)
			shift = Input.is_key_pressed(KEY_SHIFT)
	h.dir = int(right) - int(left)
	h.fast = shift
	if _mode == DONE:                           # 跑出画面
		h.dir = 1
		h.fast = true
	if _down and _mode == PLAY:
		_toggle()
		if h._going:                            # 不自己跑去找柱子：按下去就在脚下装，玩家才估得准来不来得及
			h._settle_here()
	if _use and _mode == PLAY and _beat == STEAL_B and h.state == HeroHide.FREE and absf(h.position.x - _vend_x) < 34.0:
		_mode = GAME
		_mt = 0.0
		_dark_to = 1.0
		h.dir = 0
	_down = false
	_use = false
	if h.state != HeroHide.FREE:
		if h.state == HeroHide.HIDDEN and not h.fast:           # 踮着走；按着 Shift 走就是不装了
			h.sneak = h.dir
		elif h.dir != 0 and h.fast:
			h.come_out()
		h.dir = 0
	var dx := absf(h.position.x - _last_x)
	_moved += dx if h.state == HeroHide.FREE else 0.0
	_crept += dx if h.state == HeroHide.HIDDEN else 0.0
	_ran += dx if h.state == HeroHide.FREE and h.fast else 0.0
	_idle = 0.0 if dx > 0.01 or h.state != HeroHide.FREE else _idle + delta
	_last_x = h.position.x

	match _mode:
		PLAY:
			_story(h, delta)
			if _mode == PLAY and _beat == OUT and h.position.x >= _vend_x + END_AFTER:
				_mode = DONE
				_mt = 0.0
				_dark_to = 1.0
		CAUGHT:
			_catch_step(h, delta)
		BLACK:
			if _mt > 0.55:
				_restart()
		GAME:
			_game_step()
		DONE:
			if _dark >= 1.0 and _mt > 1.4:
				_end()
	_dark = move_toward(_dark, _dark_to, delta / (0.9 if _mode == DONE or _t < 2.0 else 0.35))
	_fade.color.a = floorf(_dark * 8.0 + 0.5) / 8.0             # 一档一档地黑，不要柔的渐变
	if _beam_x != INF:
		_beam_x -= 70.0 * delta
		_beam.visible = _beam_x > h.position.x - 700.0
		_beam.position = Vector2(roundf(_beam_x), h.position.y)
	_vend.frame = int(_t * 10.0) % 4
	if _beat in [FLEE, OUT] and absf(h.position.x - _vend_x) > 6.0:      # 偷完以后他盯着他看
		_vend.scale.x = signf(h.position.x - _vend_x)
	_mark_t = maxf(_mark_t - delta, 0.0)
	_mark.visible = _mark_t > 0.0 and _vend.visible
	_mark.position = (_vend.position + Vector2(-2, -64 - (2 if _mark_t > 1.3 else 0))).round()
	_hints(h)
	chen.position.x = h.position.x            # 街景自己的镜头跟着晨
	chen.set("facing", h.facing)
	if _out != "":
		_shoot(_frame_i)
		_frame_i += 1
	if _qa and _t > 400.0:
		print("ESCAPE_TUT_QA FAIL 超时 x=%d 第%d步" % [h.position.x, _beat])
		get_tree().quit(1)


## 没装好：站着、正在变回来、刚按下还没摆到位、正往合适的地方跑
func _exposed(h: HeroOcto) -> bool:
	if h._going or h.state in [HeroHide.FREE, HeroHide.OPENING]:
		return true
	return h.state == HeroHide.CURLING and h._p < HeroPose.T_DUCK + HeroPose.T_HOLD + HeroPose.T_SNAP


## 给主角用：现在有没有巡警的灯照着他（照着就不敢挪）
func _watched() -> bool:
	return _mode == PLAY and (_cop_a.sees(hero.position.x) or _cop_b.sees(hero.position.x))


func _set_a(s: int) -> void:
	_a = s
	_at = 0.0


func _spawn(c: EscapeCop, x: float, face: int, anim: String) -> void:
	c.position = Vector2(roundf(x), hero.position.y)
	c.face = face
	c.frozen = false
	c.then([])
	c.play(anim)
	c.visible = true


# ===================================================================== 四步
func _story(h: HeroOcto, delta: float) -> void:
	_at += delta
	var a := _cop_a
	var gap := a.position.x - h.position.x      # 巡警在他右边多远（负的 = 在左边）
	var chasing := _a in [A_CHASE]
	match _a:
		A_WAIT:
			if _beat == HIDE and h.position.x > START_X + A_TRIGGER:
				_spawn(a, h.position.x + 300.0, -1, "walk")
				_set_a(A_COME)
		A_COME:                             # 迎面走过来，走过去
			if SEARCHLIGHT and h.state == HeroHide.HIDDEN and _beam_x == INF and gap < 190.0:
				_beam_x = h.position.x + 330.0
			if gap < -30.0 and h.state == HeroHide.HIDDEN:
				a.then(["stop", "turn"])
				_set_a(A_PASS)
			elif gap < -150.0:
				a.then(["stop", "search", "turn", "alert", "run"])
				_set_a(A_COUNT)
		A_PASS:                             # 停下、回头
			if a.free_now() and a.anim == "idle":
				a.then(["notice", "idle", "idle", "watch"])
				_set_a(A_STARE)
		A_STARE:                            # 盯着看
			if a.free_now() and a.anim == "idle" and _at > 1.0:
				a.then(["turn", "walk_back"])
				_set_a(A_LEAVE)
		A_LEAVE:                            # 转回去，边走边回头，走出去一段
			if a.anim == "walk_back" and a.queue.is_empty() and _at > 4.2:
				a.play("walk")
				a.then(["stop", "search", "turn", "alert", "run"])      # 回头一数，路灯多了一盏
				_set_a(A_COUNT)
		A_COUNT:
			if a.anim == "alert" and _beat == HIDE:
				_beat = RUN
				_ck_x = h.position.x
			if a.anim == "run":
				_set_a(A_CHASE)
		A_CHASE:                            # 第二步：追。装着也没用，他知道是哪一盏
			if absf(gap) <= 25.0:
				_grab(a)
				return
			a.face = 1 if gap < 0.0 else -1
			# 头几秒咬在身后 110 左右（看得见他，灯尖差一点够着）；后面披肩兜风，慢下来。主角跑起来 122，光走是 72：不跑一定被追上
			a.speed["run"] = clampf(122.0 + (absf(gap) - 110.0) * 0.9, 104.0, 160.0) if _at < 3.6 else 96.0
			if _at > TIRE or (_at > 2.5 and absf(gap) > 250.0):
				a.then([])
				a.play("giveup")
				a.then(["idle", "turn", "walk"])
				_set_a(A_TIRED)
		A_TIRED:                            # 喘着放弃，往回走
			if a.anim == "giveup" and _beat == RUN:
				_begin_steal(h.position.x + VEND_AHEAD + 122.0 * 0.8)
			if absf(gap) > 380.0:
				a.visible = false
				_set_a(A_GONE)
		F_COME:                             # 第四步：听见喊声，从后面跑来
			if h.position.x < a.position.x + 150.0 and _exposed(h) and a.gaze() != 0:      # 跑到跟前他还站在那儿
				_pointed = true
			if _pointed:
				if absf(gap) <= 25.0:
					_grab(a)
					return
				a.face = 1 if gap < 0.0 else -1
			elif a.position.x >= _vend_x - 26.0:
				if absf(h.position.x - _vend_x) < VEND_SEE:         # 摊主看得见他躲在哪：指给巡警
					_pointed = true
					_mark_t = 1.6
				else:
					a.then([])
					a.play("stop")
					a.then(["idle", "trot"])
					_set_a(F_SEEK)
		F_SEEK:                             # 没人指路：打着灯往前找，找过去
			if gap > 330.0:
				a.visible = false
				_set_a(A_GONE)
		A_GONE:
			a.visible = false
	if a.visible:
		a.step(delta)
	if _cop_b.visible:                      # 第四步前面走来的那个：一直往左走
		_cop_b.step(delta)
		if _cop_b.position.x < h.position.x - 330.0:
			_cop_b.visible = false
	if _beat == FLEE and not _cop_b.visible and _a == A_GONE:
		_beat = OUT
	# 站在灯里又没装好：被看见了。正追着他的那个不用再「看见」一次
	for c: EscapeCop in [_cop_a, _cop_b]:
		if c.visible and not (c == a and (chasing or _pointed or _a in [A_COUNT, A_TIRED])) and c.sees(h.position.x) and _exposed(h):
			_caught(c)
			return


## 第三步开始：摊主站到前面去
func _begin_steal(x: float) -> void:
	_beat = STEAL_B
	_vend_x = roundf(x)
	if LAMP_EVERY > 0.0:                    # 站到前面最近那盏灯底下，靠灯柱右边一点
		_vend_x = roundf(ceilf((x - LAMP_AT) / LAMP_EVERY) * LAMP_EVERY + LAMP_AT + 15.0)
	_vend.position = Vector2(_vend_x, hero.position.y)
	_vend.scale.x = -1                      # 朝着他来的方向
	_vend.modulate = Color(1.2, 1.28, 1.34) if LAMP_EVERY > 0.0 else Color(0.8, 0.88, 0.92)      # 他的图是白天河岸的颜色，本来就暗：灯底下提亮、偏冷
	_vend.visible = true
	_ck_x = _vend_x - 30.0


# ===================================================================== 偷
func _game_step() -> void:
	if _game == null:
		if _dark < 1.0:
			return
		_game_layer = CanvasLayer.new()
		_game_layer.layer = 40                  # 在黑幕底下
		add_child(_game_layer)
		_game = STEAL.new()
		_game.skip_meet = true                  # 它自己的市集开场和拉链不要：这里从街上黑一下直接进
		_game._auto = _auto != ""
		_game_layer.add_child(_game)
		_game.finished.connect(func() -> void:
			_game_over = true
			_mt = 0.0
			_game.set_process_unhandled_key_input(false))      # 结算画面的「再来一次」不要
		_game.start_standalone()
		if _steal_secs > 0.0:
			_game._time = _steal_secs
		_game_over = false
		_dark_to = 0.0
		return
	if _game_over and (_use or _mt > (2.0 if _auto != "" else 12.0)) and _dark_to == 0.0 and _mt > 1.0:
		_dark_to = 1.0
	_use = false
	if _game_over and _dark_to == 1.0 and _dark >= 1.0:       # 回到街上：他喊起来了
		_game_layer.queue_free()
		_game = null
		_game_layer = null
		_beat = FLEE
		_restart()


# ===================================================================== 被抓
func _caught(c: EscapeCop) -> void:
	c.face = 1 if hero.position.x >= c.position.x else -1
	c.then(["whistle", "run"])
	c.play("alert")
	_seize(c)


## 已经追到跟前了：直接攥
func _grab(c: EscapeCop) -> void:
	c.then([])
	c.play("grab")
	_seize(c)


func _seize(c: EscapeCop) -> void:
	_mode = CAUGHT
	_mt = 0.0
	_wait = 0.0
	_catcher = c
	_caught_n += 1
	var h := hero as HeroOcto
	h._going = false
	h.sneak = 0
	h.dir = 0
	if h.state != HeroHide.FREE:
		h.come_out()
	for o: EscapeCop in [_cop_a, _cop_b]:
		o.frozen = o != c


func _catch_step(h: HeroOcto, delta: float) -> void:
	var c := _catcher
	if c.anim == "run" and absf(h.position.x - c.position.x) <= 25.0:
		c.then([])
		c.play("grab")
	if c.anim == "grab":
		_wait += delta
		if _wait > 0.3:
			_dark_to = 1.0
		if _dark >= 1.0:
			_mode = BLACK
			_mt = 0.0
			return
	c.step(delta)
	if c.anim == "grab" and c._af >= 4.0:                 # 攥住了就停在最后一格，别放回站姿
		c._af = 4.0


## 黑着的时候把这一步摆回开头
func _restart() -> void:
	_enter(PLACE, _ck_x if _beat != HIDE else START_X)
	_ready_scene()
	for c: EscapeCop in [_cop_a, _cop_b]:
		c.frozen = false
		c.visible = false
		c.then([])
		c.play("idle")
	_pointed = false
	_beam_x = INF
	_beam.visible = false
	_mark_t = 0.0
	var x := hero.position.x
	match _beat:
		HIDE:
			_set_a(A_WAIT)
		RUN:                                # 他刚回头数完灯
			_spawn(_cop_a, x - 135.0, 1, "alert")
			_cop_a.then(["run"])
			_set_a(A_COUNT)
		STEAL_B, OUT:
			_set_a(A_GONE)
		FLEE:                               # 刚偷完：摊主喊，后面跑来一个，前面走来一个
			_vend.scale.x = -1
			_mark_t = 1.6
			_cop_a.speed["run"] = 112.0
			_spawn(_cop_a, _vend_x - 330.0, 1, "run")
			_spawn(_cop_b, _vend_x + 470.0, -1, "walk")
			_set_a(F_COME)
	_mode = PLAY
	_mt = 0.0
	_dark_to = 0.0


func _end() -> void:
	set_process(false)
	finished.emit()
	if _qa or _auto != "":
		print("ESCAPE_TUT_QA %s 被抓%d次 装好%d次 %.1f秒" % ["PASS" if _caught_n == (2 if _auto == "caught" else 0) else "FAIL", _caught_n, _hid_n, _t])
	if next_scene != "" and ResourceLoader.exists(next_scene):
		get_tree().change_scene_to_file(next_scene)
	elif _out != "" or _qa:
		get_tree().quit(0 if not _qa or _caught_n == 0 else 1)
	else:
		get_tree().reload_current_scene()         # 单独试玩：从头再来


# ===================================================================== 头顶的键帽
## 每个键帽：宽、图案（# = 亮的那一笔）。只有箭头和符号：⇧ 是 Shift，底下一道槽是空格
const KEY_ART := {
	"left": [13, ["...#...", "..##...", ".######", "..##...", "...#..."]],
	"right": [13, ["...#...", "...##..", "######.", "...##..", "...#..."]],
	"down": [13, ["...#...", "...#...", ".#####.", "..###..", "...#..."]],
	"shift": [19, ["......#......", ".....#.#.....", "....#...#....", "...###.###...", ".....#.#.....", ".....###....."]],
	"space": [31, [".........................", ".........................", ".....#.............#.....", ".....###############....."]],
}
const KEY_BODY := Color8(38, 46, 54)
const KEY_TOP := Color8(70, 84, 94)
const KEY_RIM := Color8(132, 152, 160)
const KEY_GLYPH := Color8(216, 230, 232)
const MARK_ART := ["rrr", "rrr", "rrr", "rrr", "rrr", ".r.", "...", "rrr", "rrr"]


## 一个键帽两格：抬着、按下去（帽面矮两行）。高 14
func _make_keys() -> void:
	for k: String in KEY_ART:
		var w: int = KEY_ART[k][0]
		var art: Array = KEY_ART[k][1]
		var im := Image.create_empty(w * 2, 14, false, Image.FORMAT_RGBA8)
		for f in 2:
			var ox := f * w
			var top := 1 + f * 2
			for y in range(top, 13):
				for x in range(1, w - 1):
					if not ((x in [1, w - 2]) and (y == top or y == 12)):
						im.set_pixel(ox + x, y, KEY_BODY)
			for y in range(top, top + 9):
				for x in range(2, w - 2):
					im.set_pixel(ox + x, y, KEY_RIM if y == top else KEY_TOP)
			var gx := (w - int(art[0].length())) / 2
			var gy := top + 1 + (8 - art.size()) / 2
			for y in art.size():
				for x in art[y].length():
					if art[y][x] == "#":
						im.set_pixel(ox + gx + x, gy + y, KEY_GLYPH)
		var s := Sprite2D.new()
		s.texture = ImageTexture.create_from_image(im)
		s.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		s.hframes = 2
		s.centered = false
		s.z_index = 200
		s.visible = false
		_keys[k] = s


func _make_mark() -> void:
	var im := Image.create_empty(5, 11, false, Image.FORMAT_RGBA8)
	for y in MARK_ART.size():
		for x in 3:
			if MARK_ART[y][x] == "r":
				im.set_pixel(x + 1, y + 1, Color8(226, 214, 170))
	_mark.texture = ImageTexture.create_from_image(im)
	_mark.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_mark.centered = false
	_mark.z_index = 200
	_mark.visible = false


func _hints(h: HeroOcto) -> void:
	var show := ""
	var free := h.state == HeroHide.FREE
	if _mode == PLAY and _t > 1.6:
		if (_a == A_CHASE or (_beat == RUN and _a == A_COUNT) or (_beat == FLEE and _a == F_COME and absf(h.position.x - _vend_x) < VEND_SEE)) and not (free and h.fast and h.dir != 0):
			show = "run"
		elif _beat == STEAL_B and free and absf(h.position.x - _vend_x) < 34.0:
			show = "use"
		elif free and (_hid_n < 2 or _beat == FLEE) and _danger(h, 150.0) and not _a in [A_TIRED, A_COUNT, A_CHASE] and not (_beat == FLEE and absf(h.position.x - _vend_x) < VEND_SEE):
			show = "down"
		elif free and _moved < 40.0 and _idle > 1.2:
			show = "walk"
		elif h.state == HeroHide.HIDDEN and _beat == HIDE and _crept < 12.0 and _a == A_LEAVE and not _danger(h, 120.0) and h._act_t > 0.6:
			show = "creep"
	var head := h.position + Vector2(0, -92 if free else -106)
	var tick := int(_t / 0.4) % 2
	var at := {"down": [Vector2(-6, 0), tick], "left": [Vector2(-14, 0), 0], "right": [Vector2(1, 0), tick]}
	var on := {"down": ["down"], "walk": ["left", "right"], "creep": ["left", "right"], "run": ["shift", "right"], "use": ["space"]}.get(show, []) as Array
	if show == "run":
		at = {"shift": [Vector2(-17, 0), 1], "right": [Vector2(4, 0), tick]}
	elif show == "use":
		at = {"space": [Vector2(-15, 0), tick]}
	for k: String in _keys:
		var s: Sprite2D = _keys[k]
		s.visible = k in on
		if s.visible:
			s.position = (head + at[k][0]).round()
			s.frame = at[k][1]


## 再不躲就要被照到了：有巡警朝这边来，灯再过 reach 那么远就到；或者他正回头看
func _danger(h: HeroOcto, reach: float) -> bool:
	for c: EscapeCop in [_cop_a, _cop_b]:
		if not c.visible or c.frozen:
			continue
		var d := (h.position.x - c.position.x) * c.face       # 在他面前多远（负的 = 在他背后）
		if d > -14.0 and d < EscapeCop.RANGE + reach * (2.2 if c.anim in ["run", "trot"] else 1.0):
			return true
		if c.gaze() == -c.face and -d < EscapeCop.RANGE + 20.0:
			return true
	return false


# ===================================================================== 自己玩一遍
## 返回 [往右走, 按 ↓, Shift, 空格]
func _bot(h: HeroOcto) -> Array:
	var free := h.state == HeroHide.FREE
	if _auto == "lazy":
		return [false, false, false, false]        # 什么都不按（看键帽）
	if _auto == "caught" and _caught_n == 0:
		return [true, false, false, false]         # 第一次不躲，直直走进灯里
	if _a == A_CHASE or (_beat == RUN and _a == A_COUNT and _cop_a.anim in ["alert", "whistle"]):
		return [true, false, true, false]          # 跑
	if _beat == STEAL_B:
		if h.state == HeroHide.HIDDEN:
			return [false, _a in [A_TIRED, A_GONE], false, false]
		return [h.position.x < _vend_x - 30.0, false, false, free and h.position.x >= _vend_x - 30.0]
	if _auto == "caught" and _caught_n == 1 and _beat == FLEE:
		return [false, free, false, false]         # 第四步先在摊主眼皮底下装一次
	if _beat == FLEE and free and h.position.x < _vend_x + VEND_SEE + 24.0:
		return [true, false, true, false]          # 先跑出摊主看得见的地方
	var danger := _danger(h, 70.0) or _a in [A_PASS, A_STARE] or (_a == A_COME and _cop_a.position.x < h.position.x) or (_a == A_LEAVE and _cop_a.anim != "walk")
	if _beat == FLEE:
		danger = _cop_a.visible or _cop_b.visible
	if free:
		if h._going:
			return [false, false, false, false]
		if danger:
			return [false, true, false, false]
		return [true, false, false, false]
	if h.state == HeroHide.HIDDEN and not danger and not _watched() and h._act_t > 0.8:
		return [false, true, false, false]
	return [false, false, false, false]


func _shoot(i: int) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%04d.png" % [_out, i])


func _unhandled_key_input(e: InputEvent) -> void:
	if not e.pressed or e.echo:
		return
	match e.keycode:
		KEY_DOWN, KEY_S:
			_down = _mode == PLAY
		KEY_SPACE, KEY_ENTER, KEY_KP_ENTER, KEY_E:
			_use = _mode == PLAY or (_mode == GAME and _game_over)
		KEY_MINUS, KEY_EQUAL:
			if _mode != GAME:
				_scale = clampi(_scale + (1 if e.keycode == KEY_EQUAL else -1), 1, 4)
				_window()
		KEY_ESCAPE:
			get_tree().quit()
