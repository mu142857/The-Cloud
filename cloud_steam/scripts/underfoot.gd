extends Node2D
## 她脚底下的地：松沙踩上去陷一格、留一小串脚印，几秒里自己平掉；踩实的土街只在起步、急停、落地的时候扬一点；石板只在重重落地时崩起两三粒沙子。
## 站着、慢慢走，屏上几乎不动。只管她一个人，不碰能不能走、站多高。
## 哪条路是什么料子 → data/underfoot.json（tools/underfoot.py 写）。触手尖落在哪 → look_hero.gd 的 touched。草、瓦、木板不归这里（touch.gd、hang.gd）。
## area.gd 建，挂在区域底下，坐标是世界坐标。预览 → ../云/tools/sand_town/踩上去会动/看脚下.py，算法照抄这里。

const DATA := "res://data/underfoot.json"
const GROUND := preload("res://scripts/ground.gd")
const SHADE := Color(0.25, 0.10, 0.09)     # 坑里的暗。只往原来的地上叠，不另外上色：走进阴影里不会亮出一排点
const HAZE := Color(0.96, 0.86, 0.72)      # 扬起来的往这个颜色靠
const HALF := 2                      # 一个脚印半宽
const LIFE := [1.5, 3.0, 4.4]        # 秒：沙拱着边 → 边塌了 → 只剩一道浅痕 → 没了
const APART := 11                    # 两个脚印最近隔多远。六条触手轮着落，个个都印就连成一道沟了
const PRINTS := 28                   # 最多几个，多了旧的先没
const GRAINS := 40
const G := 420.0

var area: Node2D
var main: Node
var player: Node2D
var kinds: Dictionary = {}
var prints: Array[Dictionary] = []   # {x, ys: 每一列地面在哪, t: 多久了, more: 这一个多留几成}
var grains: Array = []               # [x, y, vx, vy, 还剩几秒, 一共几秒, 多大, 颜色, 落到哪一行就没]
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
	kinds = JSON.parse_string(FileAccess.get_file_as_string(DATA)).paths
	name = "脚下的地"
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

func _physics_process(dt: float) -> void:
	var t0 := Time.get_ticks_usec()
	if _look != player.look:
		_look = player.look
		_tips = _look.has_signal("touched")
		if _tips and not _look.touched.is_connected(_tip): _look.touched.connect(_tip)
	var busy := not prints.is_empty() or not grains.is_empty() or _sunk > 0
	for p in prints: p.t += dt
	prints = prints.filter(func(p: Dictionary) -> bool: return p.t < LIFE[2] * p.more)
	_step_grains(dt)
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
	if busy or _sunk > 0 or not prints.is_empty() or not grains.is_empty():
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
	if not is_inside_tree() or player.state != "ground" or player.carried or kind() != "沙": return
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
	prints.append({"x": x, "ys": ys, "t": 0.0, "more": 0.8 + 0.4 * absf(sin(x * 12.9898))})
	if prints.size() > PRINTS: prints.pop_front()

# ---------------------------------------------------------------- 扬起来的
func _land(f: Vector2, k: String, v: float) -> void:
	if k == "沙": _deep = 0.28
	if k == "石" and v < 200.0: return
	_puff(f.x, k, roundi(clampf(v / 60.0, 2.0, 7.0) * (0.45 if k == "石" else 1.0)), 0.0, 24.0 + v * 0.08)

func _puff(x: float, k: String, n: int, dir: float, speed: float) -> void:
	if k == "石" and dir != 0.0 or _busy_dust(x): return
	var c := _soil(roundi(x))
	for i in n:
		if grains.size() >= GRAINS: return
		var side := dir if dir != 0.0 else (1.0 if i % 2 == 0 else -1.0)
		var px := x + side * randf_range(0.0, 7.0 if dir == 0.0 else 3.0)
		var y := _top(roundi(px))
		if y == INF: continue
		var life := randf_range(0.28, 0.55)
		grains.append([px, y - 1.0, side * speed * randf_range(0.3, 1.0), -randf_range(26.0, 62.0) * (1.25 if k == "石" else 1.0), life, life, 1.0 if k == "石" or i % 3 > 0 else 2.0, c.lerp(HAZE, randf_range(0.15, 0.45)), y])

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
		g[3] += G * dt
		g[2] -= g[2] * 2.5 * dt
		g[0] += g[2] * dt
		g[1] += g[3] * dt
		if g[1] > g[8]: g[4] = 0.0
	grains = grains.filter(func(g: Array) -> bool: return g[4] > 0.0)

# ---------------------------------------------------------------- 画
func _draw() -> void:
	for p in prints:
		var age: float = p.t / p.more
		var w := HALF if age < LIFE[1] else HALF - 1
		var k := 0.34 if age < LIFE[0] else 0.24 if age < LIFE[1] else 0.13      # 坑里多暗
		for i in range(-w, w + 1):
			var y: float = p.ys[i + HALF + 1]
			draw_rect(Rect2(p.x + i, y, 1, 1), Color(SHADE, k * (0.6 if absi(i) == w else 1.0)))
			if age < LIFE[0] and absi(i) < w: draw_rect(Rect2(p.x + i, y + 1.0, 1, 1), Color(SHADE, k * 0.55))
		if age < LIFE[0]:                    # 挤出来的沙拱在两边
			draw_rect(Rect2(p.x - w - 1, p.ys[0] - 1.0, 1, 1), Color(HAZE, 0.30))
			draw_rect(Rect2(p.x + w + 1, p.ys[-1] - 1.0, 1, 1), Color(SHADE, 0.15))
	for g in grains:
		var s: float = g[6]
		draw_rect(Rect2(roundf(g[0]), roundf(g[1]) - s, s, s), g[7])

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
