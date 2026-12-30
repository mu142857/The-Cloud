extends Node2D
## 大耳朵：趴在凉沟往姥姥家那道楼梯上的帝国机器，拿喇叭听沟里的动静。law.gd 建，挂在区域底下，这里头全是沟坐标（镇坐标 = 加 5440、减 3445）。
## 设计 → ../云/docs/砂岩星球/玩法_打通和时机.md「14 大耳朵」。数 → data/big_ear.json。图 → art/newlook/big_ear/，tools/big_ear_pack.py 抄的，100 毫秒一格。
##
## 平时：朝下听 → 转上去听姥姥家 → 转下来。朝上的时候下头走动它听不见。
## 听见：第一声转过来等着，第二声吹一口风，把她吹回去一段，不扣东西。踩上楼梯脚它感觉得到，马上吹。站住不响；水帘底下水声盖着，怎么走都行。
## 清掉：水帘台上有只满缸。推到滴水底下，拔掉塞子，水滴在空缸里当、当、当，它就顺着藤爬下来把缸扣住，拔不出来，坐倒了。
##   满缸在滴水底下，水从缸沿漫下来，不响；塞子边上隔两秒渗一滴，看得出那儿能放水。
##   头一声转过来，第二声探出身子、一只爪子往藤上伸（「爬下来」的头十几格）。第三声接着就下来了；没有第三声，倒着收回去。崖沿上掉的那两滴先演一遍。
##   先拔塞子再推，空缸一路响，过水帘以前只能挑它朝上的时候推。缸空了，她走远了自己又满，卡不死。缸的位置不进存档，回来就在老地方。
## 它一往下爬就记 ear_gone（进存档）：半路退出的，回来已经扣住了。楼梯通了，藤能爬。
## 难不难：tools/big_ear_players.py 拿同一套规则试玩
## 也能挂铃：从老瘪那儿弄来的铜铃挂在滴水底下，一滴响一声，它爬下来把铃一口含住，铃在它耳朵里一直响，别的什么也听不见了。记 ear_bell。
##   挂的时候铃会乱响一阵，要趁它朝上听；朝下听着就一口气给吹掉，铃回到包里。它下来的那一刻才从包里扣掉，半路退出不会丢。
## 声音是 tools/ear_sfx.py 合成的：朝下吸气低、闷，朝上高、亮，转头的时候音滑过去，不看也听得出朝哪边。远近在 _voice()。
## 姥姥坐到楼梯上择菜，还没做。

const DATA := "res://planets/data/big_ear.json"
const KIT := "res://planets/art/newlook/big_ear/"
const MS := 0.1
const WATER: Array[Color] = [Color8(96, 140, 118), Color8(150, 184, 140), Color8(226, 232, 178)]
const DUST: Array[Color] = [Color8(150, 128, 92), Color8(190, 168, 120)]
const PIXEL_DRAW := preload("res://planets/scripts/pixel_draw.gd")
const STOPPER := preload("res://planets/art/newlook/big_ear/水塞.png")
const PULL := 0.42                       # 触手够到木塞才出水
const BELL := "res://planets/art/newlook/junk/铜铃.png"
const CORD: Array[Color] = [Color8(142, 100, 62), Color8(214, 178, 118)]
const REACH := 16                        # 探身子：「爬下来」放到第几格，爪子正好搭上藤
const WAIT := 8                          # 搭着等几格
const VAT_WATER := preload("res://planets/scripts/vat_water.gd")      # 满缸渗水、漫水
const LAST: Array[String] = ["爬下来", "藤_爬的时候", "扣缸", "含住铃", "藤_荡回去"]      # 清掉的时候才用，大，缸推近了才读
const ROARS: Dictionary = {"ledge": "朝下", "pool": "水帘台", "home": "朝上"}

var law: Node
var main: Node
var area: Node2D
var all: Dictionary = {}
var home: Vector2 = Vector2.ZERO         # 沟坐标的原点在世界里的位置
var gone: bool = false                   # 扣住缸、坐倒了
var blown_n: int = 0

var _kit: Dictionary = {}                # 件.json
var _clips: Dictionary = {}
var _pics: Dictionary = {}               # 图名 → 贴图；正在后台读的是 null
var _act: String = "听_朝下"             # 正放哪一段、几秒了
var _t: float = 0.0
var _turns: int = 0                      # 朝上听了几遍
var _rounds: int = 0                     # 朝下听了几圈
var _loud: float = 0.0                   # 攒了几秒响动、安静了几秒
var _still: float = 0.0
var _where: String = ""                  # 这口风冲着哪一处
var _wind: float = -1.0                  # 风放到几秒了，-1 没有风
var _wind_of: String = ""
var _her: Dictionary = {}                # 正吹着她：{t, a 从哪, b 到哪, up 吹起来了}
var _drop: float = -1.0                  # 崖沿上那一滴掉了几秒
var _vat: Dictionary = {}                # {x, full, spill 水还要流几秒, ring 响了几下, slide 被吹得滑到哪}
var _hand: int = 0                       # 正推着缸往哪边：-1 西 1 东
var _clank: float = 0.0
var _beat: int = -1                      # 缸上那滴水第几滴了
var _wall: StaticBody2D
var _keys: Array[Dictionary] = []        # 从东边推、从西边推、拔塞子
var _fore: Node2D                        # 人前头那层风
var _cam: float = -1.0                   # 镜头归它几秒了
var _cam_back: bool = false              # 她按过键了，还给她
var _puffs: Array[Dictionary] = []       # 起的土：{at, t}
var _mid: Vector2 = Vector2.INF
var _end: String = "扣缸"                # 怎么收场：扣缸 / 含住铃
var _bell: bool = false                  # 铃挂着
var _hang: float = -1.0                  # 正在挂，几秒了
var _shaken: bool = false                # 挂的时候被它听见了，这口气要把铃吹掉
var _lost: float = -1.0                  # 铃被吹回她手里，飞了几秒
var _swing: Vector2 = Vector2.ZERO       # 铃摆到哪，摆多快
var _bell_pic: Texture2D
var _over: float = 9.0                   # 满缸漫水，过去几秒
var _angry: String = ""                  # 探着身子的时候听见她了：收回去就吹哪一处
var _voices: Array[Dictionary] = []      # 正响着的：{node, to 要到几成, k 现在几成, breath 是不是吸气}

func build(l: Node) -> void:
	law = l
	main = l.main
	area = main.area
	name = "BigEar"
	all = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	_kit = JSON.parse_string(FileAccess.get_file_as_string(KIT + "件.json"))
	_clips = _kit.clips
	home = area.book.home_at + _v(all.at)
	position = home
	z_index = area.chen_z - int(area.town.Z.player) + int(area.town.Z.out_prop)
	_fore = Node2D.new()
	_fore.z_index = int(area.town.Z.player) - int(area.town.Z.out_prop) + 1
	_fore.draw.connect(_draw_fore)
	add_child(_fore)
	process_physics_priority = 12
	_vat = {"x": float(all.vat.x), "full": true, "spill": 0.0, "ring": 0, "slide": -1.0}
	gone = main.flag(str(all.flag))
	if ResourceLoader.exists(BELL): _bell_pic = load(BELL)
	if gone:
		_end = "含住铃" if main.flag(str(all.bell.flag)) else "扣缸"
		_act = _end
		_t = 99.0
		if _end == "扣缸":
			_vat.x = float(all.vat.under)
			_vat.full = false
		_hang_vine()
		return
	_wall = StaticBody2D.new()
	_wall.collision_layer = 2
	_wall.collision_mask = 0
	var w: Array = all.wall
	var box: RectangleShape2D = RectangleShape2D.new()
	box.size = Vector2(float(w[2]) - float(w[0]), float(w[3]) - float(w[1]))
	var cs: CollisionShape2D = CollisionShape2D.new()
	cs.shape = box
	cs.position = Vector2(float(w[0]) + float(w[2]), float(w[1]) + float(w[3])) / 2.0
	_wall.add_child(cs)
	add_child(_wall)
	for q: Array in [["推", "west"], ["推", "east"], ["拔塞子", "plug"], ["挂铃", "bell"]]:
		_keys.append({"at": "", "pos": Vector2.ZERO, "flag": str(all.flag), "kind": str(q[0]), "other": Vector2(INF, INF), "run": str(q[1]), "pic": {}, "pic_at": Vector2.ZERO, "by": self})

func _exit_tree() -> void:
	for a: Dictionary in _keys: area.actions.erase(a)
	if is_instance_valid(main):
		_stop_push()
		_stop_hang()
		_let_go()

static func _v(a: Array) -> Vector2:
	return Vector2(float(a[0]), float(a[1]))

func _feet() -> Vector2:
	return main.player.feet() - home

static func _in(box: Array, p: Vector2) -> bool:
	return p.x >= float(box[0]) and p.x <= float(box[2]) and p.y >= float(box[1]) and p.y <= float(box[3])

func _show_key(a: Dictionary, on: bool) -> void:
	if on == area.actions.has(a): return
	if on: area.actions.append(a)
	else: area.actions.erase(a)

# ================================================================ 它这会儿在干什么
func _frame() -> int:
	return int(_t / MS + 0.001)

func _len(n: String) -> int:
	if n == "探": return REACH * 2 + WAIT + 1
	return int(_clips[n].n)

func _play(n: String, from: int = 0) -> void:
	_act = n
	_t = from * MS
	match n:
		"听_朝下": _breathe("ear_low")
		"听_朝上": if _turns == 0: _breathe("ear_high")
		"转上去": _breathe("ear_up")
		"转下来": _breathe("ear_down")
		"听见_朝下", "探": _breathe("ear_sniff")
		"含住铃", "扣缸": pass
		_: _breathe("")

func _roaring() -> bool:
	return _act.begins_with("吼_")

## 顺着藤往下爬、扣缸，或者已经扣住了
func _leaving() -> bool:
	return gone or _act in LAST

## 听不听得见下头 / 姥姥家那头
func _hears(where: String) -> bool:
	if where == "home": return _act == "听_朝上"
	match _act:
		"听_朝下", "听见_朝下", "探": return true
		"转上去": return _frame() < int(all.deaf)
		"转下来": return _frame() >= int(all.back)
	return false

## 一段放完了接哪段
func _next() -> void:
	var over: bool = _frame() >= _len(_act)
	if not over: return
	match _act:
		"听_朝下":
			_rounds += 1
			if int(_vat.ring) >= int(all.vat.ring): _come()
			else: _play("转上去")
		"听见_朝下":
			_loud = 0.0
			if int(_vat.ring) >= int(all.vat.ring): _come()
			else: _play("听_朝下")
		"探":                                                          # 没有第三声
			if _angry != "": _roar(_angry)
			else: _play("转上去" if int(_vat.ring) == 0 else "听_朝下")
		"转上去":
			_turns = 0
			_play("听_朝上")
		"听_朝上":
			_turns += 1
			_play("听_朝上" if _turns < int(all.up) else "转下来")
		"转下来":
			_play("听_朝下")
			_drop = -1.0
		"吼_朝上": _play("转下来", 3)
		"吼_朝下", "吼_水帘台": _play("转上去")                        # 吹完就转上去：她爬起来正好有一段它听不见的时候
		"爬下来": if _end == "扣缸" or fposmod(_next_hit() - 2.0, float(all.vat.every)) < 0.05: _play(_end)      # 含住铃那段第 2 秒铃响一声，等水滴对上了再开始

## 缸底下一直响：爬下去。这一刻就记进存档，看不看完都算
func _come(from: int = 0) -> void:
	_play("爬下来", from)
	_stop_push()
	for a: Dictionary in _keys: _show_key(a, false)
	_stop_hang()
	_cam = from * MS
	_cam_back = false
	if _bell:
		_end = "含住铃"
		law.eco.drop(str(all.bell.item), 1, true)
		main.open_up(str(all.bell.flag))
	main.open_up(str(all.flag))

func _cue(was: int) -> void:
	var now: int = mini(_frame(), _len(_act) - 1)
	var book: Dictionary = all.climb_sfx if _act == "爬下来" else all.grab_sfx if _act == "扣缸" else all.bell_sfx
	for i: int in range(was + 1, now + 1):
		if book.has(str(i)): _voice(str(book[str(i)]))
		var dust: Dictionary = all.dust[_act]
		if dust.has(str(i)): _puffs.append({"at": _v(dust[str(i)]), "t": 0.0})
		if _act == "爬下来" and i == 68 and is_instance_valid(_wall):                    # 尾巴也离开楼梯了，才走得过去
			_wall.queue_free()
			_wall = null
	if (_act == "扣缸" and now == _len(_act) - 1 or _act == "含住铃" and now >= int(all.bell.loop)) and not gone:
		gone = true
		_hang_vine()
		var f: Vector2 = _feet()
		if f.y > 1960.0 and f.y < 2090.0 and absf(f.x - 1215.0) < 200.0: law.let_see(Vector2(clampf(1240.0 - f.x, -60.0, 60.0), -66.0), 1.8)      # 还站在水帘台上：抬一眼，楼梯从头到脚空了，她还在画面底下

## 藤：从水帘台爬到楼梯上。它坐稳了才加，之前藤压着它
func _hang_vine() -> void:
	var x: float = float(all.vine.x)
	var top: Vector2 = home + Vector2(x, float(all.wall[3]) - 57.0)
	top.y = area.floor_y(top.x, top.y, 24.0)
	var bottom: Vector2 = home + Vector2(x, float(all.vine.bottom))
	bottom.y = area.floor_y(bottom.x, bottom.y, 24.0)
	var pts: Array[Vector2] = [top, bottom]
	var l: Dictionary = {"points": pts, "top": top, "bottom": bottom, "kind": "ladder", "requires": str(all.flag), "a": "", "b": "", "house": "", "grounded": true, "top_floor": true, "bottom_floor": true}
	area.ladders.append(l)
	area._file(area._ladders_at, l, top.x - 48.0, top.x + 48.0)

# ================================================================ 听她
## 她在哪一处听得见的地方；水帘底下、洞口、姥姥家门口都不在里头
func _place() -> String:
	var f: Vector2 = _feet()
	for n: String in ["ledge", "pool", "home"]: if _in(all[n], f): return n
	return ""

func _listen(dt: float) -> void:
	var p: CharacterBody2D = main.player
	var free: bool = not main.busy and not p.frozen and not p.carried
	var where: String = _place()
	if free and where == "ledge" and _feet().x > float(all.stair) and p.state == "ground" and not _roaring():       # 踩上楼梯脚了
		if _act in ["听_朝上", "转上去"]: _play("转下来", 0 if _act == "听_朝上" else 3 + int((_len("转上去") - 1 - _frame()) * 0.6))
		elif _act != "转下来": _scare("ledge")
		return
	var loud: bool = free and where != "" and _hears(where) and (p.state == "air" or p.state == "ground" and absf(p.velocity.x) > float(all.step))
	if _hand != 0 and not _vat.full and _vat.x > float(all.pool[0]) and _hears("pool"):                              # 推着空缸
		loud = true
		where = "pool"
	if not loud:
		_still += dt
		if _still >= float(all.calm): _loud = minf(_loud, 0.0)
		return
	_still = 0.0
	if _act == "听见_朝下" and _frame() < 3: return                    # 还是头一声
	_loud += dt
	if _loud < float(all.loud): return
	if _act == "探": _scare(where)
	elif _act == "听见_朝下" or where == "home" and _loud >= float(all.loud) * 2.0: _roar(where)
	elif where != "home":
		_loud = 0.0
		_play("听见_朝下")

## 有东西被碰响了（law.noise 转过来）：at 在哪响（世界坐标），far 传多远。水帘底下的照样盖着
func hear(at: Vector2, far: float) -> void:
	if not visible or _leaving() or _roaring(): return
	var f: Vector2 = at - home
	if f.distance_to(_v(all.flower)) > far or f.y > 1940.0 and f.x < float(all.pool[0]): return
	_other()

## 响的不是她（水滴、缸、碰响的东西）：也转过来听，可她得响够两声才算她的
func _other() -> void:
	if _act != "听_朝下": return
	_play("听见_朝下")
	_loud = -float(all.loud)

## 缸或者铃响了一下，它听得见的时候：头一声转过来，第二声探身子，第三声下来
func _rung() -> void:
	match _act:
		"听_朝下": _other()
		"听见_朝下": _lean()
		"探": if int(_vat.ring) >= int(all.vat.ring) and _angry == "": _come(_leant())

## 图还在后台读，就先不探，照旧数满了再下来
func _lean() -> void:
	if _pics.get("爬下来") == null or _pics.get("藤_爬的时候") == null: return
	var f: int = _frame()
	_play("探", 4 if f >= 2 and f < 10 else 0)                          # 喇叭已经朝下了，从朝下的那格接
	_angry = ""
	_loud = -float(all.loud)

## 探到「爬下来」第几格了：放过去、搭着、倒着放回来
func _leant() -> int:
	var f: int = _frame()
	if f > REACH and f < REACH + WAIT: return REACH + [0, 1, 1, 0][(f - REACH) % 4]      # 搭着藤试两下，不是定住
	return f if f <= REACH else maxi(REACH - maxi(f - REACH - WAIT, 0), 0)

## 探着身子的先收回去再吹
func _scare(where: String) -> void:
	if _act != "探": return _roar(where)
	if _angry != "": return
	_angry = where
	if _frame() < REACH + WAIT: _t = (REACH + WAIT + REACH - _leant()) * MS

func _roar(where: String) -> void:
	var from: int = 2 if _act == "听见_朝下" and _frame() >= 1 and _frame() <= 8 else 0      # 已经探过来了，从探着的那格接
	_where = where
	_loud = 0.0
	_angry = ""
	_play("吼_" + str(ROARS[where]), from)

## 吸的那半秒她还在它听得见的地方，就跑不掉了
func _catch() -> void:
	var p: CharacterBody2D = main.player
	var i: int = _frame()
	if not _her.is_empty() or i < 6 or i > 18 or main.busy or p.carried or p.frozen and _hand == 0: return
	if _place() != _where or p.state == "climb": return
	var pushing: bool = _hand != 0
	_stop_push()
	if (pushing or absf(_feet().x - float(_vat.x)) < 40.0) and not _vat.full and _where == "pool": _vat.slide = minf(float(_vat.x) + float(all.vat.back), float(all.vat.max))
	var a: Vector2 = _feet()
	var b: Vector2 = Vector2(maxf(minf(a.x + float(all.push), float(all.far)), a.x), a.y) if _where == "pool" else _v(all.to[_where])
	if _where == "pool": b.y = float(all.vat.y)
	b.y = area.floor_y(home.x + b.x, home.y + b.y, 40.0) - home.y
	_her = {"t": 0.0, "a": a, "b": b, "up": false, "down": false, "roll": _where != "pool" or b.x <= float(all.far) + 0.5}      # 挨着台阶口的不滚：坐着那几格要左右四十来像素的平地
	blown_n += 1
	main.busy = true
	p.look.cancel_hide()
	p.locked = false
	p.frozen = true
	p.velocity = Vector2.ZERO
	p.facing = 1 if _where == "ledge" else -1                                # 朝着风来的那边

func _carry_her(dt: float) -> void:
	var p: CharacterBody2D = main.player
	if not _her.up:                                                  # 还在吸：站着站不稳
		if _roaring() and _frame() < 11:
			if p.look.has_method("sucked"): p.look.sucked()          # 大衣和帽檐往它那边飘，一只手按帽子（look_hero.gd）
			return
		_her.up = true
		_her.a = _feet()
		p.carried = true
		p.carry_fn = Callable()
	_her.t += dt
	var a: Vector2 = _her.a
	var b: Vector2 = _her.b
	var fly: float = float(all.fly)
	var k: float = clampf(float(_her.t) / fly, 0.0, 1.0)
	var e: float = 1.0 - pow(1.0 - k, 1.8)
	p.position = home + a.lerp(b, e) - Vector2(0, float(all.arc) * sin(PI * e) + 0.5)
	var sat: float = float(_her.t) - fly
	var rolls: bool = _her.roll and p.look.has_method("tumbled")                   # 滚半圈坐住、扶正帽子再起来（look_hero.gd）
	if rolls and sat > 0.0: p.position.x += -p.facing * float(all.slide) * (1.0 - pow(1.0 - minf(sat / 0.4, 1.0), 2.0))      # 往后滑一点
	if k >= 1.0:
		if not _her.down:
			_her.down = true
			law.sfx("pat")
			_puffs.append({"at": b, "t": 0.0})
		if rolls: p.look.tumbled()
	p.look.tick(dt)
	var up: bool = rolls and sat > float(all.early) and (p._held("left") or p._held("right") or p._held("jump") or p._held("hide"))      # 坐起来了，按方向、跳、躲都能提前起来
	if up or sat >= float(all.daze if rolls else all.plain): _let_go()

func _let_go() -> void:
	if _her.is_empty(): return
	var p: CharacterBody2D = main.player
	if _her.up:
		p.carried = false
		p.carry_fn = Callable()
		p.place(p.position)
	p.frozen = false
	main.busy = false
	_her = {}
	_loud = 0.0

# ================================================================ 缸
func why_not(_a: Dictionary) -> String:
	return ""

func moving_hold() -> bool:
	return _hand != 0

func action_rect_at(what: String) -> Rect2:
	if what == "bell": return Rect2(home + Vector2(float(all.bell.x)-10, float(all.bell.y)-6), Vector2(20,26))
	return Rect2(home + Vector2(roundf(_vat.x)-17, _vat_top()), Vector2(34,40))

func run(what: String) -> bool:
	if _leaving() or not _her.is_empty() or _hand != 0 or _hang >= 0.0 or float(_vat.slide) >= 0.0: return false
	if what == "bell":
		if _muffled():
			law.sfx("pat")
			main.open_up(str(all.bell.clear))
			return true
		_hang = 0.0
		main.player.frozen = true
		if main.player.look.has_method("hang_up"): main.player.look.hang_up(home + Vector2(float(all.bell.x), float(all.bell.y)))
		return true
	if what == "plug":
		if not _vat.full: return false
		_vat.full = false
		_vat.spill = float(all.vat.spill)
		_vat.ring = 0
		_over = VAT_WATER.OVER
		if main.player.look.has_method("reach"):
			main.player.look.reach(home + Vector2(float(_vat.x)+11,float(all.vat.y)-6),0.08)
		law.sfx("pat")
		return true
	_hand = -1 if what == "west" else 1
	main.player.frozen = true                                        # 按住一直推，松手就停
	return true

func _stop_push() -> void:
	if _hand == 0: return
	_hand = 0
	main.player.lead = 0
	main.player.frozen = false

func _push(dt: float) -> void:
	var p: CharacterBody2D = main.player
	var v: Dictionary = all.vat
	if not main.act_held() or p.state != "ground" or p.stun > 0.0 or main.busy: return _stop_push()
	var speed: float = float(v.full if _vat.full else v.empty)
	var stand: float = home.x + float(_vat.x) - _hand * float(v.beside)
	p.lead = _hand
	p.facing = _hand
	if absf(p.position.x - stand) > 1.5:                             # 先走到缸跟前
		p.position.x = move_toward(p.position.x, stand, 60.0 * dt)
		p.velocity.x = 0.0
		return
	var x: float = clampf(float(_vat.x) + _hand * speed * dt, float(v.min), float(v.max))
	var moved: bool = x != float(_vat.x)
	_vat.x = x
	p.position.x = home.x + x - _hand * float(v.beside)
	p.velocity.x = _hand * speed if moved else 0.0
	if not moved: return _stop_push()
	if p.look.has_method("pushing"): p.look.pushing(_hand, speed)      # 压低身子顶着缸走（look_hero.gd）
	if _vat.full: return
	_clank -= dt
	if _clank <= 0.0:
		_clank = 0.35
		law.sfx("clay_bell")

# ---------------------------------------------------------------- 铃
func _has_bell() -> bool:
	return law.eco != null and law.eco.count(str(all.bell.item)) > 0

## 手里只剩塞了布的那只
func _muffled() -> bool:
	return main.flag(str(all.bell.stuffed)) and not main.flag(str(all.bell.clear)) and law.eco.count(str(all.bell.item)) == 1

func _stop_hang() -> void:
	if _hang < 0.0: return
	_hang = -1.0
	main.player.frozen = false

func _tick_bell(dt: float) -> void:
	_swing.y += (-90.0 * _swing.x - 3.0 * _swing.y) * dt
	_swing.x += _swing.y * dt
	if _lost >= 0.0:
		_lost += dt
		if _lost > 0.45: _lost = -1.0
	if _bell and not _leaving() and not _has_bell(): _bell = false      # 铃还算在包里，包里没了就没了
	if _hang < 0.0: return
	var was: float = _hang
	_hang += dt
	var at: float = float(all.bell.jingle)
	if was < at and _hang >= at:
		_bell = true
		_swing.y = 40.0
		_vat.ring = 0
		_voice("ear_jingle")
		if _hears("pool"):                                            # 正朝着下头听
			_shaken = true
			_scare("pool")
	if _hang >= float(all.bell.sec): _stop_hang()

## 风起来，铃被吹下来，回到她手里
func _shake_off() -> void:
	if not _shaken: return
	_shaken = false
	if not _bell: return
	_bell = false
	_lost = 0.0
	_vat.ring = 0
	_voice("ear_jingle")

func _taken() -> bool:                                               # 铃已经在它嘴里了
	return _end == "含住铃" and _act == "含住铃" and (gone or _frame() >= int(all.bell.taken))

func _drip_t() -> float:
	return fposmod(main.clock, float(all.vat.every))

func _vat_top() -> float:
	return float(all.vat.y) - 40.0

func _under() -> bool:
	return absf(float(_vat.x) - float(all.vat.under)) <= float(all.vat.reach)

static func _fall(h: float) -> float:                               # 掉 h 像素要几秒
	return sqrt(2.0 * h / 700.0)

## 水滴打在哪个高度：铃、缸沿、地上
func _drip_y() -> float:
	if _bell or _end == "含住铃": return float(all.bell.y)
	return _vat_top() if _under() else float(all.vat.y)

## 还有几秒下一滴打到
func _next_hit() -> float:
	var every: float = float(all.vat.every)
	return every - fposmod(main.clock - _fall(_drip_y() - float(all.vat.top)), every)

## 这一帧有一滴打下来了
func _fell() -> bool:
	var n: int = floori((main.clock - _fall(_drip_y() - float(all.vat.top))) / float(all.vat.every))
	if n <= _beat: return false # 缸离开后落点变低，已经敲过缸沿的那滴不再敲地面
	_beat = n
	return true

## 它下来的路上、含住以后，水还在滴
func _keep_ringing() -> void:
	if not _fell(): return
	if _end == "扣缸":
		if _act == "爬下来" or _frame() < 8: law.sfx("clay_bell")
		return
	if _taken(): _voice("ear_bell_in", -5.0)
	else:
		_swing.y += 14.0
		_voice("ear_bell")

func _tick_vat(dt: float) -> void:
	var opening: float = float(all.vat.spill) - float(_vat.spill)
	if opening < PULL and opening + dt >= PULL and visible: law.sfx("splash_in")
	_vat.spill = maxf(float(_vat.spill) - dt, 0.0)
	if float(_vat.slide) >= 0.0:
		_vat.x = move_toward(float(_vat.x), float(_vat.slide), 110.0 * dt)
		if _vat.x == _vat.slide: _vat.slide = -1.0
	var far: bool = absf(_mid.x - float(_vat.x)) > float(all.vat.fill) or absf(_mid.y - float(all.vat.y)) > float(all.vat.fill)
	if far and not _vat.full and int(_vat.ring) == 0: _vat.full = true
	var fell: bool = _fell()
	if _bell:
		if not fell or _shaken or _hang >= 0.0: return
		_vat.ring = int(_vat.ring) + 1
		_swing.y += 14.0
		_voice("ear_bell")
		_rung()
		return
	_over += dt
	if fell and _vat.full and _under(): _over = 0.0
	if not _under() or _vat.full or _hand != 0:
		_vat.ring = 0
		return
	if not fell or float(_vat.spill) > 0.0: return
	_vat.ring = int(_vat.ring) + 1
	law.sfx("clay_bell")
	_rung()                                                          # 朝上听着的听不见，转下来再说

func _show_keys() -> void:
	var on: bool = not _leaving() and _her.is_empty() and _hand == 0 and _hang < 0.0 and float(_vat.slide) < 0.0 and not main.busy
	var v: Dictionary = all.vat
	var y: float = float(v.y)
	var x: float = _vat.x
	var side: float = float(v.beside)
	_keys[0].pos = home + Vector2(x + side, y)
	_keys[1].pos = home + Vector2(x - side, y)
	# 塞子在东侧。推到底站在 x+20，松手后原地就该够得着。
	_keys[2].pos = home + Vector2(x + 10.0, y)
	_show_key(_keys[0], on and x > float(v.min) + 1.0 and not (_vat.full and _under()))
	_show_key(_keys[1], on and x < float(v.max) - 1.0)
	_show_key(_keys[2], on and _vat.full)
	_keys[3].pos = home + Vector2(float(all.bell.x), y)
	var ring_: bool = on and not _bell and _lost < 0.0 and int(_vat.ring) == 0 and _has_bell()
	if ring_: _keys[3].kind = "抽掉布" if _muffled() else "挂铃"
	_show_key(_keys[3], ring_)

# ================================================================ 镜头
## 镜头挪开多少（law.gd 每帧来问，它那边有弹簧，这里给的是要去的地方）
func look() -> Vector2:
	var q: Dictionary = all.cam
	var p: Vector2 = main.player.position
	var f: Vector2 = p - home
	if absf(f.x - 1200.0) > 700.0 or absf(f.y - 1900.0) > 500.0: return Vector2.ZERO
	var now: Vector2 = main._cam_at(p) - home                        # 本来要去的左上角
	if _cam >= 0.0 and not _cam_back:
		var k: float = smoothstep(0.0, float(q.sec), _cam - float(q.start) * MS)
		return Vector2(float(q.left), lerpf(float(q.from), float(q.to), k)) - now
	if _leaving() or f.y < 1960.0 or f.y > 2090.0: return Vector2.ZERO
	var w: float = smoothstep(float(q.zone[0]) - 50.0, float(q.zone[0]), f.x) * (1.0 - smoothstep(float(q.zone[1]), float(q.zone[1]) + 30.0, f.x)) * smoothstep(1960.0, 2000.0, f.y)
	return Vector2(0, minf(float(q.lift) - now.y, 0.0) * w)

func _tick_cam(dt: float) -> void:
	if _cam < 0.0 or _cam_back: return
	_cam += dt
	if _cam > float(all.cam.start) * MS + float(all.cam.sec): _cam_back = true
	for k: String in ["left", "right", "up", "down", "jump", "hide", "interact"]: if main.player._tapped(k): _cam_back = true
	if _cam > 0.5 and main.player.axis() != 0: _cam_back = true       # 一直按着方向键的

# ================================================================ 每帧
func _physics_process(dt: float) -> void:
	for u: Dictionary in _puffs: u.t += dt
	_puffs = _puffs.filter(func(u: Dictionary) -> bool: return float(u.t) < 0.8)
	if _wind >= 0.0:
		_wind += dt
		if int(_wind / MS) >= _len("风_%s_人后头" % _wind_of): _wind = -1.0
	if not _her.is_empty(): _carry_her(dt)
	_tick_voices(dt)
	if gone:
		if visible and _end == "含住铃": _keep_ringing()
		return
	_mid = area.origin + main.VIEW / 2.0 - home
	if not visible and not _leaving():                                # 她走远了：停在原地，回来接着听
		_stop_push()
		_stop_hang()
		_tick_vat(dt)
		return
	var was: int = _frame()
	_t += dt
	if _leaving():
		_tick_cam(dt)
		_tick_bell(dt)
		_keep_ringing()
		if not _taken(): _watch_water()
		if _end == "扣缸": _vat.x = move_toward(float(_vat.x), float(all.vat.under), 4.0 * dt)      # 图里扣的那只正好在水滴底下，差几像素慢慢挪正
		_vat.spill = maxf(float(_vat.spill) - dt, 0.0)
		_cue(was if was > 0 or _t > dt else -1)
		_next()
		return
	if _hand != 0: _push(dt)
	_tick_bell(dt)
	_tick_vat(dt)
	if _leaving(): return                                            # 第三声，下来了
	if _act == "探":                                                  # 爪子离开台阶、放回台阶
		if was < 10 and _frame() >= 10 or was <= REACH * 2 + WAIT - 10 and _frame() > REACH * 2 + WAIT - 10: _voice("wood_knock")
	_teach(dt)
	_watch_water()
	if _roaring():
		if was < 6 and _frame() >= 6:
			_wind = 0.0
			_wind_of = str(ROARS[_where])
			_voice("ear_roar", 6.0)
		if was < 11 and _frame() >= 11: _shake_off()
		_catch()
	else: _listen(dt)
	_next()
	_show_keys()

## 崖沿上掉下来两滴，和缸上那滴一个快慢。嗒，它整个转过来听；嗒，它探出身子，爪子往藤上伸。没有第三声，收回去
func _teach(dt: float) -> void:
	var q: Dictionary = all.drip
	if _drop < 0.0:
		if _act == "听_朝下" and _rounds % int(q.every) == 0 and _t >= float(q.when) and _t - dt < float(q.when) and int(_vat.ring) == 0:
			_drop = 0.0
			_rounds += 1
		return
	var hit: float = _fall(float(q.y) - float(q.top))
	var was: float = _drop
	_drop += dt
	for k: int in 2:
		var at: float = hit + k * float(all.vat.every)
		if was >= at or _drop < at: continue
		law.sfx("water_drop")
		if k == 0: _other()
		elif _act == "听见_朝下" and _loud <= 0.0: _lean()
	if _drop > hit + float(all.vat.every) + 0.4: _drop = -1.0

# 漫水时给右侧塞子让出位置。水滴把缸或铃敲响后，顺着声音抬头看机器。
func _watch_water() -> void:
	var p: CharacterBody2D = main.player
	var f := _feet()
	if (p.frozen and _hang < 0.0) or p.carried or p.state != "ground" or main.busy or absf(p.velocity.x) > 2.0 or absf(f.y - float(all.vat.y)) > 5.0: return
	if not p.look.has_method("stand_aside") or p.look.disguised(): return
	var gap: float = f.x - float(_vat.x)
	var hook := float(all.bell.x)
	if absf(f.x-hook) < 17.0 and (_bell or _hang >= 0.0 or _lost >= 0.0):
		# 帽檐别遮住铃铛。挂铃和等水滴时保持同一侧，吹下来也落回手边。
		p.look.stand_aside(home.x + hook - p.facing * (39.0 if _leaving() else 26.0))
	elif _leaving() and absf(f.x-hook) < 32.0:
		# 藤上的机器贴着缸口下来，留出喇叭和木塞的位置。
		p.look.stand_aside(home.x + hook + (39.0 if f.x >= hook else -39.0))
	elif _under() and gap > 0.0 and gap <= 25.0:
		var room := 52.0 if _vat.spill > 0.0 else 40.0
		p.look.stand_aside(home.x + float(_vat.x) + room)
	if int(_vat.ring) > 0 and absf(f.x - float(all.vat.under)) < 90 and _act in ["听见_朝下", "探", "爬下来"]:
		p.look.gaze(home + _v(all.flower))

# ================================================================ 它的声音
## 她离它多远，几分贝。远了听不见
func _db() -> float:
	var q: Dictionary = all.voice
	var d: float = _feet().distance_to(_v(q.at))
	if d > float(q.far): return -80.0
	return lerpf(float(q.db), float(q.faint), clampf((d - float(q.near)) / (float(q.far) - float(q.near)), 0.0, 1.0))

func _voice(n: String, more: float = 0.0, breath: bool = false) -> void:
	if not n.begins_with("ear_"):
		law.sfx(n)
		return
	var path: String = "res://planets/audio/sfx/%s.wav" % n
	if DisplayServer.get_name() == "headless" or not ResourceLoader.exists(path) or _db() <= -80.0: return
	var a: AudioStreamPlayer = AudioStreamPlayer.new()
	a.stream = load(path)
	a.volume_db = _db() + more
	add_child(a)
	a.play()
	_voices.append({"node": a, "more": more, "k": 1.0, "to": 1.0, "breath": breath})

## 换一口气：上一口慢慢收掉，新的接着起来。"" = 只收
func _breathe(n: String) -> void:
	for u: Dictionary in _voices: if u.breath: u.to = 0.0
	if n != "" and visible: _voice(n, 0.0, true)

func _tick_voices(dt: float) -> void:
	if _voices.is_empty(): return
	var db: float = _db()
	for u: Dictionary in _voices:
		var a: AudioStreamPlayer = u.node
		u.k = move_toward(float(u.k), float(u.to), dt / 0.2)
		a.volume_db = db + float(u.more) + linear_to_db(maxf(float(u.k), 0.0001))
		if u.k <= 0.0 or not a.playing: a.queue_free()
	_voices = _voices.filter(func(u: Dictionary) -> bool: return not u.node.is_queued_for_deletion())

# ================================================================ 画
func _process(_dt: float) -> void:
	var mid: Vector2 = area.origin + main.VIEW / 2.0 - home
	var far: float = maxf(absf(mid.x - 1220.0), absf(mid.y - 1880.0))
	visible = far < float(all.near)
	_fetch(far)
	if visible:
		queue_redraw()
		_fore.queue_redraw()

## 图走近才读，后台读，走远放掉。清掉那几张等缸推过来才读，探身子要用「爬下来」，早一点读；已经清掉的只要扣着缸的和藤
func _fetch(far: float) -> void:
	if far > 1600.0:
		_pics.clear()
		return
	if far > 1200.0: return
	for n: String in _clips:
		var want: bool = (n == _end or n == "藤_荡回去") if gone else (not n in LAST or n in ["爬下来", "藤_爬的时候"] or _leaving() or (_has_bell() if n == "含住铃" else float(_vat.x) < 1250.0 or not _vat.full or n != "扣缸" and _has_bell()))
		if not want:
			if gone: _pics.erase(n)
			continue
		if _pics.get(n) != null: continue
		var path: String = KIT + n + ".png"
		if not _pics.has(n):
			_pics[n] = null
			ResourceLoader.load_threaded_request(path)
		elif ResourceLoader.load_threaded_get_status(path) == ResourceLoader.THREAD_LOAD_LOADED: _pics[n] = ResourceLoader.load_threaded_get(path)

func _put(n: String, i: int, on: CanvasItem = null, shift: Vector2 = Vector2.ZERO) -> void:
	var pic: Texture2D = _pics.get(n)
	if pic == null: return
	if on == null: on = self
	var q: Dictionary = _clips[n]
	i = clampi(i, 0, int(q.n) - 1)
	var size: Vector2 = _v(q.cell)
	var cols: int = int(q.cols)
	var at: Vector2 = _v(q.at[i if q.at.size() > 1 else 0])
	on.draw_texture_rect_region(pic, Rect2(at + shift, size), Rect2(Vector2(i % cols, i / cols) * size, size))

func _draw_fore() -> void:
	if _wind >= 0.0: _put("风_%s_人前头" % _wind_of, int(_wind / MS), _fore)
	for u: Dictionary in _puffs: _puff(u)
	if _lost >= 0.0 and _bell_pic != null:                            # 吹下来的铃，落回她手里
		var k: float = clampf(_lost / 0.45, 0.0, 1.0)
		var a: Vector2 = Vector2(float(all.bell.x) - 5.0, float(all.bell.y))
		var hand := _feet() + Vector2(-5, -26)
		if main.player.look.has_method("aside"): hand.x += main.player.look.aside()
		_fore.draw_texture(_bell_pic, (a.lerp(hand, k) + Vector2(0, -14.0 * sin(PI * k))).round())

func _draw() -> void:
	var i: int = _frame()
	if _end == "含住铃" or not gone and (_act != "扣缸" or i < 8): _draw_vat()
	if not (_end == "扣缸" and (_act == "扣缸" and i >= 8 or gone)): _draw_drop(float(all.vat.under), float(all.vat.top), _drip_y(), _drip_t())
	if _bell and not _taken(): _draw_bell(float(all.bell.y))
	var down: bool = _act == "爬下来" or _act == "探"
	if _act == "探": i = _leant()
	if down: _put("藤_爬的时候", i)
	elif _act in ["扣缸", "含住铃"]: _put("藤_荡回去", i)
	else: _put("藤_没压着", int(main.clock / MS) % _len("藤_没压着"))
	if down:
		for j in _kit.tread[mini(i, _kit.tread.size() - 1)]: _put("踏板_压弯", int(j))
	elif not _act in ["扣缸", "含住铃"]:
		for j: int in range(2, 12): _put("踏板_压弯", j)
	if _wind >= 0.0: _put("风_%s_人后头" % _wind_of, int(_wind / MS))
	if _act == "含住铃" and i >= int(all.bell.loop): i = int(all.bell.loop) + int(fposmod(-_next_hit(), float(all.vat.every)) / MS + 0.001) % 12
	_put("爬下来" if down else _act, i)
	if _taken(): _draw_cord(float(all.bell.mouth), 0.0)
	if not _leaving() and _drop >= 0.0:
		for k: int in 2:
			var t: float = _drop - k * float(all.vat.every)
			if t >= 0.0: _draw_drop(float(all.drip.x), float(all.drip.top), float(all.drip.y), t)

func _draw_vat() -> void:
	var v: Dictionary = all.vat
	var x: float = roundf(float(_vat.x))
	_put("缸", int(main.clock * 3.0) % 2 if _vat.full else 2, null, Vector2(x - float(v.under), 0))
	if _vat.full:
		VAT_WATER.seep(self, x - 17.0, float(v.y), main.clock)
		VAT_WATER.over(self, x - 17.0, float(v.y), _over)
	# 木塞用短绳拴在缸耳上。拔出来先向外弹，再摆回洞口上方，缸移动时也跟着走。
	var hole := Vector2(x+11, float(v.y)-7)
	var plug := hole
	var u: float = float(v.spill) - float(_vat.spill) - PULL
	if not _vat.full:
		var swing := maxf(0.0, u)
		plug += Vector2(5.0*smoothstep(0.0,0.12,swing) + 8.0*sin(swing*18.0)*exp(-5.5*swing),
			-6.0*smoothstep(0.0,0.14,swing) - 3.0*sin(swing*16.0)*exp(-4.0*swing)).round()
	draw_texture_rect_region(STOPPER,Rect2(hole-Vector2(5,7),Vector2(16,14)),Rect2(0,0,16,14))
	draw_rect(Rect2(hole+Vector2(1,-15),Vector2(5,4)),Color("2b1a13"))      # 缸上的小泥耳，绳就拴在它上头
	draw_rect(Rect2(hole+Vector2(2,-14),Vector2(3,2)),Color("8a5230"))
	draw_rect(Rect2(hole+Vector2(2,-14),Vector2(2,1)),Color("c08040"))
	PIXEL_DRAW.line(self,hole+Vector2(3,-12),plug+Vector2(3,0),1,CORD[0])
	draw_texture_rect_region(STOPPER,Rect2(plug-Vector2(5,7),Vector2(16,14)),Rect2(16,0,16,14))
	if float(_vat.spill) > 0.0 and u>=0.0:
		var k: float = float(_vat.spill) / (float(v.spill)-PULL)
		for j: int in 13:
			var y: float = hole.y + j * j * 0.045
			if y > float(v.y): break
			draw_rect(Rect2(x + 11.0 + roundf(j * (0.4 + 0.8 * k)), roundf(y), 2, 1 if k < 0.4 else 2), WATER[2 if (j + int(main.clock * 20.0)) % 5 == 0 else 1])
		draw_rect(Rect2(x + 12.0, float(v.y) - 1.0, roundf(8.0 + 22.0 * minf((1.0 - k) * 2.0, 1.0)), 1), WATER[1])

## 绳子从崖沿垂到 y，底下偏出去 off。最后一格正好偏 off，铃就挂在那一列
func _draw_cord(y: float, off: float) -> void:
	var top: float = float(all.bell.top)
	var n: int = int(y - top)
	for j: int in n: draw_rect(Rect2(float(all.bell.x) + roundf(off * pow(float(j) / maxi(n - 1, 1), 1.4)), top + j, 1, 1), CORD[0 if j % 4 == 0 else 1])

func _draw_bell(y: float) -> void:
	var off: float = clampf(_swing.x, -5.0, 5.0)
	_draw_cord(y, off)
	if _bell_pic != null: draw_texture(_bell_pic, Vector2(float(all.bell.x) - 5.0 + roundf(off), y))

## 一滴水从 top 掉到 y，溅两点
func _draw_drop(x: float, top: float, y: float, t: float) -> void:
	var hit: float = _fall(y - top)
	# 滴水先在崖边聚起来，落地的水洼留到下一滴。进空缸时涟漪沿缸口走。
	var floor_hit := y == float(all.vat.y)
	if floor_hit:
		draw_rect(Rect2(x-10,y-1,21,1),WATER[0])
		draw_rect(Rect2(x-6,y-2,11,1),WATER[1])
	if t < hit:
		var tip := minf(y-1.0,roundf(top + 350.0*t*t))
		var length := 3 if t < 0.15 else 6
		draw_rect(Rect2(x-1,tip-length+1,3,length),WATER[0])
		draw_rect(Rect2(x,tip-length,1,length),WATER[2])
		draw_rect(Rect2(x+1,tip-2,1,2),WATER[1])
		return
	var u := t-hit
	if t > float(all.vat.every)-0.32 and t < float(all.vat.every):
		draw_rect(Rect2(x-1,top-2,3,3),WATER[1])
		draw_rect(Rect2(x,top-1,1,2),WATER[2])
	if u > 0.38: return
	for side in [-1,1]:
		var dx: float = side*roundf(1.0+26.0*u)
		var dy := roundf(-65.0*u+200.0*u*u)
		if dy < 0.0: draw_rect(Rect2(x+dx,y+dy,1,2),WATER[2])
		if floor_hit: draw_rect(Rect2(x+dx-1,y-2,3,1),WATER[2])
		elif not _vat.full and y==_vat_top():
			var rim: float = roundf(_vat.x)+side*minf(11,roundf(52*u))
			draw_rect(Rect2(rim-2,y,4,1),Color(WATER[2],1.0-u/0.38))

static func _r(i: int) -> float:
	return fposmod(sin(i * 12.9898 + 4.1) * 43758.5453, 1.0)

## 一蓬土：贴着地往两边摊，慢慢没了
func _puff(u: Dictionary) -> void:
	var at: Vector2 = u.at
	var k: float = float(u.t) / 0.8
	for i: int in 14:
		var side: float = -1.0 if i % 2 == 0 else 1.0
		if _r(i + 30) < (k - 0.35) * 1.6: continue
		var q: Vector2 = Vector2(side * (3.0 + (10.0 + 16.0 * _r(i)) * (1.0 - pow(1.0 - k, 2.0))), -1.0 - 9.0 * _r(i + 9) * sin(PI * minf(k * 0.8 + 0.1, 1.0)))
		var s: float = 3.0 if k < 0.4 and i % 3 == 0 else 2.0
		_fore.draw_rect(Rect2((at + q).round(), Vector2(s, s - 1.0)), DUST[i % 2])
