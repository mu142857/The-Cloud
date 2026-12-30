extends Control
## 自动售票机的整屏界面。2026-12-29，作者：「你首先要一个比较好的一个车站卖票的界面，自动售卖机的」。
## 作者：「你直接打开地图然后我选择目的地啊，和买票的界面在一起」：打开就是线路图，不替玩家选站，车门口没票也开这一张。
## 选站 → 按键 → 投币 → 齿轮和纸带转 → 票吐出来 → 收走。确认以后约 2 秒，再按一次快三倍。
## 图都在 planets/art/oscar/metro/，tools/oscar_metro_art.py 画的；NODES、WAYS 和各块的位置跟那里的一样，要改两边一起改。
## 钱不够：票价和余额变红、抖一下，大键换成「先坐后付」，再按就先欠着上车。所以没钱也不会困在站里。
## 整个过程只由 run 这一个钟推着走，画面是它的函数，快进就是把钟拨快。
signal done(bought: bool)

const PIX := preload("res://planets/scripts/pixel_draw.gd")
const FARE := preload("res://planets/scripts/oscar_metro/fare.gd")
const NODES := {"terminal": Vector2(168, 66), "central": Vector2(168, 116), "visit": Vector2(78, 164), "law": Vector2(258, 164)}
const ORDER := ["terminal", "central", "visit", "law"]
const WAYS := {
	"terminal-central": [Vector2(168, 66), Vector2(168, 116)],
	"terminal-visit": [Vector2(168, 66), Vector2(54, 66), Vector2(38, 82), Vector2(38, 148), Vector2(54, 164), Vector2(78, 164)],
	"terminal-law": [Vector2(168, 66), Vector2(282, 66), Vector2(298, 82), Vector2(298, 148), Vector2(282, 164), Vector2(258, 164)],
	"central-visit": [Vector2(168, 116), Vector2(94, 116), Vector2(78, 132), Vector2(78, 164)],
	"central-law": [Vector2(168, 116), Vector2(242, 116), Vector2(258, 132), Vector2(258, 164)],
	"visit-law": [Vector2(78, 164), Vector2(258, 164)],
}
## 站名和票价：[中线, 上, 最左, 最右]。居中放，碰到边就往里让。
const LABELS := {"terminal": [230, 76, 178, 300], "central": [168, 131, 90, 246], "visit": [78, 179, 35, 210], "law": [258, 179, 120, 300]}
const ROOM := 112.0                  # 折跃站的站名和票价写在一行最多这么宽，再宽就碰到右边那条线
const LCD := Rect2(336, 47, 122, 66)
const WHEEL := Vector2(366, 153)
const SLOT := Vector2(434, 151)
const KEY := Rect2(336, 192, 122, 26)
const TRAY := Rect2(70, 212, 196, 50)
const PLATE := Rect2(284, 232, 178, 29)
const LIT := 420.0                   # 灯一秒亮多少像素
const DIM := Color("#8c7a70")
const GOLD := Color("#f0cf94")
const PAPER := Color("#ecdcbc")
const RED := Color("#ff8a6b")
const HERE_BLUE := Color("#a9bccb")
const INK := Color("#4a2a20")
# 一步步什么时候开始、什么时候完
const PRESS := 0.18
const COIN := Vector2(0.18, 0.60)
const TURN := Vector2(0.52, 1.50)
const PRINT := Vector2(0.98, 1.55)
const LIFT := Vector2(1.60, 2.00)
const HOLD := 1.3
const TAKE := 0.30

var from := "central"
var pick := ""
var run := -1.0                      # 确认以后走的钟；-1 = 还在选
var take := -1.0
var haste := 1.0
var quit := false                    # 是按 Esc 走的：票买了也留在手里，不接着上车
var owe := false
var _before := 0                     # 付钱以前有多少
var _after := 0
var _paid := {}                      # 吐出来的那张票
var _shown := -1.0                   # 整台机器滑上来多少：0 看不见，1 到位
var _leaving := false
var _clock := 0.0
var _glow := 0.0                     # 灯亮到哪了
var _way: PackedVector2Array
var _ways: PackedVector2Array         # 从本站能去的每一条线
var _bill := []                       # 付钱那一刻屏上的那一行，转齿轮时不变
var _shake := 0.0
var _closed_flash := 0.0
var _gear := 0.0
var _heard := {}
var _tex := {}
var _base := Vector2.ZERO
var _font: Font
var _voice := AudioStreamPlayer.new()
var _voice2 := AudioStreamPlayer.new()


func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	size = Vector2(480, 270)
	mouse_filter = Control.MOUSE_FILTER_STOP
	_font = UITheme.font()
	for n in ["panel", "panel_lip", "key", "gears", "medals", "ticket", "ticket_owed", "coin"]:
		_tex[n] = FARE.art(n)
	for v: AudioStreamPlayer in [_voice, _voice2]:
		v.bus = "SFX"
		v.volume_db = -9.0
		add_child(v)
	_shown = 0.0
	pick = FARE.ticket_to(from)                                # 手里有票才先选中那站，不然等玩家自己选
	for id: String in ORDER:
		if _can(id):
			_ways.append_array(_line(id))
	_route()
	_say("open")


func _say(name: String, other := false) -> void:
	var clip: AudioStream = FARE.sound(name)
	var v := _voice2 if other else _voice
	if clip != null:
		v.stream = clip
		v.play()


func _can(id: String) -> bool:
	return id != from and FARE.open_stop(id)


## 从本站到那一站的每一格像素。
func _line(id: String) -> PackedVector2Array:
	var out := PackedVector2Array()
	var pts: Array = WAYS.get(from + "-" + id, [])
	if pts.is_empty():
		pts = WAYS.get(id + "-" + from, []).duplicate()
		pts.reverse()
	for i in pts.size() - 1:
		var a: Vector2 = pts[i]
		var b: Vector2 = pts[i + 1]
		var n := int(maxf(absf(b.x - a.x), absf(b.y - a.y)))
		for j in n:
			out.append((a + (b - a) * j / n).round())
	return out


## 灯照着选中的那条亮。
func _route() -> void:
	_way = _line(pick)
	_glow = 0.0
	owe = false


func _choose(id: String) -> void:
	if run >= 0.0 or _leaving:
		return
	if id == from:
		return
	if not FARE.open_stop(id):
		_closed_flash = 1.0
		_say("no")
		return
	if id != pick:
		pick = id
		_route()
		_say("pick")


## 方向键照图上的位置走：从选中的站（没选就从本站）往那边找，偏得越少、越近的越先。
func _step(way: Vector2) -> void:
	var at: Vector2 = NODES[from if pick == "" else pick]
	var best := ""
	var least := INF
	for id: String in ORDER:
		var to: Vector2 = NODES[id] - at
		var ahead := to.dot(way)
		var cost := ahead + 3.0 * absf(to.dot(way.orthogonal()))
		if id != from and ahead > 0.0 and cost < least:
			least = cost
			best = id
	if best != "":
		_choose(best)


func _owned() -> bool:
	return pick != "" and FARE.ticket_to(from) == pick


func _confirm() -> void:
	if _leaving or _shown < 1.0:
		return
	if take >= 0.0:
		return
	if run >= LIFT.y:
		_pocket()
		return
	if run >= 0.0:
		haste = 3.0
		return
	if pick == "":                       # 还没选：屏抖一下，能去的站一起闪亮
		_shake = 1.0
		_say("no")
		return
	if _owned():
		_leave(true)
		return
	_bill = _fare_row()
	_before = FARE.money()
	if not FARE.buy(from, pick, owe):
		# 钱不够：红一下、抖一下，键换成先坐后付
		_shake = 1.0
		owe = true
		_say("no")
		return
	_after = FARE.money()
	_paid = FARE.ticket.duplicate()
	_heard.clear()
	haste = 1.0
	run = 0.0
	_say("key")


func _pocket() -> void:
	take = 0.0
	_say("take")


func _leave(bought := false) -> void:
	if _leaving:
		return
	_leaving = true
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_say("shut")
	var t := create_tween()
	t.tween_property(self, "_shown", 0.0, 0.22).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	await t.finished
	done.emit(bought or not _paid.is_empty())


func _once(at: float, name: String, other := false) -> void:
	if run >= at and not _heard.has(name):
		_heard[name] = true
		_say(name, other)


func _process(delta: float) -> void:
	if DevWarp.visible:
		return
	_clock += delta
	if not _leaving:
		_shown = move_toward(_shown, 1.0, delta / 0.32)
	_glow = minf(_glow + LIT * delta, _way.size())
	_shake = move_toward(_shake, 0.0, delta / 0.35)
	_closed_flash = move_toward(_closed_flash, 0.0, delta / 0.8)
	var turning := 0.0
	if run >= 0.0:
		run += delta * haste
		if run > TURN.x and run < TURN.y:
			turning = sin(clampf((run - TURN.x) / (TURN.y - TURN.x), 0.0, 1.0) * PI) * haste
		if not bool(_paid.get("owed", false)) and _after < _before:
			_once(COIN.y - 0.04, "coin")
		_once(TURN.x, "gears", true)
		_once(PRINT.x, "print")
		if run > LIFT.y + HOLD and take < 0.0:
			_pocket()
	_gear += delta * (1.2 + 26.0 * turning)
	if take >= 0.0:
		take += delta
		if take > TAKE:
			_leave(true)
	queue_redraw()


func _input(event: InputEvent) -> void:
	if DevWarp.visible or not is_visible_in_tree():
		return
	var key := event as InputEventKey
	if key != null:
		get_viewport().set_input_as_handled()
		if not key.pressed or key.echo:
			return
		match key.keycode:
			KEY_ESCAPE, KEY_X:
				quit = true
				_leave()
			KEY_LEFT, KEY_A:
				_step(Vector2.LEFT)
			KEY_RIGHT, KEY_D:
				_step(Vector2.RIGHT)
			KEY_UP, KEY_W:
				_step(Vector2.UP)
			KEY_DOWN, KEY_S:
				_step(Vector2.DOWN)
			KEY_E, KEY_F, KEY_SPACE, KEY_ENTER, KEY_KP_ENTER, KEY_Z:
				_confirm()
	elif event is InputEventScreenTouch:
		pass                                  # 触屏由引擎转成鼠标，别按两次


func _gui_input(event: InputEvent) -> void:
	var tap := event as InputEventMouseButton
	if tap == null or not tap.pressed or tap.button_index != MOUSE_BUTTON_LEFT or DevWarp.visible:
		return
	accept_event()
	if run >= 0.0:
		_confirm()
		return
	var at := tap.position
	for id: String in ORDER:
		if at.distance_to(NODES[id]) < 18.0 or _name_box(id).grow(3).has_point(at):
			if id == pick:                                    # 再点一次同一站就是买票
				_confirm()
			else:
				_choose(id)
			return
	if KEY.grow(5).has_point(at):
		_confirm()
	elif PLATE.grow(3).has_point(at) and at.x > PLATE.position.x + PLATE.size.x * 0.5:
		quit = true
		_leave()


# ---------------------------------------------------------------- 画

func _text(words: String, box: Rect2, color: Color, align := HORIZONTAL_ALIGNMENT_LEFT) -> void:
	draw_string(_font, (box.position + Vector2(0, _font.get_ascent(14))).round(), words, align, box.size.x, 14, color)


func _cell(name: String, at: Vector2, frame: Vector2i, cell: Vector2) -> void:
	draw_texture_rect_region(_tex[name], Rect2(at, cell), Rect2(Vector2(frame) * cell, cell))


func _ease(range_: Vector2) -> float:
	return smoothstep(range_.x, range_.y, run)


func _draw() -> void:
	var up := 1.0 - pow(1.0 - clampf(_shown, 0.0, 1.0), 3.0) if not _leaving else _shown
	draw_set_transform(Vector2.ZERO)
	draw_rect(Rect2(0, 0, 480, 270), Color(0.03, 0.015, 0.025, 0.72 * minf(1.0, up * 1.6)))
	var base := Vector2(0, roundf(270.0 * (1.0 - up)))
	if run > TURN.x and run < TURN.y:                         # 机器自己也跟着抖一格
		base.y += float(int(run * 22.0) % 2)
	_base = base
	draw_set_transform(base)
	draw_texture(_tex.panel, Vector2.ZERO)
	_text(I18n.row_text(["Oscar Metro", "奥斯卡地铁", "Métro Oscar"]), Rect2(150, 18, 180, 16), GOLD, HORIZONTAL_ALIGNMENT_CENTER)
	_draw_map()
	_draw_lcd()
	_cell("gears", WHEEL - Vector2(27, 27), Vector2i(int(_gear) % 12, 0), Vector2(55, 55))
	_draw_key()
	_draw_plate()
	_draw_coin()
	_draw_ticket()


func _wide(words: String) -> float:
	return _font.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x


func _here() -> String:
	return I18n.row_text(["You are here", "你在这里", "Vous êtes ici"])


## 写在站名后面的：能去的站是票价，本站是「你在这里」。金融街两边是线，那句写到站名下面；折跃站右边也是线，写不下的就换到第二行。
func _tag(id: String) -> String:
	if id == from and id != "central":
		return _here()
	if not _can(id):
		return ""
	if FARE.ticket_to(from) == id:
		return I18n.row_text(["paid", "已买", "payé"])
	return FARE.cash(FARE.price(from, id))


func _two_rows(id: String) -> bool:
	return id == "terminal" and _wide(FARE.stop_name(id)) + 6.0 + _wide(_tag(id)) > ROOM


func _name_box(id: String) -> Rect2:
	var box: Array = LABELS[id]
	var wide := _wide(FARE.stop_name(id))
	if _tag(id) != "" and not _two_rows(id):
		wide += 6.0 + _wide(_tag(id))
	return Rect2(roundf(clampf(box[0] - wide * 0.5, box[2], maxf(box[2], box[3] - wide))) if id != "terminal" else float(box[2]), box[1], wide, 16)


func _draw_map() -> void:
	var far := int(_glow)
	var idle := run < 0.0
	# 能去的站一起慢慢亮、慢慢暗；没选就按买票时一下亮足
	var beat := maxf(0.5 + 0.5 * sin(_clock * 3.0), _shake)
	if pick == "":
		for at in _ways:
			draw_rect(Rect2(at, Vector2.ONE), Color(0.90, 0.60, 0.29, 0.35 + 0.5 * beat))
	for i in far:                                             # 灯丝先亮
		draw_rect(Rect2(_way[i] - Vector2(1, 1), Vector2(3, 3)), Color("#a8622c"))
	for i in far:
		draw_rect(Rect2(_way[i], Vector2.ONE), Color("#f4bd6a"))
	var i := 14
	while i < _way.size() - 12:                               # 再一颗颗点着小灯
		if i < far:
			var fresh := far - i < 26
			draw_rect(Rect2(_way[i] - Vector2(2, 1), Vector2(5, 3)), Color("#d98f45"))
			draw_rect(Rect2(_way[i] - Vector2(1, 2), Vector2(3, 5)), Color("#d98f45"))
			draw_rect(Rect2(_way[i] - Vector2(1, 1), Vector2(3, 3)), Color("#fff0c4") if fresh or int(_clock * 9.0) % maxi(1, _way.size() / 11) == i / 11 else Color("#ffd58c"))
		i += 11
	for id: String in ORDER:
		var row := ORDER.find(id)
		var state := 0
		if id == from:
			state = 1
		elif not FARE.open_stop(id):
			state = 3
		elif id == pick and far >= _way.size():
			state = 2
		_cell("medals", NODES[id] - Vector2(12, 12), Vector2i(state, row), Vector2(25, 25))
		if _can(id) and state == 0 and idle:                      # 可选的站章像盏琥珀灯，选中的才是全亮
			var k := 0.72 + 0.28 * beat
			if pick == "":
				PIX.disc(self, NODES[id], 17, Color(0.95, 0.62, 0.28, 0.07 + 0.10 * beat))
				PIX.disc(self, NODES[id], 14, Color(0.95, 0.62, 0.28, 0.12 + 0.20 * beat))
			draw_texture_rect_region(_tex.medals, Rect2(NODES[id] - Vector2(12, 12), Vector2(25, 25)), Rect2(50, row * 25, 25, 25), Color(k, k * 0.82, k * 0.56))
		var box := _name_box(id)
		var color := PAPER if id == pick else (HERE_BLUE if id == from else (DIM if state == 3 else GOLD))
		_text(FARE.stop_name(id), box, color)
		if _tag(id) != "":
			_text(_tag(id), Rect2(box.position + Vector2(0, 14), Vector2(_wide(_tag(id)) + 2.0, 16)) if _two_rows(id) else box, PAPER if id == pick else (HERE_BLUE if id == from else Color("#c9a981")), HORIZONTAL_ALIGNMENT_RIGHT)
		if state == 3:
			_text(I18n.row_text(["Out of service", "暂停服务", "Hors service"]), Rect2(box.position + Vector2(0, 14), Vector2(120, 16)), Color("#8a4f4a").lerp(RED, _closed_flash))
	# 本站：铜章外面一圈冷光，旁边写着你在这里
	draw_arc(NODES[from] + Vector2(0.5, 0.5), 14.0, 0.0, TAU, 40, Color(0.72, 0.84, 0.92, 0.7), 1.0)
	if from == "central":
		_text(_here(), Rect2(118, 145, 100, 16), HERE_BLUE, HORIZONTAL_ALIGNMENT_CENTER)


func _row(line: int, name: Array, value: String, color: Color) -> void:
	var box := Rect2(LCD.position.x + 7, LCD.position.y + 22 * line + 3, LCD.size.x - 14, 16)
	_text(I18n.row_text(name), box, DIM)
	_text(value, box, color, HORIZONTAL_ALIGNMENT_RIGHT)


## 屏上中间那行：[字, 数]。换票时写要补多少、退多少，旧票原价抵掉。
func _fare_row() -> Array:
	if pick == "":
		return [["Fare", "票价", "Tarif"], "—"]
	if _owned():
		return [["Ticket", "车票", "Billet"], I18n.row_text(["In hand", "已买好", "En main"])]
	if FARE.ticket.is_empty():
		return [["Fare", "票价", "Tarif"], FARE.cash(FARE.price(from, pick))]
	var due: int = FARE.due(from, pick)
	return [["Refund", "退回", "Remboursé"] if due < 0 else ["Top-up", "补差价", "Supplément"], FARE.cash(absi(due))]


func _draw_lcd() -> void:
	var jolt := Vector2(roundf(sin(_shake * 26.0) * 3.0 * _shake), 0)
	draw_set_transform(_base + jolt)
	_text(FARE.stop_name(pick) if pick != "" else I18n.row_text(["Where to?", "选择目的地", "Où allez-vous ?"]), Rect2(LCD.position + Vector2(4, 3), Vector2(LCD.size.x - 8, 16)), GOLD, HORIZONTAL_ALIGNMENT_CENTER)
	var short := owe and run < 0.0
	var bill := _fare_row() if run < 0.0 else _bill
	_row(1, bill[0], bill[1], RED if short else (GOLD if _owned() and run < 0.0 else PAPER))
	var left := float(FARE.money())
	if run >= 0.0:
		left = lerpf(_before, _after, _ease(Vector2(COIN.y - 0.05, COIN.y + 0.35)))
	_row(2, ["Balance", "余额", "Solde"], FARE.cash(roundi(left)), RED if short or left < 0.0 else PAPER)
	draw_set_transform(_base)


func _draw_key() -> void:
	var down := run >= 0.0 and run < PRESS + 0.12
	var off := run >= PRESS + 0.12 or (run < 0.0 and pick == "")
	_cell("key", KEY.position, Vector2i(1 if down else (2 if off else 0), 0), KEY.size)
	var words := ["Buy", "买票", "Acheter"]
	if run < 0.0 and _owned():
		words = ["Done", "拿好了", "C’est bon"]
	elif owe and run < 0.0:
		words = ["Ride now, pay later", "先坐后付", "Payer plus tard"]
	elif run < 0.0 and pick != "" and not FARE.ticket.is_empty():
		words = ["Swap ticket", "换票", "Échanger"]
	_text(I18n.row_text(words), Rect2(KEY.position + Vector2(4, 7 if down else 4), Vector2(KEY.size.x - 8, 16)), DIM if off else (RED if owe and run < 0.0 else GOLD), HORIZONTAL_ALIGNMENT_CENTER)


func _draw_plate() -> void:
	var box := Rect2(PLATE.position + Vector2(6, 7), Vector2(PLATE.size.x - 12, 16))
	if run >= LIFT.y:
		_text(I18n.row_text(["E  Take ticket", "E  收好车票", "E  Prendre le billet"]), box, GOLD, HORIZONTAL_ALIGNMENT_CENTER)
	elif run >= 0.0:
		_text(I18n.row_text(["E  Hurry up", "E  快一点", "E  Accélérer"]), box, DIM, HORIZONTAL_ALIGNMENT_CENTER)
	else:
		_text(I18n.row_text(["←↑↓→  Stop", "←↑↓→  选站", "←↑↓→  Arrêt"]), box, Color("#c9a981"))
		_text(I18n.row_text(["Esc  Leave", "Esc  离开", "Esc  Sortir"]), box, Color("#c9a981"), HORIZONTAL_ALIGNMENT_RIGHT)


func _draw_coin() -> void:
	if run < COIN.x or run > COIN.y or bool(_paid.get("owed", false)) or _after >= _before:
		return
	var t := (run - COIN.x) / (COIN.y - COIN.x)
	var at: Vector2
	var frame := 0
	if t < 0.72:                                              # 从下面抛上来，翻着
		var k := t / 0.72
		at = Vector2(lerpf(492, SLOT.x, k), lerpf(280, SLOT.y - 3, k) - sin(k * PI) * 46.0)
		frame = int(k * 11.0) % 8
	else:                                                     # 立着滑进缝里
		at = SLOT + Vector2(0, -3)
		frame = 4
		var gone := (t - 0.72) / 0.28
		draw_texture_rect_region(_tex.coin, Rect2((at - Vector2(8, 8)).round(), Vector2(17, roundf(17.0 * (1.0 - gone)))), Rect2(4 * 17, roundf(17.0 * gone), 17, roundf(17.0 * (1.0 - gone))))
		return
	_cell("coin", (at - Vector2(8, 8)).round(), Vector2i(frame, 0), Vector2(17, 17))


func _draw_ticket() -> void:
	if run < PRINT.x:
		draw_texture(_tex.panel_lip, Vector2.ZERO)
		return
	# 一格一格往外吐，不是滑出来的：吐四下
	var out := clampf((run - PRINT.x) / (PRINT.y - PRINT.x), 0.0, 1.0) * 4.0
	var shown := (floorf(out) + smoothstep(0.0, 0.7, fposmod(out, 1.0))) / 4.0 if out < 4.0 else 1.0
	var lift := _ease(LIFT)
	var at := Vector2(93, lerpf(TRAY.position.y + 9.0 - 47.0, TRAY.position.y + 9.0, shown))
	if lift <= 0.0:
		var top := TRAY.position.y + 7.0
		var cut := roundf(maxf(0.0, top - at.y))
		var tex: Texture2D = _paper()
		draw_texture_rect_region(tex, Rect2(at.x, roundf(at.y) + cut, 150, 58 - cut), Rect2(0, cut, 150, 58 - cut))
		_print(at.round(), top)
		draw_texture(_tex.panel_lip, Vector2.ZERO)
		return
	draw_texture(_tex.panel_lip, Vector2.ZERO)
	var away := smoothstep(0.0, TAKE, take) if take >= 0.0 else 0.0
	draw_set_transform(Vector2.ZERO)
	draw_rect(Rect2(0, 0, 480, 270), Color(0.03, 0.015, 0.025, 0.5 * lift * (1.0 - away)))
	draw_set_transform(_base)
	at = at.lerp(Vector2(165, 101), lift).lerp(Vector2(165, 290), away * away).round()
	draw_rect(Rect2(at + Vector2(4, 5), Vector2(145, 56)), Color(0.02, 0.01, 0.015, 0.5 * lift))
	draw_texture(_paper(), at)
	_print(at, -99.0)


func _paper() -> Texture2D:
	return _tex.ticket_owed if bool(_paid.get("owed", false)) else _tex.ticket


## 票上的字。top 以上的还在机器里，不写。
func _print(at: Vector2, top: float) -> void:
	var lines := [
		[Rect2(at + Vector2(4, 1), Vector2(142, 14)), I18n.row_text(["Oscar Metro", "奥斯卡地铁", "Métro Oscar"]), PAPER, HORIZONTAL_ALIGNMENT_CENTER],
		[Rect2(at + Vector2(5, 20), Vector2(105, 14)), FARE.stop_name(_paid["from"]), INK, HORIZONTAL_ALIGNMENT_LEFT],
		[Rect2(at + Vector2(5, 36), Vector2(105, 14)), FARE.stop_name(_paid["to"]), INK, HORIZONTAL_ALIGNMENT_LEFT],
		[Rect2(at + Vector2(112, 20), Vector2(34, 14)), FARE.cash(int(_paid["price"])).replace(" ", ""), Color("#8e2f2a") if bool(_paid.get("owed", false)) else INK, HORIZONTAL_ALIGNMENT_CENTER],
	]
	for l: Array in lines:
		if (l[0] as Rect2).position.y >= top - 2.0:
			_text(l[1], l[0], l[2], l[3])
