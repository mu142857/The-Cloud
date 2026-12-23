extends Node2D
## 章鱼怪（躲藏原型的主角，2026-12-23）。走路借晨：scenes/chen.tscn 藏起来当「骨架」，位置、朝向、惯性、地面都是她的，
## 这里只换样子，所以能放进任何一个现成的场景，场景脚本不用改。
##
## 躲藏：hide_now() → 触手收拢蜷成一团（6 帧）→ 拟态变形（5 帧，scripts/octo_mimic.gd）→ 变成身边的东西；一共 1.1 秒。
##   没人看着才躲得成：蜷起来那 0.6 秒被看见就弹回来（seen_fn 由场景给）；开始变色以后就认不出了。
##   没人看的时候会睁一只眼瞄两下、伸一截触手尖出来；有人看就全收起来。
##   come_out()：同一套帧倒着放，跳着放（0.5 秒）。
## 所有动画 100ms 一帧。

signal hid                          # 变好了
signal shown                        # 恢复原样，能走了
signal failed                       # 被看见，没躲成

const MIMIC := preload("res://scripts/octo_mimic.gd")
const SHEET := preload("res://art/characters/octo/octo.png")
const TIP := preload("res://art/characters/octo/octo_tip.png")
const FRAME := Vector2i(72, 60)
const FOOT := Vector2i(36, 56)
const MS := 0.1
const IDLE := [0, 1, 2, 3, 4, 5]
const BLINK := [6, 7, 6]
const RUN := [8, 9, 10, 11, 12, 13]
const CURL := [14, 15, 16, 17, 18, 19]
const TIP_SIZE := 12
const EYE := Color8(243, 226, 168)
const EYE_D := Color8(205, 170, 112)
const PUPIL := Color8(38, 16, 34)

enum { FREE, CURLING, HIDDEN, OPENING }

var chen: Node2D                    # 晨（骨架）
var src: Image                      # 主层整张图
var src_off := Vector2.ZERO         # 它左上角的世界坐标
var src_repeat := true
var seen_fn: Callable               # () -> bool：现在有没有人看着
var watcher_fn: Callable            # () -> float：最近的人在哪（世界 x），没有返回 NAN；眼睛往那边瞄
var state := FREE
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
	_follow()
	_show_frame(0)


func _follow() -> void:
	position = chen.position


func _show_frame(k: int) -> void:
	_spr.visible = true
	_fake.visible = false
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
	if state != FREE:
		return
	chen.input_enabled = false
	chen.auto_dir = 0.0
	chen._vel = 0.0
	if _watched():                  # 有人盯着：蜷一下就弹回来
		state = OPENING
		_start([CURL[0], CURL[1], CURL[2], CURL[1], CURL[0]])
		failed.emit()
		return
	state = CURLING
	var ball := _ball()
	last = MIMIC.grab(src, src_off, position.x, chen.ground_fn, ball, src_repeat)
	var target: Image = last["img"]
	_frames.clear()
	for im: Image in MIMIC.morph(ball, target, int(position.x)):
		_frames.append(ImageTexture.create_from_image(im))
	_rest = [_frames[-1], ImageTexture.create_from_image(MIMIC.breathe(target))]
	var ramp: Array = MIMIC.ramp(target)
	_dark = ramp[0]
	_tip.texture = ImageTexture.create_from_image(MIMIC.recolor(TIP.get_image(), [ramp[0], ramp[1], ramp[2], ramp[3], ramp[4]]))
	_eye_at = MIMIC.eye_spot(target, 11, 4)
	_eye_two = _eye_at.x >= 0
	if not _eye_two:
		_eye_at = MIMIC.eye_spot(target, 4, 4)
	_find_tip_edge(target)
	_start(CURL + ["m0", "m1", "m2", "m3", "m4"])


func come_out() -> void:
	if state != HIDDEN:
		return
	state = OPENING
	_tuck()
	_start(["m3", "m1", CURL[5], CURL[3], CURL[1]])


## 还没蜷好就被看见
func _spring_back() -> void:
	state = OPENING
	_tuck()
	_start([CURL[mini(_seq_i, 2)], CURL[0]])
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
	_follow()
	_t += delta
	_clock += delta
	match state:
		FREE:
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
		_show_frame(0)
		chen.input_enabled = true
		shown.emit()


func _free_anim() -> void:
	var moving: bool = chen._vel > 20.0
	var want := "run" if moving else ("blink" if _anim == "blink" else "idle")
	if want != _anim:
		_anim = want
		_t = 0.0
	if _anim == "idle" and _clock > _next_blink:
		_anim = "blink"
		_t = 0.0
		_next_blink = _clock + randf_range(2.5, 5.0)
	var list: Array = {"idle": IDLE, "run": RUN, "blink": BLINK}[_anim]
	var i := int(_t / (MS if _anim != "idle" else MS * 2))         # 待机放慢一倍：呼吸不要急
	if _anim == "blink" and i >= list.size():
		_anim = "idle"
		_t = 0.0
		i = 0
	_show_frame(list[i % list.size()])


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
		_tip.position = Vector2(_tip_edge - TIP_SIZE + 1 + out if _tip_side > 0 else _tip_edge - out, -TIP_SIZE)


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
		var p := o + Vector2(k * 7, 0)
		if _eye_open == 1:
			_eyes.draw_rect(Rect2(p + Vector2(0, 2), Vector2(4, 1)), _dark)
			continue
		_eyes.draw_rect(Rect2(p, Vector2(4, 4)), _dark)
		_eyes.draw_rect(Rect2(p + Vector2(0, 1), Vector2(4, 2)), EYE)
		_eyes.draw_rect(Rect2(p + Vector2(0, 3), Vector2(4, 1)), EYE_D)
		_eyes.draw_rect(Rect2(p + Vector2(1 + _look, 1), Vector2(2, 2)), PUPIL)
