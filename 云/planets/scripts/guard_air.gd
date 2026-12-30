extends Node2D
## 地面警察和登记窗口共用飞碟的褪色层。只在镜头里画，不写 air.press 或执法状态。
const AIR := preload("res://planets/scripts/drone_air.gdshader")
const LOOKS := "res://planets/data/drone_look.json"
const VIEW := Vector2(480, 270)

var _film := ShaderMaterial.new()
var _ash := Node2D.new()
var _heavy := 0.0
var _clock := 0.0
var _eye := Vector2.ZERO
var _feet := Vector2.ZERO


func _ready() -> void:
	top_level = true
	z_index = 3992
	visible = false
	var copy := BackBufferCopy.new()
	copy.copy_mode = BackBufferCopy.COPY_MODE_VIEWPORT
	add_child(copy)
	var tint := ColorRect.new()
	tint.mouse_filter = Control.MOUSE_FILTER_IGNORE
	tint.size = VIEW
	tint.material = _film
	_film.shader = AIR
	add_child(tint)
	add_child(_ash)
	_ash.draw.connect(_flakes)
	var look: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(LOOKS))
	var q: Dictionary = look["抽"]
	var grey: Array = q["灰"]
	var settings := {
		"ash": Vector3(grey[0], grey[1], grey[2]), "spread": q["漫"], "reach": q["远"],
		"hard": q["硬"], "drained": q["几成"], "bright_kept": q["亮处留"], "her_kept": q["留她"],
		"near_dark": 0.31, "corners": 0.42, "dark": 0.0, "power": 0.0,
		"shade_by": Vector3.ONE, "aim": -100000.0
	}
	for key in settings:
		_film.set_shader_parameter(key, settings[key])


## 多人同屏只取最近的一个。按脚底算楼层，避免楼上楼下隔着天花板也压黑。
func step(dt: float, hero: Node2D, guards: Array, desk := false) -> void:
	if not is_instance_valid(hero) or not hero.is_inside_tree():
		hide()
		_heavy = 0.0
		return
	var nearest := 215.0
	_feet = hero.global_position
	for guard: Node2D in guards:
		if not is_instance_valid(guard) or not guard.is_visible_in_tree(): continue
		var foot := guard.global_position
		if desk: foot += Vector2(43, 107)
		var gap := (foot - _feet) * Vector2(1, 2.75)
		if gap.length() >= nearest: continue
		nearest = gap.length()
		_eye = foot - Vector2(0, 97 if desk else 53)
	var want := 1.0 - smoothstep(45.0, 215.0, nearest)
	if want == 0.0 and _heavy == 0.0: return
	var leaving := want < _heavy
	_heavy = move_toward(_heavy, want, dt * (1.55 if leaving else 4.5))
	visible = _heavy > 0.0
	if not visible: return
	_clock += dt
	global_position = get_canvas_transform().affine_inverse().origin.round()
	_film.set_shader_parameter("much", _heavy)
	_film.set_shader_parameter("corner", global_position)
	_film.set_shader_parameter("her", _feet.round() - Vector2(0, 19))
	_film.set_shader_parameter("lens", _eye.round())
	_film.set_shader_parameter("ebb", 0.35 if leaving else 0.0)
	_ash.queue_redraw()


func _flakes() -> void:
	# 三种速度，越靠近越密。灰从脚边往上卷，避开眼睛和主角的脸。
	var center := _eye.lerp(_feet, 0.42)
	for i in 128:
		var depth := float(i % 3)
		var age := fposmod(_clock * (0.41 + depth * 0.14) + i * 0.618, 1.0)
		var x := center.x + (fposmod(i * 0.439, 1.0) - 0.5) * 410.0
		x += sin(i * 9.3 + age * 5.0) * (7.0 + depth * 3.0) + (_eye.x - center.x) * age
		var p := Vector2(x, _feet.y + 9.0 - age * (148.0 + depth * 46.0))
		if p.distance_squared_to(_eye) < 196 or p.distance_squared_to(_feet - Vector2(0, 44)) < 256: continue
		var a := smoothstep(0.0, 0.13, age) * (1.0 - smoothstep(0.67, 1.0, age))
		var size := Vector2(3 if i % 7 == 0 else 1, 2 if i % 3 == 0 else 1)
		_ash.draw_rect(Rect2((p - global_position).round(), size), Color(0.012, 0.006, 0.01, a * sqrt(_heavy)))
