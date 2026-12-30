extends CanvasLayer
## 奥斯卡星上随身的小栏：按 B、或者点右上角的小包打开。车站、法务部街、地铁、事务所、商业城各挂一个，挂在暂停菜单后面，它先接输入。
## 以后加收据、会员卡：在 _items 里照律师袍添一条，图放 art/oscar/bag/<id>.png（24×24）。没有的东西不占格子。
## 打开的时候场景自己别走路：在 _process 里看 shown。can 是场景给的，说现在能不能打开。
const ROBE := preload("res://planets/scripts/oscar_robe.gd")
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
	return _items.filter(func(one: Dictionary) -> bool: return one.have.call())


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
			for i in _mine().size():
				if _slot(i).grow(2).has_point(p):
					_at = i
					_use()                   # 点一下就穿上，再点一下脱下
			if p.y > BOX.position.y + 42:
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
	for i in SLOTS:
		var r := _slot(i)
		var here := i == _at and i < mine.size()
		if here and _pop > 0.0:
			r.position.y += 1
		_frame(r, LIT if here else DIM, DARK)
		if i >= mine.size():
			continue
		_board.draw_texture(_pic(mine[i].id), Vector2(r.position) + Vector2(3, 3))
		if mine[i].on.call():                                                    # 穿着：右下角别着一枚黄铜扣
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
	_board.draw_set_transform(Vector2.ZERO)
