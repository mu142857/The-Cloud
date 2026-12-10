extends Node2D
## 狭缝峡谷。八层卷轴跟 tools/canyon_slot_art.py 的合成顺序一致。
## 方向键或 A/D 移动，Shift 加速，空格切换自动行走。--x=640 设镜头左缘。
## --qa 通过输入模拟检验往返位移、每层贴图与平铺、八层在画布上的实际位移及脚点。

const VIEW_HALF := 240.0
const LOOK := 40.0
const FOLLOW := 3.0
const W := 960.0
const PERIOD := W
const GROUND := 228.0
const LAYERS := ["Sky", "Ridge", "Distant", "Far", "MidFar", "Mid", "Main", "Front"]
const SCALE_X := [0.0, 0.06, 0.11, 0.18, 0.38, 0.62, 1.0, 1.4]

@onready var camera: Camera2D = $Camera
@onready var chen = $Chen
@onready var slot_light: Node2D = $SlotLight

var camera_x := VIEW_HALF
var qa := false
var qa_frame := 0
var start_x := 0.0
var right_x := 0.0
var camera_after_right := 0.0
var right_view := PackedFloat32Array()
var worst_foot_error := 0.0

const DIP_X := 560.0
const DIP_HW := 120.0
const DIP_D := 5.0


static func ground_y(x: float) -> float:
	x = fposmod(x, W)
	var d := absf(fposmod(x - DIP_X + W / 2.0, W) - W / 2.0)
	var dip := 0.5 * (1.0 + cos(PI * d / DIP_HW)) if d < DIP_HW else 0.0
	return GROUND + 1.5 * sin(TAU * x * 2.0 / W) + 1.0 * sin(TAU * x * 3.0 / W + 2.0) + DIP_D * dip


# 晨的共用脚本会再加 SINK=1，峡谷 compose 的锚点直接落在地面行，回调抵消这 1 像素。
static func actor_floor(x: float) -> float:
	return ground_y(x) - 1.0


func _ready() -> void:
	chen.ground_fn = actor_floor
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--x="):
			chen.position.x = roundf(arg.trim_prefix("--x=").to_float()) + VIEW_HALF - LOOK
		elif arg == "--qa":
			qa = true
	chen.position.y = roundf(ground_y(chen.position.x))
	start_x = chen.position.x
	camera_x = chen.position.x + LOOK
	camera.position.x = roundf(camera_x)
	camera.force_update_scroll()
	slot_light.draw.connect(_draw_slot_light)


func _process(delta: float) -> void:
	if Input.is_action_just_pressed("ui_accept") and not qa:
		chen.auto_dir = 0.0 if chen.auto_dir != 0.0 else 1.0
	var target: float = chen.position.x + chen.facing * LOOK
	camera_x = lerpf(camera_x, target, 1.0 - exp(-FOLLOW * delta))
	camera.position.x = roundf(camera_x)
	slot_light.queue_redraw()
	if qa:
		_verify_walk()


# 光尘挂在 0.38 层的天缝上，下端止于路面后方。近侧崖与人物绘于其上。
# 恒定坡度和宽度对应正侧面的平行光束；每 1/6 段重新量化透明度。
func _draw_slot_light() -> void:
	var left := camera.get_screen_center_position().x - VIEW_HALF
	for anchor in [165.0, 624.0, 882.0]:
		var repeat_x := fposmod(float(anchor) - left * 0.38, PERIOD)
		for offset in [-PERIOD, 0.0]:
			var sx: float = repeat_x + float(offset)
			if sx > VIEW_HALF * 2.0 + 14.0 or sx + 218.0 * 0.83 + 23.0 < 0.0:
				continue
			for j in range(6):
				var y0 := roundf(218.0 * j / 6.0)
				var y1 := roundf(218.0 * (j + 1) / 6.0)
				for k in range(3):
					var m: float = [1.0, 0.64, 0.31][k]
					var w0 := (14.0 + 0.037 * y0) * m
					var w1 := (14.0 + 0.037 * y1) * m
					var a := roundi((1.0 - j * 0.116) * float([24, 17, 12][k]))
					var corners := PackedVector2Array([
						Vector2(left + roundf(sx + 0.83 * y0 - w0), y0),
						Vector2(left + roundf(sx + 0.83 * y0 + w0), y0),
						Vector2(left + roundf(sx + 0.83 * y1 + w1), y1),
						Vector2(left + roundf(sx + 0.83 * y1 - w1), y1)])
					slot_light.draw_colored_polygon(corners, Color8(255, 221, 164, a))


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
	worst_foot_error = maxf(worst_foot_error, absf(chen.position.y - roundf(ground_y(chen.position.x))))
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
		ok = ok and worst_foot_error <= 1.0
		print("CANYON_SLOT_QA ", "PASS" if ok else "FAIL", " layers=", layers_ok, " right=", right_px,
			" left=", reverse_px, " foot_error=", worst_foot_error,
			" camera=", camera_delta, " layer_error_px=", errors)
		get_tree().quit(0 if ok else 1)
