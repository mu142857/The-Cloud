extends Node2D
## 没人叫你去的地方：凉沟里三处在这儿，镇上和集市的三处在 nook_town.gd，这儿带着它。数全在 data/nooks.json，设定在 ../云/docs/砂岩星球/玩法_一片一片.md 第七节。
##   石缝鸽子窝：外头鸽子叼着东西往缝里飞。里头当中一颗蓝石头，拿走了没放一样亮的进去，出来以后三只鸽子跟着她叫，出了凉沟才回头，再进来又跟上。
##   东崖风筝：台子尖上拴着一根线，拽三下，风筝从葡萄叶子里冲出来，从此一直飞着；葡萄桥、葱家、沟口抬头看得见小的那张。
##   大树后头：晌午和下午两姐妹挤一张吊床分葡萄，看见她马上背过身吵。
##   晌午的帘子：太阳太晒，几家的窗帘一家一家放下来，过了晌午再收上去。挂在前墙上，光和前墙一样，她进屋跟着前墙淡。数在 shades。
## 做过的事记在 main.memory.opened（跟打通的路一起存）：nook_stone 石头拿走了，nook_swap:<物品> 换进去的是哪样，nook_kite，nook_sisters。
##
## 里头那间怎么来的：整张地图底下很远的空地方摆一张 480×270 的图、一条地、两道墙，再给 area 添一间房（镜头就锁在那张图上）和一来一回两个路口。
## 进出因此全走 main.travel 和 mouth.gd，梯子也是现成那套，躲、跳、存盘都和别处一样。area.book 是这次现拼的，添进去的不会写回文件；自测用的路线图也看不见它们。
## main.gd 的 load_area() 里建。没有凉沟的地图、图没导入的时候自己走掉。

const WIND := preload("res://planets/scripts/wind.gd")
const DATA := "res://planets/data/nooks.json"
const TOWN := preload("res://planets/scripts/nook_town.gd")      # 桥墩里头、烟囱里头、车棚顶的鹅
const KIT := "res://planets/art/newlook/nooks/"
const PIER_BRICK := 24       # 桥墩顶上这一段全是砖，往下再取就有罐子了
const NEED := ["石缝里头", "石缝里头_傍晚", "石缝_亮斑_蓝", "石缝_亮斑_暖", "石缝_蓝石头", "石缝_亮东西", "石缝_铜珠", "叼东西的鸽子", "鸽子", "风筝_飞", "风筝_飞_远", "风筝_起来", "风筝_叶子", "风筝_桩",
	"树后头", "树后头_傍晚", "树后_枝干", "树后_枝干_傍晚", "树后头_两姐妹", "树后头_空吊床", "树外_第三根绳子", "树外_葡萄皮"]
const BIRD := Vector2(24, 20)            # 鸽子.png 一格。一排 0、1 站着，2、3 啄，4～7 飞；0～2 排是三只醒着的
const SIT := Vector2(12, 18)             # 站着时脚在格子里的哪儿
const WING := Vector2(12, 12)            # 飞着时身子在哪儿
const LINE := Color8(150, 112, 72)
const TUG := 1.05                        # 拽一下多久
const HIT := 0.62                        # 第几秒使上劲

var area: Node2D
var main: Node
var law: Node
var spec: Dictionary
var home := Vector2.ZERO
var _pics := {}
var _town: Node2D
var _doors: Array[Dictionary] = []       # 外头那一头在屋里的路口：人在那栋屋里才有 {gate, pos, house, room}
var _rooms := {}                         # 名字 → {at 左上角（世界）, eve 傍晚那张, cast 画人和鸽子的}
var _t := 0.0
var _full := 0.0                         # 「包里装不下了」还显示几秒
var _fly := {}                           # 正飞着的小东西 {id, a, b, t}，屋里坐标
var _blue: Sprite2D
var _warm: Sprite2D
var _fright := 9.0                       # 窝里的鸽子受惊几秒了
var _carry := {}                         # 叼着东西往缝里飞的那只 {t, kind}
var _next := 0.28
var _echo := 9.0                         # 钻进石缝后，里面又反了一下光
var _offer := ""                         # 手里选的东西，走开就放回包里
var _inspect := -1                      # 换进新东西时，离她远的那只从地上飞到窝沿
var _settle := 9.0                        # 亮东西落进窝，鸽子挨个朝它点头
var _nth := 0
var _flock: Array[Dictionary] = []       # 跟着她叫的 {pos, vel, st fly / sit, face, still, gone}
var _coo := 1.0
var _pulled := 0                         # 拽了几下
var _tug := -1.0                         # 这一下拽到第几秒，-1 = 没在拽
var _walk := false                       # 正自己走过去站好
var _rise := -1.0                        # 风筝冲出来几秒了
var _peek := false                       # 镜头是我挪开的
var _far_k := 0.0
var _seen := -1.0                        # 两姐妹看见她几秒了，-1 = 还没
var _in_tree := 0.0
var _noon := false                       # 两姐妹在不在树后头（晌午、下午）。看得见的时候不换
var _peel := {}
var _peel_in := 2.0

var _lent := ""                          # 底图借给 stream.gd 的是哪间
var _loan := {}

var _over := Node2D.new()                # 桩、垂着的线、第三根绳子、葡萄皮：底图上面，人后面
var _birds := Node2D.new()
var _leaf := Node2D.new()
var _under := Node2D.new()               # 栽在叶子里的风筝、线埋进叶子的那一截
var _sky := Node2D.new()                 # 飞着的
var _far := Node2D.new()

static func v(p: Variant) -> Vector2:
	return Vector2(float(p[0]), float(p[1]))

var _blinds: Array[Dictionary] = []      # 晌午的帘子 {q 数, pic, h 哪栋（真的和副本各一条）, node, k 放下几成, wait 再等几秒}
var _sun_up := false                     # 上一帧是不是晌午

func _ready() -> void:
	area = get_parent() as Node2D
	main = area.main
	if area.stream == null or area.town == null or main.people.corner("sand_lg_di") == Vector2.INF or NEED.any(func(n: String) -> bool: return not ResourceLoader.exists(KIT + n + ".png")):
		for n: Node2D in [_over, _birds, _leaf, _under, _sky, _far]: n.free()
		queue_free()
		return
	name = "没人叫你去"
	law = main.people.law
	spec = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	home = area.book.home_at
	for n: String in NEED: _pics[n] = load(KIT + n + ".png")
	var z: Dictionary = area.stream.z_of
	_layer(_over, int(z.main) + 1, _draw_over)
	_layer(_birds, int(area.chen_z) - 1, _draw_birds)
	_layer(_leaf, int(z.main) - 1, _draw_leaf)
	_layer(_under, int(z.main) - 2, _draw_under)
	_layer(_sky, int(z.cliff) - 1, _draw_sky)
	_layer(_far, int(z.cliff) - 1, _draw_far)
	_noon = main.part in ["noon", "afternoon"]
	var i := 0
	_town = TOWN.new()
	_town.setup(self)
	for n: String in spec.rooms:
		if n in ["石缝", "树后"] or _town.has(n): _build_room(n, spec.rooms[n], i)
		i += 1
	add_child(_town)
	_dress_nest()
	for q: Dictionary in spec.get("shades", []):
		if not ResourceLoader.exists(KIT + str(q.pic) + ".png"): continue
		for id: String in area.town.houses:
			if area.town.real(id) == str(q.house): _blinds.append({"q": q, "pic": load(KIT + str(q.pic) + ".png"), "h": area.town.houses[id], "node": null, "k": 0.0, "wait": 0.0})
	_sun_up = main.light_part() == "noon"
	for b: Dictionary in _blinds: b.k = float(_sun_up)

func _layer(n: Node2D, z: int, draw: Callable) -> void:
	n.z_index = z
	n.draw.connect(draw)
	add_child(n)

func _exit_tree() -> void:
	_let_cam()
	if _tug >= 0.0 or _walk: _free_her()

# ================================================================ 里头那间
## 图齐了才搭：缺一张，这一间就当没有
func _build_room(n: String, q: Dictionary, i: int) -> void:
	var size := v(q.size)
	var o := (Vector2(home.x + 7000.0, area.size_px.y + 3000.0 + i * 1200.0)).round()
	var frame := Rect2(o, size)
	var outside: Dictionary = area.room_at(home + v(q.gates[0].at))
	var room: Dictionary = outside.duplicate()
	room.merge({"name": "没人叫你去：" + n, "rect": frame, "frame": frame, "home": home, "back": 0.0}, true)      # 环境声照外头的，进出不断
	# 梯顶距原图上边只有 69 像素。给起跳留出空间，只扩镜头，不动活板、梯子和碰撞。
	if n == "桥墩": room.frame = frame.grow_side(SIDE_TOP, PIER_BRICK * 3)
	room.erase("drop")
	area.book.rooms.append(room)
	# 几层地、两头的墙、梯子
	var walls: StaticBody2D = area._static(area.L_WALL, "没人叫你去_墙_" + n)
	for k: int in q.floors.size(): _build_floor("%s%d" % [n, k], o, q.floors[k], walls)
	for l: Array in q.get("ladders", []):
		var top := o + Vector2(float(l[0]), float(l[1]))
		var foot := o + Vector2(float(l[0]), float(l[2]))
		var pts: Array[Vector2] = [top, foot]
		var one := {"points": pts, "top": top, "bottom": foot, "kind": "ladder", "requires": "", "a": "nook/%s梯上" % n, "b": "nook/%s梯下" % n, "house": "", "grounded": true, "top_floor": true, "bottom_floor": true}
		area.ladders.append(one)
		area._file(area._ladders_at, one, top.x - 48.0, top.x + 48.0)
	# 一来一回的路口
	for k: int in q.gates.size():
		var g: Dictionary = q.gates[k]
		var out: Vector2 = home + v(g.at)
		var inside := o + v(g["in"])
		var names := ["nook/%s%d_外" % [n, k], "nook/%s%d_里" % [n, k]]
		var enter := {"pos": out, "to": inside, "dir": int(g.dir), "at": names[0], "goal": names[1], "requires": ""}
		area.gates.append(enter)
		area.gates.append({"pos": inside, "to": out, "dir": -int(g.dir), "at": names[1], "goal": names[0], "requires": ""})
		if g.has("house"): _doors.append({"gate": enter, "pos": out, "house": str(g.house), "room": n})
		if area.town.door:
			var mouths: Dictionary = area.town.door.book.get_or_add("mouths", {})
			mouths[names[0]] = {"arch": g.arch, "land": g.land}
			mouths[names[1]] = {"arch": g.in_arch, "land": g.in_land}
	# 图
	var root := Node2D.new()
	root.name = n
	root.position = o
	root.z_index = int(area.chen_z) - 6
	add_child(root)
	var base := _pic(root, str(q.pic))
	var eve := _pic(root, str(q.pic) + "_傍晚")
	if n == "桥墩": _pier_ceiling(base)
	if n == "树后":
		_pic(base, "树后_枝干")
		_pic(eve, "树后_枝干_傍晚")
	if n == "石缝":
		_blue = _pic(root, "石缝_亮斑_蓝")
		_warm = _pic(root, "石缝_亮斑_暖")
	var cast := Node2D.new()
	cast.material = CanvasItemMaterial.new()
	if n == "石缝": cast.draw.connect(_draw_nest.bind(cast))
	elif n == "树后": cast.draw.connect(_draw_tree.bind(cast))
	else: cast.draw.connect(_town.draw_room.bind(n, cast))
	root.add_child(cast)
	_rooms[n] = {"at": o, "box": frame, "eve": eve, "cast": cast, "root": root}

# 昼夜共用的顶砖逐排折回，越往上光越弱。沿用原纹理，砖缝保持像素大小。
func _pier_ceiling(base: Sprite2D) -> void:
	var w := base.texture.get_width()
	for i in 3:
		var row := Polygon2D.new()
		var y := -PIER_BRICK * i
		var top := 0 if i % 2 else PIER_BRICK
		var bottom := PIER_BRICK - top
		row.polygon = PackedVector2Array([Vector2(0, y), Vector2(w, y), Vector2(w, y - PIER_BRICK), Vector2(0, y - PIER_BRICK)])
		row.uv = PackedVector2Array([Vector2(0, bottom), Vector2(w, bottom), Vector2(w, top), Vector2(0, top)])
		var lit := Color.WHITE.lerp(Color.BLACK, i * 0.24)
		var dim := Color.WHITE.lerp(Color.BLACK, (i + 1) * 0.24)
		row.vertex_colors = PackedColorArray([lit, lit, dim, dim])
		row.texture = base.texture
		row.use_parent_material = true
		base.add_child(row)

func _build_floor(n: String, o: Vector2, f: Array, walls: StaticBody2D) -> void:
	var a := o + Vector2(float(f[0]), float(f[2]))
	var b := o + Vector2(float(f[1]), float(f[2]))
	var body: StaticBody2D = area._static(area.L_FLOOR, "没人叫你去_" + n)
	var idx: int = area.floor_paths.size()
	body.set_meta("path", idx)
	var made: Array[CollisionShape2D] = [area._segment(body, a, b, true)]
	var none: Array[CollisionShape2D] = []
	var pts: Array[Vector2] = [a, b]
	for x: float in [a.x - 6.0, b.x + 6.0]: area._segment(walls, Vector2(x, a.y - 180.0), Vector2(x, a.y + 4.0), false)      # 比一层高：跳起来也出不去
	area.floor_paths.append({"a": "nook/%s左" % n, "b": "nook/%s右" % n, "kind": "walk", "points": pts, "requires": "", "shapes": made, "gate_walls": none, "branch_off": false,
		"house": "", "closed_in": "", "uid": "", "block": -1, "wall": walls})
	for c: int in range(int(a.x) >> 6, (int(b.x) >> 6) + 1):          # 地面高度表（area.gd 的 _build_columns）：算过的那几段补上，没算的等它自己算
		if area._ready_cols.has(c):
			for x: int in range(maxi(int(a.x), c << 6), mini(int(b.x), (c << 6) + 63) + 1): area._columns[x].append(Vector2(a.y, idx))
		area._segs.get_or_add(c, []).append([a, b, idx])

## 屋里的光画在图里了：自己带一份材质，air.gd 见了就不再给它乘一遍
func _pic(on: Node2D, n: String) -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = _pics[n]
	s.centered = false
	s.material = CanvasItemMaterial.new()
	on.add_child(s)
	return s

func _in(n: String) -> bool:
	return _rooms.has(n) and _rooms[n].box.has_point(main.player.position)

## 她在哪间里头，"" = 在外头
func where() -> String:
	for n: String in _rooms: if _in(n): return n
	return ""

## 她在里头变成东西要照着地面的图来：stream.gd 的 solid() 只认它自己管的图，进来时把这张底图借给它（一张看不见的），出去就收走
func _lend() -> void:
	var n := where()
	if n == _lent: return
	var wides: Array = area.stream.wides
	if not _loan.is_empty():
		if int(_loan.state) == area.stream.LOADING: return
		if int(_loan.state) == area.stream.ON:
			area.stream.release(_loan.path)
			_loan.node.queue_free()
		wides.erase(_loan)
		_loan = {}
	_lent = n
	if n == "": return
	var s := Sprite2D.new()
	s.texture = _pics[str(spec.rooms[n].pic)]
	s.centered = false
	s.visible = false
	s.z_index = int(area.stream.z_of.main)
	add_child(s)
	var at: Vector2 = _rooms[n].at
	s.global_position = at
	var path: String = KIT + str(spec.rooms[n].pic) + ".png"
	_loan = {"spec": {"layer": "没人叫你去", "pic": path, "at": [at.x, at.y], "size": spec.rooms[n].size, "over": ["main", 0]}, "node": s, "path": path, "at": at, "ref": at, "ratio": Vector2.ONE, "size": _rooms[n].box.size,
		"state": area.stream.ON, "z": s.z_index, "a": 1.0, "cover": 1.0, "kick": -1.0, "dir": 1, "armed": true, "open": 1.0}
	area.stream._refs[path] = [1, 0]
	wides.append(_loan)

func _away() -> bool:
	return where() != ""

func _free() -> bool:
	var p: CharacterBody2D = main.player
	return not main.busy and p.state == "ground" and not p.locked and not p.frozen and not p.carried and p.stun <= 0.0

func _word(k: String) -> String:
	return str(spec.words[k][main.lang])

# ================================================================ 每帧
func _process(_dt: float) -> void:
	var dusk: float = main.air.dusk() if main.air and main.air.on else float(main.part == "evening")
	for n: String in _rooms:
		var r: Dictionary = _rooms[n]
		r.root.visible = r.box.intersects(Rect2(area.origin, main.VIEW))
		if not r.root.visible: continue
		r.eve.modulate.a = dusk
		r.eve.visible = dusk > 0.0
		r.cast.queue_redraw()
	for n: Node2D in [_over, _birds, _leaf, _under, _sky, _far]: n.queue_redraw()

func focus_rect() -> Rect2:
	if _full > 0.0: return Rect2()
	if _by_nest(): return Rect2(_rooms["石缝"].at + v(spec.nest.at) - Vector2(13, 10), Vector2(26, 17))
	if _by_kite(): return Rect2(home + v(spec.kite.tie) - Vector2(6, 6), Vector2(12, 12))
	return _town.focus_rect()

func hints() -> PackedStringArray:
	if _full > 0.0: return PackedStringArray([main.word("bag_full")])
	if _by_nest():
		if not main.flag("nook_stone"): return PackedStringArray([_word("take")])
		var options := _offerings()
		if not options.is_empty():
			var id := _selected(options)
			var label: String = _word("back") if id == "blue_stone" else _word("put") + " " + law.eco.item_name(id, ["zh", "en", "fr"][main.lang])
			return PackedStringArray([label + ("  ↑↓" if options.size() > 1 else "")])
	if _by_kite(): return PackedStringArray([_word("tug")])
	return _town.hints()

func _physics_process(dt: float) -> void:
	_t += dt
	_lend()
	_full = maxf(_full - dt, 0.0)
	_fright += dt
	_settle += dt
	if not _fly.is_empty():
		_fly.t += dt
		if float(_fly.t) >= 0.35:
			if _fly.b == v(spec.nest.at) and _in("石缝"):
				_settle = 0.0
				_inspect = -1
				if _fly.id != "blue_stone":
					_inspect = 5 if _fly.a.x >= _fly.b.x else 4
				_sound("pigeon_coo", -14.0, 1.16)
			_fly = {}
	var press: bool = main.player.tapped("interact")
	if not _choosing(): _offer = ""
	elif _turn_offer(): press = false
	if press and _by_nest() and _full <= 0.0: _at_nest()
	elif press and _by_kite(): _walk = true
	_dress_nest(dt)
	_carrying(dt)
	_following(dt)
	_kite(dt)
	_sisters(dt)
	_shades(dt)

# ================================================================ 晌午的帘子
## 天到了晌午：先等 late 秒，再放下来，越落越快，到底弹一下。过了晌午慢慢往上收。黑着屏的时候一下换好
func _shades(dt: float) -> void:
	var noon: bool = main.light_part() == "noon"
	if noon != _sun_up:
		_sun_up = noon
		for b: Dictionary in _blinds: b.wait = float(b.q.late)
	for b: Dictionary in _blinds:
		b.wait = maxf(b.wait - dt, 0.0)
		if main.fade.modulate.a >= 0.95:
			b.k = float(noon)
			b.wait = 0.0
		elif b.wait <= 0.0: b.k = move_toward(b.k, float(noon), dt / (1.1 if noon else 2.4))
		var f = b.h.front
		if not is_instance_valid(f): continue          # 那一块没读进来，前墙不在；回来的时候再挂
		if not is_instance_valid(b.node):
			b.node = Node2D.new()
			b.node.name = str(b.q.pic)
			b.node.use_parent_material = true
			b.node.position = v(b.q.at)
			b.node.draw.connect(_draw_shade.bind(b, b.node))
			f.add_child(b.node)
		if b.node.get_index() < f.get_child_count() - 1: f.move_child(b.node, -1)      # door.gd 淡墙的那层是后加的，会把帘子盖住
		b.node.visible = b.k > 0.0
		if b.node.visible: b.node.queue_redraw()

func _draw_shade(b: Dictionary, on: Node2D) -> void:
	var size: Vector2 = b.pic.get_size()
	var k: float = b.k
	if _sun_up: k = k * k / 0.5625 if k < 0.75 else 1.0 - 0.12 * sin(PI * (k - 0.75) / 0.25)
	else: k = smoothstep(0.0, 1.0, k)
	var n := roundf(size.y * k)
	var a := 1.0
	if b.h.has("way") and area.town.door:                # 墙从门边往外淡，轮到这扇窗的时候帘子一起没
		var d: Node2D = area.town.door
		a = 1.0 - d.gone(d._off(on.get_parent().position + on.position + size * 0.5, b.h.way.from) / d.reach(b.h), d.front(b.h))
	if n > 0.0 and a > 0.0: on.draw_texture_rect_region(b.pic, Rect2(0, 0, size.x, n), Rect2(0, size.y - n, size.x, n), Color(1, 1, 1, a))

# ================================================================ 鸽子窝
func _swapped() -> String:
	for k: String in main.memory.opened: if k.begins_with("nook_swap:"): return k.substr(10)
	return ""

## 石头拿走了，没换亮的进去
func _robbed() -> bool:
	return main.flag("nook_stone") and _swapped() == ""

# 先让她能反悔，礼物不替她送人。预览不扣东西，落手时再核对一遍。
func _offerings() -> Array[String]:
	var out: Array[String] = []
	if law.eco.count("blue_stone", false) > 0: out.append("blue_stone")
	for q: Array in spec.nest.bright:
		if law.eco.count(str(q[0]), false) > 0: out.append(str(q[0]))
	return out

func _selected(options: Array[String]) -> String:
	return _offer if _offer in options else options[0]

func _choosing() -> bool:
	return _in("石缝") and not main.player.hands and _full <= 0.0 and _by_nest() and _robbed()

func _turn_offer() -> bool:
	var delta := int(main.player.tapped("down")) - int(main.player.tapped("up"))
	var options := _offerings()
	if _offer != "" and _offer not in options:
		_offer = ""
		return true
	if delta == 0 or options.size() < 2: return false
	_offer = options[posmod(options.find(_selected(options)) + delta, options.size())]
	return true

func _slot(i: int, total: int) -> Vector2:
	return Vector2(float(spec.nest.at[0]) + (i - (total - 1) * 0.5) * 29.0, 68).round()

func _unhandled_input(event: InputEvent) -> void:
	if not event is InputEventMouseButton or event.button_index != MOUSE_BUTTON_LEFT or not event.pressed: return
	if main.player.sim_on or not _choosing(): return
	var options := _offerings()
	if options.size() < 2: return
	var pos: Vector2 = area.origin + event.position - _rooms["石缝"].at
	for i in options.size():
		if not Rect2(_slot(i, options.size()) - Vector2(13, 24), Vector2(27, 28)).has_point(pos): continue
		_offer = options[i]
		main.player.consume_interaction()
		get_viewport().set_input_as_handled()
		return

func _by_nest() -> bool:
	return _swapped() == "" and _fly.is_empty() and _free() and _in("石缝") and absf(main.player.position.x - _rooms["石缝"].at.x - float(spec.nest.at[0])) <= float(spec.nest.reach)

func _at_nest() -> void:
	var o: Vector2 = _rooms["石缝"].at
	var nest: Vector2 = v(spec.nest.at)
	var p: CharacterBody2D = main.player
	var hers: Vector2 = p.feet() - o + Vector2(0, -22)
	var id := "blue_stone"
	var took: bool = not main.flag("nook_stone")
	if took:
		if not law.eco.find(id).ok:
			_full = 2.0
			return
		_fright = 0.0
		_settle = 9.0
		main.open_up("nook_stone")
		_sound("pigeon_flap", -8.0)
	else:
		var options := _offerings()
		if options.is_empty() or (_offer != "" and _offer not in options): return
		id = _selected(options)
		if not law.eco.drop(id).ok: return
		if id == "blue_stone":                                       # 又放回去了：当没拿过
			main.set_flag("nook_stone", false)
			main.memory.opened.erase("nook_stone")
			main.save_game()
		else: main.open_up("nook_swap:" + id)
		_flock.clear()
	_fly = {"id": id, "a": nest if took else hers, "b": hers if took else nest, "t": 0.0}
	law.sfx("pickup")
	if absf(o.x + nest.x - p.position.x) > 4.0: p.facing = 1 if o.x + nest.x > p.position.x else -1
	if p.look.has_method("reach_up"): p.look.reach_up(Vector2(p.position.x + p.facing * 13.0, o.y + nest.y - 6.0), 0.35)

func _dress_nest(dt := 9.0) -> void:
	_blue.modulate.a = move_toward(_blue.modulate.a, float(not main.flag("nook_stone") and not _fly.get("id", "") == "blue_stone"), dt / 0.5)
	_warm.modulate.a = move_toward(_warm.modulate.a, float(_swapped() != "" and _fly.is_empty()), dt / 0.8)

func _draw_nest(on: Node2D) -> void:
	var q: Dictionary = spec.nest
	var her: float = main.player.position.x - _rooms["石缝"].at.x
	var cross := _robbed()
	for i: int in q.birds.size():
		var b: Array = q.birds[i]
		var foot := v(b)
		var face := int(b[2])
		var u := _fright - 0.07 * i
		if cross or _fright < 4.0: face = 1 if her > foot.x else -1                        # 都扭头看着她
		if u > 0.0 and u < 0.9:                                                             # 惊得扑起来，又落回原处
			_bird(on, foot + Vector2(sin(u * 7.0 + i) * 3.0, -6.0 - 15.0 * sin(PI * u / 0.9)), 4 + int(u * 14.0) % 4, int(b[3]), face)
			continue
		if i == _inspect and _settle >= 0.58 and _settle < 2.2:
			_inspect_nest(on, foot, int(b[3]), _settle - 0.58)
			continue
		var nod := _settle - 0.1 * i
		if nod >= 0.0 and nod < 0.65:
			face = 1 if q.at[0] > foot.x else -1
			_bird(on, foot, 1 if nod < 0.12 else (2 if nod < 0.28 or nod > 0.48 else 3), int(b[3]), face, true)
			continue
		var beat := fposmod(_t + i * 1.37, 5.1 + i * 0.4)
		_bird(on, foot, 1 if beat < 0.5 else (2 + int(beat * 5.0) % 2) if beat > 3.9 and not cross else 0, int(b[3]), face, true)
	var fly := str(_fly.get("id", ""))
	if not main.flag("nook_stone") and fly != "blue_stone": _stone(on, v(q.stone))
	elif _swapped() != "" and fly == "": _shiny(on, _swapped(), v(q.at))
	if _settle < 0.7:
		_glint(on, v(q.at) + Vector2(2, -13), _settle / 0.7, not main.flag("nook_stone"))
	if _choosing(): _draw_offers(on)
	if fly == "": return
	var k := smoothstep(0.0, 1.0, float(_fly.t) / 0.35)
	var at: Vector2 = Vector2(_fly.a).lerp(_fly.b, k) - Vector2(0, 10.0 * sin(k * PI))
	if fly == "blue_stone": _stone(on, at + v(q.stone) - v(q.at))
	else: _shiny(on, fly, at)

# 鸽子蹬地、落在窝沿探两下，最后滑回地面。飞时对身子，停时对脚。
func _inspect_nest(on: Node2D, foot: Vector2, row: int, t: float) -> void:
	var nest := v(spec.nest.at)
	var face := 1 if nest.x > foot.x else -1
	var rim := nest + Vector2(-14 * face, 3)
	if t >= 0.44 and t < 1.12:
		_bird(on, rim, 2 + int((t - 0.44) * 6.0) % 2, row, face, true)
		return
	var back := t >= 1.12
	var k := (t - 1.12) / 0.5 if back else t / 0.44
	var at := foot.lerp(rim, 1.0 - k if back else k)
	at.y -= 6.0 + (10.0 if back else 18.0) * 4.0 * k * (1.0 - k)
	_bird(on, at, 4 + int(t * 14.0) % 4, row, -face if back else face)

func _draw_offers(on: Node2D) -> void:
	var options := _offerings()
	if options.size() < 2: return
	var chosen := _selected(options)
	for i in options.size():
		var id := options[i]
		var pos := _slot(i, options.size())
		if id == chosen:
			on.draw_rect(Rect2(pos - Vector2(6, 0), Vector2(12, 1)), Color8(255, 208, 121))
			pos.y -= 5
			_glint(on, pos + Vector2(6, -13), fposmod(_t, 1.6), id == "blue_stone")
		if id == "blue_stone": _stone(on, pos + v(spec.nest.stone) - v(spec.nest.at))
		else: _shiny(on, id, pos)

# 鸽嘴、缝口、窝里同一束反光，先亮一点，再收成一粒。
func _glint(on: Node2D, at: Vector2, phase: float, blue := false) -> void:
	if phase <= 0.0 or phase >= 1.0: return
	var r := roundi(4.0 * sin(phase * PI))
	var c := Color8(146, 213, 255) if blue else Color8(255, 198, 94)
	var center := at.round()
	on.draw_rect(Rect2(center - Vector2(0, r), Vector2(1, 2 * r + 1)), c)
	on.draw_rect(Rect2(center - Vector2(r, 0), Vector2(2 * r + 1, 1)), c)
	if r > 1: on.draw_rect(Rect2(center - Vector2.ONE, Vector2(3, 3)), Color8(255, 250, 218))

func _stone(on: Node2D, at: Vector2) -> void:
	on.draw_texture_rect_region(_pics["石缝_蓝石头"], Rect2(at.round(), Vector2(24, 22)), Rect2(24 * (int(_t * 1000.0 / float(spec.nest.stone_ms)) % 4), 0, 24, 22))

func _shiny(on: Node2D, id: String, foot: Vector2) -> void:
	if id == "copper_bead":
		on.draw_texture(_pics["石缝_铜珠"], (foot - Vector2(8, 15)).round())
		return
	for q: Array in spec.nest.bright: if str(q[0]) == id: on.draw_texture_rect_region(_pics["石缝_亮东西"], Rect2((foot - Vector2(8, 15)).round(), Vector2(16, 16)), Rect2(16 * int(q[1]), 0, 16, 16))

## at：站着是脚，飞着是身子
func _bird(on: Node2D, at: Vector2, cell: int, row: int, face: int, sit := false, a := 1.0) -> void:
	_cut(on, "鸽子", Rect2(Vector2(cell, row) * BIRD, BIRD), at, SIT if sit else WING, face, a)

func _cut(on: Node2D, n: String, from: Rect2, at: Vector2, pivot: Vector2, face: int, a := 1.0) -> void:
	if face < 0: pivot.x = from.size.x - pivot.x
	var to := Rect2((at - pivot).round(), from.size)
	if face < 0: to.size.x = -to.size.x                              # 宽写成负的就是左右翻，左上角不变
	on.draw_texture_rect_region(_pics[n], to, from, Color(1, 1, 1, a))

# ---------------------------------------------------------------- 外头：叼着东西往缝里飞
func _near(p: Variant, far := 520.0) -> bool:
	return not _away() and (main.player.position - home).distance_to(v(p)) < far

func _carrying(dt: float) -> void:
	_echo += dt
	if not _carry.is_empty():
		_carry.t += dt
		if float(_carry.t) >= float(spec.carry.sec):
			_carry = {}
			_echo = 0.0
			if _near(spec.carry.to, 260.0): _sound("pigeon_flap", -16.0)
		return
	if not _near(spec.carry.to) or absf(main.player.position.y - home.y - spec.carry.to[1]) > 96.0: return
	_next -= dt
	if _next > 0.0: return
	_next = randf_range(spec.carry.every[0], spec.carry.every[1])
	_carry = {"t": 0.0, "kind": _nth % 3}
	_nth += 1

## 一路滑下来，到了缝口收着劲
func _carry_at(u: float) -> Vector2:
	var k := u + 0.25 * sin(u * PI) * (1.0 - u)
	return v(spec.carry.from).lerp(v(spec.carry.by), k).lerp(v(spec.carry.by).lerp(v(spec.carry.to), k), k) + Vector2(0, 3.0 * sin(u * 21.0) * (1.0 - u))

# ---------------------------------------------------------------- 跟着她叫
func _gully() -> bool:
	var r: Array = spec.follow.in
	return Rect2(r[0], r[1], r[2], r[3]).has_point(main.player.position - home)

func _following(dt: float) -> void:
	if _away(): return                                               # 她在里头：外头的停在原处等
	var want: bool = _robbed() and _gully()
	if want and _flock.is_empty() and not main.busy:
		for i: int in int(spec.follow.many):
			var from: Vector2 = v(spec.carry.to) if _near(spec.carry.to, 120.0) else main.cam_pos - home + Vector2(-30.0 - 26.0 * i, 40.0 + 24.0 * i)      # 从窝里追出来；走远了又回来的，从屏幕外头飞进来
			_flock.append({"pos": from, "vel": Vector2(40, -30), "st": "fly", "face": 1, "still": -0.25 * i, "gone": 0.0, "a": 0.0})
	if _flock.is_empty(): return
	var p: CharacterBody2D = main.player
	var her: Vector2 = p.position - home
	var hid: bool = area.town.indoors(p.feet())                      # 她进屋了：在外头等着
	for i: int in _flock.size():
		var b: Dictionary = _flock[i]
		b.a = move_toward(float(b.a), float(want), dt / 0.6)
		if not want:                                                 # 出了凉沟，或者窝里又亮了：掉头回去
			b.st = "fly"
			_steer(b, b.pos + Vector2(-120, -90), dt, 200.0)
			continue
		if Vector2(b.pos).distance_to(her) > 620.0 and not hid:
			b.pos = main.cam_pos - home + Vector2(-30.0 - 26.0 * i, 50.0 + 22.0 * i)
			b.vel = Vector2(120, 0)
			b.st = "fly"
		var spot: Vector2 = her + Vector2([-34.0, 40.0, -62.0][i % 3], -58.0 - 12.0 * (i % 2)) + Vector2(sin(_t * 1.7 + i * 2.1) * 16.0, sin(_t * 2.6 + i) * 7.0)
		if hid: spot = Vector2(b.pos).lerp(b.pos + Vector2(sin(_t * 1.3 + i) * 14.0, cos(_t * 1.9 + i) * 8.0), 0.5)
		b.still = float(b.still) + dt if p.state == "ground" and absf(p.velocity.x) < 8.0 else -0.25 * i
		if b.st == "sit":
			b.face = 1 if her.x > b.pos.x else -1
			if not hid and Vector2(b.pos).distance_to(her) > 64.0 + 10.0 * i:
				b.st = "fly"
				b.vel = Vector2(signf(her.x - b.pos.x) * 40.0, -90.0)
				if i == 0: _sound("pigeon_flap", -14.0)
			continue
		var perch := _perch(her, i) if float(b.still) > 1.1 and not hid else Vector2.INF
		if perch != Vector2.INF: spot = perch + Vector2(0, -6)
		_steer(b, spot, dt, 330.0)
		if perch != Vector2.INF and Vector2(b.pos).distance_to(spot) < 3.0 and Vector2(b.vel).length() < 26.0:
			b.st = "sit"
			b.pos = perch
			b.vel = Vector2.ZERO
	if not want:
		if _flock.all(func(b: Dictionary) -> bool: return float(b.a) <= 0.0): _flock.clear()
		return
	_coo -= dt
	if _coo > 0.0 or main.busy: return
	_coo = randf_range(spec.follow.coo[0], spec.follow.coo[1])
	var who: Dictionary = _flock[randi() % _flock.size()]
	who["say"] = _t
	_sound("pigeon_coo", -11.0 if not hid else -20.0, randf_range(0.92, 1.12))

## 带阻尼地追过去：快慢是连着变的，不会一下掉头
func _steer(b: Dictionary, to: Vector2, dt: float, most: float) -> void:
	b.vel = (Vector2(b.vel) + ((to - Vector2(b.pos)) * 14.0 - Vector2(b.vel) * 6.4) * dt).limit_length(most)
	b.pos = Vector2(b.pos) + Vector2(b.vel) * dt
	if absf(b.vel.x) > 14.0: b.face = 1 if b.vel.x > 0.0 else -1

## 她停下来：在她左右找一块真有地的地方落下。这边没有就换那边，都没有就接着飞
func _perch(her: Vector2, i: int) -> Vector2:
	for dx: float in [[-30.0, 34.0], [34.0, -52.0], [-52.0, 56.0]][i % 3]:
		var x := roundf(her.x + dx)
		for y: float in area.floors_at(x + home.x): if absf(y - home.y - her.y) < 14.0: return Vector2(x, y - home.y)
	return Vector2.INF

func _draw_birds() -> void:
	_birds.position = home
	if _away(): return
	if not _carry.is_empty():
		var u: float = float(_carry.t) / float(spec.carry.sec)
		var a := 1.0 - smoothstep(0.86, 1.0, u)                       # 缝里头是黑的，飞进去就看不见了
		_cut(_birds, "叼东西的鸽子", Rect2(30 * (int(_carry.kind) * 4 + int(_t * 1000.0 / (130.0 if u < 0.7 else 90.0)) % 4), 0, 30, 32), _carry_at(u), Vector2(12, 12), -1, a)
		if u < 0.86: _glint(_birds, _carry_at(u) + Vector2(-9, 3), fposmod(u * 4.0, 1.0) * 1.8)
	elif _echo < 0.8:
		_glint(_birds, v(spec.carry.to) + Vector2(3, 6), (_echo - 0.16) / 0.64)
	for i: int in _flock.size():
		var b: Dictionary = _flock[i]
		var cooing: bool = _t - float(b.get("say", -9.0)) < 0.9
		if b.st == "sit": _bird(_birds, b.pos, (1 if fposmod(_t * 4.0, 1.0) < 0.5 else 0) if cooing else 1 if fposmod(_t + i * 1.7, 3.3) < 0.4 else 0, i % 3, int(b.face), true, float(b.a))
		else: _bird(_birds, b.pos, 4 + int(_t * (12.0 if b.vel.y < 20.0 else 8.0) + i) % 4, i % 3, int(b.face), false, float(b.a))

# ================================================================ 风筝
func _by_kite() -> bool:
	var q: Dictionary = spec.kite
	if main.flag("nook_kite") or _rise >= 0.0 or _tug >= 0.0 or _walk or not _free(): return false
	var f: Vector2 = main.player.feet() - home
	return f.x >= float(q.tie[0]) - 8.0 and f.x <= float(q.stand) + float(q.reach) and absf(f.y - float(q.y)) < 10.0

func _kite(dt: float) -> void:
	var q: Dictionary = spec.kite
	var p: CharacterBody2D = main.player
	if _rise >= 0.0 and _rise < 90.0: _rise += dt
	if _walk:                                                        # 自己走两步，站到线的里头那边
		if p.carried or p.stun > 0.0: return _free_her()
		p.frozen = true
		var left: float = home.x + float(q.stand) - p.position.x
		var brake: float = p.velocity.x * p.velocity.x * p.DECEL_TIME / (2.0 * p.RUN_SPEED)
		p.lead = int(signf(left)) if absf(left) > brake + 2.0 else 0
		if absf(left) < 5.0 and absf(p.velocity.x) < 2.0:
			_walk = false
			p.lead = 0
			p.facing = -1
			_tug = 0.0
			law._cam_to = Vector2(-50, float(q.look))                 # 往下看：叶子里那条鱼在动
			_peek = true
		return
	if _tug >= 0.0:
		if p.carried or p.stun > 0.0: return _free_her()
		var was := _tug
		_tug += dt
		if p.look.has_method("hauling") and _tug < TUG - 0.15: p.look.hauling(home + v(q.tie) + Vector2(2, 0), smoothstep(HIT - 0.12, HIT + 0.05, _tug) * (1.0 - smoothstep(HIT + 0.2, TUG - 0.15, _tug)))
		if was < HIT and _tug >= HIT:
			_pulled += 1
			law.sfx("branch_shift")
			if _pulled >= 3:
				_rise = 0.0
				main.open_up("nook_kite")
				_sound("rope_throw", -6.0)
				law._cam_to = Vector2(10, -50)
		if _tug >= (TUG if _pulled < 3 else TUG + 1.0): _free_her()
	elif _peek and (absf(p.position.x - home.x - float(q.stand)) > 34.0 or _rise > 3.4 or p.state != "ground"): _let_cam()

func _free_her() -> void:
	_walk = false
	_tug = -1.0
	main.player.lead = 0
	if not main.player.carried and not main.busy: main.player.frozen = false

func _let_cam() -> void:
	if _peek and is_instance_valid(law): law._cam_to = Vector2.ZERO
	_peek = false

## 叶子和栽着的那条鱼：使上劲以后几秒
func _shook() -> float:
	return _tug - HIT if _tug >= HIT else 9.0

## 拴着的那一点飞在哪：横着的 8 字
func _hover(t: float) -> Vector2:
	var s: Array = spec.kite.swing
	var w := TAU * t / float(s[2])
	return v(spec.kite.fly) + Vector2(float(s[0]) * sin(w), float(s[1]) * sin(2.0 * w))

func _tie_at() -> Vector2:
	var q: Dictionary = spec.kite
	var last := v(q.down) + v(q.down_tie[3])
	if _rise < 0.0: return _hover(_t)
	var k := clampf((_rise - 0.16) / float(q.rise), 0.0, 1.0)         # 先顿一下，再越冲越快，快到了慢下来
	k = k * k * (3.0 - 2.0 * k)
	var by := v(q.by)                                                 # 先往左冲到空地方，风一兜，再往右上去
	return last.lerp(by, k).lerp(by.lerp(_hover(_t), k), k)

## 飞到叶子和吊桥当中那片空的地方，才从叶子前头换到桥后头去
func _behind() -> bool:
	return main.flag("nook_kite") and (_rise < 0.0 or _tie_at().y < -2872.0)

func _gust() -> float:
	return WIND.gust(main.clock, home.x + float(spec.kite.tie[0])) * WIND.still      # 和布、草、沙同一阵风

## 一根线，一格挨着一格。松的时候往下坠，两头不动
static func _thread(on: Node2D, a: Vector2, b: Vector2, sag: float, keep := Callable()) -> void:
	var n := int(maxf(absf(b.x - a.x), absf(b.y - a.y)) + 4.0 * absf(sag)) + 2      # 坠得深、两头又近的时候多走几格，中间不断
	var last := Vector2.INF
	for i: int in n + 1:
		var u := float(i) / n
		var p := (a.lerp(b, u) + Vector2(sag * 0.55, sag) * 4.0 * u * (1.0 - u)).round()
		if p == last: continue
		last = p
		if not keep.is_valid() or keep.call(p): on.draw_rect(Rect2(p, Vector2.ONE), LINE)

func _sees(r: Rect2) -> bool:
	return Rect2(area.origin - home, main.VIEW).intersects(r)

func _hang_tie() -> Vector2:
	var q: Dictionary = spec.kite
	return v(q.down) + v(q.down_tie[mini(_pulled, 2)])

## 栽着的时候线松几成
func _slack() -> float:
	var pull := 0.0
	if _tug >= 0.0: pull = smoothstep(0.35, HIT, _tug) * (1.0 - smoothstep(HIT + 0.2, TUG, _tug))
	return 15.0 * (1.0 - maxf(_gust(), pull)) + 1.0

func _draw_over() -> void:
	_over.position = home
	var q: Dictionary = spec.kite
	if _sees(Rect2(7560, -3140, 500, 470)):
		_over.draw_texture(_pics["风筝_桩"], v(q.stake))
		var cut := float(q.leaf_line)
		if not main.flag("nook_kite"): _thread(_over, v(q.tie), _hang_tie(), _slack(), func(p: Vector2) -> bool: return p.y < cut)
		elif not _behind():
			_thread(_over, v(q.tie), _tie_at(), 2.0)
			_kite_pic(_over)
	var t: Dictionary = spec.tree
	if _sees(Rect2(7800, -2000, 200, 130)):
		_over.draw_texture_rect_region(_pics["树外_第三根绳子"], Rect2(v(t.rope), Vector2(126, 56)), Rect2(126 * (int(_t / 0.16) % 8 if _noon else 0), 0, 126, 56))
		if not _peel.is_empty():
			var u: float = float(_peel.t) / 2.6
			var at := v(t.peel) + Vector2(sin(u * 9.0) * 6.0, float(t.peel_fall) * u)
			_over.draw_texture_rect_region(_pics["树外_葡萄皮"], Rect2(at.round(), Vector2(10, 8)), Rect2(10 * (int(float(_peel.t) / 0.12) % 4), 0, 10, 8), Color(1, 1, 1, 1.0 - smoothstep(0.93, 1.0, u)))

## 冲出来：头 0.16 秒还是昂着头那张，接着换成飞的，拴线的那一点不动
func _kite_pic(on: Node2D) -> void:
	var q: Dictionary = spec.kite
	if _rise >= 0.0 and _rise < 0.16:
		on.draw_texture_rect_region(_pics["风筝_起来"], Rect2(v(q.down), Vector2(200, 128)), Rect2(600, 0, 200, 128))
		return
	on.draw_texture_rect_region(_pics["风筝_飞"], Rect2((_tie_at() - v(q.fly_tie)).round(), Vector2(150, 112)), Rect2(150 * (int(_t / (0.13 if _rise < 0.0 or _rise > 3.0 else 0.08)) % 8), 0, 150, 112))

func _draw_leaf() -> void:
	_leaf.position = home
	var at := v(spec.kite.leaf)
	if not _sees(Rect2(at, Vector2(116, 66))): return
	var s := _shook()
	_leaf.draw_texture_rect_region(_pics["风筝_叶子"], Rect2(at, Vector2(116, 66)), Rect2(116 * (1 + int(s / 0.1) if s < 0.3 else 0), 0, 116, 66))

func _draw_under() -> void:
	_under.position = home
	if main.flag("nook_kite") or not _sees(Rect2(v(spec.kite.down), Vector2(200, 128))): return
	var q: Dictionary = spec.kite
	var cut := float(q.leaf_line)
	_under.draw_texture_rect_region(_pics["风筝_起来"], Rect2(v(q.down), Vector2(200, 128)), Rect2(200 * mini(_pulled, 2), 0, 200, 128))
	_thread(_under, v(q.tie), _hang_tie(), _slack(), func(p: Vector2) -> bool: return p.y >= cut)

func _draw_sky() -> void:
	_sky.position = home
	if not _behind() or not _sees(Rect2(7600, -3140, 460, 330)): return
	_thread(_sky, v(spec.kite.tie), _tie_at(), 5.0 + 3.0 * sin(_t * 0.9))
	_kite_pic(_sky)

## 离得远：小的那张画在屏幕上，镜头走它也慢慢走。大的那只快进画面了就先淡掉，不会一屏两只
func _draw_far() -> void:
	var q: Dictionary = spec.kite
	var r: Array = q.far.in
	var cam: Vector2 = area.origin - home
	var on: bool = _behind() and (_rise < 0.0 or _rise > 4.0) and not _away() and Rect2(r[0], r[1], r[2], r[3]).has_point(cam) and not _sees(Rect2(7600, -3140, 460, 330))
	_far_k = move_toward(_far_k, float(on), get_process_delta_time() / 0.5)
	if _far_k <= 0.0: return
	_far.position = home + cam
	var s: Array = q.swing
	var w := TAU * _t / float(s[2])
	var tie := Vector2(float(q.far.x[0]) - float(q.far.x[1]) * (cam.x - float(q.far.x[2])), float(q.far.y[0]) - float(q.far.y[1]) * (cam.y - float(q.far.y[2]))) + Vector2(float(s[0]) * sin(w), float(s[1]) * sin(2.0 * w)) * 0.5
	if tie.y < -50.0: return
	_far.modulate.a = _far_k
	_thread(_far, tie, tie + Vector2(-70, 300), 9.0)                  # 线往下风头的反面去，一直垂到屏幕底下
	_far.draw_texture_rect_region(_pics["风筝_飞_远"], Rect2((tie - v(q.far_tie)).round(), Vector2(78, 58)), Rect2(78 * (int(_t / 0.13) % 8), 0, 78, 58))

# ================================================================ 大树后头
func _sisters(dt: float) -> void:
	var q: Dictionary = spec.tree
	var here := _in("树后")
	if not here and not _sees(Rect2(7800, -2000, 200, 130)): _noon = main.part in ["noon", "afternoon"]      # 看得见绳子、看得见人的时候不换
	if not _peel.is_empty():
		_peel.t += dt
		if float(_peel.t) >= 2.6: _peel = {}
	elif _noon and _near(q.peel):
		_peel_in -= dt
		if _peel_in <= 0.0:
			_peel_in = randf_range(q.peel_every[0], q.peel_every[1]) - 2.6
			_peel = {"t": 0.0}
	if _seen >= 0.0: _seen += dt
	if not here or not _noon:
		_in_tree = 0.0
		if not here: _seen = -1.0
		return
	if main.busy or main.flag("nook_sisters"): return
	_in_tree += dt
	if _in_tree < float(q.see_sec) and main.player.position.x - _rooms["树后"].at.x < float(q.see_x): return
	if main.player.look.disguised(): return                          # 变成了东西：没看见人
	_seen = 0.0
	main.open_up("nook_sisters")

func _draw_tree(on: Node2D) -> void:
	var n := "树后头_两姐妹" if _noon else "树后头_空吊床"
	var cell := int(_t / 0.26) % 6
	if _noon:
		cell = int(_t / 0.16) % 10
		if main.flag("nook_sisters"): cell = 12 + int(_t / 0.16) % 6
		if _seen >= 0.0 and _seen < 0.8: cell = 10 if _seen < 0.18 else 11
		elif _seen >= 0.8: cell = 12 + int((_seen - 0.8) / 0.16) % 6
	on.draw_texture_rect_region(_pics[n], Rect2(v(spec.tree.at), Vector2(258, 140)), Rect2(258 * cell, 0, 258, 140))

# ================================================================ 声音
func _sound(n: String, db: float, pitch := 1.0) -> void:
	var path := "res://planets/audio/sfx/%s.wav" % n
	if DisplayServer.get_name() == "headless" or not ResourceLoader.exists(path): return
	var a := AudioStreamPlayer.new()
	a.stream = load(path)
	a.volume_db = db
	a.pitch_scale = pitch
	add_child(a)
	a.play()
	a.finished.connect(a.queue_free)
