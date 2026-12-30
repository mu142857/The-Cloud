extends Node2D
## 商业城里的路人（外星人、动物，少数赶路的律师）、喷泉的水、扶梯会走的梯级。都只是背景，不挡路。
## 图是 tools/oscar_look/pack.py 出的：站着的一人八格（喘一口气、重心换边），朝向和受光画死在图里；来回走的一人十二格，
## 上下两份光（左边来、右边来），folk.gdshader 按最近的灯掺。步子跟着走的路程换格，脚不打滑。

const PICS := "res://planets/art/oscar/mall/"
const FOLK := preload("res://planets/art/oscar/mall/路人.png")
const WALKERS := preload("res://planets/art/oscar/mall/赶路.png")
const LIGHT := preload("res://planets/scripts/oscar_mall/folk.gdshader")
const BREATH := 0.27                        # 一秒喘几口，各人快慢差一点
var spec: Dictionary
var glow: Dictionary                        # 背后的天光落到哪儿、有几成：{cell 一格几像素, warm, rows 一格一个字}
var steps: Dictionary
var origin := Vector2.ZERO
var clock := 0.0
var _water: Sprite2D
var _fps := 12.0
var _treads: Treads

func build(facts: Dictionary, chen_z: int) -> void:
	name = "路人"
	spec = facts.people
	glow = facts.glow
	z_index = chen_z - 5
	var m := ShaderMaterial.new()           # 只管这个节点自己画的人，底下的水和梯级不跟着用
	m.shader = LIGHT
	m.set_shader_parameter("warm", Color(str(glow.warm)))
	material = m
	_water = Sprite2D.new()
	_water.texture = load(PICS + "水.png")
	_water.centered = false
	_water.hframes = int(facts.water.cells[0])
	_water.vframes = int(facts.water.cells[1])
	_water.position = Vector2(facts.water.at[0], facts.water.at[1])
	_water.z_index = -3                     # 比人还靠后
	_fps = facts.water.fps
	add_child(_water)
	_treads = Treads.new()
	_treads.spec = facts.steps
	_treads.z_index = 2
	add_child(_treads)

func sync(o: Vector2, t: float) -> void:
	origin = o
	clock = t
	_water.frame = int(t * _fps) % (_water.hframes * _water.vframes)
	_treads.sync(o, t)
	queue_redraw()

func bridge_y(x: float) -> float:
	var p: Array = spec.bridge
	for i in p.size() - 1:
		if x >= p[i][0] and x <= p[i + 1][0]: return lerpf(p[i][1], p[i + 1][1], (x - p[i][0]) / (p[i + 1][0] - p[i][0]))
	return p[0][1]

func _draw() -> void:
	var size := Vector2(spec.cell[0], spec.cell[1])
	var cols := int(spec.cols)
	for s: Array in spec.stand:             # [第几个人, x, 脚底, 朝哪边（画死在图里）, 是不是站在敞廊上]
		if not _seen(s[1], s[2]): continue
		var n := int(s[0]) * int(spec.idle) + int(fposmod(clock * BREATH * (1.0 + fposmod(s[1] * 0.13, 0.4)) + s[1] * 0.37, 1.0) * int(spec.idle))
		draw_texture_rect_region(FOLK, Rect2(Vector2(s[1] - size.x / 2.0, s[2] + 1.0 - size.y), size), Rect2(Vector2(n % cols, n / cols) * size, size), Color(0, 0, 1))
	size = Vector2(spec.walk_cell[0], spec.walk_cell[1])
	for m: Array in spec.movers:            # [走几像素换一格, 第几行, 从, 到, 脚底（-1 = 桥上）, 多快, 起点]
		var u := fposmod(m[6] * 2.0 + clock * m[5] / (m[3] - m[2]), 2.0)
		var x: float = m[2] + (m[3] - m[2]) * (u if u < 1.0 else 2.0 - u)
		var y: float = m[4] if m[4] >= 0 else roundf(bridge_y(x))
		if not _seen(x, y): continue
		var face := 1.0 if u < 1.0 else -1.0
		var side := _side(x, y)
		if face < 0.0: side = 1.0 - side
		draw_set_transform(Vector2(roundf(x), y + 1.0), 0.0, Vector2(face, 1.0))
		draw_texture_rect_region(WALKERS, Rect2(-size.x / 2.0, -size.y, size.x, size.y), Rect2(Vector2(posmod(int(floorf(x * face / m[0])), int(spec.walk)), m[1]) * size, size), Color(side, 1, 0.5 + warmth(glow, x, y) * face))
	draw_set_transform(Vector2.ZERO)

func _seen(x: float, y: float) -> bool:
	return x > origin.x - 50.0 and x < origin.x + 530.0 and y > origin.y - 4.0 and y < origin.y + 366.0

## 脚站在 (x, y) 的人，朝天光那条边有几成暖：正 = 光在右边，负 = 在左边。表是 tools/oscar_look/light.py 的 table() 出的
static func warmth(from: Dictionary, x: float, y: float) -> float:
	var rows: Array = from.rows
	var row: String = rows[clampi(int((y - 30.0) / from.cell), 0, rows.size() - 1)]
	var n := row.unicode_at(clampi(int(x / from.cell), 0, row.length() - 1))
	return (n - 48) / 10.0 if n < 58 else -(n - 96) / 10.0      # 0-5 在右，a-e 在左

## 光从哪边来：0 左，1 右，灯在头顶时是中间几档
func _side(x: float, y: float) -> float:
	var pull := 0.0
	var total := 0.0
	for lamp: Array in spec.lamps:
		if lamp[1] > y or lamp[1] < y - 150.0: continue
		var gap: float = lamp[0] - x
		var near := 1.0 / (1.0 + pow(gap / 90.0, 2.0))
		pull += near * gap / (absf(gap) + 24.0)
		total += near
	if total == 0.0: return 0.0
	return floorf(clampf(0.5 + pull / total * 1.6, 0.0, 1.0) * 4.0 + 0.5) * 0.25

## 扶梯：一级一级往上走，走到顶钻进地板。快慢和 mall.gd 带人走的一样
class Treads extends Node2D:
	const FACE := Color8(43, 52, 66)
	const LIP := Color8(125, 151, 165)
	const EDGE := Color8(26, 28, 42)
	var spec: Dictionary                    # {speed 一秒几级, list [[x0, y0, x1, y1, 只画到多高, …]]}
	var origin := Vector2.ZERO
	var clock := 0.0

	func sync(o: Vector2, t: float) -> void:
		origin = o
		clock = t
		var view := Rect2(o, Vector2(480, 270))
		visible = spec.list.any(func(q): return view.grow(12.0).intersects(Rect2(minf(q[0], q[2]), minf(q[1], q[3]), absf(q[2] - q[0]), absf(q[3] - q[1]))))
		if visible: queue_redraw()

	func _draw() -> void:
		for q: Array in spec.list:
			var n := int(absf(q[2] - q[0]) / 12.0)
			for i in n:
				var u := (i + fposmod(clock * spec.speed, 1.0)) / n
				var at := Vector2(lerpf(q[0], q[2], u), lerpf(q[1], q[3], u)).round()
				if at.y < q[4]: continue
				draw_rect(Rect2(at.x - 6, at.y - 5, 12, 8), FACE)
				draw_rect(Rect2(at.x - 6, at.y - 5, 12, 1), LIP)
				draw_rect(Rect2(at.x - 6, at.y - 4, 1, 7), EDGE)
