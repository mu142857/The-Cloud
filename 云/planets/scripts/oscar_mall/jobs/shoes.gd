extends "res://planets/scripts/oscar_mall/jobs/job.gd"
## 擦鞋：两条触手拉着一块布来回擦。布经过的地方才亮，来回几下亮透；鞋头亮了，照出客人的脸。
## 四位：猫头鹰两只皮鞋；蜈蚣自己擦四只，后头触手一路擦过去；山羊是蹄子，擦重了缩脚；蜥蜴的鞋本来就亮，等他自己坐不住。
## 接口在 job.gd 开头。图和每块小面的位置由 tools/oscar_jobs/shoes_out.py 写。不开 Godot 试玩：tools/oscar_jobs/gdrun.py。

const FRONT := Vector2(150, 192)      # 眼前这只脚，鞋跟底下
const BACK := Vector2(-32, -5)        # 等着的那只，往后退多少
const DIM := Color(0.58, 0.60, 0.72)
const IDLE := Vector2(252, 238)       # 不擦的时候手和布放低，不挡着看
const ROOT_L := 118.0                 # 两条触手从画面底下哪儿伸上来
const ROOT_R := 402.0
const KEY_SPEED := 400.0
const KEY_FAST := 15.0
const HAND_FAST := 28.0
const RUB := 118.0                    # 一块地方，布要在上头走多少格才亮透
const HALF_W := 41.0                  # 布管多宽、多高
const HALF_H := 16.0
const DRIFT := 130.0                  # 按键来回擦的时候，布自己往没亮的地方挪多快
const ENOUGH := 0.88                  # 亮了这么多，剩下的边角一起亮
const HARD := 235.0                   # 山羊：手一直这么快就算擦重了
const PEDE := [1.0, 1.7, 2.8, 4.5]    # 蜈蚣头四只，一只比一只好擦
const LEVEL := [0.28, 0.64, 1.0]      # 露出皮色、亮、照着光


class Foot:
	var kind := ""
	var at := Vector2.ZERO
	var off := Vector2.ZERO
	var back := 0.0                   # 1 = 退在后头
	var wear := PackedFloat32Array()  # 每块小面擦了多少，1 亮透
	var glow := PackedFloat32Array()  # 每块小面还闪多久
	var rate := 1.0
	var lit := false                  # 整只都亮了
	var face := -1.0                  # 脸照出来几秒了，-1 还没有


var no := -1
var who := ""
var feet: Array[Foot] = []
var cur := 0
var small: Array[float] = []          # 蜈蚣后两排每只：0 灰的，1 亮了
var hang := PackedFloat32Array()      # 蜈蚣每只脚还吊着多高
var body := -70.0
var pos := IDLE
var vel := Vector2.ZERO
var push := 0.0
var slope := 0.0
var lag := 0.0
var went := 0.0                       # 这一只上布走了多远
var stroke := 0.0
var side := 1.0
var hard := 0.0
var flinch := 0.0
var winced := false
var calm := 0.0                       # 蜥蜴：0 装作没事，1 装不下去
var head := 0.0                       # 蜥蜴的头探下来多少
var peek := 0.0
var tag := 0.0
var tag_v := 0.0
var tag_said := false
var dust: Array[Array] = []           # [位置, 速度, 过了几秒, 活几秒]
var stars: Array[Array] = []          # [位置, 过了几秒（负的是还没到）]
var road: Array[Vector2] = []
var leg_no := 0


func _name() -> String:
	return "shoes"


func pop_at() -> Vector2:
	return Vector2(258, 236)


func _begin() -> void:
	no = -1
	pos = IDLE
	vel = Vector2.ZERO
	slope = 0.0
	lag = 0.0
	push = 0.0
	dust.clear()
	stars.clear()
	_next()


# ---------------------------------------------------------------- 一位一位

func _next() -> void:
	no += 1
	feet.clear()
	small.clear()
	cur = 0
	went = 0.0
	hard = 0.0
	flinch = 0.0
	winced = false
	calm = 0.0
	head = 0.0
	peek = 0.0
	tag = 0.0
	tag_v = 0.0
	tag_said = false
	if no >= rule.orders.size():
		_go_to("bye")
		return
	who = rule.orders[no]
	if who == "centipede":
		body = -70.0
		var all: Array = info.num.feet
		hang.resize(all.size())
		for i in all.size():
			var one: Array = all[i]
			hang[i] = float(one[1]) + 40.0
			if one[2] < 2:
				small.append(0.0)
			else:
				var f := _foot(who, Vector2(one[0], one[1]))
				f.rate = PEDE[feet.size()]
				feet.append(f)
	else:
		for i in 2:
			var f := _foot(who, FRONT)
			f.back = float(i)
			f.off = Vector2(-210, -96)
			f.rate = 1.0 if i == 0 else 1.6
			f.lit = who == "lizard"
			if f.lit:
				f.wear.fill(1.0)
				f.face = 1.0
			feet.append(f)
	_go_to("in")


func _foot(kind: String, at: Vector2) -> Foot:
	var f := Foot.new()
	var n: int = info.foot[kind].bits.size()
	f.kind = kind
	f.at = at
	f.wear = PackedFloat32Array()
	f.glow = PackedFloat32Array()
	f.wear.resize(n)
	f.glow.resize(n)
	return f


func _tip() -> String:
	if (mode == "rub" and (went < 130.0 or still > 2.5)) or (mode == "beg" and t > 1.2 and still > 0.8):
		return words_of(rule.tip.rub)
	return ""


var still := 0.0                      # 手停了几秒


func _step(dt: float, axis: float, swing: float) -> void:
	still = still + dt if vel.length() < 30.0 else 0.0
	match mode:
		"in":
			_come(dt)
		"rub":
			_hand(dt, axis, is_nan(swing), feet[cur])
			if who == "lizard":
				_wait_for_him(dt)
			elif _share(feet[cur]) >= ENOUGH:
				_go_to("shine")
		"shine":
			_shine(dt)
		"swap":
			_rest(dt)
			var u := smoothstep(0.0, 0.62, t)
			var hop := Vector2(0, -13.0 * sin(PI * u))
			feet[0].back = u
			feet[1].back = 1.0 - u
			feet[0].off = BACK * u + hop
			feet[1].off = BACK * (1.0 - u) + hop * 0.6
			if _at(0.58, "down"):
				sfx("boots", -17.0, 1.1)
			if t > 0.72:
				cur = 1
				went = 0.0
				_go_to("rub")
		"auto":
			_race(dt)
		"beg":
			_hand(dt, axis, is_nan(swing), feet[0])
			head = move_toward(head, 1.02, dt * 0.6)
			if (went > 300.0 and t > 1.7) or t > 6.0:
				_burst(feet[0])
				_go_to("show")
		"show":
			_show(dt)
		"out":
			_leave_shop(dt)
		"bye":
			_rest(dt)
			if t > 0.4:
				leave()
	_things(dt)


## 客人坐下，脚放上来。
func _come(dt: float) -> void:
	_rest(dt)
	if who == "centipede":
		body = -70.0 * (1.0 - smoothstep(0.0, 0.45, t))
		for i in hang.size():
			var from := 0.35 + 0.075 * _order(i)
			var one: Array = info.num.feet[i]
			hang[i] = (float(one[1]) + 40.0) * (1.0 - pow(clampf((t - from) / 0.26, 0.0, 1.0), 2.0))
			if _at(from + 0.26, "step%d" % i):
				sfx("step_木%d" % (i % 5), -19.0 + 4.0 * float(one[2]) * 0.5, randf_range(0.9, 1.25))
		if _at(0.5, "hello"):
			say("who", rule.who[who].hello, 2.2)
		if t > 0.35 + 0.075 * hang.size() + 0.3:
			_go_to("rub")
		return
	for i in 2:
		var u := 1.0 - pow(1.0 - clampf((t - 0.24 * (1 - i)) / 0.5, 0.0, 1.0), 2.4)
		var home := BACK * feet[i].back
		feet[i].off = Vector2(-210, -96).lerp(home, u) + Vector2(0, -16.0 * sin(PI * u))
		if _at(0.24 * (1 - i) + 0.42, "down%d" % i):
			sfx("boots" if who != "goat" else "wood_knock", -13.0, 0.95 + 0.1 * i)
	if who == "lizard":
		head = smoothstep(0.7, 1.3, t)
	if _at(0.7, "hello"):
		say("who", rule.who[who].hello, 2.6)
	if t > (0.9 if who != "lizard" else 1.4):
		_go_to("rub")


## 十六只脚落地的先后：一排从左到右，再下一排。
func _order(i: int) -> int:
	return i


# ---------------------------------------------------------------- 布

## 布跟着手走。鼠标、手指在哪布就在哪；按键左右来回，高低自己找还没亮的地方。
func _hand(dt: float, axis: float, keys: bool, f: Foot) -> void:
	var box: Array = info.foot[f.kind].box
	var home := f.at + f.off
	var low := Vector2(home.x + box[0] + 14.0, 0.0)
	var high := Vector2(home.x + box[2] - 12.0, home.y + box[3] - 6.0)
	var was := pos
	if keys:
		push += (axis * KEY_SPEED - push) * (1.0 - exp(-dt * KEY_FAST))
		var to := _next_spot(f)
		var away := to.x - pos.x
		if absf(away) > 26.0 and absf(push) > 40.0:
			pos.x += signf(away) * DRIFT * dt
		pos.x += push * dt
		var inside := clampf(pos.x, low.x, high.x)
		pos.x = inside if absf(pos.x - inside) < 9.0 else lerpf(pos.x, inside, 1.0 - exp(-dt * 13.0))
		pos.y = lerpf(pos.y, clampf(to.y, _skin(f, pos.x), high.y), 1.0 - exp(-dt * 11.0))
	else:
		push = 0.0
		var to := Vector2(clampf(ptr.x, low.x, high.x), 0.0)
		to.y = clampf(ptr.y, _skin(f, to.x), high.y)
		pos = pos.lerp(to, 1.0 - exp(-dt * HAND_FAST))
	vel = (pos - was) / dt
	var top: Array = info.foot[f.kind].top
	var from: float = home.x + box[0]
	var a: float = top[clampi(int(pos.x - from) - 28, 0, top.size() - 1)]
	var b: float = top[clampi(int(pos.x - from) + 28, 0, top.size() - 1)]
	var mid: float = top[clampi(int(pos.x - from), 0, top.size() - 1)]
	var deep := clampf((pos.y - home.y - mid) / maxf(8.0, box[3] - mid), 0.0, 1.0)
	_drape(dt, (b - a) * 1.1 * (1.0 - 0.75 * deep))
	var moved := (pos - was).length()
	if moved < 40.0 and flinch < 0.3:
		_rub(f, moved)
	if f.kind == "goat":
		_wince(dt, f)
	if absf(vel.x) > 60.0 and signf(vel.x) != side:
		side = signf(vel.x)
		stroke = 99.0
	stroke += moved
	if stroke > 96.0 and vel.length() > 90.0:
		stroke = 0.0
		_squeak(f)


## 鞋面在 x 这一列的上沿，布最高只能到这儿，不离开鞋。
func _skin(f: Foot, x: float) -> float:
	var spec: Dictionary = info.foot[f.kind]
	return f.at.y + f.off.y + spec.top[clampi(int(x - f.at.x - f.off.x - spec.box[0]), 0, spec.top.size() - 1)] + 7.0


## 布斜成什么样、往哪边拖着。
func _drape(dt: float, want: float) -> void:
	slope += (clampf(want, -8.0, 34.0) - slope) * (1.0 - exp(-dt * 12.0))
	lag += (clampf(-vel.x / 190.0, -1.0, 1.0) - lag) * (1.0 - exp(-dt * 16.0))


## 皮鞋、蹄子、已经亮了的鞋，声音不一样；越亮越尖。
func _squeak(f: Foot) -> void:
	var u := _share(f)
	if f.kind == "goat":
		sfx("clay_rub", -11.0, randf_range(1.15, 1.3) + 0.25 * u)
	else:
		sfx("cloth", -12.0, randf_range(1.0, 1.1) + 0.45 * u)


func _rub(f: Foot, moved: float) -> void:
	if moved <= 0.0:
		return
	var bits: Array = info.foot[f.kind].bits
	var home := f.at + f.off
	went += moved
	var fast := vel.length() > 110.0
	for i in bits.size():
		var x: float = home.x + bits[i][0] - pos.x
		if absf(x) > HALF_W:
			continue
		var y: float = home.y + bits[i][1] - pos.y - slope * x / 74.0
		if absf(y) > HALF_H:
			continue
		if f.wear[i] < 1.0:
			f.wear[i] = f.wear[i] + moved / RUB * f.rate * (1.15 - 0.3 * absf(x) / HALF_W)
			if f.wear[i] >= 1.0:
				f.wear[i] = 1.0
				f.glow[i] = 0.16
			elif randf() < moved * 0.006:
				_puff(Vector2(home.x + bits[i][0], home.y + bits[i][1]))
		elif fast and signf(x) != signf(vel.x) and absf(x) > 14.0:      # 布刚走过去，后头跟着一道光
			f.glow[i] = 0.13


func _puff(at: Vector2) -> void:
	if dust.size() < 26:
		dust.append([at, Vector2(vel.x * randf_range(0.12, 0.3), randf_range(-46.0, -14.0)), 0.0, randf_range(0.35, 0.7)])


func _share(f: Foot) -> float:
	var n := 0
	for w in f.wear:
		n += 1 if w >= 1.0 else 0
	return float(n) / f.wear.size()


## 按键玩的时候布该往哪去：离现在最近的那片灰的。
func _next_spot(f: Foot) -> Vector2:
	var bits: Array = info.foot[f.kind].bits
	var home := f.at + f.off
	var best := INF
	var spot := pos
	for i in bits.size():
		if f.wear[i] >= 1.0:
			continue
		var x: float = home.x + bits[i][0] - pos.x
		var y: float = home.y + bits[i][1] - slope * x / 74.0
		var far := absf(y - pos.y) + maxf(0.0, absf(x) - 30.0) * 0.7
		if far < best:
			best = far
			spot = Vector2(pos.x + x, y)
	if f.lit:                                    # 本来就亮的：慢慢上下换地方
		spot = Vector2(pos.x, home.y - 26.0 + 16.0 * sin(clock * 0.9))
	return spot


## 手放低，歇着。
func _rest(dt: float) -> void:
	var was := pos
	pos = pos.lerp(IDLE + Vector2(5.0 * sin(clock * 1.3), 2.0 * sin(clock * 2.1)), 1.0 - exp(-dt * 6.0))
	vel = (pos - was) / dt
	push = 0.0
	_drape(dt, 0.0)


# ---------------------------------------------------------------- 山羊、蜥蜴

func _wince(dt: float, f: Foot) -> void:
	hard += (vel.length() - hard) * (1.0 - exp(-dt / 0.5))
	if hard > HARD and flinch <= 0.0:
		flinch = 0.75
		hard = 0.0
		sfx("gasp", -13.0, 1.25)
		sfx("wood_knock", -18.0, 1.2)
		if not winced:
			winced = true
			say("who", rule.who.goat.half, 2.2)
	flinch = maxf(0.0, flinch - dt)
	var u := smoothstep(0.0, 0.14, 0.75 - flinch) * smoothstep(0.0, 0.34, flinch) if flinch > 0.0 else 0.0
	f.off = Vector2(-26, -20) * u + Vector2(roundf(1.4 * sin(clock * 44.0)), 0) * u


## 鞋是亮的，擦不出变化。越擦他越坐不住：先是瞟，再晃价签，最后求你。
func _wait_for_him(dt: float) -> void:
	calm += dt * 0.045 + vel.length() * dt * 0.00026
	head = 1.0 + 0.16 * smoothstep(0.35, 0.8, calm)
	peek -= dt
	if peek < -maxf(0.35, 1.3 - calm):
		peek = randf_range(0.5, 0.8)
	if calm > 0.42 and not tag_said:
		tag_said = true
		tag_v = 34.0
		say("who", rule.who.lizard.half, 2.2)
		sfx("card_set", -14.0, 1.3)
	if calm > 0.42:                              # 抖脚，价签跟着晃
		feet[0].off = Vector2(0, -2.0 * absf(sin(clock * 11.0)) * smoothstep(0.42, 0.6, calm))
		tag_v += 90.0 * sin(clock * 11.0) * dt * smoothstep(0.42, 0.7, calm)
	if calm > 1.0:
		feet[0].off = Vector2.ZERO
		went = 0.0
		say("who", rule.who.lizard.done, 2.8)
		_go_to("beg")


# ---------------------------------------------------------------- 亮了

## 一道光从鞋跟扫到鞋头，脸从里头浮出来。布先让开。
func _shine(dt: float) -> void:
	var f := feet[cur]
	var quick := who == "centipede"
	var bits: Array = info.foot[f.kind].bits
	var box: Array = info.foot[f.kind].box
	if not quick:
		_rest(dt)
		f.off = f.off.lerp(Vector2.ZERO, 1.0 - exp(-dt * 12.0))
	var long := 0.10 if quick else 0.46
	var edge: float = lerpf(box[0] - 8.0, box[2] + 30.0, t / long)
	for i in bits.size():
		var x: float = bits[i][0] - bits[i][1] * 0.35
		if x < edge and (f.wear[i] < 1.0 or x > edge - 26.0):
			f.wear[i] = 1.0
			f.glow[i] = maxf(f.glow[i], 0.10)
	if t < long:
		return
	if _at(long, "face"):
		f.wear.fill(1.0)
		f.lit = true
		f.face = 0.0
		_burst(f)
		sfx("ding", -13.0 if quick else -9.0, 1.0 + 0.09 * cur if quick else 1.0)
	if quick:
		if cur == 2 and _at(long, "half"):
			say("who", rule.who[who].half, 2.6)
		if t > 0.2:
			went = 200.0
			cur += 1
			if cur >= feet.size():
				cur = feet.size() - 1
				_start_race()
			else:
				_go_to("rub")
		return
	if cur == 0:
		if _at(long + 0.45, "half") and not winced:
			say("who", rule.who[who].half, 2.0)
		if t > long + 1.5:
			_go_to("swap")
	elif t > long + 0.7:
		_go_to("show")


func _burst(f: Foot) -> void:
	var toe: Array = info.foot[f.kind].toe
	var at := f.at + f.off + Vector2(toe[0], toe[1])
	var s := 0.55 if f.kind == "centipede" else 1.0
	stars.append([at + Vector2(-23, -17) * s, 0.0])
	if s == 1.0:
		stars.append([at + Vector2(-98, -48), -0.16])
		stars.append([at + Vector2(22, -4), -0.28])


# ---------------------------------------------------------------- 蜈蚣后头那十二只

func _start_race() -> void:
	road.clear()
	road.append(pos)
	var all: Array = info.num.feet
	for i in range(11, 5, -1):                   # 第二排从右往左，第一排从左往右
		road.append(Vector2(all[i][0] + 42.0, all[i][1] - 24.0))
	for i in 6:
		road.append(Vector2(all[i][0] + 36.0, all[i][1] - 21.0))
	road.append(Vector2(560, 60))
	leg_no = 0
	_go_to("auto")


## 越来越快。布到哪只哪只亮。
func _race(dt: float) -> void:
	var long := maxf(0.075, 0.27 - 0.024 * leg_no)
	var was := pos
	pos = road[leg_no].lerp(road[leg_no + 1], minf(1.0, t / long))
	vel = (pos - was) / dt
	_drape(dt, 10.0)
	if t < long:
		return
	leg_no += 1
	t = 0.0
	if leg_no <= 12:
		var i := 12 - leg_no if leg_no <= 6 else leg_no - 7
		small[i] = 1.0
		var one: Array = info.num.feet[i]
		if leg_no % 2 == 1:
			stars.append([Vector2(one[0] + 48.0, one[1] - 24.0), 0.0])
		sfx("cloth", -13.0, 1.2 + 0.07 * leg_no)
	if leg_no >= road.size() - 1:
		_go_to("show")


# ---------------------------------------------------------------- 给钱、走人

func _show(dt: float) -> void:
	if who == "centipede" and t < 0.1:
		pos = Vector2(252, 330)                  # 从右边冲出去，从底下回来
	_rest(dt)
	var last := feet[feet.size() - 1]
	if who == "lizard":
		head = lerpf(head, 0.96, 1.0 - exp(-dt * 5.0))
	elif who == "centipede":
		if _at(0.15, "all"):
			sfx("choice_ring", -10.0)
			for i in info.num.feet.size():
				var one: Array = info.num.feet[i]
				stars.append([Vector2(one[0] + 50.0 + 20.0 * one[2] * 0.5, one[1] - 25.0), -0.035 * i])
	if _at(0.35, "line") and who != "lizard":
		say("who", rule.who[who].done, 2.4)
	if _at(1.1 if who != "lizard" else 0.5, "pay"):
		earn(int(rule.pay))
	last.face = maxf(last.face, 0.0)
	if t > (2.7 if who != "lizard" else 1.9):
		_go_to("out")


func _leave_shop(dt: float) -> void:
	_rest(dt)
	if who == "centipede":
		for i in hang.size():
			hang[i] = (float(info.num.feet[i][1]) + 40.0) * pow(clampf((t - 0.022 * i) / 0.3, 0.0, 1.0), 2.0)
			if i % 3 == 0 and _at(0.022 * i, "up%d" % i):
				sfx("step_木%d" % (i % 5), -20.0, 1.3)
		body = -70.0 * smoothstep(0.35, 0.75, t)
	else:
		head = maxf(0.0, head - dt * 3.0)
		for i in 2:
			var u := pow(clampf((t - 0.14 * i) / 0.42, 0.0, 1.0), 1.8)
			feet[i].off = (BACK * feet[i].back).lerp(Vector2(-215, -90), u)
	if t > 0.85:
		_next()


# ---------------------------------------------------------------- 灰、星星、价签

func _things(dt: float) -> void:
	for f in feet:
		if f.face >= 0.0:
			f.face += dt
		for i in f.glow.size():
			if f.glow[i] > 0.0:
				f.glow[i] = f.glow[i] - dt
	for i in range(dust.size() - 1, -1, -1):
		var d := dust[i]
		d[1] = d[1] * (1.0 - 2.6 * dt) + Vector2(0, 62.0 * dt)
		d[0] = d[0] + d[1] * dt
		d[2] += dt
		if d[2] > d[3]:
			dust.remove_at(i)
	for i in range(stars.size() - 1, -1, -1):
		stars[i][1] += dt
		if stars[i][1] > 0.48:
			stars.remove_at(i)
	var pull := feet[0].off.y * 3.0 if who == "lizard" and not feet.is_empty() else 0.0
	tag_v += (-tag * 60.0 - tag_v * 2.4 - pull) * dt
	if who == "lizard" and mode == "rub":
		tag_v -= vel.x * dt * 0.25
	tag = clampf(tag + tag_v * dt, -2.4, 2.4)


# ---------------------------------------------------------------- 画

func _paint() -> void:
	put("bg", 0, 0, 0)
	if mode != "bye":
		if who == "centipede":
			_paint_pede()
		else:
			var first := 1 if feet[1].back > 0.5 else 0
			_paint_foot(feet[first])
			_paint_foot(feet[1 - first])
			if who == "lizard":
				var f := feet[0].at + feet[0].off
				put("tag", clampi(roundi(tag), -2, 2) + 2, roundf(f.x) + 9.0, roundf(f.y) - 62.0)
				_paint_head()
	for d in dust:
		put("dust", mini(3, int(float(d[2]) / float(d[3]) * 4.0)), roundf(d[0].x), roundf(d[0].y))
	_paint_hands()
	for s in stars:
		if s[1] >= 0.0:
			put("star", mini(5, int(float(s[1]) / 0.08)), roundf(s[0].x), roundf(s[0].y))
	if says.has("who"):
		if who == "centipede":
			_plate(says.who[0], 240, 44)
		else:
			_plate(says.who[0], 240 if who != "lizard" else 330, 10 if who != "lizard" else 84)


func _paint_foot(f: Foot) -> void:
	var at := (f.at + f.off).round()
	if f == feet[cur] and mode in ["rub", "beg"] and flinch <= 0.0:      # 布一拽，鞋跟着动一格
		at.x += clampf(roundf(vel.x * 0.004), -1.0, 1.0)
	var tint := Color.WHITE.lerp(DIM, f.back)
	if info.has(f.kind + "_leg"):
		put(f.kind + "_leg", 0, at.x, at.y, 999.0, tint)
	put(f.kind + "_foot", 1 if f.lit else 0, at.x, at.y, 999.0, tint)
	var n := f.wear.size()
	for i in n:
		if f.glow[i] > 0.0:
			put(f.kind + "_bit", n * 3 + i, at.x, at.y, 999.0, tint)
		elif not f.lit and f.wear[i] >= LEVEL[0]:
			put(f.kind + "_bit", n * (0 if f.wear[i] < LEVEL[1] else 1 if f.wear[i] < LEVEL[2] else 2) + i, at.x, at.y, 999.0, tint)
	if f.face >= 0.0:
		put(f.kind + "_face", _look(f), at.x, at.y, 999.0, tint)


## 脸先是个影子，凑过来一下，站定；然后左右照照，眨眼。给钱那会儿最得意。
func _look(f: Foot) -> int:
	if f.face < 0.09:
		return 0
	if f.face < 0.18:
		return 1
	if f.face < 0.36:
		return 2
	if f.kind == "lizard":
		if mode == "beg" or mode == "show":
			return 4 if mode == "show" else 8
		return 8 if peek > 0.0 else 3
	var u := fmod(f.face, 3.1)
	if u > 0.95 and u < 1.07:
		return 4
	if mode == "show" and f.back < 0.5:
		return 7
	return 5 if u > 1.3 and u < 1.8 else 6 if u > 1.9 and u < 2.4 else 3


func _paint_pede() -> void:
	var all: Array = info.num.feet
	for i in all.size():
		var one: Array = all[i]
		var at := Vector2(one[0], one[1] - roundf(hang[i]))
		put("shin", i, 0, at.y - one[1])
		if one[2] < 2:
			var blink := mode == "show" and t > 0.9 and t < 1.05
			put("small%d" % int(one[2]), 0 if small[i] < 1.0 else 2 if blink else 1, at.x, at.y)
		else:
			var f := feet[i - small.size()]
			f.off = Vector2(0, -roundf(hang[i]))
			_paint_foot(f)
	put("body", 0, 0, roundf(body))


func _paint_head() -> void:
	if head <= 0.0:
		return
	var y := roundf(-112.0 * (1.0 - head) + 1.6 * sin(clock * 2.2))
	if mode == "show":                           # 擦上了，舒服得闭上眼
		put("head", 1, 0, y)
	elif mode == "beg":
		put("head", 2 * 6 + 2 * (1 if fmod(clock, 1.6) < 0.8 else 2) + (1 if fmod(clock, 2.3) < 0.1 else 0), 0, y)
	else:
		var mood := 1 if calm > 0.42 else 0
		if mood == 1 and peek > 0.0 and peek < 0.16:
			put("head", 18 + (1 if peek < 0.08 else 0), 0, y)
		else:
			var side_eye := 1 if peek > 0.0 else 2 if calm > 0.7 else 0
			put("head", mood * 6 + side_eye * 2 + (1 if fmod(clock, 2.9) < 0.1 else 0), 0, y)


## 先画布，手再攥在布的两头上。
func _paint_hands() -> void:
	var i := clampi(roundi((slope - info.num.slope[0]) / info.num.slope[1]), 0, 7)
	var tilt: float = info.num.slope[0] + info.num.slope[1] * i
	var x := roundf(pos.x)
	var y := roundf(pos.y) - 21.0
	if mode == "auto" and vel.length() > 420.0:
		put("smear", 0, roundf(x - vel.x * 0.022), roundf(y - vel.y * 0.022))
	put("cloth", i * 6 + (roundi(lag) + 1) * 2 + int(pos.x / 23.0) % 2, x, y)
	_paint_arm("arm_l", x - info.num.span, y - floorf(tilt * 0.5), x - info.num.span - ROOT_L)
	_paint_arm("arm_r", x + info.num.span, y + floorf(tilt * 0.5), ROOT_R - x - info.num.span)


func _paint_arm(what: String, x: float, y: float, far: float) -> void:
	put(what, clampi(roundi((far - info.num.reach[0]) / info.num.reach[1]), 0, info[what].size() - 1), x, y)
