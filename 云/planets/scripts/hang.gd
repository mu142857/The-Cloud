extends Node2D
## 吊桥、绳梯、靠着的木梯、木板台、吊床、绳吊着的棚子：人踩上去会沉、会晃、会颤。
##   手感在 tools/hang_sim.py 里调的，这里照着抄；改一边要改另一边。【12-25 夜写的，还没在 Godot 里跑过，跑过了删掉这句。】
##   凉沟的由 lianggou.gd 建；集市、暗渠、陶瓦镇的由 area.gd 建，一区按画在哪一层分成几个节点（件.json 里的 layer）。
##   手感的数 → data/hang.json；零件的图和位置 → 图.png、件.json（云/tools/sand_town/凉沟/拆桥.py 出的）。
##   碰撞、能不能站、跳多远全不变，只把画出来的她往下挪几像素：她的 look.position 每帧由 player 重写，这里加一次就行（和 touch.gd 的 _sag 一样）。
##   停着的时候不算也不重画，画出来和原画一个像素不差。镜头外的直接算停。

const RULES := "res://planets/data/hang.json"
const PIXEL_TURN := preload("res://planets/scripts/pixel_turn.gd")
const EDGE := 48.0                   # 镜头外多远还算在跟前
const REACH := 40.0                  # 离地多高以内，她还跟着桥面往下挪（按高度慢慢收，起跳落地才不闪）
const DUST: Array[Color] = [Color8(196, 176, 128), Color8(150, 130, 88), Color8(112, 94, 60)]

var area: Node2D
var main: Node
var player: Node2D
var rules: Dictionary
var tex: Texture2D
var things: Array[Thing] = []
var me := Body.new()                 # 她
var who: Array[Body] = [me]          # 她，加上在跟前的居民、警察（轻一些）
var grains: Array[Grain] = []
var rng := RandomNumberGenerator.new()
var view := Rect2()
var where := Vector2.ZERO            # 件.json 的 (0, 0) 在世界哪里
var lit := Node2D.new()              # 天黑了点着的灯，另一张画布：别的都暗下去，它不暗（叫它的人管颜色，这里只管淡入淡出）
var flick := 0                       # 墙上那团光这会儿是第几档：照在藤上的跟着它换
var night := 0.0                     # 天黑几成：点亮的灯是另一张图盖着，黑下来这张就淡掉
var stats := {"us": []}               # 每个物理帧花了多少微秒，去测试时看这里
var _others := {}                    # 居民节点 -> Body
var locked := {}                     # 名字 -> 还收着的梯子（件.json 的 locked），打通以前不画也不能踩
var _seen := {}                      # 路人的图 -> 上一帧在哪
var busy := false                    # 镜头跟前有没有会动的
var evening := false                 # 凉沟三家屋里吊着的：傍晚另有一份颜色（件.json 的 eve），盖在傍晚那张整间图上面
static var rang := -9.0              # 上回碰响是什么时候，全场一起算，不许连成一串
var _dirty := true
var _drawn := 0.0                    # 上回画的时候镜头在哪

## 踩在上面的人。坐标是这个节点里的（凉沟就是沟坐标），y 是脚底
class Body:
	var x := 0.0
	var y := 0.0
	var vx := 0.0
	var vy := 0.0
	var ground := false
	var crouch := false              # 起跳前蹲那一下
	var hit := 0.0                   # 这一帧落地的速度，没落地是 0
	var jumped := false              # 这一帧刚蹬地离开
	var climb: Thing                 # 正爬着哪架
	var weight := 1.0
	var walk := 0.0
	var foot := -1                   # 踩着第几档、第几块
	var down := 0                    # 他的图这会儿被往下挪了几像素
	var hidden := false              # 变成东西了：旁边还在荡的快点停，别让飞碟看出刚有人过去
	## 擦过去带多大劲：走（150）是 1，跑（225）是 1.5
	func brush() -> float: return clampf(absf(vx) / 150.0, 0.4, 1.5)
	func calm(damp: float) -> float: return maxf(damp * 2.5, 0.45) if hidden else damp
	var on: Thing

class Grain:
	var at := Vector2.ZERO
	var v := Vector2.ZERO
	var life := 1.0
	var c := Color.WHITE

## a：大地图；folder：图.png 和 件.json 在哪；at：件.json 的 (0, 0) 在世界里的位置（节点自己由谁加、加在哪层，叫它的人管）
## layer：只要写着这一层的那些件，空的 = 全要
func build(a: Node2D, folder: String, at: Vector2, layer := "") -> void:
	area = a
	main = a.main
	player = main.player
	where = at
	process_physics_priority = 11    # 在 player 和 touch 后面
	lit.name = "点着的灯"
	lit.visible = false
	lit.draw.connect(_draw_lit)
	add_child(lit)
	rules = JSON.parse_string(FileAccess.get_file_as_string(RULES))
	tex = load(folder + "/图.png")
	var book: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(folder + "/件.json"))
	for d: Dictionary in book.things:
		if layer == "" or str(d.layer) == layer: things.append(_thing(d))
	for d: Dictionary in book.get("locked", []):
		if layer == "" or str(d.layer) == layer: locked[str(d.name)] = _thing(d)
	for t in things: if t is Dangle: for g: Dictionary in t.d.bits: evening = evening or g.has("eve") or g.has("lamp")
	if evening: lit.z_index = 1            # 傍晚那张整间图和这个节点同一层，后加的，会盖住它；灯照在墙上的光原来也高一层
	if evening and layer.contains("@"):
		area.town.show_with(layer.get_slice("@", 1), lit)

## 傍晚那份跟着凉沟的灯走：一样的材质、一样的颜色、一样淡
func _eve() -> void:
	if area.gou == null: return
	var from: CanvasItem = area.gou.hang.lit
	dim(area.gou.night)
	var see := night > 0.0 and lit.modulate.a > 0.0
	if see and not lit.visible: lit.queue_redraw()
	lit.visible = see
	lit.self_modulate = Color(from.self_modulate, night)
	while from.use_parent_material and from.get_parent() is CanvasItem: from = from.get_parent()
	lit.material = from.material

func _thing(d: Dictionary) -> Thing:
	var t := make(str(d.type))
	t.host = self
	t.d = d
	t.r = rules[t.rule()]
	t.setup()
	return t

## 堵着的路打通了（opens.gd 放完那几拍以后叫）：收着的那架梯子从这会儿起归这里画、归这里晃
func unlock(name_: String) -> void:
	if not locked.has(name_): return
	var t: Thing = locked[name_]
	locked.erase(name_)
	t.settle()
	t.here = false
	things.append(t)
	_dirty = true

static func make(type: String) -> Thing:
	match type:
		"bridge": return Bridge.new()
		"shed": return Shed.new()
		"lean": return Lean.new()
		"ropeladder": return RopeLadder.new()
		"deck": return Deck.new()
		"bough": return Bough.new()
		"dangle": return Dangle.new()
		"rooted": return Rooted.new()
	push_error("没有这种：" + type)
	return Thing.new()

## 天黑几成
func dim(k: float) -> void:
	if k == night: return
	night = k
	lit.visible = k > 0.0
	lit.self_modulate.a = k
	_dirty = true

## 照在水里的（sun.gd 每帧来问）：[图, 整架那张在图里的左上, (宽, 高, 脚在第几列, 高), 脚底的世界坐标, 往上一像素歪多少]
func dips() -> Array:
	var out := []
	for t in things:
		if not t.here or not t.d.has("dip"): continue
		var c: Array = t.d.dip.cell
		out.append([tex, Vector2(c[0], c[1]), Vector4(c[2], c[3], t.d.dip.foot, c[3]), where + Vector2(t.d.x, t.d.y1), t.tilt()])
	return out

## 门推开、磕上带的那一下风（door.gd 叫的）：门边上吊着的都动一下。hole 门洞，世界坐标；power 1 = 摔上，正的往外推，负的往门里吸
func gust(hole: Rect2, power: float) -> void:
	var q := Rect2(hole.position - where, hole.size)
	for t in things: if t is Dangle and t.here: t.gust(q, power)

func grain(x: float, y: float, n: int) -> void:
	for i in n:
		var g := Grain.new()
		g.at = Vector2(x + rng.randf_range(-6.0, 6.0), y)
		g.v = Vector2(rng.randf_range(-9.0, 9.0), rng.randf_range(0.0, 30.0))
		g.life = rng.randf_range(0.5, 1.1)
		g.c = DUST[rng.randi() % DUST.size()]
		grains.append(g)

# ---------------------------------------------------------------- 每个物理帧
func _physics_process(dt: float) -> void:
	var t0 := Time.get_ticks_usec()
	view = Rect2(main.cam_pos - where, main.VIEW).grow(EDGE)
	var any := false
	for t in things:
		var here := view.intersects(t.box)
		if here != t.here:
			t.here = here
			_dirty = true
			if not here: t.settle()
		any = any or here
	busy = any
	if evening and any: _eve()
	if any:
		_watch()
		_folk(dt)
		for t in things:
			if t.here and t.step(dt): _dirty = true
		_shift_her()
		_shift_folk()
	elif not _others.is_empty():
		for n: Node2D in _others.keys(): leave(n)
	if not grains.is_empty():
		_dirty = true
		for i in range(grains.size() - 1, -1, -1):
			var g := grains[i]
			g.v.y += 430.0 * dt
			g.at += g.v * dt
			g.life -= dt
			if g.life <= 0.0: grains.remove_at(i)
	if any and absf(view.position.x - _drawn) > EDGE * 0.6: _dirty = true      # 长的只画镜头跟前那段，镜头挪了要补画，不然走着走着地板没了
	if _dirty:
		_dirty = false
		_drawn = view.position.x
		queue_redraw()
		if lit.visible: lit.queue_redraw()
	stats.us.append(Time.get_ticks_usec() - t0)
	if stats.us.size() > 20000: stats.us = stats.us.slice(10000)

func _watch() -> void:
	var f: Vector2 = player.feet() - where
	var was_ground := me.ground
	var was_vy := me.vy
	var jump := absf(f.x - me.x) > 24.0 or absf(f.y - me.y) > 40.0      # 传送
	me.x = f.x
	me.y = f.y
	me.vx = player.velocity.x
	me.vy = player.velocity.y
	me.ground = player.state == "ground" and not player.carried
	me.crouch = player.wind > 0.0
	me.hidden = player.look.can_hide() and player.look.hide_state() != player.look.FREE
	me.hit = maxf(was_vy, 0.0) if me.ground and not was_ground and not jump else 0.0
	if me.hit < 60.0: me.hit = 0.0    # 下坡的小腾空不算落地
	me.jumped = was_ground and player.state == "air" and me.vy < -60.0 and not jump
	if player.state != "climb": me.climb = null
	elif me.climb == null:
		for t in things: if t.has_ladder(f): me.climb = t
	if me.climb: me.vy = signf(f.y - _climb_y) * 40.0 if absf(f.y - _climb_y) > 0.01 else 0.0      # 爬的时候 player.velocity 一直是 0
	_climb_y = f.y
var _climb_y := 0.0

## 居民、巡逻的人：在跟前又踩在会动的东西上的，算进来（轻一些）。他们自己的脚本不用改：位置照旧，只挪他们的 look
const LIGHT := 0.45
func _folk(dt: float) -> void:
	for n in main.residents + main.patrols:
		if not is_instance_valid(n) or n.get("law") != null: continue        # 警察是飞着的，不踩
		var f: Vector2 = n.position + Vector2(0.0, -1.0)              # 他们的 position 在脚底下面 1 像素
		var on := false
		if view.has_point(f - where): for t in things: on = on or (t.here and t.carries(f - where))
		var b: Body = _others.get(n)
		if on: tread(n, f, 0.0 if b == null else (f.x - where.x - b.x) / dt, LIGHT)
		elif b != null: leave(n)

func _shift_folk() -> void:
	for n: Node2D in _others:
		if n.get("look") == null: continue      # 路人自己挪，见 passer()
		var b: Body = _others[n]
		var to := sag_at(n.position + Vector2(0.0, -1.0))
		if to != b.down: n.look.position.y += to - b.down
		b.down = to

## 别的什么人踩上来，也可以每帧叫一次。feet 是世界坐标的脚底；跳、落地他们没有
func tread(node: Node2D, feet: Vector2, vx: float, weight: float) -> void:
	var b: Body = _others.get(node)
	if b == null:
		b = Body.new()
		b.weight = weight
		_others[node] = b
		who.append(b)
		node.tree_exiting.connect(leave.bind(node))
	b.x = feet.x - where.x
	b.y = feet.y - where.y
	b.vx = vx
	b.ground = true

## 街上的路人（crowd.gd）：一人一张图，走着的踩上来算一点重量，站着的只跟着板子高低。返回要偏几像素画
func passer(node: Node2D, feet: Vector2, dt: float) -> Vector2i:
	var f := feet - where
	var on: Thing = null
	if busy and view.has_point(f):
		for t in things: if t.here and t.carries(f): on = t
	var vx: float = (f.x - float(_seen.get(node, f.x))) / maxf(dt, 0.001)
	_seen[node] = f.x
	if on and absf(vx) > 3.0 and absf(vx) < 80.0: tread(node, feet, vx, LIGHT * 0.8)
	else: leave(node)                 # 站住了就不压着，板子才停得下来；这张图换给别人用了也算
	if on == null: return Vector2i.ZERO
	return Vector2i(on.aside() if on is Shed else 0, on.stand(f.x) - roundi(on.floor_y(f.x)))

## 走开了、不在了
func leave(node: Node2D) -> void:
	var b: Body = _others.get(node)
	if b == null: return
	if is_instance_valid(node) and node.get("look") != null: node.look.position.y -= b.down
	_others.erase(node)
	who.erase(b)
	if node.tree_exiting.is_connected(leave.bind(node)): node.tree_exiting.disconnect(leave.bind(node))

## 站在世界坐标 feet 的人，画的时候该往下挪几像素（已经取整）。居民用这个；离地 REACH 以内慢慢收
func sag_at(feet: Vector2, up := 0.0) -> int:
	var f := feet - where
	for t in things:
		if not t.here or not t.carries(f): continue
		return t.stand(f.x) - roundi(t.floor_y(f.x)) if up <= 0.0 else roundi(t.sag(f.x) * maxf(1.0 - up / REACH, 0.0))
	return 0

var _aside := 0
func _shift_her() -> void:
	var to := me.climb.shift(me) if me.climb and me.foot >= 0 else Vector2i.ZERO
	if me.climb == null and me.ground:
		for t in things: if t.here and t is Shed and t.carries(Vector2(me.x, me.y)): to.x = t.aside()
	if to.x != _aside:                # player 每帧只重写 y，x 要自己收回来
		player.look.position.x += to.x - _aside
		_aside = to.x
	if me.climb:
		player.look.position.y += to.y
		return
	if player.carried: return
	for t in things:
		if not t.here: continue
		var f := t.floor_y(me.x)
		if is_inf(f) or me.y > f + 3.0 or me.y < f - REACH: continue
		if me.ground: player.look.position.y += t.stand(me.x) - roundi(f)
		else: player.look.position.y += roundf(t.sag(me.x) * (1.0 - (f - me.y) / REACH))
		return

# ---------------------------------------------------------------- 画
func _draw() -> void:
	for t in things: if t.here: t.paint_back()
	for t in things: if t.here: t.paint()
	for g in grains: draw_rect(Rect2(g.at.round(), Vector2.ONE), g.c)

func _draw_lit() -> void:
	for t in things: if t.here: t.paint_lit(lit)

## 镇上的一件小物件（town.gd 管的）挪几像素画。没走到跟前、还没摆出来的就算了
func nudge(prop: String, to: Vector2) -> void:
	for id: String in area.town._index:
		if id != prop and not id.ends_with("/" + prop): continue
		var node: Variant = area.town.props[area.town._index[id]].node
		if is_instance_valid(node) and node is Sprite2D: node.offset = to
		var shine: Variant = area.town.props[area.town._index[id]].lit          # 照着光的那张盖在上面，一起挪
		if is_instance_valid(shine) and shine is Sprite2D: shine.offset = to

## 跨块的大图里的一件（拴在树枝上的秋千、陶铃，搁在板上的织毯架，挂在棚梁上的布），往下挪几像素。layer = 层名，或者那张图的名字。没读进来的就算了
func hung(layer: String, down: int) -> void:
	for w: Dictionary in area.stream.wides:
		if w.node != null and is_instance_valid(w.node) and (str(w.spec.layer) == layer or str(w.spec.pic).get_file().get_basename() == layer): w.node.position.y = w.at.y + down

func cell(c: Array, x: float, y: float) -> void: part(c[0], c[1], c[2], c[3], x, y)

func part(cx: float, cy: float, w: float, h: float, x: float, y: float, c := Color.WHITE) -> void:
	draw_texture_rect_region(tex, Rect2(x, y, w, h), Rect2(cx, cy, w, h), c)

## 一张竖图一行行往旁边偏 dx 放，挨着的几行偏得一样就并成一块（画得少）
func rows(c: Array, x: float, y: float, dx: PackedInt32Array, tone := Color.WHITE, on: Node2D = self, source: Texture2D = null, knit := false) -> void:
	var i := 0
	while i < dx.size():
		var j := i + 1
		while j < dx.size() and dx[j] == dx[i]: j += 1
		on.draw_texture_rect_region(source if source else tex, Rect2(x + dx[i], y + i, c[2], j - i), Rect2(c[0], float(c[1]) + i, c[2], j - i), tone)
		if j < dx.size():                    # 上下两行错开两格以上，一格宽的绳就断了：中间那几格补上。knit：错一格也补，斜着画的细尖角才不掉
			var way := signi(dx[j] - dx[i])
			for k in range(dx[i] if knit else dx[i] + way, dx[j], way): on.draw_texture_rect_region(source if source else tex, Rect2(x + k, y + j, c[2], 1), Rect2(c[0], float(c[1]) + j, c[2], 1), tone)
		i = j

## 一张横图一列列放，第 i 列画在 ys[i] + top 那一行；GAP 是缝，不画
const GAP := -99999
func strip(c: Array, top: int, x: float, ys: PackedInt32Array) -> void:
	var i := 0
	while i < ys.size():
		var j := i + 1
		while j < ys.size() and ys[j] == ys[i]: j += 1
		if ys[i] != GAP: part(float(c[0]) + i, c[1], j - i, c[3], x + i, ys[i] + top)
		i = j

## 细绳用这个：桥斜得厉害、又给踩陡了的时候，挨着的两列差两格以上，绳子就断成一截一截。差出来的几格补上。
## knit：错一格也补，斜着画的线头才不掉。flat = 没人踩的时候每列多高：和那时候错得一样就不补，静止的样子一点不变。most：错得比这多的不补（板跳起来是真的分开了）
func thread(c: Array, top: int, x: float, ys: PackedInt32Array, knit := false, flat: Array = [], most := 99) -> void:
	strip(c, top, x, ys)
	for i in range(1, ys.size()):
		if ys[i] == GAP or ys[i - 1] == GAP: continue
		var gap := ys[i] - ys[i - 1]
		if gap == 0 or absi(gap) > most: continue
		var full := knit and (flat.is_empty() or roundi(float(flat[i])) - roundi(float(flat[i - 1])) != gap)
		if most == 1 and not full: continue
		for k in range(ys[i - 1] if full else ys[i - 1] + signi(gap), ys[i], signi(gap)): part(float(c[0]) + i, c[1], 1, c[3], x + i, k + top)

# ================================================================
class Thing:
	var host: Node2D                 # hang.gd 自己
	var d: Dictionary
	var r: Dictionary
	var box := Rect2()               # 占多大一块，出了镜头就不算不画
	var here := false
	var rest := true
	func rule() -> String: return ""
	func setup() -> void: pass
	func step(_dt: float) -> bool: return false                 # 要重画就返回 true
	func settle() -> void: pass                                  # 直接算停
	func paint_back() -> void: pass                              # 先画：扶手、竖绳、搁在板上的
	func paint() -> void: pass
	func paint_lit(_on: Node2D) -> void: pass                    # 点着的灯
	func has_ladder(_f: Vector2) -> bool: return false
	func shift(_b: Body) -> Vector2i: return Vector2i.ZERO       # 爬着的人偏多少
	func floor_y(_x: float) -> float: return INF                 # 走线在这儿多高，不在这上面是 INF
	func carries(f: Vector2) -> bool: return absf(floor_y(f.x) - f.y) < 3.0
	func sag(_x: float) -> float: return 0.0
	func tilt() -> float: return 0.0                              # 往上一像素歪多少（照在水里的倒影用）
	func stand(_x: float) -> int: return 0                       # 脚该画在哪一行
	static func spring(a: Vector2, to: float, freq: float, damp: float, dt: float) -> Vector2:
		var w := freq * TAU
		var v := a.y + (-w * w * (a.x - to) - 2.0 * damp * w * a.y) * dt
		return Vector2(a.x + v * dt, v)
	static func calm(a: PackedFloat32Array, most: float) -> bool:
		for v in a: if absf(v) >= most: return false
		return true

# ================================================================ 吊桥
## p：桥板离原来的高度往下多少，一节一个；q：扶手绳的；hop：每块板比绳高出多少（弹起来的）。
## 绳子有张力，人是压在上面的一个重物，所以坑跟着人走、波往两头传。绳子不会变长：一处沉，别处就微微抬起来（keep）
class Bridge extends Thing:
	var x0 := 0
	var x1 := 0
	var n := 0
	var gap := 7.0
	var p := PackedFloat32Array()
	var pv := PackedFloat32Array()
	var q := PackedFloat32Array()
	var qv := PackedFloat32Array()
	var bow_w := PackedFloat32Array()
	var ww := 0.0
	var hop := PackedFloat32Array()
	var hv := PackedFloat32Array()
	var sw := PackedVector2Array()             # 垂着的绳头：偏多少、速度
	var _rows := PackedInt32Array()
	var ink: Color
	var knot: Color
	var bare := false                          # 吊床：没有绳也没有扶手，就一条布
	var i0 := 0                                # 只算、只画镜头跟前这一段（老吊桥一千五百像素长）：第几节到第几节
	var i1 := 0
	const FAR := 160.0                         # 镜头外多远以内还算
	func rule() -> String: return "吊桥"
	func _span() -> bool:
		var a := maxi(0, floori((host.view.position.x - FAR - x0) / gap))
		var b := mini(n, ceili((host.view.end.x + FAR - x0) / gap))
		for i in range(i0, i1 + 1): if i < a or i > b: _drop(i)      # 出了这一段的直接算停
		var moved := a != i0 or maxi(b, a) != i1
		i0 = a
		i1 = maxi(b, a)
		if moved: _rows = rows()
		return moved
	func _drop(i: int) -> void:
		p[i] = 0.0
		pv[i] = 0.0
		q[i] = 0.0
		qv[i] = 0.0
	func seen(x: float) -> bool: return x >= x0 + i0 * gap and x <= x0 + i1 * gap
	func setup() -> void:
		x0 = int(d.x0)
		x1 = int(d.x1)
		bare = not d.has("rail")
		n = maxi(6, roundi((x1 - x0) / float(r.gap)))
		gap = float(x1 - x0) / n
		for i in n + 1: bow_w.append(sin(PI * i / n))
		for w in bow_w: ww += w * w
		p.resize(n + 1)
		pv.resize(n + 1)
		q.resize(n + 1)
		qv.resize(n + 1)
		hop.resize(d.planks.size())
		hv.resize(d.planks.size())
		sw.resize(d.dangle.size())
		ink = Color(str(d.ink[0]))
		knot = Color(str(d.ink[1]))
		var top := INF
		var low := -INF
		for a: Array in d.line:
			top = minf(top, a[1])
			low = maxf(low, a[1])
		box = Rect2(x0 - 4, top - 40.0, x1 - x0 + 8, low - top + 70.0)
		i1 = n                                 # 先定画到第几节再排板，不然短的（吊床）只画出头几格，要等人踩一下才补全
		_rows = rows()
	func settle() -> void:
		for i in n + 1:
			p[i] = 0.0
			pv[i] = 0.0
			q[i] = 0.0
			qv[i] = 0.0
		hop.fill(0.0)
		hv.fill(0.0)
		sw.fill(Vector2.ZERO)
		rest = true
		_rows = rows()
	func line(x: float) -> float:
		var l: Array = d.line
		for i in l.size() - 1:
			if x <= float(l[i + 1][0]): return lerpf(l[i][1], l[i + 1][1], clampf((x - float(l[i][0])) / (float(l[i + 1][0]) - float(l[i][0])), 0.0, 1.0))
		return l[-1][1]
	func floor_y(x: float) -> float: return line(x) if roundi(x) >= x0 and roundi(x) < x1 else INF
	func at(a: PackedFloat32Array, x: float) -> float:
		var u := clampf((x - x0) / gap, 0.0, n - 0.001)
		return lerpf(a[int(u)], a[int(u) + 1], u - int(u))
	func sag(x: float) -> float: return at(p, x) if x >= x0 and x <= x1 else 0.0
	## 每一列板面在第几行。一块板是直的：两头各在哪，中间连直线
	func rows() -> PackedInt32Array:
		var ys := PackedInt32Array()
		ys.resize(x1 - x0)
		ys.fill(GAP)
		var deck: Array = d.deck_c
		for j: int in d.planks.size():
			var a := int(d.planks[j][0])
			var b := int(d.planks[j][1])
			if not seen(a) and not seen(b): continue
			var pa := at(p, a) - hop[j]
			var pb := at(p, b) - hop[j]
			for x in range(a, mini(b, x1)): ys[x - x0] = roundi(float(deck[x - x0]) + lerpf(pa, pb, float(x - a) / maxi(b - a, 1)))
		return ys
	func stand(x: float) -> int:
		var i := clampi(roundi(x) - x0, 0, _rows.size() - 1)
		if not seen(x): return roundi(line(x))
		while _rows[i] == GAP and i > 0: i -= 1      # 踩着缝就看左边那块
		return _rows[i]
	func kick(x: float, v: float, wide: float) -> void:
		for i in range(1, n):
			var k := 1.0 - absf(x0 + i * gap - x) / wide
			if k > 0.0: pv[i] += v * k
	func step(dt: float) -> bool:
		var moved := _span()
		var wide := float(r.wide)
		var load_x := PackedFloat32Array()
		var load_n := PackedFloat32Array()
		for b: Body in host.who:
			if b.x <= x0 or b.x >= x1: continue
			var f := line(b.x)
			if b.jumped and absf(b.y - f) < REACH_UP: kick(b.x, float(r.push) * b.weight, wide * 2.0)
			if not b.ground or absf(b.y - f) >= 3.0: continue
			if b.hit > 0.0:
				kick(b.x, b.hit * float(r.land) * b.weight, wide * 2.2)
				host.grain(b.x, f + 7.0 + sag(b.x), int(float(r.crumbs) * b.weight * clampf(b.hit / 300.0, 0.3, 1.2)))
			var w := float(r.weight) * b.weight * float(d.get("soft", 1.0)) * (float(r.crouch) if b.crouch else 1.0)
			if absf(b.vx) > 20.0:              # 走：一脚重一脚轻，每一脚往下一顿
				var was := int(b.walk)
				b.walk += absf(b.vx) * dt / float(r.stride)
				w *= 1.0 + float(r.step) * cos(b.walk * TAU)
				if was != int(b.walk):
					kick(b.x, float(r.tread) * b.weight, wide * 1.6)
					if host.rng.randf() < 0.5: host.grain(b.x, f + 7.0 + sag(b.x), 2)
			else: b.walk = 0.0
			load_x.append(b.x)
			load_n.append(w)
		if rest and load_x.is_empty() and calm(pv, 1.0): return moved      # 停着，但镜头挪了：露出来的那一段要画
		rest = false
		_swing(dt, load_x, load_n)
		_boards(dt, load_x)
		if load_x.is_empty() and calm(p, 0.3) and calm(pv, 4.0) and calm(q, 0.3) and calm(qv, 4.0): settle()
		else: _rows = rows()
		return true
	const REACH_UP := 12.0
	const SUB := 2                             # 一帧分几小步
	func _swing(dt: float, load_x: PackedFloat32Array, load_n: PackedFloat32Array) -> void:
		var h := dt / SUB
		var hold := float(d.get("hold", 0.0))
		var c2 := pow(float(r.wave) / gap, 2.0)
		var k2 := pow(float(r.rail_wave) / gap, 2.0)
		var rough := float(r.rough)
		var slow := 2.0 * float(r.slow) * (1.0 + hold / 8.0)
		var rail_slow := 2.0 * float(r.rail_slow)
		var keep := 0.0 if hold > 5.0 else float(r.keep)
		var tie := float(r.tie)
		var most := float(r.most)
		var wide := float(r.wide)
		var press := PackedFloat32Array()      # 人压在哪几节上，这一帧里不变
		press.resize(n + 1)
		for m in load_x.size():
			for i in range(maxi(1, i0), mini(n, i1 + 1)):
				var k := 1.0 - absf(x0 + i * gap - load_x[m]) / wide
				if k > 0.0: press[i] += load_n[m] * k / wide
		var a := PackedFloat32Array()
		var b := PackedFloat32Array()
		a.resize(n + 1)
		b.resize(n + 1)
		var from := maxi(1, i0)
		var to := mini(n, i1 + 1)
		for part in SUB:
			var long := 0.0
			if keep > 0.0: for i in n + 1: long += p[i] * bow_w[i]
			long *= keep / ww
			for i in range(from, to):
				a[i] = c2 * (p[i - 1] - 2.0 * p[i] + p[i + 1]) + rough * (pv[i - 1] - 2.0 * pv[i] + pv[i + 1]) - slow * pv[i] - long * bow_w[i] - hold * p[i] + press[i]
				if bare: continue
				var pull := maxf(p[i] - q[i], 0.0)      # 竖绳只会拉、不会推：桥板沉了才把扶手拽下去
				b[i] = k2 * (q[i - 1] - 2.0 * q[i] + q[i + 1]) + rough * (qv[i - 1] - 2.0 * qv[i] + qv[i + 1]) - rail_slow * qv[i] - 3.0 * hold * q[i] + tie * pull
			for i in range(from, to):
				pv[i] += a[i] * h
				p[i] += pv[i] * h
				qv[i] += b[i] * h
				q[i] += qv[i] * h
				if p[i] > most:
					p[i] = most
					pv[i] = minf(pv[i], 0.0)
	## 板搁在绳上：绳掉得比板落得快，板就悬空一下再拍回去。踩着的不会
	func _boards(dt: float, load_x: PackedFloat32Array) -> void:
		for j in hop.size():
			var m := (float(d.planks[j][0]) + float(d.planks[j][1])) / 2.0
			if not seen(m):
				hop[j] = 0.0
				hv[j] = 0.0
				continue
			var v := at(pv, m)
			var held := false
			for x in load_x: held = held or absf(m - x) < 12.0
			if held:
				hop[j] = 0.0
				hv[j] = v
				continue
			hv[j] += float(r.board_g) * dt
			hop[j] += (v - hv[j]) * dt
			if hop[j] <= 0.0 or hop[j] > float(r.board_hop):
				hop[j] = clampf(hop[j], 0.0, float(r.board_hop))
				hv[j] = v
		for i in sw.size():
			var x := int(d.dangle[i].x)
			var s := sw[i]
			s.y += (at(pv, x) * float(r.sway) * (1.0 if x % 2 == 1 else -1.0) - 60.0 * s.x - 3.0 * s.y) * dt
			s.x = clampf(s.x + s.y * dt, -3.0, 3.0)
			sw[i] = s
	func _bent(c: Array, a: PackedFloat32Array, w: int) -> PackedInt32Array:
		var ys := PackedInt32Array()
		ys.resize(w)
		ys.fill(GAP)
		for i in range(maxi(0, int(i0 * gap)), mini(w, int(i1 * gap) + 1)): ys[i] = roundi(float(c[i]) + at(a, x0 + i))
		return ys
	## 缠在扶手上的藤、挂着的辣椒、断下来的半块板：一列一列跟着绳子上下
	func _wrap(g: Dictionary) -> void:
		var a := q if g.on == "rail" else p
		var c: Array = d.rail_c if g.on == "rail" else d.rope_c
		var from := int(g.at[0]) - x0
		var ys := PackedInt32Array()
		ys.resize(int(g.cell[2]))
		for i in ys.size(): ys[i] = roundi(float(c[from + i]) + at(a, x0 + from + i)) - roundi(float(c[from + i])) if seen(x0 + from + i) else GAP
		host.thread(g.cell, int(g.at[1]), g.at[0], ys, true)
	func paint_back() -> void:
		if bare: return
		var w := int(d.rail[2])
		host.thread(d.rail, int(d.rail_top), x0, _bent(d.rail_c, q, w), true, d.rail_c)
		for j: int in d.hangers.size():
			var g: Dictionary = d.hangers[j]
			if not seen(g.x): continue
			var i := clampi(roundi(float(g.x)) - x0, 0, w - 1)
			var qq := at(q, x0 + i)
			var pp := at(p, g.bx)
			var up := roundi(float(d.rail_c[i]) + qq) - roundi(float(d.rail_c[i]))
			var f := line(g.bx)
			var xs: Array = g.xs
			var m := maxi(xs.size() + roundi(f + pp) - roundi(f) - up, 2)
			var bow := minf(float(r.bow), sqrt(0.375 * xs.size() * maxf(qq - pp, 0.0))) * (1.0 if j % 2 == 1 else -1.0)
			var from := 0
			var was := 0
			for k in m + 1:                    # 上下连着、同一列的并成一段
				var x := 0
				if k < m: x = int(xs[roundi(float(k) / (m - 1) * (xs.size() - 1))]) + roundi(bow * sin(PI * k / (m - 1)))
				if k > 0 and (k == m or x != was):
					host.draw_rect(Rect2(was, int(g.top) + up + from, 1, k - from), ink)
					from = k
				was = x
			host.draw_rect(Rect2(g.knot[0], float(g.knot[1]) + up, g.knot[2], g.knot[3]), knot)
		for g: Dictionary in d.wraps: _wrap(g)
	func paint() -> void:
		if not bare: host.thread(d.rope, int(d.rope_top), x0, _bent(d.rope_c, p, int(d.rope[2])), true, d.rope_c)
		if bare:                               # 吊床两头各两列是吊绳的下半截，上半截画在后面那层、不动。布沉下去就从原来的高度一格格拉长，绳才不断
			for i: int in [0, 1, _rows.size() - 2, _rows.size() - 1]:
				if _rows[i] == GAP: continue
				for k in range(roundi(float(d.deck_c[i])), _rows[i]): host.part(float(d.deck[0]) + i, d.deck[1], 1, d.deck[3], x0 + i, k + int(d.deck_top))
		host.thread(d.deck, int(d.deck_top), x0, _rows, true, d.deck_c, 1)
		for i in sw.size():
			var g: Dictionary = d.dangle[i]
			if not seen(g.x): continue
			for c: int in g.tops.size():
				var x := int(g.x) + c
				var f := line(x)
				var dy := roundi(f + sag(x)) - roundi(f)
				var long := int(g.ns[c])
				for k in long: host.draw_rect(Rect2(x + roundi(sw[i].x * (k + 1) / long), int(g.tops[c]) + k + dy, 1, 1), ink)

# ================================================================ 绳吊着的整座棚子
## 整座一沉一弹（v）、左右晃（h）。绳子上头拴死，越往下偏得越多。棚里单独的东西（凳子、罐子，town.gd 管的）和天黑的火光跟着走
class Shed extends Thing:
	var v := Vector2.ZERO                      # 沉多少、速度
	var h := Vector2.ZERO                      # 偏多少、速度
	var c := PackedVector2Array()              # 挂着的茶碗、布幌：底下那头偏多少、速度，慢半拍
	var _was := Vector2i.ZERO
	func rule() -> String: return "吊棚"
	func setup() -> void:
		c.resize(d.get("loose", []).size())
		box = Rect2(float(d.x0) - 24.0, d.top, float(d.x1) - float(d.x0) + 48.0, float(d.y) - float(d.top) + 70.0)
	func settle() -> void:
		v = Vector2.ZERO
		h = Vector2.ZERO
		c.fill(Vector2.ZERO)
		rest = true
		_carry()
	func floor_y(x: float) -> float: return float(d.y) if x >= float(d.x0) and x < float(d.x1) else INF
	func sag(x: float) -> float: return v.x if floor_y(x) != INF else 0.0
	func stand(_x: float) -> int: return int(d.y) + roundi(v.x)
	func aside() -> int: return roundi(h.x)
	func step(dt: float) -> bool:
		var y := float(d.y)
		var load := 0.0
		for b: Body in host.who:
			var over := b.x >= float(d.x0) and b.x < float(d.x1)
			if not b.ground or not over or absf(b.y - y) >= 3.0:
				if b.on == self: b.on = null
				if b.jumped and over and absf(b.y - y) < 12.0:
					v.y += 26.0 * b.weight
					rest = false
				continue
			load += b.weight
			if b.on != self:
				h.y += float(r.sway) * b.weight * (1.0 if b.vx > 0.0 else -1.0)
				b.on = self
			if b.hit > 0.0:
				v.y += b.hit * float(r.land) * b.weight * float(r.freq) * TAU
				h.y += float(r.sway) * b.weight * (1.0 if b.x > (float(d.x0) + float(d.x1)) / 2.0 else -1.0)
				host.grain(b.x, y + 7.0, 5)
			if absf(b.vx) > 20.0:              # 走：每一步往后蹬，棚子往反方向让
				var was := int(b.walk)
				b.walk += absf(b.vx) * dt / 45.0
				if int(b.walk) != was:
					v.y += 9.0 * b.weight
					h.y -= float(r.sway) * 0.8 * b.weight * signf(b.vx)
		if load > 0.0: rest = false
		if rest: return false
		v = spring(v, float(r.sink) * minf(load, 1.6), r.freq, r.damp, dt)
		v.x = clampf(v.x, -2.0, float(r.most))
		h = spring(h, 0.0, r.side, r.side_damp, dt)
		h.x = clampf(h.x, -float(r.wide), float(r.wide))
		var still := load == 0.0
		for i in c.size():
			c[i] = spring(c[i], h.x, d.loose[i].hz, 0.09, dt)
			c[i].x = clampf(c[i].x, h.x - 4.0, h.x + 4.0)
			still = still and absf(c[i].x) < 0.4 and absf(c[i].y) < 3.0
		if still and absf(v.x) < 0.3 and absf(v.y) < 3.0 and absf(h.x) < 0.4 and absf(h.y) < 2.0: settle()
		_carry()
		return true
	func _carry() -> void:
		var to := Vector2i(roundi(h.x), roundi(v.x))
		if to == _was: return
		_was = to
		for name: String in d.get("riders", []):
			host.nudge(name, Vector2(to))
		for name: String in d.get("glows", []):
			var node := host.get_parent().get_node_or_null(name)
			if node is Sprite2D: node.offset = to
	func paint_back() -> void:
		var b: Array = d.back.cell
		var x := float(d.back.at[0])
		var y := float(d.back.at[1])
		var k := int(float(d.join) - y)
		var dx := PackedInt32Array()
		dx.resize(k)
		for i in k: dx[i] = roundi(h.x * clampf((y + i - float(d.top)) / (float(d.join) - float(d.top)), 0.0, 1.0))
		var to := Vector2i(roundi(h.x), roundi(v.x))
		var stones: Array = d.back.get("stones", [])      # 压在棚顶上的石头 [哪列, 多宽, 高出接缝几行]：整块跟着棚子走，不跟绳子，不然一沉就断成两半
		var from := 0
		for q: Array in stones + [[int(b[2]), 0, 0]]:
			host.rows([float(b[0]) + from, b[1], int(q[0]) - from, k], x + from, y, dx)
			if to.y > 0: host.part(float(b[0]) + from, float(b[1]) + k - to.y, int(q[0]) - from, to.y, x + from + to.x, y + k)      # 沉下去，绳子露出来一小截
			if int(q[1]) == 0: break
			host.rows([float(b[0]) + float(q[0]), b[1], q[1], k - int(q[2])], x + float(q[0]), y, dx.slice(0, k - int(q[2])))
			from = int(q[0]) + int(q[1])
		if float(b[3]) > k: host.part(b[0], float(b[1]) + k, b[2], float(b[3]) - k, x + to.x, y + k + to.y)
		for q: Array in stones: host.part(float(b[0]) + float(q[0]), float(b[1]) + k - float(q[2]), q[1], q[2], x + float(q[0]) + to.x, y + k - float(q[2]) + to.y)
		for i in c.size():
			var g: Dictionary = d.loose[i]
			var n := int(g.cell[3])
			var ds := PackedInt32Array()
			ds.resize(n)
			for j in n: ds[j] = roundi(lerpf(h.x, c[i].x, minf((j + 1.0) / n * 1.3, 1.0)))
			host.rows(g.cell, g.at[0], float(g.at[1]) + to.y, ds)
		if d.has("under"): host.cell(d.under.cell, float(d.under.at[0]) + to.x, float(d.under.at[1]) + to.y)
	func paint() -> void: host.cell(d.floor.cell, float(d.floor.at[0]) + roundi(h.x), float(d.floor.at[1]) + roundi(v.x))

# ================================================================ 梯子共用的
class Ladder extends Thing:
	## 中线在哪。d.slope：往下走一像素往右偏多少（晒场下上街的那块长斜板），不写 = 竖直的
	func mid(y: float) -> float: return float(d.x) + float(d.get("slope", 0.0)) * (y - float(d.y0))
	func setup() -> void:
		var a := minf(mid(d.y0), mid(d.y1))
		box = Rect2(a - 24.0, float(d.y0) - 24.0, absf(mid(d.y1) - mid(d.y0)) + 48.0, float(d.y1) - float(d.y0) + 48.0)
	func has_ladder(f: Vector2) -> bool: return absf(f.x - mid(f.y)) < 7.0 and f.y > float(d.y0) - 4.0 and f.y < float(d.y1) + 4.0
	func rung(y: float) -> int:
		var best := 0
		for i: int in d.rungs.size(): if absf(float(d.rungs[i].y) - y + 1.0) < absf(float(d.rungs[best].y) - y + 1.0): best = i
		return best

# ================================================================ 靠着的木梯
## 不弯。踩到的那档沉 1 像素；抓上去、每爬三档，梯子头离开墙一点再磕回去
class Lean extends Ladder:
	var s := PackedVector2Array()              # 每一档：沉多少、速度
	var k := Vector2.ZERO                      # 梯子头离墙多远、速度
	func rule() -> String: return "木梯"
	func setup() -> void:
		super()
		s.resize(d.rungs.size())
	func settle() -> void:
		s.fill(Vector2.ZERO)
		k = Vector2.ZERO
		rest = true
	func tilt() -> float: return maxf(k.x, 0.0) / (float(d.y1) - float(d.y0))
	func lean(y: float) -> int: return roundi(maxf(k.x, 0.0) * clampf((float(d.y1) - y) / (float(d.y1) - float(d.y0)), 0.0, 1.1))
	func step(dt: float) -> bool:
		var feet := {}
		for b: Body in host.who:
			if b.climb != self:
				if b.on == self:
					b.on = null
					b.foot = -1
				continue
			var foot := rung(b.y)
			var first := b.on != self
			feet[foot] = true
			if first or foot != b.foot:
				rest = false
				if first or foot % 3 == 0: k.y += float(r.grab if first else r.step) * b.weight * float(r.knock) * TAU
				if host.rng.randf() < 0.25: host.grain(mid(b.y), b.y, 1)
			b.on = self
			b.foot = foot
		if rest: return false
		var still := feet.is_empty()
		for i in s.size():
			s[i] = spring(s[i], float(r.press) if feet.has(i) else 0.0, r.freq, r.damp, dt)
			still = still and absf(s[i].x) < 0.2 and absf(s[i].y) < 3.0
		k = spring(k, 0.0, r.knock, r.knock_damp, dt)
		if k.x < 0.0: k = Vector2(0.0, -k.y * 0.45)      # 磕在墙上，弹回来不到一半
		if still and k.x < 0.3 and absf(k.y) < 8.0: settle()
		return true
	func shift(b: Body) -> Vector2i: return Vector2i(lean(b.y - 20.0), clampi(roundi(s[b.foot].x), 0, 1))
	func paint() -> void:
		var dx := PackedInt32Array()
		dx.resize(int(d.side[3]))
		for i in dx.size(): dx[i] = lean(float(d.side_at[1]) + i)
		host.rows(d.side, d.side_at[0], d.side_at[1], dx)
		for i in s.size():
			var g: Dictionary = d.rungs[i]
			host.cell(g.cell, float(g.at[0]) + lean(g.y), float(g.at[1]) + clampi(roundi(s[i].x), 0, 1))

# ================================================================ 一根吊着的绳（绳梯用它，别处吊东西也用它）
## 上头拴死，分成 n 节，x[i]：第 i 节往旁边偏多少（0 在最上头）。底下挂得越重绷得越紧，晃得越小越快。
## 用法：setup(几节, {"gap" 一节多长, "g", "slow" 停得多快, "rough" 不许折, "most" 最多偏多少})；推一把就加 v[i]；每帧 step(dt, 每一节多重)
class Chain:
	var x := PackedFloat32Array()
	var v := PackedFloat32Array()
	var r: Dictionary
	func setup(n: int, rule: Dictionary) -> void:
		r = rule
		x.resize(n)
		v.resize(n)
	func still() -> void:
		x.fill(0.0)
		v.fill(0.0)
	func step(dt: float, mass: PackedFloat32Array) -> void:
		var n := x.size()
		var ten := PackedFloat32Array()        # 第 i 节上面那一截绳有多紧
		var a := PackedFloat32Array()
		ten.resize(n + 1)
		a.resize(n)
		for i in range(n - 1, -1, -1): ten[i] = ten[i + 1] + mass[i] * float(r.g)
		var h := dt / 4.0
		var gap := float(r.gap)
		var most := float(r.most)
		for part in 4:
			for i in n:
				var ux := x[i - 1] if i > 0 else 0.0
				var uv := v[i - 1] if i > 0 else 0.0
				var wx := x[i + 1] if i < n - 1 else x[i]
				var wv := v[i + 1] if i < n - 1 else v[i]
				a[i] = (ten[i] * (ux - x[i]) + ten[i + 1] * (wx - x[i])) / gap / mass[i] - float(r.slow) * v[i] + float(r.rough) * (uv - 2.0 * v[i] + wv)
			for i in n:
				v[i] += a[i] * h
				x[i] = clampf(x[i] + v[i] * h, -most, most)

# ================================================================ 绳梯
## 上头拴死、下头空着的一串横档。人上面那截几乎是直的，脚底下那截甩得大
class RopeLadder extends Ladder:
	var chain := Chain.new()
	var ys := PackedFloat32Array()
	var dip := PackedVector2Array()
	var w := Vector2.ZERO                      # 整架像钟摆一样荡：最底下偏几像素、多快
	func rule() -> String: return "绳梯"
	func setup() -> void:
		super()
		for g: Dictionary in d.rungs: ys.append(g.y)
		chain.setup(ys.size(), r)
		dip.resize(ys.size())
	func settle() -> void:
		chain.still()
		dip.fill(Vector2.ZERO)
		w = Vector2.ZERO
		rest = true
	func off(y: float) -> float: return bend(y) + w.x * clampf((y - float(d.y0)) / (float(d.y1) - float(d.y0)), 0.0, 1.05)
	func bend(y: float) -> float:
		var x := chain.x
		if y <= ys[0]: return x[0] * clampf((y - float(d.y0)) / (ys[0] - float(d.y0)), 0.0, 1.0)
		for i in ys.size() - 1: if y <= ys[i + 1]: return lerpf(x[i], x[i + 1], (y - ys[i]) / (ys[i + 1] - ys[i]))
		return x[-1] + (x[-1] - x[-2]) * (y - ys[-1]) / (ys[-1] - ys[-2])
	func step(dt: float) -> bool:
		var n := ys.size()
		var feet := {}
		for b: Body in host.who:
			if b.climb != self:
				if b.on == self:
					b.on = null
					b.foot = -1
				continue
			var foot := rung(b.y)
			feet[foot] = b.weight
			rest = false
			if b.on != self:                   # 刚抓上去
				for i in n: chain.v[i] += float(r.grab) * b.weight * (i + 1) / n
				w.y += float(r.sway) * b.weight * (1.0 if b.y > (float(d.y0) + float(d.y1)) / 2.0 else -1.0)
			elif foot != b.foot and host.rng.randf() < 0.3: host.grain(mid(b.y), b.y, 1)
			b.on = self
			b.foot = foot
			if absf(b.vy) > 1.0:               # 左一把右一把，身子跟着偏
				var was := int(b.walk / float(r.beat) * 2.0)
				b.walk += dt
				if int(b.walk / float(r.beat) * 2.0) != was: w.y += float(r.sway) * b.weight * (1.0 if was % 2 else -1.0)      # 每换一把手，整架往另一边让一下
				for i in range(maxi(foot - 2, 0), foot + 1): chain.v[i] += float(r.push) * b.weight * cos(b.walk / float(r.beat) * TAU) * dt
		if rest: return false
		var mass := PackedFloat32Array()
		mass.resize(n)
		mass.fill(1.0)
		for foot: int in feet: for i in range(maxi(foot - 2, 0), foot + 1): mass[i] += float(r.body) * float(feet[foot]) / 3.0
		chain.step(dt, mass)
		for i in n: dip[i] = spring(dip[i], float(r.press) if feet.has(i) else 0.0, 6.0, 0.35, dt)
		w = spring(w, 0.0, float(r.sway_freq), float(r.sway_damp), dt)
		if feet.is_empty() and calm(chain.x, 0.35) and calm(chain.v, 4.0) and absf(w.x) < 0.4 and absf(w.y) < 3.0: settle()
		return true
	func shift(b: Body) -> Vector2i: return Vector2i(roundi(off(b.y - 18.0)), clampi(roundi(dip[b.foot].x), 0, 2))
	func paint() -> void:
		var dx := PackedInt32Array()
		dx.resize(int(d.side[3]))
		for i in dx.size(): dx[i] = roundi(off(float(d.side_at[1]) + i))
		host.rows(d.side, d.side_at[0], d.side_at[1], dx)
		for i in ys.size():
			var g: Dictionary = d.rungs[i]
			host.cell(g.cell, float(g.at[0]) + roundi(off(ys[i])), float(g.at[1]) + clampi(roundi(dip[i].x), 0, 2))

# ================================================================ 码头
## 一块板一根弹簧。踩着的沉 1、2 像素，旁边的带下去一点；落地时一圈往外传。搁在板上的东西跟着板走，吊着的灯跟着抖。
class Deck extends Thing:
	const SIT := ["菜筐", "绳堆", "绞盘"]
	var sit: Array[Dictionary] = []            # 搁在板上跟着走的
	var firm := PackedFloat32Array()           # 两头架在实处，沉得少
	var s := PackedVector2Array()
	var mid := PackedFloat32Array()
	var wait: Array[Vector3] = []              # 往外传的那一圈：还要多久、第几块、多大劲
	var hangs: Array[Hang] = []
	var path := PackedVector2Array()           # 斜的台子：走线。平的是空的，就用 d.y
	var soft := 1.0                            # 草棚布棚的顶比木板软
	var _ys := PackedInt32Array()
	var _low := {}                             # 搁在板上的小物件（town.gd 管的）：名字 → 这会儿挪了几像素
	func rule() -> String: return "码头"
	func setup() -> void:
		s.resize(d.planks.size())
		for g: Array in d.planks: mid.append((float(g[0]) + float(g[1])) / 2.0)
		for m in mid: firm.append(clampf(0.35 + minf(m - float(d.x0), float(d.x1) - m) / 40.0, 0.0, 1.0))
		var on: Dictionary = d.get("things", {})
		for name: String in SIT: if on.has(name): sit.append(on[name])
		if on.has("灯"): hangs = [Hang.new(on["灯"], 2462.0, 2213.0, 4.0, host.rules["吊灯"])]
		for g: Dictionary in d.get("hang", []): hangs.append(Hang.new(g, g.x, g.y, g.long, host.rules["吊灯"]))      # 拴在板底下的桶
		for p: Array in d.get("line", []): path.append(Vector2(p[0], p[1]))
		soft = float(d.get("soft", 1.0))
		box = Rect2(float(d.x0) - 8.0, float(d.y) - 110.0, float(d.x1) - float(d.x0) + 60.0, 170.0)
	func settle() -> void:
		s.fill(Vector2.ZERO)
		wait.clear()
		for h in hangs: h.a = Vector2.ZERO
		rest = true
		_carry()
	func _carry() -> void:
		for h in hangs: if h.g.has("long"): h.sink = roundi(off(h.x))
		for g: Array in d.get("riders", []):
			var to := roundi(off(g[1]))
			if to == int(_low.get(g[0], 0)): continue
			_low[g[0]] = to
			host.nudge(g[0], Vector2(0, to))
		for h: Array in d.get("hold", []):     # 跨块的大图
			var to := roundi(off(h[1]))
			if to == int(_low.get(h[0], 0)): continue
			_low[h[0]] = to
			host.hung(h[0], to)
	func idx(x: float) -> int:
		var j := clampi(mid.bsearch(x), 1, mid.size() - 1)
		return j if mid[j] - x < x - mid[j - 1] else j - 1
	func floor_y(x: float) -> float:
		if x < float(d.x0) or x >= float(d.x1): return INF
		if path.is_empty(): return float(d.y)
		for i in range(1, path.size()):
			if x <= path[i].x: return lerpf(path[i - 1].y, path[i].y, (x - path[i - 1].x) / (path[i].x - path[i - 1].x))
		return path[-1].y
	## 板是连着弯的：两块板中间那点到那点拉直线
	func off(x: float) -> float:
		var j := clampi(mid.bsearch(x) - 1, 0, mid.size() - 2)
		return lerpf(s[j].x, s[j + 1].x, clampf((x - mid[j]) / (mid[j + 1] - mid[j]), 0.0, 1.0))
	func sag(x: float) -> float: return off(x) if floor_y(x) != INF else 0.0
	func stand(x: float) -> int: return roundi(floor_y(x)) + roundi(sag(x))
	func step(dt: float) -> bool:
		var press := PackedFloat32Array()
		press.resize(s.size())
		var on := false
		for b: Body in host.who:
			var y := floor_y(clampf(b.x, float(d.x0), float(d.x1) - 0.1))
			if not b.ground or b.x < float(d.x0) - 4.0 or b.x > float(d.x1) + 4.0 or absf(b.y - y) >= 3.0:
				if b.on == self:
					b.on = null
					b.foot = -1
				continue
			on = true
			var i := idx(b.x)
			if b.hit > 0.0:
				host.grain(b.x, y + 17.0, int(float(r.crumbs) * b.weight * clampf(b.hit / 300.0, 0.3, 1.2)))
				for j in mid.size():
					var far := absf(mid[j] - b.x)
					if far < float(r.spread): wait.append(Vector3(far / float(r.speed), j, b.hit * b.weight * float(r.land) * soft * firm[j] * (1.0 - far / float(r.spread))))
				for h in hangs: h.shake(b.hit * b.weight, b.x)
			elif b.on == self and i != b.foot and host.rng.randf() < 0.45: host.grain(mid[i], y + 17.0, 1)
			b.on = self
			b.foot = i
			for j in mid.size(): press[j] = maxf(press[j], firm[j] * soft * float(r.press) * b.weight * pow(cos(minf(absf(mid[j] - b.x) / float(r.wide), 1.0) * PI / 2.0), 2.0))
		if on or not wait.is_empty(): rest = false
		var moved := false
		for h in hangs: moved = h.step(dt, host.who) or moved
		if rest: return moved
		for i in range(wait.size() - 1, -1, -1):
			wait[i].x -= dt
			if wait[i].x > 0.0: continue
			s[int(wait[i].y)].y += wait[i].z * float(r.freq)
			wait.remove_at(i)
		var still := not on and wait.is_empty()
		for j in s.size():
			s[j] = spring(s[j], press[j], r.freq, r.damp, dt)
			s[j].x = clampf(s[j].x, -1.0, float(r.most) * soft)
			still = still and absf(s[j].x) < 0.3 and absf(s[j].y) < 4.0
		if still:                              # 板停了，灯和筐还可以接着晃
			s.fill(Vector2.ZERO)
			rest = true
		_carry()
		return true
	func paint_back() -> void:
		var x0 := int(d.x0)
		if d.name == "剃头摊":
			# 横梁坐在石阶和桥墩上，斜撑承托两头，板面仍随脚步微弯。
			for side in [-1, 1]:
				var base := Vector2(x0 - 47 if side < 0 else int(d.x1) + 35, d.y + 44)
				var end := Vector2(x0 + 36 if side < 0 else int(d.x1) - 29, d.y + 5)
				host.draw_rect(Rect2(base - Vector2(6,4), Vector2(12,9)), Color("361b1a"))
				host.draw_rect(Rect2(base - Vector2(6,5), Vector2(12,2)), Color("976346"))
				PIXEL_TURN.bar(host, base, end, 7, Color("382020"))
				host.draw_rect(Rect2(base - Vector2.ONE, Vector2(2,2)), Color("d69b67"))
				PIXEL_TURN.bar(host, base - Vector2(0,2), end - Vector2(0,2), 2, Color("855339"))      # 两格厚：台阶和台阶之间才有边挨着，不会断成一截一截
				host.draw_rect(Rect2(end - Vector2(8,2), Vector2(16,5)), Color("502820"))
				host.draw_rect(Rect2(end, Vector2(2,2)), Color("c8925a"))
		_ys.resize(int(d.x1) - x0)
		_ys.fill(host.GAP)
		var a := clampi(floori(host.view.position.x) - x0, 0, _ys.size())      # 只画镜头跟前的
		var b := clampi(ceili(host.view.end.x) - x0, a, _ys.size())
		if rest: for i in range(a, b): _ys[i] = int(d.y)
		else:
			var j := clampi(mid.bsearch(x0 + a) - 1, 0, mid.size() - 2)
			for i in range(a, b):
				while j < mid.size() - 2 and x0 + i > mid[j + 1]: j += 1
				_ys[i] = int(d.y) + roundi(lerpf(s[j].x, s[j + 1].x, clampf((x0 + i - mid[j]) / (mid[j + 1] - mid[j]), 0.0, 1.0)))
		for g in sit:
			var from := int(g.at[0]) + 3 - x0
			var low := -1
			for i in range(from, from + int(g.cell[2]) - 6): low = maxi(low, _ys[i] - int(d.y))
			host.cell(g.cell, g.at[0], float(g.at[1]) + low)      # 板沉多少它就沉多少，不另外封顶，不然会悬在板上头
		for h in hangs: h.paint(host)
	func paint() -> void:
		host.strip(d.deck, int(d.deck_top), int(d.x0), _ys)
		if d.has("cord"): host.cell(d.cord.cell, d.cord.at[0], float(d.cord.at[1]) + roundi(off(d.cord.x)))      # 拴着这块台子的绳，跟着往下坠
	func paint_lit(on: Node2D) -> void: for h in hangs: h.paint_lit(on, host.tex)

# ================================================================ 能站的树枝
## 一头长在树干上，越往梢上走沉得越多，跳上去整根上下颤几下。梢上那团叶子跟着沉，每一小簇抖得不一样；拴在枝上的秋千、陶铃跟着上下；掉两三片叶子。
## x0、x1 = 能站的那段；tip、root = 从梢到根，根那头一点不动。叶子那张盖在原画上面，停着的时候和原画一样
class Bough extends Thing:
	const CLUMP := 7                           # 一簇叶子多宽
	var a := Vector2.ZERO                      # 梢沉多少、速度
	var q := Vector2.ZERO                      # 叶子抖多大、速度
	var leaves: Array[Array] = []              # 掉着的叶子：[从哪列掉, 多高, 从第几拍开始飘, 落地以后还躺多久, 什么颜色]
	var low := 0.0                             # 拴着的那几件上次挪了几像素（加起来，变了才挪）
	var ys := PackedInt32Array()
	func rule() -> String: return "树枝"
	func setup() -> void: box = Rect2(float(d.leaf_at[0]) - 8.0, float(d.y) - 60.0, float(d.root) - float(d.leaf_at[0]) + 40.0, float(d.ground) - float(d.y) + 70.0)
	func settle() -> void:
		a = Vector2.ZERO
		q = Vector2.ZERO
		leaves.clear()
		rest = true
		_carry()
	func _carry() -> void:
		var sum := 0.0
		for h: Array in d.hold: sum += roundi(off(h[1])) * (1.0 + float(h[1]) / 1000.0)
		if sum == low: return
		low = sum
		for h: Array in d.hold: host.hung(h[0], roundi(off(h[1])))
	func reach(x: float) -> float: return clampf((float(d.root) - x) / (float(d.root) - float(d.tip)), 0.0, 1.0)
	func off(x: float) -> float: return a.x * pow(reach(x), float(r.bow))
	func floor_y(x: float) -> float: return float(d.y) if x >= float(d.x0) and x < float(d.x1) else INF
	func sag(x: float) -> float: return off(x) if floor_y(x) != INF else 0.0
	func stand(x: float) -> int: return int(d.y) + roundi(sag(x))
	func step(dt: float) -> bool:
		var to := 0.0
		for b: Body in host.who:
			if not b.ground or not carries(Vector2(b.x, b.y)):
				if b.on == self:                   # 走开、跳起来：枝子往上弹
					b.on = null
					b.foot = -1
					q.y += 9.0 * b.weight
				continue
			rest = false
			var k := (0.3 + 0.7 * reach(b.x)) * b.weight
			to = maxf(to, float(r.press) * k)
			var foot := int(b.x / 14.0)
			if b.hit > 0.0:
				a.y += b.hit * k * float(r.land) * float(r.freq)
				q.y += b.hit * k * float(r.leaf) * float(r.leaf_freq)
				if b.weight >= 1.0: for i in host.rng.randi_range(2, 3): _drop(b.x)
			elif foot != b.foot:
				q.y += 14.0 * k
				if b.on == self and host.rng.randf() < 0.12: _drop(b.x)
			b.on = self
			b.foot = foot
		if rest: return false
		a = spring(a, to, r.freq, r.damp, dt)
		a.x = clampf(a.x, -1.0, float(r.most))
		q = spring(q, 0.0, r.leaf_freq, r.leaf_damp, dt)
		q.x = clampf(q.x, -1.6, 1.6)
		for i in range(leaves.size() - 1, -1, -1):
			var g: Array = leaves[i]
			if g[1] < float(d.ground):
				g[1] = minf(g[1] + float(r.fall) * (1.0 + 0.45 * cos(g[2] * 2.0)) * dt, float(d.ground))
				g[2] += dt * 2.7
			else: g[3] -= dt
			if g[3] <= 0.0: leaves.remove_at(i)
		_carry()
		if to == 0.0 and leaves.is_empty() and absf(a.x) < 0.3 and absf(a.y) < 3.0 and absf(q.x) < 0.3 and absf(q.y) < 3.0: settle()
		return true
	func _drop(x: float) -> void:
		if leaves.size() < 7: leaves.append([minf(x, 500.0) + host.rng.randf_range(-26.0, 14.0), float(d.y) - 3.0 + host.rng.randf_range(0.0, 6.0), host.rng.randf_range(0.0, TAU), float(r.lie), host.rng.randi() % d.green.size()])
	func paint() -> void:
		ys.resize(int(d.bough[2]))
		for i in ys.size(): ys[i] = roundi(off(float(d.bough_at[0]) + i))
		host.strip(d.bough, int(d.bough_at[1]), int(d.bough_at[0]), ys)
		ys.resize(int(d.leaf[2]))
		for i in ys.size():
			var x := float(d.leaf_at[0]) + i
			var with: float = a.x * clampf((float(d.leaf_to) - x) / (float(d.leaf_to) - float(d.tip)), 0.0, 1.0)      # 离梢越远，跟得越少
			ys[i] = clampi(roundi(with + q.x * sin(float(floori(x / CLUMP)) * 2.3)), -1, 5)
		host.strip(d.leaf, int(d.leaf_at[1]), int(d.leaf_at[0]), ys)
		for g in leaves:
			var turn: float = cos(g[2])            # 左右飘，飘到头的时候翻个面
			var flat: bool = absf(turn) > 0.45 or g[1] >= float(d.ground)
			host.draw_rect(Rect2(roundf(g[0] + 7.0 * sin(g[2])), roundf(g[1]), 3.0 if flat else 2.0, 1.0 if flat else 2.0), Color(str(d.green[g[4]])))

## 屋里挂着、吊着的（云/tools/sand_town/踩上去会动/吊着.py 抠的）：屋里没有风，平时一动不动。她从跟前走过带一下，在楼上落地震一下，自己荡着停。
##   没写 house 的是露天的（赶集路口那块路牌）：另外有风，和 sway.gd 是同一阵。写了 draft 的挂在风口上，一直轻轻飘。
##   写了 sound 的碰着会响（瓦片、茶碗、牙、钥匙牌），只有她听见，不惊动警察。
##   摆 = 整件斜着荡，布 = 越往下越软、下摆慢半拍。叶 = 横着长的叶子，一列一列上下动，hold 是叶根在哪一列，long 往左长的是负数。隔着墙在街上走不算。看样子的 看吊着.py 照这里抄，改一边要改另一边
class Dangle extends Thing:
	const SWAY := preload("res://planets/scripts/sway.gd")
	const BEAT := 0.1                          # 作者定的：动画一拍 100 毫秒
	const HALF := 9.0
	const GUST := 44.0                         # 门那一下风够得着多远
	const SMALL := 3.4                         # 小件平时只荡一两格，和风里晃的分不出来：门摔上那一下最少按这么多格推
	var a: Array[Vector2] = []                 # 每件荡到哪、多快
	var tail: Array[Vector2] = []              # 布的下摆，跟在后头
	var cap := PackedFloat32Array()            # 这会儿最多荡几格：平时就是 most
	var on: Array[bool] = []
	var off: Array[PackedInt32Array] = []      # 每件每行挪几格
	var t := 0.0
	var grapes: Texture2D
	var tie: Bridge = null                     # 吊在哪座桥的架子上：桥歪它就荡（葡萄桥的叶子和葡萄）
	var lean := PackedFloat32Array()           # 架子这会儿倒了几像素
	var seat := 0.0                            # 搭在小物件上的（with）：它这会儿沉了几格。它没摆出来就是 INF，布也不画
	func rule() -> String: return "吊着"
	func setup() -> void:
		if d.get("name", "") == "葡萄": grapes = load("res://planets/art/newlook/lianggou/葡萄串.png")
		for g: Dictionary in d.bits:
			var q := Rect2(g.at[0], g.at[1], g.cell[2], g.cell[3])
			box = q if box.size == Vector2.ZERO else box.merge(q)
			a.append(Vector2.ZERO)
			tail.append(Vector2.ZERO)
			lean.append(0.0)
			cap.append(float(g.most))
			on.append(false)
			var rows := PackedInt32Array()
			rows.resize(int(g.cell[2] if g.kind == "叶" else g.cell[3]))
			off.append(rows)
			if g.has("lamp"):                   # 光照得比灯远：灯在画面外头，光还在里头也要画
				var glow: Dictionary = g.lamp.glow
				for c: Array in glow.cells.map(func(k: Array) -> Array: return k[0]): box = box.merge(Rect2(glow.at[0], glow.at[1], c[2], c[3]))
		box = box.grow(8.0)
	func settle() -> void:
		rest = true
		for i in a.size():
			a[i] = Vector2.ZERO
			tail[i] = Vector2.ZERO
			lean[i] = 0.0
			cap[i] = float(d.bits[i].most)
			on[i] = false
			off[i].fill(0)
	func gust(hole: Rect2, power: float) -> void:
		if d.has("house"): return                # 屋里的，外头看不见
		for i in a.size():
			var g: Dictionary = d.bits[i]
			var l := float(g.at[0])
			var r1 := l + float(g.cell[2])
			var gap := maxf(maxf(l - hole.end.x, hole.position.x - r1), 0.0)
			if float(g.most) <= 0.0 or gap >= GUST or float(g.at[1]) + float(g.cell[3]) < hole.position.y - GUST or float(g.at[1]) > hole.end.y: continue
			var far := maxf(float(g.most), SMALL) * absf(power) * (1.0 - 0.5 * gap / GUST)
			cap[i] = maxf(cap[i], far)
			a[i].y += (1.0 if (l + r1) / 2.0 > hole.get_center().x else -1.0) * signf(power) * far * TAU / float(g.period)
	func step(dt: float) -> bool:
		var out := not d.has("house")
		var inside: bool = out or host.area.town.inside(str(d.house))
		if rest and not inside: return false
		var moved: bool = d.has("with") and _follow()
		var me: Body = host.me
		if d.has("tie") and tie == null: for o: Thing in host.things: if o.d.name == d.tie: tie = o
		rest = true
		for i in a.size():
			var g: Dictionary = d.bits[i]
			var l := float(g.at[0])
			var r1 := l + float(g.cell[2])
			var top := float(g.at[1])
			var low := top + float(g.cell[3])
			var w := TAU / float(g.period)
			var near: bool = inside and me.x > l - HALF and me.x < r1 + HALF and me.y > top - 6.0 and me.y < low + float(r.reach)
			if near and not on[i] and absf(me.vx) > 15.0:      # 碰得到的（头够着它）荡得开，只是从底下走过的带一点风
				a[i].y += signf(me.vx) * float(g.most) * w * me.brush() * (1.0 if low > me.y - 40.0 else float(r.air))
				cap[i] = maxf(cap[i], float(g.most) * me.brush())
				if g.has("sound"): _clink(g.sound, absf(me.vx))
			on[i] = near
			if inside and me.hit > 0.0 and me.y <= top + 6.0 and me.y > top - 40.0 and absf(me.x - (l + r1) / 2.0) < float(r.wide):      # 她在它头顶的楼板上落地
				a[i].y += (1.0 if me.x < (l + r1) / 2.0 else -1.0) * float(g.most) * w * clampf(me.hit / 340.0, 0.3, 1.0) * float(r.shake)
			if tie:                                 # 架子往这边倒一点，吊着的先落在后头，再荡回来，停下还是直的
				var to := _lean((l + r1) / 2.0)
				a[i].x -= to - lean[i]
				lean[i] = to
			if a[i] == Vector2.ZERO and tail[i] == Vector2.ZERO: continue
			var soft: bool = g.kind != "摆"
			a[i] = Thing.spring(a[i], 0.0, w / TAU, me.calm(float(r.soft_damp) if soft else float(r.damp)), dt)
			a[i].x = clampf(a[i].x, -cap[i], cap[i])
			tail[i] = Thing.spring(tail[i], a[i].x, w / TAU * 1.3, 0.5, dt) if soft else a[i]
			tail[i].x = clampf(tail[i].x, -cap[i] * 1.3, cap[i] * 1.3)
			if (tie == null or tie.rest) and maxf(absf(a[i].x), absf(tail[i].x)) < 0.2 and maxf(absf(a[i].y), absf(tail[i].y)) < 0.2 * w:
				a[i] = Vector2.ZERO
				tail[i] = Vector2.ZERO
				cap[i] = float(g.most)
			else: rest = false
		if d.get("lamps", false): moved = _lamps() or moved
		t += dt
		if t < BEAT and (out or not rest or d.bits[0].has("draft")): return moved
		t = 0.0
		for i in a.size(): moved = _rows(i) or moved
		return moved
	func _follow() -> bool:
		var town: Node = host.area.town
		var to := INF
		if town._index.has(d.with):
			var node: Variant = town.props[town._index[d.with]].node
			if is_instance_valid(node) and node is Sprite2D and node.visible: to = node.offset.y
		if to == seat: return false
		seat = to
		return true
	## 桥板在这儿歪了多少，立在板上的架子就跟着往那边倒多少
	func _lean(x: float) -> float: return 0.0 if tie.rest else (tie.sag(x + 24.0) - tie.sag(x - 24.0)) / 48.0 * float(r.pole)
	## 走快了才碰得响：一声，跑着的荡回来再轻轻一声。s = [声音, 多响, 多尖]。一串里只响一件，刚响过也不响
	func _clink(s: Array, fast: float) -> void:
		var now: float = host.main.clock
		if fast < float(r.loud) or absf(now - host.rang) < float(r.quiet) or host.area.touches.is_empty(): return
		host.rang = now
		var ear: Node = host.area.touches[0]
		var high := float(s[2]) if s.size() > 2 else 1.0
		ear.sfx(s, ear.view.get_center().x, 0.0, high)
		if fast > float(r.twice): ear.sfx(s, ear.view.get_center().x, -7.0, high * 1.06, float(r.again))
	func _rows(i: int) -> bool:
		var g: Dictionary = d.bits[i]
		var soft: bool = g.kind != "摆"
		if g.has("shade"): return _shade(i, float(off[int(g.shade)][-1]) * 0.5)
		var wind := 0.0
		var low := 0.0
		if not d.has("house"):
			var u: float = floorf(host.main.clock / BEAT + 0.00001) * BEAT - (host.where.x + float(g.at[0]) + float(g.cell[2]) / 2.0) / 95.0 + 50.0 - float(g.late)
			var still: float = host.area.stream._still()
			var blow := float(g.get("blow", g.most))      # 风里最多荡几格；没写就和人碰的一样
			wind = SWAY.wave(u, float(g.period)) * blow * still
			low = SWAY.wave(u - float(g.period) * 0.16, float(g.period)) * blow * still if soft else wind
		elif g.has("draft"):
			var u: float = floorf(host.main.clock / BEAT + 0.00001) * BEAT - float(g.late)
			wind = float(g.most) * (0.35 + 0.4 * sin(TAU * u / 1.7) + 0.2 * sin(TAU * u / 0.8))
			low = float(g.most) * (0.35 + 0.4 * sin(TAU * (u - 0.25) / 1.7) + 0.2 * sin(TAU * (u - 0.25) / 0.8))
		var moved := false
		for k in off[i].size():
			var q := clampf((k + float(g.at[0] if g.kind == "叶" else g.at[1]) - float(g.hold)) / float(g.long), 0.0, 1.0)
			var x := roundi(lerpf(a[i].x + wind, tail[i].x + low, q) * pow(q, 1.3)) if soft else roundi((a[i].x + wind) * (sin(PI * q) if g.has("pin") else q))      # pin：两头都拴着，只鼓当中（垂根）
			if x != off[i][k]:
				off[i][k] = x
				moved = true
		return moved
	## 墙上的影子：跟着第几件，晚一拍、幅度一半。它排在那件前头，所以这会儿读到的是那件上一拍的样子
	func _shade(i: int, far: float) -> bool:
		var g: Dictionary = d.bits[i]
		var moved := false
		for k in off[i].size():
			var x := roundi(far * clampf((k + float(g.at[1]) - float(g.hold)) / float(g.long), 0.0, 1.0))
			if x != off[i][k]:
				off[i][k] = x
				moved = true
		return moved
	## 挂着的灯（g.lamp）：火苗跟着灯走；墙上那团光按灯偏了几格换一张，亮几档跟着火苗跳。d.wall = 靠着哪间屋，前墙淡掉光也淡
	##   g.lamp.with = [件, 样]：灯归凉沟那份画（盆码头的灯），这里只画光，跟着它偏
	var _lit_k := 1.0
	var _aside := 0
	func _flick(i: Dictionary) -> int:
		var gone := fmod(host.main.clock * 1000.0, float(i.sum))
		for k in i.ms.size():
			gone -= float(i.ms[k])
			if gone < 0.0: return k
		return i.ms.size() - 1
	func _lamps() -> bool:
		var moved := false
		for g: Dictionary in d.bits:
			if not g.has("lamp"): continue
			for q: Dictionary in [g.lamp.fire, g.lamp.glow] if g.lamp.has("fire") else [g.lamp.glow]:
				if not q.has("sum"): q["sum"] = q.ms.reduce(func(sum, v): return sum + v, 0.0)
				var k := _flick(q)
				if k != int(q.get("now", -1)):
					q["now"] = k
					moved = true
			if g.lamp.has("with") and host.area.gou != null:
				for o: Thing in host.area.gou.hang.things:
					if o is Deck and str(o.d.name) == str(g.lamp.with) and not o.hangs.is_empty():
						var to: int = o.hangs[0]._dx(12)
						if to != _aside:
							_aside = to
							moved = true
			host.flick = int(g.lamp.glow.level[int(g.lamp.glow.now)])
		if d.has("wall"):
			var k: float = 1.0 - smoothstep(0.0, 1.0, float(host.area.town.houses[d.wall].hush))
			if k != _lit_k:
				_lit_k = k
				moved = true
		return moved
	func _fire(i: int, on_: Node2D, tone: Color) -> void:
		var q: Dictionary = d.bits[i].lamp.fire
		var c: Array = q.cells[int(q.get("now", 0))]
		var k := int(q.at[1]) - int(d.bits[i].at[1])      # 灯身是一行一行歪的，火光照着的那几行跟它同一行歪同样多
		host.rows(c, q.at[0], q.at[1], off[i].slice(k, k + int(c[3])), tone, on_)
	func _glow(i: int, on_: Node2D) -> void:
		var q: Dictionary = d.bits[i].lamp.glow
		var tone := Color(1.0, 1.0, 1.0, _lit_k)
		var level := int(q.level[int(q.get("now", 0))])
		var c: Array = q.cells[clampi(off[i][-1] + _aside + int(q.zero), 0, q.cells.size() - 1)][level]
		if c[2] > 0: on_.draw_texture_rect_region(host.tex, Rect2(q.at[0], q.at[1], c[2], c[3]), Rect2(c[0], c[1], c[2], c[3]), tone)
		if not d.bits[i].lamp.has("fire"): return
		host.rows(q.body[level], d.bits[i].at[0], d.bits[i].at[1], off[i], tone, on_)
		_fire(i, on_, tone)
	func paint_back() -> void: if d.has("tie"): _all()      # 葡萄在桥的扶手后头
	func paint() -> void: if not d.has("tie"): _all()
	func _all() -> void:
		if seat == INF: return
		var bunch := 0
		for i in a.size():
			var bit: Dictionary = d.bits[i]
			if grapes and bit.kind == "摆":
				host.rows([bunch * 32, 0, bit.cell[2], bit.cell[3]], bit.at[0], bit.at[1] + seat, off[i], Color.WHITE, host, grapes)
				bunch += 1
				continue
			if d.bits[i].kind == "叶": host.thread(d.bits[i].cell, int(d.bits[i].at[1]), d.bits[i].at[0], off[i], true)
			else: host.rows(d.bits[i].cell, d.bits[i].at[0], d.bits[i].at[1] + seat, off[i], Color.WHITE, host, null, true)
			if d.bits[i].has("lamp") and d.bits[i].lamp.has("fire"): _fire(i, host, Color.WHITE)
	func paint_lit(on_: Node2D) -> void:
		for i in a.size(): if d.bits[i].has("lamp"): _glow(i, on_)
		for i in a.size(): if d.bits[i].has("eve"): host.rows(d.bits[i].eve[host.flick] if d.bits[i].eve[0] is Array else d.bits[i].eve, d.bits[i].at[0], d.bits[i].at[1], off[i], Color.WHITE, on_)

## 种在地里、爬满竿子的一面（凉沟沟底的豆架）：贴着地的不动，越高越软，风从底下一格一格传上去。
##   她钻过去，身子碰着的那一截往她走的那边带一下，荡两下停。一面分几丛，各晃各的，切在只剩横绳的地方，两边多留几格叠着，晃开了也不露缝
class Rooted extends Thing:
	const SWAY := preload("res://planets/scripts/sway.gd")
	const BEAT := 0.1
	const BODY := 22.0                         # 她身子中间离脚多高
	var a: Array[Vector2] = []                 # 给她带歪了多少、多快
	var hit_y := PackedFloat32Array()          # 带在哪一行
	var on: Array[bool] = []
	var shiver := PackedFloat32Array()         # 叶子还抖多厉害，1 → 0
	var off: Array[PackedInt32Array] = []
	var t := 0.0
	func rule() -> String: return "扎根的"
	func setup() -> void:
		for g: Dictionary in d.bits:
			var q := Rect2(g.at[0], g.at[1], g.cell[2], g.cell[3])
			box = q if box.size == Vector2.ZERO else box.merge(q)
			a.append(Vector2.ZERO)
			hit_y.append(float(d.foot) - BODY)
			shiver.append(0.0)
			on.append(false)
			var rows := PackedInt32Array()
			rows.resize(int(g.cell[3]))
			off.append(rows)
		if d.has("dips"): box.end.y += 60.0      # 倒影在它脚底下
		box = box.grow(6.0)
	func settle() -> void:
		rest = true
		for i in a.size():
			a[i] = Vector2.ZERO
			shiver[i] = 0.0
			on[i] = false
			off[i].fill(0)
	func step(dt: float) -> bool:
		var me: Body = host.me
		rest = false                           # 有风，在镜头里就一直算
		for i in a.size():
			var g: Dictionary = d.bits[i]
			var x := me.x - float(g.at[0])
			var near: bool = x > 0.0 and x < float(g.cell[2]) and me.y > float(g.at[1]) and me.y < float(d.foot) + 12.0
			if near: hit_y[i] = me.y - BODY
			var push := float(g.get("push", r.push))      # 轻的（葱、菜叶）晃得快停得也快，重的（豆架、高粱）慢：每件自己写，没写用 hang.json 的
			var freq := float(g.get("freq", r.freq))
			if near and absf(me.vx) > 15.0: a[i].y += signf(me.vx) * push * TAU * freq * me.brush() * (0.7 if not on[i] else 2.2 * dt)      # 钻进去碰一下，走在里头一路带着
			shiver[i] = 1.0 if near and absf(me.vx) > 15.0 else maxf(shiver[i] - dt / float(r.shiver) * (2.5 if me.hidden else 1.0), 0.0)
			on[i] = near
			a[i] = Thing.spring(a[i], 0.0, freq, me.calm(float(g.get("damp", r.damp))), dt)
			a[i].x = clampf(a[i].x, -push * 1.5, push * 1.5)
		_dip()
		t += dt
		if t < BEAT: return false
		t = 0.0
		var moved := false
		for i in a.size(): moved = _rows(i) or moved
		if d.has("prop") and _stands() != _there:
			_there = not _there
			moved = true
		_wet = _wet or moved
		return moved
	func _rows(i: int) -> bool:
		var g: Dictionary = d.bits[i]
		var tall := float(d.foot) - float(g.at[1])
		var u: float = floorf(host.main.clock / BEAT + 0.00001) * BEAT - (host.where.x + float(g.at[0]) + float(g.cell[2]) / 2.0) / 95.0 + 50.0
		var still: float = host.area.stream._still() * float(g.get("blow", r.most))
		var beat := floori(host.main.clock / BEAT) % 1000
		var moved := false
		for k in off[i].size():
			var up := clampf(1.0 - k / tall, 0.0, 1.0)      # 离地几成
			var y := (float(g.at[1]) + k - hit_y[i]) / float(r.wide)
			var x := roundi(SWAY.wave(u - up * float(r.late), float(g.period)) * still * pow(up, 1.4) + (a[i].x + shiver[i] * 0.9 * sin(floorf(k / 5.0) * 2.1 + float(beat) * 2.6 + i)) * exp(-y * y) * minf(up * 12.0, 1.0))      # 一片叶子大约五行高，挨着的各抖各的
			if x != off[i][k]:
				off[i][k] = x
				moved = true
		return moved
	func paint() -> void:
		if d.has("prop") and not _stands(): return
		for i in a.size(): host.rows(d.bits[i].cell, d.bits[i].at[0], d.bits[i].at[1], off[i], Color.WHITE, host, null, true)
	## d.prop = 它本来是镇上的一件小物件（能变成它）：摆着的那张藏起来，由这里画。给拿走了、挪开了、图还没读进来，这里就不画
	var _there := false
	func _stands() -> bool:
		var town: Node = host.area.town
		if not town.has_prop(d.prop): return false
		var p: Dictionary = town.props[town._index[d.prop]]
		var node: Variant = p.node
		if not is_instance_valid(node) or not node is Sprite2D: return false
		var home: bool = host.area.v(p.spec.at) == p.born      # 给碰走了、放到别处去了：那边照平常的小物件画，老地方不画
		node.self_modulate.a = 0.0 if home else 1.0
		if not home: return false
		return node.is_visible_in_tree()
	## g.dip = 照在凉沟泉眼水里的那一份（lianggou.gd 的 倒影5 里抠出来的）：夹在倒影和水面中间，水波照旧一格一格换，再跟着岸上那棵歪
	var _dips: Array[Dictionary] = []
	func _dip() -> void:
		if not d.has("dips") or host.area.gou == null: return
		if _dips.is_empty():
			for q: Dictionary in host.area.gou._refs:
				if not d.dips.has(str(q.node.name)): continue
				var n := Node2D.new()
				n.name = "晃着的倒影"
				q.node.get_parent().add_child(n)
				q.node.get_parent().move_child(n, q.node.get_index() + 1)
				var one := {"from": q.node, "node": n, "spec": d.dips[str(q.node.name)], "frame": -1}
				n.draw.connect(_draw_dip.bind(one))
				_dips.append(one)
		for q in _dips:
			q.node.visible = q.from.visible and q.from.texture != null
			q.node.position = q.from.position
			q.node.material = q.from.material
			q.node.self_modulate = q.from.self_modulate      # 傍晚乘的颜色
			if q.node.visible and (q.frame != q.from.frame or _wet):
				q.frame = q.from.frame
				q.node.queue_redraw()
		_wet = false
	var _wet := true
	func _draw_dip(q: Dictionary) -> void:
		if q.frame < 0: return
		var c: Array = q.spec.cells[q.frame]
		var o := off[0]
		var i := 0
		while i < int(c[3]):
			var k := o[clampi(o.size() - 1 - int(i * float(q.spec.tall)), 0, o.size() - 1)]
			var j := i + 1
			while j < int(c[3]) and o[clampi(o.size() - 1 - int(j * float(q.spec.tall)), 0, o.size() - 1)] == k: j += 1
			q.node.draw_texture_rect_region(host.tex, Rect2(float(q.spec.at[0]) + k, float(q.spec.at[1]) + i, c[2], j - i), Rect2(c[0], float(c[1]) + i, c[2], j - i))
			i = j

## 一根绳吊着的：整根一起摆。long：从拴着的地方往下多长以后就不再斜（底下是硬东西）
class Hang:
	var g: Dictionary
	var x := 0.0
	var y := 0.0
	var long := 4.0
	var r: Dictionary
	var a := Vector2.ZERO
	var sink := 0                              # 拴在板底下的，板沉多少它跟着低多少
	func _init(thing: Dictionary, at_x: float, at_y: float, hard: float, rule: Dictionary) -> void:
		g = thing
		x = at_x
		y = at_y
		long = hard
		r = rule
	func shake(hit: float, from: float) -> void: a.y += hit * float(r.shake) * float(r.freq) * TAU * (1.0 if from < x else -1.0)
	func step(dt: float, who: Array[Body]) -> bool:
		for b in who: if absf(b.x - x) < 16.0 and b.y - 60.0 < y + 14.0 and y + 14.0 < b.y: a.y += b.vx * float(r["pass"]) * dt * 6.0
		if a == Vector2.ZERO: return false
		a = Thing.spring(a, 0.0, r.freq, r.damp, dt)
		a.x = clampf(a.x, -float(r.most), float(r.most))
		if absf(a.x) < 0.3 and absf(a.y) < 1.0: a = Vector2.ZERO
		return true
	func paint_lit(on: Node2D, tex: Texture2D) -> void:
		if not g.has("lit"): return
		var c: Array = g.lit
		for k in int(c[3]): on.draw_texture_rect_region(tex, Rect2(float(g.at[0]) + _dx(k), float(g.at[1]) + sink + k, c[2], 1.0), Rect2(c[0], float(c[1]) + k, c[2], 1.0))
	func _dx(k: int) -> int: return roundi(a.x * minf((k + float(g.at[1]) - y) / long, 1.0))
	func paint(host: Node2D) -> void:
		var dx := PackedInt32Array()
		dx.resize(int(g.cell[3]))
		for k in dx.size(): dx[k] = _dx(k)
		host.rows(g.cell, g.at[0], float(g.at[1]) + sink, dx, Color(1.0, 1.0, 1.0, 0.0 if g.has("lit") and host.night >= 1.0 else 1.0))      # 点着的那张盖在上头淡进来，这张一直实着，两张都半透就看得见后头的墙
