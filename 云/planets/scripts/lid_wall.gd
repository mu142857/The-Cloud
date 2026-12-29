extends Node2D
## 老窑底下、旧渠西头那面封死的砖墙，一面墙的两边。烟囱上的飞碟给顶飞的时候冲开的（lid.gd），可那会儿她在坡顶，看不见：
## 所以等她头一回走到哪一边跟前，再当着她的面冲开。冲开以前钻不过去，冲开以后一直开着（记 yao_wall_seen）。
## 图和格号 → art/newlook/lid/砖墙.json（云/art/sand_town/老窑砖墙/ 拷来的）。图没有就不画也不挡，路口照样通。坐标是镇坐标。lid.gd 建，挂在它底下。

const KIT := "res://planets/art/newlook/lid/"
const SEEN := "yao_wall_seen"
const NEAR := 130.0                    # 走到多近冲开
const WAIT := 0.45                     # 到了跟前先静一下
var law: Node
var main: Node
var home := Vector2.ZERO
var after := ""                        # 有了这个标记才会冲开
var book := {}
var t := -1.0                          # 冲开几秒了，-1 = 还封着
var _pics := {}
var _hush := 0.0                       # 在跟前站了几秒
var _seams := 0                      # 先从上到下透火，再掉砖
var _cell := -1
var _front := Node2D.new()
var _glow := Node2D.new()

func build(l: Node, zero: Vector2, flag: String) -> bool:
	if not ResourceLoader.exists(KIT + "砖墙.png") or not FileAccess.file_exists(KIT + "砖墙.json"):
		for n: Node2D in [_front, _glow]: n.free()      # 还没挂上去，不放掉就漏了
		return false
	law = l
	main = l.main
	home = zero
	after = flag
	book = JSON.parse_string(FileAccess.get_file_as_string(KIT + "砖墙.json"))
	for n: String in ["砖墙.png", str(book.kiln.front), str(book.drain.front), str(book.drain.glow)]:
		if ResourceLoader.exists(KIT + n): _pics[n] = load(KIT + n)
	var area: Node2D = main.area
	z_index = int(area.stream.z_of.cliff) + 1
	if is_instance_valid(main.air) and main.air.mats.has("world"): material = main.air.mats.world      # 和 cliff 一样乘时段的颜色
	_front.z_index = int(area.chen_z) + 2 - z_index
	_front.draw.connect(_draw_front)
	_glow.z_index = int(area.chen_z) - 2 - z_index
	_glow.draw.connect(_draw_glow)
	var add := CanvasItemMaterial.new()
	add.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_glow.material = add
	add_child(_front)
	add_child(_glow)
	if main.flag(SEEN): t = 99.0
	_cell = _now()
	return true

func shut(gate: Dictionary) -> bool:
	return main.flag(after) and _now() < int(book.kiln.open) and _ends().any(func(q: Dictionary) -> bool: return gate.pos.distance_to(_foot(q)) < 8.0)

func _ends() -> Array:
	return [book.kiln, book.drain]

func _foot(q: Dictionary) -> Vector2:
	return home + Vector2(float(q.at[0]), float(q.at[1]))

## 老窑这面砖缝里透暗的口子，随便挑一个，镇坐标。飞碟还在的时候 lid.gd 从这儿往外渗烟
func crack(k: int) -> Vector2:
	var all: Array = book.kiln.smoke
	var q: Array = all[k % all.size()]
	return _at(book.kiln).position + Vector2(float(q[0]), float(q[1]))

func _now() -> int:
	if t < 0.0: return int(book.kiln.shut)
	var i: int = int(t * 1000.0 / float(book.ms))
	var go: Array = book.kiln.burst
	return int(go[i]) if i < go.size() else int(book.kiln.open)

func _physics_process(dt: float) -> void:
	if t >= 0.0:
		if t < 90.0: t += dt
	elif main.flag(after): _wait(dt)
	var now: int = _now()
	if now == _cell: return
	_cell = now
	# 散砖飞到人跟前才沾灰。从井梯过来刚好停在门槛上，别把她打回梯子底。
	if now == 3:
		var p: CharacterBody2D = main.player
		if p.state == "ground" and not p.locked and not p.carried and not main.busy and not p.frozen and p.look.has_method("sooty"):
			for q: Dictionary in _ends():
				if p.feet().distance_to(_foot(q)) < 40.0: p.look.sooty()
	for n: Node2D in [self, _front, _glow]: n.queue_redraw()

func _wait(dt: float) -> void:
	var p: CharacterBody2D = main.player
	var here: Variant = null
	for q: Dictionary in _ends():
		var d: Vector2 = p.feet() - _foot(q)
		if absf(d.x) < NEAR and absf(d.y) < 60.0: here = d
	_hush = _hush + dt if here != null and not main.busy and not p.frozen and not p.carried else 0.0
	var count := mini(4, ceili(4.0 * _hush / WAIT))
	if count != _seams:
		_seams = count
		_glow.queue_redraw()
		if count == 2: law.sfx("clay_rub", 0.72, -6)
	if _hush < WAIT: return
	_seams = 0
	t = 0.0
	law.sfx("box_pop")
	law.sfx("jar_thump")
	law.sfx("screw_dish")
	law._cam_v += Vector2(0, 80.0)
	main.open_up(SEEN)

func _at(q: Dictionary) -> Rect2:
	var size := Vector2(float(book.cell[0]), float(book.cell[1]))
	return Rect2(_foot(q) - home - Vector2(float(book.anchor[0]), float(book.anchor[1])), size)

func _draw() -> void:
	for q: Dictionary in _ends():
		var r: Rect2 = _at(q)
		draw_texture_rect_region(_pics["砖墙.png"], r, Rect2(Vector2(_cell * r.size.x, float(q.y)), r.size))

func _draw_front() -> void:
	if _cell < 4: return
	for q: Dictionary in _ends(): if _pics.has(str(q.get("front", ""))): _front.draw_texture(_pics[q.front], _at(q).position)

func _draw_glow() -> void:
	if _seams > 0:
		for q: Dictionary in _ends():
			var base := _at(q).position
			for i in mini(_seams, q.smoke.size()):
				var joint: Array = q.smoke[i]
				var at := base + Vector2(joint[0], joint[1])
				var k := mini(3, _seams - i)
				var side := -1 if i % 2 == 0 else 1
				_glow.draw_rect(Rect2(at - Vector2(k, 0), Vector2(2 * k + 1, 1)), Color("ef8030"))
				_glow.draw_rect(Rect2(at + Vector2(k * side, -k), Vector2(1, k)), Color("a94716"))
				_glow.draw_rect(Rect2(at, Vector2(2, 1)), Color("ffda7c"))
	if _cell < 4: return
	for q: Dictionary in _ends(): if _pics.has(str(q.get("glow", ""))): _glow.draw_texture(_pics[q.glow], _at(q).position, Color(1, 1, 1, clampf((_cell - 3) / 4.0, 0.0, 1.0)))
