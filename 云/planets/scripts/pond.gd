extends Node2D
## 黑水塘。白鱼先示范，她落脚后鱼群才跟着跳。第一回从水底顶起一串陶片，第二回抛上岸。
## 只读她的动作，不抢按键、不限两次之间隔多久。上层的木盆和路过的脚步都不算。
const SHEET := preload("res://planets/art/newlook/anqu/白鱼.png")
const SHARD := preload("res://planets/art/items/shard.png")
const GIVEN := "pond_shard"
const WET := Color("8edbd4")
const BANK := 18.0                     # 这段岸与水线平行，高十八格
var under: Node2D
var main: Node
var line: Array
var school: Array[Dictionary] = []
var rings: Array[Dictionary] = []
var turns := 0
var _time := 0.0
var _idle := 0.0
var _height := 0.0
var _near := false
var _active := false
var _lead: Dictionary = {}
var _throw: Dictionary = {}

func setup(u: Node2D, z: int) -> void:
	under = u
	main = u.main
	line = u.spec.fish.line
	z_index = z
	var count := int(u.spec.fish.count)
	for i in count:
		var x := lerpf(line[0][0] + 12, line[-1][0] - 12, (i + .5) / count)
		school.append({"x": x, "v": 0.0, "dir": 1, "depth": 7 + i * 7 % 17, "offset": (i - (count - 1) * .5) * 17,
			"phase": i * .31, "delay": -1.0, "air": 0.0, "rise": 0.0})

func _surface(x: float) -> Vector2:
	return Vector2(x, under._y(line, x))

func _physics_process(dt: float) -> void:
	var p: CharacterBody2D = main.player
	var here: Vector2 = p.feet() - under.at
	if here.x < line[0][0] - 550 or here.x > line[-1][0] + 550 or absf(here.y - line[1][1]) > 380:
		if not _active: return
		_active = not _throw.is_empty() or not rings.is_empty() or school.any(func(f): return f.air > 0 or f.delay >= 0)
	else: _active = true
	_time += dt
	var above: float = _surface(here.x).y - BANK - here.y
	_near = here.x >= line[0][0] - 11 and here.x <= line[-1][0] + 11 and above > -7 and above < 95 and not p.carried and not p.frozen and not main.busy
	if not _near:
		_height = 0
		_idle = 0
	elif p.state == "air":
		if _height > 0 or (above < 24 and p.velocity.y < -40): _height = maxf(_height, above)
	elif p.state == "ground" and absf(above) < 7:
		if _height > 6:
			turns += 1
			_echo(here.x, clampf(_height + 22, 44, 76), 3 if turns == 1 else school.size())
			_idle = -4.8
		elif turns == 0 or absf(p.velocity.x) < 12:
			_idle += dt
			if _idle >= .38:
				_echo(here.x + p.velocity.x * .20, 47.0, 1)
				_idle = -4.8
		_height = 0
	else: _height = 0
	for f in school: _move(f, here.x, dt)
	for i in range(rings.size() - 1, -1, -1):
		rings[i].age += dt
		if rings[i].age >= .35: rings.remove_at(i)
	if not _throw.is_empty():
		_throw.t += dt / .49
		if _throw.t >= 1:
			var at: Vector2 = under.at + _throw.to - main.area.book.home_at
			main.memory["laid"] = main.memory.get("laid", []) + [{"id": "shard", "at": [roundi(at.x), roundi(at.y)]}]
			main.open_up(GIVEN)            # 落地与领过一起记，满包也能回来捡
			_throw.clear()
			if _near: main.people.law.sfx("cup_clink", 1.3, -9.0)
	queue_redraw()

func _echo(x: float, rise: float, count: int) -> void:
	# 从她前面或身侧露头，跃向外侧，避免起跳的剪影被她的衣服遮掉。
	var order := school.duplicate()
	order.sort_custom(func(a, b): return absf(absf(a.x - x) - 24) < absf(absf(b.x - x) - 24))
	if turns == 1 and _lead.is_empty(): _lead = order[0]
	if not _lead.is_empty() and not main.flag(GIVEN):
		order.erase(_lead)
		order.push_front(_lead)
	for i in count:
		var f: Dictionary = order[i]
		f.delay = .06 + i * .105
		f.next = rise * (1.0 - .065 * i)
		f.call_out = i == 0
		f.gift = i == 0 and count > 1 and turns >= 2 and not main.flag(GIVEN)
		f.bank = x

func _move(f: Dictionary, x: float, dt: float) -> void:
	var left: float = line[0][0] + 16
	var right: float = line[-1][0] - 16
	if f.air > 0:
		f.air = minf(f.air + dt / f.span, 1)
		f.x = lerpf(f.start, f.end, f.air)
		if f.air >= .43 and f.release:
			f.release = false
			# 让湿陶片落在触手外，刚好走一步就能捡。岸头往塘心抛。
			var side := 1 if f.aim < left + 36 or (f.aim < right - 36 and f.x >= f.aim) else -1
			var to := _surface(clampf(f.aim + side * 34, left, right))
			to.y = main.area.floor_y(under.at.x + to.x, under.at.y + to.y - BANK, 8.0) - under.at.y
			_throw = {"from": _mouth(f), "to": to, "t": 0.0}
		if f.air >= 1:
			f.air = 0.0
			rings.append({"at": _surface(f.x), "age": 0.0})
			if _near and f.voice: main.people.law.sfx("water_drop", 1.2, -8.0)
		return
	# 在塘的另一头接着跳时，先游过来。陶片跟着领头鱼走，不能飞过整片水塘。
	var chase: bool = f.delay >= 0 and f.gift and absf(f.bank - f.x) > 56
	if f.delay >= 0 and not chase:
		f.delay -= dt
		if f.delay < 0:
			f.start = f.x
			f.dir = 1 if f.x < left + 42 or (f.x < right - 42 and f.x >= f.bank) else -1
			f.end = f.x + f.dir * 40
			f.air = .001
			f.rise = f.next
			f.span = sqrt(f.rise / 185.0)
			f.voice = f.call_out
			f.release = f.gift and _throw.is_empty() and not main.flag(GIVEN)
			f.aim = f.bank
			f.v = f.dir * 52.0
			rings.append({"at": _surface(f.x), "age": 0.0})
			if _near and f.voice: main.people.law.sfx("flood_drip1", 1.05, -6.0)
			return
	var target := 0.0
	if chase:
		target = signf(f.bank - f.x) * 164.0
	elif _near:
		var mid := clampf(x, left + 44, right - 44)
		target = clampf((mid + f.offset + 4 * sin(_time * 1.6 + f.phase) - f.x) * 3.5, -86, 86)
	else:
		var dir: int = 1 if f.x < left + 12 else -1 if f.x > right - 12 else f.dir
		target = dir * (12.0 + f.depth * .5)
	f.v = move_toward(f.v, target, 235.0 * dt)
	if absf(f.v) > 7: f.dir = signi(int(f.v))
	f.x = clampf(f.x + f.v * dt, left, right)

func _body(f: Dictionary) -> Vector2:
	var depth: float = f.depth + 1.5 * sin(_time * 2 + f.phase)
	return _surface(f.x) + Vector2(0, depth - (f.rise + depth) * 4 * f.air * (1 - f.air))

func _mouth(f: Dictionary) -> Vector2:
	return _body(f) + Vector2(f.dir * 8, -2 if f.air > 0 and f.air < .33 else 0)

func _draw() -> void:
	for r in rings:
		var t: float = r.age / .35
		var c := WET.lerp(Color("547d70"), t)
		for d in [-1, 1]:
			draw_rect(Rect2((r.at + Vector2(d * (4 + 14 * t) - 3, 0)).round(), Vector2(7, 1)), c)
			if t < .7: draw_rect(Rect2((r.at + Vector2(d * (3 + 10 * t), -48 * t * (.7 - t))).round(), Vector2(1, 2)), c)
	for f in school:
		var center := _body(f)
		var frame := int((_time + f.phase) * 7) % 2
		if f.air > 0: frame = 2 if f.air < .33 else 4 if f.air > .67 else 3
		var depth := clampf((center.y - _surface(f.x).y) / 24.0, 0, 1)
		var tint := Color.WHITE.lerp(Color("446f69"), sqrt(depth))
		draw_texture_rect_region(SHEET, Rect2(center.round() - Vector2(8, 6), Vector2(16 * f.dir, 12)), Rect2(frame * 16, 0, 16, 12), tint)
	if not _throw.is_empty():
		var t: float = _throw.t
		var spot: Vector2 = _throw.from.lerp(_throw.to - Vector2(0, 3), t) - Vector2(0, 108 * t * (1 - t))
		_wet_shards(spot.round())
	elif not _lead.is_empty() and not main.flag(GIVEN):
		var pos := _mouth(_lead).round()
		_wet_shards(pos)
		if fmod(_time, 1.2) < .18:
			draw_rect(Rect2(pos - Vector2(4, 3), Vector2(5, 1)), WET)
			draw_rect(Rect2(pos - Vector2(2, 5), Vector2(1, 5)), Color.WHITE)

func _wet_shards(pos: Vector2) -> void:
	draw_texture(SHARD, pos - SHARD.get_size() / 2)
	draw_rect(Rect2(pos + Vector2(-2, -2), Vector2(2, 1)), Color.WHITE)
	draw_rect(Rect2(pos + Vector2(2, 0), Vector2(1, 1)), WET)
