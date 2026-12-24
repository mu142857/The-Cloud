extends Node2D
## 主角桌宠（作者 12-24：「请你把这个做成那种桌宠，参考一下便当当项目的桌宠，我要他在我的桌子上说话」）。
## 立绘就是《云》的 HeroTalk，启动时从 ../云 抄最新的（见 启动.ps1）。这里只管窗口、鼠标、什么时候说话。
## 学便当当的地方：透明置顶的小窗口；窗口的形状就是他的轮廓，别处点下去直接落到桌面；
##   隔一阵自己说一句，戳一下会回嘴；按住提起来拖走；右键和托盘有菜单；台词是文本文件，改完保存就生效。
## 命令行（-- 后面）：--petqa 自查一遍，打 PET_QA 后退出；--film=目录 --secs=20 把画面存成图。这两种窗口都放在屏幕外面，--film 加 --big 拍放大的。

const SPAN := Vector2(276, 322)
const HEAD_X := 134.0                 # 帽子中间，字摆在这上面
const TOP := 170                      # 头顶上留给字的高度，屏幕像素
const WORDS := 2.0                   # 字放大几倍
const WIDE := 168.0                   # 一行字多宽，字的像素
const GAP := Vector2(25, 55)          # 自己说话隔多少秒，和便当当一样
const HOLD_SEC := 0.25                # 按住多久算提起来；按住挪几像素也算
const CELL := 4                       # 窗口形状的一格，立绘像素
const RESHAPE := 10.0                 # 平时隔多久把形状收紧一次（触手一晃就收太费电）；说完话、放下时马上收；要变大是当场变
const PORT := 47142                   # 只开一个：第二次启动只是把他叫回来
const CFG := "user://pet.cfg"
const LANG_NAMES := {"zh": "中文", "en": "English", "fr": "Français"}
const UI := {
	"say": ["Say something", "说一句", "Dis quelque chose"],
	"auto": ["Talks on his own", "自己会说话", "Parle tout seul"],
	"big": ["Twice as big", "放大一倍", "Deux fois plus grand"],
	"pin": ["Always on top", "总在最上面", "Toujours au-dessus"],
	"home": ["Back to the corner", "回到右下角", "Retour dans le coin"],
	"hide": ["Show / hide", "显示 / 藏起来", "Afficher / cacher"],
	"quit": ["Quit", "退出", "Quitter"],
}
enum { SAY, AUTO, BIG, PIN, HOME, HIDE, QUIT, LANG }

var hero: HeroTalk
var words: HeroWords
var auto_talk := true
var big := false
var pin := true

var _lines := {"say": [], "poke": [], "drop": []}
var _bag := {}
var _lines_time := 0
var _check := 0.0
var _next := 1.2                      # 刚打开先打个招呼
var _after := 0.0                     # 说完以后字还留多久
var _word_t := 0.0
var _masks := {}                      # 每一层图的像素，查鼠标是不是在他身上
var _blocks := {}                     # 图里的一块 → 有东西的格子
var _cells := PackedByteArray()       # 窗口形状，一格一个字节
var _cols := 0
var _seen := {}                       # 每一层上次在哪、哪一格
var _shape_t := 0.0
var _shape_max := 0                   # 自查用：算一次形状最多几微秒
var _cut := 0                         # 自查用：画了东西却落在形状外面的像素
var _down := false
var _right := false
var _down_t := 0.0
var _down_at := Vector2i.ZERO
var _held := false
var _grab := Vector2i.ZERO
var _lag := 0.0                       # 提着走时触手落在后面几像素
var _lag_v := 0.0
var _drop := 9.0                      # 放下以后过了多久
var _still := 9.0
var _was := Vector2i.ZERO
var _menu := PopupMenu.new()
var _tray := StatusIndicator.new()
var _server := TCPServer.new()
var _test := false
var _film := ""
var _secs := 20.0
var _t := 0.0
var _shot := 0


func _ready() -> void:
	var qa := false
	I18n.lang = "zh"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--film="):
			_film = a.trim_prefix("--film=")
		elif a.begins_with("--secs="):
			_secs = float(a.trim_prefix("--secs="))
		elif a == "--big":
			big = true
		elif a == "--petqa":
			qa = true
	_test = qa or _film != ""
	if not _test and _server.listen(PORT, "127.0.0.1") != OK:
		var c := StreamPeerTCP.new()
		c.connect_to_host("127.0.0.1", PORT)
		for i in 60:
			c.poll()
			if c.get_status() != StreamPeerTCP.STATUS_CONNECTING:
				break
			await get_tree().process_frame
		get_tree().quit()
		return
	get_window().transparent = true
	get_viewport().transparent_bg = true
	hero = HeroTalk.new()
	hero.auto = false
	add_child(hero)
	for n in hero._spr:
		_masks[n] = (hero._spr[n] as Sprite2D).texture.get_image()
	words = HeroWords.new()
	words.scale = Vector2.ONE * WORDS
	words.auto = false
	words.hide()
	add_child(words)
	var cfg := ConfigFile.new()
	if not _test and cfg.load(CFG) == OK:
		auto_talk = cfg.get_value("pet", "auto", true)
		big = cfg.get_value("pet", "big", false)
		pin = cfg.get_value("pet", "pin", true)
		var l := str(cfg.get_value("pet", "lang", "zh"))
		I18n.lang = l if LANG_NAMES.has(l) else "zh"
	_read_lines()
	_layout()
	if _test:
		get_window().position = Vector2i(-6000, -6000)
	else:
		get_window().always_on_top = pin
		if cfg.has_section_key("pet", "at"):
			get_window().position = _inside(cfg.get_value("pet", "at"))
		else:
			_go_home()
		_make_menu()
	if qa:
		_qa.call_deferred()
	elif _film != "":
		DirAccess.make_dir_recursive_absolute(_film)


# ===================================================================== 窗口
func _s() -> int:
	return 2 if big else 1


func _layout() -> void:
	var s := _s()
	var w := maxi(400, int(SPAN.x) * s + 40)
	get_window().size = Vector2i(w, TOP + 10 * s + int(SPAN.y) * s)
	hero.scale = Vector2.ONE * s
	hero.position = Vector2(floorf((w - SPAN.x * s) * 0.5), TOP + 10 * s)
	_shape_t = 0.0


## 窗口剪成他的轮廓。Godot 的 mouse_passthrough 在 Windows 上只穿透到同一个程序的窗口，点不到桌面（12-24 量过）；
## 剪掉的地方才真的不挡鼠标。剪掉的地方也画不出来，所以要变大时当场变大，变小攒着一起收。
func _shape(dt: float) -> void:
	var t0 := Time.get_ticks_usec()
	var c := CELL * _s()
	var size := get_window().size
	_shape_t -= dt
	var fresh := _shape_t <= 0.0
	var old := _cells
	if fresh:
		_shape_t = RESHAPE
		_seen.clear()
		_cols = ceili(float(size.x) / c)
		_cells = PackedByteArray()
		_cells.resize(_cols * ceili(float(size.y) / c))
	var grew := false
	for n in hero._spr:
		var s: Sprite2D = hero._spr[n]
		if not s.visible:
			continue
		var now := [s.position, s.region_rect]
		if _seen.get(n) == now:
			continue
		_seen[n] = now
		for b: Vector2 in _block(n, s.region_rect):
			grew = _fill(Rect2(hero.position + (s.position + b) * _s(), Vector2.ONE * c), c) or grew
	for i in hero._eyes.size():
		var at: Vector2 = hero._eyes[i].position
		if _seen.get(i) != at:
			_seen[i] = at
			grew = _fill(Rect2(hero.position + (at + Vector2(6, 6)) * _s(), Vector2(32, 28) * _s()), c) or grew
	if words.visible:
		if _seen.get("words") != [words.position, hero.text]:
			_seen["words"] = [words.position, hero.text]
			for q in words._put:                         # 字会蹦、会歪、外面有一圈边，四面多留几格
				var at: Vector2 = q[1] + Vector2(-2, -HeroWords.SIZE - 5)
				grew = _fill(Rect2(words.position + at * WORDS, Vector2(HeroWords._wide(q[0]) + 4.0, HeroWords.SIZE + 13) * WORDS), c) or grew
	if grew and not fresh or fresh and _cells != old:
		get_window().mouse_passthrough_polygon = _outline(c)
	_shape_max = maxi(_shape_max, Time.get_ticks_usec() - t0)


func _fill(r: Rect2, c: int) -> bool:
	var grew := false
	var rows := _cells.size() / _cols
	for y in range(maxi(0, floori(r.position.y / c)), mini(rows, ceili(r.end.y / c))):
		for x in range(maxi(0, floori(r.position.x / c)), mini(_cols, ceili(r.end.x / c))):
			if _cells[y * _cols + x] == 0:
				_cells[y * _cols + x] = 1
				grew = true
	return grew


## 这一块图里哪些小方块有像素，算过就记着
func _block(n: String, reg: Rect2) -> PackedVector2Array:
	var key := [n, reg]
	if _blocks.has(key):
		return _blocks[key]
	var out := PackedVector2Array()
	var im := (_masks[n] as Image).get_region(Rect2i(reg))
	var z := im.get_size()
	for y in range(0, z.y, CELL):
		for x in range(0, z.x, CELL):
			if _any(im, x, y, z):
				out.append(Vector2(x, y))
	_blocks[key] = out
	return out


static func _any(im: Image, x: int, y: int, z: Vector2i) -> bool:
	for v in range(y, mini(y + CELL, z.y)):
		for u in range(x, mini(x + CELL, z.x)):
			if im.get_pixel(u, v).a > 0.0:
				return true
	return false


## 一行行的横条串成一个多边形：每条都从左上角原点出发、画一圈再回原点，来回的线重合，不算面积
func _outline(c: int) -> PackedVector2Array:
	var out := PackedVector2Array()
	var rows := _cells.size() / _cols
	var open := {}                               # 横条 [左, 右] → 从哪一行开始；上下一样宽的并成一条
	for y in rows + 1:
		var runs := {}
		if y < rows:
			var x := 0
			while x < _cols:
				if _cells[y * _cols + x] == 0:
					x += 1
					continue
				var a := x
				while x < _cols and _cells[y * _cols + x] == 1:
					x += 1
				runs[Vector2i(a, x)] = open.get(Vector2i(a, x), y)
		for k: Vector2i in open:
			if not runs.has(k):
				var p := Vector2(k.x, open[k]) * c
				var q := Vector2(k.y, y) * c
				out.append_array([Vector2.ZERO, p, Vector2(q.x, p.y), q, Vector2(p.x, q.y), p])
		open = runs
	out.append(Vector2.ZERO)
	return out


func _area(at: Vector2i) -> Rect2i:
	for i in DisplayServer.get_screen_count():
		if Rect2i(DisplayServer.screen_get_position(i), DisplayServer.screen_get_size(i)).has_point(at):
			return DisplayServer.screen_get_usable_rect(i)
	return DisplayServer.screen_get_usable_rect(DisplayServer.get_primary_screen())


## 整个窗口留在屏幕里，任务栏上面：这样字永远看得到，也不会拖丢
func _inside(at: Vector2i) -> Vector2i:
	var z := get_window().size
	var r := _area(at + z / 2)
	return at.clamp(r.position, (r.end - z).max(r.position))


func _go_home() -> void:
	var r := DisplayServer.screen_get_usable_rect(DisplayServer.get_primary_screen())
	get_window().position = r.end - get_window().size - Vector2i(24, 0)


func _save() -> void:
	if _test:
		return
	var cfg := ConfigFile.new()
	var v := {"auto": auto_talk, "big": big, "pin": pin, "lang": I18n.lang, "at": get_window().position}
	for k in v:
		cfg.set_value("pet", k, v[k])
	cfg.save(CFG)


func _show_up() -> void:
	get_window().show()
	get_window().position = _inside(get_window().position)
	get_window().always_on_top = pin


# ===================================================================== 菜单
func _make_menu() -> void:
	var th := Theme.new()
	th.default_font = load("res://fonts/PixelFont_ui.ttf")
	th.default_font_size = 28
	_menu.theme = th
	add_child(_menu)
	_menu.id_pressed.connect(_pick)
	_fill_menu()
	_tray.tooltip = "云"
	_tray.icon = load("res://icon.png")
	add_child(_tray)
	_tray.menu = _tray.get_path_to(_menu)
	_tray.pressed.connect(func(button: int, _at: Vector2i) -> void:
		if button == MOUSE_BUTTON_LEFT:
			_show_up())


func _fill_menu() -> void:
	_menu.clear()
	_menu.add_item(I18n.row_text(UI["say"]), SAY)
	_menu.add_separator()
	for e in [["auto", AUTO, auto_talk], ["big", BIG, big], ["pin", PIN, pin]]:
		_menu.add_check_item(I18n.row_text(UI[e[0]]), e[1])
		_menu.set_item_checked(_menu.get_item_index(e[1]), e[2])
	_menu.add_separator()
	for i in I18n.LANGS.size():
		var l: String = I18n.LANGS[i]
		_menu.add_radio_check_item(LANG_NAMES[l], LANG + i)
		_menu.set_item_checked(_menu.get_item_index(LANG + i), l == I18n.lang)
	_menu.add_separator()
	_menu.add_item(I18n.row_text(UI["home"]), HOME)
	_menu.add_item(I18n.row_text(UI["hide"]), HIDE)
	_menu.add_item(I18n.row_text(UI["quit"]), QUIT)


func _pick(id: int) -> void:
	match id:
		SAY:
			_show_up()
			_say("say")
		AUTO:
			auto_talk = not auto_talk
			_next = randf_range(GAP.x, GAP.y)
		BIG:
			var foot := get_window().position + Vector2i(get_window().size.x / 2, get_window().size.y)
			big = not big
			_hush()
			_layout()
			get_window().position = _inside(foot - Vector2i(get_window().size.x / 2, get_window().size.y))
		PIN:
			pin = not pin
			get_window().always_on_top = pin
		HOME:
			_show_up()
			_go_home()
		HIDE:
			if get_window().visible:
				get_window().hide()
			else:
				_show_up()
		QUIT:
			_save()
			get_tree().quit()
			return
		_:
			I18n.lang = I18n.LANGS[id - LANG]
			_hush()
			_read_lines()
	_fill_menu()
	_save()


# ===================================================================== 台词
func _lines_path() -> String:
	return ProjectSettings.globalize_path("res://台词/%s.txt" % I18n.lang)


func _read_lines() -> void:
	_lines_time = FileAccess.get_modified_time(_lines_path())
	_lines = parse_lines(FileAccess.get_file_as_string(_lines_path()))
	_bag.clear()


## 一行一句：台词 | 情绪 | 动作。写错了情绪或动作就当没写。
static func parse_lines(src: String) -> Dictionary:
	var out := {"say": [], "poke": [], "drop": []}
	var to := "say"
	for raw in src.split("\n"):
		var row := raw.strip_edges()
		if row == "" or row.begins_with("#"):
			continue
		if row.begins_with("["):
			var k := row.trim_prefix("[").trim_suffix("]")
			to = k if out.has(k) else "say"
			continue
		var p := row.split("|")
		var mood := p[1].strip_edges() if p.size() > 1 else ""
		var act := p[2].strip_edges() if p.size() > 2 else ""
		out[to].append([p[0].strip_edges(), mood if HeroTalk.MOOD.has(mood) else "calm", act if HeroTalk.ACTS.has(act) else "nod"])
	return out


## 从没说过的里抽，一轮说完再洗牌
func _say(kind: String) -> void:
	var all: Array = _lines[kind]
	if all.is_empty():
		return
	if (_bag.get(kind, []) as Array).is_empty():
		_bag[kind] = range(all.size())
		_bag[kind].shuffle()
	_speak(all[_bag[kind].pop_back()])


func _speak(l: Array) -> void:
	hero.say(l[0], l[1], l[2])
	words.say(l[0], l[1], WIDE)
	_place_words()
	words.show()
	_after = 2.4 + l[0].length() * hero.char_sec() * 0.5
	_next = randf_range(GAP.x, GAP.y)


## 字摆在帽子上面：最后一行贴着帽顶，往上长；左右居中，不出窗口
func _place_words() -> void:
	var right := 0.0
	for q in words._put:
		right = maxf(right, q[1].x + HeroWords._wide(q[0]))
	var half := right * WORDS * 0.5
	var mid := clampf(hero.position.x + HEAD_X * _s(), half + 8.0, get_window().size.x - half - 8.0)
	words.position = Vector2(roundf(mid - half), hero.position.y - 8 * _s() - 6 - words.lines * HeroWords.LINE * WORDS)


func _hush() -> void:
	hero.shut_up()
	hero.mood = "calm"
	words.hide()
	_shape_t = 0.0


func _talk_tick(dt: float) -> void:
	if hero.text != "":
		words.shown = hero.said / hero.char_sec() + 1.0
		_word_t += dt
		if _word_t > 1.0 / 30.0:             # 字是一格一格画的，一秒画 30 次就够
			words.step(_word_t)
			_word_t = 0.0
		if not hero.talking():
			_after -= dt
			if _after <= 0.0:
				_hush()
		return
	_next -= dt
	if _next <= 0.0 and auto_talk and not _held and get_window().visible:
		_say("say")


# ===================================================================== 每帧
func _process(dt: float) -> void:
	if hero == null:
		return
	dt = 1.0 / 60.0 if _film != "" else minf(dt, 0.05)
	_t += dt
	if not _test:
		_mouse(dt)
		_chores(dt)
	elif _film != "":
		hero.gaze_at(Vector2(150 + sin(_t) * 300.0, 100))
		var up := fmod(_t, 8.0) > 6.0             # 每 8 秒提起来晃 2 秒
		if up and not _held:
			_hush()
			_lag_v = 400.0
			_next = 2.2
		elif _held and not up:
			_drop = 0.0
			_shape_t = 0.0
		_held = up
	else:
		return
	_tick(dt)
	if _film != "":
		if _t >= _shot * 0.05:
			_shot += 1
			_grab_shot.call_deferred(_shot)
		if _t > _secs:
			print("PET_FILM 剪掉的像素 ", _cut, " 算形状最慢 ", _shape_max, " 微秒 格子 ", _cells.count(1), "/", _cells.size())
			get_tree().quit()


func _tick(dt: float) -> void:
	_talk_tick(dt)
	hero.ground = not _held
	hero.step(dt)
	_carry(dt)
	_shape(dt)


## 提起来：触手垂下去，拖着走时落在后面晃；放下来压一下再弹起。都是整像素挪，不转图，不然像素会花。
func _carry(dt: float) -> void:
	var n := maxi(1, ceili(dt / 0.01))
	for i in n:
		_lag_v += (-_lag * 180.0 - _lag_v * 9.0) * dt / n
		_lag = clampf(_lag + _lag_v * dt / n, -9.0, 9.0)
	_drop += dt
	var x := roundf(_lag)
	var up := 0.0
	if _held:
		up = 5.0
	elif _drop < 0.5:
		up = roundf(-5.0 * exp(-_drop * 7.0) * cos(_drop * 22.0))
	for k in hero._spr:
		if k == "legs":
			hero._spr[k].position.x += x
		elif k == "knife":
			hero._spr[k].position += Vector2(roundf(x * 0.5), -up)
		elif k != "shadow":
			hero._spr[k].position.y -= up
	for e in hero._eyes:
		e.position.y -= up


func _chores(dt: float) -> void:
	_check += dt
	if _check > 1.0:
		_check = 0.0
		if FileAccess.get_modified_time(_lines_path()) != _lines_time:
			_read_lines()
	if _server.is_connection_available():
		_server.take_connection()
		_show_up()
		if hero.text == "":
			_say("poke")


# ===================================================================== 鼠标
## 这一点（窗口里的像素）是不是在他身上
func hit(p: Vector2) -> bool:
	var q := (p - hero.position) / hero.scale
	for n in _masks:
		var s: Sprite2D = hero._spr[n]
		if n == "shadow" or not s.visible:
			continue
		var im: Image = _masks[n]
		for o in [Vector2.ZERO, Vector2(2, 0), Vector2(-2, 0), Vector2(0, 2), Vector2(0, -2)]:
			var at: Vector2 = (q + o - s.position).floor()
			if Rect2(Vector2.ZERO, s.region_rect.size).has_point(at):
				var c := Vector2i(at + s.region_rect.position)
				if Rect2i(Vector2i.ZERO, im.get_size()).has_point(c) and im.get_pixelv(c).a > 0.25:
					return true
	return false


func _mouse(dt: float) -> void:
	var win := get_window()
	var m := DisplayServer.mouse_get_position()
	_still = 0.0 if m != _was else _still + dt
	if _still < 3.0 or _down:
		hero.gaze_at((Vector2(m - win.position) - hero.position) / hero.scale)
	else:
		hero.gaze_free()
	if _down:
		_down_t += dt
		if not DisplayServer.mouse_get_button_state() & MOUSE_BUTTON_MASK_LEFT:
			_release()
		else:
			if not _held and (_down_t > HOLD_SEC or Vector2(m - _down_at).length() > 6.0):
				_held = true
				_hush()
				hero.mood = "wide"
			if _held:
				var to := _inside(m - _grab)
				_lag_v -= (to.x - win.position.x) * 3.0 / _s()
				win.position = to
	_was = m


func _release() -> void:
	_down = false
	if _held:
		_held = false
		_shape_t = 0.0
		_drop = 0.0
		hero.mood = "calm"
		if randf() < 0.6:
			_say("drop")
		_save()
	else:
		hero.blink()
		_say("poke")


func _input(e: InputEvent) -> void:
	if hero == null or _test or not e is InputEventMouseButton:
		return
	var b := e as InputEventMouseButton
	if b.button_index == MOUSE_BUTTON_LEFT and b.pressed and not _down and hit(b.position):
		_down = true
		_down_t = 0.0
		_down_at = DisplayServer.mouse_get_position()
		_grab = _down_at - get_window().position
	elif b.button_index == MOUSE_BUTTON_RIGHT and not b.pressed and hit(b.position):
		_menu.reset_size()
		var r := _area(DisplayServer.mouse_get_position())
		var at := DisplayServer.mouse_get_position()
		_menu.position = at.clamp(r.position, (r.end - _menu.size).max(r.position))
		_menu.popup()


# ===================================================================== 自查
func _grab_shot(i: int) -> void:
	var cells := _cells.duplicate()
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.save_png("%s/%04d.png" % [_film, i])
	var c := CELL * _s()
	for y in im.get_height():
		for x in im.get_width():
			if cells[y / c * _cols + x / c] == 0 and im.get_pixel(x, y).a > 0.0:
				_cut += 1


## 三种语言、两种大小，每句话都说完：情绪动作没写错、字都放得下、说完字会收；鼠标判定；拖不出屏幕；提起放下会停稳
func _qa() -> void:
	var bad: Array[String] = []
	var count := 0
	for lang in I18n.LANGS:
		I18n.lang = lang
		_read_lines()
		for row in FileAccess.get_file_as_string(_lines_path()).split("\n"):
			var p := row.split("|")
			if p.size() > 1 and not row.begins_with("#") and (not HeroTalk.MOOD.has(p[1].strip_edges()) or p.size() > 2 and not HeroTalk.ACTS.has(p[2].strip_edges())):
				bad.append("情绪或动作写错 " + row)
		for b in [false, true]:
			big = b
			_layout()
			for k in _lines:
				if _lines[k].is_empty():
					bad.append(lang + " 没有台词 " + k)
				for l in _lines[k]:
					count += 1
					_speak(l)
					await get_tree().process_frame
					var end := 0.0
					for q in words._put:
						end = maxf(end, words.position.x + (q[1].x + HeroWords._wide(q[0]) + 1.0) * WORDS)
						if HeroWords._glyph(q[0]).is_empty():
							bad.append("没有这个字 " + q[0])
					if words.position.x < 2.0 or words.position.y < 2.0 or end > get_window().size.x:
						bad.append("放不下 %d 行 %s" % [words.lines, l[0]])
					for f in 60 * 20:
						_talk_tick(1.0 / 60.0)
						hero.step(1.0 / 60.0)
						if hero.text == "":
							break
					if words.visible or hero.text != "":
						bad.append("没收住 " + l[0])
	big = false
	_layout()
	_tick(0.016)
	for c in [[Vector2(130, 60), true], [Vector2(130, 180), true], [Vector2(20, 60), false], [Vector2(225, 20), false]]:
		if hit(hero.position + c[0]) != c[1]:
			bad.append("鼠标判定 %s" % c[0])
	var r := DisplayServer.screen_get_usable_rect(DisplayServer.get_primary_screen())
	for at in [Vector2i(-9999, -9999), Vector2i(99999, 99999), Vector2i(300, -500)]:
		if r.has_area() and not r.encloses(Rect2i(_inside(at), get_window().size)):
			bad.append("跑出屏幕 %s" % _inside(at))
	_held = true
	_lag_v = 400.0
	for i in 30:
		_tick(1.0 / 60.0)
	_held = false
	_drop = 0.0
	for i in 120:
		_tick(1.0 / 60.0)
	if absf(_lag) > 0.4:
		bad.append("放下以后还在晃 %f" % _lag)
	print("PET_QA ", "PASSED" if bad.is_empty() else "FAILED", " 说了 ", count, " 句 ", bad.slice(0, 8))
	get_tree().quit(0 if bad.is_empty() else 1)
