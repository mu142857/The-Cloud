extends Node2D
## 粮行的吊粮袋：河床到房顶。走到袋子边按跳就骑上去，袋子漏轻了，墙前头那兜土坯把它一路坠到顶。
##   互动键按住 = 捂住洞，停着不升；跳 = 蹬出去；X/J 或 ↓ = 松手掉下去。到顶以后跳、或者往左，跳上房顶。
##   人一走袋子自己升到顶，二楼的钩竿换一袋满的，降回河床。不存档：读档总是在底下、满的。
##   骑到过顶（存档 sack_rode）：等她走开看不见了，河床上那堆粮就再也吃不完，多两只鸽子；房顶上也撒了一摊，两只鸽子守着。
##
## 手感的数、零件的格子 → data/sack.json，图 → art/newlook/sack/图.png，都是 云/tools/sand_town/集市/吊粮袋/装.py 出的，别手改。
## 不开窗口看样子：那边的 动.py（物理和这里一段段对应）、装.py 看（画法和这里一行行对应），改一边要改另一边。
##
## 漏空以前一定到得了顶：漏了几成只看升了多高（left()），不看时间，停多少次都一样。
## 前后：机器 → 她的远触手 → 袋子、粮 → 她 → 绳，都在街和路人前头，所以穿过街面那层不会一截前一截后。
## 捂洞不写字：头几回骑上去 DAB_AT 秒没按互动键，一条触手自己够一下洞口，粮断一下、袋子顿一下，又缩回来。一共最多 DABS 回，按过就再也不做。
##   她够的那一下和真的捂住走同一条路，动.py 里把 hold 按 DAB 秒就是一样的。
## 挂在粮行墙外的（钩竿、土坯兜）单独一层，她进了粮行跟着前墙一起淡掉。
## 警察：她坐稳了写 law.ride = self，这时 player.position 是绳结；松手清掉。被提走时飞碟叫 let_go()。
## 她的姿势：外形有 on_sack(剩几成, 捂没捂住, 往下多快) 就用它的，没有就画图里现成的那套，把外形藏起来。
## 用法：区域.add_child(SACK.new())，main.gd 的 load_area() 里建。没有粮行那块的地图自己走掉。

signal sound(what: String, loud: float)

const WIND := preload("res://planets/scripts/wind.gd")
const HISS := "res://planets/audio/sfx/grain_run.wav"
const DATA := "res://planets/data/sack.json"
const PIC := "res://planets/art/newlook/sack/图.png"
const BLOCK := "sand_ji_s4"
const FLAG := "sack_rode"
const RICH := 0.7                                # 骑到过顶以后，河床那堆粮最少剩多少
const LOFT := Vector2(9075, 171)                 # 房顶那摊粮的正中
const SFX := {"骑上": "pat", "短木撞上滑轮": "wood_knock", "钩竿": "wood_knock", "回到河床": "pat"}      # 先借现成的
const REACH := 36.0                              # 离绳多远按跳就骑得上
const SIDE := 15.0                               # 她坐在绳左边几格
const FOOT := 11.0                               # 脚比绳结低几格
const RUN := 150.0                               # 和 player.gd 的 RUN_SPEED、JUMP_V 一样
const JUMP_V := 310.0
const DAB_AT := 1.5                              # 多久没按就够一下
const DAB := 0.22                                # 够到洞口就缩
const DABS := 2
const HOUSE := "sand_ji_s4/liang2"               # 粮行
const ROOF := 170.0                              # 它的房顶
const SPLASH := 12                               # 半空里最多几颗溅起来的粮
enum { OFF, HOP_ON, ON, HOP_OFF }
enum { WAIT, RIDE, TOP, SWAP, FALL }

var area: Node2D
var main: Node
var player: CharacterBody2D
var tex: Texture2D
var r := {}                                      # 手感
var look := {}                                   # 摆的位置
var cells := {}
var span := 0.0                                  # 从底到顶
var clock := 0.0
var _built := false
var _seen := false

# 袋子
var state := WAIT
var at := 0.0                                    # 这个状态几秒了
var rise := 0.0
var v := 0.0
var full := 1.0
var plug := true
var open := 0.0                                  # 洞开着几成
var flow := 0.0                                  # 正漏得多大
var hold := false
var b := 0.0                                     # 上下弹
var bv := 0.0
var x := 0.0                                     # 左右荡
var xv := 0.0
var load_k := 0.62
var tip := 0.0                                   # 架子尖被拽低几格
var tipv := 0.0
var net := 0.0
var netv := 0.0
var nx := 0.0
var nxv := 0.0
var hop: Array[Vector2] = [Vector2.ZERO, Vector2.ZERO, Vector2.ZERO]      # 三层土坯：(离地几格, 速度)
# 她
var _by := 0.0                        # 她上一帧在绳子哪一边
var her := OFF
var lean := 0.0
var leanv := 0.0
var dip := 0.0
var dipv := 0.0
var _pv := 0.0
var _u := 0.0                                    # 跳上、跳下走了几成
var _from := Vector2.ZERO
var _reach := 0.0                                # 触手伸到洞口几成
var _pass := 0.0                                 # 刚松手，这么久不再接她
var _was := 999.0                                # 上一步她的脚比绳结低几格
var _ridden := false                             # 骑过了就不再提示
var _held := false                               # 自己按过捂洞了
var _dabs := 0                                   # 触手自己够过几回
var _idle := 0.0                                 # 漏着粮、没按，几秒了
var _dab := 0.0                                  # 正够着，还剩几秒
# 粮、鸽子
var _air: Array = []                             # 半空的粮：[几时漏的, x, y, 往下多快, 漏得多大, 往旁边多快]
var _splash: Array = []                          # [位置, 速度]
var _fell := 0
var _hiss: AudioStreamPlayer                     # 漏粮的沙沙声，tools/drum_sfx.py 合成的，首尾接得上
var _hiss_k := 0.0                               # 响几成
var _pop := []                                   # 挤掉的布塞：[位置, 速度]
var pile := 0.08
var _rich := false                               # 留下的那些摆出来了
var _birds: Array[Dictionary] = []
# 粮行门口的人：房顶上的鸽子啄粮，掉几粒在他头上，他仰头看。world.json 里写了 gawk 的那位
const GAWK_Y := 27.0                             # 他头顶离脚底多高
var _crumbs: Array = []                          # [位置, 速度, 几时掉, 弹过没有]
var _gawk_in := 4.0                              # 还有几秒掉下一回
var _gawk_t := -1.0                              # 仰着头几秒了，-1 = 没仰
var rng := RandomNumberGenerator.new()

var _ground := Node2D.new()
var _mach := Node2D.new()
var _wall := Node2D.new()
var _back := Node2D.new()
var _bag := Node2D.new()
var _front := Node2D.new()

func _ready() -> void:
	area = get_parent() as Node2D
	main = area.main
	if area.stream == null or not FileAccess.file_exists(DATA) or not ResourceLoader.exists(PIC) or not (area.stream.blocks as Array).any(func(q: Dictionary) -> bool: return str(q.id) == BLOCK):
		for n: Node2D in [_ground, _mach, _wall, _back, _bag, _front]: n.free()
		queue_free()
		return
	name = "吊粮袋"
	player = main.player
	position = area.book.home_at
	process_physics_priority = -5                # 先算袋子，player 再按它坐
	var book: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	r = book.feel
	look = book.look
	cells = book.cells
	tex = load(PIC)
	span = float(r.low) - float(r.top)
	rng.seed = 3
	for q: Array in [[9178.0, 0.0, false], [9166.0, 0.7, false], [9222.0, 0.4, true]]:
		_birds.append({"x": q[0], "ph": q[1], "flip": q[2], "out": -1.0, "back": -1.0})      # out、back：几时飞走、几时往回飞，-1 = 没有。房顶上的多一个 y
	if main.flag(FLAG): _leave()
	var z := int(area.chen_z)
	for q: Array in [[_ground, "地上", z - 1, _draw_ground], [_mach, "机器", z - 3, _draw_mach], [_wall, "墙外", z - 3, _draw_wall], [_back, "她后", z, _draw_back], [_bag, "袋子", z + 1, _draw_bag], [_front, "她前", z + 2, _draw_front]]:
		var n: Node2D = q[0]
		n.name = str(q[1])
		n.z_index = int(q[2])
		n.draw.connect(q[3] as Callable)
		add_child(n)
	if area.town and area.town.houses.has(HOUSE): area.town.fade_with(HOUSE, _wall)
	_built = true
	if DisplayServer.get_name() == "headless" or not ResourceLoader.exists(HISS): return
	var s: AudioStreamWAV = (load(HISS) as AudioStreamWAV).duplicate()
	s.loop_mode = AudioStreamWAV.LOOP_FORWARD
	s.loop_end = int(s.get_length() * s.mix_rate)
	_hiss = AudioStreamPlayer.new()
	_hiss.stream = s
	_hiss.volume_db = -80.0
	main.add_child(_hiss)                        # 挂在外头：换地图时慢慢收

## 漏多少响多少；她一捂住，跟着粮一起小下去。离洞远了听不见，在屋里闷
func _rustle(dt: float) -> void:
	if _hiss == null: return
	var far := (player.position - position).distance_to(knot() + _hole())
	var to := sqrt(flow) * (1.0 - smoothstep(60.0, 460.0, far))
	if area.town and area.town.indoors(player.feet()): to *= 0.3
	_hiss_k = move_toward(_hiss_k, to, dt / 0.25)
	if _hiss_k > 0.0 and not _hiss.playing: _hiss.play()
	elif _hiss_k <= 0.0 and _hiss.playing: _hiss.stop()
	_hiss.volume_db = -9.0 + linear_to_db(maxf(_hiss_k, 0.0001))
	_hiss.pitch_scale = 0.94 + 0.1 * _hiss_k                 # 漏得急，声音尖一点

func _exit_tree() -> void:
	if is_instance_valid(_hiss) and _hiss.is_inside_tree():
		var tw := _hiss.create_tween()
		tw.tween_property(_hiss, "volume_db", -60.0, 0.4)
		tw.tween_callback(_hiss.queue_free)
	if _built and is_instance_valid(player) and her != OFF: _drop()      # 换星球、关游戏：别让她一直吊着

# ================================================================ 数
func knot() -> Vector2: return Vector2(float(r.rope) + x, float(r.low) - rise + b)
func tight() -> float: return clampf(load_k * 1.25, 0.0, 1.0)
func shut() -> bool: return hold or _dab > 0.0
func weight() -> float: return (0.0 if state == SWAP else 0.62 * full) + (0.38 if her == ON else 0.0)
func road(px: float) -> float: return float(look.road[1]) + (px - float(look.road[0])) * float(look.road[2])

## 升了多高 → 还剩几成
func left(up: float) -> float:
	var u := clampf(up / float(r.span), 0.0, 1.0)
	var k := float(r.lin)
	return 1.0 - (k * u + (1.0 - k) * u * u)

## 弹簧走一步，返回 (位置, 速度)
static func _spring(p: float, vel: float, to: float, freq: float, damp: float, dt: float) -> Vector2:
	var w := TAU * freq
	vel += ((to - p) * w * w - 2.0 * damp * w * vel) * dt
	return Vector2(p + vel * dt, vel)

func _say(what: String, loud := 1.0) -> void:
	sound.emit(what, loud)
	if _seen and SFX.has(what): main.people.law.sfx(str(SFX[what]))

func _jolt(k: float) -> void:
	tipv += 26.0 * k
	for i in 3: if hop[i].x <= 0.0: hop[i].y = (16.0 + 9.0 * i) * k

# ================================================================ 每一步
func _physics_process(dt: float) -> void:
	if not _built: return
	clock += dt
	var view := Rect2(main.cam_pos - position, main.VIEW).grow(24.0)
	_seen = view.intersects(Rect2(9040, 50, 230, 920))
	if not _rich and not _seen and her == OFF and main.flag(FLAG): _leave()
	_people(dt)
	step(dt)
	_rustle(dt)
	if _seen or her != OFF or not _air.is_empty(): _grain(dt)
	_pigeons(dt)
	if _rich: _gawk(dt)
	visible = _seen
	if not _seen: return
	for n: Node2D in [_ground, _mach, _wall, _back, _bag, _front]: n.queue_redraw()

func step(dt: float) -> void:
	at += dt
	var was := rise
	var dry := full
	match state:
		RIDE:
			if plug and at > float(r.plug):
				plug = false
				_pop = [knot() + _hole(), Vector2(-46.0, -70.0)]
				_say("塞子挤掉")
			open = move_toward(open, 0.0 if shut() or plug else 1.0, dt / float(r.reach))
			var want := (float(r.v0) + (float(r.v1) - float(r.v0)) * pow(1.0 - full, float(r.bend))) * open * (1.0 if her == ON else float(r.alone))
			v = move_toward(v, want, (float(r.go) if want > v else float(r.stop)) * dt)
			rise += v * dt
			full = minf(full, left(rise))
			if rise >= span:
				rise = span
				bv += v * float(r.bump)
				xv += 9.0
				_jolt(1.3)
				v = 0.0
				_to(TOP)
				if her == ON and not main.flag(FLAG):
					main.open_up(FLAG)
					main.people.law.let_see(Vector2(-90.0, 0.0), 1.2, 0.6)      # 头一回到顶：让一眼旁边的房顶
				_say("短木撞上滑轮")
		TOP:
			open = move_toward(open, 1.0, dt / float(r.reach))
			full = maxf(full - 0.22 * dt, 0.0)
			if her in [OFF, HOP_OFF] and at > float(r.wait):
				_to(SWAP)
				_say("钩竿")
		SWAP:
			if at >= float(r.hook) + float(r["in"]) + float(r.turn) + float(r.out) + float(r.hang):
				_to(FALL)
				full = 1.0
				plug = true
				open = 0.0
				_jolt(1.0)
				bv += 40.0
				_say("满的挂上了")
		FALL:
			var all := float(r.fall)
			var a := float(r.fall_ramp)
			var u := clampf(at, 0.0, all)
			var most := span / (all - a)
			rise = span - most * (u * u / (2.0 * a) if u < a else u - a / 2.0 if u < all - a else (all - a) - (all - u) * (all - u) / (2.0 * a))
			v = -most * minf(minf(u / a, 1.0), (all - u) / a)
			if at >= all:
				rise = 0.0
				v = 0.0
				_to(WAIT)
				bv += 46.0
				_jolt(0.7)
				_pop = []
				_say("回到河床")
	flow = clampf((dry - full) / dt / 0.30, 0.0, 1.0) if state == RIDE else 0.5 * open if state == TOP and full > 0.0 else 0.0
	# 绳子的弹、荡
	load_k = move_toward(load_k, weight(), dt * 2.2)
	var s := _spring(b, bv, float(r.sink) * (load_k - 0.62) * (0.35 + 0.65 * (knot().y - 104.0) / 800.0), float(r.freq) * (1.5 - 0.5 * load_k), float(r.damp), dt)
	b = s.x
	bv = s.y
	var low := float(r.ground) - 47.0 - (float(r.low) - rise)      # 坐在河床上就不再往下
	if b > low:
		b = low
		bv = minf(bv * -0.15, 0.0)
	var w := sqrt(float(r.g) / maxf(knot().y - float(r.pulley[1]), 50.0))
	var wind := float(r.wind) * (0.3 * sin(clock * 0.9) + 1.2 * WIND.gust(WIND.now, position.x + knot().x) * WIND.still)      # 和布、草、沙同一阵风，往右推
	xv += (-(x - wind) * w * w - 2.0 * float(r.sway_damp) * w * xv) * dt
	x = clampf(x + xv * dt, -float(r.most), float(r.most))
	# 架子、土坯兜、压绳的土坯
	s = _spring(tip, tipv, float(r.tip) * load_k, 4.5, 0.18, dt)
	tip = s.x
	tipv = s.y
	s = _spring(net, netv, -2.2 * (load_k - 0.62) - (rise - was) / dt * 0.004, 1.7, 0.14, dt)
	net = s.x
	netv = s.y
	s = _spring(nx, nxv, -0.010 * v, 0.8, 0.10, dt)
	nx = s.x
	nxv = s.y
	for i in 3:
		var h := hop[i]
		if h != Vector2.ZERO:
			h.y -= float(r.hop_g) * dt
			h.x += h.y * dt
		if h.x <= 0.0: h = Vector2(0.0, -h.y * 0.3 if h.y < -14.0 else 0.0)
		hop[i] = h
	# 她：身子慢半拍
	s = _spring(lean, leanv, 0.0, float(r.lag), float(r.lag_damp), dt)
	lean = clampf(s.x, -float(r.lean_most), float(r.lean_most))
	leanv = s.y - xv * dt * 7.0
	s = _spring(dip, dipv, 0.0, 2.6, 0.26, dt)
	dip = clampf(s.x, -3.0, 5.0)
	dipv = s.y + (bv * 5.0 + (v - _pv) / dt * 0.10) * dt
	_pv = v
	_reach = move_toward(_reach, 1.0 if shut() and her == ON else 0.0, dt / float(r.reach))

func _to(s: int) -> void:
	state = s
	at = 0.0

# ================================================================ 她
func _people(dt: float) -> void:
	_pass = maxf(_pass - dt, 0.0)
	if her != OFF:
		if not player.carried or player.carry_fn != Callable(self, "_hold"): _drop()      # 半路被别的事接走了
		else: _ride(dt)
		return
	var d := player.position - position - knot()
	var last := _was
	_was = d.y
	_brush(d)
	if main.busy or player.carried or player.locked or player.frozen or player.stun > 0.0 or _pass > 0.0: return
	if state == WAIT and player.state == "ground" and absf(d.x) < 90.0 and d.y > 30.0 and d.y < 64.0:
		if not _ridden and at > 2.4:                     # 头一次：袋子自己往上提一下又坐回去
			at = 0.0
			bv -= 120.0
			_jolt(0.6)
		if absf(d.x) <= REACH and player.tapped("jump"):
			_from = player.position
			_u = 0.0
			player.velocity = Vector2.ZERO
			_take(HOP_ON)
	elif state in [WAIT, RIDE] and player.state == "air" and player.velocity.y > 0.0 and absf(d.x) < 14.0 and last <= 0.0 and d.y > 0.0 and d.y < 40.0:
		var speed := player.velocity                     # 从高处正好落在袋口上
		_take(ON)
		_sit(speed)

## 没骑，只是走过去蹭着了：袋子荡开，慢慢荡回来，洞口掉几粒。不升
func _brush(d: Vector2) -> void:
	var was := _by
	_by = signf(d.x) if d.y > -8.0 and d.y < 64.0 and state in [WAIT, RIDE, FALL] else 0.0
	if was == 0.0 or _by == 0.0 or was == _by or absf(player.velocity.x) < 20.0: return
	xv += player.velocity.x * 0.055
	bv += 7.0
	_jolt(0.3)
	if _seen: main.people.law.sfx("lift_mat")

func _take(how: int) -> void:
	her = how
	hold = false
	_idle = 0.0
	_dab = 0.0
	player.facing = 1
	player.carried = true
	player.carry_fn = _hold
	player.z_index = int(area.chen_z) + 2

func _sit(speed: Vector2) -> void:
	her = ON
	_ridden = true
	if state == WAIT: _to(RIDE)
	bv += speed.y * float(r.land)
	xv += speed.x * 0.30
	_jolt(0.8)
	main.people.law.ride = self
	_say("骑上")

func _ride(dt: float) -> void:
	match her:
		HOP_ON:
			_u = minf(_u + dt / 0.32, 1.0)
			if _u >= 1.0: _sit(Vector2(66.0, 110.0))
		HOP_OFF:
			_u = minf(_u + dt / 0.42, 1.0)
			if _u >= 1.0:
				_free(position + Vector2(look.roof[0], float(look.roof[1]) - 1.0))
		ON:
			hold = player.held("interact")
			_try(dt)
			if state == TOP and (player.tapped("jump") or at > 0.35 and player.axis() < 0):
				_from = position + knot() + Vector2(-SIDE, FOOT)
				_u = 0.0
				her = HOP_OFF
				hold = false
				_dab = 0.0
				player.facing = -1
				_unride()
				_kick(-118.0)
			elif player.tapped("jump"):
				var dir := float(player.axis())
				let_go()
				player.velocity = Vector2(dir * RUN, -JUMP_V)
				_kick(dir * RUN)
			elif player.tapped("hide") or player.tapped("down"): let_go()

## 没人告诉她能捂：触手自己去够一下
func _try(dt: float) -> void:
	if hold: _held = true
	if _held or state != RIDE:
		_dab = 0.0
		return
	if _dab > 0.0:
		_dab = maxf(_dab - dt, 0.0)
		if _dab == 0.0: dipv -= 16.0                     # 蹭着了，一缩
		return
	_idle += dt
	if _dabs >= DABS or _idle < DAB_AT or plug: return
	_idle = 0.0
	_dabs += 1
	_dab = DAB

## 哪儿都能松手：自己松的、被飞碟提走。脚下总有一层接着：街面、茶馆顶、木廊、河床
func let_go() -> void:
	if her == OFF: return
	var to := position + knot() + Vector2(-SIDE, FOOT)
	if her != ON: to = player.position
	_free(to)
	player.wait_key = "down"                             # 按着 ↓ 松的手：落地以后不接着往下穿
	_kick(0.0)

## 人走了：袋子往上弹一下，被蹬得往反方向荡
func _kick(vx: float) -> void:
	if state == TOP: at = 0.0
	bv -= 60.0
	xv -= vx * 0.22
	_jolt(0.5)

func _free(to: Vector2) -> void:
	_drop()
	player.place(to)
	player.buffer_t = 0.0
	player.coyote_t = 0.0                                # 不然半空还能再跳一下

## 只放人，不管她去哪
func _drop() -> void:
	her = OFF
	hold = false
	_dab = 0.0
	_pass = 0.35
	_was = 999.0
	_unride()
	player.z_index = int(area.chen_z)
	if is_instance_valid(player.look): player.look.visible = true
	if player.carry_fn == Callable(self, "_hold"):
		player.carried = false
		player.carry_fn = Callable()

func _unride() -> void:
	var law: Node = main.people.law
	if is_instance_valid(law) and law.ride == self: law.ride = null

## 外形自己会骑
func _poses() -> bool: return is_instance_valid(player.look) and player.look.has_method("on_sack")

## player 每帧叫：站在哪、放哪一格
func _hold() -> void:
	if her == ON:
		player.position = position + knot().round()
		if _poses(): player.look.on_sack(full, shut(), -v)
		else:
			player.look.visible = false
			if player.look.has_method("_play"): player.look._play("jump_fall", 0)      # 藏着也照样走，露出来那一下是正在往下掉的样子
		return
	var to := position + (knot() + Vector2(-SIDE, FOOT) if her == HOP_ON else Vector2(look.roof[0], look.roof[1]))
	player.position = _from.lerp(to, _u) - Vector2(0, (20.0 if her == HOP_ON else 26.0) * 4.0 * _u * (1.0 - _u))
	player.look.visible = true
	if player.look.has_method("_play"): player.look._play("jump_rise" if _u < 0.5 else "jump_fall", 0)

# ================================================================ 粮和鸽子
func _bag_i() -> int:
	if plug or state == SWAP and at > float(r.hook) + float(r["in"]) + float(r.turn) / 2.0: return 25
	return clampi(roundi(full * 24.0), 0, 24)

func _hole() -> Vector2:
	var h: Array = cells["袋"][_bag_i()].hole
	return Vector2(h[0], h[1])

## 一粒粮现在在哪：离开洞口时带着袋子的速度，越落越快，快到一秒 460 就不再快
func _drop_of(q: Array) -> Vector2:
	var u: float = clock - float(q[0])
	var v0: float = q[3]
	var c := (460.0 - v0) / 980.0
	var y: float = float(q[2]) + (v0 * u + 490.0 * u * u if u < c else v0 * c + 490.0 * c * c + 460.0 * (u - c))
	return Vector2(float(q[1]) + float(q[5]) * minf(u, 0.5), y)

func _grain(dt: float) -> void:
	if flow > 0.02:
		var h := knot() + _hole()
		_air.append([clock, h.x, h.y + 1.0, -v * 0.55, flow, xv * 0.4])
	while not _air.is_empty():                           # 最早漏的在最前面，也最先落地
		var p := _drop_of(_air[0])
		if p.y < road(p.x) + 1.0: break
		pile = minf(pile + float(_air[0][4]) * dt * 0.30, 1.0)
		_fell += 1
		if _fell % 5 == 0 and _splash.size() < SPLASH: _splash.append([p - Vector2(0, 5), Vector2(rng.randf_range(-38, 38), rng.randf_range(-70, -25))])
		_air.pop_front()
	var keep := []
	for q: Array in _splash:
		var sp: Vector2 = q[1]
		sp.y += 600.0 * dt
		var p: Vector2 = q[0] + sp * dt
		if p.y < road(p.x) + 2.0: keep.append([p, sp])
	_splash = keep
	if _pop.is_empty(): return
	var pv: Vector2 = _pop[1]
	pv.y += 980.0 * dt
	var pp: Vector2 = _pop[0] + pv * dt
	if pp.y > road(pp.x) + 1.0:
		pp.y = road(pp.x) + 1.0
		pv = Vector2.ZERO
	_pop = [pp, pv]

## 骑到过顶以后一直留着的
func _leave() -> void:
	_rich = true
	pile = maxf(pile, RICH)
	for q: Array in [[9141.0, 0.3, false], [9240.0, 0.9, true]]: _birds.append({"x": q[0], "ph": q[1], "flip": q[2], "out": -1.0, "back": -1.0})
	for q: Array in [[LOFT.x - 20.0, 0.5, false], [LOFT.x + 17.0, 0.2, true]]: _birds.append({"x": q[0], "ph": q[1], "flip": q[2], "out": -1.0, "back": -1.0, "y": LOFT.y})

## 她走近就飞；袋子落稳、她走开了再飞回来，慢慢把粮吃掉
func _pigeons(dt: float) -> void:
	var f := player.position - position
	var eat := 0
	for q: Dictionary in _birds:
		var d := absf(f.x - float(q.x))
		var on_bed := absf(f.y - float(q.get("y", road(f.x)))) < 60.0      # 和它在一层
		if float(q.out) < 0.0:
			if on_bed and d < 62.0: q.out = clock + float(q.ph) * 0.18
			elif not q.has("y"): eat += 1
		elif float(q.back) < 0.0:
			if clock > float(q.out) + 2.6 and (state == WAIT or q.has("y")) and not (on_bed and d < 130.0): q.back = clock + 0.35 + float(q.ph)
		elif clock > float(q.back) + 1.6:
			q.out = -1.0
			q.back = -1.0
	if state == WAIT: pile = maxf(pile - eat * 0.007 * dt, RICH if _rich else 0.04)

func _gawk(dt: float) -> void:
	var who: Node2D = null
	for n in main.residents: if is_instance_valid(n) and n.spec.has("gawk"): who = n
	if who == null:
		_crumbs = []
		_gawk_t = -1.0
		return
	var head: Vector2 = who.position - position - Vector2(0, GAWK_Y)
	var up: Array = _birds.filter(func(q: Dictionary) -> bool: return q.has("y"))
	if _gawk_t >= 0.0:
		_gawk_t += dt
		var on := str(who.led.get("anim", ""))
		if on == "bow" and _gawk_t > 2.6: who.lead("unbow", who.facing)
		elif on == "unbow" and _gawk_t > 2.8:
			who.led = {}
			who._next(who.IDLE)
			_gawk_t = -1.0
			_gawk_in = rng.randf_range(8.0, 13.0)
		elif on != "bow" and on != "unbow": _gawk_t = -1.0          # 别处又叫他做别的了
	elif up.any(func(q: Dictionary) -> bool: return float(q.out) >= 0.0 and clock > float(q.out) and clock < float(q.out) + 0.3): _look_up(who)
	elif _crumbs.is_empty() and who.led.is_empty():
		_gawk_in -= dt
		if _gawk_in <= 0.0 and up.all(func(q: Dictionary) -> bool: return float(q.out) < 0.0):
			_gawk_in = 9.0
			for i in 5: _crumbs.append([Vector2(head.x + rng.randf_range(-5, 5), LOFT.y + 3.0), Vector2(rng.randf_range(-3, 3), 0.0), clock + 0.09 * i, false])
	var keep := []
	for q: Array in _crumbs:
		if clock < float(q[2]):
			keep.append(q)
			continue
		var sp: Vector2 = q[1]
		sp.y = minf(sp.y + 980.0 * dt, 460.0)
		var p: Vector2 = q[0] + sp * dt
		if not q[3] and p.y >= head.y:
			q[3] = true
			sp = Vector2(rng.randf_range(-34, 34), rng.randf_range(-80, -45))
			if _gawk_t < 0.0 and who.led.is_empty(): _look_up(who)
		q[0] = p
		q[1] = sp
		if p.y < head.y + GAWK_Y: keep.append(q)
	_crumbs = keep

func _look_up(who: Node2D) -> void:
	_gawk_t = 0.0
	who.lead("bow", who.facing)

# ================================================================ 画
func _cell(d: Node2D, k: String, i: int, px := 0.0, py := 0.0, alpha := 1.0) -> void:
	var c: Dictionary = cells[k][i]
	var q := Rect2(c.r[0], c.r[1], c.r[2], c.r[3])
	if q.size.x > 0.0: d.draw_texture_rect_region(tex, Rect2(Vector2(px + float(c.o[0]), py + float(c.o[1])), q.size), q, Color(1, 1, 1, alpha))

static func _c(q: Array) -> Color: return Color8(int(q[0]), int(q[1]), int(q[2]))

## 钩竿：{i 第几格, at 袋子挂在哪, wide 挤成几成宽}
func _pole() -> Dictionary:
	var n := int(look.way)
	var on := knot().round()
	if state == FALL and at < 0.28: return {"i": 1 + roundi((1.0 - smoothstep(0.0, 0.28, at)) * (n - 1)), "at": on, "wide": 1.0}
	if state != SWAP: return {"i": 0, "at": on, "wide": 1.0}
	var a := float(r.hook)
	var c := a + float(r["in"])
	var d := c + float(r.turn)
	var e := d + float(r.out)
	if at < a: return {"i": 1 + roundi(smoothstep(0.0, a, at) * (n - 1)), "at": on, "wide": 1.0}
	if at >= e: return {"i": n, "at": on, "wide": 1.0}
	var i := 2 * n
	var wide := 0.4
	if at < c:
		var u := pow(smoothstep(0.0, c - a, at - a), 1.2)
		i = 1 + n + roundi(u * (n - 1))
		wide = 1.0 - 0.45 * smoothstep(0.55, 0.95, u)
	elif at >= d:
		var u := smoothstep(0.0, e - d, at - d)
		i = 1 + n + roundi((1.0 - u) * (n - 1))
		wide = 0.5 + 0.5 * smoothstep(0.12, 0.5, u) + 0.08 * sin(smoothstep(0.4, 1.0, u) * PI)
	var t: Array = cells["竿"][i].tip
	return {"i": i, "at": Vector2(roundf(t[0]), roundf(float(t[1]) + 4.0)), "wide": wide}

func _draw_mach() -> void:
	var down := clampi(roundi(tip), -1, 3)
	var want := float(r.slack) * (1.0 - tight())
	var si := 0
	for i in 4: if absf(float(look.slacks[i]) - want) < absf(float(look.slacks[si]) - want): si = i
	_cell(_mach, "后绳", (down + 1) * 4 + si)
	_cell(_mach, "架", down + 1)
	var wx := float(look.wheel[0])
	var wy := float(look.wheel[1])
	var far := clampf((float(look.low) - knot().y) / (float(look.low) - float(look.top)), 0.0, 1.0)      # 绕了几圈绳
	var turn := fposmod(rise / float(look.wheel[2]), PI / 3.0) / (PI / 3.0)
	_cell(_mach, "轮", roundi(far * 3.0) * 8 + int(turn * 8.0) % 8)
	_cell(_mach, "腿", 0)
	_net(_mach, false)
	for i in 3: _cell(_mach, "坯", i, 0.0, -roundf(hop[i].x))

func _draw_wall() -> void:
	_cell(_wall, "竿", int(_pole().i))
	_net(_wall, true)

## 土坯绳和兜：房顶以上的跟着机器，房顶以下的在墙外头
func _net(d: Node2D, below: bool) -> void:
	var wx := float(look.wheel[0])
	var wy := float(look.wheel[1])
	var qx := wx + float(look.net)
	var qy := roundf(181.0 + (float(look.low) - float(r.low) + rise) / float(r.ratio) + net)
	var off := roundi(nx)
	var n := absi(off) + 1
	for k in 2:                                          # 土坯绳：两格宽，一亮一暗，歪了就一格一格错开
		var col := _c(look.rope_dark if k == 1 else look.rope_lit)
		for j in n:
			var y0 := wy + k + floorf((qy - wy) * j / n)
			var y1 := wy + k + floorf((qy - wy) * (j + 1) / n)
			var a := maxf(y0, ROOF) if below else y0
			var z := y1 if below else minf(y1, ROOF)
			if z > a: d.draw_rect(Rect2(qx + k + j * signi(off), a, 1.0, z - a), col)
	if below: _cell(d, "兜", 0, qx + off, qy)

func _draw_ground() -> void:
	_cell(_ground, "影", 0, roundf(knot().x), 0.0, clampf(1.0 - rise / 160.0, 0.0, 1.0))
	_cell(_ground, "粮堆", clampi(roundi((pile - 0.04) / 0.96 * 9.0), 0, 9))
	if _rich: _cell(_ground, "粮堆", 3, LOFT.x - float(look.heap), LOFT.y - 959.0)
	for q: Dictionary in _birds: _bird(q)
	if not _pop.is_empty() and (_pop[1] as Vector2) == Vector2.ZERO:
		var p: Vector2 = _pop[0]
		_cell(_ground, "布塞", 0, roundf(p.x), roundf(p.y))

func _bird(q: Dictionary) -> void:
	var ph := float(q.ph)
	var px := float(q.x)
	var py := float(q.get("y", road(px) + 3.0))
	var flip: bool = q.flip
	var n := int((clock + ph) * 10.0)
	var f := 0
	var fly := -1.0                                      # 飞出去几成，-1 = 在地上
	if float(q.back) >= 0.0:
		var u := (clock - float(q.back)) / 1.6
		if u < 1.0: fly = 1.0 - u if u > 0.0 else 2.0
	elif float(q.out) >= 0.0 and clock > float(q.out): fly = (clock - float(q.out)) / 2.2
	if fly >= 1.0: return
	if fly >= 0.0:
		var k := 4 if fly < 0.34 else 8 if fly < 0.62 else 12 if fly < 0.86 else 16
		f = k + n % (4 if k < 16 else 2)
		px -= (300.0 + 60.0 * ph) * fly * (0.45 + 0.55 * fly)
		py -= (150.0 + 40.0 * ph) * pow(fly, 0.8)
		flip = float(q.back) < 0.0
	else:
		var u := fmod(clock * 0.8 + ph, 1.7)
		f = 2 + int(u * 10.0) % 2 if u < 1.0 else (n / 4) % 2
	var c: Dictionary = cells["鸽"][(roundi(ph * 3.0) % 3) * 18 + f]
	var src := Rect2(c.r[0], c.r[1], c.r[2], c.r[3])
	var ox := float(c.o[0])
	if flip:                                             # 左右翻着画：宽写成负的
		ox = 1.0 - ox - src.size.x
		_ground.draw_texture_rect_region(tex, Rect2(roundf(px) + ox, roundf(py) + float(c.o[1]), -src.size.x, src.size.y), src)
	else: _ground.draw_texture_rect_region(tex, Rect2(roundf(px) + ox, roundf(py) + float(c.o[1]), src.size.x, src.size.y), src)

## 现成的那套姿势：触手跟着袋子的胖瘦走，13 档
func _grip() -> int: return clampi(roundi(full * 12.0), 0, 12)
func _down() -> float: return roundf(dip * 0.6)
func _slid() -> float: return roundf(float(r.slide) * (1.0 - full) * (1.0 - full)) + _down()

func _draw_back() -> void:
	if her != ON or _poses(): return
	var k := knot().round()
	_cell(_back, "腿后", _grip(), k.x, k.y + _down())

func _draw_bag() -> void:
	var p := _pole()
	var to: Vector2 = p.at
	var wide: float = p.wide
	var c: Dictionary = cells["袋"][_bag_i()]
	var src := Rect2(c.r[0], c.r[1], c.r[2], c.r[3])
	var dst := Rect2(to.x + float(c.o[0]) * wide, to.y + float(c.o[1]), src.size.x * wide, src.size.y)
	if wide < 0.62:                                      # 在门洞里头：只露洞口里的那块
		var win := Rect2(look.window[0], float(look.window[2]) - 2.0, float(look.window[1]) - float(look.window[0]) + 1.0, float(look.window[3]) - float(look.window[2]) + 3.0)
		var cut := dst.intersection(win)
		src = Rect2(src.position + Vector2((cut.position.x - dst.position.x) / wide, cut.position.y - dst.position.y).round(), Vector2(cut.size.x / wide, cut.size.y).round())
		dst = cut
	dst = Rect2(dst.position.round(), dst.size.round())
	if dst.size.x > 0.0 and dst.size.y > 0.0: _bag.draw_texture_rect_region(tex, dst, src, Color(1, 1, 1, _wall.modulate.a if wide < 1.0 else 1.0))      # 还在门洞里的那袋跟着墙淡
	_draw_grain()
	for q: Array in _splash:
		var at_: Vector2 = q[0]
		_bag.draw_rect(Rect2(at_.round(), Vector2.ONE), _c(look.rice[5]))
	for q: Array in _crumbs:
		if clock >= float(q[2]): _bag.draw_rect(Rect2((q[0] as Vector2).round(), Vector2(1, 1 if q[3] else 2)), _c(look.rice[5]))
	if not _pop.is_empty() and (_pop[1] as Vector2) != Vector2.ZERO:
		var pp: Vector2 = _pop[0]
		_cell(_bag, "布塞", 0, roundf(pp.x), roundf(pp.y))
	if her != ON or _poses(): _draw_rope(_bag)

func _draw_front() -> void:
	if her != ON or _poses(): return
	var k := knot().round()
	_cell(_front, "身", (clampi(roundi(lean), -5, 5) + 5) * 6 + int(clock / 0.2) % 6, k.x, k.y + _slid())
	_cell(_front, "腿前", _grip() * 4 + roundi(_reach * 3.0), k.x, k.y + _down())
	_draw_rope(_front)
	_cell(_front, "抱", 0, k.x, k.y + _slid())

## 从滑轮到绳结：荡开就斜着，一段一段错开；绳上的纹跟着往上走。绑死在绳上的短木到顶时顶住滑轮
func _draw_rope(d: Node2D) -> void:
	var sw := state == SWAP
	var k := knot()
	var y0 := 104.0 + clampi(roundi(tip), -1, 3)
	var y1 := float(r.top) - 6.0 if sw else roundf(k.y) - 3.0
	var ex := float(r.rope) if sw else k.x
	var hum := 0.9 * tight() * sin(clock * 46.0) * clampf(absf(bv) / 30.0, 0.0, 1.0)
	var long := maxf(y1 - y0, 1.0)
	var col := func(y: float) -> float:
		var u := (y - y0) / long
		return roundf(lerpf(float(r.rope), ex, u) + hum * sin(u * PI)) - 1.0
	var c: Array = cells["绳"][0].r
	var top: float = main.cam_pos.y - position.y
	var a := maxf(y0, floorf(top))
	var z := minf(y1, ceilf(top + main.VIEW.y))
	while a <= z:
		var cx: float = col.call(a)
		var e := a
		while e + 1.0 <= z and float(col.call(e + 1.0)) == cx: e += 1.0
		d.draw_texture_rect_region(tex, Rect2(cx, a, 3.0, e - a + 1.0), Rect2(float(c[0]), float(c[1]) + posmod(floori(a + rise), 6), 3.0, e - a + 1.0))
		a = e + 1.0
	var ky := roundf(maxf(y1 - 57.0, y0 + 8.0))
	_cell(d, "短木", 0, float(col.call(ky)) + 1.0, ky)
	if sw: _cell(d, "绳钩", 0, float(r.rope), roundf(y1))

## 连着漏的画成一条不断的细流；捂住了，断的那头跟着落下去。离洞越远越细。一样的几行并成一块画
func _draw_grain() -> void:
	if _air.size() < 2: return
	var top: float = main.cam_pos.y - position.y
	var end: float = top + main.VIEW.y
	var rice: Array[Color] = []
	for q: Array in look.rice: rice.append(_c(q))
	var last := Vector2.INF
	var last_t := 0.0
	var run := Vector3i(0, 0, -1)                        # 正在攒的一块：左边 x、几格宽、亮几档
	var from := 0
	var next := 0
	for i in range(_air.size() - 1, -1, -1):
		var q: Array = _air[i]
		var p := _drop_of(q)
		p.x += 0.8 * sin(p.y * 0.035)
		if last != Vector2.INF and last_t - float(q[0]) < 0.028 and p.y >= top and last.y <= end:
			var y0 := maxi(roundi(last.y), floori(top))
			for y in range(y0, mini(roundi(p.y), ceili(end)) + 1):
				if run.z >= 0 and y < next: continue
				var u := clampf((y - last.y) / maxf(p.y - last.y, 0.01), 0.0, 1.0)
				var w := lerpf(1.0, 3.0, clampf(float(q[4]), 0.0, 1.0)) * lerpf(1.0, 0.55, clampf((y - float(q[2])) / 300.0, 0.0, 1.0))
				var now := Vector3i(roundi(lerpf(last.x, p.x, u) - w / 2.0), maxi(roundi(w), 1), roundi(sin(y * 0.045 - clock * 9.0) * 2.0) + 2)
				if now != run or y != next:
					_flow(run, from, next, rice)
					run = now
					from = y
				next = y + 1
		last = p
		last_t = float(q[0])
	_flow(run, from, next, rice)

func _flow(run: Vector3i, from: int, to: int, rice: Array[Color]) -> void:
	if run.z < 0: return
	for c in run.y:
		var lit := (0.62 if run.y < 2 else 0.40 + 0.24 * c) + 0.035 * (run.z - 2)
		_bag.draw_rect(Rect2(run.x + c, from, 1, to - from), rice[int(clampf(lit, 0.0, 0.97) * 8.0)])
