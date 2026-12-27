extends RefCounted
## 整颗星球就这一阵风，往右吹。数在 data/wind.json。草、叶子、布、旗子、她的大衣、贴地的沙、草籽、飞絮都问这里，别各写各的。
## x 一律是世界坐标：用自己那一块里的坐标来问，块和块就不是一阵风了。
## 看图用的同一套算法在 云/tools/sand_town/街影/风.py，改了这里那边也要改。

static var now := 0.0                # 游戏走到第几秒，air.gd 每帧写。拿不到 main 的（沙、飞絮）用它
static var still := 1.0              # 风还剩几成：飞碟快来了是 0。也是 air.gd 写
static var dawn := 0.0               # 早上几成，air.gd 写。早上风小
static var speed := 95.0
static var every := 6.5
static var wait := 3.0
static var long := 3.2
static var small := 0.6
static var early := 0.45
static var push := 0.8
static var swing := 0.6
static var rest := 1.6
static var calm := 0.2
static var drift := Vector3(0.7, 2.0, 0.3)
static var fluff := 26.0
static var smoke := Vector2(0.3, 0.5)

static func _static_init() -> void:
	var q: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://planets/data/wind.json"))
	speed = float(q["快"])
	every = float(q["隔"])
	wait = float(q["晚"])
	long = float(q["长"])
	small = float(q["小阵"])
	early = float(q["早上"])
	push = float(q["布"]["推"])
	swing = float(q["布"]["荡"])
	rest = float(q["布"]["停"])
	calm = float(q["布"]["平时"])
	drift = Vector3(float(q["沙"]["平时"]), float(q["沙"]["阵"]), float(q["沙"]["浓"]))
	fluff = float(q["絮"])
	smoke = Vector2(float(q["烟"]["歪"]), float(q["烟"]["晚"]))

## 第 k 阵有多不一样，0～1：来得多晚、多大都看它
static func _odd(k: float) -> float:
	var h := absf(sin(k * 78.233 + 1.3)) * 43758.5
	return h - floorf(h)

static func _size(k: float) -> float:
	return (0.55 + 0.45 * _odd(k)) * (1.0 if fposmod(k, 2.0) == 0.0 else small) * lerpf(1.0, early, dawn)

## 这会儿 x 那儿的一阵风多大，0～1。没在刮就是 0
static func gust(clock: float, x: float) -> float:
	var u := clock - x / speed + 50.0
	var k := floorf(u / every)
	var at := (u - k * every - _odd(k) * wait) / long
	if at <= 0.0 or at >= 1.0: return 0.0
	var s := sin(at * PI)
	return s * s * _size(k)

## 草、叶子、大衣：往右为正，1 = 一阵大的。没风时也轻轻来回晃一点
static func at(clock: float, x: float) -> float:
	var u := clock - x / speed + 50.0
	return 0.13 * sin(u * 1.6 + x * 0.043) + 0.07 * sin(u * 2.9 + x * 0.11) + gust(clock, x) * (0.85 + 0.2 * sin(u * 8.0 + x * 0.2))

## 沙、草籽往右走的快慢是平常的几倍
static func rush(x: float) -> float:
	return drift.x + drift.y * gust(now, x) * still

## 烟：每高一格往右歪几格。口子不动，越高歪得越多
static func lean(clock: float, x: float) -> float:
	return smoke.x * gust(clock - smoke.y, x) * still

## 布和吊着的：被推着往右歪，自己再荡几下停住。u = 秒 - x / speed + 50 - 这一件晚多少。只有大的那一阵推得动，
## big = 最前面那层的：大的那一阵多推 big 倍，小的那一阵也动
static func cloth(u: float, period: float, big := 0.0) -> float:
	var hum := calm * sin(TAU * u / (period * 1.7))
	if big <= 0.0: return clampf(_puff(u, floorf(u / (every * 2.0)) * 2.0, period) + hum, -1.1, 1.1)
	var last := floorf(u / every)
	for k: float in [last, last - 1.0]: hum += _puff(u, k, period) * (1.0 + big if fposmod(k, 2.0) == 0.0 else 1.0)      # 前一阵的尾巴还没停就接着算，不会跳
	return clampf(hum, -1.1 * (1.0 + big), 1.1 * (1.0 + big))

static func _puff(u: float, k: float, period: float) -> float:
	var s := u - k * every - _odd(k) * wait
	if s <= 0.0: return 0.0
	var p := sin(s * PI / long)
	p = p * p if s < long else 0.0
	return _size(k) * (push * p + swing * smoothstep(0.0, 0.8, s) * exp(-maxf(s - 2.0, 0.0) / rest) * sin(TAU * s / period))
