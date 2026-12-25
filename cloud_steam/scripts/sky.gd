extends RefCounted
## 砂岩星球的天：镇上是一条尘河，土坑到赶集路起沙，集市是高台。图和数是 sand-far 的（云/art/sand_town/背景/天/说明.md），
## tools/jing_make.py 收成 data/sky.json。这里只管三件事：每层走到哪、太阳在屏幕上哪儿、影子这会儿浓不浓。
## at = 镜头左上角，「槐树下」坐标；暗渠地上用它自己房间的坐标，deep = true。night = 几成傍晚，0～1。
## backdrop.gd 拿它摆图，sun.gd 拿它问太阳，小场地（sun_test.gd）也用，所以三边对得上。

const DATA := "res://data/sky.json"
const SHADER := preload("res://scripts/sky.gdshader")
const FROM := Vector2(-2060, 181)
const BIG_DROP := 70.0             # 傍晚沙里那团大光往下掉几格，落到地平线

static var _book := {}

var pics := {}                       # 层名 → Sprite2D

static func book() -> Dictionary:
	if _book.is_empty(): _book = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	return _book

static func walk(deep: bool) -> Dictionary:
	return book()["走法"]["暗渠地上" if deep else "地上"]

## 折线 [[x, 值], …] 在 x 处是多少，两头照头尾算
static func along(line: Array, x: float) -> float:
	if x <= line[0][0]: return line[0][1]
	for i in range(1, line.size()): if x <= line[i][0]: return lerpf(line[i - 1][1], line[i][1], (x - line[i - 1][0]) / (line[i][0] - line[i - 1][0]))
	return line[-1][1]

## 同上，两头照着头一段、末一段的斜度接着走。沙墙用它：从坡后面自己升起来、落下去，不会到了头一下子有、一下子没
static func beyond(line: Array, x: float) -> float:
	var p: Array = line[0] if x < line[0][0] else line[-2]
	var q: Array = line[1] if x < line[0][0] else line[-1]
	return along(line, x) if x >= line[0][0] and x <= line[-1][0] else p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0])

## 远景的镜头要往下补几像素：集市的街往上爬了一截，远处的山不跟着沉下去。x = 镜头左边
static func rise(x: float, deep: bool) -> float:
	return along(walk(deep)["抬"], x) if walk(deep).has("抬") else 0.0

static func _part(way: Dictionary, x: float) -> Dictionary:
	for s in way["段"]: if x < s["到"]: return s
	return way["段"][-1]

## 傍晚的太阳在这儿还要多沉几像素，坐到地平线上（sand-far）。50 那一头是顶：镜头很高的时候天的顶边会露出来，少沉一点
static func sink(at: Vector2, deep: bool) -> float:
	var way := walk(deep)
	return minf(along(way["傍晚沉"], at.x), 50.0 + roundf((at.y - FROM.y) * 0.06)) if way.has("傍晚沉") else 0.0

## 画着的太阳，圆心在屏幕上哪儿
static func sun(at: Vector2, deep: bool, night: float) -> Vector2:
	var s := _part(walk(deep), at.x)
	var v: Array = book()["图"]["天"]["速"]
	return Vector2(s["日"][0] - roundf((at.x - s["起"]) * v[0]), s["日"][1] + roundf((float(book()["傍晚下移"]) + sink(at, deep) * smoothstep(0.62, 1.0, night)) * night) - roundf((at.y - FROM.y) * v[1]))

## 光从哪边来（影子、亮边照它）。平时就是太阳；整屏是沙的时候跟着沙里那团大光走，太阳换位置那一下（134 → 331）影子就不跳
static func light(at: Vector2, deep: bool, night: float) -> Vector2:
	var s := sun(at, deep, night)
	var k := soft(at.x, deep)
	return s if k <= 0.0 else s.lerp(_big(at, walk(deep), night), k)

## 沙里那团大光有几成
static func soft(x: float, deep: bool) -> float:
	return along(walk(deep)["大光"], x) if walk(deep).has("大光") else 0.0

static func _big(at: Vector2, way: Dictionary, low: float) -> Vector2:
	return Vector2(along(way["光三位"], at.x), 84.0 + roundf(BIG_DROP * low) - roundf((at.y - FROM.y) * 0.06))

## 地上的长影子有几成：漫天沙的时候淡掉
static func shadow(x: float, deep: bool) -> float:
	return along(walk(deep)["影浓"], x)

# ---------------------------------------------------------------- 摆图
func add(n: String, s: Sprite2D) -> void:
	pics[n] = s
	s.flip_h = book()["图"][n].get("翻", false)
	s.material = ShaderMaterial.new()
	s.material.shader = SHADER
	var c: Array = book()["光_傍晚乘"]
	s.material.set_shader_parameter("glow_dusk", Vector3(c[0], c[1], c[2]))

## 傍晚那张、散的次序、沙影、沙光。读好了才来
func dress(n: String, key: String, tex: Texture2D) -> void:
	pics[n].material.set_shader_parameter(key, tex)

## cam = 镜头左上角的世界坐标
## night = 天的图几成傍晚，low = 太阳往下掉了几成，wash = 乘什么（早上、下午的天色）
func sync(cam: Vector2, at: Vector2, deep: bool, night: float, low := -1.0, wash := Color.WHITE) -> void:
	if low < 0.0: low = night
	var way := walk(deep)
	for n in pics:
		var q: Dictionary = book()["图"][n]
		var s: Sprite2D = pics[n]
		s.visible = _here(n, q, way, at.x, deep)
		if not s.visible: continue
		var up: float = q["上"]
		var down := 0.0
		if q.has("下移"): down = (float(q["下移"]) + sink(at, deep) * smoothstep(0.62, 1.0, low)) * low
		elif n == "沙墙": down = beyond(way["沙高"], at.x)
		elif n == "近沙": down = beyond(way["近沙高"], at.x)
		s.position = cam + Vector2(-roundf((at.x - q["起"]) * q["速"][0]), roundf(down) - up - roundf((at.y - FROM.y) * q["速"][1]))
		if s.position.y - cam.y >= 270.0:          # 整片还在屏幕底下
			s.visible = false
			continue
		s.material.set_shader_parameter("night", night)
		s.self_modulate = wash
		if n == "尘河":
			var k := along(way["散"], at.x)
			s.material.set_shader_parameter("gone", k * 225.0 / 255.0 if k > 0.0 else -1.0)
		elif n == "沙墙": _glow(s, s.position - cam, way, at, deep, night, low)

func _here(n: String, q: Dictionary, way: Dictionary, x: float, deep: bool) -> bool:
	if deep and q.has("只在") or x < q.get("从", -INF) or not deep and x >= q.get("地上到", INF): return false
	if n == "尘河": return along(way["散"], x) < 1.0
	return true

## 沙后头两座高台的影子，和埋在沙里的太阳。put = 沙墙的左上角在屏幕上哪儿
func _glow(s: Sprite2D, put: Vector2, way: Dictionary, at: Vector2, deep: bool, night: float, low: float) -> void:
	var m: ShaderMaterial = s.material
	var dark := along(way["影子"], at.x) if way.has("影子") else 0.0
	m.set_shader_parameter("shade_k", dark * lerpf(1.0, float(book()["沙影"]["傍晚乘"]), night))
	if dark > 0.0:                       # 位置和「高台」那层一样，左边多画了几格。沙落下去，露出来的正好是它们
		var q: Dictionary = book()["图"]["高台"]
		m.set_shader_parameter("shade_at", Vector2(-roundf((at.x - q["起"]) * q["速"][0]) - float(book()["沙影"]["左多"]), -float(q["上"]) - roundf((at.y - FROM.y) * q["速"][1])) - put)
	var disc := sun(at, deep, low)
	var top: Array = book()["沙顶"]
	var deepness: float = disc.y - put.y - float(book()["图"]["沙墙"]["上"]) - top[clampi(int(disc.x - put.x), 0, top.size() - 1)]      # 太阳在沙顶下面多深
	var big := _big(at, way, low) if soft(at.x, deep) > 0.0 else disc
	for i in 3:
		var g: Dictionary = book()["沙光"][i]
		var u := soft(at.x, deep)
		var k := u if i == 2 else 0.0 if deepness <= -30.0 else along(book()["沙光按深"][g["图"]], deepness)
		var mid := big if i == 2 and k > 0.0 else disc
		if i == 0:                       # 最紧那团傍晚跟着大光走，地平线上看得出太阳在哪
			k = maxf(k, u * night)
			mid = disc.lerp(big, u * night)
		m.set_shader_parameter("glow%d_k" % (i + 1), k)
		if k > 0.0: m.set_shader_parameter("glow%d_at" % (i + 1), (mid - Vector2(g["宽"], g["高"]) * 0.5).round() - put)
