extends Node2D
## 坐在窑坡大烟囱上的那只飞碟。大秤倒了以后它没地方待，嫌冷，一屁股坐在烟囱口上，像锅盖。烟出不去，全从旁边矮烟囱的门洞喷出来，坡顶过不去；
## 烟也顺着通风井灌进老土洞，底下一样走不通。
## 一圈 11 秒：喷烟，它给顶得一跳一跳 → 给吵醒了，飘起来照坡顶 → 坐回去睡，最后一秒锅盖先响。
## 清法：把手边那只罐子推进门洞，下一口烟会把它顶出来，滚回原处。再推进去，自己挨着它变成罐子，两只顶得住。烟憋不住了，「嘭」，飞碟像瓶塞一样冲上天。
## 数 → data/lid.json，里头的 on 是总开关，关着的时候什么都不建。law.gd 建，挂在区域底下。坐标全是镇坐标（自己站在 home，画的时候直接用镇坐标）。
##
## 飞碟就是一只平常的 drone.gd（law.gd 的 _saucers() 问 saucer() 要）：照见、抓走、扣东西都是它自己的规矩。它这会儿在哪、灯亮几成、眼皮睁多大，回头来问这里（drone.led）。
## 它提着她的时候这一圈先停着；放开她以后接着往下演，灯不再亮，回去睡。
## 罐子是 touch.gd 管着的那两只旧罐子，这一段里借过来自己摆（不会碎，也踢不走），完了还回去。
## 存档只看 yao_lid_gone。没演完就退出的，回来从头。
## 老窑底下那面砖墙归 lid_wall.gd。焦叔扇烟、机身上的煤灰，图还没有，也还没接：单子在 云/docs/砂岩星球/做法_第二只卡路口的飞碟.md 最后。

const WALL := preload("res://scripts/lid_wall.gd")
const DATA := "res://data/lid.json"
const PUFF := "res://art/air/puff.png"
const MID: Array[float] = [206.0, 236.0]      # 烟、汽那两行大概多亮，和 air_life.gd 一样
const FAR := 430.0                             # 离这么远就不用出烟
const BEAT := 0.1                              # 烟多久重画一次
const HOPS: Array[float] = [0.0, 0.5, 0.95, 1.45, 1.9]      # 喷烟的时候给顶起来几下
const FLY_OUT := 0.9                           # 罐子给顶出来，几秒落回原处
enum { ROUND, BUILD, HOLD, POP, GONE }

static var _read: Dictionary = {}

var law: Node
var main: Node
var area: Node2D
var spec: Dictionary
var home := Vector2.ZERO
var state := GONE
var t := 0.0                                   # 这一圈第几秒
var st := 0.0                                  # 这一段演了几秒
var jars: Array[Dictionary] = []               # {t touch.gd 里那一件, side, home, edge, w, x, y, at "out"/"push"/"tip"/"in"/"fly", u, vy, ang}
var wall: Node2D                               # 老窑底下那面砖墙，图没有就是 null
var _drone: Node2D
var _walls: Array[StaticBody2D] = []
var _puffs: Array[Dictionary] = []             # 一团团的烟
var _owe := {}                                 # 哪个口还差几分之一团没出
var _back := Node2D.new()
var _front := Node2D.new()
var _tex: Texture2D
var _left := 0.0
var _cough := 9.0
var _hop := 0                                  # 喷烟的时候跳到第几下了
var _tick := 0.0                               # 锅盖上一声响了多久
var _done := false                             # 这一圈抓过她了：不再照，回去睡
var _strong := false                           # 这一口憋过，喷得更凶
var _much := 30                                # 大烟囱平时冒几颗烟（air.json）
var _smoke_k := -1.0                           # 大烟囱自己的烟露几成
var _rng := RandomNumberGenerator.new()

static func book() -> Dictionary:
	if _read.is_empty(): _read = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	return _read

static func on() -> bool:
	return bool(book().on)

## 接在 drones.json 那几只后面的一只。开关关着就没有
static func saucer() -> Array:
	return [book().saucer] if on() else []

func build(l: Node) -> bool:
	law = l
	main = l.main
	area = main.area
	spec = book()
	if not on(): return false
	home = area.book.home_at
	_move_gates()
	name = "Lid"
	position = home
	process_physics_priority = 14                 # 她、飞碟都走完这一帧
	process_priority = 93
	_tex = load(PUFF)
	_back.z_index = area.chen_z - 1
	_front.z_index = area.chen_z + 2
	for n: Node2D in [_back, _front]:
		n.material = CanvasItemMaterial.new()      # 自己照天色乘，air.gd 不来染
		n.draw.connect(_draw_smoke.bind(n))
		add_child(n)
	wall = WALL.new()
	add_child(wall)
	if not wall.build(law, home, str(spec.flag)):
		wall.free()
		wall = null
	return true

## 老窑通旧渠的路口：从井梯脚、斜坡道口挪到砖墙跟前。清掉以后读档也要挪，所以在 build 最前头叫
func _move_gates() -> void:
	var ends: Array = spec.gates
	for g: Dictionary in area.gates:
		for i: int in 2:
			if str(g.at) != area.key(str(ends[i][0])) or str(g.goal) != area.key(str(ends[1 - i][0])): continue
			g.pos = home + _v(ends[i][1])
			g.to = home + _v(ends[1 - i][1])
	if area.town == null or area.town.door == null: return
	var all: Dictionary = area.town.door.book.get("mouths", {})
	for q: Array in ends: all[str(q[0])] = {"arch": spec.mouth, "land": [0, 0]}

func _exit_tree() -> void:
	if not is_instance_valid(main): return
	_big_smoke(1.0)
	_give_back()
	if is_instance_valid(_drone): _drone.led = null

func _v(a: Array) -> Vector2:
	return Vector2(float(a[0]), float(a[1]))

## 这个路口现在走不走得过去：矮烟囱的门洞正冒着烟，钻不进去；砖墙还没当着她的面冲开
func shut(gate: Dictionary) -> bool:
	return state != GONE and gate.pos.distance_to(home + _v(spec.door)) < 6.0 or wall != null and wall.shut(gate)

## 镜头抬多少（law.gd 加上，它自己带弹簧，慢慢抬、慢慢回）
func look_up() -> float:
	if state == GONE: return 0.0
	var d: Vector2 = main.player.feet() - home - _v(spec.door)
	var q: Array = spec.look
	var k: float = (1.0 - smoothstep(float(q[0]), float(q[1]), absf(d.x))) * (1.0 - smoothstep(60.0, 140.0, absf(d.y)))
	return k * (float(q[2]) + (float(spec.more) * smoothstep(0.0, 0.5, st) * (1.0 - smoothstep(1.2, 2.2, st)) if state == POP else 0.0))

# ================================================================ 飞碟来问的（drone.gd）
## 灯心在哪，镇坐标
func lens() -> Vector2:
	var sit: Vector2 = _v(spec.sit)
	var aim: Vector2 = _v(spec.aim)
	match state:
		BUILD: return sit - Vector2(0, 2.0 + 6.0 * st / float(spec.grace) * absf(sin(st * 14.0)))
		HOLD: return sit - Vector2(0, 2.0 + 7.0 * st / float(spec.hold) * absf(sin(st * 17.0)))
		POP:
			var q: Dictionary = spec.pop
			return sit + Vector2(float(q.side) * st, -float(q.up) * st + float(q.slow) * st * st)
		GONE: return sit
	if t < float(spec.puff): return sit - Vector2(0, _bump(t) * (15.0 if _strong else 7.0))
	var k: float = smoothstep(float(spec.rise[0]), float(spec.rise[1]), t) * (1.0 - smoothstep(float(spec.home[0]), float(spec.home[1]), t))
	var lit: float = clampf((t - float(spec.lamp[0])) / (float(spec.lamp[1]) - float(spec.lamp[0])), 0.0, 1.0)
	aim += Vector2(float(spec.sway) * sin(TAU * lit), 1.5 * sin(t * 5.0))
	var p: Vector2 = sit.lerp(aim, k)
	if t > float(spec.rattle): p.y -= 2.0 * absf(sin((t - float(spec.rattle)) * 16.0))
	return p

## 喷着烟，给顶起来几成：一下一下地跳，起得快、落得稳
static func _bump(at: float) -> float:
	for i: int in range(HOPS.size() - 1, -1, -1):
		if at < HOPS[i]: continue
		var u: float = clampf((at - HOPS[i]) / 0.38, 0.0, 1.0)
		return 4.0 * u * (1.0 - u) * (1.0 - 0.14 * i)
	return 0.0

## 灯亮几成
func lamp() -> float:
	if state != ROUND or _done: return 0.0
	return smoothstep(float(spec.lamp[0]), float(spec.lamp[0]) + 0.12, t) * (1.0 - smoothstep(float(spec.lamp[1]) - 0.1, float(spec.lamp[1]), t))

## 眼皮第几格（0 睁圆、4 合上），-1 = 照它自己的来
func lids() -> int:
	match state:
		BUILD: return 1
		HOLD, POP: return 0
		GONE: return 4
	if t < float(spec.puff): return 3 if _bump(t) > 0.3 else 4
	if t < float(spec.lamp[0]): return 3 if fmod(t, 0.2) < 0.1 else 2
	if t < float(spec.lamp[1]) and not _done: return -1
	if t < float(spec.home[1]): return 3
	return 3 if t > float(spec.rattle) or fposmod(t, 1.6) < 0.2 else 4

## 压迫感几成：睡着的时候轻
func heavy() -> float:
	if state in [POP, GONE]: return 0.0
	return 0.25 if lamp() <= 0.0 else 1.0

## 转了几个直角：冲上天的时候 0.1 秒转一下
func turns() -> int:
	return int(st / BEAT) % 4 if state == POP else 0

## 飞碟要把她放回第几个地方：总是她原来那一边，不然被抓一回就过去了
func same_side(_i: int) -> int:
	return 0 if main.player.position.x - home.x < float(spec.door[0]) else 1

# ================================================================ 每帧
func _here() -> bool:
	return main.flag(str(spec.after)) and not main.flag(str(spec.flag))

func _physics_process(dt: float) -> void:
	if state == GONE:
		if _here(): _begin()
		return
	if not is_instance_valid(_drone):
		_find()
		if not is_instance_valid(_drone) and state != POP: return      # 换时段那一会儿它不在：烟照旧，这一圈先停着
	_cough += dt
	if is_instance_valid(_drone) and _drone.state != _drone.FLY and state != POP:      # 正提着她，或者正飞回来
		if state != ROUND: _go(ROUND)
		_done = true
		_jars(dt)
		return
	st += dt
	match state:
		ROUND: _round(dt)
		BUILD: _build_up(dt)
		HOLD: _hold(dt)
		POP: _pop()
	_jars(dt)
	if state != POP: _wind(dt)

func _process(dt: float) -> void:
	if state == GONE: return
	_big_smoke(0.0 if state != POP else smoothstep(0.6, float(spec.pop.sec), st))
	_step_smoke(dt)
	_left += dt
	if _left < BEAT: return
	_left = fmod(_left, BEAT)
	_back.queue_redraw()
	_front.queue_redraw()

func _go(s: int) -> void:
	state = s
	st = 0.0

func _begin() -> void:
	t = float(spec.home[1])
	_go(ROUND)
	for q: Array in spec.walls: _walls.append(_wall(q))
	_borrow()

func _find() -> void:
	for d: Variant in law.drones: if is_instance_valid(d) and d.rule.has("lid"): _drone = d
	if is_instance_valid(_drone): _drone.led = self

func _wall(w: Array) -> StaticBody2D:
	var b := StaticBody2D.new()
	b.collision_layer = 2
	b.collision_mask = 0
	var box := RectangleShape2D.new()
	box.size = Vector2(float(w[2]) - float(w[0]), float(w[3]) - float(w[1]))
	var cs := CollisionShape2D.new()
	cs.shape = box
	cs.position = Vector2(float(w[0]) + float(w[2]), float(w[1]) + float(w[3])) / 2.0
	b.add_child(cs)
	add_child(b)
	return b

func _round(dt: float) -> void:
	var was: float = t
	t += dt
	if t < float(spec.puff):
		while _hop < HOPS.size() and t >= HOPS[_hop]:
			_hop += 1
			_sfx("jar_thump" if _hop == 1 else "lid_clink")
	elif was < float(spec.puff): _strong = false
	if t > float(spec.rattle):
		_tick += dt
		if _tick > 0.25:
			_tick = 0.0
			_sfx("lid_clink")
	if t < float(spec.all): return
	t = 0.0
	_done = false
	_hop = 0
	_tick = 0.0
	if _plugs() > 0: _go(BUILD)

## 门洞里堵了几只：推进去的罐子，加上挨着门洞变成罐子的她
func _plugs() -> int:
	return jars.filter(func(j: Dictionary) -> bool: return j.at == "in").size() + int(_corked())

func _corked() -> bool:
	var p: CharacterBody2D = main.player
	var d: Vector2 = p.feet() - home - _v(spec.door)
	return p.look.disguised() and not p.carried and absf(d.x) < float(spec.near) and d.y > -46.0 and d.y < 14.0

## 只有一只：憋一会儿，顶出来
func _build_up(dt: float) -> void:
	_knocking(dt, 0.18)
	if _plugs() >= 2 and jars.any(func(j: Dictionary) -> bool: return j.at == "in"):
		_go(HOLD)
		return
	if st >= float(spec.grace): _spit()

func _hold(dt: float) -> void:
	_knocking(dt, lerpf(0.3, 0.1, st / float(spec.hold)))
	if _plugs() < 2:                                     # 她站起来了，或者走开了
		_spit()
		return
	if st < float(spec.hold): return
	_go(POP)
	_quake(120.0)
	_sfx("box_pop")
	_sfx("hatch_close")
	for i: int in 34: _puff("top", i % 4 == 0)

func _knocking(dt: float, every: float) -> void:
	_tick += dt
	if _tick < every: return
	_tick = 0.0
	_sfx("lid_clink")
	_quake(10.0 + 22.0 * st)

## 一口气全喷出来：罐子滚回原处，她也给顶开
func _spit() -> void:
	_go(ROUND)
	t = 0.0
	_hop = 0
	_strong = true
	_sfx("box_pop")
	for j: Dictionary in jars: if j.at in ["in", "tip"]: _throw(j)
	if not _corked(): return
	var p: CharacterBody2D = main.player
	p.knock(_side(p.position.x - home.x))
	_choke()

func _side(x: float) -> int:
	return -1 if x < float(spec.door[0]) else 1

func _pop() -> void:
	if st >= 0.5: for j: Dictionary in jars: if j.at == "in": _throw(j)
	if st >= 0.8 and not _walls.is_empty():              # 烟散了，走得过去
		for b: StaticBody2D in _walls: b.queue_free()
		_walls.clear()
	var thud: float = float(spec.pop.thud)
	if st >= thud and _tick < 50.0:                      # 掉到坡后头去了
		_tick = 99.0
		_sfx("jar_thump")
		_quake(30.0)
	if st < float(spec.pop.sec) or jars.any(func(j: Dictionary) -> bool: return j.at == "fly"): return
	if is_instance_valid(_drone):
		law.drones.erase(_drone)
		_drone.led = null
		_drone.queue_free()
	_big_smoke(1.0)
	_give_back()
	_go(GONE)
	_puffs.clear()
	_back.queue_redraw()
	_front.queue_redraw()
	_tick = 0.0
	main.open_up(str(spec.flag))

func _near(at: Vector2, far := FAR) -> bool:
	return absf(main.player.position.x - home.x - at.x) < far and absf(main.player.feet().y - home.y - at.y) < 260.0

func _sfx(n: String) -> void:
	if _near(_v(spec.door)): law.sfx(n)

func _quake(v: float) -> void:
	if _near(_v(spec.door), 300.0): law._cam_v += Vector2(0, v)

# ================================================================ 烟推人
## 离门洞越近推得越使劲。只是推着退，脚底下跟着地走，不跳
func _wind(dt: float) -> void:
	var p: CharacterBody2D = main.player
	if main.busy or p.frozen or p.carried or p.state != "ground" or p.look.hide_state() != p.look.FREE: return
	var f: Vector2 = p.feet() - home
	for i: int in 2:
		var at: Vector2 = _v(spec.door if i == 0 else spec.shaft)
		var d: float = f.x - at.x
		if f.y < at.y - 50.0 or f.y > at.y + 24.0: continue
		var blow: bool = state == ROUND and t < float(spec.puff)
		var v := 0.0
		for q: Array in spec.gust if blow else spec.leak: v = maxf(v, float(q[1]) * (1.0 - smoothstep(float(q[0]) * 0.5, float(q[0]), absf(d))))
		if v <= 1.0: continue
		var way: float = -1.0 if d < 0.0 else 1.0
		if blow: v *= smoothstep(0.0, 0.25, t) * (1.0 - smoothstep(float(spec.puff) - 0.4, float(spec.puff), t))
		var was: float = area.floor_y(p.position.x, p.feet().y, 14.0)
		p.position.x += way * v * dt
		p.position.y += area.floor_y(p.position.x, p.feet().y, 14.0) - was
		if v > 60.0: _choke()

func _choke() -> void:
	if _cough < 1.7: return
	_cough = 0.0
	law.sfx("cough")

# ================================================================ 罐子
func _host() -> Node2D:
	for q: Node2D in area.touches: if str(q.spec.id) == str(spec.touch): return q
	return null

## 从 touch.gd 手里借过来。原来已经砸碎的，它坐上来这阵子又摆了一只
func _borrow() -> void:
	var h: Node2D = _host()
	if h == null: return
	for q: Dictionary in spec.jars:
		for one: Variant in h.things:
			if str(one.d.get("prop", "")) != str(q.prop) or one._idx < 0: continue
			var b: Dictionary = h.area.town.props[one._idx]
			var x: float = float(q.home)
			var y: float = _ground(x, 140.0 if int(q.side) > 0 else 110.0)
			if b.gone: h.area.town.put(str(b.spec.id), home + Vector2(x, y) + one._home)
			one.gone = true                                  # touch.gd 当它不在：踩不碎，踢不走
			one.mode = one.STAND
			one.lv = 0
			one.a = 0.0
			one.v = 0.0
			one._hold(false)
			jars.append({"t": one, "side": int(q.side), "home": x, "edge": float(q.edge), "w": float(one.pic.tight), "x": x, "y": y, "at": "out", "u": 0.0, "vy": 0.0, "from": Vector2.ZERO})
			_settle(jars[-1])

func _give_back() -> void:
	for j: Dictionary in jars:
		if not is_instance_valid(j.t.host): continue
		j.t.gone = false
		if state != POP: continue                            # 没演完就换了地方：不记，回来从头摆
		j.t.keep()
		j.t.host.file(j.t)
	jars.clear()

func _ground(x: float, y: float) -> float:
	return area.floor_y(home.x + x, home.y + y, 26.0) - home.y

func _throw(j: Dictionary) -> void:
	j.at = "fly"
	j.u = 0.0
	j.from = Vector2(j.x, j.y)
	_sfx("clay_flop")

func _jars(dt: float) -> void:
	for j: Dictionary in jars:
		match str(j.at):
			"out", "push": _shove(j, dt)
			"tip":                                            # 从窑顶边上翻下去，正好落在门洞口
				j.vy += 980.0 * dt
				j.y += j.vy * dt
				j.x = move_toward(j.x, float(spec.door[0]), 70.0 * dt)
				if j.y >= float(spec.door[1]) and is_equal_approx(j.x, float(spec.door[0])): _plug(j)
				j.y = minf(j.y, float(spec.door[1]))
			"in": j.t.lv = int(sin(st * 60.0) * 1.9) if state in [BUILD, HOLD] else 0
			"fly": _roll_out(j, dt)
		_settle(j)

func _plug(j: Dictionary) -> void:
	j.at = "in"
	j.vy = 0.0
	j.t.lv = 0
	_sfx("cup_set")

## 她顶着罐子往门洞推：每秒 60 像素（lid.json 的 push），她跟着慢下来
func _shove(j: Dictionary, dt: float) -> void:
	var p: CharacterBody2D = main.player
	var way: int = -int(j.side)
	var gap: float = (j.x - (p.position.x - home.x)) * way
	var want: float = j.w / 2.0 + 3.0
	var ok: bool = state == ROUND and t >= float(spec.puff) and p.state == "ground" and p.axis() == way and not main.busy and not p.frozen and not p.carried \
		and p.look.hide_state() == p.look.FREE and gap > 0.0 and gap < want + 5.0 and absf(p.feet().y - home.y - j.y) < 16.0
	if not ok:
		j.at = "out"
		j.t.lv = 0
		return
	if j.at != "push": _sfx("clay_rub")
	j.at = "push"
	var v: float = float(spec.push)
	j.x += way * v * dt
	j.y = _ground(j.x, j.y)
	j.t.lv = int(sin(j.x * 0.6) * 1.9)
	p.position.x = home.x + j.x - way * want
	p.velocity.x = way * v
	if p.look.has_method("pushing"): p.look.pushing(way, v)
	var stop: float = float(j.edge)
	if jars.any(func(o: Dictionary) -> bool: return o != j and o.at == "in") and int(j.side) > 0: stop += (j.w + 14.0) / 2.0      # 里头已经有一只：挨着它
	if (stop - j.x) * way > 0.0: return
	j.x = stop
	if absf(stop - float(spec.door[0])) < 1.0 or int(j.side) > 0: _plug(j)
	else:
		j.at = "tip"
		j.vy = 0.0
		_sfx("cup_clink")

## 给烟顶出来：飞一道弧，落地颠两下，转一圈，正好在原处站住
func _roll_out(j: Dictionary, dt: float) -> void:
	j.u = minf(j.u + dt / FLY_OUT, 1.0)
	var k: float = 1.0 - pow(1.0 - float(j.u), 2.0)
	j.x = lerpf(j.from.x, j.home, k)
	var flat: float = _ground(j.home, 140.0 if int(j.side) > 0 else 110.0)
	var hop: float = 34.0 * sin(PI * j.u / 0.6) if j.u < 0.6 else 9.0 * sin(PI * (j.u - 0.6) / 0.25) if j.u < 0.85 else 0.0
	j.y = lerpf(j.from.y, _ground(j.x, lerpf(j.from.y, flat, k)), smoothstep(0.0, 0.35, float(j.u))) - hop
	j.t.mode = j.t.ROLL
	j.t.turn = posmod(int(j.side) * int(k * 4.0), 4)
	if j.u < 1.0: return
	j.at = "out"
	j.t.mode = j.t.STAND
	j.t.turn = 0
	j.t.lv = 0
	j.y = _ground(j.x, flat)
	_sfx("cup_set")

## 摆到 touch.gd 那一件上：图、影子、她变身时照着谁变，都跟着走
func _settle(j: Dictionary) -> void:
	var one: RefCounted = j.t
	if not is_instance_valid(one.host): return
	var at: Vector2 = home + Vector2(j.x, j.y) - one.host._at
	var now: Array = [roundf(at.x), roundf(at.y), one.mode, one.turn, one.lv, one.host.area.town.props[one._idx].node]
	if now == j.get("was", []): return
	j["was"] = now
	one.x = at.x
	one.y = at.y
	one.shade = 1.0 if one.mode == one.STAND and j.at != "tip" else 0.0
	one._move_prop()
	one._dress()

# ================================================================ 烟
## 大烟囱自己的烟：它坐着就没有，冲开以后慢慢回来。两处画着它：跨块的那三张（stream.gd），和 air.json 的那一缕
func _big_smoke(k: float) -> void:
	if not is_instance_valid(area) or area.stream == null: return
	for w: Dictionary in area.stream.wides:
		if is_instance_valid(w.node) and str(w.spec.pic).contains("大烟囱_"): w.node.modulate.a = k
	if k == _smoke_k: return
	if is_instance_valid(main.air) and main.air.spec.has("烟"):
		for s: Dictionary in main.air.spec["烟"]:
			if str(s["名"]) != "大烟囱": continue
			if _smoke_k < 0.0: _much = int(s["颗"])
			s["颗"] = roundi(_much * k)
	_smoke_k = k

## 每秒从各个口出几团：门洞、通风井底下、烟囱口（冲开以后）
func _step_smoke(dt: float) -> void:
	for q: Dictionary in _puffs:
		q.age += dt
		q.v *= maxf(1.0 - float(q.drag) * dt, 0.0)
		q.v.y -= float(q.up) * dt
		q.v.x += 7.0 * dt
		q.p += q.v * dt
	_puffs = _puffs.filter(func(q: Dictionary) -> bool: return q.age < q.life)
	var blow: bool = state == ROUND and t < float(spec.puff)
	var door: float = 0.0 if state == POP else 3.0 if state in [BUILD, HOLD] else (120.0 if _strong else 85.0) * (1.0 - smoothstep(float(spec.puff) - 0.6, float(spec.puff), t)) + 5.0 if blow else 5.0
	_flow("door", door, blow, dt)
	_flow("shaft", door, blow, dt)
	if wall != null and state != POP: _flow("crack", 1.6, false, dt)      # 砖缝里往外渗
	_flow("top", 0.0 if state != POP else 40.0 * (1.0 - smoothstep(1.2, float(spec.pop.sec), st)), true, dt)

func _flow(from: String, many: float, hard: bool, dt: float) -> void:
	var at: Vector2 = _v(spec.sit) if from == "top" else wall.crack(0) if from == "crack" else _v(spec[from])
	if many <= 0.0 or absf(area.origin.x + 240.0 - home.x - at.x) > FAR or absf(area.origin.y + 135.0 - home.y - at.y) > 330.0:
		_owe[from] = 0.0
		return
	_owe[from] = float(_owe.get(from, 0.0)) + many * dt
	while _owe[from] >= 1.0:
		_owe[from] -= 1.0
		_puff(from, hard)

func _puff(from: String, hard: bool) -> void:
	var r := func(a: float, b: float) -> float: return _rng.randf_range(a, b)
	var q := {"age": 0.0, "row": 1 if hard and _rng.randf() < 0.6 else 0, "front": _rng.randf() < 0.45, "n": _rng.randi() % 8}
	match from:
		"top":                                               # 又粗又直的一根
			q["p"] = _v(spec.sit) + Vector2(r.call(-9.0, 9.0), 16.0)
			q["v"] = Vector2(r.call(-14.0, 14.0), r.call(-330.0, -170.0))
			q["drag"] = 1.5
			q["up"] = 26.0
			q["life"] = r.call(1.6, 2.6)
			q["front"] = false
		"crack":                                             # 细细一缕，贴着墙往上
			q["p"] = wall.crack(_rng.randi() % 4)
			q["v"] = Vector2(_rng.randf_range(-3.0, 3.0), _rng.randf_range(-12.0, -6.0))
			q["drag"] = 0.4
			q["up"] = 4.0
			q["life"] = _rng.randf_range(1.6, 2.4)
			q["front"] = false
		_:
			var at: Vector2 = _v(spec[from])
			var way: float = -1.0 if _rng.randf() < 0.5 else 1.0
			q["p"] = at + Vector2(r.call(-5.0, 5.0), r.call(-24.0, -6.0))
			q["v"] = Vector2(way * r.call(15.0, 190.0), r.call(-70.0, 6.0)) if hard else Vector2(r.call(-12.0, 12.0), r.call(-24.0, -10.0))
			q["drag"] = 1.9 if hard else 0.5
			q["up"] = 22.0 if hard else 7.0
			q["life"] = r.call(1.5, 2.5) if hard else r.call(1.8, 2.8)
	_puffs.append(q)

## 颜色照天色来，和 air_life.gd 的 _smoke 一个算法，压暗一档：这是憋出来的浓烟
func _draw_smoke(on_: Node2D) -> void:
	var air: Node = main.air
	var ready_: bool = is_instance_valid(air) and air.on and air.now.has("亮")
	var tone: Vector3 = (air.now["亮"] as Vector3).lerp(air.now["暗"], float(air.now["底"]) * 0.8) if ready_ else Vector3.ONE
	for q: Dictionary in _puffs:
		if bool(q.front) != (on_ == _front): continue
		var a: float = q.age / q.life
		var row: int = q.row
		var k: int = clampi((3 if row == 1 else 1) + int(a * 6.0), 0, 7)
		var fog: float = 0.06 + 0.36 * a
		var c: Vector3 = tone * Vector3(1.05, 1.0, 0.92) * (0.46 + 0.035 * int(q.n)) * (1.0 - fog)
		if ready_: c += (air.now["气色"] as Vector3) / MID[row] * fog
		on_.draw_texture_rect_region(_tex, Rect2((q.p as Vector2).floor() - Vector2(20, 20), Vector2(40, 40)), Rect2(k * 40, row * 40, 40, 40), Color(c.x, c.y, c.z, 0.86 * (1.0 - floorf(a * 5.0) / 5.0 * 0.75)))
