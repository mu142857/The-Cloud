extends Node
## 场景互动的自测（headless）：main.gd 收到 --touchtest 时建这个节点跑。按键全走 player.sim。
## 分四份，可以同时跑：--touchtest=react 每种东西碰一次有反应、停得下来、停的地方对；break 碎了走远再回来、换区域再回来还是碎的，躺着的也能变；
##   laps 来回跑几十趟，节点不变多、每帧花多少；extra 地图上还没摆的几种（木板、小虫、鸟、水）临时摆上来查；
##   film=<从哪>,<按键> 不是自测：把一段录成 json，tools/touch_film.py 拼成动图。

var main: Node
var p: CharacterBody2D
var t: Node2D
var town: Node2D

func f(n: int) -> void:
	for i in n: await get_tree().physics_frame

func ok(cond: bool, what: String) -> void: main._ok(cond, "互动 " + what)

func run() -> void:
	p = main.player
	p.sim_on = true
	var only := "all"
	for a in OS.get_cmdline_user_args(): if a.begins_with("--touchtest="): only = a.substr(12)
	await f(5)
	_take()
	if only.begins_with("film"):
		await _film(only.substr(5))
		get_tree().quit()
		return
	for part in ["react", "break", "laps", "extra"]: if only in ["all", part]: await call("_" + part)
	print("SELFTEST %s checks=%d fails=%d" % ["PASS" if main.fails == 0 else "FAIL", main.checks, main.fails])
	get_tree().quit(0 if main.fails == 0 else 1)

func _take() -> void:
	t = main.area.touches[0]
	town = main.area.town

## 站到这一块的 (x, 地面)。h = 离地多高开始掉
func at(x: float, h := 1.0) -> void:
	p.sim = {}
	var g := ground(x)
	p.place(Vector2(x, g - h) + t.position)
	main.snap_cam()
	await f(3 if h > 5.0 else 12)

func ground(x: float) -> float:
	var best := INF
	for path in t.area.floor_paths: if path.a.begins_with("sand_yaopo/坡顶") and path.b.ends_with("坑西沿"):
		for i in path.points.size() - 1:
			var a: Vector2 = path.points[i] - t.position
			var b: Vector2 = path.points[i + 1] - t.position
			if x >= a.x and x <= b.x: best = lerpf(a.y, b.y, (x - a.x) / (b.x - a.x))
	return best if best != INF else t.floor_under(x, 300.0)

func of(kind: String) -> Array:
	return t.things.filter(func(q): return q.kind == kind and not q.gone)

func key(k: String) -> RefCounted: return t.by_key[k]

## 从左边 far 像素外走（快走）过 x，过去以后再走 on 像素。每帧叫 see
func pass_by(x: float, fast: bool, see: Callable, far := 60.0, on := 50.0) -> void:
	await at(x - far)
	p.sim = {"right": true, "run": fast}
	for i in 240:
		await f(1)
		see.call()
		if p.position.x - t.position.x > x + on: break
	p.sim = {}

## 一直等到它不动。返回等了几帧
func calm(still: Callable, most := 600) -> int:
	for i in most:
		if still.call(): return i
		await f(1)
	return most

# ---------------------------------------------------------------- 每种东西碰一次
func _react() -> void:
	# 草：往两边倒，过去以后弹回来，慢慢停
	for q in of("草") + of("高草") + of("枯枝"):
		if q.x < 1010 or q.x > 1640: continue
		var seen := {}
		await pass_by(q.x, false, func(): seen[q.lv] = true, 40.0, 26.0)
		ok(seen.keys().any(func(k): return k != 0), "%s 走过没倒" % q.key)
	# 轻罐子慢走只晃（放在快走前面，不然早踢翻了）
	var lean := {}
	for n in ["坡顶的小罐", "会晃的罐", "矮罐", "口朝下的罐", "浇水的小碗"]:
		var q := key_of(n)
		lean = {}
		await pass_by(q.x, false, func(): lean[q.lv] = true, 40.0, 24.0)
		if n != "浇水的小碗": ok(lean.size() > 1, "%s 慢走过没晃" % n)      # 小碗很轻，走着就踢动了
		if n != "浇水的小碗": ok(q.mode == q.STAND, "%s 慢走就倒了" % n)
	for kind in ["草", "高草", "枯枝"]:
		var g: RefCounted = of(kind).filter(func(q): return q.x > 1060 and q.x < 1600)[0]
		var tops := []
		await pass_by(g.x, true, func(): tops.append(absf(g.a)), 50.0, 40.0)
		ok(tops.max() > 0.5 * g.rule.most, "快走过%s只倒了 %.2f" % [kind, tops.max()])
		await f(200)
		var off := 0.0                        # 四秒以后应该只跟着风动，自己不晃了
		for i in 40:
			await f(1)
			off = maxf(off, absf(g.a - t.wind(g.x) * g.rule.wind))
		ok(off < 0.4, "%s四秒了自己还在晃 %.2f" % [kind, off])
	# 风：整片有先后
	var peak := {}
	var best := {}
	var c0: float = main.clock
	for i in 420:
		main.clock = c0 + i / 60.0
		for x in [1000.0, 1200.0, 1400.0]:
			var w: float = t.wind(x)
			if w > float(best.get(x, -9.0)):
				best[x] = w
				peak[x] = i
	main.clock = c0
	ok(peak[1000.0] != peak[1200.0] and peak[1200.0] != peak[1400.0], "风是一起到的 %s" % peak)
	# 松瓦
	for q in of("松瓦"):
		var seen := {}
		await pass_by(q.x, false, func(): seen[Vector2i(q.lv, q.dn)] = true, 30.0, 24.0)
		ok(seen.size() > 1, "%s 踩上去不动" % q.key)
		var n: int = await calm(func(): return q.lv == 0 and q.dn == 0 and q.a == 0.0)
		ok(n < 240, "%s 四秒还没停" % q.key)
	# 碎瓦：慢走原地颠，快走往坡下滑一段，停在坡面上
	var was := {}
	for q in of("碎瓦"): was[q.key] = Vector2(q.x, q.y)
	await at(1180)
	p.sim = {"right": true, "run": true}
	await f(130)
	p.sim = {}
	await calm(func(): return t.awake.is_empty(), 900)
	ok(t.awake.is_empty(), "碎瓦停不下来，还有 %d 片在动" % t.awake.size())
	var gone := 0
	for q in of("碎瓦"):
		var by: float = q.x - was[q.key].x
		if absf(by) > 2.0: gone += 1
		ok(by > -30.0, "%s 往坡上滑了 %.0f" % [q.key, by])
		ok(absf(q.y - t.floor_under(q.x, q.y)) <= 1.5, "%s 停在半空 %.1f %.1f" % [q.key, q.y, t.floor_under(q.x, q.y)])
	ok(gone >= 3, "快走一趟只滑了 %d 片" % gone)
	print("TOUCH 快走一趟滑了 %d / %d 片" % [gone, was.size()])
	# 罐子：重的晃不挪；晃罐晃；轻的快走撞倒、滚、停
	var big := key_of("坡顶裂了的大罐")
	var x0: float = big.x
	lean = {}
	await pass_by(big.x, false, func(): lean[big.lv] = true, 60.0, 30.0)
	ok(lean.size() > 1 and big.x == x0 and not big.gone, "大罐没晃，或者挪了 %s" % [lean.keys()])
	ok(await calm(func(): return big.a == 0.0) < 300, "大罐五秒还在晃")
	for n in ["坡顶的歪罐", "小孩搭的房子"]:
		var q := key_of(n)
		lean = {}
		await pass_by(q.x, true, func(): lean[q.lv] = true, 60.0, 30.0)
		ok(lean.size() > 1 and not q.gone, "%s 没晃" % n)
		await calm(func(): return q.a == 0.0)
	for n in ["口朝下的罐", "矮罐", "会晃的罐"]:
		var q := key_of(n)
		x0 = q.x
		var turns := {}
		var seen := [q.turn, 0]                # 滚着换图，一次最多跳两格（90 度），不然看着像乱翻
		var watch := func():                   # 每个物理帧都看，漏一帧就会把两次算成一次
			if q.mode == q.ROLL and q.turn != seen[0]: seen[1] = maxi(seen[1], absi(wrapi(q.turn - seen[0], -int(q.pic.turns) / 2, int(q.pic.turns) / 2)) * 360 / int(q.pic.turns))
			seen[0] = q.turn
		get_tree().physics_frame.connect(watch)
		await pass_by(q.x, true, func(): turns[q.turn] = true, 70.0, 20.0)
		var frames: int = await calm(func(): return not t.awake.has(q), 900)
		ok(frames < 900, "%s 滚不停" % n)
		get_tree().physics_frame.disconnect(watch)
		ok(seen[1] <= 90, "%s 滚着一次换图转了 %d 度" % [n, seen[1]])
		ok(q.gone or (q.x > x0 + 8.0 and turns.size() > 1), "%s 没滚：挪了 %.0f，换了 %d 格" % [n, q.x - x0, turns.size()])
		if not q.gone:
			var pr: Dictionary = town.props[q._idx]
			var foot: float = pr.spec.at[1] + pr.node.texture.get_height() - t._at.y - q.dip
			ok(absf(foot - t.floor_under(q.x, q.y)) <= 1.5 and pr.node.position == main.area.v(pr.spec.at), "%s 停的地方和 town 记的对不上 %s %s" % [n, pr.node.position, pr.spec.at])
		print("TOUCH %s 滚了 %.0f 像素，%s" % [n, q.x - x0, "碎了" if q.gone else "停住了"])
	# 布、串、绳子
	for n in of("布") + of("串"):
		var most := [0]
		await pass_by(n.x, true, func(): most[0] = maxi(most[0], absi(n.lv[-1])), 60.0, 30.0)
		ok(most[0] >= 2, "%s 过去只动了 %d 像素" % [n.key, most[0]])
	var rope: RefCounted = of("绳")[0]
	var pulled := [0.0, 0.0]
	for x in range(1512, 1548, 4):
		await at(x)
		p.sim = {"jump": true}
		for i in 60:
			await f(1)
			if rope.held >= 0: pulled[0] = maxf(pulled[0], rope.p[rope.held])
			for k in rope.p: pulled[1] = maxf(pulled[1], absf(k))
		p.sim = {}
	ok(pulled[0] > 2.0, "跳起来扒不到绳子 %s" % [pulled])
	await f(300)
	var left := 0.0
	for k in rope.p: left = maxf(left, absf(k))
	ok(left < 1.5, "绳子五秒还在抖 %.2f" % left)
	# 尘土：落得越高越多
	var dust := []
	for h in [30.0, 180.0]:
		await at(1120, h)
		for i in 60:
			if p.state == "ground": break
			await f(1)
		await f(1)
		dust.append(t.grains.size())
		await f(90)
		ok(t.grains.is_empty(), "土粒没散完 %d" % t.grains.size())
	ok(dust[1] > dust[0] and dust[0] > 0, "落地的土没有越高越多 %s" % [dust])
	# 从坡上快跑到坑上的木桥急停：土不许飘到桥板底下
	var deep := [0.0, 0]
	var under := func():
		for g in t.grains:
			if g[8] >= 0.5: continue
			var top: float = t.floor_under(g[0], g[1] - 14.0)
			if top == INF: continue
			deep[1] += 1
			deep[0] = maxf(deep[0], g[1] - top)
	await pass_by(1650, true, under, 90.0, 40.0)
	for i in 60:
		await f(1)
		under.call()
	ok(deep[1] > 50 and deep[0] <= 1.0, "尘土钻到地底下 %.1f 像素（看了 %d 次）" % [deep[0], deep[1]])
	# 响声传出去了
	ok(not t.stats.noises.is_empty(), "踢翻罐子没有响声")

func key_of(prop: String) -> RefCounted:
	for q in t.things: if q.d.get("prop", "") == prop: return q
	return null

# ---------------------------------------------------------------- 碎
func _break() -> void:
	await at(1450)
	await calm(func(): return t.awake.is_empty())
	# 影子（shades，air.gd 每帧来拿）：没动过的一条都没有；离开原位的都有，都在地面上
	var none: Array = t.shades()
	ok(none.is_empty(), "什么都没碰就有 %d 条影子" % none.size())
	var high := [0.0, 0]
	var see := func():
		for s in t.shades():
			high[0] = maxf(high[0], s[2])
			high[1] = maxi(high[1], t.shades().size())
	var full := func(n: String) -> Array: return t.things.filter(func(q): return q.key.begins_with(key_of(n).key + "#"))
	for n in ["坡顶裂了的大罐", "坡顶的歪罐", "会晃的罐", "矮罐"]:
		var q := key_of(n)
		await at(q.x, 120.0)
		for i in 90:
			await f(1)
			see.call()
		ok(q.gone, "从高处落到%s上没碎" % n)
		ok(full.call(n).size() >= 5, "%s 碎片只有 %d 片" % [n, full.call(n).size()])
		ok(not town.has_prop("sand_yaopo/" + n), "%s 碎了还能变" % n)
	await calm(func(): return t.awake.is_empty(), 900)
	ok(t.awake.is_empty(), "碎片停不下来")
	ok(high[0] > 4.0 and high[1] >= 5, "碎片飞着的时候影子不对：最高 %.1f，最多 %d 条" % high)
	# 踢滚一只，记下它躺在哪
	var roll := key_of("口朝下的罐")
	await pass_by(roll.x, true, func(): pass, 70.0, 20.0)
	await calm(func(): return not t.awake.has(roll), 900)
	# 躺着的照样能变，变出来是躺着的样子；变身记的名字没乱
	ok(not roll.gone, "口朝下的罐一踢就碎了")
	if not roll.gone:
		await at(roll.x + 14.0)
		p.sim = {"hide": true}
		await f(2)
		p.sim = {}
		await f(90)
		ok(p.look.hide_state() == p.look.HIDDEN and str(p.look.last.get("id", "")) == "sand_yaopo/口朝下的罐", "躺着的罐子旁边躲，变成了 %s" % [p.look.last.get("id", p.look.last.get("kind", ""))])
		ok(p.look.last.get("size", Vector2i.ZERO) == Vector2i(town.props[roll._idx].node.texture.get_size()), "变出来的不是躺着的那个样子")
		p.sim = {"hide": true}
		await f(2)
		p.sim = {}
		await f(60)
	_shades_ok("踢滚以后", roll)
	var note := _note()
	# 走很远（图都放掉）再回来
	main.enter_at("sand_huaishu/下街西口")
	main.snap_cam()
	await f(30)
	var k: int = main.area.stream.block_at(t._at + Vector2(1100, 400))
	ok(not main.area.stream.is_on(k), "走远了那一块没放掉，等于没测")
	await at(roll.x - 40.0)
	ok(_note() == note, "走远再回来变了\n  %s\n  %s" % [note, _note()])
	ok(town.props[roll._idx].node.texture is AtlasTexture, "走远再回来，躺着的罐子又站起来了")
	_shades_ok("走远再回来", roll)
	# 正滚着就走远：直接算到停
	var bowl := key_of("坡顶的小罐")
	await pass_by(bowl.x, true, func(): pass, 60.0, 6.0)
	ok(t.awake.has(bowl), "小罐没被踢动")
	main.enter_at("sand_huaishu/下街西口")
	main.snap_cam()
	await f(4)
	ok(t.awake.is_empty(), "走远了还在算 %d 件" % t.awake.size())
	# 换区域再回来（整个区域重建），再存成 json 读回来，都一样
	note = _note()
	main.memory = JSON.parse_string(JSON.stringify(main.memory))
	main.load_area("sand", "sand_yaopo/坡顶")
	_take()
	await f(20)
	ok(_note() == note, "换了区域、存档读回来变了\n  %s\n  %s" % [note, _note()])
	ok(key_of("坡顶裂了的大罐").gone and not town.has_prop("sand_yaopo/坡顶裂了的大罐"), "读回来大罐又好了")

## 停下来以后：roll 脚下正好一条影子，每条都贴着地、不多不少
func _shades_ok(when: String, roll: RefCounted) -> void:
	var all: Array = t.shades()
	ok(all.filter(func(s): return absf(s[0].x - t.position.x - roll.x) < 0.6 and s[1] == roll.pic.cells[roll._cell()][2] / 2.0).size() == 1, "%s，罐子脚下没有影子" % when)
	var off := 0
	for s in all:
		var g: float = t.floor_under(s[0].x - t.position.x, s[0].y - t.position.y - 3.0)
		if s[2] > 1.0 or absf(g - (s[0].y - t.position.y)) > 6.0: off += 1
	ok(off == 0, "%s，%d 条影子没贴地" % [when, off])
	var moved: int = t.near().filter(func(q): return not q.gone and (q.kind == "罐片" or q.rule.type == "piece" and absf(q.x - float(q.d.x)) >= 1.0 or q.rule.type == "jar" and q.mode != q.STAND)).size()
	ok(all.size() == moved, "%s，离开原位的 %d 件，影子 %d 条" % [when, moved, all.size()])

## 每件东西在哪、哪一格、碎没碎
func _note() -> String:
	var out := PackedStringArray()
	for q in t.things:
		if q.rule.type in ["piece", "jar"]: out.append("%s %s" % [q.key, "碎" if q.gone else "%d,%d,%d" % [q.x, q.y, q.turn]])
	out.sort()
	return "|".join(out)

# ---------------------------------------------------------------- 来回跑
func _laps() -> void:
	await at(1000)
	await f(30)
	var nodes := count(main.area)
	var things: int = t.things.size()
	var cost := []
	t.stats.us = []
	t.stats.most = 0
	for lap in 40:                       # 每趟只跑坡中间一大段，再跳几下
		p.sim = {"right": lap % 2 == 0, "left": lap % 2 == 1, "run": true}
		for i in 170:
			if i % 47 == 20: p.sim["jump"] = true
			if i % 47 == 40: p.sim.erase("jump")
			await f(1)
	p.sim = {}
	cost = t.stats.us.duplicate()
	await calm(func(): return t.awake.is_empty() and t.grains.is_empty(), 900)
	ok(t.awake.is_empty() and t.grains.is_empty(), "跑完还有东西在动 %d %d" % [t.awake.size(), t.grains.size()])
	ok(count(main.area) <= nodes, "节点从 %d 变成 %d" % [nodes, count(main.area)])
	var broke := 0
	for q in t.things: if q.rule.type == "jar" and q.gone: broke += 1
	ok(t.things.size() <= things + broke * 9, "东西越来越多 %d → %d" % [things, t.things.size()])
	for q in of("碎瓦"): ok(q.y < 700.0 and absf(q.y - t.floor_under(q.x, q.y)) <= 1.5, "%s 不在地上了 %s" % [q.key, Vector2(q.x, q.y)])
	cost.sort()
	print("TOUCH 40 趟：跟前最多 %d 件，每帧一般 %.2f 毫秒，百分之 99 在 %.2f 毫秒以内，最慢 %.2f 毫秒；碎了 %d 只罐子" % [t.stats.most, cost[cost.size() / 2] / 1000.0, cost[cost.size() * 99 / 100] / 1000.0, cost[-1] / 1000.0, broke])
	await at(1450)
	var t1 := Time.get_ticks_usec()
	var strips := 0
	for i in 200: strips = t.shades().size()
	print("TOUCH 影子 %d 条，拿一次 %.3f 毫秒" % [strips, (Time.get_ticks_usec() - t1) / 200000.0])
	if "--sun" in OS.get_cmdline_user_args(): ok(main.air.sun._more.any(func(c): return c.get_object() == t), "开了太阳光，没来拿影子")
	# 走远了不花时间
	main.enter_at("sand_huaishu/下街西口")
	main.snap_cam()
	await f(10)
	t.stats.us = []
	await f(60)
	ok(t.stats.us.is_empty(), "走远了每帧还在算")

func count(n: Node) -> int:
	var c := 1
	for q in n.get_children(): c += count(q)
	return c

# ---------------------------------------------------------------- 地图上还没摆的几种
func _extra() -> void:
	var any: Dictionary = t.spec.pics["碎瓦0"]
	# 木板：踩上去沉，外形跟着沉，碰撞线不动；从高处落沉得多、掉渣
	var gy := ground(1120)
	var plank: RefCounted = t.add({"kind": "木板", "x": 1120, "y": roundi(gy), "w": 60, "key": "试板"})
	var deep := []
	for h in [1.0, 120.0]:
		await at(1120, h)
		var most := [0, 0.0]
		for i in 90:
			await f(1)
			most[0] = maxi(most[0], plank.lv)
			if plank.lv > 0 and p.state == "ground": most[1] = maxf(most[1], p.look.position.y - roundf(p.lift + p.sink))
		deep.append(most[0])
		ok(is_equal_approx(most[1], float(most[0])), "木板沉 %d，外形跟着沉 %.1f" % [most[0], most[1]])
	ok(deep[0] >= 1 and deep[1] > deep[0], "木板沉得不对 %s" % [deep])
	ok(absf(p.position.y - t.position.y - gy) < 3.0, "踩沉的时候人的位置被动了")
	await at(1200)
	ok(await calm(func(): return plank.lv == 0 and plank.a == 0.0) < 300, "木板没弹回来")
	t.drop(plank)
	# 小虫：靠近就跑回缝里，过一会儿自己出来
	var bug: RefCounted = t.add({"kind": "小虫", "pic": "试虫", "x": 1250, "y": ground(1250), "hole": 1290, "key": "试虫"}) if t.spec.pics.has("试虫") else null
	if bug == null:
		t.spec.pics["试虫"] = {"cells": [any.cells[0], any.cells[1], any.cells[0], any.cells[1]], "idle": 2, "run": 2, "tight": 4}
		bug = t.add({"kind": "小虫", "pic": "试虫", "x": 1250, "y": ground(1250), "hole": 1290, "key": "试虫"})
	await at(1180)
	await f(30)
	ok(bug.mode == bug.OUT, "没人碰，小虫自己跑了")
	p.sim = {"right": true}
	await f(40)
	p.sim = {}
	await f(60)
	ok(bug.mode == bug.IN, "靠近了小虫没跑 %d" % bug.mode)
	await at(1080)
	ok(await calm(func(): return bug.mode == bug.OUT, 1200) < 1200, "小虫不回来了")
	t.drop(bug)
	# 鸟：吓飞，飞出画面，过一会儿飞回原处
	t.spec.pics["试鸟"] = {"cells": [any.cells[0], any.cells[1], any.cells[0], any.cells[1], any.cells[0], any.cells[1]], "idle": 2, "peck": 2, "fly": 2, "tight": 4}
	var bird: RefCounted = t.add({"kind": "鸟", "pic": "试鸟", "x": 1240, "y": ground(1240) - 30, "key": "试鸟"})
	await at(1120)
	await f(30)
	ok(bird.mode == bird.SIT, "没人碰，鸟自己飞了")
	p.sim = {"right": true, "run": true}
	var jump := [0.0, bird.p]
	for i in 40:
		await f(1)
		jump[0] = maxf(jump[0], bird.p.distance_to(jump[1]))
		jump[1] = bird.p
	p.sim = {}
	ok(bird.mode != bird.SIT, "跑过来鸟没飞")
	ok(jump[0] < 4.0, "鸟一帧挪了 %.1f 像素" % jump[0])
	await calm(func(): return bird.mode == bird.AWAY)
	ok(bird.mode == bird.AWAY, "鸟没飞出画面")
	await at(1120)
	ok(await calm(func(): return bird.mode == bird.SIT, 2400) < 2400 and bird.p == Vector2(bird.x, bird.y), "鸟没飞回来")
	t.drop(bird)
	# 水：走过有圈，滴水有圈，圈会散完
	var wy := roundi(ground(1062)) - 3
	var water: RefCounted = t.add({"kind": "水", "x": 1020, "x1": 1110, "y": wy, "ink": ["#9fb8b0", "#7f9890"], "drips": [{"x": 1100, "top": wy - 80, "every": 1.5}], "key": "试水"})
	var seen := [0, 0]
	await at(1030)
	p.sim = {"right": true}
	for i in 30:
		await f(1)
		seen[0] = maxi(seen[0], water.rings.size())
	p.sim = {}
	await at(1200)
	for i in 200:
		await f(1)
		seen[1] = maxi(seen[1], water.rings.size())
	ok(seen[0] >= 2 and seen[1] >= 1, "水里没有圈 %s" % [seen])
	water.d.drips = []
	ok(await calm(func(): return water.rings.is_empty()) < 200, "水圈散不完")
	t.drop(water)
	# 警察往响的地方看一眼
	var law: Node = main.people.law
	main.part = "morning"
	p.place(main.people.corner("sand_zhenxi") + Vector2(610, 401))
	main.patrol_on = true
	main.people.reset()
	main.snap_cam()
	await f(30)
	var cops: Array = law.police()
	ok(cops.size() > 0, "车马店的警察没上场")
	for c in cops.slice(0, 1):
		var spot: Vector2 = Vector2(c._x + 40.0, float(c.ground_fn.call(c._x + 40.0)))
		c._bored = 0.0
		t.noise(spot.x - t.position.x, spot.y - t.position.y, 120.0)
		ok(c.peek > 0.0 and c._peek_to == 1 and c.state == c.CALM, "响了一声，警察没往那边看")
	await _ring_test()

## 在一整圈的地图里也认得出她在哪一头：现在的正式地图没有绕圈的，只查不绕圈时没挪
func _ring_test() -> void:
	ok(t.position == t._at, "不绕圈的地图，节点被挪了")
	await f(1)

# ---------------------------------------------------------------- 录一段
## film=<x>,<h>,<帧数>,<第几帧按什么>…  例：film=1100,1,200,0:right+run,60:right+run+jump,90:right
func _film(what: String) -> void:
	var a := what.split(",")
	await at(float(a[0]), float(a[1]))
	var plan := {}
	for s in a.slice(3): plan[int(s.get_slice(":", 0))] = s.get_slice(":", 1).split("+", false)
	var out := []
	for i in int(a[2]):
		if plan.has(i):
			p.sim = {}
			for k in plan[i]: p.sim[k] = true
		await f(1)
		if i % 3: continue                      # 每秒 20 张
		t.rec = []
		t._draw_deep()
		var deep: int = t.rec.size()
		t.paint(t._back, false)
		t.paint(t._front, true)
		var draws := []
		for r in t.rec:
			if r[0] == "pic": draws.append(["pic", [r[1].position.x, r[1].position.y, r[1].size.x, r[1].size.y], [r[2].x, r[2].y], r[3], r[4]])
			else: draws.append(["dot", [r[1].position.x, r[1].position.y, r[1].size.x, r[1].size.y], r[2].to_html(false), false, r[4]])
		t.rec = null
		var props := []
		for q in t.things:
			if q.get("_idx") == null or q._idx < 0 or q._node == null or q.gone: continue
			var c: Array = q.pic.cells[q._cell()]
			props.append([c.slice(0, 4), [q._node.position.x - t.position.x, q._node.position.y - t.position.y]])
		var l: Node2D = p.look
		var im: Image
		if l.get("shade_img") != null:          # 新画法（look_octo_new.gd，--newocto）：她和影子，已经叠好翻好的两张
			im = l.shade_img.duplicate()
			im.blend_rect(l.img, Rect2i(Vector2i.ZERO, l.img.get_size()), Vector2i.ZERO)
		else:                                   # 原来的画法（look_octo.gd）：图集里现在这一格
			im = l._sheet_img.get_region(Rect2i(l._spr.region_rect))
			if l._spr.flip_h: im.flip_x()
		im.save_png("user://film_%03d.png" % (i / 3))
		var spot: Vector2 = l._spr.global_position - t.position
		out.append({"cam": [t.view.position.x, t.view.position.y], "deep": deep, "deep_x": t._deep.position.x if t._deep else 0.0, "draws": draws, "props": props, "her": [spot.x, spot.y]})
	FileAccess.open("user://film.json", FileAccess.WRITE).store_string(JSON.stringify(out))
	print("FILM ", ProjectSettings.globalize_path("user://film.json"), " ", out.size())
