extends ColorRect
## 进屋以后屋外压暗，屋里是整屏唯一亮的地方。只有新画面有，air.gd 建一个。镜头往屋子中心收在 town.gd 的 lean()。
## 做法：最上面盖一张一屏大的片（indoor.gdshader，只乘颜色），屋里那块照「室内」那张图空出来。全用已经读好的图，一屏只多画一遍。
## 先后：按下去同一拍起步，外头先暗（dark_of），前墙再淡（door.gd 的 open），屋里的光最后稳（glow_of）。出来反过来：屋里先收，墙盖回来，外头最后亮。
## 两个数都只看 dim（镜头那个钟，进出都从按下去那一拍走起），自己不记时间：半路折返、上屋顶、从一栋走进另一栋都不会跳。
## 屋里那块亮也跟着墙走：墙还在的地方照样暗下去（gate、part，和 door_part.gdshaderinc 同一个算法）。

const SHADER := preload("res://planets/scripts/indoor.gdshader")
const DOOR := preload("res://planets/scripts/door.gd")
const ALL := Vector2(9, 100000)                # 墙全没了，多远都算
const VIEW := Vector2(480, 270)
const DARK := Vector3(0.27, 0.2, 0.155)        # 屋外乘什么：两成多，偏暖褐
const DUSK := Vector3(0.34, 0.255, 0.2)        # 傍晚屋外本来就暗，少压一点，轮廓还认得出
const LEAFY := Vector3(0.19, 0.24, 0.16)     # 凉沟：外头是浅绿的光，照上面那个褐色压，像换了地方。压成暗绿
const LEAFY_DUSK := Vector3(0.32, 0.28, 0.16)      # 傍晚外头是金黄的，压成暗橄榄黄，别一进屋变成绿
const SOFT := {"sand_qu_x2/tao": 0.55, "sand_lg_an/quan": 0.6, "sand_yaopo/yao": 0.8}      # 外头本来就黑的地底下，只压几成
const SEEN := 2.2                              # 屋外的警察提亮几倍再压：她躲在屋里，要看得出他走到哪了
const MARKS := 1.8                             # 他的视线和头上的记号提亮几倍

const LEAD := 0.72                             # dim 走到几成，外头暗够了（0.56 秒）。这三个数一起改，改完跑 云/tools/sand_town/沙漠房子/进出门.py --蹭
const LATE := 0.4                              # dim 走到几成，屋里的光才开始往上走
const HERS := 0.72                             # 她站在门口、四周暗下去的时候，她自己留几成亮。1 = 一点不暗，像剪下来贴上去的；进了屋跟着屋里那块亮走，不看它
const LOW := 0.55                              # 墙让开的时候屋里先有几成亮。再低，中间会黑一下

const THROUGH := {"sand_ji_x4/cha": Color(0.62, 0.5, 0.44)}      # 前墙上有挖透的大口子的屋子：门关着，从街上看得见里头的人，背着天光，压暗一档。墙让开几成就亮回来几成

var air: Node
var _touched: Array = []                       # 改过颜色的人，亮回来以后还原。里头可能有已经下场的，所以不写类型
var _dimmed: Array = []                        # 压过颜色的飞碟那几张画布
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

## 这栋叫屋外暗了几成。总比前墙早：墙没了几成，外头至少已经暗了几成
static func dark_of(h: Dictionary) -> float:
	return smoothstep(0.0, LEAD if h.has("way") else 1.0, minf(h.dim, 1.0))

## 屋里那块亮到几成。墙刚让开的时候先是半亮，墙没了才亮足
static func glow_of(h: Dictionary) -> float:
	return lerpf(LOW, 1.0, smoothstep(LATE, 1.0, minf(h.dim, 1.0))) if h.has("way") else 1.0

## 这栋跟前空出来的那块有几成亮：人和飞碟在那儿，片压不到，要自己压这么多。墙还在的时候片照样压着，再压就暗两遍
static func bare(h: Dictionary) -> float:
	return (float(h.shown) if h.has("way") else dark_of(h)) * glow_of(h)

func _process(_dt: float) -> void:
	var area: Node2D = air.main.area
	if air.on and area != null and area.town != null: _behind(area)
	var open: Array[Dictionary] = []
	if air.on and area != null and area.town != null: open = area.town.opened(area.origin + VIEW * 0.5)
	var sum := 0.0
	for h in open: sum += dark_of(h)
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
	var leafy := 0.0                           # 开着的屋子有几成在凉沟
	for h in open:
		var id := str(area.town.real(str(h.spec.id)))
		soft += dark_of(h) / sum * float(SOFT.get(id, 1.0))
		if id.begins_with("sand_lg_"): leafy += dark_of(h) / sum
	var much := minf(sum, 1.0) * soft
	var dark := DARK.lerp(DUSK, air.dusk()).lerp(LEAFY.lerp(LEAFY_DUSK, air.dusk()), leafy)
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
		_push("lit" + tails[i], smoothstep(0.0, 1.0, dark_of(h) / sum) * glow_of(h))
		var gate: Rect2 = h.way.from if h.has("way") else Rect2()
		_push("gate" + tails[i], Vector4(gate.position.x, gate.position.y, gate.end.x, gate.end.y))
		_push("part" + tails[i], Vector2(DOOR.front(h), DOOR.reach(h)) if h.has("way") and h.open < 1.0 else ALL)
	_her(air.main.player.look)
	_people(area, open, much, Color(dark.x, dark.y, dark.z))
	_drones(area, open, Color.WHITE.lerp(Color(dark.x, dark.y, dark.z), much))

## 她只跟着暗一点点（HERS）：片在她自己的轮廓上空出来。在屋里本来就空着，这是给出门、上屋顶那不到半秒的。变成东西的时候画的是 _fake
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
	_push("me_lit", HERS)
	_push("me_box", Vector4(at.x, at.y, from.size.x, from.size.y))
	_push("me_from", from.position)
	_push("me_flip", 1.0 if s.flip_h else 0.0)

## 挖透的口子后头的人（THROUGH）。还是屋里那一个，只调亮暗，所以进门的时候动作接着走，不会跳
func _behind(area: Node2D) -> void:
	for n: Variant in air.main.residents:
		if not is_instance_valid(n) or n.look == null: continue
		var id := str(n.spec.get("house", ""))
		if id == "" or not area.town.houses.has(id) or not THROUGH.has(area.town.real(id)): continue
		var h: Dictionary = area.town.houses[id]
		n.look.modulate = THROUGH[area.town.real(id)].lerp(Color.WHITE, float(h.shown) if h.has("way") else smoothstep(0.0, 1.0, h.open))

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
					over = maxf(over, smoothstep(-8.0, 8.0, minf(n.position.x - r.position.x, r.end.x - n.position.x)) * bare(h))
			if not police and over <= 0.0: continue
			var gain := Color(SEEN, SEEN, SEEN) if police else Color.WHITE
			var c := Color.WHITE.lerp(gain.lerp(gain * dark, over), much)
			n.look.modulate = Color(c.r, c.g, c.b, 1.0)
			if police: n.self_modulate = Color.WHITE.lerp(Color(MARKS, MARKS, MARKS), much * (1.0 - over))
			_touched.append(n)

## 飞碟从开着的屋子跟前飞过：它在街上，机身和灯柱也压到和外头一样暗。眼睛不压，看得出它在哪
func _drones(area: Node2D, open: Array[Dictionary], dark: Color) -> void:
	for d: Variant in air.main.people.law.drones:
		if not is_instance_valid(d) or not d.visible: continue
		var over := Vector2.ZERO                  # 机身、灯柱
		for h in open:
			var r: Rect2 = area.town.span(h)
			if d.eye.y > r.end.y: continue
			var k: float = smoothstep(-8.0, 8.0, minf(d.eye.x - r.position.x, r.end.x - d.eye.x)) * bare(h)
			over.y = maxf(over.y, k)
			if d.eye.y > r.position.y: over.x = maxf(over.x, k)
		if over == Vector2.ZERO: continue
		for n: CanvasItem in [d._hull, d._wire, d._loose, d._chain, d._claw]: n.self_modulate = Color.WHITE.lerp(dark, over.x)
		d._beam.self_modulate = Color.WHITE.lerp(dark, over.y)
		_dimmed.append_array([d._hull, d._wire, d._loose, d._chain, d._claw, d._beam])

func _restore() -> void:
	for n: Variant in _dimmed: if is_instance_valid(n): n.self_modulate = Color.WHITE
	_dimmed.clear()
	for n: Variant in _touched:
		if not is_instance_valid(n): continue
		n.look.modulate = Color.WHITE
		n.self_modulate = Color.WHITE
	_touched.clear()

func _push(key: String, v: Variant) -> void:
	(material as ShaderMaterial).set_shader_parameter(key, v)
