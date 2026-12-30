extends Node2D
## 大地图的图：走近了在后台读，走远了放掉。规则和为什么这么定看 docs/大地图_边走边加载.md。
## 路和碰撞不归这里管，它们全程都在（area.gd）。这里只有：每块的背景层、房子、小物件的图，加上人的图。
## main.gd 每帧调 tick(镜头框)。块读完了发 block_on，放掉时发 block_off，人（people.gd）跟着上下场。

## 另外还有「跨块的大图」（wides）：坡后面的几层、最前面的剪影、贴在房子外面的一层层东西。它们不属于哪一块，按自己的框走近了读、走远了放，
## 所以过块的边不会断。写在 data/maps/sand_jing.json 的 wide 里，tools/jing_make.py 出的。

signal block_on(k: int)
signal block_off(k: int)

const AHEAD := Vector2(720, 380)         # 镜头四周多远开始读
const KEEP := Vector2(1000, 400)         # 离开多远才放掉。竖着再大，集市上下两层就同时占着，显存过 210 MB
const DIVE := 300.0                      # 正往下掉的时候，底下再多看这么远：最快一秒掉 460，光靠 AHEAD 来不及读
const FALLING := 320.0                   # 掉得多快才算（跳一下落回原地最快 310）
const AHEAD_OF := 12                     # 一次交给读图线程几张。少一点，她掉头时后面的还来得及重排
const PIXELS := 800000                   # 一帧最多挂上去多少像素（一张 1440×540 是 777600），至少挂一张
const COUNT := 10                        # 一帧最多挂几张
enum { OFF, LOADING, ON }

var area: Node2D
var town: Node2D
var blocks: Array[Dictionary] = []       # {id, rect, dir, pics, layers, state, left 还差几张, sprites, moving 其中每帧要挪或要淡的, t0}
var z_of := {}                           # 层名 → z
var wides: Array[Dictionary] = []        # {spec, node, path, at, ref 镜头左上角在这儿时图正好在 at, ratio, size, state, a 现在露几成, z}
## 新样子的前景（spec 里有 solid 的那些）：会晃，她走过时带一下，挡住她、挡住警察的脸就透开那一小块，她进屋就全淡掉。docs/大地图_边走边加载.md「前景」
const SWAY := preload("res://planets/scripts/sway.gd")      # 挂着的东西怎么晃，风什么时候来
const BEAT := 0.1                        # 晃一格多久
const HIDE := 0.2                        # 淡掉几秒、回来几秒
const SHOW := 0.3
const DUCK := 0.45                       # 警察来了，挡着他脸的那一块几秒透开
const LEVEL := 0.5                       # 她换了一层地，那一层的前景几秒淡进来、淡掉
const HOP := 56.0                        # 比跳一下高一点：离地这么多以内，还算站在原来那层
const REACH := 30.0                      # 在屏幕上离她多近就被带到；走出 AWAY 才能再带一次
const AWAY := 60.0
const OPEN := 0.8                        # 摊子（spec 里有 when 的）开张、收摊，慢慢出来、慢慢没有要几秒
const CELL := 8                          # solid 一格几像素，和 tools/jing_make.py 一样
var no_front: Array = []                 # 这几块自己的 front.png 已经被新前景顶掉了
var _sway := 0.0                         # 水、火、热气走到哪一拍（秒）。一直走，飞碟来了也不停；停的是布，看 _still
var _dive := 0.0                         # 这一帧底下多看多远：正往下掉是 DIVE，平时 0
var _feet_x := INF
var _held := 0.0                         # 她最后站稳的那层地，镜头该在多高（世界 y）
var _seen := Vector2(INF, INF)           # 上一帧镜头在哪
var over := Node2D.new()                 # 装 wides 的，area.gd 把它排在房子后面
var back: Node2D = null                  # 整颗星球共用的背景（backdrop.gd）：节点它自己管，图从这里读，哪张快进画面了读哪张
var back_state: int:                     # 一张都没读 OFF，还有没到的 LOADING，要的都到了 ON
	get: return OFF if _backs.is_empty() else LOADING if _backs.values().has(LOADING) else ON
var _backs := {}                         # 背景的图：路径 → LOADING / ON
var _back_at: Array = []                 # 上一次挑背景的图时，镜头在哪
var also: Array[Rect2] = []              # 除了镜头，还要备好的地方：绕圈时接缝那一头的同一处、跟前路口通到的地方（main.gd 每帧写）
var sheets_for: Callable                 # 块号 → 这一块的人要哪些图
var _waiting: Array[Dictionary] = []     # 还没开始读的
var _flying := {}                        # 交给读图线程的：路径 → [等它的活]
## 读图线程：就一条，一张接一张读，够快了。_queue、_got、_quit 要拿着锁碰
var _thread: Thread
var _lock := Mutex.new()
var _bell := Semaphore.new()
var _queue: Array[String] = []
var _got: Array = []                     # [路径, 图, 读了几微秒]
var _quit := false
## headless 的假显卡登记图片的那张表没有锁（真的显卡驱动有）：后台在读图、主线程同时建图或者放图，表就会乱，退出时报「DummyTexture leaked」。
## 所以 headless 时主线程停下来等后台读完，两边不同时碰图；等掉的时间从 now() 里扣掉，图到了「本来该到的时候」才挂上去，
## 自测里图来不来得及还是照真的算。开窗口时没有这回事，_solo 是 false。
var _solo := DisplayServer.get_name() == "headless"
var _back := Semaphore.new()
var _paused := 0                         # 一共等掉了几微秒
var _due: Array[int] = []                # _got 里每一张本来该什么时候到
var _free_at := 0                        # 后台本来什么时候读完手上的
var _refs := {}                          # 路径 → [用它的有几个, 占多少字节]
## 数出来给自测和文档看的
var stats := {"late": 0, "bytes": 0, "peak_bytes": 0, "peak_blocks": 0, "tick_us": [], "load_ms": [], "loads": 0, "drops": 0}

func build(a: Node2D) -> void:
	area = a
	name = "Stream"
	for b in area.book.blocks:
		var c: Dictionary = b.duplicate()
		c.merge({"state": OFF, "left": 0, "sprites": [], "moving": [], "held": [], "t0": 0})
		blocks.append(c)

## 现在几微秒，扣掉 headless 时停下来等后台的
func now() -> int:
	return Time.get_ticks_usec() - _paused

## 开着新样子（main.newlook）时，art/newlook/ 底下有同名的图就用那张，没有还用原来的：画好多少换多少。tools/newlook_art.py 拷的
func look(path: String) -> String:
	if not area.main.newlook: return path
	var fresh := path.replace("res://planets/art/", "res://planets/art/newlook/")
	return fresh if ResourceLoader.exists(fresh) else path

# 两轴同速后，按各处实际可走的高度重排。晚图和摆动零件共用同一偏移。
const SCALE_LEDGE := preload("res://planets/art/newlook/秤架挑台.png")
const UMBRELLA_ROPE := 360.0
# 底部的土也切到了侧边。以竖直切口的最高点为界，避免横走时看见方角。
const SIDE_CUT := {"碎瓦坯": 45, "歪缸": 44, "兽骨": 13, "货堆": 17, "风箱": 41, "大螺壳": 34}
const FRONT_AT := {
	"沉石": Vector2(0, 24),
	"泥燕窝": Vector2(148, 0), "燕子_动": Vector2(148, 0),
	"大秤_动": Vector2(66, 112),
	"棚杆": Vector2(60, 24), "前景_伞_动": Vector2(0, 23),
	"补船_动": Vector2(-10, 774), "前景_石榴": Vector2(-48, 336),
	"瓦垛": Vector2(96, 332), "前景_一筐瓜": Vector2(110, 0),
	"织架_动": Vector2(-96, 0), "染线_动": Vector2(-165, -70),
	"仙人掌": Vector2(62, 0), "风蚀石": Vector2(64, 0),
	"封口缸": Vector2(0, 108), "柴垛": Vector2(0, 82),
	"滑轮架_动": Vector2(-52, -40), "土根_动": Vector2(96, -160),
	"地窖缸_翻": Vector2(-90, 71), "篷布_动": Vector2(90, 0),
	"席檐_动": Vector2(0, -199), "晾绳_动": Vector2(0, -191),
	# 上街留出脚下的路，晒场起跳时枝头仍在画外。
	"吊筐_动": Vector2(0, -81), "竹匾_翻": Vector2(0, 203),
	"花栏": Vector2(-73, -16), "织巢枝_动": Vector2(0, -56),
	"陶铃_动": Vector2(0, -196)
}

func add_wides(list: Array) -> void:
	over.name = "Over"
	var o: Vector2 = area.book.home_at
	for s in list:
		if s.get("look", "") == ("old" if area.main.newlook else "new"): continue
		var z: int = z_of[s.over[0]] + int(s.over[1])
		wides.append({"spec": s, "node": null, "path": look(s.pic) if s.layer in ["鼓楼", "东口旧车门", "棚架_仓棚"] else s.pic, "at": o + area.v(s.at), "ref": o + Vector2(s.get("ref", 0.0), s.get("ref_y", 0.0)), "ratio": Vector2(s.get("speed", 1.0), s.get("speed_y", 1.0)), "size": area.v(s.size), "state": OFF, "a": 1.0, "z": z, "n": wides.size() + 1,
			"cover": 1.0, "kick": -1.0, "dir": 1, "armed": true, "open": float(_wide_now(s))})

		# 近景按同一深度投影两轴，参考镜头只决定构图。
		var w: Dictionary = wides.back()
		if s.has("solid") or s.has("with"):
			w.at += FRONT_AT.get(str(s.pic).get_file().get_basename(), Vector2.ZERO)
		if s.has("solid"):
			w.ratio.y = w.ratio.x
			w.ref.y = w.at.y + (44.0 if s.get("leave", -1) < 0 else w.size.y - 300.0)
			# 挑台在秤脚下面还探出 24 像素。只扩展可见范围，两轴的投影原点不挪。
			if w.path.get_file() == "大秤_动.png": w.size.y = 286 + SCALE_LEDGE.get_height()
			w["cuts"] = _front_cuts(w)
	for w in wides:                          # 傍晚叠在前景上的那层暖橙：位置、格数、露几成都跟着底下那一件
		if not w.spec.has("with"): continue
		w["lead"] = wides[wides.find_custom(func(q): return q.spec.pic == w.spec.with)]
		w.ratio = w.lead.ratio
		w.ref = w.lead.ref

## 写了 when 的只在那几段有：集市的摊子，收了就只剩架子（架子是另一张）
func _wide_now(spec: Dictionary) -> bool:
	if spec.has("needs") and (not area.main.flag(str(spec.needs)) if area.opens == null else area.opens.lit(str(spec.needs)) <= 0.0): return false      # 深井盖着，光照不下来
	return not spec.has("when") or (area.main.light_part() if _lit(spec) else area.main.part if area.shifts == null else area.shifts.part_of(str(spec.pic))) in spec.when

## 街影、炉火新旧两张都不透明，各露一半叠起来会先变淡再暗回来：多重叠一点。炉火傍晚那张不多叠，它带着一大圈光，会抢到天前头
const LAP := 1.5

## 地上的影子、炉火：跟着光走，不跟着人换班。面摊的火除外：那是摊主点的，摊子收着就没有火，跟着摊子一起换
static func _lit(spec: Dictionary) -> bool:
	return "/街影/" in str(spec.pic) or "/火/" in str(spec.pic) and not "面摊" in str(spec.pic)

## 写了 dusk 的傍晚乘到这个颜色：集市后排的剪影，照平常那样乘会比落日后的天还亮。平常那份 air.gd 已经乘了，这里只补差的
## 早上也走一半（「后几成」），再偏一点李子色（「后色」），不然后排和前排一个粉，糊成一片
func _wide_tone(spec: Dictionary) -> Color:
	var now: Dictionary = area.main.air.now
	var lit: Vector3 = now["远" if float(spec.get("speed", 1.0)) < 1.0 else "亮"]      # 走得比地面慢的（坡后头两张）底下乘的是「远」
	var c: Vector3 = Vector3.ONE.lerp(Vector3(spec.dusk[0], spec.dusk[1], spec.dusk[2]), float(now["后几成"])) * (now["后色"] as Vector3) / lit
	return Color(c.x, c.y, c.z)

## 傍晚太阳光柱乘什么。水面的波光是光柱照出来的，跟它一起变；光柱自己归 sun.gd
func _beam_tone() -> Color:
	var c: Array = area.main.air.sun.spec["时段"]["evening"]["柱光"] if area.main.air.sun else [1, 1, 1]
	return Color(c[0], c[1], c[2])

## 镜头左上角在 cam 时，这张图在哪
static func _wide_at(w: Dictionary, cam: Vector2) -> Vector2:
	if w.ratio.x == 1.0: return w.at as Vector2
	var d: Vector2 = cam - w.ref
	var to: Vector2 = d - (d * w.ratio + Vector2(0.5, 0.5)).floor()
	return w.at + (to if w.ratio.y != 1.0 else Vector2(to.x, 0.0))

# 图内坐标。伞有接长的绳，草和碎土虽然轮廓不齐，也要有根。
static func _front_cuts(w: Dictionary) -> Vector2:
	var flat: Array = w.spec.flat
	var top := -INF
	var bottom := INF
	if flat[0]: top = -UMBRELLA_ROPE if w.spec.layer == "前景_伞" else 0.0
	if flat[1] or not flat[0]:
		var inset := float(SIDE_CUT.get(w.path.get_file().get_basename(), 4 if flat[1] else 12))
		bottom = w.size.y - inset
	return Vector2(top, bottom)

# 用取整后的真实投影，不用脚下楼层、镜头目标或上一帧的透明度。
# 快速下落也必须在截口进屏前完全淡掉。回头时同一个镜头得到同一张画。
static func _front_alpha(cuts: Vector2, screen_y: float, height: float) -> float:
	var spare := minf(-screen_y - cuts.x, screen_y + cuts.y - height)
	return smoothstep(0.0, 24.0, spare)

## 从帽顶到脚边，比碰撞盒高
static func player_box(feet: Vector2) -> Rect2:
	return Rect2(feet - Vector2(17, 66), Vector2(34, 66))

## 整件一起退开的（凉沟里和地面同速的那几块，不能只透一块）：盖到她身上才退，盖得深了只留 8%
static func player_alpha(body: Rect2, box: Rect2) -> float:
	var gap := (body.get_center() - box.get_center()).abs() - (body.size + box.size) * 0.5
	return lerpf(0.08, 1.0, smoothstep(-8.0, 2.0, maxf(gap.x, gap.y)))

## 最前面那层只透挡着的那一小块，别处照样是实的：她身上，和警察的眼睛、身前。在 air.gdshader 的 veil() 里一格一格算，下面的 veil_at() 和它一样，改一边就要改另一边。
## 她多高多宽问 look.outline()：站着、缩着、变成罐子各不一样
const HOLES := 8
var her := Rect2()                       # 她这会儿占哪一块（世界坐标）
var _shape := Rect2()                    # 同一块，从脚底算。变身的时候慢慢变过去
var _eyes := {}                          # 谁的哪一块 → [世界坐标, 透到几成 0～1]
var _holes: Array = []                   # [[世界坐标, 最多透掉几成]]，第一个是她
func _open_up(view: Rect2, feet: Vector2, dt: float, jump: bool) -> void:
	var to: Rect2 = area.main.player.look.outline()
	var k := 1.0 if jump or not _shape.has_area() else 1.0 - exp(-dt * 16.0)
	_shape = Rect2(_shape.position.lerp(to.position, k), _shape.size.lerp(to.size, k))
	her = Rect2(feet + _shape.position, _shape.size)
	var faces := _faces(view)
	for who in faces: _eyes[who] = [faces[who], _eyes[who][1] if _eyes.has(who) else 0.0]
	for who in _eyes.keys():
		_eyes[who][1] = move_toward(_eyes[who][1], float(faces.has(who)), dt / (DUCK if faces.has(who) else SHOW))
		if _eyes[who][1] == 0.0 and not faces.has(who): _eyes.erase(who)
	var holes: Array = [[her, 0.86]]
	for q in _eyes.values(): if holes.size() < HOLES: holes.append([q[0].grow(8.0), 0.68 * q[1]])      # 边是软的，放宽一圈脸才整个露出来
	if holes == _holes: return
	var front := front_look()
	if front == null: return
	_holes = holes
	var at := PackedVector4Array()
	var deep := PackedFloat32Array()
	at.resize(HOLES)
	deep.resize(HOLES)
	for i in holes.size():
		var r: Rect2 = holes[i][0]
		at[i] = Vector4(r.position.x, r.position.y, r.size.x, r.size.y)
		deep[i] = holes[i][1]
	front.set_shader_parameter("holes", at)
	front.set_shader_parameter("hole_deep", deep)
	front.set_shader_parameter("hole_count", holes.size())

func front_look() -> ShaderMaterial:
	return area.main.air.mats.get("front") if area.main.air else null

## 前景在这一格还剩几成
func veil_at(p: Vector2) -> float:
	var left := 1.0
	for q in _holes:
		var half: Vector2 = q[0].size * 0.5
		var r := minf(half.x, half.y)
		var d: Vector2 = (p.floor() + Vector2(0.5, 0.5) - q[0].position - half).abs() - half + Vector2(r, r)
		var gap := d.max(Vector2.ZERO).length() + minf(maxf(d.x, d.y), 0.0) - r
		left = minf(left, 1.0 - q[1] * (1.0 - floorf(smoothstep(-6.0, 8.0, gap) * 7.0 + 0.5) / 7.0))
	return left

## 前景该不该在，看她站在哪一层，不看镜头这一下在哪：原地跳一下镜头就上下 41 像素，照镜头算，整件前景会闪没又闪回来。返回这一帧是不是换了地方
func _hold(view: Rect2) -> bool:
	var to: float = area.main._cam_target().y
	var far := _seen.distance_to(view.position) > 60.0          # 进星球、传送：不慢慢淡，直接到位
	_seen = view.position
	_held = to if far or area.main.player.state != "air" else clampf(_held, to - HOP, to + HOP)
	return far

## 镜头抬过了挂着的图的上边，或者低过了立着的图的底：贴住屏幕的边，不露那条平边。这时它正在淡掉，或者她只是跳了一下
static func _stick(w: Dictionary, at: Vector2, view: Rect2) -> Vector2:
	var flat: Array = w.spec.get("flat", [false, false])          # 上边、下边是不是贴着屏幕边的（tools/jing_make.py 的 edges）
	if w.spec.has("solid"): return at
	if flat[0]: at.y = minf(at.y, view.position.y)
	if flat[1]: at.y = maxf(at.y, view.end.y - w.size.y)
	return at

## 只在镜头高低合适的时候才有的（街上最前面的剪影，换一条街就淡掉）：该露几成。游戏里 cam.y 给的是 _held
func _wide_due(w: Dictionary, cam: Vector2) -> float:
	if w.spec.get("add", false) and not w.spec.has("keep") and _by_sun(w): return 0.0          # 光柱归会动的太阳光画，不叠两层。keep = 水面的波光，太阳光那边不画，一直在
	if w.spec.has("sunny"): return area.SKY.shadow(cam.x - area.book.home_at.x, false)      # 地上的长影子：赶集路漫天沙的时候淡掉
	if w.spec.has("solid") or not w.spec.has("fade_y"): return 1.0
	var y: float = cam.y - area.book.home_at.y
	var f: Array = w.spec.fade_y          # [淡入从, 淡入到, 淡出从, 淡出到]
	return smoothstep(f[0], f[1], y) * (1.0 - smoothstep(f[2], f[3], y))

## 这道光柱是不是归太阳光画：它的正中在填好光的块里。太阳光的数据进了区域才读，读到以前不记
func _by_sun(w: Dictionary) -> bool:
	var air: Node = area.main.air
	if air == null or air.sun == null: return false
	if air.sun.book.is_empty(): return true          # 头一两帧，宁可先不画，也不叠两层
	if not w.has("by_sun"): w["by_sun"] = air.sun_at(w.at + w.size / 2.0)
	return w.by_sun

func _tick_wides(view: Rect2, feet: Vector2, dt: float) -> void:
	var fresh: bool = area.main.newlook
	var indoors := false
	var going := 0
	var night: float = area.main.air.dusk() if fresh and area.main.air and area.main.air.on else 0.0
	var jump := _hold(view)
	if fresh:
		_sway += dt
		_open_up(view, feet, dt, jump)
		for h in town.houses.values(): if h.inside or h.open > 0.1: indoors = true      # 出门时等墙长回来，前景的大件才回来，和进门一样
		if absf(feet.x - _feet_x) > 0.05 and absf(feet.x - _feet_x) < 40.0: going = 1 if feet.x > _feet_x else -1      # 一帧挪 40 以上是换了地方，不是走
		_feet_x = feet.x
	for index in _ticking:
		var w: Dictionary = wides[index]
		if w.has("lead"):
			_follow(w, night)
			continue
		w.a = _wide_due(w, Vector2(view.position.x, _held))
		if w.spec.has("fade_y") and not w.spec.has("solid"):
			w["level"] = w.a if jump or not w.has("level") else move_toward(w.level, w.a, dt / LEVEL)
			w.a = w.level
		if w.spec.has("when"):
			if w.state != LOADING: w.open = _turn_over(w, view, dt)
			w.a *= minf(w.open * LAP, 1.0) if _lit(w.spec) and not "_晚" in str(w.spec.pic) else w.open
		if w.spec.has("needs"):                  # 盖子推开多少，照下来多少
			w.open = area.opens.lit(str(w.spec.needs))
			w.a *= w.open
		if w.spec.has("unless") and area.main.flag(str(w.spec.unless)): w.a = 0.0      # 打通了就没有的：土坑洞口那层水
		if w.spec.has("eve"): w.a *= float(area.main.air.now.get("晚图", night)) if night > 0.0 and "/晚/坡_" in str(w.spec.pic) else night      # 碎瓦坡底下的土坑早上借三成多傍晚那张，不然和天一个色
		var at := _stick(w, _wide_at(w, view.position), view) if w.state != OFF else Vector2.ZERO
		if w.state != OFF and w.spec.has("solid"):
			w.a *= _front_alpha(w.cuts, at.y - view.position.y, view.size.y)
			w.cover = move_toward(w.cover, 0.0 if indoors else 1.0, dt / (HIDE if indoors else SHOW))
			if w.spec.has("kick"): _brush(w, at, feet.x, going, dt)
		if w.state != ON:
			if w.a > 0.0 and view.intersects(Rect2(_wide_at(w, view.position), w.size)): stats.late += 1
			continue
		if w.ratio.x != 1.0 or w.spec.has("fade_y"): w.node.position = at
		if w.spec.has("cells"): w.node.frame = _cell(w)
		elif w.spec.has("hang") and view.intersects(Rect2(w.node.position, w.size)): w.node.blow(area.main.clock, _still(), _shove(w))
		if w.spec.has("dusk"): w.node.modulate = _wide_tone(w.spec) if night > 0.0 else Color.WHITE
		elif w.spec.has("keep"): w.node.modulate = Color.WHITE.lerp(_beam_tone(), night)
		if w.spec.has("solid") or w.spec.has("eve") or w.spec.has("fade_y") or w.spec.has("sunny") or w.spec.has("when") or w.spec.has("needs") or w.spec.has("unless") or w.spec.get("add", false):
			w.node.modulate.a = w.a * w.cover
			w.node.visible = w.node.modulate.a > 0.0

## 开张、收摊露几成。天自己往下走的时候（day.gd）：影子和火跟着天慢慢换，摊子出了镜头才换
func _turn_over(w: Dictionary, view: Rect2, dt: float) -> float:
	var mine: float = -1.0 if area.shifts == null else area.shifts.shown(str(w.spec.pic))      # 摊主正当面收着、摆着
	if mine >= 0.0: return mine
	var want := float(_wide_now(w.spec))
	var day: Node = area.main.day
	if not day.on or w.open == want: return move_toward(w.open, want, dt / OPEN)
	if _lit(w.spec):                         # 街影、炉火跟着天走，天走到几成它就几成。黑着屏也一样，不然进一趟屋出来影子换完了天还在半路
		var air: Node = area.main.air
		if air == null or not air.on: return move_toward(w.open, want, dt / float(day.book()["变多久"]))
		var k: float = air.gone()            # 和天、墙、人身上走同一条曲线，不自己数秒
		if k < 0.0: return w.open
		if int(w.get("leg", -1)) != air.leg: # 天又换了一趟：从这会儿的样子接着走
			w["leg"] = air.leg
			w["from"] = w.open
		return lerpf(w.from, want, k)
	return w.open if day.sees(Rect2(_wide_at(w, view.position), w.size)) else want

func _follow(w: Dictionary, night: float) -> void:
	var on: Dictionary = w.lead
	w.a = on.a * on.cover * night
	if w.state != ON: return
	w.node.visible = on.node != null and on.node.visible and night > 0.0
	if not w.node.visible: return
	w.node.position = on.node.position + w.at - on.at
	w.node.modulate.a = on.node.modulate.a * night
	if w.spec.has("cells"): w.node.frame = on.node.frame
	elif w.spec.has("hang"): w.node.blow(area.main.clock, _still(), _shove(on))      # 和底下那件同一套数、同一个位置，晃到一处

## 风还剩几成：飞碟还没露头，布先慢慢停住
func _still() -> float:
	return 1.0 if area.main.air == null else 1.0 - area.main.air.hush

## 她刚从底下跑过去，布跟着摆一下：先往她走的那边去，荡两个来回停住（-1～1）。写了 kick 的零件图才有（染线）
func _shove(w: Dictionary) -> float:
	return 0.0 if w.kick < 0.0 else w.dir * exp(-w.kick / 0.7) * sin(TAU * w.kick / 1.5)

## 会晃的现在放第几格。0 歪到最左，中间那格不歪，最后一格歪到最右；kick 是往右带的，往左走就反过来
func _cell(w: Dictionary) -> int:
	if w.kick >= 0.0:
		var c := int(w.spec.kick[mini(int(w.kick / BEAT), w.spec.kick.size() - 1)])
		return c if w.dir > 0 else int(w.spec.cells) - 1 - c
	if w.spec.has("wind"): return SWAY.cell(area.main.clock, (w.node.position.x if w.node else w.at.x) + w.size.x / 2.0, float(w.spec.wind), _still())      # 画好七格的：平时停在中间那格附近，风来了才荡
	if not w.spec.has("sway"): return int(w.spec.cells) / 2            # 数据没写怎么晃：停在中间那格
	return int(w.spec.sway[(int(_sway / BEAT) + int(w.spec.start)) % w.spec.sway.size()])

## 她从高草、近处的布跟前走过，带一下。比的是屏幕上的位置：前景挪得比地面快，但 at 已经是照现在的镜头算好的，直接和她的世界坐标比就行
func _brush(w: Dictionary, at: Vector2, x: float, going: int, dt: float) -> void:
	if w.kick >= 0.0:
		w.kick += dt
		if w.kick >= BEAT * w.spec.kick.size(): w.kick = -1.0
	var gap := absf(at.x + w.size.x / 2.0 - x)
	if gap > AWAY: w.armed = true
	elif gap <= REACH and w.armed and w.kick < 0.0 and going != 0 and w.a > 0.0:
		w.kick = 0.0
		w.dir = going
		w.armed = false

## 画面里每个警察不许挡的两块（世界坐标）：眼睛那一块，和他朝着的那一边身前。玩家要靠这个看他在往哪儿看
func _faces(view: Rect2) -> Dictionary:
	var out := {}
	var people: Node = area.main.people
	if people == null or people.law == null: return out
	for o in people.law.police():
		if not o.visible or not view.grow(30.0).has_point(o.position) or not o._same_room(): continue      # 她在外头，屋里的人本来就看不见
		var eye: Vector2 = o.position + (o.look.eye(o.facing) if o.look.has_eyes() else Vector2(0, -33))
		var id: int = o.get_instance_id()
		out[[id, 0]] = Rect2(eye - Vector2(8, 7), Vector2(17, 14))
		out[[id, 1]] = Rect2(o.position + Vector2(9 if o.gaze() > 0 else -27, -30), Vector2(18, 14))
	var stages: Array[Rect2] = people.law.keep_clear()      # 正演着的那场戏：赶集路的罐蟹
	for i in stages.size(): out[["戏", i]] = stages[i]
	return out

# ---------------------------------------------------------------- 每帧
func tick(view: Rect2, feet: Vector2, dt: float) -> void:
	var t := now()
	_dive = DIVE if area.main.player.velocity.y > FALLING else 0.0
	_want(view)
	_poll(false)
	var on := 0
	for b in blocks:
		if b.state != ON and view.intersects(b.rect): stats.late += 1
		if b.state == OFF: continue
		on += 1
		for s in b.moving:
			if s.ratio != Vector2.ONE: s.node.position = s.at + (view.position - b.rect.position) - ((view.position - b.rect.position) * s.ratio + Vector2(0.5, 0.5)).floor()      # 不用 round()：它对负数往另一边进，两块的前景会差 1 像素
			if s.below > 0.0:                # 脚低于这条线就淡掉（街上的前景，下了地窖不该飘在半空）
				s.a = move_toward(s.a, 0.0 if feet.y - b.rect.position.y > s.below else 1.0, dt / 0.2)
				s.node.modulate.a = s.a
				s.node.visible = s.a > 0.0
	_tick_wides(view, feet, dt)
	if back and back.visible and back.missing(view): stats.late += 1
	stats.peak_blocks = maxi(stats.peak_blocks, on)
	stats.tick_us.append(now() - t)
	if stats.tick_us.size() > 20000: stats.tick_us = stats.tick_us.slice(10000)

func _around(q: Rect2, reach: Vector2) -> Rect2:
	return q.grow_individual(reach.x, reach.y, reach.x, reach.y + _dive)

# 缓存镜头附近的候选图。余量覆盖同一格内的最大视差位移。
var _wide_cells := []
var _wide_count := 0
var _nearby := PackedInt32Array()
var _ticking := PackedInt32Array()

func _want(view: Rect2) -> void:
	var views: Array[Rect2] = [view]
	views.append_array(also)
	var added := false
	for k in blocks.size():
		var b: Dictionary = blocks[k]
		var reach := AHEAD if b.state == OFF else KEEP          # 走近了开始读，走远了才放
		var close := false
		for w in views: if _around(w, reach).intersects(b.rect): close = true
		if b.state == OFF and close:
			_start(k)
			added = true
		elif b.state != OFF and not close: _drop(k)
	var cells: Array = views.map(func(q): return Vector3(floorf(q.position.x / 16.0), floorf(q.position.y / 16.0), _dive))
	if back:
		if cells != _back_at:                   # 镜头挪了 16 像素才重新挑一遍，不用每帧挑
			_back_at = cells
			var soon: Dictionary = back.wants(views, AHEAD, _dive)
			var still: Dictionary = back.wants(views, KEEP, _dive)
			for path in back.uses:
				if not _backs.has(path) and soon.has(path):
					_backs[path] = LOADING
					_waiting.append({"kind": "back", "k": -1, "path": path, "n": _waiting.size(), "d": 0.0})
					added = true
				elif _backs.has(path) and not still.has(path): _drop_back(path)
	# 进出石缝等藏身处会临时借用最后一张底图，镜头还没动时旧下标就已失效。
	if cells != _wide_cells or wides.size() != _wide_count:
		_wide_count = wides.size()
		_wide_cells = cells
		_nearby.clear()
		_ticking.clear()
		for i in wides.size():
			var w: Dictionary = wides[i]
			var near: bool = w.state != OFF
			if not near:
				for q in views:
					if _around(q, AHEAD + Vector2(28,28)).intersects(Rect2(_wide_at(w, q.position), w.size)):
						near = true
						break
			if near: _nearby.append(i)
			if near or w.spec.has("when") or w.spec.has("needs"): _ticking.append(i)
	for i in _nearby:
		var w: Dictionary = wides[i]
		var reach := AHEAD if w.state == OFF else KEEP
		var close := false
		for q in views:
			if _around(q, reach).intersects(Rect2(_wide_at(w, q.position), w.size)):
				close = true
				break
		if not _wide_now(w.spec) and w.open <= 0.0: close = false
		if w.state == OFF and close:
			w.state = LOADING
			_waiting.append({"kind": "wide", "w": i, "k": -1, "path": w.path, "n": _waiting.size(), "d": 0.0})
			added = true
		elif w.state != OFF and not close: _drop_wide(i)
	if added or not _waiting.is_empty() and Engine.get_process_frames() % 10 == 0:
		for j in _waiting: j["d"] = views.map(func(w): return _gap(_rect_of(j, w), w.get_center() + Vector2(0, _dive * 0.5))).min()
		_waiting.sort_custom(func(p, q): return p.d < q.d if p.d != q.d else p.n < q.n)

func _rect_of(j: Dictionary, view: Rect2) -> Rect2:
	if j.kind == "back": return back.near(view)
	return blocks[j.k].rect if j.k >= 0 else Rect2(_wide_at(wides[j.w], view.position), wides[j.w].size)

static func _gap(r: Rect2, p: Vector2) -> float:
	return p.distance_to(p.clamp(r.position, r.end))

# ---------------------------------------------------------------- 开始读、放掉
func _start(k: int) -> void:
	var b: Dictionary = blocks[k]
	b.state = LOADING
	b.t0 = now()
	b.left = 0
	b.sprites = []
	b.moving = []
	stats.loads += 1
	town.open_block(k)
	for spec in b.layers:
		if area.is_backdrop(spec) or str(spec.name) == "front" and area.main.newlook and b.id in no_front: continue
		_ask(k, "%s%s.png" % [b.dir, spec.name], {"kind": "layer", "spec": spec})
	if sheets_for.is_valid():                # 排在房子前面：屋里的光先到，房子的图挂上去时就不用停下来等
		for path in sheets_for.call(k): _ask(k, path, {"kind": "sheet"})
	for id in town.houses_in(k):
		var h: Dictionary = town.houses[id].spec
		for part in town.PARTS: _ask(k, "%shouses/%s/%s.png" % [b.pics, h.file, part], {"kind": "house", "id": id, "part": part})
	for i in town.props_in(k): _ask_prop(k, i)
	if b.left == 0: _done(k)

func _ask_prop(k: int, i: int) -> void:
	var s: Dictionary = town.props[i].spec
	if not area.main.newlook or str(s.get("house", "")) != "": _ask(k, "%sprops/%s_影.png" % [s.pics, s.file], {"kind": "prop", "i": i, "part": "shadow"})      # 外头的影子是照左上来光画的，新样子里不叠
	_ask(k, "%sprops/%s.png" % [s.pics, s.file], {"kind": "prop", "i": i, "part": "node"})
	if area.main.newlook: _ask(k, "%sprops/%s_光.png" % [s.pics, s.file], {"kind": "prop", "i": i, "part": "lit"})

func _ask(k: int, path: String, job: Dictionary) -> void:
	path = look(path)                    # 有几张只有新样子才有（props/<名>_光.png）
	if not ResourceLoader.exists(path): return
	job["k"] = k
	job["path"] = path
	job["n"] = _waiting.size()
	job["d"] = 0.0
	blocks[k].left += 1
	_waiting.append(job)

func _drop(k: int) -> void:
	var b: Dictionary = blocks[k]
	b.state = OFF
	stats.drops += 1
	_waiting = _waiting.filter(func(j): return j.k != k)
	for path in _flying: _flying[path] = _flying[path].filter(func(j): return j.k != k)      # 已经在读的停不下来，读完扔掉
	for s in b.sprites:
		release(s.path)
		s.node.queue_free()
	b.sprites = []
	b.moving = []
	for h in b.held: release(h[0])
	b.held = []
	town.drop_block(k)
	block_off.emit(k)

func _drop_wide(i: int) -> void:
	var w: Dictionary = wides[i]
	w.state = OFF
	w.merge({"cover": 1.0, "kick": -1.0, "armed": true}, true)
	_waiting = _waiting.filter(func(j): return j.get("w", -1) != i)
	for path in _flying: _flying[path] = _flying[path].filter(func(j): return j.get("w", -1) != i)
	if w.node == null: return
	release(w.path)
	w.node.queue_free()
	w.node = null

func _drop_back(path: String) -> void:
	_backs.erase(path)
	_waiting = _waiting.filter(func(j): return j.kind != "back" or j.path != path)
	if _flying.has(path): _flying[path] = _flying[path].filter(func(j): return j.kind != "back")
	if not back.have.get(path, false): return
	back.put(path, null)
	release(path)

func _put_wide(i: int, tex: Texture2D) -> void:
	var w: Dictionary = wides[i]
	_ref(w.path, tex)
	w.state = ON
	var s: Node2D = SWAY.new() if w.spec.has("hang") else Sprite2D.new()
	s.name = "w%d" % i
	s.texture = tex
	if w.spec.has("hang"): s.spec = w.spec.hang
	else: s.centered = false
	if w.spec.has("cells"):
		s.hframes = int(w.spec.cells)
		s.frame = _cell(w)
	s.z_index = w.z
	s.position = w.at
	s.set_meta("order", i)
	s.set_meta("layer", str(w.spec.layer))
	if w.spec.get("add", false):           # 光柱：只加亮，不受 air.gd 的光管（不写 speed，它就不换材质）
		s.material = CanvasItemMaterial.new()
		s.material.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	else:
		s.set_meta("speed", w.ratio)
		s.set_meta("inside", w.spec.has("inside"))
	s.modulate.a = w.a * w.cover
	s.visible = s.modulate.a > 0.0
	w.node = s
	if w.path.get_file() == "大秤_动.png" and not w.spec.has("with"):
		var shelf := Sprite2D.new()
		shelf.texture = SCALE_LEDGE
		shelf.centered = false
		shelf.position = Vector2(16, 286)
		shelf.use_parent_material = true
		s.add_child(shelf)
	if w.spec.layer == "前景_伞" and not w.spec.has("with"):
		# 绳头本来只画到原图顶端。上鼓楼也看得到它一直连到上方。
		# 接上去的就是图里那根绳自己的一节（第 5 到 14 行，三格宽，正好一个花纹），一节节往上摞，接口看不出来。
		var cord := Node2D.new()
		cord.use_parent_material = true
		cord.draw.connect(func() -> void:
			for y in range(-int(UMBRELLA_ROPE) - 5, 5, 10): cord.draw_texture_rect_region(tex, Rect2(80, y, 3, 10), Rect2(73, 5, 3, 10)))
		s.add_child(cord)
	if w.spec.has("hang"): s.blow(area.main.clock, _still())
	over.add_child(s)
	var at := over.get_child_count() - 1
	while at > 0 and int(over.get_child(at - 1).get_meta("order")) > i: at -= 1      # 先到后到不一定，照单子上的次序排
	over.move_child(s, at)
	if w.spec.has("fades"): town.fade_with(str(w.spec.fades), s)

func _done(k: int) -> void:
	blocks[k].state = ON
	stats.load_ms.append((now() - blocks[k].t0) / 1000)
	block_on.emit(k)

# ---------------------------------------------------------------- 后台读
func _read() -> void:
	while true:
		_bell.wait()
		_lock.lock()
		var path := "" if _queue.is_empty() else _queue.pop_front() as String
		var stop := _quit
		_lock.unlock()
		if stop: return
		if path == "": continue
		_read_one(path)
		_back.post()

## 单独一个函数：返回以后这条线程手里不再留着图，图什么时候放掉都由主线程定
func _read_one(path: String) -> void:
	var t := Time.get_ticks_usec()
	var tex := ResourceLoader.load(path) as Texture2D
	_lock.lock()
	_got.append([path, tex, Time.get_ticks_usec() - t])
	_lock.unlock()

func _exit_tree() -> void:
	if _thread == null: return
	_lock.lock()
	_quit = true
	_lock.unlock()
	_bell.post()
	_thread.wait_to_finish()
	_thread = null

## 把读好的挂上去，再交下一批。all = 不限量
func _poll(all: bool) -> void:
	var room := PIXELS
	var n := 0
	var asked := 0
	while all or (room > 0 and n < COUNT):
		if _solo and not all and not _due.is_empty() and now() < _due[0]: break
		_lock.lock()
		var g: Variant = null if _got.is_empty() else _got.pop_front()
		_lock.unlock()
		if g == null: break
		_due.pop_front()
		var tex: Texture2D = g[1]
		var jobs: Array = _flying[g[0]]
		_flying.erase(g[0])
		if tex == null: push_error("读不了图 %s" % g[0])
		if jobs.is_empty(): continue             # 还没读好就走远了
		for j in jobs: _attach(j, tex)
		if tex: room -= tex.get_width() * tex.get_height()
		n += 1
	while _flying.size() < AHEAD_OF and not _waiting.is_empty() and (all or n < COUNT):
		var j: Dictionary = _waiting.pop_front()
		if _refs.has(j.path):                    # 别的块正用着同一张，直接拿
			_attach(j, load(j.path))
			n += 1
		elif _flying.has(j.path): _flying[j.path].append(j)
		else:
			_flying[j.path] = [j]
			if _thread == null:
				_thread = Thread.new()
				_thread.start(_read)
			_lock.lock()
			_queue.append(j.path)
			_lock.unlock()
			_bell.post()
			asked += 1
	if _solo and asked > 0: _wait_for(asked)

## headless：等后台把刚交的 n 张读完，再记下它们本来该什么时候到（一张接一张，从现在或者手上的读完算起）
func _wait_for(n: int) -> void:
	var t := now()
	for i in n: _back.wait()
	_paused += now() - t
	_free_at = maxi(_free_at, t)
	for g in _got.slice(_due.size()):
		_free_at += g[2]
		_due.append(_free_at)

func _attach(j: Dictionary, tex: Texture2D) -> void:
	if j.kind == "back":
		_backs[j.path] = ON
		if tex:
			_ref(j.path, tex)
			back.put(j.path, tex)
		return
	if j.kind == "wide":
		if tex: _put_wide(j.w, tex)
		return
	var b: Dictionary = blocks[j.k]
	b.left -= 1
	if tex:
		match j.kind:
			"sheet":
				_ref(j.path, tex)
				b.held.append([j.path, tex])
			"layer":
				_ref(j.path, tex)
				var s := Sprite2D.new()
				s.texture = tex
				s.centered = false
				s.z_index = z_of[str(j.spec.name)]
				var at: Vector2 = b.rect.position + area.v(j.spec.get("at", [0, 0]))
				s.position = at
				add_child(s)
				b.sprites.append({"node": s, "path": j.path, "ratio": area.v(j.spec.speed), "at": at, "below": float(j.spec.get("fade_below", 0.0)), "a": 1.0})
				if b.sprites[-1].ratio != Vector2.ONE or b.sprites[-1].below > 0.0: b.moving.append(b.sprites[-1])      # 每帧要管的只有这几张
			"house":
				_ref(j.path, tex)
				town.put_house(j.id, j.part, tex, j.path)
			"prop":
				_ref(j.path, tex)
				town.put_prop(j.i, j.part, tex, j.path)
	if b.left == 0 and b.state == LOADING: _done(j.k)

func _ref(path: String, tex: Texture2D) -> void:
	if not _refs.has(path):
		_refs[path] = [0, tex.get_width() * tex.get_height() * 4]
		stats.bytes += _refs[path][1]
		stats.peak_bytes = maxi(stats.peak_bytes, stats.bytes)
	_refs[path][0] += 1

func release(path: String) -> void:
	_refs[path][0] -= 1
	if _refs[path][0] == 0:
		stats.bytes -= _refs[path][1]
		_refs.erase(path)
		town.forget_image(path)

# ---------------------------------------------------------------- 一次等齐（刚进星球、换地方时用，会停住）
func finish(view: Rect2) -> void:
	_want(view)
	while busy():
		_poll(true)
		if busy(): OS.delay_usec(300)
	_free_at = 0                             # 都到齐了，后面的从头算

## 小物件挪到了 k 块：k 正开着就马上把图要来
func want_prop(i: int, k: int) -> void:
	if blocks[k].state == OFF: return
	_ask_prop(k, i)

## 小物件被拿起来了，它的图还在路上的话不用挂了
func cancel_prop(i: int) -> void:
	var gone := func(j) -> bool: return j.kind == "prop" and j.i == i
	for list in [_waiting] + _flying.values(): for j in list: if gone.call(j): blocks[j.k].left -= 1
	_waiting = _waiting.filter(func(j): return not gone.call(j))
	for path in _flying: _flying[path] = _flying[path].filter(func(j): return not gone.call(j))
	for k in blocks.size(): if blocks[k].state == LOADING and blocks[k].left == 0: _done(k)

func busy() -> bool:
	return not (_flying.is_empty() and _waiting.is_empty())

func block_at(p: Vector2) -> int:
	for k in blocks.size(): if (blocks[k].rect as Rect2).has_point(p): return k
	return -1

func is_on(k: int) -> bool:
	return blocks[k].state == ON

## 变身取地面的样子用：和这个框重叠、跟世界一起动、画在人后面的背景，从后往前
func solid(win: Rect2) -> Array:
	var out := []
	for b in blocks:
		if b.state == OFF or not win.intersects(b.rect): continue
		for s in b.sprites: if s.ratio == Vector2.ONE and s.node.z_index < area.chen_z: out.append(s)
	for w in wides: if w.state == ON and w.ratio == Vector2.ONE and not w.spec.has("hang") and (w.z <= int(z_of.main) or w.spec.has("stand")) and win.intersects(Rect2(w.at, w.size)): out.append(w)      # 房子前面的不算，能踩的棚顶（stand）算
	out.sort_custom(func(p, q): return p.node.z_index < q.node.z_index or p.node.z_index == q.node.z_index and p.get("n", 0) < q.get("n", 0))
	return out
