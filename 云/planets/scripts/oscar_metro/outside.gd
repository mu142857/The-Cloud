extends Node2D
## 车窗外面。at(t) 给一个时间，就画那一刻：离站、隧道、出隧道、进站，全是 t 的函数，没有随机、没有累加，快进和预览都用同一套。
## 2026-12-30 路程加长：相邻两站 32 秒，隔一站 42 秒。一直在加速或者减速，最快一秒 2760 格，窗外从清楚一点点糊成横条。
## 远近八层：天、楼脊、远楼、中楼、近楼、对面轨道、路边（墙、铁栅、电杆），最前面是站台和隧道。每站另有一座地标：金楼、岗楼、天平。岗楼画在监楼那一层里，这里只补它的探照灯。
## 每层拖影的长度 = 这一层一秒走几格 ÷ 30。天不糊，楼脊只糊一点，路边糊得最长；地标离站进站时清楚，冲过中间站时和楼一样糊。糊的算法在 smear.gdshaderinc，Python 那份在 tools/oscar_metro_fast.py。
## 隔一站的那趟，中间那站不停，从站台前面冲过去。站和站之间总隔着一条隧道，屏幕被隧道盖满的那一刻换楼，看不见接缝。
## 探监区和站台用同一套窗外（tools/oscar_visit_brick.py），停稳那一屏和站台开场一格不差。
## 楼用作者的 art/city 拆成档位（见 tools/oscar_metro_art.py），颜色从起点那站的表挪到终点那站的表。
## 折跃站在塔底下，两头直接接隧道：开过去时先从楼缝里看见塔，再进隧道进站；开出来一上来就在隧道里。画法在 tools/oscar_metro_terminal.py。
## 三站在线路图上谁左谁右，车就往哪边开：往右坐窗外往左退，往左坐窗外往右退。只改移动方向，图一张都不翻。
## 数据全在 planets/art/oscar/metro/ride.json。
const HALL := preload("res://planets/scripts/oscar_hall.gd")
const FARE := preload("res://planets/scripts/oscar_metro/fare.gd")
const SHADE := preload("res://planets/scripts/oscar_metro/out.gdshader")
const NEAR := preload("res://planets/scripts/oscar_metro/near.gdshader")
const MARK := preload("res://planets/scripts/oscar_metro/mark.gdshader")
const DATA := "res://planets/art/oscar/metro/ride.json"
## 车外的灯照进车里染成 car/lut.png 的第几行：隧道和金融街是黄灯，探监区白灯，法务街雨夜的冷灯
const TINTS := {"": 17, "central": 17, "visit": 16, "law": 15, "terminal": 17}
const ORDER := ["sky", "ridge", "far", "midfar", "mid", "deck", "lane"]
const SHUTTER := 30.0
const CAP := 96.0                    # 一层最多糊这么长
const MORE := {"far": 4.4, "midfar": 3.0, "mid": 3.4}      # 楼糊得比照实算的多几倍，见 city()
const GLOW := 480.0                  # 隧道灯最多糊这么长：三盏一轮，正好一样亮
const PULL := 300.0                  # 加速度到这么大，人就仰到头
const SEEN := Rect2(0, 50, 480, 120) # 车窗露出来的那一条。快起来只画这里，省一大半
const AMBER := [1.0, 0.62, 0.9]      # 隧道灯三盏一轮，中间那盏旧了
const SIGNAL := {"r": [Color8(255, 122, 96), Color8(214, 62, 52)], "g": [Color8(206, 255, 204), Color8(92, 206, 140)]}

var data := {}
var from := "central"
var to := "law"
var line: Array = []                 # 这趟车走的是哪一排站，见 setup()
var stops: Array[String] = []        # 一路上的站，隔一站的那趟有三个
var way := 1                         # 1 往右开，-1 往左开
var gone := 0.0                      # 车开了多远
var past := 0.0                      # 同上，减掉往左开时多走的那截站台：隧道、换楼、变色照这个算
var pos := 0.0                       # 画面左沿在哪：gone 带上方向，再加上车厢里镜头挪了多少
var look := 0.0                      # 车厢里的镜头离停稳那一格挪了多少（0 = 和站台开场一格不差，往左是负的）
var rush := 1.0                      # 快进几倍：糊多长照看见的速度算
var speed := 0.0                     # 0..1
var fast := 0.0                      # 看见的速度，一秒几格
var push := 0.0                      # 加速度，-1..1，刹车是负的
var leg := 0                         # 窗外现在是第几站的楼
var mixing := 0.0
var time := 0.0
var _all := 0.0                      # 天色走到第几站
var _tex := {}
var _layers: Array[Node2D] = []
var _marks := {}
var _backs: Array[Dictionary] = []   # 折跃站拱洞里的对面站台和铁柱：{stop, x, rate, node}
var _near := Node2D.new()
var _signs := Node2D.new()
var _words: Array[Dictionary] = []  # 站牌上的字，快起来用的那份：{stop, x（在站台图里第几列）, node}
var _beams := Node2D.new()
var _rain := Node2D.new()
var _lamps: Array[Dictionary] = []


func setup(a: String, b: String) -> void:
	from = a
	to = b
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	data = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	# 折跃站在金融街上方，一排站放不下它。所以多写两排，挑两站都在的那一排，后面的左右、相邻、隔站照旧一个字不用改
	for r: Array in data.rows:
		if line.is_empty() and r.has(from) and r.has(to):
			line = r
	var i0: int = line.find(from)
	var i1: int = line.find(to)
	way = 1 if i1 > i0 else -1
	stops.clear()
	for i in range(i0, i1 + way, way):
		stops.append(line[i])
	data.merge(data.routes[("skip" if stops.size() > 2 else "next") + ("_in" if to == "terminal" else "_out" if from == "terminal" else "")], true)
	data.merge(data["right" if way > 0 else "left"], true)
	for i in ORDER.size():
		var id: String = ORDER[i]
		var node := Node2D.new()
		var paint := ShaderMaterial.new()
		paint.shader = SHADE
		paint.set_shader_parameter("salt", i if id not in ["deck", "lane"] else (4 if id == "deck" else 5))
		if id == "deck" or id == "lane":
			paint.set_shader_parameter("steps", true)
			paint.set_shader_parameter("lit", 1.0)
			paint.set_shader_parameter("eight", FARE.art(id + "_soft"))
			paint.set_shader_parameter("grain", 2.6 if id == "deck" else 3.6)
		node.material = paint
		node.draw.connect(_draw_layer.bind(node, id))
		if id == "lane":
			_rain.draw.connect(_draw_rain)
			add_child(_rain)
		add_child(node)
		_layers.append(node)
		for stop in stops:
			if data.stops[stop].mark.after == id and not _marks.has(stop):
				var mark := Node2D.new()
				if data.stops[stop].mark.img != "":
					mark.material = _smearing(_pic(data.stops[stop].mark.img), 7, 26.0, int(data.stops[stop].mark.y))
				mark.draw.connect(_draw_mark.bind(mark, stop))
				if data.stops[stop].mark.has("halo"):          # 塔顶的光，加亮，垫在塔后面
					var glare := CanvasItemMaterial.new()
					glare.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
					var halo := Sprite2D.new()
					halo.centered = false
					halo.texture = _pic(data.stops[stop].mark.img + "_halo")
					halo.material = glare
					halo.show_behind_parent = true
					halo.position = Vector2(data.stops[stop].mark.halo[0], data.stops[stop].mark.y + data.stops[stop].mark.halo[1])
					mark.add_child(halo)
				add_child(mark)
				_marks[stop] = mark
	for i in stops.size():
		for back: Array in data.stops[stops[i]].get("back", []):
			var node := Node2D.new()
			node.material = _smearing(_pic(back[0]), 8 + _backs.size(), 0.0, 0)
			node.draw.connect(func() -> void: _loose(node, _pic(back[0]).get_size(), 0.0, smear(fast * float(back[2]))))
			add_child(node)
			_backs.append({"stop": i, "x": back[1], "rate": back[2], "node": node})
	var plane := ShaderMaterial.new()
	plane.shader = NEAR
	for id: String in ["tunnel", "tunnel_soft", "tunnel_snap", "mouth"]:
		plane.set_shader_parameter(id, FARE.art(id))
	_near.material = plane
	_near.draw.connect(_draw_near)
	add_child(_near)
	_signs.draw.connect(_draw_signs)
	add_child(_signs)
	for i in stops.size():
		_write(i)
	var add := CanvasItemMaterial.new()
	add.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_beams.material = add
	_beams.draw.connect(_draw_beams)
	add_child(_beams)
	for i in stops.size():
		for l: Array in data.stops[stops[i]].lamps:
			_lamps.append({"x": data.halts[i] + data.stop_a + l[0], "power": l[1], "tint": Color(data.stops[stops[i]].tint), "stop": stops[i]})
	at(0.0)


## 到 t 秒时：x 开了多远，y 一秒几格，z 加速度。速度是一段段接起来的三次曲线，路程是它的积分，前后接得上，没有一顿。
func motion(t: float) -> Vector3:
	var c: Array = data.curve
	t = clampf(t, 0.0, data.total)
	var i := 0
	while i < c.size() - 2 and t >= c[i + 1][0]:
		i += 1
	var h: float = c[i + 1][0] - c[i][0]
	var u: float = (t - c[i][0]) / h
	var v: float = c[i][1]
	var a: float = h * c[i][2]
	var b: float = 3.0 * (c[i + 1][1] - v) - 2.0 * a - h * c[i + 1][2]
	var q: float = 2.0 * (v - c[i + 1][1]) + a + h * c[i + 1][2]
	return Vector3(c[i][3] + h * u * (v + u * (a / 2.0 + u * (b / 3.0 + u * q / 4.0))), v + u * (a + u * (b + u * q)), (a + u * (2.0 * b + u * 3.0 * q)) / h)


func distance(t: float) -> float:
	return data.end if t >= data.total else motion(t).x


## 慢的时候先不糊：照实算不到三格多，画面还是清楚的，再往上平平地追上去，十格以后照实算。不然字和细杆刚起步就散了。
func ease_in(reach: float) -> float:
	return reach * smoothstep(2.5, 10.0, reach)


## 一秒走 v 格的东西糊多长
func smear(v: float) -> float:
	return minf(CAP, ease_in(v / SHUTTER))


## 楼糊多长。照实算，最快时中楼也只有十来格，看着还是清楚的；所以越快越往上加，冲出隧道那会儿整座城是一道道横条，慢下来再看清。
func city(id: String, rate: float) -> float:
	return minf(CAP, ease_in(fast * rate / SHUTTER * (1.0 + MORE.get(id, 0.0) * smoothstep(500.0, 2100.0, fast))))


## 地标糊多长，只看车速。离站进站时慢，一直是清楚的；隔一站那趟冲过金融街，金楼从头到尾和近旁的楼一样拖成硬边横条。
## more：比照实算的多糊几倍。折跃站的塔在天边，不加
func mark_reach(rate: float, more := 4.4) -> float:
	return minf(CAP, fast * rate / SHUTTER * (1.0 + more * smoothstep(600.0, 1500.0, fast))) * smoothstep(600.0, 900.0, fast)


## 隧道灯糊多长。一秒过三盏以后就开始连，不会一盏一盏地闪
func glow() -> float:
	return minf(GLOW, fast / SHUTTER * (1.0 + 14.0 * smoothstep(400.0, 1000.0, fast)))


func at(t: float) -> void:
	time = t
	var m := motion(t)
	gone = distance(t)
	past = gone - data.late
	pos = gone * way + look
	speed = m.y / data.top
	fast = m.y * rush
	push = clampf(m.z / PULL, -1.0, 1.0)
	leg = 0
	for x: float in data.swap:
		leg += int(past >= x)
	_all = 0.0
	for i in data.mix.size() - 1:
		var a: Array = data.mix[i]
		var b: Array = data.mix[i + 1]
		if past >= a[0]:
			_all = lerpf(a[1], b[1], clampf((past - a[0]) / maxf(1.0, b[0] - a[0]), 0.0, 1.0))
	var pair := mini(int(_all), stops.size() - 2)
	var one := stops[pair]
	var two := stops[pair + 1]
	mixing = _all - pair
	var hop := _hop()
	var lit := lerpf(data.stops[one].dens, data.stops[two].dens, mixing)
	# 探监区一直是自己的灰白，不掺别站的颜色：商业城的红会混进雾里
	var shade := mixing if _kind() != "jail" else float(data.stops[two].kind == "jail")
	var deep := _covered()
	var here := roundf(pos)
	var hide := _inner()
	for i in _layers.size():
		var id: String = ORDER[i]
		_layers[i].visible = not deep
		if deep:
			continue
		var paint := _layers[i].material as ShaderMaterial
		var near := id == "deck" or id == "lane"
		var rate: float = 1.0 if id == "lane" else data.deckrate if near else data.rates[id]
		paint.set_shader_parameter("lut_a", _pic(("lut_lane_" if near else "lut_") + one))
		paint.set_shader_parameter("lut_b", _pic(("lut_lane_" if near else "lut_") + two))
		paint.set_shader_parameter("mixing", mixing if near else shade)
		paint.set_shader_parameter("reach", smear(fast * rate) if near else city(id, rate))
		if near:
			paint.set_shader_parameter("layer", int(id == "deck"))
			paint.set_shader_parameter("origin", roundf(pos * rate))
			paint.set_shader_parameter("hide", hide)
		else:
			paint.set_shader_parameter("layer", i + (6 if _kind() == "mall" else 0))
			paint.set_shader_parameter("lit", lit * float(data.lit[id]))
			paint.set_shader_parameter("origin", roundf(_since() * rate) + _phase(id))
		_layers[i].position.y = hop if i >= 3 else 0.0
		_layers[i].queue_redraw()
	for stop: String in _marks:
		var x := _mark_x(stop)
		_marks[stop].visible = not deep and stop == stops[leg] and x < 840.0 and x > -600.0
		_marks[stop].position = Vector2(x, hop if data.stops[stop].mark.after == "mid" else 0.0)
		if data.stops[stop].mark.img != "":
			(_marks[stop].material as ShaderMaterial).set_shader_parameter("reach", mark_reach(data.stops[stop].mark.rate, data.stops[stop].mark.get("more", 4.4)))
		_marks[stop].queue_redraw()
	var plane := _near.material as ShaderMaterial
	var close := _closest()
	plane.set_shader_parameter("stop", _pic("stop_" + stops[close]))
	plane.set_shader_parameter("stop_soft", _pic("stop_" + stops[close] + "_soft"))
	plane.set_shader_parameter("stop_x", data.halts[close] + data.stop_a - here)
	var bore := Vector2(99999.0, 99999.0)
	for b: Array in data.tunnels:
		if b[0] - here < 1000.0 and b[1] - here > -600.0:
			bore = Vector2(b[0] - here, b[1] - here)
	plane.set_shader_parameter("bore", bore)
	plane.set_shader_parameter("reach", smear(fast))
	plane.set_shader_parameter("glow", glow())
	plane.set_shader_parameter("origin", here)
	_near.position.y = hop
	_near.visible = bore.x < 800.0 and bore.y > -320.0 or absf(data.halts[close] + data.stop_a + 480.0 - here - 240.0) < 860.0
	for b in _backs:                                          # 和站台场景同一条公式：停稳时镜头左沿是站台的 280
		var gap: float = here - data.halts[b.stop]
		var node: Node2D = b.node
		node.visible = gap > -912.0 and gap < 620.0
		node.position = Vector2(b.x - floorf((gap + 280.0) * b.rate + 0.5), hop)
		(node.material as ShaderMaterial).set_shader_parameter("reach", smear(fast * b.rate))
		node.queue_redraw()
	_signs.position.y = hop
	_rain.visible = not deep
	for w in _words:
		var node: Node2D = w.node
		node.position.x = data.halts[w.stop] + data.stop_a + w.x - here
		node.visible = smear(fast) > 1.0 and absf(node.position.x - 185.0) < 375.0
		(node.material as ShaderMaterial).set_shader_parameter("reach", smear(fast))
		node.queue_redraw()
	for node: Node2D in [_near, _signs, _beams, _rain]:
		node.queue_redraw()


## 车身过轨缝，窗外跟着错一格。慢的时候一下一下；快了一秒只轻抖三四下，不是每帧都跳。
func _hop() -> float:
	if fast < 60.0:
		return 0.0
	if fast < 620.0:
		return -float(fposmod(gone, 214.0) < fast * 0.05)
	return -float(dice(int(time * 11.0 / rush), 4.0) < 0.32)


## 从离得最近的那站停稳时算起，走了多远。远处的楼都照这个摆，所以每次进站都是同一屏。
func _since() -> float:
	return pos - data.halts[leg]


func _closest() -> int:
	var best := 0
	for i in stops.size():
		if absf(data.halts[i] - pos) < absf(data.halts[best] - pos):
			best = i
	return best


func _mark_x(stop: String) -> float:
	var m: Dictionary = data.stops[stop].mark
	return roundf(m.first - (pos - data.halts[stops.find(stop)]) * m.rate)


## 整个屏幕都在隧道里：后面那些层不用画
func _covered() -> bool:
	var here := roundf(pos)
	for b: Array in data.tunnels:
		if b[0] <= here and here + 480.0 <= b[1]:
			return true
	return false


## 屏幕上哪一段没有路边的墙和对面的轨道：站台里头收在尽头的柱子后面，不从窗洞里透出来；
## 起点和终点的外侧也没有，停稳时才和站台开场那一屏一样。中途冲过去的站两边都有。
func _inner() -> Vector4:
	var i := _closest()
	var x: float = data.halts[i] + data.stop_a - roundf(pos)
	var left: float = x + data.stops[stops[i]].wall[0]
	var right: float = x + data.stop_w - data.stops[stops[i]].wall[1]
	if (i == 0 and way > 0) or (i == stops.size() - 1 and way < 0):
		left = -100000.0
	if (i == 0 and way < 0) or (i == stops.size() - 1 and way > 0):
		right = 100000.0
	return Vector4(left, right, 0, 0)


## 照进车里的灯，八盏：Vector3(屏幕 x, 多亮, 染成哪一行)，再加最近那盏的颜色。前四盏跟着窗外走。
## 一秒扫过三盏以前，它们就淡下去，换成后四盏：停在 spots 那几个位置不动，稳稳地亮着。所以车再快，车厢里也不会一明一暗地闪。
func lamps(spots: Array) -> Array:
	var near: Array[Dictionary] = []
	for l in _lamps:
		if l.x - pos > -160.0 and l.x - pos < 640.0:
			near.append({"x": l.x - pos, "power": l.power, "tint": l.tint, "row": TINTS[l.stop]})
	for b: Array in data.tunnels:
		var k := maxi(0, int((pos - 160.0 - b[0]) / 160.0))
		for j in 7:
			var x: float = b[0] + 45.0 + 160.0 * (k + j)
			if x < b[1] - 10.0 and x - pos > -160.0 and x - pos < 640.0:
				near.append({"x": x - pos, "power": AMBER[(k + j) % 3], "tint": Color("#ffb868"), "row": 17})
	near.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return absf(a.x - 240.0) < absf(b.x - 240.0))
	var out := PackedVector3Array()
	var steady := smoothstep(200.0, 440.0, fast)
	for i in 4:
		out.append(Vector3(near[i].x, near[i].power * (1.0 - steady), near[i].row) if i < near.size() else Vector3(-999, 0, 0))
	var wash := steady * inside() * (0.62 + 0.035 * sin(time * 2.3) + 0.02 * sin(time * 3.7 + 1.0))
	for x: float in spots:
		out.append(Vector3(x, wash, 17))
	return [out, near[0].tint if not near.is_empty() else Color.WHITE]


## 0 在外面，1 整个屏幕都在隧道里。声音照这个淡。
func inside() -> float:
	var most := 0.0
	for d: Array in data.dark:
		most = maxf(most, clampf((past - d[0]) / 480.0, 0.0, 1.0) * clampf((d[1] - past) / 480.0 + 0.1, 0.0, 1.0))
	return most


## 外头有多黑，车窗映出车里多少
func gloom() -> float:
	var most := 0.0
	for d: Array in data.dark:
		most = maxf(most, clampf((past - d[0] - 120.0) / 160.0, 0.0, 1.0) * clampf((d[1] - past) / 200.0, 0.0, 1.0))
	return most


## 车里的东西被带着往哪边倒：-1 往左，1 往右。照加速度算：加速时一直往后仰着一点，顶到最快时只剩细细的抖，刹车往前冲，停稳是 0。
func pull() -> float:
	return -way * push


## 最快时车身的抖，-1..1，好几个不成倍数的波叠起来，看不出规律
func shake() -> float:
	return smoothstep(0.35, 0.95, speed) * (0.5 * sin(time * 17.3) + 0.3 * sin(time * 26.1 + 1.0) + 0.2 * sin(time * 9.7 + 2.0))


func rain() -> float:
	var wet := 0.0
	for i in stops.size():
		if stops[i] == "law":
			wet += maxf(0.0, 1.0 - absf(_all - i))
	return wet


func _pic(name: String) -> Texture2D:
	if not _tex.has(name):
		_tex[name] = FARE.art(name)
	return _tex[name]


## 这一刻窗外是哪一套楼：cage 鸽子笼，mall 商业城，jail 探监区。
func _kind() -> String:
	return data.stops[stops[leg]].kind


func _view() -> Rect2:
	return SEEN if fast > 250.0 else Rect2(0, 0, 480, 270)


## 这一站的这层楼从图里第几列开始摆：折跃站挪开了一些，塔前面才有楼缝
func _phase(id: String) -> int:
	return int(data.stops[stops[leg]].get("phase", {}).get(id, 0))


## 左右接得上的长条，从第 shift 列开始铺满屏幕。
func _strip(node: Node2D, tex: Texture2D, shift: int, sink := 0.0) -> void:
	var w := tex.get_width()
	var v := _view()
	var top := maxf(v.position.y, sink)                       # sink：整张往下沉几行
	var tall := v.end.y - top
	var x := -posmod(shift, w)
	while x < 480:
		var x0 := maxi(x, 0)
		var x1 := mini(x + w, 480)
		if x1 > x0:
			node.draw_texture_rect_region(tex, Rect2(x0, top, x1 - x0, tall), Rect2(x0 - x, top - sink, x1 - x0, tall))
		x += w


func _draw_layer(node: Node2D, id: String) -> void:
	if id == "lane" or id == "deck":
		_strip(node, _pic(id), int(roundf(pos * (1.0 if id == "lane" else data.deckrate))))
	elif id == "sky":
		_strip(node, _pic(_kind() + "_sky"), 0)
	else:
		_strip(node, _pic(_kind() + "_" + id), int(roundf(_since() * float(data.rates[id]))) + _phase(id), float(data.stops[stops[leg]].get("sink", {}).get(id, 0)))


func _smearing(tex: Texture2D, salt: int, grain: float, top: int) -> ShaderMaterial:
	var paint := ShaderMaterial.new()
	paint.shader = MARK
	paint.set_shader_parameter("art", tex)
	paint.set_shader_parameter("salt", salt)
	paint.set_shader_parameter("grain", grain)
	paint.set_shader_parameter("top", top)
	return paint


## 一张单独的图，左右留出糊开的地方。只画车窗露出来的那几行
func _loose(node: Node2D, size: Vector2, top: float, reach: float) -> void:
	var v := _view()
	var side := ceilf(reach / 2.0) + 1.0 if reach > 1.0 else 0.0
	var y0 := maxf(top, v.position.y)
	var y1 := minf(top + size.y, v.end.y)
	if y1 > y0:
		node.draw_rect(Rect2(-side, y0, size.x + side * 2.0, y1 - y0), Color.WHITE)


## 金楼、天平。慢的时候清楚；快了和楼一样走门槛，一条条硬边，不叠半透明
func _draw_mark(node: Node2D, stop: String) -> void:
	var m: Dictionary = data.stops[stop].mark
	if m.img != "":
		_loose(node, _pic(m.img).get_size(), m.y, mark_reach(m.rate, m.get("more", 4.4)))
	if stop == "visit":
		HALL.sweep_light(node, time)                              # 和站台窗外那盏一样：在挑台底下，扫围墙和放风的路


## 站牌上的字先写到一张小图上，车动起来就拿这张图去糊，和站台同一套门槛。停着的时候还是直接写字
func _write(i: int) -> void:
	var page := SubViewport.new()
	page.size = Vector2i(104, 20)
	page.transparent_bg = true
	page.disable_3d = true
	page.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	page.render_target_update_mode = SubViewport.UPDATE_ONCE
	var pen := Node2D.new()
	pen.draw.connect(func() -> void: _word(pen, i, Vector2.ZERO))
	page.add_child(pen)
	add_child(page)
	var spot: Array = data.stops[stops[i]].sign
	for k in (2 if spot[0] < 480.0 else 1):                   # 折跃站只有一块站名牌
		var node := Node2D.new()
		node.material = _smearing(page.get_texture(), 6, 0.0, int(spot[1]))
		node.draw.connect(func() -> void: _loose(node, page.size, spot[1], smear(fast)))
		_signs.add_child(node)
		_words.append({"stop": i, "x": k * 480.0 + spot[0], "node": node})


func _word(node: Node2D, i: int, corner: Vector2) -> void:
	var font := UITheme.font()
	var ink: Color = {"central": Color("#efc680"), "visit": Color("#ded4be"), "law": Color("#a9c4b4"), "terminal": Color(data.stops[stops[i]].get("ink", "#d8dcc6"))}[stops[i]]
	node.draw_string(font, corner + Vector2(0.0, (1.0 if UITheme.has_han(FARE.stop_name(stops[i])) else 0.0) + roundf(font.get_ascent(14))), FARE.stop_name(stops[i]), HORIZONTAL_ALIGNMENT_CENTER, data.stops[stops[i]].sign[2] if data.stops[stops[i]].sign.size() > 2 else 104.0, 14, ink)


func _draw_near() -> void:
	_near.draw_rect(_view(), Color.WHITE)


## 信号灯和站牌上的字
func _draw_signs() -> void:
	var here := roundf(pos)
	var hide := _inner()
	if _covered():
		for b: Array in data.tunnels:
			for k in range(maxi(0, int(floorf((here - 400.0 - b[0]) / 1130.0))), int(floorf((here + 900.0 - b[0]) / 1130.0)) + 1):
				if 300.0 + 1130.0 * k < b[1] - b[0] - 40.0:
					_signal(b[0] + 300.0 + 1130.0 * k - here, 118.0, "r" if k % 3 == 0 else "g")
	else:
		for s: Array in data.signals:
			for k in range(int(floorf((here - 400.0) / 1920.0)), int(floorf((here + 900.0) / 1920.0)) + 1):
				var x: float = s[0] + 1920.0 * k - here
				if (x < hide.x or x >= hide.y) and not _in_bore(x + here):
					_signal(x, s[1], s[2])
	if smear(fast) > 1.0:
		return
	for w in _words:
		var sx: float = data.halts[w.stop] + data.stop_a + w.x - here
		if absf(sx - 185.0) < 375.0:
			_word(_signs, w.stop, Vector2(sx, data.stops[stops[w.stop]].sign[1]))


func _in_bore(x: float) -> bool:
	for b: Array in data.tunnels:
		if x > b[0] - data.mouth_w - 12.0 and x < b[1] + data.mouth_w + 12.0:
			return true
	return false


## 信号灯：慢的时候是一粒圆灯，快了拖成一道彩线，两头细中间粗。x、y 是灯的左上角
func _signal(x: float, y: float, id: String) -> void:
	var reach := smear(fast) * (1.0 + 0.6 * smoothstep(150.0, 300.0, fast))
	var far := floorf(reach / 2.0)
	if x + far < -8.0 or x - far > 488.0:
		return
	var bright: Color = SIGNAL[id][0]
	var tone: Color = SIGNAL[id][1]
	var bars := [[1, 0, 5, tone], [0, 1, 3, tone], [1, 1, 2, bright]] if reach < 5.0 else [[0, 2, 1, tone], [int(reach * 0.10), 1, 3, tone], [int(reach * 0.22), 2, 1, bright]]
	for b: Array in bars:
		_signs.draw_rect(Rect2(x - far + b[0], y + b[1], far * 2.0 + 5.0 - b[0] * 2.0, b[2]), b[3])


## 站台灯照下来的光，和兜帽大街的路灯一样是加亮的光锥。冲过去的站太快，看不见光锥。
func _draw_beams() -> void:
	if fast > 900.0:
		return
	for i in stops.size():                                        # 探监区：和 oscar_hall.gd 站台上那盏灯的光锥一样
		for l: float in data.stops[stops[i]].get("cone", []):
			var x := roundf(data.halts[i] + data.stop_a + l - pos)
			if x > -50.0 and x < 530.0:
				_beams.draw_texture(_pic("jail_beam"), Vector2(x - 46.0, 70))
	for l in _lamps:
		var x := roundf(l.x - pos)
		if x < -70.0 or x > 550.0 or l.stop != "law":
			continue
		var top := 50.0
		var narrow := 5.0
		var broad := 34.0
		for k in 2:                                               # 外圈淡、里圈亮，硬边
			var s: float = [1.0, 0.55][k]
			_beams.draw_colored_polygon(PackedVector2Array([Vector2(x - narrow * s, top), Vector2(x + narrow * s, top), Vector2(x + broad * s, 212), Vector2(x - broad * s, 212)]), Color(l.tint, 0.055))


static func dice(i: int, k: float) -> float:
	return fposmod(sin(i * 12.9898 + k * 78.233) * 43758.5453, 1.0)


## 雨：车越快越平、越长。一滴是一串整格的短横，一行接一行，不断开。
func _draw_rain() -> void:
	var side := fast * 0.55
	for i in int(170.0 * rain()):
		var fall := 300.0 + 90.0 * dice(i, 1.0)
		var y := roundf(fposmod(dice(i, 2.0) * 300.0 + time * fall, 300.0) - 15.0)
		var x := fposmod(dice(i, 3.0) * 640.0 - pos * 0.55 - time * 46.0, 640.0) - 80.0
		var slant := Vector2(-(46.0 + way * side), fall).normalized() * (6.0 + 5.0 * dice(i, 4.0) + minf(46.0, side * 0.034))
		var tone := Color(0.60, 0.72, 0.67, (0.30 + 0.25 * dice(i, 5.0)) * (1.0 - 0.35 * minf(1.0, side / 1500.0)))
		var rows := maxi(1, roundi(slant.y))
		for r in rows:
			var x0 := roundf(x + slant.x * r / rows)
			var x1 := roundf(x + slant.x * (r + 1) / rows)
			_rain.draw_rect(Rect2(minf(x0, x1), y + r, maxf(1.0, absf(x1 - x0)), 1), tone)
