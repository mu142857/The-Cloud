extends Node2D
## 谷底的居民：只做自己的事，不看她、不抓人、不挡路。谁在哪写在 data/world.json 的 residents。
##   歇一会儿（idle 放几遍）→ 做招牌动作（act 放几遍）→ 又歇……每段都放完整，不从半截切走。
##   没写 act 的一直放 idle；lift = 比脚下的地高几像素（躺在长凳上的）。
##   base = 平时放哪个动作，不写就是 idle（躺着的写 lie）；seat = 1：坐着的人底下摆一张小凳（凳面离地 10）。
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
	_step(dt)
	_stand()
	look.play([str(spec.get("base", "idle")), str(spec.get("act", "idle")), "walk", "turn"][step], facing, dt)

## 飞碟到了跟前：手里的停下，站着不动，图里有 bow（低着头）就低头。它走远了接着做刚才的
func _hushed() -> bool:
	var a: Node2D = get_parent() as Node2D
	var main: Variant = a.get("main") if a else null
	var air: Variant = main.get("air") if main else null
	if air == null or air.hush < 0.6: return false
	if look.book.anims.has("bow"): look.play("bow", facing, get_physics_process_delta_time())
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
			look.pose(int(q[0]), facing)
			return true
		k -= int(q[1])
	_jolt = []
	_next(IDLE)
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
			if _st >= look.length(str(spec.act)) * int(spec.times) - 0.001:
				_acted = true
				_next(IDLE)
		TURN:
			if not look.book.anims.has("turn") or _st >= look.length("turn") - 0.001:
				facing = -facing                               # 图的最后一帧已经朝着那边，这时候翻面接得上
				_next(WALK)
		WALK:
			_x += facing * float(look.book.walk) * dt          # 速度跟着图走，脚不滑
			if (_x - _off >= float(spec.to) and facing > 0) or (_x - _off <= float(spec.from) and facing < 0): _next(IDLE)

func _stand() -> void:
	position = Vector2(roundf(_x), roundf(float(ground_fn.call(_x))) + 1 - float(spec.get("lift", 0)))
