extends Node2D
## 凉沟的飞絮：一颗颗慢慢飘、慢慢落、翻身的时候一亮一暗。代替 11_飞絮 那张定图，图不用再载。
## 位置全是「第几秒」的函数，走远了不用管。画法和 air_life.gd 的 _seeds 一样，最多 48 颗，每 0.1 秒重画一次。
## 接法：lianggou.gd 的 _build_front 碰到 11_飞絮 就改建这个，z 照那一条（后一 + 3），放在沟坐标的原点上；show_at(eye) 每帧叫一次。

const AREA := Rect2(35, 931, 1645, 1027)      # 原来那张图管的一片（沟坐标）
const BOX := Vector2(560, 340)                # 镜头外头再多一圈，飘出去从另一边回来
const NUM := 48
var eye := Vector2.ZERO
var _t := 0.0
var _beat := 0.0

static func _h(n: float) -> float:
	var v := sin(n * 12.9898) * 43758.5453
	return v - floorf(v)

func show_at(to: Vector2, dt: float) -> void:
	_t += dt
	_beat += dt
	visible = Rect2(to, Vector2(480, 270)).intersects(AREA)
	if not visible or (_beat < 0.1 and to == eye): return
	if _beat >= 0.1: _beat = 0.0
	eye = to
	queue_redraw()

func _draw() -> void:
	var t := floorf(_t * 10.0) / 10.0
	for i in NUM:
		var far := 0.80 + 0.12 * _h(i + 3.0)                                      # 远的走得慢
		var gust := 9.0 * sin(t * 0.31 + i * 0.13) + 5.0 * sin(t * 0.83 + i)       # 一阵一阵的风，挨着的一起动
		var x := fposmod(_h(i + 20.0) * BOX.x + t * lerpf(3.0, 8.0, _h(i)) + gust - eye.x * far, BOX.x) - 40.0
		var y := fposmod(_h(i + 31.0) * BOX.y + t * lerpf(1.2, 3.4, _h(i + 7.0)) + 4.0 * sin(t * 0.9 + i * 2.0) - eye.y * far, BOX.y) - 35.0
		var p := (eye + Vector2(x, y)).floor()
		if not AREA.has_point(p): continue
		var turn := sin(t * lerpf(0.9, 2.1, _h(i + 11.0)) + i)                     # 翻身：侧过来只剩一点
		var c := Color8(246, 240, 202) if turn > -0.35 else Color8(222, 219, 158)
		draw_rect(Rect2(p, Vector2(2 if turn > 0.55 and i % 3 == 0 else 1, 1)), c)
