extends Node2D
## 细雨：只加一点亮，偏一点红，别把石头冲绿。雨丝在世界里落，走动时不跟着屏幕；头顶有板的地方下不到（dry），落到湿地上溅一下。
const DROPS := 46
const SPAN := Vector2(520, 300)
const LIGHT := Color8(18, 15, 17)
const SPLASH := Color8(40, 34, 36)
var dry: Array = []
var wet: Array = []
var origin := Vector2.ZERO
var clock := 0.0

func build(facts: Dictionary) -> void:
	name = "雨"
	dry = facts.dry
	wet = facts.wet
	var m := CanvasItemMaterial.new()
	m.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	material = m

func sync(o: Vector2, t: float) -> void:
	origin = o
	clock = t
	queue_redraw()

## 这一列雨下到多高为止
func roof(x: float) -> float:
	for q: Array in dry: if x >= q[0] and x < q[1]: return q[2]
	for q: Array in wet: if x >= q[0] and x < q[1]: return q[2] + 10.0
	return 1200.0

func _draw() -> void:
	for i in DROPS:
		var v := 250.0 + i % 5 * 30.0
		var x := origin.x - 20.0 + fposmod(i * 97.0 - clock * v * 0.3 - origin.x, SPAN.x)
		var y := origin.y - 20.0 + fposmod(i * 61.0 + clock * v - origin.y, SPAN.y)
		var stop := roof(x)
		var n := 7 + i % 4
		for k in range(0, n, 3):
			var from := y + k
			var h := minf(minf(3.0, n - k), stop - from)
			if h > 0.0: draw_rect(Rect2(roundf(x) - k / 3, roundf(from), 1, roundf(h)), LIGHT)
	for q: Array in wet:
		if q[2] < origin.y - 20.0 or q[2] > origin.y + 270.0 or q[1] < origin.x or q[0] > origin.x + 480.0: continue
		for i in 9:
			var beat := clock * 2.4 + i * 0.37
			var seed_at := hash(Vector3i(int(beat), i, int(q[2])))
			var x: float = origin.x + seed_at % 480
			if x < q[0] + 4.0 or x > q[1] - 4.0 or roof(x) < q[2]: continue
			var y: float = q[2] + 4.0 + (seed_at / 480) % maxi(3, int(q[3]) - 6)
			var f := fposmod(beat, 1.0)
			if f < 0.22: draw_rect(Rect2(x, y - 2, 2, 2), SPLASH)
			elif f < 0.45: draw_rect(Rect2(x - 2, y, 6, 1), SPLASH)
