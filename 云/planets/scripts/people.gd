extends Node
## 谁在场：巡逻的人、居民和帝国警察（data/world.json 的 patrols / residents / police）。main.gd 建一个，换区域、换时间段时 reset()。
## 普通区域一进来全员上场。大地图上只有附近那几块的人在场：块读好了上场，放掉了下场；下场时记下他在哪、做到哪一步，
## 回来时按离开了多久往前推（patrol.gd / resident.gd 的 snapshot、restore）。
## 大地图里 world.json 的写法和普通区域一样：area 写块名，at / y / from / to 用那一块自己的坐标。

const PATROL := preload("res://planets/scripts/patrol.gd")
const RESIDENT := preload("res://planets/scripts/resident.gd")
const POLICE := preload("res://planets/scripts/police.gd")
const LAW := preload("res://planets/scripts/law.gd")

var main: Node
var law: Node                         # 警察的公家事、桌子、摊子、包，见 law.gd
var cast: Array[Dictionary] = []      # {spec 星球坐标, kind "patrols" / "residents" / "police", key, blocks 他会走到的块, node 不在场是 null, saved, since}
var _coming: Array[Dictionary] = []   # 等着上场的，一帧上一个，不让某一帧突然变慢

## 这颗星球的 kind 里，在这个区域、这一段时间上场的人，换成整颗星球的坐标
func specs(kind: String) -> Array:
	var area: Node2D = main.area
	var from: Dictionary = main.world.planets.get(main.planet_of.get(area.id, ""), {})
	if not area.book.get("cast", {}).is_empty(): from = area.book.cast          # 地图自己带了人（现在只有自测的假地图）
	var all: Array = law.on_duty() if kind == "police" else from.get(kind, []).filter(func(s): return (not s.has("when") or main.day.part_in(str(s.area)) in s.when) and (not s.has("if") or main.flag(s["if"])) and not (s.has("unless") and main.flag(s.unless)))      # if / unless：有这个旗子才在、有了就不在
	if area.stream == null: return all.filter(func(s): return s.area == area.id)
	var out := []
	for s in all:
		for b in area.stream.blocks:
			if b.id != s.area: continue
			var q: Dictionary = s.duplicate()
			for g in area.book.get("folk", []): if g.area == s.area and g.name == s.get("name", "") and g.when == s.get("when", []): q.merge({"at": g.at, "y": g.y, "lift": g.get("lift", q.get("lift", 0))}, true)      # 新画面里换了地方站的
			for k in ["at", "from", "to"]: if q.has(k): q[k] = q[k] + b.rect.position.x
			if q.has("halts"): q.halts = q.halts.map(func(p: Dictionary) -> Dictionary: return p.merged({"at": p.at + b.rect.position.x}, true))
			if q.has("keep"): q.keep = [q.keep[0] + b.rect.position.x, q.keep[1] + b.rect.position.x]
			if q.has("y"): q.y = q.y + b.rect.position.y
			for k in ["house", "fades"]: if q.has(k): q[k] = "%s/%s" % [b.id, q[k]]
			out.append(q)
	return out

## 这一块的左上角在星球的哪里。没有这一块返回 INF
func corner(block: String) -> Vector2:
	if main.area.stream == null: return Vector2.ZERO if block == main.area.id else Vector2.INF
	for b in main.area.stream.blocks: if b.id == block: return b.rect.position
	return Vector2.INF

func _ready() -> void:
	law = LAW.new()
	law.main = main
	add_child(law)

func reset() -> void:
	law.reset()
	for c in cast: _free(c)
	cast.clear()
	_coming.clear()
	main.patrols.clear()
	main.residents.clear()
	for kind in ["residents", "patrols", "police"]:
		if kind != "residents" and (not main.patrol_on or not main.player.look.can_hide()): continue        # 只在主角会躲的时候放
		for s in specs(kind):
			_join(main.who(s) if kind == "patrols" else s, kind, s.hash())
	flush()

func _join(spec: Dictionary, kind: String, row: int) -> void:
	var c := {"spec": spec, "kind": kind, "row": row, "key": "%s_%s_%d%s" % [spec.area, spec.who, int(spec.at), spec.get("id", "")], "blocks": [], "node": null, "saved": {}, "since": 0.0, "off": 0.0}
	if main.area.stream:
		var x0: float = minf(spec.at, spec.get("from", spec.at))
		var x1: float = maxf(spec.at, spec.get("to", spec.at))
		for k in main.area.stream.blocks.size():
			if main.area.stream.blocks[k].rect.intersects(Rect2(x0 - 1, spec.y - 20, x1 - x0 + 2, 10)): c.blocks.append(k)
	cast.append(c)
	if main.area.stream == null or c.blocks.any(main.area.stream.is_on): _coming.append(c)

## 天自己往下走的时候（day.gd）：居民和巡逻的一个一个换，人和他要站的地方都出了镜头才换；同一个人没走，新的那处先空着。返回还有没有没换的
func turn_over() -> bool:
	var want := {}
	for kind in ["residents", "patrols"]:
		if kind == "patrols" and (not main.patrol_on or not main.player.look.can_hide()): continue
		for s in specs(kind): want[s.hash()] = [s, kind]
	var left := false
	var here := {}                                  # 还没走的旧人
	for c in cast.duplicate():
		if c.kind == "police" or want.erase(c.row): continue
		var n: Node2D = c.node if is_instance_valid(c.node) else null
		if n != null and (_seen(n.position, false) or c.kind == "patrols" and n.state != PATROL.CALM):      # 正防着她、正追她的也先不换
			left = true
			here[str(c.spec.get("name", ""))] = true
			continue
		_coming.erase(c)
		main.residents.erase(n)
		main.patrols.erase(n)
		_free(c)
		cast.erase(c)
	for row in want:
		var s: Dictionary = want[row][0]
		var kind: String = want[row][1]
		if here.has(str(s.get("name", ""))) or _seen(Vector2(s.at, s.get("y", main.player.position.y)), true): left = true
		else: _join(main.who(s) if kind == "patrols" else s, kind, row)
	return left

## 能绕圈的地图：人站在离她近的那一边，三处都看一眼
func _seen(p: Vector2, both: bool) -> bool:
	var w: float = main.area.ring_at(p.x).w if both and main.area.ring_at(p.x).wrap else 0.0
	return [0.0, w, -w].any(func(dx): return main.day.sees(Rect2(p.x + dx - 30, p.y - 60, 60, 64)))

func _free(c: Dictionary) -> void:
	if c.node != null and is_instance_valid(c.node): c.node.queue_free()
	c.node = null

# ---------------------------------------------------------------- 跟着块上下场
## 这一块的人要用哪些图（stream 连着背景一起在后台读）
func sheets(k: int) -> Array:
	var out := {}
	for c in cast: if k in c.blocks: out["res://planets/art/patrol/%s/%s.png" % [c.spec.who, c.spec.who]] = true
	if main.air and main.air.sun: for path in out.keys(): out[path.replace(".png", "_素.png")] = true          # 没有这张的 stream 自己会跳过
	return out.keys()

func block_on(k: int) -> void:
	for c in cast: if c.node == null and k in c.blocks and not c in _coming: _coming.append(c)

## 他脚下的块、他平时走动的块都没了才下场
func block_off(_k: int) -> void:
	var st: Node2D = main.area.stream
	for c in cast: _maybe_off(c, st)

func _maybe_off(c: Dictionary, st: Node2D) -> void:
	if c.blocks.any(st.is_on): return
	_coming.erase(c)
	if c.node == null or not is_instance_valid(c.node): return
	if law.carrying == c.node: return                    # 正拎着她
	var here: int = st.block_at(c.node.position + Vector2(0, -10))
	if here >= 0 and st.is_on(here): return
	_shift(c, -c.off)
	c.saved = c.node.snapshot()
	c.since = main.clock
	main.patrols.erase(c.node)
	main.residents.erase(c.node)
	_free(c)

## 警察在画面外直接回了岗：他岗位那几块要是没开着，就跟着下场
func off_duty(n: Node2D) -> void:
	if main.area.stream == null: return
	for c in cast: if c.node == n: _maybe_off(c, main.area.stream)

func tick() -> void:
	_hail()
	if not _coming.is_empty(): _enter(_coming.pop_front())
	if main.area == null or main.area.stream == null: return
	# 能绕圈的地图：每个人都站在离她近的那一边。她从东头走进接缝，西头的人得在前面等着；她被挪回一整圈，跟前的人一起挪
	var me: Vector2 = main.player.position
	var ring: Dictionary = main.area.ring_at(me.x)
	if not ring.wrap: return
	for c in cast:
		if c.node == null or not is_instance_valid(c.node) or not ring.rect.has_point(c.node.position): continue
		if absf(c.node.position.x - me.x) > ring.w / 2.0 + 100.0: _shift(c, ring.w * signf(me.x - c.node.position.x))

func _shift(c: Dictionary, dx: float) -> void:
	if dx == 0.0: return
	c.off += dx
	var y: float = c.node.position.y
	c.node.shift(dx)
	var x: float = c.node.position.x + dx
	c.node.ground_fn = main.area.ground_line(Vector2(x, main.area.floor_y(x, y, 12.0)))
	c.node._stand()

func flush() -> void:
	while not _coming.is_empty(): tick()

# ---------------------------------------------------------------- 上场
func _enter(c: Dictionary) -> void:
	var area: Node2D = main.area
	var spec: Dictionary = c.spec
	c.off = 0.0
	var n: Node2D = (PATROL if c.kind == "patrols" else POLICE if c.kind == "police" else RESIDENT).new()
	# 脚下那条路。写了 y 就找那个高度附近的
	n.ground_fn = area.ground_line(Vector2(spec.at, area.floor_y(spec.at, float(spec.get("y", main.player.position.y)), 60.0)))
	if c.kind != "residents":
		n.name = "Patrol_%s_%d" % [spec.kind, int(spec.at)]
		n.player = main.player
		var box: Rect2 = area.cam_box(Vector2(spec.at, n.ground_fn.call(spec.at)))
		n.bounds = Vector2(box.position.x + 24, box.end.x - 24)
		if spec.has("keep"): n.bounds = Vector2(spec.keep[0], spec.keep[1])      # 高处的人追出来也不会走到半空中
		if spec.has("house"):        # 守在屋里的：只看得见进了屋的人，也不追出去
			var room: Array = area.town.houses[spec.house].spec.rooms[0]
			n.bounds = Vector2(room[0] + 8, room[2] - 8)
			n.room_fn = area.town.inside.bind(str(spec.house))
		if c.kind == "police":
			n.law = law
			n.setup(spec, main.world.police_rules)
			law.join(n, spec)
		else: n.setup(spec, main.world.patrol_rules)
		n.caught.connect(func(): main.player.knock(1 if main.player.position.x >= n.position.x else -1))
		main.patrols.append(n)
	else:
		n.name = "Resident_%s_%d" % [spec.who, int(spec.at)]
		n.setup(spec)
		main.residents.append(n)
	n.z_index = _z(spec)
	if not c.saved.is_empty(): n.restore(c.saved, main.clock - c.since)
	area.add_child(n)
	c.node = n
	if spec.has("fades"): area.town.fade_with(str(spec.fades), n)

# ---------------------------------------------------------------- 头一回走近，他先开口
## 居民里写了 hail 的（hail_unless = 有了这个旗子就不说了，话过时了）：她头一回走到跟前，他转过来说一句（world.json 的 words），接着做自己的事。一辈子只说一回，记在 opened 的 hail_名字
const HAIL_NEAR := 64.0
const HAIL_SEC := 3.0
var _hailing := {}                    # {n 谁, till 到几点, face 原来朝哪}

func _hail() -> void:
	if not _hailing.is_empty():
		var n: Variant = _hailing.n
		if not is_instance_valid(n) or n.is_queued_for_deletion(): _hailing = {}
		elif main.clock >= float(_hailing.till):
			n.led = {}
			n.facing = int(_hailing.face)
			_hailing = {}
		return
	var p: CharacterBody2D = main.player
	if main.busy or p == null or p.state != "ground" or p.look.has_method("disguised") and p.look.disguised() or is_instance_valid(main.air) and float(main.air.hush) >= 0.6: return
	for n: Variant in main.residents:
		if not is_instance_valid(n) or n.is_queued_for_deletion() or not n.spec.has("hail") or not n.led.is_empty() or main.flag(str(n.spec.get("hail_unless", ""))): continue
		var d: Vector2 = p.feet() - n.position
		if absf(d.x) > HAIL_NEAR or absf(d.y) > 16.0 or main.flag("hail_" + str(n.spec.hail)) or not is_instance_valid(law.pickings): continue
		_hailing = {"n": n, "till": main.clock + HAIL_SEC, "face": n.facing}
		n.lead(str(n.spec.get("base", "idle")), 1 if d.x > 0.0 else -1)
		law.pickings.say(n, main.word(str(n.spec.hail)))
		main.open_up("hail_" + str(n.spec.hail))
		return

## 人画在第几层：屋里的人在前墙后面
func _z(spec: Dictionary) -> int:
	var area: Node2D = main.area
	if area.town == null: return area.chen_z - 1
	return area.chen_z - int(area.town.Z.player) + int(area.town.Z.in_folk if spec.has("house") else area.town.Z.out_folk)
