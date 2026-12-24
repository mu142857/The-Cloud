extends Node
## 帝国警察的公家事：谁跟谁一组、时间表、哨声传给谁、抓到以后送到哪、查人的桌子；还有能偷东西的摊子。people.gd 建一个。
## 单个警察怎么想在 police.gd，偷窃小游戏在 steal_game.gd，摊前说话在 stall_talk.gd，包和「偷来的」标记在 economy.gd。
##
## 数据是星球（或者自测地图的 cast）里的 police，坐标和 patrols 一样写块内的：
##   officers [{id, type "beat" 巡逻 / "check" 查人 / "boss" 管事, who 长相, zone 哪一片, pair 同一组写同一个名字,
##              posts [{when [哪几段], area 块, at, y, from, to, facing, act, house, keep [最远追到哪]}]}]   没有这一段的 post = 这时候不在
##       act：walk / stand / sit 看得见；nap 睡着、busy 低头数东西 看不见（附近吹哨会醒）
##   tables [{id, zone, area, at [左上角], size [w, h], slots [[x, y]…]}]     扣下的东西摆在这里，每片一张
##   out    [{zone, area, at, y, facing}]                                     被抓了在这里放下，每片一个
##   stalls [{id, owner economy.json 里的人, area, at 摊主站哪, y, stand 她站哪, bag [x, y], when}]
## 一天四段：main.set_part() 换一段，people.reset() 会叫 reset()，这里照新的一段重排。

const ECONOMY := preload("res://scripts/economy.gd")
const TALK := preload("res://scripts/stall_talk.gd")
const STEAL := preload("res://scripts/steal_game.gd")
const GAP := 34.0                    # 一组两个人隔多远
const LEG := 150.0                   # 走多远停一下回头看
const HANG := 40.0                   # 她被拎着时，手离脚底多远
const WALK_OFF := 1.2                # 拎着走几秒，画面才蒙上土色
const NEAR_OUT := 90.0               # 落点这么近就一路拎过去，不蒙

var main: Node
var eco: RefCounted                  # 整个游戏就这一份包
var beats := {}                      # 组名 → Beat
var tables: Array[Dictionary] = []   # {key, zone, rect, slots, icons}
var outs: Array[Dictionary] = []     # {zone, at, facing}
var stalls: Array[Dictionary] = []   # {id, owner, at, y, stand, bag, zone}
var truce := 0.0                     # 刚被放下：这么多秒没人看她
var carrying: Node2D                 # 正拎着她的那个
var cam_off := Vector2.ZERO          # 镜头挪开多少（main._cam_target 加上）
var talk: Node2D
var game: Control                    # 偷窃小游戏，开着的时候才有
var at_stall := {}                   # 正在哪个摊前
var caught_n := 0                    # 被抓了几次（自测看）
var whistles := 0
var _claimed: Array = []             # 刚有人凑近看过的地方 [x, 到什么时候]
var _icons: Node2D                   # 桌上的东西
var _flying: Array = []              # 正在飞的小东西 {tex, from, to, t, sec}
var _cam_to := Vector2.ZERO
var _cam_v := Vector2.ZERO

# ================================================================ 时间表
## 一组人的时间表：一段一段，走完从头再来。所有人都是「现在第几秒」的函数，没有别的状态
class Beat:
	var segs: Array = []                 # {sec, u0, u1, faces [每个人], steps [每个人]}
	var total := 0.0
	var t := 0.0
	var n := 1
	var still := 0.0                     # 不走动的站在哪
	var men := {}                        # 第几个 → 在场的人

	func add(sec: float, u0: float, u1: float, faces: Array, steps: Array) -> void:
		segs.append({"sec": sec, "u0": u0, "u1": u1, "faces": faces, "steps": steps, "from": total})
		total += sec

	func _seg() -> Dictionary:
		var at := fposmod(t, total)
		for s in segs: if at < s.from + s.sec: return s
		return segs[-1]

	func x_of(i: int) -> float:
		var s := _seg()
		var u := lerpf(s.u0, s.u1, clampf((fposmod(t, total) - s.from) / s.sec, 0.0, 1.0))
		return u + (GAP if n == 2 and i == 0 else 0.0)

	func now(i: int) -> Dictionary:
		var s := _seg()
		return {"facing": s.faces[i], "step": s.steps[i], "speed": absf(s.u1 - s.u0) / s.sec}

	## 有没有哪个同伴正被惊动
	func startled(me: Node2D) -> Node2D:
		for m in men.values():
			if m != me and is_instance_valid(m) and m.state != m.CALM: return m
		return null

	func tick(dt: float) -> void:
		for m in men.values(): if is_instance_valid(m) and m.state != m.CALM: return
		t += dt

## 巡逻：甲在 u + 34，乙在 u。往哪边走，那边的人就是前面那个
static func walk_beat(from: float, to: float, n: int, r: Dictionary) -> Beat:
	var b := Beat.new()
	b.n = n
	var P := POLICE.PAUSE
	var T := POLICE.TURN
	var H := POLICE.HOLD
	var W := POLICE.WALK
	var end := to - (GAP if n == 2 else 0.0)
	for dir in [1, -1]:
		var a := from if dir > 0 else end
		var z := end if dir > 0 else from
		var front := 0 if dir > 0 or n == 1 else 1
		var rear := 1 - front if n == 2 else front
		var both := func(v) -> Array: return [v, v]
		var one := func(i: int, v, rest) -> Array: return [v if i == 0 else rest, v if i == 1 else rest]
		var legs := maxi(1, roundi(absf(z - a) / LEG))
		for k in legs:
			var u0 := lerpf(a, z, float(k) / legs)
			var u1 := lerpf(a, z, float(k + 1) / legs)
			b.add(maxf(absf(u1 - u0) / float(r.walk), 0.01), u0, u1, both.call(dir), both.call(W))
			if k == legs - 1: break
			b.add(float(r.pause), u1, u1, both.call(dir), both.call(P))              # 后面那个回头看身后，前面的接着看前面
			b.add(float(r.turn), u1, u1, both.call(dir), one.call(rear, T, H))
			b.add(float(r.glance), u1, u1, one.call(rear, -dir, dir), both.call(H))
			b.add(float(r.turn), u1, u1, one.call(rear, -dir, dir), one.call(rear, T, H))
		b.add(float(r.pause), z, z, both.call(dir), both.call(P))                       # 到头：一个先转，另一个等他转好了再转
		b.add(float(r.turn), z, z, both.call(dir), one.call(front, T, H))
		if n == 2:
			b.add(float(r.pause), z, z, one.call(front, -dir, dir), both.call(H))
			b.add(float(r.turn), z, z, one.call(front, -dir, dir), one.call(rear, T, H))
		b.add(0.2, z, z, both.call(-dir), both.call(P))
	return b

## 守着不走的
static func post_beat(at: float, facing: int, act: String, r: Dictionary) -> Beat:
	var b := Beat.new()
	b.still = at
	var add := func(sec: float, f: int, s: int) -> void: b.add(sec, at, at, [f, f], [s, s])
	match act:
		"nap": add.call(10.0, facing, POLICE.NAP)
		"busy": add.call(10.0, facing, POLICE.BUSY)
		"sit":
			add.call(float(r.hold), facing, POLICE.HOLD)
			add.call(float(r.pre), facing, POLICE.PRE)
			add.call(float(r.stamp), facing, POLICE.BUSY)
		_:
			for k in [[facing, float(r.hold)], [-facing, float(r.hold) * 0.6]]:
				add.call(k[1], k[0], POLICE.HOLD)
				add.call(float(r.pre), k[0], POLICE.PRE)
				add.call(float(r.turn), k[0], POLICE.TURN)
	return b

const POLICE := preload("res://scripts/police.gd")

# ================================================================ 摆场
func _ready() -> void:
	name = "Law"
	eco = ECONOMY.new()
	eco.new_game("canyon")
	process_physics_priority = -1                 # 时间表先走，人再照着走
	_boot.call_deferred()

## 自测：--lawtest=sight / chase / caught / ways / steal
func _boot() -> void:
	for a in OS.get_cmdline_user_args():
		if not a.begins_with("--lawtest"): continue
		var t: Node = load("res://scripts/law_selftest.gd").new()
		t.main = main
		t.law = self
		add_child(t)
		t.call_deferred("run")
		return

func book() -> Dictionary:
	var from: Dictionary = main.world.planets.get(main.planet_of.get(main.area.id, ""), {})
	if not main.area.book.get("cast", {}).is_empty(): from = main.area.book.cast
	return from.get("police", {})

func _now(s: Dictionary) -> bool:
	return not s.has("when") or main.part in s.when

## 这一段谁当班，每人一条，坐标还是块内的。people.gd 拿去换算、上场
func on_duty() -> Array:
	var out := []
	var seen := {}
	for o in book().get("officers", []):
		for p in o.get("posts", []):
			if not _now(p): continue
			var q: Dictionary = o.duplicate()
			q.erase("posts")
			q.merge(p, true)
			q["kind"] = "police"
			q["who"] = str(o.get("who", main.world.police_rules.who.get(o.type, "sand_pacer")))
			q["group"] = str(o.get("pair", o.id))
			q["i"] = int(seen.get(q.group, 0))
			seen[q.group] = q.i + 1
			out.append(q)
			break
	for q in out: q["n"] = mini(2, seen[q.group])
	return out

func reset() -> void:
	beats.clear()
	tables.clear()
	outs.clear()
	stalls.clear()
	_claimed.clear()
	truce = 0.0
	if _icons and is_instance_valid(_icons): _icons.queue_free()
	_icons = null
	if main.area == null or book().is_empty(): return
	_icons = Node2D.new()
	_icons.name = "Tables"
	_icons.z_index = main.area.chen_z - 1
	_icons.draw.connect(_draw_icons)
	main.area.add_child(_icons)
	var b := book()
	for s in b.get("tables", []):
		var o: Vector2 = main.people.corner(s.area)
		if o.x == INF: continue
		tables.append({"key": "%s/%s" % [s.area, s.id], "zone": str(s.get("zone", "")), "rect": Rect2(o + main.area.v(s.at), main.area.v(s.size)),
			"slots": s.slots.map(func(p): return o + main.area.v(p)), "shown": {}})
	for s in b.get("out", []):
		var o: Vector2 = main.people.corner(s.area)
		if o.x != INF: outs.append({"zone": str(s.get("zone", "")), "at": o + Vector2(s.at, s.y), "facing": int(s.get("facing", 1))})
	for s in b.get("stalls", []):
		var o: Vector2 = main.people.corner(s.area)
		if o.x == INF or not _now(s): continue
		stalls.append({"id": "%s/%s" % [s.area, s.id], "owner": str(s.owner), "at": o.x + s.at, "y": o.y + s.y, "stand": o.x + s.stand, "bag": o + main.area.v(s.bag)})

## 警察上场：认自己的组
func join(o: Node2D, spec: Dictionary) -> void:
	var g := str(spec.group)
	if not beats.has(g):
		var r: Dictionary = o.rule
		if o.type == "beat":
			var b := walk_beat(minf(spec.from, spec.to), maxf(spec.from, spec.to), int(spec.n), r)
			var best := [INF, 0.0]
			for k in int(b.total / 0.2):                 # 从数据里写的地方、写的方向开始走
				b.t = k * 0.2
				var d := absf(b.x_of(0) - float(spec.at)) + (0.0 if b.now(0).facing == int(spec.get("facing", 1)) and b.now(0).step == POLICE.WALK else 1000.0)
				if d < best[0]: best = [d, b.t]
			b.t = best[1]
			beats[g] = b
		else: beats[g] = post_beat(float(spec.at), int(spec.get("facing", 1)), o.act, r)
	o.beat = beats[g]
	o.who_i = int(spec.i)
	o.beat.men[o.who_i] = o
	o._calm_now()

func police() -> Array:
	return main.patrols.filter(func(p): return is_instance_valid(p) and p is POLICE)

func table_of(zone: String) -> Dictionary:
	for t in tables: if t.zone == zone: return t
	return {}

func out_of(zone: String) -> Dictionary:
	for t in outs: if t.zone == zone: return t
	return {}

# ================================================================ 每帧
func _physics_process(dt: float) -> void:
	if main.area == null: return
	for b in beats.values(): b.tick(dt)
	if carrying == null: truce = maxf(truce - dt, 0.0)
	_claimed = _claimed.filter(func(c): return c[1] > main.clock)
	# 镜头：带弹簧的平滑，起步和停下都是慢的
	_cam_v += ((_cam_to - cam_off) * 36.0 - _cam_v * 12.0) * dt
	cam_off += _cam_v * dt
	for f in _flying: f.t += dt
	_flying = _flying.filter(func(f): return f.t < f.sec)
	if _icons:
		for t in tables:
			var have: Dictionary = eco.on_table(t.key)
			for id in t.shown.keys(): if not have.has(id): t.shown.erase(id)
			for id in have: t.shown[id] = minf(float(t.shown.get(id, 0.0)) + dt / 0.4, 1.0)      # 不是一下冒出来
		_icons.queue_redraw()
	if game: _watch_thief()
	if main.busy or main.player.frozen or main.player.state != "ground" or main.player.locked: return
	if not main.player.tapped("interact"): return
	var t := table_here()
	var s := stall_here()
	if not t.is_empty(): take(t)
	elif not s.is_empty(): open_stall(s)

func _process(dt: float) -> void:
	if talk: talk.tick(dt)

func hints() -> PackedStringArray:
	var out := PackedStringArray()
	if main.busy or main.player.state != "ground" or main.player.locked: return out
	if not table_here().is_empty(): out.append(main.word("hint_table"))
	elif not stall_here().is_empty(): out.append(main.word("hint_stall"))
	return out

## 离画面 80 像素以外：没人看得见
func unseen(p: Vector2) -> bool:
	return not Rect2(main.cam_pos, main.VIEW).grow(80.0).has_point(p)

func sfx(n: String) -> void:
	var path := "res://audio/sfx/%s.wav" % n
	if DisplayServer.get_name() == "headless" or not ResourceLoader.exists(path): return
	var a := AudioStreamPlayer.new()
	a.stream = load(path)
	a.volume_db = -6.0
	add_child(a)
	a.play()
	a.finished.connect(a.queue_free)

# ================================================================ 哨声、找东西
## 附近、和他同一层的人才过来
func whistle(from: Node2D, x: float) -> void:
	whistles += 1
	sfx("whistle")
	for o in police():
		if o == from or absf(o.position.x - from.position.x) > float(o.rule.hear): continue
		if absf(float(o.ground_fn.call(from.position.x)) + 1.0 - from.position.y) > 30.0: continue
		o.hear(x)

## 他跟丢以后要凑近看的东西 [x, 半宽]：最近的两件小物件，加上她变的那件。别人刚看过的不再看
func things_near(o: Node2D) -> Array:
	var out := []
	var p: Node2D = main.player
	if p.look.disguised() and absf(p.position.x - o.last_x) < 140.0 and o.can_walk_to(p.position.x, p.position.y) and not _is_claimed(p.position.x):
		out.append([p.position.x, 12.0])
	var props := []
	if main.area.town:
		for k in main.area.town._live:
			for i in main.area.town.props_in(k):
				var q: Dictionary = main.area.town.props[i]
				if q.node == null or not main.area.town.shown(q): continue
				var w: float = q.node.texture.get_width()
				var x: float = q.spec.at[0] + w / 2.0
				if absf(x - o.last_x) > 110.0 or w > 80.0 or absf(x - p.position.x) < 16.0 and not out.is_empty(): continue
				if not o.can_walk_to(x, q.spec.at[1] + q.node.texture.get_height()) or _is_claimed(x): continue
				props.append([x, w / 2.0])
	props.sort_custom(func(a, b): return absf(a[0] - o.last_x) < absf(b[0] - o.last_x))
	out.append_array(props.slice(0, 2))
	out.sort_custom(func(a, b): return a[0] * o.facing < b[0] * o.facing)
	if not out.is_empty() and absf(out[-1][0] - o._x) < absf(out[0][0] - o._x): out.reverse()
	for s in out: _claimed.append([s[0], main.clock + 6.0])
	return out

func _is_claimed(x: float) -> bool:
	return _claimed.any(func(c): return absf(c[0] - x) < 10.0)

# ================================================================ 被抓
func _over(sec: float, step: Callable) -> void:
	var t := 0.0
	while t < sec:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		step.call(minf(t / sec, 1.0))

static func _soft(k: float) -> float:
	return k * k * (3.0 - 2.0 * k)

## 她被拎着的时候脚底在哪：吊在他手下面，轻轻晃
func _grip(o: Node2D) -> Vector2:
	return o.position + o.look.hand(o.facing) + Vector2(sin(main.clock * 5.0) * 1.5, HANG)

func _step(o: Node2D, dir: int, px: float) -> void:
	o.facing = dir
	o._x += dir * px
	o._stand()

func catch_her(o: Node2D) -> void:
	if main.busy or carrying: return              # 正在过门：他就站在跟前等
	carrying = o
	caught_n += 1
	main.busy = true
	_carry(o)

func _carry(o: Node2D) -> void:
	var p: CharacterBody2D = main.player
	var area: Node2D = main.area
	truce = 1.0
	p.frozen = true
	p.look.cancel_hide()
	p.locked = false
	for q in police(): if q != o: q.stand_down()
	o._go(o.HELD)
	o.held_pose = "grab"
	o.facing = 1 if p.position.x >= o.position.x else -1
	sfx("pat")
	# 够到、拎起来，偷来的东西一件件掉出来落到他手里
	await _over(0.18, func(_k): pass)
	p.carried = true
	p.facing = o.facing
	var from := p.position
	var table := table_of(o.zone)
	if not table.is_empty():
		var k := 0
		var lost: Dictionary = eco.seize(table.key).taken
		for id in lost:
			_flying.append({"id": id, "from": from + Vector2(0, -26), "to": o.position + Vector2(o.facing * 6, -24), "t": -0.12 * k, "sec": 0.5})
			k += 1
		for id in lost: table.shown[id] = -4.0          # 他还没走到桌子那儿，先不露面
	await _over(0.45, func(k): p.position = from.lerp(_grip(o), _soft(k)))
	o.held_pose = "carry"
	var out := out_of(o.zone)
	var goal: float = out.at.x if not out.is_empty() else o._x + o.facing * 40.0
	var dir := 1 if goal > o._x else -1
	if dir != o.facing:                               # 转身：她跟着荡到另一边
		var was := _grip(o) - o.position
		o.facing = dir
		await _over(0.35, func(k): p.position = o.position + was.lerp(_grip(o) - o.position, _soft(k)))
	p.facing = dir
	var walk := float(o.rule.walk)
	var carry := func(_k): 
		_step(o, dir, walk * get_physics_process_delta_time())
		p.position = _grip(o)
	var left := absf(goal - dir * 13.0 - o._x)
	if out.is_empty() or left <= NEAR_OUT and absf(float(o.ground_fn.call(goal)) - out.at.y) < 30.0:
		await _over(maxf(left / walk, 0.1), carry)
	else:
		await _over(WALK_OFF, carry)
		var black: Color = main.fade.color
		main.fade.color = main.DUST
		await _over(0.5, func(k):
			carry.call(k)
			main.fade.modulate.a = _soft(k))
		if absf(float(o.ground_fn.call(goal)) - out.at.y) >= 30.0: o.ground_fn = area.ground_line(out.at)
		o.bounds = Vector2(minf(o.bounds.x, goal - 60.0), maxf(o.bounds.y, goal + 60.0))
		o._x = goal - dir * (13.0 + walk * 1.3)
		o._stand()
		p.position = _grip(o)
		cam_off = Vector2.ZERO
		main.snap_cam()
		await _over(1.3, func(k):
			carry.call(k)
			main.fade.modulate.a = 1.0 - _soft(minf(k * 2.0, 1.0)))
		main.fade.modulate.a = 0.0
		main.fade.color = black
	# 放下
	o.held_pose = "putdown"
	from = p.position
	var to := Vector2(goal, float(o.ground_fn.call(goal)) - 1.0) if not out.is_empty() else Vector2(p.position.x, float(o.ground_fn.call(p.position.x)) - 1.0)
	await _over(0.35, func(k): p.position = from.lerp(to, _soft(k)))
	p.carried = false
	p.place(to)
	if not out.is_empty(): p.facing = out.facing
	p.frozen = false
	main.busy = false
	carrying = null
	truce = 5.0                                       # 他转身走远之前不会又抓一次
	o._go(o.GIVEUP)

# ================================================================ 查人的桌子
func table_here() -> Dictionary:
	var f: Vector2 = main.player.feet()
	for t in tables:
		if f.x > t.rect.position.x - 14.0 and f.x < t.rect.end.x + 14.0 and absf(f.y - t.rect.end.y) < 12.0 and not eco.on_table(t.key).is_empty(): return t
	return {}

## 拿回一件（一次一件：拿得越多，在他眼皮底下待得越久）
func take(t: Dictionary) -> Dictionary:
	var id: String = eco.on_table(t.key).keys()[0]
	var r: Dictionary = eco.take_back(t.key, id)
	if r.ok:
		_flying.append({"id": id, "from": t.slots[0], "to": main.player.position + Vector2(0, -20), "t": 0.0, "sec": 0.3})
		sfx("pickup")
	return r

## 世界里的小图标。art/items/<物品>.png 有就用，没有先画一个小色块（正式图还没画）
static func icon(id: String) -> Texture2D:
	var path := "res://art/items/%s.png" % id
	return load(path) if ResourceLoader.exists(path) else null

static func stand_in(id: String) -> Color:
	return Color.from_hsv(fposmod(id.hash() * 0.000137, 1.0), 0.42, 0.72)

func _put_icon(id: String, foot: Vector2, a := 1.0) -> void:
	var t := icon(id)
	foot = foot.round()
	if t: _icons.draw_texture(t, foot - Vector2(roundf(t.get_width() / 2.0), t.get_height()), Color(1, 1, 1, a))
	else:
		_icons.draw_rect(Rect2(foot - Vector2(4, 8), Vector2(8, 8)), Color(stand_in(id).darkened(0.45), a))
		_icons.draw_rect(Rect2(foot - Vector2(3, 7), Vector2(6, 6)), Color(stand_in(id), a))

func _draw_icons() -> void:
	for t in tables:
		var have: Dictionary = eco.on_table(t.key)
		var k := 0
		for id in have:
			for j in have[id]:                         # 一格摆不下就往上摞
				_put_icon(id, t.slots[k % t.slots.size()] - Vector2(0, 7 * (k / t.slots.size())), clampf(t.shown.get(id, 0.0), 0.0, 1.0))
				k += 1
	for f in _flying:
		if f.t < 0.0: continue
		var k: float = f.t / f.sec
		_put_icon(f.id, f.from.lerp(f.to, _soft(k)) - Vector2(0, 16.0 * sin(k * PI)))

# ================================================================ 摊子：走近 → 说话 → 买 / 偷
func stall_here() -> Dictionary:
	var f: Vector2 = main.player.feet()
	for s in stalls: if absf(f.x - s.stand) < 18.0 and absf(f.y - s.y) < 12.0: return s
	return {}

## 走到摊前站好，镜头滑到两个人中间，摊主开口。整个过程街上的人照样走
func open_stall(s: Dictionary) -> void:
	at_stall = s
	main.busy = true
	var p: CharacterBody2D = main.player
	p.frozen = true
	var mid := (float(s.stand) + float(s.at)) / 2.0
	_cam_to = Vector2(mid - 240.0 + main.FOOT_ON_SCREEN.x - float(s.stand), 0)
	for i in 90:                                      # 自己走两步站到位
		var left: float = s.stand - p.position.x
		var brake: float = p.velocity.x * p.velocity.x * p.DECEL_TIME / (2.0 * p.RUN_SPEED)
		if absf(left) < 4.0 and absf(p.velocity.x) < 1.0: break
		p.lead = int(signf(left)) if absf(left) > brake + 2.0 else 0
		await get_tree().physics_frame
		if carrying: return _leave_stall()
	p.lead = 0
	p.facing = 1 if s.at > s.stand else -1
	talk = TALK.new()
	talk.law = self
	talk.stall = s
	talk.steal.connect(_start_steal)
	talk.done.connect(_leave_stall)
	main.ui.add_child(talk)
	talk.open(true)

func _leave_stall() -> void:
	if talk: talk.queue_free()
	talk = null
	at_stall = {}
	_cam_to = Vector2.ZERO
	main.player.lead = 0
	if carrying: return
	main.player.frozen = false
	main.busy = false

## 拉链把眼前这幅画面拉开，底下就是他的包
func _start_steal() -> void:
	if talk: talk.queue_free()
	talk = null
	game = STEAL.new()
	game.law = self
	game.owner_id = at_stall.owner
	game.closed.connect(_end_steal)
	main.ui.add_child(game)
	game.open()

func _end_steal() -> void:
	game.queue_free()
	game = null
	_leave_stall()

## 偷的时候街上照样有警察：往这边走近了摊主先看见，会嘀咕一句；真看见她了就吹哨，手只能马上抽出来
func _watch_thief() -> void:
	var p: Vector2 = main.player.position
	var level := 0
	for o in police():
		if o.state in [o.ALERT, o.WHISTLE, o.CHASING]: level = 2
		elif o.state == o.NOTICE: level = maxi(level, 1)
		elif o.can_walk_to(p.x, p.y) and (p.x - o.position.x) * o.gaze() > 0.0 and absf(p.x - o.position.x) < float(o.rule.reach) + 90.0 and not o.blind(): level = maxi(level, 1)
	game.danger = level
