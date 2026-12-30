extends Node2D
## 6 层折跃门：人从头往下散成光点，光点往上飘，越飘越淡。画在主角前面。
## 主角身上本来就有一层场景光（scripts/hero_light.gdshader），散的那几行接在它后面，光不丢。
const INC := "#include \"res://planets/scripts/oscar_terminal/going.gdshaderinc\"\n"
const INKS := [Color("#fafff9"), Color("#e4fcf1"), Color("#bdf5e2"), Color("#86e5cd"), Color("#4ccab2"), Color("#25a08f")]
const SWAY := [0, 0, 1, 1, 0, -1]

var _dots: Array = []                  # [x, y, 一秒几格, 走了多久, 能走多久, 高几格]
var _owed := 0.0


## 旅客用的。
static func skin(cell: Vector2) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = preload("res://planets/scripts/oscar_terminal/going.gdshader")
	m.set_shader_parameter("cell", cell)
	return m


## 把主角那层光的着色器接上散掉的几行，返回接好的。原来的不动。
static func melt(light: Shader) -> Shader:
	var code := light.code
	var end := code.rfind("}")
	var s := Shader.new()
	s.code = code.substr(0, end).replace("void fragment() {", INC + "\nvoid fragment() {") + "\tCOLOR = going(COLOR, floor(UV / TEXTURE_PIXEL_SIZE));\n}\n"
	return s


## 从 at 这一行往上冒。每秒 rate 颗，左右散开 wide 格。
func puff(at: Vector2, wide: float, rate: float, delta: float) -> void:
	_owed += rate * delta
	while _owed >= 1.0:
		_owed -= 1.0
		_dots.append([roundf(at.x + clampf(randfn(0.0, wide * 0.45), -wide, wide)), at.y + randf_range(-2.0, 8.0), randf_range(26.0, 64.0), 0.0, randf_range(0.5, 1.2), 2 if randf() < 0.4 else 1])


func _process(delta: float) -> void:
	if _dots.is_empty():
		return
	for one: Array in _dots:
		one[3] += delta
	_dots = _dots.filter(func(one: Array) -> bool: return one[3] < one[4])
	queue_redraw()


func _draw() -> void:
	for one: Array in _dots:
		var up := roundf(one[2] * one[3])
		var ink: Color = INKS[mini(INKS.size() - 1, int(one[3] / one[4] * INKS.size()))]
		draw_rect(Rect2(one[0] + SWAY[(int(up) / 7 + int(one[0])) % 6], roundf(one[1]) - up, 1, one[5]), ink)
