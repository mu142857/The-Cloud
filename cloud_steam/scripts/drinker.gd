extends Node2D
## 大喝水的：趴在塌井东半边的帝国机器，一根管子伸到坑底吸水。吸、停、吼，九秒半一口气，跟小耳朵、短井的梯子一个钟（ears.gd）。
## 设计 → ../云/docs/砂岩星球/玩法_打通和时机.md「12 大喝水的」。数 → data/drinker.json。law.gd 建，挂在区域底下，坐标是镇坐标。
##
## 它怕堵。两种清法，收场是同一段：
##   喂泥：一袋稀泥，站在西沿按 Q 推下去，滑到管口的时候它正好在吸才吃得进去；不然下一口吐就喷回来，泥袋还在。
##   抢滤网：躲在台阶上那块石头后面，等它停的时候跑到管口拧下来。没了网，下一口它自己把石头吸进去。
## 石头往东没有遮挡：吸的时候被吸到网上，它憋得抖两下，把她喷回西沿；吐的时候直接被吹回去。每吸上去一回网就松一扣，第三回抱着网一起飞出来。
## 收场：肚子越鼓越大 → 停住 → 嗝 → 管子崩开 → 瘫成一张皮。记 pump_gone：不吼了，小耳朵跟着睡，墙没了。
## 以后：渠尾的水慢慢涨回来一截（_rise），淘叔掏出耳朵里的布，说一句「这几天水自己会走」，她走远了他就收工，再也不来（_farewell，记 tao_told）。
##
## 图全是替身，要画的写在 缺的图_大喝水的.md。

const DATA := "res://data/drinker.json"
const EARS := preload("res://scripts/ears.gd")
const RESIDENT := preload("res://scripts/resident.gd")
const DARK := Color8(31, 21, 25)
const MID := Color8(84, 54, 50)
const SKIN := Color8(112, 66, 58)
const LIT := Color8(246, 206, 150)
const WOOD := Color8(96, 52, 40)
const BRASS := Color8(150, 116, 76)
const MUD := Color8(104, 66, 46)
const GRASS := Color8(98, 96, 58)
const WATER := Color8(240, 206, 168)
const PIT := [[4340.0, -1536.0], [4400.0, -1494.0], [4540.0, -1454.0], [4680.0, -1494.0], [4740.0, -1536.0]]       # 坑的两边台阶

const NO_PLUG := "res://art/patrol/sand_dredger/sand_dredger_没塞布.png"          # 格子和原来那张一模一样
var law: Node
var main: Node
var area: Node2D
var all: Dictionary
var air: Dictionary                    # 一口气几秒
var home: Vector2 = Vector2.ZERO
var gone: bool = false
var caught_n: int = 0

var _walls: Array[StaticBody2D] = []
var _her: Dictionary = {}              # 正吸着她、吹着她：{suck, t, a 从哪, net 抱着网, shook}
var _open_t: float = 0.0               # 在没遮挡的地方待了几秒
var _twist: float = -1.0               # 正拧着滤网，几秒了
var _bag: Dictionary = {}              # 正滚着的泥袋：{st down / lie / back, t}
var _end: float = -1.0                 # 卡住几秒了；没卡住是 -1
var _stone: float = -1.0               # 石头被吸过去几秒了
var _what: String = ""                 # 卡在里头的是什么
var _push: Dictionary = {}             # 西沿、管口那两个按键
var _pry: Dictionary = {}
var _was: int = -1                     # 上一帧在吸、停、吼哪一段
var _rope: Node2D                      # 绳姨
var _full: float = 0.0
var _pools: Array = []                 # 渠尾的水：[stream.wides 里那一件, 盖在上头涨起来的那张]
var _tao: Node2D                       # 淘叔，和他说完几秒了
var _told: float = -1.0
var _checked: bool = false

func build(l: Node) -> void:
	law = l
	main = l.main
	area = main.area
	name = "Drinker"
	home = area.book.home_at
	position = home
	all = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	air = EARS.book().breath
	z_index = area.chen_z - int(area.town.Z.player) + int(area.town.Z.out_prop)
	process_physics_priority = 12
	gone = main.flag(str(all.flag))
	if gone: _end = 99.0
	else:
		for w: Array in all.walls:
			var wall: StaticBody2D = StaticBody2D.new()
			wall.collision_layer = 2
			wall.collision_mask = 0
			var box: RectangleShape2D = RectangleShape2D.new()
			box.size = Vector2(float(w[2]) - float(w[0]), float(w[3]) - float(w[1]))
			var cs: CollisionShape2D = CollisionShape2D.new()
			cs.shape = box
			cs.position = Vector2(float(w[0]) + float(w[2]), float(w[1]) + float(w[3])) / 2.0
			wall.add_child(cs)
			add_child(wall)
			_walls.append(wall)
	_push = _key("推下去", _v(all.rim), "mud")
	_pry = _key("拧下来", Vector2(float(all.mouth[0]) - 4.0, _pit(float(all.mouth[0]) - 4.0)), "net")

func _exit_tree() -> void:
	for a: Dictionary in [_push, _pry]: area.actions.erase(a)
	if is_instance_valid(main) and not (_her.is_empty() and _twist < 0.0): _let_go()

static func _v(a: Array) -> Vector2:
	return Vector2(float(a[0]), float(a[1]))

func _key(kind: String, at: Vector2, run_: String) -> Dictionary:
	return {"at": "", "pos": home + at, "flag": str(all.flag), "kind": kind, "other": Vector2(INF, INF), "run": run_, "pic": {}, "pic_at": Vector2.ZERO, "by": self}

func _show_key(a: Dictionary, on: bool) -> void:
	if on == area.actions.has(a): return
	if on: area.actions.append(a)
	else: area.actions.erase(a)

static func _pit(x: float) -> float:
	for i: int in PIT.size() - 1:
		if x <= float(PIT[i + 1][0]): return lerpf(float(PIT[i][1]), float(PIT[i + 1][1]), clampf((x - float(PIT[i][0])) / (float(PIT[i + 1][0]) - float(PIT[i][0])), 0.0, 1.0))
	return float(PIT[-1][1])

# ================================================================ 它这会儿在干什么
## 这口气第几秒
func beat() -> float:
	return EARS.breath(air, main.clock)

## 0 吸 1 停 2 吐
func phase() -> int:
	var u: float = beat()
	return 0 if u < float(air.suck) else 1 if u < float(air.suck) + float(air.stop) else 2

## 卡住了，或者已经没了：不吼了（ears.gd、law.gd 来问）
func choked() -> bool:
	return gone or _end >= 0.0

## 走近了镜头往它那边挪，看得见整个肚子
func look() -> Vector2:
	if gone and _end > 8.0: return Vector2.ZERO
	var at: Vector2 = main.player.position - home
	return Vector2(115, 0) * smoothstep(4160.0, 4330.0, at.x) * (1.0 - smoothstep(4500.0, 4700.0, at.x)) * smoothstep(-1700.0, -1600.0, at.y) * (1.0 - smoothstep(-1440.0, -1400.0, at.y))

func _near() -> bool:
	var at: Vector2 = main.player.position - home
	return absf(at.x - float(all.belly.x)) < float(all.near) and absf(at.y - float(all.belly.y)) < 200.0

func _net_off() -> bool:
	return main.flag(str(all.net))

# ================================================================ 她能做的
func why_not(_a: Dictionary) -> String:
	return ""

func run(what: String) -> bool:
	if not _her.is_empty() or _twist >= 0.0 or choked(): return false
	if what == "net":
		if phase() != 1 or _net_off(): return false
		_twist = 0.0
		main.player.frozen = true
		law.sfx("wire_scrape")
		return true
	if not _bag.is_empty(): return false
	if not main.memory.get("mud_rim", false) and not law.eco.drop(str(all.mud.item), 1, true).ok: return false
	main.memory["mud_rim"] = true                              # 推下去半路退出的：袋子还在西沿
	_bag = {"st": "down", "t": 0.0}
	law.sfx("pat")
	main.save_soon()
	return true

func _twisting(dt: float) -> void:
	_twist += dt
	if phase() == 2:                                           # 没赶上，它吐了
		_twist = -1.0
		main.player.frozen = false
		_take_her(false)
	elif _twist >= float(all.twist):
		_twist = -1.0
		main.player.frozen = false
		law.sfx("tools_clink")
		main.open_up(str(all.net))

func _roll(dt: float) -> void:
	_bag.t += dt
	match _bag.st:
		"down":
			if _bag.t < float(all.mud.slide): return
			if phase() == 0:
				_bag = {}
				main.memory.erase("mud_rim")
				main.save_soon()
				_choke("mud")
				return
			_bag = {"st": "lie", "t": 0.0}
		"lie":
			if phase() == 0:                                       # 停的时候滑到，她又等到了下一口（只有读档才会）
				_bag = {}
				main.memory.erase("mud_rim")
				main.save_soon()
				_choke("mud")
			elif phase() == 2:
				_bag = {"st": "back", "t": 0.0}
				law.sfx("nav_alert")
		"back":
			if _bag.t >= float(all.mud.back): _bag = {}

func _choke(what: String) -> void:
	_what = what
	_end = 0.0
	if not main.flag(str(all.fed)): main.open_up(str(all.fed))
	law.sfx("wood_knock")

# ---------------------------------------------------------------- 吸上去、吹回来
func _take_her(suck: bool) -> void:
	var p: CharacterBody2D = main.player
	caught_n += 1
	var n: int = int(main.memory.get("pump_loose", 0)) + (1 if suck else 0)
	main.memory["pump_loose"] = n
	main.save_soon()
	_open_t = 0.0
	_her = {"suck": suck, "t": 0.0, "a": p.position - home, "net": suck and n >= int(all.loose) and not _net_off(), "shook": 9.0}
	main.busy = true
	p.look.cancel_hide()
	p.locked = false
	p.frozen = true
	p.carried = true
	p.carry_fn = Callable()
	if not suck: law.sfx("nav_alert")

func _carry_her(dt: float) -> void:
	var p: CharacterBody2D = main.player
	var was: float = _her.t
	_her.t += dt
	var t: float = _her.t
	var a: Vector2 = _her.a
	var stuck: Vector2 = Vector2(float(all.mouth[0]) - 6.0, float(all.mouth[1]) - 2.0)
	var rim: Vector2 = _v(all.rim)
	var at: Vector2 = a
	if _her.suck:
		var on: float = float(all.pull) + float(all.stuck)
		if t < on:
			var k: float = clampf(t / float(all.pull), 0.0, 1.0)
			at = a.lerp(stuck, k * k)
			if k >= 1.0: at.x += signf(sin(t * 55.0))              # 贴在网上，抖
			p.position = home + at
			p.look.tick(dt)
			return
		if was < on: law.sfx("nav_alert")
		t -= on
		a = stuck
	var f: float = clampf(t / float(all.fly), 0.0, 1.0)
	var e: float = 1.0 - pow(1.0 - f, 2.2)
	at = a.lerp(rim, e) - Vector2(0, 46.0 * sin(PI * minf(e * 1.05, 1.0)))
	if f >= 1.0:
		if _her.net and not _net_off():
			law.sfx("tools_clink")
			main.open_up(str(all.net))
		_her.shook += dt
		for k: String in ["left", "right", "up", "down", "jump", "hide"]:
			if _her.shook < 0.2 or not p._tapped(k): continue
			_her.shook = 0.0
			law.sfx("pat")
		at = rim
		if _her.shook < 0.2: at.x += signf(sin(_her.shook * 50.0))
	p.position = home + at - Vector2(0, 0.5)
	p.look.tick(dt)
	if t >= float(all.fly) + float(all.daze): _let_go()

func _let_go() -> void:
	var p: CharacterBody2D = main.player
	if not _her.is_empty():
		p.carried = false
		p.carry_fn = Callable()
		p.place(p.position)
		main.busy = false
	p.frozen = false
	_her = {}
	_twist = -1.0

## 没遮挡的地方待久了
func _wind(dt: float) -> void:
	var p: CharacterBody2D = main.player
	var at: Vector2 = p.position - home
	var out: bool = at.x > float(all.open[0]) and at.x < float(all.open[1]) + 4.0 and at.y > float(all.open[2]) and at.y < float(PIT[2][1]) + 12.0
	var ph: int = phase()
	if not out or ph == 1 or main.busy or p.frozen or p.carried or ph == 0 and _net_off():
		_open_t = 0.0
		return
	_open_t += dt
	if _open_t >= float(all.grab if ph == 0 else all.blown): _take_her(ph == 0)

# ================================================================ 稀泥：绳姨架子边那袋
## 她两只手都拉着绳子的时候拿得走；手空着就得拿瓜干换
func _bag_at() -> Vector2:
	return _rope.position - home + Vector2(-24.0 * int(_rope.spec.get("facing", 1)), 0)

func _rack() -> bool:
	if choked() or _net_off() or main.memory.get("mud_rim", false) or law.eco.count(str(all.mud.item)) > 0: return false
	if not is_instance_valid(_rope) or _rope.is_queued_for_deletion():
		_rope = null
		for n in main.residents:                                # 不写类型：里头可能有刚收走的
			if is_instance_valid(n) and not n.is_queued_for_deletion() and str(n.spec.get("name", "")) == "绳姨" and (str(n.spec.get("act", "")) == "tug" or n.spec.has("on_mud")): _rope = n
	return _rope != null

func near_mud() -> bool:
	if not _rack() or _rope.spec.has("on_mud"): return false      # 晌午她坐在袋子上吃饭，拿不走
	var d: Vector2 = main.player.feet() - home - _bag_at()
	return absf(d.x) < 16.0 and absf(d.y) < 20.0 and (_busy_hands() or law.eco.count("melon_strip") > 0)

func _busy_hands() -> bool:
	return int(_rope.step) == RESIDENT.ACT

func take_mud() -> void:
	if not _busy_hands() and not law.eco.drop("melon_strip", 1, true).ok: return
	if law.eco.find(str(all.mud.item)).ok: law.sfx("pickup")
	else: _full = 2.0

func hints() -> PackedStringArray:
	return PackedStringArray([main.word("bag_full" if _full > 0.0 else "hint_pick" if _busy_hands() else "swap_melon")]) if near_mud() else PackedStringArray()

# ================================================================ 每帧
func _physics_process(dt: float) -> void:
	_full = maxf(_full - dt, 0.0)
	if gone:
		_end += dt
		_farewell(dt)
		return
	if not _checked:                                          # 老存档停在它趴着的地方：挪到西沿
		_checked = true
		var at: Vector2 = main.player.position - home
		if at.x > 4506.0 and at.x < 4745.0 and at.y > -1900.0 and at.y < -1440.0: main.player.place(home + _v(all.rim) - Vector2(0, 1))
	if not _her.is_empty(): _carry_her(dt)
	elif _twist >= 0.0: _twisting(dt)
	elif _end < 0.0: _wind(dt)
	if not _bag.is_empty() and _end < 0.0: _roll(dt)
	var ph: int = phase()
	if _end >= 0.0:
		var was: float = _end
		_end += dt
		var q: Dictionary = all.end
		if was < float(q.hold) and _end >= float(q.hold): law.sfx("pat")
		if was < float(q.pop) and _end >= float(q.pop): law.sfx("hatch_close")
		if _end >= float(q.flat): _down()
	elif _stone >= 0.0:
		_stone += dt
		if _stone >= 0.5: _choke("stone")
	elif _near():
		if main.flag(str(all.fed)): _choke("stone" if _net_off() else "mud")      # 没看完就退出的
		elif _net_off() and ph == 0 and beat() > 0.3 and beat() < 2.0 and _her.is_empty(): _stone = 0.0
		if ph == 1 and _was == 0 and not _net_off(): law.sfx("tools_clink")        # 一停，滤网就松一下，叮当响
	_was = ph
	var ready_: bool = not choked() and _stone < 0.0 and _her.is_empty() and _twist < 0.0
	_show_key(_push, ready_ and not _net_off() and _bag.is_empty() and (main.memory.get("mud_rim", false) or law.eco.count(str(all.mud.item)) > 0))
	_show_key(_pry, ready_ and not _net_off() and ph == 1)

# ================================================================ 清掉以后
## 渠尾那一截的水涨回来：塌下来的石头往西，一共涨 all.rise.up 像素，要 all.rise.sec 秒；读档进来就是涨好的。
## 水面的图底边是近岸的形状，不能整张往上挪（底下会露空）：原来那张不动，上头再盖一张往上挪过的。反光是透明的，直接挪
func _rise() -> void:
	var q: Dictionary = all.rise
	var up: float = roundf(float(q.up) * clampf((_end - float(all.end.flat)) / float(q.sec), 0.0, 1.0)) if gone else 0.0
	for u: Node2D in area.unders: if u.get("swell") != null: u.swell = up
	if up <= 0.0: return
	if _pools.is_empty():
		for w: Dictionary in area.stream.wides: if str(w.spec.layer) in q.layers and float(w.spec.at[0]) < float(q.to): _pools.append([w, null])
	for p: Array in _pools:
		var w: Dictionary = p[0]
		if not is_instance_valid(w.node): continue
		if str(w.spec.layer) != "水":
			w.node.position.y = w.at.y - up
			continue
		var wide: float = minf(w.size.x, float(q.to) - float(w.spec.at[0]))
		if p[1] == null or not is_instance_valid(p[1]):
			var s: Sprite2D = Sprite2D.new()
			s.texture = w.node.texture
			s.centered = false
			s.region_enabled = true
			s.use_parent_material = true
			w.node.add_child(s)
			p[1] = s
		p[1].region_rect = Rect2(w.node.frame * w.size.x, 0, wide, w.size.y)
		p[1].position.y = -up

## 不用淘了：他拄着勺子站着。她走近，他说一句；她走远了他就收工
func _farewell(dt: float) -> void:
	if _told >= 0.0:
		var was: float = _told
		_told += dt
		if is_instance_valid(_tao) and not _tao.is_queued_for_deletion():
			if was < 0.8 and _told >= 0.8: _tao.look._spr.texture = load(NO_PLUG)          # 布掏出来，听了听，不塞回去了
			if was < 1.1 and _told >= 1.1:
				_tao.lead("look", _tao.facing)
				law.pickings.say(_tao, main.word("tao_water"))
		if _told < 4.0: return
		if not main.flag("tao_told"): main.open_up("tao_told")
		if not is_instance_valid(_tao) or _tao.is_queued_for_deletion(): _tao = null
		elif absf(_tao.position.x - main.cam_pos.x - 240.0) > 420.0 or absf(_tao.position.y - main.cam_pos.y - 135.0) > 300.0:
			for c: Dictionary in main.people.cast.filter(func(e: Dictionary) -> bool: return e.node == _tao):
				main.people._free(c)
				main.people.cast.erase(c)
			main.residents.erase(_tao)
			_tao = null
		return
	if main.flag("tao_told"):                                   # 收了工，在家吃饭的他耳朵里也没有布了
		for n in main.residents:
			if is_instance_valid(n) and not n.is_queued_for_deletion() and str(n.spec.get("name", "")) == "淘叔" and n.look._spr.texture.resource_path != NO_PLUG: n.look._spr.texture = load(NO_PLUG)
		return
	if not is_instance_valid(_tao) or _tao.is_queued_for_deletion():
		_tao = null
		for n in main.residents:                                # 不写类型：里头可能有刚收走的
			if is_instance_valid(n) and not n.is_queued_for_deletion() and str(n.spec.get("name", "")) == "淘叔" and not n.spec.has("house"): _tao = n
		if _tao == null: return
		if _tao.spec.has("act"): _tao.lead("idle", _tao.facing)      # 正淘着的停下
	var d: Vector2 = main.player.position - _tao.position
	if absf(d.x) > 64.0 or absf(d.y) > 30.0 or main.busy or main.player.frozen or _end < float(all.end.flat) + 1.0 or not is_instance_valid(law.pickings): return
	_told = 0.0
	_tao.lead("listen", 1 if d.x > 0.0 else -1)

func _down() -> void:
	gone = true
	for w: StaticBody2D in _walls: w.queue_free()
	_walls.clear()
	_show_key(_push, false)
	_show_key(_pry, false)
	main.open_up(str(all.flag))

# ================================================================ 画：全是替身
func _process(_dt: float) -> void:
	_rise()
	var mid: Vector2 = area.origin + main.VIEW / 2.0 - home
	visible = mid.x > 3700.0 and mid.x < 5400.0 and mid.y > -1950.0 and mid.y < -900.0 or not gone and _rack() and absf(mid.x - _bag_at().x) < 400.0
	if visible: queue_redraw()

static func _r(i: int) -> float:
	return fposmod(sin(i * 12.9898 + 4.1) * 43758.5453, 1.0)

## 肚子几成鼓：吸着慢慢鼓起来，停住，吐的时候瘪下去；卡住了一直鼓到两倍，崩了就摊平
func _belly() -> float:
	if _end >= 0.0: return lerpf(0.6, 1.5, smoothstep(0.0, float(all.end.swell), _end))
	var u: float = floorf(beat() * 10.0) / 10.0                 # 样子十分之一秒一换
	if u < float(air.suck): return 0.85 * smoothstep(0.0, float(air.suck), u)
	u -= float(air.suck)
	if u < float(air.stop): return lerpf(0.85, 1.0, smoothstep(0.0, float(air.stop), u))
	return 1.0 - smoothstep(0.0, float(air.blow), u - float(air.stop))

func _flat() -> float:
	return 1.0 if gone else smoothstep(float(all.end.pop), float(all.end.flat), _end) if _end >= 0.0 else 0.0

func _draw() -> void:
	_draw_stone()
	_draw_drain()
	_draw_body()
	_draw_pipe()
	_draw_blast()
	_draw_mud()

func _draw_stone() -> void:
	if _what == "stone" or gone and _net_off(): return          # 喂泥清掉的，石头还在
	var at: Vector2 = _v(all.stone)
	if _stone >= 0.0:
		var x: float = lerpf(at.x, float(all.mouth[0]), pow(clampf(_stone / 0.5, 0.0, 1.0), 2.0))
		at = Vector2(x, _pit(x))
	var c: Vector2 = (at + Vector2(0, -15)).round()
	draw_circle(c, 17.0, Color8(92, 44, 40))
	draw_arc(c, 16.0, PI * 1.05, PI * 1.85, 12, Color8(240, 170, 120), 1.0)

func _draw_body() -> void:
	var v: float = _belly()
	var flat: float = _flat()
	var b: Dictionary = all.belly
	var w: float = lerpf(lerpf(float(b.w[0]), float(b.w[1]), v), 118.0, flat)
	var h: float = lerpf(lerpf(float(b.h[0]), float(b.h[1]), v), 7.0, flat)
	var c: Vector2 = Vector2(float(b.x) + 22.0 * flat, float(b.y))
	var u: float = beat()
	if _end < 0.0 and u > 2.4 and u < float(air.suck) or _her.get("suck", false) and _her.t < float(all.pull) + float(all.stuck) or _end > float(all.end.swell) and _end < float(all.end.pop):
		c.x += signf(sin(main.clock * 60.0))                       # 憋得抖
	var top: PackedVector2Array = PackedVector2Array()
	for i: int in 25:
		var a: float = PI + PI * i / 24.0
		var x: float = c.x + cos(a) * w
		var ground: float = _pit(x)
		var y: float = c.y + sin(a) * h
		if flat > 0.0: y = lerpf(y, ground + sin(a) * (9.0 + 3.0 * sin(i * 1.7)), flat)      # 一张皮，搭在台阶上
		top.append(Vector2(x, minf(y, ground - 1.0)))
	var all_: PackedVector2Array = top.duplicate()
	for i: int in 13:
		var x: float = lerpf(top[24].x, top[0].x, i / 12.0)
		all_.append(Vector2(x, _pit(x) + 2.0))
	draw_colored_polygon(all_, DARK)
	draw_polyline(top, LIT, 1.0)
	for q: float in [0.68, 0.36]:                              # 肚皮上的箍，松了就皱
		var line: PackedVector2Array = PackedVector2Array()
		for i: int in range(2, 23): line.append(Vector2(top[i].x, lerpf(_pit(top[i].x), top[i].y, q) + (1.5 * sin(i * 2.6) if v < 0.4 or flat > 0.0 else 0.0)))
		draw_polyline(line, MID, 1.0)
	for i: int in 7:                                           # 被它的背顶开的桥板；没了就落回去，跟画死的桥面叠上
		var k: int = 6 + i * 2
		var a: Vector2 = top[k]
		var turn: float = (top[k + 1] - top[k - 1]).angle()
		if flat > 0.0:
			a = a.lerp(Vector2(a.x, -1536.0), 1.0) if flat >= 1.0 else Vector2(a.x, minf(a.y, -1536.0))
			turn = lerpf(turn, 0.0, flat)
			if flat >= 1.0: continue
		draw_set_transform(a.round() + Vector2(0, -2), turn)
		draw_rect(Rect2(-9, -2, 18, 4), WOOD)
		draw_rect(Rect2(-9, -2, 18, 1), LIT)
	draw_set_transform(Vector2.ZERO)
	if flat > 0.3: return
	var eye: Vector2 = Vector2(c.x - w * 0.55, c.y - h * 0.32).round()
	var see: Vector2 = (main.player.position - home - Vector2(0, 24) - eye).normalized() * 3.0
	var lid: float = 0.5 if _end < 0.0 and phase() == 0 else 0.0        # 吸的时候眯着
	draw_circle(eye, 8.0, Color8(255, 206, 84))
	draw_circle((eye + see).round(), 2.5 if _end >= 0.0 else 4.0, DARK)
	if lid > 0.0: draw_rect(Rect2(eye.x - 9.0, eye.y - 9.0, 18, 18.0 * lid - 2.0), DARK)

## 伸到坑底的那根，和管口的滤网。每被吸上去一回网就歪一点
func _draw_pipe() -> void:
	var m: Vector2 = _v(all.mouth)
	if _end >= float(all.end.pop) or gone:                    # 崩开了，软在地上
		var lie: PackedVector2Array = PackedVector2Array()
		for x: float in [4484.0, 4500.0, 4516.0, 4534.0]: lie.append(Vector2(x, _pit(x) - 4.0))
		draw_polyline(lie, DARK, 9.0)
		draw_rect(Rect2(4466, _pit(4470.0) - 5.0, 20, 4), BRASS)
		return
	var line: PackedVector2Array = PackedVector2Array()
	var neck: Vector2 = Vector2(4562, -1514)
	var ph: int = phase()
	for i: int in 13:
		var k: float = i / 12.0
		line.append(neck.lerp(Vector2(4506, -1566), k).lerp(Vector2(4500, -1552).lerp(m + Vector2(0, -8), k), k))
	draw_polyline(line, DARK, 20.0)
	for i: int in range(1, 12):                                # 一鼓一鼓：吸往上走，吐往下走
		var k: float = fposmod(i / 11.0 * 2.0 + (main.clock * 1.6 if ph == 0 else -main.clock * 2.4), 1.0)
		if ph != 1 and k < 0.3: draw_circle(line[i], 13.0, DARK)
	draw_polyline(PackedVector2Array(Array(line).map(func(p: Vector2) -> Vector2: return p + Vector2(-9, -2))), Color(LIT, 0.7), 1.0)
	if _net_off() or _her.get("net", false) and _her.t > float(all.pull) + float(all.stuck):
		draw_circle(m + Vector2(0, -4), 9.0, Color8(12, 8, 10))
		return
	var tilt: float = 0.14 * int(main.memory.get("pump_loose", 0))
	if ph == 1 and _end < 0.0: tilt += 0.16 * absf(sin(floorf(main.clock * 10.0) * 1.9)) * (1.0 - smoothstep(3.0, 4.2, beat())) + 0.1
	if _twist >= 0.0: tilt += 0.9 * _twist / float(all.twist)
	draw_set_transform(m + Vector2(0, -2), tilt)
	draw_rect(Rect2(-14, -3, 28, 7), BRASS)
	draw_rect(Rect2(-14, -3, 28, 1), LIT)
	for i: int in 7: draw_rect(Rect2(-12 + i * 4, -2, 1, 6), DARK)
	if ph == 0:                                                # 草和泥糊上来，越糊越厚
		for i: int in 16:
			if _r(i) * 2.4 > beat(): continue
			draw_rect(Rect2(roundf(-13.0 + 25.0 * _r(i + 30)), roundf(-1.0 + 6.0 * _r(i + 60)), 3, 2), GRASS if i % 3 == 0 else MUD)
	draw_set_transform(Vector2.ZERO)

## 出水的那根：从肚子底下顺着台阶下去，末了张成一把褶裙，把底下的渠道堵到顶
func _draw_drain() -> void:
	var flat: float = _flat()
	var line: PackedVector2Array = PackedVector2Array()
	for x: float in [4560.0, 4640.0, 4720.0, 4800.0, 4880.0, 4930.0]: line.append(Vector2(x, -1454.0 + (x - 4540.0) * 0.6 - lerpf(15.0, 5.0, flat)))
	line.append_array(PackedVector2Array([Vector2(4944, -1212), Vector2(4920, -1204 + 3.0 * flat), Vector2(4862, lerpf(-1222.0, -1199.0, flat))]))
	draw_polyline(line, DARK, lerpf(28.0, 9.0, flat))
	draw_polyline(PackedVector2Array(Array(line).slice(0, 6).map(func(p: Vector2) -> Vector2: return p + Vector2(4, -lerpf(13.0, 4.0, flat)))), Color(LIT, 0.6), 1.0)
	var blow: bool = phase() == 2 and not choked()
	var fan: PackedVector2Array = PackedVector2Array([Vector2(4866, lerpf(-1236.0, -1203.0, flat))])
	var rim: PackedVector2Array = PackedVector2Array()
	for i: int in 15:
		var k: float = i / 14.0
		var y: float = lerpf(lerpf(-1288.0, -1204.0, flat), -1192.0, k)
		rim.append(Vector2(4796.0 + 5.0 * (i % 2) + 9.0 * absf(k - 0.5) + (signf(sin(main.clock * 40.0 + i)) if blow else 0.0), y))
	fan.append_array(rim)
	fan.append(Vector2(4866, lerpf(-1208.0, -1194.0, flat)))
	draw_colored_polygon(fan, SKIN.lerp(DARK, 0.35))
	for i: int in range(0, 15, 2): draw_line(Vector2(4864, lerpf(-1222.0, -1199.0, flat)), rim[i], DARK, 1.0)
	draw_polyline(rim, LIT if blow else MID, 1.0)
	if blow:                                                   # 水往渠里冲
		for i: int in 40:
			var k: float = fposmod(_r(i) + main.clock * (1.2 + _r(i + 9)), 1.0)
			draw_rect(Rect2(roundf(4794.0 - 90.0 * k), roundf(lerpf(-1270.0 + 66.0 * _r(i + 50), -1190.0, k * k)), 4, 1), Color(WATER, 0.8 * (1.0 - k)))

## 风、草、泥：吸的时候往管口去，吐的时候从网上喷开，顺着台阶一路吹上西沿
func _draw_blast() -> void:
	var m: Vector2 = _v(all.mouth) + Vector2(0, -6)
	if _end >= 0.0 or gone:
		var t: float = _end - float(all.end.pop)
		if t < 0.0 or t > 1.4: return
		for i: int in 70:                                          # 崩开：水和泥
			var way: Vector2 = Vector2.from_angle(-PI * (0.1 + 0.8 * _r(i))) * (60.0 + 130.0 * _r(i + 100))
			var at: Vector2 = Vector2(4530, -1500) + way * t + Vector2(0, 170.0 * t * t)
			if at.y < _pit(at.x): draw_rect(Rect2(at.round(), Vector2(2, 2)), Color(WATER if i % 2 else MUD, clampf(1.4 - t, 0.0, 1.0)))
		return
	var ph: int = phase()
	if ph == 1: return
	for i: int in 34:
		var k: float = fposmod(_r(i) + main.clock * (0.9 + 0.5 * _r(i + 7)), 1.0)
		var far: float = (1.0 - k) if ph == 0 else k
		var reach: float = (44.0 if ph == 0 else 150.0) * (0.6 + 0.4 * _r(i + 20))
		var x: float = m.x - 8.0 - reach * far
		var y: float = _pit(x) - 3.0 - 26.0 * _r(i + 40) * (0.4 + 0.6 * far) - 6.0
		var ink: Color = GRASS if i % 5 == 0 else MUD if i % 5 == 1 else WATER
		draw_rect(Rect2(roundf(x), roundf(y), 2 if i % 5 < 2 else 5, 2 if i % 5 < 2 else 1), Color(ink, 0.75 * sin(PI * k)))
	if ph == 2 and beat() < 6.3:                               # 糊在网上那一坨，一下子喷开
		var t2: float = beat() - float(air.suck) - float(air.stop)
		for i: int in 24:
			var at: Vector2 = m + Vector2.from_angle(PI + 0.9 * (_r(i) - 0.2)) * (90.0 + 150.0 * _r(i + 5)) * t2 + Vector2(0, 150.0 * t2 * t2)
			if at.y < _pit(at.x): draw_rect(Rect2(at.round(), Vector2(3, 2)), GRASS if i % 3 == 0 else MUD)

func _sack(at: Vector2, turn: float, tall: float = 1.0) -> void:
	draw_set_transform(at.round() + Vector2(0, roundf(-8.0 * tall)), turn, Vector2(1.0 + (1.0 - tall) * 0.5, tall))
	draw_rect(Rect2(-9, -7, 18, 15), MUD)
	draw_rect(Rect2(-9, -7, 18, 2), Color8(176, 120, 84))
	draw_rect(Rect2(-3, -11, 6, 4), Color8(150, 104, 74))
	draw_set_transform(Vector2.ZERO)

func _draw_mud() -> void:
	var rim: Vector2 = _v(all.rim)
	if _bag.is_empty():
		if main.memory.get("mud_rim", false): _sack(rim + Vector2(-16, 0), 0.0)
		elif not gone and _rack():
			if _rope.spec.has("on_mud"): _sack(_rope.position - home + Vector2(-4.0 * _rope.facing, 0), 0.0, 0.8)      # 坐扁了
			else: _sack(_bag_at(), 0.0)
	else:
		var tick: float = floorf(float(_bag.t) * 10.0) / 10.0
		match _bag.st:
			"down":
				var x: float = lerpf(rim.x, float(all.mouth[0]) - 4.0, pow(clampf(_bag.t / float(all.mud.slide), 0.0, 1.0), 1.5))
				_sack(Vector2(x, _pit(x)), 0.35 + 0.2 * sin(tick * 30.0))
			"lie": _sack(Vector2(float(all.mouth[0]) - 4.0, _pit(float(all.mouth[0]) - 4.0)), 0.3)
			"back":                                                  # 喷上去，越过西沿，再慢慢滚回脚边
				var k: float = clampf(_bag.t / 0.8, 0.0, 1.0)
				if k < 1.0: _sack(Vector2(lerpf(float(all.mouth[0]), rim.x - 60.0, k), lerpf(_pit(float(all.mouth[0])), rim.y, k) - 70.0 * sin(PI * k)), tick * -9.0)
				else:
					var j: float = smoothstep(0.0, 1.0, (_bag.t - 0.8) / (float(all.mud.back) - 0.8))
					_sack(Vector2(lerpf(rim.x - 60.0, rim.x - 16.0, j), rim.y), roundf((j - 1.0) * 8.0) * PI / 4.0)
	if not _her.is_empty() and _her.net and _her.t > float(all.pull) + float(all.stuck):      # 抱着网飞
		draw_rect(Rect2((main.player.position - home + Vector2(-12, -22)).round(), Vector2(24, 6)), BRASS)
