extends Node2D
## 坑壁上的湿印子（7）。土坑那头：洞让一层水盖着，底下唯一一块湿墙，敲它渗水珠，别处敲只掉灰。敲到第三下，她歪过头贴上去听：墙里头有水声。
## 岔渠底那头：一块闸板。站在板子左边按住往上抬，板子重，一顿一顿地上去；没到头松手就往下滑，越滑越快。
## 抬到头卡住，憋着的水涌一股出来、退掉，墙脚那条干沟慢慢来水，洞从此能钻（main.travel、mouth.gd）。头一回从土坑那头钻出来，她顺脚把梯子踢下去，一格一格垮到底。
## 数 → data/wet_gate.json。图 → 云/tools/sand_town/门/湿印子.py。law.gd 建。图没有就当没这回事。

const DATA := "res://planets/data/wet_gate.json"
const PIC := "res://planets/art/newlook/wet_gate.png"
const CELLS := "res://planets/art/newlook/wet_gate.json"
const BEAD := [Color8(150, 176, 156), Color8(92, 124, 108)]
const DUST := [Color8(196, 140, 104), Color8(150, 92, 68)]
var law: Node
var main: Node
var area: Node2D
var spec: Dictionary
var book: Dictionary
var up := 0.0                          # 板子抬了几格
var holding := false                   # 正按着抬
var t := -1.0                          # 抬到头以后几秒，-1 = 没在放
var clock := 0.0
var _top := 28.0
var _vel := 0.0
var _hold_t := 0.0
var _zero := Vector2.ZERO              # 镇坐标加上它 = 世界坐标
var _acts: Array[Dictionary] = []
var _lift := {}                        # 按住抬的那一条
var _pic: Texture2D
var _low := Node2D.new()               # 她脚后面的水
var _fore := Node2D.new()              # 漫过她脚前面的水
var _bits: Array[Array] = []           # 水珠、灰：[在哪, 多快, 颜色, 还活几秒]
var _ladder := -1.0                    # 梯子放了几秒
var _knocked := 9.0
var _drip := 0.0
var _wet_n := 0                        # 湿墙敲了几下
var _ear := -1.0                       # 贴着墙听了几秒
var _seen := []

func build(l: Node) -> void:
	law = l
	main = l.main
	area = main.area
	name = "WetGate"
	for n: Node2D in [_low, _fore]: add_child(n)      # 先挂上：底下没图、没这块地就走了，不挂会漏
	if not ResourceLoader.exists(PIC) or not FileAccess.file_exists(CELLS): return
	spec = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	book = JSON.parse_string(FileAccess.get_file_as_string(CELLS))
	var key: String = area.key(str(spec.corner))
	if not area.nodes.has(key) or not area.nodes.has(area.key(str(spec.pit))): return
	_zero = area.v(area.nodes[key]) - area.v(spec.corner_at)
	_top = float(book.up[-1])
	_pic = load(PIC)
	z_index = area.chen_z - int(area.town.Z.player) + int(area.town.Z.out_prop) + 1
	_low.z_index = 1
	_fore.z_index = int(area.town.Z.player) - int(area.town.Z.out_prop)
	_low.draw.connect(_draw_low)
	_fore.draw.connect(_draw_fore)
	if main.flag(str(spec.ladder_flag)): _give()
	if gone():
		up = _top
		return
	_lift = _act("抬", _town(spec.stand), "lift")
	for k in spec.knock.size(): _act("敲", area.v(area.nodes[area.key(str(spec.knock[k].at))]), "knock%d" % k)

func _act(kind: String, at: Vector2, what: String) -> Dictionary:
	var a := {"at": "", "pos": at, "flag": str(spec.flag), "kind": kind, "other": at, "run": what, "pic": {}, "pic_at": Vector2.ZERO, "by": self}
	_acts.append(a)
	area.actions.append(a)
	return a

func _town(p: Array) -> Vector2: return area.v(p) + _zero

func gone() -> bool: return main.flag(str(spec.flag))

func why_not(_a: Dictionary) -> String: return ""

func run(what: String) -> bool:
	if what == "lift":
		if holding or t >= 0.0 or main.player.look.disguised(): return false
		holding = true
		_hold_t = 0.0
		main.player.frozen = true
		main.player.velocity = Vector2.ZERO
	elif _knocked > 0.7 and _ear < 0.0: _knock(spec.knock[int(what.trim_prefix("knock"))])
	return false                          # 抬到头自己记旗子；敲墙不算打通

# ---------------------------------------------------------------- 抬板子
func _let_go() -> void:
	if not holding: return
	holding = false
	if not main.player.carried: main.player.frozen = false

func _lifting(dt: float) -> void:
	var p: CharacterBody2D = main.player
	if not main.act_held() or p.state != "ground" or p.carried or p.stun > 0.0 or main.busy or p.look.disguised() or ["left", "right", "jump", "hide"].any(p._held):
		_let_go()
		return
	_hold_t += dt
	p.position.x = move_toward(p.position.x, _town(spec.stand).x, 70.0 * dt)
	p.facing = 1
	if absf(p.position.x - _town(spec.stand).x) > 1.0: return
	var held_on: float = _hold_t - 0.45                          # 触手摸到缺口要半秒
	var pull := 0.0
	if held_on <= 0.0: _slip(dt)                                  # 往下滑的半路又去够它：够着以前还在滑
	else:
		var beat: float = held_on / float(spec.heave[0])          # 一下一下地使劲，不是匀着升
		pull = 1.0 + float(spec.heave[1]) * sin(beat * TAU - PI / 2.0)
		if int(beat) != int((held_on - dt) / float(spec.heave[0])) or held_on - dt <= 0.0: law.sfx("lift_creak")
		up = minf(up + _top / float(spec.hold) * pull * dt, _top)
		_vel = 0.0
	if p.look.has_method("hauling"): p.look.hauling(_town(spec.notch) - Vector2(0, roundf(up)), clampf(0.35 + pull * 0.4, 0.0, 1.0) if held_on > 0.0 else 0.0)
	if up >= _top: _latch()

func _latch() -> void:
	holding = false
	t = 0.0
	for a in _acts: area.actions.erase(a)
	law.sfx("wood_knock")
	law.sfx("splash_in")
	main.open_up(str(spec.flag))

## 没到头就松手：板子越滑越快，砸到底弹一下
func _slip(dt: float) -> void:
	if up <= 0.0 and _vel == 0.0: return
	_vel += float(spec.fall) * dt
	up -= _vel * dt
	if up > 0.0: return
	up = 0.0
	if _vel > 30.0:
		law.sfx("wood_knock")
		_vel *= -0.22
		for i in 5: _bits.append([_town(spec.notch) + Vector2(randf_range(-14, 14), 0), Vector2(randf_range(-22, 22), randf_range(-46, -16)), BEAD[i % 2], 0.6])
	else: _vel = 0.0

func _pour(dt: float) -> void:
	var p: CharacterBody2D = main.player
	var was := t
	t += dt
	if t < float(spec.free):
		if t > float(spec.flinch): p.position.x = move_toward(p.position.x, _town(spec.stand).x - float(spec.step_back), 42.0 * dt)      # 水冲到脚边，往后缩一下
		elif p.look.has_method("hauling"): p.look.hauling(_town(spec.notch) - Vector2(0, _top), 0.3)
	elif was < float(spec.free): p.frozen = false
	if _run_x() <= float(book.at.ditch[0]): t = -1.0            # 沟里的水走到头了，往后就照「早就开着」画

## 沟里的水走到哪了，镇坐标 x
func _run_x() -> float:
	var c: Array = book.cells.dry[0]
	var right := float(book.at.ditch[0]) + float(c[2])
	if t >= 0.0: return right - maxf(t - float(spec.run_from), 0.0) * float(spec.run_speed)
	return -INF if gone() else INF

# ---------------------------------------------------------------- 土坑那头
func _knock(q: Dictionary) -> void:
	_knocked = 0.0
	var w := _town(q.wall)
	var p: CharacterBody2D = main.player
	p.velocity = Vector2.ZERO
	if p.look.has_method("reach_up"): p.look.reach_up(p.feet() + Vector2(p.facing * 12.0, -48.0), 0.25)
	law.sfx("jar_thump" if q.wet else "pat")
	for i in 22 if q.wet else 16:
		var c: Array = BEAD if q.wet else DUST
		_bits.append([w + Vector2(randf_range(-13, 13), randf_range(-16, 10)), Vector2(randf_range(-5, 5), randf_range(0, 12)), c[i % 2], randf_range(0.5, 0.95) + (i * 0.02 if q.wet else 0.0)])
	if q.wet: law.sfx("water_drop")
	else: law.sfx("crumbs")
	if not q.wet: return
	_wet_n += 1
	if _wet_n % 3 > 0 or p.state != "ground": return
	_ear = 0.0                           # 第三下：听听里头
	p.frozen = true

## 敲完等一拍，歪过头贴到墙上，里头远远的有水在走；听完直起来
func _listening(dt: float) -> void:
	var p: CharacterBody2D = main.player
	var was := _ear
	_ear += dt
	var on: float = _ear - float(spec.ear_wait)
	if p.carried or p.stun > 0.0 or p.state != "ground" or main.busy or on >= float(spec.ear_sec):
		_ear = -1.0
		_bend(false)
		if not p.carried and not main.busy: p.frozen = false
		return
	if on < 0.0: return
	var x := _town(spec.ear_at).x
	p.position.x = move_toward(p.position.x, x, 40.0 * dt)
	if absf(p.position.x - x) < 0.5: p.facing = -1
	_bend(on < float(spec.ear_sec) - 0.25)
	if was - float(spec.ear_wait) < 0.2 and on >= 0.2: law.sfx("wall_water")

func _bend(on: bool) -> void:
	var look: Node2D = main.player.look
	if look.has_method("door_pose"): look.door_pose("fold" if on else "", 1.0, 1 if on else 0, 64.0, float(spec.ear_high) if on else 999.0)

func _give() -> void: for h in area.hangs: h.unlock(str(spec.ladder_name))

## 头一回从洞里出来：先把梯子放下去，再让她走
func _drop_ladder(dt: float) -> void:
	var p: CharacterBody2D = main.player
	if _ladder < 0.0:
		if not gone() or main.flag(str(spec.ladder_flag)) or main.busy or p.frozen or p.state != "ground" or p.look.disguised(): return
		if p.feet().distance_to(area.v(area.nodes[area.key(str(spec.pit))])) > 30.0: return
		_ladder = 0.0
		p.frozen = true
		p.velocity = Vector2.ZERO
		law.sfx("rope_throw")
		return
	var was := _ladder
	_ladder += dt
	if was == 0.0 and p.look.has_method("reach"): p.look.reach(_town([spec.ladder_kick[0], spec.ladder_kick[1]]), 0.12)      # 触手贴着地伸过去一拨
	var a := _dropped(was)
	var z := _dropped(_ladder)
	var n := float(spec.ladder_steps)
	if int(z * n + 0.01) > int(a * n + 0.01): law.sfx("wood_knock" if z >= 1.0 else "slider_knock")
	if a < 1.0 and z >= 1.0:                                 # 到底：脚下扬起一点灰
		for k in 16: _bits.append([_town(spec.ladder_foot) + Vector2(randf_range(-11, 11), randf_range(-2, 0)), Vector2(randf_range(-26, 26), randf_range(-52, -12)), DUST[k % 2], randf_range(0.3, 0.55)])
	if _ladder < float(spec.ladder_free): return
	_ladder = -1.0
	p.frozen = false
	_give()
	main.open_up(str(spec.ladder_flag))

func _exit_tree() -> void:
	if not is_instance_valid(main): return
	if holding or t >= 0.0 and t < float(spec.free) or _ladder >= 0.0 or _ear >= 0.0: main.player.frozen = false

func _process(dt: float) -> void:
	if _pic == null: return
	clock += dt
	_knocked += dt
	if t >= 0.0: _pour(dt)
	elif holding: _lifting(dt)
	elif not gone(): _slip(dt)
	if _ear >= 0.0: _listening(dt)
	_drop_ladder(dt)
	_drip -= dt
	if not gone() and _drip <= 0.0:                              # 贴着湿墙、贴着板子，听得见里头有水
		_drip = randf_range(1.6, 3.4)
		var f: Vector2 = main.player.feet()
		if f.distance_to(_town(spec.knock[0].wall)) < 80.0 or f.distance_to(_town(spec.notch)) < 70.0: law.sfx("water_drop")
	for b in _bits:
		b[1].y += 210.0 * dt
		b[0] += b[1] * dt
		b[3] -= dt
	_bits = _bits.filter(func(b): return b[3] > 0.0)
	var now := [roundi(up), int(clock / float(spec.seep_beat)), int(clock / float(spec.run_beat)), int(clock / float(spec.fall_beat)), int(maxf(t, 0.0) / float(spec.beat)), roundi(maxf(_run_x(), -9999.0)) if t >= 0.0 else 0, _bits.size()]
	if now == _seen and _bits.is_empty() and _ladder < 0.0: return
	_seen = now
	if not Rect2(main.cam_pos, main.VIEW).grow(80.0).intersects(Rect2(_town([3700, -1090]), Vector2(230, 110))) and not Rect2(main.cam_pos, main.VIEW).grow(80.0).intersects(Rect2(_town([3500, 520]), Vector2(130, 130))): return
	for n: Node2D in [self, _low, _fore]: n.queue_redraw()

# ---------------------------------------------------------------- 画
func _cell(on: Node2D, n: String, i: int, shift := Vector2.ZERO, a := 1.0) -> void:
	var c: Array = book.cells[n][i % int(book.cells[n].size())]
	on.draw_texture_rect_region(_pic, Rect2((_town(book.at.ditch if n in ["dry", "run"] else book.at[n]) + shift).round(), Vector2(c[2], c[3])), Rect2(c[0], c[1], c[2], c[3]), Color(1, 1, 1, a))

func _draw() -> void:
	if _pic == null: return
	_cell(self, "frame", 0)
	_cell(self, "board", 0, Vector2(0, -roundf(up)))
	_cell(self, "stain", 0, Vector2.ZERO, float(spec.dried) if gone() else 1.0)
	if not gone(): _cell(self, "fall", int(clock / float(spec.fall_beat)))
	if _ladder >= 0.0: _draw_ladder()

## 梯子垮下去几成（0～1）。一格一格的：每格先掉、再卡一下，越往后越快
func _dropped(sec: float) -> float:
	var u := clampf((sec - float(spec.ladder_wait)) / float(spec.ladder_sec), 0.0, 1.0)
	var q := pow(u, 1.5) * float(spec.ladder_steps)
	return minf((floorf(q) + smoothstep(0.0, 0.55, fmod(q, 1.0))) / float(spec.ladder_steps), 1.0)

## 梯子从洞里往下垮：上头的裁掉，到底弹一下；没到底以前每掉一格左右晃一格
func _draw_ladder() -> void:
	var c: Array = book.cells.ladder[0]
	var u := _dropped(_ladder)
	var off := roundf((1.0 - u) * float(c[3]))
	var z: float = _ladder - float(spec.ladder_wait) - float(spec.ladder_sec)
	if z > 0.0: off = roundf(float(spec.ladder_hop) * absf(sin(z * 15.0)) * exp(-z * 8.0))
	var sway := 0.0 if u <= 0.0 or u >= 1.0 else float(int(u * float(spec.ladder_steps)) % 2)
	var at := _town(book.at.ladder) + Vector2(sway, -off)
	var cut := maxf(_town([0, spec.ladder_clip]).y - at.y, 0.0)
	if cut < float(c[3]): draw_texture_rect_region(_pic, Rect2(at + Vector2(0, cut), Vector2(c[2], float(c[3]) - cut)), Rect2(c[0], float(c[1]) + cut, c[2], float(c[3]) - cut))

func _draw_low() -> void:
	if _pic == null: return
	_cell(_low, "dry", 0)
	var x := _run_x()
	if x < INF:                                                  # 水走到哪画到哪，前头那一格是亮的
		var c: Array = book.cells.run[int(clock / float(spec.run_beat)) % int(book.cells.run.size())]
		var cut := clampf(roundf(x - float(book.at.ditch[0])), 0.0, float(c[2]))
		if cut < float(c[2]):
			var at := _town(book.at.ditch).round()
			_low.draw_texture_rect_region(_pic, Rect2(at + Vector2(cut, 0), Vector2(float(c[2]) - cut, c[3])), Rect2(float(c[0]) + cut, c[1], float(c[2]) - cut, c[3]))
			if cut > 0.0 and cut < float(c[2]) - 1.0: _low.draw_rect(Rect2(at + Vector2(cut, 2), Vector2(2, 1)), BEAD[0])
	if not gone() and up < 4.0: _cell(_low, "seep", int(clock / float(spec.seep_beat)))
	for b in _bits: _low.draw_rect(Rect2((b[0] as Vector2).round(), Vector2(1, 2 if b[1].y > 60.0 else 1)), b[2])

## 抬到一半，板底先挤出来一点；到头了，从那一格接着整股放完
func _draw_fore() -> void:
	if _pic == null: return
	var n: int = book.cells.surge.size()
	if t >= 0.0:
		var k := int(spec.burst) + int(t / float(spec.beat))
		_cell(_fore, "surge", mini(k, n - 1))
	elif gone(): _cell(_fore, "surge", n - 1)                   # 地上两小滩一直留着
	elif up >= 4.0: _cell(_fore, "surge", 2 if up < 15.0 else 2 + int(clock / 0.16) % 2)
