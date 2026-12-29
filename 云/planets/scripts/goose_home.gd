extends Node2D
## 领鹅。换地方的日子（world.json 里带 other_day 的那条），晌午、下午，没人要的鹅不在菜摊边上，自己站在鼓楼东头。她包里有菜，走到它跟前，它就跟着。
##   设计 → ../云/docs/砂岩星球/第三天以后.md 第 2 件。领到菜摊边上，卖菜的又有鹅可赖了：pickings.gd 本来就在他边上 160 以内找鹅，这里不用告诉它。
## 近处小跑，落远了赶两步。落下 LOSE 远，它站住、扭头、冲她叫。可以走回 BACK 内，也可以隔街回头站定，抖抖菜叫它追上来。
## 空手初遇它嘴里还叼着半片菜叶。拿着菜回头，它啄掉一角，整把菜还在，可以继续换面。
## 路上有两样会把它勾走：人家的菜筐、客栈边上一盆水。她贴得近（TIGHT 以内）它顾不上看；离得远，它就停下来啄 TEMPT 秒，走近或抖菜都能让它早点抬头。
## 不出字，也没有提示。领到了记在 memory.goose_day（睡过几觉），这一天读档、换时段它都在菜摊边上；隔天照旧。
## 不会卡住：它只在主街这一条缓坡上走，从鼓楼东头到菜铺梯脚，没有台阶。洞口上铺着板，脚底那条线是连着的（云/docs/砂岩星球/打通路/路.py 的线核过）。
##   她上了房、下了梯子、进了屋，它就在街上站着等。跑远了（GONE）它就不跟了，留在原地，拿着菜回来还能接着领。
## 鹅沿用原图，另排小跑、加速、啄、扭头（MORE）。手上和嘴里的菜叶由 tools/goose_greens.py 出图。main.gd 的 load_area() 里建，没有那条街的地图自己走掉。

const WHO := "sand_goose"
const DAY := "other_day"
const WHAT := "greens"
const KEY := "goose_day"
const BLOCK := "sand_ji_s3"
const LEFT := 7695.0                     # 这一块在镇上的横坐标。下面的横坐标都是镇上的
const STREET := [8206.0, 8812.0]          # 它最多走到哪。东头就是菜摊边上：离梯脚 17，离菜嫂 30
const HOME := 8780.0                     # 走到这儿它认得路了，自己跑过去
const NOTICE := 84.0                     # 拿着菜走到多近它看见
const STOP := 39.0                       # 跟到她身后多远停
const GO := 51.0                         # 她走开多远它才动，免得一步一停
const LOSE := 124.0
const BACK := 60.0
const GONE := 300.0
const TIGHT := 48.0
const TEMPT := 4.2
const TEMPT_MIN := 1.2                   # 刚低下头，叫不动
const CALL := 4.5                        # 站着等的时候，隔多久再叫一声
const TROT := 40.0                       # 小跑一秒走多远：格子跳着放，一格还是 0.1 秒，步子大一倍，脚不滑
const RECALL := 185.0                    # 回头招呼，仍然看得见鹅的距离
const LEAVES := preload("res://planets/art/newlook/领鹅菜叶.png")
const LURES := [{"x": 8336.0, "sound": "basket_rub"}, {"x": 8695.0, "sound": "slurp"}]      # 站在哪儿啄：菜筐二、水盆，嘴往前够 24
const BASIN := "res://planets/art/newlook/areas/sand_ji_s4/props/菜铺的水盆.png"
const BASIN_X := 8715.0                  # 水盆左边
const MORE := {
	"trot": {"frames": [9, 11, 13, 15], "loop": true},
	"chase": {"frames": [9, 11, 13, 15], "loop": true, "ms": 50},
	"pivot": {"frames": [17, 18, 19, 20], "loop": false, "ms": 60},
	"bite": {"frames": [5, 6, 8, 6, 5, 1, 1, 0], "loop": false},
	"peck": {"frames": [1, 6, 6, 5, 6, 6, 5, 6, 6, 1, 1, 1], "loop": true},
	"look_back": {"frames": [1, 2, 2, 2, 2, 1], "loop": false},
}

enum { WAIT, SEE, FOLLOW, TURN, LURE, SULK, SHOUT, LOST, RUN_HOME, HELLO, DONE, BITE }          # DONE 脸朝西：晌午菜嫂就站在它东边，别把喇叭嘴伸到她脸上

var area: Node2D
var main: Node
var him: Node2D
var _told := false                         # 街上的人正给它让着
var step := WAIT
var _t := 0.0
var _after := WAIT                       # 转完身接着做哪一步
var _anim := ""                          # 这会儿让它放哪个动作，空的 = 照它自己那一套
var _look_in := 0.0
var _met := {}                           # 这一趟哪几样已经勾过它了
var _which := 0
var _food: Node2D
var _offer := 0.0                         # 站定面朝鹅多久了
var _nibbled := false                     # 这一次回头，只啄一次
var _bite_back := FOLLOW

func _ready() -> void:
	area = get_parent() as Node2D
	main = area.main
	if main.eco == null or area.town == null or main.people.corner(BLOCK) == Vector2.INF:
		queue_free()
		return
	name = "领鹅"
	_food = Node2D.new()
	_food.z_index = int(area.chen_z) + 1
	_food.draw.connect(_draw_food)
	add_child(_food)
	if not ResourceLoader.exists(BASIN): return
	var tub := Sprite2D.new()
	tub.texture = load(BASIN)
	tub.centered = false
	var x: float = _org() + BASIN_X
	var mid: float = x + tub.texture.get_width() / 2.0
	tub.position = Vector2(x, roundf(area.floor_y(mid, main.people.corner(BLOCK).y + 582.0, 24.0)) + 1.0 - tub.texture.get_height()).round()
	tub.z_index = int(area.chen_z) - int(area.town.Z.player) + int(area.town.Z.out_folk) - 1
	add_child(tub)

func _exit_tree() -> void:
	_let()
	_tell(false)

## 告诉街上的路人它跑到哪儿了，站着的好让半步（crowd.gd）
func _tell(on: bool) -> void:
	if not on and not _told: return                          # pairs.gd 也写这个，没轮到我就别清
	_told = on
	for c: Node2D in area.crowds:
		c.goose = him.position if on else Vector2.INF
		if on: c.goose_way = float(him.facing)

# ---------------------------------------------------------------- 找它
func _alive() -> bool: return is_instance_valid(him) and not him.is_queued_for_deletion()

func _find() -> void:
	him = null
	for n: Variant in main.residents:      # 里头可能有刚收走的，先看活不活
		if is_instance_valid(n) and not n.is_queued_for_deletion() and str(n.spec.who) == WHO and str(n.spec.get("if", "")) == DAY: him = n
	if not _alive(): return
	for k: String in MORE: him.look.book.anims[k] = MORE[k]
	step = WAIT
	_anim = ""
	_met = {}
	_offer = 0.0
	_nibbled = false
	if int(main.memory.get(KEY, -1)) == int(main.memory.get("slept", 0)):      # 今天领回来过了
		him._x = _org() + STREET[1] + float(him._off)
		him.facing = -1
		step = DONE

# ---------------------------------------------------------------- 在哪
func _org() -> float: return float(main.people.corner(BLOCK).x) - LEFT
func _x() -> float: return float(him._x) - float(him._off) - _org()
func _her_x() -> float: return float(main.player.feet().x) - float(him._off) - _org()

## 她在它那条街上。跳起来、站在凳子上也算；上房、下梯子、进屋不算
func _on_street() -> bool:
	var f: Vector2 = main.player.feet()
	if area.town.indoors(f): return false
	return absf(f.y - float(him.ground_fn.call(clampf(f.x, _org() + STREET[0] + float(him._off), _org() + STREET[1] + 160.0 + float(him._off))))) < 44.0

func _has() -> bool: return int(main.eco.count(WHAT)) > 0

# ---------------------------------------------------------------- 一步一步
func _physics_process(dt: float) -> void:
	if _food == null: return
	_food.queue_redraw()
	_tell(_alive() and step in [FOLLOW, RUN_HOME])
	if main.air != null and float(main.air.hush) >= 0.6:
		_offer = 0.0
		_nibbled = false
		return
	if not _alive():
		_look_in -= dt
		if _look_in > 0.0: return
		_look_in = 0.1
		_find()
		if not _alive(): return
	if _anim != "":
		if him.led.is_empty(): him.lead(_anim, him.facing)
		elif str(him.led.anim) != _anim: return                    # 卖菜的正赖它呢（pickings.gd），等它叫完
	_t += dt
	var gap: float = _her_x() - _x()
	_show_greens(gap, dt)
	if _offer > 0.36 and step in [SULK, SHOUT, LOST]:
		_face(gap, FOLLOW)
	if _offer > 0.4 and not _nibbled and step in [FOLLOW, DONE] and absf(gap) <= 65.0 and him.led.get("anim", "") == _anim:
		_nibbled = true
		_bite_back = step
		_face(gap, BITE)
	match step:
		BITE:
			if _t >= him.look.length("bite"):
				if _bite_back == DONE: _face(-1.0, DONE)
				else: _do(FOLLOW)
		WAIT:
			if not main.busy and _has() and absf(gap) < NOTICE and _on_street(): _face(gap, SEE)
		SEE:
			if _t >= him.look.length("honk") or (_t > 0.25 and gap * him.facing < -10.0): _face(gap, FOLLOW)
		TURN:
			if _t >= him.look.length(_anim):
				him.facing = -him.facing                         # 图的最后一格已经朝着那边
				_do(_after)
		FOLLOW: _follow(gap, dt)
		LURE: _tempted(gap)
		SULK:
			if _t >= him.look.length("look_back"): _face(gap, SHOUT)
		SHOUT:
			if _t >= him.look.length("honk"): _go(LOST, "idle")
		LOST:
			if _off_trail(gap): return
			if _on_street() and absf(gap) < BACK: _face(gap, FOLLOW)
			elif _t >= CALL: _face(gap, SHOUT)
		RUN_HOME:
			if _walk(STREET[1], dt): _do(HELLO)
		HELLO:
			if _t >= him.look.length("honk"): _face(-1.0, DONE)

func _follow(gap: float, dt: float) -> void:
	if _off_trail(gap): return
	var x := _x()
	if x >= HOME: return _face(1.0, RUN_HOME)
	if absf(gap) > LOSE and _offer <= 0.36: return _go(SULK, "look_back")
	var moving := _anim in ["trot", "chase"]
	if not _on_street() or absf(gap) < (STOP if moving else GO): return _stay()
	if signf(gap) != float(him.facing): return _face(gap, FOLLOW)
	var to := clampf(_her_x() - signf(gap) * STOP, STREET[0], STREET[1])
	if absf(to - x) < 1.0: return _stay()
	var sprint := absf(gap) > (54.0 if _anim == "chase" else 68.0)
	var gait := "chase" if sprint else "trot"
	if _anim != gait: _go(FOLLOW, gait)
	_walk(to, dt)
	if him.facing < 0 or absf(gap) <= TIGHT: return
	for i in LURES.size():
		var at: float = LURES[i].x
		if _met.has(i) or x > at or _x() < at: continue
		_met[i] = true
		_which = i
		_go(LURE, "peck")
		main.people.law.sfx(str(LURES[i].sound))

func _tempted(gap: float) -> void:
	if _t < TEMPT and not (_t >= TEMPT_MIN and absf(gap) < TIGHT and _on_street()) and not (_t >= 0.6 and _offer > 0.36): return
	_face(gap, FOLLOW)

## 菜没了、人跑没影了：不跟了，站在原地做它自己的事
func _off_trail(gap: float) -> bool:
	if _has() and absf(gap) <= GONE: return false
	step = WAIT
	_met = {}
	_let()
	return true

## 只借空闲的手。走起来、躲灯、端面、跨进门，立刻还给原来的动作。
func _show_greens(gap: float, dt: float) -> void:
	var p: CharacterBody2D = main.player
	var free: bool = not (main.busy or p.brim or p.duck or p.hands or p.carried or p.locked or p.frozen or p.stun > 0.0)
	var reach := 65.0 if step == DONE else NOTICE if step == WAIT else RECALL
	var close: bool = absf(gap) <= reach and gap * p.facing <= -28.0
	var still: bool = p.state == "ground" and absf(p.velocity.x) < 2.0
	if not close or not free or not still or step in [RUN_HOME, HELLO] or p.look.disguised() or not _has() or not _on_street() or not p.look.has_method("carrying"):
		_offer = 0.0
		_nibbled = false
		return
	_offer += dt
	if _offer < 0.2 or _offer > 1.8 and _nibbled and step != BITE: return
	if _offer < 0.36: p.look.carrying("hold")
	else: p.look.carrying("give", _offer - 0.36)
	if _offer - dt < 0.36: main.people.law.sfx("basket_rub", 1.0, -6.0)

func _draw_food() -> void:
	if not _alive() or main.busy or main.air != null and main.air.hush >= 0.6: return
	if _offer >= 0.2 and (_offer <= 1.8 or not _nibbled or step == BITE):
		var hand: Vector2 = main.player.look.bowl_at()
		if hand.is_finite():
			var frame := int(_offer * 8) % 2 if _offer < 0.95 else 0
			_leaf(to_local(hand), frame, 1)
	# 嘴的位置照 sand_goose 的原图。她还没菜时，鹅嘴里的叶子和她要找的是同一种。
	var f: int = him.look.frame
	if step == LURE:
		if _which == 0 and f == 6:
			_leaf(him.position + Vector2(30, -18), 2, 1)
		elif _which == 1:
			# 喙点到水面两次，一长一短。水花从盆口出发又落回盆里。
			var t := fposmod(_t, him.look.length("peck"))
			var u := (t - (0.55 if t > 0.5 else 0.15)) / 0.33
			if u >= 0 and u <= 1:
				for i in 3:
					var rise: float = 4.0 * u * (1.0 - u) * [4, 8, 5][i]
					var at := him.position + Vector2(31 + (i * 5 - 3) * u, -17 - rise)
					_food.draw_rect(Rect2(at.round(), Vector2(1, 2)), Color("fff1b8"))
		return
	var snack := step == BITE or step == WAIT and absf(_her_x() - _x()) < RECALL and not _has()
	if not snack or f not in [0, 1, 5, 6, 7, 8]: return
	var beak := Vector2(17, -27) if f == 0 else Vector2(18, -29) if f in [1, 5] else Vector2(30, -18)
	var torn := step == BITE and _t >= 0.42 or step == WAIT
	if step == BITE and (_t < 0.16 or _t > 0.7): return
	_leaf(him.position + Vector2(beak.x * him.facing, beak.y), 3 if torn else 2, him.facing)

func _leaf(at: Vector2, frame: int, face: int) -> void:
	var root := Vector2(7, 12) if frame < 2 else Vector2(1, 11)
	_food.draw_set_transform(at.round(), 0.0, Vector2(face, 1))
	_food.draw_texture_rect_region(LEAVES, Rect2(-root, Vector2(16, 16)), Rect2(frame * 16, 0, 16, 16))
	_food.draw_set_transform(Vector2.ZERO)

func _stay() -> void:
	if _anim != "idle": _go(FOLLOW, "idle")

func _go(s: int, anim: String) -> void:
	step = s
	_t = 0.0
	_anim = anim
	him.lead(anim, him.facing)

func _do(s: int) -> void:
	if s == BITE:
		_go(s, "bite")
		main.people.law.sfx("basket_rub", 1.25, -3.0)
		return
	if s == DONE:
		step = DONE
		return _let()
	_go(s, {SEE: "honk", SHOUT: "honk", HELLO: "honk", RUN_HOME: "trot"}.get(s, "idle"))
	if _anim != "honk": return
	main.people.law.sfx("goose_honk")
	if s != HELLO: return
	main.memory[KEY] = int(main.memory.get("slept", 0))
	main.save_soon()
	if main.people.law.pickings != null: main.people.law.pickings.greet("greens_seller")      # 他抬头看一眼

## 先转过去朝着那边，再做 s。已经朝着就直接做
func _face(way: float, s: int) -> void:
	_after = s
	if way == 0.0 or signf(way) == float(him.facing): _do(s)
	else: _go(TURN, "pivot" if s in [FOLLOW, BITE] else "turn")

func _walk(x: float, dt: float) -> bool:
	var pace := TROT * 2.0 if _anim == "chase" else TROT
	him._x = move_toward(_x(), x, pace * dt) + _org() + float(him._off)
	return absf(_x() - x) < 0.5

func _let() -> void:
	_anim = ""
	if _alive():
		him.led = {}
		him._next(him.IDLE)
