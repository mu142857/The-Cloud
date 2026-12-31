extends RefCounted
## 偷窃界面上面那一条里的店主。图是 tools/oscar_shops/pack.py 出的 偷/<店>/半身像.png：一行一种神态，五列依次是身子、手、头（闭嘴、半开、张开）。
## 三层各动各的：喘气、点头、说话张嘴。走神的时候他就是看不见你的那个样子，起疑、低头看包、抓到你的手都会换过来，中间过一下。
## 只管画。走神几成、手到哪了、在说什么，都问 steal_game.gd（g）。
const BOOK := preload("res://planets/scripts/oscar_mall/shops/book.gd")
const CELL := Vector2(360, 160)
const STRIP := Vector2(944, 152)              # 店里那张底图，图上一点 = 半格
const LEFT := 161.0                          # 半身像从立绘框左边多远开始
const EDGE := 466.0                          # 说话框最右到哪
enum {BLIND, TURN, LOOK, DOWN, DOUBT, BLINK, CATCH}
const TURN_SEC := 0.14                       # 从看不见到看得见，中间过一下
const STARE_SEC := 1.8                       # 没挑准时候：一打开他正看着你
## 说话框左边在哪、最宽多少。俱乐部那位右边是行情牌，话短就让开它。
const SAY := {"antique": [324.0, 128.0], "hats": [338.0, 114.0], "club": [386.0, 66.0]}
const WIDE := [330.0, 122.0]

var id := ""
var pose := LOOK
var _to := LOOK
var _turn := 0.0
var _was := 0.0
var _sheet: Texture2D
var _room: Texture2D


func _init(k: String) -> void:
	id = k
	_sheet = BOOK.pic(BOOK.ART + "偷/%s/半身像.png" % k)
	_room = BOOK.pic(BOOK.ART + "偷/%s/店里.png" % k)


## 这会儿该是什么神态
func mood(g: Control) -> int:
	if g._hook == "caught" or g._end == "caught":
		return CATCH
	if g.mode == "result":
		return LOOK
	if g._chat == "peek" or g._reach != "" or g._peek_t > 0.0:
		return DOWN
	if g._sus_t > 0.0 or g.cue == "stare" and g._cue_t < STARE_SEC:
		return DOUBT
	if g._react_t > 1.0:                      # 少了一样：放下来听一下，又忙他的去了
		return TURN
	return LOOK if g._attn < g.PEEK_WARN else BLIND


func _step(g: Control) -> void:
	var dt := clampf(g._t - _was, 0.0, 0.1)
	_was = g._t
	var want := mood(g)
	if want != _to:
		_turn = TURN_SEC if (want == BLIND) != (_to == BLIND) else 0.0
		_to = want
	_turn = maxf(0.0, _turn - dt)
	pose = TURN if _turn > 0.0 else _to
	if pose == LOOK and g._blink_t < 0.0:
		pose = BLINK


func draw(g: Control, o: Vector2) -> void:
	_step(g)
	g._cv.draw_texture_rect(_room, Rect2(o, STRIP * 0.5), false)
	# 肩膀先起来，头慢半拍；每次半格，就是图上一点
	var beat := int(g._t / 0.22) % 8
	var breath: int = [0, 0, 1, 2, 2, 2, 1, 0][beat]
	var nod: int = [0, 0, 0, 1, 2, 2, 2, 1][beat]
	var mouth: int = [0, 1, 1, 2, 2][g._jaw()]
	var body: Vector2 = o + Vector2(LEFT, 0) + (g._body_at as Vector2).round() * 0.5
	var head: Vector2 = body + (g._head_at as Vector2).round() * 0.5 + Vector2(0, -0.5 * nod + (0.5 if mouth == 2 else 0.0))
	body.y -= 0.5 * breath
	_part(g, 0, body, o.y)
	_part(g, 2 + mouth, head, o.y)
	_part(g, 1, body, o.y)


## 抬起来的那几格底下不露缝（图比框高 8 点），上下多出来的都裁掉
func _part(g: Control, col: int, at: Vector2, top: float) -> void:
	var cut := maxf(0.0, (top - at.y) * 2.0)
	var tall := minf(CELL.y, (top - at.y) * 2.0 + STRIP.y) - cut
	g._cv.draw_texture_rect_region(_sheet, Rect2(at + Vector2(0, cut * 0.5), Vector2(CELL.x, tall) * 0.5), Rect2(Vector2(col * CELL.x, pose * CELL.y + cut), Vector2(CELL.x, tall)))


func _room_for(s: String) -> Array:
	var how: Array = SAY[id]
	return WIDE if id == "club" and BOOK.fold(s, how[1]).size() > 3 else how


func rows(s: String) -> Array:
	return Array(BOOK.fold(s, _room_for(s)[1]))


func say_x(lines: Array) -> float:
	var how: Array = SAY[id]
	return how[0] if id != "club" or lines.all(func(l: String) -> bool: return BOOK.wide(l) <= how[1]) else WIDE[0]
