extends Node
## 帝国警察的公家事：谁跟谁一组、时间表、哨声传给谁、抓到以后送到哪、查人的桌子；还有能偷东西的摊子。people.gd 建一个。
## 单个警察怎么想在 police.gd，偷窃小游戏在 steal_game.gd，摊前说话在 stall_talk.gd，包和「偷来的」标记在 economy.gd。
##
## 数据是星球（或者自测地图的 cast）里的 police，坐标和 patrols 一样写块内的：
##   officers [{id, type "beat" 巡逻 / "check" 查人 / "boss" 管事, who 长相, zone 哪一片, pair 同一组写同一个名字,
##              posts [{when [哪几段], area 块, at, y, from, to, facing, act, house, keep [最远追到哪]}]}]   没有这一段的 post = 这时候不在
##       act：walk / stand / sit 看得见；nap 睡着、busy 低头数东西 看不见（附近吹哨会醒）
##   tables [{id, zone, area, at [左上角], size [w, h], slots [[x, y]…]}]     扣下的东西摆在这里，每片一张
##   out    [{zone, area, at, y, facing}]                                     被抓了在这里放下，每片一个
##   flags  [{area, at 旗杆落地的地方, y}]
##   stalls [{id, owner economy.json 里的人, area, at 摊主站哪, y, stand 她站哪, bag [x, y], when}]
## 一天四段：main.set_part() 换一段，people.reset() 会叫 reset()，这里照新的一段重排。

const ECONOMY := preload("res://planets/scripts/economy.gd")
const TALK := preload("res://planets/scripts/stall_talk.gd")
const STEAL := preload("res://planets/scripts/steal_game.gd")
const TETHER := preload("res://planets/scripts/tether.gd")
const JAR_SHOW := preload("res://planets/scripts/jar_show.gd")
const NEST := preload("res://planets/scripts/nest.gd")
const PICKINGS := preload("res://planets/scripts/pickings.gd")
const EARS := preload("res://planets/scripts/ears.gd")
const DRONE := preload("res://planets/scripts/drone.gd")
const SLIDER := preload("res://planets/scripts/slider.gd")
const LEAF := preload("res://planets/scripts/leaf_hide.gd")
const SCALE := preload("res://planets/scripts/big_scale.gd")
const DRINKER := preload("res://planets/scripts/drinker.gd")
const CELLAR := preload("res://planets/scripts/cellar_door.gd")
const STABLE := preload("res://planets/scripts/stable_door.gd")
const WET := preload("res://planets/scripts/wet_gate.gd")
const CART := preload("res://planets/scripts/jar_cart.gd")
const LID := preload("res://planets/scripts/lid.gd")
const GAP := 34.0                    # 一组两个人隔多远
const LEG := 150.0                   # 走多远停一下回头看
const WALK_OFF := 1.2                # 拎着走几秒，画面才暗下去
const NEAR_OUT := 90.0               # 落点这么近就一路拎过去，不暗

var main: Node
var eco: RefCounted                  # 整个游戏就这一份包
var beats := {}                      # 组名 → Beat
var tables: Array[Dictionary] = []   # {key, zone, rect, slots, icons}
var outs: Array[Dictionary] = []     # {zone, at, facing}
var stalls: Array[Dictionary] = []   # {id, owner, at, y, stand, bag, zone}
var truce := 0.0                     # 刚被放下：这么多秒没人看她
var carrying: Node2D                 # 正拎着她的那个
var slider: Node2D                   # 葡萄桥绳子上的滑子，见 slider.gd。没有凉沟就没有
var slider_wire: Node2D              # 鼓楼斜绳上那只
var slider_top: Node2D               # 老吊桥上头那只：西头打了结就过不来（can_tie()、come()，opens.gd 问）
var drones: Array = []               # 几只飞碟，跟着区域一起放掉。见 drone.gd、data/drones.json。不写类型：里头可能有刚放掉的
var drone: Node2D:                   # 压得最重的那只；都离得远就是第一只
	get:
		var best: Node2D = null
		for d in drones: if is_instance_valid(d) and (best == null or d.press > best.press): best = d
		return best
var ride: Node2D                     # 正带着她走、灯照得到的东西（吊粮袋）：她骑上去写进来，放手叫 let_go()
var scale: Node2D                    # 趴在牌坊上的大秤，见 big_scale.gd
var cellar: Node2D                   # 水窖后门，见 cellar_door.gd
var lid: Node2D                      # 坐在窑坡大烟囱上的那只飞碟，见 lid.gd。data/lid.json 的 on 关着就没有
var stable: Node2D                   # 车马店边上那扇小门，牛顶着，见 stable_door.gd
var wet: Node2D                      # 坑壁上的湿印子、岔渠底的闸板，见 wet_gate.gd
var cam_off := Vector2.ZERO          # 镜头挪开多少（main._cam_target 加上）
var talk: Node2D
var game: Control                    # 偷窃小游戏，开着的时候才有
var ears: Node2D                 # 暗渠里的小耳朵（ears.gd）
var drinker: Node2D              # 塌井里大喝水的（drinker.gd）
var big_ear: Node2D              # 凉沟楼梯上的大耳朵（big_ear.gd）
var flood: Node2D                # 渠尾涨水（flood.gd）
var _breath := {}                # 大喝水的一口气几秒，抄自 data/ears.json
var tether: Node2D               # 赶集路的飞碟怎么清（tether.gd）；图没到就没有，路是通的
var _opened: int = -1             # 上一帧打通了几处：多了一处，该来的飞碟来、该走的走
var cart: Node2D                 # 滚叔的大缸和小职员的章（jar_cart.gd）；图没到就没有
var nests: Dictionary = {}       # 哪只飞碟 → 它的窝（nest.gd）；窝一整天都在，飞碟不在也在
var risen: Array[String] = []    # 今天早上已经醒过的飞碟。每个早上只醒一次
var jar_show: Node2D             # 赶集路的罐蟹（jar_show.gd），演过就没有了
var pickings: Node2D             # 三处偷（pickings.gd），没有就照平常算
var _startled: Node2D            # 她正抬头看哪只飞碟
var _startle: float = 0.0        # 还看几秒
var cue := "plain"               # 那一下他看不看得见：blind / plain / stare。包拉开的头一秒演出来
var edge := 0.75                 # 选「偷」那一下他走神几成
var at_stall := {}                   # 正在哪个摊前
var caught_n := 0                    # 被抓了几次（自测看）
var nabbed: int = 0                  # 今天给飞碟抓了几次，五只合着记：第二次起抓得快。睡一觉从头数
var wary: bool = false               # 今天从扣东西的桌上拿过：飞碟每趟在桌子上头多停一会儿。睡一觉就忘
var whistles := 0
var _black := Color.BLACK             # 暗下去之前那块布是什么颜色
var _run := 0                        # 正在演的过场是第几次。换时段、换区域时加一，演到一半的就停下
var _claimed: Array = []             # 刚有人凑近看过的地方 [x, 到什么时候]
var _icons: Node2D                   # 正在飞的小东西
var _desks: Node2D                   # 查人的坐的凳子、面前的桌子，和桌上摆的东西。在人后面
var _seats: Array = []               # [贴图, 左上角, 翻面]：街上的凳子和桌子
var _shims: Array = []               # 桌腿底下垫的砖
var _indoor: Node2D                  # 屋里的凳子：在前墙后面，进了屋才看得见
var _indoor_seats: Array = []
var _flags: Array = []               # 旗杆落地的地方
var _flying: Array = []              # 正在飞的小东西 {tex, from, to, t, sec}
var _cam_to := Vector2.ZERO
var _cam_v := Vector2.ZERO
var cam_away := Vector2.INF            # 黑场里切去桌子看一眼（drone.gd 的 _tour）：镜头就钉在那儿，不走弹簧
var _new_road := {}                  # 刚打通一处，镜头正让一眼：{off 挪几像素, sec 停几秒, wait 还肯等她几秒, t, k 让了几成}

# ================================================================ 时间表
## 一组人的时间表：一段一段，走完从头再来。所有人都是「现在第几秒」的函数，没有别的状态
class Beat:
	var segs: Array = []                 # {sec, u0, u1, faces [每个人], steps [每个人]}
	var total := 0.0
	var t := 0.0
	var n := 1
	var still := 0.0                     # 不走动的站在哪
	var men := {}                        # 第几个 → 在场的人

	func add(sec: float, u0: float, u1: float, faces: Array, steps: Array) -> void:
		segs.append({"sec": sec, "u0": u0, "u1": u1, "faces": faces, "steps": steps, "from": total})
		total += sec

	func _seg() -> Dictionary:
		var at := fposmod(t, total)
		for s in segs: if at < s.from + s.sec: return s
		return segs[-1]

	func x_of(i: int) -> float:
		var s := _seg()
		var u := lerpf(s.u0, s.u1, clampf((fposmod(t, total) - s.from) / s.sec, 0.0, 1.0))
		return u + (GAP if n == 2 and i == 0 else 0.0)

	func now(i: int) -> Dictionary:
		var s := _seg()
		return {"facing": s.faces[i], "step": s.steps[i], "speed": absf(s.u1 - s.u0) / s.sec}

	## 有没有哪个同伴正被惊动
	func startled(me: Node2D) -> Node2D:
		for m in men.values():
			if m != me and is_instance_valid(m) and (m.state != m.CALM or m.peek > 0.0): return m
		return null

	func tick(dt: float) -> void:
		for m in men.values(): if is_instance_valid(m) and (m.state != m.CALM or m.peek > 0.0): return
		t += dt

## 巡逻：甲在 u + 34，乙在 u。往哪边走，那边的人就是前面那个
static func walk_beat(from: float, to: float, n: int, r: Dictionary) -> Beat:
	var b := Beat.new()
	b.n = n
	var P := POLICE.PAUSE
	var T := POLICE.TURN
	var H := POLICE.HOLD
	var W := POLICE.WALK
	var end := to - (GAP if n == 2 else 0.0)
	for dir in [1, -1]:
		var a := from if dir > 0 else end
		var z := end if dir > 0 else from
		var front := 0 if dir > 0 or n == 1 else 1
		var rear := 1 - front if n == 2 else front
		var both := func(v) -> Array: return [v, v]
		var one := func(i: int, v, rest) -> Array: return [v if i == 0 else rest, v if i == 1 else rest]
		var legs := maxi(1, roundi(absf(z - a) / LEG))
		for k in legs:
			var u0 := lerpf(a, z, float(k) / legs)
			var u1 := lerpf(a, z, float(k + 1) / legs)
			b.add(maxf(absf(u1 - u0) / float(r.walk), 0.01), u0, u1, both.call(dir), both.call(W))
			if k == legs - 1: break
			b.add(float(r.pause), u1, u1, both.call(dir), both.call(P))              # 后面那个回头看身后，前面的接着看前面
			b.add(float(r.turn), u1, u1, both.call(dir), one.call(rear, T, H))
			b.add(float(r.glance), u1, u1, one.call(rear, -dir, dir), both.call(H))
			b.add(float(r.turn), u1, u1, one.call(rear, -dir, dir), one.call(rear, T, H))
		b.add(float(r.pause), z, z, both.call(dir), both.call(P))                       # 到头：一个先转，另一个等他转好了再转
		b.add(float(r.turn), z, z, both.call(dir), one.call(front, T, H))
		if n == 2:
			b.add(float(r.pause), z, z, one.call(front, -dir, dir), both.call(H))
			b.add(float(r.turn), z, z, one.call(front, -dir, dir), one.call(rear, T, H))
		b.add(0.2, z, z, both.call(-dir), both.call(P))
	return b

## 守着不走的
static func post_beat(at: float, facing: int, act: String, r: Dictionary) -> Beat:
	var b := Beat.new()
	b.still = at
	var add := func(sec: float, f: int, s: int) -> void: b.add(sec, at, at, [f, f], [s, s])
	match act:
		"nap": add.call(10.0, facing, POLICE.NAP)
		"busy": add.call(10.0, facing, POLICE.BUSY)
		"sit":
			add.call(float(r.hold), facing, POLICE.HOLD)
			add.call(float(r.pre), facing, POLICE.PRE)
			add.call(float(r.stamp), facing, POLICE.BUSY)
		_:
			for k in [[facing, float(r.hold)], [-facing, float(r.hold) * 0.6]]:
				add.call(k[1], k[0], POLICE.HOLD)
				add.call(float(r.pre), k[0], POLICE.PRE)
				add.call(float(r.turn), k[0], POLICE.TURN)
	return b

const POLICE := preload("res://planets/scripts/police.gd")

# ================================================================ 摆场
func _ready() -> void:
	name = "Law"
	eco = ECONOMY.new()
	eco.new_game("canyon")
	if "eco" in main: main.eco = eco              # 别的脚本从 main.eco 拿
	process_physics_priority = -1                 # 时间表先走，人再照着走
	_boot.call_deferred()

## 自测：--lawtest=sight / chase / caught / ways / steal
func _boot() -> void:
	for a in OS.get_cmdline_user_args():
		if not a.begins_with("--lawtest"): continue
		var t: Node = load("res://planets/scripts/law_selftest.gd").new()
		t.main = main
		t.law = self
		add_child(t)
		t.call_deferred("run")
		return

func _exit_tree() -> void:
	_pics.clear()                                 # 共用的图放掉，不然退出时引擎会报还有东西没放
	_flag.clear()

func book() -> Dictionary:
	var from: Dictionary = main.world.planets.get(main.planet_of.get(main.area.id, ""), {})
	if not main.area.book.get("cast", {}).is_empty(): from = main.area.book.cast
	return from.get("police", {})

func _now(s: Dictionary) -> bool:
	return not s.has("when") or main.part in s.when

## 这一段谁当班，每人一条，坐标还是块内的。people.gd 拿去换算、上场
func on_duty() -> Array:
	var out := []
	if _no_men(): return out
	var seen := {}
	for o in book().get("officers", []):
		for p in o.get("posts", []):
			if not _now(p): continue
			var q: Dictionary = o.duplicate()
			q.erase("posts")
			q.merge(p, true)
			q["kind"] = "police"
			q["group"] = str(o.get("pair", o.id))
			q["i"] = int(seen.get(q.group, 0))
			var faces: Array = main.world.police_rules.who[o.type]        # 两人一组的一人一张脸
			q["who"] = str(o.get("who", faces[q.i % faces.size()]))
			seen[q.group] = q.i + 1
			out.append(q)
			break
	for q in out: q["n"] = mini(2, seen[q.group])
	return out

func _slide(a: Node2D, which: String) -> Node2D:
	var s: Node2D = SLIDER.new()
	a.add_child(s)
	if s.build(self, which): return s
	s.free()
	return null

## 会睡的几只，窝先搭好。清掉的没有窝
func _nest(a: Node2D) -> void:
	nests = {}
	for q: Dictionary in (JSON.parse_string(FileAccess.get_file_as_string(DRONE.LIST)) as Dictionary).list:
		if not NEST.has(str(q.id)) or main.flag(str(q.get("gone", ""))): continue
		var n: Node2D = NEST.new()
		a.add_child(n)
		n.build(main, str(q.id), str(q.get("gone", "")))
		nests[str(q.id)] = n

## 刚建好的飞碟：给它窝，该睡的趴下
func _tuck(d: Node2D) -> void:
	d.nest = nests.get(str(d.rule.id))
	if d._sleepy(): d.nap()

## 这一段该有哪几只
func _saucers() -> Array:
	return ((JSON.parse_string(FileAccess.get_file_as_string(DRONE.LIST)) as Dictionary).list + LID.saucer()).filter(func(q): return (_now(q) or not _errand(q).is_empty()) and (not q.has("if") or main.flag(str(q["if"]))) and not main.flag(str(q.get("gone", ""))))

## 这会儿要不要照 while 那条路飞：托了她去拿章，还没拿到。大缸没建（图没到）就没有这回事
func _errand(q: Dictionary) -> Dictionary:
	return q["while"] if q.has("while") and is_instance_valid(cart) and cart.on() else {}

## 该换路的飞碟，出了镜头再换
func _errands() -> void:
	for d: Variant in drones:
		if not is_instance_valid(d) or not d.own_.has("while"): continue
		var to: Dictionary = _errand(d.own_)
		if to.is_empty() != d.rule.has("steady") or d.state != d.FLY: continue
		var free := func(x: float) -> bool: return not Rect2(main.cam_pos, main.VIEW).grow(110.0).has_point(Vector2(x, d.home.y + float(d.rule.lens_y)))
		if not free.call(d.at.x): continue
		if to.is_empty() and not _now(d.own_): d.queue_free()              # 这一段本来没有它，办完事就走
		elif free.call(d.starts(to)): d.reroute(to)

## 换时段：该走的走，该来的来，一直在的接着飞。天自己往下走的时候，还看得见的、灯还压着她的先不走，来的也不在眼前冒出来。返回还有没有没换的
func _shift_change(a: Node2D) -> bool:
	var want: Array = _saucers()
	var kept := []
	var left := false
	for d in drones:
		if not is_instance_valid(d): continue
		var i: int = want.find_custom(func(q): return q.id == d.rule.id)
		if i < 0 and not _now(d.own_) and (main.day.on and d.press > 0.0 or main.day.sees(Rect2(d.at.x - 120.0, d.home.y + float(d.rule.lens_y) - 60.0, 240.0, 320.0))):
			kept.append(d)
			left = true
		elif i < 0 and d.state == d.DOWN: kept.append(d)                      # 刚栽下来，天正亮回来：它自己走
		elif i < 0: d.queue_free()
		else:
			want.remove_at(i)
			kept.append(d)
	drones = kept
	for q: Dictionary in want:
		if q.has("lens_y") and main.day.sees(Rect2(a.book.home_at.x + float(q.start) - 120.0, a.book.home_at.y + float(q.lens_y) - 60.0, 240.0, 320.0), 160.0):
			left = true
			continue
		var d: Node2D = DRONE.new()
		a.add_child(d)
		d.build(self, q)
		_tuck(d)
		drones.append(d)
	return left

## 几只飞碟各有多重，取最重的推给 air（灯、长影子、布、人、声音都读它）
var gone_x := 0.0                   # 压得最重的那只这会儿在哪，世界坐标
var gone_way := 1                    # 压得最重的那只往哪边走：它走了，头一个探头的先看那边（crowd.gd、resident.gd）
func weigh() -> void:
	if not is_instance_valid(main.air): return
	var k := 0.0
	var hush := 0.0
	for d in drones:
		if not is_instance_valid(d): continue
		if d.press > k:
			gone_way = d.heading()
			gone_x = d.at.x
		k = maxf(k, d.press)
		hush = maxf(hush, d.quiet)
	main.air.press_to(k)
	main.air.hush = hush

## 新画面里不放人形的警察，全是飞碟（作者：外星球不画人）。旧画面和警察的自测照旧
func _no_men() -> bool:
	return main.newlook and not Array(OS.get_cmdline_user_args()).any(func(q): return q.begins_with("--lawtest"))

## 飞碟：新画面、主角会躲的时候才有。换时段它接着飞，换区域才重来
## 大秤和水窖后门也在这儿建。自测不放（--nopatrol、--lawtest=…、--nodrone），路都是通的
func _fly() -> void:
	var a: Node2D = main.area
	if a != null and drones.any(func(d): return is_instance_valid(d) and d.get_parent() == a):
		_shift_change(a)
		if main.busy and main.fade.modulate.a >= 0.95:           # 她睡着了（day.gd），全黑着
			risen.clear()
			nabbed = 0
			wary = false
			for d in drones: if is_instance_valid(d): d.overnight()
		return
	drones.clear()
	_opened = -1                                # 全建完再对一遍该来谁：守桌子的那只要等大缸建好才知道来不来
	slider = null
	slider_wire = null
	slider_top = null
	scale = null
	tether = null
	cellar = null
	stable = null
	lid = null
	wet = null
	pickings = null
	cart = null
	ears = null
	drinker = null
	big_ear = null
	flood = null
	if a == null or a.stream == null or not main.newlook or not main.patrol_on or not main.player.look.can_hide(): return
	if Array(OS.get_cmdline_user_args()).any(func(q): return q == "--nodrone" or q.begins_with("--lawtest")): return
	if not a.stream.blocks.any(func(b): return b.id == "sand_ganji"): return
	slider = _slide(a, "vine")
	if slider != null and ResourceLoader.exists(LEAF.KIT + "半枯_前_抖.png"):      # 图还没导入就先不建
		slider.leaves = LEAF.new()
		a.add_child(slider.leaves)
		slider.leaves.build(self, slider)
	slider_wire = _slide(a, "wire")
	slider_top = _slide(a, "top")
	_nest(a)
	for q: Dictionary in _saucers():
		var d: Node2D = DRONE.new()
		a.add_child(d)
		d.build(self, q)
		_tuck(d)
		drones.append(d)
	tether = TETHER.new()
	a.add_child(tether)
	if not tether.build(self):
		tether.free()
		tether = null
	var jar: Node2D = JAR_SHOW.new()            # 牛西边的罐子，演一回自己走掉
	a.add_child(jar)
	if jar.build(self): jar_show = jar
	else: jar.free()
	scale = SCALE.new()
	a.add_child(scale)
	scale.build(self)
	cellar = CELLAR.new()
	a.add_child(cellar)
	cellar.build(self)
	stable = STABLE.new()
	a.add_child(stable)
	stable.build(self)
	lid = LID.new()
	a.add_child(lid)
	if not lid.build(self):
		lid.free()
		lid = null
	wet = WET.new()
	a.add_child(wet)
	wet.build(self)
	pickings = PICKINGS.new()
	a.add_child(pickings)
	pickings.build(self)
	cart = CART.new()
	a.add_child(cart)
	if not cart.build(self):
		cart.free()
		cart = null
	drinker = DRINKER.new()                                   # 小耳朵要问它堵没堵，先建它
	a.add_child(drinker)
	drinker.build(self)
	ears = EARS.new()
	a.add_child(ears)
	ears.build(self)
	var listener: GDScript = load("res://planets/scripts/big_ear.gd") if ResourceLoader.exists("res://planets/art/newlook/big_ear/听_朝下.png") else null      # 不 preload：它编不过也不连累这里
	if listener != null and listener.can_instantiate():
		big_ear = listener.new()
		a.add_child(big_ear)
		big_ear.build(self)
	var tide: GDScript = load("res://planets/scripts/flood.gd") if ["石墩", "螃蟹", "渠_噪", "渠_纹"].all(func(n: String) -> bool: return ResourceLoader.exists("res://planets/art/newlook/flood/%s.png" % n)) else null
	if tide != null and tide.can_instantiate():
		flood = tide.new()
		a.add_child(flood)
		flood.build(self)

## 大喝水的堵住了没有：正憋着，或者已经瘫了
func choked() -> bool:
	if is_instance_valid(drinker): return drinker.choked()
	if _breath.is_empty(): _breath = EARS.book().breath
	return main.flag(str(_breath.gone))

## 大喝水的这一口在打瞌睡，不吼
func napping() -> bool:
	return is_instance_valid(drinker) and drinker.napping()

## 哪只飞碟的灯正到 x（世界坐标）那儿：摊主缩着、眼睛不看摊子（drone.gd 的 looms）
func looming(x: float) -> bool:
	return drones.any(func(d: Variant) -> bool: return is_instance_valid(d) and d.looms(x))

## 大喝水的这会儿是不是在吼：一口气九秒半，最后四秒。要挑它吼的时候做的事都问这个（小耳朵、短井的梯子）
func roaring() -> bool:
	if _breath.is_empty(): _breath = EARS.book().breath
	return not choked() and not napping() and EARS.breath(_breath, main.clock) >= float(_breath.suck) + float(_breath.stop)

## 这个路口现在走不走得过去（main.gate_now 问）
func shut(gate: Dictionary) -> bool:
	return is_instance_valid(cellar) and cellar.shut(gate) or is_instance_valid(stable) and stable.shut(gate) or is_instance_valid(lid) and lid.shut(gate)

func reset() -> void:
	_run += 1
	_fly()
	if carrying:                                  # 正拖着她的人要被收走了：当场放开
		var p: CharacterBody2D = main.player
		carrying = null
		p.carried = false
		p.carry_fn = Callable()
		p.frozen = false
		p.place(p.position + Vector2(0, -1))
		main.busy = false
		main.fade.modulate.a = 0.0
		main.fade.color = _black
	beats.clear()
	tables.clear()
	outs.clear()
	stalls.clear()
	_claimed.clear()
	truce = 0.0
	_restock_ten()
	_late(false)
	for n in [_icons, _desks, _indoor]:           # 先藏起来：这一帧它还会再画一次，那时 _desks 已经是新的了，会画错地方
		if is_instance_valid(n):
			n.hide()
			n.queue_free()
	_icons = null
	_desks = null
	_seats.clear()
	_shims.clear()
	_indoor = null
	_indoor_seats.clear()
	_flags.clear()
	if main.area == null or book().is_empty(): return
	_icons = Node2D.new()
	_icons.name = "Flying"
	_icons.z_index = main.area.chen_z - 1
	_icons.draw.connect(_draw_icons)
	main.area.add_child(_icons)
	_desks = Node2D.new()
	_desks.name = "Tables"
	_desks.z_index = main.people._z({})
	_desks.draw.connect(_draw_desks)
	main.area.add_child(_desks)
	var sitters: Array = main.people.specs("police")
	for q in sitters: _list_seat(q)
	if not _indoor_seats.is_empty():
		_indoor = Node2D.new()
		_indoor.name = "Stools"
		_indoor.z_index = main.people._z({"house": ""})
		_indoor.draw.connect(func(): _draw_seats(_indoor, _indoor_seats))
		main.area.add_child(_indoor)
	var b := book()
	for s in b.get("flags", []):
		var o: Vector2 = main.people.corner(s.area)
		if o.x != INF: _flags.append(o + Vector2(s.at, s.y))
	for s in b.get("tables", []):
		var o: Vector2 = main.people.corner(s.area)
		if o.x == INF: continue
		tables.append({"key": "%s/%s" % [s.area, s.id], "zone": str(s.get("zone", "")), "rect": Rect2(o + main.area.v(s.at), main.area.v(s.size)),
			"slots": s.slots.map(func(p): return o + main.area.v(p)), "shown": {}, "due": {}, "late": 0.0, "bell": false})
		_list_desk(tables[-1].rect, b, s)
	for s in b.get("out", []):
		var o: Vector2 = main.people.corner(s.area)
		if o.x != INF: outs.append({"zone": str(s.get("zone", "")), "at": o + Vector2(s.at, s.y), "facing": int(s.get("facing", 1))})
	stalls.assign(_stalls())
	if is_instance_valid(scale): stalls.append(scale.stall())          # 卖水的

## 这一段开着的摊子
func _stalls() -> Array:
	var out := []
	for s in book().get("stalls", []):
		var o: Vector2 = main.people.corner(s.area)
		if o.x == INF or not _now(s) or main.eco.late(str(s.owner)) or main.area.shifts != null and main.area.shifts.shut(str(s.owner)): continue      # 早上还没摆出来的，不能买也不能偷
		out.append({"id": "%s/%s" % [s.area, s.id], "owner": str(s.owner), "at": o.x + s.at, "y": o.y + s.y, "stand": o.x + s.stand, "bag": o + main.area.v(s.bag)})
	return out

## 偷十回开着：换过货的那几家换上（卖布的多两块布、一颗扣子）
func _restock_ten() -> void:
	var all: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(PICKINGS.DATA))
	if main.newlook and bool(all.get("ten", false)): eco.restyle("canyon", all.get("ten_goods", {}))
	_day_goods(all.get("day_goods", {}))

## 从第几天起多几样货（pickings.json 的 day_goods）。天数到了、先做过 need 那件事，才换。need 是旗子不是人，交给 restyle 之前摘掉
func _day_goods(book_: Dictionary) -> void:
	var today := int(main.memory.get("slept", 0)) + 1
	for from: String in book_:
		var who: Dictionary = book_[from].duplicate()
		var need := str(who.get("need", ""))
		who.erase("need")
		if today >= int(from) and (need == "" or main.flag(need)): eco.restyle("canyon", who)

## 昨天被她偷光货的：早上人不来、货不摆，只剩架子（economy.gd 的 late）；晌午了，那块地方出了镜头他才来，带着新货。
## 人看 world.json 的 unless，摊上那几层看 stream.gd 的 unless，都认 late_<谁> 这个旗子；他没来才有的（扎起来的棚布、光绳头、草席帘）认 here_<谁>。返回还有没有该来还没来的
func _late(hidden: bool) -> bool:
	var left := false
	for s: Dictionary in book().get("stalls", []):
		var o := str(s.owner)
		var key := "late_" + o
		var corner: Vector2 = main.people.corner(s.area)
		if main.eco.late(o) and (main.part != "morning" or not main.newlook):
			left = true
			if hidden and corner.x != INF and main.day.sees(Rect2(corner.x + float(s.at) - 70.0, corner.y + float(s.y) - 110.0, 160.0, 120.0)): continue
			main.eco.arrive(o)
			if main.area.town: main.area.town.set_part()
		var off: bool = main.eco.late(o)
		if off and main.area.stream:
			var layers: Array = (JSON.parse_string(FileAccess.get_file_as_string(PICKINGS.DATA)) as Dictionary).late.get(o, [])
			for w: Dictionary in main.area.stream.wides: if str(w.spec.get("layer", "")) in layers: w.spec["unless"] = key
		if main.flag(key) != off: main.set_flag(key, off)
		if main.flag("here_" + o) == off: main.set_flag("here_" + o, not off)      # 反过来的一面：只在他没来的时候才有的图，写 unless: here_<谁>
	return left

## 天自己往下走的时候（day.gd）：摊子和飞碟出了镜头才换。返回还有没有没换的
func turn_over() -> bool:
	var left := is_instance_valid(scale) and _shift_change(main.area)          # 有大秤的那张图才有飞碟
	left = _late(true) or left
	var want := _stalls()
	var has := func(all: Array, id: String) -> bool: return all.any(func(q): return q.id == id)
	var table: Array = book().get("stalls", []).map(func(s): return "%s/%s" % [s.area, s.id])
	var seen := func(s: Dictionary) -> bool: return main.day.sees(Rect2(s.at - 30.0, s.y - 60.0, 60.0, 64.0))
	for s in stalls.duplicate():
		if has.call(want, s.id) or not s.id in table: continue          # 卖水的不归这张表
		if seen.call(s): left = true
		else: stalls.erase(s)
	for s in want:
		if has.call(stalls, s.id): continue
		if seen.call(s): left = true
		else: stalls.append(s)
	return left

## 打通了：镜头平着滑过去 off 那么远，停 sec 秒，再滑回来。等她站定了才让（最多等 wait 秒，一直在走就算了）；让着的时候她一按键，马上还给她
func let_see(off: Vector2, sec: float, wait := 2.5) -> void:
	_new_road = {"off": off, "sec": sec, "wait": wait, "t": 0.0, "k": 0.0}

func _seeing(dt: float) -> Vector2:
	if main.fade.modulate.a > 0.9: _new_road = {}          # 黑场了，换地方了
	if _new_road.is_empty(): return Vector2.ZERO
	var p: CharacterBody2D = main.player
	var idle: bool = p.axis() == 0 and not ["jump", "hide", "up", "down", "interact"].any(func(a: String) -> bool: return p._held(a)) and carrying == null and _cam_to == Vector2.ZERO
	if float(_new_road.t) <= 0.0 and not idle:
		_new_road.wait -= dt
		if float(_new_road.wait) <= 0.0: _new_road = {}
		return Vector2.ZERO
	if not idle: _new_road.t = maxf(float(_new_road.t), 0.8 + float(_new_road.sec))
	_new_road.t += dt
	var there: bool = float(_new_road.t) < 0.8 + float(_new_road.sec)
	_new_road.k = move_toward(float(_new_road.k), 1.0 if there else 0.0, dt / (0.8 if there or idle else 0.45))
	var out: Vector2 = Vector2(_new_road.off) * smoothstep(0.0, 1.0, float(_new_road.k))
	if not there and float(_new_road.k) <= 0.0: _new_road = {}
	return out

## 警察上场：认自己的组
func join(o: Node2D, spec: Dictionary) -> void:
	if not _guard_air:
		_guard_air = preload("res://planets/scripts/guard_air.gd").new()
		add_child(_guard_air)
	var g := str(spec.group)
	if not beats.has(g):
		var r: Dictionary = o.rule
		if o.act == "walk":                                    # 看这一段在做什么，不看他是哪种：巡逻的也会去睡午觉
			var b := walk_beat(minf(spec.from, spec.to), maxf(spec.from, spec.to), int(spec.n), r)
			var best := [INF, 0.0]
			for k in int(b.total / 0.2):                 # 从数据里写的地方、写的方向开始走
				b.t = k * 0.2
				var d := absf(b.x_of(0) - float(spec.at)) + (0.0 if b.now(0).facing == int(spec.get("facing", 1)) and b.now(0).step == POLICE.WALK else 1000.0)
				if d < best[0]: best = [d, b.t]
			b.t = best[1]
			beats[g] = b
		else: beats[g] = post_beat(float(spec.at), int(spec.get("facing", 1)), o.act, r)
	o.beat = beats[g]
	o.who_i = int(spec.i)
	o.beat.men[o.who_i] = o
	o._calm_now()

func police() -> Array:
	return main.patrols.filter(func(p): return is_instance_valid(p) and p is POLICE)

func table_of(zone: String) -> Dictionary:
	for t in tables: if t.zone == zone: return t
	return {}

func out_of(zone: String) -> Dictionary:
	for t in outs: if t.zone == zone: return t
	return {}

# ================================================================ 每帧
func _physics_process(dt: float) -> void:
	if main.area == null: return
	if main.memory.opened.size() != _opened:
		_opened = main.memory.opened.size()
		if drones.any(func(d): return is_instance_valid(d) and d.get_parent() == main.area): _shift_change(main.area)
	_errands()
	for b in beats.values(): b.tick(dt)
	if main.player.duck and not _may_duck(): main.player.duck = false
	if carrying == null: truce = maxf(truce - dt, 0.0)
	_claimed = _claimed.filter(func(c): return c[1] > main.clock)
	# 镜头：带弹簧的平滑，起步和停下都是慢的
	var up: float = scale.look_up() if is_instance_valid(scale) else 0.0          # 走近大秤，镜头抬一点，看得见锅顶
	if is_instance_valid(lid): up += lid.look_up()            # 走到坡顶，抬到看得见烟囱口
	var side: Vector2 = drinker.look() if is_instance_valid(drinker) else Vector2.ZERO      # 走近塌井，往它那边挪
	if is_instance_valid(big_ear): side += big_ear.look()      # 站在水帘台上，抬一点看得见喇叭朝哪边
	if is_instance_valid(flood): side += flood.look()          # 头一次从水窖后门到渠尾，往西看一回浪
	if is_instance_valid(tether): side += tether.look()        # 拽了布包，飞碟在远处没看见：往它那边偏一点
	side += _seeing(dt)
	_cam_v += ((_cam_to + Vector2(0, -up) + side - cam_off) * 36.0 - _cam_v * 12.0) * dt
	cam_off += _cam_v * dt
	if cam_away.is_finite():
		cam_off = cam_away
		_cam_v = Vector2.ZERO
	for f in _flying: f.t += dt
	_flying = _flying.filter(func(f): return f.t < f.sec)
	if _icons:
		for t in tables:
			var have: Dictionary = lying(t)
			for id in t.shown.keys(): if not have.has(id): t.shown.erase(id)
			for id in have: t.shown[id] = minf(float(t.shown.get(id, 0.0)) + dt / 0.4, 1.0)      # 不是一下冒出来
		_icons.queue_redraw()
		_desks.queue_redraw()
	if game: _watch_thief()
	_look_up(dt)
	_desk(dt)
	if main.busy or main.player.frozen or main.player.state != "ground" or main.player.locked: return
	if not main.player.tapped("interact"): return
	var t := table_here()
	var s := stall_here()
	if not t.is_empty(): _grab = {"table": t, "t": -0.02}
	elif not s.is_empty(): open_stall(s)
	elif _shut_stall(): pass                          # 摊子收着：摊主冲她摆摆手
	elif is_instance_valid(cart) and not cart.hints().is_empty(): cart.talk()
	elif is_instance_valid(scale) and scale.near_jar(): scale.take_jar()
	elif is_instance_valid(ears) and ears.near_gift(): ears.take_gift()
	elif is_instance_valid(drinker) and drinker.near_mud(): drinker.take_mud()
	elif is_instance_valid(flood) and is_instance_valid(flood.box) and flood.box.near_box(): flood.box.take()

var _guard_air: Node2D

func _process(dt: float) -> void:
	if talk: talk.tick(dt)
	if _guard_air: _guard_air.step(dt, main.player, police())

## 正演着、前景不许挡的几块（世界坐标）。stream.gd 的 _faces() 来问
func keep_clear() -> Array[Rect2]:
	var out: Array[Rect2] = []
	if is_instance_valid(jar_show) and jar_show.stage().has_area(): out.append(jar_show.stage())
	return out

func focus_rect() -> Rect2:
	if is_instance_valid(cart) and not cart.hints().is_empty():
		return Rect2(cart._clerk.position - Vector2(16, 54), Vector2(32, 54))
	if is_instance_valid(ears) and ears.near_gift(): return ears.focus_rect()
	if is_instance_valid(drinker) and drinker.near_mud(): return drinker.focus_rect()
	if is_instance_valid(flood) and is_instance_valid(flood.box) and flood.box.near_box(): return flood.box.focus_rect()
	return Rect2()

func hints() -> PackedStringArray:
	var out := PackedStringArray()
	if main.busy or main.player.state != "ground" or main.player.locked: return out
	if not table_here().is_empty(): out.append(main.word("hint_knot" if _tied(table_here()) else "hint_table"))
	elif not stall_here().is_empty(): out.append(main.word("hint_stall"))
	else:
		if is_instance_valid(cart): out.append_array(cart.hints())
		if is_instance_valid(scale): out.append_array(scale.hints())
		if is_instance_valid(ears): out.append_array(ears.hints())
		if is_instance_valid(drinker): out.append_array(drinker.hints())
		if is_instance_valid(flood) and is_instance_valid(flood.box): out.append_array(flood.box.hints())
	return out

## 离画面 80 像素以外：没人看得见
func unseen(p: Vector2) -> bool:
	return not Rect2(main.cam_pos, main.VIEW).grow(80.0).has_point(p)

func sfx(n: String, pitch := 1.0, db := 0.0) -> void:
	var path := "res://planets/audio/sfx/%s.wav" % n
	if DisplayServer.get_name() == "headless" or not ResourceLoader.exists(path): return
	var a := AudioStreamPlayer.new()
	a.stream = load(path)
	a.volume_db = -6.0 + db
	a.pitch_scale = pitch
	add_child(a)
	a.play()
	a.finished.connect(a.queue_free)

# ================================================================ 哨声、找东西
## 附近、和他同一层的人才过来
func whistle(from: Node2D, x: float) -> void:
	whistles += 1
	sfx("whistle")
	for o in police():
		if o == from or absf(o.position.x - from.position.x) > float(o.rule.hear): continue
		if absf(float(o.ground_fn.call(from.position.x)) + 1.0 - from.position.y) > 30.0: continue
		o.hear(x)

## 有东西响了（touch.gd 叫）：at 在哪响（世界坐标），far 传多远。只有同一层的听得见
func noise(at: Vector2, far: float) -> void:
	if is_instance_valid(drinker): drinker.hear(at, far)
	if is_instance_valid(big_ear): big_ear.hear(at, far)
	for o in police():
		if absf(o.position.x - at.x) > far or absf(float(o.ground_fn.call(at.x)) - at.y) > float(o.rule.tall): continue
		o.hear_noise(at.x)

## 他跟丢以后要凑近看的东西 [x, 半宽]：最近的两件小物件，加上她变的那件。别人刚看过的不再看
func things_near(o: Node2D) -> Array:
	var out := []
	var p: Node2D = main.player
	if p.look.disguised() and absf(p.position.x - o.last_x) < 140.0 and o.can_walk_to(p.position.x, p.position.y) and not _is_claimed(p.position.x):
		out.append([p.position.x, 12.0])
	var props := []
	if main.area.town:
		for k in main.area.town._live:
			for i in main.area.town.props_in(k):
				var q: Dictionary = main.area.town.props[i]
				if q.node == null or not main.area.town.shown(q) or str(q.spec.id).contains("垫石_"): continue      # 垫在东西底下的石头不算一件
				var w: float = q.node.texture.get_width()
				var x: float = q.spec.at[0] + w / 2.0
				if absf(x - o.last_x) > 110.0 or w > 80.0 or absf(x - p.position.x) < 16.0 and not out.is_empty(): continue
				if not o.can_walk_to(x, q.spec.at[1] + q.node.texture.get_height()) or _is_claimed(x): continue
				props.append([x, w / 2.0])
	props.sort_custom(func(a, b): return absf(a[0] - o.last_x) < absf(b[0] - o.last_x))
	out.append_array(props.slice(0, 2))
	out.sort_custom(func(a, b): return a[0] * o.facing < b[0] * o.facing)
	if not out.is_empty() and absf(out[-1][0] - o._x) < absf(out[0][0] - o._x): out.reverse()
	for s in out: _claimed.append([s[0], main.clock + 6.0])
	return out

func _is_claimed(x: float) -> bool:
	return _claimed.any(func(c): return absf(c[0] - x) < 10.0)

# ================================================================ 被抓
func _over(sec: float, step: Callable) -> void:
	var t := 0.0
	var run := _run
	while t < sec:
		await get_tree().physics_frame
		if run != _run: return
		if get_tree().paused: continue
		t += get_physics_process_delta_time()
		step.call(minf(t / sec, 1.0))

static func _soft(k: float) -> float:
	return k * k * (3.0 - 2.0 * k)

const HELD_AS := {"grab": "held_up", "hold": "held", "carry": "held_walk", "putdown": "held_down"}

## 他的动作放到哪一格，她就放配对的那一格，两张图被攥住的点叠在一起。player 每帧叫，排在他自己动完以后
func _hold_on() -> void:
	if carrying == null or not is_instance_valid(carrying): return
	var at: Array = carrying.look.at()
	if carrying.look.grip(at[0], at[1]) == Vector2.INF: return              # 还没攥住，或者已经松手
	main.player.look.held(HELD_AS.get(at[0], "held"), _pair(at[0], at[1]))
	main.player.position = carrying.position + _held_at(carrying, at[0], at[1])
	main.player.position.y += _settle(carrying, main.player.position.x)

## 地不平的时候她跟着地面高低一点点，最多 4 像素，再多手就对不上了
func _settle(o: Node2D, x: float) -> float:
	return clampf(float(o.ground_fn.call(x)) - float(o.ground_fn.call(o._x)), -4.0, 4.0)

## 他的第 i 格配她的第几格：抓的头两格手还没到
func _pair(a: String, i: int) -> int:
	return maxi(i - 2, 0) if a == "grab" else i

## 他那个动作的第 i 格，她的脚底在他脚底的哪边
func _held_at(o: Node2D, a: String, i: int) -> Vector2:
	var d: Vector2 = o.look.grip(a, i) - main.player.look.held_at(HELD_AS.get(a, "held"), _pair(a, i))
	return Vector2(d.x * o.facing, d.y)

func _step(o: Node2D, dt: float) -> void:
	var to: float = o._x + o.facing * float(o.rule.walk) * dt
	var free: bool = to >= o.bounds.x and to <= o.bounds.y
	o.held_pose = "carry" if free else "hold"                               # 前面没路了就提着站住
	if free: o._x = to

func catch_her(o: Node2D) -> void:
	if main.busy or carrying: return              # 正在过门：他就站在跟前等
	carrying = o
	caught_n += 1
	main.busy = true
	_carry(o)

func _slip_past(o: Node2D) -> void:
	var p: CharacterBody2D = main.player
	var was: int = o.facing
	o.held_pose = "alert"
	var from := p.position
	o.facing = -was
	var to: Vector2 = o.position + _held_at(o, "grab", 2)
	to.y += _settle(o, to.x)
	o.facing = was
	await _over(0.45, func(k):
		if k > 0.5:
			o.facing = -was
			p.facing = -was
		var x := lerpf(from.x, to.x, _soft(k))
		var ground := minf(float(o.ground_fn.call(x)) - 1.0, lerpf(from.y, to.y, k) + 12.0)
		p.position = Vector2(x, lerpf(lerpf(from.y, ground, minf(k * 4.0, 1.0)), to.y, k * k)))
	if is_instance_valid(o): o.held_pose = "grab"

func _carry(o: Node2D) -> void:
	var p: CharacterBody2D = main.player
	var run := _run
	var area: Node2D = main.area
	truce = 1.0
	p.frozen = true
	p.look.cancel_hide()
	p.locked = false
	for q in police(): if q != o: q.stand_down()
	o._go(o.HELD)
	o.held_pose = "grab"
	o.facing = 1 if p.position.x >= o.position.x else -1
	o._stand()
	var was_z := o.z_index
	o.z_index = area.chen_z + 1                       # 手要攥在她外面
	p.facing = o.facing
	p.carried = true
	p.carry_fn = _hold_on
	sfx("pat")
	# 头两格手伸过来，她被带到手够得着的地方；第三格攥住，偷来的东西一件件掉出来落到他手里
	# 坡上：总是朝下坡拖。她在上坡那边的话，先从他脚边滑到下坡去，他转过身来再抓（不然她会被按进坡里）
	var up := float(o.ground_fn.call(o._x)) - float(o.ground_fn.call(o._x + o.facing * 36.0))
	var other := float(o.ground_fn.call(o._x)) - float(o.ground_fn.call(o._x - o.facing * 36.0))
	if up > 4.0 and other < up:
		await _slip_past(o)
		if run != _run: return
	var from := p.position
	var to: Vector2 = o.position + _held_at(o, "grab", 2) if o.look.book.anims.has("grab") else from
	to.y += _settle(o, to.x)
	await _over(0.2, func(k): p.position = from.lerp(to, _soft(k)))
	if run != _run: return
	var table := table_of(o.zone)
	var fooled := false
	if not table.is_empty():
		var k := 0
		var lost: Dictionary = frisk(table.key).taken
		fooled = lost.has(WRAP) and not eco.stolen().is_empty()
		for id in lost:
			_flying.append({"id": id, "from": p.position + Vector2(0, -26), "to": o.position + Vector2(o.facing * 6, -24), "t": -0.12 * k, "sec": 0.5})
			k += 1
		for id in lost: table.shown[id] = -4.0          # 他还没走到桌子那儿，先不露面
	await _over(0.35, func(_k): pass)
	if run != _run: return
	var out := out_of(o.zone)
	var drop := absf(_held_at(o, "putdown", 0).x) if o.look.book.anims.has("putdown") else 25.0      # 松手时她在他前面多远
	var goal: float = out.at.x if not out.is_empty() else o._x + o.facing * (40.0 + drop)
	var walk := float(o.rule.walk)
	var carry := func(_k): _step(o, get_physics_process_delta_time())
	var left: float = (goal - o._x) * o.facing - drop
	if out.is_empty() or left >= 0.0 and left <= NEAR_OUT and o.can_walk_to(goal - o.facing * drop, out.at.y):
		await _over(maxf(left / walk, 0.1), carry)
		if run != _run: return
	else:                                              # 拖着往前走几步，全暗的时候换到这一片外面
		await _over(WALK_OFF, carry)
		if run != _run: return
		_black = main.fade.color
		main.fade.color = DRONE.INK
		await _over(0.5, func(k):
			carry.call(k)
			main.fade.modulate.a = _soft(k))
		if run != _run: return
		o.facing = 1 if goal > o._x else -1
		p.facing = o.facing
		if absf(float(o.ground_fn.call(goal)) - out.at.y) >= 30.0: o.ground_fn = area.ground_line(out.at)
		o.bounds = Vector2(minf(o.bounds.x, goal - 80.0), maxf(o.bounds.y, goal + 80.0))
		o._x = goal - o.facing * (drop + walk * 1.3)
		o._stand()
		_hold_on()
		cam_off = Vector2.ZERO
		main.snap_cam()
		await _over(1.3, func(k):
			carry.call(k)
			main.fade.modulate.a = 1.0 - _soft(minf(k * 2.0, 1.0)))
		if run != _run: return
		main.fade.modulate.a = 0.0
		main.fade.color = _black
	# 放下：第一格还攥着，第二格松手
	o.held_pose = "putdown"
	await _over(0.1, func(_k): pass)
	if run != _run: return
	p.carried = false
	p.carry_fn = Callable()
	p.place(Vector2(p.position.x, float(o.ground_fn.call(p.position.x)) - 0.5))
	p.look.let_go()
	p.frozen = false
	main.busy = false
	carrying = null
	truce = 5.0                                       # 他转身走远之前不会又抓一次
	o.z_index = was_z
	if fooled and is_instance_valid(pickings): pickings.say(o, main.word("cloth_only"))
	await _over(0.7, func(_k): pass)                  # 拍拍手套，再走回去
	if run != _run: return
	if is_instance_valid(o) and o.state == o.HELD: o._go(o.BACK)

# ================================================================ 查人的桌子
func table_here() -> Dictionary:
	var f: Vector2 = main.player.feet()
	for t in tables:
		if f.x > t.rect.position.x - 14.0 and f.x < t.rect.end.x + 14.0 and absf(f.y - t.rect.end.y) < 12.0 and (_tied(t) or not lying(t).is_empty()): return t
	return {}

## 桌上的东西拴着绳扣：托了她去拿章的那阵子，集市那张
func _tied(t: Dictionary) -> bool:
	return is_instance_valid(cart) and cart.on() and t.zone == str(cart.spec.zone)

const WRAP := "cloth"
const HAND := 0.55            # 手从身边够到桌上几秒，和 look.reach 一样长
const HAND_BACK := 0.3        # 拿到一件，缩回来几秒，再够下一件
const LATE := 0.35            # 拿走以后多久才响
var _grab := {}               # 正伸着手：{table, t 伸了几秒，负的 = 正往回缩}

## 被抓了搜身。包里有一块布（偷的、买的、换的都算），偷来的都裹在布里：只翻到这块布，扣下，别的还在包里。布没了，下一回就全翻出来
func frisk(key: String) -> Dictionary:
	return eco.seize(key, WRAP)

## 这会儿搜身会翻出什么 {物品: 个数}：和 frisk() 拿走的一样，先演给她看用
func loot() -> Dictionary:
	var all: Dictionary = eco.stolen()
	return {WRAP: 1} if not all.is_empty() and eco.count(WRAP) > 0 else all

## 扣下的装在布包里，还在路上（drone.gd）：包、存档里已经算在桌上了，只是还没摆出来，也拿不着
func send(t: Dictionary, what: Dictionary) -> void:
	for id: String in what: t.due[id] = int(t.due.get(id, 0)) + int(what[id])

## 送到了，摆出来
func landed(key: String, what: Dictionary) -> void:
	for t in tables:
		if t.key != key: continue
		for id: String in what:
			t.due[id] = int(t.due.get(id, 0)) - int(what[id])
			if t.due[id] <= 0: t.due.erase(id)

## 桌上看得见、拿得着的
func lying(t: Dictionary) -> Dictionary:
	var out: Dictionary = eco.on_table(t.key)
	for id: String in t.due:
		if not out.has(id): continue
		out[id] = int(out[id]) - int(t.due[id])
		if out[id] <= 0: out.erase(id)
	return out

## 在桌边按住 E：一条触手慢慢够上去，够到了才拿下来一件，接着按就接着拿。松手、走动、变成东西，手就缩回来。
## 看着桌子的是飞碟的灯：扫过来以前把手缩回来，变成东西
func _desk(dt: float) -> void:
	for t in tables: _mind(t, dt)
	if _grab.is_empty(): return
	var p: CharacterBody2D = main.player
	var t: Dictionary = _grab.table
	var free: bool = not main.busy and not p.frozen and not p.carried and p.state == "ground" and not p.locked and p.stun <= 0.0 and not p.look.disguised()
	if not free or not p._held("interact") or absf(p.velocity.x) > 30.0 or table_here().get("key", "") != t.key: return _let_desk()
	var was: float = _grab.t
	_grab.t += dt
	if was < 0.0 and _grab.t >= 0.0:
		var by: Node2D = _over_desk(t)
		if by != null: by.rouse()                  # 手碰到桌上的东西，它也醒
		var at: Vector2 = t.slots[0] + Vector2(0, -4.0)
		p.facing = 1 if at.x >= p.position.x else -1
		if p.look.has_method("reach"): p.look.reach(at)
	if _tied(t):                                   # 一根绳扣，解开了一次全拿走；松手从头来
		if fmod(was, 0.9) > fmod(_grab.t, 0.9) and was > 0.0: sfx("rope_throw")
		if _grab.t < float(cart.spec.untie): return
		_flying.append({"id": "stamp", "from": cart.stamp_at(t.rect), "to": p.position + Vector2(0, -20), "t": 0.0, "sec": 0.3})
		sfx("pickup")
		cart.untied()
		for n: int in 12:
			if lying(t).is_empty() or not take(t).ok: break
		return _let_desk()
	if _grab.t < HAND: return
	var got: Dictionary = take(t)
	_let_desk()
	if got.ok and not lying(t).is_empty(): _grab = {"table": t, "t": -HAND_BACK}      # 包满了就停手：摇一次头，松开再按才再来

## 手正伸在桌上（drone.gd 问）。解绳扣的那阵子不算：那 4.5 秒照站着的核过
func hand_out() -> bool:
	return not _grab.is_empty() and float(_grab.t) > 0.0 and not _tied(_grab.table)

func _let_desk() -> void:
	_grab = {}
	if main.player.look.has_method("reach"): main.player.look.reach(Vector2.INF)

## 看着这张桌子的那只飞碟：它的灯扫得到桌子
func _over_desk(t: Dictionary) -> Node2D:
	var x: float = t.rect.get_center().x
	for d: Variant in drones:
		if is_instance_valid(d) and str(d.rule.get("seize", "")) == t.zone and x > d.home.x + float(d.rule.from) - 70.0 and x < d.home.x + float(d.rule.to) + 70.0: return d
	return null

## 少了东西：它下一趟灯扫到桌子就停住，数一遍。拿过一回以后，到睡觉以前每一趟都在桌子上头多停一会儿。铜铃谁拿都响，它马上回头看，背着飞的掉头过来；西街那只巡街的时候，少哪一件都掉头赶回来（missed）
func _mind(t: Dictionary, dt: float) -> void:
	var d: Node2D = _over_desk(t)
	if d != null: d.guard(t.rect.get_center().x, wary and not eco.on_table(t.key).is_empty(), not eco.on_table(t.key).is_empty())
	if t.late <= 0.0: return
	if main.player.carried:                         # 刚拿走就给抓了：不响、不数
		t.late = 0.0
		t.bell = false
		return
	t.late -= dt
	if t.late > 0.0: return
	if d != null:
		d.count_again()
		if t.bell:
			d.look_back(t.rect.get_center(), 1.3)
			d.turn_back(t.rect.get_center().x)
		d.missed(t.rect.get_center())
	if t.bell: noise(Vector2(t.rect.get_center().x, t.rect.end.y), 170.0)
	t.bell = false

## 拿回一件（一次一件：拿得越多，在他眼皮底下待得越久）
func take(t: Dictionary) -> Dictionary:
	var id: String = lying(t).keys()[0]
	var r: Dictionary = eco.take_back(t.key, id)
	if r.ok:
		_flying.append({"id": id, "from": t.slots[0], "to": main.player.position + Vector2(0, -20), "t": 0.0, "sec": 0.3})
		sfx("clay_bell" if id == "copper_bell" else "pickup")
		t.late = LATE
		t.bell = t.bell or id == "copper_bell"
		wary = true
	return r

## 世界里的小图标。art/items/<物品>.png 有就用，没有先画一个小色块（正式图还没画）
static var _pics := {}                 # 桌上的东西每帧都画，图要留着，不然每帧重读
static func icon(id: String) -> Texture2D:
	if not _pics.has(id):
		var path := "res://planets/art/items/%s.png" % id
		_pics[id] = load(path) if ResourceLoader.exists(path) else null
	return _pics[id]

static func stand_in(id: String) -> Color:
	return Color.from_hsv(fposmod(id.hash() * 0.000137, 1.0), 0.42, 0.72)

const CHA := "res://planets/art/patrol/empire_cha/"
const IRON := "res://planets/art/newlook/desk.png"      # 新画面里的桌子，tools/desk_iron.py 换的色
const FLAG := "res://planets/art/patrol/empire_flag/empire_flag"

## 坐着的人（act 是 sit / nap）的凳子。他起来追人的时候还留在原地
func _list_seat(q: Dictionary) -> void:
	var dir := "res://planets/art/patrol/%s/" % q.who
	if not str(q.get("act", "")) in ["sit", "nap"] or not FileAccess.file_exists(dir + "props.json"): return
	var p: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(dir + "props.json")).stool
	var left: bool = int(q.get("facing", 1)) < 0
	var foot := Vector2(q.at, main.area.floor_y(q.at, q.y, 60.0))
	(_indoor_seats if q.has("house") else _seats).append([load(dir + "stool.png"), foot + Vector2(-p.x - p.size[0] + 1 if left else p.x, -p.top), left])

## 扣东西的桌子一直在那儿，人走开了、去睡了也在。朝哪边跟着平时坐在后面的那个人
func _list_desk(r: Rect2, b: Dictionary, s: Dictionary) -> void:
	var left := false
	for o in b.get("officers", []):
		for q in o.posts: if q.area == s.area and str(q.get("act", "")) in ["sit", "nap"] and absf(q.at - s.at[0] - s.size[0] / 2.0) < 60.0: left = int(q.facing) < 0
	var iron: bool = main.newlook and ResourceLoader.exists(IRON)
	_seats.append([load(IRON if iron else CHA + "desk.png"), r.position.round(), left])
	if not iron: return
	for x: float in [r.position.x + 3.0, r.end.x - 3.0]:                    # 斜坡上悬着的那条腿，底下垫块砖
		var gap: float = roundf(main.area.floor_y(x, r.end.y, 14.0) - r.end.y)
		if gap >= 1.0 and gap < 12.0: _shims.append(Rect2(roundf(x) - 4.0, roundf(r.end.y), 8.0, gap + 2.0))

func _draw_seats(on: Node2D, list: Array) -> void:
	for s in list:
		var size: Vector2 = s[0].get_size()
		on.draw_texture_rect(s[0], Rect2(s[1], Vector2(-size.x if s[2] else size.x, size.y)), false)

func _draw_shims() -> void:
	for b: Rect2 in _shims:
		_desks.draw_rect(b, Color8(112, 62, 43))
		_desks.draw_rect(Rect2(b.position, Vector2(b.size.x, 1)), Color8(168, 108, 74))
		_desks.draw_rect(Rect2(b.end.x - 2.0, b.position.y + 1.0, 2, b.size.y - 1.0), Color8(78, 40, 31))

func _draw_flags() -> void:
	if _flags.is_empty(): return
	var f: Dictionary = _flag_book()
	var size := Vector2(f.frame[0], f.frame[1])
	var frames: Array = f.anims.wave.frames
	for i in _flags.size():                            # 几面旗各自错开几帧
		var k := int(frames[(int(main.clock * 10.0) + i * 3) % frames.size()])
		_desks.draw_texture_rect_region(_flag.tex, Rect2((_flags[i] - Vector2(f.anchor[0], f.anchor[1])).round(), size), Rect2(Vector2(k % int(f.cols), k / int(f.cols)) * size, size))

static var _flag := {}
static func _flag_book() -> Dictionary:
	if _flag.is_empty():
		_flag = JSON.parse_string(FileAccess.get_file_as_string(FLAG + ".json"))
		_flag["tex"] = load(FLAG + ".png")          # 留着：不留的话画完就放掉，每帧、每面旗都从硬盘重读一遍
	return _flag

func _put_icon(on: Node2D, id: String, foot: Vector2, a := 1.0) -> void:
	var t := icon(id)
	foot = foot.round()
	if t: on.draw_texture(t, foot - Vector2(roundf(t.get_width() / 2.0), t.get_height()), Color(1, 1, 1, a))
	else:
		on.draw_rect(Rect2(foot - Vector2(4, 8), Vector2(8, 8)), Color(stand_in(id).darkened(0.45), a))
		on.draw_rect(Rect2(foot - Vector2(3, 7), Vector2(6, 6)), Color(stand_in(id), a))

func _draw_desks() -> void:
	_draw_flags()
	_draw_shims()
	_draw_seats(_desks, _seats)
	for t in tables:
		var have: Dictionary = lying(t)
		var k := 0
		var high := [0.0, 0.0]
		for id in have:
			for j in have[id]:                         # 桌上摆得下两件，再多就摞在下面那件上
				_put_icon(_desks, id, t.slots[k % 2] + Vector2(0, -high[k % 2]), clampf(t.shown.get(id, 0.0), 0.0, 1.0))
				high[k % 2] += float(icon(id).get_height()) if icon(id) else 8.0
				k += 1
		if _tied(t): cart.draw_knot(_desks, t.rect, clampf(float(_grab.t) / float(cart.spec.untie), 0.0, 1.0) if not _grab.is_empty() and _grab.table == t else 0.0)

func _draw_icons() -> void:
	for f in _flying:
		if f.t < 0.0: continue
		var k: float = f.t / f.sec
		_put_icon(_icons, f.id, f.from.lerp(f.to, _soft(k)) - Vector2(0, 16.0 * sin(k * PI)))

# ================================================================ 摊子：走近 → 说话 → 买 / 偷
func stall_here() -> Dictionary:
	var f: Vector2 = main.player.feet()
	if _lamp(f) != null: return {}                    # 灯快到了，先躲
	for s in stalls: if absf(f.x - s.stand) < 18.0 and absf(f.y - s.y) < 12.0: return s
	return {}

## 她站在一家收着的摊子跟前，摊主还在：叫他理她一下
func _shut_stall() -> bool:
	var f: Vector2 = main.player.feet()
	if not is_instance_valid(pickings) or _lamp(f) != null: return false
	for s: Dictionary in book().get("stalls", []):
		var o: Vector2 = main.people.corner(s.area)
		if o.x == INF or absf(f.x - o.x - float(s.stand)) > 24.0 or absf(f.y - o.y - float(s.y)) > 12.0: continue
		if stalls.any(func(q: Dictionary) -> bool: return str(q.owner) == str(s.owner)) or not pickings.wave_off(str(s.owner)): continue
		main.player.facing = 1 if o.x + float(s.at) >= f.x else -1
		return true
	return false

## 哪只飞碟的灯快到 feet、或者正照着
func _lamp(feet: Vector2) -> Node2D:
	for d: Variant in drones: if is_instance_valid(d) and d.nears(feet): return d
	return null

## 灯还远，可是正往她这边来：拉链刚拉开就得抽手，先不开包（pickings.json 的 put 里的 open，头两回远一点）。返回那只飞碟
func lamp_soon() -> Node2D:
	if not is_instance_valid(pickings) or not pickings.ten(): return null
	var feet: Vector2 = main.player.feet()
	var far := float(pickings.bag(str(at_stall.owner)).get("open", 400))
	for d: Variant in drones: if is_instance_valid(d) and (d.comes(feet, far) or d.returns(feet, far)): return d
	return null

## 她抬头看它一眼
func glance(d: Node2D) -> void:
	_startled = d
	_startle = 0.9

## 睡过一觉以后，偷过的摊子在哪（世界 x，她站的地方）。飞碟飞过去还要回头看一眼
func marked() -> Array[float]:
	var out: Array[float] = []
	if int(main.memory.get("slept", 0)) <= 0 or not is_instance_valid(pickings): return out
	for s: Dictionary in stalls: if pickings.wise(str(s.owner)): out.append(float(s.stand))
	return out

## 站在摊前，灯来了：菜单自己合上，她抬头看它
func _look_up(dt: float) -> void:
	if talk != null and not at_stall.is_empty():
		var d: Node2D = _lamp(main.player.feet())
		if d != null:
			talk.shut()
			_startled = d
			_startle = 0.9
	_startle = maxf(_startle - dt, 0.0)
	if _startle > 0.0 and is_instance_valid(_startled) and main.player.look.has_method("gaze"): main.player.look.gaze(_startled.eye)

## 走到摊前站好，镜头滑到两个人中间，摊主开口。整个过程街上的人照样走
func open_stall(s: Dictionary) -> void:
	at_stall = s
	main.busy = true
	var p: CharacterBody2D = main.player
	p.frozen = true
	var mid := (float(s.stand) + float(s.at)) / 2.0
	_cam_to = Vector2(mid - 240.0 + main.FOOT_X - float(s.stand), 0)
	for i in 90:                                      # 自己走两步站到位
		var left: float = s.stand - p.position.x
		var brake: float = p.velocity.x * p.velocity.x * p.DECEL_TIME / (2.0 * p.RUN_SPEED)
		if absf(left) < 4.0 and absf(p.velocity.x) < 1.0: break
		p.lead = int(signf(left)) if absf(left) > brake + 2.0 else 0
		await get_tree().physics_frame
		while get_tree().paused: await get_tree().physics_frame
		if carrying: return _leave_stall()
	p.lead = 0
	p.facing = 1 if s.at > s.stand else -1
	talk = TALK.new()
	talk.law = self
	talk.stall = s
	talk.steal.connect(_start_steal)
	talk.done.connect(_leave_stall)
	main.ui.add_child(talk)
	talk.open(true)

## 蹲着只在一种时候成立：正站在卖布的摊前说话或者在偷。走开、被抓、换了时段、换了地方、飞碟来了，下一帧就站起来
func _may_duck() -> bool:
	if at_stall.is_empty() or talk == null and game == null or carrying != null or not is_instance_valid(pickings): return false
	return pickings.can_duck(at_stall.owner) and (main.air == null or main.air.press <= 0.0)

func _leave_stall() -> void:
	if talk: talk.queue_free()
	talk = null
	at_stall = {}
	main.player.duck = false
	if main.area.town: main.area.town.set_part()          # 摊上少了的，那一格空着
	_cam_to = Vector2.ZERO
	main.player.lead = 0
	if carrying: return
	main.player.frozen = false
	main.busy = false

## 拉链把眼前这幅画面拉开，底下就是他的包
func steal_from_counter(owner: String, at: Vector2) -> void:
	if main.busy or carrying or game or talk or not eco.who(owner).has("pocket") or eco.guarding(owner) or eco.steal_list(owner).is_empty(): return
	main.busy = true
	main.player.frozen = true
	main.player.facing = 1 if at.x>main.player.position.x else -1
	at_stall = {"owner":owner,"at":at.x,"bag":at,"stand":main.player.position.x}
	edge = 0.75
	cue = "plain"
	_start_steal()

func _start_steal() -> void:
	if talk: talk.queue_free()
	talk = null
	game = STEAL.new()
	game.law = self
	game.owner_id = at_stall.owner
	game.first_attn = edge
	game.cue = cue
	if is_instance_valid(pickings): game.rule = pickings.bag(game.owner_id)
	game.closed.connect(_end_steal)
	main.ui.add_child(game)
	game.open()
	if main.player.look.has_method("reach"): main.player.look.reach(Vector2((at_stall.bag.x + float(at_stall.at)) / 2.0, main.player.feet().y - 13.0))      # 街上的她：一条触手摸过去

## 拉链要往回合了，街上还盖着，一点都看不见：该变的趁这时候变好，露出来就是对的。
## 触手收回来，少了的东西那一格空着，摊主朝着她（界面里他刚才就在跟她说话）
func closing() -> void:
	if main.player.look.has_method("reach"): main.player.look.reach(Vector2.INF)
	if main.area.town: main.area.town.set_part()
	if is_instance_valid(pickings): pickings.greet(game.owner_id)

func _end_steal() -> void:
	var got: bool = not game._took.is_empty()
	var who: String = game.owner_id
	var took: Array = game._took.duplicate()
	var hands: int = game._touched
	if main.newlook and game._end == "seen" and is_instance_valid(pickings): truce = maxf(truce, float(pickings.all.lamp.calm))      # 给灯赶回街上：先不看她，来得及变样子
	game.queue_free()
	game = null
	if is_instance_valid(pickings) and (got or main.newlook and hands > 0): pickings.robbed(who, took, hands)
	_leave_stall()

## 偷的时候街上照样有警察：往这边走近了摊主先看见，会嘀咕一句；真看见她了就吹哨，手只能马上抽出来
func _watch_thief() -> void:
	var p: Vector2 = main.player.position
	var level := 0
	for o in police():
		if o.state in [o.ALERT, o.WHISTLE, o.CHASING]: level = 2
		elif o.state == o.NOTICE: level = maxi(level, 1)
		elif o.can_walk_to(p.x, p.y) and (p.x - o.position.x) * o.gaze() > 0.0 and absf(p.x - o.position.x) < float(o.rule.reach) + 90.0 and not o.blind(): level = maxi(level, 1)
	for d in drones:                                  # 灯正往这边来，摊主先看见；照到了，手马上抽出来
		if not is_instance_valid(d) or d._level() < 0.5: continue
		var gap: float = (p.x - d.at.x) * d.way
		if d.lit(main.player.feet()) and not main.player.look.disguised(): level = 2
		elif d.comes(main.player.feet(), float(pickings.all.lamp.near)) if main.newlook and is_instance_valid(pickings) else gap > 0.0 and gap < 220.0: level = maxi(level, 1)
		else: continue
		game.lamp_side = -1.0 if d.at.x < p.x else 1.0       # 摊主往灯来的那边瞟
	game.danger = level
