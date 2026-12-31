extends Node2D
## 站在店里的店主：古董店鼹鼠、帽子店企鹅（和量头的麋鹿）、俱乐部长颈鹿、典当行猫头鹰、洗澡水河马、擦鞋蜗牛。
## 会员柜台、食堂、拍卖行的那三位本来就画在店里，不归这里。
## 图是 tools/oscar_shops/pack.py 出的，一人一行：0-7 平时喘气，8、9 换过去，10-17 看不见你的时候喘气，18-25 护着包。
const BOOK := preload("res://planets/scripts/oscar_mall/shops/book.gd")
const STASH := preload("res://planets/scripts/oscar_mall/shops/stash.gd")
const BREATH := 0.27
const TICKER := Vector2(1686, 1209)          # 俱乐部门楣上的行情牌
const TAPE := Vector2(914, 1300)             # 量头的软尺
const TURN := 0.24                           # 从看着你到看不见你，几秒
## 平时几秒、看不见你几秒。没写的一直是平时。
const HABIT := {"antique": [5.0, 3.4], "hats": [4.2, 2.8], "club": [4.6, 3.0], "pawn": [7.0, 2.0]}

var cast: Dictionary
var origin := Vector2.ZERO
var clock := 0.0
var held := ""                               # 正在跟谁说话：说着的时候他看着你，选单开着照样走神
var _since := {}                             # 从什么时候起重新算：话刚说完，先看你一会儿
var _u := {}                                 # 看不见你有几成
var _sheet: Texture2D
var _tape: Texture2D
var _board: Texture2D


func build(chen_z: int) -> void:
	name = "店主"
	cast = BOOK.all().cast
	z_index = chen_z - 5
	_sheet = BOOK.pic(BOOK.ART + "店主.png")
	_tape = BOOK.pic(BOOK.ART + "软尺.png")
	_board = BOOK.pic(BOOK.ART + "行情牌.png")


## 这会儿看不看得见你。偷的时候问这个。刚开始转头还不算。
func blind(id: String) -> bool:
	return float(_u.get(id, 0.0)) >= 1.0


func guards(id: String) -> bool:
	return STASH.wary.has(id)


## 从头数：先看着你几秒，再走神
func settle(id: String) -> void:
	_since[id] = clock


func sync(o: Vector2, t: float, dt: float) -> void:
	origin = o
	clock = t
	for id: String in HABIT:
		var h: Array = HABIT[id]
		var from: float = _since.get(id, -float(h[0]) * 0.37 * id.length())
		var off: bool = id != held and not guards(id) and fposmod(t - from, h[0] + h[1]) > h[0]
		_u[id] = move_toward(float(_u.get(id, 0.0)), 1.0 if off else 0.0, dt / TURN)
	queue_redraw()


func _seen(at: Vector2) -> bool:
	return at.x > origin.x - 80.0 and at.x < origin.x + 560.0 and at.y > origin.y - 4.0 and at.y < origin.y + 380.0


func _draw() -> void:
	if _seen(TICKER + Vector2(0, 100)):
		var rows := 4
		var tall := _board.get_height() / float(rows)
		draw_texture_rect_region(_board, Rect2(TICKER, Vector2(_board.get_width(), tall)), Rect2(0, int(clock / 2.6) % rows * tall, _board.get_width(), tall))
	var size := Vector2(cast.cell[0], cast.cell[1])
	var calm := int(cast.calm)
	for i in (cast.who as Array).size():
		var one: Dictionary = cast.who[i]
		var at := Vector2(one.at[0], one.at[1])
		if not _seen(at):
			continue
		var u := float(_u.get(one.id, 0.0))
		var breath := int(fposmod(clock * BREATH * (1.0 + fposmod(at.x * 0.13, 0.4)) + at.x * 0.37, 1.0) * calm)
		var n := breath if u <= 0.0 else calm + int(cast.turn) + breath if u >= 1.0 else calm + int(u >= 0.5)
		if guards(one.id):
			n = int(cast.guard) + breath
		draw_texture_rect_region(_sheet, Rect2(Vector2(at.x - size.x / 2.0, at.y + 1.0 - size.y), size), Rect2(Vector2(n, i) * size, size))
		if one.id == "hats_客" and not guards("hats"):      # 护着包的时候他把软尺收起来了
			draw_texture(_tape, TAPE)
