extends Node2D
## 火盆（brazier.gd）的光落在哪：飞船、沙地各叠一层亮（fire_cast.gdshader），主角和街上的人由 sun.gd 的 by_fire() 接过去。
## 火小只有盆边一圈，烧满了才爬上船尾和船门；飞船和船前的土是单独两张图（跨块的大图），光挂在那两张身上，船抖它跟着挪。白天淡，傍晚浓；一明一暗、扔东西跳一下都跟着火苗。air.gd 进区域时建，没有火盆就不建。

const SHADER := preload("res://planets/scripts/fire_cast.gdshader")
const BEAT := 0.1
const NEAR := 26.0                       # 火最小的时候照多远
const FAR := 96.0                        # 烧满的时候
const MOST := 118.0                      # 刚扔进去跳起来，最多到这儿

var air: Node
var pot: Node2D
const SHIP := ["飞船", "船前的土"]         # sand_jing.json 里那两张图的名字

var _on := {}                            # 层名 → {node, tex, at}
var _ship := {}                          # 图名 → 挂在那张图身上的光，图放掉的时候一起没
var _left := 0.0
var _was := false

func _ready() -> void:
	z_as_relative = false
	for n: String in ["main", "lower"]:
		var c := _light(n == "main")
		c.z_as_relative = false
		c.z_index = int(air.main.area.stream.z_of[n]) + 1      # 层和层隔 10。air 在 area 前面，同一层会画到图底下
		c.draw.connect(_draw_on.bind(n))
		add_child(c)
		_on[n] = {"node": c, "tex": null, "at": Vector2.ZERO}

func _light(ground: bool) -> Node2D:
	var c := Node2D.new()
	c.material = ShaderMaterial.new()
	c.material.shader = SHADER
	c.material.set_shader_parameter("ground", ground)
	return c

func _process(dt: float) -> void:
	_left -= dt
	if _left > 0.0: return
	_left = BEAT
	var see: bool = is_instance_valid(pot) and pot.visible and air.on
	visible = see
	for n: String in _ship: if is_instance_valid(_ship[n]): _ship[n].visible = see
	if not see:
		if _was and air.sun: air.sun.by_fire(Vector4())
		_was = false
		return
	_was = true
	var g: Array = pot.glow()
	var low: float = pot.rule.low
	var u: float = (pot.tall() - low) / (float(pot.rule.most) - low)
	var fire := Vector4(g[0].x, g[0].y, clampf(lerpf(NEAR, FAR, u), NEAR, MOST), minf(float(g[2]) * (1.0 + 0.015 * float(pot._jump)), 1.15))
	_find()
	for n: String in _on:
		_on[n].node.material.set_shader_parameter("fire", fire)
		_on[n].node.queue_redraw()
	_on_ship(fire)
	if air.sun: air.sun.by_fire(fire)

## 这会儿盆底下那一块正用着的两张图。没读进来就不画
func _find() -> void:
	for n: String in _on: _on[n].tex = null
	for b: Dictionary in air.main.area.stream.blocks:
		if not b.rect.has_point(pot.foot): continue
		for s: Dictionary in b.sprites:
			var n := str(s.path).get_file().get_basename()
			if _on.has(n) and is_instance_valid(s.node):
				_on[n].tex = s.node.texture
				_on[n].at = s.node.global_position

## 飞船、船前的土：光是那张图的孩子，紧跟着它画，船前的土照样挡在船的光前头
func _on_ship(fire: Vector4) -> void:
	for w: Dictionary in air.main.area.stream.wides:
		var n := str(w.spec.pic).get_file().get_basename()
		if not n in SHIP or w.node == null or not is_instance_valid(w.node): continue
		var c: Node2D = _ship[n] if is_instance_valid(_ship.get(n)) else null
		if c == null or c.get_parent() != w.node:
			c = _light(false)
			c.draw.connect(_draw_ship.bind(c, w.node))
			w.node.add_child(c)
			_ship[n] = c
		var at: Vector2 = w.node.global_position
		c.material.set_shader_parameter("fire", Vector4(fire.x - at.x, fire.y - at.y, fire.z, fire.w))
		c.queue_redraw()

func _draw_ship(c: Node2D, on: Sprite2D) -> void: if on.texture: c.draw_texture(on.texture, Vector2.ZERO)

func _draw_on(n: String) -> void:
	var q: Dictionary = _on[n]
	if q.tex == null: return
	var part := Rect2(pot.mouth - q.at - Vector2(150, 150), Vector2(300, 300)).intersection(Rect2(Vector2.ZERO, q.tex.get_size()))
	part = Rect2(part.position.floor(), part.size.floor())
	if part.has_area(): q.node.draw_texture_rect_region(q.tex, Rect2(q.at + part.position, part.size), part)
