extends Node2D
## 铜铃给缸婆。大耳朵清了以后，包里的铜铃没别的用处，她要：站到她跟前按 E，她从裂缝里伸手接过去，给四串陶片（economy.json 里写好的价，这里只叫 eco.sell）。设计 → ../云/docs/砂岩星球/做法_铜铃给缸婆.md
## 给过以后（存档 gang_bell_given）她每数完一遍，停一下，举着铃摇一下。下午她不数，光伸手，就不响。
## 没有铃的时候，她数两遍，拿陶片敲一下缸，闷的，愣一下，又从头数：看得出她想要个响。
## 包里有铃、从她身前走过：铃在包里叮一声（塞了布的不响，她看得见），她停下手，从裂缝里把手伸出来摊着，手指勾两下；走开就缩回去。摊着的时候按 E 就给她。
## 老瘪要是坐在她旁边（换地方的日子，晌午），铃一响，触角弹开竖着听两秒。
## 图全是现成的：接铃用 reach，摇铃是举着陶片的两格来回放，递的就是从棚里摘下的那只。main.gd 的 load_area() 里建。

const CLEAR_BELL := preload("res://planets/art/newlook/junk/铜铃.png")
const STUFFED_BELL := preload("res://planets/art/newlook/junk/铜铃_塞布.png")
const SPACE := 64.0
const HER := "sand_counter"
const JUNKMAN := "sand_junkman"
const WHAT := "copper_bell"
const FLAG := "gang_bell_given"
const FRONT := [-16.0, 50.0]              # 站在她身前这一段里
const HEAR := 320.0                       # 多远还听得见
const LOUD := -10.0
const SHAKE := [[2, 2], [3, 1], [2, 1], [3, 1], [2, 1], [3, 1], [2, 5]]      # [图里第几格, 停几拍]，一拍 0.1 秒：手一高一低
const HAND := {2: Vector2(24, -26), 3: Vector2(25, -21)}      # 那两格里指尖在哪，从脚底算，图朝右
const HIT := 0.2                          # 第几秒响
const PALM := Vector2(31, -12)            # 接铃的时候手心
const CRACK := Vector2(8, -14)            # 裂缝口，陶片从这儿出来
const TAKE := [0.55, 0.9, 1.65]           # 铃飞出去、落到手心、收进缸里
const PAY := 1.75                         # 头一串陶片什么时候出来
const FLY := 0.35
const TAP := [[7, 2], [5, 1], [7, 2], [5, 1], [7, 2], [1, 8]]      # 敲缸两下，再举着陶片愣住
const TAPS := [0.2, 0.5]                  # 第几秒敲上
const NOTICE := [-30.0, 86.0]             # 她身前多远就伸手，比递得到的宽一圈
const OUT := [14, 14, 10, 10, 11]         # 手伸出来的几格，一格 0.1 秒
const CURL := [12, 12, 12, 12, 13, 12, 13, 12, 12, 12, 12, 12, 12, 12]      # 摊着，勾两下
const BACK := [11, 10, 14, 14]
const STOP := 0.3                         # 铃叮一声，过多久她才停手

var area: Node2D
var main: Node
var law: Node
var her: Node2D
var _look_in: float = 0.0
var _step: int = -1                       # 她上一帧在做什么
var _ring: float = -1.0                   # 摇了几秒，-1 = 没在摇
var _give: float = -1.0                   # 递铃递了几秒
var _paid: int = 0                        # 给了几串
var _speak: float = -1.0                  # 再过几秒开口
var _swing: Vector2 = Vector2.ZERO        # 铃歪多少、多快
var _ears: Node2D                         # 正竖着触角听的老瘪
var _ears_t: float = 0.0
var _voice: AudioStreamPlayer
var _palm: float = -1.0                   # 手伸出来几秒了，-1 = 没伸
var _back: float = -1.0                   # 缩回去几秒了
var _tap: float = -1.0                    # 敲缸敲了几秒
var _mute: bool = false                   # 递过去的是塞了布的那只
var _held_out: bool = false               # 递的时候她手已经摊着
var _busy_hand: bool = false              # 接铃的手还没收回去
var _contact := false                     # 提前离开就松手，不让陶片追着人跑
var _from := Vector2.ZERO                 # 离手时的位置
var _rounds: int = 0                      # 没有铃的时候数了几遍

func _ready() -> void:
	area = get_parent() as Node2D
	main = area.main
	law = main.people.law
	if area.stream == null or main.people.corner("sand_huaishu") == Vector2.INF:
		queue_free()
		return
	name = "缸婆的铃"
	z_index = int(area.chen_z) + 1
	var path := "res://planets/audio/sfx/clay_bell.wav"
	if DisplayServer.get_name() != "headless" and ResourceLoader.exists(path):
		_voice = AudioStreamPlayer.new()
		_voice.stream = load(path)
		add_child(_voice)

func _exit_tree() -> void:
	_let_go()

func _find() -> void:
	if is_instance_valid(her) and not her.is_queued_for_deletion(): return
	her = null
	_step = -1
	_ring = -1.0
	_give = -1.0
	_speak = -1.0
	_palm = -1.0
	_back = -1.0
	_tap = -1.0
	for n in main.residents:                                   # 不写类型：里头可能有刚收走的
		if is_instance_valid(n) and not n.is_queued_for_deletion() and str(n.spec.who) == HER: her = n
	if her != null and main.air != null and main.air.mats.has("prop"): material = main.air.mats.indoor if her.spec.has("house") else main.air.mats.prop      # 颜色全归材质乘，_bell() 自己不再乘

## 和她在同一间屋里，或者都在外头
func _same_room() -> bool:
	var f: Vector2 = main.player.feet()
	if not her.spec.has("house"): return not area.town.indoors(f)
	return area.town.indoors(f) and absf(f.x - her.position.x) < HEAR and absf(f.y - her.position.y) < 60.0

## 包里有铃，也还没给过
func _offers() -> bool:
	return is_instance_valid(her) and _give < 0.0 and not main.flag(FLAG) and main.flag("ear_gone") and law.eco.count(WHAT) > 0

## 手里只剩塞了布的那只：晃着不响（和 big_ear.gd 的 _muffled 一个问法）
func _muffled() -> bool:
	return main.flag("bell_stuffed") and not main.flag("bell_clear") and law.eco.count(WHAT) == 1

## 从她身前走过
func _passing() -> bool:
	if not _offers() or main.busy or main.player.carried or main.player.look.disguised(): return false
	var d: Vector2 = main.player.feet() - her.position
	return absf(d.y) < 24.0 and d.x * her.facing > NOTICE[0] and d.x * her.facing < NOTICE[1] and _same_room()

func near() -> bool:
	if not _offers(): return false
	var p: CharacterBody2D = main.player
	if main.busy or p.state != "ground" or p.locked or p.frozen or p.carried or p.hands or p.brim or p.stun > 0.0 or p.look.disguised(): return false
	var d: Vector2 = p.feet() - her.position
	if absf(d.y) > 16.0 or d.x * her.facing < FRONT[0] or d.x * her.facing > FRONT[1] or not _same_room(): return false
	return main.gate_now().is_empty() and area.door_near(p.position).is_empty()

func focus_rect() -> Rect2:
	var body := Rect2(her.position - Vector2(20, 58), Vector2(40, 58))
	return body.expand(her.position + Vector2((PALM.x + 4) * her.facing, PALM.y))

func hints() -> PackedStringArray:
	return PackedStringArray([main.word("hint_bell_give")]) if near() else PackedStringArray()

func _hand_it() -> void:
	var mute: bool = _muffled()
	var got: Dictionary = law.eco.sell("gangpo", WHAT, false, true)
	if not got.ok: return
	main.open_up(FLAG)
	_mute = mute
	var ready: bool = _palm >= OUT.size() * 0.1                     # 手已经摊着了：不缩回去重来，铃直接飞过去
	_give = 0.3 if ready else 0.0
	_ring = -1.0
	_palm = -1.0
	_back = -1.0
	_tap = -1.0
	_paid = int(got.paid.get("shard", 0))
	_held_out = ready
	_busy_hand = true
	if ready: her.startle([[12, 99]], 0.0)
	else:
		her._jolt = []
		her.lead("reach", her.facing)
	_contact = true
	_from = _on_her(Vector2(43, -18))
	main.player.facing = -her.facing

func _physics_process(dt: float) -> void:
	_look_in -= dt
	if _look_in <= 0.0 or not is_instance_valid(her):
		_look_in = 0.5
		_find()
	if near() and main.player.tapped("interact"): _hand_it()
	if _hushed():                                              # 飞碟在头顶：谁都不动。飞在半空的铃和陶片先落下，铃晃着的慢慢停
		if is_instance_valid(her):
			if _flying(): _pass(dt)
			_sway(dt)
			queue_redraw()
		return
	_listen(dt)
	if not is_instance_valid(her): return queue_redraw()
	if _give >= 0.0: _pass(dt)
	if _speak >= 0.0:
		if _contact:
			var p: CharacterBody2D = main.player
			if p.state == "ground" and absf(p.velocity.x) < 2.0 and p.facing == -her.facing and not main.busy and p.look.has_method("stand_aside"):
				p.look.stand_aside(her.position.x + SPACE * her.facing)
			else: _contact = false
		_speak -= dt
		if _speak < 0.0 and is_instance_valid(law.pickings): law.pickings.say(her, main.word("gang_bell"))
	var now: int = her.step
	if main.flag(FLAG) and _give < 0.0 and _step == her.ACT and now == her.IDLE and str(her.spec.get("act", "")) == "count" and her.led.is_empty(): _shake()      # 数完一遍
	elif not main.flag(FLAG) and _give < 0.0 and _palm <= -1.0 and _step == her.ACT and now == her.IDLE and str(her.spec.get("act", "")) == "count" and her.led.is_empty():
		_rounds += 1
		if _rounds % 2 == 0:
			_tap = 0.0
			her.startle(TAP, 0.0)
	_step = now
	if _tap >= 0.0:
		var before: float = _tap
		_tap += dt
		for beat: float in TAPS: if before < beat and _tap >= beat: _thump()
		if _tap > 1.8 or her._jolt.is_empty(): _tap = -1.0
	_hand_out(dt)
	if _ring >= 0.0:
		var was: float = _ring
		_ring += dt
		for beat: float in [HIT, HIT + 0.2, HIT + 0.4]:             # 手往下顿一下，铃甩开一下
			if was < beat and _ring >= beat: _swing.y += 22.0 if _swing.y >= 0.0 else -22.0
		if was < HIT and _ring >= HIT: _sound()
		if _ring > 1.2 or her._jolt.is_empty(): _ring = -1.0
	_sway(dt)
	queue_redraw()

func _hushed() -> bool: return main.air != null and float(main.air.hush) >= 0.6

## 铃或者陶片正在半空
func _flying() -> bool:
	if _give >= TAKE[0] and _give < TAKE[1]: return true
	return _paid > 0 and _give >= PAY and _give < PAY + 0.12 * (_paid - 1) + FLY

func _pass(dt: float) -> void:
	var p: CharacterBody2D = main.player
	if _contact:
		if p.state != "ground" or absf(p.velocity.x) > 2.0 or p.facing != -her.facing or p.brim or main.busy or not _same_room():
			_contact = false
			if _give < TAKE[0]:
				_give = TAKE[0]
				_held_out = true
		elif p.look.has_method("carrying"):
			p.look.stand_aside(her.position.x + SPACE * her.facing)
			var u := _give - TAKE[0] + 0.2
			if u < 0.0: p.look.carrying("hold")
			elif u < 0.5: p.look.carrying("give", u)
			elif u < 0.7: p.look.carrying("take", u - 0.5)
			elif _give >= PAY - 0.2: p.look.carrying("take", maxf(0.0, _give - PAY - FLY))
	_giving(dt)

func _sway(dt: float) -> void:
	_swing.y += (-324.0 * _swing.x - 5.0 * _swing.y) * dt         # 小铃，一秒来回三下
	_swing.x = clampf(_swing.x + _swing.y * dt, -0.8, 0.8)

## 铃叮一声，她停下手，把手伸出来摊着；走开了再缩回去
func _hand_out(dt: float) -> void:
	if _give >= 0.0: return
	if _passing() and _back < 0.0:
		if _palm <= -1.0:                                      # -STOP 到 0 是她听见后愣神的时间，只响一次
			_palm = -STOP
			_tap = -1.0
			if not _muffled(): _chime()
			return
	elif _palm > -1.0 and _back < 0.0:
		if _palm < 0.0: _palm = -1.0                                 # 手还没伸，人已经走了
		else: _back = 0.0
	if _back >= 0.0:
		_back += dt
		var k: int = int(_back * 10.0)
		if k < BACK.size(): return her.startle([[BACK[k], 99]], 0.0)
		_back = -1.0
		_palm = -1.0
		her._jolt = []
		her._next(her.IDLE)
		return
	if _palm <= -1.0: return
	_palm += dt
	if _palm < 0.0: return
	# 她的指尖离缸三十一格，留点空让勾手的动作看得见。只让站定、面对她的主角侧身。
	var p: CharacterBody2D = main.player
	if p.facing == -her.facing and absf(p.velocity.x) < 2.0 and p.look.has_method("stand_aside") and near():
		p.look.stand_aside(her.position.x + SPACE * her.facing)
	var i: int = int(_palm * 10.0)
	her.startle([[OUT[i] if i < OUT.size() else CURL[(i - OUT.size()) % CURL.size()], 99]], 0.0)

## 铃在包里晃了一下，很轻
func _chime() -> void:
	if _voice == null: return
	_voice.volume_db = LOUD - 6.0
	_voice.play()

func _thump() -> void:
	if main.player.feet().distance_to(her.position) < HEAR * 0.7 and _same_room(): law.sfx("jar_thump")

func _shake() -> void:
	_ring = 0.0
	_swing = Vector2.ZERO
	her.startle(SHAKE, 0.0)

## 近的响，远的轻；隔着墙听不见
func _sound() -> void:
	var far: float = main.player.feet().distance_to(her.position)
	if _voice != null and far < HEAR and _same_room():
		_voice.volume_db = LOUD - 20.0 * far / HEAR
		_voice.play()
	for n in main.residents:
		if not is_instance_valid(n) or n.is_queued_for_deletion() or str(n.spec.who) != JUNKMAN: continue
		if absf(n.position.x - her.position.x) > 200.0 or absf(n.position.y - her.position.y) > 40.0 or not n.led.is_empty() or n.spec.has("house"): continue
		_let_go()
		_ears = n
		_ears_t = float(n.look.length("listen"))
		n.lead("listen", 1 if her.position.x > n.position.x else -1)

func _listen(dt: float) -> void:
	if _ears_t <= 0.0: return
	_ears_t -= dt
	if _ears_t <= 0.0: _let_go()

func _let_go() -> void:
	if is_instance_valid(_ears) and str(_ears.led.get("anim", "")) == "listen":
		_ears.led = {}
		_ears._next(_ears.IDLE)
	_ears = null
	_ears_t = 0.0

func _giving(dt: float) -> void:
	var was: float = _give
	_give += dt
	if _held_out and _give >= 0.6:                              # 摊着的那一格接得上，从那儿往下放
		_held_out = false
		her._jolt = []
		her.lead("reach", her.facing)
		her.look.play("reach", her.facing, 0.0)
		her.look._i = 6
	if was < TAKE[1] and _give >= TAKE[1]: law.sfx("pat" if _mute else "clay_bell")          # 塞着布的落在手心是闷的，收进缸里她才把布抽掉
	for i in _paid: if _contact and was < PAY + 0.12 * i and _give >= PAY + 0.12 * i: law.sfx("pickup" if i == _paid - 1 else "pat")
	if _busy_hand and _give >= 2.0 and not _hushed():          # 飞碟在头顶就先别缩手，等它走了再缩
		_busy_hand = false
		her.led = {}
		her._next(her.IDLE)
	if _give < maxf(PAY + 0.12 * _paid + FLY, 2.4): return
	_give = -1.0
	_shake()                                                  # 先摇一下听听，再开口
	_speak = 1.2

# ================================================================ 画
func _on_her(p: Vector2) -> Vector2:
	return her.position + Vector2(p.x * her.facing, p.y) - position

func _arc(a: Vector2, b: Vector2, u: float) -> Vector2:
	return a.lerp(b, u) - Vector2(0, 40.0 * u * (1.0 - u))

func _draw() -> void:
	if not is_instance_valid(her): return
	if _ring >= 0.0 and HAND.has(int(her.look.frame)): _bell(_on_her(HAND[int(her.look.frame)]), _swing.x)
	if _give < 0.0: return
	if _contact and (_give < TAKE[0] or _give >= PAY):
		var at: Vector2 = main.player.look.bowl_at() if main.player.look.has_method("bowl_at") else Vector2.INF
		if at.is_finite(): _from = to_local(at)
	if _give < TAKE[0]:
		if _contact: _offer(_from)
	elif _give < TAKE[1]: _offer(_arc(_from, _on_her(PALM), (_give - TAKE[0]) / FLY))
	elif _give < TAKE[2]:
		var tuck := smoothstep(TAKE[2] - 0.3, TAKE[2], _give)
		_offer(_on_her(PALM.lerp(CRACK, tuck)), 1.0 - smoothstep(0.7, 1.0, tuck))
	if not _contact: return
	for i in _paid:
		var u: float = (_give - PAY - 0.12 * i) / FLY
		if u > 0.0 and u < 1.0: law._put_icon(self, "shard", _arc(_on_her(CRACK), _from, u), 1.0 - smoothstep(0.85, 1.0, u))

func _offer(foot: Vector2, alpha := 1.0) -> void:
	var pic: Texture2D = STUFFED_BELL if _mute else CLEAR_BELL
	draw_texture(pic, foot.round() - Vector2(floorf(pic.get_width() * 0.5), pic.get_height()), Color(1, 1, 1, alpha))

## 一行一行错开着画，歪了也不糊
func _bell(top: Vector2, a: float) -> void:
	var t: Texture2D = CLEAR_BELL
	var w: int = t.get_width()
	for y in t.get_height():
		draw_texture_rect_region(t, Rect2(roundf(top.x + sin(a) * y) - floorf(w / 2.0), roundf(top.y) + y, w, 1), Rect2(0, y, w, 1))
