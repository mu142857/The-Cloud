extends Node
## 凉沟（只有新画面有）里不归 stream.gd、town.gd 管的东西：慢的远处、码头外头的集市、泉眼的水、绞盘和灯、漂叶、门帘、快的前景、
## 黑道两头的明暗和镜头、码头外头的吊篮（lift.gd）、坐吊篮下去一路身后的集市。数全在 data/maps/sand_lg.json 的 gou 里，tools/lianggou_make.py 照 云/art/sand_town/凉沟/ 出的，坐标都是沟坐标（at = 沟的 0,0 在镇上哪儿）。
## 傍晚另有一份数和十二张图，data/maps/sand_lg_dusk.json，tools/lianggou_dusk.py 出的。
## 不动的四块（崖、台子、屋里、小物件）和别处的块一样走 stream.gd。7 号水闸归 sluice.gd，木盆归 under.gd。
## 摇绞盘从 opens.gd 进来，叫 run()。
##
## 自己是 Node 不是 Node2D：air.gd 见了 Node2D 会给底下每一样都挂材质，两张罩子一挂就罩不住了。材质在 _dress() 里自己挂。
## 太阳光没开：这几块在 data/sun/ 里没有数，自动当没填的块。

const OUTER_SKY := [&"外_天", &"外_天_傍晚"]
const AHEAD := Vector2(720, 400)     # 镜头四周多远开始读，KEEP 以外才放掉
const KEEP := Vector2(1000, 460)       # 竖着只多留 60：人在底下集市、暗渠的时候，沟里的远崖（35 MB）不用留着
const FLYING := 4                    # 后台同时读几张
const MOUTH := "res://planets/data/maps/lg_mouth.json"         # 黑道两头：镜头怎么滑、厚边、明暗，手改的
const EYES := preload("res://planets/scripts/cave_eyes.gdshader")
const HANG := preload("res://planets/scripts/hang.gd")
const HANGING := "res://planets/art/newlook/lianggou/踩上去会动"      # 吊桥、梯子、码头板的零件
const LIFT := preload("res://planets/scripts/lift.gd")
const FLUFF := preload("res://planets/scripts/fluff.gd")
const WIND := preload("res://planets/scripts/wind.gd")

const DUSK := "res://planets/data/maps/sand_lg_dusk.json"      # 傍晚，tools/lianggou_dusk.py 出的

var area: Node2D
var main: Node
var spec: Dictionary
var at := Vector2.ZERO               # 沟坐标的 (0, 0) 在世界哪里
var root := Node2D.new()
var items: Array[Dictionary] = []    # 一张图一项：{path, tex, node, at, speed, ref 镜头左上角在这儿时，图的左上角在屏幕的 at, size, zone 镜头看得到这一片才要它, state}
var under: Node2D
var hang: Node2D                     # 吊桥、梯子、码头板：踩上去会动，见 hang.gd
var lift: Node2D                     # 码头外头的吊篮，见 lift.gd
var late := 0                        # 该看见的图还没到，数了几回（自测看）
var _z := {}                         # 层名 → z
var _cam := Vector2.ZERO             # 镜头左上角，沟坐标
var _t := 0.0
var _beat := -1

func build(a: Node2D, s: Dictionary) -> void:
	area = a
	main = a.main
	spec = s
	name = "Lianggou"
	at = area.book.home_at + area.v(s.at)
	under = area.unders[0]
	_z = area.stream.z_of
	root.position = at
	add_child(root)
	_dusk = JSON.parse_string(FileAccess.get_file_as_string(DUSK))
	mouth = JSON.parse_string(FileAccess.get_file_as_string(MOUTH))
	_build_far()
	_build_water()
	_build_small()
	_build_hang()
	_build_front()
	_build_lift()
	_build_mouth()
	settle()
	for i in items: if i.node and _dusk.tones.has(str(i.node.name)): _toned.append([i.node, str(_dusk.tones[str(i.node.name)])])
	for i in _lamps: _toned.append([i.node, "亮"])
	for q in _swaps.values(): _toned.append([q[1].node, "亮"])
	_toned.append([hang.lit, "亮"])

func _z_at(q: Array) -> int:
	return int(_z[q[0]]) + int(q[1])

## 一张图。cells 格竖着排
func _pic(q: Dictionary, z: int, parent: Node = root, more := {}) -> Dictionary:
	var s := Sprite2D.new()
	s.name = str(q.get("n", str(q.pic).get_file().get_basename()))
	s.centered = false
	s.vframes = int(q.cells)
	return _own(s, q, z, parent, more)

## 自己画的（热浪、倒影、漂叶）：图读好了放在 tex 里
func _drawn(n: String, z: int, parent: Node, draw: Callable) -> Node2D:
	var d := Node2D.new()
	d.name = n
	d.z_index = z
	d.draw.connect(draw)
	parent.add_child(d)
	return d

func _own(node: Node2D, q: Dictionary, z: int, parent: Node, more: Dictionary) -> Dictionary:
	var p: Vector2 = area.v(q.at) if q.has("at") else Vector2.ZERO
	var size: Vector2 = area.v(q.size)
	node.z_index = z
	node.position = p
	node.visible = false
	if node.get_parent() == null: parent.add_child(node)
	var i := {"path": str(q.pic), "tex": null, "node": node, "at": p, "speed": Vector2.ONE, "ref": Vector2(1000, 0), "size": size, "zone": Rect2(p, size), "state": 0, "on": false}
	i.merge(more, true)
	items.append(i)
	return i

## 远近层：屏幕 x = 左上x - 横速 ×（镜头x - ref），加上镜头就是沟坐标。floor 不用 round：理由见 stream.gd 的 tick
static func place(i: Dictionary, eye: Vector2) -> Vector2:
	if i.speed == Vector2.ONE: return i.at
	return i.at + eye - ((eye - i.ref) * i.speed + Vector2(0.5, 0.5)).floor()

# ---------------------------------------------------------------- 远处
var _far: Array[Dictionary] = []
var _out: Array[Dictionary] = []     # 码头外头：天、远山、沙尘、远坡
var _out_mask: Dictionary
const HEAT_BEATS := 8

func _build_far() -> void:
	var c: Array = spec.far_clip
	var zone := Rect2(c[0], c[1], c[2], float(spec.far_until) + 270.0)
	for q in spec.far:
		_far.append(_pic(q, _z["后二"], root, {"speed": area.v(q.speed), "zone": zone, "q": q}))
		_swap(_far, q, _z["后二"], root)
	_out_mask = _own(_drawn("外罩", int(_z["后二"]) + 1, root, _draw_mouth), spec.out_mask, int(_z["后二"]) + 1, root, {})
	_out_mask.node.clip_children = CanvasItem.CLIP_CHILDREN_ONLY
	for q in spec.out:
		var more := {"speed": area.v(q.speed), "zone": _out_mask.zone, "q": q, "heat": _heat(float(q.heat), int(q.size[1]), int(q.at[1]))}
		if q.n == "外_天": more.speed = Vector2.ZERO
		if float(q.heat) == 0.0:
			_out.append(_pic(q, 0, _out_mask.node, more))
			_swap(_out, q, 0, _out_mask.node)
		else:
			var d := Node2D.new()
			var i := _own(d, q, 0, _out_mask.node, more)
			d.name = str(q.n)
			d.draw.connect(_draw_heat.bind(i))
			_out.append(i)
	for sky in _swaps["外_天"]:
		sky.node.material = ShaderMaterial.new()
		sky.node.material.shader = area.SKY.SHADER
	_build_way()

## 热浪：一行一行左右挪一两像素，八格一圈。挪得一样多的几行并成一条，少画几下
func _heat(k: float, rows: int, y0: int) -> Array:
	var out := []
	if k == 0.0: return out
	for f in HEAT_BEATS:
		var runs := []
		for r in rows:
			var y := r + y0
			var dx := roundi(k * (0.62 * sin(TAU * (f / 8.0 + y / 13.0)) + 0.55 * sin(TAU * (f / 8.0 + y / 31.0 + 0.3))))
			if runs.is_empty() or runs[-1][2] != dx: runs.append([r, 1, dx])
			else: runs[-1][1] += 1
		out.append(runs)
	return out

func _draw_heat(i: Dictionary) -> void:
	if i.tex == null: return
	for r in i.heat[_beat % HEAT_BEATS]: i.node.draw_texture_rect_region(i.tex, Rect2(r[2], r[0], i.size.x, r[1]), Rect2(0, r[0], i.size.x, r[1]))

func _show_far() -> void:
	var on: bool = _cam.y <= float(spec.far_until) and _cam.x + 480.0 > float(spec.far_clip[0])
	for i in _far:
		_put(i, on and _shown(i) and _seen(i))
		if i.on and i.has("q") and int(i.q.cells) > 1: i.node.frame = cell(i.q.ms, int(i.q.cells), _t)      # 远处的瀑布、河
	_show_way()
	var see: bool = _view().intersects(_out_mask.zone) and _sky_left()
	_put(_out_mask, see)
	if see: _out_mask.node.queue_redraw()
	for i in _out:
		_put(i, see and _shown(i) and _seen(i))
		if not i.on: continue
		if i.has("q") and int(i.q.cells) > 1: i.node.frame = cell(i.q.ms, int(i.q.cells), _t)      # 码头外头的鸟
		i.node.position -= _out_mask.node.position
		if i.node.name in OUTER_SKY:
			i.node.position += _sun_drift(i.has("eve"))
			if i.tex: area.SKY.wisps(i.node, _t)

# ---------------------------------------------------------------- 半路：坐吊篮下去，身后的集市
## 四层房子加炊烟，画在 云/tools/sand_town/凉沟/半路/画.py。最近一层横着绷一幅大遮阳布，它从下面升上来的时候，布的中线以上还是沟里的天，以下是镇上的天（backdrop.gd 画的），换的那一下给布挡着。
## 出沟时隔着遮阳布换天。镇上的天和云不跟吊篮或鼓楼的位置挪。
## 收：从鼓楼顶下来、往两边走开，近处一道沙梁从屏幕底下升上来把小镇盖住，正好接上街上看见的那片沙地；小镇一直是实的，只有炊烟先散。站在沟底、码头往外看的时候还是照离正中左右 205～320 淡
## 数在 sand_lg.json 的 way.dune（lianggou_make.py 写的），不开 Godot 的那份在 lianggou_look.py，两边要一起改
var _way: Array[Dictionary] = []
var _dune: Array[Dictionary] = []    # 沙梁：[白天, 傍晚]
var _way_mask: Node2D
var _gusts := []                     # 布被风掀着，一拍一张表：[从哪列, 几列, 往下几像素]
var _gust := 0
var _side := 0                       # 大布的下沿这会儿往右偏几格
const SIDE := {"most": 4.5, "period": 3.4, "bands": 6}      # 一阵大风最多偏几格；荡一个来回几秒；从上到下分几截偏
const TASSEL := 12.0                  # 布下沿的穗子有几格长
var _way_full := false

func _build_way() -> void:
	var w: Dictionary = spec.way
	_way_mask = _drawn("外罩_半路", int(_z["后二"]) + 1, root, _draw_way_mouth)
	_way_mask.clip_children = CanvasItem.CLIP_CHILDREN_ONLY
	_way_mask.position = _out_mask.at
	var zone := Rect2(_out_mask.at, Vector2(1640, 1590))
	for q: Dictionary in w.layers:
		var more := {"speed": area.v(q.speed), "ref": area.v(w.ref), "zone": zone, "q": q}
		if q.n != "望檐":
			var s := _pic(q, 0, _way_mask, more)
			s.node.vframes = 1                 # 切掉沙梁底下那截要用 region，烟的格子也自己切
			s.node.region_enabled = true
			_way.append(s)
			continue
		_dune.append(_pic(w.dune.day, 0, _way_mask, {"speed": Vector2.ZERO, "zone": zone}))      # 压在小镇上面、大布和木杆下面
		_swap(_dune, w.dune.day, 0, _way_mask)
		for u in _dune:
			u.node.region_enabled = true
			u.node.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
		var d := Node2D.new()
		var i := _own(d, q, 0, _way_mask, more)
		d.name = str(q.n)
		d.draw.connect(_draw_cloth.bind(i))
		_way.append(i)
		var c: Dictionary = w.cloth
		for k in int(c.beats): _gusts.append(_gust_at(c, int(q.at[0]), int(q.size[0]), k / float(c.beats)))

## 第 n 列离杆子多远：杆子上 0，两根中间 1
static func _free_at(c: Dictionary, x: float) -> float:
	var free := 1.0
	for p: float in c.hold: free = minf(free, absf(x - p) / 60.0)
	return free

## 整颗星球那一阵风（wind.gd）吹到大布这儿，下沿往右偏几格
func _side_now() -> int:
	var x: float = at.x + float(spec.way.ref[0]) + 240.0
	return roundi(float(SIDE.most) * WIND.cloth(floorf(main.clock * 10.0 + 0.0001) * 0.1 - x / WIND.speed + 50.0, float(SIDE.period)) * WIND.still)

## 风吹到第 u 圈，布一列一列往下错几像素：杆子上不动，两根中间错得最多
static func _gust_at(c: Dictionary, x0: int, wide: int, u: float) -> Array:
	var out := []
	for n in wide:
		var x := x0 + n
		var free := _free_at(c, x)
		var dy := roundi(2.2 * free * sin(TAU * (x / 150.0 - u)) + 0.9 * free * sin(TAU * (x / 61.0 - 2.0 * u)))
		if out.is_empty() or out[-1][2] != dy: out.append([n, 1, dy])
		else: out[-1][1] += 1
	return out

func _draw_cloth(i: Dictionary) -> void:
	if i.tex == null: return
	var c: Dictionary = spec.way.cloth
	var y0 := float(c.row[0])
	var h := float(c.row[1]) - y0
	var mid := float(spec.way.dune.posts.half)
	for half: Array in [[0.0, mid, _apart.x], [mid, i.size.x, _apart.y]]:      # 左右两半各往外让几格
		var x: float = half[0]
		var wide: float = half[1] - x
		var dx: float = half[2]
		i.node.draw_texture_rect_region(i.tex, Rect2(x + dx, 0, wide, y0), Rect2(x, 0, wide, y0))
		i.node.draw_texture_rect_region(i.tex, Rect2(x + dx, y0 + h + TASSEL, wide, i.size.y - y0 - h - TASSEL), Rect2(x, y0 + h + TASSEL, wide, i.size.y - y0 - h - TASSEL))
		for b in int(SIDE.bands) + 1:        # 上沿不动，越往下错得越多，也越往右偏。最后多的一截是穗子，整截跟着布的下沿走
			var top := roundf(h * b / float(SIDE.bands))
			var low := roundf(h * (b + 1) / float(SIDE.bands)) if b < int(SIDE.bands) else h + TASSEL
			for r: Array in _slid(b, i.q):
				var from := maxf(float(r[0]), x)
				var to := minf(float(r[0] + r[1]), float(half[1]))
				if to <= from: continue
				var y1 := roundf(top * (h + r[2]) / h)
				var high := roundf(low * (h + r[2]) / h) - y1 if b < int(SIDE.bands) else TASSEL
				i.node.draw_texture_rect_region(i.tex, Rect2(from + dx, y0 + y1, to - from, high), Rect2(from - r[3], y0 + top, to - from, low - top))

## 这一拍、这么偏的时候，从上往下第 b 截：[从哪列, 几列, 往下几像素, 往右几格]。算过的留着
var _slides := {}
func _slid(b: int, q: Dictionary) -> Array:
	var key := Vector3i(_gust, _side, b)
	if not _slides.has(key):
		var out := []
		for r: Array in _gusts[_gust]:
			for n in range(r[0], r[0] + r[1]):
				var s := roundi(_side * _free_at(spec.way.cloth, float(q.at[0]) + n) * minf(b / (float(SIDE.bands) - 1.0), 1.0))
				if out.is_empty() or out[-1][2] != r[2] or out[-1][3] != s: out.append([n, 1, r[2], s])
				else: out[-1][1] += 1
		_slides[key] = out
	return _slides[key]

## 岩石中间那个口子，往下一直开到街上，往右开过沟的边：镇上那一片全看得见
func _draw_way_mouth() -> void:
	var size: Vector2 = _out_mask.size
	if _out_mask.tex: _way_mask.draw_texture(_out_mask.tex, Vector2.ZERO)
	_way_mask.draw_rect(Rect2(0, size.y, 1640, 400), Color.WHITE)
	_way_mask.draw_rect(Rect2(size.x - 9.0, 900, 1640 - size.x + 9.0, size.y - 900.0), Color.WHITE)

## 人在沟底、在码头：小镇照老样子
func _in_gully() -> bool:
	return _cam.x < float(spec.way.ref[0]) and _cam.y < float(spec.way.leave["望远"].low)

## 沙梁盖住了几成：往下走、横着走开，取大的那个。r = [镜头 y 从, 到, 横着离正中从, 到]
func _covered(r: Array) -> float:
	var side := 0.0 if _in_gully() else absf(_cam.x - float(spec.way.ref[0]))
	return maxf(_ramp([r[0], r[1]], _cam.y), _ramp([r[2], r[3]], side))

## 这一层露几成
func _way_left(q: Dictionary) -> float:
	var cloth: bool = q.n == "望檐"
	var u: Dictionary = spec.way.dune
	if cloth and _cam.y >= float(u.posts.during[1]): return 0.0      # 布早过去了，木杆也让到画面外头了
	if cloth or _in_gully():
		var l: Dictionary = spec.way.leave[q.with_]
		var side := 0.0 if _in_gully() and l.has("low") else absf(_cam.x - float(spec.way.ref[0]))      # 站在沟底往外看，最远那片房顶一直在
		return 1.0 - smoothstep(float(l.x[0]), float(l.x[1]), side)
	var k := _covered(u.gone)
	if k >= 1.0: return 0.0
	return 1.0 - smoothstep(float(u.smoke[0]), float(u.smoke[1]), k) if str(q.n).begins_with("烟") else 1.0

var _apart := Vector2.ZERO               # 挂大布的木杆：左边那半、右边那半各挪了几格
## x = 望檐左边在屏幕哪一列
func _posts(x: float) -> Vector2:
	var p: Dictionary = spec.way.dune.posts
	var k := smoothstep(float(p.during[0]), float(p.during[1]), _cam.y)
	return (Vector2(minf(0.0, float(p.to[0]) - x - float(p.edge[0])), maxf(0.0, float(p.to[1]) - x - float(p.edge[1]))) * k).round()

func _show_way() -> void:
	var turned := int(_t * 1000.0 / float(spec.way.cloth.ms)) % _gusts.size()
	var side := _side_now()
	var any := false
	var u: Dictionary = spec.way.dune
	var gone := _covered(u.gone)
	var sunk := _covered(u.sink_at)
	var flat := 1.0 - float(u.flat[1]) * smoothstep(float(u.flat[0]), 1.0, gone)
	var top := roundf(lerpf(float(u.top[0]), float(u.top[1]), 1.0 - pow(1.0 - gone, float(u.top[2]))))      # 沙梁顶在屏幕哪一行
	for i in _dune:
		_put(i, gone > 0.0 and gone < 1.0 and _view().intersects(i.zone) and _shown(i))
		if not i.on: continue
		any = true
		i.node.position = _cam + Vector2(0.0, top) - _way_mask.position
		i.node.scale.y = flat
		i.node.region_rect = Rect2(fposmod(floorf((_cam.x - float(spec.way.ref[0])) * float(u.speed) + 0.5), 960.0), 0.0, i.size.x, i.size.y)
	for i in _way:
		var k := _way_left(i.q)
		_put(i, k > 0.0 and _view().intersects(i.zone) and _seen(i))
		if not i.on: continue
		any = true
		i.node.position -= _way_mask.position
		i.node.self_modulate.a = k
		if i.node is Sprite2D:
			var dx := floorf((_cam.x - i.ref.x) * i.speed.x + 0.5)
			var stop: Array = u.stop
			if i.q.with_ == "望近" and dx > float(stop[0]): i.node.position.x += dx - roundf(float(stop[0]) + float(stop[1]) * (1.0 - exp(-(dx - float(stop[0])) / float(stop[1]))))      # 走远了慢慢收住，不然右边露边
			i.node.position.y += roundf(float(u.sink[i.q.with_]) * sunk)
			var cut := clampf(top + roundf(float(u.cut) * flat) - (i.node.position.y + _way_mask.position.y - _cam.y), 0.0, i.size.y)
			i.node.region_rect = Rect2(0.0, int(_t * 1000.0 / float(i.q.get("ms", 1000.0))) % int(i.q.cells) * i.size.y, i.size.x, cut)
			i.node.visible = cut > 0.0
		else:
			var apart := _posts(place(i, _cam).x - _cam.x)
			if turned != _gust or side != _side or apart != _apart:
				_apart = apart
				i.node.queue_redraw()
	_gust = turned
	_side = side
	_way_mask.visible = any
	var full: bool = _out_mask.tex != null
	if full != _way_full:                # 口子那张图来了、走了，跟着重画
		_way_full = full
		_way_mask.queue_redraw()

## 大布的中线，在这一列（屏幕 x）是屏幕哪一行
func _seam(x: float) -> float:
	var c: Dictionary = _way[-1]
	var by: Vector2 = ((_cam - c.ref) * c.speed + Vector2(0.5, 0.5)).floor()
	return _line(spec.way.swap, x + by.x) - by.y

## 布还没过去多少：左边够不着布的地方（站在沟底）一直是沟里的天
func _by_cloth() -> bool:
	return _way_left(_way[-1].q) > 0.0 and _cam.y > 2520.0

## 沟里的天在画面里还剩不剩
func _sky_left() -> bool:
	if not _by_cloth(): return _cam.y < 2900.0
	for k in 9: if _seam(k * 60.0) > 0.0: return true
	return false

## 沟里的天只露在布的中线以上
func _draw_mouth() -> void:
	var i := _out_mask
	if i.tex == null: return
	if not _by_cloth():
		i.node.draw_texture(i.tex, Vector2.ZERO)
		return
	var eye: Vector2 = _cam - i.at
	var from := maxf(eye.x - 8.0, 0.0)
	var to := minf(eye.x + 488.0, i.size.x)
	if to <= from: return
	var pts := PackedVector2Array([Vector2(to, 0.0), Vector2(from, 0.0)])
	var x := from
	while true:
		pts.append(Vector2(x, clampf(_seam(x - eye.x) + eye.y, 1.0, i.size.y)))
		if x >= to: break
		x = minf(x + 12.0, to)
	var uvs := PackedVector2Array()
	for p in pts: uvs.append(p / i.size)
	i.node.draw_colored_polygon(pts, Color.WHITE, uvs, i.tex)

## 外天把云和日轮画在同一张图上。按图内日心 (419,185) 对齐镇上 (331,88)，
## 图的起点是 (-20,-27)，晚图里的太阳又低 20 格。吊篮高度不改变这张图。
func _sun_drift(eve: bool) -> Vector2:
	var fall: float = float(main.air.sun.now.get("日低集", night)) if main.air and main.air.on and main.air.sun else night
	return Vector2(-68, -70 + roundf(54.0 * fall) - (20 if eve else 0))

## 走得慢的远处：滚到画面外头了就不画（也不读，见 _near）
func _seen(i: Dictionary) -> bool:
	return _view().intersects(Rect2(place(i, _cam), i.size))

# ---------------------------------------------------------------- 傍晚
## 每种东西乘的颜色不一样，跟着镜头高低慢慢变。「近」和「前」顶掉 air.gd 推给材质的（它每帧来问 dusk()），别的在自己的 self_modulate 上补：想要的 ÷ 材质已经乘过的。
## 崖缝那张天、码头外头那张天整张换：两张叠着淡过去，换完放掉一张。灯、窗、三家屋里是画好的小块，天黑几成就显几成
var night := 0.0                     # 天黑几成
var _dusk := {}                      # data/maps/sand_lg_dusk.json
var _swaps := {}                     # 图名 → [白天那张, 傍晚那张]
var _lamps: Array[Dictionary] = []
var _toned: Array = []               # [节点, 跟哪一种]

func _swap(list: Array[Dictionary], q: Dictionary, z: int, parent: Node) -> void:
	if not _dusk.swap.has(q.n): return
	var day: Dictionary = list[-1]
	var eve := _pic(_dusk.swap[q.n], z, parent, {"speed": day.speed, "zone": day.zone, "heat": [], "swap": str(q.n), "eve": true})
	day["swap"] = str(q.n)
	eve.node.name = str(q.n) + "_傍晚"
	list.append(eve)
	_swaps[str(q.n)] = [day, eve]

## 这会儿用不用得着它（该不该在内存里）。傍晚那张没读好之前，白天那张先别放
func _needed(i: Dictionary) -> bool:
	if i.has("eve"): return night > 0.0
	return not i.has("swap") or night < 1.0 or i.tex != null and _swaps[i.swap][1].tex == null

## 正在换的时候，还没读好的那张先不画，另一张顶着
func _shown(i: Dictionary) -> bool:
	return _needed(i) and (i.tex != null or (night >= 1.0 if i.has("eve") else night <= 0.0))

static func _mix_at(table: Array, y: float, k: int) -> Vector3:
	var a: Array = table[0]
	var b: Array = table[-1]
	for i in table.size() - 1:
		if y >= float(table[i][0]) and y < float(table[i + 1][0]):
			a = table[i]
			b = table[i + 1]
	var t := 1.0 if a[0] == b[0] else clampf((y - float(a[0])) / (float(b[0]) - float(a[0])), 0.0, 1.0)
	return Vector3(a[k][0], a[k][1], a[k][2]).lerp(Vector3(b[k][0], b[k][1], b[k][2]), t)

static func _ramp(r: Array, v: float) -> float:
	return clampf(inverse_lerp(float(r[0]), float(r[1]), v), 0.0, 1.0)

## 镜头在 cam，天全黑的时候每一种乘什么
func tones_at(cam: Vector2) -> Dictionary:
	var out := {"亮": Vector3.ONE}
	for k in _dusk.names.size(): out[_dusk.names[k]] = _mix_at(_dusk.table, cam.y, k + 1)
	for n: String in _dusk.own: out[n] = _v3(_dusk.own[n])      # 坐吊篮一路身后的集市
	var d: Dictionary = _dusk.deep_at
	var under_ := maxf(_ramp(d.west, cam.x) if cam.y > float(d.below) else 0.0, _ramp(d.spring_x, cam.x) * _ramp(d.spring_y, cam.y))      # 地底下天黑不黑差不多
	for k in ["近", "前"]: out[k] = (out[k] as Vector3).lerp(_v3(_dusk.deep), under_)
	return out

static func _v3(q: Array) -> Vector3:
	return Vector3(q[0], q[1], q[2])

## 镜头算在凉沟里几成。走出去这一段里慢慢换回镇上的颜色
func share(cam: Vector2) -> float:
	var r: Dictionary = _dusk.reach
	return smoothstep(r.west[0], r.west[1], cam.x) * (1.0 - smoothstep(r.down[0], r.down[1], cam.y)) * (1.0 - smoothstep(r.east[0], r.east[1], cam.x))

## air.gd 每帧问：q = 镇上这会儿的 {lit, below, room, front_mul}，在凉沟就改成这里的。k = 天黑几成
func dusk(q: Dictionary, k: float) -> void:
	var was := night
	night = k
	if k == 0.0 and was == 0.0: return
	var cam: Vector2 = area.origin - at
	var w := share(cam)
	var tones := tones_at(cam)
	for n in tones: tones[n] = Vector3.ONE.lerp(tones[n], k)
	if w > 0.0:
		for n in ["lit", "below", "room"]: q[n] = (q[n] as Vector3).lerp(tones["近"], w)
		q.front_mul = (q.front_mul as Vector3).lerp(tones["前"], w)
	var base: Vector3 = q.below if main.air.home != area.book.home_at else q.lit      # 黑道、水道和暗渠算一间，air.gd 当地底下
	for i in _toned:
		var c: Vector3 = tones[i[1]] if i[0].name in OUTER_SKY else tones[i[1]] / base
		i[0].self_modulate = Color(c.x, c.y, c.z, i[0].self_modulate.a)
	for s in _swaps.values(): s[1].node.self_modulate.a = k if s[0].tex else 1.0
	for i in _lamps: i.node.self_modulate.a = _lit(i.q, k)
	hang.dim(k)

## 傍晚的灯、窗、三家屋里，天黑 k 成时显几成。到自己的「点」才亮，一口气涨满，不跟着天色半亮不亮地透出来（点是 云/tools/sand_town/街影/凉沟灯.py 写的，没写的照旧跟着天）。
## 屋里两张叠着：没点灯的那张跟着天色变，灯着了换成照亮的那张，两张一样亮，屋里不会忽明忽暗
const STOP := 0.36                       # 下午停在天黑几成：这以前点的，停下来时要正好亮足
func _lit(q: Dictionary, k: float) -> float:
	if not q.has("点"): return k
	var on_at := float(q["点"])
	var on := smoothstep(on_at, minf(on_at + 0.04, STOP) if on_at < STOP else on_at + 0.04, k)
	if q.has("没点灯"): return 0.0 if k * on >= 0.999 else 1.0 - (1.0 - k) / (1.0 - k * on)
	return k * on if q.has("room") and int(q.cells) == 1 else on

# ---------------------------------------------------------------- 水
var _masks := {}                     # open / shut → 罩
var _refs: Array[Dictionary] = []    # 罩底下跟着镜头走的几张
var _ring: Dictionary
var _drops_fall: Node2D
var _mirror: Array[Node2D] = []      # 人的倒影，两张罩底下各一个
var _rings: Array[Node2D] = []

func _build_water() -> void:
	var w: Dictionary = spec.water
	var zone := Rect2(w.mask.at[0], w.mask.at[1], w.mask.open.size[0], w.mask.open.size[1])
	_ring = {"path": str(w.ring.pic), "tex": null, "node": null, "at": zone.position, "speed": Vector2.ONE, "size": zone.size, "zone": zone, "state": 0, "on": false}
	items.append(_ring)
	for k in ["open", "shut"]:
		var m: Dictionary = w.mask[k].duplicate()
		m["at"] = w.mask.at
		_masks[k] = _pic(m, int(_z["后一"]) + 1)
		_masks[k].node.clip_children = CanvasItem.CLIP_CHILDREN_ONLY
		for q in w.both + w[k]:
			var up: float = float(w.rise) if k == "shut" and q in w.both else 0.0      # 闸关着：共用的几张整张往上 7
			var i := _pic(q, 0, _masks[k].node, {"speed": area.v(q.speed), "zone": zone})
			i.at -= Vector2(0, up)
			i["set"] = k
			_refs.append(i)
		_mirror.append(_drawn("人的倒影", 0, _masks[k].node, _draw_mirror.bind(k)))
		_rings.append(_drawn("水圈", 0, _masks[k].node, _draw_rings.bind(k)))
	_drops_fall = _drawn("水珠", int(_z["main"]) + 3, root, _draw_drops)

## 开着的那组水（开闸第 10 拍起也是）
func low() -> bool:
	return under.sluice.is_open() or under.sluice.beat() >= spec.water.fall.size()

## 关着的那组整组往下滑了几像素
func sunk() -> int:
	var b: int = under.sluice.beat()
	return int(spec.water.fall[b]) if b >= 0 and b < spec.water.fall.size() else 0

## 和暗渠的水同一拍，两边接得上
func _wave(ms: float) -> int:
	return int(area.stream._sway * 1000.0 / ms)

func _show_water() -> void:
	var w: Dictionary = spec.water
	var see: bool = _cam.x >= float(w.cam_x[0]) and _cam.x <= float(w.cam_x[1]) and _view().intersects(_masks.open.zone.grow(8.0))
	var now := "open" if low() else "shut"
	for k in _masks:
		_put(_masks[k], see and k == now)
		if k == "shut": _masks[k].node.position.y += sunk()
	for i in _refs:
		_put(i, see and i["set"] == now)
		i.node.position -= _masks[i["set"]].zone.position
		i.node.frame = _wave(float(w.ms[0 if now == "open" else 1])) % int(i.node.vframes)
	_drops_fall.visible = see
	if not see: return
	var j := 0 if now == "open" else 1
	_mirror[j].queue_redraw()
	_rings[j].queue_redraw()
	_drops_fall.queue_redraw()

static func _line(l: Array, x: float) -> float:
	for i in l.size() - 1: if x <= l[i + 1][0]: return lerpf(l[i][1], l[i + 1][1], clampf((x - l[i][0]) / (l[i + 1][0] - l[i][0]), 0.0, 1.0))
	return l[-1][1]

## 人的倒影：上下翻，竖着压到 0.8，一行一行错开几像素，比岸上暗一档。画在罩里头，坐标从罩的左上角算
func _draw_mirror(k: String) -> void:
	var node := _mirror[0 if k == "open" else 1]
	var p: CharacterBody2D = main.player
	var q: Vector2 = p.position - at
	if p.carried or q.x < 930.0 or q.x > 1490.0 or q.y < 2130.0 or q.y > 2262.0: return
	for part: String in ["_spr", "_fake"]:                      # 变到一半：还是她的那半截、已经是东西的那半截，两张都照
		var s: Sprite2D = p.look.get(part)
		if s != null and s.visible and s.texture != null and not s.centered: _mirror_one(k, node, s, q, p)

func _mirror_one(k: String, node: Node2D, s: Sprite2D, q: Vector2, p: CharacterBody2D) -> void:
	var w: Dictionary = spec.water
	var from := s.region_rect if s.region_enabled else Rect2(Vector2.ZERO, s.texture.get_size())
	var up: float = float(w.rise) if k == "shut" else 0.0
	var line := roundf(_line(w.line, q.x) - up)
	var gap := maxf(area.floor_y(p.position.x, p.position.y - 8.0, 120.0) - p.position.y, 0.0) * 0.8      # 跳起来，倒影往下离开水边
	if gap > 60.0: gap = 0.0
	var shift: Array = w.shift[_wave(float(w.ms[0 if k == "open" else 1])) % w.shift.size()]
	var feet := int(-s.position.y)
	var left := roundf(q.x + s.position.x) - float(w.mask.at[0])
	for r in 72:
		var row := feet - 1 - int(r / 0.8)
		if row < 0: break
		var y := line + gap + r
		var n := int(y - float(w.top) + up)
		if n < 0: continue
		if n >= shift.size(): break
		var v := 0.76 - 0.20 * n / 72.0
		var dx := left + float(shift[n])
		if s.flip_h: node.draw_set_transform(Vector2(dx + from.size.x, 0), 0.0, Vector2(-1, 1))
		else: node.draw_set_transform(Vector2(dx, 0))
		node.draw_texture_rect_region(s.texture, Rect2(0, y - float(w.mask.at[1]), from.size.x, 1), Rect2(from.position + Vector2(0, row), Vector2(from.size.x, 1)), Color(v * 0.88, v, v * 0.84))

const FALL := 0.48                   # 一滴水落多久
const DROP := Color8(247, 239, 201)

## [落下来几秒了, 落到底以后第几格水圈]，-1 = 没有
func _drop_at(d: Array) -> Array:
	var t := _t - float(d[4])
	if t < 0.0: return [-1.0, -1]
	t = fmod(t, float(d[3]))
	if t < FALL: return [t, -1]
	var c := int((t - FALL) * 1000.0 / float(spec.water.ring.ms))
	return [-1.0, c if c < int(spec.water.ring.cells) else -1]

func _draw_drops() -> void:
	var up: float = 0.0 if low() else float(spec.water.rise) - sunk()
	for d in spec.water.drops:
		var t: float = _drop_at(d)[0]
		if t < 0.0: continue
		var k := t / FALL
		var y := lerpf(d[1], d[2] - up, k * k)
		var long := roundf(lerpf(2.0, 7.0, k))
		_drops_fall.draw_rect(Rect2(d[0], roundf(y) - long, 1, long), DROP)

func _draw_rings(k: String) -> void:
	var w: Dictionary = spec.water
	if _ring.tex == null: return
	var node := _rings[0 if k == "open" else 1]
	var up: float = float(w.rise) if k == "shut" else 0.0
	var size: Vector2 = area.v(w.ring.size)
	for d in w.drops:
		var c: int = _drop_at(d)[1]
		if c >= 0: node.draw_texture_rect_region(_ring.tex, Rect2(Vector2(d[0], d[2] - up) - area.v(w.ring.mid) - area.v(w.mask.at), size), Rect2(Vector2(0, c * size.y), size))

# ---------------------------------------------------------------- 会动的小东西
var _anim: Array[Dictionary] = []
var _still: Array[Dictionary] = []
var _wheel: Dictionary
var _fire: Dictionary
var _glow := {}
const CURTAIN_SPREAD := 19.0
var _curtain: Array[Dictionary] = []
var _lift := 0.0                     # 门帘掀到第几格
var _leaf: Array[Dictionary] = []
var _leaves: Node2D
var _swept := 0.0                    # 开闸以后漂叶给冲走了多远

func _build_small() -> void:
	for q in _dusk.lamps:                # 在吊灯的火苗下面，所以先加
		var i := _pic(q, _z_at(q.z), root, {"eve": true, "prop": str(q.get("prop", "")), "q": q})
		_lamps.append(i)
		if q.has("fades"): area.town.fade_with(q.fades, i.node)
		if q.has("room"): area.town.show_with(q.room, i.node)      # 三家屋里的傍晚：盖在白天那张上面，进了屋才露
	for q in spec.anim:
		var i := _pic(q, _z_at(q.z))
		i["q"] = q
		_anim.append(i)
		if q.has("room"): area.town.show_with(q.room, i.node)      # 屋里的水光：露不露归 town.gd
	for q in spec.still: _still.append(_pic(q, _z_at(q.z)))
	_wheel = _pic(spec.wheel, _z_at(spec.wheel.z))
	_fire = _pic(spec.lamp.fire, _z_at(spec.lamp.fire.z))
	move_under(_still.filter(func(i): return i.node.name == "绞盘架")[0].node, _fire.node)
	for k in spec.lamp.wall: _glow[k] = _pic(spec.lamp.wall[k], _z_at(spec.lamp.wall[k].z))
	for q in spec.curtain.pics: _curtain.append(_pic(q, area.chen_z + 1))
	var r: Array = spec.leaves.range
	var zone := Rect2(r[0], 2240, r[1] - r[0], 60)
	for q in spec.leaves.pics:
		var i := {"path": str(q.pic), "tex": null, "node": null, "at": zone.position, "speed": Vector2.ONE, "size": zone.size, "zone": zone, "state": 0, "on": false}
		items.append(i)
		_leaf.append(i)
	_leaves = _drawn("漂叶", int(_z["main"]) + 7, root, _draw_leaves)

## 同一层里先画 a 再画 b
func move_under(a: Node, b: Node) -> void:
	if a.get_index() > b.get_index(): root.move_child(a, b.get_index())

## ms 是一个数，或者一格一个数
static func cell(ms: Variant, cells: int, t: float) -> int:
	if not ms is Array: return int(t * 1000.0 / float(ms)) % cells
	var left := fmod(t * 1000.0, float(ms.reduce(func(sum, v): return sum + v, 0.0)))
	for k in cells:
		left -= float(ms[k])
		if left < 0.0: return k
	return cells - 1

## 屋里的小东西给拿走了、挪开了，傍晚那张别留在原地
func _home(i: Dictionary) -> bool:
	return i.prop == "" or area.town.has_prop(i.prop) and area.v(area.town.props[area.town._index[i.prop]].spec.at) == at + i.at

func _show_small(dt: float) -> void:
	var view := _view()
	for i in _anim:
		var q: Dictionary = i.q
		if q.has("room"):
			i.on = i.node.visible
			if i.on: i.node.frame = cell(q.ms, int(q.cells), _t)
			continue
		var on: bool = view.intersects(i.zone.grow(8.0)) and (not q.has("when") or (q.when == "open") == low()) and (not q.has("turning") or q.turning == under.sluice.opening())      # turning：正在开闸才放 / 正在开闸就不放
		_put(i, on)
		if not on: continue
		i.node.frame = _wave(q.ms) % int(q.cells) if q.has("when") else cell(q.ms, int(q.cells), _t)
		if q.has("slide"): i.node.position.y += sunk()
	for i in _still: _put(i, view.intersects(i.zone))
	for i in _lamps:
		var shown: bool = _shown(i) and i.node.modulate.a > 0.0 and view.intersects(i.zone) and _home(i)
		if i.q.has("fades") and area.town.houses[i.q.fades].open >= 1.0: shown = false
		_put(i, shown)      # 墙上的灯跟着前墙淡掉，屋里的反过来
	for i in _lamps: if i.on and int(i.q.cells) > 1: i.node.frame = cell(i.q.ms, int(i.q.cells), _t)      # 火苗晃，光跟着晃
	var b: int = under.sluice.beat()
	_put(_wheel, view.intersects(_wheel.zone))
	var w := b - 3                         # 轮子晚三拍转，等她的手够到。闸板、水不晚
	_wheel.node.frame = w % 8 if w >= 0 and w < 10 else 2 if under.sluice.is_open() or w >= 10 else 0
	var l: Array = spec.lamp.beats[int(_t * 1000.0 / float(spec.lamp.ms)) % spec.lamp.beats.size()]
	_put(_fire, view.intersects(_fire.zone))
	_fire.node.frame = int(l[0])
	for k in _glow: _put(_glow[k], k == l[1] and view.intersects(_glow[k].zone))
	# 门帘：人走到跟前掀开，过去了落下来
	var across := _foot().x - float(spec.curtain.x)
	var height := _band(_foot().y)
	# 奔跑时手先碰到帘边，留出两格掀帘动画的时间，站住时仍用原触发范围。
	var lead := minf(absf(main.player.velocity.x) * float(spec.curtain.ms[0]) * 0.002, CURTAIN_SPREAD)
	var near := absf(across) < float(spec.curtain.near) + lead and height > 0.5
	_lift = clampf(_lift + dt * 1000.0 / (float(spec.curtain.ms[0]) if near else -float(spec.curtain.ms[1])), 0.0, 3.99)
	for index in _curtain.size():
		var i := _curtain[index]
		_put(i, view.intersects(i.zone.grow(CURTAIN_SPREAD)))
		i.node.frame = int(_lift)
		# 帘子原来的末帧只够露出一条缝。两扇随掀开的幅度分开，离开后归位。
		var side := -1.0 if index == 0 else 1.0
		i.node.offset.x = side * roundf(CURTAIN_SPREAD * smoothstep(0.0, 3.0, _lift))
		# 穿过帘边时仅让挡在脸前的那扇透一点，另一扇和桥上的藏身叶帘不受影响。
		var gap: float = absf(across - i.node.offset.x - side * 14.0)
		i.node.self_modulate.a = 1.0 - 0.75 * height * (1.0 - smoothstep(16.0, 36.0, gap))
	if b >= 2 or _swept > 0.0: _swept += dt * 220.0
	elif under.sluice.is_open(): _swept = INF
	_leaves.visible = _swept < 1000.0 and view.intersects(Rect2(0, 2230, 1000, 80))
	if _leaves.visible: _leaves.queue_redraw()

## 漂在水上的叶子，一组三片，慢慢往左。绞盘跟前换暗的一套。开闸就让水冲走了，不再来
func _draw_leaves() -> void:
	var l: Dictionary = spec.leaves
	var up: float = 0.0 if low() else float(spec.water.rise) - sunk()
	for g in l.groups.size():             # 几组各不一样：[从哪出发, [[种, 往右, 水线下]…]]
		var x0 := fposmod(float(l.groups[g][0]) + 180.0 - _t * float(l.speed), float(l.gap) * 4.0) - 60.0
		var group: Array = l.groups[g][1]
		for k in group.size():
			var q: Array = group[k]
			var x := x0 + float(q[1]) + 3.0 * sin(0.7 * _t + 2.0 * k + g) - _swept
			if x < float(l.range[0]) or x > float(l.range[1]): continue
			var n := int(q[0]) + (3 if x <= float(l.dark) else 0)
			if _leaf[n].tex == null: continue
			var pic: Dictionary = l.pics[n]
			var size: Vector2 = area.v(pic.size)
			var y := _line(spec.water.line, x) - up + float(q[2])
			_leaves.draw_texture_rect_region(_leaf[n].tex, Rect2((Vector2(x, y) - area.v(pic.mid)).round(), size), Rect2(Vector2(0, (cell(pic.ms, int(pic.cells), _t) + k) % int(pic.cells) * size.y), size))

# ---------------------------------------------------------------- 前景
var _front: Array[Dictionary] = []
var _cover := 1.0                    # 进了屋，前景全淡掉
var _fluff: Node2D                  # 飘着的飞絮，见 fluff.gd

# 各石坎原画只画到屏幕底，往下走会露出切边。把八块石头拼成瀑底两道完整的近岸。
# 坐标相对瀑底镜头，离开瀑底时跟着各自的景深自然出画。
const BANK := {
	"沟底_10_前景远_瀑布底": Vector2(22, 219),
	"沟底_10_前景远_坎一": Vector2(210, 239),
	"沟底_10_前景远_坎二": Vector2(864, 230),
	"沟底_10_前景远_坎三": Vector2(528, 223),
	"沟底_12_前景近_瀑布底": Vector2(326, 244),
	"沟底_12_前景近_坎一": Vector2(87, 240),
	"沟底_12_前景近_坎二": Vector2(635, 234),
	"沟底_12_前景近_坎三": Vector2(1000, 241),
}

# 前景各自伸到画外的那一边。长藤的三段共用投影原点，段与段之间不用淡。
enum { UP_EDGE = 1, DOWN_EDGE = 2, LEFT_EDGE = 4, RIGHT_EDGE = 8 }
const EDGES := {
	"沟口_12_蜂巢": UP_EDGE, "黑道_10_前景远": UP_EDGE, "黑道_12_牵绳": UP_EDGE,
	"半腰_10_竹槽": DOWN_EDGE | RIGHT_EDGE, "半腰_12_扇架": DOWN_EDGE,
	"半腰_12_前景近": LEFT_EDGE | RIGHT_EDGE, "水道_12_捞草耙": DOWN_EDGE,
	"沟底_10_前景远_石头缝": UP_EDGE | RIGHT_EDGE,
}
# 同一张图上有几个独立支点。按原图非透明区域分开绘制，仍然只读一次纹理。
const PARTS := {
	"半腰_10_前景远": [
		[Rect2(0,604,103,24), LEFT_EDGE], [Rect2(606,804,40,40), UP_EDGE],
		[Rect2(983,226,137,84), DOWN_EDGE], [Rect2(1567,0,502,1040), 0]],
	"沟底_10_前景远": [[Rect2(0,441,102,235), LEFT_EDGE], [Rect2(1560,0,299,124), 0]],
	"水道_10_前景远": [[Rect2(0,256,639,98), DOWN_EDGE], [Rect2(698,0,120,132), UP_EDGE]],
	"水道_12_前景近": [[Rect2(1,0,92,116), UP_EDGE], [Rect2(292,272,312,107), DOWN_EDGE]],
	"沟底_12_前景近_沟底": [[Rect2(0,0,354,124), LEFT_EDGE], [Rect2(1031,16,179,118), RIGHT_EDGE]],
}

static func _edge_alpha(rect: Rect2, view: Rect2, edges: int) -> float:
	var spare := 24.0
	if edges & UP_EDGE: spare = minf(spare, view.position.y - rect.position.y)
	if edges & DOWN_EDGE: spare = minf(spare, rect.end.y - view.end.y)
	if edges & LEFT_EDGE: spare = minf(spare, view.position.x - rect.position.x)
	if edges & RIGHT_EDGE: spare = minf(spare, rect.end.x - view.end.x)
	return smoothstep(0.0, 24.0, spare)

func _build_front() -> void:
	_fluff = FLUFF.new()
	_fluff.name = "飞絮"
	_fluff.z_index = _z_at(spec.fluff.z)
	root.add_child(_fluff)
	_fluff.build(spec.fluff)
	var all := Rect2(0, 0, 2760, 3190)
	for q in spec.front:
		# 架脚踩在石坎二，陶罐与草丛落在上岸，随地形走。
		if q.n in ["沟底_10_皮囊架", "沟底_10_前景远_沟底"]:
			var rack: bool = q.n == "沟底_10_皮囊架"
			var base := Vector2(1840, 2301) if rack else Vector2(859, 2145)
			var z := int(area.chen_z) - 1 if rack else int(_z["main"]) - 1
			_still.append(_pic(q, z, root, {"at": base, "zone": Rect2(base, area.v(q.size))}))
			continue
		# at.x 是相对参考镜头的位置，at.y 是沟内高度。拼在一起的竹槽和藤叶共用同一投影。
		var depth := float(q.speed[0])
		var anchor := float(q.at[1]) - 160.0
		if q.n in ["半腰_10_竹槽", "半腰_10_前景远", "沟口_10_前景远", "沟底_10_前景远"]:
			anchor = 740.0
		var i := _pic(q, _z_at(q.z) if q.has("z") else int(_z["最前"]), root, {"speed": Vector2.ONE * depth, "ref": Vector2(q.ref, anchor), "zone": all, "q": q})
		i["edges"] = EDGES.get(q.n, DOWN_EDGE if BANK.has(q.n) else 0)
		if PARTS.has(q.n):
			i.node.self_modulate.a = 0.0
			for piece in PARTS[q.n]:
				var part := Sprite2D.new()
				part.centered = false
				part.region_enabled = true
				part.region_rect = piece[0]
				part.position = part.region_rect.position
				part.use_parent_material = true
				i.node.add_child(part)
		# 缆车的承重绳穿过滑轮，与轨道同深，只有绘制顺序在车的前面。
		if depth != 1.0: i.at.y -= anchor
		# 菜台二梯的往返镜头要留足竹槽下面的叶子。
		if q.n == "半腰_10_竹槽": i.at.y += 105.0
		if BANK.has(q.n):
			i.ref = Vector2(1000, 2627)
			i.at = BANK[q.n]
		_front.append(i)

func _show_front(dt: float) -> void:
	var inside: bool = area.town.houses.values().any(func(h): return h.inside)
	_cover = move_toward(_cover, 0.0 if inside else 1.0, dt / 0.25)
	_fluff.show_at(_cam, dt, _cover)
	var view := _view()
	var body := Rect2(area.stream.her.position - at, area.stream.her.size)
	var ahead: Material = area.stream.front_look()      # 用这份材质的，着色器只在她身上透开一小块，这里不再管
	for i in _front:
		_put(i, _cover > 0.0 and _seen(i))
		if not i.on: continue
		var rect := Rect2(i.node.position, i.size)
		i.node.modulate.a = _cover * _front_alpha(rect, view, i.edges, body, ahead != null and i.node.material == ahead)
		for j in i.node.get_child_count():
			var part: Sprite2D = i.node.get_child(j)
			var box := Rect2(i.node.position + part.position, part.region_rect.size)
			part.modulate.a = _front_alpha(box, view, PARTS[i.q.n][j][1], body, ahead != null and i.node.material == ahead)

func _front_alpha(box: Rect2, view: Rect2, edges: int, body: Rect2, opened: bool) -> float:
	# 只让独立的块退开，连着的长藤和缆绳不能单独少一段。
	if edges == 0: return 1.0
	return _edge_alpha(box, view, edges) * (1.0 if opened else area.stream.player_alpha(body, box))

# ---------------------------------------------------------------- 黑道两头：镜头、厚边、明暗
## 洞里的图右边只画到 1000，所以在洞里镜头最右停在 520。两头镜头都只跟着人的 x 走，不看时间：停在半路就停住，退回来按原路倒着走，不会跳。
## 东口：人快到门帘，镜头就往外滑（slide），洞外先亮得发白，钻出去以后眼睛慢慢习惯，洞里反过来黑下去。
## 西口：人钻进崖缝，盖在洞外的崖淡掉，身后的崖暗下去，镜头往洞里抢。两头图都是直直断开的，拿一条顺着崖缝的厚边盖住（west / east）。
var mouth: Dictionary                # data/maps/lg_mouth.json
var out := 1.0                       # 眼睛习惯了外头的亮几成
var face := 1.0                      # 洞外头的崖盖着几成
var peek := 0.0                      # 站在出口台的尖上不动，镜头往下挪几成
var _idle := 0.0
var _eyes := []                     # 明暗：人前面一片，人和门帘后面一片，共用一份材质
var _rim := {}                       # 两头的厚边：inner 西口 x 0 往里、outer 西口往外（跟着外崖反着淡）、east 东口。盖住地和小东西，在人和门帘后面
var _facade: Dictionary
var _shade: Sprite2D                 # 外崖背后的一张黑崖：外崖先淡进黑里，黑再散开露出洞里的石头，不会两样各露一半叠成重影

func _foot() -> Vector2:
	return main.player.position - at

## 人在不在上面那条道的高低：1 在，0 不在，两头各 40 像素慢慢变
func _band(y: float) -> float:
	var b: Array = mouth.band
	return smoothstep(float(b[0]), float(b[1]), y) * (1.0 - smoothstep(float(b[2]), float(b[3]), y))

func _want_out(was: float) -> float:
	var p := _foot()
	if p.x > float(mouth.until) or _band(p.y) < 0.5: return 1.0
	return 0.0 if p.x < float(mouth.again) else signf(was)

## 崖画到 x 500：镜头右边过了那儿就先别盖，不然露出一条直边
func _want_face() -> float:
	return 1.0 if _foot().x < float(mouth.x) and _cam.x < float(mouth.cover) else 0.0

## 换了地方（进星球、传送、爬起来）：不滑，直接到位。main.snap_cam 先叫它，再算镜头
func settle() -> void:
	if main.player == null: return
	if lift: lift.let_go()
	out = 1.0 if _foot().x > float(mouth.again) else _want_out(1.0)
	face = 1.0 if _foot().x < float(mouth.x) else 0.0
	peek = 0.0
	_idle = 0.0

## 镜头到位以后：该看见的图一次读齐
func finish() -> void:
	_cam = area.origin - at
	if main.air and main.air.is_processing(): night = main.air.dusk() if main.air.on else float(main.part == "evening")      # 刚进来那一下 air.gd 还没认出这个区域
	_want(true)
	_show(0.0)

## main.gd 每帧问：平时的镜头 to，人在 p，这里改成哪
func cam(to: Vector2, p: Vector2) -> Vector2:
	var m: Dictionary = mouth
	var q := p - at
	if q.x < -60.0 or q.x > 1760.0 or q.y < float(m.view[1]) or q.y > float(m.free[1]): return to
	var x := to.x - at.x
	var here := lerpf(maxf(x, float(m.open)), x, smoothstep(float(m.free[0]), float(m.free[1]), q.y)) if q.x >= float(m.open) else x
	var w := _band(q.y)
	if w > 0.0:
		var dark := minf(x, float(m.stop))
		dark = lerpf(minf(dark, float(m.hold)), maxf(dark, float(m.ahead)), smoothstep(float(m.pull[0]), float(m.pull[1]), q.x))
		here = lerpf(here, lerpf(dark, maxf(x, float(m.open)), smoothstep(float(m.slide[0]), float(m.slide[1]), q.x)), w)
	return Vector2(here + at.x, to.y + float(spec.peek.down) * smoothstep(0.0, 1.0, peek))

func _tick_veil(dt: float) -> void:
	out = move_toward(out, _want_out(out), dt / float(mouth.sec))
	face = move_toward(face, _want_face(), dt / 0.3)
	var p: CharacterBody2D = main.player
	var still: bool = p.state == "ground" and absf(p.velocity.x) < 4.0 and p.axis() == 0 and _foot().distance_to(area.v(spec.peek.at)) < 14.0
	_idle = _idle + dt if still else 0.0
	peek = move_toward(peek, 1.0 if _idle > float(spec.peek.after) else 0.0, dt / 0.6)

func _show_veil() -> void:
	var shown := smoothstep(0.25, 1.0, face)          # 崖面和背后的暗部交叠过渡，折返时走同一条曲线
	_put(_facade, face > 0.0 and _view().intersects(_facade.zone))
	_shade.visible = _facade.on
	_shade.texture = _facade.node.texture
	_shade.self_modulate.a = smoothstep(0.0, 0.75, face)
	_facade.node.self_modulate.a = shown       # 只淡不暗：暗了就和旁边的路对不上，x 0 上露一条竖边
	var f := _foot()
	var w := _band(f.y)
	var see := _view().intersects(Rect2(mouth.view[0], mouth.view[1], mouth.view[2], mouth.view[3]))
	_put(_rim.inner, see and face < 1.0 and _cam.x < 60.0)
	_put(_rim.outer, _rim.inner.on)
	_rim.outer.node.modulate.a = 1.0 - shown
	_put(_rim.east, see and _cam.x < float(mouth.open) and _cam.x > float(mouth.stop) - 80.0)
	var on := see and w > 0.0 and _cam.x < float(mouth.open)
	for d in _eyes: d.visible = on
	if not on: return
	var m: ShaderMaterial = _eyes[0].material
	var k := smoothstep(0.0, 1.0, out)
	m.set_shader_parameter("inside", (1.0 - shown) * w)
	m.set_shader_parameter("deep", smoothstep(float(mouth.x), float(mouth.deep), f.x) * w)
	# 跑步时镜头会先于眼睛适应抵达洞外。最后一段先收完光，再停画罩子。
	var clear := smoothstep(float(mouth.open) - 96.0, float(mouth.open), _cam.x)
	m.set_shader_parameter("dazed", (1.0 - k) * w * (1.0 - clear))
	m.set_shader_parameter("shut", k * w)
	m.set_shader_parameter("day", 1.0 - night)

## 分成洞里（黑）、洞外（红）几块画，挨着的边一模一样。front = 人前面那片，只有洞外：洞里再暗，她自己不跟着暗
func _draw_eyes(d: Node2D, front: bool) -> void:
	var v: Array = mouth.view
	var top := float(v[1])
	var all := Rect2(v[0], top, v[2], v[3])
	var split := float(mouth.split)
	var line := PackedVector2Array()                 # 崖柱的右沿：左边是洞外
	for r in mouth.west: line.append(Vector2(r[3], r[0]))
	if front:
		_draw_side(d, line, all.position.x, Color.RED)
		d.draw_rect(Rect2(split, top, all.end.x - split, all.size.y), Color.RED)
		return
	_draw_side(d, line, 640.0, Color.BLACK)
	var sill := PackedVector2Array()
	for r in mouth.sill: sill.append(Vector2(r[1], r[0]))
	_draw_side(d, sill, 700.0, Color.BLACK)
	_draw_side(d, sill, split, Color.RED)

## line 这条边和 x 那条竖线中间
func _draw_side(d: Node2D, line: PackedVector2Array, x: float, c: Color) -> void:
	var pts := line.duplicate()
	pts.append(Vector2(x, line[-1].y))
	pts.append(Vector2(x, line[0].y))
	d.draw_colored_polygon(pts, c)

func _build_mouth() -> void:
	_shade = Sprite2D.new()              # 最先摆，在里那半厚边的后面：厚边一直实着，黑不盖它
	_shade.name = "黑崖"
	_shade.centered = false
	_shade.position = area.v(spec.facade.at)
	_shade.z_index = _z_at(spec.facade.z)
	_shade.region_enabled = true         # 只要路面以上的石壁。路不经过黑，不然洞口里外的路一亮一黑，x 0 上又是一条竖边
	_shade.region_rect = Rect2(0, 0, spec.facade.size[0], mouth.floor - spec.facade.at[1])
	_shade.self_modulate = Color(0.055, 0.035, 0.026)
	root.add_child(_shade)
	_rim["inner"] = _pic(spec.rim.inner, _z_at(spec.rim.inner.z))      # 先摆的在后面：里那半一直实着，外崖淡掉就露出来
	_facade = _pic(spec.facade, _z_at(spec.facade.z))
	for side in ["outer", "east"]: _rim[side] = _pic(spec.rim[side], _z_at(spec.rim[side].z))
	var m := ShaderMaterial.new()
	m.shader = EYES
	for front in [true, false]:
		var d := Node2D.new()
		d.name = "明暗_前" if front else "明暗_后"
		d.z_index = int(_z["最前"]) + 1 if front else int(_z["main"]) + 8
		d.material = m
		d.draw.connect(_draw_eyes.bind(d, front))
		root.add_child(d)
		_eyes.append(d)

# ---------------------------------------------------------------- 踩上去会动的、吊篮
## 主层里已经没有它们了，停着的样子也由 hang.gd 画。加在点亮的灯后面：灯那几块图里有一角画死的板，要给它盖住
func _build_hang() -> void:
	hang = HANG.new()
	hang.name = "踩上去会动"
	hang.z_index = int(_z["main"]) + 1
	root.add_child(hang)
	hang.build(area, HANGING, at)

## 吊篮自己一上一下，人跳进去、跳出来都归 lift.gd。架子、筐的后壁插在主层和码头板中间，人在筐里，前帮在人前面
func _build_lift() -> void:
	var box := Node2D.new()              # lift.gd 用的是世界坐标，root 已经挪到沟里了，挪回来
	box.name = "吊篮的原点"
	box.position = -at
	root.add_child(box)
	root.move_child(box, _still.filter(func(i): return i.node.name == "柱脚")[0].node.get_index())
	lift = LIFT.new()
	lift.name = "吊篮"
	box.add_child(lift)
	lift.z_index = area.chen_z
	lift.build(area, str(spec.lift.place), str(spec.lift.art), at, hang, int(_z["main"]) + 1 - int(area.chen_z))

func focus_rect() -> Rect2:
	var side: int = lift.at_call()
	for c: Array in lift.spot.get("calls", []):
		if int(c[2]) == side: return Rect2(lift.position + Vector2(c[0]-10, c[1]-32), Vector2(20, 32))
	return Rect2()

func hints() -> PackedStringArray:
	return PackedStringArray([main.word("hint_basket_call")]) if lift.at_call() >= 0 else PackedStringArray()

func run(what: String) -> bool:
	return what == "sluice" and under.sluice.pull()

# ---------------------------------------------------------------- 每帧
func _view() -> Rect2:
	return Rect2(_cam, main.VIEW)

## 摇绞盘：她在跟前按下去的才演（闸也会自己开）。每个物理帧叫一次，不叫她自己收回来
func _physics_process(_dt: float) -> void:
	if not under.sluice.opening(): return
	var act: Dictionary = area.actions[area.actions.find_custom(func(a: Dictionary) -> bool: return a.flag == "lg_sluice")]
	if main.player.position.distance_to(act.pos) < 60.0: main.player.look.work("lg_sluice", under.sluice._t, act.pos)

func _process(dt: float) -> void:
	_t += dt
	_cam = area.origin - at
	_tick_veil(dt)
	_want(false)
	_show(dt)

func _show(dt: float) -> void:
	root.visible = _view().grow(60.0).intersects(Rect2(-40, 0, 2840, 3360))
	if not root.visible: return
	var beat := int(_t * 10.0)
	var turned := beat != _beat
	_beat = beat
	_dress()
	_show_far()
	_show_water()
	_show_small(dt)
	_show_front(dt)
	_show_veil()
	if turned and _out_mask.on: for i in _out: if not i.heat.is_empty(): i.node.queue_redraw()

## 放到现在该在的地方；on = 看得见
func _put(i: Dictionary, on: bool) -> void:
	i.on = on
	i.node.visible = on
	if not on: return
	if i.tex == null: late += 1
	i.node.position = place(i, _cam)

## 傍晚变色和旁边一样：借 air.gd 的材质。两张罩子不能有材质，有了就不罩了
var _dressed := false
func _dress() -> void:
	if _dressed or main.air == null or not main.air.mats.has("world"): return
	_dressed = true
	for n in root.find_children("*", "CanvasItem", true, false): if n.clip_children == CanvasItem.CLIP_CHILDREN_DISABLED and not n in _eyes and n.name not in OUTER_SKY: n.material = main.air.mats.world
	for i in _front: if i.speed.x > 1.0 or str(i.q.pic).contains("粗绳"): i.node.material = main.air.mats.front
	for b in under.boats:                # 泉眼的木盆
		if not b.has("rim"): continue
		b.node.material = main.air.mats.world
		b.rim.material = main.air.mats.world

# ---------------------------------------------------------------- 走近了读图，走远了放掉
func _near(i: Dictionary, more: Vector2) -> bool:
	var view := _view().grow_individual(more.x, more.y, more.x, more.y)
	return view.intersects(i.zone) and view.intersects(Rect2(place(i, _cam), i.size))

## all = 这一下就读齐镜头里要的
func _want(all: bool) -> void:
	var flying := 0
	for i in items: if i.state == 1: flying += 1
	for i in items:
		if i.state == 0:
			if not _needed(i) or not _near(i, Vector2.ZERO if all else AHEAD): continue
			if all or DisplayServer.get_name() == "headless": _got(i, load(i.path))      # 假显卡不能一边后台读图一边建图，见 stream.gd 的 _solo
			elif flying < FLYING:
				ResourceLoader.load_threaded_request(i.path)
				i.state = 1
				flying += 1
		elif i.state == 1:
			if not all and ResourceLoader.load_threaded_get_status(i.path) == ResourceLoader.THREAD_LOAD_IN_PROGRESS: continue
			_got(i, ResourceLoader.load_threaded_get(i.path))
		elif not _needed(i) or not _near(i, KEEP):
			i.state = 0
			_hand(i, null)

func _got(i: Dictionary, tex: Texture2D) -> void:
	i.state = 2
	_hand(i, tex)

func _hand(i: Dictionary, tex: Texture2D) -> void:
	i.tex = tex
	if i.node is Sprite2D: i.node.texture = tex
	elif i.node: i.node.queue_redraw()
	if i.has("edges"):
		for part in i.node.get_children(): part.texture = tex
