extends RefCounted
## 绳姨那袋稀泥怎么偷。设计 → ../云/docs/砂岩星球/玩法_一片一片.md 第六节第一行。drinker.gd 建，每个物理帧叫 tick()，袋子也由它画。数 → data/drinker.json 的 mud。
##
## 头一回：袋子在她背后，离井口 50。她两只手都拉着井绳，看得见，腾不出手。按住 E，她往后退开一步（离袋子 stand），一条触手从侧面摸过去，把袋子一顿一顿拽过来，到大衣边上就进包，算偷来的（被飞碟抓到会扣下）。
##   松开 E，袋子就停在那儿。她手一空，回头追三步：追上了，袋子抢回去；没追上，抖两下绳子，回去接着拉。变成东西她就认不出来。
##   手空着的时候去拿，她只说一句，拿不动。
## 下一回（robbed_sand_roper，存档）：她把袋子踩在脚底下，也不走开了。拽绳子有直起身使劲的时候，也有弯下腰、整个人压在袋子上的时候。
##   触手碰到袋子的那一下她得是直着的，还要趁她弯腰以前拽出 10 像素；不然袋子缩回去，触手夹一下。拽出来了她就掉下来。
## 拿瓜干换，什么时候都行：点一下 E。
## 晌午（world.json 里写了 on_mud 的那个）她坐在袋子上吃饭，偷不走，只能换：她接过瓜干咬一口，挪两下屁股，站起来，拎起垫着的那盘绳套到肩上，转身把袋子抽出来给她，再走回架子边拽绳。
##   没有瓜干，她拍两下、摇摇头，说一句要什么。袋子早就没了的，她一上场就在架子边拽绳，不会坐在半空。

const RESIDENT := preload("res://planets/scripts/resident.gd")
const FLAG := "robbed_sand_roper"
const LIFT := 9.0                      # 踩在袋子上，脚离地几像素。井绳的纹九行一圈，抬九像素正好还接得上
const UNDER := 10.0                    # 拽出这么远，就不在她脚底下了
const REST := {"at": 46.0, "mud": 50}      # 晌午饭吃完，她回架子边站哪（往面朝的那边走几像素）、袋子搁多远：和下午那个一样
const SEAT := 3.0                      # 坐扁的袋子往坡里陷几像素
const HAND := [[60, 6], [57, 3], [58, 5], [56, 1], [55, 99]]      # 伸手接、低头、咬一口（图里第几格，停几拍）
const ARRIVE := 0.55                   # 触手摸到袋子要几秒（look_hero.gd 的 _reaching）

var d: Node2D                          # drinker.gd
var law: Node
var main: Node
var q: Dictionary
var who: Node2D                        # 绳姨。换了时段、下场再上来都是新的一个
var out: bool = false                  # 袋子摆着没有
var slid: float = 0.0                  # 拽离原来的地方几像素
var under: bool = false                # 这一回踩在她脚底下
var _lie: int = 0                      # 袋子画第几格：0 立着 1 踩扁 2、9 躺着，口朝右、朝左
var _haul: Dictionary = {}             # 正拽着：{t}
var _sore: float = 0.0                 # 触手刚被夹过，还要几秒才能再伸
var _toss: Dictionary = {}             # 袋子正回原来的地方：{t, a 从哪, high 抛多高, sec}
var _after: Dictionary = {}            # 她追过来：{st, t, goal, took}
var _owed: bool = false                # 她手一空就要追
var _drop: float = -1.0                # 脚底下空了，往下掉了几秒
var _hop: float = -1.0                 # 蹬回袋子上去
var _hush_say: float = 0.0             # 几秒以内不再说话
var _give: Dictionary = {}             # 晌午换袋子演到哪：{st, t, x 她坐在哪, held 触手还伸着}
var _no: float = -1.0                  # 拍袋子摇头过去几秒，-1 = 没在摇

func _init(drinker: Node2D) -> void:
	d = drinker
	law = d.law
	main = d.main
	q = d.all.mud

# ================================================================ 袋子在哪
func _ground(x: float) -> float:
	return roundf(float(who.ground_fn.call(x + d.home.x))) + 1.0 - d.home.y

func _f() -> int:
	return int(who.spec.get("facing", 1))

## 她在井口站的地方（镇坐标）
func _well() -> float:
	return float(who.spec.at) + float(who._off) - d.home.x

## 袋子原来的地方
func _spot() -> float:
	return _well() + (2.0 * _f() if under else -float(who.spec.get("mud", 24)) * _f())

func at() -> Vector2:
	if not _toss.is_empty():
		var k: float = clampf(float(_toss.t) / float(_toss.sec), 0.0, 1.0)
		var from: Vector2 = _toss.a
		if _toss.get("her", false):                          # 进包：从地上拎起来，收到大衣后头去
			return from.lerp(main.player.feet() - d.home + Vector2(0, -8), k) - Vector2(0, 4.0 * float(_toss.high) * k * (1.0 - k))
		var x: float = lerpf(from.x, _spot(), k if float(_toss.high) > 0.0 else 1.0 - pow(1.0 - k, 2.0))
		return Vector2(x, lerpf(from.y, _ground(x), k) - 4.0 * float(_toss.high) * k * (1.0 - k))
	if _sits(): return Vector2(_well() - 4.0 * _f() + slid, _ground(_well() + slid) + SEAT)
	var x2: float = _spot() + slid
	return Vector2(x2, _ground(x2))

func col() -> int:
	if _sits(): return _lie if not _give.is_empty() else 1
	if not _toss.is_empty() and float(_toss.high) > 0.0 and not _toss.get("her", false): return 3 + int(float(_toss.t) * 10.0) % 8
	return _lie

# ================================================================ 她
## 两只手都在绳子上
func busy() -> bool:
	return int(who.step) == RESIDENT.ACT and not who.away() and who.led.is_empty()

## 晌午坐在袋子上的那个
func _sits() -> bool:
	return who.spec.has("on_mud")

## 直起身使劲的那一截：脚跟离了袋子。拽一遍 2.2 秒，头 0.5 秒和后 0.6 秒是直着的，两遍连起来 1.1 秒
func light() -> bool:
	if not busy(): return false
	var u: float = fmod(float(who._st), who.look.length("tug"))
	return u < float(q.up[0]) or u >= float(q.up[1])

func _say(k: String, wait: float = 3.0) -> void:
	if _hush_say > 0.0 or not is_instance_valid(law.pickings): return
	_hush_say = wait
	law.pickings.say(who, main.word(k))

func _taken_in() -> bool:
	return main.player.look.has_method("disguised") and main.player.look.disguised()

# ================================================================ law.gd 来问的
func near() -> bool:
	if not is_instance_valid(who) or not out or not _toss.is_empty() or not _after.is_empty() or not _give.is_empty() or _taken_in(): return false
	var to: Vector2 = main.player.feet() - d.home - at()
	return absf(to.x) < float(q.reach) and absf(to.y) < 20.0

func hints() -> PackedStringArray:
	var o: PackedStringArray = PackedStringArray()
	if not near() or not _haul.is_empty(): return o
	if d._full > 0.0: o.append(main.word("bag_full"))
	elif _sits(): o.append(main.word("swap_melon" if law.eco.count("melon_strip", false) > 0 else "ask_mud"))
	else:
		if busy(): o.append(main.word("hint_drag"))
		if law.eco.count("melon_strip", false) > 0: o.append(main.word("swap_melon"))
	return o

func take() -> void:
	if _sore > 0.0 or not _haul.is_empty() or _no >= 0.0: return
	if _sits():
		if not _trade():
			_no = 0.0
			who.startle(who.look.book.anims.pat.frames.map(func(f: Variant) -> Array: return [int(f), 1]), 0.0)
			_say("rope_sit")
		return
	if not busy():
		if not _trade(): _say("rope_mine")
		return
	var p: CharacterBody2D = main.player
	var gap: float = p.feet().x - d.home.x - at().x
	_haul = {"t": 0.0, "way": signf(gap) if absf(gap) > 6.0 else float(-_f())}
	p.frozen = true                                           # 按着一直拽，松手就停。按键自己问 _held
	p.velocity = Vector2.ZERO
	if p.look.has_method("reach"): p.look.reach(_grip())

## 触手抓着的地方：袋子靠她这一侧（世界坐标）
func _grip() -> Vector2:
	return d.home + at() + Vector2(7.0 * float(_haul.way), -7)

## 拿瓜干换：点一下就行，正大光明
func _trade() -> bool:
	if law.eco.count("melon_strip", false) < 1: return false
	var id: String = str(q.item)
	if not law.eco._do(func() -> void:
		law.eco._take({"melon_strip": 1})
		law.eco._put(id, 1)
		, {}).ok:
		d._full = 2.0
		return true
	if _sits(): _hand()
	else: _got()
	return true

func _got() -> void:
	law.sfx("pickup")
	_toss = {"t": 0.0, "a": at(), "high": 9.0, "sec": 0.22, "her": true}
	if under and _drop < 0.0 and float(who.spec.get("lift", 0)) > 0.0: _drop = 0.0

# ================================================================ 每帧
func tick(dt: float) -> void:
	_sore = maxf(_sore - dt, 0.0)
	_hush_say = maxf(_hush_say - dt, 0.0)
	if not d._roper():
		_lose()
		return
	if who != d._rope: _meet()
	if main.air != null and float(main.air.hush) >= 0.6:       # 飞碟在头顶：谁都不动
		_let_go()
		_arm_back()
		_flight(dt)                                         # 已经在半空的袋子照样落下来，脚底下空了的照样掉
		if _drop >= 0.0 or _hop >= 0.0: _feet(dt)
		return
	_stock()
	_feet(dt)
	_flight(dt)
	if not _haul.is_empty(): _pull(dt)
	if _no >= 0.0: _shake_head(dt)
	if not _give.is_empty(): _giving(dt)
	elif not _after.is_empty(): _chase(dt)
	elif _toss.is_empty() and (_owed or out and slid != 0.0) and not busy(): _turn_on()

## 袋子扔起来，落到地方
func _flight(dt: float) -> void:
	if not _toss.is_empty():
		_toss.t += dt
		if float(_toss.t) >= float(_toss.sec):
			if _toss.get("her", false): out = false
			else: law.sfx("pat")
			_toss = {}
			slid = 0.0
			_lie = 1 if out and under and float(who.spec.lift) > 0.0 else 0

func _lose() -> void:
	out = false                                             # 先收袋子：人已经没了，_let_go 不能再去问她站哪
	_let_go()
	_arm_back()
	_give = {}
	_no = -1.0
	who = null
	_toss = {}
	_after = {}
	_owed = false

## 新上场的一个
func _meet() -> void:
	_lose()
	who = d._rope
	slid = 0.0
	under = false
	_drop = -1.0
	_hop = -1.0
	_lie = 0
	out = d._rack()
	if _sits():
		if out: who._x = float(who.spec.at) + float(who._off)      # 走开过又回来的：还坐在袋子上
		else: _to_work()
	if out: _step_up()

## 袋子只在看不见的时候添、收
func _stock() -> void:
	if not _haul.is_empty() or not _toss.is_empty() or not _after.is_empty() or not _give.is_empty() or _owed: return
	var has: bool = d._rack()
	if has == out or not law.unseen(d.home + Vector2(_well(), _ground(_well()))) or not law.unseen(d.home + at()): return
	out = has
	slid = 0.0
	_lie = 1 if under else 0
	if has: _step_up()
	elif _sits(): _to_work()
	elif under: who.spec["lift"] = 0

## 被偷过：袋子挪到脚底下踩着，不再走开。她那份 spec 是大家共用的，抄一份再改
func _step_up() -> void:
	if not main.flag(FLAG) or who.spec.has("on_mud"): return
	var s: Dictionary = who.spec.duplicate()
	s.erase("from")
	s.erase("to")
	s["lift"] = LIFT
	who.spec = s
	who._x = float(s.at) + float(who._off)
	who.facing = _f()
	who._next(RESIDENT.IDLE)
	who._stand()
	under = true
	_lie = 1
	_drop = -1.0
	_hop = -1.0

## 踩着的时候一弯腰往下陷一格；袋子没了掉下来；抢回来再蹬上去
func _feet(dt: float) -> void:
	if not under: return
	if _drop >= 0.0:
		_drop += dt
		who.spec["lift"] = maxf(LIFT - 300.0 * _drop * _drop, 0.0)
		if float(who.spec.lift) <= 0.0:
			_drop = -1.0
			law.sfx("pat")
	elif _hop >= 0.0:
		_hop += dt
		var k: float = clampf(_hop / 0.3, 0.0, 1.0)
		who.spec["lift"] = roundf(LIFT * k + 7.0 * sin(PI * k))
		if k >= 1.0:
			_hop = -1.0
			_lie = 1
			law.sfx("pat")
	elif out and absf(slid) < UNDER and float(who.spec.lift) > 0.0: who.spec["lift"] = LIFT if light() or not busy() else LIFT - 1.0

# ---------------------------------------------------------------- 晌午坐着换
## 瓜干和袋子在 _trade 里已经换好了，往后都是演的：她走开、换场都不会丢东西
func _hand() -> void:
	who.spec = who.spec.duplicate()                         # 大家共用的，抄一份再改
	_lie = 1
	_give = {"st": "hand", "t": 0.0, "x": float(who._x), "held": true}
	who.startle(HAND, 0.0)
	main.player.frozen = true
	main.player.velocity = Vector2.ZERO
	if main.player.look.has_method("reach"): main.player.look.reach(who.position + Vector2(25.0 * _f(), -25.0))      # 她伸出来的那只手

func _arm_back() -> void:
	if not bool(_give.get("held", false)): return
	_give.held = false
	if not main.player.carried: main.player.frozen = false
	if main.player.look.has_method("reach"): main.player.look.reach(Vector2.INF)

func _step_to(st: String, anim: String = "", face: int = 1) -> void:
	_give.st = st
	_give.t = 0.0
	if anim == "": return
	who._jolt = []
	who.lead(anim, face)

func _giving(dt: float) -> void:
	var was: float = float(_give.t)
	_give.t = was + dt
	var t: float = float(_give.t)
	var f: int = _f()
	var turn: float = who.look.length("turn")
	match str(_give.st):
		"hand":
			if was < ARRIVE and t >= ARRIVE:
				law.sfx("pickup")
				_arm_back()
			if t >= 1.5: _step_to("shift")
		"shift":                                               # 挪两下，一下两像素，身子跟着颠
			var n: float = minf(t / 0.3, 2.0)
			var hop: float = sin(PI * fmod(n, 1.0))
			who._x = float(_give.x) + f * 2.0 * (floorf(n) + smoothstep(0.0, 1.0, fmod(n, 1.0)))
			who.spec["lift"] = -SEAT + roundf(2.0 * hop)
			if floorf(was / 0.3) != floorf(t / 0.3): law.sfx("pat")
			if t >= 0.6: _step_to("rise", "rise", f)
		"rise":                                                # 头三格还坐着；站起来，袋子鼓回来，绳子套到肩上
			who.spec["lift"] = lerpf(-SEAT, 0.0, clampf((t - 0.2) / 0.1, 0.0, 1.0))
			if t >= 0.4: _lie = 0
			if was < 1.1 and t >= 1.1: law.sfx("rope_throw")
			if t >= who.look.length("rise"): _step_to("about", "turn", f)
		"about":                                               # 转过身去
			if t >= turn:
				law.sfx("chair_drag")
				_step_to("drag")
		"drag":                                                # 往身后拽出来一截，递过去
			slid = -f * 10.0 * smoothstep(0.0, 0.5, t)
			if t >= 0.1: _lie = 2 if f < 0 else 9
			if t >= 0.6:
				var far: float = absf(main.player.feet().x - d.home.x - at().x)
				_got()
				_toss.sec = clampf(far / 160.0, 0.22, 0.6)
				_toss.high = 9.0 + minf(far * 0.2, 20.0)
				_step_to("give")
		"give": if _toss.is_empty() and t >= 0.7: _step_to("round", "turn", -f)
		"round": if t >= turn: _step_to("walk", "walk", f)
		"walk":
			who._x = move_toward(float(who._x), _bench(), float(who.look.book.walk) * dt)
			if float(who._x) == _bench():
				_give = {}
				_to_work()

## 架子边她站的地方（世界坐标）
func _bench() -> float:
	return float(who.spec.at) + float(who._off) + float(REST.at) * _f()

## 饭吃完了：和下午一样站在架子边拽绳
func _to_work() -> void:
	var s: Dictionary = who.spec.duplicate()
	for k: String in ["on_mud", "base", "lift"]: s.erase(k)
	s.at = float(s.at) + float(REST.at) * _f()
	s.merge({"act": "tug", "times": 3, "idle": 1, "mud": REST.mud}, true)
	who.spec = s
	who._x = float(s.at) + float(who._off)
	who.facing = _f()
	who.led = {}
	who._jolt = []
	who._next(RESIDENT.IDLE)
	who.look._anim = ""
	who._stand()

## 没有瓜干：拍两下袋子，摇头
func _shake_head(dt: float) -> void:
	var was: float = _no
	_no += dt
	for hit: float in [0.1, 0.3]: if was < hit and _no >= hit: law.sfx("pat")
	if _no >= who.look.length("pat"): _no = -1.0

# ---------------------------------------------------------------- 拽
func _let_go() -> void:
	if _haul.is_empty(): return
	_haul = {}
	if not main.player.carried: main.player.frozen = false
	if main.player.look.has_method("reach"): main.player.look.reach(Vector2.INF)
	if under and out and slid != 0.0 and absf(slid) < UNDER: _send_back(0.0, 0.25)      # 还压着，缩回去

func _send_back(high: float, sec: float) -> void:
	_toss = {"t": 0.0, "a": at(), "high": high, "sec": sec}

func _pull(dt: float) -> void:
	var p: CharacterBody2D = main.player
	var way: float = _haul.way
	if not p._held("interact"):
		var quick: bool = float(_haul.t) < 0.2
		_let_go()
		if quick: _trade()
		return
	if p.state != "ground" or p.carried or p.stun > 0.0 or main.busy or _taken_in() or absf(p.feet().y - d.home.y - at().y) > 40.0 or not busy() or ["left", "right", "jump", "hide"].any(func(k: String) -> bool: return p._tapped(k)):
		_let_go()
		return
	var was: float = float(_haul.t)
	_haul.t = was + dt
	p.facing = -int(way)
	if float(_haul.t) > 0.2: _back_off(p, way, dt)
	var u: float = float(_haul.t) - ARRIVE
	if p.look.has_method("hauling"): p.look.hauling(_grip(), clampf(u / 0.2, 0.0, 1.0) * (0.5 + 0.5 * absf(sin(u * 5.0))))      # 往后仰着使劲，每帧叫，不叫就收（跟 octo-anim 要的）
	elif p.look.get("_take") is Vector2 and p.look.get("_take") != Vector2.INF: p.look.set("_take", _grip())
	if u < 0.0: return
	if was < ARRIVE: law.sfx("chair_drag")
	if under and absf(slid) < UNDER and not light():          # 她整个人压在上头：夹一下
		_sore = float(q.sore)
		law.sfx("pat")
		_say("rope_foot")
		_let_go()
		return
	slid += way * float(q.pull) * (0.4 + absf(sin(u * 5.0))) * dt      # 沉，一顿一顿的
	var free: bool = not under or absf(slid) >= UNDER
	if under and free and _drop < 0.0 and float(who.spec.lift) > 0.0:
		_drop = 0.0
		_say("rope_hands", 6.0)
	if free: _lie = (4 if way > 0.0 else 10) if u < 0.12 and not under else 2 if way > 0.0 else 9
	if free and u > 0.15 and absf(p.feet().x - d.home.x - at().x) < float(q.near): _pocket()

## 往后退到离袋子 stand，脸一直朝着袋子。顺着坡挪；前头是墙、是坎就不退了
func _back_off(p: CharacterBody2D, way: float, dt: float) -> void:
	var x: float = p.feet().x - d.home.x
	if float(_haul.t) > ARRIVE + 0.1 or (x - at().x) * way >= float(q.stand): return
	var to: float = x + way * 70.0 * dt
	var up: float = _ground(to) - _ground(x)
	if absf(up) > 3.0 or p.test_move(p.global_transform, Vector2(way * 3.0, -4.0)): return
	p.position += Vector2(to - x, up)

func _pocket() -> void:
	var id: String = str(q.item)
	var got: Dictionary = law.eco._do(func() -> void: law.eco._put(id, 1, true), {})
	_let_go()
	if not got.ok:
		d._full = 2.0
		return
	_got()
	_owed = true
	main.open_up(FLAG)
	_say("rope_hands", 6.0)

# ---------------------------------------------------------------- 追三步
## 手一空。井在她前头，她只追得到背后那一边；人早跑远了、换了一层，就算了
func _turn_on() -> void:
	_owed = false
	var back: int = -_f()
	var far: float = (main.player.feet().x - d.home.x - _well()) * back
	var level: bool = absf(main.player.feet().y - d.home.y - _ground(_well())) < 60.0      # 井东边是下坡
	if out and slid != 0.0:                                   # 袋子拽到一半撂下的：过去踢回来
		if (at().x - _well()) * back > 0.0: _begin(clampf((at().x - _well()) * back - 10.0, 4.0, 90.0), true)
		else: _send_back(0.0, 0.5)
	elif far > 0.0 and far < 160.0 and level: _begin(float(q.steps), false)

func _begin(goal: float, kick: bool) -> void:
	_after = {"st": "turn", "t": 0.0, "goal": goal, "kick": kick, "took": false}
	who.lead("turn", _f())

func _go(st: String, anim: String, face: int) -> void:
	_after.st = st
	_after.t = 0.0
	who.lead(anim, face)

func _chase(dt: float) -> void:
	_after.t += dt
	var f: int = _f()
	var x0: float = float(who.spec.at) + float(who._off)
	var gone_: float = (float(who._x) - x0) * -f               # 离井口跑出几步了
	match str(_after.st):
		"turn": if float(_after.t) >= who.look.length("turn"): _go("run", "run", -f)
		"run":
			gone_ = minf(gone_ + float(who.look.book.run) * dt, float(_after.goal))
			who._x = x0 - f * gone_
			if not bool(_after.kick) and _reached(): _take_back()
			if gone_ >= float(_after.goal) or bool(_after.took):
				if bool(_after.kick):
					_lie = 0
					_send_back(6.0, 0.5)
				elif not bool(_after.took) and _taken_in() and absf(main.player.position.x - float(who._x)) < 60.0: _say("rope_where")
				_go("shake", "shake", -f)
		"shake": if float(_after.t) >= who.look.length("shake"): _go("round", "turn", -f)
		"round": if float(_after.t) >= who.look.length("turn"): _go("back", "run", f)
		"back":
			gone_ = maxf(gone_ - float(who.look.book.run) * dt, 0.0)
			who._x = x0 - f * gone_
			if gone_ <= 0.0:
				_after = {}
				who.led = {}
				who.facing = f
				who._next(RESIDENT.IDLE)
				who.look._anim = ""
				if under and out: _hop = 0.0

func _reached() -> bool:
	var p: CharacterBody2D = main.player
	return not _taken_in() and not p.carried and not main.busy and law.eco.count_stolen(str(q.item)) > 0 and absf(p.position.x - float(who._x)) < 15.0 and absf(p.feet().y - d.home.y - _ground(float(who._x) - d.home.x)) < 24.0

func _take_back() -> void:
	if not law.eco.drop(str(q.item), 1, true).ok: return
	_after.took = true
	out = true
	slid = 0.0
	_toss = {"t": 0.0, "a": main.player.feet() - d.home + Vector2(0, -8), "high": 22.0, "sec": 0.6}
	_say("rope_back", 0.0)
