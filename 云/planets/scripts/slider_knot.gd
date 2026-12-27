extends Node2D
## 滑子绳上的疙瘩，和老吊桥上头那根粗绳。slider.gd 建，挂在区域底下，坐标和它一样。
## 滑子到疙瘩跟前撞停：疙瘩被顶扁、弹回来，咔的一声。图是 绳结.png（横排 3 格：平时、顶扁、弹回来；照从左边撞画的，从右边撞的翻过来），没有图就不画。
## 粗绳.png 是从葡萄桥那根上裁下来的一段（沟口_12_前景近 的 2～392 列，已经拉平），一段接一段铺，中间照滑子压弯。

const PIC := "res://planets/art/newlook/slider/绳结.png"
const HERS := "res://planets/art/newlook/slider/绳结_她打的.png"      # 老吊桥西头那个是她自己打的
const ROPE := "res://planets/art/newlook/slider/粗绳.png"
const SOUND := "res://planets/audio/sfx/slider_knock.wav"
const THICK := 5
const NEAR := 160.0                    # 这么近是满的，再远慢慢小
const FAR := 620.0
const HEART := Vector2(14, 10)         # 绳子中线从每格的这一点穿过去

var slider: Node2D
var _tex: Texture2D
var _rope: Texture2D
var _voice: AudioStreamPlayer
var _hit: Array[float] = [-1.0, -1.0]                  # 西头、东头的疙瘩：被撞了几秒，-1 = 没在动

func build(s: Node2D) -> void:
	slider = s
	name = str(s.name) + "_knot"
	position = s.base
	z_index = int(s.area.chen_z) - 1 if s.high else int(s.area.stream.z_of["最前"])      # 老吊桥那根从她身后过
	material = CanvasItemMaterial.new()                          # 自己带一份材质，air.gd 就不来染它
	var pic: String = HERS if s.high and ResourceLoader.exists(HERS) else PIC
	if ResourceLoader.exists(pic): _tex = load(pic)
	if s.high and ResourceLoader.exists(ROPE): _rope = load(ROPE)
	if DisplayServer.get_name() != "headless" and ResourceLoader.exists(SOUND):
		_voice = AudioStreamPlayer.new()
		_voice.stream = load(SOUND)
		add_child(_voice)

## 撞上了：side 0 西头，1 东头
func knock(side: int) -> void:
	_hit[side] = 0.0
	if _voice == null or not slider.gou.root.visible: return
	var far: float = slider.main.player.position.distance_to(position + slider.at)
	if far > FAR: return
	_voice.volume_db = lerpf(-5.0, -24.0, clampf((far - NEAR) / (FAR - NEAR), 0.0, 1.0))
	_voice.pitch_scale = 0.97 if side == 0 else 1.03
	_voice.play()

func _process(dt: float) -> void:
	for i: int in 2: if _hit[i] >= 0.0: _hit[i] = _hit[i] + dt if _hit[i] < 0.6 else -1.0
	visible = slider.gou.root.visible and slider.rope_there() > 0.0
	if not visible: return
	modulate = slider._night()
	modulate.a = slider.rope_there()
	queue_redraw()

func _draw() -> void:
	var cam: Vector2 = slider.area.origin - position
	if slider.high: _draw_rope(floori(cam.x) - 2, floori(cam.x) + 482, cam.y)
	if _tex == null: return
	var size: Vector2 = Vector2(_tex.get_width() / 3.0, _tex.get_height())
	for side: int in 2:
		var x: float = slider.knot_x(side)
		if is_inf(x) or absf(x - cam.x - 240.0) > 270.0: continue
		var i: int = 0 if _hit[side] < 0.0 else int(_hit[side] / 0.1)
		var col: int = [0, 1, 2, 2, 0, 2][mini(i, 5)] if _hit[side] >= 0.0 else 0
		var mid: Vector2 = Vector2(roundf(x), slider.rope_top(x) + 2.0 + roundf(slider.press(x)))
		draw_set_transform(mid, 0.0, Vector2(1.0 if side == 1 else -1.0, 1.0))
		draw_texture_rect_region(_tex, Rect2(-HEART, size), Rect2(Vector2(col * size.x, 0.0), size))
		draw_set_transform(Vector2.ZERO)

## 高低一样的几列并成一条画
func _draw_rope(a: int, b: int, top: float) -> void:
	if _rope == null or top > slider.rope_top(1830.0) + 40.0 or top + 270.0 < slider.rope_top(1000.0) - 10.0: return
	b = mini(b, int(slider.rule.rope.b[0]))
	var wide: int = _rope.get_width()
	var x: int = a
	while x < b:
		var u: int = posmod(x, wide)
		var y: int = _row(x)
		var n: int = 1
		while x + n < b and u + n < wide and _row(x + n) == y: n += 1
		draw_texture_rect_region(_rope, Rect2(x, y, n, THICK), Rect2(u, 0, n, THICK))
		x += n

func _row(x: int) -> int:
	return roundi(slider.rope_top(x) + slider.shiver(x)) + slider.press(x)
