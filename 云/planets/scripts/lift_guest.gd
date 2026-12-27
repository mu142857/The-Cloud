extends Node
## 坐吊篮的人。头一回清掉大喝水的以后，隔天早上码头上站着一位（data/world.json 里那条，谁都行）：
##   筐上来 → 她把粮拎出来、把菜放进去 → 主角离得远，她就跳进筐里跟着下去；主角到了板头，她退两步让开，等下一趟。
##   到了底下，主角在跟前等着的，她先跳出来让开；没人等，她坐着不动，下一趟再上来。
## 她占着筐的时候主角照样跳得进去：不拦。人还是 people.gd 管的那一个，这里只管她站哪、脚离地多高。人下场了就从头来。
## lift.gd 建，数 → data/lift.json 里那一处的 guest，坐标是 lift 自己的。

enum { DOCK, WORK, HOP_IN, RIDE, HOP_OUT, LOW }

var lift: Node2D
var q: Dictionary
var step: int = DOCK
var t: float = 0.0
var _her: Node2D = null
var _from: Vector2 = Vector2.ZERO
var _done: bool = false                 # 这一趟的货搬过了
var _was: int = -1                      # 筐上一步停在哪头，-1 = 在路上
var _z: int = 0
var _turn: float = 0.0                  # 正掉头，掉了几秒
var _sack: Sprite2D = null              # 她拎出来搁在板上的那袋粮

func _ready() -> void:
	process_physics_priority = 6        # 筐和居民都算完了再摆她

## 她自己的 _stand() 踩着地；这里直接写位置
func _find() -> void:
	if is_instance_valid(_her) and not _her.is_queued_for_deletion(): return
	_her = null
	for n in lift.main.residents:       # 不写类型：里头可能有刚收走的
		if not is_instance_valid(n) or n.is_queued_for_deletion() or str(n.spec.who) != str(q.who): continue
		if n.position.distance_to(lift.position + _v(q.home)) > 200.0: continue
		_her = n
		_z = n.z_index
		_go(DOCK)
		n._x = lift.position.x + float(q.home[0])          # 坐到半路下场的，回来还站在码头上
		n.led = {}
		return

static func _v(a: Array) -> Vector2:
	return Vector2(a[0], a[1])

func _swap_at() -> float:
	return float(_her.look.book.pluck) * 0.1 if _her.look.book.has("pluck") and _her.look.book.anims.has(str(q.act)) else float(q.swap)

## 袋子搁在她脚边，她在场就一直在
func _put_down() -> void:
	var path: String = "res://planets/art/patrol/%s/粮袋.png" % q.who
	if _sack != null or not ResourceLoader.exists(path): return
	_sack = Sprite2D.new()
	_sack.texture = load(path)
	_sack.centered = false
	_sack.position = Vector2(float(q.home[0]) - 30.0, float(q.home[1]) + 1.0 - _sack.texture.get_height())
	_sack.z_index = -1
	lift.add_child(_sack)

func _go(to: int) -> void:
	_turn = 0.0
	step = to
	t = 0.0

## 主角在这一头跟前
func _wants(low: bool) -> bool:
	var f: Vector2 = lift.player.feet() - lift.position
	return absf(f.x - float(lift.spot.x)) < float(q.far) and absf(f.y - (float(lift.spot.floor) + (lift.long if low else 0.0))) < 90.0

func _seat() -> Vector2:
	return Vector2(lift.mid_drawn() + float(q.seat), lift.floor_y_drawn() + lift._skew(float(q.seat)))

func _physics_process(dt: float) -> void:
	_find()
	if _her == null:
		lift.guest = 0.0
		_was = -1
		if _sack != null:
			_sack.queue_free()
			_sack = null
		return
	t += dt
	var at: int = lift.side if lift.wait > 0.0 and lift.v == 0.0 else -1
	if at != _was:
		_was = at
		_done = false
	match step:
		DOCK:
			var ready_: bool = _step_to(float(q.back) if _wants(false) else float(q.home[0]), dt)
			if ready_ and not _wants(false) and at == 0 and not lift.inside() and lift.wait > float(q.work): _go(WORK)
		WORK:
			if t - dt <= 0.0: _act(str(q.act))
			if not _done and t >= _swap_at() and lift.cargo == 0:
				_done = true
				lift.cargo = 1
				lift.crushed = 0
				lift._jolt(20.0)
				lift._say("绷紧", 0.4)
			if t >= float(q.work):
				_put_down()
				_her.led = {}
				if at == 0 and lift.wait > float(q.hop) and not _wants(false) and not lift.inside(): _hop(HOP_IN)
				else: _go(DOCK)
		HOP_IN:
			_fly(_from, _seat())
			if t >= float(q.hop):
				_go(RIDE)
				lift.guest = 1.0
				lift.bv += float(q.land)
				lift.xv += 5.0
				lift._say("砸进筐", 0.5)
		RIDE:
			_her.position = lift.position + _seat()
			if at == 0 and (t > 2.0 or _wants(false)): _hop(HOP_OUT)
			elif at == 1 and _wants(true): _hop(HOP_OUT)
		HOP_OUT:
			var to: Vector2 = Vector2(float(q.home[0]), float(lift.spot.floor)) if _from.y < float(lift.spot.floor) + lift.long / 2.0 else Vector2(float(q.low), float(lift.spot.floor) + lift.long)
			_fly(_from, to)
			if t >= float(q.hop):
				_her.position = lift.position + to
				if to.y > float(lift.spot.floor) + 1.0: _go(LOW)
				else:
					_her._x = _her.position.x
					_her.led = {}
					_go(DOCK)
		LOW:                                                   # 在底下站着等：主角坐走了，或者走开了，她再上来
			_her.position = lift.position + Vector2(float(q.low), float(lift.spot.floor) + lift.long)
			if t - dt <= 0.0: _her.lead("idle", _her.facing)
			_face(-1, dt)                    # 菜换成粮，没有动作：接筐那段手里拿的是粮袋
			if not _done and t >= _swap_at() and at == 1 and not lift.inside() and lift.cargo == 1:
				_done = true
				lift.cargo = 0
				lift.crushed = 0
				lift._jolt(20.0)
				lift._say("绷紧", 0.4)
			if t > float(q.work) and at == 1 and lift.wait > float(q.hop) and not _wants(true) and not lift.inside(): _hop(HOP_IN)
	if step == DOCK or step == WORK or step == LOW: _her.z_index = _z
	else: _her.z_index = int(lift.z_index)                      # 筐后壁和筐前帮中间
	if step != RIDE and step != HOP_OUT: lift.guest = 0.0

## 在码头板上走两步。主角来了就退到绞盘边上，把板头让出来；走到了返回 true
func _step_to(x: float, dt: float) -> bool:
	if (_her.ducking() or _her._still) and not _her.midstep(): return false      # 飞碟来了：脚并上了就缩在这儿
	var left: float = lift.position.x + x - _her._x
	if absf(left) < 1.0:
		if not _face(1, dt): return false
		_her.led = {}
		return true
	var way: int = 1 if left > 0.0 else -1
	if not _face(way, dt): return false
	_her.march(lift.position.x + x - float(_her._off), "walk", float(_her.look.book.get("walk", 16.0)), dt)
	return false

## 掉头：她没有转身的图，站定停三格，翻过来，再停两格。已经朝着那边、停够了返回 true
func _face(way: int, dt: float) -> bool:
	if _her.facing == way and _turn <= 0.0: return true
	if _turn <= 0.0: _her.lead("idle", _her.facing)
	_turn += dt
	if _turn >= 0.3 and _her.facing != way: _her.lead("idle", way)
	if _turn < 0.5: return false
	_turn = 0.0
	return true

func _act(anim: String) -> void:
	_her.lead(anim if _her.look.book.anims.has(anim) else "idle", -1 if step == LOW else 1)

func _hop(to: int) -> void:
	_from = _her.position - lift.position
	var low: bool = _from.y > float(lift.spot.floor) + lift.long / 2.0
	_her.lead("idle", 1 if (to == HOP_IN) != low else -1)          # 上头筐在她东边，底下在她西边
	if to == HOP_OUT:
		lift.guest = 0.0
		lift.bv -= float(q.land)
	_go(to)

## 一跳：过得了筐沿
func _fly(a: Vector2, b: Vector2) -> void:
	var k: float = clampf(t / float(q.hop), 0.0, 1.0)
	_her.position = lift.position + (a.lerp(b, k) - Vector2(0.0, float(q.high) * 4.0 * k * (1.0 - k))).round()
