class_name KeyTag
extends Control
## 「E  出站」这种提示牌，2026-12-30。作者：「选项全都在屏幕中下的一个位置，而不是可选东西的下面」「显示E 出站的也不太好，你可以优化一下美术」。
## 牌子挂在那样东西的正下方，上沿的小尖指着它：under(东西在屏幕上的 x, 脚下那条线)。
## 不属于哪样东西的（按住空格快进）放中间，没有尖：rest(y)。指路的贴着屏幕边：edge(-1 或 1, y)。
## 字还是原来的写法：两个以上空格分段，单独的 E、←、→、↑、↓ 自动画成按键，按下去键会沉一格。
## 砂岩星和金融街的牌子是 interaction_focus.gd 摆的，框和按键也从这里拿：plate()、cap()。

const TALL := 19
const KEYS := {"E": [KEY_E], "F": [KEY_F], "B": [KEY_B], "←": [KEY_LEFT, KEY_A], "→": [KEY_RIGHT, KEY_D], "↑": [KEY_UP, KEY_W], "↓": [KEY_DOWN, KEY_S]}
## 箭头自己点：字体里的箭头 11 格高，键帽里放不下。
const ARROW := ["...#...", "..###..", ".#####.", "#######", "..###..", "..###..", "..###.."]
const NIGHT := {
	"bg": Color("#141c2cf2"), "sheen": Color("#26344cf2"), "low": Color("#0d131ff2"),
	"rim": Color("#b07a42"), "rim_top": Color("#e2b069"), "rim_low": Color("#70482c"),
	"ink": Color("#ffe6b8"), "face": Color("#eec784"), "face_top": Color("#fff0c6"), "side": Color("#a06a3a"), "key": Color("#2b1d24"),
}
## 砂岩星：底色和字色还是原来那套深紫和米白，只换框和键。
const DUSK := {
	"bg": Color("#191828ee"), "sheen": Color("#322a3eee"), "low": Color("#12111eee"),
	"rim": Color("#a4684a"), "rim_top": Color("#d99a62"), "rim_low": Color("#693f3c"),
	"ink": Color("#f6e3c7"), "face": Color("#ffd486"), "face_top": Color("#fff0be"), "side": Color("#ad7046"), "key": Color("#352132"),
}

static var _plates := {}

var look: Dictionary = NIGHT
var text := "":
	set(words):
		if words == text:
			return
		text = words
		_read()
var _parts: Array[Dictionary] = []
var _tip := -1                        # 小尖在牌子里哪一格，-1 = 没有
var _in := 0.0                        # 冒出来：0 到 1
var _down := ""


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	visibility_changed.connect(func() -> void: _in = 0.0)


func _read() -> void:
	_parts.clear()
	var chunk := 0
	for piece: String in text.split("  ", false):
		var run := PackedStringArray()
		for word: String in piece.strip_edges().split(" ", false):
			if KEYS.has(word):
				_put(" ".join(run), false, chunk)
				run.clear()
				_put(word, true, chunk)
			else:
				run.append(word)
		_put(" ".join(run), false, chunk)
		chunk += 1
	var right := 0.0 if _parts.is_empty() else float(_parts[-1].end) + (5.0 if _parts[-1].key else 7.0)
	size = Vector2(right, TALL)
	queue_redraw()


## 键和字挨着空 5 格，两个键挨着空 2 格，换一段空 10 格。
func _put(s: String, key: bool, chunk: int) -> void:
	if s == "":
		return
	var x := 5.0 if key else 7.0
	if not _parts.is_empty():
		var last: Dictionary = _parts[-1]
		x = last.end + (2.0 if key and last.key and chunk == last.chunk else 5.0 if last.key != key and (last.key or chunk == last.chunk) else 10.0)
	var wide := cap_width(s) if key else ceilf(UITheme.font().get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x)
	_parts.append({"key": key, "s": s, "x": x, "end": x + wide, "chunk": chunk})


## 挂在东西正下方。东西靠边时牌子留在屏幕里，小尖还指着它。
func under(x: float, line: float) -> void:
	position = Vector2(clampf(roundf(x - size.x * 0.5), 6.0, maxf(6.0, 474.0 - size.x)), minf(line + 7.0, 268.0 - TALL)).round()
	_point(clampi(roundi(x - position.x), 6, int(size.x) - 7))


func rest(y: float) -> void:
	position = Vector2(roundf(240.0 - size.x * 0.5), y)
	_point(-1)


func edge(side: int, y: float) -> void:
	position = Vector2(6.0 if side < 0 else 474.0 - size.x, y)
	_point(-1)


func _point(at: int) -> void:
	if at != _tip:
		_tip = at
		queue_redraw()


func _process(delta: float) -> void:
	if not visible:
		return
	if _in < 1.0:
		_in = minf(1.0, _in + delta * 7.0)
		self_modulate.a = _in
		queue_redraw()
	var held := ""
	for part: Dictionary in _parts:
		if part.key and KEYS[part.s].any(func(k: Key) -> bool: return Input.is_physical_key_pressed(k)):
			held += part.s
	if held != _down:
		_down = held
		queue_redraw()


func _draw() -> void:
	if _parts.is_empty():
		return
	var up := Vector2(0, roundf(3.0 * (1.0 - _in) * (1.0 - _in)))      # 从下面三格浮上来
	draw_style_box(plate(look), Rect2(up, size))
	if _tip >= 0:
		notch(self, up + Vector2(_tip, 0), look)
	var font := UITheme.font()
	# 汉字比字母高三格，各按自己的高矮放在正中
	var base := up.y + (14.0 if UITheme.has_han(text) else 13.0)
	for part: Dictionary in _parts:
		if part.key:
			cap(self, up + Vector2(part.x, 3), part.s, look, part.s in _down)
		else:
			draw_string(font, Vector2(part.x, base), part.s, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, look.ink)


# ---------------------------------------------------------------- 框、小尖、键帽

## E 六格宽，箭头七格宽，键帽跟着差一格，字母才在正中。
static func cap_width(key: String) -> float:
	return 13.0 if key in ["←", "→", "↑", "↓", "B"] else 12.0


## 深底、铜边：上沿亮、下沿暗，四个角缺一格。九宫格，拉多长都行。
static func plate(ink: Dictionary, pad := Vector4.ZERO) -> StyleBoxTexture:
	var id := [ink.bg, pad]
	if _plates.has(id):
		return _plates[id]
	var img := Image.create(9, TALL, false, Image.FORMAT_RGBA8)
	img.fill(ink.bg)
	for x in 9:
		img.set_pixel(x, 0, ink.rim_top)
		img.set_pixel(x, 1, ink.sheen)
		img.set_pixel(x, TALL - 2, ink.low)
		img.set_pixel(x, TALL - 1, ink.rim_low)
	for y in range(1, TALL - 1):
		img.set_pixel(0, y, ink.rim)
		img.set_pixel(8, y, ink.rim)
	for x: int in [0, 8]:
		for y: int in [0, TALL - 1]:
			img.set_pixel(x, y, Color(0, 0, 0, 0))
		img.set_pixel(1 if x == 0 else 7, 1, ink.rim)
		img.set_pixel(1 if x == 0 else 7, TALL - 2, ink.rim_low)
	var box := StyleBoxTexture.new()
	box.texture = ImageTexture.create_from_image(img)
	box.set_texture_margin_all(3)
	box.content_margin_left = pad.x
	box.content_margin_top = pad.y
	box.content_margin_right = pad.z
	box.content_margin_bottom = pad.w
	_plates[id] = box
	return box


## 上沿的小尖。at 是上沿那一行。
static func notch(on: CanvasItem, at: Vector2, ink: Dictionary) -> void:
	for i in 4:
		var half := 3 - i
		var y := at.y - i
		on.draw_rect(Rect2(at.x - half, y, half * 2 + 1, 1), Color(ink.sheen, 1.0))
		on.draw_rect(Rect2(at.x - half, y, 1, 1), ink.rim_top)
		on.draw_rect(Rect2(at.x + half, y, 1, 1), ink.rim_top)


## 键帽 13 格高：上面一行高光，底下两行是侧面，按下去沉一格。
static func cap(on: CanvasItem, at: Vector2, key: String, ink: Dictionary, down := false, lit := false) -> void:
	var top := at + Vector2(0, 1 if down else 0)
	var wide := cap_width(key)
	var deep := 1 if down else 2
	for part: Array in [[11 + deep, 9 + deep, ink.side], [11, 9, ink.face_top if lit else ink.face]]:
		on.draw_rect(Rect2(top + Vector2(1, 0), Vector2(wide - 2, part[0])), part[2])
		on.draw_rect(Rect2(top + Vector2(0, 1), Vector2(wide, part[1])), part[2])
	on.draw_rect(Rect2(top + Vector2(1, 0), Vector2(wide - 2, 1)), ink.face_top)
	if key in ["←", "→", "↑", "↓"]:
		for y in 7:
			for x in 7:
				if ARROW[y][x] == "#":
					var p: Vector2 = {"↑": Vector2(x, y), "↓": Vector2(x, 6 - y), "←": Vector2(y, x), "→": Vector2(6 - y, x)}[key]
					on.draw_rect(Rect2(top + Vector2(3, 2) + p, Vector2.ONE), ink.key)
	else:
		on.draw_string(UITheme.font(), top + Vector2(3, 10), key, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, ink.key)
