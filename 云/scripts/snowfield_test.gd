extends Node2D
## 雪原针叶林小样（Steam 版新星球，2026-12-02）：晨（scenes/chen.tscn）在主层雪地上走，←/→ 或 A/D 走（按住 Shift 快一点），
## ↓ / S 转过来正面站着，空格让晨自己一直往右走（展示模式）/ 停下。
## 镜头水平跟着晨（有一点平滑，往她面朝的方向多看 LOOK 像素），竖直固定 135。
## 图层是 tools/snowfield_art.py 画的，各层 scroll_scale 和那个脚本里的 SCROLL 一样。
## 飘雪在这里画（不烤进图层）：SnowBack 在近岸（mid）和主层之间，1 像素、慢、跟镜头 0.8；
## SnowFront 在前景层前面，2 像素、快一点、跟镜头 1.3。硬边、不透明，颜色是这颗星球的丁香白（白天档接近白，L 0.9 上下；极夜档暗得多）。
## 晨没有调 set_env：chen.gd 的 ENVS 里还没有雪原这一项，不染色（作者说要染再加，那是 chen.gd 的事）。
##
## 命令行（-- 后面）：
##   --x=300            开场镜头左边缘在 x=300（晨站在镜头里）
##   --walk=3           开场晨自动往右走 3 秒再停（负数往左走）
##   --shot=out.png     存一张图后退出：有 --walk 就在走完那一刻存，否则开场 20 帧后存
##   --shots=目录 --start=30 --every=3 --count=8
##                      连拍：从第 start 帧开始，每 every 帧存一张 目录/shot_000.png …，存够 count 张退出
##   --nosnow           不画飘雪
##   --time=night|dusk  换成存档的时段：night 极夜、dusk 暮光（中亮），用 art/snowfield/alt/night/、alt/dusk/ 的七层图，
##                      飘雪颜色、暗角强度跟着换。不传 = 阴天白天（作者 2026-12-02 选定，art/snowfield/*.png）
## 例：Godot --path . res://scenes/snowfield_test.tscn --fixed-fps 30 -- --x=240 --shots=/tmp/s --start=10 --every=3 --count=40

const LOOK := 36.0          # 镜头往晨面朝的方向多看多少像素
const FOLLOW := 3.0         # 跟随的快慢（越大越紧）
const W := 960.0
const GROUND := 228.0
## 冻住的小溪：主层 x 范围、比两边低几像素（和 tools/snowfield_art.py 的 CREEK_* 一样）
const CREEK_X0 := 606.0
const CREEK_X1 := 680.0
const CREEK_D := 4.0

## 飘雪：[颗数, 大小, 下落速度范围, 跟镜头的比例, 颜色]（颜色是白天档的，别的时段在 TIMES 里换）
const SNOW_BACK := [70, 1, Vector2(9.0, 16.0), 0.8, Color(0.91, 0.847, 0.914)]
const SNOW_FRONT := [24, 2, Vector2(20.0, 32.0), 1.3, Color(0.949, 0.886, 0.953)]
const WIND := -5.0          # 往左飘（像素 / 秒）
## 存档的时段：[后层飘雪颜色, 前层飘雪颜色, 暗角强度]。颜色是 tools/snowfield_art.py 的 col(MODE["flake"], raw=True)。
## 白天（默认）的暗角 0.2 写在 tscn 里。
const TIMES := {
	"night": [Color(0.439, 0.357, 0.447), Color(0.533, 0.447, 0.537), 0.55],
	"dusk": [Color(0.835, 0.769, 0.839), Color(0.886, 0.82, 0.89), 0.35],
}
## 场景里的视差层 -> 图层文件名
const LAYERS := {"Sky": "sky", "Ridge": "ridge", "Far": "far", "MidFar": "midfar", "Mid": "mid", "Main": "main", "Front": "front"}

@onready var cam: Camera2D = $Camera
@onready var chen: Node2D = $Chen
@onready var snow_back: Node2D = $SnowBack
@onready var snow_front: Node2D = $SnowFront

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
var _snow := true
var _flakes := {}           # 节点 -> Array[Vector4]：(x0, y0, 下落速度, 相位)
var _time := ""


## 主层地面（雪面最上面一行），和 tools/snowfield_art.py 的 ground_y 一样。x 可以一直涨，取 fposmod。
static func ground_y(x: float) -> float:
	x = fposmod(x, W)
	var g := GROUND + 1.8 * sin(TAU * x * 2.0 / W + 0.7) + 1.2 * sin(TAU * x * 5.0 / W + 2.1)
	return g + CREEK_D * creek_k(x)


## 小溪那段往下凹的程度 0..1，两头各 14 像素缓坡（smoothstep）。
static func creek_k(x: float) -> float:
	var a := clampf((x - CREEK_X0) / 14.0, 0.0, 1.0)
	var b := clampf((CREEK_X1 - x) / 14.0, 0.0, 1.0)
	var k := minf(a, b)
	return k * k * (3.0 - 2.0 * k)


func _ready() -> void:
	chen.ground_fn = ground_y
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
		elif a == "--nosnow":
			_snow = false
		elif a.begins_with("--time="):
			_time = a.trim_prefix("--time=")
	if _walked:
		chen.auto_dir = signf(_walk)
		_walk = absf(_walk)
	if _dir != "":
		DirAccess.make_dir_recursive_absolute(_dir)
	cam.position = Vector2(_cam_target(), 135.0)
	var back_cfg: Array = SNOW_BACK.duplicate()
	var front_cfg: Array = SNOW_FRONT.duplicate()
	if TIMES.has(_time):
		var t: Array = TIMES[_time]
		for node_name in LAYERS:
			var spr := get_node("%s/Sprite" % node_name) as Sprite2D
			spr.texture = load("res://art/snowfield/alt/%s/%s.png" % [_time, LAYERS[node_name]])
		back_cfg[4] = t[0]
		front_cfg[4] = t[1]
		($Overlay/Vignette.material as ShaderMaterial).set_shader_parameter("strength", t[2])
	elif _time != "":
		push_warning("snowfield_test: 不认识的 --time=%s（只有 night / dusk），用白天" % _time)
	# 飘雪：每颗的初始位置、速度、摆动相位都用固定 seed，开场画面每次一样
	var rng := RandomNumberGenerator.new()
	rng.seed = 2026
	for pair in [[snow_back, back_cfg], [snow_front, front_cfg]]:
		var node: Node2D = pair[0]
		var cfg: Array = pair[1]
		var arr: Array[Vector4] = []
		var speed: Vector2 = cfg[2]
		for i in int(cfg[0]):
			arr.append(Vector4(rng.randf_range(0.0, 500.0), rng.randf_range(0.0, 280.0),
				rng.randf_range(speed.x, speed.y), rng.randf_range(0.0, TAU)))
		_flakes[node] = arr
		node.visible = _snow
		node.draw.connect(_draw_snow.bind(node, cfg))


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
	if _snow:
		snow_back.queue_redraw()
		snow_front.queue_redraw()
	if _shot != "" and not _walked and _frame == 20:
		_save(_shot)
		get_tree().quit()
	if _dir != "" and _frame >= _start and (_frame - _start) % _every == 0:
		_save(_dir.path_join("shot_%03d.png" % _saved))
		_saved += 1
		if _saved >= _count:
			get_tree().quit()


## 画一层飘雪。屏幕坐标里算：往下落、左右慢慢摆、被风往左带，镜头动时按 cfg[3] 的比例错开（视差）；
## 落到底从上面重新出来。画在世界坐标（节点在世界里），所以加回镜头左边缘。整像素、硬边。
func _draw_snow(node: Node2D, cfg: Array) -> void:
	var left := cam.get_screen_center_position().x - 240.0
	var size: int = cfg[1]
	var k: float = cfg[3]
	var c: Color = cfg[4]
	for f in _flakes[node]:
		var sway := 3.0 * sin(_t * 0.7 + f.w) + 1.5 * sin(_t * 1.9 + f.w * 2.0)
		var sx := fposmod(f.x + WIND * _t + sway - left * k, 500.0) - 10.0
		var sy := fposmod(f.y + f.z * _t, 280.0) - 5.0
		node.draw_rect(Rect2(Vector2(round(left + sx), round(sy)), Vector2(size, size)), c)


func _save(path: String) -> void:
	RenderingServer.force_draw(false)
	get_viewport().get_texture().get_image().save_png(path)
