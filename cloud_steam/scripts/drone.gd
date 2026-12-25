extends Node2D
## 赶集路上空的帝国飞碟：沿着路慢慢来回飞，一道灯照着底下，照见动的、照见没变成东西的，就把人捞起来放回路口。
## 规矩的数 → data/drone.json（tools/drone_data.py 从设计稿抄的，别手改）；长相和压迫感的数 → data/drone_look.json。
## 不开窗口看样子：tools/drone_look.py，和这里算法一样，改一边要改另一边。
##
## 看见：站在光里不动，1.5 秒；在动（走、跳、蜷到一半、往外伸），0.35 秒；变好了，照多久都没事。离开光，1 秒慢慢忘掉。
## 照不到：写在 cover 里的两处（板桥底下、车棚底下）。灯画出来也是碰到那两处的顶就停。
## 抓到：光收窄罩住她 → 提起来 → 蒙一层土色 → 放回上一个躲的地方（stops；一个都没到过就是 retry.first）→ 在她头顶再停 1.5 秒看这只罐子，按键只晃一下 → 灯灭 0.3 秒，亮着飞回去，路上照到动的照样抓。
## 同一处连着被抓三次，第三次灯灭 2 秒，放她过去。偷来的不扣。数在 drone.json 的 retry，为什么这么定看设计稿。
##   放下来的时候她已经在变了，一按键就还原；只有板桥底下照不到，不用变。
## 位置只看 _t（这一趟走了几秒），她走远了它照样走，不用存。
##
## 压迫感：离她 520 像素开始，60 以内最重，来和走是同一条曲线。这个数推给 air.press，灯、长影子、布、路人、居民自己去读。
## 机身有分量：远的时候高，近了慢慢沉下来；到她头上停住、眯着眼盯，灯自己从她身上扫过去，赖一会儿才追上去（drag、sunk）。at 是灯照的地方，规矩只看它；eye 是机身和灯口在哪，只管画。
## 它走的时候颜色从远处、从天上先流回来（ebb），沙粒落下，布再动，鸟最后回来。布和人停没停看 air.hush。
## 从后往前：东西的长影子 →（人）→ 灯 → 沙 → 鸟 → 机身 →（最前面的剪影）→ 抽颜色的那张片（先压过来的大影子也在里头，它要爬上货包和罐子）。
## 沙一颗也不用脚本算，全在 drone_dust.gdshader 的顶点里。
## law.gd 建，挂在区域底下，跟着区域一起放掉。

const RULES := "res://data/drone.json"
const LOOKS := "res://data/drone_look.json"
const PIC := "res://art/drone/body.png"        # 正式的机身，有就用。灯心在图里哪儿写在 drone_look.json 的「图」
const HUM := "res://audio/sfx/drone_hum.wav"   # 低沉的嗡声，循环的。还没有，有了自己会响
const VIEW := Vector2(480, 270)
const FAR := 760.0                             # 离这么远就什么都不画
const BEAT := 0.05                             # 影子、沙、鸟多久重画一次
const WING := [[-1, 0, 0, 0, -1], [0, 0, 0, 0, 0], [1, 0, 0, 0, 1], [0, 0, 0, 0, 0]]
enum { FLY, GRAB, LIFT, LOWER, HOVER, BACK }

var law: Node
var main: Node
var area: Node2D
var rule: Dictionary
var spec: Dictionary
var hue := {}                                  # 名字 → 颜色
var home := Vector2.ZERO                       # 镇坐标的 0,0 在世界哪里
var state := FLY
var press := 0.0                               # 现在有多近，0～1
var seen := 0.0                                # 看见了几成，1 = 抓
var way := -1                                  # 往哪边飞
var at := Vector2.ZERO                         # 灯照在哪：x 是光正中，y 是灯口的高。世界坐标
var eye := Vector2.ZERO                        # 机身的灯口现在在哪
var ebb := 0.0                                 # 0 它在来，1 它在走
var caught_n := 0

var _t := 0.0                                  # 这一趟飞了几秒。开头在最东边，正要往西
var _st := 0.0                                 # 这个状态几秒了
var _off := 0.0                                # 离开巡的那条线多远：下来捞人、飞回去的时候
var _off0 := 0.0
var _from := Vector2.ZERO                      # 她被罩住的时候在哪
var _low := 60.0                               # 灯在地上半宽
var _power := 1.0
var _lag := 0.0                                # 拖着的断线往后甩多少
var _lag_v := 0.0
var _was := 0.0
var _clock := 0.0
var _left := 0.0
var _flee := -1.0                              # 鸟飞了几秒，-1 = 还歇着
var _back := -1.0                              # 鸟往回飞几秒了
var _rest := 9.0                               # 鸟落下来歇了几秒
var _aside := 0.0                              # 机身比灯照的地方偏多少
var _sunk := 0.0
var _dark := 0.3                               # 放开她以后灯灭几秒，这段时间不看人
var _same := [-9, 0]                           # 在哪个躲的地方、连着被抓几次
var _jolt := 9.0                               # 头顶停着的时候她按了键：过去几秒
var _tilted: Sprite2D                          # 正歪着的那张图，和它本来放哪
var _seat := Vector2.ZERO
var _tip := 1.0                                # 罐子往哪边歪；0 = 原地蹦一下
var _lid := 0                                  # 眼睛眯几像素
var _stop := -1                                # 她到过的最后一个躲的地方，stops 里第几个
var _shook: Sprite2D                           # 正在抖的那张伪装
var _flee_way := 1.0
var _black := Color.BLACK
var _land := {}                                # 世界 x → 地面 y
var _roof := {}                                # 世界 x → 头上的板面 y，没有是 0
var _tops: Array = []                          # cover 那两处头上的平台：[左头, 右头]
var _sand: MultiMeshInstance2D
var _cast: Node2D
var _beam: ColorRect
var _rim: Node2D
var _dust: Node2D
var _hull: Node2D
var _eye: Node2D
var _drain: ColorRect
var _hum: AudioStreamPlayer

func build(l: Node) -> void:
	law = l
	main = l.main
	area = main.area
	name = "Drone"
	home = area.book.home_at
	rule = (JSON.parse_string(FileAccess.get_file_as_string(RULES)) as Dictionary).drone
	spec = JSON.parse_string(FileAccess.get_file_as_string(LOOKS))
	for k in spec["色"]: hue[k] = Color(str(spec["色"][k]))
	_low = float(rule.light_w) / 2.0
	for c in rule.cover:
		var mid: float = home.x + (float(c.x0) + float(c.x1)) / 2.0
		for f in area.floor_paths:
			var a: Vector2 = f.points[0]
			var b: Vector2 = f.points[f.points.size() - 1]
			if f.kind == "platform" and a.x <= mid and b.x >= mid and a.y - home.y < float(c.feet_below) and a.y - home.y > float(rule.lens_y): _tops.append([a, b])
	var z: int = area.chen_z - (int(area.town.Z.player) - int(area.town.Z.wall) if area.town else 4)          # 房子前面、街上的小物件后面
	_cast = _canvas(z, _draw_cast)
	var flat := ShaderMaterial.new()
	flat.shader = Shader.new()
	flat.shader.code = "shader_type canvas_item;\nrender_mode unshaded;\nvarying vec4 ink;\nvoid vertex() { ink = COLOR; }\nvoid fragment() { COLOR = vec4(ink.rgb, step(0.5, texture(TEXTURE, UV).a) * ink.a); }"
	_cast.material = flat
	var lamp: Dictionary = spec["灯"]
	var same := {"half_top": float(rule.light_top) / 2.0, "core": Vector2(lamp["芯"][0], lamp["芯"][1]), "grit": lamp["粒"], "faint": lamp["底"], "murk_k": lamp["灰"], "plank": lamp["板宽"], "slit": lamp["缝"], "pool_deep": lamp["地厚"]}
	_rim = _canvas(area.chen_z + 1, _draw_rim)
	var edge := ShaderMaterial.new()
	edge.shader = load("res://scripts/drone_rim.gdshader")
	_rim.material = edge
	_beam = _sheet("res://scripts/drone_beam.gdshader", area.chen_z + 3, same)
	_push(_beam, {"glow": _v3(lamp["加"]) / 255.0, "glow_low": _v3(lamp["地"]) / 255.0, "fleck": float(lamp["屑"]) / 255.0})
	_beam.size = Vector2(240, 290)
	_sow()
	_push(_sand, same)
	_dust = _canvas(area.chen_z + 4, _draw_birds)
	_dust.material = CanvasItemMaterial.new()                 # 自己带一份材质，air.gd 就不来染它
	_hull = _canvas(area.chen_z + 5, _draw_hull)
	_hull.material = CanvasItemMaterial.new()
	_eye = _canvas(area.chen_z + 6, _draw_eye)
	_eye.material = CanvasItemMaterial.new()
	var q: Dictionary = spec["抽"]
	_drain = _sheet("res://scripts/drone_air.gdshader", 3990, same)      # 在 indoor.gd 那张片（4000）底下
	_drain.size = VIEW
	_push(_drain, {"spread": q["漫"], "reach": q["远"], "hard": q["硬"], "ash": _v3(q["灰"]), "drained": q["几成"], "near_dark": q["身边暗"], "corners": q["四角"], "kept": q["光里留"], "bright_kept": q["亮处留"], "her_kept": q["留她"], "ebb_by": Vector2(q["退"][0], q["退"][1])})
	var g: Dictionary = spec["大影"]
	_push(_drain, {"shade_by": _v3(g["乘"]), "shade_size": Vector4(g["前"], g["后"], g["厚"], g["高"]), "shade_soft": g["边"], "shade_full": g["几成到位"], "shade_dim": g["天暗了留"]})
	process_priority = 92                                     # 等人和镜头都走完这一帧
	_was = float(rule.start)
	_place()
	_show(false)

func _canvas(z: int, fn: Callable) -> Node2D:
	var n := Node2D.new()
	n.z_index = z
	n.draw.connect(fn)
	add_child(n)
	return n

func _sheet(path: String, z: int, un: Dictionary) -> ColorRect:
	var r := ColorRect.new()
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	r.z_index = z
	var m := ShaderMaterial.new()
	m.shader = load(path)
	r.material = m
	add_child(r)
	_push(r, un)
	return r

func _push(on: CanvasItem, un: Dictionary) -> void:
	for k in un: (on.material as ShaderMaterial).set_shader_parameter(k, un[k])

static func _v3(a: Array) -> Vector3:
	return Vector3(float(a[0]), float(a[1]), float(a[2]))

## 区域放掉的时候正提着她：放开手，别的由换区域的那边摆
func _exit_tree() -> void:
	if not is_instance_valid(main): return
	if is_instance_valid(main.air): main.air.press_to(0.0)
	if is_instance_valid(main.air): main.air.hush = 0.0
	if state in [GRAB, LIFT, LOWER, HOVER]: _free_her()

# ================================================================ 飞到哪
## 这一趟第 t 秒：[镇坐标 x, 往哪边]。两头慢慢停、慢慢起步
func where(t: float) -> Array:
	var leg: float = (float(rule.to) - float(rule.from)) / float(rule.speed) + float(spec["起停"])          # 起停多花的时间另算，中间那段正好是设计的速度
	var hold := float(rule.hold)
	t = fposmod(t, 2.0 * (leg + hold))
	var west := t < leg + hold
	var u := minf((t if west else t - leg - hold) / leg, 1.0)
	var e: float = float(spec["起停"]) / leg
	var k := 0.0
	if u < e: k = u * u / (2.0 * e) / (1.0 - e)
	elif u <= 1.0 - e: k = (u - e / 2.0) / (1.0 - e)
	else: k = 1.0 - (1.0 - u) * (1.0 - u) / (2.0 * e) / (1.0 - e)
	return [lerpf(rule.to, rule.from, k) if west else lerpf(rule.from, rule.to, k), -1 if west else 1]

func _place() -> void:
	var p := where(_t)
	way = p[1]
	at = home + Vector2(float(p[0]) + _off, float(rule.lens_y) + _sunk + float(spec["浮"]) * sin(_clock * 1.7))
	eye = at + Vector2(_aside, 0.0)

## 她在不在这一层：在暗渠里、集市底下两层，它和她没关系
func _level() -> float:
	return 1.0 - smoothstep(130.0, 260.0, absf(main.player.feet().y - home.y - 400.0))

## 机身偏多少、沉多少，慢慢跟上。提着她的时候在她正上方
func _heave(dt: float) -> void:
	var d: float = at.x - main.player.position.x
	var much := _level() if state == FLY else 0.0
	_aside = lerpf(_aside, way * drag(d * way) * much, minf(dt * (float(spec["盯"]["跟"]) if state == FLY else 10.0), 1.0))
	var g: Dictionary = spec["沉"]
	var low: float = lerpf(g["低"], g["高"], smoothstep(g["几远"][0], g["几远"][1], absf(d)))
	_sunk = lerpf(_sunk, lerpf(g["高"], low, _level()), minf(dt * 6.0, 1.0))
	ebb = move_toward(ebb, smoothstep(0.0, 130.0, d * way), dt * 0.8)

## 机身比灯照的地方超前多少。s：灯过了她多远，没到是负的。先赶上来，在她头上停住，赖着，再追上去
func drag(s: float) -> float:
	var g: Dictionary = spec["盯"]
	var a: float = g["领"]
	var b: float = g["停"]
	var c: float = g["赖"]
	var most: float = g["拖"]
	if s < -b: return a * smoothstep(-float(g["从"]), -b, s)
	if s < b: return a - (s + b) * a / b
	if s < c: return -a - (most - a) * (s - b) / (c - b)
	return -most * (1.0 - smoothstep(c, float(g["还"]), s))

## 离她多远 → 有多重。来和走同一条
func weight(d: float) -> float:
	return 1.0 - smoothstep(float(spec["最重"]), float(rule.warn), absf(d))

static func _soft(k: float) -> float:
	return smoothstep(0.0, 1.0, k)

# ================================================================ 看见她
## 站在 feet（世界坐标）会不会被照到
func lit(feet: Vector2) -> bool:
	if _power < 0.9 or not state in [FLY, BACK]: return false
	var p := feet - home
	var fall := (p.y - (at.y - home.y)) / maxf(land(at.x) - at.y, 1.0)
	if fall <= 0.0 or fall > 1.4: return false
	for c in rule.cover: if p.x >= float(c.x0) and p.x <= float(c.x1) and p.y > float(c.feet_below): return false
	return absf(feet.x - lerpf(eye.x, at.x, minf(fall, 1.2))) < lerpf(float(rule.light_top) / 2.0, _low, clampf(fall, 0.0, 1.0))

func _watch(dt: float) -> void:
	var p: CharacterBody2D = main.player
	if p.state == "ground":
		for i in rule.stops.size(): if absf(p.feet().x - home.x - float(rule.stops[i])) < 14.0 and absf(p.feet().y - _stand(i).y) < 14.0: _stop = i
	var fair: bool = not main.busy and not p.frozen and not p.carried and law.carrying == null and law.truce <= 0.0
	if not fair or p.look.disguised() or not lit(p.feet()):
		seen = maxf(seen - dt / float(rule.forget), 0.0)
		return
	var moving: bool = p.look.hide_state() != p.look.FREE or p.state != "ground" or absf(p.velocity.x) > 8.0
	seen += dt / float(rule.seen_move if moving else rule.seen_still)
	if seen >= 1.0: _take()

# ================================================================ 捞起来、放回去
func _go(s: int) -> void:
	state = s
	_st = 0.0

func _take() -> void:
	var p: CharacterBody2D = main.player
	seen = 0.0
	caught_n += 1
	main.busy = true
	p.look.cancel_hide()
	p.locked = false
	p.frozen = true
	p.carried = true
	p.carry_fn = Callable()
	_same = [_stop, _same[1] + 1 if _same[0] == _stop else 1]
	_dark = float(rule.retry.dark)
	if _same[1] >= int(rule.retry.mercy):
		_dark = float(rule.retry.mercy_dark)
		_same[1] = 0
	_from = p.position
	_off0 = _off
	_go(GRAB)
	law.sfx("nav_alert")

## 第 i 个躲的地方，脚站在哪。板桥底下那个站在沟里，别的站在路上
func _stand(i: int) -> Vector2:
	if i < 0: return home + Vector2(rule.retry.first[0], rule.retry.first[1])
	var x: float = home.x + float(rule.stops[i])
	return Vector2(x, land(x))

func _under_bridge(i: int) -> bool:
	return i >= 0 and roof(home.x + float(rule.stops[i])) > 0.0

func _free_her() -> void:
	var p: CharacterBody2D = main.player
	p.carried = false
	p.carry_fn = Callable()
	p.frozen = false
	main.busy = false
	if state == LIFT or state == LOWER:
		main.fade.modulate.a = 0.0
		main.fade.color = _black

## 加起来 3.6 秒：罩住 0.35、提起来 0.75、放下 1.0、头顶停着看 1.5
func _carry(dt: float) -> void:
	var p: CharacterBody2D = main.player
	_st += dt
	var line: float = home.x + float(where(_t)[0])
	match state:
		GRAB:
			var k := _soft(_st / 0.35)
			_low = lerpf(float(rule.light_w) / 2.0, 20.0, k)
			_off = lerpf(_off0, _from.x - line, k)
			p.position = _from + Vector2(0, -3.0 * k)
			if _st >= 0.35:
				_black = main.fade.color
				main.fade.color = main.DUST
				_go(LIFT)
		LIFT:
			var k := minf(_st / 0.75, 1.0)
			p.position = _from + Vector2(sin(_st * 7.0) * 1.5 * k, -3.0 - 74.0 * k * k)          # 先慢后快地离地
			main.fade.modulate.a = _soft((_st - 0.35) / 0.4)
			if _st >= 0.75:
				_from = _stand(_stop)
				_from.y = area.floor_y(_from.x, _from.y, 20.0)
				if not _under_bridge(_stop):               # 画面正蒙着土色：在地上变好，再从半空放下来
					p.position = _from
					p.look.hide_now()
				_off = _from.x - line
				p.position = _from + Vector2(0, -70)
				_place()
				main.snap_cam()
				_go(LOWER)
		LOWER:
			var k := _soft(_st / 0.95)
			_off = _from.x - line
			p.position = _from + Vector2(sin((1.0 - k) * 6.0) * 1.5 * (1.0 - k), -70.0 * (1.0 - k) - 0.5)
			main.fade.modulate.a = 1.0 - _soft(_st / 0.45)
			if _st >= 1.0:
				main.fade.modulate.a = 0.0
				main.fade.color = _black
				p.position = _from + Vector2(0, -0.5)
				_jolt = 9.0
				_go(HOVER)
		HOVER:
			_off = _from.x - line
			_jolt += dt
			for a in ["left", "right", "up", "down", "jump", "hide"]:
				if _jolt < 0.2 or not p._tapped(a): continue
				_jolt = 0.0
				_tip = -1.0 if a == "left" else 1.0 if a == "right" else 0.0
				law.sfx("cup_clink")
			var hop := -5.0 * sin(PI * minf(_jolt / 0.24, 1.0)) if _tip == 0.0 else 0.0
			p.position = _from + Vector2(0, hop - 0.5)
			if _st >= float(rule.retry.hover):
				_free_her()
				if _under_bridge(_stop) or p.look.hide_state() == p.look.FREE:
					p.place(_from + Vector2(0, -0.5))
					if p.look.has_method("let_go"): p.look.let_go()
				else:                                      # 她已经是变好的样子，place() 会把它拆掉，所以只放好位置
					p.position = _from + Vector2(0, -0.5)
					p.safe_pos = p.position
					p.collision_mask = p.MASK_NORMAL
					p.on_path = -1
					p.stood = -1
					p.locked = true
				law.truce = maxf(law.truce, _dark)
				_off0 = _off
				_go(BACK)
				return
	p.look.tick(dt)

## 灯灭一下，亮着飞回刚才的地方
func _home(dt: float) -> void:
	_st += dt
	var sec := maxf(absf(_off0) / float(rule.retry.home_speed), float(rule.retry.home_min))
	_off = _off0 * (1.0 - _soft(_st / sec))
	_low = float(rule.light_w) / 2.0
	_power = maxf(1.0 - _soft(_st / 0.08), _soft((_st - _dark + 0.12) / 0.12))
	if _st >= maxf(sec, _dark):
		_off = 0.0
		_power = 1.0
		_go(FLY)

# ================================================================ 每帧
func _physics_process(dt: float) -> void:
	_clock += dt
	if state in [FLY, BACK]: _t += dt                      # 提着她的时候这一趟先停着
	if state == FLY: _watch(dt)
	elif state == BACK:
		_home(dt)
		_watch(dt)
	if state in [GRAB, LIFT, LOWER, HOVER]: _carry(dt)
	_heave(dt)
	_place()
	var v := (eye.x - _was) / maxf(dt, 0.001)
	if absf(v) > 1500.0: v = 0.0                           # 换到路口上空那一下，线不甩
	_was = eye.x
	_lag_v += (-(_lag + v * 0.11) * 30.0 - _lag_v * 2.2) * dt
	_lag += _lag_v * dt

func _process(dt: float) -> void:
	var p: Vector2 = main.player.feet()
	var want := weight(at.x - p.x) * _level()
	press = move_toward(press, want, dt * (3.0 if absf(want - press) < 0.1 else 1.4))                  # 她被放回路口、换了地方的时候也是慢慢变
	if main.air:
		main.air.press_to(press)
		var q: Dictionary = spec["先后"]
		main.air.hush = lerpf(smoothstep(0.0, float(q["布"]), press), smoothstep(float(q["布回"][0]), float(q["布回"][1]), press), ebb)
	_sing(dt)
	_scare(dt)
	_shiver()
	var mid: Vector2 = area.origin + VIEW / 2.0
	var near := absf(at.x - mid.x) < FAR and absf(at.y + 60.0 - mid.y) < 400.0
	_show(near or press > 0.0)
	if not visible: return
	_beam.position = Vector2(at.x - 120.0, at.y).round()
	_beam.visible = near and _power > 0.0
	_hull.position = eye.round()
	_eye.position = _hull.position
	_drain.visible = press > 0.001
	_drain.position = area.origin
	_sand.visible = press > 0.0
	_sand.position = area.origin
	if near:
		var where_ := _under()
		where_["clock"] = _clock
		_push(_beam, where_)
		if _drain.visible: _push(_drain, where_)
		if _sand.visible: _push(_sand, where_)
		_eye.queue_redraw()
	if press > 0.0:
		var line := _across()
		line["clock"] = _clock
		line["her"] = p.round()
		line["corner"] = area.origin
		line["power"] = _power if near else 0.0
		line["aim"] = roundf(at.x)
		_push(_sand, line)
		_push(_drain, line)
		_push(_drain, {"way": float(way), "dark": _power})
	if _drain.visible: _push(_drain, {"much": press, "corner": area.origin, "lens": eye.round(), "ebb": ebb, "her": p.round(), "power": _power if near else 0.0})
	_push(_rim, {"k": smoothstep(0.35, 0.8, press)})
	_rim.queue_redraw()
	_left += dt
	if _left < BEAT: return
	_left = fmod(_left, BEAT)
	_cast.queue_redraw()
	_dust.queue_redraw()

func _show(on: bool) -> void:
	visible = on

## 灯底下的地和板，给两份着色器
func _under() -> Dictionary:
	var l := eye.round()
	var mid := roundf(at.x)
	var ground := PackedFloat32Array()
	var above := PackedFloat32Array()
	for i in 121:
		var x := mid - 120.0 + i * 2.0
		ground.append(land(x))
		above.append(roof(x))
	return {"lens": l, "aim": mid, "ground_y": land(mid), "half_low": _low, "power": _power, "land": ground, "roof": above}

## 这一屏从左到右的地和顶，每 4 像素一个
func _across() -> Dictionary:
	var ground := PackedFloat32Array()
	var above := PackedFloat32Array()
	for i in 121:
		var x: float = area.origin.x + i * 4.0
		ground.append(land(x))
		above.append(roof(x))
	return {"line_y": ground, "line_top": above}

## 路面：灯底下最低的那层地（板桥底下就是沟底）
func land(x: float) -> float:
	var i := roundi(x)
	if not _land.has(i):
		var low := -INF
		for y in area.floors_at(i):
			var h: float = y - home.y
			if h > float(rule.lens_y) + 90.0 and h < float(rule.lens_y) + 200.0: low = maxf(low, y)
		if low == -INF: return home.y + 408.0              # 路还没算好、出了这一段
		_land[i] = low
	return _land[i]

## 挡住灯的顶：cover 里那两处头上的平台
func roof(x: float) -> float:
	var i := roundi(x)
	if not _roof.has(i):
		var top := 0.0
		for q in _tops: if i >= q[0].x and i <= q[1].x: top = lerpf(q[0].y, q[1].y, (i - q[0].x) / maxf(q[1].x - q[0].x, 1.0))
		_roof[i] = top
	return _roof[i]

func _sing(_dt: float) -> void:
	if _hum == null:
		if DisplayServer.get_name() == "headless" or not ResourceLoader.exists(HUM): return
		_hum = AudioStreamPlayer.new()
		_hum.stream = load(HUM)
		_hum.volume_db = -80.0
		add_child(_hum)
		_hum.play()
	_hum.volume_db = linear_to_db(maxf(press * press, 0.0001)) - 4.0
	_hum.pitch_scale = 0.92 + 0.08 * press

# ================================================================ 画
## 东西的长影子：倒着铺在土坡上，背着飞碟的灯歪过去
func _draw_cast() -> void:
	if press <= 0.0 or _power <= 0.0: return
	var view := Rect2(area.origin, VIEW).grow(50.0)
	var look: Node2D = main.player.look
	for n in [look.get("_fake"), look.get("_spr")]: if n is Sprite2D and n.is_visible_in_tree(): _throw(n, main.player.feet() + Vector2(0, 1), view)
	for group in [main.residents, main.patrols]:
		for n in group: if is_instance_valid(n) and n.look: _throw(n.look._spr, n.position, view)
	if area.town:
		for p in area.town.props:
			if p.node == null or str(p.spec.get("house", "")) != "" or not is_instance_valid(p.node): continue
			var size: Vector2 = p.node.texture.get_size()
			_throw(p.node, p.node.position + Vector2(size.x / 2.0, size.y), view)

func _throw(s: Sprite2D, foot: Vector2, view: Rect2) -> void:
	if s == null or s.texture == null or s.centered or not view.has_point(foot) or absf(land(foot.x) - foot.y) > 14.0: return
	var q: Dictionary = spec["长影"]
	var st: float = lerpf(q["长"][0], q["长"][1], press)
	var lean: float = clampf((foot.x - eye.x) / 150.0, -1.0, 1.0) * float(q["歪"]) * press
	var from: Rect2 = s.region_rect if s.region_enabled else Rect2(Vector2.ZERO, s.texture.get_size())
	var p: Vector2 = (s.global_position + s.offset).round()
	from.size.y = minf(from.size.y, foot.y - p.y)                  # 脚底下面的不要
	if from.size.y <= 0.0: return
	var up := foot.y - p.y
	var flip := s.flip_h
	_cast.draw_set_transform_matrix(Transform2D(Vector2(-1.0 if flip else 1.0, 0), Vector2(-lean * st, -st), Vector2(p.x + (from.size.x if flip else 0.0) + lean * st * up, foot.y + st * up)))
	_cast.draw_texture_rect_region(s.texture, Rect2(Vector2.ZERO, from.size), from, Color(hue["影"], float(q["深"]) * press * s.modulate.a))
	_cast.draw_set_transform_matrix(Transform2D.IDENTITY)

static func _h(n: float) -> float:
	var v := sin(n * 12.9898) * 43758.5453
	return v - floorf(v)

## 沙：三层一共几颗算好，一颗一个小方块，位置和颜色都在着色器里算
func _sow() -> void:
	var layers: Array = spec["沙"]
	var a := PackedVector4Array()
	var b := PackedVector3Array()
	var all := 0
	for g: Dictionary in layers:
		a.append(Vector4(float(g["隔"]), float(g["叠"]), float(g["高"]), float(g["命"])))
		b.append(Vector3(float(g["大"]), float(g["浓"]), float(all)))
		all += (ceili(VIEW.x / float(g["隔"])) + 5) * int(g["叠"])
	var quad := ArrayMesh.new()
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = PackedVector2Array([Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)])
	arr[Mesh.ARRAY_TEX_UV] = PackedVector2Array([Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)])
	arr[Mesh.ARRAY_INDEX] = PackedInt32Array([0, 1, 2, 0, 2, 3])
	quad.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr, [], {}, Mesh.ARRAY_FLAG_USE_2D_VERTICES)
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_2D
	many.mesh = quad
	many.instance_count = all
	for i in all: many.set_instance_transform_2d(i, Transform2D.IDENTITY)
	many.custom_aabb = AABB(Vector3(-20, -20, -1), Vector3(VIEW.x + 40.0, VIEW.y + 40.0, 2))          # 位置在着色器里才有，告诉它一直在屏幕上
	_sand = MultiMeshInstance2D.new()
	_sand.multimesh = many
	_sand.z_index = area.chen_z + 4
	var m := ShaderMaterial.new()
	m.shader = load("res://scripts/drone_dust.gdshader")
	_sand.material = m
	add_child(_sand)
	_push(_sand, {"lay_a": a, "lay_b": b, "near_far": Vector2(float(spec["最重"]), float(rule.warn)), "home_x": home.x, "bright": hue["沙亮"], "dim": hue["沙暗"]})

## 灯扫过她变成的东西：微微发抖
func _shiver() -> void:
	var look: Node2D = main.player.look
	var fake: Sprite2D = look.get("_fake") as Sprite2D
	var on: bool = fake != null and state in [FLY, HOVER, BACK] and look.disguised() and (state == HOVER or lit(main.player.feet()))
	var beat := floorf(_clock / 0.1)
	_totter(fake if on and state == HOVER else null)
	if on:
		_shook = fake
		fake.offset.x = (1.0 if _h(beat) > 0.5 else -1.0) if _h(beat + 0.3) < float(spec["先后"]["抖"]) else 0.0
	elif is_instance_valid(_shook):
		_shook.offset.x = 0.0
		_shook = null

## 头顶停着的时候按了键：罐子踮着底边，左一下右一下晃，越晃越小，自己站稳。只歪样子，不还原
func _totter(fake: Sprite2D) -> void:
	if fake == null:
		if is_instance_valid(_tilted):
			_tilted.position = _seat
			_tilted.rotation = 0.0
		_tilted = null
		return
	if _tilted != fake:
		_tilted = fake
		_seat = fake.position
	var a := 0.0
	if _jolt < 1.1: a = (_tip * 0.26 if _tip != 0.0 else 0.09) * exp(-3.2 * _jolt) * sin(14.0 * _jolt)
	var foot := Vector2(5.0 * signf(a), 0.0)                  # 往哪边歪就踮着哪边的底
	fake.rotation = a
	fake.position = foot + (_seat - foot).rotated(a)

## 她变成的东西的亮边，盖在人那一层上头一点
func _draw_rim() -> void:
	var look: Node2D = main.player.look
	var fake: Sprite2D = look.get("_fake") as Sprite2D
	if press < 0.35 or fake == null or fake.texture == null or not fake.is_visible_in_tree() or not look.disguised(): return
	_rim.draw_set_transform((fake.global_position + fake.offset).round(), fake.rotation)
	_rim.draw_texture(fake.texture, Vector2.ZERO)
	_rim.draw_set_transform(Vector2.ZERO)

## 歇着的鸟：它一进 520 像素就全飞了，背着它飞；它走了，颜色和布都回来以后，再从同一边滑回来落下。刚落下、它还在远处晃，先不理
func _scare(dt: float) -> void:
	var d: float = at.x - main.player.position.x
	var away := d * way > 0.0
	if _flee < 0.0:
		_rest += dt
		if press > 0.0 and not away and (_rest > 1.5 or absf(d) < 300.0):
			_flee = 0.0
			_back = -1.0
			_flee_way = -signf(d)
		return
	_flee += dt
	if _back >= 0.0:
		_back += dt
		if _back > 3.4:
			_flee = -1.0
			_rest = 0.0
	elif _flee > 3.0 and (press <= 0.0 or away and absf(d) > float(spec["先后"]["鸟回"])): _back = 0.0

func _draw_birds() -> void:
	var c: Color = hue["鸟"]
	var spots: Array = spec["鸟"]
	for i in spots.size():
		var p := home + Vector2(spots[i][0], spots[i][1])
		var go := _flee - 0.12 * i - 0.25 * _h(i + 3.0)
		if _back >= 0.0: go = minf(go, 2.6 * (1.0 - _soft((_back - 0.2 * i) / 2.2)))
		if go <= 0.0:
			_dust.draw_rect(Rect2(p + Vector2(-1, -2), Vector2(3, 2)), c)
			_dust.draw_rect(Rect2(p + Vector2(1 if _h(i) > 0.5 else -2, -3), Vector2(2, 1)), c)
			continue
		if go > 8.0: continue
		p = (p + Vector2(_flee_way * (26.0 * go + 34.0 * go * go), -58.0 * go - 10.0 * go * go + 4.0 * sin(go * 9.0 + i) * minf(go, 1.0))).floor()
		var up: Array = WING[(int(go * 10.0) + i) % 4]
		for dx in 5: _dust.draw_rect(Rect2(p.x + dx - 2, p.y + up[dx], 1, 1), c)

## 机身只画一次，以后整个挪
func _draw_hull() -> void:
	if ResourceLoader.exists(PIC):
		var o: Array = spec.get("图", {}).get("灯心", [48, 38])
		_hull.draw_texture(load(PIC), -Vector2(o[0], o[1]))
		return
	var b: Dictionary = spec["机身"]
	for r in b["行"]: _hull.draw_rect(Rect2(r[1], r[0], r[2] - r[1], 1), hue[r[3]])
	for r in b["块"]: _hull.draw_rect(Rect2(r[0], r[1], r[2], r[3]), hue[r[4]])

## 底下的大眼睛：一圈慢慢转，瞳仁盯着她；快看见她的时候眼睛发红。还有拖着的两截断线
func _draw_eye() -> void:
	var b: Dictionary = spec["机身"]
	var wires: Array = b["线"]
	for i in wires.size():
		var w: Dictionary = wires[i]
		for j in int(w["长"]): _eye.draw_rect(Rect2(float(w.x) + roundf(_lag * pow(j / 10.0, 1.5) + sin(_clock * 2.1 + i) * j / 16.0), float(w.y) + j, 1, 1), hue["深"])
	var e: Dictionary = b["眼"]
	var hot := clampf(seen, 0.0, 1.0) if state in [FLY, BACK] else 1.0 if state == GRAB else 0.0
	var bright := 0.35 + 0.65 * _power
	for q in [[0, "深"], [2, "圈"], [4, "眼暗"], [5, "眼"]]:
		var r := int(e.r) - int(q[0])
		var c: Color = hue[q[1]]
		if q[0] >= 4: c = c.lerp(Color("ff5a2a"), hot * 0.75) * Color(bright, bright, bright)
		for j in range(-r, r + 1):
			var w := int(sqrt(r * r - j * j) + 0.5)
			_eye.draw_rect(Rect2(-w, float(e.y) + roundf(j * 0.8), 2 * w + 1, 1), c)
	for n in 8:
		var q := _clock * (0.9 + 2.0 * hot) + n * PI / 4.0
		_eye.draw_rect(Rect2(roundf(cos(q) * (e.r - 2)), float(e.y) + roundf(sin(q) * (e.r - 2) * 0.8), 1, 1), hue["深"])
	_lid = roundi(3.0 * (1.0 - smoothstep(45.0, 90.0, absf(at.x - main.player.position.x)))) if state in [FLY, HOVER] and main.player.look.disguised() else 0
	if state == HOVER and _jolt < 0.18: _lid = 6                 # 它眨一下眼
	var wide := int(e.r) - 5
	for r in _lid:                                             # 眯起眼
		var w := int(sqrt(maxf(wide * wide - (wide - r) * (wide - r), 0.0)) + 1.5)
		for sgn: float in [-1.0, 1.0]: _eye.draw_rect(Rect2(-w, float(e.y) + sgn * roundf((wide - r) * 0.8), 2 * w + 1, 1), hue["圈"])
	var d: float = main.player.position.x - eye.x
	var p := Vector2(roundf(3.0 * (clampf(d / 45.0, -1.0, 1.0) if absf(d) < (190.0 if d * way < 0.0 else 110.0) and _level() > 0.5 else way * 0.8)), float(e.y) + 1.0)
	var past: float = (at.x - main.player.position.x) * way
	if _lid > 0 and past > -22.0 and past < 30.0:              # 正盯着她：瞳仁缩一下
		_eye.draw_rect(Rect2(p + Vector2(-1, -1), Vector2(3, 3)), hue["瞳"])
		return
	_eye.draw_rect(Rect2(p + Vector2(-1, -2), Vector2(3, 5)), hue["瞳"])
	_eye.draw_rect(Rect2(p + Vector2(-2, -1), Vector2(5, 3)), hue["瞳"])
	_eye.draw_rect(Rect2(p + Vector2(1, -2), Vector2(1, 1)), hue["亮"])
