extends Control
## 弹射滑翔（原型）。
## 12-08 作者：「类似 flash 发射飞行小游戏的感觉……把主角通过某种方式发射出去，然后让主角在天空中滑翔，
##   看到障碍物以后可以按键去踩在障碍物上然后弹射起步，飞的更远。」「就直接飞船呢，尝试一下」
## 12-08 作者第二版（试玩第一版后）：「需要能够有一个滑翔的感觉，最开始应该弹出去很多，飞出去，然后有一个飞的功能，
##   就是说，如果不展开翅膀，就几乎九十度朝地面飞，但是如果按了空格键，就会展开滑翔功能……先去掉那些升级功能」
##   → 这一版：弹得很高很远；空格按住 = 展开翅膀滑翔，松开 = 收起翅膀，几乎垂直往下掉；
##     收着翅膀从上面砸到障碍物上 = 弹起来（掉得越快弹得越高）；去掉改装 / 零件 / 推进。
## 设计说明、数值见 docs/弹射滑翔_原型.md。
##
## 一轮 = 瞄准 → 飞 → 落地（显示距离，空格再弹）。飞到 goal 就穿出林子上空的云缝 = 通过。
## 没有「输」：每次落地留一个「上次到这儿」的记号；第 5 轮起有顺风（_tailwind），一轮比一轮大，不会卡关。
##
## 操作（不用输入映射，直接读键）：
##   瞄准：↑↓ / W S 调角度；按住空格往后拉弹弓（力度条一来一回），松手发射。
##   飞：  按住空格 = 展开翅膀滑翔；松开 = 收起翅膀（往下掉，横向速度很快没了，差不多垂直下去）。
##         滑翔时 ↑↓ 微调机头：抬头飞得慢、容易失速；低头冲得快、掉得也快。不按就自己保持滑翔角。
##         收着翅膀砸到障碍物上 = 弹起来；张着翅膀撞上 = 掉速。
##
## 物理（单位：世界像素，h 往上为正，地面 h = 0；显示的「米」= 像素 / M_PER_PX）。数值用 Python 模拟调过：
##   收翅膀：机头跟着速度走（纯抛物线）；往下掉时横向速度每秒乘 exp(-FOLD_KX)，所以很快就几乎垂直。
##   展翅膀：机头往滑翔角（GLIDE_PITCH，加 ↑↓ 微调）转；速度方向每秒最多往机头转 LIFT·速度 弧度（快的时候一展开就「兜」起来）；
##           每转 1 弧度速度 ×(1-IND)；阻力 OPEN_D0 + OPEN_D1·攻角²。速度会稳在约 140、往下约 16°（滑翔比约 3.5）；
##           低于 STALL_S 开始失速，机头往下掉。
##
## 两种用法：
##   1）剧本步骤 {"do": "launch_glide", "goal": 5000}（story_runner.gd 的 COCKPIT_STEPS 里挂着，play() 飞过去才返回 ""）。
##      跳节拍（ff）直接过；自动玩自己飞。剧本里暂时还没用（原型）。
##   2）单独试玩：scenes/glide_test.tscn（scripts/glide_test.gd）。

signal finished

# ---------------------------------------------------------------- 数值
const G := 320.0                 # 重力（像素 / 秒²）
const LAUNCH_V := 780.0          # 满力度出膛速度：45° 能到约 500 高、60° 约 740 高
const FOLD_KX := 1.8             # 收翅膀往下掉时，横向速度每秒衰减（越大越接近垂直）
const FOLD_D := 0.01             # 收翅膀时的整体阻力（很小）
const GLIDE_PITCH := -0.12       # 展翅膀时机头自己回到的角度（弧度，稍微低头）
const TRIM := 0.4                # ↑↓ 最多把机头抬 / 压多少
const PITCH_RATE := 2.5          # 机头每秒转多少弧度
const LIFT := 0.016              # 展翅膀：速度方向每秒最多往机头转 LIFT·速度 弧度
const IND := 0.12                # 诱导阻力：每转 1 弧度，速度 ×(1-IND)
const OPEN_D0 := 0.33            # 展翅膀基础阻力（每秒）：速度稳在约 140
const OPEN_D1 := 0.5             # 攻角阻力（每秒，× 攻角²）
const STALL_S := 110.0           # 低于它开始失速
const STALL_0 := 70.0            # 低于它完全失速
const WING_SEC := 0.12           # 翅膀展开 / 收起的动画时长
const ANG_MIN := deg_to_rad(15.0)
const ANG_MAX := deg_to_rad(75.0)
const PULL_PERIOD := 1.3         # 力度条一来一回的时间
const BOUNCE_BASE := 400.0       # 砸到障碍物弹出去的速度：0.5 × 砸下去的速度 + BOUNCE_BASE，夹在 MIN / MAX 之间，再乘障碍物的弹力
const BOUNCE_MIN := 450.0        # （像一次小弹弓：往前上方 BOUNCE_ANG 弹出去。只往上弹的话横向速度没了，砸下去反而比一直滑翔亏——Python 模拟过）
const BOUNCE_MAX := 760.0
const BOUNCE_ANG := 0.96         # 弹出去的角度（约 55°）
const BIG_BOUNCE := 650.0        # 超过它算「弹得好高！」
const HIT_R := 7.0               # 飞船碰撞半径
const M_PER_PX := 5.0            # 显示用：5 像素 = 1 米
const GOAL := 5000.0             # 默认目标（像素）= 1000 米
const TAIL_STEP := 6.0           # 顺风：第 5 轮起每轮多多少（像素 / 秒²，只在展翅膀时推）
const CEIL_H := 1600.0           # 再往上空气稀薄：阻力加大

# 障碍物：弹力倍数、张着翅膀撞上保留多少速度、碰撞半径
const KINDS := {
	"rock":  {"bounce": 1.0, "hit": 0.6, "r": 11.0},
	"cloud": {"bounce": 0.7, "hit": 1.0, "r": 22.0},   # 云团：张着翅膀穿过去不撞，只是里面阻力大；砸它弹得低
	"bird":  {"bounce": 1.3, "hit": 0.5, "r": 10.0},   # 大嘴鸟：弹得最高
	"scrap": {"bounce": 1.0, "hit": 0.4, "r": 10.0},   # 金属残骸：撞上最疼
}

const TXT := {
	"aim": ["↑↓ angle   hold Space to pull, release to launch", "↑↓ 角度   按住空格拉弹弓，松手发射", "↑↓ angle   maintenir Espace pour tendre, relâcher pour lancer"],
	"fly": ["hold Space: open wings   release: drop   ↑↓ nose", "按住空格 展开翅膀滑翔   松开 往下掉   ↑↓ 机头", "maintenir Espace : ailes   relâcher : plonger   ↑↓ nez"],
	"m": ["%d m", "%d 米", "%d m"],
	"best": ["last time", "上次到这儿", "la dernière fois"],
	"record": ["New record!", "新纪录！", "Nouveau record !"],
	"landed": ["Landed at %d m", "落在了 %d 米", "Atterri à %d m"],
	"bounce": ["Bounce!", "弹起来了！", "Rebond !"],
	"big": ["Big bounce!", "弹得好高！", "Gros rebond !"],
	"bump": ["Bump!", "撞上了", "Choc !"],
	"stall": ["Stalling", "失速了", "Décrochage"],
	"tailwind": ["Tailwind +%d", "顺风 +%d", "Vent arrière +%d"],
	"again": ["Space: launch again", "空格：再弹一次", "Espace : relancer"],
	"miluo": [
		["Don't expect me to pull it again.", "别指望我再拉第二次。", "Ne compte pas sur moi pour retendre."],
		["Open the wings after the top, not before.", "过了最高点再张翅膀，别急。", "Ouvre les ailes après le sommet, pas avant."],
		["See a rock below? Fold and drop on it.", "看见底下有石头？收翅膀砸下去。", "Un rocher dessous ? Replie et tombe dessus."],
		["The deer says the wind is turning.", "鹿说风向要变了。", "Le cerf dit que le vent tourne."],
		["The higher you drop from, the higher you bounce.", "掉得越高，弹得越高。", "Plus tu tombes de haut, plus tu rebondis."],
	],
	"through": ["Through the clouds!", "穿出云层了！", "À travers les nuages !"],
	"again_win": ["Space: fly again", "空格：再飞一次", "Espace : revoler"],
}

# 颜色（森林的暗青绿；不用纯黑纯白）
const C_SKY_LO := Color("#0d1714")
const C_SKY_MID := Color("#1d2f29")
const C_SKY_HI := Color("#2a3d44")
const C_SKY_TOP := Color("#151b2a")
const C_GROUND := Color("#0b120f")
const C_TRUNK := Color("#1a2420")
const C_VINE := Color("#5d7a52")
const C_ROCK := Color("#5a6560")
const C_ROCK_HI := Color("#8a9690")
const C_CLOUD := Color(0.72, 0.8, 0.78, 0.55)
const C_CLOUD_HI := Color(0.86, 0.92, 0.9, 0.7)
const C_BIRD := Color("#26302c")
const C_BEAK := Color("#e0943a")
const C_SCRAP := Color("#7d8a85")
const C_SCRAP_D := Color("#3b4542")
const C_WING := Color("#9fb0a8")
const C_WING_D := Color("#56645e")
const C_PART := Color("#e8b860")
const C_TEXT := Color("#dfe8e2")
const C_DIM := Color("#8fa69a")
const C_GOOD := Color("#a8d8a0")
const C_WARN := Color("#e8a070")
const C_PANEL := Color(0.02, 0.05, 0.04, 0.86)

const SHIP_PATH := "res://art/glide/ship.png"
const LAYERS := [   # 林子（驾驶舱起飞那一套图，tools/sky_art.py）：[图, 横向视差, 竖向视差]
	["res://art/cockpit/sky/forest_far.png", 0.15, 0.25],
	["res://art/cockpit/sky/forest_midfar.png", 0.3, 0.45],
	["res://art/cockpit/sky/forest_mid.png", 0.55, 0.7],
	["res://art/cockpit/sky/forest_main.png", 0.85, 0.95],
]
const GROUND_Y := 242.0          # 镜头在最低时地面在屏幕上的 y
const SHIP_SX := 150.0           # 飞船在屏幕上的 x（往右飞，前面多看一点）
const SHIP_SY := 120.0           # 飞船高了以后，镜头让它停在屏幕这个 y

# ---------------------------------------------------------------- 状态
var runner: Node = null
var standalone := false
var goal := GOAL
var mode := "aim"                # aim / fly / land / result / win
var _auto := false

var pos := Vector2.ZERO          # x, h（h 往上为正）
var vel := Vector2.ZERO
var _pitch := 0.5
var _angle := deg_to_rad(50.0)
var _pulling := false
var _pull_t := 0.0
var _power := 0.0
var _wings := false              # 翅膀是不是张着（按住空格）
var _wing_u := 0.0               # 翅膀展开动画 0..1
var _cam := Vector2.ZERO         # 镜头：x = 世界 x 左边缘，y = 屏幕底边对应的世界 h
var _t := 0.0
var _run_t := 0.0                # 这一轮发射后过了多久（大嘴鸟按它往左飞）
var _land_t := 0.0
var _stalling := false
var _space_held := false

var runs := 0
var best := 0.0
var _record := false
var _line := 0

var obstacles: Array = []        # {kind, p: Vector2, r, alive, ph}
var _fx: Array = []              # 粒子 {p, v, life, max, c}
var _pops: Array = []            # 飘字 {text, p(屏幕), t, c}
var _rng := RandomNumberGenerator.new()
var _ship_tex: Texture2D
var _layer_tex: Array = []
var _font: Font


# ================================================================ 入口
## 剧本步骤：等飞过去才返回
func play(r: Node, st: Dictionary) -> String:
	runner = r
	if r != null and r.get("ff"):
		return ""
	_auto = r != null and str(r.get("auto")) != ""
	goal = float(st.get("goal", GOAL))
	_setup()
	await finished
	return ""


## 单独试玩（scenes/glide_test.tscn）
func start_standalone() -> void:
	standalone = true
	_setup()


func _setup() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	_font = UITheme.font()
	if ResourceLoader.exists(SHIP_PATH):
		_ship_tex = load(SHIP_PATH)
	for l in LAYERS:
		_layer_tex.append(load(l[0]) if ResourceLoader.exists(l[0]) else null)
	_new_run()


func _tx(k: String) -> String:
	return I18n.row_text(TXT[k])


# ================================================================ 一轮
func _new_run() -> void:
	runs += 1
	mode = "aim"
	pos = Vector2(0, 40)
	vel = Vector2.ZERO
	_pitch = _angle
	_pulling = false
	_power = 0.0
	_pull_t = 0.0
	_wings = false
	_wing_u = 0.0
	_record = false
	_cam = Vector2(pos.x - SHIP_SX, 0.0)
	_spawn_world()


## 每一轮障碍物摆法都不一样（seed = 第几轮）；残骸、大嘴鸟要飞远了才出现
func _spawn_world() -> void:
	_rng.seed = 7001 + runs * 31
	obstacles.clear()
	var x := 700.0
	while x < goal + 600.0:
		var roll := _rng.randf()
		var kind := "rock"
		if x > 1500.0 and roll < 0.12:
			kind = "bird"
		elif x > 2200.0 and roll < 0.28:
			kind = "scrap"
		elif roll < 0.5:
			kind = "cloud"
		# 高度：滑翔会经过的那一带（贴地到 300），偶尔高一点
		var h := _rng.randf_range(40.0, 300.0)
		if _rng.randf() < 0.2:
			h = _rng.randf_range(300.0, 520.0)
		obstacles.append({"kind": kind, "p": Vector2(x, h), "r": float(KINDS[kind]["r"]), "alive": true, "ph": _rng.randf() * TAU})
		x += _rng.randf_range(130.0, 230.0)


func _launch() -> void:
	vel = Vector2(cos(_angle), sin(_angle)) * LAUNCH_V * (0.4 + 0.6 * _power)
	_pitch = _angle
	mode = "fly"
	_run_t = 0.0
	_sfx("ship_whoosh", -4.0)
	_sfx("rope_throw", -8.0, 0.8)
	_burst(pos, 12, Color(0.6, 0.72, 0.55, 0.9), 70.0)


func _land() -> void:
	mode = "land"
	_land_t = 0.0
	_wings = false
	_sfx("ship_impact", -6.0)
	_burst(pos, 16, Color(0.35, 0.4, 0.37, 0.9), 70.0)


func _to_result() -> void:
	mode = "result"
	_land_t = 0.0
	_record = pos.x > best + 1.0
	if _record:
		best = pos.x
	# 弥洛的话：前三轮教东西，第 4 轮说风向要变（下一轮开始有顺风），之后在「教翅膀 / 掉得越高弹得越高」两句里换
	if runs < 4:
		_line = runs - 1
	elif runs == 4:
		_line = 3
	else:
		_line = 2 if runs % 2 == 0 else 4
	_sfx("tool_tap", -10.0)


func _win() -> void:
	mode = "win"
	best = maxf(best, pos.x)
	_wings = true
	_sfx("flight_arrive", -4.0)
	if not standalone:
		await get_tree().create_timer(2.5).timeout
		finished.emit()


## 顺风：第 5 轮起每轮多推一点，飞过去之前不回落（不会卡关）
func _tailwind() -> float:
	return maxf(0.0, float(runs - 4)) * TAIL_STEP


# ================================================================ 每帧
func _process(delta: float) -> void:
	if _font == null:
		return
	var dt := minf(delta, 1.0 / 30.0)
	_t += dt
	match mode:
		"aim":
			_aim_tick(dt)
		"fly":
			_fly_tick(dt)
		"land":
			_land_t += dt
			vel.x = move_toward(vel.x, 0.0, 400.0 * dt)
			pos.x += vel.x * dt
			pos.y = 0.0
			if _land_t > 1.0:
				_to_result()
		"result":
			_land_t += dt
			if _auto and _land_t > 2.0:
				_new_run()
		"win":
			pos += vel * dt
			vel.y = move_toward(vel.y, 60.0, 80.0 * dt)
	_wing_u = move_toward(_wing_u, 1.0 if _wings else 0.0, dt / WING_SEC)
	_fx_tick(dt)
	_cam_tick(dt)
	queue_redraw()


func _aim_tick(dt: float) -> void:
	var up := _key_up()
	var dn := _key_down()
	if _auto:
		up = _angle < deg_to_rad(55.0)
		dn = false
		if not _pulling and _t > 0.6:
			_pulling = true
			_pull_t = 0.0
	_angle = clampf(_angle + (float(up) - float(dn)) * 1.1 * dt, ANG_MIN, ANG_MAX)
	_pitch = _angle
	if _pulling:
		_pull_t += dt
		var u := fmod(_pull_t, PULL_PERIOD) / PULL_PERIOD
		_power = 1.0 - absf(1.0 - 2.0 * u)          # 0 → 1 → 0 来回走
		if _auto and _power > 0.95:
			_pulling = false
			_launch()


func _fly_tick(dt: float) -> void:
	_run_t += dt
	var up := _key_up()
	var dn := _key_down()
	var want_wings := _space_held
	if _auto:
		want_wings = _auto_wings()
		up = false
		dn = false
	if want_wings != _wings:
		_wings = want_wings
		_sfx("hatch_open" if _wings else "hatch_close", -12.0, 1.4)
	var s := vel.length()
	var gam := vel.angle()
	_stalling = false
	if _wings:
		# ---- 展翅膀：机头回到滑翔角（↑↓ 微调），速度方向往机头转，付诱导阻力
		var trim := GLIDE_PITCH + (float(up) - float(dn)) * TRIM
		_pitch = move_toward(_pitch, trim, PITCH_RATE * dt)
		var lift_k := clampf((s - STALL_0) / (STALL_S - STALL_0), 0.0, 1.0)
		if lift_k < 1.0:
			_pitch -= (1.0 - lift_k) * 1.2 * dt          # 失速：机头往下掉
			_stalling = lift_k < 0.6 and pos.y > 30.0
		var aoa := wrapf(_pitch - gam, -PI, PI)
		var lim := LIFT * s * lift_k * dt
		var rot := clampf(aoa, -lim, lim)
		vel = vel.rotated(rot)
		var k := OPEN_D0 + OPEN_D1 * aoa * aoa
		for o in obstacles:                           # 在云团里：阻力大
			if o["alive"] and o["kind"] == "cloud" and (o["p"] as Vector2).distance_to(pos) < float(o["r"]):
				k += 1.2
		vel *= (1.0 - IND * absf(rot)) * exp(-k * dt)
		vel.x += _tailwind() * dt
	else:
		# ---- 收翅膀：纯抛物线，往下掉时横向速度很快没了 → 几乎垂直往下
		_pitch = gam
		if vel.y < 0.0:
			vel.x *= exp(-FOLD_KX * dt)
		vel *= exp(-FOLD_D * dt)
	if pos.y > CEIL_H:
		vel *= exp(-(pos.y - CEIL_H) * 0.004 * dt)
	vel.y -= G * dt
	pos += vel * dt
	_collide()
	if pos.x >= goal:
		_win()
		return
	if pos.y <= 0.0:
		pos.y = 0.0
		_land()


func _collide() -> void:
	for o in obstacles:
		if not o["alive"]:
			continue
		var op: Vector2 = o["p"]
		if o["kind"] == "bird":
			op = _bird_pos(o)
		var r: float = float(o["r"]) + HIT_R
		if op.distance_to(pos) > r:
			continue
		var kind: String = o["kind"]
		var kd: Dictionary = KINDS[kind]
		var from_above := pos.y > op.y - 2.0 and vel.y < 0.0
		if not _wings and from_above:
			_bounce(o, op, kd)
		elif kind == "cloud":
			continue                                    # 云团：穿过去（阻力在 _fly_tick 里算）
		else:
			o["alive"] = false
			vel *= float(kd["hit"])
			vel.y = minf(vel.y, -40.0)
			_pop(_tx("bump"), _to_screen(pos) + Vector2(0, -16), C_WARN)
			_sfx("debris_bump", -4.0)
			_burst(op, 10, C_ROCK, 60.0)


## 收着翅膀砸下去：掉得越快弹得越高
func _bounce(o: Dictionary, op: Vector2, kd: Dictionary) -> void:
	var kind: String = o["kind"]
	var sp: float = clampf(0.5 * absf(vel.y) + BOUNCE_BASE, BOUNCE_MIN, BOUNCE_MAX) * float(kd["bounce"])
	var big := sp > BIG_BOUNCE
	vel = Vector2(cos(BOUNCE_ANG), sin(BOUNCE_ANG)) * sp
	_pitch = BOUNCE_ANG
	pos.y = maxf(pos.y, op.y + float(o["r"]) * 0.5)
	if kind != "cloud":
		o["alive"] = false
	else:
		o["r"] = float(o["r"]) * 0.7                   # 云被砸散一圈
		if float(o["r"]) < 10.0:
			o["alive"] = false
	_pop(_tx("big") if big else _tx("bounce"), _to_screen(pos) + Vector2(0, -18), C_GOOD if big else C_TEXT)
	match kind:
		"rock":
			_sfx("debris_bump", -2.0, 1.2)
			_burst(op, 12, C_ROCK_HI, 80.0)
		"cloud":
			_sfx("cloud_wind", -10.0, 1.4)
			_burst(op, 10, C_CLOUD_HI, 50.0)
		"bird":
			_sfx("repair_boing", -2.0)
			_burst(op, 8, C_BEAK, 70.0)
		"scrap":
			_sfx("metal_clank", -2.0)
			_burst(op, 12, C_SCRAP, 90.0)
	if big:
		_sfx("burn_ding", -12.0, 1.3)


func _bird_pos(o: Dictionary) -> Vector2:
	var p: Vector2 = o["p"]
	return p + Vector2(-18.0 * _run_t, 10.0 * sin(_run_t * 2.2 + float(o["ph"])))


func _cam_tick(dt: float) -> void:
	var want_x := pos.x - SHIP_SX
	var want_y := maxf(0.0, pos.y - (GROUND_Y - SHIP_SY))   # 飞船高过这一截才往上跟，跟的时候让它停在屏幕 SHIP_SY
	_cam.x = want_x if mode != "land" else lerpf(_cam.x, want_x, 1.0 - exp(-6.0 * dt))
	_cam.y = lerpf(_cam.y, want_y, 1.0 - exp(-6.0 * dt))


# ================================================================ 输入
func _key_up() -> bool:
	return Input.is_key_pressed(KEY_UP) or Input.is_key_pressed(KEY_W)


func _key_down() -> bool:
	return Input.is_key_pressed(KEY_DOWN) or Input.is_key_pressed(KEY_S)


func _input(event: InputEvent) -> void:
	if _font == null or _auto:
		return
	var ke := event as InputEventKey
	if ke == null or ke.echo:
		return
	var k: int = ke.keycode
	var pressed := ke.pressed
	if k == KEY_SPACE:
		_space_held = pressed
		match mode:
			"aim":
				if pressed and not _pulling:
					_pulling = true
					_pull_t = 0.0
					_sfx("branch_drag", -10.0)
				elif not pressed and _pulling:
					_pulling = false
					_launch()
			"result":
				if pressed and _land_t > 0.4:
					_new_run()
					_pulling = true                 # 接着按住就是在拉弹弓，松手发射
					_pull_t = 0.0
					_sfx("branch_drag", -10.0)
			"win":
				if standalone and pressed:
					_restart_all()
	if k in [KEY_SPACE, KEY_UP, KEY_DOWN, KEY_W, KEY_S]:
		get_viewport().set_input_as_handled()


func _restart_all() -> void:
	runs = 0
	best = 0.0
	_new_run()


# ================================================================ 自动玩（QA / 剧本里自动玩时也能飞过去）
## 过了最高点张翅膀；正前下方有障碍物就收翅膀砸下去
func _auto_wings() -> bool:
	if vel.y > 0.0 and not _wings:
		return false
	for o in obstacles:
		if not o["alive"] or o["kind"] == "cloud":
			continue
		var op: Vector2 = o["p"] if o["kind"] != "bird" else _bird_pos(o)
		var dx := op.x - pos.x
		var dh := pos.y - op.y
		if dh > 0.0 and dx > 0.0 and dx < dh * 0.35 + 14.0:
			return false
	return true


# ================================================================ 特效、声音
func _burst(at: Vector2, n: int, c: Color, sp: float) -> void:
	for i in n:
		var a := _rng.randf() * TAU
		var life := _rng.randf_range(0.35, 0.8)
		_fx.append({"p": at, "v": Vector2(cos(a), sin(a)) * _rng.randf_range(sp * 0.3, sp), "life": life, "max": life, "c": c})


func _fx_tick(dt: float) -> void:
	for f in _fx:
		f["life"] = float(f["life"]) - dt
		f["p"] = (f["p"] as Vector2) + (f["v"] as Vector2) * dt
		f["v"] = (f["v"] as Vector2) * exp(-2.0 * dt) + Vector2(0, -60.0 * dt)
	_fx = _fx.filter(func(f): return float(f["life"]) > 0.0)
	for p in _pops:
		p["t"] = float(p["t"]) + dt
	_pops = _pops.filter(func(p): return float(p["t"]) < 1.1)
	# 滑翔时机尾拖一道淡淡的气流
	if mode == "fly" and _wings and vel.length() > 120.0 and fmod(_t, 0.06) < dt:
		var back := Vector2(cos(_pitch), sin(_pitch)) * -12.0
		_fx.append({"p": pos + back, "v": Vector2.ZERO, "life": 0.5, "max": 0.5, "c": Color(C_WING, 0.5)})


func _pop(text: String, at: Vector2, c: Color) -> void:
	_pops.append({"text": text, "p": at, "t": 0.0, "c": c})


func _sfx(n: String, db: float, pitch := 1.0) -> void:
	if runner != null and runner.get("dlg") != null:
		var f: Callable = runner.dlg.sfx
		if f.is_valid():
			f.call(n, db, pitch)
			return
	for ext in [".wav", ".ogg", ".mp3"]:
		var path: String = "res://audio/sfx/" + n + ext
		if ResourceLoader.exists(path):
			var p := AudioStreamPlayer.new()
			p.stream = load(path)
			p.volume_db = db
			p.pitch_scale = pitch
			add_child(p)
			p.play()
			p.finished.connect(p.queue_free)
			return


# ================================================================ 画
func _to_screen(w: Vector2) -> Vector2:
	return Vector2(round(w.x - _cam.x), round(GROUND_Y - (w.y - _cam.y)))


func _draw() -> void:
	if _font == null:
		return
	_draw_sky()
	_draw_layers()
	_draw_ground()
	_draw_sling()
	_draw_goal()
	_draw_best()
	for o in obstacles:
		if o["alive"]:
			_draw_obstacle(o)
	_draw_fx()
	_draw_ship()
	_draw_hud()
	if mode == "result":
		_draw_result()
	elif mode == "win":
		_draw_win()


## 天：越往上越暗、越偏蓝（往云层、往天外去）；分成整像素的色带，不做平滑渐变
func _draw_sky() -> void:
	var bands := 18
	for i in bands:
		var y0 := float(i) * 270.0 / bands
		var h_world := _cam.y + (GROUND_Y - y0)        # 这一带对应的世界高度
		var u := clampf(h_world / 1400.0, 0.0, 1.0)
		var c: Color
		if u < 0.3:
			c = C_SKY_LO.lerp(C_SKY_MID, u / 0.3)
		elif u < 0.7:
			c = C_SKY_MID.lerp(C_SKY_HI, (u - 0.3) / 0.4)
		else:
			c = C_SKY_HI.lerp(C_SKY_TOP, (u - 0.7) / 0.3)
		draw_rect(Rect2(0, floor(y0), 480, ceil(270.0 / bands) + 1), c)


func _draw_layers() -> void:
	for i in LAYERS.size():
		var tex: Texture2D = _layer_tex[i]
		if tex == null:
			continue
		var px: float = LAYERS[i][1]
		var py: float = LAYERS[i][2]
		var w := float(tex.get_width())
		var ox := -fposmod(_cam.x * px, w)
		var oy: float = round(GROUND_Y + 6.0 + _cam.y * py - tex.get_height())
		if oy > 270.0:
			continue
		var x := ox
		while x < 480.0:
			draw_texture(tex, Vector2(round(x), oy))
			x += w


func _draw_ground() -> void:
	var gy := GROUND_Y + _cam.y
	if gy < 270.0:
		draw_rect(Rect2(0, round(gy), 480, 270.0 - round(gy) + 1.0), C_GROUND)


## 藤蔓弹弓：起点两边两根树干，瞄准时藤蔓拉到飞船屁股上
func _draw_sling() -> void:
	var base := _to_screen(Vector2(0, 0))
	if base.x < -40.0 or base.x > 520.0:
		return
	var l := base + Vector2(-26, 0)
	var r := base + Vector2(10, 0)
	draw_rect(Rect2(l.x - 3, l.y - 70, 6, 70), C_TRUNK)
	draw_rect(Rect2(r.x - 3, r.y - 64, 6, 64), C_TRUNK)
	var lt := l + Vector2(0, -66)
	var rt := r + Vector2(0, -60)
	if mode == "aim":
		var tail := _to_screen(pos) - Vector2(cos(_angle), -sin(_angle)) * (14.0 + 26.0 * _power)
		draw_line(lt, tail, C_VINE, 1.0)
		draw_line(rt, tail, C_VINE, 1.0)
	else:
		draw_line(lt, rt + Vector2(0, -2), C_VINE, 1.0)


## 终点：林子上空的云缝（一道亮的竖条，飞过去就算出去了）
func _draw_goal() -> void:
	var s := _to_screen(Vector2(goal, 0))
	if s.x < -20.0 or s.x > 500.0:
		return
	for y in range(0, 270, 6):
		draw_rect(Rect2(s.x, y, 2, 3), Color(0.85, 0.9, 0.82, 0.5))


func _draw_best() -> void:
	if best <= 0.0:
		return
	var s := _to_screen(Vector2(best, 0))
	if s.x < -60.0 or s.x > 540.0:
		return
	var top := minf(s.y, 262.0)
	draw_rect(Rect2(s.x, top - 30, 1, 30), C_WARN)
	draw_rect(Rect2(s.x + 1, top - 30, 6, 4), C_WARN)
	_text(_tx("best"), Vector2(s.x + 4, top - 46), C_WARN, 14, HORIZONTAL_ALIGNMENT_LEFT)


func _draw_obstacle(o: Dictionary) -> void:
	var kind: String = o["kind"]
	var wp: Vector2 = o["p"] if kind != "bird" else _bird_pos(o)
	var s := _to_screen(wp)
	var r: float = o["r"]
	if s.x < -40.0 or s.x > 520.0 or s.y < -40.0 or s.y > 310.0:
		return
	match kind:
		"rock":
			var pts := PackedVector2Array()
			var n := 7
			for i in n:
				var a := TAU * i / n + float(o["ph"])
				var rr := r * (0.75 + 0.25 * sin(float(o["ph"]) * 3.0 + i * 1.7))
				pts.append((s + Vector2(cos(a), sin(a)) * rr).round())
			draw_colored_polygon(pts, C_ROCK)
			draw_rect(Rect2(s.x - r * 0.4, s.y - r * 0.7, r * 0.6, 2), C_ROCK_HI)
		"cloud":
			for i in 4:
				var off := Vector2((i - 1.5) * r * 0.5, sin(float(o["ph"]) + i) * 3.0)
				draw_circle((s + off).round(), r * (0.55 if i % 3 == 0 else 0.7), C_CLOUD)
			draw_rect(Rect2(s.x - r * 0.6, s.y - r * 0.55, r * 0.9, 2), C_CLOUD_HI)
		"bird":
			var flap := int(_t * 8.0 + float(o["ph"])) % 2
			draw_rect(Rect2(s.x - 7, s.y - 3, 12, 7), C_BIRD)
			draw_rect(Rect2(s.x - 12, s.y - 2, 5, 4), C_BEAK)          # 往左飞：嘴在左边
			draw_rect(Rect2(s.x - 12, s.y + 1, 4, 1), Color("#b86a24"))
			draw_rect(Rect2(s.x - 4, s.y - 2, 1, 1), C_TEXT)           # 眼睛（不用纯白：C_TEXT）
			if flap == 0:
				draw_rect(Rect2(s.x - 2, s.y - 8, 6, 5), C_BIRD)
			else:
				draw_rect(Rect2(s.x - 2, s.y + 4, 6, 4), C_BIRD)
		"scrap":
			var a2 := sin(_t * 1.5 + float(o["ph"])) * 0.3
			draw_set_transform(s, a2, Vector2.ONE)
			draw_rect(Rect2(-r, -r * 0.5, r * 2.0, r), C_SCRAP_D)
			draw_rect(Rect2(-r + 1, -r * 0.5 + 1, r * 2.0 - 2, r - 3), C_SCRAP)
			draw_rect(Rect2(-r + 3, -r * 0.5 + 2, 1, 1), C_ROCK_HI)
			draw_rect(Rect2(r - 4, -r * 0.5 + 2, 1, 1), C_ROCK_HI)
			draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


func _draw_fx() -> void:
	for f in _fx:
		var s := _to_screen(f["p"])
		var c: Color = f["c"]
		c.a *= clampf(float(f["life"]) / float(f["max"]), 0.0, 1.0)
		draw_rect(Rect2(s.x, s.y, 2, 2), c)


## 飞船 + 翅膀：侧面看，翅膀是船背上方一道薄板，张开时往前后伸长、翼尖翘起；收起来只剩贴在船背上的一小截
func _draw_ship() -> void:
	var s := _to_screen(pos)
	if mode == "aim":
		s -= Vector2(cos(_angle), -sin(_angle)) * (26.0 * _power)
	var ang := -_pitch
	if mode == "land" or mode == "result":
		ang = 0.0
	var shake := Vector2.ZERO
	if _stalling and mode == "fly":
		shake = Vector2(round(sin(_t * 40.0)), 0)
	draw_set_transform(s + shake, ang, Vector2.ONE)
	var span := roundf(lerpf(6.0, 34.0, _wing_u))          # 半个翼展（像素）
	var wy := roundf(lerpf(-6.0, -9.0, _wing_u))           # 翅膀高度（船背上方一点）
	draw_rect(Rect2(-span, wy, span * 2.0, 2), C_WING_D)
	draw_rect(Rect2(-span, wy, span * 2.0, 1), C_WING)
	if _wing_u > 0.5:                                       # 张开时翼尖往上翘一格
		draw_rect(Rect2(-span, wy - 1, 2, 1), C_WING)
		draw_rect(Rect2(span - 2, wy - 1, 2, 1), C_WING)
	if _ship_tex != null:
		draw_texture(_ship_tex, Vector2(-_ship_tex.get_width() / 2.0, -_ship_tex.get_height() / 2.0).round())
	else:
		draw_rect(Rect2(-14, -5, 28, 10), C_ROCK_HI)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


func _draw_hud() -> void:
	# ---- 顶上：距离条（终点、上次）
	var bx := 90.0
	var bw := 300.0
	draw_rect(Rect2(bx, 10, bw, 1), C_DIM)
	var u := clampf(pos.x / goal, 0.0, 1.0)
	draw_rect(Rect2(bx, 9, round(bw * u), 3), C_PART)
	if best > 0.0:
		draw_rect(Rect2(bx + round(bw * clampf(best / goal, 0.0, 1.0)), 6, 1, 8), C_WARN)
	draw_rect(Rect2(bx + bw, 5, 1, 10), C_GOOD)
	_text(_tx("m") % int(pos.x / M_PER_PX), Vector2(bx - 6, 4), C_TEXT, 14, HORIZONTAL_ALIGNMENT_RIGHT)
	_text(_tx("m") % int(goal / M_PER_PX), Vector2(bx + bw + 6, 4), C_GOOD, 14, HORIZONTAL_ALIGNMENT_LEFT)
	# ---- 瞄准：角度虚线 + 力度条
	if mode == "aim":
		var s := _to_screen(pos)
		for i in range(1, 7):
			var d := Vector2(cos(_angle), -sin(_angle)) * (12.0 * i + 10.0)
			draw_rect(Rect2((s + d).round(), Vector2(1, 1)), Color(C_TEXT, 0.7))
		draw_rect(Rect2(8, 60, 4, 60), C_PANEL)
		draw_rect(Rect2(8, 60 + round(60.0 * (1.0 - _power)), 4, round(60.0 * _power)), C_PART)
	# ---- 失速、顺风提示
	if mode == "fly" and _stalling:
		_text(_tx("stall"), _to_screen(pos) + Vector2(0, 14), C_WARN, 14, HORIZONTAL_ALIGNMENT_CENTER)
	if _tailwind() > 0.0 and mode in ["aim", "fly"]:
		_text(_tx("tailwind") % int(_tailwind()), Vector2(472, 22), C_GOOD, 14, HORIZONTAL_ALIGNMENT_RIGHT)
	# ---- 飘字
	for p in _pops:
		var t: float = p["t"]
		var c: Color = p["c"]
		c.a = clampf(1.4 - t * 1.3, 0.0, 1.0)
		_text(p["text"], (p["p"] as Vector2) + Vector2(0, -round(t * 14.0)), c, 14, HORIZONTAL_ALIGNMENT_CENTER)
	# ---- 底下：按键
	var keys := ""
	match mode:
		"aim":
			keys = _tx("aim")
		"fly":
			keys = _tx("fly")
	if keys != "":
		draw_rect(Rect2(0, 252, 480, 18), C_PANEL)
		_text(keys, Vector2(240, 254), C_DIM, 14, HORIZONTAL_ALIGNMENT_CENTER)


## 落地以后：距离、新纪录、弥洛一句话；空格再弹
func _draw_result() -> void:
	draw_rect(Rect2(60, 70, 360, 80), C_PANEL)
	draw_rect(Rect2(60, 70, 360, 1), C_DIM)
	_text(_tx("landed") % int(pos.x / M_PER_PX), Vector2(240, 80), C_PART, 14, HORIZONTAL_ALIGNMENT_CENTER)
	if _record:
		_text(_tx("record"), Vector2(240, 98), C_GOOD, 14, HORIZONTAL_ALIGNMENT_CENTER)
	var line: Array = TXT["miluo"][_line]
	var said := I18n.row_text(line)
	_text("「" + said + "」" if I18n.is_zh() else "\"" + said + "\"", Vector2(240, 120), C_DIM, 14, HORIZONTAL_ALIGNMENT_CENTER)
	draw_rect(Rect2(0, 252, 480, 18), C_PANEL)
	_text(_tx("again"), Vector2(240, 254), C_DIM, 14, HORIZONTAL_ALIGNMENT_CENTER)


func _draw_win() -> void:
	draw_rect(Rect2(0, 0, 480, 270), Color(0.8, 0.86, 0.8, 0.12))
	_text(_tx("through"), Vector2(240, 110), C_TEXT, 28, HORIZONTAL_ALIGNMENT_CENTER)
	if standalone:
		draw_rect(Rect2(0, 252, 480, 18), C_PANEL)
		_text(_tx("again_win"), Vector2(240, 254), C_DIM, 14, HORIZONTAL_ALIGNMENT_CENTER)


func _text(s: String, at: Vector2, c: Color, size: int, align: int) -> void:
	# at = 字的左上角（align 居中 / 靠右时 at.x 是中心 / 右边）
	var w := _font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
	var x := at.x
	if align == HORIZONTAL_ALIGNMENT_CENTER:
		x -= w / 2.0
	elif align == HORIZONTAL_ALIGNMENT_RIGHT:
		x -= w
	var base := at.y + _font.get_ascent(size)
	draw_string(_font, Vector2(round(x), round(base) + 1), s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, Color(0.0, 0.03, 0.02, c.a * 0.8))
	draw_string(_font, Vector2(round(x), round(base)), s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, c)
