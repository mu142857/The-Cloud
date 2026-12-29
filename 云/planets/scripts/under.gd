extends Node2D
## 底下黑的地方：盖一层暗，井口下来的光柱、晚上的灯、渠里流动的水、池子里的鱼、能坐着漂的木盆。
## 哪里有、长什么样全在一份数据里（大地图 json 的 under 列着文件名，现在只有暗渠 data/maps/sand_qu.json，tools/anqu_build.py 生成）。
## 新画面读同名加 _new 的那份（tools/anqu_new.py 生成），写了 painted：暗、光柱、流水都画在图里了，这里不再盖暗、不画光柱和水纹，只剩小油灯的光、鱼、木盆，和 7 号水闸（sluice.gd）。
##   block  坐标从哪一块的左上角算         dark   {rect, pic}：pic 的 R = 这里多暗（0～1），G = 是不是空的（光只照空的地方，不照土）
##   lights 每束 {x, top, roof, bottom, w_top, w_bottom, when: {哪一段: {lean 往右斜几像素, k 多亮}}}：roof 以上是井筒，直的；出了井筒才斜、才变宽
##          beam_x 光柱从这个 x 起（井心还是 x）；patch {rect, k: {哪一段: 多亮}} 没有光柱、地上一片碎光；thin 平台底下漏的细光，太弱，不算人亮不亮
##   lamps  灯 {x, y, when 哪几段点着, painted 灯和光晕已经画在图里，只管把走近的人照亮}              water  {line, flow 每秒流几像素, falls: [[从哪, 到哪], …]}     fish {line, count}
##   tub    far 只有新画面有：泉眼那只，凉沟（lianggou.gd）和暗渠共用一条水路，path 从泉眼一直到陶瓦镇。{home 停在哪, zone 再往东管多大一片, stop 闸关着漂到哪停,
##          slow 闸关着漂多快, wob 没人坐时在闸前来回几像素, line 水线, row 盆的前沿在图里第几行（八帧）, back 后半和水里那半, rim 前沿，盖在她前面}
##   tub    木盆 {path 从上游到下游, berths 停在哪几处, speed, bumps, pic}：站在盆边按 ↑ 坐进去，自己漂，跳或者 ↓ 随时下来，漂到头自己下来
## 暗盖在东西上面、人的下面，所以人、章鱼一直看得清。变身的时候身子要跟着暗下去，不然一眼就认出来。

# 淘家西边，浅水穿过台阶最上头，两端沿用近岸的石堆。坐标相对砂岩星原点。
const FORD := preload("res://planets/art/newlook/anqu/浅滩.png")
const FORD_AT := Vector2(2376, -1132)
const SLUICE := preload("res://planets/scripts/sluice.gd")
const REACH := 20.0                  # 离盆多近能坐
const LAMP := 92.0                   # 一盏灯照多远
const LEAN := {"lean": 0.0, "k": 0.0}
const SHADER := "
shader_type canvas_item;
render_mode unshaded;
uniform sampler2D mask : filter_nearest;
uniform vec2 size;
uniform vec4 shaft[12];
uniform vec4 beam[12];
uniform vec3 lamp[8];
uniform float deep;          // 盖多暗：1 照遮罩，0 不盖（暗已经画在图里）
uniform int shafts;
uniform int lamps;
uniform vec2 her;
uniform float beat;
varying vec2 at;
void vertex() { at = VERTEX; }
float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
void fragment() {
	vec2 p = floor(at) + .5;
	vec4 m = texture(mask, p / size);
	float dark = m.r;
	float light = 0.0;
	float warm = 0.0;
	if (m.g > .5) {
		for (int i = 0; i < shafts; i++) {
			vec4 s = shaft[i];
			vec4 b = beam[i];
			if (p.y < s.y || p.y > s.w + 5.0) continue;
			float t = clamp((p.y - s.z) / (s.w - s.z), 0.0, 1.0);
			float off = abs(p.x - s.x - b.z * t);
			float half_w = mix(b.x, b.y, t) * .5;
			if (off > half_w) continue;
			float v = b.w * (off > half_w * .72 ? .55 : 1.0) * mix(1.0, .8, t);
			if (p.y > s.w - 1.0) v *= 1.25;
			if (hash(vec2(floor(p.x / 2.0), floor((p.y - beat * .6) / 2.0) + float(i) * 91.0)) > .9975) v *= 1.5;
			light = max(light, v);
		}
	}
	for (int i = 0; i < lamps; i++) {
		float d = distance(p, lamp[i].xy) / lamp[i].z;
		float v = d < 1.0 ? ceil((1.0 - d) * (1.0 - d * .3) * 7.0) / 7.0 * (m.g > .5 ? .95 : .55) : 0.0;
		light = max(light, v);
		warm = max(warm, v);
	}
	dark *= deep;
	float near = distance(p, her);
	dark *= near < 34.0 ? .72 : near < 58.0 ? .86 : 1.0;
	dark *= 1.0 - .82 * min(light, 1.0);
	float glow = light * .17 * min(m.r * 2.5, 1.0);
	vec3 sun = mix(vec3(1.0, .93, .74), vec3(1.0, .74, .42), step(.01, warm));
	float a = 1.0 - (1.0 - dark) * (1.0 - glow);
	COLOR = vec4(a > 0.0 ? mix(vec3(.035, .062, .066), sun, glow / a) : sun, a);
}"

var area: Node2D
var main: Node
var spec: Dictionary
var at := Vector2.ZERO               # 数据里的 (0, 0) 在世界哪里
var rect := Rect2()                  # 管多大一片（世界坐标）
var zone := Rect2()                  # 木盆管多大一片：暗渠，新画面再加上凉沟的水道和泉眼
var _far := {}                       # 泉眼那只盆的数，没有就是空
var line_on := false                 # 坐在盆里
var boats: Array[Dictionary] = []    # {node, home 停在哪, x, v, free 没人坐、自己漂走的}
var _mask: Image
var _veil := Polygon2D.new()
var _mat := ShaderMaterial.new()
var _water := Node2D.new()
var _ford: Sprite2D
var _part := ""
var _beat := 0
var _t := 0.0
var _ride: Dictionary = {}           # 现在坐的那只
var _leave_pending := false          # 起跳入盆期间也收下离船键
var _hop := 0.0                      # 正往盆里跳，跳到第几成
var _from := Vector2.ZERO
var _fish: Array[Dictionary] = []
var _tint := 1.0
var painted := false                 # 新画面：暗、光、水都在图里
var swell := 0.0                     # 大喝水的没了，渠尾的水涨了几像素（drinker.gd 每帧写）
var sluice: Node2D = null            # 7 号水闸，旧画面没有

func build(a: Node2D, path: String) -> void:
	area = a
	main = a.main
	spec = JSON.parse_string(FileAccess.get_file_as_string(path))
	for b in area.book.blocks: if b.id == spec.block: at = b.rect.position
	var r: Array = spec.dark.rect
	rect = Rect2(at + Vector2(r[0], r[1]), Vector2(r[2], r[3]))
	position = at
	zone = rect
	painted = spec.get("painted", false)
	var tex: Texture2D = load(spec.dark.pic)
	_mask = tex.get_image()
	if _mask.is_compressed(): _mask.decompress()
	var under_her: int = area.chen_z - 2                  # 屋外的东西（6）上面，屋外的人（8）下面
	_veil.polygon = PackedVector2Array([Vector2.ZERO, Vector2(r[2], 0), Vector2(r[2], r[3]), Vector2(0, r[3])])
	_veil.z_index = under_her
	var sh := Shader.new()
	sh.code = SHADER
	_mat.shader = sh
	_mat.set_shader_parameter("mask", tex)
	_mat.set_shader_parameter("size", Vector2(r[2], r[3]))
	_mat.set_shader_parameter("deep", 0.0 if painted else 1.0)
	_veil.material = _mat
	_water.z_index = under_her - (0 if painted else 1)      # 新画面的水画在 under_her 那层，鱼要在它上面
	_water.draw.connect(_draw_water)
	add_child(_water)
	add_child(_veil)
	for x in spec.tub.berths:
		var s := Sprite2D.new()
		s.texture = load(spec.tub.pic)
		s.z_index = area.chen_z + 1
		add_child(s)
		boats.append({"node": s, "home": float(x), "x": float(x), "v": 0.0, "free": false})
	if spec.tub.has("far"):
		_far = spec.tub.far
		var z: Array = _far.zone
		zone = rect.merge(Rect2(at + Vector2(z[0], z[1]), Vector2(z[2], z[3])))
		var s := _cells(_far.back, area.chen_z - 1)
		var rim := _cells(_far.rim, 2)
		add_child(s)
		s.add_child(rim)
		boats.append({"node": s, "rim": rim, "home": float(_far.home), "x": float(_far.home), "v": 0.0, "free": false, "w": 0.0, "wt": 0.0})
	if painted:
		_ford = Sprite2D.new()
		_ford.name = "淘家浅滩"
		_ford.texture = FORD
		_ford.vframes = 8
		_ford.centered = false
		_ford.position = area.book.home_at + FORD_AT - at
		_ford.z_index = area.chen_z - 1
		add_child(_ford)
		var pond := preload("res://planets/scripts/pond.gd").new()
		pond.name = "黑水塘"
		pond.setup(self, under_her)
		add_child(pond)
	else:
		for i in int(spec.fish.count):
			var l: Array = spec.fish.line
			_fish.append({"x": lerpf(l[0][0] + 40, l[-1][0] - 40, (i + .5) / spec.fish.count), "v": 0.0, "deep": 6 + i * 7 % 17, "go": 1, "off": (i - 2.5) * 9.0})
	if spec.has("sluice"):
		sluice = SLUICE.new()
		add_child(sluice)
		sluice.build(self, spec.sluice)
	_light_up()

func _cells(q: Dictionary, z: int) -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = load(q.pic)
	s.vframes = int(q.cells)
	s.z_index = z
	return s

static func _y(line: Array, x: float) -> float:
	for i in line.size() - 1:
		var a: Array = line[i]
		var b: Array = line[i + 1]
		if x >= minf(a[0], b[0]) and x <= maxf(a[0], b[0]): return lerpf(a[1], b[1], (x - a[0]) / (b[0] - a[0]))
	return line[0][1] if absf(x - line[0][0]) < absf(x - line[-1][0]) else line[-1][1]

# ---------------------------------------------------------------- 光
func _light_up() -> void:
	_part = main.part
	var shaft := PackedVector4Array()
	var beam := PackedVector4Array()
	var lamp := PackedVector3Array()
	for l in ([] if painted else spec.lights):
		var w: Dictionary = l.when.get(_part, LEAN)
		if w.k <= 0.0: continue
		shaft.append(Vector4(l.x, l.top, l.roof, l.bottom))
		beam.append(Vector4(l.w_top, l.w_bottom, w.lean, w.k))
	for l in spec.lamps: if _part in l.when and not l.has("painted"): lamp.append(Vector3(l.x, l.y, LAMP))
	_mat.set_shader_parameter("shafts", shaft.size())
	_mat.set_shader_parameter("lamps", lamp.size())
	_veil.visible = not painted or not lamp.is_empty()
	shaft.resize(12)
	beam.resize(12)
	lamp.resize(8)
	_mat.set_shader_parameter("shaft", shaft)
	_mat.set_shader_parameter("beam", beam)
	_mat.set_shader_parameter("lamp", lamp)

## 世界里这一点多暗（0 亮～1 全黑），不算光
func dark_at(p: Vector2) -> float:
	var q := (p - rect.position) * Vector2(_mask.get_size()) / rect.size
	if q.x < 0 or q.y < 0 or q.x >= _mask.get_width() or q.y >= _mask.get_height(): return 0.0
	return _mask.get_pixel(int(q.x), int(q.y)).r

## 世界里这一点被照得多亮（0～1）
func light_at(p: Vector2) -> float:
	var q := p - at
	var best := 0.0
	for l in spec.lights:
		var w: Dictionary = l.when.get(_part, LEAN)
		if l.has("patch"):
			if Rect2(l.patch.rect[0], l.patch.rect[1], l.patch.rect[2], l.patch.rect[3]).has_point(q): best = maxf(best, l.patch.k.get(_part, 0.0))
			continue
		if q.y < l.top or q.y > l.bottom + 5.0: continue
		var t := clampf((q.y - l.roof) / (l.bottom - l.roof), 0.0, 1.0)
		if absf(q.x - l.get("beam_x", l.x) - w.lean * t) <= lerpf(l.w_top, l.w_bottom, t) / 2.0: best = maxf(best, w.k)
	for l in spec.lamps: if _part in l.when: best = maxf(best, 1.0 - q.distance_to(Vector2(l.x, l.y)) / LAMP)
	return best

# ---------------------------------------------------------------- 木盆
## 跟前能坐的那只盆，没有返回空
func boat_here() -> Dictionary:
	var p: CharacterBody2D = main.player
	if not _ride.is_empty() or main.busy or p.state != "ground" or p.locked or p.carried or not zone.has_point(p.position): return {}
	for b in boats:
		var q: Vector2 = at + Vector2(b.x, _top(b.x))
		if not b.free and absf(q.x - p.position.x) <= REACH and q.y - p.position.y > -4.0 and q.y - p.position.y < 24.0: return b
	return {}

func riding() -> bool:
	return not _ride.is_empty()

func focus_rect() -> Rect2:
	var boat := boat_here()
	if boat.is_empty(): return Rect2()
	return Rect2(at + boat.node.position - Vector2(23, 10), Vector2(46, 22))

func hints() -> PackedStringArray:
	if riding(): return PackedStringArray([main.word("hint_tub_off")])
	return PackedStringArray() if boat_here().is_empty() else PackedStringArray([main.word("hint_tub")])

## 有一只空盆系在岸边时，从外侧绕过去。人、盆沿、水花共用同一个横渡位移。
func bypass(b: Dictionary) -> float:
	if not painted or b.v <= 0: return 0.0
	var gap := 140.0
	for moored in boats:
		if moored.free or is_same(moored, _ride) or is_same(moored, b): continue
		gap = minf(gap, absf(b.x - moored.x))
	return 12.0 * (1.0 - smoothstep(28, 140, gap))

func _sit() -> Vector2:
	if _ride.has("rim"): return at + Vector2(_ride.x + _ride.w, _wl(_ride.x) + bypass(_ride) - 22.0 + float(_far.row[_ride.rim.frame]) + 11.0)
	return at + Vector2(_ride.x, _top(_ride.x) + bypass(_ride) + _bob(_ride) - 1.0)

## 盆浮在多高：开闸那一下水会涨
func _top(x: float) -> float:
	return _y(spec.tub.path, x) - (sluice.rise(x) if sluice else 0.0) - _swell(x)

## 渠尾涨回来的那几像素，到塌下来的石头为止
func _swell(x: float) -> float:
	return swell * (1.0 - smoothstep(1730.0, 1780.0, x))

## 泉眼那只：水线在哪。闸外头照凉沟的水线，进了暗渠照水路往下 2
func _wl(x: float) -> float:
	return (_y(_far.line, x) if x >= float(_far.line[0][0]) else _y(spec.tub.path, x) + 2.0) - sluice.rise(x) - _swell(x)

## x 这儿的水让闸挡着：关着，或者正在开、浪还没过去（第 10 拍以前）
func _held(x: float) -> bool:
	return sluice != null and x > float(sluice.spec.gate[0]) and not sluice.is_open() and sluice.beat() < 10

## 这只盆漂到哪停
func _end(b: Dictionary) -> float:
	return float(_far.stop) if not _far.is_empty() and _held(b.x) else float(spec.tub.path[-1][0])

## 开闸了：泉眼那只正停在闸前就跟着浪过去；没接凉沟的时候变一只出来
func let_in(x: float) -> void:
	if _far.is_empty(): drift_in(x)

## 跟着水上下晃；过小水坎的时候往下一沉再浮上来
func _bob(b: Dictionary) -> float:
	var y := sin(_t * 2.6 + b.home) * 1.2
	for x in spec.tub.bumps: y += 5.0 * exp(-pow((b.x - x + 26.0) / 16.0, 2.0)) * minf(b.v / 100.0, 1.0)
	return y

## 闸外头挡着一只空盆：闸板提起来、浪过去了（第 10 拍）就跟着漂进来，漂出画面就没了
func drift_in(x: float) -> void:
	var s := Sprite2D.new()
	s.texture = load(spec.tub.pic)
	s.z_index = area.chen_z + 1
	s.position = Vector2(x, _top(x) - 4.0).round()
	add_child(s)
	boats.append({"node": s, "home": x, "x": x, "v": 0.0, "free": true, "once": true})

func _get_on(b: Dictionary) -> void:
	var p: CharacterBody2D = main.player
	_ride = b
	_hop = 0.0
	_leave_pending = false
	_from = p.position
	p.facing = -1
	p.carried = true
	p.carry_fn = _hold

## player 每帧叫：站在哪、放哪一格
func _hold() -> void:
	var p: CharacterBody2D = main.player
	var to := _sit()
	if _hop < 1.0:
		p.position = _from.lerp(to, _hop) - Vector2(0, 22.0 * 4.0 * _hop * (1.0 - _hop))
		p.look._play("jump_rise" if _hop < 0.5 else "jump_fall", 0) if p.look.has_method("_play") else null
		return
	p.position = to
	if p.look.has_method("_play"): p.look._play("curl", 0)       # 缩在盆里往上看
	if p.look.has_method("drape"): p.look.drape(20.0 if _ride.has("rim") else 28.0, 11.0 if _ride.has("rim") else 9.0, 4.0 if _ride.has("rim") else 1.0)      # 两条触手搭在盆沿外头

func get_off() -> void:
	var p: CharacterBody2D = main.player
	var was := p.position
	var x := p.position.x
	var bank: float = area.floor_y(x, was.y - bypass(_ride) - 8.0, 20.0)         # 水就在路边上，差十来个像素
	p.carried = false
	p.carry_fn = Callable()
	p.place(Vector2(x, bank - 2.0))
	p.lift = was.y - p.position.y
	p.velocity = Vector2(-minf(_ride.v, 60.0), -190.0)
	p.buffer_t = 0.0
	_ride.free = true
	_ride = {}

func _physics_process(dt: float) -> void:
	_t += dt
	var p: CharacterBody2D = main.player
	if riding() and not p.carried: _ride = {}                    # 半路被别的事接走了（换星球）
	if riding():
		if p.tapped("jump") or p.tapped("down"): _leave_pending = true
		if _hop < 1.0: _hop = minf(_hop + dt / 0.42, 1.0)
		elif _leave_pending or _ride.x <= _end(_ride) + 1.0: get_off()
	else:
		var b := boat_here()
		if not b.is_empty() and p.axis() == 0 and p.tapped("up") and area.ladder_at(p.position, -1).is_empty() and main.gate_now().is_empty() and area.town.door_at(p.feet()) == "": _get_on(b)
	for b in boats:
		var end := _end(b)
		var held := _held(b.x)
		var go: bool = (b.free or (is_same(b, _ride) and _hop >= 1.0)) and not (held and sluice.opening())
		if go:                                                    # 慢慢漂快，到头之前慢慢停
			b.v = minf(move_toward(b.v, float(_far.slow) if held and not _far.is_empty() else float(spec.tub.speed), 110.0 * dt), sqrt(2.0 * 90.0 * maxf(b.x - end, 0.0)) + 6.0)
			b.x = maxf(b.x - b.v * dt, end)
		if b.has("once"): continue
		if b.has("rim"):                                          # 没人坐、让闸挡住了：就在闸前来回晃
			b.wt = b.wt + dt if b.free and held and b.x <= end + 0.5 else 0.0
			b.w = move_toward(b.w, float(_far.wob) * (0.5 - 0.5 * cos(b.wt * 0.9)), 12.0 * dt)
		if b.free and not _seen(b.x) and not _seen(b.home):         # 漂出画面了：原来的地方又停着一只
			b.free = false
			b.x = b.home
			b.v = 0.0
			if b.has("rim"): b.w = 0.0
	for b in boats.filter(func(q): return q.has("once") and not sluice.opening() and not _seen(q.x)):
		b.node.queue_free()
		boats.erase(b)

func _seen(x: float) -> bool:
	return Rect2(main.cam_pos, main.VIEW).grow(60.0).has_point(at + Vector2(x, _y(spec.tub.path, x)))

# ---------------------------------------------------------------- 每帧
func _process(dt: float) -> void:
	var view := Rect2(main.cam_pos, main.VIEW)
	var here := view.intersects(zone)
	visible = here
	var p: CharacterBody2D = main.player
	if not here:
		if _part != main.part: _light_up()          # 天自己往下走的时候（day.gd），等她不在这儿再换灯
		if _tint != 1.0:
			_tint = 1.0
			p.look.modulate = Color.WHITE
		return
	if _part != main.part and not main.day.on: _light_up()
	for b in boats:
		var across := bypass(b)
		if painted and not b.has("rim"):
			b.node.z_index = area.chen_z + (1 if b.free or is_same(b, _ride) else -1)
		if b.has("rim"):
			b.node.frame = int(_t * (5.0 if _held(b.x) else 10.0)) % int(b.node.vframes)      # 闸关着，水几乎不动
			b.rim.frame = b.node.frame
			b.node.position = Vector2(b.x + b.w, _wl(b.x) + across - 2.0).round()      # 水线在图里第 22 行
		else: b.node.position = Vector2(b.x, _top(b.x) + across + _bob(b) - 4.0).round()
	_mat.set_shader_parameter("her", p.position - at - Vector2(0, 16))
	var mid := p.position - Vector2(0, 14)
	var lit := light_at(mid)
	var d := dark_at(mid) * (1.0 - 0.82 * lit)
	var want := 1.0 - d if p.look.disguised() else 1.0 - d * 0.2 + (0.1 * lit if dark_at(mid) > 0.0 else 0.0)
	if painted:                                                   # 变成的东西照旁边的图取色，本来就暗；填好了太阳光的块，人也归它照
		want = 1.0 if p.look.disguised() or main.air and main.air.sun_at(p.position) else minf(want, 1.0)
	_tint = move_toward(_tint, want, dt * 2.5)
	p.look.modulate = Color(_tint, _tint, _tint)
	if not painted: _swim(dt)
	var beat := int(_t * 10.0)
	if beat != _beat:                                             # 水、鱼、灰尘 100 毫秒一格
		_beat = beat
		if _ford: _ford.frame = beat % _ford.vframes
		_mat.set_shader_parameter("beat", float(beat))
		_water.queue_redraw()

## 白鱼不怕人：她在池子边，就跟着她游一段；不在就自己慢慢来回
func _swim(dt: float) -> void:
	var l: Array = spec.fish.line
	var her: Vector2 = main.player.position - at
	var near: bool = her.x > l[0][0] - 20 and her.x < l[-1][0] + 20 and absf(her.y - l[1][1]) < 30.0
	for f in _fish:
		if near: f.go = signi(int(her.x + f.off - f.x)) if absf(her.x + f.off - f.x) > 6.0 else 0
		elif f.go == 0 or f.x < l[0][0] + 34 or f.x > l[-1][0] - 34: f.go = 1 if f.x < (l[0][0] + l[-1][0]) / 2.0 else -1
		f.v = move_toward(f.v, f.go * (62.0 if near else 12.0 + f.deep * .5), 70.0 * dt)
		f.x = clampf(f.x + f.v * dt, l[0][0] + 28, l[-1][0] - 28)

const FOAM := Color8(196, 214, 196)
const RIPPLE := Color8(92, 142, 134)
const SUN := Color8(244, 226, 168)
const FISH := Color8(232, 230, 214)
const DEEP := Color8(24, 62, 54)     # 新画面里塘水的颜色：鱼隔着水看，掺一点
func _draw_water() -> void:
	var x0: float = main.cam_pos.x - at.x - 8.0
	var x1: float = x0 + main.VIEW.x + 16.0
	for w in ([] if painted else spec.water):
		var l: Array = w.line
		var a := maxi(ceili(maxf(x0, l[0][0])), 0)
		var b := floori(minf(x1, l[-1][0]))
		if a >= b: continue
		var flow: float = w.flow
		# 每 26 像素一道水纹，跟着水走；过水坎的地方密、白、快
		for row in 3:
			var shift := fposmod(_beat * 0.1 * flow * (1.0 + row * .25), 26.0 * 64.0)
			var n0 := floori((a - shift) / 26.0)
			for n in range(n0, ceili((b - shift) / 26.0) + 1):
				var r := fposmod(sin((posmod(n, 64) + row * 71) * 12.9898) * 43758.5, 1.0)
				var x := roundf(n * 26.0 + shift + r * 22.0)
				var wide := roundf(4.0 + r * 12.0)
				if x < a or x + wide > b: continue
				var y := roundf(_y(l, x + wide / 2.0)) + 1.0 + row * 5
				var lit := light_at(at + Vector2(x, l_bank(x) - 4.0))
				_water.draw_rect(Rect2(x, y, wide, 1), SUN if lit > .3 and row < 2 else RIPPLE if row < 2 else RIPPLE.darkened(.25))
		for q in w.get("falls", []):
			for i in 26:
				var k := fposmod(i * .381 + _beat * .07, 1.0)
				var x := lerpf(q[1], q[0], k)
				_water.draw_rect(Rect2(roundf(x), roundf(_y(l, x)) + (i * 7) % 15, 3 + i % 5, 2 if i % 3 == 0 else 1), FOAM)
			for i in 9: _water.draw_rect(Rect2(q[0] - 26 + (i * 11 + _beat * 3) % 30, roundf(_y(l, q[0])) + (i * 5) % 9, 4, 1), FOAM)
	for q in spec.lamps:                                         # 小油灯
		if _part in q.when and not q.has("painted"):
			_water.draw_rect(Rect2(q.x - 4, q.y, 8, 3), Color8(150, 96, 66))
			_water.draw_rect(Rect2(q.x - 2, q.y + 3, 4, 2), Color8(112, 70, 52))
			_water.draw_rect(Rect2(q.x - 1, q.y - 4 + _beat % 3 % 2, 2, 4), Color8(255, 226, 150))
	for f in _fish:
		if f.x < x0 or f.x > x1: continue
		var y: float = roundf(_y(spec.fish.line, f.x)) + f.deep
		var s := -1 if f.v < 0.0 else 1
		var c := FISH.lerp(DEEP, 0.45) if painted else FISH
		_water.draw_rect(Rect2(roundf(f.x) - 3, y, 7, 2), c)
		_water.draw_rect(Rect2(roundf(f.x) - 2, y - 1, 4, 4), c)
		_water.draw_rect(Rect2(roundf(f.x) - s * 5 - 1, y - 1 + _beat % 2, 2, 3), c.darkened(.15))

## 光照到的水纹：用这一列光柱落地的高度
func l_bank(x: float) -> float:
	for l in spec.lights: if absf(x - l.x) < 90.0: return l.bottom
	return -999.0
