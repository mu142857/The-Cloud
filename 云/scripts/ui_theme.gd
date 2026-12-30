class_name UITheme
## 全游戏共用的界面主题：像素字（fonts/PixelFont.ttf = 天王星像素 11Px，带 GB2312 汉字，GPLv2 + 字体嵌入例外，
## 和 meme / Linger / Scrap Rush 是同一款）。注意：这款字一个 em 是 14 个点阵格（字体里一格 = 1024/14 ≈ 73 单位），
## 所以 14 号字一格 = 视口一像素，最利落；大字用 28 / 42（整 2 / 3 倍）。11 号会把一格画成 0.79 像素，和画面的像素格错开。
## 颜色：森林的青绿灰 + 半透明深底（界面允许半透明），不用纯黑纯白。

const FONT_PATH := "res://fonts/PixelFont.ttf"
## 界面实际用的是它的派生版（tools/level1_font.py）：英文标点贴紧前一个字母、上下沿改成整格（字的像素格和画面对齐）。
## 字形一点没动。没有这个文件就退回原字体。
const UI_FONT_PATH := "res://fonts/PixelFont_ui.ttf"
const TEXT := Color("#dfe8e2")
const TEXT_DIM := Color("#8fa69a")
const ACCENT := Color("#c48fb4")      # 晨的紫红：说话人名字、选中
const WARM := Color("#e8b860")        # 燃烧值
## 选中标记（对话选项、驾驶舱的路线 / 信物、烧东西的确认）：全游戏都用这一个，别各写各的。
## 「▸」原字体没有（11-08 作者截图：显示成写着 25b8 的框框），tools/level1_font.py 画进了 PixelFont_ui.ttf（4×7 小三角，7 像素宽）。
## MARK_OFF 是一样宽的空白（U+2007，也是画进去的）：没选中的行用它占位，换选中时字不左右跳。
const MARK := "▸"
const MARK_OFF := "\u2007"

static var _font: FontFile
static var _theme: Theme
static var _spaced := {}


static func font() -> FontFile:
	if _font == null:
		_font = load(UI_FONT_PATH if ResourceLoader.exists(UI_FONT_PATH) else FONT_PATH)
		_font.antialiasing = TextServer.FONT_ANTIALIASING_NONE
		_font.hinting = TextServer.HINTING_NONE
		_font.subpixel_positioning = TextServer.SUBPIXEL_POSITIONING_DISABLED
		_font.generate_mipmaps = false
	return _font


## 拉开字距的同一款字（标题、「开始」用）。spacing = 每个字后面多空几像素（14 号字一格 = 1 像素）。
static func spaced_font(spacing: int) -> Font:
	if spacing == 0:
		return font()
	if not _spaced.has(spacing):
		var v := FontVariation.new()
		v.base_font = font()
		v.spacing_glyph = spacing
		_spaced[spacing] = v
	return _spaced[spacing]


static func box(bg: Color, border: Color = Color(0, 0, 0, 0), bw := 0, pad := Vector4(4, 2, 4, 2)) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = bg
	s.border_color = border
	s.set_border_width_all(bw)
	s.anti_aliasing = false
	s.content_margin_left = pad.x
	s.content_margin_top = pad.y
	s.content_margin_right = pad.z
	s.content_margin_bottom = pad.w
	return s


static func has_han(words: String) -> bool:
	for i in words.length():
		if words.unicode_at(i) > 0x2e80:
			return true
	return false


## 把一行字摆在牌子正中，按字真正占的那几行算。2026-12-30 作者：「出站牌子上的二字太靠下，都到边缘了」。
## Label 刚建时还是引擎默认的大字，size 写 18 会被撑成 24，再居中就掉下去三格；所以这里自己定一行 14 高，不靠它居中。
## 汉字占基线上 10 下 1，字母占基线上 8。换语言以后要再叫一次。
static func seat(label: Label, box: Rect2) -> void:
	var base := ceilf(box.get_center().y) + (5.0 if has_han(label.text) else 4.0)
	label.vertical_alignment = VERTICAL_ALIGNMENT_TOP
	label.add_theme_font_override("font", font())
	label.add_theme_font_size_override("font_size", 14)
	label.position = Vector2(box.position.x, base - 11.0)
	label.size = Vector2(box.size.x, 14)


static func _tex(w: int, h: int, c: Color) -> ImageTexture:
	var img := Image.create(w, h, false, Image.FORMAT_RGBA8)
	img.fill(c)
	return ImageTexture.create_from_image(img)


static func get_theme() -> Theme:
	if _theme != null:
		return _theme
	var t := Theme.new()
	t.default_font = font()
	t.default_font_size = 14
	t.set_color("font_color", "Label", TEXT)
	# 按钮
	t.set_stylebox("normal", "Button", box(Color(0.1, 0.16, 0.14, 0.85), Color(0.3, 0.4, 0.35, 0.9), 1))
	t.set_stylebox("hover", "Button", box(Color(0.15, 0.23, 0.2, 0.92), Color(0.55, 0.68, 0.61), 1))
	t.set_stylebox("pressed", "Button", box(Color(0.3, 0.2, 0.3, 0.95), ACCENT, 1))
	t.set_stylebox("hover_pressed", "Button", box(Color(0.34, 0.23, 0.33, 0.95), ACCENT, 1))
	t.set_stylebox("disabled", "Button", box(Color(0.08, 0.1, 0.1, 0.6), Color(0.2, 0.25, 0.22), 1))
	t.set_stylebox("focus", "Button", box(Color(0, 0, 0, 0), Color(0.9, 0.94, 0.9, 0.9), 1))
	t.set_color("font_color", "Button", Color("#c9d6cf"))
	t.set_color("font_hover_color", "Button", Color("#ffffff"))
	t.set_color("font_pressed_color", "Button", Color("#ffffff"))
	t.set_color("font_hover_pressed_color", "Button", Color("#ffffff"))
	t.set_color("font_focus_color", "Button", Color("#ffffff"))
	# 面板
	t.set_stylebox("panel", "PanelContainer", box(Color(0.03, 0.06, 0.05, 0.92), Color(0.3, 0.4, 0.35, 0.9), 1, Vector4(10, 8, 10, 8)))
	t.set_stylebox("panel", "Panel", box(Color(0.03, 0.06, 0.05, 0.92), Color(0.3, 0.4, 0.35, 0.9), 1))
	# 滑条：3 像素高的槽 + 3×7 的把手
	t.set_stylebox("slider", "HSlider", box(Color(0.18, 0.24, 0.21), Color(0, 0, 0, 0), 0, Vector4(0, 1, 0, 2)))
	t.set_stylebox("grabber_area", "HSlider", box(Color(0.5, 0.64, 0.56), Color(0, 0, 0, 0), 0, Vector4(0, 1, 0, 2)))
	t.set_stylebox("grabber_area_highlight", "HSlider", box(Color(0.66, 0.8, 0.72), Color(0, 0, 0, 0), 0, Vector4(0, 1, 0, 2)))
	t.set_stylebox("focus", "HSlider", box(Color(0, 0, 0, 0), Color(0.9, 0.94, 0.9, 0.7), 1, Vector4(0, 0, 0, 0)))
	t.set_icon("grabber", "HSlider", _tex(3, 7, Color("#c9d6cf")))
	t.set_icon("grabber_highlight", "HSlider", _tex(3, 7, Color("#ffffff")))
	t.set_icon("grabber_disabled", "HSlider", _tex(3, 7, Color("#5c6f66")))
	t.set_constant("center_grabber", "HSlider", 1)
	t.set_constant("separation", "HBoxContainer", 4)
	t.set_constant("separation", "VBoxContainer", 4)
	_theme = t
	return t


## 只有文字、没有框的按钮（标题界面的「开始游戏」）：悬停 / 聚焦时文字变亮、两边出现小横杠由调用方画。
static func flat_button(b: Button) -> void:
	var empty := StyleBoxEmpty.new()
	for s in ["normal", "hover", "pressed", "hover_pressed", "focus", "disabled"]:
		b.add_theme_stylebox_override(s, empty)
	b.add_theme_color_override("font_color", TEXT_DIM)
	b.add_theme_color_override("font_hover_color", TEXT)
	b.add_theme_color_override("font_focus_color", TEXT)
	b.add_theme_color_override("font_pressed_color", Color.WHITE)
	b.add_theme_color_override("font_hover_pressed_color", Color.WHITE)
