extends Node2D
## 场景对她的反应：一片地方一个节点（大地图 json 的 touch 列着文件名）。表和要的图看 docs/场景互动.md。
##   每一种东西怎么动 → data/touch.json 的数 + touch_things.gd 的动法；每一件摆在哪 → data/maps/touch_*.json（tools/touch_make.py 生成）
##
## 不碰玩法：没有一条碰撞线，也不改 player。每个物理帧排在 player 后面跑，看她的位置、速度、站着还是在空中，自己判断起步、急停、落地；
##   外形有 touched 信号（章鱼的触手尖落在哪，只有新画法 --newocto 有）就用它的点扬尘，没有就按速度和姿势扬。踩沉的木板只把外形往下挪几像素。
## 不建节点：画全在 _back / _front 两张画布上，一张小图；只有能变身的罐子用 town 里原来那个节点。所以跑多久节点都不会多。
## 省时间：只算镜头里的那几格；滚到画面外的接着滚到停；停稳的不算也不重画。
## 记得住：挪了地方的、碎了的记在 main.memory.touch，坐标是这一块自己的，块以后挪位置也不错。
##
## 坐标：这里面全用 spec.block 那一块自己的坐标。能绕圈的地图，整个节点跟着她挪到近的那一头（_shift），东西不用摆副本。

const THINGS := preload("res://scripts/touch_things.gd")
const HAZE := Color(0.94, 0.83, 0.70)     # 扬在空中的土往这个颜色靠
const GROUND := preload("res://scripts/ground.gd")
const RULES := "res://data/touch.json"
const CELL := 64.0
const EDGE := 48.0                   # 镜头外多远还算在跟前
const FAR := 560.0                   # 滚到离镜头这么远的，直接算到停
const GRAINS := 150                  # 土粒最多几颗
const MOVING := 36                   # 同时在滚在滑的最多几件
const G := 980.0
const HALF := 9.0                    # 她的身子半宽

var area: Node2D
var main: Node
var player: Node2D
var spec: Dictionary
var rules: Dictionary
var tex: Texture2D
var sheet: Image                     # 同一张图，变身要用
var things: Array = []
var by_key := {}
var rng := RandomNumberGenerator.new()
var view := Rect2()                  # 镜头（这一块的坐标）
var awake := {}                      # 正在滚、滑的东西
var me := {"x": 0.0, "y": 0.0, "vx": 0.0, "vy": 0.0, "ground": false, "here": false, "still": 0.0, "hidden": false}      # 她：脚底、速度、踩在地上没有、这一帧算不算数、不动多久了
var hit := 0.0                       # 这一帧落地的速度，没落地是 0
var grains: Array = []               # 土粒、土渣、水点
var stats := {"us": [], "most": 0, "sounds": 0, "noises": []}
var rec = null                       # 自测、出动图用：不是 null 就把画了什么记进来
var _back := Node2D.new()
var _front := Node2D.new()
var _deep: Node2D                    # 挂在后面那层慢景上的东西（写了 deep: [镜头左边在哪时对得准, 那层的横速, 镜头上边在哪时对得准, 那层的竖速]，后两个不写就是竖着跟地走）
var _deep_at := []
var _cells := {}
var _range := Vector2i(1, 0)         # 现在管哪几格
var _dirty := true
var _at := Vector2.ZERO
var _was := {}
var _run_x := 0.0                    # 上一次扬尘以后又走了多远
var _look: Node2D
var _tips := false                   # 外形自己会报触手落在哪
var _voices: Array[AudioStreamPlayer] = []
var _said := {}

func build(a: Node2D, path: String) -> void:
	area = a
	main = a.main
	player = main.player
	spec = JSON.parse_string(FileAccess.get_file_as_string(path))
	rules = JSON.parse_string(FileAccess.get_file_as_string(RULES))
	name = "Touch_" + str(spec.id)
	for b in area.book.blocks: if b.id == spec.block: _at = b.rect.position
	position = _at
	process_physics_priority = 10
	rng.seed = hash(spec.id)
	tex = load(spec.pic)
	sheet = tex.get_image()
	if sheet.is_compressed(): sheet.decompress()
	sheet.convert(Image.FORMAT_RGBA8)
	_back.z_index = area.chen_z - int(area.town.Z.player) + int(area.town.Z.out_prop)
	_front.z_index = area.chen_z + 2
	_back.draw.connect(_draw_side.bind(false))
	_front.draw.connect(_draw_side.bind(true))
	add_child(_back)
	add_child(_front)
	for t in spec.things: add(t)
	if _deep_at.size() > 0:
		_deep = Node2D.new()
		_deep.z_index = int(area.stream.z_of.get("后一", int(area.stream.z_of.get("cliff", 0)) - 2)) + 1
		_deep.draw.connect(_draw_deep)
		add_child(_deep)
	if DisplayServer.get_name() != "headless":
		for i in 8:
			_voices.append(AudioStreamPlayer.new())
			add_child(_voices[-1])

## 摆一件。{kind, x, y, pic, front?, flip?, key?, …}
func add(d: Dictionary) -> RefCounted:
	var rule: Dictionary = rules[d.kind]
	var t: RefCounted = THINGS.make(str(rule.type))
	t.host = self
	t.rule = rule
	t.kind = str(d.kind)
	t.d = d
	t.x = float(d.get("x", 0.0))
	t.y = float(d.get("y", 0.0))
	t.front = bool(d.get("front", false))
	t.flip = bool(d.get("flip", false))
	t.key = str(d.get("key", "%s@%d,%d" % [d.get("pic", d.kind), int(t.x), int(t.y)]))
	if d.has("pic"): t.pic = spec.pics[d.pic]
	if d.has("deep"): _deep_at = d.deep
	things.append(t)
	by_key[t.key] = t
	t.setup()
	file(t)
	if memory().has(t.key): t.recall(memory()[t.key])
	_dirty = true
	return t

func drop(t: RefCounted) -> void:
	things.erase(t)
	by_key.erase(t.key)
	awake.erase(t)
	for c in t.cells: _cells[c].erase(t)
	_dirty = true

func memory() -> Dictionary:
	return (main.memory.get_or_add("touch", {}) as Dictionary).get_or_add(str(spec.id), {})

## 按 x 分格存着；挪了地方重新叫一次
func file(t: RefCounted) -> void:
	for c in t.cells: _cells[c].erase(t)
	t.cells.clear()
	var s: Vector2 = t.span()
	for c in range(floori(s.x / CELL), floori(s.y / CELL) + 1):
		_cells.get_or_add(c, []).append(t)
		t.cells.append(c)

## 镜头跟前的东西，一件一次
func near() -> Array:
	var out := []
	for c in range(_range.x, _range.y + 1):
		for t in _cells.get(c, []): if t.cells[0] == c or c == _range.x: out.append(t)
	return out

# ---------------------------------------------------------------- 每个物理帧
func _physics_process(dt: float) -> void:
	var t0 := Time.get_ticks_usec()
	_shift()
	view = Rect2(main.cam_pos - position, main.VIEW)
	var box := Rect2(spec.rect[0], spec.rect[1], spec.rect[2], spec.rect[3])
	var close := view.grow(EDGE).intersects(box)
	if not close and awake.is_empty() and grains.is_empty():
		me.here = false
		_range = Vector2i(1, 0)
		return
	_watch(dt)
	var r := Vector2i(floori((view.position.x - EDGE) / CELL), floori((view.end.x + EDGE) / CELL)) if close else Vector2i(1, 0)
	if r != _range:
		var old := _range
		_range = r
		for t in near(): if t.cells[0] < old.x or t.cells[-1] > old.y: t.wake_up()
		_dirty = true
	var list := near()
	for t in list: if not awake.has(t) and t.step(dt): _dirty = true
	for t in awake.keys():
		if absf(t.x - view.get_center().x) > FAR + 240.0: t.settle()
		else: t.step(dt)
		_dirty = true
	_kick_dust()
	if not grains.is_empty():
		_step_grains(dt)
		_dirty = true
	_sag()
	if _deep:                            # 和 stream.gd 的 _wide_at 一样算，不然会和它挂着的架子差一个像素
		_deep.position.x = _lag(view.position.x - _deep_at[0], _deep_at[1])
		if _deep_at.size() > 2: _deep.position.y = _lag(view.position.y - _deep_at[2], _deep_at[3])
	if _dirty:
		_dirty = false
		if _deep: _deep.queue_redraw()
		_back.queue_redraw()
		_front.queue_redraw()
	stats.most = maxi(stats.most, list.size() + awake.size())
	stats.us.append(Time.get_ticks_usec() - t0)
	if stats.us.size() > 20000: stats.us = stats.us.slice(10000)

## 能绕圈的地图：整个节点站到离她近的那一头
func _shift() -> void:
	var ring: Dictionary = area.ring_at(player.position.x)
	if not ring.wrap or not ring.rect.has_point(_at): return
	var mid: float = _at.x + spec.rect[0] + spec.rect[2] / 2.0
	position.x = _at.x + roundf((player.position.x - mid) / ring.w) * ring.w

## 她在干什么
func _watch(dt: float) -> void:
	if _look != player.look:
		_look = player.look
		_tips = _look.has_signal("touched")
		if _tips and not _look.touched.is_connected(_tip): _look.touched.connect(_tip)
	_was = me.duplicate()
	var f: Vector2 = player.feet() - position
	me.x = f.x
	me.y = f.y
	me.vx = player.velocity.x
	me.vy = player.velocity.y
	me.ground = player.state == "ground"
	me.hidden = player.look.can_hide() and player.look.hide_state() != player.look.FREE
	# 传送、被警察拎着、爬梯子：不算碰
	me.here = not player.carried and player.state != "climb" and absf(f.x - _was.x) < 24.0 and absf(f.y - _was.y) < 40.0
	me.still = me.still + dt if absf(me.vx) < 4.0 and me.ground else 0.0
	hit = maxf(_was.vy, 0.0) if me.here and me.ground and not _was.ground else 0.0
	if hit < 60.0: hit = 0.0               # 下坡、台阶上的小腾空不算落地
	if hit > 0.0: noise(me.x, me.y, clampf(hit * 0.25, 20.0, 110.0), false)

## 身子现在碰着这一块吗：x 差多少以内，脚底在 top～bottom 之间
func on_me(x: float, half: float, top: float, bottom: float) -> bool:
	return me.here and absf(me.x - x) < half + HALF and me.y > top and me.y - 40.0 < bottom

# ---------------------------------------------------------------- 地面
## (x, y) 下面最近的那层地面。没有返回 INF。y 在地面下 7 像素以内也算（坡）
func floor_under(x: float, y: float) -> float:
	var i := roundi(x + position.x)
	var best := INF
	if i < 0 or i >= area._columns.size(): return best
	var wy := y + position.y - 7.0
	for c in area.column(i): if c.x >= wy and c.x < best and area.is_open(area.floor_paths[int(c.y)]): best = c.x
	return best - position.y

## (x, y) 这层地面，画出来的比路低几像素（台阶、瓦脊、石头），见 ground.gd
func dip_at(x: float, y: float) -> float:
	var i := roundi(x + position.x)
	if i < 0 or i >= area._columns.size(): return 0.0
	for c in area.column(i): if absf(c.x - y - position.y) < 1.5 and area.is_open(area.floor_paths[int(c.y)]): return GROUND.bump(area, int(c.y), i)
	return 0.0

func slope_at(x: float, y: float) -> float:
	var a := floor_under(x - 3.0, y - 4.0)
	var b := floor_under(x + 3.0, y - 4.0)
	return clampf((b - a) / 6.0, -2.0, 2.0) if a != INF and b != INF else 0.0

# ---------------------------------------------------------------- 风
## 往右为正，1 = 一阵大的。只看时间和 x，走远了不用记；阵风从左往右走，每秒 95 像素，所以草是一片接一片倒过去的
func wind(x: float) -> float:
	var u: float = main.clock - x / 95.0 + 50.0
	var k := floorf(u / 6.5)
	var h := absf(sin(k * 78.233 + 1.3)) * 43758.5
	h -= floorf(h)
	var at := (u - k * 6.5 - h * 3.0) / 3.2
	var gust := sin(at * PI) * sin(at * PI) * (0.55 + 0.45 * h) if at > 0.0 and at < 1.0 else 0.0
	return 0.13 * sin(u * 1.6 + x * 0.043) + 0.07 * sin(u * 2.9 + x * 0.11) + gust * (0.85 + 0.2 * sin(u * 8.0 + x * 0.2))

# ---------------------------------------------------------------- 响声
## loud = 传多远。鸟和虫会惊；ask = 警察也听得见
func noise(x: float, y: float, loud: float, ask := true) -> void:
	for t in near(): if t.has_method("hear"): t.hear(x, y, loud)
	if not ask: return
	stats.noises.append([Engine.get_physics_frames(), x, loud])
	if stats.noises.size() > 200: stats.noises = stats.noises.slice(100)
	var law: Node = main.people.law
	if law.has_method("noise"): law.noise(Vector2(x, y) + position, loud)

## 音量按离她多远小下去。同一种声音 0.06 秒里只出一次，免得一堆碎片叠成一声爆响
func sfx(s: Array, x: float, more := 0.0, pitch := 1.0, wait := 0.0) -> void:
	var now: float = main.clock + wait
	if now - float(_said.get(s[0], -9.0)) < 0.06: return
	_said[s[0]] = now
	stats.sounds += 1
	if _voices.is_empty(): return
	var path := "res://audio/sfx/%s.wav" % s[0]
	if not ResourceLoader.exists(path): return
	for v in _voices:
		if v.playing or v.has_meta("held"): continue
		v.stream = load(path)
		v.volume_db = float(s[1]) + more - clampf(absf(x - view.get_center().x) / 40.0, 0.0, 14.0)
		v.pitch_scale = pitch * rng.randf_range(0.92, 1.09)
		if wait <= 0.0: v.play()
		else:
			v.set_meta("held", true)
			get_tree().create_timer(wait).timeout.connect(func():
				if is_instance_valid(v):
					v.remove_meta("held")
					v.play())
		return

## 街上的小罐小缸小筐（表里写了 again）：同一件响过 again 秒内不再响；整条街一秒里最多响 STREET 声，多的只晃不出声
const STREET := 2
static var _street: Array[float] = []        # 最近一秒里响过的时候。每块地一个节点，这一份是共用的

func small(t: RefCounted, more: float) -> void:
	var now: float = main.clock
	_street = _street.filter(func(s: float) -> bool: return s <= now and now - s < 1.0)
	if _street.size() >= STREET or now >= t.said and now - t.said < float(t.rule.again): return
	t.said = now
	_street.append(now)
	sfx(t.rule.sound, t.x, more)

# ---------------------------------------------------------------- 尘土
## 脚下这段土的颜色：[亮, 中, 暗]
func soil(x: float) -> Array:
	var best: Array = spec.soil[0]
	for s in spec.soil: if absf(s[0] - x) < absf(best[0] - x): best = s
	return best.slice(1)

func grain(x: float, y: float, vx: float, vy: float, life: float, size: float, c: Color, heavy := 0.25, stop := INF) -> void:
	if grains.size() < GRAINS: grains.append([x, y, vx, vy, life, life, size, c, heavy, stop])      # stop = 掉到这个高度就没了

## 一团土：n 颗，往 dir 那边（0 = 两边），多快、多高
func puff(x: float, y: float, n: int, dir: float, speed: float, up: float, size := 2.0) -> void:
	if not spec.get("dust", true): return      # 石板街、木桥上没有土
	var cs := soil(x)
	var lean := slope_at(x, y)               # 顺着坡面走，不往土里钻
	for i in n:
		var side := dir if dir != 0.0 else (1.0 if i % 2 == 0 else -1.0)
		var k := rng.randf()
		var px := x + side * rng.randf_range(0.0, 5.0)
		grain(px, minf(floor_under(px, y - 4.0), y + 6.0) - rng.randf_range(0.0, 1.5), side * speed * lerpf(0.25, 1.0, k), side * speed * lerpf(0.25, 1.0, k) * lean * 1.15 - up * lerpf(1.0, 0.3, k) * rng.randf_range(0.5, 1.0),
			rng.randf_range(0.38, 0.85) * (0.75 + size * 0.14), size + rng.randf_range(-1.1, 1.3), _air(Color(cs[rng.randi() % 2])))

## 扬起来的土照着太阳，比地上的亮、比地上的淡
func _air(c: Color) -> Color: return c.lerp(HAZE, rng.randf_range(0.42, 0.66))

func _kick_dust() -> void:
	if not me.here: return
	if not me.ground: return
	if hit > 0.0: _land_dust(me.x, hit, 0.35 if _tips else 1.0)
	var was := absf(_was.vx)
	var now := absf(me.vx)
	if _was.ground and was < 12.0 and now >= 12.0: puff(me.x - signf(me.vx) * 8.0, me.y, 7, -signf(me.vx), 40.0, 24.0, 2.6)          # 起步：往后踢
	if _was.ground and now < was - 6.0 and was > 105.0 and Engine.get_physics_frames() % 2 == 0:                                     # 急停：往前冲
		puff(me.x + signf(_was.vx) * 12.0, me.y, 3, signf(_was.vx), was * 0.46, 18.0, 2.9)
	if _tips: return                                  # 有触手尖的，跑起来一步一步的土从 _tip 来
	_run_x += absf(me.x - _was.x)
	var steep := absf(slope_at(me.x, me.y)) > 0.4
	if _run_x > (13.0 if steep and now > 170.0 else 34.0):
		_run_x = 0.0
		puff(me.x - signf(me.vx) * 5.0, me.y, 2 if steep else 1, -signf(me.vx), 20.0 + now * 0.05, 12.0, 1.5)

func _land_dust(x: float, v: float, share: float) -> void:
	puff(x, me.y, maxi(1, roundi(clampf(v / 22.0, 4.0, 20.0) * share)), 0.0, 26.0 + v * 0.16, 8.0 + v * 0.07, 1.4 + v / 260.0)

## 触手尖落在 at（整颗星球的坐标），见 look_octo_new.gd 的 touched
func _tip(at: Vector2, what: String, power: float) -> void:
	if not is_inside_tree() or not me.here: return
	var p := at - position
	if not view.grow(EDGE).has_point(p): return
	var dir := -float(player.facing)
	match what:
		"step": if power > 0.2: puff(p.x, p.y, (2 if absf(me.vx) > 170.0 else 1) * (2 if absf(slope_at(me.x, me.y)) > 0.4 else 1), dir, 18.0 + absf(me.vx) * 0.12, 15.0, 1.9 + absf(me.vx) * 0.005)
		"push": puff(p.x, p.y, 4, 0.0, 34.0, 14.0, 2.4)
		"land": puff(p.x, p.y, 1 + roundi(power * 5.0), signf(p.x - me.x), 26.0 + power * 74.0, 10.0 + power * 30.0, 1.8 + power * 2.2)
		"slide": puff(p.x, p.y, 4, -dir, 56.0, 16.0, 2.8)
		"drag": puff(p.x, p.y, 1, dir, 14.0, 8.0, 1.3)
	for t in near(): if t.has_method("tap") and absf(t.x - p.x) < 12.0 and absf(t.y - p.y) < 14.0: t.tap(p.x, what, power)

func _step_grains(dt: float) -> void:
	for g in grains:
		g[4] -= dt
		g[3] += G * g[8] * dt
		if g[8] < 0.5:                       # 土：被空气拖住，慢慢往上飘一点
			g[2] -= g[2] * 4.0 * dt
			g[3] -= (g[3] * 5.0 + 58.0) * dt         # 热气托着，慢慢浮起来
			g[2] += wind(g[0]) * 30.0 * dt
		g[0] += g[2] * dt
		g[1] += g[3] * dt
		if g[8] < 0.5 and g[3] > 0.0:        # 坡到了头、上了平地，不再顺着原来的坡度往地里钻
			var f := floor_under(g[0], g[1])
			if g[1] > f:
				g[1] = f
				g[3] = 0.0
		if g[1] > g[9]:                      # 土渣、水点落地就没了
			g[4] = 0.0
	grains = grains.filter(func(g): return g[4] > 0.0)

# ---------------------------------------------------------------- 踩沉
## 踩着的木板往下沉了几像素：整只跟着往下。player 每帧自己重写 look.position.y，所以这里加一次就行
func _sag() -> void:
	if me.here and me.ground: player.look.position.y += sag_at(player.feet())

func sag_at(feet: Vector2) -> int:
	var f := feet - position
	for t in _cells.get(floori(f.x / CELL), []): if t.has_method("sag"):
		var s: int = t.sag(f)
		if s != 0: return s
	return 0

# ---------------------------------------------------------------- 画
## 正在滚、在飞、离开原位的东西脚下的影子：[[地面上那一点的世界坐标, 半宽, 离地多高, 坡], …]。air.gd 每帧来拿（新画面才有）。
## 没动过的不给，它们的影子画在地上了
func shades() -> Array:
	var out := []
	var all := awake.duplicate()         # 滚着的，格子里记的还是它原来的地方，所以两边都要看
	for t in near(): all[t] = true
	for t in all:
		var q: Array = t.shade_at()          # [x, y, 半宽]
		if q.is_empty(): continue
		if t.shade_was != q:                 # 停着的只量一次地面和坡度
			t.shade_was = q
			var g := floor_under(q[0], q[1])
			t.shade_strip = [] if g == INF or g - q[1] > 60.0 else [Vector2(roundf(q[0]), g + dip_at(q[0], g)), q[2], maxf(g - q[1], 0.0), slope_at(q[0], g)]
		var s: Array = t.shade_strip
		if not s.is_empty(): out.append([s[0] + position, s[1], s[2], s[3]])
	return out

func _draw_side(front: bool) -> void:
	paint(_front if front else _back, front)

static func _lag(d: float, speed: float) -> float:
	return d - floorf(d * speed + 0.5)

func _draw_deep() -> void:
	for t in near(): if t.d.has("deep"): t.paint(_deep)

func paint(on: Node2D, front: bool) -> void:
	for t in near(): if t.front == front and not t.gone and not t.d.has("deep"): t.paint(on)
	for t in awake: if t.front == front and not t.gone and (t.cells.is_empty() or t.cells[-1] < _range.x or t.cells[0] > _range.y): t.paint(on)
	if not front: return
	for g in grains:
		var r: float = g[4] / g[5]           # 还剩多少寿命：土先散开变大，最后三分之一再收小
		var s := maxf(1.0, roundf(g[6] * ((1.45 - 0.55 * r) * clampf(r * 3.0, 0.0, 1.0) if g[8] < 0.5 else 1.0)))
		var at := Vector2(roundf(g[0] - s / 2.0), roundf(g[1] - s))
		if s < 3.0: dot(on, Rect2(at, Vector2(s, s)), g[7])
		else:                                # 三像素以上切掉四个角，是一小团，不是方块
			dot(on, Rect2(at.x, at.y + 1.0, s, s - 2.0), g[7])
			dot(on, Rect2(at.x + 1.0, at.y, s - 2.0, 1.0), g[7])
			dot(on, Rect2(at.x + 1.0, at.y + s - 1.0, s - 2.0, 1.0), (g[7] as Color).darkened(0.13))

## 第 i 格放在 (x, y)：格子自己记着脚底中心在哪
func put(on: Node2D, pic: Dictionary, i: int, x: float, y: float, flip := false) -> void:
	var c: Array = pic.cells[i]          # [图里 x, y, 宽, 高, 脚底中心 x, 脚底 y]
	var ax: float = c[2] - c[4] if flip else c[4]
	blit(on, Rect2(c[0], c[1], c[2], c[3]), Vector2(roundf(x) - ax, roundf(y) - c[5]), flip)

func blit(on: Node2D, from: Rect2, at: Vector2, flip := false) -> void:
	if rec != null:
		rec.append(["pic", from, at, flip, on == _front])
		return
	on.draw_texture_rect_region(tex, Rect2(at, Vector2(-from.size.x if flip else from.size.x, from.size.y)), from)

func dot(on: Node2D, r: Rect2, c: Color) -> void:
	if rec != null: rec.append(["dot", r, c, false, on == _front])
	else: on.draw_rect(r, c)

func _exit_tree() -> void:
	for t in awake.keys(): t.settle()
	if _look and is_instance_valid(_look) and _tips and _look.touched.is_connected(_tip): _look.touched.disconnect(_tip)
