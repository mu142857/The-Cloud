extends Node2D
## 老瘪棚里挂着的铜铃，下午和傍晚；晌午要先把咚伯叫起来敲鼓，他才进棚（noodle.gd）。他背对着门理货，不回头，只听。鼓楼敲鼓的那一下铃响他听不出来，跟着鼓一下一下把绳松开。
## 鼓：一回三下，第三下最重，拍子和声音都归 drum.gd。每一下棚顶掉灰，挂着的锅和铃跟着颤。
## 按 E 离鼓点 SLACK 秒以内：绳结松了 → 铃滑下来一截 → 抱走。一下只能按一次，再按就响；做到哪步停在哪步，走开了、换了图、读了档，回来都接着做。
## 头一下以前 LEAD 秒，咚伯往后抡槌子，梁先吃一下劲：铃右边那条缝漏一小股灰，锅微微抖。这时按 E 只是把触手先搭到绳上，不响，等鼓落下来再按；搭上了又乱按，照样响。响过一声，他竖着耳朵听的那两秒里踩中了也不松绳。乱按能过几成算在 tools/junk_bell_players.py。
## 没按中：铃响，他停下手听 LISTEN 秒。这中间再响一声，他把铃摘下来抱着，听 HUG 秒，没动静了自己又挂回去，绳多绕一道（松了两道的退回一道）。不用出门。
## 连着错两回，后面的灰掉得大些，锅也晃得大些，直到按中。
## 拿到了：存档记 robbed_laobie。他把挂着的挨个摇一遍。下回挂出来的那只铃里塞了布，不响，随时能拿。
## 老瘪的新图（listen 听、grab 摘下抱住、check 挨个摇）有了自己会用上，没有就拿旧动作凑。grab 里抱着的铃画在他身上，json 的 pluck = 第几格手碰到铃，那以前铃还挂着。
## 图是 tools/junk_make.py 出的。main.gd 的 load_area() 里建，没有老瘪那块的地图自己走掉。坐标是 sand_ji_x3 里的。

const LOOP := preload("res://planets/art/newlook/junk/活结.png")
const PIXEL_TURN := preload("res://planets/scripts/pixel_turn.gd")
const KIT := "res://planets/art/newlook/junk/"
const BLOCK := "sand_ji_x3"
const HOUSE := "sand_ji_x3/bie"
const WHO := "laobie"
const WHAT := "copper_bell"
const FLAG := "robbed_laobie"
const KNOTS := "bell_knots"              # memory 里记松了几道，跟包一起存
const BEAT := preload("res://planets/scripts/drum.gd")
const HITS := BEAT.HITS                  # 鼓的拍子、声音都在 drum.gd
const ROUND := BEAT.ROUND
const SLACK := 0.22
const LEAD := 1.6                        # 头一下以前几秒，梁先响一声
const LISTEN := 2.0
const PERK := 0.2                        # 触角弹开要这么久，这是给她的信号。还没弹开就又按的不算
const REACH := Vector2(799.0, 842.0)      # 从门边也够得到，能看清听声的老瘪
const AWAY := 17.0                       # 铃在帽檐外，伸手正好够到
const FLOOR := 538.0
const BEAM := 459.0                      # 梁底
const BELL_X := 819.0
const PAN_X := 797.0                    # 别挪：check 那段他伸手正好拨到这儿
const SEAT := Vector2(776, 528)           # 他的坐垫，左上角。四格，他坐着压扁，走了慢慢鼓回来
const SEAT_X := 792.0
const CORD := 18                         # 铃的绳多长
const CRACKS := [763.0, 784.0, 809.0, 833.0, 858.0]      # 梁上漏灰的缝
const SLIP := [0.0, 2.0, 6.0]            # 一道一道放长
const ROPE := Color8(132, 98, 72)
const GLEAM := Color8(255, 231, 157)
var _stand := BELL_X - AWAY
var _slow := false                       # 一碗热面换来的慢拍，每回只敲第一下
var _slip_time := 9.0

const HUG := 2.1                         # 摘铃到往回挂，几秒（摘 1.3，抱着听 0.8）

enum { HANG, GRAB, LAP, GONE, BACK }

var area: Node2D
var main: Node
var state := HANG
var done := 0                            # 松了几道
var _t := 0.0                            # 这个 state 多久了
var _ear := 0.0                          # 他还要听几秒
var _wrong := 0                          # 连着错了几回
var _beat := 2.5
var _rested := false                     # 这一轮已经先搭过手了
var _used := -1.0                        # 这一下鼓已经算过了
var _left := true                        # 她出过门了
var _stuffed := false
var _shuffle := 0.0                       # 按下去以后还挪几秒
var _full := 0.0
var _man: Node2D
var _on_man: Node2D                      # 他手里、腿上的铃，跟着他走
var _bell := Vector2.ZERO                # 摆到哪，摆多快
var _pan := Vector2.ZERO
var _slid := 0.0
var _fly := 9.0
var _bumped := false                     # 这一跳顶着过东西了
var _by := Vector2.ZERO                  # 她上一帧在锅、铃的哪一边
var _dust: Node2D
var _plump := 3.0                        # 坐垫鼓到第几格
var _grains: Array[Dictionary] = []
var _pics := {}

func _ready() -> void:
	area = get_parent() as Node2D
	main = area.main
	if area.town == null or not area.town.houses.has(HOUSE) or not ["铜铃", "铜铃_塞布", "锅"].all(func(n: String) -> bool: return ResourceLoader.exists(KIT + n + ".png")):
		queue_free()
		return
	name = "老瘪的铃"
	for n: String in ["铜铃", "铜铃_塞布", "锅"]: _pics[n] = load(KIT + n + ".png")
	for n: String in ["空绳头", "坐垫"]: _pics[n] = load(KIT + n + ".png") if ResourceLoader.exists(KIT + n + ".png") else null
	position = main.people.corner(BLOCK)
	z_index = int(area.chen_z) - int(area.town.Z.player) + int(area.town.Z.in_prop)
	draw.connect(_draw_all)
	_dust = Node2D.new()
	_dust.z_index = 1                       # 和人同一层，还在前墙后头
	_dust.draw.connect(_draw_dust)
	add_child(_dust)
	_stuffed = main.flag(FLAG)
	done = clampi(int(main.memory.get(KNOTS, 0)), 0, 2)      # 上回松到哪一道，换过图、读过档也接着
	_slid = float(SLIP[done])

# ---------------------------------------------------------------- 按键
func _stock() -> int:
	return int(main.people.law.eco.has(WHO).stock.get(WHAT, 0))

func _hangs() -> bool:
	return state == HANG and _here() and _stock() > 0

func _here() -> bool:
	return is_instance_valid(_man) and not _man.is_queued_for_deletion()

func near() -> bool:
	if _pics.is_empty() or not area.town.inside(HOUSE) or main.busy or not _hangs(): return false
	if area.town.houses[HOUSE].open < 0.95: return false  # 进门那次 E 不算拉铃
	var p: CharacterBody2D = main.player
	if p.state != "ground" or p.locked or p.frozen or p.stun > 0.0: return false
	var f: Vector2 = p.feet() - position
	return f.x >= REACH.x and f.x <= REACH.y and absf(f.y - FLOOR) < 8.0

func focus_rect() -> Rect2:
	# 手指点绳结、铃口都可以。框不追着摆动，按下松开之间不会脱手。
	return Rect2(position + Vector2(BELL_X - 12, BEAM), Vector2(25, 39))

func hints() -> PackedStringArray:
	return PackedStringArray([main.word("bag_full" if _full > 0.0 else "hint_bell_take" if _stuffed or done >= 2 else "hint_bell")]) if near() else PackedStringArray()

## 离 t 最近的那一下鼓
static func nearest(t: float) -> float:
	var best := -1.0
	for h: float in HITS: if best < 0.0 or apart(t, h) < apart(t, best): best = h
	return best

static func apart(a: float, b: float) -> float:
	var d := fposmod(a - b, ROUND)
	return minf(d, ROUND - d)

func _press() -> void:
	if _ear > LISTEN - PERK: return
	var look: Node = main.player.look
	var h: float = HITS[0] if _slow else nearest(_beat)
	var last := _stuffed or done >= 2 and _ear <= 0.0 and h != _used and apart(_beat, h) <= SLACK
	main.player.facing = -1 if main.player.feet().x - position.x >= BELL_X else 1
	_stand = BELL_X - AWAY * main.player.facing
	_shuffle = 0.4
	if look.has_method("reach_up"): look.reach_up(position + _bell_at() + Vector2(0, 6), 0.3 if last else 1.7)      # 停在上头，再叫一次就是拽一下
	if _stuffed:
		_take()
		return
	if apart(_beat, h) > SLACK:
		if _coming() and not _rested:        # 鼓就要下来了，触手先搭上去。只有头一下不算错
			_rested = true
			_bell.y += 0.25
		else: _ring()
		return
	if h == _used: return _ring()           # 同一下鼓里又按：乱按的，响了
	_used = h
	if _ear > 0.0:                          # 他竖着耳朵呢：鼓盖得住声音，绳子可不敢松
		_bell.y += 0.25
		return
	_wrong = 0
	if done >= 2: _take()
	else:
		_slip_time = 0.0
		_untie(done + 1)
		_bell.y += 0.8

## 梁吃着劲，头一下还没落下来
func _coming() -> bool:
	return fposmod(HITS[0] - _beat, ROUND) <= LEAD

## 没伸手，帽子碰着了。走过去：锅和铃轻轻晃，不响。跳起来顶：锅哐一声；铃真的响，他停下来听。他正听着的时候再顶，铃只晃，不算又响一回
func _head() -> void:
	var p: CharacterBody2D = main.player
	var x: float = p.feet().x - position.x
	var was: Vector2 = _by
	_by = Vector2(signf(x - PAN_X), signf(x - BELL_X))
	if p.carried or p.frozen or not area.town.inside(HOUSE): return
	var way: float = 1.0 if p.velocity.x >= 0.0 else -1.0
	if p.state != "air":
		_bumped = false
		if absf(p.velocity.x) < 20.0: return
		if was.x * _by.x < 0.0: _pan.y += 1.6 * way
		if was.y * _by.y < 0.0: _bell.y += 1.3 * way
		return
	if _bumped or p.velocity.y > 0.0: return
	if absf(x - PAN_X) < 9.0:
		_bumped = true
		_pan.y += 3.0 * way
		main.people.law.sfx("lid_clink")
	elif _hangs() and absf(x - BELL_X) < 9.0:
		_bumped = true
		if _stuffed or _ear > 0.0: _bell.y += 2.4 * way
		else: _ring()

func _untie(n: int) -> void:
	done = n
	if n > 0: main.memory[KNOTS] = n
	else: main.memory.erase(KNOTS)
	main.save_soon()

func _ring() -> void:
	var law: Node = main.people.law
	law.sfx("clay_bell")
	_bell.y += 3.0 if _bell.x <= 0.0 else -3.0
	_wrong += 1
	# 碰响时只短短拽一下。他来抢就松开，跳起来碰铃不伸手。
	if _shuffle > 0.0 and main.player.look.has_method("reach_up"):
		main.player.look.reach_up(position + _bell_at() + Vector2(0, 6) if _ear <= 0.0 else Vector2.INF, 0.34)
	_shuffle = 0.0
	if _ear <= 0.0:
		_ear = LISTEN
		_let()
		if _can("listen"): _man.lead("listen", int(_man.spec.facing))
		else: _man.startle([[2, int(LISTEN * 10.0)]], 0.0)       # 停下手，不动
		return
	_ear = 0.0
	_go(GRAB)
	_let()
	if _can("grab"):
		_man.lead("grab", 1)                              # 铃在他右边
		return
	_man.facing = 1
	_man.startle([[1, 3], [13, 4], [12, 4], [0, 6]], 0.0)

func _take() -> void:
	var law: Node = main.people.law
	if not law.eco.steal(WHO, WHAT).ok:
		_full = 2.0
		return
	law.sfx("pickup")
	main.memory.erase(KNOTS)                    # 拿走了；done 留着，等她出门再归位
	_fly = 0.0
	_ear = 0.0
	_go(GONE)
	if _stuffed: main.open_up("bell_stuffed")      # 大耳朵那儿读：这只要先抽掉布才响
	elif not main.flag(FLAG): main.open_up(FLAG)
	else: main.save_game()

func _go(s: int) -> void:
	state = s
	_t = 0.0

func _can(anim: String) -> bool:
	return _here() and _man.look.book.anims.has(anim)

## 摘铃的新图里，手还没碰到铃；往回挂的时候，手已经松开了
func _reaching() -> bool:
	if not _can("grab"): return false
	return state == GRAB and _t < _pluck() or state == BACK and _t >= _man.look.length("grab") - _pluck()

func _pluck() -> float:
	return float(_man.look.book.get("pluck", 5)) * 0.1

## 抱着听了一会儿，没动静：倒着放一遍，挂回梁上
func _put_back(dt: float) -> void:
	var hooked: float = _man.look.length("grab") - _pluck()
	if _t >= hooked and _t - dt < hooked:
		main.people.law.sfx("lid_clink")
		_bell = Vector2(0.0, 1.6)
	if _t < _man.look.length("grab"): return
	_let()
	_go(HANG)

## 他接着理自己的货
func _let() -> void:
	if not _here(): return
	_man.led = {}
	_man._jolt = []
	_man.facing = int(_man.spec.get("facing", 1))
	_man._next(_man.IDLE)

# ---------------------------------------------------------------- 每帧
## 他一起身，坐垫鼓回来，草席那样窸窣一下，很轻
func _puff() -> void:
	_soft("lift_mat", -24.0, 0.8)

func _soft(n: String, db: float, pitch: float) -> void:
	if DisplayServer.get_name() == "headless": return
	var a: AudioStreamPlayer = AudioStreamPlayer.new()
	a.stream = load("res://planets/audio/sfx/%s.wav" % n)
	a.volume_db = db
	a.pitch_scale = pitch
	add_child(a)
	a.play()
	a.finished.connect(a.queue_free)

func _physics_process(dt: float) -> void:
	if _pics.is_empty(): return
	_find()
	_count(dt)
	var h: Dictionary = area.town.houses[HOUSE]
	var seated: bool = _here() and absf(_man.position.x - position.x - SEAT_X) < 6.0
	if not area.town.inside(HOUSE) and float(h.open) <= 0.01:      # 门关严了：里头的事归位，没人看见
		_plump = 0.0 if seated else 3.0
		if not _left: _tidy()
		return
	_left = false
	if not seated and _plump == 0.0: _puff()
	_plump = move_toward(_plump, 0.0 if seated else 3.0, dt * (20.0 if seated else 1.5 + 2.0 * (3.0 - _plump)))
	_t += dt
	if _ear > 0.0 and _ear <= dt and _can("listen"): _let()      # 听完了，接着理货
	_ear = maxf(_ear - dt, 0.0)
	_full = maxf(_full - dt, 0.0)
	_fly += dt
	_slip_time += dt
	_slid = move_toward(_slid, float(SLIP[done]), dt * 20.0)
	_bell = _swing(_bell, 8.2, 1.5, dt)
	_pan = _swing(_pan, 10.0, 2.0, dt)
	_fall(dt)
	if near() and main.player.tapped("interact"): _press()
	_head()
	_shuffle = maxf(_shuffle - dt, 0.0)
	if _shuffle > 0.0 and main.player.state == "ground" and main.player.axis() == 0 and not main.player.locked and not main.player.frozen:
		main.player.position.x = move_toward(main.player.position.x, position.x + _stand, 58.0 * dt)
	match state:
		GRAB:
			if _t >= 1.7 and not _can("grab"):
				_let()
				_untie(maxi(done - 1, 0))
				_go(LAP)
			elif _can("grab"):
				if _t >= _pluck() and _t - dt < _pluck(): _untie(maxi(done - 1, 0))      # 回头挂上去的时候多绕一道
				if _t >= HUG:
					_man.lead("grab_back", 1)
					_go(BACK)
		LAP:                               # 没有摘铃帧也会挂回去
			if _t >= HUG - 1.7:
				_go(HANG)
				_bell = Vector2(0, 1.6)
		BACK:
			if _here(): _put_back(dt)
			else: _go(HANG)
		GONE: _search(dt)
	queue_redraw()
	_dust.queue_redraw()
	if is_instance_valid(_on_man): _on_man.queue_redraw()

func _tidy() -> void:
	_left = true
	_shuffle = 0.0
	_slip_time = 9.0
	_let()
	if state == GONE: _untie(0)      # 拿走了的，还有就换一只塞了布的
	if state != HANG:                       # 摘下来的挂回去
		_slid = float(SLIP[done])
		_go(HANG)
	_stuffed = main.flag(FLAG)
	_ear = 0.0
	_bell = Vector2.ZERO
	_pan = Vector2.ZERO
	_grains.clear()
	if is_instance_valid(_on_man): _on_man.queue_redraw()

func _find() -> void:
	if _here(): return
	_man = null
	for n in main.residents:                # 不写类型：里头可能有刚收走的
		if is_instance_valid(n) and not n.is_queued_for_deletion() and str(n.spec.who) == "sand_junkman" and str(n.spec.get("house", "")) == HOUSE and str(n.led.get("anim", "")) != "run": _man = n      # 刚跑进门、还没坐下的先不算
	if _man == null: return
	var acts: Dictionary = _man.look.book.anims
	if acts.has("grab") and not acts.has("grab_back"):                 # 挂回去 = 摘下来倒着放
		var back: Dictionary = (acts.grab as Dictionary).duplicate(true)
		(back.frames as Array).reverse()
		acts["grab_back"] = back
	_on_man = Node2D.new()
	_on_man.draw.connect(_draw_held)
	_man.add_child(_on_man)

## 数鼓点
func _count(dt: float) -> void:
	var was := _beat
	var drum := area.get_node_or_null("鼓声")
	_slow = drum != null and drum.single
	_beat = float(drum.beat) if drum else fposmod(_beat + dt, ROUND)
	var gone := fposmod(_beat - was, ROUND)
	if gone > 0.2 and _coming() and fposmod(HITS[0] - was, ROUND) > LEAD: _creak()      # 叫他敲的，拍子一下跳到头一下跟前，梁照样先响
	if gone > 0.2: return                   # 敲鼓的刚上场、刚下场，对一下拍子，这一帧不算
	var lead := fposmod(HITS[0] - LEAD - was, ROUND)
	if lead > 0.0 and lead <= gone: _creak()
	for h: float in HITS:
		if _slow and h != HITS[0]: continue
		var to := fposmod(h - was, ROUND)
		if to > 0.0 and to <= gone: _boom(1.4 if h == HITS[-1] else 0.85)
	if _used >= 0.0 and apart(_beat, _used) > SLACK + 0.02: _used = -1.0

## 只有铃右边那一条缝，松松一小股，一直漏到鼓落下来；和鼓落下来五条缝一起掉分得开。别用中间那条，正对着板缝的光，看不见
func _creak() -> void:
	if _left or not _here(): return
	_rested = false
	_pan.y += 0.45 if _pan.y >= 0.0 else -0.45
	_soft("lift_creak", -20.0, 0.75)
	for i in 28:
		_grains.append({"x": CRACKS[3] + randf_range(-3.0, 3.0), "y": BEAM, "vx": randf_range(-5.0, 5.0), "vy": randf_range(4.0, 26.0), "tall": randi_range(1, 2), "wide": 1, "wait": randf() * LEAD, "end": FLOOR - randf_range(0.0, 3.0), "lie": 0.0})

func _boom(hard: float) -> void:
	if _left or not _here(): return
	var big := _wrong >= 2
	var k := (1.8 if big else 1.0) * hard      # 第三下最重
	_pan.y += (1.1 if _pan.y >= 0.0 else -1.1) * k
	_bell.y += (0.7 if _bell.y >= 0.0 else -0.7) * k
	for x: float in CRACKS:                    # 每条梁缝漏一小股，先密后稀
		for i in roundi((14.0 if big else 7.0) * hard):
			var late := randf()
			_grains.append({"x": x + randf_range(-2.0, 2.0) * k, "y": BEAM, "vx": randf_range(-4.0, 4.0), "vy": randf_range(4.0, 26.0), "tall": 2 if i % 2 == 0 else 1, "wide": 2 if big and i % 4 == 0 else 1, "wait": late * late * 0.3, "end": FLOOR - randf_range(0.0, 3.0), "lie": 0.0})

func _swing(a: Vector2, w: float, slow: float, dt: float) -> Vector2:
	a.y += (-w * w * a.x - slow * a.y) * dt
	a.x += a.y * dt
	return a

func _fall(dt: float) -> void:
	for g: Dictionary in _grains:
		g.wait -= dt
		if g.wait > 0.0: continue
		if g.y >= g.end:
			g.lie += dt
			continue
		g.vy = minf(g.vy + 170.0 * dt, 78.0)
		g.y = minf(g.y + g.vy * dt, g.end)
		g.x += g.vx * dt
	_grains = _grains.filter(func(g: Dictionary) -> bool: return g.lie < 0.5)

## 少了一只：停一下，把手边的、挂着的挨个摇一遍
func _search(dt: float) -> void:
	if not _here(): return
	if _can("check"):
		if _t >= 1.0 and _t - dt < 1.0: _man.lead("check", int(_man.spec.facing))
		if _t >= 1.3 and _t - dt < 1.3:                   # 每样 0.8 秒，头一样是锅
			_pan.y += 1.8
			main.people.law.sfx("tools_clink")
		var ends: float = 1.0 + _man.look.length("check")
		if _t >= ends and _t - dt < ends: _let()
		return
	for at: float in [1.0, 3.2]:
		if _t >= at and _t - dt < at:
			_let()
			_man.lead("stash", int(_man.spec.get("facing", 1)))
	for at: float in [1.9, 4.1]:
		if _t >= at and _t - dt < at:
			_pan.y += 1.8
			if at < 2.0: main.people.law.sfx("tools_clink")      # 这声有五秒，放一遍就够
	if _t >= 5.2 and _t - dt < 5.2: _let()

# ---------------------------------------------------------------- 画
func _bell_at() -> Vector2:
	var far := CORD + _slid
	return Vector2(BELL_X + sin(_bell.x) * far, BEAM + far)

func _pic() -> Texture2D:
	return _pics["铜铃_塞布" if _stuffed else "铜铃"]

## 挂着的：绳和东西一行一行跟着歪
func _hung(x: float, cord: int, pic: Texture2D, a: float) -> void:
	for y in cord: draw_rect(Rect2(roundf(x + sin(a) * y), BEAM + y, 1, 1), ROPE)
	if pic == null: return
	var w := pic.get_width()
	for y in pic.get_height():
		draw_texture_rect_region(pic, Rect2(roundf(x + sin(a) * (cord + y)) - floorf(w / 2.0), BEAM + cord + y, w, 1), Rect2(0, y, w, 1))

## 鼓点来到之前，锅沿先吃到一道反光，接着板缝的光掠过绳结。
## 只在这一拍还来得及拉时亮。被听见、松过一次，就等下一下。
func _draw_loops() -> void:
	var hook := Vector2(BELL_X, BEAM)
	var lean := sin(_bell.x)
	var hit: float = HITS[0] if _slow else nearest(_beat)
	var lit := _ear <= 0.0 and state == HANG and hit != _used and apart(_beat, hit) <= SLACK
	for i in 2:
		var y := 6 + i * 7
		var xy := hook + Vector2(roundf(lean * y), y)
		if i < done:
			var t := _slip_time if i == done - 1 else 9.0
			if t < 0.15:
				var stage := 1 + mini(2, int(t * 20.0))
				draw_texture_rect_region(LOOP, Rect2(xy - Vector2(5, 2), Vector2(12, 8)), Rect2(stage * 12, 0, 12, 8))
			else:
				var loose := 2 + i + roundi(sin(_bell.x * 5.0))
				PIXEL_TURN.bar(self, xy + Vector2(loose, 3), xy + Vector2(loose, 7), 1, Color("d6a16d"))
				PIXEL_TURN.bar(self, xy, xy + Vector2(loose, 3), 1, ROPE)
			continue
		draw_texture_rect_region(LOOP, Rect2(xy - Vector2(5, 2), Vector2(12, 8)), Rect2(0, 0, 12, 8))
	if not lit: return
	var t := fposmod(_beat - hit + SLACK, ROUND)
	var k := clampf(t / SLACK, 0, 1)
	var pos := Vector2(lerpf(PAN_X, BELL_X, k), BEAM + 2.0 - 2.0 * sin(PI * k)).round()
	draw_rect(Rect2(pos - Vector2(5, 1), Vector2(6, 1)), Color("f8bb668c"))
	draw_rect(Rect2(pos - Vector2(1, 1), Vector2(3, 1)), GLEAM)
	var depth := 6.0 + done * 7.0
	var stop := hook + Vector2(roundf(lean * depth), depth)
	var reach := 5.0 + roundf(5 * sin(t * PI / (2 * SLACK)))
	for side in [-1, 1]:
		draw_rect(Rect2(stop + Vector2(side * reach - 1, -1), Vector2(3, 1)), GLEAM)
		draw_rect(Rect2(stop + Vector2(side * (reach - 2), -4), Vector2(1, 2)), Color("e2a957"))
	draw_rect(Rect2(stop + Vector2(-2, -1), Vector2(4, 1)), Color("fff6c8"))

func _draw_all() -> void:
	_hung(PAN_X, 6, _pics["锅"], _pan.x)
	if _pics.get("坐垫") != null: draw_texture_rect_region(_pics["坐垫"], Rect2(SEAT, Vector2(32, 11)), Rect2(roundi(_plump) * 32, 0, 32, 11))
	if not _here():                                                     # 晌午他在外头守摊：梁上只剩空绳头
		_hung(BELL_X, 8, _pics.get("空绳头"), _bell.x)
		return
	if _hangs() or _reaching():
		_hung(BELL_X, CORD + int(roundf(_slid)), _pic(), _bell.x)
		if not _stuffed: _draw_loops()
	else: _hung(BELL_X, 8, _pics.get("空绳头"), _bell.x)                        # 空绳头还晃
	if _fly < 0.3:
		var u := _fly / 0.3
		var to: Vector2 = main.player.position - position + Vector2(-5, -26)
		var at := (_bell_at() + Vector2(-5, 0)).lerp(to, u) + Vector2(0, -6.0 * sin(u * PI))
		draw_texture(_pic(), at.round(), Color(1, 1, 1, 1.0 - smoothstep(0.75, 1.0, u)))

## 摘下来的那只：从钩上到他手里，再搁到腿上。坐标从他脚底算
func _draw_held() -> void:
	if _pics.is_empty() or not _here() or state != GRAB and state != LAP or _can("grab"): return
	var from: Vector2 = position + _bell_at() - _man.position
	var hand := Vector2(13, -44)
	var lap := Vector2(15 * _man.facing, -20)
	var at := lap
	if state == GRAB: at = from.lerp(hand, smoothstep(0.4, 0.8, _t)).lerp(lap, smoothstep(0.95, 1.4, _t))
	_on_man.draw_texture(_pic(), (at + Vector2(-5, 0)).round())

func _draw_dust() -> void:
	# 错拍漏出去的两道铃声，顺着板缝传到他竖起的触角。
	if _ear > LISTEN - 0.62 and _here():
		var start := _bell_at() + Vector2(-5, 10)
		var end := _man.position - position + Vector2(-6, -41)
		for delay in [0.0, 0.13]:
			var k := (LISTEN - _ear - float(delay)) / 0.48
			if k <= 0.0 or k >= 1.0: continue
			var at := start.lerp(end, k).round()
			var c := Color("ffc77e", 1.0 - k * k)
			_dust.draw_rect(Rect2(at, Vector2(1, 5)), c)
			_dust.draw_rect(Rect2(at + Vector2(1, -2), Vector2(1, 2)), c)
			_dust.draw_rect(Rect2(at + Vector2(1, 5), Vector2(1, 2)), c)
	for g: Dictionary in _grains:
		if g.wait > 0.0: continue
		var lit: bool = absf(g.x - 807.0) < 5.0                            # 落过板缝那道光，亮一下
		_dust.draw_rect(Rect2(roundf(g.x), roundf(g.y), g.wide, g.tall if g.lie <= 0.0 else 1), Color(Color8(255, 236, 190) if lit else Color8(222, 172, 126), 0.95 * (1.0 - float(g.lie) * 2.0)))
