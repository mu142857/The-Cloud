extends Node2D
## 小耳朵：暗渠里吊在洞顶的帝国喇叭花，上下两层各两只，堵着往塌井去的路。没有眼睛，只听。
## 设计在 ../云/docs/砂岩星球/玩法_打通和时机.md 第四节第三段；数在 data/ears.json。law.gd 建，挂在区域底下。坐标全是镇坐标。
##
## 听见：hear 以内跑、跳、落地都算，攒够 wake 秒就醒。站住不会消，等大喝水的吼一次才归零。变成东西也没用，它不看。爬梯子没声音。
## 醒了：花口翻开喷一口气，把她吹回那只耳朵前头，滚半圈坐住、扶正帽子（look_hero.gd 的 tumbled，一共 daze）。坐了 early 秒以后按方向、跳、躲就起来；前后 1.75 到 2.55 秒。不扣东西。
## 过去：大喝水的一口气九秒半，最后四秒在吼。吼的时候它听不见，花口缩起来抖，墙灰往下掉；灰稀了就是快停了。
## 怎么学会：每层一只老鼠。她走近了，老鼠在静的时候跑，被喷回来；吼的时候跑，过去了。
## 清掉：顺着管子往东有一个松了的接头，拔下来，这一层两只都瘪了，老鼠也不躲了。拔也响，也得挑吼的时候。记在存档里（flag），以后一直通。
##   以后大喝水的清掉了（breath.gone），全都跟着睡。接头还拔得下来，这时候静着拔也没人听，管子里剩的一口气照样把卡着的东西吐出来。
## 吼声也从集市河床那口井里传上来（data 的 well），井边的牛转头看井，吼完转回来。大喝水的清了就都没有了。
## 淘渠人家门口两口接滴水的缸：空的那口响一声，最近那只转过头听一下，又垂下去（drip_vats.gd）。
## 图在 art/newlook/ears/。墙灰、淘叔耳朵里的布、管子里的鼓包还是这里画的。

const DATA := "res://planets/data/ears.json"
const ROAR := "res://planets/audio/sfx/drinker_roar.wav"       # 替身，tools/roar_make.py 合成的
const KIT := "res://planets/art/newlook/ears/"           # 小耳朵、细管、接头、喷出来的气（云/art/sand_town/小耳朵 拷来的）；老鼠
const DARK := Color8(31, 21, 25)
const LIT := Color8(236, 170, 128)
const GRIT := Color8(196, 138, 104)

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
var _book: Dictionary                  # 小耳朵.json
var _rat_book: Dictionary              # 老鼠.json
var _pics: Dictionary = {}             # 文件名 → 图
var _full: float = 0.0                 # 包满了捡不动：还说几秒
var _tick: float = 0.0                       # 形状十分之一秒换一次，走路和飞是平滑的
var _roar: AudioStreamPlayer
var _was_loud: bool = false
var _ox: Node2D                        # 井边那头牛，正转着头的时候才有
var _ox_back: float = -1.0             # 它往回转几秒了，-1 = 还看着井

func build(l: Node) -> void:
	law = l
	main = l.main
	area = main.area
	name = "Ears"
	home = area.book.home_at
	position = home
	all = book()
	_book = JSON.parse_string(FileAccess.get_file_as_string(KIT + "小耳朵.json"))
	_rat_book = JSON.parse_string(FileAccess.get_file_as_string(KIT + "老鼠.json"))
	for n: String in ["小耳朵_下层", "小耳朵_上层", "细管_下层_西", "细管_下层_东", "细管_上层_西", "细管_上层_东", "接头_下层", "接头_上层", "喷气", "老鼠"]: _pics[n + ".png"] = load(KIT + n + ".png")
	z_index = area.chen_z - int(area.town.Z.player) + int(area.town.Z.out_prop)
	for f: Dictionary in all.floors:
		var g: Dictionary = f.duplicate()
		g["ears"] = []
		g["art"] = _book["层"]["下层" if floors.is_empty() else "上层"]
		for x: float in f.at: g.ears.append({"x": float(x), "heard": 0.0, "side": 0, "perk": 0.0, "turn": 0.0, "deaf": 0.0, "blown": 9.0, "rat": 0.0, "ring": 0.0, "ring_at": 0.0, "turn_to": 1.0, "show": {}})
		g["rat"] = {"side": -1, "x": _den(f, -1), "st": "wait", "t": 0.0, "x0": 0.0, "tried": false, "face": 1}
		g["gone"] = 1.0 if _off(f) else 0.0
		g["act"] = {}
		g["fails"] = 0                                         # 连着被喷几次，过去了归零
		g["came"] = -1                                         # 上回被喷时从哪头来的
		g["alert"] = false                                     # 喷过以后还竖着，到下一声吼
		g["spit"] = 9.0 if main.flag(str(f.flag)) else -1.0     # 拔下来几秒了
		if not _pulled(f):
			g.act = {"at": "", "pos": home + Vector2(float(f.joint), _ground(float(f.joint), float(f.y))), "flag": str(f.flag), "kind": "拔下来", "other": Vector2(INF, INF), "run": str(f.id), "pic": {}, "pic_at": Vector2.ZERO, "by": self}
			area.actions.append(g.act)
		floors.append(g)
	if DisplayServer.get_name() != "headless" and ResourceLoader.exists(ROAR):
		_roar = AudioStreamPlayer.new()
		_roar.stream = load(ROAR)
		add_child(_roar)
	process_physics_priority = 12                              # 等她走完这一帧
	if all.has("vats") and ResourceLoader.exists("res://planets/art/newlook/ears/滴水的缸.png"):
		var pots: Node2D = load("res://planets/scripts/drip_vats.gd").new()
		add_child(pots)
		pots.build(self)

func _exit_tree() -> void:
	for f: Dictionary in floors: if not f.act.is_empty(): area.actions.erase(f.act)
	if is_instance_valid(main) and not _drag.is_empty(): _drop_drag()
	if is_instance_valid(main) and not (_hit.is_empty() and _pull.is_empty()): _let_go()
	if is_instance_valid(_digger): _digger.led = {}
	_ox_done()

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
	if law.choked() or law.napping(): return -1.0
	var t: float = breath(all.breath, main.clock) - float(all.breath.suck) - float(all.breath.stop)
	return t if t >= 0.0 else -1.0

func _off(f: Dictionary) -> bool:
	return main.flag(str(f.flag)) or law.choked()

## 这一层的接头已经拔下来了
func _pulled(f: Dictionary) -> bool:
	return main.flag(str(f.flag))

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
		if f.id != what or _pulled(f): continue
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
		if roar_t() < 0.0 and not _off(f):                     # 静的时候拔，铁碰铁，它听得一清二楚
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
	p.facing = -int(_hit.floor.came)                           # 朝着风来的那边
	if k >= 1.0:                                               # 晕着：按一下抖一下灰，抖不快
		if p.look.has_method("tumbled"): p.look.tumbled()
		_hit.shook += dt
		for a: String in ["left", "right", "up", "down", "jump", "hide"]:
			if _hit.shook < 0.2 or not p._tapped(a): continue
			_hit.shook = 0.0
			law.sfx("pat")
		if _hit.shook < 0.2: x += signf(sin(_hit.shook * 50.0))
	p.position = home + Vector2(x, y - 0.5)
	p.look.tick(dt)
	var f: Dictionary = _hit.floor
	var sat: float = float(_hit.t) - float(all.puff) - float(all.fly)
	var up: bool = sat > float(all.early) and int(f.fails) < int(all.help) and (p._held("left") or p._held("right") or p._held("jump") or p._held("hide"))      # 老鼠要来带她的那一回，坐着等它
	if sat < float(all.daze) and not up: return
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

## 门口那口空缸响了一声，x 在哪：离得最近那只转过头来听，不喷。吼着的时候听不见
func rung(x: float) -> void:
	if roar_t() >= 0.0: return
	var near: Dictionary = {}
	for e: Dictionary in floors[0].ears: if near.is_empty() or absf(float(e.x) - x) < absf(float(near.x) - x): near = e
	near.ring = 1.3
	near.ring_at = x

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
		if not f.act.is_empty() and _pulled(f) and _pull.is_empty():
			area.actions.erase(f.act)
			f.act = {}
		if f.spit >= 0.0: _spitting(f, dt)
		for e: Dictionary in f.ears: e.rat = 0.0
		_rat(f, dt)
		for e: Dictionary in f.ears:
			e.blown += dt
			e.ring = maxf(float(e.ring) - dt, 0.0) if loud < 0.0 and not _off(f) else 0.0
			var me: float = main.player.position.x - home.x
			var want: float = 0.0 if loud >= 0.0 else maxf(0.35 + 0.65 * e.heard if e.heard > 0.0 else 0.0, maxf(float(e.rat), 0.9 if e.ring > 0.0 else 0.0))
			if f.alert and loud < 0.0: want = 1.0
			if e.blown < 0.7: want = 1.0
			e.perk = move_toward(e.perk, want, dt * 3.0)               # 四格竖起来
			var to: float = e.turn
			if e.rat > 0.0: to = e.turn_to
			elif e.heard > 0.0 or f.alert or e.blown < 0.1 and not _hit.is_empty() and _hit.ear == e: to = 1.0 if me > e.x else -1.0
			elif e.ring > 0.0: to = 1.0 if e.ring_at > e.x else -1.0
			e.turn = move_toward(e.turn, to, dt * 8.0)
			e.deaf = move_toward(e.deaf, 1.0 if loud >= 0.0 else 0.0, dt * 6.0)

# ================================================================ 拔下来以后：管子里卡着的东西，从西头那只嘴里吐出来
func _taken(f: Dictionary) -> bool:
	return main.flag("gift_" + str(f.id))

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
		main.open_up("gift_" + str(f.id))                     # 进存档，不能再捡一次
		law.sfx("pickup")
	else: _full = 2.0

func focus_rect() -> Rect2:
	var f := _gift_here()
	var x := _gift_x(f)
	return Rect2(home + Vector2(x - 9, _ground(x, float(f.y)) - 17), Vector2(18, 18))

func hints() -> PackedStringArray:
	return PackedStringArray([main.word("bag_full" if _full > 0.0 else "hint_pick")]) if near_gift() else PackedStringArray()

func _draw_gift(f: Dictionary) -> void:
	if f.spit < 0.0 or _taken(f): return
	var t: float = f.spit - float(all.gift.wait)
	var sec: float = float(all.gift.sec)
	if t < 0.0: return
	if t < sec:                                                # 管子里一个鼓包，往西挪
		var x: float = lerpf(float(f.joint) - 12.0, float(f.at[0]), t / sec)
		var y: float = float(f.roof) + 4.0 + 2.0 * sin(x / 37.0) + _shake(0.0)      # 管子抖，鼓包跟着抖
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
		for n in main.residents:                                # 不写类型：里头可能有刚收走的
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
	_ox_turn(dt)
	var mid: Vector2 = area.origin + main.VIEW / 2.0 - home
	visible = mid.x > 2500.0 and mid.x < 3900.0 and mid.y < -900.0 and mid.y > -1700.0
	if not visible: return
	_tick += dt
	if _tick >= 0.1:
		_tick = fmod(_tick, 0.1)
		for f: Dictionary in floors: for e: Dictionary in f.ears: e.show = {"perk": e.perk, "turn": e.turn, "deaf": e.deaf}
	queue_redraw()

## 吼声：整条暗渠都听得见，离它越近越响
func _sing() -> void:
	if _roar == null: return
	var t: float = roar_t()
	var at: Vector2 = main.player.position - home
	var far: float = Vector2(at.x - float(all.breath.at[0]), at.y - float(all.breath.at[1])).length()
	var much: float = (1.0 - smoothstep(-1040.0, -900.0, at.y)) * smoothstep(-1900.0, -1700.0, at.y)
	var db: float = lerpf(-3.0, -15.0, clampf(far / 3600.0, 0.0, 1.0))
	if at.y > 0.0:                                             # 在地面上：从井里传上来的
		var off: float = at.distance_to(area.v(all.well.at)) / float(all.well.far)
		much = 1.0 - smoothstep(0.88, 1.0, off)                  # 最远那一圈慢慢没有，不硬切
		db = lerpf(float(all.well.loud), float(all.well.soft), minf(off, 1.0))
	var loud: bool = t >= 0.0 and much > 0.0
	if loud: _roar.volume_db = db + linear_to_db(maxf(much, 0.0001))
	if loud and not _was_loud: _roar.play(t)                   # 文件自己带淡入淡出
	elif not loud and _roar.playing and much <= 0.0: _roar.stop()
	_was_loud = loud

## 井边的牛：吼起来慢慢转过头去看着井（turn 放完停在最后一格），吼完再转回来嚼。只在画面里演
func _ox_turn(dt: float) -> void:
	var q: Dictionary = all.well.ox
	var t: float = roar_t()
	if _ox == null:
		if t < 0.0 or t > float(all.breath.blow) - 1.5 or not Rect2(main.cam_pos, main.VIEW).grow(20.0).has_point(home + area.v(all.well.at) + Vector2(float(q.x) - float(all.well.at[0]), -20.0)): return
		for n: Node2D in main.residents:
			if not is_instance_valid(n) or n.is_queued_for_deletion() or str(n.spec.who) != str(q.who) or absf(n.position.x - home.x - float(q.x)) > 20.0: continue
			if n.step == n.ACT or not n.led.is_empty() or not n.look.book.anims.has("turn"): return      # 尾巴甩完再说
			_ox = n
			_ox_back = -1.0
			n.lead("turn", int(q.face))
		return
	if not is_instance_valid(_ox) or _ox.is_queued_for_deletion():
		_ox = null
		return
	if _ox_back < 0.0:
		if t >= 0.0: return
		_ox_back = 0.0
		_ox.lead("turn", -int(q.face))
	_ox_back += dt
	if _ox_back >= _ox.look.length("turn"): _ox_done()

func _ox_done() -> void:
	if is_instance_valid(_ox):
		_ox.led = {}
		_ox.facing = int(all.well.ox.face)
		_ox.look._anim = ""
	_ox = null

# ================================================================ 画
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
	var pre: bool = breath(all.breath, main.clock) > float(all.breath.suck) + float(all.breath.stop) - 0.6 and not law.choked() and not law.napping()
	if t < 0.0 and not pre: return 0.0
	return signf(sin(floorf(main.clock * 10.0) * 2.1 + k)) if t >= 0.0 else maxf(signf(sin(floorf(main.clock * 10.0) * 2.1 + k)), 0.0)

## 图里一格。img = _pics 里的名字，root = 图里哪一点放在 at，face = -1 左右翻，part = 只画这一格的哪一块（不写就整格）
func _cel(img: String, size: Vector2, i: int, row: int, at: Vector2, root: Vector2 = Vector2.ZERO, face: float = 1.0, part: Rect2 = Rect2()) -> void:
	if part.size == Vector2.ZERO: part = Rect2(Vector2.ZERO, size)
	draw_set_transform(at.round(), 0.0, Vector2(face, 1.0))
	draw_texture_rect_region(_pics[img], Rect2(part.position - root, part.size), Rect2(Vector2(i, row) * size + part.position, part.size))
	draw_set_transform(Vector2.ZERO)

static func _v(a: Array) -> Vector2:
	return Vector2(float(a[0]), float(a[1]))

## 这一层的图比原来画的地方抬了多少
func _lift(f: Dictionary) -> Vector2:
	return Vector2(0, float(f.roof) + 6.0 - float(f.art["根在"][0][1]))

## 细管：钉在洞顶，东头钻进墙里，一路接到大喝水的。接头那儿垂下来一截，拔了就断成两头。掉在地上的那只箍不跟着管子抬、不跟着抖
func _draw_pipe(f: Dictionary) -> void:
	var up: Vector2 = _lift(f)
	var shake: Vector2 = Vector2(0, _shake(0.0))
	for k: String in ["西", "东"]: draw_texture(_pics[f.art["细管"][k]["图"]], _v(f.art["细管"][k].at) + up + shake)
	var q: Dictionary = f.art["接头"]
	var loud: bool = roar_t() >= 0.0
	var act: String = "joint_hiss" if loud else "joint_idle"
	var i: int = int(main.clock * 10.0)
	if main.flag(str(f.flag)): act = "joint_open" if loud else "joint_broken"
	elif not _pull.is_empty() and _pull.floor.id == f.id:
		act = "joint_pull"
		i = mini(int(_pull.t / float(all.pull) * 8.0), 7)
	var size: Vector2 = _v(q["格"])
	var row: Array = q["动作"][act]
	i %= int(row[1])
	var cut: float = 67.0 if up.y != 0.0 else 88.0              # 图里从哪一行往下是掉在地上的箍：矮的那张高一点
	_cel(q["图"], size, i, int(row[0]), _v(q.at) + up + shake, Vector2.ZERO, 1.0, Rect2(0, 0, size.x, cut))
	_cel(q["图"], size, i, int(row[0]), _v(q.at), Vector2.ZERO, 1.0, Rect2(0, cut, size.x, size.y - cut))

## 一只：垂着听 → 冲着响的地方竖起来 → 翻开喷气；吼的时候捂成一团抖；断了气就软软挂着。换边的时候先垂下来，再从另一边竖起来
func _draw_ear(f: Dictionary, e: Dictionary) -> void:
	if e.show.is_empty(): return
	var s: Dictionary = e.show
	var act: String = "hang"
	var i: int = int(main.clock * 10.0 + e.x)
	var up: float = s.perk * clampf(absf(s.turn) * 1.4, 0.0, 1.0)
	if f.gone > 0.0:
		act = "die"
		i = mini(int(f.gone * 8.0), 7)
	elif e.blown < 0.8:
		act = "puff"
		i = int(e.blown * 10.0)
	elif s.deaf > 0.5: act = "deaf"
	elif up > 0.96: act = "alert"
	elif up > 0.12:
		act = "perk"
		i = mini(int(up * 4.0), 3)
	var size: Vector2 = _v(_book["小耳朵"]["格"])
	var row: Array = _book["小耳朵"]["动作"][act]
	var face: float = -1.0 if s.turn < 0.0 else 1.0
	var at: Vector2 = Vector2(e.x, float(f.roof) + 6.0 + _shake(0.0))
	_cel(f.art["小耳朵"], size, i % int(row[1]), int(row[0]), at, _v(_book["小耳朵"]["根"]), face)
	var puff: Dictionary = _book["喷气"]
	var k: int = int((e.blown - 0.2) * 10.0)
	if e.blown >= 0.2 and k < int(puff["几格"]): _cel("喷气.png", _v(puff["格"]), k, 0, at + Vector2(40.0 * face, 37.0 if float(f.drop) > 30.0 else 30.0), _v(puff["源"]), face)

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
	var act: Dictionary = _rat_book.anims["run" if r.st == "try" else str(r.st)]
	var n: int = act.frames.size()
	var i: int = mini(int(r.t / 0.65 * n), n - 1) if r.st == "blown" else int(main.clock * 10.0) % n
	var cell: int = int(act.frames[i])
	var cols: int = int(_rat_book.cols)
	_cel("老鼠.png", _v(_rat_book.frame), cell % cols, cell / cols, Vector2(r.x, _ground(r.x, float(f.y))), _v(_rat_book.anchor), float(r.face))
