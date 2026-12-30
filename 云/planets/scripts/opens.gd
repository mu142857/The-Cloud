extends Node2D
## 堵着的路，走到跟前打通：推开、打开、放下来。打通了就一直通着，写进存档（save.gd），退出再进来还是通的。area.gd 建。
## 数据是 actions 里的一条，写在块的 walk.json 里（at 只写点的名字、坐标从块的左上角算），或者大地图的 json 里（at 写「块/点」，坐标和 blocks 的 at 一样）：
##   {at 站在哪个点按, flag 打通了记这个名字, kind "推开" / "打开" / "放下来", other 堵着的那一头是哪个点：站在那儿只说「这一边打不开」（两边都能打通就写两条、同一个 flag）,
##    pic {pic 横着排的一条图：第一格是堵着的样子，最后一格是打通以后的样子，中间是动作, cells 几格, ms 一格多久（不写 100）, at [左, 上], front 画在人前面}}
## 写了 reel 的（砂岩星球那几处，tools/locks_make.py 出的）不用 pic：data/locks/ 里一份 {pic 零件图, cells 每个零件在图里哪一块, ms 一拍多久, layers 画在哪几层,
##   frames 每一拍每一层摆哪些零件 [第几个, x, y, …], shut / go / open / no 这四段各放哪几拍（shut 循环放；no = 从堵着的那头按，晃一下又回去）, cue 动作放到第几拍出什么声音}。
##   坐标是镇坐标。actions 里另外能写：look 按下去镜头看哪里（look_from 第几秒开始看，look_till 看到第几秒，不写就看到快放完）、look_no 从堵着的那头按看哪里、hang 打通以后交给 hang.gd 接着晃的那一件叫什么（堵着的时候先从它那儿拿走）。
## 怎么打开：
##   startle 放 go 的时候旁边谁吓一跳，写法看 _startle。
##   dx 站在那个点往右几格的地方按。of 同一处旁边另外能按的地方，不会打通：try 放主卷里的哪一段（搬一块坯，又滑回去）；take 拿走旁边的哪一件（抽错的木头，抽出来就一直躺着）。
##   wait "roar" 要等大喝水的吼（law.roaring()）才放得下来，没等到就放 early 那一段。near 站到对的那根跟前，旁边哪一件自己动起来（土簌簌掉）。light 打通以后太阳光里哪一个开关亮（sun.gd）。unlock 打通以后交给 hang.gd 的是哪一架（踩上去会动/<区>/件.json 的 locked）。
##   data/locks/ 里另外两样：side 旁边自己动的小件 {名字: {layer, frames, in 还在 / out 正在倒 / gone 倒完, start 主卷打通时第几秒跟着倒（有 flow / flowed 的放这两段：让土冲下去）, near 站在跟前才放, behind 压在主卷底下}}；tie 拴在绳梯上的那根绳，打通以后跟着梯子晃（写法看最下面的 Tie）；cues 除了 go，别的几段的声音（shut 的只有人在堵着的那头听得见）。
##   tie 按住打结（老吊桥西头），{post 绳子从桩上哪儿拿（镇坐标）, sec 按住几秒, open 哪条路早就通了就不用打}。先甩上去套住、拽回滑子，再勒紧（Toss）。打好了记自己的 flag，绳子以后一直拴着。
##   need 先得有哪个 flag 才肯：没有就放 refuse 那一段，refuse = {seq, who 说话的人头在哪（镇坐标，脚底）, say 哪个词, at 第几秒喊, look 第几秒镜头去看绳上那只滑子, till 看到第几秒}。say 肯了以后说哪个词 [第几秒, 词]。
##   call（带 of）从对面叫他放：站在另一头也能打通，放的是主卷的 go，自己没有图。after 先得有哪个 flag 才轮到它；say [第几秒, 哪个词, 声音从哪儿来]（镇坐标，人在画面外头，话贴着那边）。
## 写了 run 的不放这里的图，交给凉沟（lianggou.gd 的 run）：摇绞盘开水闸、松开菜筐的刹车。放完它自己记 flag。
## 哪条路堵着：那条路写 requires = flag。路在别的块里、不想动它的 walk.json，就在大地图里写 locks: [{a, b, requires}]。

const PIXEL_TURN := preload("res://planets/scripts/pixel_turn.gd")
const EARS := preload("res://planets/scripts/ears.gd")
const HEAR := 230.0                  # 堵着的那头，离多近听得见上头的动静
const NEAR := 900.0                  # 离画面中间多近开始读图
var area: Node2D
var main: Node
var list: Array[Dictionary] = []     # 有 kind 的那些 actions
var _now := {}                       # 正在打通的那一件
var _t := 0.0
var _fuss := {}                      # 正在旁边搬坯、抽木头：{a, seq 哪一段, t, at 她站的地方}。不锁住她，一走开就算了
var _bowl := {}                      # 端着面来搬：碗先搁在背后，做完再端。{a, soup, way 干活脸朝哪边, x 身子站到哪, at 她站的地方, t, st down 放 / work 干活 / up 端 / off 走开了}
var _tying := {}                     # 正按着打结：{a, t, tug 离下一拽还有几秒}
var _left := 0.0                     # 松了手、绳子还搭着：打到第几秒了。0 = 没搭着
var _toss: Toss                      # 甩上去的那截绳
var _saying := {}                    # 过一会儿要喊的那句：{t, at, key}
var _mouth: Node2D                   # 画在卷里的人（葱爷）没有节点，说话的框挂在这儿
var _looking := {}                   # 镜头正看着哪一件的动静：{at, from 几秒开始, till 几秒放开, t}

const HERO := preload("res://planets/scripts/look_hero.gd")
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
		if x.spec.has("refuse"):
			x["speaker"] = area.v(x.spec.refuse.who) + area.v(x.spec.zero)
		if x.reel:
			x.reel.under = x.other
			x.reel.at = x.pos
		if x.spec.get("wait", "") == "roar":
			var vane := WellVane.new()
			vane.position = x.pos + Vector2(-19, 0)
			vane.z_index = int(area.chen_z) - 1
			add_child(vane)
			x["vane"] = vane
		list.append(x)
	for x in list: if x.spec.has("of"): x["boss"] = list[list.find_custom(func(q): return q.reel != null and q.flag == x.spec.of)]
	for x in list: if x.spec.has("tie"):
		_toss = Toss.new()
		_toss.z_index = int(area.chen_z) - 1
		_toss.post = area.v(x.spec.tie.post) + area.v(x.boss.spec.zero)      # 桩、说话的人写的都是镇坐标
		add_child(_toss)

## 这会儿能不能打通："" 能，"side" 站错了边
## 带 by 的（大秤、水窖后门塞进来的）问它自己，返回的是要显示哪个词
func why_not(a: Dictionary, at: Vector2) -> String:
	if a.has("by"): return a.by.why_not(a)
	if a.spec.has("tie"): return ""
	return "side" if at.distance_to(a.other) < at.distance_to(a.pos) else ""

## 镜头往动静那边挪几成：x y = 看哪里，z = 几成。main.gd 的 _cam_target 每帧来问
func peek() -> Vector3:
	if _looking.is_empty(): return Vector3.ZERO
	var t: float = _looking.t
	var k := smoothstep(float(_looking.from), float(_looking.from) + LOOK_IN, t) * (1.0 - smoothstep(float(_looking.till), float(_looking.till) + LOOK_OUT, t))
	return Vector3(_looking.at.x, _looking.at.y, k)

func _look(at: Variant, from: float, till: float) -> void:
	if at is Array: _looking = {"at": area.v(at), "from": from, "till": maxf(till, from + LOOK_IN), "t": 0.0}

## 太阳光、水光照不照得下来：0 盖着，1 开了，推开的那几秒慢慢亮。stream.gd（needs）和下面的 _shine 问
func lit(flag: String) -> float:
	if main.flag(flag): return 1.0
	if _now.get("flag", "") != flag or not _now.get("reel"): return 0.0
	return smoothstep(0.25, 0.85, (_t - _lead(_now)) / _now.reel.long("go"))

func _shine() -> void:
	var sun: Object = main.air.sun if main.air else null
	if sun == null: return
	for a in list:
		if not a.spec.has("light"): continue
		var k := lit(a.flag)
		if sun._switches.get(a.spec.light, -1.0) != k: sun.switch(str(a.spec.light), k)

## 大喝水的正在吼，盖得住梯子响。它清掉了、或者拔过一层小耳朵的接头，就什么时候放都行
func _covered() -> bool:
	if main.people.law.roaring(): return true
	var b: Dictionary = EARS.book()
	return main.flag(str(b.breath.gone)) or b.floors.any(func(q): return main.flag(str(q.flag)))

# ---------------------------------------------------------------- 老吊桥西头打结
## 绳上那只滑子（slider.gd 的 top）。没有它（自测、图没导入）就没有这回事：不用打结，葱爷也肯放
func _on_rope() -> Node2D:
	var law: Node = main.people.law
	return law.slider_top if is_instance_valid(law.slider_top) else null

## 滑子退回洞里，才可以收紧活套
func _may_tie() -> bool:
	var s: Node2D = _on_rope()
	return s != null and s.can_tie(float(s.rule.knot.sec) - float(_tying.get("t", _left)))

func _tie(a: Dictionary) -> bool:
	var s: Node2D = _on_rope()
	if s == null or s.tied or s.state != 0 or not _tying.is_empty(): return false
	_tying = {"a": a, "t": _left, "pull": 0.0}
	_left = 0.0
	main.player.frozen = true
	main.player.velocity = Vector2.ZERO
	main.player.facing = 1
	return true

## 套在粗绳的哪儿（世界坐标）：滑子掉头的地方往东 34，疙瘩就在那儿
func _hook() -> Vector2:
	var s: Node2D = _on_rope()
	var x: float = float(s.rule.knot.turn) + 34.0
	return s.base + s.knot_at(x)

func _untie() -> void:
	if _tying.is_empty(): return
	_tying = {}
	_toss.t = -1.0
	if not main.player.carried: main.player.frozen = false

func _tie_on(dt: float) -> void:
	var p: CharacterBody2D = main.player
	var q: Dictionary = _tying.a.spec.tie
	if not main.act_held() or p.state != "ground" or p.carried or p.stun > 0.0 or main.busy or p.look.disguised() or _on_rope() == null or _on_rope().state != 0 or ["left", "right", "jump", "hide"].any(p._held):
		var at: float = _tying.t
		var hers: bool = p.state == "ground" and not p.carried and p.stun <= 0.0 and not main.busy and not p.look.disguised() and _on_rope() != null and _on_rope().state == 0
		_untie()
		if hers and at >= float(Toss.FLY[1]):      # 自己松的手，绳子已经搭上：就搭在那儿，再按从这儿接着拽
			_left = at
			_toss.t = at
			_toss.hand = Vector2.INF
			_toss.queue_redraw()
		return
	var was: float = _tying.t
	_tying.t += dt
	# 来早了也能拉，不用空等整趟巡逻。灯还在桥上就反复收绳，等轮子过了套才打死结。
	var pose: float = _tying.t
	if _tying.t >= 0.95 and not _may_tie():
		_on_rope().tug_home()
		_tying.t = 0.95
		_tying.pull += dt
		pose = 0.95 + 0.19 * sin(float(_tying.pull) * 6.0)
	p.look.tossing(pose, float(q.sec))
	for c: Array in [[Toss.FLY[0], "rope_throw"], [0.95, "wood_knock"], [1.4, "wood_knock"]]: if was < float(c[0]) and _tying.t >= float(c[0]): main.people.law.sfx(c[1])      # 甩出去；两下拽到底
	_toss.hand = p.look.toss_tip()
	_toss.knot = _hook()
	_toss.t = pose
	if float(_tying.t) < float(q.sec): return
	var flag: String = _tying.a.flag
	_untie()
	main.people.law.sfx("rope_throw")
	main.open_up(flag)

## 他不肯：摇头，喊一句，抬手指对岸，镜头跟过去半秒，滑子正滑过来
func _refuse(a: Dictionary) -> bool:
	var q: Dictionary = a.spec.refuse
	var r: Reel = a.reel
	if not r.ready() or not r.play(str(q.seq) if r.book.has(str(q.seq)) else "no"): return false
	var p: CharacterBody2D = main.player
	p.facing = 1 if p.position.x < a.speaker.x else -1
	if p.look.has_method("wave_up"): p.look.wave_up()
	_say(a.speaker, str(q.say), float(q.at))
	_on_rope().come()
	_look([0, 0], float(q.look), float(q.till))
	_looking["after"] = _on_rope()
	_looking["from_post"] = p.position
	return true

func _say(who: Vector2, key: String, wait: float) -> void:
	if _mouth == null:
		_mouth = Node2D.new()
		add_child(_mouth)
	_mouth.position = who
	_saying = {"t": wait, "key": key}

func _speak(dt: float) -> void:
	if _saying.is_empty(): return
	_saying.t -= dt
	if _saying.t > 0.0: return
	if is_instance_valid(main.people.law.pickings): main.people.law.pickings.say(_mouth, main.word(_saying.key))
	_saying = {}

## 站在对面叫他放（老吊桥西头打完结，不用再绕回葱家）。卷是主卷的，这一条自己没有：两条都挂着同一卷，会一帧走两步
func _call(a: Dictionary) -> bool:
	var c: Dictionary = a.spec.call
	var q := {"flag": a.flag, "reel": a.boss.reel, "pos": a.pos, "speaker": a.boss.speaker, "spec": a.spec}
	var lead := _lead(q)
	if not q.reel.go(lead): return false
	_now = q
	_t = 0.0
	main.player.frozen = true
	main.player.velocity = Vector2.ZERO
	main.player.facing = 1
	_look(a.spec.get("look", null), lead + float(a.spec.look_from), lead + float(a.spec.look_till))
	_say(area.v(c.say[2]) + area.v(a.boss.spec.zero), str(c.say[1]), lead + float(c.say[0]))
	return true

## 旁边另外能按的：不会打通，看得出不是它
func _fiddle(a: Dictionary) -> bool:
	var r: Reel = a.boss.reel
	if not _fuss.is_empty() or str(_bowl.get("st", "work")) != "work": return false
	var seq := str(a.spec.get("take", a.spec.get("try", "")))
	var lead := HERO.WORK_LEAD if HERO.WORK.has(seq) and main.player.look.has_method("work") else 0.0
	if lead > 0.0 and _lay_first(a, seq): return false
	if a.spec.has("take"):
		if not r.take(seq, lead): return false
		a["used"] = true                         # 抽出来了，这儿就没得按了
	elif r.play(seq, lead): _look(a.spec.get("look", null), lead, lead + r.long(seq) - 0.3)
	else: return false
	if lead > 0.0: _fuss = {"a": a, "seq": seq, "t": 0.0, "at": main.player.position}
	return false

## 两只手要空出来：碗先搁在背后那边（前头是坯和木头），放好了自己接着搬。没端着碗返回 false
func _lay_first(a: Dictionary, seq: String) -> bool:
	if not _bowl.is_empty(): return false
	var soup: Node = area.get_node_or_null("一碗热面")
	if soup == null or not soup.holding() or not main.player.look.has_method("stand_aside"): return false
	var p: CharacterBody2D = main.player
	var way: int = int(HERO.WORK[seq][0])
	var x: float = a.pos.x + float(HERO.WORK[seq][1])
	p.facing = -way
	var sec: float = float(soup.lay_by())
	if sec <= 0.0: return false
	_bowl = {"a": a, "soup": soup, "way": way, "x": maxf(x, p.position.x) if way < 0 else minf(x, p.position.x), "at": p.position, "t": sec, "st": "down"}
	return true

func _bowl_on(dt: float) -> void:
	var p: CharacterBody2D = main.player
	var soup: Node = _bowl.soup
	if not is_instance_valid(soup) or not soup.holding():
		_bowl = {}
		return
	if p.state != "ground" or p.carried or p.stun > 0.0 or p.position.distance_to(_bowl.at) > 3.0 or p.look.disguised(): _bowl.st = "off"
	_bowl.t -= dt
	match str(_bowl.st):
		"off":                                   # 走开了：碗落了地再捞回来
			if float(soup.take_up()) > 0.0: _bowl = {}
		"down":
			p.look.stand_aside(_bowl.x)
			if _bowl.t > 0.0: return
			p.facing = _bowl.way
			_bowl.st = "work"
			_fiddle(_bowl.a)
		"work":
			if not _fuss.is_empty(): return
			p.facing = -int(_bowl.way)
			p.look.stand_aside(_bowl.x)
			_bowl.t = float(soup.take_up())
			_bowl.st = "up"
		"up":
			p.look.stand_aside(_bowl.x)
			if _bowl.t <= 0.0: _bowl = {}

## 每个物理帧叫一次她的动作。还没够到就走开了：坯、木头当没碰过
func _fuss_on(dt: float) -> void:
	var p: CharacterBody2D = main.player
	var seq: String = _fuss.seq
	if p.state != "ground" or p.carried or p.stun > 0.0 or not _now.is_empty() or p.position.distance_to(_fuss.at) > 3.0 or p.look.disguised():
		if _fuss.t < HERO.WORK_LEAD:
			_fuss.a.boss.reel.call_off(seq)
			if _fuss.a.spec.has("take"): _fuss.a["used"] = false
			_looking = {}
		_fuss = {}
		return
	p.look.work(seq, _fuss.t, _fuss.a.pos)
	_fuss.t += dt
	if _fuss.t >= float(HERO.WORK[seq][2][-1][1]): _fuss = {}

func press(a: Dictionary) -> bool:
	if not _now.is_empty() or main.flag(a.flag): return false
	if a.has("by"): return a.by.why_not(a) == "" and a.by.run(a.run)      # 另外塞进来的（水嘴、门闩、闸板……）没有 spec，要最先问
	if a.spec.has("tie"): return _tie(a)
	if a.spec.has("call"): return _call(a)
	if a.spec.has("of"): return _fiddle(a)
	var why := why_not(a, main.player.position)
	if why != "":
		if a.get("reel") and why == "side" and a.reel.play("no"):      # 站错了边：晃一下、掉点渣，又回去
			a["tried"] = true
			main.people.law.sfx("wood_knock")
			_look(a.spec.get("look_no", null), 0.0, a.reel.long("no"))
		return false
	if a.run != "": return area.gou != null and area.gou.run(a.run)
	if a.spec.get("wait", "") == "roar" and a.get("reel"):
		if not _covered():
			if a.reel.play(str(a.spec.early)):
				# 看得到她的手、梯子和风标。真正放开才追到井底。
				_look([a.pos.x, a.pos.y + 22], 0.0, 1.1)
			return false
		if a.reel.state == a.spec.early: a.reel._turn("shut") # 吼声已经到了，重试不用等回弹
	if a.spec.has("need") and not main.flag(a.spec.need) and a.get("reel") and _on_rope() != null:
		_refuse(a)
		return false
	var lead := _lead(a)
	if a.get("reel") and not a.reel.go(lead): return false             # 图还没读进来，或者上一下还没完
	_now = a
	_t = 0.0
	main.player.frozen = true
	if a.get("reel"): _look(a.spec.get("look", null), lead + float(a.spec.get("look_from", 0.0)), lead + float(a.spec.get("look_till", a.reel.long("go") - 0.4)))
	for q: Array in a.spec.get("startle", []): _startle(q, a.pos, lead)
	if a.spec.has("say"): _say(a.speaker, str(a.spec.say[1]), lead + float(a.spec.say[0]))
	return true

## 她的手先够到，东西再动（look_hero.gd 的 WORK_LEAD）。镜头、旁人吓一跳、喊话、光都跟着晚。没画动手的那几处不等
func _lead(a: Dictionary) -> float:
	return HERO.WORK_LEAD if a.get("reel") and HERO.WORK.has(a.flag) and main.player.look.has_method("work") else 0.0

## 旁边坐着、站着的人不能一动不动。q = [谁, 正在做哪个动作, 几秒后, [[图里第几格, 停几拍], …]]
func _startle(q: Array, at: Vector2, lead: float) -> void:
	for n in main.residents:
		if not is_instance_valid(n) or str(n.spec.who) != str(q[0]) or n.position.distance_to(at) > 700.0: continue
		if str(q[1]) in [str(n.spec.get("act", "")), str(n.spec.get("base", ""))]: n.startle(q[3], lead + float(q[2]))

## 镜头一下子换了地方（传送、读档），跟前的当场读好，不许走到跟前才冒出来。main.gd 叫
func finish(mid: Vector2) -> void:
	_looking = {}
	for a in list: if a.reel: a.reel.finish(mid, main.flag(a.flag))

func _physics_process(dt: float) -> void:
	if not _tying.is_empty(): _tie_on(dt)
	if not _fuss.is_empty(): _fuss_on(dt)
	if not _bowl.is_empty(): _bowl_on(dt)
	if not _now.is_empty() and _lead(_now) > 0.0: main.player.look.work(_now.flag, _t, _now.get("speaker", _now.pos))

func _process(dt: float) -> void:
	var mid: Vector2 = area.origin + main.VIEW / 2
	_shine()
	_speak(dt)
	# 葱爷指给她看的时候仍能走。走开就让镜头跟回人，别从梯子上追到半空。
	if _looking.has("from_post") and (main.busy or main.player.position.distance_to(_looking.from_post) > 20.0):
		_looking = {}
	if not _looking.is_empty():
		_looking.t += dt
		if is_instance_valid(_looking.get("after")):
			_looking.at = _looking.after.spot()
			if _looking.t > 0.65 and _looking.t < _looking.from and main.player.look.has_method("gaze"):
				main.player.look.gaze(main.player.position + Vector2(main.player.facing * 67, -92))
		if _looking.t > float(_looking.till) + LOOK_OUT: _looking = {}
	for a in list:
		if a.spec.has("call"): a["used"] = _on_rope() != null and not main.flag(str(a.spec.call.after))
		if a.spec.has("tie"):
			a["used"] = main.flag(str(a.spec.tie.open)) or _on_rope() == null
			var tied: bool = _on_rope() != null and _on_rope().tied
			if _left > 0.0 and (tied or _on_rope() == null or main.player.carried or main.player.position.distance_to(a.pos) > 60.0):
				_left = 0.0
				_toss.t = -1.0
			if (tied or _left > 0.0) and _toss.knot != _hook():
				_toss.knot = _hook()
				_toss.queue_redraw()
			if tied != _toss.done or _toss.t != _toss.drawn: _toss.queue_redraw()
			_toss.done = tied
		if a.reel:
			a.reel.tick(dt, mid, main.flag(a.flag))
			if a.has("vane") and absf(mid.x - a.pos.x) < 330 and absf(mid.y - a.pos.y) < 230:
				a.vane.air(main.clock, main.people.law.roaring(), a.reel.state == a.spec.early)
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
	_untie()
	if not _now.is_empty(): main.player.frozen = false

# ---------------------------------------------------------------- 一处一卷
class Reel:
	var spec: Dictionary
	var host: Node2D
	var book := {}                       # data/locks/ 那一份，走近了才读，走远了丢掉
	var tex: Texture2D
	var state := "shut"
	var t := 0.0
	var _idle := 0.0                     # t 还是负的时候（等她伸手），堵着那段放到第几秒
	var box := Rect2()                   # 这一处占多大
	var under := Vector2.ZERO            # 堵着的那头
	var at := Vector2.ZERO               # 按的地方
	var _parts: Array[Part] = []
	var _side := {}                      # 旁边自己动的小件：名字 → {part, s 在哪一段, t}
	var _kept := {}                      # 哪几件已经拿走了。图放掉、再读进来还记得
	var _task := -1
	var _asked := false
	var _next := {}
	var _held: Object                    # 从 hang.gd 拿来的那一件
	var _place := 0
	var _given := false                  # 收着的那架梯子已经交给 hang.gd 了
	var _tie: Tie                        # 拴在梯子上的那根绳，打通以后跟着梯子晃
	var _hold := 0.0                     # 刚放完，最后一拍再留一会儿：交给 hang.gd 的要等它画出来，中间不能空一下

	func _init(s: Dictionary, h: Node2D) -> void:
		spec = s
		host = h
		box = Rect2(float(s.box[0]), float(s.box[1]), float(s.box[2]) - float(s.box[0]), float(s.box[3]) - float(s.box[1]))
		box.position += h.area.v(s.zero)

	func ready() -> bool: return not _parts.is_empty()
	func long(seq: String) -> float: return book[seq].size() * float(book.ms) / 1000.0

	## wait = 先等几秒，等她的手够到。这几秒接着放堵着的样子
	func go(wait := 0.0) -> bool:
		if not ready() or state != "shut": return false
		_idle = t + wait
		_turn("go")
		t = -wait
		return true

	## 放一段，放完回到堵着的样子
	func play(seq: String, wait := 0.0) -> bool:
		if not ready() or state != "shut": return false
		_idle = t + wait
		_turn(seq)
		t = -wait
		return true

	## 还在等她伸手，她走开了：当没按过
	func call_off(n: String) -> void:
		if state == n and t < 0.0: _turn("shut")
		if _side.has(n) and _side[n].s == "out" and _side[n].t < 0.0:
			_side[n].s = "in"
			_side[n].t = 0.0
			_kept.erase(n)

	func take(n: String, wait := 0.0) -> bool:
		if not ready() or state != "shut" or not _side.has(n) or _side[n].s != "in": return false
		_side[n].s = "out"
		_side[n].t = -wait
		_kept[n] = true
		return true

	func _turn(s: String) -> void:
		state = s
		t = 0.0

	func tick(dt: float, mid: Vector2, opened: bool) -> void:
		_borrow(opened)
		_give(opened)
		var near: bool = box.grow(NEAR).has_point(mid)
		if near and not ready(): _load()
		elif not near and ready() and state != "go": _drop()
		if not ready(): return
		if opened and not state in ["go", "open"]: _turn("open")
		elif not opened and state == "open": _turn("shut")
		var was := t
		t += dt
		var seq: Array = book[state]
		var step := float(book.ms) / 1000.0
		var k := int(t / step)
		var feet: Vector2 = host.main.player.position
		var cues: Array = book.cue if state == "go" else book.get("cues", {}).get(state, [])
		if not cues.is_empty() and (state != "shut" or feet.distance_to(under) < HEAR and feet.distance_to(under) < feet.distance_to(at)):
			var whole := seq.size() * step       # shut 是一圈圈放的
			for c: Array in cues:
				var due := int(c[0]) * step + (floorf(was / whole) * whole if state == "shut" else 0.0)
				if due < was and state == "shut": due += whole
				if due >= was and due < t: host.main.people.law.sfx(str(c[1]))
		_aside(dt, step, opened, feet)
		if k >= seq.size():
			if state == "go":
				state = "open"               # 旗子由 opens 下一步记上
				_hold = 0.12
			elif not state in ["shut", "open"]: _turn("shut")
		if _hold > 0.0:
			_hold -= dt
			_show(int(book.go[-1]))
		elif t < 0.0: _show(int(book.shut[int((_idle + t) / step) % book.shut.size()]))
		else: _show(int(book[state][k % book[state].size()]))

	func _aside(dt: float, step: float, opened: bool, feet: Vector2) -> void:
		for n: String in _side:
			var q: Dictionary = _side[n]
			var e: Dictionary = book.side[n]
			var seq: Array = []
			q.t += dt
			if e.has("near"):                    # 站到跟前才动
				if state == "shut" and absf(feet.x - at.x) < 12.0 and absf(feet.y - at.y) < 24.0: seq = e.near
				else: q.t = 0.0
			else:
				if q.s == "in" and (opened and state == "open" or state == "go" and t >= float(e.start)):
					var pour: bool = e.has("flow")       # 没抽的那根跟着土一起冲下去，和抽错了躺在脚边的不一样
					q.s = ("flowed" if pour else "gone") if opened else ("flow" if pour else "out")
					q.t = 0.0
				if q.s == "out" and int(q.t / step) >= e.out.size(): q.s = "gone"
				if q.s == "flow" and int(q.t / step) >= e.flow.size(): q.s = "flowed"
				seq = e[q.s]
				if q.s == "out": for c: Array in e.get("cue", []): if int(c[0]) * step >= q.t - dt and int(c[0]) * step < q.t: host.main.people.law.sfx(str(c[1]))
			q.part.turn(PackedInt32Array() if seq.is_empty() else e.frames[int(seq[maxi(int(q.t / step), 0) % seq.size()])])

	## 传送、读档、进门：当场读好，画出来
	func finish(mid: Vector2, opened: bool) -> void:
		if box.grow(NEAR).has_point(mid) and not ready(): _load(true)
		tick(0.0, mid, opened)

	func _show(f: int) -> void:
		for i in _parts.size(): _parts[i].turn(book.frames[f][i])
		if _tie: _tie.follow(state == "open" and _hold <= 0.0)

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
		var names: Array = book.get("side", {}).keys()          # behind 的先摆：压在主卷底下（断木让土埋住半截）
		for n: String in names: if book.side[n].has("behind"): _add_side(n)
		for l: String in book.layers: _parts.append(_part(l))
		for n: String in names: if not book.side[n].has("behind"): _add_side(n)
		if book.has("tie") and host.area.gou and host.area.gou.hang:
			_tie = Tie.new()
			_tie.hang = host.area.gou.hang
			_tie.q = book.tie
			_place_part(_tie, str(book.tie.layer))

	func _add_side(n: String) -> void:
		_side[n] = {"part": _part(str(book.side[n].layer)), "s": "gone" if _kept.has(n) else "in", "t": 0.0}

	func _part(l: String) -> Part:
		var p := Part.new()
		_place_part(p, l)
		return p

	func _place_part(p: Part, l: String) -> void:
		var main_z: int = host.area.stream.z_of["main"]
		p.tex = tex
		p.position = host.area.v(spec.zero)
		p.cells = book.cells
		# 镇上的几层照分层来；gou = 凉沟里吊桥那一层（hang.gd 的）；top = 街上的人前面、她后面
		p.z_index = {"gou": main_z + 1, "top": int(host.area.chen_z) - 1}.get(l, int(host.area.stream.z_of[l]) if host.area.stream.z_of.has(l) else main_z)
		host.add_child(p)

	func _read() -> void:
		var b: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(str(spec.reel)))
		for f: Array in b.frames: for i in f.size(): f[i] = PackedInt32Array(f[i])
		for e: Dictionary in b.get("side", {}).values(): e.frames = e.frames.map(func(f: Array) -> PackedInt32Array: return PackedInt32Array(f))
		b.cells = b.cells.map(func(c: Array) -> Rect2: return Rect2(c[0], c[1], c[2], c[3]))
		_next = b

	func _drop() -> void:
		for p in _parts: p.queue_free()
		for q in _side.values(): q.part.queue_free()
		_parts.clear()
		_side.clear()
		if _tie: _tie.queue_free()
		_tie = null
		book = {}
		tex = null
		_asked = false
		if state != "open": state = "shut"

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

	# 收着的梯子（短井下半截、镇口绳梯）：放完了、或者读档时早就通了，归 hang.gd 画，踩上去会晃。堵着的时候它自己不画
	func _give(opened: bool) -> void:
		if _given or not spec.has("unlock") or not (opened or state == "open") or host.area.hangs.is_empty(): return
		_given = true
		for h in host.area.hangs: h.unlock(str(spec["unlock"]))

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

## 一头绕在滑轮上、一头拴在绳梯脚边的那根绳。梯子归 hang.gd 晃，它一行行跟着偏：滑轮那头不动，拴着的那头和梯子偏得一样多
class Tie extends Part:
	var hang: Node2D
	var q := {}                          # {thing 拴在哪一件上, cell, at, top 滑轮多高（镇坐标）, hook 拴在多高（那一件自己的坐标）}
	var _on := false
	var _dx := PackedInt32Array()

	func follow(on: bool) -> void:
		var to := PackedInt32Array()
		if on:
			var c: Rect2 = cells[int(q.cell)]
			var pull := 0.0
			for t in hang.things: if str(t.d.name) == str(q.thing): pull = t.off(float(q.hook))
			var low := float(q.at[1]) + c.size.y - 2.0
			for i in int(c.size.y): to.append(roundi(pull * clampf((float(q.at[1]) + i - float(q.top)) / (low - float(q.top)), 0.0, 1.0)))
		if on == _on and to == _dx: return
		_on = on
		_dx = to
		queue_redraw()

	func _draw() -> void:
		if tex == null or not _on: return
		var c: Rect2 = cells[int(q.cell)]
		var i := 0
		while i < _dx.size():                # 挨着的几行偏得一样就一块画
			var j := i + 1
			while j < _dx.size() and _dx[j] == _dx[i]: j += 1
			draw_texture_rect_region(tex, Rect2(float(q.at[0]) + _dx[i], float(q.at[1]) + i, c.size.x, j - i), Rect2(c.position + Vector2(0, i), Vector2(c.size.x, j - i)))
			i = j

## 桩上那截绳：甩上去、搭过粗绳、拽紧两下。打好以后一直从桩上拴到疙瘩
class Toss extends Node2D:
	const FLY := [0.42, 0.7]             # 第几秒甩出去、第几秒搭上，和 look_hero.gd 的 WHIP 一套
	const DARK := Color8(43, 27, 17)
	const PALE := Color8(142, 100, 60)      # 再亮，在浅色的天上就看不见，绳子像虚线
	var post := Vector2.ZERO
	var knot := Vector2.ZERO
	var hand := Vector2.ZERO
	var t := -1.0                        # 按住了几秒，-1 = 没在打
	var drawn := -1.0                    # 画着的是第几秒的样子
	var done := false

	func _draw() -> void:
		drawn = t
		if done: return _rope(post, knot, 3.0)
		if t < 0.0: return
		if hand == Vector2.INF:              # 触手还没伸出来。松了手、绳子还搭着：从桩到疙瘩，绳头垂着
			if t < FLY[1]: return
			_rope(post, knot, 9.0)
			return _rope(knot + Vector2(2, 0), knot + Vector2(3.0, maxf(24.0 - (t - FLY[1]) * 16.0, 8.0)), 0.0)
		_rope(post, hand, 9.0)
		if t < FLY[0]: return _rope(hand, hand + Vector2(3, 15), 0.0)      # 还攥着，绳头垂着
		var k := clampf((t - FLY[0]) / (FLY[1] - FLY[0]), 0.0, 1.0)
		if k < 1.0:
			var tip := hand.lerp(knot + Vector2(5, 0), k) - Vector2(0, 52.0 * k * (1.0 - k))
			return _rope(hand, tip, -10.0 * sin(PI * k))
		var u := t - FLY[1]
		_rope(hand, knot, 4.0 * absf(cos(u * 7.0)))
		var tail := maxf(24.0 - u * 16.0, 8.0)                             # 越拽越短
		_rope(knot + Vector2(2, 0), knot + Vector2(3.0 + 2.0 * sin(u * 9.0), tail), 0.0)

	## 两像素粗、一截深一截浅的绳子，往下坠 sag
	func _rope(a: Vector2, b: Vector2, sag: float) -> void:
		var n := maxi(int(maxf(absf(b.x - a.x), absf(b.y - a.y))), 1)
		var flat := absf(b.x - a.x) > absf(b.y - a.y)
		var last := a.round()
		for i in n + 1:
			var u := float(i) / n
			var q := (a.lerp(b, u) + Vector2(0, 4.0 * sag * u * (1.0 - u))).round()
			if flat and absf(q.y - last.y) > 2.0: draw_rect(Rect2(q.x, minf(q.y, last.y), 1, absf(q.y - last.y)), DARK)      # 坠得陡，一列落好几格：接住
			last = q
			draw_rect(Rect2(q, Vector2(1, 2) if flat else Vector2(2, 1)), DARK)
			if i % 4 < 2: draw_rect(Rect2(q, Vector2.ONE), PALE)

## 井口旧布条。跟着大喝水的同一口气，提前扳梯子只会震响铜铃。
class WellVane extends Node2D:
	var beat := -1
	var wind := 0.0
	var shake := false

	func air(clock: float, loud: bool, rattling: bool) -> void:
		var step := floori(clock * 12.0)
		if step == beat and loud == (wind > 0.0) and rattling == shake: return
		beat = step
		shake = rattling
		wind = 0.0
		if loud:
			var b: Dictionary = EARS.book().breath
			var left := EARS.beat(b) - EARS.breath(b, clock)
			wind = 0.65 + 0.35 * smoothstep(0.0, 0.55, left)
		queue_redraw()

	func _draw() -> void:
		var t := beat / 12.0
		var ink := Color("38191a")
		var brass := Color("efac58")
		for i in (21 if wind > 0.0 else 0):
			var u := fposmod(t * (0.9 + i % 4 * 0.14) + i * 0.38, 1.0)
			var pt := Vector2(-i * 2 + sin(i + 10 * u) * 4, 44 - u * 91).round()
			draw_rect(Rect2(pt, Vector2(1 + i % 2, 1 + i % 3)), Color(1, 0.84, 0.58, sin(PI * u) * wind))
		draw_rect(Rect2(-8,-3,13,5), ink)
		draw_rect(Rect2(-7,-2,11,2), Color("925339"))
		draw_rect(Rect2(-7,-3,9,1), Color("dc9960"))
		var at := Vector2(-6, 0)
		var pts: Array[Vector2] = [at]                      # 一节接一节，下一节从上一节的末端起
		for i in 12:
			var tilt := 0.12 + wind * 2.15 + (0.14 + wind * 0.34) * sin(t * (3 + wind * 12) - i * 0.65)
			at += Vector2(-sin(tilt), cos(tilt)) * 2.6
			pts.append(at)
		for i in 12: PIXEL_TURN.bar(self, pts[i], pts[i + 1], 6, ink)
		for i in 12: PIXEL_TURN.bar(self, pts[i], pts[i + 1], 4, Color("c34224") if i < 7 or i > 8 else Color("ffe6a0"))
		for i in 12: PIXEL_TURN.bar(self, pts[i] - Vector2.RIGHT, pts[i + 1] - Vector2.RIGHT, 1, Color("ff9951"))
		draw_rect(Rect2(-7,-4,3,6), brass)
		var swing := roundf(sin(t * 18.0) * (3 if shake else wind * 2))
		var bell := Vector2(swing, 9)
		PIXEL_TURN.bar(self, Vector2.ZERO, bell, 2, ink)
		draw_rect(Rect2(bell - Vector2(3,3), Vector2(6,6)), ink)
		draw_rect(Rect2(bell - Vector2(2,2), Vector2(4,4)), Color("ae642c"))
		draw_rect(Rect2(bell - Vector2(2,2), Vector2(2,3)), brass)
		draw_rect(Rect2(bell + Vector2(-4,2), Vector2(8,1)), brass)
		draw_rect(Rect2(bell + Vector2(-1,3), Vector2(2,2)), ink)
