extends Node2D
## 没人叫你去的地方，镇上和集市的三处。nook.gd 建的，小间也是它搭的，这儿管里头外头的动静。数在 data/nooks.json 的 pier、kiln、goose。
##   桥墩里头：集市第二个墩台上那扇红门。门缝漏光，走近了听得见楼上碰罐子。里头三架梯子，一直爬进罐子铺，铺子地上那块活板也能下来。
##   烟囱里头：窑坡上不冒烟的那根矮烟囱。早上豆子躲在里头不想搬瓦，掂陶片的声音从洞里传出来，走近才听得见；钻进去，他让她别说出去；以后在街上碰见，冲她挤一下眼。
##   车棚顶的鹅：倒扣的筐隔一会儿自己挪一下。掀开是只孵蛋的鹅，离近了站起来啄一口，啄完镜头往大秤背面偏一会儿。
## 做过的事也记在 main.memory.opened：nook_pier、nook_bean、nook_goose。
## 三处各看各的图，缺了哪处的图，哪处就当没有。

const KIT := "res://planets/art/newlook/nooks/"
const NEED := {
	"桥墩": ["桥墩里头", "桥墩里头_傍晚", "桥墩_红门", "罐子铺_活口"],
	"烟囱": ["烟囱里头", "烟囱里头_傍晚", "矮烟囱脚_门洞", "豆子_蹲着", "豆子_蹲着_眨", "豆子_挤眼"],
	"鹅": ["车棚顶_筐", "车棚顶_窝和蛋", "车棚顶_孵蛋的鹅", "车棚顶_鹅站起来"],
}
const LID := Vector2(118, 60)
const SIT := Vector2(58, 52)
const STAND := Vector2(72, 64)
const NUDGE := 0.11
const TOSS := 0.09

var base: Node2D                         # nook.gd
var area: Node2D
var main: Node
var law: Node
var spec: Dictionary
var home := Vector2.ZERO
var _on := {}                            # 哪几处的图齐
var _t := 0.0
var _red := 0.0                          # 红门开了几成
var _hatch := 0.0                        # 铺子里的活板掀了几成
var _was := ""                           # 上一帧她在哪间
var _clink := 1.5
var _bean_in := false                    # 这会儿豆子躲在烟囱里：外头那个收起来
var _say_in := -1.0
var _catch := 0.6                      # 再过几秒洞里响一声：他把抛起来的陶片接住了
var _threw := 0
var _mark := Node2D.new()                # 说话的框认它的位置
var _wink := {}                          # {who, t, face}
var _wink_ok := true
var _lids := Sprite2D.new()              # 盖在豆子眼睛上的那几格
var _st := "lid"                         # 筐和鹅：lid 扣着、nudge 自己挪、lift 掀、low 低着头、look 抬头看、up 站起来、peck、down、duck 趴回去、cover 盖回去
var _g := 0.0                            # 这一步几秒了
var _next := 3.0
var _slid := 0                           # 筐这会儿往右挪了几格：0 或 2
var _far := 0.0                          # 她走开几秒了
var _face := 1
var _hit := false
var _peek := -1.0                        # 镜头往大秤那边偏了几秒，-1 = 没偏

var _low := Node2D.new()                 # 烟囱脚的门洞：贴在 lower 上
var _front := Node2D.new()               # 红门
var _roof := Node2D.new()
var _shop := Node2D.new()                # 铺子里的活板，挂在 town 底下：屋里的光、前墙挡着，都是现成的

func setup(n: Node2D) -> void:
	base = n
	area = n.area
	main = n.main
	law = n.law
	spec = n.spec
	home = n.home
	name = "镇上和集市"
	for k: String in NEED:
		_on[k] = NEED[k].all(func(p: String) -> bool: return ResourceLoader.exists(KIT + p + ".png"))
		if _on[k]: for p: String in NEED[k]: base._pics[p] = load(KIT + p + ".png")

func has(n: String) -> bool:
	return bool(_on.get(n, false))

func _ready() -> void:
	var z: Dictionary = area.stream.z_of
	base._layer(_low, int(z.lower) + 1, _draw_low)
	base._layer(_front, int(z.main) + 1, _draw_front)
	base._layer(_roof, int(area.chen_z) - int(area.town.Z.player) + int(area.town.Z.out_prop), _draw_roof)
	add_child(_mark)
	_shop.z_index = int(area.chen_z) - int(area.town.Z.player) + int(area.town.Z.in_prop)
	_shop.draw.connect(_draw_shop)
	# town 的孩子都得有「order」号，按号从小到大排（town.gd 的 _sprite），没有号、停在末尾，后到的房子图就排错。
	# 房子的图最大几百，小物件从 100000 起：排在两者中间，压着屋里的地面，摆着的罐子压着它
	_shop.set_meta("order", 99999)
	_shop.set_meta("house", str(spec.rooms["桥墩"].gates[1].house))      # air.gd 看见这个就给屋里那份光。两样都得在挂上去之前写好
	area.town.add_child(_shop)
	var at := _shop.get_index()
	while at > 0 and int(area.town.get_child(at - 1).get_meta("order")) > 99999: at -= 1
	area.town.move_child(_shop, at)
	_lids.centered = false
	_lids.region_enabled = true
	_lids.visible = false
	if has("桥墩"): area.town.take(str(spec.pier.swap))
	if has("鹅"): area.town.take(str(spec.goose.swap))

func _exit_tree() -> void:
	_let_cam()
	if is_instance_valid(_lids) and _lids.get_parent() == null: _lids.free()

func _process(_dt: float) -> void:
	for n: Node2D in [_low, _front, _roof, _shop]: n.queue_redraw()

func _physics_process(dt: float) -> void:
	_t += dt
	var now: String = base.where()
	if has("桥墩"): _pier(dt, now)
	if has("烟囱"): _kiln(dt, now)
	if has("鹅"): _goose(dt, now)
	_was = now

func focus_rect() -> Rect2:
	return Rect2(home + Vector2(_mid() - 32, float(spec.goose.y) - 33), Vector2(64, 33))

func hints() -> PackedStringArray:
	return PackedStringArray([base._word("lift")]) if _by_lid() else PackedStringArray()

func draw_room(n: String, on: Node2D) -> void:
	if n == "烟囱": _draw_bean(on)

func _tex(n: String) -> Texture2D:
	return base._pics[n]

func _v(p: Variant) -> Vector2:
	return base.v(p)

## 她的脚，镇坐标
func _her() -> Vector2:
	return main.player.feet() - home

# ================================================================ 桥墩里头
func _pier(dt: float, now: String) -> void:
	var town: Node2D = area.town
	for d: Dictionary in base._doors:
		var known: bool = town.houses.has(d.house)
		if known and _was == str(d.room) and now == "" and main.player.position.distance_to(d.pos) < 40.0: _let_in(str(d.house))      # 从活板钻上来：人已经在屋里了
		d.gate.pos = d.pos if known and town.inside(str(d.house)) else Vector2(INF, INF)      # 站在街上、隔着墙，踩不到屋里的活板
	if now == "桥墩" and _was == "": main.open_up("nook_pier")
	var red: bool = main.busy and _her().distance_to(_v(spec.rooms["桥墩"].gates[0].at)) < 26.0
	var up: bool = main.busy and _her().distance_to(_v(spec.rooms["桥墩"].gates[1].at)) < 26.0 and now == ""
	if red and _red == 0.0 or up and _hatch == 0.0: base._sound("wood_knock", -12.0, 0.9)
	_red = move_toward(_red, float(red), dt / (0.2 if red else 0.5))
	_hatch = move_toward(_hatch, float(up), dt / (0.16 if up else 0.4))
	# 楼上碰罐子的声音：门外听着闷，越往上爬越清楚
	var db := -99.0
	if now == "桥墩": db = lerpf(-8.0, -19.0, clampf((main.player.position.y - base._rooms["桥墩"].at.y) / 580.0, 0.0, 1.0))
	else:
		var far := _her().distance_to(_v(spec.rooms["桥墩"].gates[0].at))
		if now == "" and far < float(spec.pier.hear): db = lerpf(-19.0, -34.0, far / float(spec.pier.hear))
	if db < -90.0 or main.busy: return
	_clink -= dt
	if _clink > 0.0: return
	_clink = randf_range(spec.pier.clink[0], spec.pier.clink[1])
	base._sound(["lid_clink", "cup_clink", "bowl_set"][randi() % 3], db, randf_range(0.82, 1.0))

## 全黑的那一下把铺子的前墙直接收起来，镜头也直接到位：黑圈张开时已经在屋里
func _let_in(id: String) -> void:
	var town: Node2D = area.town
	for h: Dictionary in town._all(id):
		town._set_inside(h, true)
		h.hush = 0.99
		h.open = 0.99
		h.dim = 1.0
		if h.has("way") and town.door:
			h.way["was"] = true
			h.way["from"] = town.door._around(h)
	main.snap_cam()

func _draw_front() -> void:
	_front.position = home
	if not has("桥墩"): return
	var at := _v(spec.pier.red)
	if not base._sees(Rect2(at, Vector2(44, 48))): return
	var cell := 3 if _red > 0.7 else 2 if _red > 0.15 else 0 if fposmod(_t, 2.3) < 1.7 else 1      # 关着：门缝底下那条光晃一下，里头的灯是活的
	_front.draw_texture_rect_region(_tex("桥墩_红门"), Rect2(at, Vector2(44, 48)), Rect2(44 * cell, 0, 44, 48))

func _draw_shop() -> void:
	_shop.global_position = home
	if not has("桥墩") or not area.town.houses.has("sand_ji_s3/guan") or float(area.town.houses["sand_ji_s3/guan"].open) <= 0.001: return
	_shop.draw_texture_rect_region(_tex("罐子铺_活口"), Rect2(_v(spec.pier.hatch), Vector2(56, 46)), Rect2(56 if _hatch > 0.3 else 0, 0, 56, 46))

# ================================================================ 烟囱里头
func _kiln(dt: float, now: String) -> void:
	var q: Dictionary = spec.kiln
	if now == "烟囱" and _was != "烟囱":
		_bean_in = main.part == str(q.when)
		_say_in = 0.7 if _bean_in and not main.flag("nook_bean") else -1.0
	elif now != "烟囱" and main.part != str(q.when): _bean_in = false
	if _bean_in:                                                     # 同一个人不能两处都在：外头掂陶片的那个收起来，这会儿隔着大半个镇
		for n: Variant in main.residents: if is_instance_valid(n) and str(n.spec.who) == str(q.who) and n.visible: n.visible = false
	if _say_in > 0.0 and now == "烟囱" and not main.busy:
		_say_in -= dt
		if _say_in <= 0.0:
			_mark.global_position = base._rooms["烟囱"].at + _v(q.bean) + Vector2(18, 42)
			if is_instance_valid(law.pickings): law.pickings.say(_mark, base._word("bean"))
			main.open_up("nook_bean")
	_tossing(dt, now)
	_winking(dt)

## 洞里掂陶片：接连三下，歇一口气再来。只在外头听得见，离洞口越近越清楚；她一钻进去，他就停手了
func _tossing(dt: float, now: String) -> void:
	var far := _her().distance_to(_v(spec.rooms["烟囱"].gates[0].at))
	if now != "" or main.busy or main.part != str(spec.kiln.when) or far >= float(spec.kiln.hear):
		_catch = 0.6
		_threw = 0
		return
	_catch -= dt
	if _catch > 0.0: return
	_threw = (_threw + 1) % 3
	_catch = 0.8 if _threw > 0 else randf_range(1.6, 2.4)
	base._sound("cup_clink", lerpf(-15.0, -32.0, far / float(spec.kiln.hear)), randf_range(1.12, 1.24))

func _draw_low() -> void:
	_low.position = home
	if not has("烟囱"): return
	var at := _v(spec.kiln.hole)
	if base._sees(Rect2(at, Vector2(66, 60))): _low.draw_texture(_tex("矮烟囱脚_门洞"), at)

## 蹲着，喘气，眨眼，脸跟着她转
func _draw_bean(on: Node2D) -> void:
	if not _bean_in: return
	var at := _v(spec.kiln.bean)
	var her: float = main.player.position.x - base._rooms["烟囱"].at.x
	var left := her < at.x + 17.0
	var down := 1.0 if fposmod(_t, 2.6) < 1.1 else 0.0
	var shut := fposmod(_t, 3.7) < 0.14
	for n: String in (["豆子_蹲着", "豆子_蹲着_眨"] if shut else ["豆子_蹲着"]):
		for part: Rect2 in [Rect2(0, 21, 34, 13), Rect2(0, 0, 34, 21)]:      # 杯子不动，脑袋一起一落。后画脑袋，压着杯口
			var to := Rect2(at + part.position + Vector2(0, down if part.position.y == 0.0 else 0.0), part.size)
			if left: to.size.x = -to.size.x
			on.draw_texture_rect_region(_tex(n), to, part)

## 去过烟囱以后，街上碰见他：转过来，挤一下眼，接着玩他的
func _winking(dt: float) -> void:
	if not _wink.is_empty():
		var n: Variant = _wink.who
		if not is_instance_valid(n) or n.is_queued_for_deletion():
			_wink = {}
			_lids = Sprite2D.new()                                   # 原来那张跟着他一起没了
			_lids.centered = false
			_lids.region_enabled = true
			return
		_wink.t += dt
		var u: float = _wink.t
		_lids.visible = u > 0.5 and u < 0.86 and int(n.look.frame) < 2
		_lids.region_rect = Rect2(80 * mini(int(n.look.frame), 1), 0, 80, 68)
		_lids.flip_h = n.look._spr.flip_h
		_lids.position = n.look._spr.position
		if u < 1.7: return
		_lids.visible = false
		_lids.get_parent().remove_child(_lids)
		n.led = {}
		n.facing = int(_wink.face)
		n._next(n.IDLE)
		_wink = {}
		return
	if not main.flag("nook_bean") or not base._free(): return
	var near := INF
	var him: Node2D = null
	for n: Variant in main.residents:
		if not is_instance_valid(n) or n.is_queued_for_deletion() or str(n.spec.who) != str(spec.kiln.who) or not n.visible: continue
		var d: float = n.position.distance_to(main.player.position)
		if d < near:
			near = d
			him = n
	if near > 150.0: _wink_ok = true
	if him == null or not _wink_ok or near > float(spec.kiln.wink) or not him.led.is_empty() or main.player.look.disguised() or main.air != null and float(main.air.hush) >= 0.6: return
	_wink_ok = false
	_wink = {"who": him, "t": 0.0, "face": him.facing}
	him.lead("idle", 1 if main.player.position.x > him.position.x else -1)
	_lids.texture = _tex("豆子_挤眼")
	_lids.visible = false
	him.look.add_child(_lids)

# ================================================================ 车棚顶的鹅
func _level() -> bool:
	return absf(_her().y - float(spec.goose.y)) < 10.0

func _by_lid() -> bool:
	return has("鹅") and _st == "lid" and base._free() and base.where() == "" and _level() and absf(_her().x - _mid()) <= float(spec.goose.reach)

## 筐当中
func _mid() -> float:
	return float(spec.goose.lid[0]) + 36.0 + _slid

func _go(s: String) -> void:
	_st = s
	_g = 0.0

func _goose(dt: float, now: String) -> void:
	var q: Dictionary = spec.goose
	var p: CharacterBody2D = main.player
	_g += dt
	if _peek >= 0.0:
		_peek += dt
		if _peek > 2.6 or main.busy: _let_cam()
	var dx := _her().x - float(q.mid)
	var close: bool = now == "" and _level() and not p.look.disguised()
	match _st:
		"lid":
			if _by_lid() and p.tapped("interact"):
				var side := 1 if dx >= 0.0 else -1
				if absf(dx) > 4.0: p.facing = -side
				if p.look.has_method("reach"): p.look.reach(home + Vector2(_mid() + side * 18.0, float(q.y) - 6.0), 0.3)
				_far = 0.0
				_go("lift")
			elif now == "" and _her().distance_to(Vector2(float(q.mid), float(q.y))) < 420.0:
				_next -= dt
				if _next <= 0.0:
					_next = randf_range(q.every[0], q.every[1])
					base._sound("basket_rub", _loud(-15.0), randf_range(0.95, 1.08))
					_go("nudge")
		"nudge":
			if _g >= NUDGE * 6.0:
				_slid = 2 - _slid
				_go("lid")
		"lift":
			if _g >= 0.2 and _g - dt < 0.2: base._sound("basket_rub", -8.0, 0.85)
			if _g >= 0.2 + TOSS * 4.0: _go("low")
		"low":
			if _g >= 0.8: _go("look")
		"look":
			_far = _far + dt if not close or absf(dx) > float(q.away) else 0.0
			if _far > 1.2: _go("duck")
			elif close and absf(dx) < float(q.peck) and _g > (1.6 if _hit else 0.6) and p.state == "ground" and p.stun <= 0.0 and not main.busy:
				base._sound("goose_honk", -7.0, randf_range(0.96, 1.06))
				_go("up")
		"up":                                                        # 站起来再转身。趴着一直朝右：朝左趴，筐罩不住
			if _g >= 0.2 and _g - dt < 0.2: _face = 1 if dx >= 0.0 else -1
			if _g >= 0.42:
				_hit = false
				_go("peck")
		"peck":
			if not _hit and _g >= 0.05:
				_hit = true
				if close and dx * _face > -8.0 and absf(dx) < float(q.peck) + 14.0 and not p.carried and not main.busy:
					p.knock(_face)
					law.sfx("pat")
					if not main.flag("nook_goose"): main.open_up("nook_goose")
					if not main.flag("ji_scale_gone") and law._cam_to == Vector2.ZERO:
						law._cam_to = Vector2(float(q.look), 0)
						_peek = 0.0
			if _g >= 0.26: _go("down")
		"down":
			if _g >= 0.32: _face = 1
			if _g >= 0.56: _go("look")
		"duck":
			if _g >= 0.5:
				_far = 0.0
				base._sound("basket_rub", _loud(-12.0), 0.9)
				_go("cover")
		"cover":
			if _g >= TOSS * 4.0:
				_hit = false
				_slid = 0
				_go("lid")

func _loud(db: float) -> float:
	return db - clampf((_her().distance_to(Vector2(float(spec.goose.mid), float(spec.goose.y))) - 60.0) / 14.0, 0.0, 26.0)

func _let_cam() -> void:
	if _peek >= 0.0 and is_instance_valid(law): law._cam_to = Vector2.ZERO
	_peek = -1.0

func _draw_roof() -> void:
	_roof.position = home
	if not has("鹅"): return
	var q: Dictionary = spec.goose
	if not base._sees(Rect2(_v(q.lid) - Vector2(10, 10), Vector2(150, 80))): return
	var cell := 0                                                    # 筐第几格
	var dx := float(_slid)
	match _st:
		"nudge":
			var i := mini(int(_g / NUDGE), 5)
			cell = 1 + i if _slid == 0 else 5 - i                    # 挪回来就倒着放
			dx = 0.0
		"lift": cell = 0 if _g < 0.2 else mini(7 + int((_g - 0.2) / TOSS), 10)
		"cover": cell = maxi(10 - int(_g / TOSS), 7)
		"low", "look", "up", "peck", "down", "duck": cell = 10
	if cell >= 7:
		_roof.draw_texture(_tex("车棚顶_窝和蛋"), _v(q.nest))
		match _st:
			"up", "down": _goose_pic("车棚顶_鹅站起来", STAND, _v(q.stand), 0)
			"peck": _goose_pic("车棚顶_鹅站起来", STAND, _v(q.stand), 1)
			"look": _goose_pic("车棚顶_孵蛋的鹅", SIT, _v(q.sit), 2 + int(_g / 0.45) % 2)
			_: _goose_pic("车棚顶_孵蛋的鹅", SIT, _v(q.sit), int(_t / 0.34) % 2 if _st == "low" else 0)
	_roof.draw_texture_rect_region(_tex("车棚顶_筐"), Rect2(_v(q.lid) + Vector2(dx, 0), LID), Rect2(LID.x * cell, 0, LID.x, LID.y))

## 站着朝左：绕着窝当中翻过来，窝不动
func _goose_pic(n: String, size: Vector2, at: Vector2, cell: int) -> void:
	var to := Rect2(at, size)
	if _face < 0:
		to.position.x = 2.0 * float(spec.goose.mid) - at.x - size.x
		to.size.x = -size.x
	_roof.draw_texture_rect_region(_tex(n), to, Rect2(size.x * cell, 0, size.x, size.y))
