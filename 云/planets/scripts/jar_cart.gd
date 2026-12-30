extends Node2D
## 跟着大缸走：小职员的章给扣在集市桌上，西街的飞碟守着桌子不走。滚叔推一口大缸过来，缸上支着布棚，棚子底下灯照不到，跟着它走到桌边，出去把绳扣解开，再跟着回来。
## 数 → data/jar_cart.json；照着做的一页 → ../云/docs/砂岩星球/做法_跟着大缸走.md；核算 → 同一夹 打通路/大缸_核.py。law.gd 建，挂在区域底下，坐标是镇坐标。
##
##   小职员：集市通了、在客栈睡过一觉，走到他跟前按 E，他说章的事，记 clerk_asked。拿到章记 clerk_stamp，拿回去给他，他把她包里的陶片和单子当场盖一回，记 clerk_done。包里一串陶片都没有就先不记：他不开口，伸长脖子端着碗盯着她等，框里画一串陶片。有了再来找他盖。
##   缸：从陶碗棚东头往西，停四处，停稳了滚叔咳两声。第二处有只鹅挡道：灯快到了他才探身去赶，棚子跟着往前歪，影子往前挪一截，她得缩到缸和鹅中间。
##   最后停在桌边等她。她解开了、回到棚子底下，缸就往回推；一直没去，等满 20 秒也往回推。拿到章以后他照旧推，只是不等人。
##   绳扣、桌子在 law.gd 的 _desk()；影子挡灯在 drone.gd 的 _covered()；飞碟换路在 law.gd 的 _errands()。
##
## 图没齐就不建，小职员也不开口。命令行带 --jarcart：没有图的先拿现成的顶着，给试手感用。

const DATA := "res://planets/data/jar_cart.json"
const KIT := "res://planets/art/newlook/cart/"
const PIXEL_TURN := preload("res://planets/scripts/pixel_turn.gd")
const LOOK := preload("res://planets/scripts/patrol_look.gd")
const ROLLER := "sand_gunshu"
const GOOSE := "sand_goose"
const CLERK := "sand_zhiyuan"
const NEED := [KIT + "大缸.png", KIT + "大缸.json", KIT + "绳扣.png", "res://planets/art/items/stamp.png", "res://planets/art/patrol/" + ROLLER + "/" + ROLLER + ".json"]
const STAND_IN := "res://planets/art/newlook/areas/sand_ji_s1/props/水铺的大缸.png"      # 顶着用的缸
const STAND_IN_MAN := "sand_porter"
const FAR := 900.0                     # 离这么远就歇着，不推
enum { REST, WEST, STOP, EAST }
enum { SITS, SHOOED, MOVED, LEAVING, GONE }

var law: Node
var main: Node
var area: Node2D
var spec: Dictionary
var home: Vector2 = Vector2.ZERO
var dry: bool = false                  # 用现成的图顶着
var state: int = REST
var x: float = 0.0                     # 缸中间
var lean: float = 0.0                  # 棚子往前歪几成

var _st: float = 0.0                   # 这个状态几秒了
var _i: int = 0                        # 该停第几处
var _coughed: bool = false
var _ct: float = 9.0                   # 咳完几秒了
var _tilt: float = -1.0                # 探身赶鹅几秒了，-1 = 没在赶
var _bird: int = SITS
var _bx: float = 0.0
var _bt: float = 0.0
var _took: bool = false                # 这一趟她从桌上解开了
var _y: Dictionary = {}                # 街面多高：镇坐标 x → y
var _man: Node2D
var _fowl: Node2D
var _back: Node2D
var _front: Node2D
var _pic: Texture2D
var _kit: Dictionary = {}
var _knot: Texture2D
var _jolt: float = 9.0                 # 轮子压过石板缝几秒了
var _knock: int = 0                    # 上一回响的是第几声
var _wheel: Texture2D                  # 轮子，没有就用大缸.png 里画死的
var _clerk: Node2D
var _say_t: float = 0.0                # 刚说过话，等一会儿再能问
var _want: Node2D                      # 他要什么：一个框，里头画一串陶片，不写字
var _want_t: float = -1.0

func build(l: Node) -> bool:
	law = l
	main = l.main
	area = main.area
	dry = "--jarcart" in OS.get_cmdline_user_args()
	if not dry and NEED.any(func(p: String) -> bool: return not (FileAccess.file_exists(p) if p.ends_with(".json") else ResourceLoader.exists(p))): return false
	spec = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	home = area.book.home_at
	position = home
	name = "JarCart"
	if ResourceLoader.exists(KIT + "大缸.png") and FileAccess.file_exists(KIT + "大缸.json"):
		_pic = load(KIT + "大缸.png")
		_kit = JSON.parse_string(FileAccess.get_file_as_string(KIT + "大缸.json"))
	if _kit.has("轮") and ResourceLoader.exists(KIT + "轮.png"): _wheel = load(KIT + "轮.png")
	if ResourceLoader.exists(KIT + "绳扣.png"): _knot = load(KIT + "绳扣.png")
	_survey()
	x = float(spec.home)
	_bx = float(spec.goose.at)
	_back = _canvas(area.chen_z - 1, _draw_back)
	_front = _canvas(area.chen_z + 1, _draw_front)
	_man = _body(ROLLER if ResourceLoader.exists("res://planets/art/patrol/%s/%s.png" % [ROLLER, ROLLER]) else STAND_IN_MAN)
	_fowl = _body(GOOSE)
	process_physics_priority = 12                                    # 等飞碟走完这一帧
	return true

func _canvas(z: int, fn: Callable) -> Node2D:
	var n: Node2D = Node2D.new()
	n.z_index = z
	n.draw.connect(fn)
	add_child(n)
	return n

func _body(who: String) -> Node2D:
	var n: Node2D = LOOK.new()
	n.load_who(who)
	n.z_index = int(area.chen_z) - 1
	add_child(n)
	return n

## 街面是斜的，从桌子那儿一格一格往两头量
func _survey() -> void:
	var from: int = 6371
	for way: int in [-1, 1]:
		var y: float = float(spec.level)
		for k: int in 400:
			var i: int = from + way * k
			y = area.floor_y(home.x + i, home.y + y, 8.0) - home.y
			_y[i] = y

func ground(at: float) -> float:
	return float(_y.get(roundi(at), float(spec.level)))

# ================================================================ 别人来问的
## 托了她、还没拿到章：飞碟守桌子，桌上的东西拴着
func on() -> bool:
	return main.flag(str(spec.asked)) and not main.flag(str(spec.got))

## p（镇坐标）在不在棚子的影子里
func shades(p: Vector2) -> bool:
	return absf(p.x - x + float(spec.goose.lean) * lean) <= float(spec.half) and absf(p.y - ground(p.x)) < 24.0

## 绳扣解开了（law.gd）
func untied() -> void:
	_took = true
	main.open_up(str(spec.got))

# ================================================================ 小职员
func _near_clerk() -> bool:
	if _say_t > 0.0 or main.busy or not main.flag(str(spec.open)) or main.flag(str(spec.done)): return false
	if not dry and int(main.memory.get("slept", 0)) == 0: return false      # 睡过一觉，第二天他才开口
	if not is_instance_valid(_clerk) or _clerk.is_queued_for_deletion():
		_clerk = null
		for n: Variant in main.residents: if is_instance_valid(n) and not n.is_queued_for_deletion() and str(n.spec.who) == CLERK: _clerk = n
	if _clerk == null: return false
	var p: CharacterBody2D = main.player
	if p.state != "ground" or p.locked or p.frozen or p.stun > 0.0 or p.look.disguised(): return false
	var f: Vector2 = p.feet()
	if absf(f.x - _clerk.position.x) > 20.0 or absf(f.y - _clerk.position.y) > 12.0 or _clerk.spec.has("house") != area.town.indoors(f): return false
	return main.gate_now().is_empty() and area.town.door_at(f) == "" and area.town.way_out(f) == "" and area.action_near(p.position).is_empty() and area.door_near(p.position).is_empty()

func hints() -> PackedStringArray:
	return PackedStringArray([main.word("hint_clerk_give" if main.flag(str(spec.got)) else "hint_clerk")]) if _near_clerk() else PackedStringArray()

func talk() -> void:
	var line: String = "clerk_lost"
	if main.flag(str(spec.got)):
		line = "clerk_valid"
		var shards: bool = law.eco.s.bag.any(func(e: Dictionary) -> bool: return e.id == "shard" and not e.has("from"))      # 跟 stamp_all() 认的一样：别人送的不盖
		main.player.look.reach(_clerk.position + Vector2(0, -20), 0.3)
		if not shards: return _wait_for()
		law.eco.stamp_all()
		law.sfx("wood_knock")
		main.open_up(str(spec.done))
	elif not main.flag(str(spec.asked)):
		main.open_up(str(spec.asked))
		main.day._behind = true                  # 下午托的她：他要挪到集市口去等，不等下回换班。照样出了镜头才走
	_say_t = 3.2
	if is_instance_valid(law.pickings): law.pickings.say(_clerk, main.word(line))

## 章还给他了，可是没东西可盖：不出字，他盯着她等，框里画一串陶片
func _wait_for() -> void:
	_say_t = 3.2
	var stare: int = 2 if (main.player.feet().x - _clerk.position.x) * _clerk.facing >= 0.0 else 4
	_clerk.startle([[0, 2], [stare, 20], [1 if stare == 2 else 0, 2], [stare, 8]], 0.0)
	if _want == null:
		_want = Node2D.new()
		_want.draw.connect(_draw_want)
		main.ui.add_child(_want)
	_want_t = 0.0

func _draw_want() -> void:
	if _want_t < 0.0 or main.busy or not is_instance_valid(_clerk): return
	var a: float = clampf(minf(_want_t * 5.0, (3.0 - _want_t) * 3.0), 0.0, 1.0)
	var head: Vector2 = (_clerk.position + Vector2(0, -48) - main.cam_pos).round()
	var r := Rect2(clampf(head.x - 11.0, 6.0, 452.0), head.y - 20.0, 22, 20)
	_want.draw_rect(r, Color(Color8(25, 24, 40), 0.88 * a))                      # 跟说话的框一个颜色（pickings.gd）
	_want.draw_rect(r.grow(-0.5), Color(Color8(246, 227, 199), 0.27 * a), false, 1.0)
	law._put_icon(_want, "shard", r.position + Vector2(11, 16), a)

func _exit_tree() -> void:
	if is_instance_valid(_want): _want.queue_free()

# ================================================================ 每帧
func _physics_process(dt: float) -> void:
	_say_t = maxf(_say_t - dt, 0.0)
	if _want_t >= 0.0:
		_want_t = _want_t + dt if _want_t < 3.0 else -1.0
		_want.queue_redraw()
	var her: Vector2 = main.player.feet() - home
	var busy: bool = main.flag(str(spec.asked)) and absf(her.x - 6500.0) < FAR and absf(her.y - float(spec.level)) < 300.0
	visible = main.flag(str(spec.asked))
	if not busy:
		if state != REST and not _seen(x): _go_home()
		if state == REST: _play(dt)
		return
	_st += dt
	_ct += dt
	_jolt += dt
	var was: float = x
	match state:
		REST:
			if _st >= float(spec.rest) and (not on() or absf(her.x - x) < 420.0):      # 她在附近才出发，不会白等一趟
				_i = 0
				_took = false
				_go(WEST)
		WEST: _west(dt)
		STOP: _stop(dt, her)
		EAST:
			x = minf(x + float(spec.speed) * dt, float(spec.home))
			if x >= float(spec.home): _go(REST)
	_seam(was)
	_shoo(dt)
	_play(dt)

## 哪只轮子刚压过一条石板缝：颠一下，带一声很轻的木头响，三声轮着来
func _seam(was: float) -> void:
	if is_equal_approx(was, x) or _jolt < 0.25: return              # 两只轮子差不多一起压过去，只算一下
	for s: Variant in spec.seams:
		for w: float in [-float(spec.wheels), float(spec.wheels)]:
			if (was + w < float(s)) == (x + w < float(s)): continue
			_jolt = 0.0
			_knock = (_knock + randi_range(1, 2)) % 3
			if _seen(x): law.sfx("cart_seam%d" % _knock)
			return

## 颠起来几格，负的往上。缸和车先蹦一下；布檐晚一点，先坠再弹
func _hop(cloth: bool) -> float:
	if cloth: return 0.0 if _jolt < 0.06 or _jolt >= 0.25 else 1.0 if _jolt < 0.15 else -1.0
	return -1.0 if _jolt < 0.08 else 0.0

func _go(s: int) -> void:
	state = s
	_st = 0.0
	_coughed = false

## 她走远了，看不见的时候收拾回原样
func _go_home() -> void:
	x = float(spec.home)
	lean = 0.0
	_tilt = -1.0
	_took = false
	_go(REST)

func _cough() -> void:
	if _coughed: return
	_coughed = true
	_ct = 0.0
	if _seen(x): law.sfx("cough")

func _west(dt: float) -> void:
	var to: float = float(spec.stops[_i][0])
	x = maxf(x - float(spec.speed) * dt, to)
	if x > to: return
	_go(STOP)
	if str(spec.stops[_i][1]) != "goose": _cough()                 # 缸先停稳，再咳：手松开了，颈圈才撑得开

func _stop(dt: float, her: Vector2) -> void:
	var what: Variant = spec.stops[_i][1]
	if what is String and str(what) == "goose": return _scare(dt)
	if what is String:
		var back: bool = _took and shades(her)
		if back or not on() and not _took or _st >= float(spec.wait):
			_took = false
			_go(EAST)
		return
	if _st >= float(what): _next()

func _next() -> void:
	_i += 1
	_go(WEST)

## 灯还有几秒照到 at：照它的路线往后看三秒。已经照着是 0，三秒里照不到是 INF
func _light_in(at: float) -> float:
	for d: Variant in law.drones:
		if not is_instance_valid(d) or not d.rule.has("steady") or d.state != d.FLY: continue
		for k: int in 31: if absf(float(d.where(d._t + k * 0.1)[0]) - at) < float(d.rule.light_w) / 2.0: return k * 0.1
	return INF

## 停在鹅跟前。灯快到了先咳一声（来不及咳就等下一趟，不然没提醒就歪了），再探身往前赶，棚子跟着歪过去；灯走了才直起来
func _scare(dt: float) -> void:
	var g: Dictionary = spec.goose
	if _bird != SITS or float(_bx) > x: return _next()             # 鹅已经不在道上
	if _tilt < 0.0:
		var t: float = _light_in(float(g.at) + 10.0)
		if t <= float(g.cough) and t > float(g.early) + float(g.lead): _cough()
		if _coughed and t <= float(g.early) and t > 0.0 or not on() and _st > 1.0 or _st > float(g.most) and is_inf(t): _tilt = 0.0
		return
	_tilt += dt
	lean = smoothstep(0.0, 0.25, _tilt) * (1.0 - smoothstep(float(g.tilt), float(g.tilt) + 0.3, _tilt))
	if _tilt < float(g.tilt) + 0.3: return
	_tilt = -1.0
	lean = 0.0
	_bird = SHOOED
	_bt = 0.0
	if _seen(_bx): law.sfx("goose_fright")
	_next()

## 鹅：给赶起来，走到 6410 又坐下；缸到跟前了再挪到桌子那头去；缸回去了、没人看着的时候回原处
func _shoo(dt: float) -> void:
	var g: Dictionary = spec.goose
	_bt += dt
	match _bird:
		SHOOED: if _walk(float(g.sit), dt): _bird = MOVED
		MOVED: if x - 30.0 < _bx + 20.0: _bird = LEAVING
		LEAVING: if _walk(float(g.off), dt): _bird = GONE
		GONE: if state == REST and not _seen(_bx) and not _seen(float(g.at)):
			_bx = float(g.at)
			_bird = SITS

func _walk(to: float, dt: float) -> bool:
	_bx = move_toward(_bx, to, float(spec.goose.speed) * dt)
	return is_equal_approx(_bx, to)

func _seen(at: float) -> bool:
	return Rect2(main.cam_pos, main.VIEW).grow(60.0).has_point(home + Vector2(at, ground(at) - 30.0))

# ================================================================ 画
func _play(dt: float) -> void:
	if not visible: return
	var at: float = x + float(spec.push)                             # 一直在缸东边、脸朝西：回去是倒着往回拖，不用绕到另一头
	_man.position = Vector2(at, ground(at)).round()
	var a: String = "push" if state == WEST else "pull" if state == EAST else "shoo" if _tilt >= 0.0 else "cough" if _ct < 1.4 else "idle"
	if a == "pull" and not _man.book.anims.has(a): a = "push"
	if not _man.book.anims.has(a): a = "walk" if a == "push" else "idle"
	if state in [WEST, EAST]:                                        # 脚跟着缸走，一格 step 像素；倒着拖，格子就倒着放
		var go: Array = _man.book.anims[a].frames
		_man.pose(int(go[posmod(-floori(x / float(spec.step)), go.size())]), -1)
	else: _man.play(a, -1, dt)
	_fowl.position = Vector2(_bx, ground(_bx)).round()
	_fowl.play("walk" if _bird in [SHOOED, LEAVING] else "honk" if _tilt >= 0.0 else "idle", 1 if _bird == SITS or _bird == MOVED else -1, dt)
	if main.air != null and main.air.mats.has("world"):
		for n: Node2D in [_back, _front]: n.material = main.air.mats.world
		for n: Node2D in [_man, _fowl]: main.air.dress(n)
	_back.queue_redraw()
	_front.queue_redraw()

func _foot() -> Vector2:
	return Vector2(x, ground(x)).round()

func _draw_back() -> void:
	var f: Vector2 = _foot()
	if not _kit.is_empty():
		_cel(_back, 0)
		_wheels()
		return
	var jar: Texture2D = load(STAND_IN)
	_back.draw_texture(jar, f - Vector2(roundf(jar.get_width() / 2.0), jar.get_height()))
	for s: float in [-1.0, 1.0]: PIXEL_TURN.bar(_back, f + Vector2(s * 13.0, 0), f + Vector2(s * 20.0 - 30.0 * lean, -74), 2, Color("4a2c22"))

func _draw_front() -> void:
	if not _kit.is_empty():
		_cel(_front, 1)
		return
	var top: Vector2 = _foot() + Vector2(roundf(-30.0 * lean), -78)
	_front.draw_rect(Rect2(top - Vector2(26, 0), Vector2(52, 7)), Color("8a4a34"))
	_front.draw_rect(Rect2(top - Vector2(26, 0), Vector2(52, 1)), Color("d79a68"))

## 大缸.png：一行两层，上一层在她后面（缸、后头的杆），下一层在她前面（布棚的前沿）；列 = 正着到歪到底。大缸.json：格、脚、歪几列
func _cel(on_: Node2D, row: int) -> void:
	var size: Vector2 = area.v(_kit["格"])
	var col: int = roundi(lean * (int(_kit["歪几列"]) - 1))
	if col == 0 and _flat() > 0: col = _flat()
	var hop: float = _hop(row == 1)
	if row == 0 and (_wheel == null or _flat() > 0): hop = 0.0      # 轮子画死在这张上的时候车不蹦，轮子要贴着地，只有布檐动
	on_.draw_texture_rect_region(_pic, Rect2(_foot() - area.v(_kit["脚"]) + Vector2(0, hop), size), Rect2(Vector2(col * size.x, row * size.y), size))

## 车是照坡画的（每 6 格高 1 格），到了平地换平的。大缸.json 的「平」= [半平那列, 全平那列]；0 = 在坡上，或者没有平的图
func _flat() -> int:
	if not _kit.has("平"): return 0
	var steep: float = (ground(x - 20.0) - ground(x + 20.0)) / 40.0
	return 0 if steep >= 0.12 else int(_kit["平"][0 if steep > 0.05 else 1])

## 轮.png 横排几格，盖在画死的轮子上，走多远转多少。大缸.json 的「轮」：格、在（每只左上角离脚多远）、几格、一格走（几像素换一格）
func _wheels() -> void:
	if _wheel == null or _flat() > 0: return                      # 平的那两列轮子是画死的
	var q: Dictionary = _kit["轮"]
	var size: Vector2 = area.v(q["格"])
	var c: int = posmod(-floori(x / float(q["一格走"])), int(q["几格"]))      # 照往西滚排的
	for p: Array in q["在"]: _back.draw_texture_rect_region(_wheel, Rect2(_foot() + area.v(p), size), Rect2(Vector2(c * size.x, 0), size))

## 章放在桌子右头，别的东西占着左边两格
func stamp_at(desk: Rect2) -> Vector2:
	return desk.position + Vector2(desk.size.x - 6.0, 0)

## 桌上的章和绳扣，law.gd 画桌子的时候叫。绳子横过整张桌子。k = 解到几成
func draw_knot(on_: Node2D, desk: Rect2, k: float) -> void:
	if not self.on(): return
	law._put_icon(on_, "stamp", stamp_at(desk))
	var at: Vector2 = desk.position + Vector2(roundf(desk.size.x / 2.0), 0)
	if _knot != null:
		var w: float = _knot.get_width() / 3.0
		var c: int = 0 if k <= 0.0 else 1 if k < 0.7 else 2                # 拴着、解到一半、快开了
		on_.draw_texture_rect_region(_knot, Rect2((at - Vector2(w / 2.0, _knot.get_height())).round(), Vector2(w, _knot.get_height())), Rect2(c * w, 0, w, _knot.get_height()))
		return
	var r: float = roundf(12.0 * (1.0 - k))
	on_.draw_rect(Rect2(at + Vector2(-r / 2.0, -3), Vector2(r, 1)), Color("c9a06a"))
