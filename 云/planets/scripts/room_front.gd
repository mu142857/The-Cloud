extends Node2D
## 进屋以后，屏幕边上那一件大前景：这家人自己的东西（锔到一半的大缸、拉糖的桩子……），一间一件。
## 摆法在 art/jing/屋里/位置.json，图在同一夹。只在屋里有，外头看不见，所以不能放进 sand_jing.json 的最前那两层。
## 怎么进怎么出：一直是实的，不用透明。先是和外头一样黑的影子，从屏幕边上滑进来，停稳了再亮。出门倒着走。
## 街上原来那些前景不归它管：带 solid 的，stream.gd 在她进屋那一下就收走了。
## 只看 h.dim（镜头那个钟），自己不记时间：半路折返、从一栋走进另一栋都不会跳。

const DIR := "res://planets/art/jing/屋里/"
const VIEW := Vector2(480, 270)
const SLIDE := Vector2(0.5, 0.95)              # dim 从几成到几成，滑到位。再早她还在门洞里，会抢门
const LIGHT := Vector2(0.8, 1.0)               # dim 从几成到几成，从影子亮到该有的亮度

var air: Node
var _spec := {}                                # 哪栋 → 位置.json 里那一条
var _pics := {}                                 # 哪栋 → 图
var _shown := {}                               # 哪栋 → 正画着的 Sprite2D

func _init() -> void:
	z_index = 4001                             # 盖在压暗的那张片（indoor.gd，4000）上头
	process_priority = 92                      # 等那张片（91）算完这一帧的黑
	for q: Dictionary in JSON.parse_string(FileAccess.get_file_as_string(DIR + "位置.json"))["件"]: _spec[q["house"]] = q

func _process(_dt: float) -> void:
	var area: Node2D = air.main.area
	var live := {}
	if air.on and air.shade_out != null and air.shade_out.visible and area != null and area.town != null:
		for h: Dictionary in area.town.opened(area.origin + VIEW * 0.5):
			var id: String = area.town.real(str(h.spec.id))
			if _spec.has(id) and _put(id, h, area): live[id] = true
	for id: String in _shown.keys():
		if live.has(id): continue
		_shown[id].queue_free()
		_shown.erase(id)

## 摆好这一件。还全在屏幕外头就不画，返回 false。图在她刚进门、它还没露头的时候就读好
func _put(id: String, h: Dictionary, area: Node2D) -> bool:
	var q: Dictionary = _spec[id]
	if not _pics.has(id):
		_pics[id] = load(DIR + str(q["图"]))
	var came := smoothstep(SLIDE.x, SLIDE.y, h.dim)
	if came <= 0.0: return false
	var mid: float = area.town.span(h).get_center().x - VIEW.x * 0.5      # 镜头正对屋子正中时的横位。绕一圈的副本跟着自己那栋走
	var cam: Vector2 = area.origin
	var at := Vector2(mid + float(q.at[0]) - float(q.ref) - cam.x - (cam.x - mid) * (float(q.speed) - 1.0), float(q.at[1]) - cam.y).round()
	var box := Rect2(at.x + float(q["框"][0]), at.y + float(q["框"][1]), float(q["框"][2]) - float(q["框"][0]), float(q["框"][3]) - float(q["框"][1]))      # 图里真有东西的那一块
	var away := Vector2.ZERO                   # 刚好退出屏幕要挪多少
	match str(q["从"]):
		"上": away.y = minf(-box.end.y, 0.0)
		"左": away.x = minf(-box.end.x, 0.0)
		_: away.x = maxf(VIEW.x - box.position.x, 0.0)
	var spr: Sprite2D = _shown.get(id)
	if spr == null:
		spr = Sprite2D.new()
		spr.centered = false
		spr.texture = _pics[id]
		add_child(spr)
		_shown[id] = spr
	spr.position = cam + at + (away * (1.0 - came)).round()
	var veil: ShaderMaterial = air.shade_out.material
	var dark: Vector3 = veil.get_shader_parameter("dark")
	var black := Color.WHITE.lerp(Color(dark.x, dark.y, dark.z), float(veil.get_shader_parameter("much")))      # 和外头这一刻一样黑
	var eve: Array = q["晚色"]
	spr.modulate = black.lerp(Color.WHITE, smoothstep(LIGHT.x, LIGHT.y, h.dim)) * Color.WHITE.lerp(Color(eve[0], eve[1], eve[2]), air.dusk())
	return true
