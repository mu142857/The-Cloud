class_name HeroTalk
extends Node2D
## 主角说话时的大立绘（作者 12-24：「主角的眼睛，身体部位，说话的时候，应该和我们设计的npc一样是，是灵动的」）。
## 图是 tools/hero_talk_art.py 拆好的层；这里管它们怎么动。原点在立绘左上角，1 = 立绘的一个像素，要大要小由外面缩放。
##   say(字, 情绪, 动作)   开口；说完自己停。shut_up() 立刻停。
##   gaze_at(点)           眼睛看向哪里（本节点的坐标）；gaze_free() 自己随便看。眼睛先到，头慢半拍跟过去。
##   step(dt) 由 _process 调；录像和自测时关掉 auto，自己一格一格喂。
## 眼珠、眼皮、瞳孔是 hero_eye.gdshader 现画的，所以没有帧数限制。

const DIR := "res://art/characters/hero/talk/"
const SPAN := Vector2(276, 322)
const JAW_SEQ := [3, 5, 4, 6, 3, 4, 5, 3, 6, 4]      # 说话时嘴的顺序（mouths 里第几个）；标点、空格合上
const JAW_SEC := 0.1
const JAW_OF := [0, 0, 1, 1, 1, 2, 1]                # 每种口型下巴张多大

## 情绪：近眼远眼的眼皮、下眼皮、斜度、瞳孔、不说话时的嘴（mouths 里第几个）、背后的刀亢不亢奋
const MOOD := {
	"calm": {"lid": [-0.12, -0.02], "low": 0.0, "slant": 0.30, "pup": Vector2(6.4, 3.4), "mouth": 0},
	"sweet": {"lid": [-0.45, -0.4], "low": 0.12, "slant": 0.06, "pup": Vector2(7.2, 5.0), "mouth": 0},
	"love": {"lid": [-0.95, -0.95], "low": 0.0, "slant": -0.10, "pup": Vector2(8, 8), "mouth": 6, "heart": 1.0, "tear": 1.0},
	"kill": {"lid": [0.02, 0.04], "low": 0.22, "slant": 0.44, "pup": Vector2(6.8, 1.4), "mouth": 2, "knife": true},
	"sad": {"lid": [0.0, 0.0], "low": 0.0, "slant": -0.24, "pup": Vector2(6.6, 4.6), "mouth": 1},
	"wide": {"lid": [-1.3, -1.3], "low": 0.0, "slant": 0.0, "pup": Vector2(4.4, 2.6), "mouth": 6},
}

## 动作，一步 = [右手哪格, 左手哪格, 转头几度, 低头几度, 歪头几度, 身子往右几像素, 身子抬几像素, 多少秒]
##   右手（拿花）：0 平时 1-3 递出去 4-6 收回来闻 7-8 举高 9-10 垂下去；左手：0 垂着 1 半路 2-4 摊开
## in 做一次，loop 重复到话说完，然后 out 收回去。出手前先往反方向缩一下，才有劲。
const ACTS := {
	"offer": {"in": [[4, 0, -4, 2, -1, -1, -1, 0.12], [1, 0, 3, 2, 1, 1, 0, 0.07], [2, 0, 7, 3, 2, 2, 1, 0.07], [3, 0, 10, 4, 3, 3, 1, 0.36]],
		"loop": [[2, 0, 8, 1, 2, 2, 0, 0.16], [3, 0, 11, 5, 3, 3, 1, 0.22], [2, 0, 6, 0, 0, 2, 0, 0.18], [3, 0, 9, 3, 4, 3, 1, 0.3]], "out": [[1, 0, 4, 0, 0, 1, 0, 0.09]]},
	# 让人在花和刀里挑一个（作者 12-24：「送给你，刀和花你选一个吧」）：花递出去、眼睛跟着花；再把花收回一点，抬头歪向刀那边
	"choose": {"in": [[4, 0, -4, 2, -1, -1, -1, 0.12], [2, 0, 5, 3, 2, 2, 1, 0.08], [3, 0, 7, 4, 3, 3, 1, 0.5]],
		"loop": [[3, 0, 7, 4, 3, 3, 1, 0.5], [1, 0, 5, -1, 0, 1, 1, 0.1], [4, 0, 7, -5, -4, 0, 2, 0.6], [1, 0, 5, 0, 0, 1, 0, 0.1]], "out": [[1, 0, 4, 0, 0, 1, 0, 0.09]]},
	"sniff": {"in": [[1, 0, 4, -2, 0, 1, 0, 0.1], [4, 0, 0, 0, 1, 0, 0, 0.08], [5, 0, 4, 3, 3, 0, 0, 0.08], [6, 0, 8, 6, 4, 0, -1, 0.5]],
		"loop": [[5, 0, 4, 2, 4, 0, 0, 0.2], [6, 0, 7, 5, 3, 0, -1, 0.34], [5, 0, 2, 0, 0, -1, 0, 0.22], [6, 0, 6, 4, -3, 0, -1, 0.34]], "out": [[5, 0, 3, 0, 1, 0, 0, 0.08], [4, 0, 2, 0, 0, 0, 0, 0.08]]},
	"shrug": {"in": [[9, 0, 0, 4, 0, 0, -2, 0.13], [0, 1, -4, 0, -1, -1, 0, 0.08], [7, 2, -8, -3, -3, -1, 2, 0.07], [8, 3, -11, -4, -4, -1, 3, 0.34]],
		"loop": [[7, 4, -9, -2, -4, -1, 2, 0.18], [8, 3, -12, -4, -2, -2, 3, 0.2], [7, 2, -6, 0, -3, -1, 1, 0.18], [8, 4, -11, -3, -4, -1, 3, 0.3]], "out": [[0, 2, -4, 0, 0, 0, 0, 0.08], [0, 1, 0, 1, 0, 0, 0, 0.08]]},
	"loom": {"in": [[7, 0, -4, -4, -1, -1, 2, 0.16], [0, 0, 0, 2, 1, 1, 0, 0.07], [9, 0, 2, 6, 3, 3, -2, 0.07], [10, 0, 4, 7, 4, 4, -3, 0.5]],
		"loop": [[10, 0, 4, 6, 4, 4, -3, 0.4], [9, 0, 0, 7, -2, 3, -3, 0.5], [10, 0, 6, 5, 1, 4, -2, 0.4]], "out": [[9, 0, 2, 2, 0, 2, -1, 0.1]]},
	"nod": {"in": [[0, 0, 0, -3, 0, 0, 1, 0.1], [0, 0, 1, 5, 1, 0, -1, 0.14], [0, 0, 0, 0, 0, 0, 0, 0.12]],
		"loop": [[0, 0, 3, 3, 1, 1, 0, 0.24], [1, 0, 0, -1, 2, 0, 1, 0.26], [0, 0, -3, 3, -1, 0, 0, 0.24], [7, 0, 2, 0, -2, 0, 1, 0.28]], "out": []},
}
const REST := [0, 0, 0, 0, 0, 0, 0, 0.1]

var auto := true
var mood := "calm"
var text := ""
var said := 0.0               # 这句话说了多久
var ground := true            # 要不要画地上的影子

var _j := {}
var _spr := {}
var _eyes: Array[ColorRect] = []
var _t := 0.0
var _act := ""
var _part := "in"
var _i := 0
var _act_t := 0.0
var _pose: Array = REST
var _fl_x := INF                    # 花头（照它自己的惯性）在哪，和手差多少就晃多少
var _fl_v := 0.0
var _head := Vector3.ZERO     # 现在转、低、歪几度
var _hv := Vector3.ZERO
var _at := Vector3i(3, 1, 1)   # 头现在用哪一档：转、低、歪
var _body := Vector2.ZERO
var _look := Vector2.ZERO     # 眼珠，-1~1
var _look_to := Vector2.ZERO
var _aim := Vector2.INF       # 盯着哪里
var _dart := 1.0              # 多久换个地方看
var _blink := -1.0            # 眨到第几秒，负数 = 没在眨
var _blink_next := 1.6
var _twice := false
var _lid := Vector2(-0.12, -0.02)
var _low := 0.0
var _slant := 0.3
var _pup := Vector2(6.4, 3.4)
var _swing := 0.0             # 吊牌
var _swing_v := 0.0
var _tag_x := 0.0
var _seed := RandomNumberGenerator.new()


func _ready() -> void:
	_j = JSON.parse_string(FileAccess.get_file_as_string(DIR + "talk.json"))
	for n in ["shadow", "knife", "legs", "coat", "skin", "eye0", "eye1", "mouth", "hat", "tag", "collar", "left", "flower", "right"]:
		if n.begins_with("eye"):
			var e := ColorRect.new()
			e.size = Vector2(44, 40)
			var m := ShaderMaterial.new()
			m.shader = preload("res://scripts/hero_eye.gdshader")
			m.set_shader_parameter("side", -1.0 if n == "eye0" else 1.0)
			e.material = m
			e.mouse_filter = Control.MOUSE_FILTER_IGNORE
			add_child(e)
			_eyes.append(e)
			continue
		var s := Sprite2D.new()
		s.texture = load(DIR + n + ".png")
		s.centered = false
		s.region_enabled = true
		s.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		add_child(s)
		_spr[n] = s
	_show()


func _process(dt: float) -> void:
	if auto:
		step(dt)


func say(line: String, how := "calm", act := "nod") -> void:
	text = line
	said = 0.0
	mood = how
	_play(act)


func shut_up() -> void:
	text = ""


func gaze_at(p: Vector2) -> void:
	_aim = p


func gaze_free() -> void:
	_aim = Vector2.INF


func talking() -> bool:
	return text != "" and said < text.length() * char_sec()


## 一个字念多久：汉字一字一音，字母短得多（和偷盗小游戏里的摊主一样）
func char_sec() -> float:
	return 0.11 if I18n.lang == "zh" else 0.042


func blink() -> void:
	if _blink < 0.0:
		_blink = 0.0


func _play(a: String) -> void:
	_act = a
	_part = "in"
	_i = 0
	_act_t = 0.0
	_pose = ACTS[a]["in"][0]


func step(dt: float) -> void:
	_t += dt
	if text != "":
		said += dt
	_act_tick(dt)
	_gaze_tick(dt)
	_face_tick(dt)
	_show()


func _act_tick(dt: float) -> void:
	if _act == "":
		_pose = REST
		return
	_act_t += dt
	if _act_t < float(_pose[7]):
		return
	_act_t = 0.0
	_i += 1
	var a: Dictionary = ACTS[_act]
	if _part == "in" and _i >= a["in"].size():
		_part = "loop"
		_i = 0
	if _part == "loop" and not talking() and (a["loop"] as Array).size() > 0 and (_i > 0 or text == ""):
		_part = "out"
		_i = 0
	if _part == "out" and _i >= a["out"].size():
		_act = ""
		_pose = REST
		return
	_pose = a[_part][_i % a[_part].size()]


func _gaze_tick(dt: float) -> void:
	_dart -= dt
	if _aim != Vector2.INF:
		var d := _aim - Vector2(150, 82)
		_look_to = d / (d.length() + 70.0)
		if _dart <= 0.0:                     # 盯着人也不会一动不动：小小地跳一下
			_dart = _seed.randf_range(0.5, 1.4)
			_look += Vector2(_seed.randf_range(-0.12, 0.12), _seed.randf_range(-0.08, 0.08))
	elif _dart <= 0.0:
		_dart = _seed.randf_range(0.5, 1.9)
		_look_to = [Vector2(0.1, 0.1), Vector2(0.1, 0.1), Vector2(0.75, 0.0), Vector2(-0.8, 0.1), Vector2(-0.4, -0.5), Vector2(0.5, 0.6)][_seed.randi() % 6]
		if _seed.randf() < 0.35:
			blink()
	_look = _look.lerp(_look_to, 1.0 - exp(-26.0 * dt))
	# 头：动作给的角度 + 跟着眼睛转一点。带一点弹，停下来时会过一点头再回来
	var to := Vector3(_pose[2], _pose[3], _pose[4]) + Vector3(_look_to.x * 9.0, _look_to.y * 4.0, _look_to.x * 1.2)
	if talking():
		to.y += sin(said * 11.0) * 1.6
	to.x = clampf(to.x, -15.0, 7.0)          # 再往右转嘴就被领子挡住了
	var n := maxi(1, ceili(dt / 0.01))
	for k in n:
		_hv += ((to - _head) * 260.0 - _hv * 22.0) * dt / n
		_head += _hv * dt / n
	_body = _body.lerp(Vector2(_pose[5], -float(_pose[6])), 1.0 - exp(-20.0 * dt))
	if _fl_x != INF:
		var rf0: int = _pose[0] if _pose[0] != 0 else _sway(_t * 1.7, 11)
		var hx: float = _j["flower"]["hand"][rf0][0] + _body.x
		for k in n:
			_fl_v += ((hx - _fl_x) * 85.0 - _fl_v * 5.5) * dt / n
			_fl_x += _fl_v * dt / n


func _face_tick(dt: float) -> void:
	var m: Dictionary = MOOD[mood]
	var k := 1.0 - exp(-18.0 * dt)
	_lid = _lid.lerp(Vector2(m["lid"][0], m["lid"][1]), k)
	_low = lerpf(_low, m["low"], k)
	_slant = lerpf(_slant, m["slant"], k)
	var beat := 1.0 + 0.06 * sin(_t * 7.5) if mood == "love" else 1.0 + 0.05 * sin(_t * 1.7)
	_pup = _pup.lerp(m["pup"] * beat, k)
	_blink_next -= dt
	if _blink_next <= 0.0:
		_blink_next = _seed.randf_range(1.4, 4.2)
		_twice = _seed.randf() < 0.25
		blink()
	if _blink >= 0.0:
		_blink += dt
		if _blink > 0.2:
			_blink = -1.0
			if _twice:
				_twice = false
				blink()


## 眨眼盖下来多少：快闭、停一下、慢开
func _blink_k() -> float:
	if _blink < 0.0:
		return 0.0
	return clampf(minf(_blink / 0.05, (0.2 - _blink) / 0.08), 0.0, 1.0)


func _mouth() -> int:
	if talking():
		var i := int(said / char_sec())
		if text[i] in " .,!?…。，！？、'’—":
			return int(MOOD[mood]["mouth"]) if mood != "love" else 3
		return JAW_SEQ[int(said / JAW_SEC) % JAW_SEQ.size()]
	return MOOD[mood]["mouth"]


## 荡到哪一格：base 起的四格是从一头到另一头，正中间用第 0 格（原来的姿势）
func _sway(ph: float, base: int) -> int:
	var k := int(roundf(sin(ph) * 2.0))
	return 0 if k == 0 else base + k + (2 if k < 0 else 1)


## 离哪一档最近；已经在一档上时要多走一点才换，不然会在两档之间来回抖
static func _near(v: float, stops: Array, now: int) -> int:
	var b := now
	for i in stops.size():
		if absf(v - stops[i]) < absf(v - stops[b]) - (1.4 if b == now else 0.0):
			b = i
	return b


func _cell(n: String, f: int, at := Vector2.ZERO) -> void:
	var q: Dictionary = _j[n]
	var s: Sprite2D = _spr[n]
	var w: int = q["size"][0]
	var h: int = q["size"][1]
	var cols: int = q["cols"]
	s.region_rect = Rect2(f % cols * w, f / cols * h, w, h)
	s.position = Vector2(q["at"][0], q["at"][1]) + at


func _show() -> void:
	var breath: int = [0, 0, 1, 1, 2, 2, 1, 1][int(_t / 0.24) % 8]
	var slow: int = [1, 0, 0, 0, 1, 1, 2, 2][int(_t / 0.24) % 8]        # 头比肩膀慢半拍
	var body := (_body + Vector2(0, -breath * 0.5)).round()
	var hat := (_body + Vector2(_body.x * 0.3, -slow * 0.5)).round()
	_spr["shadow"].visible = ground
	_cell("shadow", int(_t / 0.13) % 8)
	_cell("legs", int(_t / 0.13) % 8)
	var wild: bool = MOOD[mood].get("knife", false)
	_cell("knife", int(_t / (0.07 if wild else 0.12)) % 8 + (8 if wild else 0), Vector2(body.x, 0))
	for n in ["coat", "collar"]:
		_cell(n, 0, body)
	# 袖子里是触手：不做动作的时候两只手也各自慢慢左右荡（作者 12-24：「可以待机的时候也左右动一动」），两边不同拍
	var rf: int = _pose[0] if _pose[0] != 0 else _sway(_t * 1.7, 11)
	_cell("right", rf, body)
	# 蔫了的花：花头挂在梗尖上，手一动它慢半拍跟过去，手停了还要荡两下（作者 12-25）
	var hx: float = _j["flower"]["hand"][rf][0] + body.x
	if _fl_x == INF:
		_fl_x = hx
	var lag := clampf(_fl_x - hx, -6.0, 6.0)
	_cell("flower", rf * 9 + clampi(roundi(-lag * 0.9), -4, 4) + 4, body)
	_cell("left", _pose[1] if _pose[1] != 0 else _sway(_t * 1.3 + 2.0, 5), body)
	# 头
	_at.x = _near(_head.x, _j["yaw"], _at.x)
	_at.y = _near(_head.y, _j["pitch"], _at.y)
	_at.z = _near(_head.z, _j["roll"], _at.z)
	var yi := _at.x
	var pi := _at.y
	var ri := _at.z
	var row: int = pi * 3 + ri
	var mo := _mouth()
	var ny: int = _j["yaw"].size()
	var ji: int = JAW_OF[mo]
	_cell("skin", row * ny * 3 + ji * ny + yi, hat)
	_cell("hat", row * ny + yi, hat)
	var P: Dictionary = _j["poses"][row * ny * 3 + ji * ny + yi]
	var ms: Array = _j["mouth_size"]
	_spr["mouth"].region_rect = Rect2((mo * ny + yi) * ms[0], row * ms[1], ms[0], ms[1])
	_spr["mouth"].position = Vector2(P["mouth"][0], P["mouth"][1]) + hat
	# 眼睛
	var m: Dictionary = MOOD[mood]
	var b := _blink_k()
	for i in 2:
		var e: Array = P["eyes"][i]
		var at := Vector2(e[0], e[1]).round() + hat
		_eyes[i].position = at - Vector2(22, 20)
		var s: ShaderMaterial = _eyes[i].material
		var up: float = _lid[i] + _look.y * 0.18
		s.set_shader_parameter("ball", Vector2(e[2], e[3]))
		s.set_shader_parameter("lid", lerpf(up, 1.0, b))
		s.set_shader_parameter("low", maxf(_low, b * 0.2))
		s.set_shader_parameter("slant", _slant)
		s.set_shader_parameter("tilt", tan(deg_to_rad(_j["roll"][ri])))
		s.set_shader_parameter("look", (Vector2(1.0, 0.6) + _look * Vector2(6.4, 4.2)).round())
		s.set_shader_parameter("pup", _pup)
		s.set_shader_parameter("heart", m.get("heart", 0.0))
		s.set_shader_parameter("tear", m.get("tear", 0.0))
	# 吊牌：帽子一动它就甩
	var T: Array = _j["poses"][row * ny * 3 + yi]["tag"]
	var tx: float = T[0] + hat.x
	_swing_v += (tx - _tag_x) * -0.55
	_tag_x = tx
	_swing_v += -_swing * 0.09
	_swing_v *= 0.93
	_swing = clampf(_swing + _swing_v, -3.0, 3.0)
	_cell("tag", roundi(_swing) + 3, Vector2(T[0], T[1]) + hat)
