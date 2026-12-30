extends Node2D
## 桌面近景，每一单都用的那部分：桌子升上来、收下去，鼠标、手指、键盘怎么进来，手跟着走，提示和取景框怎么画。
## 桌上摆什么、怎么动，每单自己写一份 extends 这个的：第一单 bench_tape.gd，第二单 bench_umbrella.gd。要写的几个：
##   _setup()        开头读一次尺寸
##   lay_out(sheet)  摊开，里头叫 _enter(第一个 mode)。mode 0 留给「没开着」
##   _press() / _release() / _key() / _shift(±1) / _escape()   按下、松开、确认键、左右键、Esc
##   _step(delta)    走时间；_words() 这会儿的提示；_paint() 画
## 做完叫 _finish()，office.gd 在等 done。点提示等于按确认键，这条已经写好了，只有手指也能做完。
signal done

const KIT := preload("res://planets/scripts/oscar_office/kit.gd")

var play: Callable                    # func(name, db, pitch)
var case := {}
var info: Dictionary
var mode := 0
var t := 0.0
var clock := 0.0
var lift := 1.0                       # 整张桌子从下面升上来，1 = 还在屏幕外头
var shown := false
var ptr := Vector2(240, 200)
var press_at := Vector2.ZERO
var down := false
var grab := ""
var by_key := true
var hand := Vector2(150, 330)
var hand_goal := Vector2(150, 330)
var pinch := false
var finished := false
var steps := {}
var hint := Label.new()
var hint_y := 4.0


func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	hint.theme = UITheme.get_theme()
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hint.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	hint.add_theme_stylebox_override("normal", UITheme.box(Color("#10191fea")))
	hint.add_theme_color_override("font_color", Color("#ffe1a2"))
	hint.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(hint)
	_setup()
	hide()


# ---------------------------------------------------------------- 每单自己写的

func _setup() -> void:
	pass


func lay_out(_sheet: Dictionary) -> void:
	pass


## 第一单答「续卡」时再演一遍。
func renew() -> void:
	_enter(1)


## 第一单最后并排的两张单子。
func slips() -> void:
	_enter(1)


func _press() -> void:
	pass


func _release() -> void:
	pass


func _key() -> void:
	pass


func _shift(_way: int) -> void:
	pass


func _escape() -> void:
	pass


func _step(_delta: float) -> void:
	pass


func _words() -> String:
	return ""


func _paint() -> void:
	pass


# ---------------------------------------------------------------- 打开、合上

func is_open() -> bool:
	return shown


func _enter(to: int) -> void:
	shown = true
	show()
	_go(to)


func _go(to: int) -> void:
	mode = to
	t = 0.0
	_fresh()
	steps.clear()


## 换到下一段之前要清掉的，没有就不写。
func _fresh() -> void:
	pass


func close() -> void:
	shown = false
	grab = ""


func _finish() -> void:
	if mode == 0:
		return
	mode = 0
	done.emit()


func _sfx(name: String, db := -8.0, pitch := 1.0) -> void:
	if play.is_valid():
		play.call(name, db, pitch)


func _at(when: float, key: String) -> bool:
	if t < when or steps.has(key):
		return false
	steps[key] = true
	return true


# ---------------------------------------------------------------- 输入

const GO := [KEY_E, KEY_F, KEY_ENTER, KEY_KP_ENTER, KEY_Z, KEY_SPACE]


func handle(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		ptr = event.position
		by_key = false
	elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		ptr = event.position
		by_key = false
		down = event.pressed
		if down:
			press_at = ptr
			# 只有手指的时候，点提示就等于按 E
			if hint.visible and hint.get_rect().grow(4).has_point(ptr):
				_key()
			else:
				_press()
		else:
			grab = ""
			_release()
	elif event is InputEventKey and event.pressed and not event.echo:
		by_key = true
		if event.keycode in GO:
			_key()
		elif event.keycode in [KEY_LEFT, KEY_A, KEY_UP, KEY_W]:
			_shift(-1)
		elif event.keycode in [KEY_RIGHT, KEY_D, KEY_DOWN, KEY_S]:
			_shift(1)
		elif event.keycode == KEY_ESCAPE:
			_escape()


# ---------------------------------------------------------------- 走时间、画

func _process(delta: float) -> void:
	if not visible or DevWarp.visible:
		return
	clock += delta
	t += delta
	lift = move_toward(lift, 0.0 if shown else 1.0, delta / 0.38)
	position.y = roundf(272.0 * lift * lift * (3.0 - 2.0 * lift))
	if lift >= 1.0 and not shown:
		hide()
		return
	_step(delta)
	var words := _words()
	hint.visible = words != "" and lift < 0.05
	if words != "" and words != hint.text:
		hint.text = words
		hint.size = Vector2(ceilf(_wide(words)) + 20.0, 22)
		hint.position = Vector2(roundf(240 - hint.size.x * 0.5), hint_y)
	queue_redraw()


func _draw() -> void:
	_paint()


static func _wide(words: String) -> float:
	return UITheme.font().get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x


func _type(at: Vector2, words: String, color: Color) -> void:
	draw_string(UITheme.font(), at.round(), words, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, color)


func _center(at: Vector2, words: String, color: Color) -> void:
	_type(at - Vector2(roundf(_wide(words) * 0.5), 0), words, color)


## 自己这单没有的图，去共用的那份里找（手就是）。
func _put(name: String, at: Vector2, i := 0, tint := Color.WHITE) -> void:
	var one: Dictionary = info[name] if info.has(name) else KIT.data().bench[name]
	var cell := KIT.cell(one, i)
	draw_texture_rect_region(KIT.art(name), Rect2(at.round(), cell.size), cell, tint)


## 荧光笔抹过去的一道，k 抹到几成。
func _marker(at: Vector2, wide: float, k: float) -> void:
	var tint := Color(0.98, 0.80, 0.34, 0.62 + 0.10 * sin(clock * 3.0))
	for row in 15:
		var from := roundf(at.x - 5.0 + [1, 0, 2, 0, 1][row % 5] * (1.0 if row < 4 or row > 11 else 0.0))
		var to := roundf(at.x - 3.0 + (wide + 8.0) * k - 3.0 * absf(row - 7.0) / 7.0)
		if to > from:
			draw_rect(Rect2(from, at.y + row - 13.0, to - from, 1), tint)


func _corners(box: Rect2) -> void:
	var c := Color("#ffe1a2")
	var n := 6.0
	for x in 2:
		for y in 2:
			var p := box.position + Vector2(box.size.x * x, box.size.y * y)
			p = (p - Vector2(x, y)).round()
			draw_rect(Rect2(p.x if x == 0 else p.x - n + 1.0, p.y, n, 1), c)
			draw_rect(Rect2(p.x, p.y if y == 0 else p.y - n + 1.0, 1, n), c)
