extends Node2D
## 雪原·冻住的瀑布。七层贴图、地面和 Python 预览同坐标，阴天用原雪原的右上光。
## ←/→ 或 A/D 移动，Shift 加速，空格切换自动步行。默认沿用雪原白天的细雪，--no-snow 可关闭。
## --x=300 指定开场镜头左缘；--qa 验证双向行走、脚点与七层实测位移。

const VIEW_HALF := 240.0
const LOOK := 40.0
const FOLLOW := 3.0
const W := 960.0
const PERIOD := W
const GROUND := 228.0
const CREEK_X0 := 606.0
const CREEK_X1 := 680.0
const CREEK_D := 4.0
const WIND := -5.0
const LAYERS := ["Sky", "Ridge", "Far", "MidFar", "Mid", "Main", "Front"]
const SCALE_X := [0.0, 0.06, 0.18, 0.38, 0.62, 1.0, 1.4]
const SNOW_BACK := [70, 1, Vector2(9.0, 16.0), 0.8, Color(0.91, 0.847, 0.914)]
const SNOW_FRONT := [24, 2, Vector2(20.0, 32.0), 1.3, Color(0.949, 0.886, 0.953)]

@onready var camera: Camera2D = $Camera
@onready var chen = $Chen

var _snow := true
var _flakes := {}
var _t := 0.0
var camera_x := VIEW_HALF
var qa := false
var qa_frame := 0
var start_x := 0.0
var right_x := 0.0
var camera_after_right := 0.0
var right_view := PackedFloat32Array()
var worst_foot_error := 0.0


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
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--x="):
			chen.position.x = roundf(arg.trim_prefix("--x=").to_float()) + VIEW_HALF - LOOK
		elif arg == "--no-snow" or arg == "--nosnow":
			_snow = false
		elif arg == "--qa":
			qa = true
	chen.position.y = roundf(ground_y(chen.position.x)) + 1.0
	start_x = chen.position.x
	camera_x = chen.position.x + LOOK
	camera.position.x = roundf(camera_x)
	camera.force_update_scroll()
	if _snow:
		var rng := RandomNumberGenerator.new()
		rng.seed = 2026
		for pair in [[$SnowBack, SNOW_BACK], [$SnowFront, SNOW_FRONT]]:
			var node: Node2D = pair[0]
			var cfg: Array = pair[1]
			var arr: Array[Vector4] = []
			var speed: Vector2 = cfg[2]
			for i in int(cfg[0]):
				arr.append(Vector4(rng.randf_range(0.0, 500.0), rng.randf_range(0.0, 280.0),
					rng.randf_range(speed.x, speed.y), rng.randf_range(0.0, TAU)))
			_flakes[node] = arr
			node.draw.connect(_draw_snow.bind(node, cfg))


func _process(delta: float) -> void:
	if Input.is_action_just_pressed("ui_accept") and not qa:
		chen.auto_dir = 0.0 if chen.auto_dir != 0.0 else 1.0
	var target: float = chen.position.x + chen.facing * LOOK
	camera_x = lerpf(camera_x, target, 1.0 - exp(-FOLLOW * delta))
	camera.position.x = roundf(camera_x)
	if _snow:
		_t += delta
		$SnowBack.queue_redraw()
		$SnowFront.queue_redraw()
	if qa:
		_verify_walk()


## 画一层飘雪。屏幕坐标里算：往下落、左右慢慢摆、被风往左带，镜头动时按 cfg[3] 的比例错开（视差）；
## 落到底从上面重新出来。画在世界坐标（节点在世界里），所以加回镜头左边缘。整像素、硬边。
func _draw_snow(node: Node2D, cfg: Array) -> void:
	var left := camera.get_screen_center_position().x - 240.0
	var size: int = cfg[1]
	var k: float = cfg[3]
	var c: Color = cfg[4]
	for f in _flakes[node]:
		var sway := 3.0 * sin(_t * 0.7 + f.w) + 1.5 * sin(_t * 1.9 + f.w * 2.0)
		var sx := fposmod(f.x + WIND * _t + sway - left * k, 500.0) - 10.0
		var sy := fposmod(f.y + f.z * _t, 280.0) - 5.0
		node.draw_rect(Rect2(Vector2(round(left + sx), round(sy)), Vector2(size, size)), c)


func _sample_view() -> PackedFloat32Array:
	var root_view := get_global_transform_with_canvas()
	var scale_x := root_view.x.length()
	var xs := PackedFloat32Array([root_view.origin.x / scale_x])
	for layer_name in LAYERS:
		var sprite := get_node("%s/Sprite" % layer_name) as Sprite2D
		xs.append(sprite.get_global_transform_with_canvas().origin.x / scale_x)
	return xs


func _verify_walk() -> void:
	qa_frame += 1
	worst_foot_error = maxf(worst_foot_error, absf(chen.position.y - roundf(ground_y(chen.position.x)) - 1.0))
	if qa_frame == 12:
		Input.action_press("ui_right")
	elif qa_frame == 113:
		Input.action_release("ui_right")
		right_x = chen.position.x
		camera_after_right = camera.get_screen_center_position().x
		right_view = _sample_view()
		Input.action_press("ui_left")
	elif qa_frame == 228:
		Input.action_release("ui_left")
		var layers_ok := true
		var end_view := _sample_view()
		var pan: float = end_view[0] - right_view[0]
		var errors := PackedFloat32Array()
		for i in LAYERS.size():
			var layer := get_node(LAYERS[i]) as Parallax2D
			var sprite := layer.get_node("Sprite") as Sprite2D
			var expected := Vector2(480, 270) if i == 0 else Vector2(960, 270)
			layers_ok = layers_ok and is_equal_approx(layer.scroll_scale.x, SCALE_X[i])
			layers_ok = layers_ok and sprite.texture.get_size() == expected
			layers_ok = layers_ok and (i == 0 or layer.repeat_size.x == PERIOD)
			var actual: float = end_view[i + 1] - right_view[i + 1]
			var error := actual - pan * float(SCALE_X[i])
			if i > 0:
				error = wrapf(error, -PERIOD * 0.5, PERIOD * 0.5)
			errors.append(absf(error))
			# 取整和进程回调的帧序会造成少量偏差；相邻两层的预期位移差至少十余像素。
			layers_ok = layers_ok and absf(error) <= 5.0
		var reverse_px: float = right_x - chen.position.x
		var right_px: float = right_x - start_x
		var camera_delta := camera_after_right - camera.get_screen_center_position().x
		var ok := layers_ok and right_px > 140 and reverse_px > 140 and camera_delta > 100 and pan > 100
		var snow_ok: bool = (not _snow) or (_flakes.size() == 2 and _flakes[$SnowBack].size() == 70 and _flakes[$SnowFront].size() == 24)
		ok = ok and worst_foot_error <= 1.0 and snow_ok
		print("ICEFALL_QA ", "PASS" if ok else "FAIL", " layers=", layers_ok, " right=", right_px,
			" left=", reverse_px, " foot_error=", worst_foot_error,
			" snow=", _snow and snow_ok, " camera=", camera_delta, " layer_error_px=", errors)
		get_tree().quit(0 if ok else 1)
