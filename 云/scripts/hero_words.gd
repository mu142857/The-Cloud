class_name HeroWords
extends Node2D
## 主角说的话：没有对话框，字一个个蹦出来，高低、间距、斜度都差一点点（作者 12-24：「不需要对话框，字打出来不能那么工整，应该稍微的乱一点点」）。
##   say(字, 情绪, 宽)   换一句话，字里的换行照着换（换行不算一个字）；shown = 现在露出几个字（外面跟着口型给）。原点是第一行左上角，1 = 字的一个像素。
## 乱是按整格挪的：每个字错开几格，斜就是右半边比左半边高一两格，所以像素不会糊。同一句话每次乱得一样。
## 字外面有一圈深色，放在什么背景上都看得清。

const INK := Color("#f6dcbc")
const EDGE := Color("#2a1626")
const TINT := {"kill": Color("#f0a07c"), "love": Color("#f6c6c4")}
const SIZE := 14
const LINE := 20
const PUNCT := "，。！？、…—,.!?:;'’-"
const POP := 0.12             # 一个字蹦出来用多久

var shown := 0.0
var lines := 0
var auto := true

static var _glyphs := {}      # 字 → 像素（相对基线左端）
var _mood := "calm"
var _put: Array = []          # [字, 在哪, 斜几格, 第几个字]
var _born := {}
var _t := 0.0


func say(text: String, mood := "calm", width := 140.0) -> void:
	_mood = mood
	_put.clear()
	_born.clear()
	shown = 0.0
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(text)
	var x := 0.0
	var row := 0
	var i := 0
	var words := _words(text)
	var at := 0
	var ahead := 0
	for word in words:
		if word == "\n":                               # 写的人自己定的换行
			row += 1
			x = float(rng.randi_range(0, 5))
			ahead = 0
			at += 1
			continue
		if ahead <= 0:                                 # 新的半句：这一行放不下、另起一行放得下，就整个挪下去
			var half := 0.0
			for k in range(at, words.size()):
				half += _long(words[k])
				ahead += 1
				if words[k].right(1) in "，。！？、…":
					break
			if x > 0.0 and x + half > width and half <= width:
				x = width
		ahead -= 1
		at += 1
		if x > 0.0 and x + _long(word) > width:
			row += 1
			x = float(rng.randi_range(0, 5))           # 每一行开头也不对齐
		var lift := rng.randi_range(-1, 1)             # 整个词先错一点，词里的字母再错一点
		for ch: String in word:
			var cjk := ch.unicode_at(0) > 0x2e7f
			if ch != " ":
				var dy := lift + (rng.randi_range(-2, 2) if cjk else (rng.randi_range(-1, 1) if rng.randf() < 0.6 else 0))
				var lean: int = [-2, -1, -1, 0, 1, 1, 2][rng.randi() % 7] if cjk else [-1, 0, 0, 1][rng.randi() % 4]
				if ch in PUNCT:                        # 标点不斜，斜了句号会像逗号
					lean = 0
				_put.append([ch, Vector2(x, row * LINE + SIZE + dy), lean, i])
			x += _wide(ch) + (float(rng.randi_range(0, 2)) if cjk else float(rng.randi_range(0, 1)))
			i += 1
	lines = row + 1
	queue_redraw()


## 能断行的一小段：汉字一个一段（标点跟着前一个字走），别的按空格分
static func _words(text: String) -> PackedStringArray:
	var out := PackedStringArray()
	var glue := false
	for ch in text:
		if ch == "\n":
			out.append(ch)
			glue = false
			continue
		var cjk := ch.unicode_at(0) > 0x2e7f
		var tail := ch in "，。！？、…—!?:;»)" or ch in ",." and not (out.size() > 0 and out[-1].ends_with(" "))
		if out.is_empty() or out[-1] == "\n" or (not tail and (cjk or not glue)):
			out.append(ch)
		else:
			out[-1] += ch
		glue = ch != " " and not cjk and not (ch == "…")
	return out


static func _long(word: String) -> float:
	var w := 0.0
	for ch in word.strip_edges(false, true):
		w += _wide(ch) + 1.0
	return w


static func _wide(ch: String) -> float:
	return UITheme.font().get_char_size(ch.unicode_at(0), SIZE).x


## 从字体的字图里抠出这个字的像素
static func _glyph(ch: String) -> Array:
	if _glyphs.has(ch):
		return _glyphs[ch]
	var f := UITheme.font()
	var key := Vector2i(SIZE, 0)
	var g := f.get_glyph_index(SIZE, ch.unicode_at(0), 0)
	f.render_glyph(0, key, g)
	var out := []
	var r := f.get_glyph_uv_rect(0, key, g)
	var n := f.get_glyph_texture_idx(0, key, g)
	if n >= 0 and r.size.x > 0:
		var im := f.get_texture_image(0, key, n)
		var o := f.get_glyph_offset(0, key, g).round()
		for y in int(r.size.y):
			for x in int(r.size.x):
				if im.get_pixel(int(r.position.x) + x, int(r.position.y) + y).a > 0.5:
					out.append(Vector2(x, y) + o)
	_glyphs[ch] = out
	return out


func _process(dt: float) -> void:
	if auto:
		step(dt)


func step(dt: float) -> void:
	_t += dt
	queue_redraw()


func _draw() -> void:
	var on := {}
	for q in _put:
		var k: int = q[3]
		if k >= shown:
			break
		if not _born.has(k):
			_born[k] = _t
		var age: float = (_t - _born[k]) / POP
		var hop := 0.0
		if age < 1.0:                     # 从上面落下来，过一点头再回去
			hop = -3.0 if age < 0.35 else (1.0 if age < 0.75 else 0.0)
		match _mood:
			"kill":                       # 起杀心：偶尔抖一格
				hop += float(hash(Vector2i(k, int(_t * 11.0))) % 3 == 0)
			"love":                       # 飘
				hop += roundf(sin(_t * 4.0 - k * 0.7))
			"sad":                        # 越往后越往下掉
				hop += float(k % 5) * 0.5
		var w := maxf(_wide(q[0]), 2.0)
		for p: Vector2 in _glyph(q[0]):
			var c: Vector2 = p + q[1] + Vector2(0, roundf(hop) - roundf((p.x / w - 0.5) * q[2]))
			on[c.round()] = true
	for c: Vector2 in on:
		draw_rect(Rect2(c - Vector2(1, 0), Vector2(3, 1)), EDGE)
		draw_rect(Rect2(c - Vector2(0, 1), Vector2(1, 3)), EDGE)
	var ink: Color = TINT.get(_mood, INK)
	for c: Vector2 in on:
		draw_rect(Rect2(c, Vector2.ONE), ink)
