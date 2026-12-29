extends Node2D
## 满姨铺子里的转盘：满姨趴在边上睡着，泥搁在盘上。在转盘左边站住，她的触手自己搭到泥上，盘子跟着慢慢转；按 E 或点盘子就替满姨扶，用左右键或拖着泥。
## 从头到尾一个字都不出（main.gd 的 hint_text() 问 quiet()），也没有进度条。
## 泥往哪边歪就往另一边推（clay.gd）。头一回跟着歪的那边按，塌了，满姨睁一只眼，伸手在另一边托一下，接着睡。
## 转盘自己停下来就算做完，歪的也收。形状一层一层存进 memory.pots（main.gd 的 KEPT），以后镇上看得见（my_pots.gd）。
## 做完当场换一只现成烧好的带走（够高的给陶罐，矮的给碗；包满了留在铺子里，腾出空位再捡），陶罐能跟阿瓢换把手（economy.json 的 swaps）。她拉的那只留下进窑。
## 开局能做一只，以后每清一台大机器能再做一只，每在客栈睡一觉能再做两只；没得做的时候盘上没有泥。扶着的时候再按 E、跳、躲都是撒手走开，泥歪着留在盘上，慢慢停（clay.rest），回来接着扶。
## 图：../云/tools/sand_town/小游戏/转盘.py 出的转盘八格；泥是 clay.gdshader 画的。近处那条触手是主角自己的（look.hauling），远的那条从泥后头绕过去，这里画。
## 没有图、没有拉坯铺的地图自己走掉。main.gd 的 load_area() 里建。

const CLAY := preload("res://planets/scripts/clay.gd")
const SHADER := preload("res://planets/scripts/clay.gdshader")
const PIC := "res://planets/art/newlook/clay/转盘.png"
const HOUSE := "sand_huaishu/pi"
const OLD := "sand_huaishu/转盘"                  # 原来那只小的，有了新图就收掉
const WHO := "sand_manyi"
const WHEEL := Vector2(686, 400)                  # 转盘正中、地面，镇坐标
const DISC := 20.0                                # 盘面离地
const STAND := 655.0
const REACH := 13.0
const SAMPLES := {"jar": Vector2(623, 398), "clay_bowl": Vector2(635, 398)}
const CELL := Vector2(46, 23)
const CELLS := 8                                  # 这几格转过六分之一圈，木纹就接上了
const ARM := [Color8(52, 12, 31), Color8(101, 28, 33), Color8(122, 42, 26), Color8(140, 60, 31), Color8(154, 82, 44)]
const WET := Color8(190, 127, 92)
const SLEEP := [0, 1, 2, 3]
const WAKE := 0.7                                 # 转盘停稳要这么久，满姨睁眼看看
const OVER := 2.4
const STILL := 0.35                               # 站住这么久，触手搭上去
const NUDGE := 0.3                                # 搭着的时候盘子一秒转几圈
const JAR := 30                                   # 长过这么多层算罐子，不到的算碗

var area: Node2D
var main: Node
var clay: CLAY
var on := false                                   # 正扶着
var _tex: Texture2D
var _pot := Node2D.new()                          # 泥
var _fore := Node2D.new()                         # 绕到泥前面来的那点触手尖、甩出来的泥水
var _far := Vector2.ZERO                          # 两只手这会儿在哪，镇坐标
var _near := Vector2.ZERO
var _bits: Array[Array] = []                      # [在哪, 多快, 还活几秒]
var _done := false                                # 盘上这只是做好的，等她出了门满姨才收走
var _helper: Node2D
var _with_flies: Texture2D                        # 满姨原来那张图，松手换回去
static var _clean := {}                           # 去掉苍蝇的，一张只算一次
var _hum: AudioStreamPlayer
var _was_push := 0
var _tone := Color.WHITE                          # 只给泥：泥有自己的材质，air.gd 不管它。盘子、触手、泥水 air.gd 会染，别再乘
var _tick := 0.0
var _wait := 0.0                                  # 在跟前站住几秒了

var _walking := 0.0
var _aligned := false
var _drag := INF
var _push := 0
var _click := false
var _release := false
var _taken := ""

func _ready() -> void:
	area = get_parent() as Node2D
	main = area.main
	if area.town == null or not area.town.houses.has(HOUSE) or not ResourceLoader.exists(PIC):
		_pot.free()
		_fore.free()
		queue_free()
		return
	name = "拉坯"
	get_window().focus_exited.connect(_cancel_mouse)
	_tex = load(PIC)
	position = area.book.home_at
	z_index = int(area.chen_z) - int(area.town.Z.player) + int(area.town.Z.in_prop)
	_drop_old()
	_pot.position = WHEEL - Vector2(0, DISC + 1.0)
	_pot.material = ShaderMaterial.new()
	_pot.material.shader = SHADER
	_pot.draw.connect(func(): if clay: _pot.draw_rect(Rect2(-32, -50, 64, 52), Color.WHITE))
	_fore.draw.connect(_draw_fore)
	add_child(_pot)
	add_child(_fore)
	_hum = _voice()
	_lump()

func _drop_old() -> void:
	for id in area.town._same.get(OLD, []):
		var i: int = area.town._index[id]
		var p: Dictionary = area.town.props[i]
		if not p.off and not p.gone: area.town._lift(i)
		p.spec["when"] = []
		p.off = true

func _voice() -> AudioStreamPlayer:
	var path := "res://planets/audio/sfx/clay_spin.wav"
	if DisplayServer.get_name() == "headless" or not ResourceLoader.exists(path): return null
	var s: AudioStreamWAV = (load(path) as AudioStreamWAV).duplicate()
	s.loop_mode = AudioStreamWAV.LOOP_FORWARD
	s.loop_end = int(s.get_length() * s.mix_rate)
	var a := AudioStreamPlayer.new()
	a.stream = s
	a.volume_db = -80.0
	add_child(a)
	return a

func pots() -> Array: return main.memory.get("pots", [])

## 清掉几台大机器了
func cleared() -> int: return main.day.book()["大机器"].filter(func(f): return main.flag(f)).size()

func can_make() -> bool: return pots().size() <= cleared() + 2 * int(main.memory.get("slept", 0))

## 盘上搁一坨新的泥，没得做就空着
func _lump() -> void:
	_taken = ""
	_done = false
	clay = null
	if can_make():
		clay = CLAY.new()
		clay.start(not pots().is_empty())
	_look()

func near() -> bool:
	var p: CharacterBody2D = main.player
	if on or _done or clay == null or main.busy or not area.town.inside(HOUSE): return false
	if p.state != "ground" or p.locked or p.frozen or p.hands or p.brim or p.carried or p.stun > 0.0 or p.look.disguised(): return false
	var f: Vector2 = p.feet() - position
	if f.x <= STAND - REACH or f.x > WHEEL.x + 17 or absf(f.y - WHEEL.y) >= 8.0: return false
	# 包里腾位时可能把东西放在转盘跟前。先让她捡，别把 E 吞掉。
	var coat := area.get_node_or_null("看包")
	return not coat or coat.nearest_item() < 0

func quiet() -> bool: return on or near()

func _cancel_mouse() -> void:
	_drag = INF
	_push = 0
	_click = false
	_release = false

func _notification(what: int) -> void:
	if what == NOTIFICATION_PAUSED: _cancel_mouse()

func _input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and not event.pressed:
		_drag = INF
		_push = 0
	elif event is InputEventMouseMotion and is_finite(_drag):
		var dx: float = event.position.x - _drag
		_push = int(signf(dx)) if absf(dx) >= 3.0 else 0

func _unhandled_input(event: InputEvent) -> void:
	if not event is InputEventMouseButton or event.button_index != MOUSE_BUTTON_LEFT or not event.pressed: return
	if _tex == null or main.busy or main.player.sim_on or not quiet(): return
	var wheel: Vector2 = position + WHEEL - area.origin
	var local: Vector2 = event.position - wheel
	if absf(local.x) <= 26 and local.y <= 3 and local.y >= -DISC - clay.tall - 6:
		_click = not on
		_drag = event.position.x
		_push = 0
	elif on: _release = true
	else: return
	get_viewport().set_input_as_handled()

func _physics_process(dt: float) -> void:
	if _tex == null: return
	if on: _hold(dt)
	elif (main.player.tapped("interact") or _click and Engine.get_physics_frames() > main.player.consumed_until) and near(): _begin()
	elif not _touching(dt) and clay and not _done and clay.spin > 0.0: clay.rest(dt)
	_click = false
	_release = false
	if not on and is_finite(_drag): _cancel_mouse()
	if not on and not area.town.inside(HOUSE) and (_done or clay == null and can_make()): _lump()      # 她出了门，满姨把做好的收走，再搁一坨
	if not area.town.inside(HOUSE):
		if _hum and _hum.playing: _hum.stop()
		return
	_shed(dt)
	var c: Vector3 = main.air.now.get("屋里", Vector3.ONE) if main.air else Vector3.ONE
	_tone = Color(c.x, c.y, c.z)
	_look()

# ---------------------------------------------------------------- 扶
## 还没按：站住了就转过来，触手搭到泥上，盘子跟着慢慢转。这就是提示
func _touching(dt: float) -> bool:
	var p: CharacterBody2D = main.player
	_wait = _wait + dt if near() and p.axis() == 0 and absf(p.velocity.x) < 8.0 else 0.0
	if _wait < STILL: return false
	# 别用身子挡住泥。跟端碗一样，只在停步时侧身让开，方向键仍交给玩家。
	p.facing = 1
	if p.look.has_method("stand_aside"):
		p.look.stand_aside(position.x + STAND)
		if p.feet().x + p.look.aside() - position.x > STAND + REACH:
			clay.rest(dt, NUDGE)
			return true
	_near = _edge()
	if p.look.has_method("cupping"): p.look.cupping(position + _near)
	elif p.look.has_method("hauling"): p.look.hauling(position + _near, 0.12)
	clay.rest(dt, NUDGE)
	return true

## 泥左边，手搭的那一点
func _edge() -> Vector2:
	var s := clay.shape()
	var j := mini(s.size() - 1, int(clay.hand * s.size()))
	return Vector2(WHEEL.x + s[j].x - s[j].y - 1.6, WHEEL.y - DISC - j)

func _begin() -> void:
	on = true
	var p: CharacterBody2D = main.player
	p.frozen = true
	p.velocity = Vector2.ZERO
	p.facing = 1
	_walking = 0.0 if absf(p.position.x - position.x - STAND) < REACH else 1.0
	_aligned = _walking > 0 and p.look.has_method("aside") and p.look.has_method("cupping") and absf(p.position.x + p.look.aside() - position.x - STAND) < REACH
	_was_push = 0
	_tick = 0.0
	_near = _edge() if _wait >= STILL and (_walking == 0.0 or _aligned) else _home(false)
	_far = _home(true)
	_wait = 0.0
	_helper = null
	for r in main.residents: if is_instance_valid(r) and str(r.spec.who) == WHO and str(r.spec.get("house", "")).ends_with("pi"): _helper = r
	if _helper:                                                   # 托泥借的是赶苍蝇那几格，这会儿没有苍蝇
		_with_flies = _helper.look._spr.texture
		_helper.look._spr.texture = _no_flies(_with_flies, _helper.look._size)

func _let_go() -> void:
	on = false
	_cancel_mouse()
	if _walking > 0.0: main.player.lead = 0
	_walking = 0.0
	if not main.player.carried: main.player.frozen = false
	_pose(-1)
	if is_instance_valid(_helper) and _with_flies: _helper.look._spr.texture = _with_flies
	_with_flies = null

func _hold(dt: float) -> void:
	var p: CharacterBody2D = main.player
	if p.carried or p.stun > 0.0 or p.state != "ground" or main.busy:
		_let_go()
		return
	if _walking > 0.0:
		_walking -= dt
		if _release or _walking <= 0 or p._tapped("interact") or p._tapped("jump") or p._tapped("hide"):
			p.lead = 0
			_let_go()
			return
		if _aligned:
			# 触手已经搭上，不要再转身走一遍。脚底跟上侧身的位置。
			p.position.x = move_toward(p.position.x, position.x + STAND, 90.0 * dt)
			p.look.stand_aside(position.x + STAND)
			p.look.cupping(position + _edge())
			if absf(p.position.x - position.x - STAND) > 1.0: return
		else:
			var left := position.x + STAND - p.position.x
			var brake: float = p.velocity.x * p.velocity.x * p.DECEL_TIME / (2.0 * p.RUN_SPEED)
			p.lead = -1 if left < -brake - 2.0 else 0
			if p.lead != 0 or absf(p.velocity.x) > 1.0: return
		_walking = 0.0
	_tick += dt
	p.position.x = move_toward(p.position.x, position.x + STAND, 60.0 * dt)
	p.facing = 1
	if clay.state != CLAY.DONE and (_release or _tick > 0.3 and ["interact", "jump", "hide"].any(func(k): return p._tapped(k))):
		_let_go()                                                 # 不想做了，泥就那么搁着
		return
	var want := int(p._held("right")) - int(p._held("left")) if _tick > 0.5 else 0      # 触手摸上去要半秒
	var was: int = clay.state
	if _tick > 0.5: clay.step(want if want != 0 else _push, dt)
	if clay.push != 0 and clay.push != _was_push: _sound("clay_rub", -9.0)
	_was_push = clay.push
	if clay.state != was:
		if clay.state == CLAY.FALL: _flop()
		elif clay.state == CLAY.DONE: _sound("cup_set", -8.0)
	_hands(dt)
	_pose(_sleeper())
	if clay.state == CLAY.DONE and clay.st >= OVER:
		_let_go()
		_keep()

func _flop() -> void:
	_sound("clay_flop", -4.0)
	for i in 20: _bits.append([WHEEL + Vector2(randf_range(-12, 12), -DISC - 5.0), Vector2(randf_range(-60, 60), randf_range(-90, -30)), 0.8])

## 收好了：一层一层记下来。part、slept = 哪天哪一段做的，过了这一段镇上才看得见
func _keep() -> void:
	var o := []
	var r := []
	var bend := 0.0
	for q: Vector2 in clay.shape():
		o.append(snappedf(q.x, 0.1))
		r.append(snappedf(q.y, 0.1))
		bend = maxf(bend, absf(q.x))
	main.memory["pots"] = pots() + [{"o": o, "r": r, "bend": snappedf(bend, 0.1), "part": str(main.part), "slept": int(main.memory.get("slept", 0))}]
	_done = true
	_taken = "jar" if r.size() > JAR else "clay_bowl"
	var foot: Vector2 = SAMPLES[_taken]
	var law: Node = main.people.law
	if law.eco.find(_taken).ok:
		var tex: Texture2D = law.icon(_taken)
		if tex and main.player.look.has_method("picking"):
			main.player.look.picking(position + foot, tex, Rect2(Vector2.ZERO, tex.get_size()))
		law.sfx("pickup")
	else:
		# 和放下衣袋里的东西共用存档、室内判定和捡取动作。
		main.memory["laid"] = main.memory.get("laid", []) + [{"id": _taken, "at": [foot.x, foot.y], "in": true}]
	main.save_game()

# ---------------------------------------------------------------- 手、满姨
func _home(far: bool) -> Vector2: return WHEEL + (Vector2(1, -DISC - 3.0) if far else Vector2(-21, -DISC - 4.0))

func _hands(dt: float) -> void:
	var l := _home(false)
	var r := _home(true)
	if clay.state == CLAY.PULL:
		var s := clay.shape()
		var j := mini(s.size() - 1, int(clay.hand * s.size()))
		var y := WHEEL.y - DISC - j
		l = Vector2(WHEEL.x + s[j].x - s[j].y - (0.0 if clay.push > 0 else 3.4 if clay.push < 0 else 1.6), y)
		r = Vector2(WHEEL.x + s[j].x + s[j].y + (0.0 if clay.push < 0 else 3.4 if clay.push > 0 else 1.6), y - 2.0)
	elif clay.state == CLAY.FALL: l.y -= 3.0
	var k := 1.0 - exp(-dt * 16.0)
	_near = _near.lerp(l, k)
	_far = _far.lerp(r, k)
	var look: Node2D = main.player.look
	if clay.state != CLAY.DONE and look.has_method("cupping"): look.cupping(position + _near, int(clay.push))
	elif clay.state != CLAY.DONE and look.has_method("hauling"): look.hauling(position + _near, 0.55 if clay.push < 0 else 0.3 if clay.push == 0 else 0.12)

## 满姨这会儿该是图里第几格：一直闭着眼；塌了睁一只眼，伸手，托住，放下，接着睡；转盘停了再睁开看看
func _sleeper() -> int:
	var u: float = clay.st
	match clay.state:
		CLAY.HELP: return 12 if u < 0.22 else 6 if u < 0.34 else 7 if u < 0.5 else 8 if u < 2.6 else 11
		CLAY.FALL: if not clay.taught: return 4 if u < 0.3 else 12
		CLAY.DONE: return 13 if u > WAKE and u < WAKE + 0.2 or u > 2.0 and u < 2.2 else 12 if u >= WAKE + 0.2 and u <= 2.0 else 0
		CLAY.PULL: if clay.falls == 1 and clay.part == 0 and u < 0.2: return 11
	return SLEEP[int(clay.all / 0.45) % 4]

func _pose(i: int) -> void:
	if not is_instance_valid(_helper): return
	_helper._jolt = [] if i < 0 else [[i, 99999]]
	_helper._jolt_t = 0.0

## 每一格只留最大的那一块，和身子不挨着的小点都去掉
static func _no_flies(tex: Texture2D, cell: Vector2i) -> Texture2D:
	if _clean.has(tex): return _clean[tex]
	var im := tex.get_image()
	if im.is_compressed(): im.decompress()
	im.convert(Image.FORMAT_RGBA8)
	for cy in im.get_height() / cell.y: for cx in im.get_width() / cell.x:
		var from := Vector2i(cx, cy) * cell
		var seen := {}
		var blobs: Array[Array] = []
		for y in cell.y: for x in cell.x:
			var at := from + Vector2i(x, y)
			if seen.has(at) or im.get_pixelv(at).a < 0.5: continue
			var blob := [at]
			seen[at] = true
			var i := 0
			while i < blob.size():
				for dy in range(-1, 2): for dx in range(-1, 2):
					var n: Vector2i = blob[i] + Vector2i(dx, dy)
					if not Rect2i(from, cell).has_point(n) or seen.has(n) or im.get_pixelv(n).a < 0.5: continue
					seen[n] = true
					blob.append(n)
				i += 1
			blobs.append(blob)
		blobs.sort_custom(func(a, b): return a.size() > b.size())
		for b in blobs.slice(1): for q: Vector2i in b: im.set_pixelv(q, Color(0, 0, 0, 0))
	_clean[tex] = ImageTexture.create_from_image(im)
	return _clean[tex]

func _exit_tree() -> void:
	if on and is_instance_valid(main) and is_instance_valid(main.player):
		if _walking > 0.0: main.player.lead = 0
		main.player.frozen = false

# ---------------------------------------------------------------- 声音、泥水
func _sound(n: String, loud: float) -> void:
	var path := "res://planets/audio/sfx/%s.wav" % n
	if DisplayServer.get_name() == "headless" or not ResourceLoader.exists(path): return
	var a := AudioStreamPlayer.new()
	a.stream = load(path)
	a.volume_db = loud
	add_child(a)
	a.play()
	a.finished.connect(a.queue_free)

func _shed(dt: float) -> void:
	var k: float = clampf(clay.spin / 1.7, 0.0, 1.0) if clay else 0.0
	if _done and clay: clay.step(0, dt)                          # 放她走了以后盘子还要转两下才停死
	if _hum:
		if k > 0.02 and not _hum.playing: _hum.play()
		elif k <= 0.02 and _hum.playing: _hum.stop()
		_hum.volume_db = -16.0 + linear_to_db(maxf(k, 0.0001))
		_hum.pitch_scale = clampf(0.6 + 0.4 * k, 0.6, 1.0)
	if on and clay.push != 0 and randf() < 10.0 * dt:
		var s := clay.shape()
		var j := mini(int(clay.hand * s.size()), s.size() - 1)
		_bits.append([WHEEL + Vector2(s[j].x - clay.push * s[j].y, -DISC - j), Vector2(-clay.push * randf_range(8, 30), randf_range(-34, -6)), 0.8])
	for b in _bits:
		b[1].y += 230.0 * dt
		b[0] += b[1] * dt
		b[2] -= dt
	_bits = _bits.filter(func(b): return b[2] > 0.0 and b[0].y < WHEEL.y)

# ---------------------------------------------------------------- 画
func _look() -> void:
	if clay:
		var rows := clay.shape()
		var m: ShaderMaterial = _pot.material
		m.set_shader_parameter("tall", rows.size())
		m.set_shader_parameter("turn", fposmod(clay.turn, 1.0))
		m.set_shader_parameter("mouth", clay.mouth())
		m.set_shader_parameter("hand", clay.hand * clay.tall if on and _walking == 0.0 and clay.state == CLAY.PULL else -1.0)
		m.set_shader_parameter("deep", 1.0 if clay.state != CLAY.DONE else maxf(0.6, 1.0 - clay.st * 0.3))
		m.set_shader_parameter("tone", Vector3(_tone.r, _tone.g, _tone.b))
		rows.resize(CLAY.ROWS)
		m.set_shader_parameter("rows", rows)
	for n: Node2D in [self, _pot, _fore]: n.queue_redraw()

func _draw() -> void:
	if _tex == null: return
	if clay and is_instance_valid(main.people.law):
		for id: String in SAMPLES:
			if id == _taken: continue
			var tex: Texture2D = main.people.law.icon(id)
			if not tex: continue
			var light := 1.0
			if on and clay.state == CLAY.DONE and id == ("jar" if roundi(clay.tall) > JAR else "clay_bowl"):
				# 满姨睁眼时，让要带走的那只烧好的成品亮一下。
				light += 0.8 * smoothstep(WAKE, WAKE + 0.4, clay.st) * (1.0 - smoothstep(1.8, OVER, clay.st))
			draw_texture(tex, SAMPLES[id] - Vector2(roundf(tex.get_width() / 2.0), tex.get_height()), Color(light, light, light))
	if on and _walking == 0.0 and clay.state != CLAY.DONE: _tube(self, _arm(), 0, 99)
	var i := int(fposmod(clay.turn if clay else 0.0, 1.0 / 6.0) * 6.0 * CELLS) % CELLS
	draw_texture_rect_region(_tex, Rect2(WHEEL - Vector2(23, 21), CELL), Rect2(Vector2(CELL.x * i, 0), CELL))

func _draw_fore() -> void:
	if on and _walking == 0.0 and clay.state == CLAY.PULL: _tube(_fore, _arm(), 30, 99)
	for b in _bits: _fore.draw_rect(Rect2((b[0] as Vector2).floor(), Vector2.ONE), WET)

## 远的那条触手：从大衣后头出来，贴着盘子从泥背后绕过去，在右边冒上来，尖儿往里卷，贴着泥。走低，才不会跟近的那条并排
func _arm() -> PackedVector2Array:
	var foot: Vector2 = main.player.feet() - position
	var from := foot + Vector2(6, -21)
	var o := PackedVector2Array()
	for i in 33: o.append(from.bezier_interpolate(from + Vector2(26, -3), _far + Vector2(9, 10), _far, i / 32.0))
	var e := _far
	for i in 5:
		var w := 0.4 + 0.42 * i
		e -= Vector2(sin(w), cos(w) * 0.7) * 0.9
		o.append(e)
	return o

## 一节一节画圆：先一圈暗边，再身子，左上亮一点
func _tube(to: CanvasItem, p: PackedVector2Array, a: int, z: int) -> void:
	for layer in 3:
		for i in range(a, mini(z, p.size())):
			var r := lerpf(3.6, 1.5, float(i) / p.size())
			var c: Color = [ARM[0], ARM[2], ARM[3]][layer]
			var at := p[i] + Vector2(0, [0.5, 0.0, -0.8][layer])
			_dot(to, at, r - [0.0, 0.7, 1.7][layer], c)

func _dot(to: CanvasItem, at: Vector2, r: float, c: Color) -> void:
	if r < 0.4: return
	for y in range(floori(at.y - r), ceili(at.y + r)):
		var d := r * r - pow(y + 0.5 - at.y, 2.0)
		if d <= 0.0: continue
		var x0 := roundf(at.x - sqrt(d))
		var x1 := roundf(at.x + sqrt(d))
		if x1 > x0: to.draw_rect(Rect2(x0, y, x1 - x0, 1), c)
