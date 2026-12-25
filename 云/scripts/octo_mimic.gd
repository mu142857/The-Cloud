extends RefCounted
## 章鱼怪的拟态算法（2026-12-23，作者：「一个通用的算法，只要躲起来，身体就会蜷曲，然后会变成相应的颜色」）。
## 不给任何物品单独画图：输入 = 她脚下那一层的整张贴图 + 站的位置 + 地面函数，输出 = 蜷成一团 → 变成那件东西的每一帧。
##
##   1. grab()   在贴图里把身边的东西抠出来：地面以上的不透明像素分成一块一块（连通块），挑离她最近、大小合适的一块。
##               附近没有东西就拿脚下的地：把地表沿着她蜷起来的轮廓铺一遍，变成一个小鼓包。
##   2. resize() 东西比她的身子大 / 小很多时改到身子装得下的大小。不缩放像素：一行一行（一列一列）地删掉 / 重复
##               「和隔壁最像」的那行，像素始终 1:1，门、窗、花纹这些跟隔壁不一样的行留到最后。
##   3. morph()  轮廓：两个形状各算一张距离场，按比例混，中间每一步都是一团完整的肉。
##               颜色：皮肤 5 档明暗 → 那件东西自己的 5 档明暗（按亮度排队取，取的都是它真有的颜色）。
##               花纹：像章鱼的色素细胞那样，从一个个小点往外扩，先换颜色，再长出那件东西本来的像素。
## 全是整数像素、只有全透明 / 不透明，不混色。

const CW := 96                    # 画布；脚底中心在 (FX, FY)
const CH := 72
const FX := 48
const FY := 67
const MAX_W := 58                 # 身子最多能撑成多大
const MAX_H := 50
const MIN_S := 17                 # 太小的东西长到这么大（她缩不了那么小）
const REACH := 56.0               # 多远以内算「身边」（像素，离那件东西的边）
const CAN_W := 128                # 原物比这还大就不学了（整棵大树、整栋楼）
const CAN_H := 120
const GRASS := 4                  # 地面往上几像素以内当成草皮，不拿它连东西
const SKIN := [Color8(86, 40, 50), Color8(118, 53, 58), Color8(145, 72, 62), Color8(172, 94, 71), Color8(199, 118, 86)]   # tools/octo_art.py 的 RAMP


# ===================================================================== 1. 抠东西
## src = 主层贴图；off = 贴图左上角在世界里的位置；x = 她的位置；repeat = 贴图横向是否循环
## 返回 {"img": 画布大小的图（脚底对齐）, "kind": "prop" / "ground", "x": 那件东西的中心, "size": 原物大小, "d": 离她多远, "cut": 是不是从一大片里硬切下来的一段}
static func grab(src: Image, off: Vector2, x: float, ground: Callable, ball: Image, repeat := true) -> Dictionary:
	var half := int(REACH) + CAN_W + 24
	var w := half * 2
	var x0 := int(x) - half
	var g := PackedInt32Array()               # 每一列地面在窗口里的行
	g.resize(w)
	var top := 1 << 20
	var bot := 0
	for i in w:
		g[i] = int(roundf(float(ground.call(float(x0 + i)))) - off.y)
		top = mini(top, g[i])
		bot = maxi(bot, g[i])
	top = maxi(0, top - CAN_H - 8)
	var h := bot - top + 1
	var op := PackedByteArray()
	op.resize(w * h)
	var sw := src.get_width()
	for i in w:
		var sx := x0 + i - int(off.x)
		if repeat:
			sx = posmod(sx, sw)
		elif sx < 0 or sx >= sw:
			continue
		for y in range(top, mini(g[i] - GRASS, src.get_height())):
			if src.get_pixel(sx, y).a > 0.5:
				op[(y - top) * w + i] = 1
	# 连通块（8 邻接）；左右基本重叠的几块再并成一件（车斗和轮子、牌子和柱子）
	var blobs: Array = []
	var stack := PackedInt32Array()
	for s in w * h:
		if op[s] != 1:
			continue
		var cells := PackedInt32Array()
		var a := [w, h, -1, -1]
		op[s] = 2
		stack.push_back(s)
		while stack.size() > 0:
			var c := stack[stack.size() - 1]
			stack.remove_at(stack.size() - 1)
			cells.push_back(c)
			var cx := c % w
			var cy := c / w
			a = [mini(a[0], cx), mini(a[1], cy), maxi(a[2], cx), maxi(a[3], cy)]
			for dy in [-1, 0, 1]:
				var ny: int = cy + dy
				if ny < 0 or ny >= h:
					continue
				for dx in [-1, 0, 1]:
					var nx: int = cx + dx
					if nx >= 0 and nx < w and op[ny * w + nx] == 1:
						op[ny * w + nx] = 2
						stack.push_back(ny * w + nx)
		blobs.append({"cells": cells, "r": a})
	var i0 := 0
	while i0 < blobs.size():
		var joined := false
		for j in range(i0 + 1, blobs.size()):
			var p: Array = blobs[i0]["r"]
			var q: Array = blobs[j]["r"]
			var ov: int = mini(p[2], q[2]) - maxi(p[0], q[0]) + 1
			var gap: int = maxi(p[1], q[1]) - mini(p[3], q[3])
			var small := mini((blobs[i0]["cells"] as PackedInt32Array).size(), (blobs[j]["cells"] as PackedInt32Array).size())
			var stacked: bool = ov >= 0.6 * mini(p[2] - p[0] + 1, q[2] - q[0] + 1) and gap <= 6
			if stacked or (small < 120 and ov >= -2 and gap <= 2):       # 后一种：细枝断开的几截
				var cells: PackedInt32Array = blobs[i0]["cells"]
				cells.append_array(blobs[j]["cells"])
				blobs[i0] = {"cells": cells, "r": [mini(p[0], q[0]), mini(p[1], q[1]), maxi(p[2], q[2]), maxi(p[3], q[3])]}
				blobs.remove_at(j)
				joined = true
				break
		if not joined:
			i0 += 1
	blobs = _split_wide(blobs, w, h, src, x0 - int(off.x), top, g)
	var best: Dictionary = {}
	var best_d := INF
	for b: Dictionary in blobs:
		var r: Array = b["r"]
		var bw: int = r[2] - r[0] + 1
		var bh: int = r[3] - r[1] + 1
		var mid := int((r[0] + r[2]) / 2.0)
		if bw > CAN_W or bh > CAN_H or bw < 6 or bh < 6 or (b["cells"] as PackedInt32Array).size() < 50:
			continue
		if g[mid] - (top + int(r[3])) > GRASS + 3 and not b.get("wall", false):            # 挂在半空的不学
			continue
		if bh < 16 and not b.get("wall", false):              # 又矮又小、只有一根细柄着地的（草皮上的小蘑菇）：抠下来像飘着，不学
			var touch := 0
			for c in b["cells"]:
				if c / w == int(r[3]):
					touch += 1
			if touch < bw * 0.25:
				continue
		var d := maxf(0.0, maxf(r[0] - half, half - r[2]))
		d += absf(mid - half) * 0.05                          # 一样近就挑中心近的
		if d < best_d:
			best_d = d
			best = b
	if best.is_empty() or best_d > REACH:
		return {"img": _mound(src, off, x, ground, ball, repeat), "kind": "ground", "x": x, "size": Vector2i.ZERO, "d": INF}
	# 抠下来：块里的像素 + 它脚下那几行草皮高度里接着的像素
	var r: Array = best["r"]
	var bw: int = r[2] - r[0] + 1
	var foot := 0
	for i in range(r[0], r[2] + 1):
		foot = maxi(foot, g[i])
	var out := Image.create_empty(bw, foot - (top + int(r[1])), false, Image.FORMAT_RGBA8)
	for c in best["cells"]:
		var cx: int = c % w
		var cy: int = c / w
		var sx := posmod(x0 + cx - int(off.x), sw)
		out.set_pixel(cx - r[0], cy - r[1], _solid(src.get_pixel(sx, cy + top)))
	for i in bw:
		var col: int = r[0] + i
		var sx := posmod(x0 + col - int(off.x), sw)
		if best.get("wall", false):
			break
		for y in range(maxi(g[col] - GRASS, 0), mini(g[col], src.get_height())):
			var oy: int = y - top - int(r[1])
			if oy < 1 or oy >= out.get_height() or out.get_pixel(i, oy - 1).a == 0.0:
				break
			var p := src.get_pixel(sx, y)
			if p.a <= 0.5:
				break
			out.set_pixel(i, oy, _solid(p))
	out = out.get_region(out.get_used_rect())
	var size := out.get_size()
	return {"img": _on_canvas(resize(out)), "kind": "prop", "x": x0 + (r[0] + r[2]) / 2.0, "size": size, "d": best_d, "cut": best.get("cut", false)}


## 连成一大片的（牌子靠着台子、一排灌木、整面墙前的售货机）拆开：
## 先看有没有比两边高出一截的（墙前的东西），没有就从最薄的那一列断开，直到每块都不超过 CAN_W
static func _split_wide(blobs: Array, w: int, h: int, src: Image, ox: int, top: int, g: PackedInt32Array) -> Array:
	var out: Array = []
	var todo := blobs.duplicate()
	while todo.size() > 0:
		var b: Dictionary = todo.pop_back()
		var r: Array = b["r"]
		var n: int = r[2] - r[0] + 1
		if n <= CAN_W:
			out.append(b)
			continue
		var cnt := PackedInt32Array()
		cnt.resize(n)
		var tops := PackedInt32Array()
		tops.resize(n)
		tops.fill(h)
		for c in b["cells"]:
			var i: int = c % w - r[0]
			cnt[i] += 1
			tops[i] = mini(tops[i], c / w)
		var sorted := Array(tops)
		sorted.sort()
		var med: int = sorted[n / 2]
		var flat := 0
		for i in n:
			if absi(tops[i] - med) <= 1:
				flat += 1
		var cuts: Array = []               # 每段 [起, 止]
		if flat > n * 0.6:                 # 一面平的墙：只留高出来的几段
			var s := -1
			for i in n + 1:
				var up := i < n and tops[i] < med - 6
				if up and s < 0:
					s = i
				elif not up and s >= 0:
					cuts.append([s, i - 1])
					s = -1
		else:
			var bi := n / 2
			for i in range(int(n * 0.12), int(n * 0.88)):
				if cnt[i] < cnt[bi] or (cnt[i] == cnt[bi] and absi(i - n / 2) < absi(bi - n / 2)):
					bi = i
			cuts = [[0, bi - 1], [bi + 1, n - 1]]
		for cut: Array in cuts:
			var base := h
			var wall := flat > n * 0.6
			var gap := PackedInt32Array()  # 墙前的东西：这一列从顶往下到第一处断开为止（灯臂底下的墙不算它的）
			if wall:
				var side: int = r[0] + (cut[0] - 11 if cut[0] >= 12 else cut[1] + 2)
				var cw: int = cut[1] - cut[0] + 1
				base = g[r[0] + cut[0]] - top
				while base > 4:            # 脚下和两边一样的那几行（人行道）不是它的
					var d := _row_mean(src, ox + r[0] + cut[0], cw, base - 1 + top) - _row_mean(src, ox + side, 10, base - 1 + top)
					if absf(d.x) + absf(d.y) + absf(d.z) > 0.03:
						break
					base -= 1
				var have := {}
				for c in b["cells"]:
					have[c] = true
				for i in range(cut[0], cut[1] + 1):
					var y := tops[i]
					while y < h and have.has(y * w + r[0] + i):
						y += 1
					gap.push_back(y)
			var cells := PackedInt32Array()
			var a := [w, h, -1, -1]
			for c in b["cells"]:
				var i: int = c % w - r[0]
				var cy: int = c / w
				if i >= cut[0] and i <= cut[1] and cy < base and (not wall or cy < gap[i - cut[0]]):
					cells.push_back(c)
					a = [mini(a[0], c % w), mini(a[1], cy), maxi(a[2], c % w), maxi(a[3], cy)]
			if cells.size() >= 50:
				todo.append({"cells": cells, "r": a, "wall": wall, "cut": not wall})
	return out


static func _row_mean(src: Image, x: int, n: int, y: int) -> Vector3:
	var m := Vector3.ZERO
	for i in n:
		var p := src.get_pixel(posmod(x + i, src.get_width()), y)
		m += Vector3(p.r, p.g, p.b)
	return m / n


static func _solid(c: Color) -> Color:
	return Color(c.r, c.g, c.b, 1.0)


static func _on_canvas(im: Image) -> Image:
	var c := Image.create_empty(CW, CH, false, Image.FORMAT_RGBA8)
	c.blit_rect(im, Rect2i(Vector2i.ZERO, im.get_size()), Vector2i(FX - im.get_width() / 2, FY + 1 - im.get_height()))
	return c


## 身边什么都没有：地表的那几行颜色沿着蜷起来的轮廓往下铺，变成一个和地面一样的鼓包
static func _mound(src: Image, off: Vector2, x: float, ground: Callable, ball: Image, repeat: bool) -> Image:
	var c := Image.create_empty(CW, CH, false, Image.FORMAT_RGBA8)
	var u := ball.get_used_rect()
	var rx := u.size.x * 0.66                 # 比那团肉摊得开一点、矮很多
	var ry := u.size.y * 0.5
	var lean := 0.22 if posmod(int(x), 2) == 0 else -0.22          # 顶偏一边，不是正半圆
	for i in CW:
		var t := (i - FX) / rx
		if absf(t) >= 1.0:
			continue
		t = (t - lean) / (1.0 - lean * signf(t - lean))
		var wob := sin(i * 0.55 + x) * 0.6 + sin(i * 0.23 + x * 0.7) * 1.2
		var hh := int(roundf(ry * pow(maxf(0.0, 1.0 - t * t), 0.9) + wob * (1.0 - absf(t))))
		var wx := int(x) + i - FX
		var sx := wx - int(off.x)
		if repeat:
			sx = posmod(sx, src.get_width())
		elif sx < 0 or sx >= src.get_width():
			continue
		var gy := int(roundf(float(ground.call(float(wx)))) - off.y)
		while gy < src.get_height() - 1 and src.get_pixel(sx, gy).a <= 0.5:
			gy += 1
		for k in hh:
			var y := FY + 1 - hh + k
			if y >= 0 and y < CH:                 # 最上面 3 行是跟着轮廓走的地皮，底下按高低一层一层横着铺（和地里的层次一样，不是一圈套一圈）
				var row := k if k < 3 else 3 + int((ry - (hh - k)) * 0.6)
				c.set_pixel(i, y, _solid(src.get_pixel(sx, clampi(gy + row, 0, src.get_height() - 1))))
	return c


## 正背后就是一面墙（或者粗树干、大石头）：蜷成的那一团上直接长出背后那块墙的花纹。整个背后不是实的就返回 null
## 往旁边偏几格取，石缝和背后对不齐，再加一道受光的边：看得出那里鼓了一块，但不仔细看就是墙
static func patch(src: Image, off: Vector2, x: float, ground: Callable, ball: Image, repeat: bool) -> Image:
	var u := ball.get_used_rect()
	var rx := u.size.x * 0.5
	var ry := u.size.y * 0.95
	var c := Image.create_empty(CW, CH, false, Image.FORMAT_RGBA8)
	var miss := 0
	var n := 0
	for i in CW:
		var t := (i - FX) / rx
		if absf(t) >= 1.0:
			continue
		var hh := int(roundf(ry * pow(1.0 - pow(absf(t), 3.0), 0.6)))
		var gy := int(roundf(float(ground.call(x + i - FX))) - off.y)          # 一列一列量地面：站在楼梯上，花纹也和背后对得上
		for k in hh:
			var sx := int(x) + i - FX + 5 - int(off.x)
			if repeat:
				sx = posmod(sx, src.get_width())
			var sy := gy - 1 - k - 3
			n += 1
			if sx < 0 or sx >= src.get_width() or sy < 0 or sy >= src.get_height() or src.get_pixel(sx, sy).a < 0.5:
				miss += 1
				continue
			c.set_pixel(i, FY - k, _solid(src.get_pixel(sx, sy)))
	if n == 0 or miss > n * 0.02:
		return null
	var out := c.duplicate() as Image
	for y in range(1, FY + 1):
		for i in range(1, CW - 1):
			var p := c.get_pixel(i, y)
			if p.a < 0.5:
				continue
			if c.get_pixel(i, y - 1).a < 0.5:                 # 顶上一格亮一点，两边一格暗一点，用的还是它自己的颜色
				out.set_pixel(i, y, _solid(Color(minf(p.r * 1.3 + 0.03, 1.0), minf(p.g * 1.3 + 0.03, 1.0), minf(p.b * 1.3 + 0.03, 1.0))))
			elif c.get_pixel(i + 1, y).a < 0.5 or c.get_pixel(i - 1, y).a < 0.5:
				out.set_pixel(i, y, _solid(Color(p.r * 0.7, p.g * 0.7, p.b * 0.7)))
	return out


# ===================================================================== 2. 改大小（删 / 重复最不起眼的行列）
static func resize(im: Image) -> Image:
	var w := im.get_width()
	var h := im.get_height()
	var k := minf(1.0, minf(float(MAX_W) / w, float(MAX_H) / h))
	var tw := w
	var th := h
	if k < 1.0:
		# 太大：长的那边压到上限，短的那边跟着瘦一点，但不按比例瘦到看不清
		tw = clampi(int(w * lerpf(k, 1.0, 0.35)), mini(w, 12), MAX_W)
		th = clampi(int(h * lerpf(k, 1.0, 0.35)), mini(h, 12), MAX_H)
	elif maxi(w, h) < MIN_S + 8:
		var up := minf(1.8, float(MIN_S + 8) / maxi(w, h))
		tw = int(roundf(w * up))
		th = int(roundf(h * up))
	im = _fit_rows(im, th)
	im.rotate_90(CLOCKWISE)
	im = _fit_rows(im, tw)
	im.rotate_90(COUNTERCLOCKWISE)
	return im


static func _row_diff(a: PackedByteArray, b: PackedByteArray) -> float:
	var d := 0.0
	for i in range(0, a.size(), 4):
		if a[i + 3] != b[i + 3]:
			d += 260.0
		elif a[i + 3] > 0:
			d += absi(a[i] - b[i]) + absi(a[i + 1] - b[i + 1]) + absi(a[i + 2] - b[i + 2])
	return d


static func _fit_rows(im: Image, want: int) -> Image:
	im.convert(Image.FORMAT_RGBA8)
	var w := im.get_width()
	var data := im.get_data()
	var rows: Array = []
	for y in im.get_height():
		rows.append(data.slice(y * w * 4, (y + 1) * w * 4))
	# cost[i] = 第 i 行和第 i + 1 行有多不一样；动过的地方记一笔账，免得一直动同一处
	var debt: Array = []
	debt.resize(rows.size())
	debt.fill(float(w) * 6.0)
	var cost: Array = []
	for i in rows.size() - 1:
		cost.append(_row_diff(rows[i], rows[i + 1]))
	while rows.size() != want and rows.size() > 2:
		var bi := 0
		var bc := INF
		for i in range(1, cost.size()):       # 最上面一行（轮廓的顶）不动
			var c: float = cost[i] + debt[i]
			if c < bc:
				bc = c
				bi = i
		if rows.size() > want:
			var keep: float = debt[bi] + debt[bi + 1] + cost[bi]
			# 删第 bi 行（不删最底下那行：接着地）
			rows.remove_at(bi)
			debt.remove_at(bi)
			cost.remove_at(bi)
			debt[bi] = keep
			cost[bi - 1] = _row_diff(rows[bi - 1], rows[bi])
		else:
			rows.insert(bi, rows[bi])
			debt[bi] += float(w) * 90.0
			debt.insert(bi, debt[bi])
			cost.insert(bi, 0.0)
	var out := PackedByteArray()
	for r: PackedByteArray in rows:
		out.append_array(r)
	return Image.create_from_data(w, rows.size(), false, Image.FORMAT_RGBA8, out)


## 呼吸用：上半截少一行（最不起眼的那行），脚底不动
static func breathe(im: Image) -> Image:
	var u := im.get_used_rect()
	if u.size.y < 10:
		return im
	var part := im.get_region(u)
	return _on_canvas_at(_fit_rows(part, u.size.y - 1), u.position.x, u.end.y)


static func _on_canvas_at(im: Image, x: int, bottom: int) -> Image:
	var c := Image.create_empty(CW, CH, false, Image.FORMAT_RGBA8)
	c.blit_rect(im, Rect2i(Vector2i.ZERO, im.get_size()), Vector2i(x, bottom - im.get_height()))
	return c


# ===================================================================== 3. 变形
## 那件东西自己的 5 档明暗，从暗到亮
static func ramp(im: Image) -> Array:
	var px: Array = []
	for y in im.get_height():
		for x in im.get_width():
			var c := im.get_pixel(x, y)
			if c.a > 0.5:
				px.append(c)
	if px.is_empty():
		return SKIN.duplicate()
	px.sort_custom(func(a: Color, b: Color) -> bool: return a.get_luminance() < b.get_luminance())
	var out: Array = []
	for q in [0.08, 0.28, 0.52, 0.76, 0.95]:
		out.append(px[int(q * (px.size() - 1))])
	return out


## 把图换成 r 这 5 档：每个颜色按亮度落到 from 里最近的一档（默认是章鱼的皮肤；主角还穿着大衣戴着帽子，from 给他自己那一团的 5 档）
static func recolor(im: Image, r: Array, from: Array = SKIN) -> Image:
	var out := im.duplicate() as Image
	var memo := {}
	for y in im.get_height():
		for x in im.get_width():
			var c := im.get_pixel(x, y)
			if c.a < 0.5:
				continue
			if not memo.has(c):
				var l := c.get_luminance()
				var bi := 0
				for k in 5:
					if absf((from[k] as Color).get_luminance() - l) < absf((from[bi] as Color).get_luminance() - l):
						bi = k
				memo[c] = r[bi]
			out.set_pixel(x, y, memo[c])
	return out


## 有符号距离（形状里面是负的），两遍倒角
static func _sdf(im: Image) -> PackedFloat32Array:
	var d := [PackedFloat32Array(), PackedFloat32Array()]
	for s in 2:
		var f := PackedFloat32Array()
		f.resize(CW * CH)
		for i in CW * CH:
			var solid := im.get_pixel(i % CW, i / CW).a > 0.5
			f[i] = 0.0 if solid == (s == 0) else 999.0
		for y in CH:
			for x in CW:
				var i := y * CW + x
				if x > 0:
					f[i] = minf(f[i], f[i - 1] + 1.0)
				if y > 0:
					f[i] = minf(f[i], f[i - CW] + 1.0)
					if x > 0:
						f[i] = minf(f[i], f[i - CW - 1] + 1.4)
					if x < CW - 1:
						f[i] = minf(f[i], f[i - CW + 1] + 1.4)
		for y in range(CH - 1, -1, -1):
			for x in range(CW - 1, -1, -1):
				var i := y * CW + x
				if x < CW - 1:
					f[i] = minf(f[i], f[i + 1] + 1.0)
				if y < CH - 1:
					f[i] = minf(f[i], f[i + CW] + 1.0)
					if x < CW - 1:
						f[i] = minf(f[i], f[i + CW + 1] + 1.4)
					if x > 0:
						f[i] = minf(f[i], f[i + CW - 1] + 1.4)
		d[s] = f
	var out := PackedFloat32Array()
	out.resize(CW * CH)
	for i in CW * CH:
		out[i] = d[0][i] - d[1][i]
	return out


## 每一步：[形状走到几成, 颜色换了几成, 花纹长出几成]
const STEPS := [[0.0, 0.42, 0.0], [0.22, 0.85, 0.0], [0.5, 9.0, 0.3], [0.8, 9.0, 0.7], [1.0, 1.0, 1.0]]


## ball、target 都是画布大小、脚底对齐
static func morph(ball: Image, target: Image, seed_x: int, from: Array = SKIN) -> Array:
	var sb := _sdf(ball)
	var st := _sdf(target)
	var ub := ball.get_used_rect()
	var ut := target.get_used_rect()
	var skin := recolor(ball, ramp(target), from)
	# 色素细胞：每 7 像素一格放一个点，格子里随机挪，越靠近点越早变
	var spot := PackedFloat32Array()
	spot.resize(CW * CH)
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_x + 7
	var pts: Array = []
	for gy in range(-1, CH / 7 + 2):
		for gx in range(-1, CW / 7 + 2):
			pts.append(Vector3(gx * 7 + rng.randf_range(0, 6), gy * 7 + rng.randf_range(0, 6), rng.randf_range(0.75, 1.5)))
	var stride := CW / 7 + 3
	for y in CH:
		for x in CW:
			var m := 99.0
			var ci := (y / 7 + 1) * stride + x / 7 + 1
			for oy in [-1, 0, 1]:
				for ox in [-1, 0, 1]:
					var k: int = ci + oy * stride + ox
					if k >= 0 and k < pts.size():
						var p: Vector3 = pts[k]
						m = minf(m, Vector2(x - p.x, y - p.y).length() * p.z)
			spot[y * CW + x] = m / 6.5
	var out: Array = []
	for s: Array in STEPS:
		if s[0] >= 1.0:
			out.append(target)
			break
		var im := Image.create_empty(CW, CH, false, Image.FORMAT_RGBA8)
		# 这一步的外框（中间形状的取色坐标按它对应回两张原图）
		var t: float = s[0]
		var l := lerpf(ub.position.x, ut.position.x, t)
		var r := lerpf(ub.end.x, ut.end.x, t)
		var tp := lerpf(ub.position.y, ut.position.y, t)
		for y in CH:
			for x in CW:
				var i := y * CW + x
				if lerpf(sb[i], st[i], t) >= 0.0 or y > FY:
					continue
				var uu := clampf((x + 0.5 - l) / (r - l), 0.0, 0.999)
				var vv := clampf((y + 0.5 - tp) / (FY + 1 - tp), 0.0, 0.999)
				var c := Color(0, 0, 0, 0)
				if spot[i] < s[2]:
					c = _near(target, ut, uu, vv)
				if c.a < 0.5:
					c = _near(skin if spot[i] < s[1] else ball, ub, uu, vv)
				im.set_pixel(x, y, c)
		var u := im.get_used_rect()                       # 细柄的东西混到一半会离地，落回地上
		out.append(_on_canvas_at(im.get_region(u), u.position.x, FY + 1) if u.size.y > 0 else target)
	return out


## 按外框里的比例取色；正好落在空处就往中间找最近的一个有色的像素
static func _near(im: Image, r: Rect2i, u: float, v: float) -> Color:
	var x := r.position.x + int(u * r.size.x)
	var y := r.position.y + int(v * r.size.y)
	var c := im.get_pixel(x, y)
	var dir := 1 if u < 0.5 else -1
	var n := 0
	while c.a < 0.5 and n < r.size.x:
		n += 1
		x += dir
		if x < r.position.x or x >= r.end.x:
			break
		c = im.get_pixel(x, y)
	return c


## 哪里放得下眼睛：返回眼睛左上角（画布坐标），放不下返回 (-1, -1)。w×h 是要占的地方
static func eye_spot(im: Image, w: int, h: int) -> Vector2i:
	var u := im.get_used_rect()
	var best := Vector2i(-1, -1)
	var bd := INF
	var want := Vector2(u.position.x + u.size.x * 0.5 - w * 0.5, u.position.y + u.size.y * 0.42)
	for y in range(u.position.y + 1, u.end.y - h):
		for x in range(u.position.x + 1, u.end.x - w):
			var d := Vector2(x, y).distance_to(want)
			if d >= bd:
				continue
			var ok := true
			for yy in range(y - 1, y + h + 1):
				for xx in range(x - 1, x + w + 1):
					if im.get_pixel(xx, yy).a < 0.5:
						ok = false
						break
				if not ok:
					break
			if ok:
				bd = d
				best = Vector2i(x, y)
	return best
