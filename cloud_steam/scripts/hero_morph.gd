extends RefCounted
## 主角缩成一团以后，从下往上一圈圈变成身边的东西：先换颜色，跟着换形状，身子长上去把帽子顶起来，裂缝从底下爬上来，帽子最后沉进去。
## 只算 Image，在后台线程里跑。抠东西、改大小还用 octo_mimic.gd。样板是 ../云/art/sand_town/主角/_design/hide_sim.py 的 morph()。

const MIMIC := preload("res://scripts/octo_mimic.gd")
const STEPS := 15
const W := MIMIC.CW
const H := MIMIC.CH
const FX := MIMIC.FX
const FY := MIMIC.FY

static func _lum(c: Color) -> float:
	return c.r * 0.2126 + c.g * 0.7152 + c.b * 0.0722

## 比同一行左右暗一大截的像素算裂缝。返回 [哪些是裂缝, 抹掉裂缝的那张]
static func _cracks(goal: Image, g: Rect2i) -> Array:
	var bad := PackedByteArray()
	bad.resize(W * H)
	var out := goal.duplicate() as Image
	for y in range(g.position.y, g.end.y):
		var xs := PackedInt32Array()
		var ls := PackedFloat32Array()
		for x in range(g.position.x, g.end.x):
			var c := goal.get_pixel(x, y)
			if c.a > 0.5:
				xs.append(x)
				ls.append(_lum(c))
		var any := false
		for i in range(1, xs.size() - 1):
			var near := []
			for j in range(maxi(i - 4, 0), mini(i + 5, xs.size())): if j != i and absi(xs[j] - xs[i]) <= 4: near.append(ls[j])
			if near.is_empty(): continue
			near.sort()
			var n := near.size()
			var mid: float = near[n / 2] if n % 2 == 1 else (near[n / 2 - 1] + near[n / 2]) / 2.0
			if ls[i] < mid - 0.102:
				bad[y * W + xs[i]] = 1
				any = true
		if not any: continue
		for i in xs.size():
			if bad[y * W + xs[i]] == 0: continue
			for d in range(1, xs.size()):
				var k := i - d if i - d >= 0 and bad[y * W + xs[i - d]] == 0 else i + d if i + d < xs.size() and bad[y * W + xs[i + d]] == 0 else -1
				if k >= 0:
					out.set_pixel(xs[i], y, goal.get_pixel(xs[k], y))
					break
	return [bad, out]

## 把一张图按亮度换成 to 那 5 档
static func _dye(im: Image, to: Array) -> Image:
	var own: Array = MIMIC.ramp(im)
	var out := im.duplicate() as Image
	var memo := {}
	for y in H:
		for x in W:
			var c := im.get_pixel(x, y)
			if c.a < 0.5: continue
			if not memo.has(c):
				var best := 0
				for k in 5: if absf(_lum(own[k]) - _lum(c)) < absf(_lum(own[best]) - _lum(c)): best = k
				memo[c] = to[best]
			out.set_pixel(x, y, memo[c])
	return out

## ball 里帽子的像素透明度是 254。两张都是画布大小、脚底对齐。返回 STEPS 对 [还是她的那部分, 已经是东西的那部分]，
## 两张叠起来是一整只：她的那部分照旧由太阳光那份着色器照，颜色不用另配。最后一对是 [null, goal]
static func morph(ball: Image, goal: Image) -> Array:
	var g := goal.get_used_rect()
	if g.size.x < 2 or g.size.y < 2: return [[null, goal, false]]
	var hat: Array[Vector2i] = []
	var body := ball.duplicate() as Image
	var brim := 0
	var l0 := W
	var r0 := 0
	for y in H:
		for x in W:
			var a := ball.get_pixel(x, y).a
			if a > 0.5 and a < 0.998:
				hat.append(Vector2i(x, y))
				body.set_pixel(x, y, Color.TRANSPARENT)
				brim = maxi(brim, y)
				l0 = mini(l0, x)
				r0 = maxi(r0, x)
	var split := _cracks(goal, g)
	var crack: PackedByteArray = split[0]
	var plain: Image = split[1]
	var clay: Array = MIMIC.ramp(plain)
	var skin := _dye(body, clay)
	var mid := (g.position.x + g.end.x - 1) / 2.0
	var wide := g.size.x / 2.0
	var span: Array[Vector4] = []                            # 每一行：身子从哪到哪、东西从哪到哪（没有是 -1）
	for y in H:
		var s := Vector4(-1, -1, -1, -1)
		for x in W:
			if body.get_pixel(x, y).a > 0.5:
				if s.x < 0.0: s.x = x
				s.y = x + 1
			if goal.get_pixel(x, y).a > 0.5:
				if s.z < 0.0: s.z = x
				s.w = x + 1
		span.append(s)
	var m0 := W                                             # 口有多宽：最上头三行。窄口的罐子，帽子坐在口上，不是坐在肚子上
	var m1 := 0
	for y in range(g.position.y, mini(g.position.y + 3, g.end.y)):
		if span[y].z < 0.0: continue
		m0 = mini(m0, int(span[y].z))
		m1 = maxi(m1, int(span[y].w))
	var mouth := (m0 + m1 - 1) / 2.0
	var half := (m1 - m0) / 2.0
	var slide := roundf(mouth - (l0 + r0) / 2.0)
	var low := PackedInt32Array()                            # 帽子每一列最低到哪
	low.resize(W)
	for q in hat: low[q.x] = maxi(low[q.x], q.y)
	var seat := brim                                        # 口那么宽的一段里，帽底最高的地方贴着口，帽檐两头垂在外面
	for x in range(l0, r0 + 1):
		if low[x] > 0 and absf(x + slide - mouth) <= half - 1.0: seat = mini(seat, low[x])
	# 圆顶的（土包、倒扣的船）没有口可塞：帽子整顶陷进去，露在顶面底下的由 sunk() 挡掉
	var dome := half * 2.0 < r0 - l0 + 1.0 and g.size.x > (r0 - l0 + 1.0) * 1.3
	seat = maxi(seat, brim - 7) - 4 if dome else roundi(lerpf(brim, maxi(seat, brim - 6), clampf((r0 - l0 - 5.0 - half * 2.0) / 12.0, 0.0, 1.0)))      # 口够宽就整顶搁在沿上
	var crown := brim                                       # 帽顶在哪：沉下去的路正好是整顶帽子那么高，不早不晚
	for q in hat: crown = mini(crown, q.y)
	var thin := clampf((half * 2.0 + 1.0) / maxf(r0 - l0 + 1.0, 1.0), 0.3, 0.8)      # 沉进去的时候捏到口那么窄
	var out: Array = []
	for n in range(1, STEPS):
		var t := float(n) / STEPS
		var im := Image.create_empty(W, H, false, Image.FORMAT_RGBA8)
		var her := im.duplicate() as Image
		var line := lerpf(FY + 1, g.position.y, smoothstep(0.0, 0.62, t))      # 那一圈走到第几行
		var done := line <= g.position.y + 1
		var sink := smoothstep(0.62, 1.0, t)
		if not done:
			for y in H:                                       # 圈还没到的那一截：还是她，越靠近圈越收成东西那么宽
				var s := span[y]
				if s.x < 0.0 or y > line + 3.0: continue
				var k := clampf(1.0 - (line - y) / 16.0, 0.0, 1.0) * clampf(t * 6.0, 0.0, 1.0)
				if s.z < 0.0: k = maxf(k, 1.0 - clampf((line - g.position.y) / 16.0, 0.0, 1.0))      # 比东西还高的那几行，圈到顶以前收到口那么宽
				var a := lerpf(s.x, s.z if s.z >= 0.0 else float(m0), k)
				var b := lerpf(s.y, s.w if s.z >= 0.0 else float(m1), k)
				var near := line - y < 7.0
				var from := skin if near else body
				var onto := im if near else her
				for x in range(roundi(a), roundi(b)):
					var c := from.get_pixel(clampi(int(s.x + (x + 0.5 - a) / (b - a) * (s.y - s.x)), 0, W - 1), y)
					if c.a > 0.5 and x >= 0 and x < W: onto.set_pixel(x, y, c)
		var dy := minf(0.0, roundf(line) - seat + 1.0) + roundf(sink * (seat - crown + 1.0))
		for q in hat:                                         # 帽子骑在长高的口上，最后沉进去
			var x := q.x + int(roundf(slide * smoothstep(0.0, 0.5, t)))
			var y := q.y + int(dy)
			if sink > 0.05 and not dome:
				x = roundi(mouth + (x - mouth) * lerpf(1.0, thin, smoothstep(0.58, 0.88, t)))
				if y >= g.position.y and absf(x - mouth) >= half - 1.0: continue
			if x < 0 or x >= W or y < 0 or y >= H: continue
			if done and not dome and y >= g.position.y and (sink > 0.05 or x >= span[y].z and x < span[y].w): continue
			her.set_pixel(x, y, _solid(ball.get_pixelv(q)))
			im.set_pixel(x, y, Color.TRANSPARENT)
		for y in range(g.position.y, g.end.y):
			for x in range(g.position.x, g.end.x):
				if goal.get_pixel(x, y).a < 0.5: continue
				var e := float(g.position.y) if done else line + 2.4 * (1.0 - pow((x - mid) / wide, 2.0))
				if y >= e: im.set_pixel(x, y, (goal if crack[y * W + x] == 1 and y > lerpf(FY + 1, g.position.y, smoothstep(0.5, 0.85, t)) else plain).get_pixel(x, y))
				elif y >= e - 2.0: im.set_pixel(x, y, clay[4 if y >= e - 1.0 else 1])      # 正在变的那一圈：湿的，上沿一道亮
		out.append([her, im, dome and sink > 0.05])
	out.append([null, goal, false])
	return out

## 帽子正陷进圆顶里：放好位置以后，东西顶面往下的那些都挡掉
static func sunk(her: Image, thing: Image) -> void:
	for x in W:
		var y := 0
		while y < thing.get_height() and thing.get_pixel(x, y).a < 0.5: y += 1
		if y < thing.get_height(): her.fill_rect(Rect2i(x, y, 1, her.get_height() - y), Color.TRANSPARENT)

## 帽子搁在歪着的东西上：高低跟着，自己歪不过 7 格（和她身子一样），不然被陡坡拉成一条
static func tilt(goal: Image, aim: PackedInt32Array) -> PackedInt32Array:
	var g := goal.get_used_rect()
	var l := W
	var r := 0
	for y in range(g.position.y, mini(g.position.y + 3, g.end.y)):
		for x in range(g.position.x, g.end.x):
			if goal.get_pixel(x, y).a > 0.5:
				l = mini(l, x)
				r = maxi(r, x)
	var c := aim[clampi((l + r) / 2, 0, W - 1)]             # 帽子搁在顶上哪一列，就跟着那一列高低
	var out := PackedInt32Array()
	for d in aim: out.append(c + clampi(d - c, -7, 7))
	return out

## 变完那一下：[墩矮两格, 口沿歪过来, 歪过去]。土包软，只墩一下
static func bump(goal: Image, soft: bool) -> Array:
	var g := goal.get_used_rect()
	var h := g.size.y
	if h < 10: return [goal, goal, goal]
	var low := MIMIC._on_canvas_at(MIMIC._fit_rows(goal.get_region(g), h - (2 if h > 20 else 1)), g.position.x, g.end.y)
	if soft: return [low, low, goal]
	var out := [low]
	var rim := clampi(h / 6, 2, 5)
	for d: int in [1, -1]:
		var im := goal.duplicate() as Image
		im.fill_rect(Rect2i(0, g.position.y, W, rim), Color.TRANSPARENT)
		im.blit_rect(goal, Rect2i(g.position.x, g.position.y, g.size.x, rim), g.position + Vector2i(d, 0))
		out.append(im)
	return out

static func _solid(c: Color) -> Color:
	return Color(c.r, c.g, c.b, 1.0)

## 一列一列跟着坡走：k = 0 是她缩成一团时的样子（drops），k = 1 是东西该站的样子（aim）。land 是真的地面，陷进坡里的不画，只咬住一格
static func settle(im: Image, drops: PackedInt32Array, aim: PackedInt32Array, land: PackedInt32Array, k: float, pad: int, more: int) -> Image:
	if pad == 0 and more == 0: return im
	var out := Image.create_empty(W, H + pad + more, false, Image.FORMAT_RGBA8)
	for x in W:
		var d := roundi(lerpf(drops[x], aim[x], k))
		var tall := mini(H, FY + 1 + roundi(lerpf(drops[x], land[x], k)) - d)
		if tall > 0: out.blit_rect(im, Rect2i(x, 0, 1, mini(tall + 1, H)), Vector2i(x, pad + d))
	return out

## 每一列该放在多低。土包贴着坡；硬东西站直，高的那边埋进坡里，埋掉的不超过四成半：又宽又矮的（倒扣的船）就顺着坡躺
static func aim_of(goal: Image, land: PackedInt32Array, soft: bool) -> PackedInt32Array:
	if soft: return land
	var low := base_of(goal, land)
	var high := low
	for x in W: for y in range(H - 9, H):
		if goal.get_pixel(x, y).a > 0.5: high = mini(high, land[x])
	var k := clampf(goal.get_used_rect().size.y * 0.45 / maxf(low - high, 1.0), 0.0, 1.0)
	var out := PackedInt32Array()
	for x in W: out.append(roundi(lerpf(land[x], low, k)))
	return out

## 站直的东西底下最低的那一列
static func base_of(goal: Image, drops: PackedInt32Array) -> int:
	var low := -99
	for x in W: for y in range(H - 9, H):
		if goal.get_pixel(x, y).a > 0.5: low = maxi(low, drops[x])
	return low if low > -99 else 0
