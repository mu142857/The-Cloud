extends Node2D
## 主角说话的独立试玩（2026-12-24）：scenes/hero_talk_test.tscn，编辑器里打开按 F6。
##   鼠标 = 他看哪儿；空格 = 下一句；L 换语言；Esc 退出。台词是占位的，等作者写。
## 录一句自己的话、透明背景（做表情包 / 动图用）：--film=目录 --say=第一行\\n第二行 --mood=calm --act=shrug --alpha --secs=5
## 命令行（-- 后面）：--film=目录 --secs=22  自动演一遍，每 0.05 秒存一张图；--talkqa  把每种情绪、动作、角度走一遍，打 HERO_TALK_QA 后退出；--lang=zh/en/fr。

const LINES := [
	[["This is for you. The knife or the flower. Pick one.", "送给你。刀和花，你选一个吧。", "C'est pour toi. Le couteau ou la fleur. Choisis."], "sweet", "choose"],
	[["Wait. Did you just... say something nice to me?", "等等。你刚才……是在夸我吗？", "Attends. Tu viens... de me faire un compliment ?"], "love", "sniff"],
	[["The wanted poster? No. That one's much uglier.", "通缉令上那个？不是我。那个丑多了。", "L'avis de recherche ? Non. Lui est bien plus laid."], "calm", "shrug"],
	[["Go on. Say that again.", "来，你再说一遍。", "Vas-y. Répète un peu."], "kill", "loom"],
	[["...Everyone leaves in the end. It's fine.", "……反正最后都会走的。没事。", "...Tout le monde finit par partir. C'est rien."], "sad", "nod"],
]
const HINT := {"zh": "鼠标：他看哪儿   空格：下一句   L：语言", "en": "Mouse: where he looks   Space: next line   L: language", "fr": "Souris : son regard   Espace : suite   L : langue"}

const WORD := 1.5             # 字的一个像素多大：立绘像素的两倍
const WIDE := 134.0           # 一行最多多宽（字的像素）

var hero: HeroTalk
var words: HeroWords
var _hint: Label
var _n := -1
var _wait := 0.6
var _film := ""
var _one: Array = []          # --say 给的那一句：[字, 情绪, 动作]，只说一遍
var _alpha := false
var _secs := 24.0
var _t := 0.0
var _shot := 0
var _still := 9.0
var _was := Vector2.ZERO


func _ready() -> void:
	GameSettings.load_and_apply()
	var qa := false
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--film="):
			_film = a.trim_prefix("--film=")
		elif a.begins_with("--secs="):
			_secs = float(a.trim_prefix("--secs="))
		elif a.begins_with("--lang="):
			I18n.lang = a.trim_prefix("--lang=")
		elif a.begins_with("--say="):
			_one = [a.trim_prefix("--say="), "calm", "nod"] if _one.is_empty() else [a.trim_prefix("--say="), _one[1], _one[2]]
		elif a.begins_with("--mood=") or a.begins_with("--act="):
			if _one.is_empty():
				_one = ["", "calm", "nod"]
			_one[1 if a.begins_with("--mood=") else 2] = a.get_slice("=", 1)
		elif a == "--alpha":
			_alpha = true
		elif a == "--talkqa":
			qa = true
	hero = HeroTalk.new()
	hero.scale = Vector2.ONE * 0.75               # 1280×720 时立绘一个像素正好占两个屏幕像素
	hero.position = Vector2(24, 26)
	add_child(hero)
	if _alpha:
		get_viewport().transparent_bg = true
		hero.ground = false
	var ui := CanvasLayer.new()
	add_child(ui)
	words = HeroWords.new()
	words.scale = Vector2.ONE * WORD
	words.position = Vector2(258, 66)
	add_child(words)
	_hint = _label(ui, Vector2(262, 248), 214)
	_hint.modulate = Color("#c9a99a")
	_hint.visible = _film == ""
	_lang()
	if qa:
		_qa.call_deferred()
	elif _film != "":
		hero.auto = false
		words.auto = false
		DirAccess.make_dir_recursive_absolute(_film)
		get_window().mode = Window.MODE_WINDOWED
		get_window().size = Vector2i(1280, 720)
	elif DisplayServer.get_name() != "headless":
		get_window().mode = Window.MODE_WINDOWED
		get_window().size = Vector2i(1280, 720)


func _label(ui: CanvasLayer, at: Vector2, w: float) -> Label:
	var l := Label.new()
	l.theme = UITheme.get_theme()
	l.position = at
	l.size = Vector2(w, 20)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.add_theme_color_override("font_color", Color("#f6dcbc"))
	ui.add_child(l)
	return l


func _lang() -> void:
	_hint.text = HINT.get(I18n.lang, HINT["en"])


func _draw() -> void:
	if _alpha:
		return
	draw_rect(Rect2(0, 0, 480, 270), Color("#4a3040"))
	draw_rect(Rect2(0, 0, 480, 226), Color("#5a3a48"))
	draw_circle(Vector2(128, 122), 112, Color("#6d4650"))
	draw_circle(Vector2(128, 122), 88, Color("#805560"))
	draw_rect(Rect2(0, 226, 480, 44), Color("#8f6466"))


func _next() -> void:
	if not _one.is_empty():
		var line: String = _one[0]
		hero.say(line.replace("\\n", ""), _one[1], _one[2])
		words.say(line.replace("\\n", "\n"), _one[1], WIDE)
		return
	_n = (_n + 1) % LINES.size()
	var l: Array = LINES[_n]
	hero.say(I18n.row_text(l[0]), l[1], l[2])
	words.say(hero.text, l[1], WIDE)


func _process(dt: float) -> void:
	if _film != "":
		dt = 1.0 / 60.0
	_t += dt
	if _film != "":
		hero.step(dt)
		words.step(dt)
		_wait -= dt
		if hero.text == "" or not hero.talking() and hero.said > hero.text.length() * hero.char_sec() + 1.3:
			if _wait <= 0.0 and (_one.is_empty() or hero.text == ""):
				_wait = 0.4
				_next()
		# 样片里没有鼠标：说话时看着你，说完看别处；只说一句时结尾再看回来，好接上开头
		if hero.talking() or hero.text == "" or not _one.is_empty() and _t > _secs - 1.0:
			hero.gaze_at(Vector2(190, 100) + Vector2(sin(_t * 0.9) * 60.0, 0))
		else:
			hero.gaze_free()
		if _t >= _shot * 0.05:
			_shot += 1
			_grab.call_deferred(_shot)
		if _t > _secs:
			get_tree().quit()
	else:
		var m := hero.get_local_mouse_position()
		_still = 0.0 if m.distance_to(_was) > 1.0 else _still + dt
		_was = m
		if _still < 3.0:
			hero.gaze_at(m)
		else:
			hero.gaze_free()
	words.shown = hero.said / hero.char_sec() + 1.0 if hero.text != "" else 0.0


func _grab(i: int) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%04d.png" % [_film, i])


func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo:
		match e.keycode:
			KEY_SPACE, KEY_ENTER:
				_next()
			KEY_L:
				I18n.lang = {"zh": "en", "en": "fr", "fr": "zh"}.get(I18n.lang, "zh")
				_lang()
			KEY_ESCAPE:
				get_tree().quit()
	elif e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		_next()


## 每句话、每种语言、每个动作都演完；格子不出图、眼睛不出眼眶、说完了嘴要合上、字放得下
func _qa() -> void:
	hero.auto = false
	var bad: Array[String] = []
	var seen := {}
	var hist: Array[Vector3i] = [hero._at, hero._at]      # 头最近两次换到哪一档
	var held := 9
	var shake := 0
	for lang in ["zh", "en", "fr"]:
		I18n.lang = lang
		for mood in HeroTalk.MOOD:
			for act in HeroTalk.ACTS:
				var line := I18n.row_text(LINES[seen.size() % LINES.size()][0])
				hero.say(line, mood, act)
				var acting := 0.0
				while hero.said < line.length() * hero.char_sec() + 1.6:
					hero.gaze_at(Vector2(150, 80) + Vector2.from_angle(hero.said * 3.0) * 400.0)
					hero.step(1.0 / 60.0)
					for n in hero._spr:
						var s: Sprite2D = hero._spr[n]
						if not Rect2(Vector2.ZERO, s.texture.get_size()).encloses(s.region_rect):
							bad.append("%s 出图 %s" % [n, s.region_rect])
					seen[hero._spr["skin"].region_rect.position] = true
					held += 1
					if hero._at != hist[1]:
						shake += int(hero._at == hist[0] and held < 6)      # 0.1 秒之内换过去又换回来 = 抖
						hist = [hist[1], hero._at]
						held = 0
					if hero._act != "":
						acting = hero.said
				if hero._mouth() != HeroTalk.MOOD[mood]["mouth"] or hero._pose != HeroTalk.REST:
					bad.append("%s/%s 说完没收住" % [mood, act])
		for l in LINES:
			var line := I18n.row_text(l[0])
			words.say(line, l[1], WIDE)
			var last: Vector2 = words._put[-1][1]
			for q in words._put:
				last = last.max(q[1] + Vector2(HeroWords._wide(q[0]), 4))
				if HeroWords._glyph(q[0]).is_empty():
					bad.append("没有这个字 " + q[0])
			if words.position.x + last.x * WORD > 474.0 or words.position.y + last.y * WORD > 236.0:
				bad.append("字太长 %s %s" % [line, last])
	if shake > 0:
		bad.append("头抖了 %d 次" % shake)
	print("HERO_TALK_QA ", "PASSED" if bad.is_empty() else "FAILED", " 用到头的格子 ", seen.size(), " ", bad.slice(0, 6))
	get_tree().quit(0 if bad.is_empty() else 1)
