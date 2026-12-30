extends Node2D
## 车窗外面。at(t) 给一个时间，就画那一刻：离站、隧道、出隧道、进站，全是 t 的函数，没有随机、没有累加，快进和预览都用同一套。
## 远近六层：天、楼脊、远楼、中楼、近楼、铁路边（站台 / 隧道 / 电杆）。每站另有一座地标：金楼、岗楼、天平。岗楼画在监楼那一层里，这里只补它的探照灯。
## 探监区和站台用同一套窗外（tools/oscar_visit_brick.py），停稳那一屏和站台开场一格不差。
## 楼用作者的 art/city 拆成档位（见 tools/oscar_metro_art.py），颜色从起点那站的表挪到终点那站的表。
## 起点和终点的楼不是一套：屏幕被隧道盖满的那一刻换掉，看不见接缝。
## 三站在线路图上谁左谁右，车就往哪边开：往右坐窗外往左退，往左坐窗外往右退。只改移动方向，图一张都不翻。
## 数据全在 planets/art/oscar/metro/ride.json。
const FARE := preload("res://planets/scripts/oscar_metro/fare.gd")
const SHADE := preload("res://planets/scripts/oscar_metro/out.gdshader")
const DATA := "res://planets/art/oscar/metro/ride.json"
const ORDER := ["sky", "ridge", "far", "midfar", "mid", "pole"]

var data := {}
var from := "central"
var to := "law"
var way := 1                         # 1 往右开，-1 往左开
var gone := 0.0                      # 车开了多远
var past := 0.0                      # 同上，减掉往左开时多走的那截站台：隧道、换楼、变色照这个算
var pos := 0.0                       # 车在哪：gone 带上方向
var speed := 0.0                     # 0..1
var mixing := 0.0
var time := 0.0
var _tex := {}
var _layers: Array[Node2D] = []
var _marks := {}
var _near := Node2D.new()
var _beams := Node2D.new()
var _rain := Node2D.new()
var _lamps: Array[Dictionary] = []


func setup(a: String, b: String) -> void:
	from = a
	to = b
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	data = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	way = 1 if data.row.find(to) > data.row.find(from) else -1
	data.merge(data["right" if way > 0 else "left"])
	for i in ORDER.size():
		var id: String = ORDER[i]
		var node := Node2D.new()
		var paint := ShaderMaterial.new()
		paint.shader = SHADE
		paint.set_shader_parameter("lut_a", FARE.art("lut_" + from))
		paint.set_shader_parameter("lut_b", FARE.art("lut_" + to))
		node.material = paint
		node.draw.connect(_draw_layer.bind(node, id))
		add_child(node)
		_layers.append(node)
		for stop: String in [from, to]:
			if data.stops[stop].mark.after == id and not _marks.has(stop):
				var mark := Sprite2D.new()
				mark.centered = false
				if data.stops[stop].mark.img != "":
					mark.texture = FARE.art(data.stops[stop].mark.img)
				mark.position.y = data.stops[stop].mark.y
				mark.draw.connect(_searchlight.bind(mark, stop))
				add_child(mark)
				_marks[stop] = mark
		if id == "mid":
			_rain.draw.connect(_draw_rain)
			add_child(_rain)
	_near.draw.connect(_draw_near)
	add_child(_near)
	var add := CanvasItemMaterial.new()
	add.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_beams.material = add
	_beams.draw.connect(_draw_beams)
	add_child(_beams)
	for side in 2:
		var stop: String = [from, to][side]
		var start: float = [data.stop_a, data.stop_b][side]
		for l: Array in data.stops[stop].lamps:
			_lamps.append({"x": start + l[0], "power": l[1], "tint": Color(data.stops[stop].tint), "stop": stop})
	var x: float = data.tunnel[0]
	while x < data.tunnel[1]:
		for l: Array in data.tunnel_lamps:
			if x + l[0] < data.tunnel[1] - 10.0:
				_lamps.append({"x": x + l[0], "power": l[1], "tint": Color("#ffb868"), "stop": ""})
		x += 480.0
	at(0.0)


## 到 t 秒时开了多远。起步和减速都是 smoothstep 的速度，前后接得上，没有一顿。
func distance(t: float) -> float:
	var ta: float = data.ta
	var tb: float = data.tb
	if t <= 0.0:
		return 0.0
	if t < ta:
		var u := t / ta
		return data.speed * ta * (u * u * u - u * u * u * u * 0.5)
	if t < data.total - tb:
		return data.speed * (ta * 0.5 + t - ta)
	var w := clampf((data.total - t) / tb, 0.0, 1.0)
	return data.end - data.speed * tb * (w * w * w - w * w * w * w * 0.5)


func at(t: float) -> void:
	time = t
	gone = distance(t)
	past = gone - data.late
	pos = gone * way
	speed = smoothstep(0.0, data.ta, t) * smoothstep(0.0, data.tb, data.total - t)
	mixing = 0.0
	for i in data.mix.size() - 1:
		var a: Array = data.mix[i]
		var b: Array = data.mix[i + 1]
		if past >= a[0]:
			mixing = lerpf(a[1], b[1], clampf((past - a[0]) / (b[0] - a[0]), 0.0, 1.0))
	# 车身过轨缝，窗外跟着错一格。最近的几层错，天不动
	var hop := -1.0 if speed > 0.2 and fposmod(gone, 214.0) < 14.0 else 0.0
	var lit := lerpf(data.stops[from].dens, data.stops[to].dens, mixing)
	# 探监区一直是自己的灰白，不掺别站的颜色：商业城的红会混进雾里
	var shade := mixing if _kind() != "jail" else float(data.stops[to].kind == "jail")
	for i in _layers.size():
		var paint := _layers[i].material as ShaderMaterial
		paint.set_shader_parameter("mixing", shade)
		paint.set_shader_parameter("layer", i + (6 if _kind() == "mall" else 0))
		paint.set_shader_parameter("lit", lit * float(data.lit[ORDER[i]]))
		_layers[i].position.y = hop if i >= 3 else 0.0
		_layers[i].queue_redraw()
	_near.position.y = hop
	for stop: String in _marks:
		var m: Dictionary = data.stops[stop].mark
		var here: bool = (stop == from) == (past < data.swap)
		var x: float = m.first - pos * m.rate if stop == from else m.last + (data.end * way - pos) * m.rate
		_marks[stop].visible = here and x < 840.0 and x > -600.0
		_marks[stop].position.x = roundf(x)
		_marks[stop].queue_redraw()
	_near.queue_redraw()
	_beams.queue_redraw()
	_rain.queue_redraw()


## 屏幕附近最亮的四盏灯：[Vector3(屏幕 x, 多亮, 0) × 4, 颜色]。
func lamps() -> Array:
	var near: Array[Dictionary] = []
	for l in _lamps:
		var x: float = l.x - pos
		if x > -160.0 and x < 640.0:
			near.append({"x": x, "power": l.power, "tint": l.tint})
	near.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return absf(a.x - 240.0) < absf(b.x - 240.0))
	var out := PackedVector3Array()
	for i in 4:
		out.append(Vector3(near[i].x, near[i].power, 0.0) if i < near.size() else Vector3(-999, 0, 0))
	return [out, near[0].tint if not near.is_empty() else Color.WHITE]


## 0 在外面，1 整个屏幕都在隧道里。声音照这个淡。
func inside() -> float:
	return clampf((past - data.dark[0]) / 480.0, 0.0, 1.0) * clampf((data.dark[1] - past) / 480.0 + 0.1, 0.0, 1.0)


## 车里的东西被带着往哪边倒：-1 往左，1 往右。起步往后仰，刹车往前冲，匀速和停稳都是 0。
func pull() -> float:
	var u := clampf(time / data.ta, 0.0, 1.0)
	var w := clampf((data.total - time) / data.tb, 0.0, 1.0)
	return 4.0 * way * (w * (1.0 - w) - u * (1.0 - u))


func rain() -> float:
	return (1.0 - mixing if from == "law" else 0.0) + (mixing if to == "law" else 0.0)


func _pic(name: String) -> Texture2D:
	if not _tex.has(name):
		_tex[name] = FARE.art(name)
	return _tex[name]


## 这一刻窗外是哪一套楼：cage 鸽子笼，mall 商业城。
func _kind() -> String:
	return data.stops[from if past < data.swap else to].kind


## 左右接得上的长条，从第 shift 列开始铺满屏幕。
func _strip(node: Node2D, tex: Texture2D, shift: int) -> void:
	var w := tex.get_width()
	var x := -posmod(shift, w)
	while x < 480:
		if x + w > 0:
			node.draw_texture(tex, Vector2(x, 0))
		x += w


func _draw_layer(node: Node2D, id: String) -> void:
	if id == "pole":
		# 站台里没有电杆：只画两站之间，收在站台尽头的柱子后面，不从窗洞里透出来
		var west := from if way > 0 else to
		var east := to if way > 0 else from
		var left := maxf(0.0, roundf(minf(data.stop_a, data.stop_b) + data.stop_w - data.stops[west].wall[1] - pos))
		var right := minf(480.0, roundf(maxf(data.stop_a, data.stop_b) + data.stops[east].wall[0] - pos))
		if left < right:
			var tex := _pic("poles")
			# 停稳时每一站都从同一根杆数起，来和走看到的电线是同一截；在隧道里换过去，和别的几层一样
			var x := -float(posmod(int(roundf(pos if past < data.swap else pos - data.end * way)), 480))
			while x < right:
				var x0 := maxf(x, left)
				var x1 := minf(x + 480.0, right)
				if x1 > x0:
					node.draw_texture_rect_region(tex, Rect2(x0, 0, x1 - x0, 270), Rect2(x0 - x, 0, x1 - x0, 270))
				x += 480.0
		return
	if id == "sky":
		node.draw_texture(_pic(_kind() + "_sky"), Vector2.ZERO)
		return
	var stop := from if past < data.swap else to
	var shift: float = (pos if stop == from else pos - data.end * way) * float(data.rates[id])
	_strip(node, _pic(data.stops[stop].kind + "_" + id), int(roundf(shift)) + int(data.stops[stop].get("phase", {}).get(id, 0)))


func _put(name: String, x: float) -> void:
	var tex := _pic(name)
	var at_x := roundf(x - pos)
	if at_x < 480.0 and at_x + tex.get_width() > 0.0:
		_near.draw_texture(tex, Vector2(at_x, 0))


func _draw_near() -> void:
	_put("stop_" + from, data.stop_a)
	_put("stop_" + to, data.stop_b)
	var x: float = data.tunnel[0]
	while x < data.tunnel[1]:
		var w := minf(480.0, data.tunnel[1] - x)
		var left := roundf(x - pos)
		if left < 480.0 and left + w > 0.0:
			_near.draw_texture_rect_region(_pic("tunnel"), Rect2(left, 0, w, 270), Rect2(0, 0, w, 270))
		x += 480.0
	_put("mouth", data.tunnel[0] - data.mouth_w)
	var tail := roundf(data.tunnel[1] - pos)                     # 右头是同一个洞口反过来
	if tail < 480.0 and tail + data.mouth_w > 0.0:
		_near.draw_set_transform(Vector2(tail + data.mouth_w, 0), 0.0, Vector2(-1, 1))
		_near.draw_texture(_pic("mouth"), Vector2.ZERO)
		_near.draw_set_transform(Vector2.ZERO)
	for side in 2:                                               # 站牌上的字
		var stop: String = [from, to][side]
		for k in 2:
			var spot: Array = data.stops[stop].sign
			var sx: float = [data.stop_a, data.stop_b][side] + k * 480.0 + spot[0] - pos
			if sx < 480.0 and sx > -110.0:
				_near.draw_string(UITheme.font(), Vector2(roundf(sx), spot[1] + 1.0 + roundf(UITheme.font().get_ascent(14))), FARE.stop_name(stop), HORIZONTAL_ALIGNMENT_CENTER, 104, 14, {"central": Color("#efc680"), "visit": Color("#ded4be"), "law": Color("#a9c4b4")}[stop])


## 站台灯照下来的光，和兜帽大街的路灯一样是加亮的光锥。
func _draw_beams() -> void:
	for side in 2:                                                # 探监区：和 oscar_hall.gd 站台上那盏灯的光锥一样
		for l: float in data.stops[[from, to][side]].get("cone", []):
			var x := roundf([data.stop_a, data.stop_b][side] + l - pos)
			if x > -50.0 and x < 530.0:
				var up := Color(0.78, 0.86, 0.9, 0.15)
				var half := Color(up, 0.078)
				var out := Color(up, 0.0)
				_beams.draw_polygon(PackedVector2Array([Vector2(x - 6, 70), Vector2(x + 6, 70), Vector2(x + 28, 151.4), Vector2(x + 46, 218), Vector2(x - 46, 218), Vector2(x - 28, 151.4)]), PackedColorArray([up, up, half, out, out, half]))
	for l in _lamps:
		var x := roundf(l.x - pos)
		if l.stop == "" or x < -70.0 or x > 550.0 or l.stop in ["central", "visit"]:
			continue
		var top := 50.0
		var narrow := 5.0
		var broad := 34.0
		for k in 2:                                               # 外圈淡、里圈亮，硬边
			var s: float = [1.0, 0.55][k]
			_beams.draw_colored_polygon(PackedVector2Array([Vector2(x - narrow * s, top), Vector2(x + narrow * s, top), Vector2(x + broad * s, 212), Vector2(x - broad * s, 212)]), Color(l.tint, 0.055))


func _searchlight(mark: Sprite2D, stop: String) -> void:
	if stop != "visit":
		return
	var end_x := 447.0 + roundf(51.0 * sin(time * 0.42))          # 和站台窗外那盏一样：在挑台底下，扫围墙和放风的路
	for wide: float in [32.0, 19.0]:
		mark.draw_colored_polygon(PackedVector2Array([Vector2(535, 92), Vector2(540, 92), Vector2(end_x + wide, 165), Vector2(end_x - wide, 165)]), Color(0.74, 0.84, 0.89, 0.085))


static func dice(i: int, k: float) -> float:
	return fposmod(sin(i * 12.9898 + k * 78.233) * 43758.5453, 1.0)


func _draw_rain() -> void:
	var n := int(170.0 * rain())
	for i in n:
		var fall := 300.0 + 90.0 * dice(i, 1.0)
		var y := fposmod(dice(i, 2.0) * 300.0 + time * fall, 300.0) - 15.0
		var x := fposmod(dice(i, 3.0) * 560.0 - pos * 0.55 - time * 46.0, 560.0) - 40.0
		var slant := Vector2(-(46.0 + way * speed * data.speed * 0.55), fall).normalized() * (6.0 + 5.0 * dice(i, 4.0))
		_rain.draw_line(Vector2(x, y).round(), (Vector2(x, y) + slant).round(), Color(0.60, 0.72, 0.67, 0.30 + 0.25 * dice(i, 5.0)), 1.0)
