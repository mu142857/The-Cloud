extends Node2D
## 章鱼怪（躲藏原型的主角，2026-12-23）。走路借晨：scenes/chen.tscn 藏起来当「骨架」，位置、朝向、惯性、地面都是她的，
## 这里只换样子，所以能放进任何一个现成的场景，场景脚本不用改。
##
## 躲藏：hide_now() → 触手收拢蜷成一团（6 帧）→ 拟态变形（5 帧，scripts/octo_mimic.gd）→ 变成身边的东西；一共 1.1 秒。
##   没人看着才躲得成：蜷起来那 0.6 秒被看见就弹回来（seen_fn 由场景给）；开始变色以后就认不出了。
##   没人看的时候会睁一只眼瞄两下、伸一截触手尖出来；有人看就全收起来。
##   come_out()：同一套帧倒着放，跳着放（0.5 秒）。
## 所有动画 100ms 一帧。
##
## 12-23 第二轮（作者：「章鱼的动画有点不好，首先就是移动……还有就是章鱼没有爬坡或者跳跃动画」）：
##   走：起步 / 走 / 停下跟着晨自己的 run_start / run / run_stop 一帧一帧对上，速度从 0 加到 150、减到 0 都和触手的步子一致。
##   坡：看脚下前后 12 像素的真实坡度，分五级（两级上坡、平、两级下坡，图按 15°、30° 画的）。换级只在换帧的时候换，
##       一次只挪一级，走到第几帧不变，所以从平地上坡是慢慢仰起来的，不会跳姿势。进出的度数不一样（ENTER / LEAVE），不会来回抖。
##   跳：jump_press() / jump_release()，数和 cloud_steam 的晨一样（约 49 像素高，松手早跳得低）。晨一直贴着地走，
##       跳多高是这里自己算的，只抬高这个节点；position.x 还是她的，所以巡逻的人照样看得见、追得上。
##       按下先蓄力 0.1 秒（一帧）才离地；空中和蓄力时不能躲。

signal hid                          # 变好了
signal shown                        # 恢复原样，能走了
signal failed                       # 被看见，没躲成

const MIMIC := preload("res://scripts/octo_mimic.gd")
const SHEET := preload("res://art/characters/octo/octo.png")
const TIP := preload("res://art/characters/octo/octo_tip.png")
const META := preload("res://art/characters/octo/octo.json")
const FRAME := Vector2i(96, 80)
const FOOT := Vector2i(48, 60)
const MS := 0.1
const CURL := [14, 15, 16, 17, 18, 19]
const LV := {2: "_up2", 1: "_up1", 0: "", -1: "_down1", -2: "_down2"}      # octo.json 里动作名的后缀
const ENTER := [7.5, 22.5]          # 坡度超过几度算第一级、第二级
const LEAVE := [5.0, 20.0]          # 低于几度才退回来
const SLOPE_REACH := 12.0           # 看脚下前后多远（和触手扒住的地方差不多宽）
# 跳：和 ../cloud_steam/scripts/chen.gd 一样
const GRAVITY := 980.0
const JUMP_V := 310.0
const JUMP_CUT := 0.45
const MAX_FALL := 460.0
const BUFFER := 0.12
const TIP_SIZE := 12
const EYE := Color8(249, 222, 167)
const EYE_D := Color8(205, 170, 112)
const PUPIL := Color8(64, 29, 36)

enum { FREE, CURLING, HIDDEN, OPENING }
enum { GROUNDED, CROUCH, AIR, LAND }

var chen: Node2D                    # 晨（骨架）
var src: Image                      # 主层整张图
var src_off := Vector2.ZERO         # 它左上角的世界坐标
var src_repeat := true
var seen_fn: Callable               # () -> bool：现在有没有人看着
var watcher_fn: Callable            # () -> float：最近的人在哪（世界 x），没有返回 NAN；眼睛往那边瞄
var state := FREE
var jump := GROUNDED
var slope := 0                      # 现在用哪一级坡的图：-2～2，正 = 面前是上坡
var frame := 0                      # 现在是第几帧（QA 看）
var last := {}                      # 上一次变成了什么（octo_mimic.grab 的结果，QA 看）

var _spr := Sprite2D.new()          # 本体
var _tip := Sprite2D.new()          # 触手尖（在伪装后面）
var _fake := Sprite2D.new()         # 变形 / 伪装
var _eyes := Node2D.new()
var _frames: Array = []             # 变形的每一帧（ImageTexture）
var _rest: Array = []               # [平常, 吸气]
var _seq: Array = []                # 正在放的帧：int = 本体帧号，"m0".."m4" = 变形帧
var _seq_i := 0
var _t := 0.0
var _anim := "idle"
var _next_blink := 3.0
var _clock := 0.0
var _eye_at := Vector2i(-1, -1)
var _eye_two := false
var _eye_open := 0                  # 0 看不见 1 一条缝 2 睁开
var _look := 0
var _act_t := 0.0
var _tip_out := 0                   # 触手尖伸出来几像素
var _tip_side := 1
var _tip_edge := 0
var _dark := Color.BLACK
var _anims: Dictionary = META.data["anims"]
var _shown := ""                    # 正在放的动作 + 第几帧（不带坡）
var _shown_t := 0.0
var _slope_f := 1                   # slope 是朝哪边算的
var _jump_t := 0.0
var _buffer := 0.0
var _held := false
var _vy := 0.0
var _air_y := 0.0


func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	for s: Sprite2D in [_tip, _spr, _fake]:
		s.centered = false
		add_child(s)
	_spr.texture = SHEET
	_spr.region_enabled = true
	_tip.region_enabled = true
	_tip.visible = false
	_fake.visible = false
	add_child(_eyes)
	_eyes.draw.connect(_draw_eyes)
	chen.visible = false
	_slope_f = chen.facing
	slope = _want_slope(_slope_deg())
	_follow()
	_show("idle", 0)


func _follow() -> void:
	position = chen.position
	if jump == AIR:
		position.y = minf(roundf(_air_y), chen.position.y)


func airborne() -> bool:
	return jump == AIR


## 离地多高（像素）
func height() -> float:
	return chen.position.y - position.y


# ===================================================================== 坡
## 面前的坡度（度），正 = 上坡
func _slope_deg() -> float:
	var g: Callable = chen.ground_fn
	var x: float = chen.position.x + chen.facing * chen._vel * MS * 0.5      # 走着的时候往前看半帧，姿势不落后
	var d := float(g.call(x - SLOPE_REACH)) - float(g.call(x + SLOPE_REACH))
	return rad_to_deg(atan2(d, SLOPE_REACH * 2.0)) * chen.facing


func _want_slope(deg: float) -> int:
	var now := absi(slope) if signi(slope) == int(signf(deg)) else 0
	var a := absf(deg)
	var n := 0
	for k in 2:
		if a >= (LEAVE[k] if now > k else ENTER[k]):
			n = k + 1
	return n * int(signf(deg))


## 换帧的时候叫一次：往该在的那一级挪一级。转身是同一个坡，上坡直接变下坡
func _step_slope() -> void:
	if chen.facing != _slope_f:
		_slope_f = chen.facing
		slope = -slope
		return
	slope += signi(_want_slope(_slope_deg()) - slope)


func _list(anim: String) -> Array:
	return _anims[anim + LV[slope]]["frames"] if _anims.has(anim + LV[slope]) else _anims[anim]["frames"]


## 放某个动作的第 i 帧；坡只在换帧的时候跟上
func _show(anim: String, i: int) -> void:
	var key := "%s:%d" % [anim, i]
	if key != _shown or _shown_t >= MS or chen.facing != _slope_f:
		_shown = key
		_shown_t = 0.0
		_step_slope()
	_show_frame(int(_list(anim)[i]))


func _show_frame(k: int) -> void:
	_spr.visible = true
	_fake.visible = false
	frame = k
	_spr.region_rect = Rect2(k * FRAME.x, 0, FRAME.x, FRAME.y)
	var left: bool = chen.facing < 0
	_spr.flip_h = left
	_spr.position = Vector2(-(FRAME.x - 1 - FOOT.x) if left else -FOOT.x, -FOOT.y - 1)


func _show_tex(t: Texture2D) -> void:
	_spr.visible = false
	_fake.visible = true
	_fake.texture = t
	_fake.position = Vector2(-MIMIC.FX, -MIMIC.FY - 1)


func hide_now() -> void:
	if state != FREE or jump == AIR or jump == CROUCH:
		return
	jump = GROUNDED
	_buffer = 0.0
	_hold()
	var c := _list("curl").map(func(k) -> int: return int(k))
	if _watched():                  # 有人盯着：蜷一下就弹回来
		state = OPENING
		_start([c[0], c[1], c[2], c[1], c[0]])
		failed.emit()
		return
	state = CURLING
	var ball := _ball()
	last = MIMIC.grab(src, src_off, position.x, chen.ground_fn, ball, src_repeat)
	var target: Image = last["img"]
	_frames.clear()
	var steps: Array = MIMIC.morph(ball, target, int(position.x))
	for k in steps.size():
		_frames.append(ImageTexture.create_from_image(_settle(steps[k], (k + 1.0) / steps.size())))
	_rest = [_frames[-1], ImageTexture.create_from_image(_settle(MIMIC.breathe(target), 1.0))]
	var ramp: Array = MIMIC.ramp(target)
	_dark = ramp[0]
	_tip.texture = ImageTexture.create_from_image(MIMIC.recolor(TIP.get_image(), [ramp[0], ramp[1], ramp[2], ramp[3], ramp[4]]))
	_eye_at = MIMIC.eye_spot(target, 11, 4)
	_eye_two = _eye_at.x >= 0
	if not _eye_two:
		_eye_at = MIMIC.eye_spot(target, 4, 4)
	_find_tip_edge(target)
	_start(c + ["m0", "m1", "m2", "m3", "m4"])


## 蜷着、躲着、正在出来：钉在原地。每帧都按住，因为场景可能自己让她走
## （作者 12-23：「移动的时候按下空格，就会漂移」——几个测试场景的空格是「自己走」的开关）
func _hold() -> void:
	chen.input_enabled = false
	chen.auto_dir = 0.0
	chen._vel = 0.0


func come_out() -> void:
	if state != HIDDEN:
		return
	state = OPENING
	_tuck()
	var c := _list("curl")
	_start(["m3", "m1", int(c[5]), int(c[3]), int(c[1])])


## 还没蜷好就被看见
func _spring_back() -> void:
	state = OPENING
	_tuck()
	var c := _list("curl")
	_start([int(c[mini(_seq_i, 2)]), int(c[0])])
	failed.emit()


## 认不出来了：开始变色就算（蜷起来那 0.6 秒还是一只章鱼，会被看见）
func disguised() -> bool:
	return state == HIDDEN or (state == CURLING and _seq_i >= CURL.size())


func _watched() -> bool:
	return seen_fn.is_valid() and bool(seen_fn.call())


## 蜷好的那一团，放到拟态的画布上（朝左就翻过来）
func _ball() -> Image:
	var im := Image.create_empty(MIMIC.CW, MIMIC.CH, false, Image.FORMAT_RGBA8)
	var part := SHEET.get_image()
	if part.is_compressed():
		part.decompress()
	part.convert(Image.FORMAT_RGBA8)
	part = part.get_region(Rect2i(CURL[-1] * FRAME.x, 0, FRAME.x, FRAME.y))
	var fx := FOOT.x
	if chen.facing < 0:
		part.flip_x()
		fx = FRAME.x - 1 - FOOT.x
	im.blit_rect(part, Rect2i(Vector2i.ZERO, FRAME), Vector2i(MIMIC.FX - fx, MIMIC.FY - FOOT.y))
	return im


## 躲在坡上：伪装的脚底跟着坡走，一列一列上下挪（竖的还是竖的），不然下坡那半边悬空。平地（slope 0）原样不动
func _drop(dx: float) -> int:
	if slope == 0:
		return 0
	return int(roundf(float(chen.ground_fn.call(chen.position.x + dx)) - float(chen.ground_fn.call(chen.position.x))))


func _settle(im: Image, k: float) -> Image:
	if slope == 0:
		return im
	var out := Image.create_empty(MIMIC.CW, MIMIC.CH + MIMIC.CW / 2, false, Image.FORMAT_RGBA8)
	for x in MIMIC.CW:
		out.blit_rect(im, Rect2i(x, 0, 1, MIMIC.CH), Vector2i(x, int(roundf(_drop(x - MIMIC.FX) * k))))
	return out


## 触手尖从哪边、贴着哪条边伸出来：看离地 3～9 像素那几行，伪装的左右边在哪
func _find_tip_edge(im: Image) -> void:
	_tip_side = 1 if int(position.x) % 2 == 0 else -1
	var edge := -1
	for y in range(MIMIC.FY - 8, MIMIC.FY - 1):
		for k in MIMIC.CW:
			var x: int = MIMIC.CW - 1 - k if _tip_side > 0 else k
			if im.get_pixel(x, y).a > 0.5:
				if edge < 0 or (x - edge) * _tip_side < 0:
					edge = x
				break
	_tip_edge = (edge if edge >= 0 else MIMIC.FX) - MIMIC.FX


func _start(seq: Array) -> void:
	_seq = seq
	_seq_i = 0
	_t = 0.0
	_show_step()


func _show_step() -> void:
	var s = _seq[_seq_i]
	if s is int:
		_show_frame(s)
	else:
		_show_tex(_frames[int(String(s).trim_prefix("m"))])


func _process(delta: float) -> void:
	if state != FREE:
		_hold()
	_follow()
	_t += delta
	_clock += delta
	_shown_t += delta
	match state:
		FREE:
			_jump_tick(delta)
			_follow()
			if jump == GROUNDED:
				_free_anim()
		CURLING, OPENING:
			if state == CURLING and not disguised() and _watched():
				_spring_back()
				return
			while _t >= MS:
				_t -= MS
				_seq_i += 1
				if _seq_i >= _seq.size():
					_seq_done()
					return
				_show_step()
		HIDDEN:
			_hidden_tick(delta)


func _seq_done() -> void:
	_t = 0.0
	if state == CURLING:
		state = HIDDEN
		_act_t = 0.0
		hid.emit()
	else:
		state = FREE
		_anim = "idle"
		_show("idle", 0)
		chen.input_enabled = true
		shown.emit()


# ===================================================================== 跳
func jump_press() -> void:
	if state != FREE:
		return
	_held = true
	_buffer = BUFFER


func jump_release() -> void:
	_held = false


func _jump_tick(delta: float) -> void:
	_jump_t += delta
	if _buffer > 0.0 and jump in [GROUNDED, LAND]:
		_buffer = 0.0
		jump = CROUCH
		_jump_t = 0.0
	_buffer = maxf(_buffer - delta, 0.0)
	match jump:
		CROUCH:
			if _jump_t >= MS:
				jump = AIR
				_jump_t = 0.0
				_air_y = chen.position.y
				_vy = -JUMP_V
				_show("jump_rise", 0)
			else:
				_show("jump_crouch", 0)
		AIR:
			if _vy < 0.0 and not _held:
				_vy = maxf(_vy, -JUMP_V * JUMP_CUT)
			_vy = minf(_vy + GRAVITY * delta, MAX_FALL)
			_air_y += _vy * delta
			if _air_y >= chen.position.y:          # 往坡上跳，地会自己迎上来
				_air_y = chen.position.y
				if _vy >= 0.0:
					jump = LAND
					_jump_t = 0.0
					_show("jump_land", 0)
					return
			if _shown_t >= MS:                     # 一帧至少放满 100ms，再看现在该是哪个姿势
				_air_pose_now()
		LAND:
			var moving: bool = chen._vel > 20.0
			var i := int(_jump_t / MS)
			if i >= 2:
				jump = GROUNDED
				_anim = "idle"
				_t = 0.0
			elif i == 1 and moving:                # 压扁了不能一下就踮高：先撑起来一半（借起步的第二帧）
				_show("run_start", 1)
			else:
				_show("jump_land", i)


func _air_pose_now() -> void:
	var order := ["jump_rise:0", "jump_rise:1", "jump_apex:0", "jump_apex:1", "jump_fall:0", "jump_fall:1"]
	var want := 1 if _vy < -120.0 else 2 if _vy < -20.0 else 3 if _vy < 100.0 else 4 if _vy < 200.0 else 5
	var now := order.find(_shown)
	want = clampi(want, now, now + 2)              # 只往后走；跳得低就跳过中间的，不倒回去
	if want != now:
		_show(order[want].get_slice(":", 0), int(order[want].get_slice(":", 1)))


# ===================================================================== 走、站着
func _free_anim() -> void:
	# 起步 / 走 / 停下：晨自己在放哪段、第几帧，就放哪段、第几帧
	var step := String(chen.spr.animation)
	if step in ["run_start", "run", "run_stop"]:
		_anim = step
		_t = 0.0
		_show(step, mini(chen.spr.frame, _list(step).size() - 1))
		return
	if chen._vel > 20.0:            # 快走停下来滑得久一点：最后一帧撑住
		_show("run_stop", 1)
		return
	if not _anim in ["idle", "blink"]:
		_anim = "idle"
		_t = 0.0
	if _anim == "idle" and _clock > _next_blink:
		_anim = "blink"
		_t = 0.0
		_next_blink = _clock + randf_range(2.5, 5.0)
	var i := int(_t / (MS if _anim != "idle" else MS * 2))         # 待机放慢一倍：呼吸不要急
	if _anim == "blink" and i >= _list("blink").size():
		_anim = "idle"
		_t = 0.0
		i = 0
	_show(_anim, i % _list(_anim).size())


## 变好以后：没人看就喘气、睁眼瞄一瞄、伸一截触手；一有人看就一动不动
func _hidden_tick(delta: float) -> void:
	if _watched():
		_act_t = 0.0
		_tuck()
		_show_tex(_rest[0])
		return
	_act_t += delta
	var c := fmod(_act_t, 7.0)
	_show_tex(_rest[1] if fmod(_act_t, 1.6) > 1.0 else _rest[0])
	# 眼睛：1.2 秒后先开一条缝，再睁开，左看右看，合上
	var e := 0
	if c > 1.2 and c < 4.2:
		e = 1 if c < 1.3 or c > 4.1 or (c > 2.8 and c < 2.9) else 2
	_look = 0
	if watcher_fn.is_valid():
		var wx: float = watcher_fn.call()
		if not is_nan(wx):
			_look = signi(int(wx - position.x))
	if c > 2.9 and c < 3.5:
		_look = -_look if _look != 0 else 1
	if e != _eye_open:
		_eye_open = e
	_eyes.queue_redraw()
	# 触手尖：4.8 秒后伸出来晃一晃，再缩回去
	var out := 0
	if c > 4.8 and c < 6.6:
		out = clampi(int(minf(c - 4.8, 6.6 - c) / MS) * 3, 0, 9)
	_tip_out = out
	_tip.visible = out > 0
	if out > 0:
		var k: int = [0, 1, 2, 3][int(_act_t / (MS * 1.5)) % 4]
		_tip.region_rect = Rect2(k * TIP_SIZE, 0, TIP_SIZE, TIP_SIZE)
		_tip.flip_h = _tip_side < 0
		# 伸出来之前整截藏在伪装后面
		_tip.position = Vector2(_tip_edge - TIP_SIZE + 1 + out if _tip_side > 0 else _tip_edge - out, -TIP_SIZE + _drop(_tip_edge))


func _tuck() -> void:
	_eye_open = 0
	_tip.visible = false
	_tip_out = 0
	_eyes.queue_redraw()


func _draw_eyes() -> void:
	if state != HIDDEN or _eye_open == 0 or _eye_at.x < 0:
		return
	var o := Vector2(_eye_at) - Vector2(MIMIC.FX, MIMIC.FY + 1)
	if _fake.texture == _rest[1]:
		o.y += 1                    # 吸气那一帧上半截低一行
	for k in (2 if _eye_two else 1):
		var p := o + Vector2(k * 7, _drop(_eye_at.x + k * 7 + 2 - MIMIC.FX))
		if _eye_open == 1:
			_eyes.draw_rect(Rect2(p + Vector2(0, 2), Vector2(4, 1)), _dark)
			continue
		_eyes.draw_rect(Rect2(p, Vector2(4, 4)), _dark)
		_eyes.draw_rect(Rect2(p + Vector2(0, 1), Vector2(4, 2)), EYE)
		_eyes.draw_rect(Rect2(p + Vector2(0, 3), Vector2(4, 1)), EYE_D)
		_eyes.draw_rect(Rect2(p + Vector2(1 + _look, 1), Vector2(2, 2)), PUPIL)
