extends Node2D
## 水铺门口排队的罐子。设计 → ../云/docs/砂岩星球/玩法_加厚五件.md 第一件；数 → data/jar_line.json；罐子的图 tools/jar_line_make.py 出。main.gd 的 load_area() 里建，没有这块的地图自己走掉。
##
## 一排罐子立在一条草席上。阿瓢蹲在席子后头，从来不看是谁的：舀两瓢 → 抓着席子一下一下往跟前拽，满的从他身后滑过去，后头的全跟着往前挪一格。
## 她在席子的空格上变成罐子，就排进去了。轮到她，他觉得不大对，弯下来往罐口里瞧一眼，腰上的包口就在她眼前：按住 E 拽把手。瞧完照样舀，水真灌进来，罐子一沉一沉；舀到一半再瞧一眼，第二次机会。
## 会错的几样，都不出字：
##   站在席子外头变 → 席子往前走，把她撂在原地。变在席子上、可是跟别的罐子叠着 → 挨到跟前，他一把推出去，骨碌滚到队尾外头，自己挪回来。
##   没弯腰就伸手 → 够不着，缩回来，罐子晃一下，他抬头看看又低下去。看见 strikes 回，轮到她就推出去。
## 拿到以后（存档 robbed_water_seller）一肚子水，出来走一路滴一路，半分钟滴干。包里有什么看 economy.json 里他还有什么：把手，没有把手就是陶片，陶片也没了包就是空的。
## 下一回他先敲两下竖着耳朵听：响的是空的，才舀；闷的是满的，瞧一眼就放过去。她敲起来是软的，不对，推出去。要挨在那只满的前头，他敲她，满的跟着闷响，他就弯腰来瞧。
## 剩下 keep 只他就歇着，等她排进来：不会等她走到跟前队伍已经没了。前头只留一只：看他舀完一只，下一只就是她。罐子只在看不见的时候重新摆。

const DATA := "res://data/jar_line.json"
const FLAG := "robbed_water_seller"
const KIT := "res://art/newlook/jar_line/"
const HANDLE := "res://art/patrol/sand_apiao/把手.png"
const FONT := preload("res://fonts/PixelFont_ui.ttf")
const POTS := 5
const NEAR := 56.0                       # 离哪只罐子这么近，变出来就是罐子（和 town.gd 的 REACH 一样）
const LOW := 2.0                         # 席子在他前头，低两像素
const MAT := 2.0                         # 席子多厚
const STRAW: Array[Color] = [Color8(232, 196, 138), Color8(196, 148, 96), Color8(140, 92, 54), Color8(86, 43, 30)]
const WATER := Color8(236, 214, 172)
const HAT := "res://art/newlook/next_day/破草帽.png"      # 她混进来偷过以后，隔一天：排头后面有一只罐子也扣着帽子。tools/next_day_bits.py
const HAT_DAY := "jar_day"               # day.json 的「隔天」
const SKIN: Array[Color] = [Color8(118, 53, 58), Color8(145, 72, 62), Color8(172, 94, 71), Color8(199, 118, 86)]

var area: Node2D
var main: Node
var law: Node
var q: Dictionary
var man: Node2D                          # 阿瓢，下场再上来是新的一个
var jars: Array[Dictionary] = []         # {slot 席子上第几格, x, pot 哪一只, water 0～1, sink 往下沉几像素, sv, wob 晃了几秒}
var her: Dictionary = {}                 # 她变成罐子的时候也是一只，写法一样，多 place：line 排着 / over 叠在别的罐子上 / done 已经过去了 / off 不在席子上；took、sus
var pulled: float = 0.0                  # 席子拽过来几格
var front: int = 0                       # 他跟前是第几格

var _st: String = "rest"
var _t: float = 0.0
var _round: int = 0                      # 这一只舀了几瓢
var _plan: Array[String] = []            # 这一只还要做什么：knock look scoop
var _wise: bool = false                  # 这一排是偷过以后摆的
var _row: String = ""
var _pics: Dictionary = {}               # "0" "0_满" "0_眼" → 图
var _images: Dictionary = {}
var _handle: Texture2D
var _cell: int = 0                       # 他在图里第几格
var _asked: float = 9.0                  # 她上回照着罐子变是几秒前
var _asked_pot: int = 0
var _arm: float = 0.0                    # 触手伸出几成
var _reaching: bool = false
var _peek: float = 0.0                   # 他弯下来，触手尖自己探出罐口几成。看见手想伸，就知道该按了
var _early: bool = false
var _tug: float = 0.0
var _stare: float = 0.0                  # 抬头看着呢，还剩几秒
var _roll: Dictionary = {}               # 她被推出去正在滚：{t, a, b, turns}
var _fly: Dictionary = {}
var _full: float = 0.0
var _wet: float = 0.0                    # 还要滴几秒
var _next_drop: float = 0.0
var _hush: float = 0.0                   # 滴水声隔一会儿才响一回
var _drops: Array[Dictionary] = []
var _spots: Array[Dictionary] = []
var _was_air: bool = false
var _knocked: float = 9.0               # 走过去碰着罐子，上一声响过去几秒
var _line: Dictionary = {}                # 他嘟囔着的：{s, t}
var _since: float = 99.0                 # 上一句过去几秒
var _told: Dictionary = {}               # 哪一句 → 过去几秒了
var _bubble: Node2D
var _rug: Node2D                         # 席子和等着的罐子，挂在他身上，画在他前头、她后头
var _back: Node2D                        # 舀好的几只，从他身后过去，不挡他的腰包
var _top: Node2D                         # 她前头的：触手、水点、飞进来的把手

var _hat: Texture2D
var _hat_on: Dictionary = {}             # 戴帽子的那只，空的 = 今天没有
var _hat_at: Vector2 = Vector2.ZERO      # 帽檐底下正中
var _hat_v: Vector2 = Vector2.ZERO
var _hat_today: bool = false
var _hat_off: bool = false               # 轮到它舀水，帽子掉在旁边了

func _ready() -> void:
	area = get_parent() as Node2D
	main = area.main
	law = main.people.law
	q = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	var at: Vector2 = Vector2.INF if area.stream == null or area.town == null else main.people.corner(str(q.block))
	if at == Vector2.INF or not ResourceLoader.exists(KIT + "罐_0.png"):
		queue_free()
		return
	name = "排队的罐子"
	position = at
	for i in POTS:
		for tail: String in ["", "_满", "_眼"]:
			var tex: Texture2D = load(KIT + "罐_%d%s.png" % [i, tail])
			var im: Image = tex.get_image()
			if im.is_compressed(): im.decompress()
			im.convert(Image.FORMAT_RGBA8)
			_pics[str(i) + tail] = tex
			_images[str(i) + tail] = im
	if ResourceLoader.exists(HANDLE): _handle = load(HANDLE)
	z_index = int(area.chen_z) - int(area.town.Z.player) + int(area.town.Z.out_prop)
	_top = Node2D.new()
	_top.z_index = int(area.town.Z.player) - int(area.town.Z.out_prop) + 1
	_top.draw.connect(_draw_top)
	add_child(_top)
	_bubble = Node2D.new()
	_bubble.draw.connect(_draw_line)
	main.ui.add_child(_bubble)
	process_physics_priority = 12          # 等她和他都走完这一帧
	_set_out()

func _exit_tree() -> void:
	if is_instance_valid(_bubble): _bubble.queue_free()
	if is_instance_valid(main) and is_instance_valid(main.player): _stop_roll()

# ================================================================ 在哪
func slot_x(i: float) -> float:
	return float(q.stand) - float(q.arm) - float(q.pitch) * (i - pulled)

## 舀好的往东拽，拽到头就一只挨一只挤着
func _spot(i: int) -> float:
	return minf(slot_x(i), _heap(i))

func _heap(i: int) -> float:
	return float(q.heap) - float(q.close) * maxi(i, 0)

func _ground(x: float) -> float:
	return area.floor_y(position.x + x, position.y + float(q.y), 40.0) - position.y

func _me() -> Vector2:
	return main.player.feet() - position

func _west() -> float:
	return slot_x(_row.length() - 1) - 12.0

func _east() -> float:
	return minf(slot_x(0), float(q.heap)) + 12.0

func _on_mat(x: float) -> bool:
	return x > _west() and x < _east()

func _set_out() -> void:
	_wise = main.flag(FLAG)
	_row = str(q["again" if _wise else "first"].row)
	var pots: String = str(q["again" if _wise else "first"].pots)
	jars.clear()
	front = _start()
	pulled = float(front)
	for i in _row.length():
		if _row[i] == "_": continue
		jars.append({"slot": i, "x": slot_x(i), "pot": int(pots[i]), "water": 1.0 if _row[i] == "F" else 0.5 if _row[i] == "H" else 0.0, "sink": 0.0, "sv": 0.0, "wob": 9.0})
	_hat_on = {}
	_hat_off = false
	_hat_today = main.flag(HAT_DAY)
	if not _hat_today or not ResourceLoader.exists(HAT): return
	if _hat == null: _hat = load(HAT)
	for j: Dictionary in jars: if int(j.slot) > front and str(j.pot) == "4": _hat_on = j
	_hat_at = Vector2.INF

func _hat_home() -> Vector2:
	return _mouth(_hat_on) + Vector2(_wobble(_hat_on), 4.0)

## 帽子慢半拍跟着罐子；席子一拽，轮到它了，帽子滑下来搁在席子上
func _hats(dt: float) -> void:
	if _hat_on.is_empty(): return
	if _hat_at == Vector2.INF: _hat_at = _hat_home()
	if not _hat_off:
		_hat_v += ((_hat_home() - _hat_at) * 420.0 - _hat_v * 26.0) * dt
		_hat_at += _hat_v * dt
		if int(_hat_on.slot) <= front:
			_hat_off = true
			_hat_v = Vector2(-26.0, -70.0)
		return
	var low: float = _ground(_hat_at.x) + LOW
	if _hat_at.y >= low and _hat_v.y >= 0.0:
		_hat_at.y = low
		_hat_v = Vector2.ZERO
		return
	_hat_v.y += 620.0 * dt
	_hat_at += _hat_v * dt

## 摆出来的时候已经舀好几只了
func _start() -> int:
	return int(q["again" if _wise else "first"].get("start", 0))

func _mine() -> bool:
	return not her.is_empty() and her.place in ["line", "over"]

func _at_slot(i: int) -> Dictionary:
	if not her.is_empty() and her.place == "line" and int(her.slot) == i: return her
	for j: Dictionary in jars: if int(j.slot) == i: return j
	return {}

func _waiting() -> int:
	return jars.filter(func(j: Dictionary) -> bool: return int(j.slot) >= front).size()

# ================================================================ 她照着哪只变（area.gd 的 mimic_source 先来问这里）
func mimic_here(feet: Vector2) -> Dictionary:
	_asked = 9.0
	var at: Vector2 = feet - position
	if absf(at.y - _ground(at.x)) > 14.0: return {}
	var best: Dictionary = {}
	for j: Dictionary in jars:
		if absf(float(j.x) - at.x) < NEAR and (best.is_empty() or absf(float(j.x) - at.x) < absf(float(best.x) - at.x)): best = j
	if best.is_empty(): return {}
	_asked = 0.0
	_asked_pot = int(best.pot)
	var im: Image = _images[str(_asked_pot)]
	return {"prop": im, "own": [im, _images["%d_眼" % _asked_pot], im], "prop_id": "排队的罐子", "prop_x": position.x + float(best.x)}      # 和旁边的一样大；隔几秒口里露一下眼睛

func _hidden() -> bool:
	var l: Node2D = main.player.look
	return l.can_hide() and l.hide_state() == l.HIDDEN

## 变好了：看她站在席子哪儿
func _join() -> void:
	var x: float = _me().x
	her = {"slot": -1, "place": "off", "x": x, "pot": _asked_pot, "water": 0.0, "sink": 0.0, "sv": 0.0, "wob": 9.0, "took": false, "sus": 0}
	_tug = 0.0
	if x > slot_x(front) + float(q.pitch) * 0.5:                  # 混在舀好的那几只里：他当是舀过了的
		her.place = "done"
		return
	var best: int = -1
	for i in range(front, _row.length()):                         # 最近的那个空格，差一点她自己挪正；队尾外头半步也算
		if not _at_slot(i).is_empty(): continue
		var reach: float = 26.0 if i == _row.length() - 1 and x < slot_x(i) else 13.0
		if absf(slot_x(i) - x) < reach and (best < 0 or absf(slot_x(i) - x) < absf(slot_x(best) - x)): best = i
	if best >= 0:
		her.slot = best
		her.place = "line"
	elif _on_mat(x):
		her.slot = clampi(roundi((slot_x(0) - x) / float(q.pitch)), front, _row.length() - 1)
		her.place = "over"

func _gone() -> void:
	her = {}
	_peek = 0.0
	_reaching = false
	main.player.look.position.x = 0.0

# ================================================================ 他
func _find() -> void:
	if is_instance_valid(man) and not man.is_queued_for_deletion(): return
	if man != null:                                             # 走远了，人下场了
		man = null
		# 人已排队卸载，子节点要到帧末才释放。这一帧也不能再追着他摆席子。
		_rug = null
		_back = null
		_step_to("rest")
		_stare = 0.0
	for n in main.residents:                                    # 不写类型：里头可能有刚收走的
		if not is_instance_valid(n) or n.is_queued_for_deletion() or str(n.spec.get("name", "")) != str(q.name) or not n.look.book.anims.has("scoop"): continue
		man = n
		man.lead("idle", -1)
		_rug = Node2D.new()
		_rug.draw.connect(_draw_rug)
		man.add_child(_rug)
		_back = Node2D.new()
		_back.show_behind_parent = true
		_back.draw.connect(_draw_back)
		man.add_child(_back)

func _sec(anim: String) -> float:
	return man.look.length(anim)

## 放动作的第几秒那一格。back = 倒着放
func _pose(anim: String, t: float, back: bool = false) -> void:
	var a: Dictionary = man.look.book.anims[anim]
	var frames: Array = a.frames
	var i: int = int(t / float(man.look._beat(anim)) + 0.001)
	i = i % frames.size() if bool(a.get("loop", true)) else mini(i, frames.size() - 1)
	_cell = int(frames[frames.size() - 1 - i if back else i])
	man.look.pose(_cell, man.facing)

func _step_to(st: String) -> void:
	_st = st
	_t = 0.0

func _say(n: String) -> void:
	var at: Vector2 = _me()
	if absf(at.x - float(q.stand)) < 300.0 and absf(at.y - float(q.y)) < 120.0: law.sfx(n)

## 自言自语，一次一句。隔 mutter_gap 秒才说下一句，同一句隔 mutter_again 秒才再说；伸早了那句「谁？」不用等
func _mutter(k: String) -> void:
	var at: Vector2 = _me()
	if not is_instance_valid(man) or absf(at.x - float(q.stand)) > 300.0 or absf(at.y - float(q.y)) > 120.0 or area.town.indoors(main.player.feet()): return
	if k != "who" and (_since < float(q.mutter_gap) or float(_told.get(k, 999.0)) < float(q.mutter_again)): return
	_line = {"s": str(q.mutter[k][main.lang]), "t": 0.0}
	_since = 0.0
	_told[k] = 0.0

func _muttering(dt: float) -> void:
	_since += dt
	for k: String in _told: _told[k] += dt
	if not _line.is_empty():
		_line.t += dt
		if float(_line.t) >= 2.8 or not is_instance_valid(man): _line = {}
	if _wet > float(q.wet) * 0.4 and her.is_empty() and main.player.state == "ground" and absf(main.player.velocity.x) < 8.0 and absf(_me().x - float(q.stand)) < 80.0: _mutter("drip")
	_bubble.queue_redraw()

func _run(dt: float) -> void:
	if _stare > 0.0 and _st in ["rest", "knock", "look", "scoop"]:      # 听见动静了：手里停住，抬头看看，又低下去
		_pose("look", _sec("look") - _stare)
		_stare -= dt
		return
	var was: float = _t
	_t += dt
	var f: Dictionary = _at_slot(front)
	if _st in ["knock", "look", "scoop"] and f.is_empty():               # 舀到一半，罐子没了
		_plan.clear()
		_stare = _sec("look")
		return _step_to("rest")
	match _st:
		"rest":
			_pose("idle", _t)
			if _t >= float(q.rest): _decide(f)
		"knock":
			_pose("knock", _t)
			for h: float in q.knock: if was < h and _t >= h: _knock(f)
			if _t >= _sec("knock"):
				match _sounds(f):
					"full": _plan.assign(["look"])
					"odd": return _step_to("push")
				_next()
		"look":
			_pose("bend", _t)
			if was < 0.3 and _t >= 0.3:
				_say("ear_sniff")
				if f == her and not her.get("asked", false):
					her.asked = true
					_mutter("look")
			if _t >= _sec("bend"): _next()
		"scoop":
			_pose("scoop", _t)
			if was <= 0.0:
				_round += 1
				var leaks: bool = int(f.pot) == int(q.leaky)
				if f != her and leaks and _round > int(q.scoops): _mutter("leaky")
				elif f != her and not leaks and _round == 1: _mutter("scoop")
			_pour(f, was, dt)
			if _t >= _sec("scoop"): _next()
		"push":
			_pose("push", _t)
			if was < 0.3 and _t >= 0.3: _shove()
			if _t >= _sec("push") + 0.5: _step_to("rest")
		"pull": _pull(was)

func _decide(f: Dictionary) -> void:
	var mine: bool = _mine()
	if mine and int(her.slot) == front and (her.place == "over" or int(her.sus) >= int(q.strikes)): return _step_to("push")
	if mine and her.get("served", false): return
	if not mine and _waiting() <= _keep(): return _mutter("idle")
	if f.is_empty():
		if mine or _waiting() > 0: _step_to("pull")
		return
	_round = 0
	_plan.assign(["knock"] if _wise else [])
	if f == her:                                                # 这只不大对：先瞧一眼，中间再瞧一眼
		_plan.append("look")
		for n: float in q.her:
			for i in int(n): _plan.append("scoop")
			_plan.append("look")
		_plan.pop_back()
	else: for i in 1 if float(f.water) >= 0.4 and int(f.pot) != int(q.leaky) else int(q.scoops) + int(int(f.pot) == int(q.leaky)): _plan.append("scoop")      # 半满的一瓢就够；漏的那只他多舀一瓢，还是不满
	_next()

func _next() -> void:
	if _plan.is_empty():
		if _my_turn():
			her.served = true
			if int(her.slot) == _row.length() - 1 and not her.took: return _step_to("rest")      # 席子到头了还没拿到：留在跟前，变回来再变一次接着试
		return _step_to("pull")
	_step_to(str(_plan.pop_front()))

func _keep() -> int:
	return int(q["again" if _wise else "first"].keep)

## 敲起来是什么声：empty 响，full 闷，odd 软的
func _sounds(j: Dictionary) -> String:
	if j != her: return "full" if float(j.water) >= 1.0 else "empty"
	return "odd" if _hummer().is_empty() else "full"

## 紧挨在她后头的那只满的
func _hummer() -> Dictionary:
	var j: Dictionary = {} if her.is_empty() else _at_slot(int(her.slot) + 1)
	return j if not j.is_empty() and float(j.water) >= 1.0 else {}

func _knock(j: Dictionary) -> void:
	j.wob = 0.1
	match _sounds(j):
		"empty": _say("clay_bell")
		"full":
			_say("jar_thump")
			if j == her:                                           # 是后头那只在响：它跟着抖，水溅出来
				_hummer().wob = 0.0
				_splash(_mouth(_hummer()), 3)
		_: _say("pat")

## 倒进去一瓢：罐子一沉
func _pour(f: Dictionary, was: float, dt: float) -> void:
	var a: float = float(q.pour[0])
	var b: float = float(q.pour[1])
	if was < a and _t >= a:
		_say("lift_pour")
		f.sv = 60.0
		f.wob = 0.0
	if _t < a or was >= b: return
	var all: float = float(q.scoops)
	if f == her: all = q.her.reduce(func(s: float, n: float) -> float: return s + n, 0.0)
	f.water = minf(float(f.water) + dt / (b - a) / all, 1.0)
	if fmod(_t, 0.1) < dt: _splash(_mouth(f), 1)
	if _t >= b and float(f.water) > 0.93: f.water = 1.0

## 抓着席子往跟前拽，一格分几下，一下一顿。手在图里是推：倒着放
func _pull(was: float) -> void:
	var one: float = float(q.tug)
	var n: int = int(q.tugs)
	var k: int = mini(int(_t / one), n - 1)
	var u: float = _t - k * one
	_pose("push", clampf(u * _sec("push") / one, 0.0, _sec("push") - 0.01), true)
	if int(was / one) != k or was <= 0.0: _say("chair_drag")
	_shift(front + (k + smoothstep(0.35, 0.85, u / one)) / n)
	if _t < one * n: return
	front += 1
	_shift(float(front))
	for j: Dictionary in jars: j.wob = 0.0
	if not her.is_empty() and _on_mat(float(her.x)): her.wob = 0.0
	if _mine() and int(her.slot) < front: her.place = "done"
	_say("lid_clink")
	_step_to("rest")

## 席子上的全跟着走
func _shift(to: float) -> void:
	var dx: float = (to - pulled) * float(q.pitch)
	if not her.is_empty() and _roll.is_empty() and her.place != "off" and (_mine() or _on_mat(float(her.x))): _slide(minf(dx, maxf(_heap(int(her.slot)) - float(her.x), 0.0)))
	pulled = to
	for j: Dictionary in jars: j.x = _spot(int(j.slot))

func _slide(dx: float) -> void:
	var x: float = _me().x
	main.player.position += Vector2(dx, _ground(x + dx) - _ground(x))

# ---------------------------------------------------------------- 推出去，骨碌滚到队尾外头
func _shove() -> void:
	if not _mine(): return
	var p: CharacterBody2D = main.player
	var a: float = _me().x
	var turns: int = maxi(ceili((a - (_west() - 14.0)) / float(q.turn)), 1)
	_roll = {"t": 0.0, "a": a, "turns": turns, "b": a - turns * float(q.turn)}
	_reaching = false
	her.place = "off"
	her.sus = 0
	p.velocity = Vector2.ZERO
	p.sink = 0.0
	p.carried = true
	p.carry_fn = Callable()
	_say("jar_thump")

func _rolling(dt: float) -> void:
	_roll.t += dt
	var sec: float = float(q.roll) * sqrt(float(_roll.turns)) + 0.35
	var u: float = clampf(float(_roll.t) / sec, 0.0, 1.0)
	var k: float = 1.0 - pow(1.0 - u, 2.2)                        # 推出去快，越滚越慢，正好立住
	var x: float = lerpf(float(_roll.a), float(_roll.b), k)
	var was: float = float(_roll.get("k", 0.0))
	_roll.k = k
	if floorf(was * float(_roll.turns) * 2.0) != floorf(k * float(_roll.turns) * 2.0): _say("jar_thump")
	main.player.position = position + Vector2(x, _ground(x) - 0.5)
	if u >= 1.0:
		_stop_roll()
		if not her.is_empty(): her.wob = 0.0

## 滚着的时候罐子转几度。一格十五度，图不糊
func _lean() -> float:
	return -snappedf(float(_roll.get("k", 0.0)) * float(_roll.turns) * TAU, TAU / 24.0)

func _stop_roll() -> void:
	if _roll.is_empty(): return
	_roll = {}
	var p: CharacterBody2D = main.player
	p.carried = false
	p.velocity = Vector2.ZERO
	p.state = "air"                                             # 离地半格，下一帧自己踩实
	p.look.rotation = 0.0
	p.look.position.x = 0.0

# ================================================================ 她伸手
func _loot() -> Array:
	if not her.is_empty() and her.took: return []
	var box: Dictionary = law.eco.has(str(q.owner))
	if int(box.stock.get("tap_handle", 0)) > 0: return ["tap_handle", 1]
	var n: int = mini(int(box.purse.get("shard", 0)), 2)
	return ["shard", n] if n > 0 else []

func _my_turn() -> bool:
	return not her.is_empty() and her.place == "line" and int(her.slot) == front

## 他弯着腰，包口在她眼前
func open_now() -> bool:
	return is_instance_valid(man) and _st == "look" and _stare <= 0.0 and _t >= float(q.open[0]) and _t < float(q.open[1])

func _reach(dt: float) -> void:
	var can: bool = not her.is_empty() and her.place == "line" and not her.took and not main.busy
	var ok: bool = can and _my_turn() and open_now()
	_peek = move_toward(_peek, 1.0 if ok and not _loot().is_empty() else 0.0, dt / 0.18)
	if not can: _reaching = false
	elif not _reaching and _arm <= 0.0 and main.player._tapped("interact"):
		_reaching = true
		_early = not ok
	if not _reaching:
		_arm = move_toward(_arm, 0.0, dt / 0.2)
		return
	if ok: _early = false
	_arm = minf(_arm + dt / float(q.arm_sec), 1.0)
	if _arm < 1.0: return
	if _early:                                                  # 够不着
		_reaching = false
		her.wob = 0.0
		_say("lid_clink")
		if _st in ["rest", "knock", "look", "scoop"]:              # 正拽着席子哗啦哗啦的，他听不见
			her.sus = int(her.sus) + 1
			_stare = _sec("look")
			_mutter("who")
		return
	if not ok or not main.player._held("interact"):
		_reaching = false                                         # 他直起来了，松手。拽开的那点还算
		return
	if _loot().is_empty(): return
	_tug += dt
	if _tug >= float(q.pull): _take()

func _take() -> void:
	var loot: Array = _loot()
	var from: Vector2 = _bag()
	_reaching = false
	_tug = 0.0
	if not law.eco.steal(str(q.owner), str(loot[0]), int(loot[1])).ok:
		_full = 2.0
		return
	her.took = true
	_fly = {"id": str(loot[0]), "t": 0.0, "from": from}
	_say("pickup")
	main.open_up(FLAG)

func hints() -> PackedStringArray:
	if _full > 0.0: return PackedStringArray([main.word("bag_full")])
	if main.flag(FLAG) or not _my_turn() or her.took or _st != "look": return PackedStringArray()
	return PackedStringArray([main.word("hint_pouch")])

# ================================================================ 每帧
func _physics_process(dt: float) -> void:
	_asked += dt
	_full = maxf(_full - dt, 0.0)
	_find()
	var hid: bool = _hidden()
	if her.is_empty() and hid and _asked < 2.0 and _st != "pull":      # 席子正在走，等它停
		_join()
		_asked = 9.0
	elif not her.is_empty() and not hid and _roll.is_empty():
		_wet = maxf(_wet, float(q.wet) * float(her.water))
		_gone()
	var home: Vector2 = position + Vector2(float(q.stand), float(q.y))
	var close: bool = absf(main.cam_pos.x + main.VIEW.x / 2.0 - home.x) < 480.0 and absf(main.cam_pos.y + main.VIEW.y / 2.0 - home.y) < 300.0
	if not close and her.is_empty() and law.unseen(home) and law.unseen(home + Vector2(-150, 0)) and law.unseen(home + Vector2(100, 0)) and (front > _start() or _wise != main.flag(FLAG) or _hat_today != main.flag(HAT_DAY)):
		_set_out()
		_step_to("rest")
	var still: bool = main.air != null and float(main.air.hush) >= 0.6      # 飞碟在头顶：谁都不动
	if is_instance_valid(man):
		if close and not still: _run(dt)
		_reach(dt)
	if not _roll.is_empty(): _rolling(dt)
	_brush(dt)
	for j: Dictionary in jars:
		_spring(j, dt)
		_leak(j, dt)
	_hats(dt)
	if not her.is_empty():
		_spring(her, dt)
		_leak(her, dt)
		_feel()
	if not _fly.is_empty():
		_fly.t += dt
		if float(_fly.t) >= 0.35:
			_fly = {}
			_say("drop_in")
	_drip(dt)
	_muttering(dt)
	if close or not _drops.is_empty() or not _spots.is_empty():
		queue_redraw()
		_top.queue_redraw()
	if is_instance_valid(_rug):
		_rug.position = position - man.position
		_rug.queue_redraw()
		_back.position = _rug.position
		_back.queue_redraw()

## 她那只：跟着席子高低，浇一下沉一下，碰一下晃一下。player 每帧把 look 的 y 摆回原位，这里在它后头加
func _feel() -> void:
	var l: Node2D = main.player.look
	her.x = _me().x
	if not _roll.is_empty():                                    # 绕着罐子正中转，躺倒的时候矮一点
		var a: float = _lean()
		var tall: float = _images[str(her.pot)].get_height() / 2.0
		var half: float = _images[str(her.pot)].get_width() / 2.0
		var up: Vector2 = Vector2(0, -tall)
		l.rotation = a
		l.position = Vector2(0, -(absf(cos(a)) * tall + absf(sin(a)) * half)) - up.rotated(a)
		return
	if her.place == "line" and _st != "pull":                    # 站偏了几像素，自己挪正
		var off: float = slot_x(int(her.slot)) - float(her.x)
		if absf(off) > 0.5: _slide(clampf(off, -0.5, 0.5))
	l.position.y += roundf(float(her.sink)) + (LOW - MAT + 1.0 if _on_mat(float(her.x)) else 0.0)
	l.position.x = _wobble(her)

func _spring(j: Dictionary, dt: float) -> void:
	j.sv += (-130.0 * float(j.sink) - 10.0 * float(j.sv)) * dt
	j.sink += float(j.sv) * dt
	j.wob += dt
	if float(j.wob) > 0.6: j.erase("hard")

## 没变，只是从罐子跟前走过去：碰着哪只，哪只晃几下、陶的一声；满的泼出两滴
func _brush(dt: float) -> void:
	_knocked += dt
	var p: CharacterBody2D = main.player
	var at: Vector2 = _me()
	var on: bool = her.is_empty() and not p.carried and p.state == "ground" and absf(at.y - _ground(at.x)) < 14.0 and absf(p.velocity.x) > 20.0
	for j: Dictionary in jars:
		var was: float = float(j.get("by", 0.0))
		j.by = signf(at.x - float(j.x)) if on and absf(at.x - float(j.x)) < 40.0 else 0.0
		if was == 0.0 or float(j.by) == 0.0 or was == float(j.by): continue
		j.wob = 0.0
		j.hard = 2.0
		j.sv += 26.0
		if float(j.water) >= 1.0: _splash(_mouth(j), 2)
		if _knocked < 0.4: continue
		_knocked = 0.0
		_say("clay_rub")

func _wobble(j: Dictionary) -> float:
	return roundf(1.6 * float(j.get("hard", 1.0)) * sin(float(j.wob) * 34.0) * exp(-float(j.wob) * 7.0)) if float(j.wob) < 0.6 else 0.0

# ---------------------------------------------------------------- 水
func _mouth(j: Dictionary) -> Vector2:
	return Vector2(float(j.x), _ground(float(j.x)) + LOW - MAT + float(j.sink) - _images[str(j.pot)].get_height() + 1.0)

func _splash(at: Vector2, n: int) -> void:
	for i in n: _drops.append({"p": at + Vector2(randf_range(-4, 4), 0), "v": Vector2(randf_range(-26, 26), randf_range(-60, -25)), "t": 0.0})

## 有裂的那只：水从缝里往外滴，舀多少漏多少。她照着它变的，也滴，可是不会空
func _leak(j: Dictionary, dt: float) -> void:
	if int(j.pot) != int(q.leaky) or float(j.water) <= 0.0: return
	if j != her: j.water = maxf(float(j.water) - dt / float(q.leak), 0.0)
	if randf() < dt * 5.0: _drops.append({"p": Vector2(float(j.x) + float(q.crack[0]), _ground(float(j.x)) + float(q.crack[1])), "v": Vector2(randf_range(2, 9), 0), "t": 0.0})

## 一肚子水：走一路滴一路，越滴越稀。跳下来泼一小摊
func _drip(dt: float) -> void:
	_hush = maxf(_hush - dt, 0.0)
	var p: CharacterBody2D = main.player
	if _wet > 0.0 and her.is_empty():
		_wet = maxf(_wet - dt, 0.0)
		_next_drop -= dt
		var much: float = _wet / float(q.wet)
		if _next_drop <= 0.0:
			_next_drop = lerpf(0.8, 0.13, much) * randf_range(0.5, 1.6)
			_drops.append({"p": _me() + Vector2(randf_range(-7, 7), randf_range(-9, -3)), "v": Vector2(p.velocity.x * 0.25, 0.0), "t": 0.0})
			if _hush <= 0.0:
				_hush = randf_range(1.4, 2.6)
				law.sfx("lift_drip")
		if _was_air and p.state == "ground":
			for i in int(6.0 * much): _drops.append({"p": _me() + Vector2(randf_range(-5, 5), -3), "v": Vector2(randf_range(-55, 55), randf_range(-70, -30)), "t": 0.0})
		_was_air = p.state == "air"
	for d: Dictionary in _drops:
		d.t += dt
		d.v += Vector2(0, 420.0 * dt)
		d.p += d.v * dt
		var w: Vector2 = position + d.p
		var y: float = area.floor_y(w.x, w.y, 9.0)                 # 九像素以内没有地面，还是原来那个数
		if y != w.y and d.v.y > 0.0 and w.y >= y - 1.0:
			d.t = 9.0
			_spots.append({"p": Vector2(roundf(d.p.x), roundf(y - position.y)), "w": randi_range(2, 5), "t": 0.0})
	_drops = _drops.filter(func(d: Dictionary) -> bool: return float(d.t) < 1.5)
	for s: Dictionary in _spots: s.t += dt
	_spots = _spots.filter(func(s: Dictionary) -> bool: return float(s.t) < float(q.dry))
	if _spots.size() > 90: _spots = _spots.slice(-90)

# ================================================================ 画
func _draw() -> void:
	for s: Dictionary in _spots:
		var a: float = 0.42 * (1.0 - smoothstep(0.4, 1.0, float(s.t) / float(q.dry)))
		draw_rect(Rect2(s.p + Vector2(-floorf(float(s.w) / 2.0), 0), Vector2(s.w, 1)), Color(STRAW[3], a))
		if int(s.w) > 3: draw_rect(Rect2(s.p + Vector2(-1, 1), Vector2(2, 1)), Color(STRAW[3], a * 0.7))

func _draw_rug() -> void:
	if not is_instance_valid(man): return
	_draw_handle()
	_draw_mat()
	_draw_jars(_rug, false)

func _draw_back() -> void:
	if is_instance_valid(man): _draw_jars(_back, true)

## 从他拽席子那一刻起，跟前那只就算舀好的
func _draw_jars(on: Node2D, done: bool) -> void:
	var from: int = front + (1 if _st == "pull" else 0)
	for j: Dictionary in jars:
		if (int(j.slot) < from) != done: continue
		var tex: Texture2D = _pics[str(j.pot) + ("_满" if float(j.water) >= 1.0 else "")]
		var y: float = roundf(_ground(float(j.x)) + float(j.sink)) + LOW - MAT + 1.0
		on.draw_texture(tex, Vector2(roundf(float(j.x)) + _wobble(j) - floorf(tex.get_width() / 2.0), y - tex.get_height()))
	if not _hat_on.is_empty() and _hat_at != Vector2.INF and (int(_hat_on.slot) < from) == done: on.draw_texture(_hat, _hat_at.round() - Vector2(12, 11))

func _draw_mat() -> void:
	var x0: int = int(_west())
	var x1: int = int(_east())
	for x in range(x0, x1):
		var y: float = roundf(_ground(float(x))) + LOW
		var grain: int = absi(hash(floori((x - pulled * float(q.pitch)) / 3.0)) % 7)      # 草一束一束的，跟着席子走
		_rug.draw_rect(Rect2(x, y - 1, 1, 1), STRAW[0 if grain < 5 else 1])
		_rug.draw_rect(Rect2(x, y, 1, 1), STRAW[1 if grain != 3 else 2])
		_rug.draw_rect(Rect2(x, y + 1, 1, 1), Color(STRAW[3], 0.7))
	var over: float = slot_x(0) - float(q.heap)
	if over > 0.0:                                             # 多出来的席子卷成一卷，越拽越粗
		var tall: int = clampi(2 + int(over / 14.0), 2, 5)
		var foot: float = roundf(_ground(float(x1))) + LOW + 1.0
		for i in tall: _rug.draw_rect(Rect2(x1 - tall + (1 if i == 0 or i == tall - 1 else 0), foot - i, tall + 1 - (2 if i == 0 or i == tall - 1 else 0), 1), STRAW[2 if i == 0 else 0 if i == tall - 1 else 1])
	for end: Array in [[x0, -1]] if over > 0.0 else [[x0, -1], [x1 - 1, 1]]:      # 两头散开的几根草
		var x: float = float(end[0])
		var way: float = float(end[1])
		var y: float = roundf(_ground(x)) + LOW
		for r: Array in [[-1, 3, 0], [0, 4, 1]]: _rug.draw_rect(Rect2(x + 1.0 if way > 0.0 else x - float(r[1]), y + float(r[0]), float(r[1]), 1), STRAW[int(r[2])])

## 图里从脚底算的一点 → 这里的坐标（他朝西，图是翻过来的）
func _on_him(p: Vector2) -> Vector2:
	return man.position - position + Vector2(p.x * man.facing, p.y)

## 包口正中：图里每一格把手画在哪，json 里写了
func _bag() -> Vector2:
	var h: Array = man.look.book.handle[_cell]
	var foot: Array = man.look.book.anchor
	return _on_him(Vector2(float(h[0]) + 2.0 - float(foot[0]), float(h[1]) + 3.0 - float(foot[1]) - 1.0))

## 包里露着半截的东西。拽的时候一点点出来，跟着手劲抖
func _draw_handle() -> void:
	var loot: Array = _loot()
	if loot.is_empty(): return
	var out: float = clampf(_tug / float(q.pull), 0.0, 1.0)
	var at: Vector2 = _bag() + Vector2(roundf(sin(_tug * 60.0)) if _reaching and _arm >= 1.0 else 0.0, -roundf(4.0 * out))
	if str(loot[0]) == "tap_handle" and _handle != null:
		_rug.draw_set_transform((at + Vector2(0, -3)).round(), 0.0, Vector2(man.facing, 1))
		_rug.draw_texture(_handle, Vector2(-2, 0))
		_rug.draw_set_transform(Vector2.ZERO)
		return
	var tex: Texture2D = law.icon(str(loot[0]))
	if tex != null: _rug.draw_texture_rect_region(tex, Rect2((at + Vector2(-4, -3)).round(), Vector2(tex.get_width(), 4)), Rect2(0, 0, tex.get_width(), 4))

func _draw_top() -> void:
	for d: Dictionary in _drops: _top.draw_rect(Rect2(Vector2(d.p).round(), Vector2(1, 2 if d.v.y > 60.0 else 1)), WATER)
	if not is_instance_valid(man) or her.is_empty(): return
	if _my_turn() and _st == "look":                           # 他凑过来，影子盖到她身上
		var tex: Texture2D = _pics[str(her.pot)]
		var k: float = smoothstep(0.1, 0.4, _t) * (1.0 - smoothstep(1.5, 1.8, _t))
		_top.draw_texture(tex, (_mouth(her) - Vector2(floorf(tex.get_width() / 2.0), 0)).round(), Color(0.12, 0.04, 0.05, 0.34 * k))
	if _arm > 0.0 or _peek > 0.0: _draw_arm()
	if not _fly.is_empty():
		var u: float = float(_fly.t) / 0.35
		law._put_icon(_top, str(_fly.id), Vector2(_fly.from).lerp(_mouth(her) + Vector2(0, 6), u) - Vector2(0, 30.0 * u * (1.0 - u)), 1.0 - smoothstep(0.85, 1.0, u))

## 字浮在他头顶上，比腰包和罐口都高，他弯下去也不跟着落
func _draw_line() -> void:
	if _line.is_empty() or main.busy or not is_instance_valid(man): return
	var t: float = float(_line.t)
	var a: float = clampf(minf(t * 5.0, (2.8 - t) * 3.0), 0.0, 1.0)
	var s: String = str(_line.s)
	var head: Vector2 = (man.position + Vector2(0, -64) - main.cam_pos).round()
	var w: float = FONT.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x + 14.0
	var r: Rect2 = Rect2(clampf(roundf(head.x - w / 2.0), 6.0, 474.0 - w), head.y - 18.0, w, 18)
	_bubble.draw_rect(r, Color(Color8(25, 24, 40), 0.88 * a))
	_bubble.draw_rect(r.grow(-0.5), Color(Color8(246, 227, 199), 0.27 * a), false, 1.0)
	_bubble.draw_string(FONT, r.position + Vector2(7, 2 + FONT.get_ascent(12)), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Color(Color8(246, 227, 199), a))

## 从罐口探出来的一条触手：根粗尖细
func _draw_arm() -> void:
	var from: Vector2 = _mouth(her) + Vector2(2, 1)
	var goal: Vector2 = _bag() if _my_turn() and open_now() else from + Vector2(13, -3)
	var way: float = 1.0 if _bag().x > from.x else -1.0
	var hook: float = 0.5 - 0.5 * cos(_t * TAU * 1.4)              # 朝包口勾一勾
	var out: Vector2 = from + Vector2(way * (3.0 + 4.0 * hook), -9.0 + 3.0 * hook) * smoothstep(0.0, 1.0, _peek)
	var tip: Vector2 = out.lerp(goal, smoothstep(0.0, 1.0, _arm))
	var mid: Vector2 = (from + tip) / 2.0 + Vector2(-way * 2.0 * _peek * (1.0 - _arm), -6.0 * maxf(_arm, 0.5 * _peek))
	var n: int = maxi(int((tip - from).length() * 1.6), 2)
	for i in n + 1:
		var u: float = float(i) / n
		var p: Vector2 = from.lerp(mid, u).lerp(mid.lerp(tip, u), u).round()
		var w: float = 3.0 if u < 0.55 else 2.0
		_top.draw_rect(Rect2(p, Vector2(w, w)), SKIN[1])
		_top.draw_rect(Rect2(p, Vector2(w - 1.0, 1)), SKIN[3 if u > 0.3 else 2])
