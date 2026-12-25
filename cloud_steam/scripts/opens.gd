extends Node2D
## 堵着的路，走到跟前打通：推开、打开、放下来。打通了就一直通着，写进存档（save.gd），退出再进来还是通的。area.gd 建。
## 数据是 actions 里的一条，写在块的 walk.json 里（at 只写点的名字、坐标从块的左上角算），或者大地图的 json 里（at 写「块/点」，坐标和 blocks 的 at 一样）：
##   {at 站在哪个点按, flag 打通了记这个名字, kind "推开" / "打开" / "放下来", other 堵着的那一头是哪个点：站在那儿只说「这一边打不开」（两边都能打通就写两条、同一个 flag）,
##    pic {pic 横着排的一条图：第一格是堵着的样子，最后一格是打通以后的样子，中间是动作, cells 几格, ms 一格多久（不写 100）, at [左, 上], front 画在人前面}}
## 写了 run 的不放这里的图，交给凉沟（lianggou.gd 的 run）：摇绞盘开水闸、松开菜筐的刹车。放完它自己记 flag。
## 哪条路堵着：那条路写 requires = flag。路在别的块里、不想动它的 walk.json，就在大地图里写 locks: [{a, b, requires}]。

const NEAR := 900.0                  # 离画面中间多近开始读图
var area: Node2D
var main: Node
var list: Array[Dictionary] = []     # 有 kind 的那些 actions
var _now := {}                       # 正在打通的那一件
var _t := 0.0

func build(a: Node2D) -> void:
	area = a
	main = a.main
	for x in area.actions:
		if x.kind == "": continue
		x["node"] = null
		x["asked"] = false
		list.append(x)

## 这会儿能不能打通："" 能，"side" 站错了边
## 带 by 的（大秤、水窖后门塞进来的）问它自己，返回的是要显示哪个词
func why_not(a: Dictionary, at: Vector2) -> String:
	if a.has("by"): return a.by.why_not(a)
	return "side" if at.distance_to(a.other) < at.distance_to(a.pos) else ""

func press(a: Dictionary) -> bool:
	if not _now.is_empty() or main.flag(a.flag) or why_not(a, main.player.position) != "": return false
	if a.has("by"): return a.by.run(a.run)
	if a.run != "": return area.gou != null and area.gou.run(a.run)
	_now = a
	_t = 0.0
	main.player.frozen = true
	return true

func _process(dt: float) -> void:
	var mid: Vector2 = area.origin + main.VIEW / 2
	for a in list:
		if a.pic.is_empty(): continue
		var near: bool = absf(a.pic_at.x - mid.x) < NEAR and absf(a.pic_at.y - mid.y) < NEAR
		var path: String = a.pic.pic
		if near and a.node == null:
			if not a.asked:
				ResourceLoader.load_threaded_request(path)
				a.asked = true
			if ResourceLoader.load_threaded_get_status(path) == ResourceLoader.THREAD_LOAD_IN_PROGRESS: continue
			var s := Sprite2D.new()
			s.texture = ResourceLoader.load_threaded_get(path)
			s.hframes = int(a.pic.cells)
			s.centered = false
			s.position = a.pic_at
			s.z_index = area.chen_z + (2 if a.pic.get("front", false) else -1)
			add_child(s)
			a.node = s
			a.asked = false
		elif not near and a.node:
			a.node.queue_free()
			a.node = null
		if a.node and a.flag != _now.get("flag", ""): a.node.frame = a.node.hframes - 1 if main.flag(a.flag) else 0
	if _now.is_empty(): return
	_t += dt
	var cells := int(_now.pic.get("cells", 1))
	var k := int(_t * 1000.0 / float(_now.pic.get("ms", 100)))
	if _now.node: _now.node.frame = mini(k, cells - 1)
	if k < cells - 1: return
	var flag: String = _now.flag
	_now = {}
	main.player.frozen = false
	main.open_up(flag)

func _exit_tree() -> void:
	if not _now.is_empty(): main.player.frozen = false
