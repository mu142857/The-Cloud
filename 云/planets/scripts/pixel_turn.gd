extends RefCounted
## 转着的小图、粗一点的斜杆，都落在整像素上。直接用 draw_set_transform 转、用 draw_line 画，窗口放大以后边是光滑的，和像素图不是一种画法。
## 和 pixel_draw.gd 一起用：那边是圆和细线。

const STEPS := 32                      # 一圈转几格
static var _made := {}                 # 转好的：哪张图的哪一块、第几格 → ImageTexture

## 把 tex 里 from 那一块转 angle（弧度）画出来。heart = 块里哪一点不动（格线的坐标，不是像素中心），at = 那一点放在哪
static func spin(on: CanvasItem, tex: Texture2D, from: Rect2, heart: Vector2, at: Vector2, angle: float) -> void:
	var k := posmod(roundi(angle / TAU * STEPS), STEPS)
	at = at.round()
	if k == 0: return on.draw_texture_rect_region(tex, Rect2(at - heart, from.size), from)
	var r := ceili(maxf(maxf(heart.length(), (from.size - heart).length()), maxf(Vector2(from.size.x - heart.x, heart.y).length(), Vector2(heart.x, from.size.y - heart.y).length())))
	var key := "%s %s %d" % [tex.resource_path if tex.resource_path != "" else str(tex.get_instance_id()), from, k]
	if not _made.has(key): _made[key] = _turned(tex, from, heart, k * TAU / STEPS, r)
	on.draw_texture(_made[key], at - Vector2(r, r))

static func _turned(tex: Texture2D, from: Rect2, heart: Vector2, angle: float, r: int) -> ImageTexture:
	var img := tex.get_image()
	if img.is_compressed(): img.decompress()
	var out := Image.create(r * 2, r * 2, false, Image.FORMAT_RGBA8)
	var c := cos(angle)
	var s := sin(angle)
	for y in r * 2:
		for x in r * 2:
			var d := Vector2(x + 0.5 - r, y + 0.5 - r)
			var q := (Vector2(d.x * c + d.y * s, d.y * c - d.x * s) + heart).floor()
			if q.x >= 0.0 and q.y >= 0.0 and q.x < from.size.x and q.y < from.size.y: out.set_pixelv(Vector2i(x, y), img.get_pixelv(Vector2i(from.position + q)))
	return ImageTexture.create_from_image(out)

## 一根斜杆：平着的一列一列画，每列 thick 高；竖着的一行一行画，每行 thick 宽。两头正好是 from、to
static func bar(on: CanvasItem, from: Vector2, to: Vector2, thick: int, ink: Color, skip := 0) -> void:
	var a := from.round()
	var b := to.round()
	var flat := absf(b.x - a.x) > absf(b.y - a.y)
	var n := int(maxf(absf(b.x - a.x), absf(b.y - a.y)))
	var back := floorf(thick / 2.0)
	var i := skip                          # 半透明的几段接起来画，后一段少画头一格，接头才不会叠深
	while i <= n:                          # 同一行（列）上挨着的几格并成一条画
		var p := a.lerp(b, float(i) / maxf(n, 1.0)).round()
		var q := p
		while i < n:
			var next := a.lerp(b, float(i + 1) / n).round()
			if (next.y if flat else next.x) != (p.y if flat else p.x): break
			q = next
			i += 1
		var o := Vector2(minf(p.x, q.x), minf(p.y, q.y))
		on.draw_rect(Rect2(o - (Vector2(0, back) if flat else Vector2(back, 0)), Vector2(absf(q.x - p.x) + 1.0, thick) if flat else Vector2(thick, absf(q.y - p.y) + 1.0)), ink)
		i += 1
