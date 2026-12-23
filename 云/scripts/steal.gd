extends Control
## 偷窃（主机制最小原型，12-09）。设计见 docs/小偷玩法_设计.md。
## 作者 12-09：「会有任务的立绘在最上方，然后中间是游戏区域，左边和右边或许有空间去放置一些道具和其他的状态栏」
##           「游戏转场动画就是一个拉链被拉开，然后游戏画面从下面平移上去，包括了立绘和游戏画面，在一个纯黑背景里面」
##           玩法像黄金矿工：倒计时、墙壁反弹、激光瞄准、注意力条（先把注意力引开，再偷）。
## 作者 12-09 试玩第一版：「手感太差，应该是不能用鼠标……纯粹键盘瞄准，不然太简单，然后瞄准需要慢一点」
##           「美术……和游戏本体的美术风格完全不符合」→ 去掉鼠标；瞄准 35°/秒（按住 Shift 12°/秒微调）；
##           图全换成项目里的：摊主用河流市集的 vendor，东西用现有物品图标，包里面 / 拉链 / 钩爪由 tools/steal_art.py 画
##           （颜色取自背包重画），面板用 UITheme 的深青绿。
##
## 画面（480×270）：
##   上：目标（摊主，待机动画）+ 「走神」条。看包时面朝右（朝着篮子），走神时转过去。
##   中：背包里面（游戏区）。钩爪从包口（上边正中）射出，碰包壁、碰隔层皮带会反弹，碰到东西就抓住往回收。
##   左：道具（石子、露脸）+ 操作提示。右：倒计时、被发现次数、偷到的东西。
##
## 规则：
##   - 走神条：越满越没在看包。会自己慢慢掉；石子 +0.55；露脸直接满，并且 3 秒不掉（一个目标只能用一次）。
##     目标自己也会隔 7～12 秒走一次神（手机响、有人喊）：玩家可以等机会。
##   - 钩爪在包里、走神条又低于 SAFE（虚线）时，头上的「!」开始涨，涨满 0.5 秒 = 被发现：
##     手上的东西掉回原处，钩爪弹回，被发现 +1。三次 = 对方拉上拉链走人（这一轮结束，不是 Game Over）。
##   - 东西越重收得越慢（黄金矿工）。值多少是隐藏的，结算时只给测试看。
##   - 60 秒倒计时；时间到 / 偷光 / 被发现三次都结束。
##
## 操作（只有键盘）：←→ / A D 瞄准（按住 Shift 微调），按住空格蓄力、松开发射；（DETECTION 开着时）1 石子，2 露脸。
##       结算画面按 R / 空格 再来一次。L：激光画全路线（测试用，正式版只画到第一次反弹后一小段）。
## 单独试玩：scenes/steal_test.tscn（scripts/steal_test.gd）。
##
##
## 作者 12-09 试玩第二版：「没那么容易被发现」「钩子顶端应该是卡通手套，有几帧抓取的动画」
##           「默认从屏幕底部出发」「决定方向以后，根据蓄力决定抓取的速度」「把被发现这个设定暂时删除」
##   → DETECTION 开关关掉（「!」、被发现、走神条、石子 / 露脸都不显示，代码留着）；
##     手从包底下的开口伸进来：包整个上下翻（bag_inside.png 倒着画，DIVIDERS / 东西位置也是翻过的）；
##     按住空格蓄力（CHARGE_SEC 满），松开发射，越满伸得越快（HOOK_MIN～HOOK_MAX）；
##     钩爪换成卡通手套（GLOVE 三帧像素图：张开 / 半握 / 握拳，写在代码里，机器上没有 PIL 跑 steal_art.py）。

signal finished

# ---------------------------------------------------------------- 版面
const PORTRAIT := Rect2(92, 4, 296, 74)
const AREA := Rect2(92, 84, 296, 180)          # 改了要同步 tools/steal_art.py
const LEFT := Rect2(4, 84, 84, 180)
const RIGHT := Rect2(392, 84, 84, 180)
const ORIGIN := Vector2(240, 254)        # 手在包底开口里等着（包是倒着画的，开口在下边）
const SLOT_PEBBLE := Rect2(10, 92, 72, 34)
const SLOT_FACE := Rect2(10, 132, 72, 34)
const BAR := Rect2(300, 40, 80, 6)

# ---------------------------------------------------------------- 数值
const TIME_LIMIT := 60.0
const DETECTION := false       # 作者 12-09：被发现先关掉
const HOOK_MIN := 150.0        # 没蓄力就松开：伸出去的速度（像素 / 秒）
const HOOK_MAX := 520.0        # 蓄满
const CHARGE_SEC := 1.0        # 蓄满要多久
const GRAB_SEC := 0.2          # 碰到东西（或伸到头）停一下，手指合拢
const HOOK_EMPTY := 460.0      # 空钩收回
const PULL_BASE := 300.0       # 抓着重量 1 的东西收回的速度；重量 w：PULL_BASE / (1 + PULL_K·(w-1))
const PULL_K := 0.55
const MAX_LEN := 560.0         # 钩绳最长
const MAX_BOUNCE := 3          # 最多反弹几次，再多就收回
const HOOK_R := 3.0
const STEP := 1.5              # 每一小步走多远（碰撞检测）
const AIM_MIN := -3.0019663    # 左上 172°（只能往包里打：从下往上，左上 172° 到右上 8°）
const AIM_MAX := -0.1396263    # 右上 8°
const AIM_SPEED := 0.6108652   # 35° / 秒
const AIM_FINE := 0.2094395    # 按住 Shift：12° / 秒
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

# 包里的隔层皮带（钩爪会弹开）：右上一道竖的把蓝色石头挡在后面，得借右墙反弹；左边一道横的挡着弹簧。
# 皮带画在 bag_inside.png 上，这张图是上下翻着画的：这里的 y = 84 + 264 - tools/steal_art.py 里的 y（改一边要改另一边）。
const DIVIDERS := [Rect2(312, 84, 5, 89), Rect2(104, 153, 64, 5)]

# 东西：先借项目里现成的物品（名字、图标照 data/items*.json），正式版换成摊主自己的。
# 重量 1～5、隐藏价值 1～5、位置。碰撞半径按图标大小算。
const ITEMS := [
	{"id": "commute_card", "name": ["Commuter Card", "通勤卡", "Carte de transport"], "icon": "res://art/forest_story/icon_card.png", "w": 1, "v": 3, "pos": Vector2(196, 198)},
	{"id": "river_water", "name": ["River Water", "一瓶河水", "Eau de la rivière"], "icon": "res://art/river_story/icon_river_water.png", "w": 3, "v": 2, "pos": Vector2(262, 134)},
	{"id": "music_box", "name": ["Music Box", "音乐盒", "Boîte à musique"], "icon": "res://art/forest_story/icon_musicbox.png", "w": 3, "v": 4, "pos": Vector2(200, 102)},
	{"id": "blue_stone", "name": ["Blue Stone", "蓝色石头", "Pierre bleue"], "icon": "res://art/forest_story/icon_blue_stone.png", "w": 1, "v": 5, "pos": Vector2(356, 102)},
	{"id": "copper_bell", "name": ["Copper Bell", "铜铃", "Clochette"], "icon": "res://art/river_story/icon_bell.png", "w": 4, "v": 2, "pos": Vector2(330, 220)},
	{"id": "spring", "name": ["Spring", "弹簧", "Ressort"], "icon": "res://art/forest_story/icon_spring.png", "w": 1, "v": 1, "pos": Vector2(130, 140)},
]

const VENDOR := "res://art/characters/vendor/vendor.png"   # 40×52 一帧，前 4 帧是待机，图里朝右
const ART := "res://art/steal/"

const TXT := {
	"mark": ["Vendor", "摊主", "Marchand"],
	"distracted": ["Distracted", "走神", "Distrait"],
	"pebble": ["Pebble", "石子", "Caillou"],
	"face": ["Face", "露脸", "Visage"],
	"used": ["used", "用过了", "utilisé"],
	"loot": ["Stolen", "偷到", "Volé"],
	"caught": ["Spotted!", "被发现了！", "Repéré !"],
	"ugh": ["Ugh!", "呕——", "Beurk !"],
	"plink": ["plink", "啪嗒", "plic"],
	"phone": ["*buzz*", "（手机响了）", "*bzz*"],
	"shout": ["*a shout*", "（有人在喊）", "*un cri*"],
	"end_time": ["Time's up", "时间到", "Temps écoulé"],
	"end_caught": ["The vendor zipped the bag and left", "摊主拉上拉链走了", "Le marchand a fermé son sac"],
	"end_all": ["Cleaned out", "偷光了", "Tout est pris"],
	"nothing": ["(nothing)", "（什么都没偷到）", "(rien)"],
	"value": ["hidden value (test only): %d", "隐藏价值（测试用）：%d", "valeur cachée (test) : %d"],
	"again": ["R: again", "R 再来一次", "R : recommencer"],
	"help": ["←→ aim\nShift fine\nhold Space\nrelease: fire", "←→ 瞄准\nShift 微调\n按住空格蓄力\n松开发射", "←→ viser\nMaj précis\nmaintenir Esp.\nrelâcher: tirer"],
	"charge": ["Power", "蓄力", "Force"],
}

const C_BG := Color("#0b0b0e")          # 作者要「纯黑背景」；项目硬规矩不用纯黑，取一个看起来是黑的深色
const C_PANEL := Color(0.03, 0.06, 0.05, 0.92)   # 和 UITheme 的 Panel 一样
const C_EDGE := Color(0.3, 0.4, 0.35, 0.9)
const C_SLOT := Color(0.1, 0.16, 0.14, 0.85)      # 和 UITheme 的 Button 一样
const C_SLOT_OFF := Color(0.08, 0.1, 0.1, 0.6)
const C_TEXT := Color("#dfe8e2")        # = UITheme.TEXT
const C_DIM := Color("#8fa69a")         # = UITheme.TEXT_DIM
const C_WARM := Color("#e8b860")        # = UITheme.WARM
const C_LASER := Color("#e8604c")
const C_WARN := Color("#e0705a")
const C_OK := Color("#8fc4a2")
const C_ROPE := Color("#b89868")
const C_TAPE := Color("#2e2228")        # 拉链布带

# 卡通手套：三根手指 + 大拇指，袖口两道。朝上画（手指在上），画的时候转到钩子方向。
# O 描边，W 白，S 阴影。0 张开，1 半握，2 握拳。中心 GLOVE_PIVOT 就是 _tip（碰撞点）。
const GLOVE_PAL := {"O": Color("#2a1e22"), "W": Color("#f2ece0"), "S": Color("#c4b8aa")}
const GLOVE_PIVOT := Vector2(8, 5)
const GLOVE := [
	["...OOO.OOO.OOO",
	 "...OWO.OWO.OWO",
	 "...OWO.OWO.OWO",
	 "OO.OWO.OWO.OWO",
	 "OWOOWOOOWOOOWO",
	 "OWWOWWWWWWWWWO",
	 ".OWWWWWWWWWWWO",
	 "..OWWWWWWWWSWO",
	 "..OWWWWWWWSSO.",
	 "...OSSSSSSSO..",
	 "...OOOOOOOOO..",
	 "...OWWWWWWWO..",
	 "...OSSSSSSSO..",
	 "...OOOOOOOOO.."],
	["..............",
	 "...OOO.OOO.OOO",
	 "...OWO.OWO.OWO",
	 "...OWOOOWOOOWO",
	 ".OOOWWWWWWWWWO",
	 "OWWOWWWWWWWWWO",
	 ".OWWWWWWWWWWWO",
	 "..OWWWWWWWWSWO",
	 "..OWWWWWWWSSO.",
	 "...OSSSSSSSO..",
	 "...OOOOOOOOO..",
	 "...OWWWWWWWO..",
	 "...OSSSSSSSO..",
	 "...OOOOOOOOO.."],
	["..............",
	 "..............",
	 "..............",
	 "....OOOOOOOOO.",
	 "...OWWOWWOWWWO",
	 "..OOSWOSWOSWWO",
	 ".OWWOOOOOOOWWO",
	 ".OWWWWWWWWWSWO",
	 "..OWWWWWWWSSO.",
	 "...OSSSSSSSO..",
	 "...OOOOOOOOO..",
	 "...OWWWWWWWO..",
	 "...OSSSSSSSO..",
	 "...OOOOOOOOO.."],
]

# ---------------------------------------------------------------- 状态
var mode := "idle"            # zip_in / slide_in / play / slide_out / zip_out / result
var _auto := false            # steal_test.gd --auto：自己玩，给 QA 用
var _font: Font
var _phase_t := 0.0
var _oy := 270.0              # 画面往下错开多少（滑入 / 滑出）
var _zip := 0.0               # 拉链拉开到哪（0～1）
var _spread := 0.0            # 拉开后两排齿往上下分开多远（0～1）

var _items: Array = []
var _time := TIME_LIMIT
var _attn := 0.0              # 走神条
var _notice := 0.0
var _strikes := 0
var _pebbles := PEBBLES
var _face_used := false
var _face_t := 0.0
var _event_t := 9.0
var _look := 0.0              # 目标往哪看（<0 转过去，0 看包）
var _loot: Array = []
var _end := ""

var _aim := -PI / 2.0
var _show_full := false
var _charging := false
var _charge := 0.0            # 0～1
var _speed := HOOK_MIN        # 这一发伸出去多快
var _grab_t := 0.0
var _hook := "idle"           # idle / out / grab / back
var _tip := ORIGIN
var _dir := Vector2.DOWN
var _path: Array = []         # 起点 + 每个反弹点（收回时倒着走）
var _len := 0.0
var _bounces := 0
var _held := -1
var _floats: Array = []       # {s, p, t, c}
var _t := 0.0

var _tex := {}                # 名字 → Texture2D（没有就是 null，画的时候退回色块）


func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE      # 作者：不能用鼠标
	_font = UITheme.font()
	for n in ["bag_inside", "zip_tooth_a", "zip_tooth_b", "zip_slider", "claw", "pebble"]:
		_tex[n] = _load(ART + n + ".png")
	_tex["vendor"] = _load(VENDOR)
	for it in ITEMS:
		_tex[it["id"]] = _load(it["icon"])


func _load(path: String) -> Texture2D:
	return load(path) as Texture2D if ResourceLoader.exists(path) else null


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
		var tex: Texture2D = _tex.get(it["id"])
		var sz := tex.get_size() if tex != null else Vector2(10, 10)
		d["r"] = maxf(sz.x, sz.y) * 0.5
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
	_aim = -PI / 2.0
	_charging = false
	_charge = 0.0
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
	else:
		# 瞄准：只有键盘。角度从左上（-172°）到右上（-8°）：← 让手往左
		var turn := 0.0
		if Input.is_key_pressed(KEY_LEFT) or Input.is_key_pressed(KEY_A):
			turn -= 1.0
		if Input.is_key_pressed(KEY_RIGHT) or Input.is_key_pressed(KEY_D):
			turn += 1.0
		var spd := AIM_FINE if Input.is_key_pressed(KEY_SHIFT) else AIM_SPEED
		_aim = clampf(_aim + turn * spd * dt, AIM_MIN, AIM_MAX)
		if _charging:
			if _hook != "idle":
				_charging = false
			else:
				_charge = minf(1.0, _charge + dt / CHARGE_SEC)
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
		_look = -1.0
		var phone := randf() < 0.5
		_float(_tx("phone" if phone else "shout"), Vector2(PORTRAIT.position.x + 70, 40), C_DIM)
		_sfx("phone_buzz" if phone else "bell_soft")
	if _attn < SAFE:
		_look = 0.0
	# 被发现
	if DETECTION and _hook != "idle" and _attn < SAFE:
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
func _fire() -> void:
	if mode != "play" or _hook != "idle":
		return
	_reset_hook()
	_hook = "out"
	_dir = Vector2.from_angle(_aim)
	_speed = lerpf(HOOK_MIN, HOOK_MAX, _charge)
	_charging = false
	_charge = 0.0
	_sfx("rope_throw")


## 伸到头 / 抓到东西：停一下，手指合拢，再往回收
func _grab(hit: int) -> void:
	_held = hit
	_hook = "grab"
	_grab_t = 0.0
	if hit >= 0:
		_sfx("pickup")


func _hook_tick(dt: float) -> void:
	match _hook:
		"out":
			var dist := _speed * dt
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
						_grab(-1)
						break
				var hit := _hit_item(_tip)
				if hit >= 0:
					_grab(hit)
				elif _len >= MAX_LEN:
					_grab(-1)
		"grab":
			_grab_t += dt
			if _held >= 0:
				_items[_held]["pos"] = _held_pos()
			if _grab_t >= GRAB_SEC:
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
				_items[_held]["pos"] = _held_pos()


## 抓着的东西攥在拳头里：比 _tip 再往手指那边一点
func _held_pos() -> Vector2:
	return _tip + _glove_dir() * 4.0


## 手套朝哪：伸出去时朝前进方向；收回时背对来路（手指朝外，拖着东西回来）
func _glove_dir() -> Vector2:
	var dir: Vector2 = Vector2.from_angle(_aim)
	if _hook == "out":
		dir = _dir
	elif _hook == "back" or _hook == "grab":
		var back_to: Vector2 = _path[_path.size() - 1]
		dir = (_tip - back_to).normalized()
		if _hook == "grab" or dir == Vector2.ZERO:
			dir = _dir
	if dir == Vector2.ZERO:
		dir = Vector2.UP
	return dir


func _hook_home() -> void:
	if _held >= 0:
		var it: Dictionary = _items[_held]
		it["taken"] = true
		_loot.append(_held)
		_float("+ " + I18n.row_text(it["name"]), ORIGIN + Vector2(0, -10), C_OK)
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
	if not DETECTION or mode != "play" or _pebbles <= 0:
		return
	_pebbles -= 1
	_attn = minf(1.0, _attn + PEBBLE_GAIN)
	_look = -1.0
	_float(_tx("plink"), Vector2(PORTRAIT.position.x + 40, 26), C_DIM)
	_sfx("pebbles")


func _use_face() -> void:
	if not DETECTION or mode != "play" or _face_used:
		return
	_face_used = true
	_face_t = FACE_HOLD
	_attn = 1.0
	_look = -1.0
	_float(_tx("ugh"), Vector2(240, 10), C_WARN)
	_sfx("sigh")


# ================================================================ 自动玩（QA）
func _auto_tick() -> void:
	if _hook != "idle":
		return
	if DETECTION and _attn < SAFE + 0.15:
		if _pebbles > 0:
			_use_pebble()
		elif not _face_used:
			_use_face()
		return
	if DETECTION and _attn <= 0.6:
		return
	var best := -1.0
	var best_a := 0.0
	var found := false             # 角度现在是负的，不能拿 best_a >= 0 当「找到了」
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
				found = true
		a += 0.0174533
	if found:
		_aim = best_a
		_charge = 1.0
		_fire()


# ================================================================ 输入（只有键盘）
func _unhandled_key_input(event: InputEvent) -> void:
	if _auto:
		return
	var ke := event as InputEventKey
	if ke == null or ke.echo:
		return
	if ke.keycode == KEY_SPACE and not ke.pressed:     # 松开空格：发射
		if _charging:
			_fire()
		return
	if not ke.pressed:
		return
	match ke.keycode:
		KEY_SPACE:
			if mode == "result":
				_new_round()
			elif mode == "play" and _hook == "idle":
				_charging = true
				_charge = 0.0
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
		_xf(Vector2.ZERO)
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


## 画面整体往下错开 _oy（滑入 / 滑出）；at / rot 用来画转过角度的东西（钩爪）
func _xf(at: Vector2, rot := 0.0) -> void:
	draw_set_transform(Vector2(0, round(_oy)) + at, rot)


## 拉链：两排黄铜齿咬在布带上，拉头从左往右走，走过的地方两排齿上下分开；滑入时两排齿一直往外散
func _draw_zipper() -> void:
	var y := 135.0
	var x0 := 30.0
	var x1 := 450.0
	var sx := lerpf(x0, x1, _zip)
	var spread := _spread * 160.0
	var ta: Texture2D = _tex.get("zip_tooth_a")
	var tb: Texture2D = _tex.get("zip_tooth_b")
	# 布带（没拉开的部分是一条，拉开的部分分成上下两条）
	var x := x0
	while x < x1:
		var g := 0.0
		if x < sx:
			g = minf(12.0, (sx - x) * 0.12) + spread
		draw_rect(Rect2(x, y - 7.0 - g, 3, 5), C_TAPE)
		draw_rect(Rect2(x, y + 2.0 + g, 3, 5), C_TAPE)
		x += 3.0
	# 齿：上排、下排交错，没拉开时咬在中线上
	x = x0
	var i := 0
	while x < x1:
		var g2 := 0.0
		if x < sx:
			g2 = minf(12.0, (sx - x) * 0.12) + spread
		if i % 2 == 0:
			_tooth(ta, Vector2(x, y - 3.0 - g2), C_WARM)
		else:
			_tooth(tb, Vector2(x, y - 1.0 + g2), C_WARM.darkened(0.2))
		x += 3.0
		i += 1
	if _spread < 0.05:
		var sl: Texture2D = _tex.get("zip_slider")
		if sl != null:
			draw_texture(sl, Vector2(round(sx) - 5, y - 7))
		else:
			draw_rect(Rect2(sx - 4, y - 6, 9, 12), C_WARM)


func _tooth(t: Texture2D, p: Vector2, fallback: Color) -> void:
	if t != null:
		draw_texture(t, p.round())
	else:
		draw_rect(Rect2(p.round(), Vector2(3, 4)), fallback)


func _panel(r: Rect2) -> void:
	draw_rect(r, C_PANEL)
	draw_rect(r.grow(-0.5), C_EDGE, false, 1.0)


func _draw_portrait() -> void:
	_panel(PORTRAIT)
	_text(_tx("mark"), PORTRAIT.position + Vector2(8, 5), C_DIM, HORIZONTAL_ALIGNMENT_LEFT)
	# 摊主：待机 4 帧、100ms 一帧（项目规矩）；看包时朝右（朝着篮子），走神时转过去
	var v: Texture2D = _tex.get("vendor")
	var feet := Vector2(240, PORTRAIT.end.y - 3)
	var top := feet - Vector2(16, 51)
	if v != null:
		var f := int(_t / 0.1) % 4
		var src := Rect2(f * 40, 0, 40, 52)
		if _look < 0.0:
			draw_texture_rect_region(v, Rect2(top.x + 32, top.y, -40, 52), src)   # 负宽 = 左右翻
		else:
			draw_texture_rect_region(v, Rect2(top, Vector2(40, 52)), src)
	else:
		draw_rect(Rect2(top.x + 8, top.y + 8, 16, 44), Color("#5e6a5a"))
	# 被丑到：头顶几道波浪线
	if _face_t > 0.0:
		for k in 3:
			var wy := top.y + 2.0 - k * 4.0
			for j in 4:
				draw_rect(Rect2(top.x + 22 + j * 2, wy + (j % 2), 2, 1), C_OK)
	if not DETECTION:
		return
	# 头上的「!」：涨到满就是被发现
	if _notice > 0.0:
		var k2 := clampf(_notice / NOTICE_SEC, 0.0, 1.0)
		var h := 3.0 + 7.0 * k2
		var wc := C_WARN
		wc.a = 0.4 + 0.6 * k2
		var ex := top.x + 30.0
		draw_rect(Rect2(ex, top.y + 4.0 - h, 2, h), wc)
		draw_rect(Rect2(ex, top.y + 6.0, 2, 2), wc)
	# 走神条
	_text(_tx("distracted"), Vector2(BAR.position.x, BAR.position.y - 17), C_DIM, HORIZONTAL_ALIGNMENT_LEFT)
	draw_rect(BAR.grow(1.0), C_EDGE.darkened(0.5))
	draw_rect(BAR, Color(0.06, 0.09, 0.08))
	draw_rect(Rect2(BAR.position, Vector2(round(BAR.size.x * _attn), BAR.size.y)), C_OK if _attn >= SAFE else C_WARN)
	var sx := roundf(BAR.position.x + BAR.size.x * SAFE)
	var yy := BAR.position.y - 2.0
	while yy < BAR.end.y + 2.0:
		draw_rect(Rect2(sx, yy, 1, 1), C_TEXT)
		yy += 2.0


func _draw_bag() -> void:
	var bag: Texture2D = _tex.get("bag_inside")
	if bag != null:
		# 负高 = 原地上下翻（开口那边、暗的在下面）。位置照样填左上角：12-23 前填的是 end.y，整张包画到了屏幕外，皮带挡板看不见但会弹开钩子
		draw_texture_rect(bag, Rect2(AREA.position, Vector2(AREA.size.x, -AREA.size.y)), false)
	else:
		draw_rect(AREA, Color("#271d24"))
		for rr in DIVIDERS:
			draw_rect(rr, Color("#8a5a36"))
	# 包口：下边一排拉开的拉链，正中是开口（手从这里伸进去）
	var ta: Texture2D = _tex.get("zip_tooth_a")
	var tb: Texture2D = _tex.get("zip_tooth_b")
	var zy := AREA.end.y + 1.0
	draw_rect(Rect2(AREA.position.x, zy, AREA.size.x, 5), C_TAPE)
	var x := AREA.position.x
	var i := 0
	while x < AREA.end.x - 3.0:
		var off := absf(x - ORIGIN.x)
		if off > 12.0:
			_tooth(ta if i % 2 == 0 else tb, Vector2(x, zy + (i % 2)), C_WARM)
		x += 3.0
		i += 1
	draw_rect(Rect2(ORIGIN.x - 12, zy, 24, 5), C_BG)       # 开口：黑的，看得见是个口子
	# 东西
	for idx in _items.size():
		var it: Dictionary = _items[idx]
		if it["taken"]:
			continue
		var t: Texture2D = _tex.get(it["id"])
		var p: Vector2 = it["pos"]
		if t != null:
			draw_texture(t, (p - t.get_size() / 2.0).round())
		else:
			draw_circle(p, float(it["r"]), C_WARM)
	# 激光
	if _hook == "idle" and mode == "play":
		var tr: Dictionary = _trace(Vector2.from_angle(_aim), MAX_BOUNCE + 1 if _show_full else 1, 0.0 if _show_full else LASER_TAIL)
		var pts: Array = tr["pts"]
		for k in range(pts.size() - 1):
			var lc := C_LASER
			lc.a = 0.8 if k == 0 else (0.5 if _show_full else 0.35)
			draw_line(pts[k], pts[k + 1], lc, 1.0)
		if int(tr["hit"]) >= 0:
			var hp: Vector2 = pts[pts.size() - 1]
			draw_rect(Rect2(hp.round() - Vector2(1, 1), Vector2(3, 3)), C_LASER)
	# 手臂 / 绳：从屏幕底下穿过开口
	draw_line(Vector2(ORIGIN.x, 270), ORIGIN, C_ROPE, 1.0)
	if _hook != "idle":
		for k in range(_path.size()):
			var a: Vector2 = _path[k]
			var b: Vector2 = _tip if k == _path.size() - 1 else _path[k + 1]
			draw_line(a, b, C_ROPE, 1.0)
	# 抓着的东西再画一遍在拳头上面一点（被手套盖住一半就看不清了）
	_draw_glove()
	if _held >= 0 and (_hook == "back" or (_hook == "grab" and _grab_t > GRAB_SEC * 0.5)):
		var ht: Texture2D = _tex.get(_items[_held]["id"])
		if ht != null:
			draw_texture(ht, (_held_pos() - ht.get_size() / 2.0).round())


## 手套（GLOVE 是朝上画的，转到方向上）。帧：待机张开；蓄力时手指抖（越满越快）；
## 伸出去张开；抓的瞬间 张开 → 半握 → 握拳；抓着东西握拳，空手回来半握。
func _glove_frame() -> int:
	match _hook:
		"out":
			return 0
		"grab":
			var k := _grab_t / GRAB_SEC
			return 0 if k < 0.2 else (1 if k < 0.55 else 2)
		"back":
			return 2 if _held >= 0 else 1
	if _charging:
		return int(_t * (6.0 + 14.0 * _charge)) % 2
	return 0


func _draw_glove() -> void:
	var frame: Array = GLOVE[_glove_frame()]
	var dir := _glove_dir()
	_xf(_tip.round(), dir.angle() + PI / 2.0)
	for y in frame.size():
		var row: String = frame[y]
		for x in row.length():
			var ch := row[x]
			if ch != ".":
				draw_rect(Rect2(Vector2(x, y) - GLOVE_PIVOT, Vector2.ONE), GLOVE_PAL[ch])
	_xf(Vector2.ZERO)


func _draw_left() -> void:
	_panel(LEFT)
	if not DETECTION:
		var yy := LEFT.position.y + 8.0
		for line in _tx("help").split("\n"):
			_text(line, Vector2(LEFT.position.x + 6, yy), C_DIM, HORIZONTAL_ALIGNMENT_LEFT)
			yy += 15.0
		# 蓄力条：竖着，从下往上涨
		var bar := Rect2(LEFT.get_center().x - 5, LEFT.end.y - 92, 10, 80)
		_text(_tx("charge"), Vector2(LEFT.get_center().x, bar.position.y - 17), C_DIM, HORIZONTAL_ALIGNMENT_CENTER)
		draw_rect(bar.grow(1.0), C_EDGE.darkened(0.5))
		draw_rect(bar, Color(0.06, 0.09, 0.08))
		var fh := roundf(bar.size.y * _charge)
		var fc := C_WARM if _charge < 1.0 else (C_WARM if int(_t * 8.0) % 2 == 0 else C_TEXT)
		draw_rect(Rect2(bar.position.x, bar.end.y - fh, bar.size.x, fh), fc)
		return
	# 石子
	var on1 := _pebbles > 0
	_slot(SLOT_PEBBLE, on1)
	var pb: Texture2D = _tex.get("pebble")
	if pb != null:
		draw_texture(pb, SLOT_PEBBLE.position + Vector2(5, 5), Color(1, 1, 1, 1.0 if on1 else 0.3))
	_text("1", SLOT_PEBBLE.position + Vector2(SLOT_PEBBLE.size.x - 9, 2), C_DIM, HORIZONTAL_ALIGNMENT_LEFT)
	_text("×%d" % _pebbles, SLOT_PEBBLE.position + Vector2(17, 1), C_TEXT if on1 else C_DIM, HORIZONTAL_ALIGNMENT_LEFT)
	_text(_tx("pebble"), SLOT_PEBBLE.position + Vector2(5, 17), C_TEXT if on1 else C_DIM, HORIZONTAL_ALIGNMENT_LEFT)
	# 露脸
	var on2 := not _face_used
	_slot(SLOT_FACE, on2)
	_text("2", SLOT_FACE.position + Vector2(SLOT_FACE.size.x - 9, 2), C_DIM, HORIZONTAL_ALIGNMENT_LEFT)
	_text(_tx("face"), SLOT_FACE.position + Vector2(5, 1), C_TEXT if on2 else C_DIM, HORIZONTAL_ALIGNMENT_LEFT)
	if not on2:
		_text(_tx("used"), SLOT_FACE.position + Vector2(5, 17), C_DIM, HORIZONTAL_ALIGNMENT_LEFT)
	# 操作提示
	var y := SLOT_FACE.end.y + 8.0
	for line in _tx("help").split("\n"):
		_text(line, Vector2(LEFT.position.x + 6, y), C_DIM, HORIZONTAL_ALIGNMENT_LEFT)
		y += 15.0


func _slot(r: Rect2, on: bool) -> void:
	draw_rect(r, C_SLOT if on else C_SLOT_OFF)
	draw_rect(r.grow(-0.5), C_EDGE if on else C_EDGE.darkened(0.4), false, 1.0)


func _draw_right() -> void:
	_panel(RIGHT)
	var secs := int(ceil(_time))
	var tc := C_TEXT
	if secs <= 10 and int(_t * 4.0) % 2 == 0:
		tc = C_WARN
	_text("%d" % secs, Vector2(RIGHT.get_center().x, RIGHT.position.y + 4), tc, HORIZONTAL_ALIGNMENT_CENTER, 28)
	# 被发现次数
	for i in (STRIKES if DETECTION else 0):
		var r := Rect2(RIGHT.get_center().x - 16 + i * 12, RIGHT.position.y + 40, 8, 8)
		draw_rect(r, C_WARN if i < _strikes else C_SLOT)
		draw_rect(r.grow(-0.5), C_EDGE, false, 1.0)
	_text(_tx("loot"), Vector2(RIGHT.position.x + 6, RIGHT.position.y + 56), C_DIM, HORIZONTAL_ALIGNMENT_LEFT)
	# 偷到的：小图标一排排
	var col := 0
	var row := 0
	for idx in _loot:
		var t: Texture2D = _tex.get(_items[idx]["id"])
		var cell := Rect2(RIGHT.position.x + 6 + col * 24, RIGHT.position.y + 74 + row * 24, 20, 20)
		_slot(cell, true)
		if t != null:
			draw_texture(t, (cell.get_center() - t.get_size() / 2.0).round())
		col += 1
		if col >= 3:
			col = 0
			row += 1


func _draw_result() -> void:
	_text(_tx(_end) if _end != "" else "", Vector2(240, 56), C_TEXT, HORIZONTAL_ALIGNMENT_CENTER)
	var total := 0
	if _loot.is_empty():
		_text(_tx("nothing"), Vector2(240, 100), C_DIM, HORIZONTAL_ALIGNMENT_CENTER)
	var n := _loot.size()
	var x0 := 240.0 - (n * 24.0 - 4.0) / 2.0
	for k in n:
		var idx: int = _loot[k]
		var cell := Rect2(round(x0 + k * 24.0), 90, 20, 20)
		_slot(cell, true)
		var t: Texture2D = _tex.get(_items[idx]["id"])
		if t != null:
			draw_texture(t, (cell.get_center() - t.get_size() / 2.0).round())
		total += int(_items[idx]["v"])
	var y := 122.0
	for idx in _loot:
		_text(I18n.row_text(_items[idx]["name"]), Vector2(240, y), C_TEXT, HORIZONTAL_ALIGNMENT_CENTER)
		y += 15.0
	_text(_tx("value") % total, Vector2(240, 220), C_DIM, HORIZONTAL_ALIGNMENT_CENTER)
	_text(_tx("again"), Vector2(240, 242), C_DIM, HORIZONTAL_ALIGNMENT_CENTER)


func _text(s: String, at: Vector2, c: Color, align: int, size := 14) -> void:
	var x := at.x
	var w := _font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
	if align == HORIZONTAL_ALIGNMENT_CENTER:
		x -= w / 2.0
	elif align == HORIZONTAL_ALIGNMENT_RIGHT:
		x -= w
	var base := at.y + _font.get_ascent(size)
	draw_string(_font, Vector2(round(x), round(base) + 1), s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, Color(0.01, 0.02, 0.02, c.a * 0.8))
	draw_string(_font, Vector2(round(x), round(base)), s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, c)
