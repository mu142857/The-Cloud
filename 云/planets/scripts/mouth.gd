extends Control
## 钻洞换地方（只有新画面）：她蜷起来钻进洞，画面照着洞口的样子收黑，中间不到一口气里看得见她的影子和一线水光，那头照着那边的洞口张开。
## main.travel 建一个，放完自己删。哪几个路口、洞口多大、出来往里站多远，写在 data/doors.json 的 mouths；没写的路口照旧蒙一层土色。
const SHADER := preload("res://planets/scripts/mouth.gdshader")
const RIM := preload("res://planets/scripts/mouth_rim.gdshader")
const IN := 0.62                    # 钻进去、收黑
const DARK := 0.08                  # 全黑
const OUT := 0.74                   # 张开
const FREE := 0.4                   # 张开多久以后她就能走
const GLEAM := [[2, -20, 9, Color8(112, 92, 70)], [2, 4, 14, Color8(168, 142, 110)], [4, -8, 10, Color8(84, 66, 52)], [5, 14, 7, Color8(112, 92, 70)]]      # 水光：[脚下几行, 偏几列, 多长, 颜色]

var main: Node
var gate: Dictionary
var here: Dictionary
var there: Dictionary
var t := 0.0
var _moved := false
var _let := false
var _far := 300.0
var _out := Vector2.ZERO               # 那一头她站哪儿
var _rim := ColorRect.new()            # 黑边上那两档暖褐
var _veil := ColorRect.new()
var _over := Control.new()

## 这个路口两头的洞口都写了没有。图没装进来以前一律当没有
static func pair(m: Node, g: Dictionary) -> Array:
	if not m.newlook or m.area.town == null or m.area.town.door == null: return []
	var all: Dictionary = m.area.town.door.book.get("mouths", {})
	var a := str(g.at).replace("@e", "").replace("@w", "")
	var b := str(g.goal).replace("@e", "").replace("@w", "")
	return [all[a], all[b]] if all.has(a) and all.has(b) else []

func start(m: Node, g: Dictionary, two: Array) -> void:
	main = m
	gate = g
	name = "Mouth"
	here = two[0]
	there = two[1]
	size = Vector2(480, 270)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	process_physics_priority = 50          # 等主角这一帧走完再摆姿势
	for c in [_rim, _veil, _over]:
		c.size = size
		c.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(c)
	_veil.material = ShaderMaterial.new()
	_veil.material.shader = SHADER
	_rim.material = ShaderMaterial.new()
	_rim.material.shader = RIM
	_over.draw.connect(_draw_over)
	_push(gate.pos, here, 900.0)

static func _ease(x: float, a: float, b: float, much: float) -> float:
	var k := clampf((x - a) / (b - a), 0.0, 1.0)
	return lerpf(k, smoothstep(0.0, 1.0, k), much)

func _both(key: String, v: Variant) -> void:
	for c in [_rim, _veil]: c.material.set_shader_parameter(key, v)

## 洞口在屏幕上的哪儿
func _push(at: Vector2, m: Dictionary, reach: float) -> void:
	_both("reach", reach)
	var p: Vector2 = (at + Vector2(m.arch[0], m.arch[1]) - main.area.origin).round()
	_both("arch", Vector4(p.x, p.y, m.arch[2], m.arch[3]))
	_far = 0.0                          # 离画面最远的那个角多远：洞口靠着屏幕边的时候，黑要从更远的地方收过来
	for c in [Vector2.ZERO, Vector2(480, 0), Vector2(0, 270), Vector2(480, 270)]: _far = maxf(_far, p.distance_to(c))

func _physics_process(dt: float) -> void:
	t += dt
	var p: CharacterBody2D = main.player
	if t < IN:
		p.position.x = move_toward(p.position.x, gate.pos.x + float(here.arch[0]), 90.0 * dt)
		var k := smoothstep(0.0, 1.0, (t - 0.22) / 0.32)
		_pose(0 if t < 0.06 else 1 if t < 0.14 else 2 if t < 0.24 else 3, Color(1.0 - k * 0.66, 1.0 - k * 0.74, 1.0 - k * 0.74))
	elif not _moved:
		_moved = true
		var inward := Vector2(there.land[0], there.land[1])
		_out = gate.to + inward
		if inward.x != 0.0: p.facing = signi(int(inward.x))
		main.land(gate, inward)
		_pose(3, Color(0.3, 0.22, 0.22))
	elif t < IN + DARK: _pose(3, Color(0.3, 0.22, 0.22))
	else:
		var u := t - IN - DARK
		var k := 1.0 - smoothstep(0.0, 1.0, u / 0.4)
		if u < FREE: _pose(3 if u < 0.18 else 2 if u < 0.28 else 1, Color(1.0 - k * 0.7, 1.0 - k * 0.78, 1.0 - k * 0.78))
		elif not _let:
			_let = true
			_pose(-1, Color.WHITE)
			main.landed()

func _process(_dt: float) -> void:
	if t < IN: _push(gate.pos, here, 900.0 if t < 0.03 else -19.0 + maxf(300.0, _far + 25.0) * (1.0 - _ease(t, 0.02, 0.6, 0.4)))
	elif t < IN + DARK: _both("reach", -400.0)
	else:
		var u := t - IN - DARK
		_push(_out, {"arch": [0, 0, there.arch[2], there.arch[3]]}, -12.0 + maxf(430.0, _far + 30.0) * pow(_ease(u, -0.04, OUT, 0.3), 1.6))
		if u >= OUT:
			queue_free()
	_over.queue_redraw()

## 黑里头：水光，和她的影子（她在世界里，被黑盖住了，这里照着再画一次）
func _draw_over() -> void:
	var u := t - IN - DARK
	var wet := smoothstep(0.0, 1.0, (t - 0.38) / 0.2) if t < IN + DARK else 1.0 - smoothstep(0.0, 1.0, u / 0.2)
	var at: Vector2 = (main.player.feet() - main.area.origin).round()
	if here.get("wet", false) or there.get("wet", false):
		for g in GLEAM: _over.draw_rect(Rect2(at + Vector2(g[1], g[0]), Vector2(g[2], 1)), Color(g[3], wet * 0.8))
	var s: Variant = main.player.look.get("_spr")
	if t < IN or u >= 0.0 or not s is Sprite2D or s.texture == null: return
	var from: Rect2 = s.region_rect if s.region_enabled else Rect2(Vector2.ZERO, s.texture.get_size())
	var to := Rect2(at + s.position, from.size)
	if s.flip_h: to.size.x = -to.size.x
	_over.draw_texture_rect_region(s.texture, to, from, Color(0.26, 0.2, 0.2))

## i 缩到第几格，-1 = 还原。大衣版只看缩没缩：洞口多高就弯到多高，和房门一样（door.gd）
func _pose(i: int, tint: Color) -> void:
	var look: Node2D = main.player.look
	if look == null: return
	look.modulate = tint
	if look.has_method("door_pose") and look.door_pose("" if i < 0 else "fold", 1.0, maxi(i, 0), 64.0, 999.0 if i <= 0 else float((there if _moved else here).arch[3])): return
	if i > 0 and look.has_method("_play") and look.get("_anims") is Dictionary and look._anims.has("curl"): look._play("curl", i)
