extends Node2D
## 《云》废弃工人小镇 · 2026-12-07。←/→、A/D 及 Shift 沿用晨的移动。
## 镜头只跟 x，七层是 tools/fungal_town_ruin_art.py 的同名贴图。
## 孢子由固定种子给初值，缓慢上升、向右漂移，前后两组分别用不同视差。
## --x=300 可从指定镜头左边界进入。--qa 在 headless 下模拟左右输入且验证落脚和镜头。

const VIEW_HALF := 240.0
const LOOK := 40.0
const PERIOD := 1920.0
const SPORE_PERIOD := 960.0
const FOLLOW := 4.0
const SCALE_X := [0.0, 0.06, 0.18, 0.38, 0.62, 1.0, 1.4]
const LAYERS := ["Sky", "Ridge", "Far", "MidFar", "Mid", "Main", "Front"]
const POLLEN := Color8(230, 181, 188)
const POLLEN_LIT := Color8(255, 241, 199)
const AMBER := Color8(233, 196, 132)
const AMBER_LIT := Color8(255, 246, 175)
const SPORE_NEAR_GLOW := Color8(255, 202, 133, 100)
const SPORE_OUTER_GLOW := Color8(255, 171, 147, 38)
const SHADOW := Color8(52, 66, 82)

@onready var camera: Camera2D = $Camera
@onready var chen = $Chen
@onready var behind: Node2D = $SporesBehind
@onready var front: Node2D = $SporesFront
@onready var shadow: Node2D = $FootShadow

var elapsed := 0.0
var camera_x := VIEW_HALF
var qa := false
var qa_frame := 0
var start_x := 0.0
var right_x := 0.0
var camera_after_right := 0.0
var first_spore := Vector2.ZERO
var worst_foot_error := 0.0
var right_view := PackedFloat32Array()


static func ground_y(x: float) -> float:
	var a := TAU * fposmod(x, PERIOD) / PERIOD
	return roundf(228.0 + 1.6 * sin(3.0*a+0.7) + 1.05 * sin(7.0*a+2.0))


static func spore_hash(i: int, n: int) -> float:
	var h := (i + 11) * 15427 + (n + 7) * 29453 + (i + 3) * (n + 5) * 7243 + (i + 1) * (i + 1) * 239
	return float(h % 65521) / 65521.0


func _ready() -> void:
	chen.ground_fn = ground_y
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--x="):
			chen.position.x = roundf(arg.trim_prefix("--x=").to_float()) + VIEW_HALF - LOOK
		elif arg == "--qa":
			qa = true
	chen.position.y = ground_y(chen.position.x) + 1.0
	camera_x = chen.position.x + LOOK
	camera.position.x = roundf(camera_x)
	camera.force_update_scroll()
	behind.draw.connect(_draw_spores.bind(behind, false))
	front.draw.connect(_draw_spores.bind(front, true))
	shadow.draw.connect(_draw_shadow)
	if qa:
		start_x = chen.position.x
		first_spore = _spore_position(0, 0.63, 0.0, 0.0)


func _process(delta: float) -> void:
	elapsed += delta
	var target: float = chen.position.x + chen.facing * LOOK
	camera_x = lerpf(camera_x, target, 1.0 - exp(-FOLLOW * delta))
	camera.position.x = roundf(camera_x)
	behind.queue_redraw()
	front.queue_redraw()
	shadow.queue_redraw()
	if qa:
		_verify_walk()


static func _spore_position(i: int, k: float, time: float, left: float) -> Vector2:
	var phase := spore_hash(i, 3) * TAU
	var drift := time * (3.0 + spore_hash(i, 4) * 5.0) + 4.4 * sin(time * 0.58 + phase)
	var rise := -time * (1.6 + 2.6 * spore_hash(i, 2)) + 4.8 * sin(time * 0.72 + phase)
	var x := fposmod(spore_hash(i, 0) * SPORE_PERIOD + drift - left * k, SPORE_PERIOD)
	var y := 18.0 + fposmod(spore_hash(i, 1) * 184.0 + rise, 184.0)
	return Vector2(roundf(x), roundf(y))


func _draw_spores(node: Node2D, close: bool) -> void:
	var left := camera.get_screen_center_position().x - VIEW_HALF
	var k := 1.13 if close else 0.63
	var start := 48 if close else 0
	var end := 73 if close else 48
	for i in range(start, end):
		var screen := _spore_position(i, k, elapsed, left)
		if screen.x > 481:
			continue
		var pos := Vector2(roundf(left + screen.x), screen.y)
		var phase := spore_hash(i, 3) * TAU
		var pulse := 0.5 + 0.5 * sin(elapsed * 1.16 + phase * 3.0)
		var golden := i % 6 == 0
		if (close or golden) and pulse > 0.63:
			node.draw_rect(Rect2(pos + Vector2(-1, -2), Vector2(3, 1)), SPORE_OUTER_GLOW)
			node.draw_rect(Rect2(pos + Vector2(-2, -1), Vector2(5, 3)), SPORE_OUTER_GLOW)
			node.draw_rect(Rect2(pos + Vector2(-1, 2), Vector2(3, 1)), SPORE_OUTER_GLOW)
			for offset in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
				node.draw_rect(Rect2(pos + offset, Vector2.ONE), SPORE_NEAR_GLOW)
		var lit := AMBER_LIT if golden else POLLEN_LIT
		var dim := AMBER if golden else POLLEN
		node.draw_rect(Rect2(pos, Vector2.ONE), lit if pulse > 0.63 else dim)


func _draw_shadow() -> void:
	var p := Vector2(chen.position.x, ground_y(chen.position.x))
	var rim := PackedVector2Array([p+Vector2(-14,2), p+Vector2(-8,0), p+Vector2(4,0),
		p+Vector2(13,2), p+Vector2(6,3), p+Vector2(-11,3)])
	shadow.draw_colored_polygon(rim, SHADOW)


# 同一帧读实际画布变换。第一个值是固定世界原点，用它测相机的屏幕位移。
# 归一化掉视口缩放，保证误差始终以原生 480×270 像素为单位。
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
	worst_foot_error = maxf(worst_foot_error, absf(chen.position.y - ground_y(chen.position.x) - 1.0))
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
		var moving_spore := first_spore.distance_to(_spore_position(0, 0.63, elapsed, 0.0))
		var camera_delta := camera_after_right - camera.get_screen_center_position().x
		var ok := layers_ok and right_px > 140 and reverse_px > 140 and camera_delta > 100 and pan > 100
		ok = ok and worst_foot_error <= 1.0 and moving_spore > 5.0
		print("FUNGAL_TOWN_RUIN_QA ", "PASS" if ok else "FAIL", " layers=", layers_ok, " right=", right_px,
			" left=", reverse_px, " foot_error=", worst_foot_error, " spore=", moving_spore,
			" camera=", camera_delta, " layer_error_px=", errors)
		get_tree().quit(0 if ok else 1)
