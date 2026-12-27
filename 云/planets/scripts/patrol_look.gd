extends Node2D
## 巡逻的人长什么样：一张动作图 + 一份 json，都在 art/patrol/<who>/（tools/pack_sheets.py 从 ../云/art/characters/<who> 拷来）。
## 换人不用改代码。json 里要有：
##   frame [宽,高]、anchor [脚底 x,y]、cols（一行几格）、anims {名字: {frames, loop, ms 可选}}，图朝右；
##   eyes 每帧一条 [x, y]；null = 这一帧看不见人（闭着眼、发晕、脸正对镜头）；
##   look 每帧头朝哪，度数：0 = 正前，往下是正，180 = 扭头看身后（不写就全是 0）；frames 里重复的帧号 = 停住；
##   tops 每帧头顶在第几行（拷的时候自动加）。
## 动作名缺了就按 BACKUP 往后找，所以图可以分批出。名字后面带 _up 的 = 本来坐着的人这时候是站着的；
## 带 _back 的 = 身子不动，头转到背后那边（站岗的人）。没有就用不带的。

const BACKUP := {
	"idle": ["idle"], "walk": ["walk"], "run": ["run", "walk"], "pause": ["watch", "idle"],
	"sleep": ["sleep", "idle"], "settle": ["sit_down", "sleep", "idle"], "doze": ["doze", "sleep", "idle"], "stir": ["stir", "idle"], "watch": ["watch", "idle"],
	"pre": ["pre", "idle"], "turn": ["turn", "idle"],
	"notice": ["notice", "idle"], "alert": ["alert", "notice", "idle"], "search": ["search", "idle"], "stunned": ["stunned", "idle"],
	# 帝国警察多出来的（police.gd）
	"whistle": ["whistle", "alert", "idle"], "lean": ["lean", "notice", "idle"], "giveup": ["giveup", "stop", "idle"], "grab": ["grab", "alert", "idle"],
	"carry": ["carry", "walk"], "hold": ["hold", "carry", "idle"], "putdown": ["putdown", "drop", "idle"], "sit": ["desk", "sit", "idle"], "sit_notice": ["sit_watch", "notice", "idle"], "rummage": ["rummage", "stamp", "sit", "idle"], "nap": ["nap", "sleep", "idle"],
	"wake": ["wake", "alert", "idle"], "busy": ["busy", "stamp", "idle"],
}

## 走路的第几格两脚并着（动作里的第几格，不是图里的）：从头一个起步，走到其中一格才停。没写的是第 0 格和正中间那格。tools/feet_check.py 量的，换了走路的图要再量
const FEET := {"sand_crowd_03": [2, 6], "sand_crowd_04": [2, 6], "sand_crowd_06": [2, 6], "sand_crowd_09": [2, 6], "sand_crowd_10": [2, 6], "sand_crowd_11": [2, 6], "sand_crowd_12": [2, 6], "sand_crowd_13": [2, 6], "sand_crowd_14": [2, 6], "sand_crowd_17": [2, 6], "sand_crowd_18": [2, 6], "sand_caisao": [2, 6], "sand_goose": [2, 6], "sand_guanxie": [1, 5], "sand_bianshu": [6, 13], "sand_roper": [2, 7], "sand_roper run": [2, 5], "sand_niu": [3, 9], "sand_niu_duanjiao": [3, 9]}
const BEAT := 0.1

var who := ""
var frame := 0
var book: Dictionary
var _spr := Sprite2D.new()
var _anim := ""
var _i := 0
var _t := 0.0
var _size: Vector2i
var _foot: Vector2i

static var _books := {}               # 大地图上人反复上下场，json 只读一次

func load_who(n: String) -> void:
	who = n
	if not _books.has(n): _books[n] = JSON.parse_string(FileAccess.get_file_as_string("res://planets/art/patrol/%s/%s.json" % [n, n]))
	book = _books[n]
	_size = Vector2i(int(book.frame[0]), int(book.frame[1]))
	_foot = Vector2i(int(book.anchor[0]), int(book.anchor[1]))
	_spr.texture = load("res://planets/art/patrol/%s/%s.png" % [n, n])
	_spr.centered = false
	_spr.region_enabled = true
	add_child(_spr)
	show_behind_parent = true
	play("idle", 1, 0.0)

## n 走路一圈几格
static func closed(name_: String, anim: String, n: int) -> Array:
	return FEET.get(name_ + " " + anim, FEET.get(name_, [0, n / 2]))

## 本来要走 sec 秒的，改成走几秒：到的时候正好两脚并着，挑离 sec 最近的。room = 最多给他几秒
static func stride(name_: String, anim: String, n: int, sec: float, room := INF) -> float:
	if sec <= 0.0: return 0.0
	var c := closed(name_, anim, n)
	var best := sec
	var off := INF
	var k := 1
	while true:
		var t: float = (int(c[k % 2]) - int(c[0]) + n * (k / 2)) * BEAT
		if t > room + 0.001 or absf(t - sec) >= off: return best
		off = absf(t - sec)
		best = t
		k += 1
	return best

## 走了 t 秒，放动作里的第几格。back = 倒着退
static func foot(name_: String, anim: String, n: int, t: float, back := false) -> int:
	return posmod(int(closed(name_, anim, n)[0]) + int(t / BEAT + 0.001) * (-1 if back else 1), n)

## 正迈到一半，这时候不许停
static func mid(name_: String, anim: String, n: int, i: int) -> bool:
	return not i in closed(name_, anim, n)

## 每人两张图的：<名>.png 画好了逆光，<名>_素.png 没画，帧一样，json 共用。平常用画好的；开着太阳光时 air.gd 来拿素的，不然压暗两遍、亮边叠两层。没有就是 null
func bare_sheet() -> Texture2D:
	return load(bare_path(who)) if ResourceLoader.exists(bare_path(who)) else null

static func bare_path(n: String) -> String:
	return "res://planets/art/patrol/%s/%s_素.png" % [n, n]

func play(want: String, facing: int, dt: float, tail := "") -> void:
	var a := "idle"
	for n in BACKUP.get(want, [want, "idle"]):
		if book.anims.has(n + tail) or book.anims.has(n):
			a = n + tail if book.anims.has(n + tail) else n
			break
	if a != _anim:
		_anim = a
		_i = 0
		_t = 0.0
	else:
		_t += dt
	var spec: Dictionary = book.anims[a]
	var n: int = spec.frames.size()
	var ms := _beat(a)
	if _t >= ms - 0.001:
		_t = maxf(_t - ms, 0.0)
		_i = (_i + 1) % n if spec.get("loop", true) else mini(_i + 1, n - 1)
	_show(int(spec.frames[_i]), facing)

## 不照动作表，直接停在图里的第几格（旁边有东西塌下来，愣一下）。下回 play 从头放
func pose(f: int, facing: int) -> void:
	_anim = ""
	_show(f, facing)

## 停在这个动作的第 i 格（pairs.gd 自己数到第几格）。和 play 接得上
func show_at(anim: String, i: int, facing: int) -> void:
	if not book.anims.has(anim): return play("idle", facing, 0.0)
	_anim = anim
	_i = i
	_t = 0.0
	_show(int(book.anims[anim].frames[i]), facing)

func _show(f: int, facing: int) -> void:
	frame = f
	var cols := int(book.cols)
	_spr.region_rect = Rect2i(Vector2i(frame % cols, frame / cols) * _size, _size)
	_spr.flip_h = facing < 0
	_spr.position = Vector2(-(_size.x - 1 - _foot.x) if facing < 0 else -_foot.x, -_foot.y - 1)

## 这个动作一帧多久。站着喘气每帧放两拍，不要急；frames 里已经靠重复帧号停住的，照着放
func _beat(a: String) -> float:
	var spec: Dictionary = book.anims[a]
	var slow: bool = a == "idle" and spec.frames[0] != spec.frames[1]
	return float(spec.get("ms", 200.0 if slow else 100.0)) / 1000.0

## 一遍放完要多久
func length(a: String) -> float:
	return _beat(a) * book.anims[a].frames.size()

func has_eyes() -> bool:
	return book.eyes[frame] != null

## 眼睛离脚底多远
func eye(facing: int) -> Vector2:
	var e: Array = book.eyes[frame]
	return Vector2((float(e[0]) - _foot.x) * facing, float(e[1]) - _foot.y - 1)

## 正在放哪个动作的第几格
func at() -> Array:
	return [_anim, _i]

## 这个动作第 i 格，攥着她的手离脚底多远（朝右时）。读 json 的 grip；没攥着返回 INF；整份没写就用胸口前面
func grip(a: String, i: int) -> Vector2:
	if not book.has("grip"): return Vector2(15, -38)
	if not book.anims.has(a): return Vector2.INF
	var g: Variant = book.grip[int(book.anims[a].frames[i])]
	return Vector2(float(g[0]) - _foot.x, float(g[1]) - _foot.y - 1) if g != null else Vector2.INF

## 往下低几度
func angle() -> float:
	return 0.0 if head() < 0 else float(book.look[frame])

## 这一帧头朝哪：1 = 和身子一样，-1 = 扭到身后
func head() -> int:
	return -1 if absf(float(book.look[frame])) > 90.0 else 1

## 只放一遍的动作放完了没有（循环的一直算放完）
func done() -> bool:
	var spec: Dictionary = book.anims[_anim]
	return bool(spec.get("loop", true)) or (_i == spec.frames.size() - 1 and _t >= 0.099 - 1.0 / 60.0)

## 头顶离脚底多高（负的），头上的记号放这上面
func top() -> float:
	var y: float = 9999.0
	for k in book.anims[_anim].frames: y = minf(y, book.tops[int(k)])
	return y - _foot.y - 1
