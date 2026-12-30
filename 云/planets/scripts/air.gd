extends Node
## 砂岩星球的光和空气：云影、树荫里的光斑和光束、远处的沙尘和热气、一天四段的颜色。怎么在别的块摆、每个参数什么意思看 docs/光和空气.md。
## 参数全在 data/air.json，图在 art/air/（tools/air_bake.py 烘的）。不开窗口看效果用 tools/air_look.py，和这里算法一样。
##
## 做法：不盖整屏的东西。每张图画的时候自己把光算上去（air.gdshader / air_far.gdshader），这里只管两件事：
##   1. 谁出现在场景里就给谁挂上对的材质（_hang），同一种共用一份；自己已经有材质的不碰。
##      只有一样例外：进屋以后屋外压暗，是盖一张一屏大的片（indoor.gd），不在屋里就不画。
##   2. 每 0.1 秒把云走到哪、现在是哪一段推给这几份材质。远处的层还要每帧告诉它走到哪了。
## 图的颜色没有改过，变身照旧读原图。启动参数 --noair 整个不要。
## 用法：main.gd 里 add_child 一个就行，换区域、换时间段它自己会看见。

const DATA := "res://planets/data/air.json"
const NEW := "res://planets/data/air_new.json"             # 新画面（main.newlook）用这一份
const SUN := preload("res://planets/scripts/sun.gd")
const PICS := "res://planets/art/air/"
const PARTS := ["morning", "noon", "afternoon", "evening"]
const DAY := preload("res://planets/scripts/day.gd")
const SHADER := preload("res://planets/scripts/air.gdshader")
const FAR := preload("res://planets/scripts/air_far.gdshader")
const SKY := preload("res://planets/scripts/air_sky.gdshader")
const STREET := 199.0                # 镜头在街上时的 y。远层的行数都是照这时候写的
const LIFE := preload("res://planets/scripts/air_life.gd")
const INDOOR := preload("res://planets/scripts/indoor.gd")
const SWAY := preload("res://planets/scripts/sway.gd")
const WIND := preload("res://planets/scripts/wind.gd")
const HAZE := Vector4(0.80, 0.69, 0.57, 0.0)       # 路人往街上的土色里混多少。外星身形的新图自己已经压暗，不混

var main: Node
var spec: Dictionary
var on := false                      # 这个区域有没有光
var now := {}                        # 现在的颜色和数，名字和 air.json「时段」里的一样，三个数的是 Vector3
var beat := 0                        # 第几个 0.1 秒
var _waiting: Array = []              # 等着挂太阳光的小物件：[精灵, 名字]
var _born := {}                       # 小物件名字 -> 原来摆的地方有几成暗
var home := Vector2.ZERO
var lap := 0.0
const MIMIC := preload("res://planets/scripts/octo_mimic.gd")
const HER_FEET := 31.0               # 和 sun.json「主角」的「宽」一样
var _foot_w := HER_FEET              # 她、她变成的东西脚下那条短影子这会儿半宽几格
var _foot_was := HER_FEET
var _flame := {}                     # 哪盏油灯 -> 墙上那朵火苗、每一格多亮
var _flame_beat := -1
var mats := {}                       # 种类 → 材质
var life: Array[Node2D] = []         # 两个画烟、鸟、草籽的：远的、近的
var stats := {"hung": 0, "beat_us": [], "push": 0}
var _area: Node2D
var _look: Node2D
var _from := "noon"
var _to := "noon"
var _next := ""                      # 正在换的时候又要换：等这次换完
var _turn := 1.0
var _own := false                    # 新画面：图只有晌午、傍晚两套，四段的数在 data/day.json。旧画面四段各有各的图
var _goal := "noon"                  # 正往哪一段走
var _row0 := {}                      # 这一趟从什么数
var _row1 := {}                      # 到什么数
var _k0 := 0.0                       # 从几成
var _k1 := 1.0                       # 到几成
var _d0 := 0.0                       # 早上还剩几成：从几成到几成
var _d1 := 0.0
var leg := 0                         # 天换过几趟，stream.gd 看它知道又换了一趟
var _sec := 0.0                      # 这一趟变多久，0 = 照 spec 的「过渡」
var _left := 0.0
var _skies := {}                     # 天和云：名字 → 材质
var _far := {}                       # 远处的层：名字 → {mat, speed}
var _lights := {}                    # 开着的块（连副本）→ {tex, box}
var _small := {}                     # 块的真名 → [小图, 框]，shade_at 用
var _cloud: Image
var _skyline: Image
var _ground := PackedVector2Array()
var _old_sheets: Callable
var _tints := {}                     # 上回推的那几个跟着镜头变的颜色，见 _tint()
var _floor := {}
var _fire: Node2D                   # 火盆的光（fire_cast.gd）
var _in := 0.0                       # 她在屋里几成
var sun: Node2D                      # 会动的太阳光（sun.gd，docs/太阳光.md）：新画面才有，--nosun 关掉。填好光的块里人和影子归它，这里只管景；没填的块照旧
var press := 0.0                     # 帝国飞碟有多近：0 平常，1 就在头顶。只有 drone.gd 写，灯、长影子、前景的布、路人、居民、环境声自己来读
var blown := 0.0                     # 草籽、远处的尘被风吹了多少秒的路，见 wind.gd 的 rush()
var hush := 0.0                      # 布和人停住几成。也只有 drone.gd 写：来的时候早早就停，走的时候比颜色晚一点再动
var shade_out: ColorRect              # 进屋以后把屋外压暗的那张片（indoor.gd）：新画面才有

func _ready() -> void:
	name = "Air"
	main = get_parent()
	var args := OS.get_cmdline_user_args()
	if "--noair" in args:
		set_process(false)
		return
	var fresh: bool = main.get("newlook") or "--newlook" in args          # main 挂上这里以后才读启动参数，所以自己也看一眼
	spec = JSON.parse_string(FileAccess.get_file_as_string(NEW if fresh else DATA))
	if fresh and not "--nosun" in args:
		sun = SUN.new()
		add_child(sun)
	if fresh:
		shade_out = INDOOR.new()
		shade_out.air = self
		add_child(shade_out)
		var fronts := preload("res://planets/scripts/room_front.gd").new()      # 屋里的大前景
		fronts.air = self
		add_child(fronts)
	for q in spec["地下"]: _ground.append(Vector2(q[0], q[1]))
	_own = fresh
	if "--airtest" in args:
		var t: Node = load("res://planets/scripts/air_selftest.gd").new()
		t.main = main
		t.air = self
		add_child(t)
		t.call_deferred("run")

# ---------------------------------------------------------------- 进、出一个区域
func _process(dt: float) -> void:
	WIND.now = main.clock
	WIND.still = 1.0 - hush
	WIND.dawn = dawn() if on else 0.0
	if main.area != _area: _bind(main.area)
	if not on: return
	if main.player.look != _look: _wear()
	if sun:
		_indoors()
		_mimic(dt)
		_flames()
	_step(dt)
	if _area.gou: _tint()
	_scroll()

func _bind(a: Node2D) -> void:
	_area = a
	_look = null
	_flame.clear()
	_lights.clear()
	_far.clear()
	_skies.clear()
	for l in life: l.queue_free()
	life.clear()
	on = a != null and a.id == str(spec["只在"])
	if not on: return
	if mats.is_empty(): _make()
	set_part(main.light_part() if _own else _part(), true, false)
	home = a.book.home_at
	if sun: _sun_up(a)
	_hang_area()
	if a.stream:
		_old_sheets = a.stream.sheets_for
		a.stream.sheets_for = _sheets
		a.stream.block_on.connect(_block_on)
		a.stream.block_off.connect(_block_off)
		for k in a.stream.blocks.size(): if a.stream.is_on(k): _block_on(k)
	for near in [false, true]:
		var l: Node2D = LIFE.new()
		l.air = self
		l.near = near
		l.z_index = a.chen_z + 1 if near else _world_z() - 1
		life.append(l)
		add_child(l)
	if is_instance_valid(_fire): _fire.queue_free()
	if sun: sun.by_fire(Vector4())
	var pot: Node = a.get_node_or_null("火盆")               # brazier.gd，关掉了、没图的时候没有
	if pot and not pot.is_queued_for_deletion() and pot.has_method("glow") and a.stream:
		_fire = load("res://planets/scripts/fire_cast.gd").new()
		_fire.air = self
		_fire.pot = pot
		add_child(_fire)
	_push()
	# _process 在 _wear 之后统一更新镜头，此时还没有新主角的材质。

## 最靠后的一层跟世界一起走的图在第几层。鸟、大烟囱的烟画在它后面
func _world_z() -> int:
	var z: int = _area.chen_z
	for s in _area.book.layers: if _area.v(s.speed) == Vector2.ONE and _area.stream and _area.stream.z_of.has(str(s.name)): z = mini(z, _area.stream.z_of[str(s.name)])
	return z

func _make() -> void:
	_cloud = _image("cloud.png")
	_skyline = _image("skyline.png")
	var man: float = spec["云影"]["人"]
	# 种类: [影子打几折, 自己会不会发光, 是不是在屋里]
	var kinds := {"world": [1.0, true, 0.0], "prop": [1.0, false, 0.0], "body": [man, false, 0.0], "indoor": [1.0, false, 1.0],
		"me": [man, false, 0.0], "fake": [1.0, false, 0.0], "crowd": [man, false, 0.0], "front": [1.0, false, 0.0], "pale": [1.0, true, 0.0], "shade": [1.0, true, 0.0]}
	for k in kinds:
		var set_: Array = kinds[k]
		var m := _material(SHADER)
		m.set_shader_parameter("spots_tex", load(PICS + "spots.png"))
		m.set_shader_parameter("soft", set_[0])
		m.set_shader_parameter("own", set_[1])
		m.set_shader_parameter("inside", set_[2])
		m.set_shader_parameter("front", k == "front")
		m.set_shader_parameter("pale", k == "pale")
		# 旧版 sand.tscn 没有井筒数据，保留着色器默认的零个光区。
		if spec.has("井筒"):
			for q: Array in [["wells", "框"], ["pools", "漏"], ["opens", "露天"]]: m.set_shader_parameter(q[0], _boxes(spec["井筒"][q[1]]))
		m.set_shader_parameter("cloth_shade", k == "shade")
		mats[k] = m
	mats.crowd.set_shader_parameter("haze", HAZE)

static func _boxes(rows: Array) -> PackedVector4Array:
	var out := PackedVector4Array()
	for q: Array in rows: out.append(Vector4(q[0], q[1], q[2], q[3]))
	return out

func _material(shader: Shader) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = shader
	m.set_shader_parameter("cloud_tex", load(PICS + "cloud.png"))
	m.set_shader_parameter("skyline_tex", load(PICS + "skyline.png"))
	m.set_shader_parameter("cloud_rim", float(spec["云影"]["边"]))
	return m

static func _image(n: String) -> Image:
	var im: Image = (load(PICS + n) as Texture2D).get_image()
	if im.is_compressed(): im.decompress()
	return im

# ---------------------------------------------------------------- 挂材质
func _hang_area() -> void:
	for i in _area.layers.size():
		var s: Sprite2D = _area.layers[i]
		if s.has_meta("own_light"):                   # 新背景（--newlook）的光画在图里了
			if sun and not s in _area.backdrop.sky.pics.values(): sun.back(s, _area.ratios[i].x)          # 天的几层自己有傍晚那张图，不乘颜色
			continue
		s.material = _sky_mat(str(s.name)) if spec["天"]["层"].has(str(s.name)) else _far_mat(str(s.name), _area.ratios[i])
	for at in [_area.stream, _area.town, _area.stream.over if _area.stream else null, _area]:
		if at == null: continue
		for n in at.get_children(): _came(n)
		at.child_entered_tree.connect(_came)

## 场景里来了一样东西。图都是先定好第几层再挂上去的，所以看层数就知道它是什么
func _came(n: Node) -> void:
	if not n is Node2D or n == _area.stream or n == _area.town or _area.stream and n == _area.stream.over or n is Sprite2D and n in _area.layers or n in _area.unders: return
	if sun and n.has_method("dips"): sun.more_dips(n.dips)      # hang.gd：井底的梯子照在水里
	if n in _area.crowds and sun:
		sun.wear_pool(n, "路人", {"slope": _slope, "haze": HAZE})
		return
	if sun and n in _area.touches:        # touch.gd：草、瓦、滚着的罐子都画在它的两张画布上。图按晒得到的地方画的
		_hang(n, sun.prop(0.0))
		if n.has_method("shades"): sun.more_shadows(n.shades)
		return
	if sun and n.get_parent() == _area.town and n is Sprite2D and n.has_meta("path") and _sunny(n): return
	if n in _area.crowds:
		n.material = mats.crowd           # 他们本来那份材质只会混土色，这份也会
		return
	if n == main.people.law.get("_icons"): return           # 飞进包里的小图标，不是场景里的东西
	var town: Node2D = _area.town
	var z: int = n.z_index - (_area.chen_z - int(town.Z.player)) if town else 0
	var look: Variant = n.get("look")
	if look is Node2D:                    # 巡逻的人、居民、警察：只给身子。头上的记号、视线画在 n 自己身上，一直是亮的
		if sun and look.get("_spr"):
			var b: Dictionary = look.book
			var o := _man_book(look)
			var house := _house_at(n.global_position) if town and z == int(town.Z.in_folk) else ""
			if house != "": o.room = house
			if house != "" or not (town and z == int(town.Z.in_folk)): _dress(look, o)      # 屋里的人，那栋还没填灯的照旧
			if n.get("_seat") is Node2D:       # 坐着的人自己带的小凳，也跟着屋里、街上的光
				if house != "": sun.room(n._seat, house, Vector2.ZERO, "凳")
				elif not (town and z == int(town.Z.in_folk)): n._seat.material = sun.prop(0.0)
				else: n._seat.material = mats.indoor
		_hang(look, mats.indoor if town and z == int(town.Z.in_folk) else mats.body)
		return
	if sun and n.has_meta("house") and sun.has_house(n.get_meta("house")):      # 屋里会动的梯子（area.gd 的 _build_hang）：和「室内」那张一样的光
		sun.room(n, n.get_meta("house"))
		stats.hung += 1
		return
	if n.has_meta("speed"):               # 跨块的大图（stream.gd 的 wides）：坡后面的、最前面的、贴在房子外面的
		var v: Vector2 = n.get_meta("speed")
		n.material = mats.front if v.x > 1.0 else _far_mat(n.get_meta("layer", ""), v) if v.x < 1.0 else mats.indoor if n.get_meta("inside", false) else mats.pale if n.get_meta("layer", "") == "影" else mats.shade if str(n.get_meta("layer", "")).begins_with("街影") else mats.world
		stats.hung += 1
		return
	if n.get_parent() == _area.stream:
		for s in _area.stream.z_of:
			if _area.stream.z_of[s] != n.z_index: continue
			var speed: Vector2 = _speed(s)
			n.material = mats.world if speed == Vector2.ONE else mats.front if speed.x > 1.0 else _far_mat(s, speed)
		stats.hung += 1
		return
	if n.get_parent() == town:
		n.material = mats.indoor if z >= int(town.Z.inside) and z <= int(town.Z.in_folk) else mats.prop if z == int(town.Z.out_prop) else mats.world
		stats.hung += 1
		return
	if n is CanvasItem: _hang(n, mats.indoor if town and z >= int(town.Z.inside) and z <= int(town.Z.in_folk) else mats.prop)

func _man_book(look: Node2D) -> Dictionary:
	var b: Dictionary = look.book
	var o := {"cell": [b.frame[0], b.frame[1], b.anchor[0], b.anchor[1] + 1], "slope": _slope}
	var feet: Dictionary = sun.spec["脚宽"]
	if feet.has(look.who): o.feet = feet[look.who]
	return o

func _dress(look: Node2D, o: Dictionary) -> void:
	var bare: Texture2D = look.bare_sheet() if look.has_method("bare_sheet") else null
	if bare:                              # 每人两张图的：太阳光照在「_素」上，画好逆光的那张留给没填光的块
		o.painted = look._spr.texture
		look._spr.texture = bare
	sun.wear(look._spr, sun.spec["谁用哪档"].get(look.who, "人"), o)

## 脚本自己造的人（推缸的滚叔和他赶的鹅、装成缸的那位），不走 _came 里「有 look 的」那条路：每帧叫，头一回才真挂
func dress(look: Node2D) -> void:
	if not on or not mats.has("world"): return
	if sun == null: look._spr.material = mats.world
	elif not look.has_meta("dressed") or look.get_meta("dressed") != sun:
		look.set_meta("dressed", sun)
		_dress(look, _man_book(look))

func _speed(layer: String) -> Vector2:
	for b in _area.stream.blocks: for s in b.layers: if str(s.name) == layer: return _area.v(s.speed)
	return Vector2.ONE

## 这个节点和它底下所有的，连以后才加的。自己有材质的不动
func _hang(n: Node, m: ShaderMaterial, skip: Node = null) -> void:
	if n == skip or not n is CanvasItem: return
	var up := n.get_parent()
	if up and n == up.get("_deep"): m = _far_mat("后一", Vector2(up._deep_at[1], up._deep_at[3] if up._deep_at.size() > 3 else 1.0))      # touch.gd 里挂在「后一」那层上的泥筐：多快跟它自己记的走
	if n.material == null and not n.use_parent_material:
		n.material = m
		stats.hung += 1
	for c in n.get_children(): _hang(c, m, skip)
	var more := _hang.bind(m, skip)
	if not n.child_entered_tree.is_connected(more): n.child_entered_tree.connect(more)

## 主角换了样子。眼睛不管：黑地方也要看得见她看哪；变成的东西和真的东西一样亮，不然一眼就认出来
func _wear() -> void:
	_look = main.player.look
	var fake: Variant = _look.get("_fake")
	if fake is CanvasItem: fake.material = mats.fake
	if sun:
		sun.player_look = _look
		mats.fake.set_shader_parameter("by_us", true)
		mats.fake.set_shader_parameter("middle", Vector2(MIMIC.FX, 40.0))
		sun.share(mats.fake)
	if sun and _look.get("_spr") and _look.get_script().resource_path.ends_with("look_octo.gd"): sun.wear(_look._spr, "章鱼", {"ground": _floor_below})
	if sun and _look.get_script().resource_path.ends_with("look_hero.gd"): sun.wear(_look._spr, "主角", {"ground": _her_floor})
	_hang(_look, mats.me, _look.get("_eyes"))

## 她变成的东西脚下也有影子，跟着太阳。变到一半两张叠着，长影子各投各的，拼起来正好是这会儿的样子；短影子只有一条，慢慢变宽变窄
func _mimic(dt: float) -> void:
	var fake: Variant = _look.get("_fake")
	if not fake is Sprite2D or not _look.get("_spr") or not _look.has_method("land_y"): return
	var both: Vector2i = _look._wide
	var alone: bool = fake.visible and not _look._spr.visible
	_foot_w = move_toward(_foot_w, clampf((both.y - both.x) * 0.5 - 1.0, 6.0, 40.0) if alone else HER_FEET, dt * 120.0)
	if fake.visible: sun.cast(fake, "主角", {"cell": [MIMIC.CW, MIMIC.CH + _look._pad, MIMIC.FX, MIMIC.FY + _look._pad], "ground": _her_floor}, _look._spr)
	if _foot_w == _foot_was: return
	_foot_was = _foot_w
	sun.widen(fake, _foot_w)
	sun.widen(_look._spr, _foot_w)

## 油灯照人的强弱跟着墙上那朵火苗：火苗这一格画得多亮就多亮一点，只取三成，亮不过一成多。灯没读进来就照平常的
func _flames() -> void:
	if beat == _flame_beat or not _area.stream: return
	_flame_beat = beat
	var out := PackedFloat32Array()
	for q: Array in sun.book.get("油灯", []):
		var key := "%d,%d" % [int(q[0]), int(q[1])]
		if not _flame.has(key): _flame[key] = {"w": _flame_of(Vector2(q[0], q[1])), "bright": sun.spec["火苗"].get(key, [])}
		var f: Dictionary = _flame[key]
		var lit: bool = f.w != null and f.w.node != null and is_instance_valid(f.w.node) and not f.bright.is_empty()
		out.append(float(f.bright[f.w.node.frame % f.bright.size()]) if lit else 1.0)
	sun.flicker(out)

func _flame_of(at: Vector2) -> Variant:
	for w: Dictionary in _area.stream.wides:
		if not w.spec.has("cells") or w.spec.get("add", false) or w.size.x > 12.0 or not "火" in str(w.spec.layer): continue
		if (_area.v(w.spec.at) + w.size * 0.5).distance_to(at) < 9.0: return w
	return null

func _sky_mat(layer: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = SKY
	_skies[layer] = m
	return m

func _far_mat(layer: String, speed: Vector2) -> ShaderMaterial:
	if _far.has(layer): return _far[layer].mat
	var f: Dictionary = spec["远层"].get(layer, spec["远层"]["后二"])
	var m := _material(FAR)
	m.set_shader_parameter("dust_tex", load(PICS + "dust.png"))
	m.set_shader_parameter("span", Vector2(f["高"][0], f["高"][1]))
	m.set_shader_parameter("shadow", float(f["影"]))
	m.set_shader_parameter("low_from", float(f["底从"]))
	m.set_shader_parameter("shimmer_at", float(f.get("热", 0.0)))
	_far[layer] = {"mat": m, "speed": speed, "f": f}
	return m

# ---------------------------------------------------------------- 光照图跟着块来去
func _light_path(id: String) -> String:
	return "%slight_%s.png" % [PICS, id] if spec["图"].has(id) else ""

## 排在人的图后面，一起在后台读
func _sheets(k: int) -> Array:
	var out: Array = _old_sheets.call(k) if _old_sheets.is_valid() else []
	var p := _light_path(_real(k))
	if sun: out = out + sun.sheets_for(_real(k))
	return out if p == "" else out + [p]

func _real(k: int) -> String:
	return str(_area.stream.blocks[k].id).get_slice("@", 0)

func _block_on(k: int) -> void:
	var id := _real(k)
	var move := Vector2.ZERO              # 副本比真的那块挪了多远
	for b in _area.stream.blocks: if b.id == id: move = _area.stream.blocks[k].rect.position - b.rect.position
	if sun: sun.block_on(id, move, k)
	if not spec["图"].has(id): return
	var f: Array = spec["图"][id]["框"]
	_lights[k] = {"tex": load(_light_path(id)), "box": Rect2(f[0] + move.x, f[1] + move.y, f[2], f[3]), "id": id, "move": move}
	if not _small.has(id): _small[id] = [_image("shade_%s.png" % id), Rect2(f[0], f[1], f[2], f[3])]
	_push()

func _block_off(k: int) -> void:
	_lights.erase(k)
	if sun: sun.block_off(k)

## 太阳光挂上来。人站的那层下面画影子，人前面画光柱和近处的沙尘
func _sun_up(a: Node2D) -> void:
	var z: int = a.chen_z - (int(a.town.Z.player) if a.town else 9)
	if sun.book.is_empty():
		sun.open("taowa", func() -> Vector2: return main.area.origin, {"影": z + 7, "倒影": z + 8, "屋影": z + int(a.town.Z.in_folk) if a.town else z, "窗": z + int(a.town.Z.out_prop) if a.town else z, "后尘": _world_z() - 1, "光柱": a.chen_z + 1, "前尘": a.chen_z + 2})
		sun.more_shadows(_ox_feet)
		for id in sun.book["块"].keys():                    # 新图还没接进来的、数据里写了「先别开」的，当没填
			var b: Dictionary = sun.book["块"][id]
			if b.get("先别开", false) or b.get("等图", false) and not ResourceLoader.exists("res://planets/art/newlook/areas/%s/main.png" % id) or not ResourceLoader.exists("res://planets/art/sun/taowa_%s.png" % id):          # 最后一条：遮罩还没烘出来
				sun.book["块"].erase(id)
				sun.book["处"] = sun.book["处"].filter(func(q): return q.get("等图", "") != id)
	sun.home = home
	sun.bare.clear()
	if a.stream:
		for b in a.stream.blocks:
			var id := str(b.id).get_slice("@", 0)
			if not sun.has_block(id) and not sun.book["不用填"].has(id): sun.bare.append(Rect2(b.rect.position - home, b.rect.size))
			elif sun.has_block(id):
				for r in sun.book["块"][id].get("照旧", []): sun.bare.append(Rect2(r[0], r[1], r[2], r[3]))      # 填好的块里晒不到太阳的窖，照平常画
	sun.set_part(main.light_part() if _own else _from, true)

## 赶集路上拴着的那头牛是 tether.gd 自己画的，不走 _came：身子底下的影子在这儿补
func _ox_feet() -> Array:
	var t: Variant = main.people.law.get("tether") if is_instance_valid(main.people) and is_instance_valid(main.people.law) else null
	if not is_instance_valid(t) or not t.visible or not t._pics.has("牛"): return []
	var foot: Vector2 = t.home + _area.v(t.spec.ox)
	return [[foot + Vector2(-2, 0), 27.0, 0.0, _slope(foot)]]

## 世界坐标 p 那里的光柱归不归太阳光画：填好的块归它，没填的、--nosun 的还当图画（stream.gd 问）
func sun_at(p: Vector2) -> bool:
	return sun != null and sun.filled(p - sun.home)

## 房子的前墙、屋里的画、小物件：太阳光那边接得住就接过去，返回 true
func _sunny(n: Sprite2D) -> bool:
	var path: String = n.get_meta("path")
	var town: Node2D = _area.town
	if "/houses/" in path:
		var id := path.get_base_dir().get_base_dir().get_base_dir().get_file() + "/" + path.get_base_dir().get_file()      # 块/房子：暗渠和槐树下各有一个 gang
		var part := path.get_file().get_basename()
		if not sun.has_house(id): return false
		var at: Array = sun.book["屋"][id]["在"]
		if part == "前墙": sun.wall(n, id)
		elif part in ["室内", "漏光"]:
			sun.room(n, id, n.position - sun.home - Vector2(at[0], at[1]), "室内" if part == "室内" else "")
			return true
		return false
	var i := int(n.get_meta("order")) - 100000
	if i < 0: return false
	var q: Dictionary = town.props[i / 2]
	var house: String = town.real(str(q.spec.get("house", "")))
	if house != "":
		if sun.has_house(house): sun.room(n, house, Vector2.ZERO, "光" if path.ends_with("_光.png") else "")
		return sun.has_house(house)
	if i % 2 == 0: return false             # 单独一张的旧影子，跟着地走
	n.material = mats.prop
	_waiting.append([n, str(q.spec.id)])
	return true

## 小物件要等它那一块的影子图开了，才知道摆的地方背不背阴。挪过的按没挪之前的算
func _props_wait() -> void:
	for i in range(_waiting.size() - 1, -1, -1):
		var n: Variant = _waiting[i][0]
		if is_instance_valid(n):
			var p: Vector2 = n.position - sun.home + n.texture.get_size() * 0.5
			if not sun.ready_at(p): continue
			n.material = sun.prop(_born.get_or_add(_waiting[i][1].replace("@e", "").replace("@w", ""), sun.shade_at(p)))
		_waiting.remove_at(i)

func _house_at(p: Vector2) -> String:
	for h in _area.town.houses.values():
		var id: String = _area.town.real(str(h.spec.id))
		if sun.has_house(id) and _area.town.in_rooms(h, p): return id
	return ""

const IN_FROM := 0.28                  # 镜头那个钟走到几成，前墙开始让：door.gd 的 HUSH / DIM
## 她进了哪栋屋、前墙淡了几成
func _indoors() -> void:
	if not _waiting.is_empty(): _props_wait()
	if not _area.town or not _look.get("_spr"): return
	var best := ""
	var k := 0.0
	var way := false                   # 这栋有没有门。best 是 real() 转过的名字，副本那栋不能拿它回头查
	for id in _area.town._here:
		var h: Dictionary = _area.town.houses[id]
		if h.dim > k:
			k = h.dim
			way = h.has("way")
			best = _area.town.real(id)
	sun.enter(_look._spr, best, smoothstep(IN_FROM if way else 0.0, 1.0, k))      # 墙让开了，屋里的光才照到她身上，和屋里一起稳

## p 脚下那条路的坡，往右 1 往下多少
func _slope(p: Vector2) -> float:
	var a: float = _area.floor_y(p.x - 8.0, p.y, 12.0)
	return (_area.floor_y(p.x + 8.0, p.y, 12.0) - a) / 16.0

## 她脚底下最近的一层地，世界 y。没有就是 INF
func _floor_below(x: float) -> float:
	var y: float = main.player.feet().y - 8.0
	var best := INF
	for f in _area.floors_at(x): if f >= y and f < best: best = f
	return best

## 主角脚下画出来的地（台阶、瓦、石头一级一级的）；爬着、被拎着、底下太深的时候照原来的
func _her_floor(x: float) -> float:
	return _look.land_y(x) if _look.on_land() and _look.land_y(_look.b.px) != INF else _floor_below(x)

## 现在按哪一段的颜色。没单独调的段照别的
func _part() -> String:
	return spec.get("时段照", {}).get(main.light_part(), main.light_part())

# ---------------------------------------------------------------- 时间
## 换到 p 那一段，慢慢变过去。now_ = true 马上变（测试、出图用）
func set_part(p: String, now_ := false, push := true) -> void:
	if sun and push: sun.set_part(p, now_)
	if _own:                             # 换到一半又换，从这会儿接着走
		_from = "noon"
		_to = "evening"
		var row := DAY.light(spec["时段"], p)
		var k := smoothstep(0.0, 1.0, _turn)
		var mid := {}
		if not now_: for key in row: mid[key] = DAY.mix(_row0[key], _row1[key], k)
		_row0 = row if now_ else mid
		_k0 = DAY.deg(p) if now_ else _mixed()
		_d0 = float(p == "morning") if now_ else dawn()
		_row1 = row
		_k1 = DAY.deg(p)
		_d1 = float(p == "morning")
		leg += 1
		_goal = p
		_turn = 1.0 if now_ else 0.0
		if now_ and push: _push()
	elif now_:
		_from = p
		_to = p
		_next = ""
		_turn = 1.0
		if push: _push()
	elif _turn < 1.0: _next = p if p != _to else ""
	elif p != _to:
		_from = _to
		_to = p
		_turn = 0.0

## 下一趟变多久（day.gd）
func pace(sec: float) -> void:
	_sec = sec
	if sun: sun.pace = sec

## 从 _from 到 _to 变到第几成
func _mixed() -> float:
	return lerpf(_k0, _k1, smoothstep(0.0, 1.0, _turn))

func turning() -> bool:
	return _turn < 1.0

## 这一趟天光走了几成。天刚说要走、这边还没起步的那一下是 -1
func gone() -> float:
	return -1.0 if main.light_part() != _goal else smoothstep(0.0, 1.0, _turn)

## 傍晚变到第几成：0 白天，1 全变过去了
func dusk() -> float:
	return lerpf(float(_from == "evening"), float(_to == "evening"), _mixed())

## 早上还剩几成：1 早上，0 别的时候
func dawn() -> float:
	if _own: return lerpf(_d0, _d1, smoothstep(0.0, 1.0, _turn))
	return lerpf(float(_from == "morning"), float(_to == "morning"), _mixed())

## 太阳底下、地底下、屋里、最前面那层各乘什么。凉沟的傍晚跟着镜头高低变，和镇上不是一套：镜头在那儿就换成它的（lianggou.gd 的 dusk），走出来慢慢换回去。
## 所以有凉沟的时候每帧都算，变了才推
func _tint() -> void:
	var q := {"lit": now["亮"], "below": now["地下色"], "room": now["屋里"], "front_mul": now["近"], "dull": now.get("背光", Vector3.ONE), "rim": now.get("窄亮", 0.0), "core": 0.0}
	if _area.gou:
		_area.gou.dusk(q, dusk())
		var there: float = _area.gou.share(_area.origin - _area.gou.at)
		var dawn := Vector3.ONE.lerp(now.get("凉沟", Vector3.ONE), there)      # 凉沟只认天黑几成，早上几乎等于晌午：整个再乘一遍早上的
		q["dull"] = (q["dull"] as Vector3).lerp(Vector3.ONE, there)            # 李子色只给红土那边，绿叶子不乘
		q["core"] = clampf(float(q["rim"]) * 2.0, 0.0, 1.0)            # 沟里太阳的圆心早上不乘色，和镇上一样白亮
		q["rim"] = float(q["rim"]) * (1.0 - there)
		for key: String in ["lit", "below", "room", "front_mul"]: q[key] = (q[key] as Vector3) * dawn
	if q != _tints:
		_tints = q
		for m in mats: for key in q: mats[m].set_shader_parameter(key, q[key])
	if sun: sun.plain({"plain_lit": q.lit, "plain_below": q.below, "plain_room": q.room, "plain_ground": _floor.ground, "plain_grounds": float(_floor.grounds), "plain_dull": q.dull, "plain_rim": q.rim})

func _step(dt: float) -> void:
	if _own:
		if main.light_part() != _goal: set_part(main.light_part())
	elif _part() != (_next if _next != "" else _to): set_part(_part())
	_left += dt
	var every: float = spec["一格"]
	if _left < every: return
	var n := int(_left / every)
	_left -= n * every
	beat += n
	blown += n * every * WIND.rush(_area.origin.x + 240.0)
	if _turn < 1.0:
		_turn = minf(_turn + n * every / (_sec if _sec > 0.0 else float(spec["过渡"])) * (3.0 if _next != "" else 1.0), 1.0)      # 后面还排着一段就换快点
		if _turn >= 1.0 and _next != "":
			_from = _to
			_to = _next
			_next = ""
			_turn = 0.0
	var t := Time.get_ticks_usec()
	_push()
	for l in life: l.beat()
	stats.beat_us.append(Time.get_ticks_usec() - t)
	if stats.beat_us.size() > 5000: stats.beat_us = stats.beat_us.slice(2500)

## 飞碟近了几成。灯缩小，主角和人的长影子拉长变实。0 的时候每个数都和没有它一样
func press_to(k: float) -> void:
	if k == press or absf(k - press) < 0.02 and k > 0.0 and k < 1.0: return
	press = k
	if not on: return
	_push()
	if sun: sun.press_to(k)

func seconds() -> float:
	return beat * float(spec["一格"])

static func _mix(a: Variant, b: Variant, k: float) -> Variant:
	if a is Array: return Vector3(lerpf(a[0], b[0], k), lerpf(a[1], b[1], k), lerpf(a[2], b[2], k))
	return lerpf(float(a), float(b), k)

func _push() -> void:
	stats.push += 1
	var k := _mixed()
	var a: Dictionary = _row0 if _own else spec["时段"][_from]
	var b: Dictionary = _row1 if _own else spec["时段"][_to]
	for key in a: now[key] = _mix(a[key], b[key], smoothstep(0.0, 1.0, _turn))
	var c: Dictionary = spec["云影"]
	var ring: Dictionary = _area.ring_at(_area.origin.x + 240.0) if _area.stream else {"w": 0.0, "home_at": Vector2.ZERO}
	home = _area.room_at(_area.origin + Vector2(240, 135)).home if _area.stream else Vector2.ZERO
	lap = float(_area.laps) * float(ring.w)
	var deep: bool = home != _area.book.home_at           # 暗渠那一间整个在地底下
	var all := {"home": home, "lap": lap, "slope": now["斜"], "cloud_grow": now["云"], "cloud_run": seconds() * float(c["快"]),
		"cloud_reach": Vector3(c["哪里"][0][0], c["哪里"][0][1], c["收边"]), "low": now["底"], "low_line": Vector2(now["日线"], now["日线起伏"]),
		"beat": float(beat), "dark": now["暗"]}
	var here := all.duplicate()
	here.merge({"frame": Vector2(PARTS.find(_from), PARTS.find(_to)), "turn": k, "leaf": now["荫"],
		"cloud_deep": now["云深"], "spots": now["斑"], "beam_add": now["束色"] / 255.0 * 0.062 * now["束"] * (1.0 - 0.75 * press), "lamps": now["灯"] * (1.0 - 0.75 * press), "lamp": now["灯色"],
		"window": now["窗"] / 255.0, "grounds": 2 if deep else _ground.size(),
		"ground": PackedVector2Array([Vector2(-9999, -9999), Vector2(9999, -9999)]) if deep else _ground})
	var near := _nearest()
	for i in 2:
		var tail := "" if i == 0 else "2"
		here["box" + tail] = Vector4() if i >= near.size() else Vector4(near[i].box.position.x, near[i].box.position.y, near[i].box.size.x, near[i].box.size.y)
		if i < near.size(): here["light_tex" + tail] = near[i].tex
	for m in mats: for key in here: mats[m].set_shader_parameter(key, here[key])
	if spec.has("井筒"):
		for m in mats:                        # 暗渠那一间用井筒和地面，镇上这一间用漏光和露天
			mats[m].set_shader_parameter("well_count", spec["井筒"]["框"].size() if deep else 0)
			mats[m].set_shader_parameter("pool_count", 0 if deep else spec["井筒"]["漏"].size())
			mats[m].set_shader_parameter("open_count", 0 if deep else spec["井筒"]["露天"].size())
			mats[m].set_shader_parameter("well_lit", now["井里"])
			mats[m].set_shader_parameter("crust", Vector2(spec["井筒"]["地面"][0], spec["井筒"]["地面"][1]) if deep else Vector2(-99999.0, -99999.0))
	var gust := PackedFloat32Array()      # 布的影子跟着布晃：和 sway.gd 同一阵风
	var from: float = _area.origin.x - 60.0
	for i in 16: gust.append(SWAY.wave(floorf(main.clock / SWAY.BEAT + 0.00001) * SWAY.BEAT - (from + i * 40.0) / 95.0 + 49.6, 2.8) * (1.0 - hush))
	mats.shade.set_shader_parameter("gust", gust)
	mats.shade.set_shader_parameter("gust_x", from)
	_floor = {"ground": here.ground, "grounds": here.grounds}
	_tint()
	for n in _skies:
		var pic: String = PICS + str(spec["天"]["层"][n]["图"])
		_skies[n].set_shader_parameter("from_tex", load("%s_%s.png" % [pic, _from]))
		_skies[n].set_shader_parameter("to_tex", load("%s_%s.png" % [pic, _to]))
		_skies[n].set_shader_parameter("turn", k)
		_skies[n].set_shader_parameter("drift", seconds() * float(spec["天"]["层"][n].get("飘", 0.0)))
	for n in _far:
		var f: Dictionary = _far[n].f
		var m: ShaderMaterial = _far[n].mat
		for key in all: m.set_shader_parameter(key, all[key])
		m.set_shader_parameter("far_mul", now["远"])
		m.set_shader_parameter("air_color", now["气色"] / 255.0)
		m.set_shader_parameter("air", Vector2(f["气"][0], f["气"][1]) * now["气"])
		m.set_shader_parameter("dust", float(f["尘"]) * now["尘"])
		m.set_shader_parameter("dust_run", blown * float(f["流"]))
		m.set_shader_parameter("shimmer", float(f.get("抖", 0)) * now["抖"])

## 离镜头最近的两张光照图。一块至少有一屏宽，所以一屏里最多同时看见两张
func _nearest() -> Array:
	var mid: Vector2 = _area.origin + Vector2(240, 135) - home
	var out := _lights.values()
	out.sort_custom(func(p, q): return _gap(p.box, mid) < _gap(q.box, mid))
	return out.slice(0, 2)

static func _gap(r: Rect2, p: Vector2) -> float:
	return p.distance_to(p.clamp(r.position, r.end))

## 每帧：远处的层走到哪了；她在不在屋里
func _scroll() -> void:
	var cam: Vector2 = _area.origin
	if sun and _area.backdrop:
		_area.backdrop.night = float(sun.now["夜"])
		_area.backdrop.low = sun.low_at(sun._sky_at(sun._cam()))
		_area.backdrop.wash = Color(sun.now["天"][0], sun.now["天"][1], sun.now["天"][2])
	for n in _far:
		var v: Vector2 = _far[n].speed
		_far[n].mat.set_shader_parameter("cam", cam)
		_far[n].mat.set_shader_parameter("scroll", Vector2(floorf((cam.x - home.x + lap) * v.x + 0.5), STREET + floorf((cam.y - home.y - STREET) * v.y + 0.5)))
	var want := 1.0 if _area.town and _area.town.indoors(main.player.feet()) else 0.0
	if _in != want:
		_in = move_toward(_in, want, get_process_delta_time() / 0.4)
		mats.me.set_shader_parameter("inside", _in)
		mats.fake.set_shader_parameter("inside", _in)
		if sun and _look.get("_spr") and _look._spr.material is ShaderMaterial: _look._spr.material.set_shader_parameter("plain_in", _in)

# ---------------------------------------------------------------- 给别人查
func lights() -> Array:
	return _lights.values()

func part_now() -> String:
	return _to if _mixed() > 0.5 else _from

## 世界坐标 p 那一点现在多暗：0 太阳底下，1 最深的影子。树荫、云影、早晚照不到太阳的地方都算，光斑不算。没有光的区域一直是 0
func shade_at(p: Vector2) -> float:
	if not on: return 0.0
	p = (p - home).floor()
	var k := 0.0
	for l in _lights.values():
		if not l.box.has_point(p): continue
		var im: Image = _small[l.id][0]
		var q := Vector2i((p - l.box.position) / 8.0)
		var h := im.get_height() / 4
		if q.x < im.get_width() and q.y < h: k = lerpf(im.get_pixel(q.x, q.y + h * PARTS.find(_from)).r, im.get_pixel(q.x, q.y + h * PARTS.find(_to)).r, _mixed())
	return maxf(k, maxf(_low_sun(p), cloud_at(p) * float(now["云深"]))) * (1.0 - under(p))

## 0 没有云 / 0.5 边上 / 1 云影正中
func cloud_at(p: Vector2) -> float:
	var c: Dictionary = spec["云影"]
	var r: Array = c["哪里"][0]
	var edge: float = c["收边"]
	var th: float = 128.0 - now["云"] + clampf(maxf(r[0] + edge - p.x, p.x - r[1] + edge) / edge, 0.0, 1.0) * 140.0
	var x := p.x + lap - floorf(p.y * now["斜"]) - floorf(seconds() * float(c["快"]))
	var h := roundf(_cloud.get_pixel(posmod(int(x), _cloud.get_width()), posmod(int(p.y), _cloud.get_height())).r * 255.0) + 0.01
	return (float(h >= th) + float(h >= th + float(c["边"]))) * 0.5

func _low_sun(p: Vector2) -> float:
	var line: float = now["日线"] - floorf(_skyline.get_pixel(posmod(int(p.x + lap), _skyline.get_width()), 0).r * now["日线起伏"] + 0.001)
	return now["底"] * (float(p.y >= line) + float(p.y >= line + 4.0)) * 0.5

## 地底下 1，地上 0
func under(p: Vector2) -> float:
	# 角色的物理帧可能早于 _process 绑定新区域。这时先按地上算，--noair 也走这里。
	if not on or not is_instance_valid(_area) or _area != main.area: return 0.0
	if _area.stream and home != _area.book.home_at: return 1.0
	return clampf(floorf((p.y - ground_y(p.x)) / 7.0) / 3.0, 0.0, 1.0)

func ground_y(x: float) -> float:
	var y := _ground[0].y
	for i in _ground.size() - 1:
		if x >= _ground[i].x: y = lerpf(_ground[i].y, _ground[i + 1].y, clampf((x - _ground[i].x) / (_ground[i + 1].x - _ground[i].x), 0.0, 1.0))
	return y
