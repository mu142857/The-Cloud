extends RefCounted
## 主角（穿大衣的章鱼）怎么动：六条触手每一帧现算，各自找落脚的地方。只算数，不碰节点，不画图；画在 look_hero.gd 和几个 hero_*.gdshader 里。
## 照 ../云/scripts/hero.gd 搬的，数和样板 ../云/art/sand_town/主角/_design/ 里的 hero_sim.py、climb_sim.py、hide_sim.py 一样，要改先在那边出动图看。
## 人在哪、走多快归 player.gd，这里只管样子：身子贴着地面起伏，触手扒住了就一格不滑。
## 坐标都是世界坐标；ground 是脚下画出来的地面（第一行实的在哪，没有地是 INF），从 ground_x 那一列开始。
## flat = 摊平了钻窄洞：身子压低、触手平铺着往前伸（1 = 全平）。planks() 给吊桥用：扒着的触手跟着各自那块板上下。
## 每帧叫一样：walk 走和站 / crouch 蓄力、蹲着 / fly 在空中 / climb 爬梯子 / curl 缩成一团 / hang 被吸着、被提着；落地那一帧先叫 land。

enum { GRIP, REACH, GROPE }          # 扒着 / 伸过去 / 够不着，悬着
const N := 12                        # 一条触手几个节点
const M := 26                        # 爬梯子的时候要绕圈，多几个
const P := 28                        # 交给着色器几个点，和 hero_legs.gdshader 里一样
const FOOT := Vector2(92, 100)       # 脚底在 184×150 的画布里
const STRETCH := 45.0                # 根到尖儿最多拉这么长
const REACH_MAX := 47.0
const OFF := 13.0                    # 爬梯子时身子离梯子正中多远
const CATCH := {5: [-16.0, -3.0], 3: [3.0, 16.0]}      # 搭横档的两条，各在脚底上下哪一段；过了头就换一档
const ROOTS := [-8.0, 0.0, 8.0, -6.0, 2.0, 9.0]
const KNEE := [Vector2(-15, 10), Vector2(-4, 6), Vector2(19, 10), Vector2(-10, 7), Vector2(5, 6), Vector2(17, 9)]      # 蹲着的时候六条的膝弯在离脚心哪儿
const ROPE_AT := [-30.0, 0.0, 26.0, -14.0, 0.0, 15.0]      # 走绳子：前后各两条抓在离身子多远，中间两条（1、4）垂着
const WRAP := [[[-4, -5], [-15, -4], [-19, -9], [-15, -14], [-11, -11]], [[2, -6], [8, -9], [4, -11], [-2, -9], [-5, -7]], [[4, -5], [15, -4], [19, -8], [16, -13], [12, -11]],
	[[-3, -4], [9, -3], [16, -5], [8, -10], [-5, -10], [-9, -7]], [[0, -4], [-10, -3], [-16, -5], [-9, -7], [2, -5], [6, -3]], [[3, -3], [8, -2], [13, -3], [12, -7], [8, -6]]]      # 缩起来时每条盘在哪

class Leg:
	var i := 0
	var root := Vector2.ZERO         # 根在大衣底下哪里，朝右时
	var far := false                 # 远处那排，暗一档，先画
	var phase := 0.0
	var st := 0
	var t := 1.0
	var dur := 0.3
	var tip := Vector2.ZERO
	var from := Vector2.ZERO
	var goal := Vector2.ZERO
	var nodes := PackedVector2Array()
	var shown := PackedVector2Array()      # 弯得不够的时候改过的那一份，空的就画 nodes
	var bent := 0.0                  # 上回往哪边弯
	var back := PackedByteArray()    # 爬梯子：这个节点绕到后面去了没有
	var old := PackedVector2Array()
	var anchor := INF                # 爬梯子：搭在哪一档
	var next := INF
	var hold := 0.0                  # 踩在绳子上：尖儿绕上去几成
	var free := false                # 走绳子：不抓，垂在绳子底下找平衡

class Hand:
	var near := false
	var at := Vector2.ZERO
	var from := Vector2.ZERO
	var goal := Vector2.ZERO
	var t := 1.0
	var hold := false
	var rung := INF

var ground := PackedFloat32Array()
var ground_x := 0
var pos := Vector2.ZERO              # 脚底：最后一行空的
var px := 0.0
var py := 0.0
var facing := 1
var face := 1.0                      # 触手的根转到哪边了：-1～1。转身时比大衣慢半拍，从这边挪到那边，不一格跳过去
var vel := 0.0
var mode := "ground"                 # ground / air / climb / curl / hang
var legs: Array[Leg] = []
var hands: Array[Hand] = []
var landed: Array[Vector2] = []      # 这一帧刚落地的触手尖
var grab := Vector2.INF               # 近处那条不踩地，伸去搭着这儿（推门）
var narrow := 1.0                    # 触手收多拢：挤门洞的时候小于 1
var askew := false                   # 站久了换个撑法：触手往身子底下收，一条一条来
const ASKEW := [10, -11, 0, 0, 0, -10]
var squat := 0.0                      # 蹲着捡东西蹲到几成：触手往两边折开，膝弯鼓在大衣外头，落点不动
var aft := 0.0                       # 触手往身后多踩几格：推东西
var low := 0.0                       # 屋顶矮，多坐低几格
var flat := 0.0                      # 摊平几成
var press := false                   # grab 是推门：伸得快，弯着腰也抬得起来
var sneak := false                   # grab 是贴着地摸过去的，不是推门
var tuck := 0.0                      # 下摆往上缩了几格，触手的根跟着：被抓着往上，挤门洞往下（负的）
var hung := 0.0                      # 被抓了多久
var rungs := PackedFloat32Array()    # 梯子每一档在哪、正中在哪
var lx := 0.0
var half := 5.2                      # 立杆离正中多远
var clock := 0.0
var idle := 0.0
var walked := 0.0
var bob := 0.0
var sit := 0.0
var hat := 0.0
var hat_x := 0.0
var hem_x := 0.0
var wind := 0.0                      # 她身上的风，往右为正，1 = 一阵大的。look_hero 每帧给，屋里是 0
var lean := 0.0
var puff := 0.0
var breath := 0.0
var look_up := 0.0
var push := Vector2.ZERO
var cord := Vector2.ZERO             # 从哪到哪是一根绳子（世界坐标）：这一段的 ground 就是绳子上沿，尖儿绕着它抓。ZERO = 没踩着绳子
var brace := 0.0                     # 绳子在晃：蹲低、绕紧几成
var tilt := 0.0                      # 走绳子往哪边歪，-1～1，胳膊和垂着的两条跟着找
var over := false                    # 刚翻上来：还挂在边沿下面的先别切掉
var curl_k := 0.0
var curl_tip := 0.0                  # 缩着的时候触手尖那一小卷还留几成
var curl_e := 0.0                    # 缩到几成（会弹一下）
var curl_gy := 0.0                   # 缩到底时往下挪几格，脚才贴地

var _adv := Vector2.ZERO
var _incl := 0.0
var _off := 0.0
var _off_x := 0.0
var _base := 0.0
var _gap := 0.0
var _held := false                   # 近处那条上一帧还伸在外头
var _next_feel := 1.2
var _air_t := 0.0
var _bob_v := 0.0
var _sit_v := 0.0
var _low := 0.0
var _hat_v := 0.0
var _hatx_v := 0.0
var _hem_v := 0.0
var _kick := 1.0
var _was_v := 0.0
var _was_y := INF
var _vy_g := 0.0
var _rng := RandomNumberGenerator.new()

func _init() -> void:
	_rng.seed = 7
	for i in 6:
		var l := Leg.new()
		l.i = i
		l.root = Vector2(ROOTS[i], -18.0)
		l.far = i < 3
		l.phase = i * 1.7
		legs.append(l)

# ---------------------------------------------------------------- 地面
func floor_at(x: float) -> float:
	var i := floori(x) - ground_x
	return ground[i] if i >= 0 and i < ground.size() else INF

## 从 y0 往下 reach 以内踩得到的地方；没有是 INF
func drop(x: float, y0: float, reach: float) -> float:
	var g := floor_at(x)
	if g == INF or g - 1.0 > y0 + reach: return INF
	return maxf(g - 1.0, y0 - 41.0)

## 插进地里了就抬出来，最多抬 most 格
func lifted(p: Vector2, most: float) -> Vector2:
	var g := floor_at(p.x)
	if g == INF or p.y < g: return p
	return Vector2(p.x, p.y - minf(most, floorf(p.y - g) + 1.0))

## 离开绳子：跳起来、被抓走、上梯子
func off_rope() -> void:
	cord = Vector2.ZERO
	brace = 0.0
	for l in legs: l.free = false

## 从坐着站起来：先蹲着，自己弹直
func rise() -> void:
	sit = 3.0
	_sit_v = 0.0
	bob = 1.0

func roped(x: float) -> bool:
	return x > cord.x and x < cord.y

func root_of(l: Leg) -> Vector2:
	return Vector2(pos.x + l.root.x * face * (1.0 + 0.6 * flat - 0.05 * maxf(tuck, 0.0)), pos.y + lerpf(l.root.y, -7.0, flat) - tuck)

func shape(l: Leg) -> PackedVector2Array:
	return l.shown if l.shown.size() > 0 else l.nodes

## 踩着的板自己在动：扒着的触手跟着它
func planks() -> void:
	for l in legs:
		if l.st != GRIP or grab != Vector2.INF and l.i == 5: continue
		var g := floor_at(l.tip.x)
		if g != INF and absf(g - 1.0 - l.tip.y) < 9.0: l.tip.y = g - 1.0

func _place() -> void:
	px = roundf(pos.x)
	py = roundf(pos.y)

## 传送、一开始：站在 at，触手就地扒好
func put(at: Vector2) -> void:
	mode = "ground"
	face = facing
	tuck = 0.0
	_off_x = 0.0
	_off = 0.0
	vel = 0.0
	puff = 0.0
	pos = at
	var g := drop(at.x, at.y - 40.0, 90.0)
	if g != INF: pos.y = g
	_base = pos.y
	_was_y = INF
	over = false
	for l in legs:
		var x := pos.x + l.root.x * facing * 2.3
		g = drop(x, pos.y - 30.0, 80.0)
		l.st = GRIP
		l.tip = Vector2(x, g if g != INF else pos.y)
		l.from = l.tip
		l.goal = l.tip
		l.nodes.resize(N)
		l.nodes.fill(l.tip)
		l.shown = PackedVector2Array()
		l.bent = 0.0
	_adv = Vector2.ZERO
	for k in 30: for l in legs: _bend(l, 0.05)
	_place()

## 整个人连触手一起挪（绕圈换到另一头）
func shift(d: Vector2) -> void:
	pos += d
	_base += d.y
	if _was_y != INF: _was_y += d.y
	for l in legs:
		l.tip += d
		l.from += d
		l.goal += d
		for a in l.nodes.size(): l.nodes[a] += d
		for a in l.shown.size(): l.shown[a] += d
		for a in l.old.size(): l.old[a] += d
	_place()

# ---------------------------------------------------------------- 走、站
## at = 该站在哪（脚底，最后一行空的），v = 现在横着多快，dir = 按着哪边
func walk(dt: float, at: Vector2, v: float, dir: int, fast: bool) -> void:
	clock += dt
	idle = 0.0 if dir != 0 or squat > 0.0 else idle + dt      # 蹲着不挪脚
	vel = v
	walked += absf(v) * dt
	var want := clampf(_incl * -10.0 * (1.0 if absf(vel) > 20.0 else 0.4) + vel * 0.008, -6.0, 6.0)      # 上坡往前压、下坡往后坐
	lean += (want - lean) * (1.0 - exp(-dt * 6.0))
	if brace > 0.0: _sit_v += 5.9 * brace * 190.0 * dt
	_sway(dt)
	_move(dt, at)
	_balance(dt)
	_pick(dir, fast)
	_after(dt)

func _move(dt: float, at: Vector2) -> void:
	var was := pos
	face = move_toward(face, facing, dt * 12.0)
	_off_x *= exp(-dt * 14.0)
	pos.x = at.x + _off_x
	_height(dt, at.y)
	_adv = pos - was
	_place()

## 身子多高：脚下左右 14 像素这一段地的平均。踩过瓦沿、台阶这种一下子的高低，用弹簧磨平
func _height(dt: float, y: float) -> void:
	var sum := 0.0
	var n := 0
	for j in 8:
		var g := drop(pos.x - 14.0 + j * 4.0, y - 30.0, 60.0)
		if g != INF:
			sum += g
			n += 1
	var base := sum / n if n > 0 else y
	var k := _off + _base + _incl * vel * dt - base
	var a := drop(pos.x + 14.0, y - 30.0, 60.0)
	var b := drop(pos.x - 14.0, y - 30.0, 60.0)
	if a != INF and b != INF: _incl += (clampf((a - b) / 28.0, -1.2, 1.2) - _incl) * (1.0 - exp(-dt * 12.0))
	_off = clampf(k, -40.0, 40.0) * exp(-dt * 13.0)
	_base = base
	pos.y = base + _off - 3.0 * minf(1.0, absf(_incl) * 1.6)      # 坡上高的那一边会顶到下摆，抬一点让腿露出来

func _spread(l: Leg, wide: float) -> float:
	return l.root.x * facing * wide * narrow

## 站着的时候这条该搭在哪。斜的地方往高的那边收，低的那边就不会伸出一条长腿
func _stand(l: Leg) -> float:
	if roped(pos.x): return pos.x + float(ROPE_AT[l.i]) * facing * (1.0 - 0.15 * brace) - clampf(_incl, -0.8, 0.8) * 5.0
	return _one_up(pos.x - aft * facing + (float(ASKEW[l.i]) * facing if askew else 0.0) + _spread(l, 2.3) - clampf(_incl, -0.8, 0.8) * 13.0)

## 站在台阶上往高处搭，最多搭高一级；再高就收回来，本来伸得远的还在外头
func _one_up(x: float) -> float:
	var way := signf(x - pos.x)
	var last := floor_at(pos.x)
	var ups := 0
	for k in range(1, int(absf(x - pos.x)) + 1):
		var g := floor_at(pos.x + k * way)
		if g == INF or last == INF: break
		if last - g >= 4.0: ups += 1
		if ups > 1: return pos.x + maxf(k - 1.0 - clampf(29.0 - absf(x - pos.x), 0.0, 19.0) * 0.3, 0.0) * way
		last = g
	return x

## 走绳子：中间两条松开垂下去。下了绳子再踩回地上
func _balance(dt: float) -> void:
	var on := roped(pos.x)
	var want := sin(clock * 1.7) * 0.55 + sin(clock * 0.9 + 1.0) * 0.35 + vel * 0.0022 * facing if on else 0.0
	tilt += (clampf(want + brace * sin(clock * 9.0) * 0.5, -1.0, 1.0) - tilt) * (1.0 - exp(-dt * 7.0))
	for i: int in [1, 4]:
		var l := legs[i]
		if l.free and not on: _swing(l, _stand(l), 0.2)
		l.free = on

func _reach_at(l: Leg, wide: float, on: bool) -> float:
	return float(ROPE_AT[l.i]) * facing if on else _spread(l, wide) - aft * facing

## 一条接一条地换：被身子落在后头的先抬。同一刻最多三条（快走四条）离地
func _pick(dir: int, fast: bool) -> void:
	var v := absf(vel)
	var f := signf(vel) if v > 12.0 else float(dir)
	var on := roped(pos.x)
	var limit := (1 if v < 90.0 else 2) if on else 4 if fast else 3      # 绳子上一次松一条；走快了一前一后各松一条，前两条、后两条都不同时松
	var go := v > 12.0 or dir != 0
	var wide := 1.35 + 0.75 * flat                           # 摊平了：步子更长，往两头铺
	var dur := clampf((17.0 if on else 25.0) / maxf(v, 1.0), 0.1 if on else 0.11, 0.26) if go else 0.24
	var busy := 0
	var worst: Leg = null
	var worst_k := 0.0
	_gap -= 1.0 / 60.0
	for l in legs:
		if l.free: continue
		if l.st != GRIP:
			busy += 1
			continue
		if on and legs[(l.i + 3) % 6].st != GRIP: continue
		var k := (pos.x + _reach_at(l, wide, on) - l.tip.x) * f - (9.0 if on else 13.0) if go else absf(_stand(l) - l.tip.x) - 9.0 * narrow
		if not go and not on and k <= 0.0 and _one_up(l.tip.x) != l.tip.x: k = 4.0      # 停下来的时候搭在高两级上了：收回来
		if k > worst_k:
			worst_k = k
			worst = l
	if worst != null and (busy < limit and _gap <= 0.0 or worst_k > 9.0 and busy < limit + 1):
		_swing(worst, pos.x + vel * dur + _reach_at(worst, wide, on) + f * (13.0 if on else 16.0 + 3.0 * flat) if go else _stand(worst), dur)
		_gap = dur * 0.36 if go else 0.07
	elif not go and busy == 0 and idle > _next_feel:      # 站着也不老实，隔一会儿挪一条
		_next_feel = idle + _rng.randf_range(0.7, 1.7)
		var l: Leg = legs[_rng.randi_range(0, 5)]
		if not l.free: _swing(l, _one_up(_stand(l) + _rng.randf_range(-5.0, 5.0) * (0.5 if on else 1.0)), 0.42)

func _swing(l: Leg, x: float, dur: float) -> void:
	var g := INF
	var x0 := x
	var r := root_of(l)
	if cord != Vector2.ZERO: r += Vector2(1.0, _incl) * vel * dur                  # 绳子陡：够不够得着，按落地那一刻身子在哪算
	for k in 12:                                             # 前头没有地（台子边上）就往回收，扒在边上
		g = drop(x, pos.y - 34.0, 74.0)
		if g != INF and Vector2(x, g).distance_to(r) < STRETCH: break
		g = INF
		x += 3.0 * signf(pos.x - x0)
	l.from = l.tip
	l.t = 0.0
	l.dur = dur
	if g == INF:
		l.st = GROPE
		l.goal = root_of(l) + Vector2(12.0 * signf(x0 - pos.x), 16.0)
		return
	l.st = REACH
	l.goal = Vector2(x, g)

func _after(dt: float) -> void:
	landed.clear()
	for l in legs:
		var was := l.st
		_move_tip(l, dt)
		if was == REACH and l.st == GRIP: landed.append(l.tip)
	_cloth(dt, landed.size())
	if grab != Vector2.INF:
		legs[5].st = GROPE
		legs[5].tip = legs[5].tip.lerp(grab, 1.0 - exp(-dt * (36.0 if press else 20.0)))
	elif _held:
		var foot := Vector2(_stand(legs[5]), floor_at(_stand(legs[5])))
		if legs[5].tip.distance_to(foot) < 6.0:              # 已经送回原处了，直接踩实，不再抬一下
			legs[5].tip = foot
			legs[5].st = GRIP
			var old := legs[5].shown
			if old.size() == N: legs[5].nodes = old.duplicate()      # 从看得见的那条接着弯
		else: _swing(legs[5], foot.x, 0.24)                  # 收回来，踩回地上
	_held = grab != Vector2.INF
	for l in legs:
		l.hold = move_toward(l.hold, 1.0 if roped(l.tip.x) and l.st == GRIP and (grab == Vector2.INF or l.i != 5) else 0.0, dt / (0.14 if l.st == GRIP else 0.07))
		_bend(l, dt)

func _move_tip(l: Leg, dt: float) -> void:
	if l.free:                                               # 垂着：身子往这边歪，它往那边甩，晚一点到
		l.st = GROPE
		var s := (1.0 if l.i == 4 else -1.0) * facing
		var at := root_of(l) + Vector2(s * (3.0 + 2.0 * brace) - 3.0 * facing - tilt * facing * 9.0 - vel * 0.045 + sin(clock * 2.3 + l.phase) * 2.0, 36.0 - 7.0 * brace - absf(tilt) * 3.0 + s * facing * 2.0)
		l.tip = (l.tip + _adv * 0.85).lerp(at, 1.0 - exp(-dt * 7.0))
		return
	if l.st == GRIP or grab != Vector2.INF and l.i == 5: return
	l.t += dt / l.dur
	if l.st == GROPE:
		l.tip = l.tip.lerp(l.goal + _adv + Vector2(sin(l.t * 9.0 + l.phase) * 4.0, cos(l.t * 7.0 + l.phase) * 5.0), 1.0 - exp(-dt * 11.0))
		l.goal += _adv
		if l.t >= 1.0: _swing(l, _stand(l), 0.24)
		return
	var then := pos.x + vel * maxf(0.0, 1.0 - l.t) * l.dur      # 落地那一刻身子在哪。人停下来了，原来的落点太远，就近换一个
	if absf(l.goal.x - then) > 31.0 and l.t < 1.0:
		var x := then + 29.0 * signf(l.goal.x - then)
		var g := drop(x, pos.y - 34.0, 74.0)
		if g != INF: l.goal = Vector2(x, g)
	if l.t >= 1.0:
		l.tip = l.goal
		l.st = GRIP
		return
	var k := 1.0 - pow(1.0 - l.t, 1.7)
	l.tip = lifted(l.from.lerp(l.goal, k) - Vector2(0.0, sin(k * PI) * (8.0 + fmod(l.phase * 3.0, 4.0)) * (1.0 - 0.65 * flat) * (0.45 if aft > 0.0 else 1.0)), 14.0)
	var r := root_of(l)
	if l.tip.distance_to(r) > STRETCH: l.tip = r + (l.tip - r).normalized() * STRETCH

## 同一拍落地的触手一起承重，身子只压一次。下摆仍跟着每条触手动。
func _cloth(dt: float, n: int) -> void:
	if n > 0:
		_bob_v += 4.0
		_hat_v -= 2.0
	for k in n:
		_hem_v += _kick * 13.0
		_kick = -_kick
	bob -= _low
	_bob_v += (-bob * 210.0 - _bob_v * 15.0) * dt
	_low = 7.0 * smoothstep(0.0, 1.0, brace)                 # 绳子在晃：整个身子往绳子上坐
	bob = clampf(bob + _bob_v * dt, -1.0, 2.0) + _low
	var rest := -vel * 0.016 + sin(clock * 1.3) * 0.7 + clampf(_incl * vel * 0.05, 0.0, 4.2) * facing + wind * 1.6
	_hem_v += ((rest - hem_x) * 95.0 - _hem_v * lerpf(3.2, 8.0, clampf(absf(vel) / 40.0, 0.0, 1.0))) * dt      # 停下来以后多荡两下才停
	hem_x = clampf(hem_x + _hem_v * dt, -4.0, 4.0)
	var want := Vector2.ZERO
	for l in legs:
		var q := l.tip.x - root_of(l).x
		var k := clampf((absf(q) - 12.0) / 26.0, 0.0, 1.0) * (0.5 if l.far else 1.0)
		if q >= 0.0: want.y = maxf(want.y, k)
		else: want.x = maxf(want.x, k)
	push = push.lerp(want, 1.0 - exp(-dt * 9.0))

## 帽子和下摆慢半拍；站着喘气；坡上坐低
func _sway(dt: float) -> void:
	var acc := (vel - _was_v) / dt
	_was_v = vel
	_hatx_v += (-acc * 0.16 - hat_x * 150.0 - _hatx_v * 11.0) * dt
	hat_x = clampf(hat_x + _hatx_v * dt, -2.0, 2.0)
	var vy := clampf((pos.y - _was_y) / dt, -200.0, 200.0) if _was_y != INF else 0.0
	_was_y = pos.y
	_hat_v -= clampf((vy - _vy_g) * 0.55, -40.0, 40.0)
	_vy_g += (vy - _vy_g) * (1.0 - exp(-dt * 9.0))
	var calm := clampf(1.0 - absf(vel) / 40.0, 0.0, 1.0)
	var down := clampf(_incl * signf(vel) * 3.0, 0.0, 1.0) * (1.0 - calm)
	var rest := calm * (0.55 + 0.75 * sin(clock * 2.4) + minf(4.0, absf(_incl) * 11.0)) + down * 2.0
	_sit_v += maxf(rest, low) * 190.0 * dt
	_springs(dt)

func _springs(dt: float) -> void:
	_sit_v += (-sit * 190.0 - _sit_v * 17.0) * dt
	sit = clampf(sit + _sit_v * dt, -1.5, 7.0)
	_hat_v += (-hat * 260.0 - _hat_v * 15.0) * dt
	hat = clampf(hat + _hat_v * dt, -2.4, 1.4)

## 触手的弯：根朝下，尖从上面搭下来，中间跟着走慢半拍；碰到地就趴在地上；永远是弯的
func _bend(l: Leg, dt: float) -> void:
	var r := root_of(l) + Vector2(0.0, bob)
	var v := l.tip - r
	var loose := clampf(1.0 - v.length() / REACH_MAX, 0.0, 1.0)
	var side := 1.0 if (v.x if absf(v.x) > 3.0 else l.root.x * facing + 0.1) >= 0.0 else -1.0
	var c1 := r + Vector2(v.x * 0.3 + side * loose * 9.0, 7.0 + loose * 3.0)
	var c2 := l.tip + Vector2(-v.x * 0.2 + side * loose * 4.0, -9.0 - loose * 3.0)
	if l.st == REACH and mode == "ground":                   # 先往外拱出去，再从上往下搭
		c1 = r + Vector2(v.x * 0.55 + side * 6.0, 7.0)
		c2 = l.tip + Vector2(side * 3.0, (-13.0 - loose * 3.0) * (1.0 - 0.7 * flat))
	var sly := sneak and l.i == 5 and grab != Vector2.INF
	if sly:                                                  # 先坠到地上，贴着地过去，再从底下抬头
		c1 = r + Vector2(side * 1.0, 21.0)
		c2 = Vector2(l.tip.x - side * 9.0, maxf(l.tip.y + 3.0, pos.y - 1.0))
	var fold := squat if mode == "ground" and not (l.i == 5 and grab != Vector2.INF) else 0.0
	var k := 1.0 - exp(-dt * (26.0 if l.st == GRIP else 24.0))
	var c := _touch(r, l.tip) if l.st == GRIP else Vector2.INF
	var ps := PackedVector2Array()
	ps.resize(N)
	for i in N:
		var u := i / (N - 1.0)
		if c == Vector2.INF: ps[i] = r.bezier_interpolate(c1, c2, l.tip, u)
		elif u < 0.5:                                        # 坠下来的半截，膝盖那里往外鼓
			var h := c.y - r.y
			var o := clampf((h - 13.0) * 0.55, 1.0, 8.0)
			ps[i] = r.bezier_interpolate(r + Vector2(side * o * 1.3, h * 0.2), c + Vector2(side * o, -h * 0.45), c, u * 2.0)
		else:                                                # 躺在地上的半截，顺着地面
			var x := lerpf(c.x, l.tip.x, u * 2.0 - 1.0)
			var g := drop(x, minf(c.y, l.tip.y) - 9.0, 30.0)
			ps[i] = Vector2(x, (g if g != INF else l.tip.y) - rad(u) + 1.2)
	if fold > 0.0:                                           # 先往外上方拱出去，到膝弯再折下来，尖儿朝外趴着
		var out: Vector2 = KNEE[l.i]
		var knee := Vector2(pos.x + out.x * facing, pos.y - out.y)
		var toe := l.tip + Vector2(0.0, -1.0)
		for i in N:
			var u := i / (N - 1.0)
			var side_ := signf(out.x) * facing
			var p := r.bezier_interpolate(r.lerp(knee, 0.4) + Vector2(0, -5), knee + Vector2(-side_ * 4.0, -5.0), knee, u / 0.5) if u < 0.5 else knee.bezier_interpolate(knee + Vector2(side_ * 4.0, 5.0), Vector2(lerpf(knee.x, toe.x, 0.1), toe.y), toe, (u - 0.5) * 2.0)
			ps[i] = ps[i].lerp(p, fold)
	var d := v.length()
	if d > 16.0 and mode == "ground" and not sly and fold <= 0.0:                        # 量它离直线弯出多少，不够就补上
		var up := Vector2(-v.y, v.x) / d
		if up.y >= 0.0: up = -up
		var had := _bow(ps, r, up)
		var short := 0.19 * d - absf(had)
		if short > 0.0:
			var way := signf(had) if absf(had) > 1.5 else 1.0
			for i in N: ps[i] += up * way * short * pow(maxf(sin(i / (N - 1.0) * PI), 0.0), 1.3) * clampf((d - 16.0) / 6.0, 0.0, 1.0)
	if l.nodes.size() != N: l.nodes = thin_out(l.nodes, N)
	for i in N:
		var u := i / (N - 1.0)
		var p := ps[i]
		if l.st != GRIP: p.x += sin(clock * 7.0 + l.phase + u * 5.0) * 2.4 * sin(u * PI)
		if aft > 0.0: p.y = maxf(p.y, r.y + minf(u * 24.0, 9.0))      # 推东西：后头的拖着地换步，不甩到大衣上头去
		if not l.free: p = lifted(p, 8.0)
		if fold <= 0.0 and p.y < r.y + 7.0 and l.tip.y > r.y + 13.0: p.x = clampf(p.x, pos.x - 9.0 - 14.0 * flat, pos.x + 9.0 + 14.0 * flat)      # 还在大衣里的那一截只能从下摆底下出来
		l.nodes[i] = (l.nodes[i] + _adv * (1.0 - u)).lerp(p, k)
	l.nodes[0] = r
	l.nodes[N - 1] = l.tip - Vector2(0.0, 0.4)
	l.shown = PackedVector2Array()
	v = l.nodes[N - 1] - r
	d = v.length()
	if d <= 20.0 or sly or fold > 0.0: return
	var q := Vector2(-v.y, v.x) / d                          # 弯从一边翻到另一边的那一瞬，中间也不许有一帧是直的
	var bow := _bow(l.nodes, r, q)
	if absf(bow) > 0.1 * d: l.bent = signf(bow)
	elif l.bent == 0.0: l.bent = 1.0 if q.y < 0.0 else -1.0
	var lack := 0.12 * d - bow * l.bent
	if lack <= 0.0: return
	l.shown = l.nodes.duplicate()
	for i in N:
		l.shown[i] += q * l.bent * lack * sin(i / (N - 1.0) * PI)
		if aft > 0.0: l.shown[i].y = maxf(l.shown[i].y, r.y + minf(i * 2.2, 9.0))

static func _bow(ps: PackedVector2Array, r: Vector2, q: Vector2) -> float:
	var best := 0.0
	for p in ps:
		var b := (p - r).dot(q)
		if absf(b) > absf(best): best = b
	return best

## 这条触手从哪里开始挨着地。太陡、中间是空的、就在脚底下，返回 INF：只有尖儿扒住
func _touch(r: Vector2, tip: Vector2) -> Vector2:
	if roped(tip.x): return Vector2.INF                              # 绳子上没地方躺
	if absf(tip.x - r.x) < 7.0: return Vector2.INF
	var x := lerpf(r.x, tip.x, 0.42)
	var g := drop(x, minf(r.y, tip.y) - 2.0, 60.0)
	if g == INF or absf(g - tip.y) > 13.0 + 0.75 * absf(tip.x - x) or g < r.y + 3.0: return Vector2.INF
	return Vector2(x, g - rad(0.5) + 1.2)

static func rad(u: float) -> float:
	return lerpf(4.3, 0.95, pow(u, 0.95)) + 0.5 * exp(-pow((u - 0.5) * 7.0, 2.0))

# ---------------------------------------------------------------- 跳
## 往下坐，触手还扒着。deep = 一直蹲着（在摊前），不然是起跳前那 0.1 秒
func crouch(dt: float, at: Vector2, v: float, deep := false) -> void:
	clock += dt
	vel = v
	_move(dt, at)
	if deep: _sit_v += (5.4 + 0.7 * sin(clock * 2.4)) * 190.0 * dt
	else: _sit_v += 2080.0 * dt
	_springs(dt)
	if deep: _pick(0, false)
	_after(dt)

## 空中：蹬出去收拢，往下掉的时候一条条往下找地
func fly(dt: float, at: Vector2, vy: float) -> void:
	if mode != "air":
		mode = "air"
		_air_t = 0.0
		if vy < 0.0:
			_sit_v = -46.0
			_hat_v = 34.0
	clock += dt
	_air_t += dt
	face = move_toward(face, facing, dt * 12.0)
	_off_x *= exp(-dt * 14.0)
	_off *= exp(-dt * 13.0)
	var to := at + Vector2(_off_x, _off)
	_adv = to - pos
	vel = _adv.x / dt
	pos = to
	_place()
	var f := float(facing)
	var down := clampf((vy + 90.0) / 220.0, 0.0, 1.0)
	puff = lerpf(puff, down, 1.0 - exp(-dt * 10.0))
	_hat_v += (-26.0 * down - hat * 60.0) * dt * 8.0
	_springs(dt)
	_cloth(dt, 0)
	lean += (clampf(vel * 0.012, -2.0, 2.0) * (1.0 - down) - lean) * (1.0 - exp(-dt * 9.0))
	landed.clear()
	for l in legs:
		var i := l.i
		var r := root_of(l)
		l.st = REACH
		if _air_t < 0.02 + 0.018 * i and l.tip.distance_to(r) < STRETCH: continue      # 一条一条离地，不是一起
		var up := Vector2(pos.x + l.root.x * f * 0.7 - vel * 0.07 - f * 2.0, pos.y + 7.0 + (i * 7 % 5) * 2.2 - vy * 0.012)      # 一把拖在身子底下
		var k := down
		if i in [2, 3, 5]:                                   # 三条不进那一把：甩开，尖儿卷着
			var out: Array = {2: [17.0, -3.0], 3: [-15.0, 1.0], 5: [13.0, 5.0]}[i]
			up = Vector2(pos.x + f * float(out[0]) - vel * 0.05, pos.y + float(out[1]) - vy * 0.006)
			k = down * down
		var x := pos.x + l.root.x * f * 2.5 * narrow + vel * 0.10
		var g := drop(x, r.y - 6.0, 80.0)
		var far := Vector2(x + sin(clock * 8.0 + l.phase) * 3.0, pos.y + 9.0 + (i % 3) * 3.0 + cos(clock * 7.0 + l.phase) * 2.0)
		if g != INF and Vector2(x, g).distance_to(r) < STRETCH - 4.0: far = Vector2(x, g)      # 够得着地的先伸过去
		l.tip = (l.tip + _adv * 0.8).lerp(up.lerp(far, k), 1.0 - exp(-dt * 13.0))
		l.tip = lifted(l.tip, 30.0)
		if l.tip.distance_to(r) > STRETCH: l.tip = r + (l.tip - r).normalized() * STRETCH
	for l in legs: _bend(l, dt)

func land(vy: float) -> void:
	mode = "ground"
	tuck = 0.0
	puff = 0.0
	_sit_v = minf(vy, 420.0) * 0.30
	_hat_v = -minf(vy, 420.0) * 0.11
	_off = 0.0
	_base = pos.y
	_was_y = INF
	var g0 := drop(pos.x, pos.y - 40.0, 90.0)
	if g0 != INF: _base = g0
	_off = clampf(pos.y - _base, -8.0, 8.0)
	for l in legs:
		var g := drop(l.tip.x, l.tip.y - 10.0, 40.0)
		l.from = l.tip
		if g != INF and absf(g - l.tip.y) < 3.0:
			l.tip.y = g
			l.st = GRIP
		else:
			l.goal = Vector2(l.tip.x, g if g != INF else _base)
			l.st = REACH
			l.t = 0.5
			l.dur = 0.10 + 0.02 * l.i
	_bob_v += 30.0
	_next_feel = 0.3
	idle = 0.0

# ---------------------------------------------------------------- 被抓住
## 触手乱蹬两下，然后全耷拉下来，跟着晃、慢半拍。up = 下摆往上缩几格。脚下有地就拖在地上
func hang(dt: float, at: Vector2, up: float) -> void:
	face = facing
	if mode != "hang":
		mode = "hang"
		hung = 0.0
		puff = 0.0
		tuck = 0.0
		for l in legs:
			l.nodes = thin_out(shape(l), N)
			l.shown = PackedVector2Array()
	clock += dt
	hung += dt
	tuck = move_toward(tuck, up, dt * 30.0)
	_adv = at - pos
	pos = at
	vel = _adv.x / dt if hung <= dt else lerpf(vel, _adv.x / dt, 1.0 - exp(-dt * 6.0))      # 拎着她的那只手一格一格地挪，磨匀了再用
	_place()
	bob = 0.0
	_low = 0.0
	sit = 0.0
	hat = 0.0
	lean = 0.0
	_hem_v += ((-clampf(vel * 0.03, -3.0, 3.0) + sin(clock * 3.1) * 1.2 - hem_x) * 95.0 - _hem_v * 6.0) * dt
	hem_x = clampf(hem_x + _hem_v * dt, -4.0, 4.0)
	landed.clear()
	for l in legs:
		var r := root_of(l)
		var side := signf(l.root.x * facing + 0.1)
		var long: float = [27.0, 32.0, 25.0, 29.0, 34.0, 26.0][l.i]
		var limp := smoothstep(0.75, 1.15, hung - 0.03 * l.i)
		# 蹬：先缩起来再踹出去，两下。几条差一点点先后
		var k := fposmod(hung / 0.4 - 0.09 * (l.i % 3), 1.0)
		var out := smoothstep(0.3, 0.55, k) * (1.0 - smoothstep(0.8, 1.0, k))
		var kick := r + Vector2(side * lerpf(3.0, 25.0 - l.i % 3 * 6.0, out), lerpf(11.0, 14.0 + l.i % 3 * 6.0, out))
		var knee := r + Vector2(side * lerpf(16.0, 6.0, out), lerpf(3.0, 11.0, out))
		var g := floor_at(r.x)
		var deep := maxf(g - r.y - 3.0, 4.0) if g != INF else INF      # 脚下有地：垂到地就往后拖着躺平
		var trail := (-signf(vel) if absf(vel) > 5.0 else side) * (0.75 + 0.25 * (l.i % 2))
		l.st = GROPE
		for j in N:
			var u := j / (N - 1.0)
			var a := r.bezier_interpolate(knee, knee.lerp(kick, 0.6) + Vector2(0.0, 5.0 * out), kick, u)
			var w := sin(clock * 2.3 + l.phase - u * 2.6) * 4.0 * u + side * 4.0 * sin(u * PI)
			var b := r + Vector2(w + l.root.x * facing * 0.35 * u, minf(long * u, deep))
			b.x += trail * (maxf(long * u - deep, 0.0) + (13.0 * u if deep < INF else 0.0))
			var p := lifted(a.lerp(b, limp), 40.0)
			var was := l.nodes[j] + _adv * (1.0 - 0.55 * u)
			l.nodes[j] = lifted(was.lerp(p, 1.0 - exp(-dt * lerpf(30.0, lerpf(24.0, 7.0, limp), u))), 40.0)
		l.nodes[0] = r
		for j in range(1, N):                                    # 一节一节别扯长
			var d := l.nodes[j] - l.nodes[j - 1]
			var most := long * 1.25 / (N - 1.0)
			if d.length() > most: l.nodes[j] = l.nodes[j - 1] + d.normalized() * most
		l.tip = l.nodes[N - 1]

# ---------------------------------------------------------------- 爬梯子
## at.x = 梯子正中，at.y = 脚底；身子挂在梯子的一边。rungs、lx 先放好
func climb(dt: float, at: Vector2) -> void:
	face = facing
	var f := float(facing)
	if mode != "climb":
		mode = "climb"
		look_up = 0.0
		puff = 0.0
		over = false
		_off = pos.y - at.y
		hands.clear()
		for i in 2:
			var h := Hand.new()
			h.near = i == 0
			h.at = pos + Vector2(f * (-6.0 if h.near else 15.0), -18.0)      # 从垂着的地方抬上去，不是一下子就在横档上
			h.from = h.at
			h.goal = h.at
			hands.append(h)
		for l in legs:
			l.old = thin_out(shape(l), M)
			l.nodes = l.old.duplicate()
			l.shown = PackedVector2Array()
			l.st = GROPE
			l.anchor = INF
			l.next = INF
			l.t = 1.0
	clock += dt
	_off *= exp(-dt * 16.0)
	var to := Vector2(lerpf(pos.x, lx - OFF * f, minf(0.2 * dt * 60.0, 1.0)), at.y + _off)
	_off_x = to.x - at.x
	_adv = to - pos
	pos = to
	vel = 0.0
	_place()
	_springs(dt)
	_cloth(dt, 0)
	var go := _adv.y / dt - _off * -16.0
	look_up += ((2.0 if go < 5.0 else 0.0) - look_up) * (1.0 - exp(-dt * 9.0))
	lean *= 1.0 - dt * 8.0
	breath = sin(clock * 2.4) * 0.8 if absf(go) < 5.0 else 0.0
	for h in hands: _grab(h, dt, go)
	_hook(dt, go)
	for l in legs: _wind(l, dt)

## 手：掉到下限（往下爬是顶到上限）就换到上头那档，另一只手一定抓着
func _grab(h: Hand, dt: float, go: float) -> void:
	var a := -26.0 if h.near else -36.0
	var b := -45.0 if h.near else -56.0
	var f := float(facing)
	if h.t < 1.0:
		h.t = minf(1.0, h.t + dt / 0.14)
		var k := h.t * h.t * (3.0 - 2.0 * h.t)
		var w := sin(k * PI)
		h.at = h.from.lerp(h.goal, k) + Vector2(f * w * 3.0, -w * 2.0)
		if h.t >= 1.0:
			h.at = h.goal
			h.hold = true
			_bob_v += 14.0
			_hat_v -= 4.0
		return
	var d := h.at.y - pos.y
	var o: Hand = hands[1 if h.near else 0]
	if h.hold and d <= a and d >= b: return
	if not (o.hold and o.t >= 1.0 or not h.hold): return
	var want := pos.y + (b + 2.0 if go < -5.0 else a - 2.0 if go > 5.0 else (a + b) / 2.0)
	var best := INF
	for r in rungs:
		if r == o.rung and r != rungs[0] or r - pos.y < b - 6.0 or r - pos.y > a + 4.0: continue
		if best == INF or absf(r - want) < absf(best - want): best = r
	if best == INF: return
	h.rung = best
	h.from = h.at
	h.goal = Vector2(lx + f * (-2.0 if h.near else 3.0), best)
	h.t = 0.0
	h.hold = false

## 触手：4 缠着近处那根立杆，3 和 5 轮流搭横档，另外三条松松垂着
func _hook(dt: float, go: float) -> void:
	legs[4].t = 1.0
	legs[4].anchor = minf(pos.y + 5.0, rungs[rungs.size() - 1] - 19.0) if rungs.size() > 0 else pos.y + 5.0
	var busy := 0
	var worst := -1
	var worst_k := 0.0
	for i: int in [3, 5]: if legs[i].t < 1.0: busy += 1
	for i: int in [3, 5]:
		var o := legs[i]
		if o.t < 1.0:
			o.t = minf(1.0, o.t + dt / 0.15)
			if o.t >= 1.0:
				o.anchor = o.next
				_bob_v += 8.0
				_hem_v += facing * 6.0
			continue
		var d := o.anchor - pos.y
		var k := 99.0 if o.anchor == INF else maxf(d - float(CATCH[i][1]), float(CATCH[i][0]) - d)
		if k > worst_k:
			worst_k = k
			worst = i
	if worst < 0 or rungs.size() == 0 or not (busy < 1 or worst_k > 6.0): return
	var l := legs[worst]
	var a := float(CATCH[worst][0])
	var b := float(CATCH[worst][1])
	var other := legs[8 - worst].next
	var want := pos.y + (a + 3.0 if go < -5.0 else b - 3.0 if go > 5.0 else (a + b) / 2.0)
	var best := rungs[0]
	for r in rungs: if absf(r - want) + (20.0 if r == other else 0.0) < absf(best - want) + (20.0 if best == other else 0.0): best = r
	l.old = l.nodes.duplicate()
	l.next = best
	l.t = 0.0

func _hang_at(l: Leg) -> PackedVector2Array:
	var f := float(facing)
	var i := float(l.i)
	var r := root_of(l) + Vector2(0.0, bob)
	var q := sin(clock * 2.1 + l.phase) * 3.0 + hem_x * 0.8
	var long: float = [17.0, 23.0, 15.0][l.i]
	return PackedVector2Array([r, r + Vector2(-f * (3.0 - i * 2.0) + q * 0.3, long * 0.3), r + Vector2(-f * (4.0 - i * 3.0) + q * 0.7, long * 0.62), r + Vector2(-f * (2.0 - i * 2.0) + q, long * 0.88),
		r + Vector2(f * (1.0 + i) + q, long), r + Vector2(f * (4.0 + i) + q, long - 3.0), r + Vector2(f * (3.4 + i) + q, long - 6.0)])

## 缠好、搭好的样子：[M 个点, 每个点绕到后面没有]。y = 缠在多高
func _wrapped(l: Leg, y: float) -> Array:
	var f := float(facing)
	var r := root_of(l) + Vector2(0.0, bob)
	var ps := PackedVector2Array([r])
	var z := PackedByteArray([0, 0])
	if l.i == 4:                                             # 圈是钉在杆子上的：身子往上走，触手顺着自己的圈一路旋上去
		var c := lx - f * half
		ps.append(r.lerp(Vector2(c, y), 0.5) + Vector2(0.0, 5.0))
		for j in 17:
			var yy := y + j * 1.05
			var p := yy * TAU / 10.6 + 4.0
			ps.append(Vector2(c + f * sin(p) * 4.3, yy))
			z.append(int(cos(p) < 0.0))
		while ps.size() > 8 and (ps[ps.size() - 1].x - c) * f < 1.0:      # 尖儿不许孤零零露在杆子另一边
			ps.remove_at(ps.size() - 1)
			z.remove_at(z.size() - 1)
	else:                                                    # 从上头搭过横档，绕到后面，尖儿从前面卷上来
		var d := lx + f * (2.2 if l.i == 5 else -1.8)
		ps.append(r.lerp(Vector2(d, y), 0.45) + Vector2(-f, 5.0 if y > r.y + 8.0 else 9.0))
		for e: Array in [[-5.0, -3.5], [-1.0, -3.2], [1.6, -0.4], [1.2, 3.4], [3.4, 4.6], [5.4, 1.4], [5.6, -2.6], [4.0, -5.4], [2.4, -5.0]]: ps.append(Vector2(d + f * float(e[0]), y + float(e[1])))
		z = PackedByteArray([0, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0])
	var out := PackedVector2Array()
	var back := PackedByteArray()
	var long := PackedFloat32Array([0.0])
	for j in range(1, ps.size()): long.append(long[j - 1] + ps[j].distance_to(ps[j - 1]))
	var k := 0
	for j in M:
		var q := long[long.size() - 1] * j / (M - 1.0)
		while k < ps.size() - 2 and long[k + 1] <= q: k += 1
		var t := clampf((q - long[k]) / maxf(long[k + 1] - long[k], 0.000001), 0.0, 1.0)
		out.append(ps[k].cubic_interpolate(ps[k + 1], ps[maxi(k - 1, 0)], ps[mini(k + 2, ps.size() - 1)], t))
		back.append(z[k] if t < 0.5 else z[k + 1])
	return [out, back]

func _wind(l: Leg, dt: float) -> void:
	l.back.resize(M)
	if l.i < 3:
		l.back.fill(0)
		var to := thin_out(_hang_at(l), M)
		var k := 1.0 - exp(-dt * 9.0)
		for j in M: l.nodes[j] = (l.nodes[j] + _adv * (1.0 - 0.35 * j / M)).lerp(to[j], k)
		l.nodes[0] = to[0]
	elif l.t >= 1.0 and l.anchor != INF:
		var w := _wrapped(l, l.anchor)
		l.nodes = w[0]
		l.back = w[1]
	elif l.next == INF:
		l.back.fill(0)
		for j in M: l.nodes[j] += _adv
	else:                                                    # 换档：先从尖儿松开，往外兜一下，再从根到尖儿一圈圈贴上去
		var w := _wrapped(l, l.next)
		var to: PackedVector2Array = w[0]
		var bow := sin(l.t * PI)
		for j in M:
			var u := j / (M - 1.0)
			l.nodes[j] = l.old[j].lerp(to[j], smoothstep(0.0, 1.0, clampf(l.t * 1.7 - u * 0.7, 0.0, 1.0))) + Vector2(facing * 1.5, -1.5) * bow * sin(u * PI)
		l.nodes[0] = root_of(l) + Vector2(0.0, bob)
		if l.t > 0.72: l.back = w[1]
		else: l.back.fill(0)
	l.tip = l.nodes[M - 1]

## 爬完了、松手了：身子从梯子边上挪正，触手一条条搭到地上
func let_go(up: bool) -> void:
	mode = "ground"
	over = up
	look_up = 0.0
	breath = 0.0
	_incl = 0.0
	_was_y = INF
	if up: _sit_v = 40.0
	var g0 := drop(pos.x, pos.y - 40.0, 90.0)
	_base = g0 if g0 != INF and absf(g0 - pos.y) < 14.0 else pos.y      # 半空里跳开的，地还在底下老远：别拿那块地当脚下，不然人一下子往上蹿十几格
	_off = pos.y - _base
	for l in legs:
		l.nodes = thin_out(shape(l), N)
		l.shown = PackedVector2Array()
		l.back = PackedByteArray()
		l.tip = l.nodes[N - 1]
		var x := pos.x + l.root.x * facing * 2.4
		var g := drop(x, pos.y - 40.0, 90.0)
		l.from = l.tip
		l.goal = Vector2(x, g if g != INF else _base)
		l.st = REACH
		l.t = 0.0
		l.dur = 0.16 + 0.03 * (l.i % 3)

# ---------------------------------------------------------------- 缩成一团
func curl_begin() -> void:
	mode = "curl"
	face = facing
	tuck = 0.0
	var g := floor_at(px)
	curl_gy = g - 1.0 - py if g != INF else 0.0
	for l in legs: l.old = thin_out(shape(l), N)
	puff = 0.0

## k = 0 站直 1 缩到底。lead = 触手比身子快多少；大于 2 就是变身：触手先收好，帽子最后才扣下来
func curl(k: float, lead := 1.45) -> void:
	curl_k = k
	curl_tip = 1.0 - smoothstep(0.05, 0.4, k) if lead > 2.0 else 0.0
	var e := -0.05 * sin(k / 0.14 * PI)
	if k >= 0.14:
		var q := (k - 0.14) / 0.86
		e = 1.0 - pow(1.0 - q, 3.0) * cos(q * 4.4)
	curl_e = clampf(e, 0.0, 1.0)
	var gy := roundf(curl_gy * curl_e)
	var on := roped(px)
	for l in legs:
		var w: Array = WRAP[l.i]
		var n := w.size()
		l.shown = PackedVector2Array()
		l.nodes.resize(N)
		for j in N:
			var u := j / (N - 1.0)
			var a := mini(int(u * (n - 1)), n - 2)
			var p := _pt(w, a).cubic_interpolate(_pt(w, a + 1), _pt(w, maxi(a - 1, 0)), _pt(w, mini(a + 2, n - 1)), u * (n - 1) - a)
			var t := smoothstep(0.0, 1.0, clampf(k * lead - 0.1 - (1.0 - u) * 0.3, 0.0, 1.0))
			if on and l.i not in [1, 4]:                       # 躲在绳子上：前后四条伸出去绕着绳子，剩下两条盘着身子
				var x := px + float(ROPE_AT[l.i]) * facing * 0.86
				var end := Vector2(x, floor_at(x) - 1.0) - Vector2(px, py + gy)
				p = Vector2(signf(end.x) * 4.0, -8.0).bezier_interpolate(Vector2(end.x * 0.55 if l.far else signf(end.x) * 15.0, -13.0), Vector2(end.x * 1.05 if l.far else signf(end.x) * 20.0, minf(end.y - 9.0, -5.0)), end, u)
				p.x *= facing
			l.nodes[j] = l.old[j].lerp(Vector2(px + p.x * facing, py + gy + p.y), t) - Vector2(0.0, sin(t * PI) * u * (2.0 if l.far else 3.5))
		l.tip = l.nodes[N - 1]
		l.hold = smoothstep(0.45, 1.0, k) if on and l.i not in [1, 4] else 0.0

## 坐在盆里、筐里：缩好以后近处两条搭到沿外头去。后面那条拖在水里，前面那条扒着沿。wide = 沿离正中多远，rim、water = 沿和水面比脚底高几格
func drape(wide: float, rim: float, water: float, k: float) -> void:
	for i: int in [3, 5]:
		var l := legs[i]
		var s := float(-facing if i == 3 else facing)
		var w := sin(clock * 2.2 + l.phase)
		var to := PackedVector2Array([Vector2(5, -6), Vector2(wide - 6.0, -rim - 1.0), Vector2(wide, -rim - 3.0), Vector2(wide + 3.5, -rim + 2.0)])
		if i == 3: to.append_array(PackedVector2Array([Vector2(wide + 5.0, -water), Vector2(wide + 10.0 + w, -water + 1.0), Vector2(wide + 15.0 + w * 2.0, -water + 0.5 * cos(clock * 3.1))]))
		else: to.append_array(PackedVector2Array([Vector2(wide + 4.5, -rim + 6.0), Vector2(wide + 7.0 + w * 0.6, -rim + 7.5), Vector2(wide + 8.5 + w, -rim + 4.0)]))
		to = thin_out(to, N)
		for j in N: l.nodes[j] = l.nodes[j].lerp(Vector2(px + to[j].x * s, py + to[j].y), k)
		l.tip = l.nodes[N - 1]

## 门洞最矮那一档：触手卷成三个圆卷坐在大衣底下，两边各露大半个。每帧 walk 以后叫，下一帧 walk 自己会还原
func rolls() -> void:
	for l in legs:
		var way := -1.0 if l.i % 3 == 0 else 1.0
		var c := Vector2(px + [-9.0, 0.0, 9.0][l.i % 3] * facing, pos.y - 4.0)
		l.shown = PackedVector2Array()
		for j in N:
			var u := j / (N - 1.0)
			var a := -PI * 0.5 + way * facing * TAU * 1.35 * u + 0.12 * sin(clock * 3.0 + l.phase)
			l.shown.append(c + Vector2(cos(a), sin(a)) * lerpf(3.4, 0.6, u))

static func _pt(w: Array, i: int) -> Vector2:
	return Vector2(float(w[i][0]), float(w[i][1]))

func curl_end() -> void:
	mode = "ground"
	_base = pos.y
	_off = 0.0
	_was_y = INF
	for l in legs:
		var g := drop(l.tip.x, l.tip.y - 20.0, 50.0)
		l.st = GRIP
		if g != INF: l.tip.y = g

# ---------------------------------------------------------------- 交给着色器的
static func thin_out(ps: PackedVector2Array, n: int) -> PackedVector2Array:
	var out := PackedVector2Array()
	for j in n:
		var q := j * (ps.size() - 1.0) / (n - 1.0)
		var a := mini(int(q), maxi(ps.size() - 2, 0))
		out.append(ps[a].lerp(ps[mini(a + 1, ps.size() - 1)], q - a))
	return out

## 尖儿绕着绳子抓住：从上头搭过来，绕到前面，兜过底下，从后面翻上来再压住自己。绕一圈多，绳子在晃就两圈，圈也收紧
func _coil(l: Leg, fine: PackedVector2Array, z: PackedByteArray) -> void:
	var e := fine[fine.size() - 1]
	var v := e - fine[0]
	var along := Vector2(1.0, clampf((drop(e.x + 8.0, e.y - 20.0, 60.0) - drop(e.x - 8.0, e.y - 20.0, 60.0)) / 16.0, -1.2, 1.2)).normalized()
	var up := Vector2(along.y, -along.x)
	var way := signf(v.x) if absf(v.x) > 3.0 else signf(l.root.x * facing + 0.1)
	var c := Vector2(e.x, e.y + 2.4) - up * 0.4
	var most := (1.3 + 0.75 * brace) * TAU * l.hold
	var n := ceili(most / 0.42)
	for j in range(1, n + 1):
		var a := most * j / n
		var depth := sin(a)                                    # 正的在绳子前面
		fine.append(c + up * cos(a) * 3.2 + along * way * a / TAU * lerpf(6.5, 4.6, brace) + Vector2(0.0, depth * 0.6))
		z.append(int(depth < 0.0))

## 一条触手画成 P 个点：x、y（画布里）、多粗、离根多长（绕到后面的写成负的，都加了 1）。返回总长
func tube(l: Leg, out: PackedVector4Array, thin: float) -> float:
	var o := FOOT - Vector2(px, py)
	var n := shape(l)
	var fine := PackedVector2Array()
	var z := PackedByteArray()
	if mode == "climb":
		fine = n
		z = l.back
	else:
		var last := n.size() - 1
		for i in last: for j in 4: fine.append(n[i].cubic_interpolate(n[i + 1], n[maxi(i - 1, 0)], n[mini(i + 2, last)], j / 4.0))
		var e := n[last]
		fine.append(e)
		if l.free and l.far and mode == "ground":            # 远处那条从绳子后头垂下去
			z.resize(fine.size())
			for k in fine.size(): z[k] = int(fine[k].y > floor_at(fine[k].x) - 1.0)
		if mode in ["ground", "curl"] and l.hold > 0.0:
			z.resize(fine.size())
			z.fill(0)
			_coil(l, fine, z)
		elif (mode != "curl" or curl_tip > 0.0) and (tuck > -7.0 or squat > 0.0) and not (l.free and l.far):                   # 尖儿：伸出去时卷着，搭到地再摊开；站着时一卷一松
			var v := e - n[0]
			var side := signf(v.x) if absf(v.x) > 2.0 else float(facing)
			var turn := sin(clock * 13.0 + l.phase) * 0.5
			if mode == "air" and l.i in [2, 3, 5]: turn = 0.75 - 0.5 * puff
			elif mode == "hang": turn = lerpf(0.55, 0.24 + 0.1 * sin(clock * 1.7 + l.phase), smoothstep(0.75, 1.15, hung))
			elif l.free: turn = 0.4 + 0.25 * sin(clock * 1.9 + l.phase)
			elif press and l.i == 5: turn = 0.7                       # 往上、往里弯，钩住门框
			elif l.st == GRIP: turn = 0.3 + 0.3 * sin(clock * 1.9 + l.phase * 2.0)
			elif l.st == REACH and mode == "ground": turn = 0.35 + 0.55 * (1.0 - clampf(l.t, 0.0, 1.0))
			var a := 0.0
			for k in 5:
				a += turn
				e += Vector2(cos(a) * side, -sin(a)) * (curl_tip if mode == "curl" else 1.0)
				fine.append(e)
	var fat := maxf(thin, 1.75 * l.hold if mode in ["ground", "curl"] else 0.0)      # 绕着绳子的那几圈粗一点，才看得出在使劲
	var long := 0.0
	for i in range(1, fine.size()): long += fine[i].distance_to(fine[i - 1])
	var at := 0
	var run := 0.0
	for j in P:                                              # 按长短均匀取点
		var want := long * j / (P - 1.0)
		while at < fine.size() - 2 and run + fine[at].distance_to(fine[at + 1]) < want:
			run += fine[at].distance_to(fine[at + 1])
			at += 1
		var t := clampf((want - run) / maxf(fine[at].distance_to(fine[at + 1]), 0.000001), 0.0, 1.0)
		var p := fine[at].lerp(fine[at + 1], t) + o
		if tuck < 0.0 and tuck > -7.0 and squat <= 0.0 and mode == "ground" and not (press and l.i == 5): p.y = maxf(p.y, minf(hem() - 1.0 + (rad(j / (P - 1.0)) + absf(p.x - FOOT.x) * 0.3 - 3.0) * smoothstep(7.0, 12.0, absf(p.x - FOOT.x)), 98.0) if absf(p.x - FOOT.x) > 7.0 else p.y)      # 侧身挤门洞：露在大衣外面的膝盖压到下摆底下，不然露在大衣外面的上沿是一刀切平的
		var behind := z.size() > 0 and z[at if t < 0.5 else at + 1] == 1
		out[l.i * P + j] = Vector4(p.x, p.y, maxf(rad(j / (P - 1.0)) * (0.62 if tuck <= -7.0 and mode == "ground" and squat <= 0.0 else 1.0) + (0.0 if l.i == 5 and grab != Vector2.INF else squat) * 1.1 * exp(-pow((j / (P - 1.0) - 0.42) * 5.0, 2.0)), fat if j < P - 2 else thin), -(want + 1.0) if behind else want + 1.0)
	return long

## 走路抬起来的触手从下摆底下绕出来：离大衣越近压得越低，不翻到大衣旁边去。翻过去的话中间那截画不出来，外头只剩一小团飘着
func under_hem(l: Leg, out: PackedVector4Array) -> void:
	var h := hem()
	var most := maxf(absf(out[l.i * P + P - 1].x - FOOT.x) + 1.0, 9.0) if l.st == REACH else INF      # 正在迈的那条：拐弯最多比尖儿往外多几格。尖儿在大衣底下，拐弯也收在底下，不然外头只看见拐弯，像个球
	for j in P:
		var p := out[l.i * P + j]
		if absf(p.w) < 7.0: continue
		var far := absf(p.x - FOOT.x) - most + 3.0
		if far > 0.0: p.x = FOOT.x + signf(p.x - FOOT.x) * (most - 3.0 * exp(-far / 3.0))
		var low := h - 1.0 + p.z - maxf(absf(p.x - FOOT.x) - 14.0, 0.0) * 0.8
		p.y = maxf(p.y, minf(low, floor_at(px - FOOT.x + roundf(p.x)) - py + FOOT.y - p.z + 1.0))
		out[l.i * P + j] = p

## 爬梯子的一只胳膊：13 个点（大衣那一格里的坐标，脚底在 38, 70），最后一个点后面跟着手在哪
func arm(h: Hand) -> PackedVector2Array:
	var hand := Vector2((h.at.x - px) * facing + 38.0, h.at.y - py + 70.0 - roundf(bob + breath))
	var a := Vector2(34, 39) if h.near else Vector2(46, 39)
	var w := hand + (Vector2(-2.5, 3.5) if h.near else Vector2(-0.5, 4.5))
	var l1 := 11.0 if h.near else 11.5
	var l2 := 12.5 if h.near else 14.0
	var side := 1.0 if h.near or w.x > a.x else -1.0
	var v := w - a
	var d := clampf(v.length(), 0.5, l1 + l2 - 1.5)
	var k := (l1 * l1 - l2 * l2 + d * d) / (2.0 * d)
	var u := v.normalized()
	var e := a + u * k + Vector2(-u.y, u.x) * sqrt(maxf(l1 * l1 - k * k, 0.0)) * side
	var out := PackedVector2Array()
	for i in 13: out.append(a.bezier_interpolate(a.lerp(e, 0.75), w.lerp(e, 0.75), w, i / 12.0))
	out.append(hand)
	return out

func hem() -> float:
	return FOOT.y - lerpf(13.0, 4.0, flat) + roundf(bob + (breath if mode == "climb" else 0.0) - tuck)
