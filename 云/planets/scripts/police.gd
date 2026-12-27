extends "res://planets/scripts/patrol.gd"
## 帝国警察。看、画视线、长相都用 patrol.gd 的，这里只管「想」。人写在 world.json 的 police.officers，数在 police_rules。
##   beat  巡逻：两个一组隔 34 像素来回走。走一段停一下，后面那个回头看身后；到头一个先转、另一个后转，两边总有一双眼睛
##   check 查人：守一个口子。站着的左右看；坐着的看一会儿、低头盖一会儿章；晌午可以睡着（nap）
##   boss  管事：坐在屋里（写 house），看见她先喊人（附近的巡逻会跑到门口来找），再站起来慢慢走过来抓；她一出屋他就坐回去
## 平时在哪、朝哪、在做什么，全由 law.gd 里这一组的时间表（Beat）按时间算出来，所以走远了下场再回来、换块，都接得上。
##
## 看见她在动以后：
##   停下、盯着（NOTICE）→ 认出来（ALERT）→ 吹哨（WHISTLE，附近同一层的人会过来）→ 追（CHASING）→ 够到了，交给 law.gd 拎走（HELD）
##   跟丢（变成东西了、换了一层、跑远了）→ 走到最后看见她的地方，四处看（SEARCH）→ 挨个凑近旁边的东西看（LEAN，她变的那件也在里面，
##   但只要没露馅就认不出）→ 肩膀一松（GIVEUP）→ 走回去（BACK）
##   近处有东西响（peek）：停下，往那边看一眼，不走过去、不吹哨
##   听见哨声：跑过去（GO）→ 一样找一圈。被哨声叫来的不再吹哨，所以不会一个传一个把全图都叫来。
## 没有头上的记号，视线的点也不变色：全看动作。他们不爬梯子、不上房：只沿着自己脚下这一层走，她上下差超过 tall 就跟丢。

enum { WHISTLE = 20, GO, LEAN, GIVEUP, HELD, WAKE }
const BUSY := 20                             # step：低头盖章、数东西，看不见
const NAP := 21                              # step：睡着了
const HOP := 6.0                             # 地面断开、一步高差超过这么多就走不过去

var law: Node
var id := ""
var type := "beat"
var zone := ""
var act := "walk"
var beat: RefCounted                         # 这一组的时间表（law.gd 的 Beat）
var who_i := 0                               # 我是这一组的第几个
var called := false                          # 被哨声叫来的：不再吹哨
var last_x := 0.0                            # 最后看见她 / 听见哨声的地方
var spots: Array = []                        # 还要凑近看的东西 [x, 半宽]
var hurry := true                            # GO：跑过去；只是没看清的话走过去
var leaning := false                         # 正弯着腰看
var _blew := false
var peek := 0.0                             # 听见响声，正扭头看：还看几秒
var _peek_to := 1
var _bored := 0.0                            # 刚看过，这几秒里再响也不理
var _ring := 0.0                             # 绕圈时一共挪了多少
var _own_bounds: Vector2
var _own_ground: Callable                    # 自己那一层。被借去送人的时候会换掉

const MINE := ["called", "last_x", "spots", "_blew"]

func setup(spec: Dictionary, rules: Dictionary) -> void:
	type = str(spec.type)
	id = str(spec.id)
	zone = str(spec.get("zone", ""))
	act = str(spec.get("act", "walk" if type == "beat" else "stand"))
	kind = "police"
	plain = true
	rule = (rules.common as Dictionary).duplicate()
	rule.merge(rules.get(type, {}), true)
	for k in rule: if spec.has(k): rule[k] = spec[k]
	home = Vector2(spec.get("from", spec.at), spec.get("to", spec.at))
	facing = int(spec.get("facing", 1))
	_post_facing = facing
	_x = float(spec.at)
	_own_ground = ground_fn
	if not spec.has("keep") and not spec.has("house"): bounds = _reachable(bounds)          # 屋里的楼板人进去了才有，范围就是那间屋
	_own_bounds = bounds
	look = LOOK.new()
	look.load_who(str(spec.who))
	add_child(look)

## 从站的地方沿着脚下这一层往两边走，最远走到哪（地面断了、到墙了就停）
func _reachable(most: Vector2) -> Vector2:
	var out := Vector2(_x, _x)
	for dir in [-1, 1]:
		var y := float(ground_fn.call(_x))
		var x := _x
		while x + dir > most.x and x + dir < most.y and absf(x - _x) < 1600.0:
			var there: Array = law.main.area.floors_at(x + dir)
			if not there.any(func(q): return absf(q - y) <= HOP): break
			x += dir
			y = float(ground_fn.call(x))
		if dir < 0: out.x = minf(_x, x + 8.0)
		else: out.y = maxf(_x, x - 8.0)
	return out

# ---------------------------------------------------------------- 看
func blind() -> bool:
	return state in [HELD, GIVEUP, WAKE] or state == CALM and step in [TURN, BUSY, NAP]

func eyes_open() -> bool:
	if blind(): return false
	if state in [NOTICE, ALERT, CHASING, GO]: return true
	return look.has_eyes()

func _sees() -> bool:
	return law.truce <= 0.0 and super()

## 能不能沿着自己这一层走到 (x, y)
func can_walk_to(x: float, y: float) -> bool:
	return x >= bounds.x and x <= bounds.y and absf(float(ground_fn.call(x)) - y) < 30.0

# ---------------------------------------------------------------- 附近有人吹哨
func hear(x: float) -> void:
	if state in [HELD, NOTICE, ALERT, WHISTLE, CHASING] or type == "boss": return
	last_x = clampf(x, bounds.x, bounds.y)
	called = true
	hurry = true
	_go(WAKE if state == CALM and step in [NAP, BUSY] else GO)

## 近处有东西响（law.noise）：在岗、醒着的停下来往那边看一眼，看完接着做自己的事。这一眼是真的看，她在那边又没躲就会被看见
func hear_noise(x: float) -> void:
	if state != CALM or step == NAP or _bored > 0.0 or not _same_room(): return
	peek = float(rule.peek)
	_bored = float(rule.peek_gap)
	if absf(x - _x) > 2.0: _peek_to = 1 if x > _x else -1
	else: _peek_to = facing

## 收队：被别人抓到了，或者她被送走了
func stand_down() -> void:
	if state in [CALM, BACK, HELD, GIVEUP]: return
	spots = []
	_go(GIVEUP)

# ---------------------------------------------------------------- 每个物理帧
func shift(dx: float) -> void:
	super(dx)
	_ring += dx
	last_x += dx
	for s in spots: s[0] += dx

func snapshot() -> Dictionary:
	var d := super()
	for k in MINE: d[k] = get(k)
	return d

## 时间表一直在走（law.gd），所以在岗的回来就在该在的地方；正在追、在找的，离开得久就算已经回岗了
func restore(d: Dictionary, away: float) -> void:
	for k in SAVED: set(k, d[k])
	for k in MINE: set(k, d[k])
	if state == CALM or away > 12.0:
		_calm_now()
		return
	spots = []
	sus = 0.0
	_go(BACK)
	var to := _plan_x()
	_x = move_toward(_x, to, away * float(rule.back))
	facing = 1 if to > _x else -1
	_stand()

func _plan_x() -> float:
	return clampf(beat.x_of(who_i) + _ring, bounds.x, bounds.y) if beat else home.x

## 直接回到时间表上该在的样子
func _calm_now() -> void:
	sus = 0.0
	called = false
	_blew = false
	spots = []
	ground_fn = _own_ground
	bounds = _own_bounds
	_go(CALM)
	_follow_beat()
	_stand()

func _follow_beat() -> float:
	var p: Dictionary = beat.now(who_i)
	if p.step != step: _st = 0.0
	step = p.step
	facing = p.facing
	_x = _plan_x()
	return p.speed

func _think(dt: float, seen: bool) -> float:
	_clock += dt
	_t += dt
	_st += dt
	_bored = maxf(0.0, _bored - dt)
	var px: float = player.position.x
	var speed := 0.0
	if seen: last_x = px
	if seen and state in [CALM, BACK, SEARCH, LEAN, GO]:
		# 已经在找她的人不用再想一遍
		sus = 0.0 if state in [CALM, BACK] else 0.7
		_go(NOTICE)
	match state:
		CALM:
			var mate: Node2D = beat.startled(self)
			if peek > 0.0:
				peek = maxf(0.0, peek - dt)
				step = HOLD
				facing = _peek_to
			elif mate:                                  # 同伴停下来了：也停下，往他看的那边看
				step = HOLD
				facing = mate.facing
			else: speed = _follow_beat()
		NOTICE:
			if seen and absf(px - _x) > 2.0: facing = 1 if px > _x else -1
			if _t >= float(rule.freeze):
				sus = clampf(sus + dt / float(rule.react) * (1.0 if seen else -1.0), 0.0, 1.0)
			if sus >= 1.0: _go(ALERT)
			elif sus <= 0.0 and _t > float(rule.freeze) + 0.1:
				if absf(last_x - _x) < 24.0 or not can_walk_to(last_x, position.y): _go(BACK)
				else:                                  # 没看清：走过去看一眼
					hurry = false
					_go(GO)
		ALERT:
			if _t >= float(rule.alert) and look.done(): _go(CHASING if called or _blew else WHISTLE)
		WHISTLE:
			if not _blew and _t >= 0.1:        # 图上第 2 帧开始响
				_blew = true
				law.whistle(self, last_x)
			if _t >= float(rule.whistle): _go(CHASING)
		CHASING: speed = _chase(px)
		WAKE:
			if _t >= float(rule.wake): _go(GO)
		GO:
			if absf(last_x - _x) <= 10.0 or _x <= bounds.x and last_x < _x or _x >= bounds.y and last_x > _x: _go(SEARCH)
			else:
				facing = 1 if last_x > _x else -1
				speed = minf(float(rule.chase if hurry else rule.walk_up), absf(last_x - _x) / dt)
		SEARCH:
			sus = 0.0
			for k in [0.4, 0.8]: if _t >= float(rule.search) * k and _t - dt < float(rule.search) * k: facing = -facing
			if _t >= float(rule.search):
				spots = law.things_near(self)
				_go(LEAN)
		LEAN: speed = _lean(dt)
		GIVEUP:
			if _t >= float(rule.giveup): _go(BACK)
		BACK:
			var to := _plan_x()
			if absf(to - _x) < maxf(1.0, float(rule.back) * dt): _calm_now()
			elif law.unseen(position) and law.unseen(Vector2(to, float(_own_ground.call(to)))):          # 画面外的路不用真的走
				_calm_now()
				law.main.people.off_duty(self)
			else:
				facing = 1 if to > _x else -1
				speed = float(rule.back)
	if state in [HELD, CALM]: return speed
	_x = clampf(_x + facing * speed * dt, bounds.x, bounds.y)
	return speed

func _chase(px: float) -> float:
	var dy := absf(player.position.y - position.y)
	if player.look.disguised() or not _same_room() or absf(px - _x) > float(rule.lose) or dy > float(rule.tall) or law.truce > 0.0:
		hurry = true
		_go(BACK if type == "boss" else GO)           # 先到最后看见她的地方；管事的懒得找
		return 0.0
	last_x = px
	if absf(px - _x) < float(rule.arm) and dy < 34.0:
		law.catch_her(self)
		return 0.0
	if absf(px - _x) < 6.0: return 0.0                # 她在头顶上（梯子、箱子）：站在底下等
	facing = 1 if px > _x else -1
	return float(rule.chase)

## 挨个走到东西跟前，弯腰看一会儿
func _lean(dt: float) -> float:
	if spots.is_empty():
		_go(GIVEUP)
		return 0.0
	var s: Array = spots[0]
	var side := -1.0 if _x < s[0] else 1.0
	var to := clampf(s[0] + side * (s[1] + 12.0), bounds.x, bounds.y)
	if not leaning:
		if absf(to - _x) > 1.5:
			facing = 1 if to > _x else -1
			return minf(float(rule.walk_up), absf(to - _x) / dt)
		leaning = true
		_st = 0.0
	facing = 1 if s[0] > _x else -1
	if _st >= float(rule.lean):
		spots.pop_front()
		leaning = false
	return 0.0

func _go(s: int) -> void:
	super(s)
	leaning = false
	peek = 0.0
	if s == CALM or s == BACK: _blew = false
	if s == BACK: called = false

# ---------------------------------------------------------------- 样子
func _pose(speed: float) -> String:
	match state:
		NOTICE: return "sit_notice" if act == "sit" and absf(_x - _plan_x()) < 2.0 else "notice"
		ALERT: return "alert"
		WHISTLE: return "whistle"
		CHASING: return "run" if speed > 0.0 else "notice"
		GO: return "run" if hurry else "walk"
		WAKE: return "wake"
		SEARCH: return "search"
		LEAN: return "lean" if leaning else "walk" if speed > 0.0 else "idle"
		GIVEUP: return "giveup"
		HELD: return held_pose
		BACK: return "walk"
	match step:
		WALK: return "walk"
		TURN: return "turn"
		NAP: return "nap"
		BUSY: return "rummage" if act == "sit" else "busy"
		PAUSE, PRE, HOLD:
			if act == "sit": return "sit"
			return "idle" if step == PAUSE else "watch"
	return "idle"

var held_pose := "grab"                      # 拎着她的时候放哪个，law.gd 写

func _sight() -> Vector2:
	if blind(): return Vector2.ZERO
	if state == CALM and step == PRE: return Vector2(1.0, 1.0 if fmod(_st, 0.2) < 0.1 else 0.35)
	return Vector2.ONE

func list_dots() -> void:
	dots.clear()
	_list_sight()
	if state == WHISTLE and _blew and not look.book.anims.has("whistle"): _list_whistle()      # 会吹哨的那两个图里自己画了
	look.position.y = 1.0 if state == GIVEUP and _t > 0.15 and not look.book.anims.has("giveup") else 0.0       # 肩膀一松，图里没画才这样顶着

## 哨声：从嘴边一圈圈出去的三道短弧
func _list_whistle() -> void:
	var e: Vector2 = look.eye(facing) if look.has_eyes() else Vector2(4 * facing, -44)
	for k in 3:
		var r := 7.0 + k * 6.0 + fmod(_t, 0.2) * 30.0
		for a in range(-40, 41, 10):
			var p := e + Vector2(cos(deg_to_rad(a)) * r * facing, sin(deg_to_rad(a)) * r + 3.0)
			dots.append([Rect2(p.round(), Vector2(1, 1)), Color(1.0, 0.96, 0.84, 0.95 - k * 0.25)])
