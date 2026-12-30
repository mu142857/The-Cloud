extends Node2D
## 睡过一觉，打通了的路上早上多一样小东西：粮包蹭破掉的干粮、歪在活板盖子上的碗、水里打转的鱼干、搁在茶铺门外的裂罐子、漂姐吹下来的布。
## 有哪几样、在哪、哪条路通了才有 → data/finds.json。稿子 ../云/docs/砂岩星球/回头路.md 第三节。
##   lie    醒来就记进 memory.laid（她放在地上的东西，coat.gd 画、coat.gd 捡），多带一个 find = 哪一样，和她自己放的分得开。
##   nudge  碰到才滚下去，停住了变成 lie。
##   swirl  在渠里打转，转到靠岸那一小段按 E 才捞得着，捞早了手伸空。
## 没捡走就一直在，不会越积越多；捡走了，再睡一觉又有。还没碰过的 nudge、swirl 记在 memory.finds（main.gd 的 KEPT）：{哪一样: 1}。
## main.gd 的 load_area() 里建，没有渠和集市的地图自己走掉。都不算偷来的。

const DATA := "res://planets/data/finds.json"
const G := 900.0
const HEAR := 420.0                      # 离她多远以内滚下去才听得见
const SPLASH := 0.5
const WET := Color(1.0, 0.96, 0.82)       # 泡在渠里：图标迎光的边已经够亮，这儿只收掉一点蓝
const UNDER := Color(0.62, 0.70, 0.56, 0.6)      # 没在水下的那两行
const FOAM := Color8(172, 178, 142, 170)
const RIPPLE := Color8(224, 214, 170, 200)

var area: Node2D
var main: Node
var all := {}
var home := Vector2.ZERO
var _slept := 0
var _t := 0.0
var _drop := {}                          # 正往下掉的：{name, k 第几段, t, from, turn}
var _splash := -1.0                      # 手伸进水里过去几秒
var _splash_at := Vector2.ZERO
var _cuts := {}

func _ready() -> void:
	area = get_parent() as Node2D
	main = area.main
	if main.eco == null or main.day == null or area.stream == null or area.town == null or not area.town.houses.has("sand_ji_x4/cha"):
		queue_free()
		return
	name = "路上的东西"
	var raw: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	for k: String in raw: if raw[k] is Dictionary: all[k] = raw[k]
	home = area.book.home_at
	position = home
	z_index = int(area.chen_z) - 1
	if not main.memory.get("finds") is Dictionary: main.memory["finds"] = {}
	_slept = int(main.memory.get("slept", 0))

func _exit_tree() -> void:
	if not _drop.is_empty() and is_instance_valid(main): _land()      # 掉到一半换了地方：当它已经掉下去了

func _waiting(k: String) -> bool: return main.memory.finds.has(k)

# ---------------------------------------------------------------- 睡醒了，摆出来
func _morning() -> void:
	for k: String in all:
		var q: Dictionary = all[k]
		if not q["if"].all(func(f): return main.flag(str(f))): continue
		if _waiting(k) or str(_drop.get("name", "")) == k or _laid().any(func(o): return str(o.get("find", "")) == k): continue      # 上回的还没捡
		if q.how == "lie": _put(k, Vector2(q.at[0], q.at[1]))
		else: main.memory.finds[k] = 1
	main.save_soon()

func _laid() -> Array: return main.memory.get("laid", [])

## 记进地上的东西。那儿已经有她放的，往旁边让一点
func _put(k: String, at: Vector2) -> void:
	for d: int in [0, 11, -11, 22, -22]:
		var p := at + Vector2(d, 0)
		if _laid().any(func(o): return Vector2(o.at[0], o.at[1]).distance_to(p) <= 9.0): continue
		at = p
		break
	main.memory["laid"] = _laid() + [{"id": str(all[k].item), "find": k, "at": [roundf(at.x), roundf(at.y)]}]

# ---------------------------------------------------------------- 每一帧
func _physics_process(dt: float) -> void:
	var now := int(main.memory.get("slept", 0))
	if now != _slept:
		_slept = now
		_morning()
	if main.memory.finds.is_empty() and _drop.is_empty() and _splash < 0.0: return
	_t += dt
	if _splash >= 0.0: _splash = _splash + dt if _splash < SPLASH else -1.0
	if not _drop.is_empty(): _fall(dt)
	var f: Vector2 = main.player.feet() - home
	for k: String in main.memory.finds.keys():
		if not all.has(k): continue
		var q: Dictionary = all[k]
		if q.how == "nudge":
			if _drop.is_empty() and not main.busy and absf(f.x - float(q.at[0])) <= float(q.near) and absf(f.y - float(q.foot)) < 8.0: _tip(k, f.x < float(q.at[0]))
		elif q.how == "swirl" and _by(q) and main.player.tapped("interact"): _grab(k)
	queue_redraw()

# ---------------------------------------------------------------- 碗
func _tip(k: String, from_hole: bool) -> void:
	main.memory.finds.erase(k)
	var path: Array = all[k].path
	if from_hole: path = all[k].get("sway", []) + path
	_drop = {"name": k, "path": path, "k": 0, "t": 0.0, "from": Vector2(all[k].at[0], all[k].at[1]), "turn": 0.0}
	_sfx("cup_clink", _drop.from)

## 这一段要几秒：滚的写好了，飞的照重力
static func _sec(from: Vector2, s: Dictionary) -> float:
	if not s.has("up"): return float(s.sec)
	return sqrt(2.0 * float(s.up) / G) + sqrt(2.0 * maxf(float(s.y) - from.y + float(s.up), 0.0) / G)

func _fall(dt: float) -> void:
	var path: Array = _drop.path
	var s: Dictionary = path[_drop.k]
	_drop.t += dt
	var long := _sec(_drop.from, s)
	_drop.turn += dt * (signf(float(s.x) - _drop.from.x) * (9.0 if s.has("up") else 5.0))
	if _drop.t < long: return
	if s.has("sfx"): _sfx(str(s.sfx), Vector2(s.x, s.y))
	_drop.from = Vector2(s.x, s.y)
	_drop.t -= long
	_drop.k += 1
	if _drop.k >= path.size():
		_land()
		main.save_soon()

func _land() -> void:
	var s: Dictionary = _drop.path[-1]
	_put(_drop.name, Vector2(s.x, s.y))
	_drop = {}

func _drop_at() -> Vector2:
	var s: Dictionary = _drop.path[_drop.k]
	var a: Vector2 = _drop.from
	var u: float = clampf(_drop.t / maxf(_sec(a, s), 0.01), 0.0, 1.0)
	if s.has("up"): return Vector2(lerpf(a.x, float(s.x), u), a.y - sqrt(2.0 * G * float(s.up)) * _drop.t + G * _drop.t * _drop.t / 2.0)
	var e := u * (2.0 - u) if _drop.k == _drop.path.size() - 1 else u * u      # 前头的越滚越快，最后一段越滚越慢
	return Vector2(lerpf(a.x, float(s.x), e), lerpf(a.y, float(s.y), e))

func _sfx(n: String, at: Vector2) -> void:
	if at.distance_to(main.player.feet() - home) < HEAR: main.people.law.sfx(n)

# ---------------------------------------------------------------- 鱼干
## 转到哪了：0 = 离岸最近，往右转
func _turn(q: Dictionary) -> float: return wrapf(_t / float(q.turn) * TAU, -PI, PI)

func _fish(q: Dictionary, a: float) -> Vector2: return Vector2(float(q.at[0]) + sin(a) * float(q.wide), float(q.at[1]) - cos(a) * float(q.tall))

## 站在岸边、手空着、没有别的等着按 E
func _by(q: Dictionary) -> bool:
	var p: CharacterBody2D = main.player
	if main.busy or p.state != "ground" or p.locked or p.frozen or p.hands or p.carried or p.stun > 0.0 or p.wind > 0.0 or p.brim or p.look.disguised(): return false
	var f: Vector2 = p.feet() - home
	if absf(f.x - float(q.at[0])) > float(q.wide) + 6.0 or absf(f.y - float(q.bank)) > 8.0: return false
	return area.action_near(p.position).is_empty() and main.people.law.hints().is_empty()

func _due(q: Dictionary) -> bool: return absf(_turn(q)) <= float(q.reach)

func focus_rect() -> Rect2:
	for k: String in main.memory.finds:
		if all.has(k) and all[k].how == "swirl" and _due(all[k]) and _by(all[k]):
			return Rect2(home + _fish(all[k], _turn(all[k])) - Vector2(9, 9), Vector2(18, 18))
	return Rect2()

func hints() -> PackedStringArray:
	return PackedStringArray([main.word("hint_pick")]) if focus_rect().has_area() else PackedStringArray()

func _grab(k: String) -> void:
	if _splash >= 0.0: return
	var q: Dictionary = all[k]
	var p: CharacterBody2D = main.player
	var f: Vector2 = p.feet() - home
	var hit := _due(q)
	var at := _fish(q, _turn(q)) if hit else Vector2(clampf(float(q.at[0]), f.x - 14.0, f.x + 14.0), float(q.at[1]) - float(q.tall))
	if absf(at.x - f.x) > 2.0: p.facing = 1 if at.x > f.x else -1
	if hit:
		if not main.eco.lift_up({"id": str(q.item)}).ok: return      # 装不下：coat.gd 会拉开大衣看一眼
		main.memory.finds.erase(k)
		main.save_soon()
		main.people.law.sfx("pickup")
	else: main.people.law.sfx("flood_drip%d" % (randi() % 3))
	var c := _cut(str(q.item))
	if hit and p.look.has_method("picking") and not c.is_empty(): p.look.picking(at + home, c[1], Rect2(Vector2.ZERO, c[1].get_size()))      # 蹲下捡，和捡地上的东西一套动作；鱼干从这一刻起画在她那边
	else: p.look.reach(at + home, 0.25)
	_splash = 0.0
	_splash_at = at

# ---------------------------------------------------------------- 画
## 图标裁掉空边：[正着的, 横过来的]
func _cut(id: String) -> Array:
	if not _cuts.has(id):
		var t: Texture2D = main.people.law.icon(id)
		if t == null: return []
		var im: Image = t.get_image()
		if im.is_compressed(): im.decompress()
		im = im.get_region(im.get_used_rect())
		var side: Image = im.duplicate()
		side.rotate_90(CLOCKWISE)
		_cuts[id] = [ImageTexture.create_from_image(im), ImageTexture.create_from_image(side)]
	return _cuts[id]

func _draw() -> void:
	if main == null or all.is_empty(): return
	var view := Rect2(main.cam_pos - home - Vector2(40, 40), main.VIEW + Vector2(80, 80))
	for k: String in main.memory.finds:
		if not all.has(k) or not view.has_point(Vector2(all[k].at[0], all[k].at[1])): continue
		if all[k].how == "swirl": _draw_swirl(all[k])
		else: _draw_edge(all[k])
	if not _drop.is_empty():
		var c := _cut(str(all[_drop.name].item))
		if not c.is_empty():
			var quarter := posmod(roundi(_drop.turn / (PI / 2.0)), 4)      # 一次转四分之一圈，像素不糊
			var one: Texture2D = c[quarter % 2]
			var at: Vector2 = _drop_at().round()
			var s := Vector2(one.get_size())
			draw_texture_rect(one, Rect2(at - Vector2(roundf(s.x / 2.0), s.y), s * (Vector2(1, 1) if quarter < 2 else Vector2(-1, -1))), false)
	if _splash >= 0.0:
		var r := roundf(2.0 + _splash * 14.0)
		var c := Color(RIPPLE, RIPPLE.a * (1.0 - _splash / SPLASH))
		var at := _splash_at.round()
		draw_rect(Rect2(at + Vector2(-r - 2, 0), Vector2(3, 1)), c)
		draw_rect(Rect2(at + Vector2(r, 0), Vector2(3, 1)), c)
		draw_rect(Rect2(at + Vector2(-2, roundf(r / 3.0)), Vector2(4, 1)), c)

## 歪在盖子边上：靠洞那半边低一格，过一阵自己晃一下
func _draw_edge(q: Dictionary) -> void:
	var c := _cut(str(q.item))
	if c.is_empty(): return
	var one: Texture2D = c[0]
	var s := Vector2(one.get_size())
	var at := Vector2(q.at[0], q.at[1]) - Vector2(roundf(s.x / 2.0), s.y)
	var tip := 1 if fmod(_t, 3.4) > 0.5 or int(_t * 8.0) % 2 == 0 else 0
	var half := floorf(s.x / 2.0)
	draw_rect(Rect2(at + Vector2(0, s.y), Vector2(s.x + 1.0, 1)), Color(0.16, 0.05, 0.08, 0.4))
	draw_texture_rect_region(one, Rect2(at + Vector2(0, tip), Vector2(half, s.y)), Rect2(0, 0, half, s.y))
	draw_texture_rect_region(one, Rect2(at + Vector2(half, 0), Vector2(s.x - half, s.y)), Rect2(half, 0, s.x - half, s.y))

func _draw_swirl(q: Dictionary) -> void:
	var a := _turn(q)
	for i in 5:                                              # 跟着转的几道水纹，一道比一道靠里
		var b := a - 0.75 - i * 0.95
		var in_ := 1.0 - 0.13 * i
		var p := Vector2(float(q.at[0]) + sin(b) * float(q.wide) * in_, float(q.at[1]) - cos(b) * float(q.tall) * in_).round()
		var w := 2.0 + roundf(absf(cos(b)) * 4.0)
		draw_rect(Rect2(p - Vector2(roundf(w / 2.0), 0), Vector2(w, 1)), FOAM)
	var c := _cut(str(q.item))
	if c.is_empty(): return
	var one: Texture2D = c[1]
	var s := Vector2(one.get_size())
	var at := _fish(q, a).round() + Vector2(0, roundf(sin(_t * 2.3) * 0.6))
	var w := maxf(roundf(s.x * (0.45 + 0.55 * absf(cos(a)))), 4.0)      # 转到两头是冲着人的，短一截
	var way := 1.0 if cos(a) >= 0.0 else -1.0                             # 靠岸这边往右漂，外头那边往左
	var dry := s.y - 2.0
	for i in int(w):                                                      # 短一截是抽掉几列，不是把图压扁，压扁了像素就不齐
		var from := floorf((i + 0.5) * s.x / w)
		if way < 0.0: from = s.x - 1.0 - from
		draw_texture_rect_region(one, Rect2(at + Vector2(i - roundf(w / 2.0), -dry), Vector2(1, dry)), Rect2(from, 0, 1, dry), WET)
		draw_texture_rect_region(one, Rect2(at + Vector2(i - roundf(w / 2.0), 0), Vector2(1, 2)), Rect2(from, dry, 1, 2), UNDER)
	draw_rect(Rect2(at - Vector2(roundf(w / 2.0) + 2.0, 0), Vector2(2, 1)), RIPPLE)
	draw_rect(Rect2(at + Vector2(roundf(w / 2.0), 0), Vector2(2, 1)), RIPPLE)
