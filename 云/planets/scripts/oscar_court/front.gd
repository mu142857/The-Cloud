extends RefCounted
## 法务街西头的星球最高法院和公正雕像，2026-12-30。图是 tools/oscar_court/export.py 拆出来的，位置都在 court.json 里，这里不另写。
## 从后往前：door（门里和门扇，主角进门时站在它前面）→ 街上的墙 → base（法院的墙、柱子、闸杆、灯、像、字）→ behind（站得比主角高的人）→ 主角 → ahead（站得比主角低的人）。
## 台阶上的人各站各的，不挡路：喘气，隔几秒换换脚、抖抖雨。
const ART := "res://planets/art/oscar/law/"
const C := -490.0                      # 门的正中
const DECK := 170.0                    # 门前平台
const STATUE := -104.0
const SIDE := -787.0                   # 侧门，锁着
const STAIR := Vector2(-629, -351)     # 站在台阶上左右能走到哪
const FEET_LAMPS := [-632.0, -582.0, -538.0, -442.0, -398.0, -348.0]
const NAME := ["Supreme Court", "星球最高法院", "Cour suprême"]
const WAY := [["Supreme", "Court"], ["星球", "最高法院"], ["Cour", "suprême"]]

static var _info := {}

var treads: Array = []
var door := Sprite2D.new()
var base := Node2D.new()
var behind := Node2D.new()
var ahead := Node2D.new()
var arms := Sprite2D.new()
var spill := Sprite2D.new()
var way := Node2D.new()                # 西口旁边的指路牌，挂在街上那面墙上
var folk: Array[Sprite2D] = []
var _mood: Array[Dictionary] = []
var _words := Node2D.new()
var _rng := RandomNumberGenerator.new()


static func info() -> Dictionary:
	if _info.is_empty():
		var read: Variant = JSON.parse_string(FileAccess.get_file_as_string(ART + "court.json"))
		_info = read if read is Dictionary else {}
	return _info


static func art(name: String) -> Texture2D:
	var path := ART + "court_" + name + ".png"
	if ResourceLoader.exists(path):
		return load(path)
	return ImageTexture.create_from_image(Image.load_from_file(ProjectSettings.globalize_path(path)))      # 还没导入过的新图


static func put(s: Sprite2D, name: String) -> Sprite2D:
	var one: Dictionary = info()[name]
	s.centered = false
	s.texture = art(name)
	s.position = Vector2(one.at[0], one.at[1])
	if one.has("cell"):
		s.hframes = s.texture.get_width() / int(one.cell[0])
	return s


func build() -> void:
	_rng.seed = 17
	treads = info().treads.map(func(v: float) -> float: return float(v))
	put(door, "door")
	for one: String in ["wall", "columns"]:
		base.add_child(put(Sprite2D.new(), one))
	base.add_child(put(spill, "spill"))
	spill.modulate.a = 0.0
	base.add_child(put(arms, "arms"))
	var glow := put(Sprite2D.new(), "beam")
	var add := CanvasItemMaterial.new()
	add.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	glow.material = add
	base.add_child(glow)
	base.add_child(put(Sprite2D.new(), "statue"))
	base.add_child(_words)
	way.add_child(put(Sprite2D.new(), "way"))
	for one: String in info().folk:
		var s := put(Sprite2D.new(), "folk_" + one)
		s.name = one
		s.set_meta("feet", float(info()["folk_" + one].feet))
		folk.append(s)
	folk.sort_custom(func(a: Sprite2D, b: Sprite2D) -> bool: return a.get_meta("feet") < b.get_meta("feet"))
	for s: Sprite2D in folk:
		_mood.append(mood(_rng, 0.62 if s.name == "sleeper" else 0.42))
	sort(INF)
	write()


## 字：换语言以后再叫一次。
func write() -> void:
	for old: Node in _words.get_children():
		old.free()
	for old: Node in way.get_children():
		if old is Label:
			old.free()
	var lang := {"en": 0, "zh": 1, "fr": 2}.get(I18n.lang, 0) as int
	# 凿在石梁上：暗的一边在右下，像凹进去的
	for ink: Array in [["07090b", 1.0], ["93a09a", 0.0]]:
		if lang == 1:
			for i in 6:
				_label(_words, NAME[1][i], Rect2(C - 65 + i * 22 + ink[1], -1 + ink[1], 20, 24), ink[0])
		else:
			_label(_words, NAME[lang].to_upper(), Rect2(C - 100 + ink[1], -1 + ink[1], 200, 24), ink[0])
	var sign_: Array = info().sign
	for i in 3:
		var order: int = [1, 0, 2][i]
		_label(_words, NAME[order], Rect2(sign_[0] - 45, sign_[1] + 2 + i * 13, 90, 13), "7c867a" if i == 0 else "5e6860")
	for i in 4:
		_label(_words, "0017"[i], Rect2(C - 21 + 11 * i, 40, 10, 14), "a8905c")
	var at: Vector2 = Vector2(info().way.at[0], info().way.at[1])
	for i in 2:
		_label(way, WAY[lang][i], Rect2(at.x + 23, at.y + 8 + i * 14, 56, 14), "8b968b")


func _label(on: Node2D, words: String, box: Rect2, ink: String) -> void:
	var one := Label.new()
	one.text = words
	one.mouse_filter = Control.MOUSE_FILTER_IGNORE
	one.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	one.add_theme_color_override("font_color", Color(ink))
	on.add_child(one)
	UITheme.seat(one, box)


## 主角脚底在哪一行：站得比他低的人挡在他前面。
func sort(feet: float) -> void:
	for s: Sprite2D in folk:
		var to := ahead if float(s.get_meta("feet")) > feet + 1.0 else behind
		if s.get_parent() != to:
			if s.get_parent() != null:
				s.get_parent().remove_child(s)
			to.add_child(s)
	for one: Node2D in [behind, ahead]:
		var n := 0
		for s: Sprite2D in folk:
			if s.get_parent() == one:
				one.move_child(s, n)
				n += 1


func tick(dt: float) -> void:
	for i in folk.size():
		stir(folk[i], _mood[i], _rng, dt)


static func mood(rng: RandomNumberGenerator, slow := 0.42) -> Dictionary:
	return {"t": rng.randf() * 3.0, "wait": rng.randf_range(2.0, 6.0), "play": -1, "at": 0.0, "slow": slow}


## 一个人原地活着的样子。十六格：0 到 3 喘气，4 到 9 换脚，10 到 15 抖一抖。屋里的人（room.gd）也用它。
static func stir(s: Sprite2D, m: Dictionary, rng: RandomNumberGenerator, dt: float) -> void:
	if s.hframes < 16:
		return
	m.t += dt
	if m.play < 0:
		s.frame = int(m.t / m.slow) % 4
		m.wait -= dt
		if m.wait <= 0.0 and s.frame == 0:                         # 吐完一口气再动
			m.play = 4 if rng.randf() < 0.55 else 10
			m.at = 0.0
		return
	m.at += dt
	var f := int(m.at / (0.13 if m.play == 4 else 0.08))
	if m.play == 4 and f >= 3:                                      # 换脚的那几格，抬着的停久一点
		f = 3 if m.at < 0.95 else 4 if m.at < 1.08 else 5 if m.at < 1.2 else 6
	if f >= 6:
		m.play = -1
		m.t = 0.0
		m.wait = rng.randf_range(3.0, 9.0)
		s.frame = 0
	else:
		s.frame = int(m.play) + f
