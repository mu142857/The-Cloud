extends Node2D
## 锈红峡谷小样（Steam 版新星球，2026-12-02）：晨（scenes/chen.tscn）在干河床上走。
## ←/→ 或 A/D 走（按住 Shift 快一点），↓ / S 转过来正面站着，空格让晨自己一直往右走（展示模式）/ 停下。
## 镜头水平跟着晨（有一点平滑，往她面朝的方向多看 LOOK 像素），竖直固定 135。
## 图层是 tools/canyon_art.py 画的（art/canyon/*.png），各层 scroll_scale 和那个脚本里的 SCROLL 一样。
## 照 scripts/forest_test.gd 抄的，没有直接用它：那个脚本写死了森林的光柱（$Main/Shafts）和 "forest" 光照预设。
##
## 两处和森林不一样：
##   1. 地面：ground_y 和 tools/canyon_art.py 的 ground_y 是同一个公式（改一边要改另一边），交给 chen.ground_fn。
##      第二轮加了 x=560 附近一段往下凹 5 像素的干河床（DIP_*），晨走进去再走出来。
##   2. 晨身上的环境光：scripts/chen.gd 的 ENVS 里还没有峡谷（这次不许改共用脚本），所以先 set_env("cloud")
##      （建好光晕、阴影），再把那套配置换成下面的 CANYON_ENV（脚下不出云丝）。
##      第三轮改成日景（太阳刚落 / 低角度斜阳）：斗篷暗部往天光的淡紫偏一点，左上方一道暖的受光边。
##      以后峡谷进正式关卡时，把 CANYON_ENV 挪进 chen.gd 的 ENVS（"canyon"），这里改成 chen.set_env("canyon")。
## 风沙是这个脚本自己画的（SandDrift）：贴地一层很暗的沙粒被风从左往右吹，偶尔一阵大一点的风。
##
## 命令行（-- 后面），和 forest_test 一样：
##   --x=300            开场镜头左边缘在 x=300
##   --walk=3           开场晨自动往右走 3 秒再停（负数往左走）
##   --shot=out.png     存一张图后退出（有 --walk 就在走完那一刻存，否则开场 20 帧后存）
##   --shots=目录 --start=30 --every=3 --count=8   连拍
## 白天不开窗口：只用 tools/gt_headless.sh 跑 headless 检查（场景能加载、没报错）。

const LOOK := 36.0          # 镜头往晨面朝的方向多看多少像素
const FOLLOW := 3.0         # 跟随的快慢（越大越紧）
const W := 960.0
const GROUND := 228.0

## 晨身上的峡谷光（第三轮，日景）：天光是淡紫的（斗篷暗部往这里偏一点，不往红推，免得和锈红的岩层糊在一起），
## 左上方的太阳 / 天光给一道暖的受光边。背景比斗篷亮，晨在画面里是一个暖的、偏暗的剪影，这道边让她的轮廓更清楚。
const CANYON_ENV := {"tint": Color(0.72, 0.66, 0.82), "tint_amt": 0.16, "rim": Color(1.0, 0.84, 0.62), "rim_amt": 0.34,
	"dir": Vector2(-0.75, -0.65), "back": 0.0, "halo": Color(1.0, 0.92, 0.86), "fx": ""}

@onready var cam: Camera2D = $Camera
@onready var chen: Node2D = $Chen

var _t := 0.0
var _frame := 0
var _shot := ""
var _walk := 0.0
var _walked := false
var _dir := ""
var _start := 30
var _every := 3
var _count := 8
var _saved := 0


## 干河床：中心、半宽、比两边低多少（和 tools/canyon_art.py 的 DIP_* 一样）
const DIP_X := 560.0
const DIP_HW := 120.0
const DIP_D := 5.0


static func ground_y(x: float) -> float:
	x = fposmod(x, W)
	var d := absf(fposmod(x - DIP_X + W / 2.0, W) - W / 2.0)
	var dip := 0.5 * (1.0 + cos(PI * d / DIP_HW)) if d < DIP_HW else 0.0
	return GROUND + 1.5 * sin(TAU * x * 2.0 / W) + 1.0 * sin(TAU * x * 3.0 / W + 2.0) + DIP_D * dip


func _ready() -> void:
	chen.ground_fn = ground_y
	_apply_env()
	var sand := SandDrift.new()
	sand.name = "Sand"
	sand.cam = cam
	add_child(sand)
	move_child(sand, $Front.get_index())     # 晨前面、前景后面
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shot="):
			_shot = a.trim_prefix("--shot=")
		elif a.begins_with("--x="):
			chen.position.x = round(float(a.trim_prefix("--x=")) + 240.0 - LOOK)
		elif a.begins_with("--walk="):
			_walk = float(a.trim_prefix("--walk="))
			_walked = _walk != 0.0
		elif a.begins_with("--shots="):
			_dir = a.trim_prefix("--shots=")
		elif a.begins_with("--start="):
			_start = int(a.trim_prefix("--start="))
		elif a.begins_with("--every="):
			_every = int(a.trim_prefix("--every="))
		elif a.begins_with("--count="):
			_count = int(a.trim_prefix("--count="))
	if _walked:
		chen.auto_dir = signf(_walk)
		_walk = absf(_walk)
	if _dir != "":
		DirAccess.make_dir_recursive_absolute(_dir)
	cam.position = Vector2(_cam_target(), 135.0)


func _apply_env() -> void:
	# 先走一遍 set_env（建好光晕、阴影这些），再把配置换成峡谷的，照 chen.gd 的 set_env 把 shader 参数重设一遍
	chen.set_env("cloud")
	chen._env_cfg = CANYON_ENV
	var m: ShaderMaterial = chen._mat
	if m != null:
		m.set_shader_parameter("tint", CANYON_ENV["tint"])
		m.set_shader_parameter("tint_amt", CANYON_ENV["tint_amt"])
		m.set_shader_parameter("rim_color", CANYON_ENV["rim"])
		m.set_shader_parameter("rim_amt", CANYON_ENV["rim_amt"])
		m.set_shader_parameter("rim_back", CANYON_ENV["back"])
	if chen._halo != null:
		var h: Color = CANYON_ENV["halo"]
		chen._halo.modulate = Color(h.r, h.g, h.b, chen.HALO_A)


func _cam_target() -> float:
	return chen.position.x + chen.facing * LOOK


func _process(delta: float) -> void:
	_t += delta
	_frame += 1
	if Input.is_action_just_pressed("ui_accept"):
		chen.auto_dir = 0.0 if chen.auto_dir != 0.0 else 1.0
	if _walk > 0.0 and _t >= _walk:
		_walk = 0.0
		chen.auto_dir = 0.0
		if _shot != "":
			_save(_shot)
			get_tree().quit()
	cam.position.x = lerpf(cam.position.x, _cam_target(), 1.0 - exp(-FOLLOW * delta))
	cam.position.y = 135.0
	if _shot != "" and not _walked and _frame == 20:
		_save(_shot)
		get_tree().quit()
	if _dir != "" and _frame >= _start and (_frame - _start) % _every == 0:
		_save(_dir.path_join("shot_%03d.png" % _saved))
		_saved += 1
		if _saved >= _count:
			get_tree().quit()


func _save(path: String) -> void:
	RenderingServer.force_draw(false)
	get_viewport().get_texture().get_image().save_png(path)


## 风吹起的沙：世界坐标里的硬边像素（1×1 / 2×1 / 3×1 的短横），贴着地面从左往右飘，稍微上下起伏，飘一段就淡掉。
## 第三轮日景：颜色是浅沙色（半透明），在暗一点的斗篷前面也看得见。平时稀稀拉拉，隔 5~11 秒来一阵风，多一倍、快一点。
class SandDrift extends Node2D:
	const MAX := 70
	const COLS := [Color(0.88, 0.76, 0.62, 0.45), Color(0.8, 0.66, 0.56, 0.4), Color(0.92, 0.82, 0.7, 0.35)]
	var cam: Camera2D
	var _p: Array = []
	var _rng := RandomNumberGenerator.new()
	var _gust := 0.0
	var _next_gust := 6.0
	var _acc := 0.0

	func _ready() -> void:
		_rng.seed = 1202
		for i in 24:      # 开场就有一些，不是从零长出来
			_spawn(true)

	func _spawn(anywhere := false) -> void:
		if _p.size() >= MAX or cam == null:
			return
		var left := cam.position.x - 250.0
		var x := left + (_rng.randf_range(0.0, 500.0) if anywhere else _rng.randf_range(-20.0, 60.0))
		var high := _rng.randf() < 0.18
		var gy := ground_y_at(x)
		var y := gy - (_rng.randf_range(10.0, 60.0) if high else _rng.randf_range(0.0, 9.0))
		_p.append({"x": x, "y": y, "y0": y, "v": _rng.randf_range(28.0, 60.0), "ph": _rng.randf() * TAU,
			"len": [1, 1, 2, 2, 3][_rng.randi() % 5], "c": COLS[_rng.randi() % COLS.size()],
			"life": _rng.randf_range(2.0, 5.0), "age": 0.0})

	func ground_y_at(x: float) -> float:
		# 和外面的 ground_y 一样（内部类拿不到外面脚本的静态函数，抄一份；改一边要改另一边）
		x = fposmod(x, 960.0)
		var d := absf(fposmod(x - 560.0 + 480.0, 960.0) - 480.0)
		var dip := 0.5 * (1.0 + cos(PI * d / 120.0)) if d < 120.0 else 0.0
		return 228.0 + 1.5 * sin(TAU * x * 2.0 / 960.0) + 1.0 * sin(TAU * x * 3.0 / 960.0 + 2.0) + 5.0 * dip

	func _process(delta: float) -> void:
		_next_gust -= delta
		if _next_gust <= 0.0:
			_gust = 1.0
			_next_gust = _rng.randf_range(5.0, 11.0)
		_gust = maxf(0.0, _gust - delta * 0.45)
		_acc += delta * (6.0 + 22.0 * _gust)
		while _acc >= 1.0:
			_acc -= 1.0
			_spawn()
		var k := 1.0 + 1.3 * _gust
		for p in _p:
			p["age"] += delta
			p["x"] += p["v"] * k * delta
			p["y"] = p["y0"] + 1.5 * sin(p["age"] * 2.2 + p["ph"]) - p["age"] * 1.2
		_p = _p.filter(func(p): return p["age"] < p["life"] and p["y"] < ground_y_at(p["x"]) + 1.0)
		queue_redraw()

	func _draw() -> void:
		for p in _p:
			var f: float = clampf(minf(p["age"] / 0.4, (p["life"] - p["age"]) / 0.8), 0.0, 1.0)
			var c: Color = p["c"]
			c.a *= f
			draw_rect(Rect2(round(p["x"]), round(p["y"]), p["len"], 1), c)
