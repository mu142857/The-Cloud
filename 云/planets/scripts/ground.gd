extends RefCounted
## 脚下画出来的地面到底在哪。area.gd 的路是直线，图上是台阶、瓦脊、石头，差几个像素；data/ground.json 里记着每一列差多少
## （tools/ground_make.py 从图里量的）。章鱼的触手、影子、肚子底下映的土色都从这里问。坐标全是世界坐标。

const FILES := ["res://planets/data/ground.json", "res://planets/data/ground_new.json"]      # 后一份是新样子（main.newlook）的地面
static var _tables := [{}, {}]
static var _tints := {}                  # "#a1b2c3" → Color

static func table(area: Node2D) -> Dictionary:
	var i := int(area.main.newlook)
	if _tables[i].is_empty() and FileAccess.file_exists(FILES[i]): _tables[i] = JSON.parse_string(FileAccess.get_file_as_string(FILES[i])).paths
	return _tables[i]

static func _of(area: Node2D, idx: int) -> Dictionary:
	return table(area).get(str(area.floor_paths[idx].get("uid", "")), {}) if idx >= 0 else {}

static func _left(area: Node2D, idx: int) -> float:
	var b := int(area.floor_paths[idx].get("block", -1))
	return area.book.blocks[b].rect.position.x if b >= 0 and area.stream else 0.0

## 第 idx 条路在 x 这一列，画出来的地面比路低几像素
static func bump(area: Node2D, idx: int, x: int) -> int:
	var t := _of(area, idx)
	if t.is_empty(): return 0
	var i := x - int(_left(area, idx)) - int(t.x)
	return int(t.d[i]) if i >= 0 and i < t.d.size() else 0

## 这里的地是什么颜色；没量过返回透明
static func tint(area: Node2D, idx: int, x: int) -> Color:
	var t := _of(area, idx)
	if t.is_empty(): return Color.TRANSPARENT
	var i := (x - int(_left(area, idx)) - int(t.x)) >> 3
	var c: String = t.c[i] if i >= 0 and i < t.c.size() else ""
	if c == "": return Color.TRANSPARENT
	if not _tints.has(c): _tints[c] = Color(c)
	return _tints[c]

## 这一列的地面是不是被前面的东西挡住了（从棚子后面穿过去的台阶）
static func hidden(area: Node2D, idx: int, x: int) -> bool:
	var t := _of(area, idx)
	if not t.has("h"): return false
	var i := x - int(_left(area, idx))
	return i >= int(t.h[0]) and i <= int(t.h[1])

## x 这一列、离 near 最近的那条开着的路：(y, 第几条)；差过 gap 就没有，返回 (INF, -1)。和脚下同一条的优先
static func _step(area: Node2D, x: int, near: float, idx: int, gap: float) -> Vector2:
	var best := Vector2(INF, -1)
	if x < 0 or x >= area._columns.size(): return best
	for c: Vector2 in area.column(x):
		if absf(c.x - near) > gap: continue
		if int(c.y) == idx: return c
		if absf(c.x - near) < absf(best.x - near) and area.is_open(area.floor_paths[int(c.y)]): best = c
	return best

## 从 feet 站的那条路 idx 往两边各看 half 列，每列画出来的地面在哪（世界 y）。悬空的地方是 INF
static func line(area: Node2D, feet: Vector2, idx: int, half: int) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	out.resize(half * 2 + 1)
	out.fill(INF)
	var x0 := roundi(feet.x)
	var mid := _step(area, x0, feet.y, idx, 8.0)
	if mid.y < 0: mid = Vector2(feet.y, idx)
	out[half] = roundf(mid.x) + bump(area, int(mid.y), x0)
	for way in [-1, 1]:
		var at := mid
		var last := out[half]
		for k in range(1, half + 1):
			var x: int = x0 + way * k
			var next := _step(area, x, at.x, int(at.y), 6.0)
			if next.y < 0:                   # 没路了：看这条路的头外面还能踩几像素
				var t := _of(area, int(at.y))
				var spare := int(t.e[0 if way < 0 else 1]) if not t.is_empty() else -1
				for j in range(k, half + 1):
					if spare >= 0 and j - k >= spare: break
					out[half + way * j] = last
				break
			at = next
			last = roundf(at.x) + bump(area, int(at.y), x)
			out[half + way * k] = last
	return out
