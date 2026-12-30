extends "res://planets/scripts/oscar_hero.gd"
## 事务所里的主角。走路照旧是 Hero；坐下、说话、推椅子的时候身子换成 planets/art/hero/hero.png 里的一格（穿着袍子就是 robe 里的同一格），
## 触手、下摆、灯光还是 Hero 自己现算的，所以站起来坐下去都是同一个人。
const BIG := preload("res://planets/art/hero/hero.png")
## 坐着够灯绳那条触手的路：翻过桌角，从电话后头绕过去，再抬起来够绳头。屋子坐标。
const PATH := [Vector2(170, 201), Vector2(176, 187), Vector2(190, 182), Vector2(212, 183), Vector2(230, 186), Vector2(242, 185)]

## 一条触手要捏住、按住什么：坐着是灯绳，站着是桌上那张纸。INF = 没有。
var grip := Vector2.INF
var _held := Vector2.ZERO
var _grip_k := 0.0
var _slack := PackedVector2Array()    # 那条触手本来的样子，放开了就回到这儿
var _over := false                    # 正在画的是不是那一条：它要翻到桌面上头，不能在下摆那儿截掉


func _ready() -> void:
	big = BIG
	super()


## 被放到椅子上的时候，Hero 只搬位置不换脸的方向，这里补上：坐下就朝桌子，不留着进门时朝的那边。
func follow(at: Vector2, face: int, carry := false, tilt := 0.0, floor_y := NAN) -> void:
	super(at, face, carry, tilt, floor_y)
	if carry:
		facing = face
	else:                                # 站起来了，那条触手归走路管
		_slack = PackedVector2Array()
		_grip_k = 0.0


func _paint() -> void:
	super()
	# 坐着的时候触手垂在桌面底下，灯照不到那儿
	_leg_spr.modulate = Color(0.64, 0.60, 0.66) if carried and pose.x >= 0 else Color.WHITE


func step(delta: float) -> void:
	var arm: Leg = legs[5]
	if not _slack.is_empty():
		arm.nodes = _slack
	super(delta)
	if grip != Vector2.INF:
		_held = grip
	_grip_k = move_toward(_grip_k, 0.0 if grip == Vector2.INF else 1.0, delta / 0.15)
	_slack = PackedVector2Array()
	if _grip_k <= 0.0:
		return
	_slack = arm.nodes.duplicate()
	var from := _root(arm)
	var k := smoothstep(0.0, 1.0, _grip_k)
	for i in N:
		arm.nodes[i] = _slack[i].lerp(_reach(from, i / float(N - 1)), k)


## 够过去的那条走到几成时在哪儿。
func _reach(from: Vector2, u: float) -> Vector2:
	if not carried:
		return from.bezier_interpolate(from + Vector2(24.0 * facing, 16.0), _held + Vector2(-36.0 * facing, -22.0), _held, u)
	var way: Array = [from]
	way.append_array(PATH)
	way.append(_held)
	var last := way.size() - 1
	var i := mini(int(u * last), last - 1)
	return (way[i] as Vector2).cubic_interpolate(way[i + 1], way[maxi(i - 1, 0)], way[mini(i + 2, last)], u * last - i)


func _tube(l: Leg) -> void:
	_over = _grip_k > 0.0 and l == legs[5]
	super(l)
	_over = false


func _hem() -> int:
	return 0 if _over else super()


## 伸出去够东西的那条抻长了，越到尖越细。
func _rad(u: float) -> float:
	return lerpf(super(u), lerpf(3.3, 0.7, u), _grip_k) if _over else super(u)


## 台灯开没开。关着的时候身上只剩窗外那点冷光。
func lamp(on: bool) -> void:
	for l: Dictionary in _lamps:
		l.r = 150.0 if on else 1.0
