extends Node2D
## 赶集路的飞碟怎么清。law.gd 建，挂在区域底下，坐标是镇坐标。数 → data/tether.json，图 → art/newlook/tether/（件.json 写哪一点对哪一点）。图没齐就不建，路照旧是通的（牛可以晚点到，没有就先不画）。
##
## 灯底下动的东西它都钩，钩住就不松。钩着拴死的东西，提不走，自己被扯下来。
##   线索：沟西头拴着一头牛。飞碟每趟路过都去钩它，提不动，机身一歪，松开。
##   板桥东头的活板给它尾巴上的缆绳吊着，立在那儿，桥上、沟里两条路都堵住。缆绳绕过杆顶的轮子，它飞远了绷直，飞近了耷拉下来，板子跟着歪一点，横木抵着，倒不下来。
##   桥上放着一只布包，绳子一头搭在桥桩上，一头从板缝垂到桥底下。
##   在桥桩上按住 E 把绳子绕紧；躲到桥底下按住 E 拽，灯正照着布包的时候布包一动，它就下来钩。
##   她还没动过布包的时候，飞碟头两回经过，带起的风把布包掀得一歪，它马上放下钩子往下探，布包不动了，又收回去。她在桥上就不演。
##   绳子没绕紧：布包一提，桩子上那几圈先勒紧，再一圈一圈滑脱，连布包带绳子一起提上去，看一眼不是她，扔回来。
##   扔回来以后绳子就摊在桥板上，桩子光着，等她重新绕。
##   绕紧了：绳子绷直，它使劲提三下，灯一闪一闪，栽进沟里。缆绳松了，横木震开，板子落下来，磕一下、弹一下、平了。记 gj_drone_down：它再也不来，板子就是路，残骸留着。
## 上过一回当（提上去看过、扔回来过），布包再动它就不扑了：停下来眯着眼盯着。盯着的时候一动，它认定是假的，走了，这一趟不再理。
##   牛一甩头，它扭头去看牛，这一会儿扯一下，它回头看见布包挪了窝，马上来钩。一共扭两回头。连着两趟都动早了，第三趟它急了，和头一回一样见动就扑。设计 → ../云/docs/砂岩星球/做法_第二回不一样.md
## 她在桥底下，灯照不到，它下来也碰不着她。桥底下矮，她一路弯着腰，蹲着拽。
## 跳起来脑门碰到立着的板子，或者走过去顶着它半秒（按着不放只算一回）：板子晃两下、缆绳绷响，飞碟觉得尾巴给扯了一下，回头看一眼。

const DATA := "res://planets/data/tether.json"
const KIT := "res://planets/art/newlook/tether/"
const NEED := ["活板", "横木", "杆", "缆绳", "桥桩", "布包", "残骸_后", "残骸_前", "绳子", "扬土", "机身_斜", "眼皮_斜"]
const FALLS := [[0.12, 1], [0.24, 2], [0.4, 3], [0.52, 4], [0.64, 3]]      # 砸下来以后第几秒，活板换第几格：歪、半倒、磕平、西头弹起、平
const BITE := 1.1                      # 从它看见布包，到钩子咬住
const HEFT := 0.35                     # 刚提起来先往下一沉，几秒
const HAUL := 1.9                      # 绷直以后撑几秒
const DROP := 0.55                     # 栽下来几秒
const PEEK := 1.0                      # 没拴住：提上去看几秒
const COILS := [0.5, 0.72, 0.94]       # 没拴住：提起来第几秒松一圈、再松一圈、整根滑脱
const UP := 1.35                       # 没拴住：几秒提到顶
const NIP := 16.0                      # 勒紧的时候布包离桥几像素
const WHIFFS := 2                      # 头几回经过演「掀一下、探一下」
const GUST := 58.0                     # 灯心离布包这么近，风到了
const FLAP := 0.32                     # 隔多久再掀一下
const SNIFF := [0.12, 0.62, 1.3, 1.95] # 掀起来以后第几秒：钩子开始放、放到头、开始收、收完
const BONK := [[0.08, 0.2], [0.34, 0.42]]      # 脑门碰上去以后哪几段工夫板子换成另一格：歪过来、弹回去
const TURN := 0.15                     # 缆绳扯到飞碟尾巴，晚几秒
const GLANCE := 1.3                    # 它回头看几秒
const PUFF := 0.08                     # 落地前几秒先扬土，盖住机身换成残骸那一格
const HAND := 0.75                     # 蹲下去、触手摸到绳头，几秒。摸到了才扯得动
const AWAY := [[2.0, 3.2], [4.6, 5.8]]  # 盯着布包的时候，哪几段工夫扭头去看牛（从它看见布包动算起）
const BORED := 6.6                     # 都没动：没意思，走了
const OX_FIRST := 0.25                 # 牛先甩头，隔这么久它才扭过去
const EASY := 0.25                     # 刚回头那一下还算
const SETTLE := 0.7                    # 刚停下来，还没盯住，动了不算
const HUFF := 0.7                      # 哼一声，几秒走
const PATIENT := 2                     # 连着哼走几趟，下一趟就急了，见动就扑
const AGAIN := 175.0                   # 没拴紧给它提走了：飞出去这么远又掉头回来看，不用等它巡完一整趟。再近的话她还没躲回桥底下
const SOON := 110.0                    # 动早了它哼走的：她本来就躲在桥底下，近一点就掉头
const STOOP := 0.4                     # 盯着的时候放低几成
const TAUT := 30.0                     # 绕紧了，布包最多提这么高

var law: Node
var main: Node
var area: Node2D
var spec: Dictionary
var kit: Dictionary
var home: Vector2 = Vector2.ZERO
var gone: bool = false
var tied: bool = false

var _drone: Node2D
var _pics: Dictionary = {}
var _wall: StaticBody2D
var _press: float = 0.0                # 走着顶住板子几秒了
var _miss: float = 0.0                 # 这会儿没碰着它几秒了
var _pressed: bool = false             # 这一回顶过了，松手才能再来
var _tie_key: Dictionary = {}
var _pull_key: Dictionary = {}
var _tie_t: float = -1.0               # 正绕着绳子，几秒了
var _yank_t: float = -1.0              # 正拽着，离上一下几秒
var _bag: Vector2 = Vector2.ZERO       # 布包底下正中
var _bag_v: float = 0.0
var _shook: float = 9.0                # 布包被扯了一下，过去几秒
var _slip: bool = false                # 绳子从桩上滑下来了，布包还没落回桥上（jar_show.gd 也问）
var _loose: bool = false               # 桩子光着：绳子吊着，或者摊在桥板上，重新绕了才算回去
var _slid: float = 9.0                 # 滑脱过去几秒，绳头甩下来那一下
var _coil: float = -1.0                # 桩子上的绳子正吃着劲，几秒了，没有是 -1
var _whiff: float = -1.0               # 风掀了布包，过去几秒，没在演是 -1
var _whiffs: int = 0                   # 演过几回了
var _whiff_way: int = 0                # 往哪边掀的：-1 西 1 东；0 = 她在底下扯的
var _pulled: bool = false              # 她扯过布包了
var _was: float = 0.0                  # 上一帧 fly 到第几秒
var _hung: bool = false                # 布包在钩子上
var _from: Vector2 = Vector2.ZERO      # 栽下来的时候从哪开始
var _crash: float = 9.0                # 砸下来过去几秒
var _thud: float = 9.0                 # 桥被扯了一下，过去几秒
var _ox: float = 0.0                   # 牛被提着几成
var _ox_t: float = 9.0                 # 松开以后几秒
var _clock: float = 0.0
var _bonk: float = 9.0                 # 脑门碰了板子，过去几秒
var _fooled: bool = false              # 上过当了
var _look: float = -1.0                # 盯着布包几秒了，没在盯是 -1
var _huffs: int = 0                    # 连着哼走几趟了
var _huff: float = -1.0                # 哼了几秒
var _snub: bool = false                # 这一趟不理布包了，飞远了才忘
var _owed: float = 0.0                 # 刚才没成，它飞出去这么远还要掉头回来一次；0 = 没有
var _rock: Vector2 = Vector2.ZERO        # 布包给碰了、扯了以后来回晃：歪几像素，多快
var _side: float = 0.0                 # 她上一帧在布包哪一边，走过去蹭一下
var _vain: float = 9.0                 # 拽了、它没看见，过去几秒
var _vains: int = 0
var _bit: float = 0.0                  # 盯着看了几秒才来钩的，后头的时刻从这儿数
var _aloft: bool = false               # 这一跳已经碰过了
var _puff: float = 99.0                # 扬土放到第几秒
var _open: bool = false                # 板子平着，不拦人
var _back: Node2D
var _front: Node2D

func build(l: Node) -> bool:
	law = l
	main = l.main
	area = main.area
	home = area.book.home_at
	position = home
	name = "Tether"
	for n: String in NEED:
		if not ResourceLoader.exists(KIT + n + ".png"): return false
		_pics[n] = load(KIT + n + ".png")
	spec = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	kit = JSON.parse_string(FileAccess.get_file_as_string(KIT + "件.json"))
	if ResourceLoader.exists(KIT + "桥桩_空.png"): _pics["桥桩_空"] = load(KIT + "桥桩_空.png")
	if ResourceLoader.exists(KIT + "牛.png") and FileAccess.file_exists(KIT + "牛.json"):
		_pics["牛"] = load(KIT + "牛.png")
		kit["牛"] = JSON.parse_string(FileAccess.get_file_as_string(KIT + "牛.json"))
	gone = main.flag(str(spec.flag))
	_bag = area.v(spec.bag)
	process_physics_priority = 13                                    # 等飞碟走完这一帧
	process_priority = 91                                            # 比飞碟画图早一点
	_back = _canvas(area.chen_z - 1, _draw_back)
	_front = _canvas(area.chen_z + 2, _draw_front)
	_open = gone or not spec.has("wall")                              # 先从背后清了大秤也一样要清它：读档总是从飞船那头开始，不会关在东边
	if gone: return true
	if not _open: _shut()
	_tie_key = _key("绕紧绳子", area.v(spec.post), "tie")
	_pull_key = _key("拽绳子", area.v(spec.pull), "pull")
	return true

func _canvas(z: int, fn: Callable) -> Node2D:
	var n: Node2D = Node2D.new()
	n.z_index = z
	n.draw.connect(fn)
	add_child(n)
	return n

func _shut() -> void:
	var w: Array = spec.wall
	_wall = StaticBody2D.new()
	_wall.collision_layer = 2
	_wall.collision_mask = 0
	var box: RectangleShape2D = RectangleShape2D.new()
	box.size = Vector2(float(w[2]) - float(w[0]), float(w[3]) - float(w[1]))
	var cs: CollisionShape2D = CollisionShape2D.new()
	cs.shape = box
	cs.position = Vector2(float(w[0]) + float(w[2]), float(w[1]) + float(w[3])) / 2.0
	_wall.add_child(cs)
	add_child(_wall)

func _exit_tree() -> void:
	for a: Dictionary in [_tie_key, _pull_key]: area.actions.erase(a)

# ================================================================ 按键
func _key(kind: String, at: Vector2, run_: String) -> Dictionary:
	return {"at": "", "pos": home + at, "flag": str(spec.flag), "kind": kind, "other": Vector2(INF, INF), "run": run_, "pic": {}, "pic_at": Vector2.ZERO, "by": self}

func _show_key(a: Dictionary, on: bool) -> void:
	if a.is_empty() or on == area.actions.has(a): return
	if on: area.actions.append(a)
	else: area.actions.erase(a)

# 赶集路东头。只显示眼下能做的那一步，桥下和桥面不能共用一个距离判断。
func bridge_hint() -> String:
	if gone or not is_instance_valid(_drone) or main.busy: return ""
	var p: CharacterBody2D = main.player
	var f: Vector2 = p.feet()-home
	if p.carried or f.x<spec.bag[0]-110 or f.x>spec.board[0]+8 or absf(f.y-spec.bag[1])>58: return ""
	if _look>=0.0:
		if _huff>=0.0: return "bridge_wait"
		for span: Array in AWAY:
			if _look>=span[0] and _look<span[1]: return "bridge_now"
		return "bridge_ox"
	if _busy(): return "bridge_hook" if tied else "bridge_slip"
	if p.locked: return "bridge_hide"
	var below := f.y>float(spec.bag[1])+20.0
	if not tied:
		if below: return "bridge_return"
		if _tie_t>=0.0: return "bridge_hold"
		if main._act_here()==_tie_key: return "bridge_post"
		return "bridge_left" if f.x>spec.post[0] else "bridge_right"
	if below:
		if _snub: return "bridge_wait"
		if main._act_here()==_pull_key: return "bridge_light"
		return "bridge_pull_left" if f.x>spec.pull[0] else "bridge_pull_right"
	if absf(f.x-spec.pull[0])<15.0 and p.down_does()=="drop": return "bridge_drop"
	return "bridge_drop_left" if f.x>spec.pull[0] else "bridge_drop_right"

func why_not(_a: Dictionary) -> String:
	return ""

func run(what: String) -> bool:
	if what == "tie": _tie_t = 0.0
	else: _yank_t = 0.0 if _look < 0.0 else HAND - 0.06      # 它盯着的时候手一直搭在绳头上，按下去就是一扯
	return true

## 还按着、站着没动
func _holding(at: Vector2) -> bool:
	var p: CharacterBody2D = main.player
	return main.act_held() and p.state == "ground" and not p.carried and p.stun <= 0.0 and not p.frozen and not main.busy and not p.look.disguised() and absf(p.velocity.x) < 30.0 and p.feet().distance_to(home + at) < 26.0

## 飞碟要把她放回第 i 个地方。板子还立着，那地方在另一边，就换成她这边最近的一个
func same_side(i: int) -> int:
	if _open: return i
	var x: float = float(spec.board[0])
	var her: float = main.player.position.x - home.x
	var to: float = _drone._stand(i).x - home.x
	if (to > x) == (her > x): return i
	var best: int = -1
	var near: float = INF
	for k: int in _drone.rule.stops.size():
		var q: float = _drone._stand(k).x - home.x
		if (q > x) == (her > x) and absf(q - her) < near:
			near = absf(q - her)
			best = k
	return best

func _busy() -> bool:
	return is_instance_valid(_drone) and _drone.state == _drone.BAIT

# ================================================================ 每帧
func _physics_process(dt: float) -> void:
	_clock += dt
	_shook += dt
	_crash += dt
	_thud += dt
	_puff += dt
	_slid += dt
	_stoop()
	_rocking(dt)
	_bump_board(dt)
	if _wall != null and gone and _crash >= float(FALLS[2][0]):      # 板子磕到桥上，才走得过去
		_wall.queue_free()
		_wall = null
		_open = true
		_thud = 0.0
		_quake(50.0)
		_sfx("wood_knock")
		if _on_deck(float(spec.board[0]) - 76.0) and not main.player.carried and not main.player.frozen and not main.busy: main.player.knock(-1)      # 板子正好落在她站的地方：弹开
	_ox_t += dt
	if _on_deck(float(spec.deck[0])) and not main.player.carried: main.player.look.position.y += _bump()      # 主角这一帧已经摆好了，下一帧自己会重摆
	if gone: return
	if not is_instance_valid(_drone):
		_look = -1.0
		_snub = false
		_find()
	else:
		if _snub and absf(_drone.at.x - home.x - _bag.x) > 200.0: _snub = false
		_come_back()
	_show_key(_tie_key, not tied and not _busy() and _bag_v == 0.0)
	# 仍可试拉松绳，但不要在「先拴包」「松手等它回头」上方催人按住 E。
	_pull_key["hide_prompt"] = not tied or _snub or _look >= 0.0
	_show_key(_pull_key, not _busy() or _look >= 0.0)
	_tie(dt)
	_pull(dt)
	if _hung: _carry_bag()                                           # 不看镜头在不在：她走开了也得照样扔回来
	elif _bag_v > 0.0:                                               # 扔回来
		_bag_v += 700.0 * dt
		_bag.y += _bag_v * dt
		if _bag.y >= float(spec.bag[1]):
			_bag = area.v(spec.bag)
			_bag_v = 0.0
			_slip = false
			_whiff_way = 0
			_shook = 0.0
			_sfx("pat")
	if is_instance_valid(_drone): _tease(dt)

## 没拴紧给它提走了、或者动早了它哼一声走了：绳子重新绕好以后，它飞出去一截，听见绳子响，抖一下，掉头回来
func _come_back() -> void:
	if _owed <= 0.0 or not tied or _drone.state != _drone.FLY: return
	var off: float = home.x + _bag.x - _drone.at.x
	if off * _drone.way >= 0.0:                                      # 本来就正往回飞
		if absf(off) >= _owed: _owed = 0.0
		return
	if absf(off) < _owed: return
	_owed = 0.0
	_snub = false
	_drone.look_back(home + _bag - Vector2(0, 14.0), GLANCE)
	_drone.turn_back(home.x + _bag.x)
	_shook = 0.0
	_sfx("lift_creak")

## 扯完、蹭完以后，布包来回晃几下，越晃越小，自己停住；绳头跟着一上一下松回来
func _rocking(dt: float) -> void:
	_vain += dt
	if _shook >= 0.3 and _shook - dt < 0.3 and not _hung and _bag_v == 0.0: _rock.y += 46.0 if _whiff_way == 0 else -46.0 * _whiff_way      # 接着刚才那一扯弹回来
	if _hung or _bag_v > 0.0: _rock = Vector2.ZERO
	_rock.y += (-46.0 * _rock.x - 1.7 * _rock.y) * dt
	_rock.x += _rock.y * dt
	var p: CharacterBody2D = main.player
	var was: float = _side
	_side = signf(p.feet().x - home.x - _bag.x) if _on_deck(float(spec.deck[0])) and not p.carried and not _hung and _bag_v == 0.0 else 0.0
	if gone or was == 0.0 or _side == 0.0 or was == _side or absf(p.velocity.x) < 20.0: return
	_rock.y += 0.2 * p.velocity.x
	_sfx("lift_mat")

## 拽了一下，它在远处，没看见：镜头往它那边偏一点，看得见它的灯照旧慢慢扫过去（law.gd 每帧来问，弹簧在那边）
func look() -> Vector2:
	if gone or _vain > 1.7 or not is_instance_valid(_drone) or _drone.state != _drone.FLY: return Vector2.ZERO
	var off: float = _drone.at.x - main.player.position.x
	return Vector2(signf(off) * clampf(absf(off) - 170.0, 0.0, 90.0), 0.0) * smoothstep(0.0, 0.25, _vain)

## 桥底下矮，站不直
func _stoop() -> void:
	var p: CharacterBody2D = main.player
	var f: Vector2 = p.feet() - home
	var high: float = f.y - float(spec.bag[1])
	if f.x > float(spec.deck[0]) and f.x < float(spec.deck[1]) and high > 20.0 and high < 62.0 and not p.carried and not p.look.disguised() and p.look.has_method("ducking"): p.look.ducking(high)

## 跳起来碰到立着的板子。一跳只算一回，按住往前顶着不算
func _bump_board(dt: float) -> void:
	var was: float = _bonk
	_bonk += dt
	if was < TURN and _bonk >= TURN and is_instance_valid(_drone) and _drone.state == _drone.FLY:
		_drone.look_back(home + area.v(spec.board) - Vector2(0, 40.0), GLANCE)
	var p: CharacterBody2D = main.player
	if p.state != "air":
		_aloft = false
		_push_board(dt)
		return
	if _aloft or _wall == null or gone or p.carried or p.feet().y - home.y > float(spec.board[1]) + 4.0: return
	for i: int in p.get_slide_collision_count():
		if p.get_slide_collision(i).get_collider() != _wall: continue
		_aloft = true
		_bonk = 0.0
		p.velocity.x = -45.0 if p.position.x - home.x < float(spec.board[0]) else 45.0      # 让它弹开一点
		law.sfx("wood_knock")
		law.sfx("wire_scrape")
		return

## 走过去顶着它：和跳起来撞一下一样，飞碟的尾巴也给扯了
func _push_board(dt: float) -> void:
	var p: CharacterBody2D = main.player
	var way: float = signf(float(p.axis()))
	if way == 0.0 or _wall == null or gone or p.carried or p.feet().y - home.y > float(spec.board[1]) + 4.0 or (home.x + float(spec.board[0]) - p.position.x) * way <= 0.0:
		_press = 0.0
		_miss = 0.0
		_pressed = false
		return
	var on: bool = false
	for i: int in p.get_slide_collision_count(): if p.get_slide_collision(i).get_collider() == _wall: on = true
	_miss = 0.0 if on else _miss + dt
	if _miss > 0.1: _press = 0.0
	if not on or _pressed: return
	_press += dt
	if _press < 0.5: return
	_pressed = true
	_bonk = 0.0
	law.sfx("wood_knock")
	law.sfx("wire_scrape")

## 缆绳给扯了一下，还在颤：多坠几像素、少坠几像素
func _hum() -> float:
	return 5.0 * exp(-4.0 * _bonk) * sin(TAU * 7.0 * _bonk) if _bonk < 1.2 else 0.0

## 布包在钩子上。刚咬住先把包袱拉长，底还在桥上；再往上才离地。飞碟半路没了（换时段），就当它松了手
func _carry_bag() -> void:
	if not is_instance_valid(_drone):
		_hung = false
		_coil = -1.0
		_slip = true
		_loose = not tied
		_bag_v = 0.01
		return
	_bag = (_drone.eye.round() + Vector2(roundf(_drone._swing), roundf(_drone._reach)) - home - _ear(3)).round()
	_bag.y = minf(_bag.y, float(spec.bag[1]))

## 她站在桥面上，从 x 往东
func _on_deck(x: float) -> bool:
	var f: Vector2 = main.player.feet() - home
	return main.player.state == "ground" and f.x > x and f.x < float(spec.deck[1]) and absf(f.y - float(spec.bag[1])) < 12.0

## 桥被扯一下、板子砸下来，桥上的东西和她一起上下颠
func _bump() -> float:
	return roundf(2.5 * exp(-6.0 * _thud) * sin(TAU * 6.0 * _thud)) if _thud < 0.8 else 0.0

## 她走远了就不响、镜头也不震
func _sfx(n: String) -> void:
	if _seen(float(spec.bag[0])): law.sfx(n)

func _quake(v: float) -> void:
	if _seen(float(spec.bag[0])): law._cam_v += Vector2(0, v)

func _find() -> void:
	for d: Variant in law.drones: if is_instance_valid(d) and str(d.rule.id) == str(spec.drone): _drone = d
	if not is_instance_valid(_drone): return
	_drone.led = self
	_drone.steep = {"机身": _pics["机身_斜"], "眼皮": _pics["眼皮_斜"], "歪": kit["机身_斜"]["歪"]}
	_drone.rule.to = float(spec.to)

func _tie(dt: float) -> void:
	if _tie_t < 0.0: return
	if tied or not _holding(area.v(spec.post)):
		_tie_t = -1.0
		if main.player.look.has_method("reach"): main.player.look.reach(Vector2.INF)
		return
	if _tie_t == 0.0 and main.player.look.has_method("reach"): main.player.look.reach(home + area.v(spec.post) + Vector2(0, -20))
	var was: float = _tie_t
	_tie_t += dt
	if _tie_t >= 0.3: _loose = false                                 # 触手够着了，绳子回到桩上
	if fmod(was, 0.4) > fmod(_tie_t, 0.4) or was == 0.0: law.sfx("rope_throw")
	if _tie_t < float(spec.tie_sec): return
	tied = true
	law.sfx("wood_knock")

func _pull(dt: float) -> void:
	if _yank_t < 0.0:
		if _look >= 0.0 and _by_rope() and main.player.look.has_method("hauling"): main.player.look.hauling(home + _end(), 0.2, clampf(main.player.feet().y - home.y - float(spec.bag[1]), 36.0, 40.0))
		return
	if _busy() and _look < 0.0 or not _holding(area.v(spec.pull)):
		_yank_t = -1.0
		return
	var was: float = _yank_t
	_yank_t += dt
	var on: float = _yank_t - HAND
	var k: float = fmod(maxf(on, 0.0), float(spec.yank)) / float(spec.yank)
	if main.player.look.has_method("hauling"): main.player.look.hauling(home + _end(), 0.4 + 0.6 * sin(PI * k), clampf(main.player.feet().y - home.y - float(spec.bag[1]), 36.0, 40.0))
	if on < 0.0 or was >= HAND and int((was - HAND) / float(spec.yank)) == int(on / float(spec.yank)): return
	_shook = 0.0
	_whiff_way = 0
	_pulled = true
	law.sfx("chair_drag")
	if _look >= 0.0: _moved()
	elif is_instance_valid(_drone) and not _snub and _drone.state == _drone.FLY and absf(_drone.at.x - home.x - _bag.x) < float(spec.near) and _bag_v == 0.0: _bite()
	elif not _busy() and _vains < 3:
		_vains += 1
		_vain = 0.0

# ================================================================ 它来钩布包
func _bite() -> void:
	_was = 0.0
	_bit = 0.0
	_yank_t = -1.0
	_huff = -1.0
	if _fooled and _huffs < PATIENT: _look = 0.0
	_drone.bait()
	_sfx("nav_alert")

## 她还蹲在绳头跟前，没走开
func _by_rope() -> bool:
	var p: CharacterBody2D = main.player
	return p.state == "ground" and not p.carried and p.stun <= 0.0 and not p.frozen and not main.busy and not p.look.disguised() and absf(p.velocity.x) < 30.0 and p.feet().distance_to(home + area.v(spec.pull)) < 26.0

## 它盯着的时候布包动了
func _moved() -> void:
	if _huff >= 0.0 or _look < SETTLE: return
	for a: Array in AWAY:
		if _look < float(a[0]) or _look > float(a[1]) + EASY: continue
		_bit = _look                                                     # 刚才还不在这儿：扑
		_look = -1.0
		_was = 0.0
		_yank_t = -1.0
		_drone._off0 = _drone._off
		_sfx("nav_alert")
		return
	_huff = 0.0
	_huffs += 1
	_sfx("lid_clink")
	_drone._shake(_drone.spec["机身"]["刹抖"])

## 停在布包上头盯着
func _eye_bag(t: float, dt: float, over: float, down: float) -> void:
	var d: Node2D = _drone
	var was: float = _look
	_look = t
	d._off = lerpf(d._off0, over, smoothstep(0.0, 0.6, t))
	d._low = lerpf(float(d.rule.light_w) / 2.0, 26.0, smoothstep(0.0, 0.45, t))
	d._up = down * STOOP * smoothstep(0.2, 0.9, t) + 1.5 * sin(t * 3.0) * smoothstep(0.9, 1.4, t)
	d._reach = d.HOOK * 0.3 * smoothstep(0.4, 0.9, t)
	for a: Array in AWAY:
		if was < float(a[0]) - OX_FIRST and t >= float(a[0]) - OX_FIRST and _huff < 0.0:
			_ox_t = 0.0                                                   # 牛甩头
			if _seen(float(spec.ox[0])): law.sfx("saddle_shake")
	if _huff >= 0.0: _huff += dt
	if _huff < HUFF and t < BORED: return
	_look = -1.0
	_snub = true
	_owed = SOON if _huff >= 0.0 else 0.0                              # 都没动、看腻了走的，不回头
	_yank_t = -1.0
	d.bait_over()

## 眼睛往哪看（drone.gd 的 BAIT 每帧问）：[左右, 高低, 眼皮第几格]，空的 = 照它自己
func stare() -> Array:
	if _look < 0.0 or not is_instance_valid(_drone): return []
	if _huff >= 0.0: return [0.0, 2, 3]
	for a: Array in AWAY: if _look >= float(a[0]) and _look < float(a[1]): return [-0.9, 1, 1]
	return [clampf((home.x + _bag.x - _drone.eye.x) / 50.0, -0.9, 0.9), 2, 2]

## 布包底下正中到钩子咬的那一点：放着的时候，吊着的时候（拉长了）
func _ear(col: int = 0) -> Vector2:
	return area.v(kit["布包"]["钩子咬"][col]) - area.v(kit["布包"]["脚"])

## 栽下来，灯心落在哪（残骸那张图照这一点画的）
func _nose() -> Vector2:
	return area.v(kit["残骸"]["放"]) + area.v(kit["残骸"]["灯心"])

## drone.gd 的 BAIT 每帧来叫：t = 几秒了。改它的 _off、_up、_reach、_low、_power、_lean、tug
func fly(t: float, dt: float) -> void:
	var d: Node2D = _drone
	var line: float = home.x + float(d.where(d._t)[0])
	var over: float = home.x + float(spec.bag[0]) + _ear().x - line
	var down: float = home.y + float(spec.bag[1]) + _ear().y - d.HOOK - d._lens()      # 灯口放到多低，钩尖正好碰着
	if _look >= 0.0:
		_eye_bag(t, dt, over, down)
		return
	t -= _bit
	var held: float = STOOP if _bit > 0.0 else 0.0                      # 盯过的：从低着的地方接着往下
	var s: float = t - BITE
	if s < 0.0:
		d._off = lerpf(d._off0, over, smoothstep(0.0, 0.5, t))
		d._low = 26.0 if held > 0.0 else lerpf(float(d.rule.light_w) / 2.0, 26.0, smoothstep(0.0, 0.35, t))
		d._up = down * lerpf(held, 1.0, smoothstep(0.35, BITE - 0.05, t))
		d._reach = d.HOOK * lerpf(0.3 if held > 0.0 else 0.0, 1.0, smoothstep(0.45, BITE - 0.1, t))
	elif tied: _strain(s, dt, line, over, down)
	else: _peek(s, over, down)
	if _was < BITE and t >= BITE:
		_hung = true
		_sfx("wire_scrape")
		d._shake(d.spec["机身"]["铃抖"])
	_was = t

## 没拴住：提上去，凑近看一眼，扔了
func _peek(s: float, over: float, down: float) -> void:
	var d: Node2D = _drone
	d._off = over
	d._reach = d.HOOK
	var was: float = _was - BITE
	if not _loose:                                                    # 先提得绳子绷直，顿住，桩子上一圈一圈松
		_coil = s
		d._up = down - NIP * smoothstep(0.0, 0.25, s) + 1.5 * sin(s * 50.0) * smoothstep(0.2, 0.3, s) * (1.0 - smoothstep(0.42, 0.5, s))
		if was < 0.25 and s >= 0.25: _sfx("lift_creak")
		for i: int in 2: if was < float(COILS[i]) and s >= float(COILS[i]): _sfx("lift_rope")
		if s >= float(COILS[2]):
			_slip = true
			_loose = true
			_slid = 0.0
			_coil = -1.0
			_sfx("rope_throw")
	d._up = lerpf(d._up if _coil >= 0.0 else down - NIP * smoothstep(0.0, 0.25, s), -14.0, smoothstep(float(COILS[0]), UP, s))
	if _hung and s >= UP + PEEK:
		_hung = false
		_fooled = true
		_owed = AGAIN
		_huffs = 0
		_bag_v = 0.01
	if s >= UP + PEEK + 0.35: d.bait_over()

## 拴死了：刚提起来先往下一沉，绳子绷直，使劲三下，一下比一下歪，桥跟着颤、板缝往下漏土，最后栽下来
func _strain(s: float, _dt: float, line: float, over: float, down: float) -> void:
	var d: Node2D = _drone
	var pull: float = s - HEFT - 0.25
	var jerk: float = fmod(maxf(pull, 0.0), HAUL / 3.0) / (HAUL / 3.0)
	var n: int = int(maxf(pull, 0.0) / (HAUL / 3.0))
	if pull < HAUL:
		d._off = over + (6.0 * n + 5.0 * sin(PI * jerk)) * smoothstep(0.0, 0.2, pull)      # 被绳子往桩子那边扯
		d._up = down + 7.0 * sin(PI * minf(s / HEFT, 1.0)) - TAUT * smoothstep(HEFT, HEFT + 0.25, s) + (4.0 + 4.0 * n) * sin(PI * jerk)
		d._reach = d.HOOK
		d.heel = 5.0 * n + 5.0 * sin(PI * jerk)                          # 一下比一下歪：5、10、15 度
		d._power = 1.0 if n == 0 else 1.0 if fmod(_clock, 0.2) < 0.13 else 0.25
		var was: float = _was - BITE - HEFT - 0.25
		if pull >= 0.0 and (was < 0.0 or int(was / (HAUL / 3.0)) < n):
			_sfx("wire_scrape" if n < 2 else "tools_clink")
			d._shake(d.spec["机身"]["刹抖"])
			_thud = 0.0
			_quake(18.0 + 10.0 * n)
		_from = Vector2(d._off, d._up)
		return
	var k: float = minf((pull - HAUL) / DROP, 1.0)                    # 往东栽进沟里
	d._power = 0.0
	d.heel = lerpf(12.0, 22.0, k)
	d._off = lerpf(_from.x, home.x + _nose().x - line, k)
	d._up = lerpf(_from.y, home.y + _nose().y - d._lens(), k * k)
	d._reach = d.HOOK * (1.0 - k)
	if _hung and k > 0.1:                                             # 钩子松了，布包掉回桥上
		_hung = false
		_bag_v = 0.01
	if _puff > 90.0 and pull - HAUL >= DROP - PUFF: _puff = 0.0
	if k >= 1.0: _down()

func _down() -> void:
	gone = true
	_crash = 0.0
	_thud = 0.0
	_quake(110.0)                                  # 镜头跟着一震
	_bag = area.v(spec.bag)
	_bag_v = 0.0
	_sfx("pan_bong")
	_sfx("jar_thump")
	for a: Dictionary in [_tie_key, _pull_key]: _show_key(a, false)
	_drone.die()                                                     # 残骸这一帧接上，天慢慢亮回来
	main.open_up(str(spec.flag))
	_ox_t = -0.25                                                    # 牛吓一跳，甩一下头
	law.let_see(Vector2(110.0, 0.0), 1.6)                            # 板子落平，过了沟就是去集市的路

# ================================================================ 路过那头牛
## 飞到牛头上放下钩子，咬住往前走，走不动，松开。只动机身和钩子，灯在地上照旧走，规矩的数不变
func _tease(dt: float) -> void:
	var d: Node2D = _drone
	if _sniff_bag(dt): return
	if d.state != d.FLY:
		if _ox > 0.0: _let_ox()
		d.tug = d.tug.move_toward(Vector2.ZERO, 160.0 * dt)
		return
	if not _pics.has("牛"): return
	var s: float = (d.at.x - home.x - float(spec.ox[0]) - _ox_hook().x) * d.way
	var dip: float = smoothstep(-70.0, -14.0, s) * (1.0 - smoothstep(34.0, 74.0, s))
	var low: float = home.y + float(spec.ox[1]) + _ox_hook().y - d.HOOK - d.at.y
	var on: bool = s > -8.0 and s < 36.0
	d.tug = Vector2(-d.way * maxf(s, 0.0) if on else move_toward(d.tug.x, 0.0, 96.0 * dt), move_toward(d.tug.y, low * dip, 120.0 * dt))
	d._reach = move_toward(d._reach, d.HOOK * smoothstep(-55.0, -14.0, s) * (1.0 - smoothstep(36.0, 60.0, s)), 140.0 * dt)
	if on:
		if _ox <= 0.0 and _seen(float(spec.ox[0])): law.sfx("wire_scrape")
		_ox = minf(_ox + 7.0 * dt, 1.0)
		d._lean = clampf(d._lean + d.way * 0.35, -6.0, 6.0)
	elif _ox > 0.0: _let_ox()

## 头两回经过布包：风先把布包掀得一歪，它放下钩子往布包上探，停一会儿，布包不动了，收回去接着走。
## 和钩牛一样只动机身和钩子，灯在地上照旧走
func _sniff_bag(dt: float) -> bool:
	var d: Node2D = _drone
	if d.state != d.FLY:
		_whiff = -1.0
		return false
	var s: float = (d.at.x - home.x - _bag.x) * d.way
	if _whiff < 0.0:
		if _whiffs >= WHIFFS or _pulled or tied or _loose or _tie_t >= 0.0 or _bag_v > 0.0 or s < -GUST or s > -GUST + 12.0 or not _watching(): return false
		_whiff = 0.0
		_gust()
		d.look_back(home + _bag - Vector2(0, 14.0), float(SNIFF[2]))
	var was: float = _whiff
	_whiff += dt
	if was < FLAP and _whiff >= FLAP: _gust()
	if was < 1.0 and _whiff >= 1.0: _whiffs += 1                       # 演到一半她上桥了，不算
	if _whiff < float(SNIFF[2]) and (_on_deck(float(spec.deck[0]) - 30.0) or tied or _tie_t >= 0.0): _whiff = float(SNIFF[3])      # 她上桥了：收起来，别让人以为钩的是她
	var k: float = smoothstep(float(SNIFF[0]), float(SNIFF[1]), _whiff) * (1.0 - smoothstep(float(SNIFF[2]), float(SNIFF[3]), _whiff))
	var low: float = home.y + _bag.y + _ear().y - 20.0 - d.HOOK - d.at.y      # 钩尖停在布包顶上一点点，不碰着
	d.tug = Vector2(move_toward(d.tug.x, -d.way * clampf(s, -30.0, 36.0) * k, 130.0 * dt), move_toward(d.tug.y, low * k, 160.0 * dt))
	d._reach = move_toward(d._reach, d.HOOK * k, 140.0 * dt)
	if was < float(SNIFF[1]) and _whiff >= float(SNIFF[1]): _sfx("lift_creak")
	if _whiff >= float(SNIFF[3]) + 0.4:
		_whiff = -1.0
	return true

## 灯带过来的风：布包往它飞的那边歪一下，桥底下的绳头跟着抖
func _gust() -> void:
	_shook = 0.0
	_whiff_way = int(_drone.way)
	_sfx("pigeon_flap")

## 布包在画面里，她人也在跟前、没在桥上
func _watching() -> bool:
	var c: Vector2 = area.origin + Vector2(240, 135) - home - _bag
	return absf(c.x) < 195.0 and c.y > -115.0 and c.y < 95.0 and not main.busy and not _on_deck(float(spec.deck[0]) - 30.0)

func _let_ox() -> void:
	_ox = 0.0
	_ox_t = 0.0

func _ox_hook() -> Vector2:
	return area.v(kit["牛"]["钩"][int(kit["牛"]["被钩"][0])]) - area.v(kit["牛"]["脚"])

func _seen(x: float) -> bool:
	return absf(area.origin.x + 240.0 - home.x - x) < 300.0 and absf(area.origin.y + 135.0 - home.y - 400.0) < 200.0

# ================================================================ 画
func _process(_dt: float) -> void:
	visible = Rect2(area.origin - home, Vector2(480, 270)).grow(160.0).intersects(Rect2(4400, 230, 560, 240))
	if not visible: return
	if main.air != null and main.air.mats.has("world"): for n: Node2D in [_back, _front]: n.material = main.air.mats.world
	_back.queue_redraw()
	_front.queue_redraw()

## 残骸：放在写死的地方
func _set_piece(on: Node2D, n: String, of: String, col: int) -> void:
	var size: Vector2 = area.v(kit[of]["格"])
	on.draw_texture_rect_region(_pics[n], Rect2(area.v(kit[of]["放"]), size), Rect2(Vector2(col * size.x, 0.0), size))

func _cel(on: Node2D, n: String, col: int, foot: Vector2) -> void:
	var q: Dictionary = kit[n]
	var size: Vector2 = area.v(q["格"])
	on.draw_texture_rect_region(_pics[n], Rect2(foot.round() - area.v(q["脚"]), size), Rect2(Vector2(col * size.x, 0.0), size))

func _draw_back() -> void:
	if gone: _set_piece(_back, "残骸_后", "残骸", 0)
	_draw_board()
	if _pics.has("牛"): _draw_ox()
	var post: Vector2 = area.v(spec.post) + Vector2(0, _bump())
	var wound: int = 2 if tied or gone or _coil >= 0.05 and _coil < float(COILS[0]) else 1 if _tie_t >= 0.3 or _coil >= 0.0 and _coil < float(COILS[1]) and _coil >= 0.05 else 0
	if _loose and _pics.has("桥桩_空"): _back.draw_texture(_pics["桥桩_空"], (post - area.v(kit["桥桩"]["脚"])).round())
	else: _cel(_back, "桥桩", wound, post)
	var from: Vector2 = post + area.v(kit["桥桩"]["绳从哪出"][wound]) - area.v(kit["桥桩"]["脚"])
	var knot: Vector2 = _bag_at() + area.v(kit["布包"]["绳子系"][_bag_col()]) - area.v(kit["布包"]["脚"])
	if _loose:                                                        # 绳头在半空里晃；落到桥板上就往桩子那边摊开
		var over: float = clampf(knot.y + 46.0 - float(spec.bag[1]) + 1.0, 0.0, 46.0) / 46.0
		var tip: Vector2 = knot + Vector2(6.0 * sin(_clock * 5.0) * maxf(1.0 - 1.3 * over, 0.0) + 24.0 * over, 46.0 * (1.0 - over))
		_rope(knot, from.lerp(tip, smoothstep(0.0, 0.3, _slid)), 4.0 * over)
	else: _rope(from, knot, _give() if _hung else maxf(float(spec.bag[1]) - (from.y + knot.y) / 2.0, 0.0))
	var hole: Vector2 = Vector2(float(spec.hole), float(spec.bag[1]))
	if knot.y > float(spec.bag[1]) - 16.0: _rope(Vector2(knot.x - 14.0, hole.y - 1.0), hole, 0.0)
	_rope(hole, _end(), 0.0)

## 刚松掉一圈，绳子一下长出来一截，又给提直
func _give() -> float:
	if _coil < 0.0: return 0.0
	var g: float = 0.0
	for i: int in 2: if _coil >= float(COILS[i]): g = 7.0 * exp(-(_coil - float(COILS[i])) / 0.06)
	return g

## 活板、横木、杆和缆绳
func _draw_board() -> void:
	var foot: Vector2 = area.v(spec.board)
	var pole: Vector2 = area.v(spec.pole)
	var near: float = 1.0
	var slack: float = 0.0
	var tail: Vector2 = Vector2.INF
	if is_instance_valid(_drone) and not gone:
		tail = _drone.eye.round() - home + area.v(spec.tail)
		if _drone._face[0] >= 0: tail += _drone._tip_of(float(spec.tail[0]) + 62.0, float(spec.tail[1]) + 56.0)
		near = 1.0 - smoothstep(20.0, 190.0, absf(tail.x - pole.x))
		slack = maxf(lerpf(1.0, 22.0, near) + sin(_clock * 2.3) * 1.5 * near + _hum(), 0.0)
		if _drone.state == _drone.BAIT and tied and _hung: slack = 0.0
	elif gone:
		tail = _nose() + Vector2(24, -26)
		slack = lerpf(0.0, 20.0, smoothstep(0.0, 0.3, _crash)) + 1.5 * sin(_clock * 1.3)
	var col: int = 3 if _open else 1 if near > 0.6 and _drone != null else 0
	if gone and _crash < 1.0:
		col = 0
		for f: Array in FALLS: if _crash >= float(f[0]): col = int(f[1])
	if not gone and not _open: for s: Array in BONK: if _bonk >= float(s[0]) and _bonk < float(s[1]): col = 1 - col
	_cel(_back, "杆", 0, pole)
	_cel(_back, "横木", 0 if not _open and not gone else 1 if _crash < 0.3 else 2, foot)
	_cel(_back, "活板", col, foot)
	var q: Dictionary = kit["杆"]
	var wheel: Vector2 = pole - area.v(q["脚"])
	var top: Vector2 = foot + area.v(kit["活板"]["缆绳系"][col]) - area.v(kit["活板"]["脚"])
	_rope(wheel + area.v(q["缆绳出"]), top, 10.0 + 1.5 * sin(_clock * 1.7 + 1.0) if _open else maxf(5.0 * near + 0.6 * _hum(), 0.0), "缆绳", _breeze(0.0))
	if tail != Vector2.INF: _rope(tail, wheel + area.v(q["缆绳进"]), slack, "缆绳", _breeze(1.9))

## 板子落平以后，松着的缆绳往旁边晃几像素：刚砸下来晃得大，慢慢小下去，剩一点风，不停
func _breeze(late: float) -> float:
	if not _open: return 0.0
	return 2.2 * sin(_clock * 1.1 - late) + 1.0 * sin(_clock * 2.7 - late * 2.0) + (7.0 * exp(-1.1 * _crash) * sin(_crash * 5.0) if gone and _crash < 5.0 else 0.0)

## 垂到桥底下的绳头：拽一下往下走几像素
func _end() -> Vector2:
	return Vector2(float(spec.hole) - 2.0 + (roundf(0.5 * _rock.x) if _yank_t < 0.0 else 0.0), float(spec.end) + roundf(7.0 * _jerk() * (1.0 if _whiff_way == 0 else -0.6 * _whiff_way) - 0.7 * _rock.x))

func _jerk() -> float:
	return sin(PI * minf(_shook / 0.3, 1.0))

func _bag_col() -> int:
	if _hung or _shook < 0.2: return 3 if _hung else [1, 2][int(_shook / 0.1)]
	return 2 if _rock.x > 1.3 else 1 if _rock.x < -1.3 else 0

func _bag_at() -> Vector2:
	return _bag if _hung or _bag_v > 0.0 else _bag + Vector2(roundf((-4.0 if _whiff_way == 0 else 4.0 * _whiff_way) * _jerk() + 0.5 * _rock.x), _bump())

func _draw_front() -> void:
	_cel(_front, "布包", _bag_col(), _bag_at())
	if gone: _set_piece(_front, "残骸_前", "残骸", 0)
	_draw_dust(_puff, area.v(spec.dust[0]))                          # 飞碟砸下来
	_draw_dust(_crash - float(FALLS[2][0]), area.v(spec.dust[1]))     # 板子磕到桥上
	if _thud < 1.0: _draw_grit()

## 桥被扯一下，板缝往下漏几缕土
func _draw_grit() -> void:
	for i: int in 22:
		var h: float = absf(fmod(sin(i * 41.17) * 9631.3, 1.0))
		var t: float = _thud - h * 0.3
		if t < 0.0 or t > 0.45: continue
		_front.draw_rect(Rect2(floorf(float(spec.hole) + 8.0 * floorf(h * 17.0)), floorf(float(spec.bag[1]) + 4.0 + 150.0 * t * t), 1, 2), Color(0.8, 0.56, 0.38, 0.8))

## 牛：甩尾巴 / 被钩（停在最后两格来回抖）/ 松开
func _draw_ox() -> void:
	var q: Dictionary = kit["牛"]
	var row: Array = q["平时"]
	var col: int = int(row[int(_clock / 0.1) % row.size()])
	if _ox > 0.0:
		var up: Array = q["被钩"]
		var j: int = int(_ox * (up.size() - 1))
		col = int(up[j if j < up.size() - 1 else up.size() - 1 - int(_clock / 0.1) % 2])
	elif _ox_t >= 0.0 and int(_ox_t / 0.1) < (q["松开"] as Array).size(): col = int(q["松开"][int(_ox_t / 0.1)])
	_cel(_back, "牛", col, area.v(spec.ox))
	_rope(area.v(spec.stake) + Vector2(0, -12), area.v(spec.ox) + area.v(q["缰"][col]) - area.v(q["脚"]), 0.0 if _ox > 0.0 else 7.0)

## 一根绳子，中间往下坠 sag，往旁边飘 side。照走得远的那一头一格一格画
func _rope(a: Vector2, b: Vector2, sag: float, pic: String = "绳子", side: float = 0.0) -> void:
	draw_rope(_back, _pics[pic], a, b, sag, 3 if pic == "绳子" else 2, side)

static func draw_rope(canvas: Node2D, tex: Texture2D, a: Vector2, b: Vector2, sag: float, thick: int, side: float) -> void:
	var flat: bool = absf(b.x - a.x) >= absf(b.y - a.y)
	var n: int = maxi(int(maxf(absf(b.x - a.x), absf(b.y - a.y)) + 4.0 * (absf(sag) + absf(side))), 1)      # 坠得深的多走几格，中间不断
	for i: int in n + 1:
		var k: float = float(i) / n
		var p: Vector2 = (a.lerp(b, k) + Vector2(side, sag) * 4.0 * k * (1.0 - k)).round()
		var src: Rect2 = Rect2(posmod(i, tex.get_width()), 1, 1, thick)      # 第 0 行空着
		if flat: canvas.draw_texture_rect_region(tex, Rect2(p.x, p.y - 1.0, 1, thick), src)
		else: canvas.draw_texture_rect_region(tex, Rect2(p.x - 1.0, p.y, thick, 1), src, Color.WHITE, true)

## 扬一片土，从第 0 格放到散没
func _draw_dust(t: float, at: Vector2) -> void:
	var i: int = floori(t / float(kit["扬土"]["每格秒"]))
	if i >= 0 and i < int(kit["扬土"]["格数"]): _cel(_front, "扬土", i, at)
