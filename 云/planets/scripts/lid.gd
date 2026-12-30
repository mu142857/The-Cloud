extends Node2D
## 坐在窑坡大烟囱上的那只飞碟。大秤倒了以后它没地方待，嫌冷，一屁股坐在烟囱口上，像锅盖。烟出不去，全从旁边矮烟囱的门洞喷出来，坡顶过不去；
## 烟也顺着通风井灌进老土洞，底下一样走不通。
## 一圈 11 秒：喷烟，它给顶得一跳一跳 → 给吵醒了，飘起来照坡顶 → 坐回去睡，最后一秒锅盖先响。
## 清法：把手边那只罐子推进门洞，下一口烟把它抖着一点一点推出来，她去顶也顶不住，两秒后飞出去，滚回原处。趁它往外退，或者再推进去，自己挨着它变成罐子，两只顶得住。烟憋不住了，「嘭」，飞碟像瓶塞一样冲上天。
## 数 → data/lid.json，里头的 on 是总开关，关着的时候什么都不建。law.gd 建，挂在区域底下。坐标全是镇坐标（自己站在 home，画的时候直接用镇坐标）。
##
## 飞碟就是一只平常的 drone.gd（law.gd 的 _saucers() 问 saucer() 要）：照见、抓走、扣东西都是它自己的规矩。它这会儿在哪、灯亮几成、眼皮睁多大，回头来问这里（drone.led）。
## 它提着她的时候这一圈先停着；放开她以后接着往下演，灯不再亮，回去睡。
## 罐子是 touch.gd 管着的那两只旧罐子，这一段里借过来自己摆（不会碎，也踢不走），完了还回去。
## 存档只看 yao_lid_gone。没演完就退出的，回来从头。
## 老窑底下那面砖墙归 lid_wall.gd。走到坡顶呛着的路人归 lid_folk.gd。窑口扇烟的焦叔归 lid_jiao.gd。

const FIRE := preload("res://planets/art/newlook/lid/双胆火照.png")
const WALL := preload("res://planets/scripts/lid_wall.gd")
const FOLK := preload("res://planets/scripts/lid_folk.gd")
const JIAO := preload("res://planets/scripts/lid_jiao.gd")
const DATA := "res://planets/data/lid.json"
const PUFF := "res://planets/art/air/puff.png"          # 小团的：砖缝里渗的、飞碟掉下来拖的、扬起来的土
const KILN := "res://planets/art/newlook/lid/窑烟.png" # 大团的：64×48 一格，8 格，上排往上拱，下排贴地滚。没导入就全用小团的
const SOOT := "res://planets/art/newlook/lid/煤灰.png" # 飞碟身上蹭的灰，和机身.png 一格对一格
## 顶着用的 puff.png 每行三档灰，照深浅换成这几排颜色，一排是一团烟的暗、中、亮。前四排是窑烟：贴地的暗红褐，越往上、越朝太阳越米黄；最后一排是坡后头扬起来的土
const TONES: Array[Array] = [["43201a", "56291f", "6a3627"], ["643225", "7e4630", "985c3e"], ["925a3e", "b07c54", "c89a6c"], ["bc8c60", "d8b482", "ecd2a4"], ["7a4632", "a06c4a", "c89a70"]]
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
var _far := Node2D.new()                       # 坡后头的：掉下去拖的烟、扬起来的土
var folk: Node2D                               # 走到坡顶呛着的路人，见 lid_folk.gd
var jiao: Node2D                               # 窑口扇烟的焦叔、拱门砖缝里的烟和火光，见 lid_jiao.gd
var _sooty := -1.0                             # 她给喷出来几秒了，等她站住了演一脸灰。-1 = 没有
var _drag := Vector2.INF                       # 掉下来拖的烟：上一团出在哪
var _run := 0.0                                # 掉下来拖着烟走了多远
var _lit := 0.0
var _paired := false
var _braced := false                           # 这一帧正挨着罐子：烟给罐子挡着，不直接推她
var _sunk := false                             # 飞碟挪到坡后头那一层去了
var _tex: Texture2D
var _kiln: Texture2D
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
	if not on():
		for n: Node2D in [_back, _front]: n.free()      # 还没挂上去，不放掉就漏了
		return false
	home = area.book.home_at
	_move_gates()
	name = "Lid"
	position = home
	process_physics_priority = 14                 # 她、飞碟都走完这一帧
	process_priority = 93
	_tex = _dye()
	if ResourceLoader.exists(KILN): _kiln = load(KILN)
	_back.z_index = area.chen_z - 1
	_front.z_index = area.chen_z + 2
	_far.z_index = int(area.stream.z_of.get("后一", 0)) + 4      # 滑槽（后一 + 1）前头，土崖后头
	for n: Node2D in [_back, _front, _far]:
		n.material = CanvasItemMaterial.new()      # 自己照天色乘，air.gd 不来染
		n.draw.connect(_draw_smoke.bind(n))
		add_child(n)
	folk = FOLK.new()
	folk.build(self)
	add_child(folk)
	jiao = JIAO.new()
	add_child(jiao)
	jiao.build(self)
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
	if k <= 0.0: return 0.0
	# 窑内和后门下坡不跟着飞碟抬头。窑背和下坡相隔约 58 像素，按斜面分开。
	# 正在推罐时保持烟囱取景，免得罐子落到门槛时镜头往下窜。
	var p: Vector2 = main.player.position
	var foot: float = area.foot_at(p)
	var kiln: Dictionary = area.town.houses["sand_yaopo/yao"]
	var base: Vector2 = main.player.safe_pos if main.player.state == "air" else main.player.feet()
	var back: Vector2 = base - kiln.doors[-1]
	var lower := 1.0 if kiln.inside else 0.0
	if not kiln.inside and back.x < 16.0 and not jars.any(func(j): return j.at in ["push", "tip", "in"]):
		lower = smoothstep(-42.0, -14.0, back.y + back.x * 0.353) * (1.0 - smoothstep(0.0, 16.0, back.x))
	var street := minf(0.0, p.y - home.y - foot - float(spec.rim) - 10.0)
	# 灯心上方有 56 像素机身和天线，再留 6 像素。喷烟前先抬，飞碟坐稳才落。
	var rise: float = p.y - home.y - float(spec.sit[1]) + 62.0 - foot
	var extra := 0.0
	if state == POP:
		extra = float(spec.more) * smoothstep(0.0, 0.5, st) * (1.0 - smoothstep(1.2, 2.2, st))
	elif state == ROUND:
		var ready := smoothstep(float(spec.rattle), float(spec.all), t)
		var flying := 1.0 - smoothstep(float(spec.home[1]), float(spec.home[1]) + 0.8, t)
		extra = (float(spec.sit[1]) - float(spec.aim[1])) * maxf(ready, flying)
	elif state in [BUILD, HOLD]:
		extra = 9.0 * smoothstep(0.0, 0.45, st) if state == BUILD else 9.0
	var up := clampf(rise, -20.0, float(q[2])) + extra
	if state != POP: up = minf(up, 256.0 - foot)
	return k * lerpf(up, street, lower)

# ================================================================ 飞碟来问的（drone.gd）
## 灯心在哪，镇坐标
func lens() -> Vector2:
	var sit: Vector2 = _v(spec.sit)
	var aim: Vector2 = _v(spec.aim)
	match state:
		BUILD: return sit - Vector2(0, 1.0 + 9.0 * st / float(spec.grace) * absf(sin(st * 14.0)))
		HOLD: return sit - Vector2(0, 1.0 + (7.0 + 6.0 * st / float(spec.hold)) * absf(sin(st * 17.0)))
		POP:
			var q: Dictionary = spec.pop
			if st >= float(q.fall):                                  # 打着滚掉到坡后头去
				var d: float = clampf((st - float(q.fall)) / (float(q.thud) - float(q.fall)), 0.0, 1.0)
				return Vector2(lerpf(float(q.from[0]), float(q.to[0]), d), lerpf(float(q.from[1]), float(q.to[1]), d * (0.5 + 0.5 * d)))
			return sit + Vector2(float(q.side) * st, -float(q.up) * st + float(q.slow) * st * st)
		GONE: return sit
	if t < float(spec.puff): return sit - Vector2(0, _bump(t) * (25.0 if _strong else 19.0))
	var k: float = smoothstep(float(spec.rise[0]), float(spec.rise[1]), t) * (1.0 - smoothstep(float(spec.home[0]), float(spec.home[1]), t))
	var lit: float = clampf((t - float(spec.lamp[0])) / (float(spec.lamp[1]) - float(spec.lamp[0])), 0.0, 1.0)
	aim += Vector2(float(spec.sway) * sin(TAU * lit), 1.5 * sin(t * 5.0))
	var p := Vector2(lerpf(sit.x, aim.x, smoothstep(0.45, 1.0, k)), lerpf(sit.y, aim.y, k))      # 先往上拔出来，再往旁边飘；回来反着
	if t > float(spec.rattle): p.y -= 1.0 * absf(sin((t - float(spec.rattle)) * 16.0))
	return p

## 喷着烟，给顶起来几成：一下一下地跳，起得快、落得稳
static func _bump(at: float) -> float:
	for i: int in range(HOPS.size() - 1, -1, -1):
		if at < HOPS[i]: continue
		var u: float = clampf((at - HOPS[i]) / 0.38, 0.0, 1.0)
		return 4.0 * u * (1.0 - u) * (1.0 - 0.14 * i)
	return 0.0

## 机身歪几档（一档 2 度，东头低）：坐着睡的时候整个歪着，像没盖正的锅盖。给顶起来、锅盖响的时候晃一下，飘起来就正了
func tilt() -> int:
	var most: float = float(spec.tilt)
	match state:
		BUILD, HOLD: return int(most) if fmod(st, 0.2) < 0.1 else 1
		POP, GONE: return 0
	if t < float(spec.puff): return roundi(most * (1.0 - _bump(t)))
	if t > float(spec.rattle): return int(most) if fmod(t, 0.2) < 0.1 else 1
	return roundi(most * (1.0 - smoothstep(float(spec.rise[0]), float(spec.rise[1]), t) * (1.0 - smoothstep(float(spec.home[0]), float(spec.home[1]), t))))

## 烟囱口的砖沿在世界坐标多高：机身低过它的那几行不画，才像陷在里头。INF = 整个都画
func rim() -> float:
	return INF if state == GONE or state == POP and st > 0.06 else home.y + float(spec.rim)

## 正往外喷
func blowing() -> bool:
	return state == ROUND and t < float(spec.puff)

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
	if _sooty >= 0.0: _face(dt)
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
	_fire_tick(dt)
	if state != POP: _wind(dt)

func _process(dt: float) -> void:
	if state == GONE and _puffs.is_empty(): return
	if state != GONE: _big_smoke(0.0 if state != POP else smoothstep(0.6, 2.4, st))
	_step_smoke(dt)
	_left += dt
	if _left < BEAT: return
	_left = fmod(_left, BEAT)
	_back.queue_redraw()
	_front.queue_redraw()
	_far.queue_redraw()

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
	if not is_instance_valid(_drone): return
	_drone.led = self
	if ResourceLoader.exists(SOOT): _drone.soot = load(SOOT)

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
	# 压哨推过窑沿，罐子还在往下掉，不能要她再空等一整圈。
	if _plugs() > 0 or jars.any(func(j): return j.at == "tip"): _go(BUILD)

## 门洞里堵了几只：推进去的罐子，加上挨着门洞变成罐子的她
func _plugs() -> int:
	return jars.filter(func(j: Dictionary) -> bool: return j.at == "in").size() + int(_corked())

func _at_vent(feet: Vector2) -> bool:
	var d := feet - home - _v(spec.door)
	return absf(d.x) < float(spec.near) and d.y > -52.0 and d.y < 14.0

func _corked() -> bool:
	var p: CharacterBody2D = main.player
	return p.look.disguised() and not p.carried and _at_vent(p.feet())

## 西边落口比脚下的窑背低一层。她刚推过的罐子要隔着这层也认得出来。
func _model(feet: Vector2) -> String:
	if not _at_vent(feet): return ""
	for j: Dictionary in jars:
		if j.at in ["push", "tip", "in"] and (feet.x - home.x - float(spec.door[0])) * j.side > 0:
			return str(area.town.props[j.t._idx].spec.id)
	return ""

## 烟一股一股地憋：这一下正往外冲
func _gush() -> bool:
	return state == BUILD and fmod(st, 0.4) < 0.2

## 只有一只：抖着往外退，两秒后飞出去。她这时候变成罐子挨上来，就顶住了
func _build_up(dt: float) -> void:
	_knocking(dt, lerpf(0.22, 0.12, st / float(spec.grace)))
	if _plugs() >= 2 and jars.any(func(j: Dictionary) -> bool: return j.at == "in"):
		_go(HOLD)
		return
	if st < float(spec.grace): return
	var p: CharacterBody2D = main.player                 # 正缩到一半：等她缩完，不差这一下
	if p.look.hide_state() == p.look.CURLING and not p.carried and absf(p.position.x - home.x - float(spec.door[0])) < float(spec.near) and st < float(spec.grace) + 1.5: return
	_spit()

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
	_quake(10.0 + (22.0 if state == HOLD else 12.0) * st)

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
	_sooty = 0.0

## 滚完了、自己站住了，才演一脸灰。一直站不住（跑了、又变成罐子）就算了
func _face(dt: float) -> void:
	_sooty += dt
	var p: CharacterBody2D = main.player
	if _sooty > 4.0: _sooty = -1.0
	if _sooty < 0.3 or p.state != "ground" or p.frozen or p.carried or absf(p.velocity.x) > 8.0 or p.look.hide_state() != p.look.FREE: return
	_sooty = -1.0
	if p.look.has_method("sooty"): p.look.sooty()

func _side(x: float) -> int:
	return -1 if x < float(spec.door[0]) else 1

func _pop() -> void:
	if st >= 0.5: for j: Dictionary in jars: if j.at == "in": _throw(j)
	if st >= 0.8 and not _walls.is_empty():              # 烟散了，走得过去
		for b: StaticBody2D in _walls: b.queue_free()
		_walls.clear()
	var thud: float = float(spec.pop.thud)
	if st >= float(spec.pop.fall) and not _sunk:         # 这会儿在画面外：挪到坡后头那一层，再掉下来
		_sunk = true
		if _near(_v(spec.door)): law.sfx("tools_clink", 0.8, -6.0)      # 打着滚往下掉
		if is_instance_valid(_drone): for n: Node2D in [_drone._wire, _drone._eye, _drone._hull]: n.z_index = _far.z_index - 1
	if st >= thud and _tick < 50.0:                      # 掉到坡后头去了
		if is_instance_valid(_drone): for n: Node2D in [_drone._wire, _drone._eye, _drone._hull]: n.visible = false
		for i: int in (30 if _kiln != null else 60): _puff("dust", true)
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
		if v <= 1.0 or i == 0 and _braced: continue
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
	if not area.town.mimic_model.is_valid(): area.town.mimic_model = _model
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
			jars.append({"t": one, "side": int(q.side), "home": x, "edge": float(q.edge), "w": float(one.pic.tight), "x": x, "y": y, "at": "out", "u": 0.0, "vy": 0.0, "from": Vector2.ZERO, "slip": 0.0, "seat": x, "met": false})
			_settle(jars[-1])

func _give_back() -> void:
	if is_instance_valid(area) and is_instance_valid(area.town) and area.town.mimic_model == _model: area.town.mimic_model = Callable()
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
	_braced = false
	for j: Dictionary in jars:
		match str(j.at):
			"out", "push": _shove(j, dt)
			"tip":                                            # 从窑顶边上翻下去，正好落在门洞口
				j.vy += 980.0 * dt
				j.y += j.vy * dt
				j.x = move_toward(j.x, float(spec.door[0]), 92.0 * dt)
				if j.y >= float(spec.door[1]) and is_equal_approx(j.x, float(spec.door[0])): _plug(j)
				j.y = minf(j.y, float(spec.door[1]))
			"in": _squeeze(j, dt)
			"fly": _roll_out(j, dt)
		if state == ROUND and j.at in ["tip", "in"]: _brace(j)
		_settle(j)

## 罐塞住了口，继续推只能抵住它。留出第二只罐的身位，反向走随时松手。
func _brace(j: Dictionary) -> void:
	var p: CharacterBody2D = main.player
	var side: int = j.side
	if p.state != "ground" or p.frozen or p.carried or p.locked or main.busy or p.axis() != -side: return
	var f: Vector2 = p.feet() - home
	var d: float = (f.x - float(spec.door[0])) * side
	var reach: float = j.w / 2.0 + 13.0
	if d <= 0 or d > reach or not _at_vent(p.feet()): return
	var y: float = area.floor_y(p.position.x, p.feet().y, 14.0)
	p.position.x += side * minf(reach - d, 3.0)
	p.position.y += area.floor_y(p.position.x, y, 14.0) - y
	p.velocity.x = 0
	_braced = true
	if p.look.has_method("pushing"): p.look.pushing(-side, 0.0)

func _plug(j: Dictionary) -> void:
	j.at = "in"
	j.vy = 0.0
	j.t.lv = 0
	j.slip = 0.0
	j.seat = j.x
	j.met = false
	_sfx("cup_set")

## 堵在门洞里的这一只。只有它自己：烟冲一下它退一点，东边的顺着坡往外挪，西边的背后是窑墙，退不了，给烟从洞口托起来半截，烟从它底下的缝里冲；落回去刚好盖满（门洞补矮过，云/tools/sand_town/烟囱上的飞碟/门洞补矮.py）。
## 她站在后头往里顶，退得慢些，可脚底下跟着往后滑。变成罐子的她烟推不动，它碰上她就停住，「咚」
func _squeeze(j: Dictionary, dt: float) -> void:
	var p: CharacterBody2D = main.player
	var out: int = int(j.side)
	var full: float = float(spec.slip[0])
	var side_: float = 1.0 if out > 0 else 0.5                                  # 退一格，横着挪几格
	var d: float = (p.position.x - home.x - float(j.seat)) * out              # 她在它外头多远
	var hers: bool = d > 0.0 and p.state == "ground" and not p.carried and not main.busy and not p.frozen \
		and absf(p.feet().y - home.y - _ground(p.position.x - home.x, 146.0 if out > 0 else 122.0)) < 16.0
	var free: bool = p.look.hide_state() == p.look.FREE
	j.t.lv = int(sin(st * 60.0) * 1.9) if state in [BUILD, HOLD] else 0
	match state:
		BUILD:
			var step: float = full / float(spec.grace) * 2.0 * dt if _gush() else 0.0
			var room: float = (d - j.w / 2.0 - 3.0) / side_                              # 退到这儿就碰着她
			var high: bool = j.y - float(j.t.pic.high) < p.feet().y - home.y - 2.0      # 西边那只还在洞里，没露出来，够不着
			if hers and high and j.slip + step >= room - 1.0 and room > -10.0:
				if free:
					var press: bool = p.axis() == -out
					if press:
						step *= float(spec.slip[1])
						if p.look.has_method("pushing"): p.look.pushing(-out, 0.0)
					_braced = true
					var to: float = home.x + j.seat + out * ((j.slip + step) * side_ + j.w / 2.0 + 3.0)
					var was: float = area.floor_y(p.position.x, p.feet().y, 14.0)
					p.position.x = move_toward(p.position.x, to, 180.0 * dt)      # 一帧最多 3 像素：贴着墙站的时候要让开七八像素，不能一下子跳过去
					p.position.y += area.floor_y(p.position.x, p.feet().y, 14.0) - was
					p.velocity.x = 0.0
				else: step = 0.0
			j.slip = minf(j.slip + step, full)
		HOLD:
			var to_: float = j.slip
			if hers and not free: to_ = clampf(d - j.w / 2.0 - 12.0, 0.0, full + 4.0) if out > 0 else 0.0      # 西边的：她一压上来，落回洞里
			j.slip = move_toward(j.slip, to_, 90.0 * dt)
			if not j.met and is_equal_approx(j.slip, to_):
				j.met = true
				_sfx("jar_thump")
				_quake(40.0)
		ROUND: j.slip = move_toward(j.slip, 0.0, 30.0 * dt)
	j.x = float(j.seat) + out * float(j.slip) * side_
	if out > 0: j.y = _ground(j.x, 150.0)
	else: j.y = float(spec.door[1]) - 14.0 * clampf(j.slip / full, 0.0, 1.0)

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
		# 飞碟刚落座时，两边松放的罐子都轻摇两下。
		var beat: float = t - float(spec.home[1])
		j.t.lv = int(sin(beat * 16.0) * 1.8) * way if state == ROUND and beat > 0 and beat < 0.75 else 0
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
# 双胆火照。小烟囱上两只罐形火眼分别跟着实罐和她，压住以后回气管一路热到大烟囱顶。
# 与烟用同一组镇坐标。低处火眼离她近，先看这里，再顺着烧亮的管子看飞碟。
func _fire_tick(dt: float) -> void:
	var seats := 0
	for j: Dictionary in jars:
		if j.at == "in": seats += 1
	var full := seats == 2 or seats == 1 and _corked()
	_lit = _lit + dt if seats > 0 else 0.0
	if full and not _paired:
		_sfx("cup_clink")
	_paired = full
	if main.busy or not _near(_v(spec.door), 160.0) or not main.player.look.has_method("gaze"): return
	if state == BUILD or state == ROUND and t > float(spec.rattle):
		main.player.look.gaze(home + lens())
	elif _lit > 0.12 and _lit < 2.1:
		main.player.look.gaze(home + _v(spec.door) - Vector2(-14, 94))

## 第一次进罐，另一孔里的小影子戴着帽子缩成同样的罐。真变身了就立即改映实况。
func _wick(side: int) -> int:
	if state == GONE: return 4
	if state == POP: return 3 if st < 0.25 else 1 if st < 0.55 else 4
	var mine := _side(main.player.feet().x - home.x) == side
	if _paired: return 3 if state == HOLD and fmod(st, 0.42) < 0.22 else 2
	if _corked() and mine: return 2
	for j: Dictionary in jars:
		if j.at == "in":
			if side != j.side: return 2 if _lit >= 0.32 else 1
			var phase := fmod(_lit, 2.2)
			if phase < 0.4: return 0
			if phase < 0.97: return 5
			if phase < 1.43: return 6 + int((phase - 0.97) / 0.16)
			if phase < 2.0: return 9
			return 0
		if j.at in ["push", "tip"] and side != j.side: return 1
	return 1 if blowing() and _bump(t) > 0.5 else 0

func _draw_fire() -> void:
	var at := _v(spec.door) - Vector2(24, 196)
	_back.draw_texture_rect_region(FIRE, Rect2(at, Vector2(80, 160)), Rect2(0, 0, 80, 160))
	for side in [-1, 1]:
		var k := _wick(side)
		var cell := Rect2((k % 5) * 16, 184 if k >= 5 else 166, 16, 18)
		_back.draw_texture_rect_region(FIRE, Rect2(at + Vector2(30 + side * 10, 96), cell.size), cell)
	if 0.0 < _lit and _lit < 0.4:
		var y := roundi(153.0 - 34.0 * smoothstep(0.0, 0.35, _lit))
		_back.draw_rect(Rect2(at + Vector2(23, y), Vector2(2, 5)), Color("e4732c"))
		_back.draw_rect(Rect2(at + Vector2(23, y), Vector2(2, 2)), Color("ffe199"))
	if state == HOLD:
		# 先过弯，再爬过五道箍。最后一声叩响前烧到顶。
		var head := int(139.0 * st / float(spec.hold))
		for n in range(mini(head, 111)):
			var q := Vector2(59 + n, 109) if n < 11 else Vector2(70, 120 - n)
			var hot := (head - n) % 25
			_back.draw_rect(Rect2(at + q, Vector2(1, 2) if n < 11 else Vector2(2, 1)), Color("ffe199" if hot < 4 else "e4732c" if hot < 10 else "a24522"))
	if state != ROUND: return
	# 罐唇沾到炉火的亮边。烟停、能推时闪两下，贴近后的火色接到龛里。
	var u := t - float(spec.home[1])
	if u < 0 or u > 2.0: return
	for j: Dictionary in jars:
		if j.at != "out": continue
		var at_rim := Vector2(j.x, j.y - j.t.pic.high).round()
		var phase := fmod(u, 1.0)
		if phase > 0.55: continue
		var rim := at_rim + Vector2(j.side * (4 - floorf(phase * 16.0)), 0)
		_back.draw_rect(Rect2(rim, Vector2(2, 1)), Color("ffda88"))
		if phase > 0.16 and phase < 0.32:
			_back.draw_rect(Rect2(rim + Vector2(0, -1), Vector2(1, 3)), Color("ffebad"))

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
		if q.has("seam") and jiao.push > 0.0:                    # 扇一下：缩回自己那条缝里，散得也快
			q.p = (q.p as Vector2).move_toward(q.seam, 55.0 * dt)
			q.v = Vector2(q.v) * 0.9
			q.age += 1.5 * dt
		q.v.y -= float(q.up) * dt
		if not q.has("big"): q.v.x += 7.0 * dt
		if q.has("wind"): q.v.x += float(q.wind) * dt      # 越早冒的越往顺风那边歪
		q.p += q.v * dt
		if q.has("low"): q.p.y = minf(q.p.y, float(q.low))      # 贴着地滚，不钻进地里
		if q.has("hug"):                                         # 贴着坡脊铺开，慢慢浮起来一点
			q.hug += float(q.rise) * dt
			q.p.y = _ridge(q.p.x) - float(q.hug)
	_puffs = _puffs.filter(func(q: Dictionary) -> bool: return q.age < q.life)
	var blow: bool = state == ROUND and t < float(spec.puff)
	var door: float = 0.0 if state in [HOLD, POP, GONE] else 3.0 if state == BUILD else (120.0 if _strong else 85.0) * (1.0 - smoothstep(float(spec.puff) - 0.6, float(spec.puff), t)) + 5.0 if blow else 5.0
	if _kiln != null:                                    # 大团的一团顶好几团
		door = 0.0 if state in [HOLD, POP, GONE] else 1.5 if state == BUILD else 2.0
		if blow: door += (30.0 if _strong else 21.0) * (1.0 - smoothstep(float(spec.puff) - 0.6, float(spec.puff), t))
		_flow("arch", 4.0 if blow else 0.0, true, dt)      # 大烟囱脚下那个黑拱门也冒一点，不然它比真冒烟的门洞还显眼
	_flow("jet", 90.0 if _gush() else 0.0, true, dt)      # 从罐子边上一股一股往外滋
	_flow("door", door, blow, dt)
	_flow("shaft", door, blow, dt)
	if wall != null and not state in [POP, GONE]: _flow("crack", 1.6, false, dt)      # 砖缝里往外渗
	_flow("seam", jiao.seep() if not state in [POP, GONE] else 0.0, false, dt)      # 窑口拱门倒冒的
	_flow("top", 0.0 if state != POP else (16.0 if _kiln != null else 40.0) * (1.0 - smoothstep(1.2, 2.4, st)), true, dt)
	if state == POP and st > float(spec.pop.fall) and st < float(spec.pop.thud):      # 越掉越快：按走过的路出，每 6 像素一团，只在 gaps 那两处断开
		var to: Vector2 = lens()
		if _drag == Vector2.INF: _drag = to
		while _drag.distance_to(to) >= 6.0:
			_drag = _drag.move_toward(to, 6.0)
			_run += 6.0
			if not (spec.pop.gaps as Array).any(func(g: Array) -> bool: return _run > float(g[0]) and _run < float(g[1])): _puff("trail", false)
	_flow("dust", (6.0 if _kiln != null else 9.0) * (1.0 - smoothstep(float(spec.pop.thud) + 0.5, float(spec.pop.sec), st)) if state == POP and st > float(spec.pop.thud) else 0.0, false, dt)

func _flow(from: String, many: float, hard: bool, dt: float) -> void:
	var at: Vector2 = _v(spec.sit) if from in ["top", "trail", "dust"] else wall.crack(0) if from == "crack" else jiao.seam(0) if from == "seam" else _v(spec.door) if from == "jet" else _v(spec[from])
	if many <= 0.0 or absf(area.origin.x + 240.0 - home.x - at.x) > FAR or absf(area.origin.y + 135.0 - home.y - at.y) > 330.0:
		_owe[from] = 0.0
		return
	_owe[from] = float(_owe.get(from, 0.0)) + many * dt
	while _owe[from] >= 1.0:
		_owe[from] -= 1.0
		_puff(from, hard)

func _puff(from: String, hard: bool) -> void:
	if _kiln != null and from in ["door", "shaft", "arch", "top", "trail", "dust"]:
		_big(from, hard)
		return
	var r := func(a: float, b: float) -> float: return _rng.randf_range(a, b)
	var q := {"age": 0.0, "row": 1 if (hard or from == "trail") and _rng.randf() < 0.6 else 0, "front": _rng.randf() < 0.45, "n": _rng.randi() % 8}
	match from:
		"top":                                               # 又粗又直的一根
			q["p"] = _v(spec.sit) + Vector2(r.call(-9.0, 9.0), 2.0)
			q["v"] = Vector2(r.call(-14.0, 14.0), r.call(-330.0, -170.0))
			q["drag"] = 1.5
			q["up"] = 26.0
			q["life"] = r.call(1.6, 2.6)
			q["front"] = false
		"trail":                                             # 掉下来一路拖着的
			q["p"] = _drag + Vector2(r.call(-8.0, 8.0), r.call(-14.0, 2.0))
			q["v"] = Vector2(r.call(-6.0, 6.0), r.call(-10.0, 16.0))
			q["drag"] = 0.8
			q["up"] = 8.0
			q["life"] = r.call(0.9, 2.2)
			q["far"] = true
		"dust":                                              # 坡后头扬起来的土：hard 是砸下去那一下，往两边炸开
			q["p"] = _v(spec.pop.dust) + Vector2(r.call(-16.0, 16.0), r.call(-2.0, 14.0))
			q["v"] = Vector2(r.call(-110.0, 110.0), r.call(-190.0, -30.0)) if hard else Vector2(r.call(-14.0, 14.0), r.call(-34.0, -12.0))
			q["drag"] = 1.9
			q["up"] = 6.0
			q["life"] = r.call(1.3, 2.4)
			q["far"] = true
			q["soil"] = true
		"jet":                                               # 罐子两边、上头的缝里滋出来，冲一下就散
			var in_: Array = jars.filter(func(j: Dictionary) -> bool: return j.at == "in")
			if in_.is_empty(): return
			var way: float = -1.0 if _rng.randf() < 0.5 else 1.0
			var over: bool = _rng.randf() < 0.35
			q["p"] = Vector2(in_[0].x + way * (r.call(0.0, 6.0) if over else in_[0].w / 2.0 - 1.0), in_[0].y - (float(in_[0].t.pic.high) if over else r.call(5.0, float(in_[0].t.pic.high) - 3.0)))
			q["v"] = Vector2(way * r.call(20.0, 60.0), r.call(-90.0, -40.0)) if over else Vector2(way * r.call(70.0, 170.0), r.call(-34.0, 4.0))
			q["drag"] = 4.0
			q["up"] = 14.0
			q["life"] = r.call(0.25, 0.6)
			q["row"] = 1
			q["start"] = 0                                     # 从一小点挤出来，不是一上来就一大团
		"seam":                                              # 从砖缝里挤出来，往他脸上飘
			q["p"] = jiao.seam(_rng.randi() % 4)
			q["v"] = Vector2(r.call(-17.0, -3.0), r.call(-13.0, -4.0))
			q["drag"] = 0.5
			q["up"] = 5.0
			q["life"] = r.call(1.2, 2.0)
			q["front"] = false
			q["ramp"] = 1
			q["seam"] = q.p                                  # 从哪条缝出来的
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

## 一大团窑烟。三成多走得慢，守在口上，不然门洞前头会空出来
func _big(from: String, hard: bool) -> void:
	var r := func(a: float, b: float) -> float: return _rng.randf_range(a, b)
	var way: float = -1.0 if _rng.randf() < 0.5 else 1.0
	var flat: bool = _rng.randf() < 0.5
	var at: Vector2 = _v(spec.sit) if from == "top" else _drag if from == "trail" else _v(spec.pop.dust) if from == "dust" else _v(spec[from])
	var q := {"age": 0.0, "big": true, "row": int(flat), "front": _rng.randf() < 0.45, "drag": 1.7, "up": 17.0, "life": r.call(0.9, 1.5), "foot": at.y}
	match from:
		"top":                                               # 又粗又直的一根
			q["p"] = at + Vector2(r.call(-7.0, 7.0), 2.0)
			q["v"] = Vector2(r.call(-14.0, 14.0), r.call(-360.0, -190.0))
			q["row"] = 0
			q["front"] = false
			q["foot"] = INF
		"arch":
			q["p"] = at + Vector2(r.call(-4.0, 4.0), r.call(-8.0, 8.0))
			q["v"] = Vector2(way * r.call(4.0, 20.0), r.call(-20.0, -8.0))
			q["front"] = true
			q["foot"] = at.y + 14.0
		"trail":                                             # 飞碟掉下来拖的：刚离开它的小而密，越早冒的散得越开、越大越稀，顺着风歪过去
			q["p"] = at + Vector2(r.call(-2.5, 2.5), r.call(-7.0, -4.0))
			q["v"] = Vector2(r.call(-20.0, 20.0), r.call(-9.0, 7.0))
			q["row"] = int(_rng.randf() < 0.2)                 # 扁的那排少用，叠起来像一摞饼
			q["drag"] = 0.5
			q["wind"] = 26.0
			q["up"] = 3.0
			q["life"] = r.call(0.8, 2.3)
			q["far"] = true
			q["first"] = 0
			q["dim"] = Vector3(0.84, 0.70, 0.62)
		"dust":                                              # 落地扬起来的土：贴着坡脊往两边铺，不堆在一处
			q["p"] = at + Vector2(r.call(-10.0, 10.0), 0.0)
			q["v"] = Vector2(way * (r.call(20.0, 230.0) if hard else r.call(4.0, 30.0)), 0.0)
			q["up"] = 0.0
			q["row"] = 1
			q["hug"] = r.call(-4.0, 9.0)
			q["rise"] = r.call(4.0, 14.0)
			q["life"] = r.call(1.2, 2.1)
			q["far"] = true
			q["first"] = 2
			q["dim"] = Vector3(0.98, 0.88, 0.76)
		_:
			q["p"] = at + Vector2(r.call(-4.0, 4.0), r.call(-20.0, -8.0))
			q["low"] = at.y - 6.0
			q["v"] = Vector2(way * (r.call(4.0, 45.0) if _rng.randf() < 0.35 else r.call(50.0, 215.0)), r.call(-14.0, 4.0) if flat else r.call(-62.0, -16.0)) if hard else Vector2(way * r.call(2.0, 16.0), r.call(-24.0, -8.0))
	_puffs.append(q)

## 坡脊在 x 这儿多高：和路人走的是同一条折线
func _ridge(x: float) -> float:
	var l: Array = spec.folk.line
	for i: int in l.size() - 1:
		if x <= float(l[i + 1][0]): return lerpf(float(l[i][1]), float(l[i + 1][1]), clampf(inverse_lerp(float(l[i][0]), float(l[i + 1][0]), x), 0.0, 1.0))
	return float(l[-1][1])

## 把 puff.png 照 TONES 染成五份，上下接着
func _dye() -> Texture2D:
	var from: Image = (load(PUFF) as Texture2D).get_image()
	if from.is_compressed(): from.decompress()
	from.convert(Image.FORMAT_RGBA8)
	var size: Vector2i = from.get_size()
	var out := Image.create_empty(size.x, size.y * TONES.size(), false, Image.FORMAT_RGBA8)
	for y: int in size.y:
		var cut: Array[float] = [0.68, 0.81]
		if y >= 40: cut = [0.86, 0.95]                      # 两行深浅不一样
		for x: int in size.x:
			var c: Color = from.get_pixel(x, y)
			if c.a <= 0.0: continue
			var k: int = 0 if c.g < cut[0] else 1 if c.g < cut[1] else 2
			for i: int in TONES.size():
				var to := Color(str(TONES[i][k]))
				to.a = c.a
				out.set_pixel(x, y + i * size.y, to)
	return ImageTexture.create_from_image(out)

## 天色只管明暗，蓝的那点压掉。离门洞越远、越老：越透、越碎。亮的那面朝着画着的太阳
func _draw_smoke(on_: Node2D) -> void:
	if on_ == _back: _draw_fire()
	var air: Node = main.air
	var ready_: bool = is_instance_valid(air) and air.on and air.now.has("亮")
	var tone: Vector3 = (air.now["亮"] as Vector3).lerp(air.now["暗"], float(air.now["底"]) * 0.8) if ready_ else Vector3.ONE
	tone.z = minf(tone.z, tone.x * 0.92)
	var sun_x := -INF
	if ready_ and is_instance_valid(air.sun): sun_x = area.origin.x - home.x + air.sun.sun_on_screen(area.origin).x
	if _kiln != null: _draw_big(on_, (air.now["亮"] as Vector3) if ready_ else Vector3.ONE)
	for q: Dictionary in _puffs:
		if q.has("big"): continue
		if (_far if q.has("far") else _front if q.front else _back) != on_: continue
		var a: float = q.age / q.life
		var off: float = 0.0
		if not q.has("far") and absf(q.p.y - float(spec.door[1])) < 90.0: off = clampf((absf(q.p.x - float(spec.door[0])) - 30.0) / 150.0, 0.0, 1.0)
		var old: float = clampf(maxf(a, off), 0.0, 1.0)
		var row: int = q.row
		var k: int = clampi((int(q.start) if q.has("start") else 3 if row == 1 else 1) + int(old * 6.0), 0, 7)
		var up: float = 0.36 if q.has("far") else (float(spec.shaft[1] if absf(q.p.x - float(spec.shaft[0])) < 200.0 else spec.door[1]) - q.p.y) / 74.0
		if (q.p.x - float(spec.door[0])) * (sun_x - q.p.x) > 0.0: up += 0.18      # 朝太阳的那半边亮一排
		var shade: int = 4 if q.has("soil") else int(q.ramp) + int(old * 1.9) if q.has("ramp") else clampi(int((up - 0.12) * 3.4 + 0.12 * int(q.n)), 0, 3)
		var c: Vector3 = tone * (0.93 + 0.01 * int(q.n))
		var to := Rect2((q.p as Vector2).floor() - Vector2(20, 20), Vector2(40, 40))
		if sun_x > q.p.x: to.size.x = -40.0                  # 负的宽 = 左右翻过来，位置不动
		on_.draw_texture_rect_region(_tex, to, Rect2(k * 40, row * 40 + shade * 80, 40, 40), Color(c.x, c.y, c.z, 0.92 * (1.0 - floorf(old * 5.0) / 5.0 * 0.85)))

## 大团的：高的先画，低的盖在前头。图里带着透明和光（左上），不翻、不另外乘透明。离地越近乘得越暗，分五档
func _draw_big(on_: Node2D, lit: Vector3) -> void:
	var mine: Array[Dictionary] = _puffs.filter(func(q: Dictionary) -> bool: return q.has("big") and (_far if q.has("far") else _front if q.front else _back) == on_)
	mine.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.p.y < b.p.y)
	for q: Dictionary in mine:
		var k: int = int(q.age / 0.1) if q.age < 0.4 else mini(4 + int((q.age - 0.4) / (q.life - 0.4) * 4.0), 7)
		if q.has("first"): k = mini(int(q.first) + int(q.age / q.life * (8 - int(q.first))), 7)      # 从半当中的格起，平分着放完
		var g: float = floorf(clampf((q.foot - q.p.y) / 38.0, 0.0, 1.0) * 5.0) / 5.0
		var c: Vector3 = lit * Vector3(0.62, 0.46, 0.42).lerp(Vector3.ONE * 1.04, g)
		if q.has("dim"): c = lit * (q.dim as Vector3)
		if q.foot == float(spec.shaft[1]): c *= 0.7           # 老土洞里晒不到
		on_.draw_texture_rect_region(_kiln, Rect2((q.p as Vector2).floor() - Vector2(32, 26), Vector2(64, 48)), Rect2(k * 64, int(q.row) * 48, 64, 48), Color(c.x, c.y, c.z))
