extends RefCounted
## 章鱼站在地上时怎么画：身子是现成的图，八条触手照脚下的地面现画。姿势（控制点）来自 tools/octo_rig.py，画法和 ../云/tools/octo_art.py 一样，
## 全是整像素、同一套颜色，没有半透明、没有旋转缩放。
##   触手低的那一段跟着每一列的地面走，高的那一段跟着身子走，中间慢慢过渡；到了木板、屋脊的头上，剩下的那截搭下去。
##   最后统一上色：太阳、树荫、屋里、地下各一套，肚子底下映地面的颜色，朝光的边亮一点。octo.png 里的帧（空中、爬梯、被拖着）也走这一步。
## 只算 Image，不碰节点，headless 里也能存出来看。变身抠颜色读的是 octo.png 原图，和这里无关。

const W := 128
const H := 124
const FX := 64                         # 脚底在画布里的位置
const FY := 66
const BODY := preload("res://planets/art/octo/octo_body.png")
const META := preload("res://planets/art/octo/octo_rig.json")
const N := 22                          # 一条触手取几个点
const TILT := [0.0, 15.0, 30.0, 46.0]  # 每一级坡按多少度摆
const EDGE := 2.6                      # 台阶的竖面：触手最陡能这么往下走（每像素降几像素）
const L := Vector3(-0.45, -0.72, 0.53)

var tips: Array[Vector2] = []          # 刚画的这一帧，每条触手的尖在哪（离脚底，朝右）
var _body: Image
var _hold: Vector2i
var _cell: Vector2i
var _cells := {}                       # 身子第几格 → 色号
var _pix := PackedByteArray()          # 画布，存的是色号
var _best := PackedFloat32Array()
var _who := PackedInt32Array()
var _g := PackedFloat32Array()         # 每一列地面在画布的第几行（悬空 = INF），已经朝右
var _soft := PackedFloat32Array()      # 触手走的地面：台阶的竖面放成陡坡
var _pal: Array[Color] = []
var _x0 := 0                           # 这一帧画到了哪一块，后面几遍只看这块
var _y0 := 0
var _x1 := 0
var _y1 := 0
var _cells_in := PackedInt32Array()

func _init() -> void:
	_body = BODY.get_image()
	if _body.is_compressed(): _body.decompress()
	_body.convert(Image.FORMAT_L8)
	_hold = Vector2i(int(META.data.hold[0]), int(META.data.hold[1]))
	_cell = Vector2i(int(META.data.cell[0]), int(META.data.cell[1]))
	_pix.resize(W * H)
	_best.resize(W * H)
	_who.resize(W * H)
	for c in META.data.colors: _pal.append(Color8(int(c[0]), int(c[1]), int(c[2])))

func anim(name: String, tilt: int) -> Array:
	return META.data.anims[name + ("" if tilt == 0 else "_up%d" % tilt if tilt > 0 else "_down%d" % -tilt)]

func has(name: String) -> bool:
	return META.data.anims.has(name)

## 地面放进来：rel = 从脚底往两边各 FX-1 列，每列比脚底低几像素（朝右时从左到右），悬空 INF
func set_ground(rel: PackedFloat32Array) -> void:
	_g.resize(W)
	for x in W: _g[x] = rel[clampi(x - FX + (rel.size() >> 1), 0, rel.size() - 1)] + FY
	_soft = _g.duplicate()
	for x in range(1, W): _soft[x] = minf(_soft[x], _soft[x - 1] + EDGE)
	for x in range(W - 2, -1, -1): _soft[x] = minf(_soft[x], _soft[x + 1] + EDGE)

## 画第 k 帧。tilt = 第几级坡（-3～3），push = 身子再挪几像素
func draw(k: int, tilt: int, push: Vector2i) -> void:
	var f: Dictionary = META.data.frames[k]
	var th := deg_to_rad(TILT[absi(tilt)]) * signi(tilt)
	_clear()
	for i in f.back.size(): _arm(f.back[i], th, push, i)
	_put_body(int(f.b), push)
	for i in f.front.size(): _arm(f.front[i], th, push, i + 1)
	_soften()
	_tidy()

func _put_body(b: int, push: Vector2i) -> void:
	if not _cells.has(b):
		var cols := int(META.data.cols)
		_cells[b] = _body.get_region(Rect2i(Vector2i(b % cols, b / cols) * _cell, _cell)).get_data()
	var src: PackedByteArray = _cells[b]
	var to := Vector2i(FX, FY) - _hold + push
	for y in _cell.y:
		for x in _cell.x:
			var v := src[y * _cell.x + x]
			if v > 0: _pix[(y + to.y) * W + x + to.x] = v / 20
	_grow(to.x + 6, to.y, to.x + _cell.x - 1, to.y + _cell.y - 1)

func _arm(a: Dictionary, th: float, push: Vector2i, nth: int) -> void:
	var pts: Array = a.p
	var ct := cos(th)
	var tt := tan(th)
	var sl := sin(0.22 * th)
	var cl := cos(0.22 * th)
	var r0: float = a.r[0]
	var r1: float = a.r[1]
	var dark: int = a.k[0]
	var side: float = a.k[1]
	var far: float = pts[3][0] * ct                            # 脚跟踩在哪：那里比「直的坡」高很多或低很多，触手就短着点伸，不拉长
	var there := _soft[clampi(roundi(FX + far), 0, W - 1)]
	var off := 0.0 if there == INF else absf(there - (FY - far * tt))
	var short := clampf(1.0 - maxf(off - 5.0, 0.0) / 32.0, 0.5, 1.0)
	if far * tt < 0.0: short *= 1.0 - clampf(absf(tt) - 0.35, 0.0, 0.6) * 0.62      # 坡下那几条本来就要往下够，再短一点
	var drop := there != INF and there - FY > 6.0
	var down: bool = pts[3][1] < 6.0                           # 踩着地的（甩在半空的不算）
	var sx := PackedFloat32Array()
	var sy := PackedFloat32Array()
	var sr := PackedFloat32Array()
	# 控制点 → 一串点。Catmull-Rom，端点重复，和 octo_art.py 的 spline 一样
	for i in N:
		var t := i / (N - 1.0)
		var u := t * 4.0
		var s := mini(int(u), 3)
		u -= s
		var p0: Array = pts[maxi(s - 1, 0)]
		var p1: Array = pts[s]
		var p2: Array = pts[s + 1]
		var p3: Array = pts[mini(s + 2, 4)]
		var x := cubic_interpolate(p1[0], p2[0], p0[0], p3[0], u)
		var h := cubic_interpolate(p1[1], p2[1], p0[1], p3[1], u)
		var r := r1 + (r0 - r1) * pow(1.0 - t, 0.85)
		var root := clampf(1.0 - t * 2.6, 0.0, 1.0)            # 根跟着身子挪
		var px := FX + x * ct + h * sl + push.x * root
		var up := FY - 0.4 - (px - FX) * tt + push.y           # 身子这一头的地：一条直的坡
		var low := clampf(1.0 - (h - 2.5) / 10.0, 0.0, 1.0) * (1.0 - root)
		low = low * low * (3.0 - 2.0 * low)
		var c := clampi(roundi(px), 0, W - 1)
		px = FX + (px - FX) * lerpf(short, 1.0, root)
		if drop and t > 0.75: h = minf(h, 4.0)                 # 往下够的，尖贴着地，不翘起来
		c = clampi(roundi(px), 0, W - 1)
		up = FY - 0.4 - (px - FX) * tt + push.y
		var g := _soft[c]
		var py := up - h * cl
		if g != INF and _g[c] == INF:                          # 出了边：剩下的搭下去，尖往外翘一点
			var way := 1 if px > FX else -1
			var e := c
			while _g[e] == INF and e != FX: e -= way
			var d := absf(px - e)
			var hang := minf(d * 0.95, 15.0) * (1.0 - nth % 3 * 0.16)       # 几条搭下去的长短、远近错开，不挤成一坨
			var k := maxf(low, clampf(t * 4.0 - 1.4, 0.0, 1.0)) if down else low
			px = lerpf(px, e + way * (1.8 + nth % 3 * 1.9 + 1.6 * (1.0 - exp(-d / 3.0)) + maxf(t - 0.8, 0.0) * 14.0), k)
			py = lerpf(py, _g[e] + hang - 1.0 - maxf(t - 0.86, 0.0) * 16.0, k)
		elif g != INF:
			py = lerpf(py, g - 0.4 - h * cl, low)
			py = minf(py, g - r + 0.5)                         # 不许插进地里
		if i > 0:                                              # 台阶的竖面上隔得远，中间补满
			var gap := Vector2(px - sx[-1], py - sy[-1])
			var n := ceili(gap.length() / maxf(1.0, r * 0.5))
			for j in range(1, n):
				sx.append(lerpf(sx[-1], px, 1.0 / (n - j + 1.0)))
				sy.append(lerpf(sy[-1], py, 1.0 / (n - j + 1.0)))
				sr.append(r)
		sx.append(px)
		sy.append(py)
		sr.append(r)
	var m := sx.size()
	tips.append(Vector2(sx[-1] - FX, sy[-1] + sr[-1] - FY))
	# 哪些像素在触手里、离哪个点最近
	_best.fill(1.0001)
	var x0 := W
	var x1 := 0
	var y0 := H
	var y1 := 0
	for i in m:
		var r := sr[i]
		var inv := 1.0 / (r * r)
		var ax := maxi(ceili(sx[i] - r), 1)
		var bx := mini(floori(sx[i] + r), W - 2)
		var ay := maxi(ceili(sy[i] - r), 1)
		var by := mini(floori(sy[i] + r), H - 2)
		x0 = mini(x0, ax)
		x1 = maxi(x1, bx)
		y0 = mini(y0, ay)
		y1 = maxi(y1, by)
		for y in range(ay, by + 1):
			var dy := (y - sy[i]) * (y - sy[i])
			var o := y * W
			for x in range(ax, bx + 1):
				var d := ((x - sx[i]) * (x - sx[i]) + dy) * inv
				if d < _best[o + x]:
					_best[o + x] = d
					_who[o + x] = i
	_grow(x0, y0, x1, y1)
	# 压在别的触手和身子上：右边、下边那一格暗一档
	for y in range(y0, y1 + 1):
		for x in range(x0, x1 + 1):
			var o := y * W + x
			if _best[o] > 1.0: continue
			for n: int in [o + 1, o + W]:
				if _best[n] > 1.0 and _pix[n] > 1 and _pix[n] < 6: _pix[n] -= 1
	for y in range(y0, y1 + 1):
		for x in range(x0, x1 + 1):
			var o := y * W + x
			if _best[o] > 1.0: continue
			var i := _who[o]
			var nx := (x - sx[i]) / sr[i]
			var ny := (y - sy[i]) / sr[i]
			var li := nx * L.x + ny * L.y + sqrt(maxf(1.0 - nx * nx - ny * ny, 0.0)) * L.z
			var v := 5 if li > 0.80 else 4 if li > 0.30 else 3 if li > -0.30 else 2
			if i < m * 0.14: v = mini(v, 3)                    # 根上被头压着，暗一档
			_pix[o] = maxi(v - dark, 1)
	if int(a.k[2]) == 0: return
	# 翻出来的底面：一条浅边，再点几个吸盘，越往尖上越密
	var run := 0.0
	var next := 8.0
	var step := 4.6
	for i in range(1, m - 1):
		run += Vector2(sx[i] - sx[i - 1], sy[i] - sy[i - 1]).length()
		if sr[i] < 1.2 or run < 7.0: continue
		var c := clampi(roundi(sx[i]), 0, W - 1)
		if _soft[c] != INF and sy[i] + sr[i] > _soft[c] - 2.5: continue
		var tan := Vector2(sx[i + 1] - sx[i - 1], sy[i + 1] - sy[i - 1]).normalized()
		var q := Vector2i((Vector2(sx[i], sy[i]) + side * Vector2(-tan.y, tan.x) * (sr[i] - 0.7)).round())
		var o := q.y * W + q.x
		if q.x < 1 or q.y < 1 or q.x > W - 2 or q.y > H - 2 or _best[o] > 1.0: continue
		_pix[o] = 3 if dark else 4
		if run >= next:
			_pix[o] = 7 if dark else 6
			next = run + step
			step = maxf(2.6, step * 0.82)

## 画布上用到的那一块的格子
func _box() -> PackedInt32Array:
	if _cells_in.is_empty():
		for y in range(maxi(_y0 - 1, 1), mini(_y1 + 2, H - 1)):
			for x in range(maxi(_x0 - 1, 1), mini(_x1 + 2, W - 1)): _cells_in.append(y * W + x)
	return _cells_in

func _clear() -> void:
	_pix.fill(0)
	tips.clear()
	_cells_in = PackedInt32Array()
	_x0 = W
	_y0 = H
	_x1 = 0
	_y1 = 0

func _grow(x0: int, y0: int, x1: int, y1: int) -> void:
	_x0 = mini(_x0, x0)
	_y0 = mini(_y0, y0)
	_x1 = maxi(_x1, x1)
	_y1 = maxi(_y1, y1)

## 不描边：最外一圈最多比紧挨着的里面暗一档
func _soften() -> void:
	var src := _pix.duplicate()
	for o in _box():
		var v := src[o]
		if v == 0 or v > 5: continue
		if src[o - 1] and src[o + 1] and src[o - W] and src[o + W]: continue
		var low := 9
		for n: int in [o + W, o - W, o + 1, o - 1]:
			var b := src[n]
			if b == 0 or n < W + 1 or n >= W * (H - 1) - 1: continue
			if src[n - 1] and src[n + 1] and src[n - W] and src[n + W]: low = mini(low, b if b < 6 else 4)
		if low < 9 and v < low - 1: _pix[o] = low - 1

## 落单的像素（周围没有一个同色的）换成邻居里最多的颜色
func _tidy() -> void:
	var src := _pix.duplicate()
	var near: Array[int] = [-W - 1, -W, -W + 1, -1, 1, W - 1, W, W + 1]
	for o in _box():
		var v := src[o]
		if v == 0 or v > 5 or src[o - 1] == v or src[o + 1] == v or src[o - W] == v or src[o + W] == v: continue
		if src[o - W - 1] == v or src[o - W + 1] == v or src[o + W - 1] == v or src[o + W + 1] == v: continue
		var count := [0, 0, 0, 0, 0, 0]
		var solid := 0
		var any := 0
		for n in near:
			var b := src[o + n]
			if b: any += 1
			if b and b < 6:
				solid += 1
				count[b] += 1
		if solid >= 3: _pix[o] = count.find(count.max())
		elif any <= 1: _pix[o] = 0

## 直接放 octo.png 里的一帧（色号数组 w × h，脚底在 hold）
func put(src: PackedByteArray, w: int, hold: Vector2i) -> void:
	_clear()
	_grow(FX - hold.x, FY - hold.y, FX - hold.x + w - 1, FY - hold.y + src.size() / w - 1)
	var h := src.size() / w
	for y in h:
		for x in w:
			var v := src[y * w + x]
			if v: _pix[(y - hold.y + FY) * W + x - hold.x + FX] = v

## 一张图变成色号（octo.png 只有这 10 个颜色）
func numbers(im: Image) -> PackedByteArray:
	var d := im.get_data()
	var of := {}
	for i in _pal.size(): of[_pal[i].to_rgba32()] = i + 1
	var out := PackedByteArray()
	out.resize(d.size() / 4)
	for i in out.size():
		if d[i * 4 + 3]: out[i] = of.get(d[i * 4] << 24 | d[i * 4 + 1] << 16 | d[i * 4 + 2] << 8 | 255, 3)
	return out

## 上色。light = {mul 整体乘的颜色, rim 朝光那边的颜色, rim_amt, floor 地面颜色, floor_amt}；left = 朝左（翻过来，光还是从左上来）
func paint(light: Dictionary, left: bool) -> Image:
	var tone: Array[PackedByteArray] = []       # 0 平常 1 离地近 2 贴着地 3 朝光的边
	for k in 4:
		var row := PackedByteArray([0, 0, 0, 0])
		for i in _pal.size():
			var c := _pal[i]
			var eye := i >= 7
			c = c.lerp(c * (light.mul as Color), 0.45 if eye else 1.0)
			if k in [1, 2] and not eye:
				var f: Color = light.floor
				var lum := c.get_luminance() / maxf(f.get_luminance(), 0.05)      # 只借颜色，明暗往地面那边挪一点点
				c = c.lerp((f * lum).lerp(f, 0.15), float(light.floor_amt) * (0.55 if k == 1 else 1.0))
			if k == 3 and not eye: c += (light.rim as Color) * float(light.rim_amt)
			row.append_array([clampi(roundi(c.r * 255), 0, 255), clampi(roundi(c.g * 255), 0, 255), clampi(roundi(c.b * 255), 0, 255), 255])
		tone.append(row)
	var out := PackedByteArray()
	out.resize(W * H * 4)
	var sun := 1 if left else -1
	for y in range(maxi(_y0, 1), mini(_y1 + 1, H - 1)):
		for x in range(maxi(_x0, 1), mini(_x1 + 1, W - 1)):
			var o := y * W + x
			var v := _pix[o]
			if v == 0: continue
			var d := _g[x] - y if _g.size() else INF
			var k := 2 if d <= 3.0 else 1 if d <= 9.0 else 0
			if (_pix[o - W] == 0 or _pix[o + sun] == 0) and d > 3.0 and v >= 4: k = 3
			var q := (y * W + (W - 1 - x if left else x)) * 4
			v *= 4
			out[q] = tone[k][v]
			out[q + 1] = tone[k][v + 1]
			out[q + 2] = tone[k][v + 2]
			out[q + 3] = 255
	return Image.create_from_data(W, H, false, Image.FORMAT_RGBA8, out)

## 接触影子：一列一列画在地面上，头上的身子离地越近越黑，往右下偏 2 像素（光从左上来）。high = 脚离地多高，跳得越高越小越淡
var _no_shade := PackedByteArray()     # 哪几列的地面被前面的东西挡住了（朝右）
func hide_shade(cols: PackedByteArray) -> void:
	_no_shade = cols

func shade(col: Color, left: bool, high := 0.0) -> Image:
	var out := Image.create_empty(W, H, false, Image.FORMAT_RGBA8)
	var half := 30.0 - high * 0.30
	var away := 2 if not left else -2
	for x in range(3, W - 3):
		if _g[x] == INF or _no_shade[x] or absf(x - FX) > half: continue
		var from := x - away
		var gap := 99.0
		for y in range(mini(int(_g[x]) + 6, H - 1), 0, -1):
			if _pix[y * W + from]:
				gap = _g[x] - y
				break
		if gap > 60.0: continue
		var k := 0.58 if gap <= 2.0 else 0.46 if gap <= 6.0 else 0.34 if gap <= 14.0 else 0.32
		if absf(x - FX) > half - 5.0: k *= 0.6
		k *= clampf(1.0 - high / 100.0, 0.4, 1.0)
		for j in 4:
			var a: float = k * [1.0, 0.78, 0.5, 0.25][j]
			var y := int(_g[x]) + j
			if y < H: out.set_pixel(W - 1 - x if left else x, y, Color(col.r, col.g, col.b, a))
	return out
