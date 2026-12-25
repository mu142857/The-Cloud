extends Node
## 她在满姨铺子里拉的那几只（pot_wheel.gd 存的 memory.pots），过了一段天，镇上就看得见：最近一只在顶姐头上那摞的最顶上，每一只都立在缸婆跟前。
## 缸婆数坯，数完一遍停下来看看它，歪的多看一会儿，还是接着数。罐子的样子就是她当时扶出来的那个，照存的数一层一层画。
## 挂在人身上，人上场下场跟着走。main.gd 的 load_area() 里建。

const CARRIER := "sand_crowd_08"                  # 顶姐
const COUNTER := "sand_counter"                   # 缸婆
const TAG := "她拉的罐子"
const HEAD := [0, 0, 2, 3, -1, 1, 2, 0, -1, -1, 3, 1, 1, 1, 1, 1, 1, 1, 1]      # 顶姐的图里，每一格头上那只罐子的口偏多少；再往后的格是端下来、空着头，不画
const ON_HEAD := 13.0                             # 一整只罐子缩到多高
const ON_GROUND := [19.0, 21.0, 18.0, 22.0]       # 第几只做的，立在地上多高、烧成多深
const BAKED := [Color(1, 1, 1), Color(0.86, 0.8, 0.8), Color(0.95, 0.93, 0.86), Color(0.78, 0.68, 0.66)]
const ROW := [39, 51, 66, 74]                     # 离缸婆脚底多远，新做的挨着
const INDOORS := [40, -31, -41, -54]              # 在自己屋里：跟前只放得下一只，别的在背后
const STARE := [8, 20]                            # 停几拍（一拍 0.1 秒）：正的、歪的
const CROOKED := 3.4
const INK := [Color8(56, 26, 25), Color8(94, 45, 36), Color8(130, 65, 46), Color8(164, 90, 61), Color8(198, 122, 82), Color8(238, 184, 132)]

var area: Node2D
var main: Node
var _left := 0.0
var _tex := {}                                    # 第几只_多高 → 图
var _stared := {}                                 # 缸婆这一轮看过没有

func _ready() -> void:
	area = get_parent() as Node2D
	main = area.main
	name = "拉好的罐子"

## 现在镇上看得见的，旧的在前
func shown() -> Array:
	return main.memory.get("pots", []).filter(func(p): return not main.day.on or str(p.part) != str(main.part) or int(p.slept) != int(main.memory.get("slept", 0)))

func _process(dt: float) -> void:
	_left -= dt
	if _left <= 0.0:
		_left = 0.5
		var n := shown().size()
		if n > 0:
			for r in main.residents:
				if not is_instance_valid(r) or r.is_queued_for_deletion(): continue
				var who := str(r.spec.who)
				if who != CARRIER and who != COUNTER: continue
				var old: Node = r.get_node_or_null(TAG)
				if old and int(old.get_meta("n")) == n: continue
				if old:
					r.remove_child(old)
					old.queue_free()
				_give(r, who, n)
	for r in main.residents:
		if not is_instance_valid(r) or not r.has_node(TAG): continue
		var c: Vector3 = main.air.now.get("屋里" if r.spec.has("house") else "亮", Vector3.ONE) if main.air else Vector3.ONE
		var it: Node2D = r.get_node(TAG)
		it.modulate = Color(c.x, c.y, c.z)
		if str(r.spec.who) == CARRIER: _ride(r, it)
		else: _count(r)

func _give(r: Node2D, who: String, n: int) -> void:
	var it := Node2D.new()
	it.name = TAG
	it.set_meta("n", n)
	var all := shown()
	var row: Array = INDOORS if r.spec.has("house") else ROW
	for k: int in ([0] if who == CARRIER else range(mini(n, ROW.size()) - 1, -1, -1)):      # 旧的先画，新的在前头
		var s := Sprite2D.new()
		var i := n - 1 - k
		s.texture = _small(all[i], i, ON_HEAD if who == CARRIER else ON_GROUND[i % 4])
		s.centered = false
		s.offset = Vector2(-15, -s.texture.get_height())
		s.position.x = 0.0 if who == CARRIER else float(row[k] * r.facing)
		it.add_child(s)
	r.add_child(it)

## 在顶姐头上：跟着那摞一起晃
func _ride(r: Node2D, it: Node2D) -> void:
	var f: int = r.look.frame
	it.visible = f < HEAD.size()
	if it.visible: it.position = Vector2(HEAD[f] * r.facing, float(r.look.book.tops[f]) - 63.0)

## 缸婆数完一遍，停下来看看新来的那只
func _count(r: Node2D) -> void:
	var id := r.get_instance_id()
	if r.step != r.ACT:
		_stared.erase(id)
		return
	if str(r.spec.get("act", "")) != "count" or _stared.has(id) or r._st < r.look.length("count") - 0.3: return
	_stared[id] = true
	var beats: int = STARE[int(float(shown()[-1].bend) > CROOKED)]
	r.startle([[1, beats], [0, 4]], 0.0)

## 缩小了的一只：烧过，干的，比湿泥浅一档。脚底正中在 (15, 最底下一行)
func _small(p: Dictionary, i: int, high: float) -> Texture2D:
	var key := "%d_%d" % [i, int(high)]
	if _tex.has(key): return _tex[key]
	var n: int = p.o.size()
	var k := high / 41.0
	var h := maxi(4, roundi(n * k))
	var ink := INK.map(func(q): return q * BAKED[i % 4])
	var im := Image.create_empty(31, h + 3, false, Image.FORMAT_RGBA8)
	var c := []
	var r := []
	for j in h:
		var u := float(j) * (n - 1) / (h - 1)
		var a := int(u)
		var b := mini(a + 1, n - 1)
		c.append(lerpf(p.o[a], p.o[b], u - a) * k + 15.5)
		r.append(maxf(1.6, lerpf(p.r[a], p.r[b], u - a) * k))
	for j in h:
		var y := h + 2 - j
		var lean: float = (r[mini(h - 1, j + 1)] - r[maxi(0, j - 1)]) / 2.0
		var x1 := roundi(c[j] + r[j])
		for x in range(roundi(c[j] - r[j]), x1):
			var t: float = (x + 0.5 - c[j]) / r[j]
			var v := 0.5 - 0.3 * absf(t + 0.3) - 0.1 * lean + (0.12 if j == roundi(h * 0.55) else 0.0)
			_dab(im, x, y, ink[clampi(int(v * 6.0 + 1.0), 0, 5)])
		if j > 0: _dab(im, x1 - 1, y, ink[4])
	for x in range(roundi(c[-1] - r[-1]), roundi(c[-1] + r[-1])):
		_dab(im, x, 2, ink[5])
		_dab(im, x, 3, ink[0] if absf(x + 0.5 - c[-1]) < r[-1] - 1.0 else ink[4])
	_tex[key] = ImageTexture.create_from_image(im)
	return _tex[key]

func _dab(im: Image, x: int, y: int, c: Color) -> void:
	if x >= 0 and x < im.get_width() and y >= 0 and y < im.get_height(): im.set_pixel(x, y, c)
