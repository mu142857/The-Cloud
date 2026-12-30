extends Node2D
## 凉沟最靠前、最大的那些藤（葡萄桥底下四束，最前面两层挂着的十三根）：她走过碰到，从碰着的那一节起荡开，再荡回来；没碰到只在风里微微动。梢动根不动。
## 藤当成一串小节，上头那节拴死，每节被底下的重量往直里坠。手感在 tools/vine_sim.py 里调的，这里照着抄；改一边要改另一边。
## 零件和表：云/tools/sand_town/凉沟/拆藤.py 出的，tools/lianggou_make.py 拷进来，那几层图里同时就没有它们了；没拷进来就整个不建。
## 视差、傍晚的颜色、进屋淡掉都跟着 lianggou.gd 最前面那几张走，只读它的，不改它的。main.gd 的 load_area() 里建。

const SWAY := preload("res://planets/scripts/sway.gd")
const KIT := "res://planets/art/newlook/lianggou/踩上去会动/前藤"
const BEAT := 0.1                        # 作者定的：动画一拍 100 毫秒
const PULL := 1500.0                     # 往下坠的劲
const DAMP := 1.5
const DRAG := 12.8                       # 她带着叶子走，每秒跟上几成
const TALL := 36.0
const HALF := 8.0
const PERIOD := 3.6
const LAG := 0.9                         # 风吹到，梢比根晚几秒
const MOVES := 3.0                       # 荡出这么多像素算「明显在动」
const MANY := 3                          # 一屏里已经有这么多处在动，再碰到的只轻轻带一下
const FADE := [952.0, 1000.0]            # 镜头从黑道滑过来，和 sand_lg.json 里最前那几张的 edge 一样

class Vine:
	var d: Dictionary
	var x := PackedFloat32Array()        # 每一节荡开几像素，第 0 节是根，不动
	var v := PackedFloat32Array()
	var off := PackedInt32Array()        # 每一行往右挪几格
	var weak := {}                       # 哪几行和下一行一错开就断（sway.gd 的 weak_rows）
	var rest := true
	var busy := false
	var seen := false
	var alpha := 1.0

var area: Node2D
var main: Node
var gou: Node
var _tex: Texture2D
var _node := 24.0
var _layers := {}                        # 名字 → {at, speed, canvas, vines, ref 照着哪张图变色}
var _t := BEAT

func _ready() -> void:
	area = get_parent() as Node2D
	main = area.main
	gou = area.gou
	if gou == null or not ResourceLoader.exists(KIT + ".png") or not FileAccess.file_exists(KIT + ".json"):
		queue_free()
		return
	name = "凉沟的藤"
	process_priority = 1                 # 在 lianggou.gd 算好镜头后面
	_tex = load(KIT + ".png")
	var book: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(KIT + ".json"))
	_node = float(book.node)
	for k: String in book.layers:
		var q: Dictionary = book.layers[k]
		var speed: Vector2 = area.v(q.speed)
		var n := Node2D.new()
		n.name = "藤_" + k
		var before: Node = gou.hang      # 桥下那四束：地面前头，桥板和人后头
		var look: Node = gou.hang
		if speed != Vector2.ONE:
			var ahead: Array = gou._front.filter(func(i): return i.speed.x > speed.x)      # 比它更近的那些，它得在底下
			before = ahead[0].node if not ahead.is_empty() else null
			look = gou._front.filter(func(i): return i.speed.x > 1.0 and not i.q.has("z"))[0].node      # 最前面几张傍晚是同一个颜色
		n.z_index = look.z_index
		gou.root.add_child(n)
		if before: gou.root.move_child(n, before.get_index())
		_layers[k] = {"at": area.v(q.at), "speed": speed, "canvas": n, "look": look, "vines": []}
		n.draw.connect(_draw_layer.bind(_layers[k]))
	var weak := SWAY.weak_rows(KIT + ".png")
	for i: int in book.vines.size():
		var d: Dictionary = book.vines[i]
		var g := Vine.new()
		g.d = d
		g.weak = weak.get(i, {})
		g.x.resize(d.mid.size())
		g.v.resize(d.mid.size())
		g.off.resize(int(d.cell[3]))
		_layers[d.layer].vines.append(g)

## 这一层图的左上角这会儿在沟里的哪里，和 lianggou.gd 的 place() 一样
func _spot(l: Dictionary) -> Vector2:
	if l.speed == Vector2.ONE: return l.at
	return l.at + gou._cam - ((gou._cam - Vector2(1000, 0)) * l.speed + Vector2(0.5, 0.5)).floor()

func _process(dt: float) -> void:
	if _tex == null: return
	var view := Rect2(gou._cam, main.VIEW)
	var feet: Vector2 = main.player.feet() - gou.at
	var body := Rect2(area.stream.her.position - gou.at, area.stream.her.size)
	var ahead: Material = area.stream.front_look()
	var vx: float = main.player.velocity.x
	var many := 0
	for l: Dictionary in _layers.values(): for g: Vine in l.vines: if g.busy: many += 1
	_t += dt
	var beat := _t >= BEAT
	if beat: _t = fmod(_t, BEAT)
	for l: Dictionary in _layers.values():
		var c: Node2D = l.canvas
		var spot := _spot(l)
		c.position = spot
		c.material = l.look.material
		c.self_modulate = l.look.self_modulate
		if l.speed != Vector2.ONE: c.modulate.a = gou._cover * smoothstep(FADE[0], FADE[1], gou._cam.x)
		c.visible = c.modulate.a > 0.0
		var fresh := false
		for g: Vine in l.vines:
			var was := g.seen
			var box := Rect2(spot + area.v(g.d.at), Vector2(g.d.cell[2], g.d.cell[3]))
			var front: bool = l.speed != Vector2.ONE
			# 摆到原图以外的梢也算进去。桥下四束画在人后面，不用避让。
			var reach := float(g.d.most) + float(g.d.blow) + 1.0
			var swept := box.grow_individual(reach, 0, reach, 0)
			g.seen = c.visible and view.intersects(swept)
			if g.seen and front:
				# 远近两层的藤来自独立图集。吊点出现在画面里时，整束一起退掉。
				var edge: int = gou.LEFT_EDGE if g.d.at[0] == 0 else gou.UP_EDGE
				var alpha: float = gou._edge_alpha(box, view, edge) * (1.0 if ahead != null and c.material == ahead else area.stream.player_alpha(body, swept))      # 用前景那份材质的，着色器自己在她身上透开一小块
				if g.alpha != alpha:
					g.alpha = alpha
					fresh = true
				g.seen = alpha > 0.0
			if not g.seen:
				if was:
					_calm(g)
					fresh = true
				continue
			_step(g, minf(dt, 0.05), feet - spot, vx, 1.0 if g.busy or many < MANY else 0.15)
			if beat or not was: fresh = _rows(g) or fresh or not was
		if fresh: c.queue_redraw()

func _calm(g: Vine) -> void:
	g.x.fill(0.0)
	g.v.fill(0.0)
	g.rest = true
	g.busy = false

## at = 她的脚在这一层图里的哪里
func _step(g: Vine, dt: float, at: Vector2, vx: float, tame: float) -> void:
	var n := g.x.size()
	if absf(vx) > 15.0:
		for i in range(1, n):
			var y := float(g.d.hold) + i * _node
			if y > at.y - TALL and y < at.y - 2.0 and absf(at.x - float(g.d.mid[i]) - g.x[i]) < float(g.d.half[i]) + HALF:
				g.v[i] += (vx * tame - g.v[i]) * minf(DRAG * dt, 1.0)
				g.rest = false
	if g.rest: return
	var k := PULL / _node
	var far := 0.0
	var fast := 0.0
	var times := ceili(dt * 120.0)       # 一小步不超过 1/120 秒，长的藤才不会炸
	var h := dt / times
	for turn in times:
		for i in range(1, n):
			var pull := (n - i) * (g.x[i - 1] - g.x[i])
			if i < n - 1: pull -= (n - 1 - i) * (g.x[i] - g.x[i + 1])
			g.v[i] += (k * pull - DAMP * g.v[i]) * h
		for i in range(1, n): g.x[i] += g.v[i] * h
	for i in range(1, n):
		far = maxf(far, absf(g.x[i]))
		fast = maxf(fast, absf(g.v[i]))
	g.busy = _show(g, far) > MOVES
	if far < 0.3 and fast < 2.0: _calm(g)

func _show(g: Vine, x: float) -> float:
	return float(g.d.most) * tanh(x / float(g.d.most))

## 每一行挪几格。挪得和上一拍一样就不用重画
func _rows(g: Vine) -> bool:
	var n := g.x.size()
	var top := float(g.d.at[1]) - float(g.d.hold)
	var full := maxf(top + float(g.d.cell[3]), 1.0)
	var u: float = floorf(main.clock / BEAT + 0.00001) * BEAT - (gou.at.x + float(g.d.at[0]) + float(g.d.cell[2]) / 2.0) / 95.0 + 50.0
	var still: float = area.stream._still()
	var w := PackedFloat32Array()
	w.resize(n)
	for i in n: w[i] = SWAY.wave(u - LAG * i / (n - 1), PERIOD) * float(g.d.blow) * still * pow(minf(i * _node / full, 1.0), 1.2) + _show(g, g.x[i])
	var moved := false
	for r in g.off.size():
		var q := (r + top) / _node
		var i := mini(int(maxf(q, 0.0)), n - 1)
		var to := 0 if q <= 0.0 else floori(lerpf(w[i], w[mini(i + 1, n - 1)], q - i) + 0.5) if i < n - 1 else floori(w[i] + 0.5)
		if to != g.off[r]:
			g.off[r] = to
			moved = true
	return moved

func _draw_layer(l: Dictionary) -> void:
	for g: Vine in l.vines:
		if not g.seen: continue
		var c: Array = g.d.cell
		var r := 0
		while r < g.off.size():
			var e := r + 1
			while e < g.off.size() and g.off[e] == g.off[r]: e += 1
			if e < g.off.size() and g.weak.has(e - 1):      # 细枝只靠一个角连着，错开就断：下一行在这一行的位置上多画一道，接住
				for k in range(g.off[r], g.off[e], signi(g.off[e] - g.off[r])): l.canvas.draw_texture_rect_region(_tex, Rect2(float(g.d.at[0]) + k, float(g.d.at[1]) + e, c[2], 1), Rect2(c[0], c[1] + e, c[2], 1), Color(1, 1, 1, g.alpha))
			l.canvas.draw_texture_rect_region(_tex, Rect2(float(g.d.at[0]) + g.off[r], float(g.d.at[1]) + r, c[2], e - r), Rect2(c[0], c[1] + r, c[2], e - r), Color(1, 1, 1, g.alpha))
			r = e
