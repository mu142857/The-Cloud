extends CharacterBody2D
## 定调试走用的走路：只有左右走、Shift 快走、跳。数和 player.gd 一样（抄的，不碰那边），没有碰撞，脚下就是一条线。
## 写成 CharacterBody2D 只是因为 look.gd 要这个类型。position 是屏幕上的脚底，由 sand_look.gd 每帧摆；at 才是在场景里走到哪。

const RUN_SPEED := 150.0
const FAST := 1.5
const ACCEL_TIME := 0.3
const DECEL_TIME := 0.2
const GRAVITY := 980.0
const JUMP_V := 310.0
const JUMP_CUT := 0.45
const MAX_FALL := 460.0
const BUFFER := 0.12
const KEYS := {"left": [KEY_LEFT, KEY_A], "right": [KEY_RIGHT, KEY_D], "jump": [KEY_SPACE, KEY_Z, KEY_K, KEY_UP, KEY_W], "run": [KEY_SHIFT]}

var at := Vector2.ZERO           # x：主层开头那屏的坐标；y：屏幕上的高度
var ground_fn: Callable          # (x) -> 那里的地面在屏幕上多高
var bounds := Vector2(-460, 940)
var facing := 1
var state := "ground"
var ladder := {}
var sim := {}                    # 自测用：非空时代替键盘
var sim_on := false
var look: Node2D
var _wind := 0.0
var _buffer := 0.0
var _was := false

func set_look(l: Node2D) -> void:
	look = l
	look.player = self
	add_child(look)

func held(a: String) -> bool:
	if sim_on: return bool(sim.get(a, false))
	return KEYS.get(a, []).any(func(k): return Input.is_physical_key_pressed(k))

func axis() -> int:
	return int(held("right")) - int(held("left"))

func motion() -> String:
	if _wind > 0.0: return "crouch"
	if state == "air": return "jump" if velocity.y < 0.0 else "fall"
	if axis() != 0: return "run"
	return "stop" if absf(velocity.x) > 8.0 else "idle"

func feet() -> Vector2:
	return at

func ground_slope() -> float:
	return rad_to_deg(atan2(float(ground_fn.call(at.x - 12.0)) - float(ground_fn.call(at.x + 12.0)), 24.0)) * facing

func step(dt: float) -> void:
	var dir := axis()
	var fast := FAST if held("run") else 1.0
	var rate := (RUN_SPEED / ACCEL_TIME) if dir != 0 else (RUN_SPEED / DECEL_TIME)
	if dir != 0 and signf(velocity.x) != float(dir) and absf(velocity.x) > 1.0: rate *= 2.0
	velocity.x = move_toward(velocity.x, dir * RUN_SPEED * fast, rate * fast * dt)
	if dir != 0: facing = dir
	at.x += velocity.x * dt
	if at.x < bounds.x or at.x > bounds.y:
		at.x = clampf(at.x, bounds.x, bounds.y)
		velocity.x = 0.0
	var jump := held("jump")
	_buffer = BUFFER if jump and not _was else maxf(_buffer - dt, 0.0)
	_was = jump
	if _buffer > 0.0 and state == "ground" and _wind <= 0.0:
		_wind = look.jump_delay() + dt
		_buffer = 0.0
	if _wind > 0.0:
		_wind -= dt
		if _wind <= 0.0:
			velocity.y = -JUMP_V
			state = "air"
	var g := float(ground_fn.call(at.x))
	if state == "air":
		if velocity.y < 0.0 and not jump: velocity.y = maxf(velocity.y, -JUMP_V * JUMP_CUT)
		velocity.y = minf(velocity.y + GRAVITY * dt, MAX_FALL)
		at.y += velocity.y * dt
		if at.y >= g and velocity.y > 0.0:
			state = "ground"
			velocity.y = 0.0
	if state == "ground": at.y = g
	look.tick(dt)
