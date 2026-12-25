extends ColorRect
## 进屋以后屋外压暗，屋里是整屏唯一亮的地方。只有新画面有，air.gd 建一个。镜头往屋子中心收在 town.gd 的 lean()。
## 做法：最上面盖一张一屏大的片（indoor.gdshader，只乘颜色），屋里那块照「室内」那张图空出来。全用已经读好的图，一屏只多画一遍。
## 压几成只看各栋房子的 dim（town.gd、door.gd，比前墙让开稍微早一点、慢一点），自己不记时间：半路折返、上屋顶、从一栋走进另一栋都不会跳。

const SHADER := preload("res://scripts/indoor.gdshader")
const VIEW := Vector2(480, 270)
const DARK := Vector3(0.27, 0.2, 0.155)        # 屋外乘什么：两成多，偏暖褐
const DUSK := Vector3(0.34, 0.255, 0.2)        # 傍晚屋外本来就暗，少压一点，轮廓还认得出
const SOFT := {"sand_qu_x2/tao": 0.55, "sand_lg_an/quan": 0.6, "sand_yaopo/yao": 0.8}      # 外头本来就黑的地底下，只压几成
const SEEN := 2.2                              # 屋外的警察提亮几倍再压：她躲在屋里，要看得出他走到哪了
const MARKS := 1.8                             # 他的视线和头上的记号提亮几倍

var air: Node
var _touched: Array = []                       # 改过颜色的人，亮回来以后还原。里头可能有已经下场的，所以不写类型
var _warm := false                             # 头一帧先按「一点不压」画一遍，着色器编好了，第一次进屋才不会卡一下

func _init() -> void:
	size = VIEW
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	z_index = 4000                             # 世界里最上面，界面在 CanvasLayer 上，不归它管
	var m := ShaderMaterial.new()
	m.shader = SHADER
	material = m
	process_priority = 91                      # 等人和镜头都走完这一帧
	hide()

func _process(_dt: float) -> void:
	var area: Node2D = air.main.area
	var open: Array[Dictionary] = []
	if air.on and area != null and area.town != null: open = area.town.opened(area.origin + VIEW * 0.5)
	var sum := 0.0
	for h in open: sum += h.dim
	if sum <= 0.0:
		if not _warm and air.on:
			_warm = true
			position = area.origin
			show()
		elif visible:
			hide()
			_restore()
		return
	show()
	position = area.origin
	var soft := 0.0
	for h in open: soft += h.dim / sum * float(SOFT.get(area.town.real(str(h.spec.id)), 1.0))
	var much := smoothstep(0.0, 1.0, minf(sum, 1.0)) * soft
	var dark := DARK.lerp(DUSK, air.dusk())
	_push("much", much)
	_push("dark", dark)
	var tails: Array[String] = ["_a", "_b"]
	for i in 2: _push("lit" + tails[i], 0.0)
	for i in mini(open.size(), 2):
		var h: Dictionary = open[i]
		if h.room == null: continue
		var wall: Sprite2D = h.body if h.body != null else h.front if h.front != null else h.room
		var s: Vector2 = h.room.texture.get_size()
		_push("room" + tails[i], h.room.texture)
		_push("body" + tails[i], wall.texture)
		_push("box" + tails[i], Vector4(h.room.position.x, h.room.position.y, s.x, s.y))
		_push("lit" + tails[i], smoothstep(0.0, 1.0, h.dim / sum))
	_her(air.main.player.look)
	_people(area, open, much, Color(dark.x, dark.y, dark.z))

## 她不跟着暗：片在她自己的轮廓上空出来。在屋里本来就空着，这是给出门、上屋顶那不到半秒的。变成东西的时候画的是 _fake
func _her(look: Node2D) -> void:
	if look.scale != Vector2.ONE:                 # 正挤在门洞里（door.gd），本来就在屋子那一块里头
		_push("me_box", Vector4())
		return
	var s: Variant = look.get("_spr")
	var fake: Variant = look.get("_fake")
	if s is Sprite2D and not s.visible and fake is Sprite2D and fake.visible: s = fake
	if not s is Sprite2D or not s.is_visible_in_tree() or s.texture == null or s.centered:
		_push("me_box", Vector4())
		return
	var from: Rect2 = s.region_rect if s.region_enabled else Rect2(Vector2.ZERO, s.texture.get_size())
	var at: Vector2 = (s.global_position + s.offset).round()
	_push("me", s.texture)
	_push("me_box", Vector4(at.x, at.y, from.size.x, from.size.y))
	_push("me_from", from.position)
	_push("me_flip", 1.0 if s.flip_h else 0.0)

## 屋外的人。从开着的屋子跟前走过时，他在空出来的那块里，片压不到他，就自己压到和外头一样暗，不会像站在屋里
func _people(area: Node2D, open: Array[Dictionary], much: float, dark: Color) -> void:
	_restore()
	var outside: int = area.chen_z - int(area.town.Z.player) + int(area.town.Z.out_folk)
	for group in [air.main.patrols, air.main.residents]:
		var police: bool = is_same(group, air.main.patrols)
		for n in group:
			if not is_instance_valid(n) or n.look == null or n.z_index != outside: continue
			var over := 0.0
			for h in open:
				var r: Rect2 = area.town.span(h)
				if n.position.y > r.position.y and n.position.y < r.end.y + 12.0:
					over = maxf(over, smoothstep(-8.0, 8.0, minf(n.position.x - r.position.x, r.end.x - n.position.x)) * minf(h.dim, 1.0))
			if not police and over <= 0.0: continue
			var gain := Color(SEEN, SEEN, SEEN) if police else Color.WHITE
			var c := Color.WHITE.lerp(gain.lerp(gain * dark, over), much)
			n.look.modulate = Color(c.r, c.g, c.b, 1.0)
			if police: n.self_modulate = Color.WHITE.lerp(Color(MARKS, MARKS, MARKS), much * (1.0 - over))
			_touched.append(n)

func _restore() -> void:
	for n: Variant in _touched:
		if not is_instance_valid(n): continue
		n.look.modulate = Color.WHITE
		n.self_modulate = Color.WHITE
	_touched.clear()

func _push(key: String, v: Variant) -> void:
	(material as ShaderMaterial).set_shader_parameter(key, v)
