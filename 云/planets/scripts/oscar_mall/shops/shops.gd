extends Node
## 金融街的九家店：走到店主跟前按 E，先出选项（对话、交易、卖东西、偷窃、打工、走开），说完话还回到选项。
## 台词和价钱 book.gd，店主 keepers.gd，牌子 talk_box.gd，典当行柜台 counter.gd，身上的东西 stash.gd。
## 钱只走 oscar_metro/fare.gd 的 money() / pay()。开着的时候 open 是真的：mall.gd 看它锁住主角、背包和 Esc。
## 偷窃 steal.gd。挑他走神的时候选才稳；得手、被他摸到、被抓住以后他就护着包（stash.gd 的 wary），过几分钟或者离开金融街再回来才松。
## 打工：scripts/oscar_mall/jobs/<店>.gd 有了才出「打工」，用 open(info) 打开，done(pay) 收工。没有就说「没开工」那句。
const BOOK := preload("res://planets/scripts/oscar_mall/shops/book.gd")
const STASH := preload("res://planets/scripts/oscar_mall/shops/stash.gd")
const BOX := preload("res://planets/scripts/oscar_mall/shops/talk_box.gd")
const COUNTER := preload("res://planets/scripts/oscar_mall/shops/counter.gd")
const KEEPERS := preload("res://planets/scripts/oscar_mall/shops/keepers.gd")
const GUARDS := preload("res://planets/scripts/oscar_mall/shops/guards.gd")
const STEAL := preload("res://planets/scripts/oscar_mall/shops/steal.gd")
const FARE := preload("res://planets/scripts/oscar_metro/fare.gd")
const JOBS := "res://planets/scripts/oscar_mall/jobs/%s.gd"
const REACH := 32.0                          # 离店主多近能说话
const BESIDE := 22.0                         # 说话时站开多远，不和店主叠在一起
const DESK := "desk"                          # 后门的失物台：不是店，和店用同一个 E
const READY := ["talk", "trade", "sell", "steal", "work", "leave"]      # 接好了的选项

var mall: Node2D
var keepers: Node2D
var guards: Node2D                           # 商场保安、失物台、刚偷来抱在手里的那样
var box: Control
var open := false
var stepping := false                        # 正在挪开半步
var id := ""
var mode := ""                               # menu / trade / line / inner / counter / steal / work
var counter: Control
var job: Control
var theft: Node
var _dreamy := false                         # 选单开着，他正走神
var _menu: Array = []
var _line := 0
var _good := 0
var _after := Callable()                     # 这句话说完接什么
var _steps := 0
var _side := 1.0                             # 往哪边挪
var _who := "who"                            # 这句是谁说的：who 店主，me 主角
var _row: Array = []                         # 正在说的那句，三种语言
var _lang := ""
var _voice := AudioStreamPlayer.new()


func build(m: Node2D) -> void:
	name = "店铺"
	mall = m
	keepers = KEEPERS.new()
	m.area.add_child(keepers)
	keepers.build(m.area.chen_z)
	box = BOX.new()
	_on_top(box)
	guards = GUARDS.new()
	m.area.add_child(guards)
	guards.build(m, self)
	_voice.bus = "SFX"
	add_child(_voice)


## 界面都排在黑幕底下
func _on_top(one: Control) -> void:
	mall.ui.add_child(one)
	mall.ui.move_child(one, mall.fade.get_index())


func _exit_tree() -> void:
	for one: Node in [box, counter, job]:
		if is_instance_valid(one):
			one.queue_free()
	for k: String in STASH.wary.keys():      # 离开金融街，下回来他们就不记得了
		STASH.relax(k)


func _sound(path: String) -> void:
	_voice.stream = load(path)
	_voice.volume_db = -13.0
	_voice.play()


# ---------------------------------------------------------------- 走到跟前
func near() -> String:
	var p: Node2D = mall.player
	if open or mall.busy or p.state != "ground" or p.locked or p.frozen or p.hands or p.carried or p.sim_on or p.stun > 0.0 or p.look.disguised():
		return ""
	if guards.hunting():                     # 后头有人追，没空说话
		return ""
	if guards.at_desk():
		return DESK
	var best := ""
	var far := REACH
	for k: String in BOOK.all().shops:
		var at: Array = BOOK.shop(k).at
		var gap := absf(p.position.x - at[0])
		if gap <= far and absf(p.position.y - at[1]) < 6.0:
			far = gap
			best = k
	return best


func at_foot(k := "") -> Vector2:
	var at: Array = BOOK.all().rules.lost_desk if k == DESK else BOOK.shop(k if k != "" else id).at
	return Vector2(at[0], at[1]) - mall.area.origin


func hint() -> String:
	if near() == DESK:
		return BOOK.line(BOOK.all().guard.desk) if STASH.lost.is_empty() else "E  " + BOOK.word("again")
	return "E  " + BOOK.line(BOOK.all().menu.hint)


# ---------------------------------------------------------------- 开、关
func begin(k: String) -> void:
	if k == DESK:
		guards.take()
		return
	id = k
	open = true
	keepers.held = k
	var p: Node2D = mall.player
	var gap: float = p.position.x - float(BOOK.shop(k).at[0])
	stepping = absf(gap) < BESIDE
	_steps = 45
	if stepping:
		p.sim_on = true
		_side = signf(gap) if absf(gap) > 4.0 else signf(float(BOOK.all().cast.shops[k].stand) - float(BOOK.shop(k).at[0]))
	else:
		_welcome()


## 走开半步再说话。最多不到一秒，挡住了就站在原地说。
func _physics_process(_dt: float) -> void:
	if not stepping:
		return
	var p: Node2D = mall.player
	_steps -= 1
	if (p.position.x - float(BOOK.shop(id).at[0])) * _side < BESIDE and _steps > 0 and p.state == "ground":
		p.sim = {"left": _side < 0.0, "right": _side > 0.0}
		return
	p.sim = {}
	p.sim_on = false
	stepping = false
	p.consume_interaction()
	_welcome()


func _welcome() -> void:
	var p: Node2D = mall.player
	p.velocity.x = 0.0
	p.hands = true
	p.facing = 1 if float(BOOK.shop(id).at[0]) > p.position.x else -1
	var s: Dictionary = BOOK.shop(id)
	keepers.settle(id)
	_menu = (s.menu as Array).filter(func(m: String) -> bool: return m in READY and (m != "work" or has_job()))
	box.pick = 0
	box.show()
	_to_menu(s.shut if s.has("shut") and not has_job() else s.hello)


func has_job() -> bool:
	var s: Dictionary = BOOK.shop(id)
	if not s.has("job") or not ResourceLoader.exists(JOBS % s.job):
		return false
	var code := load(JOBS % s.job) as GDScript
	return code != null and code.can_instantiate()      # 写到一半、编不过的也当没开工


func close() -> void:
	open = false
	mode = ""
	keepers.held = ""
	box.speak("")
	box.hide()
	guards.rest()                            # 店关上，保安愣一下再接着动
	mall.player.consume_interaction()        # 收掉的这一下 E，不能又开一次、又进门


func _to_menu(say: Array = [], at := "") -> void:
	mode = "menu"
	_dreamy = false
	keepers.settle(id)
	box.good = {}
	box.money = -1
	box.inner = ""
	_name_menu()
	if at in _menu:
		box.pick = _menu.find(at)
	_who = "who"
	_row = say
	box.speak(BOOK.line(say) if say else "")


func _name_menu() -> void:
	box.choices = PackedStringArray(_menu.map(func(m: String) -> String: return BOOK.line(BOOK.all().menu[m])))


func _speak(who: String, row: Array, after: Callable) -> void:
	mode = "line"
	_who = who
	box.choices = PackedStringArray()
	box.good = {}
	_row = row
	box.speak("")                            # 同一句再说一遍，也从头出字
	box.speak(BOOK.line(row))
	_after = after


# ---------------------------------------------------------------- 按键：left right e x，或者点中的第几项
func press(k: Variant) -> void:
	if not open or stepping:
		return
	if mode == "counter":
		if k is String:
			counter.press(k)
		return
	if mode in ["work", "steal"]:
		return
	if k is int:
		box.pick = k
		k = "e"
	if mode in ["line", "menu"] and k == "e" and box.typing():
		if mode == "line":
			box.finish()                         # 第一下把话出完，第二下才接着走
			return
		box.finish()
	match mode:
		"menu": _in_menu(k)
		"trade": _in_trade(k)
		"line", "inner":
			if k == "e" or k == "x":
				var go := _after
				_after = Callable()
				go.call()


func _in_menu(k: String) -> void:
	match k:
		"left", "right":
			box.pick = posmod(box.pick + (1 if k == "right" else -1), _menu.size())
			_sound("res://audio/sfx/tap.wav")
		"x":
			close()
		"e":
			match _menu[box.pick]:
				"talk":
					_line = 0
					_talk()
				"trade":
					_good = 0
					_trade()
				"sell": _sell()
				"steal": _steal()
				"work": _work()
				"leave": close()


func _talk() -> void:
	var lines: Array = BOOK.shop(id).talk
	if _line >= lines.size():
		_to_menu([], _menu[mini(1, _menu.size() - 1)])      # 说完话，光标停在下一项上
		return
	var one: Array = lines[_line]
	_line += 1
	_speak(one[0], one[1], _talk)


# ---------------------------------------------------------------- 买
func _shelf() -> Array:
	return (BOOK.shop(id).sell as Array).filter(func(t: String) -> bool: return not STASH.taken.has(t) and not (t == "member" and STASH.card > 0))


func _trade() -> void:
	var shelf := _shelf()
	if shelf.is_empty():
		_to_menu([], "leave")
		return
	mode = "trade"
	_good = posmod(_good, shelf.size())
	var t: String = shelf[_good]
	box.choices = PackedStringArray()
	box.good = {"id": t, "price": STASH.price(t), "more": shelf.size() > 1}
	box.money = FARE.money()


func _in_trade(k: String) -> void:
	var shelf := _shelf()
	match k:
		"left", "right":
			if shelf.size() > 1:
				_good += 1 if k == "right" else -1
				_who = "who"
				_row = []
				box.speak("")
				_trade()
				_sound("res://audio/sfx/tap.wav")
		"x": _to_menu([], "trade")
		"e":
			var t: String = shelf[_good]
			var s: Dictionary = BOOK.shop(id)
			if not FARE.pay(STASH.price(t)):
				_sound("res://planets/art/oscar/metro/sfx/no.wav")
				_speak("who", s.poor, _trade)
				return
			_sound("res://planets/art/oscar/metro/sfx/coin.wav")
			STASH.punch(t)
			box.money = FARE.money()
			if s.has("drink"):                    # 洗澡水当场喝掉，不进包
				_speak("who", s.sold, _drink)
			else:
				STASH.add(t)
				_speak("who", s.sold, _trade)


func _drink() -> void:
	mode = "inner"
	_row = []
	box.speak("")
	box.good = {}
	box.inner = BOOK.line(BOOK.shop(id).drink)
	_sound("res://audio/sfx/water_drop.wav")
	_after = func() -> void: _to_menu([], "leave")


# ---------------------------------------------------------------- 典当行
func _sell() -> void:
	if COUNTER.stock().is_empty():
		_speak("who", BOOK.shop(id).empty, func() -> void: _to_menu([], "leave"))
		return
	mode = "counter"
	box.hide()
	counter = COUNTER.new()
	counter.closed.connect(_counter_closed)
	_on_top(counter)
	_sound("res://audio/sfx/box_close.wav")


func _counter_closed() -> void:
	counter.queue_free()
	counter = null
	box.show()
	_to_menu([], "leave")


# ---------------------------------------------------------------- 偷
func _steal() -> void:
	if STASH.wary.has(id):                   # 他抱着包呢
		_speak("who", BOOK.shop(id).steal.guard, func() -> void: _to_menu([], "leave"))
		return
	var blind: bool = keepers.blind(id)
	mode = "steal"
	box.hide()
	theft = STEAL.new()
	add_child(theft)
	theft.over.connect(_stolen, CONNECT_ONE_SHOT)
	theft.start(id, blind, mall.cam, _on_top)


## 回到街上他说哪句：抓个正着 > 最要紧的那样没了 > 觉得轻了 > 摸到过你的手。什么都没碰就当没这回事
func _stolen(how: String, took: Array, felt: int) -> void:
	theft.queue_free()
	theft = null
	box.show()
	var q: Dictionary = BOOK.shop(id).steal
	if how != "caught" and took.is_empty() and felt == 0:
		_to_menu([], "steal")
		return
	STASH.alarm(id)
	if took.any(func(t: String) -> bool: return BOOK.thing(t).has("cash")):
		_sound("res://planets/art/oscar/metro/sfx/coin.wav")
	guards.hold(took)
	var say: Array = q.chat.caught if how == "caught" else q.guard if took.is_empty() else q.after if (q.things as Array)[-1] in took else q.chat.mutter
	_speak("who", say, func() -> void: _to_menu([], "leave"))


# ---------------------------------------------------------------- 打工：脚本是另外写的，这里只管打开、付钱、关
func _work() -> void:
	job = (load(JOBS % BOOK.shop(id).job) as GDScript).new()
	mode = "work"
	box.hide()
	_on_top(job)
	job.connect("done", _worked, CONNECT_ONE_SHOT)
	job.call("open", {"id": id, "lang": maxi(0, BOOK.LANGS.find(I18n.lang)), "money": FARE.money(), "mall": mall})


func _worked(pay: int) -> void:
	if pay > 0:
		FARE.pay(-pay)
	job.queue_free()
	job = null
	close()


# ---------------------------------------------------------------- 每一帧
func sync(o: Vector2, t: float, dt: float) -> void:
	STASH.cool(dt)
	keepers.held = id if open and (mode != "menu" or box.typing() and not _dreamy) else ""
	keepers.sync(o, t, dt)
	guards.sync(o, t, dt)
	_dream()
	if not open or stepping:
		return
	if I18n.lang != _lang:                   # 说到一半换了语言
		if _lang != "" and not mode in ["work", "steal"]:
			_relang()
		elif is_instance_valid(theft):
			theft.relang()
		_lang = I18n.lang
	box.foot = at_foot()
	var p: Node2D = mall.player
	box.head = p.position - o - Vector2(0, float(p.look.tall())) if _who == "me" else box.foot - Vector2(0, float(BOOK.all().cast.shops[id].top))


## 选单开着，他走神了就嘀咕一句，回过神来就收住：这就是下手的时候
func _dream() -> void:
	if mode != "menu" or not "steal" in _menu:
		return
	var now: bool = keepers.blind(id)
	if now == _dreamy:
		return
	_dreamy = now
	_who = "who"
	_row = BOOK.shop(id).steal.blind if now else []
	box.speak(BOOK.line(_row) if now else "")


func _relang() -> void:
	if is_instance_valid(counter):
		counter.relang()
		return
	if mode == "menu":
		_name_menu()
	if mode == "inner":
		box.inner = BOOK.line(BOOK.shop(id).drink)
	if _row:
		box.speak(BOOK.line(_row))
		box.finish()


## 背包和暂停菜单看 open 让路，按键全归这里。
func _unhandled_input(event: InputEvent) -> void:
	if not open or mode in ["work", "steal"] or get_tree().paused:
		return
	var key := event as InputEventKey
	var tap := event as InputEventMouseButton
	if key != null and key.pressed and not key.echo:
		var code := key.physical_keycode if key.physical_keycode != KEY_NONE else key.keycode
		var k := ""
		if code in [KEY_LEFT, KEY_A]: k = "left"
		elif code in [KEY_RIGHT, KEY_D]: k = "right"
		elif code in [KEY_E, KEY_ENTER, KEY_KP_ENTER, KEY_SPACE]: k = "e"
		elif code in [KEY_X, KEY_ESCAPE]: k = "x"
		if k != "":
			press(k)
			get_viewport().set_input_as_handled()
	elif tap != null and tap.pressed and tap.button_index == MOUSE_BUTTON_LEFT:
		if mode == "counter":
			counter.hit(tap.position)
		elif mode in ["line", "inner"]:
			press("e")
		else:
			for q: Array in box.hits:
				if q[0].has_point(tap.position):
					press(q[1])
					break
		get_viewport().set_input_as_handled()
