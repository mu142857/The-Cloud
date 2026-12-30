extends Node2D
## 商业城的远景，画在 tools/oscar_look/back.py，从后往前：天、城里的光、远楼、中楼、近楼、隔壁街，还有广场后面的金楼。
## 每一层只有一个固定的数：镜头走一格，它走几成。横竖都是它，不随位置变，不分段。越远越慢，金楼在街后面，也比街慢。
## 数在 tools/oscar_look/depth.py，导出时写进 facts.far 和 facts.tower.rate；tools/oscar_depth_check.py 沿全城一格一格查。

const PICS := "res://planets/art/oscar/mall/"
const HAZE := preload("res://planets/scripts/oscar_mall/haze.gdshader")
const DEPTH := {"天": -60, "光": -55, "远": -50, "中": -40, "近": -35, "隔壁": -32, "塔": -30}
const HOME := Vector2(2160, 818)            # 站在喷泉前那一屏的镜头左上角：金楼和高台在这里对齐
var _flats: Array = []                      # [精灵, 速度]
var _tower: Sprite2D
var _mid := 2400.0
var _rate := 0.78
var _at := Vector2.ZERO
var _haze := ShaderMaterial.new()
var _fog: Array                             # 金楼离远了罩的雾：[颜色, 最多几成, 离多远开始, 再走多远到头]
var _room: Room

func build(facts: Dictionary) -> void:
	name = "远景"
	for n: String in facts.far:
		_flats.append([_put(n), Vector2(facts.far[n][0], facts.far[n][1])])
	_tower = _put("塔")
	_mid = facts.tower.mid
	_rate = facts.tower.get("rate", 0.78)
	_at = Vector2(facts.tower.at[0], facts.tower.at[1])
	_fog = facts.tower.fog
	_haze.shader = HAZE
	_haze.set_shader_parameter("fog", Color(str(_fog[0])))
	_tower.material = _haze
	_room = Room.new()
	_room.spec = facts.tower.room
	_room.use_parent_material = true        # 窗里的人影也罩在雾里
	_tower.add_child(_room)

func _put(n: String) -> Sprite2D:
	var s := Sprite2D.new()
	s.name = n
	s.texture = load(PICS + n + ".png")
	s.centered = false
	s.z_index = DEPTH[n]
	add_child(s)
	return s

func sync(o: Vector2, t: float) -> void:
	for q: Array in _flats: q[0].position = o - (o * q[1]).round()
	_tower.position = o + (Vector2(_mid, _at.y) - HOME - (o - HOME) * _rate).round() - Vector2(_at.x, 0)
	var far := absf(o.x - HOME.x)           # 只管明暗，不管位置：站在广场上最亮，走远了罩一层雾
	_haze.set_shader_parameter("much", _fog[1] * floorf(clampf((far - _fog[2]) / _fog[3], 0.0, 1.0) * 8.0 + 0.5) / 8.0)
	if _tower.position.y + _room.spec.at[1] > o.y - 80.0 and _tower.position.y + _room.spec.at[1] < o.y + 290.0: _room.pace(t)

## 最高处那扇亮着的窗：他睡不着，来回走。走到头站一会儿，再走回来
class Room extends Node2D:
	const INK := Color8(58, 27, 12)
	const LAP := 11.0                       # 走一个来回几秒
	var spec: Dictionary                    # {at 窗的左上角, size, bar 窗棂什么颜色, sill 横档在第几行}
	var _x := 99.0
	var _face := 1

	func pace(t: float) -> void:
		var u := fposmod(t, LAP) / LAP
		var k := smoothstep(0.08, 0.40, u) - smoothstep(0.58, 0.92, u)
		var x := roundf(lerpf(-4.0, 4.0, k))
		var f := 1 if u < 0.49 else -1
		if x == _x and f == _face: return
		_x = x
		_face = f
		queue_redraw()

	func _draw() -> void:
		var w: float = spec.size[0]
		var c := Vector2(spec.at[0] + w / 2.0 + _x, spec.at[1] + spec.size[1])
		# 一行一行画：秃顶的圆头往前探着，背是驼的，睡袍拖到窗台底下
		var rows := [[-17, 1, 1], [-16, 2, 1], [-13, 1, 1], [-12, 3, 0], [-10, 3, -1], [-6, 4, -1], [-2, 4, -1]]
		for i in rows.size():
			var y0: int = rows[i][0]
			var y1: int = rows[i + 1][0] if i + 1 < rows.size() else 0
			var a := maxf(c.x - rows[i][1] + rows[i][2] * _face, spec.at[0])
			var b := minf(c.x + rows[i][1] + rows[i][2] * _face, spec.at[0] + w)
			if b > a: draw_rect(Rect2(a, c.y + y0, b - a, y1 - y0), INK)
		var bar := Color(str(spec.bar))
		draw_rect(Rect2(spec.at[0] + floorf(w / 2.0), spec.at[1] + spec.size[1] - 18, 1, 18), bar)
