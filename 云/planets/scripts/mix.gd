extends Node
## 几十样声音放在一起，谁让谁：玩法要听的（铃、大喝水的吼声、飞碟的嗡声……）永远在最上面，它们响的时候别的都轻一点；太响的一下子的声音压一点；同一个声音半秒里最多叠两回。
## 不用改别的脚本：谁新建了放声音的节点，这里接过来，别的都走「别的声」这条总线。数 → data/mix.json。算过哪几处 → tools/mix_check.py，一样的算法。
## room_sound.gd 建，挂在 main 底下，换区域它还在。只管砂岩星球。底声不归这儿，它自己会让（ambience.gd）。

const RULES := "res://planets/data/mix.json"
const TOP := "要听的声"
const REST := "别的声"
const MUTE := "不出声"

static var book := {}
static var on := false               # 在不在砂岩星球
static var said := {}                # 哪个声音 → 最近几回从第几秒开始

var main: Node
var _top: Array = []                 # 要听的那几样，正挂着的：[节点, 名字]
var _area: Node                      # 上一帧在哪块。换了就把新挂上来的再收一遍
var _low := 0.0                      # 别的这会儿轻了几分贝

func _ready() -> void:
	name = "合奏"
	book = JSON.parse_string(FileAccess.get_file_as_string(RULES))
	for b: String in [TOP, REST, MUTE]:
		if AudioServer.get_bus_index(b) >= 0: continue
		AudioServer.add_bus()
		AudioServer.set_bus_name(AudioServer.bus_count - 1, b)
	AudioServer.set_bus_mute(AudioServer.get_bus_index(MUTE), true)
	get_tree().node_added.connect(_came)

func _exit_tree() -> void:
	on = false                       # 没有它了，fits() 就不拦
	said = {}
	var i := AudioServer.get_bus_index(REST)
	if i >= 0: AudioServer.set_bus_volume_db(i, 0.0)

## 这个声音还放不放：半秒里已经起了两回就不放了。touch.gd 的喇叭是轮着用的，它自己来问
static func fits(n: String) -> bool:
	if not on or book["要听的"].has(n) or book["不限"].has(n): return true
	var t: float = Time.get_ticks_msec() / 1000.0
	var near: Array = []
	for q: float in said.get(n, []): if t - q < float(book["窗"]): near.append(q)
	said[n] = near
	if near.size() >= int(book["叠"]): return false
	near.append(t)
	return true

func _came(n: Node) -> void:
	if on and (n is AudioStreamPlayer or n is AudioStreamPlayer2D): _take(n, true)

func _moved() -> void:
	_area = main.area
	on = is_instance_valid(_area) and str(main.planet_of.get(_area.id, "")) == "sand"
	if not on: return
	for k: String in ["AudioStreamPlayer", "AudioStreamPlayer2D"]:
		for a: Node in get_tree().root.find_children("*", k, true, false): _take(a, false)

## fresh = 刚建出来，马上要响。各处都是先写好声音和大小再挂上来，所以这时候加减来得及
func _take(a: Node, fresh: bool) -> void:
	if a.bus != &"Master": return                 # 底声有自己的总线
	var s: AudioStream = a.stream
	var n: String = s.resource_path.get_file().get_basename() if s != null else ""
	if book["要听的"].has(n):
		a.bus = TOP
		_top.append([a, n])
		return
	a.bus = REST
	if not fresh or n == "": return
	a.volume_db += float(book["加减"].get(n, 0.0))
	if a.volume_db > -60.0 and not n.begins_with("step_") and not n.begins_with("drum_") and not fits(n): a.bus = MUTE      # -80 的是一直转着、等着慢慢起来的，不算

func _process(dt: float) -> void:
	if main.area != _area: _moved()
	var to := 0.0
	for i in range(_top.size() - 1, -1, -1):
		if not is_instance_valid(_top[i][0]):
			_top.remove_at(i)
			continue
		var a: Node = _top[i][0]
		if not a.playing: continue
		var q: Dictionary = book["要听的"][_top[i][1]]
		if float(q["秒"]) > 0.0 and a.get_playback_position() > float(q["秒"]): continue
		to = minf(to, float(q["让"]) * clampf((a.volume_db - float(q["从"])) / (float(q["到"]) - float(q["从"])), 0.0, 1.0))
	_low = move_toward(_low, to, dt * (90.0 if to < _low else 12.0))      # 让得快，回来慢，听不出一抽一抽
	var b := AudioServer.get_bus_index(REST)
	if b >= 0: AudioServer.set_bus_volume_db(b, _low)
