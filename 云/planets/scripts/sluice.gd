extends Node2D
## 暗渠东头的 7 号水闸（只有新画面有）：关着时板缝漏水；开闸 2.4 秒，板提起来、水涌进来一道浪；开了就一直开着。
## 数和图在 data/maps/sand_qu_new.json 的 sluice 里，tools/anqu_new.py 照 云/art/sand_town/逆光/暗渠/水闸/位置.json 出的。under.gd 建它，坐标跟它一样，从暗渠的左上角算。
##   up 每拍闸板提多高（一拍 100 毫秒）  front 浪头前沿每拍在哪  crest 浪头那张图每拍的左上角（两样都从第 2 拍起）
##   fall [几像素, 几秒]：闸外头（凉沟）的水，开闸后匀着落这么多   gate [闸板右边, 木盆挡在闸外时停在哪]
## 开闸头一秒：漏水那张一按下去就藏掉，里头的东西由 _ebb 接着画：漏水从上往下断，板前的泥石没进水里，叶子等浪推到了才走（图是 云/tools/sand_town/land/接头/拼缝_开闸第一拍.py 拆的）。
## 绞盘在凉沟那边（lianggou.gd）：摇它就叫 pull()，凉沟的水面每帧读 head()，两边一起落。闸外的水凉沟自己画，沟落那几张就不放了。
## 先看效果：启动参数加 --开闸，人走到渠头 2 秒后它自己开一次，这一趟不写存档。

const NEAR := Vector2(900, 500)      # 离画面多近开始读图
const BEHIND := 1                    # 闸板在主层的后面
const LIGHT := 6                     # 从主层算：光在水下面（和小物件同一层，排在后面），水在 7
const WATER := 7
const ORDER := ["闸板", "开闸光", "漏水", "开闸水光", "沟落", "涨水", "退水", "浪头", "喷", "余_水", "余_石"]      # 从后往前。余_ 那两张不直接放，_ebb 拿来画
const STIR := 0.1                    # 开闸第几秒闸板动，漏水从这时候起断
const BED := 0.05                    # 余_石 一格几秒
const SIDE := 4800.0                 # 从这往右、水线底下的，凉沟的水面盖在上头，得画到它前面
const SHORE := 762.0                 # 这儿的水线
const ENDS := [[4726, 5, 0.03], [4731, 11, 0.0], [4742, 8, 0.05], [4750, 13, 0.02], [4763, 7, 0.06], [4770, 17, 0.01], [4808, 26, -0.04]]      # 漏下来的几股：[从哪一列起, 几列宽, 晚几秒断]。最后一股是闸板脚挤出来的
const FOAM := [[4732.0, 4792.0, 0.36], [4798.0, 4827.0, 0.16]]      # 水花：[从, 到, 第几秒起平下去]
const DRIFT := [[4695, 762, 30, 26, 22.0], [4620, 788, 21, 13, 12.0]]      # 水上漂着的两丛叶子：[在哪, 多大, 跟在浪头后面几格]
const CLUMPS := [[4804, 745, 21, 7, [[0, 0], [-1, 0], [1, 2]]], [4835, 745, 11, 7, [[0, 0], [0, 1], [1, 4]]]]      # 闸口两丛叶子：[在哪, 多大, 按下去、第 0.1 秒、第 0.15 秒各挪几格]。第 2 拍起是「浪头」里那几片

var under: Node2D
var main: Node
var area: Node2D
var spec: Dictionary
var nodes := {}                      # 名字 → Sprite2D
var _t := -1.0                       # 开到第几秒，-1 = 没在开
var _told := false                   # 这一趟的 flag 记过了
var _asked := {}
var _wait := 2.0 if "--开闸" in OS.get_cmdline_user_args() else -1.0
var _shone := -1.0
var _back: Node2D                    # 开闸头一秒剩下的那些：浪后头的一半
var _fore: Node2D                    # 凉沟水面前头的一半

func build(u: Node2D, s: Dictionary) -> void:
	under = u
	main = u.main
	area = u.area
	spec = s
	name = "Sluice"
	if _wait > 0.0: main.save_to = ""
	var z: int = area.chen_z - int(area.town.Z.player)
	for n in ORDER:
		var q: Dictionary = spec.pics[n]
		var p := Sprite2D.new()
		p.name = n
		p.centered = false
		p.region_enabled = true
		p.z_index = z - BEHIND if n == "闸板" else z + LIGHT if n == "开闸光" else z + WATER
		if n == "开闸水光": p.z_index += 1  # 跨过两侧水面，别让后画的凉沟水面截断末梢
		if q.has("at"): p.position = area.v(q.at)
		if n == "开闸光":
			p.material = CanvasItemMaterial.new()
			p.material.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
		add_child(p)
		nodes[n] = p
	_back = _sheet(nodes["漏水"].get_index() + 1, z + WATER)
	_fore = _sheet(-1, z + WATER + 1)
	_show()

# ---------------------------------------------------------------- 开闸
func is_open() -> bool:
	return main.flag(str(spec.flag))

func opening() -> bool:
	return _t >= 0.0

## 摇绞盘。放完才记 flag、存档。tub = 让闸挡在外头的那只木盆，第 10 拍起跟着水漂进来（under.gd 的 let_in）
func pull(tub := true) -> bool:
	if is_open() or opening(): return false
	_t = 0.0
	_told = false
	main.player.frozen = true
	if tub: under.let_in(float(spec.gate[1]))
	_show()
	return true

## 现在第几拍；没在开是 -1
func beat() -> int:
	return int(_t / float(spec.beat) + 0.0001) if _t >= 0.0 else -1

## 闸外头（凉沟）的水比平时高几像素：关着 7，开闸后 0.9 秒匀着落完
func head() -> float:
	if opening(): return float(spec.fall[0]) * clampf(1.0 - _t / float(spec.fall[1]), 0.0, 1.0)
	return 0.0 if is_open() else float(spec.fall[0])

## 开了几成，0～1
func lifted() -> float:
	var up: Array = spec.up
	if opening(): return float(up[mini(beat(), up.size() - 1)]) / float(up[-1])
	return 1.0 if is_open() else 0.0

## x 这儿的水面现在比平时高几像素（木盆跟着浮）
func rise(x: float) -> float:
	if x > float(spec.gate[0]): return head()
	var b := beat()
	if b < 3 or x <= _front(b) + 22.0: return 0.0
	return 4.0 if b < 15 else 4.0 * (1.0 - (b - 14) / 10.0)

## 浪头走到哪了；第 20 拍起浪过完了，整段都是涨着的
func _front(b: int) -> float:
	return -INF if b >= 20 else float(spec.front[clampi(b - 2, 0, spec.front.size() - 1)])

func _process(dt: float) -> void:
	if _wait > 0.0 and absf(main.player.position.x - under.at.x - float(spec.gate[0])) < 240.0 and main.player.position.y > under.at.y + 600.0:
		_wait -= dt
		if _wait <= 0.0: pull()
	if opening():
		_t += dt
		if _t >= float(spec.sec) and not _told:
			_told = true
			main.player.frozen = false
			main.open_up(str(spec.flag))
		if beat() >= spec.up.size(): _t = -1.0          # 最后一拍的水纹画完
	_load()
	_show()

func _show() -> void:
	if main.air and main.air.mats.has("world"):          # 傍晚变色和旁边的水一样（air.gd 不管 under 底下的，自己拿）。加法的光不换
		for p in nodes.values(): if p.material == null: p.material = main.air.mats.world
	var b := beat()
	var open: bool = is_open() or opening()
	var i := int(area.stream._sway / 0.1) % 8      # 和平时的水同一拍，换过来不跳
	var up: float = lifted() * float(spec.up[-1])
	_put("闸板", 0)
	# 升进岩层的绳子藏在原吊点上方，不能穿进上一层黑道的地面。
	var board: Sprite2D = nodes["闸板"]
	board.position = area.v(spec.pics["闸板"].at) - Vector2(0, up)
	board.region_rect = board.region_rect.grow_side(SIDE_TOP, -up)
	board.offset.y = up
	_put("漏水", i if not open else -1)
	var sun: Node2D = main.air.sun if main.air else null
	_put("开闸光", 0 if open and not by_sun() else -1)
	nodes["开闸光"].modulate.a = lifted()
	if sun and _shone != lifted():
		_shone = lifted()
		sun.switch("水闸", _shone)
	_put("开闸水光", i if open and (b < 0 or b >= 15) else -1)
	_put("沟落", b if b >= 0 and b < 9 and area.gou == null else -1)
	_put("涨水", i if b >= 3 and b < 15 else -1, _front(b) + 22.0)
	_put("退水", b - 15 if b >= 15 and b < 25 else -1, _front(b) + 22.0)
	_put("浪头", b - 2 if b >= 2 and b < 20 else -1)
	if b >= 2 and b < 20: nodes["浪头"].position = area.v(spec.crest[b - 2])
	_put("喷", b - 1 if b >= 1 and b < 17 else -1)
	_put("余_水", -1)
	_put("余_石", -1)
	for p: Node2D in [_back, _fore]:
		p.visible = b >= 0 and b < 20
		p.material = nodes["漏水"].material
		if p.visible: p.queue_redraw()

# ---------------------------------------------------------------- 开闸头一秒，原来漏水那张里的东西各去哪
func _sheet(at: int, z: int) -> Node2D:
	var p := Node2D.new()
	p.z_index = z
	p.visible = false
	add_child(p)
	if at >= 0: move_child(p, at)
	p.draw.connect(_ebb.bind(p, at < 0))
	return p

func _ebb(on: Node2D, fore: bool) -> void:
	var i := int(area.stream._sway / 0.1) % 8
	var b := beat()
	if fore:
		for q: Array in DRIFT: _leaf(on, i, q, _ride(q, b))
	elif b < 2:
		for q: Array in CLUMPS: _leaf(on, i, q, area.v(q[4][0 if _t < STIR else 1 if _t < STIR + BED else 2]))
	var bed := int(maxf(_t - STIR, 0.0) / BED + 0.0001) + (1 if _t >= STIR else 0)
	if bed < int(spec.pics["余_石"].cells): _bit(on, "余_石", bed, Rect2(area.v(spec.pics["余_石"].at), area.v(spec.pics["余_石"].size)), fore)
	var top := float(spec.pics["余_水"].at[1])
	for q: Array in ENDS:                                  # 从上往下断：断口越落越快
		var fell := maxf(_t - STIR - float(q[2]), 0.0) if _t >= STIR else 0.0
		var from: float = (top if q[0] < 4790 else SHORE - 10.0) + roundf(60.0 * fell + 250.0 * fell * fell) if fell > 0.0 else top
		if from < SHORE + 6.0: _bit(on, "余_水", i, Rect2(q[0], from, q[1], SHORE + 6.0 - from), fore)
	for q: Array in FOAM:                                  # 水花一行行从两头收短，上头的先没
		var left := 1.0 - clampf((_t - float(q[2])) / 0.3, 0.0, 1.0)
		for y in range(int(SHORE) + 6, int(SHORE) + 18):
			var k := clampf(left * 1.5 - 0.5 * (int(SHORE) + 17 - y) / 11.0, 0.0, 1.0) if left < 1.0 else 1.0
			var half: float = (q[1] - q[0]) * 0.5 * k
			if half < 1.0: continue
			var mid: float = (q[0] + q[1]) * 0.5 + (0.0 if left == 1.0 else 5.0 * sin(y * 2.4))
			var a := maxf(roundf(mid - half), q[0])
			_bit(on, "余_水", i, Rect2(a, y, minf(roundf(mid + half), q[1]) - a, 1), fore)

## 画一块，照暗渠的坐标。凉沟水面盖着的那半归前头那层，别的归后头那层
func _bit(on: Node2D, n: String, k: int, r: Rect2, fore: bool) -> void:
	var tex: Texture2D = nodes[n].texture
	if tex == null: return
	var q: Dictionary = spec.pics[n]
	var at: Vector2 = area.v(q.at)
	r = r.intersection(Rect2(at, area.v(q.size)))
	var parts: Array = [r.intersection(Rect2(SIDE, SHORE, 400, 400))] if fore else [r.intersection(Rect2(0, 0, SIDE, 2000)), r.intersection(Rect2(SIDE, 0, 400, SHORE))]
	for c: Rect2 in parts: if c.has_area(): on.draw_texture_rect_region(tex, c, Rect2(c.position - at + Vector2(0, k * float(q.size[1])), c.size))

## 叶子还是「漏水」里那几片，挪到哪画到哪
func _leaf(on: Node2D, i: int, q: Array, by: Vector2) -> void:
	var tex: Texture2D = nodes["漏水"].texture
	if tex == null: return
	var from: Dictionary = spec.pics["漏水"]
	var size := Vector2(q[2], q[3])
	on.draw_texture_rect_region(tex, Rect2(Vector2(q[0], q[1]) + by, size), Rect2(Vector2(q[0], q[1]) - area.v(from.at) + Vector2(0, i * float(from.size[1])), size))

## 水上那两丛：浪头过来以前不动，过来了抬一下，跟在后头漂走
func _ride(q: Array, b: int) -> Vector2:
	if b < 2: return Vector2.ZERO
	var mid: float = q[0] + q[2] * 0.5
	var head := _front(b)
	if head > mid: return Vector2.ZERO
	return Vector2(minf(head + float(q[4]) - mid, 0.0), -5.0 if head > mid - 40.0 else -4.0).round()

## 开闸的光归会动的太阳光画（这一块填好了光），还是当图画（--nosun，或者这一块先不开）
func by_sun() -> bool:
	var q: Dictionary = spec.pics["开闸光"]
	return main.air != null and main.air.sun_at(to_global(area.v(q.at) + area.v(q.size) / 2.0))

## 放第几格，-1 = 不画。from：这条线往左的不画（整张暗渠的 x）
func _put(n: String, k: int, from := -INF) -> void:
	var p: Sprite2D = nodes[n]
	var q: Dictionary = spec.pics[n]
	p.visible = k >= 0
	if k < 0: return
	var cut: float = clampf(from - float(q.at[0]), 0.0, float(q.size[0])) if q.has("at") else 0.0
	p.region_rect = Rect2(cut, k * float(q.size[1]), float(q.size[0]) - cut, float(q.size[1]))
	p.offset.x = cut
	if cut >= float(q.size[0]): p.visible = false       # 裁光了：0 宽的框 Godot 会当成整张

# ---------------------------------------------------------------- 走近了读图，走远了放掉
func _load() -> void:
	var view := Rect2(main.cam_pos - under.at, main.VIEW).grow_individual(NEAR.x, NEAR.y, NEAR.x, NEAR.y)
	var near := view.has_point(Vector2(spec.gate[0], 760)) or opening()
	for n in ORDER:
		var p: Sprite2D = nodes[n]
		var path := str(spec.pics[n].pic)
		if not near:
			p.texture = null
			if _asked.has(n) and ResourceLoader.load_threaded_get_status(path) != ResourceLoader.THREAD_LOAD_IN_PROGRESS:
				ResourceLoader.load_threaded_get(path)
				_asked.erase(n)
		elif p.texture == null:
			if DisplayServer.get_name() == "headless":        # 假显卡不能一边后台读图一边建图，见 stream.gd 的 _solo
				p.texture = load(path)
				continue
			if not _asked.has(n):
				ResourceLoader.load_threaded_request(path)
				_asked[n] = true
			if ResourceLoader.load_threaded_get_status(path) == ResourceLoader.THREAD_LOAD_IN_PROGRESS: continue
			p.texture = ResourceLoader.load_threaded_get(path)
			_asked.erase(n)

func _exit_tree() -> void:
	if opening() and not _told: main.player.frozen = false
