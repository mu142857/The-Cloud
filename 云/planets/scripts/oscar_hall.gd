extends Node2D
## 奥斯卡星站厅。远楼、岗塔、铁网都在窗后；只随镜头移动，不产生门点或碰撞。
const ART := "res://planets/art/oscar/"
const RAIN := preload("res://scripts/city_rain.gd")
const CROWD := preload("res://scripts/city_crowd.gd")
const WET := preload("res://scripts/city_wet.gdshader")
const HOODS := preload("res://art/city/hood_11.png")

var district: String
var planes: Array[Sprite2D] = []
var rates: Array[float] = []
var mirror := ShaderMaterial.new()
var sweep: Node2D
var elapsed := 0.0


static func art(file: String) -> Texture2D:
	var path := ART + file + ".png"
	if ResourceLoader.exists(path):
		return load(path) as Texture2D
	# 首次导入前，已启动的开发版也能查看新图。
	return ImageTexture.create_from_image(Image.load_from_file(path))


func _plane(part: String, rate: float) -> Sprite2D:
	var layer := Sprite2D.new()
	layer.centered = false
	layer.texture = art(district + "/" + part)
	add_child(layer)
	planes.append(layer)
	rates.append(rate)
	return layer


func build(central: bool, floor_y: float) -> void:
	district = "central" if central else "visit"
	_plane("sky", 0.0)
	_plane("far", 0.21)
	var towers := _plane("mid", 0.50)
	if not central:
		_yard(towers)
		_plane("fence", 0.74)
	_plane("stage", 1.0)
	# 在角色、车门和灯号之后取一次屏幕倒影。近处的栏杆在镜面前。
	mirror.shader = WET
	mirror.set_shader_parameter("ground", floor_y)
	mirror.set_shader_parameter("persp", 0.018)
	mirror.set_shader_parameter("floor_keep", 0.56)
	mirror.set_shader_parameter("refl_near", 0.49)
	mirror.set_shader_parameter("refl_far", 0.19)
	mirror.set_shader_parameter("streak", 0.27)
	mirror.set_shader_parameter("add_max", 0.064)
	mirror.set_shader_parameter("ripple", 0.58)
	var floor_glass := ColorRect.new()
	floor_glass.position.y = floor_y + 1
	floor_glass.size = Vector2(480 if central else 1440, 269 - floor_y)
	floor_glass.mouse_filter = Control.MOUSE_FILTER_IGNORE
	floor_glass.material = mirror
	floor_glass.z_index = 3
	add_child(floor_glass)
	_plane("front", 1.32).z_index = 4


func _yard(towers: Sprite2D) -> void:
	var walkers := CROWD.new()
	walkers.texture = HOODS
	walkers.frame_size = Vector2i(14, 11)
	walkers.frames = 8
	walkers.types = 10
	walkers.count = 18
	walkers.direction = -1
	walkers.feet_y = 145
	walkers.speed = Vector2(2.5, 2.55)
	walkers.stride = 0.3958
	walkers.tint = Color("#546268")
	towers.add_child(walkers)
	sweep = Node2D.new()
	sweep.draw.connect(_searchlight)
	towers.add_child(sweep)
	var drizzle := RAIN.new()
	drizzle.amount = 1450
	drizzle.lifetime = 1.35
	drizzle.area = Rect2(0, -10, 960, 183)
	drizzle.speed = 114
	drizzle.bottom = 171
	drizzle.color = Color(0.68, 0.78, 0.85, 0.27)
	towers.add_child(drizzle)


func _searchlight() -> void:
	# 灯罩固定在环形挑台的下缘。扫过对面高墙时，画面遮罩由实心窗框和玻璃外铁网提供。
	var u := 521.0
	var end_x := 431.0 + roundf(51 * sin(elapsed * 0.42))
	for j in 4:
		var half_width := 33 - j * 6
		var cone := PackedVector2Array(
			[
				Vector2(u - 2, 89),
				Vector2(u + 3, 89),
				Vector2(end_x + half_width, 165),
				Vector2(end_x - half_width, 165)
			]
		)
		sweep.draw_colored_polygon(cone, Color(0.74, 0.84, 0.89, 0.054))
	var pulse := 0.55 + 0.4 * sin(elapsed * 2)
	sweep.draw_rect(Rect2(551, 21, 2, 2), Color(0.93, 0.33, 0.17, pulse))


func follow(left: float, seconds: float) -> void:
	for i in planes.size():
		planes[i].position.x = left - roundf(left * rates[i])
	mirror.set_shader_parameter("cam_left", left)
	if district == "visit":
		elapsed = seconds
		sweep.queue_redraw()
