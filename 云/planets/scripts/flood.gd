extends Node2D
## 渠尾涨水：大喝水的每吼一口，一道浪从东往西把渠边的路漫过去，四块石墩淹不着。往东要一块一块赶，往西是顺水漂。
## 设计 → ../云/docs/砂岩星球/玩法_打通和时机.md。数 → data/flood.json，拿 ../云/docs/砂岩星球/打通路/涨水_核.py 算过。水 → flood.gdshader。
## 图 → art/newlook/flood/，../云/tools/sand_town/大秤/渠尾涨水.py 出的（烤、件）。声音 → tools/flood_sfx.py。law.gd 建，挂在区域底下，坐标是镇坐标。
##
## 先后：小螃蟹往石墩上爬 → 半秒后吼起来，顶上滴水、渠面起纹 → 一秒半后浪头过梯脚 → 满三秒多，退干。它打瞌睡那口不吼，浪也不来；它没了，再也不来。
## 往东被赶上：越过身后那块，冲回再往西一块，趴到水退干；趴 early 秒（头一回 FIRST_LIE）以后按键就起来，站在石墩上等。连着冲了三回，第四回只冲到身后那块。水满着从石墩边上迈下去，只是给顶回来。
## 往西被赶上：漂到下一块石墩，脚一沾就接着走。
## 第二回（again）：她从西往东走通过一回，离开以后，细腰的那块石墩倒了，走不到下一块。它吸气的时候水是往回吸的，这时候下水，水带着她往东。
##   看水面上的碎水草往哪漂。下早了给顶回原来这块，下晚了水浅，半路搁下。第三回冲回来的时候水正好掉头，顺手送过去。设计 → ../云/docs/砂岩星球/做法_第二回不一样.md
## 被卷着的样子问 look.washed("roll" / "hop" / "lie" / "up")。
## 头一次从东头（水窖后门）来：走到路口自己站住，往西看一回，镜头跟着带过去，看完了再还给她。不拦路，没有墙。

const DATA := "res://planets/data/flood.json"
const KIT := "res://planets/art/newlook/flood/"
const EARS := preload("res://planets/scripts/ears.gd")
const CRUMB := [Color8(150, 98, 72), Color8(196, 138, 98)]
const WET := Color8(38, 22, 20)
const SHINE := Color8(120, 116, 88)
const SHY := [0.18, 1.1, 1.9, 2.4]       # 螃蟹躲她：几秒躲开、几秒往回挪、几秒挪回来、几秒以后才会再躲
const DROP := Color8(214, 200, 160)
const FULL := -1133.0
const WEEDS: Array[float] = [742, 871, 886, 951, 1012, 1027, 1041, 1155, 1296, 1310, 1433, 1502]      # 水草团原来搁在哪，一簇一簇的
const FIRST_LIE := 1.2                   # 头一回冲倒，趴这么久以后按键就起得来。再早先撑一下又趴回去，看得见水还满着
const NOD := 0.4                         # 趴着的时候按键，撑起来甩水几秒（「up」的头四格）
const PUDDLES: Array[Vector2i] = [Vector2i(724, 15), Vector2i(812, 24), Vector2i(893, 9), Vector2i(1003, 19), Vector2i(1088, 28), Vector2i(1171, 12), Vector2i(1222, 17), Vector2i(1309, 22), Vector2i(1398, 11), Vector2i(1463, 26), Vector2i(1576, 14)]

var law: Node
var main: Node
var area: Node2D
var all: Dictionary = {}
var air: Dictionary = {}                 # 一口气几秒
var home: Vector2 = Vector2.ZERO
var washed_n: int = 0
var _shy: Dictionary = {}               # 哪只螃蟹让她吓着了：第几只 → {t 几秒了, way 往哪边躲}
var _wag: float = 9.0                   # 细腰的那块石墩给踩了一下，过去几秒
var _trod: bool = false
var _proud: float = 0.0                  # 头一回走通，站在东头还等几秒：下一道浪过来的时候镜头回头看一眼

# 大喝水的没了，隔一天：没人催了，有人在第三块石墩上垒了一小摞石子。她落上来，摞子晃一晃，最上头那颗滚下去；走开再来又在上头
const PILE := "res://planets/art/newlook/next_day/石摞.png"      # tools/next_day_bits.py
const PILE_DAY := "canal_day"
const PILE_ON := 2
const PILE_UP: Array[Vector2] = [Vector2(0, 0), Vector2(1, -5), Vector2(-1, -9), Vector2(-1, -12)]      # 四颗，脚底正中离底下那颗多远
var _pile: Texture2D
var _pile_t: float = 9.0                 # 晃了几秒
var _pile_fell: float = -1.0             # 顶上那颗滚下去几秒了，-1 = 还在
var _pile_trod: bool = false

var _near: bool = false
var _live: bool = false                  # 这会儿路上那道浪是真来了的
var _w: float = -9.0                     # 浪头过梯脚几秒，没有浪是 -9
var _t: float = 0.0
var _her: Dictionary = {}                # 正卷着她：{st roll / hop / lie / up, t, to 哪块, x, y, lie 要不要趴, from, wait}
var _side: int = 0                       # 上一块踩稳的是哪一块（4 = 东头路上）
var _row: int = 0                        # 往东连着冲了几回
var _seen: bool = true                   # 看过一回浪了
var _east: bool = false                  # 她是从东头来的
var _hold: String = ""                   # 站住了在看：pass 等浪走过去 / dry 来的时候水正满着，等路露出来
var _cam: float = 0.0
var _stones: Texture2D
var _crab: Texture2D
var _water: ColorRect
var _fore: Node2D
var _floats: Array[Dictionary] = []      # {i 小物件编号, at [原来在哪, 推多远, 吃水]}
var _loops: Dictionary = {}              # 名字 → {node, k, to}
var _tapped: float = 0.0
var _west: bool = false                  # 她在西头待过，这一趟是从那边来的
var _down: bool = false                  # 细腰的那块倒了
var _broken: Texture2D
var _run: float = 0.0                    # 水面上的纹走到哪了：水往东的时候倒着走
var _weed: Texture2D
var _weeds: Array[float] = []            # 碎水草漂到哪
var box: Node2D                          # 引她往西的音乐盒（music_box.gd）

func build(l: Node) -> void:
	law = l
	main = l.main
	area = main.area
	name = "Flood"
	all = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	air = EARS.book().breath
	home = area.book.home_at
	position = home
	_stones = load(KIT + "石墩.png")
	_crab = load(KIT + "螃蟹.png")
	z_index = area.chen_z - int(area.town.Z.player) + int(area.town.Z.out_prop)
	process_physics_priority = 12
	_fore = Node2D.new()
	_fore.z_index = int(area.town.Z.player) - int(area.town.Z.out_prop) + 1      # 人前头，近岸的草后头
	_fore.draw.connect(_draw_fore)
	_water = ColorRect.new()
	var m: ShaderMaterial = ShaderMaterial.new()
	m.shader = load("res://planets/scripts/flood.gdshader")
	m.set_shader_parameter("specks", load(KIT + "渠_噪.png"))
	m.set_shader_parameter("weave", load(KIT + "渠_纹.png"))
	_water.material = m                                                       # 先给材质，air.gd 就不再给它挂别的
	_water.position = Vector2(640, -1176)
	_water.size = Vector2(1240, 108)
	_water.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_fore.add_child(_water)
	add_child(_fore)
	if ["石墩_倒", "碎草"].all(func(n: String) -> bool: return ResourceLoader.exists(KIT + n + ".png")):
		_broken = load(KIT + "石墩_倒.png")
		_weed = load(KIT + "碎草.png")
	_down = _over()
	main.flags[str(all.again.stand)] = not _down
	for k: int in all.stones.size(): _stand(k)
	_weeds.assign(WEEDS)
	_seen = main.flag(str(all.seen)) or main.flag(str(all.gone))
	for n: String in all.floats:
		for i: int in area.town.props.size():
			if str(area.town.props[i].spec.id).ends_with(n): _floats.append({"i": i, "at": all.floats[n]})
	_live = _coming()
	if ResourceLoader.exists(PILE): _pile = load(PILE)
	if all.has("lure") and ["盒", "板"].all(func(n: String) -> bool: return ResourceLoader.exists("res://planets/art/newlook/box/%s.png" % n)):
		var her: GDScript = load("res://planets/scripts/music_box.gd")
		if her != null and her.can_instantiate():
			box = her.new()
			_fore.add_child(box)                                                  # 在水的上面
			box.build(self)

func _exit_tree() -> void:
	if is_instance_valid(main) and not _her.is_empty(): _let_go()
	if is_instance_valid(main) and _hold != "": _go_on()
	for q: Dictionary in _floats: _float_to(q, Vector2.ZERO)

## 石墩顶登记成一条正经的平台路：碰撞、按 ↓ 跳下去、触手探地都照平台来（和 area.gd 的 _build_paths 一样的一份）
func _stand(k: int) -> void:
	var s: Array = all.stones[k]
	var y: float = roundf(road((float(s[0]) + float(s[1])) / 2.0)) - float(all.stone_h)
	var a: Vector2 = home + Vector2(float(s[0]) - 2.0, y)
	var b: Vector2 = home + Vector2(float(s[1]) + 2.0, y)
	var idx: int = area.floor_paths.size()
	var body: StaticBody2D = area._static(area.L_PLATFORM, "Flood_%d" % k)
	body.set_meta("path", idx)
	var made: Array[CollisionShape2D] = [area._segment(body, a, b, true)]
	var pts: Array[Vector2] = [a, b]
	var none: Array[CollisionShape2D] = []
	area.floor_paths.append({"a": "渠尾石墩%d西" % k, "b": "渠尾石墩%d东" % k, "kind": "platform", "points": pts, "requires": str(all.again.stand) if k == int(all.again.down) else "", "shapes": made, "gate_walls": none, "branch_off": false, "house": "", "closed_in": "", "uid": "", "block": -1, "wall": null})
	for c: int in range(ceili(a.x) >> 6, (floori(b.x) >> 6) + 1):              # 那几段列要是已经算过了，重算
		area._segs.get_or_add(c, []).append([a, b, idx])
		if area._ready_cols.erase(c):
			for x: int in range(c << 6, mini((c << 6) + 64, area._columns.size())): area._columns[x] = PackedVector2Array()

# ================================================================ 水在哪
static func _v(a: Array) -> Vector2:
	return Vector2(float(a[0]), float(a[1]))

func road(x: float) -> float:
	var q: Array = all.road
	for i: int in q.size() - 1:
		if x <= float(q[i + 1][0]): return lerpf(float(q[i][1]), float(q[i + 1][1]), maxf((x - float(q[i][0])) / (float(q[i + 1][0]) - float(q[i][0])), 0.0))
	return float(q[-1][1])

## 离浪头几像素，正 = 浪已经过去
func _past(x: float) -> float:
	return _w * float(all.speed) - (float(all.east) - x)

## x 这儿的水面。没有浪就是渠里原来那条线。和 flood.gdshader 一样，少了面上那点小抖
func level(x: float) -> float:
	var brim: float = road(x) + 12.0
	var d: float = _past(x)
	if _w < -1.0 or d < 0.0: return brim
	var top: float = road(x) + 1.0
	var flat: float = FULL + 23.0 * pow(clampf((_w - 3.3) / 3.1, 0.0, 1.15), 1.25)
	var up: float = clampf(d / 42.0, 0.0, 1.0)
	var y: float = top - (top - flat) * up * up * (3.0 - 2.0 * up)
	var e: float = smoothstep(0.0, 1.0, clampf((1690.0 - x) / 80.0, 0.0, 1.0))
	return minf(lerpf(brim, y, e), brim)

## 走通过一回了。图没到就照旧，四块都立着
func _over() -> bool:
	return _broken != null and main.flag(str(all.again.flag))

## 第 k 块还立着
func _stands(k: int) -> bool:
	return not (_down and k == int(all.again.down))

## 水往哪边走：-1 往西冲，1 往东吸
func _way() -> float:
	return 2.0 * smoothstep(float(all.again.turn[0]), float(all.again.turn[1]), _w) - 1.0 if _down else -1.0

## 往东带着走，一秒几像素：水越浅越慢
func _pull(x: float) -> float:
	return float(all.again.pull) * maxf(_way(), 0.0) * clampf((road(x) - level(x) - 2.0) / 6.0, 0.0, 1.0)

func _beat() -> float:
	return EARS.breath(air, main.clock)

## 这一口要不要吼
func _coming() -> bool:
	return not law.choked() and not law.napping() and not main.flag(str(all.gone))

## 踩在第几块石墩的范围里，不在是 -1
func _on(x: float) -> int:
	for k: int in all.stones.size(): if _stands(k) and x >= float(all.stones[k][0]) and x <= float(all.stones[k][1]): return k
	return -1

func _mid(k: int) -> float:
	return (float(all.stones[k][0]) + float(all.stones[k][1])) / 2.0

func _top(k: int) -> float:
	return roundf(road(_mid(k))) - float(all.stone_h)

# ================================================================ 每一步
func _physics_process(dt: float) -> void:
	var p: CharacterBody2D = main.player
	var f: Vector2 = p.feet() - home
	_near = f.x > 200.0 and f.x < 2400.0 and f.y > -1500.0 and f.y < -900.0
	if not _near and _her.is_empty():
		_hush(dt)
		_cam = 0.0
		_w = -9.0
		_live = _coming()
		if _down != _over():                                                   # 走远了才倒，回来看见它已经歪在那儿
			_down = _over()
			main.set_flag(str(all.again.stand), not _down)
		return
	_t = fmod(_t + dt, 992.0)
	var u: float = _beat()
	var early: float = float(all.come) - 0.45                                  # 梯脚往东那一截先鼓起来
	if u >= early: _live = _coming() if _w < -1.0 or _w > 3.0 else _live       # 正好这一下定：吼了才来
	_w = u - float(all.come) if u >= early else u + EARS.beat(air) - float(all.come)
	if not _live or _w > 6.8: _w = -9.0
	_drift(dt)
	_touch(p, f, dt)
	if _piled(): _nudge(p, f, dt)
	if not _her.is_empty(): _carry(dt)
	else:
		_track(p, f)
		if _caught(p, f): _take(p, f)
	_first(f, dt)
	_look_back(f, dt)
	_float_all(u)
	_sounds(f, u, dt)

func _piled() -> bool:
	return _pile != null and main.flag(PILE_DAY) and main.flag(str(all.gone)) and _stands(PILE_ON)

func _pile_foot() -> Vector2:
	return Vector2(roundf(_mid(PILE_ON)) - 7.0, _top(PILE_ON) + 1.0)

func _nudge(p: CharacterBody2D, f: Vector2, dt: float) -> void:
	_pile_t += dt
	if _pile_fell >= 0.0:
		_pile_fell += dt
		if absf(f.x - _mid(PILE_ON)) > 320.0: _pile_fell = -1.0
	var on: bool = p.state == "ground" and _on(f.x) == PILE_ON and absf(f.y - _top(PILE_ON)) < 5.0
	if on and not _pile_trod:
		_pile_t = 0.0
		if _pile_fell < 0.0:
			_pile_fell = 0.0
			_voice("crumbs")
	_pile_trod = on

func _draw_pile() -> void:
	var foot: Vector2 = _pile_foot()
	for i: int in 4:
		var at: Vector2 = foot + PILE_UP[i]
		at.x += roundf(0.55 * i * exp(-3.2 * _pile_t) * sin(15.0 * _pile_t - 0.5 * i))
		if i == 3 and _pile_fell >= 0.0:                      # 先晃 0.3 秒再滚：往西蹦下石墩，落在路上
			var u: float = maxf(_pile_fell - 0.3, 0.0)
			var x: float = at.x - minf(u, 0.75) * 44.0
			var low: float = _top(PILE_ON) + 1.0 if x > float(all.stones[PILE_ON][0]) - 2.0 else road(x) + 1.0
			at = Vector2(x, minf(at.y - 40.0 * u + 330.0 * u * u, low))
		draw_texture_rect_region(_pile, Rect2(at.round() - Vector2(7, 9), Vector2(14, 9)), Rect2(14 * i, 0, 14, 9))

## 水没来的时候碰一碰：螃蟹往旁边横一步，等一会儿再挪回来；细腰的那块石墩踩上去晃一下，腰上掉渣
func _touch(p: CharacterBody2D, f: Vector2, dt: float) -> void:
	_wag += dt
	for n: int in _shy.keys():
		_shy[n].t += dt
		if float(_shy[n].t) > SHY[3]: _shy.erase(n)
	var k: int = int(all.again.down)
	var on: bool = _stands(k) and _on(f.x) == k and p.state == "ground" and absf(f.y - _top(k)) < 5.0
	if on and not _trod:
		_wag = 0.0
		_voice("crumbs")
	_trod = on
	if not _her.is_empty() or p.carried or p.state != "ground" or p.look.disguised(): return
	var u: float = _beat()
	for n: int in all.crabs.size():
		if _shy.has(n) or _crab_runs(n, u): continue
		var c: Vector2 = _crab_at(n, u)
		if absf(c.x - f.x) > 15.0 or absf(c.y - f.y) > 12.0: continue
		_shy[n] = {"t": 0.0, "way": 1.0 if c.x >= f.x else -1.0}
		_voice("crab_walk", c)

## 躲开几像素。站在石墩顶上的只有一点地方可挪
func _sidle(n: int, at: Vector2) -> Vector2:
	if not _shy.has(n): return at
	var t: float = float(_shy[n].t)
	var k: float = smoothstep(0.0, SHY[0], t) * (1.0 - smoothstep(SHY[1], SHY[2], t))
	var high: bool = at.y < road(at.x) - 14.0
	var x: float = at.x + float(_shy[n].way) * (4.0 if high else 11.0) * k
	return Vector2(x, at.y + (0.0 if high else road(x) - road(at.x)))

## 最后踩稳的是哪一头，往哪边走就看它
func _track(p: CharacterBody2D, f: Vector2) -> void:
	if absf(f.y - road(f.x)) > 60.0: return
	var k: int = _on(f.x)
	if f.x > float(all.stones[-1][1]):
		if _west and not main.flag(str(all.gone)) and not main.flag(str(all.again.flag)):
			main.open_up(str(all.again.flag))      # 赶着浪走通了一回
			_proud = 10.0
		_side = 4
		_west = false
	elif f.x < float(all.stones[1][1]): _west = true
	if k >= 0 and f.x <= float(all.stones[-1][1]) and p.state == "ground" and (k == 0 and level(f.x) > road(f.x) or f.y < road(f.x) - 14.0): _side = k
	if _side >= 3: _row = 0

func _caught(p: CharacterBody2D, f: Vector2) -> bool:
	if _w < -1.0 or f.x < float(all.zone[0]) or f.x > float(all.zone[1]) or main.busy or p.frozen or p.carried or p.state == "climb": return false
	if _way() > 0.0: return f.x < float(all.stones[-1][0]) and f.y < road(f.x) + 8.0 and level(f.x) < road(f.x) - float(all.again.deep) and f.y > level(f.x) + 4.0
	return f.y < road(f.x) + 8.0 and level(f.x) < road(f.x) - 4.0 and f.y > level(f.x) + 4.0

func _take(p: CharacterBody2D, f: Vector2) -> void:
	washed_n += 1
	var behind: int = 0
	for k: int in all.stones.size(): if _stands(k) and float(all.stones[k][0]) <= f.x: behind = k
	var edge: float = f.x - float(all.stones[behind][1])
	_her = {"st": "roll", "t": 0.0, "to": behind, "x": f.x, "y": f.y, "lie": false, "from": f, "wait": 0.0, "nod": 9.0, "east": _way() > 0.0, "sent": false}
	if _her.east:                                                              # 水正往东吸
		_her.to = _next_stone(f.x)
		p.facing = -1                                                          # 图是背朝着水去的那边画的
	elif behind < 3 and _side <= behind:                                         # 往东
		if edge < float(all.back) and _past(f.x) > 160.0: _her.st = "hop"         # 水早就满了，自己迈下来的
		else:
			_row += 1
			_her.lie = true
			_her.sent = _down and behind == 0 and _row % int(all.again.mercy) == 0
			_her.to = behind if _down or _row % 4 == 0 or edge <= 0.0 else _back_stone(behind)      # 已经贴着石墩了，差一跳：就近
	main.busy = true
	p.look.cancel_hide()
	p.locked = false
	p.frozen = true
	p.carried = true
	p.carry_fn = Callable()
	law.sfx("splash_in")

## x 往东头一块立着的
func _next_stone(x: float) -> int:
	for k: int in all.stones.size(): if _stands(k) and float(all.stones[k][0]) > x - 8.0: return k
	return all.stones.size() - 1

## 第 k 块再往西一块立着的
func _back_stone(k: int) -> int:
	for i: int in range(k - 1, -1, -1): if _stands(i): return i
	return 0

func _go(st: String) -> void:
	_her.st = st
	_her.t = 0.0
	_her.from = Vector2(_her.x, _her.y)

func _carry(dt: float) -> void:
	var p: CharacterBody2D = main.player
	var h: Dictionary = _her
	h.t += dt
	var k: int = h.to
	match str(h.st):
		"roll" when h.east:                                                      # 往东带
			var v: float = _pull(h.x)
			h.x += v * dt
			h.y = move_toward(h.y, minf(level(h.x) + 14.0, road(h.x) + 1.0), 220.0 * dt)
			if h.x >= float(all.stones[k][0]) - 8.0: _go("hop")
			elif road(h.x) - level(h.x) < 2.6:                                   # 水浅了，搁在路上
				h.to = 0
				for i: int in all.stones.size(): if _stands(i) and float(all.stones[i][0]) <= h.x: h.to = i
				_go("up")
				_voice("flood_shake")
		"roll":
			h.x -= float(all.carry) * dt
			if h.sent:                                                           # 冲到石墩跟前，水掉头了，又给带回去
				h.x = maxf(h.x, float(all.stones[0][1]) + 12.0)
				if _way() > 0.0:
					h.east = true
					h.lie = false
					h.to = _next_stone(h.x)
					p.facing = -1
			var under: float = minf(level(h.x) + 14.0, road(h.x) + 1.0)
			var mid: int = _on(h.x)
			if mid > k: under = minf(under, _top(mid) + 3.0)                     # 半路那块：从它顶上翻过去
			h.y = move_toward(h.y, under, 220.0 * dt)
			if not h.sent and h.x <= float(all.stones[k][1]) + 8.0: _go("hop")
		"hop":
			var s: float = minf(h.t / 0.32, 1.0)
			h.x = lerpf(h.from.x, _mid(k), s)
			h.y = lerpf(h.from.y, _top(k), s) - 34.0 * s * (1.0 - s)
			if s >= 1.0:
				law.sfx("pat")
				if h.lie:
					_go("lie")
					h.wait = maxf(fposmod(float(all.dry) - _beat(), EARS.beat(air)) + float(all.shake) - float(all.rise), 0.8)
					if _beat() > float(all.dry) and _beat() < float(all.come): h.wait = 0.8      # 落到石墩上的时候水已经退干了：不用再趴一整口气
				else:
					_let_go()
					return
		"lie":
			var up: bool = h.t >= (float(all.early) if washed_n > 1 or _down else FIRST_LIE) and (p._held("left") or p._held("right") or p._held("jump") or p._held("hide"))      # 石墩淹不着，水满着走下去也只是给顶回来
			for a: String in ["left", "right", "up", "down", "jump", "hide"]:                          # 还起不来：撑起来甩甩水，又趴下
				if h.nod < NOD + 0.25 or up or float(h.wait) - h.t < NOD or not p._tapped(a): continue
				h.nod = 0.0
				law.sfx("pat")
			h.nod += dt
			if h.t >= float(h.wait) or up:
				_go("up")
				_voice("flood_shake")
		"up":
			h.y = move_toward(h.y, _top(k) if h.x >= float(all.stones[k][0]) and h.x <= float(all.stones[k][1]) else road(h.x), 60.0 * dt)
			if h.t >= float(all.rise):
				_let_go()
				return
	p.position = home + Vector2(h.x, h.y) - (p.feet() - p.position)
	_pose(p.look)
	p.look.tick(dt)

func _pose(look: Node2D) -> void:
	if look.has_method("washed"): look.washed("up" if _her.st == "lie" and _her.nod < NOD else str(_her.st))

func _let_go() -> void:
	var p: CharacterBody2D = main.player
	_side = int(_her.to)
	_her = {}
	p.carried = false
	p.carry_fn = Callable()
	p.place(p.position - Vector2(0, 1))
	p.frozen = false
	main.busy = false

# ================================================================ 头一次从东头来
func _first(f: Vector2, dt: float) -> void:
	var q: Dictionary = all.first
	var p: CharacterBody2D = main.player
	var here: bool = absf(f.y - road(f.x)) < 80.0
	if _hold != "":
		if main.busy or p.carried or p.stun > 0.0 or not _coming(): _go_on()      # 出了别的事，或者它打瞌睡了，等不来的
		else:
			p.frozen = true
			p.lead = 0
			if absf(p.velocity.x) < 2.0: p.facing = -1
			var u: float = _beat()
			if u > float(air.suck) + float(air.stop) and u < float(all.come) - 0.3: p.look.gaze(home + Vector2(f.x - 70.0, f.y - 110.0))      # 吼起来，先抬头看顶上滴水
			if _w > float(q[_hold]) and _w < float(q[_hold]) + 1.0:
				_seen = true
				main.open_up(str(all.seen))                                    # 记进 memory.opened，读档还认得
				_go_on()
	elif not _seen and here and p.state == "ground":
		if f.x > float(q.x) + 2.0: _east = true
		elif f.x < float(q.low): _east = false
		var brake: float = p.velocity.x * p.velocity.x * p.DECEL_TIME / (2.0 * p.RUN_SPEED)
		if _east and p.facing < 0 and f.x - brake <= float(q.x) and f.x > float(q.low) and _coming() and not (main.busy or p.frozen or p.locked or p.carried or p.duck or p.stun > 0.0):
			_hold = "dry" if _w >= float(q["pass"]) and _w < float(q.dry) else "pass"
			p.frozen = true
	_cam = move_toward(_cam, 1.0 if _hold != "" else 0.0, dt * (1.6 if _hold != "" else 0.7))

func _go_on() -> void:
	_hold = ""
	_east = false
	if not main.busy and not main.player.carried: main.player.frozen = false

## 头一回走通：还站在东头的话，下一道浪从脚边过去，镜头跟着往西让一眼，刚走过的那条路全淹了
func _look_back(f: Vector2, dt: float) -> void:
	if _proud <= 0.0: return
	_proud -= dt
	if f.x < float(all.stones[-1][0]) or f.x > float(all.stones[-1][1]) + 180.0: _proud = 0.0
	elif _w > -0.1 and _w < 0.8:
		_proud = 0.0
		law.let_see(Vector2(-140.0, 0.0), 2.0, 0.6)

## 镜头往西挪多少（law.gd 每帧问）
func look() -> Vector2:
	return Vector2(float(all.first.side) * smoothstep(0.0, 1.0, _cam), 0)

# ================================================================ 漂起来的
## 坐着的盆漂到这儿，跟着水面抬
func _lift_boats() -> void:
	if _w < -1.0: return
	for u: Node2D in area.unders:
		if u.get("boats") == null or u.get("swell") == null: continue
		var up: float = 0.0
		for b: Dictionary in u.boats:
			var x: float = float(b.x) + u.at.x - home.x
			if x < float(all.zone[1]): up = maxf(up, road(x) + 12.0 - level(x))
		if up > 0.0: u.swell = maxf(u.swell, up)

func _float_all(u: float) -> void:
	for q: Dictionary in _floats:
		var a: Array = q.at
		var x: float = float(a[0])
		var by: float = _past(x) / float(all.speed)
		var off: Vector2 = Vector2.ZERO
		if _w > -1.0 and by > 0.0:                                              # 浪一到就推出去，水晃回来又荡回来
			off.x = -float(a[1]) * (1.0 - exp(-by / 0.35)) * exp(-maxf(by - 0.8, 0.0) / 1.6)
			var y: float = minf(level(x + off.x) + float(a[2]), road(x + off.x) + 1.0)
			if y < road(x): off.y = y - road(x) - 1.0 + 1.2 * sin(_t * 3.0 + x)
		elif u > float(air.suck) + float(air.stop) and _coming() and float(a[0]) > 780.0: off.x = signf(sin(_t * 40.0))      # 吼的时候木盆在墙根一碰一碰
		_float_to(q, off.round())

func _float_to(q: Dictionary, off: Vector2) -> void:
	var p: Dictionary = area.town.props[q.i]
	if p.gone or area.v(p.spec.at) != p.born: off = Vector2.ZERO                # 让她挪过、拿走了，就不管
	for part: String in ["node", "lit"]:
		if is_instance_valid(p.get(part)): (p[part] as Sprite2D).offset = off
	if is_instance_valid(p.get("shadow")): (p.shadow as Sprite2D).visible = off.y == 0.0

# ================================================================ 声音：全都慢慢起来、慢慢收掉
func _db(d: float) -> float:
	var q: Dictionary = all.voice
	if d > float(q.far): return -80.0
	return lerpf(float(q.db), float(q.faint), clampf(d / float(q.far), 0.0, 1.0))

func _voice(n: String, at: Vector2 = Vector2.INF) -> void:
	var path: String = "res://planets/audio/sfx/%s.wav" % n
	var db: float = _db(0.0 if at == Vector2.INF else at.distance_to(main.player.feet() - home))
	if DisplayServer.get_name() == "headless" or db <= -80.0 or not ResourceLoader.exists(path): return
	var a: AudioStreamPlayer = AudioStreamPlayer.new()
	a.stream = load(path)
	a.volume_db = db
	a.finished.connect(a.queue_free)
	add_child(a)
	a.play()

## 一直响着的：run 浪头过来、lap 满着的水、fall 退下去
func _loop(n: String, to: float, d: float, dt: float) -> void:
	var path: String = "res://planets/audio/sfx/flood_%s.wav" % n
	if not _loops.has(n):
		if to <= 0.0 or DisplayServer.get_name() == "headless" or not ResourceLoader.exists(path): return
		var a: AudioStreamPlayer = AudioStreamPlayer.new()
		var s: AudioStreamWAV = load(path)
		s.loop_mode = AudioStreamWAV.LOOP_FORWARD
		s.loop_end = int(s.get_length() * s.mix_rate)
		a.stream = s
		a.volume_db = -80.0
		add_child(a)
		a.play(fmod(_t, s.get_length()))
		_loops[n] = {"node": a, "k": 0.0}
	var q: Dictionary = _loops[n]
	q.k = move_toward(float(q.k), to, dt / 0.45)
	q.node.volume_db = maxf(_db(d) + linear_to_db(maxf(float(q.k), 0.0001)), -80.0)
	if q.k <= 0.0 and to <= 0.0:
		q.node.queue_free()
		_loops.erase(n)

func _sounds(f: Vector2, u: float, dt: float) -> void:
	var on: bool = _w > -1.0
	var head: float = float(all.east) - _w * float(all.speed)                    # 浪头在哪
	var high: float = maxf(-1160.0 - f.y, 0.0)                                   # 在上头那层听着远一点
	var side: float = maxf(maxf(600.0 - f.x, f.x - 1690.0), 0.0)
	_loop("run", 1.0 if on and _w < 2.3 else 0.0, absf(f.x - clampf(head, 600.0, 1690.0)) * 0.7 + high, dt)
	_loop("lap", 0.55 if on and _w > 0.6 and _w < 5.0 else 0.0, side + high, dt)
	_loop("fall", 0.8 if on and _w > (2.4 if _down else 3.2) and _w < 6.0 else 0.0, side + high, dt)
	if not _coming(): return
	var was: float = u - dt
	if was < float(all.crab) and u >= float(all.crab): _voice("flood_crab", Vector2(clampf(f.x, 884.0, 1486.0), -1122))
	var roar: float = float(air.suck) + float(air.stop)
	for i: int in all.drips.size():
		var t: float = roar + float(i * 13 % 7) * 0.22 + 0.55
		if was < t and u >= t: _voice("flood_drip%d" % (i % 3), Vector2(float(all.drips[i]), -1122))
	if u > roar and u < float(all.come) + 0.5 and _t - _tapped > 0.33 or _tapped > _t:
		_tapped = _t
		if u > roar and u < float(all.come) + 0.5: _voice("flood_tap", Vector2(798, -1120))

func _hush(dt: float) -> void:
	for n: String in _loops.keys(): _loop(n, 0.0, 0.0, dt)

# ================================================================ 画
func _process(_dt: float) -> void:
	var mid: Vector2 = area.origin + main.VIEW / 2.0 - home
	visible = mid.x > 380.0 and mid.x < 2620.0 and mid.y < -900.0 and mid.y > -1420.0
	if not visible: return
	_lift_boats()                                                               # drinker.gd 每帧先写一遍 swell，跟在它后头
	var u: float = _beat()
	var m: ShaderMaterial = _water.material
	var roar: float = u - float(air.suck) - float(air.stop) if _coming() else -1.0
	m.set_shader_parameter("w", _w)
	m.set_shader_parameter("t", _run)
	m.set_shader_parameter("roar", roar)
	m.set_shader_parameter("dusk", main.air.dusk() if main.air else 0.0)
	_water.visible = _w > -1.0 or roar > 0.0
	queue_redraw()
	_fore.queue_redraw()

func _draw() -> void:
	var u: float = _beat()
	if _w > 4.4:                                                               # 水刚退下去，路面还是湿的
		var k: float = clampf((6.8 - _w) / 1.4, 0.0, 1.0)
		for i: int in 24:
			var x: float = 700.0 + i * 40.0
			if level(x) > road(x) + 1.0: draw_rect(Rect2(x, roundf(road(x + 20.0)), 40, 5), Color(WET, 0.34 * k))
		for q: Vector2i in PUDDLES: if level(float(q.x)) > road(float(q.x)) + 1.0: draw_rect(Rect2(q.x, roundf(road(float(q.x) + q.y / 2.0)), q.y, 1), Color(SHINE, 0.6 * k))
	for k: int in all.stones.size():
		if not _stands(k):
			draw_texture(_broken, Vector2(roundf(_mid(k)) - 62.0, roundf(road(_mid(k))) - 31.0))
			continue
		var wag: float = roundf(1.7 * exp(-3.0 * _wag) * sin(13.0 * _wag)) if k == int(all.again.down) and _wag < 1.2 else 0.0
		draw_texture_rect_region(_stones, Rect2(roundf(_mid(k)) - 38.0 + wag, roundf(road(_mid(k))) - 31.0, 76, 38), Rect2(76 * k, 0, 76, 38))
	if _piled(): _draw_pile()
	for n: int in all.crabs.size():
		var c: Vector2 = _sidle(n, _crab_at(n, u)).round()
		var busy: bool = _shy.has(n) and (float(_shy[n].t) < SHY[0] or float(_shy[n].t) > SHY[1] and float(_shy[n].t) < SHY[2])
		draw_texture_rect_region(_crab, Rect2(c.x - 5.0, c.y - 5.0, 11, 7), Rect2(11 * (int(_t * 12.0 + n) % 2) if busy or _crab_runs(n, u) else 0, 0, 11, 7))

func _crab_way(n: int) -> Array:                                            # [家, 石墩边, 站哪, 路上几秒]
	var q: Array = all.again.crabs[n] if _down else all.crabs[n]
	var s: Array = all.stones[int(q[1])]
	var to: float = _mid(int(q[1])) + float(q[2])
	var edge: float = float(s[0]) - 4.0 if float(q[0]) < to else float(s[1]) + 4.0
	return [float(q[0]), edge, to, absf(edge - float(q[0])) / 95.0]

## 走了 s 秒走到哪：路上跑，贴着石墩侧面上去，翻到顶上
func _crab_path(w: Array, s: float) -> Vector2:
	if s < w[3]: return Vector2(move_toward(w[0], w[1], s * 95.0), road(w[0]))
	s -= w[3]
	if s < 0.3: return Vector2(w[1], road(w[1]) - 22.5 * s / 0.3)
	return Vector2(lerpf(w[1], w[2], minf((s - 0.3) / 0.15, 1.0)), road(w[2]) - 22.5)

func _crab_at(n: int, u: float) -> Vector2:
	var w: Array = _crab_way(n)
	var start: float = float(all.crab) + float(n * 37 % 20) / 60.0
	var down: float = float(all.dry) - 0.15 + float(n * 53 % 20) / 60.0
	if u >= start: return _crab_path(w, u - start) if _coming() else _crab_path(w, 0.0)
	if not _live: return _crab_path(w, 0.0)
	return _crab_path(w, 9.0) if u < down else _crab_path(w, maxf(w[3] + 0.45 - (u - down), 0.0))

func _crab_runs(n: int, u: float) -> bool:
	return _crab_at(n, u).distance_to(_crab_at(n, u - 0.05)) > 0.5

## 碎水草：石墩倒了带出来的。浪来了往西冲，它吸气就掉头往东，和带着她走的是同一股水
func _drift(dt: float) -> void:
	var way: float = _way()
	_run = fposmod(_run + dt * (way if way < 0.0 else 3.0 * way) * -1.0, 992.0)
	if not _down: return
	for i: int in WEEDS.size():
		if _w < -1.0: _weeds[i] = WEEDS[i]
		elif _past(_weeds[i]) < 24.0: continue
		elif way < 0.0: _weeds[i] += way * float(all.again.weed) * dt
		else: _weeds[i] += _pull(_weeds[i]) * (0.55 + 0.03 * float(i % 9)) * dt

func _draw_weeds() -> void:
	if not _down or _w < 0.0: return
	var gone: float = clampf((6.7 - _w) / 0.9, 0.0, 1.0)
	for i: int in WEEDS.size():
		var x: float = roundf(_weeds[i])
		if x < 668.0 or x > 1600.0: continue
		var show: float = gone * clampf((_past(x) - 40.0) / 40.0, 0.0, 1.0)       # 跟在浪头后面冒出来，不凭空跳出来
		if show <= 0.0: continue
		var y: float = minf(level(x) + float(i % 4) * 1.5 + 1.2 * sin(_t * 2.6 + float(i) * 1.7), road(x) - 2.0)
		_fore.draw_texture_rect_region(_weed, Rect2(x - 9.0, roundf(y) - 5.0, 18, 9), Rect2(18 * (i % 3), 0, 18, 9), Color(1, 1, 1, show))

func _draw_fore() -> void:
	_draw_weeds()
	if _wag < 0.7:                                                             # 腰上掉的渣
		var mid: float = _mid(int(all.again.down))
		for i: int in 9:
			var late: float = float(i * 7 % 5) * 0.05
			var t: float = _wag - late
			var y: float = road(mid) - 13.0 + 200.0 * t * t
			if t > 0.0 and y < road(mid) - 1.0: _fore.draw_rect(Rect2(roundf(mid + float(i * 11 % 25) - 12.0 + float(i % 3 - 1) * 14.0 * t), roundf(y), 1 + i % 2, 1), CRUMB[i % 2])
	if not _coming(): return
	var u: float = _beat() - float(air.suck) - float(air.stop)
	if u <= 0.0: return
	for i: int in all.drips.size():                                            # 吼起来，顶上震下来的水
		var x: float = float(all.drips[i])
		var t: float = u - float(i * 13 % 7) * 0.22
		var y: float = -1256.0 + fmod(x * 7.0, 40.0) + 420.0 * t * t
		if t > 0.0 and y < road(x) - 4.0: _fore.draw_rect(Rect2(x, roundf(y), 1, 4), DROP)
