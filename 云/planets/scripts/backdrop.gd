extends Node2D
## 砂岩星球的背景：几层慢慢跟着镜头走的图，和贴在上面会动的东西（牛车、窑烟、风筝、远鸟）。
## 有两套，都在 data/maps/sand_jing.json 里，tools/jing_make.py 出的：far = 晌午的 8 层（默认），far_new = 大太阳逆光的（--newlook）。
## far_new 里写了 sky 的几层是天，怎么走、怎么换傍晚归 sky.gd；night 由 air.gd 给。
## 规则照 云/art/sand_town/背景/接入说明.md 和 背景/逆光/接入说明.md：
##   屏幕 x = 层.x - round((cx - x0) * 横速)，y = 层.y - round((cy - y0) * 竖速)，cx cy = 镜头左上角，home 那块的坐标。
## far 的云自己飘是 air_sky.gdshader 做的，这里不加；far_new 的光画死在图里（写了 own_light），air.gd 不碰它。
## 层写 until：镜头往东走过这儿就不画了（沙尘，那时近处起的沙正盖着它）；写 from：走到这儿才画（集市桥洞后头的河谷）。写 to_end 的那套一直画到世界东头。
## 层写 ground：只在地上画，暗渠那间不画（赶集路的石拱：近，两边都有就像复制的）。
## 层写 fade_x [从, 到]：镜头往东走过这一段时淡掉（远处的小集市，走近了就换成真的那座）。件写 fades = 跟着它那一层一起淡。
## 一套只够画到 reach 那么宽。再往东（赶集路、集市）和地底下，用 home 那块原来的 sky、plain：走过去时慢慢换，两边都不会露空。
## 图由 stream.gd 在后台读：哪张离画面还有一屏半就读哪张（wants），走远了就放掉。节点一直都在，只换图。原来整套一起读，48 MB，现在集市那头 21 MB。

const FADE := 320.0                 # 出了 reach，镜头再走多少像素换完
const SKY := preload("res://planets/scripts/sky.gd")
const END := 40.0                   # 牛车走到路的两头，多少像素里淡掉
const VALLEY_EDGE := preload("res://planets/scripts/valley_edge.gdshader")
const VALLEY_BLEND := 96.0

var area: Node2D
var spec: Dictionary
var pics: Array[Sprite2D] = []
var a := 1.0                        # 现在露几成
var things: Array[Dictionary] = []  # {node, spec, kind, road}
var uses := {}                      # 图的路径 → [用它的：Sprite2D，或者 [天的哪层, 着色器里叫什么]]
var have := {}                      # 已经到手的图
var sky: RefCounted = null           # sky.gd，新背景才有
var low := 0.0                      # 太阳往下掉了几成
var wash := Color.WHITE             # 天的几层乘什么
var night := 0.0                    # 几成傍晚，只有天自己换图；别的层乘颜色归 sun.gd
var boxes: Array[Rect2] = []        # 镜头框碰到哪一片就看得见这套背景（世界坐标）：镇上这一片，加上别处也露这套背景的房间（area.gd 加的）
var homes: Array[Vector2] = []      # 上面每一片的原点（世界坐标），和 boxes 一一对着
var _spans := {}                    # 图的路径 → [用它的一处处 {x 镜头在 ref 时图的左边在屏幕哪, w, ref, v 横速, from, until 镜头 x 在哪段才画, sky, ground 只在地上}]
var _t := 0.0

## 从第 z 层开始往上放，返回下一个空的 z
func build(at: Node2D, spec_: Dictionary, z: int) -> int:
	area = at
	spec = spec_
	if spec.get("own_light", false):
		# 去掉旧沙墙下的硬切，让河谷从图的实际边缘进入视野。
		spec = spec_.duplicate(true)
		for layer in spec.layers:
			if layer.get("from", 0) == 4940: layer.from = -INF
			if layer.get("until", 0) == 4940:
				layer.until = INF
				layer.erase("fade_x")
	name = "Backdrop"
	var home: Vector2 = area.book.home_at
	boxes = [Rect2(home.x + spec.reach[0] - 4000.0, home.y + spec.reach[2], spec.reach[1] - spec.reach[0] + 4000.0 + FADE + 480.0, spec.reach[3] - spec.reach[2] + 270.0)]
	homes = [home]
	for l in spec.layers:
		_note(l)
		var s := Sprite2D.new()
		s.name = str(l.name)
		s.centered = false
		s.z_index = z
		var w: float = l.size[0]
		s.region_enabled = true
		s.region_rect = Rect2(0, 0, w * ceilf((480.0 + w) / w) if l.get("loop", false) else w, l.size[1])
		if l.get("loop", false): s.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
		if spec.get("own_light", false):
			var m := CanvasItemMaterial.new()
			if l.get("add", false): m.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
			s.material = m
			s.set_meta("own_light", true)
			if l.has("dusk"): s.set_meta("dusk", l.dusk)      # 这一层傍晚自己的颜色，sun.gd 的 back() 那几张用
		uses.get_or_add(str(l.pic), []).append(s)
		if spec.get("own_light", false):
			# 原图中岩脚和倒影之间留了透明带，亮天空会从底下透出。
			# 只下移岩体，不挪水面、倒影或相邻图块。路东单独一张，直接对齐水面。
			match l.name:
				"远山": _ground_rocks(s, l.pic, 51, 41)
				"远山_集": _ground_rocks(s, l.pic, 60, 50)
				"路东": s.offset.y = 14
				"河谷", "谷西":
					var edge := ShaderMaterial.new()
					edge.shader = VALLEY_EDGE
					edge.set_shader_parameter("blend_width", VALLEY_BLEND)
					s.material = edge
		if l.get("sky", false):
			if sky == null: sky = SKY.new()
			sky.add(str(l.name), s)
			for k in l.more: uses.get_or_add(str(l.more[k]), []).append([str(l.name), k])
		add_child(s)
		pics.append(s)
		area.layers.append(s)
		area.ratios.append(area.v(l.speed))
		for c in spec.things: if c.layer == l.name: _thing(c, s, l)
		z += 10
	return z

func _ground_rocks(water: Sprite2D, path: String, surface: int, base: int) -> void:
	var size := water.region_rect.size
	water.region_rect = Rect2(0,surface,size.x,size.y-surface)
	water.offset.y = surface
	var rocks := Sprite2D.new()
	rocks.centered = false
	rocks.region_enabled = true
	rocks.region_rect = Rect2(0,0,size.x,base)
	rocks.position.y = surface-base
	rocks.use_parent_material = true
	water.add_child(rocks)
	uses[path].append(rocks)

## 记下这一层和贴在它上面的东西，镜头走到哪一段才用得着
func _note(l: Dictionary) -> void:
	var q := {"x": 0.0, "w": float(l.size[0]), "ref": 0.0, "v": float(l.speed[0]), "from": -INF, "until": INF, "sky": l.get("sky", false), "ground": false}
	if q.sky:
		var s: Dictionary = SKY.book()["图"][str(l.name)]
		q["under"] = l.name in ["天_东", "沙墙", "近沙"]
		q.merge({"ref": float(s["起"]), "v": float(s["速"][0]), "from": float(s.get("从", -INF)), "until": float(s.get("地上到", INF)), "ground": s.has("只在")}, true)
	else: q.merge({"x": float(l.at[0]), "ref": float(spec.zero[0]), "from": float(l.get("from", -INF)), "until": minf(float(l.get("until", INF)), float(l.fade_x[1]) if l.has("fade_x") else INF), "ground": l.get("ground", false)}, true)
	for path in [l.pic] + l.get("more", {}).values(): _spans.get_or_add(str(path), []).append(q)
	for c in spec.things:
		if c.layer != l.name: continue
		var a_ := 0.0
		var b_ := 0.0
		if c.has("road"):
			a_ = c.from + c.get("dx", 0.0)
			b_ = c.to + c.get("dx", 0.0) + c.w
		elif c.has("orbit"):
			a_ = c.orbit.at[0] - c.orbit.r[0] - c.w
			b_ = c.orbit.at[0] + c.orbit.r[0] + c.w
		else:
			var most := absf(float(c.sway[0])) if c.has("sway") else 0.0
			a_ = c.at[0] - most
			b_ = c.at[0] + most + c.w
		_spans.get_or_add(str(c.pic), []).append(q.merged({"x": a_, "w": b_ - a_}, true))

## 镜头在这几处、再往外 grow 这么远，用得着哪几张图：路径 → true。左右循环的那套（旧背景）还是整套一起要
func wants(views: Array[Rect2], grow: Vector2, dive := 0.0) -> Dictionary:
	var out := {}
	for q in views:
		var big := q.grow_individual(grow.x, grow.y, grow.x, grow.y + dive)          # dive = 正往下掉，底下多看一截
		for i in boxes.size():
			if not big.intersects(boxes[i]): continue
			if not spec.get("to_end", false):
				for path in uses: out[path] = true
				return out
			var from := clampf(big.position.x - homes[i].x, spec.reach[0], spec.reach[1])
			var to := clampf(big.end.x - q.size.x - homes[i].x, spec.reach[0], spec.reach[1])
			for path in _spans:
				if not out.has(path) and _spans[path].any(func(s): return _in(s, from, to, homes[i] != homes[0])): out[path] = true
	return out

## 镜头左边从 from 走到 to，这一处有没有哪一刻在画面里。deep = 暗渠那间：没有「地上到」，「只在地上」的不画
static func _in(s: Dictionary, from: float, to: float, deep: bool) -> bool:
	if deep and s.ground or not deep and s.get("under", false): return false
	var a_ := maxf(from, s.from)
	var b_ := to if deep and s.sky else minf(to, s.until)
	return a_ <= b_ and s.x - (b_ - s.ref) * s.v < 482.0 and s.x + s.w - (a_ - s.ref) * s.v > -2.0

## 画面里有没有该画、图还没到的
func missing(view: Rect2) -> bool:
	for s in pics: if s.visible and s.texture == null and s.position.x < view.end.x and s.position.x + s.region_rect.size.x > view.position.x and s.position.y < view.end.y and s.position.y + s.region_rect.size.y > view.position.y: return true
	return false

func _thing(c: Dictionary, on: Sprite2D, l: Dictionary) -> void:
	var s := Sprite2D.new()
	s.hframes = int(c.cells)
	s.centered = false
	s.offset = -Vector2(l.at[0], l.at[1])      # 位置都是图里的坐标、y 按镜头在原点时的行号算，挂在层上要减掉层自己的
	s.flip_h = c.get("flip", false)
	# 谷西的牛车有自己的帧图，不能拿车的 UV 当河谷坐标。光色仍从父节点继承。
	s.use_parent_material = l.name != "谷西"
	uses.get_or_add(str(c.pic), []).append(s)
	on.add_child(s)
	things.append({"node": s, "spec": c, "road": spec.roads[c.road] if c.has("road") else []})

## 离这一屏最近的那一片
func near(view: Rect2) -> Rect2:
	var c := view.get_center()
	return boxes.reduce(func(p, q): return q if c.distance_to(c.clamp(q.position, q.end)) < c.distance_to(c.clamp(p.position, p.end)) else p)

# ---------------------------------------------------------------- 图来了、图走了（stream.gd 叫）
func put(path: String, tex: Texture2D) -> void:
	have[path] = tex != null
	for s in uses[path]:
		if s is Array: sky.dress(s[0], s[1], tex)
		else: s.texture = tex

# ---------------------------------------------------------------- 会动的
func _process(dt: float) -> void:
	if a <= 0.0: return
	_t += dt
	for c in things: place(c, _t)

## 第 t 秒这件东西在哪、哪一帧
func place(c: Dictionary, t: float) -> void:
	var q: Dictionary = c.spec
	var n: Sprite2D = c.node
	var s := t                        # 这件自己的钟
	var fade := 1.0
	if q.has("when"):                 # [第几秒起, 走多长, 多久一圈]：钟只在这段里走，别的时候停住，下回接着走。puff = 烟起头收尾各用几秒
		var u := fposmod(t - float(q.when[0]), float(q.when[2]))
		s = floorf((t - float(q.when[0])) / float(q.when[2])) * float(q.when[1]) + minf(u, float(q.when[1]))
		if q.has("puff"): fade = clampf(minf(u, float(q.when[1]) - u) / float(q.puff), 0.0, 1.0)
		n.modulate.a = fade
	n.frame = posmod(int(q.get("start", 0)) + floori(s * 1000.0 / float(q.ms) + 0.001), int(q.cells))
	if q.has("road"):                 # 沿路走，走到头绕回来。x = 图的左边；路的高低按车的正中查，沙跟着车
		var long: float = q.to - q.from
		var x := fposmod(q.x - q.from + (1.0 if q.flip else -1.0) * q.speed * s, long)
		var at := floorf(q.from + x)
		n.position = Vector2(at + q.get("dx", 0.0), roundf(_road_y(c.road, at + q.mid)) + q.get("foot", 0.0) - q.h)
		n.modulate.a = clampf(minf(x, long - x) / END, 0.0, 1.0) * fade
		if q.layer == "谷西": n.modulate.a *= smoothstep(0.0, VALLEY_BLEND, x + q.mid)
	elif q.has("orbit"):              # 绕着飞：后半圈在这一层后面
		var o: Dictionary = q.orbit
		var k: float = TAU * (o.start + s / o.sec)
		n.position = (Vector2(o.at[0] + o.r[0] * cos(k), o.at[1] + o.r[1] * sin(k)) + Vector2(0.5, 0.5)).floor() - Vector2(floorf(q.w / 2.0), floorf(q.h / 2.0))
		n.z_index = -1 if sin(k) < 0.0 else 0
		n.flip_h = sin(k) > 0.0
	else:
		var w: Array = q.get("sway", [0, 0, 1])
		n.position = Vector2(q.at[0] + roundf(w[0] * sin(TAU * s / w[2])), q.at[1] + roundf(w[1] * sin(TAU * s / w[2] * 2.0)))

## 第 i 层左右盖不盖得满 [从, 到]（世界坐标）。往东接长的那几张（名字后面加 _东、_集）和原来的合起来算。自测用
func spans(i: int, from: float, to: float) -> bool:
	var base := str(spec.layers[i].name).get_slice("_", 0)
	var x := from
	for lap in pics.size():
		for j in pics.size():
			var n := str(spec.layers[j].name)
			if j != i and not n in [base, base + "_东", base + "_集"]: continue
			if pics[j].visible and pics[j].position.x <= x: x = maxf(x, pics[j].position.x + pics[j].region_rect.size.x)
	return x >= to

static func _road_y(road: Array, x: float) -> float:
	for i in range(1, road.size()): if x <= road[i][0]: return lerpf(road[i - 1][1], road[i][1], (x - road[i - 1][0]) / (road[i][0] - road[i - 1][0]))
	return road[-1][1]

# ---------------------------------------------------------------- 跟着镜头
## 镜头挪了。rel = 镜头左上角，home 那块的坐标；here = 这间房露几成（0 = 没有这套背景）；deep = 在暗渠那间，rel 是它自己的坐标
func sync(cam: Vector2, rel: Vector2, here: float, deep := false) -> void:
	a = here if spec.get("to_end", false) else clampf((spec.reach[1] + FADE - rel.x) / FADE, 0.0, 1.0) * here
	visible = a > 0.0
	if not visible: return
	modulate.a = a
	var at: Vector2 = rel.clamp(Vector2(spec.reach[0], spec.reach[2]), Vector2(spec.reach[1], spec.reach[3])) - area.v(spec.zero)
	if sky: sky.sync(cam, at + area.v(spec.zero), deep, night, low, wash, _t)
	for i in pics.size():
		var l: Dictionary = spec.layers[i]
		if l.get("sky", false): continue
		if l.has("until"): pics[i].visible = at.x + spec.zero[0] < l.until
		if l.has("from"): pics[i].visible = at.x + spec.zero[0] >= l.from
		if l.has("ground"): pics[i].visible = not deep
		var p: Vector2 = area.v(l.at) - (at * area.v(l.speed)).round()
		if l.get("loop", false): p.x = -fposmod(-p.x, l.size[0])
		pics[i].position = cam + p
		if l.has("fade_x"):          # 只淡这张图和写了 fades 的那几件；别的贴在上面照旧
			pics[i].self_modulate.a = 1.0 - smoothstep(l.fade_x[0], l.fade_x[1], rel.x)
			for c in things: if c.spec.get("fades", false) and c.spec.layer == l.name: c.node.self_modulate.a = pics[i].self_modulate.a
