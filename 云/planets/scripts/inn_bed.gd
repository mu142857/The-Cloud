extends Node2D
## 赶集客栈二楼的地铺。平时卷着立在窗边；三台大机器都清完、天到了傍晚，铺盖摊开、床头点一盏小灯，站到边上按 E 睡一觉。
## 睡：蹦上去团起来，窗里先暗、出两颗星，再黑屏；黑里 day.gd 换成早上；窗里亮回来，起身。按着 E 快三倍。几秒做什么在 data/day.json 的「睡」。
## 图是 sand-houses 画的，在 art/newlook/inn/，没装的时候什么都不画、旧的矮床照旧，睡还是能睡。
## 屋里的颜色（傍晚屋里暗橙）由 air.gd 挂的材质乘，这里别再乘一遍；窗里的天自己画好了，要抵掉。main.gd 的 load_area() 里建，没有客栈的地图自己走掉。

const HOUSE := "sand_ji_s3/zhan"
const OLD := "sand_ji_s3/楼上的铺盖"              # 原来那张带腿的矮床，有了新图就收掉
const DIR := "res://planets/art/newlook/inn/"
const PICS := ["铺盖_卷着", "铺盖_摊开", "铺盖_摊开_前", "床头小灯", "窗里的天"]
const FLAME := [1, 2, 1, 3, 4, 3]                 # 小灯晃的次序，0 是灭着
const BEAT := 0.18

var area: Node2D
var main: Node
var how: Dictionary                               # day.json 的「睡」
var _tex := {}
var _front := Node2D.new()                        # 被子朝外那道边，盖住她最底下几格
var _laid := false
var _t := -1.0                                    # 这一觉几秒了，-1 = 没在睡
var _woke := false                                # 黑里已经换成早上了
var _from := Vector2.ZERO
var _was := Color.BLACK
var _clock := 0.0

func _ready() -> void:
	area = get_parent() as Node2D
	main = area.main
	if area.town == null or not area.town.houses.has(HOUSE):
		_front.free()
		queue_free()
		return
	name = "客栈的铺盖"
	how = main.day.book()["睡"]
	position = area.book.home_at
	z_index = int(area.chen_z) - int(area.town.Z.player) + int(area.town.Z.in_prop)
	if PICS.all(func(n): return ResourceLoader.exists(DIR + n + ".png")):
		for n in PICS: _tex[n] = load(DIR + n + ".png")
		_drop_old()
	_front.z_as_relative = false
	_front.z_index = int(area.chen_z) + 1
	_front.draw.connect(func(): if _tex and _t >= 0.0 and _down() >= 1.0: _pic(_front, "铺盖_摊开_前"))
	add_child(_front)
	_laid = _open()

func _drop_old() -> void:
	for id in area.town._same.get(OLD, []):
		var i: int = area.town._index[id]
		var p: Dictionary = area.town.props[i]
		if not p.off and not p.gone: area.town._lift(i)
		p.spec["when"] = []
		p.off = true

## 该摊开了吗：day.gd 说能睡的那一段
func _open() -> bool:
	return main.day.bedtime()

func near() -> bool:
	var p: CharacterBody2D = main.player
	if _t >= 0.0 or not _open() or main.busy or p.state != "ground" or p.locked or p.frozen or p.stun > 0.0 or p.look.disguised() or not main.day._quiet(): return false
	var off: Vector2 = p.feet() - position - _spot()
	return absf(off.x) < 22.0 and absf(off.y) < 8.0

func _spot() -> Vector2:
	return Vector2(how["在"][0], how["在"][1])

func focus_rect() -> Rect2:
	return Rect2(position + _spot() - Vector2(26, 12), Vector2(52, 12))

func hints() -> PackedStringArray:
	return PackedStringArray([str(how["词"][main.lang])]) if near() else PackedStringArray()

func _physics_process(_dt: float) -> void:
	if near() and main.player.tapped("interact"): _start()

func _process(dt: float) -> void:
	_clock += dt
	if _laid != _open() and _t < 0.0 and not area.town.inside(HOUSE):      # 她不在屋里的时候才收、才铺
		_laid = _open()
		queue_redraw()
	if _t >= 0.0: _sleep(dt)
	if area.town.inside(HOUSE):
		queue_redraw()
		_front.queue_redraw()

func _start() -> void:
	var p: CharacterBody2D = main.player
	_t = 0.0
	_woke = false
	_from = p.position
	_was = main.fade.color
	main.busy = true
	main.fade.color = Color.BLACK
	p.carried = true
	p.carry_fn = _hold

func _ramp(key: String) -> float:
	return smoothstep(float(how[key][0]), float(how[key][1]), _t)

func _down() -> float:                            # 躺下几成
	return clampf(_t / float(how["躺"]), 0.0, 1.0) if _t < float(how["起"]) else 1.0 - clampf((_t - float(how["起"])) / float(how["躺"]), 0.0, 1.0)

## player 每个物理帧叫：站在哪、放哪一格
func _hold() -> void:
	var k := _down()
	var p: CharacterBody2D = main.player
	p.position = _from.lerp(Vector2(position.x + _spot().x, _from.y), k) - Vector2(0, 36.0 * k * (1.0 - k))
	if k >= 1.0 and p.look.has_method("asleep"): p.look.asleep()
	elif p.look.has_method("_play"): p.look._play("curl" if k >= 1.0 else "jump_rise" if k < 0.5 else "jump_fall", 0)

func _sleep(dt: float) -> void:
	_t += dt * (3.0 if _t > 1.0 and main.player._held("interact") else 1.0)
	if not _woke: _t = minf(_t, float(how["黑"][1]))      # 一帧再长，也先黑透再换
	main.fade.modulate.a = _ramp("黑") * (1.0 - _ramp("白"))
	if not _woke and _t >= float(how["黑"][1]):
		_woke = true
		main.day.wake()
	if _t < float(how["起"]) + float(how["躺"]): return
	_t = -1.0
	main.fade.modulate.a = 0.0
	main.fade.color = _was
	main.player.position = _from
	main.player.carried = false
	main.player.carry_fn = Callable()
	main.busy = false
	main.save_soon()

func _pic(to: CanvasItem, n: String, k := 0, tint := Color.WHITE) -> void:
	var q: Dictionary = how["图"][n]
	var s: Vector2 = Vector2(q["格"][0], q["格"][1]) if q.has("格") else _tex[n].get_size()
	to.draw_texture_rect_region(_tex[n], Rect2(Vector2(q["at"][0], q["at"][1]), s), Rect2(Vector2(s.x * k, 0), s), tint)

func _draw() -> void:
	if _tex.is_empty(): return
	if _t >= 0.0: _window()
	_pic(self, "床头小灯", FLAME[int(_clock / BEAT) % FLAME.size()] if _laid and _open() else 0)
	_pic(self, "铺盖_摊开" if _laid else "铺盖_卷着")

## 窗里的天：0 傍晚，9 夜里，17 天亮。两头和屋里画着的那扇窗叠着淡过去
func _window() -> void:
	var at := 10.0 + 7.0 * _ramp("窗亮") if _woke else 9.0 * _ramp("窗暗")
	var a := minf(_ramp("窗来"), 1.0 - _ramp("窗走"))
	var c: Vector3 = main.air._tints.get("room", Vector3.ONE) if is_instance_valid(main.air) and main.air.on else Vector3.ONE
	var un := Color(1.0 / c.x, 1.0 / c.y, 1.0 / c.z, a)      # 自己画好了明暗，把屋里的颜色抵掉
	_pic(self, "窗里的天", int(at), un)
	if at > floorf(at) and a >= 1.0: _pic(self, "窗里的天", int(at) + 1, Color(un, fmod(at, 1.0)))
