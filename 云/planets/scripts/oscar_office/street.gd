extends Node2D
## 窗外的雨街，只从窗户和门的玻璃里看得见。城和路灯的光是一张图，兜帽人和雨现走。
## 兜帽人用作者 art/city/ 的原图，只读，颜色由现成的 city_crowd_ramp 给。
const KIT := preload("res://planets/scripts/oscar_office/kit.gd")
const RAMP := preload("res://scripts/city_crowd_ramp.gdshader")
const FAR := preload("res://art/city/hood_90.png")
const NEAR := preload("res://art/city/hood_110.png")
const LEFT := 290.0
const RIGHT := 690.0
## [远近, 第几行, 从哪儿开始, 每秒几格，负的往左]
const PEOPLE := [
	[0, 1, 334, -15.0], [0, 5, 392, 17.0], [0, 0, 448, -16.0], [0, 7, 520, 15.0], [0, 3, 600, -17.0],
	[1, 2, 376, -22.0], [1, 9, 470, 24.0], [1, 0, 590, 21.0], [1, 5, 660, -23.0],
]

## 每种人走一圈往前多远（个子的几倍），city_art.py 的 HOOD_TYPES 算的
const CYCLE := [0.467, 0.433, 0.453, 0.437, 0.313, 0.378, 0.356, 0.342, 0.396, 0.381]

var clock := 0.0
var cam := 0.0
var back: Sprite2D
var people: Array[Sprite2D] = []
var rain := Node2D.new()
var passer: Sprite2D              # 从窗外走过去的客户
var passed := -1.0


func _ready() -> void:
	back = KIT.sprite("street")
	add_child(back)
	for one: Array in PEOPLE:
		var s := Sprite2D.new()
		var near: bool = one[0] == 1
		s.centered = false
		s.texture = NEAR if near else FAR
		s.region_enabled = true
		s.flip_h = one[3] < 0.0
		var m := ShaderMaterial.new()
		m.shader = RAMP
		m.set_shader_parameter("lo", Color8(7, 11, 12) if near else Color8(26, 33, 34))
		m.set_shader_parameter("hi", Color8(26, 32, 34) if near else Color8(54, 63, 64))
		m.set_shader_parameter("rim", Color8(70, 82, 84) if near else Color8(92, 106, 106))
		m.set_shader_parameter("glow", Color8(96, 118, 118))
		s.material = m
		add_child(s)
		people.append(s)
	passer = KIT.sprite("passer", KIT.data().people.passer)
	passer.hide()
	add_child(passer)
	rain.draw.connect(_rain)
	add_child(rain)
	step(0.0)


func step(delta: float) -> void:
	clock += delta
	back.position.x = roundf(cam * 0.10) - 8.0
	for i in people.size():
		var one: Array = PEOPLE[i]
		var near: bool = one[0] == 1
		var size := Vector2(79, 110) if near else Vector2(66, 90)
		var x := fposmod(float(one[2]) + clock * float(one[3]) - LEFT, RIGHT - LEFT) + LEFT
		var frame := (int(clock * absf(one[3]) / (size.y * CYCLE[one[1]]) * 8.0) + i * 3) % 8       # 走多远换多少步，脚不打滑
		people[i].region_rect = Rect2(frame * size.x, one[1] * size.y, size.x, size.y)
		people[i].position = Vector2(roundf(x + cam * (0.02 if near else 0.06) - size.x * 0.5), (226.0 if near else 214.0) - size.y)
	if passed >= 0.0:
		passed += delta
		var info: Dictionary = KIT.data().people.passer
		var x := 600.0 - passed * 40.0
		passer.region_rect = KIT.cell(info, int(passed * 10.0) % int(info.n))
		passer.position = Vector2(roundf(x + cam * 0.05) - float(info.foot[0]), 202.0 - float(info.foot[1]))     # 她矮，站高一截才露得过窗台；脚反正看不见
		passer.visible = x > 300.0
		if x <= 300.0:
			passed = -1.0
	rain.queue_redraw()


## 客户出了门，淋着雨从窗前走过去。
func pass_by() -> void:
	passed = 0.0


static func dice(n: int, salt: float) -> float:
	return fposmod(sin(n * 12.9898 + salt * 78.233) * 43758.5453, 1.0)


func _rain() -> void:
	# 空中的雨：一道道斜着落，远的细、近的长
	for i in 54:
		var fast := 210.0 + 130.0 * dice(i, 1.0)
		var long := 4.0 + 5.0 * dice(i, 2.0)
		var y := fposmod(dice(i, 3.0) * 200.0 + clock * fast, 200.0) + 44.0
		var x := 336.0 + dice(i, 4.0) * 300.0 - (y - 44.0) * 0.12
		var half := roundf(long * 0.5)
		var wet := Color(0.62, 0.74, 0.73, 0.12 + 0.13 * dice(i, 5.0))
		rain.draw_rect(Rect2(roundf(x), roundf(y), 1, half), wet)
		rain.draw_rect(Rect2(roundf(x) - 1.0, roundf(y) + half, 1, half), wet)
	# 玻璃上的水珠：停一会儿，攒够了往下淌一截
	for i in 26:
		var slow := clock * (0.16 + 0.2 * dice(i, 6.0)) + dice(i, 7.0) * 9.0
		var go := floorf(slow) + smoothstep(0.55, 1.0, fposmod(slow, 1.0))
		var y := fposmod(dice(i, 8.0) * 120.0 + go * 19.0, 124.0) + 50.0
		var x := roundf(346.0 + dice(i + int(go) / 7, 9.0) * 270.0)
		var tail := 3.0 + 7.0 * smoothstep(0.5, 0.8, fposmod(slow, 1.0))
		rain.draw_rect(Rect2(x, roundf(y - tail), 1, roundf(tail)), Color(0.60, 0.70, 0.69, 0.14))
		rain.draw_rect(Rect2(x, roundf(y), 1, 2), Color(0.70, 0.82, 0.80, 0.42))
