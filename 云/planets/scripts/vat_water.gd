extends RefCounted
## 满缸上的水，哪口缸都用这一份（水帘台那只 big_ear.gd，淘渠人家门口那两口 drip_vats.gd）。x = 缸那一格的左边，y = 缸底，缸高 40，dim = 暗的地方乘一下，lip = 前口沿在从上往下第几行。

const WATER: Array[Color] = [Color8(96, 140, 118), Color8(150, 184, 140), Color8(226, 232, 178)]
const OVER := 1.1                        # 满缸接一滴，水漫下来几秒

## 塞子底下隔两秒渗一滴：先鼓起来，再顺着缸脚淌到地上
static func seep(on: CanvasItem, x: float, y: float, clock: float, dim: Color = Color.WHITE) -> void:
	var t: float = fposmod(clock, 2.0)
	on.draw_rect(Rect2(x + 24.0, y - 1.0, 9, 1), Color(WATER[0] * dim, 0.7))      # 底下一直湿着一小摊
	if t < 0.7: on.draw_rect(Rect2(x + 27.0, y - 4.0, 1 if t < 0.3 else 2, 1 if t < 0.45 else 2), WATER[1] * dim)
	elif t < 0.85: on.draw_rect(Rect2(x + 28.0, y - 4.0 + roundf(20.0 * (t - 0.7)), 1, 2), WATER[2] * dim)
	elif t < 1.15: on.draw_rect(Rect2(x + 28.0 - roundf(14.0 * (t - 0.85)), y - 1.0, 1.0 + roundf(28.0 * (t - 0.85)), 1), WATER[2] * dim)

## 满缸又接了一滴，过去 u 秒：缸沿一亮，三道水顺着缸肚子淌下来，摊开一条
static func over(on: CanvasItem, x: float, y: float, u: float, dim: Color = Color.WHITE, lip: float = 0.0) -> void:
	if u >= OVER: return
	if u < 0.12: on.draw_rect(Rect2(x + 6.0, y - 40.0 + lip, 22, 1), WATER[2] * dim)
	for q: Array in [[6.0, 0.0, 2.0], [13.0, 0.08, 1.0], [22.0, 0.04, 2.0]]:
		var s: float = maxf(u - float(q[1]), 0.0)
		var head: float = minf(2.0 + 30.0 * s + 90.0 * s * s, 40.0)
		var tail: float = clampf(2.0 + 90.0 * (s - 0.4), 2.0, 40.0)
		for j: int in range(int(maxf(tail, lip)), int(head)):
			var side: float = signf(float(q[0]) - 16.0) * roundf(3.0 * sin(PI * j / 40.0))      # 贴着缸肚子鼓出去一点
			on.draw_rect(Rect2(x + float(q[0]) + side, y - 40.0 + j, float(q[2]), 1), (WATER[2] if j > int(head) - 4 else WATER[1]) * dim)
	if u > 0.45:
		var w: float = 8.0 + 26.0 * minf((u - 0.45) / 0.35, 1.0)
		on.draw_rect(Rect2(x + 16.0 - roundf(w / 2.0), y - 1.0, roundf(w), 1), Color(WATER[1] * dim, clampf((OVER - u) / 0.3, 0.0, 1.0)))
