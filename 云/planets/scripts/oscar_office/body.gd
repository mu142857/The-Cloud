extends Hero
## 事务所里的主角。走路照旧是 Hero；坐下、说话、推椅子的时候身子换成 planets/art/hero/hero.png 里的一格，
## 触手、下摆、灯光还是 Hero 自己现算的，所以站起来坐下去都是同一个人。
const BIG := preload("res://planets/art/hero/hero.png")
const CELL := Vector2i(80, 76)

## 用 hero.png 的第几行第几格；x = -1 就是平时站着走路的样子。
var pose := Vector2i(-1, -1)
## 坐着的时候要捏住什么（灯绳）：一条触手从下摆底下伸出来，翻过桌沿去够。INF = 没有。
var grip := Vector2.INF
var _held := Vector2.ZERO
var _grip_k := 0.0
var _slack := PackedVector2Array()    # 那条触手本来松松垂着的样子，放开了就回到这儿
var _over := false                    # 正在画的是不是那一条：它要翻到桌面上头，不能在下摆那儿截掉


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
	var big := pose.x >= 0
	var sheet: Texture2D = BIG if big else SHEET
	if _spr.texture != sheet:
		_spr.texture = sheet
	# 下摆的着色器按整张图的行数认腰带和下摆，换了格子要跟着挪。这张图每格上头多四行。
	var top := pose.x * CELL.y + 4 if big else 0
	_coat.set_shader_parameter("belt", top + 41.0)
	_coat.set_shader_parameter("hem", top + 54.0)
	# 坐着的时候触手垂在桌面底下，灯照不到那儿
	_leg_spr.modulate = Color(0.64, 0.60, 0.66) if carried and big else Color.WHITE
	if big:
		_spr.region_rect = Rect2(pose.y * CELL.x, pose.x * CELL.y, CELL.x, CELL.y)
		_spr.position.y -= 4.0


func _limp(delta: float) -> void:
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
		var on := from.bezier_interpolate(from + Vector2(24.0 * facing, 16.0), _held + Vector2(-36.0 * facing, -22.0), _held, i / float(N - 1))
		arm.nodes[i] = _slack[i].lerp(on, k)


func _tube(l: Leg) -> void:
	_over = carried and _grip_k > 0.0 and l == legs[5]
	super(l)
	_over = false


func _hem() -> int:
	return 0 if _over else super()


## 台灯开没开。关着的时候身上只剩窗外那点冷光。
func lamp(on: bool) -> void:
	for l: Dictionary in _lamps:
		l.r = 150.0 if on else 1.0
