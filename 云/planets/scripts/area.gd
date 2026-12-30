extends Node2D
## 一个区域（大区域或小房间），从 art/areas/<id>/ 的图层和 walk.json 现搭出来。
##
## walk.json 是 Codex 按《场景设计原则》交的：nodes（具名点）、paths（a→b 的折线，kind = walk / stairs / platform /
## ladder / lift，可带 requires）、doors（at 节点 → to 区域的 entry 节点）、actions（at 节点按 E 设 flag）、layers（视差）。
## 门由 main.doors_of() 给：砂岩星球的在 data/world.json 的 links 里，雪原的还在 walk.json 里。
## 另外认这几项：layers 里 repeat = true 左右循环铺；open_ends = 这些死胡同端点不立墙（平台边，走出去就跳下去）；
## fold_walls = 折返点（两条路都在同一边），空的那一边立墙。
## 这里把它变成真的物理：
## - walk / stairs → 单向地面（碰撞层 1），platform → 单向平台（碰撞层 3，按 ↓ 落下去）；
## - 地面的死胡同端点立一道看不见的墙（碰撞层 2），区域左右边界也有墙；ladder / lift 不算地面，不挡；
## - ladder / lift 变成攀爬段，交给 player.gd 去爬；
## - 带 requires 的路在条件满足前不生效，两头各立一道墙。
## - 带 house 的路 / 梯子只在进了那栋房子以后才有（楼上的地板），两头的墙也是；house 梯子从房子底下往上爬总是行的（地窖）。
## - 带 closed_in 的路反过来：人在那栋房子里的时候没有（窑顶，不然在窑里往上一跳就穿出去了）。
## - 梯子写了 grounded = true：两头都落在地上（梯子脚在别的路中间、没有断成节点的时候写）。
##
## 大地图（data/maps/，一颗星球很多块）也走这里：worldmap.gd 先把各块的数拼成一份，路、梯子、碰撞全程都在；
## 图交给 stream（走近了加载），房子、前墙、小物件交给 town。
##
## 躲藏变身（../云/scripts/octo_mimic.gd）要的三样在 mimic_source()：主层整张图、它左上角的世界坐标、地面高度函数。

const FX := preload("res://planets/scripts/area_fx.gd")
const TOWN := preload("res://planets/scripts/town.gd")
const STREAM := preload("res://planets/scripts/stream.gd")
const UNDER := preload("res://planets/scripts/under.gd")
const BACKDROP := preload("res://planets/scripts/backdrop.gd")
const SKY := preload("res://planets/scripts/sky.gd")
const CROWD := preload("res://planets/scripts/crowd.gd")
const OPENS := preload("res://planets/scripts/opens.gd")
const TOUCH := preload("res://planets/scripts/touch.gd")
const GOU := preload("res://planets/scripts/lianggou.gd")
const HANG := preload("res://planets/scripts/hang.gd")
const HANGING := "res://planets/art/newlook/踩上去会动/"      # 一区一个文件夹；没有的区就还是画死的
const L_FLOOR := 1
const L_WALL := 2
const L_PLATFORM := 4
## walk.json 可以写 wall_h 换掉它：44 比跳起来的 49 矮，能翻过去掉出地图；砂岩星球用 90，已核对头上没有别的路。
## 死胡同 / 没开的路两头的墙高：比晨（40）高一点；太高会戳进楼上那层地面（废料站梯子顶就被挡过）
const WALL_H := 44.0

var id := ""
var book: Dictionary
var nodes: Dictionary
var size_px := Vector2(480, 270)
var layers: Array[Sprite2D] = []
var ratios: Array[Vector2] = []
var chen_z := 0
var origin := Vector2.ZERO            # 镜头左上角（世界坐标），sync_parallax 每帧更新
var ladders: Array[Dictionary] = []   # {points, top, bottom, kind, requires}
var doors: Array[Dictionary] = []     # {at, pos, to, entry, requires, oneway}
var actions: Array[Dictionary] = []   # {at, pos, flag, kind 空的 = 按一下开、再按一下关；有字的是打通，见 opens.gd}
var opens: Node2D
var floor_paths: Array[Dictionary] = []
var rotors: Array[Sprite2D] = []
var town: Node2D                      # 不是大地图就是 null
var stream: Node2D                    # 同上
var unders: Array[Node2D] = []        # 底下黑的地方：光、水、木盆，见 under.gd
var crowds: Array[Node2D] = []       # 街上的路人，只是背景，见 crowd.gd
var touches: Array[Node2D] = []      # 草、松瓦、罐子对她的反应，见 touch.gd
var gou: Node = null               # 凉沟里会动的、远处的崖、前景、菜筐，见 lianggou.gd。只有新画面有
var underfoot: Node2D                # 她脚下的沙、土、石，见 underfoot.gd
var hangs: Array[Node2D] = []         # 集市、暗渠、陶瓦镇踩上去会动的梯子、木台、挂铺、棚顶，见 hang.gd。凉沟的归 gou
var shifts: Node = null               # 看得见的摊子当面收、当面开，见 stall_shift.gd。没开就是 null
var main: Node   # 用来问 flag（allowed）

static func v(p) -> Vector2:
	return Vector2(float(p[0]), float(p[1]))

func build(area_id: String, owner_main: Node) -> void:
	id = area_id
	main = owner_main
	name = area_id
	book = main.read_book(id)
	nodes = book.nodes
	size_px = v(book.size)
	if book.has("blocks"):
		stream = STREAM.new()
		add_child(stream)
		stream.build(self)
	_build_layers()
	if stream:
		town = TOWN.new()
		add_child(town)
		town.build(self, chen_z - int(TOWN.Z.player))
		stream.town = town
		add_child(stream.over)              # 排在房子后面加：同一层里压着房子
		stream.no_front = _scenery.get("no_front", [])
		if _scenery.has("wide"): stream.add_wides(_scenery.wide.filter(func(w): return not w.has("later") or "--later" in OS.get_cmdline_user_args()))
	if stream and main.newlook: for region in ["集市", "暗渠", "陶瓦镇", "屋里", "擦过去", "擦过去二"]: _build_hang(region)
	_build_geometry()
	_build_columns()
	_build_effects()
	refresh_gates()
	for path in book.get("under", []):
		if main.newlook and FileAccess.file_exists(path.replace(".json", "_new.json")): path = path.replace(".json", "_new.json")
		unders.append(UNDER.new())
		add_child(unders[-1])
		unders[-1].build(self, path)
	if book.has("gou"):
		gou = GOU.new()
		add_child(gou)
		gou.build(self, book.gou)
	for path in book.get("crowd", []):
		crowds.append(CROWD.new())
		add_child(crowds[-1])
		crowds[-1].build(self, path)
	for path in book.get("touch", []):
		if main.newlook and FileAccess.file_exists(path.replace(".json", "_new.json")): path = path.replace(".json", "_new.json")
		touches.append(TOUCH.new())
		add_child(touches[-1])
		touches[-1].build(self, path)
	if stream and main.newlook and FileAccess.file_exists("res://planets/data/underfoot.json"):      # 脚下的沙、土、石，见 underfoot.gd
		underfoot = (load("res://planets/scripts/underfoot.gd") as GDScript).new()
		add_child(underfoot)
		underfoot.build(self)

## 踩上去会动的，按画在哪一层分成几个节点：cliff 崖和桥中间，upper、lower 就在那两层上面，main 桥那一层，front 棚架那一层。
## prop = 搭在小物件上的，压在它前头、人后头。
## 「front@sand_huaishu/yan」= 靠在这栋房子墙上的，进了这屋跟着前墙一起淡掉；「in@sand_huaishu/yan」= 屋里靠着后墙的，和「室内」那张一层，前墙盖着它
func _build_hang(region: String) -> void:
	if not FileAccess.file_exists(HANGING + region + "/件.json"): return
	var spec: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(HANGING + region + "/件.json"))
	for l: String in spec.layers:
		var h := HANG.new()
		h.name = "踩上去会动_%s_%s" % [region, l]
		var at := l.get_slice("@", 0)
		h.z_index = {"cliff": int(stream.z_of.cliff) + 1, "upper": int(stream.z_of.upper), "lower": int(stream.z_of.lower), "main": int(stream.z_of.main), "front": int(stream.z_of.main) + 5, "prop": int(stream.z_of.main) + 7, "body": int(stream.z_of.main) + int(TOWN.Z.body), "in": int(stream.z_of.main) + int(TOWN.Z.inside)}[at]
		h.set_meta("speed", Vector2.ONE)       # air.gd 看见这个就给地面那份光
		h.set_meta("inside", at == "in")
		if at == "in": h.set_meta("house", l.get_slice("@", 1))      # air.gd 看见这个就给屋里那份光
		add_child(h)
		h.build(self, HANGING + region, v(book.home_at) - v(spec.corner), l)
		# 这些零件直接挂在世界下，画图和踩踏要用同一个区块原点。凉沟另有自己的父节点。
		h.position = h.where
		hangs.append(h)
		if at == "front" and l.contains("@"): town.fade_with(l.get_slice("@", 1), h)

## 大地图里整颗星球共用一套的远景：不跟着世界一起动、又不是前景的层
func is_backdrop(spec: Dictionary) -> bool:
	return v(spec.speed).x < 1.0

## 大地图里节点名前面有块名；只写了后半截的当成 home 那块的。接缝上焊成一个的点，两边的名字都认
func key(n: String) -> String:
	if stream == null or nodes.has(n): return n
	if not n.contains("/"): n = str(book.home) + "/" + n
	return str(book.welds.get(n, n))

var backdrop: BACKDROP               # 陶瓦镇的背景（旧的 8 层，或者 --newlook 的那套），没有就是 null（别的星球、自测用的假地图）
var _scenery := {}                   # data/maps/sand_jing.json
var _plain := 0                      # layers 里前几张是 home 那块自己的远景，后面是 backdrop 的

func _build_layers() -> void:
	var z := 0
	if str(book.get("scenery", "")) != "": _scenery = JSON.parse_string(FileAccess.get_file_as_string(book.scenery))
	for spec in book.layers:
		if stream and not is_backdrop(spec):          # 每块自己的层，走近了再加载
			if _scenery.has("far") and backdrop == null:
				_plain = layers.size()
				backdrop = BACKDROP.new()
				add_child(backdrop)
				z = backdrop.build(self, _scenery.far_new if main.newlook and _scenery.has("far_new") else _scenery.far, z)
				stream.back = backdrop
				for r in book.rooms:
					if r.name == "" or r.back <= 0.0: continue
					# 干瀑布的镜头框一直通到沟口，只有脚下进入房间或混合带才露天。
					var reach: Rect2 = r.frame.intersection(r.rect.grow_individual(FOOT_X, FOOT_Y, FOOT_X, FOOT_Y))
					if r.home == book.home_at and backdrop.boxes[0].encloses(reach): continue
					backdrop.boxes.append(reach)
					backdrop.homes.append(r.home)
				for n in _scenery.slots:      # 后二、后一：在背景和崖之间
					stream.z_of[n] = z
					z += 10
			stream.z_of[str(spec.name)] = z
			if str(spec.name) == "main":
				chen_z = z + int(TOWN.Z.player)
				z += 10
			z += 10
			continue
		var spr := Sprite2D.new()
		spr.name = str(spec.name)
		spr.texture = load("%s%s.png" % [book.home_dir if stream else "res://planets/art/areas/%s/" % id, spec.name])
		spr.centered = false
		spr.z_index = z
		if spec.get("repeat", false):       # 左右无缝的图：铺到镜头走到最右边也盖得住。大地图只铺一屏多，跟着镜头循环
			var w := spr.texture.get_width()
			var need := maxf(size_px.x - 480.0, 0.0) * v(spec.speed).x + 480.0 if stream == null else 480.0 + w
			spr.region_enabled = true
			spr.region_rect = Rect2(0, 0, w * ceilf(need / w), spr.texture.get_height())
			spr.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
		add_child(spr)
		layers.append(spr)
		ratios.append(v(spec.speed))
		if str(spec.name) == "main":
			chen_z = z + 5
			z += 10
		z += 10
	if stream: stream.z_of["最前"] = z
	if backdrop == null: _plain = layers.size()

## 镜头左上角 origin（世界坐标，已取整）变了以后，每层按自己的速度挪：和 Codex 测试场景里的公式一样。
func sync_parallax(cam_origin: Vector2) -> void:
	origin = cam_origin
	if stream:
		_sync_backdrop()
		return
	for i in layers.size():
		layers[i].position = origin - (origin * ratios[i]).round()

## 大地图的远景：以这间房的 home 那块为准（在那一块里和单独一块时一模一样）；左右循环，上下到了图的头就停住。
## laps = 往右绕了几圈，绕回来的那一下远景接着走，不跳
var laps := 0
func _sync_backdrop() -> void:
	var mid := origin + Vector2(240, 135)
	var room := room_at(mid)
	var rel: Vector2 = origin - room.home + Vector2(laps * float(ring_at(mid.x).w), -float(room.get("drop", 0.0)))
	var deep: bool = room.home != book.home_at
	var far := rel + Vector2(0, SKY.rise(rel.x, deep) if main.newlook else 0.0)
	if backdrop: backdrop.sync(origin, far, rooms_at(mid).reduce(func(sum, q): return sum + q[0].back * q[1], 0.0), deep)
	for i in _plain:
		layers[i].visible = backdrop == null or backdrop.a < 1.0
		var size := layers[i].texture.get_size()
		var at: Vector2 = (rel * ratios[i]).round()
		at.x = fposmod(at.x, size.x) if layers[i].region_enabled else clampf(at.x, 0.0, size.x - 480.0)
		layers[i].position = origin - Vector2(at.x, clampf(at.y, 0.0, size.y - 270.0))

## 这个 x 在哪一圈：{x0 真的那一圈从哪开始, w 一圈多宽, wrap, rect 连副本一共占的框, home_at}
func ring_at(x: float) -> Dictionary:
	for r in book.rings: if x < r.rect.end.x + 2000.0: return r
	return book.rings[-1]

# ---------------------------------------------------------------- 一间房
## 大地图的 views 里写了 frame 的就是一间房：{name, rect 人站在这里面算在这间, frame 镜头不能出去的框,
## back 露几成镇上的背景（0 = 没有）, home 远景的高低以哪一块为准, drop 这间的街面比陶瓦镇的低几像素（背景跟着低）, sound 环境声, loud 多响（分贝）}，坐标和 blocks 的 at 一样。哪间都不在就是整圈。
## 只写 foot 的（脚底在屏幕上多高）是另一回事，可以和房间叠着。
## 都只看人在哪，不看时间：从一间走到另一间，左右 FOOT_X、上下 FOOT_Y 像素里慢慢变过去，站着不动镜头就不动，来回踩着边也不会晃
const FOOT := 203.0
const FOOT_X := 240.0
const FOOT_Y := 90.0

static func _inside(r: Rect2, p: Vector2) -> float:
	var d: Vector2 = (p - p.clamp(r.position, r.end)).abs()
	return smoothstep(0.0, 1.0, 1.0 - d.x / FOOT_X) * smoothstep(0.0, 1.0, 1.0 - d.y / FOOT_Y)

## p 在哪几间，各占几成：[[room, 几成], …]，加起来是 1
func rooms_at(p: Vector2) -> Array:
	var ring: Dictionary = ring_at(p.x)
	var out := []
	var whole: Dictionary = {}
	var sum := 0.0
	var most := 0.0
	for r in book.rooms:
		if book.rings[r.ring] != ring: continue
		if r.name == "":
			whole = r
			continue
		var k := _inside(r.rect, p)
		if k <= 0.0: continue
		out.append([r, k])
		sum += k
		most = maxf(most, k)
	if most < 1.0:
		out.append([whole, 1.0 - most])
		sum += 1.0 - most
	for q in out: q[1] /= sum
	return out

## p 主要在哪一间
func room_at(p: Vector2) -> Dictionary:
	var best: Array = [{}, 0.0]
	for q in rooms_at(p): if q[1] > best[1]: best = q
	return best[0]

## 人站在 p 时，镜头不能出去的框
func cam_box(p: Vector2) -> Rect2:
	return room_at(p).frame if stream else Rect2(Vector2.ZERO, size_px)

## 人站在 p 时，镜头左上角该在哪
func cam_at(p: Vector2, foot_x: float, view: Vector2, dx := 0.0) -> Vector2:
	var want := p - Vector2(foot_x - dx, foot_at(p))
	var out := Vector2.ZERO
	for q in (rooms_at(p) if stream else [[{}, 1.0]]):
		var box: Rect2 = q[0].frame if stream else Rect2(Vector2.ZERO, size_px)
		out += want.clamp(box.position, box.position + (box.size - view).max(Vector2.ZERO)) * q[1]
	return out

## 人在 p，算不算掉出去了：低过最后站稳的那间（safe）的底，又没有进到别的房间
func fallen(p: Vector2, safe: Vector2) -> bool:
	if stream == null: return p.y > size_px.y + 80.0
	var was := room_at(safe)
	if p.y <= minf(was.rect.end.y, was.frame.end.y) + 80.0: return false
	var now := room_at(p)
	return now.name == "" or now == was

## 人站在 p 时，脚底在屏幕上多高（从上往下数）。平时 FOOT；views 里写了 foot 的那几片用自己的（开阔地 224，天露得多）
func foot_at(p: Vector2) -> float:
	var sum := 0.0
	var most := 0.0
	var out := 0.0
	for q in book.get("views", []):
		var k := _inside(q.rect, p)
		sum += k
		most = maxf(most, k)
		out += q.foot * k
	return (out + FOOT * (1.0 - most)) / (sum + 1.0 - most)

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

## 立在 (x, y) 的挡墙最高能多高：头上有别的路横过去（台阶从死胡同顶上跨过），墙只到那条路底下，不然走在上面的人也给挡住
func _headroom(x: float, y: float, most: float) -> float:
	for p in floor_paths:
		if p.house != "": continue
		for i in p.points.size() - 1:
			var a: Vector2 = p.points[i]
			var b: Vector2 = p.points[i + 1]
			if a.x == b.x or x < minf(a.x, b.x) or x > maxf(a.x, b.x): continue
			var gap := y - lerpf(a.y, b.y, (x - a.x) / (b.x - a.x))
			if gap > 20.0: most = minf(most, gap - 2.0)
	return most

## 一条路的两头：[0 或 -1, 从那头往路里走是往左 -1 还是往右 1]
static func _ends(pts: Array) -> Array:
	var out := []
	for e in [[0, pts[1][0] - pts[0][0]], [-1, pts[-2][0] - pts[-1][0]]]: out.append([e[0], -1 if e[1] < 0 else 1])
	return out

func _build_geometry() -> void:
	var walls := _static(L_WALL, "Walls")
	var walls_of := {}                    # 大地图一块一个墙体：开关一扇门只惊动那一块
	for k in book.get("blocks", []).size(): walls_of[k] = _static(L_WALL, "Walls_%d" % k)
	var wall_h := float(book.get("wall_h", WALL_H))
	# 区域左右边界
	for box in ([Rect2(Vector2.ZERO, size_px)] if stream == null else book.rings.map(func(r): return r.rect)):
		for x in [box.position.x, box.end.x]: _segment(walls, Vector2(x, -400), Vector2(x, size_px.y + 400), false)
	for w in book.get("walls", []): _segment(walls, v(w[0]), v(w[1]), false)      # 单写的墙（sand_new.json 的 walls）
	var degree := {}
	var leads := {}                       # 「点|往左还是往右」→ 有几条路从这个点往那边走
	for p in book.paths:
		if str(p.kind) in ["ladder", "lift"]: continue
		for e in _ends(p.points):
			var way := "%s|%d" % [p.a if e[0] == 0 else p.b, e[1]]
			leads[way] = int(leads.get(way, 0)) + 1
	for p in book.paths:
		var kind := str(p.kind)
		var pts: Array[Vector2] = []
		for q in p.points: pts.append(v(q))
		var wall: StaticBody2D = walls_of.get(int(p.get("block", -1)), walls)
		var req := str(p.get("requires", ""))
		if kind in ["ladder", "lift"]:
			var top := pts[0]
			var bottom := pts[0]
			for q in pts:
				if q.y < top.y: top = q
				if q.y > bottom.y: bottom = q
			ladders.append({"points": pts, "top": top, "bottom": bottom, "kind": kind, "requires": req, "a": str(p.a), "b": str(p.b), "house": str(p.get("house", "")), "grounded": bool(p.get("grounded", false))})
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
			"shapes": made, "gate_walls": [] as Array[CollisionShape2D], "branch_off": false, "house": str(p.get("house", "")), "closed_in": str(p.get("closed_in", "")), "uid": str(p.get("uid", "")), "block": int(p.get("block", -1)), "wall": wall}
		if not req.is_empty() and not p.get("bare", false):          # bare：没开的时候什么都没有，也不立墙（大秤的残骸顶）
			# 没开的路：两头往路里缩进 6 像素各立一道墙（不压在节点上，免得把站在节点上的晨挤下去）。
			# 那一头还有别的路往同一边走（街从台阶口上头过去、桥头旁边就是下崖的台阶）就不立，不然连那条也挡住了
			for e in _ends(p.points):
				if int(leads["%s|%d" % [p.a if e[0] == 0 else p.b, e[1]]]) > 1: continue
				var end_i: int = 0 if e[0] == 0 else pts.size() - 1
				var end: Vector2 = pts[end_i]
				var nxt: Vector2 = pts[1] if end_i == 0 else pts[pts.size() - 2]
				var inward := signf(nxt.x - end.x)
				if inward == 0.0: inward = 1.0
				var wx := end.x + inward * 6.0
				info.gate_walls.append(_segment(wall, Vector2(wx, end.y - wall_h), Vector2(wx, end.y + 4), false))
		for h in [info.house, info.closed_in]: if h != "": _by_house.get_or_add(h, []).append(idx)
		if info.uid != "": _by_uid.get_or_add(info.uid, []).append(idx)
		floor_paths.append(info)
	# 地面的死胡同：只有一条地面路连到这个点，就在节点外侧 6 像素立墙（梯子从这里往下也一样：按 ↓ 爬，不会走空掉下去）
	for fp in floor_paths:
		var pts: Array = fp.points
		for end_i in [0, pts.size() - 1]:
			var key: String = fp.a if end_i == 0 else fp.b
			var fold: bool = key in book.get("fold_walls", [])
			if (int(degree.get(key, 0)) != 1 and not fold) or key in book.get("open_ends", []): continue
			var end: Vector2 = pts[end_i]
			var prev: Vector2 = pts[1] if end_i == 0 else pts[pts.size() - 2]
			var out := signf(end.x - prev.x)
			if out == 0.0: continue
			var wx := end.x + out * 6.0
			if fp.house != "":              # 楼上的地板：墙只到楼顶那么高，出了屋就没有
				fp.shapes.append(_segment(fp.wall, Vector2(wx, end.y - 56), Vector2(wx, end.y + 4), false))
				continue
			_segment(fp.wall, Vector2(wx, end.y - _headroom(wx, end.y, wall_h)), Vector2(wx, end.y + 4), false)
	# 梯子两头有没有地面：没有地面的一头（比如梯子顶上就是一扇门）晨就挂在梯子上，不松手掉下去
	for l in ladders:
		for end in ["a", "b"]:
			var p: Vector2 = v(nodes[l[end]])
			var key := "top_floor" if absf(p.y - (l.top as Vector2).y) < absf(p.y - (l.bottom as Vector2).y) else "bottom_floor"
			l[key] = int(degree.get(l[end], 0)) > 0 or l.grounded
	for l in ladders:
		var xs: Array = l.points.map(func(q): return q.x)
		_file(_ladders_at, l, xs.min() - 48.0, xs.max() + 48.0)
	_find_forks()
	_find_steps()
	_find_crossings()
	for d in main.doors_of(id):
		doors.append({"at": str(d.at), "pos": v(nodes[str(d.at)]), "to": str(d.to), "entry": str(d.entry),
			"requires": str(d.get("requires", "")), "oneway": bool(d.get("oneway", false))})
	for g in book.get("gates", []):
		gates.append({"pos": v(nodes[g.at]), "to": v(nodes[g.to]), "dir": int(g.dir), "at": g.at, "goal": g.to, "requires": str(g.get("requires", ""))})
	for a in book.get("actions", []):
		actions.append({"at": str(a.at), "pos": v(nodes[str(a.at)]) + Vector2(float(a.get("dx", 0.0)), 0.0), "flag": str(a.flag), "kind": str(a.get("kind", "")), "other": v(nodes[str(a.other)]) if a.has("other") else Vector2(INF, INF),
			"run": str(a.get("run", "")), "spec": a, "pic": a.get("pic", {}), "pic_at": v(a.pic.at) if a.has("pic") else Vector2.ZERO})
	opens = OPENS.new()
	add_child(opens)
	opens.build(self)

# 大地图有几百个岔口、梯子，每帧只看脚边的：按 x 每 128 像素一格存着
var _forks_at := {}
var _ladders_at := {}
var _by_house := {}                  # 房子 → 屋里的楼板、进了屋就没有的路（closed_in）的编号
var _by_uid := {}                    # 同一条路的原件和副本
var gates: Array[Dictionary] = []    # 两圈之间的路口：{pos, to, dir -1 往里 / 1 往外, at, goal}

## 站在哪个路口，没有返回空
func gate_near(feet: Vector2) -> Dictionary:
	for g in gates:
		if absf(g.pos.y - feet.y) < 6.0 and absf(g.pos.x - feet.x) <= float(g.get("reach", 12.0)): return g
	return {}

## 挪过去 dx（一整圈）以后，脚下这条路是哪一条
func twin_path(idx: int, dx: float) -> int:
	if idx < 0: return -1
	var x: float = floor_paths[idx].points[0].x + dx
	for i in _by_uid.get(floor_paths[idx].uid, []): if absf(floor_paths[i].points[0].x - x) < 1.0: return i
	return -1

func near_fork() -> bool:
	return not _hot.is_empty()

func _file(into: Dictionary, what: Dictionary, x0: float, x1: float) -> void:
	for c in range(floori(x0 / 128.0), floori(x1 / 128.0) + 1): into.get_or_add(c, []).append(what)

func _near(from: Dictionary, x: float) -> Array:
	return from.get(floori(x / 128.0), [])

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
			groups[g].slopes.append(_lean(pts, end_i))
	for g in groups.values():
		if g.paths.size() >= 2:
			g["choice"] = -1
			g["i"] = forks.size()
			forks.append(g)
			_file(_forks_at, g, g.pos.x - 60.0, g.pos.x + 60.0)

## 岔口里堵着的那条先拿掉：不然「选最平的」会选中它，剩下能走的那条反而关了，人就掉下去。打通了再放回来
func _live_forks() -> void:
	for f in forks:
		if not f.has("all"):
			if not f.paths.any(func(i): return floor_paths[i].requires != ""): continue
			f["all"] = [f.paths, f.slopes]
		f.paths = []
		f.slopes = []
		f.choice = -1
		for k in f.all[0].size():
			if not main.allowed(floor_paths[f.all[0][k]].requires): continue
			f.paths.append(f.all[0][k])
			f.slopes.append(f.all[1][k])

# ---- 交叉：一条平台和一条路在半中间打叉（街尾的台阶穿过窑棚的顶），没有共同的节点。
## 脚下是哪条就沿着哪条走，另一条暂时不挡；想换就跳一下，站在上面那条的按 ↓ 也行
var _crossings := {}                       # 路 → [[交叉处的 x, 另一条]]
var _passing := {}                         # 现在让开的那几条

func _find_crossings() -> void:
	for i in floor_paths.size():
		var p: Dictionary = floor_paths[i]
		if p.kind != "platform": continue
		for j in floor_paths.size():
			var q: Dictionary = floor_paths[j]
			if q.kind == "platform" or p.a in [q.a, q.b] or p.b in [q.a, q.b] or p.house != "" or q.house != "": continue
			for m in p.points.size() - 1:
				for n in q.points.size() - 1:
					var x: Variant = Geometry2D.segment_intersects_segment(p.points[m], p.points[m + 1], q.points[n], q.points[n + 1])
					if x == null: continue
					_crossings.get_or_add(i, []).append([x.x, j])
					_crossings.get_or_add(j, []).append([x.x, i])

## 窑坡有两处路是从后面穿过的。只把她和脚下的影子放到对应的画层后面，
## 让前面的瓦脊和棚檐按原图轮廓挡住她；从屋顶走、进窑或走窑下的街都不受影响。
func crossing_z(path: int, x: float) -> int:
	if not _crossings.has(path): return 0
	for c in _crossings[path]:
		if absf(c[0] - x) > 96.0: continue
		match TOWN.real(floor_paths[c[1]].a):
			"sand_yaopo/窑棚顶左": return int(stream.z_of.lower) - 1 - chen_z
			"sand_yaopo/窑背脚": return int(stream.z_of.main) - chen_z
	return 0

## player.gd 每个物理帧叫一次：stood = 脚下那条（在空中是 -1）
func pass_crossings(pos: Vector2, stood: int, thru := -1) -> void:
	var now := {}
	if thru >= 0: now[thru] = true              # 从台阶上往下跳：这道台阶先让开
	for c in _crossings.get(stood, []): if absf(c[0] - pos.x) < 60.0: now[c[1]] = true
	if now == _passing: return
	var changed := _passing.keys() + now.keys()
	_passing = now
	_apply_shapes(changed)

## 交叉处离得很近、在脚下面一点点的另一条（离得远的走平常的「落下去」）。没有返回 -1
func lower_crossing(feet: Vector2, stood: int) -> int:
	for c in _crossings.get(stood, []):
		var dy: float = path_y(c[1], feet.x, -INF) - feet.y
		if absf(c[0] - feet.x) < 60.0 and dy > 0.0 and dy <= 14.0: return c[1]
	return -1

## 从这一头往外走 40 像素，平均每像素往下多少。只看第一小段会看错：桥头和下河沟的坡头几像素一样平
static func _lean(pts: Array, end_i: int) -> float:
	var at: Vector2 = pts[end_i]
	var from := at
	var step := 1 if end_i == 0 else -1
	var i := end_i + step
	while i >= 0 and i < pts.size():
		var to: Vector2 = pts[i]
		var gone := absf(to.x - from.x)
		if gone >= 40.0:
			var was := absf(at.x - from.x)
			return (lerpf(at.y, to.y, (40.0 - was) / (gone - was)) - from.y) / 40.0
		at = to
		i += step
	return (at.y - from.y) / maxf(absf(at.x - from.x), 1.0)

## 人在分岔口、还有一条更低（way = 1）或更高（way = -1）的路可选吗。
## 站着不动（dir = 0）时离节点 12 像素内才算；按着左右时，前面 48 像素内（或刚过 12 像素）有往这边分开的岔口也算。
func fork_other(pos: Vector2, stood: int, dir: int, way: int) -> bool:
	for f in _near(_forks_at, pos.x):
		if absf(f.pos.y - pos.y) > 48.0 or (dir != 0 and f.dir != dir): continue
		var d: float = (f.pos.x - pos.x) * (dir if dir != 0 else 1)
		if d < -12.0 or d > (48.0 if dir != 0 else 12.0): continue
		var at: int = f.paths.find(stood)
		if at < 0:
			# 还没走上岔开的路：只有正往那边走、又是从接着这个节点的路过来的才算
			if dir != 0 and stood >= 0 and f.node in [floor_paths[stood].a, floor_paths[stood].b]: return true
			continue
		var s: Array = f.slopes
		if (s[at] < s.max() if way > 0 else s[at] > s.min()): return true
	return false

## 脚踩在哪条路上：还在原来那条（was）就不变，不然取高度最近的（差 8 像素以内）。
## 碰撞盒是平底的，站在陡坡上盒底比坡面高十来像素，所以原来那条往下放宽到 16
func path_under(pos: Vector2, was: int) -> int:
	var gap := path_y(was, pos.x, INF) - pos.y if was >= 0 else INF
	if gap >= -8.0 and gap <= 16.0: return was
	var best := -1
	var d := 8.0
	for c in column(clampi(roundi(pos.x), 0, _columns.size() - 1)):
		if absf(c.x - pos.y) <= d and not floor_paths[int(c.y)].branch_off:
			d = absf(c.x - pos.y)
			best = int(c.y)
	return best

func is_platform(idx: int) -> bool:
	return idx >= 0 and floor_paths[idx].kind == "platform"

## 脚底下还有没有别的地面（从平台落下去接不接得住）。上下叠着的房间，隔着空的那一间的地不算：还没落到就当掉出去了
func floor_below(feet: Vector2) -> bool:
	var low := INF
	if stream:
		var here := room_at(feet)
		low = minf(here.rect.end.y, here.frame.end.y) + 80.0
		if not fallen(Vector2(feet.x, low + 1.0), feet): low = INF
	return floors_at(feet.x).any(func(y): return y > feet.y + 14.0 and y <= low)

func fork_hint(path_idx: int, from_node: String) -> String:
	for f in forks:
		if f.node != from_node or not path_idx in f.paths: continue
		var s: Array = f.slopes
		var mine: float = s[f.paths.find(path_idx)]
		if mine <= s.min(): return "up"
		if mine >= s.max(): return "down"
	return ""

## 换路只在够得着的时候换（两条路在她脚下相差不到 FORK_REACH 像素），不然脚下这条关了、那条又踩不到，会从中间掉下去。
const FORK_REACH := 8.0
const FORK_HOP := 24.0                     # 自己按 ↑ / ↓ 选的时候：陡台阶离节点 12 像素就差了十几像素，也要换得过去

## player.gd 每个物理帧调用。pos = 脚底（贴着坡面的那个点），stood = 脚下那条路的编号（没有就 -1）。
## 返回要换上去的路的编号（player 把脚接过去），不换返回 -1。
func update_forks(pos: Vector2, stood: int, up: bool, down: bool, pick := {}, falling := false, dir := 0) -> int:
	var hop := -1
	var off := {}
	var hot := {}                          # 这一帧管着的岔口；上一帧管着、现在离开了的放手
	for f in _near(_forks_at, pos.x):
		var p: Vector2 = f.pos
		var mine: bool = pick.get("fork", -1) == f.i          # 边走边按选好的就是这一处：走过头一点、在空中也算
		var gone: float = (pos.x - p.x) * f.dir
		var inside := absf(pos.x - p.x) <= 40.0 and absf(pos.y - p.y) <= 48.0
		if not inside and not (mine and gone > 0.0 and gone <= 100.0): continue
		hot[f.i] = true
		var paths: Array = f.paths
		if paths.is_empty(): continue          # 两条都还堵着
		var slopes: Array = f.slopes
		var near_node := absf(pos.x - p.x) <= 12.0
		var hi: bool = pick.key == "up" if mine else up and (dir == 0 or dir == f.dir)      # 按着左右时只管前面那边的，身后那边的不动
		var lo: bool = pick.key == "down" if mine else down and (dir == 0 or dir == f.dir)
		if mine:
			near_node = near_node or gone > 0.0
		var want := -1
		if near_node and hi: want = paths[slopes.find(slopes.min())]
		elif near_node and lo: want = paths[slopes.find(slopes.max())]
		if want >= 0 and (stood in paths or mine and gone > 0.0 and stood >= 0) and absf(path_y(want, pos.x, pos.y) - pos.y) <= (LATE_HOP if mine else FORK_HOP):
			if want != stood: hop = want
			f.choice = want
		elif want >= 0 and stood < 0 and pos.y <= path_y(want, pos.x, pos.y):
			f.choice = want
		elif want >= 0 and stood >= 0 and not stood in paths:      # 还没走到节点：先把要走的那条备好
			f.choice = want
		elif stood in paths:
			f.choice = stood
		elif f.choice == -1:
			var best := 0
			for i in slopes.size():
				if absf(slopes[i]) < absf(slopes[best]): best = i
			f.choice = paths[best]
		if stood < 0 and falling and not mine:               # 跳起来往下落：台阶在脚底下，就落在台阶上
			for i in paths:
				var y := path_y(i, pos.x, INF)
				if pos.y <= y + 2.0 and y < path_y(f.choice, pos.x, INF) - 16.0: f.choice = i
		if stood < 0 and path_y(f.choice, pos.x, pos.y) < pos.y - FORK_REACH:
			# 人在空中，已经掉到选中的那条下面：换成身子底下的那条，免得穿过去
			for i in paths:
				if path_y(i, pos.x, pos.y) > path_y(f.choice, pos.x, pos.y): f.choice = i
		for i in paths:
			if i != f.choice: off[i] = true
	for i in _hot: if not hot.has(i): forks[i].choice = -1
	_hot = hot
	var changed := []
	for i in _off: if not off.has(i): changed.append(i)
	for i in off: if not _off.has(i): changed.append(i)
	for i in changed: floor_paths[i].branch_off = off.has(i)
	_off = off
	if not changed.is_empty(): _apply_shapes(changed)
	return hop

# ---------------------------------------------------------------- 台阶
## 站着只按 ↑ / ↓ 也能上下台阶：离台阶脚（↑）、台阶口（↓）40 像素以内就自己走过去、一路走到那一头。
## 除了 kind = stairs 的，岔口上往上、往下的那条坡也算。↑ / ↓ 同时碰到几样东西时谁先，见 PROJECT.md「↑ 和 ↓ 谁先」
const STEP_NEAR := 40.0
const LATE := 28.0                         # 边走边按：走过头这么多还接得上
const LATE_HOP := 52.0                     # 走过头时台阶已经比脚高（低）这么多
var _steps_at := {}                        # 每 128 像素一格：{pos 这一头, path, key 按哪个键, dir 往哪边走, stairs}

func _find_steps() -> void:
	for i in floor_paths.size(): if floor_paths[i].kind == "stairs":
		for end_i in [0, -1]: _add_step(i, end_i)
	for f in forks:
		var lo: float = f.slopes.min()
		var hi: float = f.slopes.max()
		for want in [[lo, -1.0], [hi, 1.0]]:
			var i: int = f.paths[f.slopes.find(want[0])]
			if floor_paths[i].kind == "walk" and want[0] * want[1] >= 0.15 and hi - lo >= 0.15:
				_add_step(i, 0 if floor_paths[i].a == f.node else -1, "down" if want[1] > 0 else "up")

func _add_step(i: int, end_i: int, key := "") -> void:
	var pts: Array = floor_paths[i].points
	var at: Vector2 = pts[end_i]
	var to: Vector2 = pts[-1 - end_i]
	if absf(to.x - at.x) < 4.0 or key == "" and absf(to.y - at.y) < 8.0: return
	if key == "": key = "up" if to.y < at.y else "down"
	_file(_steps_at, {"pos": at, "path": i, "key": key, "dir": int(signf(to.x - at.x)), "stairs": floor_paths[i].kind == "stairs"}, at.x - 48.0, at.x + 48.0)

func is_stairs(idx: int) -> bool:
	return idx >= 0 and floor_paths[idx].kind == "stairs"

## 这道台阶按着 key 走到哪一头
func step_end(idx: int, key: String) -> Vector2:
	var a: Vector2 = floor_paths[idx].points[0]
	var b: Vector2 = floor_paths[idx].points[-1]
	return a if (a.y < b.y) == (key == "up") else b

## 站着按 key 会去走哪道台阶：最近的那个头，一样近的听脸朝哪边。not_on = 这一条不算
func step_near(feet: Vector2, idx: int, key: String, face: int, not_on := -1, keep := -1) -> Dictionary:
	var best := {}
	var d := STEP_NEAR + 1.0
	for s in _near(_steps_at, feet.x):
		if s.key != key or s.path == not_on or not is_open(floor_paths[s.path]): continue
		var dx: float = s.pos.x - feet.x
		var far := absf(dx) + (0.0 if s.dir == face else 0.5) - (8.0 if s.path == keep else 0.0)      # 已经往那道走着了，不改主意
		if far >= d or absf(follow(idx, feet, dx) - s.pos.y) > 6.0: continue
		d = far
		best = s
	return best

## 站着按 ↑（dir = -1）/ ↓（1）会走去爬哪架梯子：reach 像素以内、走得过去的最近一架。返回 {ladder, x}
func ladder_near(feet: Vector2, idx: int, dir: int, reach: float) -> Dictionary:
	var best := {}
	var d := reach
	for l in _near(_ladders_at, feet.x):
		var x := ladder_x(l, clampf(feet.y, l.top.y, l.bottom.y))
		if absf(x - feet.x) > d: continue
		if ladder_at(Vector2(x, follow(idx, feet, x - feet.x)), dir) != l: continue
		d = absf(x - feet.x)
		best = {"ladder": l, "x": x}
	return best

## 按着左右又按 key：前面 56 像素、身后 LATE 像素以内的岔口，选定往上（下）的那条。返回 {fork, key, dir, stairs}
func fork_ahead(feet: Vector2, idx: int, dir: int, key: String) -> Dictionary:
	var best := {}
	var d := INF
	for f in _near(_forks_at, feet.x):
		if f.dir != dir: continue
		var ahead: float = (f.pos.x - feet.x) * dir
		if ahead > 56.0 or ahead < -LATE or absf(ahead) >= d: continue
		var want: float = f.slopes.min() if key == "up" else f.slopes.max()
		var i: int = f.paths[f.slopes.find(want)]
		if i == idx or not is_open(floor_paths[i]) or f.slopes.max() - f.slopes.min() < 0.05: continue
		if f.slopes.all(func(q): return absf(q) >= absf(want)): continue          # 不按也是走这条
		if idx >= 0 and not idx in f.paths and absf(follow(idx, feet, f.pos.x - feet.x) - f.pos.y) > 6.0: continue
		if idx < 0 and absf(f.pos.y - feet.y) > 60.0: continue
		d = absf(ahead)
		best = {"fork": f.i, "key": key, "dir": dir, "x": f.pos.x, "stairs": floor_paths[i].kind == "stairs"}
	return best

var _hot := {}
var _off := {}                             # 现在被岔口关着的路

## 全部分岔口恢复原样（自测换位置时用）
func release_forks() -> void:
	var were := _off.keys()
	for i in were: floor_paths[i].branch_off = false
	for i in _hot: forks[i].choice = -1
	_hot = {}
	_off = {}
	_apply_shapes(were)

## 这条路 / 梯子现在有没有
func is_open(p: Dictionary) -> bool:
	return main.allowed(p.requires) and (p.house == "" or town.inside(p.house)) and (p.closed_in == "" or not town.inside(p.closed_in))

func _apply_shapes(which: Variant = null) -> void:
	for i in (floor_paths.size() if which == null else which):
		var fp: Dictionary = floor_paths[i]
		var open := is_open(fp)
		for s in fp.shapes: s.set_deferred("disabled", (not open) or fp.branch_off or _passing.has(i))
		for s in fp.gate_walls: s.set_deferred("disabled", open)

func _build_effects() -> void:
	for fx in book.get("effects", []):
		if str(fx.kind) in FX.KINDS:
			var n := FX.new()
			n.name = "Fx_" + str(fx.kind)
			n.area = self
			n.spec = fx
			# 沙在人前面、前景后面；光在主层后面；其余在主层和人之间
			n.z_index = chen_z + (2 if fx.kind == "sand" else (-10 if fx.kind == "slot_light" else -1))
			add_child(n)
			continue
		if str(fx.kind) != "fan_sprite": continue
		var rotor := Sprite2D.new()
		rotor.texture = load("res://planets/art/areas/%s/%s.png" % [id, fx.sprite])
		rotor.position = v(fx.p)
		rotor.z_index = chen_z - 2
		add_child(rotor)
		rotors.append(rotor)
		var guard := Sprite2D.new()
		guard.centered = false
		guard.texture = load("res://planets/art/areas/%s/%s.png" % [id, fx.guard])
		guard.z_index = chen_z - 1
		add_child(guard)

# ---------------------------------------------------------------- 地面高度、变身要的贴图
var _columns: Array[PackedVector2Array] = []   # 每一列像素有哪几层地面：(y, floor_paths 的编号)。64 列一段，用到了才算
var _segs := {}                                # 第几段 → [[a, b, 编号], …]
var _ready_cols := {}
var _main_image: Image

func _build_columns() -> void:
	_columns.resize(int(size_px.x) + 1)
	for i in floor_paths.size():
		var pts: Array = floor_paths[i].points
		for j in pts.size() - 1:
			var a: Vector2 = pts[j]
			var b: Vector2 = pts[j + 1]
			if a.x > b.x:
				var c := a
				a = b
				b = c
			for c in range(maxi(ceili(a.x), 0) >> 6, (mini(floori(b.x), _columns.size() - 1) >> 6) + 1): _segs.get_or_add(c, []).append([a, b, i])

## 第 i 列（要在 0～宽 以内）
func column(i: int) -> PackedVector2Array:
	var c := i >> 6
	if not _ready_cols.has(c):
		_ready_cols[c] = true
		for s in _segs.get(c, []):
			var a: Vector2 = s[0]
			var b: Vector2 = s[1]
			for x in range(maxi(ceili(a.x), c << 6), mini(mini(floori(b.x), _columns.size() - 1), (c << 6) + 63) + 1):
				_columns[x].append(Vector2(a.y if a.x == b.x else lerpf(a.y, b.y, (x - a.x) / (b.x - a.x)), s[2]))
	return _columns[i]

## x 这一列现在走得上去的每层地面的 y
func floors_at(x: float) -> Array:
	var out := []
	var i := roundi(x)
	if i < 0 or i >= _columns.size(): return out
	for c in column(i):
		if is_open(floor_paths[int(c.y)]): out.append(c.x)
	return out

## x 处离 near 最近的那层地面；上下差超过 gap 就当没有，返回 near
func floor_y(x: float, near: float, gap: float) -> float:
	var best := near
	var d := gap
	for y in floors_at(x):
		if absf(y - near) <= d:
			d = absf(y - near)
			best = y
	return best

## 第 idx 条路在 x 处的高度（路自己折回来、有好几层时取离 near 最近的）；不在这条路上返回 near
func path_y(idx: int, x: float, near: float) -> float:
	var best := INF
	var i := roundi(x)
	if idx >= 0 and i >= 0 and i < _columns.size():
		for c in column(i):
			if int(c.y) == idx and (best == INF or absf(c.x - near) < absf(best - near)): best = c.x
	return near if best == INF else best

## 脚心正下方的地：脚下那条路（idx）在这一列没有了（刚好站在两条路的接头上，碰撞盒的角还搭着上一条）就看和它接着的那条
func foot_y(idx: int, pos: Vector2) -> float:
	var on := path_y(idx, pos.x, INF)
	if on != INF: return on
	var i := roundi(pos.x)
	if idx < 0 or i < 0 or i >= _columns.size(): return pos.y
	var me: Dictionary = floor_paths[idx]
	var best := INF
	for c in column(i):
		var q: Dictionary = floor_paths[int(c.y)]
		if (q.a in [me.a, me.b] or q.b in [me.a, me.b]) and is_open(q) and c.x >= pos.y - 2.0 and c.x <= pos.y + 12.0: best = minf(best, c.x)
	return pos.y if best == INF else best

## 按着左右、正踩在分岔口最低的那条上、离节点 48 像素以内：这时候按 ↓ 是「走下面那条」，不是落下去
func on_low_fork(pos: Vector2, idx: int, dir: int) -> bool:
	for f in _near(_forks_at, pos.x):
		var at: int = f.paths.find(idx)
		if at >= 0 and f.slopes[at] >= f.slopes.max() and dir == f.dir and absf(f.pos.x - pos.x) <= 48.0 and absf(f.pos.y - pos.y) <= 48.0: return true
	return false

## 从 from 沿着脚下那条路（idx）往旁边走 dx 像素，地面在哪。走出这条路就接着跟最近的那层，没路了保持最后的高度
func follow(idx: int, from: Vector2, dx: float) -> float:
	var y := from.y
	var n := ceili(absf(dx) / 2.0)
	for k in range(1, n + 1):
		var x := from.x + dx * k / n
		var on := path_y(idx, x, INF)
		y = on if absf(on - y) <= 6.0 else floor_y(x, y, 6.0)
	return y

## 地面高度函数 f(x) -> y。区域有好几层路，所以从 from（脚底）站的那层开始往两边一列一列跟着走，
## 走到头就保持最后的高度。half = 往两边算多远（octo_mimic 最多看 208 像素）。
func ground_fn(from: Vector2, half := 260) -> Callable:
	var x0 := roundi(from.x) - half
	var ys := PackedFloat32Array()
	ys.resize(half * 2 + 1)
	ys[half] = floor_y(from.x, from.y, 24.0)
	for dir in [-1, 1]:
		for i in range(1, half + 1):
			ys[half + dir * i] = floor_y(x0 + half + dir * i, ys[half + dir * (i - 1)], 6.0)
	return func(x: float) -> float: return ys[clampi(roundi(x) - x0, 0, half * 2)]

## 人站的那条线：和 ground_fn 一样往两边跟，但走到哪算到哪（人多的时候不能每个都先算几百列）
class GroundLine:
	var area: Node2D
	var x0: int
	var right := PackedFloat32Array()
	var left := PackedFloat32Array()
	func at(x: float) -> float:
		var d := roundi(x) - x0
		if d >= 0:
			while right.size() <= d: right.append(area.floor_y(x0 + right.size(), right[-1], 6.0))
			return right[d]
		while left.size() <= -d: left.append(area.floor_y(x0 - left.size(), left[-1], 6.0))
		return left[-d]

func ground_line(from: Vector2) -> Callable:
	var g := GroundLine.new()
	g.area = self
	g.x0 = roundi(from.x)
	var y := floor_y(from.x, from.y, 24.0)
	g.right.append(y)
	g.left.append(y)
	return func(x: float) -> float: return g.at(x)

func main_sprite() -> Sprite2D:
	return get_node("main") as Sprite2D

## 主层整张贴图（RGBA8，没压缩），第一次要的时候才取
func main_image() -> Image:
	if _main_image == null:
		_main_image = main_sprite().texture.get_image()
		if _main_image.is_compressed(): _main_image.decompress()
		_main_image.convert(Image.FORMAT_RGBA8)
	return _main_image

## 名字和 octo.gd 的 src / src_off / src_repeat、chen.ground_fn 对着
func mimic_source(from: Vector2) -> Dictionary:
	var pots: Node2D = get_node_or_null("排队的罐子")                # 会往前挪的罐子不在 town 的小物件里，先问它
	var pot: Dictionary = pots.mimic_here(from) if pots else {}
	if not pot.is_empty(): return pot.merged({"ground_fn": ground_fn(from)})
	if town: return town.mimic_source(from, ground_fn(from))
	return {"src": main_image(), "src_off": main_sprite().position, "src_repeat": false, "ground_fn": ground_fn(from)}

func _process(dt: float) -> void:
	var spinning: bool = not main.flag("fanoff")
	for r in rotors:
		if spinning: r.rotation += dt * 6.0

## flag 变了以后调用：带 requires 的路开 / 关。
## 只是进出了一栋屋子就写 house，只动那栋的楼板
func refresh_gates(house := "") -> void:
	if house == "": _live_forks()
	_apply_shapes(null if house == "" else _by_house.get(house, []))

## 晨脚下 pos 附近能爬的梯子。dir = -1 往上爬，+1 往下爬。
func ladder_at(pos: Vector2, dir: int) -> Dictionary:
	var shut: bool = town != null and town.indoors(pos)          # 人在屋里：靠在墙外头的梯子抓不到
	for l in _near(_ladders_at, pos.x):
		if not main.allowed(l.requires if l.kind == "ladder" else ("lift" if l.requires.is_empty() else l.requires)):
			continue
		if l.house == "" and shut: continue
		if l.house != "" and not town.inside(l.house) and pos.y < float(town.houses[l.house].spec.rooms[0][3]) + 8.0: continue
		var top: Vector2 = l.top
		var bottom: Vector2 = l.bottom
		if absf(ladder_x(l, clampf(pos.y, top.y, bottom.y)) - pos.x) > 7.0: continue
		if dir < 0 and pos.y > top.y + 8.0 and pos.y <= bottom.y + 3.0: return l
		if dir > 0 and pos.y >= top.y - 3.0 and pos.y < bottom.y - 8.0: return l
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
	var best := {}
	var gap := 17.0
	for a in actions:
		if a.kind != "" and main.flag(a.flag) or a.get("used", false): continue          # 已经打通了；抽掉了的木头
		var spots := [a.pos, a.other]
		# 台阶顶也够得到绳子。绳结的动画仍在右边，走到左边坯垛前仍能搬坯。
		if a.flag == "goods_stairs" and a.get("reel"): spots.append(v(nodes[a.at]))
		# 从屋顶下来先遇到葱爷，门在他左手边。原来得错过他、穿过门口再回头叫。
		if a.has("speaker"): spots.append(a.speaker + Vector2(27, 0))
		for p: Vector2 in spots:
			if absf(p.x - pos.x) >= gap or absf(p.y - pos.y) > 24.0: continue            # 几处挨着的（三根断木头），挑最近的
			gap = absf(p.x - pos.x)
			best = a
	return best
