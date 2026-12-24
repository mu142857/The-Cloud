extends Node2D
## 砂岩星球的 8 层背景和路上的牛车。数在 data/maps/sand_jing.json 的 far、carts（tools/jing_make.py 出的），规则照 云/art/sand_town/背景/接入说明.md：
##   屏幕 x = 层.x - round((cx - x0) * 横速)，y = 层.y - round((cy - y0) * 竖速)，cx cy = 镜头左上角，home 那块的坐标。
## 云自己飘是 air_sky.gdshader 做的，这里不加。
## 这套图只够画到 reach 那么宽。再往东（赶集路、集市）和地底下，用 home 那块原来的 sky、plain：走过去时慢慢换，两边都不会露空。

const FADE := 320.0                 # 出了 reach，镜头再走多少像素换完
const END := 40.0                   # 牛车走到路的两头，多少像素里淡掉

var area: Node2D
var spec: Dictionary
var pics: Array[Sprite2D] = []
var a := 1.0                        # 现在露几成
var carts: Array[Dictionary] = []   # {node, road, at, spec}
var _t := 0.0

## 从第 z 层开始往上放，返回下一个空的 z
func build(at: Node2D, spec_: Dictionary, z: int) -> int:
	area = at
	spec = spec_
	name = "Backdrop"
	for l in spec.layers:
		var s := Sprite2D.new()
		s.name = str(l.name)
		s.texture = load(l.pic)
		s.centered = false
		s.z_index = z
		if l.get("loop", false):
			var w := s.texture.get_width()
			s.region_enabled = true
			s.region_rect = Rect2(0, 0, w * ceilf((480.0 + w) / w), s.texture.get_height())
			s.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
		add_child(s)
		pics.append(s)
		area.layers.append(s)
		area.ratios.append(area.v(l.speed))
		for c in spec.carts: if c.layer == l.name: _cart(c, s)
		z += 10
	return z

func _cart(c: Dictionary, on: Sprite2D) -> void:
	var s := Sprite2D.new()
	s.texture = load(c.pic)
	s.hframes = int(c.cells)
	s.centered = false
	s.offset = Vector2(-roundf(c.w / 2.0), -c.h)
	s.flip_h = c.dir > 0
	s.use_parent_material = true      # 跟着那一层的光和空气走
	on.add_child(s)
	carts.append({"node": s, "spec": c, "road": spec.roads[c.road]})

func _process(dt: float) -> void:
	if a <= 0.0: return
	_t += dt
	for c in carts:
		var q: Dictionary = c.spec
		var from: float = c.road[0][0]
		var long: float = c.road[-1][0] - from
		var x := fposmod(q.x - from + q.dir * q.speed * _t, long)
		c.node.position = Vector2(floorf(from + x), roundf(_road_y(c.road, from + x)))
		c.node.frame = int(_t * 1000.0 / q.ms) % int(q.cells)
		c.node.modulate.a = clampf(minf(x, long - x) / END, 0.0, 1.0)

static func _road_y(road: Array, x: float) -> float:
	for i in range(1, road.size()): if x <= road[i][0]: return lerpf(road[i - 1][1], road[i][1], (x - road[i - 1][0]) / (road[i][0] - road[i - 1][0]))
	return road[-1][1]

## 镜头挪了。rel = 镜头左上角，这一圈的 home 那块的坐标；here = 是不是地上这一圈
func sync(cam: Vector2, rel: Vector2, here: bool) -> void:
	a = clampf((spec.reach[1] + FADE - rel.x) / FADE, 0.0, 1.0) if here else 0.0
	visible = a > 0.0
	if not visible: return
	modulate.a = a
	var at: Vector2 = rel.clamp(Vector2(spec.reach[0], spec.reach[2]), Vector2(spec.reach[1], spec.reach[3])) - area.v(spec.zero)
	for i in pics.size():
		var l: Dictionary = spec.layers[i]
		var p: Vector2 = area.v(l.at) - (at * area.v(l.speed)).round()
		if pics[i].region_enabled: p.x = -fposmod(-p.x, pics[i].texture.get_width())
		pics[i].position = cam + p
