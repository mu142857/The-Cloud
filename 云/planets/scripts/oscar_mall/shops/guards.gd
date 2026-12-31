extends Node2D
## 商场保安：画里本来就站着的那五只犀牛由这里接过去画（crowd.gd 不再画他们），加上古董店那层来回走的一只。
## 他们只认手里看得见的赃物。没偷东西怎么走都不理；放进大衣以后也看不出来。
## 看见了：先停下来手搭凉棚看一两秒，还在他眼前才喊、才追。跑得比主角慢，只在自己那层平地上跑。
## 换一层，或者躲起来、站进人堆不动几秒，就跟丢，说一句，自己走回去。追上了：偷来的收走，人送到地铁口，东西摆上后门的失物台。
## 店、背包、打工开着，或者正在切场景，全停住。图是 tools/oscar_shops/guard.py 出的，位置和几秒在 data/oscar_mall_shops.json 的 rules。
const BOOK := preload("res://planets/scripts/oscar_mall/shops/book.gd")
const STASH := preload("res://planets/scripts/oscar_mall/shops/stash.gd")
const BOX := preload("res://planets/scripts/oscar_mall/shops/talk_box.gd")
const LIGHT := preload("res://planets/scripts/oscar_mall/folk.gdshader")
const WALK := 34.0                           # 平时走多快
const RUN := 122.0                           # 追起来多快。主角走 150，按着 Shift 跑 225
const PUSH := 190.0                          # 起跑、刹住：一秒加多少、减多少。块头大，起得慢，停也停不住
const BRAKE := 300.0
const DOUBT := 1.3                           # 起疑看多久
const REACH := 38.0                          # 隔一臂远就抓着了，两个人不叠在一起
const CLOSE := 48.0                          # 都追到这么近了再躲，不算
const FAR := 330.0                           # 跑出一屏，他也追不着
const TURN := 0.12
const TOP := 72.0                            # 说话的框离脚底多高
const DESK_LOOK := [3.6, 3.0]                # 失物台那只：盯着台子几秒，转过去看别处几秒
const STOW := [0.5, 0.55]                    # 站定多久开始藏，大衣全开以后再放多久

var mall: Node2D
var shops: Node
var list: Array[Dictionary] = []
var rules: Dictionary
var book: Dictionary                         # 图怎么裁：cell, rows, acts {动作: [第几行, 几格]}, step {走, 跑: 走几像素换一格}, stand
var held := ""                               # 手里抱着哪样，"" = 都在大衣里
var catching := {}                           # 正被抓着：{g, t, done}
var origin := Vector2.ZERO
var clock := 0.0
var box: Control
var _row: Array = []                         # 保安正在说的那句
var _who := {}
var _say_t := 0.0
var _lang := ""
var _calm := 0.0                             # 刚关上店、刚放出来：几秒里不起疑、不抓
var _hero_y := 0.0                           # 主角上一次踩着的是哪一层；爬着的时候是 INF
var _still := 0.0                            # 站着没动几秒
var _hid := 0.0                              # 躲着、混在人堆里几秒
var _bare := false                           # 当着他的面躲的，不算
var _in := 0.0                               # 大衣开着，往里放了几秒
var _got := 9.0                              # 刚从台子上拿起来几秒
var _hand := Vector2.INF                     # 东西这会儿画在哪（底边正中）
var _crowd := []                             # 站着的路人：[x, 脚底]
var _goods := Sprite2D.new()
var _pics := {}                              # 东西 → [图, 裁哪一块]
var _sheet: Texture2D
var _desk: Texture2D
var _steps := AudioStreamPlayer.new()


func build(m: Node2D, s: Node) -> void:
	name = "保安"
	mall = m
	shops = s
	rules = BOOK.all().rules
	book = BOOK.all().cast.guard
	z_index = m.area.chen_z - 5
	var paint := ShaderMaterial.new()
	paint.shader = LIGHT
	paint.set_shader_parameter("warm", Color(str(m.facts.glow.warm)))
	material = paint
	_sheet = BOOK.pic(BOOK.ART + "保安.png")
	_desk = BOOK.pic(BOOK.ART + "失物台.png")
	_goods.z_as_relative = false
	_goods.z_index = m.area.chen_z + 1
	_goods.centered = false
	_goods.region_enabled = true
	_goods.modulate = m.NIGHT
	_goods.hide()
	add_child(_goods)
	_steps.bus = "SFX"
	_steps.stream = load("res://audio/sfx/thud.wav")
	add_child(_steps)
	box = BOX.new()
	s._on_top(box)
	for i in (rules.guards as Array).size():
		var at: Array = rules.guards[i]
		_enlist(Vector2(at[0], at[1]), rules.beats[i], _take_over(at))
	for p: Array in rules.patrol:
		var g := _enlist(Vector2(p[0], p[2]), rules.beats[1], 1.0)
		g.round = [float(p[0]), float(p[1])]
		g.st = "patrol"
		g.x = lerpf(p[0], p[1], 0.7)
	for one: Array in m.crowd.spec.stand:
		if int(one[4]) == 0:
			_crowd.append([float(one[1]), float(one[2])])
	_hero_y = m.player.position.y


## 画里站在这儿的那只，从路人里拿掉，不然一处站两只。返回他原来朝哪边
func _take_over(at: Array) -> float:
	var all: Array = mall.crowd.spec.stand
	for i in all.size():
		if int(all[i][1]) == int(at[0]) and int(all[i][2]) == int(at[1]):
			var face := float(all[i][3])
			all.remove_at(i)
			return face
	return -1.0


func _enlist(home: Vector2, beat: Array, face: float) -> Dictionary:
	var g := {"home": home, "side": face, "beat": beat, "round": [], "desk": home == Vector2(4120, 1590), "x": home.x, "y": home.y, "face": face, "want": face, "turn": 0.0,
		"st": "post", "t": 0.0, "v": 0.0, "ran": 0.0, "off": 0.0, "calm": 0.0, "left": 0.0, "foot": -1, "sure": false}
	list.append(g)
	return g


## 换场景、坐地铁：人和框都跟着没，手里的东西下回算在大衣里
func _exit_tree() -> void:
	if is_instance_valid(box):
		box.queue_free()


# ---------------------------------------------------------------- 给 shops.gd 用的
## 刚得手：手上抱着最贵的那样，别的直接进大衣
func hold(took: Array) -> void:
	held = STASH.dearest(took + ([held] if held != "" else []))
	_still = 0.0
	_in = 0.0


func hunting() -> bool:
	return not catching.is_empty() or list.any(func(g: Dictionary) -> bool: return g.st in ["shout", "chase"])


func at_desk() -> bool:
	var p: Node2D = mall.player
	return absf(p.position.x - float(rules.lost_desk[0])) < 32.0 and absf(p.position.y - float(rules.lost_desk[1])) < 6.0


## 从台子上拿一样，贵的先拿。他正看着的时候伸手，当场就喊
func take() -> void:
	if STASH.lost.is_empty() or _got < 0.4:
		return
	var id: String = STASH.dearest(STASH.lost.keys())
	STASH.reclaim(id)
	hold([id])
	_got = 0.0
	mall.player.facing = 1 if float(rules.lost_desk[0]) >= mall.player.position.x else -1
	mall.player.consume_interaction()
	shops._sound("res://audio/sfx/pickup.wav")
	for g in list:
		if g.st in ["post", "patrol", "back"] and _sees(g):
			_to(g, "shout")


func rest() -> void:
	_calm = 0.8


## 自测用：手里空着，人人回到自己的位置
func reset() -> void:
	held = ""
	_say_t = 0.0
	for g in list:
		g.x = g.home.x
		g.y = g.home.y
		g.face = g.side
		g.want = g.side
		g.turn = 0.0
		g.calm = 0.0
		_home(g)


# ---------------------------------------------------------------- 每个物理帧
func _physics_process(dt: float) -> void:
	_carry(dt)
	if shops.open or mall.bag.shown or mall.busy and (catching.is_empty() or catching.free):
		return
	_calm = maxf(_calm - dt, 0.0)
	_say_t = maxf(_say_t - dt, 0.0)
	if not catching.is_empty():
		_catch(dt)
	_watch(dt)
	for g in list:
		_tick(g, dt)


## 主角站在哪层、动没动、藏好没有
func _watch(dt: float) -> void:
	var p: Node2D = mall.player
	match p.state:
		"ground": _hero_y = p.position.y
		"climb": _hero_y = INF
	var calm: bool = p.state == "ground" and p.axis() == 0 and absf(p.velocity.x) < 6.0
	if not calm or not (p.look.disguised() or _in_crowd()):
		_hid = 0.0
		_bare = false
		return
	if _hid == 0.0:
		_bare = list.any(func(g: Dictionary) -> bool: return g.st == "chase" and _same(g) and absf(p.position.x - g.x) < CLOSE)
	_hid += dt


func _in_crowd() -> bool:
	var p: Node2D = mall.player
	return _crowd.any(func(c: Array) -> bool: return absf(c[0] - p.position.x) < float(rules.blend) and absf(c[1] - p.position.y) < 8.0)


func _same(g: Dictionary) -> bool:
	return absf(_hero_y - g.y) < 14.0


func _showing() -> bool:
	return held != "" and not mall.player.look.disguised()


## 手里的东西在他眼前：同一层、在他脸朝的那边、不太远
func _sees(g: Dictionary) -> bool:
	var gap: float = mall.player.position.x - g.x
	return _showing() and _calm <= 0.0 and _same(g) and gap * g.face > -6.0 and absf(gap) < float(rules.see)


func _to(g: Dictionary, st: String) -> void:
	g.st = st
	g.t = 0.0
	g.off = 0.0
	g.sure = false
	match st:
		"shout":
			g.v = 0.0
			_look_at(g, mall.player.position.x)
			_speak(g, "see", 2.0)
		"lost": _speak(g, "lost", 2.8)


func _look_at(g: Dictionary, x: float) -> void:
	if absf(x - g.x) > 2.0:
		_face(g, signf(x - g.x))


func _face(g: Dictionary, way: float) -> void:
	if g.want == way:
		return
	g.want = way
	g.turn = TURN


func _tick(g: Dictionary, dt: float) -> void:
	g.t += dt
	g.calm = maxf(g.calm - dt, 0.0)
	if g.turn > 0.0:                         # 转身当中有一格正脸，脚不动
		g.turn -= dt
		if g.turn <= 0.0:
			g.face = g.want
		if g.v == 0.0:
			return
	var p: Node2D = mall.player
	var gap: float = p.position.x - g.x
	match g.st:
		"post":
			var away: bool = g.desk and fposmod(clock, DESK_LOOK[0] + DESK_LOOK[1]) > DESK_LOOK[0]
			_face(g, -g.side if away else g.side)
			_notice(g)
		"back":
			if _stroll(g, g.home.x, dt):
				_to(g, "post")
			else:
				_notice(g)
		"patrol":
			var end: float = g.round[1] if g.want > 0.0 else g.round[0]
			if g.off > 0.0:                      # 到头了站一会儿
				g.off -= dt
				if g.off <= 0.0:
					_face(g, -g.want)
			elif _stroll(g, end, dt):
				g.off = 2.6
			_notice(g)
		"doubt":
			g.v = 0.0
			if _same(g) and _showing():
				_look_at(g, p.position.x)
			if _still >= STOW[0] and _sees(g):   # 当着他的面往大衣里塞，更坐实了
				g.sure = true
			if g.t >= DOUBT:
				if _sees(g) or g.sure and _same(g):
					_to(g, "shout")
				elif g.t >= DOUBT + 0.7:         # 没东西了，算了
					_home(g)
		"shout":
			if g.t >= 0.6:
				_to(g, "chase")
		"chase":
			_chase(g, gap, dt)
		"lost":
			_slide(g, dt)
			if g.v == 0.0 and g.t > 1.5 and g.t - dt <= 1.5:
				_face(g, -g.want)                # 回头再找一眼
			if g.t >= 3.0:
				g.calm = 2.0
				_home(g)
		"leave":                                 # 送完人往里走，走到看不见了才回自己那层
			if g.home.y == g.y:                  # 本来就是地铁厅那只
				_home(g)
				return
			_stroll(g, 748.0, dt)
			if not _seen(Vector2(g.x, g.y)) and not _seen(g.home):
				g.x = g.home.x
				g.y = g.home.y
				g.face = g.side
				g.want = g.side
				_home(g)


func _notice(g: Dictionary) -> void:
	if g.calm <= 0.0 and g.turn <= 0.0 and _sees(g):
		_to(g, "doubt")


func _home(g: Dictionary) -> void:
	g.v = 0.0
	g.left = 0.0
	_to(g, "patrol" if g.round else "back")


## 走到 x。步子按还剩多远倒着数，到的那一步正好两脚着地。到了返回真
func _stroll(g: Dictionary, x: float, dt: float) -> bool:
	var gap := x - float(g.x)
	if absf(gap) < 0.5:
		g.x = x
		g.v = 0.0
		return true
	if signf(gap) != g.want:
		_face(g, signf(gap))
	if g.turn > 0.0:
		return false
	g.v = WALK * signf(gap)
	g.x += clampf(g.v * dt, -absf(gap), absf(gap))
	g.left = absf(x - g.x)
	return false


## 停不住：往前滑一截
func _slide(g: Dictionary, dt: float) -> void:
	g.v = move_toward(g.v, 0.0, BRAKE * dt)
	g.x = clampf(g.x + g.v * dt, g.beat[0], g.beat[1])


func _chase(g: Dictionary, gap: float, dt: float) -> void:
	var hidden: bool = _hid > 0.2 and not _bare
	if hidden and _hid >= float(rules.lose):
		_to(g, "lost")
		return
	var stuck: bool = gap > 0.0 and g.x >= g.beat[1] - 1.0 or gap < 0.0 and g.x <= g.beat[0] + 1.0
	if not _same(g) or absf(gap) > FAR or stuck and absf(gap) > REACH:
		g.off += dt
		if g.off >= (0.7 if not _same(g) else 1.4):
			_to(g, "lost")
			return
	else:
		g.off = 0.0
	if not hidden and _calm <= 0.0 and catching.is_empty() and _same(g) and absf(gap) < REACH and mall.player.state == "ground":
		_grab(g)
		return
	if _lost_him(g, gap):                    # 人呢？刹住，手搭起来找
		_slide(g, dt)
		return
	_look_at(g, mall.player.position.x)
	var was: float = g.x
	g.v = move_toward(g.v, RUN * signf(gap), PUSH * dt)
	g.x = clampf(g.x + g.v * dt, g.beat[0], g.beat[1])
	if g.x == was:
		g.v = 0.0
	g.ran += absf(g.x - was)
	var foot := int(g.ran / float(book.step["跑"])) % 10 / 5      # 一圈两步，每步落地响一声
	if foot != g.foot:
		g.foot = foot
		var far := absf(g.x - origin.x - 240.0)
		_steps.volume_db = -15.0 - far / 24.0
		_steps.pitch_scale = 0.82 if foot == 0 else 0.9
		_steps.play()


## 追到跟前人不见了，或者人上了别的层
func _lost_him(g: Dictionary, gap: float) -> bool:
	return not _same(g) or _hid > 0.2 and not _bare and absf(gap) < CLOSE + 26.0


# ---------------------------------------------------------------- 抓到
func _grab(g: Dictionary) -> void:
	var p: Node2D = mall.player
	catching = {"g": g, "t": 0.0, "done": false, "free": false}
	mall.busy = true
	p.look.cancel_hide()
	p.locked = false
	p.velocity = Vector2.ZERO
	p.sim = {}
	p.sim_on = true
	g.v = 0.0
	g.st = "grab"
	g.t = 0.0
	_look_at(g, p.position.x)
	p.facing = 1 if g.x > p.position.x else -1
	for other in list:                       # 别的几只散了
		if not is_same(other, g) and other.st in ["doubt", "shout", "chase"]:
			_home(other)
	_speak(g, "caught", 2.0)
	shops._sound("res://audio/sfx/pat.wav")


func _catch(dt: float) -> void:
	var g: Dictionary = catching.g
	var p: Node2D = mall.player
	catching.t += dt
	var t: float = catching.t
	if t < 0.3:                              # 追过头了、贴太近了，退到一臂远
		g.x = clampf(move_toward(g.x, p.position.x - REACH * g.want, 160.0 * dt), g.beat[0], g.beat[1])
	if not catching.done:
		mall.fade.modulate.a = smoothstep(1.7, 2.1, t)
		if t < 2.15:
			return
		catching.done = true
		held = ""
		STASH.seize()
		p.place(Vector2(rules.metro[0], rules.metro[1] - 1.0))
		p.facing = 1
		_hero_y = float(rules.metro[1])
		g.x = float(rules.metro[0]) + 46.0
		g.y = float(rules.metro[1])
		g.face = -1.0
		g.want = -1.0
		g.turn = 0.0
		g.st = "door"
		g.t = 0.0
		_speak(g, "door", 2.8)
		mall.snap_cam()
		return
	mall.fade.modulate.a = 1.0 - smoothstep(2.2, 2.65, t)
	if t >= 2.7 and not catching.free:           # 画面亮起来就能走，不用听他说完
		catching.free = true
		p.sim_on = false
		mall.busy = false
	if t >= 5.0:
		mall.fade.modulate.a = 0.0
		catching = {}
		_to(g, "leave")


# ---------------------------------------------------------------- 手里那样
func _carry(dt: float) -> void:
	var p: Node2D = mall.player
	if held != "" and not STASH.stolen.has(held):      # 卖掉了
		held = ""
	_got += dt
	if held == "":
		_still = 0.0
		return
	if p.look.disguised():                   # 缩起来，东西也裹在里头
		_still = 0.0
		return
	if not catching.is_empty() and catching.t > 0.35:      # 已经到保安手上了
		return
	var calm: bool = p.state == "ground" and p.axis() == 0 and absf(p.velocity.x) < 6.0 and not p.locked and not p.sim_on and not shops.open and not mall.bag.shown and not mall.busy
	_still = _still + dt if calm else 0.0
	if _still < STOW[0]:
		_in = 0.0
		if _got < 0.2:
			p.look.carrying("take", _got)
		else:
			p.look.carrying("hold")
		return
	p.look.show_coat(p.facing)
	if p.look.coat_open() >= 1.0:
		_in += dt
	if _in >= STOW[1] or _still > 2.5:
		held = ""
		shops._sound("res://audio/sfx/pat.wav")


## 东西画在哪：端着就在两只手上，往大衣里放就从手上移到里子上
func _place_goods(dt: float) -> void:
	var look: Node2D = mall.player.look
	_goods.visible = _showing()
	if not _goods.visible:
		_hand = Vector2.INF
		return
	var q := _pic(held)
	var size: Vector2 = q[1].size
	if not catching.is_empty() and catching.t > 0.35:    # 到他手上了
		var g: Dictionary = catching.g
		var to := Vector2(g.x + 17.0 * g.face, g.y - 23.0)      # 夺过去，收到怀里
		_hand = _hand.lerp(to, 1.0 - exp(-dt * 9.0)) if _hand != Vector2.INF else to
	elif _in > 0.0:
		var pocket: Rect2 = look.coat_boxes()[1 if mall.player.facing > 0 else 0]
		_hand = _hand.lerp(Vector2(pocket.get_center().x, pocket.end.y - 1.0), 1.0 - exp(-dt * 16.0))
	else:
		var at: Vector2 = look.bowl_at()
		if at != Vector2.INF:
			_hand = at + Vector2(0.5, 4.0)
		elif _hand == Vector2.INF:
			_goods.visible = false
			return
	_goods.texture = q[0]
	_goods.region_rect = q[1]
	_goods.flip_h = mall.player.facing < 0
	_goods.position = (_hand - Vector2(size.x / 2.0, size.y)).round()


func _pic(id: String) -> Array:
	if not _pics.has(id):
		var t: Texture2D = BOOK.pic(BOOK.BAG + id + ".png")
		_pics[id] = [t, Rect2(t.get_image().get_used_rect())]
	return _pics[id]


# ---------------------------------------------------------------- 说话
func _speak(g: Dictionary, what: String, sec: float) -> void:
	_who = g
	_row = BOOK.all().guard[what]
	_say_t = sec
	_lang = I18n.lang
	box.speak("")
	box.speak(BOOK.line(_row))


# ---------------------------------------------------------------- 画
func sync(o: Vector2, t: float, dt: float) -> void:
	origin = o
	clock = t
	_place_goods(dt)
	box.visible = _say_t > 0.0 and not shops.open and not mall.bag.shown and _seen(Vector2(_who.x, _who.y))
	if box.visible:
		if _lang != I18n.lang:
			_lang = I18n.lang
			box.speak(BOOK.line(_row))
			box.finish()
		box.head = Vector2(_who.x, _who.y - TOP) - o
	queue_redraw()


func _seen(at: Vector2) -> bool:
	return at.x > origin.x - 50.0 and at.x < origin.x + 530.0 and at.y > origin.y - 4.0 and at.y < origin.y + 366.0


## 这会儿放哪一格：[动作, 第几格]
func _cell(g: Dictionary) -> Array:
	if g.turn > 0.0:
		return ["转", 0]
	var t: float = g.t
	var breath := int(fposmod(clock * 0.27 * (1.0 + fposmod(g.home.x * 0.13, 0.4)) + g.home.x * 0.37, 1.0) * 8.0)
	match g.st:
		"doubt": return ["疑", _in_out(t, 4, 4, 0.1, 0.2)]
		"shout": return ["喊", _in_out(t, 2, 2, 0.1, 0.15)]
		"grab": return ["抓", mini(int(t / 0.1), 4)]
		"door": return ["请", mini(int(t / 0.12), 3)] if t < 2.2 else ["站", breath]
		"lost":
			if g.v != 0.0:
				return ["抓", 0]                     # 往后仰着刹
			return ["丢", _in_out(t, 2, 4, 0.12, 0.2)]
		"chase":
			if not _lost_him(g, mall.player.position.x - g.x):
				return ["跑", int(g.ran / float(book.step["跑"])) % 10]
			return ["抓", 0] if absf(g.v) > 8.0 else ["疑", 4 + int(clock / 0.2) % 4]
	if g.v != 0.0:
		return ["走", posmod(int(book.stand) - int(ceilf(g.left / float(book.step["走"]))), 12)]
	return ["站", breath]


## 前 a 格放一遍，后 b 格来回放
func _in_out(t: float, a: int, b: int, quick: float, slow: float) -> int:
	return int(t / quick) if t < a * quick else a + int((t - a * quick) / slow) % b


func _draw() -> void:
	var desk := Vector2(rules.lost_desk[0], rules.lost_desk[1])
	if _seen(desk):
		_lost_and_found(desk)
	var size := Vector2(book.cell[0], book.cell[1])
	for g in list:
		if not _seen(Vector2(g.x, g.y)):
			continue
		var c := _cell(g)
		var side: float = mall.crowd._side(g.x, g.y)
		if g.face < 0.0:
			side = 1.0 - side
		draw_set_transform(Vector2(roundf(g.x), g.y + 1.0), 0.0, Vector2(g.face, 1.0))
		draw_texture_rect_region(_sheet, Rect2(-size.x / 2.0, -size.y, size.x, size.y), Rect2(Vector2(c[1], book.acts[c[0]][0]) * size, size), Color(side, 1, 0.5 + mall.crowd.warmth(mall.facts.glow, g.x, g.y) * g.face))
	draw_set_transform(Vector2.ZERO)


## 失物台：收走的东西从左往右摆，右头留给登记簿。多了就叠着放
func _lost_and_found(at: Vector2) -> void:
	var a := (at - Vector2(_desk.get_width() / 2.0, _desk.get_height() - 1.0)).round()
	draw_texture(_desk, a, Color(0, 0, 1))
	var things := []
	for id: String in STASH.lost:
		for i in int(STASH.lost[id]):
			things.append(id)
	things = things.slice(0, 7)
	var gap := 0.0 if things.size() < 2 else minf(20.0, 32.0 / (things.size() - 1))
	for i in things.size():
		var q := _pic(things[i])
		var r: Rect2 = q[1]
		draw_texture_rect_region(q[0], Rect2(a + Vector2(roundf(14.0 + i * gap - r.size.x / 2.0), 31.0 - r.size.y), r.size), r, Color(0, 0, 1))
