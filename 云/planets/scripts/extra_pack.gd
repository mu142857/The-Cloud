extends Node2D
## 数哥多数出一包。拿过大个的干粮，隔天晌午数哥站在粮水铺外头数（world.json 里带 count_day 的那条）。她把一包干粮放在他脚边：
##   他探头看见，从头再数一遍，走过去弯腰抱起来，抱进铺子，空着手出来，走回原处接着数。设计 → ../云/docs/砂岩星球/第三天以后.md 第 1 件。
## 她包里有干粮、从他跟前走过，他手搭帽檐往她这边探一下，走开了再来才有下一回。不出字，也没有提示。
## 弯腰抱起来的那一下就全记好了：地上那包没了，大个那儿多一包，robbed_dage 收掉，马上存。后头都是演的，走开了、换了时段、读了档也不丢。
##   robbed_dage 收掉以后：大个不再回头看（grain_shop.gd 每帧读它）；第五天数哥不来了（day.gd 的「隔天」要它才立 count_day）；再偷一回，又照头一回的来。
##   这天剩下的时候 count_day 不动：他还站在门外，罐口那句「数出来多了一包」还听得到。这天读档，他就回坯棚了，本来也没他的事了。
##   老存档不用管：偷过的，opened 里有 robbed_dage，照旧；还了就从里头去掉，和没偷过一样。
## 只用现成的动作：notice、watch、turn、walk、grab。main.gd 的 load_area() 里建，没有粮水铺的地图自己走掉。

const WHO := "数哥"
const DAY := "count_day"
const FLAG := "robbed_dage"
const OWNER := "dage"
const WHAT := "ration"
const HOUSE := "sand_huaishu/liang"
const PIC := "res://planets/art/items/ration.png"
const NEAR := 64.0                       # 放在他多近，他看得见。coat.gd 放东西最远离脚 58
const ARM := 26.0                        # 弯腰的时候手在脚前多远
const LOOK := 1.0                        # 发现了，探头看多久
const COUNTING := 1.8                    # 掰着指头从头再数一遍，多久（idle 就是掰指头）
const HUG := 0.2                         # grab 第几秒手碰到地上的东西
const LIFT := 0.3                        # 从地上到怀里要多久
const HANDS := Vector2(17, -26)          # 抱着走，东西的底在哪，从脚底算，朝右
const STEP_IN := 12.0                    # 离门这么近开始往里走，走到门口人就没了
const INSIDE := 4.0                      # 在铺子里待多久
const PEEK := [46.0, 90.0]               # 她带着干粮走到多近他探一下；走开多远下一回才算
const PEEK_FOR := 1.4

enum { WAIT, SEE, COUNT, TURN, GO, HUG_IT, CARRY, IN, BACK }
const ANIM := {SEE: "notice", COUNT: "idle", TURN: "turn", GO: "walk", HUG_IT: "grab", CARRY: "walk", IN: "idle", BACK: "walk"}

var area: Node2D
var main: Node
var him: Node2D                          # 数哥，不在场是空的
var step := WAIT
var _t := 0.0
var _after := WAIT                       # 转完身接着做哪一步
var _look_in := 0.0
var _what := {}                          # 地上那一包，memory.laid 里的那条
var _at := Vector2.ZERO                  # 它在哪，世界坐标
var _got := false                        # 抱起来了
var _peeked := false                     # 这一回探过头了
var _peek := -1.0
var _pack: Sprite2D                      # 他怀里的，挂在他身上，跟着他淡、跟着他没

func _ready() -> void:
	area = get_parent() as Node2D
	main = area.main
	if main.eco == null or area.town == null or not area.town.houses.has(HOUSE) or not ResourceLoader.exists(PIC):
		queue_free()
		return
	name = "数哥的一包"

func _exit_tree() -> void:
	_let()

# ---------------------------------------------------------------- 找人、找东西
func _alive() -> bool: return is_instance_valid(him) and not him.is_queued_for_deletion()

func _find() -> void:
	if _alive(): return
	him = null
	step = WAIT
	_peek = -1.0
	for n: Variant in main.residents:      # 里头可能有刚收走的，先看活不活
		if is_instance_valid(n) and not n.is_queued_for_deletion() and str(n.spec.get("name", "")) == WHO and str(n.spec.get("if", "")) == DAY: him = n
	if _alive(): him._x = _home()            # 走到半路下的场：回来还站在原处

## 他平时站哪。绕圈时整个人会被挪一圈，记在 _off 里
func _home() -> float: return float(him.spec.at) + float(him._off)
func _door() -> float: return float(area.town.houses[HOUSE].doors[0].x)

func _laid() -> Array: return main.memory.get("laid", [])

## 他脚边街上那包干粮。最近的那一包，没有是空的
func _spot() -> Dictionary:
	var best := {}
	for q: Dictionary in _laid():
		if str(q.get("id", "")) != WHAT or q.get("in", false): continue
		var d: Vector2 = _where(q) - him.position
		if absf(d.x) <= NEAR and absf(d.y) <= 12.0 and (best.is_empty() or absf(d.x) < absf(_where(best).x - him.position.x)): best = q
	return best

func _where(q: Dictionary) -> Vector2: return area.book.home_at + Vector2(float(q.at[0]), float(q.at[1]))

func _hushed() -> bool: return main.air != null and float(main.air.hush) >= 0.6

# ---------------------------------------------------------------- 一步一步
func _physics_process(dt: float) -> void:
	if _hushed(): return                    # 飞碟在头顶：谁都不动
	if not _alive():
		_look_in -= dt
		if _look_in > 0.0: return
		_look_in = 0.5
		_find()
		if not _alive(): return
	if him.ducking(): return                # 飞碟刚走，他还没直起腰
	_t += dt
	match step:
		WAIT: _waiting(dt)
		SEE:
			if _t >= LOOK: _go(COUNT)
		COUNT:
			if _t < COUNTING: return
			if not _laid().has(_what): return _done()          # 她又捡走了
			_go(GO if absf(_at.x - him._x) > ARM + 8.0 else HUG_IT)      # 早就朝着它了；够得着就不用走
		TURN:
			if _t >= him.look.length("turn"):
				him.facing = -him.facing                         # 图的最后一格已经朝着那边
				if _after == WAIT: _done()
				else: _go(_after)
		GO:
			if _walk(_at.x - him.facing * ARM, dt): _go(HUG_IT)
		HUG_IT: _hug()
		CARRY:
			var on: bool = not _walk(_door(), dt)
			him.modulate.a = smoothstep(0.0, STEP_IN, absf(him._x - _door()))      # 走进门里，不是一下没了
			if not on:
				main.people.law.sfx("pat")
				_put_down()
				_go(IN)
		IN:
			if _t < INSIDE: return
			him.facing = signi(int(_home() - _door()))            # 人在屋里，看不见他转身
			_go(BACK)
		BACK:
			var there: bool = _walk(_home(), dt)
			him.modulate.a = smoothstep(0.0, STEP_IN, absf(him._x - _door()))
			if there: _done()

func _waiting(dt: float) -> void:
	if _peek >= 0.0:
		_peek += dt
		if _peek >= PEEK_FOR:
			_peek = -1.0
			_let()
	if not main.flag(FLAG): return
	if not main.player.hands:                 # 大衣合上了再说：她可能还要挪一挪
		_what = _spot()
		if not _what.is_empty():
			_peek = -1.0
			_at = _where(_what)
			return _face(_side(), SEE)
	var d: Vector2 = main.player.feet() - him.position
	if absf(d.x) > PEEK[1] or absf(d.y) > 40.0: _peeked = false
	elif not _peeked and absf(d.x) < PEEK[0] and absf(d.y) < 12.0 and d.x * him.facing > 0.0 and main.eco.count(WHAT) > 0 and not main.player.look.disguised() and not area.town.indoors(main.player.feet()):
		_peeked = true
		_peek = 0.0
		him.lead("notice", him.facing)

## 那包在他哪一边
func _side() -> int: return 1 if _at.x >= him._x else -1

func _go(s: int) -> void:
	step = s
	_t = 0.0
	if s == HUG_IT: _got = false
	him.lead(ANIM[s], him.facing)

## 先转过去朝着 face，再做 s。已经朝着就直接做
func _face(face: int, s: int) -> void:
	_after = s
	_go(s if face == him.facing else TURN)

func _walk(x: float, dt: float) -> bool:
	him._x = move_toward(him._x, x, float(him.look.book.walk) * dt)      # 快慢跟着图走，脚不滑
	return absf(him._x - x) < 0.5

func _hug() -> void:
	if not _got and _t >= HUG:
		if not _laid().has(_what): return _done()
		_got = true
		_give_back()
		_pack = Sprite2D.new()
		_pack.texture = load(PIC)
		_pack.offset = Vector2(0, -_pack.texture.get_height() / 2.0)
		him.add_child(_pack)
		main.people.law.sfx("pickup")
	if _got:
		var from: Vector2 = _at - him.position
		_pack.position = from.lerp(Vector2(HANDS.x * him.facing, HANDS.y), smoothstep(0.0, 1.0, (_t - HUG) / LIFT)).round()
	if _t >= maxf(him.look.length("grab"), HUG + LIFT):
		_face(1 if _door() > him._x else -1, CARRY)

## 还了：地上的、大个那儿的、记着的，一起改，一起存
func _give_back() -> void:
	var eco: RefCounted = main.eco
	var left := _laid().duplicate()
	left.erase(_what)                       # 只去掉一条
	main.memory["laid"] = left
	eco._do(func() -> void: eco._add(eco.has(OWNER).stock, WHAT, 1), {})
	main.memory.opened.erase(FLAG)
	main.set_flag(FLAG, false)
	var shop: Node = area.get_node_or_null("粮水铺")
	if shop != null:                         # 他还没发现少的那包，也不用发现了
		shop._short = false
		if is_instance_valid(shop._guard): shop._guard.short = false
	main.save_game()

func _put_down() -> void:
	if is_instance_valid(_pack): _pack.queue_free()
	_pack = null

func _process(_dt: float) -> void:
	if is_instance_valid(_pack) and step in [TURN, CARRY] and _alive():      # 转身那几格，东西跟着从一边换到另一边
		var side: float = him.facing * (1.0 - 2.0 * clampf(_t / him.look.length("turn"), 0.0, 1.0) if step == TURN else 1.0)
		_pack.position = Vector2(HANDS.x * side, HANDS.y).round()

func _let() -> void:
	if _alive():
		him.led = {}
		him._next(him.IDLE)

## 完了：走回原处，转回原来那边，接着数他的
func _done() -> void:
	_put_down()
	_what = {}
	_peeked = true
	him.modulate.a = 1.0
	var way: float = _home() - him._x
	if absf(way) >= 0.5: return _face(1 if way > 0.0 else -1, BACK)      # 她又捡走了，他半路上，也走回去
	him._x = _home()
	var face := int(him.spec.get("facing", 1))
	if him.facing != face: return _face(face, WAIT)
	step = WAIT
	_let()
