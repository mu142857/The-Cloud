extends Node2D
## 奥斯卡星两座站厅。远楼、岗塔、铁网都在窗后；只随镜头移动，不产生门点或碰撞。
## 2026-12-29 美术重画（作者：「商业城和探监区就是codex做的，非常差，就是画风不符，质感也不好，商业街的那种金融的颜色对了」）：
## 商业城站台 2026-12-29 晚换成红金那版，宽 760，镜头跟着走。图是 planets/tools/oscar_central_tone.py --layers 写的：
## 天 → 远楼和红光 → 金楼 → 近楼（亮着的小窗一盏一盏画）→ 拱窗那面墙和地 → 列车 → wall（出站门这面墙，挡住车尾）→ nearby → 主角。
## 探监区 2026-12-30 换成红砖（作者：「整面暗红砖换进游戏，地铁进站那屏一起换」），图是 planets/tools/oscar_visit_brick.py 写的。红只在墙上，窗外是灰白的雾。
## 窗外五层和地铁进站那一屏同一套图、同一张颜色表，楼照作者的 art/city/，原图没动。都在 art/oscar/station/。旧图留在 art/oscar/{central,visit}/，不再用。
## 前后：远景 → 站厅 → 列车（oscar_station.gd）→ nearby（走路的人、站台柱、站着等的人、灯）→ 主角 → 湿地 → 前景 → 暗角。
const ART := "res://planets/art/oscar/station/"
const PEOPLE := ART + "people/"
const RAIN := preload("res://scripts/city_rain.gd")
const CROWD := preload("res://scripts/city_crowd.gd")
const PASSERS := preload("res://scripts/city_passers.gd")
const WET := preload("res://scripts/city_wet.gdshader")
const VIGNETTE := preload("res://scripts/vignette.gdshader")
const FOLK := preload("res://planets/scripts/oscar_folk.gd")
const GOLD := "res://planets/art/oscar/metro/gold"
const TOWER := 537.0
const CENTRAL_WIDTH := 760.0
## 窗外小窗的三档琥珀色。
const AMBER := [Color("#dd9543"), Color("#ecaf56"), Color("#f5c671")]

var district: String
var planes: Array[Sprite2D] = []
var rates: Array[float] = []
var mirror := ShaderMaterial.new()
## 钉在屏幕上的两样：镜头前走过的黑影、四角的暗。
var close := Node2D.new()
var shade := ColorRect.new()
## 列车前面、主角后面的一层。oscar_station.gd 建好列车以后再挂上去。
var nearby := Node2D.new()
## 商业城：出站门那面墙在列车前面；door 是门框和扶手，主角在门厅里时盖在他前面。
var wall: Sprite2D
var door: Sprite2D
var windows: Array = []
var glints: Node2D
var next_glint := 3.0
var sweep: Node2D
var elapsed := 0.0


static func art(path: String) -> Texture2D:
	if ResourceLoader.exists(path):
		return load(path) as Texture2D
	# 首次导入前，已启动的开发版也能查看新图。
	return ImageTexture.create_from_image(Image.load_from_file(path))


func _plane(path: String, rate: float, y := 0.0) -> Sprite2D:
	var layer := Sprite2D.new()
	layer.centered = false
	layer.texture = art(path + ".png")
	layer.position.y = y
	add_child(layer)
	planes.append(layer)
	rates.append(rate)
	return layer


## 不随镜头错位的一张图，挂在哪儿由外面定。
func _still(path: String) -> Sprite2D:
	var layer := Sprite2D.new()
	layer.centered = false
	layer.texture = art(path + ".png")
	return layer


## 近楼亮着的小窗，每条 [x, y, 亮不亮, 第几档]。只在换灯的那一帧重画。
func _glints(parent: Node2D, path: String) -> void:
	windows = JSON.parse_string(FileAccess.get_file_as_string(path))
	glints = Node2D.new()
	glints.draw.connect(func() -> void:
		for one: Array in windows:
			if one[2] > 0:
				glints.draw_rect(Rect2(one[0], one[1], 2, 2), AMBER[int(one[3])]))
	parent.add_child(glints)


## 隔几秒灭一两盏、亮一两盏，总数不变。
func _switch_windows() -> void:
	for now: int in [1, 0]:
		var some := windows.filter(func(one: Array) -> bool: return int(one[2]) == now)
		for i in randi_range(1, 2):
			if not some.is_empty():
				var one: Array = some.pick_random()
				one[2] = 1 - now
	glints.queue_redraw()


func build(central: bool, floor_y: float) -> void:
	district = "central" if central else "visit"
	var here := ART + district + "/"
	if central:
		_plane(here + "sky", 0.0)
		_plane(here + "far", 0.12)
		_plane(GOLD, 0.16, 25).offset.x = 246
		var block := _plane(here + "block", 0.26)
		_glints(block, here + "windows.json")
		_drizzle(block, 553, 680)
		wall = _still(here + "wall")
		door = _still(here + "door")
		door.hide()
	else:
		# 同一座城，隔着灰白的雾。
		_plane(here + "sky", 0.0)
		_plane(here + "ridge", 0.06)
		_plane(here + "far", 0.18)
		_plane(here + "midfar", 0.38)
		_yard(_plane(here + "yard", 0.50))
		_plane(here + "fence", 0.74)
	_plane(here + "stage", 1.0)
	_people(central, here)
	# 在角色、车门和灯号之后取一次屏幕倒影，参数用兜帽大街的默认值。近处的栏杆在镜面前。
	mirror.shader = WET
	mirror.set_shader_parameter("ground", floor_y)
	if central:
		# 磨光的石板：倒影偏暖，灯只拉出很淡的光条。
		mirror.set_shader_parameter("refl_tint", Vector3(0.9, 0.88, 0.88))
		mirror.set_shader_parameter("streak", 0.3)
		mirror.set_shader_parameter("add_max", 0.05)
	else:
		# 窗外亮了，倒影和光条都收一点，地面才安静。
		mirror.set_shader_parameter("refl_near", 0.34)
		mirror.set_shader_parameter("refl_far", 0.16)
		mirror.set_shader_parameter("refl_tint", Vector3(0.84, 0.88, 0.9))
		mirror.set_shader_parameter("streak", 0.22)
		mirror.set_shader_parameter("add_max", 0.045)
	var floor_glass := ColorRect.new()
	floor_glass.position.y = floor_y + 1
	floor_glass.size = Vector2(CENTRAL_WIDTH if central else 1440.0, 269 - floor_y)
	floor_glass.mouse_filter = Control.MOUSE_FILTER_IGNORE
	floor_glass.material = mirror
	floor_glass.z_index = 3
	add_child(floor_glass)
	_plane(here + "front", 1.32).z_index = 4
	# 隔好一阵有个提公文包的律师贴着镜头赶过去，不到一秒。站里没有汽车。
	var passer := PASSERS.new()
	passer.walker = art(PEOPLE + "lawyer_near.png")
	passer.walker_types = 1
	passer.walker_frame = Vector2i(185, 270)
	passer.walker_stride = 517.0
	passer.interval = Vector2(26, 44)
	passer.first_wait = 14.0
	close.z_index = 4
	close.add_child(passer)
	add_child(close)
	shade.size = Vector2(480, 270)
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	shade.z_index = 5
	var dim := ShaderMaterial.new()
	dim.shader = VIGNETTE
	dim.set_shader_parameter("strength", 0.3 if central else 0.4)
	dim.set_shader_parameter("tint", Color(0.95, 0.92, 0.92) if central else Color(0.95, 0.95, 0.95))
	shade.material = dim
	add_child(shade)


func _people(central: bool, here: String) -> void:
	if central:
		# 过路的只有一排，一样快，隔 420，屏幕上最多两个。都比行情板最下面那行矮。
		var lamps: Array[float] = [30.0, 110.0, 190.0, 471.0, 592.0, 716.0]
		# 各人衣服各有底色，四档从暗到亮，照红金定调图：海象酒红、羊灰紫、鹭灰粉、蛤蟆褐，老鼠灰蓝，乌龟橄榄。
		var walrus := _dressed(lamps, ["1c1219", "332029", "573638", "7d5748"], "efc680")
		walrus.stroll("walrus", 360, 213, -1, 10, -130, 1260)
		var mice := _dressed(lamps, ["161a22", "283040", "454f61", "737a80"], "efc680")
		mice.stroll("mice", 780, 213, -1, 10, -130, 1260)
		var tortoise := _dressed(lamps, ["181a17", "2e2d26", "4b4636", "776c52"], "efc680")
		tortoise.stroll("tortoise", 1200, 213, -1, 10, -130, 1260)
		# 等车的在车窗前看手机，吃车门的光，离车门和售票机都远；两个股民在行情板底下，蛤蟆矮，鹭坐在皮箱上，七行都露着。
		var ibex := _dressed([592.0], ["1a141f", "2b2434", "46394a", "6f5a5a"], "efc680")
		ibex.stay("ibex", 484, 215, 1)
		var heron := _dressed([716.0], ["1c1520", "332837", "594853", "8a7066"], "fbe6b8")
		heron.stay("heron_up", 743, 214, -1)
		var toad := _dressed([716.0], ["1c151b", "332929", "554338", "846648"], "fbe6b8")
		toad.stay("toad_up", 677, 215, 1)
	else:
		# 站台上的人走到墩子后面就进里头去了。候见厅里只有等着的人，不走动。
		var gate := Control.new()
		gate.clip_contents = true
		gate.mouse_filter = Control.MOUSE_FILTER_IGNORE
		gate.position = Vector2(-120, 0)
		gate.size = Vector2(503, 270)
		nearby.add_child(gate)
		# 律师比人流快三倍，两边都绕 960 一圈，所以每次追上别人都在墩子后面或画面外头，不会在站台中间叠住。
		var far := _folk(gate, [432.0], Color(0.05, 0.06, 0.065), Color(0.22, 0.24, 0.25), Color(0.44, 0.47, 0.48))
		far.hurry(780, 212, 1, 42, 20, 960)
		# 衣服各有底色，旧、闷，不碰红：海象蓝灰、鹭灰白、蛤蟆橄榄、乌龟灰绿、兔子旧蓝、羊卡其、老鼠灰青。
		_dressed([432.0], ["171b20", "2b323b", "495460", "78838b"], "b4bfbf", gate).stroll("walrus", 300, 215, 1, 14, 20, 960)
		_dressed([432.0], ["1c1c1a", "383732", "5e5b52", "918b7c"], "c4c4b7", gate).stroll("heron", 620, 215, 1, 14, 20, 960)
		nearby.add_child(_still(here + "near"))
		_dressed([530.0], ["1a1913", "322f26", "55503d", "837a5b"], "dcb980").stay("toad_box", 414, 212, 1)
		_dressed([530.0], ["161a19", "2a322e", "48544b", "747f6e"], "dcb980").stay("tortoise", 478, 213, 1)
		# 兔子和羊吃大窗的光，老鼠母子吃三号机的光。
		_dressed([770.0], ["151920", "28323d", "45525f", "74838d"], "bfcaca").stay("hare", 812, 214, 1)
		_dressed([770.0], ["1c1916", "393329", "605747", "908470"], "bfcaca").stay("ibex", 926, 212, -1)
		_dressed([1291.0], ["171b1b", "2a3232", "465150", "738180"], "bfcaca").stay("mice", 1090, 213, 1)
	if not central:
		_cone(312, 70, 218, 12, 92, Color(0.78, 0.86, 0.9), 0.15)
		_cone(1291, 86, 214, 60, 112, Color(0.78, 0.86, 0.9), 0.11)


func _folk(parent: Node, lights: Array[float], lo: Color, hi: Color, rim: Color, glow := Color(0.38, 0.49, 0.525)) -> FOLK:
	var some := FOLK.new()
	some.walk = art(PEOPLE + "walk.png")
	some.wait = art(PEOPLE + "wait.png")
	some.lawyer = art(PEOPLE + "lawyer.png")
	some.lights = lights
	some.dye(lo, hi, rim, glow)
	parent.add_child(some)
	return some


## 衣服四档，亮边只在朝灯那一侧，走到灯底下很快换边。
func _dressed(lights: Array[float], cloth: Array[String], rim: String, parent: Node = nearby) -> FOLK:
	var some := _folk(parent, lights, Color(cloth[0]), Color(cloth[3]), Color(rim), Color("efc680"))
	some.cloth(Color(cloth[1]), Color(cloth[2]))
	some.snap = 6.0
	return some


## 和兜帽大街的路灯同一种光锥：上面亮，落到地面淡掉。
func _cone(x: float, top: float, bottom: float, narrow: float, broad: float, tint: Color, power: float) -> void:
	var middle := lerpf(top, bottom, 0.55)
	var waist := lerpf(narrow, broad, 0.55) * 0.5
	var u := narrow * 0.5
	var v := broad * 0.5
	var half := power * 0.52
	_beam([Vector2(x - u, top), Vector2(x + u, top), Vector2(x + waist, middle), Vector2(x + v, bottom), Vector2(x - v, bottom), Vector2(x - waist, middle)], [power, power, half, 0.0, 0.0, half], tint)


## 一片加亮的光，每个角各有各的强弱。
func _beam(corners: Array[Vector2], powers: Array[float], tint: Color) -> void:
	var beam := Polygon2D.new()
	beam.polygon = PackedVector2Array(corners)
	beam.vertex_colors = PackedColorArray(powers.map(func(p: float) -> Color: return Color(tint, p)))
	var blend := CanvasItemMaterial.new()
	blend.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	beam.material = blend
	nearby.add_child(beam)


func _drizzle(parent: Node2D, width: float, amount: int) -> void:
	var drizzle := RAIN.new()
	drizzle.amount = amount
	drizzle.lifetime = 1.35
	drizzle.area = Rect2(0, -10, width, 183)
	drizzle.speed = 114
	drizzle.bottom = 171
	drizzle.color = Color(0.62, 0.66, 0.7, 0.27)
	parent.add_child(drizzle)


func _yard(towers: Sprite2D) -> void:
	var walkers := CROWD.new()
	walkers.texture = art(ART + "visit/walkers.png")               # 雾里的灰影，颜色已经在图里
	walkers.frame_size = Vector2i(14, 11)
	walkers.frames = 8
	walkers.types = 4
	walkers.count = 18
	walkers.direction = -1
	walkers.feet_y = 145
	walkers.speed = Vector2(2.5, 2.55)
	walkers.stride = 0.3958
	walkers.tint = Color.WHITE
	towers.add_child(walkers)
	sweep = Node2D.new()
	sweep.draw.connect(_searchlight)
	towers.add_child(sweep)
	_drizzle(towers, 960, 1200)


func _searchlight() -> void:
	# 灯在挑台底下。扫过围墙和放风的路，画面遮罩由实心窗框和玻璃外铁网提供。
	var end_x := TOWER - 90.0 + roundf(51 * sin(elapsed * 0.42))
	for half_width: float in [32.0, 19.0]:
		sweep.draw_colored_polygon(PackedVector2Array([
			Vector2(TOWER - 2, 92), Vector2(TOWER + 3, 92),
			Vector2(end_x + half_width, 165), Vector2(end_x - half_width, 165)
		]), Color(0.74, 0.84, 0.89, 0.085))
	var pulse := 0.4 + 0.35 * sin(elapsed * 2)
	sweep.draw_rect(Rect2(TOWER + 9, 22, 2, 2), Color(0.66, 0.2, 0.15, pulse))


func follow(left: float, seconds: float) -> void:
	for i in planes.size():
		planes[i].position.x = left - roundf(left * rates[i])
	close.position.x = left
	shade.position.x = left
	mirror.set_shader_parameter("cam_left", left)
	if district == "central" and seconds >= next_glint:
		next_glint = seconds + randf_range(1.6, 4.5)
		_switch_windows()
	if district == "visit":
		elapsed = seconds
		sweep.queue_redraw()
