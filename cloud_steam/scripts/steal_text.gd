extends RefCounted
## 偷窃小游戏的字：替 ../云 的 I18n 和 UITheme 顶班，好让 steal_game.gd 和那边的写法一样，以后对着改省事。
## 一行字的顺序是那边的：英、中、法。lang 用 main.gd 的：0 中 1 英 2 法。

static var lang := 0
static var _font: FontFile

static func row_text(row: Array) -> String:
	return str(row[[1, 0, 2][lang]])

## 单独一份：这里要关掉平滑，不影响 main.gd 用的那份
static func font() -> FontFile:
	if _font == null:
		_font = (load("res://fonts/PixelFont_ui.ttf") as FontFile).duplicate()
		_font.antialiasing = TextServer.FONT_ANTIALIASING_NONE
		_font.hinting = TextServer.HINTING_NONE
		_font.subpixel_positioning = TextServer.SUBPIXEL_POSITIONING_DISABLED
		_font.generate_mipmaps = false
	return _font
