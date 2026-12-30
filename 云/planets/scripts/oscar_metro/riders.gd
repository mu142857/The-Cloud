extends Node2D
## 车里的乘客。去或离开法务部的车上是作者画的兜帽律师（art/home_train/passengers.png，原图不动）；
## 别的车上是动物，坐着的由 tools/oscar_metro_art.py 从站台那几位改成坐姿。
## 吊环也在这里画。车停着的时候都慢慢停下来，不会一直晃。
const FARE := preload("res://planets/scripts/oscar_metro/fare.gd")
const SHADE := preload("res://planets/scripts/oscar_metro/rider.gdshader")
const LAWYERS := preload("res://art/home_train/passengers.png")
const STRAPS := preload("res://art/home_train/straps.png")
const CELL := Vector2(112, 100)
const BEAT := "0000000000001111111111110000000000000111111111111000000222222222222222000000011111111111000000000003333333330000000111111111100000000222222222"
## 椅面左沿。人坐在往右 14 像素的地方。
const SEATS := [104, 168, 232, 296, 386, 450]
## [哪一行, x, 朝右 1 / 朝左 -1]。行：0 羊 1 鹭 2 兔 3 蛤蟆 4 老鼠母子 5 乌龟。动物的车分两班人。
const CREWS := [
	[[2, 118, 1], [3, 184, 1], [1, 400, 1], [4, 268, 1], [0, 464, 1]],
	[[0, 118, 1], [2, 246, 1], [5, 196, 1], [3, 402, 1], [1, 464, 1]],
]

var lawyers := false
var clock := 0.0                     # 晃的钟，跟着车速走
var crew := 0
var _animals: Texture2D
var _paint := ShaderMaterial.new()


func setup(from: String, to: String) -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	lawyers = from == "law" or to == "law"
	crew = 0 if from == "central" else 1
	_animals = FARE.art("riders")
	_paint.shader = SHADE
	_paint.set_shader_parameter("mode", 1 if lawyers else 0)
	material = _paint


## 空着的椅子，给主角坐：人该坐在的 x。
func free_seats() -> Array[float]:
	var taken: Array[float] = []
	if lawyers:
		taken = [118.0, 182.0, 246.0, 400.0, 464.0]
	else:
		for one: Array in CREWS[crew]:
			if one[0] < 4:
				taken.append(float(one[1]))
	var out: Array[float] = []
	for left: int in SEATS:
		var x := left + 14.0
		if not taken.any(func(t: float) -> bool: return absf(t - x) < 20.0):
			out.append(x)
	return out


func step(delta: float, speed: float, lamps: Array) -> void:
	clock += delta * (0.12 + 0.88 * speed) if speed > 0.02 else 0.0
	_paint.set_shader_parameter("lamps", lamps[0])
	_paint.set_shader_parameter("tint", lamps[1])
	queue_redraw()


func _draw() -> void:
	if lawyers:
		draw_texture_rect_region(LAWYERS, Rect2(0, 128, 480, 104), Rect2(480 * (int(clock * 10.0) % 16), 0, 480, 104))
		return
	for one: Array in CREWS[crew]:
		var t := Time.get_ticks_msec() * 0.01 + float(one[1])
		var from := Rect2(Vector2(BEAT[int(t) % BEAT.length()].to_int(), one[0]) * CELL, CELL)
		draw_texture_rect_region(_animals, Rect2(Vector2(one[1] - 56, 129), CELL), from)
