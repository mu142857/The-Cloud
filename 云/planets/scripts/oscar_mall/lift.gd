extends Node2D
## 一座电梯。轿厢平时停在最后去过的那层；主角走近，它自己过来，到了才上得去。人在里面按 ↑ ↓（player.gd 的梯子，kind = lift），轿厢跟着人走。
## 写了 lock 的那座：上头的闸门拉开以前轿厢锁在顶上，底下的闸也关着。闸门上面那扇归 opens.gd 画，下面这扇这里画。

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
var _gate: Sprite2D
var _open := 0.0

func build(spec: Dictionary, m: Node) -> void:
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
	if lock != "":
		_gate = Sprite2D.new()
		_gate.texture = load(PICS + "闸门.png")
		_gate.hframes = 6
		_gate.centered = false
		_gate.position = Vector2(-23, stops[-1] - 74.0)
		_gate.z_index = 7
		add_child(_gate)
	_place()

## 人站在 p，能不能上去
func ready_for(p: Vector2) -> bool:
	return absf(p.x - position.x) < 12.0 and (riding or not moving and absf(p.y - y) < 5.0)

func _physics_process(dt: float) -> void:
	var p: CharacterBody2D = main.player
	var unlocked: bool = lock == "" or main.flag(lock)
	if _gate:
		_open = move_toward(_open, 1.0 if unlocked else 0.0, dt / 0.66)
		_gate.frame = roundi(_open * 5.0)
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
	for x: int in [-3, 3]: draw_rect(Rect2(x, top, 1, maxf(_cab.position.y - top, 0.0)), Color8(58, 62, 58))
	draw_rect(Rect2(14, top, 1, maxf(_weight.position.y - top, 0.0)), Color8(44, 48, 45))
