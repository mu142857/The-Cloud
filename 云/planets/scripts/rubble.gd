extends Node2D
## 飞船西边那堆塌石。以后通盐湖，搬开就是路，现在推不动：她走到头还往左顶，掉一撮沙，最小那块磕一下就停，大的不动。顶一次响一次，一直顶着不连着掉。
## 图：art/newlook/rubble/ 的 底.png（没有小石子的整堆）、小石子.png，两张都由这里画，别处不用再摆。没有图就整个没有。位置是 sand-land 量的。
## main.gd 的 load_area() 里建。

const KIT := "res://planets/art/newlook/rubble/"
const BLOCK := "sand_zhenxi"             # 只有这一块在的地图才有
const CORNER := Vector2(-1960, 0)        # 这一块的左上角在镇上哪里，下面的数都是镇上的
const AT := Vector2(-2062, 335)          # 底.png 的左上角
const STONE := Vector2(-1964, 412)       # 小石子的左上角
const PUSH := [-1960.0, -1948.0]         # 她脚底中线在这一段里还往左顶
const GROUND := 412.0
const FROM := -1982.0                    # 沙从两块大石的缝里出来，顺着右边那块的顶面往下，停在小石子跟前的凹处
const TOP: Array[int] = [396, 396, 397, 397, 397, 397, 397, 397, 397, 397, 398, 400, 401, 402, 403, 404, 405, 408, 415, 413, 413]      # 从 FROM 起一列一个：沙贴着石头是哪一行（照图量的）
const SAND: Array[Color] = [Color8(236, 212, 175), Color8(227, 193, 152), Color8(218, 174, 130), Color8(204, 152, 110)]      # 旁边沙路上的颜色
const KNOCK := 0.1                       # 沙刚出来，小石子才磕
const BEAT := 0.1
const REST := 0.9                        # 沙落到头停多久才没

var area: Node2D
var main: Node
var _base: Texture2D
var _stone: Texture2D
var _was := false
var _t := 9.0                            # 推了几秒了
var _grains: Array[Dictionary] = []      # {wait, go 往右走了几格, to 走到第几格停, v, rest, c}

func _ready() -> void:
	area = get_parent() as Node2D
	main = area.main
	if area.stream == null or area.town == null or main.people.corner(BLOCK) == Vector2.INF or not ResourceLoader.exists(KIT + "底.png") or not ResourceLoader.exists(KIT + "小石子.png"):
		queue_free()
		return
	name = "塌石"
	_base = load(KIT + "底.png")
	_stone = load(KIT + "小石子.png")
	position = main.people.corner(BLOCK) - CORNER
	z_index = int(area.chen_z) - 1       # 主层前头，人后头

func _physics_process(dt: float) -> void:
	if _base == null: return
	var p: CharacterBody2D = main.player
	var f: Vector2 = p.feet() - position
	var on: bool = not main.busy and p.state == "ground" and not p.locked and not p.frozen and not p.hands and p.axis() < 0 and absf(p.velocity.x) < 20.0 and f.x > PUSH[0] and f.x < PUSH[1] and absf(f.y - GROUND) < 10.0
	if on and not _was: _shove()
	_was = on or _was and p.axis() < 0 and f.x < PUSH[1] + 8.0      # 手松开了才算下一次
	if _t > 6.0: return
	_t += dt
	for i in range(_grains.size() - 1, -1, -1):
		var g := _grains[i]
		g.wait -= dt
		if g.wait > 0.0: continue
		if g.go < g.to:
			g.v = minf(g.v + 60.0 * dt, 40.0)
			g.go = minf(g.go + g.v * dt, g.to)
		else:
			g.rest -= dt
			if g.rest <= 0.0: _grains.remove_at(i)
	queue_redraw()

func _shove() -> void:
	_t = 0.0
	_grains.clear()
	for i in randi_range(5, 6): _grains.append({"wait": i * 0.07 + randf() * 0.05, "go": 0.0, "v": randf_range(6.0, 16.0), "rest": REST + randf() * 0.4, "c": SAND[randi() % SAND.size()], "to": float(randi_range(18, TOP.size() - 1))})
	if not area.touches.is_empty(): area.touches[0].sfx(["small_click", -14.0], position.x + STONE.x, 0.0, 0.7)
	queue_redraw()

func _where(go: float) -> Vector2:
	var k := mini(int(go), TOP.size() - 2)
	return Vector2(FROM + go, lerpf(TOP[k], TOP[k + 1], go - k))

func _draw() -> void:
	if _base == null: return
	draw_texture(_base, AT)
	draw_texture(_stone, STONE + (Vector2(-1, -1) if _t >= KNOCK and _t < KNOCK + BEAT else Vector2.ZERO))
	for g in _grains:
		if g.wait > 0.0: continue
		draw_rect(Rect2(_where(g.go).round(), Vector2.ONE), g.c)
