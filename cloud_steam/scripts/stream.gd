extends Node2D
## 大地图的图：走近了在后台读，走远了放掉。规则和为什么这么定看 docs/大地图_边走边加载.md。
## 路和碰撞不归这里管，它们全程都在（area.gd）。这里只有：每块的背景层、房子、小物件的图，加上人的图。
## main.gd 每帧调 tick(镜头框)。块读完了发 block_on，放掉时发 block_off，人（people.gd）跟着上下场。

## 另外还有「跨块的大图」（wides）：坡后面的几层、最前面的剪影、贴在房子外面的一层层东西。它们不属于哪一块，按自己的框走近了读、走远了放，
## 所以过块的边不会断。写在 data/maps/sand_jing.json 的 wide 里，tools/jing_make.py 出的。

signal block_on(k: int)
signal block_off(k: int)

const AHEAD := Vector2(720, 270)         # 镜头四周多远开始读
const KEEP := Vector2(1000, 400)         # 离开多远才放掉
const AHEAD_OF := 12                     # 一次交给读图线程几张。少一点，她掉头时后面的还来得及重排
const PIXELS := 800000                   # 一帧最多挂上去多少像素（一张 1440×540 是 777600），至少挂一张
const COUNT := 10                        # 一帧最多挂几张
enum { OFF, LOADING, ON }

var area: Node2D
var town: Node2D
var blocks: Array[Dictionary] = []       # {id, rect, dir, pics, layers, state, left 还差几张, sprites, moving 其中每帧要挪或要淡的, t0}
var z_of := {}                           # 层名 → z
var wides: Array[Dictionary] = []        # {spec, node, path, at, ref 镜头左边在这儿时图正好在 at, ratio, size, state, a 现在露几成, z}
var over := Node2D.new()                 # 装 wides 的，area.gd 把它排在房子后面
var back: Node2D = null                  # 整颗星球共用的背景（backdrop.gd）：节点它自己管，图从这里读，整套一起来去
var back_state := OFF
var _back_left := 0
var also: Array[Rect2] = []              # 除了镜头，还要备好的地方：绕圈时接缝那一头的同一处、跟前路口通到的地方（main.gd 每帧写）
var sheets_for: Callable                 # 块号 → 这一块的人要哪些图
var _waiting: Array[Dictionary] = []     # 还没开始读的
var _flying := {}                        # 交给读图线程的：路径 → [等它的活]
## 读图线程：就一条，一张接一张读，够快了。_queue、_got、_quit 要拿着锁碰
var _thread: Thread
var _lock := Mutex.new()
var _bell := Semaphore.new()
var _queue: Array[String] = []
var _got: Array = []                     # [路径, 图, 读了几微秒]
var _quit := false
## headless 的假显卡登记图片的那张表没有锁（真的显卡驱动有）：后台在读图、主线程同时建图或者放图，表就会乱，退出时报「DummyTexture leaked」。
## 所以 headless 时主线程停下来等后台读完，两边不同时碰图；等掉的时间从 now() 里扣掉，图到了「本来该到的时候」才挂上去，
## 自测里图来不来得及还是照真的算。开窗口时没有这回事，_solo 是 false。
var _solo := DisplayServer.get_name() == "headless"
var _back := Semaphore.new()
var _paused := 0                         # 一共等掉了几微秒
var _due: Array[int] = []                # _got 里每一张本来该什么时候到
var _free_at := 0                        # 后台本来什么时候读完手上的
var _refs := {}                          # 路径 → [用它的有几个, 占多少字节]
## 数出来给自测和文档看的
var stats := {"late": 0, "bytes": 0, "peak_bytes": 0, "peak_blocks": 0, "tick_us": [], "load_ms": [], "loads": 0, "drops": 0}

func build(a: Node2D) -> void:
	area = a
	name = "Stream"
	for b in area.book.blocks:
		var c: Dictionary = b.duplicate()
		c.merge({"state": OFF, "left": 0, "sprites": [], "moving": [], "held": [], "t0": 0})
		blocks.append(c)

## 现在几微秒，扣掉 headless 时停下来等后台的
func now() -> int:
	return Time.get_ticks_usec() - _paused

## 开着新样子（main.newlook）时，art/newlook/ 底下有同名的图就用那张，没有还用原来的：画好多少换多少。tools/newlook_art.py 拷的
func look(path: String) -> String:
	if not area.main.newlook: return path
	var fresh := path.replace("res://art/", "res://art/newlook/")
	return fresh if ResourceLoader.exists(fresh) else path

func add_wides(list: Array) -> void:
	over.name = "Over"
	var o: Vector2 = area.book.home_at
	for s in list:
		if s.get("look", "") == ("old" if area.main.newlook else "new"): continue
		var z: int = z_of[s.over[0]] + int(s.over[1])
		wides.append({"spec": s, "node": null, "path": s.pic, "at": o + area.v(s.at), "ref": o.x + s.get("ref", 0.0), "ratio": Vector2(s.get("speed", 1.0), 1), "size": area.v(s.size), "state": OFF, "a": 1.0, "z": z, "n": wides.size() + 1})

## 镜头左上角在 cam 时，这张图在哪
static func _wide_at(w: Dictionary, cam: Vector2) -> Vector2:
	if w.ratio.x == 1.0: return w.at as Vector2
	var d: float = cam.x - w.ref
	return w.at + Vector2(d - floorf(d * w.ratio.x + 0.5), 0)

## 只在镜头高低合适的时候才有的（街上最前面的剪影，换一条街就淡掉）：露几成。只看镜头在哪，不看时间，停在中间就停在半透明
func _wide_due(w: Dictionary, cam: Vector2) -> float:
	if w.spec.get("add", false) and area.main.air and area.main.air.sun: return 0.0          # 光柱归会动的太阳光画，不叠两层
	if not w.spec.has("fade_y"): return 1.0
	var y: float = cam.y - area.book.home_at.y
	var f: Array = w.spec.fade_y          # [淡入从, 淡入到, 淡出从, 淡出到]
	return smoothstep(f[0], f[1], y) * (1.0 - smoothstep(f[2], f[3], y))

func _tick_wides(view: Rect2) -> void:
	for w: Dictionary in wides:
		w.a = _wide_due(w, view.position)
		if w.state != ON:
			if w.a > 0.0 and view.intersects(Rect2(_wide_at(w, view.position), w.size)): stats.late += 1
			continue
		if w.ratio.x != 1.0: w.node.position = _wide_at(w, view.position)
		if w.spec.has("fade_y") or w.spec.get("add", false):
			w.node.modulate.a = w.a
			w.node.visible = w.a > 0.0

# ---------------------------------------------------------------- 每帧
func tick(view: Rect2, feet: Vector2, dt: float) -> void:
	var t := now()
	_want(view)
	_poll(false)
	var on := 0
	for b in blocks:
		if b.state != ON and view.intersects(b.rect): stats.late += 1
		if b.state == OFF: continue
		on += 1
		for s in b.moving:
			if s.ratio != Vector2.ONE: s.node.position = s.at + (view.position - b.rect.position) - ((view.position - b.rect.position) * s.ratio + Vector2(0.5, 0.5)).floor()      # 不用 round()：它对负数往另一边进，两块的前景会差 1 像素
			if s.below > 0.0:                # 脚低于这条线就淡掉（街上的前景，下了地窖不该飘在半空）
				s.a = move_toward(s.a, 0.0 if feet.y - b.rect.position.y > s.below else 1.0, dt / 0.2)
				s.node.modulate.a = s.a
				s.node.visible = s.a > 0.0
	_tick_wides(view)
	if back and back_state != ON and back.visible: stats.late += 1
	stats.peak_blocks = maxi(stats.peak_blocks, on)
	stats.tick_us.append(now() - t)
	if stats.tick_us.size() > 20000: stats.tick_us = stats.tick_us.slice(10000)

func _want(view: Rect2) -> void:
	var views: Array[Rect2] = [view]
	views.append_array(also)
	var added := false
	for k in blocks.size():
		var b: Dictionary = blocks[k]
		var reach := AHEAD if b.state == OFF else KEEP          # 走近了开始读，走远了才放
		var close := false
		for w in views: if w.grow_individual(reach.x, reach.y, reach.x, reach.y).intersects(b.rect): close = true
		if b.state == OFF and close:
			_start(k)
			added = true
		elif b.state != OFF and not close: _drop(k)
	if back:
		var reach := AHEAD if back_state == OFF else KEEP
		var close := views.any(func(q): return q.grow_individual(reach.x, reach.y, reach.x, reach.y).intersects(back.box))
		if back_state == OFF and close:
			back_state = LOADING
			_back_left = back.uses.size()
			for path in back.uses: _waiting.append({"kind": "back", "k": -1, "path": path, "n": _waiting.size(), "d": 0.0})
			added = true
		elif back_state != OFF and not close: _drop_back()
	for i in wides.size():
		var w: Dictionary = wides[i]
		var reach := AHEAD if w.state == OFF else KEEP
		var close := false
		for q in views: if q.grow_individual(reach.x, reach.y, reach.x, reach.y).intersects(Rect2(_wide_at(w, q.position), w.size)): close = true
		if w.state == OFF and close:
			w.state = LOADING
			_waiting.append({"kind": "wide", "w": i, "k": -1, "path": w.path, "n": _waiting.size(), "d": 0.0})
			added = true
		elif w.state != OFF and not close: _drop_wide(i)
	if added or not _waiting.is_empty() and Engine.get_process_frames() % 10 == 0:
		for j in _waiting: j["d"] = views.map(func(w): return _gap(_rect_of(j, w), w.get_center())).min()
		_waiting.sort_custom(func(p, q): return p.d < q.d if p.d != q.d else p.n < q.n)

func _rect_of(j: Dictionary, view: Rect2) -> Rect2:
	if j.kind == "back": return back.box
	return blocks[j.k].rect if j.k >= 0 else Rect2(_wide_at(wides[j.w], view.position), wides[j.w].size)

static func _gap(r: Rect2, p: Vector2) -> float:
	return p.distance_to(p.clamp(r.position, r.end))

# ---------------------------------------------------------------- 开始读、放掉
func _start(k: int) -> void:
	var b: Dictionary = blocks[k]
	b.state = LOADING
	b.t0 = now()
	b.left = 0
	b.sprites = []
	b.moving = []
	stats.loads += 1
	town.open_block(k)
	for spec in b.layers:
		if area.is_backdrop(spec): continue
		_ask(k, "%s%s.png" % [b.dir, spec.name], {"kind": "layer", "spec": spec})
	for id in town.houses_in(k):
		var h: Dictionary = town.houses[id].spec
		for part in town.PARTS: _ask(k, "%shouses/%s/%s.png" % [b.pics, h.file, part], {"kind": "house", "id": id, "part": part})
	for i in town.props_in(k): _ask_prop(k, i)
	if sheets_for.is_valid():
		for path in sheets_for.call(k): _ask(k, path, {"kind": "sheet"})
	if b.left == 0: _done(k)

func _ask_prop(k: int, i: int) -> void:
	var s: Dictionary = town.props[i].spec
	if not area.main.newlook or str(s.get("house", "")) != "": _ask(k, "%sprops/%s_影.png" % [s.pics, s.file], {"kind": "prop", "i": i, "part": "shadow"})      # 外头的影子是照左上来光画的，新样子里不叠
	_ask(k, "%sprops/%s.png" % [s.pics, s.file], {"kind": "prop", "i": i, "part": "node"})

func _ask(k: int, path: String, job: Dictionary) -> void:
	if not ResourceLoader.exists(path): return
	path = look(path)
	job["k"] = k
	job["path"] = path
	job["n"] = _waiting.size()
	job["d"] = 0.0
	blocks[k].left += 1
	_waiting.append(job)

func _drop(k: int) -> void:
	var b: Dictionary = blocks[k]
	b.state = OFF
	stats.drops += 1
	_waiting = _waiting.filter(func(j): return j.k != k)
	for path in _flying: _flying[path] = _flying[path].filter(func(j): return j.k != k)      # 已经在读的停不下来，读完扔掉
	for s in b.sprites:
		release(s.path)
		s.node.queue_free()
	b.sprites = []
	b.moving = []
	for h in b.held: release(h[0])
	b.held = []
	town.drop_block(k)
	block_off.emit(k)

func _drop_wide(i: int) -> void:
	var w: Dictionary = wides[i]
	w.state = OFF
	_waiting = _waiting.filter(func(j): return j.get("w", -1) != i)
	for path in _flying: _flying[path] = _flying[path].filter(func(j): return j.get("w", -1) != i)
	if w.node == null: return
	release(w.path)
	w.node.queue_free()
	w.node = null

func _drop_back() -> void:
	back_state = OFF
	_waiting = _waiting.filter(func(j): return j.kind != "back")
	for path in _flying: _flying[path] = _flying[path].filter(func(j): return j.kind != "back")
	for path in back.uses:
		if not back.uses[path][0].texture: continue
		back.put(path, null)
		release(path)

func _put_wide(i: int, tex: Texture2D) -> void:
	var w: Dictionary = wides[i]
	_ref(w.path, tex)
	w.state = ON
	var s := Sprite2D.new()
	s.name = "w%d" % i
	s.texture = tex
	s.centered = false
	s.z_index = w.z
	s.position = w.at
	s.set_meta("order", i)
	s.set_meta("layer", str(w.spec.layer))
	if w.spec.get("add", false):           # 光柱：只加亮，不受 air.gd 的光管（不写 speed，它就不换材质）
		s.material = CanvasItemMaterial.new()
		s.material.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	else:
		s.set_meta("speed", w.ratio)
		s.set_meta("inside", w.spec.has("inside"))
	s.modulate.a = w.a
	s.visible = w.a > 0.0
	w.node = s
	over.add_child(s)
	var at := over.get_child_count() - 1
	while at > 0 and int(over.get_child(at - 1).get_meta("order")) > i: at -= 1      # 先到后到不一定，照单子上的次序排
	over.move_child(s, at)
	if w.spec.has("fades"): town.fade_with(str(w.spec.fades), s)

func _done(k: int) -> void:
	blocks[k].state = ON
	stats.load_ms.append((now() - blocks[k].t0) / 1000)
	block_on.emit(k)

# ---------------------------------------------------------------- 后台读
func _read() -> void:
	while true:
		_bell.wait()
		_lock.lock()
		var path := "" if _queue.is_empty() else _queue.pop_front() as String
		var stop := _quit
		_lock.unlock()
		if stop: return
		if path == "": continue
		_read_one(path)
		_back.post()

## 单独一个函数：返回以后这条线程手里不再留着图，图什么时候放掉都由主线程定
func _read_one(path: String) -> void:
	var t := Time.get_ticks_usec()
	var tex := ResourceLoader.load(path) as Texture2D
	_lock.lock()
	_got.append([path, tex, Time.get_ticks_usec() - t])
	_lock.unlock()

func _exit_tree() -> void:
	if _thread == null: return
	_lock.lock()
	_quit = true
	_lock.unlock()
	_bell.post()
	_thread.wait_to_finish()
	_thread = null

## 把读好的挂上去，再交下一批。all = 不限量
func _poll(all: bool) -> void:
	var room := PIXELS
	var n := 0
	var asked := 0
	while all or (room > 0 and n < COUNT):
		if _solo and not all and not _due.is_empty() and now() < _due[0]: break
		_lock.lock()
		var g: Variant = null if _got.is_empty() else _got.pop_front()
		_lock.unlock()
		if g == null: break
		_due.pop_front()
		var tex: Texture2D = g[1]
		var jobs: Array = _flying[g[0]]
		_flying.erase(g[0])
		if tex == null: push_error("读不了图 %s" % g[0])
		if jobs.is_empty(): continue             # 还没读好就走远了
		for j in jobs: _attach(j, tex)
		if tex: room -= tex.get_width() * tex.get_height()
		n += 1
	while _flying.size() < AHEAD_OF and not _waiting.is_empty() and (all or n < COUNT):
		var j: Dictionary = _waiting.pop_front()
		if _refs.has(j.path):                    # 别的块正用着同一张，直接拿
			_attach(j, load(j.path))
			n += 1
		elif _flying.has(j.path): _flying[j.path].append(j)
		else:
			_flying[j.path] = [j]
			if _thread == null:
				_thread = Thread.new()
				_thread.start(_read)
			_lock.lock()
			_queue.append(j.path)
			_lock.unlock()
			_bell.post()
			asked += 1
	if _solo and asked > 0: _wait_for(asked)

## headless：等后台把刚交的 n 张读完，再记下它们本来该什么时候到（一张接一张，从现在或者手上的读完算起）
func _wait_for(n: int) -> void:
	var t := now()
	for i in n: _back.wait()
	_paused += now() - t
	_free_at = maxi(_free_at, t)
	for g in _got.slice(_due.size()):
		_free_at += g[2]
		_due.append(_free_at)

func _attach(j: Dictionary, tex: Texture2D) -> void:
	if j.kind == "back":
		_back_left -= 1
		if tex:
			_ref(j.path, tex)
			back.put(j.path, tex)
		if _back_left == 0: back_state = ON
		return
	if j.kind == "wide":
		if tex: _put_wide(j.w, tex)
		return
	var b: Dictionary = blocks[j.k]
	b.left -= 1
	if tex:
		match j.kind:
			"sheet":
				_ref(j.path, tex)
				b.held.append([j.path, tex])
			"layer":
				_ref(j.path, tex)
				var s := Sprite2D.new()
				s.texture = tex
				s.centered = false
				s.z_index = z_of[str(j.spec.name)]
				var at: Vector2 = b.rect.position + area.v(j.spec.get("at", [0, 0]))
				s.position = at
				add_child(s)
				b.sprites.append({"node": s, "path": j.path, "ratio": area.v(j.spec.speed), "at": at, "below": float(j.spec.get("fade_below", 0.0)), "a": 1.0})
				if b.sprites[-1].ratio != Vector2.ONE or b.sprites[-1].below > 0.0: b.moving.append(b.sprites[-1])      # 每帧要管的只有这几张
			"house":
				_ref(j.path, tex)
				town.put_house(j.id, j.part, tex, j.path)
			"prop":
				_ref(j.path, tex)
				town.put_prop(j.i, j.part, tex, j.path)
	if b.left == 0 and b.state == LOADING: _done(j.k)

func _ref(path: String, tex: Texture2D) -> void:
	if not _refs.has(path):
		_refs[path] = [0, tex.get_width() * tex.get_height() * 4]
		stats.bytes += _refs[path][1]
		stats.peak_bytes = maxi(stats.peak_bytes, stats.bytes)
	_refs[path][0] += 1

func release(path: String) -> void:
	_refs[path][0] -= 1
	if _refs[path][0] == 0:
		stats.bytes -= _refs[path][1]
		_refs.erase(path)
		town.forget_image(path)

# ---------------------------------------------------------------- 一次等齐（刚进星球、换地方时用，会停住）
func finish(view: Rect2) -> void:
	_want(view)
	while busy():
		_poll(true)
		if busy(): OS.delay_usec(300)
	_free_at = 0                             # 都到齐了，后面的从头算

## 小物件挪到了 k 块：k 正开着就马上把图要来
func want_prop(i: int, k: int) -> void:
	if blocks[k].state == OFF: return
	_ask_prop(k, i)

## 小物件被拿起来了，它的图还在路上的话不用挂了
func cancel_prop(i: int) -> void:
	var gone := func(j) -> bool: return j.kind == "prop" and j.i == i
	for list in [_waiting] + _flying.values(): for j in list: if gone.call(j): blocks[j.k].left -= 1
	_waiting = _waiting.filter(func(j): return not gone.call(j))
	for path in _flying: _flying[path] = _flying[path].filter(func(j): return not gone.call(j))
	for k in blocks.size(): if blocks[k].state == LOADING and blocks[k].left == 0: _done(k)

func busy() -> bool:
	return not (_flying.is_empty() and _waiting.is_empty())

func block_at(p: Vector2) -> int:
	for k in blocks.size(): if (blocks[k].rect as Rect2).has_point(p): return k
	return -1

func is_on(k: int) -> bool:
	return blocks[k].state == ON

## 变身取地面的样子用：和这个框重叠、跟世界一起动、画在人后面的背景，从后往前
func solid(win: Rect2) -> Array:
	var out := []
	for b in blocks:
		if b.state == OFF or not win.intersects(b.rect): continue
		for s in b.sprites: if s.ratio == Vector2.ONE and s.node.z_index < area.chen_z: out.append(s)
	for w in wides: if w.state == ON and w.ratio == Vector2.ONE and w.z <= int(z_of.main) and win.intersects(Rect2(w.at, w.size)): out.append(w)      # 房子前面的不算
	out.sort_custom(func(p, q): return p.node.z_index < q.node.z_index or p.node.z_index == q.node.z_index and p.get("n", 0) < q.get("n", 0))
	return out
