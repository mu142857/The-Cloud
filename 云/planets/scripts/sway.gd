extends Node2D
## 一件（或者一排）挂着的东西：布、席子、灯笼、鱼干。图只有一张零件图，怎么晃是现画的：一行一行往旁边挪整像素，挪得一样的几行并成一块画。
## 数是 tools/swing.py 出的（跨块的大图里的 hang），stream.gd 建它、每帧叫 blow()。
## 改 _shift()、_draw() 就要一起改 tools/swing.py 的 pose()，两边算的必须一样。风本身在 scripts/wind.gd。
## 人带起来的那一份只在这里（_feel()）：她从布跟前走过、碰到吊着的东西，或者从高处落在它头顶的梁上、棚顶上，它跟着荡几下自己停。和风加在一起。不用写数据，凡是和地面一起走的都有。

const WIND := preload("res://planets/scripts/wind.gd")
const BEAT := 0.1                    # 一拍。作者定的：动画永远 100 毫秒一格
const NODES := 6                     # 一件从上到下分几段算风，中间的行按比例取

var texture: Texture2D
var calm := 1.0                      # 摊主要收它了，先停住（stall_shift.gd），0 = 和没风时一样
var mask: Array[bool] = []           # 只画这几件，空的 = 都画（灯笼一只只点亮）
var spec := {}                       # {period 晃一个来回几秒, bits: [{kind, cell, at, hold, long, most, late, base, gust, period, kick, u, runs, tip}]}
# 人带一下：轻的（布）荡得开、停得快，重的（灯笼、轮子）慢而小
const HALF := 9.0                    # 她的身子半宽、多高，和 touch.gd 一样
const TALL := 40.0
const ROOF := 40.0                   # 落在它头顶多高以内算震到它
const WIDE := 60.0                   # 落脚的地方离它多远以内算
const KNIT := "res://planets/data/sway_knit.json"      # 哪几行一错开就断（斜着画的细绳只靠一个角碰着），tools/sway_knit.py 出的
const REST := 0.15                   # 荡到不足这么多像素就算停了
var _me: Node2D                      # player。最前面那层的不认她（没有 _me），那层的归 stream.gd 的 kick
var _clock := -1.0
var _air := 0.0                      # 上一帧往下掉多快，站着是 0
var _near := false
var _pull: Array[Vector2] = []       # 每件现在被带歪几像素、多快
var _on: Array[bool] = []            # 她正碰着这一件
var _tick := -1
var _weak := {}                      # 这张图里：第几件 → 哪几行要补
var _asked := false
static var _knits := {}
var _off: Array[PackedInt32Array] = []      # 每件每行往右挪几格；兜着的布：每一段往下鼓几格；杠：每列往下几格；拴在杠上的多一个，整件往下几格

## 风推到几成，-1～1 上下，scripts/wind.gd 算，和草、沙、她的大衣是同一阵。u = 秒 - x/95 + 50 - 这一件晚多少
## big = 另加一阵大的（最前面那层的布，数据里的 gust），0 就是平常的
static func wave(u: float, period: float, big := 0.0) -> float:
	return WIND.cloth(u, period, big)

## 画好了七格的（0 歪到最左，3 不歪，6 歪到最右）：现在该放第几格
static func cell(clock: float, x: float, late: float, still: float) -> int:
	return 3 + roundi(3.0 * clampf(wave(floorf(clock / BEAT + 0.00001) * BEAT - x / 95.0 + 50.0 - late, 1.8) * still, -1.0, 1.0))

## clock = 游戏的秒，still = 风还剩几成（飞碟快来了，布先停住）。shove = 她刚从底下跑过去，带了一下（-1～1），只有写了 kick 的那几件理它。挪的格数变了才重画
func blow(clock: float, still: float, shove := 0.0) -> void:
	_feel(clock)
	var tick := floori(clock / BEAT + 0.00001)
	if tick == _tick: return
	_tick = tick
	var new_: Array[PackedInt32Array] = []
	for n: int in spec.bits.size(): new_.append(_shift(spec.bits[n], tick * BEAT, still * calm, shove * calm, _pull[n].x * calm if n < _pull.size() else 0.0))
	if new_ == _off: return
	_off = new_
	queue_redraw()

## 只画哪几件
func only(m: Array[bool]) -> void:
	mask = m
	queue_redraw()

## 她碰着没有。一帧一次：没有东西在荡、她又不在跟前，只比一次框就走
func _feel(clock: float) -> void:
	var dt := clampf(clock - _clock, 0.0, 0.05)
	if not is_inside_tree(): return      # stream.gd 挂上树之前先叫一次，那时候还找不到她
	if _clock < 0.0:                     # 头一帧：认一下她
		var up := get_parent()
		while up != null and up.get("area") == null: up = up.get_parent()
		if up != null and float((get_meta("speed", Vector2.ONE) as Vector2).x) == 1.0: _me = up.get("area").main.player
		_pull.resize(spec.bits.size())
		_on.resize(spec.bits.size())
	_clock = clock
	if _me == null or dt == 0.0: return
	var f: Vector2 = _me.feet() - position
	var ground: bool = _me.state == "ground" and not _me.carried
	var hit := _air if ground else 0.0       # 这一帧刚落地，落得多快
	_air = maxf(_me.velocity.y, 0.0) if _me.state == "air" and not _me.carried else 0.0
	var close := _box().has_point(f)
	if not close and not _near: return
	_near = close
	for n: int in spec.bits.size():
		var b: Dictionary = spec.bits[n]
		var r := Rect2(b.at[0], b.at[1], b.cell[2], b.cell[3])
		var soft: bool = b.kind == "布" or b.kind == "草"
		var w := TAU / (float(b.get("period", spec.period)) * (0.55 if soft else 0.7))
		var most := clampf(float(b.long) * (0.14 if soft else 0.09), 1.5, 7.0 if soft else 5.0)
		var p: Vector2 = _pull[n]
		if hit > 120.0 and absf(f.x - clampf(f.x, r.position.x, r.end.x)) < WIDE and f.y <= r.position.y + 6.0 and f.y > r.position.y - ROOF:      # 落在它头顶
			var side := signf(r.get_center().x - f.x)
			p.y += (side if side != 0.0 else 1.0) * most * w * clampf(hit / 340.0, 0.35, 1.0) * 0.8
		var on: bool = not _me.carried and r.intersects(Rect2(f.x - HALF, f.y - TALL, HALF * 2.0, TALL)) and b.kind != "兜"
		var vx: float = _me.velocity.x
		if on and not _on[n] and absf(vx) > 15.0: p.y += signf(vx) * most * w * clampf(absf(vx) / 150.0, 0.4, 1.5)      # 走是 1，跑是 1.5
		_on[n] = on
		if p != Vector2.ZERO:
			p.y -= (w * w * p.x + 2.0 * (0.45 if _me.look.hide_state() != _me.look.FREE else 0.2 if soft else 0.11) * w * p.y) * dt      # 她变成东西了：快点停，别露馅
			p.x = clampf(p.x + p.y * dt, -most * 1.5, most * 1.5)
			if absf(p.x) < REST and absf(p.y) < REST * w: p = Vector2.ZERO
			else: _near = true               # 还在荡，她走了也接着算
		_pull[n] = p

## 她的脚在这一圈里才可能碰着哪一件
var _all := Rect2()
func _box() -> Rect2:
	if _all.size == Vector2.ZERO:
		for b: Dictionary in spec.bits:
			var r := Rect2(b.at[0], b.at[1], b.cell[2], b.cell[3])
			_all = r if _all.size == Vector2.ZERO else _all.merge(r)
		_all = _all.grow_individual(WIDE, ROOF, WIDE, TALL + 4.0)
	return _all

func _at(nodes: PackedFloat32Array, u: float) -> float:
	var i := mini(int(u * NODES), NODES - 1)
	return lerpf(nodes[i], nodes[i + 1], u * NODES - i)

func _shift(b: Dictionary, t: float, still: float, shove := 0.0, pull := 0.0) -> PackedInt32Array:
	var out := PackedInt32Array()
	var c: Array = b.cell
	var period := float(b.get("period", spec.period))      # 一件里长的慢、短的快，就各写各的
	var push := float(b.get("kick", 0.0)) * shove + pull
	var most: float = b.most
	var big := float(b.get("gust", 0.0))
	var belly: bool = b.kind == "兜"
	var soft: bool = b.kind == "布"
	var grass: bool = b.kind == "草"                          # 根在下面（hold 那一行），越往上晃得越多
	var x: float = position.x + float(b.at[0]) + (-float(b.u[0]) / float(b.u[1]) if belly else float(c[2]) / 2.0)      # 兜着的布按两头拴着的左边那头算：两张接着的头顶篷是同一个数，缝才接得上
	var u := t - x / 95.0 + 50.0
	var lag := period * (0.18 if belly else 0.16 if soft or grass else 0.0)      # 布从上到下、从左到右慢半拍
	var nodes := PackedFloat32Array()
	for i in NODES + 1: nodes.append(wave(u - float(b.late) - lag * i / NODES, period, big) * still)
	if belly:
		for r: Array in b.runs:
			var w := clampf(float(b.u[0]) + float(b.u[1]) * (r[0] + r[1] / 2.0), 0.0, 1.0)
			out.append(int(pow(sin(PI * w), 0.7) * (most * (0.5 + 0.5 * clampf(_at(nodes, w), -1.0, 1.0)) + absf(pull)) + 0.5))      # 有人落在上头：往下兜一下
		return out
	# 秤：杠绕着支点两头上下，拴在杠上的跟着自己那一点上下，不跟着歪。tip = [支点 x, 臂长, 两头最多几格, 拴在哪个 x, 她走过带几格]
	var tip := 0.0
	var q: Array = b.get("tip", [])
	if not q.is_empty(): tip = (float(q[2]) * wave(t - (position.x + float(q[0])) / 95.0 + 50.0, float(spec.period), big) * still + float(q[4]) * shove) / float(q[1])
	if b.kind == "杠":
		for i in int(c[2]): out.append(floori(tip * (float(b.at[0]) + i + 0.5 - float(q[0])) + 0.5))
		return out
	var base: float = float(b.base) * wave(u, period, big) * still if b.has("base") else 0.0      # 跟着横杆的那一份
	var long := maxf(float(b.long), 1.0)
	for j in int(c[3]):
		var w := clampf((float(b.hold) - j if grass else j - float(b.hold)) / long, 0.0, 1.0)
		out.append(floori(base + (most * _at(nodes, w) + push) * (pow(w, 1.3) if soft else pow(w, 1.7) if grass else sin(PI * w) if b.kind == "弦" else w) + 0.5))      # 弦：绷着的线，两头不动，当中鼓
	if not q.is_empty(): out.append(floori(tip * (float(q[3]) + 0.5 - float(q[0])) + 0.5))      # 最后多一个：整件往下几格。和杠上拴着的那一列是同一个数
	return out

## 这张图里哪几件、哪几行一错开就断：第几件 → {行: true}。vines.gd 也用
static func weak_rows(path: String) -> Dictionary:
	if _knits.is_empty(): _knits = JSON.parse_string(FileAccess.get_file_as_string(KNIT))
	var book: Dictionary = _knits.get(path, {})
	var out := {}
	for n: String in book:
		out[int(n)] = {}
		for j in book[n]: out[int(n)][int(j)] = true
	return out

func _draw() -> void:
	if texture == null: return
	if not _asked:
		_asked = true
		_weak = weak_rows(texture.resource_path)
	for n in _off.size():
		if n < mask.size() and not mask[n]: continue
		var b: Dictionary = spec.bits[n]
		var off := _off[n]
		var c := Vector2(b.cell[0], b.cell[1])
		var at := Vector2(b.at[0], b.at[1])
		var i := 0
		if b.kind == "兜":
			var runs: Array = b.runs
			while i < runs.size():
				var r: Array = runs[i]
				var wide := int(r[1])
				var j := i + 1
				while j < runs.size() and off[j] == off[i] and runs[j][2] == r[2] and runs[j][3] == r[3] and int(runs[j][0]) == int(r[0]) + wide:      # 挨着的几段一模一样就并成一块
					wide += int(runs[j][1])
					j += 1
				var from := Rect2(c + Vector2(r[0], r[2]), Vector2(wide, r[3] - r[2] + 1))
				draw_texture_rect_region(texture, Rect2(at + Vector2(r[0], r[2]), from.size + Vector2(0, off[i])), from)
				i = j
			continue
		if b.kind == "杠":                 # 一列一列往下挪，挪得一样的几列并成一块
			while i < off.size():
				var j := i + 1
				while j < off.size() and off[j] == off[i]: j += 1
				draw_texture_rect_region(texture, Rect2(at + Vector2(i, off[i]), Vector2(j - i, b.cell[3])), Rect2(c + Vector2(i, 0), Vector2(j - i, b.cell[3])))
				i = j
			continue
		var rows := int(b.cell[3])
		var weak: Dictionary = _weak.get(n, {})
		if off.size() > rows: at.y += off[rows]
		while i < rows:
			var j := i + 1
			while j < rows and off[j] == off[i]: j += 1
			if j < rows and weak.has(j - 1):        # 下一行和这一行错开了会断：下一行先在这一行的位置上多画一道，接住
				for k in range(off[i], off[j], signi(off[j] - off[i])): draw_texture_rect_region(texture, Rect2(at + Vector2(k, j), Vector2(b.cell[2], 1)), Rect2(c + Vector2(0, j), Vector2(b.cell[2], 1)))
			draw_texture_rect_region(texture, Rect2(at + Vector2(off[i], i), Vector2(b.cell[2], j - i)), Rect2(c + Vector2(0, i), Vector2(b.cell[2], j - i)))
			i = j
