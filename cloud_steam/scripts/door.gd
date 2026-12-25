extends Node2D
## 门。她先伸触手搭上门，门才开；她挤进门洞，前墙从这个门洞开始往四边让开。出来：墙合到只剩门洞，她在门边露半张脸，挤出来，走开以后门自己合上。
## 只有新画面有，town.gd 建一个。图和数都在 data/doors.json、art/newlook/doors.png（../云/tools/sand_town/门/装门.py 出的），缺一样就不建，进屋照旧整面墙淡掉。
##
## 每栋房子三个数，都是 0～1，一格一格往目标走，所以走到一半反着按也不会跳：
##   hush 墙前面的人和东西没了几成。先没干净了洞才开始长，洞缩回门洞那么大了才回来：洞敞着的时候前面一定没有人
##   open 洞长到几成       dim 屋外压暗、镜头往屋里收了几成（indoor.gd、town.lean）
## 她被定住 FREE 秒，过了就能走，后面的画面自己放完。定住的时候反着按了，记着，一能动就照办。
## 她的样子：外形里有 door_pose(pose, k) 就交给它（见 _pose），没有就拿蜷起来的那几格压窄，再借爬梯子那格举着的触手。

const DATA := "res://data/doors.json"
const PICS := "res://art/newlook/doors.png"
const HUSH := 0.22
const GROW := 0.56
const SHRINK := 0.54
const DIM := 0.78
const FREE := 0.5
const LEAVE := 0.16                 # 挤出来以后，从缩着到站直
const TALL := [64.0, 57.0, 46.0]     # 穿大衣的主角站直、缩一档、缩两档各多高，洞要这么高才放得下（../云/tools/sand_town/门/切掉多少.py 量的）
const WIDE := 28.0                  # 她缩到最小多宽
const NONE := 0.002                 # 小于这个就是整面墙
const PUSH := {"木": [[0.08, 0], [0.12, 1], [0.17, 2], [0.21, 3], [0.27, 4]], "帘": [[0.06, 0], [0.1, 1], [0.17, 2], [0.23, 3]]}      # [几秒, 第几格]
const BACK := {"木": [[0.0, 4], [0.3, 3], [0.46, 2], [0.58, 1], [0.66, 0], [0.74, 1], [0.86, 0]], "帘": [[0.0, 3], [0.12, 4], [0.22, 5], [0.36, 6], [0.54, 7], [0.72, 6], [0.86, 0]]}      # 自己合上：越来越快，磕一下；帘子多晃两下

var town: Node2D
var book: Dictionary = {}
var pics: Texture2D
var act := {}                       # 正在进出：{id, h, way, dir 1 进 / -1 出, t, next 反着按了, free 放开了}
var _arm := Node2D.new()
var _arm_down := 0                  # 举着的触手往下挪几像素
var _z := 0                         # 她平时在第几层

static func ready_in(main: Node) -> bool:
	return main.newlook and FileAccess.file_exists(DATA) and ResourceLoader.exists(PICS)

func build(t: Node2D) -> void:
	town = t
	name = "Door"
	set_meta("order", 1 << 30)       # town 按这个号排先后
	process_physics_priority = 50    # 等主角这一帧走完再摆姿势
	book = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	pics = load(PICS)
	_arm.draw.connect(_draw_arm)
	_arm.hide()
	add_child(_arm)
	for id in town.houses:
		var q: Dictionary = book.houses.get(town.real(id), {})
		if q.is_empty(): continue
		var h: Dictionary = town.houses[id]
		var at: Vector2 = town.area.v(h.spec.at)
		var ways := []
		for d in q.doors:
			ways.append({"i": ways.size(), "d": d, "hole": _rect(d.hole, at), "x": at.x + (float(d.hole[0]) + float(d.hole[2])) * 0.5, "f": 0, "t": 9.0, "push": false, "shade": null})
		h.way = {"at": at, "box": _rect(q.box, at), "doors": ways, "from": ways[0].hole if ways else _rect(q.box, at), "was": false, "cut": null, "edge": null, "last": Rect2()}

static func _rect(a: Array, at: Vector2) -> Rect2:
	return Rect2(at + Vector2(a[0], a[1]), Vector2(a[2] - a[0], a[3] - a[1]))

# ---------------------------------------------------------------- 按了键
## town.enter / leave 叫的。她不在门口（自测直接叫的、别的办法进去的）就只有墙，没有动作
func begin(id: String, dir: int) -> void:
	var p: CharacterBody2D = town.area.main.player
	var h: Dictionary = town.houses[id]
	if not h.has("way") or p.carried or p.state != "ground": return
	var way := {}
	for w in h.way.doors: if absf(p.position.x - w.x) <= 24.0 and absf(p.feet().y - w.hole.end.y) < 14.0: way = w
	if way.is_empty(): return
	var had := not act.is_empty()
	if had: _straight()
	act = {"id": id, "h": h, "way": way, "dir": dir, "t": 0.0, "next": false, "free": false, "i": 0, "step": 0.0}      # i = 她缩到第几档，step = 上一次换档的时候
	if not had: _z = p.z_index
	p.frozen = true
	p.velocity.x = 0.0
	p.wind = 0.0                         # 刚按了跳、还蹲着没离地：这一跳不算了，不然会在门洞里蹦起来
	p.buffer_t = 0.0
	p.back = {}
	if h.open <= NONE or h.open >= 1.0:
		for c in town._all(id): c.way.from = c.way.doors[way.i].hole

## 正从这栋挤出来、人还在墙后面：look_hero.gd 问的，屋顶矮的（凉了的窑）还不能站直
func leaving(id: String) -> bool:
	return not act.is_empty() and act.dir < 0 and not act.free and act.id == id

## 站直，不管她了
func _drop() -> void:
	if act.is_empty(): return
	_straight()
	var p: CharacterBody2D = town.area.main.player
	if not act.free and not p.carried and not town.area.main.busy: p.frozen = false
	act = {}

func _straight() -> void:
	var p: CharacterBody2D = town.area.main.player
	p.z_index = _z
	_arm.hide()
	if p.look == null: return
	p.look.scale = Vector2.ONE
	p.look.position.x = 0.0
	p.look.modulate = Color.WHITE
	if p.look.has_method("door_pose"): p.look.door_pose("", 0.0)

# ---------------------------------------------------------------- 墙。town.tick 每帧叫
static func ease_(k: float) -> float:
	return lerpf(k, smoothstep(0.0, 1.0, k), 0.5)

## 洞长到几成 → 四条边走了几成。越大越慢，露出来的面积才匀
static func grown(open: float) -> float:
	return sqrt(1.0 + 3.0 * ease_(open)) - 1.0

func hole(h: Dictionary) -> Rect2:
	var r := grown(h.open)
	var a: Rect2 = h.way.from
	var b: Rect2 = h.way.box
	var p := a.position.lerp(b.position, r).round()
	return Rect2(p, a.end.lerp(b.end, r).round() - p)

func still(h: Dictionary) -> bool:
	return h.dim == 0.0 and h.hush == 0.0 and h.open == 0.0 and h.way.doors.all(func(w: Dictionary) -> bool: return w.t > 1.0 and not w.push)

func step(h: Dictionary, dt: float) -> void:
	var on: bool = h.inside
	var w: Dictionary = h.way
	var hush: float = h.hush
	var was := [h.open, w.doors.map(func(d: Dictionary) -> int: return d.f)]
	if on != w.was:
		w.was = on
		if act.is_empty() and (h.open <= NONE or h.open >= 1.0): w.from = _around(h)
	h.dim = move_toward(h.dim, float(on), dt / DIM)
	if on:
		h.hush = move_toward(h.hush, 1.0, dt / HUSH)
		if h.hush >= 1.0: h.open = move_toward(h.open, 1.0, dt / GROW)
	else:
		h.open = move_toward(h.open, 0.0, dt / SHRINK)
		if h.open < 0.1: h.hush = move_toward(h.hush, 0.0, dt / HUSH)
		if h.hush > 0.0 or h.dim > 0.0: h.open = maxf(h.open, NONE * 0.5)      # open 归零 = 全都还原了，别处都认这个
	for d in w.doors: _swing(h, d, dt)
	if h.hush != hush:                   # 没变就不碰：别处也在管它们的淡入淡出
		var a := 1.0 - smoothstep(0.0, 1.0, h.hush)
		for n in h.walls:
			if n != h.front: town._fade(n, a)
	if was == [h.open, w.doors.map(func(d: Dictionary) -> int: return d.f)]: return
	if h.spec.get("inner", false): _show_inner(h)
	elif h.front: _cut(h)

## 不是从门进出的（地窖的梯子、上屋顶）：洞从她身上那一点开始，也收到那一点
func _around(h: Dictionary) -> Rect2:
	var p: Vector2 = town.area.main.player.feet() + Vector2(0, -20)
	var b: Rect2 = h.way.box
	return Rect2(p.clamp(b.position, b.end - Vector2(2, 2)).round(), Vector2(2, 2))

## 这扇门这会儿在第几格
func _swing(h: Dictionary, w: Dictionary, dt: float) -> void:
	if not w.d.has("kind"): return
	var mine: bool = not act.is_empty() and town.real(act.id) == town.real(str(h.spec.id)) and w.i == act.way.i
	var push: bool = mine or h.open > NONE and h.way.from == w.hole
	var table: Array = (PUSH if push else BACK)[w.d.kind]
	if push != w.push:
		w.push = push
		w.t = 0.0
		if push and w.f > 0: w.t = table[1][0]
		for q in table:
			if q[1] == w.f and w.f > 0:
				w.t = q[0]
				break
		if not push and w.f in [1, 2] and w.d.kind == "帘": w.t = 0.54
	w.t += dt
	for q in table:
		if w.t >= q[0]: w.f = q[1]

## 前墙挖掉洞。墙那张精灵自己画洞上面那条，剩下三条和门扇画在它的孩子上，材质跟着它，光就一样
func _cut(h: Dictionary) -> void:
	var f: Sprite2D = h.front
	var w: Dictionary = h.way
	if w.cut == null or not is_instance_valid(w.cut): _dress(h)
	f.modulate.a = 1.0
	f.visible = h.open < 1.0
	if not f.visible: return
	var size := f.texture.get_size()
	var part: bool = h.open > NONE
	var q := Rect2()
	if part:
		q = hole(h)
		q.position -= f.position
		q = q.intersection(Rect2(Vector2.ZERO, size))
	f.region_enabled = part
	f.region_rect = Rect2(0, 0, size.x, q.position.y)
	f.offset = Vector2.ZERO
	f.set_meta("hole", Vector4(q.position.x, q.position.y, q.end.x, q.end.y))
	w.last = q
	w.cut.queue_redraw()
	w.edge.visible = part
	if part:
		var m: ShaderMaterial = w.edge.material
		w.edge.position = q.position - Vector2(3, 4)
		w.edge.size = q.size + Vector2(6, 4)
		m.set_shader_parameter("corner", w.edge.position)
		m.set_shader_parameter("hole", f.get_meta("hole"))
		var mats: Variant = town.area.main.air.get("mats")
		var tint: Variant = mats.world.get_shader_parameter("lit") if mats is Dictionary and mats.has("world") else null
		if tint is Vector3: m.set_shader_parameter("tint", tint)
	var r := grown(h.open)
	for d in w.doors:
		if d.shade: d.shade.modulate.a = clampf(1.0 - r * 6.0, 0.0, 1.0)

## 前墙到了：挂上门扇、边、门洞里的暗。前墙放掉的时候它们跟着没
func _dress(h: Dictionary) -> void:
	var f: Sprite2D = h.front
	var cut := Node2D.new()
	cut.use_parent_material = true
	cut.draw.connect(_draw_cut.bind(cut, h))
	f.add_child(cut)
	h.way.cut = cut
	var edge := ColorRect.new()
	edge.mouse_filter = Control.MOUSE_FILTER_IGNORE
	edge.material = ShaderMaterial.new()
	edge.material.shader = preload("res://scripts/door_edge.gdshader")
	edge.material.set_shader_parameter("wall", f.texture)
	edge.hide()
	f.add_child(edge)
	h.way.edge = edge
	for d in h.way.doors:
		if not d.d.has("shade"): continue
		var s := Sprite2D.new()
		s.texture = pics
		s.region_enabled = true
		s.region_rect = Rect2(d.d.shade[0], d.d.shade[1], d.d.shade[2], d.d.shade[3])
		s.centered = false
		s.z_as_relative = false
		s.z_index = town._z0 + int(town.Z.in_prop)
		s.position = Vector2(d.d.shade_at[0], d.d.shade_at[1])
		f.add_child(s)
		d.shade = s

func _draw_cut(cut: Node2D, h: Dictionary) -> void:
	var f: Sprite2D = cut.get_parent()
	var q: Rect2 = h.way.last
	var size := f.texture.get_size()
	if h.open > NONE:
		for r in [Rect2(0, q.position.y, q.position.x, q.size.y), Rect2(q.end.x, q.position.y, size.x - q.end.x, q.size.y), Rect2(0, q.end.y, size.x, size.y - q.end.y)]:
			if r.size.x > 0.0 and r.size.y > 0.0: cut.draw_texture_rect_region(f.texture, r, r)
	for w in h.way.doors:
		if not w.d.has("kind"): continue
		var c: Array = w.d.cell
		var to := Rect2(w.d.at[0], w.d.at[1], c[2], c[3])
		var from := Vector2(c[0] + c[2] * w.f, c[1])
		var early: bool = h.way.from == w.hole and grown(h.open) < 0.1      # 刚开始长的时候门扇还盖在洞前面
		for r in ([to] if early or h.open <= NONE else minus(to, q)): cut.draw_texture_rect_region(pics, r, Rect2(from + r.position - to.position, r.size))

## a 去掉 b 剩下的几块
static func minus(a: Rect2, b: Rect2) -> Array:
	var c := a.intersection(b)
	if c.size.x <= 0.0 or c.size.y <= 0.0: return [a]
	return [Rect2(a.position, Vector2(a.size.x, c.position.y - a.position.y)), Rect2(a.position.x, c.position.y, c.position.x - a.position.x, c.size.y),
		Rect2(c.end.x, c.position.y, a.end.x - c.end.x, c.size.y), Rect2(a.position.x, c.end.y, a.size.x, a.end.y - c.end.y)].filter(func(r: Rect2) -> bool: return r.size.x > 0.0 and r.size.y > 0.0)

## 凉沟那四间，屋外画在崖上：屋里那张照着洞一点点露出来，里头的东西等洞大了再淡进来
func _show_inner(h: Dictionary) -> void:
	var q := hole(h)
	var r := grown(h.open)
	for n in h.inner:
		if n != h.room and n != h.front:
			town._fade(n, smoothstep(0.35, 0.75, r))
			continue
		n.modulate.a = 1.0
		n.visible = h.open > NONE
		n.region_enabled = h.open < 1.0
		var c := Rect2(q.position - n.position, q.size).intersection(Rect2(Vector2.ZERO, n.texture.get_size()))
		n.region_rect = c
		n.offset = c.position if n.region_enabled else Vector2.ZERO

func reset(h: Dictionary) -> void:
	h.dim = 0.0
	h.hush = 0.0
	if not h.has("way"): return
	if not act.is_empty() and is_same(act.h, h): _drop()
	h.way.was = false
	h.way.cut = null
	h.way.edge = null
	for d in h.way.doors: d.merge({"f": 0, "t": 9.0, "push": false, "shade": null}, true)

# ---------------------------------------------------------------- 她
## 定住的时候反着按了：记着。town.tick 叫的，赶在主角这一帧前面，自测的假按键才读得到
func hear(p: CharacterBody2D) -> void:
	if act.is_empty() or act.free or act.t <= 0.1: return
	if p._tapped("down") if act.dir > 0 else p._tapped("up") or p._tapped("interact"): act.next = not act.next

func _exit_tree() -> void:
	if not act.is_empty() and is_instance_valid(town.area.main.player): _drop()

func _physics_process(dt: float) -> void:
	if act.is_empty(): return
	var p: CharacterBody2D = town.area.main.player
	if p.carried or p.stun > 0.0 or town.area.main.busy or p.look == null or not town.houses.has(act.id):
		_drop()
		return
	act.t += dt
	var t: float = act.t
	if not act.free:
		p.position.x = move_toward(p.position.x, act.way.x, 90.0 * dt)
		if t >= FREE:
			act.free = true
			p.frozen = false
			if act.next:
				if act.dir > 0: town.leave(act.id)
				else: town.enter(act.id)
				return
	elif p.axis() != 0 or p.state != "ground" or p.locked:
		if act.dir > 0 or absf(p.position.x - act.way.x) > 16.0 or p.state != "ground" or p.locked or t > 1.1:
			_drop()                      # 出来的走开了，门这才合
			return
		_straight()
		return
	if act.dir > 0: _go_in(p, t)
	else: _go_out(p, t)

## 洞有多宽，她就撑到多宽
func _room() -> float:
	var door: float = act.way.hole.size.x
	var q := hole(act.h)
	var w := q.size.x
	if _coat():                          # 门开在屋子边上的，洞往两边长得不一样宽：照窄的那边算
		if act.h.open >= 1.0: return 64.0
		var x: float = town.area.main.player.position.x
		w = minf(w, 2.0 * maxf(door * 0.5, minf(x - q.position.x, q.end.x - x)))
	return minf(door - 1.0 + (w - door) * 0.8, 64.0)

func _fold(wide: float) -> int:
	var i := 3 if wide < 36.0 else 2 if wide < 44.0 else 1 if wide < 54.0 else 0
	if not _coat() or act.h.open >= 1.0: return i
	var q := hole(act.h)                 # 洞够宽了还不够高，帽子会被门楣切平：矮多少就缩多少
	var high: float = town.area.main.player.feet().y - q.position.y
	return maxi(i, 3 if high < TALL[2] else 2 if high < TALL[1] else 1 if high < TALL[0] else 0)

## 外形自己会画挤门洞的样子（穿大衣的主角）
func _coat() -> bool:
	return town.area.main.player.look.has_method("door_pose")

func _go_in(p: CharacterBody2D, t: float) -> void:
	if t < HUSH and _coat():             # 触手搭上门沿推一把，收回来，一档一档缩下去，再进门洞
		var i := 0 if t < 0.1 else 1 if t < 0.16 else 2
		_pose(p, "touch" if i == 0 and act.way.d.has("kind") else "fold", i, 64.0 - 10.0 * i, clampf(t / HUSH, 0.0, 1.0))
		return
	if t < HUSH:                         # 触手搭上门沿，推
		_pose(p, "touch" if act.way.d.has("kind") else "fold", 1 if t < 0.1 else 2, 64.0, clampf(t / HUSH, 0.0, 1.0))
		return
	var wide := _room()
	if act.free and wide >= 60.0 and _fold(wide) == 0 and (act.i == 0 or not _coat()):
		_drop()
		return
	p.z_index = _behind()
	var i := _fold(wide)
	if _coat():                          # 洞长得快，她还是一档一档直起来
		i = maxi(i, 3 - int((t - HUSH) / 0.07))
		if i < act.i: i = act.i - 1 if t - act.step >= 0.07 else act.i
		if i != act.i: act.step = t
	act.i = i
	_pose(p, "fold", act.i, wide, smoothstep(0.0, 1.0, grown(act.h.open) * 1.4))

func _go_out(p: CharacterBody2D, t: float) -> void:
	if act.free:                         # 挤出来了，站直；她还在门口，门就先别合
		p.z_index = _z
		var k := (t - FREE) / LEAVE
		if k < 1.0: _pose(p, "out", mini(2 if k < 0.5 else 1, act.i if _coat() else 3), 64.0, 1.0)
		else: _straight()
		if t > 1.1: _drop()
		return
	p.z_index = _behind()
	var wide := _room()
	var slow := 1 if t < 0.1 else 2 if t < 0.2 else 3
	act.i = _fold(wide) if _coat() else mini(_fold(wide), slow)
	_pose(p, "fold", act.i, wide, smoothstep(0.0, 1.0, grown(act.h.open) * 1.4))
	var side := roundf(9.0 * ease_(clampf((t - 0.34) / 0.1, 0.0, 1.0)) - 5.0 * smoothstep(0.45, 0.5, t))      # 门边露半张脸，再往中间挪
	if _coat():                          # 帽子大衣是直的，露半边就像被门框切了一刀：只在洞里挪
		var q := hole(act.h)
		side = minf(side, maxf(0.0, floorf((q.end.x - p.position.x if p.facing > 0 else p.position.x - q.position.x) - WIDE * 0.5)))
	p.look.position.x += signf(p.facing) * side

## 墙后面，屋里的人那一层
func _behind() -> int:
	return _z - int(town.Z.player) + int(town.Z.in_folk)

## pose：touch 触手搭着门 / fold 缩着在门洞里 / out 刚挤出来 / "" 完了。i 缩到第几格（0 站直 3 最小），wide 最宽多少，k 0～1
## 外形自己会画的（大衣版）：door_pose(pose, k, i, wide)，返回 true 就不用这边压
func _pose(p: CharacterBody2D, pose: String, i: int, wide: float, k: float) -> void:
	var look: Node2D = p.look
	look.modulate = Color.WHITE if pose != "fold" or p.z_index == _z else Color.WHITE * lerpf(0.74, 1.0, k)
	look.modulate.a = 1.0
	look.position.x = 0.0
	_arm.hide()
	if look.has_method("door_pose") and look.door_pose(pose, k, i, wide): return
	if not look.has_method("_play") or not look.get("_anims") is Dictionary or not look._anims.has("curl"): return
	look._play("curl" if i > 0 else "idle", i)
	var b: Array = book.body[i]          # 这一格 [宽, 高, 正中离脚心多远]
	var sx := minf(1.0, wide / float(b[0]))
	var tall := float(b[1]) if sx >= 1.0 else maxf(minf(37.0, float(b[1]) * pow(1.0 / sx, 0.72)), float(b[1]) * minf(1.0, sx + 0.12))
	look.scale = Vector2(sx, tall / float(b[1]))
	look.position.x = roundf(float(b[2]) * p.facing * (1.0 - sx))
	if pose == "touch":
		_arm_down = 15 - mini(2, int(act.t / 0.08))
		_arm.show()
		_arm.z_index = _z + 1
		_arm.material = look._spr.material
		_arm.scale = Vector2(p.facing, 1)
		_arm.position = p.position + look.position + Vector2(-look._foot.x if p.facing > 0 else look._foot.x + 1, _arm_down - look._foot.y)
		_arm.queue_redraw()

## 爬梯子第 3 格里举着的那条
func _draw_arm() -> void:
	var look: Node2D = town.area.main.player.look
	if look == null or not look.get("_anims") is Dictionary: return
	var c: Rect2i = look._cell(int(look._anims.climb.frames[3]))
	for r in [Rect2(0, 0, 96, 12), Rect2(59, 12, 37, 32)]: _arm.draw_texture_rect_region(look.SHEET, r, Rect2(Vector2(c.position) + r.position, r.size))
