extends CharacterBody2D
## 玩家的移动，不管长什么样：←/→ 走（Shift 快），空格 / Z 跳（松手早跳得低），↑/↓ 在梯子上爬。
## ↓ 只管往下：下梯子、从平台落下去、岔口走下面那条，见 down_does()。
## 会躲的角色（章鱼怪）多一个 X / J：躲，见 _hide_keys()。
## 节点原点 = 脚底。外形是另一个节点（look.gd 的子类），用 set_look() 换；外形能读什么写在 look.gd 开头。

const RUN_SPEED := 150.0
const FAST := 1.5
const ACCEL_TIME := 0.3
const DECEL_TIME := 0.2
const GRAVITY := 980.0
const JUMP_V := 310.0          # 约 49 像素高（比晨矮一点）
const JUMP_CUT := 0.45
const MAX_FALL := 460.0
const COYOTE := 0.1
const BUFFER := 0.12
const CLIMB_SPEED := 72.0
const LIFT_SPEED := 130.0
const MASK_NORMAL := 1 | 2 | 4
const STEP_V := 240.0          # 外形补上高差的快慢（像素 / 秒），和旧工程走台阶一样

var area: Node2D
var sim: Dictionary = {}       # 自测用：非空时代替键盘，键 left/right/up/down/jump/run/hide
var sim_on := false
var _sim_prev: Dictionary = {}
var state := "air"             # ground / air / climb
var ladder: Dictionary = {}
var facing := 1
var slope := 0.0               # 脚下的坡（度），顺着面朝的方向往上是正
var locked := false            # true = 不听按键（躲藏变身、过场）
var frozen := false            # true = 过场里，什么键都不听
var hands := false            # true = 拉着大衣看包（coat.gd）：左右键拿去挑东西，脚不动。不算过场，灯照到照样看见
var lead := 0                  # 过场里自己往哪边走（走到摊前站好）：-1 左 1 右
var brim := false              # true = 手里端着一碗热面，按着 Shift 也跑不快（noodle.gd）
var duck := false              # true = 在摊前蹲着（stall_talk.gd）
var carried := false           # true = 被警察拎着：不走物理，位置由 law.gd 写
var carry_fn: Callable         # 被拖着的时候每帧叫一次：站哪、放哪一格（law.gd 的 _hold_on）
var look: Node2D
var box := RectangleShape2D.new()
var sink := 0.0                # 碰撞盒是平底的，站在陡坡上脚心离坡面有几像素，外形往下贴这么多
var lift := 0.0                # 画面上还差多少像素没跟上（分岔口换路时身子挪了几像素，外形平滑地跟过去）
var coyote_t := 0.0
var buffer_t := 0.0
var drop_t := 0.0
var drop_y := 0.0              # 从多高开始落的
var wait_key := ""             # "up" / "down"：这个键松开以前不抓梯子。刚按 ↑ 进了屋（楼梯就在门边）、刚爬完屋里的一架（另一架就在旁边）
var auto := 0                  # 只按 ↑ / ↓ 上下台阶时，自己往哪边走
var step := {}                 # 正在走的那道台阶：{path, key, in 已经到了它那一头}
var pick := {}                 # 边走边按选好的岔口，见 area.fork_ahead()。按早了记着，走过去才换
var back := {}                 # 按着左右、走过梯子一点点才按的 ↑ / ↓：{key, x} 退回去爬
var was_ground := false
var thru := -1                 # 正从哪道台阶上往下跳
var regrab_t := 0.0            # 从梯子上跳开以后，这么久不再抓
var safe_pos := Vector2.ZERO
var safe_t := 0.0
var wind := 0.0                # 还要蓄力多久才离地（look.jump_delay()）
var stun := 0.0                # 被弹开以后还有多久不听按键
var dir_free := false          # 躲起来以后左右键松开过没有（跑着躲进来、手还没松的不算「一走就出来」）
var on_path := -1              # 同上，但是走动时也一直有（stood 只在真的撞到地面那一帧有，跑起来时断时续）
var stood := -1                # 脚下那条路在 area.floor_paths 里的编号

func _ready() -> void:
	collision_layer = 0
	collision_mask = MASK_NORMAL
	floor_max_angle = deg_to_rad(74.0)
	floor_snap_length = 10.0
	floor_constant_speed = true
	floor_block_on_wall = false
	var cs := CollisionShape2D.new()
	cs.name = "Box"
	cs.shape = box
	add_child(cs)

## 换外形。旧的那个会删掉
func set_look(l: Node2D) -> void:
	if look: look.queue_free()
	look = l
	look.name = "Look"
	look.player = self
	box.size = look.body_size()
	($Box as CollisionShape2D).position = Vector2(0, -box.size.y / 2)
	add_child(look)

## 脚底贴着坡面的那个点
func feet() -> Vector2:
	return position + Vector2(0, sink)

## 脚下前后 12 像素的坡（度），顺着面朝的方向往上是正。比 slope 稳，跨过折角不会跳
func ground_slope() -> float:
	var f := feet()
	var d: float = area.follow(stood, f, -12.0) - area.follow(stood, f, 12.0)
	return rad_to_deg(atan2(d, 24.0)) * facing

## 现在在干什么，给外形挑动画用
func motion() -> String:
	if carried: return "hang"
	if wind > 0.0 or duck and frozen: return "crouch"
	match state:
		"climb": return "climb" if held("up") or held("down") else "hang"
		"air": return "jump" if velocity.y < 0.0 else "fall"
	if axis() != 0 or auto != 0: return "run"
	return "stop" if absf(velocity.x) > 8.0 else "idle"

# 鼠标只给这个角色送按键，不改全局 Input。focus 在每个物理帧开头清掉单次按下。
var pointer_tap := ""
var pointer_hold := ""

# ---------------------------------------------------------------- 输入（键盘、鼠标或自测）
func held(a: String) -> bool:
	if locked or frozen or hands or stun > 0.0: return false
	return _held(a)

var consumed_until := -1

func consume_interaction() -> void:
	consumed_until = Engine.get_physics_frames()+1

func tapped(a: String) -> bool:
	if Engine.get_physics_frames()<=consumed_until: return false
	if locked or frozen or hands or stun > 0.0: return false
	return _tapped(a)

func _held(a: String) -> bool:
	if sim_on: return bool(sim.get(a, false))
	return pointer_hold == a or Input.is_action_pressed(a)

func _tapped(a: String) -> bool:
	if sim_on: return bool(sim.get(a, false)) and not bool(_sim_prev.get(a, false))
	return pointer_tap == a or Input.is_action_just_pressed(a)

func axis() -> int:
	if lead != 0: return lead
	return int(held("right")) - int(held("left"))

# ---------------------------------------------------------------- ↓ 只管往下
## 现在按 ↓ 会怎样（屏幕提示也读这个，两边不会对不上）：
##   "ladder" 站在梯子口、没按左右 → 下梯子
##   "stair"  没按左右，台阶口就在 40 像素以内 → 走下台阶
##   "fork"   在分岔口，还有一条更低的路 → 走下面那条
##   "cross"  平台和别的路打叉的地方，那条就在脚下一点点 → 换到那条上
##   "drop"   平台上，底下有地面 → 落下去
##   ""       什么都不发生（普通地面、底下是空的平台）
func down_does() -> String:
	if state != "ground" or locked or stun > 0.0: return ""
	var dir := axis()
	if dir == 0 and not area.ladder_at(position, 1).is_empty(): return "ladder"
	if dir == 0 and wait_key != "down" and not (area.town and area.town.way_out(feet()) != ""):
		var s: Dictionary = area.step_near(feet(), on_path, "down", facing)
		if not s.is_empty(): return "stair" if s.stairs else "fork"
	if area.fork_other(position, on_path, dir, 1) or dir != 0 and not area.fork_ahead(feet(), on_path, dir, "down").is_empty(): return "fork"
	if area.is_platform(on_path) and area.lower_crossing(feet(), on_path) >= 0: return "cross"
	if area.is_platform(on_path) and (wait_key == "down" or area.town and area.town.indoors(feet())): return ""      # 桥洞里的屋子建在木廊上：屋里不会踩穿地板，门口按 ↓ 是出去
	if area.is_platform(on_path) and not area.on_low_fork(feet(), on_path, dir) and area.floor_below(feet()): return "drop"
	return ""

## 现在按 ↑ 能不能上台阶、走上面："stair" / "fork" / ""（屏幕提示读这个）
func up_does() -> String:
	if state != "ground" or locked or stun > 0.0: return ""
	var dir := axis()
	var s: Dictionary = area.step_near(feet(), on_path, "up", facing) if dir == 0 else area.fork_ahead(feet(), on_path, dir, "up")
	if not s.is_empty(): return "stair" if s.stairs else "fork"
	return "fork" if area.fork_other(position, on_path, dir, -1) else ""

# ---------------------------------------------------------------- 躲
## 躲藏单独一个键（X / J）。脚踩在地上才行，空中、梯子上、蓄力起跳时不能躲。
## 躲好以后再按一次，或者松开过左右再按左右 → 出来（跑着躲进来、手还没松的不算）。
func _hide_keys() -> void:
	if not look.can_hide() or frozen: return
	var dir := int(_held("right")) - int(_held("left"))
	var s: int = look.hide_state()
	if s == look.FREE:
		if tapped("hide") and wind <= 0.0 and state == "ground":
			velocity = Vector2.ZERO
			buffer_t = 0.0
			dir_free = false
			look.hide_now()
	elif s == look.HIDDEN and (_tapped("hide") or (dir != 0 and dir_free)):
		look.come_out()
	if dir == 0: dir_free = true
	locked = look.hide_state() != look.FREE

## 被追上：往 dir 那边弹开。躲到一半的也弹出来
func knock(dir: int) -> void:
	look.cancel_hide()
	locked = false
	wind = 0.0
	ladder = {}
	collision_mask = MASK_NORMAL
	state = "air"
	stun = 0.45
	velocity = Vector2(dir * 190.0, -170.0)

# ---------------------------------------------------------------- 物理
func place(p: Vector2) -> void:
	look.z_index = 0
	look.cancel_hide()
	locked = false
	wind = 0.0
	wait_key = ""
	step = {}
	pick = {}
	back = {}
	auto = 0
	thru = -1
	stun = 0.0
	sink = 0.0
	position = p
	velocity = Vector2.ZERO
	state = "air"
	ladder = {}
	collision_mask = MASK_NORMAL
	stood = -1
	on_path = -1
	lift = 0.0
	safe_pos = p
	safe_t = 0.0

## 绕了一整圈：挪到另一头一模一样的地方，走着的接着走
func hop_ring(dx: float) -> void:
	position.x += dx
	safe_pos.x += dx
	stood = area.twin_path(stood, dx)
	on_path = area.twin_path(on_path, dx)

func _physics_process(dt: float) -> void:
	if area == null: return
	stun = maxf(stun - dt, 0.0)
	if carried:
		velocity = Vector2.ZERO
		wind = 0.0
		ladder = {}
		state = "air"
		if sim_on: _sim_prev = sim.duplicate()
		look.position.y = 0.0
		look.z_index = 0
		if carry_fn.is_valid(): carry_fn.call()
		return
	_hide_keys()
	if state == "climb":
		_climb(dt)
	else:
		_move(dt)
	if sim_on: _sim_prev = sim.duplicate()
	var n := get_floor_normal() if state == "ground" else Vector2.UP
	slope = -rad_to_deg(asin(clampf(n.x * facing, -1.0, 1.0)))
	lift = move_toward(lift, 0.0, STEP_V * dt)
	var sank := sink
	sink = clampf(area.foot_y(stood if stood >= 0 else on_path, position) - position.y, 0.0, 16.0) if state == "ground" else 0.0
	if (state == "ground") != was_ground: lift += sank - sink          # 陡坡上离地、落地：贴坡的那几像素慢慢收，脚不闪一下
	was_ground = state == "ground"
	if look:
		if state != "air": look.z_index = area.crossing_z(on_path, position.x) if state == "ground" else 0
		look.position.y = roundf(lift + sink)
		look.tick(dt)

func _move(dt: float) -> void:
	if wait_key != "" and not _held(wait_key): wait_key = ""
	var dir := axis()
	if stun > 0.0: dir = 0
	_choose(dir)
	auto = 0
	var walking := not step.is_empty()        # 上一帧就在走台阶了：路过的梯子不抓
	if not back.is_empty(): dir = int(signf(back.x - position.x))
	elif dir == 0 and stun <= 0.0:
		auto = _steps()
		dir = auto
	var fast := FAST if held("run") and not brim else 1.0
	var speed := RUN_SPEED * fast
	var target := dir * speed
	var rate := (RUN_SPEED / ACCEL_TIME) if dir != 0 else (RUN_SPEED / DECEL_TIME)
	if dir != 0 and signf(velocity.x) != float(dir) and absf(velocity.x) > 1.0: rate *= 2.0
	if stun > 0.0: rate = 200.0
	velocity.x = move_toward(velocity.x, target, rate * fast * dt)
	if dir != 0: facing = dir

	# 梯子：走到梯子跟前按着 ↑ / ↓ 就抓住。按着左右、又是在岔口选路的时候不抓
	regrab_t = maxf(regrab_t - dt, 0.0)
	for d in [-1, 1]:
		var key := "up" if d < 0 else "down"
		if wait_key == key or regrab_t > 0.0 or pick.get("key", "") == key and absf(pick.x - position.x) <= 16.0 or area.is_stairs(on_path) and (axis() != 0 or walking): continue
		if held(key):
			var l: Dictionary = area.ladder_at(position, d)
			if not l.is_empty():
				_grab(l)
				return

	var on_floor := is_on_floor()
	coyote_t = COYOTE if on_floor else maxf(coyote_t - dt, 0.0)
	buffer_t = BUFFER if tapped("jump") else maxf(buffer_t - dt, 0.0)
	drop_t = maxf(drop_t - dt, 0.0)
	if position.y > drop_y + 14.0: drop_t = 0.0        # 已经离开原来那层：下面隔得近的平台要接得住

	if buffer_t > 0.0 and on_floor and held("down") and area.is_stairs(on_path) and area.floor_below(feet()):      # 台阶上按着 ↓ 跳：穿下去
		thru = on_path
		step = {}
		drop_t = 0.25
		drop_y = position.y
		position.y += 2.0
		buffer_t = 0.0
		coyote_t = 0.0
		on_floor = false
	elif tapped("down") and on_floor and down_does() == "drop":
		drop_t = 0.25
		drop_y = position.y
		position.y += 2.0
		wind = 0.0
		buffer_t = 0.0
		coyote_t = 0.0
	elif tapped("down") and on_floor and down_does() == "cross":
		on_path = area.lower_crossing(feet(), on_path)
		_board(on_path)
		stood = on_path
		drop_t = 0.1               # 上面那条这一帧还挡着，先不理平台
		drop_y = position.y
	if buffer_t > 0.0 and coyote_t > 0.0:
		if look.jump_delay() > 0.0:
			if wind <= 0.0: wind = look.jump_delay() + dt
		else:
			velocity.y = -JUMP_V
			step = {}
		buffer_t = 0.0
		coyote_t = 0.0
	if wind > 0.0:
		wind -= dt
		if wind <= 0.0:
			velocity.y = -JUMP_V
			coyote_t = 0.0
	if velocity.y < 0.0 and not held("jump") and stun <= 0.0:
		velocity.y = maxf(velocity.y, -JUMP_V * JUMP_CUT)
	velocity.y = minf(velocity.y + GRAVITY * dt, MAX_FALL)
	if on_floor and velocity.y > 0.0: velocity.y = 0.0
	# 落的头 0.1 秒（约 7 像素）连台阶也不挡：平台接着台阶的地方，脚后跟会搭在台阶上落不下去
	collision_mask = MASK_NORMAL & ~(5 if drop_t > 0.15 else 4 if drop_t > 0.0 else 0)
	if thru >= 0 and (position.y > drop_y + 24.0 or on_floor and drop_t <= 0.0): thru = -1
	area.pass_crossings(position, on_path if on_floor and velocity.y >= 0.0 else -1, thru)
	# 自己走着台阶快到头、松劲刹车的那几帧：按着的 ↑ / ↓ 是「走到头」，不是「在岔口换一条」。
	# 不然离桥头还有十来像素就被换到桥面上，桥面比脚高十几像素，两条都踩不住，从中间掉下去
	var going: bool = dir == 0 and step.get("in", false) and on_path in [-1, step.path]
	var hop: int = area.update_forks(position + Vector2(0, sink), stood if stood >= 0 else on_path, held("up") and not going, held("down") and not going, pick, velocity.y > 0.0 and thru < 0, dir)
	if hop >= 0:
		_board(hop)
		on_path = hop          # 这一帧多半还没撞到新的那条，不记下来的话下一帧又被拉回旧的
	move_and_slide()
	stood = -1
	for i in get_slide_collision_count():
		var body := get_slide_collision(i).get_collider() as Node
		if body and body.has_meta("path"):
			stood = int(body.get_meta("path"))
			break
	state = "ground" if is_on_floor() else "air"
	on_path = stood if stood >= 0 else area.path_under(position, on_path) if state == "ground" else -1

	# 掉出区域：回到最后站稳的地方
	if state == "ground":
		safe_t += dt
		if safe_t > 0.25 and absf(velocity.x) < RUN_SPEED * 2.0: safe_pos = position
	else:
		safe_t = 0.0
	if state == "air" and area.fallen(position, safe_pos):
		place(safe_pos)

## 边走边按 ↑ / ↓：记住要走哪条。掉头、停下来、走过去太远就不算了
func _choose(dir: int) -> void:
	for key in ["up", "down"]:
		if dir == 0 or not held(key) or held("up") == held("down"): continue
		var a: Dictionary = area.fork_ahead(feet() if state == "ground" else position, on_path, dir, key)
		if not a.is_empty() and a.fork != pick.get("fork", -1): pick = a
		elif pick.is_empty() and tapped(key) and state == "ground":
			var l: Dictionary = area.ladder_near(feet(), on_path, -1 if key == "up" else 1, 24.0)
			if not l.is_empty() and (l.x - position.x) * dir < -7.0 and (key == "up" or not area.is_platform(on_path)): back = {"key": key, "x": l.x}
	if not pick.is_empty():
		var gone: float = (position.x - pick.x) * pick.dir
		if state == "air": pick["air"] = true
		if dir == -pick.dir or gone > (100.0 if pick.has("air") else 40.0) or gone < -64.0 or dir == 0 and absf(velocity.x) < 10.0: pick = {}
	if not back.is_empty() and (not held(back.key) or absf(back.x - position.x) > 60.0): back = {}

## 只按 ↑ / ↓：上下台阶、走去爬梯子，返回自己往哪边走。松开就停；到了那一头就停，松开再按才接着走
func _steps() -> int:
	var key := "up" if held("up") else "down"
	if held("up") == held("down") or key == wait_key or wind > 0.0:
		step = {}
		return 0
	# 上陡台阶时身子会离地一帧两帧：脚还在正走着的那道边上，就当没离开，接着走。不然一帧地上一帧空中，走着走着就停在半腰。跳起来、穿下去的已经把 step 清掉了
	var mine := on_path
	if mine < 0 and step.get("in", false) and step.key == key:
		var gap: float = area.path_y(step.path, position.x, INF) - position.y
		if gap >= -8.0 and gap <= 16.0: mine = step.path
	if not is_on_floor() and mine < 0:
		step = {}
		return 0
	if step.is_empty() and not area.ladder_at(position, -1 if key == "up" else 1).is_empty(): return 0      # 就站在梯子跟前：梯子先
	var f := feet()
	var on: bool = area.is_stairs(mine) or step.get("path", -2) == mine and step.key == key
	if step.get("in", false) and step.path != mine and absf(area.step_end(step.path, "down" if key == "up" else "up").x - f.x) < 14.0: on = false      # 刚迈上去，脚跟还搭着旁边那条
	if on:
		var end: Vector2 = area.step_end(mine, key)
		var left := end.x - f.x
		var next: Dictionary = area.step_near(end, mine, key, facing, mine)
		if not next.is_empty() and next.pos.distance_to(end) > 2.0: next = {}
		if absf(left) > 3.0:
			var brake := velocity.x * velocity.x * DECEL_TIME / (2.0 * RUN_SPEED)
			step = {"path": mine, "key": key, "in": true}
			return int(signf(left)) if absf(left) > brake + 1.0 or not next.is_empty() else 0
		if next.is_empty():
			if absf(velocity.x) < 20.0:
				wait_key = key                      # 到了：键不松，不顺手去爬旁边的梯子
				step = {}
			return 0
	var s: Dictionary = area.step_near(f, mine, key, facing, mine if on else -1, step.get("path", -1))
	var l: Dictionary = area.ladder_near(f, mine, -1 if key == "up" else 1, area.STEP_NEAR if key == "up" or not area.is_platform(mine) else 0.0)
	if not l.is_empty() and (s.is_empty() or absf(l.x - f.x) <= absf(s.pos.x - f.x)) and not step.get("in", false):
		return int(signf(l.x - f.x)) if absf(l.x - f.x) > 2.0 else 0
	if s.is_empty():
		step = {}
		return 0
	if step.get("path", -1) != s.path: step = {"path": s.path, "key": key, "in": false}
	var dx: float = s.pos.x - f.x
	if absf(dx) <= 3.0 or dx * s.dir < 0.0 and absf(dx) <= 11.0: step["in"] = true
	if step["in"]: return s.dir
	if dx * s.dir < 0.0 and absf(dx) - 8.0 <= velocity.x * velocity.x * DECEL_TIME / (2.0 * RUN_SPEED) and velocity.x * dx > 0.0: return 0      # 到了要掉头：先慢下来，别冲过去
	return int(signf(dx))

## 把脚接到第 idx 条路上（只差几像素），外形从原来的高度平滑跟过去。碰撞盒是平底的，要让两个底角都不陷进坡里。
func _board(idx: int) -> void:
	var feet := position.y + sink
	var y: float = area.path_y(idx, position.x, feet)
	var half := box.size.x / 2
	position.y = minf(y, minf(area.path_y(idx, position.x - half, y), area.path_y(idx, position.x + half, y))) - 0.5
	lift += feet - y
	velocity.y = 0.0

func _grab(l: Dictionary) -> void:
	ladder = l
	step = {}
	pick = {}
	back = {}
	auto = 0
	state = "climb"
	wind = 0.0
	collision_mask = 0
	velocity = Vector2.ZERO
	position.x = area.ladder_x(l, position.y)

func _climb(dt: float) -> void:
	var top: Vector2 = ladder.top
	var bottom: Vector2 = ladder.bottom
	var speed := LIFT_SPEED if ladder.kind == "lift" else CLIMB_SPEED
	var d := int(held("down")) - int(held("up"))
	position.y += d * speed * dt
	position.x = area.ladder_x(ladder, clampf(position.y, top.y, bottom.y))
	if tapped("jump"):
		regrab_t = 0.25
		_release(Vector2(axis() * RUN_SPEED * 0.6, -JUMP_V * 0.6))
		return
	if position.y <= top.y:
		if ladder.get("top_floor", true):
			position = top + Vector2(0, -0.5)
			wait_key = "up"          # 到了一层就停住，手松开再按才接着爬：不然井里半路的小洞、地窖上面的二楼都会一路爬过头
			_release(Vector2.ZERO)
		else:
			position.y = top.y
	elif position.y >= bottom.y:
		if ladder.get("bottom_floor", true):
			position = bottom + Vector2(0, -0.5)
			wait_key = "down"
			_release(Vector2.ZERO)
		else:
			position.y = bottom.y

func _release(vel: Vector2) -> void:
	ladder = {}
	state = "air"
	collision_mask = MASK_NORMAL
	velocity = vel
