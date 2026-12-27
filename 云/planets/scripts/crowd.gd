extends Node2D
## 街上的路人和守摊的：只是背景，不看她、不挡路、不抓人，也不进存档。哪一段多密写在一份数据里
## （大地图 json 的 crowd 列着文件名，现在是 data/maps/sand_ji.json，tools/jishi_build.py 生成）。
##   block   坐标从哪一块的左上角算
##   flow    [{id, line 脚下的地, a, b 从哪到哪, crowd: {哪一段: 0 没人 / 1 零星 / 2 不断 / 3 挤 / 4 要侧身}, way}]
##   keepers [{shop, x, y, when 哪几段, facing, house 站在哪栋房子前面, look 指定长相 = 图的号 sand_crowd_XX（不写就按摊名算）}]
##   houses  [{id, x0, x1, y}]：站在房子前面的人，她进了屋就跟着前墙一起淡
##           clear [[从, 到]]：这一段不站人（前头有东西挡着脸），走过去可以
##           gate {a, b, ahead, crowd, way, line, look}：赶集路的活板立着的时候换成这些；look = 板子落了走过去，头几个从这儿起站住回头看一眼
##           empty {哪一段: [x]}：排好以后，站在 x 附近的那个不要了，别人不挪
##           ahead x：这一段被截短的时候（大秤挡着），最前头单独站一个，朝右，轮到他过秤
## 站着的人让开的地方：警察、摊主、有名字的人，还有梯口和能按的地方（见 _busy_spots）
## 每个人都是「现在第几秒」的函数：站着的一直站着，走动的在两处之间来回，到了站一会儿再回头。所以走远了不用记，回来接得上。
## 只画镜头里的那些，一人一张 Sprite2D，用完放回去接着用。新图自己已经压暗，不再往土色里混（混多少还是 air.gd 的 HAZE 管）。
## 三五个一堆，一堆里隔 46 以上，堆和堆中间空着，一个空档最多一个人来回走（KNOT）。
## 一屏里没有两个长得一样的，模样差不多的也算（_unlike、KIN）；守摊的一整天都是同一个。
## 随机数是自己算的（_die），tools/crowd_spots.py 照抄了一份给拼图用：这里的 reset、_now 改了，那边要跟着改。

const WHO := 18                                   # sand_crowd_01 … 18
const DING := 7                                   # sand_crowd_08 是顶姐，有名字的人，路人里不许再冒出一个
const KIN := [0, 1, 2, 1, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 0, 12, 16, 17]      # 每个号像谁：01 和 15 都是石摞，02 和 04、13 和 16 站在一起太像。写组里头一个的下标，换了图跟着改
const APART := 46.0                               # 站着的两个人最少隔多远：新图最宽的有 46
const KNOT := [[], [1, 3, 48, 58, 320, 470], [3, 4, 47, 57, 230, 330], [4, 5, 46, 54, 108, 136], [5, 5, 46, 49, 92, 104]]       # 每一档：一堆几个（少、多），堆里隔多远（近、远），堆和堆隔多远（近、远）
const SCREEN := Vector2(520, 330)                 # 两个人隔开这么远，就不会一起在镜头里
const EDGE := 60.0
const YIELD := [40.0, 30.0, 12.0, 3.0]             # 鹅小跑过来（goose_home.gd）：离多近开始让，过去多远走回来，迎着它挪几像素，往墙根退几像素
const LOOKERS := 3                                # 活板落了，头几个走过去会回头看残骸
const LOOK_SEC := 2.2
const HAZE := "shader_type canvas_item;
uniform float k = .0;
void fragment() { COLOR.rgb = mix(COLOR.rgb, vec3(.80, .69, .57), k); }"

var area: Node2D
var at := Vector2.ZERO
var spec := {}
const RESIDENT := preload("res://planets/scripts/resident.gd")

var people: Array[Dictionary] = []                # {who, x0, x1, line, facing, t0 错开几秒, act, home}
var _shut := false                                # 赶集路的活板立着，人过不去
var shown := 0                                    # 这一帧画了几个
var tick_us: Array = []
var over := {}                                    # 哪一段换成多密、从哪到哪：{flow 的 id: {crowd: [早, 午, 下午, 傍晚], a, b}}。大秤（big_scale.gd）写，写完叫 reset()
var _pool: Array[Sprite2D] = []
var _part := ""                                   # 现在站着的是哪一段的人
var _clock := 0.0
var _tense := false                                # 飞碟还压着
var _bold := {}                                   # 它刚走，头一个探头的是谁
var _seed := 1
var _named: Array[int] = []                        # 这会儿正当着有名字的人站在街上的那几张脸（world.json 写了 only 的，现在只有小果壳），路人里不抽
var goose := Vector2.INF                          # 正小跑的那只鹅脚在哪（世界坐标），goose_home.gd 每个物理帧写；没在跑是 INF
var goose_way := 1.0
static var _sheets := []

func build(a: Node2D, path: String) -> void:
	area = a
	spec = JSON.parse_string(FileAccess.get_file_as_string(path))
	name = "Crowd"
	for b in area.book.blocks: if b.id == spec.block: at = b.rect.position
	position = at
	z_index = area.chen_z - int(area.town.Z.player) + int(area.town.Z.out_folk) - 1
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = HAZE
	material = m
	if _sheets.is_empty():
		for i in WHO:
			var f := "res://planets/art/patrol/sand_crowd_%02d/sand_crowd_%02d" % [i + 1, i + 1]
			_sheets.append({"who": "sand_crowd_%02d" % [i + 1], "tex": load(f + ".png"), "book": JSON.parse_string(FileAccess.get_file_as_string(f + ".json"))})
	reset()

## 排这一段的人。同一段每次排出来都一样
func reset() -> void:
	people.clear()
	var part: String = area.main.part
	_part = part
	var keep_off := _busy_spots(part)
	for f in spec.flow: for q in f.get("clear", []): keep_off.append(Vector3((q[0] + q[1]) / 2.0, _y(f.line, (q[0] + q[1]) / 2.0), (q[1] - q[0]) / 2.0))
	var mine := []                                  # 已经站了人的地方，[x, y]
	var keepers: Array[Dictionary] = []
	var all := []                                   # 全部守摊的，这会儿不在的也算：早上晚上才是同一个
	for s: Dictionary in area.main.world.planets.get(area.main.planet_of.get(area.id, ""), {}).get("residents", []):          # 守摊的一整天一张脸，所以不管这会儿他在不在，离他一屏以内的都不用他的脸
		if s.has("only"): for b in area.book.blocks: if b.id == s.area:
			var spot: Vector2 = b.rect.position + Vector2(s.at, s.y) - at
			all.append({"who": int(str(s.who).trim_prefix("sand_crowd_")) - 1, "x0": spot.x, "x1": spot.x, "line": [[spot.x, spot.y]]})
	for k in spec.keepers:
		var no := _num(k.shop)
		var who := int(k.look) - 1 if k.has("look") else _unlike({"who": no, "x0": k.x, "x1": k.x, "line": [[k.x, k.y]]}, all)
		all.append({"who": who, "x0": k.x, "x1": k.x, "line": [[k.x, k.y]]})
		if not part in k.when: continue
		keepers.append({"who": who, "x0": k.x, "x1": k.x, "line": [[k.x, k.y]], "facing": int(k.facing), "t0": float(no % 50), "halt": 0.3 + (no % 10) * 0.065, "act": "haggle", "home": k.get("house", "")})
		mine.append([float(k.x), float(k.y)])
	var less: Dictionary = area.main.day.book()["隔天少人"] if area.main.flag("other_day") else {}      # 说书的不在茶馆那天（day.gd）
	for n in spec.flow.size():
		var f: Dictionary = spec.flow[n]
		if _shut and f.has("gate"): f = f.merged(f.gate, true)
		var level := int(f.crowd[part])
		if over.has(f.id):
			level = int(over[f.id].crowd[["morning", "noon", "afternoon", "evening"].find(part)])
			f = f.merged(over[f.id], true)
		if less.has(f.id): level = int(less[f.id].get(part, level))
		if level == 0: continue
		_seed = _num("%s%s%d" % [f.id, part, n])
		for i in 3: _die()
		var k: Array = KNOT[level]
		var x: float = f.a + _die() * minf(k[4] * .6, (f.b - f.a) * .4)
		var owed := 0.0                              # 上一个空档没人走，这一堆的头一个往回走这么远
		while x < f.b:
			var many := int(k[0]) + int(_die() * (k[1] - k[0] + 1))
			var gap: float = k[4] + _die() * (k[5] - k[4])
			var knot: Array[Dictionary] = []
			for i in many:
				while x < f.b and _taken(keep_off, mine, x, _y(f.line, x)): x += 4.0
				if x >= f.b: break
				var who := int(_die() * (WHO - 1))
				var y := _y(f.line, x)
				var right := _die() < (.8 if f.way == "往右" else .75 if i * 2 < many else .25)       # 一堆人脸朝里，像在说话；排队的都朝前
				knot.append({"id": f.id, "who": who, "x0": x, "x1": x, "line": f.line, "facing": 1 if right else -1, "t0": _die() * 60.0, "halt": 0.3 + _die() * 0.65, "act": "haggle" if _die() < .45 else "idle", "home": _home(x, y)})
				mine.append([x, y])
				x += k[2] + _die() * (k[3] - k[2])
			if knot.is_empty(): break
			people.append_array(knot)
			if owed > 0.0: _stroll(knot[0], -owed, f, keep_off, mine)
			owed = 0.0
			var far := minf(APART + _die() * 154.0, gap - APART)
			var to_right := _die() < .5
			if f.way != "坐着" and _die() < .9:
				if to_right: _stroll(knot[-1], far, f, keep_off, mine)
				else: owed = far
			x = knot[-1].x0 + gap
		for gone in f.get("empty", {}).get(part, []):
			for i in range(people.size() - 1, -1, -1): if people[i].id == f.id and people[i].line == f.line and absf(people[i].x0 - gone) < 10.0: people.remove_at(i)
		if f.has("ahead") and f.b < float(f.ahead): people.append({"id": f.id, "who": _num(f.id), "x0": float(f.ahead), "x1": float(f.ahead), "line": f.line, "facing": 1, "t0": 0.0, "halt": 0.3, "act": "haggle", "home": "", "ahead": true})
	var done := keepers.duplicate()
	_named = _faces(part)
	for p in people:
		p.who = _unlike(p, done)
		done.append(p)
	_sort_out(done)
	_named.clear()
	people.append_array(keepers)

## 天自己往下走的时候（day.gd）：看得见的旧人（old）接着待着，出了镜头再走；新来的（wait）等他那块地方出了镜头再上。返回还有没有没换的
func turn_over() -> bool:
	if _part != area.main.part:
		var old := people.filter(func(p): return not p.has("wait") and _seen(p))
		reset()
		for p in people: p["wait"] = true
		for p in old: p["old"] = true
		people.append_array(old)
	var left := false
	for p in people.duplicate():
		if not p.has("old") and not p.has("wait"): continue
		if _seen(p): left = true
		elif p.has("old"): people.erase(p)
		else: p.erase("wait")
	return left

func _seen(p: Dictionary) -> bool:
	var x0 := minf(p.x0, p.x1)
	var x1 := maxf(p.x0, p.x1)
	if p.has("go") and _clock >= p.go.t:               # 正往集市里走的
		x0 = _leaving(p).x
		x1 = x0
		if x0 >= p.go.end: return false
	var y := _y(p.go.line if p.has("go") else p.line, x0)
	return area.main.day.sees(Rect2(at.x + x0 - 24.0, at.y + minf(y, _y(p.line, x1)) - 60.0, x1 - x0 + 48.0, absf(y - _y(p.line, x1)) + 64.0))

## 这个人在 x0 和 x0 + far 之间来回走。那头站了人、出了这一段，就不走
func _stroll(p: Dictionary, far: float, f: Dictionary, keep_off: Array, mine: Array) -> void:
	var x: float = p.x0 + far
	if p.x1 != p.x0 or absf(far) < APART or x < f.a or x > f.b or _taken(keep_off, mine, x, _y(f.line, x)): return
	p.x1 = x
	mine.append([x, _y(f.line, x)])

func _taken(keep_off: Array, mine: Array, x: float, y: float) -> bool:
	return keep_off.any(func(q): return absf(q.x - x) < q.z and absf(q.y - y) < 30.0) or mine.any(func(q): return absf(q[0] - x) < APART and absf(q[1] - y) < 30.0)

## 他长什么样：先要抽中的那种，done 里有同一组的、又会一起进镜头，就换一种。都占了，挑离得最远的；一模一样的比只是像的更要躲开
func _unlike(p: Dictionary, done: Array) -> int:
	var best := 0
	var most := -9.0
	for i in WHO - 1:
		var who := _pick(int(p.who) % (WHO - 1) + i * 7)
		if who in _named: continue
		var far := _far(who, p, done)
		if far > most:
			most = far
			best = who
		if far >= 1.0: break
	return best

## 他要是长成 who，离最近的一个像他的隔几个屏。一模一样的扣 1
func _far(who: int, p: Dictionary, all: Array) -> float:
	var far := 9.0
	for q in all:
		if is_same(p, q) or KIN[q.who] != KIN[who]: continue
		var d := _apart(p, q)
		far = minf(far, d - 1.0 if q.who == who and d < 1.0 else d)
	return far

## 挨个挑完，还有像的两个同屏：先自己换；换不开，就占一张只有一个人挡着的脸，请那个人换别的。守摊的不动。走两遍
func _sort_out(all: Array) -> void:
	for n in 2:
		for p in all:
			var now := _far(p.who, p, all)
			if not p.has("id") or now >= 1.0: continue
			var who := _unlike(p, all)
			if _far(who, p, all) > now: p.who = who
			else: _trade(p, all)

func _trade(p: Dictionary, all: Array) -> void:
	var was: int = p.who
	var most := _far(was, p, all)
	var best := []                                   # 换不干净就挑隔得最远的：[他换成谁, 哪个人, 那个人换成谁]
	for i in WHO - 1:
		var who := _pick(i)
		if who in _named or who == was: continue
		var by := all.filter(func(q): return not is_same(p, q) and KIN[q.who] == KIN[who] and _apart(p, q) < 1.0)
		if by.size() != 1 or not by[0].has("id"): continue
		var his: int = by[0].who
		p.who = who
		by[0].who = _unlike(by[0], all)
		var far := minf(_far(by[0].who, by[0], all), _far(who, p, all))
		if far > most:
			most = far
			best = [who, by[0], by[0].who]
		by[0].who = his
		p.who = was
		if most >= 1.0: break
	if best.is_empty(): return
	p.who = best[0]
	best[1].who = best[2]

## 用路人的脸、又有名字的（world.json 写了 only），这一段在街上的是哪几张脸
func _faces(part: String) -> Array[int]:
	var out: Array[int] = []
	var planet: Dictionary = area.main.world.planets.get(area.main.planet_of.get(area.id, ""), {})
	for s: Dictionary in planet.get("residents", []):
		if s.has("only") and part in s.get("when", [part]) and (not s.has("if") or area.main.flag(s["if"])) and not (s.has("unless") and area.main.flag(s["unless"])):
			if _close(s): out.append(int(str(s.who).trim_prefix("sand_crowd_")) - 1)
	return out

## 他站的地方和路人会不会一起进镜头。在凉沟、碎瓦坡那么远的，集市里照样能用他那张脸
func _close(s: Dictionary) -> bool:
	for b in area.book.blocks:
		if b.id != s.area: continue
		var spot: Vector2 = b.rect.position + Vector2(s.at, s.y) - at
		var one := {"x0": spot.x, "x1": float(s.get("to", s.at)) - float(s.at) + spot.x, "line": [[spot.x, spot.y]]}
		return spec.flow.any(func(f): return _apart(one, {"x0": f.a, "x1": f.b, "line": f.line}) < 1.0)
	return false

## 两个人最近的时候隔几个屏，1 以上就不会同时看见
func _apart(p: Dictionary, q: Dictionary) -> float:
	var dx := maxf(minf(p.x0, p.x1) - maxf(q.x0, q.x1), minf(q.x0, q.x1) - maxf(p.x0, p.x1))
	return maxf(dx / SCREEN.x, absf(_y(p.line, p.x0) - _y(q.line, q.x0)) / SCREEN.y)

func _pick(n: int) -> int:
	n %= WHO - 1
	return n + 1 if n >= DING else n

func _num(s: String) -> int:
	var h := 7
	for b in s.to_utf8_buffer(): h = (h * 31 + b) % 2147483647
	return maxi(h, 1)

## 0 到 1 之间的下一个随机数
func _die() -> float:
	_seed = _seed * 48271 % 2147483647
	return _seed / 2147483647.0

## 站着的人不站在这些地方：警察站岗的跟前、她和摊主说话的地方、有名字的人站的地方。x, y, 让开多远
func _busy_spots(part: String) -> Array:
	var out := []
	var planet: Dictionary = area.main.world.planets.get(area.main.planet_of.get(area.id, ""), {})
	var spot := func(s: Dictionary, x: float, y: float, d: float):
		for b in area.book.blocks: if b.id == s.area: out.append(Vector3(b.rect.position.x + x - at.x, b.rect.position.y + y - at.y, d))
	for s in planet.get("residents", []): if area.main.day.part_in(str(s.area)) in s.get("when", [area.main.day.part_in(str(s.area))]): spot.call(s, s.at, s.y, 40.0)
	var law: Dictionary = planet.get("police", {})
	for o in law.get("officers", []): for s in o.posts: if part in s.when and s.act != "walk": spot.call(s, s.at, s.y, 46.0)
	for s in law.get("stalls", []): spot.call(s, s.stand, s.y, 26.0)
	var open := func(n: String, dx: float): out.append(Vector3(area.book.nodes[n][0] + dx - at.x, area.book.nodes[n][1] - at.y, 22.0))
	for l in area.book.paths: if l.get("kind", "") == "ladder": for end in ["a", "b"]: open.call(str(l[end]), 0.0)      # 梯口、活板上不站人
	for a in area.book.get("actions", []): open.call(str(a.at), float(a.get("dx", 0.0)))
	return out

func _home(x: float, y: float) -> String:
	for h in spec.houses: if x > h.x0 - 12 and x < h.x1 + 12 and absf(y - h.y) < 14.0: return h.id
	return ""

## 走动的人从房子前面过，她正在里头：走进这一段慢慢淡掉，走出去慢慢回来，不会到了边上一下子没了
func _past(x: float, y: float) -> float:
	var a := 1.0
	for h in spec.houses:
		if absf(y - h.y) >= 14.0 or not area.town.houses.has(h.id): continue
		a = minf(a, 1.0 - smoothstep(0.0, 1.0, area.town.houses[h.id].hush) * smoothstep(0.0, 24.0, minf(x - h.x0 + 24.0, h.x1 + 24.0 - x)))
	return a

static func _y(line: Array, x: float) -> float:
	if x <= line[0][0]: return line[0][1]
	for i in range(1, line.size()):
		if x <= line[i][0]: return lerpf(line[i - 1][1], line[i][1], (x - line[i - 1][0]) / maxf(line[i][0] - line[i - 1][0], 0.001))
	return line[-1][1]

## 这里现在有多挤（0～4）。给以后「躲在人堆里」用，现在没有人问
func density(pos: Vector2) -> int:
	var p := pos - at
	var most := 0
	for f in spec.flow: if p.x > f.a and p.x < f.b and absf(_y(f.line, p.x) - p.y) < 30.0: most = maxi(most, int(f.crowd[area.main.part]))
	return most

func _process(dt: float) -> void:
	var t := Time.get_ticks_usec()
	_clock += dt
	_watch_gate()
	var view := Rect2(area.origin - at, Vector2(480, 270)).grow(EDGE)
	var n := 0
	var hush: float = area.main.air.hush if area.main.air else 0.0
	if _tense and hush < 0.6: _bold = _nearest()
	if hush >= 0.6: _bold = {}
	_tense = hush >= 0.6
	for p in people:
		if p.has("wait"): continue
		if hush > 0.0 or p.has("quiet"): _ease(p, hush, dt)
		if p.get("quiet", 0.0) > p.halt: p.t0 -= dt  # 飞碟来了：一个接一个停在原地，它走了接着做刚才的
		var off: bool = p.has("go") and _clock >= p.go.t
		if off and not p.go.has("on"):               # 轮到他走了：正迈着步的先把脚并上，从他这会儿站的地方起步
			off = not _mid(p)
			if off: p.go.merge({"on": true, "t": _clock, "x": _now(p).x}, true)
		if not off and (maxf(p.x0, p.x1) < view.position.x or minf(p.x0, p.x1) > view.end.x): continue
		var a := _leaving(p) if off else _now(p)
		if p.get("peek", 9.0) < RESIDENT.PEEK: a.facing = RESIDENT.glance_way(p.peek, area.main.people.law.gone_way)
		if a.x < view.position.x or a.x > view.end.x: continue
		var y := roundf(_y(p.go.line if off else p.line, a.x))
		if not off and p.x0 == p.x1 and p.has("id") and (p.has("aside") or goose != Vector2.INF): y -= _aside(p, a, y, dt)
		if y < view.position.y or y > view.end.y + 10.0: continue
		if n == _pool.size(): _add_sprite()
		var s := _pool[n]
		n += 1
		var b: Dictionary = _sheets[p.who].book
		if s.texture != _sheets[p.who].tex: s.texture = _sheets[p.who].tex
		var w := int(b.frame[0])
		var h := int(b.frame[1])
		s.region_rect = Rect2(int(a.frame) % int(b.cols) * w, int(a.frame) / int(b.cols) * h, w, h)
		s.flip_h = a.facing < 0
		var low := Vector2.ZERO                     # 踩在木廊、挂铺上的跟着板子动
		for hung: Node2D in area.hangs: if hung.busy: low += Vector2(hung.passer(s, at + Vector2(a.x, y), dt))
		s.position = low + Vector2(roundf(a.x) - (w - 1 - int(b.anchor[0]) if a.facing < 0 else int(b.anchor[0])), y - int(b.anchor[1]))
		s.modulate.a = 1.0
		if off: s.modulate.a = _past(a.x, y) * a.fade
		elif p.x1 != p.x0: s.modulate.a = _past(a.x, y)
		elif area.town.houses.has(str(p.home)): s.modulate.a = 1.0 - smoothstep(0.0, 1.0, area.town.houses[str(p.home)].hush)
		s.visible = s.modulate.a > 0.0
	for i in range(n, _pool.size()): _pool[i].visible = false
	shown = n
	tick_us.append(Time.get_ticks_usec() - t)
	if tick_us.size() > 6000: tick_us = tick_us.slice(3000)

## 站着的给鹅让半步：迎着它走开十来像素，两下错得快，不叠在一起走；它过去了再走回来，照原来的脸朝哪边站好。返回往墙根退了几像素
func _aside(p: Dictionary, a: Dictionary, y: float, dt: float) -> float:
	var q: Array = p.get("aside", [0.0, 0.0])        # [挪开几像素（带正负）, 走了几秒]
	var gone: float = (goose.x - at.x - a.x) * goose_way if goose != Vector2.INF and absf(goose.y - at.y - y) < 20.0 else INF      # 鹅过去多远，负的是还没到
	var want: float = -goose_way * YIELD[2] if gone > -YIELD[0] and gone < YIELD[1] else 0.0
	var b: Dictionary = _sheets[p.who].book
	if p.get("quiet", 0.0) > 0.0 and (q[1] == 0.0 or not RESIDENT.LOOK.mid(_sheets[p.who].who, "walk", b.anims.walk.frames.size(), RESIDENT.LOOK.foot(_sheets[p.who].who, "walk", b.anims.walk.frames.size(), q[1]))): want = q[0]      # 飞碟来了，两脚并上，站在哪儿就缩在哪儿
	if q[0] != want:
		a.facing = 1 if want > q[0] else -1
		q[0] = move_toward(q[0], want, YIELD[2] / RESIDENT.LOOK.stride(_sheets[p.who].who, "walk", b.anims.walk.frames.size(), YIELD[2] / float(b.walk)) * dt)
		a.frame = _foot(p, q[1])
		q[1] += dt
	else: q[1] = 0.0
	if q[0] == 0.0 and want == 0.0: p.erase("aside")
	else: p["aside"] = q
	a.x += q[0]
	return roundf(absf(q[0]) / YIELD[2] * YIELD[3])

## 他自己觉得多紧（quiet）：飞碟来的时候跟着 hush 走；它走了，离她近的先松，远的后松，差零点几秒，松的时候也经过缩到一半那格
func _ease(p: Dictionary, hush: float, dt: float) -> void:
	var q: float = p.get("quiet", 0.0)
	var bold: bool = is_same(p, _bold)
	if hush >= 0.6 or hush > p.halt and not bold:
		if q <= p.halt and _mid(p): return                       # 正迈着步：先把脚并上，最多再走三格
		p.erase("peek")
		p["quiet"] = maxf(q, minf(hush, maxf(q, p.halt + 0.001) + _deep(p) * 0.5 * dt / 0.1))      # 灯来得再快，缩到一半那格也停够 0.1 秒
		p.erase("lag")
	elif q <= p.halt: p.erase("quiet")
	elif not p.has("lag"):
		var x: float = _now(p).x
		p["lag"] = RESIDENT.late((at + Vector2(x, _y(p.line, x))).distance_to(area.main.player.position), int(p.halt * 1000.0)) + (0.0 if _bold.is_empty() else RESIDENT.PEEK)
		if bold:
			p.lag = 0.0
			p["peek"] = 0.0
	elif p.lag > 0.0: p.lag -= dt
	elif p.get("peek", 9.0) < RESIDENT.PEEK:                    # 抬到一半，两边各看一眼
		p.peek += dt
		p.quiet = minf(q, p.halt + _deep(p) * 0.3)              # 不到一半，正好是半蹲那格
	else:
		p.erase("peek")
		var mid := _deep(p) * 0.5
		p.quiet = minf(q, p.halt + mid) - mid * dt / 0.15

## 缩着的里头离主角最近的一个。太远的看不见，不算
func _nearest() -> Dictionary:
	var best := {}
	var far := 260.0
	for p in people:
		if p.has("wait") or p.has("go") or p.get("quiet", 0.0) <= p.halt or not _sheets[p.who].book.anims.has("bow"): continue
		var x: float = _now(p).x
		var d: float = (at + Vector2(x, _y(p.line, x))).distance_to(area.main.player.position)
		if d < far:
			far = d
			best = p
	return best

## 从开始缩到缩好，hush 走多少
static func _deep(p: Dictionary) -> float: return minf(0.12, (1.0 - p.halt) * 0.8)

## 赶集路的活板（tether.gd）：立着就把人排到桥西头，落平了一个一个过去。图没齐、旧存档，它都不拦，这里就照平常
func _watch_gate() -> void:
	var law: Node = area.main.people.law if area.main.people != null else null
	var t: Variant = law.tether if law != null else null
	var on: bool = is_instance_valid(t) and t.get_parent() == area and not t._open
	if on == _shut: return
	_shut = on
	if on: reset()
	elif is_instance_valid(t) and t.gone:
		for f in spec.flow: if f.has("gate"): leave(f.id, "西岸排队", 2.0, 1.1, float(f.gate.look), float(f.gate.first))
	else: reset()

## 路通了：id 这一段的人过 wait 秒开始，前头的先走，一个接一个往 to 那一段走过去，走到头混进人堆里
## each：隔几秒走一个，不写就按离得多远。look：头几个走到这儿站住，回头看一眼。first：排头那个等天亮回来、探完头（1.5 秒），快一倍走到这儿就回头
func leave(id: String, to: String, wait: float, each: float = 0.0, look: float = INF, first: float = INF) -> void:
	var line := []
	var end := -INF
	for f in spec.flow:
		if f.id != id and f.id != to: continue
		if f.id == id and f.has("gate"): f = f.merged(f.gate, true)
		if over.has(f.id): f = f.merged(over[f.id], true)
		line += f.line
		end = maxf(end, f.b)
	line.sort_custom(func(p, q): return p[0] < q[0])
	var r := RandomNumberGenerator.new()
	r.seed = hash(id)
	var row := people.filter(func(p): return p.get("id", "") == id)
	row.sort_custom(func(p, q): return _now(p).x > _now(q).x)
	for i in row.size():
		var p: Dictionary = row[i]
		var x: float = _now(p).x
		p["go"] = {"x": x, "end": end - r.randf() * 500.0, "t": _clock + wait + maxf(700.0 - x, 0.0) / 90.0 + r.randf() * 0.8, "line": line}
		if each > 0.0:
			p.go.t = _clock + wait + i * each + r.randf() * 0.4
			if i < LOOKERS: p.go["look"] = look + (LOOKERS - 1 - i) * APART      # 前头的走得远，后面的不站在一处
			if i == 0 and first < INF: p.go.merge({"t": _clock + 1.5, "look": first, "fast": 2.0}, true)
		elif p.has("ahead"): p.go.merge({"t": _clock + 0.1, "hold": wait + 1.0}, true)          # 过秤的那个站在底下：一响就往回跑，等它砸完了再跟着大家走

func _leaving(p: Dictionary) -> Dictionary:
	var b: Dictionary = _sheets[p.who].book
	var t: float = _clock - p.go.t
	var from: float = p.go.x
	var still: int = b.anims.idle.frames[0]
	if p.go.has("hold"):                               # 往回跑，跑到头站定，再转过来看
		var run := _stride(p, 72.0 / (float(b.walk) * 1.2)) / 2.0      # 快 2.4 倍：一格只放半拍，步子再大一点
		if t < run: return {"x": from - 72.0 * t / run, "facing": -1, "frame": _foot(p, t * 2.0), "fade": 1.0}
		if t < p.go.hold: return {"x": from - 72.0, "facing": -1 if t < run + RESIDENT.STOP_TURN else 1, "frame": still if t < run + RESIDENT.STOP_TURN + 0.2 else _frame(b, t, "idle"), "fade": 1.0}
		t -= p.go.hold
		from -= 72.0
	elif t < 0.2: return {"x": from, "facing": 1, "frame": still, "fade": 1.0}      # 先站直、朝好，再迈步
	else: t -= 0.2
	if p.go.has("look"):
		var fast: float = p.go.get("fast", 1.0)
		var far: float = maxf(p.go.look - from, 0.0)
		var there: float = _stride(p, far / float(b.walk)) / fast
		if t < there: return {"x": from + far * t / there, "facing": 1, "frame": _foot(p, t * fast), "fade": 1.0}
		t -= there
		from += far
		if t < 0.2 or t >= LOOK_SEC - 0.2 and t < LOOK_SEC: return {"x": from, "facing": 1, "frame": still, "fade": 1.0}
		if t < LOOK_SEC: return {"x": from, "facing": -1, "frame": _frame(b, t - 0.2, "idle"), "fade": 1.0}
		t -= LOOK_SEC                                      # 看完了照平常的快慢走
	var x: float = from + t * float(b.walk)
	return {"x": x, "facing": 1, "frame": _foot(p, t), "fade": clampf((p.go.end - x) / 40.0, 0.0, 1.0)}

## 走路放到第几格（图里的）、改成走几秒：见 patrol_look.gd 的 FEET
func _foot(p: Dictionary, t: float) -> int:
	var walk: Array = _sheets[p.who].book.anims.walk.frames
	return walk[RESIDENT.LOOK.foot(_sheets[p.who].who, "walk", walk.size(), t)]

func _stride(p: Dictionary, sec: float) -> float:
	return RESIDENT.LOOK.stride(_sheets[p.who].who, "walk", _sheets[p.who].book.anims.walk.frames.size(), sec)

## 来回走的人第 t 秒在哪：走过去（两脚并着到站）→ 喘一遍气 → 掉头（有 turn 的放 turn；没有的站三格，翻过来，再站两格）→ 走回来
func _trip(p: Dictionary, t: float) -> Dictionary:
	var b: Dictionary = _sheets[p.who].book
	var idle: Array = b.anims.idle.frames
	var turn: Array = b.anims.turn.frames if b.anims.has("turn") else []
	var go := _stride(p, absf(p.x1 - p.x0) / float(b.walk))
	var rest: float = idle.size() * 0.1
	var round_: float = RESIDENT.STOP_TURN + 0.2 if turn.is_empty() else turn.size() * 0.1
	var dir := signi(int(p.x1 - p.x0))
	t = fposmod(t, (go + rest + round_) * 2.0)
	var from: float = p.x0
	var to: float = p.x1
	if t >= go + rest + round_:
		t -= go + rest + round_
		from = p.x1
		to = p.x0
		dir = -dir
	if t < go: return {"x": lerpf(from, to, t / go), "facing": dir, "frame": _foot(p, t), "mid": RESIDENT.LOOK.mid(_sheets[p.who].who, "walk", b.anims.walk.frames.size(), RESIDENT.LOOK.foot(_sheets[p.who].who, "walk", b.anims.walk.frames.size(), t))}
	t -= go
	if t < rest: return {"x": to, "facing": dir, "frame": idle[mini(int(t / 0.1), idle.size() - 1)]}
	t -= rest
	if not turn.is_empty(): return {"x": to, "facing": dir, "frame": turn[mini(int(t / 0.1), turn.size() - 1)]}
	return {"x": to, "facing": dir if t < RESIDENT.STOP_TURN else -dir, "frame": idle[0]}

## 正迈到一半
func _mid(p: Dictionary) -> bool:
	return p.x0 != p.x1 and _trip(p, _clock + p.t0).has("mid") and _trip(p, _clock + p.t0).mid

## 他这会儿在哪、朝哪、放第几帧
func _now(p: Dictionary) -> Dictionary:
	var b: Dictionary = _sheets[p.who].book
	var t: float = _clock + p.t0
	if p.get("quiet", 0.0) > p.halt: return _stopped(p, b, t)
	if p.x0 == p.x1:                                 # 站着：看两遍，讨价还价一遍
		return {"x": p.x0, "facing": p.facing, "frame": _frame(b, t, p.act)}
	return _trip(p, t)

## 飞碟在头上：站住不动。图里有 bow 就缩（塌下来、缩进壳、合上），停在最后一格；没有就用站着的第一格。
## 缩到第几格看 quiet 超过他自己那条线（halt）多少，所以松开的时候一格一格倒着来
func _stopped(p: Dictionary, b: Dictionary, t: float) -> Dictionary:
	var bow: Array = b.anims.bow.frames if b.anims.has("bow") else [b.anims.idle.frames[0]]
	var deep: float = (p.quiet - p.halt) / _deep(p)
	var f: int = bow[clampi(int(deep * bow.size()), 0, bow.size() - 1)]
	if p.x0 == p.x1: return {"x": p.x0, "facing": p.facing, "frame": f}
	var a := _trip(p, t)
	a.frame = f
	return a

static func _frame(b: Dictionary, t: float, act: String) -> int:
	var idle: Array = b.anims.idle.frames
	var talk: Array = b.anims.haggle.frames
	if act == "idle": return idle[int(t / .1) % idle.size()]
	var k := int(t / .1) % (idle.size() * 2 + talk.size())
	return idle[k % idle.size()] if k < idle.size() * 2 else talk[k - idle.size() * 2]

func _add_sprite() -> void:
	var s := Sprite2D.new()
	s.centered = false
	s.region_enabled = true
	s.use_parent_material = true
	add_child(s)
	_pool.append(s)
