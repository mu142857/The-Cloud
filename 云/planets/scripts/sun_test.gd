extends Node2D
## 试太阳光的小场地，和游戏本体不相干：陶瓦镇和赶集路的真地面、二十来个人、三样能推的东西、一栋能进的面铺。Godot --path . --script res://planets/test/lighting.gd。
## Q 开关暗渠的水闸。← → 走，Shift 快走，空格跳，走到东西边上就推着它走。Tab 换地方，E 换晌午 / 傍晚，下街的面铺门口按 ↑ 进出。
## 也是「怎么挂 sun.gd」的例子：看 _ready() 里两条横线之间。底图由 tools/sun_test_make.py 出。

const SUN := preload("res://planets/scripts/sun.gd")
const WALKER := preload("res://planets/scripts/sand_look_walker.gd")
const OCTO := preload("res://planets/scripts/look_octo.gd")
const FOLK := preload("res://planets/scripts/patrol_look.gd")
const FONT := preload("res://planets/fonts/PixelFont_ui.ttf")
const PICS := "res://planets/art/sun_test/"
const HOUSE := "sand_huaishu/mian"       # 面铺在 taowa.json「屋」里叫什么
const PLACES := ["镇西开阔地", "河沟", "下街", "旧水道", "断撑木", "老窑", "旧土洞", "碎瓦坡", "土坑", "瓜地", "赶集路", "沟底", "渠上", "暗渠", "旧渠"]
# 走哪条线（地 / 洞）、她站哪、能走到哪、脚在屏幕上多高、人都在哪、能推的摆哪
const AT := {
	"镇西开阔地": {"line": "地", "x": -1508.0, "walk": [-1800, -500], "foot": 224, "folk": [-1790, -860], "push": [-1440, -1250, -1120]},
	"河沟": {"line": "地", "x": -240.0, "walk": [-340, -135], "foot": 203, "folk": [-335, -140], "push": [-300, -200, -160]},
	"下街": {"line": "地", "x": 196.0, "walk": [0, 1400], "foot": 203, "folk": [-4, 640], "push": [60, 480, 560]},
	"旧水道": {"line": "洞", "x": 870.0, "walk": [-60, 1430], "foot": 203, "folk": [650, 1100], "push": [780, 950, 1010]},
	"断撑木": {"line": "洞", "x": 1670.0, "walk": [1560, 1900], "foot": 203, "folk": [1560, 1890], "push": [1600, 1730, 1800]},
	"老窑": {"line": "洞", "x": 2060.0, "walk": [1900, 2900], "foot": 203, "folk": [1920, 2400], "push": [1960, 2150, 2290]},
	"旧土洞": {"line": "洞", "x": 3186.0, "walk": [2900, 3270], "foot": 203, "folk": [2945, 3270], "push": [3010, 3110, 3240]},
	"碎瓦坡": {"line": "地", "x": 2880.0, "walk": [2050, 3090], "foot": 224, "folk": [2560, 3090], "push": [2700, 2810, 2960]},
	"土坑": {"line": "地", "x": 3480.0, "walk": [3420, 3530], "foot": 203, "folk": [3420, 3530], "push": [3440, 3500, 3520]},
	"瓜地": {"line": "地", "x": 3860.0, "walk": [3775, 4120], "foot": 224, "folk": [3780, 4120], "push": [3900, 3960, 4040]},
	"赶集路": {"line": "板", "x": 4440.0, "walk": [4050, 5200], "foot": 224, "folk": [4200, 4700], "push": [4400, 4480, 4570]},
	"沟底": {"line": "地", "x": 4640.0, "walk": [4530, 4830], "foot": 224, "folk": [4560, 4800], "push": [4600, 4700, 4740]},
	"渠上": {"line": "渠上", "x": 2300.0, "walk": [670, 5410], "foot": 224, "folk": [2100, 2700], "push": [2400, 2520, 2620]},
	"暗渠": {"line": "渠", "x": 2940.0, "walk": [670, 5410], "foot": 203, "folk": [2700, 3250], "push": [2800, 3020, 3120]},
	"旧渠": {"line": "旧渠", "x": 2450.0, "walk": [2210, 3430], "foot": 203, "folk": [2300, 2700], "push": [2350, 2520, 2600]}}
const WHO := ["empire_xun_nan", "empire_xun_nv", "empire_cha", "sand_niu", "sand_porter", "sand_kid", "sand_healer", "sand_jiaoshu", "sand_porter", "sand_cowman"]

class Folk:
	var node := Node2D.new()
	var look: Node2D
	var a: float
	var b: float
	var x: float
	var dir := 1
	var rest := 0.0

var pics: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(PICS + "底图.json"))
var home := Vector2(1960, 460)       # 和游戏里一样：「槐树下」在世界里的位置
var place := ""
var part := "noon"
var cam := Vector2.ZERO              # 镜头左上角，槐树下坐标
var sun: Node2D
var walker: WALKER
var folk: Array[Folk] = []
var cook: Folk
var crowd := Node2D.new()
var things: Array[Sprite2D] = []
var _seconds := 0.0
var _cam_f := 0.0
var sky := preload("res://planets/scripts/sky.gd").new()
var _back: Array = []                # [精灵, 层的数据]，和游戏里同一份（data/maps/sand_jing.json），天的几层归 sky
var _land: Array[Sprite2D] = []      # 真地面，还有面铺的屋身
var _wall: Sprite2D                  # 面铺的前墙
var _open := 0.0                     # 前墙淡了几成
var _in := false
var _gate := 0.0                     # 暗渠的水闸开没开
var _tip := Label.new()
var _was := {}

func _ready() -> void:
	for l in JSON.parse_string(FileAccess.get_file_as_string("res://planets/data/maps/sand_jing.json")).far_new.layers:
		var s := _pic("", Vector2.ZERO, 0)
		s.texture = load(l.pic)
		if l.get("sky", false):
			sky.add(l.name, s)
			for k in l.more: sky.dress(l.name, k, load(l.more[k]))
		else: _back.append([s, l])
	for q in pics["真"]["层"]: _land.append(_pic(q["图"], _v(q["在"]), {"cliff": 1, "lower": 2, "main": 8, "影": 9, "灯火": 9, "水": 10, "近岸": 22, "波光": 24}[q["层"]], q.get("叠亮", false)))
	var mian := _v(pics["屋"]["mian"])
	_land.append(_pic("屋_mian/屋身", mian, 3))
	var inner := _pic("屋_mian/室内", mian, 4)
	_wall = _pic("屋_mian/前墙", mian, 6)
	walker = WALKER.new()
	walker.z_index = 20
	walker.ground_fn = func(x: float) -> float: return floor_at(x)
	add_child(walker)
	walker.set_look(OCTO.new())
	crowd.z_index = 12
	add_child(crowd)
	for i in 10: _folk(i)
	cook = folk[8]                                 # 这个一直在面铺里
	cook.node.z_index = 5
	for i in 10: _passer(i)
	for n in ["缸", "筐", "车"]:
		var s := Sprite2D.new()
		s.texture = load(PICS + "物_" + n + ".png")
		s.centered = false
		s.z_index = 14
		add_child(s)
		things.append(s)

	# ---- 从这里开始是挂太阳光 ----
	sun = SUN.new()
	add_child(sun)
	sun.home = home
	sun.open("taowa", func() -> Vector2: return home + cam, {"影": 10, "屋影": 5, "窗": 7, "后尘": 1, "光柱": 25, "前尘": 28})
	sun.wear(walker.look._spr, "章鱼", {"ground": func(x: float) -> float: return home.y + floor_at(x - home.x)})
	for f in folk:
		if f == cook: continue
		var b: Dictionary = f.look.book
		sun.wear(f.look._spr, "人", {"cell": [b.frame[0], b.frame[1], b.anchor[0], b.anchor[1] + 1], "slope": _slope})
	sun.wear_pool(crowd, "路人", {"slope": _slope})
	for t in things: sun.wear(t, "物", {"born": 0})
	sun.more_shadows(func() -> Array: return things.map(func(t: Sprite2D) -> Array: return [t.position + Vector2(t.texture.get_width() * 0.5, t.texture.get_height()), t.texture.get_width() * 0.42, 0.0, _slope(t.position + Vector2(t.texture.get_width() * 0.5, 0))]))
	sun.room(inner, HOUSE)
	sun.wall(_wall, HOUSE)
	var cb: Dictionary = cook.look.book
	sun.wear(cook.look._spr, "人", {"cell": [cb.frame[0], cb.frame[1], cb.anchor[0], cb.anchor[1] + 1], "room": HOUSE})
	for b in _back: sun.back(b[0], b[1].speed[0])
	# ---- 到这里 ----

	_tip.add_theme_font_override("font", FONT)
	_tip.add_theme_font_size_override("font_size", 12)
	_tip.add_theme_color_override("font_outline_color", Color8(24, 12, 24))
	_tip.add_theme_constant_override("outline_size", 4)
	_tip.text = "← → 走   Shift 快走   空格 跳\nTab 换地方   E 晌午 / 傍晚\n面铺门口 ↑ 进出   Q 开水闸"
	_tip.z_index = 100
	add_child(_tip)
	go(PLACES[0])
	if OS.get_cmdline_user_args().has("--suntest"): add_child(load("res://planets/scripts/sun_selftest.gd").new())
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--sundump="):
			var d: Node = load("res://planets/scripts/sun_dump.gd").new()
			add_child(d)
			d.run.call_deferred(a.trim_prefix("--sundump="))

func _pic(n: String, at: Vector2, z: int, add := false) -> Sprite2D:
	var s := Sprite2D.new()
	if n != "": s.texture = load(PICS + n + ".png")
	s.centered = false
	s.position = home + at
	s.z_index = z
	if add:
		s.material = CanvasItemMaterial.new()
		s.material.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	add_child(s)
	return s

static func _v(a: Array) -> Vector2: return Vector2(a[0], a[1])

func _folk(i: int) -> void:
	var f := Folk.new()
	f.look = FOLK.new()
	f.node.z_index = 13
	add_child(f.node)
	f.node.add_child(f.look)
	f.look.load_who(WHO[i % WHO.size()])
	folk.append(f)

func _passer(i: int) -> void:
	var s := Sprite2D.new()
	s.centered = false
	s.region_enabled = true
	s.use_parent_material = true
	s.texture = load("res://planets/art/patrol/sand_crowd_%02d/sand_crowd_%02d.png" % [i + 1, i + 1])
	s.region_rect = Rect2(0, 0, 80, 68)
	s.flip_h = i % 2 == 1
	crowd.add_child(s)

## 这一处 x 那里的地面，槐树下坐标
func floor_at(x: float) -> float:
	var f: Array = pics["真"][AT[place].line if place != "" else "地"]
	for i in range(1, f.size()): if x < f[i][0]: return roundf(lerpf(f[i - 1][1], f[i][1], (x - f[i - 1][0]) / (f[i][0] - f[i - 1][0])))
	return f[-1][1]

func _slope(p: Vector2) -> float:
	return (floor_at(p.x - home.x + 8.0) - floor_at(p.x - home.x - 8.0)) / 16.0

func go(p: String) -> void:
	place = p
	var q: Dictionary = AT[p]
	_in = false
	walker.bounds = Vector2(q.walk[0], q.walk[1])
	walker.at = Vector2(q.x, floor_at(q.x))
	walker.velocity = Vector2.ZERO
	walker.state = "ground"
	_cam_f = q.x - 240.0
	for i in folk.size():
		var f := folk[i]
		var w := float(q.folk[1] - q.folk[0])
		f.a = q.folk[0] + w * i / folk.size() * 0.9
		f.b = f.a + minf(120.0, w * 0.4)
		f.x = f.a + 10.0
		f.dir = 1
	if place == "下街":
		cook.a = 280.0
		cook.b = 330.0
		cook.x = 290.0
	cook.node.visible = place == "下街"
	for i in crowd.get_child_count():
		var x: float = lerpf(q.folk[0], q.folk[1], (i + 0.5) / crowd.get_child_count())
		var s: Sprite2D = crowd.get_child(i)
		s.position = home + Vector2(roundf(x) - (43 if s.flip_h else 36), floor_at(x) - 64.0)
	for i in things.size(): _put(things[i], float(q.push[i]))
	_move_camera()
	_blocks()

## 游戏里由 stream.gd 管：镜头往外 200 像素以内的块开着，别的关掉
func _blocks() -> void:
	var view := Rect2(cam, Vector2(480, 270)).grow(200.0)
	for id in sun.book["块"]:
		var f: Array = sun.book["块"][id]["框"]
		if view.intersects(Rect2(f[0], f[1], f[2], f[3])): sun.block_on(id)
		else: sun.block_off(id)

func _put(t: Sprite2D, x: float) -> void:
	t.set_meta("x", x)
	t.position = home + Vector2(roundf(x - t.texture.get_width() * 0.5), floor_at(x) - t.texture.get_height())

func _pressed(k: Key) -> bool:
	var on := Input.is_physical_key_pressed(k)
	var hit: bool = on and not _was.get(k, false)
	_was[k] = on
	return hit

func _physics_process(dt: float) -> void:
	_seconds += dt
	if _pressed(KEY_TAB): go(PLACES[(PLACES.find(place) + 1) % PLACES.size()])
	if _pressed(KEY_E):
		part = "evening" if part == "noon" else "noon"
		sun.set_part(part)
	if _pressed(KEY_Q): _gate = 1.0 - _gate
	if sun._switches.get("水闸", 0.0) != _gate: sun.switch("水闸", move_toward(sun._switches.get("水闸", 0.0), _gate, dt))
	if _pressed(KEY_UP) and place == "下街" and absf(walker.at.x - 370.0) < 16.0: _in = not _in
	if walker.at.x < 222.0 or walker.at.x > 432.0: _in = false
	_open = move_toward(_open, 1.0 if _in else 0.0, dt / 0.3)
	_wall.modulate.a = 1.0 - smoothstep(0.0, 1.0, _open)
	_wall.visible = _open < 1.0
	sun.enter(walker.look._spr, HOUSE, smoothstep(0.0, 1.0, _open))
	walker.step(dt)
	walker.position = home + Vector2(roundf(walker.at.x), roundf(walker.at.y))
	for t in things:                       # 推：碰到了就跟着走
		var d: float = float(t.get_meta("x")) - walker.at.x
		var reach: float = t.texture.get_width() * 0.5 + 14.0
		if walker.state == "ground" and walker.axis() == signi(int(d)) and absf(d) < reach and absf(d) > reach - 12.0:
			_put(t, clampf(walker.at.x + signf(d) * reach, walker.bounds.x, walker.bounds.y))
	for f in folk:
		if f.rest > 0.0: f.rest -= dt
		else:
			f.x += f.dir * 34.0 * dt
			if f.x > f.b or f.x < f.a:
				f.dir = -f.dir
				f.x = clampf(f.x, f.a, f.b)
				f.rest = 1.6
		f.node.position = home + Vector2(roundf(f.x), roundf(floor_at(f.x)))
		f.look.play("idle" if f.rest > 0.0 else "walk", f.dir, dt)
	_move_camera(dt)

func _move_camera(dt := 1.0) -> void:
	_cam_f = lerpf(_cam_f, walker.at.x - 240.0, 1.0 - exp(-6.0 * dt))
	cam = Vector2(clampf(roundf(_cam_f), 640.0 if "渠" in str(AT[place].line) else -2060.0, 4960.0 if "渠" in str(AT[place].line) else 4750.0), minf(roundf(floor_at(walker.at.x)) - AT[place].foot, 510.0))
	get_viewport().canvas_transform = Transform2D(0.0, -(home + cam))
	_tip.position = home + cam + Vector2(8, 4)
	var deep := "渠" in str(AT[place].line)
	var far := cam + (Vector2(-640, 1936) if deep else Vector2.ZERO)          # 暗渠摆在高处，远景从它自己的左上角算，街面低 24；画到头就停。和 area.gd、backdrop.gd 一样
	far = far.clamp(Vector2(-2060, -290), Vector2(10360, 480))
	sky.sync(home + cam, far, deep, float(sun.now["夜"]), -1.0, Color.WHITE, _seconds)
	for b in _back:
		var l: Dictionary = b[1]
		b[0].position = home + cam + Vector2(l.at[0] - roundf((far.x + 2060) * l.speed[0]), l.at[1] - roundf((far.y - 181) * l.speed[1]))
		if l.has("fade_x"): b[0].modulate.a = 1.0 - smoothstep(l.fade_x[0], l.fade_x[1], far.x)
		if l.has("until"): b[0].visible = far.x < l.until
	for s in _land: s.modulate = _c("景")
	_wall.modulate = Color(_c("景"), _wall.modulate.a)
	if Engine.get_physics_frames() % 10 == 0: _blocks()

## 游戏里这些由 air.gd 管，小场地里拿 modulate 顶一下
func _c(k: String) -> Color:
	return Color(sun.now[k][0], sun.now[k][1], sun.now[k][2])
