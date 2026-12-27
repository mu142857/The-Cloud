extends Node
## 她走路、爬梯子的声音：软触手拍地，轻、闷。六条触手轮着落，个个都响就成了一串，所以照脚印那样隔开：走出一截才响一下，正好响在某条触手落地的那一刻。
## 数 → data/footstep.json（多响就改「大小」那一个数）。声音 → tools/step_sfx.py 合的 step_<沙|土|石|湿|木><几>.wav。脚下是哪种 → underfoot.gd 的 stuff()。
## underfoot.gd 建。变成东西、被带着走、泡在水里的时候触手不报落地，自然就不响。爬梯子：触手搭上横档，轻轻一下（climb）。

const DATA := "res://planets/data/footstep.json"
const VOICES := 4

var r: Dictionary
var played := 0                      # 响过几下，去测试时看
var _pics := {}                      # 哪种 → 几个声音
var _voices: Array[AudioStreamPlayer] = []
var _last := {}                      # 哪种 → 上回用的第几个：不连着用同一个
var _x := INF                        # 上回响的时候在哪
var _y := INF                        # 爬梯子上回响的时候多高
var _t := 9.0                        # 过了几秒
var _land := 9.0

func _ready() -> void:
	name = "脚步声"
	r = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	if DisplayServer.get_name() == "headless": return
	for i in VOICES:
		var a := AudioStreamPlayer.new()
		add_child(a)
		_voices.append(a)

func _physics_process(dt: float) -> void:
	_t += dt
	_land += dt

## 一条触手落地了。x 她在哪，fast 走得多快（像素每秒）
func step(kind: String, x: float, fast: float) -> void:
	if kind == "" or _t < float(r["最快"]) or _land < 0.18: return
	if _t < 0.6 and absf(x - _x) < float(r["隔"]): return      # 站了一会儿再走，头一下马上就响
	if _t >= 0.6 and absf(x - _x) < 6.0: return                 # 站着换脚，不响
	var k := clampf(fast / 150.0, 0.0, 1.5)
	_x = x
	_t = 0.0
	_say(kind, lerpf(float(r["慢走"]), 0.0, k) if k < 1.0 else lerpf(0.0, float(r["快跑"]), (k - 1.0) * 2.0), 1.0)

## 爬梯子：一条触手搭上横档了。y 她在哪么高
func climb(kind: String, y: float) -> void:
	if _t < float(r["爬最快"]) or absf(y - _y) < float(r["爬隔"]): return
	_y = y
	_t = 0.0
	_say(kind, float(r["爬"]), 1.08)

## 落地。hard 0～1
func land(kind: String, x: float, hard: float) -> void:
	if kind == "" or _land < 0.15: return
	_land = 0.0
	_x = x
	_t = 0.0
	_say(kind, lerpf(float(r["落地"][0]), float(r["落地"][1]), clampf(hard, 0.0, 1.0)), lerpf(1.0, float(r["低"]), clampf(hard * 1.5, 0.0, 1.0)))

func _say(kind: String, more: float, pitch: float) -> void:
	played += 1
	if _voices.is_empty(): return
	if not _pics.has(kind):
		_pics[kind] = []
		for i in int(r["几个"]):
			var path := "res://planets/audio/sfx/step_%s%d.wav" % [kind, i]
			if ResourceLoader.exists(path): _pics[kind].append(load(path))
	var some: Array = _pics[kind]
	if some.is_empty(): return
	var i := randi() % some.size()
	if some.size() > 1 and i == int(_last.get(kind, -1)): i = (i + 1) % some.size()
	_last[kind] = i
	var free := _voices[0]                # 都在响就顶掉最早的那个
	for a in _voices: if not a.playing: free = a
	_voices.erase(free)
	_voices.append(free)
	free.stream = some[i]
	free.volume_db = float(r["大小"]) + float(r["各种"].get(kind, 0.0)) + more + randf_range(-1.5, 0.5)
	free.pitch_scale = pitch * randf_range(0.94, 1.06)
	free.play()
