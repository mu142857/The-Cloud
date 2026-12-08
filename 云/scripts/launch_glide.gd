extends Control
## 弹射滑翔（原型，12-08 作者：「类似 flash 发射飞行小游戏的感觉……把主角通过某种方式发射出去，然后让主角在天空中滑翔，
## 看到障碍物以后可以按键去踩在障碍物上然后弹射起步，飞的更远。」「就直接飞船呢，尝试一下」）。
## 这是要做成全游戏主机制的那套玩法的第一版手感原型：先只有森林这一段（推进器坏了，鹿和弥洛用藤蔓弹弓把飞船弹出去）。
## 设计说明（为什么这么做、以后每章怎么变）见 docs/弹射滑翔_原型.md。
##
## 一轮 = 瞄准 → 滑翔 → 落地 → 弥洛的修理台（花零件改装）→ 再弹一次。飞到 GOAL 就穿出林子上空的云缝 = 通过。
## 没有「输」：每次落地都留一个「上次到这儿」的记号；连着几次没破纪录，会刮顺风（_tailwind）。
##
## 操作（不用输入映射，直接读键，和 cockpit_debris 一样）：
##   瞄准：↑↓ / W S 调角度；按住空格往后拉（力度条来回走），松手发射。
##   滑翔：↑↓ / W S 抬头 / 低头（俯冲攒速度，拉起把速度换成高度；拉太猛会失速）；
##         空格 = 往下踩（飞船猛地低头往下压 STOMP_SEC 秒，这期间从上面碰到障碍物就弹起来；越晚按、越贴着碰到弹得越高）；
##         Shift = 推进（烧油箱里的燃料，往机头方向推）。
##   修理台：↑↓ 选改装，回车 / E 买，空格再弹一次。
##
## 物理（单位：世界像素，h 往上为正，地面 h = 0；显示的「米」= 像素 / M_PER_PX）。数值用 Python 模拟调过（见文档「数值」）：
##   重力 G；机头角 _pitch 是玩家控制的，速度方向每秒最多往机头转 LIFT·速度（速度越快越听话；低于 STALL_S 开始失速、转不动，机头自己往下掉）；
##   往机头转的这一下要付「诱导阻力」：转多少弧度，速度乘 (1 - IND·弧度)——所以一直平飞会慢慢掉速，俯冲才能攒回来；
##   另有和攻角平方成正比的阻力（猛拉、猛压都亏）。
##
## 两种用法：
##   1）剧本步骤 {"do": "launch_glide", "goal": 5000}（story_runner.gd 的 COCKPIT_STEPS 里挂着，play(runner, st) 等到飞过去才返回 ""）。
##      跳节拍（ff）直接过；自动玩：自己弹、自己踩，飞不到就等顺风。剧本里暂时还没有地方用它（原型阶段）。
##   2）单独试玩：scenes/glide_test.tscn（编辑器里打开按 F6，或 godot --path . scenes/glide_test.tscn），飞过去以后可以接着玩。

signal finished

# ---------------------------------------------------------------- 数值
const G := 200.0                 # 重力（像素 / 秒²）
const LAUNCH_V := 400.0          # 满力度出膛速度
const LIFT := 0.010              # 速度方向往机头转：每秒最多 LIFT·速度 弧度
const IND := 0.30                # 诱导阻力：每转 1 弧度，速度 ×(1-IND)
const D0 := 0.04                 # 基础阻力（每秒）
const D1 := 0.6                  # 攻角阻力（每秒，× 攻角²）
const STALL_S := 100.0           # 低于它开始失速（转不动）
const STALL_0 := 60.0            # 低于它完全失速，机头往下掉
const PITCH_RATE := 2.2          # 机头每秒转多少弧度
const PITCH_MIN := -1.35
const PITCH_MAX := 1.2
const ANG_MIN := deg_to_rad(10.0)
const ANG_MAX := deg_to_rad(75.0)
const PULL_PERIOD := 1.3         # 力度条一来一回的时间
const STOMP_SEC := 0.38          # 往下踩持续多久
const STOMP_PITCH := -1.05       # 踩的时候机头压到多少
const STOMP_PUSH := 420.0        # 踩的时候额外往下的加速度
const PERFECT := 0.14            # 按下后这么短时间内碰到 = 踩得准
const BOOST := 170.0             # 推进加速度
const TANK0 := 0.8               # 油箱（秒）
const HIT_R := 7.0               # 飞船碰撞半径
const M_PER_PX := 5.0            # 显示用：5 像素 = 1 米
const GOAL := 5000.0             # 默认目标（像素）= 1000 米
const TAIL_STEP := 6.0           # 顺风每轮多多少（像素 / 秒²）
const PARTS_PER_M := 20.0        # 每飞 20 米给 1 个零件（落地时结算）
const CEIL_H := 1400.0           # 再往上空气稀薄：阻力加大

# 障碍物：弹起来的竖直速度、保留多少水平速度、没踩直接撞上的减速
const KINDS := {
	"rock":  {"bounce": 300.0, "keep": 0.95, "hit": 0.6, "r": 11.0},
	"cloud": {"bounce": 210.0, "keep": 1.0, "hit": 1.0, "r": 22.0},   # 云团：穿过去不撞，只是里面阻力大；踩它弹得低但不掉速
	"bird":  {"bounce": 430.0, "keep": 1.08, "hit": 0.5, "r": 10.0},  # 大嘴鸟：弹得最高，还往前送一下
	"scrap": {"bounce": 330.0, "keep": 1.0, "hit": 0.5, "r": 10.0},   # 金属残骸：踩不准会刮掉一块（keep 打折）
}

# 改装：[id, 每级效果说明用的 key, 每级价格]
const UPGRADES := [
	["sling", [12, 25, 45]],   # 藤蔓弹弓：出膛速度 +10% / 级
	["wing", [15, 30, 50]],    # 长机翼：诱导阻力 -10% / 级
	["belly", [10, 25, 40]],   # 结实机腹：踩不准也少掉速；撞上少掉速
	["tank", [10, 20, 35]],    # 油箱：推进时间 +60% / 级
]

const TXT := {
	"aim": ["↑↓ angle   hold Space to pull, release to launch", "↑↓ 角度   按住空格拉弹弓，松手发射", "↑↓ angle   maintenir Espace pour tendre, relâcher pour lancer"],
	"fly": ["↑↓ pitch   Space stomp   Shift boost", "↑↓ 抬头 / 低头   空格 往下踩   Shift 推进", "↑↓ tangage   Espace écraser   Maj poussée"],
	"shop_keys": ["↑↓ choose   Enter buy   Space launch again", "↑↓ 挑选   回车 改装   空格 再弹一次", "↑↓ choisir   Entrée acheter   Espace relancer"],
	"m": ["%d m", "%d 米", "%d m"],
	"best": ["last time", "上次到这儿", "la dernière fois"],
	"record": ["New record!", "新纪录！", "Nouveau record !"],
	"landed": ["Landed at %d m  (+%d parts)", "落在了 %d 米（路费 +%d 零件）", "Atterri à %d m  (+%d pièces)"],
	"parts": ["Parts %d", "零件 %d", "Pièces %d"],
	"perfect": ["Perfect!", "踩准了！", "Parfait !"],
	"good": ["Bounce", "弹起来了", "Rebond"],
	"scraped": ["Scraped…", "刮掉一块……", "Éraflé…"],
	"bump": ["Bump!", "撞上了", "Choc !"],
	"stall": ["Stalling", "失速了", "Décrochage"],
	"tailwind": ["Tailwind +%d", "顺风 +%d", "Vent arrière +%d"],
	"shop": ["Miluo's workbench", "弥洛的修理台", "L'établi de Miluo"],
	"max": ["max", "满了", "max"],
	"cost": ["%d parts", "%d 零件", "%d pièces"],
	"sling": ["Vine sling: launch faster", "藤蔓弹弓：弹得更快", "Fronde de lianes : lancer plus vite"],
	"wing": ["Long wings: glide farther", "长机翼：滑得更远", "Ailes longues : planer plus loin"],
	"belly": ["Sturdy belly: bumps hurt less", "结实机腹：撞上、踩歪都少掉速", "Ventre solide : moins de pertes aux chocs"],
	"tank": ["Fuel tank: boost longer", "油箱：推进更久", "Réservoir : poussée plus longue"],
	"miluo": [
		["Don't expect me to pull it again.", "别指望我再拉第二次。", "Ne compte pas sur moi pour retendre."],
		["…Fine. Once more.", "……行吧，再一次。", "… Bon. Encore une fois."],
		["Lean in when you fall, pull up when you're fast.", "往下掉的时候别慌，攒够了速度再抬头。", "Pique quand tu tombes, redresse quand tu vas vite."],
		["Stomp late. Late, I said.", "踩晚一点。我说的是晚一点。", "Écrase plus tard. Plus tard, j'ai dit."],
		["The deer says the wind is turning.", "鹿说风向要变了。", "Le cerf dit que le vent tourne."],
	],
	"through": ["Through the clouds!", "穿出云层了！", "À travers les nuages !"],
	"again": ["Space: fly again", "空格：再飞一次", "Espace : revoler"],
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

# ---------------------------------------------------------------- 状态
var runner: Node = null
var standalone := false
var goal := GOAL
var mode := "aim"                # aim / fly / land / shop / win
var _auto := false

var pos := Vector2.ZERO          # x, h（h 往上为正）
var vel := Vector2.ZERO
var _pitch := 0.5
var _angle := deg_to_rad(40.0)
var _pulling := false
var _pull_t := 0.0
var _power := 0.0
var _stomp_t := -1.0             # >= 0：正在踩，已经踩了多久
var _tank := TANK0
var _cam := Vector2.ZERO         # 镜头：x = 世界 x 左边缘，y = 屏幕底边对应的世界 h
var _t := 0.0
var _run_t := 0.0                # 这一轮发射后过了多久（大嘴鸟按它往左飞）
var _land_t := 0.0
var _stalling := false

var parts := 0
var run_parts := 0
var runs := 0
var best := 0.0
var _no_record := 0              # 连着几次没破纪录
var levels := {"sling": 0, "wing": 0, "belly": 0, "tank": 0}
var _shop_sel := 0
var _shop_line := 0
var _earned := 0                 # 这一轮按距离给的零件（修理台上显示）

var obstacles: Array = []        # {kind, p: Vector2, r, alive, ph}
var pickups: Array = []          # {p, alive}
var _fx: Array = []              # 粒子 {p, v, life, max, c}
var _pops: Array = []            # 飘字 {text, p(屏幕), t, c}
var _rng := RandomNumberGenerator.new()
var _ship_tex: Texture2D
var _layer_tex: Array = []
var _font: Font
var _players := {}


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
	focus_mode = Control.FOCUS_ALL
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
	_angle = deg_to_rad(40.0) if runs == 1 else _angle
	_pitch = _angle
	_pulling = false
	_power = 0.0
	_pull_t = 0.0
	_stomp_t = -1.0
	_tank = _tank_max()
	run_parts = 0
	_cam = Vector2(pos.x - SHIP_SX, 0.0)
	_spawn_world()


## 每一轮障碍物摆法都不一样（seed = 第几轮），但越往后越难：残骸、大嘴鸟要飞远了才出现
func _spawn_world() -> void:
	_rng.seed = 7001 + runs * 31
	obstacles.clear()
	pickups.clear()
	var x := 260.0
	while x < goal + 600.0:
		var roll := _rng.randf()
		var kind := "rock"
		if x > 900.0 and roll < 0.12:
			kind = "bird"
		elif x > 1500.0 and roll < 0.30:
			kind = "scrap"
		elif roll < 0.52:
			kind = "cloud"
		# 高度：大多在滑翔会经过的那一带（贴地到 200），偶尔高一点
		var h := _rng.randf_range(30.0, 200.0)
		if _rng.randf() < 0.2:
			h = _rng.randf_range(200.0, 380.0)
		obstacles.append({"kind": kind, "p": Vector2(x, h), "r": float(KINDS[kind]["r"]), "alive": true, "ph": _rng.randf() * TAU})
		# 零件：障碍物后面上下各撒一两颗
		for _i in _rng.randi_range(1, 2):
			pickups.append({"p": Vector2(x + _rng.randf_range(30.0, 90.0), clampf(h + _rng.randf_range(-70.0, 90.0), 20.0, 480.0)), "alive": true})
		x += _rng.randf_range(90.0, 160.0)


func _launch() -> void:
	var v: float = LAUNCH_V * (0.45 + 0.55 * _power) * (1.0 + 0.10 * float(levels["sling"]))
	vel = Vector2(cos(_angle), sin(_angle)) * v
	_pitch = _angle
	mode = "fly"
	_run_t = 0.0
	_sfx("ship_whoosh", -4.0)
	_sfx("rope_throw", -8.0, 0.8)
	_burst(pos, 10, Color(0.6, 0.72, 0.55, 0.9), 60.0)


func _land() -> void:
	mode = "land"
	_land_t = 0.0
	_sfx("ship_impact", -6.0)
	_burst(pos, 16, Color(0.35, 0.4, 0.37, 0.9), 70.0)


func _to_shop() -> void:
	var d := pos.x
	_earned = int(d / M_PER_PX / PARTS_PER_M)
	run_parts += _earned
	parts += run_parts
	run_parts = 0
	if d > best + 1.0:
		_no_record = 0
		_pop(_tx("record"), Vector2(240, 34), C_GOOD)
		best = d
	else:
		_no_record += 1
	mode = "shop"
	# 弥洛的话：前三轮教东西，第 4 轮说风向要变（下一轮开始有顺风），之后在「俯冲 / 晚点踩」两句里换
	_shop_line = 4 if runs == 4 else (mini(runs - 1, 3) if runs < 4 else 2 + runs % 2)
	_sfx("tool_tap", -10.0)


func _win() -> void:
	mode = "win"
	best = maxf(best, pos.x)
	parts += run_parts
	run_parts = 0
	_sfx("flight_arrive", -4.0)
	if not standalone:
		await get_tree().create_timer(2.5).timeout
		finished.emit()


func _tank_max() -> float:
	return TANK0 * (1.0 + 0.6 * float(levels["tank"]))


## 顺风：第 5 轮起每轮多推一点，飞过去之前不回落（不会卡关；Python 模拟里一次都不踩的玩法第 11 轮也能过）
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
			vel.x = move_toward(vel.x, 0.0, 260.0 * dt)
			pos.x += vel.x * dt
			pos.y = 0.0
			if _land_t > 1.4:
				_to_shop()
		"shop":
			if _auto:
				_auto_shop()
		"win":
			pos += vel * dt
			vel.y = move_toward(vel.y, 80.0, 60.0 * dt)
	_fx_tick(dt)
	_cam_tick(dt)
	queue_redraw()


func _aim_tick(dt: float) -> void:
	var up := _key_up()
	var dn := _key_down()
	if _auto:
		up = _angle < deg_to_rad(52.0)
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
	var s := vel.length()
	var gam := vel.angle()
	var up := _key_up()
	var dn := _key_down()
	var boost := Input.is_key_pressed(KEY_SHIFT)
	if _auto:
		var ai := _auto_fly()
		up = ai.x > 0.0
		dn = ai.x < 0.0
		boost = ai.y > 0.0
	# ---- 机头
	if _stomp_t >= 0.0:
		_stomp_t += dt
		_pitch = move_toward(_pitch, STOMP_PITCH, 7.0 * dt)
		vel.y -= STOMP_PUSH * dt
		if _stomp_t > STOMP_SEC:
			_stomp_t = -1.0
	else:
		_pitch = clampf(_pitch + (float(up) - float(dn)) * PITCH_RATE * dt, PITCH_MIN, PITCH_MAX)
	# ---- 失速：慢了转不动，机头自己往下掉
	var lift_k := clampf((s - STALL_0) / (STALL_S - STALL_0), 0.0, 1.0)
	_stalling = lift_k < 0.6 and pos.y > 30.0
	if lift_k < 1.0 and _stomp_t < 0.0:
		_pitch = move_toward(_pitch, -0.8, (1.0 - lift_k) * 1.6 * dt)
	# ---- 速度方向往机头转（升力），付诱导阻力
	var aoa := wrapf(_pitch - gam, -PI, PI)
	var lim := LIFT * s * lift_k * dt
	var rot := clampf(aoa, -lim, lim)
	vel = vel.rotated(rot)
	var ind: float = IND * (1.0 - 0.10 * float(levels["wing"]))
	vel *= 1.0 - ind * absf(rot)
	# ---- 重力、阻力
	vel.y -= G * dt
	var k := D0 + D1 * aoa * aoa
	if pos.y > CEIL_H:
		k += (pos.y - CEIL_H) * 0.004
	for o in obstacles:                               # 在云团里：阻力大
		if o["alive"] and o["kind"] == "cloud" and (o["p"] as Vector2).distance_to(pos) < float(o["r"]):
			k += 1.1
	vel *= exp(-k * dt)
	vel.x += _tailwind() * dt
	# ---- 推进
	if boost and _tank > 0.0:
		_tank = maxf(0.0, _tank - dt)
		vel += Vector2(cos(_pitch), sin(_pitch)) * BOOST * dt
		if fmod(_t, 0.05) < dt:
			_spark(pos - Vector2(cos(_pitch), sin(_pitch)) * 14.0, Color(1.0, 0.75, 0.4, 0.95))
		_loop_sfx("engine_boost", true)
	else:
		_loop_sfx("engine_boost", false)
	pos += vel * dt
	_collide()
	if pos.x >= goal:
		_win()
		return
	if pos.y <= 0.0:
		pos.y = 0.0
		# 擦地：够快、够平就弹一下（掉速），否则落地
		if vel.length() > 150.0 and vel.angle() > -0.4:
			vel.y = absf(vel.y) * 0.35 + 30.0
			vel.x *= 0.7
			_sfx("scrape", -8.0)
			_burst(pos, 6, Color(0.35, 0.42, 0.37, 0.8), 40.0)
		else:
			_land()


func _collide() -> void:
	for o in obstacles:
		if not o["alive"]:
			continue
		var op: Vector2 = o["p"]
		if o["kind"] == "bird":
			op = _bird_pos(o)
		var r: float = o["r"] + HIT_R
		if op.distance_to(pos) > r:
			continue
		var kind: String = o["kind"]
		var kd: Dictionary = KINDS[kind]
		var from_above := pos.y > op.y - 2.0
		if _stomp_t >= 0.0 and from_above:
			_bounce(o, op, kd)
		elif kind == "cloud":
			continue                                    # 云团：穿过去（阻力在 _fly_tick 里算）
		else:
			o["alive"] = false
			var keep: float = lerpf(float(kd["hit"]), 1.0, 0.12 * float(levels["belly"]))
			vel *= keep
			vel.y = minf(vel.y, -30.0)
			_pop(_tx("bump"), _to_screen(pos) + Vector2(0, -16), C_WARN)
			_sfx("debris_bump", -4.0)
			_burst(op, 10, C_ROCK, 60.0)
	for p in pickups:
		if p["alive"] and (p["p"] as Vector2).distance_to(pos) < 14.0:
			p["alive"] = false
			run_parts += 1
			_sfx("pickup", -12.0, 1.2 + 0.05 * float(run_parts % 6))
			_tank = minf(_tank + 0.15, _tank_max())   # 零件顺便补一点油


func _bounce(o: Dictionary, op: Vector2, kd: Dictionary) -> void:
	var kind: String = o["kind"]
	var perfect := _stomp_t <= PERFECT
	var up: float = float(kd["bounce"]) * (1.12 if perfect else 0.88)
	var keep: float = kd["keep"]
	var label := _tx("perfect") if perfect else _tx("good")
	var col := C_GOOD if perfect else C_TEXT
	if kind == "scrap" and not perfect:
		keep = lerpf(0.72, 0.95, float(levels["belly"]) / 3.0)
		label = _tx("scraped")
		col = C_WARN
	vel.x = maxf(vel.x * keep, 120.0) + (40.0 if perfect else 0.0)
	vel.y = up
	_pitch = 0.5
	_stomp_t = -1.0
	pos.y = maxf(pos.y, op.y + float(o["r"]) * 0.5)
	if kind != "cloud":
		o["alive"] = false
	else:
		o["r"] = float(o["r"]) * 0.7                   # 云被踩散一点
		if float(o["r"]) < 10.0:
			o["alive"] = false
	_pop(label, _to_screen(pos) + Vector2(0, -18), col)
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
	if perfect:
		_sfx("burn_ding", -12.0, 1.3)


func _bird_pos(o: Dictionary) -> Vector2:
	var p: Vector2 = o["p"]
	return p + Vector2(-18.0 * _run_t, 10.0 * sin(_run_t * 2.2 + float(o["ph"])))


func _cam_tick(dt: float) -> void:
	var want_x := pos.x - SHIP_SX
	var want_y := maxf(0.0, pos.y - 150.0)            # 飞船高过 150 才往上跟
	if mode == "aim":
		want_x = pos.x - SHIP_SX
	_cam.x = want_x if mode != "land" else lerpf(_cam.x, want_x, 1.0 - exp(-6.0 * dt))
	_cam.y = lerpf(_cam.y, want_y, 1.0 - exp(-5.0 * dt))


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
	var space := k == KEY_SPACE
	var pressed := ke.pressed
	match mode:
		"aim":
			if space and pressed and not _pulling:
				_pulling = true
				_pull_t = 0.0
				_sfx("branch_drag", -10.0)
			elif space and not pressed and _pulling:
				_pulling = false
				_launch()
		"fly":
			if space and pressed and _stomp_t < 0.0:
				_stomp_t = 0.0
				_sfx("flight_bump", -12.0, 1.3)
		"shop":
			if not pressed:
				return
			if k == KEY_UP or k == KEY_W:
				_shop_sel = (_shop_sel + UPGRADES.size() - 1) % UPGRADES.size()
				_sfx("ui_click", -14.0)
			elif k == KEY_DOWN or k == KEY_S:
				_shop_sel = (_shop_sel + 1) % UPGRADES.size()
				_sfx("ui_click", -14.0)
			elif k == KEY_ENTER or k == KEY_KP_ENTER or k == KEY_E:
				_buy(_shop_sel)
			elif space:
				_new_run()
		"win":
			if standalone and space and pressed:
				_restart_all()
	if k in [KEY_SPACE, KEY_UP, KEY_DOWN, KEY_W, KEY_S, KEY_ENTER, KEY_KP_ENTER, KEY_E]:
		get_viewport().set_input_as_handled()


func _buy(i: int) -> bool:
	var id: String = UPGRADES[i][0]
	var prices: Array = UPGRADES[i][1]
	var lv: int = levels[id]
	if lv >= prices.size() or parts < int(prices[lv]):
		_sfx("pipe_dull", -10.0)
		return false
	parts -= int(prices[lv])
	levels[id] = lv + 1
	_sfx("wrench", -6.0)
	return true


func _restart_all() -> void:
	parts = 0
	runs = 0
	best = 0.0
	_no_record = 0
	for id in levels:
		levels[id] = 0
	_new_run()


# ================================================================ 自动玩（QA / 跳过时也能飞过去）
## 返回 (机头：1 抬 / -1 压 / 0, 推进 1 / 0)；顺便决定要不要踩
func _auto_fly() -> Vector2:
	var s := vel.length()
	var want := 0.05 if s > 170.0 else -0.35
	if vel.y > 0.0:
		want = vel.angle()
	if _stomp_t < 0.0:
		for o in obstacles:
			if not o["alive"]:
				continue
			var op: Vector2 = o["p"] if o["kind"] != "bird" else _bird_pos(o)
			var dx := op.x - pos.x
			if dx > 0.0 and dx < 26.0 and pos.y > op.y and pos.y - op.y < 40.0:
				_stomp_t = 0.0
				break
	var p := 0.0
	if _pitch < want - 0.05:
		p = 1.0
	elif _pitch > want + 0.05:
		p = -1.0
	return Vector2(p, 1.0 if s < 150.0 else 0.0)


func _auto_shop() -> void:
	for i in UPGRADES.size():
		if _buy(i):
			return
	_new_run()


# ================================================================ 特效、声音
func _burst(at: Vector2, n: int, c: Color, sp: float) -> void:
	for i in n:
		var a := _rng.randf() * TAU
		var life := _rng.randf_range(0.35, 0.8)
		_fx.append({"p": at, "v": Vector2(cos(a), sin(a)) * _rng.randf_range(sp * 0.3, sp), "life": life, "max": life, "c": c})


func _spark(at: Vector2, c: Color) -> void:
	_fx.append({"p": at, "v": -vel * 0.2 + Vector2(_rng.randf_range(-10, 10), _rng.randf_range(-10, 10)), "life": 0.35, "max": 0.35, "c": c})


func _fx_tick(dt: float) -> void:
	for f in _fx:
		f["life"] = float(f["life"]) - dt
		f["p"] = (f["p"] as Vector2) + (f["v"] as Vector2) * dt
		f["v"] = (f["v"] as Vector2) * exp(-2.0 * dt) + Vector2(0, -60.0 * dt)
	_fx = _fx.filter(func(f): return float(f["life"]) > 0.0)
	for p in _pops:
		p["t"] = float(p["t"]) + dt
	_pops = _pops.filter(func(p): return float(p["t"]) < 1.1)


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


## 按住推进时的引擎声（循环）
func _loop_sfx(n: String, on: bool) -> void:
	var p: AudioStreamPlayer = _players.get(n)
	if p == null:
		if not on:
			return
		var path := "res://audio/sfx/" + n + ".wav"
		if not ResourceLoader.exists(path):
			return
		p = AudioStreamPlayer.new()
		p.stream = load(path)
		p.volume_db = -10.0
		add_child(p)
		_players[n] = p
	if on and not p.playing:
		p.play()
	elif not on and p.playing:
		p.stop()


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
	for p in pickups:
		if p["alive"]:
			_draw_part(_to_screen(p["p"]))
	for o in obstacles:
		if o["alive"]:
			_draw_obstacle(o)
	_draw_fx()
	_draw_ship()
	_draw_hud()
	if mode == "shop":
		_draw_shop()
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
	_text(_tx("best"), Vector2(s.x + 4, top - 34), C_WARN, 14, HORIZONTAL_ALIGNMENT_LEFT)


func _draw_part(s: Vector2) -> void:
	if s.x < -8.0 or s.x > 488.0 or s.y < -8.0 or s.y > 278.0:
		return
	var blink := 0.75 + 0.25 * sin(_t * 6.0 + s.x * 0.1)
	var c := Color(C_PART, blink)
	draw_rect(Rect2(s.x - 1, s.y - 2, 3, 5), c)
	draw_rect(Rect2(s.x - 2, s.y - 1, 5, 3), c)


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


func _draw_ship() -> void:
	var s := _to_screen(pos)
	if mode == "aim":
		s -= Vector2(cos(_angle), -sin(_angle)) * (26.0 * _power)
	var ang := -_pitch
	if mode == "land":
		ang = 0.0
	var shake := Vector2.ZERO
	if _stalling and mode == "fly":
		shake = Vector2(round(sin(_t * 40.0)), 0)
	draw_set_transform(s + shake, ang, Vector2.ONE)
	if _ship_tex != null:
		draw_texture(_ship_tex, Vector2(-_ship_tex.get_width() / 2.0, -_ship_tex.get_height() / 2.0).round())
	else:
		draw_rect(Rect2(-14, -5, 28, 10), C_ROCK_HI)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	# 踩的时候船底下一道短线（看得出「现在在踩」）
	if _stomp_t >= 0.0:
		var c := C_GOOD if _stomp_t <= PERFECT else C_DIM
		draw_rect(Rect2(s.x - 8, s.y + 9, 16, 1), c)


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
	# ---- 左上：零件、油箱
	_text(_tx("parts") % (parts + run_parts), Vector2(8, 22), C_PART, 14, HORIZONTAL_ALIGNMENT_LEFT)
	var tank_max: float = _tank_max()
	draw_rect(Rect2(8, 40, 50, 1), C_DIM)
	draw_rect(Rect2(8, 39, round(50.0 * _tank / tank_max), 3), Color("#f0a058"))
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


func _draw_shop() -> void:
	draw_rect(Rect2(80, 52, 320, 176), C_PANEL)
	draw_rect(Rect2(80, 52, 320, 1), C_DIM)
	_text(_tx("shop"), Vector2(240, 58), C_TEXT, 14, HORIZONTAL_ALIGNMENT_CENTER)
	_text(_tx("landed") % [int(pos.x / M_PER_PX), _earned], Vector2(240, 76), C_PART, 14, HORIZONTAL_ALIGNMENT_CENTER)
	var line: Array = TXT["miluo"][_shop_line]
	_text("「" + I18n.row_text(line) + "」" if I18n.is_zh() else "\"" + I18n.row_text(line) + "\"", Vector2(240, 94), C_DIM, 14, HORIZONTAL_ALIGNMENT_CENTER)
	for i in UPGRADES.size():
		var id: String = UPGRADES[i][0]
		var prices: Array = UPGRADES[i][1]
		var lv: int = levels[id]
		var y := 118.0 + i * 22.0
		var sel := i == _shop_sel
		var c := C_TEXT if sel else C_DIM
		_text((UITheme.MARK if sel else UITheme.MARK_OFF) + " " + _tx(id), Vector2(92, y), c, 14, HORIZONTAL_ALIGNMENT_LEFT)
		for j in prices.size():
			draw_rect(Rect2(92 + 8 + j * 6, y + 15, 4, 2), C_PART if j < lv else Color(C_DIM, 0.5))
		var price := _tx("max") if lv >= prices.size() else _tx("cost") % int(prices[lv])
		var ok := lv < prices.size() and parts >= int(prices[lv])
		_text(price, Vector2(388, y), C_PART if ok else Color(C_DIM, 0.7), 14, HORIZONTAL_ALIGNMENT_RIGHT)
	_text(_tx("parts") % parts, Vector2(240, 206), C_PART, 14, HORIZONTAL_ALIGNMENT_CENTER)
	draw_rect(Rect2(0, 252, 480, 18), C_PANEL)
	_text(_tx("shop_keys"), Vector2(240, 254), C_DIM, 14, HORIZONTAL_ALIGNMENT_CENTER)


func _draw_win() -> void:
	# 云缝里透出来的亮光，从右边铺过来
	draw_rect(Rect2(0, 0, 480, 270), Color(0.8, 0.86, 0.8, 0.12))
	_text(_tx("through"), Vector2(240, 110), C_TEXT, 28, HORIZONTAL_ALIGNMENT_CENTER)
	if standalone:
		draw_rect(Rect2(0, 252, 480, 18), C_PANEL)
		_text(_tx("again"), Vector2(240, 254), C_DIM, 14, HORIZONTAL_ALIGNMENT_CENTER)


func _text(s: String, at: Vector2, c: Color, size: int, align: int) -> void:
	# at = 字的左上角（align 居中 / 靠右时 at.x 是中心 / 右边）
	var w := _font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
	var x := at.x
	if align == HORIZONTAL_ALIGNMENT_CENTER:
		x -= w / 2.0
	elif align == HORIZONTAL_ALIGNMENT_RIGHT:
		x -= w
	var base := at.y + _font.get_ascent(size)
	draw_string(_font, Vector2(round(x) + 0, round(base) + 1), s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, Color(0.0, 0.03, 0.02, c.a * 0.8))
	draw_string(_font, Vector2(round(x), round(base)), s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, c)
