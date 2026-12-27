extends Node2D
## 飞碟坐在大烟囱上的时候，走到坡顶的路人：给烟呛住，咳两声，掉头回去。两边各一个，走了过一阵再来一个，换个长相。
## 飞碟冲上天的时候他们缩一下；烟散了，正往上走的那个就走过去了，后面不再来人。
## 图是街上路人的（art/patrol/sand_crowd_XX，crowd.gd 已经读好了），咳嗽借的是缩头的第一格：往前一哈腰。没有人画新动作。
## 只在画面外出来、在画面外消失。不挡她，也不看她。数在 data/lid.json 的 folk。lid.gd 建，坐标全是镇坐标。

const CROWD := preload("res://planets/scripts/crowd.gd")
const EDGE := 44.0                              # 离画面多远才算看不见
enum { COME, WAIT, COUGH, TURN, BACK }

var lid: Node2D
var main: Node
var area: Node2D
var spec := {}
var all: Array[Dictionary] = []                 # {s 哪一边, spr, who, x, way, st, t, bow 缩了几秒, on 这会儿有没有人, next 还要几秒再来, k 轮到第几个长相}
var _sun: Node = null

func build(l: Node2D) -> void:
	lid = l
	main = l.main
	area = l.area
	spec = l.spec.folk
	name = "Folk"
	z_index = int(area.chen_z) - int(area.town.Z.player) + int(area.town.Z.out_folk) - 1
	material = CanvasItemMaterial.new()          # 先占着，不然 air.gd 会按小东西来染。真的那份在 _dress
	for i: int in 2:
		var spr := Sprite2D.new()
		spr.centered = false
		spr.region_enabled = true
		spr.use_parent_material = true
		spr.visible = false
		add_child(spr)
		all.append({"s": i, "spr": spr, "who": 0, "x": 0.0, "way": 1, "st": COME, "t": 0.0, "bow": 0.0, "on": false, "next": 1.0 + 6.0 * i, "k": i})

## 和街上的路人一样打光、一样有影子
func _dress() -> void:
	var air: Node = main.air
	if not is_instance_valid(air): return
	if is_instance_valid(air.sun):
		if _sun == air.sun: return
		_sun = air.sun
		air.sun.wear_pool(self, "路人", {"slope": air._slope, "haze": air.HAZE})
	elif air.mats.has("crowd"): material = air.mats.crowd

func _view() -> Rect2:
	return Rect2(area.origin - lid.home, Vector2(480, 270)).grow_individual(EDGE, 60.0, EDGE, 60.0)

func _process(dt: float) -> void:
	if CROWD._sheets.is_empty(): return
	_dress()
	var open: bool = main.flag(str(lid.spec.flag))
	var shy: bool = is_instance_valid(main.air) and main.air.hush >= 0.6 or lid.state == lid.POP and lid.st < 2.4
	for p: Dictionary in all:
		if p.on: _live(p, dt, shy, open)
		elif lid.state == lid.ROUND: _come(p, dt)
		_show(p)

## 该来人了：她在坡顶附近，出来的地方又在画面外
func _come(p: Dictionary, dt: float) -> void:
	var f: Vector2 = main.player.feet() - lid.home
	if absf(f.x - float(lid.spec.door[0])) > 420.0 or absf(f.y - float(lid.spec.door[1])) > 240.0: return
	p.next -= dt
	if p.next > 0.0: return
	var v: Rect2 = _view()
	var stop: float = float(spec.stop[p.s])
	var end: float = float(spec.end[p.s])
	var way: int = 1 if int(p.s) == 0 else -1
	var x: float = clampf(v.position.x, end, stop - 40.0) if way > 0 else clampf(v.end.x, stop + 40.0, end)
	if x > v.position.x + 1.0 and x < v.end.x - 1.0 and v.has_point(Vector2(x, _y(x))): return
	var looks: Array = spec.looks
	p.who = int(looks[int(p.k) % looks.size()]) - 1
	p.k = int(p.k) + 2 + int(p.s)
	p.x = x
	p.way = way
	p.on = true
	p.bow = 0.0
	_go(p, COME)

func _go(p: Dictionary, st: int) -> void:
	p.st = st
	p.t = 0.0

func _live(p: Dictionary, dt: float, shy: bool, open: bool) -> void:
	p.bow = minf(float(p.bow) + dt, 0.2) if shy else maxf(float(p.bow) - dt, 0.0)
	if p.bow > 0.0: return                        # 飞碟醒着：缩在原地，它睡了接着走
	p.t += dt
	var pace: float = float(CROWD._sheets[p.who].book.walk)
	match int(p.st):
		COME:
			p.x += int(p.way) * pace * dt
			if not open and (float(spec.stop[p.s]) - float(p.x)) * int(p.way) <= 0.0: _go(p, WAIT)
		WAIT:                                      # 站住，等烟扑过来；没扑过来，站一会儿也呛着了
			if open: _go(p, COME)
			elif lid.blowing() and p.t > 0.3 or p.t > 2.6: _go(p, COUGH)
		COUGH:
			for at: float in spec.cough: if p.t >= at and p.t - dt < at and _seen(p): main.people.law.sfx("cough")
			if p.t > float(spec.cough[-1]) + 0.7: _go(p, TURN)
		TURN:
			if p.t < 0.25: return
			p.way = -int(p.way)
			_go(p, BACK)
		BACK: p.x += int(p.way) * pace * dt
	var gone: bool = int(p.st) in [COME, BACK] and p.t > 1.0 and not _seen(p) and (int(p.st) == BACK or open)
	if gone or float(p.x) < float(spec.end[0]) - 1.0 or float(p.x) > float(spec.end[1]) + 1.0:
		p.on = false
		p.next = 5.0 + 1.7 * (int(p.k) % 4)

func _seen(p: Dictionary) -> bool:
	return _view().has_point(Vector2(float(p.x), _y(float(p.x))))

## 坡面多高：先照折线估，再对到画着的地上
func _y(x: float) -> float:
	var l: Array = spec.line
	var y: float = float(l[-1][1])
	for i: int in l.size() - 1:
		if x > float(l[i + 1][0]): continue
		y = lerpf(float(l[i][1]), float(l[i + 1][1]), clampf(inverse_lerp(float(l[i][0]), float(l[i + 1][0]), x), 0.0, 1.0))
		break
	return area.floor_y(lid.home.x + x, lid.home.y + y, 12.0) - lid.home.y

func _show(p: Dictionary) -> void:
	var spr: Sprite2D = p.spr
	spr.visible = p.on
	if not p.on: return
	var one: Dictionary = CROWD._sheets[p.who]
	var b: Dictionary = one.book
	var bow: Array = b.anims.bow.frames if b.anims.has("bow") else [b.anims.idle.frames[0]]
	var f: int = int(b.anims.idle.frames[0])
	if p.bow > 0.0: f = int(bow[mini(int(float(p.bow) / 0.1), bow.size() - 1)])
	elif int(p.st) in [COME, BACK]:
		var w: Array = b.anims.walk.frames
		f = int(w[int(float(p.t) / 0.1) % w.size()])
	elif int(p.st) == COUGH:
		for at: float in spec.cough: if p.t >= at and p.t < at + 0.2: f = int(bow[0])
	var size := Vector2(float(b.frame[0]), float(b.frame[1]))
	if spr.texture != one.tex: spr.texture = one.tex
	spr.region_rect = Rect2(Vector2(f % int(b.cols), f / int(b.cols)) * size, size)
	spr.flip_h = int(p.way) < 0
	var foot := Vector2(roundf(float(p.x)), roundf(_y(float(p.x))))
	spr.position = foot - Vector2(size.x - 1.0 - float(b.anchor[0]) if int(p.way) < 0 else float(b.anchor[0]), float(b.anchor[1]))
	var near: float = minf(float(p.x) - float(spec.end[0]), float(spec.end[1]) - float(p.x))
	spr.modulate.a = clampf(near / 30.0, 0.0, 1.0)      # 折线到头那一小段淡掉
