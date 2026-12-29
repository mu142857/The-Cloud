extends Node2D
## 门。她先伸触手搭上门，门才开；她挤进门洞，整面前墙从门边往外淡掉，门边先走、远处后走。出来：她先在门洞里缩好，墙从她背后盖回来，她站直，走开以后门自己合上。
## 她自己任何一刻都是实的：从头到尾画在前墙前面。屋外跟着墙一起暗，墙没了几成就暗几成（indoor.gd 读 shown）。
## 只有新画面有，town.gd 建一个。图和数都在 data/doors.json、art/newlook/doors.png（../云/tools/sand_town/门/装门.py 出的），缺一样就不建，进屋照旧整面墙淡掉。
##
## 每栋房子三个数，都是 0～1，一格一格往目标走，所以走到一半反着按也不会跳：
##   hush 墙前面的人没了几成。先没干净了墙才开始淡，墙快盖回来了才回来：墙敞着的时候前面一定没有人
##        挂在墙上、立在墙根的东西和影子不看它，跟着自己那一块墙走（_strip），不会墙还在、东西先没
##   open 墙淡到几成       dim 镜头往屋里收了几成（town.lean）
## 算出来的：shown 前墙一共没了几成
## 她被定住 FREE 秒，过了就能走，后面的画面自己放完。定住的时候反着按了，记着，一能动就照办。
## 她的样子：外形里有 door_pose 就交给它（大衣版：告诉它门洞顶多高，它自己弯腰弯到放得下，见 _coat_in），没有就拿蜷起来的那几格压窄，再借爬梯子那格举着的触手。

const DATA := "res://planets/data/doors.json"
const PICS := "res://planets/art/newlook/doors.png"
const SOUND := "res://planets/data/door_sound.json"
const HUSH := 0.22
const GROW := 0.56
const SHRINK := 0.54
const DIM := 0.78
const FREE := 0.5
const BAND := 0.3                   # 一格墙从全在到全没，占整段的几成。和 door_part.gdshaderinc 的一样
const LEAF := 0.2                   # 门扇、帘子等她挤过去了才淡
const AIRY := {"sand_yaopo/peng": 2.0}      # 坯棚大半是空的，数点数出来的比墙真没了的多两成，手动压：没了几成 = 数出来的平方
const GRID := 12.0                  # 前墙切成多大的格子，每个角各有各的透明度
const LEAVE := 0.16                 # 挤出来以后，从缩着到站直
const BEND := 0.034                 # 弯下去一格要多久（两帧），和 look_hero.gd 一样
const HIGH := 999.0                 # 头顶上没东西
const NONE := 0.002                 # 小于这个就是整面墙
const PUSH := {"木": [[0.08, 0], [0.12, 1], [0.17, 2], [0.21, 3], [0.27, 4]], "帘": [[0.06, 0], [0.1, 1], [0.17, 2], [0.23, 3]]}      # [几秒, 第几格]
const BACK := {"木": [[0.0, 4], [0.3, 3], [0.46, 2], [0.58, 1], [0.66, 0], [0.74, 1], [0.86, 0]], "帘": [[0.0, 3], [0.12, 4], [0.22, 5], [0.36, 6], [0.54, 7], [0.72, 6], [0.86, 0]]}      # 自己合上：越来越快，磕一下；帘子多晃两下
# 门带的那一下风：[到第几格的时候, 多重, 门槛扬几粒土]。推开往门里吸一点，合上往外推；木门磕上最重，帘子是落下来
const SUCK := {"木": [2, -0.35, 2], "帘": [1, -0.25, 0]}
const SLAM := {"木": [0, 1.0, 9], "帘": [5, 0.7, 4]}
const FRIEND := {"sand_huaishu/gang": "door_gang", "sand_qu_x2/tao": "door_tao", "sand_zhenxi/che": "door_che"}      # 熟人家的木门：旗子由 day.gd 立，没立就和别的木门一样
const NEAR := 46.0                  # 离门多远开始推
const PASSED := 28.0                # 走过去多远才合
const SOFT := 0.3                   # 只是走过去带开的：声音、风、扬的土剩几成
const SETTLED := 0.74               # 磕过这一下以后再弹回来的那格不算

var town: Node2D
var book: Dictionary = {}
var pics: Texture2D
var says: Dictionary = {}              # 门声，见 data/door_sound.json
var act := {}                       # 正在进出：{id, h, way, dir 1 进 / -1 出, t, next 反着按了, free 放开了}
var _arm := Node2D.new()
var _arm_down := 0                  # 举着的触手往下挪几像素

static func ready_in(main: Node) -> bool:
	return main.newlook and FileAccess.file_exists(DATA) and ResourceLoader.exists(PICS)

func build(t: Node2D) -> void:
	town = t
	name = "Door"
	set_meta("order", 1 << 30)       # town 按这个号排先后
	process_physics_priority = 50    # 等主角这一帧走完再摆姿势
	book = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	says = JSON.parse_string(FileAccess.get_file_as_string(SOUND))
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
		h.way = {"at": at, "box": _rect(q.box, at), "doors": ways, "from": ways[0].hole if ways else _rect(q.box, at), "was": false, "cut": null, "nets": {}}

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
	if not act.is_empty(): _straight()
	act = {"id": id, "h": h, "way": way, "dir": dir, "t": 0.0, "next": false, "free": false}
	p.frozen = true
	p.velocity.x = 0.0
	p.wind = 0.0                         # 刚按了跳、还蹲着没离地：这一跳不算了，不然会在门洞里蹦起来
	p.buffer_t = 0.0
	p.back = {}
	if h.open <= NONE or h.open >= 1.0:
		for c in town._all(id): c.way.from = c.way.doors[way.i].hole

## 正钻进这栋、墙还没让开多少：look_hero.gd 问的，窑里要过了门才摊平
func entering(id: String) -> bool:
	return not act.is_empty() and act.dir > 0 and act.id == id and act.h.open < 0.6

## 正从这栋出来、还没走出门洞：look_hero.gd 问的，屋顶矮的还得坐低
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
	_arm.hide()
	if p.look == null: return
	p.look.scale = Vector2.ONE
	p.look.position.x = 0.0
	if p.look.has_method("door_pose"): p.look.door_pose("", 0.0)

# ---------------------------------------------------------------- 墙。town.tick 每帧叫
static func ease_(k: float) -> float:
	return lerpf(k, smoothstep(0.0, 1.0, k), 0.5)

## 刚开始那一下的快慢：门洞里的暗、她身上的暗跟它走
static func grown(open: float) -> float:
	return sqrt(1.0 + 3.0 * ease_(open)) - 1.0

## 淡到哪了：0 = 整面墙，1 + BAND = 全没了
static func front(h: Dictionary) -> float:
	return 0.0 if h.open <= NONE else ease_(h.open) * (1.0 + BAND)

## p 离门洞多远。上下算远一点
static func _off(p: Vector2, a: Rect2) -> float:
	return Vector2(maxf(maxf(a.position.x - p.x, p.x - a.end.x), 0.0), maxf(maxf(a.position.y - p.y, p.y - a.end.y), 0.0) * 1.15).length()

## 前墙上离门洞最远的那个角多远
static func reach(h: Dictionary) -> float:
	var b: Rect2 = h.way.box
	var out := 1.0
	for c in [b.position, b.end, Vector2(b.position.x, b.end.y), Vector2(b.end.x, b.position.y)]: out = maxf(out, _off(c, h.way.from))
	return out

## 离门洞 far（0～1）的墙没了几成
static func gone(far: float, f: float) -> float:
	return smoothstep(0.0, 1.0, (f - far) / BAND)

## 她这会儿有多大地方：门洞，加上四周已经差不多没墙了的
func hole(h: Dictionary) -> Rect2:
	var a: Rect2 = h.way.from
	if h.open >= 1.0: return a.merge(h.way.box)
	return a.merge(a.grow(roundf(maxf(0.0, (front(h) - BAND * 0.6) * reach(h)))).intersection(h.way.box))

## 门口挂的是帘子：她从跟前走过去、跑过去也掀起来，站住不掀。木门不动，除了熟人家的（FRIEND，旗子立了才算）：
## 离得远一点就开始推，她跑到门口刚好推到底；在门口站住就一直开着，走开了才合上
func _brush(h: Dictionary, w: Dictionary) -> bool:
	if h.inside or not act.is_empty(): return false
	var p: CharacterBody2D = town.area.main.player
	if p.carried or p.state != "ground" or absf(p.feet().y - w.hole.end.y) >= 14.0: return false
	var off: float = p.position.x - w.x
	if w.d.kind != "帘":
		if absf(off) >= NEAR or not town.area.main.flag(FRIEND.get(town.real(str(h.spec.id)), "")): return false
		if absf(p.velocity.x) <= 15.0: return w.push and absf(off) < PASSED
		var by := off * signf(p.velocity.x)
		return by > -NEAR and by < PASSED
	if absf(p.velocity.x) <= 15.0: return false
	var past: float = off * signf(p.velocity.x)
	return past > -14.0 and past < 28.0      # 走过去一截才放：在她正后头落的话，全让她挡住了

func still(h: Dictionary) -> bool:
	return h.dim == 0.0 and h.hush == 0.0 and h.open == 0.0 and h.way.doors.all(func(w: Dictionary) -> bool: return w.t > 1.0 and not w.push and not w.get("guest", false))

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
			if n != h.front and not _stuck(n): town._fade(n, a)
	if was == [h.open, w.doors.map(func(d: Dictionary) -> int: return d.f)]: return
	if h.spec.get("inner", false): _show_inner(h)
	elif h.front: _cut(h)
	else: h.shown = _share(h)            # 前墙的图还没到
	_strip(h)

## 不是从门进出的（地窖的梯子、上屋顶）：洞从她身上那一点开始，也收到那一点
func _around(h: Dictionary) -> Rect2:
	var p: Vector2 = town.area.main.player.feet() + Vector2(0, -20)
	var b: Rect2 = h.way.box
	return Rect2(p.clamp(b.position, b.end - Vector2(2, 2)).round(), Vector2(2, 2))

## 这扇门这会儿在第几格。guest = 别人正从这儿过（noodle.gd 的老瘪），门也推开
func _swing(h: Dictionary, w: Dictionary, dt: float) -> void:
	if not w.d.has("kind"): return
	var mine: bool = not act.is_empty() and town.real(act.id) == town.real(str(h.spec.id)) and w.i == act.way.i
	var real_: bool = mine or w.get("guest", false) or h.open > NONE and h.way.from == w.hole      # 真有人进出
	var push: bool = real_ or _brush(h, w)
	if real_: w.soft = false
	elif push and not w.push: w.soft = w.d.kind != "帘"
	var table: Array = (PUSH if push else BACK)[w.d.kind]
	var was: int = w.f
	if push != w.push:
		w.push = push
		w.t = 0.0
		if not push: w.hard = clampf(float(w.f) / float(table[0][1]), 0.0, 1.0) * (SOFT if w.get("soft", false) else 1.0)      # 只推开一半又合上的，磕得轻
		if push: _voice(h, w, "推", SOFT if w.get("soft", false) else 1.0)
		else: _quiet(w)
		if push and w.f > 0: w.t = table[1][0]
		for q in table:
			if q[1] == w.f and w.f > 0:
				w.t = q[0]
				break
		if not push and w.f in [1, 2] and w.d.kind == "帘": w.t = 0.54
	w.t += dt
	for q in table:
		if w.t >= q[0]: w.f = q[1]
	var k: Array = (SUCK if push else SLAM)[w.d.kind]
	if w.f != was and w.f == k[0] and (was < w.f if push else w.t < SETTLED):
		_stir(w.hole, k[1] * ((SOFT if w.get("soft", false) else 1.0) if push else float(w.get("hard", 1.0))), 0 if push and w.get("soft", false) else k[2])
		if not push: _voice(h, w, "合", float(w.get("hard", 1.0)))

## 门边上吊着的推一下，门槛扬几粒土。她、别人推的都一样
func _stir(hole_: Rect2, power: float, dust: int) -> void:
	for h in town.area.hangs: h.gust(hole_, power)
	if is_instance_valid(town.area.underfoot): town.area.underfoot.sill(hole_, ceili(dust * absf(power)) if power > 0.0 else dust, 12.0 + 16.0 * absf(power))

## 门的声音：推 / 合。hard 磕得多重 0～1，推一半又合上就轻。离得远的轻，再远听不见
func _voice(h: Dictionary, w: Dictionary, what: String, hard: float) -> void:
	var sort := str(says["别的"].get(town.real(str(h.spec.id)), w.d.kind))
	if DisplayServer.get_name() == "headless" or not says.has(sort) or hard < 0.05: return
	var q: Array = says[sort][what]
	var path := "res://planets/audio/sfx/%s.wav" % q[0]
	var far: float = town.area.main.player.feet().distance_to(Vector2(w.hole.get_center().x, w.hole.end.y)) / float(says["远"])
	if far >= 1.0 or not ResourceLoader.exists(path): return
	var a := AudioStreamPlayer.new()
	a.stream = load(path)
	a.volume_db = float(says["大小"]) + float(q[1]) + linear_to_db(hard * (1.0 - far * far))
	a.pitch_scale = float(q[2]) * randf_range(0.95, 1.05)
	add_child(a)
	a.play()
	a.finished.connect(a.queue_free)
	if what == "推": w.creak = a

## 还没推到底就松手：吱呀声跟着收掉，不硬切
func _quiet(w: Dictionary) -> void:
	var a = w.get("creak")
	w.creak = null
	if not is_instance_valid(a) or not a.playing: return
	create_tween().tween_property(a, "volume_db", -60.0, 0.25)

## 一张图切成格子，每个角记着什么时候轮到它。门洞的四条边正好落在格子线上。图、门洞没变就只切一次
func _net(h: Dictionary, s: Sprite2D) -> Dictionary:
	var a: Rect2 = h.way.from
	var old: Dictionary = h.way.nets.get(s, {})
	if not old.is_empty() and old.of == a and old.at == s.position: return old
	var size := s.texture.get_size()
	var door := Rect2(a.position - s.position, a.size)
	var xs := _lines(size.x, door.position.x, door.end.x)
	var ys := _lines(size.y, door.position.y, door.end.y)
	var far := reach(h)
	var most := 1.0 if s != h.front and h.walls.has(s) else INF      # 墙上的东西伸到屋子外头去的那截，和墙的最远处一起没
	var n := {"of": a, "at": s.position, "points": PackedVector2Array(), "uv": PackedVector2Array(), "far": PackedFloat32Array(), "all": PackedInt32Array(), "wall": PackedInt32Array()}
	for j in ys.size():
		for i in xs.size():
			var p := Vector2(xs[i], ys[j])
			n.points.append(p)
			n.uv.append(p / size)
			n.far.append(minf(_off(p + s.position, a) / far, most))
			if i == 0 or j == 0: continue
			var k := j * xs.size() + i
			var q := [k, k - 1, k - 1 - xs.size(), k, k - 1 - xs.size(), k - xs.size()]
			n.all.append_array(PackedInt32Array(q))
			if not door.has_point(p - Vector2(0.5, 0.5)): n.wall.append_array(PackedInt32Array(q))
	h.way.nets[s] = n
	return n

static func _lines(size: float, a: float, b: float) -> PackedFloat32Array:
	var stops := [0.0]
	for v: float in [clampf(a, 0.0, size), clampf(b, 0.0, size), size]:
		var from: float = stops[-1]
		var n := ceili((v - from) / GRID)
		for i in n: stops.append(roundf(lerpf(from, v, float(i + 1) / n)))
	return PackedFloat32Array(stops)

## 照格子画一张图。show = 露出来的是已经让开的地方（凉沟那四间屋里的图），不然是还在的墙
func _paint(on: Node2D, h: Dictionary, s: Sprite2D, show_: bool) -> void:
	var n := _net(h, s)
	var f := front(h)
	var tint := PackedColorArray()
	tint.resize(n.far.size())
	for i in n.far.size():
		var g := gone(n.far[i], f)
		tint[i] = Color(1, 1, 1, g if show_ else 1.0 - g)
	var which: PackedInt32Array = n.wall if s == h.front and not show_ else n.all
	if not which.is_empty(): RenderingServer.canvas_item_add_triangle_array(on.get_canvas_item(), which, n.points, tint, n.uv, PackedInt32Array(), PackedFloat32Array(), s.texture.get_rid())

## 整面墙一共没了几成：在屋子那个框里均匀点 12×8 个点（图里框外头多半是透明的，不能算）
func _share(h: Dictionary) -> float:
	if h.open >= 1.0: return 1.0
	if h.open <= NONE: return 0.0
	var b: Rect2 = h.way.box
	var far := reach(h)
	var f := front(h)
	var out := 0.0
	for j in 8:
		for i in 12: out += gone(_off(b.position + b.size * Vector2((i + 0.5) / 12.0, (j + 0.5) / 8.0), h.way.from) / far, f)
	return pow(out / 96.0, float(AIRY.get(town.real(str(h.spec.id)), 1.0)))

## 前墙正淡着：精灵自己不画，由它的孩子照格子画，材质跟着它，光就一样
func _cut(h: Dictionary) -> void:
	var f: Sprite2D = h.front
	var w: Dictionary = h.way
	if w.cut == null or not is_instance_valid(w.cut): _dress(h)
	f.modulate.a = 1.0
	f.visible = h.open < 1.0
	h.shown = _share(h)
	if not f.visible: return
	f.self_modulate.a = 0.0 if h.open > NONE else 1.0
	var a: Rect2 = w.from
	f.set_meta("hole", Vector4(a.position.x - f.position.x, a.position.y - f.position.y, a.end.x - f.position.x, a.end.y - f.position.y))
	f.set_meta("part", Vector2(front(h), reach(h)))
	w.cut.queue_redraw()
	var r := grown(h.open)
	for d in w.doors:
		if d.shade: d.shade.modulate.a = clampf(1.0 - r * 6.0, 0.0, 1.0)

## 挂在墙上、立在墙根的（影子也算）：一张图的，或者 sway.gd 晃着的。人、她跟前那一层不算
func _stuck(n: CanvasItem) -> bool:
	if n.z_index >= town.area.chen_z: return false
	return n is Sprite2D and n.texture != null and not n.centered or n.get("spec") is Dictionary and n.spec.has("bits")

## 它们跟着墙走：一张图的照墙那样切成格子，晃着的、一格一格放的整件按正中那一点算
func _strip(h: Dictionary) -> void:
	for n in h.walls:
		if n == h.front or not _stuck(n): continue
		n.modulate.a = 1.0
		n.visible = h.open < 1.0
		if not n.visible: continue
		if n is Sprite2D and n.hframes * n.vframes == 1 and not n.region_enabled:
			var c: Node2D = n.get_node_or_null("让开")
			if c == null: c = _child(n, func() -> void: _paint(n.get_node("让开"), h, n, false))
			n.self_modulate.a = 0.0 if h.open > NONE else 1.0
			c.visible = h.open > NONE
			c.queue_redraw()
			continue
		var r := Rect2()
		if n is Sprite2D: r = Rect2(n.position, n.region_rect.size if n.region_enabled else n.texture.get_size() / Vector2(n.hframes, n.vframes))
		else:
			for b in n.spec.bits:
				var q := Rect2(n.position + Vector2(b.at[0], b.at[1]), Vector2(b.cell[2], b.cell[3]))
				r = q if r.size == Vector2.ZERO else r.merge(q)
		n.modulate.a = 1.0 - gone(minf(_off(r.get_center(), h.way.from) / reach(h), 1.0), front(h))

## 前墙到了：挂上格子和门扇、门洞里的暗。前墙放掉的时候它们跟着没
func _dress(h: Dictionary) -> void:
	var f: Sprite2D = h.front
	h.way.nets = {}
	h.way.cut = _child(f, _draw_cut.bind(h, f))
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

func _child(f: Sprite2D, draw_: Callable) -> Node2D:
	var c := Node2D.new()
	c.name = "让开"
	c.use_parent_material = true
	c.draw.connect(draw_)
	f.add_child(c)
	return c

func _draw_cut(h: Dictionary, f: Sprite2D) -> void:
	var cut: Node2D = h.way.cut
	# 卸下的旧墙可能还排着最后一次重画，不能画到新墙或已清空的节点。
	if not is_instance_valid(cut) or cut.get_parent()!=f: return
	if h.open > NONE: _paint(cut, h, f, false)
	for w in h.way.doors:
		if not w.d.has("kind"): continue
		var c: Array = w.d.cell
		var to := Rect2(w.d.at[0], w.d.at[1], c[2], c[3])
		var far: float = LEAF if h.way.from == w.hole else _off(w.hole.get_center(), h.way.from) / reach(h)
		var a := 1.0 - gone(far, front(h))
		if a > 0.0: cut.draw_texture_rect_region(pics, to, Rect2(c[0] + c[2] * w.f, c[1], c[2], c[3]), Color(1, 1, 1, a))

## 凉沟那四间，屋外画在崖上：屋里那两张（室内、一圈框）反过来，从门边往外露；里头的东西轮到它那儿了再淡进来
func _show_inner(h: Dictionary) -> void:
	var f := front(h)
	h.shown = _share(h)
	for n in h.inner:
		if n != h.room and n != h.front:
			var at: Vector2 = h.way.from.get_center()
			# 门洞在区域坐标里，水光和灯火却挂在凉沟根下。动画只取一帧的中心。
			if n is Sprite2D and n.texture:
				at = town.area.to_local(n.to_global(n.get_rect().get_center()))
			elif n is Node2D and n.position != Vector2.ZERO:
				at = town.area.to_local(n.global_position)
			town._fade(n, gone(minf(_off(at, h.way.from) / reach(h), 1.0), f))
			continue
		n.modulate.a = 1.0
		n.visible = h.open > NONE
		n.self_modulate.a = 1.0 if h.open >= 1.0 else 0.0
		var c: Node2D = n.get_node_or_null("让开")
		if c == null: c = _child(n, func() -> void: _paint(n.get_node("让开"), h, n, true))
		c.visible = h.open < 1.0
		c.queue_redraw()

func reset(h: Dictionary) -> void:
	h.dim = 0.0
	h.hush = 0.0
	if not h.has("way"): return
	if not act.is_empty() and is_same(act.h, h): _drop()
	h.way.was = false
	h.way.cut = null
	h.way.nets = {}
	h.shown = 0.0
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
	if act.h.open >= 1.0: return 64.0
	var door: float = act.way.hole.size.x
	var q := hole(act.h)                 # 门开在屋子边上的，两边让得不一样宽：照窄的那边算
	var x: float = town.area.main.player.position.x
	var w := minf(q.size.x, 2.0 * maxf(door * 0.5, minf(x - q.position.x, q.end.x - x)))
	return minf(door - 1.0 + (w - door) * 0.8, 64.0)

static func _fold(wide: float) -> int:
	return 3 if wide < 36.0 else 2 if wide < 44.0 else 1 if wide < 54.0 else 0

func _go_in(p: CharacterBody2D, t: float) -> void:
	if p.look.has_method("door_pose"):
		_coat_in(p, t)
		return
	if t < HUSH:                         # 触手搭上门沿，推
		_pose(p, "touch" if act.way.d.has("kind") else "fold", 1 if t < 0.1 else 2, 64.0)
		return
	var wide := _room()
	if act.free and wide >= 60.0 and _fold(wide) == 0: _drop()
	else: _pose(p, "fold", _fold(wide), wide)

func _go_out(p: CharacterBody2D, t: float) -> void:
	if act.free:                         # 出来了，站直；她还在门口，门就先别合
		var k := (t - FREE) / LEAVE
		if k < 1.0: _pose(p, "out", 2 if k < 0.5 else 1, 64.0)
		else: _straight()
		if t > 1.1: _drop()
		return
	var wide := _room()                  # 先在门洞里缩好，墙从她背后盖回来
	_pose(p, "fold", mini(_fold(wide), 1 if t < 0.1 else 2 if t < 0.2 else 3), wide, _low(p))

## 门洞顶离她脚底多高
func _low(p: CharacterBody2D) -> float:
	return p.feet().y - act.way.hole.position.y

## 大衣版进门：触手搭上门沿推一把，弯下腰过门洞，墙从她四周淡开，让出多高她就直到多高
func _coat_in(p: CharacterBody2D, t: float) -> void:
	var low := _low(p)
	if t < HUSH:                         # 矮的门早点开始弯，到门洞跟前差不多正好弯够
		var go: bool = t >= HUSH - p.look.stoop(low) * BEND
		_pose(p, "fold" if go else "touch" if act.way.d.has("kind") else "", 0, 64.0, low if go else HIGH)
		return
	var high: float = HIGH if act.h.open >= 1.0 else p.feet().y - hole(act.h).position.y
	if town.real(str(act.id)) == p.look.KILN: high = low      # 窑里直不起来：一直弯着，墙让开了直接摊平
	if act.free and p.look.risen(high): _drop()
	else: _pose(p, "fold", 0, _room(), high)

## pose：touch 触手搭着门 / fold 缩着在门洞里 / out 刚挤出来 / "" 完了。i 缩到第几格（0 站直 3 最小），wide 最宽多少，high 头顶那条门楣离脚底多高
## 外形自己会画的（大衣版）：door_pose(pose, k, i, wide, high)，返回 true 就不用这边压
func _pose(p: CharacterBody2D, pose: String, i: int, wide: float, high := HIGH) -> void:
	var look: Node2D = p.look
	look.position.x = 0.0
	_arm.hide()
	if look.has_method("door_pose") and look.door_pose(pose, 1.0, i, wide, high): return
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
		_arm.z_index = p.z_index + 1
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
