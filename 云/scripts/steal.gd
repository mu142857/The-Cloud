extends Control
## 偷窃（主机制最小原型，12-09）。设计见 docs/小偷玩法_设计.md。
## 作者 12-09：「会有任务的立绘在最上方，然后中间是游戏区域，左边和右边或许有空间去放置一些道具和其他的状态栏」
##           「游戏转场动画就是一个拉链被拉开，然后游戏画面从下面平移上去，包括了立绘和游戏画面，在一个纯黑背景里面」
##           玩法像黄金矿工：倒计时、墙壁反弹、激光瞄准、注意力条（先把注意力引开，再偷）。自由瞄准。
##
## 画面（480×270）：
##   上：目标立绘（现在是占位小人）+ 「走神」条。
##   中：背包里面（游戏区）。钩爪从包口（上边正中）射出，碰墙、碰隔层会反弹，碰到东西就抓住往回收。
##   左：道具（石子、露脸）。右：倒计时、被发现次数、偷到的东西。
##
## 规则：
##   - 走神条：越满越没在看包。会自己慢慢掉；石子 +0.55；露脸直接满，并且 3 秒不掉（一个目标只能用一次）。
##     目标自己也会隔 7～12 秒走一次神（手机响、有人喊）：玩家可以等机会。
##   - 钩爪在包里、走神条又低于 SAFE（虚线）时，头上的「!」开始涨，涨满 0.5 秒 = 被发现：
##     手上的东西掉回原处，钩爪弹回，被发现 +1。三次 = 对方拉上拉链走人（这一轮结束，不是 Game Over）。
##   - 东西越重收得越慢（黄金矿工）。值多少是隐藏的，结算时只给测试看。
##   - 60 秒倒计时；时间到 / 偷光 / 被发现三次都结束。
##
## 操作：鼠标瞄准、左键发射；或 ←→ / A D 瞄准、空格发射。1 石子，2 露脸（也能点左边的按钮）。
##       结算画面按 R / 空格 / 左键 再来一次。L：激光画全路线（测试用，正式版只画到第一次反弹后一小段）。
## 单独试玩：scenes/steal_test.tscn（scripts/steal_test.gd）。
##
## 还没在引擎里跑过（写的时候容器里没有 Godot）：第一次打开先看有没有报错。

signal finished

# ---------------------------------------------------------------- 版面
const PORTRAIT := Rect2(92, 4, 296, 74)
const AREA := Rect2(92, 84, 296, 180)
const LEFT := Rect2(4, 84, 84, 180)
const RIGHT := Rect2(392, 84, 84, 180)
const ORIGIN := Vector2(240, 89)
const BTN_PEBBLE := Rect2(8, 90, 76, 40)
const BTN_FACE := Rect2(8, 136, 76, 40)
const BAR := Rect2(300, 34, 80, 8)

# ---------------------------------------------------------------- 数值
const TIME_LIMIT := 60.0
const HOOK_OUT := 360.0        # 射出去的速度（像素 / 秒）
const HOOK_EMPTY := 460.0      # 空钩收回
const PULL_BASE := 300.0       # 抓着重量 1 的东西收回的速度；重量 w：PULL_BASE / (1 + PULL_K·(w-1))
const PULL_K := 0.55
const MAX_LEN := 560.0         # 钩绳最长
const MAX_BOUNCE := 3          # 最多反弹几次，再多就收回
const HOOK_R := 3.0
const STEP := 1.5              # 每一小步走多远（碰撞检测）
const AIM_MIN := 0.1396263     # 8°（只能往包里打：右下 8° 到左下 172°）
const AIM_MAX := 3.0019663     # 172°
const AIM_KEY_SPEED := 1.5707963   # 键盘瞄准 90° / 秒
const LASER_TAIL := 24.0       # 激光过了第一次反弹以后再画多长

const DECAY := 0.10            # 走神条每秒掉多少
const SAFE := 0.35             # 低于这条线，对方在看包
const NOTICE_SEC := 0.5        # 「!」涨满要多久
const PEBBLE_GAIN := 0.55
const PEBBLES := 4
const FACE_HOLD := 3.0
const STRIKES := 3
const EVENT_MIN := 7.0
const EVENT_MAX := 12.0
const EVENT_GAIN := 0.6

# 包里的隔层（钩爪会弹开）：右下一道竖隔层把宝石挡在后面，得借右墙反弹；左边一块横板压着钥匙。
const DIVIDERS := [Rect2(312, 175, 5, 89), Rect2(104, 190, 64, 5)]

# id、名字（英 / 中 / 法）、重量 1～5、隐藏价值 1～5、碰撞半径、位置、颜色
const ITEMS := [
	{"id": "watch", "name": ["Watch", "金表", "Montre"], "w": 1, "v": 4, "r": 6.0, "pos": Vector2(196, 150), "c": Color("#e0b850")},
	{"id": "water", "name": ["Water", "水瓶", "Eau"], "w": 3, "v": 2, "r": 9.0, "pos": Vector2(262, 214), "c": Color("#6fa8c8")},
	{"id": "book", "name": ["Book", "旧书", "Livre"], "w": 2, "v": 3, "r": 8.0, "pos": Vector2(200, 246), "c": Color("#9a6e4a")},
	{"id": "gem", "name": ["Gem", "宝石", "Gemme"], "w": 1, "v": 5, "r": 5.0, "pos": Vector2(356, 246), "c": Color("#7fe0d8")},
	{"id": "can", "name": ["Can", "罐头", "Conserve"], "w": 4, "v": 2, "r": 10.0, "pos": Vector2(330, 128), "c": Color("#9aa3a8")},
	{"id": "key", "name": ["Key", "钥匙", "Clé"], "w": 1, "v": 1, "r": 5.0, "pos": Vector2(130, 208), "c": Color("#c8b070")},
]

const TXT := {
	"mark": ["Vendor", "摊主", "Marchand"],
	"distracted": ["Distracted", "走神", "Distrait"],
	"pebble": ["Pebble", "石子", "Caillou"],
	"face": ["Show face", "露脸", "Visage"],
	"used": ["used", "用过了", "utilisé"],
	"loot": ["Stolen", "偷到", "Volé"],
	"caught": ["Spotted!", "被发现了！", "Repéré !"],
	"ugh": ["Ugh!", "呕——", "Beurk !"],
	"plink": ["plink", "啪嗒", "plic"],
	"phone": ["*phone buzzes*", "（手机响了）", "*le téléphone vibre*"],
	"shout": ["*someone shouts*", "（有人在喊）", "*quelqu'un crie*"],
	"end_time": ["Time's up", "时间到", "Temps écoulé"],
	"end_caught": ["The vendor zipped the bag and left", "摊主拉上拉链走了", "Le marchand a fermé son sac"],
	"end_all": ["Cleaned out", "偷光了", "Tout est pris"],
	"nothing": ["(nothing)", "（什么都没偷到）", "(rien)"],
	"value": ["hidden value (test only): %d", "隐藏价值（测试用）：%d", "valeur cachée (test) : %d"],
	"again": ["R: again", "R 再来一次", "R : recommencer"],
	"help": ["mouse aim · click fire", "鼠标瞄准 · 左键发射", "souris viser · clic tirer"],
}

const C_BG := Color("#0b0b0e")         # 作者要「纯黑背景」；项目硬规矩不用纯黑，取一个看起来是黑的深色
const C_PANEL := Color("#16161c")
const C_EDGE := Color("#2c2c36")
const C_BAG := Color("#3a2e3a")
const C_BAG_LINE := Color("#463846")
const C_TEXT := Color("#dfe8e2")
const C_DIM := Color("#8fa69a")
const C_LASER := Color("#ff5a5a")
const C_WARN := Color("#e86050")
const C_OK := Color("#7fc49a")
const C_ROPE := Color("#c8c0b0")

# ---------------------------------------------------------------- 状态
var mode := "idle"            # zip_in / slide_in / play / slide_out / zip_out / result
var _auto := false            # steal_test.gd --auto：自己玩，给 QA 用
var _font: Font
var _phase_t := 0.0
var _oy := 270.0              # 画面往下错开多少（滑入 / 滑出）
var _zip := 0.0               # 拉链拉开到哪（0～1）
var _spread := 0.0            # 拉开后两排齿往上下分开多远

var _items: Array = []
var _time := TIME_LIMIT
var _attn := 0.0              # 走神条
var _notice := 0.0
var _strikes := 0
var _pebbles := PEBBLES
var _face_used := false
var _face_t := 0.0
var _event_t := 9.0
var _look := 0.0              # 立绘眼睛往哪看（-1 左，1 右，0 看包）
var _loot: Array = []
var _end := ""

var _aim := PI / 2.0
var _mouse_aim := true
var _show_full := false
var _hook := "idle"           # idle / out / back
var _tip := ORIGIN
var _dir := Vector2.DOWN
var _path: Array = []         # 起点 + 每个反弹点（收回时倒着走）
var _len := 0.0
var _bounces := 0
var _held := -1
var _floats: Array = []       # {s, p, t, c}
var _t := 0.0


func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	_font = UITheme.font()


## 单独试玩入口
func start_standalone() -> void:
	_new_round()


func _tx(k: String) -> String:
	return I18n.row_text(TXT[k])


func _new_round() -> void:
	_items.clear()
	for it in ITEMS:
		var d: Dictionary = (it as Dictionary).duplicate()
		d["taken"] = false
		_items.append(d)
	_time = TIME_LIMIT
	_attn = 0.0
	_notice = 0.0
	_strikes = 0
	_pebbles = PEBBLES
	_face_used = false
	_face_t = 0.0
	_event_t = randf_range(EVENT_MIN, EVENT_MAX)
	_look = 0.0
	_loot.clear()
	_end = ""
	_floats.clear()
	_reset_hook()
	_set_mode("zip_in")
	_sfx("wire_scrape")


func _set_mode(m: String) -> void:
	mode = m
	_phase_t = 0.0


func _reset_hook() -> void:
	_hook = "idle"
	_tip = ORIGIN
	_path = [ORIGIN]
	_len = 0.0
	_bounces = 0
	_held = -1


# ================================================================ 每帧
func _process(delta: float) -> void:
	if _font == null or mode == "idle":
		return
	_t += delta
	_phase_t += delta
	for f in _floats:
		f["t"] += delta
	_floats = _floats.filter(func(f): return f["t"] < 1.2)
	match mode:
		"zip_in":       # 拉链从左拉到右（0.7 秒）
			_zip = _ease(_phase_t / 0.7)
			_spread = 0.0
			_oy = 270.0
			if _phase_t >= 0.7:
				_set_mode("slide_in")
		"slide_in":     # 两排齿往上下散开，立绘和游戏区从下面滑上来（0.45 秒）
			var k := _ease(_phase_t / 0.45)
			_zip = 1.0
			_spread = k
			_oy = 270.0 * (1.0 - k)
			if _phase_t >= 0.45:
				_oy = 0.0
				_set_mode("play")
		"play":
			_play_tick(delta)
		"slide_out":
			var k2 := _ease(_phase_t / 0.4)
			_oy = 270.0 * k2
			_spread = 1.0 - k2
			if _phase_t >= 0.4:
				_set_mode("zip_out")
				_sfx("wire_scrape")
		"zip_out":      # 拉链从右拉回左
			_spread = 0.0
			_zip = 1.0 - _ease(_phase_t / 0.6)
			if _phase_t >= 0.6:
				_set_mode("result")
				finished.emit()
	queue_redraw()


func _ease(x: float) -> float:
	var c := clampf(x, 0.0, 1.0)
	return 1.0 - pow(1.0 - c, 3.0)


func _play_tick(dt: float) -> void:
	_time -= dt
	if _auto:
		_auto_tick()
	# 瞄准（键盘）
	var turn := 0.0
	if Input.is_key_pressed(KEY_LEFT) or Input.is_key_pressed(KEY_A):
		turn += 1.0        # 角度从右下（0）往左下（PI）走：← 让钩子往左
	if Input.is_key_pressed(KEY_RIGHT) or Input.is_key_pressed(KEY_D):
		turn -= 1.0
	if turn != 0.0:
		_mouse_aim = false
		_aim = clampf(_aim + turn * AIM_KEY_SPEED * dt, AIM_MIN, AIM_MAX)
	elif _mouse_aim and not _auto:
		_aim_at(get_local_mouse_position())
	# 走神条
	if _face_t > 0.0:
		_face_t -= dt
		_attn = 1.0
	else:
		_attn = maxf(0.0, _attn - DECAY * dt)
	_event_t -= dt
	if _event_t <= 0.0:
		_event_t = randf_range(EVENT_MIN, EVENT_MAX)
		_attn = minf(1.0, _attn + EVENT_GAIN)
		_look = 1.0 if randf() < 0.5 else -1.0
		var phone := randf() < 0.5
		_float(_tx("phone" if phone else "shout"), Vector2(PORTRAIT.position.x + 60, 60), C_DIM)
		_sfx("phone_buzz" if phone else "bell_soft")
	if _attn < SAFE:
		_look = move_toward(_look, 0.0, dt * 3.0)
	# 被发现
	if _hook != "idle" and _attn < SAFE:
		_notice += dt
		if _notice >= NOTICE_SEC:
			_caught()
	else:
		_notice = maxf(0.0, _notice - dt * 2.0)
	_hook_tick(dt)
	if _time <= 0.0:
		_time = 0.0
		_finish("end_time")
	elif _items.all(func(it): return it["taken"]) and _hook == "idle":
		_finish("end_all")


func _finish(why: String) -> void:
	if mode != "play":
		return
	_end = why
	_reset_hook()
	_set_mode("slide_out")
	_sfx("kitchen_timer" if why == "end_time" else "hatch_close")


func _caught() -> void:
	_notice = 0.0
	_strikes += 1
	_attn = 0.0
	_face_t = 0.0
	_look = 0.0
	if _held >= 0:
		_items[_held]["pos"] = ITEMS[_held]["pos"]      # 掉回原处
	_reset_hook()
	_float(_tx("caught"), ORIGIN + Vector2(0, 20), C_WARN)
	_sfx("nav_alert")
	if _strikes >= STRIKES:
		_finish("end_caught")


# ================================================================ 钩爪
func _aim_at(p: Vector2) -> void:
	var v := p - ORIGIN
	if v.length() < 2.0:
		return
	var a := atan2(v.y, v.x)
	if a < 0.0:                   # 指到包口上面：贴到最近的一边
		a = AIM_MIN if a > -PI / 2.0 else AIM_MAX
	_aim = clampf(a, AIM_MIN, AIM_MAX)


func _fire() -> void:
	if mode != "play" or _hook != "idle":
		return
	_reset_hook()
	_hook = "out"
	_dir = Vector2.from_angle(_aim)
	_sfx("rope_throw")


func _hook_tick(dt: float) -> void:
	match _hook:
		"out":
			var dist := HOOK_OUT * dt
			while dist > 0.0 and _hook == "out":
				var s := minf(STEP, dist)
				dist -= s
				var r: Array = _advance(_tip, _dir, s)
				_tip = r[0]
				_dir = r[1]
				_len += s
				if r[2]:
					_path.append(_tip)
					_bounces += 1
					_sfx("small_click")
					if _bounces > MAX_BOUNCE:
						_hook = "back"
				var hit := _hit_item(_tip)
				if hit >= 0:
					_held = hit
					_hook = "back"
					_sfx("pickup")
				elif _len >= MAX_LEN:
					_hook = "back"
		"back":
			var speed := HOOK_EMPTY
			if _held >= 0:
				speed = PULL_BASE / (1.0 + PULL_K * float(int(_items[_held]["w"]) - 1))
			var d2 := speed * dt
			while d2 > 0.0 and _hook == "back":
				var target: Vector2 = _path[_path.size() - 1]
				var gap := _tip.distance_to(target)
				if gap <= d2:
					_tip = target
					d2 -= gap
					if _path.size() <= 1:
						_hook_home()
					else:
						_path.pop_back()
				else:
					_tip += (target - _tip) / gap * d2
					d2 = 0.0
			if _held >= 0:
				_items[_held]["pos"] = _tip


func _hook_home() -> void:
	if _held >= 0:
		var it: Dictionary = _items[_held]
		it["taken"] = true
		_loot.append(_held)
		_float("+ " + I18n.row_text(it["name"]), ORIGIN + Vector2(0, -8), C_OK)
		_sfx("drop_in")
	_reset_hook()


## 走一小步：碰包壁、碰隔层就反弹。返回 [新位置, 新方向, 这一步有没有反弹]
func _advance(p: Vector2, d: Vector2, s: float) -> Array:
	var np := p + d * s
	var bounced := false
	var lo := AREA.position + Vector2(HOOK_R, HOOK_R)
	var hi := AREA.end - Vector2(HOOK_R, HOOK_R)
	if np.x < lo.x:
		np.x = lo.x + (lo.x - np.x)
		d.x = absf(d.x)
		bounced = true
	elif np.x > hi.x:
		np.x = hi.x - (np.x - hi.x)
		d.x = -absf(d.x)
		bounced = true
	if np.y > hi.y:
		np.y = hi.y - (np.y - hi.y)
		d.y = -absf(d.y)
		bounced = true
	elif np.y < lo.y:
		np.y = lo.y + (lo.y - np.y)
		d.y = absf(d.y)
		bounced = true
	for rr in DIVIDERS:
		var e: Rect2 = (rr as Rect2).grow(HOOK_R)
		if e.has_point(np):
			if p.x <= e.position.x or p.x >= e.end.x:
				d.x = -d.x
			else:
				d.y = -d.y
			np = p
			bounced = true
	return [np, d, bounced]


func _hit_item(p: Vector2) -> int:
	for i in _items.size():
		var it: Dictionary = _items[i]
		if it["taken"] or i == _held:
			continue
		if p.distance_to(it["pos"]) <= float(it["r"]) + HOOK_R:
			return i
	return -1


## 沿瞄准方向模拟一遍。limit_bounce 次反弹以后再走 tail 就停（预览）；
## 返回 {"pts": 折线, "hit": 碰到的东西（-1 没碰到）}
func _trace(dir: Vector2, limit_bounce: int, tail: float) -> Dictionary:
	var p := ORIGIN
	var d := dir
	var pts: Array = [ORIGIN]
	var length := 0.0
	var b := 0
	var left := tail
	while length < MAX_LEN:
		var r: Array = _advance(p, d, STEP * 2.0)
		p = r[0]
		d = r[1]
		length += STEP * 2.0
		if r[2]:
			pts.append(p)
			b += 1
			if b > MAX_BOUNCE:
				break
		if b >= limit_bounce:
			left -= STEP * 2.0
			if left <= 0.0:
				break
		var h := _hit_item(p)
		if h >= 0:
			pts.append(p)
			return {"pts": pts, "hit": h}
	pts.append(p)
	return {"pts": pts, "hit": -1}


# ================================================================ 道具
func _use_pebble() -> void:
	if mode != "play" or _pebbles <= 0:
		return
	_pebbles -= 1
	_attn = minf(1.0, _attn + PEBBLE_GAIN)
	_look = 1.0 if randf() < 0.5 else -1.0
	var side := PORTRAIT.position.x + 30.0 if _look < 0.0 else PORTRAIT.end.x - 30.0
	_float(_tx("plink"), Vector2(side, 20), C_DIM)
	_sfx("pebbles")


func _use_face() -> void:
	if mode != "play" or _face_used:
		return
	_face_used = true
	_face_t = FACE_HOLD
	_attn = 1.0
	_look = -1.0
	_float(_tx("ugh"), Vector2(240, 12), C_WARN)
	_sfx("sigh")


# ================================================================ 自动玩（QA）
func _auto_tick() -> void:
	if _hook != "idle":
		return
	if _attn < SAFE + 0.15:
		if _pebbles > 0:
			_use_pebble()
		elif not _face_used:
			_use_face()
		return
	# 找一个打得到、性价比最好的
	var best := -1.0
	var best_a := -1.0
	var a := AIM_MIN
	while a <= AIM_MAX:
		var tr: Dictionary = _trace(Vector2.from_angle(a), MAX_BOUNCE + 1, 0.0)
		var h: int = tr["hit"]
		if h >= 0:
			var it: Dictionary = _items[h]
			var score := float(it["v"]) / float(it["w"])
			if score > best:
				best = score
				best_a = a
		a += deg_to_rad(1.0)
	if best_a >= 0.0 and _attn > 0.6:
		_aim = best_a
		_fire()


# ================================================================ 输入
func _gui_input(event: InputEvent) -> void:
	if _auto:
		return
	var mm := event as InputEventMouseMotion
	if mm != null:
		_mouse_aim = true
		return
	var mb := event as InputEventMouseButton
	if mb != null and mb.pressed and mb.button_index == MOUSE_BUTTON_LEFT:
		var p := get_local_mouse_position()
		if mode == "result":
			_new_round()
		elif mode == "play":
			if BTN_PEBBLE.has_point(p):
				_use_pebble()
			elif BTN_FACE.has_point(p):
				_use_face()
			elif AREA.has_point(p):
				_aim_at(p)
				_fire()
		accept_event()


func _unhandled_key_input(event: InputEvent) -> void:
	if _auto:
		return
	var ke := event as InputEventKey
	if ke == null or not ke.pressed or ke.echo:
		return
	match ke.keycode:
		KEY_SPACE:
			if mode == "result":
				_new_round()
			else:
				_fire()
		KEY_R:
			if mode == "result":
				_new_round()
		KEY_1, KEY_KP_1:
			_use_pebble()
		KEY_2, KEY_KP_2:
			_use_face()
		KEY_L:
			_show_full = not _show_full


# ================================================================ 声音（先借项目里现成的，拉链声要补）
func _sfx(n: String) -> void:
	var path := "res://audio/sfx/%s.wav" % n
	if not ResourceLoader.exists(path):
		return
	var a := AudioStreamPlayer.new()
	a.stream = load(path)
	a.bus = "SFX" if AudioServer.get_bus_index("SFX") >= 0 else "Master"
	a.volume_db = -6.0
	add_child(a)
	a.play()
	a.finished.connect(a.queue_free)


func _float(s: String, p: Vector2, c: Color) -> void:
	_floats.append({"s": s, "p": p, "t": 0.0, "c": c})


# ================================================================ 画
func _draw() -> void:
	if _font == null:
		return
	draw_rect(Rect2(0, 0, 480, 270), C_BG)
	if mode == "result":
		_draw_result()
		return
	if mode == "zip_in" or mode == "slide_in" or mode == "slide_out" or mode == "zip_out":
		_draw_zipper()
	if _oy < 270.0:
		draw_set_transform(Vector2(0, round(_oy)))
		_draw_portrait()
		_draw_bag()
		_draw_left()
		_draw_right()
		for f in _floats:
			var k: float = f["t"] / 1.2
			var c: Color = f["c"]
			c.a = 1.0 - k
			_text(f["s"], f["p"] - Vector2(0, 10.0 * k), c, HORIZONTAL_ALIGNMENT_CENTER)
		draw_set_transform(Vector2.ZERO)


## 拉链：一排齿，拉头从左往右走，走过的地方两排齿上下分开；滑入时两排齿一直往外散
func _draw_zipper() -> void:
	var y := 135.0
	var x0 := 30.0
	var x1 := 450.0
	var sx := lerpf(x0, x1, _zip)
	var tape := Color("#2a2a32")
	var tooth := Color("#a8a8b0")
	var spread := _spread * 160.0
	var x := x0
	var i := 0
	while x <= x1:
		var g := 0.0
		if x < sx:
			g = minf(12.0, (sx - x) * 0.12) + spread
		var up := i % 2 == 0
		var ty := y - 3.0 - g if up else y + g
		draw_rect(Rect2(x, (y - 7.0 - g) if up else (y + 3.0 + g), 4, 4), tape)
		draw_rect(Rect2(x, ty, 3, 3), tooth)
		x += 3.0
		i += 1
	# 拉头
	if _spread < 0.05:
		draw_rect(Rect2(sx - 4, y - 6, 9, 12), Color("#c8c8d0"))
		draw_rect(Rect2(sx + 5, y - 2, 7, 4), Color("#8a8a94"))


func _draw_portrait() -> void:
	draw_rect(PORTRAIT, C_PANEL)
	draw_rect(PORTRAIT, C_EDGE, false, 1.0)
	_text(_tx("mark"), PORTRAIT.position + Vector2(8, 6), C_DIM, HORIZONTAL_ALIGNMENT_LEFT)
	# 占位小人：头、肩膀、眼睛（看包时眼睛往下，走神时往两边）
	var c := Vector2(240, 44)
	var skin := Color("#8c7a6c")
	draw_rect(Rect2(c.x - 30, c.y + 18, 60, 16), Color("#4a4a5a"))     # 肩膀
	draw_circle(c, 20, skin)
	var watching := _attn < SAFE
	var ey := 3.0 if watching else -1.0
	var ex := _look * 4.0
	for s in [-8.0, 8.0]:
		draw_rect(Rect2(c.x + s - 3, c.y - 3, 7, 6), Color("#e6ddd0"))
		draw_rect(Rect2(c.x + s - 1 + ex * 0.5, c.y - 2 + ey * 0.5, 3, 3), Color("#2a2420"))
	if _face_t > 0.0:      # 被丑到了：嘴扭成波浪
		for k in 5:
			draw_rect(Rect2(c.x - 7 + k * 3, c.y + 9 + (k % 2) * 2, 3, 2), Color("#3a2a28"))
	else:
		draw_rect(Rect2(c.x - 5, c.y + 10, 10, 2), Color("#3a2a28"))
	# 头上的「!」：涨到满就是被发现
	if _notice > 0.0:
		var k2 := clampf(_notice / NOTICE_SEC, 0.0, 1.0)
		var h := 4.0 + 10.0 * k2
		var wc := C_WARN
		wc.a = 0.4 + 0.6 * k2
		draw_rect(Rect2(c.x + 24, c.y - 18 - h, 3, h), wc)
		draw_rect(Rect2(c.x + 24, c.y - 15, 3, 3), wc)
	# 走神条
	_text(_tx("distracted"), Vector2(BAR.position.x, BAR.position.y - 18), C_DIM, HORIZONTAL_ALIGNMENT_LEFT)
	draw_rect(BAR, Color("#26262e"))
	var fill := Rect2(BAR.position, Vector2(BAR.size.x * _attn, BAR.size.y))
	draw_rect(fill, C_OK if _attn >= SAFE else C_WARN)
	var sx := BAR.position.x + BAR.size.x * SAFE
	var yy := BAR.position.y - 2.0
	while yy < BAR.end.y + 2.0:
		draw_rect(Rect2(sx, yy, 1, 1), C_TEXT)
		yy += 2.0


func _draw_bag() -> void:
	draw_rect(AREA, C_BAG)
	var y := AREA.position.y + 6.0
	while y < AREA.end.y:          # 布纹
		draw_rect(Rect2(AREA.position.x, y, AREA.size.x, 1), C_BAG_LINE)
		y += 9.0
	draw_rect(AREA, C_EDGE, false, 1.0)
	# 包口：上边一排拉开的拉链齿，中间是开口
	var x := AREA.position.x
	while x < AREA.end.x:
		if absf(x - ORIGIN.x) > 14.0:
			draw_rect(Rect2(x, AREA.position.y - 3, 3, 3), Color("#a8a8b0"))
		x += 4.0
	for rr in DIVIDERS:
		draw_rect(rr, Color("#5a4a58"))
	for i in _items.size():
		var it: Dictionary = _items[i]
		if it["taken"]:
			continue
		_draw_item(it)
	# 激光
	if _hook == "idle" and mode == "play":
		var tr: Dictionary = _trace(Vector2.from_angle(_aim), MAX_BOUNCE + 1 if _show_full else 1, 0.0 if _show_full else LASER_TAIL)
		var pts: Array = tr["pts"]
		for k in range(pts.size() - 1):
			var lc := C_LASER
			lc.a = 0.75 if k == 0 else (0.45 if _show_full else 0.3)
			draw_line(pts[k], pts[k + 1], lc, 1.0)
		if int(tr["hit"]) >= 0:
			var hp: Vector2 = pts[pts.size() - 1]
			draw_rect(Rect2(hp.x - 1, hp.y - 1, 3, 3), C_LASER)
	# 钩绳 + 钩爪
	if _hook != "idle":
		for k in range(_path.size()):
			var a: Vector2 = _path[k]
			var b: Vector2 = _tip if k == _path.size() - 1 else _path[k + 1]
			draw_line(a, b, C_ROPE, 1.0)
	var claw := _tip
	var d := _dir if _hook == "out" else Vector2.from_angle(_aim)
	var n := Vector2(-d.y, d.x)
	draw_line(claw, claw + d * 4.0 + n * 3.0, C_ROPE, 1.0)
	draw_line(claw, claw + d * 4.0 - n * 3.0, C_ROPE, 1.0)
	draw_rect(Rect2(ORIGIN.x - 4, ORIGIN.y - 6, 9, 4), Color("#6a5a6a"))   # 云的手（占位）


func _draw_item(it: Dictionary) -> void:
	var p: Vector2 = it["pos"]
	var c: Color = it["c"]
	var dark := c.darkened(0.35)
	match str(it["id"]):
		"watch":
			draw_rect(Rect2(p.x - 2, p.y - 9, 5, 18), dark)
			draw_circle(p, 6, c)
			draw_circle(p, 4, Color("#f4ecd0"))
			draw_rect(Rect2(p.x, p.y - 3, 1, 3), dark)
		"water":
			draw_rect(Rect2(p.x - 5, p.y - 7, 10, 15), c)
			draw_rect(Rect2(p.x - 2, p.y - 10, 5, 3), dark)
			draw_rect(Rect2(p.x - 5, p.y, 10, 8), dark.lightened(0.2))
		"book":
			draw_rect(Rect2(p.x - 8, p.y - 6, 16, 12), c)
			draw_rect(Rect2(p.x - 8, p.y - 6, 3, 12), dark)
		"gem":
			draw_colored_polygon(PackedVector2Array([p + Vector2(0, -6), p + Vector2(5, 0), p + Vector2(0, 6), p + Vector2(-5, 0)]), c)
			if fmod(_t, 1.4) < 0.25:
				draw_rect(Rect2(p.x + 3, p.y - 7, 2, 2), C_TEXT)
		"can":
			draw_rect(Rect2(p.x - 8, p.y - 9, 16, 18), c)
			draw_rect(Rect2(p.x - 8, p.y - 3, 16, 6), dark)
		"key":
			draw_circle(p + Vector2(-3, 0), 3, c)
			draw_rect(Rect2(p.x - 1, p.y - 1, 7, 2), c)
			draw_rect(Rect2(p.x + 4, p.y + 1, 2, 2), c)
		_:
			draw_circle(p, float(it["r"]), c)


func _draw_left() -> void:
	draw_rect(LEFT, C_PANEL)
	draw_rect(LEFT, C_EDGE, false, 1.0)
	_button(BTN_PEBBLE, "[1] ×%d" % _pebbles, _tx("pebble"), _pebbles > 0)
	_button(BTN_FACE, "[2]", _tx("face") if not _face_used else _tx("used"), not _face_used)
	_text(_tx("help"), Vector2(LEFT.position.x + 4, LEFT.end.y - 18), C_DIM, HORIZONTAL_ALIGNMENT_LEFT, LEFT.size.x - 8)


func _button(r: Rect2, l1: String, l2: String, on: bool) -> void:
	draw_rect(r, Color("#22222a") if on else Color("#18181e"))
	draw_rect(r, C_EDGE, false, 1.0)
	var c := C_TEXT if on else C_DIM
	_text(l1, r.position + Vector2(4, 4), c, HORIZONTAL_ALIGNMENT_LEFT)
	_text(l2, r.position + Vector2(4, 21), c, HORIZONTAL_ALIGNMENT_LEFT)


func _draw_right() -> void:
	draw_rect(RIGHT, C_PANEL)
	draw_rect(RIGHT, C_EDGE, false, 1.0)
	var secs := int(ceil(_time))
	_text("%d" % secs, Vector2(RIGHT.get_center().x, RIGHT.position.y + 4), C_WARN if secs <= 10 else C_TEXT, HORIZONTAL_ALIGNMENT_CENTER, -1, 28)
	# 被发现次数
	for i in STRIKES:
		var r := Rect2(RIGHT.get_center().x - 16 + i * 12, RIGHT.position.y + 40, 8, 8)
		draw_rect(r, C_WARN if i < _strikes else Color("#2a2a32"))
	_text(_tx("loot"), Vector2(RIGHT.position.x + 6, RIGHT.position.y + 56), C_DIM, HORIZONTAL_ALIGNMENT_LEFT)
	var y := RIGHT.position.y + 72.0
	for idx in _loot:
		_text(I18n.row_text(_items[idx]["name"]), Vector2(RIGHT.position.x + 6, y), C_TEXT, HORIZONTAL_ALIGNMENT_LEFT)
		y += 15.0


func _draw_result() -> void:
	if mode == "result":
		_text(_tx(_end) if _end != "" else "", Vector2(240, 60), C_TEXT, HORIZONTAL_ALIGNMENT_CENTER)
		var y := 92.0
		var total := 0
		if _loot.is_empty():
			_text(_tx("nothing"), Vector2(240, y), C_DIM, HORIZONTAL_ALIGNMENT_CENTER)
		for idx in _loot:
			_text(I18n.row_text(_items[idx]["name"]), Vector2(240, y), C_TEXT, HORIZONTAL_ALIGNMENT_CENTER)
			total += int(_items[idx]["v"])
			y += 15.0
		_text(_tx("value") % total, Vector2(240, 210), C_DIM, HORIZONTAL_ALIGNMENT_CENTER)
		_text(_tx("again"), Vector2(240, 240), C_DIM, HORIZONTAL_ALIGNMENT_CENTER)


func _text(s: String, at: Vector2, c: Color, align: int, width := -1.0, size := 14) -> void:
	var x := at.x
	var w := _font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
	if width > 0.0 and w > width:       # 放不下就换行（左对齐）
		var lines := _wrap(s, width, size)
		var yy := at.y - (lines.size() - 1) * 15.0
		for ln in lines:
			_text(ln, Vector2(at.x, yy), c, align, -1.0, size)
			yy += 15.0
		return
	if align == HORIZONTAL_ALIGNMENT_CENTER:
		x -= w / 2.0
	elif align == HORIZONTAL_ALIGNMENT_RIGHT:
		x -= w
	var base := at.y + _font.get_ascent(size)
	var sh := Color(0.02, 0.02, 0.03, c.a * 0.8)
	draw_string(_font, Vector2(round(x), round(base) + 1), s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, sh)
	draw_string(_font, Vector2(round(x), round(base)), s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, c)


func _wrap(s: String, width: float, size: int) -> Array:
	var out: Array = []
	var cur := ""
	var sep := " " if s.contains(" ") else ""
	var parts: Array = []
	if sep == " ":
		parts = Array(s.split(" "))
	else:
		for ch in s:          # 中文：一个字一个字断
			parts.append(ch)
	for p in parts:
		var tryit: String = p if cur == "" else cur + sep + p
		if _font.get_string_size(tryit, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x > width and cur != "":
			out.append(cur)
			cur = p
		else:
			cur = tryit
	if cur != "":
		out.append(cur)
	return out
