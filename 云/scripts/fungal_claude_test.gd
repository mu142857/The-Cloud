extends Node2D
## 巨菌沼泽小样（Steam 版新星球，2026-12-07，Claude 那一份）：晨（scenes/chen.tscn）在苔岸上走，身后是镜子一样的水和巨型伞菌。
## ←/→ 或 A/D 走（按住 Shift 快一点），↓ / S 转过来正面站着，空格让晨自己一直往右走（展示模式）/ 停下。
## 镜头水平跟着晨（有一点平滑，往她面朝的方向多看 LOOK 像素），竖直固定 135。
## 图层是 tools/fungal_claude_art.py 画的（art/fungal_claude/*.png），各层 scroll_scale 和那个脚本里的 SCROLL 一样。
## 照 scripts/canyon_test.gd 的写法抄了一份（共用脚本一律不改）：
##   1. 地面：ground_y 和 tools/fungal_claude_art.py 的 ground_y 是同一个公式（改一边要改另一边），交给 chen.ground_fn。
##   2. 晨身上的环境光：chen.gd 的 ENVS 里没有这颗星球，先 set_env("cloud")（建好光晕、阴影），再换成下面的 FUNGAL_ENV。
##      以后进正式关卡时，把 FUNGAL_ENV 挪进 chen.gd 的 ENVS，这里改成 chen.set_env("fungal")。
##   3. 孢子是这个脚本自己画的（SporeDrift），不烤进图层：两层，后面一层小、暗、跟镜头 0.5（在 Mid 和 Main 之间），
##      前面一层有一圈淡光、跟镜头 1.0（在晨前面、前景后面）。慢慢往上飘、左右轻摆、亮度慢慢呼吸。
##      颜色是淡粉白（比晨的白发暗），极少几颗带一点黄绿（和岸上的发光小菌一个颜色）。
##
## 命令行（-- 后面），和 canyon_test 一样：
##   --x=300            开场镜头左边缘在 x=300
##   --walk=3           开场晨自动往右走 3 秒再停（负数往左走）
##   --shot=out.png     存一张图后退出（有 --walk 就在走完那一刻存，否则开场 20 帧后存）
##   --shots=目录 --start=30 --every=3 --count=8   连拍
## 白天不开窗口：只用 tools/gt_headless.sh 跑 headless 检查（场景能加载、没报错）。

const LOOK := 36.0          # 镜头往晨面朝的方向多看多少像素
const FOLLOW := 3.0         # 跟随的快慢（越大越紧）
const W := 960.0
const GROUND := 228.0

## 晨身上的沼泽光：雾里的天光是淡紫粉的（斗篷暗部往这里偏一点，不往红推，免得和品红的菌盖糊在一起），
## 左上方蒙着雾的太阳给一道偏暖的粉色受光边。背景比斗篷亮，晨是一个暖的、偏暗的剪影。
const FUNGAL_ENV := {"tint": Color(0.78, 0.68, 0.84), "tint_amt": 0.14, "rim": Color(1.0, 0.86, 0.9), "rim_amt": 0.3,
	"dir": Vector2(-0.64, -0.77), "back": 0.0, "halo": Color(1.0, 0.9, 0.95), "fx": ""}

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


static func ground_y(x: float) -> float:
	x = fposmod(x, W)
	return GROUND + 1.6 * sin(TAU * x * 2.0 / W + 0.7) + 1.0 * sin(TAU * x * 5.0 / W + 2.1)


func _ready() -> void:
	chen.ground_fn = ground_y
	_apply_env()
	var back := SporeDrift.new()
	back.name = "SporesBack"
	back.cam = cam
	back.depth = 0.5
	add_child(back)
	move_child(back, $Main.get_index())      # Mid 后面、主层前面
	var front := SporeDrift.new()
	front.name = "SporesFront"
	front.cam = cam
	front.depth = 1.0
	add_child(front)
	move_child(front, $Front.get_index())    # 晨前面、前景后面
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
	# 先走一遍 set_env（建好光晕、阴影这些），再把配置换成沼泽的，照 chen.gd 的 set_env 把 shader 参数重设一遍
	chen.set_env("cloud")
	chen._env_cfg = FUNGAL_ENV
	var m: ShaderMaterial = chen._mat
	if m != null:
		m.set_shader_parameter("tint", FUNGAL_ENV["tint"])
		m.set_shader_parameter("tint_amt", FUNGAL_ENV["tint_amt"])
		m.set_shader_parameter("rim_color", FUNGAL_ENV["rim"])
		m.set_shader_parameter("rim_amt", FUNGAL_ENV["rim_amt"])
		m.set_shader_parameter("rim_back", FUNGAL_ENV["back"])
	if chen._halo != null:
		var h: Color = FUNGAL_ENV["halo"]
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


## 孢子：硬边像素。屏幕上方一块 520×290 的区域里循环（飘出一边从另一边回来），跟镜头的比例是 depth：
## depth 0.5 = 后面一层（1 像素、暗一点、没有光晕），1.0 = 前面一层（1 像素的亮芯 + 上下左右一圈淡光，四分之一是 2×2 的芯）。
## 往上飘 2.5~8 像素/秒，往右被风带 4 像素/秒，左右轻摆；亮度按各自的相位慢慢呼吸。
## 和 tools/fungal_claude_art.py 的 spores() 同一套规则（预览图里叠的那一帧），随机数不一样。
class SporeDrift extends Node2D:
	const SPAN := Vector2(520.0, 290.0)
	const PINK := Color(0.93, 0.85, 0.9)
	const LIME := Color(0.82, 0.9, 0.62)
	var cam: Camera2D
	var depth := 1.0
	var _p: Array = []
	var _t := 0.0
	var _rng := RandomNumberGenerator.new()

	func _ready() -> void:
		_rng.seed = 1207 + int(depth * 10.0)
		var n := 60 if depth < 1.0 else 26
		for i in n:
			var front := depth >= 1.0
			_p.append({"x": _rng.randf() * SPAN.x, "y": _rng.randf() * SPAN.y,
				"v": _rng.randf_range(4.0, 8.0) if front else _rng.randf_range(2.5, 5.0),
				"ph": _rng.randf() * TAU, "s": 2 if (front and _rng.randf() < 0.25) else 1,
				"c": LIME if _rng.randf() < 0.06 else PINK})

	func _process(delta: float) -> void:
		_t += delta
		queue_redraw()

	func _draw() -> void:
		if cam == null:
			return
		var left := cam.position.x - 240.0
		var top := cam.position.y - 135.0
		for p in _p:
			var sway: float = 3.0 * sin(_t * 0.5 + p["ph"]) + 1.2 * sin(_t * 1.3 + p["ph"] * 2.0)
			var sx: float = fposmod(p["x"] + 4.0 * _t + sway - cam.position.x * depth, SPAN.x) - 20.0
			var sy: float = fposmod(p["y"] - p["v"] * _t, SPAN.y) - 10.0
			var a: float = 0.55 + 0.45 * sin(_t * 0.8 + p["ph"] * 3.0)
			var pos := Vector2(round(left + sx), round(top + sy))
			var s: int = p["s"]
			var c: Color = p["c"]
			if depth >= 1.0:
				var halo := c
				halo.a = 0.22 * a
				draw_rect(Rect2(pos + Vector2(0, -1), Vector2(s, 1)), halo)
				draw_rect(Rect2(pos + Vector2(0, s), Vector2(s, 1)), halo)
				draw_rect(Rect2(pos + Vector2(-1, 0), Vector2(1, s)), halo)
				draw_rect(Rect2(pos + Vector2(s, 0), Vector2(1, s)), halo)
				c.a = 0.55 + 0.4 * a
			else:
				c.a = 0.35 + 0.3 * a
			draw_rect(Rect2(pos, Vector2(s, s)), c)
