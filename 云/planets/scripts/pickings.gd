extends Node2D
## 三处偷：卖菜的喷水、卖罐子的打盹、卖布的抖布。站着看他一轮，就知道他什么时候看不见你；挑那几秒选「偷」，开场的走神条高一截。
## 设计 → ../云/docs/砂岩星球/玩法_一片一片.md 第六节。每人一轮几秒、哪几秒看不见 → data/pickings.json。law.gd 建，挂在区域底下。
##
## 人还是 people.gd 放上场的居民，这里只告诉他现在做哪个动作、脸朝哪（resident.gd 的 led）。
## 算的是选「偷」那一下（stall_talk.gd 问 chance()），不用在两秒里把话说完。
##   卖菜的：喷起来的水雾挡着眼睛。被偷过：喷完先回头看一眼。
##   卖罐子的：顶罐子的过来放下一只，「咚」，这声他听惯了，不醒。被偷过：包里那只罐子拴着线，碰了就醒。
##   卖布的：布举在两个人中间。早上、下午她的影子会映在布上，得在菜单里选「蹲下」。被偷过：布底下露着眼睛，只剩晌午。
## 被偷过记在存档里：robbed_<谁>。
##
## 还没有的图，有了自己会用上：卖布的 raise（举着布）、peek（布底下露眼睛）；顶罐子的 put、pick、walk_bare，和 顶罐子的罐.png。

const DATA := "res://planets/data/pickings.json"
const JAR := "res://planets/art/newlook/areas/sand_ganji/props/瓦罐堆_小.png"
const SET_DOWN := "res://planets/art/newlook/pickings/顶罐子的罐.png"
const CLOTH := preload("res://planets/scripts/pickings_cloth.gdshader")
const PILE := "res://planets/art/newlook/pickings/布叠_%s.png"       # 别放 areas/ 里：tools/newlook_art.py 会把它不认识的清掉
const TABLE := "菜摊矮桌"         # sand_ji_s4 的小物件：满的是它自己的图，少一把、空了换成下面两张
const BASKET := "菜铺的菜筐"       # 桌边那只筐：菜卖完了，筐里也没有了（tools/basket_make.py）
const TABLE_PIC := "res://planets/art/newlook/pickings/%s_%s.png"
const DISH := "res://planets/art/newlook/pickings/罐子摊的碗.png"
const PILE_X := -50.0            # 布叠左边离他脚底多远
const UI_TEXT := preload("res://planets/scripts/steal_text.gd")
const WALK := 16.0
const FAR := -420.0            # 卖空了，顶罐子的最远往西走到哪

var law: Node
var main: Node
var area: Node2D
var all: Dictionary
var men := {}                    # owner → {t 这一轮第几秒, k 正在第几步, over 插进来的动作, node, fx, cloth}
var porter := {}                 # 顶罐子的：{st 在做什么, t, n 搬完几只, x 离开头几像素, has 头上有没有罐子, laid 那一堆摆了没有, spare 放满以后临时搁着的, node}
var _desks: Array[int] = []      # 菜桌是 town.props 里第几件
var _thud := 99.0                # 「咚」过去几秒
var _jars: Array[Sprite2D] = []       # 放在摊边上的
var _yard := Node2D.new()            # 地上的罐子都挂在这儿，她绕圈时跟着人一起挪
var _heap: Array[Sprite2D] = []       # 还堆在那头的
var _falls: Array[Dictionary] = []       # 正往大缸里掉的：{s 图, from, to 左上角到哪, sill 缸口, t, rang}
var _bubble: Node2D
var _pic: Texture2D              # 拴着的那只小罐
var _say := {}                   # {who, text, t}
var _goose := {}                 # 脆哥赖上的那只鹅：{node, t}

func build(l: Node) -> void:
	law = l
	main = l.main
	area = main.area
	name = "Pickings"
	all = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	z_index = area.chen_z - 1
	if ResourceLoader.exists(JAR): _pic = load(JAR)
	for o in all:
		if all[o] is Dictionary and all[o].has("steps"): men[o] = {"t": 0.0, "k": -1, "over": {}, "node": null, "fx": null, "cloth": null}
	porter = {"st": "in", "t": 0.0, "n": 0, "x": 0.0, "has": true, "laid": false, "spare": null, "goal": null, "turn": 0.0, "face": 1, "node": null}
	add_child(_yard)
	_bubble = Node2D.new()
	_bubble.draw.connect(_draw_say)
	main.ui.add_child(_bubble)

func _exit_tree() -> void:
	if is_instance_valid(_bubble): _bubble.queue_free()

# ================================================================ 别人来问的
func wise(o: String) -> bool:
	return main.flag("robbed_" + o)

## 偷十回的那套数开着没有：只在新画面里
func ten() -> bool:
	return main.newlook and bool(all.get("ten", false))

## 这一回是偷他的第几回。记在他名下（economy.gd），跟着存档走。老存档里只记着偷没偷过，算偷过两回
func nth(o: String) -> int:
	return int(law.eco.has(o).get("robs", 2 if wise(o) else 0)) + 1

## 这一回包里照哪一档。没开、没写就是空的，steal_game.gd 用原来的数
func bag(o: String) -> Dictionary:
	var out: Dictionary = {}
	if not ten(): return out
	for q: Dictionary in all.get(o, {}).get("bag", []): if nth(o) >= int(q.from): out = q.duplicate()
	for q: Dictionary in all.get("put", []): if nth(o) >= int(q.from): out.merge({"put": q.at, "open": q.open, "keep": q.keep}, true)
	return out

## 他这会儿看得见她吗：blind / plain / stare
func sight(o: String) -> String:
	if not men.has(o) or not is_instance_valid(men[o].node): return "plain"
	if men[o].node.look.book.anims.has("cower") and law.looming(men[o].node.position.x): return "blind"      # 飞碟来了，缩着不看摊子。有了那段动作才算
	if _cowed(men[o].node): return "plain"                   # 灯走了，正睁眼松开
	if main.air and main.air.hush >= 0.6: return "plain"      # 停在那儿不动：不算盯着，也不算没看见
	if not men[o].over.is_empty(): return "stare"
	var b := _book(o)
	if b.has("thud") and _thud < float(b.thud): return "blind"
	if _within(b.get("stare", []), men[o].t): return "stare"
	if not _within(b.get("blind", []), men[o].t): return "plain"
	if b.has("shadow") and main.part in b.shadow and (wise(o) or not main.player.duck): return "stare"
	return "blind"

func chance(o: String) -> float:
	return float(all.chance[sight(o)])

## 摊前多一项「蹲下」：只有影子会露馅的时候
func can_duck(o: String) -> bool:
	return men.has(o) and not wise(o) and main.part in all[o].get("shadow", [])

## 他的货全没了，等明早进货
func sold_out(o: String) -> bool:
	return law.eco.has(o).stock.is_empty()

## 货收着：傍晚当着她的面收了，或者早上还没摆
func _packed(o: String) -> bool:
	return area.shifts != null and area.shifts.shut(o)

## 包里几只罐子拴着线
func ties(o: String) -> int:
	if not all.get(o, {}).has("string"): return 0
	return int(bag(o).get("tied", 0)) if ten() else int(wise(o))

## 跟她说话的时候他先看着她
func greet(o: String) -> void:
	if men.has(o): _interrupt(o, all[o].greet[0], float(all[o].greet[1]), "她")

## 摊子收着，她站到跟前按了 E：摊主冲她摆摆手，再指指天。人不在就没有。返回有没有理她
func wave_off(o: String) -> bool:
	if not men.has(o) or not is_instance_valid(men[o].node) or men[o].node.is_queued_for_deletion() or _cowed(men[o].node): return false
	var n: Node2D = men[o].node
	var anim := "shut" if n.look.book.anims.has("shut") else str(all[o].greet[0])      # 还没有这段图的，先看着她
	var sec: float = n.look.length(anim) if anim == "shut" else float(all[o].greet[1])
	if area.shifts != null and area.shifts.holds(n): area.shifts.wave_off(n, anim, sec)      # 手里正收着：停下来，摆完接着收
	elif men[o].over.is_empty(): _interrupt(o, anim, sec, "她")
	return true

## 偷完了，拉链合上以后
## took = 偷到的那几样，hands = 手给他抓住过几回。什么也没偷到、手给抓住过，也来一趟：不算偷成一回
func robbed(o: String, took: Array = [], hands := 0) -> void:
	if not men.has(o): return
	if main.newlook and took.is_empty() and hands > 0:
		var g: Array = all[o].greet
		_interrupt(o, g[0], float(g[1]), "她", 0.4)
		_say = {"who": o, "text": law.TALK.book()[o][_pick_line(o, ["caught"])][main.lang], "t": -0.9}
		return
	var first := not wise(o)
	if main.newlook: law.eco.emptied(o)                       # 偷光了：明天早上他不来。写在存档前头
	if main.newlook: law.eco.has(o)["robs"] = nth(o)
	var said := "robbed"
	if main.newlook and not took.is_empty():
		var can: Array = []                                    # 说得通的几句，前头的先说
		if took.any(func(id): return law.eco.who(o).get("stock", {}).has(id)): can.append("robbed")
		if hands > 0: can.append("caught")
		if sold_out(o): can.push_front("robbed_all")
		if can.is_empty() or can[0] == "caught" and not first: can.append("robbed_button" if "button" in took else "robbed_money")
		if first and can.has("robbed"): can = ["robbed"]       # 头一回就说那句
		elif nth(o) % 4 == 0: can.push_front("robbed_more")
		said = _pick_line(o, can)
	main.open_up("robbed_" + o)
	var b: Array = all[o].robbed
	_interrupt(o, b[0], float(b[1]), b[2], 0.9)
	var goose: bool = all[o].has("blame") and said == "robbed"
	var blamed: Node2D = _by(str(all[o].blame), men[o].node) if goose else null
	var k := "robbed_alone" if goose and blamed == null else said      # 想赖鹅，边上没有鹅
	_say = {"who": o, "text": law.TALK.book()[o][k][main.lang], "t": -0.9 - float({"startle": 0.8, "shake": 1.3}.get(b[0], 0.2))}      # 先数一遍、抖开量一遍，才开口
	if main.newlook and first and k == "robbed" and law.TALK.book()[o].has("robbed_well") and not law.choked(): _say["next"] = law.TALK.book()[o].robbed_well[main.lang]
	if blamed != null: _goose = {"node": blamed, "t": _say.t - 1.1}

## 挑一句：从前往后，跟上一回一样的跳过；都不行就说那句什么时候都通的。说过哪句记在他名下，跟着存档走
func _pick_line(o: String, can: Array) -> String:
	var him: Dictionary = law.eco.has(o)
	var out := "robbed_more"
	for k: String in can:
		if k != str(him.get("said", "")) and law.TALK.book()[o].has(k):
			out = k
			break
	if out == str(him.get("said", "")): out = "caught" if can.has("caught") else can.back()
	him["said"] = out
	return out

# ================================================================ 每帧
func _book(o: String) -> Dictionary:
	var b: Dictionary = all[o].duplicate()
	if wise(o): b.merge(b.get("wise", {}), true)
	if wise(o) and ten(): b.merge(b.get("wise_ten", {}), true)
	return b

static func _within(spans: Array, t: float) -> bool:
	if spans.is_empty(): return false
	if not spans[0] is Array: spans = [spans]
	return spans.any(func(s): return t >= s[0] and t < s[1])

func _interrupt(o: String, anim: String, sec: float, face: String, wait := 0.0) -> void:
	men[o].over = {"anim": anim, "left": sec, "face": face, "wait": wait, "on": false}

func _find(who: String, near: String) -> Node2D:
	for n in main.residents: if is_instance_valid(n) and not n.is_queued_for_deletion() and str(n.spec.who) == who and (near == "" or str(n.spec.name) == near): return n
	return null

## 离他最近的那个谁，160 以内
func _by(who: String, him: Variant) -> Node2D:
	if not is_instance_valid(him): return null
	var best: Node2D = null
	for n in main.residents:
		if not is_instance_valid(n) or n.is_queued_for_deletion() or str(n.spec.who) != who or absf(n.position.x - him.position.x) > 160.0 or absf(n.position.y - him.position.y) > 40.0: continue
		if best == null or absf(n.position.x - him.position.x) < absf(best.position.x - him.position.x): best = n
	return best

## 「又是你！」说的是鹅。它抬头冲他叫一通
func _wronged(dt: float) -> void:
	if _goose.is_empty(): return
	if not is_instance_valid(_goose.node):
		_goose = {}
		return
	var was: float = _goose.t
	_goose.t += dt
	var n: Node2D = _goose.node
	if was < 0.0 and _goose.t >= 0.0 and is_instance_valid(men.greens_seller.node): n.lead("honk", 1 if men.greens_seller.node.position.x > n.position.x else -1)
	if _goose.t >= float(n.look.length("honk")):
		n.led = {}
		_goose = {}

func _physics_process(dt: float) -> void:
	var hush: bool = main.air and main.air.hush >= 0.6
	_thud += dt                                            # 扬起来的土、喷出去的水雾照样落
	for o in men: _float(o, men[o], hush, dt)
	_fall(dt)                                              # 正往缸里掉的照样掉完
	if hush:                                               # 飞碟在头顶：谁都不动。顶罐子的正迈到一半，先把脚并上
		if is_instance_valid(porter.node) and porter.node.midstep(): _carry(dt)
		return
	for o in men: _man(o, men[o], dt)
	_carry(dt)
	_wronged(dt)
	if not _say.is_empty():
		_say.t += dt
		if _say.t > 3.0: _say = {"who": _say.who, "text": _say.next, "t": -0.4} if _say.has("next") else {}      # 后头还排着一句
	_bubble.queue_redraw()

## 喷到一半停了（飞碟来了、他吓一跳）：不再喷新的，已经喷出去的照样往下落、散掉。
## m.puffs = 停过的几口：[这一口从第几秒喷到第几秒, 现在第几秒]；m.cut = 停过以后从第几秒接着喷
func _float(o: String, m: Dictionary, hush: bool, dt: float) -> void:
	if not is_instance_valid(m.node) or m.node.is_queued_for_deletion() or not is_instance_valid(m.fx): return
	if o == "jar_seller" and _thud < 0.8: m.fx.queue_redraw()
	var b := _book(o)
	if not b.has("mist"): return
	var on: bool = m.t >= b.mist[0] and m.t < b.mist[1]
	var stop: bool = hush or not m.over.is_empty() or _cowed(m.node)
	if not on: m["cut"] = 0.0
	elif stop and not m.get("stop", false):
		var now: float = m.t - float(b.mist[0])
		m.get_or_add("puffs", []).append([m.get("cut", 0.0), now, now])
		m["cut"] = now
	m["stop"] = stop
	if m.get("puffs", []).is_empty(): return
	for q: Array in m.puffs: q[2] += dt
	m.puffs = m.puffs.filter(func(q: Array) -> bool: return q[2] < float(b.mist[1]) - float(b.mist[0]))
	m.fx.queue_redraw()

## 飞碟来了，这个摊主正缩、缩着、或者正松开（动作由 resident.gd 放）。没有那段图的不算
func _cowed(n: Node2D) -> bool:
	if n.ducking(): return true
	if not n.look.book.anims.has("cower"): return false
	return law.looming(n.position.x) or str(n.look.at()[0]) in ["cower", "cower_hold", "uncower"]

func _man(o: String, m: Dictionary, dt: float) -> void:
	if not is_instance_valid(m.node) or m.node.is_queued_for_deletion():
		m.node = _find(all[o].who, "")
		m.fx = null
		m.cloth = null
		m.k = -1
		if m.node == null: return
		m.fx = Node2D.new()
		m.fx.draw.connect(_draw_fx.bind(o))
		m.node.add_child(m.fx)
		if all[o].has("shadow"):
			_hang_cloth(m, all[o].who)
			_lay_pile(m)
		if o == "jar_seller": _lay_dish(m)
	if _cowed(m.node): return                              # 缩着：这时候叫他换动作，缩的那段会从头放。松开了接着刚才的
	if o == "jar_seller": m.fx.modulate.a = move_toward(m.fx.modulate.a, 0.0 if _packed(o) else 1.0, dt / 0.4)      # 拴着的那只跟着收起来
	if area.shifts != null and area.shifts.holds(m.node): return      # 正收摊、摆摊（stall_shift.gd）
	var b := _book(o)
	var goods := int(b.goods)
	var her := 1 if main.player.position.x >= m.node.position.x else -1
	if not m.get("turn", []).is_empty():                   # 头转完了，翻面，做本来要做的
		m.turn[2] -= dt
		if m.turn[2] <= 0.0:
			m.node.lead(m.turn[0], m.turn[1])
			m.turn = []
	if not m.over.is_empty():
		m.over.wait -= dt
		if m.over.wait <= 0.0:
			if not m.over.on:
				m.over.on = true
				_lead(m, str(m.over.anim), her if m.over.face == "她" else goods)
			m.over.left -= dt
			if m.over.left <= 0.0:
				m.over = {}
				m.t = float(b.after)
				m.k = -1
		m.fx.queue_redraw()
		return
	m.t += dt
	var total := 0.0
	for s in b.steps: total += float(s[1])
	if m.t >= total: m.t -= total
	var from := 0.0
	for i in b.steps.size():
		var s: Array = b.steps[i]
		if m.t < from + float(s[1]) or i == b.steps.size() - 1:
			if i != m.k:
				m.k = i
				var anim: String = s[0]
				if anim == "shake":                               # 有了举着布的图就换成那张
					if wise(o) and m.node.look.book.anims.has("peek"): anim = "peek"
					elif m.node.look.book.anims.has("raise"): anim = "raise"
				# 转过去抖布：她站在货那一边的时候也朝着她
				_lead(m, anim, her if s[2] == "她" and absf(main.player.position.x - m.node.position.x) < 120.0 else -goods if s[2] == "她" else goods)
			break
		from += float(s[1])
	m.fx.queue_redraw()

## 换一边坐的，有转头的图就先转头，不一下翻过去
func _lead(m: Dictionary, anim: String, face: int) -> void:
	m["turn"] = []
	if face == m.node.facing or not m.node.look.book.anims.has("turn"):
		m.node.lead(anim, face)
		return
	m.turn = [anim, face, float(m.node.look.length("turn"))]
	m.node.lead("turn", m.node.facing)

# ---------------------------------------------------------------- 顶罐子的
## 从堆着的地方顶一只过来，放下，空手回去再取。三只都搬完以后还是来回走：放下歇一口气，这只再顶回去，所以「咚」一直有
func _carry(dt: float) -> void:
	var b: Dictionary = all.jar_seller.porter
	var p := porter
	if not is_instance_valid(p.node) or p.node.is_queued_for_deletion():
		p.node = _find(b.who, b.name)
		if p.node == null:
			for s in _jars + _heap: s.visible = false       # 收摊了一起收
			return
		var day := int(main.memory.get("slept", 0))
		if int(p.get("day", day)) != day: _afresh()            # 睡过一觉：昨天的收走了，今天重新搬
		p["day"] = day
		_lay_heap()
		for s in _jars + _heap: s.visible = true
		if is_instance_valid(p.spare): p.spare.queue_free()
		p.x = 0.0
		p.has = not sold_out("jar_seller")
		_go("away" if not p.has or _packed("jar_seller") else "in")
	var n: Node2D = p.node
	if n.ducking(): return                                 # 飞碟刚走，她还没直起腰（resident.gd）：先别挪，不然松开以后会跳一截
	if p.turn > 0.0:                                       # 掉头：站三格，翻过来，再站两格，才迈步（她没有转身的图）
		p.turn -= dt
		if p.turn <= 0.2 and n.facing != p.face: n.lead(_how("idle"), p.face)
		if p.turn <= 0.0: _begin()
		return _stand(n)
	p.t += dt
	# 罐子摊卖空了：地上的一起淡掉，顶罐子的不再往这儿送。头上还有一只就接着往西走，顶出她看得见的地方，空着手回来歇着，等进了货再来
	var out: bool = sold_out("jar_seller")
	if _packed("jar_seller") and not out:
		_yard.modulate.a = move_toward(_yard.modulate.a, 1.0, dt / 0.4)
		if n.midstep() and not str(p.st).begins_with("s_"): _walk_to(float(n._march.to) - float(n.spec.from), dt)      # 正走着：先把脚并上
		elif main.part == "evening" and _can_put(): _stow(n, dt)      # 收摊：放下的那几只倒进缸里
		_stand(n)                                          # 早上还没摆出来：顶着罐子在那一堆边上等
		return
	if str(p.st).begins_with("s_"): _go("back")            # 收着收着又开了（换了一天）
	if out and p.has and p.st in ["back", "away"] and law.unseen(n.position):
		p.has = false
		_go("home" if p.x < 0.0 else p.st)
	_yard.modulate.a = move_toward(_yard.modulate.a, 0.0 if out else 1.0, dt / 0.4)
	if out:
		if _yard.modulate.a <= 0.0 and is_instance_valid(p.spare):
			p.spare.queue_free()
			p.spare = null
		if p.st == "in" and not n.midstep() or p.st in ["put", "pick", "rest"] and (p.t >= float(b.put) or p.st == "rest" or p.st == "put" and p.has and p.t < float(b.down) * 0.5): _go("back")
		elif p.st == "take" and not p.has: _go("away")
	match p.st:
		"in":
			var stop: float = float(b.stops[p.n]) if p.n < b.stops.size() else float(b.spare)
			if _walk_to(float(n.spec.to) - float(n.spec.from) + stop - float(b.stops[0]), dt): _go("put")
		"put":
			if p.t >= float(b.down) and p.t - dt < float(b.down): _down(n)
			if p.t >= float(b.put): _go("rest")
		"rest": if p.t >= float(b.rest): _go("pick" if is_instance_valid(p.spare) else "back")
		"pick":                                                     # 放满了：这只还是顶回去。罐子离地的那一格，地上那只才拿掉
			if p.t >= float(b.put) - float(b.down): _up()
			if p.t >= float(b.put): _go("back")
		"back":
			if p.x < -1.0 and not out and not n.midstep(): _go("in")                 # 往西走着，又进货了：掉头顶回来
			elif _walk_to(FAR if out and p.has else 0.0, dt): _go("away" if p.has or out else "take")
		"take":                                                     # 从那一堆里再顶一只
			if p.t >= float(b.put) - float(b.down) and not p.has:
				p.has = true
				if not _heap.is_empty(): _heap.pop_back().queue_free()
			if p.t >= float(b.put): _go("in")
		"home":
			if _walk_to(0.0, dt): _go("away")
		"away":
			if p.x < 0.0: if not out: _go("in" if p.has else "home")
			elif out and p.has: _go("back")
			elif p.t >= float(b.away) and not out: _go("in" if p.has else "take")
	_stand(n)

func _stand(n: Node2D) -> void:
	n._x = float(n.spec.from) + porter.x + n._off
	_yard.position.x = n._off

## 收摊：把手头的事做完，再一只只顶起来，走到大缸跟前倒进去。都完了空着手走回那一堆边上
##   s_to 走去拿哪只（goal）、s_pick 顶起来、s_go 顶到缸边、s_wait 等缸口空出来、s_tip 倒、s_home 走回去、s_done 歇着
func _stow(n: Node2D, dt: float) -> void:
	var b: Dictionary = all.jar_seller.porter
	var p := porter
	var vat: Array = b.vat
	var zero: float = float(n.spec.to) - float(n.spec.from) - float(b.stops[0])      # 摊子那块的第 0 格，在她的 x 里是多少
	match p.st:
		"put":                                              # 正弯着腰的，做完再说
			if p.t >= float(b.down) and p.t - dt < float(b.down): _down(n)
			if p.t >= float(b.put): _stow_next(n)
		"pick":
			if p.t >= float(b.put) - float(b.down): _up()
			if p.t >= float(b.put): _stow_next(n)
		"take":
			if p.t >= float(b.put) - float(b.down) and not p.has:
				p.has = true
				if not _heap.is_empty(): _heap.pop_back().queue_free()
			if p.t >= float(b.put): _stow_next(n)
		"s_to": if not is_instance_valid(p.goal) or _walk_to(_spot(n, p.goal), dt): _go("s_pick" if is_instance_valid(p.goal) else "s_home")
		"s_pick":
			if p.t >= float(b.put) - float(b.down) and is_instance_valid(p.goal):
				_jars.erase(p.goal)
				if is_same(p.spare, p.goal): p.spare = null
				p.goal.queue_free()
				p.goal = null
				p.has = true
			if p.t >= float(b.put): _go("s_go")
		"s_go": if _walk_to(zero + float(vat[0]), dt): _go("s_wait")
		"s_wait": if not area.shifts.mouth_busy(): _go("s_tip")
		"s_tip":
			var k := int(p.t / 0.1)
			if k >= 4 and p.has: _tip(n)
			n.led = {"anim": "put", "i": [0, 0, 0, 1][k] if k < 4 else 14}
			if p.t >= 1.0: _stow_next(n)
		"s_home": if _walk_to(0.0, dt): _go("s_done")
		"s_done": pass
		_: _stow_next(n)

func _stow_next(n: Node2D) -> void:
	if porter.has: return _go("s_go")
	var left: Array = _jars + ([porter.spare] if is_instance_valid(porter.spare) else [])
	if left.is_empty(): return _go("s_home")
	left.sort_custom(func(a: Sprite2D, b: Sprite2D) -> bool: return a.position.x > b.position.x)      # 离缸近的先拿
	porter["goal"] = left[0]
	_go("s_to")

## 顶起这只要站在哪
func _spot(n: Node2D, jar: Sprite2D) -> float:
	return roundf(jar.position.x + jar.texture.get_width() / 2.0) - float(all.jar_seller.porter.jar_dx) - float(n.spec.from)

## 往 x（离开头几像素）走一步，到了返回 true。怎么起步、怎么站定见 resident.gd 的 march
func _walk_to(x: float, dt: float) -> bool:
	var n: Node2D = porter.node
	n._x = float(n.spec.from) + porter.x + n._off
	var there: bool = n.march(float(n.spec.from) + x, _how("walk"), WALK, dt)
	porter.x = n._x - n._off - float(n.spec.from)
	return there

## 罐子离手：从她举着的地方翻进缸口
func _tip(n: Node2D) -> void:
	porter.has = false
	var vat: Array = all.jar_seller.porter.vat
	var c: Vector2 = main.people.corner("sand_ji_s2")
	var s := _jar_at(0.0)
	s.position = Vector2(n.position.x - n._off - 5.0, n.position.y - 50.0).round()      # 「放下」第二格里那只罐子的左上角
	s.region_enabled = true
	_falls.append({"s": s, "from": s.position, "to": c + Vector2(float(vat[1]) - s.texture.get_width() / 2.0, float(vat[2]) - s.texture.get_height()), "sill": c.y + float(vat[2]), "t": 0.0, "rang": false})

func _fall(dt: float) -> void:
	for f: Dictionary in _falls:
		f.t += dt
		var s: Sprite2D = f.s
		var size: Vector2 = s.texture.get_size()
		var u: float = minf(float(f.t) / 0.35, 1.0)
		var at: Vector2 = (f.from as Vector2).lerp(f.to, u) - Vector2(0, 4.0 * 9.0 * u * (1.0 - u))
		var down: float = maxf(float(f.t) - 0.35, 0.0)
		at.y += 70.0 * down + 300.0 * down * down
		s.position = at.round()
		var rows: float = clampf(float(f.sill) - s.position.y, 0.0, size.y) if down > 0.0 else size.y      # 过了缸口的那几行看不见
		s.region_rect = Rect2(0, 0, size.x, rows)
		s.visible = rows > 0.0
		if down > 0.16 and not f.rang:
			f.rang = true
			if absf(main.player.position.x - s.position.x) < 320.0: law.sfx("cup_clink", 0.8, -8.0)
		if rows <= 0.0: s.queue_free()
	_falls = _falls.filter(func(f: Dictionary) -> bool: return not f.s.is_queued_for_deletion())

## 新的一天：摊边上一只都没有，那一堆又是三只
func _afresh() -> void:
	for s in _jars + _heap: s.queue_free()
	if is_instance_valid(porter.spare): porter.spare.queue_free()
	_jars.clear()
	_heap.clear()
	porter.merge({"spare": null, "goal": null, "n": 0, "laid": false}, true)

## 换一步。头上有没有罐子看 porter.has；空着头的图还没有，就一直用顶着的
func _go(st: String) -> void:
	porter.st = st
	porter.t = 0.0
	porter.face = -1 if st in ["back", "take", "away", "s_home"] else 1
	if st == "s_to" and is_instance_valid(porter.goal) and _spot(porter.node, porter.goal) < porter.x - 0.5: porter.face = -1
	if st == "s_go" and porter.x > float(porter.node.spec.to) - float(porter.node.spec.from) - float(all.jar_seller.porter.stops[0]) + float(all.jar_seller.porter.vat[0]): porter.face = -1
	porter.turn = 0.0
	if porter.node.facing == porter.face: return _begin()
	porter.turn = 0.5
	porter.node.lead(_how("idle"), porter.node.facing)

## 头上空着的时候用空着的那套
func _how(anim: String) -> String:
	return anim + "_bare" if not porter.has and porter.node.look.book.anims.has(anim + "_bare") else anim

## 朝好了，开始做这一步
func _begin() -> void:
	var st: String = porter.st
	var anims: Dictionary = porter.node.look.book.anims
	var how := "idle"
	match st:
		"in", "back", "home", "s_to", "s_go", "s_home": how = "walk"
		"put": how = "put" if anims.has("put") else "haggle"
		"pick", "take", "s_pick": how = "pick"
	porter.node.lead(_how(how) if how in ["walk", "idle"] else how, porter.face)

func _can_put() -> bool:
	return is_instance_valid(porter.node) and ["put", "pick", "walk_bare", "idle_bare"].all(func(k): return porter.node.look.book.anims.has(k)) and ResourceLoader.exists(SET_DOWN)

func _jar_at(x: float) -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = load(SET_DOWN)
	s.centered = false
	s.position = Vector2(x - s.texture.get_width() / 2.0, float(porter.node.ground_fn.call(x + porter.node._off)) + 1.0 - s.texture.get_height()).round()
	_yard.add_child(s)
	return s

## 她来之前罐子堆在哪。搬走一只少一只
func _lay_heap() -> void:
	if porter.laid or not _can_put(): return
	porter.laid = true
	for x in all.jar_seller.porter.heap: _heap.append(_jar_at(float(porter.node.spec.to) + float(x) - float(all.jar_seller.porter.stops[0])))

## 放下的那一下
func _down(n: Node2D) -> void:
	_thud = 0.0
	if men.has("jar_seller") and men.jar_seller.over.is_empty():
		men.jar_seller.t = 0.0                                  # 从头打盹：这两秒里不会自己惊醒。动作接着放，不跳格
		men.jar_seller.k = 0
	if absf(main.player.position.x - n.position.x) < 320.0 and absf(main.player.position.y - n.position.y) < 160.0:
		law.sfx("jar_down" if ResourceLoader.exists("res://planets/audio/sfx/jar_down.wav") else "wood_knock")
	if not _can_put(): return
	var s := _jar_at(n.position.x - n._off + float(all.jar_seller.porter.jar_dx))
	porter.has = false
	if porter.n < all.jar_seller.porter.stops.size():
		_jars.append(s)
		porter.n += 1
	else: porter.spare = s

func _up() -> void:
	if not is_instance_valid(porter.spare): return
	porter.spare.queue_free()
	porter.spare = null
	porter.has = true

# ================================================================ 画
## 挂在他身上的：水雾、拴着的那只罐子。坐标从他脚底算
func _draw_fx(o: String) -> void:
	var m: Dictionary = men[o]
	var b := _book(o)
	var fx: Node2D = m.fx
	var f: int = m.node.facing
	if b.has("mist"):
		var sec := float(b.mist[1]) - float(b.mist[0])
		if m.over.is_empty() and m.t >= b.mist[0] and m.t < b.mist[1]: _mist(fx, m.t - float(b.mist[0]), sec, int(b.goods), m.get("cut", 0.0))
		for q: Array in m.get("puffs", []): _mist(fx, q[2], sec, int(b.goods), q[0], q[1])
	if b.has("string") and ties(o) > 0 and _pic and not sold_out(o):
		var q: Dictionary = b.string
		var t := _pic
		var x := roundf(float(q.at) * f)
		var y := roundf(float(m.node.ground_fn.call(m.node.position.x + x)) - m.node.position.y) + 1.0
		fx.draw_texture(t, Vector2(x - roundf(t.get_width() / 2.0), y - t.get_height()))
		var a := Vector2(float(q.hand[0]) * f, float(q.hand[1]))
		var z := Vector2(x + float(q.neck[0]), y + float(q.neck[1]))
		for i in 13:                                        # 线松松地垂一点，两头一头在手指上，一头绕着罐口
			var k := i / 12.0
			fx.draw_rect(Rect2((a.lerp(z, k) + Vector2(0, 3.0 * sin(k * PI))).round(), Vector2.ONE), Color8(226, 200, 160))
		fx.draw_rect(Rect2(z.round() + Vector2(-4, 0), Vector2(9, 1)), Color8(204, 172, 130))
	if o == "jar_seller" and _thud < 0.7 and is_instance_valid(porter.node):          # 放下时脚边扬起的土
		var at: Vector2 = porter.node.position - m.node.position + Vector2(float(all.jar_seller.porter.jar_dx), 0)
		for i in 12:
			var s := _r(i) * 2.0 - 1.0
			var u := _thud / (0.4 + 0.3 * _r(i + 40))
			if u < 1.0: fx.draw_rect(Rect2((at + Vector2(s * (4.0 + 12.0 * u), -5.0 * sin(u * PI) * _r(i + 80))).round(), Vector2.ONE), Color(0.93, 0.79, 0.62, 0.8 * (1.0 - u)))

static func _r(i: int) -> float:
	return fposmod(sin(i * 12.9898 + 4.1) * 43758.5453, 1.0)

## 一口水喷出去，散成一团雾挡在他脸前头，慢慢往菜上落
func _mist(fx: Node2D, t: float, sec: float, f: int, from: float = 0.0, to: float = INF) -> void:
	for i in 130:
		var born := _r(i) * 0.7
		if born < from or born >= to: continue              # 这一口里没有它
		var u := (t - born) / (sec - 0.7)
		if u <= 0.0 or u >= 1.0: continue
		var out := 1.0 - pow(1.0 - minf((t - born) / 0.45, 1.0), 2.0)
		var spread := _r(i + 200) - 0.5
		var x := 11.0 + out * (2.0 + 24.0 * _r(i + 400)) + sin(t * 2.0 + i) * 1.0
		var y := -27.0 + out * spread * 22.0 + 13.0 * u * u
		fx.draw_rect(Rect2(Vector2(roundf(x * f), roundf(y)), Vector2(2, 1) if i % 5 == 0 else Vector2.ONE), Color(0.99, 0.94, 0.86, 0.85 * minf((1.0 - u) * 2.5, 1.0)))

## 她的影子映在布上：他那张图再盖一层，只染布那几格，形状是她这一格的轮廓
func _hang_cloth(m: Dictionary, who: String) -> void:
	var s := Sprite2D.new()
	s.texture = load("res://planets/art/patrol/%s/%s.png" % [who, who])
	s.centered = false
	s.region_enabled = true
	s.material = ShaderMaterial.new()
	s.material.shader = CLOTH
	s.visible = false
	m.fx.add_child(s)
	m.cloth = s

func _process(dt: float) -> void:
	_table()
	_dish(men.jar_seller)
	var m: Dictionary = men.cloth_seller
	_pile(m)
	if m.cloth == null or not is_instance_valid(m.cloth): return
	var n: Node2D = m.node
	var dx: float = (main.player.position.x - n.position.x) * n.facing
	var b := _book("cloth_seller")                             # 偷过以后换了一套：没举布就没有影子
	var up: bool = m.over.is_empty() and _within(b.blind, m.t) and main.part in b.shadow
	m.cloth.visible = up and dx > 12.0 and dx < 90.0 and absf(main.player.position.y - n.position.y) < 24.0
	m["low"] = move_toward(float(m.get("low", 0.0)), 1.0 if main.player.duck else 0.0, dt * 4.0)
	if not m.cloth.visible: return
	var spr: Sprite2D = n.look._spr
	m.cloth.region_rect = spr.region_rect
	m.cloth.flip_h = spr.flip_h
	m.cloth.position = spr.position + n.look.position
	var mat: ShaderMaterial = m.cloth.material
	var held: String = n.look._anim
	mat.set_shader_parameter("face", float(n.facing))
	mat.set_shader_parameter("foot", -spr.position)
	mat.set_shader_parameter("back", 6.0 if held == "shake" else -20.0)      # 举着的布一直垂到他背后
	mat.set_shader_parameter("hem", -20.0 if held == "peek" else -17.0)
	var her: Sprite2D = _her()
	if her == null or her.texture == null or not her.is_visible_in_tree():
		m.cloth.visible = false
		return
	var cell: Rect2 = her.region_rect if her.region_enabled else Rect2(Vector2.ZERO, her.texture.get_size())
	var corner: Vector2 = her.global_position - main.player.global_position + her.offset - (cell.size / 2.0 if her.centered else Vector2.ZERO)
	var ahead: float = clampf(dx - 24.0, 14.0, 34.0) if held == "shake" else clampf(dx - 34.0, -2.0, 14.0)
	var tall: float = main.player.look.tall() + 4.0 if main.player.look.has_method("tall") else 48.0      # 帽子顶还高一点
	var small: float = minf(27.0 / tall, 0.52)                 # 整个人连帽子装得进一块布
	mat.set_shader_parameter("small", small)
	mat.set_shader_parameter("her", her.texture)
	mat.set_shader_parameter("cell", Vector4(cell.position.x, cell.position.y, cell.size.x, cell.size.y))
	mat.set_shader_parameter("flip", 1.0 if her.flip_h else 0.0)
	mat.set_shader_parameter("corner", corner.round())
	mat.set_shader_parameter("her_at", Vector2(ahead * n.facing, lerpf(-18.0, tall * small - 16.0, float(m.low))).round())      # 蹲下就整个落到布底下去了

## 她这会儿的那张图。老章鱼、穿大衣的都叫 _spr（穿大衣的贴的是一张小画布，帽子大衣触手全在里头）
func _her() -> Sprite2D:
	return main.player.look.get("_spr") as Sprite2D

## 脚边那叠布：几块就画几块，卖完了地上就空了
func _pile(m: Dictionary) -> void:
	var left: int = clampi(int(law.eco.has("cloth_seller").stock.get("cloth", 0)), 0, 3)
	if not is_instance_valid(m.get("pile")) or int(m.get("left", -1)) == left: return
	m["left"] = left
	var s: Sprite2D = m.pile
	s.visible = left > 0
	if left == 0: return
	var t: Texture2D = load(PILE % ["一块", "两块", "三块"][left - 1])
	s.texture = t
	s.position = Vector2(PILE_X, float(m.node.ground_fn.call(m.node.position.x + PILE_X + 12.0)) - m.node.position.y + 1.0 - t.get_height()).round()

## 菜桌：桌上两把，筐里算一把。少一把桌上就少一把，桌子空了还剩筐里的，全没了筐也空。桌子那块读进来的时候是满的，这里再换。绕圈的那份副本一起换
func _table() -> void:
	if area == null or area.town == null: return
	if _desks.is_empty():
		for i: int in area.town.props.size(): if str(area.town.props[i].spec.file) in [TABLE, BASKET]: _desks.append(i)
	var left: int = int(law.eco.has("greens_seller").stock.get("greens", 0))
	var all_of: int = int(law.eco.data.planets.canyon.people.greens_seller.stock.greens)
	var table: String = "满" if left >= all_of else "少一把" if left == all_of - 1 else "空"
	for i: int in _desks:
		var s: Sprite2D = area.town.props[i].node as Sprite2D
		var file := str(area.town.props[i].spec.file)
		var want: String = table if file == TABLE else "满" if left > 0 else "空"
		if s == null or not is_instance_valid(s) or str(s.get_meta("shown", "满")) == want: continue
		if file == BASKET and want == "空" and not ResourceLoader.exists(TABLE_PIC % [file, "空"]): continue
		if not s.has_meta("full"): s.set_meta("full", s.texture)
		s.set_meta("shown", want)
		s.texture = s.get_meta("full") if want == "满" else load(TABLE_PIC % [file, want])

## 罐子摊他跟前那只碗：碗在不在、里头的陶片少没少
func _dish(m: Dictionary) -> void:
	if not is_instance_valid(m.get("dish")): return
	var s: Sprite2D = m.dish
	var him: Dictionary = law.eco.has("jar_seller")
	s.visible = int(him.stock.get("clay_bowl", 0)) > 0
	s.frame = int(int(him.purse.get("shard", 0)) < int(law.eco.who("jar_seller").purse.shard))
	var x: float = float(all.dish.x) * float(m.node.facing)
	s.position = Vector2(x - s.texture.get_width() / 4.0, float(m.node.ground_fn.call(m.node.position.x + x)) - m.node.position.y + 1.0 - s.texture.get_height()).round()

func _lay_dish(m: Dictionary) -> void:
	if not main.newlook or not ResourceLoader.exists(DISH): return
	var s := Sprite2D.new()
	s.texture = load(DISH)
	s.hframes = 2
	s.centered = false
	m.node.add_child(s)
	m["dish"] = s

func _lay_pile(m: Dictionary) -> void:
	m["left"] = -1
	if not ["一块", "两块", "三块"].all(func(k: String) -> bool: return ResourceLoader.exists(PILE % k)): return
	var s: Sprite2D = Sprite2D.new()
	s.centered = false
	s.show_behind_parent = true
	m.node.add_child(s)
	m.node.move_child(s, 0)                                    # 压在他和小凳后头
	m["pile"] = s

## 别处的人也借这个框说一句：drinker.gd 的淘叔
func say(who: Node2D, text: String) -> void:
	_say = {"who": "", "node": who, "text": text, "t": 0.0}

func _draw_say() -> void:
	if _say.is_empty() or _say.t < 0.0 or main.busy: return
	var from: Variant = _say.node if _say.has("node") else men[_say.who].node      # 不写类型：人可能刚收走
	if not is_instance_valid(from): return
	var n: Node2D = from
	var a := minf(minf(_say.t * 5.0, (3.0 - _say.t) * 3.0), 1.0)
	var foot: Vector2 = (n.position - main.area.origin).round()
	var p: CharacterBody2D = main.player
	var hero: Vector2 = (p.feet() - main.area.origin).round()
	if p.look.has_method("aside"): hero.x += p.look.aside()
	var tall: float = p.look.tall() if p.look.has_method("tall") else 44.0
	var hat := Rect2(hero - Vector2(18, tall + 5), Vector2(36, 29))
	var keys: Rect2 = main.prompt.get_rect().grow(5) if main.prompt.is_visible_in_tree() else Rect2()
	var box := UI_TEXT.bubble_rect(_say.text, foot - Vector2(0, 48))
	# 同一句离开按键后仍跟着说话的人，别因为换了可交互对象又掉回帽子上。
	box.position.y -= float(_say.get("lift", 0))
	var y := box.position.y
	box = _say_space(box, foot, hat, keys)
	if box.position.y < y: _say.lift = float(_say.get("lift", 0)) + y - box.position.y
	UI_TEXT.draw_bubble(_bubble, _say.text, box, a)

## 招呼是路过时说的，给帽子和正在点的提示留出位置，按键本身不挪。
static func _say_space(box: Rect2, foot: Vector2, hat: Rect2, keys: Rect2) -> Rect2:
	var obstacles := [hat, keys] if hat.position.y > keys.position.y else [keys, hat]
	for other: Rect2 in obstacles:
		if other.has_area() and box.intersects(other): box.position.y = other.position.y - box.size.y
	# 头顶已经到屏幕边缘时，改放在两个人的脚下。
	if box.position.y < 4:
		box.position.y = minf(266 - box.size.y, maxf(foot.y, hat.end.y + 36) + 5)
	return box
