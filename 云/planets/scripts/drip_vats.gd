extends Node2D
## 淘渠人家门口两口缸，都接着滴水：满的那口闷闷一声，水漫下来，墙上的小耳朵不理；空的那口「当」，离得最近那只小耳朵转过头来。
## 往后在凉沟要拿一口空缸把大耳朵引下来（big_ear.gd），这儿先看一眼。只看只听，不能推也不能拔。
## 数 → data/ears.json 的 vats。图 → art/newlook/ears/滴水的缸.png（tools/drip_vats_make.py）。ears.gd 建，挂在它底下，坐标是镇坐标。

const PIC := "res://planets/art/newlook/ears/滴水的缸.png"
const DRAW := preload("res://planets/scripts/vat_water.gd")
const DIM := Color(0.68, 0.64, 0.66)      # 地底下，水没那么亮

var ears: Node2D
var spec: Dictionary
var _pic: Texture2D
var _n: Array[int] = [0, 0]              # 满的、空的各滴了几滴
var _since: Array[float] = [9.0, 9.0]    # 上一滴打到，过去几秒

func build(e: Node2D) -> void:
	ears = e
	spec = e.all.vats
	name = "DripVats"
	_pic = load(PIC)
	for k: int in 2: _n[k] = floori(_at(k))

func _vat(k: int) -> Array:              # [x, 从多高掉下来, 缸沿, 晚几秒]
	return spec[["full", "empty"][k]]

static func _fall(h: float) -> float:
	return sqrt(2.0 * h / 700.0)

## 第几滴打到了，小数是到下一滴走了几成
func _at(k: int) -> float:
	var q: Array = _vat(k)
	return (ears.main.clock - float(q[3])) / float(spec.every)

func _physics_process(dt: float) -> void:
	for k: int in 2:
		_since[k] += dt
		var n: int = floori(_at(k))
		if n == _n[k]: continue
		_n[k] = n
		_since[k] = 0.0
		if not ears.visible: continue
		if k == 0: _voice("lift_drip", -6.0, 0.72)
		else:
			_voice("clay_bell", 0.0, 1.0)
			ears.rung(float(_vat(k)[0]))

func _voice(n: String, more: float, pitch: float) -> void:
	var path: String = "res://planets/audio/sfx/%s.wav" % n
	var d: float = (ears.main.player.position - ears.home).distance_to(Vector2(float(_vat(1)[0]), float(spec.y)))
	if DisplayServer.get_name() == "headless" or d > float(spec.far) or not ResourceLoader.exists(path): return
	var a: AudioStreamPlayer = AudioStreamPlayer.new()
	a.stream = load(path)
	a.pitch_scale = pitch
	a.volume_db = lerpf(float(spec.db), float(spec.faint), d / float(spec.far)) + more
	a.finished.connect(a.queue_free)
	add_child(a)
	a.play()

func _process(_dt: float) -> void:
	if ears.visible: queue_redraw()

func _draw() -> void:
	var y: float = float(spec.y)
	for k: int in 2:
		var q: Array = _vat(k)
		var x: float = float(q[0]) - 17.0
		draw_texture_rect_region(_pic, Rect2(x, y - 40.0, 34, 40), Rect2(34 * (int(ears.main.clock * 3.0) % 2 if k == 0 else 2), 0, 34, 40))
		if k == 0:
			DRAW.seep(self, x, y, ears.main.clock, DIM)
			DRAW.over(self, x, y, _since[0], DIM, 3.0)
		_drop(float(q[0]), float(q[1]), float(q[2]), (1.0 - fposmod(_at(k), 1.0)) * float(spec.every), _since[k])

## left 秒以后打到：先在上头鼓着，再掉；打到以后溅两点
func _drop(x: float, top: float, rim: float, left: float, since: float) -> void:
	var fall: float = _fall(rim - top)
	if left < fall:
		var t: float = fall - left
		draw_rect(Rect2(x, roundf(top + 350.0 * t * t), 1, 2 if t < 0.12 else 4), DRAW.WATER[2] * Color(0.9, 0.84, 0.86))
	elif left < fall + 0.8: draw_rect(Rect2(x, top, 1, 1 if left > fall + 0.4 else 2), DRAW.WATER[1] * Color(0.9, 0.84, 0.86))
	if since > 0.3: return
	for s: float in [-1.0, 1.0]: draw_rect(Rect2(x + roundf(s * (1.0 + 16.0 * since)), roundf(rim - 2.0 - 30.0 * since + 130.0 * since * since), 1, 1), DRAW.WATER[2] * Color(0.9, 0.84, 0.86))
