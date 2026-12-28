extends Node2D
## 摸快手。换地方的日子（world.json 里带 other_day 的那条），傍晚，他在集市茶馆二楼帽子盖着脸睡。怀里一串陶片，露着一头。
##   设计 → ../云/docs/砂岩星球/第三天以后.md 第 4 件。
## 看他胸口：鼓着的时候那串压在怀里，瘪下去才抽得动。瘪着按 E，抽出来一截，一共 TUGS 截。
##   一口气只抽得动一截：抽完他就吸气，得等下一回瘪下去。刚抽完那一眨眼又按，不算也不罚。
## 睡一会儿他要翻个身。先兆：胸口瘪着，可是帽子往上一顶，尾巴尖慢慢放平（SIGN 那几格）。这时候也不能碰，等他背过去、喘几口、再翻回来。
## 按错了：他闭着眼一把按住她的触手，拍两下，抱着翻个身，再松开。什么也不罚，抽出来的也不缩回去。
## 陶片在 economy.json 他的 purse 里，抽完算偷来的；睡一觉起来他又有了（economy.gd 的 restock）。不进别的存档。
## 图：sand_pickpocket 16 格以后，云/tools/beings/liu.py 的 kuai_lie 画的。main.gd 的 load_area() 里建，没有茶馆的地图自己走掉。

const WHO := "sand_pickpocket"
const HOUSE := "sand_ji_x4/cha"
const OWNER := "pickpocket"
const WHAT := "shard"
const TUGS := 3
const CHEST := Vector2(-4, -8)           # 怀里那一点，从他脚底算（他一直朝右躺）
const NEAR := {-1: [32.0, 56.0], 1: [14.0, 48.0]}      # 离胸口多远按得着。左边是他的脸，站太近，脸和帽子全给她挡住，看不见先兆
const STAND := {-1: 44.0, 1: 37.0}       # 按下去自己挪到这儿
const REACH := 0.5                       # 触手摸到要多久
const PULL := 0.45                       # 抽一截多久
const PIECE := 9.0                       # 一截多长
const FIRST := 6.0                       # 一开始就露着这么长

# 图里第几格，一格 0.1 秒
const IN := [17, 17, 18, 18, 19, 19, 20, 20, 21]
const TOP := [21, 21, 21, 21]
const OUT := [20, 19, 18, 18, 17]
const FLAT := [16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16]
const LULL := [16, 16, 16, 16, 16]       # 要翻身的那一回，瘪下去只停这么一会儿就出先兆
const SIGN := [22, 22, 22, 23, 23, 23, 24, 24]
const OVER := [25, 25, 26, 26, 27, 27, 28, 28, 28, 27, 27, 26, 26, 26, 26, 27, 27, 28, 28, 28, 27, 27, 26, 26, 25, 25]
const HOME := [24, 24, 23, 23]
const SAFE := [16, 17]
const ARM_UP := 29
const ARM_ON := 30
const ARM_HUG := 31

# 按错了，从按下去算起，每一段到第几秒
const CATCH := {"up": 0.35, "on": 0.55, "pat": 1.0, "roll": 1.5, "hug": 1.7, "off": 2.9}

const THREAD := Color8(122, 88, 62)
const CLAY := [Color8(222, 146, 102), Color8(238, 176, 128), Color8(206, 124, 86)]
const CLAY_LOW := Color8(150, 78, 56)
const CLAY_LIT := Color8(255, 220, 172)

enum { SLEEP, TUG, CAUGHT, OFF }

var area: Node2D
var main: Node
var step := SLEEP
var done := 0                            # 抽出来几截了
var _man: Node2D
var _on_man: Node2D                      # 怀里露着的那串，挂在他身上
var _arm: Node2D                         # 飞进大衣的那串，画在她前面
var _paw: Sprite2D                       # 他的胳膊，也画在她前面。光和他身上的是同一份
var _line: Array[int] = []               # 接下来一格一格放哪几格
var _beat := 0.0
var _loose := true                       # 上回抽完以后，胸口又鼓起来过了
var _breaths := 2                        # 再喘几口翻身
var _t := 0.0
var _side := -1                          # 她在他哪一边
var _lay := -1.0                        # 露着的那串朝哪边搭着。换了边抽，跟着甩过去
var _full := 0.0
var _fly := 9.0
var _look_in := 0.0
var _tight := 0.0                        # 正抽着，那串绷得多直
var _rolled := false                     # 按错的时候他已经背过身去了
var _pats := 0

func _ready() -> void:
	area = get_parent() as Node2D
	main = area.main
	if main.eco == null or area.town == null or not area.town.houses.has(HOUSE) or main.eco.who(OWNER).is_empty() or not main.player.look.has_method("hauling"):
		queue_free()
		return
	name = "快手的怀里"
	_arm = Node2D.new()
	_arm.z_index = int(area.chen_z) + 1
	_arm.draw.connect(_draw_arm)
	add_child(_arm)
	_paw = Sprite2D.new()
	_paw.centered = false
	_paw.region_enabled = true
	_paw.visible = false
	_paw.z_index = _arm.z_index
	add_child(_paw)

func _exit_tree() -> void:
	if step == TUG or step == CAUGHT:
		if is_instance_valid(main) and is_instance_valid(main.player): main.player.frozen = false

# ---------------------------------------------------------------- 找他
func _here() -> bool: return is_instance_valid(_man) and not _man.is_queued_for_deletion()

func _find() -> void:
	_man = null
	for n: Variant in main.residents:      # 里头可能有刚收走的，先看活不活
		if is_instance_valid(n) and not n.is_queued_for_deletion() and str(n.spec.who) == WHO and str(n.spec.get("house", "")) == HOUSE: _man = n
	if not _here(): return
	if int(_man.look.book.get("count", 0)) <= ARM_HUG:      # 那张图重出过，后头的格子没接上：他照旧躺着，摸不了
		_man = null
		_look_in = 9999.0
		return
	for k in range(16, 29): _man.look.book.anims["nap%d" % k] = {"frames": [k], "loop": true}
	done = 0
	_line = []
	_beat = 0.0
	_loose = true
	_breaths = 2
	_on_man = Node2D.new()
	_on_man.draw.connect(_draw_string)
	_man.add_child(_on_man)
	if main.air != null and main.air.mats.has("indoor"): for n: Node2D in [_on_man, _arm]: n.material = main.air.mats.indoor      # 屋里多暗，陶片也多暗

func _stock() -> int: return int(main.eco.has(OWNER).purse.get(WHAT, 0))

# ---------------------------------------------------------------- 按键
func _chest() -> Vector2: return _man.position + CHEST

func near() -> bool:
	if step != SLEEP or main.busy or not _here() or _stock() <= 0 or not area.town.inside(HOUSE): return false
	var p: CharacterBody2D = main.player
	if p.state != "ground" or p.locked or p.frozen or p.hands or p.carried or p.stun > 0.0 or p.look.disguised(): return false
	var f: Vector2 = p.feet()
	var away := absf(f.x - _chest().x)
	var reach: Array = NEAR[-1 if f.x < _chest().x else 1]
	return away >= float(reach[0]) and away <= float(reach[1]) and absf(f.y - _man.position.y) < 8.0

func focus_rect() -> Rect2:
	return Rect2(_chest() - Vector2(10, 8), Vector2(20, 16))

func hints() -> PackedStringArray:
	return PackedStringArray([main.word("bag_full" if _full > 0.0 else "hint_nap")]) if near() else PackedStringArray()

func _press() -> void:
	if not _loose and _frame() in SAFE: return
	var p: CharacterBody2D = main.player
	_side = -1 if p.feet().x < _chest().x else 1
	p.facing = -_side
	p.frozen = true
	p.velocity.x = 0.0
	_t = 0.0
	_pats = 0
	_rolled = _frame() >= 25
	step = TUG if _frame() in SAFE else CAUGHT

func _frame() -> int: return _line[0] if not _line.is_empty() else 16

func _free() -> void:
	main.player.frozen = false
	step = SLEEP
	_t = 0.0

# ---------------------------------------------------------------- 每帧
func _physics_process(dt: float) -> void:
	if not _here():
		if step == TUG or step == CAUGHT: _free()
		step = SLEEP
		_paw.visible = false
		_look_in -= dt
		if _look_in > 0.0: return
		_look_in = 0.3
		_find()
		_arm.queue_redraw()
		return
	_fly += dt                                              # 飞碟来了，正往大衣里飞的那串也先飞完
	if main.air != null and float(main.air.hush) >= 0.6 and step == SLEEP: return
	_full = maxf(_full - dt, 0.0)
	_t += dt
	match step:
		SLEEP:
			_breathe(dt)
			if near() and main.player.tapped("interact"): _press()
		TUG: _tug(dt)
		CAUGHT: _caught(dt)
	_on_man.queue_redraw()
	_arm.queue_redraw()

func _breathe(dt: float) -> void:
	_beat += dt
	while _beat >= 0.1:
		_beat -= 0.1
		if not _line.is_empty(): _line.pop_front()
		if _line.is_empty(): _next_breath()
	if _frame() >= 20: _loose = true
	_show(_frame())

func _next_breath() -> void:
	_breaths -= 1
	if _breaths > 0:
		_line.assign(IN + TOP + OUT + FLAT)
		return
	_breaths = randi_range(2, 4)
	_line.assign(IN + TOP + OUT + LULL + SIGN + OVER + HOME + FLAT)

func _show(f: int) -> void:
	var k := "nap%d" % f
	if str(_man.led.get("anim", "")) != k: _man.lead(k, 1)

## 她站好，触手伸着。at = 触手抓着的那一点
func _hold(at: Vector2, pull: float, dt: float) -> void:
	var p: CharacterBody2D = main.player
	p.position.x = move_toward(p.position.x, _chest().x + _side * float(STAND[_side]), 40.0 * dt)
	p.look.hauling(at, pull)

func _tug(dt: float) -> void:                 # 他这口气先不往下走：手已经伸进去了，不会抽到一半又鼓起来
	_show(16)
	var u := clampf((_t - REACH) / PULL, 0.0, 1.0)
	_tight = sin(u * PI)
	_lay = move_toward(_lay, float(_side), dt * 2.0 / PULL) if _t > REACH else _lay
	_hold(_chest() + Vector2(_side * 6.0 * u, 1.0), 0.5 * _tight, dt)
	if _t >= REACH + 0.05 and _t - dt < REACH + 0.05: main.people.law.sfx("cup_clink")
	if u < 1.0: return
	_tight = 0.0
	done += 1
	_loose = false
	_line.assign([16, 16])
	_free()
	if done >= TUGS: _take()

func _take() -> void:
	if not main.eco.steal(OWNER, WHAT, _stock()).ok:
		_full = 2.0
		done = TUGS - 1                     # 装不下：最后一截还压在他怀里
		return
	_fly = 0.0
	main.people.law.sfx("pickup")
	main.save_game()

func _caught(dt: float) -> void:
	var body := _frame()
	var paw := _chest() + Vector2(0, -2)
	if _t >= CATCH.on and _t - dt < CATCH.on: main.people.law.sfx("pat")
	if _t >= CATCH.roll: body = 25 if _t < CATCH.hug else 27 if fmod(_t, 0.8) < 0.4 else 28
	elif _t >= CATCH.up: body = 27 if _rolled else 20
	if _t >= CATCH.pat and _t < CATCH.roll and int((_t - CATCH.pat) / 0.25) >= _pats:      # 拍两下
		_pats += 1
		main.people.law.sfx("pat")
	if _t >= CATCH.roll: paw += Vector2(1, 1)
	_show(body)
	var pull := smoothstep(CATCH.on, CATCH.on + 0.2, _t) * (0.5 if _t < CATCH.roll else 1.0)      # 她往回拽，拽不动
	if _t < CATCH.off: return _hold(paw, pull, dt)
	_line.assign([26, 26, 25, 25] + HOME + [16, 16] + IN + TOP + OUT + FLAT)
	_beat = 0.0
	_breaths = maxi(_breaths, 2)
	_free()

# ---------------------------------------------------------------- 画
func _process(_dt: float) -> void:
	if _fly < 0.5: _arm.queue_redraw()                      # 多画两下，最后一格要擦掉
	_lay_paw()

## 从怀里垂到地上，再顺着地板朝她那边伸。鼓着的时候往里收一点
func _draw_string() -> void:
	if not _here() or _stock() <= 0: return
	var long: float = FIRST + PIECE * (done + (clampf((_t - REACH) / PULL, 0.0, 1.0) if step == TUG else 0.0))
	var from := Vector2(CHEST.x, CHEST.y + 1.0)
	var n := int(long)
	var hid := int(-1.0 - from.y) if int(_man.look.frame) >= 25 else 0      # 背过身去，怀里那头压在底下，只剩搭在地板上的
	var was := Vector2.INF
	for i in range(hid, n + 1):
		var at := _along(from, _lay, float(i), long)
		if was != Vector2.INF: _link(was, at)
		was = at
	for i in range(3, n + 1, 6):
		if i < hid: continue
		var at := _along(from, _lay, float(i), long)
		_shard(_on_man, at, i / 6)

func _along(from: Vector2, s: float, d: float, long: float) -> Vector2:
	var drop := -1.0 - from.y
	var lying := from + (Vector2(0, d) if d <= drop else Vector2(s * (d - drop), drop))
	var pulled := from + Vector2(s * d, 1.0)              # 绷直了是平着出来的
	return lying.lerp(pulled, _tight * smoothstep(0.0, long, d + long * 0.4))

func _link(a: Vector2, b: Vector2) -> void:
	var k := maxi(ceili(maxf(absf(b.x - a.x), absf(b.y - a.y))), 1)
	for i in k + 1: _on_man.draw_rect(Rect2(a.lerp(b, float(i) / k).round(), Vector2.ONE), THREAD)

func _shard(on: Node2D, at: Vector2, k: int) -> void:
	var p := at.round() + Vector2(-1, -2)
	var wide := 3 if k % 2 == 0 else 4
	on.draw_rect(Rect2(p, Vector2(wide, 3)), CLAY[k % 3])
	on.draw_rect(Rect2(p + Vector2(1, 2), Vector2(wide - 1, 1)), CLAY_LOW)
	on.draw_rect(Rect2(p + Vector2(1 - k % 2, 0), Vector2(2, 1)), CLAY_LIT)

func _draw_arm() -> void:
	if not _here(): return
	if _fly < 0.4:                                          # 那一串收进大衣
		var u := _fly / 0.4
		var a: Vector2 = _chest() + Vector2(_side * 14.0, 6.0)
		var at: Vector2 = a.lerp(main.player.position + Vector2(0, -24), smoothstep(0.0, 1.0, u)) + Vector2(0, -8.0 * sin(u * PI))
		for i in 4: _shard(_arm, at + Vector2(-_side * i * 3.0 * (1.0 - u), i * 2.0), i)

## 按住触手的那条胳膊。格子、贴图、光都跟着他身子那张
func _lay_paw() -> void:
	_paw.visible = _here() and step == CAUGHT and _t >= CATCH.up and _t < CATCH.off
	if not _paw.visible: return
	var f := ARM_UP if _t < CATCH.on and not _rolled else ARM_ON if _t < CATCH.roll and not _rolled else ARM_HUG
	var up := -2.0 if _t >= CATCH.pat and _t < CATCH.roll and fmod(_t - CATCH.pat, 0.25) < 0.1 else 0.0
	var body: Sprite2D = _man.look._spr
	if _paw.texture != body.texture: _paw.texture = body.texture
	if _paw.material != body.material: _paw.material = body.material
	var cols := int(_man.look.book.cols)                    # 一行几格，重新排图会变
	_paw.region_rect = Rect2(f % cols * 80, f / cols * 68, 80, 68)
	_paw.position = _man.position + body.position + Vector2(0, up)
