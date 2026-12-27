extends Node2D
## 她脚底下的地：松沙踩上去陷一格、留一小串脚印，几秒里自己平掉；踩实的土街只在起步、急停、落地的时候扬一点；石板只在重重落地时崩起两三粒沙子。
## 凉沟的湿土不扬灰：落地压出一小片深色，慢慢回来；长着苔的地方踩倒一下再立起来。
## 站着、慢慢走，屏上几乎不动。只管她一个人，不碰能不能走、站多高。
## 哪条路是什么料子 → data/underfoot.json（tools/underfoot.py 写）。触手尖落在哪 → look_hero.gd 的 touched。草、瓦、木板不归这里（touch.gd、hang.gd）。
## area.gd 建，挂在区域底下，坐标是世界坐标。预览 → ../云/tools/sand_town/踩上去会动/看脚下.py，算法照抄这里。

const DATA := "res://planets/data/underfoot.json"
const GROUND := preload("res://planets/scripts/ground.gd")
const HANG := preload("res://planets/scripts/hang.gd")
const STEPS := preload("res://planets/scripts/footstep.gd")
const WATER := preload("res://planets/scripts/wet.gd")
const SHADE := Color(0.25, 0.10, 0.09)     # 坑里的暗。只往原来的地上叠，不另外上色：走进阴影里不会亮出一排点
const HAZE := Color(0.96, 0.86, 0.72)      # 扬起来的往这个颜色靠
const LIT := Color(1.0, 0.95, 0.80)        # 坑沿上朝着太阳的那一两格
const WET := Color(0.13, 0.08, 0.03)       # 湿土压实了的深色
const HALF := 2                      # 一个脚印半宽
const LIFE := [1.5, 3.0, 3.7, 4.4]   # 秒：新的 → 浅一点 → 亮边没了 → 暗边也没了，剩一道浅痕 → 没了
# 一个坑七列三行，从背着太阳那头数到靠太阳那头。暗：坑壁的影子；低：太阳低的时候再暗多少；亮：对面的壁和靠前的沿；顶：太阳正在头顶、或者照不到太阳
const PIT_DARK := [[0.0, 0.14, 0.42, 0.70, 0.78, 0.72, 0.34], [0.0, 0.0, 0.16, 0.46, 0.62, 0.50, 0.0], [0.0, 0.0, 0.0, 0.0, 0.12, 0.0, 0.0]]
const PIT_LOW := [[0.0, 0.26, 0.24, 0.06, 0.0, 0.0, 0.0], [0.0, 0.0, 0.22, 0.14, 0.04, 0.0, 0.0], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]]
const PIT_LIT := [[0.60, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], [0.40, 0.90, 0.0, 0.0, 0.0, 0.0, 0.0], [0.0, 0.45, 0.85, 0.60, 0.0, 0.0, 0.0]]
const PIT_TOP := [[0.20, 0.50, 0.68, 0.72, 0.68, 0.50, 0.20], [0.0, 0.18, 0.44, 0.52, 0.44, 0.18, 0.0], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]]
const DRY := 2.6                     # 湿土上压深的那一片几秒回来
const MOSS := Color(0.62, 0.70, 0.30)      # 苔尖往这个颜色靠
const UP := [0.35, 0.5, 0.95, 1.3]   # 苔：趴着 → 往回弹过头一格 → 立着 → 缩回去
const APART := 11                    # 两个脚印最近隔多远。六条触手轮着落，个个都印就连成一道沟了
const PRINTS := 28                   # 最多几个，多了旧的先没
const GRAINS := 40
const G := 420.0

var area: Node2D
var main: Node
var player: Node2D
var kinds: Dictionary = {}
var floors: Dictionary = {}          # 上头没管的路（屋顶、长凳、二楼）踩上去是哪种声音
var decks: Dictionary = {}           # 会沉的台子里不是木头的：草棚布棚是沙沙的，树根托着的是湿土
var steps: Node                      # 脚步声
var water: Node2D                    # 她和水，见 wet.gd
var _rungs := []                     # 爬梯子的两条触手各搭在多高
var prints: Array[Dictionary] = []   # {x, ys: 每一列地面在哪, t: 多久了, more: 这一个多留几成, sun: 太阳在它哪边 1 右 -1 左 0 正上头, lit: 晒得着几成}
var grains: Array = []               # [x, y, vx, vy, 还剩几秒, 一共几秒, 多大, 颜色, 落到哪一行就没, 落得多快]
var damp: Array[Dictionary] = []     # 湿土压深的：{x, half, ys, t}
var moss: Array[Dictionary] = []     # 踩倒的苔：{x, y, side, tall, t, more, c}
var stats := {"us": 0}
var _front := Node2D.new()           # 盖住触手尖的那一格沙
var _look: Node2D
var _tips := false
var _vx := 0.0
var _vy := 0.0
var _air := false
var _deep := 0.0                     # 落地以后多陷一格，还剩几秒
var _still := 0.0
var _sunk := 0
var _turn := 0
var _was_x := 0.0

func build(a: Node2D) -> void:
	area = a
	main = a.main
	player = main.player
	var book: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	kinds = book.paths
	floors = book.floors
	decks = book.decks
	steps = STEPS.new()
	add_child(steps)
	name = "脚下的地"
	if FileAccess.file_exists(WATER.DATA):      # 身上的水、水面的圈、水窖和水道的倒影
		water = WATER.new()
		add_child(water)
		water.build(a, self)
	process_physics_priority = 11        # 排在 touch.gd 后面，那时 look.position 已经写好
	z_index = area.chen_z - int(area.town.Z.player) + int(area.town.Z.out_prop)
	set_meta("speed", Vector2.ONE)       # air.gd 看见这个就给地面那份光
	_front.z_as_relative = false
	_front.z_index = area.chen_z + 2
	_front.draw.connect(_draw_front)
	add_child(_front)

## 她脚下是什么料子；没管的是 ""
func kind() -> String:
	if player.on_path < 0 or player.on_path >= area.floor_paths.size(): return ""
	return str(kinds.get(str(area.floor_paths[player.on_path].get("uid", "")), ""))

## 踩在哪块会沉的东西上：[它, 它归哪个 hang.gd 管]，没有是空的
func _deck() -> Array:
	var all: Array = area.hangs.duplicate()
	if area.gou and is_instance_valid(area.gou.hang): all.append(area.gou.hang)
	var f: Vector2 = player.feet()
	for h: Node2D in all:
		if not h.busy: continue
		for t in h.things:
			if t.here and (t is HANG.Deck or t is HANG.Bridge or t is HANG.Shed or t is HANG.Bough) and t.carries(f - h.where): return [t, h]
	return []

## 踩上去是哪种声音：沙 土 石 湿 木。瓦、菜筐、草料这些自己会响的是 ""
func stuff() -> String:
	var on := _deck()
	if not on.is_empty(): return str(decks.get(str(on[0].d.get("name", "")), "木"))
	var k := kind()
	if k != "" or player.on_path < 0 or player.on_path >= area.floor_paths.size(): return k
	return str(floors.get(str(area.floor_paths[player.on_path].get("uid", "")), ""))

## 触手搭上横档：木梯是木头，绳梯、藤是沙沙的。坐吊篮的不算
func _rung() -> void:
	var l: Dictionary = player.ladder
	if l.is_empty() or l.get("kind", "") == "lift": return
	var soft: bool = str(l.get("a", "")).begins_with("绳") or str(l.get("a", "")).begins_with("缝口")
	var all: Array = area.hangs.duplicate()
	if area.gou and is_instance_valid(area.gou.hang): all.append(area.gou.hang)
	for h: Node2D in all: if h.busy and h.me.climb is HANG.RopeLadder: soft = true
	steps.climb("沙" if soft else "木", player.position.y)

func _physics_process(dt: float) -> void:
	var t0 := Time.get_ticks_usec()
	if _look != player.look:
		_look = player.look
		_tips = _look.has_signal("touched")
		if _tips and not _look.touched.is_connected(_tip): _look.touched.connect(_tip)
	var busy := not prints.is_empty() or not grains.is_empty() or _sunk > 0 or not damp.is_empty() or not moss.is_empty()
	for p in prints: p.t += dt
	prints = prints.filter(func(p: Dictionary) -> bool: return p.t < LIFE[3] * p.more)
	for p in damp: p.t += dt
	damp = damp.filter(func(p: Dictionary) -> bool: return p.t < DRY)
	for p in moss: p.t += dt
	moss = moss.filter(func(p: Dictionary) -> bool: return p.t < UP[3] * p.more)
	_step_grains(dt)
	if player.state == "climb" and not player.carried and _look.get("b") != null and _look.b.mode == "climb":
		var now := [_look.b.legs[3].anchor, _look.b.legs[5].anchor]      # 爬的时候就这两条轮流搭横档，见 hero_body.gd 的 _hook()
		if now != _rungs and _rungs != [] and now != [INF, INF]: _rung()
		_rungs = now
	else: _rungs = []
	var free: bool = not player.carried and player.state != "climb" and absf(player.position.x - _was_x) < 24.0
	var ground: bool = free and player.state == "ground"
	var k := kind() if ground else ""
	var vx: float = player.velocity.x
	if k != "":
		var f: Vector2 = player.feet()
		if _air and _vy > 90.0: _land(f, k, _vy)
		elif not _air and absf(_vx) < 12.0 and absf(vx) >= 12.0: _puff(f.x - signf(vx) * 7.0, k, 3, -signf(vx), 26.0)
		elif not _air and absf(_vx) > 120.0 and absf(vx) < absf(_vx) - 6.0:
			_turn += 1
			if _turn % 3 == 0: _puff(f.x + signf(_vx) * 11.0, k, 1, signf(_vx), 34.0)
	_still = _still + dt if absf(vx) < 4.0 else 0.0
	_deep = maxf(_deep - dt, 0.0)
	_sunk = 0
	if k == "沙": _sunk = 2 if _deep > 0.0 or _still > 1.4 else 1
	if _sunk > 0: _look.position.y += _sunk
	_was_x = player.position.x
	_vx = vx
	_vy = player.velocity.y
	_air = player.state == "air" or not ground and free
	if busy or _sunk > 0 or not prints.is_empty() or not grains.is_empty() or not damp.is_empty() or not moss.is_empty():
		queue_redraw()
		_front.queue_redraw()
	stats.us = Time.get_ticks_usec() - t0

## x 这一列画出来的地面最上头那一行；没有路返回 INF
func _top(x: int) -> float:
	var q := GROUND._step(area, x, player.feet().y, player.on_path, 9.0)
	return INF if q.y < 0.0 else roundf(q.x) + GROUND.bump(area, int(q.y), x)

func _soil(x: int) -> Color:
	var c := GROUND.tint(area, player.on_path, x)
	return c if c.a > 0.0 else Color(0.80, 0.62, 0.46)

# ---------------------------------------------------------------- 脚印
func _tip(at: Vector2, what: String, power: float) -> void:
	if not is_inside_tree() or player.state != "ground" or player.carried: return
	var k := kind()
	if what == "land": steps.land(stuff(), player.position.x, power)
	elif what == "step": steps.step(stuff(), player.position.x, absf(player.velocity.x))
	if k == "":                          # 会沉的台子上长着的苔：踩倒，跟着台子一起沉
		var on := _deck()
		if not on.is_empty() and str(decks.get(str(on[0].d.get("name", "")), "")) == "湿": _bend(roundi(at.x), 4 if what == "land" else 1, on)
	if k == "湿": _bend(roundi(at.x), 1)
	if k != "沙": return
	_print(roundi(at.x))
	if what == "step" and power > 0.75 and randf() < 0.35: _puff(at.x, "沙", 1, -float(player.facing), 20.0)

func _print(x: int) -> void:
	for p in prints:
		var d := absi(p.x - x)
		if d <= HALF + 1: p.t = minf(p.t, 0.2)      # 踩在老脚印上：那个重新变深，不叠一个
		if d < APART: return
	var ys := PackedFloat32Array()
	for i in range(-HALF - 1, HALF + 2): ys.append(_top(x + i))
	if ys.has(INF): return
	var sun := _sun(Vector2(x, ys[HALF + 1]))
	prints.append({"x": x, "ys": ys, "t": 0.0, "more": 0.8 + 0.4 * absf(sin(x * 12.9898)), "sun": int(sun.x), "lit": sun.y * smoothstep(0.35, 0.65, _soil(x).get_luminance())})      # 暗的石头、碎瓦上不亮边
	if prints.size() > PRINTS: prints.pop_front()

## 画着的太阳在 p 的哪边（1 右 -1 左 0 差不多正上头），p 晒得着几成。太阳一天里只上下走，左右是跟着镜头定的
func _sun(p: Vector2) -> Vector2:
	var air: Node = main.air
	if not is_instance_valid(air) or not air.on or not is_instance_valid(air.sun): return Vector2(1.0, 0.5)
	var sun: Node = air.sun
	var cam: Vector2 = sun._cam()
	var dx: float = cam.x + sun.sun_on_screen(cam).x - (p.x - sun.home.x)
	return Vector2(0.0 if absf(dx) < 10.0 else signf(dx), 1.0 - clampf(sun.shade_at(p - sun.home - Vector2(0, 2)), 0.0, 1.0))

## 太阳多低：晌午 0，傍晚 1。越低坑里的影子越长
func _low() -> float:
	var air: Node = main.air
	return clampf(float(air.sun.now.get("日低", 0.0)), 0.0, 1.0) if is_instance_valid(air) and air.on and is_instance_valid(air.sun) else 0.0

# ---------------------------------------------------------------- 湿土和苔
## 落地压出一小片深色。压在还没干的那片上：那片重新变深，不叠一片
func _press(x: int, v: float) -> void:
	_bend(x, 4)
	for p in damp:
		if absi(p.x - x) <= 5:
			p.t = 0.0
			return
	var half := clampi(roundi(v / 45.0), 4, 7)
	var ys := PackedFloat32Array()
	for i in range(-half, half + 1): ys.append(_top(x + i))      # 悬在外头的那几列是 INF，不画
	damp.append({"x": x, "half": half, "ys": ys, "t": 0.0})
	if damp.size() > 6: damp.pop_front()

## 它长在会沉的台子上：台子这会儿沉了几格
func _down(p: Dictionary) -> float:
	return 0.0 if p.on.is_empty() or not is_instance_valid(p.on[1]) else roundf(p.on[0].sag(p.x - p.on[1].where.x))

## x 两边 n 撮苔往外趴倒。on = 长在会沉的台子上（_deck）。那一列的地不是绿的就没有苔
func _bend(x: int, n: int, on := []) -> void:
	for i in range(-n, n + 1):
		if i == 0: continue
		var at := x + roundi(i * 2.2 + sin((x + i) * 3.7) * 1.2)              # 疏密不匀
		var c := GROUND.tint(area, player.on_path, at)
		if c.a == 0.0 or c.g < c.r * 0.97: continue
		var old := moss.filter(func(p: Dictionary) -> bool: return absi(p.x - at) < 2)
		if not old.is_empty():
			if old[0].t > UP[0]: old[0].t = 0.0
			continue
		var y := _top(at)
		if y == INF or moss.size() >= PRINTS: continue
		moss.append({"x": at, "y": y, "side": signi(i), "tall": 1 + int(absf(sin(at * 2.31)) * 2.6), "t": 0.0, "more": 0.8 + 0.5 * absf(sin(at * 7.13)), "c": c.lerp(MOSS, 0.35 + 0.35 * absf(sin(at * 4.9))), "on": on})

# ---------------------------------------------------------------- 扬起来的
func _land(f: Vector2, k: String, v: float) -> void:
	if k == "沙": _deep = 0.28
	if k == "湿":
		_press(roundi(f.x), v)
		return
	if k == "石" and v < 200.0: return
	_puff(f.x, k, roundi(clampf(v / 60.0, 2.0, 7.0) * (0.45 if k == "石" else 1.0)), 0.0, 24.0 + v * 0.08)

func _puff(x: float, k: String, n: int, dir: float, speed: float) -> void:
	if k == "湿" or k == "石" and dir != 0.0 or _busy_dust(x): return
	var c := _soil(roundi(x))
	for i in n:
		if grains.size() >= GRAINS: return
		var side := dir if dir != 0.0 else (1.0 if i % 2 == 0 else -1.0)
		var px := x + side * randf_range(0.0, 7.0 if dir == 0.0 else 3.0)
		var y := _top(roundi(px))
		if y == INF: continue
		_toss(px, y, side * speed * randf_range(0.3, 1.0), -randf_range(26.0, 62.0) * (1.25 if k == "石" else 1.0), 1.0 if k == "石" or i % 3 > 0 else 2.0, c)

## up：从地面往上几格起。float_：1 = 沙粒，直落；小的飘得久，是浮土
func _toss(x: float, y: float, vx: float, vy: float, size: float, c: Color, up := 1.0, float_ := 1.0) -> void:
	var life := randf_range(0.28, 0.55) / sqrt(float_)
	grains.append([x, y - up, vx, vy, life, life, size, c.lerp(HAZE, randf_range(0.15, 0.45)), y, float_])

## 门磕上、推开，门槛那儿带起来 n 粒（door.gd 叫的）。看门口那块地，不看她踩着哪儿：石板、湿土、木地板上不扬
func sill(hole: Rect2, n: int, speed: float) -> void:
	var mid := hole.get_center().x
	if not Rect2(main.cam_pos, main.VIEW).grow(16.0).has_point(Vector2(mid, hole.end.y)): return
	for i in n:
		if grains.size() >= GRAINS: return
		var side := 1.0 if i % 2 == 0 else -1.0
		var x := mid + side * hole.size.x * randf_range(0.15, 0.55)
		var q := GROUND._step(area, roundi(x), hole.end.y, -1, 9.0)
		if q.y < 0.0 or not str(kinds.get(str(area.floor_paths[int(q.y)].get("uid", "")), "")) in ["土", "沙"]: continue
		var c := GROUND.tint(area, int(q.y), roundi(x))
		if c.a == 0.0: c = Color(0.80, 0.62, 0.46)
		var y := roundf(q.x) + GROUND.bump(area, int(q.y), roundi(x))
		_toss(x, y, side * speed * randf_range(0.3, 1.0), -speed * randf_range(0.6, 1.4), 1.0 if i % 3 > 0 else 2.0, c.lerp(HAZE, 0.35), maxf(y - hole.end.y, 0.0) + 1.0, 0.3)      # 从门槛那一行起；亮一点，后头是暗的门板

## 那一段 touch.gd 自己在扬土（窑坡的松瓦坡、凉沟底）：不扬两份
func _busy_dust(x: float) -> bool:
	for t in area.touches:
		if not t.spec.get("dust", true): continue
		var r := Rect2(t.spec.rect[0] + t.position.x, t.spec.rect[1] + t.position.y, t.spec.rect[2], t.spec.rect[3])
		if r.has_point(Vector2(x, player.feet().y - 4.0)): return true
	return false

func _step_grains(dt: float) -> void:
	for g in grains:
		g[4] -= dt
		g[3] += G * g[9] * dt
		g[2] -= g[2] * 2.5 * dt
		g[0] += g[2] * dt
		g[1] += g[3] * dt
		if g[1] > g[8]: g[4] = 0.0
	grains = grains.filter(func(g: Array) -> bool: return g[4] > 0.0)

# ---------------------------------------------------------------- 画
func _draw() -> void:
	var low := _low() if not prints.is_empty() else 0.0
	for p in prints: _pit(p, low)
	for p in damp:
		var u: float = p.t / DRY
		var wide: float = p.half * (1.0 - smoothstep(0.3, 1.0, u)) + 0.5
		var k := 0.78 - 0.40 * u
		for i in range(-p.half, p.half + 1):
			var y: float = p.ys[i + p.half]
			var inn := wide - absf(i) - absf(sin((p.x + i) * 5.7)) * 1.4          # 边上参差的，不收成一条齐边
			if y == INF or inn < 0.0: continue
			draw_rect(Rect2(p.x + i, y, 1, 1), Color(WET, k * (0.55 if inn < 1.0 else 1.0)))
			if inn > 2.2: draw_rect(Rect2(p.x + i, y + 1.0, 1, 1), Color(WET, k * 0.8))
			if inn > 4.0: draw_rect(Rect2(p.x + i, y + 2.0, 1, 1), Color(WET, k * 0.5))
	for p in moss:
		var age: float = p.t / p.more
		var n: int = p.tall
		var y: float = p.y + _down(p)
		if age < UP[0]: draw_rect(Rect2(p.x if p.side > 0 else p.x - n + 1, y - 1.0, n, 1), p.c.darkened(0.15))
		elif age < UP[2]:
			draw_rect(Rect2(p.x, y - maxi(n - 1, 1), 1, maxi(n - 1, 1)), p.c.darkened(0.12))
			if n > 1: draw_rect(Rect2(p.x - (p.side if age < UP[1] else 0), y - n, 1, 1), p.c)
		else: draw_rect(Rect2(p.x, y - 1.0, 1, 1), p.c.darkened(0.12))
	for g in grains:
		var s: float = g[6]
		draw_rect(Rect2(roundf(g[0]), roundf(g[1]) - s, s, s), g[7])

## 一个坑。靠太阳那头的坑壁背着光，暗；对面那头迎着光，沿上亮一两格。太阳低，暗的那截就伸得长。at = 离正中几格，往太阳那头是正的
func _pit(p: Dictionary, low: float) -> void:
	var age: float = p.t / p.more
	var side: int = p.sun if p.sun != 0 else 1
	if age >= LIFE[2]:                       # 只剩一道浅痕
		for i in range(-1, 2): draw_rect(Rect2(p.x + i, p.ys[i + HALF + 1], 1, 1), Color(SHADE, 0.2))
		return
	var k := 1.0 if age < LIFE[0] else 0.72 if age < LIFE[1] else 0.45
	var lit: float = p.lit * (1.0 if age < LIFE[0] else 0.55 if age < LIFE[1] else 0.0)
	for i in range(-HALF - 1, HALF + 2):
		var at := i * side + HALF + 1
		for j in 3:
			var dark: float = PIT_DARK[j][at] + PIT_LOW[j][at] * low if p.sun != 0 else PIT_TOP[j][at]
			var light: float = PIT_LIT[j][at] * lit if p.sun != 0 else 0.0
			var r := Rect2(p.x + i, p.ys[i + HALF + 1] + j, 1, 1)
			if dark > 0.0: draw_rect(r, Color(SHADE, minf(dark, 0.8) * k))
			if light > 0.0: draw_rect(r, Color(LIT, light))

## 扒着沙的触手尖埋进去一格：最底下那一格压暗，看着在沙里头
func _draw_front() -> void:
	if _sunk == 0 or not _tips or not "b" in _look: return
	for l in _look.b.legs:
		if l.st != 0: continue               # 0 = 扒着地（hero_body.gd 的 GRIP）
		var x := roundi(l.tip.x)
		for i in range(-HALF, HALF + 1):
			var y := _top(x + i)
			if y != INF and absf(y - l.tip.y) < 5.0: _front.draw_rect(Rect2(x + i, y, 1, _sunk), Color(SHADE, 0.35 if absi(i) == HALF else 0.6))

func _exit_tree() -> void:
	if _look and is_instance_valid(_look) and _tips and _look.touched.is_connected(_tip): _look.touched.disconnect(_tip)
