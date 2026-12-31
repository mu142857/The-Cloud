extends Control
## 典当行的柜台：左边是你带来的，一件一格；当中绒布上摆着挑中的那件，标价划掉，写他肯给的；右边是钱和几样东西的价。
## 成交的时候他把头转到后面去，说没问过哪来的。960×540 的画布放大到窗口，和偷窃界面（steal_game.gd）同一套。
## 底图、他的四张脸、各样东西都是 tools/oscar_shops/pack.py 出的。
signal closed

const BOOK := preload("res://planets/scripts/oscar_mall/shops/book.gd")
const STASH := preload("res://planets/scripts/oscar_mall/shops/stash.gd")
const FARE := preload("res://planets/scripts/oscar_metro/fare.gd")
const ROBE := preload("res://planets/scripts/oscar_robe.gd")
const SCREEN := preload("res://planets/scripts/steal_screen.gdshader")
const STEAL_ART := "res://planets/art/steal/"
const TEXT := Color("dfe8e2")
const DIM := Color("8fa69a")
const WARM := Color("e8b860")
const WARN := Color("e0705a")
const GOLD := Color("ba8a3e")
const DEEP := Color("0a1415")
const SAY_X := 324.0
const EDGE := 466.0                          # 说话框最右到哪，再过去就是外框
const SPEED := 34.0
const TURN := 0.09                           # 转头一格几秒
const SLOTS := 6

var goods: Array[String] = []
var pick := 0
var sold := ""                               # 刚卖掉的那件
var _got := 0
var _away := false
var _face := 0.0                             # 头转了几格，0-3
var _sold_t := 0.0
var _say := ""
var _rows := PackedStringArray()
var _t := 0.0
var _in := 0.0
var _out := false
var _cv := Node2D.new()
var _voice := AudioStreamPlayer.new()


func _init() -> void:
	name = "典当行柜台"
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	modulate.a = 0.0


func _ready() -> void:
	var vp := SubViewport.new()
	vp.size = Vector2i(960, 540)
	vp.disable_3d = true
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	vp.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	add_child(vp)
	_cv.scale = Vector2(2, 2)
	_cv.draw.connect(_paint)
	vp.add_child(_cv)
	var screen := TextureRect.new()
	screen.texture = vp.get_texture()
	screen.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	screen.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	screen.mouse_filter = Control.MOUSE_FILTER_IGNORE
	screen.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	var mat := ShaderMaterial.new()
	mat.shader = SCREEN
	screen.material = mat
	add_child(screen)
	_voice.bus = "SFX"
	add_child(_voice)
	_restock()
	_offer()


## 律师袍也摆得上来，他不收。
static func stock() -> Array[String]:
	var out := STASH.pawnable()
	if ROBE.owned and not ROBE.worn:
		out.append("robe")
	return out


func _restock() -> void:
	goods = stock()
	pick = clampi(pick, 0, maxi(0, goods.size() - 1))


func _offer() -> void:
	sold = ""
	_away = false
	if goods.is_empty():
		return
	var id := goods[pick]
	var q: Dictionary = BOOK.shop("pawn")
	if id == "robe":
		_speak(BOOK.line(q.robe))
	else:
		_speak(BOOK.line(q.offer).format({"pawn": BOOK.cash(BOOK.thing(id).pawn)}))


## 开着的时候换了语言
func relang() -> void:
	if sold == "":
		_offer()
	else:
		_speak(BOOK.line(BOOK.shop("pawn").sold))
	_t = 999.0


func _speak(s: String) -> void:
	_say = s
	_rows = BOOK.fold(s, minf(EDGE - SAY_X - 14.0, 116.0))
	_t = 0.0


func _sound(path: String) -> void:
	_voice.stream = load(path)
	_voice.volume_db = -12.0
	_voice.play()


## 按键：left right e x
func press(k: String) -> void:
	if _out:
		return
	match k:
		"x":
			_out = true
		"left", "right":
			if sold != "":
				if goods.is_empty():
					return
				_offer()
			elif goods.size() > 1:
				pick = posmod(pick + (1 if k == "right" else -1), goods.size())
				_offer()
				_sound("res://audio/sfx/tap.wav")
		"e":
			if sold != "":
				if goods.is_empty():
					_out = true
				else:
					_offer()
			elif not goods.is_empty():
				_sell()


func _sell() -> void:
	var id := goods[pick]
	if id == "robe":
		_t = 0.0                                 # 再说一遍
		_sound("res://planets/art/oscar/metro/sfx/no.wav")
		return
	_got = int(BOOK.thing(id).pawn)
	if not STASH.drop(id):
		return
	FARE.pay(-_got)
	sold = id
	_sold_t = 0.0
	_away = true
	_speak(BOOK.line(BOOK.shop("pawn").sold))
	_sound("res://planets/art/oscar/metro/sfx/coin.wav")
	_restock()


func _process(dt: float) -> void:
	_t += dt
	_sold_t += dt
	_in = move_toward(_in, 0.0 if _out else 1.0, dt / 0.22)
	modulate.a = smoothstep(0.0, 1.0, _in)
	if sold != "" and _sold_t > 2.6:              # 等你把话听完再转回来
		_away = false
	_face = move_toward(_face, 3.0 if _away else 0.0, dt / TURN)
	_cv.queue_redraw()
	if _out and _in <= 0.0:
		set_process(false)
		closed.emit()


## 点在哪儿等于按什么
func hit(p: Vector2) -> void:
	for i in mini(SLOTS, goods.size() - _page()):
		if Rect2(_slot(i), Vector2(24, 24)).has_point(p):
			if sold == "" and pick == _page() + i:
				press("e")
			else:
				pick = _page() + i
				_offer()
			return
	for q: Array in [[Rect2(16, 192, 20, 20), "left"], [Rect2(36, 192, 20, 20), "right"], [Rect2(16, 212, 70, 18), "e"], [Rect2(16, 231, 70, 20), "x"], [Rect2(90, 84, 300, 180), "e"]]:
		if q[0].has_point(p):
			press(q[1])
			return


# ---------------------------------------------------------------- 画：坐标是 480×270，图是半格一点
func _page() -> int:
	return pick / SLOTS * SLOTS


func _slot(i: int) -> Vector2:
	return Vector2(22 + i % 2 * 26, 108 + i / 2 * 27)


func _spr(t: Texture2D, at: Vector2, k := 1.0) -> void:
	_cv.draw_texture_rect(t, Rect2(at, t.get_size() * 0.5 * k), false)


func _icon(id: String) -> Texture2D:
	return BOOK.pic(BOOK.BAG + "robe.png") if id == "robe" else BOOK.pic(BOOK.ART + "货_" + id + ".png")


func _rect(x: float, y: float, w: float, h: float, c: Color) -> void:
	_cv.draw_rect(Rect2(x, y, w, h), c)


func _box(x: float, y: float, w: float, h: float) -> void:
	_rect(x, y, w, h, Color("442e20"))
	_rect(x + 0.5, y + 0.5, w - 1.0, h - 1.0, GOLD)
	_rect(x + 1.0, y + 1.0, w - 2.0, h - 2.0, DEEP)


## y 是字那一行的上沿。al：0 靠左，1 居中，2 靠右
func _text(s: String, x: float, y: float, c: Color, al := 0, size_ := 14, shade := true) -> void:
	x = roundf(x - BOOK.wide(s, size_) * al / 2.0)
	var base := y + (26.0 if size_ > 14 else 13.0)
	if shade:
		_cv.draw_string(UITheme.font(), Vector2(x, base + 1.0), s, HORIZONTAL_ALIGNMENT_LEFT, -1, size_, Color("030505"))
	_cv.draw_string(UITheme.font(), Vector2(x, base), s, HORIZONTAL_ALIGNMENT_LEFT, -1, size_, c)


func _key(x: float, y: float, k: String, codes: Array) -> void:
	var down: bool = codes.any(func(c: Key) -> bool: return Input.is_physical_key_pressed(c))
	if down:
		y += 1.0
	_spr(BOOK.pic(STEAL_ART + "key.png"), Vector2(x, y))
	_text(k, x + 8.0, y - 2.5, Color("3a2c34"), 1, 14, false)


func _paint() -> void:
	_cv.draw_texture_rect(BOOK.pic(BOOK.ART + "当铺_底.png"), Rect2(0, 0, 480, 270), false)
	var owl := BOOK.pic(BOOK.ART + "当铺_店主.png")
	_cv.draw_texture_rect_region(owl, Rect2(165, 4, 180, 76), Rect2(_owl() * 360.0, 0, 360, 152))
	_spr(BOOK.pic(BOOK.ART + "当铺_框.png"), Vector2(4, 4))
	_draw_say()
	var who := BOOK.line(BOOK.shop("pawn").who)
	_box(14, 58, BOOK.wide(who) + 14.0, 17)
	_text(who, 21, 59, TEXT)
	_draw_left()
	_draw_middle()
	_draw_right()


## 他哪一张脸：0-3 是转头。正对着你的时候，说话张嘴（4 半张、5 张开），念到标点合一下；闲着隔几秒眨一次（6）
func _owl() -> int:
	var turn := roundi(_face)
	if turn > 0:
		return turn
	var i := int(_t * SPEED)
	if i < _say.length():
		return 0 if _say[i] in " .,!?。，！？、" else [4, 5, 4, 0][int(_t / 0.09) % 4]
	return 6 if fposmod(_t, 3.4) > 3.26 else 0


func _draw_say() -> void:
	if _say == "":
		return
	var w := BOOK.widest(_rows) + 14.0
	var y := 8.0 if _rows.size() > 1 else 14.0
	var h := 3.0 + 15.0 * _rows.size()
	_box(SAY_X, y, w, h)
	for i in 12:                                  # 尖角收到左下，指着嘴
		var v := y + h - 1.0 + i * 0.5
		var u := SAY_X + 9.0 - i * 0.5
		var b := 6.0 - i * 0.5
		_rect(u - 0.5, v, b + 1.0, 0.5, GOLD)
		if b > 0.6:
			_rect(u, v, b - 0.5, 0.5, DEEP)
	var left := int(_t * SPEED)
	for i in _rows.size():
		_text(_rows[i].left(maxi(0, left)), SAY_X + 7.0, y + 1.0 + 15.0 * i, TEXT)
		left -= _rows[i].length()


func _draw_left() -> void:
	_text(BOOK.word("brought"), 46, 90, DIM, 1)
	var page := _page()
	for i in mini(SLOTS, goods.size() - page):
		var at := _slot(i)
		var id := goods[page + i]
		var t := _icon(id)
		var k := minf(1.0, 38.0 / maxf(t.get_width(), t.get_height()))
		if id == "robe":
			k = 2.0                               # 袍子那张是背包里一格一点的
		var s := (t.get_size() * 0.5 * k * 2.0).round() / 2.0
		_cv.draw_texture_rect(t, Rect2(((at + Vector2(11, 11) - s / 2.0) * 2.0).round() / 2.0, s), false)
	if not goods.is_empty() and sold == "":
		var at := _slot(pick - page)
		for r: Array in [[-1, -1, 24, 1], [-1, 22, 24, 1], [-1, 0, 1, 22], [22, 0, 1, 22]]:
			_rect(at.x + r[0], at.y + r[1], r[2], r[3], WARM)
	_key(17, 196, "←", [KEY_LEFT, KEY_A])
	_key(34, 196, "→", [KEY_RIGHT, KEY_D])
	_text(BOOK.word("swap"), 52, 195, TEXT)
	_key(17, 215, "E", [KEY_E])
	_text(BOOK.word("give"), 36, 214, TEXT)
	_key(17, 234, "X", [KEY_X])
	_text(BOOK.word("go"), 36, 233, TEXT)


func _draw_middle() -> void:
	var id := sold if sold != "" else goods[pick] if not goods.is_empty() else ""
	if id == "":
		return
	var title: String = I18n.row_text(["Gown", "律师袍", "Robe"]) if id == "robe" else BOOK.line(BOOK.thing(id).name)
	var w := maxf(180.0, BOOK.wide(title) + 20.0)
	_box(240.0 - w / 2.0, 90, w, 37 if id != "robe" else 21)
	_text(title, 240, 92, TEXT, 1)
	if sold != "":
		_text(BOOK.word("gone").format({"n": BOOK.cash(_got)}), 240, 108, WARM, 1)
		var coin := _icon("small_change")
		for i in 3:                               # 一枚一枚落下来
			var k := clampf(_sold_t / 0.22 - i * 0.7, 0.0, 1.0)
			if k > 0.0:
				_spr(coin, Vector2(226.0 + i * 13.0, 190.0 - (3.0 if i == 1 else 0.0) - 24.0 * (1.0 - k * k)).round() - coin.get_size() * 0.25)
		return
	var t := _icon(id)
	var big := t.get_size() * (2.0 if id == "robe" else 1.0)
	_cv.draw_texture_rect(t, Rect2(Vector2(240.0 - big.x / 2.0, 200.0 - big.y).round(), big), false)
	if id == "robe":
		return
	var thing: Dictionary = BOOK.thing(id)
	var tag := BOOK.cash(thing.tag)
	var a := BOOK.word("tag") + "  " + tag
	var b := BOOK.word("offer") + " " + BOOK.cash(thing.pawn)
	var x := roundf(240.0 - (BOOK.wide(a) + 14.0 + BOOK.wide(b)) / 2.0)
	_text(a, x, 108, DIM)
	var n := BOOK.wide(tag)
	_rect(x + BOOK.wide(a) - n - 1.0, 115.5, n + 2.0, 0.5, WARN)      # 只划掉数字
	_text(b, x + BOOK.wide(a) + 14.0, 108, WARM)


func _draw_right() -> void:
	_text(BOOK.word("money"), 434, 96, DIM, 1)
	_text(BOOK.cash(FARE.money()), 434, 110, TEXT, 1, 28)
	if sold != "":
		_text("+" + BOOK.cash(_got), 434, 140, WARM, 1)
	var y := 176.0
	for q: Array in [["metro", BOOK.word("from_")], ["sample", BOOK.cash(BOOK.thing("sample").tag)], ["card", BOOK.cash(BOOK.thing("member").tag)]]:
		_text(BOOK.word(q[0]), 402, y, DIM)
		_text(q[1], 466, y, TEXT, 2)
		y += 18.0
