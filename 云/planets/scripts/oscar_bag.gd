extends CanvasLayer
## 奥斯卡星上随身的小栏：按 B、或者点右上角的小包打开。车站、法务部街、地铁、事务所、商业城各挂一个，挂在暂停菜单后面，它先接输入。
## 以后加收据、会员卡：在 _items 里照律师袍添一条，图放 art/oscar/bag/<id>.png（24×24）。没有的东西不占格子。
## 金融街买来、偷来的东西不在 _items 里，数在 oscar_mall/shops/stash.gd，这里接在后面画；按 E 看一句关于它的话。
## 打开的时候场景自己别走路：在 _process 里看 shown。can 是场景给的，说现在能不能打开。
const ROBE := preload("res://planets/scripts/oscar_robe.gd")
const STASH := preload("res://planets/scripts/oscar_mall/shops/stash.gd")
const BOOK := preload("res://planets/scripts/oscar_mall/shops/book.gd")
const ART := "res://planets/art/oscar/bag/"
const SLOTS := 6
const CELL := 30
const GAP := 4
const BOX := Rect2i(130, 22, 220, 72)
const BUTTON := Rect2i(450, 8, 22, 20)
const FILL := Color("10191ff2")
const EDGE := Color("55685f")
const DARK := Color("1c282b")
const DIM := Color("2c3936")
const LIT := Color("ffe1a2")
const BRASS := Color("c79a4e")
const HOT := Color("e0705a")           # 偷来的

## name 物品名；use / undo 是「按 E 会怎样」，没开着、开着各一句。字空着就只画 E。三个依次是 英、中、法。
## have 有没有；on 开着没有（穿着没有）；act 按下去。
var _items := [
	{
		"id": "robe", "name": ["Gown", "律师袍", "Robe"],      # 和事务所墙上那件同一个词
		"use": ["", "", ""],                                  # 没穿着的时候：按了就穿上。不超过 6 个字
		"undo": ["", "", ""],                                 # 穿着的时候：按了就脱下。不超过 6 个字
		"have": func() -> bool: return ROBE.owned,
		"on": func() -> bool: return ROBE.worn,
		"act": func() -> void: ROBE.wear(not ROBE.worn),
	},
]

var can: Callable
var shown := false
var _k := 0.0                          # 栏子落下来几成
var _tag := 0.0                        # 右上角的小包露出几成
var _at := 0
var _note := ""                        # 正在看哪样东西的那句话
var _pop := 0.0                        # 刚按过，那一格跳一下
var _board := Control.new()
var _voice := AudioStreamPlayer.new()
var _art := {}


func _ready() -> void:
	ROBE.wake()
	layer = 18
	_board.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_board.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_board.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_board.draw.connect(_draw_board)
	add_child(_board)
	_voice.bus = "SFX"
	add_child(_voice)


func _mine() -> Array:
	return _items.filter(func(one: Dictionary) -> bool: return one.have.call()) + STASH.rows(_tell)


## 再按一下收起来
func _tell(id: String) -> void:
	_note = "" if _note == id else id


## 超过六样：格子跟着选中的那件往左挪
func _from() -> int:
	return clampi(_at - SLOTS + 1, 0, maxi(0, _mine().size() - SLOTS))


func _may() -> bool:
	return not DevWarp.visible and not _mine().is_empty() and (not can.is_valid() or can.call())


func _process(delta: float) -> void:
	if shown and not _may():
		shown = false
	_k = move_toward(_k, 1.0 if shown else 0.0, delta / 0.16)
	_tag = move_toward(_tag, 1.0 if _may() and not shown else 0.0, delta / 0.2)
	_pop = maxf(0.0, _pop - delta)
	_board.visible = _k > 0.0 or _tag > 0.0
	if _board.visible:
		_board.queue_redraw()


func _say(path: String, pitch := 1.0) -> void:
	_voice.stream = load(path)
	_voice.volume_db = -14.0
	_voice.pitch_scale = pitch
	_voice.play()


func _flip() -> void:
	shown = not shown
	_note = ""
	_at = mini(_at, maxi(0, _mine().size() - 1))
	_say("res://audio/sfx/page_turn.wav", 1.15 if shown else 0.95)


func _use() -> void:
	_mine()[_at].act.call()
	_pop = 0.12
	_say("res://audio/sfx/pat.wav", 0.9)


func _slot(i: int) -> Rect2i:
	return Rect2i(BOX.position + Vector2i(10 + i * (CELL + GAP), 9), Vector2i(CELL, CELL))


func _unhandled_input(event: InputEvent) -> void:
	if not _may():
		return
	var key := event as InputEventKey
	var tap := event as InputEventMouseButton
	if key != null and key.pressed and not key.echo:
		if key.keycode == KEY_B:
			_flip()
		elif not shown:
			return
		elif key.keycode == KEY_ESCAPE:
			_flip()
		elif key.keycode in [KEY_LEFT, KEY_A, KEY_RIGHT, KEY_D]:
			_at = posmod(_at + (1 if key.keycode in [KEY_RIGHT, KEY_D] else -1), _mine().size())
			_note = ""
		elif key.keycode in [KEY_E, KEY_F, KEY_ENTER, KEY_KP_ENTER, KEY_Z, KEY_SPACE]:
			_use()
		get_viewport().set_input_as_handled()
	elif tap != null and tap.pressed and tap.button_index == MOUSE_BUTTON_LEFT:
		var p := Vector2i(tap.position)
		if not shown:
			if not BUTTON.grow(5).has_point(p):
				return
			_flip()
		elif not BOX.grow(4).has_point(p):
			_flip()
		else:
			var from := _from()
			for i in mini(SLOTS, _mine().size()):
				if _slot(i).grow(2).has_point(p):
					if _at != from + i: _note = ""
					_at = from + i
					_use()                   # 点一下就穿上，再点一下脱下
			if p.y > BOX.position.y + 42 and not _mine().is_empty():
				_use()
		get_viewport().set_input_as_handled()


func _pic(id: String) -> Texture2D:
	if not _art.has(id):
		var path := ART + id + ".png"
		_art[id] = load(path) if ResourceLoader.exists(path) else ImageTexture.create_from_image(Image.load_from_file(ProjectSettings.globalize_path(path)))
	return _art[id]


## 四个角各缺一格的框。
func _frame(r: Rect2i, edge: Color, fill: Color) -> void:
	_board.draw_rect(Rect2(r.position.x + 1, r.position.y, r.size.x - 2, r.size.y), edge)
	_board.draw_rect(Rect2(r.position.x, r.position.y + 1, r.size.x, r.size.y - 2), edge)
	_board.draw_rect(Rect2(r.grow(-1)), fill)


func _draw_board() -> void:
	if _tag > 0.0:
		_board.draw_texture(_pic("bag"), Vector2(BUTTON.position), Color(1, 1, 1, _tag * 0.85))
	if _k <= 0.0:
		return
	var ease := smoothstep(0.0, 1.0, _k)
	_board.draw_set_transform(Vector2(0, roundf((ease - 1.0) * 100.0)))      # 从屏幕上边落下来
	_frame(BOX, EDGE, FILL)
	var mine := _mine()
	_at = clampi(_at, 0, maxi(0, mine.size() - 1))
	var from := _from()
	for i in SLOTS:
		var r := _slot(i)
		var at := from + i
		var here := at == _at and at < mine.size()
		if here and _pop > 0.0:
			r.position.y += 1
		_frame(r, LIT if here else DIM, DARK)
		if at >= mine.size():
			continue
		_board.draw_texture(_pic(mine[at].id), Vector2(r.position) + Vector2(3, 3))
		if mine[at].get("hot", false):                                            # 偷来的：左上角折一个红角
			for k in 5:
				_board.draw_rect(Rect2(r.position.x + 1, r.position.y + 1 + k, 5 - k, 1), HOT)
		if int(mine[at].get("n", 1)) > 1:
			_board.draw_string(UITheme.font(), Vector2(r.end.x - 9, r.end.y - 3), str(mine[at].n), HORIZONTAL_ALIGNMENT_LEFT, -1, 14, LIT)
		if mine[at].on.call():                                                    # 穿着：右下角别着一枚黄铜扣
			_board.draw_rect(Rect2(r.end.x - 8, r.end.y - 7, 4, 4), DARK)
			_board.draw_rect(Rect2(r.end.x - 7, r.end.y - 7, 3, 3), BRASS)
			_board.draw_rect(Rect2(r.end.x - 7, r.end.y - 7, 1, 1), LIT)
	if not mine.is_empty():
		var one: Dictionary = mine[_at]
		var font := UITheme.font()
		var y := BOX.position.y + 60
		_board.draw_string(font, Vector2(BOX.position.x + 12, y), I18n.row_text(one.name), HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color("d5dfd6"))
		var does := ("E  " + I18n.row_text(one.undo if one.on.call() else one.use)).strip_edges()
		_board.draw_string(font, Vector2(BOX.end.x - 12 - ceilf(font.get_string_size(does, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x), y), does, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, LIT)
		if one.get("hot", false):
			var word := BOOK.word("hot")
			var wide := BOOK.wide(I18n.row_text(one.name)) + BOOK.wide(word) + 54.0
			if wide <= BOX.size.x:
				_board.draw_string(font, Vector2(BOX.end.x - 30 - BOOK.wide(word), y), word, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, HOT)
		if _note != "" and _note == one.id:
			_draw_note()
	_board.draw_set_transform(Vector2.ZERO)


func _draw_note() -> void:
	var row: Array = BOOK.thing(_note).get("note", [])
	var words := BOOK.word("left").format({"n": STASH.card}) if _note == "member" else BOOK.line(row) if row else ""
	if words == "":
		return
	var lines := BOOK.fold(words, BOX.size.x - 24.0)
	_frame(Rect2i(BOX.position.x, BOX.end.y + 3, BOX.size.x, lines.size() * 16 + 8), EDGE, FILL)
	for i in lines.size():
		_board.draw_string(UITheme.font(), Vector2(BOX.position.x + 12, BOX.end.y + 19 + i * 16), lines[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color("d5dfd6"))
