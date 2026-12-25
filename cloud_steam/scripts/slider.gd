extends Node2D
## 滑子：骑在粗绳上来回滑的帝国机器，底下吊一只大眼睛，后脑勺是整块铁皮。葡萄桥上头那根绳子。law.gd 建，挂在区域底下。
## 规矩、绳子在哪 → data/slider.json；零件怎么拼 → art/newlook/slider/滑子.json（云/tools/sand_town/大秤/滑子.py 出的，别手改）。坐标全是沟坐标，和 lianggou.gd 一样。
##
## 只看前头：灯照在桥面上的那一段（它前面 16 到 150 像素），亮的地方就是会被看见的地方，一格不多一格不少。背后全瞎，转脸的时候没有灯。
## 看见：在灯里动 0.35 秒，站着 0.8 秒；变好了照多久都没事。桥两头外面的台子照不到。
## 抓到：它停住，脖子伸长，灯缩成一小块罩住她 → 蒙一层土色 → 放回她刚走过的那一处（stops），已经是变好的样子，一按键就还原。同一处连着三次，第三次灯灭 2 秒，放她过去。
## 位置只看 _t（这一趟走了几秒），她走远了它照样走，不用存。
##
## 从后往前：桥 → 照亮的板和绳（_glow）→（人）→ 空中那一束（_beam）→ 前景那根绳 → 压弯的绳（_bend）→ 眼、头、架子（_rig）。
## 绳子画死在前景里，那层镜头横着走时挪得比地面快，所以滑子的高低每一帧照那层现在在哪算。

const BOOK := "res://data/slider.json"
const KIT := "res://art/newlook/slider/"
const VIEW := Vector2(480, 270)
const WIDE := 336.0                    # 空中那一片多宽
const ROPE := Vector2(320, 48)         # 压弯的绳那一片多大
enum { RIDE, LOCK, DARK, BACK }

var law: Node
var main: Node
var area: Node2D
var gou: Node                          # lianggou.gd：前景、桥、天黑几成
var rule: Dictionary
var how: Dictionary
var retry: Dictionary                  # 和飞碟同一份：灯灭几秒、第几次放过
var kit: Dictionary
var state: int = RIDE
var seen: float = 0.0                  # 看见了几成，1 = 抓
var at: Vector2 = Vector2.ZERO         # 轮子压着绳的那一点
var face: float = 1.0                  # 1 朝右，0 正对，-1 朝左
var caught_n: int = 0

var _t: float = 0.0                    # 这一趟走了几秒
var _pace: float = 1.0                 # 1 = 照常，0 = 停住
var _st: float = 0.0
var _v: float = 0.0
var _swing: float = 0.0                # 头荡了几度，正的往左
var _swing_v: float = 0.0
var _roll: float = 0.0                 # 轮子滚了几像素
var _clock: float = 0.0
var _power: float = 1.0
var _dark: float = 0.0                 # 灯还灭几秒
var _stop: int = -1                    # 她刚走过哪一处
var _was: float = INF                  # 上一帧她在哪，不在桥上是 INF
var _same: Array[int] = [-9, 0]
var _black: Color = Color.BLACK
var _lit: bool = false                 # 她身上正亮着
var _bridge: RefCounted
var _rope: Dictionary                  # 前景里画着绳子的那一张
var _tops: PackedFloat32Array = PackedFloat32Array()
var _pics: Dictionary = {}
var _glow: Node2D
var _beam: ColorRect
var _specks: Node2D
var _copy: BackBufferCopy
var _bend: ColorRect
var _rig: Node2D

## 没有凉沟、桥、那根绳子的图，就不建
func build(l: Node) -> bool:
	law = l
	main = l.main
	area = main.area
	gou = area.gou
	name = "Slider"
	var book: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(BOOK))
	rule = book.vine
	how = book.look
	kit = JSON.parse_string(FileAccess.get_file_as_string(KIT + "滑子.json"))
	retry = (JSON.parse_string(FileAccess.get_file_as_string("res://data/drone.json")) as Dictionary).drone.retry
	if gou == null: return false
	for t: RefCounted in gou.hang.things: if str(t.d.get("name", "")) == str(rule.bridge): _bridge = t
	for i: Dictionary in gou._front: if str(i.q.n) == str(rule.rope.pic): _rope = i
	if _bridge == null or _rope.is_empty(): return false
	position = gou.at
	var runs: Array = rule.rope.line
	_tops.resize(int(_rope.size.x))
	var k: int = 0
	for x: int in _tops.size():
		while k + 1 < runs.size() and x >= int(runs[k + 1][0]): k += 1
		_tops[x] = float(runs[k][1])
	for n: String in ["架子", "头", "头_眯", "头_盯上", "眼"]: _pics[n] = load(KIT + n + ".png")
	var front: int = int(area.stream.z_of["最前"])
	_glow = _canvas(area.chen_z - 1, _draw_glow, _shader("slider_glow"))
	_beam = _sheet(area.chen_z + 3, "slider_beam", Vector2(WIDE, 160))
	_specks = _canvas(area.chen_z + 3, _draw_specks, CanvasItemMaterial.new())
	_copy = BackBufferCopy.new()
	_copy.copy_mode = BackBufferCopy.COPY_MODE_VIEWPORT
	_copy.z_index = front
	add_child(_copy)
	_bend = _sheet(front, "slider_rope", ROPE)
	_rig = _canvas(front, _draw_rig, CanvasItemMaterial.new())      # 自己带一份材质，air.gd 就不来染它
	process_physics_priority = 12                                    # 等她、等桥走完这一帧
	process_priority = 92                                            # 等镜头和前景都走完这一帧
	var q: Array = where(_t)
	at.x = float(q[0])
	face = float(q[1])
	visible = false
	return true

func _canvas(z: int, fn: Callable, m: Material) -> Node2D:
	var n: Node2D = Node2D.new()
	n.z_index = z
	n.material = m
	n.draw.connect(fn)
	add_child(n)
	return n

func _shader(n: String) -> ShaderMaterial:
	var m: ShaderMaterial = ShaderMaterial.new()
	m.shader = load("res://scripts/%s.gdshader" % n)
	return m

func _sheet(z: int, n: String, size: Vector2) -> ColorRect:
	var r: ColorRect = ColorRect.new()
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	r.z_index = z
	r.material = _shader(n)
	r.size = size
	add_child(r)
	return r

## 区域放掉的时候正抓着她：放开手
func _exit_tree() -> void:
	if not is_instance_valid(main): return
	_shine(0.0)
	if state in [LOCK, DARK]: _free_her()

# ================================================================ 滑到哪
## 这一趟第 t 秒：[x, 朝向 1～-1]。先往右。两头 brake 秒刹住、起步；停稳了头还在荡，荡得差不多才转脸
func where(t: float) -> Array:
	var from: float = rule.from
	var to: float = rule.to
	var e: float = rule.brake
	var leg: float = (to - from) / float(rule.speed) + e
	var hold: float = rule.hold
	t = fposmod(t, 2.0 * (leg + hold))
	var east: bool = t < leg + hold
	if not east: t -= leg + hold
	var u: float = minf(t, leg)
	var gone: float = float(rule.speed) * (u * u / (2.0 * e) if u < e else u - e / 2.0 if u < leg - e else leg - e - (leg - u) * (leg - u) / (2.0 * e))
	var turned: float = smoothstep(float(how.turn[0]), float(how.turn[1]), t - leg) * 2.0
	return [from + gone if east else to - gone, 1.0 - turned if east else turned - 1.0]

## 灯照着桥面的哪一段：[左, 右]。没有灯就是空的
func span() -> Array[float]:
	var out: Array[float] = []
	if _power < 0.9: return out
	if state in [LOCK, DARK]:
		var x: float = roundf(main.player.position.x - gou.at.x)
		return [x - float(how.lock), x + float(how.lock)]
	if absf(face) < 0.9: return out
	var a: float = float(rule.see[0])
	var b: float = float(rule.see[1])
	var l: float = maxf(at.x + a if face > 0.0 else at.x - b, float(rule.from))
	var r: float = minf(at.x + b if face > 0.0 else at.x - a, float(rule.to))
	if r - l > 4.0: out.append_array([l, r])
	return out

## 站在 p（沟坐标）会不会被照到：在桥面上，或者从桥面上跳起来
func lit(p: Vector2) -> bool:
	var s: Array[float] = span()
	if s.is_empty() or p.x < s[0] or p.x > s[1]: return false
	var deck: float = _bridge.line(p.x)
	return p.y < deck + 6.0 and p.y > deck - 60.0

# ================================================================ 每帧
func _physics_process(dt: float) -> void:
	_clock += dt
	_st += dt
	_dark = maxf(_dark - dt, 0.0)
	_power = move_toward(_power, 0.0 if _dark > 0.0 else 1.0, dt / 0.12)
	_pace = move_toward(_pace, 1.0 if state in [RIDE, BACK] else 0.0, dt / float(rule.brake))
	_t += dt * _pace
	var q: Array = where(_t)
	var v: float = (float(q[0]) - at.x) / maxf(dt, 0.001)
	var push: float = (v - _v) / maxf(dt, 0.001)
	_v = v
	_roll += float(q[0]) - at.x
	at.x = float(q[0])
	face = float(q[1])
	_swing_v += (43.6 * (float(how.start_sway) * v / 130.0 - _swing) + 0.55 * push - 2.24 * _swing_v) * dt
	_swing = clampf(_swing + _swing_v * dt, -14.0, 14.0)
	_track()
	match state:
		RIDE: _watch(dt)
		LOCK, DARK, BACK: _carry()

## 她刚走过哪一处：从两头上桥算那一头，桥上走过哪一丛算哪一丛
func _track() -> void:
	var p: Vector2 = main.player.position - gou.at
	var stops: Array = rule.stops
	var deck: float = _bridge.line(p.x)
	if state != RIDE: return
	if p.x < float(stops[0]) - 30.0 or p.x > float(stops[-1]) + 30.0 or p.y > deck + 8.0 or p.y < deck - 70.0:
		_was = INF
		return
	if is_inf(_was): _stop = 0 if p.x < (float(rule.from) + float(rule.to)) / 2.0 else stops.size() - 1
	else: for i: int in stops.size(): if (_was - float(stops[i])) * (p.x - float(stops[i])) <= 0.0: _stop = i
	_was = p.x

func _watch(dt: float) -> void:
	var p: CharacterBody2D = main.player
	var fair: bool = not main.busy and not p.frozen and not p.carried and law.carrying == null and law.truce <= 0.0
	if not fair or p.look.disguised() or not lit(p.feet() - gou.at):
		seen = maxf(seen - dt / float(rule.forget), 0.0)
		return
	var moving: bool = p.look.hide_state() != p.look.FREE or p.state != "ground" or absf(p.velocity.x) > 8.0
	seen += dt / float(rule.seen_move if moving else rule.seen)
	if seen >= 1.0: _take()

func _go(s: int) -> void:
	state = s
	_st = 0.0

func _take() -> void:
	var p: CharacterBody2D = main.player
	seen = 0.0
	caught_n += 1
	main.busy = true
	p.look.cancel_hide()
	p.locked = false
	p.frozen = true
	_same = [_stop, _same[1] + 1 if _same[0] == _stop else 1]
	_go(LOCK)
	law.sfx("nav_alert")

func _free_her() -> void:
	main.player.frozen = false
	main.busy = false
	if state == DARK:
		main.fade.modulate.a = 0.0
		main.fade.color = _black

## 盯住 0.65 秒 → 蒙上土色 0.4 → 放好 → 土色退掉 0.45，这时候她已经能动了
func _carry() -> void:
	var p: CharacterBody2D = main.player
	match state:
		LOCK:
			if _st >= 0.65:
				_black = main.fade.color
				main.fade.color = main.DUST
				_go(DARK)
		DARK:
			main.fade.modulate.a = smoothstep(0.0, 1.0, _st / 0.4)
			if _st < 0.45: return
			var to: Vector2 = gou.at + Vector2(float(rule.stops[maxi(_stop, 0)]), 0.0)
			to.y = area.floor_y(to.x, gou.at.y + _bridge.line(to.x - gou.at.x), 20.0)
			p.frozen = false
			p.place(to + Vector2(0, -0.5))
			p.look.hide_now()
			p.position = to + Vector2(0, -0.5)
			p.safe_pos = p.position
			p.locked = true
			_was = to.x - gou.at.x
			main.busy = false
			main.snap_cam()
			_dark = float(retry.dark)
			if _same[1] >= int(retry.mercy):
				_dark = float(retry.mercy_dark)
				_same[1] = 0
			law.truce = maxf(law.truce, _dark)
			_go(BACK)
		BACK:
			main.fade.modulate.a = 1.0 - smoothstep(0.0, 1.0, _st / 0.45)
			if _st < 0.45: return
			main.fade.modulate.a = 0.0
			main.fade.color = _black
			_go(RIDE)

# ================================================================ 画
func _process(_dt: float) -> void:
	var cam: Vector2 = area.origin - gou.at
	var near: bool = Rect2(cam, VIEW).grow_individual(230, 130, 230, 160).has_point(Vector2(at.x, 720.0))
	visible = near and gou.root.visible
	if not visible:
		_shine(0.0)
		return
	# 绳子那张前景现在在哪，轮子就压在哪
	var o: Vector2 = _rope.node.position
	at.y = o.y + _top(roundf(at.x) - o.x) + 5.0
	var there: float = _rope.node.modulate.a if _rope.node.visible else 0.0          # 进了屋前景全淡掉，它跟着淡
	_rig.modulate.a = there
	_bend.visible = there >= 1.0
	_copy.visible = _bend.visible
	if _bend.visible: _press(o)
	var s: Array[float] = span()
	var on: bool = not s.is_empty() and there > 0.0
	_beam.visible = on
	_glow.visible = on
	_specks.visible = on
	if on:
		_cast(s)
		_glow.queue_redraw()
		_specks.queue_redraw()
	var p: Vector2 = main.player.feet() - gou.at
	_shine(_power if on and lit(p) else 0.0)
	_rig.queue_redraw()

func _top(x: float) -> float:
	return _tops[clampi(int(x), 0, _tops.size() - 1)]

func _press(o: Vector2) -> void:
	_bend.position = Vector2(roundf(at.x) - ROPE.x / 2.0, at.y - 24.0)
	var line: PackedFloat32Array = PackedFloat32Array()
	line.resize(int(ROPE.x))
	for i: int in line.size(): line[i] = o.y + _top(_bend.position.x + i - o.x) - _bend.position.y
	(_bend.material as ShaderMaterial).set_shader_parameter("line", line)

## 她站在灯里：身上亮一点。走出去收回来
func _shine(k: float) -> void:
	if k <= 0.0 and not _lit: return
	_lit = k > 0.0
	var c: Array = how.her
	main.player.look.modulate = Color.WHITE.lerp(Color(c[0], c[1], c[2]), k)

func _night() -> Color:
	var c: Array = how.night
	return Color.WHITE.lerp(Color(c[0], c[1], c[2]), gou.night)

func _head() -> Vector2:
	return Vector2(roundf(at.x), at.y) + area.v(kit["脖根"]["平"])

static func _near(list: Array, v: float) -> int:
	var best: int = 0
	for i: int in list.size(): if absf(float(list[i]) - v) < absf(float(list[best]) - v): best = i
	return best

## 盯上了：脖子伸到第几格，-1 = 没有
func _stare() -> int:
	return mini(int(_st * 10.0), 3) if state == LOCK or state == DARK else -1

func _eye() -> Vector2:
	var i: int = _stare()
	if i >= 0: return _head() + area.v(kit["盯上"]["眼心"][0 if face >= 0.0 else 1][i])
	return _head() + area.v(kit["眼心"][_near(kit["头"]["行_朝"], face)][_near(kit["头"]["列_摆"], _swing)])

func _part(pic: String, q: Dictionary, col: int, row: int, to: Vector2, ink: Color) -> void:
	var size: Vector2 = area.v(q["格"])
	_rig.draw_texture_rect_region(_pics[pic], Rect2(to - area.v(q["心"]), size), Rect2(Vector2(col, row) * size, size), ink)

func _draw_rig() -> void:
	var ink: Color = _night()
	var i: int = _stare()
	# 平时每半秒换个地方看；起了疑、盯上了就看她
	var g: Array = how.glance[int(_clock / 0.5) % how.glance.size()]
	var look: Vector2 = Vector2(float(g[0]) * signf(face), float(g[1])) if absf(face) > 0.5 else Vector2(0.0, 0.6)
	if seen > 0.15 or i >= 0:
		var d: Vector2 = (main.player.position - gou.at + Vector2(0, -20) - _eye()).normalized()
		look = Vector2(clampf(d.x, -0.85, 0.85), clampf(d.y, -0.25, 0.95))
	var bright: float = 0.35 + 0.65 * _power
	_part("眼", kit["眼"], _near(kit["眼"]["列_看x"], look.x), _near(kit["眼"]["行_看y"], look.y) + (4 if i >= 0 else 0), _eye(), Color(bright, bright, bright))
	if i >= 0: _part("头_盯上", kit["头"], i, 0 if face >= 0.0 else 1, _head(), ink)
	else: _part("头_眯" if absf(face) < 0.95 else "头", kit["头"], _near(kit["头"]["列_摆"], _swing), _near(kit["头"]["行_朝"], face), _head(), ink)
	_part("架子", kit["架子"], posmod(floori(_roll / float(kit["架子"]["每格走"])), int(kit["架子"]["几格"])), 0, Vector2(roundf(at.x), at.y), ink)

## 空中那一束
func _cast(s: Array[float]) -> void:
	var eye: Vector2 = _eye()
	var from: Vector2 = Vector2(floorf(minf(s[0], eye.x)) - 4.0, eye.y)
	_beam.position = from
	var deck: PackedFloat32Array = PackedFloat32Array()
	deck.resize(84)
	for i: int in 84: deck[i] = float(_bridge.stand(from.x + i * 4.0 + 2.0)) - from.y
	var m: ShaderMaterial = _beam.material
	m.set_shader_parameter("lens", eye - from)
	m.set_shader_parameter("span", Vector2(s[0], s[1]) - Vector2(from.x, from.x))
	m.set_shader_parameter("deck", deck)
	m.set_shader_parameter("strong", 0.13 * _power * (1.3 if state == LOCK else 1.0))

static func _h(n: float) -> float:
	var v: float = sin(n * 12.9898 + 4.1) * 43758.5453
	return v - floorf(v)

## 灰只在束里亮
func _draw_specks() -> void:
	var s: Array[float] = span()
	if s.is_empty(): return
	var eye: Vector2 = _eye()
	for i: int in 26:
		var v: float = 0.6 + 0.8 * _h(i + 60.0)
		var w: float = fposmod(_h(i) + _clock * 0.035 * v, 1.0)
		var h: float = 0.12 + 0.84 * _h(i + 30.0) + 0.03 * sin(_clock * 1.3 * v + i)
		if w < 0.1 or w > 0.9 or sin(_clock * 2.2 + i * 1.7) < -0.5: continue
		var x: float = eye.x + (lerpf(s[0], s[1], w) - eye.x) * h
		_specks.draw_rect(Rect2(floorf(x), floorf(eye.y + (float(_bridge.stand(x)) - eye.y) * h), 1, 1), Color(1.0, 0.965, 0.808, 0.7 * _power))

## 一块板亮几成：里头全亮，边上那块全亮或者半亮，外头 13 像素压暗半档
func _level(j: int, s: Array[float]) -> float:
	var d: Array = _bridge.d.planks[j]
	var mid: float = (float(d[0]) + float(d[1])) / 2.0
	var in_: float = minf(mid - s[0], s[1] - mid)
	return 1.0 if in_ > 11.0 else (1.0 if _h(j) > 0.45 else 0.5) if in_ > 0.0 else -1.0 if in_ > -13.0 else 0.0

func _draw_glow() -> void:
	var s: Array[float] = span()
	if s.is_empty(): return
	var tone: Vector3 = main.air._tints.get("lit", Vector3.ONE) if is_instance_valid(main.air) and main.air.on else Vector3.ONE
	(_glow.material as ShaderMaterial).set_shader_parameter("tint", tone)
	var b: Dictionary = _bridge.d
	var hot: float = 1.0 if state == LOCK else 0.0
	for j: int in b.planks.size():
		var l: float = _level(j, s)
		if l == 0.0: continue
		# 高低一样的几列并成一条画
		var x: int = int(b.planks[j][0])
		var end: int = mini(int(b.planks[j][1]), int(_bridge.x1))
		while x < end:
			var i: int = x - int(_bridge.x0)
			var y: int = _bridge._rows[i]
			var up: int = _rail(i)
			var n: int = 1
			while x + n < end and int(_bridge._rows[i + n]) == y and _rail(i + n) == up: n += 1
			if y >= 0 and l < 0.0: _strip(b.deck, i, 1, n, 8, x, y, Color(l * 0.5 + 0.5, 0.0, hot, _power))          # y < 0 是板缝
			elif y >= 0:
				_strip(b.deck, i, 1, n, 3, x, y, Color(1.0 if l == 1.0 else 0.75, 0.0, hot, _power))
				_strip(b.deck, i, 4, n, 2, x, y + 3, Color(l * 0.4 + 0.5, 0.0, hot, _power))
			if l > 0.0: _strip(b.rail, i, 0, n, int(b.rail[3]), x, up, Color(l * 0.4 + 0.5, 1.0, hot, _power))
			x += n

## 扶手绳第 i 列现在在哪一行
func _rail(i: int) -> int:
	return roundi(float(_bridge.d.rail_c[i]) + float(_bridge.at(_bridge.q, float(_bridge.x0) + i))) + int(_bridge.d.rail_top)

## 桥的图里从第 i 列起取 wide 列、从第 row 行起取 tall 行，画在 (x, y)
func _strip(c: Array, i: int, row: int, wide: int, tall: int, x: int, y: int, ink: Color) -> void:
	_glow.draw_texture_rect_region(gou.hang.tex, Rect2(x, y, wide, tall), Rect2(float(c[0]) + i, float(c[1]) + row, wide, tall), ink)
