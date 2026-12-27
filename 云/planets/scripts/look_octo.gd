extends "res://planets/scripts/look.gd"
## 章鱼怪的样子和躲藏变身。照 ../云/scripts/octo.gd 搬的，那边借晨当骨架，这边移动全在 player.gd，这里只换帧。
## 图和帧号都从 art/octo/octo.json 读（tools/sync_art.sh 拷来的），走法 A / B 换图不用改这里。100ms 一帧。
##
## 走：起步 3 帧 → 走 6 帧循环 → 停下 2 帧。坡：看脚下前后 12 像素的坡度分五级，换帧时才换级、一次一级，走到第几帧不变。
## 跳：蓄力 1 帧（0.1 秒）才离地，空中按竖直速度挑姿势，落地 2 帧（跑着落地：压扁 1 帧 → 起步的第二帧撑起来一半 → 接着走）。
## 梯子：climb 6 帧，往上正着放、往下倒着放（爬速 72 = 每帧 7.2 像素，改爬速要连帧速一起改）；停手先放到第 0 帧，再接 climb_hang。
## 躲：蜷 6 帧 → 变 5 帧，共 1.1 秒。蜷的 0.6 秒里被看见就弹回来；开始变色以后就认不出了。
##   没人看的时候会睁眼瞄、伸一截触手尖；有人看就全收起来。变身的计算放在后台线程，趁蜷的时候算完。

signal hid
signal shown
signal failed                       # 被看见，没躲成

const MIMIC := preload("res://planets/scripts/octo_mimic.gd")
const SHEET := preload("res://planets/art/octo/octo.png")
const TIP := preload("res://planets/art/octo/octo_tip.png")
const META := preload("res://planets/art/octo/octo.json")
const MS := 0.1
const DUE := MS - 0.001            # 60 帧下 6 格加起来是 0.0999…，不减一点就会拖到第 7 格，变成 117 毫秒
const LV := {2: "_up2", 1: "_up1", 0: "", -1: "_down1", -2: "_down2"}      # octo.json 里动作名的后缀
const ENTER := [7.5, 22.5]          # 坡度超过几度算第一级、第二级
const LEAVE := [5.0, 20.0]          # 低于几度才退回来
const AIR_MIN := 0.08               # 离地不到这么久不换空中姿势（下坡、台阶上一两帧的腾空）
const TIP_SIZE := 12
const EYE := Color8(249, 222, 167)
const EYE_D := Color8(205, 170, 112)
const PUPIL := Color8(64, 29, 36)
const AIR := ["jump_rise:0", "jump_rise:1", "jump_apex:0", "jump_apex:1", "jump_fall:0", "jump_fall:1"]

var seen_fn: Callable               # () -> bool：现在有没有人看着
var watcher_fn: Callable            # () -> float：最近的人在哪（世界 x），没有返回 NAN；眼睛往那边瞄
var state := FREE
var frame := 0                      # 现在是第几帧（自测看）
var level := 0                      # 用哪一级坡的图：-2～2，正 = 面前是上坡
var last := {}                      # 上一次变成了什么（octo_mimic.grab 的结果）

var _size: Vector2i
var _foot: Vector2i
var _anims: Dictionary
var _spr := Sprite2D.new()          # 本体
var _tip := Sprite2D.new()          # 触手尖（在伪装后面）
var _fake := Sprite2D.new()         # 变形 / 伪装
var _eyes := Node2D.new()
var _sheet_img: Image
var _tip_img: Image
var _anim := "idle"
var _i := 0
var _t := 0.0
var _clock := 0.0
var _next_blink := 3.0
var _face := 1                      # level 是朝哪边算的
var _air_t := 0.0
var _prop := false                  # 跑着落地，正借起步的第二帧
var _seq: Array = []                # 躲 / 出来正在放的帧：int = 本体帧号，"m0".."m4" = 变形帧
var _job := -1                      # 后台算变身的任务号
var _job_out := {}
var _frames: Array = []
var _rest: Array = []               # [平常, 吸气]
var _dark := Color.BLACK
var _eye_at := Vector2i(-1, -1)
var _eye_two := false
var _eye_open := 0                  # 0 看不见 1 一条缝 2 睁开
var _look := 0
var _act_t := 0.0
var _tip_side := 1
var _tip_edge := 0
var _pad := 0
var _drops := PackedInt32Array()    # 伪装每一列比脚底低几像素（躲在坡上）

func _ready() -> void:
	_size = Vector2i(int(META.data.frame[0]), int(META.data.frame[1]))
	_foot = Vector2i(int(META.data.anchor[0]), int(META.data.anchor[1]))
	_anims = META.data.anims
	_sheet_img = _rgba(SHEET)
	_tip_img = _rgba(TIP)
	for s: Sprite2D in [_tip, _spr, _fake]:
		s.centered = false
		add_child(s)
	_spr.texture = SHEET
	_spr.region_enabled = true
	_tip.region_enabled = true
	_tip.hide()
	_fake.hide()
	_eyes.draw.connect(_draw_eyes)
	add_child(_eyes)
	_show()

func _exit_tree() -> void:
	_finish_job()

func body_size() -> Vector2:
	return Vector2(10, 40)

func tall() -> float:
	return 46.0

func jump_delay() -> float:
	return MS

static func _rgba(t: Texture2D) -> Image:
	var im := t.get_image()
	if im.is_compressed(): im.decompress()
	im.convert(Image.FORMAT_RGBA8)
	return im

# ---------------------------------------------------------------- 每个物理帧
func tick(dt: float) -> void:
	_t += dt
	_clock += dt
	match state:
		FREE: _free(dt)
		HIDDEN: _hidden(dt)
		_: _play_seq()

func _free(dt: float) -> void:
	var m: String = player.motion()
	_air_t = _air_t + dt if m in ["jump", "fall"] else 0.0
	if m in ["climb", "hang"]:
		level = 0
		_climb(m)
		return
	if m == "crouch":
		_play("jump_crouch", 0)
		return
	if m in ["jump", "fall"]:
		if m == "jump" or _air_t >= AIR_MIN: _air_pose()
		return
	if _anim in ["jump_rise", "jump_apex", "jump_fall"]:
		_play("jump_land", 0)
	if _anim == "jump_land":
		if _t < DUE: return
		if m == "idle" and _i == 0:
			_play("jump_land", 1)
			return
		if m == "run":
			_play("run_start", 1)                            # 压扁了不能一下就踮高
			_prop = true
		else:
			_anim_to("idle")
	match m:
		"run":
			if _anim not in ["run", "run_start"]: _anim_to("run_start")
		"stop":
			if _anim in ["run", "run_start"]: _anim_to("run_stop")
		_:
			if _anim not in ["idle", "blink", "run_stop"]: _anim_to("idle")
	if _anim == "idle" and _clock > _next_blink:
		_next_blink = _clock + randf_range(2.5, 5.0)
		_anim_to("blink")
	if player.facing != _face: _show()                       # 转身马上翻，不等换帧
	var dur := MS * 2 if _anim == "idle" else MS             # 待机放慢一倍，呼吸不要急
	if _t < dur - 0.001: return
	_t = maxf(_t - dur, 0.0)
	_i += 1
	if _prop and _anim == "run_start": _i = _list(_anim).size()          # 只借那一帧，不接着起步
	_prop = false
	if _i >= _list(_anim).size():
		match _anim:
			"run_start": _anim = "run"
			"run_stop":
				if m == "stop":                              # 快走停下来滑得久：最后一帧撑住
					_i -= 1
					return
				_anim = "idle"
			"blink": _anim = "idle"
		_i = 0
	_show()

func _climb(m: String) -> void:
	if _anim not in ["climb", "climb_hang"]:
		_play("climb", 0)
		return
	var still: bool = m == "hang" or player.ladder.get("kind", "") == "lift"      # 乘电梯不用爬
	if _anim == "climb_hang":                                # 和 climb 第 0 帧是同一个姿势，随时能接
		if not still: _play("climb", 0)
		elif _t >= MS + DUE: _play("climb_hang", (_i + 1) % _list("climb_hang").size())
		return
	if _t < DUE: return
	var n := _list("climb").size()
	var way := -1 if player.held("down") else 1
	if still:
		if _i == 0:
			_play("climb_hang", 0)
			return
		way = -1 if _i <= n / 2 else 1                       # 停手：走近路回到第 0 帧，最多 0.3 秒
	_play("climb", posmod(_i + way, n))

func _air_pose() -> void:
	var vy: float = player.velocity.y
	var want := 1 if vy < -120.0 else 2 if vy < -20.0 else 3 if vy < 100.0 else 4 if vy < 200.0 else 5
	var now := AIR.find("%s:%d" % [_anim, _i])
	if now < 0:
		_play_air(0 if vy < 0.0 else want)
	elif _t >= DUE:                                          # 一帧至少放满 100ms；只往后走，跳得低就跳过中间的
		want = clampi(want, now, now + 2)
		if want != now: _play_air(want)
		elif vy < -120.0 and now > 1: _play_air(0)           # 刚落地又起跳

func _play_air(k: int) -> void:
	_play(AIR[k].get_slice(":", 0), int(AIR[k].get_slice(":", 1)))

func _anim_to(anim: String) -> void:
	_play(anim, 0)

func _play(anim: String, i: int) -> void:
	if anim == _anim and i == _i: return
	_anim = anim
	_i = i
	_prop = false
	_t = 0.0
	_show()

## 被警察拖着：放 held_up / held / held_walk / held_down 的第 i 格，返回被攥住的点离脚底多远（朝右时）。警察那边是哪一格，这边就放哪一格
func held(anim: String, i: int) -> Vector2:
	level = 0
	_play(anim, posmod(i, _anims[anim].frames.size()))
	return held_at(anim, i)

func held_at(anim: String, i: int) -> Vector2:
	var g: Array = _anims[anim].grip[posmod(i, _anims[anim].frames.size())]
	return Vector2(float(g[0]) - _foot.x, float(g[1]) - _foot.y)

## 松手了：缩一下再站好
func let_go() -> void:
	_play("jump_land", 0)

# ---------------------------------------------------------------- 坡
func _want_level(deg: float) -> int:
	var now := absi(level) if signi(level) == int(signf(deg)) else 0
	var n := 0
	for k in 2:
		if absf(deg) >= (LEAVE[k] if now > k else ENTER[k]): n = k + 1
	return n * int(signf(deg))

## 换帧的时候叫一次：往该在的那一级挪一级。转身是同一个坡，上坡直接变下坡
func _step_level() -> void:
	if player == null: return
	if player.facing != _face:
		_face = player.facing
		level = -level
	elif player.state == "ground":
		level += signi(_want_level(player.ground_slope()) - level)

func _list(anim: String) -> Array:
	return _anims.get(anim + LV[level], _anims[anim]).frames

func _show() -> void:
	_step_level()
	var l := _list(_anim)
	_show_frame(int(l[_i % l.size()]))

## 第 k 帧在图里的格子（tools/pack_sheets.py 排成了多行，一行 cols 格）
func _cell(k: int) -> Rect2i:
	var cols := int(META.data.cols)
	return Rect2i(Vector2i(k % cols, k / cols) * _size, _size)

func _show_frame(k: int) -> void:
	_spr.show()
	_fake.hide()
	frame = k
	_spr.region_rect = _cell(k)
	var left: bool = player != null and player.facing < 0
	_spr.flip_h = left
	_spr.position = Vector2(-(_size.x - 1 - _foot.x) if left else -_foot.x, -_foot.y)

func _show_tex(t: Texture2D) -> void:
	_spr.hide()
	_fake.show()
	_fake.texture = t
	_fake.position = Vector2(-MIMIC.FX, -MIMIC.FY - _pad)

# ---------------------------------------------------------------- 躲
func can_hide() -> bool:
	return true

func hide_state() -> int:
	return state

func disguised() -> bool:
	return state == HIDDEN or (state == CURLING and _i >= 6)

func _watched() -> bool:
	return seen_fn.is_valid() and bool(seen_fn.call())

func _curl() -> Array:
	return _list("curl").map(func(k) -> int: return int(k))

func hide_now() -> void:
	if state != FREE: return
	var c := _curl()
	if _watched():                  # 有人盯着：蜷一下就弹回来
		_start(OPENING, [c[0], c[1], c[2], c[1], c[0]])
		failed.emit()
		return
	_finish_job()
	var feet: Vector2 = player.feet()
	var job := player.area.mimic_source(feet) as Dictionary
	job["x"] = feet.x
	job["ball"] = _ball(c[-1])
	job["tip"] = _tip_img
	job["tip_side"] = 1 if int(feet.x) % 2 == 0 else -1
	_drops.resize(MIMIC.CW)
	_drops.fill(0)
	if level != 0:                  # 坡上：伪装的脚底一列一列跟着坡走，不然下坡那半边悬空。平地原样不动
		for i in MIMIC.CW: _drops[i] = roundi(float(job.ground_fn.call(feet.x + i - MIMIC.FX)) - feet.y)
	job["drops"] = _drops.duplicate()
	_pad = 0
	for d in _drops: _pad = maxi(_pad, -d)
	job["pad"] = _pad
	_job_out = {}
	_job = WorkerThreadPool.add_task(_compute.bind(job, _job_out))
	_start(CURLING, c + ["m0", "m1", "m2", "m3", "m4"])

## 在后台线程里跑：只碰 Image，不碰节点和贴图
static func _compute(job: Dictionary, out: Dictionary) -> void:
	var got: Dictionary
	if job.has("prop"):                 # 小物件层直接给了一张小图：不用从背景里抠
		got = {"img": MIMIC._on_canvas(MIMIC.resize(job.prop)), "kind": "prop", "id": job.prop_id, "x": job.prop_x, "size": job.prop.get_size()}
	elif job.has("mound"):
		got = {"img": MIMIC._mound(job.src, job.src_off, job.x, job.ground_fn, job.ball, false), "kind": "ground", "x": job.x, "size": Vector2i.ZERO}
	else: got = MIMIC.grab(job.src, job.src_off, job.x, job.ground_fn, job.ball, job.src_repeat)
	var target: Image = got.img
	var imgs := []
	var steps: Array = MIMIC.morph(job.ball, target, int(job.x))
	for k in steps.size(): imgs.append(_settle(steps[k], job.drops, (k + 1.0) / steps.size(), job.pad))
	var ramp: Array = MIMIC.ramp(target)
	var eye: Vector2i = MIMIC.eye_spot(target, 11, 4)
	out.two = eye.x >= 0
	out.eye = eye if out.two else MIMIC.eye_spot(target, 4, 4)
	out.breathe = _settle(MIMIC.breathe(target), job.drops, 1.0, job.pad)
	out.tip = MIMIC.recolor(job.tip, ramp)
	out.dark = ramp[0]
	out.edge = _find_tip_edge(target, job.tip_side)
	out.side = job.tip_side
	out.imgs = imgs
	out.last = got

func _finish_job() -> void:
	if _job >= 0: WorkerThreadPool.wait_for_task_completion(_job)
	_job = -1

func _take_job() -> void:
	if _job < 0: return
	_finish_job()
	last = _job_out.last
	_frames = _job_out.imgs.map(func(im): return ImageTexture.create_from_image(im))
	_rest = [_frames[-1], ImageTexture.create_from_image(_job_out.breathe)]
	_tip.texture = ImageTexture.create_from_image(_job_out.tip)
	_dark = _job_out.dark
	_eye_at = _job_out.eye
	_eye_two = _job_out.two
	_tip_side = _job_out.side
	_tip_edge = _job_out.edge

func come_out() -> void:
	if state != HIDDEN: return
	_tuck()
	var c := _curl()
	_start(OPENING, ["m3", "m1", c[5], c[3], c[1]])

func cancel_hide() -> void:
	if state == FREE: return
	_finish_job()
	_tuck()
	state = FREE
	_anim = "idle"
	_i = 0
	_t = 0.0
	_show()

func _start(s: int, seq: Array) -> void:
	state = s
	_seq = seq
	_i = 0
	_t = 0.0
	_show_step()

func _show_step() -> void:
	var s = _seq[_i]
	if s is int:
		_show_frame(s)
	else:
		_take_job()
		_show_tex(_frames[int(String(s).trim_prefix("m"))])

func _play_seq() -> void:
	if state == CURLING and not disguised() and _watched():    # 还没蜷好就被看见
		_finish_job()
		var c := _curl()
		_start(OPENING, [c[mini(_i, 2)], c[0]])
		failed.emit()
		return
	if _t < DUE: return
	_t = maxf(_t - MS, 0.0)
	_i += 1
	if _i < _seq.size():
		_show_step()
	elif state == CURLING:
		state = HIDDEN
		_act_t = 0.0
		hid.emit()
	else:
		cancel_hide()
		shown.emit()

## 蜷好的那一团，放到拟态的画布上（朝左就翻过来）
func _ball(k: int) -> Image:
	var im := Image.create_empty(MIMIC.CW, MIMIC.CH, false, Image.FORMAT_RGBA8)
	var part := _sheet_img.get_region(_cell(k))
	var fx := _foot.x
	if player.facing < 0:
		part.flip_x()
		fx = _size.x - 1 - _foot.x
	im.blit_rect(part, Rect2i(Vector2i.ZERO, _size), Vector2i(MIMIC.FX - fx, MIMIC.FY - _foot.y))
	return im

## 伪装的每一列跟着坡上下挪（竖的还是竖的）。画布上面垫 pad 行，免得往上挪的列被裁掉
static func _settle(im: Image, drops: PackedInt32Array, k: float, pad: int) -> Image:
	var hi := 0
	for d in drops: hi = maxi(hi, d)
	if pad == 0 and hi == 0: return im
	var out := Image.create_empty(MIMIC.CW, MIMIC.CH + hi + pad, false, Image.FORMAT_RGBA8)
	for x in MIMIC.CW:
		out.blit_rect(im, Rect2i(x, 0, 1, MIMIC.CH), Vector2i(x, pad + roundi(drops[x] * k)))
	return out

## 触手尖贴着哪条边伸出来：看离地 3～9 像素那几行，伪装的边在哪
static func _find_tip_edge(im: Image, side: int) -> int:
	var edge := -1
	for y in range(MIMIC.FY - 8, MIMIC.FY - 1):
		for k in MIMIC.CW:
			var x: int = MIMIC.CW - 1 - k if side > 0 else k
			if im.get_pixel(x, y).a > 0.5:
				if edge < 0 or (x - edge) * side < 0: edge = x
				break
	return (edge if edge >= 0 else MIMIC.FX) - MIMIC.FX

func _drop(dx: int) -> int:
	return _drops[clampi(dx + MIMIC.FX, 0, MIMIC.CW - 1)]

## 变好以后：没人看就喘气、睁眼瞄一瞄、伸一截触手；一有人看就一动不动
func _hidden(dt: float) -> void:
	if _watched():
		_act_t = 0.0
		_tuck()
		_show_tex(_rest[0])
		return
	_act_t += dt
	var c := fmod(_act_t, 7.0)
	_show_tex(_rest[1] if fmod(_act_t, 1.6) > 1.0 else _rest[0])
	var e := 0                      # 眼睛：1.2 秒后先开一条缝，再睁开，左看右看，合上
	if c > 1.2 and c < 4.2: e = 1 if c < 1.3 or c > 4.1 or (c > 2.8 and c < 2.9) else 2
	_look = 0
	if watcher_fn.is_valid():
		var wx: float = watcher_fn.call()
		if not is_nan(wx): _look = signi(int(wx - player.position.x))
	if c > 2.9 and c < 3.5: _look = -_look if _look != 0 else 1
	_eye_open = e
	_eyes.queue_redraw()
	var out := 0                    # 触手尖：4.8 秒后伸出来晃一晃，再缩回去
	if c > 4.8 and c < 6.6: out = clampi(int(minf(c - 4.8, 6.6 - c) / MS) * 3, 0, 9)
	_tip.visible = out > 0
	if out > 0:
		_tip.region_rect = Rect2(int(_act_t / (MS * 1.5)) % 4 * TIP_SIZE, 0, TIP_SIZE, TIP_SIZE)
		_tip.flip_h = _tip_side < 0
		_tip.position = Vector2(_tip_edge - TIP_SIZE + 1 + out if _tip_side > 0 else _tip_edge - out, 1 - TIP_SIZE + _drop(_tip_edge))

func _tuck() -> void:
	_eye_open = 0
	_tip.hide()
	_eyes.queue_redraw()

func _draw_eyes() -> void:
	if state != HIDDEN or _eye_open == 0 or _eye_at.x < 0: return
	var o := Vector2(_eye_at) - Vector2(MIMIC.FX, MIMIC.FY)
	if _fake.texture == _rest[1]: o.y += 1                    # 吸气那一帧上半截低一行
	for k in (2 if _eye_two else 1):
		var p := o + Vector2(k * 7, _drop(_eye_at.x + k * 7 + 2 - MIMIC.FX))
		if _eye_open == 1:
			_eyes.draw_rect(Rect2(p + Vector2(0, 2), Vector2(4, 1)), _dark)
			continue
		_eyes.draw_rect(Rect2(p, Vector2(4, 4)), _dark)
		_eyes.draw_rect(Rect2(p + Vector2(0, 1), Vector2(4, 2)), EYE)
		_eyes.draw_rect(Rect2(p + Vector2(0, 3), Vector2(4, 1)), EYE_D)
		_eyes.draw_rect(Rect2(p + Vector2(1 + _look, 1), Vector2(2, 2)), PUPIL)
