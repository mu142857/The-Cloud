extends Node2D
## 商业城站的机械翻牌。行情只是站内新闻，和背包、持仓无关。
signal closed
signal clicked
const COMPANIES := [
	["Interstellar Transit", "星际运输", "Transit interstellaire"],
	["Legal Services", "法务服务", "Services juridiques"],
	["Pure Water", "纯净水业", "Eau pure"],
	["Real Estate", "星际置业", "Immobilier"],
	["Finance", "金融", "Finance"],
	["Private Prisons", "私营监狱", "Prisons privées"],
	["Holdings", "控股", "Participations"]
]
const TAPE := [-4, 4, 2, -3, 3, -2, 0]
const GOLD := Color("efbe77")
const INK := Color("141927")
const PAPER := Color("e1e0c4")
const OWNER := ["Big Oscar", "大奥斯卡", "Grand Oscar"]
const HEADLINE := ["Another shuttle at the wrong stop", "又一班车把乘客送错了站", "Encore une navette au mauvais arrêt"]
const NOTE := ["Almost back to even", "还差一点回本", "Presque à l’équilibre"]
const ROW := 20
const TOP := 56
var cursor := 0
var stamps := 0
var flap := -1
var elapsed := 0.0

func _process(delta: float) -> void:
	if flap < 0: return
	elapsed += delta
	if elapsed >= 0.22: flap = -1
	queue_redraw()

func _flip() -> void:
	flap = cursor
	elapsed = 0.0
	stamps ^= 1 << cursor
	if stamps & (1 << cursor) and stamps != 127:
		while stamps & (1 << cursor): cursor = (cursor + 1) % 7
	clicked.emit()
	queue_redraw()

func handle(event: InputEvent) -> void:
	if event is InputEventMouse:
		var at: Vector2 = event.position
		var i := floori((at.y - TOP) / ROW)
		var hit := at.x >= 24 and at.x < 348 and i >= 0 and i < 7
		if hit and cursor != i:
			cursor = i
			queue_redraw()
		if event is InputEventMouseButton and event.pressed:
			if event.button_index == MOUSE_BUTTON_RIGHT or (event.button_index == MOUSE_BUTTON_LEFT and not hit):
				closed.emit()
			elif event.button_index == MOUSE_BUTTON_LEFT:
				_flip()
	elif event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_UP, KEY_W: cursor = (cursor + 6) % 7
			KEY_DOWN, KEY_S: cursor = (cursor + 1) % 7
			KEY_E, KEY_F, KEY_SPACE, KEY_ENTER, KEY_Z: _flip()
			KEY_ESCAPE, KEY_X: closed.emit()
		queue_redraw()

func _type(x: int, y: int, words: String, color: Color) -> void:
	draw_string(UITheme.font(), Vector2(x,y), words, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, color)

func _draw() -> void:
	var found := stamps == 127 and (flap < 0 or elapsed >= 0.11)
	draw_rect(Rect2(22,22,342,223),Color("0d0e19a8"))
	draw_rect(Rect2(15,15,342,223),Color("6e4534"))
	draw_rect(Rect2(16,16,340,221),GOLD,false,1)
	draw_rect(Rect2(19,19,334,215),INK)
	_type(29,36,I18n.row_text(["OSCAR EXCHANGE", "奥斯卡证券交易所", "BOURSE OSCAR"]),GOLD)
	_type(235,36,"KAKA  +15%",GOLD)
	_type(332,36,"X",PAPER)
	for i in 7:
		var y := TOP + i * ROW
		var show := bool(stamps & (1 << i))
		var fold := 0.0
		if i == flap:
			fold = sin(PI * elapsed / 0.22)
			if elapsed < 0.11: show = not show
		var lit := i == cursor
		draw_rect(Rect2(24,y,322,ROW-2),Color("424252") if lit else Color("222a39"))
		draw_rect(Rect2(24,y,3,ROW-2),GOLD if lit or found else Color("495564"))
		_type(32,y+14,"0%d" % (i+1),GOLD if lit else Color("89929c"))
		_type(56,y+14,I18n.row_text(COMPANIES[i]),PAPER)
		var h := roundi(8 * (1 - fold))
		draw_rect(Rect2(213,y+9-h,130,h*2),Color("71442f") if show else INK)
		if h < 6: continue
		if show:
			_type(222,y+14,I18n.row_text(OWNER),GOLD)
			draw_rect(Rect2(318,y+2,17,14), Color("4b3028"))
			draw_rect(Rect2(319,y+2,15,14), GOLD, false)
			_type(323,y+14,"K",GOLD)
		else:
			var delta: int = TAPE[i]
			var tint := Color("f58768") if delta < 0 else Color("88d1bb") if delta > 0 else PAPER
			for j in 9:
				var v := roundi(delta * (j-4) * 0.28)
				draw_rect(Rect2(223+j*6,y+8-v,5,2),tint)
			_type(297,y+14,"%+d%%" % delta,tint)
	_type(30,51,I18n.row_text(HEADLINE),Color("9ab3be"))
	_type(28,212,I18n.row_text(["↑↓   E  Owner    Esc  Close","↑↓  E 查股东    Esc 收起","↑↓   E  Propriétaire    Esc  Fermer"]),GOLD)
	draw_rect(Rect2(27,216,318,16),Color("ccac79"))
	_type(34,229,I18n.row_text(["Good thing I diversified.", "幸好我分散了风险。", "Heureusement que j’ai diversifié."]) if found else I18n.row_text(NOTE),INK)
