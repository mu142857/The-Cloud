extends Node2D
## 太阳光：人身上朝太阳的亮边、进影子变暗、进光柱变亮，脚下跟着太阳转的影子，光柱和里面的灰，贴地的沙尘。天自己归 sky.gd，这里只问它太阳在哪。
## 哪张地图都能挂。不认识 main / area / player，要什么都由挂它的人给。怎么接、数据怎么填看 docs/太阳光.md。
##   var sun := SUN.new();  add_child(sun)
##   sun.open("taowa", func(): return 镜头左上角的世界坐标, {"影": z, "后尘": z, "光柱": z, "前尘": z})
##   sun.home = 槐树下左上角的世界坐标
##   sun.block_on("xiajie") / sun.block_off("xiajie")          这一块开了、关了
##   sun.wear(精灵, "人")                                       章鱼 / 人 / 路人 / 物，见 data/sun.json「种类」
##   sun.set_part("evening")                                    换段，慢慢变过去
##   sun.wall(前墙, "块/mian") / sun.room(屋里的图, "块/mian")          傍晚窗子会亮 / 屋里照屋里的光
##   sun.wear(精灵, "人", {"room": "块/mian"})                      一直在屋里的人；进进出出的用 sun.enter(精灵, "块/mian", 几成)
##   sun.more_shadows(func(): return [[脚底, 半宽, 离地], …])      会滚的东西，脚下一小条影子
## 人身上的光全在着色器里，加多少人这里都不多花时间；影子每人每帧往画布里放一个四边形。

const DAY := preload("res://planets/scripts/day.gd")
const WIND := preload("res://planets/scripts/wind.gd")
const PICS := "res://planets/art/sun/"
const BARE := "res://planets/art/newlook/shafts/"      # 没有光柱的「室内」，块_栋.png，云/tools/sand_town/街影/屋里的光柱.py 出的
const BODY := preload("res://planets/scripts/sun_body.gdshader")
const PROP := preload("res://planets/scripts/sun_prop.gdshader")
const LONG := preload("res://planets/scripts/sun_shadow.gdshader")
const DIP := preload("res://planets/scripts/sun_dip.gdshader")
const PUDDLE := preload("res://planets/scripts/sun_puddle.gdshader")
const BEAM := preload("res://planets/scripts/sun_beam.gdshader")
const DUST := preload("res://planets/scripts/sun_dust.gdshader")
const SKY := preload("res://planets/scripts/sky.gd")
const WINDOW := preload("res://planets/scripts/sun_window.gdshader")
const ROOM := preload("res://planets/scripts/sun_room.gdshader")
const SCREEN := Vector2(480, 270)
const EVERY := 0.1
const EDGE := 60.0                   # 走近没填光的块，多少像素里慢慢退掉。和 sun.gdshaderinc 的 cover() 一样

class Body:                          # 一个投影子的人
	var spr: Sprite2D
	var ground: Callable             # (世界 x) -> 那里地面的世界 y。没给就当脚一直踩在地上
	var slope: Callable              # (脚底的世界坐标) -> 这儿的坡，往右 1 往下多少。挪出 6 像素才问一次
	var tilt := 0.0
	var asked := INF
	var cell: Vector4                # 一格宽、高，脚在格子里的 x、y
	var wide: float
	var pile: RID                    # 长影子画在哪张画布上
	var crowd: bool
	var room := 0.0                  # 在屋里几成。屋里只有脚下一小条影子
	var stay := false                # 一直在屋里，影子画在前墙后面
	var mid := 0.0                   # 脚下那条短影子的正中离脚心往前几格（坐着的、四条腿的不在正中）
	var lay := -1.0                  # 脚前这片地还铺得下几成长影子：棚子底下已经是画死的影子，铺不上，脚下得换成短的
	var lay_to := 1.0
	var laid := INF                  # 上回在哪儿量的，挪出 3 像素再量
	var twin: Sprite2D               # 和谁是同一个人（变到一半两张叠着）：那张还在，脚下的短影就归那张

var spec: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://planets/data/sun.json"))
var map := ""
var book := {}                       # data/sun/<地图>.json
var home := Vector2.ZERO: set = _set_home
var eye := Callable()                # () -> 镜头左上角的世界坐标
var now := {}                        # 这会儿的颜色和数，名字和 sun.json「时段」里的一样
var _press := 0.0                    # 飞碟有多近，air.gd 的 press_to 推过来：长影子拉长、变实
var _haze := 1.0                     # 长影子剩几成：漫天沙的时候淡掉，换成脚下一小条
var at := Vector2.ZERO               # 太阳这会儿在角色那一层的哪儿（槐树下坐标）
var bodies: Array[Body] = []
var stats := {"us": 0, "drawn": 0}
var rec: Variant = null              # 出合成图用：不是 null 的时候，把这一帧画的影子也记一份在里头
var _mats := {}                      # 种类|格子 -> 材质
var _piles := {}                     # 格子 -> 画长影子的节点
var player_look: Node2D               # 走到棚檐、龙窑后时，本体和伪装投下的影子也得留在后面
var _rear := {}                      # 复用原画布的材质，单独放主角的投影，街上其余人的影子不换层
var _flat: Node2D                    # 画扁影子的节点
var _flat_in: Node2D                 # 同上，屋里的人的，在前墙后面
var bare: Array[Rect2] = []          # 还没填光的块，槐树下坐标。那里面人和东西照平常的画法，没有影子
var _bare_near: Array = []           # 其中镜头附近的
var _plain := {}                     # 平常的画法乘什么颜色，见 plain()
var _more: Array[Callable] = []      # 还有谁要投小影子
var _more_wet: Array[Callable] = []  # 还有谁要照在水里（井底的梯子）
var _sheets: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(PICS + "sheets.json"))
var _rooms := {}                     # 屋名 -> 屋里的画用的材质
var _shafts: Array = []              # 光柱会跟着天走的那几间，taowa.json「屋」里写了「束」（光柱）、「斑」（地上的光斑）的
var _walls := {}                     # 前墙精灵 -> 它前面那片窗光
var _my_room := 0.0                  # 主角在屋里几成：屋里没有沙尘
var _on := {}                        # 开着的块（钥匙）-> {tex, im, box, beams}
const DEEP := 48.0                   # 倒影最多往水里画多深
var _shared: Array[ShaderMaterial] = []      # 别人的材质，也吃油灯、井口光、火盆
var _flick := PackedFloat32Array()   # 每盏油灯这一拍多亮
var _switches := {}                  # 开关 -> 开了几成
var _dust: Array[ColorRect] = []
var _blown := 0.0                    # 贴地的沙被风吹了多少秒的路：一阵风来就走得快
var _backs: Array = []               # [背景的图, 乘哪个颜色]
var _from := "noon"
var _to := "noon"
var _turn := 1.0
var pace := 0.0                      # 这一趟变多久，0 = 照 spec 的「过渡」。air.gd 推过来
var _clock := 0.0
var _left := 0.0
var _much := 0.0                     # 沙尘这会儿有几成
var _line := PackedVector2Array()    # 沙尘贴着哪条地，槐树下坐标，十个点
var _z := {"影": 0, "倒影": 0, "屋影": 0, "窗": 0, "后尘": 0, "光柱": 1, "前尘": 2}
var _spots: Array = []               # 镜头附近的几「处」

func _init() -> void:
	process_priority = 90            # 等人和镜头都走完这一帧
	_parts()

func open(map_name: String, eye_: Callable, z := {}) -> void:
	map = map_name
	eye = eye_
	book = JSON.parse_string(FileAccess.get_file_as_string("res://planets/data/sun/%s.json" % map))
	_shaft_parts()
	_z.merge(z, true)
	if not z.has("倒影"): _z["倒影"] = _z["影"]
	_flat = _canvas(PUDDLE, "影")
	_flat_in = _canvas(PUDDLE, "屋影")
	for k in ["后", "前"]:
		var q: Dictionary = spec["沙尘"][k]
		var r := ColorRect.new()
		r.size = SCREEN
		r.mouse_filter = Control.MOUSE_FILTER_IGNORE
		r.z_index = _z[k + "尘"]
		r.z_as_relative = false
		r.material = _new(DUST)
		r.hide()
		_push_to(r.material, {"dust": load(PICS + "dust.png"), "thick": float(q["浓"]), "wide": float(q["宽"]), "grains": float(q.get("粒从", 999))})
		add_child(r)
		_dust.append(r)
	_push()

func _canvas(shader: Shader, layer: String) -> Node2D:
	var n := Node2D.new()
	n.material = _new(shader)
	n.z_index = _z[layer]
	n.z_as_relative = false
	add_child(n)
	return n

static func _new(shader: Shader) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = shader
	return m

static func _push_to(m: ShaderMaterial, all: Dictionary) -> void:
	for k in all: m.set_shader_parameter(k, all[k])

static func _v(a: Variant) -> Variant:           # 数据里的一串数 -> 向量
	return Vector2(a[0], a[1]) if a.size() == 2 else Vector3(a[0], a[1], a[2]) if a.size() == 3 else Vector4(a[0], a[1], a[2], a[3])

static func _solid(a: Variant) -> Vector4:
	var c := _rgb(a)
	return Vector4(c.x, c.y, c.z, 1.0)

static func _rgb(a: Variant) -> Vector3:         # "#aabbcc" 或 [0～255 × 3] -> 0～1
	if a is String:
		var c := Color(a)
		return Vector3(c.r, c.g, c.b)
	return Vector3(a[0], a[1], a[2]) / 255.0

# ---------------------------------------------------------------- 给谁挂
## s 是 centered 关着的 Sprite2D（「物」随便什么都行）。o 里能写：
##   cell    [一格宽, 高, 脚在格子里的 x, y]。不写就用 sun.json 里这一种的；人的图换了大小就从他自己的 json 传进来
##   ground  (世界 x) -> 那里地面的世界 y。会跳的才要给
##   slope   (脚底的世界坐标) -> 坡，往右 1 往下多少。走坡的、不会跳的给这个
##   shadow  false = 不投影子
##   feet    [左, 右]：脚从哪到哪，离脚心几格，朝右时算。短影子照它铺多宽。不写就用这一种的「宽」
##   painted 每人两张图的：精灵自己的图是「_素」，这里给画好逆光的那张，走进没填光的块里换成它
##   haze    走进没填光的块里往哪个颜色混几成（路人）
##   born    「物」用：原来摆的地方有几成暗，0～1。不写就看它现在在哪
##   room    一直在哪栋屋里
func wear(s: CanvasItem, kind := "人", o := {}) -> void:
	var k: Dictionary = spec["种类"][kind]
	if not k["边"]:
		s.material = prop(float(o.get("born", shade_at(s.global_position - home))), kind)
		return
	if o.has("room"):
		s.material = _body_mat(kind, _cell(kind, o), str(o.room), o)
		if o.get("shadow", k["影子"]):
			_cast(s, kind, _cell(kind, o), o)
			for b in bodies: if b.spr == s: b.stay = true
		return
	var cell := _cell(kind, o)
	s.material = _body_mat(kind, cell, "", o)
	s.material.set_shader_parameter("indoor", 0.0)
	if o.get("shadow", k["影子"]): _cast(s, kind, cell, o)

## 路人那种：一个父节点带着一池子精灵，大家共用父节点的材质，不够用了还会再添
func wear_pool(parent: Node2D, kind := "路人", o := {}) -> void:
	var cell := _cell(kind, o)
	parent.material = _body_mat(kind, cell, "", o)
	var one := func(n: Node) -> void: if n is Sprite2D: _cast(n, kind, cell, o)
	for n in parent.get_children(): one.call(n)
	parent.child_entered_tree.connect(one)

## 只投影子、不换材质：她变成的东西。每帧叫也行，格子没变就什么都不做。twin = 她自己那张
func cast(s: Sprite2D, kind: String, o: Dictionary, twin: Sprite2D = null) -> void:
	var cell := _cell(kind, o)
	for i in bodies.size():
		if bodies[i].spr != s: continue
		if bodies[i].cell == cell: return
		bodies.remove_at(i)
		break
	_cast(s, kind, cell, o)
	bodies[-1].twin = twin

## 脚下那条短影子换宽窄
func widen(s: Sprite2D, half: float) -> void:
	for b in bodies: if b.spr == s: b.wide = half

## 别人的材质也要吃地底下的油灯、井口光和火盆
func share(m: ShaderMaterial) -> void:
	if not _shared.has(m): _shared.append(m)
	_push()

## 每盏油灯这一拍多亮（1 = 平常），跟着火苗走，air.gd 一拍推一次
func flicker(k: PackedFloat32Array) -> void:
	if k == _flick: return
	_flick = k
	var oil: PackedVector4Array = _oils()
	for m: ShaderMaterial in _mats.values() + _shared: m.set_shader_parameter("oil", oil)

func _oils() -> PackedVector4Array:
	var oil := PackedVector4Array()
	for q: Array in book.get("油灯", []):
		var i := oil.size()
		oil.append(Vector4(q[0], q[1], q[2], float(q[3]) * (_flick[i] if i < _flick.size() else 1.0)))
	return oil

func drop(s: CanvasItem) -> void:
	s.material = null
	for i in range(bodies.size() - 1, -1, -1): if bodies[i].spr == s: bodies.remove_at(i)

func _cell(kind: String, o: Dictionary) -> Vector4:
	if o.has("cell"): return _v(o.cell)
	var k: Dictionary = spec["种类"][kind]
	return Vector4(k["格"][0], k["格"][1], k["中"][0], k["脚"])

func _cast(s: Sprite2D, kind: String, cell: Vector4, o: Dictionary) -> void:
	if not _piles.has(cell):
		_piles[cell] = _canvas(LONG, "影")
		_piles[cell].material.set_shader_parameter("cell", cell)
		_piles[cell].material.set_shader_parameter("blur", 1.3 if float(spec["种类"][kind]["宽"]) > 20.0 else 0.5)
		_push()
	for old in bodies: if old.spr == s: return
	var b := Body.new()
	b.spr = s
	b.cell = cell
	b.ground = o.get("ground", Callable())
	b.slope = o.get("slope", Callable())
	b.wide = float(spec["种类"][kind]["宽"])
	b.pile = _piles[cell].get_canvas_item()
	b.crowd = kind == "路人"
	if o.has("feet"):
		b.wide = clampf((float(o.feet[1]) - float(o.feet[0])) * 0.5, 8.0, 32.0)
		b.mid = (float(o.feet[1]) + float(o.feet[0])) * 0.5
	bodies.append(b)

func _body_mat(kind: String, cell: Vector4, room_name := "", o := {}) -> ShaderMaterial:
	var key := "%s|%s|%s|%s" % [kind, cell, room_name, o.painted.resource_path if o.has("painted") else ""]
	if not _mats.has(key):
		var k: Dictionary = spec["种类"][kind]
		var m := _new(load(k["画法"]) if k.has("画法") else BODY)      # 主角有自己的一份
		_mats[key] = m
		_tones(m, k, {"晒": "sunny", "影": "dull", "柱": "beam"})
		_push_to(m, {"cell": cell, "mid_y": cell.w - (float(k["脚"]) - float(k["中"][1])), "head": float(k["头"])})
		if o.has("painted"): _push_to(m, {"painted": o.painted, "has_painted": true})
		if o.has("haze"): m.set_shader_parameter("plain_haze", o.haze)
		var in_: Dictionary = spec["屋"]["屋里的人"].get(kind, spec["屋"]["屋里的人"]["人"])
		_push_to(m, {"follow": float(in_["跟墙"]), "lamp_new": _v(in_["晚灯"]), "half_lit": float(in_["半边"]), "shaft_tone": float(in_["柱亮"]), "shaft_mul": _v(in_["柱色"])})
		if room_name != "":
			_push_to(m, _room_book(room_name).merged({"indoor": 1.0}))
			m.set_meta("house", room_name)
			_shaft_on(m, room_name)
		if k.has("混"): m.set_shader_parameter("haze", Vector4(k["混"][0] / 255.0, k["混"][1] / 255.0, k["混"][2] / 255.0, k["混"][3]))
		_push()
	return _mats[key]

## 能碰的小东西用的材质。自己 _draw 一大堆的（touch.gd）挂在画布上就行。born 按五档算，材质最多六份
func prop(born: float, kind := "物") -> ShaderMaterial:
	born = snappedf(clampf(born, 0.0, 1.0), 0.2)
	var key := "%s|%.1f" % [kind, born]
	if not _mats.has(key):
		_mats[key] = _new(PROP)
		_tones(_mats[key], spec["种类"][kind], {"影": "dull", "柱": "beam"})
		_mats[key].set_shader_parameter("born", born)
		_push()
	return _mats[key]

func _tones(m: ShaderMaterial, k: Dictionary, names: Dictionary) -> void:
	for n in names:
		m.set_shader_parameter(names[n], Vector4(k[n][0], k[n][1], k[n][2], k[n][3]))
		m.set_shader_parameter(names[n] + "_tint", Vector2(k[n][4], k[n][5]))

## 背景的一层图跟着时段乘颜色（只动 modulate 的 rgb）。speed = 横着走多快，小于 .3 算远的。天的几层不走这里，它们自己有傍晚那张图
func back(s: Sprite2D, speed: float) -> void:
	_backs.append([s, "远" if speed < 0.3 else "景"])
	_push()

# ---------------------------------------------------------------- 哪块开着
func has_block(id: String) -> bool:
	return book["块"].has(id)

## 开块之前要先在后台读的图
func sheets_for(id: String) -> Array:
	var out := []
	for h in book.get("屋", {}): if h.begins_with(id + "/"): out.append(house_sheet(h))      # 集市的街还没填光，屋子先填了
	if not has_block(id): return out
	var one := PICS + "%s_%s" % [map, id]
	out.push_front(one + ".png")
	if _sheets.has("%s_%s" % [map, id]): out.append(one + "_光.png")
	if _sheets.has("%s_%s_水" % [map, id]): out.append(one + "_水.png")
	for k in book["块"][id].get("开关", {}): if _sheets.has("%s_%s_%s" % [map, id, k]): out.append(one + "_光_%s.png" % k)
	return out

## move：绕圈地图的副本比真的那块挪了多远。同一块开两份就给不同的 key
func block_on(id: String, move := Vector2.ZERO, key: Variant = null) -> void:
	if not has_block(id): return
	key = id if key == null else key
	if _on.has(key): return
	var f: Array = book["块"][id]["框"]
	var t: Texture2D = load(PICS + "%s_%s.png" % [map, id])
	var im := t.get_image()
	if im.is_compressed(): im.decompress()
	var b := {"tex": t, "im": im, "box": Rect2(f[0] + move.x, f[1] + move.y, f[2], f[3]), "beams": []}
	var name_ := "%s_%s" % [map, id]
	if _sheets.has(name_): b.beams.append(_beam(id, name_, name_ + "_光", move))
	for k in book["块"][id].get("开关", {}):
		if not _sheets.has(name_ + "_" + k): continue               # 数据写了、图还没烘：那道光还在整张的光里，一直亮着
		b.beams.append(_beam(id, name_ + "_" + k, name_ + "_光_" + k, move))
		b.beams[-1].set_meta("switch", k)
		b.beams[-1].material.set_shader_parameter("power", float(_switches.get(k, 0.0)))
	if _sheets.has(name_ + "_水"):
		var w: Array = _sheets[name_ + "_水"]
		b.water = {"tex": load(PICS + name_ + "_水.png"), "box": Rect2(w[0] + move.x, w[1] + move.y, w[2], w[3]), "move": move, "dips": {}}
	for k in book["块"][id].get("盖", {}):                         # 井口盖得住的：盖着的时候那一框里没有光，人在里头是地底下的明暗
		var c := im.duplicate() as Image
		for q in book["块"][id]["盖"][k]: c.fill_rect(Rect2i(int(q[0] - f[0]), int(q[1] - f[1]), int(q[2]), int(q[3])), Color8(int(q[4]), int(q[5]), int(q[6])))
		b.lid = {"switch": k, "open": [t, im], "shut": [ImageTexture.create_from_image(c), c]}
		_lid(b)
	_on[key] = b
	_near()

## 没人管的开关算开着：旧画面里没有盖子
func _lid(b: Dictionary) -> void:
	var now_: Array = b.lid.open if float(_switches.get(b.lid.switch, 1.0)) > 0.0 else b.lid.shut
	b.tex = now_[0]
	b.im = now_[1]

func _beam(id: String, sheet: String, file: String, move: Vector2) -> ColorRect:
	var r: Array = _sheets[sheet]
	var n := ColorRect.new()
	n.mouse_filter = Control.MOUSE_FILTER_IGNORE
	n.set_meta("at", Vector2(r[0], r[1]) + move)
	n.position = home + n.get_meta("at")
	n.size = Vector2(r[2], r[3])
	n.z_index = _z["光柱"]
	n.z_as_relative = false
	n.material = _new(BEAM)
	_push_to(n.material, {"light": load(PICS + file + ".png"), "motes": load(PICS + "motes.png"), "home": home, "box": Vector4(r[0] + move.x, r[1] + move.y, r[2], r[3]),
		"grain": _rgb(spec["光柱"]["粒"]), "daylight": _v(now["柱光"]), "slant": float(book["块"][id].get("灰斜", 0.52)), "power": 1.0})
	var s: Array = book["块"][id].get("晃", [])          # 慢慢晃的那一框：左上、宽高
	if s: n.material.set_shader_parameter("drift", Vector4(s[0] + move.x, s[1] + move.y, s[2], s[3]))
	add_child(n)
	return n

## 开了才亮的光（水闸）：k = 开了几成，0～1。闸往上提的时候每帧叫就慢慢亮；块没开着也记得住
func switch(which: String, k: float) -> void:
	_switches[which] = k
	for b in _on.values():
		for n in b.beams: if n.get_meta("switch", "") == which: n.material.set_shader_parameter("power", k)
		if b.has("lid") and b.lid.switch == which:
			var was: Texture2D = b.tex
			_lid(b)
			if b.tex != was: _near()

func block_off(key: Variant) -> void:
	if not _on.has(key): return
	for n in _on[key].beams: n.queue_free()
	if _on[key].has("water"): for n in _on[key].water.dips.values(): n.queue_free()
	_on.erase(key)
	_near()

static func _box(r: Rect2) -> Vector4:
	return Vector4(r.position.x, r.position.y, r.size.x, r.size.y)

func _set_home(h: Vector2) -> void:
	if h == home: return
	home = h
	for m in _lit() + _rooms.values(): m.set_shader_parameter("home", home)
	for w in _wet(): for d in w.dips.values(): d.material.set_shader_parameter("home", home)
	for b in _on.values(): for n in b.beams:
		n.position = home + n.get_meta("at")
		n.material.set_shader_parameter("home", home)

## 要知道遮罩和太阳在哪的材质：身子、小东西、长影子
func _lit() -> Array:
	var out: Array = _mats.values()
	for p in _piles.values(): out.append(p.material)
	return out

## p 那里归哪一块管、那块开了没有：还没开就先别问那里暗不暗
func ready_at(p: Vector2) -> bool:
	for b in _on.values(): if b.box.has_point(p): return true
	for id in book["块"]:
		var f: Array = book["块"][id]["框"]
		if Rect2(f[0], f[1], f[2], f[3]).has_point(p): return false
	return true

## 离镜头最近的三块推给材质；镜头附近是哪几处
func _near() -> void:
	var view := Rect2(_cam(), SCREEN)
	var mid := view.get_center()
	var all := _on.values()
	all.sort_custom(func(p, q): return _gap(p.box, mid) < _gap(q.box, mid))
	var mats := _lit()
	_bare_near = bare.filter(func(r): return r.grow(EDGE).intersects(view.grow(120.0)))
	_bare_near.sort_custom(func(p, q): return _gap(p, mid) < _gap(q, mid))
	var rest := PackedVector4Array(_bare_near.slice(0, 4).map(_box))
	rest.resize(4)
	for m in mats: m.set_shader_parameter("bare", rest)
	for i in 3:
		var tail := ["", "2", "3"][i] as String
		for m in mats:
			m.set_shader_parameter("box" + tail, _box(all[i].box) if i < all.size() else Vector4())
			if i < all.size(): m.set_shader_parameter("mask" + tail, all[i].tex)
	_spots.clear()
	for q in book.get("处", []):
		var r := Rect2(q["框"][0], q["框"][1], q["框"][2], q["框"][3])
		if r.grow(80.0).intersects(view):
			var f: Variant = q.get("脚", 0)
			var line := PackedVector2Array(f.map(_v) if f is Array else [Vector2(r.position.x, f), Vector2(r.end.x, f)])
			_spots.append({"q": q, "r": r, "long": q["影"] == "长", "line": line})

## 平常的画法乘什么颜色：{plain_lit 地上, plain_below 地底下, plain_room 屋里, plain_ground 地底下从哪一行开始, plain_grounds 几个折点}。变了才推
func plain(q: Dictionary) -> void:
	if q == _plain: return
	_plain = q
	for m in _mats.values(): _push_to(m, _plain)

## p 归太阳光管几成：填好的块里 1，没填的 0，挨着的 60 像素里慢慢换
func cover_at(p: Vector2) -> float:
	var d := EDGE
	for r in bare: d = minf(d, _gap(r, p))
	return smoothstep(0.0, EDGE, d)

## 画在 p 的光柱是不是归这里画
func filled(p: Vector2) -> bool:
	return book.get("块", {}).values().any(func(q): return Rect2(q["框"][0], q["框"][1], q["框"][2], q["框"][3]).has_point(p))

# ---------------------------------------------------------------- 屋子
func has_house(id: String) -> bool:
	return book.get("屋", {}).has(id)

func _house_key(id: String) -> String:
	return "%s_屋_%s" % [map, id.replace("/", "_")]

func house_sheet(id: String) -> String:
	return PICS + _house_key(id) + ".png"

func _room_book(id: String, move := Vector2.ZERO) -> Dictionary:
	var r: Array = _sheets[_house_key(id)]
	var lamps := PackedVector4Array()              # 每盏晚灯在哪、照多远、天黑到几成点上。「点」是 云/tools/sand_town/街影/灯跟火.py 写的，没写就跟以前一样一直跟着天黑走
	var h: Dictionary = book["屋"][id]
	if h.has("点"): for i in h["点"].size(): lamps.append(Vector4(h["晚灯"][i][0], h["晚灯"][i][1], h["晚灯"][i][2], h["点"][i]))
	return {"room": load(house_sheet(id)), "room_box": Vector4(r[0] + move.x, r[1] + move.y, r[2], r[3]), "lamp_at": lamps, "lamps": lamps.size(), "lamp_stop": float(book.get("午后", 1.0)), "owed": _owed(id)}

## 晚灯还没点的时候，窗外的日光补几成。天越黑补得越多，和原来那层灯光一样。每盏灯各欠各的，点上以后跟着灯光涨起来一块收，中间不会亮一下；下午以前就点的那几盏，到下午正好收完
func _owed(id: String) -> float:
	var h: Dictionary = book["屋"][id]
	if not h.has("补"): return 0.0
	var k := float(now.get("夜", 0.0))
	var stop := float(book["午后"])                # 下午停在天黑几成
	var o := 0.0
	for i in h["点"].size():
		var at := float(h["点"][i])
		o += float(h["补"][i]) * (1.0 - smoothstep(at, minf(at + 0.04, stop) if at < stop else at + 0.04, k))
	return o * k / stop

## 这间的光柱是不是着色器画的。底图没装就全照旧，不会出两道光
func _walks(id: String) -> bool:
	return _shafts.has(id) and ResourceLoader.exists(BARE + id.replace("/", "_") + ".png")

## 人身上也要照到这间的光柱。这间没有就清掉
func _shaft_on(m: ShaderMaterial, id: String) -> void:
	m.remove_meta("beam")
	m.set_shader_parameter("beams", 0)
	if not _walks(id): return
	m.set_meta("beam", _shafts.find(id))
	m.set_meta("beam_what", "人")

## 屋里的画、屋里摆的东西。move：绕圈的副本挪了多远
## what：「室内」= 整间屋那张，「光」= 小东西照着光的那张，「凳」= 居民坐的小凳，空 = 别的。有「束」的那几间，光柱由着色器照天的早晚画
func room(s: CanvasItem, id: String, move := Vector2.ZERO, what := "") -> void:
	var walks := _walks(id)
	var key := "%s|%s|%s" % [id, move, what if walks or what in ["凳", "室内"] else ""]
	if not _rooms.has(key):
		_rooms[key] = _new(ROOM)
		_push_to(_rooms[key], _room_book(id, move))
		_rooms[key].set_meta("house", id)
		_rooms[key].set_shader_parameter("home", home)
		_rooms[key].set_shader_parameter("stool", what == "凳")
		if what == "室内" and book["屋"][id].has("外"):
			var holes := PackedVector4Array()
			for q: Array in book["屋"][id]["外"]: holes.append(_v(q))
			_push_to(_rooms[key], {"outs": holes.size(), "out_box": holes})
		if walks:
			_rooms[key].set_meta("beam", _shafts.find(id))
			_rooms[key].set_meta("beam_what", what)
			if what == "室内": _push_to(_rooms[key], {"no_beam": load(BARE + id.replace("/", "_") + ".png"), "shell": true})
		_push()
	s.material = _rooms[key]

## 前墙挂上来的时候叫一次。窗光自己跟着它淡、跟着它没
func wall(s: Sprite2D, id: String) -> void:
	if _walls.has(s): return
	var r: Array = _sheets[_house_key(id)]
	var at0: Array = book["屋"][id]["在"]
	var pad := Vector2(at0[0] - r[0], at0[1] - r[1])
	var n := ColorRect.new()
	n.mouse_filter = Control.MOUSE_FILTER_IGNORE
	n.position = s.global_position - pad
	n.size = Vector2(r[2], r[3])
	n.z_index = _z["窗"]
	n.z_as_relative = false
	n.material = _new(WINDOW)
	_push_to(n.material, {"house": load(house_sheet(id)), "wall": s.texture, "pad": pad, "glass": _rgb(spec["屋"]["玻璃"]), "glow": _rgb(spec["屋"]["窗外"])})
	var panes := PackedVector4Array()              # 每扇窗几时亮，也是 灯跟火.py 写的
	for q: Array in book["屋"][id].get("亮窗", []): panes.append(_v(q))
	_push_to(n.material, {"pane": panes, "panes": panes.size()})
	add_child(n)
	_walls[s] = n
	s.tree_exiting.connect(func():
		_walls.erase(s)
		n.queue_free(), CONNECT_ONE_SHOT)
	_push()

## 主角进屋出屋：s 是她的精灵，k = 进去几成（前墙淡了几成就给几成）。她要先 wear 过
func enter(s: CanvasItem, id: String, k: float, move := Vector2.ZERO) -> void:
	if not s.material is ShaderMaterial: return
	k = k if has_house(id) else 0.0
	if k > 0.0 and s.get_meta("room", "") != id + str(move):
		s.set_meta("room", id + str(move))
		_push_to(s.material, _room_book(id, move))
		s.material.set_meta("house", id)
		_shaft_on(s.material, id)
		if s.material.has_meta("beam"): _beams(s.material)
	if k == s.get_meta("indoor", 0.0): return
	s.set_meta("indoor", k)
	s.material.set_shader_parameter("indoor", k)
	_my_room = k
	for b in bodies: if b.spr == s: b.room = k

## 近处有火：f = 火心（世界）、照多远、多亮；全 0 是没有。飞船边的火盆，fire_cast.gd 一拍叫一次
func by_fire(f: Vector4) -> void:
	for m: ShaderMaterial in _mats.values() + _shared: m.set_shader_parameter("fire", Vector4(f.x - home.x, f.y - home.y, f.z, f.w))

## fn 每帧叫一次，返回 [[脚底的世界坐标, 半宽, 离地多高, 坡（可以不写）], …]。给会滚会飞的小东西
func more_shadows(fn: Callable) -> void:
	_more.append(fn)

## fn 每帧叫一次，返回 [[图, 这一格在图里的左上, (格宽, 格高, 脚在第几列, 格高), 脚底的世界坐标, 往上一像素歪多少], …]。给井底靠着的梯子：照它这会儿的样子倒过来画在水里
func more_dips(fn: Callable) -> void:
	_more_wet.append(fn)

static func _gap(r: Rect2, p: Vector2) -> float:
	return p.distance_to(p.clamp(r.position, r.end))

func _cam() -> Vector2:
	return (eye.call() as Vector2) - home if eye.is_valid() else Vector2.ZERO

# ---------------------------------------------------------------- 时间
## 四段各是什么样：早上、下午的数在 data/day.json。日低、天 是 sun.json 里没有的两样，晌午 0 和不乘，傍晚 1 和不乘
func _parts() -> void:
	var t: Dictionary = spec["时段"]
	t.noon.merge({"日低": 0.0, "日低集": 0.0, "天": [1, 1, 1]})
	t.evening.merge({"日低": 1.0, "日低集": 1.0, "天": [1, 1, 1]})
	for p in ["morning", "afternoon"]: t[p] = DAY.light(t, p)

## 屋里的光柱每段从哪儿到哪儿：写在各地图自己那本里，读完那本才放得进去
func _shaft_parts() -> void:
	var t: Dictionary = spec["时段"]
	var homes: Dictionary = book.get("屋", {})
	_shafts = homes.keys().filter(func(id): return homes[id].has("束") or homes[id].has("斑"))
	for p in ["noon", "evening", "morning"]:
		t[p]["束"] = _shafts.map(func(id): return homes[id].get("束", {}).get(p, []))
		t[p]["斑"] = _shafts.map(func(id): return homes[id].get("斑", {}).get(p, [0, 1, 0]))
	for key in ["束", "斑"]: t.afternoon[key] = DAY.mix(t.noon[key], t.evening[key], DAY.deg("afternoon"))
	if t.has("_半路"): t["_半路"].merge({"束": t[_to]["束"], "斑": t[_to]["斑"]}, true)

## 屋里那几道光柱这会儿从哪儿到哪儿。小东西照着光的那张是晌午画的：光柱离开晌午那儿它就退，换成光柱扫到谁谁亮
func _beams(m: ShaderMaterial) -> void:
	var i := int(m.get_meta("beam"))
	var what := str(m.get_meta("beam_what"))
	if what == "室内": m.set_shader_parameter("slip", _v(now["斑"][i]))
	if now["束"][i].is_empty(): return          # 只有地上的光斑
	var noon: Array = spec["时段"].noon["束"][i][0]
	var first: Array = now["束"][i][0]
	var near := clampf(1.0 - absf(float(first[2]) - float(noon[2])) / float(noon[5]), 0.0, 1.0)
	if what == "光":
		m.set_shader_parameter("shown", near)
		return
	var line := PackedVector4Array()
	var look := PackedVector4Array()
	for q: Array in now["束"][i]:
		var whole := what != ""          # 小东西那张画的时候已经带着晌午的光，只补光柱挪过来的份
		line.append(Vector4(q[0], q[1], q[2], q[3]))
		look.append(Vector4(q[4], q[5], float(q[6]) * (1.0 if whole else 1.0 - near), q[7] if what == "室内" else 0.0))
	_push_to(m, {"beams": line.size(), "beam_line": line, "beam_look": look, "daylight": _v(now["柱光"])})

## 换到 p 那一段，慢慢变过去。hard = true 马上变
func set_part(p: String, hard := false) -> void:
	if hard:
		_from = p
		_to = p
		_turn = 1.0
	elif p != _to:
		if _turn < 1.0:
			spec["时段"]["_半路"] = now.duplicate()          # 换到一半又换：从这会儿的样子接着变
			spec["时段"]["_半路"]["影压"] = float(now["影压"]) / (1.0 - 0.45 * _press)
		_from = "_半路" if _turn < 1.0 else _to
		_to = p
		_turn = 0.0
	_push()

func part_now() -> String:
	return _to

func press_to(k: float) -> void:
	_press = k
	_push()

func turning() -> bool:
	return _turn < 1.0

## 地底下照人的：墙上的油灯、没填光的窖里那几道井口光。数在各地图自己那本里
func _below() -> Dictionary:
	var oil := _oils()
	var well := PackedVector4Array()
	var look := PackedVector3Array()
	for q: Array in book.get("井光", []):
		well.append(Vector4(q[0], q[1], q[2], q[3]))
		look.append(Vector3(q[4], q[5], q[6]))
	return {"oil": oil, "oils": oil.size(), "well": well, "well_look": look, "well_n": well.size()}

## 颜色和形状推给所有材质。只在换段、添新材质的时候做
func _push() -> void:
	var k := smoothstep(0.0, 1.0, _turn)
	for key in spec["时段"][_to]: now[key] = DAY.mix(spec["时段"][_from][key], spec["时段"][_to][key], k)
	now["影压"] = float(now["影压"]) * (1.0 - 0.45 * _press)
	var body := {"edge_top": _rgb(now["亮边"]), "edge": _rgb(now["侧边"]), "edge_under": _rgb(now["边下"]), "edge_dull": _rgb(now["影边"]), "mul_lit": _v(now["亮"]), "mul_dull": _v(now["暗"]), "home": home}
	body.merge(_plain)
	body.merge(_below())
	body["daylight"] = _v(now["柱光"])
	for m in _mats.values(): _push_to(m, body)
	for m in _shared: _push_to(m, _below().merged({"daylight": body["daylight"]}))
	var thin := _rgb(spec["影色"][0])
	var ink := _rgb(spec["影色"][1])
	var grey: Array = book.get("石影色", spec["影色"])
	for p in _piles.values(): _push_to(p.material, {"stone_thin": _solid(grey[0]), "stone": _solid(grey[1]), "home": home, "lean": _v(now["影斜"]), "squash": float(now["影压"]), "ink_thin": Vector4(thin.x, thin.y, thin.z, 1), "ink": Vector4(ink.x, ink.y, ink.z, minf(float(spec["影透"]) * (1.0 + 0.35 * _press), 1.0))})
	for f in [_flat, _flat_in]: if f:
		f.material.set_shader_parameter("ink", Vector4(ink.x, ink.y, ink.z, float(spec["扁影透"])))
		f.material.set_shader_parameter("warm", thin)
	var dim: Dictionary = {"dusk": float(now["夜"]), "window_light": float(now["窗光"]), "mul_far": _v(now["屋远"]), "mul_sky": _v(now["亮"]), "mul_out": _v(now["窗外天"]), "mul_lamp": _v(now["屋灯"]), "mul_new": _v(spec["屋"]["新灯"]), "less_red": float(spec["屋"]["朱收"]), "lamp_fall": float(spec["屋"]["灯收"])}
	for m in _rooms.values():
		_push_to(m, dim)
		m.set_shader_parameter("owed", _owed(m.get_meta("house")))
		if m.has_meta("beam"): _beams(m)
	for m in _mats.values():
		_push_to(m, {"dusk": dim.dusk, "window_light": dim.window_light, "mul_far": dim.mul_far, "lamp_fall": dim.lamp_fall, "lamp_mul": _v(spec["屋"]["人灯"]), "lamp_edge": _rgb(spec["屋"]["人边"])})
		if m.has_meta("house"): m.set_shader_parameter("owed", _owed(m.get_meta("house")))
		if m.has_meta("beam"): _beams(m)
	for n in _walls.values(): n.material.set_shader_parameter("evening", float(now["夜"]))
	for b in _on.values(): for n in b.beams: n.material.set_shader_parameter("daylight", _v(now["柱光"]))
	for r in _dust: _push_to(r.material, {"tint": _rgb(now["尘"]), "tint_lit": _rgb(now["亮尘"])})
	_backs = _backs.filter(func(q): return is_instance_valid(q[0]))
	for q in _backs:
		var c: Array = now[q[1]]
		if q[0].has_meta("dusk"):              # 这一层傍晚有自己的颜色（backdrop.gd 的层写的 dusk）；早上走一半
			var d: Array = q[0].get_meta("dusk")
			var k_ := float(now["后几成"])      # 早上走一半，再乘「后色」，和 stream.gd 的 _wide_tone 一样
			var tint: Array = now["后色"]
			c = [lerpf(1.0, float(d[0]), k_) * float(tint[0]), lerpf(1.0, float(d[1]), k_) * float(tint[1]), lerpf(1.0, float(d[2]), k_) * float(tint[2])]
		q[0].modulate = Color(c[0], c[1], c[2], q[0].modulate.a)
	if book.size(): _near()

# ---------------------------------------------------------------- 每帧
func _process(dt: float) -> void:
	if book.is_empty(): return
	var t := Time.get_ticks_usec()
	_clock += dt
	_left += dt
	if _left >= EVERY:
		var n := floorf(_left / EVERY)       # 卡了一下就补上，不然比 air.gd 慢，天和人对不上
		_left -= n * EVERY
		if _turn < 1.0:
			_turn = minf(_turn + n * EVERY / (pace if pace > 0.0 else float(spec["过渡"])), 1.0)
			_push()
		else: _near()
	var cam := _cam()
	var q := _sky_at(cam)
	var s: Vector2 = SKY.light(q[0], q[1], low_at(q))          # 漫天沙的时候照沙里那团大光
	_haze = SKY.shadow(q[0].x, q[1])
	at = cam + s
	for m in _lit(): m.set_shader_parameter("sun", at)
	_shadows(cam)
	_dusty(cam, s, dt)
	for b in _on.values(): for n in b.beams: n.material.set_shader_parameter("clock", _clock)
	for w in _walls:
		var a: float = w.modulate.a if w.visible else 0.0
		_walls[w].visible = a > 0.0 and float(now["夜"]) > 0.0
		if _walls[w].visible: _push_to(_walls[w].material, {"wall_a": a, "clock": _clock, "hole": w.get_meta("hole", Vector4()), "part": w.get_meta("part", Vector2())})
	stats.us = Time.get_ticks_usec() - t

## 镜头照天的规矩算在哪：[左上角, 是不是暗渠那间]。背景画到头就不再挪了
func _sky_at(cam: Vector2) -> Array:
	var deep := false
	for q in book.get("另起", []):                     # 暗渠在世界里摆在高处，天照它自己的左上角算，不然太阳会沉下去
		if Rect2(q["框"][0], q["框"][1], q["框"][2], q["框"][3]).has_point(cam + SCREEN * 0.5):
			cam += _v(q["挪"])
			deep = true
	cam.y += SKY.rise(cam.x, deep)                     # 和 area.gd 的 _sync_backdrop 一样，不然集市里影子和画着的太阳对不上
	if book.has("天到"): cam = cam.clamp(Vector2(book["天到"][0], book["天到"][2]), Vector2(book["天到"][1], book["天到"][3]))
	return [cam, deep]

## 太阳在这儿往下掉几成。集市的房顶高，早上照别处那样掉就整个落到房子后头了，单有一个数（日低集）；在赶集路漫天沙那一段里换过去，看不见
func low_at(q: Array) -> float:
	return float(now["日低"]) if q[1] else lerpf(float(now["日低"]), float(now["日低集"]), smoothstep(4420.0, 4740.0, q[0].x))

## 画着的太阳在屏幕上哪儿
func sun_on_screen(cam: Vector2) -> Vector2:
	var q := _sky_at(cam)
	return SKY.sun(q[0], q[1], low_at(q))

func _rear_canvas(source: Node2D, z: int) -> RID:
	if not _rear.has(source):
		var layer := Node2D.new()
		layer.material = source.material
		layer.z_as_relative = false
		add_child(layer)
		_rear[source] = layer
	var canvas: Node2D = _rear[source]
	canvas.z_index = z
	return canvas.get_canvas_item()

func _shadows(cam: Vector2) -> void:
	for layer in _rear.values(): RenderingServer.canvas_item_clear(layer.get_canvas_item())
	# 同层按场景顺序画，地面 → 阳光投影 → 主角。跳起时沿用起跳前的画层。
	var behind := is_instance_valid(player_look) and player_look.z_index < 0
	var rear_z: int = player_look.get_parent().z_index + player_look.z_index if behind else 0
	for p in _piles.values(): RenderingServer.canvas_item_clear(p.get_canvas_item())
	var flat := _flat.get_canvas_item()
	RenderingServer.canvas_item_clear(flat)
	RenderingServer.canvas_item_clear(_flat_in.get_canvas_item())
	for w in _wet():
		for d in w.dips.values():
			RenderingServer.canvas_item_clear(d.get_canvas_item())
			d.material.set_shader_parameter("frame", floorf(_clock * 10.0))
	var squash := float(now["影压"])
	var lean := float(now["影斜"][0])
	var half := float(now["影斜"][1])
	var strong := float(now["影浓"])
	var view := Rect2(cam, SCREEN).grow(60.0)
	var n := 0
	for i in range(bodies.size() - 1, -1, -1):
		var b := bodies[i]
		if not is_instance_valid(b.spr):
			bodies.remove_at(i)
			continue
		var spr := b.spr
		if not spr.is_visible_in_tree(): continue
		var back := spr.flip_h
		var c := b.cell
		var p := (spr.global_position + Vector2(c.x - 1.0 - c.z if back else c.z, c.w)).round()       # 脚底，世界坐标
		if not view.has_point(p - home): continue
		var up := 0.0
		var tilt := 0.0
		if b.ground.is_valid():
			var g: float = b.ground.call(p.x)
			if g < INF:
				up = maxf(roundf(g) - p.y, 0.0)
				p.y += up
				var g0: float = b.ground.call(p.x - 10.0)
				var g1: float = b.ground.call(p.x + 10.0)
				if absf(g1 - g0) < 24.0: tilt = clampf((g1 - g0) / 20.0, -1.0, 1.0)          # 差太多的是台沿，不是坡
		elif b.slope.is_valid():
			if absf(p.x - b.asked) > 6.0:
				b.asked = p.x
				b.tilt = clampf(b.slope.call(p), -0.7, 0.7)
			tilt = b.tilt
		var l := p - home
		var here := 1.0 if _bare_near.is_empty() else cover_at(l)
		if here <= 0.0: continue
		var rear := behind and spr.get_parent() == player_look
		var long := 0.0 if b.stay else _long_at(l) * (1.0 - b.room) * _haze
		var fade := spr.modulate.a * spr.self_modulate.a
		var dark := shade_at(l - Vector2(0, 22))
		n += 1
		if not b.stay and b.room < 0.5: _dip(b, p, l, up, fade * here)
		if long > 0.0 and dark < 0.98:
			var far := (c.w - 3.0 + up) / squash
			var near := maxf(up / squash - 2.0, 0.0)
			var rel := l.x - at.x
			var x0 := -c.z - 5.0
			var x1 := c.x - c.z + 5.0
			var s0 := x0 + minf(lean * (rel + x0) / (absf(rel + x0) + half) * far, 0.0)
			var s1 := x1 + maxf(lean * (rel + x1) / (absf(rel + x1) + half) * far, 0.0)
			var r := spr.region_rect.position if spr.region_enabled else Vector2.ZERO
			var k := strong * _spot_at(l, "影浓", 1.0) * long * (1.0 - dark) * fade
			var w := Color(r.x, r.y, -k if back else k, minf(up, 255.0) + 256.0 * roundf(_spot_at(l, "石", 0.0) * 4.0))      # 高度里捎着石头几成，着色器拆开
			var pile := _rear_canvas(_piles[c], rear_z) if rear else b.pile
			_quad(pile, spr.texture, PackedVector2Array([p + Vector2(s0, near + s0 * tilt), p + Vector2(s1, near + s1 * tilt), p + Vector2(s1, far + s1 * tilt), p + Vector2(s0, far + s0 * tilt)]),
				PackedColorArray([w, w, w, w]), PackedVector2Array([Vector2(s0, near), Vector2(s1, near), Vector2(s1, far), Vector2(s0, far)]))
		# 主角在大太阳底下脚边也留一小块：长影子往外甩，跳起来就甩没了，窄梁上没地方落，看不出她要落在哪
		if absf(p.x - b.laid) > 3.0:
			b.laid = p.x
			b.lay_to = _room_to_lay(l) if long > 0.0 else 1.0
			if b.lay < 0.0: b.lay = b.lay_to
		b.lay = move_toward(b.lay, b.lay_to, get_process_delta_time() * 4.0)
		var thin := 1.0 - long * b.lay
		if not b.stay: thin = maxf(thin, lerpf(0.35, 0.8, maxf(minf(up / 20.0, 1.0), dark)))          # 别的人也留，不然站在亮地上像飘着
		if b.twin != null and is_instance_valid(b.twin) and b.twin.is_visible_in_tree(): thin = 0.0
		if thin > 0.0:
			if b.mid != 0.0:                 # 正中不在脚心：四条腿的、坐着的
				var off := roundf(-b.mid if back else b.mid)
				p += Vector2(off, roundf(off * tilt))
			var small := clampf(1.0 - up / 110.0, 0.5, 1.0)              # 跳得越高影子越小
			var rx := (b.wide + 3.0) * small
			var ry := (3.6 if b.wide > 20.0 else 2.8) * small
			var w := Color(rx, ry, thin * (1.0 - 0.35 * dark) * (1.0 - clampf(up / 130.0, 0.0, 0.5)) * fade * here, long * lerpf(0.6, 0.35, b.lay))      # 亮地上不掺暖褐就发灰
			var q := p + Vector2(0, 1)
			var pad := _rear_canvas(_flat, rear_z) if rear else _flat_in.get_canvas_item() if b.stay else flat
			if b.ground.is_valid():
				for r in _under(b.ground, p, rx):
					_quad(pad, null, PackedVector2Array([Vector2(p.x + r.x, r.z), Vector2(p.x + r.y, r.z), Vector2(p.x + r.y, r.z + 6), Vector2(p.x + r.x, r.z + 6)]),
						PackedColorArray([w, w, w, w]), PackedVector2Array([Vector2(r.x, -1), Vector2(r.y, -1), Vector2(r.y, 5), Vector2(r.x, 5)]))
			else: _quad(pad, null, PackedVector2Array([q + Vector2(-40, -2 - 40 * tilt), q + Vector2(40, -2 + 40 * tilt), q + Vector2(40, 5 + 40 * tilt), q + Vector2(-40, 5 - 40 * tilt)]),
				PackedColorArray([w, w, w, w]), PackedVector2Array([Vector2(-40, -2), Vector2(40, -2), Vector2(40, 5), Vector2(-40, 5)]))
	for i in range(_more.size() - 1, -1, -1):
		if not _more[i].is_valid():
			_more.remove_at(i)
			continue
		for q in _more[i].call():
			var p: Vector2 = q[0].round() + Vector2(0, 1)
			var here := 1.0 if _bare_near.is_empty() else cover_at(p - home)
			if here <= 0.0 or not view.has_point(p - home): continue
			var rx := (float(q[1]) + 1.0) * clampf(1.0 - float(q[2]) / 60.0, 0.4, 1.0)
			var w := Color(rx, clampf(rx * 0.2, 1.2, 3.0), (0.9 - clampf(float(q[2]) / 80.0, 0.0, 0.6)) * here, 0.5 * _long_at(p - home) * _haze)
			var s := 40.0 * (float(q[3]) if q.size() > 3 else 0.0)
			_quad(flat, null, PackedVector2Array([p + Vector2(-40, -2 - s), p + Vector2(40, -2 + s), p + Vector2(40, 5 + s), p + Vector2(-40, 5 - s)]), PackedColorArray([w, w, w, w]), PackedVector2Array([Vector2(-40, -2), Vector2(40, -2), Vector2(40, 5), Vector2(-40, 5)]))
			n += 1
	stats.drawn = n
	for i in range(_more_wet.size() - 1, -1, -1):
		if not _more_wet[i].is_valid():
			_more_wet.remove_at(i)
			continue
		for q in _more_wet[i].call():
			var p: Vector2 = q[3]
			_dip_at(q[0], q[2], p, p - home, q[2].x, Color(q[1].x, q[1].y, 1.0, 0.0), q[4], true)

## 脚底 l 前面这片地铺得下几成长影子：左右五列、往下三行里，是平地又没有画死的影子的占几成
func _room_to_lay(l: Vector2) -> float:
	for b in _on.values():
		if not b.box.has_point(l): continue
		var h := int(b.box.size.y)
		if b.im.get_height() < h * 1.5: return 0.0
		var sum := 0.0
		for i in 15:
			var q := Vector2i(l - b.box.position) + Vector2i((i % 5 - 2) * 5, 3 + i / 5 * 4)
			if q.x < 0 or q.y < 0 or q.x >= int(b.box.size.x) or q.y >= h: continue
			var c: Color = b.im.get_pixel(q.x, q.y + h)
			sum += c.r * (1.0 - c.g)
		return clampf(sum / 15.0 * 1.6, 0.0, 1.0)
	return 1.0

## 脚下那条短影子照着地铺：从脚心往两边一列一列走，一样高的几列是一段 (从第几列, 到第几列, 地)。台阶上一级一段，板子到头就断
func _under(ground: Callable, p: Vector2, rx: float) -> Array[Vector3]:
	var out: Array[Vector3] = []
	for way: int in [1, -1]:
		var i := 0 if way > 0 else -1
		var from := i
		var at := p.y
		while absf(i) <= rx + 1.0:
			var g: float = ground.call(p.x + i)
			if g == INF or absf(g - at) > 12.0: break
			if roundf(g) != at:
				if from != i: out.append(Vector3(from, i, at) if way > 0 else Vector3(i + 1, from + 1, at))
				from = i
				at = roundf(g)
			i += way
		if from != i: out.append(Vector3(from, i, at) if way > 0 else Vector3(i + 1, from + 1, at))
	return out

func _wet() -> Array:
	return _on.values().filter(func(b): return b.has("water")).map(func(b): return b.water)

## 人在水里的倒影：压扁一半，一行一行左右抖，染成水的青绿。算法照 sand-land 的 渠铺.py dip()。只有站在水边那条路上的人才有，跳起来倒影就往下沉
func _dip(b: Body, p: Vector2, l: Vector2, up: float, fade: float) -> void:
	var r := b.spr.region_rect.position if b.spr.region_enabled else Vector2.ZERO
	_dip_at(b.spr.texture, b.cell, p, l, maxf(b.cell.z, b.cell.x - b.cell.z) + 12.0, Color(r.x, r.y, -fade if b.spr.flip_h else fade, up))

## lean = 往上一像素歪多少；under = 垫在人的倒影底下
func _dip_at(tex: Texture2D, cell: Vector4, p: Vector2, l: Vector2, half: float, col: Color, lean := 0.0, under := false) -> void:
	for w in _wet():
		if l.x + half < w.box.position.x or l.x - half > w.box.end.x: continue
		for line in book.get("水面", []):
			var q: Vector2 = l - w.move
			var top := _at_line(line, q.x)
			if top - q.y < 4.0 or top - q.y > 18.0: continue
			var a := _at_line(line, q.x - half) - top
			var c := _at_line(line, q.x + half) - top
			if absf(a) > 6.0: a = 0.0                       # 底下水面有台阶的地方就按平的画
			if absf(c) > 6.0: c = 0.0
			if not w.dips.has(cell):
				var n := _canvas(DIP, "倒影")
				if under: move_child(n, 0)
				w.dips[cell] = n
				_push_to(n.material, {"cell": cell, "home": home, "water": w.tex, "box": _box(w.box), "wave": 0.55 if under else 1.0, "frame": floorf(_clock * 10.0)})
			var y := p.y + top - q.y
			var far := lean * 1.95 * DEEP                   # 水里压扁一半：往下 DEEP 行照的是往上 1.95 倍高的地方
			_quad(w.dips[cell].get_canvas_item(), tex, PackedVector2Array([Vector2(p.x - half, y + a), Vector2(p.x + half, y + c), Vector2(p.x + half, y + c + DEEP), Vector2(p.x - half, y + a + DEEP)]),
				PackedColorArray([col, col, col, col]), PackedVector2Array([Vector2(-half, 0), Vector2(half, 0), Vector2(half - far, DEEP), Vector2(-half - far, DEEP)]))

static func _at_line(line: Array, x: float) -> float:
	for i in range(1, line.size()):
		if x <= line[i][0] or i == line.size() - 1:
			return lerpf(line[i - 1][1], line[i][1], clampf((x - line[i - 1][0]) / (line[i][0] - line[i - 1][0]), 0.0, 1.0))
	return 0.0

func _quad(on: RID, tex: Texture2D, pts: PackedVector2Array, cols: PackedColorArray, uvs: PackedVector2Array) -> void:
	RenderingServer.canvas_item_add_primitive(on, pts, cols, uvs, tex.get_rid() if tex else RID())
	if rec != null: rec.append([on, tex, pts, cols[0], uvs])

## 这儿的影子有几成是长的：开阔地 1，街上和地下 0。出了边 32 像素里慢慢换。短的能写在长的里头，盖过长的（车顶、门板）
func _long_at(p: Vector2) -> float:
	var a := 0.0
	var b := 0.0
	for s in _spots:
		var k := maxf(1.0 - _gap(s.r, p) / 32.0, 0.0)
		if s.long: a = maxf(a, k)
		else: b = maxf(b, k)
	return a * (1.0 - b)

## 长影子的「处」里写的一个数（石：地是石头，影子少一点红；影浓：再乘几成），没写就是 normal。进出一处 32 像素里慢慢换
func _spot_at(p: Vector2, key: String, normal: float) -> float:
	var out := normal
	for s in _spots:
		if s.long and s.q.has(key): out = lerpf(out, float(s.q[key]), maxf(1.0 - _gap(s.r, p) / 32.0, 0.0))
	return out

## 一条长折线里挑镜头附近的十个点给着色器，不够就重复最后一个
func _some(all: PackedVector2Array, x: float) -> PackedVector2Array:
	var i := 0
	while i < all.size() - 2 and all[i + 1].x < x: i += 1
	var out := all.slice(i, i + 10)
	while out.size() < 10: out.append(out[-1])
	return out

func _dusty(cam: Vector2, s: Vector2, dt: float) -> void:
	var want := 0.0
	var mid := cam + SCREEN * 0.5
	for q in _spots:
		if not q.r.has_point(mid): continue
		want = maxf(want, float(q.q["沙尘"]) * float(now["尘浓"]))
		if float(q.q["沙尘"]) > 0.0: _line = _some(q.line, cam.x)
	_much = move_toward(_much, want * (1.0 - _my_room), dt / 1.2)
	_blown += dt * WIND.rush(home.x + mid.x)
	var thick := 1.0 + WIND.drift.z * WIND.gust(WIND.now, home.x + mid.x) * WIND.still
	for i in 2:
		var r := _dust[i]
		r.visible = _much > 0.01
		if not r.visible: continue
		var q: Dictionary = spec["沙尘"]["后" if i == 0 else "前"]
		var line := _line.duplicate()
		for j in line.size(): line[j] -= cam
		r.position = home + cam
		_push_to(r.material, {"scroll": floorf(cam.x * (0.85 if i == 0 else 1.12)), "at_sun": s, "line": line, "band": _v(q["行"]), "much": _much * thick, "clock": _clock, "run": Vector2(q["风"][0], q["风"][1]) * _blown})

# ---------------------------------------------------------------- 给别人查
## 槐树下坐标 p 附近有几成是暗的，0～1
func shade_at(p: Vector2) -> float:
	for b in _on.values():
		if b.box.has_point(p): return b.im.get_pixelv(Vector2i(p - b.box.position)).b
	return 0.0

func in_beam(p: Vector2) -> bool:
	for b in _on.values():
		if b.box.has_point(p) and b.im.get_pixelv(Vector2i(p - b.box.position)).g > 0.25: return true
	return false
