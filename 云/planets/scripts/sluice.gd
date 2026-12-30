extends Node2D
## 暗渠东头的 7 号水闸（只有新画面有）：关着时板缝漏水；开闸 2.4 秒，板提起来、水涌进来一道浪；开了就一直开着。
## 数和图在 data/maps/sand_qu_new.json 的 sluice 里，tools/anqu_new.py 照 云/art/sand_town/逆光/暗渠/水闸/位置.json 出的。under.gd 建它，坐标跟它一样，从暗渠的左上角算。
##   up 每拍闸板提多高（一拍 100 毫秒）  front 浪头前沿每拍在哪  crest 浪头那张图每拍的左上角（两样都从第 2 拍起）
##   fall [几像素, 几秒]：闸外头（凉沟）的水，开闸后匀着落这么多   gate [闸板右边, 木盆挡在闸外时停在哪]
## 绞盘在凉沟那边（lianggou.gd）：摇它就叫 pull()，凉沟的水面每帧读 head()，两边一起落。闸外的水凉沟自己画，沟落那几张就不放了。
## 先看效果：启动参数加 --开闸，人走到渠头 2 秒后它自己开一次，这一趟不写存档。

const NEAR := Vector2(900, 500)      # 离画面多近开始读图
const BEHIND := 1                    # 闸板在主层的后面
const LIGHT := 6                     # 从主层算：光在水下面（和小物件同一层，排在后面），水在 7
const WATER := 7
const ORDER := ["闸板", "开闸光", "漏水", "开闸水光", "沟落", "涨水", "退水", "浪头", "喷"]      # 从后往前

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
