extends Node2D
## 大喝水的：趴在塌井东半边的帝国机器，一根管子伸到坑底吸水。吸、停、吼，九秒半一口气，跟小耳朵、短井的梯子一个钟（ears.gd）。
## 设计 → ../云/docs/砂岩星球/玩法_打通和时机.md「12 大喝水的」。数 → data/drinker.json。law.gd 建，挂在区域底下，坐标是镇坐标。
##
## 它怕堵。两种清法，收场是同一段：
##   喂泥：一袋稀泥，站在西沿按 E 推下去，滑到管口的时候它正好在吸才吃得进去；不然下一口吐就喷回来，泥袋还在。
##   抢滤网：躲在台阶上那块石头后面，等它停的时候跑到管口拧下来。没了网，下一口它自己把石头吸进去。
## 台阶上有一团水草（数在 wad）：挨着石头的，下一口就糊在网上，停下来 0.7 秒的时候咳出来，那会儿没遮挡的连人一起喷回去，咳完网是干净的；在西沿上头的，下一口只滚到石头跟前。所以跑之前先看它在哪。
## 石头往东没有遮挡：吸的时候被吸到网上，它憋得抖两下，把她喷回西沿；吐的时候直接被吹回去。每吸上去一回网就松一扣，第三回抱着网一起飞出来。
## 收场：肚子越鼓越大 → 停住 → 嗝 → 管子崩开 → 瘫成一张皮。记 pump_gone：不吼了，小耳朵跟着睡，墙没了。
## 以后：渠尾的水慢慢涨回来一截（_rise），淘叔掏出耳朵里的布，说一句「这几天水自己会走」，她走远了他就收工，再也不来（_farewell，记 tao_told）。
##
## 图 → art/newlook/drinker/，tools/drinker_pack.py 从 云/art/sand_town/大喝水的/动/ 拼的，100 毫秒一格：喝、停、吼 接着 beat() 走，塞、崩 接着 _end 走，走近了才读，走远了放掉。小件.png 是泥袋和拧着、掉下来的网，一直在。
## 崩完换成残骸：身 在人后头，前 在人前头（_fore）；晾布等她离开这屏再回来才有。
## 打瞌睡：连着三口没碰上人，她又在看得见它、离眼睛 200 以外的地方，下一口就不喝了，睡过去，也不吼。走近 200 以内、附近有东西响、推泥袋，都会惊醒：
##   睁眼瞪着，到下一口才接着喝。睡着和瞪着都算「停」（phase 是 1）：不吸不吹，网拧得下来，推下去的泥袋等着下一口喂进去。

const WIND := preload("res://planets/scripts/wind.gd")
const DATA := "res://planets/data/drinker.json"
const EARS := preload("res://planets/scripts/ears.gd")
const RESIDENT := preload("res://planets/scripts/resident.gd")
const PIXEL_TURN := preload("res://planets/scripts/pixel_turn.gd")
const MUD_BAG := preload("res://planets/scripts/mud_bag.gd")
const WEED := "res://planets/art/newlook/areas/sand_qu_x1/props/渠尾的水草堆.png"
const ROLL := 1.8                      # 水草退到坑底几秒，再几秒沉下去
const SINK := 1.6
const DARK := Color8(31, 21, 25)
const LIT := Color8(246, 206, 150)
const MUD := Color8(104, 66, 46)
const GRASS := Color8(98, 96, 58)
const WATER := Color8(240, 206, 168)
const PIT := [[4340.0, -1536.0], [4400.0, -1494.0], [4540.0, -1454.0], [4680.0, -1494.0], [4740.0, -1536.0]]       # 坑的两边台阶

const CLASP := preload("res://planets/art/newlook/drinker/滤网扣.png")
const RETURN_X := 13.0                 # 西沿往左，吹回来正好伸手捡得着
const KIT := "res://planets/art/newlook/drinker/"
const NO_PLUG := "res://planets/art/patrol/sand_dredger/sand_dredger_没塞布.png"          # 格子和原来那张一模一样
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
var _pry_t: float = 0.0                # 草糊着，她拽着滤网几秒了
var _twist: float = -1.0               # 正拧着滤网，几秒了
var _bag: Dictionary = {}              # 正滚着的泥袋：{st down / lie / back, t}
var _end: float = -1.0                 # 卡住几秒了；没卡住是 -1
var _stone: float = -1.0               # 石头被吸过去几秒了
var _what: String = ""                 # 卡在里头的是什么
var _push: Dictionary = {}             # 西沿、管口那两个按键
var _pry: Dictionary = {}
var _lift: float = 0.0                 # 铜环从贴着滤网翻起来
var _toss: float = -1.0                # 拧下来的网在石头前面磕一下
var _pin: float = -1.0                 # 最近一颗飞出去的销钉
var _rope: Node2D                      # 绳姨
var _hers: RefCounted                  # 她那袋稀泥怎么偷（mud_bag.gd）
var _wells: Array[Dictionary] = []     # 她那两口井的绳子：{x, y, floor, a 整根晃多少, av, b 底下拽上来的那一抖, bv, wind, held 她正攥着, told 这一趟拽过了}
var _beam: Texture2D
var _full: float = 0.0
var _pools: Array = []                 # 渠尾的水：[stream.wides 里那一件, 盖在上头涨起来的那张]
var _tao: Node2D                       # 淘叔，和他说完几秒了
var _told: float = -1.0
var _checked: bool = false
var _lag: float = 0.0                  # 刚卡住：先把喝放到 1.5 秒那一格，塞的图从那儿接
var _kit: Dictionary = {}              # 件.json
var _pic: Texture2D
var _rock: Texture2D
var _asked: bool = false               # 图正在读
var _bits: Texture2D                   # 小件.png
var _fore: Node2D                      # 人前头那层
var _cloth: bool = false               # 残骸上晾着布了
var _quiet: int = -1                   # 连着几口没碰上人
var _nap: bool = false                 # 这一口在打瞌睡（惊醒了也还算，到下一口为止）
var _woke: float = -1.0                # 这口气第几秒惊醒的
var _wad: String = ""                  # 那团水草在干什么："" 搁着 / up 往石头跟前滚 / in 往网上飞、糊在网上 / out 咳出来了 / stone 跟着石头进去 / drain 管子崩了，跟着水退下去、沉掉 / eaten 没了
var _wad_t: float = 0.0
var _wad_x: float = 0.0                # 搁在哪
var _wad_n: int = 0                    # 咳出来几回了
var _weed: Texture2D
var _last: float = 0.0                 # 上一帧这口气第几秒

func build(l: Node) -> void:
	law = l
	main = l.main
	area = main.area
	name = "Drinker"
	home = area.book.home_at
	position = home
	all = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	_kit = JSON.parse_string(FileAccess.get_file_as_string(KIT + "件.json"))
	air = EARS.book().breath
	_hers = MUD_BAG.new(self)
	if ResourceLoader.exists(KIT + "小件.png"): _bits = load(KIT + "小件.png")
	_fore = Node2D.new()
	_fore.z_index = int(area.town.Z.player) - int(area.town.Z.out_prop) + 1
	_fore.draw.connect(_draw_fore)
	add_child(_fore)
	z_index = area.chen_z - int(area.town.Z.player) + int(area.town.Z.out_prop)
	for w: Dictionary in all.wells.at: _wells.append({"x": float(w.x), "y": float(w.y), "floor": float(w.floor), "a": 0.0, "av": 0.0, "b": 0.0, "bv": 0.0, "wind": 1.0, "held": false, "told": false})
	if ResourceLoader.exists(KIT + "井架.png"): _beam = load(KIT + "井架.png")
	process_physics_priority = 12
	_wad_x = float(all.wad.near)                              # 头一口一定糊上：先看见它怎么咳
	_weed = load(WEED)
	gone = main.flag(str(all.flag))
	if gone: _wad = "eaten"
	_cloth = gone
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

	# 触手够得着网的左耳。站在桥上、石头后面都够不着。
	_pry.other = _pry.pos - Vector2(14, 4)
	_push.other = _push.pos - Vector2(RETURN_X, 0)

func _exit_tree() -> void:
	for a: Dictionary in [_push, _pry]: area.actions.erase(a)
	if is_instance_valid(main) and _hers != null: _hers._lose()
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

## 0 吸 1 停 2 吐。打瞌睡算停
func phase() -> int:
	if _nap: return 1
	var u: float = beat()
	return 0 if u < float(air.suck) else 1 if u < float(air.suck) + float(air.stop) else 2

## 卡住了，或者已经没了：不吼了（ears.gd、law.gd 来问）
func choked() -> bool:
	return gone or _end >= 0.0

# ---------------------------------------------------------------- 糊在网上的那团水草
## 正咳着：没遮挡的都要喷回去
func _coughing() -> bool:
	return _wad == "out" and _wad_t < float(all.wad.puff) and phase() == 1

func _wad_tick(dt: float) -> void:
	var q: Dictionary = all.wad
	var u: float = beat()
	_wad_t += dt
	if _end >= float(all.end.pop) + 1.0 and _wad in ["", "up", "out"]:      # 石头滚回去了，喷上来的水往坑里退，把它也带下去
		_wad_x = Vector2(_wad_at()[0]).x
		_wad_go("drain")
	match _wad:
		"":
			if _stone >= 0.0 and _wad_x > float(q.far) + 1.0: _wad_go("stone")
			elif phase() == 0 and u < minf(float(q.up[0]), float(q.fly[0])) and _near() and not choked() and not _net_off() and _bag.is_empty(): _wad_go("in" if _wad_x > float(q.far) + 1.0 else "up")
		"up":
			if u >= float(q.up[1]) or phase() != 0:
				_wad_x = float(q.near)
				_wad_go("")
				if _near(): law.sfx("pat")
		"in":
			if u >= float(q.fly[1]) and u - dt < float(q.fly[1]) and _near(): law.sfx("pat")
			if _end >= float(all.end.pop): _wad_go("eaten")
			elif choked(): return
			elif phase() != 0 and u >= float(air.suck) + float(q.cough) or _net_off() or _her.get("net", false) and _her.t > float(all.pull) + float(all.stuck):
				_wad_x = float(q[q.land[_wad_n % q.land.size()]])
				_wad_n += 1
				_wad_go("out")
				if _near(): law.sfx("ear_puff")
		"out": if _wad_t >= float(q.out): _wad_go("")
		"stone": if _wad_t >= 0.5: _wad_go("eaten")
		"drain": if _wad_t >= ROLL + SINK: _wad_go("eaten")

func _wad_go(to: String) -> void:
	_wad = to
	_wad_t = 0.0

static func _step_y(x: float) -> float:
	return _pit(x) if x > float(PIT[0][0]) else float(PIT[0][1])

## 草糊着的时候她拽一下滤网，往下出来两像素
func _tugged() -> float:
	return roundf(2.0 * sin(PI * minf(fmod(_pry_t, 0.5) / 0.28, 1.0))) if _twist >= 0.0 and _wad == "in" else 0.0

## 这团水草底下正中在哪、转了多少
func _wad_at() -> Array:
	var q: Dictionary = all.wad
	var u: float = beat()
	var near: Vector2 = Vector2(float(q.near), _step_y(float(q.near)))
	var net: Vector2 = Vector2(float(all.mouth[0]) - 2.0, float(all.mouth[1]) + 2.0)
	match _wad:
		"up":
			var k: float = clampf((u - float(q.up[0])) / (float(q.up[1]) - float(q.up[0])), 0.0, 1.0)
			var x: float = lerpf(float(q.far), float(q.near), k * k * (2.0 - k))
			return [Vector2(x, _step_y(x) - 5.0 * absf(sin(k * k * PI * 4.0)) * (1.0 - k)), 2.0 * TAU * k * k * (2.0 - k)]
		"in":
			var k: float = clampf((u - float(q.fly[0])) / (float(q.fly[1]) - float(q.fly[0])), 0.0, 1.0)
			if k <= 0.0: return [near + Vector2(roundf(0.6 + 0.6 * sin(u * 26.0)) * smoothstep(0.2, 0.8, u), 0), 0.0]      # 先被吸得直抖
			var at: Vector2 = near.lerp(net, pow(k, 1.4)) - Vector2(0, 46.0 * sin(PI * k))
			if k >= 1.0:
				var held: float = u - float(air.suck)
				if held > 0.0: at.x += signf(sin(u * 55.0)) * (1.0 if held < 0.4 else 2.0)
			at.y += _tugged()
			return [at, TAU * k]
		"out":
			var k: float = clampf(_wad_t / float(q.out), 0.0, 1.0)
			var e: float = 1.0 - pow(1.0 - k, 1.6)
			return [net.lerp(Vector2(_wad_x, _step_y(_wad_x)), e) - Vector2(0, 66.0 * sin(PI * e)), -2.0 * TAU * e]
		"stone":
			var k: float = pow(clampf(_wad_t / 0.5, 0.0, 1.0), 2.0)
			return [near.lerp(net, k) - Vector2(0, 40.0 * sin(PI * k)), TAU * k]
		"drain":
			var k: float = smoothstep(0.0, 1.0, _wad_t / ROLL)
			var x: float = lerpf(_wad_x, net.x, k)
			return [Vector2(x, _step_y(x)), TAU * k * roundf((net.x - _wad_x) / 90.0)]
	return [Vector2(_wad_x, _step_y(_wad_x)), 0.0]

func _draw_wad() -> void:
	if _wad == "eaten" or _weed == null: return
	if _wad == "drain" and _wad_t > ROLL:                      # 到水里了：晃着往下沉，水面以下的不画
		var s: float = (_wad_t - ROLL) / SINK
		var top: float = roundf(float(all.mouth[1]) - 17.0 + 19.0 * s * s)
		var tall: float = minf(19.0, float(all.mouth[1]) + 2.0 - top)
		if tall > 0.0: draw_texture_rect_region(_weed, Rect2(float(all.mouth[0]) - 19.0 + roundf(1.5 * sin(_wad_t * 4.0) * (1.0 - s)), top, 34, tall), Rect2(0, 0, 34, tall))
		return
	var c: Array = _wad_at()
	var turn: float = roundf(float(c[1]) / (PI / 8.0)) * PI / 8.0          # 一格一格转，和石头一样
	var half: float = lerpf(9.0, 15.0, absf(sin(turn)))
	PIXEL_TURN.spin(self, _weed, Rect2(Vector2.ZERO, _weed.get_size()), Vector2(17, 10), Vector2(c[0]).round() - Vector2(0, half), turn)

# ---------------------------------------------------------------- 打瞌睡
## 这一口没在吼（ears.gd、law.gd 来问）
func napping() -> bool:
	return _nap

func _doze() -> void:
	var u: float = beat()
	var q: Dictionary = all.nap
	var close: bool = (main.player.position - home).distance_to(_v(q.eye)) < float(q.wake)
	if u < _last:                                                  # 又一口
		_quiet = 0 if _nap else _quiet + 1
		_nap = _quiet >= int(q.after) and _near() and not close
		_woke = -1.0
	_last = u
	if close or not _her.is_empty() or _twist >= 0.0 or not _bag.is_empty():
		_quiet = -1
		_startle()

## 有东西响了（law.noise 转过来）：at 在哪响（世界坐标），far 传多远
func hear(at: Vector2, far: float) -> void:
	if _nap and (at - home).distance_to(_v(all.nap.eye)) < maxf(far, float(all.nap.hear)): _startle()

func _startle() -> void:
	if not _nap or _woke >= 0.0 or beat() > EARS.beat(air) - 0.7: return      # 本来就快醒了
	_woke = beat()
	law.sfx("tools_clink")

## 睡的图一圈四秒，一口气九秒半：先从吼完那个样子接进去打个小盹，再睡两圈，末了正好接上喝的第一格
func _nap_cell() -> int:
	var i: int = int(beat() * 10.0)
	if _woke < 0.0: return 6 + i if i < 9 else 22 - i if i < 16 else (i - 10) % 40
	var n: int = int((beat() - _woke) * 10.0)
	var left: int = int((EARS.beat(air) - beat()) * 10.0)
	if n < 3: return 28 + n                                        # 一激灵
	if left < 12: return (44 - left) % 40                          # 眼皮又往下掉，接着喝
	return 30 + int([0, 1, 2, 1][int((n - 2) / 3.0) % 4])

## 走近了镜头往它那边挪，看得见整个肚子
func look() -> Vector2:
	if gone and _end > 9.0: return Vector2.ZERO
	var at: Vector2 = main.player.position - home
	var over: float = smoothstep(float(all.end.pop), float(all.end.flat) + 0.2, _end) if main.player.axis() == 0 else 0.0      # 瘫下去的时候再往东让一点，看得见对面的坑沿
	# 人还站在上层木板时就能看见下面的管口。顺台阶往下走，逐渐收回这段俯视。
	var dip := clampf(-1457.0 - at.y, 0.0, 72.0)
	var ahead := lerpf(94.0, 44.0, smoothstep(4350.0, 4500.0, at.x))
	return Vector2(ahead + 40.0 * over, dip) * (1.0 - smoothstep(6.6, 9.0, _end)) * smoothstep(4160.0, 4330.0, at.x) * (1.0 - smoothstep(4500.0, 4700.0, at.x)) * smoothstep(-1700.0, -1600.0, at.y) * (1.0 - smoothstep(-1440.0, -1400.0, at.y))

func _near() -> bool:
	var at: Vector2 = main.player.position - home
	return absf(at.x - float(all.belly.x)) < float(all.near) and absf(at.y - float(all.belly.y)) < 200.0

func _net_off() -> bool:
	return main.flag(str(all.net))

# ================================================================ 她能做的
func action_rect_at(what: String) -> Rect2:
	if what == "net": return Rect2(home + _v(all.mouth) - Vector2(26, 24), Vector2(42, 28))
	return Rect2(home + _ready_bag() - Vector2(11, 21), Vector2(22, 22))

func _can_pry() -> bool:
	return not choked() and not _net_off() and phase() == 1 and not _coughing() and _bag.is_empty() and _her.is_empty()

func _hardware(dt: float) -> void:
	if _toss >= 0.0:
		_toss += dt
		if _toss >= 0.36:
			_toss = -1.0
			if _near(): law.sfx("pat")
	if _can_pry() and _wad != "in":
		if _lift == 0.0 and _near(): law.sfx("tools_clink")
		_lift += dt
	else: _lift = 0.0
	if _pin >= 0.0:
		_pin += dt
		if _pin > 0.64: _pin = -1.0

func why_not(_a: Dictionary) -> String:
	return ""

func run(what: String) -> bool:
	if not _her.is_empty() or _twist >= 0.0 or choked(): return false
	if what == "net":
		if not _can_pry(): return false
		_twist = 0.0
		_pry_t = 0.0
		main.player.facing = 1 if main.player.position.x < _pry.pos.x else -1
		main.player.frozen = true
		law.sfx("wire_scrape")
		return true
	if what != "mud" or not _bag.is_empty() or _net_off(): return false
	var from := _ready_bag()
	if not main.memory.get("mud_rim", false):
		var take: Dictionary = _lay_mud()
		if not take.ok: return false
		main.memory["mud_rim"] = take.what                     # 退出也留在坡上，连同来历一起存
	_startle()
	_bag = {"st": "down", "t": 0.0, "from": from}
	law.sfx("pat")
	main.save_soon()
	return true

# 和背包拿东西同一顺序。如果改走拆网这条路，没吃掉的泥袋要能捡回来。
func _lay_mud() -> Dictionary:
	var bag: Array = law.eco.s.bag
	var k := -1
	for i in bag.size():
		if bag[i].id != all.mud.item: continue
		if k < 0 or bag[k].has("from") or bag[i].has("stolen"): k = i
	return law.eco.lay(k)

func _leave_mud() -> void:
	var q: Variant = main.memory.get("mud_rim", false)
	if not q: return
	var item: Dictionary = q if q is Dictionary else {"id": all.mud.item}     # 旧档只记了 true
	item["at"] = [float(all.rim[0]) - RETURN_X, all.rim[1]]
	main.memory["laid"] = main.memory.get("laid", []) + [item]
	main.memory.erase("mud_rim")
	main.save_soon()

func _twisting(dt: float) -> void:
	_twist += dt
	if _wad == "in":                                           # 草还糊着，拧不动：网给拽出来一点又弹回去，草跟着抖
		# 试出卡住了还能往石头后面撤。松手不会让风停，咳出来时仍要躲好。
		if main.player._held("left"):
			_let_go()
			law.sfx("lift_creak")
			return
		_twist = minf(_twist, 0.15)
		if int(_pry_t / 0.5) != int((_pry_t + dt) / 0.5): law.sfx("lift_creak")
		_pry_t += dt
	if main.player.look.has_method("hauling"):
		var grip: Vector2 = home + _v(all.mouth) + Vector2(-14, -13 + _tugged())
		main.player.look.hauling(grip, sin(PI * _twist / float(all.twist)))
	if phase() != 1 or _coughing():                            # 没赶上，它吐了、咳了
		_twist = -1.0
		main.player.frozen = false
		_take_her(phase() == 0)
	elif _twist >= float(all.twist):
		_twist = -1.0
		main.player.frozen = false
		law.sfx("tools_clink")
		_toss = 0.0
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
			if _bag.t >= float(all.mud.back):
				_bag = {}
				if _near(): law.sfx("pat")

func _choke(what: String) -> void:
	_what = what
	_nap = false
	_lag = maxf(1.5 - beat(), 0.0)
	_end = 0.0 if _lag > 0.0 else 0.3          # 过了 1.5 秒才卡住的：直接从管子猛抽那一下接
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
		if was < float(all.pull) and t >= float(all.pull):
			_pin = 0.0
			law.sfx("tools_clink")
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
	p.facing = 1                                                # 朝着它
	if f >= 1.0:
		if p.look.has_method("tumbled"): p.look.tumbled()         # 滚半圈坐住、扶正帽子（look_hero.gd）
		if _her.net and not _net_off():
			law.sfx("tools_clink")
			main.memory["net_rim"] = true                     # 网跟着她落在西沿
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
	var sat: float = t - float(all.fly)
	var up: bool = sat > float(all.early) and (p._held("left") or p._held("right") or p._held("jump") or p._held("hide"))      # 坐起来了，按方向、跳、躲都能提前起来
	if up or sat >= float(all.daze): _let_go()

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
	var ph: int = 2 if _coughing() else phase()
	if not out or ph == 1 or main.busy or p.frozen or p.carried or ph == 0 and _net_off():
		_open_t = 0.0
		return
	_open_t += dt
	if _open_t >= float(all.grab if ph == 0 else all.blown): _take_her(ph == 0)

# ================================================================ 稀泥：绳姨架子边那袋。怎么拿、怎么换 → mud_bag.gd
## 这会儿她那儿该不该有一袋
func _rack() -> bool:
	if choked() or _net_off() or main.memory.get("mud_rim", false) or law.eco.count(str(all.mud.item)) > 0: return false
	return _roper()

## 绳姨在不在场（拉绳的那两段，和晌午坐在袋子上的那段，换完也算）
func _roper() -> bool:
	if not is_instance_valid(_rope) or _rope.is_queued_for_deletion():
		_rope = null
		for n in main.residents:                                # 不写类型：里头可能有刚收走的
			if is_instance_valid(n) and not n.is_queued_for_deletion() and str(n.spec.get("name", "")) == "绳姨" and (str(n.spec.get("act", "")) == "tug" or n.spec.has("on_mud")): _rope = n
	return _rope != null

func near_mud() -> bool:
	return _hers.near()

func take_mud() -> void:
	_hers.take()

func focus_rect() -> Rect2:
	return Rect2(home + _hers.at() - Vector2(11, 18), Vector2(22, 18))

func hints() -> PackedStringArray:
	return _hers.hints()

# ================================================================ 绳姨的井绳
func _well_near(w: Dictionary, mid: Vector2) -> bool:
	return absf(mid.x - float(w.x)) < 300.0 and mid.y > float(w.y) - 220.0 and mid.y < float(w.floor) + 150.0

## 井绳一直挂在横梁上，由这里画。她攥着的时候绷直，正好在她手里那根后面；松手荡两下，慢慢停；底下拽绳，绳子一抖，她就跑回来
func _swing(dt: float) -> void:
	var mid: Vector2 = area.origin + main.VIEW / 2.0 - home
	for w: Dictionary in _wells:
		if not _well_near(w, mid): continue
		var here: bool = _roper() and str(_rope.spec.get("act", "")) == "tug" and absf(float(_rope.spec.at) + float(_rope._off) - home.x - 18.0 - float(w.x)) < 4.0
		var out: bool = here and _rope.away()
		var held: bool = here and not out and _rope.led.is_empty()
		if w.held and not held: w.av = 17.0                          # 松手
		w.held = held
		if out and int(_rope.step) == RESIDENT.ACT:
			if not w.told and float(_rope._st) > _rope.look.length("shake") - 0.35:      # 底下拽了一把
				w.told = true
				w.bv = 60.0
		else: w.told = false
		w.wind = 0.0 if here else move_toward(float(w.wind), 1.0, dt / 4.0)              # 没人的时候只有风
		if held:
			w.a = 0.0
			w.av = 0.0
			w.b = 0.0
			w.bv = 0.0
			continue
		var push: float = (9.0 * sin(main.clock * 1.1 + float(w.x)) + 26.0 * WIND.gust(WIND.now, home.x + float(w.x)) * WIND.still) * float(w.wind)      # 和布、草、沙同一阵风，往右推
		w.av += (push - 20.0 * float(w.a) - 2.6 * float(w.av)) * dt
		w.a += float(w.av) * dt
		w.bv += (-900.0 * float(w.b) - 11.0 * float(w.bv)) * dt
		w.b += float(w.bv) * dt

func _draw_wells() -> void:
	if _beam == null: return
	var mid: Vector2 = area.origin + main.VIEW / 2.0 - home
	for w: Dictionary in _wells:
		if not _well_near(w, mid): continue
		var x: float = w.x
		var g: float = w.y
		var top: int = int(g) - 50
		var end: int = int(w.floor) - 12
		var y: int = maxi(top, floori(mid.y) - 140)
		var stop: int = mini(end, ceili(mid.y) + 140)
		while y < stop:                                              # 一截一截画：同一截里歪得一样多、一样暗
			var off: float = _bend(w, float(y - top) / float(end - top))
			var row: int = posmod(y - int(g) + 12, 9)
			var n: int = 1
			while n < 24 and y + n < stop and _bend(w, float(y + n - top) / float(end - top)) == off: n += 1
			var dim: float = clampf((y - g) / 60.0, 0.0, 1.0)      # 越往井里越暗
			draw_texture_rect_region(_beam, Rect2(x + off, y, 2, n), Rect2(58, row, 2, n), Color(1.0 - 0.54 * dim, 1.0 - 0.6 * dim, 1.0 - 0.63 * dim))
			y += n
		draw_texture_rect_region(_beam, Rect2(x - 34.0, g - 58.0, 56, 72), Rect2(0, 0, 56, 72))
		draw_texture_rect_region(_beam, Rect2(x - 7.0, float(w.floor) - 13.0, 16, 14), Rect2(62, 0, 16, 14), Color(0.62, 0.56, 0.54))

## 绳子在这一段歪出去几像素：两头拴着，中间鼓
static func _bend(w: Dictionary, u: float) -> float:
	return roundf(float(w.a) * sin(PI * u) + float(w.b) * sin(3.0 * PI * u))

# ================================================================ 每帧
func _physics_process(dt: float) -> void:
	_full = maxf(_full - dt, 0.0)
	_swing(dt)
	_hers.tick(dt)
	if main.memory.has("mud_rim") and _net_off() and _bag.is_empty(): _leave_mud()
	if gone:
		_end += dt
		_wad_tick(dt)
		_step_on()
		_farewell(dt)
		return
	if not _checked:                                          # 老存档停在它趴着的地方：挪到西沿
		_checked = true
		var at: Vector2 = main.player.position - home
		if at.x > 4506.0 and at.x < 4745.0 and at.y > -1900.0 and at.y < -1440.0: main.player.place(home + _v(all.rim) - Vector2(0, 1))
	if _end < 0.0 and _stone < 0.0: _doze()
	_wad_tick(dt)
	if not _her.is_empty(): _carry_her(dt)
	elif _twist >= 0.0: _twisting(dt)
	elif _end < 0.0: _wind(dt)
	if not _bag.is_empty() and _end < 0.0: _roll(dt)
	var ph: int = phase()
	if _lag > 0.0: _lag -= dt
	elif _end >= 0.0:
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
	_hardware(dt)
	var ready_: bool = not choked() and _stone < 0.0 and _her.is_empty() and _twist < 0.0
	_show_key(_push, ready_ and not _net_off() and _bag.is_empty() and (main.memory.get("mud_rim", false) or law.eco.count(str(all.mud.item)) > 0))
	_show_key(_pry, ready_ and _can_pry())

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

## 摊平以后她走在那张皮上：图里的上沿比底下的台阶高几像素，画她的时候往上抬，碰撞不变。离地就按高度慢慢收，和 hang.gd 一样
func _step_on() -> void:
	var p: CharacterBody2D = main.player
	var f: Vector2 = p.feet() - home
	var line: Array = _kit["上沿"]
	var a: float = line[0][0]
	var b: float = line[-1][0]
	if p.carried or f.x < a - 14.0 or f.x > b + 14.0: return
	var i: int = clampi(floori((f.x - a) / 6.0), 0, line.size() - 2)
	var top: float = lerpf(line[i][1], line[i + 1][1], clampf((f.x - float(line[i][0])) / 6.0, 0.0, 1.0))
	var up: float = _pit(f.x) - f.y                                  # 离台阶多高
	var side: float = smoothstep(a - 14.0, a, f.x) * (1.0 - smoothstep(b, b + 14.0, f.x)) * smoothstep(float(all.end.pop), float(all.end.flat) + 0.3, _end)
	if p.state == "ground" and absf(up) < 16.0: p.look.position.y += roundf((top - f.y) * side)
	elif p.state != "ground" and up > -4.0 and up < 40.0: p.look.position.y += roundf((top - _pit(f.x)) * side * (1.0 - maxf(up, 0.0) / 40.0))

# ================================================================ 画
func _process(_dt: float) -> void:
	_rise()
	var mid: Vector2 = area.origin + main.VIEW / 2.0 - home
	_fetch(mid)
	visible = mid.x > 3700.0 and mid.x < 5400.0 and mid.y > -1950.0 and mid.y < -900.0 or _hers.out and is_instance_valid(_hers.who) and absf(mid.x - float(_hers.at().x)) < 400.0 or _wells.any(_well_near.bind(mid))
	if gone and not _cloth and _end > float(all.end.flat) and (absf(mid.x - 4640.0) > 460.0 or absf(mid.y + 1490.0) > 260.0): _cloth = true      # 这一屏看不见了才晾上
	if visible:
		queue_redraw()
		_fore.queue_redraw()

## 图不小，走近才读，后台读，走远放掉
func _fetch(mid: Vector2) -> void:
	var far: float = maxf(absf(mid.x - 4640.0), absf(mid.y + 1400.0))
	if far > 2200.0:
		_pic = null
		_rock = null
		_asked = false
	elif far < 1700.0 and _pic == null:
		if not _asked:
			_asked = true
			ResourceLoader.load_threaded_request(KIT + "图.png")
		elif far < 700.0 or ResourceLoader.load_threaded_get_status(KIT + "图.png") == ResourceLoader.THREAD_LOAD_LOADED:
			_pic = ResourceLoader.load_threaded_get(KIT + "图.png")
			_rock = load(KIT + "石头.png")

static func _r(i: int) -> float:
	return fposmod(sin(i * 12.9898 + 4.1) * 43758.5453, 1.0)

## 现在放哪一段、第几格
func _cell() -> Array:
	var q: Dictionary = all.end
	if gone or _end >= float(q.pop): return ["崩", clampi(int((_end - float(q.pop)) * 10.0), 0, _kit.clips["崩"]["身"].size() - 1)]
	if _lag > 0.0: return ["喝", clampi(int((1.5 - _lag) * 10.0), 0, 14)]
	if _end >= 0.0: return ["塞", mini(int(_end * 10.0), 29)]
	if _nap: return ["睡", _nap_cell()]
	var u: float = beat()
	if phase() == 1 and _wad == "in": return ["停", [0, 1, 2, 21, 22, 23, 24][clampi(int((u - float(air.suck)) * 10.0), 0, 6)]]      # 管子越憋越细
	if _coughing(): return ["吼", clampi(int(_wad_t * 10.0), 0, 2)]
	var from: Array = [0.0, float(air.suck), float(air.suck) + float(air.stop)]
	var n: String = ["喝", "停", "吼"][phase()]
	return [n, clampi(int((u - float(from[phase()])) * 10.0), 0, _kit.clips[n]["身"].size() - 1)]

func _put(i: int, on: Node2D = null) -> void:
	if i < 0: return
	if on == null: on = self
	var q: Array = _kit.parts[i]
	on.draw_texture_rect_region(_pic, Rect2(q[4], q[5], q[2], q[3]), Rect2(q[0], q[1], q[2], q[3]))

## 小件.png 里第 row 行第 col 格，一格 40×40，左上角放在 at
func _bit(row: int, col: int, at: Vector2, on: Node2D = null) -> void:
	if on == null: on = self
	if _bits != null: on.draw_texture_rect_region(_bits, Rect2(at.round(), Vector2(40, 40)), Rect2(col * 40, row * 40, 40, 40))

## 崩完了，摊着
func _flat() -> bool:
	return _pic != null and _end >= float(all.end.pop) and int(_cell()[1]) == _kit.clips["崩"]["身"].size() - 1

func _clasp(col: int, row: int, at: Vector2) -> void:
	_fore.draw_texture_rect_region(CLASP, Rect2(at.round(), Vector2(20, 16)), Rect2(20 * col, 16 * row, 20, 16))

func _draw_clasp() -> void:
	if _pic == null or choked() or _net_off(): return
	var n := clampi(int(main.memory.get("pump_loose", 0)), 0, 3)
	if _her.get("suck", false) and _her.t < float(all.pull): n = maxi(n - 1, 0)
	var band := _v(all.mouth) - Vector2(10, 25)
	_clasp(n, 1, band)
	if _pin >= 0.0:
		var t := _pin
		_clasp(4, 1, band + Vector2(5 * (n - 1) - 78 * t, -178 * t + 300 * t * t))
	if _her.get("net", false) and _her.t > float(all.pull) + float(all.stuck): return
	# 草还堵着时听不到松扣声。咳完弹起，下一阵风前先压低。
	var frame := mini(3, ceili(_lift * 22.0))
	if not _nap and beat() > float(air.suck) + float(air.stop) - 0.25: frame = mini(2, frame)
	var tug := clampf(_twist / float(all.twist), 0.0, 1.0)
	var pivot := _v(all.mouth) + Vector2(-13, -5 + _tugged() - 2 * n - 9 * tug)
	_clasp(frame, 0, pivot - Vector2(14, 13))

func _draw_fore() -> void:
	_draw_clasp()
	if _toss >= 0.0:
		var k := clampf(_toss / 0.36, 0.0, 1.0)
		var rest := Vector2(4454, _pit(4474.0) - 28.0)
		var at := Vector2(4480, -1490).lerp(rest, k) - Vector2(0, 12.0 * sin(k * PI))
		_bit(1, maxi(0, roundi(7 - k * 10.0)) if k < 0.8 else 8, at, _fore)
	_draw_mud()
	if _bag.is_empty() and area.actions.has(_push) and not main.memory.get("mud_rim", false) and _bits != null:
		var k := _unpack()
		if k > 0.0:
			# 从大衣下摆露出来，放在脚边。经过西沿没推就收回去。
			var rows := ceili(k * 20.0)
			var foot := _ready_bag().round()
			_fore.draw_texture_rect_region(_bits, Rect2(foot - Vector2(20, rows), Vector2(40, rows)), Rect2(0, 32 - rows, 40, rows))
	if _flat():
		_put(_kit["残骸"]["前"], _fore)
		if _cloth: _put(_kit["残骸"]["晾布"], _fore)
	if not _her.is_empty() and _her.net and _her.t > float(all.pull) + float(all.stuck) and not _net_off():      # 抱着网飞
		_bit(1, 9, main.player.position - home + Vector2(-20, -39), _fore)

func _draw() -> void:
	_draw_wells()
	if _pic != null:
		var c: Array = _cell()
		var q: Dictionary = _kit.clips[c[0]]
		var i: int = c[1]
		var wet: Dictionary = _kit.water["吸" if _lag > 0.0 else "停" if choked() else "吐" if _coughing() else ["吸", "停", "吐"][phase()]]
		var w: int = int(main.clock * 10.0) % 8
		if _wad == "drain": _draw_wad()                         # 从石头后头过去
		if not (_stone >= 0.0 or _what == "stone"): _draw_stone()
		_put(q["后"][i])
		_put(wet["后"][w])
		_put(_kit["残骸"]["身"] if _flat() else q["身"][i])
		if _stone >= 0.0 or _what == "stone": _draw_stone()
		_draw_net(q, i)
		if _wad != "drain": _draw_wad()
		if _what == "mud" or gone and not _net_off(): _put(q["泥"][i] if q.has("泥") else _kit.clips["塞"]["泥"][0])
		_put(wet["前"][w])
		_put(q["泄"][i])
		_put(q["板"][i])
	_draw_blast()
	_draw_hers()

## 石头。被吸过去、咬在管口、崩开的时候顶出来，滚回它原来的地方附近
func _draw_stone() -> void:
	var at: Vector2 = _v(all.stone)
	var turn: float = 0.0
	var mouth: Vector2 = Vector2(float(all.mouth[0]), _pit(float(all.mouth[0])))
	var back: float = clampf((_end - float(all.end.pop)) / 0.9, 0.0, 1.0)
	if _what == "stone" or gone and _net_off():
		var k: float = 1.0 - pow(1.0 - back, 2.0)
		var x: float = lerpf(mouth.x, at.x + 2.0, k)
		at = Vector2(x, lerpf(mouth.y - 4.0, _pit(x), minf(back * 5.0, 1.0)) - 9.0 * absf(sin(back * TAU)) * (1.0 - back))
		turn = -k * TAU                                                  # 正好一整圈：停下来受光的还是上头
	elif _stone >= 0.0:
		var k: float = pow(clampf(_stone / 0.5, 0.0, 1.0), 2.0)
		var x: float = lerpf(at.x, mouth.x, k)
		at = Vector2(x, _pit(x) - 4.0 * k)
		turn = k * TAU
	elif _net_off() and not choked() and phase() == 0 and beat() <= 0.3:
		# 网已经不在了，下一口先晃一下才滚动。
		at.x += roundf(2.0 * sin(beat() * 42.0))
	turn = roundf(turn / (PI / 8.0)) * PI / 8.0                          # 一格一格转
	PIXEL_TURN.spin(self, _rock, Rect2(Vector2.ZERO, _rock.get_size()), Vector2(30, 21), at.round() + Vector2(0, -20), turn)

## 管口的滤网。每被吸上去一回就松一扣，歪一点；拧下来的掉在管口边上，抱着飞出来的落在西沿
func _draw_net(q: Dictionary, i: int) -> void:
	if _net_off():
		if main.memory.get("net_rim", false): _bit(1, 10, _v(all.rim) + Vector2(-66, -28))
		elif _toss < 0.0: _bit(1, 8, Vector2(4454, _pit(4474.0) - 28.0))
		return
	if _her.get("net", false) and _her.t > float(all.pull) + float(all.stuck): return
	var n: int = clampi(int(main.memory.get("pump_loose", 0)), 0, 2)
	var turn: float = lerpf(8.0 * n, 51.0, clampf(_twist / float(all.twist), 0.0, 1.0))
	if _twist >= 0.0 and turn >= 16.0: _bit(1, clampi(roundi((turn - 16.0) / 5.0), 0, 7), Vector2(4480, -1490))
	else:
		draw_set_transform(Vector2(0, _tugged()))
		_put(q["网" if n == 0 else "网%d" % n][i])
		draw_set_transform(Vector2.ZERO)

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
	var thin: float = 1.0
	if ph == 1:                                                # 咳的那一下也喷，散得快
		if _wad != "out" or _wad_t > 0.8: return
		ph = 2
		thin = 1.0 - smoothstep(float(all.wad.puff), 0.8, _wad_t)
	for i: int in 34:
		var k: float = fposmod(_r(i) + main.clock * (0.9 + 0.5 * _r(i + 7)), 1.0)
		var far: float = (1.0 - k) if ph == 0 else k
		var reach: float = (44.0 if ph == 0 else 150.0) * (0.6 + 0.4 * _r(i + 20))
		var x: float = m.x - 8.0 - reach * far
		var y: float = _pit(x) - 3.0 - 26.0 * _r(i + 40) * (0.4 + 0.6 * far) - 6.0
		var ink: Color = GRASS if i % 5 == 0 else MUD if i % 5 == 1 else WATER
		draw_rect(Rect2(roundf(x), roundf(y), 2 if i % 5 < 2 else 5, 2 if i % 5 < 2 else 1), Color(ink, 0.75 * sin(PI * k) * thin))
	if ph == 2 and beat() < 6.3:                               # 糊在网上那一坨，一下子喷开
		var t2: float = _wad_t if phase() == 1 else beat() - float(air.suck) - float(air.stop)
		for i: int in 24:
			var at: Vector2 = m + Vector2.from_angle(PI + 0.9 * (_r(i) - 0.2)) * (90.0 + 150.0 * _r(i + 5)) * t2 + Vector2(0, 150.0 * t2 * t2)
			if at.y < _pit(at.x): draw_rect(Rect2(at.round(), Vector2(3, 2)), Color(GRASS if i % 3 == 0 else MUD, thin))

## 一袋稀泥，袋底正中在 at。col：0 立着 1 坐扁 2 躺着，3 往后是滚的八个方向，每个往右多倒 45 度
func _sack(at: Vector2, col: int = 0) -> void:
	_bit(0, col, at - Vector2(20, 32), _fore)

## 她那一袋：踩着的、拽着的、抛回去的
func _draw_hers() -> void:
	if not _hers.out or not is_instance_valid(_hers.who): return
	_bit(0, _hers.col(), _hers.at() - Vector2(20, 32))

func _unpack() -> float:
	var d: Vector2 = main.player.feet() - home - _v(all.rim)
	return (1.0 - smoothstep(32.0, 60.0, absf(d.x))) * (1.0 - smoothstep(24.0, 42.0, absf(d.y)))

func _ready_bag() -> Vector2:
	var rim := _v(all.rim)
	if main.memory.get("mud_rim", false): return rim - Vector2(RETURN_X, 0)
	var feet: Vector2 = main.player.feet() - home
	return (feet - Vector2(0, 10)).lerp(Vector2(clampf(feet.x + 19, rim.x - RETURN_X, rim.x), rim.y), _unpack())

func _draw_mud() -> void:
	var rim: Vector2 = _v(all.rim)
	if _bag.is_empty():
		if main.memory.get("mud_rim", false): _sack(_ready_bag())
		return
	var n: int = int(float(_bag.t) * 10.0)                       # 换方向一格 100 毫秒，走是平滑的
	match _bag.st:
		"down":                                                  # 连滚带滑，到底是躺着的
			var x: float = lerpf(rim.x, float(all.mouth[0]) - 4.0, pow(clampf(_bag.t / float(all.mud.slide), 0.0, 1.0), 1.5))
			var k := smoothstep(0.0, 0.18, float(_bag.t))
			var at: Vector2 = _bag.from.lerp(Vector2(x, _pit(x)), k)
			_sack(at - Vector2(0, 4.0 * sin(k * PI)), 3 + roundi(10.0 * pow(clampf(n / (float(all.mud.slide) * 10.0), 0.0, 1.0), 1.5)) % 8)
		"lie": _sack(Vector2(float(all.mouth[0]) - 4.0, _pit(float(all.mouth[0]) - 4.0)), 2)
		"back":                                                  # 喷上去，越过西沿，再慢慢滚回脚边，立住
			var k: float = clampf(_bag.t / 0.8, 0.0, 1.0)
			if k < 1.0: _sack(Vector2(lerpf(float(all.mouth[0]), rim.x - 60.0, k), lerpf(_pit(float(all.mouth[0])), rim.y, k) - 70.0 * sin(PI * k)), 3 + posmod(2 - n, 8))
			else:
				var j: float = smoothstep(0.0, 1.0, (_bag.t - 0.8) / (float(all.mud.back) - 0.8))
				_sack(Vector2(lerpf(rim.x - 60.0, rim.x - RETURN_X, j), rim.y), 3 + posmod(-roundi((1.0 - j) * 6.0), 8))
