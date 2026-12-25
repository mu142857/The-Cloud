extends Node2D
## 小耳朵：暗渠里吊在洞顶的帝国喇叭花，上下两层各两只，堵着往塌井去的路。没有眼睛，只听。
## 设计在 ../云/docs/砂岩星球/玩法_打通和时机.md 第四节第三段；数在 data/ears.json。law.gd 建，挂在区域底下。坐标全是镇坐标。
##
## 听见：hear 以内跑、跳、落地都算，攒够 wake 秒就醒。站住不会消，等大喝水的吼一次才归零。变成东西也没用，它不看。爬梯子没声音。
## 醒了：花口翻开喷一口气，把她吹回那只耳朵前头，坐在地上晕一会儿，前后 2.5 秒（daze）。晕着的时候按键，抖一抖身上的灰。不扣东西。
## 过去：大喝水的一口气九秒半，最后四秒在吼。吼的时候它听不见，花口缩起来抖，墙灰往下掉；灰稀了就是快停了。
## 怎么学会：每层一只老鼠。她走近了，老鼠在静的时候跑，被喷回来；吼的时候跑，过去了。
## 清掉：顺着管子往东有一个松了的接头，拔下来，这一层两只都瘪了，老鼠也不躲了。拔也响，也得挑吼的时候。记在存档里（flag），以后一直通。
##   以后大喝水的清掉了（breath.gone），全都跟着睡。
## 图还没有，画的是替身，每样一个函数。要的图写在笔记夹 缺的图_小耳朵.md。

const DATA := "res://data/ears.json"
const ROAR := "res://audio/sfx/drinker_roar.wav"       # 替身，tools/roar_make.py 合成的
const DARK := Color8(31, 21, 25)
const MID := Color8(104, 62, 54)
const SKIN := Color8(132, 82, 72)
const LIT := Color8(236, 170, 128)
const GRIT := Color8(196, 138, 104)
const FUR := Color8(74, 50, 44)

var law: Node
var main: Node
var area: Node2D
var all: Dictionary
var home: Vector2 = Vector2.ZERO
var floors: Array[Dictionary] = []     # 数据里那几样，外加 {ears: [], rat, act 拔管子那个按键, gone 0～1 瘪了几成}
var caught_n: int = 0

var _hit: Dictionary = {}                         # 正把她吹回去：{ear, t, a 从哪, b 到哪, side}
var _pull: Dictionary = {}                        # 正在拔：{floor, t}
var _drag: Dictionary = {}                        # 老鼠拽着她跑：{floor, way, to 跑到哪}
var _digger: Node2D                    # 下午在两只中间淘泥的
var _plug: Node2D                      # 他耳朵里那两团布
var _full: float = 0.0                 # 包满了捡不动：还说几秒
var _tick: float = 0.0                       # 形状十分之一秒换一次，走路和飞是平滑的
var _roar: AudioStreamPlayer
var _was_loud: bool = false

func build(l: Node) -> void:
	law = l
	main = l.main
	area = main.area
	name = "Ears"
	home = area.book.home_at
	position = home
	all = book()
	z_index = area.chen_z - int(area.town.Z.player) + int(area.town.Z.out_prop)
	for f: Dictionary in all.floors:
		var g: Dictionary = f.duplicate()
		g["ears"] = []
		for x: float in f.at: g.ears.append({"x": float(x), "heard": 0.0, "side": 0, "perk": 0.0, "turn": 0.0, "puff": 0.0, "deaf": 0.0, "blown": 9.0, "rat": 0.0, "turn_to": 1.0, "show": {}})
		g["rat"] = {"side": -1, "x": _den(f, -1), "st": "wait", "t": 0.0, "x0": 0.0, "tried": false, "face": 1}
		g["gone"] = 1.0 if _off(f) else 0.0
		g["act"] = {}
		g["fails"] = 0                                         # 连着被喷几次，过去了归零
		g["came"] = -1                                         # 上回被喷时从哪头来的
		g["alert"] = false                                     # 喷过以后还竖着，到下一声吼
		g["spit"] = 9.0 if main.flag(str(f.flag)) else -1.0     # 拔下来几秒了
		if not _off(f):
			g.act = {"at": "", "pos": home + Vector2(float(f.joint), _ground(float(f.joint), float(f.y))), "flag": str(f.flag), "kind": "拔下来", "other": Vector2(INF, INF), "run": str(f.id), "pic": {}, "pic_at": Vector2.ZERO, "by": self}
			area.actions.append(g.act)
		floors.append(g)
	if DisplayServer.get_name() != "headless" and ResourceLoader.exists(ROAR):
		_roar = AudioStreamPlayer.new()
		_roar.stream = load(ROAR)
		add_child(_roar)
	process_physics_priority = 12                              # 等她走完这一帧

func _exit_tree() -> void:
	for f: Dictionary in floors: if not f.act.is_empty(): area.actions.erase(f.act)
	if is_instance_valid(main) and not _drag.is_empty(): _drop_drag()
	if is_instance_valid(main) and not (_hit.is_empty() and _pull.is_empty()): _let_go()
	if is_instance_valid(_digger): _digger.led = {}

static func book() -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(DATA))

# ================================================================ 大喝水的那口气
static func beat(b: Dictionary) -> float:
	return float(b.suck) + float(b.stop) + float(b.blow)

## 这一口气第几秒。吸从 0 开始
static func breath(b: Dictionary, clock: float) -> float:
	return fposmod(clock, beat(b))

## 吼了几秒；没在吼是 -1
func roar_t() -> float:
	if main.flag(all.breath.gone): return -1.0
	var t: float = breath(all.breath, main.clock) - float(all.breath.suck) - float(all.breath.stop)
	return t if t >= 0.0 else -1.0

func _off(f: Dictionary) -> bool:
	return main.flag(str(f.flag)) or main.flag(all.breath.gone)

func _ground(x: float, near: float) -> float:
	return area.floor_y(home.x + x, home.y + near, 40.0) - home.y

func _den(f: Dictionary, side: int) -> float:
	return float(f.at[0]) - float(all.rat.away) if side < 0 else float(f.at[-1]) + float(all.rat.away)

# ================================================================ 她能做的：拔管子
func why_not(_a: Dictionary) -> String:
	return ""

func run(what: String) -> bool:
	if not (_hit.is_empty() and _pull.is_empty() and _drag.is_empty()): return false
	for f: Dictionary in floors:
		if f.id != what or _off(f): continue
		_pull = {"floor": f, "t": 0.0, "heard": false}
		main.player.frozen = true
		law.sfx("wire_scrape")
		return true
	return false

func _pulling(dt: float) -> void:
	var was: float = _pull.t
	_pull.t += dt
	var f: Dictionary = _pull.floor
	if was < float(all.pull_loud) and _pull.t >= float(all.pull_loud):
		law.sfx("tools_clink")
		if roar_t() < 0.0:                                     # 静的时候拔，铁碰铁，它听得一清二楚
			var e: Dictionary = f.ears[-1]
			_pull = {}
			_wake(f, e)
			return
	if _pull.t < float(all.pull): return
	_pull = {}
	main.player.frozen = false
	area.actions.erase(f.act)
	f.act = {}
	law.sfx("hatch_close")
	f.spit = 0.0
	main.open_up(str(f.flag))

# ================================================================ 听见、吹回去
func _wake(f: Dictionary, e: Dictionary) -> void:
	var p: CharacterBody2D = main.player
	var at: Vector2 = p.position - home
	var side: int = e.side if e.side != 0 else (1 if at.x > e.x else -1)
	caught_n += 1
	for o: Dictionary in f.ears: o.heard = 0.0
	e.blown = 0.0
	f.fails = int(f.fails) + 1 if int(f.came) == side else 1
	f.came = side
	f.alert = true
	main.busy = true
	p.look.cancel_hide()
	p.locked = false
	p.frozen = true
	p.carried = true
	p.carry_fn = Callable()
	var to: float = _home(f, side)
	_hit = {"ear": e, "floor": f, "t": 0.0, "shook": 9.0, "a": at, "b": Vector2(to, _ground(to, float(f.y)))}
	law.sfx("nav_alert")

## 被喷了回到哪：她进来的那头，离最近那只 back 远，它听不见
func _home(f: Dictionary, side: int) -> float:
	return clampf(float(f.at[0]) - float(all.back) if side < 0 else float(f.at[-1]) + float(all.back), float(f.from), float(f.to))

## 先一缩，再被气推着往后滑，越滑越慢
func _blow(dt: float) -> void:
	var p: CharacterBody2D = main.player
	_hit.t += dt
	var k: float = clampf((_hit.t - float(all.puff)) / float(all.fly), 0.0, 1.0)
	var e: float = 1.0 - pow(1.0 - k, 2.4)
	var x: float = lerpf(_hit.a.x, _hit.b.x, e)
	var y: float = lerpf(_hit.a.y, _ground(x, float(_hit.floor.y)), smoothstep(0.0, 0.4, k)) - 12.0 * sin(PI * minf(k * 1.4, 1.0))
	if k >= 1.0:                                               # 晕着：按一下抖一下灰，抖不快
		_hit.shook += dt
		for a: String in ["left", "right", "up", "down", "jump", "hide"]:
			if _hit.shook < 0.2 or not p._tapped(a): continue
			_hit.shook = 0.0
			law.sfx("pat")
		if _hit.shook < 0.2: x += signf(sin(_hit.shook * 50.0))
	p.position = home + Vector2(x, y - 0.5)
	p.look.tick(dt)
	if _hit.t < float(all.puff) + float(all.fly) + float(all.daze): return
	var f: Dictionary = _hit.floor
	if int(f.fails) < int(all.help) or _off(f):
		_let_go()
		return
	# 连着喷了好几回：老鼠蹲在她脚边守着，下一声吼一起，拍醒她，拽着一口气跑过去
	var way: int = -int(f.came)
	var goal: float = (float(f.at[-1]) if way > 0 else float(f.at[0])) + way * (float(all.hear) + 6.0)
	var loud: float = roar_t()
	if loud < 0.0 or loud > float(all.breath.blow) - absf(goal - x) / float(all.drag) - 0.3 or absf(f.rat.x - x) > 30.0: return
	_let_go()
	_drag = {"floor": f, "way": way, "to": goal}
	law.sfx("pat")

func _dragging() -> void:
	var p: CharacterBody2D = main.player
	var f: Dictionary = _drag.floor
	var way: int = _drag.way
	var x: float = p.position.x - home.x
	if roar_t() < 0.0 or (x - float(_drag.to)) * way >= 0.0 or main.busy or p.frozen or p.carried or p.state == "climb" or absf(p.position.y - home.y - float(f.y)) > 80.0:
		_drop_drag()
		return
	p.lead = way
	p.velocity.x = way * (float(all.drag) + 8.0)                # 比她自己跑快一点，她是被拽着的
	f.rat.st = "run"
	f.rat.face = way
	f.rat.x = move_toward(f.rat.x, x + way * 20.0, 320.0 * get_physics_process_delta_time())

func _drop_drag() -> void:
	var f: Dictionary = _drag.floor
	main.player.lead = 0
	f.fails = 0
	f.rat.side = -int(_drag.way)                                 # 「run」会接着跑到对面那头，到了再翻过来
	_drag = {}
	_rat_go(f.rat, "run")

func _let_go() -> void:
	var p: CharacterBody2D = main.player
	if not _hit.is_empty():
		p.carried = false
		p.carry_fn = Callable()
		p.place(p.position)
		main.busy = false
	p.frozen = false
	_hit = {}
	_pull = {}

func _listen(dt: float) -> void:
	var p: CharacterBody2D = main.player
	var at: Vector2 = p.position - home
	var fair: bool = not main.busy and not p.frozen and not p.carried
	var loud: bool = p.state == "air" or p.state == "ground" and absf(p.velocity.x) > 8.0
	for f: Dictionary in floors:
		var here: bool = at.x > float(f.from) - 200.0 and at.x < float(f.to) + 200.0 and absf(at.y - _ground(at.x, float(f.y))) < float(all.tall)
		if int(f.fails) > 0 and here and (at.x - (float(f.at[0]) if int(f.came) > 0 else float(f.at[-1]))) * -int(f.came) >= float(all.hear): f.fails = 0      # 自己过去了
		for e: Dictionary in f.ears:
			var d: float = at.x - e.x
			if not here or absf(d) >= float(all.hear) or e.side == 0: e.side = 1 if d > 0.0 else -1      # 她从哪一头来的，被喷就回哪一头
			if roar_t() >= 0.0 or _off(f): e.heard = 0.0
			elif fair and here and loud and absf(d) < float(all.hear):
				e.heard += dt / float(all.alert if f.alert else all.wake)
				if e.heard >= 1.0:
					_wake(f, e)
					return

# ================================================================ 老鼠
func _rat(f: Dictionary, dt: float) -> void:
	var r: Dictionary = f.rat
	var q: Dictionary = all.rat
	var at: Vector2 = main.player.position - home
	var here: bool = absf(at.y - float(f.y)) < 80.0
	r.t += dt
	if not _drag.is_empty() and _drag.floor.id == f.id: return
	if not _hit.is_empty() and _hit.floor.id == f.id and int(f.fails) >= int(all.help) and not _off(f):      # 到她脚边守着
		var by: float = _hit.b.x - int(f.came) * 14.0
		r.st = "run" if absf(r.x - by) > 1.0 else "wait"
		r.face = -int(f.came) if r.st == "wait" else (1 if by > r.x else -1)
		r.x = move_toward(r.x, by, float(q.speed) * dt)
		return
	if _off(f):                                                # 没人喷它了：蹲在瘪掉的花底下
		var rest: float = float(f.at[0]) + 14.0
		if absf(r.x - rest) > 2.0:
			r.st = "run"
			r.face = 1 if rest > r.x else -1
			r.x = move_toward(r.x, rest, float(q.speed) * 0.5 * dt)
		else: r.st = "sit"
		return
	var loud: float = roar_t()
	var t: float = breath(all.breath, main.clock)
	var ear: Dictionary = f.ears[0] if r.side < 0 else f.ears[-1]
	match r.st:
		"wait", "shiver":
			r.x = _den(f, r.side)
			r.face = -r.side
			var seen: bool = here and absf(at.x - r.x) < float(q.see)
			if not seen and absf(at.x - _den(f, -r.side)) > float(q.see) or not here:      # 没人看着：换到她来的那一头等
				r.side = -1 if at.x < (float(f.at[0]) + float(f.at[-1])) / 2.0 else 1
				return
			if loud >= 0.15 and loud < 0.6 and seen: _rat_go(r, "run")
			elif loud < 0.0 and seen and r.st == "wait" and t < float(q.last_try) and t > 0.5: _rat_go(r, "try")
			elif loud >= 0.6: r.st = "wait"
		"try":
			var k: float = minf(r.t / float(q.try_sec), 1.0)
			r.x = r.x0 - r.side * float(q["try"]) * k
			ear.rat = 1.0
			ear.turn_to = r.side
			if k >= 1.0:
				ear.blown = 0.0
				if here: law.sfx("pat")
				_rat_go(r, "blown")
		"blown":
			var k: float = clampf((r.t - 0.15) / float(q.blown), 0.0, 1.0)
			r.x = lerpf(r.x0, _den(f, r.side), 1.0 - pow(1.0 - k, 2.0))
			if k >= 1.0: _rat_go(r, "shiver")
		"run":
			var to: float = _den(f, -r.side)
			r.face = -r.side
			r.x = move_toward(r.x, to, float(q.speed) * dt)
			if r.x == to:
				r.side = -r.side
				_rat_go(r, "wait")
		_: _rat_go(r, "wait")

func _rat_go(r: Dictionary, st: String) -> void:
	r.st = st
	r.t = 0.0
	r.x0 = r.x

# ================================================================ 每帧
func _physics_process(dt: float) -> void:
	_full = maxf(_full - dt, 0.0)
	_dig()
	if not _drag.is_empty(): _dragging()
	elif not _hit.is_empty(): _blow(dt)
	elif not _pull.is_empty(): _pulling(dt)
	else: _listen(dt)
	var loud: float = roar_t()
	for f: Dictionary in floors:
		f.gone = move_toward(f.gone, 1.0 if _off(f) else 0.0, dt / 0.8)
		if loud >= 0.0 or _off(f): f.alert = false
		if not f.act.is_empty() and _off(f) and _pull.is_empty():      # 大喝水的先没了：接头不用拔了
			area.actions.erase(f.act)
			f.act = {}
		if f.spit >= 0.0: _spitting(f, dt)
		for e: Dictionary in f.ears: e.rat = 0.0
		_rat(f, dt)
		for e: Dictionary in f.ears:
			e.blown += dt
			var me: float = main.player.position.x - home.x
			var want: float = 0.0 if loud >= 0.0 else maxf(0.35 + 0.65 * e.heard if e.heard > 0.0 else 0.0, e.rat)
			if f.alert and loud < 0.0: want = maxf(want, 0.85)
			if e.blown < 0.7: want = 1.0
			e.perk = move_toward(e.perk, want, dt * 5.0)
			var to: float = e.turn
			if e.rat > 0.0: to = e.turn_to
			elif e.heard > 0.0 or f.alert or e.blown < 0.1 and not _hit.is_empty() and _hit.ear == e: to = 1.0 if me > e.x else -1.0
			e.turn = move_toward(e.turn, to, dt * 8.0)
			e.puff = smoothstep(0.0, 0.12, e.blown) * (1.0 - smoothstep(0.45, 0.8, e.blown))
			e.deaf = move_toward(e.deaf, 1.0 if loud >= 0.0 else 0.0, dt * 6.0)

# ================================================================ 拔下来以后：管子里卡着的东西，从西头那只嘴里吐出来
func _taken(f: Dictionary) -> bool:
	return main.memory.get("gift_" + str(f.id), false)

func _spitting(f: Dictionary, dt: float) -> void:
	var was: float = f.spit
	var out: float = float(all.gift.wait) + float(all.gift.sec)
	f.spit = minf(was + dt, 9.0)
	if was < out and f.spit >= out:
		f.ears[0].blown = 0.3
		law.sfx("pat")

func _gift_x(f: Dictionary) -> float:
	return float(f.at[0]) - 24.0

func _gift_here() -> Dictionary:
	var at: Vector2 = main.player.feet() - home
	for f: Dictionary in floors:
		if f.spit < float(all.gift.wait) + float(all.gift.sec) + 0.8 or _taken(f): continue
		if absf(at.x - _gift_x(f)) < 16.0 and absf(at.y - _ground(_gift_x(f), float(f.y))) < 16.0: return f
	return {}

func near_gift() -> bool:
	return not _gift_here().is_empty()

func take_gift() -> void:
	var f: Dictionary = _gift_here()
	if law.eco.find(str(f.gift)).ok:
		main.memory["gift_" + str(f.id)] = true
		law.sfx("pickup")
	else: _full = 2.0

func hints() -> PackedStringArray:
	return PackedStringArray([main.word("bag_full" if _full > 0.0 else "hint_pick")]) if near_gift() else PackedStringArray()

func _draw_gift(f: Dictionary) -> void:
	if f.spit < 0.0 or _taken(f): return
	var t: float = f.spit - float(all.gift.wait)
	var sec: float = float(all.gift.sec)
	if t < 0.0: return
	if t < sec:                                                # 管子里一个鼓包，往西挪
		var x: float = lerpf(float(f.joint) - 12.0, float(f.at[0]), t / sec)
		var y: float = float(f.roof) + 4.0 + 2.0 * sin(x / 37.0)
		draw_rect(Rect2(roundf(x) - 5.0, roundf(y) - 4.0, 10, 8), DARK)
		draw_rect(Rect2(roundf(x) - 4.0, roundf(y) - 4.0, 8, 1), LIT)
		return
	t -= sec
	var top: float = float(f.roof) + float(f.drop) + 14.0
	var low: float = _ground(_gift_x(f), float(f.y)) + 1.0
	var drop: float = sqrt((low - top) / 260.0)                 # 落到地上几秒
	var y2: float = minf(top + 260.0 * t * t, low)
	if t > drop: y2 = low - 9.0 * absf(sin((t - drop) * 9.0)) * maxf(1.0 - (t - drop) * 2.6, 0.0)
	law._put_icon(self, str(f.gift), Vector2(lerpf(float(f.at[0]), _gift_x(f), minf(t / 0.7, 1.0)), y2))

# ================================================================ 淘泥的：塞着耳朵，吼的时候才下铲
func _dig() -> void:
	if not is_instance_valid(_digger) or _digger.is_queued_for_deletion():
		_digger = null
		if _off(floors[0]): return
		for n: Node2D in main.residents:
			if not is_instance_valid(n) or n.is_queued_for_deletion() or str(n.spec.get("name", "")) != str(all.digger.name): continue
			if n.position.x - home.x < float(all.digger.from) or n.position.x - home.x > float(all.digger.to) or absf(n.position.y - home.y - float(floors[0].y)) > 80.0: continue
			_digger = n
			_plug = Node2D.new()
			_plug.draw.connect(_draw_plug)
			n.add_child(_plug)
		if _digger == null: return
	if _off(floors[0]):                                         # 不吼了：照他自己的来，布也拿掉
		_digger.led = {}
		_plug.queue_free()
		_digger = null
		return
	var loud: float = roar_t()
	var now: String = "dredge" if loud >= 0.0 and loud < float(all.breath.blow) - 1.9 or str(_digger.led.get("anim", "")) == "dredge" and loud >= 0.0 else "idle"
	if str(_digger.led.get("anim", "")) != now: _digger.lead(now, int(_digger.spec.get("facing", 1)))
	_plug.queue_redraw()

func _draw_plug() -> void:
	if not is_instance_valid(_digger) or int(_digger.look.book.count) != int(all.digger.count): return
	var k: int = _digger.look.frame
	if k >= all.digger.plug.size(): return
	var foot: Array = _digger.look.book.anchor
	var at: Vector2 = Vector2((float(all.digger.plug[k][0]) - float(foot[0])) * _digger.facing, float(all.digger.plug[k][1]) - float(foot[1]))
	_plug.draw_rect(Rect2(at + Vector2(-2, -1), Vector2(4, 4)), Color8(214, 184, 142))
	_plug.draw_rect(Rect2(at + Vector2(-1, -2), Vector2(3, 1)), Color8(246, 226, 188))
	_plug.draw_rect(Rect2(at + Vector2(-1, 3), Vector2(1, 2)), Color8(160, 122, 94))

func _process(dt: float) -> void:
	_sing()
	var mid: Vector2 = area.origin + main.VIEW / 2.0 - home
	visible = mid.x > 2500.0 and mid.x < 3900.0 and mid.y < -900.0 and mid.y > -1700.0
	if not visible: return
	_tick += dt
	if _tick >= 0.1:
		_tick = fmod(_tick, 0.1)
		for f: Dictionary in floors: for e: Dictionary in f.ears: e.show = {"perk": e.perk, "turn": e.turn, "puff": e.puff, "deaf": e.deaf}
	queue_redraw()

## 吼声：整条暗渠都听得见，离它越近越响
func _sing() -> void:
	if _roar == null: return
	var t: float = roar_t()
	var at: Vector2 = main.player.position - home
	var far: float = Vector2(at.x - float(all.breath.at[0]), at.y - float(all.breath.at[1])).length()
	var much: float = (1.0 - smoothstep(-1040.0, -900.0, at.y)) * smoothstep(-1900.0, -1700.0, at.y)
	var loud: bool = t >= 0.0 and much > 0.0
	if loud: _roar.volume_db = lerpf(-3.0, -15.0, clampf(far / 3600.0, 0.0, 1.0)) + linear_to_db(maxf(much, 0.0001))
	if loud and not _was_loud: _roar.play(t)                   # 文件自己带淡入淡出
	elif not loud and _roar.playing and much <= 0.0: _roar.stop()
	_was_loud = loud

# ================================================================ 画：全是替身
func _draw() -> void:
	for f: Dictionary in floors:
		_draw_pipe(f)
		for e: Dictionary in f.ears: _draw_ear(f, e)
		_draw_grit(f)
		_draw_rat(f)
		_draw_gift(f)
	if not _hit.is_empty() and _hit.shook < 0.4:               # 抖下来的灰
		var at: Vector2 = main.player.position - home
		for i in 10:
			var out: Vector2 = Vector2.from_angle(-PI * (i + 0.5) / 10.0) * (8.0 + 40.0 * _hit.shook)
			draw_rect(Rect2((at + Vector2(0, -8) + out + Vector2(0, 90.0 * _hit.shook * _hit.shook)).round(), Vector2(1, 1)), Color(GRIT, 1.0 - _hit.shook / 0.4))

## 几像素上的抖。吼的时候管子抖，吼之前 0.6 秒先轻轻抖起来
func _shake(k: float) -> float:
	var t: float = roar_t()
	var pre: bool = breath(all.breath, main.clock) > float(all.breath.suck) + float(all.breath.stop) - 0.6 and not main.flag(all.breath.gone)
	if t < 0.0 and not pre: return 0.0
	return signf(sin(floorf(main.clock * 10.0) * 2.1 + k)) if t >= 0.0 else maxf(signf(sin(floorf(main.clock * 10.0) * 2.1 + k)), 0.0)

## 细管：钉在洞顶，东头钻进墙里，一路接到大喝水的。接头那儿垂下来一截，拔了就断成两头
func _draw_pipe(f: Dictionary) -> void:
	var y: float = float(f.roof) + 4.0
	var j: float = float(f.joint)
	var low: float = _ground(j, float(f.y)) - 34.0
	var broke: float = f.gone if main.flag(str(f.flag)) else 0.0
	var tug: float = 0.0
	if not _pull.is_empty() and _pull.floor == f: tug = 3.0 * absf(sin(_pull.t * 9.0))
	var west: PackedVector2Array = PackedVector2Array()
	for x in range(int(f.at[0]) - 30, int(j) - 11, 24): west.append(Vector2(x, y + 2.0 * sin(x / 37.0) + _shake(x * 0.05)))
	west.append(Vector2(j - 12.0, y + 6.0))
	west.append(Vector2(j - 11.0 - 3.0 * broke, low - 8.0 + 14.0 * broke))
	var east: PackedVector2Array = PackedVector2Array([Vector2(j + 12.0 + 4.0 * broke + tug, low - 8.0 + 9.0 * broke), Vector2(j + 12.0, y + 6.0), Vector2(j + 30.0, y + _shake(1.0)), Vector2(float(f.to) + 4.0, y - 6.0)])
	if broke < 0.5: west.append_array(PackedVector2Array([Vector2(j - 5.0, low + tug), Vector2(j + 5.0 + tug, low + tug), Vector2(j + 12.0 + tug, low - 8.0)]))
	for line: PackedVector2Array in [west, east]:
		draw_polyline(line, DARK, 4.0)
		draw_polyline(_up(line), MID, 1.0)
	for x in range(int(f.at[0]) - 20, int(f.to), 74):
		if absf(x - j) > 16.0: draw_rect(Rect2(x - 2, y - 7.0, 5, 11), MID)
	if broke < 0.5:                                            # 接头：一圈松了的箍，吼的时候往外漏气
		draw_rect(Rect2(j - 4.0 + tug, low - 4.0 + tug, 8, 8), SKIN)
		draw_rect(Rect2(j - 4.0 + tug, low - 4.0 + tug, 8, 1), LIT)
		if roar_t() >= 0.0: _hiss(Vector2(j, low - 2.0), Vector2(0.5, -1.0), 4)
	elif roar_t() >= 0.0: _hiss(east[0], Vector2(0.3, 1.0), 8)

func _up(line: PackedVector2Array) -> PackedVector2Array:
	var out: PackedVector2Array = PackedVector2Array()
	for p: Vector2 in line: out.append(p + Vector2(0, -2))
	return out

func _hiss(at: Vector2, way: Vector2, n: int) -> void:
	for i in n:
		var u: float = fposmod(main.clock * 2.2 + i / float(n), 1.0)
		var p: Vector2 = at + way.rotated(0.5 * sin(i * 2.4)) * 20.0 * u
		draw_rect(Rect2(p.round(), Vector2(2, 1)), Color(GRIT, 0.8 * (1.0 - u)))

## 一只：脖子弯着，花口一褶一褶的。垂着听 → 冲着响的地方竖起来 → 翻开喷气；吼的时候缩成一团抖；瘪了就软软挂着
func _draw_ear(f: Dictionary, e: Dictionary) -> void:
	if e.show.is_empty(): return
	var s: Dictionary = e.show
	var drop: float = float(f.drop)
	var dead: float = f.gone
	var up: float = s.perk * (1.0 - dead)
	var deaf: float = s.deaf * (1.0 - dead) * (1.0 - s.puff)
	var way: float = s.turn if absf(s.turn) > 0.1 else 1.0
	var root: Vector2 = Vector2(e.x, float(f.roof) + 6.0)
	var bell: Vector2 = root + Vector2(way * 28.0 * up + 6.0 * dead, lerpf(drop, drop * 0.72, up) + 7.0 * dead - 6.0 * deaf + _shake(e.x))
	var face: Vector2 = Vector2(0, 1).lerp(Vector2(way * 0.85, 0.5), up).normalized()
	bell += face * 5.0 * s.puff
	var knee: Vector2 = root + Vector2(way * (3.0 - 11.0 * up) , (bell.y - root.y) * lerpf(0.55, 0.7, up))
	var neck: PackedVector2Array = PackedVector2Array()
	for i in 9:
		var u: float = i / 8.0
		neck.append(root.lerp(knee, u).lerp(knee.lerp(bell, u), u))
	draw_circle(root, 6.0, DARK)
	draw_arc(root, 5.5, PI, PI * 1.6, 6, LIT, 1.0)
	draw_polyline(neck, DARK, 5.0 + 2.0 * s.puff)
	var edge: PackedVector2Array = PackedVector2Array()
	for p: Vector2 in neck: edge.append(p + Vector2(-2, -1))
	draw_polyline(edge, Color(LIT, 0.55), 1.0)
	var r: float = lerpf(lerpf(11.0, 17.0, up), 23.0, s.puff) * (1.0 - 0.4 * deaf) * (1.0 - 0.25 * dead)
	var flat: float = lerpf(lerpf(0.32, 0.5, up), 0.64, s.puff) * (1.0 - 0.4 * dead)
	var side: Vector2 = face.orthogonal()
	var rim: PackedVector2Array = PackedVector2Array()
	for i in 20:
		var a: float = TAU * i / 20.0
		var w: float = r * (1.0 + (0.12 + 0.1 * s.puff) * (1.0 if i % 2 else -1.0))
		rim.append(bell + side * cos(a) * w + face * sin(a) * w * flat)
	draw_colored_polygon(rim, MID.lerp(SKIN, up))
	for i in range(0, 20, 2): draw_line(bell, rim[i], Color(DARK, 0.6), 1.0)
	for i in 20:
		var b: Vector2 = rim[(i + 1) % 20]
		if rim[i].y + b.y < bell.y * 2.0: draw_line(rim[i], b, Color(LIT, 0.8 - 0.4 * dead), 1.0)
	draw_circle(bell, lerpf(2.5, 5.0, maxf(up, s.puff)) * (1.0 - 0.5 * deaf), DARK)
	if s.puff > 0.1:
		for i in 9:
			var u: float = fposmod(i * 0.618 + e.blown * 2.6, 1.0)
			var p: Vector2 = bell + (face.rotated((i - 4) * 0.09)) * (18.0 + 95.0 * u)
			draw_line(p.round(), (p + face * (6.0 + 6.0 * u)).round(), Color(GRIT, s.puff * (1.0 - u)), 1.0)

## 墙灰：吼的时候往下掉，最后不到一秒不再有新的，稀了就是快停了
func _draw_grit(f: Dictionary) -> void:
	var t: float = roar_t()
	if t < 0.0: return
	var last: float = float(all.breath.blow) - 0.9
	for i in 56:
		var a: float = fposmod(i * 0.618, 1.0)
		var t0: float = a * 1.0
		var n: float = floorf((minf(t, t0 + 9.0) - t0) / 1.05)
		if n < 0.0: continue
		var born: float = t0 + n * 1.05
		if born > last: continue
		var x: float = float(f.from) + fposmod(i * 97.3 + n * 41.0, float(f.to) - float(f.from))
		var y: float = float(f.roof) + 160.0 * (t - born) * (t - born) + 12.0 * (t - born)
		if y > _ground(x, float(f.y)) - 1.0: continue
		draw_rect(Rect2(roundf(x + sin(t * 3.0 + i)), roundf(y), 2 if i % 4 == 0 else 1, 2 if i % 3 == 0 else 1), Color(GRIT, 0.75))

func _draw_rat(f: Dictionary) -> void:
	var r: Dictionary = f.rat
	var y: float = _ground(r.x, float(f.y))
	var step: int = int(main.clock * 10.0)
	var turn: float = 0.0
	var hop: float = 0.0
	if r.st == "blown":
		var k: float = clampf(r.t / 0.65, 0.0, 1.0)
		turn = -r.face * floorf(k * 8.0) * PI / 4.0
		hop = 10.0 * sin(PI * k)
	elif r.st in ["run", "try"]: hop = 1.0 if step % 2 else 0.0
	var shiver: float = float(step % 2) if r.st == "shiver" else 0.0
	draw_set_transform(Vector2(roundf(r.x) + shiver, roundf(y - 3.0 - hop)), turn, Vector2(r.face, 1))
	if r.st in ["wait", "sit", "shiver"]:                      # 蹲着，肚子一鼓一鼓
		draw_rect(Rect2(-4, -4 - (1 if step % 12 < 6 else 0), 7, 7 + (1 if step % 12 < 6 else 0)), FUR)
		draw_rect(Rect2(1, -7, 5, 4), FUR)
		draw_rect(Rect2(1, -9, 2, 2), MID)
		draw_rect(Rect2(4, -6, 1, 1), LIT)
		draw_line(Vector2(-4, 2), Vector2(-10, 1 + (1 if step % 8 < 4 else 0)), MID, 1.0)
	else:
		draw_rect(Rect2(-6, -3, 11, 4), FUR)
		draw_rect(Rect2(4, -4, 4, 4), FUR)
		draw_rect(Rect2(3, -6, 2, 2), MID)
		draw_rect(Rect2(6, -3, 1, 1), LIT)
		draw_line(Vector2(-6, -2), Vector2(-13, -3), MID, 1.0)
		for x: int in ([-4, 3] if step % 2 else [-2, 1]): draw_rect(Rect2(x, 1, 2, 2), DARK)
	draw_set_transform(Vector2.ZERO)
