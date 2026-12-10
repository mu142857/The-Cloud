extends Node2D
## snow_upper。朝左右行走，平台是场景美术。--x 指定镜头，--qa 验证晨落脚和七层位移。
const VIEW_HALF := 240.0
const LOOK := 40.0
const FOLLOW := 3.0
const W := 1920.0
const PERIOD := W
const GROUND := 228.0
const LAYERS := ["Sky", "Ridge", "Far", "MidFar", "Mid", "Main", "Front"]
const SCALE_X := [0.0, 0.06, 0.18, 0.38, 0.62, 1.0, 1.4]

@onready var camera: Camera2D = $Camera
@onready var chen = $Chen

var camera_x := VIEW_HALF
var qa := false
var qa_frame := 0
var start_x := 0.0
var right_x := 0.0
var camera_after_right := 0.0
var right_view := PackedFloat32Array()
var worst_foot_error := 0.0


static func ground_y(x: float) -> float:
	return GROUND + 1.6 * sin(TAU * x / W * 3.0 + 0.7) + 1.05 * sin(TAU * x / W * 7.0 + 2.0)


func _ready() -> void:
	chen.ground_fn = ground_y
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--x="):
			chen.position.x = roundf(arg.trim_prefix("--x=").to_float()) + VIEW_HALF - LOOK
		elif arg == "--qa":
			qa = true
	chen.position.y = roundf(ground_y(chen.position.x)) + 1.0
	start_x = chen.position.x
	camera_x = chen.position.x + LOOK
	camera.position.x = roundf(camera_x)
	camera.force_update_scroll()


func _process(delta: float) -> void:
	if Input.is_action_just_pressed("ui_accept") and not qa:
		chen.auto_dir = 0.0 if chen.auto_dir != 0.0 else 1.0
	var target: float = chen.position.x + chen.facing * LOOK
	camera_x = lerpf(camera_x, target, 1.0 - exp(-FOLLOW * delta))
	camera.position.x = roundf(camera_x)
	if qa:
		_verify_walk()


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
			var expected := Vector2(480, 270) if i == 0 else Vector2(1920, 270)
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

		ok = ok and worst_foot_error <= 1.0
		print("SNOW_UPPER_QA ", "PASS" if ok else "FAIL", " layers=", layers_ok, " right=", right_px,
			" left=", reverse_px, " foot_error=", worst_foot_error,
			" camera=", camera_delta, " layer_error_px=", errors)
		get_tree().quit(0 if ok else 1)
