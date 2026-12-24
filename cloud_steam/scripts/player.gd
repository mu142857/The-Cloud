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
var lead := 0                  # 过场里自己往哪边走（走到摊前站好）：-1 左 1 右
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
	if wind > 0.0: return "crouch"
	match state:
		"climb": return "climb" if held("up") or held("down") else "hang"
		"air": return "jump" if velocity.y < 0.0 else "fall"
	if axis() != 0: return "run"
	return "stop" if absf(velocity.x) > 8.0 else "idle"

# ---------------------------------------------------------------- 输入（键盘或自测）
func held(a: String) -> bool:
	if locked or frozen or stun > 0.0: return false
	return _held(a)

func tapped(a: String) -> bool:
	if locked or frozen or stun > 0.0: return false
	return _tapped(a)

func _held(a: String) -> bool:
	if sim_on: return bool(sim.get(a, false))
	return Input.is_action_pressed(a)

func _tapped(a: String) -> bool:
	if sim_on: return bool(sim.get(a, false)) and not bool(_sim_prev.get(a, false))
	return Input.is_action_just_pressed(a)

func axis() -> int:
	if lead != 0: return lead
	return int(held("right")) - int(held("left"))

# ---------------------------------------------------------------- ↓ 只管往下
## 现在按 ↓ 会怎样（屏幕提示也读这个，两边不会对不上）：
##   "ladder" 站在梯子口、没按左右 → 下梯子
##   "fork"   在分岔口，还有一条更低的路 → 走下面那条
##   "cross"  平台和别的路打叉的地方，那条就在脚下一点点 → 换到那条上
##   "drop"   平台上，底下有地面 → 落下去
##   ""       什么都不发生（普通地面、底下是空的平台）
func down_does() -> String:
	if state != "ground" or locked or stun > 0.0: return ""
	var dir := axis()
	if dir == 0 and not area.ladder_at(position, 1).is_empty(): return "ladder"
	if area.fork_other(position, on_path, dir, 1): return "fork"
	if area.is_platform(on_path) and area.lower_crossing(feet(), on_path) >= 0: return "cross"
	if area.is_platform(on_path) and (wait_key == "down" or area.town and area.town.indoors(feet())): return ""      # 桥洞里的屋子建在木廊上：屋里不会踩穿地板，门口按 ↓ 是出去
	if area.is_platform(on_path) and not area.on_low_fork(feet(), on_path, dir) and area.floor_below(feet()): return "drop"
	return ""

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
	look.cancel_hide()
	locked = false
	wind = 0.0
	wait_key = ""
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
	sink = clampf(area.foot_y(stood if stood >= 0 else on_path, position) - position.y, 0.0, 16.0) if state == "ground" else 0.0
	if look:
		look.position.y = roundf(lift + sink)
		look.tick(dt)

func _move(dt: float) -> void:
	var dir := axis()
	if stun > 0.0: dir = 0
	var speed := RUN_SPEED * (FAST if held("run") else 1.0)
	var target := dir * speed
	var rate := (RUN_SPEED / ACCEL_TIME) if dir != 0 else (RUN_SPEED / DECEL_TIME)
	if dir != 0 and signf(velocity.x) != float(dir) and absf(velocity.x) > 1.0: rate *= 2.0
	if stun > 0.0: rate = 200.0
	velocity.x = move_toward(velocity.x, target, rate * (FAST if held("run") else 1.0) * dt)
	if dir != 0: facing = dir

	# 梯子：没按左右时，站在梯子上按 ↑ / ↓ 抓住（按着左右时 ↑ / ↓ 是在分岔口选路）
	if wait_key != "" and not _held(wait_key): wait_key = ""
	for d in ([-1, 1] if dir == 0 else []):
		if wait_key == ("up" if d < 0 else "down"): continue
		if held("up" if d < 0 else "down"):
			var l: Dictionary = area.ladder_at(position, d)
			if not l.is_empty():
				_grab(l)
				return

	var on_floor := is_on_floor()
	coyote_t = COYOTE if on_floor else maxf(coyote_t - dt, 0.0)
	buffer_t = BUFFER if tapped("jump") else maxf(buffer_t - dt, 0.0)
	drop_t = maxf(drop_t - dt, 0.0)
	if position.y > drop_y + 14.0: drop_t = 0.0        # 已经离开原来那层：下面隔得近的平台要接得住

	if tapped("down") and on_floor and down_does() == "drop":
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
	area.pass_crossings(position, on_path if on_floor and velocity.y >= 0.0 else -1)
	var hop: int = area.update_forks(position + Vector2(0, sink), stood if stood >= 0 else on_path, held("up"), held("down"))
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
	if position.y > area.size_px.y + 80.0:
		place(safe_pos)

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
