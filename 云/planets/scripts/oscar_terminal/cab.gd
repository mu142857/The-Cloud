extends CanvasLayer
## 轿厢里。镜头跟着轿厢，动的只有门洞、两边的井缝、灯、绳子和人。
## 换镜头的时候它盖在厅的上面，只露出左边 wide 那么宽，铜门正好扫在边上。
const LIFT := preload("res://planets/scripts/oscar_terminal/lift.gd")
const HALL := preload("res://planets/scripts/oscar_terminal/hall.gd")
const RIDER := preload("res://planets/scripts/oscar_terminal/rider.gd")
const BODY := preload("res://planets/scripts/oscar_terminal/body.gd")
const FL := 238.0
const G0 := 158.0
const GT := 68.0
const GW := 164.0
const LAMP_X := 388.0
enum Z { OUT, FOLK_OUT, HERO_OUT, SHAFT, GATE, SLIT, BASE, SPILL, BITS, FEET, FOLK, HERO, BAR = 20 }

var lift: LIFT
var hero := BODY.new()
var riders: Array[RIDER] = []          # 车里的
var outside := {}                      # 层 -> 栅门外站着的那几位
var pick := 0                          # 正选着哪一层
var ticket := false
var clock := 0.0
var bar := -1000.0                     # 铜门左边在哪；-1000 就是没有
var bar_flip := false
var _view := Control.new()
var _parts := {}
var _spills: Array[Sprite2D] = []
var _bar := Node2D.new()


func _ready() -> void:
	layer = 3
	_view.size = Vector2(480, 270)
	_view.clip_contents = true
	_view.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_view.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	add_child(_view)
	for one: Array in [["out", Z.OUT, _draw_out], ["shaft", Z.SHAFT, _draw_shaft], ["tube", Z.SHAFT, _draw_tube], ["gate", Z.GATE, _draw_gate], ["slit", Z.SLIT, _draw_slit], ["base", Z.BASE, _draw_base], ["bits", Z.BITS, _draw_bits], ["feet", Z.FEET, _draw_feet]]:
		var n := Node2D.new()
		n.z_index = one[1]
		n.draw.connect(one[2])
		_view.add_child(n)
		_parts[one[0]] = n
	var skin := ShaderMaterial.new()
	skin.shader = preload("res://planets/scripts/oscar_terminal/shaft.gdshader")
	_parts.shaft.material = skin
	_parts.shaft.position.x = G0
	for i in 3:
		var s := Sprite2D.new()
		s.centered = false
		s.z_index = Z.SPILL
		s.material = ShaderMaterial.new()
		s.material.shader = preload("res://planets/scripts/oscar_terminal/spill.gdshader")
		_view.add_child(s)
		_spills.append(s)
	hero.position = Vector2(240, 240)
	hero.bounds = Vector2(40, 440)
	hero.z_index = Z.HERO
	_view.add_child(hero)
	hero.set_light({"amb": "#c79a68", "amb_amt": 0.2, "key": "#ffe3b0", "key_amt": 0.18, "lamp": "#ffcd82", "lamps": [[LAMP_X, 70, 190]]})
	hero.shade(true, -1.0)
	_bar.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_bar.draw.connect(func() -> void: _bar.draw_texture(HALL.art("cab/big_flip" if bar_flip else "cab/big"), Vector2(roundf(bar), 0)))
	add_child(_bar)
	for f in range(1, 7):
		outside[f] = []
		var info: Dictionary = LIFT.data().floors[str(f)]
		if info.has("wait"):
			outside[f].append(person(info.wait.who, float(info.wait.cab), 232.0, float(info.wait.cab) > 240.0))
	show_to(0)


func person(who: String, x: float, y: float, flip: bool, seed_ := 0.0) -> RIDER:
	var card: Dictionary = LIFT.data().riders[who]
	var one := RIDER.new()
	one.setup(who, card, HALL.art("riders/" + who), seed_)
	one.position = Vector2(x, y)
	one.flip = flip
	_view.add_child(one)
	return one


## 露出左边多宽。0 就是整个收起来，也不再算。
func show_to(wide: float) -> void:
	_view.size.x = wide
	visible = wide > 0.0 or bar > -1000.0
	_view.visible = wide > 0.0
	hero.wake(_view.visible)


func names() -> String:
	return " ".join(riders.map(func(one: RIDER) -> String: return one.who))


## 换一车人：零到三位，不重样。坐着、挂着的靠右，气球在中间那格，别的从左排起。
func roll(count := -1) -> void:
	for one in riders:
		one.queue_free()
	riders.clear()
	var pool: Array = LIFT.data().ride.pool.duplicate()
	pool.shuffle()
	var free_: Array = LIFT.data().ride.spots.duplicate()
	for who: String in pool.slice(0, randi_range(0, 3) if count < 0 else count):
		var card: Dictionary = LIFT.data().riders[who]
		var want := float(free_[0])
		if card.rope and 124.0 in free_:
			want = 124.0
		elif card.stay and 432.0 in free_:
			want = 432.0
		free_.erase(want)
		var one := person(who, want, 46.0 if card.hang else 240.0, want > 240.0, randf() * 6.0)
		_settle(one)


func _settle(one: RIDER) -> void:
	one.aboard = true
	one.z_index = Z.FOLK
	one.modulate = Color.WHITE
	one.clip = Rect2(-2000, -2000, 9000, 4000)
	one.shade(LAMP_X, FL)
	riders.append(one)


func free_spot() -> float:
	for x in [64.0, 124.0]:
		if riders.all(func(one: RIDER) -> bool: return absf(one.position.x - x) > 24.0 or not one.path.is_empty()):
			return x
	return NAN


## 车停在 f 层，谁能下：走得动的，而且不用从主角身边挤过去。
func leaver() -> RIDER:
	for one in riders:
		if not one.card.stay and one.position.x < 240.0:
			return one
	return null


func get_off(one: RIDER, f: int) -> void:
	one.path = [[240.0, 240.0, true], [240.0, 232.0, false], [150.0, 232.0, false]]
	outside[f].append(one)


func get_on(one: RIDER, x: float) -> void:
	one.path = [[240.0, 232.0, false], [240.0, 240.0, true], [x, 240.0, true]]


func jolt() -> void:
	for one in riders:
		if one.who != "kettle" and one.who != "bat":
			one.act()


func step(delta: float) -> void:
	clock += delta
	var y := lift.shown()
	for one: RIDER in riders:
		one.step(delta, lift.push)
	for f: int in outside:
		var d := roundf(FL + LIFT.level_y(f) - y) - FL
		var top := maxf(GT, FL + d - float(LIFT.data().lift.open))
		var low := minf(232.0, FL + d)
		for one: RIDER in outside[f].duplicate():
			var riding: bool = one in riders
			if not riding:
				one.step(delta)
			if one.aboard and not riding:         # 刚迈进来
				outside[f].erase(one)
				_settle(one)
				continue
			if riding and not one.aboard:         # 刚迈出去
				riders.erase(one)
				riding = false
			if riding:
				continue
			one.z_index = Z.FOLK_OUT
			one.modulate = Color(0.68, 0.7, 0.68)
			if one.path.is_empty():
				one.position.y = 232.0 + roundf(d * float(LIFT.data().ride.deep))
			one.clip = Rect2(G0, top, GW, maxf(0.0, low - top))
			one.visible = low > top
	hero.sag = clampi(roundi(lift.body.x), -3, 3)
	_light()
	for n: Node2D in _parts.values():
		n.queue_redraw()
	_bar.visible = bar > -1000.0
	_bar.queue_redraw()


## 门外那位：下了车的留在那层，直到镜头换走。
func clear_out(f: int) -> void:
	for one: RIDER in outside[f]:
		one.queue_free()
	outside[f].clear()
	var info: Dictionary = LIFT.data().floors[str(f)]
	if info.has("wait") and not info.wait.who in names():
		outside[f].append(person(info.wait.who, float(info.wait.cab), 232.0, float(info.wait.cab) > 240.0))


## 门洞里现在看得见的几截：[层, 从哪一行, 到哪一行]。负的层号是高厅上半截那扇小窗。
func _openings() -> Array:
	var y := lift.shown()
	var got := []
	for f in range(1, 7):
		var foot := roundf(FL + LIFT.level_y(f) - y)
		if foot >= GT and foot - float(LIFT.data().lift.open) <= 232.0:
			got.append([f, foot - float(LIFT.data().lift.open), foot])
	for key: String in LIFT.data().lift.up:
		var span: Array = LIFT.data().lift.up[key]
		var a := roundf(FL + float(span[0]) - y)
		var b := roundf(FL + float(span[1]) - y)
		if b > GT and a < 232.0:
			got.append([-int(key), a, b])
	return got


func _light() -> void:
	var open := _openings()
	for i in _spills.size():
		var s := _spills[i]
		s.visible = i < open.size()
		if not s.visible:
			continue
		var top := maxf(GT, open[i][1])
		var low := minf(230.0, open[i][2])
		var k := pow(maxf(0.0, low - top) / 162.0, 0.7)
		s.texture = HALL.art("cab/light%d" % absi(open[i][0]))
		s.material.set_shader_parameter("lit", Vector2(top, low))
		s.material.set_shader_parameter("power", k * (0.6 if open[i][0] < 0 else 1.0))


func _draw_out() -> void:
	var on: Node2D = _parts.out
	on.draw_rect(Rect2(0, 0, 480, 270), Color8(4, 7, 6))
	var y := lift.shown()
	var deep := float(LIFT.data().ride.deep)
	for one: Array in _openings():
		var f: int = absi(one[0])
		var tex := HALL.art("cab/%s%d" % ["up" if one[0] < 0 else "out", f])
		var at := Vector2(G0 - (tex.get_width() - GW) / 2.0, 0)
		if one[0] < 0:
			var span: Array = LIFT.data().lift.up[str(f)]
			at.y = roundf(150.0 + ((span[0] + span[1]) / 2.0 - y + FL - 150.0) * deep) - 75.0
		else:
			at.y = 232.0 + roundf((LIFT.level_y(f) - y) * deep) - 230.0
		var to := Rect2(at, tex.get_size())
		var seen := to.intersection(Rect2(G0, maxf(0.0, one[1]), GW, minf(270.0, one[2]) - maxf(0.0, one[1])))
		if seen.has_area():
			on.draw_texture_rect_region(tex, seen, Rect2(seen.position - to.position, seen.size))


func _draw_shaft() -> void:
	var at := roundf(FL + float(LIFT.data().ride.top) - lift.shown())
	_parts.shaft.draw_texture_rect_region(HALL.art("cab/strip"), Rect2(0, 0, GW, 270), Rect2(0, -at, GW, 270))


func _draw_tube() -> void:
	HALL.tube(_parts.tube, G0 + 1, lift.shown(), clock, false, names())


func _draw_gate() -> void:
	HALL.gate(_parts.gate, HALL.art("cab/gate"), G0, lift.open)


func _draw_slit() -> void:
	var z := fposmod(roundf(FL - lift.shown()), 504.0)
	for n in [-1, 0]:
		_parts.slit.draw_texture(HALL.art("cab/slit_l"), Vector2(0, z + n * 504))
		_parts.slit.draw_texture(HALL.art("cab/slit_r"), Vector2(460, z + n * 504))


func _draw_base() -> void:
	_parts.base.draw_texture(HALL.art("cab/base"), Vector2.ZERO)
	_parts.base.draw_rect(Rect2(20, 264, 440, 6), Color8(5, 7, 6))


func _draw_bits() -> void:
	var on: Node2D = _parts.bits
	var d: Dictionary = LIFT.data().lift
	var box: Array = d.lamp
	var i := clampi(roundi(lift.swing.x), -2, 2) + 2
	var j := clampi(roundi(lift.lamp.x), -1, 1) + 1
	on.draw_texture_rect_region(HALL.art("cab/lamp"), Rect2(box[0], box[1], box[2], box[3]), Rect2(i * box[2], j * box[3], box[2], box[3]))
	HALL.needle(on, Vector2(d.needle.cab[0], d.needle.cab[1]), lift.level())
	for f in range(1, 7):
		var b := button(f)
		var kind := 3 if not LIFT.can(f, ticket) else 2 if f == pick or f == lift.to else 1 if f == lift.passing() else 0
		on.draw_texture_rect_region(HALL.art("cab/buttons"), b, Rect2(kind * b.size.x, (6 - f) * b.size.y, b.size.x, b.size.y))


static func button(f: int) -> Rect2:
	var b: Array = LIFT.data().lift.buttons
	return Rect2(b[0], b[1] + (6 - f) * b[3], b[2], b[3])


func _draw_feet() -> void:
	for one: RIDER in riders:
		if one.aboard and not one.card.hang:
			_parts.feet.draw_texture(HALL.art("cab/foot"), Vector2(roundf(one.position.x) - 28, FL - 1))
	if hero.z_index == Z.HERO:
		_parts.feet.draw_texture(HALL.art("cab/foot"), Vector2(roundf(hero.position.x) - 28, FL - 1))
