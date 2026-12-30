class_name Hero
extends Node2D
## 主角（穿大衣、戴帽子的章鱼怪）的走路（2026-12-24）。
## 作者：「现在的移动最好能够做到六只脚是真的会往前找的，参考红怪那种移动」。
##
## 不放走路帧：六条触手每一帧现算。每条自己轮流做三件事
##   扒住 GRIP   触手尖钉在世界里的一点上，一点不滑；身子往前走，它被落在后面
##   去找 REACH  落得太远就松开，朝前面打一扇射线，在真碰得到的地方里挑一个；先够到近一点的地方拍一下，再挪过去扒住
##   扑空 GROPE  前面什么都碰不到（坑、崖边）：伸在空中晃，过一会儿再找
## 身子一直匀速走，只有起步和停下有加减速；是触手去赶身子的节奏，不是身子等触手。身子多高看扒住的那几点有多高，慢慢升降，
## 所以上台阶、过沟、踩石头都不用另外画。
## 扒住的触手有重量：从大衣底下坠到地上，前半截悬着，后半截贴着地面躺平，不是拿尖儿点地。
## 帽子、头、大衣、手是 art/characters/hero/hero_small.png（tools/hero_art.py），盖在触手上面。
##
## 用法：solid_fn = func(p: Vector2) -> bool（世界里这一点是不是实的）；dir = -1 / 0 / 1；fast = 快走。position = 脚底。

const SHEET := preload("res://art/characters/hero/hero_small.png")
const FRAME := Vector2i(80, 72)
const FOOT := Vector2i(38, 66)
const SPEED := 72.0                 # 匀速（作者 12-24：「移动肯定是平均速度，不能说一顿一顿，最多就是起步和结束的时候会有一个启动速度」）
const START_TIME := 0.35            # 从停到匀速、从匀速到停各要多久
const STOP_TIME := 0.25
const FAST := 1.7
const REACH_MAX := 52.0             # 触手最长够多远
const REAR := 15.0                  # 落在根后面多远就该松开了
const CW := 184                     # 触手画布
const CH := 150
const CO := Vector2i(92, 100)       # 脚底在画布里的位置
const N := 12                       # 一条触手几个节点

enum { GRIP, REACH, GROPE }

# 皮肤色阶和 tools/hero_art.py 的 skin / pale 一致，暗到亮
const SKIN: Array[Color] = [Color8(74, 34, 52), Color8(107, 47, 60), Color8(140, 64, 64), Color8(169, 85, 63), Color8(194, 109, 75), Color8(215, 138, 94)]
const CUP := Color8(223, 165, 130)
const LIGHT := Vector3(-0.502, -0.622, 0.602)


class Leg:
	var root := Vector2.ZERO        # 根在大衣底下哪里（相对脚底，朝右时）
	var far := false                # 远排：暗一档，先画
	var want := 30.0                # 喜欢往前够多远，每条不一样
	var st := GRIP
	var tip := Vector2.ZERO
	var from := Vector2.ZERO
	var probe := Vector2.ZERO       # 先拍一下的地方
	var goal := Vector2.ZERO
	var t := 0.0
	var dur := 0.4
	var seed := 0.0
	var nodes := PackedVector2Array()


var solid_fn: Callable
var dir := 0
var fast := false
var facing := 1
var vel := 0.0
var legs: Array[Leg] = []
var bounds := Vector2(-INF, INF)    # 左右能走到哪
## 正篇里的用法（2026-12-25，作者：「从这里开始主角，就是换成我们的章鱼，从游戏的最开始就是」）：
## 剧情、镜头、过场认的还是 chen.gd 那个节点，章鱼只是它画出来的样子。puppet = true 时不自己走，每帧听 follow() 给的位置和朝向；
## 触手照样自己去找地方扒，所以走多快、上下台阶都还是现算的。
## 被抛在空中、趴在地上（carried）：脚够不着地，六条触手松松地拖在身子后面，高度也听外面的。
signal stepped(at: Vector2)         # 走着的时候有一条触手刚扒住地：脚下的灰、水花照这个放
var puppet := false
var lead: Callable                  # puppet 时每帧问一次：func() -> [脚底世界坐标, 朝向, 是不是被拎着, 转了几弧度, 地面多高]
var carried := false
var _to := Vector2.ZERO
var _to_face := 1
var _floor := NAN                   # 被拎着时外面说的地面在世界里多高（NAN = 不知道）
var _tilt := 0.0                    # 整个人被转了多少（外面转的是父节点），拖着的触手照这个找「下」
var _pos := Vector2.ZERO            # 脚底在世界里的哪一格（不 puppet 时就是 position）
## 跑步机（12-26 用户：「过场动画的时候，跑步动画失灵了」）：片头 CG、鹿带路那段原地循环里，晨的世界 x 是钉住的（chen.intro_run），
## 只有背景往后卷——puppet 的章鱼看不到位移，就站着不动被背景拖过去。belt = 外面说的「虚拟地已经走了多远」：
## 章鱼自己算的那套坐标（_x、触手扒的点、问地面）一律加上它，就是在一条一直往前的地上走；只有摆到画面上、往外报落脚点、算灯时减回来。
var belt := 0.0

var _y := 0.0
var _x := 0.0
var _vy := 0.0
var _goal_y := 0.0
var _clock := 0.0
var _idle_t := 0.0
var _next_feel := 1.2
var _walked := 0.0
var _anim_t := 0.0
var _rng := RandomNumberGenerator.new()
var _im := Image.create_empty(CW, CH, false, Image.FORMAT_RGBA8)
var _tex: ImageTexture
var _leg_spr := Sprite2D.new()
var _spr := Sprite2D.new()
var _coat := ShaderMaterial.new()
var _hem_x := 0.0                   # 下摆被甩出去多少（世界里的像素，右为正）
var _hem_v := 0.0
var _bob := 0.0                     # 身子被步子压下去多少
var _bob_v := 0.0
var _kick := 1.0
var _push := Vector2.ZERO           # 左、右两边的下摆被伸出去的触手顶起来多少（0..1）
var _vp := SubViewport.new()        # 触手 + 大衣先在这里合成一张，再整张打光（见「场景光」）
var _view := Sprite2D.new()
var _light := ShaderMaterial.new()
var _lamps: Array[Dictionary] = []  # [{at: 世界坐标, r, col}]
var _lamp_k := 0.0
var _lamp_repeat := 0.0
var _lamp_dir := Vector2.UP
var _lamp_col := Color.WHITE


func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_rng.seed = 7
	_tex = ImageTexture.create_from_image(_im)
	_vp.size = Vector2i(CW, CH)
	_vp.transparent_bg = true
	_vp.disable_3d = true
	_vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	_vp.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	add_child(_vp)
	_leg_spr.texture = _tex
	_leg_spr.centered = false
	_vp.add_child(_leg_spr)
	_spr.texture = SHEET
	_spr.centered = false
	_spr.region_enabled = true
	_coat.shader = preload("res://scripts/hero_coat.gdshader")
	_spr.material = _coat
	_vp.add_child(_spr)
	_light.shader = preload("res://scripts/hero_light.gdshader")
	_view.texture = _vp.get_texture()
	_view.centered = false
	_view.position = -Vector2(CO)
	_view.material = _light
	add_child(_view)
	place(position)


## 放到某处，六条触手就地扒好
func place(at: Vector2) -> void:
	_x = at.x
	_y = _drop(at.x, at.y - 60.0, 200.0)
	if is_nan(_y):                                                # 脚下没有地（还没放进场景、正在半空）：先待在原地
		_y = at.y
	_vy = 0.0
	_goal_y = _y
	vel = 0.0
	legs.clear()
	var xs := [-8.0, 0.0, 8.0, -6.0, 2.0, 9.0]
	var wants := [31.0, 38.0, 25.0, 34.0, 27.0, 40.0]
	for i in 6:
		var l := Leg.new()
		l.root = Vector2(xs[i], -18.0)
		l.far = i < 3
		l.want = wants[i]
		l.seed = i * 1.7
		var gx: float = _x + xs[i] * 2.6
		l.tip = Vector2(gx, _drop(gx, _y - 30.0, 80.0))
		if is_nan(l.tip.y):
			l.tip.y = _y
		l.nodes.resize(N)
		l.nodes.fill(l.tip)
		legs.append(l)
	for k in 30:
		for l in legs:
			_bend(l, 0.05)
	_place_node()


func _process(delta: float) -> void:
	if lead.is_valid():
		var to: Array = lead.call()
		belt = float(to[5]) if to.size() > 5 else 0.0
		follow(to[0] + Vector2(belt, 0.0), to[1], to[2], to[3], to[4])
	step(minf(delta, 0.05))
	_paint()


## 跑步机停了、外面把 belt 归零：自己那套坐标整体挪 dx（画出来一格不变，不会当成「被挪到别处」重新扒一遍）
func shift_x(dx: float) -> void:
	_x += dx
	_to.x += dx
	_pos.x += dx
	for l in legs:
		l.tip.x += dx
		l.from.x += dx
		l.probe.x += dx
		l.goal.x += dx
		for i in l.nodes.size():
			l.nodes[i].x += dx


## puppet：这一帧脚底该在世界里的哪、朝哪边、是不是被拎着 / 抛着 / 趴着（tilt = 整个人转了几弧度）
func follow(at: Vector2, face: int, carry := false, tilt := 0.0, floor_y := NAN) -> void:
	_floor = floor_y
	var jump := at.distance_to(Vector2(_x, _y)) > 40.0 or not puppet
	puppet = true
	_to = at
	_to_face = face
	_tilt = tilt
	if carry != carried:
		carried = carry
		if not carry:                                             # 落地：六条一条条去找地方扒
			_x = at.x
			_y = at.y
			_goal_y = _y
			_vy = 0.0
			for l in legs:
				l.st = GROPE
				l.t = 1.0 - l.seed * 0.06
				l.dur = 0.3
				l.goal = l.tip
	if carry:
		_x = at.x
		_y = at.y
	elif jump:                                                    # 被过场直接挪到别处：就地扒好，不拖着触手飞过去
		facing = face
		place(at)


# ===================================================================== 场景光
## 作者 12-25：「可以做一个游戏内的光照效果了，这个应该是根据不同场景有不同的效果……给游戏内角色加上一个符合对应颜色和气氛的光影 mask」。
## 只叠在画好的主角上面，不改原画：大衣和触手先在 _vp 里合成一张图，再整张过 scripts/hero_light.gdshader。
## 用法：进一个场景时 hero.set_light(Hero.light_for(房间名, room.json 的 env), 房间的 origin)；给 {} = 不要光照，和原画一模一样。
## 每个场景一套颜色、方向、强弱和灯的位置，都在 data/hero_light.json（键的意思写在它的 _note 和 shader 开头）。
const LIGHT_JSON := "res://data/hero_light.json"
const EYES: Array[Color] = [Color8(220, 150, 50), Color8(245, 201, 92)]   # 小人眼睛的两个颜色（tools/hero_art.py 的 iris），夜里不跟着暗
const CHEST := Vector2(0, -30)      # 拿哪一点去量离灯多远

static var _light_table := {}


## 这个场景的那一套：先按房间名找，没有再按 env 找，都没有就是 {}
static func light_for(room: String, env_name := "") -> Dictionary:
	if _light_table.is_empty():
		var j = JSON.parse_string(FileAccess.get_file_as_string(LIGHT_JSON))
		_light_table = j if j is Dictionary else {"_": 0}
	for k in [room, env_name]:
		var c = _light_table.get(k)
		if c is Dictionary:
			var out := {}
			var base = _light_table.get(str(c.get("like", "")))
			if base is Dictionary:
				out = base.duplicate()
			out.merge(c, true)
			return out
	return {}


func set_light(cfg: Dictionary, origin := Vector2.ZERO) -> void:
	_lamps.clear()
	_lamp_k = 0.0
	var on := not cfg.is_empty()
	_light.set_shader_parameter("on", on)
	if not on:
		return
	var d: Array = cfg.get("dir", [0.7, -0.7])
	_light.set_shader_parameter("amb", Color(str(cfg.get("amb", "#ffffff"))))
	_light.set_shader_parameter("amb_amt", float(cfg.get("amb_amt", 0.0)))
	_light.set_shader_parameter("key_col", Color(str(cfg.get("key", "#ffffff"))))
	_light.set_shader_parameter("key_amt", float(cfg.get("key_amt", 0.0)))
	_light.set_shader_parameter("key_dir", Vector2(d[0], d[1]))
	_light.set_shader_parameter("band", int(cfg.get("band", 2)))
	_light.set_shader_parameter("shade", float(cfg.get("shade", 0.0)))
	_light.set_shader_parameter("lamp_gain", float(cfg.get("lamp_gain", 0.2)))
	_light.set_shader_parameter("lamp_fill", float(cfg.get("lamp_fill", 0.35)))
	_light.set_shader_parameter("lamp_amt", 0.0)
	_light.set_shader_parameter("eye_a", EYES[0])
	_light.set_shader_parameter("eye_b", EYES[1])
	_lamp_repeat = float(cfg.get("repeat", 0.0))
	var col := Color(str(cfg.get("lamp", "#ffffff")))
	for l: Array in cfg.get("lamps", []):
		_lamps.append({"at": origin + Vector2(l[0], l[1]), "r": float(l[2]), "col": Color(str(l[3])) if l.size() > 3 else col})
	_update_light(1.0)


## 最近的那盏灯照到多少、在哪边。亮度慢慢跟（走进走出不跳），方向直接用（shader 里归到八个方向）
func _update_light(delta: float) -> void:
	if _lamps.is_empty():
		return
	var chest := (_pos - Vector2(belt, 0.0) if puppet else position) + CHEST
	var best := 0.0
	for l: Dictionary in _lamps:
		var d: Vector2 = l["at"] - chest
		if _lamp_repeat > 0.0:                                     # 横向循环的场景：灯每隔这么远再来一盏
			d.x = wrapf(d.x, -_lamp_repeat * 0.5, _lamp_repeat * 0.5)
		var k := clampf(1.0 - d.length() / l["r"], 0.0, 1.0)
		if k > best:
			best = k
			_lamp_dir = d
			_lamp_col = l["col"]
	best = minf(best * 2.0, 1.0)                                   # 走进灯圈一半就全亮
	_lamp_k = best if delta >= 1.0 else move_toward(_lamp_k, best, delta * 2.5)
	_light.set_shader_parameter("lamp_amt", _lamp_k)
	_light.set_shader_parameter("lamp_dir", _lamp_dir)
	_light.set_shader_parameter("lamp_col", _lamp_col)


# ===================================================================== 地面
func _solid(p: Vector2) -> bool:
	return not carried and bool(solid_fn.call(p))


## 从 y0 往下找第一个实的地方，返回紧贴着它上面的 y；找不到返回 NAN
func _drop(x: float, y0: float, reach: float) -> float:
	var y := y0
	while y < y0 + reach:
		if _solid(Vector2(x, y)):
			while _solid(Vector2(x, y - 1.0)) and y > y0 - 40.0:
				y -= 1.0
			return y - 1.0
		y += 1.0
	return NAN


## 从 a 朝 d 摸过去，碰到实的就停在它外面一格；够不着返回 Vector2.INF
func _feel(a: Vector2, d: Vector2, reach: float) -> Vector2:
	var p := a
	var s := 0.0
	while s < reach:
		var q := a + d * s
		if _solid(q):
			return p
		p = q
		s += 1.5
	return Vector2.INF


# ===================================================================== 走
func step(delta: float) -> void:
	_clock += delta
	if puppet:
		var v := (_to.x - _x) / maxf(delta, 0.001)
		vel = v if absf(v) > 4.0 else 0.0
		dir = signi(int(signf(vel)))
		fast = absf(vel) > SPEED * 1.25
		if carried:
			_limp(delta)
			_place_node()
			return
	if dir != 0:
		facing = dir
		_idle_t = 0.0
	else:
		_idle_t += delta
	if puppet:
		facing = _to_face
	var f := float(facing)
	# 前面有几条扒住了，就有多大力气
	var ahead := 0
	var busy := 0
	for l in legs:
		if l.st != GRIP:
			busy += 1
		elif (l.tip.x - _x) * f > 5.0:
			ahead += 1
	var top := SPEED * (FAST if fast else 1.0) * DevWarp.speed_mul()   # F6 面板勾了「快速移动」= ×3（没勾 / 正式版 = ×1）
	var goal_v := dir * top if busy < 6 else 0.0                   # 六条全扑空了才停
	if not puppet:
		vel = move_toward(vel, goal_v, top / (START_TIME if dir != 0 else STOP_TIME) * delta)
	var nx := clampf(_x + vel * delta, bounds.x, bounds.y)
	if puppet:
		_walked += absf(_to.x - _x)
		_x = _to.x
	elif _blocked(nx):
		vel = 0.0
	else:
		_x = nx
		_walked += absf(vel) * delta
	_height(delta)
	_place_node()
	# 谁落得最远谁先松开。留至少两三条扒着
	var limit := 4 if fast else 3
	var worst: Leg = null
	var worst_k := 0.0
	for l in legs:
		if l.st != GRIP:
			continue
		var r := _root(l)
		var lag := (r.x - l.tip.x) * f if dir != 0 else absf(l.tip.x - r.x) - 24.0
		var k := maxf(lag - (REAR if dir != 0 else 0.0), r.distance_to(l.tip) - REACH_MAX)
		if k > worst_k:
			worst_k = k
			worst = l
	if worst == null and dir != 0 and ahead < 2 and busy < limit:  # 前面没几条扒着：不等落后了，挑最靠后的一条先去够
		for l in legs:
			if l.st == GRIP and (worst == null or (l.tip.x - worst.tip.x) * f < 0.0):
				worst = l
	if worst != null and (busy < limit or worst_k > 9.0):
		_seek(worst, dir if dir != 0 else signi(int(_root(worst).x - worst.tip.x)))
	elif dir == 0 and busy == 0 and _idle_t > _next_feel:        # 站着也不老实：伸一条出去摸一摸
		_next_feel = _idle_t + _rng.randf_range(0.9, 2.4)
		var l: Leg = legs[_rng.randi_range(0, 5)]
		_seek(l, 1 if l.root.x * f > 0.0 else -1)
	var landed := 0
	for l in legs:
		var was := l.st
		_move_tip(l, delta)
		if was == REACH and l.st == GRIP:
			landed += 1
			if dir != 0:
				stepped.emit(l.tip - Vector2(belt, 0.0))
	_cloth(delta, landed)
	for l in legs:
		_bend(l, delta)


## 大衣是穿在这只章鱼身上的，不是架在上面的（作者 12-24：「仿佛大衣是站在移动的章鱼身上的」）：
## 每扒住一条触手，身子被压下去一点再弹回来，下摆被带着甩一下；走起来下摆往后拖，停下时往前荡过头再回来。
## 只动画面，不动 position：前进还是匀速的。
func _cloth(delta: float, landed: int) -> void:
	for i in landed:
		_bob_v += 26.0
		_hem_v += _kick * 13.0
		_kick = -_kick
	_bob_v += (-_bob * 210.0 - _bob_v * 15.0) * delta
	_bob = clampf(_bob + _bob_v * delta, -1.0, 2.0)
	var rest := -vel * 0.026 + sin(_clock * 1.3) * 0.7             # 站着也有一点风
	_hem_v += ((rest - _hem_x) * 95.0 - _hem_v * 8.0) * delta
	_hem_x = clampf(_hem_x + _hem_v * delta, -4.0, 4.0)
	# 哪边有触手伸得远，哪边的下摆角就被顶出去、掀起来一点（近排的算足，远排隔着一层算一半）
	var want := Vector2.ZERO
	for l in legs:
		var reach := l.tip.x - _root(l).x
		var k := clampf((absf(reach) - 12.0) / 26.0, 0.0, 1.0) * (0.5 if l.far else 1.0)
		if reach < 0.0:
			want.x = maxf(want.x, k)
		else:
			want.y = maxf(want.y, k)
	_push = _push.lerp(want, 1.0 - exp(-delta * 9.0))


## 挡在面前的墙：比大衣下摆还高出一截就过不去
func _blocked(nx: float) -> bool:
	var s := signf(nx - _x)
	return s != 0.0 and _solid(Vector2(nx + s * 11.0, _y - 40.0))


## 身子的高度：扒住的几点的平均，再保证大衣下摆不蹭到底下的石头
func _height(delta: float) -> void:
	var sum := 0.0
	var w := 0.0
	for l in legs:
		if l.st == GRIP:
			var k := 1.0 / (12.0 + absf(l.tip.x - _x))
			sum += l.tip.y * k
			w += k
	var goal := sum / w if w > 0.0 else _y + 60.0 * delta
	for ox in [-10.0, -5.0, 0.0, 5.0, 10.0, facing * 15.0, facing * 22.0, facing * 29.0]:
		var g := _drop(_x + ox, _y - 34.0, 60.0)
		if not is_nan(g):
			goal = minf(goal, g + 6.0)
	_goal_y = lerpf(_goal_y, goal, 1.0 - exp(-delta * 9.0))         # 先磨平再跟，上台阶是慢慢升上去的
	_vy += ((_goal_y - _y) * 130.0 - _vy * 22.0) * delta
	_y += _vy * delta
	if puppet:                                                    # 外面说的地面和触手摸到的差不了几格；差多了听外面的（电梯、被抱着走）
		_y = clampf(_y, _to.y - 9.0, _to.y + 4.0)


func _place_node() -> void:
	_pos = Vector2(roundf(_x), roundf(_y))
	if puppet and is_inside_tree():
		global_position = _pos - Vector2(belt, 0.0)                # 父节点可能转着、缩着（被甩出去、落地压扁），脚底还是钉在这一格
	else:
		position = _pos


## 松着的触手：从下摆底下出来，各朝各的方向摊开一点，往「下」坠，慢慢晃。整个人转着时（_tilt）「下」跟着转；
## 趴在地上时坠到地面为止（_floor = 外面说的地面），所以是软软地摊在身后的地上，不是一捆直棍
func _limp(delta: float) -> void:
	var down := Vector2.DOWN.rotated(-_tilt)
	var k := 0
	for l in legs:
		l.st = GROPE
		l.t = 0.0
		var r := _root(l)
		var fan := (k % 3 - 1) * 0.5 + (0.22 if l.far else -0.16)                # 六条摊成一把扇子
		var along := Vector2.DOWN.rotated(-fan * facing)
		var out := (along * 0.7 + down * 0.75).normalized() * (15.0 + l.want * 0.32)
		out += Vector2(sin(_clock * 1.7 + l.seed) * 1.6, cos(_clock * 1.3 + l.seed * 2.0) * 1.0)
		l.goal = _on_floor(r + out, down)
		l.tip = l.tip.lerp(l.goal, 1.0 - exp(-delta * 7.0))
		k += 1
	_cloth(delta, 0)
	for l in legs:
		_bend(l, delta)
		for i in range(1, N):
			l.nodes[i] = _on_floor(l.nodes[i] + down * sin(i / float(N - 1) * PI) * 3.0, down, _rad(i / float(N - 1)))
		l.tip = l.nodes[N - 1]


func _root(l: Leg) -> Vector2:
	return Vector2(_x + l.root.x * facing, _y + l.root.y)


## 画里的一点转到世界里会不会掉到地面以下：会就顺着「上」推回来
func _on_floor(p: Vector2, down: Vector2, thick := 1.0) -> Vector2:
	if is_nan(_floor):
		return p
	var wy := _y + (p - Vector2(_x, _y)).rotated(_tilt).y
	var over := wy + thick - _floor
	return p - down * over if over > 0.0 else p


# ===================================================================== 找落脚点
func _seek(l: Leg, d: int) -> void:
	var r := _root(l)
	var a := Vector2(r.x, r.y + 5.0)
	var best := Vector2.INF
	var score := -INF
	var sv := minf(absf(vel), SPEED * (1.15 if puppet else FAST))                      # 正篇里走得比「快走」还快：不再往更远处够（会抻成一根线），改成换得更勤
	var ahead: float = l.want * 0.85 + sv * 0.36                  # 伸过去要时间，身子不等它，所以要够到身子将来在的地方前面
	if dir == 0:
		ahead = 17.0
	for i in 13:                                                  # 从斜上方一路摸到脚下
		var ang := lerpf(-0.7, 1.35, i / 12.0) + _rng.randf_range(-0.05, 0.05)
		var p := _feel(a, Vector2(cos(ang) * d, sin(ang)), REACH_MAX + sv * 0.38)
		if p == Vector2.INF or (p.x - r.x) * d < 3.0:
			continue
		var s := -absf((p.x - r.x) * d - ahead) + _rng.randf_range(0.0, 6.0)
		if not _solid(p + Vector2(0, 2.0)):
			s -= 7.0                                              # 扒在竖着的面上，费劲一点
		for o in legs:
			if o != l:
				var q := o.goal if o.st == REACH else o.tip
				s -= maxf(0.0, 9.0 - q.distance_to(p)) * 1.6      # 别人占着的地方不挤
		if s > score:
			score = s
			best = p
	l.from = l.tip
	l.t = 0.0
	if best == Vector2.INF:
		l.st = GROPE
		l.dur = _rng.randf_range(0.35, 0.6)
		l.goal = r + Vector2(d * 34.0, 10.0)
		return
	l.st = REACH
	l.goal = best
	var px := best.x - d * _rng.randf_range(6.0, 11.0)            # 先在近一点的地方拍一下
	var py := _drop(px, minf(best.y, r.y) - 4.0, 70.0)
	l.probe = Vector2(px, py) if not is_nan(py) else best + Vector2(-d * 4.0, -5.0)
	l.dur = (0.27 + l.from.distance_to(best) * 0.0022) / ((1.5 if fast else 1.0) if not puppet else maxf(1.0, absf(vel) / SPEED))
	if dir == 0:
		l.dur *= 1.7


func _move_tip(l: Leg, delta: float) -> void:
	if l.st == GRIP:
		return
	l.t += delta / l.dur
	var d := signf(l.goal.x - l.from.x)
	if l.st == GROPE:
		var w := Vector2(sin(l.t * 9.0 + l.seed) * 6.0, cos(l.t * 7.0 + l.seed) * 7.0)
		l.tip = l.tip.lerp(l.goal + w, 1.0 - exp(-delta * 11.0))
		if l.t >= 1.0:
			_seek(l, facing if dir != 0 else int(d if d != 0.0 else 1.0))
		return
	if l.t < 0.62:                                                # 甩过去，尖儿在空中左右探
		var k := l.t / 0.62
		var e := k * k * (3.0 - 2.0 * k)
		var up := 7.0 + maxf(0.0, l.from.y - l.probe.y) * 0.5
		l.tip = l.from.lerp(l.probe, e) + Vector2(sin(k * 9.0 + l.seed) * 2.4 * (1.0 - k), -sin(k * PI) * up)
	elif l.t < 1.0:                                               # 拍一下，抬起一点，挪到真正要扒的地方
		var k := (l.t - 0.62) / 0.38
		l.tip = l.probe.lerp(l.goal, k * k * (3.0 - 2.0 * k)) + Vector2(0, -sin(k * PI) * 4.0)
	else:
		l.tip = l.goal
		l.st = GRIP
		return
	for i in 14:                                                  # 半路碰到石头就从上面绕过去
		if not _solid(l.tip):
			break
		l.tip.y -= 1.0


## 触手的弯：根朝下，尖从上面搭下来，中间跟着走慢半拍；碰到地就趴在地上
func _bend(l: Leg, delta: float) -> void:
	var r := _root(l) + Vector2(0, _bob)                           # 画出来的根跟着身子一起沉；找落脚点还是按没沉的算，步子不受影响
	var v := l.tip - r
	var loose := clampf(1.0 - v.length() / REACH_MAX, 0.0, 1.0)
	var side := signf(v.x) if absf(v.x) > 3.0 else signf(l.root.x * facing + 0.1)
	var c1 := r + Vector2(v.x * 0.30 + side * loose * 9.0, 7.0 + loose * 3.0)
	var c2 := l.tip + Vector2(-v.x * 0.20 + side * loose * 4.0, -9.0 - loose * 3.0)
	var k := 1.0 - exp(-delta * (26.0 if l.st == GRIP else 20.0))
	var c := _touch(r, l.tip) if l.st == GRIP else Vector2.INF
	for i in N:
		var u := i / float(N - 1)
		var p: Vector2
		if c == Vector2.INF:
			p = r.bezier_interpolate(c1, c2, l.tip, u)
		elif u < 0.5:                                             # 坠下来的半截，落地前先鼓出去一点
			p = r.bezier_interpolate(r + Vector2(v.x * 0.06, (c.y - r.y) * 0.6), c + Vector2(-(l.tip.x - c.x) * 0.45, -1.5), c, u * 2.0)
		else:                                                     # 躺在地上的半截，顺着地面的起伏
			var x := lerpf(c.x, l.tip.x, u * 2.0 - 1.0)
			var g := _drop(x, minf(c.y, l.tip.y) - 9.0, 30.0)
			p = Vector2(x, (l.tip.y if is_nan(g) else g) - _rad(u) + 1.2)
		if l.st != GRIP:
			p.x += sin(_clock * 7.0 + l.seed + u * 5.0) * 2.4 * sin(u * PI)
		for j in 8:
			if not _solid(p):
				break
			p.y -= 1.0
		if p.y < r.y + 7.0:                                       # 还在大衣里的那一截只能从下摆底下出来，不能从布面上穿出去
			p.x = clampf(p.x, _x - 9.0, _x + 9.0)
		l.nodes[i] = l.nodes[i].lerp(p, k)
	l.nodes[0] = r
	l.nodes[N - 1] = l.tip - Vector2(0, 0.4)


## 这条触手从哪里开始挨着地。地面太陡、中间是空的，或者就在脚底下，返回 INF（那就悬着，只有尖儿扒住）
func _touch(r: Vector2, tip: Vector2) -> Vector2:
	if absf(tip.x - r.x) < 7.0:
		return Vector2.INF
	var x := lerpf(r.x, tip.x, 0.42)
	var g := _drop(x, minf(r.y, tip.y) - 2.0, 60.0)
	if is_nan(g) or absf(g - tip.y) > 13.0 or g < r.y + 3.0:
		return Vector2.INF
	return Vector2(x, g - _rad(0.5) + 1.2)


## 触手多粗：根上粗，落地的地方被压宽一点，往尖儿收
func _rad(u: float) -> float:
	return lerpf(4.3, 0.95, pow(u, 0.95)) + 0.5 * exp(-pow((u - 0.5) * 7.0, 2.0))


# ===================================================================== 画
func _paint() -> void:
	_im.fill(Color(0, 0, 0, 0))
	for l in legs:
		if l.far:
			_tube(l)
	for l in legs:
		if not l.far:
			_tube(l)
	_tex.update(_im)
	_anim_t += get_process_delta_time()
	var fr := 0
	if absf(vel) > 8.0:
		fr = 7 + int(_walked / 7.0) % 8                           # 手跟着走的路摆，不跟时间
	else:
		var i := int(_anim_t / 0.2)
		fr = 6 if i % 19 == 18 else i % 6
	_spr.region_rect = Rect2(fr * FRAME.x, 0, FRAME.x, FRAME.y)
	_spr.flip_h = facing < 0
	_spr.position = Vector2(CO) + Vector2(-(FRAME.x - 1 - FOOT.x) if facing < 0 else -FOOT.x, -FOOT.y + roundf(_bob))
	_update_light(get_process_delta_time())
	_coat.set_shader_parameter("sway", _hem_x * facing)
	_coat.set_shader_parameter("push", _push if facing > 0 else Vector2(_push.y, _push.x))


func _tube(l: Leg) -> void:
	var o := Vector2(CO) - (_pos if puppet else position)
	var pts := PackedVector2Array()
	var rad := PackedFloat32Array()
	for i in N - 1:
		for j in 4:
			pts.append(l.nodes[i].cubic_interpolate(l.nodes[i + 1], l.nodes[maxi(i - 1, 0)], l.nodes[mini(i + 2, N - 1)], j / 4.0) + o)
	# 尖儿：扒住时贴着地再往外长一小截，翘起来；在找的时候往前勾
	var v := l.nodes[N - 1] - l.nodes[0]
	var side := signf(v.x) if absf(v.x) > 2.0 else float(facing)
	var e := l.nodes[N - 1] + o
	pts.append(e)
	var curl := 0.35 if l.st == GRIP else sin(_clock * 13.0 + l.seed) * 0.9
	var a := 0.0
	for j in 5:
		a += curl
		e += Vector2(cos(a) * side, -sin(a))
		pts.append(e)
	var n := pts.size()
	rad.resize(n)
	for i in n:
		var u := i / float(n - 1)
		rad[i] = _rad(u)
	var best := {}                                                # 格子 -> [离中心几成, 第几个点]
	for i in n:
		var c := pts[i]
		var r := rad[i]
		for y in range(int(floorf(c.y - r)), int(ceilf(c.y + r)) + 1):
			for x in range(int(floorf(c.x - r)), int(ceilf(c.x + r)) + 1):
				var q := Vector2(x, y).distance_to(c) / r
				if q > 1.0 or x < 0 or y < 0 or x >= CW or y >= CH:
					continue
				var key := Vector2i(x, y)
				if not best.has(key) or q < best[key].x:
					best[key] = Vector2(q, i)
	# 尖儿被甩开的时候，两个点隔得比自己还粗，中间会空出一格格背景。只补空着的格子，原来画到的一格不动
	var mids := {}                                                # 格子 -> 补的那个点的中心
	for i in range(1, n):
		var gap := pts[i - 1].distance_to(pts[i])
		if gap <= rad[i]:
			continue
		var more := ceili(gap / 0.5)
		for j in range(1, more):
			var c := pts[i - 1].lerp(pts[i], j / float(more))
			var r := maxf(rad[i], 0.75)
			for y in range(int(floorf(c.y - r)), int(ceilf(c.y + r)) + 1):
				for x in range(int(floorf(c.x - r)), int(ceilf(c.x + r)) + 1):
					var q := Vector2(x, y).distance_to(c) / r
					var key := Vector2i(x, y)
					if q > 1.0 or x < 0 or y < 0 or x >= CW or y >= CH or (best.has(key) and not mids.has(key)):
						continue
					if not best.has(key) or q < best[key].x:
						best[key] = Vector2(q, i)
						mids[key] = c
	var hi := 4 if l.far else 5                                  # 远排只暗一档：再暗就像腿上贴了一块影子
	var hem := _hem()
	for key: Vector2i in best:
		if key.y < hem:                                           # 下摆底边以上一格腿都不画：触手只从大衣底下出来（作者 12-25：「明显章鱼腿在大衣外边」）
			continue
		var i := int(best[key].y)
		var mid: Vector2 = mids.get(key, pts[i])
		var w := (Vector2(key) - mid) / maxf(rad[i], 0.75 if mids.has(key) else 0.0)
		var z := sqrt(maxf(0.0, 1.0 - w.length_squared()))
		var b := w.x * LIGHT.x + w.y * LIGHT.y + z * LIGHT.z
		var lv := clampi(int(roundf((b + 0.55) / 1.5 * hi)), 0, hi)
		if key.y < hem + 2 and absi(key.x - CO.x) < 13:            # 只有真被大衣罩着的那一小圈暗一档
			lv = maxi(lv - 1, 0)
		if w.y > 0.62 and i > n * 0.4:                            # 压着地的那一边没有光
			lv = maxi(lv - 1, 0)
		var col := SKIN[lv]
		if not mids.has(key) and not l.far and i > n * 0.35 and i % 4 < 1 and w.y > 0.35 and w.y < 0.95:      # 吸盘
			col = CUP
		_im.set_pixelv(key, col)


func _hem() -> int:
	return CO.y - 13 + int(roundf(_bob))
