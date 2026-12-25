class_name HeroOcto
extends HeroPose
## 主角融进场景，照真实章鱼的拟态体态做的一组（2026-12-25）。Lyu：「请你帮我参考一下，真实章鱼的拟态姿势是什么样子的」「基于真实的这几个也要做」。
## 流程还是 scripts/hero_pose.gd 那一套（吓一跳 → 甩到位 → 僵住 → 变成背后的景），不一样的是：
##   身子是软的：大多数姿势不再用大衣原画，而是几个鼓包（blobs）揉在一起，用大衣的四档颜色现画；帽子、脸、手套还是原画的像素
##   变色的同时皮肤鼓疙瘩（_bumps），轮廓就碎了；装海藻的触手长小叶子（leaf），狮子鱼和海蛇的触手有环纹（band）
##   躲着的时候能踮着触手慢慢挪（sneak = -1 / 1），身上的画面跟着变；seen_fn() 说有人看着，就停在半步上不敢动
##
## 九个姿势各对应哪种真章鱼（出处写在 PROJECT.md 的这一条里）：
##   flat 压扁贴地   pyramid 金字塔   ball 团成石头（会走的石头）   climb 竖着扒在柱子上   —— 礁石章鱼的体态
##   algae 触手举过头顶拧成海藻，踮着走（flamboyant，会走的海藻）                      —— 藻章鱼和礁石章鱼
##   sole 触手全拖在身后贴地滑（比目鱼）  lion 触手四面张开（狮子鱼）  snake 只留两条朝两边伸直（海蛇）  —— 拟态章鱼
##   coconut 六条裹紧身子，用两条倒着踮脚走（椰子）                                    —— 椰子章鱼
## 哪个姿势配哪种地方（OCTO_FIT）是我们自己定的，资料里没有写。
##
## 姿势的写法和 POSES 一样，多了几项（坐标都是相对脚底、朝右）：
##   blobs [[x, y, 横半径, 竖半径], …] 软身子；有它就不画大衣原画，face = 下巴正中，sh = 两个肩膀
##   flat  帽顶压掉几行   bald 帽子摘了，光头有多高   front 画在身子前面的触手   band / leaf 有环纹 / 长叶子的触手
##   walk  踮着走用哪两条   lift 走的时候身子抬多高   sway 跟着水流晃多少

const SNEAK := 18.0                 # 踮着走多快（正常走是 72）
const STRIDE := 6.0                 # 一步往前、往后各多远
const STICK := ["star", "climb"]     # 贴在墙上、扒在柱子上的：不能带着姿势走，一走就下来
const COAT_BALL := [0.0, -9.0, 14.0, 9.0]         # 缩成一团时的大衣，鼓包都从这里长出来
const BRASS := Color8(222, 178, 92)

static var _table := {}

var sneak := 0
var _ph := 0.0
var _lift := 0.0
var _live := 0.0
var _off := 0                       # 从 _survey 那一处挪开几列了
var _rough := 0.0                   # 疙瘩鼓到几成
var _pts := {}                      # 这一帧每条触手画在哪
var _px := 0.0
var _going := false                 # 正往合适的地方跑
var _goal_x := 0.0
var _go_t := 0.0
var _want := ""


static func _coil(root: Vector2, a: Vector2, b: Vector2, amp: float, turns: float, ph: float) -> Array:
	var out: Array = [root]
	for i in 11:
		var k := i / 10.0
		var c := a.lerp(b, k)
		var n := (b - a).normalized().orthogonal()
		out.append(c + n * sin(ph + k * turns * TAU) * amp * (0.35 + 0.65 * k) + Vector2(0, cos(ph + k * turns * TAU) * amp * 0.45 * k))
	return out


func _poses() -> Dictionary:
	if _table.is_empty():
		_table = _build()
	return _table


static func _build() -> Dictionary:
	var out := _real()
	out.merge(POSES)
	return out


static func _real() -> Dictionary:
	var v := func(a: Array) -> Array:                          # [x, y, x, y, …] → 一串点
		var o: Array = []
		for i in range(0, a.size(), 2):
			o.append(Vector2(a[i], a[i + 1]))
		return o
	var none := Vector2.ZERO
	return {
	"flat": {"face": Vector2(2, -13), "flat": 9, "blobs": [[-20, -3, 22, 5], [21, -3, 20, 5], [0, -5, 30, 7], [3, -9, 17, 6]],
		"sh": [Vector2(-14, -8), Vector2(18, -8)], "arms": [[Vector2(-28, -11), Vector2(-39, -3)], [Vector2(32, -11), Vector2(43, -3)]], "slip": "R", "lift": 2, "walk": [1, 4], "front": [3, 5],
		"legs": [v.call([-8, -5, -28, -7, -44, -2, -56, -6, -66, -3]), v.call([-6, -4, -14, -3, -22, -2, -28, -2]), v.call([8, -5, 28, -7, 44, -2, 56, -6, 66, -3]),
			v.call([-10, -4, -18, -1, -30, -3, -40, -1, -52, -2]), v.call([6, -4, 12, -3, 18, -2, 24, -2]), v.call([10, -4, 20, -1, 30, -3, 42, -1, 54, -2])]},
	"pyramid": {"face": Vector2(0, -40), "flat": 0, "bald": 21.0, "hat": Vector2(-38, 45), "blobs": [[0, -5, 33, 7], [-1, -12, 25, 10], [1, -22, 17, 12], [0, -32, 12, 9]],
		"sh": [Vector2(-9, -27), Vector2(9, -27)], "arms": [[Vector2(-22, -24), Vector2(-30, -13)], [Vector2(20, -20), Vector2(25, -8)]], "slip": "R", "lift": 7, "tuck": true, "walk": [1, 4], "front": [3, 5],
		"legs": [v.call([-10, -8, -24, -7, -36, -3, -48, -5]), v.call([-8, -6, -12, -4, -16, -3]), v.call([10, -8, 26, -7, 40, -3, 52, -6]),
			v.call([-7, -20, -12, -13, -20, -6, -30, -2, -42, -2]), v.call([2, -16, 0, -10, 4, -5, 1, -2, 9, -2]), v.call([9, -19, 15, -12, 22, -6, 32, -2, 44, -2])]},
	"ball": {"face": Vector2(1, -31), "flat": 7, "blobs": [[-14, -9, 14, 10], [15, -10, 13, 11], [0, -13, 23, 14], [3, -20, 17, 10]],
		"sh": [Vector2(-14, -18), Vector2(17, -18)], "arms": [[Vector2(-25, -25), Vector2(-14, -35)], [Vector2(28, -25), Vector2(17, -36)]], "slip": "L", "lift": 8, "tuck": true, "walk": [1, 4], "front": [3, 5],
		"legs": [v.call([-10, -5, -22, -4, -30, -3, -32, -8, -27, -9]), v.call([-8, -6, -9, -3, -8, -2]), v.call([10, -5, 24, -4, 32, -3, 34, -8, 29, -9]),
			v.call([-14, -8, -20, -3, -12, -2, -4, -3, -6, -6]), v.call([8, -6, 9, -3, 8, -2]), v.call([16, -8, 21, -3, 14, -2, 5, -3, 7, -7])]},
	"climb": {"hem": Vector2(0, -41), "h": 24, "w": 0.6, "flat": 3, "arms": [[Vector2(-20, -24), Vector2(-7, -49)], [Vector2(22, -22), Vector2(12, -46)]], "slip": "R", "lift": 0, "walk": [1, 4], "front": [3, 5],
		"legs": [v.call([0, -44, -16, -50, -26, -62, -24, -76, -16, -80, -13, -74]), v.call([-1, -42, -5, -32, 4, -24, -4, -15, -1, -7]), v.call([0, -44, 18, -50, 28, -60, 27, -73, 19, -77, 16, -71]),
			v.call([-1, -42, -9, -36, -2, -29, 7, -24, 0, -18, -9, -15, -14, -20]), v.call([1, -42, 6, -31, -4, -23, 5, -14, 2, -7]), v.call([1, -42, 9, -36, 3, -28, -7, -22, 1, -14, 10, -11, 15, -16])]},
	"algae": {"hem": Vector2(0, -20), "h": 21, "w": 0.7, "flat": 0, "arms": [[Vector2(-20, -8), Vector2(-26, -27)], [Vector2(22, -10), Vector2(30, -20)]], "slip": "L", "lift": 2, "walk": [1, 4], "front": [], "leaf": [0, 2, 3, 5], "sway": 3.0,
		"legs": [_coil(Vector2(-2, -25), Vector2(-20, -34), Vector2(-33, -90), 7.0, 1.6, 0.4), v.call([-3, -22, -8, -13, -5, -5, -7, -1]), _coil(Vector2(2, -25), Vector2(20, -34), Vector2(35, -86), 7.0, 1.5, 2.6),
			_coil(Vector2(-3, -24), Vector2(-26, -32), Vector2(-58, -66), 6.0, 1.4, 3.0), v.call([3, -22, 8, -13, 5, -5, 8, -1]), _coil(Vector2(3, -24), Vector2(26, -32), Vector2(60, -62), 6.0, 1.5, 0.2)]},
	"sole": {"face": Vector2(23, -11), "flat": 8, "blobs": [[-24, -4, 20, 5], [-6, -6, 22, 7], [18, -6, 17, 7]],
		"sh": [Vector2(6, -11), Vector2(10, -10)], "arms": [[Vector2(-8, -17), Vector2(-25, -13)], [Vector2(-4, -8), Vector2(-20, -5)]], "slip": 0, "lift": 1, "walk": [], "front": [3, 4, 5], "ripple": 1.6,
		"legs": [v.call([-8, -8, -26, -14, -44, -13, -60, -7, -70, -5]), v.call([-8, -7, -28, -10, -48, -9, -72, -4]), v.call([-6, -4, -28, -5, -50, -5, -71, -3]),
			v.call([-10, -7, -28, -8, -46, -7, -68, -4]), v.call([-8, -4, -28, -3, -46, -3, -66, -2]), v.call([-6, -3, -24, -1, -42, -1, -58, -2])]},
	"lion": {"face": Vector2(3, -44), "flat": 2, "blobs": [[-12, -30, 13, 10], [2, -31, 17, 13], [-2, -24, 12, 9]],
		"sh": [Vector2(-10, -27), Vector2(12, -27)], "arms": [[Vector2(-28, -20), Vector2(-46, -14)], [Vector2(30, -20), Vector2(48, -14)]], "slip": 2, "lift": 2, "walk": [1, 4], "front": [], "band": [0, 2, 3, 5], "sway": 1.5,
		"legs": [v.call([-4, -34, -22, -52, -34, -72, -42, -92]), v.call([-4, -20, -8, -12, -5, -5, -8, -2]), v.call([6, -34, 26, -52, 38, -72, 48, -90]),
			v.call([-6, -30, -28, -39, -48, -48, -66, -60]), v.call([4, -20, 8, -12, 5, -5, 9, -2]), v.call([8, -30, 32, -39, 52, -47, 70, -58])]},
	"snake": {"face": Vector2(1, -14), "flat": 3, "blobs": [[-8, -5, 13, 7], [9, -5, 13, 7], [0, -7, 16, 8]],
		"sh": [Vector2(-10, -7), Vector2(12, -7)], "arms": [[Vector2(-16, -6), Vector2(-15, -2)], [Vector2(18, -6), Vector2(17, -2)]], "slip": 2, "lift": 0, "walk": [], "front": [0, 2], "band": [0, 2], "ripple": 3.0,
		"legs": [v.call([-6, -6, -20, -4, -31, -10, -42, -4, -54, -9, -62, -19, -72, -20]), v.call([-6, -4, -12, -3, -16, -3]), v.call([8, -6, 22, -4, 33, -10, 44, -4, 56, -9, 64, -19, 74, -20]),
			v.call([-4, -3, -10, -2, -14, -2]), v.call([4, -3, 9, -2, 13, -2]), v.call([6, -4, 12, -3, 18, -3])]},
	"coconut": {"face": Vector2(1, -43), "flat": 5, "blobs": [[1, -26, 18, 18]],
		"sh": [Vector2(-13, -32), Vector2(15, -32)], "arms": [[Vector2(-20, -20), Vector2(4, -21)], [Vector2(24, -26), Vector2(-3, -28)]], "slip": "R", "lift": 3, "walk": [1, 4], "front": [0, 2, 3, 5],
		"legs": [v.call([-15, -36, -8, -32, 4, -32, 14, -34, 19, -38]), v.call([-5, -14, -7, -8, -5, -4, -7, -1]), v.call([17, -26, 8, -24, -4, -24, -14, -27, -18, -32]),
			v.call([-16, -22, -6, -17, 6, -16, 15, -19, 19, -24]), v.call([6, -14, 8, -8, 6, -4, 8, -1]), v.call([14, -14, 4, -11, -6, -12, -14, -17, -17, -22])]},
	}


## 哪种地方能摆哪几个。不在这张表里的地方就不会出现那个姿势：贴墙摊饼只在墙上，扒柱子只在柱子和墙上
const OCTO_FIT := {
	"wall": ["star", "climb"],
	"pole": ["climb", "lamp"],
	"tall": ["tree", "algae", "lamp", "lion"],
	"low": ["ball", "pot", "algae", "coconut", "pyramid", "teapot", "lion"],
	"slope": ["ball", "flat", "pyramid"],
	"open": ["flat", "sole", "ball", "snake", "coconut"],                 # 附近什么都没有时的保底
}
## 附近有更合适的地方，他先自己跑过去：每种地方最远肯跑多少像素（按两下方向键的距离，跑到最多大半秒）。空地和坡不用专门去
const GO := {"wall": 72, "pole": 64, "tall": 40, "low": 40}
const GO_TIME := 1.2                # 跑这么久还没到就算了，就地摆


func _fit() -> Dictionary:
	return OCTO_FIT


# ===================================================================== 先跑到合适的地方
## 按下键：看看附近，挑好地方和姿势；不在脚下就先跑过去（路上按方向键、或者再按一次，就不去了）
func hide_now() -> void:
	if state != FREE:
		return
	if _going:
		_going = false
		return
	_off = 0
	_survey()
	var s := _choose()
	if "--spots" in OS.get_cmdline_user_args():
		print("SPOT ", position.x, " ", s)
	_want = s[1]
	if absi(s[0]) > 3:
		_going = true
		_goal_x = position.x + s[0]
		_go_t = 0.0
		return
	_settle_here()


func _settle_here() -> void:
	_going = false
	sneak = 0
	_off = 0
	_ph = 0.0
	_lift = 0.0
	_hop = 0
	_px = position.x
	super.hide_now()


func _pick() -> String:
	return _want


## [往哪边挪多少, 姿势]
func _choose() -> Array:
	var hs := _heights(120)
	var spots := {}                                   # 每种地方离得最近的一处
	for i in range(0, 19):
		for s in ([1] if i == 0 else [facing, -facing]):
			var at: int = i * 4 * s
			if absi(at) > 72 or not _can_go(at):
				continue
			var kd := _place_kind(hs, at)
			if not spots.has(kd) and (at == 0 or (absi(at) <= GO.get(kd, 0) and _place_kind(hs, at + 4 * s) == kd)):      # 再往里一步也还是，才算到了，不停在边上
				if at != 0 and kd == "wall":                 # 墙要往里走一点，不然手脚伸到墙外面去
					for j in 6:
						if _can_go(at + 4 * s) and _place_kind(hs, at + 4 * s) == kd:
							at += 4 * s
				spots[kd] = at
	if force != "":
		for kd: String in OCTO_FIT:
			if force in OCTO_FIT[kd] and spots.has(kd):
				return [spots[kd], force]
		return [0, force]
	var here := _place_kind(hs, 0)
	var order := ["wall", "pole"] + ([here] if here in ["tall", "low"] else ["tall", "low"])      # 脚下已经合适就不挪，除非旁边有墙或者柱子
	for kd: String in order:
		if spots.has(kd):
			return [spots[kd], _least_used(OCTO_FIT[kd])]
	return [0, _least_used(OCTO_FIT[here])]


## 走不走得过去：路上没有墙挡着，没有一脚迈不上去的坎
func _can_go(at: int) -> bool:
	var x := position.x + at
	if x < bounds.x or x > bounds.y:
		return false
	var s := signi(at)
	for i in range(0, absi(at), 4):
		var a := SURVEY + i * s
		if absf(_ground[a + 4 * s] - _ground[a]) > 9.0 or _solid(Vector2(position.x + (i + 11) * s, _ground[a] - 40.0)):
			return false
	return true


func _run_there(delta: float) -> bool:
	if dir != 0:                                      # 玩家自己要走
		_going = false
		return false
	_go_t += delta
	var left := _goal_x - position.x
	if absf(left) <= 2.0:
		vel = 0.0
		_settle_here()
		return true
	if _go_t > GO_TIME:                               # 没跑到：在这儿摆一个这里合适的
		vel = 0.0
		_survey()
		if force == "":
			_want = _least_used(OCTO_FIT[around()])
		_settle_here()
		return true
	var was := fast
	dir = int(signf(left))
	fast = true
	step(delta)
	_paint()
	_update_light(delta)
	dir = 0
	fast = was
	return true


# ===================================================================== 躲着挪
func _slope(dx: float) -> int:
	var i := SURVEY + _off
	var d := _ground[clampi(i + int(dx), 0, SURVEY * 2)] - _ground[i]
	return 0 if absf(d) > 24.0 else int(roundf(d))


func _base() -> int:
	return int(roundf(_ground[SURVEY + _off] - position.y))


func _process(delta: float) -> void:
	if _going and _run_there(minf(delta, 0.05)):
		return
	if state != FREE:
		_live += minf(delta, 0.05)
		_rough = _spread
	super(delta)


## 踮着走。被看着就停在半步上：身子还抬着，一只脚悬在半空，眼睛瞪大，过一会儿闭上假装没事
func _hold(delta: float) -> void:
	var seen: bool = seen_fn.is_valid() and bool(seen_fn.call())
	if sneak == 0 and not seen and _lift <= 0.0:
		super(delta)
		return
	if sneak != 0 and not seen and pose in STICK:
		come_out()
		return
	_spread = 1.0
	_slip = 0.0
	_shake = 0
	_look = sneak * facing
	_eye = 1
	if seen:
		_act_t += delta
		_look = 0
		_eye = 2 if _act_t < 0.5 else 0
		_shake = [1, 0, -1, 0][int(_act_t / 0.05) % 4] if _act_t < 0.25 else 0
		_live -= delta                            # 连晃都不晃
	else:
		_act_t = 0.0
		_lift = move_toward(_lift, 1.0 if sneak != 0 else 0.0, delta / 0.2)
		if sneak != 0 and _lift >= 1.0:
			var nx := clampf(_px + sneak * SNEAK * delta, bounds.x, bounds.y)
			if not _solid(Vector2(nx + sneak * 11.0, position.y - 40.0)):
				_ph = fposmod(_ph + (nx - _px) * facing / (STRIDE * 4.0), 1.0)
				_move(nx)
	_show_pose(_goal())


func _move(nx: float) -> void:
	_px = nx
	var d := int(roundf(nx) - position.x)
	if d == 0:
		return
	var g0 := _ground[SURVEY + _off]
	_off += d
	position.x += d
	_x = position.x
	var dy := _ground[SURVEY + _off] - g0
	position.y += dy
	_y += dy
	_goal_y += dy
	if absi(_off) > SURVEY - 90:                      # 走远了，地面重新量一遍
		_off = 0
		_survey()


# ===================================================================== 摆
func _goal() -> Dictionary:
	var d := super()
	var src: Dictionary = _poses()[pose]
	if not src.has("walk"):
		_hop = int(roundf(absf(sin(_ph * TAU)) * 3.0 * _lift))        # 搞笑那几个是「东西」：整个一蹦一蹦地挪
		return d
	var up := Vector2(0, -float(src["lift"]) * _lift)
	if _lift >= 1.0 and not src["walk"].is_empty():
		up.y -= roundf(absf(sin(_ph * TAU)))
	var ls: Array = []
	var walk: Array = src["walk"]
	for i in 6:
		var a: Array = d["legs"][i].duplicate()
		var w := walk.find(i)
		if w >= 0 and _lift > 0.0:
			var ph := fposmod(_ph + w * 0.5, 1.0)
			var root: Vector2 = a[0] + up
			var side := -1.0 if w == 0 else 1.0
			var fx: float = side * 7.0 + (lerpf(STRIDE, -STRIDE, ph * 2.0) if ph < 0.5 else lerpf(-STRIDE, STRIDE, ph * 2.0 - 1.0))
			var fy: float = -1.0 - (sin((ph - 0.5) * TAU) * 5.0 if ph > 0.5 else 0.0)
			var foot := Vector2(fx, fy)
			var knee := Vector2(lerpf(root.x, fx, 0.6) + side * 3.0, minf(lerpf(root.y, fy, 0.5), -5.0))
			var go := _curve([root, knee, foot + Vector2(side * 0.6, -3.0), foot])
			for n in N:
				a[n] = (a[n] as Vector2).lerp(go[n], _lift)
		else:
			for n in N:
				var u := n / float(N - 1)
				var p: Vector2 = a[n]
				if p.y < -8.0 or src.has("blobs"):
					p += up if src.has("tuck") else up * clampf(-p.y / 8.0, 0.0, 1.0)
				if src.has("sway"):
					p.x += sin(_live * 1.7 + u * 2.4 + i) * float(src["sway"]) * u
				if src.has("ripple") and _lift > 0.0:         # 不走，一波一波往后滑
					p.y = minf(p.y + sin(_live * 9.0 - u * 9.0) * float(src["ripple"]) * _lift * u, -1.0)
				a[n] = p
		ls.append(a)
	d["legs"] = ls
	if src.has("blobs"):
		var bl: Array = []
		var j := 0
		for b: Array in src["blobs"]:
			var rip: float = sin(_live * 9.0 + j * 1.6) * _lift if src.has("ripple") else 0.0
			var ky := 1.0 if src.has("tuck") else 0.6
			bl.append([b[0], b[1] + up.y * ky - rip * 0.5, b[2], b[3] - up.y * (1.0 - ky) * 0.75 + rip * 0.5])
			j += 1
		d["blobs"] = bl
		d["face"] = src["face"] + up
		d["sh"] = [src["sh"][0] + up, src["sh"][1] + up]
		d["arms"] = [[d["arms"][0][0] + up, d["arms"][0][1] + up], [d["arms"][1][0] + up, d["arms"][1][1] + up]]
	else:
		d["hem"] = src["hem"] + up
	for n in ["hat", "head"]:
		if not d.has(n):
			d[n] = Vector2.ZERO
	d["rot"] = 0
	return d


func _mix(a: Dictionary, b: Dictionary, k: float) -> Dictionary:
	if not b.has("walk") and not b.has("blobs") and not b.has("lift"):
		return super(a, b, k)
	if not b.has("blobs"):
		var o := super(a, b, k)
		o["flat"] = int(roundf(b.get("flat", 0) * clampf(k, 0.0, 1.0)))
		o["front"] = b.get("front", []) if k > 0.5 else []
		return o
	if k <= 0.3:
		return a                                       # 前一两帧还是缩着的样子，然后整件大衣一下鼓开
	var o := {"rot": 0, "hem": Vector2.ZERO, "h": 0, "w": 1.0, "head": Vector2.ZERO, "flat": int(roundf(b["flat"] * clampf(k, 0.0, 1.0)))}
	var bl: Array = []
	for t: Array in b["blobs"]:
		var c: Array = []
		for i in 4:
			c.append(lerpf(COAT_BALL[i], t[i], k))
		bl.append(c)
	o["blobs"] = bl
	o["face"] = Vector2(0, -20).lerp(b["face"], k)
	o["hat"] = (a["hat"] as Vector2).lerp(b["hat"], k)
	o["bald"] = b.get("bald", 0.0)
	o["front"] = b["front"]
	var hem: Vector2 = a["hem"]
	o["sh"] = [Vector2(-7, -14).lerp(b["sh"][0], k), Vector2(9, -14).lerp(b["sh"][1], k)]
	o["arms"] = []
	for i in 2:
		o["arms"].append([(a["arms"][i][0] + hem as Vector2).lerp(b["arms"][i][0], k), (a["arms"][i][1] + hem as Vector2).lerp(b["arms"][i][1], k)])
	o["legs"] = []
	for i in 6:
		var l: Array = []
		for n in N:
			l.append((a["legs"][i][n] as Vector2).lerp(b["legs"][i][n], k))
		o["legs"].append(l)
	return o


# ===================================================================== 画
func _show_pose(d: Dictionary) -> void:
	if not _poses()[pose].has("walk"):
		super(d)
		return
	var tick := int(_live * 12.0) if state == HIDDEN else 0
	var key := "%s|%.2f|%d|%d|%d|%.3f|%.3f|%d|%.2f|%.3f|%.1f|%d" % [pose, _slip, _shake, _eye, _look, _p, _back, tick, _lift, _ph, _rough, _off]
	if key == _drawn:
		return
	_drawn = key
	_im.fill(Color(0, 0, 0, 0))
	_pts.clear()
	var k := 1.0 if state == HIDDEN else clampf(_p / T_DUCK, 0.0, 1.0) if state == CURLING else clampf(_back * 2.0, 0.0, 1.0)
	var o := Vector2(CO.x + _shake, CO.y + _base() * k)
	var front: Array = d.get("front", [])
	for i in 6:
		if not i in front:
			_leg_at(d["legs"][i], i, o, k)
	var skip := Rect2i()
	if d.has("blobs"):
		var at := LO + Vector2i((d["face"] as Vector2).round()) - Vector2i(FOOT.x, NECK - 1)
		var hat := Vector2i((d["hat"] as Vector2).round())
		_loc.fill(Color(0, 0, 0, 0))
		_head_soft(at, hat, d["flat"], d["bald"] if d.has("bald") else 0.0, hat.y > 6, true)
		_stamp(Vector2.ZERO, o)
		_body(d["blobs"], o, k)
		_loc.fill(Color(0, 0, 0, 0))
		if hat.y > 6:
			_hat_only(at + hat, d["flat"])
		_arm_from(0, Vector2(LO) + d["sh"][0], d["arms"][0])
		_arm_from(1, Vector2(LO) + d["sh"][1], d["arms"][1])
		_stamp(Vector2.ZERO, o)
		skip = _face_box(at - LO, o)
	else:
		_loc.fill(Color(0, 0, 0, 0))
		var h := clampi(int(roundf(d["h"])), KEEP.size(), HEM_ROW - NECK + 1)
		_coat_at(h, d["w"])
		var at := Vector2i(LO.x - FOOT.x + roundi(d["head"].x), LO.y - h - NECK + 1 + roundi(d["head"].y))
		_head_soft(at, Vector2i((d["hat"] as Vector2).round()), d.get("flat", 0), 0.0, false, false)
		_arm_at(0, h, d["w"], d["arms"][0])
		_arm_at(1, h, d["w"], d["arms"][1])
		_stamp(d["hem"], o)
		skip = _face_box(at - LO + Vector2i((d["hem"] as Vector2).round()), o)
	for i in front:
		_leg_at(d["legs"][i], i, o, k)
	if _rough > 0.0 and state != OPENING:
		_leaves()
		_bumps(o, skip)
	_tex.update(_im)


## 眼睛那一块不长疙瘩
func _face_box(at: Vector2i, o: Vector2) -> Rect2i:
	var x := at.x + 40
	return Rect2i(int(o.x) + x * facing - 9, int(o.y) + at.y + 17, 19, 7)


func _leg_at(l: Array, i: int, o: Vector2, k: float) -> void:
	var pts: Array = []
	for v: Vector2 in l:
		pts.append(Vector2(v.x * facing + o.x, minf(v.y + o.y + clampf(_slope(v.x * facing), -12, 12) * k * clampf(1.0 + v.y / 30.0, 0.0, 1.0), CH - 3)))
	_draw_leg(pts, i, -999, 1.0)
	_pts[i] = pts
	if state == OPENING or not i in _poses()[pose].get("band", []) or _p < T_DUCK + T_HOLD + T_SNAP:
		return
	var seen := {}                                           # 环纹：一节深一节浅
	for n in range(4, (N - 1) * 4):
		if (n / 4) % 2 == 0:
			continue
		var a := n / 4
		var c: Vector2 = (pts[a] as Vector2).lerp(pts[a + 1], (n % 4) / 4.0)
		var t: Vector2 = ((pts[a + 1] as Vector2) - pts[a]).normalized()
		var r := _rad(n / float((N - 1) * 4)) + 0.2
		for y in range(int(c.y - r), int(c.y + r) + 1):
			for x in range(int(c.x - r), int(c.x + r) + 1):
				if x >= 0 and y >= 0 and x < CW and y < CH and not seen.has(Vector2i(x, y)) and Vector2(x, y).distance_to(c) <= r and absf((Vector2(x, y) - c).dot(t)) < 1.1:
					seen[Vector2i(x, y)] = true
					var q := _im.get_pixel(x, y)
					if q.a > 0.5:
						_im.set_pixel(x, y, q.darkened(0.5))


## 小画布（原点在 LO）贴到大画布上
func _stamp(hem: Vector2, o: Vector2) -> void:
	var at := Vector2i(o.round()) + Vector2i(roundi(hem.x) * facing, roundi(hem.y))
	var u := _loc.get_used_rect()
	for y in range(u.position.y, u.end.y):
		for x in range(u.position.x, u.end.x):
			var c := _loc.get_pixel(x, y)
			if c.a > 0.5:
				_plot(at.x + (x - LO.x) * facing, at.y + y - LO.y, c)


func _plot(x: int, y: int, c: Color) -> void:
	if x >= 0 and y >= 0 and x < CW and y < CH:
		_im.set_pixel(x, y, c)


static func _noise(a: float, b: float) -> float:
	return fposmod(sin(a * 127.1 + b * 311.7) * 43758.5, 1.0)


## 软身子：几个鼓包里谁最高就是谁，用大衣的四档颜色按同一个光照方向涂；两个鼓包相接的地方自己就有一道褶
func _body(blobs: Array, o: Vector2, k: float) -> void:
	var x0 := 99.0
	var x1 := -99.0
	var y0 := 0.0
	for b: Array in blobs:
		x0 = minf(x0, b[0] - b[2] - 2)
		x1 = maxf(x1, b[0] + b[2] + 2)
		y0 = minf(y0, b[1] - b[3] - 2)
	for x in range(int(x0), int(x1) + 1):
		var dy := int(clampf(_slope(x * facing), -12, 12) * k)
		for y in range(int(y0), 1):
			var top := -1.0
			var w := Vector2.ZERO
			for i in blobs.size():
				var b: Array = blobs[i]
				var q := Vector2((x - float(b[0])) / float(b[2]), (y - float(b[1])) / float(b[3]))
				var l := q.length()
				if l > 1.12:
					continue
				var a := q.angle()
				l /= 1.0 + 0.07 * sin(a * 5.0 + i * 2.1) + 0.04 * sin(a * 11.0 + i)       # 边不是正圆
				if l > 1.0:
					continue
				var z := sqrt(1.0 - l * l)
				if z * b[3] + i * 1.5 > top:
					top = z * b[3] + i * 1.5
					w = q
			if top < 0.0:
				continue
			w += Vector2(sin(x * 0.55 + y * 0.35), cos(y * 0.7 - x * 0.3)) * 0.13
			var lit := w.x * LIGHT.x * facing * facing + w.y * LIGHT.y + sqrt(maxf(0.0, 1.0 - w.length_squared())) * LIGHT.z
			var c := SLEEVE[clampi(int(roundf((lit + 0.35) / 1.35 * 3.0)), 0, 3)]
			_plot(int(o.x) + x * facing, int(o.y) + y + dy, c)
	# 大衣还是大衣：正中一道前襟，腰带扣
	var m: Array = blobs[-1]
	var mx := int(m[0]) + 3
	for y in range(int(m[1] - m[3] * 0.45), mini(int(m[1] + m[3] * 0.95), 0)):
		_plot(int(o.x) + mx * facing, int(o.y) + y, SLEEVE[0].darkened(0.35))
	var by := int(m[1] + m[3] * 0.15)
	for y in 3:
		for x in 3:
			if x != 1 or y != 1:
				_plot(int(o.x) + (mx - 1 + x) * facing, int(o.y) + by + y, BRASS)


## 帽子和脸。flat：帽顶压掉几行；bald：帽子摘了，光头鼓多高
func _head_soft(at: Vector2i, hat: Vector2i, flat: int, bald: float, no_hat: bool, neck: bool) -> void:
	if hat.y < -2 or no_hat:
		var up := maxf(bald, 13.5)
		for y in range(19 - int(up), 20):
			for x in range(24, 50):
				var v := (y - 19.0) / up
				var w := Vector2((x - 36.5 - v * v * 1.5) / (11.5 * (1.0 if bald <= 0.0 else 1.0 - 0.25 * v * v)), v)
				if w.length() < 1.0:
					var b := w.x * LIGHT.x + w.y * LIGHT.y + sqrt(1.0 - w.length_squared()) * LIGHT.z
					_dot(at.x + x, at.y + y, SKIN[clampi(int(roundf((b + 0.35) / 1.4 * 5.0)), 1, 5)])
	var fx := 6 * FRAME.x if _eye == 0 else 0
	for y in NECK:
		for x in range(18, 60):
			if not _is_hat(x, y):
				var c := _sheet.get_pixel(fx + x, y)
				if c.a > 0.5:
					_dot(at.x + x, at.y + y, c)
	if neck:
		for y in range(NECK, NECK + 5):                      # 下巴和脖子，塞进软身子里
			for x in range(27, 46):
				var c := _sheet.get_pixel(x, y)
				if c.a > 0.5 and c.r > c.g * 1.3:
					_dot(at.x + x, at.y + y, c)
	if _eye > 0:
		_eyes_at(at)
	if not no_hat:
		_hat_only(at + hat, flat)


func _hat_only(at: Vector2i, flat: int) -> void:
	var gone := [6, 3, 9, 5, 8, 2, 4, 7, 10, 1].slice(0, flat)
	var y := 21
	for r in range(21, -1, -1):
		if r in gone:
			continue
		for x in range(18, 60):
			if _is_hat(x, r):
				var c := _sheet.get_pixel(x, r)
				if c.a > 0.5:
					_dot(at.x + x, at.y + y, c)
		y -= 1


func _arm_from(i: int, sh: Vector2, a: Array) -> void:
	_arm_line(i, sh, Vector2(LO) + a[0], Vector2(LO) + a[1])


# ===================================================================== 皮肤
## 疙瘩（papillae）：轮廓上冒出一个个小尖，身上也鼓起一粒粒。位置跟着身子走，不会乱跳
func _bumps(o: Vector2, skip: Rect2i) -> void:
	var src := _im.duplicate() as Image
	var u := src.get_used_rect()
	for i in range(-16, 17):                              # 朝上的边
		var x := int(o.x) + i * 5 + int(_noise(i, 1.0) * 4.0)
		if x < u.position.x or x >= u.end.x or x < 1 or x >= CW - 1:
			continue
		var y := u.position.y
		while y < u.end.y and src.get_pixel(x, y).a < 0.5:
			y += 1
		if y >= u.end.y or skip.has_point(Vector2i(x, y)):
			continue
		var h := int(roundf((1.0 + _noise(i, 2.0) * 3.2) * _rough))
		var c := src.get_pixel(x, mini(y + 1, CH - 1))
		for j in h:
			_plot(x, y - 1 - j, c.lightened(0.12))
			if j < h - 1:
				_plot(x + 1, y - 1 - j, c.darkened(0.15))
			if j == 0 and h > 2:
				_plot(x - 1, y - 1, c)
	for i in range(1, 16):                                # 左右两边
		var y := int(o.y) - i * 5 - int(_noise(i, 5.0) * 3.0)
		if y < u.position.y or y >= u.end.y:
			continue
		for s in [-1, 1]:
			var x := u.position.x if s < 0 else u.end.x - 1
			while x > 0 and x < CW - 1 and src.get_pixel(x, y).a < 0.5:
				x -= s
			var h := int(roundf(_noise(i, 7.0 + s) * 3.0 * _rough))
			var c := src.get_pixel(x, y)
			for j in h:
				_plot(x + s * (j + 1), y - (1 if j > 1 else 0), c)
	for gy in range(-18, 0):                              # 身上
		for gx in range(-14, 15):
			var r := _noise(gx, gy)
			if r > 0.45 * _rough:
				continue
			var x := int(o.x) + gx * 6 + int(_noise(gx, gy + 40) * 5.0)
			var y := int(o.y) + gy * 5 + int(_noise(gx + 40, gy) * 4.0)
			if x < 2 or y < 2 or x >= CW - 2 or y >= CH - 2 or skip.has_point(Vector2i(x, y)):
				continue
			if src.get_pixel(x - 2, y).a < 0.5 or src.get_pixel(x + 2, y + 2).a < 0.5 or src.get_pixel(x, y - 2).a < 0.5:
				continue
			var c := src.get_pixel(x, y)
			_plot(x, y, c.lightened(0.28))
			_plot(x + 1, y, c.lightened(0.14))
			_plot(x + 1, y + 1, c.darkened(0.4))
			_plot(x, y + 1, c.darkened(0.25))


## 触手上的小叶子，装海藻用
func _leaves() -> void:
	for i in _poses()[pose].get("leaf", []):
		var pts: Array = _pts[i]
		for n in range(3, N - 1):
			for half in 2:
				var p: Vector2 = (pts[n] as Vector2).lerp(pts[n + 1], half * 0.5)
				var t: Vector2 = ((pts[n + 1] as Vector2) - pts[n - 1]).normalized()
				var side := 1.0 if (n * 2 + half) % 2 == 0 else -1.0
				var dir2 := (t.orthogonal() * side + t * 0.7).normalized()
				var c := SKIN[4] if side * facing < 0 else SKIN[2]
				var ln := (3.0 + 3.0 * _noise(n, i + half)) * _rough
				var r := _rad((n + half * 0.5) / float(N - 1)) - 0.5
				for j in int(ln) + 1:
					var q := (p + dir2 * (r + j)).round()
					_plot(int(q.x), int(q.y), c)
					if j > 0 and j < int(ln):
						_plot(int(q.x), int(q.y) + 1, SKIN[2])
