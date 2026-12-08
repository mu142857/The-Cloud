extends Control
## 弹射滑翔（原型，第三版）。
## 12-08 作者：「类似 flash 发射飞行小游戏的感觉……把主角通过某种方式发射出去，然后让主角在天空中滑翔，
##   看到障碍物以后可以按键去踩在障碍物上然后弹射起步，飞的更远。」「就直接飞船呢，尝试一下」
## 第二版：「如果不展开翅膀，就几乎九十度朝地面飞，但是如果按了空格键，就会展开滑翔功能……先去掉那些升级功能」
## 第三版（12-08 作者：「手感太怪了……参考 Alto's Adventure、滑雪大冒险，还有牛头猛男小熊软糖的游戏，他们的手感就很好」）：
##   这三个手感好的共同点（不照搬哪一个，只学手感）：
##   1）往前的速度几乎从来不会突然没掉——第二版收翅膀时把横向速度衰减掉了，是最怪的地方。现在收翅膀只是重力变大、往下扎，横向速度不丢。
##   2）地面是起伏的山坡：落到下坡上顺着坡落地会加速（「顺滑着陆」），冲过坡顶会自然飞起来；落地不结束，滑到停下才结束。
##   3）有弹的东西：从上面掉到蘑菇 / 大嘴鸟 / 云团上自动弹起，掉得越快弹得越高，往前的速度保留还多送一点。
##   4）一个键，画面跟着动：飞得越高镜头拉得越远；弹起来那一下顿一帧、震一下。
## 设计说明、数值见 docs/弹射滑翔_原型.md。
##
## 操作（一个空格键，不用输入映射）：
##   瞄准：↑↓ / W S 调角度；按住空格拉弹弓（力度条一来一回），松手发射。
##   空中：按住空格 = 展开翅膀滑翔（往下的速度被限住，慢慢飘）；松开 = 收起翅膀往下扎（重力大，往前的速度不丢）。
##   地上：点一下空格 = 跳（花掉一点速度）；跳起来以后继续按住就是滑翔。
## 一轮结束 = 在地上慢到停下。飞到 goal（默认 1000 米）穿过云缝 = 通过。没有「输」：第 5 轮起有顺风，一轮比一轮大。
##
## 物理（单位：世界像素，h 往上为正；地面 h = ground(x)；显示的「米」= x / M_PER_PX）。数值用 Python 照这段逻辑模拟调过。
##
## 两种用法：
##   1）剧本步骤 {"do": "launch_glide", "goal": 5000}（story_runner.gd 的 COCKPIT_STEPS 里挂着，play() 飞过去才返回 ""）。
##      跳节拍（ff）直接过；自动玩自己飞。剧本里暂时还没用（原型）。
##   2）单独试玩：scenes/glide_test.tscn（scripts/glide_test.gd）。

signal finished

# ---------------------------------------------------------------- 数值
const LAUNCH_V := 820.0          # 满力度出膛速度
const G_UP := 650.0              # 往上飞时的重力
const G_DIVE := 1100.0           # 收着翅膀往下掉时的重力（往下扎得快）
const G_GLIDE := 420.0           # 展着翅膀往下时的重力
const SINK := 70.0               # 展着翅膀：往下的速度慢慢收到这么多
const SINK_K := 5.0              # 收得多快
const GLIDE_DX := 0.06           # 展着翅膀：往前的速度每秒少一点（所以滑翔不能无限远）
const AIR_DX := 0.01             # 收着翅膀：几乎不减速
const G_SLOPE := 650.0           # 地上：沿着坡的重力（下坡加速、上坡减速）
const FRIC := 0.12               # 地上摩擦（每秒按比例）
const ROLL := 10.0               # 地上摩擦（每秒固定）
const JUMP := 330.0              # 地上点空格：往坡的法线方向跳
const JUMP_COST := 0.9           # 跳一下速度乘这个（不然一直跳能白赚能量）
const JUMP_WAIT := 0.15          # 落地多久以后才能跳
const PERFECT := 0.35            # 落地时速度方向和坡的夹角小于它（约 20°）= 顺滑着陆
const PERFECT_BOOST := 1.10
const BOUNCE_MIN := 450.0        # 弹起来的竖直速度：max(掉下来的速度 × 0.9, BOUNCE_MIN) × 弹力
const BOUNCE_K := 0.9
const BOUNCE_VX := 30.0          # 弹一下往前多送一点
const BIG_BOUNCE := 620.0        # 超过它算「弹得好高！」
const HITSTOP := 0.06            # 弹起来那一下顿多久
const STOP_SPEED := 30.0         # 地上慢于它超过 STOP_SEC 秒 = 这一轮结束
const STOP_SEC := 0.6
const ANG_MIN := deg_to_rad(15.0)
const ANG_MAX := deg_to_rad(70.0)
const PULL_PERIOD := 1.3
const M_PER_PX := 5.0
const GOAL := 5000.0             # 默认目标 = 1000 米
const TAIL_STEP := 8.0           # 顺风：第 5 轮起每轮多推多少（像素 / 秒²，空中才推）
const WING_SEC := 0.1

# 会弹的东西 / 会挡的东西：弹力倍数（0 = 不弹、是挡路的）、撞上保留多少速度、碰撞半径、在不在地上
const KINDS := {
	"mush":  {"bounce": 1.0, "hit": 1.0, "r": 10.0, "ground": true},    # 蘑菇：长在地上，最常见
	"bird":  {"bounce": 1.25, "hit": 1.0, "r": 10.0, "ground": false},  # 大嘴鸟：在空中往左飞，弹得最高
	"cloud": {"bounce": 0.75, "hit": 1.0, "r": 20.0, "ground": false},  # 云团：软，弹得低
	"rock":  {"bounce": 0.0, "hit": 0.7, "r": 9.0, "ground": true},     # 石头：撞上掉速，不弹
}

const TXT := {
	"aim": ["↑↓ angle   hold Space to pull, release to launch", "↑↓ 角度   按住空格拉弹弓，松手发射", "↑↓ angle   maintenir Espace pour tendre, relâcher pour lancer"],
	"air": ["hold Space: glide   release: dive", "按住空格 滑翔   松开 往下扎", "maintenir Espace : planer   relâcher : piquer"],
	"ground": ["tap Space: jump", "点空格 跳", "Espace : sauter"],
	"m": ["%d m", "%d 米", "%d m"],
	"best": ["last time", "上次到这儿", "la dernière fois"],
	"record": ["New record!", "新纪录！", "Nouveau record !"],
	"landed": ["Stopped at %d m", "停在了 %d 米", "Arrêté à %d m"],
	"bounce": ["Bounce!", "弹！", "Rebond !"],
	"big": ["Big bounce!", "弹得好高！", "Gros rebond !"],
	"smooth": ["Smooth landing", "顺滑着陆", "Atterrissage fluide"],
	"bump": ["Bump!", "撞上了", "Choc !"],
	"tailwind": ["Tailwind +%d", "顺风 +%d", "Vent arrière +%d"],
	"again": ["Space: launch again", "空格：再弹一次", "Espace : relancer"],
	"miluo": [
		["Don't expect me to pull it again.", "别指望我再拉第二次。", "Ne compte pas sur moi pour retendre."],
		["Land along the slope, not into it.", "顺着坡落下去，别一头扎进坡里。", "Pose-toi le long de la pente, pas dedans."],
		["Mushrooms bounce. Drop on them hard.", "蘑菇会弹。往下扎，砸狠一点。", "Les champignons rebondissent. Tombe dessus fort."],
		["The deer says the wind is turning.", "鹿说风向要变了。", "Le cerf dit que le vent tourne."],
		["Glide over the rocks. Dive onto the rest.", "石头飞过去，别的砸下去。", "Plane au-dessus des rochers. Pique sur le reste."],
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
const C_GROUND_TOP := Color("#2b3d33")
const C_GROUND_EDGE := Color("#4a6352")
const C_TRUNK := Color("#1a2420")
const C_VINE := Color("#5d7a52")
const C_ROCK := Color("#4f5a55")
const C_ROCK_HI := Color("#7d8a85")
const C_CLOUD := Color(0.72, 0.8, 0.78, 0.55)
const C_CLOUD_HI := Color(0.86, 0.92, 0.9, 0.7)
const C_BIRD := Color("#26302c")
const C_BEAK := Color("#e0943a")
const C_MUSH := Color("#b8705a")
const C_MUSH_HI := Color("#e0a088")
const C_STEM := Color("#c9c0a8")
const C_WING := Color("#9fb0a8")
const C_WING_D := Color("#56645e")
const C_DUST := Color(0.5, 0.58, 0.5, 0.8)
const C_PART := Color("#e8b860")
const C_TEXT := Color("#dfe8e2")
const C_DIM := Color("#8fa69a")
const C_GOOD := Color("#a8d8a0")
const C_WARN := Color("#e8a070")
const C_PANEL := Color(0.02, 0.05, 0.04, 0.86)

const SHIP_PATH := "res://art/glide/ship.png"
const LAYERS := [   # 林子（驾驶舱起飞那一套图，tools/sky_art.py）：[图, 横向视差, 竖向视差]
	["res://art/cockpit/sky/forest_far.png", 0.12, 0.2],
	["res://art/cockpit/sky/forest_midfar.png", 0.25, 0.35],
	["res://art/cockpit/sky/forest_mid.png", 0.45, 0.55],
]
const CAM_LOOK := 90.0           # 镜头往前多看多少（屏幕像素）
const CAM_FIT := 170.0           # 飞船和脚下地面之间的距离，缩放到最多占屏幕这么高
const ZOOM_MIN := 0.45

# ---------------------------------------------------------------- 状态
var runner: Node = null
var standalone := false
var goal := GOAL
var mode := "aim"                # aim / fly / result / win
var _auto := false

var pos := Vector2.ZERO          # x, h（h 往上为正）
var vel := Vector2.ZERO
var _air := true
var _spd := 0.0                  # 在地上时沿着坡的速度
var _gtime := 0.0                # 这次落地过了多久
var _slow_t := 0.0
var _rot := 0.0                  # 飞船画出来的角度（弧度，往上为正）
var _angle := deg_to_rad(40.0)
var _pulling := false
var _pull_t := 0.0
var _power := 0.0
var _wings := false
var _wing_u := 0.0
var _space_held := false
var _jump_req := false
var _hitstop := 0.0
var _shake := 0.0
var _t := 0.0
var _run_t := 0.0
var _res_t := 0.0

var _cam := Vector2.ZERO         # 镜头中心（世界坐标）
var _zoom := 1.0

var runs := 0
var best := 0.0
var _record := false
var _line := 0

var obstacles: Array = []        # {kind, p: Vector2, r, alive, ph}
var _fx: Array = []              # 粒子 {p, v, life, max, c}（世界坐标）
var _pops: Array = []            # 飘字 {text, p(世界), t, c}
var _rng := RandomNumberGenerator.new()
var _ship_tex: Texture2D
var _layer_tex: Array = []
var _font: Font


# ================================================================ 入口
func play(r: Node, st: Dictionary) -> String:
	runner = r
	if r != null and r.get("ff"):
		return ""
	_auto = r != null and str(r.get("auto")) != ""
	goal = float(st.get("goal", GOAL))
	_setup()
	await finished
	return ""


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


# ================================================================ 地形：几条正弦叠出来的缓坡（和 Python 模拟同一个式子）
static func ground(x: float) -> float:
	return 30.0 * sin(x / 170.0) + 45.0 * sin(x / 430.0 + 1.0) + 60.0 * sin(x / 1300.0 + 2.0)


static func ground_d1(x: float) -> float:
	return (ground(x + 1.0) - ground(x - 1.0)) * 0.5


static func ground_d2(x: float) -> float:
	return ground(x + 1.0) - 2.0 * ground(x) + ground(x - 1.0)


## 坡的切线（单位向量，往右）
static func tangent(x: float) -> Vector2:
	return Vector2(1.0, ground_d1(x)).normalized()


# ================================================================ 一轮
func _new_run() -> void:
	runs += 1
	mode = "aim"
	pos = Vector2(0.0, ground(0.0) + 22.0)
	vel = Vector2.ZERO
	_air = true
	_spd = 0.0
	_slow_t = 0.0
	_rot = _angle
	_pulling = false
	_power = 0.0
	_pull_t = 0.0
	_wings = false
	_wing_u = 0.0
	_jump_req = false
	_record = false
	_zoom = 1.0
	_cam = pos
	_spawn_world()


## 每一轮摆法不一样（seed = 第几轮）。地上：蘑菇为主，夹几块石头；空中：云团、大嘴鸟
func _spawn_world() -> void:
	_rng.seed = 7001 + runs * 31
	obstacles.clear()
	var x := 600.0
	while x < goal + 800.0:
		var roll := _rng.randf()
		var kind := "mush"
		if roll < 0.18:
			kind = "rock"
		elif roll < 0.32 and x > 1200.0:
			kind = "bird"
		elif roll < 0.5:
			kind = "cloud"
		var h: float
		if KINDS[kind]["ground"]:
			h = ground(x) + float(KINDS[kind]["r"]) * 0.6
		else:
			h = ground(x) + _rng.randf_range(110.0, 300.0)
		obstacles.append({"kind": kind, "p": Vector2(x, h), "r": float(KINDS[kind]["r"]), "alive": true, "ph": _rng.randf() * TAU})
		x += _rng.randf_range(200.0, 400.0)


func _launch() -> void:
	vel = Vector2(cos(_angle), sin(_angle)) * LAUNCH_V * (0.4 + 0.6 * _power)
	mode = "fly"
	_air = true
	_run_t = 0.0
	_shake = 2.0
	_sfx("ship_whoosh", -4.0)
	_sfx("rope_throw", -8.0, 0.8)
	_burst(pos, 12, Color(0.6, 0.72, 0.55, 0.9), 70.0)


func _to_result() -> void:
	mode = "result"
	_res_t = 0.0
	_wings = false
	_record = pos.x > best + 1.0
	if _record:
		best = pos.x
	if runs < 4:
		_line = runs - 1
	elif runs == 4:
		_line = 3
	else:
		_line = 4 if runs % 2 == 1 else 1
	_sfx("tool_tap", -10.0)


func _win() -> void:
	mode = "win"
	best = maxf(best, pos.x)
	_air = true
	_wings = true
	vel = Vector2(maxf(vel.x, 200.0), 120.0)
	_sfx("flight_arrive", -4.0)
	if not standalone:
		await get_tree().create_timer(2.5).timeout
		finished.emit()


func _tailwind() -> float:
	return maxf(0.0, float(runs - 4)) * TAIL_STEP


# ================================================================ 每帧
func _process(delta: float) -> void:
	if _font == null:
		return
	var dt := minf(delta, 1.0 / 30.0)
	_t += dt
	_shake = move_toward(_shake, 0.0, 12.0 * dt)
	if _hitstop > 0.0:                                   # 弹起来那一下顿一下（画面照画）
		_hitstop -= dt
		queue_redraw()
		return
	match mode:
		"aim":
			_aim_tick(dt)
		"fly":
			_run_t += dt
			if _air:
				_air_tick(dt)
			else:
				_ground_tick(dt)
		"result":
			_res_t += dt
			if _auto and _res_t > 2.0:
				_new_run()
		"win":
			vel.y = move_toward(vel.y, 60.0, 80.0 * dt)
			pos += vel * dt
	_wing_u = move_toward(_wing_u, 1.0 if _wings else 0.0, dt / WING_SEC)
	_fx_tick(dt)
	_cam_tick(dt)
	queue_redraw()


func _aim_tick(dt: float) -> void:
	var up := _key_up()
	var dn := _key_down()
	if _auto:
		up = _angle < deg_to_rad(40.0)
		dn = false
		if not _pulling and _t > 0.6:
			_pulling = true
			_pull_t = 0.0
	_angle = clampf(_angle + (float(up) - float(dn)) * 1.1 * dt, ANG_MIN, ANG_MAX)
	_rot = _angle
	if _pulling:
		_pull_t += dt
		var u := fmod(_pull_t, PULL_PERIOD) / PULL_PERIOD
		_power = 1.0 - absf(1.0 - 2.0 * u)
		if _auto and _power > 0.95:
			_pulling = false
			_launch()


func _air_tick(dt: float) -> void:
	var want := _space_held
	if _auto:
		want = _auto_wings()
	if want != _wings:
		_wings = want
		_sfx("hatch_open" if _wings else "hatch_close", -14.0, 1.4)
	if _wings:
		vel.y -= (G_GLIDE if vel.y < 0.0 else G_UP) * dt
		if vel.y < -SINK:
			vel.y += (-SINK - vel.y) * (1.0 - exp(-SINK_K * dt))
		vel.x *= exp(-GLIDE_DX * dt)
		vel.x += _tailwind() * dt
	else:
		vel.y -= (G_DIVE if vel.y < 0.0 else G_UP) * dt
		vel.x *= exp(-AIR_DX * dt)
	pos += vel * dt
	# 机头跟着速度方向转（平滑一点，不抖）
	_rot = lerp_angle(_rot, vel.angle(), 1.0 - exp(-10.0 * dt))
	_collide()
	if pos.x >= goal:
		_win()
		return
	var gy := ground(pos.x)
	if pos.y <= gy:
		_touch_down(gy)


## 落到坡上：速度投到坡的切线上；顺着坡落（夹角小）多给一点
func _touch_down(gy: float) -> void:
	pos.y = gy
	var t := tangent(pos.x)
	var sp := vel.dot(t)
	var diff := absf(wrapf(vel.angle() - t.angle(), -PI, PI))
	if diff < PERFECT and sp > 150.0:
		sp *= PERFECT_BOOST
		_pop(_tx("smooth"), pos + Vector2(0, 26), C_GOOD)
		_sfx("ship_whoosh", -14.0, 1.5)
		_burst(pos, 8, C_GOOD, 50.0)
	else:
		var hard := vel.length() - absf(sp)
		_shake = clampf(hard / 120.0, 0.0, 4.0)
		_sfx("thud", -8.0 + clampf(hard / 100.0, 0.0, 6.0))
		_burst(pos, int(clampf(hard / 40.0, 4.0, 16.0)), C_DUST, 60.0)
	_spd = sp
	_air = false
	_wings = false
	_gtime = 0.0


func _ground_tick(dt: float) -> void:
	_gtime += dt
	var t := tangent(pos.x)
	_spd += -G_SLOPE * t.y * dt
	_spd -= (FRIC * _spd + ROLL * signf(_spd)) * dt
	vel = t * _spd
	_rot = lerp_angle(_rot, t.angle(), 1.0 - exp(-18.0 * dt))
	var jump := _jump_req
	_jump_req = false
	if _auto:
		jump = false
	if jump and _gtime > JUMP_WAIT and _spd > 60.0:
		_spd *= JUMP_COST
		vel = t * _spd + Vector2(-t.y, t.x) * JUMP
		_air = true
		pos += vel * dt
		pos.y += 1.0
		_sfx("hatch_open", -12.0, 0.9)
		_burst(pos, 6, C_DUST, 40.0)
		return
	# 冲过坡顶：速度够快、坡往下弯得够急，就飞起来
	var k := -ground_d2(pos.x) / pow(1.0 + ground_d1(pos.x) * ground_d1(pos.x), 1.5)
	if k > 0.0 and _spd > 0.0 and _spd * _spd * k > G_SLOPE * t.x:
		_air = true
		pos += vel * dt
		pos.y += 0.5
		return
	pos.x += vel.x * dt
	pos.y = ground(pos.x)
	if absf(_spd) > 80.0 and fmod(_t, 0.05) < dt:      # 滑的时候身后扬起一点土
		_fx.append({"p": pos + Vector2(-8, 1), "v": Vector2(-_spd * 0.15, _rng.randf_range(15, 40)), "life": 0.4, "max": 0.4, "c": C_DUST})
	_collide()
	if pos.x >= goal:
		_win()
		return
	_slow_t = _slow_t + dt if absf(_spd) < STOP_SPEED else 0.0
	if _slow_t > STOP_SEC:
		_to_result()


func _collide() -> void:
	for o in obstacles:
		if not o["alive"]:
			continue
		var op: Vector2 = o["p"] if o["kind"] != "bird" else _bird_pos(o)
		var r: float = float(o["r"]) + 7.0
		if op.distance_to(pos) > r:
			continue
		var kind: String = o["kind"]
		var kd: Dictionary = KINDS[kind]
		var b: float = kd["bounce"]
		if b > 0.0 and (not _air or (pos.y > op.y - 4.0 and vel.y <= 0.0)):
			_bounce(o, op, b)                            # 从上面掉下来，或者在地上滑着撞上去（蘑菇）
		elif b > 0.0:
			continue                                     # 往上飞时从下面穿过去
		else:
			o["alive"] = false
			vel *= float(kd["hit"])
			_spd *= float(kd["hit"])
			_shake = 3.0
			_pop(_tx("bump"), pos + Vector2(0, 22), C_WARN)
			_sfx("debris_bump", -4.0)
			_burst(op, 10, C_ROCK_HI, 60.0)


## 从上面掉下来：竖直速度反弹（掉得越快弹得越高），往前的速度保留再送一点
func _bounce(o: Dictionary, op: Vector2, b: float) -> void:
	var kind: String = o["kind"]
	var up: float = maxf(absf(vel.y) * BOUNCE_K, BOUNCE_MIN) * b
	var big := up > BIG_BOUNCE
	vel.y = up
	vel.x = maxf(vel.x, absf(_spd)) + BOUNCE_VX
	_air = true
	pos.y = maxf(pos.y, op.y + float(o["r"]) * 0.6)
	_hitstop = HITSTOP * (1.6 if big else 1.0)
	_shake = 3.0 if big else 1.5
	if kind == "cloud":
		o["r"] = float(o["r"]) * 0.7                   # 云被砸散一圈，还能再砸
		if float(o["r"]) < 9.0:
			o["alive"] = false
	elif kind == "bird":
		o["alive"] = false
	else:
		o["squash"] = 0.25                              # 蘑菇压扁一下再弹回（还能再踩）
	_pop(_tx("big") if big else _tx("bounce"), pos + Vector2(0, 24), C_GOOD if big else C_TEXT)
	match kind:
		"mush":
			_sfx("repair_boing", -4.0, 1.0 + _rng.randf_range(-0.05, 0.1))
			_burst(op, 10, C_MUSH_HI, 70.0)
		"cloud":
			_sfx("cloud_wind", -10.0, 1.4)
			_burst(op, 10, C_CLOUD_HI, 50.0)
		"bird":
			_sfx("repair_boing", -2.0, 1.3)
			_burst(op, 8, C_BEAK, 70.0)
	if big:
		_sfx("burn_ding", -12.0, 1.3)


func _bird_pos(o: Dictionary) -> Vector2:
	var p: Vector2 = o["p"]
	return p + Vector2(-18.0 * _run_t, 10.0 * sin(_run_t * 2.2 + float(o["ph"])))


## 镜头：盯着飞船往前看一点；飞得越高拉得越远，让脚下的地一直在画面里
func _cam_tick(dt: float) -> void:
	var gy := ground(pos.x)
	var above := maxf(0.0, pos.y - gy)
	var want_zoom := clampf(CAM_FIT / (above + 60.0), ZOOM_MIN, 1.0)
	_zoom = lerpf(_zoom, want_zoom, 1.0 - exp(-3.0 * dt))
	var want := Vector2(pos.x + CAM_LOOK / _zoom, (pos.y + gy) * 0.5 + 10.0 / _zoom)
	if mode == "aim":
		want = Vector2(pos.x + CAM_LOOK, pos.y + 20.0)
	_cam.x = lerpf(_cam.x, want.x, 1.0 - exp(-12.0 * dt))
	_cam.y = lerpf(_cam.y, want.y, 1.0 - exp(-6.0 * dt))
	for o in obstacles:                                   # 蘑菇压扁后弹回
		if o.has("squash"):
			o["squash"] = maxf(0.0, float(o["squash"]) - dt)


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
			"fly":
				if pressed and not _air:
					_jump_req = true
			"result":
				if pressed and _res_t > 0.4:
					_new_run()
					_pulling = true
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


# ================================================================ 自动玩：往下时张翅膀；前下方有会弹的东西就收翅膀砸下去
func _auto_wings() -> bool:
	if vel.y > 0.0:
		return false
	for o in obstacles:
		if not o["alive"] or float(KINDS[o["kind"]]["bounce"]) <= 0.0:
			continue
		var op: Vector2 = o["p"] if o["kind"] != "bird" else _bird_pos(o)
		var dh := pos.y - op.y
		var dx := op.x - pos.x
		if dh > 0.0 and dx > 0.0 and dx < dh * vel.x / maxf(300.0, absf(vel.y) + 200.0) + 10.0:
			return false
	return pos.y - ground(pos.x) > 25.0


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
	if mode == "fly" and _air and _wings and vel.length() > 120.0 and fmod(_t, 0.05) < dt:
		var back := Vector2(cos(_rot), sin(_rot)) * -14.0
		_fx.append({"p": pos + back, "v": Vector2.ZERO, "life": 0.45, "max": 0.45, "c": Color(C_WING, 0.5)})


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
## 世界 → 屏幕：镜头中心在屏幕 (240, 140)，按 _zoom 缩放；再加一点震动
func _to_screen(w: Vector2) -> Vector2:
	var sh := Vector2.ZERO
	if _shake > 0.0:
		sh = Vector2(round(sin(_t * 53.0) * _shake), round(cos(_t * 47.0) * _shake))
	return Vector2(round(240.0 + (w.x - _cam.x) * _zoom), round(140.0 - (w.y - _cam.y) * _zoom)) + sh


func _draw() -> void:
	if _font == null:
		return
	_draw_sky()
	_draw_layers()
	_draw_terrain()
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


## 天：越往上越暗、越偏蓝；整像素色带
func _draw_sky() -> void:
	var bands := 18
	for i in bands:
		var y0 := float(i) * 270.0 / bands
		var h_world := _cam.y + (140.0 - y0) / _zoom
		var u := clampf((h_world + 100.0) / 1500.0, 0.0, 1.0)
		var c: Color
		if u < 0.3:
			c = C_SKY_LO.lerp(C_SKY_MID, u / 0.3)
		elif u < 0.7:
			c = C_SKY_MID.lerp(C_SKY_HI, (u - 0.3) / 0.4)
		else:
			c = C_SKY_HI.lerp(C_SKY_TOP, (u - 0.7) / 0.3)
		draw_rect(Rect2(0, floor(y0), 480, ceil(270.0 / bands) + 1), c)


## 远处的林子：不跟着缩放（像素图缩放会糊），只按视差左右走、跟着镜头高度上下沉
func _draw_layers() -> void:
	var base_y := 140.0 + (_cam.y + 60.0) * _zoom              # 世界 h = -60（坡底附近）在屏幕上的 y
	for i in LAYERS.size():
		var tex: Texture2D = _layer_tex[i]
		if tex == null:
			continue
		var px: float = LAYERS[i][1]
		var py: float = LAYERS[i][2]
		var w := float(tex.get_width())
		var ox := -fposmod(_cam.x * px, w)
		var oy: float = round(lerpf(200.0, base_y, py) - tex.get_height() + 30.0)
		if oy > 270.0:
			continue
		var x := ox
		while x < 480.0:
			draw_texture(tex, Vector2(round(x), oy))
			x += w


## 地面：每 2 个屏幕像素一列，填到底；顶上两道亮一点的边（林地的苔）
func _draw_terrain() -> void:
	var step := 2
	for sx in range(0, 482, step):
		var wx := _cam.x + (float(sx) - 240.0) / _zoom
		var sy: float = round(140.0 - (ground(wx) - _cam.y) * _zoom)
		if _shake > 0.0:
			sy += round(cos(_t * 47.0) * _shake)
		if sy >= 270.0:
			continue
		draw_rect(Rect2(sx, sy, step, 270.0 - sy), C_GROUND)
		draw_rect(Rect2(sx, sy, step, 3), C_GROUND_TOP)
		draw_rect(Rect2(sx, sy, step, 1), C_GROUND_EDGE)


func _draw_sling() -> void:
	var base := _to_screen(Vector2(0, ground(0.0)))
	if base.x < -60.0 or base.x > 540.0:
		return
	var z := _zoom
	var l := base + Vector2(-26, 0) * z
	var r := base + Vector2(10, 0) * z
	draw_rect(Rect2(l.x - 3 * z, l.y - 70 * z, 6 * z, 70 * z), C_TRUNK)
	draw_rect(Rect2(r.x - 3 * z, r.y - 64 * z, 6 * z, 64 * z), C_TRUNK)
	var lt := l + Vector2(0, -66) * z
	var rt := r + Vector2(0, -60) * z
	if mode == "aim":
		var tail := _to_screen(pos) - Vector2(cos(_angle), -sin(_angle)) * (14.0 + 26.0 * _power)
		draw_line(lt, tail, C_VINE, 1.0)
		draw_line(rt, tail, C_VINE, 1.0)
	else:
		draw_line(lt, rt + Vector2(0, -2), C_VINE, 1.0)


func _draw_goal() -> void:
	var s := _to_screen(Vector2(goal, 0))
	if s.x < -20.0 or s.x > 500.0:
		return
	for y in range(0, 270, 6):
		draw_rect(Rect2(s.x, y, 2, 3), Color(0.85, 0.9, 0.82, 0.5))


func _draw_best() -> void:
	if best <= 0.0:
		return
	var s := _to_screen(Vector2(best, ground(best)))
	if s.x < -60.0 or s.x > 540.0:
		return
	draw_rect(Rect2(s.x, s.y - 30, 1, 30), C_WARN)
	draw_rect(Rect2(s.x + 1, s.y - 30, 6, 4), C_WARN)
	_text(_tx("best"), Vector2(s.x + 4, s.y - 46), C_WARN, 14, HORIZONTAL_ALIGNMENT_LEFT)


func _draw_obstacle(o: Dictionary) -> void:
	var kind: String = o["kind"]
	var wp: Vector2 = o["p"] if kind != "bird" else _bird_pos(o)
	var s := _to_screen(wp)
	if s.x < -40.0 or s.x > 520.0 or s.y < -40.0 or s.y > 310.0:
		return
	var z := _zoom
	var r: float = float(o["r"]) * z
	match kind:
		"mush":
			var sq: float = float(o.get("squash", 0.0)) / 0.25    # 1 = 刚被踩扁
			var cap_w := r * (2.2 + 0.6 * sq)
			var cap_h := r * (1.0 - 0.45 * sq)
			draw_rect(Rect2(s.x - r * 0.35, s.y - r * 0.2, r * 0.7, r * 0.9), C_STEM)
			draw_rect(Rect2(s.x - cap_w / 2.0, s.y - r * 0.2 - cap_h, cap_w, cap_h), C_MUSH)
			draw_rect(Rect2(s.x - cap_w / 2.0 + 1, s.y - r * 0.2 - cap_h, cap_w - 2, maxf(1.0, z)), C_MUSH_HI)
			draw_rect(Rect2(s.x - r * 0.5, s.y - r * 0.2 - cap_h * 0.6, maxf(1.0, z * 2.0), maxf(1.0, z * 2.0)), C_MUSH_HI)
		"rock":
			var pts := PackedVector2Array()
			for i in 7:
				var a := TAU * i / 7.0 + float(o["ph"])
				var rr := r * (0.75 + 0.25 * sin(float(o["ph"]) * 3.0 + i * 1.7))
				pts.append((s + Vector2(cos(a), sin(a) * 0.8) * rr).round())
			draw_colored_polygon(pts, C_ROCK)
			draw_rect(Rect2(s.x - r * 0.4, s.y - r * 0.6, r * 0.6, maxf(1.0, z * 2.0)), C_ROCK_HI)
		"cloud":
			for i in 4:
				var off := Vector2((i - 1.5) * r * 0.5, sin(float(o["ph"]) + i) * 3.0 * z)
				draw_circle((s + off).round(), r * (0.55 if i % 3 == 0 else 0.7), C_CLOUD)
			draw_rect(Rect2(s.x - r * 0.6, s.y - r * 0.55, r * 0.9, maxf(1.0, z * 2.0)), C_CLOUD_HI)
		"bird":
			var flap := int(_t * 8.0 + float(o["ph"])) % 2
			draw_set_transform(s, 0.0, Vector2(z, z))
			draw_rect(Rect2(-7, -3, 12, 7), C_BIRD)
			draw_rect(Rect2(-12, -2, 5, 4), C_BEAK)
			draw_rect(Rect2(-12, 1, 4, 1), Color("#b86a24"))
			draw_rect(Rect2(-4, -2, 1, 1), C_TEXT)
			if flap == 0:
				draw_rect(Rect2(-2, -8, 6, 5), C_BIRD)
			else:
				draw_rect(Rect2(-2, 4, 6, 4), C_BIRD)
			draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


func _draw_fx() -> void:
	for f in _fx:
		var s := _to_screen(f["p"])
		var c: Color = f["c"]
		c.a *= clampf(float(f["life"]) / float(f["max"]), 0.0, 1.0)
		draw_rect(Rect2(s.x, s.y, 2, 2), c)


## 飞船 + 翅膀（翅膀是船背上方一道薄板，张开时往前后伸长、翼尖翘起）
func _draw_ship() -> void:
	var s := _to_screen(pos)
	var lift := Vector2(0, -8)                                   # 船底贴着地面：船图中心比 pos 高一点
	if mode == "aim":
		s -= Vector2(cos(_angle), -sin(_angle)) * (26.0 * _power)
	draw_set_transform(s, -_rot, Vector2(_zoom, _zoom))
	var span := roundf(lerpf(6.0, 36.0, _wing_u))
	var wy := roundf(lerpf(-14.0, -17.0, _wing_u))
	draw_rect(Rect2(-span, wy, span * 2.0, 2), C_WING_D)
	draw_rect(Rect2(-span, wy, span * 2.0, 1), C_WING)
	if _wing_u > 0.5:
		draw_rect(Rect2(-span, wy - 1, 2, 1), C_WING)
		draw_rect(Rect2(span - 2, wy - 1, 2, 1), C_WING)
	if _ship_tex != null:
		draw_texture(_ship_tex, (lift - Vector2(_ship_tex.get_width(), _ship_tex.get_height()) / 2.0).round())
	else:
		draw_rect(Rect2(-14, -13, 28, 10), C_ROCK_HI)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


func _draw_hud() -> void:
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
	if mode == "aim":
		var s := _to_screen(pos)
		for i in range(1, 7):
			var d := Vector2(cos(_angle), -sin(_angle)) * (12.0 * i + 10.0)
			draw_rect(Rect2((s + d).round(), Vector2(1, 1)), Color(C_TEXT, 0.7))
		draw_rect(Rect2(8, 60, 4, 60), C_PANEL)
		draw_rect(Rect2(8, 60 + round(60.0 * (1.0 - _power)), 4, round(60.0 * _power)), C_PART)
	if _tailwind() > 0.0 and mode in ["aim", "fly"]:
		_text(_tx("tailwind") % int(_tailwind()), Vector2(472, 22), C_GOOD, 14, HORIZONTAL_ALIGNMENT_RIGHT)
	for p in _pops:
		var t: float = p["t"]
		var c: Color = p["c"]
		c.a = clampf(1.4 - t * 1.3, 0.0, 1.0)
		_text(p["text"], _to_screen(p["p"]) + Vector2(0, -round(t * 14.0)), c, 14, HORIZONTAL_ALIGNMENT_CENTER)
	var keys := ""
	if mode == "aim":
		keys = _tx("aim")
	elif mode == "fly":
		keys = _tx("air") if _air else _tx("ground")
	if keys != "":
		draw_rect(Rect2(0, 252, 480, 18), C_PANEL)
		_text(keys, Vector2(240, 254), C_DIM, 14, HORIZONTAL_ALIGNMENT_CENTER)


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
	var w := _font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
	var x := at.x
	if align == HORIZONTAL_ALIGNMENT_CENTER:
		x -= w / 2.0
	elif align == HORIZONTAL_ALIGNMENT_RIGHT:
		x -= w
	var base := at.y + _font.get_ascent(size)
	draw_string(_font, Vector2(round(x), round(base) + 1), s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, Color(0.0, 0.03, 0.02, c.a * 0.8))
	draw_string(_font, Vector2(round(x), round(base)), s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, c)
