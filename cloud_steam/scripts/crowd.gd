extends Node2D
## 街上的路人和守摊的：只是背景，不看她、不挡路、不抓人，也不进存档。哪一段多密写在一份数据里
## （大地图 json 的 crowd 列着文件名，现在是 data/maps/sand_ji.json，tools/jishi_build.py 生成）。
##   block   坐标从哪一块的左上角算
##   flow    [{id, line 脚下的地, a, b 从哪到哪, crowd: {哪一段: 0 没人 / 1 零星 / 2 不断 / 3 挤 / 4 要侧身}, way}]
##   keepers [{shop, x, y, when 哪几段, facing, house 站在哪栋房子前面}]
##   houses  [{id, x0, x1, y}]：站在房子前面的人，她进了屋就跟着前墙一起淡
##           ahead x：这一段被截短的时候（大秤挡着），最前头单独站一个，朝右，轮到他过秤
## 站着的人让开的地方：警察、摊主、有名字的人，还有梯口和能按的地方（见 _busy_spots）
## 每个人都是「现在第几秒」的函数：站着的一直站着，走动的在两处之间来回，到了站一会儿再回头。所以走远了不用记，回来接得上。
## 只画镜头里的那些，一人一张 Sprite2D，用完放回去接着用。颜色往街上的土色里混一点，她和警察才跳得出来。

const WHO := 18                                   # sand_crowd_01 … 18
const GAP := [0.0, 200.0, 96.0, 46.0, 30.0]       # 每一档平均隔多远站一个
const EDGE := 60.0
const HAZE := "shader_type canvas_item;
uniform float k = .24;
void fragment() { COLOR.rgb = mix(COLOR.rgb, vec3(.80, .69, .57), k); }"

var area: Node2D
var at := Vector2.ZERO
var spec := {}
var people: Array[Dictionary] = []                # {who, x0, x1, line, facing, t0 错开几秒, act, home}
var shown := 0                                    # 这一帧画了几个
var tick_us: Array = []
var over := {}                                    # 哪一段换成多密、从哪到哪：{flow 的 id: {crowd: [早, 午, 下午, 傍晚], a, b}}。大秤（big_scale.gd）写，写完叫 reset()
var _pool: Array[Sprite2D] = []
var _clock := 0.0
static var _sheets := []

func build(a: Node2D, path: String) -> void:
	area = a
	spec = JSON.parse_string(FileAccess.get_file_as_string(path))
	name = "Crowd"
	for b in area.book.blocks: if b.id == spec.block: at = b.rect.position
	position = at
	z_index = area.chen_z - int(area.town.Z.player) + int(area.town.Z.out_folk) - 1
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = HAZE
	material = m
	if _sheets.is_empty():
		for i in WHO:
			var f := "res://art/patrol/sand_crowd_%02d/sand_crowd_%02d" % [i + 1, i + 1]
			_sheets.append({"tex": load(f + ".png"), "book": JSON.parse_string(FileAccess.get_file_as_string(f + ".json"))})
	reset()

## 排这一段的人。同一段每次排出来都一样
func reset() -> void:
	people.clear()
	var part: String = area.main.part
	var keep_off := _busy_spots(part)
	var r := RandomNumberGenerator.new()
	for n in spec.flow.size():
		var f: Dictionary = spec.flow[n]
		var level := int(f.crowd[part])
		if over.has(f.id):
			level = int(over[f.id].crowd[["morning", "noon", "afternoon", "evening"].find(part)])
			f = f.merged(over[f.id], true)
		if level == 0: continue
		r.seed = hash("%s%s%d" % [f.id, part, n])
		var x: float = f.a + r.randf() * GAP[level] * .6
		var last := -1
		while x < f.b:
			var who := r.randi() % WHO
			if who == last: who = (who + 7) % WHO
			last = who
			var y := _y(f.line, x)
			var p := {"id": f.id, "who": who, "x0": x, "x1": x, "line": f.line, "facing": 1 if r.randf() < (.8 if f.way == "往右" else .5) else -1, "t0": r.randf() * 60.0, "halt": r.randf_range(0.3, 0.95), "act": "haggle" if r.randf() < .45 else "idle", "home": _home(x, y)}
			if f.way != "坐着" and r.randf() < .45: p.x1 = clampf(x + r.randf_range(60, 200) * (1 if r.randf() < .5 else -1), f.a, f.b)
			if absf(p.x1 - x) < 40.0: p.x1 = x
			if p.x1 != x or not keep_off.any(func(q): return absf(q.x - x) < q.z and absf(q.y - y) < 30.0): people.append(p)
			x += GAP[level] * r.randf_range(.5, 1.4)
		if f.has("ahead") and f.b < float(f.ahead): people.append({"id": f.id, "who": r.randi() % WHO, "x0": float(f.ahead), "x1": float(f.ahead), "line": f.line, "facing": 1, "t0": 0.0, "halt": 0.3, "act": "haggle", "home": "", "ahead": true})
	for k in spec.keepers:
		if part in k.when: people.append({"who": hash(k.shop) % WHO, "x0": k.x, "x1": k.x, "line": [[k.x, k.y]], "facing": int(k.facing), "t0": float(hash(k.shop) % 50), "halt": 0.3 + (hash(k.shop) % 10) * 0.065, "act": "haggle", "home": k.get("house", "")})

## 站着的人不站在这些地方：警察站岗的跟前、她和摊主说话的地方、有名字的人站的地方。x, y, 让开多远
func _busy_spots(part: String) -> Array:
	var out := []
	var planet: Dictionary = area.main.world.planets.get(area.main.planet_of.get(area.id, ""), {})
	var spot := func(s: Dictionary, x: float, y: float, d: float):
		for b in area.book.blocks: if b.id == s.area: out.append(Vector3(b.rect.position.x + x - at.x, b.rect.position.y + y - at.y, d))
	for s in planet.get("residents", []): if part in s.get("when", [part]): spot.call(s, s.at, s.y, 20.0)
	var law: Dictionary = planet.get("police", {})
	for o in law.get("officers", []): for s in o.posts: if part in s.when and s.act != "walk": spot.call(s, s.at, s.y, 46.0)
	for s in law.get("stalls", []): spot.call(s, s.stand, s.y, 26.0)
	var open := func(n: String, dx: float): out.append(Vector3(area.book.nodes[n][0] + dx - at.x, area.book.nodes[n][1] - at.y, 22.0))
	for l in area.book.paths: if l.get("kind", "") == "ladder": for end in ["a", "b"]: open.call(str(l[end]), 0.0)      # 梯口、活板上不站人
	for a in area.book.get("actions", []): open.call(str(a.at), float(a.get("dx", 0.0)))
	return out

func _home(x: float, y: float) -> String:
	for h in spec.houses: if x > h.x0 - 12 and x < h.x1 + 12 and absf(y - h.y) < 14.0: return h.id
	return ""

## 走动的人从房子前面过，她正在里头：走进这一段慢慢淡掉，走出去慢慢回来，不会到了边上一下子没了
func _past(x: float, y: float) -> float:
	var a := 1.0
	for h in spec.houses:
		if absf(y - h.y) >= 14.0 or not area.town.houses.has(h.id): continue
		a = minf(a, 1.0 - smoothstep(0.0, 1.0, area.town.houses[h.id].hush) * smoothstep(0.0, 24.0, minf(x - h.x0 + 24.0, h.x1 + 24.0 - x)))
	return a

static func _y(line: Array, x: float) -> float:
	if x <= line[0][0]: return line[0][1]
	for i in range(1, line.size()):
		if x <= line[i][0]: return lerpf(line[i - 1][1], line[i][1], (x - line[i - 1][0]) / maxf(line[i][0] - line[i - 1][0], 0.001))
	return line[-1][1]

## 这里现在有多挤（0～4）。给以后「躲在人堆里」用，现在没有人问
func density(pos: Vector2) -> int:
	var p := pos - at
	var most := 0
	for f in spec.flow: if p.x > f.a and p.x < f.b and absf(_y(f.line, p.x) - p.y) < 30.0: most = maxi(most, int(f.crowd[area.main.part]))
	return most

func _process(dt: float) -> void:
	var t := Time.get_ticks_usec()
	_clock += dt
	var view := Rect2(area.origin - at, Vector2(480, 270)).grow(EDGE)
	var n := 0
	var hush: float = area.main.air.hush if area.main.air else 0.0
	for p in people:
		if hush > p.halt: p.t0 -= dt                # 飞碟来了：一个接一个停在原地，它走了接着做刚才的
		var off: bool = p.has("go") and _clock >= p.go.t
		if not off and (maxf(p.x0, p.x1) < view.position.x or minf(p.x0, p.x1) > view.end.x): continue
		var a := _leaving(p) if off else _now(p)
		if a.x < view.position.x or a.x > view.end.x: continue
		var y := roundf(_y(p.go.line if off else p.line, a.x))
		if y < view.position.y or y > view.end.y + 10.0: continue
		if n == _pool.size(): _add_sprite()
		var s := _pool[n]
		n += 1
		var b: Dictionary = _sheets[p.who].book
		if s.texture != _sheets[p.who].tex: s.texture = _sheets[p.who].tex
		var w := int(b.frame[0])
		var h := int(b.frame[1])
		s.region_rect = Rect2(int(a.frame) % int(b.cols) * w, int(a.frame) / int(b.cols) * h, w, h)
		s.flip_h = a.facing < 0
		var low := Vector2.ZERO                     # 踩在木廊、挂铺上的跟着板子动
		for hung: Node2D in area.hangs: if hung.busy: low += Vector2(hung.passer(s, at + Vector2(a.x, y), dt))
		s.position = low + Vector2(roundf(a.x) - (w - 1 - int(b.anchor[0]) if a.facing < 0 else int(b.anchor[0])), y - int(b.anchor[1]))
		s.modulate.a = 1.0
		if off: s.modulate.a = _past(a.x, y) * a.fade
		elif p.x1 != p.x0: s.modulate.a = _past(a.x, y)
		elif area.town.houses.has(str(p.home)): s.modulate.a = 1.0 - smoothstep(0.0, 1.0, area.town.houses[str(p.home)].hush)
		s.visible = s.modulate.a > 0.0
	for i in range(n, _pool.size()): _pool[i].visible = false
	shown = n
	tick_us.append(Time.get_ticks_usec() - t)
	if tick_us.size() > 6000: tick_us = tick_us.slice(3000)

## 路通了：id 这一段的人过 wait 秒开始，前头的先走，一个接一个往 to 那一段走过去，走到头混进人堆里
func leave(id: String, to: String, wait: float) -> void:
	var line := []
	var end := 0.0
	for f in spec.flow:
		if f.id != id and f.id != to: continue
		line += f.line
		end = maxf(end, f.b)
	line.sort_custom(func(p, q): return p[0] < q[0])
	var r := RandomNumberGenerator.new()
	r.seed = hash(id)
	for p in people:
		if p.get("id", "") != id: continue
		var x: float = _now(p).x
		p["go"] = {"x": x, "end": end - r.randf() * 500.0, "t": _clock + wait + maxf(700.0 - x, 0.0) / 90.0 + r.randf() * 0.8, "line": line}
		if p.has("ahead"): p.go.merge({"t": _clock + 0.1, "hold": wait + 1.0}, true)          # 过秤的那个站在底下：一响就往回跑，等它砸完了再跟着大家走

func _leaving(p: Dictionary) -> Dictionary:
	var b: Dictionary = _sheets[p.who].book
	var t: float = _clock - p.go.t
	if p.go.has("hold"):
		var back := minf(t * float(b.walk) * 2.4, 72.0)
		if t < p.go.hold: return {"x": p.go.x - back, "facing": -1 if back < 72.0 else 1, "frame": b.anims.walk.frames[int(t / .05) % b.anims.walk.frames.size()] if back < 72.0 else _frame(b, t, "idle"), "fade": 1.0}
		t -= p.go.hold + 72.0 / float(b.walk)
	var x: float = p.go.x + t * float(b.walk)
	return {"x": x, "facing": 1, "frame": b.anims.walk.frames[int(t / .1) % b.anims.walk.frames.size()], "fade": clampf((p.go.end - x) / 40.0, 0.0, 1.0)}

## 他这会儿在哪、朝哪、放第几帧
func _now(p: Dictionary) -> Dictionary:
	var b: Dictionary = _sheets[p.who].book
	var t: float = _clock + p.t0
	if area.main.air and area.main.air.hush > p.halt: return _stopped(p, b, t)
	if p.x0 == p.x1:                                 # 站着：看两遍，讨价还价一遍
		return {"x": p.x0, "facing": p.facing, "frame": _frame(b, t, p.act)}
	var go: float = absf(p.x1 - p.x0) / float(b.walk)
	var rest: float = b.anims.idle.frames.size() * .1
	var dir := signi(int(p.x1 - p.x0))
	t = fposmod(t, (go + rest) * 2.0)
	var back := t >= go + rest
	if back: t -= go + rest
	if t < go: return {"x": lerpf(p.x1 if back else p.x0, p.x0 if back else p.x1, t / go), "facing": -dir if back else dir, "frame": b.anims.walk.frames[int(t / .1) % b.anims.walk.frames.size()]}
	return {"x": p.x0 if back else p.x1, "facing": -dir if back else dir, "frame": b.anims.idle.frames[mini(int((t - go) / .1), b.anims.idle.frames.size() - 1)]}

## 飞碟在头上：站住不动。图里有 bow（低着头）就用它，没有就用站着的第一格
func _stopped(p: Dictionary, b: Dictionary, t: float) -> Dictionary:
	var f: int = (b.anims.get("bow", b.anims.idle).frames as Array)[0]
	if p.x0 == p.x1: return {"x": p.x0, "facing": p.facing, "frame": f}
	var go: float = absf(p.x1 - p.x0) / float(b.walk)
	var rest: float = b.anims.idle.frames.size() * .1
	var dir := signi(int(p.x1 - p.x0))
	t = fposmod(t, (go + rest) * 2.0)
	var back := t >= go + rest
	if back: t -= go + rest
	var k := minf(t / go, 1.0)
	return {"x": lerpf(p.x1 if back else p.x0, p.x0 if back else p.x1, k), "facing": -dir if back else dir, "frame": f}

static func _frame(b: Dictionary, t: float, act: String) -> int:
	var idle: Array = b.anims.idle.frames
	var talk: Array = b.anims.haggle.frames
	if act == "idle": return idle[int(t / .1) % idle.size()]
	var k := int(t / .1) % (idle.size() * 2 + talk.size())
	return idle[k % idle.size()] if k < idle.size() * 2 else talk[k - idle.size() * 2]

func _add_sprite() -> void:
	var s := Sprite2D.new()
	s.centered = false
	s.region_enabled = true
	s.use_parent_material = true
	add_child(s)
	_pool.append(s)
