extends CharacterBody2D
## 晨：横版物理移动。←/→ 走（Shift 快），空格 / Z 跳（松手早跳得低），↑/↓ 在梯子上爬，↓+跳 从平台落下。
## 节点原点 = 脚底。精灵和动画时长照旧工程 ../云/scripts/chen.gd：动画永远 100ms 一帧，快慢只改移动速度。
##
## 缺的动作（以后要请奥斯卡画）：跳起 / 下落、爬梯。现在跳和落借走路的一帧，爬梯借待机帧。

const SHEET := preload("res://art/chen/chen_oscar.png")
const FRAME := Vector2i(68, 60)
const ANIMS := {
	"run": {"frames": [18, 19, 20, 21, 22, 23], "foot_y": 57},
	"run_start": {"frames": [15, 16, 17], "loop": false, "then": "run", "foot_y": 56},
	"run_stop": {"frames": [24, 25], "loop": false, "then": "idle", "foot_y": 57},
	"idle": {"frames": [7, 8, 9, 10], "foot_y": 56},
	"idle_eye": {"frames": [11, 12, 13, 14], "ms": [100, 100, 700, 100], "loop": false, "then": "idle", "foot_y": 56},
	"jump": {"frames": [19], "foot_y": 57},
	"fall": {"frames": [22], "foot_y": 57},
	"climb": {"frames": [7], "foot_y": 56},
}
const FOOT_X := 28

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

var area: Node2D
var sim: Dictionary = {}       # 自测用：非空时代替键盘，键 left/right/up/down/jump/run
var sim_on := false
var _sim_prev: Dictionary = {}
var state := "air"             # ground / air / climb
var ladder: Dictionary = {}
var facing := 1
var sprite := Sprite2D.new()
var anim := "idle"
var anim_i := 0
var anim_t := 0.0
var blink_t := 3.0
var coyote_t := 0.0
var buffer_t := 0.0
var drop_t := 0.0
var safe_pos := Vector2.ZERO
var safe_t := 0.0
var stood := -1                # 脚下那条路在 area.floor_paths 里的编号

func _ready() -> void:
	collision_layer = 0
	collision_mask = MASK_NORMAL
	floor_max_angle = deg_to_rad(74.0)
	floor_snap_length = 10.0
	floor_constant_speed = true
	floor_block_on_wall = false
	var cs := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = Vector2(10, 40)
	cs.shape = rect
	cs.position = Vector2(0, -20)
	add_child(cs)
	sprite.texture = SHEET
	sprite.centered = false
	sprite.region_enabled = true
	add_child(sprite)
	_show_frame()

# ---------------------------------------------------------------- 输入（键盘或自测）
func held(a: String) -> bool:
	if sim_on: return bool(sim.get(a, false))
	return Input.is_action_pressed(a)

func tapped(a: String) -> bool:
	if sim_on: return bool(sim.get(a, false)) and not bool(_sim_prev.get(a, false))
	return Input.is_action_just_pressed(a)

func axis() -> int:
	return int(held("right")) - int(held("left"))

# ---------------------------------------------------------------- 物理
func place(p: Vector2) -> void:
	position = p
	velocity = Vector2.ZERO
	state = "air"
	ladder = {}
	collision_mask = MASK_NORMAL
	stood = -1
	safe_pos = p
	safe_t = 0.0

func _physics_process(dt: float) -> void:
	if area == null: return
	if state == "climb":
		_climb(dt)
	else:
		_move(dt)
	if sim_on: _sim_prev = sim.duplicate()
	_animate(dt)

func _move(dt: float) -> void:
	var dir := axis()
	var speed := RUN_SPEED * (FAST if held("run") else 1.0)
	var target := dir * speed
	var rate := (RUN_SPEED / ACCEL_TIME) if dir != 0 else (RUN_SPEED / DECEL_TIME)
	if dir != 0 and signf(velocity.x) != float(dir) and absf(velocity.x) > 1.0: rate *= 2.0
	velocity.x = move_toward(velocity.x, target, rate * (FAST if held("run") else 1.0) * dt)
	if dir != 0: facing = dir

	# 梯子：没按左右时，站在梯子上按 ↑ / ↓ 抓住（按着左右时 ↑ / ↓ 是在分岔口选路）
	for d in ([-1, 1] if dir == 0 else []):
		if held("up" if d < 0 else "down"):
			var l: Dictionary = area.ladder_at(position, d)
			if not l.is_empty():
				_grab(l)
				return

	var on_floor := is_on_floor()
	coyote_t = COYOTE if on_floor else maxf(coyote_t - dt, 0.0)
	buffer_t = BUFFER if tapped("jump") else maxf(buffer_t - dt, 0.0)
	drop_t = maxf(drop_t - dt, 0.0)
	collision_mask = MASK_NORMAL & ~(4 if drop_t > 0.0 else 0)

	if buffer_t > 0.0 and coyote_t > 0.0:
		if held("down") and _on_platform():
			drop_t = 0.25
			position.y += 2.0
		else:
			velocity.y = -JUMP_V
		buffer_t = 0.0
		coyote_t = 0.0
	if velocity.y < 0.0 and not held("jump"):
		velocity.y = maxf(velocity.y, -JUMP_V * JUMP_CUT)
	velocity.y = minf(velocity.y + GRAVITY * dt, MAX_FALL)
	if on_floor and velocity.y > 0.0: velocity.y = 0.0
	area.update_forks(position, stood, held("up"), held("down"))
	move_and_slide()
	stood = -1
	for i in get_slide_collision_count():
		var body := get_slide_collision(i).get_collider() as Node
		if body and body.has_meta("path"):
			stood = int(body.get_meta("path"))
			break
	state = "ground" if is_on_floor() else "air"

	# 掉出区域：回到最后站稳的地方
	if state == "ground":
		safe_t += dt
		if safe_t > 0.25 and absf(velocity.x) < RUN_SPEED * 2.0: safe_pos = position
	else:
		safe_t = 0.0
	if position.y > area.size_px.y + 80.0:
		place(safe_pos)

func _on_platform() -> bool:
	for i in get_slide_collision_count():
		var c := get_slide_collision(i)
		var body := c.get_collider() as CollisionObject2D
		if body and body.collision_layer & 4: return true
	return false

func _grab(l: Dictionary) -> void:
	ladder = l
	state = "climb"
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
			_release(Vector2.ZERO)
		else:
			position.y = top.y
	elif position.y >= bottom.y:
		if ladder.get("bottom_floor", true):
			position = bottom + Vector2(0, -0.5)
			_release(Vector2.ZERO)
		else:
			position.y = bottom.y

func _release(vel: Vector2) -> void:
	ladder = {}
	state = "air"
	collision_mask = MASK_NORMAL
	velocity = vel

# ---------------------------------------------------------------- 动画（100ms 一帧）
func _set_anim(n: String) -> void:
	if anim == n: return
	anim = n
	anim_i = 0
	anim_t = 0.0

func _animate(dt: float) -> void:
	var moving := absf(velocity.x) > 8.0
	var want := axis() != 0
	match state:
		"climb": _set_anim("climb")
		"air": _set_anim("jump" if velocity.y < 0.0 else "fall")
		_:
			if want:
				if anim not in ["run", "run_start"]: _set_anim("run_start")
			elif moving:
				if anim in ["run", "run_start"]: _set_anim("run_stop")
			elif anim not in ["idle", "idle_eye", "run_stop"]:
				_set_anim("idle")
	if anim == "idle":
		blink_t -= dt
		if blink_t <= 0.0:
			blink_t = randf_range(2.5, 5.0)
			if randf() < 0.25: _set_anim("idle_eye")
	var spec: Dictionary = ANIMS[anim]
	var frames: Array = spec.frames
	var ms = spec.get("ms", 100)
	var dur := (float(ms[anim_i]) if ms is Array else float(ms)) / 1000.0
	anim_t += dt
	if anim_t >= dur:
		anim_t -= dur
		anim_i += 1
		if anim_i >= frames.size():
			if spec.get("loop", true):
				anim_i = 0
			else:
				anim_i = frames.size() - 1
				if spec.has("then"): _set_anim(str(spec.then))
	_show_frame()

func _show_frame() -> void:
	var spec: Dictionary = ANIMS[anim]
	var f: int = spec.frames[mini(anim_i, spec.frames.size() - 1)]
	sprite.region_rect = Rect2(f * FRAME.x, 0, FRAME.x, FRAME.y)
	sprite.flip_h = facing < 0
	sprite.offset = Vector2(-(FRAME.x - FOOT_X) if sprite.flip_h else -FOOT_X, -int(spec.foot_y))
