extends Node2D
## 摊前：摊主招呼一句，选买 / 偷 / 走开。照 ../云/scripts/steal_meet.gd 搬的（作者 12-23：「我觉得就是可以选买或者偷，然后偷就进入那个界面」）。
## 不同的是这里不另画一幅市集：就在走着的街上说，话框贴着摊主头顶，街上的人照样走。
## 钱走 economy.gd：买 = 他摊上第一样她付得起的。正式的买卖界面做好以后换掉 _buy()。
## 操作：↑↓ 换，空格 / 回车 / E 确定，X / Esc 走开。台词都是占位，等作者改。

signal steal
signal done

const FONT := preload("res://fonts/PixelFont_ui.ttf")
const SIZE := 12
const BG := Color8(25, 24, 40, 225)              # 和 main.gd 的提示框一样
const EDGE := Color8(246, 227, 199, 70)
const TEXT := Color8(246, 227, 199)
const DIM := Color8(176, 152, 150)
const WARM := Color8(240, 184, 96)
const TYPE := [0.07, 0.03, 0.03]                 # 一个字念多久：中、英、法
const TXT := {                                   # 中、英、法
	"hello": ["看看？都是真的。", "Have a look. All real.", "Regardez. Tout est vrai."],
	"sold": ["拿好。碎了不管。", "Careful. Breaks are yours.", "Doucement. Cassé, c'est à vous."],
	"poor": ["你这点不够。", "That won't cover it.", "Ça ne suffit pas."],
	"empty": ["今天卖完了。我坐坐。", "Sold out. I'm just sitting.", "Tout vendu. Je suis juste assis."],
	"full": ["你拿不下了。", "You can't carry any more.", "Vous n'avez plus de place."],
	"buy": ["买", "Buy", "Acheter"],
	"steal": ["偷", "Steal", "Voler"],
	"leave": ["走开", "Walk away", "Partir"],
}
const MENU := ["buy", "steal", "leave"]

var law: Node
var stall: Dictionary
var _st := "off"                                 # say 正在说 / pick 选 / go 选好了闪一下
var _t := 0.0
var _line := ""
var _sel := 0
var _ui := 0.0
var _gain := ""                                  # 「+ 陶罐」
var _gain_t := 9.0

func _ready() -> void:
	z_index = 5

func _w(k: String) -> String:
	return TXT[k][law.main.lang]

func open(_first: bool) -> void:
	_say("hello" if not law.eco.has(stall.owner).stock.is_empty() else "empty")

func _say(k: String) -> void:
	_line = _w(k)
	_st = "say"
	_t = 0.0

func tick(dt: float) -> void:
	_t += dt
	_gain_t += dt
	_ui = move_toward(_ui, 0.0 if _st in ["go", "bye"] else 1.0, dt * 5.0)
	match _st:
		"say": if _t > _line.length() * float(TYPE[law.main.lang]) + 0.15: _to("pick")
		"go", "bye":
			if _t > 0.28:                         # 话框淡完了再走：拉链拉开的是干净的画面
				var how := _st
				_st = "off"
				_ui = 0.0
				(steal if how == "go" else done).emit()
	queue_redraw()

func _to(s: String) -> void:
	_st = s
	_t = 0.0

func _unhandled_key_input(e: InputEvent) -> void:
	var k := e as InputEventKey
	if k and k.pressed and not k.echo: key(k.physical_keycode)

func key(code: Key) -> void:
	if code in [KEY_X, KEY_J, KEY_ESCAPE] and _st in ["say", "pick"]: return choose(2)
	if _st == "say" and code in [KEY_SPACE, KEY_ENTER, KEY_KP_ENTER, KEY_E] and _t > 0.15: _t = 99.0      # 先把话补全
	elif _st == "pick":
		match code:
			KEY_UP, KEY_W: _move(-1)
			KEY_DOWN, KEY_S: _move(1)
			KEY_SPACE, KEY_ENTER, KEY_KP_ENTER, KEY_E: choose(_sel)

func _move(d: int) -> void:
	_sel = posmod(_sel + d, MENU.size())
	law.sfx("small_click")

func choose(i: int) -> void:
	_sel = i
	law.sfx("ui_click")
	match MENU[i]:
		"buy": _buy()
		"steal": _to("go")
		"leave": _to("bye")

func _buy() -> void:
	var eco: RefCounted = law.eco
	var stock: Dictionary = eco.has(stall.owner).stock
	if stock.is_empty(): return _say("empty")
	for id in stock:
		var give := {}
		for m in eco.who(stall.owner).takes:          # 只拿钱付，不动包里的东西
			while eco.count(m, false) > int(give.get(m, 0)) and eco.worth(stall.owner, give).pts < eco.ask(stall.owner, id): give[m] = int(give.get(m, 0)) + 1
		var r: Dictionary = eco.buy(stall.owner, id, give)
		if r.ok:
			_gain = "+ " + eco.item_name(id, ["zh", "en", "fr"][law.main.lang])
			_gain_t = 0.0
			law.sfx("pickup")
			return _say("sold")
		if r.why == "bag_full": return _say("full")
	_say("poor")

# ---------------------------------------------------------------- 画
func _len(s: String) -> float:
	return FONT.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, SIZE).x

func _text(s: String, at: Vector2, c: Color) -> void:
	draw_string(FONT, Vector2(roundf(at.x), roundf(at.y + FONT.get_ascent(SIZE))), s, HORIZONTAL_ALIGNMENT_LEFT, -1, SIZE, Color(c, c.a * _ui))

func _box(r: Rect2, bg := BG) -> void:
	draw_rect(r, Color(bg, bg.a * _ui))
	draw_rect(r.grow(-0.5), Color(EDGE, EDGE.a * _ui), false, 1.0)

func _draw() -> void:
	var cam: Vector2 = law.main.cam_pos.round()
	if _gain_t < 1.4:
		var p: Vector2 = law.main.player.position - cam
		var up := 12.0 * (1.0 - pow(1.0 - minf(1.0, _gain_t / 0.6), 3.0))
		_text(_gain, p + Vector2(-_len(_gain) / 2.0, -66.0 - up), Color(WARM, clampf((1.4 - _gain_t) * 2.5, 0.0, 1.0)))
	if _ui <= 0.0: return
	var head := Vector2(float(stall.at), float(stall.y)) - cam + Vector2(0, -56)
	var w := _len(_line) + 14.0
	var r := Rect2(clampf(roundf(head.x - w / 2.0), 6.0, 474.0 - w), roundf(head.y - 22.0), w, 18)
	_box(r)
	for i in 3: draw_rect(Rect2(roundf(head.x) - 2.0 + i, r.end.y + i, 5 - 2 * i, 1), Color(BG, BG.a * _ui))
	_text(_line.left(int(_t / float(TYPE[law.main.lang])) if _st == "say" else 999), r.position + Vector2(7, 2), TEXT)
	if not _st in ["pick", "go", "bye"]: return
	var me: Vector2 = Vector2(float(stall.stand), float(stall.y)) - cam
	var wide := 0.0
	for k in MENU: wide = maxf(wide, _len(_w(k)))
	for i in MENU.size():
		var b := Rect2(roundf(me.x - wide / 2.0 - 12.0), roundf(me.y + 10.0 + 17.0 * i), wide + 24.0, 16)
		b.position.y = minf(b.position.y, 252.0 - 17.0 * (MENU.size() - 1 - i))
		_box(b)
		var on := i == _sel
		if on: for q in 4: draw_rect(Rect2(b.position.x + 5.0 + q, b.position.y + 5.0 + q, 1, 7 - 2 * q), Color(WARM, _ui))
		_text(_w(MENU[i]), b.position + Vector2(15, 1), (WARM if _st != "pick" and int(_t / 0.07) % 2 == 0 else TEXT) if on else DIM)
