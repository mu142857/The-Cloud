extends Node2D
## 引她往西去渠尾：水窖后门开了以后，渠里顺水漂过一只空罐子、一块趴着螃蟹的木板，最后是一只开着盖、自己转着响的音乐盒。
## 设计 → ../云/docs/砂岩星球/做法_引她往西.md。数 → data/flood.json 的 lure。图 → art/newlook/box/，../云/tools/sand_town/音乐盒.py 出的。声音 → tools/box_sfx.py。
## flood.gd 建，挂在它前头那层、水的上面，坐标是镇坐标。水面多高、浪到哪儿了，都问它。
##
## 音乐盒：她在底下那条窖水路上走到 from → 石头堆跟前冒个泡浮上来（渠在石头堆那儿是断的，水从底下过）→ 漂到回水里打转等她 → 她走近，漂到最东那块石墩底下一碰一碰
## → 浪来了把它带走，撞上一块石墩转半圈 → 卡在最西那块石墩边上，她拿。大喝水的没了就没有浪，它自己顺着渠漂过去。

enum { NONE, POP, DRIFT, EDDY, LURE, WAIT, WAVE, STUCK, GOT }
const KIT := "res://planets/art/newlook/box/"
const CELL := Vector2(24, 17)
const FOOT := Vector2(12, 17)               # 一格里盒底正中
const STOP := [3.75, 4.65]                  # 小调里停的那一下，和 tools/box_sfx.py 一样
const LONG := 8.0
const WET := Color8(16, 42, 36)
const GLINT := Color8(126, 142, 112)
const SHUT := 0.25                          # 合上盖，声音多快收掉

var tide: Node2D                            # flood.gd
var law: Node
var main: Node
var area: Node2D
var q: Dictionary = {}
var st: int = NONE
var x: float = 0.0
var v: float = 0.0
var t: float = 0.0                          # 这一段过了几秒
var turn: float = 0.0                       # 转到第几面，一圈是 8
var spin: float = 0.0                       # 一秒转几面
var ashore: float = 0.0                     # 0 = 在渠里，1 = 让浪带上了路
var hop: float = 0.0                        # 撞上石头颠起来几像素
var vh: float = 0.0
var things: Array[Dictionary] = []          # 罐子、木板：{id, x, v, st 0 没来 / 1 漂着 / 2 搁在渠尾, t, ashore}
var _box: Texture2D
var _pics: Dictionary = {}
var _crab: Texture2D
var _out: float = -1.0                      # 从后门出来几秒，没出来是 -1
var _clock: float = 0.0
var _song: float = 0.0
var _full: float = 0.0
var _hit: int = 9                           # 上一块撞的是哪块石墩
var _tap: float = 0.0
var _tune: Array[AudioStreamPlayer2D] = []  # [清楚的, 闷着的]
var _level: float = 0.0
var _dull: float = 1.0

func build(f: Node2D) -> void:
	tide = f
	law = f.law
	main = f.main
	area = f.area
	q = f.all.lure
	_box = load(KIT + "盒.png")
	_pics = {"罐": load("res://planets/art/newlook/jar_line/罐_0.png"), "板": load(KIT + "板.png")}
	_crab = load("res://planets/art/newlook/flood/螃蟹.png")
	var done: bool = main.flag(str(q.got))
	for d: Dictionary in q.things: things.append({"id": str(d.id), "spec": d, "x": float(d.rest), "v": 0.0, "st": 2 if done or main.flag(str(q.stuck_flag)) else 0, "t": 0.0, "ashore": 1.0})
	if done: st = GOT
	elif main.flag(str(q.stuck_flag)):      # 看过浪把它带走，没拿就退出的
		st = STUCK
		x = float(q.stuck)
		ashore = 0.0 if _calm() else 1.0

## 大喝水的没了，再也不来浪
func _calm() -> bool:
	return main.flag(str(tide.all.gone))

func _go(to: int) -> void:
	st = to
	t = 0.0

# ================================================================ 水面
## 渠里原来那条水边，往东接着 flood.gd 的路算
func _line(px: float) -> float:
	if px <= 1840.0: return tide.level(px)
	var a: Array = q.line
	for i: int in a.size() - 1:
		if px <= float(a[i + 1][0]): return lerpf(float(a[i][1]), float(a[i + 1][1]), (px - float(a[i][0])) / (float(a[i + 1][0]) - float(a[i][0])))
	return float(a[-1][1])

## 大喝水的没了，渠尾的水涨回来几像素
func _swell(px: float) -> float:
	if not _calm(): return 0.0
	var up: float = 0.0
	for u: Node2D in area.unders: if u.get("swell") != null: up = maxf(up, u.swell)
	return up * (1.0 - smoothstep(1730.0, 1780.0, px))

## 东西的底在哪。deep = 离渠边多远（往跟前几像素），on = 上了路几成
func _base(px: float, deep: float, on: float) -> float:
	var water: float = _line(px) + deep - _swell(px)
	if on <= 0.0: return water
	return lerpf(water, minf(_line(px) + 5.0, tide.road(px) + 1.0), on)

## 泡在水里几行。搁在路上是 0
func _wet(px: float, on: float) -> float:
	return 3.0 if on < 0.5 else clampf(tide.road(px) + 1.0 - (_line(px) + 2.0), 0.0, 3.0)

## 一起一伏：两道不一样快的浪叠着，看不出从头来
func _bob(px: float, wet: float) -> float:
	return (1.3 * sin(_clock * 2.3 + px * 0.031) + 0.8 * sin(_clock * 3.7 + px * 0.017)) * minf(wet / 3.0, 1.0)

func _tilt(px: float, wet: float) -> int:
	return roundi(1.2 * sin(_clock * 2.3 + px * 0.031 - 1.3)) if wet > 1.0 else 0

func _unseen(px: float) -> bool:
	return absf(px - (area.origin.x + main.VIEW.x / 2.0 - tide.home.x)) > main.VIEW.x / 2.0 + 40.0

# ================================================================ 每一步
func _physics_process(dt: float) -> void:
	_clock = fmod(_clock + dt, 1000.0)
	_full = maxf(_full - dt, 0.0)
	var f: Vector2 = main.player.feet() - tide.home
	if st == NONE and main.flag(str(q["if"])): _start(f, dt)
	for d: Dictionary in things: _thing(d, f, dt)
	if st != NONE and st != GOT: _step(f, dt)
	_sing(f, dt)

func _start(f: Vector2, dt: float) -> void:
	var under: bool = f.y > -1010.0 and f.y < -930.0 and f.x > 1640.0 and f.x < 2600.0
	if under: _out = maxf(_out, 0.0) + dt
	for d: Dictionary in things:
		if d.st == 0 and _out >= float(d.spec.after) and under:
			d.st = 1
			d.x = minf(f.x + float(q.ahead), float(q.spring))
			d.v = -float(q.speed)
			d.ashore = 0.0
	if under and f.x >= float(q.from):
		x = float(q.spring)
		v = 0.0
		turn = 5.0
		spin = 3.4
		_say("box_pop")
		_go(POP)
	elif f.y < -1100.0 and f.y > -1200.0 and f.x > float(q.wait) and f.x < 2300.0:      # 没走窖水路，从上头来的：它已经在回水里了
		if not _unseen(float(q.eddy)): return                                    # 就在眼前，等看不见再放
		x = float(q.eddy)
		_go(EDDY)

func _thing(d: Dictionary, f: Vector2, dt: float) -> void:
	if d.st != 1: return
	d.t += dt
	d.v = move_toward(d.v, -float(q.speed) * _uneven(d.x), 60.0 * dt)
	if d.x + d.v * dt > float(d.spec.rest): d.x += d.v * dt
	if _unseen(d.x) and (d.x < f.x or d.x < 1640.0) and _unseen(float(d.spec.rest)):      # 漂出镜头就直接搁到渠尾
		d.st = 2
		d.x = float(d.spec.rest)
		d.ashore = 1.0

## 水有快有慢，不是一条直线推过去
func _uneven(px: float) -> float:
	return 1.0 + 0.28 * sin(px * 0.043) + 0.14 * sin(px * 0.019 + _clock * 1.1)

func _step(f: Vector2, dt: float) -> void:
	t += dt
	var want: float = 0.0                       # 想漂多快
	var ease_: float = 70.0
	var calm: bool = _calm()
	match st:
		POP:
			want = -24.0
			if t > 0.9: _go(DRIFT)
		DRIFT:
			want = -float(q.speed) * _uneven(x)
			if calm: want = -float(q.speed) * _uneven(x) if x > float(q.stuck) else 0.0
			if calm and x <= float(q.stuck) + 4.0: _stick()
			elif not calm and x <= float(q.eddy) + 26.0: _go(EDDY)
		EDDY:                                       # 回水里一圈一圈转
			want = clampf((float(q.eddy) + 15.0 * sin(t * 1.15 + 1.4) - x) * 3.0, -60.0, 60.0)
			spin = move_toward(spin, 1.5, 1.2 * dt)
			if absf(f.y - tide.road(f.x)) < 90.0 and absf(f.x - x) < float(q.near): _go(DRIFT if calm else LURE)
		LURE:
			want = -float(q.speed) * _uneven(x)
			if calm: _go(DRIFT)
			elif x < 1675.0 and _front(): _swept()          # 还没漂到，浪先来了，一样带走
			elif x <= float(q.wait) + 10.0: _go(WAIT)
		WAIT:                                       # 贴着渠边一碰一碰
			want = clampf((float(q.wait) + 5.0 * sin(t * 2.1) - x) * 3.0, -40.0, 40.0)
			_tap -= dt
			if _tap <= 0.0 and sin(t * 2.1) < -0.9:
				_tap = 2.0
				_knock(0.9, 26.0)
			if calm: _go(DRIFT)
			elif _front(): _swept()
		WAVE:
			ease_ = 1500.0
			want = -float(tide.all.speed) * (1.0 if x > float(q.stuck) + 90.0 else 0.45)
			ashore = move_toward(ashore, 1.0, dt / 0.16)
			for k: int in tide.all.stones.size():
				var edge: float = float(tide.all.stones[k][1]) + 8.0
				if k < _hit and k < 3 and x <= edge:     # 撞上一块，颠起来，转半圈，从它跟前滑过去
					_hit = k
					v = 60.0 if k == 0 else -70.0
					_knock(4.0, 70.0)
			if _hit == 0:
				ease_ = 40.0
				want = clampf((float(q.stuck) - x) * 2.0, -30.0, 30.0)
				if t > 2.0 and absf(x - float(q.stuck)) < 2.0: _stick()
		STUCK:
			want = clampf((float(q.stuck) - x) * 2.0, -20.0, 20.0)
			ease_ = 200.0
			if absf(v) > 1.0 and _wet(x, ashore) <= 0.0: v = 0.0
	v = move_toward(v, want, ease_ * dt)
	x += v * dt
	if absf(hop) > 0.0 or vh != 0.0:
		vh -= 340.0 * dt
		hop = maxf(hop + vh * dt, 0.0)
		if hop <= 0.0: vh = 0.0
	turn = fposmod(turn + spin * dt, 8.0)
	if st != EDDY: _settle(dt)

## 转着转着慢下来，再慢慢回到正脸，不会停在侧棱上
func _settle(dt: float) -> void:
	spin *= exp(-dt * (0.9 if st != WAVE and st != STUCK else 1.6))
	if absf(spin) < 0.8 and st != WAVE:
		var to: float = 0.0 if st == STUCK else 0.75 * sin(_clock * 0.55)      # 漂着的时候多半露正脸，左右慢慢偏一点
		spin = 0.0
		turn = fposmod(turn + clampf(wrapf(to - turn, -4.0, 4.0), -1.6 * dt, 1.6 * dt), 8.0)

## 浪头刚到它这儿。过去了一大截、水都在退了，就带不动了，等下一道
func _front() -> bool:
	return tide._w > -1.0 and tide._past(x) > 6.0 and tide._past(x) < 160.0

func _knock(half: float, up: float) -> void:
	spin = half * 1.6                           # 照 _settle 的收法，一共正好转这么多面
	vh = up
	hop = maxf(hop, 0.01)
	_say("box_knock")

func _swept() -> void:
	_go(WAVE)
	_hit = 9
	spin = 2.0

func _stick() -> void:
	_go(STUCK)
	main.open_up(str(q.stuck_flag))

# ================================================================ 她拿走
func near_box() -> bool:
	if st != STUCK or tide._hold != "" or not tide._her.is_empty(): return false
	var f: Vector2 = main.player.feet() - tide.home
	return absf(f.x - x) < float(q.reach) and absf(f.y - tide.road(x)) < 40.0

func take() -> void:
	if not law.eco.find(str(q.item)).ok:
		_full = 2.0
		return
	_say("box_shut")
	_go(GOT)
	main.open_up(str(q.got))

func focus_rect() -> Rect2:
	return Rect2(tide.home + pose().at - FOOT, CELL)

func hints() -> PackedStringArray:
	return PackedStringArray([main.word("bag_full" if _full > 0.0 else "hint_box")]) if near_box() else PackedStringArray()

# ================================================================ 声音
func _say(n: String) -> void:
	var path: String = "res://planets/audio/sfx/%s.wav" % n
	var d: float = Vector2(x, _line(x)).distance_to(main.player.feet() - tide.home)
	if DisplayServer.get_name() == "headless" or not ResourceLoader.exists(path) or d > 700.0: return
	var a: AudioStreamPlayer2D = _speaker(path)
	a.volume_db = lerpf(-7.0, -30.0, clampf(d / 700.0, 0.0, 1.0))
	a.finished.connect(a.queue_free)
	a.play()

## 左右照屏幕上的位置分，大小自己算
func _speaker(path: String) -> AudioStreamPlayer2D:
	var a: AudioStreamPlayer2D = AudioStreamPlayer2D.new()
	a.stream = load(path)
	a.max_distance = 100000.0
	a.attenuation = 0.0001
	a.panning_strength = 1.3
	a.position = Vector2(x, _line(minf(x, 2400.0)))
	add_child(a)
	return a

## 离 d 远响几分贝：q.voice.near 以内最响，far 还剩一丝，再远慢慢没了
func loud(d: float) -> float:
	var a: Dictionary = q.voice
	var k: float = clampf((d - float(a.near)) / (float(a.far) - float(a.near)), 0.0, 1.0)
	return lerpf(float(a.db), float(a.faint), pow(k, 0.6)) - maxf(d - float(a.far), 0.0) * 0.04

## 闷几成：远了闷，隔着石头闷，进了屋、卡在水草里都闷
func dull(f: Vector2) -> float:
	var d: float = absf(f.x - x)
	var k: float = 0.85 * smoothstep(200.0, 900.0, d)
	if absf(f.y - _line(x)) > 90.0: k = maxf(k, 0.5)
	if st == STUCK: k = maxf(k, 0.45)
	if area.town != null and area.town.houses.values().any(func(h: Dictionary) -> bool: return h.inside): k = 1.0
	return k

func _sing(f: Vector2, dt: float) -> void:
	var on: bool = st != NONE and st != GOT
	_level = move_toward(_level, 1.0 if on else 0.0, dt / (0.9 if on else SHUT))
	_dull = move_toward(_dull, dull(f), dt / 0.5)
	_song = fmod(_song + dt, LONG)
	if _level <= 0.0:
		for a: AudioStreamPlayer2D in _tune: a.queue_free()
		_tune.clear()
		return
	if DisplayServer.get_name() == "headless": return
	if _tune.is_empty():
		_song = 0.0
		_dull = dull(f)
		for n: String in ["box_tune", "box_far"]:
			var a: AudioStreamPlayer2D = _speaker("res://planets/audio/sfx/%s.wav" % n)
			var s: AudioStreamWAV = a.stream
			s.loop_mode = AudioStreamWAV.LOOP_FORWARD
			s.loop_end = int(s.get_length() * s.mix_rate)
			a.volume_db = -80.0
			a.play()
			_tune.append(a)
	_song = _tune[0].get_playback_position()
	var quiet: float = 1.0 - 0.7 * (main.air.press if main.air else 0.0)       # 飞碟到头顶，别的声音都压下去
	var db: float = loud(f.distance_to(Vector2(x, _line(x)))) + linear_to_db(maxf(_level * quiet, 0.0001))
	var share: Array[float] = [cos(_dull * PI / 2.0), sin(_dull * PI / 2.0)]
	for i: int in 2:
		_tune[i].position = Vector2(x, _line(x))
		_tune[i].volume_db = maxf(db + linear_to_db(maxf(share[i], 0.0001)), -80.0)

## 滚筒转到第几格。小调停的时候它也停
func drum() -> int:
	var s: float = _song
	if s > float(STOP[1]): s -= float(STOP[1]) - float(STOP[0])
	elif s > float(STOP[0]): s = float(STOP[0])
	return int(s / 0.2) % 4

# ================================================================ 画
func _process(_dt: float) -> void:
	queue_redraw()

## 音乐盒这会儿的样子：{at 盒底正中, view 第几面, drum 第几格, tilt 歪几格, wet 泡着几行}
func pose() -> Dictionary:
	var wet: float = _wet(x, ashore)
	var deep: float = {POP: 12.0, DRIFT: 12.0, WAIT: 6.0, LURE: lerpf(12.0, 6.0, clampf((1650.0 - x) / 80.0, 0.0, 1.0)), WAVE: 6.0}.get(st, 12.0)
	if st == EDDY: deep = 12.0 + 4.0 * cos(t * 1.15 + 1.4) * minf(t, 1.0)
	if st == STUCK: deep = 12.0
	if st == POP:                                # 先冒泡，再顶出来，冒过头一点又沉回去
		var k: float = clampf((t - 0.28) / 0.62, 0.0, 1.0)
		wet = lerpf(17.0, 3.0, 1.0 - pow(1.0 - k, 3.0)) - 2.5 * sin(k * PI) * k
	return {"at": Vector2(x, _base(x, deep, ashore) + (_bob(x, wet) if st != POP else 0.0) - hop + (wet - 3.0 if st == POP else 0.0)).round(), "view": posmod(roundi(turn), 8), "drum": drum(), "tilt": _tilt(x, wet) if st != POP else 0, "wet": roundi(clampf(wet - hop, 0.0, 17.0))}

func _draw() -> void:
	for d: Dictionary in things:
		if d.st == 0 or _unseen(d.x): continue
		var pic: Texture2D = _pics[d.id]
		var size: Vector2 = pic.get_size()
		var px: float = d.x
		if d.st == 2: px += _pushed(d.x)
		var wet: float = _wet(px, d.ashore)
		var at: Vector2 = Vector2(px, _base(px, 15.0, d.ashore) + _bob(px, wet)).round()
		var tilt: int = _tilt(px, wet)
		_floating(pic, Rect2(Vector2.ZERO, size), at, Vector2(floorf(size.x / 2.0), size.y), roundi(wet * (1.6 if d.id == "罐" else 0.7)), tilt)
		if d.id == "板": _rider(d, at, tilt)
	if st == NONE or st == GOT or _unseen(x): return
	var p: Dictionary = pose()
	if st == POP: _bubbles()
	_floating(_box, Rect2(Vector2(p.view * CELL.x, p.drum * CELL.y), CELL), p.at, FOOT, p.wet, p.tilt)

## 搁在渠尾的，浪来了推出去又荡回来。和 flood.gd 的 _float_all 一样
func _pushed(px: float) -> float:
	var by: float = tide._past(px) / float(tide.all.speed)
	return -40.0 * (1.0 - exp(-by / 0.35)) * exp(-maxf(by - 0.8, 0.0) / 1.6) if tide._w > -1.0 and by > 0.0 else 0.0

## 一只小螃蟹趴在木板上，隔一会儿从这头跑到那头；木板搁下了，它在第一块石墩上
func _rider(d: Dictionary, at: Vector2, tilt: int) -> void:
	var s: float = fmod(_clock, 5.2)
	var k: float = smoothstep(2.0, 2.5, s) - smoothstep(4.6, 5.1, s)
	var c: Vector2 = Vector2(at.x + lerpf(-6.0, 5.0, k), at.y - 7.0 + roundf(tilt * lerpf(-0.6, 0.6, k)) * -1.0)
	var runs: bool = k > 0.02 and k < 0.98
	if d.st == 2: c = Vector2(676.0, tide.road(676.0) - 22.5).round()
	draw_texture_rect_region(_crab, Rect2(roundf(c.x) - 5.0, roundf(c.y) - 5.0, 11, 7), Rect2(11 * (int(_clock * 12.0) % 2) if runs else 0, 0, 11, 7))

## 漂着的一样东西：水上的照原样，水底下的发绿、看不真；歪的时候一头高一头低；水面两边各一道亮纹，底下一点倒影
func _floating(pic: Texture2D, cut: Rect2, at: Vector2, foot: Vector2, wet: int, tilt: int) -> void:
	var tall: float = cut.size.y - wet
	var from: Vector2 = at - foot
	var w: float = ceilf(cut.size.x / 3.0)
	for i: int in 3:
		var x0: float = i * w
		var wide: float = minf(w, cut.size.x - x0)
		var off: Vector2 = Vector2(0, (i - 1) * tilt)
		if tall > 0.0: draw_texture_rect_region(pic, Rect2(from + Vector2(x0, 0) + off, Vector2(wide, tall)), Rect2(cut.position + Vector2(x0, 0), Vector2(wide, tall)))
		if wet > 0:
			var low: float = minf(wet, 3.0)
			draw_texture_rect_region(pic, Rect2(from + Vector2(x0, tall) + off, Vector2(wide, low)), Rect2(cut.position + Vector2(x0, tall), Vector2(wide, low)), Color(WET.r * 2.2, WET.g * 1.7, WET.b * 1.8, 0.55))
	if wet <= 0: return
	var line: float = at.y - wet
	for y: int in mini(int(tall), 6):                                       # 倒影，一行行错开
		var sway: float = roundf(1.4 * sin(_clock * 3.1 + y * 1.3 + at.x * 0.2))
		draw_texture_rect_region(pic, Rect2(from.x + sway, line + minf(wet, 3.0) + y, cut.size.x, 1), Rect2(cut.position + Vector2(0, tall - 1.0 - y), Vector2(cut.size.x, 1)), Color(0.35, 0.55, 0.45, 0.42 - 0.06 * y))
	var half: float = cut.size.x / 2.0
	var a: float = roundf(2.0 * sin(_clock * 2.6 + at.x * 0.05))
	draw_rect(Rect2(at.x - half - 3.0 + a, line + 1.0, 6, 1), Color(GLINT, 0.7))
	draw_rect(Rect2(at.x + half - 4.0 + a, line + 2.0, 8, 1), Color(GLINT, 0.5))

func _bubbles() -> void:
	var y: float = _line(x) + 9.0
	for i: int in 9:
		var s: float = t * 1.5 - i * 0.07
		if s < 0.0 or s > 0.75: continue
		var r: float = 1.0 + float(i % 3 == 0)
		draw_rect(Rect2(roundf(x + float(i * 37 % 19) - 9.0), roundf(y + 3.0 - s * 9.0), r, r), Color(GLINT, 0.95 - s))
	if t > 0.28 and t < 0.95:                                                 # 顶出来，水往两边让
		var o: float = (t - 0.28) * 30.0
		for side: float in [-1.0, 1.0]: draw_rect(Rect2(roundf(x + side * (8.0 + o)) - 3.0, y, 6, 1), Color(GLINT, 0.95 - t))
