extends "res://planets/scripts/oscar_office/bench.gd"
## 第二单的桌面：免费的伞倒扣着撑在桌上，从上往下正着看。八片伞面，条款一片一句，转到灯下那片才读得清。
## 伞撑着，夹在伞杆上的计价器就一格一格往外吐账单。捏住伞柄往下拉，伞一收拢它就停，一松手伞弹开它又响，玩家自己会发现。
## 最后那句没读到之前伞收不拢，收到一半就弹回去；读到了，拉到底就收了。没有别的门槛，也没有做错。
## 往哪边转都行：第几个转到灯下就给第几句，所以最后读到的总是要害。
const C := Vector2(240, 214)          # 伞杆正中，和 oscar_office_brolly.py 一样
const ROW := 5.0                      # 字脚比那一行的正中低几格
const METER := Vector2(250, 164)
const WINDOW := Vector2(284, 203)     # 计价器小窗里那行数的字脚正中
const SLOT := Vector2(316, 185)       # 账单从哪儿出来
const TIP := Vector2(96, 226)         # 收好躺下以后伞尖在哪儿
const INK := Color("29303a")
const GRIP := 34.0                    # 离伞杆多近算捏住伞柄

enum Mode {SHUT, LAND, TURN, FOLD, LIE, HUSH}

var turn := -80.0                     # 伞顺时针转了几度
var turn_v := 0.0
var goal := 0.0
var last := 0.0
var said := {}                        # 哪一片读到的是第几句
var read_t := 0.0
var known := false                    # 最后一句读到了
var known_t := 0.0
var squeeze := 0.0                    # 收拢了几成，1 就收到底
var squeeze_v := 0.0
var want := 0.0
var tug := 9.0                        # 上回按键过去多久
var tried := false
var till := 1.1                       # 还有多久响下一声
var feed := 1.0                       # 最新那格吐出来几成
var ring := 0.0
var bills: Array[int] = []            # 印好的每格是几点，新的在前
var total := 0
var next_hour := 0
var glow := 0.0
var drops: Array[Array] = []          # 甩出去的水：[在哪, 往哪飞, 还能飞多久]
var wet := 0.0
var spilt := 0.0
var poke := 0.0
var click := 0


func _setup() -> void:
	info = KIT.data().brolly
	hint_y = 3.0


func lay_out(sheet: Dictionary) -> void:
	case = sheet
	total = int(case.owed)
	next_hour = int(case.clock)
	for i in 3:
		bills.append(posmod(next_hour - 1 - i, 24))
	_enter(Mode.LAND)


# ---------------------------------------------------------------- 输入

func _press() -> void:
	match mode:
		Mode.TURN:
			if ptr.distance_to(C) < GRIP or Rect2(C + Vector2(-48, -20), Vector2(60, 44)).has_point(ptr):
				grab = "crook"
				_sfx("tick", -14, 0.8)
			elif Rect2(METER, Vector2(70, 48)).has_point(ptr):
				_ding()               # 拍它一下，它又记一格
			elif ptr.distance_to(C) < 204.0:
				grab = "cloth"
				last = (ptr - C).angle()
				_sfx("cloth", -18, 1.2)
		Mode.HUSH:
			if finished:
				_finish()
			else:
				poke = 0.25
				_sfx("cloth", -18, 0.9)


func _release() -> void:
	if mode == Mode.TURN:
		goal = roundf((turn + turn_v * 0.16) / 45.0) * 45.0
		want = 0.0


func _key() -> void:
	if mode == Mode.TURN:
		tug = 0.0
		want = minf(want + 0.34, 1.1)
		_sfx("cloth", -14, 0.8 + 0.2 * want)
	elif mode == Mode.HUSH and finished:
		_finish()


func _shift(way: int) -> void:
	if mode == Mode.TURN and absf(goal - turn) < 80.0:
		goal += 45.0 * way
		_sfx("cloth", -17, 1.1)


func _escape() -> void:
	if finished and mode == Mode.HUSH:
		_finish()


# ---------------------------------------------------------------- 走时间

func _step(delta: float) -> void:
	ring = maxf(0.0, ring - delta)
	poke = maxf(0.0, poke - delta)
	feed = minf(1.0, feed + delta / 0.32)
	for i in range(drops.size() - 1, -1, -1):
		var one := drops[i]
		one[0] += one[1] * delta
		one[1] *= exp(-delta * 3.4)
		one[2] -= delta
		if one[2] <= 0.0:
			drops.remove_at(i)
	match mode:
		Mode.LAND:
			_spin(delta)
			if _at(0.34, "land"):
				_sfx("brolly_set", -7)
				_fling(18, 150.0)
			if t > 0.75:
				_go(Mode.TURN)
		Mode.TURN:
			_spin(delta)
			_pull(delta)
			_read(delta)
			_bill(delta)
		Mode.FOLD: _folding()
		Mode.LIE: _falling(delta)
		Mode.HUSH:
			# 这几秒谁也不催，只剩雨声
			if t > 2.6:
				finished = true
	_hand(delta)


## 伞有分量：推一把会多转一点，再荡回来，停在离得最近的一片上。
func _spin(delta: float) -> void:
	var before := turn
	if grab == "cloth":
		var now := (ptr - C).angle()
		var by := rad_to_deg(wrapf(now - last, -PI, PI))
		last = now
		turn += by
		turn_v = lerpf(turn_v, by / maxf(delta, 0.001), 1.0 - exp(-delta * 16.0))
	else:
		turn_v += ((goal - turn) * 82.0 - turn_v * 12.5) * delta
		turn += turn_v * delta
	var at := floori((turn + 22.5) / 45.0)
	if at != click:
		click = at
		_sfx("rib", -17, randf_range(0.92, 1.08))
	wet += absf(turn - before)
	if wet > 26.0 and absf(turn_v) > 90.0:
		wet = 0.0
		_fling(2, 60.0 + absf(turn_v) * 0.35)


## 从伞沿甩出去的水。
func _fling(n: int, fast: float) -> void:
	for i in n:
		var way := Vector2.from_angle(randf_range(-PI, 0.15))
		drops.append([C + way * randf_range(150.0, 192.0), way.rotated(signf(turn_v) * 0.6) * fast * randf_range(0.6, 1.2), randf_range(0.25, 0.6)])


func _off() -> float:
	return turn - roundf(turn / 45.0) * 45.0


func _top() -> int:
	return posmod(-roundi(turn / 45.0), 8)


func _read(delta: float) -> void:
	var still := absf(_off()) < 1.5 and absf(turn_v) < 40.0 and squeeze < 0.05
	read_t = read_t + delta if still else 0.0
	if read_t > 0.08 and not said.has(_top()):
		said[_top()] = said.size()
		_sfx("paper_slide", -20, 1.5)
		if said.size() == case.terms.size():
			known = true
			_sfx("glow", -11)
	if known:
		known_t += delta
		glow = move_toward(glow, 1.0 if known_t > 0.5 else 0.0, delta * 1.8)


## 伞撑着就响。收拢一点它就不响了，一弹开马上补一声。
func _bill(delta: float) -> void:
	if squeeze > 0.14:
		till = 0.22
		return
	till -= delta
	if till <= 0.0:
		_ding()


func _ding() -> void:
	till = 1.5 if known else 2.5
	ring = 0.16
	feed = 0.0
	total += int(case.rate)
	bills.push_front(next_hour)
	bills.resize(mini(bills.size(), 5))
	next_hour = posmod(next_hour + 1, 24)
	_sfx("ding", -7)
	_sfx("print", -19, 1.3)


## 捏住伞柄往下拉。手一松，伞自己弹开。
func _pull(delta: float) -> void:
	tug += delta
	if grab == "crook":
		want = clampf((ptr - press_at).length() / 70.0, 0.0, 1.1)
	elif by_key:
		var hold := false
		for key: Key in GO:
			hold = hold or Input.is_key_pressed(key)
		if hold and tug > 0.2:
			want = minf(want + delta * 1.3, 1.1)
		elif tug > 0.35:
			want = maxf(0.0, want - delta * 2.4)
	elif down and grab == "":
		if tug < 3.0:
			want = minf(want + delta * 1.1, 1.1)      # 手指按着提示不放，也算一直拉
	else:
		want = maxf(0.0, want - delta * 2.4)
	if want > 0.0:
		tried = true
		if grab != "cloth":
			goal = roundf(turn / 45.0) * 45.0
	var aim := want if absf(_off()) < 3.0 else 0.0
	squeeze_v += ((aim - squeeze) * 190.0 - squeeze_v * 19.0) * delta
	squeeze = clampf(squeeze + squeeze_v * delta, 0.0, 1.0)
	if not known and squeeze > 0.62:
		# 还没读完：收到一半，滑套卡不住，「嘭」一下全弹回去
		grab = ""
		want = 0.0
		tug = 9.0
		squeeze_v = -9.0
		_sfx("brolly_open", -7, 1.1)
		_fling(14, 170.0)
	elif known and squeeze > 0.94:
		grab = ""
		_go(Mode.FOLD)


## 伞骨一起往当中倒，布塌进去，兜着的水全泼出来。
func _folding() -> void:
	squeeze = 1.0
	if _at(0.0, "go"):
		_sfx("brolly_close", -5)
	if _at(0.26, "spill"):
		_sfx("splash", -6)
		for i in 34:
			var way := Vector2.from_angle(randf_range(-PI, PI))
			drops.append([C + way * randf_range(12.0, 40.0), way * randf_range(90.0, 330.0), randf_range(0.3, 0.75)])
	spilt = smoothstep(0.26, 0.62, t)
	if t > 0.78:
		_go(Mode.LIE)


func _falling(_delta: float) -> void:
	if _at(0.36, "down"):
		_sfx("brolly_lay", -7)
	if t > 0.7:
		_go(Mode.HUSH)


func _hand(delta: float) -> void:
	pinch = down or squeeze > 0.05
	if mode == Mode.TURN:
		if grab == "crook":
			hand_goal = C + Vector2(-31, 1 + 7.0 * squeeze)      # 手指一直捏在弯把上
		elif not by_key:
			hand_goal = ptr
		elif tug < 0.9 or squeeze > 0.05:
			hand_goal = C + Vector2(-31, 1 + 7.0 * squeeze)
		else:
			# 按左右键：手搭在伞沿上，跟着推过去
			hand_goal = C + Vector2.from_angle(deg_to_rad(196.0 + clampf(turn - goal, -40.0, 40.0))) * 150.0
	else:
		hand_goal = Vector2(hand.x, 330)
	hand = hand.lerp(hand_goal, 1.0 - exp(-delta * (30.0 if down else 11.0)))


func _words() -> String:
	if mode == Mode.TURN:
		if known:
			if known_t > 1.6:
				if tried:
					return I18n.row_text(["Pull all the way  /  hold E", "拉到底  /  按住 E", "Tirer à fond  /  maintenir E"])
				return I18n.row_text(["Pull the handle  /  E", "拉伞柄  /  E", "Tirer le manche  /  E"])
		elif said.size() < 4 or read_t > 4.0:
			return I18n.row_text(["Drag the cloth  /  ←  →   Turn", "拖伞面  /  ←  →   转伞", "Glisser la toile  /  ←  →   Tourner"])
	elif mode == Mode.HUSH and finished:
		return I18n.row_text(["E  Look up", "E  抬头", "E  Lever les yeux"])
	return ""


# ---------------------------------------------------------------- 画

func _paint() -> void:
	draw_texture(KIT.art("table"), Vector2.ZERO)
	if mode in [Mode.LIE, Mode.HUSH, Mode.SHUT]:
		_draw_shut()
	else:
		_draw_open()
	for one in drops:
		var at: Vector2 = one[0].round()
		var long := 3.0 if one[1].length() > 120.0 else 2.0
		draw_rect(Rect2(at, Vector2(2, long)), Color(0.66, 0.78, 0.74, minf(0.8, one[2] * 3.0)))
	if hand.y < 300.0:
		_put("hand", hand - Vector2(20, 11), 1 if pinch else 0)
	draw_texture(KIT.art("pool"), Vector2.ZERO)


func _draw_open() -> void:
	var off := Vector2.ZERO
	if mode == Mode.LAND:
		off.x = roundf(470.0 * pow(1.0 - clampf(t / 0.42, 0.0, 1.0), 3.0))
	if spilt > 0.0:
		_put("spilt", Vector2(60, 110) + Vector2(0, 0), 0, Color(1, 1, 1, spilt))
	var box: Vector2 = KIT.at(info.canopy) + off
	var fifth := int(info.fold.n) / 2
	var stage := -1
	if mode == Mode.FOLD:
		stage = 5 + clampi(int(t / 0.09), 0, fifth - 6)
	elif squeeze > 0.04:
		stage = clampi(int(squeeze * 5.0), 0, 4)
	if stage >= 0:
		_put("fold", box, posmod(roundi(turn / 45.0), 2) * fifth + stage)
	else:
		_put("canopy", box, posmod(roundi(turn / float(info.step)), int(info.canopy.n)))
		_draw_term(box)
	_draw_bill(off)
	_put("crook", C - KIT.at(info.crook) + off + Vector2(0, roundf(7.0 * squeeze)))
	_put("meter", METER + off, 1 if ring > 0.0 else 0)
	_center(WINDOW + off, "%d,%03d" % [total / 1000, total % 1000], Color("c9e2c2"))


## 灯下那片：印着的小字先淡下去，那一句浮上来。
func _draw_term(box: Vector2) -> void:
	var k := smoothstep(0.05, 0.22, read_t)
	if k <= 0.0 or not said.has(_top()):
		return
	_put("leaf", box + KIT.at(info.leaf), posmod(roundi(turn / 45.0), 2), Color(1, 1, 1, k))
	var n: int = said[_top()]
	var all: Array = case.terms[n]
	var lines: Array = all[{"en": 0, "zh": 1, "fr": 2}.get(I18n.lang, 0)]
	for i in lines.size():
		var at := Vector2(C.x, C.y - float(info.rows[i]) + ROW)
		if known and n == case.terms.size() - 1:
			_marker(at - Vector2(roundf(_wide(lines[i]) * 0.5), 0), _wide(lines[i]), glow)
		_center(at, lines[i], Color(INK, k))


## 账单从计价器右边一格一格挤出来，长到桌子外头去。
func _draw_bill(off: Vector2) -> void:
	var size := Vector2(info.seg.cell[0], info.seg.cell[1])
	for i in bills.size():
		var x := SLOT.x + off.x + (i - 1.0 + feed) * size.x
		var from := maxf(x, SLOT.x + off.x - 40.0)
		if from >= 480.0:
			continue
		var cell := KIT.cell(info.seg, bills[i] % 2)
		cell.position.x += from - x
		cell.size.x -= from - x
		draw_texture_rect_region(KIT.art("seg"), Rect2(Vector2(roundf(from), SLOT.y), cell.size), cell)
		if i == 0 and feed < 0.5:
			continue
		var words := "%02d:00" % bills[i]
		if glow > 0.0:
			_marker(Vector2(roundf(x) + 7, SLOT.y + 17), _wide(words), glow)
		_type(Vector2(x + 7, SLOT.y + 17), words, INK)
		_type(Vector2(x + 47, SLOT.y + 17), I18n.row_text(case.unit), INK)


func _draw_shut() -> void:
	_put("spilt", Vector2(60, 110))
	var k := 1.0 if mode != Mode.LIE else clampf(t / 0.42, 0.0, 1.0)
	var i := clampi(int(k * 4.0), 0, 3)
	var slip := (C - TIP) * (1.0 - smoothstep(0.0, 1.0, k))
	var f: float = info.fell[i]
	var at := TIP - KIT.at(info.shut) + slip + Vector2(0, -2.0 * sin(poke / 0.25 * PI))
	# 计价器还夹在伞杆上，黑着
	var clip := TIP + slip + Vector2.from_angle(deg_to_rad(-24.0)) * 222.0 * f
	_put("seg", clip + Vector2(24, -8), 0)
	_put("seg", clip + Vector2(24 + float(info.seg.cell[0]), -8), 1)
	_put("shut", at, i)
	_put("meter", clip - Vector2(35, 30), 2)
