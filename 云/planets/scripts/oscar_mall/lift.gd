extends Node2D
## 一座电梯。轿厢平时停在最后去过的那层；主角走近，它自己过来，到了才上得去。人在里面按 ↑ ↓（player.gd 的梯子，kind = lift），轿厢跟着人走。
## 每层一道折叠闸，轿厢停稳了才拉开；门头上的指针跟着轿厢走，停下来晃一晃。
## 写了 lock 的那座：上头的闸门拉开以前轿厢锁在顶上。那座上面那扇闸归 opens.gd 画，其余的这里画。

const PIX := preload("res://planets/scripts/pixel_draw.gd")
const PICS := "res://planets/art/oscar/mall/"
const FAST := 230.0
const PULL := 420.0
const CALL := 96.0                          # 走到多近叫它
const FLOOR_ROW := 76.0                     # 图里第几行是轿厢的地板
var stops: Array = []
var lock := ""
var main: Node
var y := 0.0
var speed := 0.0
var riding := false
var moving := false
var _to := 0.0
var _cab := Sprite2D.new()
var _front := Sprite2D.new()
var _weight := Sprite2D.new()
var _gates: Array = []                      # [精灵, 哪一层, 开了几成]
var _hand: Hand

func build(spec: Dictionary, m: Node, dials: Array) -> void:
	main = m
	name = "电梯_%d" % int(spec.x)
	position = Vector2(spec.x, 0)
	stops = spec.stops
	lock = str(spec.lock)
	y = stops[0] if lock != "" else stops[-1]
	_to = y
	var z: int = main.area.chen_z
	z_index = z - 8                         # 缆绳
	for q: Array in [[_weight, "配重", 0], [_cab, "轿厢", 6], [_front, "轿厢_前", 11]]:
		q[0].texture = load(PICS + str(q[1]) + ".png")
		q[0].centered = false
		q[0].z_index = q[2]
		add_child(q[0])
	for s: float in stops:
		if lock != "" and s == stops[0]: continue
		var g := Sprite2D.new()
		g.texture = load(PICS + "闸门.png")
		g.hframes = 6
		g.centered = false
		g.position = Vector2(-23, s - 74.0)
		g.z_index = 7
		add_child(g)
		_gates.append([g, s, 0.0])
	_hand = Hand.new()
	_hand.z_index = 23                      # 压着门头（near 那层），在湿地倒影底下
	for q: Array in dials: if absf(q[0] - spec.x) < 2.0: _hand.at.append(Vector2(0, q[1]))
	add_child(_hand)
	_place()

## 人站在 p，能不能上去
func ready_for(p: Vector2) -> bool:
	return absf(p.x - position.x) < 12.0 and (riding or not moving and absf(p.y - y) < 5.0)

func _physics_process(dt: float) -> void:
	var p: CharacterBody2D = main.player
	var unlocked: bool = lock == "" or main.flag(lock)
	for g: Array in _gates:
		g[2] = move_toward(g[2], 1.0 if unlocked and not moving and absf(y - g[1]) < 5.0 else 0.0, dt / 0.55)
		g[0].frame = roundi(smoothstep(0.0, 1.0, g[2]) * 5.0)
	riding = p.state == "climb" and p.ladder.get("kind", "") == "lift" and absf(p.position.x - position.x) < 12.0
	var was := y
	if riding:
		y = p.position.y
		_to = y
		speed = 0.0
	elif unlocked:
		if p.state == "ground" and absf(p.position.x - position.x) < CALL:
			for s: float in stops: if absf(p.position.y - s) < 5.0: _to = s
		elif not moving:                    # 半路跳下去了：自己去最近的那层
			_to = stops.reduce(func(a, b): return a if absf(a - y) < absf(b - y) else b)
		var gap := _to - y
		if absf(gap) < 0.6 and absf(speed) < 30.0:
			y = _to
			speed = 0.0
		else:
			speed = move_toward(speed, signf(gap) * minf(FAST, sqrt(2.0 * PULL * absf(gap)) + 6.0), PULL * 1.6 * dt)
			y += clampf(speed * dt, -absf(gap), absf(gap))
	moving = absf(y - was) > 0.01
	_hand.turn((float(stops[-1]) - y) / (float(stops[-1]) - float(stops[0])), dt)
	_place()

func _place() -> void:
	var at := roundf(y) - FLOOR_ROW
	if _cab.position.y == at and _cab.position.x != 0.0: return
	_cab.position = Vector2(-20, at)
	_front.position = Vector2(-20, at)
	# 轿厢上去多少，配重下来多少
	_weight.position = Vector2(11, roundf(stops[0] - 60.0 + (float(stops[-1]) - y) * 0.94))
	queue_redraw()

func _draw() -> void:
	var top: float = stops[0] - 88.0
	for x: int in [-3, 3]: draw_rect(Rect2(x, top, 1, maxf(_cab.position.y - top, 0.0)), Color8(120, 74, 56))
	draw_rect(Rect2(14, top, 1, maxf(_weight.position.y - top, 0.0)), Color8(84, 54, 48))

## 门头上那根指针：底层指左，顶层指右。有点分量，停下来会过头再回来
class Hand extends Node2D:
	const INK := Color8(78, 22, 36)
	const REACH := 15.0
	var at: Array[Vector2] = []
	var _u := -1.0
	var _v := 0.0
	var _shown := -1

	func turn(want: float, dt: float) -> void:
		if _u < 0.0: _u = want
		_v += ((want - _u) * 90.0 - _v * 7.0) * minf(dt, 0.03)
		_u += _v * minf(dt, 0.03)
		var step := roundi(_u * 48.0)
		if step == _shown: return
		_shown = step
		queue_redraw()

	func _draw() -> void:
		var a := PI * lerpf(0.9, 0.1, _shown / 48.0)
		for p in at: PIX.line(self, p, p + Vector2(cos(a), -sin(a)) * REACH, 2, INK)
