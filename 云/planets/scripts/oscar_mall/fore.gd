extends Node2D
## 最前面的前景：比街走得快（speed，横竖一样），吊着的随风晃，盆叶被她带一下。只在她站的那层露出来，换层淡掉；真挡到她身上时自己变淡。
## 摆在哪：tools/oscar_look/fore.py 的 PLACE。图的上边、下边贴着屏幕外头，镜头跟着跳起来时把最外一行接长，不露边。
const PICS := "res://planets/art/oscar/mall/前_"
const CELL := 8.0
const STRIP := 5
const SPARE := 100.0
const FOOT := 203.0                         # 平时她的脚在屏幕第几行
var main: Node
var speed := 1.32
var kinds := {}                             # 名字 → {size, hang, sway, soft 会被她带一下的叶子, rows 哪几格是实的（细杆不写，不变淡）, tex}
var items: Array[Dictionary] = []           # {k, x, dx, level, y, a 露几成, at 图左上角, ph, push, vel}
var _level := 0.0
var _t := 0.0

func build(facts: Dictionary, m: Node) -> void:
	name = "前景"
	main = m
	speed = facts.front.speed
	kinds = facts.front.kinds
	for n: String in kinds: kinds[n]["tex"] = load(PICS + n + ".png")
	for q: Array in facts.front.place:
		items.append({"k": kinds[q[0]], "x": float(q[1]), "dx": float(q[2]), "level": float(q[3]), "y": float(q[4]), "a": -1.0, "at": Vector2.ZERO, "ph": fposmod(q[1] * 0.37, TAU), "push": 0.0, "vel": 0.0})
	_level = main.player.position.y

func sync(o: Vector2, t: float, dt: float) -> void:
	_t = t
	var p: CharacterBody2D = main.player
	if p.state != "air" or absf(p.position.y - _level) > 70.0: _level = p.position.y      # 原地跳一下不算换层
	var body := Rect2(p.position - Vector2(13, 60), Vector2(26, 46))       # 脚边那十几格不算：只埋住脚的东西不变淡
	var any := false
	for q in items:
		var w: float = q.k.size[0]
		q.at = Vector2(o.x + roundf(240.0 + q.dx - (o.x + 240.0 - q.x) * speed - w / 2.0), o.y + roundf(q.y - (q.level - FOOT) - (o.y - (q.level - FOOT)) * speed))      # 横竖同一个倍率；她站在这一层时，竖着正好在摆它的地方
		var here: bool = q.at.x < o.x + 484.0 and q.at.x + w > o.x - 4.0
		var want := 1.0 if absf(_level - q.level) <= 44.0 and main.gaze <= 0.02 else 0.0
		if want > 0.0 and here and _covers(q, body): want = 0.3
		q.a = want if q.a < 0.0 or not here else move_toward(q.a, want, dt / 0.28)
		if not here or q.a <= 0.0: continue
		any = true
		if q.k.sway: continue
		# 立着的叶子：她从跟前过，往她走的那边倒一下，弹回来
		if q.k.soft and absf(q.at.x + w / 2.0 - p.position.x) < w * 0.4 and absf(p.velocity.x) > 60.0: q.vel += signf(p.velocity.x) * 26.0 * dt
		q.vel += (-q.push * 60.0 - q.vel * 5.0) * dt
		q.push = clampf(q.push + q.vel * dt * 6.0, -4.0, 4.0)
	visible = any
	if any: queue_redraw()

func _covers(q: Dictionary, body: Rect2) -> bool:
	var r := Rect2(body.position - q.at, body.size)
	var rows: Array = q.k.rows
	for y in range(maxi(0, int(r.position.y / CELL)), mini(rows.size(), int(ceilf(r.end.y / CELL)))):
		var row: String = rows[y]
		for x in range(maxi(0, int(r.position.x / CELL)), mini(row.length(), int(ceilf(r.end.x / CELL)))): if row[x] == "#": return true
	return false

func _draw() -> void:
	for q in items:
		var w: float = q.k.size[0]
		var h: float = q.k.size[1]
		if q.a <= 0.0 or q.at.x > main.area.origin.x + 484.0 or q.at.x + w < main.area.origin.x - 4.0: continue
		var tint := Color(1, 1, 1, q.a)
		var tex: Texture2D = q.k.tex
		var lean := 0.0
		if q.k.sway: lean = sin(_t * 0.9 + q.ph) * 2.2 + sin(_t * 2.1 + q.ph * 2.0) * 0.8
		elif q.k.soft: lean = q.push
		if absf(lean) < 0.5: draw_texture(tex, q.at, tint)
		else:
			for y in range(0, int(h), STRIP):
				var k := y / h if q.k.hang else 1.0 - y / h
				var n := minf(STRIP, h - y)
				draw_texture_rect_region(tex, Rect2(q.at.x + roundf(lean * k * k), q.at.y + y, w, n), Rect2(0, y, w, n), tint)
		if q.k.hang: draw_texture_rect_region(tex, Rect2(q.at.x, q.at.y - SPARE, w, SPARE), Rect2(0, 0, w, 1), tint)
		else: draw_texture_rect_region(tex, Rect2(q.at.x, q.at.y + h, w, SPARE), Rect2(0, h - 1, w, 1), tint)
