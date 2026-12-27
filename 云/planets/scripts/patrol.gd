extends Node2D
## 巡逻的人。谁在哪、哪种行为写在 data/world.json 的 patrols，所有数值在同一个文件的 patrol_rules（每一项什么意思也写在那里）。
##   rest  休息：不动，大部分时间闭眼，隔一阵抬头看几秒；抬头前有预兆（醒的点点，视线一点点伸出来）
##   pace  踱步：两点之间来回，走到头停一下再转身
##   guard 站岗：不走，左右转头看；转头前停顿一下（视线一闪一闪）
##   tally 数缸（大个）：站着回头看一会儿 → 走到第一口缸 → 摸缸、数绳结（图里那几格没有眼睛，看不见人）→ 耳朵先动 → 直起腰 → 下一口，数完回头重来。
##         stops 站哪几处，手在脚底往前 hand 格。她变成缸混在里头，他也停下来摸一把；数出来多一口，愣一下，走回去重数。
##         short = 粮袋上少了一包，她在屋里看着的时候才演：数完第一口走到粮袋跟前，愣一下、挠头、从第一口重数
##         wise = 被偷过（grain_shop.gd 写）：每次直起腰先回头看一眼。摸到的要是她本人，一样会发觉
## 三种人看见没伪装的她以后都一样：
##   愣一下（NOTICE，react 秒，离开视线就慢慢忘掉）→「!」认出来（ALERT）→ 追（CHASING）→ 追上发 caught，自己愣住（STUNNED）
##   躲好了 / 跑远了 →「?」站着找一下（SEARCH）→ 走回自己的地方（BACK），接着做原来的事
## 长相在 patrol_look.gd，换人只改 world.json 的 who。
## 视线从眼睛出发、朝头的方向，只画几串很淡的点（这颗星球是白天，没有灯）。

signal caught

const LOOK := preload("res://planets/scripts/patrol_look.gd")
const INK := Color8(74, 44, 66)             # 平时的点：深一点的暗紫红，白天的背景上看得见又不抢眼
const AMBER := Color8(214, 120, 44)         # 正在起疑
const RED := Color8(206, 50, 48)            # 认出来了

enum { CALM, NOTICE, ALERT, CHASING, SEARCH, BACK, STUNNED }
## 平静时在做哪一步
enum { SLEEP, STIR, WATCH, WALK, PAUSE, AFTER, HOLD, PRE, TURN, TO_JAR, ABOUT, TALLY, UP, PEEK, PUZZLE, SHORT_ONE }
const FIRST := {"rest": SLEEP, "pace": WALK, "guard": HOLD, "tally": HOLD}
const LOOK_ROUND := 0.2                     # 回头、转回来各用多久

var plain := false                          # 视线的点不变色（警察：起疑看动作，不看颜色）
var player: CharacterBody2D
var ground_fn: Callable
var room_fn: Callable                       # 守在屋里的人：() -> bool 她现在在不在屋里。不在就看不见；没写 = 不管屋子
var kind := "pace"
var rule := {}                              # patrol_rules 的 common + 这一种 + 这个人自己写的
var home := Vector2.ZERO                    # 踱步的左右两头；不走的人两头都是 at
var bounds := Vector2.ZERO                  # 无论如何不能走出去的左右两头
var look: Node2D

var state := CALM
var step := SLEEP
var facing := 1                             # 身子朝哪。眼睛看哪边用 gaze()
var turned := false                         # 站岗：身子不动，头转到背后那边（图里有 idle_back 才这样，没有就整个翻面）
var sus := 0.0                              # 起疑到几成，1 = 认出来
var _post_facing := 1
var _x := 0.0
var _t := 0.0                               # 这个 state 多久了
var _st := 0.0                              # 这一步（step）多久了
var _clock := 0.0
var _easing := ""                           # 刚走回来正坐下去（settle）/ 看完了正睡过去（doze），头半秒放这个
var _after := CALM                          # 起疑消了回到哪个 state
var wise := false                           # 数缸的：被偷过一回了
var short := false                          # 数缸的：粮袋上少了一包，还没发现（grain_shop.gd 写）
var _goal := 0.0                            # 数缸的：这一口站在哪
var _count := 0                             # 这一遍数了几口

func setup(spec: Dictionary, rules: Dictionary) -> void:
	kind = str(spec.kind)
	rule = (rules.common as Dictionary).duplicate()
	rule.merge(rules[kind], true)
	for k in rule: if spec.has(k): rule[k] = spec[k]
	home = Vector2(spec.get("from", spec.at), spec.get("to", spec.at))
	facing = int(spec.get("facing", 1))
	_post_facing = facing
	_x = float(spec.at)
	_goal = _x
	step = FIRST[kind]
	look = LOOK.new()
	look.load_who(str(spec.who))
	add_child(look)

func _ready() -> void:
	draw.connect(_draw_all)
	_stand()

# ---------------------------------------------------------------- 看
func eyes_open() -> bool:
	if state == STUNNED: return false
	if state in [NOTICE, ALERT, CHASING]: return true
	if state == CALM and step in [SLEEP, STIR, TURN]: return false
	return look.has_eyes()            # 图上闭着眼（喘气、帽子盖住脸）就真的看不见

func gaze() -> int:
	return facing * look.head()

## 这个位置看不看得见（不管她是不是伪装着）
func in_sight(p: Vector2) -> bool:
	if not eyes_open() or not _same_room() or absf(p.y - position.y) > float(rule.tall): return false
	var d := (p.x - _x) * gaze()
	return absf(p.x - _x) < float(rule.near) or (d > 0.0 and d < float(rule.reach))

func _same_room() -> bool:
	return not room_fn.is_valid() or bool(room_fn.call())

func _sees() -> bool:
	return not player.look.disguised() and (in_sight(player.position) or _touches())

## 数缸的：手正好摸在她身上
func _touches() -> bool:
	return state == CALM and step == TALLY and _same_room() and absf(player.position.y - position.y) < float(rule.tall) and absf(player.position.x - _x - float(rule.hand) * facing) < 9.0

# ---------------------------------------------------------------- 每个物理帧
func _go(s: int) -> void:
	state = s
	_t = 0.0

func _next(s: int) -> void:
	_easing = "doze" if step == WATCH and s == SLEEP else ""
	step = s
	_st = 0.0

func _physics_process(dt: float) -> void:
	var speed := _think(dt, _sees())
	_stand()
	# 平静着被惊动的时候身子还在原来的姿势（坐着的还坐着）；走回去路上、找人时被惊动，人是站着的
	look.play(_pose(speed), facing, dt, "_up" if _after != CALM else "_back" if turned and state == CALM else "")
	queue_redraw()

const SAVED := ["state", "step", "facing", "turned", "sus", "_post_facing", "_x", "_t", "_st", "_clock", "_after", "_goal", "_count"]
var _skipping := false

## 她绕了一整圈被挪回去：他也跟着挪，两个人还是隔那么远
func shift(dx: float) -> void:
	_x += dx
	home += Vector2(dx, dx)
	_goal += dx
	bounds += Vector2(dx, dx)

## 走远了人会下场，回来时接着：snapshot 记下，restore 放回去再往前推 away 秒（people.gd 用）。
## 这段时间她不在跟前：在追的会找一下、走回去；离开半分钟以上的一定已经在原位
func snapshot() -> Dictionary:
	var d := {}
	for k in SAVED: d[k] = get(k)
	return d

func restore(d: Dictionary, away: float) -> void:
	for k in SAVED: set(k, d[k])
	_skipping = true
	for i in int(minf(away, 30.0) / 0.25): _think(0.25, false)
	_skipping = false
	if away >= 30.0 and state != CALM:
		_x = clampf(_x, home.x, home.y)
		sus = 0.0
		if kind != "pace": facing = _post_facing
		_after = CALM
		_go(CALM)
		_next(FIRST[kind])
	if state == CALM: _x = clampf(_x, home.x, home.y)
	_easing = ""
	_stand()

## 想一步、走一步，返回这一步的速度
func _think(dt: float, seen: bool) -> float:
	_clock += dt
	_t += dt
	var px: float = player.position.x
	var speed := 0.0
	if state in [CALM, SEARCH, BACK] and seen:
		_after = state
		_go(NOTICE)
	match state:
		CALM: speed = _calm(dt)
		NOTICE:
			if seen and absf(px - _x) > 2.0: facing = 1 if px > _x else -1
			sus = clampf(sus + dt / float(rule.react) * (1.0 if seen else -1.0), 0.0, 1.0)
			if sus >= 1.0: _go(ALERT)
			elif sus <= 0.0: _calm_down()
		ALERT:
			if _t >= float(rule.alert) and (_skipping or look.done()): _go(CHASING)
		CHASING:
			var post := clampf(_x, home.x, home.y)
			if _skipping or player.look.disguised() or not _same_room() or absf(px - _x) > float(rule.lose) or absf(player.position.y - position.y) > float(rule.tall) \
					or absf(px - post) > float(rule.leash):
				_go(SEARCH)
			else:
				facing = 1 if px > _x else -1
				speed = float(rule.chase)
				if absf(px - _x) < 15.0:
					caught.emit()
					_go(STUNNED)
		SEARCH:
			sus = 0.0
			if _t >= float(rule.search) * 0.5 and _t - dt < float(rule.search) * 0.5: facing = -facing      # 回头看一眼
			if _t >= float(rule.search): _go(BACK)
		BACK:
			var to := clampf(_x, home.x, home.y)
			if absf(to - _x) < maxf(1.0, float(rule.back) * dt):
				_x = to
				if kind != "pace": facing = _post_facing
				_go(CALM)
				_next(FIRST[kind])
				_easing = "settle"
			else:
				facing = 1 if to > _x else -1
				speed = float(rule.back)
		STUNNED:
			if _t >= float(rule.stun): _go(SEARCH)
	_x = clampf(_x + facing * speed * dt, bounds.x, bounds.y)
	return speed

## 起疑消了：接着做刚才的事。踱步的人可能被引得转了身，朝哪边就往哪边接着走
func _calm_down() -> void:
	_go(_after)
	if _after == CALM and kind != "pace": facing = _post_facing
	if step in [TALLY, ABOUT]: _st = 0.0                      # 动作从头放，这一步也从头算

func _stand() -> void:
	position = Vector2(roundf(_x), roundf(float(ground_fn.call(_x))) + 1)

func _calm(dt: float) -> float:
	_st += dt
	if kind == "tally": return _tally(dt)
	match step:
		SLEEP: if _st >= float(rule.sleep): _next(STIR)
		STIR: if _st >= float(rule.stir): _next(WATCH)
		WATCH: if _st >= float(rule.watch): _next(SLEEP)
		WALK:
			if (_x >= home.y and facing > 0) or (_x <= home.x and facing < 0): _next(PAUSE)
			else: return float(rule.walk)
		PAUSE:
			if _st >= float(rule.pause): _next(TURN)
		AFTER: if _st >= float(rule.after): _next(WALK)
		HOLD: if _st >= float(rule.hold): _next(PRE)
		PRE: if _st >= float(rule.pre): _next(TURN)
		TURN:
			if _st >= float(rule.turn):
				if kind == "guard" and look.book.anims.has("idle_back"): turned = not turned
				else: facing = -facing
				_post_facing = facing
				_next(AFTER if kind == "pace" else HOLD)
	return 0.0

# ---------------------------------------------------------------- 数缸
func _tally(dt: float) -> float:
	match step:
		HOLD:
			if _st >= float(rule.hold): _again()
		TO_JAR:
			var d := _goal - _x
			if absf(d) <= maxf(float(rule.walk) * dt, 0.5):
				_x = _goal
				_next(ABOUT if facing < 0 else SHORT_ONE if short and _count == 1 and _at_sacks() else TALLY)
			elif d * facing < 0.0: _next(ABOUT)
			else: return float(rule.walk)
		ABOUT:
			if _st >= look.length("about") - 0.001:
				facing = -facing                              # 图的最后一格已经朝着那边
				_post_facing = facing
				_next(TO_JAR)
		TALLY:
			if _st >= look.length("count") - 0.001:
				_count += 1
				_next(UP)
		UP:
			if _st >= float(rule.up):
				if wise: _next(PEEK)
				else: _on()
		PEEK:
			if _st >= float(rule.peek): _on()
		PUZZLE:
			if _st >= (float(rule.gasp) + float(rule.scratch) if look.book.anims.has("scratch") else float(rule.puzzle)): _again()
		SHORT_ONE:
			if _st >= float(rule.gasp) + float(rule.scratch):
				short = false
				_again()
	turned = step in [HOLD, PEEK]
	return 0.0

## 站哪几处，现在的世界坐标。world.json 里写的是块里的数，第一处就是 from，所以按离左头多远算（绕圈时 home 会跟着挪）
func _stops() -> Array[float]:
	var out: Array[float] = []
	for v in rule.stops: out.append(home.x + float(v) - float(rule.stops[0]))
	return out

## 下一口：右边最近的那一处。没有了就是数完一遍
func _on() -> void:
	if short and _count == 1 and _same_room():
		_goal = _sacks()
		_next(TO_JAR)
		return
	var spots := _stops()
	var extra := _fifth()
	if not is_nan(extra): spots.append(extra)
	var next := INF
	for v: float in spots: if v > _goal + 1.0: next = minf(next, v)
	if next < INF:
		_goal = next
		_next(TO_JAR)
	else: _next(PUZZLE if _count > _stops().size() else HOLD)

## 站哪儿看粮袋
func _sacks() -> float:
	return home.x + float(rule.sacks) - float(rule.stops[0])

func _at_sacks() -> bool:
	return absf(_goal - _sacks()) < 0.5

func _again() -> void:
	_count = 0
	_goal = _stops()[0]
	_next(TO_JAR)

## 她变成缸混在这一排里：该站在哪摸她。没有就是 NAN。和真的缸叠在一起的不算多一口
func _fifth() -> float:
	if not player.look.disguised() or not _same_room() or absf(player.position.y - position.y) > float(rule.tall): return NAN
	var was: Variant = player.look.get("last")
	if not was is Dictionary or not str((was as Dictionary).get("id", "")).contains("缸"): return NAN
	var at := player.position.x - float(rule.hand)
	if at < home.x + 10.0 or at > home.y: return NAN
	for v: float in _stops(): if absf(v - at) < 10.0: return NAN
	return roundf(at)

func _pose(speed: float) -> String:
	match state:
		NOTICE: return "notice"
		ALERT: return "alert"
		CHASING: return "run"
		SEARCH: return "search"
		BACK: return "walk"
		STUNNED: return "stunned"
	match step:
		SLEEP: return _easing if _easing != "" and _st < 0.5 else "sleep"
		STIR: return "stir"
		WATCH: return "watch"
		PAUSE: return "pause"
		PRE: return "pre"
		TURN: return "turn"
		HOLD, PEEK:
			if kind == "tally" and (_st < LOOK_ROUND or _st > float(rule.hold if step == HOLD else rule.peek) - LOOK_ROUND): return "turn"
		ABOUT: return "about"
		TALLY: return "count"
		PUZZLE: return "scratch" if _st >= float(rule.gasp) and look.book.anims.has("scratch") else "notice"
		SHORT_ONE: return "notice" if _st < float(rule.gasp) else "scratch" if look.book.anims.has("scratch") else "search"
	return "walk" if speed > 0.0 else "idle"

# ---------------------------------------------------------------- 画
## 要画的小方块 [Rect2, Color]，先列好再画（没有窗口的时候也能拿去叠图看）
var dots: Array = []

func _draw_all() -> void:
	list_dots()
	for d in dots: draw_rect(d[0], d[1])

func list_dots() -> void:
	dots.clear()
	_list_sight()
	match state:
		ALERT, CHASING: _mark("!", RED)
		NOTICE: _mark("?", AMBER)
		SEARCH, STUNNED: _mark("?", INK)
		CALM:
			if step == SLEEP and fmod(_clock, 2.0) < 1.3: _mark("z", INK)
			elif step == PUZZLE or step == SHORT_ONE: _mark("?", INK)
			elif step == STIR: _mark(".".repeat(1 + mini(2, int(_st / float(rule.stir) * 3.0))), INK)

## 视线能伸多远（0～1），多明显（0～1）
func _sight() -> Vector2:
	if state == STUNNED: return Vector2.ZERO
	if state != CALM: return Vector2(1.0, 1.0)
	match step:
		SLEEP, TURN: return Vector2.ZERO
		STIR: return Vector2(0.35 * _st / float(rule.stir), 0.6)                          # 预兆：一点点伸出来
		WATCH: return Vector2(clampf(0.35 + _st / 0.25, 0.0, 1.0), 1.0)
		PRE: return Vector2(1.0, 1.0 if fmod(_st, 0.2) < 0.1 else 0.35)                   # 要转头了：一闪一闪
		HOLD: return Vector2(clampf(_st / 0.2, 0.2, 1.0), 1.0)
	return Vector2(1.0, 1.0)

## 三串点从眼睛出去：上沿、正中、下沿。越远越淡，碰到地就停。起疑时从眼睛这头开始一颗颗变色，全变了就是认出来
func _list_sight() -> void:
	var s := _sight()
	if s.x <= 0.0 or not look.has_eyes(): return
	var e: Vector2 = look.eye(facing)
	var reach := float(rule.reach)
	var tilt := tan(deg_to_rad(look.angle()))
	for up in [-0.16, 0.06, 0.30]:
		for i in range(8, int((reach - absf(e.x)) * s.x), 6):
			var p := Vector2(roundf(e.x + i * gaze()), roundf(e.y + i * (up + tilt)))
			if p.y > float(ground_fn.call(position.x + p.x)) - position.y - 1.0: break
			var k := i / reach
			var c := INK
			if plain: pass
			elif state in [ALERT, CHASING]: c = RED
			elif sus > 0.0 and k <= sus: c = AMBER
			var a := lerpf(0.42, 0.16, k) * s.y
			if c != INK: a = lerpf(0.8, 0.45, k)
			dots.append([Rect2(p, Vector2(2, 1)), Color(c, a)])

const MARKS := {
	"!": ["##", "##", "##", "##", "..", "##"],
	"?": [".###.", "#...#", "...#.", "..#..", ".....", "..#.."],
	"z": ["####", "..#.", ".#..", "####"],
	".": ["##...", "##..."], "..": ["##.##...", "##.##..."], "...": ["##.##.##", "##.##.##"],
}

const MARK_GAP := 9                         # 记号底下和头顶（帽子、杆子也算）空几格

func _mark(m: String, c: Color) -> void:
	var rows: Array = MARKS[m]
	var o := Vector2(-3 if m.begins_with(".") else -2 if m != "!" else -1, look.top() - MARK_GAP - rows.size())
	for pass_i in 2:                # 先垫一圈亮的，和背景分开
		for y in rows.size():
			for x in String(rows[y]).length():
				if rows[y][x] != "#": continue
				if pass_i == 0: dots.append([Rect2(o + Vector2(x - 1, y - 1), Vector2(3, 3)), Color8(250, 232, 208)])
				else: dots.append([Rect2(o + Vector2(x, y), Vector2.ONE), c])
