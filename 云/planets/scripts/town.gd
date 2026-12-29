extends Node2D
## 能自由进出的房子和它们周围的小物件。只有大地图（data/maps/）有，图由 stream.gd 走近了送来。
## 房子、小物件的名单全程都在，节点只有附近的块才有。
##
## 一栋房子在 art/areas/<区域>/houses/<id>/，一张图一层，同一块画布，左上角都放在 houses[].at：
##   屋身.png   一直看得见的：侧边、屋顶、烟囱           室内.png   前墙后面的样子
##   前墙.png   进屋就淡掉的（开着的门洞要画成透明）     前景.png   最前面的，也跟着前墙淡（可以没有）
##   houses 写 inner = true 的（凉沟那四间）：屋外那面画在崖上了，室内、前墙、屋里的东西平时都不露，进了屋才淡进来；前墙是屋里的一圈框，不淡掉。
## 小物件在 art/areas/<区域>/props/<图名>.png，一件一张，脚底是图的最下面一行；<图名>_影.png 是它的影子（可以没有）。
##   <图名>_光.png 是照着光的样子（只有新样子有，轮廓一样）：东西在原位才盖上去；变成它的时候用平常那张，不会把一截光带到街上。
##   章鱼怪变身只从这一层认东西，不会连墙一起抠；没有东西就拿脚下的地面 / 屋顶做一个鼓包。
##
## 从后往前：main 层 → 屋身 → 室内 → 屋里的小物件 → 屋里的人 → 前墙 → 屋外的小物件 → 屋外的人 → 玩家 → 前景。
##
## 进屋：街就从每扇门口过，所以站在门口按 ↑（或 E）才算进去；走出房间范围（rooms，[左, 顶, 右, 地面]）或在门口按 ↓ 就算出来。
## 从地窖顺着梯子爬上来，也算进了屋。哪栋想改成「走进范围就算」，把 walk.json 里它的 enter 去掉就行。
## 有两扇门的（通铺、凉了的窑）写 doors: [[x, 地面 y], …]，两头都能进出；窑里的地是斜的，所以每扇门自己写高度。
## 楼上的地板、屋里的梯子只有进了屋才有，见 area.gd 的 house。

const FADE := 0.4                    # 前墙淡掉 / 恢复要几秒（没有门图的时候；有门图的看 door.gd）
const DOOR := preload("res://planets/scripts/door.gd")
const Z := {"body": 1, "inside": 2, "in_prop": 3, "in_folk": 4, "wall": 5, "out_prop": 6, "out_folk": 8, "player": 9, "front": 10}
const REACH := 56.0                  # 多远以内的小物件能变（离它的边），和 octo_mimic 一样
const LEVEL := 8.0                   # 小物件的脚底和她站的那层最多差几像素

var area: Node2D
var mimic_model: Callable               # 场景可指定她刚看过的小物件。没有加载时照常就近找。
var houses := {}                     # 名字 → {spec, open 0～1, inside 现在算不算在里面, walls:[跟着前墙淡的节点], body / room / front 图没到就是 null, nodes}
var props: Array[Dictionary] = []    # {spec, k 现在在哪块, node, shadow, img, gone}
var _index := {}                     # 小物件名字 → 编号
var _same := {}                      # 房子、小物件的真名 → [真名, 副本的名字…]。副本只有能绕圈的地图才有，永远和真的一起变
var _houses_in := {}                 # 块 → [房子名]
var _props_in := {}                  # 块 → [小物件编号]
var _live := {}                      # 正开着的块
var _here: Array[String] = []        # 正开着的那几块里的房子。这两个每帧都要用，只在块开、放的时候重拼（_list）
var _homes: Array[Dictionary] = []   # 同上，一栋一项：{id 真名, all [真的和副本], boxes 每一间的范围，往外多 1 像素}
var _z0 := 0
var door: Node2D = null              # 新画面的门：墙从门洞让开，她挤进挤出（door.gd）。没有就是 null
var _images := {}                    # 路径 → Image，图放掉时一起忘

func build(a: Node2D, z0: int) -> void:
	area = a
	name = "Town"
	_z0 = z0
	for spec in area.book.houses:
		var doors := []                    # 门口的点。只写了 enter 的就一扇门，在屋里地面的高度
		for d in spec.get("doors", [[spec.enter, spec.rooms[0][3]]] if spec.has("enter") else []): doors.append(area.v(d))
		_same.get_or_add(real(str(spec.id)), []).append(str(spec.id))
		houses[str(spec.id)] = {"spec": spec, "doors": doors, "open": 0.0, "hush": 0.0, "dim": 0.0, "shown": 0.0, "inside": false, "walls": [], "inner": [], "body": null, "mended": null, "room": null, "leak": null, "front": null, "awning": null, "nodes": [], "i": houses.size()}
		_houses_in.get_or_add(int(spec.block), []).append(str(spec.id))
	for spec in area.book.props:
		var ring: Dictionary = area.book.rings[area.book.blocks[int(spec.block)].ring]
		_add_prop(spec, "", 0.0)
		if ring.wrap:                       # 能绕圈的：接缝两头外面各有一份副本，落在副本那几块里的才会真的画出来
			_add_prop(spec.duplicate(), "@e", ring.w)
			_add_prop(spec.duplicate(), "@w", -ring.w)
	if DOOR.ready_in(area.main):
		door = DOOR.new()
		add_child(door)
		door.build(self)

func _add_prop(spec: Dictionary, tag: String, dx: float) -> void:
	var m: Dictionary = area.main.memory.props.get(real(str(spec.id)), {})
	if tag != "":
		spec.at = [spec.at[0] + dx, spec.at[1]]
		for key in ["id", "house", "fades", "lit"]: if spec.has(key): spec[key] = str(spec[key]).replace("/", tag + "/")
	var born: Vector2 = area.v(spec.at)
	if m.has("at"): _set_down(spec, m.at, area.book.home_at + Vector2(dx, 0), tag)
	var p := {"spec": spec, "k": _block_for(spec, tag), "node": null, "shadow": null, "lit": null, "born": born, "img": null, "gone": bool(m.get("gone", false)), "off": not _now(spec)}
	_index[str(spec.id)] = props.size()
	_same.get_or_add(real(str(spec.id)), []).append(str(spec.id))
	if not p.gone and not p.off and p.k >= 0: _props_in.get_or_add(p.k, []).append(props.size())
	props.append(p)

## 写了 when 的小物件只在那几段有（摊子开着一张图、收了一张图）。main.set_part() 换一段时叫 set_part()，换掉的图拿走，新的去读
func _now(spec: Dictionary) -> bool:
	if spec.has("stock") and area.main.eco and int(area.main.eco.has(spec.stock[0]).stock.get(spec.stock[1], 0)) < int(spec.stock[2]): return false      # 摊上少了一件，那一格就空着
	return not spec.has("when") or (area.main.part if area.shifts == null else area.shifts.part_of(str(spec.id))) in spec.when

## 天自己往下走的时候（day.gd），还看得见的先不换。返回还有没有没换的
func set_part() -> bool:
	var left := false
	for i in props.size():
		var p: Dictionary = props[i]
		if not (p.spec.has("when") or p.spec.has("stock")) or p.off != _now(p.spec): continue
		if p.spec.has("when") and not p.spec.has("stock") and area.main.day.sees(Rect2(area.v(p.spec.at) - Vector2(60, 60), Vector2(120, 120))):
			left = true
			continue
		if not p.off and not p.gone: _lift(i)
		p.off = not p.off
		if p.off or p.gone or p.k < 0: continue
		_props_in.get_or_add(p.k, []).append(i)
		area.stream.want_prop(i, p.k)
	return left

## 只换这一件，看得见也换（stall_shift.gd：摊主当面收的）。on = 摆出来
func turn(id: String, on: bool) -> void:
	for c in _same.get(real(id), []):
		var i: int = _index[c]
		var p: Dictionary = props[i]
		if p.off != on: continue
		if not on and not p.gone: _lift(i)
		p.off = not on
		if p.off or p.gone or p.k < 0: continue
		_props_in.get_or_add(p.k, []).append(i)
		area.stream.want_prop(i, p.k)

## 东西落在哪一块。副本只认副本那几块：别的地方没有它（圈尾的东西往右再摆一份，会摆到很远的另一圈头上）
func _block_for(spec: Dictionary, tag: String) -> int:
	var k: int = area.stream.block_at(_mid(spec.at))
	if tag == "" or k < 0: return k
	return k if str(area.book.blocks[k].id).ends_with(tag) and area.book.blocks[k].ring == area.book.blocks[int(spec.block)].ring else -1

## 副本的名字（块名后面带 @e / @w）→ 真名。记忆、变身的结果都只认真名
static func real(id: String) -> String:
	return id.replace("@e/", "/").replace("@w/", "/")

static func _mid(at: Array) -> Vector2:
	return Vector2(at[0] + 4.0, at[1] + 4.0)

func houses_in(k: int) -> Array:
	return _houses_in.get(k, [])

func props_in(k: int) -> Array:
	return _props_in.get(k, [])

## order：同一层里谁压着谁。图是后台读的，先到后到不一定，所以按固定的号插进去，不按到的先后
func _sprite(tex: Texture2D, path: String, at: Vector2, z: int, order: int) -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = tex
	s.centered = false
	s.position = at
	s.z_index = z
	s.set_meta("path", path)
	s.set_meta("order", order)
	add_child(s)
	var i := get_child_count() - 1
	while i > 0 and int(get_child(i - 1).get_meta("order")) > order: i -= 1
	move_child(s, i)
	return s

## 图名 → [哪一层, 存在 houses 的哪一项]。漏光 = 屋顶破洞照进来的光，盖在室内上；补瓦 = 洞补好以后的样子，盖在屋身上。两张只显示一张，见 patch()
const PARTS := {"屋身": ["body", "body"], "补瓦": ["body", "mended"], "室内": ["inside", "room"], "漏光": ["inside", "leak"], "前墙": ["wall", "front"], "前景": ["front", "awning"]}

func put_house(id: String, part: String, tex: Texture2D, path: String) -> void:
	var h: Dictionary = houses[id]
	var s := _sprite(tex, path, area.v(h.spec.at), _z0 + int(Z[PARTS[part][0]]), int(h.i) * 10 + PARTS.keys().find(part))
	h[PARTS[part][1]] = s
	h.nodes.append(s)
	_show_patch(h)
	if h.spec.get("inner", false):
		if part == "前墙": s.z_index = _z0 + int(Z.front)      # 那圈框挡在她前面
		show_with(id, s)
	elif part in ["前墙", "前景"]: fade_with(id, s)
	if part == "前墙" and h.has("way") and not h.spec.get("inner", false): door._cut(h)

	# 龙窑的斜坡画在 lower 上，到后门被前墙和两座烟囱截断。接回一排压顶瓦，
	# 跟前墙一起淡出，走进屋时不横穿室内。坐标相对屋身，和原坡同一斜率。
	if area.main.newlook and part == "前墙" and real(id) == "sand_yaopo/yao":
		var lip := Node2D.new()
		lip.name = "窑坡压顶瓦"
		s.add_child(lip)
		lip.draw.connect(_kiln_lip.bind(lip))

static func _kiln_lip(lip: Node2D) -> void:
	for x in range(598, 710):
		var y := roundi(20.0 + (x - 560) * 46.9 / 150.0)
		var h := mini(8, 69 - y)
		var seam := (x - 598) % 13 == 7
		var lit := x < 634 or x > 655
		lip.draw_rect(Rect2(x, y, 1, h), Color("522516") if not seam else Color("411d11"))
		lip.draw_rect(Rect2(x, y, 1, mini(4, h)), Color("935236") if not seam else Color("64321c"))
		lip.draw_rect(Rect2(x, y, 1, 2), Color("bc8260") if lit else Color("995a39"))
		if not seam: lip.draw_rect(Rect2(x, y, 1, 1), Color("ffebc1") if lit else Color("d29b6e"))

## 屋顶的洞补上 / 又破了。记在 main.memory 里。现在还没有人调用（玩法没做），图先接好
func patch(id: String, on: bool) -> void:
	area.main.memory.patched[real(id)] = on
	for c in _same[real(id)]: _show_patch(houses[c])

func _show_patch(h: Dictionary) -> void:
	var on: bool = area.main.memory.patched.get(real(str(h.spec.id)), false)
	if h.mended: h.mended.visible = on
	if h.leak: h.leak.visible = not on
	for p in props: if p.lit: _show_lit(p)

## 照着光的那张：离了原位就没有光；光是从屋顶破洞漏下来的（spec.lit = 哪栋），补上以后也没有
func _show_lit(p: Dictionary) -> void:
	var from := str(p.spec.get("lit", ""))
	p.lit.visible = area.v(p.spec.at) == p.born and not (from != "" and area.main.memory.patched.get(real(from), false))

func put_prop(i: int, part: String, tex: Texture2D, path: String) -> void:
	var p: Dictionary = props[i]
	var z := int(Z.in_prop if str(p.spec.get("house", "")) != "" else Z.out_prop)
	var bury: bool = part != "shadow" and p.spec.has("cut") and area.v(p.spec.at) == p.born      # 挪过地方的不裁
	var s := _sprite(_buried(tex, p.spec.cut) if bury else tex, path, area.v(p.spec.at), _z0 + z, 100000 + i * 2 + int(part != "shadow"))
	if bury: s.set_meta("whole", tex)      # 变成它要用整张的
	p[part] = s
	if p.lit:                            # 两张同一个号，先到后到不一定：照着光的盖在平常那张上面
		if p.node and p.lit.get_index() < p.node.get_index(): move_child(p.lit, p.node.get_index())
		_show_lit(p)
	if str(p.spec.get("fades", "")) != "": fade_with(str(p.spec.fades), s)
	var home := str(p.spec.get("house", ""))
	if home != "" and houses[home].spec.get("inner", false): show_with(home, s)

## 斜路上的东西：每一列从 cut 那一行往下埋在土里，不画（worldmap.gd 的 _sunk）
static func _buried(tex: Texture2D, cut: Array) -> Texture2D:
	var im := tex.get_image()
	if im.is_compressed(): im.decompress()
	im.convert(Image.FORMAT_RGBA8)
	for x in mini(im.get_width(), cut.size()):
		var y := int(cut[x])
		if y < im.get_height(): im.fill_rect(Rect2i(x, y, 1, im.get_height() - y), Color.TRANSPARENT)
	return ImageTexture.create_from_image(im)

func open_block(k: int) -> void:
	_live[k] = true
	_list()

func drop_block(k: int) -> void:
	_live.erase(k)
	_list()
	for id in houses_in(k):
		var h: Dictionary = houses[id]
		for s in h.nodes: _free(s)
		h.nodes = []
		for part in PARTS.values(): h[part[1]] = null
		h.open = 0.0
		if door: door.reset(h)
		h.hush = 0.0
		h.dim = 0.0
		_set_inside(h, false)
	for i in props_in(k): _free_prop(props[i])

func _free(s: Sprite2D) -> void:
	area.stream.release(s.get_meta("path"))
	s.queue_free()

func _free_prop(p: Dictionary) -> void:
	for key in ["node", "shadow", "lit"]:
		if p[key]: _free(p[key])
		p[key] = null
	p.img = null

func forget_image(path: String) -> void:
	_images.erase(path)

# ---------------------------------------------------------------- 小物件被拿走、挪动。记在 main.memory，块放掉再回来、换区域都还记得
func has_prop(id: String) -> bool:
	return _index.has(id) and not props[_index[id]].gone and not props[_index[id]].off

func take(id: String) -> void:
	if not has_prop(id): return
	for c in _same[real(id)]:
		_lift(_index[c])
		props[_index[c]].gone = true
	area.main.memory.props[real(id)] = {"gone": true}

## 放到 at（左上角，整颗星球的坐标）。被拿走的也能这样放回来；放下的都算在屋外、不跟着哪面墙淡，除非说了 house
func put(id: String, at: Vector2, house := "") -> void:
	var ring: Dictionary = area.ring_at(at.x)
	if ring.wrap: at.x = ring.x0 + fposmod(at.x - ring.x0, ring.w)          # 放在副本那边的，换算回真的那一圈
	var home: Vector2 = area.book.home_at          # 记的是离 home 那块多远：以后往左边加块，记过的东西不会跟着错位
	var to := {"x": at.x - home.x, "y": at.y - home.y, "house": real(house)}
	area.main.memory.props[real(id)] = {"at": to}
	for c in _same[real(id)]:
		var i: int = _index[c]
		var p: Dictionary = props[i]
		var tag := "@e" if c.contains("@e/") else "@w" if c.contains("@w/") else ""
		if not p.gone: _lift(i)
		p.gone = false
		_set_down(p.spec, to, home + Vector2(ring.w if tag == "@e" else -ring.w if tag == "@w" else 0.0, 0), tag)
		p.k = _block_for(p.spec, tag)
		if p.k < 0: continue
		_props_in.get_or_add(p.k, []).append(i)
		area.stream.want_prop(i, p.k)

## 被碰得挪了几像素、滚远了（touch.gd 叫）：只改它在哪、算哪一块的，图不放掉重读，画面不闪。记忆由 touch.gd 自己记
func shove(id: String, at: Vector2) -> void:
	var by: Vector2 = at - area.v(props[_index[id]].spec.at)
	for c in _same[real(id)]:
		var i: int = _index[c]
		var p: Dictionary = props[i]
		if p.gone: continue
		p.spec.at = [p.spec.at[0] + by.x, p.spec.at[1] + by.y]
		if p.lit: _show_lit(p)
		for s in [p.node, p.lit]:            # 从斜坡上碰走了：埋着的那截露出来
			if s and s.has_meta("whole"): s.texture = s.get_meta("whole")
		var k := _block_for(p.spec, "@e" if c.contains("@e/") else "@w" if c.contains("@w/") else "")
		if k < 0 or k == p.k or not area.stream.is_on(k): continue          # 那一块还没开：先算在原来那块，图跟着原来那块放
		_props_in[p.k].erase(i)
		_props_in.get_or_add(k, []).append(i)
		p.k = k

func _lift(i: int) -> void:
	if props[i].k >= 0: _props_in[props[i].k].erase(i)
	area.stream.cancel_prop(i)
	_free_prop(props[i])

static func _set_down(spec: Dictionary, to: Dictionary, home: Vector2, tag := "") -> void:
	spec.at = [to.x + home.x, to.y + home.y]
	spec.erase("fades")
	spec.erase("house")
	if to.house != "": spec["house"] = str(to.house).replace("/", tag + "/")

# ---------------------------------------------------------------- 进屋
## 脚在不在这栋房子的哪一间里
func in_rooms(h: Dictionary, feet: Vector2) -> bool:
	return h.spec.rooms.any(func(r): return feet.x >= r[0] and feet.x <= r[2] and feet.y > r[1] and feet.y <= r[3] + 4.0)

## 现在算在屋里、脚也真的在那一间里
func indoors(feet: Vector2) -> bool:
	return _here.any(func(id): return houses[id].inside and in_rooms(houses[id], feet))

## 从这一间往哪边出去：-1 左，1 右（离门近的那边）
func nearest_exit(h: Dictionary, r: Array) -> int:
	var door := float(h.spec.get("enter", h.spec.get("door", r[0])))
	return -1 if door - r[0] <= r[2] - door else 1

func _list() -> void:
	_here.clear()
	_homes.clear()
	var done := {}
	for k in _live:
		for id in houses_in(k):
			_here.append(id)
			if done.has(real(id)): continue
			done[real(id)] = true
			var all := _all(id)
			var boxes: Array[Rect2] = []
			for h in all:
				for r in h.spec.rooms: boxes.append(Rect2(r[0], r[1], r[2] - r[0], r[3] + 4.0 - r[1]).grow(1.0))
			_homes.append({"id": real(id), "all": all, "boxes": boxes})

func inside(id: String) -> bool:
	return houses.has(id) and houses[id].inside

func _at_door(h: Dictionary, feet: Vector2) -> bool:
	for d in h.doors: if absf(feet.x - d.x) <= 12.0 and absf(feet.y - d.y) < 6.0: return true
	return false

## 站在哪栋「要按 ↑ 才进」的房子门口，还没进去。没有返回空
func door_at(feet: Vector2) -> String:
	for id in _here: if not houses[id].inside and _at_door(houses[id], feet): return id
	return ""

func _set_inside(h: Dictionary, on: bool) -> void:
	if h.inside == on: return
	h.inside = on
	area.refresh_gates(str(h.spec.id))

func _all(id: String) -> Array:
	return _same[real(id)].map(func(c): return houses[c])

func enter(id: String) -> void:
	if door: door.begin(id, 1)
	for h in _all(id): _set_inside(h, true)

## 在屋里、正站在门口：能出去。没有返回空
func way_out(feet: Vector2) -> String:
	for id in _here: if houses[id].inside and _at_door(houses[id], feet): return id
	return ""

func leave(id: String) -> void:
	if door: door.begin(id, -1)
	for h in _all(id): _set_inside(h, false)

func tick(dt: float, player: Node2D) -> void:
	var feet: Vector2 = player.feet()
	if door: door.hear(player)
	for home in _homes:
		var all: Array = home.all           # 真的和副本一起开、一起关：绕回来那一下就什么都不用搬
		var close := false
		for b in home.boxes: if b.has_point(feet): close = true
		if not close and not all.any(func(h): return h.inside or h.open != 0.0 or h.has("way") and not door.still(h)): continue      # 不在跟前、门也关着：没事可做
		var there := close and all.any(func(h): return in_rooms(h, feet))
		var climbed: bool = player.state == "climb" and real(player.ladder.get("house", "")) == home.id
		for h in all:
			_set_inside(h, there and (h.inside or climbed or h.doors.is_empty()))
			if h.has("way"):
				door.step(h, dt)
				continue
			var was: float = h.open
			h.open = move_toward(was, 1.0 if h.inside else 0.0, dt / FADE)
			if h.open == was: continue
			h.hush = h.open
			h.dim = h.open
			var a := 1.0 - smoothstep(0.0, 1.0, h.open)
			for w in h.walls: _fade(w, a)
			for w in h.inner: _fade(w, 1.0 - a)

## 这会儿门开着（正开、正关也算）的房子，开得多的在前。能绕圈的地图真的和副本一起开，只留离 mid 近的那一份
func opened(mid: Vector2) -> Array[Dictionary]:
	var best := {}
	for id in _here:
		var h: Dictionary = houses[id]
		if h.dim <= 0.0: continue
		var name_ := real(id)
		if not best.has(name_) or absf(span(h).get_center().x - mid.x) < absf(span(best[name_]).get_center().x - mid.x): best[name_] = h
	var out: Array[Dictionary] = []
	for name_ in best: out.append(best[name_])
	out.sort_custom(func(p: Dictionary, q: Dictionary) -> bool: return p.dim > q.dim)
	return out

## 这栋房子里面从哪到哪，几间合起来
func span(h: Dictionary) -> Rect2:
	var out := Rect2()
	for r in h.spec.rooms:
		var q := Rect2(r[0], r[1], r[2] - r[0], r[3] - r[1])
		out = q if out.size == Vector2.ZERO else out.merge(q)
	return out

## 进了屋，镜头往屋子正中收：left 是没收的时候镜头左边在哪，返回该挪多少。跟前墙同一个节奏；屋子比一屏还宽的不收。森林树屋也是 0.55
const LEAN := 0.55
func lean(left: float, wide: float) -> float:
	var out := 0.0
	for h in opened(Vector2(left + wide * 0.5, 0.0)):
		var r := span(h)
		if r.size.x < wide: out += (r.get_center().x - wide * 0.5 - left) * LEAN * smoothstep(0.0, 1.0, h.dim)
	return out

static func _fade(w: CanvasItem, a: float) -> void:
	w.modulate.a = a
	w.visible = a > 0.0

## 街上的人挡在这间屋前面：跟着前墙一起淡
func fade_with(id: String, who: CanvasItem) -> void:
	var h: Dictionary = houses[id]
	h.walls.append(who)
	who.tree_exiting.connect(func(): h.walls.erase(who))
	_fade(who, 1.0 - smoothstep(0.0, 1.0, h.hush))

## 反过来：进了屋才露出来的（houses 的 inner）
func show_with(id: String, who: CanvasItem) -> void:
	var h: Dictionary = houses[id]
	h.inner.append(who)
	who.tree_exiting.connect(func(): h.inner.erase(who))
	_fade(who, smoothstep(0.0, 1.0, h.open))

# ---------------------------------------------------------------- 变身
## 这件东西现在看得见吗：屋里的要前墙淡掉一半以上，跟着前墙淡的反过来
func shown(p: Dictionary) -> bool:
	var home := str(p.spec.get("house", ""))
	var fades := str(p.spec.get("fades", ""))
	return (home == "" or houses[home].open > 0.5) and (fades == "" or houses[fades].hush < 0.5)

func _image(p: Dictionary) -> Image:
	if p.img == null:
		p.img = _rgba(p.node)
		p.img = p.img.get_region(p.img.get_used_rect())
	return p.img

func _rgba(s: Sprite2D, path := "") -> Image:
	if path == "": path = s.get_meta("path")
	if not _images.has(path):
		var im: Image = s.get_meta("whole", s.texture).get_image()
		if im.is_compressed(): im.decompress()
		im.convert(Image.FORMAT_RGBA8)
		_images[path] = im
	return _images[path]

## 离脚底最近、和她在同一层、看得见、能变的那件小物件；没有返回空
func nearest(feet: Vector2, ground: Callable) -> Dictionary:
	var best := {}
	var far := INF
	var near := []
	for k in _live: near.append_array(props_in(k))
	for i in near:
		var p: Dictionary = props[i]
		if p.node == null or not p.spec.get("mimic", true) or not shown(p): continue
		var x0: float = p.spec.at[0]
		var w: float = p.node.texture.get_width()
		var mid := x0 + w / 2.0
		var d := maxf(0.0, maxf(x0 - feet.x, feet.x - x0 - w))
		if d > REACH or absf(float(p.spec.at[1]) + p.node.texture.get_height() - float(ground.call(mid))) > LEVEL: continue
		d += absf(mid - feet.x) * 0.05          # 一样近就挑中心近的
		if d < far:
			far = d
			best = p
	return best

## 小物件写了 turns_to 的：她变出来不照抄它，用专门画的三张（平时、触手尖勾一下、有人看着缩回去）。缺一张就当没有
func _own_look(kit: String) -> Array:
	if kit == "": return []
	var out := []
	for i in 3:
		var path := "res://planets/art/newlook/%s_%d.png" % [kit, i]
		if not ResourceLoader.exists(path): return []
		if not _images.has(path):
			var im: Image = (load(path) as Texture2D).get_image()
			if im.is_compressed(): im.decompress()
			im.convert(Image.FORMAT_RGBA8)
			_images[path] = im
		out.append(_images[path])
	return out

## 给 look_octo 的：有小物件就给那一张小图；没有就给脚下这一小块地面的样子（地形和屋顶叠好），做鼓包用
func mimic_source(feet: Vector2, ground: Callable) -> Dictionary:
	var p := {}
	if mimic_model.is_valid():
		var id: String = mimic_model.call(feet)
		if has_prop(id):
			var model: Dictionary = props[_index[id]]
			if model.node != null and shown(model) and model.spec.get("mimic",true): p = model
	if p.is_empty(): p = nearest(feet, ground)
	if not p.is_empty():
		var im := _image(p)
		var out_ := {"prop": im, "prop_id": real(str(p.spec.id)), "prop_x": float(p.spec.at[0]) + im.get_width() / 2.0, "ground_fn": ground}
		var own := _own_look(str(p.spec.get("turns_to", "")))
		if not own.is_empty():
			out_.prop = own[0]
			out_["own"] = own
		return out_
	# 葡萄桥的板条是活动层，底图在这里是空的。没有身边物件时学桥头那只葡萄筐。
	var path: int = area.main.player.on_path
	if area.main.newlook and path >= 0:
		var way: Dictionary = area.floor_paths[path]
		if "sand_lg_kou/葡萄桥" in [way.a, way.b]:
			var basket: Texture2D = load("res://planets/art/newlook/areas/sand_lg_kou/props/葡萄筐.png")
			return {"prop": basket.get_image(), "prop_id": "sand_lg_kou/葡萄筐", "prop_x": feet.x, "ground_fn": ground}
	# 站在屋檐上：瓦在脚的上面，脚下是白墙。取上面 16 像素的瓦来用
	var up := 0.0
	if area.is_platform(area.main.player.on_path) and absf(ground.call(feet.x + 8) - ground.call(feet.x - 8)) < 2.0:      # 斜的屋顶脚下就是瓦
		for id in _here:
			var b: Sprite2D = houses[id].body
			if b == null: continue
			var q := Vector2i(feet + Vector2(0, -6) - b.position)
			if Rect2i(Vector2i.ZERO, Vector2i(b.texture.get_size())).has_point(q) and _rgba(b).get_pixelv(q).a > 0.5: up = 16.0
	# 陡坡：鼓包两边的地面高低差很多，窗口跟着往上、往下放
	var hi := 0.0
	var lo := 0.0
	for dx in [-32, -16, 16, 32]:
		var d := float(ground.call(feet.x + dx)) - feet.y
		hi = minf(hi, d + 24.0)
		lo = maxf(lo, d - 40.0)
	var win := Rect2i(int(feet.x) - 56, int(feet.y + hi) - 24, 112, 88 + int(lo - hi))
	var out := Image.create_empty(win.size.x, win.size.y, false, Image.FORMAT_RGBA8)
	for s in area.stream.solid(Rect2(win)): _stamp(out, win, _rgba(s.node, s.path), s.at)
	for i in near_cloth(Rect2(win)): _stamp(out, win, _rgba(props[i].node), props[i].node.position)
	for id in _here:
		var h: Dictionary = houses[id]
		for s: Sprite2D in [h.body, h.room if h.open > 0.5 else h.front]:
			if s and Rect2(s.position, s.texture.get_size()).intersects(Rect2(win)): _stamp(out, win, _rgba(s), s.position)
	# 木板、屋檐底下是空的：一列列往下，用上面那块的颜色接着填，不然鼓包里露出黑洞
	for x in win.size.x:
		var last := Color.TRANSPARENT
		for y in win.size.y:
			var c := out.get_pixel(x, y)
			if c.a > 0.5: last = c
			elif last.a > 0.5: out.set_pixel(x, y, last)
	# 整列都是空的（平台的尽头外面）：抄旁边有东西的那一列
	var full := []
	for x in win.size.x: full.append(out.get_pixel(x, win.size.y - 1).a > 0.5)
	for x in win.size.x:
		if full[x]: continue
		for d in range(1, win.size.x):
			var from: int = x - d if x - d >= 0 and full[x - d] else x + d if x + d < win.size.x and full[x + d] else -1
			if from < 0: continue
			out.blit_rect(out, Rect2i(from, 0, 1, win.size.y), Vector2i(x, 0))
			break
	# 地图边上：外面没有画，照着最靠边的那一列
	var inner := clampi(int(area.cam_box(feet).position.x) - win.position.x, 0, win.size.x - 1)
	for x in inner: out.blit_rect(out, Rect2i(inner, 0, 1, win.size.y), Vector2i(x, 0))
	var edge := clampi(int(area.cam_box(feet).end.x) - win.position.x, 1, win.size.x)
	for x in range(edge, win.size.x): out.blit_rect(out, Rect2i(edge - 1, 0, 1, win.size.y), Vector2i(x, 0))
	return {"src": out, "src_off": Vector2(win.position) + Vector2(0, up), "src_repeat": false, "ground_fn": ground, "mound": true}

## 摊子的布（写了 when 的小物件）：站在棚顶上变，要变成那块布的颜色
func near_cloth(win: Rect2) -> Array:
	var out := []
	for k in _live: for i in props_in(k): if props[i].spec.has("when") and props[i].node and Rect2(props[i].node.position, props[i].node.texture.get_size()).intersects(win): out.append(i)
	return out

func _stamp(out: Image, win: Rect2i, im: Image, at: Vector2) -> void:
	out.blend_rect(im, Rect2i(win.position - Vector2i(at), win.size), Vector2i.ZERO)
