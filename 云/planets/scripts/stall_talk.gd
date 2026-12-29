extends Node2D
## 摊前：摊主招呼一句，选买 / 偷 / 走开。照 ../云/scripts/steal_meet.gd 搬的（作者 12-23：「我觉得就是可以选买或者偷，然后偷就进入那个界面」）。
## 不同的是这里不另画一幅市集：就在走着的街上说，话框贴着摊主头顶，街上的人照样走。
## 钱走 economy.gd：新画面按左右选货，按当下选中的那件结算。
## 操作：↑↓ 换，空格 / 回车 / E 确定，X / Esc 走开。鼠标点行选，左右小箭头换货，右键走开。

signal steal
signal done

const UI_TEXT := preload("res://planets/scripts/steal_text.gd")
const SIZE := UI_TEXT.SIZE
var font := UI_TEXT.font()
const BG := Color8(25, 24, 40, 225)              # 和 main.gd 的提示框一样
const EDGE := Color8(246, 227, 199, 70)
const TEXT := Color8(246, 227, 199)
const DIM := Color8(176, 152, 150)
const WARM := Color8(240, 184, 96)
const TYPE := [0.07, 0.03, 0.03]                 # 一个字念多久：中、英、法
const LINES := "res://planets/data/stall_talk.json"      # 摊主说的话在这里改
const SPARE := {"jar_seller": "jar", "cloth_seller": "cloth", "greens_seller": "greens"}      # 买不起时白给的：裂罐子、布头、黄叶，用现成的图。话是 stall_talk.json 的 spare
## 摊主接钱、递东西的手：在身前几格、离地几格，量图得来的。不在这儿的（卖水的背对着她）不给，东西照旧只在她手里
const PALM := {"jar_seller": Vector2(13, 17), "cloth_seller": Vector2(16, 20), "greens_seller": Vector2(16, 20)}
const SPARE_WAIT := 0.8                          # 「不够」说完停多久才拿出来
const TXT := {                                   # 菜单，中、英、法
	"buy": ["买", "Buy", "Acheter"],
	"chat": ["闲聊", "Chat", "Parler"],
	"give": ["给", "Give", "Donner"],
	"steal": ["偷", "Steal", "Voler"],
	"duck": ["蹲下", "Crouch", "S'accroupir"],
	"rise": ["站起来", "Stand up", "Se relever"],
	"leave": ["走开", "Walk away", "Partir"],
}

var law: Node
var stall: Dictionary
var _st := "off"                                 # say 正在说 / pick 选 / go 选好了闪一下
var _t := 0.0
var _line := ""
var _sel := 0
var _goods := 0
var _menu_origin := Vector2.INF
var _menu: Array = ["buy", "steal", "leave"]
var _ui := 0.0
var _spare := false                              # 这句「不够」说完，他要白给一样
var _gain := ""                                  # 收到的物件 id
var _gain_t := 9.0

func _ready() -> void:
	z_index = 5

func _buy_label(id: String) -> String:
	var lang: int = law.main.lang
	return "%s %s" % [TXT.buy[lang], law.eco.item_name(id, ["zh","en","fr"][lang])]

func _w(k: String) -> String:
	if k == "buy" and law.main.newlook:
		var ids: Array = law.eco.has(stall.owner).stock.keys()
		if not ids.is_empty(): return _buy_label(ids[_goods % ids.size()])
	if k == "give":
		var pair: Array = law.eco.can_swap(stall.owner)
		if not pair.is_empty():
			var lang: String = ["zh","en","fr"][law.main.lang]
			return ["%s换%s","%s for %s","%s contre %s"][law.main.lang] % [law.eco.item_name(pair[0],lang),law.eco.item_name(pair[1],lang)]
	if k == "duck" and law.main.player.duck: return TXT.rise[law.main.lang]
	return TXT[k][law.main.lang]

func open(_first: bool) -> void:
	# 旧存档可能先有把手，再补清水。新旧摊位都先指向水。
	if stall.owner == "water_seller":
		_goods = maxi(0, law.eco.has(stall.owner).stock.keys().find("clean_water"))
	_list()
	_spare = false
	if is_instance_valid(law.scale) and stall.owner == law.scale.all.tap.seller.id: return _say(law.scale.greeting())          # 卖水的看大秤还在不在
	var wise: bool = is_instance_valid(law.pickings) and law.pickings.wise(stall.owner) and book().get(stall.owner, {}).has("hello_wise")      # 偷过他：换一句招呼
	if not law.eco.has(stall.owner).stock.is_empty() and _ear():
		law.main.open_up("told_ear")
		return _say("hello_ear")
	_say(_empty() if law.eco.has(stall.owner).stock.is_empty() else "hello_wise" if wise else "hello")

## 卖菜的头一回开口：大耳朵还在，先说沟里那只耳朵。一辈子一回
func _ear() -> bool:
	return law.main.newlook and book().get(stall.owner, {}).has("hello_ear") and not law.main.flag("ear_gone") and not law.main.flag("told_ear")

## 卖完了说哪句：卖菜的，大耳朵还在，菜从沟里下不来；卖罐子的，大喝水的还在，井里老在吼
func _empty() -> String:
	var his: Dictionary = book().get(stall.owner, {})
	if his.has("empty_ear") and not law.main.flag("ear_gone"): return "empty_ear"
	return "empty_well" if his.has("empty_well") and not law.choked() else "empty"      # choked = 已经堵上了，不吼了

## 有他想换的东西，多一项「给」。货卖完了就没得偷
func _list() -> void:
	var previous: String = _menu[_sel]
	_menu = ["buy", "steal", "leave"] if law.eco.can_swap(stall.owner).is_empty() else ["buy", "give", "steal", "leave"]
	if stall.owner == "water_seller" and (stall.get("queue_only", false) or law.main.area.has_node("排队的罐子")): _menu.erase("steal")      # 他的包只能变成罐子排队去摸（jar_line.gd）
	if law.eco.has(stall.owner).stock.is_empty(): _menu.erase("steal")
	if not _menu.has("steal"): law.main.player.duck = false      # 蹲下只为了偷
	elif is_instance_valid(law.pickings) and law.pickings.can_duck(stall.owner): _menu.insert(_menu.size() - 1, "duck")
	if law.main.newlook and book().get(stall.owner,{}).has("chat"):
		_menu.insert(_menu.size()-1,"chat")
	# 换完东西，「换」消失后不能把下一次确认交给「偷」。
	_sel = _menu.find(previous) if previous in _menu else _menu.find("leave")

static var _book := {}
static func book() -> Dictionary:
	if _book.is_empty(): _book = JSON.parse_string(FileAccess.get_file_as_string(LINES))
	return _book

func line(k: String) -> String:
	return book().get(stall.owner, {}).get(k, book()._all.get(k, book()._all.hello))[law.main.lang]

func _say(k: String) -> void:
	_line = line(k)
	if is_instance_valid(law.pickings): law.pickings.greet(stall.owner)          # 说话的时候看着她
	_st = "say"
	_t = 0.0

func tick(dt: float) -> void:
	_t += dt
	_gain_t += dt
	_ui = move_toward(_ui, 0.0 if _st in ["go", "bye"] else 1.0, dt * 5.0)
	match _st:
		"say":
			var left: float = _t - _line.length() * float(TYPE[law.main.lang]) - 0.15
			if _spare:
				if left > SPARE_WAIT: _give_spare()
			elif left > 0.0: _to("pick")
		"go", "bye":
			if _t > 0.28:                         # 话框淡完了再走：拉链拉开的是干净的画面
				var how := _st
				_st = "off"
				_ui = 0.0
				(steal if how == "go" else done).emit()
	queue_redraw()

func _to(s: String) -> void:
	# 镜头还可能在滑动。菜单出现后固定在屏幕上，直到下一句。
	if s == "pick": _menu_origin = law.main.cam_pos.round()
	_st = s
	_t = 0.0

func _unhandled_key_input(e: InputEvent) -> void:
	var k := e as InputEventKey
	if k and k.pressed and not k.echo: key(k.physical_keycode)

func _unhandled_input(event: InputEvent) -> void:
	if _st not in ["say", "pick"] or get_tree().paused: return
	if event is InputEventMouseButton:
		if not event.pressed or event.button_index not in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT]: return
		get_viewport().set_input_as_handled()
		if event.button_index == MOUSE_BUTTON_RIGHT: return key(KEY_X)
		if _st == "say": return key(KEY_SPACE)
	elif not event is InputEventMouseMotion or _st != "pick": return
	var at: Vector2 = event.position
	var row := _first_row()
	for i in _menu.size():
		if row.has_point(at):
			if i != _sel: _move(i - _sel)
			if event is InputEventMouseMotion: return
			if _switches(i):
				if at.x < row.position.x + ARROW: return key(KEY_LEFT)
				if at.x >= row.end.x - ARROW: return key(KEY_RIGHT)
			return choose(i)
		row.position.y += STEP

func key(code: Key) -> void:
	if code in [KEY_X, KEY_J, KEY_ESCAPE] and _st in ["say", "pick"]: return choose(_menu.size() - 1)
	if _st == "say" and code in [KEY_SPACE, KEY_ENTER, KEY_KP_ENTER, KEY_E] and _t > 0.15: _t = 99.0      # 先把话补全
	elif _st == "pick":
		match code:
			KEY_UP, KEY_W: _move(-1)
			KEY_DOWN, KEY_S: _move(1)
			KEY_LEFT, KEY_A, KEY_RIGHT, KEY_D:
				var stock: Dictionary = law.eco.has(stall.owner).stock
				if law.main.newlook and _menu[_sel]=="buy" and stock.size()>1:
					_goods = posmod(_goods+(-1 if code in [KEY_LEFT,KEY_A] else 1),stock.size())
					law.sfx("small_click")
			KEY_SPACE, KEY_ENTER, KEY_KP_ENTER, KEY_E: choose(_sel)

func _move(d: int) -> void:
	_sel = posmod(_sel + d, _menu.size())
	law.sfx("small_click")

## 灯快到她头上了：话说一半也合上。已经选了「偷」的不管
func shut() -> void:
	if _st in ["say", "pick"]: _to("bye")

func choose(i: int) -> void:
	_sel = i
	law.sfx("ui_click")
	match _menu[i]:
		"buy": _buy()
		"chat":
			var lines: Array = book()[stall.owner].chat
			var owner: Dictionary = law.eco.has(stall.owner)
			var step := int(owner.get("chat",0)) % lines.size()
			owner.chat = (step+1) % lines.size()
			_line = lines[step][law.main.lang]
			if is_instance_valid(law.pickings): law.pickings.greet(stall.owner)
			_to("say")
			law.eco.changed.emit()
		"give": _give()
		"duck": law.main.player.duck = not law.main.player.duck
		"steal":
			var lamp: Node2D = law.lamp_soon()
			if lamp != null:                          # 灯快到了：他提一句，她抬头看，菜单还在
				law.glance(lamp)
				return _say("lamp")
			law.cue = law.pickings.sight(stall.owner) if is_instance_valid(law.pickings) else "plain"
			law.edge = law.pickings.chance(stall.owner) if is_instance_valid(law.pickings) else 0.75          # 他这会儿看不看得见，就看这一下
			_to("go")
		"leave": _to("bye")

func _give() -> void:
	var pair: Array = law.eco.can_swap(stall.owner)
	var r: Dictionary = law.eco.swap(stall.owner)
	if not r.ok: return _say("full")
	_hand_over(pair[0],r.got)
	_got(r.got)
	_list()
	_say("swapped")

func _got(id: String) -> void:
	_gain = id
	_gain_t = 0.0
	law.sfx("pickup")

func _buy() -> void:
	var eco: RefCounted = law.eco
	var stock: Dictionary = eco.has(stall.owner).stock
	if stock.is_empty(): return _say(_empty())
	var ids := stock.keys()
	if law.main.newlook: ids = [ids[_goods % ids.size()]]
	for id in ids:
		var give: Dictionary = eco.cash_for(stall.owner, id)          # 只拿钱付，不动包里的东西
		if give.is_empty(): continue
		var r: Dictionary = eco.buy(stall.owner, id, give)
		if r.ok:
			_got(id)
			_hand_over(str(give.keys()[0]), "" if id == "clean_water" else str(id))
			_list()
			return _say("sold" if id != "clean_water" else "drink")
		if r.why == "bag_full": return _say("full")
	_spare = law.main.newlook and SPARE.has(stall.owner) and eco.can_spare(stall.owner) and not (is_instance_valid(law.pickings) and law.pickings.wise(stall.owner))
	_say("poor")

## 没偷过他、在这颗星球花过钱的，买不起，他把卖不掉的给她。一家一回；包满了就先不给，下回再说
func _give_spare() -> void:
	_spare = false
	if not law.eco.spare(stall.owner, SPARE[stall.owner]).ok: return _to("pick")
	_got(SPARE[stall.owner])
	_list()
	_say("spare")

## 她掏钱、递出去、接过东西抱回怀里（look_hero.gd 的 paying）。喝的水没有东西可接
func _hand_over(coin: String, got: String) -> void:
	var p: CharacterBody2D = law.main.player
	var a: Texture2D = law.icon(coin)
	if a == null or not p.look.has_method("paying"): return
	var b: Texture2D = law.icon(got) if got != "" else null
	var cut: Rect2 = Rect2(b.get_image().get_used_rect()) if b != null else Rect2()
	if not PALM.has(stall.owner): return p.look.paying(a, Rect2(a.get_image().get_used_rect()), b, cut)
	var palm: Vector2 = PALM[stall.owner]
	p.look.paying(a, Rect2(a.get_image().get_used_rect()), b, cut, Vector2(float(stall.at) + signf(float(stall.stand) - float(stall.at)) * palm.x, float(stall.y) - palm.y))

# ---------------------------------------------------------------- 画
func _len(s: String) -> float:
	return font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, SIZE).x

func _text(s: String, at: Vector2, c: Color) -> void:
	draw_string(font, Vector2(roundf(at.x), roundf(at.y + font.get_ascent(SIZE))), s, HORIZONTAL_ALIGNMENT_LEFT, -1, SIZE, Color(c, c.a * _ui))

func _box(r: Rect2, bg := BG) -> void:
	draw_rect(r, Color(bg, bg.a * _ui))
	draw_rect(r.grow(-0.5), Color(EDGE, EDGE.a * _ui), false, 1.0)

const STEP := 20
const ARROW := 20

func _switches(i: int) -> bool:
	return _menu[i] == "buy" and law.main.newlook and law.eco.has(stall.owner).stock.size() > 1

# 价钱用实际会扣的那种钱来摆。付不起时只摆一排暗的陶片，还能试着问摊主要余货。
func _cost(id: String) -> Array:
	var pay: Dictionary = law.eco.cash_for(stall.owner,id)
	if not pay.is_empty():
		var coin: String = pay.keys()[0]
		return [coin,int(pay[coin]),1.0]
	return ["shard",ceili(float(law.eco.ask(stall.owner,id))/law.eco.who(stall.owner).takes.shard),0.45]

func _draw_cost(id: String, right: Vector2) -> void:
	var cost := _cost(id)
	var t: Texture2D = law.icon(cost[0])
	if not t: return
	for i in cost[1]:
		draw_texture(t, (right - Vector2((cost[1]-i)*11, t.get_height()*0.5)).round(), Color(1,1,1,_ui*cost[2]))

## 所有货名共用同一行宽。换货后箭头留在原位，连点不会买下下一件。
func _first_row() -> Rect2:
	var me: Vector2 = Vector2(float(stall.stand), float(stall.y)) - (_menu_origin if _menu_origin.is_finite() else law.main.cam_pos.round())
	var width := 0.0
	var stock: Dictionary = law.eco.has(stall.owner).stock
	for i in _menu.size():
		if _menu[i]=="buy" and law.main.newlook and not stock.is_empty():
			var pad := 2 * ARROW + 14 if _switches(i) else 28
			for id in stock:
				width = maxf(width, _len(_buy_label(id)) + 11 * int(_cost(id)[1]) + pad)
		else: width = maxf(width, _len(_w(_menu[i])) + (44 if _menu[i]=="give" else 24))
	var x := me.x - width / 2
	var y := minf(me.y + 8, 266 - STEP * _menu.size())
	if y < me.y:
		x = me.x + 38 if me.x + width + 38 <= 474 else me.x - width - 38
	return Rect2(clampf(roundf(x), 6, 474 - width), roundf(y), width, STEP - 1)

func _draw() -> void:
	var cam: Vector2 = law.main.cam_pos.round()
	if _ui <= 0.0: return
	var head := Vector2(float(stall.at), float(stall.y)) - cam + Vector2(0, -56)
	var letters := int(_t / float(TYPE[law.main.lang])) if _st == "say" else -1
	var r := UI_TEXT.bubble(self, _line, head - Vector2(0, 5), _ui, letters)
	for i in 3: draw_rect(Rect2(roundf(head.x) - 2.0 + i, r.end.y + i, 5 - 2 * i, 1), Color(BG, BG.a * _ui))
	if _gain_t < 1.4 and r.position.y >= 26.0:
		var p: Vector2 = law.main.player.feet() - cam
		var up := 9.0 * (1.0 - pow(1.0 - minf(1.0, _gain_t / 0.6), 3.0))
		var msg: String = "+ " + law.eco.item_name(_gain, ["zh", "en", "fr"][law.main.lang])
		var t: Texture2D = law.icon(_gain)
		var width := ceilf(_len(msg)) + (34 if t else 16)
		var at := Vector2(clampf(roundf(p.x-width/2),6,474-width),maxf(4,roundf(r.position.y-22-up)))
		var fade := clampf((1.4-_gain_t)*2.5,0.0,1.0)
		_box(Rect2(at,Vector2(width,20)),Color(BG,BG.a*fade))
		if t: draw_texture(t,at+Vector2(5,roundf(10-t.get_height()*0.5)),Color(1,1,1,_ui*fade))
		_text(msg,at+Vector2(26 if t else 8,2),Color(WARM,fade))
	if not _st in ["pick", "go", "bye"]: return
	var b := _first_row()
	var ids: Array = law.eco.has(stall.owner).stock.keys()
	for i in _menu.size():
		var on := i == _sel
		var color := (WARM if _st != "pick" and int(_t / 0.07) % 2 == 0 else TEXT) if on else DIM
		var label := _w(_menu[i])
		var priced: bool = _menu[i]=="buy" and law.main.newlook and not ids.is_empty()
		var bg := Color8(70, 47, 43, 240) if on else BG
		if _switches(i):
			var middle := b.grow_individual(-ARROW, 0, -ARROW, 0)
			_box(middle, bg)
			_text(label, middle.position + Vector2(5,2), color)
			_draw_cost(ids[_goods % ids.size()], middle.end - Vector2(3,10))
			for side in [0, 1]:
				var arrow := Rect2(b.position.x if side == 0 else middle.end.x + 1, b.position.y, ARROW - 1, b.size.y)
				_box(arrow)
				_text("←" if side == 0 else "→", arrow.position + Vector2(3, 2), WARM if on else DIM)
		else:
			_box(b,bg)
			if priced: _draw_cost(ids[0], b.end - Vector2(4,10))
			elif _menu[i]=="give":
				var pair: Array = law.eco.can_swap(stall.owner)
				if not pair.is_empty():
					var t: Texture2D = law.icon(pair[1])
					if t: draw_texture(t,b.end-Vector2(6+t.get_width(),10+floorf(t.get_height()/2.0)),Color(1,1,1,_ui))
			if on: for q in 4: draw_rect(Rect2(b.position.x + 5.0 + q, b.position.y + 6.0 + q, 1, 7 - 2 * q), Color(WARM, _ui))
			_text(label, b.position + Vector2(15, 2), color)
		b.position.y += STEP
