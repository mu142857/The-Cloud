extends Node2D
## 折跃站里的一位：厅里站着的、栅门外等着的、一起坐电梯的都用它。原点是脚底正中（倒挂的是爪子）。
## 图是一格一格的，100 毫秒一拍。身子往下沉、往上提是抽掉或添上几行，气球的绳子是一段一段错开，都不缩放、不旋转。
const LIFT := preload("res://planets/scripts/oscar_terminal/lift.gd")
const BEAT := 0.1

signal arrived

var who := ""
var card: Dictionary
var tex: Texture2D
## 只在这一块里露出来，和自己的位置用同一套坐标。改了就得重画，不然站着不动的那位一直用旧的。
var clip := Rect2(-2000, -2000, 9000, 4000):
	set(to):
		if to != clip:
			clip = to
			queue_redraw()
var flip := false
var aboard := false:                   # 在不在车里，管的是身后有没有影子
	set(to):
		if to != aboard:
			aboard = to
			queue_redraw()
var drawn := []                        # 上一次画的时候，裁在哪、站在哪
var path: Array = []                   # 接下来往哪走：[x, 脚在哪一行, 到了以后算不算在车里]
var walked := 0.0
var spring: LIFT.Spring
var rope := LIFT.Spring.new(34, 2.6, 0.9)
var _t := 0.0
var _act := -1.0
var _v := 0.0
var _frame := 0
var _shape := 0
var _shade := Vector2.ZERO             # 影子落在身后的板墙上，往哪边错几格；零就是没有
var _wall := 0.0                       # 墙到第几行为止，影子不画到地上


## 站在轿厢里，灯在 lamp_x：影子往背光那边错。
func shade(lamp_x: float, wall_y: float) -> void:
	_shade = Vector2(5 if position.x > lamp_x else -5, 4)
	_wall = wall_y
	queue_redraw()


func _init() -> void:
	set_notify_local_transform(true)   # 裁剪是照站的地方算的，挪了也要重画


func _notification(what: int) -> void:
	if what == NOTIFICATION_LOCAL_TRANSFORM_CHANGED:
		queue_redraw()


## 画出来的是不是现在这样。检查用。
func fresh() -> bool:
	return not is_visible_in_tree() or drawn == [clip, position.round(), aboard]


func setup(name_: String, card_: Dictionary, tex_: Texture2D, seed_ := 0.0) -> void:
	who = name_
	card = card_
	tex = tex_
	_t = seed_
	spring = LIFT.Spring.new(float(card.get("k", 90.0)), 8, 0.66)


## 演一次小动作：石子掉下来、眼睛缩回去、冒一口气。没画的就不演。
func act() -> void:
	if card.has("actL"):
		_act = 0.0


func step(delta: float, push := 0.0) -> void:
	_t += delta
	if _act >= 0.0:
		_act += delta
	spring.step(push if aboard else 0.0, delta)
	rope.step(push * 0.5 if aboard else 0.0, delta)
	if not path.is_empty():
		_go(delta)
	var f := _pick()
	var s := _bend()
	if f != _frame or s != _shape:
		_frame = f
		_shape = s
		queue_redraw()


func _go(delta: float) -> void:
	var goal: Array = path[0]
	var gap := float(goal[0]) - position.x
	var last: bool = path.size() == 1 or path[1][0] == goal[0]
	var top := float(card.get("speed", 50.0))
	var want := 0.0
	if absf(gap) > 0.1:
		want = minf(top, sqrt(300.0 * absf(gap))) if last else top
		want *= signf(gap)
	_v = move_toward(_v, want, 200.0 * delta)
	var dx := _v * delta
	if absf(dx) > absf(gap):
		dx = gap
	var dy := clampf(float(goal[1]) - position.y, -26.0 * delta, 26.0 * delta)
	position += Vector2(dx, dy)
	walked += absf(dx) + absf(dy) * 0.8
	if absf(gap) > 2.0:
		flip = gap < 0.0
	if absf(position.x - float(goal[0])) < 0.6 and absf(position.y - float(goal[1])) < 0.1:
		position = Vector2(goal[0], goal[1])
		aboard = goal[2]
		path.pop_front()
		if path.is_empty() or path[0][0] == goal[0]:
			_v = 0.0
		if path.is_empty():
			walked = 0.0
			arrived.emit()
	queue_redraw()


static func _at(seq: Array, beat: int) -> int:
	for one: Array in seq:
		beat -= int(one[1])
		if beat < 0:
			return int(one[0])
	return -1


static func _beats(seq: Array) -> int:
	return seq.reduce(func(sum: int, one: Array) -> int: return sum + int(one[1]), 0)


func _pick() -> int:
	if card.has("seq"):
		return _at(card.seq, int(_t / BEAT) % _beats(card.seq))
	if not path.is_empty() and card.has("walk0"):
		var strip: Array = card["walk1" if flip else "walk0"]
		return int(strip[int(walked / (4.0 * float(card.step)) * strip.size()) % strip.size()])
	var side := "R" if flip else "L"
	if _act >= 0.0:
		var f := _at(card["act" + side], int(_act / BEAT))
		if f >= 0:
			return f
		_act = -1.0
	return _at(card["idle" + side], int(_t / BEAT) % _beats(card["idle" + side]))


func _bend() -> int:
	if card.get("rope", false):
		return roundi(clampf(rope.x * 0.9 + sin(_t * 1.7) * 1.2, -7.0, 7.0))
	return 0 if card.get("hang", false) else clampi(roundi(spring.x), -3, 3)


func _draw() -> void:
	drawn = [clip, position.round(), aboard]
	if tex == null:
		return
	if aboard and _shade != Vector2.ZERO:
		_figure(_shade, Color(0.03, 0.02, 0.01, 0.34), Rect2(-2000, -2000, 9000, 2000 + _wall))
	_figure(Vector2.ZERO, Color.WHITE, clip)


func _figure(off: Vector2, ink: Color, inside: Rect2) -> void:
	var w := int(card.w)
	var h := int(card.h)
	var cols := int(card.cols)
	var src := Vector2(_frame % cols * w, _frame / cols * h)
	var top := Vector2(card.ox, card.oy) + off
	if card.get("hop", false) and not path.is_empty():
		top.y -= roundf(absf(sin(walked / 13.0 * PI)) * 5.0)
	if card.get("rope", false):
		# 绳子拴在箱子上：箱子不动，身子整个挪，中间的绳子一段一段错开。
		_strip(src, top + Vector2(_shape, 0), 0, 62, ink, inside)
		var n := absi(_shape)
		var from := 62
		for i in n:
			var to_row := 62 + roundi(115.0 * (i + 1) / (n + 1))
			_strip(src, top + Vector2(_shape - signi(_shape) * i, 0), from, to_row, ink, inside)
			from = to_row
		_strip(src, top, from, h, ink, inside)
		return
	var foot := -int(card.oy)
	var tall := mini(66, foot)
	var n := absi(_shape)
	var below := h
	var shift := 0
	for i in n:                        # 从脚往上，隔一段抽掉（或添上）一行，上头的整块往下（往上）挪一格
		var row := foot - int(tall * (0.16 + 0.5 * (i + 0.5) / n))
		if _shape > 0:
			_strip(src, top + Vector2(0, shift), row + 1, below, ink, inside)
			below = row
			shift += 1
		else:
			_strip(src, top + Vector2(0, shift), row, below, ink, inside)
			below = row + 1
			shift -= 1
	_strip(src, top + Vector2(0, shift), 0, below, ink, inside)


## 画第 a 到 b 行，出了 inside 的不画。
func _strip(src: Vector2, at: Vector2, a: int, b: int, ink: Color, inside: Rect2) -> void:
	var to := Rect2(at + Vector2(0, a), Vector2(card.w, b - a))
	var seen := to.intersection(Rect2(inside.position - position.round(), inside.size))
	if seen.has_area():
		draw_texture_rect_region(tex, seen, Rect2(src + Vector2(0, a) + seen.position - to.position, seen.size), ink)
