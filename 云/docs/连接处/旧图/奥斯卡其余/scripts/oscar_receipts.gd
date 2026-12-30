extends Node2D
## 法务部 · 两张票的机号。旧票夹在左边，右边的纸条沿槽滑动。
## 两张的三处半孔对齐时合拢压纸夹。未对上随时可收回，再打开保留上次位置。
signal closed
signal matched
signal rustle

const PIX := preload("res://planets/scripts/pixel_draw.gd")
const FOLIO := preload("res://planets/art/oscar/law/folio.png")
const OLD := preload("res://planets/art/oscar/law/old.png")
const NEW := preload("res://planets/art/oscar/law/new.png")
const INK := Color("402d34")
const NAVY := Color("173743")
const CREAM := Color("fae6ba")
const COPPER := Color("d49a62")
const CLOSE := Rect2(382,36,31,26)
const SLOT := Rect2(239,35,167,201)
const HOLES := [34,53,108]
const TOP := 67
const STEP := 8
const LIMIT := 32

var offset_y := LIMIT
var paper_y := float(LIMIT)
var grip := INF
var locked := false
var press := 0.0
var opened := 0.0
var single := false

func unfold(own_only := false) -> void:
	single = own_only
	opened = 0.0
	grip = INF
	visible = true
	queue_redraw()

func _fold() -> void:
	visible = false
	grip = INF
	closed.emit()

func _slide(y: float) -> void:
	if locked or single: return
	var to := clampi(roundi(y / STEP) * STEP, -LIMIT, LIMIT)
	if to != offset_y:
		offset_y = to
		rustle.emit()

func handle(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		if grip != INF:
			var y: float = event.position.y-grip
			_slide(0.0 if absf(y) < 6.0 else y)
	elif event is InputEventMouseButton:
		if not event.pressed:
			if event.button_index == MOUSE_BUTTON_LEFT: grip = INF
			return
		match event.button_index:
			MOUSE_BUTTON_RIGHT: _fold()
			MOUSE_BUTTON_WHEEL_UP: _slide(offset_y - STEP)
			MOUSE_BUTTON_WHEEL_DOWN: _slide(offset_y + STEP)
			MOUSE_BUTTON_LEFT:
				if single or locked or CLOSE.has_point(event.position) or not Rect2(57,27,366,214).has_point(event.position):
					_fold()
				elif SLOT.has_point(event.position):
					grip = event.position.y - offset_y
	elif event is InputEventKey and event.pressed:
		match event.keycode:
			KEY_ESCAPE, KEY_X: _fold()
			KEY_UP, KEY_W: _slide(offset_y - STEP)
			KEY_DOWN, KEY_S: _slide(offset_y + STEP)
			KEY_E, KEY_F, KEY_ENTER, KEY_Z, KEY_SPACE:
				if not event.echo: _fold()

func _process(dt: float) -> void:
	if not visible: return
	opened += dt
	paper_y = move_toward(paper_y,offset_y,dt*210)
	if not single and not locked and offset_y == 0 and paper_y == 0.0 and grip == INF:
		locked = true
		matched.emit()
	if locked and not single: press = minf(1.0,press+dt*1.75)
	queue_redraw()

func _type(x: int, y: int, words: String, color: Color) -> void:
	draw_string(UITheme.font(),Vector2(x,y),words,HORIZONTAL_ALIGNMENT_LEFT,-1,14,color)

func _center(x: int, y: int, words: String, color: Color) -> void:
	_type(x-roundi(UITheme.font().get_string_size(words,HORIZONTAL_ALIGNMENT_LEFT,-1,14).x/2), y, words, color)

func _ticket(old: bool, y: int) -> void:
	var x := 97 if old else 240
	var mid := x + (68 if old else 75)
	var ink := INK if old else NAVY
	draw_texture(OLD if old else NEW,Vector2(x,y))
	_center(mid,y+19,I18n.row_text(["MAYOR", "市长", "MAIRE"] if old else ["YOU", "你", "VOUS"]),ink)
	_center(mid,y+44,I18n.row_text(["Years ago", "多年前", "Il y a des années"] if old else ["Today", "今天", "Aujourd'hui"]),ink)
	_center(mid,y+61,I18n.row_text(["Tip  15%", "小费  15%", "Pourboire 15%"]),ink)
	var stamp := Color("913f31") if old else Color("156564")
	draw_rect(Rect2(mid-59,y+73,118,20),stamp,false,1.0)
	_center(mid,y+88,I18n.row_text(["Still in transit","仍在途中","En transit"] if old else ["Arrived","已到站","Arrivée"]),stamp)
	# 先夹牢，再让复写联向左卷回去。盖住的旧戳从右侧逐字露出来。
	if old and press < 0.94:
		var width := roundi(116*(1.0-smoothstep(0.30,0.94,press)))
		draw_rect(Rect2(mid-58,y+74,width,18),Color("bc985e"))
		for i in range(floori(width/12.0)):
			PIX.line(self,Vector2(mid-57+i*12,y+90),Vector2(mid-48+i*12,y+75),3,Color("d0ac70"))
		if width > 1:
			draw_rect(Rect2(mid-60+width,y+74,2,18),Color("f4da9f"))
	if old and press < 0.55:
		for j in range(-21,23,7):
			draw_rect(Rect2(mid+j,y+110,4,2),Color("a37c57"))
	else:
		_center(mid,y+114,I18n.row_text(["Unit", "接收机", "Borne"])+"  R-07", ink)

func _draw() -> void:
	draw_rect(Rect2(0,0,480,270),Color("070d19a8"))
	if single:
		var top := 66+roundi(35*pow(maxf(0,1-opened*5),2))
		draw_rect(Rect2(173,top+4,143,136),Color("0b101aac"))
		draw_set_transform(Vector2(-72,0))
		_ticket(false,top)
		draw_set_transform(Vector2.ZERO)
		_center(240,top+22+136,I18n.row_text(["Arrival receipt", "到站收据", "Reçu d'arrivée"]),CREAM)
		return
	draw_texture(FOLIO,Vector2(57,27))
	_type(81,42,I18n.row_text(["FILE  03","案卷 03","DOSSIER 03"]),CREAM)
	_type(395,54,"X",CREAM)
	# 暖色铆钉在票下。对上的瞬间，两个半圆先透光，再落下压纸夹。
	for y: int in HOLES:
		PIX.disc(self,Vector2(240,TOP+y),5,Color("ffd277") if absf(paper_y)<2 else Color("875840"))
	_ticket(true,TOP)
	var y := TOP + roundi(paper_y)
	_ticket(false,y)
	var spring := 0 if locked or grip != INF else roundi(2*sin(opened*4))
	for i in range(-4,5):
		draw_rect(Rect2(393,134+i*STEP,6 if i==0 else 4,1),COPPER)
	draw_rect(Rect2(378,y+58+spring,19,21),INK)
	draw_rect(Rect2(378,y+57+spring,18,19),COPPER)
	for i in 3: draw_rect(Rect2(382,y+62+i*4+spring,10,1),INK)
	if locked:
		var clip := roundi(22*smoothstep(0,0.45,press))
		draw_rect(Rect2(189,44,102,clip),Color("925437"))
		draw_rect(Rect2(193,44,94,clip),COPPER)
		draw_rect(Rect2(196,44,88,2),CREAM)
		if press>0.55:
			_center(240,60,I18n.row_text(["Same unit", "同一台接收机", "Même borne"]),INK)
			_center(240,227,I18n.row_text(["R-07   ·   Filed", "R-07   ·   已留底", "R-07   ·   Archivé"]),CREAM)
	else:
		_center(165,227,I18n.row_text(["W/S   Slide", "W/S   滑动票根", "W/S   Glisser"]),CREAM)
