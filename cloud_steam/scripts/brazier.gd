extends Node2D
## 飞船边的火盆。作者定的：什么都能烧，越重火越旺，烧够了飞船才飞得起来。设计 → ../云/docs/砂岩星球/做法_火盆.md
##   站在跟前拉开大衣（coat.gd），E 就是扔进火里：coat.gd 问 wants()，挑好了交给 take()。账在 economy.gd 的 burn_at()，够不够也是它的 fuel_to_leave。
##   火平时多高 = low + 烧进去的重量，存档里本来就有这个数；每满 each 亮一扇舷窗；够了四扇全亮，E 变回放下。不飞，不出字。
##   落地一秒，盆里蹦一颗火星，主角转过来；头一回站到跟前伸触手烤一下。都只演一回，按一下就走得了（memory.fire_met：1 看见过，2 烤过）。
## 开关和数 → data/brazier.json。图和它们的位置 → art/newlook/brazier/件.json，没有图就整个不出来。main.gd 的 load_area() 里建。
## 火光照到主角、飞船、沙地上归 sun.gd / air.gd：来问 glow()。

const RULES := "res://data/brazier.json"
const KIT := "res://art/newlook/brazier/"
const BEAT := 0.1                        # 作者定的：动画一拍 100 毫秒
const FLY := 0.42
const SHY := 2.0                         # 舍不得的那样，多久以内再按一次才算
const EDGE := 160.0

var area: Node2D
var main: Node
var eco: RefCounted
var rule: Dictionary
var kit: Dictionary
var foot := Vector2.ZERO                 # 盆脚正中，世界坐标
var mouth := Vector2.ZERO                # 盆口正中
var _o := Vector2.ZERO                   # 那一块的左上角
var _pics := {}
var _pot := Node2D.new()                 # 盆，跟着天色暗
var _own := Node2D.new()                 # 傍晚的盆、亮的窗：自己画好颜色的
var _fire := Node2D.new()
var _add := Node2D.new()                 # 火光，叠亮
var _seen := 0.0                         # 火现在照多重画（东西落进去了才算）
var _jump := 0.0                         # 刚扔进去，多跳几像素
var _dip := 0.0                          # 她伸手过来，火缩一下
var _lit := [0.0, 0.0, 0.0, 0.0]
var _tail := 0.0
var _air: Array[Dictionary] = []         # 正飞着的：{tex, cut, from, t, w, wet}
var _steam := -1.0
var _bits: Array[Dictionary] = []        # 火星：{at, v, life}
var _shy := {}                           # {id, t}
var _here := 0.0                         # 进来几秒了
var _still := 0.0                        # 在跟前站了几秒
var _warm := -1.0                        # 正烤着，第几秒
var _rng := RandomNumberGenerator.new()

func _ready() -> void:
	area = get_parent() as Node2D
	main = area.main
	eco = main.eco
	rule = JSON.parse_string(FileAccess.get_file_as_string(RULES))
	_o = main.people.corner(str(rule.block)) if area.stream != null else Vector2.INF
	if not rule.on or eco == null or _o == Vector2.INF or not FileAccess.file_exists(KIT + "件.json"):
		for n: Node2D in [_pot, _own, _fire, _add]: n.free()
		queue_free()
		return
	name = "火盆"
	kit = JSON.parse_string(FileAccess.get_file_as_string(KIT + "件.json"))
	for k: String in kit: if kit[k] is Dictionary and kit[k].has("图") and ResourceLoader.exists(KIT + str(kit[k]["图"]) + ".png"): _pics[k] = load(KIT + str(kit[k]["图"]) + ".png")
	foot = _o + area.v(rule.at)
	mouth = foot - area.v(kit["盆"]["脚"]) + area.v(kit["盆"]["口"])
	z_index = int(area.chen_z) - 1
	for n: Node2D in [_pot, _own, _fire, _add]:
		if n != _pot: n.material = CanvasItemMaterial.new()      # 自己带一份材质，air.gd 就不来染它
		add_child(n)
	(_add.material as CanvasItemMaterial).blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_pot.draw.connect(_draw_pot)
	_own.draw.connect(_draw_own)
	_fire.draw.connect(_draw_fire)
	_add.draw.connect(_draw_add)
	_seen = float(eco.s.fuel)
	for i in 4: _lit[i] = float(_window(i))
	_tail = float(enough())

# ---------------------------------------------------------------- 账
func need() -> int: return int(eco.planet().get("fuel_to_leave", 0))
func enough() -> bool: return int(eco.s.fuel) >= need()
func _window(i: int) -> bool: return _seen >= float(rule.each) * (i + 1)

## coat.gd 问：她拉着大衣站在这儿，挑好的是不是给火。够了就不要了，不让白扔
func wants(feet: Vector2) -> bool:
	return absf(feet.x - foot.x) <= float(rule.near) and absf(feet.y - foot.y) < 12.0 and not enough()

func hint() -> String: return "hint_coat_fire"

## coat.gd 交过来：包里第 k 条里的一个，图标和它现在在哪。返回 economy.gd 那种 {ok, why, gone}；why = shy 是她自己舍不得，再按一次才烧
func take(k: int, icon: Texture2D, cut: Rect2, from: Vector2, sure := false) -> Dictionary:
	var id := str(eco.s.bag[k].id)
	if _dear(id) and str(_shy.get("id", "")) != id:
		_shy = {"id": id, "t": SHY}
		if main.player.look.has_method("reach"): main.player.look.reach(mouth, 0.05)
		_dip = 1.0
		return {"ok": false, "why": "shy"}
	var r: Dictionary = eco.burn_at(k, sure)
	if not r.ok: return r
	_shy = {}
	_air.append({"id": id, "tex": icon, "cut": cut, "from": from, "t": 0.0, "w": int(eco.data.items[id].weight), "wet": id in rule.wet})
	return r

## 只有这一只了，别处还用得上
func _dear(id: String) -> bool:
	if not rule.keep.has(id) or eco.count(id) > 1: return false
	var q: Dictionary = rule.keep[id]
	if q.has("given") and main.flag(str(q.given)): return false
	var who: Dictionary = eco.s.places[eco.s.planet].people.get(str(q.get("from", "")), {})      # 他那儿还有，就不是最后一只
	return int(who.get("stock", {}).get(id, 0)) == 0

# ---------------------------------------------------------------- 火
func tall() -> float:
	return maxf(minf(float(rule.low) + _seen, float(rule.most)) + _jump - 3.0 * _dip, 3.0)

## 给管光的：[火心的世界坐标, 照多远, 多亮]。白天淡，傍晚浓，跟着火一明一暗
func glow() -> Array:
	var dusk: float = main.air.dusk() if is_instance_valid(main.air) and main.air.on else 0.0
	var t := floorf(main.clock / BEAT)
	return [mouth - Vector2(0, tall() * 0.4), 24.0 + tall() * 2.2, (0.35 + 0.65 * dusk) * (0.88 + 0.08 * sin(t * 1.9) + 0.04 * sin(t * 4.3))]

func _land(q: Dictionary) -> void:
	_seen += float(q.w)
	_jump = float(rule.jump.get(str(q.w), 6))
	if q.wet: _steam = 0.0
	_spark(4 + 2 * int(q.w))
	main.people.law.sfx("box_pop")

func _spark(n: int) -> void:
	for i in n: _bits.append({"at": mouth + Vector2(_rng.randf_range(-5.0, 5.0), -2.0), "v": Vector2(_rng.randf_range(-26.0, 26.0), _rng.randf_range(-95.0, -45.0)), "life": _rng.randf_range(0.35, 0.8)})

func _physics_process(dt: float) -> void:
	if kit.is_empty(): return
	visible = Rect2(main.cam_pos, main.VIEW).grow(EDGE).has_point(foot)
	if not _shy.is_empty():
		_shy.t -= dt
		if _shy.t <= 0.0: _shy = {}
	for i in range(_air.size() - 1, -1, -1):
		var q := _air[i]
		q.t += dt / FLY
		if q.t >= 1.0:
			_air.remove_at(i)
			_land(q)
	if _air.is_empty(): _seen = float(eco.s.fuel)      # 读档、飞走了，跟回账上的数
	_jump = maxf(_jump - _jump * dt * 3.0 / float(rule.fall) - dt, 0.0)
	_dip = move_toward(_dip, 0.0, dt / 0.5)
	if _steam >= 0.0:
		_steam += dt
		if not kit.has("白汽") or _steam >= BEAT * float(kit["白汽"]["格"]): _steam = -1.0
	for i in 4: _lit[i] = move_toward(_lit[i], float(_window(i)), dt / 0.8)
	_tail = move_toward(_tail, float(enough() and _air.is_empty()), dt / 1.5)
	for i in range(_bits.size() - 1, -1, -1):
		var b := _bits[i]
		b.v.y += 190.0 * dt
		b.at += b.v * dt
		b.life -= dt
		if b.life <= 0.0: _bits.remove_at(i)
	if not visible: return
	_play(dt)
	for n: Node2D in [_pot, _own, _fire, _add]: n.queue_redraw()

## 两段只演一回的：落地那颗火星，头一回在跟前站住。不锁键
func _play(dt: float) -> void:
	var p: CharacterBody2D = main.player
	var met: int = int(main.memory.get("fire_met", 0))
	var idle: bool = not main.busy and p.state == "ground" and not p.locked and not p.frozen and not p.carried and not p.hands and p.axis() == 0 and absf(p.velocity.x) < 8.0
	var d: Vector2 = foot - p.feet()
	if not p.look.has_method("reach"): return               # --look= 换了别的角色
	if met == 0 and absf(d.x) < 200.0:
		_here += dt
		if _here >= 1.0:
			_spark(1)
			main.people.law.sfx("box_pop")
			if idle and d.x != 0.0: p.facing = int(signf(d.x))
			main.memory["fire_met"] = 1
	var near := absf(d.x) <= float(rule.warm) and absf(d.y) < 12.0
	_still = _still + dt if idle and near else 0.0
	if _warm < 0.0 and met == 1 and _still >= 0.5:
		_warm = 0.0
		if d.x != 0.0: p.facing = int(signf(d.x))
		p.look.reach(mouth + Vector2(-signf(d.x) * 8.0, 0.0))
	if _warm >= 0.0:
		if _still <= 0.0:                 # 走开了：look 自己收手，下回再烤
			p.look.reach(Vector2.INF)
			_warm = -1.0
			return
		var was := _warm
		_warm += dt
		if was < 0.9 and _warm >= 0.9: _dip = 1.0      # 火缩一下，触手也缩回来
		if was < 1.15 and _warm >= 1.15:
			p.look.reach(Vector2.INF)
			main.memory["fire_met"] = 2
			_warm = -1.0
	if _tail > 0.5 and near and _still > 0.0: p.look.gaze(_o + area.v(rule.windows[1]) - Vector2(0, 110))      # 够了：站着就抬头看船

# ---------------------------------------------------------------- 画
func _dusk() -> float: return main.air.dusk() if is_instance_valid(main.air) and main.air.on else 0.0

func _draw_pot() -> void:
	if kit.is_empty() or not _pics.has("盆"): return
	_pot.draw_texture(_pics["盆"], foot - area.v(kit["盆"]["脚"]))

func _draw_own() -> void:
	if kit.is_empty(): return
	if _pics.has("盆_晚") and _dusk() > 0.0: _own.draw_texture(_pics["盆_晚"], foot - area.v(kit["盆"]["脚"]), Color(1, 1, 1, _dusk()))
	for i in 4:
		var k := "窗%d" % (i + 1)
		if _lit[i] > 0.0 and _pics.has(k): _own.draw_texture(_pics[k], _o + area.v(kit[k]["在"]), Color(1, 1, 1, _lit[i]))
	if _tail > 0.0 and _pics.has("船尾"): _own.draw_texture(_pics["船尾"], _o + area.v(kit["船尾"]["在"]), Color(1, 1, 1, _tail))

## 火苗：一行一档高、一列一格。挑不高过它的那一档，还差几像素就把中间那段拉长，尖和底不变形
func _draw_fire() -> void:
	if kit.is_empty(): return
	if _pics.has("火苗"):
		var q: Dictionary = kit["火苗"]
		var row := 0
		for i in q["高"].size(): if float(q["高"][i]) <= tall(): row = i
		var more := maxi(roundi(tall() - float(q["高"][row])), 0)
		var w: float = q["大小"][0]
		var h: float = q["大小"][1]
		var from := Vector2(w * (int(main.clock / BEAT) % int(q["格"])), h * row)
		var at: Vector2 = mouth - area.v(q["脚"])
		var a: float = q["中"][row][0]        # 中间那段从第几行到第几行
		var b: float = q["中"][row][1]
		for part: Array in [[0.0, a, -float(more), 0.0], [a, b, -float(more), float(more)], [b, h, 0.0, 0.0]]:
			_fire.draw_texture_rect_region(_pics["火苗"], Rect2(at + Vector2(0, part[0] + part[2]), Vector2(w, part[1] - part[0] + part[3])), Rect2(from + Vector2(0, part[0]), Vector2(w, part[1] - part[0])))
	if _steam >= 0.0 and _pics.has("白汽"):
		var s: Dictionary = kit["白汽"]
		_fire.draw_texture_rect_region(_pics["白汽"], Rect2(mouth - area.v(s["脚"]), area.v(s["大小"])), Rect2(Vector2(float(s["大小"][0]) * int(_steam / BEAT), 0), area.v(s["大小"])))
	for q in _air:
		var u: float = q.t
		var size: Vector2 = q.cut.size
		var to := mouth + Vector2(0, 2)
		var at := Vector2(lerpf(q.from.x, to.x, u), lerpf(q.from.y, to.y, u * u) - 26.0 * u * (1.0 - u))
		if q.tex: _fire.draw_texture_rect_region(q.tex, Rect2((at - size / 2.0).round(), size), q.cut)
		else: _fire.draw_rect(Rect2((at - size / 2.0).round(), size), main.people.law.stand_in(q.id))
	for b in _bits: _fire.draw_rect(Rect2(b.at.round(), Vector2.ONE), Color8(255, 214, 120) if b.life > 0.3 else Color8(226, 104, 44))

func _draw_add() -> void:
	if kit.is_empty() or not _pics.has("火光"): return
	var g := glow()
	var size := Vector2.ONE * float(g[1]) * 2.0
	_add.draw_texture_rect(_pics["火光"], Rect2((g[0] - size / 2.0).round(), size.round()), false, Color(1, 1, 1, g[2] * 0.6))
