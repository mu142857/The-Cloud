class_name HeroPose
extends HeroHide
## 主角融进场景，搞笑姿势版（2026-12-25）。作者：「我觉得不应该是固定的蜷缩起来，然后变成一个最近的物品，可以有不一样的姿势，
## 甚至夸张，高效一点的姿势，然后直接颜色变成周围的场景的感觉，类似于肢体搞笑」。
## 上一版（蜷成一团变成东西）还在 scripts/hero_hide.gd，这里只换掉「躲」的那一套：
##   吓一跳（瞪眼、缩一下）→ 一下甩到位、过头一点弹回来 → 僵住 → 身上从胸口往外变成背后的景（scripts/hero_camo.gdshader）
##   → 一动不动地装；眼珠偷瞄，过几秒憋不住：某只手脚慢慢滑下来，猛地拽回去，浑身一抖
## 笑点是「明明是个人，硬说自己是背景」，所以人形、帽子、大衣的轮廓都留着。
##
## 姿势都写在 POSES 里，坐标 = 相对脚底、朝右时（朝左整个镜过来）：
##   hem   大衣底边正中在哪；rot 身子转几个直角（0 站着 1 头朝右躺 2 倒立）
##   h / w 大衣几行高（29 = 原样）、几倍宽：只删行、加列，不缩放像素
##   hat   帽子离开头多远；head 头往哪挪
##   arms  [左手 [肘, 手], 右手 [肘, 手]]，相对大衣底边正中、转之前的坐标
##   legs  六条触手各走哪几个点（前三条远排），世界方向
##   slip  憋不住的时候哪一处先滑："L" / "R" 手，数字 = 第几条触手
## 帽子、脸、大衣、手套都是 hero_small.png 原来的像素；只有帽子摘下来时露出的光头是现画的。

const POSES := {
	"star": {"hem": Vector2(0, -24), "rot": 0, "h": 20, "w": 1.5, "hat": Vector2(0, 0), "head": Vector2(0, 4),
		"arms": [[Vector2(-24, -14), Vector2(-38, -30)], [Vector2(26, -14), Vector2(42, -30)]], "slip": "R",
		"legs": [[Vector2(0, -26), Vector2(-20, -30), Vector2(-44, -26), Vector2(-58, -34)], [Vector2(-2, -26), Vector2(-9, -14), Vector2(-14, -3), Vector2(-24, -2)],
			[Vector2(0, -26), Vector2(20, -30), Vector2(44, -26), Vector2(58, -34)], [Vector2(-2, -26), Vector2(-20, -20), Vector2(-38, -8), Vector2(-50, -9)],
			[Vector2(2, -26), Vector2(20, -20), Vector2(38, -8), Vector2(50, -9)], [Vector2(2, -26), Vector2(9, -14), Vector2(14, -3), Vector2(24, -2)]]},
	"tree": {"hem": Vector2(0, -30), "rot": 0, "h": 22, "w": 0.75, "hat": Vector2(0, 0), "head": Vector2(0, 0),
		"arms": [[Vector2(-22, -16), Vector2(-26, -40)], [Vector2(22, -18), Vector2(30, -36)]], "slip": "L",
		"legs": [[Vector2(0, -34), Vector2(-18, -36), Vector2(-34, -52), Vector2(-42, -72), Vector2(-52, -76)], [Vector2(0, -36), Vector2(-14, -58), Vector2(-20, -80), Vector2(-28, -94), Vector2(-22, -98)],
			[Vector2(0, -34), Vector2(20, -34), Vector2(38, -46), Vector2(44, -64), Vector2(54, -70)], [Vector2(-1, -32), Vector2(-5, -18), Vector2(-10, -4), Vector2(-22, -2)],
			[Vector2(0, -32), Vector2(2, -18), Vector2(-1, -5), Vector2(4, -2)], [Vector2(1, -32), Vector2(5, -18), Vector2(11, -4), Vector2(23, -2)]]},
	"lamp": {"hem": Vector2(0, -30), "rot": 0, "h": 22, "w": 0.6, "hat": Vector2(5, -13), "head": Vector2(0, 2),
		"arms": [[Vector2(-13, -10), Vector2(-7, -2)], [Vector2(20, -26), Vector2(19, -51)]], "slip": "R",
		"legs": [[Vector2(0, -34), Vector2(2.1, -27.8), Vector2(-1.3, -21.6), Vector2(-1.2, -15.4), Vector2(2.1, -9.2), Vector2(-1, -4), Vector2(-7, -2)],
			[Vector2(0, -34), Vector2(-1.7, -27.8), Vector2(-0.8, -21.6), Vector2(2.2, -15.4), Vector2(-0.6, -9.2), Vector2(1, -4), Vector2(7, -2)],
			[Vector2(0, -34), Vector2(-0.4, -27.8), Vector2(2.2, -21.6), Vector2(-1, -15.4), Vector2(-1.5, -9.2), Vector2(0, -4), Vector2(0, -2)],
			[Vector2(0, -34), Vector2(0.5, -27.8), Vector2(-2.2, -21.6), Vector2(0.9, -15.4), Vector2(1.6, -9.2), Vector2(-2, -4), Vector2(-10, -3), Vector2(-13, -6)],
			[Vector2(0, -34), Vector2(-2.1, -27.8), Vector2(1.3, -21.6), Vector2(1.3, -15.4), Vector2(-2.1, -9.2), Vector2(2, -4), Vector2(10, -3), Vector2(13, -6)],
			[Vector2(0, -34), Vector2(1.6, -27.8), Vector2(0.9, -21.6), Vector2(-2.2, -15.4), Vector2(0.5, -9.2), Vector2(0, -4), Vector2(3, -2)]]},
	"bench": {"hem": Vector2(-10, -25), "rot": 1, "h": 29, "w": 0.55, "hat": Vector2(0, 0), "head": Vector2(-1, 0),
		"arms": [[Vector2(12, -8), Vector2(23, -8)], [Vector2(14, -26), Vector2(23, -27)]], "slip": 2,
		"legs": [[Vector2(-6, -29), Vector2(-24, -30), Vector2(-46, -30), Vector2(-60, -30)],
			[Vector2(-6, -23), Vector2(-24, -23), Vector2(-46, -23), Vector2(-60, -24)],
			[Vector2(-6, -24), Vector2(-28, -26), Vector2(-44, -22), Vector2(-45, -12), Vector2(-45, -3)],
			[Vector2(-6, -26), Vector2(-26, -27), Vector2(-46, -27), Vector2(-62, -27)],
			[Vector2(-6, -24), Vector2(-30, -25), Vector2(-51, -23), Vector2(-54, -12), Vector2(-54, -3)],
			[Vector2(-6, -22), Vector2(-24, -22), Vector2(-40, -23), Vector2(-56, -22)]]},
	"pot": {"hem": Vector2(0, -43), "rot": 2, "h": 18, "w": 1.0, "hat": Vector2(0, 0), "head": Vector2(0, 0),
		"arms": [[Vector2(-22, -20), Vector2(-24, -39)], [Vector2(24, -20), Vector2(26, -39)]], "slip": 4,
		"legs": [[Vector2(0, -41), Vector2(-16, -50), Vector2(-36, -58), Vector2(-46, -50), Vector2(-40, -44)], [Vector2(0, -41), Vector2(-3, -62), Vector2(-6, -86), Vector2(2, -96), Vector2(8, -89)],
			[Vector2(0, -41), Vector2(16, -50), Vector2(36, -58), Vector2(46, -50), Vector2(40, -44)], [Vector2(-2, -41), Vector2(-12, -60), Vector2(-26, -80), Vector2(-37, -78), Vector2(-34, -69)],
			[Vector2(2, -41), Vector2(12, -60), Vector2(28, -78), Vector2(39, -74), Vector2(34, -66)], [Vector2(1, -41), Vector2(6, -56), Vector2(12, -70), Vector2(20, -72), Vector2(19, -64)]]},
	"sign": {"hem": Vector2(0, -28), "rot": 0, "h": 26, "w": 0.6, "hat": Vector2(0, 0), "head": Vector2(0, 0),
		"arms": [[Vector2(14, -10), Vector2(42, -9)], [Vector2(26, -20), Vector2(52, -20)]], "slip": "R",
		"legs": [[Vector2(0, -30), Vector2(2.1, -24.6), Vector2(-1.3, -19.2), Vector2(-1.2, -13.8), Vector2(2.1, -8.4), Vector2(-1, -4), Vector2(-7, -2)],
			[Vector2(0, -30), Vector2(-1.7, -24.6), Vector2(-0.8, -19.2), Vector2(2.2, -13.8), Vector2(-0.6, -8.4), Vector2(1, -4), Vector2(7, -2)],
			[Vector2(0, -30), Vector2(-0.4, -24.6), Vector2(2.2, -19.2), Vector2(-1, -13.8), Vector2(-1.5, -8.4), Vector2(0, -4), Vector2(0, -2)],
			[Vector2(0, -30), Vector2(0.5, -24.6), Vector2(-2.2, -19.2), Vector2(0.9, -13.8), Vector2(1.6, -8.4), Vector2(-2, -4), Vector2(-10, -3), Vector2(-13, -6)],
			[Vector2(0, -30), Vector2(-2.1, -24.6), Vector2(1.3, -19.2), Vector2(1.3, -13.8), Vector2(-2.1, -8.4), Vector2(2, -4), Vector2(10, -3), Vector2(13, -6)],
			[Vector2(0, -30), Vector2(1.6, -24.6), Vector2(0.9, -19.2), Vector2(-2.2, -13.8), Vector2(0.5, -8.4), Vector2(0, -4), Vector2(3, -2)]]},
	"teapot": {"hem": Vector2(0, -5), "rot": 0, "h": 20, "w": 1.6, "hat": Vector2(0, 0), "head": Vector2(0, 2),
		"arms": [[Vector2(-34, -18), Vector2(-17, -4)], [Vector2(26, -2), Vector2(38, -26)]], "slip": "R",
		"legs": [[Vector2(-2, -6), Vector2(-10, -4), Vector2(-18, -3), Vector2(-22, -5)], [Vector2(0, -6), Vector2(-2, -4), Vector2(3, -3), Vector2(6, -3)],
			[Vector2(2, -6), Vector2(10, -4), Vector2(18, -3), Vector2(22, -5)], [Vector2(-2, -6), Vector2(-7, -3), Vector2(-13, -2), Vector2(-17, -3)],
			[Vector2(0, -6), Vector2(2, -3), Vector2(-3, -2), Vector2(-7, -2)], [Vector2(2, -6), Vector2(7, -3), Vector2(13, -2), Vector2(17, -3)]]},
}
## 周围是什么样 → 先挑哪几个（前面的更合适）
const FIT := {"wall": ["star", "sign", "teapot", "lamp"], "tall": ["tree", "lamp", "sign", "pot"], "low": ["bench", "pot", "teapot", "tree"],
	"open": ["pot", "lamp", "bench", "tree", "teapot"], "slope": ["tree", "lamp", "star", "sign"]}
const STAND := {"hem": Vector2(0, -13), "rot": 0, "h": 29, "w": 1.0, "hat": Vector2.ZERO, "head": Vector2.ZERO,
	"arms": [[Vector2(-9, -12), Vector2(-6, -6)], [Vector2(13, -12), Vector2(12, -6)]]}
const DUCK := {"hem": Vector2(0, -5), "rot": 0, "h": 15, "w": 1.15, "hat": Vector2(0, -5), "head": Vector2.ZERO,
	"arms": [[Vector2(-18, -12), Vector2(-17, -20)], [Vector2(18, -12), Vector2(19, -20)]]}
const T_DUCK := 0.13                # 缩一下
const T_HOLD := 0.10                # 瞪着眼停一停
const T_SNAP := 0.17                # 甩到位
const T_FREEZE := 0.22              # 到位以后先僵住，再变色
const T_COLOR := 0.45
const T_BACK := 0.32
const LO := Vector2i(80, 110)       # 身子的小画布里，大衣底边正中在哪
const LW := 160
const EYE_WHITE := Color8(242, 228, 192)
const PUPIL := Color8(64, 29, 36)

var pose := ""                      # 现在这个姿势；force 不空就固定用它（调试）
var force := ""
static var _bag: Array = []         # 最近用过的，免得重复（换了场景也记着）
var _loc := Image.create_empty(LW, LW, false, Image.FORMAT_RGBA8)
var _camo := Sprite2D.new()
var _camo_mat := ShaderMaterial.new()
var _p := 0.0                       # 从按下算起（秒）
var _back := 0.0
var _spread := 0.0
var _slip := 0.0                    # 0 没滑，1 滑到底
var _shake := 0
var _look := 0                      # 眼珠：-1 / 0 / 1
var _eye := 1                       # 0 闭着 1 平常 2 瞪大
var _drawn := ""


func _ready() -> void:
	super()
	var cp := BackBufferCopy.new()                # 他后面的画面每一帧重新抄一张，前面别的 shader 抄过的可能是旧的
	cp.copy_mode = BackBufferCopy.COPY_MODE_VIEWPORT
	add_child(cp)
	move_child(cp, _view.get_index())
	_camo_mat.shader = preload("res://scripts/hero_camo.gdshader")
	_camo_mat.set_shader_parameter("eye_a", EYES[0])
	_camo_mat.set_shader_parameter("eye_b", EYES[1])
	_camo_mat.set_shader_parameter("eye_c", EYE_WHITE)
	_camo.texture = _vp.get_texture()
	_camo.centered = false
	_camo.position = _view.position
	_camo.material = _camo_mat
	_camo.visible = false
	add_child(_camo)


func disguised() -> bool:
	return state == HIDDEN


func hide_now() -> void:
	if state != FREE:
		return
	dir = 0
	vel = 0.0
	_from.clear()
	for l in legs:
		var a: Array = []
		for n: Vector2 in l.nodes:
			a.append(Vector2((n.x - position.x) * facing, n.y - position.y))
		_from.append(a)
	_survey()
	pose = _pick()
	last = {"kind": pose, "size": Vector2i.ZERO}
	_p = 0.0
	_slip = 0.0
	_spread = 0.0
	_drawn = ""
	state = CURLING
	_spr.visible = false
	_camo_mat.set_shader_parameter("heart", Vector2(CO) + Vector2(0, -40))


func come_out() -> void:
	if state in [CURLING, HIDDEN]:
		_back = 1.0 if _p > T_DUCK + T_HOLD + T_SNAP else clampf(_p / (T_DUCK + T_HOLD + T_SNAP), 0.2, 1.0)
		state = OPENING


func _process(delta: float) -> void:
	delta = minf(delta, 0.05)
	match state:
		FREE:
			super(delta)
			return
		CURLING:
			_p += delta
			var t0 := T_DUCK + T_HOLD
			var t1 := t0 + T_SNAP
			_eye = 2 if _p < t1 + T_FREEZE * 0.6 else 1
			_look = 0
			_shake = [1, -1, 1, 0][int((_p - t1) / 0.05) % 4] if _p > t1 and _p < t1 + 0.15 else 0
			if _p < t0:
				_show_pose(_mix(_stand(), _duck(), _ease(_p / T_DUCK)))
			else:
				_show_pose(_mix(_duck(), _goal(), _spring((_p - t0) / T_SNAP)))
			_spread = clampf((_p - t1 - T_FREEZE) / T_COLOR, 0.0, 1.0)
			if _spread >= 1.0 and state == CURLING:
				state = HIDDEN
				_act_t = 0.0
				hid.emit()
		HIDDEN:
			_hold(delta)
		OPENING:
			_spread = maxf(_spread - delta / 0.16, 0.0)
			_eye = 1
			_look = 0
			_slip = 0.0
			_shake = 0
			if _spread < 0.4:
				_back -= delta / T_BACK
			if _back <= 0.0:
				_camo.visible = false
				_from_nodes()
				_stand_up()
				return
			var k := clampf(_back, 0.0, 1.0)
			if k > 0.45:
				_show_pose(_mix(_duck(), _goal(), _ease((k - 0.45) / 0.55)))
			else:
				_show_pose(_mix(_stand(), _duck(), _ease(k / 0.45)))
	_camo.visible = _spread > 0.0
	_camo_mat.set_shader_parameter("spread", floorf(_spread * 6.0) / 6.0)
	_update_light(delta)


## hero_hide 的 _stand_up 拿 _from 当世界坐标的节点放回去
func _from_nodes() -> void:
	for i in 6:
		var a := PackedVector2Array()
		for v: Vector2 in _from[i]:
			a.append(Vector2(v.x * facing + position.x, v.y + position.y))
		_from[i] = a


static func _ease(k: float) -> float:
	k = clampf(k, 0.0, 1.0)
	return 1.0 - (1.0 - k) * (1.0 - k)


## 甩到位：冲过头两成，再弹回来
static func _spring(k: float) -> float:
	if k >= 1.0:
		return 1.0
	k = maxf(k, 0.0)
	return 1.0 + 2.9 * pow(k - 1.0, 3.0) + 1.9 * pow(k - 1.0, 2.0)


# ===================================================================== 挑姿势
## 看看背后和两边：正背后是一整面 = wall；旁边有又高又细的 = tall；有矮的东西 = low；坡 = slope；什么都没有 = open
func around() -> String:
	if absi(_slope(-26)) > 6 or absi(_slope(26)) > 6:
		return "slope"
	var tall := 0
	var low := 0
	var wall := 0
	for dx in range(-56, 57, 4):
		var hh := 0
		for s: Dictionary in sources:
			var im: Image = s["img"]
			var o: Vector2 = s["off"]
			var x := int(position.x + dx - o.x)
			if s.get("repeat", false):
				x = posmod(x, im.get_width())
			if x < 0 or x >= im.get_width():
				continue
			var n := 0
			for y in range(6, 96, 3):
				var yy := int(_ground[SURVEY + dx] - y - o.y)
				if yy < 0 or yy >= im.get_height() or im.get_pixel(x, yy).a < 0.5:
					break
				n = y
			hh = maxi(hh, n)
		if absi(dx) <= 24 and hh > 60:
			wall += 1
		if hh > 54:
			tall += 1
		elif hh > 9:
			low += 1
	if wall >= 11:
		return "wall"
	if tall > 0:
		return "tall"
	return "low" if low > 1 else "open"


func _pick() -> String:
	if force != "":
		return force
	var list: Array = FIT[around()]
	var best: String = list[0]
	var bi := 99
	for n: String in list:                         # 最久没用过的先来；都没用过就按合适的顺序
		var i := _bag.rfind(n)
		if i < bi:
			bi = i
			best = n
	_bag.append(best)
	if _bag.size() > 12:
		_bag.pop_front()
	return best


# ===================================================================== 装着
## 平常一动不动，只有眼珠偷瞄；每 5 秒憋不住一次：先慢慢滑，瞪眼，猛地拽回去，抖三下
func _hold(delta: float) -> void:
	_spread = 1.0
	if seen_fn.is_valid() and bool(seen_fn.call()):
		_act_t = 0.0
	_act_t += delta
	var c := fmod(_act_t, 5.6)
	_eye = 0 if c < 0.9 or (c > 2.5 and c < 2.6) else 1
	_look = 0 if c < 1.3 else (1 if c < 1.9 else (-1 if c < 2.9 else 0))
	_slip = 0.0
	_shake = 0
	if c > 3.3 and c < 4.4:
		_slip = pow((c - 3.3) / 1.1, 2.0)
		_look = 1 if c < 4.0 else 0
		_eye = 1 if c < 4.0 else 2
	elif c >= 4.4 and c < 4.75:
		_shake = [1, -1, 1, -1, 1, 0, 0][mini(int((c - 4.4) / 0.05), 6)]
		_eye = 2
	elif c >= 4.75:
		_eye = 0 if c > 5.0 else 1
	_show_pose(_goal())


# ===================================================================== 摆
func _stand() -> Dictionary:
	var d := STAND.duplicate()
	d["legs"] = _from
	return d


## 缩一下：身子往下一坐，手往上一举，触手往里收
func _duck() -> Dictionary:
	var d := DUCK.duplicate()
	var out: Array = []
	for i in 6:
		var a: Array = []
		for n in N:
			var v: Vector2 = _from[i][n]
			a.append(Vector2(v.x * 0.8, minf(v.y * 0.55, -1.0) if n < N - 1 else v.y))
		out.append(a)
	d["legs"] = out
	return d


func _goal() -> Dictionary:
	var src: Dictionary = POSES[pose]
	var d := src.duplicate()
	var out: Array = []
	for i in 6:
		var a := _curve(src["legs"][i])
		if src["slip"] is int and src["slip"] == i and _slip > 0.0:
			for n in N:
				a[n] = a[n] + Vector2(0, 13.0 * _slip * pow(n / float(N - 1), 1.5))
		out.append(a)
	d["legs"] = out
	if src["slip"] is String and _slip > 0.0:
		var i := 0 if src["slip"] == "L" else 1
		var arms: Array = src["arms"].duplicate(true)
		arms[i][1] += Vector2(0, 11.0 * _slip)
		arms[i][0] += Vector2(0, 5.0 * _slip)
		d["arms"] = arms
		if src["hat"] != Vector2.ZERO:
			d["hat"] = src["hat"] + Vector2(0, 11.0 * _slip)
	return d


static func _curve(goal: Array) -> Array:
	var out: Array = []
	for n in N:
		var f := n / float(N - 1) * (goal.size() - 1)
		var a := mini(int(f), goal.size() - 2)
		out.append((goal[a] as Vector2).cubic_interpolate(goal[a + 1], goal[maxi(a - 1, 0)], goal[mini(a + 2, goal.size() - 1)], f - a))
	return out


static func _mix(a: Dictionary, b: Dictionary, k: float) -> Dictionary:
	var o := {"rot": b["rot"] if k > 0.3 else a["rot"]}
	for n in ["hem", "h", "w", "hat", "head"]:
		o[n] = lerp(a[n], b[n], k)
	if a["rot"] != b["rot"] and k > 0.3:           # 转身子的姿势：转过去以后就按转过去的样子摆，别从站着的位置插
		o["h"] = b["h"]
		o["hem"] = b["hem"] - Vector2(0, absf(1.0 - k) * 14.0)       # 落下来，帽子不会插进地里
	var arms: Array = []
	for i in 2:
		arms.append([(a["arms"][i][0] as Vector2).lerp(b["arms"][i][0], k), (a["arms"][i][1] as Vector2).lerp(b["arms"][i][1], k)])
	o["arms"] = arms
	var ls: Array = []
	for i in 6:
		var l: Array = []
		for n in N:
			l.append((a["legs"][i][n] as Vector2).lerp(b["legs"][i][n], k))
		ls.append(l)
	o["legs"] = ls
	return o


# ===================================================================== 画
func _show_pose(d: Dictionary) -> void:
	var key := "%s|%.2f|%d|%d|%d|%.3f|%.3f" % [pose, _slip, _shake, _eye, _look, _p, _back]
	if key == _drawn:
		return
	_drawn = key
	_im.fill(Color(0, 0, 0, 0))
	var k := 1.0 if state == HIDDEN else clampf(_p / T_DUCK, 0.0, 1.0) if state == CURLING else clampf(_back * 2.0, 0.0, 1.0)
	var o := Vector2(CO.x + _shake, CO.y + _base() * k)
	for i in 6:
		var pts: Array = []
		for v: Vector2 in d["legs"][i]:
			pts.append(Vector2(v.x * facing + o.x, minf(v.y + o.y + clampf(_slope(v.x * facing), -10, 10) * k * clampf(1.0 + v.y / 30.0, 0.0, 1.0), CH - 3)))
		_draw_leg(pts, i, -999, 1.0)
	_loc.fill(Color(0, 0, 0, 0))
	var h := clampi(int(roundf(d["h"])), KEEP.size(), HEM_ROW - NECK + 1)
	_coat_at(h, d["w"])
	_head_at(h, d["head"], d["hat"])
	_arm_at(0, h, d["w"], d["arms"][0])
	_arm_at(1, h, d["w"], d["arms"][1])
	# 转几个直角，贴到大画布上
	var hem: Vector2 = d["hem"]
	var at := Vector2i(o.round()) + Vector2i(roundi(hem.x) * facing, roundi(hem.y))
	var u := _loc.get_used_rect()
	for y in range(u.position.y, u.end.y):
		for x in range(u.position.x, u.end.x):
			var c := _loc.get_pixel(x, y)
			if c.a < 0.5:
				continue
			var p := Vector2i(x, y) - LO
			match int(d["rot"]):
				1:
					p = Vector2i(-p.y, p.x)
				2:
					p = -p
			p = at + Vector2i(p.x * facing, p.y)
			if p.x >= 0 and p.y >= 0 and p.x < CW and p.y < CH:
				_im.set_pixelv(p, c)
	_tex.update(_im)


func _dot(x: int, y: int, c: Color) -> void:
	if x >= 0 and y >= 0 and x < LW and y < LW:
		_loc.set_pixel(x, y, c)


func _coat_at(h: int, w: float) -> void:
	var gone := {}
	for i in HEM_ROW - NECK + 1 - h:
		gone[_rows[i]] = true
	var y := LO.y
	for r in range(HEM_ROW, NECK - 1, -1):
		if gone.has(r):
			continue
		var ww := lerpf(1.0, w, clampf((r - 27.0) / 10.0, 0.0, 1.0))       # 领口不跟着变宽变窄，不然和脸接不上
		for ox in range(-24, 25):
			var sx := 39 + int(roundf(ox / ww))
			if sx < 24 or sx > 54:
				continue
			var c := _sheet.get_pixel(sx, r)
			if _is_hand(sx, r):
				c = _sheet.get_pixel(sx, 43)
			if c.a > 0.5:
				_dot(LO.x + 1 + ox, y, c)
		y -= 1


## 这一格是帽子（和吊着的签子），还是脸
static func _is_hat(x: int, y: int) -> bool:
	if x >= 50:
		return true
	match y:
		15: return x > 27
		16: return x > 29
		17: return x > 31
		18: return x > 33
		19: return x > 37 and x < 46
	return y < 15


func _head_at(h: int, head: Vector2, hat: Vector2) -> void:
	var at := Vector2i(LO.x - FOOT.x + roundi(head.x), LO.y - h - NECK + 1 + roundi(head.y))
	var ho := Vector2i(hat.round())
	if ho.y < -2:                                   # 帽子拿开了：光头，和脸同一套肤色
		for y in range(4, 20):
			for x in range(24, 50):
				var w := Vector2((x - 36.5) / 11.5, (y - 19.0) / 13.5)
				if w.length() < 1.0:
					var b := w.x * LIGHT.x + w.y * LIGHT.y + sqrt(1.0 - w.length_squared()) * LIGHT.z
					_dot(at.x + x, at.y + y, SKIN[clampi(int(roundf((b + 0.35) / 1.4 * 5.0)), 1, 5)])
	var fx := 6 * FRAME.x if _eye == 0 else 0
	for pass_hat in [false, true]:
		for y in NECK:
			for x in range(18, 60):
				if _is_hat(x, y) != pass_hat:
					continue
				var c := _sheet.get_pixel(fx + x, y)
				if c.a > 0.5:
					_dot(at.x + x + (ho.x if pass_hat else 0), at.y + y + (ho.y if pass_hat else 0), c)
		if not pass_hat and _eye > 0:
			_eyes_at(at)


## 眼珠：平常是原画的样子；看另一边就把那一排倒过来；瞪大 = 整块眼白，中间一点小眼珠
func _eyes_at(at: Vector2i) -> void:
	for x0 in [34, 43]:
		if _eye == 2:
			for y in range(19, 23):
				for x in 4:
					_dot(at.x + x0 + x, at.y + y, EYE_WHITE)
			_dot(at.x + x0 + 1, at.y + 20, PUPIL)
			_dot(at.x + x0 + 1, at.y + 21, PUPIL)
			_dot(at.x + x0 + 2, at.y + 20, PUPIL)
			_dot(at.x + x0 + 2, at.y + 21, PUPIL)
		elif _look != 0:
			for x in 4:
				_dot(at.x + x0 + x, at.y + 21, EYE_WHITE)
			var p := 2 if _look > 0 else 0
			_dot(at.x + x0 + p, at.y + 21, EYES[0])
			_dot(at.x + x0 + p + 1, at.y + 21, EYES[1])


func _arm_at(i: int, h: int, w: float, a: Array) -> void:
	var sh := Vector2(LO) + Vector2((-7.0 if i == 0 else 9.0) * minf(w, 1.25), -(h - 7.0) * 0.85)
	var m: Vector2 = Vector2(LO) + a[0]
	var hand: Vector2 = Vector2(LO) + a[1]
	var x0 := int(minf(sh.x, minf(m.x, hand.x))) - 5
	var x1 := int(maxf(sh.x, maxf(m.x, hand.x))) + 6
	var y0 := int(minf(sh.y, minf(m.y, hand.y))) - 5
	var y1 := int(maxf(sh.y, maxf(m.y, hand.y))) + 6
	var line: Array = []
	for n in 25:
		line.append(sh.bezier_interpolate(sh.lerp(m, 0.75), hand.lerp(m, 0.6), hand, n / 24.0))
	for y in range(y0, y1):
		for x in range(x0, x1):
			var best := 9.0
			var v := Vector2.ZERO
			var bn := 0
			for n in 25:
				var q: float = Vector2(x, y).distance_to(line[n])
				if q < best:
					best = q
					v = Vector2(x, y) - line[n]
					bn = n
			if best <= lerpf(3.4, 2.6, bn / 24.0):
				var lv := clampi(int(roundf(1.6 - (v.x + v.y) / 2.8)), 0, 3)
				_dot(x, y, SKIN[lv + 1] if bn > 20 and best < 2.4 else SLEEVE[lv])           # 手腕露一小截触手
	var r: Rect2i = GLOVES[0]
	var up: bool = (hand - m).y < -2.0
	var c0 := Vector2i(hand.round()) - Vector2i(3, 5 if up else 1)
	for y in range(2, 7):
		for x in 6:
			var c := _sheet.get_pixel(r.position.x + (x if i == 0 else 5 - x), r.position.y + y)
			if _is_hand(r.position.x + (x if i == 0 else 5 - x), r.position.y + y):
				_dot(c0.x + x, c0.y + ((6 - y) if up else y - 1), c)
