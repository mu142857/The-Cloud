extends Node2D
## 说书的卡住了。他讲到要紧处就停下来卖关子（suspense）；这时候她在台前变一下身，他一拍小几，举着扇子朝她点两下，打开扇接着讲，听的人往后一仰。
## 平常晌午、下午在集市茶馆二楼，头一天说给空桌子听，只有他自己指，第二天起有两位茶客上楼来听（world.json 的 slept_once）；换地方的日子傍晚在镇上晒场，大坑、二坑和两位茶客都在。设计 → ../云/docs/砂岩星球/第三天以后.md 第 5 件。
## 停多久，对着图数的（art/patrol/sand_teller，一格 0.1 秒，suspense 一共 24 格）：
##   第 0～1 格是图里 6、第 2～3 格是 7：扇子往上举，身上的颜色从绿变黄。第 4～9 格是 8：扇子举着不动，涨红了脸，就是「正停着」。第 10 格起放下扇子端茶、喝、瞟一眼。
##   她蜷成一团要 0.6 秒才算变成（look_hero.gd 的 CURL），和举着不动的那段一样长，光认那六格谁也赶不上。所以从举着不动起，到喝完茶（STOP）都算：这中间开始变的，或者这中间变好的。
## 一回卖关子只应一次；不出字，不进存档，天天能玩。飞碟在头顶不应。
## 只用现成的图（resident.gd 的 startle）。main.gd 的 load_area() 里建，没有他的地图自己走掉。

const WHO := "sand_teller"
const STOP := [0.4, 2.4]
const FRONT := [14.0, 150.0]             # 台前：离他多近到多远，他脸朝的那边
const EARS := 170.0                      # 多远以内算听书的
const LATE := 1.2                        # 赶在停着的时候开始变的，最迟多久变好还算
const POINT := [[8, 3], [7, 2], [8, 3], [7, 2], [8, 6], [7, 1], [6, 1], [4, 3], [5, 3], [4, 3]]      # [图里第几格, 停几拍]：举着扇子朝她点两下，涨红脸，打开扇接着讲
const LEAN := {                          # 听的人仰一下，各人挑自己图里头抬得最高、眼睛瞪得最大的那几格
	"sand_dakeng": [[2, 1], [3, 9], [2, 2], [0, 2]],
	"sand_erkeng": [[3, 1], [2, 6], [3, 2], [1, 2]],
	"sand_crowd_10": [[7, 7], [10, 4], [0, 2]],
	"sand_crowd_12": [[7, 7], [10, 4], [0, 2]],
	"sand_crowd_16": [[7, 7], [10, 4], [0, 2]],
}

var area: Node2D
var main: Node
var him: Node2D
var _look_in := 0.0
var _was := false                        # 上一帧她变着没有
var _free := true                        # 上一帧她是本来的样子
var _mark := -1.0                        # 停着的时候开始变，过了几秒。-1 = 没有
var _answered := false                   # 这一回卖关子应过了

func _ready() -> void:
	area = get_parent() as Node2D
	main = area.main
	if area.town == null or not main.player.look.has_method("hide_state"):
		queue_free()
		return
	name = "说书的停住"

func _find() -> void:
	him = null
	for n: Variant in main.residents:      # 里头可能有刚收走的，先看活不活
		if is_instance_valid(n) and not n.is_queued_for_deletion() and str(n.spec.who) == WHO and str(n.spec.get("act", "")) == "suspense": him = n

func _alive() -> bool: return is_instance_valid(him) and not him.is_queued_for_deletion()

func _physics_process(dt: float) -> void:
	var look: Node = main.player.look
	var now: bool = look.disguised()
	var free: bool = look.hide_state() == look.FREE
	var turned := now and not _was           # 这一帧变好了
	var began := _free and not free          # 这一帧开始变
	_was = now
	_free = free
	if not _alive():
		_look_in -= dt
		if _look_in > 0.0: return
		_look_in = 0.5
		_find()
		if not _alive(): return
	if main.air != null and float(main.air.hush) >= 0.6 or him.ducking():
		_mark = -1.0
		return
	var stops := _stopping()
	if not stops and _mark < 0.0: _answered = false
	if _mark >= 0.0: _mark += dt
	if began and stops and not _answered: _mark = 0.0
	if turned and not _answered and (stops or _mark >= 0.0) and _in_front():
		_answered = true
		_mark = -1.0
		_answer()
	elif _mark > LATE or _mark >= 0.0 and free: _mark = -1.0      # 变了一半弹回来的不算

## 他正停着吗
func _stopping() -> bool:
	return him.step == him.ACT and him.led.is_empty() and him._jolt.is_empty() and him._st >= STOP[0] and him._st < STOP[1]

## 她在他面前、同一层、同一间屋里
func _in_front() -> bool:
	var f: Vector2 = main.player.feet()
	var d: Vector2 = f - him.position
	if absf(d.y) > 14.0 or d.x * him.facing < FRONT[0] or d.x * him.facing > FRONT[1]: return false
	return area.town.inside(str(him.spec.house)) if him.spec.has("house") else not area.town.indoors(f)

func _answer() -> void:
	main.people.law.sfx("wood_knock")
	him.startle(POINT, 0.0)
	for n: Variant in main.residents:
		if not is_instance_valid(n) or n == him or n.is_queued_for_deletion() or not LEAN.has(str(n.spec.who)): continue
		var d: Vector2 = n.position - him.position
		if absf(d.x) > EARS or absf(d.y) > 14.0 or str(n.spec.get("house", "")) != str(him.spec.get("house", "")) or not n.led.is_empty(): continue
		n.startle(LEAN[str(n.spec.who)], 0.1 + absf(n.position.x - main.player.position.x) / 400.0)      # 离她近的先仰
