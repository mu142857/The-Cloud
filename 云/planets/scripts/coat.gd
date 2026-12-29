extends Node2D
## 看包。按 B，主角把大衣往两边一拉（look.show_coat），里子上挂着包里的东西，图标多大就画多大。左右键挑，挑到的晃一下、亮起来，旁边一行小字是它的介绍；
## E 放在脚边，还能捡回来；再按 B 合上。跳、躲、上下、按住左右走开，都当场合上。没有满屏的格子。
## 拉着的时候世界不停，灯照到照样看见：所以不能用 player.frozen（飞碟和查人的都把它当过场，看不见），用 player.hands，只是左右键不走路。
## 包装不下的时候（economy.gd 的 full），自己拉开看一眼，左右摇摇头，合上。
## 挑好了也能交给别的东西：area 底下哪个节点有 wants(脚底)，站在它跟前 E 就归它（火盆，brazier.gd）。它还要有 hint()、take(第几条, 图标, 图标那块, 挂着的正中)、again()、busy()、beside()、face()。
## 放在地上的记在 memory.laid（main.gd 的 KEPT）：[{id, stolen?, from?, quote?, at: [x, y]}]，at 从 area.book.home_at 算。偷来的捡回来仍算偷来的。飞碟不管地上的。
## 挂在哪、怎么晃和 ../云/tools/sand_town/小游戏/看包_画.py、看包.py 一样，改一处要改两处。
## main.gd 的 load_area() 里建。主角没有这个姿势（晨）的地图自己走掉。

const WIDE := 24                         # 一片里子能挂东西的地方，look.coat_boxes() 给左上角；下摆多用两格
const TALL := 26
const STAGE := [0.0, 0.5, 0.8]           # 还没全开的三格里，东西离身子有全开的几成远
const DIM := Color(0.5, 0.45, 0.52)
const RIM := Color8(255, 224, 164)      # 挑到的那圈亮边
const LIT := Color8(150, 82, 58)         # 挑到的那件背后的布
const PIN := Color8(222, 190, 130)
const CORD := Color8(120, 86, 66)
const SHADE := Color(0.08, 0.02, 0.05, 0.45)
const WALK := 0.3                        # 左右键按住这么久 = 走开
const DROP := 0.42                       # 落到脚边几秒
const SPOTS := [35, 46, 24, 58, 14]      # 放在离脚多远。前头有门、有坎就换下一个
const REACH := 14.0
const GLANCE := 1.5                      # 装不下那一眼
const HUSH := 2.6                        # 看这一眼的时候，别处那句「装不下了」不出（main.gd 的 hint_text）
const TELL := 8.0                        # 头一回偷到东西，「B 看包」出这么久
const ART := ["zh", "en", "fr"]

var area: Node2D
var main: Node
var eco: RefCounted
var on := false                          # 拉着
var _items: Array[Dictionary] = []       # 挂着的，一格一件：{id, k 包里第几条, n 几个, tex, cut, size, side, at}
var _pick := 0
var _since := 9.0                        # 挑到这件几秒了
var _held := 0.0
var _swing := Vector2.ZERO               # 刚拉开整片晃：偏多少、多快
var _look_t := -1.0                      # 装不下那一眼到第几秒
var _hush := 0.0
var _tell := 0.0
var _fly := {}                           # 正往下落的
var _to: Node = null                     # 挑好了交给谁，空的 = 放在脚边
var _shy := false                        # 她舍不得挑好的这件，正捧着、抱着：里子上不画它，包里还有
var _shut := false                       # 抱着的那件又扔了：扔完就算合上
var _sure := -1                          # 别人送的这一条，已经说过一回了，再按才给
var _t := 0.0
var _floor := Node2D.new()               # 地上的，画在主角后头
var _says: Array[Label] = []             # 两张轮着用，换一件的时候旧的淡出去
var _say := 0
static var _cuts := {}                   # [图标, 去掉四周空的那块, 一圈亮边（四周各大一格）]

func _ready() -> void:
	area = get_parent() as Node2D
	main = area.main
	eco = main.eco
	if eco == null or not main.player.look.has_method("show_coat"):
		_floor.free()
		queue_free()
		return
	name = "看包"
	z_index = int(area.chen_z) + 1
	_floor.z_index = int(area.chen_z) - 1
	_floor.z_as_relative = false
	_floor.draw.connect(_draw_floor)
	add_child(_floor)
	eco.full.connect(_no_room)
	main.memory["laid"] = laid().filter(func(q): return q is Dictionary and eco.data.items.has(q.get("id", "")) and q.get("at") is Array and q.at.size() == 2)
	for i in 2:
		var l := Label.new()
		l.add_theme_font_override("font", main.UI_TEXT.font())
		l.add_theme_font_size_override("font_size", main.UI_TEXT.SIZE)
		l.add_theme_color_override("font_color", Color8(246, 227, 199))
		l.add_theme_color_override("font_outline_color", Color8(30, 16, 22))
		l.add_theme_constant_override("outline_size", 3)
		l.add_theme_constant_override("line_spacing", 0)
		l.modulate.a = 0.0
		main.ui.add_child(l)
		_says.append(l)

func _exit_tree() -> void:
	if on and is_instance_valid(main) and is_instance_valid(main.player): main.player.hands = false
	for l in _says: if is_instance_valid(l): l.queue_free()
	_says.clear()

func laid() -> Array: return main.memory.get("laid", [])

# ---------------------------------------------------------------- 什么时候行
func _free() -> bool:
	var p: CharacterBody2D = main.player
	return not main.busy and p.state == "ground" and not p.locked and not p.frozen and not p.carried and p.stun <= 0.0 and p.wind <= 0.0 and not p.look.disguised()

func can_open() -> bool:
	if on or not _free() or main.player.brim: return false                 # 端着面，手不空
	return not (area.has_node("客栈的铺盖") and area.get_node("客栈的铺盖").near())

## 脚边那件是第几个，没有是 -1。别的东西也等着按 E 的时候让给它
func nearest_item() -> int:
	if on or not _free() or not _fly.is_empty(): return -1
	var f: Vector2 = main.player.feet() - area.book.home_at
	var best := -1
	for i in laid().size():
		var at := _at(laid()[i])
		if not _same_side(laid()[i]): continue
		if absf(at.x - f.x) <= REACH and absf(at.y - f.y) <= 8.0 and (best < 0 or absf(at.x - f.x) < absf(_at(laid()[best]).x - f.x)): best = i
	return best

func _by() -> int:
	var best := nearest_item()
	if best < 0 or _door(main.player.feet()) or not area.action_near(main.player.position).is_empty(): return -1      # 机关先
	for n in area.get_children():
		if n == self: continue
		if n.has_method("hints") and not n.hints().is_empty() or n.has_method("quiet") and n.quiet(): return -1
	return best if main.people.law.hints().is_empty() else -1

func _door(f: Vector2) -> bool:
	if area.town and (area.town.door_at(f) != "" or area.town.way_out(f) != ""): return true
	return area.stream != null and not area.gate_near(f).is_empty() or not area.door_near(f).is_empty()

## 屋里的东西街上看不见，街上的屋里看不见（两边是同一片坐标）
func _same_side(q: Dictionary) -> bool: return bool(q.get("in", false)) == _indoors()

func _indoors() -> bool: return area.town != null and area.town.indoors(main.player.feet())

static func _at(q: Dictionary) -> Vector2: return Vector2(q.at[0], q.at[1])

func hints() -> PackedStringArray:
	if on: return PackedStringArray([main.word("hint_coat_empty" if _items.is_empty() else _to.hint() if _to else "hint_coat")])
	var out := PackedStringArray()
	if (_telling() or _cold()) and can_open(): out.append(main.word("hint_coat_open"))      # 头一回偷到东西以后出一次；站在火盆跟前、一样都还没烧过，也出
	if _by() >= 0: out.append(main.word("hint_pick"))
	return out

func _cold() -> bool: return int(eco.s.fuel) == 0 and not eco.s.bag.is_empty() and _taker() != null

func _telling() -> bool: return not main.memory.has("coat_seen") and eco.s.bag.any(func(e): return e.has("stolen"))

## 正拉开看装不下，字就不用出了
func hushing() -> bool: return _hush > 0.0

# ---------------------------------------------------------------- 每一拍
func _physics_process(dt: float) -> void:
	if _says.is_empty(): return
	var p: CharacterBody2D = main.player
	_t += dt
	_since += dt
	_hush = maxf(_hush - dt, 0.0)
	if _telling() and can_open():
		_tell += dt
		if _tell >= TELL: main.memory["coat_seen"] = 1
	_swing.y += (-170.0 * _swing.x - 7.0 * _swing.y) * dt
	_swing.x += _swing.y * dt
	if not _fly.is_empty():
		_fly.t += dt / DROP
		if _fly.t >= 1.0: _fly = {}
	if on: _hold(dt)
	elif _look_t >= 0.0: _glance(dt)
	elif can_open() and p.tapped("bag"): _open()
	else:
		var i := _by()
		if i >= 0 and p.tapped("interact"): _lift(i)
	queue_redraw()
	_floor.queue_redraw()

func _open() -> void:
	on = true
	_look_t = -1.0
	main.player.hands = true
	main.memory["coat_seen"] = 1
	_held = -1.0                                                           # 走着按的 B：手还没松的左右键不算
	_pick = 0
	_shy = false
	_shut = false
	_to = _taker()
	if _to: _to.face()
	_hang()
	_chosen()
	_swing.y = 26.0
	main.people.law.sfx("pat")

func _close() -> void:
	on = false
	_shy = false
	main.player.hands = false

func _hold(dt: float) -> void:
	var p: CharacterBody2D = main.player
	if not _free(): return _close()
	var off: bool = p._tapped("bag") or p._tapped("jump") or p._tapped("hide") or p._tapped("up") or p._tapped("down")
	if is_instance_valid(_to) and _to.busy():                              # 正扔着、正舍不得
		if not _shy: return
		if off or p._tapped("left") or p._tapped("right"): return _close()
		if p._tapped("interact"):
			var r: Dictionary = _to.again()
			if r.ok:
				main.people.law.sfx("pat")
				_drop_one(_items[_pick], r.gone)
				_shy = false
				_shut = true
		return
	if _shy or _shut: return _close()                                      # 大衣早合上了
	_to = _taker()
	if _to: _to.beside()
	if off: return _close()      # 先松开，主角这一拍自己就接着跳、躲（主角在后头算）
	var way := int(p._held("right")) - int(p._held("left"))
	if way == 0: _held = 0.0
	elif _held >= 0.0:
		_held += dt
		if _held >= WALK: return _close()
	p.look.show_coat(int(_items[_pick].side) if not _items.is_empty() else 0)
	if p.look.coat_open() < 1.0 or _items.is_empty(): return
	var by := int(p._tapped("right")) - int(p._tapped("left"))
	if by != 0:
		_pick = posmod(_pick + by, _items.size())
		_chosen()
	if p._tapped("interact") and _fly.is_empty():
		if _to: _give()
		else: _lay()

func _taker() -> Node:
	for n in area.get_children(): if n.has_method("face") and n.has_method("wants") and n.wants(main.player.feet()): return n
	return null

func _give() -> void:
	var it := _items[_pick]
	var r: Dictionary = _to.take(int(it.k), it.tex, it.cut, _place(it) + it.size / 2.0, _sure == int(it.k))
	if r.ok:
		main.people.law.sfx("pat")
		_drop_one(it, r.gone)
	elif r.why == "shy": _shy = true
	elif r.why == "gift":                                                  # 别人送的：旁边那行字换成这一句，再按一次才算
		_sure = int(it.k)
		_chosen(eco.line("bag", "gift", ART[main.lang]))

## 装不下：拉开，看左边，看右边，闭着眼摇摇头，合上。走开就算了
func _no_room() -> void:
	if on or _look_t >= 0.0 or not _free() or main.player.brim: return
	_hang()
	_look_t = 0.0
	_hush = HUSH
	_swing.y = 26.0

func _glance(dt: float) -> void:
	_look_t += dt
	if _look_t >= GLANCE or not _free() or main.player.axis() != 0:
		_look_t = -1.0
		return
	main.player.look.show_coat(0 if _look_t < 0.35 else -1 if _look_t < 0.62 else 1 if _look_t < 0.9 else 2)

# ---------------------------------------------------------------- 放下、捡起来
func _lay() -> void:
	var it := _items[_pick]
	var spot := _spot()
	if spot == Vector2.INF: return
	var r: Dictionary = eco.lay(int(it.k))
	if not r.ok: return
	var q: Dictionary = r.what
	var home: Vector2 = area.book.home_at
	q["at"] = [roundf(spot.x - home.x), roundf(spot.y - home.y)]
	if _indoors(): q["in"] = true
	main.memory["laid"] = laid() + [q]
	_fly = {"q": q, "t": 0.0, "from": _place(it) - home}
	main.people.law.sfx("pat")
	_drop_one(it, r.gone)

## 手里这件少了一个
func _drop_one(it: Dictionary, gone: bool) -> void:
	if int(it.n) > 1: _hang()                                              # 一摞里少一个，别的不动
	else:                                                                  # 别的留在原处，不重新排
		_items.remove_at(_pick)
		for o in _items: if int(o.k) > int(it.k) and gone: o.k = int(o.k) - 1
	_pick = clampi(_pick, 0, maxi(_items.size() - 1, 0))
	_chosen()

func _lift(i: int) -> void:
	var q: Dictionary = laid()[i]
	if not eco.lift_up(q).ok: return                                       # 装不下：full 那边会拉开看一眼
	var rest := laid().duplicate()
	rest.remove_at(i)
	main.memory["laid"] = rest
	var c := _cut(str(q.id))
	if main.player.look.has_method("picking") and c[0] != null:
		main.player.look.picking(_at(q) + area.book.home_at, c[0], c[1])
		main.get_tree().create_timer(0.4, false).timeout.connect(main.people.law.sfx.bind("pickup"))      # 蹲下去手碰到了才响
	else:
		main.player.look.reach(_at(q) + area.book.home_at, 0.25)
		main.people.law.sfx("pickup")

## 放在 at，回头还捡得着：左右够得着它的地方里，至少有连着六格不归机关、门和摊子
func _handy(at: Vector2) -> bool:
	var run := 0
	for d in range(-int(REACH), int(REACH) + 1):
		var f := at + Vector2(d, 0)
		f.y = area.floor_y(f.x, at.y, 8.0)
		run = 0 if absf(f.y - at.y) > 8.0 or _door(f) or _taken(f) else run + 1
		if run >= 6: return true
	return false

func _taken(f: Vector2) -> bool:
	if not area.action_near(f).is_empty(): return true
	for s: Dictionary in main.people.law.stalls: if absf(f.x - float(s.stand)) < 18.0 and absf(f.y - float(s.y)) < 12.0: return true
	return false

## 脚边哪儿放得下（世界坐标）：顺着站的这条路量过去，不许有坎，不许挡着门，不许和地上别的叠着，不许整个落在机关跟前
func _spot() -> Vector2:
	var p: CharacterBody2D = main.player
	var f: Vector2 = p.feet()
	for loose: int in 3:                                                   # 都不合适，先不管叠不叠；再不行，就只要地是平的
		for d: int in SPOTS: for way: int in [p.facing, -p.facing]:
			var x := roundf(f.x + d * way)
			var y: float = area.follow(p.on_path, f, x - f.x)
			if absf(y - f.y) > 14.0 or absf(area.floor_y(x, y, 6.0) - y) > 2.0: continue
			var at := Vector2(x, roundf(y))
			if loose < 2 and not _handy(at): continue
			if loose > 0 or not _door(at) and laid().all(func(q): return (_at(q) + area.book.home_at).distance_to(at) > 9.0): return at
	return Vector2.INF

# ---------------------------------------------------------------- 挂在哪
## 一格一件，先放大的，哪边空往哪边挂，一件一件找压得最少的地方。顺序照眼睛看的：先左片后右片，一排一排，从左到右
func _hang() -> void:
	_items.clear()
	for k in eco.s.bag.size():
		var e: Dictionary = eco.s.bag[k]
		var most: int = 1 if e.has("from") else int(eco.data.bag.stack.get(e.id, 1))
		var left := int(e.n)
		while left > 0:
			var c := _cut(str(e.id))
			_items.append({"id": str(e.id), "k": k, "n": mini(left, most), "tex": c[0], "cut": c[1], "size": (c[1] as Rect2).size})
			left -= most
	if _grid(): return _sort()
	# 格子摆不下就挤着挂：先挂大的，小的盖在上头。一件一件找地方，让被压住的那件露得最多（最挤的时候也剩三成多）
	var put: Array[Dictionary] = []                                        # {side, box, hid 已经被压了多少}
	var order := range(_items.size())
	order.sort_custom(func(a, b):
		var x: float = _items[a].size.x * _items[a].size.y
		var y: float = _items[b].size.x * _items[b].size.y
		return x > y if x != y else a < b)
	for i: int in order:
		var it := _items[i]
		var w := int(it.size.x)
		var h := int(it.size.y)
		var best := INF
		var at := Vector2i.ZERO
		var side := -1
		for s: int in [-1, 1]: for y in range(1, maxi(TALL - h, 1) + 1, 2): for out in range(0, maxi(WIDE - w, 0) + 1, 2):      # out = 离身子多远
			var me := Rect2i(out if s > 0 else WIDE - w - out, y, w, h)
			var cost := (y if h < 12 else TALL - h - y) * 0.002 + out * 0.001       # 小的从上头挂起，大的坠在底下
			for q in put:
				if q.side != s: continue
				var hit: int = me.intersection(q.box).get_area()
				if hit > 0: cost += pow(float(q.hid + hit) / q.box.get_area(), 3.0) - pow(float(q.hid) / q.box.get_area(), 3.0)      # 越是只剩一点，越不许再压
			if cost < best:
				best = cost
				at = me.position
				side = s
		var mine := Rect2i(at, Vector2i(w, h))
		for q in put: if q.side == side: q.hid += mine.intersection(q.box).get_area()
		it["z"] = put.size()
		put.append({"side": side, "box": mine, "hid": 0})
		it["side"] = side
		it["at"] = at
	_sort()

## 一片三排，一排三个。大件占四格，长的占上下两格。摆不下返回 false，改用挤着挂
func _grid() -> bool:
	var free := {}
	for s in [-1, 1]: for r in 3: for c in 3: free[Vector3i(s, r, c)] = true
	var room := {-1: 9, 1: 9}
	var order := range(_items.size())
	order.sort_custom(func(a, b):
		var x: float = _items[a].size.x * _items[a].size.y
		var y: float = _items[b].size.x * _items[b].size.y
		return x > y if x != y else a < b)
	for i: int in order:
		var it := _items[i]
		var w := int(it.size.x)
		var h := int(it.size.y)
		var cw := 2 if w > 9 else 1
		var ch := 2 if h > 9 else 1
		var best := 1 << 30
		var at := Vector3i.ZERO
		for s: int in [-1, 1]: for r in 4 - ch: for c in 4 - cw:
			var fits := true
			for y in ch: for x in cw: fits = fits and free.has(Vector3i(s, r + y, c + x))
			var cost: int = -room[s] * 100 + (r * 3 + c if ch == 1 else (3 - ch - r) * 3 + c)
			if fits and cost < best:
				best = cost
				at = Vector3i(s, r, c)
		if best == 1 << 30: return false
		for y in ch: for x in cw: free.erase(at + Vector3i(0, y, x))
		room[at.x] -= cw * ch
		var px := clampi(at.z * 8 + floori((cw * 8 - w) / 2.0), 0, WIDE - w)
		it["side"] = at.x
		it["at"] = Vector2i(px if at.x > 0 else WIDE - w - px, clampi(at.y * 9 + floori((ch * 9 - h + 1) / 2.0), 1, TALL - h))
	return true

func _sort() -> void:
	_items.sort_custom(func(a, b):
		if a.side != b.side: return a.side < b.side
		var x := roundi((a.at.y + a.size.y / 2.0) / 9.0)
		var y := roundi((b.at.y + b.size.y / 2.0) / 9.0)
		return x < y if x != y else a.at.x < b.at.x)

## 图标连同它实在占的那块。没有图标的是一个小色块（law.stand_in）
func _cut(id: String) -> Array:
	if not _cuts.has(id):
		var t: Texture2D = main.people.law.icon(id)
		var im: Image = t.get_image() if t else null
		if im and im.is_compressed(): im.decompress()
		var box: Rect2i = im.get_used_rect() if im else Rect2i(0, 0, 8, 8)
		var rim := Image.create_empty(box.size.x + 2, box.size.y + 2, false, Image.FORMAT_RGBA8)
		for y in box.size.y: for x in box.size.x:
			if im and im.get_pixelv(box.position + Vector2i(x, y)).a < 0.5: continue
			for d: Vector2i in [Vector2i(0, 1), Vector2i(2, 1), Vector2i(1, 0), Vector2i(1, 2)]: rim.set_pixelv(Vector2i(x, y) + d, Color.WHITE)
		_cuts[id] = [t, Rect2(box), ImageTexture.create_from_image(rim)]
	return _cuts[id]

## 这一件的左上角在哪（世界坐标）
func _place(it: Dictionary) -> Vector2:
	var look: Node2D = main.player.look
	var box: Rect2 = look.coat_boxes()[0 if it.side < 0 else 1]
	var k: float = look.coat_open()
	var x: float = box.position.x + it.at.x
	if k < 1.0: x = lerpf(main.player.feet().x, x, STAGE[clampi(int(k * 3.0), 0, 2)])
	return Vector2(x, box.position.y + it.at.y).round()

# ---------------------------------------------------------------- 字
func _chosen(say := "") -> void:
	if say == "": _sure = -1
	_since = 0.0
	_say = 1 - _say
	if _items.is_empty(): return
	var it := _items[_pick]
	var l := _says[_say]
	var line: String = say if say != "" else eco.text(eco.data.items[it.id].desc, ART[main.lang])
	var x: float = main.player.feet().x - main.cam_pos.round().x
	var room := {-1: x - 42.0, 1: main.VIEW.x - x - 46.0}                  # 两边各空着多宽
	var side: int = it.side
	var rows := _fold(line, room[side])
	if _wide(rows) > room[side] and room[-side] > room[side]:              # 这边写不下，写到那边去
		side = -side
		rows = _fold(line, room[side])
	l.text = "\n".join(rows)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT if side < 0 else HORIZONTAL_ALIGNMENT_LEFT
	l.reset_size()
	l.set_meta("side", side)
	l.set_meta("down", float(it.at.y) - 4.0)

func _wide(rows: PackedStringArray) -> float:
	var w := 0.0
	for r in rows: w = maxf(w, main.UI_TEXT.font().get_string_size(r, HORIZONTAL_ALIGNMENT_LEFT, -1, main.UI_TEXT.SIZE).x)
	return w

## 写不下就折行，折在标点、空格后头，几行差不多长
func _fold(line: String, room: float) -> PackedStringArray:
	var cuts: Array[int] = []
	for i in range(1, line.length()): if line[i - 1] in "，、。 ": cuts.append(i)
	var rows := PackedStringArray([line])
	for n in range(2, 5):
		if _wide(rows) <= room or cuts.size() < n - 1: break
		rows = PackedStringArray()
		var from := 0
		for k in range(1, n):
			var want := float(line.length()) * k / n
			var at := from
			for c in cuts: if c > from and (at == from or absf(c - want) < absf(at - want)): at = c
			if at == from: break
			rows.append(line.substr(from, at - from).strip_edges())
			from = at
		rows.append(line.substr(from).strip_edges())
	return rows

func _process(dt: float) -> void:
	if _says.is_empty(): return
	var look: Node2D = main.player.look
	var show_it: bool = on and not _shy and look.coat_open() >= 1.0 and not _items.is_empty()
	for i in 2:
		var l := _says[i]
		l.modulate.a = move_toward(l.modulate.a, float(show_it and i == _say), dt / 0.12)
		l.visible = l.modulate.a > 0.0
		if not l.visible or not l.has_meta("side"): continue
		var side: int = l.get_meta("side")
		var box: Rect2 = look.coat_boxes()[0 if side < 0 else 1]
		var at: Vector2 = box.position - main.cam_pos.round() + Vector2(-12.0 - l.size.x if side < 0 else float(WIDE) + 12.0, l.get_meta("down"))
		l.position = Vector2(clampf(at.x, 3.0, maxf(main.VIEW.x - l.size.x - 3.0, 3.0)), clampf(at.y, 3.0, main.VIEW.y - l.size.y - 18.0)).round()

# ---------------------------------------------------------------- 画
func _draw() -> void:
	if main == null or _says.is_empty() or not on and _look_t < 0.0 and main.player.look.coat_open() <= 0.0: return
	var k: float = main.player.look.coat_open()
	if k < 0.34: return
	var order := range(_items.size())                                      # 照挂的先后画：大的先，小的压在上头，挤满了也看得见
	order.sort_custom(func(a, b): return _items[a].get("z", a) < _items[b].get("z", b))
	for i: int in order: if i != _pick or not on: _one(_items[i], i, k, false)
	if on and not _shy and not _items.is_empty(): _one(_items[_pick], _pick, k, k >= 1.0)      # 挑到的最后画，别的压不着它

func _one(it: Dictionary, i: int, k: float, mine: bool) -> void:
	var at := _place(it) - global_position
	var w := int(it.size.x)
	var h := int(it.size.y)
	var sway := _swing.x * (1.0 + 0.3 * sin(i * 2.1))
	var tone := DIM if on and k >= 1.0 else Color.WHITE
	if mine:
		tone = Color(1.08, 1.08, 1.08)
		sway += 2.6 * exp(-_since * 3.2) * sin(_since * 15.0) + 0.7 * sin(_t * 3.4)
		for r in range(-3, h + 4):                                          # 身后的布亮一块
			var v := pow((r - (h - 1) / 2.0) / (h / 2.0 + 3.0), 2.0)
			for c in range(-3, w + 4):
				var d := v + pow((c - (w - 1) / 2.0) / (w / 2.0 + 3.0), 2.0)
				if d < 1.0: draw_rect(Rect2(at + Vector2(c, r), Vector2.ONE), Color(LIT, 0.75 * sqrt(1.0 - d)))
		at += Vector2(it.side, -2)
		var rim: Texture2D = _cut(it.id)[2]
		for r in h + 2: draw_texture_rect_region(rim, Rect2(at + Vector2(-1.0 + roundf(sway * (clampi(r - 1, 0, h - 1) + 2) / 9.0), r - 1), Vector2(w + 2, 1)), Rect2(0, r, w + 2, 1), RIM)
	draw_rect(Rect2(at + Vector2(w / 2, -2), Vector2.ONE), PIN)             # 别针、线
	draw_rect(Rect2(at + Vector2(w / 2, -1), Vector2.ONE), CORD)
	for more in range(mini(int(it.n), 3) - 1, -1, -1):                      # 一格里叠着几个，后头露出一点边
		var off := Vector2(more, more)
		if more == 0 and not mine: _rows(it, at + Vector2(1, 0), sway, SHADE, true)
		_rows(it, at + off, sway, tone if more == 0 else tone.darkened(0.25 * more), false)

## 一行一行画，越往下偏得越多。flat = 只要影子
func _rows(it: Dictionary, at: Vector2, sway: float, tone: Color, flat: bool) -> void:
	var w: float = it.size.x
	var r := 0
	var h := int(it.size.y)
	while r < h:
		var d := roundf(sway * (r + 2) / 9.0)
		var to := r + 1
		while to < h and roundf(sway * (to + 2) / 9.0) == d: to += 1
		var box := Rect2(at + Vector2(d, r), Vector2(w, to - r))
		if it.tex == null: draw_rect(box, tone if flat else main.people.law.stand_in(it.id) * tone)
		else: draw_texture_rect_region(it.tex, box, Rect2((it.cut as Rect2).position + Vector2(0, r), Vector2(w, to - r)), Color(0, 0, 0, tone.a) if flat else tone)
		r = to

func _draw_floor() -> void:
	if main == null: return
	var home: Vector2 = area.book.home_at
	var view := Rect2(main.cam_pos - Vector2(20, 20), main.VIEW + Vector2(40, 40))
	for q: Dictionary in laid():
		var at := _at(q) + home
		if not view.has_point(at) or not _same_side(q): continue
		var down := 0                                                       # 搁在会沉的板上，跟着沉
		for h in area.hangs: down += h.sag_at(at + Vector2(0, -1))
		var c := _cut(str(q.id))
		var size: Vector2 = (c[1] as Rect2).size
		var foot := at + Vector2(0, down)
		if _fly.get("q") == q:
			var u: float = _fly.t
			var a: Vector2 = _fly.from + home + Vector2(size.x / 2.0, size.y)
			foot = Vector2(lerpf(a.x, foot.x, u), lerpf(a.y, foot.y, u * u) - 10.0 * u * (1.0 - u)).round()
		else: _floor.draw_rect(Rect2(foot - Vector2(roundf(size.x / 2.0) + 1.0, 0), Vector2(size.x + 2.0, 1)), Color(0.16, 0.05, 0.08, 0.4))
		var box := Rect2(foot - Vector2(roundf(size.x / 2.0), size.y), size)
		if c[0] == null: _floor.draw_rect(box, main.people.law.stand_in(str(q.id)))
		else: _floor.draw_texture_rect_region(c[0], box, c[1])

func pick_rect() -> Rect2:
	var i := _by()
	if i < 0: return Rect2()
	return Rect2(area.book.home_at + _at(laid()[i]) - Vector2(9, 17), Vector2(18, 18))
