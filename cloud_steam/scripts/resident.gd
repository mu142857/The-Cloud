extends Node2D
## 谷底的居民：只做自己的事，不看她、不抓人、不挡路。谁在哪写在 data/world.json 的 residents。
##   歇一会儿（idle 放几遍）→ 做招牌动作（act 放几遍）→ 又歇……每段都放完整，不从半截切走。
##   招牌动作写了放几遍（times）、图又是放一遍就停的：两遍之间回到 base 歇 0.6 到 1.2 秒，每个人、每一回都不一样长（_gap）。图自己会循环的接着放，不歇。
##   没写 act 的一直放 idle；lift = 比脚下的地高几像素（躺在长凳上的）。
##   base = 平时放哪个动作，不写就是 idle（躺着的写 lie）；seat = 1：坐着的人底下摆一张小凳（凳面离地 10）。
##   两头做的事不一样的：act 是在 from 那头做的，to 那头做 act_to（放 times_to 遍），做完当场掉头，不歇；back = 回 from 用哪个动作走（写 run 就跑，到了立刻做 act）。
##     现在只有绳姨：井口拽绳 → 走到泥袋 → 抖绳子 → 跑回井口。她站着的那套手里攥着井绳，所以离了井口不放。不写 act_to 的人照旧。
##   写了 from / to 的会慢慢走：走到头 → 歇 → 招牌动作 → 歇 → 原地转身（图里有 turn 就放完再翻面）→ 往回走。
## 长相和巡逻的人共用 patrol_look.gd。

const LOOK := preload("res://scripts/patrol_look.gd")

enum { IDLE, ACT, WALK, TURN }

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
var _acted := false                         # 走路的人：这一趟到头以后招牌动作做过了没有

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
	if _hushed(): return
	if not _jolt.is_empty() and led.is_empty() and _flinch(dt): return
	if not led.is_empty():
		_stand()
		look.play(led.anim, facing, dt)
		return
	var was := step
	var round_was := _round()
	_step(dt)
	_stand()
	if spec.has("act_to") and step == ACT and (was != ACT or _round() != round_was): look._anim = ""      # 放几遍就真的重来几遍
	look.play([str(spec.get("base", "idle")), _act() if _round() >= 0 else str(spec.get("base", "idle")), str(spec.get("back", "walk")) if _hurry() else "walk", "turn"][step], facing, dt)

## 离开 from 那头了：在路上，或者在 to 那头。只有写了 act_to 的人才算
func away() -> bool:
	return spec.has("act_to") and (step == WALK or facing > 0 or step == TURN)

## 正往回赶
func _hurry() -> bool:
	return spec.has("back") and facing < 0

## 这会儿在哪头，就是哪头的招牌动作、放几遍
func _act() -> String:
	return str(spec.act_to if spec.has("act_to") and facing > 0 else spec.get("act", "idle"))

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

## 飞碟到了跟前：手里的停下，站着不动，图里有 bow（低着头）就低头。它走远了接着做刚才的
func _hushed() -> bool:
	var a: Node2D = get_parent() as Node2D
	var main: Variant = a.get("main") if a else null
	var air: Variant = main.get("air") if main else null
	if air == null or air.hush < 0.6: return false
	if look.book.anims.has("bow"): look.play("bow", facing, get_physics_process_delta_time())
	elif away(): look.play("turn", facing, 0.0)              # 低着头那一格
	elif step == WALK: look.play(str(spec.get("base", "idle")), facing, 0.0)
	return true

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

## 从第一格开始做这个动作；同一个动作再叫一次就重来
func lead(anim: String, face: int) -> void:
	led = {"anim": anim}
	facing = face
	if _seat: _seat.scale.x = face
	look._anim = ""

func shift(dx: float) -> void:
	_x += dx
	_off += dx

## 走远了人会下场，回来时接着：snapshot 记下，restore 放回去再往前推 away 秒（people.gd 用）
func snapshot() -> Dictionary:
	return {"x": _x, "st": _st, "step": step, "facing": facing, "acted": _acted}

func restore(d: Dictionary, away: float) -> void:
	_x = d.x
	_st = d.st
	step = d.step
	facing = d.facing
	_acted = d.acted
	for i in int(minf(away, 30.0) / 0.25): _step(0.25)
	if spec.has("from"): _x = clampf(_x, float(spec.from), float(spec.to))
	_stand()

func _step(dt: float) -> void:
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
			if not look.book.anims.has("turn") or _st >= look.length("turn") - 0.001:
				facing = -facing                               # 图的最后一帧已经朝着那边，这时候翻面接得上
				_next(WALK)
		WALK:
			_x += facing * float(look.book.get(spec.back, look.book.walk) if _hurry() else look.book.walk) * dt          # 速度跟着图走，脚不滑
			if (_x - _off >= float(spec.to) and facing > 0) or (_x - _off <= float(spec.from) and facing < 0):
				if spec.has("act_to"): _x = _off + float(spec.to if facing > 0 else spec.from)          # 正好停在那一格，手才对得上井绳
				_next(ACT if spec.has("act_to") and (facing > 0 or _hurry()) else IDLE)

func _stand() -> void:
	position = Vector2(roundf(_x), roundf(float(ground_fn.call(_x))) + 1 - float(spec.get("lift", 0)))
