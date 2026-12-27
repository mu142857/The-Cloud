extends "res://planets/scripts/look.gd"
## 新画法，默认不用：启动参数加 --newocto 才换上（main.gd 的 _wear），平时游戏用的是 look_octo.gd。为什么先收着、还剩什么没做，看 PROJECT.md「章鱼贴地」。
## 章鱼怪的样子和躲藏变身。照 ../云/scripts/octo.gd 搬的，那边借晨当骨架，这边移动全在 player.gd，这里只换帧。
## 图和帧号都从 art/octo/octo.json 读（tools/sync_art.sh 拷来的），走法 A / B 换图不用改这里。100ms 一帧。
##
## 走：起步 3 帧 → 走 6 帧循环 → 停下 2 帧。坡：看脚下前后 12 像素的坡度分五级，换帧时才换级、一次一级，走到第几帧不变。
## 跳：蓄力 1 帧（0.1 秒）才离地，空中按竖直速度挑姿势，落地 2 帧（跑着落地：压扁 1 帧 → 起步的第二帧撑起来一半 → 接着走）。
## 梯子：climb 6 帧，往上正着放、往下倒着放（爬速 72 = 每帧 7.2 像素，改爬速要连帧速一起改）；停手先放到第 0 帧，再接 climb_hang。
## 躲：蜷 6 帧 → 变 5 帧，共 1.1 秒。蜷的 0.6 秒里被看见就弹回来；开始变色以后就认不出了。
##   没人看的时候会睁眼瞄、伸一截触手尖；有人看就全收起来。变身的计算放在后台线程，趁蜷的时候算完。
##
## 踩在地上：站、走、落地这些帧不直接放 octo.png，由 octo_rig.gd 照脚下画出来的地面（ground.gd）现画，八条触手各自贴着地；
##   空中、爬梯、蜷起来、被拖着还是原来的图。两种都走同一步上色（环境光、地面的反光），脚下的影子也在那里算。
##   一帧 0.1 秒里只画一次；跑过台阶这种高低不齐的地方，脚下变了 2 像素以上就中途再画一次。
##   多出来的动作只有骨架、没有帧号：settle 停住以后晃两下，land_rest 落地再沉一下，pat / feel 站久了摸摸地、摸摸跟前的东西。
## 触手碰到地的时候发 touched，尘土、草、瓦的反应听这个（字段看信号上面那行）。

signal hid
signal shown
signal failed                       # 被看见，没躲成
## at 世界坐标（贴着画出来的地面），kind = step 跑动落脚 / push 起跳蹬地 / land 落地 / slide 刹住 / pat 摸一下 / drag 被拖着擦过去，power 0～1
signal touched(at: Vector2, kind: String, power: float)

const MIMIC := preload("res://planets/scripts/octo_mimic.gd")
const SHEET := preload("res://planets/art/octo/octo.png")
const TIP := preload("res://planets/art/octo/octo_tip.png")
const META := preload("res://planets/art/octo/octo.json")
const RIG := preload("res://planets/scripts/octo_rig.gd")
const GROUND := preload("res://planets/scripts/ground.gd")
const FEET := preload("res://planets/scripts/feet.gd")
const STEPS := [[3, 6], [25], [6], [24, 28], [-6], [26]]      # 跑的第几帧，哪几条触手刚落地（离脚底几像素，朝前是正）。换走法要跟着改
const TILT_IN := [7.5, 22.5, 38.0]  # 骨架用的坡：比 level 多一级，给台阶
const TILT_OUT := [5.0, 20.0, 35.0]
const HALF := 46                    # 脚下的地面往两边看多少列
const SEE := 34                     # 脚下两边多远的地面变了要重画
const SHADOW := Color(0.17, 0.05, 0.08)
## 各种地方的光：mul 身上整体偏什么颜色，rim 朝光的边，floor_amt 肚子底下沾多少地面的颜色
const LIGHTS := {
	"sun": {"mul": Color(1.05, 1.0, 0.95), "rim": Color(1.0, 0.80, 0.52), "rim_amt": 0.12, "floor_amt": 0.30},
	"shade": {"mul": Color(0.85, 0.89, 0.86), "rim": Color(0.66, 0.84, 0.50), "rim_amt": 0.07, "floor_amt": 0.26},
	"room": {"mul": Color(0.84, 0.80, 0.84), "rim": Color(1.0, 0.84, 0.66), "rim_amt": 0.06, "floor_amt": 0.32},
	"cellar": {"mul": Color(0.70, 0.72, 0.88), "rim": Color(0.55, 0.66, 0.92), "rim_amt": 0.06, "floor_amt": 0.26},
	"none": {"mul": Color.WHITE, "rim": Color.BLACK, "rim_amt": 0.0, "floor_amt": 0.0},
}
## 不是太阳底下的地方：哪一块、块里的哪一片、哪种光（暗渠另有 under.gd 管，屋里 town.gd 知道）
const PLACES := [["sand_huaishu", Rect2(436, 290, 190, 120), "shade"],      # 老槐树底下
	["sand_huaishu", Rect2(0, 425, 1440, 115), "cellar"], ["sand_yaopo", Rect2(0, 740, 1660, 210), "cellar"], ["sand_tukeng", Rect2(0, 330, 190, 90), "cellar"]]      # 地窖和旧土洞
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
var img: Image                      # 屏幕上现在这张（headless 里贴图读不回来，自测看这个）
var shade_img: Image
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
var _rig: RefCounted
var _shade := Sprite2D.new()        # 脚下的影子
var _feet: Node2D                   # 脚边的草和碎瓦，在她前面（feet.gd）
var _pose := []                     # 现在画的是哪个姿势：["rig", 骨架第几帧] 或 ["sheet", octo.png 第几帧]
var _tilt := 0                      # 骨架用第几级坡，-3～3
var _drawn := 0                     # 屏幕上这张是照什么画的（hash），一样就不重画
var _halfway := false               # 这一帧中途查过一次地面了
var _pic_tex: ImageTexture          # 她和影子各一张贴图，只在 _init 里建一次，之后只 update 内容。别改成每帧新建
var _shade_tex: ImageTexture
var _pic_job := {}                  # 正在画（刚画完）的是照什么画的，自测拿它再画一遍来比
var _pic := -1                      # 后台画图的任务号
var _pic_hash := 0
var _pic_out := []
var _pic_left := false              # 贴着的这张是朝左的
var _under := PackedFloat32Array()  # 上次画的时候脚下的地面
var _since := 0.0                   # 上次画到现在多久
var _done := {}                     # 画好的：hash(照什么画的) → [图, 影子, 两张贴图]
var _numbers := {}                  # octo.png 第几帧 → 色号
var _lit := false                   # 这颗星球有没有光（main.gd 的 ENVS）
var _light: Dictionary = LIGHTS.none.duplicate()
var _light_t := 0.0
var _floor := Color(0.55, 0.36, 0.28)
var _bored := 8.0                   # 再站多久去摸一下
var _fall := 0.0                    # 落地前掉得多快
var _drops := PackedInt32Array()    # 伪装每一列比脚底低几像素（躲在坡上）

func _ready() -> void:
	_size = Vector2i(int(META.data.frame[0]), int(META.data.frame[1]))
	_foot = Vector2i(int(META.data.anchor[0]), int(META.data.anchor[1]))
	_anims = META.data.anims
	_sheet_img = _rgba(SHEET)
	_tip_img = _rgba(TIP)
	_rig = RIG.new()
	img = Image.create_empty(RIG.W, RIG.H, false, Image.FORMAT_RGBA8)
	shade_img = img.duplicate()
	_pic_tex = ImageTexture.create_from_image(img)
	_shade_tex = ImageTexture.create_from_image(shade_img)
	_spr.texture = _pic_tex
	_shade.texture = _shade_tex
	for s: Sprite2D in [_shade, _tip, _spr, _fake]:
		s.centered = false
		add_child(s)
	_tip.region_enabled = true
	_tip.hide()
	_fake.hide()
	_eyes.draw.connect(_draw_eyes)
	add_child(_eyes)
	_show()

func _exit_tree() -> void:
	_wait_pic()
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
	_refresh(dt)

func set_env(cfg: Dictionary) -> void:
	_lit = not cfg.is_empty()
	_light = LIGHTS[_place()].duplicate()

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
		_fall = maxf(player.velocity.y, 0.0)
		if m == "jump" or _air_t >= AIR_MIN: _air_pose()
		return
	if _anim in ["jump_rise", "jump_apex", "jump_fall"]:
		_play("jump_land", 0)
	if _anim == "jump_land":
		if _t < DUE: return
		if m == "idle" and _i == 0:
			_play("jump_land", 1)
			return
		if m == "idle":
			_play("land_rest", 0)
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
			if _anim not in ["idle", "blink", "run_stop", "settle", "land_rest", "pat", "feel"]: _anim_to("idle")
	_bored = _bored - dt if m == "idle" else randf_range(5.0, 9.0)
	if _anim == "idle" and _bored <= 0.0 and _tilt == clampi(_tilt, -2, 2):
		_bored = randf_range(8.0, 14.0)
		_anim_to("feel" if _thing_ahead() else "pat")
	if _anim == "idle" and _clock > _next_blink:
		_next_blink = _clock + randf_range(2.5, 5.0)
		_anim_to("blink")
	if player.facing != _face: _show()                       # 转身马上翻，不等换帧
	var dur := MS * 2 if _anim == "idle" else MS             # 待机放慢一倍，呼吸不要急
	if _t < dur - 0.001: return
	_t = maxf(_t - dur, 0.0)
	_i += 1
	if _prop and _anim == "run_start": _i = _count(_anim)                # 只借那一帧，不接着起步
	_prop = false
	if _i >= _count(_anim):
		match _anim:
			"run_start": _anim = "run"
			"run_stop":
				if m == "stop":                              # 快走停下来滑得久：最后一帧撑住
					_i -= 1
					return
				_anim = "settle"
			"blink", "settle", "land_rest", "pat", "feel": _anim = "idle"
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
	if anim == "held_walk" and _i % 2 == 0 and _t == 0.0: _tap(-16, "drag", 0.4)
	_refresh(0.017)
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
		_tilt = -_tilt
	elif player.state == "ground":
		var deg: float = player.ground_slope()
		level += signi(_want_level(deg) - level)
		var now := absi(_tilt) if signi(_tilt) == int(signf(deg)) else 0
		var n := 0
		for k in 3: if absf(deg) >= (TILT_OUT[k] if now > k else TILT_IN[k]): n = k + 1
		var d := n * int(signf(deg)) - _tilt
		_tilt += signi(d) * (2 if absi(d) > 2 else 1)

func _list(anim: String) -> Array:
	return _anims.get(anim + LV[level], _anims[anim]).frames

func _show() -> void:
	_step_level()
	if _anims.has(_anim):                                     # 没有帧号的动作：frame 留着上一个
		var l := _list(_anim)
		frame = int(l[_i % l.size()])
	if not _rig.has(_anim):
		_show_frame(frame)
		return
	var r: Array = _rig.anim(_anim, _tilt)
	_pose = ["rig", int(r[_i % r.size()])]
	_spr.show()
	_fake.hide()
	if is_inside_tree(): _touch()
	_refresh(0.0, true)

func _count(anim: String) -> int:
	return _list(anim).size() if _anims.has(anim) else _rig.anim(anim, 0).size()

## 第 k 帧在图里的格子（tools/pack_sheets.py 排成了多行，一行 cols 格）
func _cell(k: int) -> Rect2i:
	var cols := int(META.data.cols)
	return Rect2i(Vector2i(k % cols, k / cols) * _size, _size)

func _show_frame(k: int) -> void:
	_spr.show()
	_fake.hide()
	frame = k
	_pose = ["sheet", k]
	_refresh(0.0, true)

# ---------------------------------------------------------------- 踩在地上
## 脚下的地面：从脚底往两边各 HALF 列，每列比脚底低几像素（悬空 INF），已经翻成朝右。空中看的是正下方那层
func _look_down() -> PackedFloat32Array:
	var at := Vector2(roundf(global_position.x), roundf(global_position.y))
	var idx: int = player.stood if player.stood >= 0 else player.on_path
	var from := Vector2(at.x, player.feet().y)
	if player.state != "ground":
		idx = -1
		from.y = _floor_under(at)
		if from.y == INF or from.y - at.y > 56.0:
			var none := PackedFloat32Array()
			none.resize(HALF * 2 + 1)
			none.fill(INF)
			return none
	var g := GROUND.line(player.area, from, idx, HALF)
	for i in g.size(): g[i] -= at.y
	if player.facing < 0: g.reverse()
	return g

func _floor_under(at: Vector2) -> float:
	var y := INF
	for f in player.area.floors_at(at.x): if f >= at.y - 6.0: y = minf(y, f)
	return y

## 该重画就重画。hard = 刚换了姿势。一帧 0.1 秒里最多查两次地面：换帧的时候、过了一半的时候
func _refresh(dt: float, hard := false) -> void:
	if player == null or player.area == null or _pose.is_empty() or not is_inside_tree(): return
	_since += dt
	_light_t -= dt
	if _light_t <= 0.0:
		_light_t = MS
		_step_light()
		_grass()
	_take(false)
	_place_pic()
	if not _spr.visible or not hard and (_since < 0.05 or _halfway): return
	_halfway = not hard
	var g := _look_down()
	if not hard and player.state == "ground" and (_pose[0] != "rig" or not _uneven(g)): return
	var left: bool = player.facing < 0
	var idx: int = player.stood if player.stood >= 0 else player.on_path
	var no := PackedByteArray()
	no.resize(RIG.W)
	for x in RIG.W: no[x] = int(GROUND.hidden(player.area, idx, roundi(global_position.x) + (x - RIG.FX) * player.facing))
	_light["floor"] = _floor
	var job := {"pose": _pose, "tilt": _tilt, "push": Vector2i(0, _settle_on(g)), "left": left, "g": g, "light": _light.duplicate(), "no": no}
	var h := hash(job)
	_since = 0.0
	_under = g
	if h == _drawn: return
	_drawn = h
	job["high"] = 0.0 if player.state == "ground" else maxf(g[HALF], 0.0)
	if _pose[0] == "sheet":
		if not _numbers.has(_pose[1]): _numbers[_pose[1]] = _rig.numbers(_sheet_img.get_region(_cell(_pose[1])))
		job["src"] = _numbers[_pose[1]]
		job["wide"] = _size.x
		job["foot"] = _foot
	if _done.has(h):                                          # 平地上来回跑，画过的那几张接着用
		var d: Array = _done[h]                               # 先拿在手里：等上一张画完的时候 _done 可能满了被清空
		_wait_pic()
		_show_pic(d)
		return
	_wait_pic()                                               # 后台线程只算 Image，下一个物理帧回到主线程再贴上。headless 也走这条，没有另一条路
	_pic_job = job
	_pic_hash = h
	_pic_out = []
	_pic = WorkerThreadPool.add_task(_render_into.bind(_rig, job, _pic_out))

## 只碰 _rig 和 Image，不碰节点：在后台线程里跑
static func _render(rig: RefCounted, job: Dictionary) -> Array:
	rig.set_ground(job.g)
	if job.has("src"): rig.put(job.src, job.wide, job.foot)
	else: rig.draw(job.pose[1], job.tilt, job.push)
	rig.hide_shade(job.no)
	return [rig.paint(job.light, job.left), rig.shade(SHADOW, job.left, job.high), job.left]

static func _render_into(rig: RefCounted, job: Dictionary, out: Array) -> void:
	out.append_array(_render(rig, job))

func _take(wait: bool) -> void:
	if _pic < 0 or not wait and not WorkerThreadPool.is_task_completed(_pic): return
	WorkerThreadPool.wait_for_task_completion(_pic)
	_pic = -1
	if _done.size() > 64: _done.clear()
	_done[_pic_hash] = _pic_out
	_show_pic(_pic_out)

func _wait_pic() -> void:
	_take(true)

func _show_pic(d: Array) -> void:
	img = d[0]
	shade_img = d[1]
	_pic_left = d[2]
	_pic_tex.update(img)
	_shade_tex.update(shade_img)
	_shade.visible = _spr.visible and player.state != "climb"
	_place_pic()

## 图贴在脚底，对齐整像素。影子留在地上：跳起来不跟着飞
func _place_pic() -> void:
	var at := global_position.round()
	_spr.position = at - global_position + Vector2(-(RIG.W - 1 - RIG.FX) if _pic_left else -RIG.FX, -RIG.FY)
	_shade.position = _spr.position
	_shade.visible = _spr.visible and player.state != "climb"
	if player.state == "air" and _shade.visible:
		var y := _floor_under(at)
		if y != INF and _under.size() and _under[HALF] != INF: _shade.position.y += y - at.y - _under[HALF]

func _uneven(g: PackedFloat32Array) -> bool:
	for i in range(HALF - SEE, HALF + SEE + 1):
		if g[i] != _under[i] and (g[i] == INF or _under[i] == INF or absf(g[i] - _under[i]) >= 2.0): return true
	return false

## 身子坐多低：中间这一段地面平均比那条直的坡低几像素
func _settle_on(g: PackedFloat32Array) -> int:
	if _pose[0] != "rig": return 0
	var t := tan(deg_to_rad(RIG.TILT[absi(_tilt)])) * signi(_tilt)
	var sum := 0.0
	var n := 0
	for dx in range(-14, 15, 2):
		var y := g[HALF + dx]
		if y == INF: continue
		sum += y + dx * t
		n += 1
	return clampi(roundi(sum / n), -4, 5) if n else 0

## 现在在哪种光里
func _place() -> String:
	if not _lit or player == null or player.area == null: return "none"
	var a: Node2D = player.area
	var p: Vector2 = player.position - Vector2(0, 14)
	for u in a.unders: if u.dark_at(p) > 0.15: return "cellar"
	if a.town:
		if a.town.indoors(player.feet()): return "room"
		for b in a.book.blocks:
			if b.rect.has_point(p):
				for s in PLACES: if b.id.trim_suffix("@e").trim_suffix("@w") == s[0] and s[1].has_point(p - b.rect.position): return s[2]
	return "sun"

## 光慢慢换过去（约 0.4 秒），地面的颜色也跟着挪
func _step_light() -> void:
	var to: Dictionary = LIGHTS[_place()]
	if _spr.material and to == LIGHTS.shade: to = to.merged({"mul": Color.WHITE}, true)      # 接上 air.gd 以后树荫由它压暗，这里只留边光和地面的反光
	for k in to:
		var now = _light[k]
		_light[k] = to[k] if _near(now, to[k]) else lerp(now, to[k], 0.4)
	if player.stood < 0 and player.on_path < 0: return
	var c := GROUND.tint(player.area, player.stood if player.stood >= 0 else player.on_path, roundi(player.position.x))
	if c.a > 0.0 and not _near(_floor, c): _floor = _floor.lerp(c, 0.4)

## 脚边盖在触手前面的那一层
func _grass() -> void:
	if not is_instance_valid(_feet) or _feet.get_parent() != player.area:
		_feet = FEET.new()
		_feet.area = player.area
		_feet.z_index = player.area.chen_z + 1
		player.area.add_child(_feet)
	_feet.tick(player.position)

static func _near(a, b) -> bool:
	if a is float: return absf(a - b) < 0.01
	return maxf(absf(a.r - b.r), maxf(absf(a.g - b.g), absf(a.b - b.b))) < 0.05

## 面前一条触手够得到的地方有没有东西（缸、筐、墙边的物件）
func _thing_ahead() -> bool:
	var t: Node2D = player.area.town
	if t == null: return false
	var p: Vector2 = player.feet() + Vector2(player.facing * 30, -12)
	return t.props.any(func(q): return is_instance_valid(q.node) and t.shown(q) and Rect2(q.node.position, q.node.texture.get_size()).has_point(p))

## 换到这一帧的时候，哪些触手碰到了地
func _touch() -> void:
	match _anim:
		"run": for x in STEPS[_i % STEPS.size()]: _tap(x, "step", 0.5)
		"jump_crouch": for x in [-20, 20]: _tap(x, "push", 0.6)
		"jump_land": if _i == 0: for x in [-30, -17, 0, 18, 31]: _tap(x, "land", clampf(_fall / 420.0, 0.25, 1.0))
		"run_stop": for x in [20, -14]: _tap(x, "slide", 0.4)
		"pat": if _i in [3, 5]: _tap(34, "pat", 0.15)

func _tap(dx: float, kind: String, power: float) -> void:
	if player == null or player.area == null or touched.get_connections().is_empty(): return
	var g := _look_down()
	var x := roundi(dx * cos(deg_to_rad(RIG.TILT[absi(_tilt)])))
	var y := g[HALF + x]
	if y != INF: touched.emit(Vector2(roundf(global_position.x) + x * player.facing, roundf(global_position.y) + y), kind, power)

func _show_tex(t: Texture2D) -> void:
	_spr.hide()
	_shade.hide()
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
