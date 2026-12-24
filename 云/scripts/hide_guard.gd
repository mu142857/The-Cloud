extends Node2D
## 躲藏原型里的巡逻人（2026-12-23）：来回走，前面一片淡红色的视线（docs/小偷玩法_设计.md 第三节「追逐」，作者定的）。
##   看到没伪装的章鱼 → 「!」，追；追上了发 caught（以后这里接 QTE 挣脱，另一个线程在做，这里只愣 1.6 秒放她走）。
##   追着追着人没了（躲好了 / 跑远了）→ 走到最后看见她的地方，「?」左右看两眼，回去巡逻。
## 图借河流篇现成的人（art/characters/keeper、postman），100ms 一帧。

signal caught

const RANGE := 128.0                # 视线多远
const EYE_Y := -40.0
const WALK := 26.0
const CHASE := 74.0                 # 比她跑（150）慢，跑得掉
const NEAR := 20.0                  # 贴这么近，背对着也会发现
const LOSE := 210.0
const RED := Color(1.0, 0.36, 0.34)

enum { PATROL, REST, ALERT, CHASING, SEARCH, STUNNED }

var octo: Node2D
var ground_fn: Callable
var sheet: Texture2D
var home := Vector2(0, 0)           # 巡逻的左右两头
var state := PATROL
var facing := 1
var _spr := Sprite2D.new()
var _cone := Node2D.new()
var _x := 0.0
var _t := 0.0
var _clock := 0.0
var _last_x := 0.0
var _mark := ""
var _heat := 0.0                    # 视线有多红


func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_x = position.x
	_cone.draw.connect(_draw_cone)
	add_child(_cone)
	_spr.texture = sheet
	_spr.centered = false
	_spr.region_enabled = true
	add_child(_spr)
	draw.connect(_draw_mark)
	_spr.show_behind_parent = true
	_cone.show_behind_parent = true


## 这个位置看不看得见（不管她是不是伪装着）
func in_sight(x: float) -> bool:
	if state == STUNNED:
		return false
	var d := (x - _x) * facing
	return absf(x - _x) < NEAR or (d > 0.0 and d < RANGE)


func _sees() -> bool:
	return not octo.disguised() and in_sight(octo.position.x)


func _go(s: int) -> void:
	state = s
	_t = 0.0
	_mark = {ALERT: "!", CHASING: "!", SEARCH: "?", STUNNED: "?"}.get(s, "")
	queue_redraw()


func _process(delta: float) -> void:
	_t += delta
	_clock += delta
	var ox: float = octo.position.x
	var speed := 0.0
	match state:
		PATROL, REST, SEARCH:
			if _sees():
				facing = 1 if ox > _x else -1
				_go(ALERT)
			elif state == PATROL:
				speed = WALK
				if _x > home.y and facing > 0 or _x < home.x and facing < 0:
					_go(REST)
			elif state == REST:
				if _t > 1.4:
					facing = -1 if _x > (home.x + home.y) * 0.5 else 1
					_go(PATROL)
			else:
				var d := _last_x - _x
				if absf(d) > 26.0 and _t < 3.0:
					facing = 1 if d > 0.0 else -1
					speed = WALK * 1.6
				else:
					if _t < 3.0:
						_t = 3.0
					var k := int((_t - 3.0) / 0.8)       # 停下，左右看
					if k >= 3:
						facing = 1 if _x < (home.x + home.y) * 0.5 else -1
						_go(PATROL)
					elif k == 1 and _t - 3.0 - delta < 0.8 or k == 2 and _t - 3.0 - delta < 1.6:
						facing = -facing
		ALERT:
			_last_x = ox
			if _t > 0.45:
				_go(CHASING)
		CHASING:
			if octo.disguised() or absf(ox - _x) > LOSE:
				_go(SEARCH)
			else:
				_last_x = ox
				facing = 1 if ox > _x else -1
				speed = CHASE
				if absf(ox - _x) < 15.0:
					caught.emit()
					_go(STUNNED)
		STUNNED:
			if _t > 1.6:
				_go(CHASING if _sees() else SEARCH)
	_x += facing * speed * delta
	position = Vector2(roundf(_x), roundf(float(ground_fn.call(_x))) + 1)
	_heat = move_toward(_heat, 1.0 if state in [ALERT, CHASING] else 0.0, delta * 4.0)
	var f := int(_clock / 0.1)
	var k: int = 4 + f % 6 if speed > 0.0 else (f / 2) % 4
	_spr.region_rect = Rect2(k * 40, 0, 40, 52)
	_spr.flip_h = facing < 0
	_spr.position = Vector2(-16 if facing > 0 else -23, -52)
	_cone.visible = state != STUNNED
	_cone.queue_redraw()


## 一列一列画的淡红色扇形：硬边、分三档变淡，不做渐变
func _draw_cone() -> void:
	var a := lerpf(0.13, 0.24, _heat)
	for i in range(6, int(RANGE), 2):
		var t := i / RANGE
		var up := roundf(EYE_Y - 24.0 * t)
		var gy := roundf(float(ground_fn.call(position.x + i * facing))) + 1 - position.y
		var dn := minf(roundf(EYE_Y + 62.0 * t), gy)
		var k := 1.0 if t < 0.45 else (0.72 if t < 0.78 else 0.45)
		_cone.draw_rect(Rect2(i if facing > 0 else -i - 2, up, 2, dn - up), Color(RED, a * k))


func _draw_mark() -> void:
	if _mark == "":
		return
	var c := Color("#e8b860") if _mark == "?" else Color("#f07a68")
	var rows: Array = ["##", "##", "##", "##", "..", "##"] if _mark == "!" else [".###.", "#...#", "...#.", "..#..", ".....", "..#.."]
	var o := Vector2(-1 if _mark == "!" else -2, -62)
	for pass_i in 2:                # 先垫一圈暗的，亮背景上也看得清
		for y in rows.size():
			for x in String(rows[y]).length():
				if rows[y][x] == "#":
					if pass_i == 0:
						draw_rect(Rect2(o + Vector2(x - 1, y - 1), Vector2(3, 3)), Color("#1c1a2a"))
					else:
						draw_rect(Rect2(o + Vector2(x, y), Vector2.ONE), c)
