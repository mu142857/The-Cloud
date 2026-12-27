extends RefCounted
## 把一颗星球的许多块拼成一份 walk.json 一样的数据，给 area.gd 用。写法和规则看 docs/大地图_边走边加载.md。
## 只搬数字，不碰图：图由 stream.gd 走近了再加载。
## 拼完以后全是整颗星球的坐标；节点、房子、小物件的名字前面都带块名：「sand_huaishu/下街西口」。
##
## 一颗星球可以有几圈（块写 ring，圈的事写在 rings）：每圈自己一套坐标，拼的时候从左到右排开，中间空很远，互相看不见。
## 圈写了 wrap = 能绕回来：最左边几块在最右头外面再摆一份（块名后面加 @e），最右边几块在最左头外面再摆一份（@w）。
## 接缝两边因此一模一样，她走过接缝一小段以后，main.gd 把她和镜头一起挪回去一整圈，看不出来。
## 圈和圈之间的路写在 roads，走到路口按 ↑ 往里、↓ 往外。

const WELD := 12.0          # 路的端点离块边多近才会和隔壁自动接上
const WELD_Y := 4.0         # 两头高低差最多多少
const TWIN := 900.0         # 接缝两边各多摆多远的副本：半个镜头 + 看守追出来的 160 + 余量
const APART := 4000.0       # 两圈之间空多远，比加载范围大得多

static func read(path: String) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(path))

## newlook：路、moves、bridges 可以写 look = new / old，只在新画面 / 旧画面里有
static func merge(map: Dictionary, newlook := false) -> Dictionary:
	var other := "old" if newlook else "new"
	var art := str(map.get("art", "res://planets/art/areas/"))
	var out := {"nodes": {}, "paths": [], "open_ends": [], "fold_walls": [], "houses": [], "props": [], "moves": [], "blocks": [], "rings": [], "gates": [], "size": [0, 0], "home": str(map.home), "cast": map.get("cast", {}), "under": map.get("under", []), "scenery": str(map.get("scenery", "")), "crowd": map.get("crowd", []), "touch": map.get("touch", []), "views": [], "rooms": [], "actions": [], "folk": []}
	var by_ring := {}
	var more: Dictionary = read(str(map.fresh)) if newlook and map.has("fresh") else {}
	var sink: Dictionary = read(str(more.sink)) if more.has("sink") else {}          # 斜路上的小物件往下沉几像素
	if more.has("add"): map = _wider(map, more, out)
	if more.has("locks"):                    # 堵着的路（data/maps/sand_locks.json）：locks、actions、roads 接在后面
		var shut: Dictionary = read(str(more.locks))
		map = map.duplicate()
		for key in ["locks", "actions", "roads"]: map[key] = map.get(key, []) + shut.get(key, [])
	var fresh: Dictionary = more.get("blocks", {})
	out.folk = more.get("people", [])
	for b in map.blocks: by_ring.get_or_add(str(b.get("ring", "")), []).append({"b": b, "w": _only(_sunk(_fresh(read(art + str(b.id) + "/walk.json"), fresh.get(str(b.id), {})), sink.get(str(b.id), {})), other)})
	var from := 0.0
	for r in by_ring:
		var cfg: Dictionary = map.get("rings", {}).get(r, {})
		var list: Array = by_ring[r]
		# at 可以是负的（往左、往上加块不用动别人的数）：这里统一挪到从 (0, 0) 开始
		var least := Vector2(INF, INF)
		var most := -INF
		for e in list:
			least = least.min(Vector2(e.b.at[0], e.b.at[1]))
			most = maxf(most, e.b.at[0] + e.w.size[0])
		var wide := most - least.x
		var twins := []
		var left := 0.0                  # 左头外面的副本伸出去多远
		if cfg.get("wrap", false):
			for e in list:
				if e.b.at[0] - least.x < TWIN: twins.append([e, "@e", wide])
				if most - (e.b.at[0] + e.w.size[0]) < TWIN:
					twins.append([e, "@w", -wide])
					left = maxf(left, most - e.b.at[0])
		var zero := Vector2(from + left, 0) - least
		var ring := {"name": r, "x0": from + left, "w": wide, "wrap": bool(cfg.get("wrap", false)), "home_at": Vector2.ZERO, "rect": Rect2(from + left, 0, 0, 0)}
		var lead := str(cfg.get("home", map.home if r == str(_ring_of(map, str(map.home))) else list[0].b.id))        # 远景的高低以哪一块的街面为准
		out.rings.append(ring)
		for e in list:
			_add(out, map, art, e.b, e.w, zero, "")
			if str(e.b.id) == lead: ring.home_at = out.blocks[-1].rect.position
		for t in twins: _add(out, map, art, t[0].b, t[0].w, zero + Vector2(t[2], 0), t[1])
		for b in out.blocks:
			if b.ring == out.rings.size() - 1: ring.rect = ring.rect.merge(b.rect)
		var whole := {"name": "", "ring": out.rings.size() - 1, "rect": ring.rect, "frame": ring.rect, "home": ring.home_at, "back": 1.0 if out.rings.size() == 1 else 0.0, "zero": zero}      # 哪间房都不在的时候用的：整圈
		out.rooms.append(whole)
		for q in map.get("views", []):        # 一间房 / 镜头在这一片里怎么摆，写法看 area.gd 的「一间房」
			if str(q.get("ring", "")) != str(r): continue
			q = q.merged(more.get("views", {}).get(str(q.name), {}), true)
			for dx in ([0.0, wide, -wide] if ring.wrap else [0.0]):
				var o: Vector2 = zero + Vector2(dx, 0)
				var view := {"name": str(q.name), "rect": _box(q.rect, o)}
				if q.has("foot"): out.views.append(view.merged({"foot": float(q.foot)}))
				if not q.has("frame"): continue
				var room: Dictionary = whole.duplicate()
				room.merge(view, true)
				room["frame"] = _box(q.frame, o)
				for key in ["back", "drop"]: if q.has(key): room[key] = float(q[key])
				for b in out.blocks: if b.id == str(q.get("home", "")): room["home"] = b.rect.position + Vector2(dx, 0)
				for key in ["sound", "loud"]: if q.has(key): room[key] = q[key]
				out.rooms.append(room)
		from = ring.rect.end.x + APART
	_weld(out)
	for g in map.get("bridges", []):          # 跨块的梯子 / 路，两头写全名；不写 points 就是直着连
		if str(g.get("look", "")) == other: continue
		for tag in ["", "@e", "@w"]:
			var a := _find(out, str(g.a), tag)
			var b := _find(out, str(g.b), tag)
			if a == "" or b == "": continue
			var q: Dictionary = g.duplicate()
			q.a = a
			q.b = b
			if tag != "" or not q.has("points"): q["points"] = [out.nodes[a], out.nodes[b]]
			q["block"] = _block_of(out, q.points[0])
			q["uid"] = "%s~%s" % [g.a, g.b]
			out.paths.append(q)
	for g in map.get("locks", []):            # 堵着的：a、b 之间那条现成的路，打通了 requires 才能走（opens.gd）
		var hit := 0
		for tag in ["", "@e", "@w"]:
			var a := _find(out, str(g.a), tag)
			var b := _find(out, str(g.b), tag)
			for p in out.paths:
				if a == "" or not (p.a == a and p.b == b or p.a == b and p.b == a): continue
				p["requires"] = str(g.requires)
				if g.has("bare"): p["bare"] = bool(g.bare)      # 没开的时候什么都没有，也不立墙
				hit += 1
		if hit == 0: push_error("locks 里的路不存在：%s ~ %s" % [g.a, g.b])
	for g in map.get("actions", []):
		var q: Dictionary = g.duplicate(true)
		for key in ["at", "other"]: if g.has(key): q[key] = _find(out, str(g[key]), "")
		if g.has("pic"): q.pic["at"] = _at(g.pic.at, out.rooms[0].zero)
		if g.has("reel") or g.has("of"):      # 零件表里写的是镇坐标。旁边另外能按的（of）自己没有 reel，也写镇坐标
			q["zero"] = _at([0, 0], out.rooms[0].zero)
			for key in ["look", "look_no"]: if g.has(key): q[key] = _at(g[key], out.rooms[0].zero)
		if q.at == "" or q.get("other", "-") == "": push_error("actions 里的点不存在：%s" % g)
		else: out.actions.append(q)
	out["walls"] = more.get("walls", []).map(func(w): return w.map(func(p): return _at(p, out.rooms[0].zero)))      # 看不见的墙：[[上头], [下头]]，镇坐标
	for g in map.get("roads", []):            # 往里走的路口：a 在近处，b 在远处（或者另一圈）
		for ends in [[g.a, g.b, -1], [g.b, g.a, 1]]:
			for tag in ["", "@e", "@w"]:
				var n := _find(out, str(ends[0]), tag)
				if n != "": out.gates.append({"at": n, "to": _find(out, str(ends[1]), ""), "dir": ends[2], "requires": str(g.get("requires", ""))})
	return out

## 新画面里多出来的一片（凉沟，data/maps/sand_lg.json，tools/lianggou_make.py 出的）：块、镜头、跨块的路、动作接在后面，
## 已有的几间镜头照 view_patch 改；gou 原样留给 lianggou.gd。旧画面没有它们，一个数都不变
static func _wider(map: Dictionary, more: Dictionary, out: Dictionary) -> Dictionary:
	var add: Dictionary = read(str(more.add))
	map = map.duplicate()
	for key in ["blocks", "views", "bridges", "actions", "touch"]: map[key] = map.get(key, []) + add.get(key, [])
	map["touch"] += more.get("touch", [])      # 新画面里街上碰得到的小物件（tools/touch_street.py）
	var patch: Dictionary = more.get("views", {}).duplicate(true)
	for n in add.get("view_patch", {}): patch[n] = patch.get(n, {}).merged(add.view_patch[n], true)
	more["views"] = patch
	out["gou"] = add.gou
	return map

## 新画面里房子换了样子，屋顶高低、几件东西的位置跟着变：把大地图 fresh 那份 json 里写的叠上去，写法看那份开头。tools/fresh.py 是同一套，改了一起改
static func _fresh(w: Dictionary, f: Dictionary) -> Dictionary:
	if f.is_empty(): return w
	for i in w.paths.size(): w.paths[i]["no"] = i          # 编号照原来的数，新加的接着往后排，ground_new.json 按它查
	var n: int = w.paths.size()
	w.nodes.merge(f.get("nodes", {}), true)
	if f.has("layers"): w.layers = f.layers
	for key in ["houses", "props"]:
		for q in w.get(key, []): q.merge(f.get(key, {}).get(str(q.id), {}), true)
	if f.has("hide"): w.props = w.props.filter(func(q): return not f.hide.has(str(q.id)))
	for g in f.get("more", []): w.props.insert(w.props.find_custom(func(q): return str(q.id) == str(g.after)) + 1, g)
	var gone: Array = f.get("drop", [])
	w.paths = w.paths.filter(func(p): return not gone.has(p.a) and not gone.has(p.b))
	for g in f.get("paths", []):
		var was: Array = g.get("was", [g.a, g.b])     # 写了 was = 换掉的是那一条，两头也改成新的（一条路中间插一个点：原来那条改短，再加一条）
		var old: Array = w.paths.filter(func(p): return p.a == was[0] and p.b == was[1])
		if not old.is_empty(): old[0].merge({"a": g.a, "b": g.b, "points": g.points}, true)
		else:
			g["no"] = n
			w.paths.append(g)
			n += 1
	var steps: Array = f.get("moves", [])          # 同一步（a、b、how 都一样）的用新的
	w["moves"] = w.get("moves", []).filter(func(m): return not gone.has(m.a) and not gone.has(m.b) and not steps.any(func(g): return g.a == m.a and g.b == m.b and g.how == m.how)) + steps
	w["open_ends"] = w.get("open_ends", []).filter(func(e): return not gone.has(e)) + f.get("open_ends", [])
	for g in gone: w.nodes.erase(g)
	return w

## 摆在斜路上的小物件：平平的底，一头悬空。整件往下沉 down 像素，cut 是一列一列从图的第几行起埋在土里，town.gd 裁。tools/fresh.py 是同一套
static func _sunk(w: Dictionary, s: Dictionary) -> Dictionary:
	for p in w.get("props", []):
		if not s.has(str(p.id)): continue
		var q: Dictionary = s[str(p.id)]
		p.at = [p.at[0], p.at[1] + q.down]
		p["cut"] = q.cut
	return w

## 去掉只在另一套画面里才有的路，和只有那些路用的点
static func _only(w: Dictionary, other: String) -> Dictionary:
	var drop := {}
	for p in w.paths: if str(p.get("look", "")) == other: for n in [p.a, p.b]: drop[n] = true
	if drop.is_empty(): return w
	for i in w.paths.size(): if not w.paths[i].has("no"): w.paths[i]["no"] = i          # 编号照原来的数，ground.json 按它查
	w.paths = w.paths.filter(func(p): return str(p.get("look", "")) != other)
	for p in w.paths: for n in [p.a, p.b]: drop.erase(n)
	for n in drop: w.nodes.erase(n)
	w["open_ends"] = w.get("open_ends", []).filter(func(n): return not drop.has(n))
	w["moves"] = w.get("moves", []).filter(func(m): return not drop.has(m.a) and not drop.has(m.b))
	return w

static func _ring_of(map: Dictionary, id: String) -> String:
	for b in map.blocks: if str(b.id) == id: return str(b.get("ring", ""))
	return ""

## 「块/节点」在 tag 那份副本里叫什么；焊掉了就给留下的那个名字，没有就是空
static func _find(out: Dictionary, n: String, tag: String) -> String:
	n = n.replace("/", tag + "/")
	n = str(out.welds.get(n, n))
	return n if out.nodes.has(n) else ""

static func _add(out: Dictionary, map: Dictionary, art: String, b: Dictionary, w: Dictionary, zero: Vector2, tag: String) -> void:
	var k: int = out.blocks.size()
	var dir := art + str(b.id) + "/"
	var o := Vector2(b.at[0], b.at[1]) + zero
	var pre := str(b.id) + tag + "/"
	var rect := Rect2(o, Vector2(w.size[0], w.size[1]))
	out.size = [maxf(out.size[0], rect.end.x), maxf(out.size[1], rect.end.y)]
	out.blocks.append({"id": str(b.id) + tag, "ring": out.rings.size() - 1, "twin": tag != "", "rect": rect, "dir": dir, "pics": str(b.get("pics", dir)), "layers": w.layers, "spawn": pre + str(w.spawn)})
	if str(b.id) + tag == out.home:
		out["spawn"] = pre + str(w.spawn)
		out["wall_h"] = w.get("wall_h", 90)
		out["layers"] = w.layers
		out["home_dir"] = dir
		out["home_at"] = o
	for n in w.nodes: out.nodes[pre + n] = _at(w.nodes[n], o)
	for i in w.paths.size():
		var q: Dictionary = w.paths[i].duplicate()
		q.a = pre + str(q.a)
		q.b = pre + str(q.b)
		q.points = q.points.map(func(v): return _at(v, o))
		for key in ["house", "closed_in"]: if q.has(key): q[key] = pre + str(q[key])
		q["block"] = k
		q["uid"] = "%s#%d" % [b.id, int(q.get("no", i))]          # 原件和副本是同一个号
		out.paths.append(q)
	for key in ["open_ends", "fold_walls"]:
		for n in w.get(key, []): out[key].append(pre + str(n))
	for h in w.get("houses", []):
		var q: Dictionary = h.duplicate()
		q["file"] = str(h.id)
		q.id = pre + str(h.id)
		q.at = _at(h.at, o)
		q.rooms = h.rooms.map(func(r): return [r[0] + o.x, r[1] + o.y, r[2] + o.x, r[3] + o.y])
		if h.has("enter"): q.enter = h.enter + o.x
		if h.has("doors"): q.doors = h.doors.map(func(d): return _at(d, o))
		q["block"] = k
		out.houses.append(q)
	if tag != "": return                        # 小物件的副本由 town.gd 自己摆（挪过地方的也要跟着有）；moves 只给自测找路用
	for c in w.get("actions", []):
		var q: Dictionary = c.duplicate(true)
		for key in ["at", "other"]: if c.has(key): q[key] = pre + str(c[key])
		if c.has("pic"): q.pic["at"] = _at(c.pic.at, o)
		out.actions.append(q)
	for p in w.get("props", []):
		var q: Dictionary = p.duplicate()
		q["file"] = str(p.get("file", p.id))
		q.id = pre + str(p.id)
		q.at = _at(p.at, o)
		for key in ["house", "fades", "lit"]: if p.has(key): q[key] = pre + str(p[key])
		q["pics"] = out.blocks[k].pics
		q["block"] = k
		out.props.append(q)
	for m in w.get("moves", []):
		var q: Dictionary = m.duplicate()
		for key in ["a", "b"]: q[key] = str(m[key]) if str(m[key]).contains("/") else pre + str(m[key])       # 落到别的块上的写全名
		if m.has("on"): q.on = m.on.map(func(n): return pre + str(n))
		for key in ["fx", "tx"]: if m.has(key): q[key] = m[key] + o.x
		if m.has("span"): q.span = [m.span[0] + o.x, m.span[1] + o.x]
		q["block"] = k
		out.moves.append(q)

static func _box(q: Array, o: Vector2) -> Rect2:
	return Rect2(Vector2(q[0], q[1]) + o, Vector2(q[2], q[3]))

static func _at(v: Array, o: Vector2) -> Array:
	return [v[0] + o.x, v[1] + o.y]

static func _block_of(out: Dictionary, p: Array) -> int:
	for i in out.blocks.size(): if (out.blocks[i].rect as Rect2).has_point(Vector2(p[0], p[1])): return i
	return 0

## 左右相邻的两块：把离接缝近、差不多高的路头接成一个点。左边那块的名字留着，右边的改成它
static func _weld(out: Dictionary) -> void:
	var ends := {}                          # 块 → {"l": [节点名], "r": [节点名]}
	for p in out.paths:
		if p.kind in ["ladder", "lift"] or p.has("house"): continue
		var r: Rect2 = out.blocks[p.block].rect
		for n in [p.a, p.b]:
			var x: float = out.nodes[n][0]
			var side := "l" if x - r.position.x <= WELD else "r" if r.end.x - x <= WELD else ""
			if side == "": continue
			if not ends.has(p.block): ends[p.block] = {"l": {}, "r": {}}
			ends[p.block][side][n] = true
	var by_left := {}
	for i in out.blocks.size():
		var x := roundi(out.blocks[i].rect.position.x)
		if not by_left.has(x): by_left[x] = []
		by_left[x].append(i)
	var alias := {}
	for i in ends:
		var ra: Rect2 = out.blocks[i].rect
		for j in by_left.get(roundi(ra.end.x), []):
			var rb: Rect2 = out.blocks[j].rect
			if not ends.has(j) or rb.position.y >= ra.end.y or rb.end.y <= ra.position.y: continue
			# 本来就是同一个点的先认（设计时说好的接头，不挪地方，不然落在接缝上），再按高低差从小到大认
			var pairs := []
			for a in ends[i].r:
				for b in ends[j].l:
					var dy := absf(out.nodes[a][1] - out.nodes[b][1])
					if dy < WELD_Y + 0.001: pairs.append([0 if absf(out.nodes[a][0] - out.nodes[b][0]) < 1.0 else 1, dy, a, b])
			pairs.sort_custom(func(p, q): return p[0] < q[0] or p[0] == q[0] and p[1] < q[1])
			var used := {}
			for q in pairs:
				var a: String = q[2]
				var b: String = q[3]
				if used.has(a) or used.has(b): continue
				used[a] = true
				used[b] = true
				var to := [out.nodes[a][0] if q[0] == 0 else ra.end.x, (out.nodes[a][1] + out.nodes[b][1]) / 2.0]
				if out.blocks[i].twin and not out.blocks[j].twin:          # 留真名，不留副本的
					out.nodes[b] = to
					alias[a] = b
				else:
					out.nodes[a] = to
					alias[b] = a
	var moved := {}
	for b in alias:
		moved[alias[b]] = true
		out.nodes.erase(b)
	for p in out.paths:
		for e in [["a", 0], ["b", -1]]:
			p[e[0]] = alias.get(p[e[0]], p[e[0]])
			if moved.has(p[e[0]]) and not p.kind in ["ladder", "lift"]: p.points[e[1]] = out.nodes[p[e[0]]]
	for m in out.moves:
		m.a = alias.get(m.a, m.a)
		m.b = alias.get(m.b, m.b)
		if m.has("on"): m.on = m.on.map(func(n): return alias.get(n, n))
	out["welds"] = alias
