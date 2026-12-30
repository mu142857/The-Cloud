extends Node
## 商业城的声音：雨一直在，进了地下闷下去；喷泉按远近；电梯走的时候响。都是慢慢淡进淡出。
const RAIN := preload("res://audio/sfx/rain_loop.wav")
const WATER := preload("res://planets/audio/sfx/amb_water.wav")
const MURMUR := preload("res://planets/audio/sfx/amb_crowd.wav")
const WHEEL := preload("res://planets/audio/sfx/lift_wheel.wav")
const STOP := preload("res://planets/audio/sfx/lift_stop.wav")
const GATE := preload("res://planets/audio/sfx/wire_scrape.wav")
const FOUNTAIN := Vector2(2400, 1120)
var main: Node
var _loops := {}                            # 名字 → {p, now 现在几成, full 全响多少分贝, sec 几秒淡过来}
var _once: AudioStreamPlayer
var hush := false                           # 要离开这座城了：全都快快淡下去
var _was_moving := false
var _was_open := false

func build(m: Node) -> void:
	name = "声音"
	main = m
	for q: Array in [["雨", RAIN, -17.0, 2.0], ["喷泉", WATER, -8.0, 1.2], ["人声", MURMUR, -26.0, 2.0], ["电梯", WHEEL, -20.0, 0.25]]:
		var p := AudioStreamPlayer.new()
		p.stream = q[1]
		p.volume_db = -80.0
		add_child(p)
		p.finished.connect(p.play.bind(0.0))
		p.play()
		_loops[q[0]] = {"p": p, "now": 0.0, "full": q[2], "sec": q[3]}
	_once = AudioStreamPlayer.new()
	add_child(_once)
	_was_open = main.flag("mall_lift")

func _process(dt: float) -> void:
	var at: Vector2 = main.player.position
	var under := smoothstep(1610.0, 1700.0, at.y)          # 地铁厅全在地下；崖脚从拱廊往里走，雨声也闷下去
	if at.y > 1440.0: under = maxf(under, smoothstep(920.0, 1080.0, at.x))
	_turn("雨", lerpf(1.0, 0.28, under), dt)
	_turn("喷泉", clampf(1.0 - Vector2((at.x - FOUNTAIN.x) / 900.0, (at.y - FOUNTAIN.y) / 520.0).length(), 0.0, 1.0), dt)
	_turn("人声", (0.9 if at.y > 900.0 else 0.4) if at.x > 640.0 else 0.35, dt)
	var moving: bool = main.lifts.any(func(l): return l.moving and absf(l.position.x - at.x) < 420.0)
	_turn("电梯", 1.0 if moving else 0.0, dt)
	if _was_moving and not moving: _hit(STOP, -18.0)
	_was_moving = moving
	var open: bool = main.flag("mall_lift")
	if open and not _was_open: _hit(GATE, -12.0)
	_was_open = open

func _turn(n: String, want: float, dt: float) -> void:
	var q: Dictionary = _loops[n]
	q.now = move_toward(q.now, 0.0 if hush else want, dt / (0.4 if hush else q.sec))
	q.p.volume_db = q.full + linear_to_db(maxf(sin(q.now * PI / 2.0), 0.0001))

func _hit(s: AudioStream, db: float) -> void:
	_once.stream = s
	_once.volume_db = db
	_once.play()
