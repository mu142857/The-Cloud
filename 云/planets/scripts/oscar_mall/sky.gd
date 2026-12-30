extends Node2D
## 商业城的远景：天、远、中、后四张，各走各的速度；金楼单独一张，离中线近时跟着街走，越远越慢，最后停在画面边上当灯塔。
## 公式和 tools/oscar_look/stage.py 的 tower_x、tower_sink、far_y 是同一套，改一处要改两处。

const PICS := "res://planets/art/oscar/mall/"
const DEPTH := {"天": -60, "远": -50, "中": -40, "塔": -30, "后": -20}
var _flats: Array = []                      # [精灵, 速度]
var _tower: Sprite2D
var _mid := 2400.0
var _at := Vector2.ZERO
var _dim := Color.WHITE
var _room: Room

func build(facts: Dictionary) -> void:
	name = "远景"
	for n: String in facts.far:
		_flats.append([_put(n), Vector2(facts.far[n][0], facts.far[n][1])])
	_tower = _put("塔")
	_mid = facts.tower.mid
	_at = Vector2(facts.tower.at[0], facts.tower.at[1])
	_dim = Color(facts.tower.far[0], facts.tower.far[1], facts.tower.far[2])
	_room = Room.new()
	_room.spec = facts.tower.room
	_tower.add_child(_room)

func _put(n: String) -> Sprite2D:
	var s := Sprite2D.new()
	s.name = n
	s.texture = load(PICS + n + ".png")
	s.centered = false
	s.z_index = DEPTH[n]
	add_child(s)
	return s

## 近处和街一起走（喷泉和楼对得齐），离远了越走越慢，停在画面边上当灯塔
static func tower_x(d: float) -> float:
	var a := absf(d)
	return roundf(signf(d) * (a if a < 150.0 else 150.0 + 62.0 * tanh((a - 150.0) / 62.0) + (a - 150.0) * 0.015))

## 走近以前整栋沉着，冠顶停在画面上沿；上了高台再一节一节升上去，露出底座
static func tower_sink(d: float, y: float) -> float:
	return roundf(maxf(0.0, y - 294.0) * maxf(smoothstep(70.0, 380.0, absf(d)), smoothstep(830.0, 940.0, y)))

## 下到街底下，远处的城和天几乎不动：楼缝里总看得见楼顶上那片光
static func far_y(y: float) -> float:
	if y > 987.0: return 987.0 + (y - 987.0) * 0.22
	return 987.0 - (987.0 - y) * 0.4 if y > 787.0 else y + 120.0

func sync(o: Vector2, t: float) -> void:
	var slow := Vector2(o.x, far_y(o.y))
	for q: Array in _flats: q[0].position = o - (slow * q[1]).round()
	var d := _mid - (o.x + 240.0)
	_tower.position = Vector2(o.x + 240.0 + tower_x(d) - _at.x, _at.y + tower_sink(d, o.y))
	_tower.modulate = Color.WHITE.lerp(_dim, roundf(clampf((absf(d) - 260.0) / 700.0, 0.0, 1.0) * 6.0) / 6.0)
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
