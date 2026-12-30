class_name HeroHide
extends Hero
## 主角融进场景（2026-12-25）。作者：「你能够把这个和我们之前说的场景算法融合在一起么，就是说，按下一个键就根据场景融入到场景里面」。
## 就是 scripts/hero.gd 的主角，多一个动作：hide_now() → 连帽子、大衣、手套一起蜷成一团 → 变成身边的东西；come_out() 倒着变回来。
## 走路、样子、场景光都是 hero.gd 的，这里一样没改；拟态算法还是 scripts/octo_mimic.gd（躲藏原型那一套）。
##
##   蜷（CURL 秒，不是画好的帧，现算）：六条触手从它们当时扒着的地方收回来，三条垫在身后、三条绕到大衣前面；
##       身子往下坐，大衣一行一行叠起来（只删行、加列，像素始终 1:1），两只手把帽檐往下拽，最后闭眼。
##       用的全是 hero_small.png 里原来的像素。
##   变（5 步，每步 0.1 秒）：把蜷好的那一团按场景光打好，再让它的 5 档明暗换成那件东西的 5 档，长出花纹，变成那件东西。
##   光：场景的图上本来就画着光，抠下来的像素已经是「被照过」的样子，所以变完以后不再压一遍环境色（会暗两次）；
##       只有他站的地方比那件东西离灯更近时，才补上近处那盏灯多出来的一道边。
##
## 用法：和 Hero 一样，再给 sources = [{"img": Image, "off": 左上角的世界坐标, "repeat": 横向循环不循环}, …]：能学的几层，
## 每次躲之前给一遍（物件会变）。seen_fn() -> bool = 现在有没有人看着（不给 = 没人）：有人看着就不露眼睛和触手尖。

signal hid
signal shown

const MIMIC := preload("res://scripts/octo_mimic.gd")
const TIP := preload("res://art/characters/octo/octo_tip.png")
const CURL := 0.62
const UNCURL := 0.42
const MS := 0.1
const TIP_SIZE := 12
const SURVEY := 240                 # 躲之前量左右多远的地面（比 octo_mimic.grab 看的范围宽）
const LEAN := 60
const NECK := 25                    # hero_small.png 里：这一行以上是帽子和脸，整块挪
const HEM_ROW := 53                 # 大衣最底下一行
const KEEP := [25, 27, 29, 32, 36, 40, 47, 53]        # 叠到底还剩哪几行大衣
const GLOVES := [Rect2i(29, 44, 6, 7), Rect2i(49, 44, 4, 6)]
const SLEEVE: Array[Color] = [Color8(36, 58, 62), Color8(48, 80, 74), Color8(70, 104, 86), Color8(94, 132, 104)]
## 蜷好时每条触手绕在哪（相对脚底，朝右时）。前三条是远排：从背后两边鼓出来；后三条绕过大衣前面
const WRAP := [
	[Vector2(-4, -5), Vector2(-15, -4), Vector2(-19, -9), Vector2(-15, -14), Vector2(-11, -11)],
	[Vector2(2, -6), Vector2(8, -9), Vector2(4, -11), Vector2(-2, -9), Vector2(-5, -7)],
	[Vector2(4, -5), Vector2(15, -4), Vector2(19, -8), Vector2(16, -13), Vector2(12, -11)],
	[Vector2(-3, -4), Vector2(9, -3), Vector2(16, -5), Vector2(8, -10), Vector2(-5, -10), Vector2(-9, -7)],
	[Vector2(0, -4), Vector2(-10, -3), Vector2(-16, -5), Vector2(-9, -7), Vector2(2, -5), Vector2(6, -3)],
	[Vector2(3, -3), Vector2(8, -2), Vector2(13, -3), Vector2(12, -7), Vector2(8, -6)],
]

enum { FREE, CURLING, MORPHING, HIDDEN, UNMORPHING, OPENING }

var sources: Array = []
var seen_fn: Callable
var state := FREE
var last := {}                      # 上一次变成了什么（octo_mimic.grab 的结果）

var _k := 0.0                       # 蜷到几成
var _from: Array = []               # 开始蜷的时候每条触手的节点
var _st := 0.0
var _hem0 := 0.0
var _sheet: Image
var _rows: Array = []               # 大衣的行，按「先叠掉谁」排
var _canvas := Image.create_empty(CW, CH, false, Image.FORMAT_RGBA8)
var _fake := Sprite2D.new()
var _tip := Sprite2D.new()
var _eyes := Sprite2D.new()
var _fake_light := ShaderMaterial.new()
var _frames: Array = []
var _rest: Array = []
var _step_i := 0
var _act_t := 0.0
var _eye_at := Vector2i(-1, -1)
var _tip_side := 1
var _tip_edge := 0
var _dark := Color.BLACK
var _ground := PackedFloat32Array()
var _lean_by := PackedInt32Array()
var _job := -1
var _made := {}


func _ready() -> void:
	super()
	_sheet = SHEET.get_image()
	if _sheet.is_compressed():
		_sheet.decompress()
	_sheet.convert(Image.FORMAT_RGBA8)
	_fake_light.shader = _light.shader
	for s: Sprite2D in [_tip, _fake, _eyes]:
		s.centered = false
		s.visible = false
		add_child(s)
	_fake.material = _fake_light
	_tip.region_enabled = true
	# 叠大衣时先删哪几行：隔着删，剩下的一直匀着
	var rest: Array = []
	for r in range(NECK, HEM_ROW + 1):
		if not r in KEEP:
			rest.append(r)
	rest.sort_custom(func(a: int, b: int) -> bool: return _rev(a) < _rev(b))
	_rows = rest


static func _rev(v: int) -> int:
	var o := 0
	for i in 5:
		o = o * 2 + ((v >> i) & 1)
	return o


## 按一下：躲着就出来，没躲就躲
func toggle() -> void:
	if state == FREE:
		hide_now()
	else:
		come_out()


func disguised() -> bool:
	return state in [MORPHING, HIDDEN]


func hide_now() -> void:
	if state != FREE:
		return
	dir = 0
	vel = 0.0
	_from.clear()
	for l in legs:
		_from.append(l.nodes.duplicate())
	_hem0 = _hem_x
	_survey()
	# 抠东西和变形要算零点几秒：先把蜷好的样子画一遍拿去，趁他蜷着的时候在后台线程里算好，不卡画面
	_k = 1.0
	_paint_curl()
	var ball := _ball()
	_job = WorkerThreadPool.add_task(_work.bind(ball, sources, position.x, _ground, _lean_by))
	_k = 0.0
	_paint_curl()
	state = CURLING
	_spr.visible = false


func come_out() -> void:
	match state:
		CURLING:
			state = OPENING
		MORPHING, HIDDEN:
			_tuck()
			_step_i = mini(_step_i, _frames.size() - 1)
			_st = 0.0
			state = UNMORPHING


func _process(delta: float) -> void:
	delta = minf(delta, 0.05)
	match state:
		FREE:
			super(delta)
		CURLING:
			_k = minf(_k + delta / CURL, 1.0)
			_paint_curl()
			_update_light(delta)
			if _k >= 1.0 and WorkerThreadPool.is_task_completed(_job):
				_begin_morph()
		OPENING:
			_k = maxf(_k - delta / UNCURL, 0.0)
			_paint_curl()
			_update_light(delta)
			if _k <= 0.0:
				_stand_up()
		MORPHING, UNMORPHING:
			_st += delta
			if _st >= MS:
				_st -= MS
				_step_i += 1 if state == MORPHING else -1
				if _step_i >= _frames.size():
					state = HIDDEN
					_act_t = 0.0
					hid.emit()
				elif _step_i < 0:
					state = OPENING
					_fake.visible = false
					_view.visible = true
				else:
					_fake.texture = _frames[_step_i]
		HIDDEN:
			_peek(delta)


func _exit_tree() -> void:
	if _job >= 0:
		WorkerThreadPool.wait_for_task_completion(_job)
		_job = -1


func _stand_up() -> void:
	if _job >= 0:                                                 # 蜷到一半又出来了
		WorkerThreadPool.wait_for_task_completion(_job)
		_job = -1
	state = FREE
	_spr.visible = true
	_hem_x = 0.0
	_hem_v = 0.0
	_bob = 0.0
	_bob_v = 0.0
	for i in 6:
		legs[i].nodes = _from[i]
	_paint()
	shown.emit()


# ===================================================================== 蜷
## 蜷到几成 → 身子坐下去多少：先往上提一点点，再一下子坐下去，压过头一点弹回来
func _sit(k: float) -> float:
	if k < 0.14:
		return -0.05 * sin(k / 0.14 * PI)
	var t := (k - 0.14) / 0.86
	return 1.0 - pow(1.0 - t, 3.0) * cos(t * 4.4)


func _put(px: int, y: int, c: Color) -> void:
	var x := CO.x + (px - FOOT.x) * facing
	if x >= 0 and x < CW and y >= 0 and y < CH:
		_im.set_pixel(x, y, c)


func _paint_curl() -> void:
	_im.fill(Color(0, 0, 0, 0))
	var e := _sit(_k)
	var e1 := clampf(e, 0.0, 1.0)
	var gy := CO.y + int(roundf(_base() * e1))
	var total := HEM_ROW - NECK + 1
	var h := clampi(int(roundf(lerpf(total, KEEP.size(), e))), KEEP.size() - 1, total + 2)
	var hem := gy + int(roundf(lerpf(HEM_ROW - FOOT.y, -1.0, e1)))
	for i in 3:
		_wrap_leg(i, gy, hem, e1)
	_paint_body(h, hem, e1)
	for i in range(3, 6):
		_wrap_leg(i, gy, hem, e1)
	_lean(e1)                                                     # 腿和大衣跟着坡走，帽子、脸和手不跟：斜着错开会把帽子拉成平行四边形
	_paint_head(hem - h)
	_paint_hands(hem, h, e1)
	_tex.update(_im)


## 帽子和脸：整块挪，一个像素都不改；最后闭上眼
func _paint_head(bottom: int) -> void:
	var fx := 6 * FRAME.x if _k > 0.8 else 0
	for y in NECK:
		for x in FRAME.x:
			var c := _sheet.get_pixel(fx + x, y)
			if c.a > 0.5:
				_put(x, bottom - (NECK - 1 - y), c)


func _is_hand(x: int, y: int) -> bool:
	for r: Rect2i in GLOVES:
		if r.has_point(Vector2i(x, y)):
			var c := _sheet.get_pixel(x, y)
			return c.a > 0.5 and c.r > c.g * 1.03
	return false


## 大衣：h 行高（29 = 站着，8 = 叠到底），底边在 hem 那一行；叠得越矮越往两边鼓
func _paint_body(h: int, hem: int, e: float) -> void:
	var drop := HEM_ROW - NECK + 1 - h
	var gone := {}
	for i in clampi(drop, 0, _rows.size()):
		gone[_rows[i]] = true
	var y := hem
	for r in range(HEM_ROW, NECK - 1, -1):
		if gone.has(r) or (drop > _rows.size() and r == 32):
			continue
		var t := clampf((r - 28.0) / 20.0, 0.0, 1.0)
		var bulge := e * 5.0 * t
		var sway := int(roundf(_hem0 * facing * (1.0 - e) * pow(clampf((r - 41.0) / 13.0, 0.0, 1.0), 2.0)))
		for ox in range(-22, 23):
			var sx := 39 + int(roundf(ox * 13.0 / (13.0 + bulge)))
			var c := _sheet.get_pixel(sx, r)
			if _is_hand(sx, r):
				c = _sheet.get_pixel(sx, 43)
			if c.a > 0.5:
				_put(39 + ox + sway, y, c)
				if drop < 0 and r == 47:                      # 坐下去之前先提一口气：多出来的那一两行重复同一行
					for i in -drop:
						_put(39 + ox + sway, y - 1 - i, c)
		y -= 1 + (-drop if drop < 0 and r == 47 else 0)


## 两只手：从身边抬到帽檐两头，把帽子往下拽。露出来的手臂是大衣袖子
func _paint_hands(hem: int, h: int, e: float) -> void:
	var a := smoothstep(0.1, 0.75, _k)
	for s in 2:
		var r: Rect2i = GLOVES[s]
		var brim := Vector2(24, 13) if s == 0 else Vector2(52, 14)
		var from := Vector2(r.position) + Vector2(0, hem - HEM_ROW)
		var to := Vector2(brim.x - r.size.x * 0.5, hem - h - (NECK - 1 - brim.y) - 2.0)
		var at := from.lerp(to, a).round()
		if a > 0.02:
			var sh := Vector2(32.0 - 3.0 * e if s == 0 else 48.0 + 3.0 * e, lerpf(float(hem - HEM_ROW + 37), hem - 7.0, e))
			var hand := at + Vector2(r.size.x * 0.5, r.size.y - 2.0)
			_sleeve(sh, sh.lerp(hand, 0.5) + Vector2(-2.5 if s == 0 else 2.5, 1.0) * a, hand, 2.6)
		for y in r.size.y:
			for x in r.size.x:
				if _is_hand(r.position.x + x, r.position.y + y):
					_put(int(at.x) + x, int(at.y) + y, _sheet.get_pixel(r.position.x + x, r.position.y + y))


func _sleeve(a: Vector2, m: Vector2, b: Vector2, rad: float) -> void:
	for y in range(int(minf(a.y, minf(b.y, m.y)) - 4), int(maxf(a.y, maxf(b.y, m.y)) + 5)):
		for x in range(int(minf(a.x, minf(b.x, m.x)) - 4), int(maxf(a.x, maxf(b.x, m.x)) + 5)):
			var best := 9.0
			var w := Vector2.ZERO
			for i in 13:
				var p := a.bezier_interpolate(a.lerp(m, 0.66), b.lerp(m, 0.66), b, i / 12.0)
				var d := Vector2(x, y).distance_to(p)
				if d < best:
					best = d
					w = Vector2(x, y) - p
			if best <= rad:
				_put(x, y, SLEEVE[clampi(int(roundf(1.6 - (w.x + w.y) / rad)), 0, 3)])


## 一条触手：从它原来的样子（_from）收到 WRAP 里的样子，尖儿先动、根后动
func _wrap_leg(i: int, gy: int, hem: int, e: float) -> void:
	var goal: Array = WRAP[i]
	var o := Vector2(CO) - position
	var pts: Array = []
	for n in N:
		var u := n / float(N - 1)
		var f := u * (goal.size() - 1)
		var a := mini(int(f), goal.size() - 2)
		var p: Vector2 = (goal[a] as Vector2).cubic_interpolate(goal[a + 1], goal[maxi(a - 1, 0)], goal[mini(a + 2, goal.size() - 1)], f - a)
		p = Vector2(p.x * facing + CO.x, p.y + gy)
		var k := smoothstep(0.0, 1.0, clampf(_k * 1.45 - 0.1 - (1.0 - u) * 0.3, 0.0, 1.0))
		var q: Vector2 = _from[i][n] + o
		var arc := sin(k * PI) * u * (3.5 if i >= 3 else 2.0)       # 半路抬起来，不是贴着地拖
		pts.append(q.lerp(p, k) - Vector2(0, arc))
	_draw_leg(pts, i, hem, e)


func _draw_leg(nodes: Array, li: int, hem: int, e: float) -> void:
	var far := li < 3
	var pts: Array = []
	for i in N - 1:
		for j in 4:
			pts.append((nodes[i] as Vector2).cubic_interpolate(nodes[i + 1], nodes[maxi(i - 1, 0)], nodes[mini(i + 2, N - 1)], j / 4.0))
	pts.append(nodes[N - 1])
	var n := pts.size()
	var best := {}
	for i in n:
		var c: Vector2 = pts[i]
		var r := _rad(i / float(n - 1)) - 0.5 * e
		for y in range(int(floorf(c.y - r)), int(ceilf(c.y + r)) + 1):
			for x in range(int(floorf(c.x - r)), int(ceilf(c.x + r)) + 1):
				var q := Vector2(x, y).distance_to(c) / r
				if q > 1.0 or x < 0 or y < 0 or x >= CW or y >= CH:
					continue
				var key := Vector2i(x, y)
				if not best.has(key) or q < best[key].x:
					best[key] = Vector2(q, i)
	# 尖儿比一格还细、点又隔得开的时候会掉下一两格来：顺着两个点之间把空格子补上，原来画到的不动（和 hero.gd 的 _tube 一个道理）
	var mids := {}                                                # 格子 -> 补的那个点的中心
	for i in range(1, n):
		var a: Vector2 = pts[i - 1]
		var b: Vector2 = pts[i]
		var r := _rad(i / float(n - 1)) - 0.5 * e
		var gap := a.distance_to(b)
		if gap <= r:
			continue
		var more := ceili(gap / 0.5)
		for j in more + 1:
			var c := a.lerp(b, j / float(more))
			for y in range(int(floorf(c.y - r)), int(ceilf(c.y + r)) + 1):
				for x in range(int(floorf(c.x - r)), int(ceilf(c.x + r)) + 1):
					var key := Vector2i(x, y)
					var q := Vector2(x, y).distance_to(c) / r
					if (q > 1.0 and key != Vector2i(c.round())) or x < 0 or y < 0 or x >= CW or y >= CH or (best.has(key) and not mids.has(key)):
						continue
					if not best.has(key) or q < best[key].x:
						best[key] = Vector2(q, i)
						mids[key] = c
	var hi := 4 if far else 5
	for key: Vector2i in best:
		var i := int(best[key].y)
		var u := i / float(n - 1)
		if key.y < hem and (e < 0.1 or (not far and u < 0.34)):     # 根那一截永远在大衣底下
			continue
		var mid: Vector2 = mids.get(key, pts[i])
		var w: Vector2 = (Vector2(key) - mid) / _rad(u)
		var z := sqrt(maxf(0.0, 1.0 - w.length_squared()))
		var b := w.x * LIGHT.x + w.y * LIGHT.y + z * LIGHT.z
		var lv := clampi(int(roundf((b + 0.55) / 1.5 * hi)), 0, hi)
		if w.y > 0.62:
			lv = maxi(lv - 1, 0)
		var col := SKIN[lv]
		if not mids.has(key) and not far and u > 0.35 and i % 4 < 1 and w.y > 0.35 and w.y < 0.95:
			col = CUP
		_im.set_pixelv(key, col)


## 蜷在坡上：一列一列跟着地面上下挪，不然下坡那半边悬空
func _lean(e: float) -> void:
	var any := false
	var d := PackedInt32Array()
	d.resize(CW)
	for x in CW:
		if absi(x - CO.x) <= 30:
			d[x] = int(roundf(clampf(_slope(x - CO.x), -7.0, 7.0) * e))
			any = any or d[x] != 0
	if not any or e < 0.05:
		return
	_canvas.copy_from(_im)
	_im.fill(Color(0, 0, 0, 0))
	for x in CW:
		_im.blit_rect(_canvas, Rect2i(x, 0, 1, CH), Vector2i(x, d[x]))


## 脚边第 dx 列的地面比脚下低几像素（_survey 量的）
func _slope(dx: float) -> int:
	return _lean_by[clampi(int(dx) + LEAN, 0, LEAN * 2)]


# ===================================================================== 变
func _begin_morph() -> void:
	WorkerThreadPool.wait_for_task_completion(_job)
	_job = -1
	state = MORPHING
	_step_i = 0
	_st = 0.0
	last = _made["grab"]
	var target: Image = last["img"]
	_frames.clear()
	for im: Image in _made["steps"]:
		_frames.append(ImageTexture.create_from_image(im))
	_rest = [_frames[-1], ImageTexture.create_from_image(_made["breathe"])]
	var ramp: Array = MIMIC.ramp(target)
	_dark = ramp[0]
	_tip.texture = ImageTexture.create_from_image(MIMIC.recolor(TIP.get_image(), ramp))
	_find_eyes(target)
	_find_tip_edge(target)
	_fake.position = Vector2(-MIMIC.FX, -MIMIC.FY + _base())
	_fake.texture = _frames[0]
	_fake.visible = true
	_view.visible = false
	_fake_lamp()


## 后台线程里跑：只用传进来的东西，不碰节点。学哪一件 = 几层里挑最近的一件；没有单独的一件但背后是墙，就学那块墙；什么都没有，就学脚下的地
func _work(ball: Image, from: Array, x: float, ground: PackedFloat32Array, lean: PackedInt32Array) -> void:
	var gf := func(gx: float) -> float: return ground[clampi(int(gx - x) + SURVEY, 0, SURVEY * 2)] + 1.0
	var best := {}
	for s: Dictionary in from:
		var g: Dictionary = MIMIC.grab(s["img"], s["off"], x, gf, ball, s.get("repeat", false))
		if best.is_empty() or g["d"] < best["d"]:
			best = g
	if best["kind"] == "ground" or best.get("cut", false):        # 身边没有单独的一件东西，背后倒是一面墙：贴到墙上去
		for s: Dictionary in from:
			var wall := MIMIC.patch(s["img"], s["off"], x, gf, ball, s.get("repeat", false))
			if wall != null:
				best = {"img": wall, "kind": "wall", "x": x, "size": Vector2i.ZERO, "d": 0.0}
				break
	var steps: Array = []
	for im: Image in MIMIC.morph(ball, best["img"], int(x), MIMIC.ramp(ball)):
		steps.append(_settle(im, lean))
	_made = {"grab": best, "steps": steps, "breathe": _settle(MIMIC.breathe(best["img"]), lean)}


## 把左右 SURVEY 像素的地面量一遍存起来（世界 y，实地上面一格）：一列一列贴着上一列找，不用每次从头往下探
func _survey() -> void:
	_ground.resize(SURVEY * 2 + 1)
	var mid := _drop(position.x, position.y - 40.0, 120.0)
	if is_nan(mid):
		mid = position.y
	for s in [-1, 1]:
		var y := mid
		for i in range(0, SURVEY + 1):
			var px: float = position.x + i * s
			for k in 40:
				if not _solid(Vector2(px, y)):
					break
				y -= 1.0
			for k in 40:
				if _solid(Vector2(px, y + 1.0)):
					break
				y += 1.0
			_ground[SURVEY + i * s] = y
	_lean_by.resize(LEAN * 2 + 1)
	for i in LEAN * 2 + 1:
		var d := _ground[SURVEY + i - LEAN] - mid
		_lean_by[i] = 0 if absf(d) > 24.0 else int(roundf(d))


## 地面和 position.y 差几像素（身子的高度是几只脚的平均，不一定正好贴着脚下）
func _base() -> int:
	return int(roundf(_ground[SURVEY] - position.y))


## 蜷好的那一团，打好场景光，放到拟态的画布上（按平地放；坡在 _settle 里再加）
func _ball() -> Image:
	var lit := _bake(_im)
	var out := Image.create_empty(MIMIC.CW, MIMIC.CH, false, Image.FORMAT_RGBA8)
	var y0 := CO.y + _base() - MIMIC.FY
	for x in MIMIC.CW:
		out.blit_rect(lit, Rect2i(CO.x - MIMIC.FX + x, y0 + _slope(x - MIMIC.FX), 1, MIMIC.CH), Vector2i(x, 0))
	return out


static func _settle(im: Image, lean: PackedInt32Array) -> Image:
	var out := Image.create_empty(MIMIC.CW, MIMIC.CH + 30, false, Image.FORMAT_RGBA8)
	for x in MIMIC.CW:
		out.blit_rect(im, Rect2i(x, 0, 1, MIMIC.CH), Vector2i(x, lean[x - MIMIC.FX + LEAN]))
	return out


## hero_light.gdshader 的同一套算法，在图上算一遍：变色的第一步要从「已经被照过的他」开始，不能闪一下
func _bake(im: Image) -> Image:
	var g := func(n: String): return _light.get_shader_parameter(n)
	if not bool(g.call("on")):
		return im.duplicate()
	var out := im.duplicate() as Image
	var amb: Color = Color.WHITE.lerp(g.call("amb"), g.call("amb_amt"))
	var lamp: Color = g.call("lamp_col") if g.call("lamp_col") != null else Color.WHITE
	var la: float = _lamp_k
	amb = amb.lerp(lamp, la * float(g.call("lamp_fill")))
	var key: Color = g.call("key_col")
	var ka: float = g.call("key_amt")
	var band: int = g.call("band")
	var kd := _eight(g.call("key_dir"))
	var ld := _eight(_lamp_dir)
	var gain: float = g.call("lamp_gain")
	var shade: float = g.call("shade")
	var u := im.get_used_rect()
	var clear := func(p: Vector2i) -> float:
		return 1.0 if not Rect2i(0, 0, CW, CH).has_point(p) or im.get_pixelv(p).a < 0.5 else 0.0
	for y in range(u.position.y, u.end.y):
		for x in range(u.position.x, u.end.x):
			var b := im.get_pixel(x, y)
			if b.a < 0.5:
				continue
			var p := Vector2i(x, y)
			var c := b * amb
			var k1: float = clear.call(p + kd)
			var k2: float = maxf(clear.call(p + kd * 2), clear.call(p + kd * 3) if band > 2 else 0.0)
			var ks: float = maxf(clear.call(p - kd), clear.call(p - kd * 2))
			var kl := maxf(k1, 0.5 * k2 * float(band > 1) * (1.0 - ks)) if ka > 0.0 else 0.0
			var l1: float = clear.call(p + ld)
			var l2: float = maxf(clear.call(p + ld * 2), clear.call(p + ld * 3))
			var ls: float = maxf(clear.call(p - ld), clear.call(p - ld * 2))
			var ll := maxf(l1, 0.5 * l2 * (1.0 - ls)) * la
			c *= 1.0 - shade * ks * (1.0 - kl) * (0.0 if ll >= 0.01 else 1.0)
			c = c.lerp(b * key * (1.0 + ka) + key * 0.05, kl)
			c = c.lerp(b * lamp * (1.0 + gain) + lamp * 0.05, ll)
			out.set_pixel(x, y, Color(clampf(c.r, 0, 1), clampf(c.g, 0, 1), clampf(c.b, 0, 1)))
	return out


static func _eight(d: Vector2) -> Vector2i:
	var m := maxf(absf(d.x), absf(d.y))
	return Vector2i(0, -1) if m < 0.001 else Vector2i((d / m + Vector2(0.5, 0.5)).floor())


## 变完以后的光：场景的图里已经画着光了，只补「他这里比那件东西原来的地方更靠近灯」多出来的那一点
func _fake_lamp() -> void:
	var extra := 0.0
	if not _lamps.is_empty() and last.get("kind", "") == "prop":
		extra = maxf(0.0, _lamp_at(position.x) - _lamp_at(last["x"]))
	_fake_light.set_shader_parameter("on", extra > 0.02)
	_fake_light.set_shader_parameter("lamp_col", _lamp_col)
	_fake_light.set_shader_parameter("lamp_dir", _lamp_dir)
	_fake_light.set_shader_parameter("lamp_amt", extra * 0.7)
	_fake_light.set_shader_parameter("lamp_gain", 0.2)
	_fake_light.set_shader_parameter("lamp_fill", 0.0)


func _lamp_at(x: float) -> float:
	var best := 0.0
	for l: Dictionary in _lamps:
		var d: Vector2 = l["at"] - Vector2(x, position.y - 14.0)
		if _lamp_repeat > 0.0:
			d.x = wrapf(d.x, -_lamp_repeat * 0.5, _lamp_repeat * 0.5)
		best = maxf(best, clampf(1.0 - d.length() / l["r"], 0.0, 1.0))
	return minf(best * 2.0, 1.0)


# ===================================================================== 躲着
## 他自己那双斜着的黄眼睛（hero_small.png 第 20、21 行原样的像素）；放不下两只就只露一只
func _find_eyes(target: Image) -> void:
	var two := true
	_eye_at = MIMIC.eye_spot(target, 13, 3)
	if _eye_at.x < 0:
		two = false
		_eye_at = MIMIC.eye_spot(target, 4, 3)
	if _eye_at.x < 0:
		return
	var im := Image.create_empty(26, 3, false, Image.FORMAT_RGBA8)        # 左一格 = 睁开，右一格 = 一条缝
	for x in (13 if two else 4):
		if x > 3 and x < 9:
			continue
		for y in 2:
			var c := _sheet.get_pixel(34 + x, 20 + y)
			var bright := c.get_luminance() > 0.45
			im.set_pixel(x, y + 1, c if bright else _dark)
		im.set_pixel(x, 0, _dark)
		im.set_pixel(13 + x, 2, _dark)
	if facing < 0:
		var a := im.get_region(Rect2i(0, 0, 13 if two else 4, 3))
		var b := im.get_region(Rect2i(13, 0, 13 if two else 4, 3))
		a.flip_x()
		b.flip_x()
		im.blit_rect(a, Rect2i(Vector2i.ZERO, a.get_size()), Vector2i.ZERO)
		im.blit_rect(b, Rect2i(Vector2i.ZERO, b.get_size()), Vector2i(13, 0))
	_eyes.texture = ImageTexture.create_from_image(im)
	_eyes.region_enabled = true


## 触手尖从哪边、贴着哪条边伸出来：看离地 3～9 像素那几行，伪装的左右边在哪
func _find_tip_edge(im: Image) -> void:
	_tip_side = -facing
	var edge := -1
	for y in range(MIMIC.FY - 8, MIMIC.FY - 1):
		for k in MIMIC.CW:
			var x: int = MIMIC.CW - 1 - k if _tip_side > 0 else k
			if im.get_pixel(x, y).a > 0.5:
				if edge < 0 or (x - edge) * _tip_side < 0:
					edge = x
				break
	_tip_edge = (edge if edge >= 0 else MIMIC.FX) - MIMIC.FX


func _tuck() -> void:
	_eyes.visible = false
	_tip.visible = false
	_fake.texture = _frames[-1]


## 没人看就喘气、睁眼瞄一瞄、伸一截触手尖；有人看就一动不动
func _peek(delta: float) -> void:
	if seen_fn.is_valid() and bool(seen_fn.call()):
		_act_t = 0.0
		_tuck()
		return
	_act_t += delta
	var c := fmod(_act_t, 7.0)
	var low := fmod(_act_t, 1.6) > 1.0
	_fake.texture = _rest[1] if low else _rest[0]
	var e := 0
	if c > 1.0 and c < 4.2 and _eye_at.x >= 0:
		e = 1 if c < 1.1 or c > 4.1 or (c > 2.7 and c < 2.8) else 2
	_eyes.visible = e > 0
	if e > 0:
		_eyes.region_rect = Rect2(0 if e == 2 else 13, 0, 13, 3)
		var look := 0 if c < 1.8 else (1 if c < 2.7 else (-1 if c < 3.5 else 0))
		_eyes.position = Vector2(_eye_at) + Vector2(-MIMIC.FX + look, -MIMIC.FY + _base() + _slope(_eye_at.x + 6 - MIMIC.FX) + (1 if low else 0)).round()
	var out := 0
	if c > 4.8 and c < 6.6:
		out = clampi(int(minf(c - 4.8, 6.6 - c) / MS) * 3, 0, 9)
	_tip.visible = out > 0
	if out > 0:
		_tip.region_rect = Rect2(int(_act_t / (MS * 1.5)) % 4 * TIP_SIZE, 0, TIP_SIZE, TIP_SIZE)
		_tip.flip_h = _tip_side < 0
		_tip.position = Vector2(_tip_edge - TIP_SIZE + 1 + out if _tip_side > 0 else _tip_edge - out, 1 - TIP_SIZE + _base() + _slope(_tip_edge))
