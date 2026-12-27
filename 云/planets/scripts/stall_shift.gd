extends Node
## 开摊收摊：换时段的时候玩家正好看着，就让摊主自己动手，不等走开了再换。三家集市（罐子摊、布摊、灯笼棚）、两家镇上（面铺、大缸）。
## 每一块零件第几拍在哪，是 tools/shift_bake.py 算好的 data/shift.json，零件图也是它裁的，这里只照着放。哪家演哪几场在 STANDS。
##   傍晚：天走到 evening，摊子还开着、又在画面里，就演「收」。不在画面里照旧：出了镜头两屏直接换（stream.gd、town.gd、law.gd）。
##   早上：睡醒的时候（day.gd 叫 dawn()）这几家先照傍晚收着的样子摆，走近看得见了才演「开」。到晌午都没看见，就照旧换成开着的。
##   灯笼棚没有早上：早上本来就不挂灯笼。大缸没有傍晚：缸婆傍晚在屋里。面铺没有早上：蒸姨早上在屋里头，够不着桌子。
## 飞碟来了：正飞着的那块落到能停的地方，别的停在原处，人照自己的样子缩起来；走了从那儿接着。看不见了：直接到做完的样子。
## 昨天被偷光的那家早上不演（人都没来）；缸、凳子被挪走了也不演，照旧直接换。
## main.gd 的 load_area() 里建，要排在居民前头。总开关 data/day.json 的「开摊收摊」。

const BOOK := "res://planets/data/shift.json"
const LOOK := preload("res://planets/scripts/patrol_look.gd")
const SHEET := "res://planets/art/newlook/shift/零件.png"
const JI := "res://planets/art/jing/新/集/%s.png"
const VIEW := Vector2(480, 270)
const PACE := 16.0                        # 点灯的走多快
const CALM := 0.8                         # 挂着的布先停住要几秒，换好了再慢慢晃起来
## at 镇坐标；old 开着时的、shut 收着时的（wides 的图，或者小物件的名字）；need 还得在原处的小物件
const STANDS := {
	"罐子摊": {"at": [6877, 204, 116, 108], "owner": "jar_seller", "morning": "开", "evening": "收", "need": ["sand_ji_s2/罐子摊的大罐"],
		"old": ["摊_卖罐子的_货", "摊_卖罐子的_货_动", "摊_卖罐子的_布", "摊_卖罐子的_布_动"], "shut": ["收摊_条纹棚"]},
	"布摊": {"at": [7171, 196, 113, 103], "owner": "cloth_seller", "morning": "开", "evening": "收",
		"old": ["摊_卖布的_动"], "shut": ["收摊_晾布架", "收摊_晾布架_动"]},      # 架子底下那堆布卷不归这里：傍晚他还坐着，等人走开了一起换
	"灯笼棚": {"at": [8706, 184, 121, 112], "evening": "收", "old": ["摊_灯笼_动"], "shut": ["摊_灯笼_点着_动"]},
	"面铺": {"at": [262, 350, 90, 52], "house": "sand_huaishu/mian", "evening": "收", "props": true,
		"old": ["sand_huaishu/面铺桌子", "sand_huaishu/大坑的凳子", "sand_huaishu/二坑的凳子"], "shut": ["sand_huaishu/面铺桌子_收"]},
	"大缸": {"at": [100, 355, 110, 50], "house": "sand_huaishu/gang", "morning": "开", "props": true,
		"old": ["sand_huaishu/大缸", "sand_huaishu/小缸"], "shut": ["sand_huaishu/大缸_收", "sand_huaishu/小缸_收"]},
}
enum { OFF, WAIT, READY, PLAY, LAST, EASE }      # 没事、早上收着等人看见、布先停住、正演、等正式的图、新挂的慢慢晃起来

var area: Node2D
var main: Node
var stands: Array[Dictionary] = []
var _book := {}
var _sheet: Texture2D
var _shown := {}                          # 正归这里管的图 → 露几成
var _wides := {}                          # 图 → stream.wides 里的那一项
var _lamp: Texture2D                      # 点灯的那张图，先在后台读好
var _asked := false
var _part := ""

func _ready() -> void:
	area = get_parent() as Node2D
	main = area.main
	name = "StallShift"
	if area.stream == null or area.town == null or not main.day.on or not bool(main.day.book().get("开摊收摊", false)) or not ResourceLoader.exists(SHEET): return
	_book = JSON.parse_string(FileAccess.get_file_as_string(BOOK))
	_sheet = load(SHEET)
	for k: String in STANDS:
		var s: Dictionary = STANDS[k].duplicate(true)
		s.merge({"name": k, "rect": Rect2(area.book.home_at + Vector2(s.at[0], s.at[1]), Vector2(s.at[2], s.at[3])), "st": OFF, "closed": false, "done": false, "show": {}, "t": 0.0, "tail": 0.0, "rang": 0, "wave": {}, "bits": [], "men": [], "calm": 1.0, "from": [], "to": []})
		if not s.has("props"):
			for key: String in ["old", "shut"]: s[key] = s[key].map(func(n: String) -> String: return JI % n)
			for w: Dictionary in area.stream.wides: if not str(w.spec.layer).begins_with("不出摊") and (str(w.spec.pic) in s.old or str(w.spec.pic) in s.shut): _wides[str(w.spec.pic)] = w      # 「不出摊」和「收摊」是同一张图，不归这里
		stands.append(s)
	area.shifts = self
	_part = main.part

# ================================================================ 别人来问的
## 这张图、这件小物件照哪一段算：早上还没开的那几家照傍晚的摆
func part_of(id: String) -> String:
	if main.part == "morning":
		for s in stands: if s.st == WAIT and (id in s.old or id in s.shut): return "evening"
	return str(main.part)

## 这张图归这里管的时候露几成，-1 = 不归
func shown(pic: String) -> float:
	return float(_shown.get(pic, -1.0))

## 这个摊主的货收着（或者正收、正摆）
func shut(owner_id: String) -> bool:
	if not main.part in ["morning", "evening"]: return false
	return stands.any(func(s: Dictionary) -> bool: return s.closed and str(s.get("owner", "")) == owner_id)

## 正收着、摆着，她来买：停下手里的，朝她做完 anim 再接着
func wave_off(n: Node2D, anim: String, sec: float) -> void:
	for s in stands: if s.st == PLAY and s.wave.is_empty() and s.men.any(func(m: Dictionary) -> bool: return is_same(m.n, n)): s.wave = {"n": n, "anim": anim, "sec": sec, "t": 0.0}

## 大缸口正给最大那只卡着，别人的罐子先别倒
func mouth_busy() -> bool:
	return stands.any(func(s: Dictionary) -> bool: return s.name == "罐子摊" and s.st == PLAY and s.show.has("busy") and s.t > float(s.show.busy[0]) and s.t < float(s.show.busy[1]))

## 这个人正忙着收摊
func holds(n: Node2D) -> bool:
	return stands.any(func(s: Dictionary) -> bool: return s.men.any(func(m: Dictionary) -> bool: return is_same(m.n, n)))

## 睡醒了，黑着屏，人和摊子还没换：早上要演的几家先收着
func dawn() -> void:
	_part = "morning"
	for s in stands:
		if s.st in [READY, PLAY, LAST, EASE]: _finish(s)
		_clear(s)
		s.closed = false
		s.done = false
		s.st = OFF
		if not s.has("morning") or s.has("owner") and main.eco.late(str(s.owner)) or not _in_place(s, true): continue
		s.st = WAIT
		s.closed = true

# ================================================================ 每帧
func _physics_process(dt: float) -> void:
	if stands.is_empty(): return
	if main.part != _part:
		_part = main.part
		for s in stands:
			s.done = false
			if s.st in [OFF, WAIT]:
				s.st = OFF
				s.closed = false
	for s in stands: _tick(s, dt)

func _tick(s: Dictionary, dt: float) -> void:
	match int(s.st):
		OFF:
			if s.get("stay", false) and not _view().grow(40.0).intersects(s.rect): _clear(s)
			if _part == "evening" and s.has("evening") and not s.done and _can(s) and _open_still(s): _begin(s, "evening")
		WAIT: if _can(s): _begin(s, "morning")
		READY:
			if not _in_sight(s): return _finish(s)
			s.calm -= dt / CALM
			_calm(s.from, maxf(s.calm, 0.0))
			if _cast(s, s.show).is_empty(): return      # 飞碟来了、他正忙着：等着
			if s.has("props"):
				_veil(s.to, 0.0)
				if _all_on(s.to) and _all_on(s.from): _take(s)
			elif s.calm <= -0.25: _take(s)               # 布一拍才动一格，多等两拍才真的停稳
		PLAY:
			if not _in_sight(s) and (s.name != "灯笼棚" or not _view().grow(60.0).has_point(_man_at(s))) or not s.men.all(func(m: Dictionary) -> bool: return _ok(m.n)): return _finish(s)
			_play(s, dt)
		LAST:
			if not _in_sight(s): return _finish(s)
			if not s.has("props"): _calm(s.to, 0.0)
			elif s.name != "大缸": _veil(s.to, 0.0)
			if _all_on(s.to): _finish(s)
		EASE:
			s.calm = minf(s.calm + dt / CALM, 1.0)
			_calm(s.to, s.calm)
			if s.calm >= 1.0: s.st = OFF

func _view() -> Rect2: return Rect2(main.cam_pos, VIEW)
func _in_sight(s: Dictionary) -> bool: return _view().grow(16.0).intersects(s.rect)
static func _ok(n: Variant) -> bool: return is_instance_valid(n) and not n.is_queued_for_deletion()

# ---------------------------------------------------------------- 能不能演
func _can(s: Dictionary) -> bool:
	if main.busy or not _view().grow(-20.0).has_point((s.rect as Rect2).get_center()) or not main.day._quiet() or main.air != null and float(main.air.hush) > 0.0: return false
	if s.has("house") and float(area.town.houses[s.house].open) > 0.0 or not _in_place(s, s.st == WAIT): return false
	if s.name == "灯笼棚": return _lamplighter()
	return _cast(s, _show_of(s, "morning" if s.st == WAIT else "evening")).size() > 0

## 傍晚了，摊子因为看得见还没换。收着的图也到了
func _open_still(s: Dictionary) -> bool:
	if s.has("props"): return s.old.all(func(id: String) -> bool: return area.town.has_prop(id) and _node(id) != null)
	return s.old.all(func(p: String) -> bool: return float(_wide(p).get("open", 0.0)) >= 1.0) and _all_on(s.old) and _all_on(s.shut)

## 缸、凳子都没给人挪走过
func _in_place(s: Dictionary, any_part: bool) -> bool:
	var all: Array = s.get("need", []).duplicate()
	if s.has("props"): all.append_array(s.old)
	for id: String in all:
		if not area.town._index.has(id): return false
		var p: Dictionary = area.town.props[area.town._index[id]]
		if p.gone or p.off and not any_part or area.v(p.spec.at) != p.born: return false
	return true

func _show_of(s: Dictionary, part: String) -> Dictionary:
	var way := str(s[part])
	if s.name == "灯笼棚": way += "左" if (s.rect as Rect2).get_center().x < _view().get_center().x else "右"      # 从近的那边走进来
	return _book.shows[s.name][way]

## 这场戏的人都闲着：返回 [{n, p}]，缺一个就是空的
func _cast(s: Dictionary, show: Dictionary) -> Array:
	var out := []
	for p: Dictionary in show.people:
		var got: Node2D = null
		for n: Variant in main.residents:
			if _ok(n) and str(n.spec.name) == str(p.name) and str(n.spec.area) == str(p.area) and float(n._off) == 0.0: got = n
		if got == null or not got._jolt.is_empty() or got.ducking(): return []
		var picks: Node = main.people.law.pickings if is_instance_valid(main.people.law.pickings) else null
		var own: bool = s.has("owner") and picks != null and picks.men.has(s.owner) and picks.men[s.owner].over.is_empty()
		if not own and (not got.led.is_empty() or s.st != PLAY and got.step != 0 and float(p.steps[0][0]) < 1.0): return []      # 头一个动手的，等他歇着的时候
		out.append({"n": got, "p": p, "mine": {}})
	return out

## 点灯的那张图先在后台读好
func _lamplighter() -> bool:
	var who := str(_book.shows["灯笼棚"]["收左"].people[0].who)
	var path := "res://planets/art/patrol/%s/%s.png" % [who, who]
	if not _asked:
		_asked = true
		ResourceLoader.load_threaded_request(path)
		return false
	if _lamp == null and ResourceLoader.load_threaded_get_status(path) == ResourceLoader.THREAD_LOAD_LOADED: _lamp = ResourceLoader.load_threaded_get(path)
	return _lamp != null

# ---------------------------------------------------------------- 图
func _wide(pic: String) -> Dictionary:
	return _wides.get(pic, {})

func _node(id: String) -> Sprite2D:
	return area.town.props[area.town._index[id]].node as Sprite2D

func _all_on(list: Array) -> bool:
	return list.all(func(id: String) -> bool: return _wide(id).get("node") != null if id.begins_with("res://") else _node(id) != null)

func _calm(list: Array, k: float) -> void:
	for id: String in list:
		if not id.begins_with("res://"): continue
		var n: Variant = _wide(id).get("node")
		if n != null and n.get("calm") != null: n.calm = k

## 小物件先读好、先不露（跟着前墙淡的那一份照旧，这里只动 self_modulate）
func _veil(list: Array, a: float) -> void:
	for id: String in list:
		for key: String in ["node", "lit"]:
			var n: Variant = area.town.props[area.town._index[id]][key]
			if n != null: n.self_modulate.a = a

# ---------------------------------------------------------------- 开头
func _begin(s: Dictionary, part: String) -> void:
	s.show = _show_of(s, part)
	s.from = s.old if part == "evening" else s.shut
	s.to = s.shut if part == "evening" else s.old
	s.st = READY
	s.calm = 1.0
	s.t = 0.0
	s.tail = 0.0
	s.rang = 0
	s.wave = {}
	s["opens"] = part == "morning"
	if part == "evening":
		s.closed = true
		var law: Node = main.people.law
		law.stalls.assign(law.stalls.filter(func(q: Dictionary) -> bool: return str(q.owner) != str(s.get("owner", ""))))
	if s.has("props"):
		for id: String in s.to: area.town.turn(id, true)
	else:
		for id: String in s.from: _shown[id] = 1.0
		for id: String in s.to: _shown[id] = 1.0 if s.name == "灯笼棚" else 0.0      # 灯笼两张都在，一只灯露哪张看 _light()
	if s.name == "灯笼棚":
		_light(s, 0)
		_hire(s)
		_take(s)

## 零件接上，原来那张同一帧拿走
func _take(s: Dictionary) -> void:
	s.st = PLAY
	if s.name != "灯笼棚":
		s.men = _cast(s, s.show)
	var lit: Material = _node(s.from[0]).material if s.has("props") else null      # 背不背阴，跟着原来那件
	if s.has("props"):
		for id: String in s.from: area.town.turn(id, false)
		if s.name == "大缸": _veil(s.to, 1.0)        # 缸身是正式的图，零件只有两只盖子
	elif s.name != "灯笼棚":
		for id: String in s.from: _shown[id] = 0.0
	var z0: int = area.chen_z - int(area.town.Z.player) + int(area.town.Z.out_prop)
	var bits: Array = s.show.bits.duplicate()
	bits.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return float(a.z) < float(b.z))
	for b: Dictionary in bits:
		var n := Sprite2D.new()
		n.texture = _sheet
		n.centered = false
		n.region_enabled = true
		var up: Node2D = area.town
		var order := 0
		if b.on == "over":
			up = area.stream.over
			for pic: String in s.old + s.shut:
				var w := _wide(pic)
				n.z_index = int(w.z)
				order = maxi(order, area.stream.wides.find(w))
			n.set_meta("speed", Vector2.ONE)
			n.set_meta("inside", false)
			n.set_meta("layer", "摊_零件")
		else:
			n.z_index = z0
			order = 100000 + int(area.town._index.get(str(b.get("like", "")), 0)) * 2 + 1
		n.set_meta("order", order)
		up.add_child(n)
		var i := up.get_child_count() - 1
		while i > 0 and int(up.get_child(i - 1).get_meta("order", 0)) > order: i -= 1
		up.move_child(n, i)
		if s.has("house"): area.town.fade_with(str(s.house), n)
		if lit != null: n.material = lit
		if s.name == "灯笼棚": n.material = null      # 火星自己亮，不跟着天暗
		s.bits.append({"n": n, "keys": b.keys, "k": 0.0})
	_pose(s)
	_people(s)

# ---------------------------------------------------------------- 演
func _play(s: Dictionary, dt: float) -> void:
	var hush: bool = main.air != null and float(main.air.hush) >= 0.6
	var beat: float = _book.beat
	var stepping: bool = s.men.any(func(m: Dictionary) -> bool: return m.mine.get("mid", false))      # 走来的正迈到一半：先把脚并上
	if (hush or not s.wave.is_empty()) and not stepping:             # 正飞着的先落稳
		var going := false
		for b: Dictionary in s.bits:
			var k: float = maxf(float(b.k), s.t / beat)
			if not _moving(b.keys, k): continue
			b.k = k + dt / beat
			going = true
		if going: s.tail = maxf(s.tail, s.t) + dt
	else: s.t += dt
	if not hush and not s.wave.is_empty():
		s.wave.t += dt
		if s.wave.t >= float(s.wave.sec): s.wave = {}
	if not s.has("props"): _calm(s.to, 0.0 if s.name != "灯笼棚" else 1.0)      # 后来才读到的，一来就停着
	elif s.name != "大缸": _veil(s.to, 0.0)
	_pose(s)
	_people(s)
	var now: float = maxf(s.t, s.tail)
	while s.rang < s.show.sfx.size() and float(s.show.sfx[s.rang][0]) <= now:
		_ring(s, s.show.sfx[s.rang])
		s.rang += 1
	if s.show.has("lit"): _light(s, s.show.lit.filter(func(q: Array) -> bool: return s.t >= float(q[0])).size())
	if s.t < float(s.show.len): return
	if s.show.has("lit") or _all_on(s.to): _finish(s)
	else: s.st = LAST

## 第 k 拍放到哪一项
static func _key(keys: Array, k: float) -> int:
	var lo := 0
	var hi := keys.size()
	while lo < hi:
		var mid := (lo + hi) / 2
		if float(keys[mid][0]) <= k: lo = mid + 1
		else: hi = mid
	return lo - 1 if lo > 0 else 0 if float(keys[0][0]) <= 1.0 else -1

static func _moving(keys: Array, k: float) -> bool:
	var i := _key(keys, k)
	if i < 0 or i + 1 >= keys.size(): return false
	var a: Array = keys[i]
	var b: Array = keys[i + 1]
	return int(b[0]) - int(a[0]) == 1 and a.slice(1) != b.slice(1)

func _pose(s: Dictionary) -> void:
	for b: Dictionary in s.bits:
		var n: Sprite2D = b.n
		var k: float = maxf(float(b.k), s.t / float(_book.beat))
		var i := _key(b.keys, k)
		if i < 0 or int(b.keys[i][1]) < 0:
			n.self_modulate.a = 0.0
			continue
		var q: Array = b.keys[i]
		var at := Vector2(q[2], q[3])
		if i + 1 < b.keys.size() and int(b.keys[i + 1][0]) - int(q[0]) == 1 and int(b.keys[i + 1][1]) >= 0: at = at.lerp(Vector2(b.keys[i + 1][2], b.keys[i + 1][3]), clampf(k - float(q[0]), 0.0, 1.0))
		var c: Array = _book.cells[int(q[1])]
		n.self_modulate.a = 1.0
		n.region_rect = Rect2(c[0], c[1], c[2], mini(int(q[4]), int(c[3])) if int(q[4]) > 0 else int(c[3]))
		n.position = area.book.home_at + at.round()

func _ring(s: Dictionary, q: Array) -> void:
	var d: float = absf(main.player.position.x - (s.rect as Rect2).get_center().x)
	if d < 480.0: main.people.law.sfx(str(q[1]), float(q[2]), float(q[3]) - 18.0 * clampf((d - 120.0) / 360.0, 0.0, 1.0))

## 前 n 只灯亮了
func _light(s: Dictionary, n: int) -> void:
	if int(s.get("lit_n", -1)) == n: return
	s["lit_n"] = n
	var on: Array = s.show.lit.slice(0, n).map(func(q: Array) -> int: return int(q[1]))
	var bright: Array[bool] = []
	var dull: Array[bool] = []
	for i in s.show.lit.size():
		bright.append(i in on)
		dull.append(not i in on)
	if _wide(s.old[0]).node != null: _wide(s.old[0]).node.only(dull)
	if _wide(s.shut[0]).node != null: _wide(s.shut[0]).node.only(bright)

# ---------------------------------------------------------------- 人
func _people(s: Dictionary) -> void:
	for m: Dictionary in s.men:
		var n: Node2D = m.n
		var now: Array = []
		var x := 0.0
		for q: Array in m.p.steps:
			if s.t < float(q[0]): break
			now = q
			if q.size() > 4 and q[4].has("x"): x = lerpf(q[4].x[0], q[4].x[1], clampf((s.t - float(q[0])) / maxf(float(q[4].sec), 0.01), 0.0, 1.0))
		if m.p.has("new"): n._x = float(n.spec.at) + (x if s.t >= 0.0 else float(s.show.enter) + float(s.show.way) * PACE * s.t)
		if now.is_empty() and s.t >= 0.0 and n.led.is_empty() and n.step != 0: continue      # 还没轮到他，先吃完嘴里这口
		var led := {"anim": str(n.spec.get("base", "idle")), "shift": true}
		if s.t < 0.0:
			led = _stepping(n, floorf(s.t / 0.1 + 0.001) * 0.1 + 80.0)      # 一圈 0.8 秒，80 秒是整一百圈：走到跟前正好两脚并着
			led["shift"] = true
			n.facing = int(s.show.way)
		elif not now.is_empty():
			n.facing = int(now[2])
			var j := int((s.t - float(now[0])) / 0.1 + 0.001)
			var count: int = now[3].size()
			var loop: bool = now.size() > 4 and now[4].has("loop")
			if j < count or loop:
				led.anim = str(now[1])
				led["i"] = int(now[3][j % count])
				if loop:
					led["moving"] = true
					led["mid"] = j % count % (count / 2) != 0      # 烘的时候就从并着脚那格排起
		if not s.wave.is_empty() and is_same(n, s.wave.n):      # 冲她摆手
			n.facing = 1 if main.player.position.x >= n.position.x else -1
			var pics: Array = n.look.book.anims[s.wave.anim].frames
			led = {"anim": s.wave.anim, "i": mini(int(float(s.wave.t) / 0.1), pics.size() - 1), "shift": true}
		if n._seat: n._seat.scale.x = n.facing
		m.mine = led
		n.led = led
		var hop := 0.0
		for h: Array in m.p.get("hop", []): if s.t >= float(h[0]): hop = float(h[1])
		n.look.position.y = -hop

func _let_go(s: Dictionary) -> void:
	for m: Dictionary in s.men:
		if not _ok(m.n): continue
		m.n.look.position.y = 0.0
		if is_same(m.n.led, m.mine): m.n.led = {}
		if m.p.has("new"): _send_off(m.n, int(s.show.way))
		else:
			m.n.facing = int(m.n.spec.get("facing", 1))
			if m.n._seat: m.n._seat.scale.x = m.n.facing
			m.n._next(0)
	s.men = []
	var picks: Node = main.people.law.pickings if is_instance_valid(main.people.law.pickings) else null
	if s.has("owner") and picks != null and picks.men.has(s.owner): picks.men[s.owner].k = -1      # 接着做他自己那一套

## 点灯的平时不在场，从镜头外头走进来
func _hire(s: Dictionary) -> void:
	var p: Dictionary = s.show.people[0]
	var from: Vector2 = main.people.corner(str(p.area))
	var spec := {"area": p.area, "name": p.name, "who": p.who, "at": float(p.at) + from.x, "y": float(p.y) + from.y, "facing": int(p.facing), "when": p.when, "idle": 1}
	main.people._join(spec, "residents", -int(spec.at))
	var c: Dictionary = main.people.cast.back()
	main.people._coming.erase(c)
	main.people._enter(c)
	var n: Node2D = c.node
	var first: float = float(spec.at) + float(s.show.enter)
	var edge: float = _view().position.x - 40.0 if float(s.show.way) > 0.0 else _view().end.x + 40.0
	s.t = -maxf((first - edge) * float(s.show.way), 0.0) / PACE
	s.men = [{"n": n, "p": p, "mine": {}}]

func _man_at(s: Dictionary) -> Vector2:
	return s.men[0].n.position + Vector2(0, -20) if not s.men.is_empty() and _ok(s.men[0].n) else Vector2.INF

## 点完了接着往前走，出了镜头就不在了
func _send_off(n: Node2D, way: int) -> void:
	_leaver = {"n": n, "way": way, "t": 0.0}

## 走了 t 秒是哪一格，两脚并没并着（resident.gd 看 mid：半步上不停）
static func _stepping(n: Node2D, t: float) -> Dictionary:
	var count: int = n.look.book.anims.walk.frames.size()
	var i: int = LOOK.foot(n.look.who, "walk", count, t)
	return {"anim": "walk", "i": i, "moving": true, "mid": LOOK.mid(n.look.who, "walk", count, i)}

var _leaver := {}
func _process(dt: float) -> void:
	if _leaver.is_empty(): return
	var n: Variant = _leaver.n
	if not _ok(n) or not _view().grow(40.0).has_point(n.position + Vector2(0, -20)):
		if _ok(n):
			for c: Dictionary in main.people.cast.duplicate(): if is_same(c.node, n): main.people.cast.erase(c)
			main.residents.erase(n)
			n.queue_free()
		_leaver = {}
		return
	if main.air == null or float(main.air.hush) < 0.6 or n.led.get("mid", false):
		_leaver.t += dt
		n._x += float(_leaver.way) * PACE * dt
	n.facing = int(_leaver.way)
	n.led = _stepping(n, float(_leaver.t))

# ---------------------------------------------------------------- 完了
## 到做完的样子：正式的图露出来，零件同一帧拿走
func _finish(s: Dictionary) -> void:
	var opens: bool = s.get("opens", false)
	if s.has("props"):
		for id: String in s.from: area.town.turn(id, false)
		for id: String in s.to: area.town.turn(id, true)
		_veil(s.to, 1.0)
	else:
		for id: String in s.from + s.to:
			_shown.erase(id)
			var w := _wide(id)
			w.open = float(id in s.to)
			if w.node != null and id in s.to:            # 零件这一帧就拿走，等 stream 下一帧才露会空一下
				w.node.modulate.a = w.cover
				w.node.visible = true
			if w.node != null and s.name == "灯笼棚": w.node.only([] as Array[bool])
	s["lit_n"] = -1
	s.wave = {}
	_let_go(s)
	s.done = true
	s.closed = not opens
	if s.name == "大缸" and _in_sight(s) and not s.bits.is_empty():      # 两只盖子就掉在地上，看不见了再收
		s["stay"] = true
		for b: Dictionary in s.bits: b.k = 99999.0
		_pose(s)
	else: _clear(s)
	if opens and s.has("owner"):
		var law: Node = main.people.law
		for q: Dictionary in law._stalls():
			if str(q.owner) == str(s.owner) and not law.stalls.any(func(o: Dictionary) -> bool: return o.id == q.id): law.stalls.append(q)
	s.calm = 0.0
	_calm(s.to, 0.0 if s.name != "灯笼棚" else 1.0)
	s.st = EASE if not s.has("props") and s.name != "灯笼棚" else OFF

func _clear(s: Dictionary) -> void:
	for b: Dictionary in s.bits: if is_instance_valid(b.n): b.n.queue_free()
	s.bits = []
	s["stay"] = false
