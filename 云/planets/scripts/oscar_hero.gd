extends Hero
## 奥斯卡星上的主角：走路全是 Hero，只多一样，穿着律师袍（oscar_robe.gd 的 worn）的时候换一套图。
## 车站、法务部街、地铁、事务所都用它；事务所里坐下、说话那些姿势在 oscar_office/body.gd。
## 袍子比大衣长：站着多六行，坐着多十七行，盖住触手根，只露出尖。
const ROBE := preload("res://planets/scripts/oscar_robe.gd")
const TALL := 76                       # hero.png、robe 一格的高，上头比 hero_small 多四行
const SIT := [0, 10, 13, 21, 24]       # robe_sit 里有的那几行

## 用 hero.png 排法的第几行第几格；x = -1 就是平时站着走路的样子。
var pose := Vector2i(-1, -1)
var big: Texture2D                     # 没穿袍子时那些姿势从哪张图拿
var _on := false


func _ready() -> void:
	ROBE.wake()
	_on = ROBE.worn
	super()


## 坐着、悬着的那种长下摆。
func _low() -> bool:
	return _on and carried and (pose.x < 0 or pose.x in SIT)


## 这一格画到第几行为止：刚离地的时候长下摆一行一行放下来，不会穿到地底下。
func _rows() -> int:
	if not _low() or is_nan(_floor):
		return TALL
	return clampi(64 + int(_floor - _y), 64, TALL)


func _paint() -> void:
	if _on != ROBE.worn:               # 刚穿上、刚脱下：下摆荡一下
		_on = ROBE.worn
		_hem_v += 46.0 * facing
	super()
	var posed := pose.x >= 0
	var low := _low()
	var sheet: Texture2D = SHEET
	if _on:
		sheet = ROBE.art(("robe_sit" if low else "robe") if posed else "robe_small")
	elif posed:
		sheet = big
	if _spr.texture != sheet:
		_spr.texture = sheet
	var tall := TALL if _on or posed else FRAME.y
	var top := (pose.x if posed else 1 if low else 0) * tall
	if tall == TALL:
		var x := float(pose.y * FRAME.x) if posed else _spr.region_rect.position.x
		_spr.region_rect = Rect2(x, top, FRAME.x, _rows())
		_spr.position.y -= 4.0
		top += 4
	# 下摆的着色器按整张图的行数认腰带和下摆，换了格子要跟着挪
	_coat.set_shader_parameter("belt", top + 41.0)
	_coat.set_shader_parameter("hem", top + (71.0 if low else 60.0 if _on else 54.0))


func _hem() -> int:
	if not _on:
		return super()
	return super() + (_rows() - 59 if _low() else 6)


## 袍子里头那一截触手不许从布边上拐出去。
func _bend(l: Leg, delta: float) -> void:
	super(l, delta)
	if not _on or carried:
		return
	for i in N:
		if l.nodes[i].y < _y - 6.0:
			l.nodes[i].x = clampf(l.nodes[i].x, _x - 13.0, _x + 13.0)
