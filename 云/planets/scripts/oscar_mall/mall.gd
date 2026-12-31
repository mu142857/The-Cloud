extends "res://planets/scripts/main.gd"
## 奥斯卡星的商业城。走路、爬梯、镜头、按块加载全用星球那一套（main.gd / area.gd / worldmap.gd），这里只管这座城自己的事：
## 永远是夜里、下着细雨，没有太阳、风沙、飞碟和存档。远景和金楼 sky.gd，路人和扶梯梯级 crowd.gd，电梯 lift.gd，会转会摆的小东西 stir.gd，雨 rain.gd，湿地 wet.gdshader，前景 fore.gd，声音 noise.gd。
## 地图、图、数据都是 tools/oscar_mall_art.py 出的：走路的布局改 tools/oscar_mall/layout.py，画面改 tools/oscar_look/。
## 从哪儿进来：默认地铁口（METRO）。别的场景要指定位置，先 get_tree().set_meta("oscar_mall_entry", "mall_c1r1/高台西") 再换到这个场景；命令行用 --entry=。

const ID := "oscar_mall"
const METRO := "mall_c0r2/地铁口"           # 地铁楼梯底下。站台那边（oscar_station.gd）上来就到这里；在这里按 E 回站台
const PLATFORM := "res://planets/scenes/oscar_central.tscn"
const DATA := "res://planets/data/oscar_mall_life.json"
const SKY_NODE := preload("res://planets/scripts/oscar_mall/sky.gd")
const CROWD_NODE := preload("res://planets/scripts/oscar_mall/crowd.gd")
const LIFT_NODE := preload("res://planets/scripts/oscar_mall/lift.gd")
const STIR_NODE := preload("res://planets/scripts/oscar_mall/stir.gd")
const RAIN_NODE := preload("res://planets/scripts/oscar_mall/rain.gd")
const FORE_NODE := preload("res://planets/scripts/oscar_mall/fore.gd")
const NOISE_NODE := preload("res://planets/scripts/oscar_mall/noise.gd")
const WET_SHADER := preload("res://planets/scripts/oscar_mall/wet.gdshader")
const HERO_LOOK := "res://planets/scripts/oscar_mall/robe_look.gd"      # 大衣、律师袍都是它，背包里点了就换
const BAG := preload("res://planets/scripts/oscar_bag.gd")
const SHOPS := preload("res://planets/scripts/oscar_mall/shops/shops.gd")
const ROBE := preload("res://planets/scripts/oscar_robe.gd")
const RIM := preload("res://planets/scripts/oscar_mall/rim.gdshader")
const NIGHT := Color(0.86, 0.82, 0.80)      # 夜里落在主角身上的光
const CROWN_Y := 96.0                       # 抬头看塔顶时，镜头上边在哪；金楼走得比街慢，要抬得比原来高。tools/oscar_look/depth.py 的 CROWN 是同一个数
const LEAN := 19.0                          # 站在高台上镜头往上让几格，喷泉和金楼才装得下。stage.py 的 lift_of 是同一套
const RISE := 1.9                           # 抬上去、放下来各几秒
const FALL := 1.2
const NAMES := {
	"mall_exchange": ["奥斯卡证券交易所", "Oscar Stock Exchange", "Bourse Oscar"],
	"mall_kaka": ["卡卡币柜台", "KAKA Coin Counter", "Comptoir KAKA"],
	"mall_member": ["会员柜台", "Members’ Desk", "Guichet des membres"],
	"mall_antique": ["大奥斯卡古董典藏店", "Big Oscar Antiques", "Antiquités du Grand Oscar"],
	"mall_flats": ["公寓", "Apartments", "Appartements"],
	"mall_barber": ["理发", "Barber", "Barbier"],
	"mall_flowers": ["花店", "Florist", "Fleuriste"],
	"mall_courier": ["信使行", "Couriers", "Messageries"],
	"mall_ledger": ["账房", "Counting House", "Comptabilité"],
	"mall_pawn": ["典当行", "Pawnbroker", "Prêteur sur gages"],
	"mall_shoes": ["擦鞋", "Shoeshine", "Cireur de chaussures"],
	"mall_hats": ["帽子店", "Hatter", "Chapelier"],
	"mall_clocks": ["钟表行", "Clocks & Watches", "Horlogerie"],
	"mall_tailor": ["裁缝", "Tailor", "Tailleur"],
	"mall_club": ["俱乐部", "Club", "Cercle privé"],
	"mall_kiosk": ["报亭", "Newsstand", "Kiosque à journaux"],
	"mall_diner": ["餐厅", "Restaurant", "Restaurant"],
	"mall_auction": ["拍卖行", "Auction House", "Hôtel des ventes"],
	"mall_vault": ["金库", "The Vault", "La chambre forte"],
	"mall_deposit": ["夜间存款", "Night Deposit", "Dépôt de nuit"],
	"mall_canteen": ["员工食堂", "Staff Canteen", "Cantine du personnel"],
	"mall_backdoor": ["后门", "Back Door", "Porte de service"],
	"mall_soap": ["大奥斯卡洗澡水", "Big Oscar’s Bathwater", "L’eau du bain du Grand Oscar"],
	"mall_tower": ["门关着", "The doors are shut", "Les portes sont closes"],
	"mall_platform": ["去站台", "To the platform", "Vers le quai"],
	"mall_look": ["↑ 抬头", "↑ Look up", "↑ Lever les yeux"],
	"mall_up": ["↑ 上", "↑ Up", "↑ Monter"],
	"mall_down": ["↓ 下", "↓ Down", "↓ Descendre"],
}

var facts: Dictionary
var bag := BAG.new()                        # 奥斯卡星随身的背包，按 B。砂岩星那个「看包」在这里用不上，load_area() 里拿掉
var skyline: Node2D
var _rim := ShaderMaterial.new()            # 主角朝天光那条暖边
var _warm := 0.0
var crowd: Node2D
var shops: Node                             # 九家店：走到店主跟前按 E
var stir: Node2D
var lifts: Array[Node2D] = []
var drizzle: Node2D
var mirror: ColorRect
var fore: Node2D
var noise: Node
var sign_tag: KeyTag
var _stairs := Vector2.INF                  # 地铁口在哪
var _arriving := false                      # 从别的场景进来：先黑着，再亮起来
var gaze := 0.0                             # 头抬了几成，0～1
var _gazed := 0                             # 抬过几次头：看过两回就不再提示
var _ladder_words := []
var _rides := {}                            # 扶梯：第几条路 → {v 一秒带着走多少, x0, x1}

func _ready() -> void:
	save_to = ""
	newlook = false
	super._ready()
	day.set_process(false)
	get_node("PlanetPause").escape_reserved = func() -> bool: return shops.open      # 店开着，Esc 是关店
	bag.can = func() -> bool: return not busy and not shops.open and player.state == "ground" and not player.sim_on and not player.locked and not player.frozen and not player.carried and player.stun <= 0.0 and player.wind <= 0.0 and not player.look.disguised() and gaze <= 0.05
	add_child(bag)                          # 挂在最后，按键先到它
	if _arriving:
		fade.modulate.a = 1.0
		create_tween().tween_property(fade, "modulate:a", 0.0, 0.5).set_trans(Tween.TRANS_SINE)

## 不读也不写存档。main.gd 读完 world.json 以后叫到这里，正好把这座城登记成一个地方，不用动 world.json
func load_save() -> void:
	facts = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	var entry := str(get_tree().get_meta("oscar_mall_entry", METRO))
	_arriving = get_tree().has_meta("oscar_mall_entry")
	if _arriving: get_tree().remove_meta("oscar_mall_entry")
	_stairs = Vector2(facts.metro[0], facts.metro[1])
	world.planets[ID] = {"look": "octo", "start": ID, "entry": entry, "env": "", "map": "res://planets/data/maps/oscar_mall.json", "areas": [ID], "links": [], "patrols": [], "residents": []}
	planet_of[ID] = ID
	planet = ID
	words = words.duplicate()
	words.merge(NAMES)
	_ladder_words = [words.get("hint_ladder_up", ["↑", "↑", "↑"]), words.get("hint_ladder", ["↓", "↓", "↓"])]

## 主角只有穿大衣的这一版，不跟着 world.json 换
func _wear(_n: String) -> void:
	if look_name == "octo": return
	look_name = "octo"
	ROBE.wake()
	player.set_look((load(HERO_LOOK) as GDScript).new())
	player.look.seen_fn = func() -> bool: return false
	player.look.watcher_fn = func() -> float: return NAN
	player.modulate = NIGHT
	_rim.shader = RIM
	player.look._spr.material = _rim        # 暖边什么颜色在 _dress() 里给：走到这儿时 facts 还没读

func load_area(id: String, entry: String) -> void:
	patrol_on = false
	super.load_area(id, entry)
	if area.has_node("看包"): area.get_node("看包").free()      # B 归背包
	_dress()
	_apply_cam(0.0)

func _dress() -> void:
	_rim.set_shader_parameter("warm", Color(str(facts.glow.warm)))
	skyline = SKY_NODE.new()
	area.add_child(skyline)
	skyline.build(facts)
	crowd = CROWD_NODE.new()
	area.add_child(crowd)
	crowd.build(facts, area.chen_z)
	shops = SHOPS.new()
	area.add_child(shops)
	shops.build(self)
	stir = STIR_NODE.new()
	area.add_child(stir)
	stir.build(facts, self)
	lifts.clear()
	for q: Dictionary in facts.lifts:
		var l: Node2D = LIFT_NODE.new()
		area.add_child(l)
		l.build(q, self, facts.stir.needle)
		lifts.append(l)
	mirror = ColorRect.new()
	mirror.size = VIEW
	mirror.mouse_filter = Control.MOUSE_FILTER_IGNORE
	mirror.z_index = area.chen_z + 16             # 压着 near（主角前面那层），人、灯、楼都照进去
	var m := ShaderMaterial.new()
	m.shader = WET_SHADER
	var strips := PackedVector4Array()
	for s: Array in facts.wet: strips.append(Vector4(s[0], s[1], s[2], s[3]))
	strips.resize(8)
	m.set_shader_parameter("strips", strips)
	mirror.material = m
	area.add_child(mirror)
	drizzle = RAIN_NODE.new()
	drizzle.z_index = area.chen_z + 17
	area.add_child(drizzle)
	drizzle.build(facts)
	fore = FORE_NODE.new()
	fore.z_index = area.chen_z + 20
	area.add_child(fore)
	fore.build(facts, self)
	noise = NOISE_NODE.new()
	area.add_child(noise)
	noise.build(self)
	_rides.clear()
	for q: Dictionary in facts.steps.list.map(func(s): return {"x0": s[0], "y0": s[1], "x1": s[2], "y1": s[3], "a": s[5], "b": s[6]}):
		var i: int = area.floor_paths.find_custom(func(p): return str(p.a).get_slice("/", 1) == q.a and str(p.b).get_slice("/", 1) == q.b)
		if i < 0: continue
		var n := int(absf(q.x1 - q.x0) / 12.0)
		_rides[i] = {"v": Vector2(q.x1 - q.x0, q.y1 - q.y0) / n * float(facts.steps.speed), "x0": minf(q.x0, q.x1), "x1": maxf(q.x0, q.x1)}
	focus.hang = true
	if sign_tag == null:
		sign_tag = KeyTag.new()
		ui.add_child(sign_tag)
		sign_tag.hide()

# ---------------------------------------------------------------- 电梯：轿厢到了这一层才上得去
func allowed(key: String) -> bool:
	if key == "lift" or key == "mall_lift":
		return (key == "lift" or flag(key)) and lifts.any(func(l): return l.ready_for(player.position))
	return super.allowed(key)

# ---------------------------------------------------------------- 扶梯：站着不动也会被带上去
func _physics_process(dt: float) -> void:
	player.hands = _hands_full()
	super._physics_process(dt)
	if area == null or busy or player.state != "ground" or not _rides.has(player.on_path): return
	var r: Dictionary = _rides[player.on_path]
	if player.position.x < r.x0 + 2.0 or player.position.x > r.x1 - 2.0: return
	var step_by: Vector2 = r.v * dt
	player.position += step_by
	if player.look.get("b") != null: player.look.b.shift(step_by)

# ---------------------------------------------------------------- 镜头
## 开着背包、在店里说话：脚不动，左右键拿去挑东西，梯子、门、地铁都不响应
func _hands_full() -> bool:
	return bag.shown or shops != null and shops.open and not shops.stepping

func _process(dt: float) -> void:
	if area == null: return
	player.hands = _hands_full()
	_look_up(dt)
	# 和 main.gd 一样，只是一直用新画面那种跟法：人和镜头的间距取整，匀速走的时候不抖
	var elapsed := _cam_elapsed
	_cam_elapsed = 0.0
	if elapsed > 0.0:
		var target := _cam_target()
		_following_x = absf(player.velocity.x) > 1.0 and absf(target.x - player.position.x + FOOT_X) < 0.01
		cam_pos = cam_pos.lerp(target, 1.0 - exp(-elapsed / CAM_SMOOTH))
	_apply_cam(dt)
	_update_prompt()
	if busy or player.sim_on or player.locked or player.stun > 0.0 or Engine.get_physics_frames() <= player.consumed_until: return
	if Input.is_action_just_pressed("lang"):
		lang = (lang + 1) % 3
		GameSettings.set_lang(LANGUAGES[lang])
	if player.hands: return
	var shop: String = shops.near() if Input.is_action_just_pressed("interact") else ""
	if shop != "":                          # 店主排在机关和地铁口前面
		shops.begin(shop)
		return
	var act: Dictionary = _act_here()
	if not Input.is_action_just_pressed("interact"): return
	if not act.is_empty(): use_action(act)
	elif _at_stairs(): _to_platform()

# ---------------------------------------------------------------- 地铁口：按 E 下楼梯回站台
func _at_stairs() -> bool:
	return not busy and player.state == "ground" and absf(player.position.x - _stairs.x) < 24.0 and absf(player.position.y - _stairs.y) < 6.0

## 淡出期间 busy 一直是真的，不会再响应一次；声音跟着画面一起淡下去
func _to_platform() -> void:
	busy = true
	noise.hush = true
	await _into_mouth()
	var tw := create_tween()
	tw.tween_property(fade, "modulate:a", 1.0, 0.45).set_trans(Tween.TRANS_SINE)
	await tw.finished
	get_tree().set_meta("oscar_from_mall", true)
	if get_tree().change_scene_to_file(PLATFORM) == OK: return
	get_tree().remove_meta("oscar_from_mall")
	noise.hush = false
	fade.modulate.a = 0.0
	busy = false

## 先走到口子正中再暗下来。最多走一秒：被挡住也照样往下走，不会卡在这儿
func _into_mouth() -> void:
	player.sim_on = true
	var left := 60
	while left > 0 and absf(player.position.x - _stairs.x) > 3.0:
		var way := signf(_stairs.x - player.position.x)
		player.sim = {"left": way < 0.0, "right": way > 0.0}
		await get_tree().physics_frame
		left -= 1
	player.sim = {}
	player.sim_on = false

func _apply_cam(dt: float) -> void:
	super._apply_cam(dt)
	if not is_instance_valid(skyline): return
	var o: Vector2 = area.origin
	skyline.sync(o, clock)
	crowd.sync(o, clock)
	shops.sync(o, clock, dt)
	_warm = move_toward(_warm, crowd.warmth(facts.glow, player.position.x, player.position.y), dt * 1.2)      # 走进屋檐慢慢没掉
	_rim.set_shader_parameter("much", roundf(_warm * 10.0) / 10.0)
	stir.sync(o, clock, dt)
	mirror.position = o
	(mirror.material as ShaderMaterial).set_shader_parameter("cam", o)
	(mirror.material as ShaderMaterial).set_shader_parameter("clock", clock)
	drizzle.sync(o, clock)
	fore.sync(o, clock, dt)

func _cam_target() -> Vector2:
	var to := super._cam_target()
	var p: Vector2 = player.position
	if p.x > 1800.0 and p.x < 3000.0: to.y -= LEAN * clampf(minf((1190.0 - p.y) / 150.0, (p.y - 880.0) / 110.0), 0.0, 1.0)
	if gaze > 0.0: to.y = lerpf(to.y, minf(CROWN_Y, to.y), smoothstep(0.0, 1.0, gaze))
	return to

## 站在台阶底下、喷泉跟前按住 ↑：镜头一路抬到塔顶那扇亮着的窗，松手放下来
func _can_gaze() -> bool:
	if busy or player.state != "ground" or player.locked or player.frozen or player.hands or player.axis() != 0: return false
	for q: Array in facts.lookup:
		if player.position.x >= q[0] and player.position.x <= q[1] and absf(player.position.y - q[2]) < 6.0:
			return player.up_does() == "" and area.ladder_at(player.position, -1).is_empty()
	return false

func _look_up(dt: float) -> void:
	var on: bool = _can_gaze() and player.held("up")
	var was := gaze
	gaze = move_toward(gaze, 1.0 if on else 0.0, dt / (RISE if on else FALL))
	if was < 0.6 and gaze >= 0.6: _gazed += 1

## 要抬头的地方，塔顶那一片先备好；抬着头的时候，脚下那一片别放掉
func _also(origin: Vector2) -> Array[Rect2]:
	var out := super._also(origin)
	if is_instance_valid(skyline) and (gaze > 0.0 or _can_gaze()):
		out.append(Rect2(Vector2(origin.x, CROWN_Y), VIEW))
		out.append(Rect2(_cam_at(player.position), VIEW))
	return out

# ---------------------------------------------------------------- 字：走到门口才出店名，出得很少
func _update_prompt() -> void:
	var shaft: bool = lifts.any(func(l): return absf(l.position.x - player.position.x) < 12.0)
	words["hint_ladder_up"] = words["mall_up"] if shaft else _ladder_words[0]
	words["hint_ladder"] = words["mall_down"] if shaft else _ladder_words[1]
	super._update_prompt()
	focus.visible = not shops.open
	if shops.open: prompt.hide()
	if sign_tag == null: return
	var say := ""
	var shop := Vector2.INF
	var stairs := false                     # 能按 E 的挂在口子底下，不跟着人
	var over := []                          # 有的牌子不跟着人：挂在那样东西正上方，不盖住它
	if not busy and not prompt.visible and player.state == "ground" and gaze <= 0.05 and not player.hands and not shops.open:
		for q: Array in facts.signs:
			if player.position.x >= q[0] and player.position.x <= q[1] and absf(player.position.y - q[2]) < 6.0:
				say = "" if lang == 0 and q.size() > 5 else word("mall_" + str(q[3]))   # 第六个：墙上的中文招牌就在跟前，中文不再弹一遍
				over = [(q[0] + q[1]) / 2.0, q[4]] if q.size() > 4 else []
				shop = Vector2((q[0] + q[1]) / 2.0, q[2])
		stairs = say == "" and _at_stairs() and _act_here().is_empty()
		if stairs: say = "E  " + word("mall_platform")
		if say == "" and _gazed < 2 and _can_gaze(): say = word("mall_look")
	var keeper: String = shops.near() if not prompt.visible and gaze <= 0.05 else ""
	if keeper != "": say = shops.hint()     # 走到店主跟前，店名换成「说话」
	sign_tag.visible = say != ""
	if say == "": return
	sign_tag.text = say
	if keeper != "":
		var foot: Vector2 = shops.at_foot(keeper)
		sign_tag.under(foot.x, foot.y)
		return
	if stairs:
		sign_tag.under(_stairs.x - area.origin.x, _stairs.y - area.origin.y)
		return
	var at: Vector2 = player.position - area.origin
	if over: at = Vector2(over[0], over[1] + float(player.look.tall()) + 6.0) - area.origin
	elif shop.is_finite():                  # 店名也挂在铺子底下，原来在头顶，会压住墙上的招牌
		sign_tag.under(shop.x - area.origin.x, shop.y - area.origin.y)
		return
	sign_tag.rest(0.0)
	sign_tag.position = Vector2(clampf(roundf(at.x - sign_tag.size.x / 2.0), 6.0, VIEW.x - 6.0 - sign_tag.size.x), roundf(at.y - float(player.look.tall()) - 12.0 - sign_tag.size.y))
