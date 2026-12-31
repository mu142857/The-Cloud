extends "res://planets/scripts/oscar_mall/jobs/job.gd"
## 员工食堂打菜：左右抖勺，肉翻过勺边掉回锅里，剩一块算合格，全掉光经理更高兴。接口在 job.gd 开头。
## 图和角度由 tools/oscar_jobs/canteen_out.py 写。不开 Godot 试玩：tools/oscar_jobs/gdrun.py 直接跑这份脚本。
## 勺子里：每块肉一个圆，勺底一段椭圆弧，勺边一颗小圆头，肉会在上头卡一下。每秒算 240 次。坐标以勺口正中为原点。

const TICK := 1.0 / 240.0
const KEY := 24.0                     # 按键把勺子带出去几格
const KEY_FAST := 12.0                # 按键跟得多快
const HAND_FAST := 22.0               # 鼠标、手指跟得多快
const HAND_FAR := 36.0                # 鼠标、手指最多带出去几格
const HEAT := 0.7                     # 一直抖，最后比开头大几成
const WARM := 4.0                     # 抖几秒到最大
const CARRY := -70.0                  # 端去倒的时候往左挪几格
const POUR := -34.0                   # 歪几度
const BOWL := Vector2(80, 176)


class Meat:
	var x := 0.0
	var y := 0.0
	var vx := 0.0
	var vy := 0.0
	var r := 13.0
	var a := 0.0
	var w := 0.0
	var kind := 0
	var free := false                 # 掉出勺子了
	var gone := false                 # 进锅、进碗了


var num := {}
var rx := 60.0
var deep := 17.0
var grav := 820.0
var lip := 2.6
var wet := 0.17
var mouth := Vector2(226, 112)
var pot := Vector2(226, 196)
var pot_r := Vector2(128, 15)

var no := -1
var who := ""
var start := 0                        # 这一单舀起来几块
var kept := 0                         # 最后碗里几块
var bowl := 0
var mood := 0.0                       # 0 满心欢喜 … 4 心死
var look := 1
var face := 0                         # 经理：0 数着 1 皱眉 2 满意
var puff := 1.0                       # 经理腮帮塞了多少，0 到 8，四单一路鼓上去
var chew := 0.0
var point := 0.0
var shook := false
var quiet := 0.0
var told := -1
var dip := 110.0                      # 勺子沉在锅里多深
var aim := 0.0
var hot := 0.0
var still := 0.0

var meat: Array[Meat] = []
var x := 0.0
var v := 0.0
var tilt := 0.0
var tv := 0.0
var soup := 0.0
var sv := 0.0
var pour := 0.0
var into := 0
var beat := 0
var spare := 0.0
var splash: Array[Vector3] = []       # x, 过了几秒, 多大一块
var drops: Array[Vector4] = []        # x, y, vx, vy


func _name() -> String:
	return "canteen"


func _begin() -> void:
	num = info.num
	rx = num.rx
	deep = num.deep
	grav = num.grav
	lip = num.lip
	wet = num.wet
	mouth = Vector2(num.mouth[0], num.mouth[1])
	pot = Vector2(num.pot[0], num.pot[1])
	pot_r = Vector2(num.pot[2], num.pot[3])
	no = -1
	puff = 1.0
	shook = false
	_next()


# ---------------------------------------------------------------- 一单一单

func _next() -> void:
	no += 1
	if no >= rule.orders.size():
		_go_to("bye")
		return
	var order: Dictionary = rule.orders[no]
	who = order.who
	start = int(order.meat)
	kept = start
	bowl = 0
	quiet = 0.0
	told = -1
	mood = 0.0
	face = 0
	_fill(start)
	_go_to("come")


func _go() -> void:
	if mode == "shake":
		_go_to("pour")
		sfx("pouch", -20.0, 0.9)


## 手指点一下碗，也算端出去。
func _press() -> void:
	if mode == "shake" and _left() < start and Rect2(20, 160, 124, 46).has_point(ptr):
		_go()


func _tip() -> String:
	if mode != "shake":
		return ""
	var n := _left()
	if n <= 1:
		return words_of(rule.tip.serve)
	if n == start or quiet > 3.0:
		return words_of(rule.tip.shake)
	return ""


func _step(dt: float, axis: float, swing: float) -> void:
	var goal := 0.0
	if mode == "shake":
		goal = (axis * KEY if is_nan(swing) else clampf(swing, -HAND_FAR, HAND_FAR)) * (1.0 + HEAT * hot)
		shook = shook or absf(goal) > 12.0
	aim += (goal - aim) * (1.0 - exp(-dt * (KEY_FAST if is_nan(swing) else HAND_FAST)))
	_warm(v if mode == "shake" else 0.0, dt)
	var carry := 0.0
	match mode:
		"come":
			dip = 110.0 * (1.0 - smoothstep(0.35, 1.1, t))
			if _at(0.3, "rise"):
				sfx("lift_drip", -10.0, 0.9)
			if _at(0.55, "hello"):
				say("who", rule.who[who].hello, 2.4)
			if no == 0 and _at(0.9, "open"):
				say("boss", rule.boss.open, 2.6)
			if t > 1.1:
				dip = 0.0
				_go_to("shake")
		"shake":
			_watch(dt)
		"pour":
			carry = CARRY * smoothstep(0.0, 0.55, t)
			pour = POUR * smoothstep(0.4, 0.85, t)
			if _at(0.75, "soup"):
				sfx("lift_drip", -8.0, 1.2)
			if t > 1.5:                                  # 赖在勺里不走的，推一把
				for m in meat:
					if not m.free:
						m.vx -= 900.0 * dt
			if t > 2.6 or (t > 1.35 and into == start - _spilt()):
				kept = into + _left()
				_go_to("thank")
		"thank":
			carry = CARRY * (1.0 - smoothstep(0.1, 0.6, t))
			pour = POUR * (1.0 - smoothstep(0.0, 0.4, t))
			dip = 110.0 * smoothstep(0.5, 1.1, t)
			if _at(0.05, "pay"):
				earn(int(rule.pay[mini(kept, rule.pay.size() - 1)]))
			if _at(0.25, "line"):
				if kept > 1:
					say("boss", rule.boss.table, 2.0)
					face = 1
				else:
					say("who", rule.who[who].meat if kept == 1 else rule.who[who].soup, 2.3)
			if _at(1.0, "sink"):
				sfx("splash", -20.0, 0.8)
			if t > 2.5:
				_go_to("leave")
		"leave":
			if t > 0.75:
				_next()
		"bye":
			if t > 0.4:
				leave()
	var was := _left()
	spare += dt
	while spare >= TICK:
		spare -= TICK
		_tick(aim + carry)
	var now := _left()
	if now < was and mode != "pour":
		puff = minf(8.0, puff + 0.30 * (was - now))
		chew = 1.3
	if mode == "pour":
		bowl = 0 if t <= 0.75 else 1 + [0, 1, 2, 3, 3, 4][mini(5, into)]
	_feel(dt, now)


func _warm(speed: float, dt: float) -> void:
	still = 0.0 if absf(speed) > 40.0 else still + dt
	hot = maxf(0.0, hot - dt / 0.5) if still > 0.33 else minf(1.0, hot + dt / WARM)


## 手停下来，经理才数一次；数过的数不再说。
func _watch(dt: float) -> void:
	var n := _left()
	var flying := meat.any(func(m: Meat) -> bool: return m.free and not m.gone)
	quiet = quiet + dt if absf(v) < 14.0 and absf(aim) < 10.0 and not flying else 0.0
	if n != told and quiet > 0.45 and (shook or n < start):
		told = n
		face = 2 if n < 2 else 1
		say("boss", rule.boss[["none", "one", "two", "some", "some", "some", "many"][mini(n, 6)]], 1.7 if n > 1 else 2.4)
		sfx("small_click", -18.0, 0.9)
	elif n > 1 and not says.has("boss"):
		face = 0


## 表情、腮帮、手指，都是慢慢过去的。
func _feel(dt: float, now: int) -> void:
	var after := mode == "thank" or mode == "leave"
	var n := kept if after else into + now if mode == "pour" else now
	var want := minf(4.0, (start - n) * 4.0 / start)
	if after:
		want = [4.0, 3.2, 1.6, 0.0][mini(n, 3)]
	mood += (want - mood) * (1.0 - exp(-dt * (9.0 if mode == "thank" else 5.0)))
	chew = maxf(0.0, chew - dt)
	point += ((1.0 if says.has("boss") and face != 2 else 0.0) - point) * (1.0 - exp(-dt * 9.0))
	look = 0 if x < -40.0 else 1 if x < 4.0 else 2


# ---------------------------------------------------------------- 勺子里的肉

func _left() -> int:
	var n := 0
	for m in meat:
		n += 0 if m.free else 1
	return n


## 端去倒以前就掉回锅里的。
func _spilt() -> int:
	return start - _left() - _bound()


func _bound() -> int:
	var n := 0
	for m in meat:
		n += 1 if m.has_meta("bowl") else 0
	return n


func _fill(n: int) -> void:
	meat.clear()
	splash.clear()
	drops.clear()
	x = 0.0
	v = 0.0
	tilt = 0.0
	tv = 0.0
	soup = 0.0
	sv = 0.0
	pour = 0.0
	into = 0
	spare = 0.0
	hot = 0.0
	aim = 0.0
	for one: Array in num_pile(n):
		var m := Meat.new()
		m.x = one[0]
		m.y = one[1]
		m.a = one[2]
		m.kind = int(one[3])
		m.r = num["size"][m.kind]
		meat.append(m)


## 堆好的一勺肉，事先算稳了的，每种块数有几堆。
func num_pile(n: int) -> Array:
	return info.piles[str(n)].pick_random()


## want：手要去哪，离正中几格。勺子跟着手走，有一点沉。
func _tick(want: float) -> void:
	var dt := TICK
	var a := (want - x) * 210.0 - v * 21.0
	v += a * dt
	x += v * dt
	tv += ((a * 0.0075 - v * 0.012 + pour - tilt) * 170.0 - tv * 15.0) * dt
	tilt = clampf(tilt + tv * dt, -36.0, 24.0)
	sv += ((-a * 0.011 - soup) * 90.0 - sv * 3.2) * dt
	soup = clampf(soup + sv * dt, -17.0, 17.0)
	var q := deg_to_rad(tilt)
	var c := cos(q)
	var k := sin(q)
	if pour == 0.0 and absf(soup - tilt * 0.4) > 9.5 and drops.size() < 26:
		beat += 1
		if beat % 11 == 0:
			var side := -1.0 if soup > 0.0 else 1.0
			drops.append(Vector4(x + side * rx * 0.97 * c, side * rx * 0.97 * k, v * 0.7 + side * 34.0, -60.0))
	var live: Array[Meat] = []
	for m in meat:
		if not m.free:
			live.append(m)
			m.vx -= a * 0.94 * dt
			m.vy += grav * dt
			m.x += m.vx * dt
			m.y += m.vy * dt
			m.a += m.w * dt
	for turn in 5:
		for i in live.size():
			var m := live[i]
			for j in range(i + 1, live.size()):
				_push(m, live[j])
			var lx := m.x * c + m.y * k
			var ly := -m.x * k + m.y * c
			if absf(lx) < rx + m.r and ly > -m.r * 1.2:
				_rest(m, lx, ly, c, k)
	for m in live:
		if absf(m.x * c + m.y * k) > rx + m.r * 0.55 or m.y > deep + 50.0:
			m.free = true
			m.x += x
			m.vx += v
			if pour < 0.0:
				m.set_meta("bowl", true)
	var floor_y := 78.0
	for m in meat:
		if not m.free or m.gone:
			continue
		m.vy += grav * dt
		m.x += m.vx * dt
		m.y += m.vy * dt
		m.a += m.w * dt
		if pour < 0.0:
			m.vx += ((BOWL.x - mouth.x - m.x) * 170.0 - m.vx * 20.0) * dt
		else:                                        # 掉不到锅外头
			m.vx *= 1.0 - 2.2 * dt
			m.vx -= maxf(0.0, absf(m.x) - 92.0) * 260.0 * signf(m.x) * dt
		if m.y > (BOWL.y - mouth.y - m.r * 0.6 if pour < 0.0 else floor_y):
			m.gone = true
			if pour < 0.0:
				into += 1
				sfx("pat", -12.0, randf_range(0.9, 1.1))
			else:
				splash.append(Vector3(m.x, 0.0, m.r))
				sfx("splash_in", -17.0, randf_range(1.0, 1.25))
	for i in range(drops.size() - 1, -1, -1):
		var d := drops[i]
		d.w += grav * dt
		d.x += d.z * dt
		d.y += d.w * dt
		drops[i] = d
		if d.y >= floor_y:
			drops.remove_at(i)
	for i in range(splash.size() - 1, -1, -1):
		splash[i].y += dt
		if splash[i].y >= 0.62:
			splash.remove_at(i)


## 两块肉挤在一起就互相推开，几乎不粘。
func _push(m: Meat, o: Meat) -> void:
	var dx := o.x - m.x
	var dy := o.y - m.y
	var d := maxf(0.01, sqrt(dx * dx + dy * dy))
	var gap := (m.r + o.r) * 0.93 - d
	if gap <= 0.0:
		return
	var nx := dx / d
	var ny := dy / d
	m.x -= nx * gap * 0.5
	m.y -= ny * gap * 0.5
	o.x += nx * gap * 0.5
	o.y += ny * gap * 0.5
	var rv := (o.vx - m.vx) * nx + (o.vy - m.vy) * ny
	if rv < 0.0:
		m.vx += rv * nx * 0.5
		m.vy += rv * ny * 0.5
		o.vx -= rv * nx * 0.5
		o.vy -= rv * ny * 0.5
	var rt := ((o.vy - m.vy) * nx - (o.vx - m.vx) * ny) * 0.008
	m.vx -= rt * ny
	m.vy += rt * nx
	o.vx += rt * ny
	o.vy -= rt * nx


## 贴着勺底，或者卡在勺边。lx、ly 是勺子自己朝向里的位置。
func _rest(m: Meat, lx: float, ly: float, c: float, k: float) -> void:
	var gap := -1.0
	var nx := 0.0
	var ny := -1.0
	if absf(lx) / rx < 0.985:
		nx = -lx / (rx * rx)
		ny = -maxf(ly, 0.6) / (deep * deep)
		var n := sqrt(nx * nx + ny * ny)
		nx /= n
		ny /= n
		gap = m.r * 0.9 - (deep * sqrt(maxf(0.0, 1.0 - lx * lx / (rx * rx))) - ly) * absf(ny)
	if gap <= 0.0:
		var ex := lx - signf(lx) * rx
		var ey := ly + 1.0
		var d := maxf(0.01, sqrt(ex * ex + ey * ey))
		gap = m.r * 0.9 + lip - d
		if gap <= 0.0:
			return
		nx = ex / d
		ny = ey / d
	lx += nx * gap
	ly += ny * gap
	m.x = lx * c - ly * k
	m.y = lx * k + ly * c
	var wx := nx * c - ny * k
	var wy := nx * k + ny * c
	var vn := m.vx * wx + m.vy * wy
	if vn < 0.0:
		m.vx -= vn * wx
		m.vy -= vn * wy
	var vt := -m.vx * wy + m.vy * wx
	var grip := wet * (1.0 - 0.7 * hot) * (0.030 if absf(vt) > 26.0 else 0.16)
	if pour < 0.0:                                   # 端去倒的时候不许粘在勺里
		grip *= 0.05
	m.vx += vt * wy * grip
	m.vy -= vt * wx * grip
	m.w = m.w * 0.9 - vt / m.r * 0.5


# ---------------------------------------------------------------- 画

## 挣了多少写在锅肚子上，不压着勺子。
func pop_at() -> Vector2:
	return Vector2(226, 238)


func _paint() -> void:
	var off := 0.0
	var bob := 0.0
	if mode == "come":
		var u := 1.0 - smoothstep(0.0, 0.75, t)
		off = -roundf(176.0 * u)
		bob = roundf(2.0 * absf(sin(t * 13.0))) if u > 0.02 else 0.0
	elif mode == "leave":
		off = -roundf(176.0 * smoothstep(0.0, 0.72, t))
		bob = roundf(2.0 * absf(sin(t * 13.0)))
	put("bg", 0, 0, 0)
	if mode != "bye":
		put(who + "_body", 0, off, -bob)
		put(who + "_head", mini(10, roundi(mood / 0.4)) * 3 + look, off, -bob - (1.0 if sin(clock * 2.6) > 0.5 else 0.0))
	put("boss_body", 0, 0, 0)
	var bite := 1 if chew > 0.0 and fmod(clock, 0.26) < 0.13 else 0
	put("boss_head", int(minf(8.0, puff)) * 6 + face * 2 + bite, 0, 1.0 if sin(clock * 2.1 + 1.0) > 0.4 else 0.0)
	put("counter", 0, 0, 0)
	if mode != "bye":
		put(who + "_arms", 0, off, 0)
		put("bowl", bowl, off, 0)
	put("boss_book", 0, 0, 0)
	put("boss_arm", roundi(point * 6.0), 0, 0)
	put("pot_back", int(clock / 0.13) % 16, 0, 0)
	var top := pot.y + 5.0                           # 汤面
	for p in splash:
		_ripple(p, top)
	if dip < 60.0:
		_on_soup("gleam", 0, roundf(mouth.x + x), top)
	for m in meat:
		if m.free and not m.gone and pour == 0.0:
			_lump(m, mouth, top + 2.0)
	var low := dip > 40.0                            # 还没舀上来：勺子在锅沿后头，汤面以下看不见
	if low:
		_ladle(top)
	put("pot_front", 0, 0, 0)
	for d in drops:
		put("dot", 0, roundf(mouth.x + d.x), roundf(mouth.y + d.y))
	if not low:
		_ladle(999.0)
	var hold := _hold()
	put("arm", clampi(roundi((hold.x - 318.0 - num.reach[0]) / num.reach[1]), 0, info.arm.size() - 1), hold.x, hold.y)
	put("grip", _tilt_i(), _at_mouth().x, _at_mouth().y)
	if pour < 0.0:
		if mode == "pour" and tilt < -20.0 and t < 1.5:
			var q := deg_to_rad(tilt)
			put("stream", int(clock / 0.07) % 4, roundf(mouth.x + x - 62.0 * cos(q)) - 1.0, roundf(mouth.y - 62.0 * sin(q)), 178.0)
		for m in meat:
			if m.free and not m.gone:
				_lump(m, mouth, 178.0)
	if says.has("boss"):
		_plate(says.boss[0], 398, 82)
	if says.has("who"):
		_plate(says.who[0], 84, 6)


func _at_mouth() -> Vector2:
	return Vector2(roundf(mouth.x + x), roundf(mouth.y + dip))


func _tilt_i() -> int:
	return clampi(roundi((tilt - num.tilt[0]) / num.tilt[1]), 0, info.ladle_back.size() - 1)


## 手攥着柄的那一点，按画出来的那一帧的角度算，才接得上。
func _hold() -> Vector2:
	var q := deg_to_rad(num.tilt[0] + num.tilt[1] * _tilt_i())
	var at := _at_mouth()
	var u := rx + 32.0
	return Vector2(roundf(at.x + u * cos(q) + 58.0 * sin(q)), roundf(at.y + u * sin(q) - 58.0 * cos(q)))


func _ladle(clip: float) -> void:
	var at := _at_mouth()
	var i := _tilt_i()
	put("ladle_back", i, at.x, at.y, clip)
	if bowl == 0:
		put("ladle_soup", i * 9 + clampi(roundi((soup - num.slosh[0]) / num.slosh[1]), 0, 8), at.x, at.y, clip)
	for small in [true, false]:                      # 大的在前头
		for m in meat:
			if not m.free and (m.r < 14.0) == small:
				_lump(m, at, clip)
	put("ladle_front", i, at.x, at.y, clip)
	if bowl == 0:                                    # 勺底挂着的一滴，越挂越长
		var q := deg_to_rad(tilt)
		put("drip", int(fmod(clock * 0.9, 1.0) * 5.0), roundf(at.x + 4.0 * cos(q) - 32.0 * sin(q)), roundf(at.y + 4.0 * sin(q) + 32.0 * cos(q)) - 1.0, clip)


func _lump(m: Meat, at: Vector2, clip: float) -> void:
	var n := int(num.turn)
	put("lump", m.kind * n + posmod(roundi(m.a / TAU * n), n), roundf(at.x + m.x), roundf(at.y + m.y), clip)


## 掉回锅里：一圈往外走，几滴往上溅。
func _ripple(p: Vector3, top: float) -> void:
	var k := p.y / 0.62
	var at := roundf(mouth.x + p.x)
	_on_soup("ring", mini(7, int(k * 8.0)), at, top)
	if k < 0.93:
		for i in 6:
			put("dot", 1 + mini(3, int(k * 3.0) + i % 2), roundf(at + (i - 2.5) * 21.0 * k), roundf(top - 4.0 * (34.0 + 9.0 * (i % 3)) * p.z / 12.0 * k * (1.0 - k)))


## 只画在汤面上：一行一行裁到锅口的椭圆里。
func _on_soup(what: String, i: int, px: float, py: float) -> void:
	var f: Array = info[what][i]
	var tex := _sheet(what)
	var left := px + float(f[4])
	var top := py + float(f[5])
	for row in int(f[3]):
		var e := 1.0 - pow((top + row + 0.5 - pot.y - 5.0) / (pot_r.y - 3.0), 2.0)
		if e <= 0.0:
			continue
		var half := (pot_r.x - 3.0) * sqrt(e)
		var from := maxf(left, roundf(pot.x - half))
		var wide := minf(left + float(f[2]), roundf(pot.x + half)) - from
		if wide > 0.0:
			draw_texture_rect_region(tex, Rect2(from, top + row, wide, 1), Rect2(float(f[0]) + from - left, float(f[1]) + row, wide, 1))
