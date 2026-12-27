extends Node2D
## 试看：太阳又大又近的一条街，走进去看光。启动方式如下
##   Godot --path . --script res://planets/test/lighting.gd -- --look  （换成 --look=里 直接从棚子里开始）
## ← → 走，Shift 快走，空格跳。往右走到底是草棚，走进去淡变成棚子里，往左走出来。
##
## 和游戏本体不相干，只借了 look_octo.gd。图、颜色、速度都在 art/sand_look/<哪一套>/look.json 里，用哪一套写在 data/sand_look.json，
## 换新图就换那里的文件夹名。素材由 tools/sand_look_bake.py 出。
## 每层是一块盖满屏幕的 480×270，按整像素去图里取，所以不会抖，也不会露边。

const WALKER := preload("res://planets/scripts/sand_look_walker.gd")
const OCTO := preload("res://planets/scripts/look_octo.gd")
const FONT := preload("res://planets/fonts/PixelFont_ui.ttf")
const ART := "res://planets/art/sand_look/"
const SIZE := Vector2(480, 270)
const LAYER := preload("res://planets/scripts/sand_look_layer.gdshader")
const SHADERS := {"地": preload("res://planets/scripts/sand_look_ground.gdshader"), "沙尘": preload("res://planets/scripts/sand_look_dust.gdshader"), "光柱": preload("res://planets/scripts/sand_look_beam.gdshader")}
const OCTO_LIGHT := preload("res://planets/scripts/sand_look_octo.gdshader")
const CAM_RATE := 6.0             # 镜头追人的快慢
const HOME := 246                 # 走起来以后人在屏幕上的第几列

var conf: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://planets/data/sand_look.json"))
var sets := {}                    # 外 / 里 -> 那一套的 look.json
var way := "外"
var walker: WALKER
var octo_mat := ShaderMaterial.new()
var layers := {}                  # 外 / 里 -> [{q 这层的数, mat, w 图多宽, kind}]
var cam := 0                      # 镜头往右挪了几像素
var clock := 0.0
var dim := 0.0                    # 章鱼有几成被东西挡着太阳，0～1
var fade := 1.0                   # 1 全黑，0 看得清
var next := ""                    # 正要去哪边
var _next_x := 0.0
var _groups := {}
var _cam_f := 0.0
var _still := true               # 开场那一屏就是定稿那张：人没迈步之前，镜头不动
var _pull := 0.0                 # 迈步以后，镜头一秒里慢慢加到全力追，不猛地一晃
var _slot := HOME                 # 人在屏幕上的第几列
var _mask := {}                   # 站着的东西的形状
var _shadow := Node2D.new()
var _black := ColorRect.new()
var _tip := Label.new()
var _tip_t := 5.0

func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	RenderingServer.set_default_clear_color(Color.BLACK)
	for name in ["外", "里"]: _build(name)
	_shadow.z_index = 10
	_shadow.draw.connect(_draw_shadow)
	add_child(_shadow)
	walker = WALKER.new()
	walker.z_index = 11
	walker.ground_fn = _ground
	add_child(walker)
	walker.set_look(OCTO.new())
	octo_mat.shader = OCTO_LIGHT
	walker.look._spr.material = octo_mat
	_black.color = Color8(18, 8, 20)
	_black.size = SIZE
	_black.z_index = 100
	_black.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_black)
	_tip.add_theme_font_override("font", FONT)
	_tip.add_theme_font_size_override("font_size", 12)
	_tip.add_theme_color_override("font_color", Color8(250, 240, 220))
	_tip.add_theme_color_override("font_outline_color", Color8(24, 12, 24))
	_tip.add_theme_constant_override("outline_size", 4)
	_tip.position = Vector2(10, 6)
	_tip.z_index = 101
	_tip.text = "← → 走   Shift 快走   空格 跳\n往右走到底，进棚子"
	add_child(_tip)
	var first := "外"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--look="): first = a.trim_prefix("--look=")
	if first not in sets: first = "外"
	_enter(first, float(sets[first]["站"]))
	if first == "外":                        # 开头和定调图同一屏：镜头在正中，人站在图里那个位置
		cam = 0
		_cam_f = 0.0
		_slot = roundi(walker.at.x)
	_apply()
	if OS.get_cmdline_user_args().has("--looktest"): add_child(load("res://planets/scripts/sand_look_selftest.gd").new())

func _build(name: String) -> void:
	var dir: String = ART + conf[name] + "/"
	var s: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(dir + "look.json"))
	var light: Dictionary = s["光"]
	sets[name] = s
	var g := Node2D.new()
	g.name = "Out" if name == "外" else "In"
	g.hide()
	add_child(g)
	_groups[name] = g
	layers[name] = []
	var things: Texture2D = null
	for q in s["层"]:
		if q.get("种") == "东西": things = load(dir + q["文件"])
	if things:
		_mask[name] = things.get_image()
		if _mask[name].is_compressed(): _mask[name].decompress()
	var front := false
	for q in s["层"]:
		var m := ShaderMaterial.new()
		var kind: String = q.get("种", "层")
		var tex: Texture2D = load(dir + q["文件"])
		m.shader = SHADERS.get(kind, LAYER)
		if m.shader == LAYER and q["叠亮"]:
			var add := Shader.new()
			add.code = LAYER.code.replace("shader_type canvas_item;", "shader_type canvas_item;\nrender_mode blend_add;")
			m.shader = add
		m.set_shader_parameter("dust" if kind == "沙尘" else "art", tex)
		if q.has("迎光"):
			m.set_shader_parameter("art_near", load(dir + q["迎光"]))
			m.set_shader_parameter("art_left", load(dir + q["在右"]))
			m.set_shader_parameter("has_near", true)
		if q.has("光宽"): m.set_shader_parameter("spread", _v2(q["光宽"]))
		if q.has("热浪"): m.set_shader_parameter("haze", _v3(q["热浪"]))
		if q.has("亮边"): _rims(m, q["亮边"], load(dir + "rim.png"))
		match kind:
			"地":
				m.set_shader_parameter("art_shade", load(dir + q["影"]))
				m.set_shader_parameter("relief", load(dir + "relief.png"))
				m.set_shader_parameter("cast_map", load(dir + "cast.png"))
				m.set_shader_parameter("octo", OCTO.SHEET)
				m.set_shader_parameter("lean", _v2(light["影斜"]))
				m.set_shader_parameter("squash", float(light["影压"]))
			"沙尘":
				m.set_shader_parameter("band", _v2(q["高"]))
				m.set_shader_parameter("wind", _v2(q["风"]))
				m.set_shader_parameter("thick", float(q["浓"]))
				m.set_shader_parameter("grains", bool(q.get("沙粒", false)))
				m.set_shader_parameter("tint", _v3(light["尘色"]) / 255.0)
				m.set_shader_parameter("tint_lit", _v3(light["亮尘色"]) / 255.0)
			"光柱":
				m.set_shader_parameter("motes", load(dir + "motes.png"))
				m.set_shader_parameter("beam", _v4(light["光柱"]))
				m.set_shader_parameter("grain_tint", _v3(light["粒色"]) / 255.0)
		var r := ColorRect.new()
		r.size = SIZE
		r.mouse_filter = Control.MOUSE_FILTER_IGNORE
		r.material = m
		r.z_index = 20 if front else 0
		if q.has("人前"): front = true           # 这层画完轮到人，后面的都盖在人前面
		g.add_child(r)
		layers[name].append({"q": q, "mat": m, "w": tex.get_width(), "kind": kind})

func _rims(m: ShaderMaterial, kinds: Dictionary, ramp: Texture2D) -> void:
	var none := Vector3(-1, 0, 1)
	var top: Array[Vector3] = [none, none, none, none, none, none]
	var top2 := top.duplicate()
	var side := top.duplicate()
	var side2 := top.duplicate()
	var low: Array[float] = [270.0, 270.0, 270.0, 270.0, 270.0, 270.0]
	for k in kinds:
		var i := int(k)
		if kinds[k].has("顶"): top[i] = _v3(kinds[k]["顶"])
		if kinds[k].has("顶二"): top2[i] = _v3(kinds[k]["顶二"])
		if kinds[k].has("侧"): side[i] = _v3(kinds[k]["侧"])
		if kinds[k].has("侧二"): side2[i] = _v3(kinds[k]["侧二"])
		low[i] = float(kinds[k].get("到", 270))
	m.set_shader_parameter("rim", ramp)
	m.set_shader_parameter("rim_top", top)
	m.set_shader_parameter("rim_top2", top2)
	m.set_shader_parameter("rim_side", side)
	m.set_shader_parameter("rim_side2", side2)
	m.set_shader_parameter("rim_low", low)

static func _v2(a: Array) -> Vector2: return Vector2(a[0], a[1])
static func _v3(a: Array) -> Vector3: return Vector3(a[0], a[1], a[2])
static func _v4(a: Array) -> Vector4: return Vector4(a[0], a[1], a[2], a[3])

## 主层 x 处的地面在屏幕上多高
func _ground(x: float) -> float:
	var s: Dictionary = sets[way]
	var w := x + float(s["WX"])
	var xs: Array = s["路"][0]
	var ys: Array = s["路"][1]
	for i in xs.size() - 1:
		if w <= xs[i + 1]: return lerpf(ys[i], ys[i + 1], clampf((w - xs[i]) / (xs[i + 1] - xs[i]), 0.0, 1.0))
	return ys[-1]

## 太阳在屏幕上哪儿。它在很远的地方，镜头挪一屏它才动一点点
func sun() -> Vector2:
	var light: Dictionary = sets[way]["光"]
	if not light.has("太阳"): return Vector2.ZERO
	var v := float(light.get("太阳速度", 0.0))
	return _v2(light["太阳"]) + Vector2(roundi(v * 480.0) - roundi(v * (480 + cam)), 0)          # 和天那张图同一个取整

func go(name: String, x: float) -> void:
	if next == "" and name in sets:
		next = name
		_next_x = x

func _enter(name: String, x: float) -> void:
	var s: Dictionary = sets[name]
	var light: Dictionary = s["光"]
	var body: Dictionary = light["章鱼"]
	way = name
	next = ""
	for k in _groups: _groups[k].visible = k == name
	walker.bounds = _v2(s["走"])
	var lift := _ground(walker.at.x) - walker.at.y if walker.state == "air" else 0.0
	walker.at = Vector2(x, _ground(x) - lift)
	_cam_f = clampf(x - HOME, s["镜头"][0], s["镜头"][1])
	cam = roundi(_cam_f)
	_slot = roundi(x) - cam
	var m := octo_mat
	m.set_shader_parameter("inside", light.has("光柱"))
	for k in {"晒": "sunny", "影": "dull"}:
		var u: String = {"晒": "sunny", "影": "dull"}[k]
		m.set_shader_parameter(u, _v4(body[k]))
		m.set_shader_parameter(u + "_tint", Vector2(body[k][4], body[k][5]))
	m.set_shader_parameter("edge", _v3(body["亮边"]) / 255.0)
	m.set_shader_parameter("edge_top", _v3(body["顶边"]) / 255.0)
	m.set_shader_parameter("edge_under", _v3(body["亮边二"]) / 255.0)
	m.set_shader_parameter("edge_dull", _v3(body["影边"]) / 255.0)
	for l in layers[name]:
		if l.kind == "东西": m.set_shader_parameter("things", l.mat.get_shader_parameter("art"))
	if light.has("光柱"):
		m.set_shader_parameter("beam", _v4(light["光柱"]))
		m.set_shader_parameter("shed", _v2(light["棚"]))
		var slits: Array[Vector2] = []
		for k in light["缝"]: slits.append(_v2(k))
		m.set_shader_parameter("slits", slits)
	dim = covered()

## 章鱼身上有几成被站着的东西挡住太阳。隔几个像素点一下就够
func covered() -> float:
	if not sets[way]["光"].has("太阳"): return 0.0
	var im: Image = _mask[way]
	var at := Vector2(roundi(walker.at.x) - cam, roundf(walker.at.y))
	var s := sun()
	var n := 0
	for y in range(-52, -8, 6):
		for x in range(-16, 17, 4):
			var p := at + Vector2(x, y)
			var to := ((s - p) * 0.05).clamp(Vector2(-7, -5), Vector2(7, 0))
			var q := Vector2i((p + to).floor()) + Vector2i(480 + cam, -2)
			if q.x >= 0 and q.y >= 0 and q.x < im.get_width() and q.y < im.get_height() and im.get_pixelv(q).a > 0.5: n += 1
	return n / 72.0

func _physics_process(dt: float) -> void:
	clock += dt
	walker.step(dt)
	# 走到头就换地方：先暗下去，全黑了再换，再亮起来；人一直在走
	var s: Dictionary = sets[way]
	if s.has("东门") and walker.at.x > float(s["东门"]["过"]): go(s["东门"]["去"], float(s["东门"]["到"]))
	if s.has("西门") and walker.at.x < float(s["西门"]["过"]): go(s["西门"]["去"], float(s["西门"]["到"]))
	fade = move_toward(fade, 1.0 if next != "" else 0.0, dt / float(conf["换场用"]))
	if next != "" and fade >= 1.0: _enter(next, _next_x)
	dim = move_toward(dim, covered(), dt / float(conf["变暗用"]))
	_tip_t = maxf(_tip_t - dt, 0.0)
	# 镜头：慢慢追。能不动人在屏幕上的位置就不动（人和地都不抖）；镜头只许顺着自己正在走的方向挪，不会往回缩
	var lo := float(sets[way]["镜头"][0])
	var hi := float(sets[way]["镜头"][1])
	var x := walker.at.x
	if _still and roundi(x) == roundi(float(s["站"])):
		_apply()
		return
	_still = false
	_pull = move_toward(_pull, 1.0, dt)
	var was := _cam_f
	_cam_f = clampf(lerpf(_cam_f, x - HOME, 1.0 - exp(-CAM_RATE * _pull * dt)), lo, hi)
	var to := clampi(roundi(x) - _slot, int(lo), int(hi))
	if absf(to - _cam_f) > 0.75 or (to - cam) * (_cam_f - was) < 0.0:
		to = roundi(_cam_f)
		if (to - cam) * (_cam_f - was) < 0.0: to = cam
	_slot = roundi(x) - to
	_apply()

func _apply() -> void:
	var x := roundi(walker.at.x)
	cam = x - _slot
	walker.position = Vector2(x - cam, roundf(walker.at.y))
	var s := sun()
	var tick := floorf(clock * 10.0) / 10.0
	var left: bool = walker.look._spr.flip_h
	for l in layers[way]:
		var m: ShaderMaterial = l.mat
		m.set_shader_parameter("scroll", roundi(float(l.q["速度"]) * (480 + cam)))
		m.set_shader_parameter("at_sun", s)
		match l.kind:
			"沙尘", "光柱": m.set_shader_parameter("clock", clock)
			"地":
				var r: Rect2 = walker.look._spr.region_rect
				m.set_shader_parameter("octo_cell", Vector4(r.position.x, r.position.y, r.size.x, r.size.y))
				m.set_shader_parameter("octo_feet", walker.position)
				m.set_shader_parameter("octo_left", left)
				m.set_shader_parameter("octo_up", maxf(_ground(walker.at.x) - walker.at.y, 0.0))
			_: if l.q.has("热浪"): m.set_shader_parameter("tick", tick)
	octo_mat.set_shader_parameter("at_sun", s)
	octo_mat.set_shader_parameter("scroll", 480 + cam)
	octo_mat.set_shader_parameter("dim", dim)
	octo_mat.set_shader_parameter("flip", -1.0 if left else 1.0)
	octo_mat.set_shader_parameter("feet", walker.position)
	octo_mat.set_shader_parameter("ground_x", float(cam))
	_shadow.queue_redraw()
	_black.color.a = smoothstep(0.0, 1.0, fade)
	_tip.modulate.a = clampf(_tip_t * 2.0, 0.0, 1.0) * (1.0 - fade)

## 棚子里：脚下是 0 光柱里 1 棚里暗处 2 棚外
func spot(x: float) -> int:
	var light: Dictionary = sets["里"]["光"]
	var b := _v4(light["光柱"])
	var s := _v2(light["棚"])
	if x < s.x - 3.0 or x > s.y + 14.0: return 2
	var q := x - (_ground(x) - b.z) * b.w
	return 0 if q > b.x - 8.0 and q < b.y + 8.0 else 1

## 棚子里脚下的短影子。外面的长影子在地面的着色器里
func _draw_shadow() -> void:
	if not sets[way]["光"].has("影色"): return
	var g := roundi(_ground(walker.at.x)) + 1
	var k := clampf(1.0 - (g - walker.at.y) / 110.0, 0.5, 1.0)         # 跳得越高影子越小
	var rx := 33.0 * k
	var ry := 4.2 * k
	var c: Array = sets[way]["光"]["影色"][spot(walker.at.x)]
	for y in range(-4, 5):
		if absf(y) >= ry: continue
		var w := floorf(rx * sqrt(1.0 - y * y / (ry * ry)))
		_shadow.draw_rect(Rect2(walker.position.x + 4 - w, g + y, w * 2 + 1, 1), Color8(int(c[0]), int(c[1]), int(c[2])))
