extends RefCounted
## 按格子画圆和斜线。窗口放大后 draw_circle、draw_line 的斜边是光滑的，和像素图放在一起不是一种画法，所以用这两个代替。

static func disc(on: CanvasItem, at: Vector2, r: int, ink: Color) -> void:
	var c := at.round()
	for y in range(-r, r):
		var w := roundi(sqrt(maxf(0.0, r * r - (y + 0.5) * (y + 0.5))))
		if w > 0: on.draw_rect(Rect2(c.x - w, c.y + y, w * 2, 1), ink)

static func line(on: CanvasItem, from: Vector2, to: Vector2, wide: int, ink: Color) -> void:
	var a := from.round()
	var d := to.round() - a
	var n := maxi(1, int(maxf(absf(d.x), absf(d.y))))
	for i in n + 1:
		var p := (a + d * (float(i) / n)).round()
		on.draw_rect(Rect2(p.x - floorf(wide / 2.0), p.y - floorf(wide / 2.0), wide, wide), ink)
