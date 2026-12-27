extends Node2D
## 挨着的两个人有来有往：递一片瓦、喂牛、凑近了被赶开、说坏话挨一尾巴、小孩绕着大人跑。只用他们自己图里现成的动作，没有台词。
## 数全在 data/pairs.json，一对一份。a、b 是 world.json 里的居民（name + area + at 找，at 差 40 以内都算），b 可以不写。
##   do.a / do.b  [[第几秒, 动作, {…}], …]，中间空着的时候照常喘气：
##     to 走到离原处多远（朝右为正，速度照图里那个动作的 walk，跑用 run_speed）  back 倒着走  face 朝哪（turn 放完才翻面，别的一开始就朝着）  z 从这步起站到街上的人背后（-1）或者自己原来那层（0）
##     flip = 没有转身图的人掉头：停住 sec 秒，走到六成翻面   sfx [第几秒, 哪个声音]
##     base = 从这一步起，空着的时候放哪个动作（顶姐放下罐子以后空着头，罐蟹长出脚以后站着）
##   toss  从谁手里到谁手里的一小片：t 起飞，sec 飞多久，from / to [谁, 朝前几格, 离脚底几格]，up 拱多高，keep 到第几秒收进手里，ink 亮、暗两个颜色（不写 = 瓦），big 大一圈，sfx 落到时的声音
##   jar   顶姐那只罐子放在地上的时候：t 着地，in [从, 到] 滑进水里，out [从, 到] 提上来，up 抱起来；dx 在她跟前几格，deep 往下几格，cut 水面在脚底下几格（底下的看不见）
##         spill [[第几秒, 从罐口前头（1）还是后头（-1）], …]：灌满了，顶着走一步晃出一滴水来，落在地上
##   once  这一趟只做一遍；see 主角离得比这近才开头（不写 = SEEN）
##   声音都写成 [名字, 音高, 分贝]，后两样可以不写；步子里的前头多一个第几秒
##   wait  到了 t 秒先站着，等 who 放到 anim 的第 i 格再往下，最多等 most 秒
##   b 写了 watch 的只看着他、不管他（卖菜的归 pickings.gd）
##   near  主角离得比这近，手上这一下做完就停；走开了从停的那儿接着。len 一共几秒，rest 做完歇几秒（从、到）
## 飞碟来了：当场停住（怎么停是 resident.gd 的事），两个都松开了再接着。飞在半空的照样落完。
## 别的脚本要叫其中一个（lead()），随时拿走，这里就算断了；还回来以后，他自己走回原处，过一会儿从头来。
## 每个人放到第几格都是「第几秒」算出来的，所以停在哪儿都能接上。main.gd 的 load_area() 里建，要排在居民前头算。

const BOOK := "res://planets/data/pairs.json"
const RESIDENT := preload("res://planets/scripts/resident.gd")
const SEEN := 420.0                       # 主角离得比这远，看不见，不数歇的那几秒
const CHIP := ["f2b27a", "6e3228"]
const JAR := preload("res://planets/art/newlook/pickings/顶罐子的罐.png")
const WET := [Color("fff6d6"), Color("ecd6ac"), Color("5e382e")]      # 晃出来的水：亮的、暗的（和 lift.gd 的 WATER 一样），落到地上的一点湿
const LIP := preload("res://planets/scripts/my_pots.gd").HEAD      # 顶姐每一格头上罐口偏多少
const RING := [Color("8fa68a"), Color("4d6b5c")]      # 罐子边上一圈水：亮的、暗的

var area: Node2D
var main: Node
var pairs: Array[Dictionary] = []         # {spec, on 正做着, t 第几秒, rest, held 主角在跟前停下了, waited, away 走开几秒, who {a, b: 见 _hold()}}
var _look := 0.0
var _told := false
var _drops: Array[Dictionary] = []        # 罐口晃出来的水：{at 世界里的哪儿, v, t 飞了几秒, wet 落地几秒，还没落是 -1}

func _ready() -> void:
	area = get_parent()
	main = area.main
	if area.get("stream") == null: return queue_free()
	process_physics_priority = -1
	z_index = int(area.chen_z) - int(area.town.Z.player) + int(area.town.Z.out_folk)
	var all: Array = JSON.parse_string(FileAccess.get_file_as_string(BOOK)).pairs
	for s: Dictionary in all: pairs.append({"spec": s, "on": false, "t": 0.0, "rest": 1.5, "held": false, "done": 0, "waited": 0.0, "away": 0.0, "who": {}})

# ---------------------------------------------------------------- 找人
static func _ok(n: Variant) -> bool: return is_instance_valid(n) and not n.is_queued_for_deletion()

func _find(p: Dictionary) -> void:
	for k: String in ["a", "b"]:
		if not p.spec.has(k) or p.who.has(k) and _ok(p.who[k].n): continue
		p.who.erase(k)
		var q: Dictionary = p.spec[k]
		var from: Vector2 = main.people.corner(str(q.area))
		if from == Vector2.INF: continue
		for n: Variant in main.residents:
			if not _ok(n) or str(n.spec.name) != str(q.name) or str(n.spec.area) != str(q.area): continue
			if absf(float(n.spec.at) - from.x - float(q.at)) > 40.0: continue
			# n 是谁；home 原处离 spec.at 多远；from、at 这一趟从哪儿起、现在离原处多远；mine 我给他的那份 led；z 他原来在哪层
			p.who[k] = {"n": n, "home": float(q.get("home", 0.0)), "from": 0.0, "at": 0.0, "mine": {}, "z": int(n.z_index), "steps": [], "back": false, "t": 0.0, "watch": q.has("watch")}
			break

func _all_here(p: Dictionary) -> bool:
	return ["a", "b"].all(func(k: String) -> bool: return not p.spec.has(k) or p.who.has(k) and _ok(p.who[k].n))

func _spot(w: Dictionary) -> float: return float(w.n.spec.at) + float(w.n._off) + float(w.home)

## 别的脚本把他叫走了
func _taken(w: Dictionary) -> bool:
	return not w.watch and _busy_else(w)

func _busy_else(w: Dictionary) -> bool:
	return not w.n._jolt.is_empty() or not (w.n.led.is_empty() or is_same(w.n.led, w.mine))

## 闲着，能叫他
func _free(w: Dictionary) -> bool:
	return w.n.led.is_empty() and w.n._jolt.is_empty() and not w.n.ducking() and w.n.step == RESIDENT.IDLE

## 活越做越少的人自己接着做：等他做完手上这一遍
func _paused(n: Node2D) -> bool: return not n.spec.has("stages") or int(n.look.at()[1]) == n.last()

## 飞碟压着，或者正松开
func _stuck(w: Dictionary) -> bool:
	return w.n.ducking() or w.n._still or main.air != null and float(main.air.hush) >= 0.6

# ---------------------------------------------------------------- 一步一步
func _physics_process(dt: float) -> void:
	_look -= dt
	if _look <= 0.0:
		_look = 0.4
		for p in pairs: _find(p)
	var runner: Node2D = null
	for p in pairs:
		_tick(p, dt)
		if p.on and p.spec.has("shy") and _ok(p.who.a.n) and p.who.a.get("moving", false): runner = p.who.a.n
	if runner != null or _told:                                    # 街上的人给他让半步，和给鹅让一样
		for c: Node2D in area.crowds:
			c.goose = runner.position if runner != null else Vector2.INF
			if runner != null: c.goose_way = float(runner.facing)
		_told = runner != null
	_fall(dt)
	var c: Vector3 = main.air.now.get("亮", Vector3.ONE) if main.air != null else Vector3.ONE      # 跟着早晚的光，和人身上的一样
	modulate = Color(c.x, c.y, c.z)
	queue_redraw()

func _tick(p: Dictionary, dt: float) -> void:
	for k: String in p.who.keys(): if not _ok(p.who[k].n): p.who.erase(k)
	if not _all_here(p):
		if p.on: _break(p)
		for k: String in p.who: _go_back(p.who[k], dt)
		return
	if not p.on: return _idle(p, dt)
	for k: String in p.who: if _taken(p.who[k]): return _break(p)
	var stuck: bool = p.who.keys().any(func(k: String) -> bool: return _stuck(p.who[k]))
	if stuck:
		var stepping: bool = p.who.values().any(func(w: Dictionary) -> bool: return w.mine.get("mid", false))      # 正迈到一半的先把脚并上
		if stepping or _in_air(p): p.t += dt
		if stepping: _show(p)
		return
	var far: float = _far(p)
	var busy: bool = _busy(p, float(p.t))
	if p.held:
		p.away = p.away + dt if far > float(p.spec.near) + 24.0 else 0.0
		if p.away < 0.8 or not p.who.keys().all(func(k: String) -> bool: return p.who[k].watch or not p.who[k].mine.is_empty() or _free(p.who[k]) and _paused(p.who[k].n)): return _rest_hands(p)
		p.held = false
	elif far < float(p.spec.near) and not busy:
		p.held = true
		p.away = 0.0
		_show(p)
		return _rest_hands(p)
	if not _waits(p, dt): p.t += dt
	_sounds(p, dt)
	if p.t >= float(p.spec.len): return _finish(p)
	_show(p)

## 主角在跟前：站在自己原处的先放手，照平常那样数他的瓦、等人递铃；离了原处的站着等
func _rest_hands(p: Dictionary) -> void:
	for k: String in p.who:
		var w: Dictionary = p.who[k]
		if not w.watch and not w.mine.is_empty() and (w.n.spec.has("stages") or str(w.mine.anim) == str(w.n.spec.get("base", "idle"))) and w.at == 0.0 and not w.n.spec.has("from") and w.n.facing == int(w.n.spec.get("facing", 1)): _let(w)

## 两遍中间
func _idle(p: Dictionary, dt: float) -> void:
	var home := true
	for k: String in p.who: home = _go_back(p.who[k], dt) and home
	var far: float = _far(p)
	if far > float(p.spec.get("see", SEEN)) or p.done == p.who.a.n.get_instance_id(): return
	p.rest -= dt
	if p.rest > 0.0 or not home or far < float(p.spec.near) + 24.0 or main.busy: return
	for k: String in p.who:
		var w: Dictionary = p.who[k]
		if w.watch: continue
		if not _free(w) or _stuck(w): return
		if absf(float(w.n._x) - _spot(w)) >= 1.0: return
		if p.spec[k].has("end") and (w.n.facing != int(p.spec[k].end) or w.n._acted): return      # 自己来回走的：走到那一头才接
		if k == "a" and w.n.look.at()[1] != 0: return                                    # 喘完一口气
	p.on = true
	p.t = 0.0
	p.waited = 0.0
	p.held = false
	for k: String in p.who:
		var w: Dictionary = p.who[k]
		w.z = int(w.n.z_index)
		w.face = int(w.n.facing)
		w.steps = p.spec.do.get(k, [])
	_show(p)

func _far(p: Dictionary) -> float:
	var me: Vector2 = main.player.position
	var out := INF
	for k: String in p.who:
		var d: Vector2 = p.who[k].n.position - me
		out = minf(out, absf(d.x) if absf(d.y) < 70.0 else maxf(absf(d.x), 400.0))
	return out

func _waits(p: Dictionary, dt: float) -> bool:
	if not p.spec.has("wait"): return false
	var q: Dictionary = p.spec.wait
	if p.t < float(q.t) or p.waited < 0.0: return false
	var at: Array = p.who[q.who].n.look.at()
	p.waited += dt
	if p.waited < float(q.most) and (str(at[0]) != str(q.anim) or int(at[1]) < int(q.i)): return true
	p.waited = -1.0
	return false

func _finish(p: Dictionary) -> void:
	p.on = false
	p.rest = randf_range(float(p.spec.rest[0]), float(p.spec.rest[1]))
	if p.spec.has("once"): p.done = p.who.a.n.get_instance_id()
	for k: String in p.who:
		_let(p.who[k])
		if p.who[k].n.spec.has("stages"): p.who[k].n._passes += p.who[k].steps.size()      # 搭手的时候做的几遍也算
		if p.spec[k].has("end"): p.who[k].n._acted = true             # 他那一下算做过了，掉头往回走

func _let(w: Dictionary) -> void:
	if not is_same(w.n.led, w.mine) or w.mine.is_empty(): return
	w.n.led = {}
	w.n.z_index = int(w.z)
	w.mine = {}

## 断了：还归我管的那个先放手，走开了的自己走回去
func _break(p: Dictionary) -> void:
	p.on = false
	p.rest = 4.0
	for k: String in p.who:
		var w: Dictionary = p.who[k]
		if not _ok(w.n): continue
		w.n.z_index = int(w.z)
		_let(w)
		w.mine = {}

## 不在原处的走回原处，脸朝错了的转过来。都好了返回 true
func _go_back(w: Dictionary, dt: float) -> bool:
	if w.watch or w.n.spec.has("from"): return true                       # 自己会来回走的，不用管
	if w.back:
		if _taken(w):
			w.back = false
			return false
		if _stuck(w) and not w.mine.get("mid", false): return false
		w.t += dt
		if _pose(w, float(w.t)): return false
		w.back = false
		_let(w)
		return true
	var left: float = _spot(w) - float(w.n._x)
	var face := int(w.n.spec.get("facing", 1))
	if absf(left) < 1.0 and w.n.facing == face: return true
	if absf(left) > 400.0 or not _free(w) or _stuck(w): return false
	var way: int = 1 if left > 0.0 else -1
	var now: int = w.n.facing
	var steps: Array = []
	var t := 0.0
	if absf(left) >= 1.0:
		var rear: bool = way != now and absf(left) < 14.0          # 只差一步，倒着退回去
		if way != now and not rear:
			steps.append(_turn_step(w, 0.0, way))
			t = _long(w, steps[0], 0.0) + 0.1
			now = way
		steps.append([t, "walk", {"to": 0.0, "back": rear}])
		w.steps = steps
		t += _long(w, steps[-1], -left) + 0.1
	if now != face: steps.append(_turn_step(w, t, face))
	w.from = -left
	w.face = int(w.n.facing)
	w.steps = steps
	w.z = int(w.n.z_index)
	w.t = 0.0
	w.back = true
	return false

func _turn_step(w: Dictionary, t: float, face: int) -> Array:
	return [t, "turn" if w.n.look.book.anims.has("turn") else "flip", {"face": face}]

# ---------------------------------------------------------------- 第 t 秒是什么样
func _speed(w: Dictionary, anim: String, o: Dictionary = {}) -> float:
	return float(o.get("speed", w.n.look.book.get(anim, w.n.look.book.get("walk", 16.0))))

## 这一步要多久。was = 这一步以前离原处多远
func _long(w: Dictionary, s: Array, was: float) -> float:
	var o: Dictionary = s[2] if s.size() > 2 else {}
	if o.has("to"):                                                  # 走过去：并着脚起步，并着脚到站，别耽误下一步
		var sec: float = absf(float(o.to) - was) / _speed(w, str(s[1]), o)
		if not w.n.look.book.anims.has(str(s[1])): return sec
		var room := INF
		for q: Array in w.steps: if float(q[0]) > float(s[0]): room = minf(room, float(q[0]) - float(s[0]))
		return RESIDENT.LOOK.stride(w.n.look.who, str(s[1]), w.n.look.book.anims[str(s[1])].frames.size(), sec, room)
	if str(s[1]) == "flip": return float(o.get("sec", 0.5))
	return w.n.look.length(str(s[1])) if w.n.look.book.anims.has(str(s[1])) else 0.0

## 把 w 摆成第 t 秒的样子。手上还有活（正做着一步，或者后面还有）返回 true
func _pose(w: Dictionary, t: float) -> bool:
	var n: Node2D = w.n
	var x: float = w.from
	var face: int = w.face
	var layer := 0
	var anim := ""
	var i := 0
	var more := false
	var base := str(n.spec.get("base", "idle"))
	w["moving"] = false
	var mid := false
	for s: Array in w.steps:
		if t < float(s[0]):
			more = true
			break
		var o: Dictionary = s[2] if s.size() > 2 else {}
		var long: float = _long(w, s, x)
		var into: float = t - float(s[0])
		var now: bool = into < long - 0.001
		var what := _now(n, str(s[1]))
		if o.has("z"): layer = int(o.z)
		if o.has("base"): base = str(o.base)
		if what == "flip":
			if now: anim = "still"
			if into >= long * 0.6 - 0.001: face = int(o.face)
		elif what == "turn":
			if not now: face = int(o.face)
		elif o.has("face"): face = int(o.face)
		if now and what != "flip":
			anim = what
			i = int(into / 0.1 + 0.001)
			var count: int = n.look.book.anims[what].frames.size() if n.look.book.anims.has(what) else 1
			i = RESIDENT.LOOK.foot(n.look.who, what, count, into, o.get("back", false)) if o.has("to") else mini(int(into / n.look._beat(what) + 0.001), count - 1)
		if o.has("to"):
			if now:
				x = lerpf(x, float(o.to), into / long)
				w["moving"] = true
				mid = n.look.book.anims.has(what) and RESIDENT.LOOK.mid(n.look.who, what, n.look.book.anims[what].frames.size(), i)
			else: x = float(o.to)
		if now: more = true
	if n.spec.has("stages") and anim in ["", "still"]:                  # 手里的活做到一半：歇在这一段的末一格
		anim = n.stage()
		i = n.last()
	if w.mine.is_empty() or not is_same(n.led, w.mine):
		w.mine = {"pair": true, "anim": base}
		n.led = w.mine
	w.at = x
	n._x = _spot(w) + x
	n.facing = face
	if n._seat: n._seat.scale.x = face
	n.z_index = int(w.z) if layer == 0 else z_index - 2                # 街上的人（crowd.gd）在我底下一层
	if w.moving: w.mine["moving"] = true
	else: w.mine.erase("moving")
	w.mine["mid"] = mid
	if anim == "": w.mine.erase("i")
	else: w.mine["i"] = i
	w.mine["anim"] = base if anim in ["", "still"] else anim
	return more

## 活越做越少的人（resident.gd 的 stages）：写第一段的名字，放他现在做到的那一段
func _now(n: Node2D, anim: String) -> String:
	return n.stage() if n.spec.has("stages") and anim == str(n.spec.stages[0]) else anim

func _show(p: Dictionary) -> void:
	for k: String in p.who:
		p.who[k].from = 0.0
		if not p.who[k].watch: _pose(p.who[k], float(p.t))

## 第 t 秒有人手上正做到一半，或者东西还没递到
func _busy(p: Dictionary, t: float) -> bool:
	for q: Dictionary in p.spec.get("toss", []): if t >= float(q.t) and t < float(q.keep): return true
	if p.spec.has("jar") and t >= float(p.spec.jar.t) and t < float(p.spec.jar.up): return true
	for k: String in p.who:
		var x := 0.0
		for s: Array in p.who[k].steps:
			var o: Dictionary = s[2] if s.size() > 2 else {}
			if t >= float(s[0]) and t < float(s[0]) + _long(p.who[k], s, x): return true
			x = float(o.get("to", x))
	return false

## 有东西正在半空：我递的，或者谁图里扔出去的
func _in_air(p: Dictionary) -> bool:
	for q: Dictionary in p.spec.get("toss", []): if p.t >= float(q.t) and p.t < float(q.t) + float(q.sec): return true
	return p.who.keys().any(func(k: String) -> bool: return RESIDENT.MIDAIR.get(p.who[k].n.look.who, {}).has(p.who[k].n.look.frame))

func _sounds(p: Dictionary, dt: float) -> void:
	for q: Dictionary in p.spec.get("toss", []): if q.has("sfx"): _sound(p, q.to[0], float(q.t) + float(q.sec), q.sfx, dt)
	for q: Array in p.spec.get("jar", {}).get("sfx", []): _sound(p, "a", float(q[0]), q.slice(1), dt)
	for q: Array in p.spec.get("jar", {}).get("spill", []): if p.t >= float(q[0]) and p.t - dt < float(q[0]): _slop(p.who.a.n, float(q[1]))
	for k: String in p.who:
		for s: Array in p.who[k].steps:
			if s.size() < 3 or not s[2].has("sfx"): continue
			_sound(p, k, float(s[0]) + float(s[2].sfx[0]), s[2].sfx.slice(1), dt)

## 罐口往 side 那边晃出来：一大滴，跟着一小滴
func _slop(n: Node2D, side: float) -> void:
	var f: int = n.look.frame
	if f >= LIP.size(): return
	var at: Vector2 = n.position + Vector2((float(LIP[f]) + side * 6.0) * n.facing, float(n.look.book.tops[f]) - 62.0)
	for big: int in [2, 1]: _drops.append({"at": at, "v": Vector2(side * n.facing * randf_range(9.0, 24.0), randf_range(-52.0, -26.0)), "wet": -1.0, "floor": float(n.position.y), "big": big})

func _fall(dt: float) -> void:
	for d in _drops:
		if d.wet >= 0.0: d.wet += dt
		else:
			d.v.y += 520.0 * dt
			d.at += d.v * dt
			if d.at.y >= d.floor:
				d.at.y = d.floor
				d.wet = 0.0
	_drops = _drops.filter(func(d: Dictionary) -> bool: return d.wet < 2.2)

## 正好走到第 at 秒就出声，离得越远越小。what = [名字, 音高, 分贝]
func _sound(p: Dictionary, k: String, at: float, what: Array, dt: float) -> void:
	if p.t < at or p.t - dt >= at: return
	var far: float = p.who[k].n.position.distance_to(main.player.position)
	var pitch: float = float(what[1]) if what.size() > 1 else 1.0
	var db: float = float(what[2]) if what.size() > 2 else -10.0
	if far < 300.0: main.people.law.sfx(str(what[0]), pitch, db - 14.0 * far / 300.0)

# ---------------------------------------------------------------- 递过去的那一小片
func _draw() -> void:
	for d in _drops:
		var at: Vector2 = (d.at - global_position).round()
		if d.wet < 0.0:
			draw_rect(Rect2(at, Vector2(d.big, 3 if d.v.y > 90.0 else 2)), WET[1])
			draw_rect(Rect2(at, Vector2.ONE), WET[0])
			continue
		if d.wet < 0.15: draw_rect(Rect2(at + Vector2(-2, -2), Vector2(1, 1)), WET[0])      # 溅一下
		if d.wet < 0.15: draw_rect(Rect2(at + Vector2(2, -1), Vector2(1, 1)), WET[1])
		draw_rect(Rect2(at + Vector2(-1, 0), Vector2(2 + d.big, 1)), Color(WET[2], 0.6 * (1.0 - smoothstep(0.8, 2.2, d.wet))))
	for p in pairs:
		if not p.on: continue
		if p.spec.has("jar"): _draw_jar(p, p.spec.jar)
		for q: Dictionary in p.spec.get("toss", []):
			if p.t < float(q.t) or p.t >= float(q.keep): continue
			var k: float = clampf((p.t - float(q.t)) / float(q.sec), 0.0, 1.0)
			var at: Vector2 = _hold(p, q.from).lerp(_hold(p, q.to), k) - Vector2(0.0, float(q.up) * 4.0 * k * (1.0 - k))
			at = (at - global_position).round()
			var flat: bool = int(k * 5.0) % 2 == 0 or k >= 1.0               # 翻着飞，落到手里是平的
			var size := Vector2(4, 2) if flat else Vector2(2, 3)
			if q.has("big"): size += Vector2.ONE
			var ink: Array = q.get("ink", CHIP)
			draw_rect(Rect2(at - Vector2(size.x / 2.0, size.y), size), Color(str(ink[1])))
			draw_rect(Rect2(at - Vector2(size.x / 2.0, size.y), Vector2(size.x, 1)), Color(str(ink[0])))

## 罐子搁在渠边，滑进水里，灌着往下沉两格，再提上来。水面以下的不画，边上一圈水跟着它
func _draw_jar(p: Dictionary, q: Dictionary) -> void:
	var t: float = p.t
	if t < float(q.t) or t >= float(q.up): return
	var k: float = smoothstep(float(q["in"][0]), float(q["in"][1]), t) - smoothstep(float(q.out[0]), float(q.out[1]), t)
	var sink: float = 2.0 * smoothstep(float(q["in"][1]), float(q.out[0]) - 0.6, t) * k
	var foot: Vector2 = _hold(p, ["a", q.dx, 1]) - global_position
	var at: Vector2 = (foot + Vector2(0.0, float(q.deep) * k + sink)).round()
	var size := Vector2(JAR.get_size())
	var top := Vector2(at.x - floorf(size.x / 2.0), at.y - size.y)
	var line: float = roundf(foot.y + float(q.cut))                             # 水面
	var tall: float = clampf(line - top.y, 0.0, size.y) if k > 0.0 else size.y
	draw_texture_rect_region(JAR, Rect2(top, Vector2(size.x, tall)), Rect2(0, 0, size.x, tall))
	if at.y <= line: return
	var wide: float = 9.0 + float(int(t * 5.0) % 3)                            # 一圈一圈往外推
	draw_rect(Rect2(at.x - wide, line, wide * 2.0, 1), RING[1])
	draw_rect(Rect2(at.x - 8, line - 1, 16, 1), RING[0])

## [谁, 朝前几格, 离脚底几格] 在世界的哪儿
func _hold(p: Dictionary, q: Array) -> Vector2:
	var n: Node2D = p.who[q[0]].n
	return n.position + Vector2(float(q[1]) * n.facing, float(q[2]))
