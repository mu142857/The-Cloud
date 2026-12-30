extends Node2D
## 奥斯卡星两站的一拨人：走路的、站着坐着等的。兜帽人在这颗星球上都是律师，所以别人都不戴兜帽，也不是人类。
## 同一排的人走得一样快，隔得远，不会叠在一起；步子和个子各是各的。
## 帧图是 planets/tools/oscar_station_people.py 画的灰度档，oscar_folk.gdshader 上明度，算法和兜帽大街的一样。
## 每个人按最近的灯挑光从哪边来，亮边只在朝灯那一侧；走过灯底下时分几档换过去。
## 一拨人一个节点，同一套 lo / hi / rim；先加进来的画在后面。
const RAMP := preload("res://planets/scripts/oscar_folk.gdshader")
const CELL := Vector2(112, 100)
## walk.png 每行一种。step = 走一圈（12 帧）往前多少像素，照这个走脚不打滑。wide = 脚下影子多宽。
const WALK := {
	"heron": {row = 0, step = 36.0, wide = 20},
	"walrus": {row = 1, step = 22.0, wide = 42},
	"ibex": {row = 3, step = 30.0, wide = 20},
	"mice": {row = 4, step = 20.0, wide = 32},
	"tortoise": {row = 5, step = 14.0, wide = 40},
}
## wait.png 每行一种：平时、吸气、动作一、动作二。
const WAIT := {
	"heron_up": [0, 20], "toad_up": [1, 30], "tortoise": [2, 40], "toad_box": [3, 30], "hare": [4, 14], "ibex": [5, 20], "mice": [6, 32],
}
## 等人的拍子，一格 0.1 秒。
const BEAT := "0000000000001111111111110000000000000111111111111000000222222222222222000000011111111111000000000003333333330000000111111111100000000222222222"

var walk: Texture2D
var wait: Texture2D
var lawyer: Texture2D
## 这一拨人附近的灯，横坐标。
var lights: Array[float] = []
## 换边换得多干脆。越大，两侧都亮的那一段越短。
var snap := 1.6
var people: Array[Dictionary] = []


func dye(lo: Color, hi: Color, rim: Color, glow := Color(0.38, 0.49, 0.525)) -> void:
	var paint := ShaderMaterial.new()
	paint.shader = RAMP
	paint.set_shader_parameter("lo", lo)
	paint.set_shader_parameter("hi", hi)
	paint.set_shader_parameter("rim", rim)
	paint.set_shader_parameter("glow", glow)
	material = paint


## 暗、亮两档中间再插两档，衣服才有自己的底色。
func cloth(low_mid: Color, high_mid: Color) -> void:
	var paint := material as ShaderMaterial
	paint.set_shader_parameter("low_mid", low_mid)
	paint.set_shader_parameter("high_mid", high_mid)
	paint.set_shader_parameter("four", 1.0)


## 从 left 走到 left + span，再从头绕回来。way：1 往右，-1 往左。
func stroll(who: String, x: float, feet: float, way: float, speed: float, left: float, span: float) -> void:
	var kind: Dictionary = WALK[who]
	people.append({
		tex = walk, row = kind.row, cell = CELL, x = x, feet = feet, way = way, speed = speed,
		step = kind.step, frames = 12, wide = kind.wide, left = left, span = span, t = x * 0.37
	})


## 提公文包赶路的律师，作者的人，公文包重画亮了一点。平时的兜帽人一秒走 21，他走 42。
func hurry(x: float, feet: float, way: float, speed: float, left: float, span: float) -> void:
	people.append({
		tex = lawyer, row = 0, cell = Vector2(72, 100), x = x, feet = feet, way = way, speed = speed,
		step = 39.58, frames = 8, wide = 24, left = left, span = span, t = 0.0
	})


func stay(who: String, x: float, feet: float, way: float) -> void:
	people.append({
		tex = wait, row = WAIT[who][0], cell = CELL, x = x, feet = feet, way = way, speed = 0.0,
		step = 1.0, frames = 1, wide = WAIT[who][1], left = 0.0, span = 0.0, t = x * 0.173
	})


## 光从哪边来：0 左，1 右，灯在头顶时是中间的几档。
func _side(x: float) -> float:
	var pull := 0.0
	var total := 0.0
	for lamp in lights:
		var gap := lamp - x
		var near := 1.0 / (1.0 + pow(gap / 90.0, 2.0))
		pull += near * gap / (absf(gap) + 24.0)
		total += near
	if total == 0.0:
		return 0.0
	return roundf(clampf(0.5 + pull / total * snap, 0.0, 1.0) * 4.0) * 0.25


func _process(delta: float) -> void:
	for one in people:
		one.t += delta
		if one.speed > 0.0:
			one.x = one.left + fposmod(one.x + one.way * one.speed * delta - one.left, one.span)
	queue_redraw()


func _draw() -> void:
	for one in people:
		draw_rect(Rect2(roundf(one.x - one.wide * 0.5), one.feet + 1.0, one.wide, 2), Color(0, 0, 0, 0.65))
	for one in people:
		var frame: int
		if one.speed > 0.0:
			frame = int(one.t * one.speed / one.step * one.frames) % int(one.frames)
		else:
			frame = BEAT[int(one.t * 10.0) % BEAT.length()].to_int()
		var cell: Vector2 = one.cell
		var from := Rect2(Vector2(frame, one.row) * cell, cell)
		var at := Vector2(roundf(one.x - cell.x * 0.5), one.feet - cell.y + 1.0)
		var side := _side(one.x)
		if one.way > 0.0:
			draw_texture_rect_region(one.tex, Rect2(at, cell), from, Color(side, 1, 1))
		else:
			draw_set_transform(Vector2(at.x + cell.x, at.y), 0.0, Vector2(-1, 1))
			draw_texture_rect_region(one.tex, Rect2(Vector2.ZERO, cell), from, Color(1.0 - side, 1, 1))
			draw_set_transform(Vector2.ZERO)
