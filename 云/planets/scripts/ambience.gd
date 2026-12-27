extends Node
## 砂岩星球的底声：风、集市的人声、渠水、泉水、窑火、虫子、树叶、地道里的空气。一直转着的几条，走到哪儿各有多响按位置算，全都慢慢起、慢慢收，叠着换，没有硬切。
## 风、高处的风、树叶的文件是平的，一阵一阵按 wind.gd 那阵风调大小，和草、布一起起落。
## 进屋、下地道：外头的声音过一道收高音的，闷下去、轻一点，不断；井口底下还漏一点下来。早中晚轻重不一样。
## 在哪儿听得见什么、多响 → data/ambience.json。声音 → tools/ambience_sfx.py 合的。全图走一遍、画声音地图 → tools/ambience_check.py，算法照抄 heard()，改一边要改另一边。
## room_sound.gd 建，挂在 main 底下，换区域它还在。要让的三样：飞碟的嗡声（air.press）、大喝水的吼声（law.ears）、铃（底声本来就比它轻）。

const WIND := preload("res://planets/scripts/wind.gd")
const DATA := "res://planets/data/ambience.json"
const PARTS := ["morning", "noon", "afternoon", "evening"]
const BUS := ["底声外", "底声里"]
const EVERY := 0.1

var main: Node
var r: Dictionary
var want := {}                       # 哪条 → 该几成（没算飞碟和吼声）
var now := {}                        # 哪条 → 这会儿几成
var shut := 0.0                      # 外头的声音闷了几成
var _to := 0.0
var _in := 0.0                       # 屋里几成
var _in_to := 0.0
var _hush := 1.0                     # 让飞碟、让吼声，剩几成
var _gust := 0.0                     # 她站的地方这会儿那阵风多大，0～1
var _part := [0.0, 0.0, 0.0, 0.0]    # 早中晚各占几成
var _at := Vector2.INF               # 听的地方。进了「没人叫你去」的小洞，还算在洞口
var _hole := false
var _tick := 9.0
var _nodes := {}
var _pass: Array[AudioEffectLowPassFilter] = []

func _ready() -> void:
	name = "底声"
	r = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	for n: String in r["声"]: now[n] = 0.0
	for b: String in BUS:
		var i := AudioServer.get_bus_index(b)
		if i < 0:
			AudioServer.add_bus()
			i = AudioServer.bus_count - 1
			AudioServer.set_bus_name(i, b)
			AudioServer.add_bus_effect(i, AudioEffectLowPassFilter.new())
		_pass.append(AudioServer.get_bus_effect(i, 0))

## 离框多远还剩几成。side = 出了框左右、上下各走多少像素没有
static func near(p: Vector2, box: Array, side: Array) -> float:
	var dx := maxf(maxf(float(box[0]) - p.x, p.x - float(box[2])), 0.0) / float(side[0])
	var dy := maxf(maxf(float(box[1]) - p.y, p.y - float(box[3])), 0.0) / float(side[1])
	return 1.0 - smoothstep(0.0, 1.0, Vector2(dx, dy).length())

## 站在 p，part 是早中晚各占几成：[哪条 → 几成, 外头的闷几成]
static func heard(book: Dictionary, p: Vector2, part: Array) -> Array:
	var deep := 0.0
	for q: Array in book["地下"]: deep = maxf(deep, near(p, q[0], q[1]))
	var leak := float(book["漏"][2])
	for q: Array in book["井"]:
		if p.y > float(q[1]) and p.y < float(q[2]): leak = maxf(leak, float(book["漏"][0]) * (1.0 - smoothstep(30.0, float(book["漏"][1]), absf(p.x - float(q[0])))))
	var out := {}
	for q: Array in book["处"]:
		var k := near(p, q[2], q[3])
		if k > 0.0: out[q[0]] = maxf(float(out.get(q[0], 0.0)), k * db_to_linear(float(q[4])))
	for n: String in out:
		var s: Dictionary = book["声"][n]
		var day := 0.0
		for i in 4: day += float(part[i]) * (db_to_linear(float(s["时"][i])) if float(s["时"][i]) > -59.0 else 0.0)
		out[n] *= day * db_to_linear(float(s["db"])) * (1.0 if s.get("里", false) else lerpf(1.0, leak, deep))
	return [out, deep * (1.0 - 0.4 * leak)]

func _physics_process(dt: float) -> void:
	_tick += dt
	if _tick >= EVERY:
		_look(_tick)
		_tick = 0.0
	shut = move_toward(shut, _to, dt / float(r["闷"]))
	_in = move_toward(_in, _in_to, dt / float(r["闷"]))
	_hush = move_toward(_hush, _quiet(), dt / 0.5)
	var hz: Array = r["收高音"]
	_pass[0].cutoff_hz = float(hz[0]) * pow(float(hz[1]) / float(hz[0]), clampf(maxf(shut, _in * 0.85), 0.0, 1.0))
	_pass[1].cutoff_hz = float(hz[0]) * pow(float(hz[1]) / float(hz[0]), _in * 0.6)
	_gust = move_toward(_gust, _blow(), dt * 1.5)      # 风自己最快一秒变一成不到一倍，跟得上；只有换了地方那一下才慢慢接过去
	for n: String in now: _turn(n, dt)

func _here() -> bool:
	return is_instance_valid(main.area) and main.area.stream != null and main.planet_of.get(main.area.id, "") == "sand" and is_instance_valid(main.player)

func _look(dt: float) -> void:
	want = {}
	if not _here(): return
	for i in 4: _part[i] = move_toward(_part[i], 1.0 if PARTS[i] == _sky() else 0.0, 1.0 if _at == Vector2.INF else dt / float(r["换时"]))
	var room: Dictionary = main.area.room_at(main.player.position)
	_hole = str(room.get("name", "")).begins_with("没人叫你去")
	if not _hole: _at = main.player.feet() - main.area.book.home_at
	var got := heard(r, _at, _part)
	want = got[0]
	_to = 0.8 if _hole else got[1]
	_in_to = 0.0
	if main.area.town: for h: Dictionary in main.area.town.houses.values(): if h.inside: _in_to = 1.0
	if _in_to > 0.0: for n: String in want: if not r["声"][n].get("里", false): want[n] *= db_to_linear(float(r["屋里"]))

func _sky() -> String:
	return main.light_part()

## 飞碟到了、大喝水的吼起来，底声让一让
func _quiet() -> float:
	if not _here(): return 1.0
	var k: float = 1.0 - float(r["让飞碟"]) * smoothstep(0.0, float(r["让到头"]), main.air.press if main.air else 0.0)
	var law: Node = main.people.law if main.people != null else null
	if is_instance_valid(law) and law.roaring():
		var hear := 1.0 if _at.y < -900.0 and _at.x < 5500.0 else 1.0 - smoothstep(900.0, 1250.0, _at.distance_to(Vector2(7490, 1192)))      # 集市那口井边，多远听得见 → data/ears.json 的 well
		k *= db_to_linear(float(r["让吼"]) * hear)
	return k

## 和草、布、沙同一阵风。飞碟快来了风先停（still），声音也跟着平下去
func _blow() -> float:
	return WIND.gust(WIND.now, _at.x + main.area.book.home_at.x) * WIND.still if _here() and _at != Vector2.INF else 0.0

## 没风的时候剩「平」那么多分贝，一阵最大的时候全响。不跟风的一直是 1
static func swell(s: Dictionary, g: float) -> float:
	return lerpf(db_to_linear(float(s["平"])), 1.0, g) if s.has("平") else 1.0

## 一条底声：该响就起，没了就慢慢收，收干净了才停
func _turn(n: String, dt: float) -> void:
	var to: float = want.get(n, 0.0)
	now[n] = move_toward(now[n], to, maxf(absf(to - now[n]), 0.25) * dt * 2.0 / float(r["淡"]))
	if DisplayServer.get_name() == "headless": return
	if now[n] <= 0.0005 and to <= 0.0005:
		if _nodes.has(n):
			_nodes[n].queue_free()
			_nodes.erase(n)
		return
	if not _nodes.has(n):
		var path := "res://planets/audio/sfx/amb_%s.wav" % n
		if not ResourceLoader.exists(path): return
		var a := AudioStreamPlayer.new()
		var s: AudioStreamWAV = load(path)
		s.loop_mode = AudioStreamWAV.LOOP_FORWARD
		s.loop_end = int(s.get_length() * s.mix_rate)
		a.stream = s
		a.bus = BUS[1 if r["声"][n].get("里", false) else 0]
		a.volume_db = -80.0
		add_child(a)
		a.play(randf() * s.get_length())
		_nodes[n] = a
	_nodes[n].volume_db = float(r["大小"]) + linear_to_db(maxf(now[n] * _hush * swell(r["声"][n], _gust), 0.0001))
