extends Node2D
## 折跃站的一层厅。图和尺寸全从 data/oscar_terminal.json 来，那份和 art/oscar/terminal/ 是 tools/oscar_terminal/export.py 一起出的。
## 前后：天、远楼 → 里屋 → 井壁和轿厢 → 主角正走进电梯 → 折门 → 墙 → 掉着的 → 行李山 → 旅客 → 主角 → 楼面的影子 → 前景。
## 每层一个固定的倍率：天 0.05，远楼 0.15，里屋 0.40，墙和人 1.00，前景 1.25。
const LIFT := preload("res://planets/scripts/oscar_terminal/lift.gd")
const RIDER := preload("res://planets/scripts/oscar_terminal/rider.gd")
const ART := "res://planets/art/oscar/terminal/"
const SHOP := preload("res://planets/scripts/oscar_hall.gd")
const FL := 238.0
const G0 := 158.0
const GT := 68.0
const GW := 164.0
enum Z { SKY = -20, FAR, ROOM, BEHIND, SHAFT, INDOOR, GATE, WALL, DROP, HEAP, GLASS, GLOW, FOLK, SHADE, HERO = 0, FLOOR = 5, FRONT = 8 }

static var _art := {}

var info: Dictionary
var floor_at := 0
var lob := 0.0
var wide := 480.0
var people: Array[RIDER] = []
var waiting: RIDER                     # 电梯口等着的那位
var lift: LIFT
var walker: Node2D                     # 主角，影子跟着他
var walker_in := false                 # 主角已经走进门洞里
var clock := 0.0
var _stage := Node2D.new()
var _planes: Array = []                # [图, 倍率, 从镜头左边算起的位置]
var _rooms: Array = []
var _shaft := Node2D.new()
var _gate := Node2D.new()
var _glow := Node2D.new()
var _feet := Node2D.new()
var _floor := ColorRect.new()
var _drops := Node2D.new()
var _heap: Sprite2D
var _falling: Array = []               # 接收机里掉着的：[图, x, 底在哪一行, 多快]
var _next := 1.0
var _heave := 0.0
var _heave_v := 0.0


static func art(name_: String) -> Texture2D:
	if not _art.has(name_):
		_art[name_] = SHOP.art(ART + name_ + ".png")
	return _art[name_]


func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	add_child(_stage)
	for one: Array in [[_shaft, Z.SHAFT, _draw_shaft], [_gate, Z.GATE, _draw_gate], [_glow, Z.GLOW, _draw_glow], [_feet, Z.SHADE, _draw_feet], [_drops, Z.DROP, _draw_drops]]:
		one[0].z_index = one[1]
		one[0].draw.connect(one[2])
		add_child(one[0])
	_floor.z_index = Z.FLOOR
	_floor.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_floor.size = Vector2(480, 29)
	var skin := ShaderMaterial.new()
	skin.shader = preload("res://planets/scripts/oscar_terminal/floor.gdshader")
	_floor.material = skin
	add_child(_floor)


func _plane(name_: String, z: int, at := Vector2.ZERO) -> Sprite2D:
	var s := Sprite2D.new()
	s.centered = false
	s.texture = art("%d/%s" % [floor_at, name_])
	s.position = at
	s.z_index = z
	_stage.add_child(s)
	return s


func build(f: int, gone := false) -> void:
	floor_at = f
	info = LIFT.data().floors[str(f)]
	lob = float(info.lob)
	wide = float(info.w)
	for one in _stage.get_children():
		one.queue_free()
	_planes.clear()
	_rooms.clear()
	people.clear()
	_falling.clear()
	waiting = null
	_heap = null
	var rate: Dictionary = LIFT.data().rate
	if info.get("sky", false):
		_planes.append([_plane("sky", Z.SKY), float(rate.sky)])
		_planes.append([_plane("far", Z.FAR), float(rate.far)])
	for i in info.rooms.size():
		var room := _plane("room%d" % i, Z.ROOM)
		room.region_enabled = true
		_rooms.append([room, info.rooms[i], float(rate.room)])
	if info.get("behind", false):
		_plane("behind", Z.BEHIND)
	_plane("wall", Z.WALL)
	if info.get("heap", false):
		_heap = _plane("heap", Z.HEAP)
	if info.get("gl", false):
		_plane("gl", Z.GLASS)
	_planes.append([_plane("front", Z.FRONT), float(rate.front)])
	for i in info.people.size():
		people.append(_person(info.people[i]))
	if info.has("wait") and not gone:
		waiting = _person(info.wait)
	for one: Node2D in [_shaft, _gate, _glow, _feet, _drops]:
		one.queue_redraw()


func _person(card: Dictionary) -> RIDER:
	var one := RIDER.new()
	one.position = Vector2(card.x, card.y)
	one.z_index = Z.FOLK
	one.setup(card.who, card, art(str(card.tex).trim_suffix(".png")))
	_stage.add_child(one)
	return one


## 主角身上的光：厅里的底子暗绿，灯是黄的，机器和拱门是青的。
func light() -> Dictionary:
	return {"amb": "#8fae9c", "amb_amt": 0.24, "key": "#ece6c8", "key_amt": 0.2, "lamp": "#ffcd82", "lamps": info.lamps + [[lob + 240, 150, 70, "#ffcd82"]]}


func follow(left: float) -> void:
	var mid := (wide - 480.0) / 2.0
	for one: Array in _planes:
		var s: Sprite2D = one[0]
		if s.z_index == Z.FRONT:
			s.position.x = left - roundf(left * one[1]) - float(info.pf)
		else:
			s.position.x = left + 240 - int(s.texture.get_width()) / 2 - roundf((left - mid) * one[1])
	for one: Array in _rooms:
		var s: Sprite2D = one[0]
		var r: Array = one[1]
		var a := maxf(0.0, r[2] - r[4] - left)
		var b := minf(480.0, r[2] + r[4] - left)
		s.visible = b > a
		if s.visible:
			var x: float = 240.0 - int(r[0]) / 2 - roundf((left - r[2] + 240.0) * one[2])
			s.region_rect = Rect2(a - x, 0, b - a, r[1])
			s.position = Vector2(left + a, r[3])
	_floor.position = Vector2(left, FL + 3)


func step(delta: float) -> void:
	clock += delta
	for one in people:
		one.step(delta)
	if waiting != null:
		waiting.step(delta)
	if _heap != null:
		_drop(delta)
	for one: Node2D in [_shaft, _gate, _glow, _feet]:
		one.queue_redraw()


# ---------------------------------------------------------------- 接收机
## 隔一会儿掉下来一位或者一件，落进行李山后头，山跟着沉一下。
func _drop(delta: float) -> void:
	_next -= delta
	var mouth: Array = LIFT.data().drops.mouth
	if _next <= 0.0:
		_next = randf_range(1.3, 3.2)
		var i := randi() % 7
		var tex := art("2/drop%d" % i)
		_falling.append([tex, roundf(mouth[0] + randf_range(-46, 46) - tex.get_width() / 2.0), float(mouth[1]), 60.0])
	for one: Array in _falling:
		one[3] += 520.0 * delta
		one[2] += one[3] * delta
	for one: Array in _falling.filter(func(q: Array) -> bool: return q[2] - q[0].get_height() > 206.0):
		_falling.erase(one)
		thump(one[0].get_height() * 0.5)
	_heave_v += (-_heave * 260.0 - _heave_v * 13.0) * delta
	_heave += _heave_v * delta
	_heap.position.y = clampf(roundf(_heave), 0.0, 3.0)
	_heap.region_enabled = _heap.position.y > 0.0
	_heap.region_rect = Rect2(0, 0, wide, FL - _heap.position.y)
	_drops.queue_redraw()


func thump(weight: float) -> void:
	_heave_v += weight


func _draw_drops() -> void:
	var top := float(LIFT.data().drops.mouth[1])
	for one: Array in _falling:
		var tex: Texture2D = one[0]
		var to := Rect2(one[1], roundf(one[2]) - tex.get_height(), tex.get_width(), tex.get_height())
		var seen := to.intersection(Rect2(-100, top, 3000, FL - 2 - top))
		if seen.has_area():
			_drops.draw_texture_rect_region(tex, seen, Rect2(seen.position - to.position, seen.size))


# ---------------------------------------------------------------- 电梯口
func near() -> float:
	return maxf(0.0, 1.0 - absf(lift.shown() - LIFT.level_y(floor_at)) / 150.0)


func _draw_shaft() -> void:
	var x := lob + G0
	_shaft.draw_rect(Rect2(x, 0, GW, FL), Color8(6, 9, 8))
	var k := (0.7 + 0.5 * near()) / 1.2
	_shaft.draw_texture_rect_region(art("cab/shaft"), Rect2(x, 0, GW, FL), Rect2(0, 140, GW, FL), Color(k, k, k))
	var top := roundf(232.0 + lift.shown() - LIFT.level_y(floor_at)) - 200.0
	if top < FL and top > -230.0:
		var cab := art("cab/inside")
		_shaft.draw_texture_rect_region(cab, Rect2(x, top, GW, minf(230.0, FL - top)), Rect2(0, 0, GW, minf(230.0, FL - top)))
	if top > 0.0:                      # 吊索：顶梁上那一行接着往上画
		_shaft.draw_texture_rect_region(art("cab/inside"), Rect2(x, 0, GW, minf(top, FL)), Rect2(0, 0, GW, 1))
	if floor_at > 2:
		tube(_shaft, x + GW - 35, LIFT.level_y(floor_at), clock, true, "")


## 旁边那根接收管，掉着的人从里头过去。
static func tube(on: Node2D, x: float, y: float, t: float, flip: bool, aboard: String) -> void:
	var r: Dictionary = LIFT.data().ride
	var top := roundf(FL + float(r.top) - y)
	var tail := "_flip" if flip else ""
	on.draw_texture(art("cab/pipe_back" + tail), Vector2(x, top))
	var things := ["trio", "bag", "angler"]
	for i in things.size():
		if things[i] in aboard:        # 车里已经坐着的那位，不会同时在管子里掉
			continue
		var tex := art("cab/fall_" + things[i])
		var at := roundf(FL + fposmod(t * float(r.fall) + i * 470.0, 1400.0) + float(r.top) - 60.0 - y)
		var end := roundf(FL + float(r.pipe[1]) - y)
		var tall := minf(tex.get_height(), end - at)
		if tall > 0.0 and at < 270.0 and at > -120.0:
			on.draw_texture_rect_region(tex, Rect2(x + 1, at, tex.get_width(), tall), Rect2(0, 0, tex.get_width(), tall))
	on.draw_texture(art("cab/pipe" + tail), Vector2(x, top))


## 折门 33 格，从关严到开足。
static func gate(on: Node2D, tex: Texture2D, x: float, open: float) -> void:
	var i := roundi(clampf(open, 0.0, 1.0) * 32.0)
	var size := Vector2(GW, 230.0 - GT)
	on.draw_texture_rect_region(tex, Rect2(Vector2(x, GT), size), Rect2(Vector2(i % 9, i / 9) * size, size))


static func needle(on: Node2D, at: Vector2, level: float) -> void:
	var n: Dictionary = LIFT.data().lift.needle
	on.draw_texture_rect_region(art("cab/needle"), Rect2(at, Vector2(n.w, n.h)), Rect2(roundi((level - 1.0) * 10.0) * n.w, 0, n.w, n.h))


func _draw_gate() -> void:
	gate(_gate, art("%d/gate" % floor_at), lob + G0, lift.open)


func _draw_glow() -> void:
	var k := roundf(near() * (0.35 + 0.65 * lift.open) * 4.0) / 4.0
	if k > 0.0:
		_glow.draw_texture(art("%d/glow" % floor_at), Vector2(lob, 0), Color(1, 1, 1, k))
	var at: Array = LIFT.data().lift.needle.hall
	needle(_glow, Vector2(lob + at[0], at[1]), lift.level())


func _draw_feet() -> void:
	if walker != null and walker.visible and not walker_in:
		_feet.draw_texture(art("cab/foot"), Vector2(walker.position.x - 28, FL - 1))
