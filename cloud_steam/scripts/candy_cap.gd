extends Node2D
## 糖铺门口偷糖。糖嫂只看街上跑得最快的那个：碰一下盖盖头上的果壳帽，帽子顺着坡滚过糖铺，她的头跟着转过去，这时候按住 E 从糖缸里拿一块。
## 跟在帽子后头走，她看帽子；按了 Shift 比帽子快，她就盯着你，直到盖盖把帽子捡回来。
## 帽子：掉下来 → 滚 → 撞上皮货的木箱弹回来 → 转两圈倒下。盖盖追到陶碗棚底下蹲着，等飞碟的灯走开才去捡，再小跑回坡上。
## 她正看着你的时候，轻点一下 E 是买，两串陶片（data/economy.json 的 asks），按住不放是伸手，会被拦。她看别处的时候按住才是拿。
## 她的头分五格转。从左边转回来以前眼睛先回来，停半秒，手抽得出来。
## 拿到以后（存档 robbed_tangsao）：她数一遍糖，骂盖盖；盖盖捂着帽子不让碰，分他一块糖，或者换一段时辰就好。下回缸上有盖子，揭开会响，要趁帽子还在滚。
## 图和声音 tools/cap_make.py。人在 data/world.json：糖嫂、盖盖。新动作（look、look_back、bar、count，盖盖的 lost、run_bare、crouch_bare、pick、run、guard）有了自己会用上，没有就拿旧的顶着。
## main.gd 的 load_area() 里建，没有糖铺那块的地图自己走掉。

const BLOCK := "sand_ji_s2"              # 下面写「糖」的数从这一块左上角算
const WEST := "sand_ji_s1"               # 写「西」的从这一块算
const PICS := "res://art/newlook/candy/"
const WHO := "tangsao"
const WHAT := "candy"
const FLAG := "robbed_tangsao"
const JAR := Vector2(106.5, 578.0)       # 糖：缸口正中
const JAR_FOOT := 607.0
const REACH := 16.0                      # 离缸正中多远够得着。糖铺门口在 66 以左，不抢 E
const BUMPS := [370.0, 54.0]             # 糖：石板接缝、糖铺门口的坎，帽子过去要颠一下
const BUMPS_WEST := [1416.0, 1290.0]
const STOP := 1235.0                     # 西：皮货的木箱右边
const HIDE := 1280.0                     # 西：陶碗棚底下，灯照不到（data/drones.json 的 cover）
const CELL := 30
const ROUND := 11.5                      # 帽子的半径
const SPIN_SEC := 1.2
const HEAD := 34.0                       # 盖盖头顶离地
const CHASE := 90.0
const HOME_RUN := 70.0
const FAST := 190.0                      # 她跑得比这还快，就比帽子显眼。平常走 150，按住 Shift 225
const TAKE := 1.0
const TAP := 0.25                        # 按这么短就松开算买
const OPEN := 0.35                       # 揭盖子多花的
const EYES := 0.5                        # 头转回来以前，眼睛先回来多久
enum { ON, DROP, ROLL, BACK_OFF, SPIN, LIE, HELD }                 # 帽子
enum { HOME, LOST, RUN, COVER, FETCH, PICK, RETURN }              # 盖盖

var area: Node2D
var main: Node
var _cap_tex: Texture2D
var _lid_tex: Texture2D
var _candy_tex: Texture2D
var _bar_tex: Texture2D                  # 横过来的糖把子，还没有
var _lid := Node2D.new()                 # 缸上的盖子，她进了糖铺跟着前墙淡
var o := Vector2.ZERO                    # 糖铺那块的左上角，世界坐标
var w := Vector2.ZERO
var _lady: Node2D
var _kid: Node2D
var _road: Callable                      # 街面
# 帽子
var cap := ON
var cx := 0.0
var cv := 0.0
var cy := 0.0                            # 离地多高
var cvy := 0.0
var _gone := 0.0                         # 滚了多远，看转到第几格
var _ct := 0.0
# 盖盖
var kid := HOME
var _kt := 0.0
var _sulk := false
var _shown := false                      # 自己掉过一回给她看了
# 糖嫂
var head := 0                            # 0 右 … 4 左
var _step := 0.0
var _eyes := 0.0                         # 眼睛先回来了几秒，0 = 没有
var wary := false                        # 盯上你了
var _dash := 0.0
var _bar := 0.0
var _bar_t := 0.0
var _held_her := false                   # 她的样子现在归这里管
var _count := -1.0                       # 少了一块以后几秒了
# 你
var _hold := 0.0
var _ask := 0.0                          # 她看着的时候按下去几秒了
var _open := 0.0                         # 盖子揭开几成
var _wait_up := false                    # 被拦过，要先松手
var _full := 0.0
var _fly := 9.0
var _fly_from := Vector2.ZERO
var _part := ""
var _roll: AudioStreamPlayer
var _loud := 0.0

func _ready() -> void:
	area = get_parent() as Node2D
	main = area.main
	o = main.people.corner(BLOCK) if area.stream != null else Vector2.INF
	w = main.people.corner(WEST) if area.stream != null else Vector2.INF
	if area.town == null or o == Vector2.INF or w == Vector2.INF or not ResourceLoader.exists(PICS + "果壳帽.png"):
		queue_free()
		return
	name = "糖嫂的糖"
	_cap_tex = load(PICS + "果壳帽.png")
	if ResourceLoader.exists(PICS + "糖缸盖.png"): _lid_tex = load(PICS + "糖缸盖.png")
	if ResourceLoader.exists(PICS + "糖把子_横.png"): _bar_tex = load(PICS + "糖把子_横.png")
	if ResourceLoader.exists("res://art/items/candy.png"): _candy_tex = load("res://art/items/candy.png")
	z_index = int(area.chen_z) - int(area.town.Z.player) + int(area.town.Z.out_folk)
	process_physics_priority = -3            # 先定她看哪，她自己再摆样子
	draw.connect(_paint)
	_lid.draw.connect(_draw_lid)
	add_child(_lid)
	var house := BLOCK + "/tang"
	if area.town.houses.has(house): area.town.fade_with(house, _lid)
	_part = main.part
	if DisplayServer.get_name() == "headless" or not ResourceLoader.exists("res://audio/sfx/cap_roll.wav"): return
	var s: AudioStreamWAV = (load("res://audio/sfx/cap_roll.wav") as AudioStreamWAV).duplicate()
	s.loop_mode = AudioStreamWAV.LOOP_FORWARD
	s.loop_end = int(s.get_length() * s.mix_rate)
	_roll = AudioStreamPlayer.new()
	_roll.stream = s
	_roll.volume_db = -80.0
	main.add_child(_roll)                    # 挂在外头：换地图时慢慢收

func _exit_tree() -> void:
	if is_instance_valid(_roll) and _roll.is_inside_tree():
		var tw := _roll.create_tween()
		tw.tween_property(_roll, "volume_db", -60.0, 0.2)
		tw.tween_callback(_roll.queue_free)

# ================================================================ 人在不在
func _who(n: String) -> Node2D:
	for r in main.residents:                 # 不写类型：里头可能有刚收走的
		if is_instance_valid(r) and not r.is_queued_for_deletion() and str(r.spec.get("name", "")) == n and not r.spec.has("house"): return r
	return null

func _find() -> void:
	if _part != main.part:                   # 过了一段时辰，盖盖不气了
		_part = main.part
		_sulk = false
	var l := _who("糖嫂")
	if l != _lady:
		_lady = l
		_calm_her()
	var k := _who("盖盖")
	if k != _kid:
		_kid = k
		_start_over()

func _start_over() -> void:
	cap = ON
	kid = HOME
	wary = false
	_hold = 0.0
	if _kid == null: return
	_kid._x = float(_kid.spec.at)
	_kid.led = {}
	_road = area.ground_line(Vector2(_kid.position.x, area.floor_y(_kid.position.x, _kid.position.y, 60.0)))

func _ground(x: float) -> float: return float(_road.call(x))
func _here() -> bool: return _kid != null and _lady != null and _lady.position.x < o.x + JAR.x      # 傍晚她挪到布摊那头去了，不算
func _hushed() -> bool: return main.air != null and float(main.air.hush) >= 0.6
func _wise() -> bool: return main.flag(FLAG)
func _stock() -> int: return int(main.people.law.eco.has(WHO).stock.get(WHAT, 0))

func _free_hands() -> bool:
	var p: CharacterBody2D = main.player
	return not main.busy and p.state == "ground" and not p.locked and not p.frozen and p.stun <= 0.0 and not p.look.disguised() and not area.town.indoors(p.feet())

func near_jar() -> bool:
	if not _here() or not _free_hands() or _stock() <= 0: return false
	var f: Vector2 = main.player.feet() - o
	return absf(f.x - JAR.x) < REACH and absf(f.y - JAR_FOOT) < 10.0

func near_kid() -> bool:
	if not _here() or kid != HOME or cap != ON or not _free_hands(): return false
	var d: Vector2 = main.player.feet() - _kid.position
	return absf(d.x) < 16.0 and absf(d.y) < 12.0          # 左边是活板，右边是布庄的门，都不抢 E

func hints() -> PackedStringArray:
	var out := PackedStringArray()
	if near_jar(): out.append(main.word("bag_full" if _full > 0.0 else "hint_candy" if looking_away() or _hold > 0.0 or not _selling() else "hint_candy_buy"))
	elif near_kid():
		if not _sulk: out.append(main.word("hint_cap"))
		elif main.people.law.eco.count(WHAT) > 0: out.append(main.word("hint_candy_give"))
	return out

# ================================================================ 每帧
func _physics_process(dt: float) -> void:
	if _cap_tex == null: return
	_find()
	_full = maxf(_full - dt, 0.0)
	_fly += dt
	if _kid != null: _tick_cap(dt)
	_noise(dt)
	_open = move_toward(_open, float(_hold > 0.0), dt / OPEN)
	if _here() and not _hushed():            # 飞碟在头顶：谁都不动，帽子照滚
		_tick_kid(dt)
		_watch(dt)
		_tick_you(dt)
		_pose_her(dt)
	elif _hold > 0.0: _let_go()
	queue_redraw()
	_lid.queue_redraw()

# ---------------------------------------------------------------- 帽子
func _knock() -> void:
	cap = DROP
	_ct = 0.0
	cx = _kid.position.x - 6.0
	cy = HEAD - 10.0
	cvy = 40.0
	cv = -130.0
	_gone = 0.0
	kid = LOST
	_kt = 0.0
	_play(_kid, "lost", "idle", -1)

func _tick_cap(dt: float) -> void:
	_ct += dt
	var was := cx
	match cap:
		DROP, ROLL:
			if cap == ROLL and cy <= 0.0:
				var down := (_ground(cx - 6.0) - _ground(cx + 6.0)) / 12.0      # 往西低多少
				cv += (-(178.0 + 500.0 * down) - cv) * minf(dt / 0.4, 1.0)
			cx += cv * dt
			_air_borne(dt)
			if cap == DROP and (cy <= 0.0 or cvy > 0.0 and _ct > 0.2):      # 落地，磕一下就滚起来
				cap = ROLL
				cv = -185.0
				cy = 0.1
				cvy = 46.0
				_sound("cap_bump", 0.0, _far())
			for b: float in BUMPS: _bump(o.x + b, was)
			for b: float in BUMPS_WEST: _bump(w.x + b, was)
			if cx <= w.x + STOP:                       # 撞上木箱
				cx = w.x + STOP
				cv = 74.0
				cy = maxf(cy, 0.1)
				cvy = 92.0
				cap = BACK_OFF
				_sound("cap_bump", 3.0, _far())
		BACK_OFF:                                          # 弹回来，被坡拽着又滚下去，靠住木箱
			cx += cv * dt
			cv -= 190.0 * dt
			_air_borne(dt)
			if cx <= w.x + STOP + 1.0 and cv < 0.0:
				cx = w.x + STOP + 1.0
				cy = 0.0
				cap = SPIN
				_ct = 0.0
				_sound("cap_settle", 0.0, _far())
		SPIN: if _ct >= SPIN_SEC: cap = LIE
	_gone += was - cx

func _bump(at: float, was: float) -> void:
	if was > at and cx <= at and cy <= 1.0:
		cy = 0.1
		cvy = 58.0
		cv *= 0.93
		_sound("cap_bump", -4.0, _far())

func _air_borne(dt: float) -> void:
	if cy <= 0.0 and cvy <= 0.0: return
	cvy -= 420.0 * dt
	cy += cvy * dt
	if cy > 0.0: return
	cy = 0.0
	if cvy < -50.0:                                        # 再小小弹一下
		cvy = -cvy * 0.35
		cy = 0.05
		_sound("cap_bump", -9.0, _far())
	else: cvy = 0.0

func rolling() -> bool: return cap in [ROLL, BACK_OFF]

# ---------------------------------------------------------------- 盖盖
func _play(n: Node2D, want: String, old: String, face: int) -> void:
	var a := want if n.look.book.anims.has(want) else old
	if str(n.led.get("anim", "")) != a or n.facing != face: n.lead(a, face)

func _go_kid(s: int) -> void:
	kid = s
	_kt = 0.0

func _tick_kid(dt: float) -> void:
	_kt += dt
	var x: float = _kid._x
	match kid:
		HOME:
			if _sulk: _play(_kid, "guard", "idle", 1)
			elif not _kid.led.is_empty():
				_kid.led = {}
				_kid.facing = int(_kid.spec.get("facing", -1))
			if near_kid() and main.player.tapped("interact"): _touch()
			elif not _shown and not _sulk and not _wise() and not main.busy:      # 头一回走近，自己掉一回
				var f: Vector2 = main.player.feet() - o
				if f.x > 130.0 and f.x < 330.0 and absf(main.player.feet().y - _ground(main.player.feet().x)) < 12.0:
					_shown = true
					_knock()
		LOST: if _kt >= 0.6: _go_kid(RUN)
		RUN:
			_play(_kid, "run_bare", "walk", -1)
			_kid._x = move_toward(x, w.x + HIDE, CHASE * dt)
			if _kid._x == w.x + HIDE: _go_kid(COVER)
		COVER:
			_play(_kid, "crouch_bare", "idle", -1)
			if cap == LIE and _kt >= 1.2 and (_dark() or _kt > 16.0): _go_kid(FETCH)
		FETCH:
			_play(_kid, "run_bare", "walk", -1)
			_kid._x = move_toward(x, cx + 16.0, CHASE * dt)
			if _kid._x == cx + 16.0:
				_go_kid(PICK)
				_play(_kid, "pick", "haggle", -1)
		PICK:
			if cap == LIE and _kt >= float(_kid.look.book.get("pluck", 3)) * 0.1:
				cap = HELD
				_sound("pat", 0.0)
			if _kt >= 0.8: _go_kid(RETURN)
		RETURN:
			_play(_kid, "run", "walk", 1)
			_kid._x = move_toward(x, float(_kid.spec.at), HOME_RUN * dt)
			if _kid._x == float(_kid.spec.at):
				_go_kid(HOME)
				cap = ON
				wary = false

## 灯不在帽子上头，也不是正往这边来
func _dark() -> bool:
	for d in main.people.law.drones:         # 不写类型：里头可能有刚放掉的
		if not is_instance_valid(d): continue
		var gap: float = float(d.at.x) - cx
		if absf(float(d.at.y) - _ground(cx)) > 400.0: continue
		if absf(gap) < 120.0 or absf(gap) < 300.0 and gap * float(d.way) < 0.0: return false
	return true

func _touch() -> void:
	main.player.facing = 1 if _kid.position.x >= main.player.position.x else -1
	if not _sulk:
		main.player.look.reach(_kid.position + Vector2(0, -HEAD + 6.0), 0.2)
		_knock()
	elif main.people.law.eco.count(WHAT) > 0 and main.people.law.eco.drop(WHAT, 1, true).ok:
		_sulk = false
		_sound("pat", 0.0)

# ---------------------------------------------------------------- 糖嫂看谁
func _watch(dt: float) -> void:
	var her: float = _lady.position.x
	var p: CharacterBody2D = main.player
	var me: Vector2 = p.feet()
	var seen: bool = absf(me.x - her) < 400.0 and absf(me.y - _lady.position.y) < 60.0 and not p.look.disguised() and not area.town.indoors(me)
	_dash = _dash + dt if cap in [DROP, ROLL] and seen and absf(p.velocity.x) > FAST else 0.0
	if _dash > 0.18: wary = true
	var at := INF
	if wary and seen: at = me.x
	elif cap in [DROP, ROLL, BACK_OFF, SPIN]: at = cx
	elif kid in [RUN, FETCH, RETURN]: at = _kid.position.x
	var want := 0
	if at != INF:
		var d := at - her
		want = 0 if d > 90.0 else 1 if d > 30.0 else 2 if d > -30.0 else 3 if d > -90.0 else 4
	if want < head and head >= 3:                          # 要从左边转回来：眼睛先回来
		_eyes += dt
		if _eyes < EYES: return
	elif want >= head: _eyes = 0.0
	_step += dt
	if _step < 0.1: return
	_step = 0.0
	head += signi(want - head)
	if head == want: _eyes = 0.0

## 头还朝着那边，够不着管缸
func looking_away() -> bool: return head >= 3

func _calm_her() -> void:
	head = 0
	_eyes = 0.0
	_bar = 0.0
	_count = -1.0
	_held_her = false
	_let_go()

func _pose_her(dt: float) -> void:
	_bar = maxf(_bar - dt, 0.0)
	_bar_t = _bar_t + dt if _bar > 0.0 else 0.0
	if _count >= 0.0:
		_count += dt
		if _count < 90.0 and (_count < 1.5 or looking_away() or kid != HOME or wary): pass
		elif _count < 90.0:                               # 回过头来数糖
			_count = 100.0
			_free_her()
			_lady.lead("count" if _lady.look.book.anims.has("count") else "idle", 1)
		elif _count >= 101.4 and _count - dt < 101.4: _lady.lead("shout", 1)      # 骂盖盖
		elif _count >= 103.2:
			_count = -1.0
			_sulk = true
			_lady.led = {}
			_lady._next(_lady.IDLE)
		if _count >= 100.0: return
	var busy := _bar > 0.0 or head > 0 or _eyes > 0.0 or cap in [DROP, ROLL, BACK_OFF, SPIN] or wary
	if not busy:
		_free_her()
		return
	_held_her = true
	var f := 0
	if _bar > 0.0: f = _cell("bar", mini(int(_bar_t * 10.0), 5), 6)
	elif _eyes > 0.0: f = _cell("look_back", head, 2)
	else: f = _cell("look", head, 2 if head >= 3 else 0)
	_lady.led = {}
	_lady._jolt = [[f, 99999]]
	_lady._jolt_t = 0.0

func _free_her() -> void:
	if not _held_her: return
	_held_her = false
	_lady._jolt = []
	_lady._next(_lady.IDLE)

func _cell(anim: String, i: int, old: int) -> int:
	var all: Dictionary = _lady.look.book.anims
	if not all.has(anim): return old
	var fs: Array = all[anim].frames
	return int(fs[mini(i, fs.size() - 1)])

# ---------------------------------------------------------------- 你的手
func _let_go() -> void:
	if _hold > 0.0: main.player.look.reach(Vector2.INF)
	_hold = 0.0

## 数糖、骂人、盯着你的时候不卖
func _selling() -> bool: return _bar <= 0.0 and _count < 0.0 and not wary

func _buy() -> void:
	var eco: RefCounted = main.people.law.eco
	var give: Dictionary = eco.cash_for(WHO, WHAT)          # 只拿钱付，不动包里的东西
	if give.is_empty():
		_say("candy_poor")
		return
	if not eco.buy(WHO, WHAT, give).ok:
		_full = 2.0
		return
	main.player.facing = 1 if o.x + JAR.x >= main.player.position.x else -1
	main.player.look.reach(o + JAR + Vector2(0, 1), 0.3)
	_sound("pickup", 0.0)
	_fly = 0.0
	_fly_from = o + JAR
	_say("candy_sold")

func _say(k: String) -> void:
	if is_instance_valid(main.people.law.pickings): main.people.law.pickings.say(_lady, main.word(k))

func _stop_you() -> void:
	_let_go()
	_ask = 0.0
	_wait_up = true
	_bar = 1.4
	_bar_t = 0.0
	_sound("pat", 3.0)

func _tick_you(dt: float) -> void:
	var p: CharacterBody2D = main.player
	var on: bool = p.held("interact")
	if not on: _wait_up = false
	if not near_jar():
		_let_go()
		_ask = 0.0
		return
	if wary and head <= 1 and _bar <= 0.3: _bar = 0.3                       # 盯着你呢，糖把子一直横着
	if not on and _ask > 0.0:                              # 点一下就松开了
		_ask = 0.0
		if not looking_away() and _selling(): _buy()
		return
	if not on or _wait_up or absf(p.velocity.x) > 8.0:
		_let_go()
		_ask = 0.0
		return
	if not looking_away():
		if _hold <= 0.0 and _selling() and _ask < TAP: _ask += dt
		else: _stop_you()
		return
	_ask = 0.0
	if _hold <= 0.0:
		p.facing = 1 if o.x + JAR.x >= p.position.x else -1
		p.look.reach(o + JAR + Vector2(0, 1))
	var was := _hold
	_hold += dt
	if _wise() and was < OPEN and _hold >= OPEN:
		_sound("lid_clink", 0.0)
		if not rolling():                                                      # 街上没别的响动，听见了
			head = 1
			_stop_you()
			return
	if _hold < TAKE + (OPEN if _wise() else 0.0): return
	_let_go()
	_wait_up = true
	if not main.people.law.eco.steal(WHO, WHAT).ok:
		_full = 2.0
		return
	_sound("pickup", 0.0)
	_fly = 0.0
	_fly_from = o + JAR
	_count = 0.0
	if not main.flag(FLAG): main.open_up(FLAG)
	else: main.save_game()

# ================================================================ 声音
func _far() -> float:
	var me: Vector2 = main.player.feet()
	return clampf((Vector2(cx, _ground(cx)) - me).length() / 760.0, 0.0, 1.0) if _kid != null else 1.0

func _sound(n: String, more: float, far := 0.0) -> void:
	var path := "res://audio/sfx/%s.wav" % n
	if DisplayServer.get_name() == "headless" or not ResourceLoader.exists(path): return
	if far >= 1.0: return
	var a := AudioStreamPlayer.new()
	a.stream = load(path)
	a.volume_db = -7.0 + more + linear_to_db(1.0 - far)
	add_child(a)
	a.play()
	a.finished.connect(a.queue_free)

## 咕噜咕噜：滚得快就密就响，离地的时候轻，停了就停
func _noise(dt: float) -> void:
	if _roll == null: return
	var to := 0.0
	if rolling():
		to = sqrt(clampf(absf(cv) / 190.0, 0.0, 1.0)) * (1.0 - _far()) * (0.35 if cy > 1.0 else 1.0)
		if area.town.indoors(main.player.feet()): to *= 0.35
	_loud = move_toward(_loud, to, dt / 0.07)
	if _loud > 0.0 and not _roll.playing: _roll.play()
	elif _loud <= 0.0 and _roll.playing: _roll.stop()
	_roll.volume_db = -6.0 + linear_to_db(maxf(_loud, 0.0001))
	_roll.pitch_scale = clampf(absf(cv) / 190.0, 0.45, 1.5)

# ================================================================ 画
func _paint() -> void:
	if _kid != null and cap in [DROP, ROLL, BACK_OFF, SPIN, LIE]:
		var k := posmod(int(floorf(_gone / (TAU * ROUND) * 8.0)), 8)
		if cap == DROP: k = 19
		elif cap == SPIN: k = 8 + mini(int(_ct * 10.0), 11)
		elif cap == LIE: k = 19
		var foot := Vector2(roundf(cx), roundf(_ground(cx)) + 1.0)
		var up := roundf(cy)
		draw_rect(Rect2(foot.x - 9.0 + minf(up, 4.0), foot.y - 1.0, 18.0 - minf(up, 4.0) * 2.0, 1.0), Color(0.20, 0.08, 0.10, 0.30))
		draw_texture_rect_region(_cap_tex, Rect2(foot + Vector2(-CELL / 2.0, -CELL - up), Vector2(CELL, CELL)), Rect2(k % 10 * CELL, k / 10 * CELL, CELL, CELL))
	if _bar > 0.0 and _bar_tex != null and _here():
		var i := mini(int(_bar_t * 10.0), 2)
		draw_texture_rect_region(_bar_tex, Rect2(_lady.position + Vector2(-36, -64), Vector2(120, 68)), Rect2(i * 120, 0, 120, 68))
	if _fly < 0.35 and _candy_tex != null:
		var u := smoothstep(0.0, 0.35, _fly)
		var at := _fly_from.lerp(main.player.position + Vector2(0, -24), u) + Vector2(-4, -4 - 9.0 * sin(u * PI))
		draw_texture(_candy_tex, at.round(), Color(1, 1, 1, 1.0 - smoothstep(0.75, 1.0, u)))

func _draw_lid() -> void:
	if _lid_tex == null or _cap_tex == null or not _wise() or _lady == null: return
	var u := _open
	var at := o + JAR + Vector2(-_lid_tex.get_width() / 2.0 - 7.0 * u, -_lid_tex.get_height() + 1.0 - 3.0 * sin(u * PI / 2.0))
	_lid.draw_texture(_lid_tex, at.round())
