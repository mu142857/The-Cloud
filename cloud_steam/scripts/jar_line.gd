extends Node2D
## 水铺门口排队的罐子。设计 → ../云/docs/砂岩星球/玩法_加厚五件.md 第一件；数 → data/jar_line.json。main.gd 的 load_area() 里建，没有这块的地图自己走掉。
##
## 一排罐子立在一条草席上，阿瓢低着头一只一只舀：凑过去看一眼罐口 → 从水袋里舀一瓢 → 弯下腰浇 → 抱到身后 → 脚一蹬，把草席往自己跟前卷一格，后头的全跟着往前挪。
## 她在席子的空格上变成罐子，就排进去了。轮到她，他每弯一次腰，腰上的包口都在她眼前，按住 E 拽把手；一回拽不完，下回接着拽。水真灌进来：罐子一沉一沉。
## 会错：站在席子外头变 → 他忙完手里这只，过来把她抱起来，放回队尾。没轮到就伸手 → 够不着，缩回来，罐子晃一下，他抬头看看又低下去；看见三回就抱回队尾。
## 拿到以后（存档 robbed_water_seller）一肚子水，出来走一路滴一路，半分钟滴干。包里有什么看 economy.json 里他还有什么：把手，没有把手就是陶片，陶片也没了包就是瘪的。
## 下一回他先敲两下：响的是空的，才舀；闷的是满的，弯腰抱走。她敲起来是软的，不对，抱回队尾。要挨在那只满的前头，他敲她，满的跟着闷响一声，他就弯腰来抱，包口又到眼前了。
## 剩下 keep 只他就歇着，等她排进来：不会等她走到跟前队伍已经没了。罐子只在看不见的时候重新摆。
##
## 阿瓢的图（peek dip pour lift carry tap）没有的时候拿现成的动作顶着，时间照数据里的秒数。json 里可以写 lip 瓢沿、pouch 包口、hold 罐子底，都从脚底算、朝右、每格一个；hits 敲上的那几格。

const DATA := "res://data/jar_line.json"
const FLAG := "robbed_water_seller"
const KIT := "res://art/newlook/areas/sand_ganji/props/"
const POTS := ["掉在路上的罐", "瓦罐堆_红"]
const SPARE := {"peek": "idle", "tap": "haggle", "dip": "haggle", "pour": "haggle", "lift": "idle", "carry": "walk"}
const NEAR := 56.0                       # 离哪只罐子这么近，变出来就是罐子（和 town.gd 的 REACH 一样）
const MAT := 3.0                         # 草席多厚
const STRAW: Array[Color] = [Color8(232, 196, 138), Color8(196, 148, 96), Color8(140, 92, 54), Color8(86, 43, 30)]
const WATER_DARK := Color8(196, 170, 132)
const WATER := Color8(236, 214, 172)
const WATER_LIT := Color8(255, 246, 214)
const SKIN: Array[Color] = [Color8(118, 53, 58), Color8(145, 72, 62), Color8(172, 94, 71), Color8(199, 118, 86)]

var area: Node2D
var main: Node
var law: Node
var q: Dictionary
var man: Node2D                          # 阿瓢，下场再上来是新的一个
var jars: Array[Dictionary] = []         # {slot 席子上第几格, place line / held / done, x, up 离地, pot 哪张图, water 0～1, sink, sv, wob}
var her: Dictionary = {}                 # 她变成罐子的时候也是一只，写法一样，多 stray（站在席子外头）、took、sus
var rolled: float = 0.0                  # 席子卷了几格
var front: int = 0                       # 他跟前是第几格

var _st: String = "rest"
var _t: float = 0.0
var _round: int = 0                      # 这一只浇到第几回
var _held: Dictionary = {}
var _go_to: Dictionary = {}              # 抱着走：{x 他站到哪, face 到了朝哪边, slot 放下以后算第几格，-1 = 身后}
var _swing: float = -1.0
var _wise: bool = false                  # 这一排是偷过以后摆的
var _row: String = ""
var _pots: Array[Texture2D] = []
var _pot_images: Array[Image] = []
var _anim: String = "idle"               # 他现在放的是哪个动作的第几格
var _cel: int = 0
var _asked: float = 9.0                  # 她上回照着罐子变是几秒前
var _asked_pot: int = 0
var _arm: float = 0.0                    # 触手伸出几成
var _reaching: bool = false
var _early: bool = false
var _tug: float = 0.0
var _stare: float = 0.0
var _fly: Dictionary = {}
var _full: float = 0.0
var _wet: float = 0.0                    # 还要滴几秒
var _next_drop: float = 0.0
var _hush: float = 0.0                   # 滴水声隔一会儿才响一回
var _drops: Array[Dictionary] = []
var _spots: Array[Dictionary] = []
var _was_air: bool = false
var _hands: Node2D                       # 他抱着的罐子，画在他身上
var _top: Node2D                         # 她前头的：触手、水、把手

func _ready() -> void:
	area = get_parent() as Node2D
	main = area.main
	law = main.people.law
	q = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	var at: Vector2 = Vector2.INF if area.stream == null or area.town == null else main.people.corner(str(q.block))
	if at == Vector2.INF or not POTS.all(func(n: String) -> bool: return ResourceLoader.exists(KIT + n + ".png")):
		queue_free()
		return
	name = "排队的罐子"
	position = at
	for n: String in POTS:
		var tex: Texture2D = load(KIT + n + ".png")
		var im: Image = tex.get_image()
		if im.is_compressed(): im.decompress()
		im.convert(Image.FORMAT_RGBA8)
		_pots.append(tex)
		_pot_images.append(im)
	z_index = int(area.chen_z) - int(area.town.Z.player) + int(area.town.Z.out_prop)
	_top = Node2D.new()
	_top.z_index = int(area.town.Z.player) - int(area.town.Z.out_prop) + 1
	_top.draw.connect(_draw_top)
	add_child(_top)
	process_physics_priority = 12          # 等她和他都走完这一帧
	_set_out()

func _exit_tree() -> void:
	if is_instance_valid(main) and is_instance_valid(main.player): _drop_her()

# ================================================================ 在哪
func slot_x(i: float) -> float:
	return float(q.stand) - float(q.arm) - float(q.pitch) * (i - rolled)

func _ground(x: float) -> float:
	return area.floor_y(position.x + x, position.y + float(q.y), 40.0) - position.y

func _me() -> Vector2:
	return main.player.feet() - position

## 席子还剩多长，西头在哪
func _mat_end() -> float:
	return slot_x(_row.length() - 1) - 13.0

func _on_mat(x: float) -> bool:
	return x > _mat_end() and x < float(q.stand) - 10.0

func _set_out() -> void:
	_wise = main.flag(FLAG)
	_row = str(q["again" if _wise else "first"].row)
	jars.clear()
	rolled = 0.0
	front = 0
	for i in _row.length():
		if _row[i] == "_": continue
		jars.append({"slot": i, "place": "line", "x": slot_x(i), "up": 0.0, "pot": i % _pots.size(), "water": 1.0 if _row[i] == "F" else 0.0, "born": _row[i] == "F", "sink": 0.0, "sv": 0.0, "wob": 9.0})

func _in_line() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for j: Dictionary in jars: if j.place == "line": out.append(j)
	if not her.is_empty() and her.place == "line" and not her.stray: out.append(her)
	return out

func _at_slot(i: int) -> Dictionary:
	for j: Dictionary in _in_line(): if int(j.slot) == i: return j
	return {}

## 队尾是第几格（不算她自己）
func _tail() -> int:
	var last: int = front - 1
	for j: Dictionary in jars: if j.place == "line": last = maxi(last, int(j.slot))
	return last + 1

func _keep() -> int:
	return int(q["again" if _wise else "first"].keep)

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
	return {"prop": _pot_images[_asked_pot], "prop_id": "排队的罐子", "prop_x": position.x + float(best.x)}

func _hidden() -> bool:
	var l: Node2D = main.player.look
	return l.can_hide() and l.hide_state() == l.HIDDEN

## 变好了：站在席子的空格上就算排进去，不然是一只站错地方的罐子
func _join() -> void:
	if _asked > 2.0: return
	var x: float = _me().x
	her = {"slot": -1, "place": "line", "stray": false, "x": x, "up": 0.0, "pot": _asked_pot, "water": 0.0, "sink": 0.0, "sv": 0.0, "wob": 9.0, "took": false, "sus": 0, "her": true}
	_tug = 0.0
	if x > float(q.stand) + 6.0:                                  # 在他身后，混在舀好的那几只里：他当是舀过了的
		her.place = "done"
		return
	var i: int = roundi((float(q.stand) - float(q.arm) - x) / float(q.pitch) + rolled)
	her.stray = true
	if i >= front and i < maxi(_row.length(), front + 1) and _at_slot(i).is_empty() and absf(slot_x(i) - x) < 11.0:
		her.slot = i
		her.stray = false

func _gone() -> void:
	her = {}
	_reaching = false
	main.player.look.position.x = 0.0

# ================================================================ 他
func _find() -> void:
	if is_instance_valid(man) and not man.is_queued_for_deletion(): return
	if man != null:                                             # 走远了，人下场了
		man = null
		_drop_her()
		if not _held.is_empty() and not _held.has("her"): _held.place = "done"
		_held = {}
		_st = "rest"
		_t = 0.0
		_swing = -1.0
	for n in main.residents:                                    # 不写类型：里头可能有刚收走的
		if not is_instance_valid(n) or n.is_queued_for_deletion() or str(n.spec.get("name", "")) != str(q.name): continue
		man = n
		man.lead("idle", -1)
		man._x = position.x + float(q.stand)                    # 下场的时候可能正走在半路
		man._stand()
		_hands = Node2D.new()
		_hands.draw.connect(_draw_hands)
		man.add_child(_hands)

func _mx() -> float:
	return float(man._x) - position.x

func _has(anim: String) -> bool:
	return man.look.book.anims.has(anim)

func _sec(anim: String) -> float:
	return man.look.length(anim) if _has(anim) else float(q[anim])

## 放动作的第几秒那一格。back = 倒着放
func _pose(anim: String, t: float, back: bool = false) -> void:
	_anim = anim
	var a: String = anim if _has(anim) else str(SPARE.get(anim, "idle"))
	var frames: Array = man.look.book.anims[a].frames
	var i: int = int(t / man.look._beat(a) + 0.001)
	i = mini(i, frames.size() - 1) if SPARE.has(anim) and a == anim and anim != "carry" else i % frames.size()
	_cel = frames.size() - 1 - i if back else i
	man.look.pose(int(frames[_cel]), man.facing)

## json 里这个动作这一格写的一点（朝右、从脚底算），没写用 other
func _spot(key: String, other: Vector2) -> Vector2:
	var p: Vector2 = other
	var list: Array = man.look.book.anims[_anim].get(key, []) if _has(_anim) else []
	if _cel < list.size() and list[_cel] is Array: p = Vector2(float(list[_cel][0]), float(list[_cel][1]))
	return Vector2(p.x * man.facing, p.y)

func _step_to(st: String) -> void:
	_st = st
	_t = 0.0

func _say(n: String) -> void:
	var at: Vector2 = _me()
	if absf(at.x - float(q.stand)) < 300.0 and absf(at.y - float(q.y)) < 120.0: law.sfx(n)

## 走一步，走到了返回 true
func _walk(to: float, dt: float, anim: String) -> bool:
	var left: float = to - _mx()
	if absf(left) < 0.5: return true
	man.facing = 1 if left > 0.0 else -1
	man._x = move_toward(float(man._x), position.x + to, maxf(float(man.look.book.walk), float(q.speed)) * dt)
	man._stand()
	_pose(anim, _t)
	return absf(to - _mx()) < 0.5

func _run(dt: float) -> void:
	var was: float = _t
	if _stare > 0.0 and _st in ["rest", "peek", "tap", "dip", "pour"]:      # 听见动静了：手里停住，抬头看看
		_stare -= dt
		_pose("idle", 0.0)
		return
	_t += dt
	var f: Dictionary = _at_slot(front)
	if _st in ["peek", "tap", "dip", "pour", "hug"] and f.is_empty(): return _step_to("huh")      # 舀到一半，罐子没了
	match _st:
		"rest":
			man.facing = -1
			_pose("idle" if _has("dip") or fmod(_t, 9.0) < 6.5 else "haggle", _t)
			if _t >= float(q.rest): _decide(f)
		"huh":
			_pose("idle", 0.0)
			if _t >= 1.1: _step_to("home")
		"home":
			if _walk(float(q.stand), dt, "walk"): _step_to("roll" if _at_slot(front).is_empty() and _in_line().any(func(j: Dictionary) -> bool: return int(j.slot) > front) else "rest")
		"peek":
			_pose("peek", _t)
			if was < 0.3 and _t >= 0.3: _say("ear_sniff")
			if _t >= _sec("peek"): _step_to("dip")
		"tap":
			_pose("tap", _t)
			for h: float in _hits(): if was < h and _t >= h: _knock(f)
			if _t >= _sec("tap") + 0.3:
				if _sounds(f) == "full": _step_to("hug")
				elif _sounds(f) == "empty": _step_to("dip")
				else: _lift(f, _tail_for(f))
		"dip":
			_pose("dip", _t)
			if _t >= _sec("dip"): _step_to("pour")
		"pour": _pour(f, was, dt)
		"hug":                                                    # 弯着腰，两只手摸着找抱得住的地方
			_pose("lift", minf(_t, _sec("lift") * 0.4))
			if _t >= float(q.hug): _lift(f, -1)
		"lift":
			_pose("lift", _t)
			var k: float = clampf(_t / _sec("lift"), 0.0, 1.0)
			_put_held(_spot("hold", Vector2(float(q.arm), -3.0 * smoothstep(0.4, 1.0, k))))
			if k >= 1.0: _step_to("bear")
		"bear": _bear(dt)
		"down":
			_pose("lift", _t, true)
			var k: float = clampf(_t / _sec("lift"), 0.0, 1.0)
			_put_held(_spot("hold", Vector2(float(q.arm), -3.0 * (1.0 - smoothstep(0.0, 0.6, k)))))
			if k >= 1.0: _put_down()
		"fetch":
			if her.is_empty() or not her.stray: _step_to("huh")
			elif _walk(_me().x + float(q.arm), dt, "walk"):
				man.facing = -1
				_lift(her, _tail())
		"roll":
			_pose("walk", _t)                                    # 原地蹬几下，席子卷过来
			var from: float = float(front)
			if was <= 0.0: _say("chair_drag")
			var k: float = smoothstep(0.0, 1.0, _t / float(q.roll))
			_shift(from + k)
			if _t >= float(q.roll):
				front += 1
				_shift(float(front))
				for j: Dictionary in _in_line(): j.wob = 0.0
				_say("lid_clink")
				_step_to("rest")

func _decide(f: Dictionary) -> void:
	if not her.is_empty() and her.stray:
		if absf(_me().x - float(q.stand)) < 190.0: _step_to("fetch")
		return
	var line: Array[Dictionary] = _in_line()
	var mine: bool = not her.is_empty() and her.place == "line"
	if f.is_empty():
		if not line.is_empty(): _step_to("roll")
		return
	if not mine and line.size() <= _keep(): return
	if f.has("her") and int(f.sus) >= int(q.strikes): return _lift(f, _tail_for(f))
	_round = 0
	_step_to("tap" if _wise else "peek")

func _hits() -> Array:
	if not _has("tap") or not man.look.book.anims.tap.has("hits"): return q.hits
	return man.look.book.anims.tap.hits.map(func(k: float) -> float: return k * 0.1)

## 敲起来是什么声：empty 响，full 闷，odd 软的
func _sounds(j: Dictionary) -> String:
	if not j.has("her"): return "full" if float(j.water) >= 1.0 else "empty"
	return "odd" if _hummer().is_empty() else "full"

## 紧挨在她后头的那只满的
func _hummer() -> Dictionary:
	var j: Dictionary = _at_slot(int(her.slot) + 1) if not her.is_empty() else {}
	return j if not j.is_empty() and float(j.water) >= 1.0 else {}

func _knock(j: Dictionary) -> void:
	j.wob = 0.1
	match _sounds(j):
		"empty": _say("clay_bell")
		"full":
			_say("jar_thump")
			if j.has("her"):                                       # 是后头那只在响：它跟着抖，水溅出来
				_hummer().wob = 0.0
				_splash(Vector2(float(_hummer().x), _ground(float(_hummer().x)) - 26.0), 3)
		_: _say("pat")

## 弯下腰浇一瓢
func _pour(f: Dictionary, was: float, dt: float) -> void:
	_pose("pour", _t)
	var o: Array = q.open
	var mouth: Vector2 = Vector2(float(f.x), _ground(float(f.x)) - 26.0 + float(f.sink))
	if was < float(o[0]) and _t >= float(o[0]):
		_say("lift_pour")
		f.sv = 42.0                                               # 一沉
		f.wob = 0.0
	if _t >= float(o[0]) and _t < float(o[1]):
		var n: int = int(q.times_her) if f.has("her") else int(q.times)
		f.water = minf(float(f.water) + dt / (float(o[1]) - float(o[0])) / n, 1.0)
		if fmod(_t, 0.12) < dt: _splash(mouth, 1)
	if _t < _sec("pour"): return
	_round += 1
	if f.has("her") and int(f.sus) >= int(q.strikes): _lift(f, _tail_for(f))
	elif _round < (int(q.times_her) if f.has("her") else int(q.times)): _step_to("dip")
	else:
		f.water = 1.0
		_lift(f, -1)

## 他弯着腰，包口在跟前这只的眼前
func open_now() -> bool:
	if _stare > 0.0 or not is_instance_valid(man): return false
	return _st == "hug" and _t > 0.2 or _st == "pour" and _t >= float(q.open[0]) and _t < float(q.open[1])

# ---------------------------------------------------------------- 抱
func _tail_for(f: Dictionary) -> int:
	return _tail() if f.has("her") else -1

func _lift(j: Dictionary, slot: int) -> void:
	_held = j
	j.place = "held"
	_reaching = false
	if j.has("her"):
		j.stray = false
		var p: CharacterBody2D = main.player
		p.velocity = Vector2.ZERO
		p.sink = 0.0
		p.carried = true
		p.carry_fn = Callable()
	if slot >= 0: _go_to = {"x": slot_x(slot) + float(q.arm), "face": -1, "slot": slot}
	else:
		var n: int = jars.filter(func(o: Dictionary) -> bool: return o.place == "done").size()
		_go_to = {"x": float(q.done) + float(q.done_gap) * n - float(q.arm), "face": 1, "slot": -1}
	_say("jar_thump")
	_step_to("lift")

## 手里的罐子放在离他脚底 off 的地方
func _put_held(off: Vector2) -> void:
	if _held.is_empty(): return
	_held.x = _mx() + off.x
	_held.up = -off.y
	if not _held.has("her"): return
	main.player.position = position + Vector2(_held.x, _ground(_held.x) + off.y - 0.5)

func _bear(dt: float) -> void:
	var left: float = float(_go_to.x) - _mx()
	var want: int = int(_go_to.face) if absf(left) < 0.5 else 1 if left > 0.0 else -1
	if _swing < 0.0 and want != man.facing: _swing = 0.0
	if _swing >= 0.0:                                          # 抱着转身，罐子从身前荡过去
		var a: float = _swing / float(q.swing)
		_swing += dt
		var b: float = _swing / float(q.swing)
		if a < 0.5 and b >= 0.5: man.facing = -man.facing
		var side: float = -float(want)
		_pose("carry", 0.0)
		_put_held(Vector2(side * float(q.arm) * cos(PI * minf(b, 1.0)), -3.0 - 5.0 * sin(PI * minf(b, 1.0))))
		if b >= 1.0:
			_swing = -1.0
			_t = 0.0
		return
	if absf(left) < 0.5: return _step_to("down")
	_walk(float(_go_to.x), dt, "carry")
	_put_held(_spot("hold", Vector2(float(q.arm), -3.0)))

func _put_down() -> void:
	var j: Dictionary = _held
	_put_held(Vector2(float(q.arm) * man.facing, 0.0))
	_held = {}
	j.up = 0.0
	j.wob = 0.0
	j.slot = int(_go_to.slot)
	j.place = "line" if int(_go_to.slot) >= 0 else "done"
	if j.has("her"):
		j.sus = 0
		_let_her()
	_say("jar_thump")
	_step_to("home")

func _let_her() -> void:
	var p: CharacterBody2D = main.player
	p.carried = false
	p.velocity = Vector2.ZERO
	p.state = "air"                                             # 离地半格，下一帧自己踩实

## 半路上他没了、换场了：把她放在原地
func _drop_her() -> void:
	if _held.is_empty() or not _held.has("her"): return
	main.player.position = position + Vector2(float(_held.x), _ground(float(_held.x)) - 0.5)
	_held = {}
	_let_her()

## 席子卷到第几格：上头的全跟着走
func _shift(to: float) -> void:
	var dx: float = (to - rolled) * float(q.pitch)
	rolled = to
	for j: Dictionary in _in_line():
		if j.has("her"): _slide(dx)
		else: j.x = slot_x(int(j.slot))

func _slide(dx: float) -> void:
	var x: float = _me().x
	main.player.position += Vector2(dx, _ground(x + dx) - _ground(x))

# ================================================================ 她伸手
func _loot() -> Array:
	if not her.is_empty() and her.took: return []
	var box: Dictionary = law.eco.has(str(q.owner))
	if int(box.stock.get("tap_handle", 0)) > 0: return ["tap_handle", 1]
	var n: int = mini(int(box.purse.get("shard", 0)), 2)
	return ["shard", n] if n > 0 else []

func _my_turn() -> bool:
	return not her.is_empty() and her.place == "line" and not her.stray and int(her.slot) == front

func _reach(dt: float) -> void:
	var can: bool = not her.is_empty() and her.place == "line" and not her.stray and not main.busy
	var ok: bool = can and _my_turn() and open_now()
	if not can: _reaching = false
	elif not _reaching and _arm <= 0.0 and not her.took and main.player._tapped("interact"):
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
		her.sus = int(her.sus) + 1
		if _st in ["rest", "peek", "tap", "dip", "pour"]: _stare = float(q.stare)      # 正抱着罐子走，听不见
		_say("lid_clink")
		return
	if not ok or not main.player._held("interact"):
		_reaching = false                                         # 他直起来了，松手。拽开的那点还算
		return
	if _loot().is_empty(): return
	_tug += dt
	if _tug >= float(q.pull): _take()

func _take() -> void:
	var loot: Array = _loot()
	var from: Vector2 = _pouch()
	var got: Dictionary = law.eco.steal(str(q.owner), str(loot[0]), int(loot[1]))
	_reaching = false
	_tug = 0.0
	if not got.ok:
		_full = 2.0
		return
	her.took = true
	_fly = {"id": str(loot[0]), "t": 0.0, "from": from}
	_say("pickup")
	main.open_up(FLAG)

func hints() -> PackedStringArray:
	if _full > 0.0: return PackedStringArray([main.word("bag_full")])
	if main.flag(FLAG) or not _my_turn() or her.took or not _st in ["dip", "pour"]: return PackedStringArray()
	return PackedStringArray([main.word("hint_pouch")])

# ================================================================ 每帧
func _physics_process(dt: float) -> void:
	_asked += dt
	_full = maxf(_full - dt, 0.0)
	_find()
	var hid: bool = _hidden()
	if her.is_empty() and hid and _asked < 9.0 and _st != "roll":      # 席子正在走，等它停
		_join()
		_asked = 9.0
	elif not her.is_empty() and not hid and her.place != "held":
		if float(her.water) > 0.0: _wet = maxf(_wet, float(q.wet) * float(her.water))
		_gone()
	var home: Vector2 = position + Vector2(float(q.stand), float(q.y))
	var close: bool = absf(main.cam_pos.x + main.VIEW.x / 2.0 - home.x) < 480.0 and absf(main.cam_pos.y + main.VIEW.y / 2.0 - home.y) < 300.0
	if not close and _st == "rest" and her.is_empty() and law.unseen(home) and law.unseen(home + Vector2(-150, 0)) and (front > 0 or _wise != main.flag(FLAG)): _set_out()
	var still: bool = main.air != null and float(main.air.hush) >= 0.6      # 飞碟在头顶：谁都不动
	if is_instance_valid(man) and not still and (close or _st != "rest"): _run(dt)
	if is_instance_valid(man): _reach(dt)
	if not her.is_empty(): _feel()
	for j: Dictionary in jars: _spring(j, dt)
	if not her.is_empty(): _spring(her, dt)
	if not _fly.is_empty():
		_fly.t += dt
		if float(_fly.t) >= 0.35:
			_fly = {}
			_say("drop_in")
	_drip(dt)
	if close or not _drops.is_empty() or not _spots.is_empty():
		queue_redraw()
		_top.queue_redraw()
	if is_instance_valid(_hands): _hands.queue_redraw()

## 她那只：跟着席子高一点，浇一下沉一下，碰一下晃一下。player 每帧把 look 摆回原位，这里在它后头加
func _feel() -> void:
	var l: Node2D = main.player.look
	her.x = _me().x
	if her.place == "line" and not her.stray and _st != "roll":      # 站偏了几像素，自己挪正
		var off: float = slot_x(int(her.slot)) - float(her.x)
		if absf(off) > 0.5: _slide(clampf(off, -0.4, 0.4))
	l.position.y += roundf(float(her.sink)) - (MAT if her.place == "line" and _on_mat(float(her.x)) else 0.0)
	l.position.x = _wobble(her)
	if (_st == "peek" or _st == "tap" or _stare > 0.0) and _my_turn(): l.set("_act_t", 0.0)      # 他正看着：眼睛闭上，触手收好

func _spring(j: Dictionary, dt: float) -> void:
	j.sv += (-130.0 * float(j.sink) - 10.0 * float(j.sv)) * dt
	j.sink += float(j.sv) * dt
	j.wob += dt

func _wobble(j: Dictionary) -> float:
	return roundf(1.6 * sin(float(j.wob) * 34.0) * exp(-float(j.wob) * 7.0)) if float(j.wob) < 0.6 else 0.0

# ---------------------------------------------------------------- 水
func _splash(at: Vector2, n: int) -> void:
	for i in n: _drops.append({"p": at + Vector2(randf_range(-4, 4), 0), "v": Vector2(randf_range(-26, 26), randf_range(-60, -25)), "t": 0.0})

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
		var y: float = area.floor_y(w.x, w.y, 9.0) - position.y
		if y != d.p.y and d.v.y > 0.0 and d.p.y >= y - 1.0 and float(d.t) > 0.05:
			d.t = 9.0
			_spots.append({"p": Vector2(roundf(d.p.x), roundf(y)), "w": randi_range(2, 5), "t": 0.0})
	_drops = _drops.filter(func(d: Dictionary) -> bool: return float(d.t) < 1.5)
	for s: Dictionary in _spots: s.t += dt
	_spots = _spots.filter(func(s: Dictionary) -> bool: return float(s.t) < float(q.dry))
	if _spots.size() > 90: _spots = _spots.slice(-90)

# ================================================================ 画
func _draw() -> void:
	_draw_mat()
	for j: Dictionary in jars: if j.place != "held": _draw_jar(self, j, Vector2.ZERO)
	for s: Dictionary in _spots:
		var a: float = 0.42 * (1.0 - smoothstep(0.4, 1.0, float(s.t) / float(q.dry)))
		draw_rect(Rect2(s.p + Vector2(-floorf(float(s.w) / 2.0), 0), Vector2(s.w, 1)), Color(STRAW[3], a))
		if int(s.w) > 3: draw_rect(Rect2(s.p + Vector2(-1, 1), Vector2(2, 1)), Color(STRAW[3], a * 0.7))

func _draw_jar(on: Node2D, j: Dictionary, less: Vector2) -> void:
	var tex: Texture2D = _pots[int(j.pot)]
	var x: float = roundf(float(j.x)) + _wobble(j)
	var y: float = roundf(_ground(float(j.x)) - float(j.up) + float(j.sink) - (MAT if j.place == "line" and _on_mat(float(j.x)) else 0.0)) + 1.0
	var at: Vector2 = Vector2(x - floorf(tex.get_width() / 2.0), y - tex.get_height()) - less
	on.draw_texture(tex, at)
	if float(j.water) >= 1.0: _brim(on, at)

## 满到罐口：口里一道亮的水面，罐肩湿了一片
func _brim(on: Node2D, at: Vector2) -> void:
	on.draw_rect(Rect2(at + Vector2(6, 2), Vector2(7, 2)), WATER_DARK)
	on.draw_rect(Rect2(at + Vector2(6, 2), Vector2(7, 1)), WATER)
	on.draw_rect(Rect2(at + Vector2(9, 2), Vector2(3, 1)), WATER_LIT)
	on.draw_rect(Rect2(at + Vector2(8, 5), Vector2(3, 6)), Color(STRAW[3], 0.45))
	on.draw_rect(Rect2(at + Vector2(9, 11), Vector2(2, 5)), Color(STRAW[3], 0.35))
	on.draw_rect(Rect2(at + Vector2(8, 6), Vector2(1, 3)), Color(WATER, 0.55))

func _draw_mat() -> void:
	var x0: int = int(_mat_end())
	var x1: int = int(q.stand) - 11
	for x in range(x0, x1):
		var y: float = roundf(_ground(float(x)))
		var grain: int = absi(hash(floori((x - rolled * float(q.pitch)) / 3.0)) % 7)      # 草一束一束的，跟着席子走
		draw_rect(Rect2(x, y - 2, 1, 1), STRAW[0 if grain < 5 else 1])
		draw_rect(Rect2(x, y - 1, 1, 1), STRAW[1 if grain != 3 else 2])
		draw_rect(Rect2(x, y, 1, 1), STRAW[2])
		draw_rect(Rect2(x, y + 1, 1, 1), Color(STRAW[3], 0.6))
	if x0 < x1 - 4:                                            # 西头散开的几根草
		var e: float = roundf(_ground(float(x0)))
		draw_rect(Rect2(x0 - 4, e, 4, 1), STRAW[1])
		draw_rect(Rect2(x0 - 2, e - 1, 2, 1), STRAW[1])
		draw_rect(Rect2(x0 - 3, e - 2, 3, 1), STRAW[0])
	# 卷起来的那一头，越卷越粗
	var r: int = 3 + int(rolled * 0.7)
	var c: Vector2 = Vector2(x1, roundf(_ground(float(x1))) - r + 2)
	for y in range(-r, r + 1):
		var half: int = int(sqrt(r * r - y * y + 0.5))
		var tone: Color = STRAW[0] if y < -r / 3.0 else STRAW[1] if y < r / 3.0 else STRAW[2]
		draw_rect(Rect2(c.x - half, c.y + y, half * 2 + 1, 1), tone)
	draw_rect(Rect2(c + Vector2(-1, -1), Vector2(3, 1)), STRAW[3])
	draw_rect(Rect2(c + Vector2(1, 0), Vector2(1, 2)), STRAW[3])
	draw_rect(Rect2(c + Vector2(-1, 1), Vector2(2, 1)), STRAW[2])

func _draw_hands() -> void:
	if _held.is_empty() or _held.has("her") or not is_instance_valid(man): return
	_draw_jar(_hands, _held, man.position - position)

## 包口在哪。没有图的时候：他一弯腰，包从腰上荡到罐子跟前
func _pouch() -> Vector2:
	var k: float = 1.0
	if _st == "pour": k = smoothstep(0.1, float(q.open[0]), _t) * (1.0 - smoothstep(float(q.open[1]), float(q.open[1]) + 0.25, _t))
	elif _st == "hug": k = smoothstep(0.0, 0.2, _t)
	return man.position - position + _spot("pouch", Vector2(4, -13).lerp(Vector2(14, -20), k))

func _draw_top() -> void:
	for d: Dictionary in _drops:
		var at: Vector2 = Vector2(d.p).round()
		_top.draw_rect(Rect2(at, Vector2(1, 2 if d.v.y > 60.0 else 1)), WATER)
	if not is_instance_valid(man): return
	var f: Dictionary = _at_slot(front)
	if f.has("her") and _st in ["peek", "tap"]:               # 他的影子盖到她身上
		var tex: Texture2D = _pots[int(f.pot)]
		var k: float = sin(PI * clampf(_t / _sec(_st), 0.0, 1.0))
		_top.draw_texture(tex, Vector2(roundf(float(f.x)) - floorf(tex.get_width() / 2.0), roundf(_ground(float(f.x))) + 1.0 - tex.get_height() - (MAT if _on_mat(float(f.x)) else 0.0)), Color(0.12, 0.04, 0.05, 0.38 * k))
	if not f.is_empty() and _st == "pour" and _t >= float(q.open[0]) and _t < float(q.open[1]) and _has("pour") and man.look.book.anims.pour.has("lip"): _draw_stream(f)
	if _st in ["pour", "hug"] and not f.is_empty(): _draw_loot(f)
	if _arm > 0.0 and not her.is_empty(): _draw_arm()
	if not _fly.is_empty():
		var u: float = float(_fly.t) / 0.35
		var to: Vector2 = Vector2(_me().x, _ground(_me().x) - 24.0)
		law._put_icon(_top, str(_fly.id), Vector2(_fly.from).lerp(to, u) - Vector2(0, 26.0 * u * (1.0 - u)), 1.0 - smoothstep(0.85, 1.0, u))

func _draw_stream(f: Dictionary) -> void:
	var a: Vector2 = (man.position - position + _spot("lip", Vector2(float(q.arm), -36))).round()
	var y1: float = roundf(_ground(float(f.x)) - 24.0 + float(f.sink))
	for y in range(int(a.y), int(y1)):
		var x: float = roundf(lerpf(a.x, float(f.x), minf((y - a.y) / maxf(y1 - a.y, 1.0) * 1.6, 1.0)))
		_top.draw_rect(Rect2(x - 1, y, 1, 1), WATER_LIT)
		_top.draw_rect(Rect2(x, y, 2, 1), WATER if (y + int(main.clock * 60.0)) % 9 > 2 else WATER_DARK)

## 把手在包口露着半截，拽一点多露一点，跟着手劲抖
func _draw_loot(f: Dictionary) -> void:
	var loot: Array = _loot()
	if loot.is_empty(): return
	var tex: Texture2D = law.icon(str(loot[0]))
	if tex == null: return
	var out: float = clampf(_tug / float(q.pull), 0.0, 1.0)
	var h: float = roundf(tex.get_height() * (0.5 + 0.4 * out))
	var shake: float = roundf(sin(_tug * 70.0)) if _reaching and _arm >= 1.0 and f.has("her") else 0.0
	var at: Vector2 = (_pouch() - Vector2(tex.get_width() / 2.0 - shake, h)).round()
	_top.draw_texture_rect_region(tex, Rect2(at, Vector2(tex.get_width(), h)), Rect2(0, 0, tex.get_width(), h))

## 从罐口探出来的一条触手：根粗尖细
func _draw_arm() -> void:
	var from: Vector2 = Vector2(float(her.x) + 3.0, _ground(float(her.x)) - 25.0 + float(her.sink))
	var goal: Vector2 = from + Vector2(13, -2)
	if _my_turn() and open_now(): goal = _pouch() + Vector2(0, -4)
	var tip: Vector2 = from.lerp(goal, smoothstep(0.0, 1.0, _arm))
	var mid: Vector2 = (from + tip) / 2.0 + Vector2(0, -7.0 * _arm)
	var n: int = maxi(int((tip - from).length() * 1.6), 2)
	for i in n + 1:
		var u: float = float(i) / n
		var p: Vector2 = from.lerp(mid, u).lerp(mid.lerp(tip, u), u).round()
		var w: float = 3.0 if u < 0.55 else 2.0
		_top.draw_rect(Rect2(p, Vector2(w, w)), SKIN[1])
		_top.draw_rect(Rect2(p, Vector2(w - 1.0, 1)), SKIN[3 if u > 0.3 else 2])
