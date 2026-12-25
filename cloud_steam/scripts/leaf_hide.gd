extends Node2D
## 葡萄桥上四张能躲人的叶帘（沟坐标，和 slider.gd 一样）。law.gd 跟着滑子一起建，滑子来问 covers()、stirs()。
## 图和表 → art/newlook/lianggou/叶帘/，每张前后两层：晃 循环放，抖 放一遍，最后一格接 晃 的第 0 格。
## 她松开左右、停在帘子跟前：自己走到正中，只露一双眼睛。站着不动，灯照着也不算看见。
## 钻进来、在里头一动、走出去，叶子都抖一遍；滑子正好照着就停下来多看一眼。

const KIT := "res://art/newlook/lianggou/叶帘/"
const NEAR := 24.0                     # 离正中这么近就碰着叶子了
const PULL := 14.0                     # 照这个劲头停下来，离正中这么近，就算她要躲进来
const BRAKE := 1500.0                  # 走着松手：速度的平方除以它 = 还要滑几像素（player.gd 的 RUN_SPEED / DECEL_TIME，乘 2）

var law: Node
var main: Node
var gou: Node
var slider: Node2D
var leaves: Array[Dictionary] = []     # {x, now 抖到第几秒（-1 = 没在抖）, late 错开几秒, 后, 前, 四张图}
var stirred: float = 0.0               # 她刚把叶子弄动，还剩几秒

var _clock: float = 0.0
var _calm: float = 0.0                 # 她在里头站住几秒了
var _led: bool = false                 # 正替她走
var _at: int = -1                      # 她在哪张里头
var _beat: Dictionary = {}

func build(l: Node, s: Node2D) -> void:
	law = l
	main = l.main
	slider = s
	gou = main.area.gou
	name = "LeafHide"
	position = s.position
	process_physics_priority = 11                                    # 比滑子早一点
	_beat = JSON.parse_string(FileAccess.get_file_as_string(KIT + "叶帘.json"))
	var stops: Array = slider.rule.stops
	for q: Dictionary in _beat["帘"]:
		for i: int in stops.size(): if absf(float(stops[i]) - float(q.x)) < 40.0: stops[i] = float(q.x)      # 被抓了放回帘子正中
		var d: Dictionary = {"x": float(q.x), "now": -1.0, "late": 0.37 * leaves.size()}
		for k: String in ["后", "前"]:
			var n: Sprite2D = Sprite2D.new()
			n.centered = false
			n.material = CanvasItemMaterial.new()                    # 自己带一份材质，air.gd 就不来染它；天黑乘的数和滑子一样
			n.position = Vector2(float(q.at[0]), float(q.at[1]))
			n.z_index = main.area.chen_z + (1 if k == "前" else -1)
			d[k] = n
			for m: String in ["晃", "抖"]: d[k + m] = load("%s%s_%s_%s.png" % [KIT, q["名"], k, m])
			add_child(n)
		leaves.append(d)
	visible = false

func _exit_tree() -> void:
	if is_instance_valid(main): _drop_lead()

func _drop_lead() -> void:
	if _led: main.player.lead = 0
	_led = false

## 站在里头不动：照不出来
func covers() -> bool:
	return _at >= 0 and _calm > 0.0 and absf(_off()) <= PULL

## 在里头动：叶子挡着一半，看见得慢一半
func inside() -> bool:
	return _at >= 0

func _off() -> float:
	return main.player.position.x - position.x - float(leaves[_at].x)

func _physics_process(dt: float) -> void:
	_clock += dt
	stirred = maxf(stirred - dt, 0.0)
	for d: Dictionary in leaves:
		if float(d.now) < 0.0: continue
		d.now += dt
		if float(d.now) >= float(_beat["抖"].cells) * float(_beat["抖"].ms) / 1000.0:
			d.now = -1.0
			d.late = -_clock                                             # 从 晃 的第 0 格接着
	var p: CharacterBody2D = main.player
	var at: Vector2 = p.feet() - position
	var was: int = _at
	_at = -1
	if not p.carried and slider.lit_deck(at):
		for i: int in leaves.size(): if absf(at.x - float(leaves[i].x)) < NEAR: _at = i
	var still: bool = p.state == "ground" and absf(p.velocity.x) < 8.0 and p.look.hide_state() in [p.look.FREE, p.look.HIDDEN]
	if _at >= 0 and _at != was: _stir(_at)
	elif was >= 0 and _calm > 0.15 and not still and not _led: _stir(was)
	_calm = _calm + dt if _at >= 0 and still else 0.0
	_settle(dt)

func _stir(i: int) -> void:
	leaves[i].now = 0.0
	stirred = 0.3
	law.sfx("pat")

## 松了手，停下来的地方就在帘子跟前：自己走到正中。最后几像素叶子挡着，直接挪
func _settle(dt: float) -> void:
	var p: CharacterBody2D = main.player
	var hands: bool = p._held("left") or p._held("right") or p._held("jump") or p._held("up") or p._held("down")
	if _at < 0 or hands or main.busy or p.frozen or p.locked or p.state != "ground" or p.stun > 0.0: return _drop_lead()
	var left: float = -_off()
	var slide: float = p.velocity.x * absf(p.velocity.x) / BRAKE
	if not _led and absf(left - slide) > PULL: return
	if absf(left) > 6.0 and absf(left) > absf(slide) + 2.0:
		_led = true
		p.lead = int(signf(left))
		return
	_drop_lead()
	if absf(p.velocity.x) < 8.0: p.position.x += clampf(left, -45.0 * dt, 45.0 * dt)

func _process(_dt: float) -> void:
	visible = gou.root.visible
	if not visible: return
	var ink: Color = slider._night()
	for d: Dictionary in leaves:
		var m: String = "抖" if float(d.now) >= 0.0 else "晃"
		var q: Dictionary = _beat[m]
		var t: float = float(d.now) if m == "抖" else _clock + float(d.late)
		var i: int = int(t * 1000.0 / float(q.ms))
		for k: String in ["后", "前"]:
			var n: Sprite2D = d[k]
			n.modulate = ink
			n.texture = d[k + m]
			n.vframes = int(q.cells)
			n.frame = mini(i, n.vframes - 1) if m == "抖" else i % n.vframes
