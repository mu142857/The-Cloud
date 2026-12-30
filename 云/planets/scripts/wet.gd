extends Node2D
## 她和水：从水帘、泉水、旧渠口底下过，水打在帽子上溅开；坐过木盆、让浪冲过，身上是湿的，帽檐和触手往下滴，走过去留一串湿脚印，十几秒里自己干。
## 水面：她从高处落在水边，震下去一两粒渣，打出小圈；盆坐上去、漂着、跳下来，水往两边让；水窖那只木盆里的水会晃。
## 倒影：水窖和凉沟的水道本来照不见她，这里补上，算法和 sun.gd 的 _dip_at 一样，用同一个 sun_dip.gdshader。暗渠的归 sun.gd，泉眼的归 lianggou.gd，那两份不碰。
## 数和遮罩 → data/wet.json、art/newlook/wet/，tools/wet_make.py 出的。图还没导入就不画倒影，别的照常。
## underfoot.gd 建，坐标是世界坐标。只管看的，不碰能不能走。预览 → ../云/tools/sand_town/水/看水.py，算法照抄这里。

const CANAL := preload("res://planets/scripts/under.gd")
const FORD_STEPS := Rect2(2564, -1129, 25, 16)
const DATA := "res://planets/data/wet.json"
const DIP := preload("res://planets/scripts/sun_dip.gdshader")
const RING := "res://planets/art/newlook/lianggou/水圈.png"      # 十二格一圈，泉眼原来那套
# 复用倒影的水面遮罩。暗渠每块宽 1200，镜头宽 480，跨缝时最多同时看到两块。
# 绕过系在岸边的木盆时，尾流可能扫到栈桥、土坡上，只让它落在真正露出的水面。
const CLIP := """
shader_type canvas_item;
render_mode unshaded;
uniform sampler2D ford : filter_nearest;
uniform vec2 ford_at;
uniform sampler2D water0 : filter_nearest;
uniform sampler2D water1 : filter_nearest;
uniform vec4 box0;
uniform vec4 box1;
varying vec2 at;
void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy;
}
bool dry(sampler2D water, vec4 box) {
	vec2 p = floor(at - box.xy);
	if (p.x < 0.0 || p.y < 0.0 || p.x >= box.z || p.y >= box.w) return false;
	return texelFetch(water, ivec2(p), 0).r == 0.0;
}
void fragment() {
	// 淘家坡头这段后来添的浅滩，八格共用第一格的轮廓。
	ivec2 q = ivec2(floor(at - ford_at));
	ivec2 size = textureSize(ford, 0);
	bool crossing = q.x >= 0 && q.y >= 0 && q.x < size.x && q.y < size.y / 8 && texelFetch(ford, q, 0).a > 0.0;
	if (!crossing && (dry(water0, box0) || dry(water1, box1))) discard;
}
"""
const RING_SIZE := Vector2(52, 16)
const RING_MID := Vector2(26, 7)
const RING_MS := 0.09
const INK: Array[Color] = [Color8(150, 190, 168), Color8(226, 236, 206)]      # 水珠：身子、头上那一格亮
const DARK := Color(0.10, 0.06, 0.05)      # 湿了的地
const G := 420.0
const DRY := 14.0                    # 湿透了几秒干
const DEEP := 48.0                   # 倒影往水里画多深，和 sun.gd 一样
const HAT := [[8.0, 0.0], [16.0, 11.0]]      # 离正中多远以内，比头顶低几格：帽顶、帽檐
const MOST := 48                     # 水珠最多几颗
const PRINTS := 16                   # 湿脚印最多几个；滴湿的点另算，不许把脚印挤掉
const SPOTS := 12
const APART := 9

var area: Node2D
var main: Node
var player: Node2D
var feet: Node2D                     # underfoot.gd
var spec: Dictionary
var wet := 0.0                       # 身上多湿，0～1
var above := 0.0                     # 帽子上还有多少水：从上头淋的才有
var drops: Array = []                # [x, y, vx, vy, 落到哪一行, 落在什么上：地 / 水 / 渣, 颜色]
var rings: Array = []                # [x, y, 几秒了, 走到第几格为止, 多亮, 颜色乘多少]
var marks: Array[Dictionary] = []    # 湿脚印、滴湿的点：{x, ys, half, t, life, k}
var tubs: Array = []                 # 水窖那只盆里的晃动：[第几只, 几秒了, 多大]
var stats := {"us": 0, "said": 0}
var _home := Vector2.ZERO
var _front := Node2D.new()           # 水珠在她前头
var _face := Node2D.new()            # 水圈贴着水面
var _clip := ShaderMaterial.new()
var _ring: Texture2D
var _mirrors: Array[Dictionary] = []      # {what, tex, box, dips: {格子 → 节点}, on: 哪张}
var _due := {}                       # 哪一列水 → 还有几秒打下来一下
var _next := 0.0
var _air := false
var _vy := 0.0
var _was_y := 0.0
var _tub_in := false                 # 坐在盆里了
var _tub: Dictionary = {}
var _wading := false
var _tub_x := 0.0
var _hush := {}
var _t := 0.0
var _tips: Node2D

func build(a: Node2D, under: Node2D) -> void:
	area = a
	main = a.main
	player = main.player
	feet = under
	name = "水"
	spec = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	_home = area.book.home_at
	process_physics_priority = 12        # 她走完、touch.gd 和 underfoot.gd 也算完
	process_priority = 91                # 在 sun.gd 后面
	z_index = area.chen_z - int(area.town.Z.player) + int(area.town.Z.out_prop)
	z_as_relative = false
	set_meta("speed", Vector2.ONE)
	for q: Array in [[_front, area.chen_z + 1, _draw_front], [_face, area.chen_z - 1, _draw_face]]:
		q[0].z_as_relative = false
		q[0].z_index = q[1]
		q[0].draw.connect(q[2])
		add_child(q[0])
	if ResourceLoader.exists(RING): _ring = load(RING)
	var shader := Shader.new()
	shader.code = CLIP
	_clip.shader = shader
	_clip.set_shader_parameter("ford", CANAL.FORD)
	_clip.set_shader_parameter("ford_at", _home + CANAL.FORD_AT)
	_mirror("窖", spec["倒影"]["窖"])
	if area.gou:
		for k: String in spec["倒影"]["道"]: _mirror(k, spec["倒影"]["道"][k])

func _physics_process(dt: float) -> void:
	var t0 := Time.get_ticks_usec()
	_t += dt
	var busy := not (drops.is_empty() and rings.is_empty() and marks.is_empty() and tubs.is_empty())
	if _tips != player.look:
		_tips = player.look
		if _tips.has_signal("touched") and not _tips.touched.is_connected(_tip): _tips.touched.connect(_tip)
	var f: Vector2 = player.feet()
	_wade(f)
	_soak(dt, f)
	_boats(dt)
	_wave_gone()
	_fall(f)
	wet = maxf(wet - dt / DRY, 0.0)
	above = maxf(above - dt / 5.0, 0.0)
	_drip(dt, f)
	_step(dt)
	if busy or not (drops.is_empty() and rings.is_empty() and marks.is_empty() and tubs.is_empty()):
		queue_redraw()
		_front.queue_redraw()
		_face.queue_redraw()
	stats.us = Time.get_ticks_usec() - t0

# ---------------------------------------------------------------- 水在哪
static func _line(l: Array, x: float) -> float:
	for i in range(1, l.size()):
		if x <= l[i][0]: return lerpf(l[i - 1][1], l[i][1], clampf((x - l[i - 1][0]) / (l[i][0] - l[i - 1][0]), 0.0, 1.0))
	return l[-1][1]

## 站在 at 的人脚跟前有没有水：水面在哪一行（世界坐标），没有是 INF
func surface(at: Vector2) -> float:
	var p := at - _home
	for w: Dictionary in spec["水面"]:
		var l: Array = w["线"]
		if p.x < l[0][0] or p.x > l[-1][0]: continue
		var y := _line(l, p.x)
		if w.has("高") and is_instance_valid(area.gou) and not area.gou.low(): y -= float(w["高"]) - area.gou.sunk()
		if y - p.y > -4.0 and y - p.y < 18.0: return y + _home.y
	return INF

## 水面上一圈。big：走到第几格为止，4 是一滴，5 是一粒渣，11 是整套
func ripple(x: float, y: float, big := 11, k := 1.0) -> void:
	if rings.size() < 14 and _sees(Vector2(x, y)): rings.append([x, y, 0.0, big, k, _tone(Vector2(x, y) - _home)])

## 水圈在这儿的颜色乘多少：地底下的水黑，圈照原色画就像在发光
func _tone(p: Vector2) -> Color:
	for w: Dictionary in spec["水面"]:
		var l: Array = w["线"]
		if p.x < l[0][0] or p.x > l[-1][0] or absf(_line(l, p.x) - p.y) > 60.0: continue
		return Color.WHITE if p.x > float(w.get("亮从", INF)) else Color(w["圈"][0], w["圈"][1], w["圈"][2])
	return Color.WHITE

func _sees(p: Vector2) -> bool:
	return Rect2(main.cam_pos, main.VIEW).grow(40.0).has_point(p)

# ---------------------------------------------------------------- 怎么湿的
## 从淘家往下，第三块踏石淹在水里。上面那条干路、跳过去、坐盆顺流都不踩水。
func _wade(f: Vector2) -> void:
	var was := _wading
	_wading = not player.carried and player.state == "ground" and FORD_STEPS.has_point(f - _home)
	if not _wading: return
	wet = maxf(wet, 0.24)
	if was: return
	ripple(f.x, f.y + 2.0, 6, 0.65)
	for i in 4:
		var side := 1.0 if i % 2 == 0 else -1.0
		_toss(f.x + side * 4, f.y, side * randf_range(14, 32), -randf_range(34, 62), f.y + 2, "水")
	_say("splash_in", -23, 1.45, 0.35)

## 从落下来的水底下过：打在帽子上，溅开几颗
func _soak(dt: float, f: Vector2) -> void:
	if player.carried: return
	var tall: float = player.look.tall() * (0.72 if player.duck else 1.0)
	var fake: Variant = player.look.get("_fake")
	var thing: bool = fake is Sprite2D and fake.visible and fake.texture != null      # 变成了东西：照那件东西的外形溅
	if thing: tall = 72.0
	for i in spec["淋"].size():
		var q: Dictionary = spec["淋"][i]
		if f.y - _home.y < float(q["上"]) + 8.0 or f.y - _home.y - tall > float(q["下"]): continue
		for x: float in q["列"]:
			var dx: float = x + _home.x - f.x
			if absf(dx) > (48.0 if thing else HAT[1][0]): continue
			var hit := _crown(fake, f.x + dx) if thing else f.y - tall + float(HAT[0][1] if absf(dx) <= HAT[0][0] else HAT[1][1])
			if hit == INF: continue                                # 这一列打不着它
			var key := Vector2i(i, int(x))
			_due[key] = float(_due.get(key, 0.0)) - dt
			if _due[key] > 0.0: continue
			_due[key] = float(q["隔"]) * randf_range(0.6, 1.4)
			var top := maxf(hit, _home.y + float(q["上"]))
			for n in randi_range(2, 3): _toss(f.x + dx, top, randf_range(-1.0, 1.0) * 34.0 + clampf(dx, -16.0, 16.0) * 1.2, -randf_range(18.0, 52.0), f.y)
			wet = minf(wet + float(q["湿"]), 1.0)
			above = minf(above + 0.25, 1.0)
			_say("water_drop", -25.0, randf_range(1.25, 1.5), 0.22)

## 变成的那件东西，世界坐标 x 这一列最上头是哪一行，空的是 INF。一张图只量一回
var _crown_of: Texture2D
var _crowns := PackedInt32Array()
func _crown(s: Sprite2D, x: float) -> float:
	if s.texture != _crown_of:
		_crown_of = s.texture
		_crowns.clear()
		var im := s.texture.get_image()
		if im != null and im.is_compressed(): im.decompress()
		for i in (im.get_width() if im != null else 0):
			var y := 0
			while y < im.get_height() and im.get_pixel(i, y).a < 0.5: y += 1
			_crowns.append(y if y < im.get_height() else -1)
	var i := int(x - s.global_position.x)
	if i < 0 or i >= _crowns.size() or _crowns[i] < 0: return INF
	return s.global_position.y + _crowns[i]

## 木盆：坐进去水往两边一让，漂着船头分水，跳出来带起一把水
func _boats(dt: float) -> void:
	for u: Node2D in area.unders:
		var on: bool = u.riding() and u._hop >= 1.0
		if on:
			_tub = {"u": u, "b": u._ride}
			var x: float = u.at.x + _tub.b.x
			var y: float = u.at.y + u._top(_tub.b.x) + u.bypass(_tub.b) + 7.0
			if not _tub_in:
				_tub_in = true
				_tub_x = x
				_plunge(x, y, 8, 40.0)
				_say("splash_in", -15.0, 1.12, 0.3)
			elif absf(x - _tub_x) > lerpf(30.0, 20.0, clampf(float(_tub.b.v) / 200.0, 0.0, 1.0)):      # 越快分得越密
				ripple(x + signf(x - _tub_x) * 20.0, y + 2.0, 6, 0.6)
				if _tub.b.v > 90.0:
					ripple(x + 21, y + 1, 4, .85)    # 尾流从盆后散开，盆速慢下来就收掉
				for lip in u.spec.tub.bumps:
					if _tub_x > u.at.x + lip - 26 and x <= u.at.x + lip - 26:
						_plunge(x, y, 12, 90.0)
						_say("splash_in", -14.0, .92, .3)
				_tub_x = x
			wet = maxf(wet, 0.55)
			return
	if not _tub_in: return
	_tub_in = false
	if not is_instance_valid(_tub.u) or player.state == "climb": return
	_plunge(player.position.x, _tub.u.at.y + _tub.u._top(_tub.b.x) + _tub.u.bypass(_tub.b) + 7.0, 10, 58.0)
	wet = maxf(wet, 0.7)
	_say("splash_in", -17.0, 1.25, 0.3)

func _plunge(x: float, y: float, n: int, up: float) -> void:
	ripple(x, y + 3.0, 11, 0.9)
	for i in n:
		var side := 1.0 if i % 2 == 0 else -1.0
		_toss(x + side * randf_range(18.0, 24.0), y, side * randf_range(8.0, 34.0), -up * randf_range(0.5, 1.2), y + randf_range(1.0, 6.0), "水")

## 渠尾那道浪把她冲过一回，放手的时候湿透了
func _wave_gone() -> void:
	var law: Variant = main.people.get("law") if is_instance_valid(main.people) else null
	var fl: Variant = law.get("flood") if is_instance_valid(law) else null
	if not is_instance_valid(fl): return
	if fl._her.is_empty(): return
	wet = 1.0
	above = 1.0

# ---------------------------------------------------------------- 落在水边
## 从高处落在水边的路上，路沿震下去一两粒渣，掉进水里
func _fall(f: Vector2) -> void:
	var free: bool = not player.carried and player.state != "climb" and absf(f.y - _was_y) < 24.0
	if free and _air and player.state == "ground" and _vy > 130.0:
		var y := surface(f)
		if y != INF and y > f.y - 1.0:
			var c: Color = feet._soil(roundi(f.x)).darkened(0.25)
			for i in clampi(int(_vy / 110.0), 1, 3):
				var side := 1.0 if i % 2 == 0 else -1.0
				_toss(f.x + side * randf_range(4.0, 14.0), f.y + 1.0, side * randf_range(4.0, 16.0), -randf_range(12.0, 34.0), y + _sill(f.x, y) + randf_range(4.0, 9.0), "渣", c)
		for i in spec["盆"].size():
			var q: Array = spec["盆"][i]
			if absf((q[0] + q[1]) * 0.5 + _home.x - f.x) < 60.0 and absf(q[2] + _home.y - f.y) < 40.0: tubs.append([i, 0.0, clampf(_vy / 260.0, 0.4, 1.0)])
	_air = player.state == "air"
	_vy = player.velocity.y
	_was_y = f.y

# ---------------------------------------------------------------- 滴水、湿脚印
func _drip(dt: float, f: Vector2) -> void:
	if wet < 0.05 or player.carried or player.look.disguised() or not _sees(f): return
	_next -= dt
	if _next > 0.0: return
	_next = lerpf(0.85, 0.10, sqrt(wet)) * randf_range(0.6, 1.4)
	if above > 0.1 and randf() < 0.4:                              # 帽檐两头
		var side := 1.0 if randf() < 0.5 else -1.0
		_toss(f.x + side * randf_range(13.0, 16.0), f.y - player.look.tall() + 13.0, player.velocity.x * 0.25, 0.0, INF)
	else: _toss(f.x + randf_range(-15.0, 15.0), f.y - randf_range(5.0, 15.0), player.velocity.x * 0.3, 0.0, INF)

## 一颗水珠。low = 落到哪一行没，INF = 自己找：水边的有三成多从路沿外头掉进水里
func _toss(x: float, y: float, vx: float, vy: float, low: float, on := "地", c := INK[0]) -> void:
	if drops.size() >= MOST: return
	if low == INF:
		var f: Vector2 = player.feet()
		var water := surface(f) if player.state == "ground" else INF
		if water != INF and randf() < 0.36:
			low = water + _sill(x, water) + randf_range(5.0, 11.0)
			on = "水"
		else:
			low = INF
			for q: float in area.floors_at(x): if q >= f.y - 9.0 and q < low: low = q
			if low == INF or low > y + 260.0: low = y + 260.0
	drops.append([x, y, vx, vy, low, on, c])

func _step(dt: float) -> void:
	for q: Array in drops:
		q[3] += G * dt
		q[2] -= q[2] * 1.6 * dt
		q[0] += q[2] * dt
		q[1] += q[3] * dt
		if q[1] < q[4]: continue
		match str(q[5]):
			"地": _spot(roundi(q[0]), q[4])
			_:
				ripple(q[0], q[4], 5 if q[5] == "渣" else 4, 0.8)
				_say("water_drop", -21.0 if q[5] == "渣" else -26.0, randf_range(0.95, 1.2), 0.3)
	drops = drops.filter(func(q: Array) -> bool: return q[1] < q[4])
	for r: Array in rings: r[2] += dt
	rings = rings.filter(func(r: Array) -> bool: return r[2] < (r[3] + 1) * RING_MS)
	for m in marks: m.t += dt
	marks = marks.filter(func(m: Dictionary) -> bool: return m.t < m.life)
	for q: Array in tubs: q[1] += dt
	tubs = tubs.filter(func(q: Array) -> bool: return q[1] < 1.6)

## 一滴落在地上：一格深点，两秒多干
func _spot(x: int, y: float) -> void:
	for m in marks: if absi(m.x - x) <= m.half and absf(m.ys[0] - y) < 6.0: return
	_mark(x, 0, 0.5, 2.4)

func _mark(x: int, half: int, k: float, life: float) -> void:
	if player.state != "ground" or not feet._deck().is_empty(): return      # 会沉的木板上不留：板子一动就对不上
	var ys := PackedFloat32Array()
	for i in range(-half, half + 1): ys.append(feet._top(x + i))
	if ys.has(INF): return
	var same := marks.filter(func(m: Dictionary) -> bool: return (m.half == 0) == (half == 0))
	if same.size() >= (SPOTS if half == 0 else PRINTS): marks.erase(same[0])
	marks.append({"x": x, "ys": ys, "half": half, "t": 0.0, "life": life, "k": k})

func _tip(at: Vector2, what: String, _power: float) -> void:
	if not is_inside_tree() or wet < 0.08 or not what in ["step", "land"] or player.carried or player.look.disguised(): return
	var x := roundi(at.x)
	for m in marks:
		if m.half == 0 or absi(m.x - x) >= APART: continue
		if absi(m.x - x) < 3: m.t = minf(m.t, 0.3)      # 踩在老印子上：重新湿
		return
	_mark(x, 4 if wet > 0.45 else 3, clampf(0.4 + wet * 0.5, 0.0, 0.75), 2.6 + 4.0 * wet)

# ---------------------------------------------------------------- 画
func _draw() -> void:
	for m in marks:
		var u: float = m.t / m.life
		var wide: float = m.half * (1.0 - smoothstep(0.45, 1.0, u)) + 0.5
		var k: float = m.k * (1.0 - smoothstep(0.35, 1.0, u))
		for i in range(-m.half, m.half + 1):
			var inn := wide - absf(i) + 0.4 - absf(sin((m.x + i) * 5.7)) * 0.9      # 边上参差，从两头往里干
			if inn < 0.0: continue
			var y: float = m.ys[i + m.half]
			draw_rect(Rect2(m.x + i, y, 1, 1), Color(DARK, k))
			if inn > 1.2: draw_rect(Rect2(m.x + i, y + 1.0, 1, 1), Color(DARK, k * 0.7))
	for q: Array in tubs:                       # 盆里的水：一道亮从中间往两头走，碰到沿折回来，越来越淡
		var b: Array = spec["盆"][q[0]]
		var mid: float = (b[0] + b[1]) * 0.5
		var half: float = (b[1] - b[0]) * 0.5 - 1.0
		var far := pingpong(q[1] * 26.0, half)
		var k: float = q[2] * exp(-q[1] * 2.2)
		for s: float in [-1.0, 1.0]: draw_rect(Rect2(roundf(_home.x + mid + s * far) - 1.0, _home.y + b[2] - (1.0 if k > 0.45 else 0.0), 3, 1), Color(INK[1], k))

func _draw_front() -> void:
	for q: Array in drops:
		var at := Vector2(roundf(q[0]), roundf(q[1]))
		if q[5] == "渣":
			_front.draw_rect(Rect2(at - Vector2(0, 1), Vector2.ONE), q[6])
			continue
		var long := clampf(roundf(q[3] * 0.016), 1.0, 4.0)      # 落得快就拉长
		_front.draw_rect(Rect2(at - Vector2(0, long), Vector2(1, long)), Color(q[6], 0.85))
		_front.draw_rect(Rect2(at - Vector2(0, 1), Vector2.ONE), INK[1])

func _clip_rings() -> void:
	var n := 0
	if not rings.is_empty() and is_instance_valid(main.air) and is_instance_valid(main.air.sun):
		var sun: Node2D = main.air.sun
		var view := Rect2(main.cam_pos - sun.home, main.VIEW).grow(32)
		for w in sun._wet():
			if not view.intersects(w.box): continue
			var origin: Vector2 = w.box.position + sun.home
			_clip.set_shader_parameter("water%d" % n, w.tex)
			_clip.set_shader_parameter("box%d" % n, Vector4(origin.x, origin.y, w.box.size.x, w.box.size.y))
			n += 1
			if n == 2: break
	for i in range(n, 2):
		_clip.set_shader_parameter("water%d" % i, null)
		_clip.set_shader_parameter("box%d" % i, Vector4.ZERO)
	_face.material = _clip if n else null

func _draw_face() -> void:
	if _ring == null: return
	_clip_rings()
	for r: Array in rings:
		var c := int(r[2] / RING_MS)
		var left: float = 1.0 - r[2] / ((r[3] + 1) * RING_MS)
		_face.draw_texture_rect_region(_ring, Rect2((Vector2(r[0], r[1]) - RING_MID).round(), RING_SIZE), Rect2(Vector2(0, c * RING_SIZE.y), RING_SIZE), Color(r[5], r[4] * minf(left * 2.5, 1.0)))

# ---------------------------------------------------------------- 倒影
func _mirror(what: String, q: Dictionary) -> void:
	for p: String in q["图"]: if not ResourceLoader.exists(p): return
	_mirrors.append({"what": what, "q": q, "tex": q["图"].map(func(p: String) -> Texture2D: return load(p)), "box": area.v([q["框"][0], q["框"][1]]), "size": area.v([q["框"][2], q["框"][3]]), "dips": {}})

func _process(_dt: float) -> void:
	var air: Node = main.air
	if not is_instance_valid(air) or not is_instance_valid(air.sun): return
	var view := Rect2(main.cam_pos - _home, main.VIEW).grow(60.0)
	for m in _mirrors:
		var on: bool = view.intersects(Rect2(m.box, m.size))
		var down := 0.0
		var beat := 0
		if on and m.what == "窖":
			var sway: Array = m.q["格"]
			beat = int(sway[int(area.stream._sway / 0.1) % sway.size()])
		elif on:
			var open: bool = area.gou.low()
			on = open == (m.what == "open")
			down = 0.0 if open or m.q.get("定", false) else float(area.gou.sunk())      # 定：石头那边的低水，不跟着高水往下落
			beat = int(area.stream._sway * 1000.0 / float(m.q["毫秒"])) % 8
		for n: Node2D in m.dips.values():
			RenderingServer.canvas_item_clear(n.get_canvas_item())
			n.material.set_shader_parameter("water", m.tex[beat / 8])
			n.material.set_shader_parameter("frame", float(beat % 8))
			n.material.set_shader_parameter("box", Vector4(m.box.x, m.box.y + down, m.size.x, m.size.y))
		if not on: continue
		for b in air.sun.bodies: _dip(m, b, beat, down)

## 照 sun.gd 的 _shadows、_dip、_dip_at：脚底在哪、离地多高、图里哪一格，一行都不另想
func _dip(m: Dictionary, b: Variant, beat: int, down: float) -> void:
	if not is_instance_valid(b.spr) or b.stay or b.room >= 0.5 or not b.spr.is_visible_in_tree(): return
	var spr: Sprite2D = b.spr
	var c: Vector4 = b.cell
	var p := (spr.global_position + Vector2(c.x - 1.0 - c.z if spr.flip_h else c.z, c.w)).round()
	var half := maxf(c.z, c.x - c.z) + 12.0
	var l := p - _home
	if l.x + half < m.box.x or l.x - half > m.box.x + m.size.x or absf(l.y - m.box.y) > 120.0: return
	var up := 0.0
	if b.ground.is_valid():
		var g: float = b.ground.call(p.x)
		if g < INF:
			up = maxf(roundf(g) - p.y, 0.0)
			p.y += up
	var top := surface(p)
	if top == INF and m.what != "窖": top = _brim(p)
	if top == INF: return
	var a := surface(p + Vector2(-half, 0)) - top
	var e := surface(p + Vector2(half, 0)) - top
	if absf(a) > 6.0: a = 0.0
	if absf(e) > 6.0: e = 0.0
	if not m.dips.has(c): m.dips[c] = _canvas(m, c, beat, down)
	var n: Node2D = m.dips[c]
	var o := n.global_position
	var r := spr.region_rect.position if spr.region_enabled else Vector2.ZERO
	var fade: float = spr.modulate.a * spr.self_modulate.a
	var col := Color(r.x, r.y, -fade if spr.flip_h else fade, up)
	RenderingServer.canvas_item_add_primitive(n.get_canvas_item(),
		PackedVector2Array([Vector2(p.x - half, top + a) - o, Vector2(p.x + half, top + e) - o, Vector2(p.x + half, top + e + DEEP) - o, Vector2(p.x - half, top + a + DEEP) - o]),
		PackedColorArray([col, col, col, col]), PackedVector2Array([Vector2(-half, 0), Vector2(half, 0), Vector2(half, DEEP), Vector2(-half, DEEP)]), spr.texture.get_rid())

## 关着闸，站在闸前那块石头上：脚底下的水是低的，水滴、水圈要再往下几行，不然画到石头正面上。石头多宽照「闸前」那张的框
func _sill(x: float, water: float) -> float:
	var box: Array = spec["倒影"]["道"]["闸前"]["框"] if area.gou and not area.gou.low() else [0.0, INF, 0.0]
	if absf(water - _home.y - float(box[1])) > 20.0 or x - _home.x < float(box[0]) or x - _home.x >= float(box[0]) + float(box[2]): return 0.0
	return float(spec["水面"][1]["高"]) - area.gou.sunk()

## 暗渠的水面线到凉沟的头上还差二十几格。人走过闸口底下的时候，照凉沟头上那一行算，倒影才不会在两边交界的地方竖着断掉
func _brim(p: Vector2) -> float:
	var l: Array = spec["水面"][1]["线"]
	var y: float = float(l[0][1]) + _home.y - (0.0 if area.gou.low() else float(spec["水面"][1]["高"]) - area.gou.sunk())
	return y if p.x - _home.x < l[0][0] and p.x - _home.x > l[0][0] - 40.0 and y - p.y > -4.0 and y - p.y < 18.0 else INF

func _canvas(m: Dictionary, c: Vector4, beat: int, down: float) -> Node2D:
	var n := Node2D.new()
	n.z_as_relative = false
	var s := ShaderMaterial.new()
	s.shader = DIP
	n.material = s
	for q: Array in [["cell", c], ["home", _home], ["water", m.tex[beat / 8]], ["box", Vector4(m.box.x, m.box.y + down, m.size.x, m.size.y)], ["wave", 1.0], ["frame", float(beat % 8)]]: s.set_shader_parameter(q[0], q[1])
	if m.what == "窖":
		n.z_index = int(area.stream.z_of.main) + 2
		add_child(n)
	else:                                        # 夹在水面和漂叶中间：叶子盖着倒影
		n.z_index = int(area.stream.z_of.main) + 7
		area.gou.root.add_child(n)
		area.gou.root.move_child(n, area.gou._leaves.get_index())
	return n

# ---------------------------------------------------------------- 声音
## 同一种隔 gap 秒才再响
func _say(n: String, db: float, pitch: float, gap: float) -> void:
	if _t < float(_hush.get(n, -1.0)): return
	_hush[n] = _t + gap
	stats.said += 1
	var path := "res://planets/audio/sfx/%s.wav" % n
	if DisplayServer.get_name() == "headless" or not ResourceLoader.exists(path): return
	var a := AudioStreamPlayer.new()
	a.stream = load(path)
	a.volume_db = db
	a.pitch_scale = pitch
	a.finished.connect(a.queue_free)
	add_child(a)
	a.play()

func _exit_tree() -> void:
	if is_instance_valid(_tips) and _tips.has_signal("touched") and _tips.touched.is_connected(_tip): _tips.touched.disconnect(_tip)
