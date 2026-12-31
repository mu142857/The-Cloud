extends Control
## 店门口的牌子：头顶一个话框，脚下一排选项，或者一样要卖的东西。框和按键都是 key_tag.gd 那一套。
## 只管画和认点在哪儿，开店的规矩在 shops.gd。
const BOOK := preload("res://planets/scripts/oscar_mall/shops/book.gd")
const VIEW := Vector2(480, 270)
const INK := Color("ffe6b8")
const DIM := Color("c9ab86")
const HOT := Color("fff3d2")
const BED := Color("5a3524")
const BED_TOP := Color("8a5632")
const SPEED := 34.0                          # 一秒出几个字

var head := Vector2.ZERO                     # 说话的人头顶，屏幕上
var foot := Vector2.ZERO                     # 店主脚下
var choices := PackedStringArray()           # 选项。空的就不画
var pick := 0
var good := {}                               # 正在看的货：{id, price, was, more}
var money := -1                              # 右上角的钱，-1 = 不画
var inner := ""                              # 主角自己想的：不出框，写在屏幕下边
var hits: Array = []                         # [Rect2, 按了等于什么]
var _say := ""
var _rows := PackedStringArray()
var _t := 0.0


func _init() -> void:
	size = VIEW
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	hide()


func speak(s: String) -> void:
	if s == _say:
		return
	_say = s
	_t = 0.0
	_rows = BOOK.fold(s, 204.0) if s != "" else PackedStringArray()


## 字还没出完
func typing() -> bool:
	return _say != "" and _t * SPEED < _say.length()


func finish() -> void:
	_t = 999.0


func _process(dt: float) -> void:
	if visible:
		_t += dt
		queue_redraw()


func _text(s: String, x: float, y: float, c: Color) -> void:
	draw_string(UITheme.font(), Vector2(roundf(x), roundf(y)), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, c)


func _plate(r: Rect2) -> void:
	draw_style_box(KeyTag.plate(KeyTag.NIGHT), r)


func _draw() -> void:
	hits.clear()
	if _say != "":
		_bubble()
	if not good.is_empty():
		_good()
	elif not choices.is_empty():
		_menu()
	if money >= 0:
		var s := BOOK.word("money") + "  " + BOOK.cash(money)
		var w := BOOK.wide(s) + 14.0
		_plate(Rect2(VIEW.x - 6.0 - w, 6, w, 19))
		_text(s, VIEW.x + 1.0 - w, 20 if UITheme.has_han(s) else 19, INK)
	if inner != "":
		var x := 240.0 - BOOK.wide(inner) / 2.0
		for d: Vector2 in [Vector2(-1, 0), Vector2(1, 0), Vector2(0, -1), Vector2(0, 1)]:
			_text(inner, x + d.x, 246.0 + d.y, Color("0d131f"))
		_text(inner, x, 246.0, INK)


## 尖朝下，停在头顶上面。框按整句一次开好，字一个一个出来。
func _bubble() -> void:
	var w := BOOK.widest(_rows) + 16.0
	var h := _rows.size() * 16.0 + 7.0
	var at := Vector2(clampf(roundf(head.x - w / 2.0), 6.0, VIEW.x - 6.0 - w), maxf(4.0, roundf(head.y) - h - 8.0))
	if money >= 0 and at.y < 28.0:                # 别压着右上角的钱
		at.x = minf(at.x, VIEW.x - 96.0 - w)
	_plate(Rect2(at, Vector2(w, h)))
	var tip := clampf(roundf(head.x), at.x + 8.0, at.x + w - 9.0)
	for i in 4:
		var half := 3 - i
		var y := at.y + h - 1.0 + i
		draw_rect(Rect2(tip - half, y, half * 2 + 1, 1), Color(KeyTag.NIGHT.low, 1.0))
		draw_rect(Rect2(tip - half, y, 1, 1), KeyTag.NIGHT.rim_low)
		draw_rect(Rect2(tip + half, y, 1, 1), KeyTag.NIGHT.rim_low)
	var left := int(_t * SPEED)
	var han := UITheme.has_han(_say)
	for i in _rows.size():
		_text(_rows[i].left(maxi(0, left)), at.x + 8.0, at.y + 16.0 + i * 16.0 - (0.0 if han else 1.0), INK)
		left -= _rows[i].length()


func _place(w: float, h: float) -> Vector2:
	var at := Vector2(clampf(roundf(foot.x - w / 2.0), 6.0, VIEW.x - 6.0 - w), minf(roundf(foot.y) + 7.0, VIEW.y - 2.0 - h))
	_plate(Rect2(at, Vector2(w, h)))
	KeyTag.notch(self, Vector2(clampf(roundf(foot.x), at.x + 6.0, at.x + w - 7.0), at.y), KeyTag.NIGHT)
	return at


func _cap(x: float, y: float, k: String) -> float:
	var codes := {"←": [KEY_LEFT, KEY_A], "→": [KEY_RIGHT, KEY_D], "E": [KEY_E], "X": [KEY_X]}
	var down: bool = codes[k].any(func(c: Key) -> bool: return Input.is_physical_key_pressed(c))
	KeyTag.cap(self, Vector2(x, y), k, KeyTag.NIGHT, down)
	var w := KeyTag.cap_width(k)
	hits.append([Rect2(x - 3.0, y - 3.0, w + 6.0, 19), {"←": "left", "→": "right", "E": "e", "X": "x"}[k]])
	return w


func _menu() -> void:
	var w := 40.0
	for s in choices:
		w += BOOK.wide(s) + 12.0
	var at := _place(w, 19)
	_cap(at.x + 5.0, at.y + 3.0, "←")
	var x := at.x + 20.0
	for i in choices.size():
		var s := choices[i]
		var ws := BOOK.wide(s)
		if i == pick:                             # 选中的垫一块亮底
			draw_rect(Rect2(x + 1, at.y + 2, ws + 10, 15), BED)
			draw_rect(Rect2(x + 1, at.y + 2, ws + 10, 1), BED_TOP)
			draw_rect(Rect2(x + 2, at.y + 16, ws + 8, 1), KeyTag.NIGHT.rim_top)
		_text(s, x + 6.0, at.y + (14.0 if UITheme.has_han(s) else 13.0), HOT if i == pick else DIM)
		hits.append([Rect2(x, at.y, ws + 12.0, 19), i])
		x += ws + 12.0
	_cap(x + 2.0, at.y + 3.0, "→")


## 一样货：左边小图，上面名字和价钱，下面按键。
func _good() -> void:
	var t: Dictionary = BOOK.thing(good.id)
	var title := BOOK.line(t.name)
	var price := BOOK.cash(good.price)
	var buy := BOOK.word("buy")
	var back := BOOK.word("back")
	var top := BOOK.wide(title) + 14.0 + BOOK.wide(price)
	var low := (33.0 if good.more else 0.0) + 17.0 + BOOK.wide(buy) + 12.0 + 17.0 + BOOK.wide(back)
	var w := 38.0 + maxf(top, low) + 8.0
	var at := _place(w, 38)
	draw_texture(BOOK.pic(BOOK.BAG + str(good.id) + ".png"), at + Vector2(8, 7))
	var x := at.x + 38.0
	var han := UITheme.has_han(title)
	_text(title, x, at.y + (16.0 if han else 15.0), HOT)
	_text(price, at.x + w - 8.0 - BOOK.wide(price), at.y + 15.0, Color("e8b860") if money < 0 or money >= int(good.price) else Color("e0705a"))
	var y := at.y + 20.0
	if good.more:
		x += _cap(x, y, "←") + 2.0
		x += _cap(x, y, "→") + 5.0
	x += _cap(x, y, "E") + 5.0
	_text(buy, x, y + (11.0 if UITheme.has_han(buy) else 10.0), INK)
	x += BOOK.wide(buy) + 12.0
	x += _cap(x, y, "X") + 5.0
	_text(back, x, y + (11.0 if UITheme.has_han(back) else 10.0), DIM)
