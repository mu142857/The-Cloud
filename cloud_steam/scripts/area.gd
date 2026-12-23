extends Node2D
## 一个区域（大区域或小房间），从 art/areas/<id>/ 的图层和 walk.json 现搭出来。
##
## walk.json 是 Codex 按《场景设计原则》交的：nodes（具名点）、paths（a→b 的折线，kind = walk / stairs / platform /
## ladder / lift，可带 requires）、doors（at 节点 → to 区域的 entry 节点）、actions（at 节点按 Q 设 flag）、layers（视差）。
## 这里把它变成真的物理：
## - walk / stairs → 单向地面（碰撞层 1），platform → 单向平台（碰撞层 3，可以 ↓+跳 落下去）；
## - 地面的死胡同端点立一道看不见的墙（碰撞层 2），区域左右边界也有墙；ladder / lift 不算地面，不挡；
## - ladder / lift 变成攀爬段，交给 chen.gd 去爬；
## - 带 requires 的路在条件满足前不生效，两头各立一道墙。

const L_FLOOR := 1
const L_WALL := 2
const L_PLATFORM := 4
## 死胡同 / 没开的路两头的墙高：比晨（40）高一点；太高会戳进楼上那层地面（废料站梯子顶就被挡过）
const WALL_H := 44.0

var id := ""
var book: Dictionary
var nodes: Dictionary
var size_px := Vector2(480, 270)
var layers: Array[Sprite2D] = []
var ratios: Array[Vector2] = []
var chen_z := 0
var ladders: Array[Dictionary] = []   # {points, top, bottom, kind, requires}
var doors: Array[Dictionary] = []     # {at, pos, to, entry, requires, oneway}
var actions: Array[Dictionary] = []   # {at, pos, flag}
var floor_paths: Array[Dictionary] = []
var rotors: Array[Sprite2D] = []
var main: Node   # 用来问 flag（allowed）

static func v(p) -> Vector2:
	return Vector2(float(p[0]), float(p[1]))

func build(area_id: String, owner_main: Node) -> void:
	id = area_id
	main = owner_main
	name = area_id
	book = JSON.parse_string(FileAccess.get_file_as_string("res://art/areas/%s/walk.json" % id))
	nodes = book.nodes
	size_px = v(book.size)
	_build_layers()
	_build_geometry()
	_build_effects()
	refresh_gates()

func _build_layers() -> void:
	var z := 0
	for spec in book.layers:
		var spr := Sprite2D.new()
		spr.name = str(spec.name)
		spr.texture = load("res://art/areas/%s/%s.png" % [id, spec.name])
		spr.centered = false
		spr.z_index = z
		add_child(spr)
		layers.append(spr)
		ratios.append(v(spec.speed))
		if str(spec.name) == "main":
			chen_z = z + 5
			z += 10
		z += 10

## 镜头左上角 origin（世界坐标，已取整）变了以后，每层按自己的速度挪：和 Codex 测试场景里的公式一样。
func sync_parallax(origin: Vector2) -> void:
	for i in layers.size():
		layers[i].position = origin - (origin * ratios[i]).round()

func _static(layer: int, nm: String) -> StaticBody2D:
	var b := StaticBody2D.new()
	b.name = nm
	b.collision_layer = layer
	b.collision_mask = 0
	add_child(b)
	return b

func _segment(body: StaticBody2D, a: Vector2, b: Vector2, one_way: bool) -> CollisionShape2D:
	var cs := CollisionShape2D.new()
	var seg := SegmentShape2D.new()
	seg.a = a
	seg.b = b
	cs.shape = seg
	cs.one_way_collision = one_way
	cs.one_way_collision_margin = 6.0
	body.add_child(cs)
	return cs

func _build_geometry() -> void:
	var walls := _static(L_WALL, "Walls")
	# 区域左右边界
	_segment(walls, Vector2(0, -400), Vector2(0, size_px.y + 400), false)
	_segment(walls, Vector2(size_px.x, -400), Vector2(size_px.x, size_px.y + 400), false)
	var degree := {}
	for p in book.paths:
		var kind := str(p.kind)
		var pts: Array[Vector2] = []
		for q in p.points: pts.append(v(q))
		var req := str(p.get("requires", ""))
		if kind in ["ladder", "lift"]:
			var top := pts[0]
			var bottom := pts[0]
			for q in pts:
				if q.y < top.y: top = q
				if q.y > bottom.y: bottom = q
			ladders.append({"points": pts, "top": top, "bottom": bottom, "kind": kind, "requires": req, "a": str(p.a), "b": str(p.b)})
			continue
		degree[str(p.a)] = int(degree.get(str(p.a), 0)) + 1
		degree[str(p.b)] = int(degree.get(str(p.b), 0)) + 1
		# 每条路自己一个 StaticBody2D：分岔口要单独开关它
		var body := _static(L_PLATFORM if kind == "platform" else L_FLOOR, "%s_%s" % [p.a, p.b])
		var idx := floor_paths.size()
		body.set_meta("path", idx)
		var made: Array[CollisionShape2D] = []
		for i in pts.size() - 1:
			made.append(_segment(body, pts[i], pts[i + 1], true))
		var info := {"a": str(p.a), "b": str(p.b), "kind": kind, "points": pts, "requires": req,
			"shapes": made, "gate_walls": [] as Array[CollisionShape2D], "branch_off": false}
		if not req.is_empty():
			# 没开的路：两头往路里缩进 6 像素各立一道墙（不压在节点上，免得把站在节点上的晨挤下去）
			for end_i in [0, pts.size() - 1]:
				var end: Vector2 = pts[end_i]
				var nxt: Vector2 = pts[1] if end_i == 0 else pts[pts.size() - 2]
				var inward := signf(nxt.x - end.x)
				if inward == 0.0: inward = 1.0
				var wx := end.x + inward * 6.0
				info.gate_walls.append(_segment(walls, Vector2(wx, end.y - WALL_H), Vector2(wx, end.y + 4), false))
		floor_paths.append(info)
	# 地面的死胡同：只有一条地面路连到这个点，就在节点外侧 6 像素立墙（梯子从这里往下也一样：按 ↓ 爬，不会走空掉下去）
	for fp in floor_paths:
		var pts: Array = fp.points
		for end_i in [0, pts.size() - 1]:
			var key: String = fp.a if end_i == 0 else fp.b
			if int(degree.get(key, 0)) != 1: continue
			var end: Vector2 = pts[end_i]
			var prev: Vector2 = pts[1] if end_i == 0 else pts[pts.size() - 2]
			var out := signf(end.x - prev.x)
			if out == 0.0: continue
			var wx := end.x + out * 6.0
			_segment(walls, Vector2(wx, end.y - WALL_H), Vector2(wx, end.y + 4), false)
	# 梯子两头有没有地面：没有地面的一头（比如梯子顶上就是一扇门）晨就挂在梯子上，不松手掉下去
	for l in ladders:
		for end in ["a", "b"]:
			var p: Vector2 = v(nodes[l[end]])
			var key := "top_floor" if absf(p.y - (l.top as Vector2).y) < absf(p.y - (l.bottom as Vector2).y) else "bottom_floor"
			l[key] = int(degree.get(l[end], 0)) > 0
	_find_forks()
	for d in book.get("doors", []):
		doors.append({"at": str(d.at), "pos": v(nodes[str(d.at)]), "to": str(d.to), "entry": str(d.entry),
			"requires": str(d.get("requires", "")), "oneway": bool(d.get("oneway", false))})
	for a in book.get("actions", []):
		actions.append({"at": str(a.at), "pos": v(nodes[str(a.at)]), "flag": str(a.flag)})

# ---------------------------------------------------------------- 分岔口
## Codex 的路是「节点 + 折线」的图，同一个节点可能往同一边分出两条路（一条往上、一条往下）。
## 物理里两条单向线叠在一起，晨会随机贴上其中一条，所以分岔口要选：
## 晨在分岔口附近时，同一边只留一条路有碰撞——站在哪条上就留哪条；在节点 12 像素内按 ↑ 选最往上的、按 ↓ 选最往下的；
## 都没有就选最平的那条。离开分岔口 40 像素以后全部恢复。
var forks: Array[Dictionary] = []    # {node, pos, dir, paths:[idx], slopes:[float], choice:int}

func _find_forks() -> void:
	var groups := {}
	for i in floor_paths.size():
		var fp: Dictionary = floor_paths[i]
		var pts: Array = fp.points
		for end_i in [0, pts.size() - 1]:
			var key: String = fp.a if end_i == 0 else fp.b
			var end: Vector2 = pts[end_i]
			var nxt: Vector2 = pts[1] if end_i == 0 else pts[pts.size() - 2]
			var dx := nxt.x - end.x
			if absf(dx) < 0.5: continue
			var g := "%s|%d" % [key, int(signf(dx))]
			if not groups.has(g): groups[g] = {"node": key, "pos": end, "dir": int(signf(dx)), "paths": [], "slopes": []}
			groups[g].paths.append(i)
			groups[g].slopes.append((nxt.y - end.y) / absf(dx))
	for g in groups.values():
		if g.paths.size() >= 2:
			g["choice"] = -1
			forks.append(g)

func fork_hint(path_idx: int, from_node: String) -> String:
	for f in forks:
		if f.node != from_node or not path_idx in f.paths: continue
		var s: Array = f.slopes
		var mine: float = s[f.paths.find(path_idx)]
		if mine <= s.min(): return "up"
		if mine >= s.max(): return "down"
	return ""

## chen.gd 每个物理帧调用。stood = 晨脚下那条路的编号（没有就 -1）。
func update_forks(pos: Vector2, stood: int, up: bool, down: bool) -> void:
	var changed := false
	var off := {}
	for f in forks:
		var p: Vector2 = f.pos
		var inside := absf(pos.x - p.x) <= 40.0 and absf(pos.y - p.y) <= 48.0
		if not inside:
			f.choice = -1
			continue
		var paths: Array = f.paths
		var slopes: Array = f.slopes
		var near_node := absf(pos.x - p.x) <= 12.0
		if near_node and up:
			f.choice = paths[slopes.find(slopes.min())]
		elif near_node and down:
			f.choice = paths[slopes.find(slopes.max())]
		elif stood in paths:
			f.choice = stood
		elif f.choice == -1:
			var best := 0
			for i in slopes.size():
				if absf(slopes[i]) < absf(slopes[best]): best = i
			f.choice = paths[best]
		for i in paths:
			if i != f.choice: off[i] = true
	for i in floor_paths.size():
		var want := off.has(i)
		if floor_paths[i].branch_off != want:
			floor_paths[i].branch_off = want
			changed = true
	if changed: _apply_shapes()

func _apply_shapes() -> void:
	for fp in floor_paths:
		var open: bool = main.allowed(fp.requires)
		for s in fp.shapes: s.set_deferred("disabled", (not open) or fp.branch_off)
		for s in fp.gate_walls: s.set_deferred("disabled", open)

func _build_effects() -> void:
	for fx in book.get("effects", []):
		if str(fx.kind) != "fan_sprite": continue
		var rotor := Sprite2D.new()
		rotor.texture = load("res://art/areas/%s/%s.png" % [id, fx.sprite])
		rotor.position = v(fx.p)
		rotor.z_index = chen_z - 2
		add_child(rotor)
		rotors.append(rotor)
		var guard := Sprite2D.new()
		guard.centered = false
		guard.texture = load("res://art/areas/%s/%s.png" % [id, fx.guard])
		guard.z_index = chen_z - 1
		add_child(guard)

func _process(dt: float) -> void:
	var spinning: bool = not main.flag("fanoff")
	for r in rotors:
		if spinning: r.rotation += dt * 6.0

## flag 变了以后调用：带 requires 的路开 / 关。
func refresh_gates() -> void:
	_apply_shapes()

## 晨脚下 pos 附近能爬的梯子。dir = -1 往上爬，+1 往下爬。
func ladder_at(pos: Vector2, dir: int) -> Dictionary:
	for l in ladders:
		if not main.allowed(l.requires if l.kind == "ladder" else ("lift" if l.requires.is_empty() else l.requires)):
			continue
		var top: Vector2 = l.top
		var bottom: Vector2 = l.bottom
		if absf(ladder_x(l, clampf(pos.y, top.y, bottom.y)) - pos.x) > 7.0: continue
		if dir < 0 and pos.y > top.y + 1.0 and pos.y <= bottom.y + 3.0: return l
		if dir > 0 and pos.y >= top.y - 3.0 and pos.y < bottom.y - 1.0: return l
	return {}

func ladder_x(l: Dictionary, y: float) -> float:
	var pts: Array = l.points
	for i in pts.size() - 1:
		var a: Vector2 = pts[i]
		var b: Vector2 = pts[i + 1]
		if (y - a.y) * (y - b.y) <= 0.0 and a.y != b.y:
			return lerpf(a.x, b.x, (y - a.y) / (b.y - a.y))
	return (pts[0] as Vector2).x

## 晨跟前的门 / 开关（脚底离节点横向 16、纵向 24 以内）
func door_near(pos: Vector2) -> Dictionary:
	for d in doors:
		var p: Vector2 = d.pos
		if absf(p.x - pos.x) <= 16.0 and absf(p.y - pos.y) <= 24.0: return d
	return {}

func action_near(pos: Vector2) -> Dictionary:
	for a in actions:
		var p: Vector2 = a.pos
		if absf(p.x - pos.x) <= 16.0 and absf(p.y - pos.y) <= 24.0: return a
	return {}
