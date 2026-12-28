extends Node2D
## 小渠拿糖换一句话：「它吼的时候我才跑。」过大喝水的用得上。偷来的、买来的糖都算。
## 小渠一天里换四处站，在哪都能给；屋里吃饭的时候要进屋。说过一回（存档 qu_told）以后，按 E 白听。大喝水的清掉了（pump_gone）就不提了。
## 人在 data/world.json 的 residents，字在 words：hint_kid_candy、hint_kid_again、kid_roar。
## 小渠的 sit_candy（坐着接过糖、看一眼、塞进腮帮子）有了自己会用上，没有就照旧坐着。json 里那一段的 hand = 接糖的手离脚底多远（朝右算），糖飞到那儿。塞进嘴里才开口。
## main.gd 的 load_area() 里建，没有暗渠的地图自己走掉。

const KID := "sand_canalkid"
const WHAT := "candy"
const FLAG := "qu_told"
const REACH := 20.0
const FLY := 0.35
const SAY := 0.55                        # 给出去多久以后开口
const TAKE := "sit_candy"
const LOOK := 3.6                        # 朝着她站多久，再接着做自己的事

var area: Node2D
var main: Node
var _tex: Texture2D
var _kid: Node2D
var _t := -1.0                           # 这一回几秒了，-1 = 没在说
var _gave := false
var _hand := Vector2(0, -18)             # 糖递到哪，从他脚底算
var _eat := 0.0                          # 接糖那一套有多长，0 = 没有这套图
var _face := 1                           # 原来朝哪边
var _from := Vector2.ZERO

func _ready() -> void:
	area = get_parent() as Node2D
	main = area.main
	if area.stream == null or area.town == null or main.people.corner("sand_qu_x2") == Vector2.INF:
		queue_free()
		return
	name = "小渠的糖"
	if ResourceLoader.exists("res://planets/art/items/candy.png"): _tex = load("res://planets/art/items/candy.png")
	z_index = int(area.chen_z) + 1

func _find() -> void:
	if is_instance_valid(_kid) and not _kid.is_queued_for_deletion(): return
	_kid = null
	_t = -1.0
	for n in main.residents:             # 不写类型：里头可能有刚收走的
		if is_instance_valid(n) and not n.is_queued_for_deletion() and str(n.spec.who) == KID: _kid = n

func _told() -> bool: return main.flag(FLAG)

func near() -> bool:
	if _kid == null or _t >= 0.0 or main.busy or main.flag("pump_gone"): return false
	if not _told() and main.people.law.eco.count(WHAT) <= 0: return false
	if main.air != null and float(main.air.hush) >= 0.6: return false
	var p: CharacterBody2D = main.player
	if p.state != "ground" or p.locked or p.frozen or p.stun > 0.0 or p.look.disguised(): return false
	var f: Vector2 = p.feet()
	if absf(f.x - _kid.position.x) > REACH or absf(f.y - _kid.position.y) > 12.0: return false
	if _kid.spec.has("house") != area.town.indoors(f): return false
	return main.gate_now().is_empty() and area.town.door_at(f) == "" and area.town.way_out(f) == "" and area.action_near(p.position).is_empty() and area.door_near(p.position).is_empty()      # 门和梯子先用 E

func focus_rect() -> Rect2:
	return Rect2(_kid.position - Vector2(13, 33), Vector2(26, 33))

func hints() -> PackedStringArray:
	return PackedStringArray([main.word("hint_kid_again" if _told() else "hint_kid_candy")]) if near() else PackedStringArray()

func _physics_process(dt: float) -> void:
	_find()
	if near() and main.player.tapped("interact"): _start()
	if _t < 0.0: return
	var was := _t
	_t += dt
	var say := maxf(SAY, _eat)
	if was < say and _t >= say and is_instance_valid(main.people.law.pickings): main.people.law.pickings.say(_kid, main.word("kid_roar"))
	if _t >= LOOK + _eat:
		_t = -1.0
		_kid.led = {}
		_turn(_face)
		_kid._next(_kid.IDLE)
	queue_redraw()

func _start() -> void:
	var p: CharacterBody2D = main.player
	_gave = not _told()
	if _gave and not main.people.law.eco.drop(WHAT, 1, true).ok: return
	_t = 0.0
	_from = p.position + Vector2(0, -20)
	var way := 1 if _kid.position.x >= p.position.x else -1
	p.facing = way
	_face = _kid.facing
	_kid.lead(str(_kid.spec.get("base", "idle")), -way)
	_eat = 0.0
	_hand = Vector2(0, -18)
	if not _gave: return
	if str(_kid.spec.get("base", "")) == "sit" and _kid.look.book.anims.has(TAKE):
		_kid.lead(TAKE, -way)
		_eat = _kid.look.length(TAKE)
		var h: Array = _kid.look.book.anims[TAKE].get("hand", [8, -24])
		_hand = Vector2(-way * float(h[0]), float(h[1]))
	p.look.reach(_kid.position + _hand, 0.3)
	main.people.law.sfx("pat")
	main.open_up(FLAG)

func _turn(face: int) -> void:
	_kid.facing = face
	if _kid._seat: _kid._seat.scale.x = face

func _draw() -> void:
	if not _gave or _t < 0.0 or _t >= FLY or _tex == null or _kid == null: return
	var u := smoothstep(0.0, FLY, _t)
	var at := _from.lerp(_kid.position + _hand, u) + Vector2(-4, -4 - 6.0 * sin(u * PI))
	draw_texture(_tex, at.round(), Color(1, 1, 1, 1.0 - smoothstep(0.8, 1.0, u)))
