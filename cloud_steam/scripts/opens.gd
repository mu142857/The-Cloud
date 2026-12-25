extends Node2D
## 堵着的路，走到跟前打通：推开、打开、放下来。打通了就一直通着，写进存档（save.gd），退出再进来还是通的。area.gd 建。
## 数据是 actions 里的一条，写在块的 walk.json 里（at 只写点的名字、坐标从块的左上角算），或者大地图的 json 里（at 写「块/点」，坐标和 blocks 的 at 一样）：
##   {at 站在哪个点按, flag 打通了记这个名字, kind "推开" / "打开" / "放下来", other 堵着的那一头是哪个点：站在那儿只说「这一边打不开」（两边都能打通就写两条、同一个 flag）,
##    pic {pic 横着排的一条图：第一格是堵着的样子，最后一格是打通以后的样子，中间是动作, cells 几格, ms 一格多久（不写 100）, at [左, 上], front 画在人前面}}
## 写了 reel 的（砂岩星球那几处，tools/locks_make.py 出的）不用 pic：data/locks/ 里一份 {pic 零件图, cells 每个零件在图里哪一块, ms 一拍多久, layers 画在哪几层,
##   frames 每一拍每一层摆哪些零件 [第几个, x, y, …], shut / go / open / no 这四段各放哪几拍（shut 循环放；no = 从堵着的那头按，晃一下又回去）, cue 动作放到第几拍出什么声音}。
##   坐标是镇坐标。actions 里另外能写：look 按下去镜头看哪里（look_from 第几秒开始看）、look_no 从堵着的那头按看哪里、hang 打通以后交给 hang.gd 接着晃的那一件叫什么（堵着的时候先从它那儿拿走）。
## 写了 run 的不放这里的图，交给凉沟（lianggou.gd 的 run）：摇绞盘开水闸、松开菜筐的刹车。放完它自己记 flag。
## 哪条路堵着：那条路写 requires = flag。路在别的块里、不想动它的 walk.json，就在大地图里写 locks: [{a, b, requires}]。

const NEAR := 900.0                  # 离画面中间多近开始读图
var area: Node2D
var main: Node
var list: Array[Dictionary] = []     # 有 kind 的那些 actions
var _now := {}                       # 正在打通的那一件
var _t := 0.0
var _looking := {}                   # 镜头正看着哪一件的动静：{at, from 几秒开始, till 几秒放开, t}

const LOOK_IN := 0.55
const LOOK_OUT := 0.8

func build(a: Node2D) -> void:
	area = a
	main = a.main
	for x in area.actions:
		if x.kind == "": continue
		x["node"] = null
		x["asked"] = false
		x["reel"] = Reel.new(x.spec, self) if x.spec.has("reel") else null
		list.append(x)

## 这会儿能不能打通："" 能，"side" 站错了边
## 带 by 的（大秤、水窖后门塞进来的）问它自己，返回的是要显示哪个词
func why_not(a: Dictionary, at: Vector2) -> String:
	if a.has("by"): return a.by.why_not(a)
	return "side" if at.distance_to(a.other) < at.distance_to(a.pos) else ""

## 镜头往动静那边挪几成：x y = 看哪里，z = 几成。main.gd 的 _cam_target 每帧来问
func peek() -> Vector3:
	if _looking.is_empty(): return Vector3.ZERO
	var t: float = _looking.t
	var k := smoothstep(float(_looking.from), float(_looking.from) + LOOK_IN, t) * (1.0 - smoothstep(float(_looking.till), float(_looking.till) + LOOK_OUT, t))
	return Vector3(_looking.at.x, _looking.at.y, k)

func _look(at: Variant, from: float, till: float) -> void:
	if at is Array: _looking = {"at": area.v(at), "from": from, "till": maxf(till, from + LOOK_IN), "t": 0.0}

func press(a: Dictionary) -> bool:
	if not _now.is_empty() or main.flag(a.flag): return false
	var why := why_not(a, main.player.position)
	if why != "":
		if a.get("reel") and why == "side" and a.reel.nope():      # 站错了边：晃一下、掉点渣，又回去
			a["tried"] = true
			main.people.law.sfx("wood_knock")
			_look(a.spec.get("look_no", null), 0.0, a.reel.long("no"))
		return false
	if a.has("by"): return a.by.run(a.run)
	if a.run != "": return area.gou != null and area.gou.run(a.run)
	if a.get("reel") and not a.reel.go(): return false             # 图还没读进来
	_now = a
	_t = 0.0
	main.player.frozen = true
	if a.get("reel"): _look(a.spec.get("look", null), float(a.spec.get("look_from", 0.0)), a.reel.long("go") - 0.4)
	return true

## 镜头一下子换了地方（传送、读档），跟前的当场读好，不许走到跟前才冒出来。main.gd 叫
func finish(mid: Vector2) -> void:
	_looking = {}
	for a in list: if a.reel: a.reel.finish(mid, main.flag(a.flag))

func _process(dt: float) -> void:
	var mid: Vector2 = area.origin + main.VIEW / 2
	if not _looking.is_empty():
		_looking.t += dt
		if _looking.t > float(_looking.till) + LOOK_OUT: _looking = {}
	for a in list:
		if a.reel:
			a.reel.tick(dt, mid, main.flag(a.flag))
			if main.player.position.distance_to(a.other) > 60.0: a["tried"] = false
			continue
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
	if _now.reel:
		if _now.reel.state == "go": return
		_done()
		return
	var cells := int(_now.pic.get("cells", 1))
	var k := int(_t * 1000.0 / float(_now.pic.get("ms", 100)))
	if _now.node: _now.node.frame = mini(k, cells - 1)
	if k < cells - 1: return
	_done()

func _done() -> void:
	var flag: String = _now.flag
	_now = {}
	main.player.frozen = false
	main.open_up(flag)

func _exit_tree() -> void:
	for a in list: if a.reel: a.reel.close()
	if not _now.is_empty(): main.player.frozen = false

# ---------------------------------------------------------------- 一处一卷
class Reel:
	var spec: Dictionary
	var host: Node2D
	var book := {}                       # data/locks/ 那一份，走近了才读，走远了丢掉
	var tex: Texture2D
	var state := "shut"
	var t := 0.0
	var box := Rect2()                   # 这一处占多大
	var _parts: Array[Part] = []
	var _task := -1
	var _asked := false
	var _next := {}
	var _held: Object                    # 从 hang.gd 拿来的那一件
	var _place := 0
	var _hold := 0.0                     # 刚放完，最后一拍再留一会儿：交给 hang.gd 的要等它画出来，中间不能空一下

	func _init(s: Dictionary, h: Node2D) -> void:
		spec = s
		host = h
		box = Rect2(float(s.box[0]), float(s.box[1]), float(s.box[2]) - float(s.box[0]), float(s.box[3]) - float(s.box[1]))
		box.position += h.area.v(s.zero)

	func ready() -> bool: return not _parts.is_empty()
	func long(seq: String) -> float: return book[seq].size() * float(book.ms) / 1000.0

	func go() -> bool:
		if not ready(): return false
		_turn("go")
		return true

	func nope() -> bool:
		if not ready() or state != "shut": return false
		_turn("no")
		return true

	func _turn(s: String) -> void:
		state = s
		t = 0.0

	func tick(dt: float, mid: Vector2, opened: bool) -> void:
		_borrow(opened)
		var near: bool = box.grow(NEAR).has_point(mid)
		if near and not ready(): _load()
		elif not near and ready() and state != "go": _drop()
		if not ready(): return
		if opened and state in ["shut", "no"]: _turn("open")
		elif not opened and state == "open": _turn("shut")
		var was := t
		t += dt
		var seq: Array = book[state]
		var step := float(book.ms) / 1000.0
		var k := int(t / step)
		if state == "go":
			for c: Array in book.cue: if int(c[0]) * step >= was and int(c[0]) * step < t: host.main.people.law.sfx(str(c[1]))
		if k >= seq.size():
			if state == "go":
				state = "open"               # 旗子由 opens 下一步记上
				_hold = 0.12
			elif state == "no": _turn("shut")
		if _hold > 0.0:
			_hold -= dt
			_show(int(book.go[-1]))
		else: _show(int(book[state][k % book[state].size()]))

	## 传送、读档、进门：当场读好，画出来
	func finish(mid: Vector2, opened: bool) -> void:
		if box.grow(NEAR).has_point(mid) and not ready(): _load(true)
		tick(0.0, mid, opened)

	func _show(f: int) -> void:
		for i in _parts.size(): _parts[i].turn(book.frames[f][i])

	# 表最大的有 1 MB，放到别的线程里读，走过来的时候不顿
	func _load(now := false) -> void:
		if not _asked:
			_asked = true
			_task = WorkerThreadPool.add_task(_read)
			if not now: return
		if _task >= 0:
			if not now and not WorkerThreadPool.is_task_completed(_task): return
			WorkerThreadPool.wait_for_task_completion(_task)
			_task = -1
			book = _next
			_next = {}
			ResourceLoader.load_threaded_request(str(book.pic))
			if not now: return
		if not now and ResourceLoader.load_threaded_get_status(str(book.pic)) == ResourceLoader.THREAD_LOAD_IN_PROGRESS: return
		tex = ResourceLoader.load_threaded_get(str(book.pic))
		var zero: int = host.area.chen_z
		var main_z: int = host.area.stream.z_of["main"]
		for l: String in book.layers:
			var p := Part.new()
			p.tex = tex
			p.position = host.area.v(spec.zero)
			p.cells = book.cells
			# 镇上的几层照分层来；gou = 凉沟里吊桥那一层（hang.gd 的）；top = 街上的人前面、她后面
			p.z_index = {"gou": main_z + 1, "top": zero - 1}.get(l, int(host.area.stream.z_of[l]) if host.area.stream.z_of.has(l) else main_z)
			host.add_child(p)
			_parts.append(p)

	func _read() -> void:
		var b: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(str(spec.reel)))
		for f: Array in b.frames: for i in f.size(): f[i] = PackedInt32Array(f[i])
		b.cells = b.cells.map(func(c: Array) -> Rect2: return Rect2(c[0], c[1], c[2], c[3]))
		_next = b

	func _drop() -> void:
		for p in _parts: p.queue_free()
		_parts.clear()
		book = {}
		tex = null
		_asked = false
		if state == "no": state = "shut"

	# 吊桥、绳梯打通以后是 hang.gd 的（踩上去会沉会晃）。堵着、正在放下来的时候先从它那儿拿走，放完原样还回去
	func _borrow(opened: bool) -> void:
		if not spec.has("hang") or host.area.gou == null or host.area.gou.hang == null: return
		var hang: Node2D = host.area.gou.hang
		if not opened and _held == null:
			for i in hang.things.size():
				if str(hang.things[i].d.name) != str(spec.hang): continue
				_held = hang.things[i]
				_place = i
				hang.things.remove_at(i)
				hang._dirty = true
				return
		elif opened and _held:
			hang.things.insert(mini(_place, hang.things.size()), _held)
			_held.here = false
			_held = null
			hang._dirty = true

	func close() -> void:
		if _task >= 0: WorkerThreadPool.wait_for_task_completion(_task)
		_task = -1

class Part extends Node2D:
	var tex: Texture2D
	var cells: Array
	var now := PackedInt32Array()

	func turn(list: PackedInt32Array) -> void:
		if list == now: return
		now = list
		queue_redraw()

	func _draw() -> void:
		if tex == null: return              # 图还没导入：看不见，照样按得动、走得通
		for i in range(0, now.size(), 3):
			var c: Rect2 = cells[now[i]]
			draw_texture_rect_region(tex, Rect2(Vector2(now[i + 1], now[i + 2]), c.size), c)
