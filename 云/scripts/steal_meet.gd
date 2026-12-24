extends Node2D
## 偷窃小游戏的开场：河岸市集，晨站在萝卜摊前，摊主招呼一句，选「买」还是「偷」。
## 作者 12-23：「我觉得就是可以选买或者偷，然后偷就进入那个界面」。
## 买 = 他说一句、头上飘「+ 萝卜」，还站在这里，可以接着选（钱还没接，正式版要接背包）。偷 = 发 steal 信号，
## steal.gd 把这幅画面沿着拉链拉开（_draw_cover）。
##
## 画在 steal.gd 的第二张画布里（960×540 的 SubViewport，放大 2 倍，坐标还是 480×270）。
## 市集不重新画：照 art/river_city/market/room.json 的图层和视差摆，人用正篇的精灵（一格 = 正篇的一格）。
## 对话框、选项照正篇（story_dialogue.gd）的样子。操作：↑↓ 换，空格 / 回车 确定。

signal steal

const M := "res://art/river_city/market/"
const LAYERS := [               # 图、视差、y、每秒横飘几像素、在人前面
	[M + "sky.png", 0.0, 0.0, 0.0, false],
	["res://art/river/ridge.png", 0.05, 46.0, 0.0, false],
	["res://art/river/mist.png", 0.1, 46.0, -2.5, false],
	[M + "far.png", 0.2, 0.0, 0.0, false],
	[M + "mid.png", 0.6, 0.0, 0.0, false],
	[M + "main.png", 1.0, 0.0, 0.0, false],
	[M + "rail.png", 1.0, 0.0, 0.0, true],
	[M + "front.png", 1.3, 0.0, 0.0, true],
]
const TOOLS := M + "market_tools.png"                       # 摊子上挂的工具，76×26 四帧
const CHEN := "res://art/characters/chen/chen_oscar.png"    # 68×60 一帧，待机 7～10
const VENDOR := "res://art/characters/vendor/vendor.png"    # 40×52 一帧，待机 0～3，图里朝右
const CAM := 92.0               # 两个人在画面正中
const GROUND := 200.0
const CHEN_X := 300.0           # 房间里的 x
const VENDOR_X := 364.0

const BOX_BG := Color(0.02, 0.05, 0.04, 0.78)      # = story_dialogue.gd
const BOX_EDGE := Color(0.5, 0.6, 0.55, 0.35)
const NAME_C := Color("#b8a58c")
const TEXT := Color("#dfe8e2")
const DIM := Color("#8fa69a")
const GOOD := Color("#8fc4a2")
const SAY_X := 238.0            # 话框左边不越过这里：让开晨头上飘的「+ 萝卜」
const MENU := Rect2(196, 216, 88, 36)
const TYPE_ZH := 0.07           # 一个字念多久
const TYPE_EN := 0.03

## 台词都是占位，等作者改
const TXT := {
	"vendor": ["Vendor", "摊主", "Marchand"],
	"hello": ["Radishes. They picked me.", "萝卜，自己长的，不关我事。", "Des radis. Ils ont poussé seuls."],
	"back": ["You again. Or your twin?", "又是你？还是你双胞胎？", "Encore vous ? Ou un jumeau ?"],
	"sold": ["Three. Don't talk to it.", "三块。别跟它说话。", "Trois. Ne lui parlez pas."],
	"more": ["Another? The first gets lonely.", "再来一根？它一个人会怕。", "Un autre ? Il a peur seul."],
	"radish": ["+ Radish", "+ 萝卜", "+ Radis"],
	"buy": ["Buy", "买", "Acheter"],
	"steal": ["Steal", "偷", "Voler"],
}

var sfx: Callable               # func(名字)
var _font: Font
var _tex := {}
var _t := 0.0
var _st := "hello"              # hello 招呼 / pick 选 / sold 刚买完 / go 选了偷 / off
var _st_t := 0.0
var _line := ""
var _sel := 0
var _bought := 0
var _ui := 0.0                  # 对话框和选项淡到哪了
var _veil := 1.0                # 第一次打开从黑里淡出来
var _gain := -1.0               # 「+ 萝卜」飘了多久


func _ready() -> void:
	_font = UITheme.font()
	for l: Array in LAYERS:
		_tex[l[0]] = _load(l[0])
	for p: String in [TOOLS, CHEN, VENDOR]:
		_tex[p] = _load(p)


func _load(path: String) -> Texture2D:
	return load(path) as Texture2D if ResourceLoader.exists(path) else null


func _tx(k: String) -> String:
	return I18n.row_text(TXT[k])


## first：第一次来（从黑里淡入）；不然就是偷完回来
func open(first: bool) -> void:
	_veil = 1.0 if first else 0.0
	_ui = 0.0
	_sel = 0
	_bought = 0
	_gain = -1.0
	_go("hello", "hello" if first else "back")


func _go(st: String, line := "") -> void:
	_st = st
	_st_t = 0.0
	if line != "":
		_line = _tx(line)


func _type_sec() -> float:
	return TYPE_ZH if I18n.lang == "zh" else TYPE_EN


func tick(dt: float) -> void:
	_t += dt
	_st_t += dt
	_veil = maxf(0.0, _veil - dt * 1.8)
	if _gain >= 0.0:
		_gain += dt
	var ui_to := 0.0 if _st == "go" or _st == "off" or _veil > 0.5 else 1.0
	_ui = move_toward(_ui, ui_to, dt * 5.0)
	if _veil > 0.5:
		_st_t = 0.0                 # 看得清了再开口
	match _st:
		"hello", "sold":
			if _st_t > _line.length() * _type_sec() + 0.15:
				_go("pick")
		"go":
			if _st_t > 0.28:
				_go("off")
				steal.emit()
	queue_redraw()


func key(code: Key) -> void:
	match code:
		KEY_UP, KEY_W, KEY_DOWN, KEY_S:
			if _st == "pick":
				_sel = 1 - _sel
				sfx.call("small_click")
		KEY_SPACE, KEY_ENTER, KEY_KP_ENTER:
			if _st == "pick":
				choose(_sel)
			elif _st in ["hello", "sold"] and _veil <= 0.5:
				_st_t = 99.0        # 先把话补全


func choose(k: int) -> void:
	if _st != "pick":
		return
	_sel = k
	sfx.call("ui_click")
	if k == 1:
		_go("go")
		return
	_bought += 1
	_gain = 0.0
	sfx.call("pickup")
	_go("sold", "sold" if _bought == 1 else "more")


# ================================================================ 画
func _draw() -> void:
	if _font == null:
		return
	draw_rect(Rect2(0, 0, 480, 270), Color("#03060f"))
	_layers(false)
	_frame(TOOLS, int(_t * 4.0) % 4, Vector2(76, 26), Vector2(300.0 - CAM, 160), false)
	var beat := int(_t / 0.1) % 4
	_frame(CHEN, 7 + beat, Vector2(68, 60), Vector2(CHEN_X - CAM - 28.0, GROUND - 60.0), false)
	_frame(VENDOR, (beat + 2) % 4, Vector2(40, 52), Vector2(VENDOR_X - CAM - 23.0, GROUND - 51.0), true)
	_layers(true)
	if _gain >= 0.0 and _gain < 1.4:
		var s := _tx("radish")
		var c := GOOD
		c.a = clampf((1.4 - _gain) * 2.5, 0.0, 1.0)
		var up := 12.0 * (1.0 - pow(1.0 - minf(1.0, _gain / 0.6), 3.0))
		_text(s, Vector2(CHEN_X - CAM + 2.0 - _w(s) / 2.0, GROUND - 74.0 - up), c)
	if _ui > 0.0:
		_draw_say()
		if _st == "pick" or _st == "go":
			_draw_menu()
	if _veil > 0.0:
		draw_rect(Rect2(0, 0, 480, 270), Color(0.043, 0.043, 0.055, _veil))


func _layers(front: bool) -> void:
	for l: Array in LAYERS:
		var t: Texture2D = _tex[l[0]]
		if t == null or l[4] != front:
			continue
		var w := float(t.get_width())
		var x := -fposmod(roundf(CAM * float(l[1]) - float(l[3]) * _t), w)
		while x < 480.0:
			draw_texture(t, Vector2(x, l[2]))
			x += w


func _frame(p: String, f: int, size: Vector2, at: Vector2, flip: bool) -> void:
	var t: Texture2D = _tex[p]
	if t == null:
		return
	at = at.round()
	if flip:
		draw_set_transform(at + Vector2(size.x, 0), 0.0, Vector2(-1, 1))
	else:
		draw_set_transform(at)
	draw_texture_rect_region(t, Rect2(Vector2.ZERO, size), Rect2(Vector2(f * size.x, 0), size))
	draw_set_transform(Vector2.ZERO)


## 说话人头顶：名字一行、正文一行，下沿一个小尖角；框按整句开好，打字时不变大
func _draw_say() -> void:
	var head := Vector2(VENDOR_X - CAM - 3.0, GROUND - 51.0)
	var w := maxf(_w(_line), _w(_tx("vendor"))) + 14.0
	var r := Rect2(clampf(roundf(head.x - w / 2.0), SAY_X, 474.0 - w), head.y - 46.0, w, 41.0)
	draw_rect(r, _a(BOX_BG))
	_edge(r, _a(BOX_EDGE))
	for i in 3:
		var tw := 5.0 - 2.0 * i
		draw_rect(Rect2(head.x - 2.0 + i, r.end.y + i, tw, 1), _a(BOX_BG))
	_text(_tx("vendor"), r.position + Vector2(7, 4), _a(NAME_C))
	var n := _line.length() if _st in ["pick", "go", "off"] else int(_st_t / _type_sec())
	_text(_line.left(n), r.position + Vector2(7, 21), _a(TEXT))


func _draw_menu() -> void:
	var show_k := clampf(_st_t / 0.18, 0.0, 1.0) if _st == "pick" else 1.0
	for i in 2:
		var r := Rect2(MENU.position.x, MENU.position.y + 19.0 * i, MENU.size.x, 17.0)
		var bg := BOX_BG
		bg.a = 0.66 * show_k
		draw_rect(r, _a(bg))
		var on := i == _sel
		var c := TEXT if on else DIM
		if _st == "go" and on and int(_st_t / 0.07) % 2 == 0:
			c = Color("#e8b860")                # 确定：闪一下
		c.a = show_k
		if on:
			_edge(r, _a(Color(BOX_EDGE, BOX_EDGE.a * show_k)))
			for q in 4:                         # 小三角
				draw_rect(Rect2(r.position.x + 6.0 + q, r.position.y + 5.0 + q, 1, 7 - 2 * q), _a(c))
		_text(_tx("buy" if i == 0 else "steal"), r.position + Vector2(17, 1), _a(c))


func _edge(r: Rect2, c: Color) -> void:
	draw_rect(Rect2(r.position, Vector2(r.size.x, 1)), c)
	draw_rect(Rect2(r.position.x, r.end.y - 1.0, r.size.x, 1), c)
	draw_rect(Rect2(r.position.x, r.position.y + 1.0, 1, r.size.y - 2.0), c)
	draw_rect(Rect2(r.end.x - 1.0, r.position.y + 1.0, 1, r.size.y - 2.0), c)


func _a(c: Color) -> Color:
	return Color(c, c.a * _ui)


func _w(s: String) -> float:
	return _font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x


func _text(s: String, at: Vector2, c: Color) -> void:
	var p := Vector2(roundf(at.x), roundf(at.y + _font.get_ascent(14)))
	draw_string(_font, p + Vector2(0, 1), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color(0.0, 0.03, 0.02, c.a * 0.8))
	draw_string(_font, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, c)
