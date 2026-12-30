extends RefCounted
## 折跃站的电梯：在哪、多快、晃多少、现在去得了几层。只算数，不画。
## 时间和 tools/oscar_terminal 的离线预览是同一套：楼层、速度都读 data/oscar_terminal.json，那份是同一个脚本导出来的，
## 里头还带着离线算好的位置，terminal.gd 的 --lift_check 拿它对。
const DATA := "res://planets/data/oscar_terminal.json"
const STEP := 1.0 / 60.0
## 手里有没有回程票。票怎么来还没定，先看这一个标记：get_tree().set_meta(&"oscar_return_ticket", true)
const TICKET := &"oscar_return_ticket"

static var _data := {}


## 跟着惯性动的东西：k 硬不硬，c 收得快不快，g 吃多少劲。
class Spring:
	var x := 0.0
	var v := 0.0
	var k: float
	var c: float
	var g: float

	func _init(hard: float, damp: float, gain: float) -> void:
		k = hard
		c = damp
		g = gain

	func step(push: float, delta: float) -> void:
		var n := maxi(1, ceili(delta / 0.0125))
		var h := delta / n
		for i in n:
			v += (push * g - k * x - c * v) * h
			x += v * h


## 从一层到另一层的一趟。
class Trip:
	var from: int
	var to: int
	var time: float
	var t := 0.0
	var _y0: float
	var _y1: float
	var _rise: float
	var _top: float
	var _at := PackedFloat32Array()

	func _init(a: int, b: int, y0: float, y1: float, long: float, ease_: float) -> void:
		from = a
		to = b
		_y0 = y0
		_y1 = y1
		time = long
		_rise = minf(ease_, time * 0.42)
		var n := roundi(time / STEP)
		var sum := 0.0
		_at.append(0.0)
		for i in n:
			sum += _pace((i + 0.5) * STEP)
			_at.append(sum)
		_top = (_y1 - _y0) / (sum * STEP)

	func _pace(at: float) -> float:
		return smoothstep(0.0, 1.0, at / _rise) * smoothstep(0.0, 1.0, (time - at) / _rise)

	## 开出去 at 秒以后在哪。
	func y(at: float) -> float:
		var i := clampf(at / STEP, 0.0, _at.size() - 1.0)
		var a := int(i)
		return _y0 + (_y1 - _y0) * lerpf(_at[a], _at[mini(a + 1, _at.size() - 1)], i - a) / _at[-1]

	func speed(at: float) -> float:
		return _top * _pace(at) if at > 0.0 and at < time else 0.0


var floor_at := 1
var y := 0.0
var speed := 0.0
var push := 0.0                        # 这一刻往下压的劲，起步往上是正的
var open := 0.0                        # 折门开了几成
var to := 0
var trip: Trip
var body := Spring.new(88, 8, 0.66)    # 主角
var lamp := Spring.new(120, 5, 0.5)
var swing := Spring.new(60, 2.2, 0.35)
var bob := Spring.new(170, 9, 1)


static func data() -> Dictionary:
	if _data.is_empty():
		_data = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	return _data


static func level_y(f: int) -> float:
	return float(data().floors[str(f)].y)


static func seconds(a: int, b: int) -> float:
	var r: Dictionary = data().ride
	return minf(float(r.longest), absf(level_y(a) - level_y(b)) / float(r.cruise) + float(r.ease))


static func plan(a: int, b: int) -> Trip:
	return Trip.new(a, b, level_y(a), level_y(b), seconds(a, b), float(data().ride.ease))


static func can(f: int, ticket: bool) -> bool:
	return ticket or f in data().ride.always.map(func(n: float) -> int: return int(n))


func put(f: int) -> void:
	floor_at = f
	y = level_y(f)


func start(f: int) -> void:
	to = f
	trip = plan(floor_at, f)


## 走一小步。车里的人和东西都吃同一份劲；在厅里看着车来的时候 riding 是 false。
func step(delta: float, riding: bool) -> void:
	var was := speed
	if trip != null:
		trip.t += delta
		y = trip.y(trip.t)
		speed = trip.speed(trip.t)
		if trip.t >= trip.time:
			var up := trip.to > trip.from
			put(trip.to)
			trip = null
			to = 0
			speed = 0.0
			bob.v = 34.0 if up else -34.0
	push = -(speed - was) / delta if delta > 0.0 and riding else 0.0
	body.step(push, delta)
	lamp.step(-push, delta)
	swing.step(push * 0.6, delta)
	bob.step(0.0, delta)


## 正经过第几层，带小数，指针用。
func level() -> float:
	for f in range(1, 6):
		var low := level_y(f)
		var high := level_y(f + 1)
		if y <= low and y >= high:
			return f + (low - y) / (low - high)
	return 1.0 if y > level_y(1) else 6.0


func passing() -> int:
	var best := 1
	for f in range(2, 7):
		if absf(level_y(f) - y) < absf(level_y(best) - y):
			best = f
	return best


## 画面上轿厢在井里哪一格，带着停稳时那一下轻颤。
func shown() -> float:
	return y - bob.x
