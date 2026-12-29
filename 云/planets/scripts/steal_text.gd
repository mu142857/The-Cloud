extends RefCounted
## 偷窃小游戏的字：替 ../云 的 I18n 和 UITheme 顶班，好让 steal_game.gd 和那边的写法一样，以后对着改省事。
## 一行字的顺序是那边的：英、中、法。lang 用 main.gd 的：0 中 1 英 2 法。

static var lang := 0
static var _font: FontFile

static func row_text(row: Array) -> String:
	return str(row[[1, 0, 2][lang]])

## 和 Jam 版一致，14 号是这份像素字体的原生网格。
const SIZE := 14
static func font() -> FontFile:
	if _font == null:
		_font = load("res://planets/fonts/PixelFont_ui.ttf") as FontFile
		_font.antialiasing = TextServer.FONT_ANTIALIASING_NONE
		_font.hinting = TextServer.HINTING_NONE
		_font.subpixel_positioning = TextServer.SUBPIXEL_POSITIONING_DISABLED
		_font.generate_mipmaps = false
	return _font

static func bubble_rect(line: String, bottom: Vector2, limit := 454.0, align := HORIZONTAL_ALIGNMENT_LEFT) -> Rect2:
	var face := font()
	var w := minf(limit, ceilf(face.get_string_size(line, align, -1, SIZE).x) + 2)
	var h := ceilf(face.get_multiline_string_size(line, align, w, SIZE).y) + 6
	return Rect2(clampf(roundf(bottom.x - w / 2 - 7), 6, 460 - w), clampf(roundf(bottom.y - h), 4, 266 - h), w + 14, h)

## 固定整句宽度再逐字显示。所有气泡在 480×270 的整数网格排版，长句向上换行。
static func bubble(canvas: CanvasItem, line: String, bottom: Vector2, alpha: float, letters := -1, limit := 454.0, align := HORIZONTAL_ALIGNMENT_LEFT) -> Rect2:
	var r := bubble_rect(line, bottom, limit, align)
	draw_bubble(canvas, line, r, alpha, letters, align)
	return r

static func draw_bubble(canvas: CanvasItem, line: String, r: Rect2, alpha: float, letters := -1, align := HORIZONTAL_ALIGNMENT_LEFT) -> void:
	var face := font()
	var w := r.size.x - 14.0
	var ink := Color8(246, 227, 199)
	canvas.draw_rect(r, Color(Color8(25, 24, 40), 0.88 * alpha))
	canvas.draw_rect(r.grow(-0.5), Color(ink, 0.27 * alpha), false, 1.0)
	var shown := line if letters < 0 else line.left(letters)
	canvas.draw_multiline_string(face, r.position + Vector2(7, 3 + roundf(face.get_ascent(SIZE))), shown, align, w, SIZE, -1, Color(ink, alpha))
