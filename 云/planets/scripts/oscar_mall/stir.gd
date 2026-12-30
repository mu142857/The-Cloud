extends Node2D
## 街上会动的小东西：吊灯和吊牌（摆）、旋转门（推一下、慢慢停）、行情带、理发店的彩筒、转着的大币、旗、烛火、食堂的热气、金子的闪光、两盏接触不良的灯。
## 各走各的，不一起动。摆在哪：tools/oscar_look/ 画图时登记的（fx.py），图是 动_*.png。电梯指针归 lift.gd。
const PIX := preload("res://planets/scripts/pixel_draw.gd")
const PICS := "res://planets/art/oscar/mall/动_"
const WIRE := Color8(176, 104, 66)
const STEAM := [Color8(150, 128, 132), Color8(128, 108, 116), Color8(104, 88, 98)]
const GLINT := Color8(255, 236, 178)
const HALL := 1600.0                        # 比这还低的是地铁厅：没风，只有车进站时那一股
var main: Node
var spec: Dictionary
var origin := Vector2.ZERO
var clock := 0.0
var _pic := {}
var _swing: Array[Dictionary] = []          # {at 挂点, n 绳多长, long 摆长, pic, pull 回正的力, a 角度, v}
var _doors: Array[Dictionary] = []          # {at, turn 转了几弧度, v, next 下一个人什么时候推}

func build(facts: Dictionary, m: Node) -> void:
	name = "小动静"
	main = m
	spec = facts.stir
	z_index = main.area.chen_z - 6          # 墙和橱窗前面、路人后面
	for n in ["旋转门", "彩筒", "币", "挂灯", "灭灯", "火苗", "旗", "行情带", "三球", "怀表"]: _pic[n] = load(PICS + n + ".png")
	for q: Array in spec.drop: _swing.append({"at": Vector2(q[0], q[1]), "n": float(q[2]), "long": float(q[2]) + 5.0, "pic": "挂灯", "pull": 26.0 - q[2] * 0.6, "a": 0.0, "v": 0.0})
	for q: Array in spec.sign: _swing.append({"at": Vector2(q[0], q[1]), "n": 0.0, "long": 22.0, "pic": q[2], "pull": 17.0, "a": 0.0, "v": 0.0})
	for q: Array in spec.revolve: _doors.append({"at": Vector2(q[0], q[1]), "turn": q[0] * 0.01, "v": 0.0, "next": fposmod(q[0] * 0.37, 6.0)})

## 风：一阵一阵从西往东过，所以挨着的两盏灯先后动
func _wind(p: Vector2) -> float:
	if p.y > HALL: return pow(maxf(0.0, sin(clock * 0.17 - p.x * 0.0012)), 24.0) * 5.0
	var u := clock * 0.42 - p.x * 0.0035
	return pow(maxf(0.0, sin(u) * 0.6 + sin(u * 2.3 + 1.0) * 0.4), 2.0) * 2.6 + sin(u * 5.1) * 0.25

func sync(o: Vector2, t: float, dt: float) -> void:
	origin = o
	clock = t
	var step := minf(dt, 0.033)
	var p: CharacterBody2D = main.player
	for q in _swing:
		if not _seen(q.at, 40.0): continue
		var push := _wind(q.at)
		if absf(p.position.x - q.at.x) < 16.0 and absf(p.position.y - 70.0 - q.at.y) < 60.0: push += p.velocity.x * 0.03      # 她从底下跑过带起的风
		q.v += (push - sin(q.a) * q.pull - q.v * 0.7) * step
		q.a = clampf(q.a + q.v * step, -0.5, 0.5)
	for q in _doors:
		if clock > q.next:                  # 有人进出
			q.v = 2.6
			q.next = clock + 7.0 + fposmod(clock * 3.7 + q.at.x, 9.0)
		if absf(p.position.x - q.at.x - 20.0) < 22.0 and absf(p.position.y - q.at.y - 58.0) < 6.0 and absf(p.velocity.x) > 30.0: q.v = maxf(q.v, 1.6)
		q.v *= exp(-0.75 * step)
		if q.v < 0.05: q.v = 0.0
		q.turn += q.v * step
	queue_redraw()

func _seen(at: Vector2, room: float) -> bool:
	return at.x > origin.x - room and at.x < origin.x + 480.0 + room and at.y > origin.y - 110.0 and at.y < origin.y + 280.0

func _cell(n: String, i: int, w: float, at: Vector2) -> void:
	var h: float = _pic[n].get_height()
	draw_texture_rect_region(_pic[n], Rect2(at, Vector2(w, h)), Rect2(i * w, 0, w, h))

func _draw() -> void:
	for q in _doors: if _seen(q.at, 60.0): _cell("旋转门", int(fposmod(q.turn / (PI / 2.0), 1.0) * 8.0), 45.0, q.at - Vector2(2, 0))
	for q: Array in spec.pole: if _seen(Vector2(q[0], q[1]), 20.0): _cell("彩筒", int(clock * 9.0) % 15, 13.0, Vector2(q[0] - 6, q[1]))
	for q: Array in spec.coin: if _seen(Vector2(q[0], q[1]), 40.0): _cell("币", int(clock * 8.0) % 16, 52.0, Vector2(q[0] - 25, q[1] - 24))
	for q: Array in spec.cloth: if _seen(Vector2(q[0], q[1]), 30.0): _flag(Vector2(q[0] - 3, q[1] - 2))
	for q: Array in spec.ticker: if _seen(Vector2(clampf(origin.x + 240.0, q[0], q[0] + q[2]), q[1]), 0.0): _tape(q)
	for q in _swing:
		if not _seen(q.at, 40.0): continue
		var hang: Vector2 = q.at + Vector2(sin(q.a), cos(q.a)) * q.long
		if q.n > 0.0:
			PIX.line(self, q.at, hang.round() + Vector2(0, -6), 1, WIRE)
			draw_texture(_pic[q.pic], hang.round() - Vector2(6, 8))
		else: _lean(_pic[q.pic], q.at - Vector2(13, 0), q.a)
	for q: Array in spec.flame: if _seen(Vector2(q[0], q[1]), 10.0): _cell("火苗", int(clock * 7.0 + q[0] * 0.37 + sin(clock * 1.7 + q[0])) % 4, 6.0, Vector2(q[0] - 1, q[1] - 9))
	for q: Array in spec.steam: if _seen(Vector2(q[0], q[1]), 20.0): _puffs(q)
	for q: Array in spec.glint:
		if _seen(Vector2(q[0], q[1]), 4.0) and fposmod(clock * 0.31 + q[0] * 0.137 + q[1] * 0.071, 1.0) < 0.05:
			draw_rect(Rect2(q[0] - 1, q[1], 3, 1), GLINT)
			draw_rect(Rect2(q[0], q[1] - 1, 1, 3), GLINT)
	for q: Array in spec.bad:               # 好一阵子都亮着，忽然闪两下
		var u := fposmod(clock + q[0] * 0.11, 13.0)
		if u < 1.6 and sin(u * 31.0) + sin(u * 13.0 + q[0]) > 0.7 and _seen(Vector2(q[0], q[1]), 10.0): draw_texture(_pic["灭灯"], Vector2(q[0] - 6, q[1] - 8))

## 吊牌：顶上钉住，一截一截往旁边错，像真的绕着钉子转
func _lean(tex: Texture2D, at: Vector2, a: float) -> void:
	var w := tex.get_width()
	var h := tex.get_height()
	for y in range(0, h, 2): draw_texture_rect_region(tex, Rect2(at.x + roundf(sin(a) * y), at.y + y, w, 2), Rect2(0, y, w, 2))

func _flag(at: Vector2) -> void:
	var tex: Texture2D = _pic["旗"]
	var blow := 0.5 + _wind(at) * 0.5
	for y in range(0, tex.get_height(), 2):
		var k := float(y) / tex.get_height()
		draw_texture_rect_region(tex, Rect2(at.x + roundf(sin(clock * 1.9 - y * 0.07) * k * k * 2.0 * blow), at.y + y, tex.get_width(), 2), Rect2(0, y, tex.get_width(), 2))

func _tape(q: Array) -> void:
	var tex: Texture2D = _pic["行情带"]
	var w := float(tex.get_width())
	var x := 0.0
	var from := floorf(fposmod(clock * 26.0, w))
	while x < q[2]:
		var n := minf(w - from, q[2] - x)
		draw_texture_rect_region(tex, Rect2(q[0] + x, q[1], n, tex.get_height()), Rect2(from, 0, n, tex.get_height()))
		x += n
		from = 0.0

func _puffs(q: Array) -> void:
	for i in 5:
		var u := fposmod(clock * 0.36 + i * 0.2 + sin(i * 7.0 + q[0]) * 0.06, 1.0)
		var r := roundf(3.6 * sin(PI * minf(1.0, u * 1.08)))
		if r < 1.0: continue
		var c := Vector2(q[0] + sin(u * 5.0 + q[0]) * 4.0 * u + (i % 2) * 2, q[1] - 4.0 - u * 28.0).round()
		var tone: Color = STEAM[mini(2, int(u * 3.0))]
		draw_rect(Rect2(c.x - r, c.y - 1, r * 2.0, 2), tone)
		if r > 1.0: draw_rect(Rect2(c.x - r + 1, c.y - r + 1, r * 2.0 - 2.0, r * 2.0 - 2.0), tone)
