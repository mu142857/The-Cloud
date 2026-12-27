extends Node2D
## 凉沟的飞絮：一颗颗慢慢飘、慢慢落，翻身的时候一亮一暗，一阵风从左到右扫过去，挨着的一起动。代替原来那张画死的飞絮图。
## 位置全是「第几秒」的函数，走远了不用管；每 0.1 秒、或者镜头动了才重画一次。
## lianggou.gd 建它，放在沟坐标的原点上，每帧叫 show_at。数是 sand_lg.json 的 gou.fluff：area = 沟坐标里哪一片才有，edge = 靠近边上多少像素里慢慢淡掉。

const WIND := preload("res://planets/scripts/wind.gd")
const BOX := Vector2(560, 340)       # 镜头外头再多一圈，飘出去从另一边回来
const NUM := 48                      # 一屏看得见三十来颗，和原来那张一样密
var area := Rect2()
var edge := 60.0
var eye := Vector2.ZERO
var _t := 0.0
var _beat := -1
var _gone := PackedFloat32Array()    # 每颗被一阵阵风多吹出去多少像素
var _x := PackedFloat32Array()       # 每颗上一格在哪（沟坐标），风按它问

func build(q: Dictionary) -> void:
	var a: Array = q.area
	area = Rect2(float(a[0]), float(a[1]), float(a[2]), float(a[3]))
	edge = float(q.edge)

## 镜头左上角在 to（沟坐标），露几成
func show_at(to: Vector2, dt: float, much: float) -> void:
	_t += dt
	visible = much > 0.0 and Rect2(to, Vector2(480, 270)).intersects(area)
	if not visible: return
	modulate.a = much
	var beat := int(_t * 10.0)
	if beat == _beat and to == eye: return
	if _gone.is_empty():
		_gone.resize(NUM)
		_x.resize(NUM)
	var passed := clampf((beat - _beat) * 0.1, 0.0, 0.5)
	if passed > 0.0: for i in NUM: _gone[i] += WIND.gust(WIND.now, global_position.x + _x[i]) * WIND.still * WIND.fluff * passed
	_beat = beat
	eye = to
	queue_redraw()

static func _h(n: float) -> float:
	var v := sin(n * 12.9898) * 43758.5453
	return v - floorf(v)

func _draw() -> void:
	var t := _beat / 10.0
	for i in NUM:
		var far := 0.80 + 0.12 * _h(i + 3.0)                                       # 远的走得慢
		var from := _h(i + 20.0)
		var x := fposmod(from * BOX.x + t * lerpf(3.0, 8.0, _h(i + 0.0)) + _gone[i] - eye.x * far, BOX.x) - 40.0
		var y := fposmod(_h(i + 31.0) * BOX.y + t * lerpf(1.2, 3.4, _h(i + 7.0)) + 4.0 * sin(t * 0.9 + i * 2.0) - eye.y * far, BOX.y) - 35.0
		var p := (eye + Vector2(x, y)).floor()
		_x[i] = p.x
		var near := minf(minf(p.x - area.position.x, area.end.x - p.x), minf(p.y - area.position.y, area.end.y - p.y))
		if near <= 0.0: continue
		var turn := sin(t * lerpf(0.9, 2.1, _h(i + 11.0)) + i)                      # 翻身：侧过来只剩一点
		var c := Color8(246, 240, 202) if turn > -0.35 else Color8(222, 219, 158)
		c.a = minf(near / edge, 1.0)
		draw_rect(Rect2(p, Vector2(2.0 if turn > 0.55 and i % 3 == 0 else 1.0, 1.0)), c)
