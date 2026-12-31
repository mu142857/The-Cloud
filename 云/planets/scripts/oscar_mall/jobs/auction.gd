extends "res://planets/scripts/oscar_mall/jobs/job.gd"
## 拍卖行：你是抬价的托，举 7 号牌。每举一次价钱往上跳，隔壁座的 3 号只好跟。提成是成交价的百分之二。
## 他越来越舍不得，样子一步步变，变到最后那个样子就是最后一次跟了；再举，东西砸在你手里，没提成，也不扣钱。
## 不举就是收手，等槌子落下来。屏幕上没有条也没有数，只能看他。
## 接口在 job.gd 开头。图由 tools/oscar_jobs/auction_out.py 写，买家每位三十一帧，次序看那里的 BODY。

const STEP := 1.14                    # 每举一次涨到几倍
const THINK := [0.45, 0.6, 0.85, 1.15, 1.5]        # 他越舍不得，想得越久
const REACH := [1.0, 0.9, 0.76, 0.58, 0.42]       # 牌子也越举越低
const RISE := [0.22, 0.26, 0.34, 0.5, 0.7]        # 胳膊抬起来要多久
const FIRST := 8.0                    # 第一单头一次，多等你几秒
const HAMMER := 3.1                   # 平时等几秒落槌
const SEAT := 178.0                   # 买家坐下来之前藏在多低

var no := -1
var who := ""
var lot := 0
var count := 0                        # 他跟了几回
var stay := 5                         # 这回他最多跟几回
var price := 0
var shown_price := ""
var flip := 0.0
var mood := 0
var was := 0
var turn := 1.0                       # 正从 was 变成 mood，走了几成
var seat := SEAT
var jolt := 0.0
var arm := 0.0
var arm_to := 0.0
var arm_sec := 0.3
var mine := 0.0
var mine_to := 0.0
var lean := 0.0
var lean_to := 0.0
var gavel := 0.0
var beak := 0.0
var rise := 0.0                       # 拍品从台子底下升上来多少
var gone := false
var nod := 0.0
var bid := false                      # 这一回他跟了没有


func _name() -> String:
	return "auction"


func pop_at() -> Vector2:
	return Vector2(214, 128)


func _begin() -> void:
	no = -1
	mine = 0.0
	mine_to = 0.0
	hum("amb_crowd", -27.0)
	_next()


# ---------------------------------------------------------------- 一件一件

func _next() -> void:
	no += 1
	count = 0
	mood = 0
	was = 0
	turn = 1.0
	seat = SEAT
	arm = 0.0
	arm_to = 0.0
	mine_to = 0.0
	lean_to = 0.0
	gavel = 0.0
	rise = 0.0
	gone = false
	if no >= rule.orders.size():
		_go_to("bye")
		return
	var order: Dictionary = rule.orders[no]
	who = order.who
	lot = info.things.find(order.lot)
	stay = randi_range(int(order.stay[0]), int(order.stay[1]))
	mood = _left_mood()
	was = mood
	_go_to("in")


## 还能跟几回，决定他现在什么样子。
func _left_mood() -> int:
	return clampi(4 - (stay - count), 0, 4)


func _set_price(to: int) -> void:
	price = to
	flip = 0.16
	sfx("card_flip", -10.0, randf_range(0.95, 1.1))


func _change(to: int) -> void:
	if to == mood:
		return
	was = mood
	mood = to
	turn = 0.0


func _go() -> void:
	if mode == "wait" and t > 0.12:
		mine_to = 1.0
		_go_to("mine")
		sfx("cloth", -14.0, 1.3)


## 点哪儿都算举牌。
func _press() -> void:
	_go()


## 只在头几下提示哪个键。到了该收手的时候不挂着，免得像在催你按。
func _tip() -> String:
	return words_of(rule.tip.bid) if mode == "wait" and count < (3 if no == 0 else 1) else ""


func _step(dt: float, _axis: float, _swing: float) -> void:
	match mode:
		"in":
			_come()
		"wait":
			_wait()
		"mine":
			if _at(0.16, "price"):
				_set_price(snappedi(price * STEP, 50))
				nod = 0.2
			if _at(0.24, "jolt"):                      # 他看见了
				jolt = 0.18
			if t > 0.55:
				mine_to = 0.0
				bid = count < stay
				_go_to("his")
		"his":
			_his_turn()
		"sold":
			_sold()
		"back":
			_back()
		"out":
			seat = SEAT * pow(clampf(t / 0.42, 0.0, 1.0), 1.8)
			rise = minf(rise, 1.0 - smoothstep(0.0, 0.4, t))
			if t > 0.6:
				_next()
		"bye":
			if t > 0.3:
				leave()
	_move(dt)


func _come() -> void:
	seat = SEAT * pow(1.0 - clampf(t / 0.5, 0.0, 1.0), 2.4)
	rise = smoothstep(0.45, 0.95, t)
	if _at(0.45, "seat"):
		sfx("chair_creak", -14.0)
		jolt = 0.12
	if _at(0.5, "price"):
		_set_price(int(rule.orders[no].start))
	if _at(0.7, "lot"):
		say("lot", rule.lot[rule.orders[no].lot], 3.0)
		beak = 1.4
	if _at(1.6, "first"):                             # 开门那一口是他自己叫的
		arm_to = REACH[mini(mood, 4)]
		arm_sec = RISE[mini(mood, 4)]
	if no == 0:
		if _at(2.9, "lean"):
			lean_to = 1.0
		if _at(3.4, "open"):
			says.erase("lot")
			say("heron", rule.heron.open, 2.1)
			beak = 1.6
		if _at(5.6, "straight"):
			lean_to = 0.0
	if t > (6.0 if no == 0 else 2.6):
		_go_to("wait")


## 等你举牌。槌子慢慢抬起来，抬到头就落。
func _wait() -> void:
	var long := FIRST if no == 0 and count == 0 else HAMMER
	if _at(long - 2.2, "ask"):
		say("heron", rule.heron.ask, 1.5)
		beak = 0.7
	gavel = smoothstep(long - 1.5, long - 0.25, t)
	if t > long:
		gavel = 0.0
		sfx("wood_knock", -5.0, 0.9)
		sfx("table_knock", -9.0, 0.8)
		nod = 0.25
		_go_to("sold")


func _his_turn() -> void:
	if not bid:                                      # 不跟了：想很久，牌子往下一放，人松了
		if _at(0.1, "down"):
			arm_to = 0.0
			arm_sec = 0.9
		if _at(1.25, "free"):
			_change(5)
			sfx("lift_brake" if who == "snail" else "pouch", -14.0, 1.1)
		if t > 2.0:
			_go_to("back")
		return
	var think: float = THINK[mini(mood, 4)]
	if _at(0.05, "drop"):
		arm_to = 0.0
		arm_sec = 0.18
	if _at(think, "raise"):
		arm_to = REACH[mini(mood, 4)]
		arm_sec = RISE[mini(mood, 4)]
		sfx("cloth", -15.0, 1.0 - 0.05 * mood)
	if _at(think + RISE[mini(mood, 4)], "price"):
		count += 1
		_set_price(snappedi(price * STEP, 50))
		nod = 0.2
	if _at(think + RISE[mini(mood, 4)] + 0.22, "regret"):       # 举完才心疼
		_change(_left_mood())
		if mood == 4:
			sfx("gasp", -14.0, 1.1)
		elif mood > 1:
			sfx("gulp", -15.0, 1.1)
	if t > think + RISE[mini(mood, 4)] + 0.5:
		_go_to("wait")


func _sold() -> void:
	if _at(0.25, "line"):
		say("heron", rule.heron.sold, 1.8)
		beak = 0.8
		arm_to = 0.0
		arm_sec = 0.4
	if _at(0.9, "take"):
		gone = true
		_change(6)
		sfx("bowl_set", -14.0, 0.9)
	if _at(1.5, "won"):
		say("who", rule.who[who].won, 2.4)
	if _at(1.9, "pay"):
		earn(roundi(price * float(rule.share) / 100.0))
	if t > 4.1:
		_go_to("out")


func _back() -> void:
	if _at(0.0, "lean"):
		lean_to = 1.0
	if _at(0.5, "line"):
		say("heron", rule.heron.back, 2.5)
		beak = 1.8
	if _at(2.0, "sink"):
		sfx("lift_creak", -16.0)
	rise = 1.0 - smoothstep(2.0, 2.7, t)
	if _at(3.1, "straight"):
		lean_to = 0.0
	if t > 3.5:
		_go_to("out")


func _move(dt: float) -> void:
	arm = move_toward(arm, arm_to, dt / arm_sec)
	mine = move_toward(mine, mine_to, dt / 0.16)
	lean = move_toward(lean, lean_to, dt / 0.42)
	turn = minf(1.0, turn + dt / 0.3)
	flip = maxf(0.0, flip - dt)
	jolt = maxf(0.0, jolt - dt)
	nod = maxf(0.0, nod - dt)
	beak = maxf(0.0, beak - dt)
	if flip <= 0.07:
		shown_price = _commas(price)


static func _commas(n: int) -> String:
	var s := str(n)
	return s if s.length() < 4 else s.left(s.length() - 3) + "," + s.substr(s.length() - 3)


# ---------------------------------------------------------------- 画

func _paint() -> void:
	put("bg", 0, 0, 0)
	_paint_board()
	put("stand", 0, 0, 0)
	if rise > 0.0 and not gone:                       # 从台子里升上来，台面以下看不见
		put("thing", lot, 0, roundf(66.0 * (1.0 - rise)), 142.0)
	var talk := 1 if beak > 0.0 and fmod(clock, 0.24) < 0.13 else 0
	var bend := roundi(smoothstep(0.0, 1.0, lean) * 5.0)
	put("heron", 8 + (bend - 1) * 2 + talk if bend > 0 else roundi(gavel * 3.0) * 2 + talk, 0, 0)
	put("throne", 0, 0, 0)
	if mode != "bye":
		var y := roundf(seat) + (3.0 if jolt > 0.09 else 1.0 if jolt > 0.0 else 0.0) + (1.0 if sin(clock * (2.4 + 1.2 * mood)) > 0.5 else 0.0)
		put(who, _pose(), 0, y)
		if mood < 5:
			var shake := roundf(sin(clock * 31.0) * 0.8) if mood > 2 and arm > 0.1 else 0.0
			put(who + "_bid", clampi(roundi(arm * 8.0), 0, 8), shake, y)
	put("chairs", 0, 0, 0)
	put("heads", 0, 0, 4.0 - (2.0 if nod > 0.0 else 0.0))
	put("mine", roundi(smoothstep(0.0, 1.0, mine) * 6.0), 0, 0)
	if says.has("lot"):
		_plate(says.lot[0], 154, 226, Color("#ffe6b8"), 300.0)
	if says.has("heron"):
		if lean > 0.4:
			_plate(says.heron[0], 176, 226)
		else:
			_plate(says.heron[0], 112, 8)
	if says.has("who"):
		_plate(says.who[0], 376, 44)


## 买家现在哪一帧。变样子的时候走两张过渡的，手上的动作一下一下，隔几秒眨一次眼。
func _pose() -> int:
	if turn < 1.0:
		var u := 0 if turn < 0.5 else 1
		if mood == was + 1 and mood >= 2 and mood <= 4:
			return 21 + (was - 1) * 2 + u
		if mood > 4:
			return 27 + (mood - 5) * 2 + u
	if fmod(clock + no * 0.7, 3.3) < 0.11:
		return mood * 3 + 2
	return mood * 3 + (1 if fmod(clock, 0.72) < 0.3 else 0)


func _paint_board() -> void:
	var words := shown_price if shown_price != "" else "000"
	var n := words.length()
	put("board", 0 if n <= 3 else 1 if n <= 5 else 2, 0, 0)
	var next := _commas(price)
	for i in n:
		var c := words[i]
		var card := 10 if c == "," else int(c)
		if flip > 0.0 and c != "," and (next.length() != n or next[i] != c or flip <= 0.07):
			card = 11
		put("digit", card, 288.0 - n * 19.0 - 6.0 + i * 19.0, 42.0)
