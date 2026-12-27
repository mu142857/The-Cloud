extends Node2D
## 谷底的居民：只做自己的事，不看她、不抓人、不挡路。谁在哪写在 data/world.json 的 residents。
##   歇一会儿（idle 放几遍）→ 做招牌动作（act 放几遍）→ 又歇……每段都放完整，不从半截切走。
##   招牌动作写了放几遍（times）、图又是放一遍就停的：两遍之间回到 base 歇 0.6 到 1.2 秒，每个人、每一回都不一样长（_gap）。图自己会循环的接着放，不歇。
##   没写 act 的一直放 idle；lift = 比脚下的地高几像素（躺在长凳上的）。
##   base = 平时放哪个动作，不写就是 idle（躺着的写 lie）；seat = 1：坐着的人底下摆一张小凳（凳面离地 10）。
##   两头做的事不一样的：act 是在 from 那头做的，to 那头做 act_to（放 times_to 遍），做完当场掉头，不歇；back = 回 from 用哪个动作走（写 run 就跑，到了立刻做 act）。
##     现在只有绳姨：井口拽绳 → 走到泥袋 → 抖绳子 → 跑回井口。她站着的那套手里攥着井绳，所以离了井口不放。不写 act_to 的人照旧。
##   写了 from / to 的会慢慢走：走到头 → 歇 → 招牌动作 → 歇 → 原地转身（图里有 turn 就放完再翻面）→ 往回走。
##     每一趟都从两脚并着那格起步，走到两脚并着那格正好到站（patrol_look.gd 的 FEET）；路上飞碟来了、有人叫他，也先把脚并上（最多再走三格）。
##     写了 halts 的路上会停一下：[{at 走到哪, way 往哪边走的时候才停（不写 = 两边都停）, act 放哪个动作, sec 图里没有这个动作就站几秒, face 脸朝哪}]，放完接着走。
##   stages = 手里的活越做越少：[动作, 动作, …]，每段放 each 遍换下一段，末一段一直放。两遍之间停在这一段的末一格，不放 idle（idle 画的是还没做的样子）。
##     现在只有姥姥：怀里的菜越来越少，筐越来越满，这一趟里不会变回去。
## 长相和巡逻的人共用 patrol_look.gd。

const LOOK := preload("res://planets/scripts/patrol_look.gd")

enum { IDLE, ACT, WALK, TURN, LOOK_BY }

## 图里有东西正在半空的那几格：飞碟来了，人停下之前先把它放完，一格一格走到右边写的那格。-1 = 站着的第一格
const MIDAIR := {
	"sand_canalkid": {6: 7, 7: 8, 8: 9, 9: 10, 10: 11},                     # 水滴砸下来，他蹦起来再落地，抱着头
	"sand_diansao": {9: 10, 10: 11, 11: 12, 12: 13},                       # 扔出去的草
	"sand_dredger": {6: 7, 7: 8, 8: 9, 9: 10, 10: 11},                      # 甩出去的泥
	"sand_dunzi": {6: 7, 7: 8, 8: 9, 9: 10, 10: -1},                        # 泼出去的水
	"sand_jarkeeper": {8: 10, 9: 10},                                      # 倒着的那条线
	"sand_jiaoshu": {8: 10, 9: 10, 10: 4},                                 # 挠下来的灰
	"sand_kid": {4: 5, 5: 6, 6: 7, 7: 8, 8: 9, 9: 10, 10: 11, 11: 12},     # 抛起来的陶片，接住了再停
	"sand_manyi": {4: 11, 5: 11, 6: 10, 7: 10, 8: 7, 9: 10, 10: 11},       # 苍蝇飞走了，手放下来
	"sand_pickpocket": {10: 9, 11: 9},                                     # 吹出来的口哨
	"sand_porter": {12: 13, 13: 14, 14: 15, 15: 16, 16: 17},                # 颠掉的那片，掉到地上
}

## 招牌动作开头几秒以前，先摆出这几格（图里第几格，一格一拍，停在最后一格）。咚伯：槌子举过头，绷着，和老瘪棚里的梁响同时（junk_bell.gd 的 LEAD 减去 0.3）
const READY := {"sand_drummer": {"sec": 1.3, "cells": [7, 3]}}

var ground_fn: Callable
var spec := {}
var look: Node2D
var facing := 1
var step := IDLE
var _x := 0.0
var _st := 0.0
var _off := 0.0                             # 绕圈时整个人挪了多远（from / to 还是原来的数）
var led := {}                               # 别人（pickings.gd）让他做哪个动作：{anim, facing}。空的 = 照自己那一套
var _jolt := []                              # 旁边有东西塌下来，愣一下：[[图里第几格, 停几拍], …]。空的 = 没事
var _jolt_t := 0.0
var _seat: Node2D
var _duck := ""                             # 飞碟来了，正放哪一段：bow / cower 缩下去，cower_hold 缩着，unbow / uncower 松开。空的 = 没缩
var _bare := ""                             # 头上空着的那套后面带 _bare（顶姐没顶罐子、盖盖没帽子）
var _kept := []                             # 缩之前放到哪儿了：[动作, 第几拍, 这一拍过了多久, 朝哪]，松开以后从这儿接着放
var _still := false                         # 他自己觉得飞碟还在：来的时候跟着 hush，走的时候离她近的先松
var _late := -1.0                           # 还要等几秒才松，-1 = 还没开始数
var _peek := -1.0                           # 他头一个探头：左右各看一眼，看了几秒。-1 = 没在看
var _nosy := ""                             # 飞碟走了，正探头看它：peek 往脸朝的那边，peek_back 往身后。空的 = 没在看。图里有这两样的人才会
var _nosy_at := -99.0                       # 上回是什么时候看的
var _air_t := 0.0                           # 半空那一格过了多久
var _by := {}                               # 路上正停着的那一处（halts 里的一项）
var _passes := 0                            # 写了 stages 的：一共做完几遍了
var _leg := {}                              # 正走的这一趟：{from, to 不算 _off, sec 走几秒, anim, x 上一拍站在哪}。空的 = 迈步的时候现排
var _march := {}                            # 别人领着他走的那一趟，同上（march）
var _acted := false                         # 走路的人：这一趟到头以后招牌动作做过了没有

const STOP_TURN := 0.3                       # 没有转身图的人：站定停三格，翻过来，再停两格才迈步
const NOSY_REST := 20.0                      # 有的飞碟几秒就来回一趟：看过一回，隔这么多秒才再看
const PEEK := 0.7                            # 飞碟走了，离主角最近的那个先抬到一半，两边各看一眼，一共几秒。别人等他看完。crowd.gd 也用

func setup(s: Dictionary) -> void:
	spec = s
	facing = int(spec.get("facing", 1))
	_x = float(spec.at)
	if spec.has("seat"):                        # 坐的小凳。只有坐着的人才造：造了不挂上去，人下场时它不会跟着放掉
		var seat := Node2D.new()
		seat.name = "Seat"
		seat.draw.connect(func():
			seat.draw_rect(Rect2(-10, -11, 13, 3), Color("8f6f58"))
			seat.draw_rect(Rect2(-10, -11, 13, 1), Color("b08d70"))
			for x in [-9, 0]: seat.draw_rect(Rect2(x, -8, 2, 8), Color("6f5445")))
		seat.scale.x = facing
		seat.show_behind_parent = true
		add_child(seat)
		_seat = seat
	look = LOOK.new()
	look.load_who(str(spec.who))
	if spec.has("act_to") and not look.book.anims.has(str(spec.act_to)):      # 新动作的图还没装上：站着做原来那一套
		spec = spec.duplicate()
		for k in ["act_to", "back", "from", "to"]: spec.erase(k)
	add_child(look)

func _ready() -> void:
	_stand()

func _next(s: int) -> void:
	step = s
	_st = 0.0

func _physics_process(dt: float) -> void:
	if _hushed(dt): return
	if not _jolt.is_empty() and led.is_empty() and not midstep() and _flinch(dt): return
	if not led.is_empty():
		_leg = {}
		_stand()
		if led.has("up"):
			led.up += dt
			_brace(float(led.up))
		elif led.has("i"): look.show_at(str(led.anim), int(led.i), facing)
		else: look.play(led.anim, facing, dt)
		return
	var was := step
	var round_was := _round()
	_step(dt)
	_stand()
	if spec.has("stages"): return look.show_at(stage(), mini(int(_st / 0.1 + 0.001), last()), facing)
	if step == LOOK_BY:
		look.play(str(_by.act) if look.book.anims.has(str(_by.act)) else "idle", int(_by.get("face", facing)), dt)
		return
	if step == WALK and look.book.anims.has(_gait()):
		var n: int = look.book.anims[_gait()].frames.size()
		return look.show_at(_gait(), LOOK.foot(look.who, _gait(), n, _st), facing)
	if spec.has("act_to") and step == ACT and (was != ACT or _round() != round_was): look._anim = ""      # 放几遍就真的重来几遍
	look.play([str(spec.get("base", "idle")), _act() if _round() >= 0 else str(spec.get("base", "idle")), str(spec.get("back", "walk")) if _hurry() else "walk", "turn"][step], facing, 0.0 if step == TURN and not look.book.anims.has("turn") else dt)

	if step == IDLE and READY.has(look.who) and spec.has("act") and not spec.has("from"):
		var left: float = look.length(str(spec.get("base", "idle"))) * int(spec.idle) - _st
		if left < float(READY[look.who].sec): _brace(float(READY[look.who].sec) - left)

## 举起来了 t 秒
func _brace(t: float) -> void:
	var c: Array = READY[look.who].cells
	look.pose(int(c[mini(int(t * 10.0 + 0.001), c.size() - 1)]), facing)

## 离开 from 那头了：在路上，或者在 to 那头。只有写了 act_to 的人才算
func away() -> bool:
	return spec.has("act_to") and (step == WALK or facing > 0 or step == TURN)

## 走路用哪个动作
func _gait() -> String:
	return str(spec.back) if _hurry() else "walk"

## 正迈到一半，两脚劈着：先别叫他停。别人领着他走的，那份 led 里写 mid
func midstep() -> bool:
	if not led.is_empty(): return led.get("mid", false)
	if step != WALK or _leg.is_empty() or not look.book.anims.has(_gait()): return false
	var n: int = look.book.anims[_gait()].frames.size()
	return LOOK.mid(look.who, _gait(), n, LOOK.foot(look.who, _gait(), n, _st))

## 这一趟走到哪儿、走几秒：头一个要停的地方，没有就走到头。快慢最多改半步的时间，到的时候两脚正好并着
func _set_out() -> void:
	var x: float = _x - _off
	var to: float = float(spec.to if facing > 0 else spec.from)
	for q: Dictionary in spec.get("halts", []):
		if int(q.get("way", facing)) == facing and (float(q.at) - x) * facing > 0.0 and (to - float(q.at)) * facing > 0.0: to = float(q.at)
	if (to - x) * facing < 0.0: to = x                    # 已经在头上，或者过了头
	var pace: float = float(look.book.get(spec.back, 16.0) if _hurry() else look.book.get("walk", 16.0))      # 速度跟着图走，脚不滑
	var n: int = look.book.anims[_gait()].frames.size() if look.book.anims.has(_gait()) else 8
	_leg = {"from": x, "to": to, "sec": LOOK.stride(look.who, _gait(), n, absf(to - x) / pace), "x": _x}
	_st = 0.0

## 正往回赶
func _hurry() -> bool:
	return spec.has("back") and facing < 0

## 这会儿在哪头，就是哪头的招牌动作、放几遍
func _act() -> String:
	return str(spec.act_to if spec.has("act_to") and facing > 0 else spec.get("act", "idle"))

## 手里的活做到哪一段了
func stage() -> String:
	return str(spec.stages[mini(floori(float(_passes) / float(spec.each)), spec.stages.size() - 1)])

## 这一段的末一格：手收回来，空着
func last() -> int: return look.book.anims[stage()].frames.size() - 1

func _times() -> int:
	return int(spec.get("times_to", 1) if spec.has("act_to") and facing > 0 else spec.get("times", 1))

## 第 k 遍完了歇多久：名字和站的地方定下来的，读档、下场再回来都一样。绳姨手里攥着绳，不歇
func _gap(k: int) -> float:
	if spec.has("act_to") or not look.book.anims.has(_act()) or bool(look.book.anims[_act()].get("loop", true)): return 0.0
	return 0.6 + 0.1 * (absi(hash("%s %s %d" % [spec.get("name", spec.who), spec.at, k])) % 7)

## 招牌动作放到第几遍了，-1 = 两遍中间歇着
func _round() -> int:
	if step != ACT: return 0
	var one: float = look.length(_act())
	var t := _st
	for k in _times():
		if t < one - 0.001: return k
		t -= one
		if k == _times() - 1: return k
		var rest := _gap(k)
		if t < rest - 0.001: return -1
		t -= rest
	return 0

## 招牌动作从头到尾要多久，连中间歇的
func _all() -> float:
	var t: float = look.length(_act()) * _times()
	for k in _times() - 1: t += _gap(k)
	return t

## 飞碟到了跟前：手里的停下，站着不动，图里有 bow 就缩一下。它走远了先放完 unbow，再接着做刚才的
func _hushed(dt: float) -> bool:
	var a: Node2D = get_parent() as Node2D
	var main: Variant = a.get("main") if a else null
	var air: Variant = main.get("air") if main else null
	if air == null: return false
	if air.hush >= 0.6 and _duck == "" and midstep(): return false      # 半步上不停
	var was: bool = _still
	var hush: bool = air.hush >= 0.6 if look.book.anims.has("cower") else _slow(main, air.hush >= 0.6, dt)
	if _ducks(main, hush, dt): return true
	if was and not hush: _nose_out(main)
	if not hush: return _nosing(dt)
	if away(): look.play("turn", facing, 0.0)              # 低着头那一格
	elif step == WALK and led.is_empty() or led.has("moving"): look.play(str(spec.get("base", "idle")), facing, 0.0)
	else: _land(dt)
	if spec.has("lift"): _stand()                          # 脚底下的袋子刚被抽走的（mud_bag.gd）：照样掉下来
	return true

## 飞碟走了，探头看它一眼。它在他哪一边就往哪边探，人不翻面。上回探到一半它又来了的，接着探完
func _nose_out(main: Variant) -> void:
	if _nosy != "" or not look.book.anims.has("peek") or not led.is_empty() or not _jolt.is_empty() or spec.has("from"): return
	var law: Node = main.people.law if main.people != null else null
	if law == null or main.clock - _nosy_at < NOSY_REST: return
	_nosy_at = main.clock
	var side: float = law.gone_x - position.x
	if absf(side) < 20.0: side = law.gone_way
	_nosy = "peek" if side * facing > 0.0 or not look.book.anims.has("peek_back") else "peek_back"

## 正探着头。放完从 idle 第一格接
func _nosing(dt: float) -> bool:
	if _nosy == "": return false
	if led.is_empty() and _jolt.is_empty():
		look.play(_nosy, facing, dt)
		if not look.done(): return true
		_next(IDLE)
		look._anim = ""
	_nosy = ""
	return led.is_empty() and _jolt.is_empty()

## 飞碟走了，离她近的先松开，远的后松开，差零点几秒。有人正叫他做动作的不等。
## 卖东西的（有 cower）不走这里：灯从谁跟前过去，谁先松
func _slow(main: Variant, hush: bool, dt: float) -> bool:
	if hush:
		_still = true
		_late = -1.0
		_peek = -1.0
	elif _still:
		if _late < 0.0 and _first(main):
			_late = 0.0
			_peek = 0.0
		elif _late < 0.0: _late = PEEK + late(position.distance_to(main.player.position), absi(hash(str(spec.get("name", spec.who)))))
		_late -= dt
		if _late <= 0.0 or _duck == "" and not at_ease(): _still = false
	return _still

## 缩着的几个里头，离她最近的是不是他。太远的看不见，不算
func _first(main: Variant) -> bool:
	if _duck != "bow": return false
	var p: Vector2 = main.player.position
	var far: float = position.distance_to(p)
	return far < 260.0 and main.residents.all(func(o: Variant) -> bool: return o == self or not is_instance_valid(o) or o.get("_duck") != "bow" or o.position.distance_to(p) >= far)

## 探头那一会儿脸朝哪：先看它走的那边，再回头看另一边
static func glance_way(t: float, gone: int) -> int: return gone if t < PEEK * 0.6 else -gone

## 离她 far 像素的人晚几秒松开。no = 他自己的一个数，一样远的也差一点点。街上的人也用（crowd.gd）
static func late(far: float, no: int) -> float:
	return minf(far / 480.0, 1.0) * 0.8 + 0.012 * (no % 10)

## 手里的东西已经飞出去了：接着放，到它落完再停。这几格算放过了，松开以后不重来
func _land(dt: float) -> void:
	var to: Dictionary = MIDAIR.get(look.who, {})
	if look._anim == "" or not to.has(look.frame):
		_air_t = 0.0
		return
	_air_t += dt
	if _air_t < 0.099: return
	_air_t = 0.0
	var all: Array = look.book.anims[look._anim].frames
	var was: int = look._i
	var k: int = all.find(float(to[look.frame]), was)
	if k < 0:
		look._show(int(look.book.anims.idle.frames[0]), facing)
		k = was + 1
	else:
		look._i = k
		look._t = 0.0
		look._show(int(all[k]), facing)
	if led.is_empty(): _st += 0.1 * (k - was)

## 缩、停住、松开。返回 true = 这一帧归它管。
## 有 cower 的（卖罐子的、卖布的）看灯到没到他跟前（law.looming），别人看 hush。缩到一半灯就走了，也先缩完再松开。
## 图的 json 里 bow 可以写两样，都是图里第几格：hold = 正在这几格的不缩，手里的停在半空；bare = 这几格头上空着，放 _bare 那套
func _ducks(main: Variant, hush: bool, dt: float) -> bool:
	var all: Dictionary = look.book.anims
	var down := "cower" if all.has("cower") else "bow"
	if not all.has(down): return false
	var near := hush
	if down == "cower":
		var law: Node = main.people.law if main.people != null else null
		near = law != null and law.looming(position.x)
	if _duck == "":
		if not near or float(look.frame) in all[down].get("hold", []): return false
		_bare = "_bare" if float(look.frame) in all[down].get("bare", []) else ""
		_kept = [look._anim, look._i, look._t, facing]
		_duck = down
	elif look.done():                                      # 循环的那段（cower_hold）每一帧都算放完
		if _duck == "un" + down:
			if near: _duck = down
			elif not hush: return _rise()
		elif near: _duck = down + "_hold" if all.has(down + "_hold") else _duck
		elif all.has("un" + down + _bare): _duck = "un" + down
		else: return _rise()
	if _peek >= 0.0 and _duck == "unbow":
		look.play(_duck + _bare, glance_way(_peek, main.people.law.gone_way), 0.0)      # 停在刚抬起来那一格
		_peek += dt
		if _peek >= PEEK: _peek = -1.0
		return true
	look.play(_duck + _bare, int(_kept[3]), dt)
	return true

func _rise() -> bool:
	_duck = ""
	look._anim = _kept[0]
	look._i = _kept[1]
	look._t = _kept[2]
	return false

## 正缩着，或者正松开。别处要挪他、换他的动作，先问这个（pickings.gd、candy_cap.gd）
func ducking() -> bool: return _duck != "" or _nosy != ""

## 旁边有东西塌下来：过 wait 秒抬头、往后缩，完了坐回去接着做自己的事。opens.gd 叫，数在 tools/locks_make.py 的 STARTLE
func startle(poses: Array, wait: float) -> void:
	_jolt = poses
	_jolt_t = -wait

func _flinch(dt: float) -> bool:
	_jolt_t += dt
	if _jolt_t < 0.0: return false                    # 还没轮到，手里的接着做
	var k := int(_jolt_t * 10.0)
	for q: Array in _jolt:
		if k < int(q[1]):
			_stand()
			if not away(): look.pose(int(q[0]), facing)          # 走开了的：那几格手里攥着井绳，不能用，当场站住
			return true
		k -= int(q[1])
	_jolt = []
	if not away(): _next(IDLE)
	return false

## 手空着：没人叫他做事，或者只是在跟旁边那位搭手（pairs.gd），随时能叫走。正迈到一半的不算，等他把脚并上
func at_ease() -> bool: return (led.is_empty() or led.has("pair")) and not midstep()

## 从第一格开始做这个动作；同一个动作再叫一次就重来
func lead(anim: String, face: int) -> void:
	_march = {}
	led = {"anim": anim}
	facing = face
	if _seat: _seat.scale.x = face
	if _duck == "": look._anim = ""
	else: _kept = ["", 0, 0.0, _kept[3]]                   # 缩着的时候有人叫他换动作：缩完再从头放，不打断

## 别人领着他走到 x（和 spec.at 一样算，不带 _off），anim 用哪套走路，pace 一秒几像素。走法和他自己走一样：并着脚起步，并着脚到站。到了返回 true
func march(x: float, anim: String, pace: float, dt: float) -> bool:
	var n: int = look.book.anims[anim].frames.size()
	if _march.is_empty() or absf(float(_march.x) - _x) > 0.01 or absf(float(_march.to) - x) > 0.01 and not midstep():
		var from: float = _x - _off
		_march = {"from": from, "to": x, "t": 0.0, "sec": LOOK.stride(look.who, anim, n, absf(x - from) / pace)}
		if absf(x - from) > 0.5: facing = 1 if x > from else -1
	_march.t += dt
	var k: float = clampf(float(_march.t) / float(_march.sec), 0.0, 1.0) if float(_march.sec) > 0.0 else 1.0
	_x = _off + lerpf(float(_march.from), float(_march.to), k)
	_march["x"] = _x
	var i := LOOK.foot(look.who, anim, n, float(_march.t)) if k < 1.0 else int(LOOK.closed(look.who, anim, n)[0])
	led = {"anim": anim, "i": i, "mid": k < 1.0 and LOOK.mid(look.who, anim, n, i)}
	if _seat: _seat.scale.x = facing
	if k < 1.0 or absf(float(_march.to) - x) > 0.01: return false
	_march = {}
	return true

func shift(dx: float) -> void:
	for l: Dictionary in [_leg, _march]: if l.has("x"): l.x += dx
	_x += dx
	_off += dx

## 走远了人会下场，回来时接着：snapshot 记下，restore 放回去再往前推 away 秒（people.gd 用）
func snapshot() -> Dictionary:
	return {"passes": _passes, "by": _by, "x": _x, "st": _st, "step": step, "facing": facing, "acted": _acted, "leg": _leg.duplicate()}

func restore(d: Dictionary, away: float) -> void:
	_x = d.x
	_by = d.get("by", {})
	_passes = int(d.get("passes", 0))
	_st = d.st
	step = d.step
	facing = d.facing
	_acted = d.acted
	_leg = d.get("leg", {}).duplicate()
	for i in int(minf(away, 30.0) / 0.25): _step(0.25)
	if spec.has("from"): _x = clampf(_x, float(spec.from), float(spec.to))
	_stand()

func _step(dt: float) -> void:
	if spec.has("stages"):
		_st += dt
		var one: float = look.length(stage()) + 0.4 + 0.1 * (absi(hash(_passes)) % 6)      # 做完一遍歇半秒上下
		if _st < one: return
		_st -= one
		_passes += 1
		return
	_st += dt
	var walks := spec.has("from")
	match step:
		IDLE:
			if spec.has("act") and _st >= look.length(str(spec.get("base", "idle"))) * int(spec.idle) - 0.001:
				if walks and _acted:
					_acted = false
					_next(TURN)
				else: _next(ACT)
		ACT:
			if _st >= _all() - 0.001:
				_acted = true
				if away():
					_acted = false
					_next(TURN)
				else: _next(IDLE)
		TURN:
			if not look.book.anims.has("turn"):
				if _st >= STOP_TURN - 0.001 and _st - dt < STOP_TURN - 0.001: facing = -facing
				if _st >= STOP_TURN + 0.2 - 0.001: _next(WALK)
			elif _st >= look.length("turn") - 0.001:
				facing = -facing                               # 图的最后一帧已经朝着那边，这时候翻面接得上
				_next(WALK)
		LOOK_BY:
			if _st >= (look.length(str(_by.act)) if look.book.anims.has(str(_by.act)) else float(_by.get("sec", 1.2))) - 0.001: _next(WALK)
		WALK:
			if _leg.is_empty() or absf(float(_leg.x) - _x) > 0.01: _set_out()      # 刚迈步，或者别人把他挪了地方
			var k: float = clampf(_st / float(_leg.sec), 0.0, 1.0) if float(_leg.sec) > 0.0 else 1.0
			_x = _off + lerpf(float(_leg.from), float(_leg.to), k)
			_leg.x = _x
			if k < 1.0: return
			var here: float = _leg.to
			_leg = {}
			for q: Dictionary in spec.get("halts", []):
				if float(q.at) != here or int(q.get("way", facing)) != facing or float(_by.get("at", INF)) == here: continue
				_by = q
				return _next(LOOK_BY)
			_by = {}
			_next(ACT if spec.has("act_to") and (facing > 0 or _hurry()) else IDLE)

func _stand() -> void:
	position = Vector2(roundf(_x), roundf(float(ground_fn.call(_x))) + 1 - float(spec.get("lift", 0)))
