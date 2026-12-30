extends Node2D
## 滑子：骑在粗绳上来回滑的帝国机器，底下吊一只大眼睛，后脑勺是整块铁皮。law.gd 建，挂在区域底下。有三只：葡萄桥上头那根绳子（vine），鼓楼到客栈的斜绳（wire），老吊桥上头那根（top）。
## 规矩、绳子在哪 → data/slider.json；零件怎么拼 → art/newlook/slider/滑子.json（云/tools/sand_town/大秤/滑子.py 出的，别手改）。葡萄桥那只用沟坐标，和 lianggou.gd 一样；斜绳那只用镇坐标。
##
## 只看前头：灯照着的那一段（它前面 16 到 150 像素），亮的地方就是会被看见的地方，一格不多一格不少。背后全瞎，转脸的时候没有灯。
## 看见：在灯里动 0.35 秒，站着 0.8 秒；变好了照多久都没事。路两头外面照不到。
## 抓到：它停住，脖子伸长，灯缩成一小块罩住她 → 画面暗进深褐里 → 放回她刚走过的那一处（stops），已经是变好的样子，一按键就还原。同一处连着三次，第三次灯灭 2 秒，放她过去。
## 位置只看 _t（这一趟走了几秒），她走远了它照样走，不用存。
##
## 从后往前：桥 → 照亮的板和绳（_glow）→（人）→ 空中那一束（_beam）→ 前景那根绳 → 压弯的绳（_bend）→ 眼、头、架子（_rig）。
## 斜绳那只没有底板，她走的就是它骑的那根绳。绳子自己往下坠（_sag，像素），它和她压上去再坠一截，走了晃两三下停住；人、轮子、晾的布全问 _sag()。
## 绳子那张图是 stream.wides 里的一件：图拿过来，一列一列挪着画（_cord），挂在原来那个节点底下，光和颜色照旧。照亮归 slider_wire.gdshader（_bend），垫在她身后。
## 葡萄桥那根绳两头各有一个疙瘩：滑到跟前撞停，咔一声，掉头。老吊桥上头也横着一根（top），它的家在西沟口的石洞里，在画外。两只都是快露面了绳子先抖两下、画边上透一点光。她在西头打了结（top_knot），它就再也上不了桥；没打，一路滑到东头。疙瘩和那根绳归 slider_knot.gd 画。
## 葡萄桥的绳子画死在前景里，那层镜头横着走时挪得比地面快，所以滑子的高低每一帧照那层现在在哪算。

const BOOK := "res://planets/data/slider.json"
const KIT := "res://planets/art/newlook/slider/"
const VIEW := Vector2(480, 270)
const WIDE := 336.0                    # 空中那一片多宽
const ROPE := Vector2(320, 48)         # 压弯的绳那一片多大
const SLANT := Vector2(340, 300)       # 斜绳那一片：两边各照得到 150
const AXLE := 13.0                     # 斜着的架子：两个轮子压绳的地方离正中各几像素
const TILT := 0.64                     # 架子的图是照这个坡画的
const INK := Color(0.106, 0.043, 0.035)      # 换地方时画面往这个色里暗，和飞碟、钻洞一个色
const KNOT := preload("res://planets/scripts/slider_knot.gd")
const WARN := 1.6                      # 露面以前几秒开始抖绳子
const REACH := 40.0                    # 和 hang.gd 一样：离绳子这么近，她还跟着往下挪，起跳落地才不闪
enum { RIDE, LOCK, DARK, BACK }
signal hit(side: int)                  # 撞上疙瘩那一下：0 西头，1 东头

var law: Node
var main: Node
var area: Node2D
var gou: Node                          # lianggou.gd：前景、桥
var slant: bool = false                # 斜绳那只
var high: bool = false                 # 老吊桥上头那只
var tied: bool = false                 # 老吊桥西头打了结
var base: Vector2 = Vector2.ZERO       # 坐标的 0,0 在世界哪里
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
var _recoil := 0                      # 老吊桥被拽了一把，沿去程倒退（-1）或顺着归程加速（1）
var _pluck := -1.0                    # 震动从她的活套往外跑
var _st: float = 0.0
var _v: float = 0.0
var _swing: float = 0.0                # 头荡了几度，正的往左
var _swing_v: float = 0.0
var _roll: float = 0.0                 # 轮子滚了几像素
var _clock: float = 0.0
var _power: float = 1.0
var _dark: float = 0.0                 # 灯还灭几秒
var _peek: float = 0.0                 # 叶子动了，停下来多看几秒
var _bored: float = 0.0                # 看过了，这么久不再为叶子停
var leaves: Node2D                     # 葡萄桥上能躲的叶帘，见 leaf_hide.gd
var _stop: int = -1                    # 她刚走过哪一处
var _was: float = INF                  # 上一帧她在哪，不在桥上是 INF
var _same: Array[int] = [-9, 0]
var _black: Color = Color.BLACK
var _lit: bool = false                 # 她身上正亮着
var _bridge: RefCounted
var _rope: Dictionary                  # 前景里画着绳子的那一张
var _line: Dictionary = {}             # 斜绳那张大图（stream.wides 里那一件）
var _line_pic: Texture2D
var _shawl: Node2D                     # 被照亮的布
var _cord: Node2D                      # 弯着画的绳子
var _drop: PackedInt32Array = PackedInt32Array()          # 每一列往下挪几像素
var _cloths: Array[Dictionary] = []    # 晾的布：{w 那一件, e 下摆被带开几像素, v, tick}
var _dip: float = 0.0                  # 她压着几成，带弹簧
var _dip_v: float = 0.0
var _dip_x: float = 0.0
var _bob: float = 0.0                  # 它刹住、起步，整根绳子颤一下
var _bob_v: float = 0.0
var _tilt: float = 0.0                 # 架子比图上陡多少
var _up: float = 0.0                   # 她在正底下，头抬高几像素让开
var _tops: PackedFloat32Array = PackedFloat32Array()
var _pics: Dictionary = {}
var _glow: Node2D
var _beam: ColorRect
var _specks: Node2D
var _copy: BackBufferCopy
var _bend: ColorRect
var _rig: Node2D
var _knots: Node2D                     # 疙瘩，见 slider_knot.gd
var _to: float = 0.0                   # 这会儿往东最远滑到哪
var _warn: float = 9.0                 # 开始抖绳子几秒了
var _warned: bool = true               # 这一回抖过了
var _side: int = 0                     # 从画面哪一头来：0 左，1 右
var _halo: Node2D                      # 画边上那点光
var _lap_hit: float = -1.0             # 上一帧离撞上疙瘩过了几秒，-1 = 这一头没有疙瘩或者还没到

## which：vine、wire 或 top。没有那座桥、那根绳子的图，就不建
func build(l: Node, which: String) -> bool:
	law = l
	main = l.main
	area = main.area
	gou = area.gou
	slant = which == "wire"
	high = which == "top"
	name = "Slider_" + which
	var book: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(BOOK))
	rule = book[which]
	how = book.look
	kit = JSON.parse_string(FileAccess.get_file_as_string(KIT + "滑子.json"))
	retry = (JSON.parse_string(FileAccess.get_file_as_string("res://planets/data/drone.json")) as Dictionary).drone.retry
	for n: String in ["架子", "头", "头_眯", "头_盯上", "眼"]: _pics[n] = load(KIT + n + ".png")
	if not (_set_wire() if slant else _set_top() if high else _set_vine()): return false
	_to = float(rule.to)
	tied = _tied()
	if tied: _to = float(rule.knot.turn)
	if not slant:
		_halo = _canvas(area.chen_z + 3, _draw_halo, CanvasItemMaterial.new())
		_knots = KNOT.new()
		area.add_child(_knots)
		_knots.build(self)
	position = base
	process_physics_priority = 12                                    # 等她、等桥走完这一帧
	process_priority = 92                                            # 等镜头和前景都走完这一帧
	var q: Array = where(_t)
	at.x = float(q[0])
	face = float(q[1])
	visible = false
	return true

## 葡萄桥那根粗绳：在哪张前景图里，每一列上沿在第几行
func _find_rope(rope: Dictionary) -> bool:
	for i: Dictionary in gou._front: if str(i.q.n) == str(rope.pic): _rope = i
	if _rope.is_empty(): return false
	var runs: Array = rope.line
	_tops.resize(int(_rope.size.x))
	var k: int = 0
	for x: int in _tops.size():
		while k + 1 < runs.size() and x >= int(runs[k + 1][0]): k += 1
		_tops[x] = float(runs[k][1])
	return true

## 桥收着的时候也滑，所以不问桥，路的高低写在 rule.deck
func _set_top() -> bool:
	if gou == null: return false
	base = gou.at
	_beam = _sheet(area.chen_z + 3, "slider_beam", Vector2(WIDE, 160))
	_specks = _canvas(area.chen_z + 3, _draw_specks, CanvasItemMaterial.new())
	# 这根绳在她身后。退回洞时灯架不能从她脸上轧过去。
	_rig = _canvas(area.chen_z - 1, _draw_rig, CanvasItemMaterial.new())
	return true

func _set_vine() -> bool:
	if gou == null or not _find_rope(rule.rope): return false
	for t: RefCounted in gou.hang.things: if str(t.d.get("name", "")) == str(rule.bridge): _bridge = t
	if _bridge == null: return false
	base = gou.at
	var front: int = int(area.stream.z_of["最前"])
	_glow = _canvas(area.chen_z - 1, _draw_glow, _shader("slider_glow"))
	_beam = _sheet(area.chen_z + 3, "slider_beam", Vector2(WIDE, 160))
	_specks = _canvas(area.chen_z + 3, _draw_specks, CanvasItemMaterial.new())
	_copy_at(front)
	_bend = _sheet(front, "slider_rope", ROPE)
	_rig = _canvas(front, _draw_rig, CanvasItemMaterial.new())      # 自己带一份材质，air.gd 就不来染它
	return true

func _set_wire() -> bool:
	base = area.book.home_at
	var there: bool = false
	for w: Dictionary in area.stream.wides:
		if str(w.spec.get("layer", "")) != str(rule.layer): continue
		if w.spec.has("hang"): _cloths.append({"w": w, "e": 0.0, "v": 0.0, "tick": -1})
		elif not there:
			there = true
			_line = w
			_shawl = _canvas(int(w.z), _draw_shawl, _shader("slider_glow"))
			_copy_at(int(w.z))
			_bend = _sheet(int(w.z), "slider_wire", SLANT)
	if not there: return false
	_rig = _canvas(area.chen_z + 3, _draw_rig, CanvasItemMaterial.new())
	return true

func _copy_at(z: int) -> void:
	_copy = BackBufferCopy.new()
	_copy.copy_mode = BackBufferCopy.COPY_MODE_VIEWPORT
	_copy.z_index = z
	add_child(_copy)

func _canvas(z: int, fn: Callable, m: Material) -> Node2D:
	var n: Node2D = Node2D.new()
	n.z_index = z
	n.material = m
	n.draw.connect(fn)
	add_child(n)
	return n

func _shader(n: String) -> ShaderMaterial:
	var m: ShaderMaterial = ShaderMaterial.new()
	m.shader = load("res://planets/scripts/%s.gdshader" % n)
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
## 往右（east）那一程几秒。葡萄桥照速度算；斜绳下坡快、上坡慢，直接写几秒
func _leg(east: bool) -> float:
	if rule.has("sec"): return float(rule.sec[0 if east else 1])
	return (_to - float(rule.from)) / float(rule.speed) + float(rule.brake)

func _hold(east: bool) -> float:
	return float(rule.holds[1 if east else 0]) if rule.has("holds") else float(rule.hold)

func _lap() -> float:
	return _leg(true) + _leg(false) + _hold(true) + _hold(false)

## 这一头有没有疙瘩：0 西头，1 东头
func _knotted(side: int) -> bool:
	return tied and side == 1 if high else rule.has("knots")

## 疙瘩在哪，没有是 INF。架子半截 28 宽，撞上的时候正好贴着
func knot_x(side: int) -> float:
	if not _knotted(side): return INF
	return _to + 34.0 if side == 1 else float(rule.from) - 34.0

## 活套、绳头、打完的结共用同一个挂点，滑子滚过时跟着一起下沉。
func knot_at(x: float) -> Vector2:
	var y := roundf(rope_top(x) + shiver(x)) if high else rope_top(x)
	return Vector2(roundf(x), y + 2.0 + press(x))

## 第 t 秒离撞上疙瘩过了几秒，-1 = 还在路上，或者这一头没有疙瘩
func _since(t: float) -> float:
	t = fposmod(t, _lap())
	var east: bool = t < _leg(true) + _hold(true)
	if not east: t -= _leg(true) + _hold(true)
	var s: float = t - _leg(east) + float(rule.brake) / 2.0
	return s if s >= 0.0 and _knotted(1 if east else 0) else -1.0

## 这一趟第 t 秒：[x, 朝向 1～-1]。先往右。两头 brake 秒刹住、起步；停稳了头还在荡，荡得差不多才转脸
func where(t: float) -> Array:
	var from: float = rule.from
	var to: float = _to
	var e: float = rule.brake
	var hold: float = _hold(true)
	t = fposmod(t, _lap())
	var east: bool = t < _leg(true) + hold
	if not east: t -= _leg(true) + hold
	var leg: float = _leg(east)
	var fast: float = (to - from) / (leg - e)
	var u: float = minf(t, leg)
	var gone: float = fast * (u * u / (2.0 * e) if u < e else u - e / 2.0 if u < leg - e else leg - e - (leg - u) * (leg - u) / (2.0 * e))
	if _knotted(1 if east else 0) and u >= e:                         # 有疙瘩：不刹车，撞停，往回弹一下
		var s: float = t - leg + e / 2.0
		gone = fast * (u - e / 2.0) if s < 0.0 else to - from - 5.0 * sin(PI * minf(s / 0.35, 1.0))
	var turned: float = smoothstep(float(how.turn[0]), float(how.turn[1]), t - leg) * 2.0
	return [from + gone if east else to - gone, 1.0 - turned if east else turned - 1.0]

## 灯照着桥面的哪一段：[左, 右]。没有灯就是空的
func span() -> Array[float]:
	var out: Array[float] = []
	if _power < 0.9 or _home() >= 0.0 and state == RIDE: return out
	if state in [LOCK, DARK]:
		var x: float = roundf(main.player.position.x - base.x)
		return [x - float(how.lock), x + float(how.lock)]
	if absf(face) < 0.9: return out
	var a: float = float(rule.see[0])
	var b: float = float(rule.see[1])
	var l: float = maxf(at.x + a if face > 0.0 else at.x - b, _edge(0))
	var r: float = minf(at.x + b if face > 0.0 else at.x - a, _edge(1))
	if r - l > 4.0: out.append_array([l, r])
	return out

## 老吊桥那只停在洞里：还有几秒出来。不在洞里是 -1。这时候没有灯
func _home() -> float:
	if not high: return -1.0
	var left: float = _lap() - fposmod(_t, _lap())
	return left if left <= _hold(false) else -1.0

## 第 t 秒，它或者它的灯在不在画面里
func _shows(t: float, left: float) -> bool:
	if high and _lap() - fposmod(t, _lap()) <= _hold(false): return false      # 停在洞里
	var q: Array = where(t)
	var x: float = q[0]
	var far: float = float(rule.see[1]) * signf(float(q[1])) if absf(float(q[1])) >= 0.9 else 0.0
	return maxf(x + 28.0, x + far) > left and minf(x - 28.0, x + far) < left + VIEW.x

## 快露面了：提前 WARN 秒，它要来的那一头绳子抖两下、画边上透一点光。一回只来一遍
func _herald(dt: float, left: float) -> void:
	_warn += dt
	if slant or state != RIDE or _shows(_t, left):
		_warned = true
		return
	for i: int in 16:
		if not _shows(_t + WARN * (i + 1) / 16.0, left): continue
		if not _warned:
			_warned = true
			_warn = 0.0
			_side = 0 if at.x < left + VIEW.x / 2.0 else 1
		return
	_warned = false

## 绳子在 x 处抖几像素，两下，离它来的那一头越远越小
func shiver(x: float) -> float:
	if _pluck >= 0.0:
		var delay := _pluck - absf(x - float(rule.knot.turn) - 34.0) / 920.0
		if delay > 0.0 and delay < 0.38:
			return 6.0 * sin(TAU * delay / 0.19) * exp(-6.0 * delay)
	if _warn >= 1.1: return 0.0
	var s: float = fmod(_warn, 0.55)
	var from: float = area.origin.x - base.x + VIEW.x * _side
	return 3.0 * exp(-6.0 * s - absf(x - from) / 260.0) * absf(sin(TAU * 4.5 * s))

## 画边上透进来的光亮几成
func _leak() -> float:
	return sin(PI * clampf((_warn - 0.3) / 1.2, 0.0, 1.0)) * _power if _warn < 1.5 else 0.0

## 撞上疙瘩，绳子颤几像素
func jolt() -> float:
	return 2.6 * exp(-5.0 * _lap_hit) * cos(TAU * 4.5 * _lap_hit) if _lap_hit >= 0.0 else 0.0

## 她能被照到的路，两头到哪
func _edge(side: int) -> float:
	# 西岸绳桩在岩檐下面。灯只扫悬空的一边，从西沟口迈到桩前不会被丢下崖。
	if high: return float(rule.deck[1][0]) + 1.0 if side == 0 else float(rule.deck[-1][0])
	return float(rule.to if side == 1 else rule.from)

## 她走的那条路在 x 处多高：桥面，或者斜绳自己
func _road(x: float) -> float:
	if high:
		var d: Array = rule.deck
		for i: int in d.size() - 1: if x <= float(d[i + 1][0]): return lerpf(float(d[i][1]), float(d[i + 1][1]), clampf((x - float(d[i][0])) / (float(d[i + 1][0]) - float(d[i][0])), 0.0, 1.0))
		return float(d[-1][1])
	if not slant: return float(_bridge.line(x))
	return float(rule.top[1]) + _slope() * (clampf(x, float(rule.from), float(rule.to)) - float(rule.top[0]))

func _slope() -> float:
	return (float(rule.bottom[1]) - float(rule.top[1])) / (float(rule.bottom[0]) - float(rule.top[0]))

## 站在 p（和它同一套坐标）会不会被照到：在桥面上，或者从桥面上跳起来
func lit(p: Vector2) -> bool:
	var s: Array[float] = span()
	if s.is_empty() or p.x < s[0] or p.x > s[1]: return false
	var deck: float = _road(p.x)
	return p.y < deck + 6.0 and p.y > deck - 60.0

## 在桥面上，或者从桥面上跳起来
func lit_deck(p: Vector2) -> bool:
	if p.x < _edge(0) or p.x > _edge(1): return false
	var deck: float = _road(p.x)
	return p.y < deck + 6.0 and p.y > deck - 60.0

# ================================================================ 老吊桥西头打结（opens.gd 来问）
func _tied() -> bool:
	return high and (main.flag(str(rule.knot.flag)) or main.flag(str(rule.knot.open)))      # 桥早就放下来的老存档，当成打过了

## 这会儿能不能打：它在洞里，离出来还有 sec 秒。它在桥上的时候打，就把它关在桥这边了
func can_tie(need := -1.0) -> bool:
	return high and not tied and state == RIDE and _home() >= (float(rule.knot.sec) if need < 0.0 else need)      # need = 绳子已经搭着，只差几秒

## 她先甩个活套，第一把拽得滑子收灯退回洞里，第二把再勒死。松手也让它退完。
## 只改同一条轨迹上的走速，桥中间掉头也不瞬移。退进洞再恢复平时那五秒。
func tug_home() -> void:
	if not high or tied or state != RIDE or _recoil != 0: return
	_pluck = 0.0
	_t = fposmod(_t, _lap())
	if _home() >= 0.0:
		_t = _lap() - _hold(false)
		return
	_recoil = -1 if _t < _leg(true) else 1
	_warn = WARN
	seen = 0.0

func _roll_back(dt: float) -> void:
	_dark = 0.15
	_pace = move_toward(_pace, 3.6 * _recoil, dt * 10.0)
	_t += dt * _pace
	var rest := _lap() - _hold(false)
	if _t > 0.0 and _t < rest: return
	_t = rest
	_pace = 1.0
	_recoil = 0

## 葱爷抬手指对岸：让它正好从中间往东滑。看得见它的时候不挪。返回它在世界哪里
func come(x: float = 1700.0) -> Vector2:
	if high and not tied and state == RIDE and not visible and _recoil == 0:
		_t = (x - float(rule.from)) / float(rule.speed) + float(rule.brake) / 2.0
		at.x = x
		face = 1.0
		_v = float(rule.speed)
	return spot()

func spot() -> Vector2:
	return base + Vector2(at.x, rope_top(at.x) + 34.0)

## 打上了、解开了：它照旧在原来那儿，往后的路变了
func _retie() -> void:
	var left: float = _lap() - fposmod(_t, _lap())
	var early: bool = left > _leg(false) + _hold(false)      # 正往东走
	tied = _tied()
	_to = float(rule.knot.turn if tied else rule.to)
	if not early: _t = _lap() - left

# ================================================================ 绳子在哪
## 绳子上沿在 x 处哪一行（没压弯的时候）
func rope_top(x: float) -> float:
	if high:
		var a: Array = rule.rope.a
		var b: Array = rule.rope.b
		var u: float = (x - float(a[0])) / (float(b[0]) - float(a[0]))
		return lerpf(float(a[1]), float(b[1]), u) + 4.0 * float(rule.rope.sag) * u * (1.0 - u)
	var o: Vector2 = _rope.node.position
	return o.y + _top(roundf(x) - o.x)

## 滑子把 x 处的绳子压低几像素，和 slider_rope.gdshader 一样
func press(x: float) -> int:
	return int(floorf((5.4 + jolt()) * exp(-pow(maxf(absf(x - roundf(at.x)) - 15.0, 0.0) / 62.0, 1.1)) + 0.5))

## 绳子露着几成：进了屋前景全淡掉
func rope_there() -> float:
	if high: return float(gou._cover)
	return _rope.node.modulate.a if _rope.node.visible else 0.0

# ================================================================ 每帧
func _physics_process(dt: float) -> void:
	if high and tied != _tied(): _retie()
	_clock += dt
	_st += dt
	_dark = maxf(_dark - dt, 0.0)
	# 拴住以后还会往外冲、撞上疙瘩，但灯已经熄了，不能隔着结把桥上的人抓走。
	_power = move_toward(_power, 0.0 if _dark > 0.0 or tied else 1.0, dt / 0.12)
	_peek = maxf(_peek - dt, 0.0)
	_bored = maxf(_bored - dt, 0.0)
	if state == RIDE and is_instance_valid(leaves) and leaves.stirred > 0.0 and _bored <= 0.0 and lit(main.player.feet() - base):
		_peek = 1.3
		_bored = 3.5
		law.sfx("tools_clink")
	if _pluck >= 0.0: _pluck = _pluck + dt if _pluck < 2.2 else -1.0
	if _recoil != 0:
		_roll_back(dt)
	else:
		_pace = move_toward(_pace, 1.0 if state == BACK or state == RIDE and _peek <= 0.0 else 0.0, dt / float(rule.brake))
		_t += dt * _pace
	var s: float = _since(_t)
	if s >= 0.0 and _lap_hit < 0.0 and s < 0.2 and _knots != null:
		var side: int = 1 if face > 0.0 else 0
		_knots.knock(side)
		hit.emit(side)
	_lap_hit = s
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
	if slant: _sink(dt, push)
	else:
		var under: bool = state == RIDE and not main.player.look.disguised() and lit_deck(main.player.feet() - base)
		_up = move_toward(_up, 12.0 * (1.0 - smoothstep(26.0, 44.0, absf(main.player.position.x - base.x - at.x))) if under else 0.0, 70.0 * dt)
	match state:
		RIDE: _watch(dt)
		LOCK, DARK, BACK: _carry()

## 她刚走过哪一处：从两头上桥算那一头，桥上走过哪一丛算哪一丛
func _track() -> void:
	var p: Vector2 = main.player.position - base
	var stops: Array = rule.stops
	var deck: float = _road(p.x)
	if state != RIDE: return
	if p.x < float(stops[0]) - 30.0 or p.x > float(stops[-1]) + 30.0 or p.y > deck + 8.0 or p.y < deck - 70.0:
		_was = INF
		return
	if is_inf(_was): _stop = 0 if p.x < (_edge(0) + _edge(1)) / 2.0 else stops.size() - 1
	else: for i: int in stops.size(): if (_was - float(stops[i])) * (p.x - float(stops[i])) <= 0.0: _stop = i
	_was = p.x

## 斜绳：她压上去、下来，绳子跟着沉、弹。她踩在上头跟着沉；player 和 touch 已经摆好了，这里只往下添
func _sink(dt: float, push: float) -> void:
	var p: CharacterBody2D = main.player
	var f: Vector2 = p.feet() - base
	var up: float = _road(f.x) - f.y
	var over: bool = not p.carried and f.x > float(rule.from) and f.x < float(rule.to)
	var on: bool = over and p.state == "ground" and absf(up) <= 4.0
	if on: _dip_x = f.x
	_dip_v += (((1.0 if on else 0.0) - _dip) * 90.0 - _dip_v * 3.4) * dt
	_dip += _dip_v * dt
	_bob_v += (minf(absf(push), 500.0) * 0.16 - _bob * 48.0 - _bob_v * 2.6) * dt
	_bob += _bob_v * dt
	for c: Dictionary in _cloths:                                    # 它擦过去，布往后飘，晚半拍才落回来
		var w: Dictionary = c.w
		var far: float = at.x - (float(w.at.x) - base.x + float(w.size.x) / 2.0)
		var to: float = -8.0 * clampf(_v / 130.0, -1.0, 1.0) * exp(-pow(far / 26.0, 2.0))
		c.v += ((to - float(c.e)) * 62.0 - float(c.v) * 5.0) * dt
		c.e += float(c.v) * dt
	if not over: return
	var k: float = 1.0 if on else 1.0 - absf(up) / REACH
	if k > 0.0: p.look.position.y += roundf(_sag(f.x) * k)

## 一份重量挂在 m 处（0～1），u 处往下坠几成
static func _load(u: float, m: float) -> float:
	return 4.0 * (u * (1.0 - m) if u < m else m * (1.0 - u))

## x 处绳子比拉直的时候低几像素。两头绑住的地方是 0
func _sag(x: float) -> float:
	var a: float = rule.tie[0]
	var wide: float = float(rule.tie[1]) - a
	var u: float = (x - a) / wide
	if u <= 0.0 or u >= 1.0: return 0.0
	var it: float = float(rule.sag[1]) * _load(u, clampf((at.x - a) / wide, 0.0, 1.0))
	var her: float = float(rule.sag[2]) * _dip * _load(u, clampf((_dip_x - a) / wide, 0.0, 1.0))
	return maxf(float(rule.sag[0]) * 4.0 * u * (1.0 - u) + it + her + _bob * sin(PI * u), 0.0)

## 画出来的绳子在 x 处哪一行
func _cord_y(x: float) -> float:
	return floorf(_road(x) + float(rule.over) + 0.5) + roundf(_sag(x))

func _watch(dt: float) -> void:
	var p: CharacterBody2D = main.player
	var fair: bool = not main.busy and not p.frozen and not p.carried and law.carrying == null and law.truce <= 0.0
	if not fair or p.look.disguised() or is_instance_valid(leaves) and leaves.covers() or not lit(p.feet() - base):
		seen = maxf(seen - dt / float(rule.forget), 0.0)
		return
	if is_instance_valid(leaves) and leaves.fresh(): return
	var moving: bool = p.look.hide_state() != p.look.FREE or p.state != "ground" or absf(p.velocity.x) > 8.0
	seen += dt / float(rule.seen_move if moving else rule.seen) * (0.5 if is_instance_valid(leaves) and leaves.inside() else 1.0)      # 叶子挡着一半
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

## 盯住 0.65 秒 → 暗下去 0.35 → 放好 → 亮起来 0.35，这时候她已经能动了
func _carry() -> void:
	var p: CharacterBody2D = main.player
	match state:
		LOCK:
			if _st >= 0.65:
				_black = main.fade.color
				main.fade.color = INK
				_go(DARK)
		DARK:
			main.fade.modulate.a = smoothstep(0.0, 1.0, _st / 0.35)
			if _st < 0.38: return
			var to: Vector2 = base + Vector2(float(rule.stops[maxi(_stop, 0)]), 0.0)
			var y: float = base.y + _road(to.x - base.x)
			if _stop <= 0 and rule.has("west_put"):                  # 西头平台上照得到，放到石阶底下去
				to.x = base.x + float(rule.west_put[0])
				y = base.y + float(rule.west_put[1])
			to.y = area.floor_y(to.x, y, 20.0)
			p.frozen = false
			p.place(to + Vector2(0, -0.5))
			p.look.hide_now()
			p.position = to + Vector2(0, -0.5)
			p.safe_pos = p.position
			p.locked = true
			_was = to.x - base.x
			main.busy = false
			main.snap_cam()
			_dark = float(retry.dark)
			if _same[1] >= int(retry.mercy):
				_dark = float(retry.mercy_dark)
				_same[1] = 0
			law.truce = maxf(law.truce, _dark)
			_go(BACK)
		BACK:
			main.fade.modulate.a = 1.0 - smoothstep(0.0, 1.0, _st / 0.35)
			if _st < 0.35: return
			main.fade.modulate.a = 0.0
			main.fade.color = _black
			_go(RIDE)

# ================================================================ 画
func _process(_dt: float) -> void:
	var cam: Vector2 = area.origin - base
	if slant:
		_string(cam)
		var l: float = _road(at.x - AXLE) + _sag(at.x - AXLE)          # 两个轮子各压各的
		var r: float = _road(at.x + AXLE) + _sag(at.x + AXLE)
		at.y = roundf((l + r) / 2.0 + float(rule.over))
		_tilt = (r - l) / (2.0 * AXLE) - TILT if at.x > float(rule.from) + AXLE and at.x < float(rule.to) - AXLE else _slope() - TILT
	_herald(_dt, cam.x)
	visible = Rect2(cam, VIEW).grow_individual(470.0, 230.0, 470.0, 230.0).has_point(Vector2(at.x, at.y if slant else rope_top(at.x) if high else 720.0)) and (slant or gou.root.visible)
	if not visible:
		_shine(0.0)
		return
	var s: Array[float] = span()
	var on: bool = not s.is_empty()
	if _halo != null:
		_halo.visible = _leak() > 0.0 and rope_there() > 0.0
		if _halo.visible: _halo.queue_redraw()
	if slant: _show_wire(s)
	elif high: on = _show_top(s)
	else: on = _show_vine(s)
	_shine(_power if on and lit(main.player.feet() - base) and not (is_instance_valid(leaves) and leaves.covers()) else 0.0)
	_rig.queue_redraw()

func _show_top(s: Array[float]) -> bool:
	at.y = roundf(rope_top(roundf(at.x)) + shiver(roundf(at.x))) + press(at.x)      # 轮子就在画出来的绳子那一行（slider_knot.gd 的 _row），不另取整
	_rig.modulate.a = rope_there()
	var on: bool = not s.is_empty() and rope_there() > 0.0
	_beam.visible = on
	_specks.visible = on
	if on:
		_cast(s)
		_specks.queue_redraw()
	return on

## 桥还收着：灯底下是空的，光往下越来越淡，淡到没有
func _open_air(x: float) -> bool:
	return high and x > float(rule.deck[1][0]) and not main.flag(str(rule.knot.open))

## 灯落到哪一行
func _under(x: float) -> float:
	return _eye().y + 158.0 if _open_air(x) else roundf(_road(x)) if high else float(_bridge.stand(x))

func _show_vine(s: Array[float]) -> bool:
	# 绳子那张前景现在在哪，轮子就压在哪
	var o: Vector2 = _rope.node.position
	at.y = o.y + _top(roundf(at.x) - o.x) + press(at.x)      # 绳子压低几格，轮子就低几格
	var there: float = _rope.node.modulate.a if _rope.node.visible else 0.0          # 进了屋前景全淡掉，它跟着淡
	_rig.modulate.a = there
	_bend.visible = there >= 1.0
	_copy.visible = _bend.visible
	if _bend.visible: _press(o)
	var on: bool = not s.is_empty() and there > 0.0
	_beam.visible = on
	_glow.visible = on
	_specks.visible = on
	if on:
		_cast(s)
		_glow.queue_redraw()
		_specks.queue_redraw()
	return on

func _show_wire(s: Array[float]) -> void:
	var from: Vector2 = Vector2(roundf(at.x) - SLANT.x / 2.0, roundf(at.y) - SLANT.y / 2.0)
	_bend.position = from
	_bend.visible = not s.is_empty()
	_copy.visible = _bend.visible
	_shawl.visible = _bend.visible
	if s.is_empty(): return
	var m: ShaderMaterial = _bend.material
	var line: PackedFloat32Array = PackedFloat32Array()
	line.resize(int(SLANT.x))
	for i: int in line.size(): line[i] = _cord_y(from.x + i) - from.y
	m.set_shader_parameter("line", line)
	m.set_shader_parameter("left", from.x)
	m.set_shader_parameter("power", _power)
	m.set_shader_parameter("span", Vector2(s[0], s[1]) - Vector2(from.x, from.x))
	_shawl.queue_redraw()

## 这块布夹在绳子的哪一段，跟着往下几像素
func _cloth_down(w: Dictionary) -> float:
	var b: Dictionary = w.spec.hang.bits[0]
	return roundf(_sag(float(w.at.x) - base.x + float(b.at[0]) + float(b.cell[2]) / 2.0))

## 弯着的绳子，和夹在上头的布。图没读进来就算了；换了时段、走远又回来，节点是新的，重新接一次
func _string(cam: Vector2) -> void:
	var n: Node2D = _line.node if is_instance_valid(_line.node) else null
	if n == null: return
	var o: Vector2 = Vector2(_line.at) - base
	if not is_instance_valid(_cord) or _cord.get_parent() != n:
		_line_pic = n.texture
		n.texture = null
		_cord = Node2D.new()
		_cord.use_parent_material = true
		_cord.draw.connect(_draw_cord)
		n.add_child(_cord)
		_drop = PackedInt32Array()
	if not Rect2(cam, VIEW).grow(60.0).intersects(Rect2(o, _line.size)): return
	var now: PackedInt32Array = PackedInt32Array()
	now.resize(int(_line.size.x))
	for i: int in now.size(): now[i] = roundi(_sag(o.x + i))
	if now != _drop:
		_drop = now
		_cord.queue_redraw()
	for c: Dictionary in _cloths:
		var w: Dictionary = c.w
		if not is_instance_valid(w.node): continue
		var cloth: Node2D = w.node
		cloth.position.y = float(w.at.y) + _cloth_down(w)
		if cloth._tick == int(c.tick) or cloth._tick < 0: continue          # 一拍一格，和风一起走
		c.tick = cloth._tick
		if absf(float(c.e)) < 0.5: continue
		var b: Dictionary = cloth.spec.bits[0]
		var rows: PackedInt32Array = cloth._shift(b, cloth._tick * cloth.BEAT, area.stream._still())
		for j: int in rows.size(): rows[j] += roundi(float(c.e) * pow(clampf((j - float(b.hold)) / maxf(float(b.long), 1.0), 0.0, 1.0), 1.3))
		cloth._off[0] = rows
		cloth.queue_redraw()

## 照到的布，按它这会儿的样子再画一遍，亮一点
func _draw_shawl() -> void:
	var s: Array[float] = span()
	if s.is_empty(): return
	var tone: Vector3 = main.air._tints.get("lit", Vector3.ONE) if is_instance_valid(main.air) and main.air.on else Vector3.ONE
	(_shawl.material as ShaderMaterial).set_shader_parameter("tint", tone)
	for q: Dictionary in _cloths:
		var w: Dictionary = q.w
		if not is_instance_valid(w.node) or w.node.texture == null or w.node._off.is_empty(): continue
		var b: Dictionary = w.spec.hang.bits[0]
		var c: Array = b.cell
		var o: Vector2 = Vector2(w.at) - base + Vector2(float(b.at[0]), float(b.at[1]) + _cloth_down(w))
		var mid: float = o.x + float(c[2]) / 2.0
		var k: float = 0.55 * smoothstep(-4.0, 10.0, minf(mid - s[0], s[1] - mid))
		if k <= 0.0: continue
		var rows: PackedInt32Array = w.node._off[0]
		for j: int in rows.size(): _shawl.draw_texture_rect_region(w.node.texture, Rect2(o + Vector2(rows[j], j), Vector2(float(c[2]), 1)), Rect2(float(c[0]), float(c[1]) + j, float(c[2]), 1), Color(0.5 + 0.5 * k, 0.0, 1.0 if state in [LOCK, DARK] else 0.0, _power))

func _draw_cord() -> void:
	var i: int = 0
	var tall: float = _line.size.y
	while i < _drop.size():
		var j: int = i + 1
		while j < _drop.size() and _drop[j] == _drop[i]: j += 1
		_cord.draw_texture_rect_region(_line_pic, Rect2(i, _drop[i], j - i, tall), Rect2(i, 0, j - i, tall))
		i = j

func _top(x: float) -> float:
	return _tops[clampi(int(x), 0, _tops.size() - 1)]

func _press(o: Vector2) -> void:
	var mid: float = roundf(at.x)
	var deep: float = 5.4 + jolt()
	if _warn < 1.1:                                                  # 它还在画外：借这一片去抖画边上那段
		mid = roundf(area.origin.x - base.x + VIEW.x * _side)
		deep = shiver(mid)
	_bend.position = Vector2(mid - ROPE.x / 2.0, o.y + _top(mid - o.x) - 19.0)
	(_bend.material as ShaderMaterial).set_shader_parameter("deep", deep)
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

func _dusk() -> float:
	if not slant: return float(gou.night)
	return float(main.air.dusk()) if is_instance_valid(main.air) and main.air.on else float(main.part == "evening")

func _night() -> Color:
	var c: Array = how.night
	return Color.WHITE.lerp(Color(c[0], c[1], c[2]), _dusk())

func _head() -> Vector2:
	return Vector2(roundf(at.x), at.y - roundf(_up)) + area.v(kit["脖根"]["斜" if slant else "平"])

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
	if seen > 0.15 or i >= 0 or _peek > 0.0:
		var d: Vector2 = (main.player.position - base + Vector2(0, -20) - _eye()).normalized()
		look = Vector2(clampf(d.x, -0.85, 0.85), clampf(d.y, -0.25, 0.95))
	var bright: float = 0.35 + 0.65 * _power
	_part("眼", kit["眼"], _near(kit["眼"]["列_看x"], look.x), _near(kit["眼"]["行_看y"], look.y) + (4 if i >= 0 else 0), _eye(), Color(bright, bright, bright))
	if i >= 0: _part("头_盯上", kit["头"], i, 0 if face >= 0.0 else 1, _head(), ink)
	else: _part("头_眯" if absf(face) < 0.95 else "头", kit["头"], _near(kit["头"]["列_摆"], _swing), _near(kit["头"]["行_朝"], face), _head(), ink)
	var q: Dictionary = kit["架子"]
	var turn: int = posmod(floori(_roll / float(q["每格走"])), int(q["几格"]))
	if not slant: return _part("架子", q, turn, 0, Vector2(roundf(at.x), at.y), ink)
	# 绳子比图上陡、比图上平：一列一列上下错开，两个轮子才都压得住
	var size: Vector2 = area.v(q["格"])
	var heart: Vector2 = area.v(q["心"])
	var c0: int = 0
	while c0 < int(size.x):
		var down: float = roundf(_tilt * (c0 - heart.x))
		var c1: int = c0 + 1
		while c1 < int(size.x) and roundf(_tilt * (c1 - heart.x)) == down: c1 += 1
		_rig.draw_texture_rect_region(_pics["架子"], Rect2(roundf(at.x) - heart.x + c0, at.y - heart.y + down, c1 - c0, size.y), Rect2(turn * size.x + c0, size.y, c1 - c0, size.y), ink)
		c0 = c1

## 空中那一束
func _cast(s: Array[float]) -> void:
	var eye: Vector2 = _eye()
	var from: Vector2 = Vector2(floorf(minf(s[0], eye.x)) - 4.0, eye.y)
	_beam.position = from
	var deck: PackedFloat32Array = PackedFloat32Array()
	deck.resize(84)
	for i: int in 84: deck[i] = _under(from.x + i * 4.0 + 2.0) - from.y
	var m: ShaderMaterial = _beam.material
	m.set_shader_parameter("lens", eye - from)
	m.set_shader_parameter("span", Vector2(s[0], s[1]) - Vector2(from.x, from.x))
	m.set_shader_parameter("deck", deck)
	m.set_shader_parameter("strong", (0.26 if high else 0.13) * _power * (1.3 if state == LOCK else 1.0))
	m.set_shader_parameter("tail", clampf((s[1] - float(rule.deck[1][0])) / 150.0, 0.6, 1.0) if _open_air(s[1]) else 0.6)

static func _h(n: float) -> float:
	var v: float = sin(n * 12.9898 + 4.1) * 43758.5453
	return v - floorf(v)

## 画边上透进来的光：贴着画边，在灯那么高，几圈由浓到淡。不落到桥面上，桥面亮的地方才会被看见
func _draw_halo() -> void:
	var x: float = floorf(area.origin.x - base.x + VIEW.x * _side)
	var y: float = roundf(rope_top(x)) + 40.0
	var k: float = floorf(_leak() * 4.0 + 0.5) / 4.0
	for r: float in [54.0, 38.0, 24.0, 12.0]:
		var h: float = -r
		while h < r:
			var w: float = floorf(sqrt(maxf(r * r - h * h, 0.0)) * 1.25 / 2.0) * 2.0
			_halo.draw_rect(Rect2(x - (w if _side == 1 else 0.0), y + h, w, 2.0), Color(1.0, 0.886, 0.588, 0.1 * k))
			h += 2.0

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
		_specks.draw_rect(Rect2(floorf(x), floorf(eye.y + (_under(x) - eye.y) * h), 1, 1), Color(1.0, 0.965, 0.808, 0.7 * _power))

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
	(_glow.material as ShaderMaterial).set_shader_parameter("dusk", _dusk())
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
