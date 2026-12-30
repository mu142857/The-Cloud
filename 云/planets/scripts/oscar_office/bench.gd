extends Node2D
## 桌面近景：灯底下那一块桌子，凭据摊开，玩家亲手拉、撕、贴、翻。
## 卡费是一条比桌子长得多的纸带，每张小票撕下来一截「99」贴在它底下。前几张自己来，剩下的哗啦啦自动排，
## 纸带跟着往左滚，最后停在尾巴上，空着两截。全程不算数，也没有做错这回事。
## 键盘、鼠标、手指都能从头做到尾。office.gd 用 lay_out() / renew() / slips() 打开，等 done。
signal done

const KIT := preload("res://planets/scripts/oscar_office/kit.gd")
const TAPE_Y := 64.0
const LEFT := 40.0                    # 纸带头在屏上哪儿
const TAIL := 262.0                   # 最后停下来，纸带尾巴在屏上哪儿：台灯正底下
const TOP_RECEIPT := Vector2(44, 168)
const HOME := Vector2(74, 220)        # 最上头那张小票的「99」长在哪儿
const PILE := Vector2(30, 160)
const SCRAPS := Vector2(92, 190)
const CARD := Vector2(172, 170)
const TERMS := Vector2(328, 144)
const COUPON := Vector2(196, 133)
const BEAK := Vector2(244, 7)
const MOUTH := 268.0
const BILL := Vector2(238, 54)
const WAGE := Vector2(132, 54)
const INK := Color("29303a")
const FADED := Color("6d6a5c")
const GREEN := Color("2f4a3c")
const RED := Color("a4503c")

enum Mode {SHUT, THROW, UNROLL, RUN, BACK, TEAR, RUSH, REACH, GAP, RENEW, SLIPS}
enum Bit {REST, PULL, TUG, FREE, HOVER, FLY, LIE}

var play: Callable                    # func(name, db, pitch)
var case := {}
var info: Dictionary
var mode := Mode.SHUT
var t := 0.0
var clock := 0.0
var lift := 1.0                       # 整张桌子从下面升上来，1 = 还在屏幕外头
var shown := false
var unit := 16.0
var long := 1616.0
var out := 8.0                        # 纸带拉开多长
var kick := 0.0
var scroll := 0.0
var end_scroll := 0.0
var pasted := 0
var launched := 0
var gap_t := 0.0
var wait := 0.0
var quick := false
var flights: Array[Vector2] = []      # x 第几截，y 飞了几成
var tossed: Array[Vector2] = []       # 撕剩的小票往旁边扔：x 哪一张，y 几成
var bit := Bit.REST
var bit_at := HOME
var bit_from := HOME
var bit_t := 0.0
var bump := 0.0
var ptr := Vector2(240, 200)
var press_at := Vector2.ZERO
var down := false
var grab := ""
var by_key := true
var hand := Vector2(150, 330)
var hand_goal := Vector2(150, 330)
var pinch := false
var flip := 0.0
var flip_to := 0.0
var flipping := false
var seen_card := false
var glow_cap := 0.0
var glow_limit := 0.0
var mark := -1.0                      # 铅笔写到几成，-1 还没写
var finished := false
var focus := "card"
var nudge := {}                       # 碰了一下的东西还在晃多久
var coupon_in := 0.0                  # 续卡条在不在桌上
var out2 := 0.0
var beak_x := 260.0
var beak_i := 0
var beak_on := false
var wing_at := Vector2(500, 0)
var bill_at := Vector2(520, 54)
var wage_at := Vector2(520, 62)
var last_slap := 0.0
var steps := {}
var only_renew := false               # 从房间里选「续卡」进来的：演完就回去，不用再点一次
var hint := Label.new()


func _ready() -> void:
	info = KIT.data().bench
	unit = float(info.unit)
	long = float(info.long)
	end_scroll = LEFT + long - TAIL
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	hint.theme = UITheme.get_theme()
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hint.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	hint.add_theme_stylebox_override("normal", UITheme.box(Color("#10191fea")))
	hint.add_theme_color_override("font_color", Color("#ffe1a2"))
	hint.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(hint)
	hide()


# ---------------------------------------------------------------- 打开、合上

func lay_out(sheet: Dictionary) -> void:
	case = sheet
	_enter(Mode.THROW)


## 「续卡」：凭据还摊着，续卡条自己接到尾巴上。
func renew() -> void:
	scroll = end_scroll
	flip = 0.0
	flip_to = 0.0
	flipping = false
	only_renew = true
	_enter(Mode.RENEW)


func slips() -> void:
	finished = false
	bill_at = Vector2(520, BILL.y)
	wage_at = Vector2(520, WAGE.y + 8)
	_enter(Mode.SLIPS)


func is_open() -> bool:
	return shown


func _enter(to: Mode) -> void:
	shown = true
	show()
	_go(to)


func _go(to: Mode) -> void:
	mode = to
	t = 0.0
	wait = 0.0
	steps.clear()


func close() -> void:
	shown = false
	grab = ""


func _finish() -> void:
	if mode == Mode.SHUT:
		return
	mode = Mode.SHUT
	done.emit()


func _sfx(name: String, db := -8.0, pitch := 1.0) -> void:
	if play.is_valid():
		play.call(name, db, pitch)


func _at(when: float, key: String) -> bool:
	if t < when or steps.has(key):
		return false
	steps[key] = true
	return true


# ---------------------------------------------------------------- 输入

func handle(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		ptr = event.position
		by_key = false
	elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		ptr = event.position
		by_key = false
		down = event.pressed
		if down:
			_press()
		else:
			_release()
	elif event is InputEventKey and event.pressed and not event.echo:
		by_key = true
		if event.keycode in [KEY_E, KEY_F, KEY_ENTER, KEY_KP_ENTER, KEY_Z, KEY_SPACE]:
			_key()
		elif event.keycode in [KEY_LEFT, KEY_A, KEY_UP, KEY_W]:
			_shift(-1)
		elif event.keycode in [KEY_RIGHT, KEY_D, KEY_DOWN, KEY_S]:
			_shift(1)
		elif event.keycode == KEY_ESCAPE and finished and mode == Mode.GAP:
			_finish()


func _press() -> void:
	press_at = ptr
	# 只有手指的时候，点提示就等于按 E
	if hint.visible and hint.get_rect().grow(4).has_point(ptr):
		_key()
		return
	match mode:
		Mode.UNROLL:
			if Rect2(LEFT + out - 34, TAPE_Y - 18, 68, 68).has_point(ptr):
				grab = "roll"
		Mode.TEAR:
			if bit == Bit.REST and Rect2(TOP_RECEIPT, Vector2(46, 78)).grow(6).has_point(ptr):
				bit = Bit.PULL
				_sfx("paper_slide", -16, 1.3)
			elif bit in [Bit.LIE, Bit.HOVER] and Rect2(bit_at, Vector2(unit, 22)).grow(12).has_point(ptr):
				bit = Bit.FREE
		Mode.RUSH:
			quick = true
		Mode.GAP:
			var on := _under(ptr)
			if on != "":
				focus = on
				_use(on)
			elif finished:
				_finish()
		Mode.SLIPS:
			_key()


func _release() -> void:
	grab = ""
	if mode != Mode.TEAR:
		return
	if bit == Bit.PULL:
		bit = Bit.REST
	elif bit == Bit.FREE:
		var far := (bit_at - _slot(pasted)).abs()
		if far.x < 52.0 and far.y < 60.0:
			_fly()
		else:
			bit = Bit.LIE
			_sfx("paper_slide", -14, 1.5)


func _key() -> void:
	match mode:
		Mode.UNROLL:
			kick += 48.0
		Mode.TEAR:
			if bit == Bit.REST:
				bit = Bit.TUG
				bit_t = 0.0
				_sfx("paper_slide", -16, 1.3)
			elif bit in [Bit.HOVER, Bit.LIE, Bit.FREE]:
				if bit != Bit.HOVER or bit_at.distance_to(_slot(pasted)) > 60.0:
					bit = Bit.HOVER
				if bit_at.distance_to(_slot(pasted)) <= 60.0:
					_fly()
		Mode.RUSH:
			quick = true
		Mode.GAP:
			if focus == "ok" and finished:
				_finish()
			else:
				_use(focus)
		Mode.SLIPS:
			if finished:
				_finish()


func _things() -> Array[String]:
	var all: Array[String] = ["card", "terms"]
	if coupon_in >= 1.0:
		all.append("coupon")
	if finished:
		all.append("ok")
	return all


func _shift(way: int) -> void:
	if mode == Mode.UNROLL and way > 0:
		kick += 24.0
	elif mode == Mode.GAP:
		var all := _things()
		focus = all[posmod(all.find(focus) + way, all.size())]
		_sfx("tick", -16, 1.1)


func _box(name: String) -> Rect2:
	match name:
		"card": return Rect2(CARD, Vector2(124, 80))
		"terms": return Rect2(TERMS, Vector2(134, 116))
		"coupon": return Rect2(COUPON, Vector2(96, 26))
	return Rect2()


func _under(at: Vector2) -> String:
	for name: String in ["coupon", "card", "terms"]:
		if (name != "coupon" or coupon_in >= 1.0) and _box(name).has_point(at):
			return name
	return ""


func _use(name: String) -> void:
	match name:
		"card":
			if not flipping:
				flipping = true
				flip_to = 1.0 - flip_to
				_sfx("card_flip", -6)
		"terms":
			nudge["terms"] = 0.3
			_sfx("paper_slide", -10)
		"coupon":
			_go(Mode.RENEW)


# ---------------------------------------------------------------- 走时间

func _process(delta: float) -> void:
	if not visible or DevWarp.visible:
		return
	clock += delta
	t += delta
	lift = move_toward(lift, 0.0 if shown else 1.0, delta / 0.38)
	position.y = roundf(272.0 * lift * lift * (3.0 - 2.0 * lift))
	if lift >= 1.0 and not shown:
		hide()
		return
	bump = maxf(0.0, bump - delta)
	for name: String in nudge:
		nudge[name] = maxf(0.0, nudge[name] - delta)
	for i in range(tossed.size() - 1, -1, -1):
		tossed[i].y += delta / 0.26
		if tossed[i].y >= 1.0:
			tossed.remove_at(i)
	if flipping:
		flip = move_toward(flip, flip_to, delta / 0.42)
		if flip == flip_to:
			flipping = false
			if not seen_card:
				seen_card = true
				gap_t = 0.0
	glow_cap = move_toward(glow_cap, 1.0 if pasted > 0 else 0.0, delta * 2.2)
	match mode:
		Mode.THROW: _throwing()
		Mode.UNROLL: _unrolling(delta)
		Mode.RUN: _running(delta)
		Mode.BACK: _coming_back()
		Mode.TEAR: _tearing(delta)
		Mode.RUSH: _rushing(delta)
		Mode.REACH: _reaching()
		Mode.GAP: _gap(delta)
		Mode.RENEW: _renewing(delta)
		Mode.SLIPS: _slipping()
	_hand(delta)
	_hint()
	queue_redraw()


## 客户把东西一样一样拍到桌上。
func _throwing() -> void:
	for i in 4:
		if _at(0.42 + i * 0.17, "slap%d" % i):
			_sfx(["paper_slap", "card_set", "paper_slide", "roll_set"][i], -8, 1.0 - i * 0.04)
	if t > 1.35:
		_go(Mode.UNROLL)


func _unrolling(delta: float) -> void:
	var before := out
	if grab == "roll":
		out = maxf(out, minf(ptr.x - LEFT, 196.0))
	if by_key and (Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT)):
		out += 170.0 * delta
	var give := minf(kick, kick * 9.0 * delta + 6.0 * delta)
	kick -= give
	out += give
	if int(out / 26.0) != int(before / 26.0):
		_sfx("roll_tick", -14, 0.9 + out / 600.0)
	if out > 176.0:
		grab = ""
		kick = out
		_go(Mode.RUN)
		_sfx("roll_run", -7)


## 拉过一个头，它自己滚出去了，一直滚到桌子外头很远。
func _running(_delta: float) -> void:
	var k := clampf(t / 2.1, 0.0, 1.0)
	k = k * k * (3.0 - 2.0 * k) * 0.35 + (1.0 - pow(1.0 - k, 2.6)) * 0.65
	out = lerpf(kick, long, k)
	scroll = maxf(0.0, LEFT + out - 338.0)
	if _at(2.1, "stop"):
		_sfx("roll_set", -10, 0.8)
	if t > 2.75:
		_go(Mode.BACK)


func _coming_back() -> void:
	var from := LEFT + long - 338.0
	var k := smoothstep(0.0, 1.0, t / 1.15)
	scroll = from * (1.0 - k)
	if k >= 1.0:
		scroll = 0.0
		_go(Mode.TEAR)


func _slot(i: int) -> Vector2:
	return Vector2(LEFT - scroll + i * unit, TAPE_Y + float(info.tape_h) - 1.0)


func _tearing(delta: float) -> void:
	if pasted >= int(case.by_hand):
		if t > 0.5:
			launched = pasted
			_go(Mode.RUSH)
		return
	bit_t += delta
	match bit:
		Bit.REST:
			bit_at = bit_at.lerp(HOME, 1.0 - exp(-delta * 26.0))
		Bit.PULL:
			# 先是纸被扯住，拽到头才「嚓」一下断开
			var pull := ptr - press_at
			bit_at = HOME + pull.limit_length(28.0) * 0.27 + _shiver(pull.length() / 28.0)
			if pull.length() > 28.0:
				_rip(Bit.FREE)
		Bit.TUG:
			var k := clampf(bit_t / 0.34, 0.0, 1.0)
			bit_at = HOME + Vector2(3, 6) * k * k + _shiver(k)
			if k >= 1.0:
				_rip(Bit.HOVER)
		Bit.FREE:
			bit_at = bit_at.lerp(ptr - Vector2(9, 12), 1.0 - exp(-delta * 26.0))
		Bit.HOVER:
			var over := _slot(pasted) + Vector2(0, 17.0 + 1.5 * sin(clock * 3.0))
			bit_at = bit_at.lerp(over, 1.0 - exp(-delta * 7.5))
		Bit.FLY:
			var k := clampf(bit_t / 0.12, 0.0, 1.0)
			bit_at = bit_from.lerp(_slot(pasted), k * k)
			if k >= 1.0:
				_paste()


func _shiver(k: float) -> Vector2:
	return Vector2.ZERO if k < 0.45 else Vector2(sin(clock * 71.0), cos(clock * 63.0)) * k * 0.9


func _rip(to: Bit) -> void:
	bit = to
	bit_t = 0.0
	_sfx("rip", -4, 0.96 + 0.07 * (pasted % 3))


func _fly() -> void:
	bit = Bit.FLY
	bit_t = 0.0
	bit_from = bit_at


func _paste() -> void:
	tossed.append(Vector2(pasted % 3, 0.0))
	pasted += 1
	bump = 0.14
	bit = Bit.REST
	bit_at = HOME
	t = 0.0
	_sfx("stick", -4, 0.94 + 0.05 * pasted)
	_sfx("card_beep", -20, 1.0)
	if pasted == 1:
		_sfx("glow", -14)


func _rushing(delta: float) -> void:
	var all := int(case.times)
	var pace := delta * (4.0 if quick else 1.0)
	wait -= pace
	while wait <= 0.0 and launched < all:
		flights.append(Vector2(launched, 0.0))
		if launched % 6 == 0:
			tossed.append(Vector2(launched % 3, 0.0))
		launched += 1
		var gone := launched - int(case.by_hand)
		var left := all - launched
		# 越来越快，最后几张又慢下来，好让人看见它停在哪儿
		wait += lerpf(0.17, 0.021, smoothstep(0.0, 13.0, gone)) if left > 5 else lerpf(0.34, 0.06, left / 5.0)
	last_slap -= delta
	for i in range(flights.size() - 1, -1, -1):
		flights[i].y += pace / 0.2
		if flights[i].y >= 1.0:
			pasted = maxi(pasted, int(flights[i].x) + 1)
			flights.remove_at(i)
			bump = 0.09
			if last_slap <= 0.0:
				last_slap = 0.045
				_sfx("stick", -11, 0.95 + 0.35 * pasted / all)
	var want := clampf(LEFT + (launched - 1) * unit - (TAIL - 3.0 * unit), 0.0, end_scroll)
	scroll = lerpf(scroll, want, 1.0 - exp(-pace * 9.0))
	if pasted >= all and flights.is_empty() and absf(scroll - end_scroll) < 0.6:
		scroll = end_scroll
		_go(Mode.REACH)


## 手又往那叠上一摸，没了。
func _reaching() -> void:
	hand_goal = HOME + Vector2(4, 12)
	pinch = t > 0.42 and t < 0.62 or t > 0.86
	if _at(0.45, "pat"):
		_sfx("pat", -13, 1.1)
	if _at(0.88, "pat2"):
		_sfx("pat", -11, 0.95)
	if t > 0.7:
		coupon_in = minf(1.0, coupon_in + get_process_delta_time() / 0.4)
	if _at(0.72, "coupon"):
		_sfx("print", -14, 1.2)
	if t > 1.3:
		coupon_in = 1.0
		focus = "card"
		_go(Mode.GAP)


func _gap(delta: float) -> void:
	coupon_in = minf(1.0, coupon_in + delta / 0.4)
	if not seen_card:
		return
	gap_t += delta
	var was := glow_limit
	glow_limit = move_toward(glow_limit, 1.0 if gap_t > 0.35 else 0.0, delta * 2.2)
	if was == 0.0 and glow_limit > 0.0:
		_sfx("glow", -12, 1.12)
	if gap_t > 1.0 and mark < 0.0:
		mark = 0.0
		_sfx("pencil", -9)
	if mark >= 0.0 and mark < 1.0:
		mark = minf(1.0, mark + delta / 0.75)
		if mark >= 1.0:
			finished = true
			focus = "ok"


## 续卡条自己接到尾巴上，哗啦展开成一条一样长的。底下一截「99」都没有。
## 然后客户的嘴从右边伸进来，把它整条吸回去。这一段一个字都不写。
func _renewing(delta: float) -> void:
	hand_goal = Vector2(hand.x, 330)
	if _at(0.0, "in"):
		coupon_in = 1.0
		out2 = 0.0
		beak_on = false
		beak_x = 260.0
	if _at(0.45, "slide"):
		_sfx("paper_slide", -9, 1.1)
	if _at(0.95, "go"):
		_sfx("roll_run", -6, 1.05)
	if t > 0.95 and t < 3.2:
		coupon_in = 0.0
		var k := clampf((t - 0.95) / 1.7, 0.0, 1.0)
		k = 1.0 - pow(1.0 - k, 2.2)
		out2 = lerpf(20.0, long, k)
		scroll = end_scroll + maxf(0.0, TAIL + out2 - 338.0)
	if _at(2.65, "stop"):
		_sfx("roll_set", -10, 0.75)
	# 静一下。嘴伸进来
	if t > 3.35:
		beak_on = true
		beak_x = 260.0 * pow(1.0 - clampf((t - 3.35) / 0.34, 0.0, 1.0), 2.0)
	var from := end_scroll + TAIL + long - 338.0
	var suck := clampf((t - 4.25) / 1.75, 0.0, 1.0)
	if t > 3.8 and t < 4.25:
		beak_i = 1 if t < 3.92 else 2
	if _at(4.05, "gasp"):
		_sfx("gasp", -3)
	if suck > 0.0 and suck < 1.0:
		var k := suck * suck * (3.0 - 2.0 * suck)
		scroll = lerpf(from, end_scroll, k)
		beak_i = 3 + mini(3, int(suck * 4.4))
	if _at(4.3, "slurp"):
		_sfx("slurp", -4)
	if suck >= 1.0:
		scroll = end_scroll
		out2 = maxf(0.0, minf(out2, 40.0) - 90.0 * delta)
		beak_i = 7 if t < 6.14 else 8 if t < 6.26 else 9 if t < 6.95 else 10 if t < 7.1 else 11
	if _at(6.2, "snap"):
		_sfx("beak_shut", -6)
	if _at(6.92, "gulp"):
		_sfx("gulp", -4)
	if t > 7.4:
		beak_x = 260.0 * pow(clampf((t - 7.4) / 0.4, 0.0, 1.0), 2.0)
	if t > 7.95:
		beak_on = false
		beak_i = 0
		if finished and focus == "coupon":
			focus = "ok"
		if focus == "coupon":
			focus = "card"
		if finished and only_renew:
			_finish()
		else:
			_go(Mode.GAP)


## 客户的翅膀把两张单子放下，又把工资条往上推了两下，对齐。然后谁也不说话。
func _slipping() -> void:
	hand_goal = Vector2(hand.x, 330)
	var a := smoothstep(0.45, 1.05, t)
	bill_at = Vector2(lerpf(520.0, BILL.x, a), BILL.y)
	var b := smoothstep(1.75, 2.35, t)
	var up := 9.0 - 5.0 * smoothstep(3.0, 3.12, t) - 4.0 * smoothstep(3.75, 3.87, t)
	wage_at = Vector2(lerpf(520.0, WAGE.x, b), WAGE.y + up)
	if t < 1.2:
		wing_at = bill_at + Vector2(112, 46)
	elif t < 1.75:
		wing_at = Vector2(BILL.x + 112 + 220.0 * smoothstep(1.2, 1.6, t), BILL.y + 46)
	elif t < 2.45:
		wing_at = wage_at + Vector2(66, 12)
	else:
		var off := smoothstep(4.15, 4.6, t)
		wing_at = Vector2(WAGE.x + 66 + 300.0 * off, WAGE.y + 12 + up + 5.0 * sin(clampf((t - 2.9) / 0.1, 0.0, 1.0) * PI) + 5.0 * sin(clampf((t - 3.65) / 0.1, 0.0, 1.0) * PI))
	for one: Array in [[0.95, "a", "paper_slap", -7.0, 0.9], [2.3, "b", "paper_slap", -9.0, 1.25], [3.0, "c", "paper_slide", -14.0, 1.5], [3.75, "d", "paper_slide", -15.0, 1.7]]:
		if _at(one[0], one[1]):
			_sfx(one[2], one[3], one[4])
	if t > 5.8:
		finished = true


func _hand(delta: float) -> void:
	if mode in [Mode.UNROLL, Mode.TEAR, Mode.GAP]:
		pinch = down or bit in [Bit.PULL, Bit.TUG, Bit.FREE, Bit.HOVER, Bit.FLY] and mode == Mode.TEAR
		if mode == Mode.TEAR and bit != Bit.REST and bit != Bit.LIE:
			hand_goal = bit_at + Vector2(11, 14)
		elif not by_key:
			hand_goal = ptr
		elif mode == Mode.UNROLL:
			hand_goal = Vector2(LEFT + out + 4, TAPE_Y + 22)
			pinch = true
		elif mode == Mode.TEAR:
			hand_goal = HOME + Vector2(12, 16)
		elif focus == "ok" or flipping:
			hand_goal = Vector2(hand.x, 330)
		else:
			hand_goal = _box(focus).end - Vector2(26, 22)
	elif mode != Mode.REACH:
		hand_goal = Vector2(hand.x, 330)
	hand = hand.lerp(hand_goal, 1.0 - exp(-delta * (30.0 if down or bit == Bit.FLY else 11.0)))


func _hint() -> void:
	var words := ""
	match mode:
		Mode.UNROLL: words = I18n.row_text(["→  Pull it open", "→  拉开", "→  Dérouler"])
		Mode.TEAR:
			if pasted < int(case.by_hand):
				if bit in [Bit.REST, Bit.PULL, Bit.TUG]:
					words = I18n.row_text(["Drag  /  E   Tear off", "往外拖  /  E   撕下来", "Glisser  /  E   Détacher"])
				else:
					words = I18n.row_text(["Under the card fee  /  E   Stick", "贴到卡费底下  /  E   贴上", "Sous l'adhésion  /  E   Coller"])
		Mode.RUSH:
			if not quick and t > 0.6:
				words = I18n.row_text(["E  Faster", "E  快一点", "E  Plus vite"])
		Mode.GAP:
			if finished and focus == "ok":
				words = I18n.row_text(["E  Look up", "E  抬头", "E  Lever les yeux"])
			elif focus == "card" or not seen_card:
				words = I18n.row_text(["E  Turn the card over", "E  翻过会员卡", "E  Retourner la carte"])
			else:
				words = I18n.row_text(["←  →   Choose     E  Touch", "←  →   选     E  碰一下", "←  →   Choisir     E  Toucher"])
		Mode.SLIPS:
			if finished:
				words = I18n.row_text(["E  Look up", "E  抬头", "E  Lever les yeux"])
	hint.visible = words != "" and lift < 0.05
	if words != "" and words != hint.text:
		hint.text = words
		hint.size = Vector2(ceilf(_wide(words)) + 20.0, 22)
		hint.position = Vector2(roundf(240 - hint.size.x * 0.5), 4)


# ---------------------------------------------------------------- 画

static func _comma(n: int) -> String:
	return "%d,%03d" % [n / 1000, n % 1000] if n >= 1000 else str(n)


static func _wide(words: String) -> float:
	return UITheme.font().get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x


func _type(at: Vector2, words: String, color: Color) -> void:
	draw_string(UITheme.font(), at.round(), words, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, color)


func _center(at: Vector2, words: String, color: Color) -> void:
	_type(at - Vector2(roundf(_wide(words) * 0.5), 0), words, color)


func _put(name: String, at: Vector2, i := 0, tint := Color.WHITE) -> void:
	var cell := KIT.cell(info[name], i)
	draw_texture_rect_region(KIT.art(name), Rect2(at.round(), cell.size), cell, tint)


## 东西被扔到桌上：从右边滑进来，先快后慢。
func _slide(i: int) -> Vector2:
	if mode != Mode.THROW:
		return Vector2.ZERO
	var k := clampf((t - 0.12 - i * 0.17) / 0.42, 0.0, 1.0)
	return Vector2(460.0 * pow(1.0 - k, 3.0), 0)


func _draw() -> void:
	draw_texture(KIT.art("table"), Vector2.ZERO)
	if mode == Mode.SLIPS or (mode == Mode.SHUT and bill_at.x < 480.0):
		_draw_slips()
	else:
		_draw_papers()
	if beak_on:
		_put("beak", BEAK + Vector2(beak_x, 1.5 * sin(clock * 38.0) if beak_i in [3, 4, 5, 6] else 0.0), beak_i)
	draw_texture(KIT.art("pool"), Vector2.ZERO)


func _draw_papers() -> void:
	var all := int(case.get("times", 99))
	# 撕剩的、还没撕的
	var gone := maxi(pasted, launched)
	if gone > 0:
		_put("scraps", SCRAPS, clampi(int(gone / 14.0) if gone > 6 else (0 if gone < 2 else 1), 0, 5))
	var left := all - gone
	var pile := PILE + _slide(0)
	if left > 0:
		if left > 1:
			_put("stack", pile, clampi(ceili(left / float(all) * 5.0) - 1, 0, 4))
		var torn := mode == Mode.TEAR and bit not in [Bit.REST, Bit.PULL, Bit.TUG]
		_put("receipt", TOP_RECEIPT + _slide(0), gone % 3 + (3 if torn else 0))
	for one in tossed:
		var k := 1.0 - pow(1.0 - one.y, 2.0)
		_put("receipt", TOP_RECEIPT.lerp(SCRAPS + Vector2(34, 6), k) - Vector2(0, 16.0 * sin(k * PI)), int(one.x) + 3, Color(1, 1, 1, 1.0 - smoothstep(0.8, 1.0, one.y)))
	_draw_terms(TERMS + _slide(2) + Vector2(0, -2.0 * sin(float(nudge.get("terms", 0.0)) / 0.3 * PI)))
	if coupon_in > 0.0:
		var at := COUPON + Vector2(0, 26.0 * (1.0 - coupon_in))
		if mode == Mode.RENEW:
			at = at.lerp(Vector2(TAIL - 2.0, TAPE_Y + 2.0), smoothstep(0.35, 0.9, t))
		_put("coupon", at)
		_type(at + Vector2(9, 18), I18n.row_text(case.coupon), Color("3b2c14"))
	_draw_card(CARD + _slide(1))
	_draw_tape()
	if pasted < all or not flights.is_empty():
		for one in flights:
			var k := one.y * one.y * (3.0 - 2.0 * one.y)
			_put("stub", HOME.lerp(_slot(int(one.x)), k) - Vector2(0, 30.0 * sin(k * PI)), int(one.x) % 4)
	if mode == Mode.TEAR and pasted < int(case.by_hand) and bit != Bit.REST:
		if bit in [Bit.FREE, Bit.HOVER, Bit.LIE]:
			draw_rect(Rect2((bit_at + Vector2(3, 5)).round(), Vector2(unit, 20)), Color(0.02, 0.035, 0.04, 0.36))
		_put("stub", bit_at, 0)
	if hand.y < 300.0:
		_put("hand", hand - Vector2(20, 11), 1 if pinch else 0)
	if mode == Mode.GAP and focus != "ok" and not flipping:
		_corners(_box(focus).grow(3))


func _draw_tape() -> void:
	var off := _slide(3).x
	var at := Vector2(LEFT - scroll + off, TAPE_Y)
	var tape: Texture2D = KIT.art("tape")
	var tall := float(info.tape_h) + 4.0
	draw_texture_rect_region(tape, Rect2(at.round(), Vector2(roundf(out), tall)), Rect2(0, 0, roundf(out), tall))
	if out > 96.0:
		_type(at + Vector2(10, 16), I18n.row_text(case.tape), INK)
	if out >= long:
		_type(at + Vector2(long - 40.0, 16), "9,999", INK)
	if mode in [Mode.THROW, Mode.UNROLL, Mode.RUN]:
		var left := 1.0 - out / long
		var size := 0 if left > 0.7 else 1 if left > 0.4 else 2 if left > 0.08 else 3
		if mode != Mode.RUN or t < 2.3:
			_put("roll", at + Vector2(out - 20.0, -2.0), size * 4 + int(out / 9.0) % 4)
	# 贴好的一截一截，只画屏上看得见的
	var first := maxi(0, int((scroll - LEFT) / unit) - 1)
	for i in range(first, mini(pasted, first + 34)):
		_put("stub", _slot(i) + Vector2(0, 1.0 if i == pasted - 1 and bump > 0.0 else 0.0), i % 4)
	# 续的那条接在尾巴后头。嘴张着的时候，过了嘴边的就看不见了
	if out2 > 0.0:
		var from := LEFT + long - scroll
		var stop := from + out2
		if beak_on and t > 4.2:
			stop = minf(stop, MOUTH)
		if stop > from:
			draw_texture_rect_region(tape, Rect2(roundf(from), at.y, roundf(stop - from), tall), Rect2(0, tall, roundf(stop - from), tall))
			if stop - from > 110.0:
				_type(Vector2(from + 14, at.y + 16), I18n.row_text(case.renew), INK)
		if mode == Mode.RENEW and t < 2.8:
			_put("roll", Vector2(from + out2 - 20.0, at.y - 2.0), (0 if out2 < long * 0.4 else 1 if out2 < long * 0.8 else 2) * 4 + int(out2 / 9.0) % 4)
	# 缺口：铅笔括起来，写上还差多少
	if mark > 0.0 and out2 <= 0.0:
		var a := _slot(int(case.times)) + Vector2(1, 3)
		var wide := float(case.fee) / float(case.save) * unit - int(case.times) * unit - 2.0
		var k := clampf(mark / 0.45, 0.0, 1.0)
		var pen := Color("d8d2bd")
		a = a.round()
		draw_rect(Rect2(a.x, a.y - 1.0, 1, roundf(5.0 * minf(1.0, k * 4.0))), pen)
		if k > 0.2:
			var run := roundf(wide * (k - 0.2) / 0.8)
			draw_rect(Rect2(a.x, a.y + 4.0, minf(run, 13.0), 1), pen)
			if run > 13.0:
				draw_rect(Rect2(a.x + 13.0, a.y + 5.0, run - 13.0, 1), pen)
		if k >= 1.0:
			draw_rect(Rect2(a.x + wide - 1.0, a.y - 1.0, 1, 6), pen)
		var words := str(case.gap)
		var shown_n := clampi(int((mark - 0.45) / 0.55 * (words.length() + 0.5)), 0, words.length())
		_type(a + Vector2(roundf((wide - _wide(words)) * 0.5), 19), words.left(shown_n), pen)


func _draw_card(at: Vector2) -> void:
	var i := clampi(int(flip * 6.0), 0, 5)
	_put("card", at + Vector2(0, -4.0 * sin(flip * PI)), i)
	if i != 0:
		return
	var glow := Color("c9e2c2")
	var words := [I18n.row_text(case.saved), _comma(mini(pasted, int(case.times)) * int(case.save))]
	if mode in [Mode.REACH, Mode.GAP, Mode.RENEW]:
		var page: Array = case.pages[int(clock / 1.5) % case.pages.size()]
		words = [I18n.row_text(page[0]), I18n.row_text(page[1])]
	_type(at + Vector2(13, 53), words[0], glow.darkened(0.28))
	_type(at + Vector2(13, 68), words[1], glow)


func _draw_terms(at: Vector2) -> void:
	_put("terms", at)
	_type(at + Vector2(9, 18), I18n.row_text(case.terms), INK)
	for one: Array in [[case.cap, int(info.term_rows[0]), glow_cap], [case.limit, int(info.term_rows[1]), glow_limit]]:
		var y := at.y + float(one[1])
		var k: float = one[2]
		if k > 0.0:
			# 自己亮起来：像荧光笔从左往右抹过去
			var wide := (_wide(I18n.row_text(one[0])) + 8.0) * k
			var tint := Color(0.98, 0.80, 0.34, 0.62 + 0.10 * sin(clock * 3.0))
			for row in 15:
				var from := roundf(at.x + 5.0 + [1, 0, 2, 0, 1][row % 5] * (1.0 if row < 4 or row > 11 else 0.0))
				var to := roundf(at.x + 7.0 + wide - 3.0 * absf(row - 7.0) / 7.0)
				if to > from:
					draw_rect(Rect2(from, y + row - 1.0, to - from, 1), tint)
		_type(Vector2(at.x + 10, y + 12), I18n.row_text(one[0]), INK if k > 0.0 else FADED)


func _corners(box: Rect2) -> void:
	var c := Color("#ffe1a2")
	var n := 6.0
	for x in 2:
		for y in 2:
			var p := box.position + Vector2(box.size.x * x, box.size.y * y)
			p = (p - Vector2(x, y)).round()
			draw_rect(Rect2(p.x if x == 0 else p.x - n + 1.0, p.y, n, 1), c)
			draw_rect(Rect2(p.x, p.y if y == 0 else p.y - n + 1.0, 1, n), c)


func _draw_slips() -> void:
	_put("scraps", Vector2(6, 196), 5)
	_put("bill", bill_at)
	_type(bill_at + Vector2(9, 20), I18n.row_text(case.bill), INK)
	_type(bill_at + Vector2(9, 128), I18n.row_text(case.bill_sum), INK)
	_put("wage", wage_at)
	_type(wage_at + Vector2(9, 20), I18n.row_text(case.wage), INK)
	_type(wage_at + Vector2(9, 45), I18n.row_text(case.wage_sum), INK)
	if wing_at.x < 480.0:
		_put("wing", wing_at - Vector2(4, 0))
