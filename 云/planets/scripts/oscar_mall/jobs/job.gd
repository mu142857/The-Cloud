extends Control
## 金融街三家打工的近景，共用的那部分：画面升上来、收下去，键盘、鼠标、手指怎么进来，提示、台词牌、声音。
## 每家自己写一份 extends 这个的：canteen.gd、shoes.gd、auction.gd。店铺那边这么用：
##   var job := preload("res://planets/scripts/oscar_mall/jobs/canteen.gd").new()
##   某个 CanvasLayer.add_child(job)
##   job.open({})
##   var pay: int = await job.done      # 收下去以后才发。中途离开也发，给的是已经挣到的
##   job.queue_free()
## 这里头不碰钱。开着的时候键盘和鼠标都归它。
signal done(pay: int)

const ART := "res://planets/art/oscar/mall/jobs/"
const TEXT := "res://planets/data/oscar_mall_jobs.json"
const SOUND := ["res://planets/art/oscar/office/sfx/", "res://planets/audio/sfx/", "res://audio/sfx/"]
const AUDIO_FADE := preload("res://scripts/audio_fade.gd")
const GO := [KEY_E, KEY_F, KEY_ENTER, KEY_KP_ENTER, KEY_Z, KEY_SPACE]
const LEFT := [KEY_LEFT, KEY_A]
const RIGHT := [KEY_RIGHT, KEY_D]

static var _json := {}
static var _art := {}

var rule := {}                        # 这一家的台词和每单的数
var info := {}                        # 这一家的图：每帧 [图集 x, y, 宽, 高, 往右, 往下]
var pay := 0
var mode := ""
var t := 0.0                          # 这一段过了几秒
var clock := 0.0
var lift := 1.0                       # 1 = 还在屏幕底下
var shown := false
var closing := false
var hint := KeyTag.new()
var ptr := Vector2(240, 135)
var down := false
var by_hand := false                  # 最后动的是鼠标或手指
var says := {}                        # 谁 → [那句话, 还剩几秒]
var pop := []                         # 刚挣到的 [多少, 过了几秒]
var _mid := 240.0                     # 鼠标晃的时候，慢慢跟着它的那个中点
var _held := {}
var _marks := {}
var _leave := Rect2()
var _players: Array[AudioStreamPlayer] = []


# ---------------------------------------------------------------- 每家自己写的

## 用哪一份图和台词：canteen、shoes、auction
func _name() -> String:
	return ""


func _begin() -> void:
	pass


## axis 左右键 -1 到 1；swing 鼠标、手指晃出去几格，没在用就是 NAN。
func _step(_dt: float, _axis: float, _swing: float) -> void:
	pass


## 确认键、点提示。
func _go() -> void:
	pass


## 按在画面上（不是按在提示上）。
func _press() -> void:
	pass


func _tip() -> String:
	return ""


func _paint() -> void:
	pass


# ---------------------------------------------------------------- 打开、收下去

func _init() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	mouse_filter = Control.MOUSE_FILTER_STOP
	size = Vector2(480, 270)
	hide()


func _ready() -> void:
	add_child(hint)


func open(_info: Dictionary = {}) -> void:
	rule = _read(TEXT).get(_name(), {})
	info = _read(ART + _name() + ".json")
	_players.clear()                      # 上回收摊时还在响的那几个被拿去淡出了，重新备一套
	for i in 6:
		_players.append(_player())
	pay = 0
	says.clear()
	pop.clear()
	_held.clear()
	by_hand = false
	closing = false
	shown = true
	lift = 1.0
	show()
	_begin()


## 做完了，或者中途走。收下去再发 done。
func leave() -> void:
	if shown and not closing:
		closing = true
		says.clear()
		hint.hide()
		sfx("cloth", -16.0, 0.8)


func _go_to(to: String) -> void:
	mode = to
	t = 0.0
	_marks.clear()


func _at(when: float, key: String) -> bool:
	if t < when or _marks.has(key):
		return false
	_marks[key] = true
	return true


func earn(coins: int) -> void:
	pay += coins
	pop = [coins, 0.0]
	sfx("till", -14.0, randf_range(1.05, 1.15))


func say(who: String, words: Dictionary, sec := 1.8) -> void:
	says[who] = [words_of(words), sec]


## 三语里挑一句。这款像素字的弯引号、省略号占一整个汉字宽，英文法文里换成直的，和 shops/book.gd 一样。
static func words_of(d: Dictionary) -> String:
	var s := I18n.pick(d)
	if I18n.lang == "zh":
		return s
	return s.replace("’", "'").replace("“", "\"").replace("”", "\"").replace("…", "...")


# ---------------------------------------------------------------- 输入

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		_held.clear()
		down = false


func _input(event: InputEvent) -> void:
	if not shown or DevWarp.visible:
		return
	if event is InputEventMouse:
		var at: Vector2 = make_input_local(event).position
		if event is InputEventMouseMotion:
			by_hand = true
			ptr = at
		elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
			by_hand = true
			ptr = at
			_mid = at.x                   # 手指换个地方按下去，勺子不跟着跳
			down = event.pressed
			if down and not _busy():
				if _leave.grow(4).has_point(at):
					leave()
				elif hint.visible and hint.get_rect().grow(5).has_point(at):
					_go()
				else:
					_press()
	elif event is InputEventKey:
		var key: int = event.keycode if event.keycode != 0 else event.physical_keycode
		if not event.pressed:
			_held.erase(key)
			return
		if event.echo:
			get_viewport().set_input_as_handled()
			return
		_held[key] = true
		by_hand = false
		if not _busy():
			if key in GO:
				_go()
			elif key == KEY_X or key == KEY_ESCAPE:
				leave()
	else:
		return
	get_viewport().set_input_as_handled()


## 正在升上来或者收下去，按什么都不算。
func _busy() -> bool:
	return closing or lift > 0.05


func _axis() -> float:
	var a := 0.0
	for key: int in _held:
		if key in LEFT:
			a -= 1.0
		elif key in RIGHT:
			a += 1.0
	return clampf(a, -1.0, 1.0)


# ---------------------------------------------------------------- 走时间

func _process(delta: float) -> void:
	if not shown or DevWarp.visible:
		return
	delta = minf(delta, 0.05)
	clock += delta
	lift = move_toward(lift, 1.0 if closing else 0.0, delta / 0.38)
	position.y = roundf(272.0 * lift * lift * (3.0 - 2.0 * lift))
	if closing and lift >= 1.0:
		shown = false
		hide()
		AUDIO_FADE.release(self, 0.3)
		_art.clear()                      # 一家的图有二三十 MB，收了摊就放掉
		done.emit(pay)
		return
	_mid = lerpf(_mid, ptr.x, 1.0 - exp(-delta * 2.2))
	for who: String in says.keys():
		says[who][1] -= delta
		if says[who][1] <= 0.0:
			says.erase(who)
	if not pop.is_empty():
		pop[1] += delta
		if pop[1] > 1.3:
			pop.clear()
	if not _busy():
		t += delta
		_step(delta, _axis(), ptr.x - _mid if by_hand else NAN)
	var words := "" if _busy() else _tip()
	hint.visible = words != ""
	if words != "":
		hint.text = words
		hint.rest(246.0)
	queue_redraw()


func _player() -> AudioStreamPlayer:
	var p := AudioStreamPlayer.new()
	p.bus = "SFX"
	add_child(p)
	return p


## 一直响着的底噪，慢慢进来；收摊时由 AUDIO_FADE 淡出去。
func hum(what: String, db: float, sec := 1.2) -> void:
	for folder: String in SOUND:
		if ResourceLoader.exists(folder + what + ".wav"):
			var p := _player()
			p.stream = load(folder + what + ".wav")
			p.volume_db = -50.0
			p.finished.connect(p.play)
			p.play()
			create_tween().tween_property(p, "volume_db", db, sec).set_trans(Tween.TRANS_SINE)
			return


func sfx(what: String, db := -10.0, pitch := 1.0) -> void:
	for folder: String in SOUND:
		var path := folder + what + ".wav"
		if not ResourceLoader.exists(path):
			continue
		var use := _players[0]
		for p in _players:
			if not p.playing:
				use = p
				break
		use.stream = load(path)
		use.volume_db = db
		use.pitch_scale = pitch
		use.play()
		return


# ---------------------------------------------------------------- 画

func _draw() -> void:
	_paint()
	if not pop.is_empty():
		_plate("+%d" % pop[0], pop_at().x, pop_at().y - roundf(16.0 * smoothstep(0.0, 0.5, pop[1])), Color("#ffe1a2"))
	_corner()


func pop_at() -> Vector2:
	return Vector2(226, 182)


## 右上角的「X 离开」，手指也能点。
func _corner() -> void:
	var words := words_of(_read(TEXT).leave)
	var wide := ceilf(_wide(words)) + 30.0
	_leave = Rect2(474.0 - wide, 6, wide, KeyTag.TALL)
	draw_style_box(KeyTag.plate(KeyTag.NIGHT), _leave)
	KeyTag.cap(self, _leave.position + Vector2(5, 3), "X", KeyTag.NIGHT, _held.has(KEY_X))
	draw_string(UITheme.font(), _leave.position + Vector2(22, 14 if UITheme.has_han(words) else 13), words, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, KeyTag.NIGHT.ink)


static func _wide(words: String) -> float:
	return UITheme.font().get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x


## 台词牌。x 是中线，y 是下沿往上数：两行的往上长，不往下压到人。
func _plate(words: String, x: float, y: float, tone := Color("#ffe6b8"), limit := 236.0) -> void:
	var rows := _fold(words, limit)
	var wide := 0.0
	for row in rows:
		wide = maxf(wide, ceilf(_wide(row)))
	wide += 14.0
	var tall := KeyTag.TALL + 15.0 * (rows.size() - 1)
	var box := Rect2(clampf(roundf(x - wide * 0.5), 4.0, 476.0 - wide), maxf(4.0, y - tall + KeyTag.TALL), wide, tall)
	draw_style_box(KeyTag.plate(KeyTag.NIGHT), box)
	for i in rows.size():
		draw_string(UITheme.font(), box.position + Vector2(7, (14 if UITheme.has_han(words) else 13) + 15 * i), rows[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 14, tone)


## 太长就从最靠中间的空格或者标点后头断成两行。
static func _fold(words: String, limit: float) -> PackedStringArray:
	if _wide(words) <= limit:
		return PackedStringArray([words])
	var best := -1
	for i in range(1, words.length() - 1):
		if words[i] in [" ", "，", "。", "？", "、"] and words[i + 1] not in ["?", "!", ":"] and (best < 0 or absi(i * 2 - words.length()) < absi(best * 2 - words.length())):
			best = i
	if best < 0:
		return PackedStringArray([words])
	return PackedStringArray([words.left(best + 1).strip_edges(), words.substr(best + 1).strip_edges()])


## 画第 i 帧。(x, y) 是那一层的原点；clip 那一行往下不画。
func put(what: String, i: int, x: float, y: float, clip := 999.0, tint := Color.WHITE) -> void:
	var f: Array = info[what][i]
	var top: float = y + f[5]
	var tall: float = minf(f[3], clip - top)
	if tall > 0.0 and f[2] > 0.0:
		draw_texture_rect_region(_sheet(what), Rect2(x + f[4], top, f[2], tall), Rect2(f[0], f[1], f[2], tall), tint)


func _sheet(what: String) -> Texture2D:
	var file := _name() + "_" + what
	if not _art.has(file):
		var path := ART + file + ".png"
		# 刚画出来、还没导入的图也能看
		_art[file] = load(path) if ResourceLoader.exists(path) else ImageTexture.create_from_image(Image.load_from_file(ProjectSettings.globalize_path(path)))
	return _art[file]


static func _read(path: String) -> Dictionary:
	if not _json.has(path):
		var got: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
		_json[path] = got if got is Dictionary else {}
	return _json[path]
