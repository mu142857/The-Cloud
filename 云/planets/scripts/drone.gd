extends Node2D
## 帝国飞碟：第一只在赶集路上空，新画面里集市和陶瓦镇的警察也都是它（data/drones.json 一共几只，各改了哪些数）。沿着路慢慢来回飞，一道灯照着底下，照见动的、照见没变成东西的，就把人捞起来放回路口。
## 规矩的数 → data/drone.json（tools/drone_data.py 从设计稿抄的，别手改）；长相和压迫感的数 → data/drone_look.json。
## 不开窗口看样子：tools/drone_look.py，和这里算法一样，改一边要改另一边。
##
## 看见：站在光里不动，1.5 秒；在动（走、跳、蜷到一半、往外伸），0.35 秒；变好了，照多久都没事。离开光，1 秒慢慢忘掉。
## 照不到：写在 cover 里的两处（板桥底下、车棚底下）。灯画出来也是碰到那两处的顶就停。
## 抓到：光收窄罩住她 → 吸起来，钩子伸下来 → 咬住后领，抖两下，偷来的一件件从大衣里掉出来，飞到钩子上；没有就什么都不掉，它歪一下头 → 横着飞，飞着飞着画面暗进深褐里 → 放回上一个躲的地方（stops；一个都没到过就是 retry.first），自己变成罐子 → 在她头顶再停一会儿看这只罐子，按键只晃一下 → 灯灭 0.3 秒，亮着飞回去，路上照到动的照样抓。头一回一共 4.7 秒，今天第二回起 2.65 秒（五只合着记，law.nabbed），见 FIRST、AGAIN。
## 扣了东西：放开她以后不直接回去，合着灯，钩子上挂一只布包往桌子那边飞。桌子近就飞到桌上放下，远就飞出镜头算送到；再空着钩子、黑着灯回来，到了地方灯才慢慢亮。
## 同一处连着被抓三次，第三次灯灭 2 秒，放她过去。赶集路那只不扣东西，也不抖。数在 drone.json 的 retry，为什么这么定看设计稿。
##   落了地才变，一按键就还原；只有板桥底下照不到，不用变。
## 位置只看 _t（这一趟走了几秒），她走远了它照样走，不用存。
##
## 压迫感：离她 520 像素开始，60 以内最重，来和走是同一条曲线。这个数推给 air.press，灯、长影子、布、路人、居民自己去读。
## 机身有分量：远的时候高，近了慢慢沉下来；到她头上停住、眯着眼盯，灯自己从她身上扫过去，赖一会儿才追上去（drag、sunk）。at 是灯照的地方，规矩只看它；eye 是机身和灯口在哪，只管画。
## 它走的时候颜色从远处、从天上先流回来（ebb），沙粒落下，布再动，鸟最后回来。布和人停没停看 air.hush。
## 从后往前：东西的长影子 →（人）→ 灯 → 沙 → 鸟 → 断线 → 眼 → 机身和眼皮 →（最前面的剪影）→ 抽颜色的那张片（先压过来的大影子也在里头，它要爬上货包和罐子）。
## 沙一颗也不用脚本算，全在 drone_dust.gdshader 的顶点里。
## 闭着眼飞的那只（rule.shut，粮行街）：两头停下来才睁眼亮灯，路上合着眼、没有灯，撞上也不抓。睁眼前 warn 秒先抖两下眼皮、灯漏一点光。
## 桌上有赃物的时候，有 watch 的那只（西街）巡一趟街、守两趟桌子：只在两头停着的时候换下一头飞到哪，不跳。
## 坐在烟囱上的那只（rule.lid，lid.gd）：在哪、灯亮几成、眼皮睁多大都问 lid.gd，照见、抓走还是这里的规矩。
## law.gd 建，挂在区域底下，跟着区域一起放掉。

const RULES := "res://planets/data/drone.json"
const LIST := "res://planets/data/drones.json"
const LOOKS := "res://planets/data/drone_look.json"
const PICS := "res://planets/art/newlook/drone/"       # 机身、眼、眼皮、断线四张，一个大小的格子，灯心对着同一点。数在 drone_look.json 的「机身」
const HUM := "res://planets/audio/sfx/drone_hum.wav"   # 低沉的嗡声，循环的。tools/drone_sfx.py 做的
const VIEW := Vector2(480, 270)
const FAR := 760.0                             # 离这么远就什么都不画
const BEAT := 0.05                             # 影子、沙、鸟多久重画一次
const WING := [[-1, 0, 0, 0, -1], [0, 0, 0, 0, 0], [1, 0, 0, 0, 1], [0, 0, 0, 0, 0]]
const HOOK := 50.0                             # 钩子放到最长，钩尖在灯口下几像素
const NECK := 38.0                             # 她的后领比脚高几像素（look_hero.gd 的 nape()）
const INK := Color(0.106, 0.043, 0.035)       # 换地方的时候画面往这个色里暗：和钻洞的 mouth.gdshader 一个深暖褐
const PEEP := 2.0                              # 她躲进门，灯在门口停几秒
const COUNT := 1.8                             # 桌上少了东西，停下来数几秒
const COUNT_WARY := 0.7                        # 丢过东西以后，每一趟多停几秒
const FIRST := {"grab": 0.35, "lift": 0.75, "bite": 0.6, "away": 0.9, "lower": 0.9, "land": 0.4, "hover": 0.8, "dim": 0.35, "shake": 0.19, "flight": 0.55, "cock": 0.55}      # 今天头一回，4.7 秒。dim = 暗下去、亮起来几秒，shake = 抖一下几秒，flight = 一件东西掉出来到收进去，cock = 歪头几秒
const AGAIN := {"grab": 0.25, "lift": 0.4, "bite": 0.45, "away": 0.4, "lower": 0.45, "land": 0.25, "hover": 0.45, "dim": 0.22, "shake": 0.13, "flight": 0.4, "cock": 0.34}      # 第二回起，2.65 秒
const BAG := "res://planets/art/newlook/tether/布包.png"      # 和赶集路桥上那只是同一张
const BAG_CELL := Vector2(64, 64)
const BAG_FOOT := Vector2(32, 60)
const BAG_EAR := Vector2(32, 28)               # 吊着的那一格，钩子咬在哪
const NEAR_DESK := 700.0                       # 桌子在这么近就飞到桌上放下，再远只飞出镜头
const TRIP_HOOK := 30.0                        # 空着回来，钩子还垂着几像素
const COWER: Array[float] = [330.0, 130.0]     # 摊主几时缩、几时松开，见 looms()。数是 tools/cower_check.py 核的
const CLOSE := 175.0
const VOICE := {"ring": [0.0], "pitch": 1.0, "hum": 1.0}      # 光听认得出是哪一只：铃隔几秒响一下、多高，嗡声多高。各只的在 drones.json 的 voice
const DIP := [0.24, 0.32]                       # 铃响一下，天跟着暗一下：多长（越低的铃越长，除以音高的平方）、多暗
const EYE_SHUT := 0.25                         # 闭着眼飞的那只，眼睛合上的时候天只暗几成
const DOUBT := [46.0, 0.9, 16.0]               # 她变好了、灯刚过去：过了几像素回头、看几秒、机身往回探几像素
const TIRED := 3                               # 她一直待在这一段里，同一只的铃第几回起减半（声音和天暗都减）。走远了再回来从头数
const FALL := 0.1                              # 松了钩，最后 8 像素是掉下去的，几秒
const GLIMPSE := 150.0                         # 它拎着布包走的时候，镜头往那边让几像素。再多她就到画面边上了
const TOUR := {"fade": 0.35, "stay": 0.6, "most": 4.0, "flag": "desk_shown"}      # 桌子在远处，头一回被扣：切去桌子看一眼。暗、亮各几秒，东西摆出来再停几秒，最多几秒，整个存档只演一回
const FADE_OUT := 0.8                          # 清掉以后天亮回来，每秒几成
const HURRY := 3.0                             # 赶回桌子的时候，是平常的几倍快
const HURRY_TO := 150.0                        # 离桌子这么近就不赶了
const WARM := 2.0                              # 送完回来先响铃，几秒以后灯全亮。最后 0.6 秒才亮起来
const SOON := 2.0                              # 她在它身后、一掉头就照得到：掉头前几秒先响铃，眼睛先转过来。变东西要 1.1 秒
const FIRST_LOOK := 390.0                      # 她离这一段的头还有几像素，它还全在镜头外头
const LEAST := 1.8                             # 响了铃，至少隔几秒才许掉头
enum { FLY, GRAB, LIFT, BITE, AWAY, LOWER, LAND, HOVER, BACK, BAIT, SLEEP, SEND, DOWN }
const DOZE_UP := 1.7                           # 醒了几秒以后掉草屑、竖着升
const DOZE_GO := 2.4                           # 几秒以后横着滑出去
const DOZE_LIFT := 14.0                        # 先竖着升几像素
const GLIDE := 200.0                           # 滑到起飞点平均多快

var law: Node
var main: Node
var area: Node2D
var rule: Dictionary
var own_: Dictionary                           # drones.json 里它自己那一条，没掺别的
var spec: Dictionary
var hue := {}                                  # 名字 → 颜色
var home := Vector2.ZERO                       # 镇坐标的 0,0 在世界哪里
var state := FLY
var press := 0.0                               # 现在有多近，0～1
var quiet := 0.0                               # 布和人该停几成。有好几只，law.gd 的 weigh() 取最重的推给 air
var seen := 0.0                                # 看见了几成，1 = 抓
var way := -1                                  # 往哪边飞
var at := Vector2.ZERO                         # 灯照在哪：x 是光正中，y 是灯口的高。世界坐标
var eye := Vector2.ZERO                        # 机身的灯口现在在哪
var ebb := 0.0                                 # 0 它在来，1 它在走
var caught_n := 0

var _t := 0.0                                  # 这一趟飞了几秒。开头在最东边，正要往西
var _pace := 1.0                               # 这一趟走得多快，1 = 照设计的速度
var _st := 0.0                                 # 这个状态几秒了
var _off := 0.0                                # 离开巡的那条线多远：下来捞人、飞回去的时候
var _off0 := 0.0
var _from := Vector2.ZERO                      # 她被罩住的时候在哪
var _low := 60.0                               # 灯在地上半宽
var _power := 1.0
var _lag := 0.0                                # 拖着的断线往后甩多少
var _lag_v := 0.0
var _was := 0.0
var _clock := 0.0
var _left := 0.0
var _flee := -1.0                              # 鸟飞了几秒，-1 = 还歇着
var _knell: Array = []                         # 还没响的铃：[再过几秒, 多高]
var _dips: Array = []                          # 铃一响天光暗一下：每一下过了几秒
var _tour := -1                                # 切去桌子看一眼演到哪一截：0 暗下去 1 看着 2 再暗下去 3 亮回来，-1 = 没在演
var _tour_t := 0.0
var _tour_dark := 0.0                          # 这一截开头暗到几成
var _rings := 0                                # 她待在这一段里，听它响过几回
var _land_x := 0.0                             # 松钩那一刻她偏了几像素
var _eyed := 0.0                               # 她变好了，盯了她几秒
var _doubt := -1.0                             # 走开了又回头看她几秒了，-1 = 没在看
var _doubts := 0                               # 盯过几趟。头一趟一定回头，往后隔一趟一次
var _back := -1.0                              # 鸟往回飞几秒了
var _rest := 9.0                               # 鸟落下来歇了几秒
var _aside := 0.0                              # 机身比灯照的地方偏多少
var _sunk := 0.0
var _dark := 0.3                               # 放开她以后灯灭几秒，这段时间不看人
var _same := [-9, 0]                           # 在哪个躲的地方、连着被抓几次
var _jolt := 9.0                               # 头顶停着的时候她按了键：过去几秒
var _tilted: Sprite2D                          # 正歪着的那张图，和它本来放哪
var _seat := Vector2.ZERO
var _tip := 1.0                                # 罐子往哪边歪；0 = 原地蹦一下
var _pics := {}                                # 四张图
var _face := [-1, -1, -1, -1]                  # 正画着的：歪第几行、叶子第几格、眼皮第几格、眼睛第几格。变了才重画
var _lean := 0.0                               # 歪几度，负的 = 西头低
var _lean_v := 0.0
var _slow := 0.0                               # 抹平了的快慢，拿来看它是不是在急刹
var _fast := false                             # 刚才飞得快，这会儿刹住就抖一下
var _jar := 9.0                                # 抖了几秒，和照着哪一串抖
var _jars: Array = []
var _told := 0                                 # 掉头前的铃响过了，那会儿往哪边飞。0 = 没响
var _came := 0.0                               # 上一帧她在哪（镇坐标）
var _bell_at := -99.0                          # 上一声铃什么时候响的
var _open := false                             # 她正露在它照得到的那一段里：在这一层、没进棚没进屋
static var _spots := {}                         # 哪一只 → 上回拨到 easy_to 里第几个，下回换一个
var _halt := 0.0                               # 她刚露出来、灯马上就到：灯先原地顿几秒
var _halt_all := 0.0                           # 这一回一共顿几秒
var _calm := 0.0                               # 没在顿、没在盯她，过了几秒
var _nod := 0.0                                # 自己的小动作：机身低几像素，负的 = 抬起来
var _rock := 0.0                               # 自己的小动作：多歪几度，负的 = 西头低
var _squint := -1                              # 自己的小动作：眼皮第几格，-1 = 照平常
var _dart := INF                               # 自己的小动作：瞳仁往哪边，INF = 照平常
var _near := false                             # 顿的时候灯已经贴着她了：刹得急一点，别滑到她身上
var _halted := 0                               # 往哪边飞的这一趟顿过了。一趟只顿一回
var _told_at := -99.0                          # 什么时候响的
var _rang := false                             # 这一趟来，铃响过了没有
var _stop := -1                                # 她到过的最后一个躲的地方，stops 里第几个
var _shook: Sprite2D                           # 正在抖的那张伪装
var _flee_way := 1.0
var _black := Color.BLACK
var _land := {}                                # 世界 x → 地面 y
var _roof := {}                                # 世界 x → 头上的板面 y，没有是 0
var _tops: Array = []                          # cover 那两处头上的平台：[左头, 右头]
var _sand: MultiMeshInstance2D
var _cast: Node2D
var _beam: ColorRect
var _rim: Node2D
var _dust: Node2D
var _hull: Node2D
var _eye: Node2D
var _wire: Node2D
var _drain: ColorRect
var _copy: BackBufferCopy
var _up := 0.0                                 # 灯口比平时高低多少，负的 = 更高。放她下来的时候机身自己降下来
var _up0 := 0.0
var _perch := INF                              # 放回高处（房顶）的时候，那儿的地面 y
var _toward := 1.0                             # 钩着她往哪边飞
var _go_v := 0.0                               # 飞得多快
var _reach := 0.0                              # 钩子放下来多长
var _swing := 0.0                              # 钩子甩开几像素
var _swing_v := 0.0
var _hooks := {}                               # 钩子.json
var _chain: Node2D                             # 链条在她后面
var _claw: Node2D                              # 最底下 8 行在她前面，咬着领子
var _rider := Vector2.INF                      # 她骑着粮袋的时候，上一帧在哪
var _rode := 9.0                               # 停住几秒了
var _hum: AudioStreamPlayer
var _strain := 0.0
var _in := false                               # 她在屋里
var _peep := -1.0                              # 她刚躲进门：灯停在门口往里张望了几秒，-1 = 没在张望
var _porch := 0.0                              # 哪扇门，世界 x
var _desk_x: float = INF                       # 底下那张桌子，世界 x
var _wary: bool = false                        # 从桌上丢过东西
var _round: bool = false                       # 给桌上的动静闹醒的：到了桌边要来回绕一圈才走
var _about: bool = false                       # 听见响了，正停下来要掉头
var _short: bool = false                       # 刚少了一件，还没数过
var _count: float = -1.0                       # 停在桌子上头数了几秒，-1 = 没在数
var _counted: bool = false                     # 这一趟已经数过了
var _glance: float = 0.0                       # 回头看，还剩几秒
var _glance_at: Vector2 = Vector2.INF
var led: Node = null                           # tether.gd：BAIT 的时候整个听它的；平时它只借机身去钩一下牛
var heel := 0.0                                # tether.gd：被绳子扯着歪几度，东头低。0 = 没扯着，照自己飞的歪
var soot: Texture2D = null                    # lid.gd 给的：坐烟囱的那只身上蹭的煤灰
var _rim_at := INF                             # lid.gd：烟囱口的砖沿比灯心低几像素。INF = 没坐在里头
var steep := {}                                # tether.gd 给的：歪得更狠的三行，{机身, 眼皮, 歪几度}
var tug := Vector2.ZERO                        # 机身另外偏多少，灯照的地方不跟着动

var _sec: Dictionary = FIRST                   # 这一回照哪份时间表
var _jog: float = 0.0                          # 正抖着：钩子往上提几像素
var _loot: Array[String] = []                  # 这一回掉出来的，一件一项
var _rung: int = 0                             # 掉了几件、响过几声
var _ticked: float = 0.0                       # 上一声是什么时候
var _shaken: float = -1.0                      # 从咬住算起几秒，-1 = 没在抖
var _bag: Dictionary = {}                      # 扣下的 {物品: 个数}，还没送到
var _bag_to: String = ""                       # 送到哪张桌
var _bag_put: Rect2 = Rect2()                  # 那张桌子在哪
var _hung: bool = false                        # 布包正在钩子上
var _drop: Dictionary = {}                     # 正往桌上落的布包：{at 底下正中, v, y 桌面, t 落稳几秒}
var _sx: float = 0.0                           # 送东西的时候机身在世界哪里
var _gone: float = -1.0                        # 放下布包几秒了
var _trip: bool = false                        # 正空着钩子回来
var _warm: float = 9.0                         # 回来以后灯亮了几秒
var _loose: Node2D                             # 布包，在她前面、钩子后面
var _bright: Node2D                            # 掉出来的东西。在抽颜色那张片上头：四下都灰了，只有它们还是本来的颜色，不然八格大看不见
var _laden: bool = false                       # 桌上有赃物
var _end: int = 0                              # 正停在哪一头：-1 西，1 东，0 路上
var _again: int = 0                            # 偷过的摊子再看一眼：1 飞过去了，等着抖；2 抖了，正往回飞；3 看过了，正掉头接着走
var _spot: float = 0.0                         # 哪个摊子，世界 x
var _last_x: float = INF                       # 上一帧灯在哪
var _rush: bool = false                        # 巡街的时候桌上少了东西：正往回赶
var _lap: int = 0                              # 0 = 这一趟巡街，1、2 = 守桌子的第几趟
var nest: Node2D = null                        # 早上睡的窝（nest.gd）；没有就不睡
var _doze := -1.0                              # 醒了几秒，-1 = 还睡着

func build(l: Node, own := {}) -> void:
	law = l
	main = l.main
	area = main.area
	name = "Drone_" + str(own.get("id", ""))
	home = area.book.home_at
	rule = (JSON.parse_string(FileAccess.get_file_as_string(RULES)) as Dictionary).drone
	own_ = own
	rule.merge(own, true)
	if own.has("first"): rule.retry.first = own.first
	spec = JSON.parse_string(FileAccess.get_file_as_string(LOOKS))
	for k in spec["色"]: hue[k] = Color(str(spec["色"][k]))
	_low = float(rule.light_w) / 2.0
	for c in rule.cover:
		if c.has("top"):                                        # 头上不是站得住的平台（挑出来的窗、布棚）：底边在哪写在数里，灯画到那儿为止
			_tops.append([home + Vector2(c.x0, c.top), home + Vector2(c.x1, c.top)])
			continue
		var mid: float = home.x + (float(c.x0) + float(c.x1)) / 2.0
		for f in area.floor_paths:
			var a: Vector2 = f.points[0]
			var b: Vector2 = f.points[f.points.size() - 1]
			if f.kind == "platform" and a.x <= mid and b.x >= mid and a.y - home.y < float(c.feet_below) and a.y - home.y > float(rule.lens_y): _tops.append([a, b])
	_build_visuals(own)
	process_priority = 92                                     # 等人和镜头都走完这一帧
	if int(rule.start_dir) > 0: _t = _leg() + float(rule.hold)
	_was = float(rule.start)
	_place()
	_show(false)

## 镇上和荒野共用机身、眼、钩子、光、沙和投影。巡逻和抓捕分别由各自的关卡决定。
func _build_visuals(own: Dictionary) -> void:
	var z: int = area.chen_z - (int(area.town.Z.player) - int(area.town.Z.wall) if area.town else 4)          # 房子前面、街上的小物件后面
	_cast = _canvas(z, _draw_cast)
	var flat := ShaderMaterial.new()
	flat.shader = load("res://planets/scripts/drone_cast.gdshader")
	_cast.material = flat
	var lamp: Dictionary = spec["灯"]
	var same := {"half_top": float(rule.light_top) / 2.0, "core": Vector2(lamp["芯"][0], lamp["芯"][1]), "grit": lamp["粒"], "faint": lamp["底"], "murk_k": lamp["灰"], "plank": lamp["板宽"], "slit": lamp["缝"], "pool_deep": lamp["地厚"]}
	_rim = _canvas(area.chen_z + 1, _draw_rim)
	var edge := ShaderMaterial.new()
	edge.shader = load("res://planets/scripts/drone_rim.gdshader")
	_rim.material = edge
	_beam = _sheet("res://planets/scripts/drone_beam.gdshader", area.chen_z + 3, same)
	_push(_beam, {"glow": _v3(lamp["加"]) / 255.0, "glow_low": _v3(lamp["地"]) / 255.0, "fleck": float(lamp["屑"]) / 255.0, "veil": float(lamp["盖"])})
	_beam.size = Vector2(240, 290)
	_sow()
	_push(_sand, same)
	_dust = _canvas(area.chen_z + 4, _draw_birds)
	_dust.material = CanvasItemMaterial.new()                 # 自己带一份材质，air.gd 就不来染它
	for n: String in ["机身", "眼", "眼皮", "断线"]: _pics[n] = load(PICS + n + ".png")
	_wire = _canvas(area.chen_z + 5, _draw_wire)              # 眼窝是空的，眼要在机身后面
	_eye = _canvas(area.chen_z + 5, _draw_eye)
	_hull = _canvas(area.chen_z + 6, _draw_hull)
	_pics["钩子"] = load(PICS + "钩子.png")
	_hooks = JSON.parse_string(FileAccess.get_file_as_string(PICS + "钩子.json"))
	_chain = _canvas(area.chen_z - 1, _draw_chain)
	_loose = _canvas(area.chen_z + 1, _draw_loose)
	_bright = _canvas(3991, _draw_loot)
	_claw = _canvas(area.chen_z + 1, _draw_claw)
	if own.has("seize") and ResourceLoader.exists(BAG): _pics["布包"] = load(BAG)
	for n: Node2D in [_wire, _eye, _hull, _chain, _claw, _loose, _bright]: n.material = CanvasItemMaterial.new()
	var q: Dictionary = spec["抽"]
	_copy = BackBufferCopy.new()                              # 两只离得近的时候各抽各的，后一只要读到前一只抽完的
	_copy.copy_mode = BackBufferCopy.COPY_MODE_VIEWPORT
	_copy.z_index = 3990
	add_child(_copy)
	_drain = _sheet("res://planets/scripts/drone_air.gdshader", 3990, same)      # 在 indoor.gd 那张片（4000）底下
	_drain.size = VIEW
	_push(_drain, {"spread": q["漫"], "reach": q["远"], "hard": q["硬"], "ash": _v3(q["灰"]), "drained": q["几成"], "near_dark": q["身边暗"], "corners": q["四角"], "kept": q["光里留"], "bright_kept": q["亮处留"], "her_kept": q["留她"], "ebb_by": Vector2(q["退"][0], q["退"][1])})
	var g: Dictionary = spec["大影"]
	_push(_drain, {"shade_by": _v3(g["乘"]), "shade_size": Vector4(g["前"], g["后"], g["厚"], g["高"]), "shade_soft": g["边"], "shade_full": g["几成到位"], "shade_dim": g["天暗了留"]})

func _canvas(z: int, fn: Callable) -> Node2D:
	var n := Node2D.new()
	n.z_index = z
	n.draw.connect(fn)
	add_child(n)
	return n

func _sheet(path: String, z: int, un: Dictionary) -> ColorRect:
	var r := ColorRect.new()
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	r.z_index = z
	var m := ShaderMaterial.new()
	m.shader = load(path)
	r.material = m
	add_child(r)
	_push(r, un)
	return r

func _push(on: CanvasItem, un: Dictionary) -> void:
	for k in un: (on.material as ShaderMaterial).set_shader_parameter(k, un[k])

static func _v3(a: Array) -> Vector3:
	return Vector3(float(a[0]), float(a[1]), float(a[2]))

## 区域放掉的时候正提着她：放开手，别的由换区域的那边摆
func _exit_tree() -> void:
	if not is_instance_valid(main): return
	if is_instance_valid(nest):
		nest.full = false
		nest.sun = -1.0
	press = 0.0
	quiet = 0.0
	if is_instance_valid(law): law.weigh()
	if _tour >= 0: _tour_end()
	_arrive()
	if _holding(): _free_her()

# ================================================================ 飞到哪
func _ease() -> float:
	return float(rule.get("ease", spec["起停"]))

## 单程几秒：起停多花的时间另算，中间那段正好是设计的速度
func _leg() -> float:
	return (float(rule.to) - float(rule.from)) / float(rule.speed) + _ease()

## 再过几秒掉头。闭着眼飞的停稳了才睁眼，用不着
func _to_turn() -> float:
	if rule.has("shut") or rule.has("lid"): return INF
	var half: float = _leg() + float(rule.hold)
	var cut: float = maxf(float(rule.hold) - float(own_.watch.hold), 0.0) if _laden and own_.has("watch") else 0.0      # 桌上有赃物，到了西头会少停一会儿
	return half - fposmod(_t, half) - cut

## 它在 stop（世界 x）掉头的话，是不是会把刚照过的她又照上。一直在灯底下的不算
func _over_again(stop: float) -> bool:
	var feet: Vector2 = main.player.feet()
	var gap: float = (at.x - feet.x) * way
	var wide: float = float(rule.light_w) / 2.0
	var fall: float = clampf((feet.y - at.y) / maxf(land(at.x) - at.y, 1.0), 0.0, 1.0)      # 房顶上的光圈窄，还跟着机身偏一点
	var half: float = lerpf(float(rule.light_top) / 2.0, wide, fall)
	return _level() > 0.5 and gap > -wide and gap <= float(spec["机身"]["铃"]) and (stop - feet.x) * way >= half - 4.0 - 50.0 * (1.0 - fall)

## 掉头前先响一声，眼睛先转过来：站在路的一头也来得及变
func _tell() -> void:
	if _told != 0 or state != FLY or rule.has("shut") or rule.has("lid"): return
	var quick: float = maxf(_keep_time(), 1.0) * (HURRY if _rush else 1.0)
	if not _about and _to_turn() > SOON * quick: return
	if not _over_again(at.x if _about else home.x + float(rule.to if way > 0 else rule.from)): return
	_told = way
	_told_at = _clock
	_glance_at = main.player.feet() - Vector2(0, 16)
	_glance = 1.2
	_bell()

## 铃响的时候她不在边上，响过了才从棚底下、门里、别的层、路外头进来，灯两秒内就到：补一声短的，眼睛转过来，灯原地顿一下再接着扫，凑够 LEAST 秒。
## 跟滑子一个钟的顿完由 _keep_time() 慢慢赶回去：从街上爬到鼓楼顶比赶回去还久，绳子上的空当不变
func _late() -> void:
	var feet: Vector2 = main.player.feet()
	var x: float = feet.x - home.x
	var reach: float = float(rule.light_w) / 2.0
	var was: bool = _open
	if way != _halted: _halted = 0
	if state != FLY: _halt = 0.0
	_open = state == FLY and _level() > 0.5 and not _covered(feet - home) and x > float(rule.from) - reach and x < float(rule.to) + reach
	if was or not _open or rule.has("shut") or rule.has("lid") or _clock - _bell_at < 1.0 or absf(at.x - feet.x) < reach: return      # 灯就在头上，她看得见
	var quick: float = maxf(_keep_time(), 1.0) * (HURRY if _rush else 1.0)
	for i: int in 20:
		if absf(float(where(_t + (i + 1) * 0.1 * quick)[0]) - x) > reach: continue
		_glance_at = feet - Vector2(0, 16)
		_glance = 1.2
		_bell(true)
		if _halted == 0 and not _about:
			_halted = way
			_halt = LEAST - i * 0.1 / (1.35 if rule.has("sync") else 1.0)      # 1.35 = 顿完往回赶的时候快几成
			_near = i < 2
			_halt_all = _halt
		return

func _bell(brief := false) -> void:
	_rang = true
	_bell_at = _clock
	_shake(spec["机身"]["铃抖"])
	_lag_v += 60.0 * way                                           # 铃自己荡一下
	if brief: _knell.append([0.0, float(_voice("pitch")) * 1.15, true])
	else: _ring()

## 跟滑子一个钟的：被耽误了（盯她、捞她）就慢慢赶回拍子上，不跳
func _keep_time() -> float:
	if not rule.has("sync") or not is_instance_valid(law.slider_wire): return 1.0
	var lap: float = 2.0 * (_leg() + float(rule.hold))
	var off: float = fposmod(float(law.slider_wire._t) + float(rule.lead) + lap / 2.0 - _t + lap / 2.0, lap) - lap / 2.0      # 滑子从 0 秒往右；它从 0 秒往左，差半趟
	return 1.0 + clampf(off * 0.6, -0.35, 0.35)

## 这一趟第 t 秒：[镇坐标 x, 往哪边]。两头慢慢停、慢慢起步
func where(t: float) -> Array:
	if rule.has("lid"): return [led.lens().x if is_instance_valid(led) else float(rule.start), -1]
	var leg: float = _leg()
	var hold := float(rule.hold)
	t = fposmod(t, 2.0 * (leg + hold))
	var west := t < leg + hold
	var u := minf((t if west else t - leg - hold) / leg, 1.0)
	var e: float = _ease() / leg
	var k := 0.0
	if u < e: k = u * u / (2.0 * e) / (1.0 - e)
	elif u <= 1.0 - e: k = (u - e / 2.0) / (1.0 - e)
	else: k = 1.0 - (1.0 - u) * (1.0 - u) / (2.0 * e) / (1.0 - e)
	return [lerpf(rule.to, rule.from, k) if west else lerpf(rule.from, rule.to, k), -1 if west else 1]

## 闭着眼飞的：这一趟第 t 秒，离这一头停稳几秒了。负的 = 还在路上
func _parked(t: float) -> float:
	return fposmod(t, _leg() + float(rule.hold)) - _leg()

## 灯亮几成。路上不亮；停稳以后先漏两下光，warn 秒整才全亮；起飞那一下很快收掉
func _wink() -> float:
	if state != FLY: return 0.0
	var w: float = _parked(_t)
	var warn: float = float(rule.shut.warn)
	if w < 0.0: return 1.0 - smoothstep(0.0, float(rule.shut.close), w + _leg())
	if w >= warn: return 1.0
	return maxf(0.25 if _twitch(w / warn) else 0.08, smoothstep(warn - 0.1, warn, w))

## 抖两下：0.2 到 0.4、0.6 到 0.8 眼皮掀开一条缝
static func _twitch(k: float) -> bool:
	return k >= 0.2 and k < 0.4 or k >= 0.6 and k < 0.8

## 闭着眼飞的眼皮第几格，-1 = 睁着，照平常的来
func _shut_lid() -> int:
	if state == BACK: return 4
	if state == SLEEP: return 4 if _doze > DOZE_GO + 0.35 else -1       # 起飞了又合上
	if state != FLY: return -1
	var w: float = _parked(_t)
	if w >= float(rule.shut.warn): return -1
	return 3 if w >= 0.0 and (_twitch(w / float(rule.shut.warn)) or w > float(rule.shut.warn) - 0.08) or w < 0.0 and w + _leg() < float(rule.shut.close) / 2.0 else 4

## 灯口平时在多高
func _lens() -> float:
	if rule.has("lid"): return home.y + (led.lens().y if is_instance_valid(led) else float(rule.lens_y))
	return home.y + float(rule.lens_y) + _sunk + float(spec["浮"]) * sin(_clock * 1.7)

## 正管着她
func _holding() -> bool:
	return not state in [FLY, BACK, BAIT, SLEEP, SEND]

func _place() -> void:
	var p := where(_t)
	way = p[1]
	at = Vector2(home.x + float(p[0]) + _off, _lens() + _up)
	eye = at + Vector2(_aside, _nod) + tug
	if state == SLEEP: _lie()

## 她变好了，灯到她身上就慢下来，正中的时候几乎停住，看够了再走。没变的时候照旧匀速，规矩的数不变
func _dwell(dt: float) -> float:
	var g: Array = spec["盯"]["停灯"]
	var her: Vector2 = main.player.feet() - home
	var on: bool = state == FLY and main.player.look.disguised() and _level() > 0.5 and not _covered(her)
	if rule.has("shut"): on = false                          # 本来就停着看，不用再慢
	if _rush and (state != FLY or not _about and absf(_desk_x - at.x) < HURRY_TO): _rush = false      # 快到桌子了，照平常的来
	var fast: float = HURRY if _rush else 1.0
	var want: float = 0.0 if _about or _count >= 0.0 or _peep >= 0.0 and _at_porch() else lerpf(float(g[0]), fast, smoothstep(float(g[1]), float(g[2]), absf(at.x - home.x - her.x))) if on else fast
	if _halt > 0.0 and state == FLY:
		_halt -= dt
		want = 0.0
	_pace = lerpf(_pace, want, minf(dt * (45.0 if _halt > 0.0 and _near else 12.0), 1.0))
	if _told != 0 and not rule.has("sync") and _clock - _told_at < LEAST and (_about and _pace < 0.06 or _to_turn() < 0.05): return 0.0      # 她半路跑过来，铃才刚响：再等一会儿才掉头。跟滑子一个钟的不等，不然空当就错了
	if _about and _pace < 0.06:                              # 停住了：同一个地方，换成往回走的那半趟
		_about = false
		_t = fposmod(2.0 * _leg() + float(rule.hold) - _t, 2.0 * (_leg() + float(rule.hold)))
	return _pace

## 她在灯跟前躲进了门：灯到门口停两秒，瞳仁左右扫一遍，没看见就走。她半路又出来，就不张望了
func _peep_in(dt: float) -> void:
	var was: bool = _in
	_in = area.town != null and area.town.indoors(main.player.feet())
	if _in and not was and state == FLY and _level() > 0.5:
		var gap: float = (main.player.position.x - at.x) * way
		if seen > 0.0 or gap > -60.0 and gap < 150.0:
			_peep = 0.0
			_porch = main.player.position.x
	if not _in or state != FLY or rule.has("shut"): _peep = -1.0
	if _peep < 0.0 or not _at_porch(): return
	_peep += dt
	if _peep >= PEEP: _peep = -1.0

func _at_porch() -> bool:
	return (_porch - at.x) * way < 6.0

## 把这一趟拨到：往西飞，sec 秒以后灯心正好在 x（镇坐标）。现在和拨过去的地方都得在 beyond（世界 x）东边，也就是镜头外头，不然不拨
func cue(x: float, sec: float, beyond: float) -> void:
	if state != FLY or rule.has("sync") or rule.has("steady"): return
	var t: float = 0.0
	while t < _leg() and float(where(t)[0]) > x: t += 1.0 / 60.0
	if at.x < beyond or home.x + float(where(t - sec)[0]) < beyond: return
	_t = fposmod(t - sec, 2.0 * (_leg() + float(rule.hold)))
	_place()
	_was = eye.x

## 她头一眼看见它以前（离这一段的头还有 FIRST_LOOK，它整个在镜头外头）：这一趟要是正赶上得等很久、或者得连着躲两回，就拨到只躲一回的那一刻。
## easy_to = 拨到哪几刻，每回换一个，不让她背下来；没写就拨到正中。easy_if = 记了这一条，从西边来才拨（赶集路头一趟归 jar_show.gd 拨）
## rule.easy = [从, 到]：_t 在这中间都算松，本来就在里头的不拨。从东边来的差半圈。数核过，见 tools/drone_trip.py
func _ease_in() -> void:
	var x: float = main.player.position.x - home.x
	var was: float = _came
	_came = x
	if not rule.has("easy") or state != FLY or _laden or _rush or _about or _again != 0 or rule.has("steady") or _level() < 0.5 or absf(x - was) > 20.0: return
	var east: bool = was < float(rule.from) - FIRST_LOOK and x >= float(rule.from) - FIRST_LOOK
	var west: bool = was > float(rule.to) + FIRST_LOOK and x <= float(rule.to) + FIRST_LOOK
	if not east and not west or east and rule.has("easy_if") and not main.flag(str(rule.easy_if)): return
	var lap: float = 2.0 * (_leg() + float(rule.hold))
	var a: float = float(rule.easy[0]) + (lap / 2.0 if west else 0.0)
	var wide: float = float(rule.easy[1]) - float(rule.easy[0])
	if fposmod(_t - a, lap) <= wide: return
	var to: float = fposmod(a + wide / 2.0, lap)
	if rule.has("easy_to"):
		var n: int = rule.easy_to.size()
		var i: int = (int(_spots[rule.id]) + 1 + randi() % (n - 1)) % n if _spots.has(rule.id) else randi() % n
		_spots[rule.id] = i
		to = fposmod(float(rule.easy_to[i]) + (lap / 2.0 if west else 0.0), lap)
	var view := Rect2(main.cam_pos, VIEW).grow(float(rule.light_w) / 2.0 + 10.0)
	for at_x: float in [at.x, home.x + float(where(to)[0])]: if at_x > view.position.x and at_x < view.end.x: return
	_t = to
	_told = 0
	_place()
	_was = eye.x

## 她在屋里、它也看够了：它和她没关系了，不压着她
func _lost_her() -> bool:
	return _in and _peep < 0.0

# ================================================================ 早上趴在窝里睡
## 会不会睡：早上、有窝、没在守桌子、今天早上还没醒过（law.risen）
func _sleepy() -> bool:
	return is_instance_valid(nest) and str(main.part) == "morning" and not rule.has("steady") and not str(rule.id) in law.risen and state in [FLY, BACK, SLEEP, SEND]

func nap() -> void:
	_plain()
	seen = 0.0
	press = 0.0
	quiet = 0.0
	_off = 0.0
	_up = 0.0
	_aside = 0.0
	_reach = 0.0
	_perch = INF
	_pace = 1.0
	_power = 0.0
	_peep = -1.0
	_about = false
	_lean = 0.0
	_lean_v = 0.0
	_t = _leg() + float(rule.hold) if int(rule.start_dir) > 0 else 0.0
	if rule.has("shut"): _t = fposmod(_t - float(rule.hold), 2.0 * (_leg() + float(rule.hold)))      # 同一个地方，从刚停稳算起：先抖眼皮再睁眼
	_doze = -1.0
	_go(SLEEP)
	_place()
	_was = eye.x

## 桌上有动静，醒过来。已经在醒的不管。飞到桌边要绕一圈才走
func rouse() -> void:
	if state != SLEEP: return
	_round = true
	if _doze < 0.0: _doze = 0.0

## 不演了，直接在巡逻：看不见的时候才叫
func up() -> void:
	if state != SLEEP: return
	_risen()
	if rule.has("sync") and is_instance_valid(law.slider_wire): _t = _beat_now()

func _risen() -> void:
	law.risen.append(str(rule.id))
	nest.full = false
	nest.sun = -1.0
	_power = 1.0
	_doze = -1.0
	_go(FLY)
	_place()
	_was = eye.x

## 照滑子的拍子，它这会儿该飞到这一趟的第几秒
func _beat_now() -> float:
	var lap: float = 2.0 * (_leg() + float(rule.hold))
	return fposmod(float(law.slider_wire._t) + float(rule.lead) + lap / 2.0, lap)

## 机身整个在镜头里（露全了）
func _shown(inset: float) -> bool:
	return Rect2(main.cam_pos, VIEW).grow(-inset).encloses(Rect2(nest.lamp + Vector2(-58, -40), Vector2(116, 54)))

## 升起来以后几秒滑到起飞点。那一点怎么飘都照巡逻的时候算
func _glide() -> float:
	return maxf(0.6, absf(home.x + float(where(_t)[0]) - nest.lamp.x) / GLIDE)

func _sleep(dt: float) -> void:
	var gone: bool = not Rect2(main.cam_pos, VIEW).grow(110.0).has_point(nest.lamp)
	if _doze < 0.0:
		if gone and (str(main.part) != "morning" or not law._errand(own_).is_empty()): return up()      # 天亮透了、要去守桌子了：看不见的时候直接回去巡逻
		var held: bool = law.drones.any(func(d: Variant) -> bool: return is_instance_valid(d) and d._holding())
		if held or main.busy or main.player.carried or main.fade.modulate.a > 0.3 or area.town != null and area.town.indoors(main.player.feet()) or not _shown(0.0): return
		_doze = 0.0
		return
	var was: float = _doze
	var next: float = _doze + dt
	if was < DOZE_UP and next >= DOZE_UP and rule.has("sync") and is_instance_valid(law.slider_wire):      # 和滑子一个钟的：睁着眼等，等到升起来滑过去正好在拍子上
		var lap: float = 2.0 * (_leg() + float(rule.hold))
		if fposmod(_beat_now() + DOZE_GO - DOZE_UP + _glide() - _t, lap) > 0.05: return
	_doze = next
	var due: float = DOZE_GO + _glide() - SOON
	if was < due and next >= due and _level() > 0.5 and absf(at.x - main.player.position.x) < float(spec["机身"]["铃"]): _bell()      # 睡醒了，灯要亮了
	if was < 1.5 and _doze >= 1.5: _shake(spec["机身"]["刹抖"])
	if was < DOZE_UP and _doze >= DOZE_UP:
		nest.straw = 0.0
		if _shown(-60.0): law.sfx("crumbs")
	if _doze >= DOZE_GO + _glide(): _risen()

## 睡着、醒、起飞的时候机身在哪。最后一刻正好落在巡逻的起点上，接着飞不跳
func _lie() -> void:
	var go: Vector2 = eye
	var glide: float = _glide()
	var rise: float = clampf((_doze - DOZE_UP) / (DOZE_GO - DOZE_UP), 0.0, 1.0)
	var k: float = smoothstep(0.0, glide, _doze - DOZE_GO)
	var lie: Vector2 = nest.lamp - Vector2(0, DOZE_LIFT * rise * rise * (3.0 - 2.0 * rise))
	if _doze < 0.0: lie.y -= roundf(0.5 + 0.5 * sin(_clock * TAU / float(nest.kit["睡"]["呼吸"][1])))
	eye = lie.lerp(go, k)
	at = eye
	_power = 0.0 if rule.has("shut") else smoothstep(glide - 0.3, glide, _doze - DOZE_GO)
	nest.full = _doze < DOZE_UP + 0.35
	nest.on = eye
	nest.sun = _doze
	nest.glow = 1.0 - smoothstep(0.0, 0.6, _doze - DOZE_GO)

## 睡着和醒的时候换脸：[歪第几行, 叶子第几格, 眼皮第几格, 眼睛第几格]
func _sleep_face(face: Array) -> Array:
	if _doze < DOZE_GO:
		face[0] = 3
		face[1] = 0
	face[2] = int(nest.kit["睡"]["眼皮"]) if _doze < 1.0 else [4, 3, 4, 3][mini(int((_doze - 1.0) / 0.12), 3)] if _doze < 1.5 else 1
	if _doze >= 1.5 and _doze < DOZE_UP: face[3] = 5 + clampi(roundi(2.0 + 2.0 * sin(_clock * 1.6)), 0, 4)      # 睁着眼左右看，等拍子
	return face

## 她在客栈里睡着、画面全黑的时候 law.gd 叫一次：半截的都收掉。离她近的那只，放到刚从门口往西走开的地方，她醒来不会一睁眼就是它。
## 和滑子一个钟的，滑子跟着一起拨，空当不变
func overnight() -> void:
	if _sleepy():
		nap()
		return
	if not state in [FLY, BACK, SEND]: return
	_plain()
	seen = 0.0
	press = 0.0
	quiet = 0.0
	_peep = -1.0
	_off = 0.0
	_up = 0.0
	_aside = 0.0
	_reach = 0.0
	_perch = INF
	_pace = 1.0
	_power = 1.0
	_low = float(rule.light_w) / 2.0
	_go(FLY)
	var lap: float = 2.0 * (_leg() + float(rule.hold))
	var wire: bool = rule.has("sync") and is_instance_valid(law.slider_wire)
	if wire: _t = fposmod(float(law.slider_wire._t) + float(rule.lead) + lap / 2.0, lap)
	var her: float = main.player.position.x - home.x
	if _level() > 0.5 and her < float(rule.to) + float(rule.warn):
		var t: float = 0.0
		while t < _leg() and float(where(t)[0]) > her - 70.0: t += 0.05
		if t < _leg():
			if wire: law.slider_wire._t += fposmod(t - _t, lap)
			_t = t
	_place()
	_was = eye.x

func _covered(p: Vector2) -> bool:
	if _riding(): return p.y > float(rule.get("level", 400.0)) + 57.0      # 骑着粮袋的在棚子前头，棚子不挡她；整个人在街面底下才算躲好。57 = 绳结到帽顶
	if area.town and area.town.indoors(p + home): return true      # 进了屋，隔着屋顶照不到
	if is_instance_valid(law.cart) and law.cart.visible and law.cart.shades(p): return true      # 大缸上的布棚
	for c: Dictionary in rule.cover: if p.x >= float(c.x0) and p.x <= float(c.x1) and p.y > float(c.feet_below): return true
	return false

## 她在不在这一层：在暗渠里、集市底下两层，它和她没关系
func _level() -> float:
	return 1.0 - smoothstep(130.0, 260.0, absf(main.player.feet().y - home.y - float(rule.get("level", 400.0))))

## 机身偏多少、沉多少，慢慢跟上。提着她的时候在她正上方
func _heave(dt: float) -> void:
	var d: float = at.x - (_porch if _peep >= 0.0 else main.player.position.x)
	var near: float = 0.0 if _lost_her() else _level()
	var much := near if state == FLY and not rule.has("lid") and not (_about and _told != 0) else 0.0      # 响了铃停着等掉头：机身回到灯正上头，不往她那边蹭
	var lean_in: float = float(DOUBT[2]) * smoothstep(0.0, 0.25, _doubt) * (1.0 - smoothstep(float(DOUBT[1]) - 0.25, float(DOUBT[1]), _doubt))
	_aside = lerpf(_aside, way * (drag(d * way) - lean_in) * much, minf(dt * (float(spec["盯"]["跟"]) if state == FLY else 10.0), 1.0))
	var g: Dictionary = spec["沉"]
	var low: float = lerpf(g["低"], g["高"], smoothstep(g["几远"][0], g["几远"][1], absf(d)))
	_sunk = lerpf(_sunk, lerpf(g["高"], low, near), minf(dt * 6.0, 1.0))
	ebb = move_toward(ebb, smoothstep(0.0, 130.0, d * heading()), dt * 0.8)      # 拎着布包走也算走：颜色跟着往回流

## 一个鼓包：0 到 1 之间起来又落下，外头是 0
func _hump(u: float) -> float:
	return sin(PI * clampf(u, 0.0, 1.0))

## 一只一个性子（drones.json 的 mien），还有露出来那一下的「顿」。只动机身的高低、歪几度、眼皮和瞳仁：灯在地上照谁、什么时候照到都不变。
## tools/drone_who.py 的 mien() 照抄这里，改一边要改另一边
func _mien(dt: float) -> void:
	var m: Dictionary = rule.get("mien", {})
	var nod := 0.0
	var rock := 0.0
	_squint = -1
	_dart = INF
	_calm += dt
	if _halt > 0.0 or main.player.look.disguised() and absf(at.x - main.player.position.x) < 60.0: _calm = 0.0
	if state == FLY and not rule.has("lid") and not rule.has("steady"):
		var u: float = fposmod(_t, _leg() + float(rule.hold))      # 这半趟飞了几秒，0 = 刚掉头起步
		if m.has("浮"): nod += float(m["浮"][0]) * sin(_clock * float(m["浮"][1]))
		match str(m.get("性子", "")):
			"笨":                                            # 起步先往下一坐，再把自己提起来
				nod += 8.0 * _hump(u / 0.5) - 4.0 * _hump((u - 0.5) / 0.7)
				rock -= way * 4.0 * _hump(u / 1.0)
			"困":                                            # 飞着飞着往下坠，眼皮跟着掉，一惊又提起来。不全闭：灯还亮着
				var c: float = fposmod(_calm, 4.6)
				var sag: float = smoothstep(1.2, 2.5, c) * (1.0 - smoothstep(2.65, 2.8, c))
				nod += 9.0 * sag - 4.0 * _hump((c - 2.8) / 0.35)
				rock += way * 4.0 * sag
				_squint = 3 if sag > 0.4 else 0 if c > 2.7 and c < 3.1 else 2
			"疑":                                            # 边飞边回头瞟一眼，再看看前头
				var c: float = fposmod(_calm, 3.2) - 1.2
				if c >= 0.0 and c < 0.5:
					_dart = -way * 0.9
					rock -= way * 4.0 * _hump(c / 0.5)
				elif c >= 0.5 and c < 0.8: _dart = way * 0.9
				_squint = 2 if c >= 0.0 and c < 0.8 else -1
			"急":                                            # 一掉头连蹦三下
				if u < 0.9: nod -= 6.0 * absf(sin(PI * u / 0.3))
				_squint = 0 if u < 0.9 else -1
			"梦":                                            # 闭着眼晃着飞，睁眼的时候弹起来
				var w: float = _parked(_t)
				if w < 0.0:
					var deep: float = smoothstep(0.0, 0.5, u) * smoothstep(0.0, 0.3, -w)
					nod += 6.0 * deep
					rock += 5.0 * deep * sin(TAU * u / 1.3)
				else: nod -= 9.0 * _hump((w - 0.42) / 0.4)
	if _halt > 0.0 and state == FLY:                         # 顿：沉下去、眨一下眯起来、瞳仁缩住，机身晃两晃；走以前先提一口气
		var h: float = _halt_all - _halt
		var on: float = smoothstep(0.0, 0.12, h)
		var out: float = smoothstep(0.25, 0.0, _halt)
		nod = lerpf(nod, 6.0 * (1.0 - out) - 3.0 * out, on)
		rock = lerpf(rock, way * 5.0 * cos(TAU * h / 0.6) * exp(-1.0 * h) * (1.0 - out) - way * 3.0 * out, on)
		_squint = 4 if h < 0.1 else 1 if _halt < 0.15 else 3
		_dart = INF
	_nod = move_toward(_nod, nod, 90.0 * dt)
	_rock = move_toward(_rock, rock, 60.0 * dt)

## 机身比灯照的地方超前多少。s：灯过了她多远，没到是负的。先赶上来，在她头上停住，赖着，再追上去
func drag(s: float) -> float:
	var g: Dictionary = spec["盯"]
	var a: float = g["领"]
	var b: float = g["停"]
	var c: float = g["赖"]
	var most: float = g["拖"]
	if s < -b: return a * smoothstep(-float(g["从"]), -b, s)
	if s < b: return a - (s + b) * a / b
	if s < c: return -a - (most - a) * (s - b) / (c - b)
	return -most * (1.0 - smoothstep(c, float(g["还"]), s))

## 离她多远 → 有多重。来和走同一条
func weight(d: float) -> float:
	return 1.0 - smoothstep(float(spec["最重"]), _far(), absf(d))

## 多远开始天暗。来回很短的两只（东街、陶瓦镇）自己写 sky，不然它飞到头也还在这个距离里，天一直黑着
func _far() -> float: return float(rule.get("sky", rule.warn))

static func _soft(k: float) -> float:
	return smoothstep(0.0, 1.0, k)

# ================================================================ 看见她
## 灯是不是正往 x（世界坐标）那儿来、或者刚过去：离他 COWER[0] 像素就算来了，过了他 COWER[1] 像素才算走了。它这趟照不到的地方不算
func looms(x: float) -> bool:
	if not state in [FLY, BACK] or _level() < 0.5: return false
	var half: float = float(rule.light_w) / 2.0
	if x < home.x + float(rule.from) - half or x > home.x + float(rule.to) + half: return false
	var gap: float = (at.x - x) * way                        # 负的 = 还没到
	return gap > -COWER[0] and gap < COWER[1] if state == FLY else absf(gap) < COWER[1]

## 灯快到她头上了，或者正照着：摊前的菜单合上，也打不开。CLOSE 像素飞过来 1.5 秒，躲要 1.1
func nears(feet: Vector2) -> bool:
	if not state in [FLY, BACK] or _level() < 0.5 or rule.has("shut") or _covered(feet - home): return false
	return lit(feet) or comes(feet, CLOSE)

## 灯正往 feet 飞过来，还差不到 far 像素。到头还照不到她的不算
func comes(feet: Vector2, far: float) -> bool:
	var gap: float = (at.x - feet.x) * way
	var half: float = float(rule.light_w) / 2.0
	var ends: float = home.x + float(rule.to if way > 0 else rule.from)
	return state == FLY and gap > -far and gap < 0.0 and (ends - feet.x) * way > -half

## 刚从 feet 头上过去，可是快到头了，掉头飞回来一共不到 far 像素
func returns(feet: Vector2, far: float) -> bool:
	var ends: float = home.x + float(rule.to if way > 0 else rule.from)
	var other: float = home.x + float(rule.from if way > 0 else rule.to)
	if state != FLY or (at.x - feet.x) * way < 0.0 or (feet.x - other) * way < 0.0: return false
	return absf(ends - at.x) + absf(ends - feet.x) < far

## 站在 feet（世界坐标）会不会被照到
func lit(feet: Vector2) -> bool:
	if _power < 0.9 or not state in [FLY, BACK]: return false
	var p := feet - home
	var fall := (p.y - (at.y - home.y)) / maxf(land(at.x) - at.y, 1.0)
	if fall <= 0.08 or fall > 1.4: return false              # 和灯口差不多高的房顶照不到
	if _covered(p): return false
	return absf(feet.x - lerpf(eye.x, at.x, minf(fall, 1.2))) < lerpf(float(rule.light_top) / 2.0, _low, clampf(fall, 0.0, 1.0))

func _watch(dt: float) -> void:
	var p: CharacterBody2D = main.player
	if p.state == "ground":
		for i in rule.stops.size(): if absf(p.feet().x - _stand(i).x) < 14.0 and absf(p.feet().y - _stand(i).y) < 14.0: _stop = i
	var ride: bool = _riding()
	var fair: bool = not main.busy and law.carrying == null and law.truce <= 0.0 and (ride or not p.frozen and not p.carried)
	_rode = 0.0 if not ride or p.position.distance_to(_rider) > 0.3 else _rode + dt
	_rider = p.position if ride else Vector2.INF
	if not fair or p.look.disguised() or not lit(p.position if ride else p.feet()):
		seen = maxf(seen - dt / float(rule.forget), 0.0)
		return
	if p.look.has_method("in_light"): p.look.in_light()      # 样子：站在光里抬手挡一下。只管画，不碰 seen
	if p.look.has_method("in_light_from"): p.look.in_light_from(at.x)      # 飞碟在哪边：在她前头，逃掉以后就不回头看
	var moving: bool = _rode < 0.1 if ride else p.look.hide_state() != p.look.FREE or p.state != "ground" or absf(p.velocity.x) > 8.0 or law.hand_out()      # 手在桌上和走动一样，一照就看见
	seen += dt / float(rule.seen_move if moving else rule.seen_still)
	if seen >= 1.0: _take()

# ================================================================ 捞起来、放回去
func _go(s: int) -> void:
	state = s
	_st = 0.0

## 她正骑在会动的东西上（粮袋）：那东西自己写 law.ride = self，放手叫 let_go()
func _riding() -> bool:
	return is_instance_valid(law.ride) and main.player.carried

func _take() -> void:
	var p: CharacterBody2D = main.player
	if _riding(): law.ride.let_go()
	seen = 0.0
	_about = false
	_round = false
	_short = false                                            # 人抓到了，偷来的也摆回去，不用再数
	caught_n += 1
	law.nabbed += 1
	_sec = FIRST if law.nabbed < 2 else AGAIN
	_arrive()
	_trip = false
	_warm = 9.0
	_shaken = -1.0
	_jog = 0.0
	main.busy = true
	p.look.cancel_hide()
	p.locked = false
	p.frozen = true
	p.carried = true
	p.carry_fn = Callable()
	if is_instance_valid(led): _stop = led.same_side(_stop)      # 别把她送过没落下来的活板
	_same = [_stop, _same[1] + 1 if _same[0] == _stop else 1]
	_dark = float(rule.retry.dark)
	if _same[1] >= int(rule.retry.mercy):
		_dark = float(rule.retry.mercy_dark)
		_same[1] = 0
	p.position.y += p.sink                                    # 陡坡上脚比碰撞盒低几像素：并进去，提起来那一下不闪
	p.sink = 0.0
	_from = p.position
	_off0 = _off
	_go(GRAB)
	law.sfx("nav_alert")

## 灯底下有东西动，下来钩它（tether.gd）
func bait() -> void:
	seen = 0.0
	_off0 = _off
	_go(BAIT)

## 换一条路飞（drones.json 的 while）：换之前之后都得在镜头外头，law.gd 问过了才叫。空的 = 飞回原来的
func reroute(to: Dictionary) -> void:
	var stops: Array = rule.stops
	rule = (JSON.parse_string(FileAccess.get_file_as_string(RULES)) as Dictionary).drone
	rule.merge(own_, true)
	rule.merge(to, true)
	if own_.has("first"): rule.retry.first = own_.first
	if rule.stops.size() != stops.size(): _stop = -1
	seen = 0.0
	_t = 0.0
	_pace = 1.0
	_about = false
	_place()
	_was = eye.x

## 换路以后它一开头在哪，世界 x
func starts(to: Dictionary) -> float:
	return home.x + float(to.get("to", own_.get("to", rule.to)))

## 底下有张扣东西的桌子（law.gd 每帧说一次）。wary = 从这儿丢过东西：每一趟都在桌子上头多停一会儿
func guard(x: float, wary: bool, laden := false) -> void:
	_desk_x = x
	_wary = wary
	_laden = laden

## 巡一趟街、守两趟桌子（rule.watch）。只在停着的时候换另一头，停在哪儿不变，所以不跳
func _rounds() -> void:
	if not own_.has("watch") or rule.has("steady") or state != FLY: return
	var w: Dictionary = own_.watch
	var leg: float = _leg()
	var hold: float = float(rule.hold)
	var t: float = fposmod(_t, 2.0 * (leg + hold))
	if t >= leg and t < leg + hold:                          # 西头停着
		if _end == -1: return
		_end = -1
		_lap = (_lap + 1) % (int(w.laps) + 1) if _laden else 0
		rule.to = w.to if _lap > 0 else own_.to
		rule.hold = w.hold if _lap > 0 else own_.hold
		_t = _leg() + t - leg
	elif t >= 2.0 * leg + hold:                              # 东头停着
		if _end == 1: return
		_end = 1
		rule.from = w.from if _laden else own_.from
		_t = 2.0 * _leg() + float(rule.hold) + t - 2.0 * leg - hold
	else: _end = 0

## 送到一半的当场算送到，路也换回平时那条：睡觉、重摆的时候
func _plain() -> void:
	_arrive()
	_trip = false
	_warm = 9.0
	_shaken = -1.0
	_jog = 0.0
	_rush = false
	if not own_.has("watch") or rule.has("steady"): return
	for k: String in ["from", "to", "hold"]: rule[k] = own_[k]
	_lap = 0
	_end = 0

## 睡过一觉以后（rule.again，西街那只）：飞过偷过的摊子一截，抖一下，掉头回来再看一眼，看完接着走原来的路。
## again = [飞过去几像素才抖, 回来到离她几像素就掉头]。核过，见 tools/again_watch.py：抖了以后 1.8 秒照回来（她在它身后的，现在先响铃再等 2 秒，更宽），躲要 1.1
func _second_look() -> void:
	var was: float = _last_x
	_last_x = at.x
	if not rule.has("again") or rule.has("steady") or state != FLY or _lap != 0 or _rush or is_inf(was) or absf(at.x - was) > 40.0:
		_again = 0
		return
	match _again:
		0:
			if _about: return
			for x: float in law.marked():
				if (x - was) * (x - at.x) <= 0.0 and at.x != was:
					_again = 1
					_spot = x
		1:
			if (at.x - _spot) * way <= float(rule.again[0]): return
			_again = 2
			_about = true
			look_back(Vector2(_spot, main.player.feet().y - 20.0), 1.3)
			if _level() > 0.5 and absf(at.x - main.player.position.x) < 420.0 and not _over_again(at.x): law.sfx("clay_bell")
		2:
			if _about or (_spot - at.x) * way >= float(rule.again[1]): return
			_again = 3
			_about = true
		3: if not _about: _again = 0

## 桌上刚少了一件：下一趟扫到桌子，停久一点，数一遍
func count_again() -> void:
	_short = true

## 灯正到桌子上头，停下来看几秒。跟滑子一个钟的、守着桌子那一阵子的（rule.steady）不停，它们的空当是核过的
func _look_over(dt: float) -> void:
	if _round and state == FLY and way > 0 and at.x > _desk_x + 130.0 and at.x < _desk_x + 200.0:      # 从桌边往东走出一截，又掉头回去看一眼
		_round = false
		_about = true
	var gap: float = (_desk_x - at.x) * way
	if state != FLY or is_inf(_desk_x) or rule.has("sync") or rule.has("steady") or absf(gap) > 40.0:
		_counted = false
		_count = -1.0
		return
	if _count < 0.0 and not _counted and gap < 8.0 and (_short or _wary):
		_count = 0.0
		_counted = true
		_shake(spec["机身"]["铃抖"])
		if _short and _level() > 0.5: law.sfx("clay_bell")
	if _count < 0.0: return
	_count += dt
	if _count < (COUNT if _short else COUNT_WARY): return
	_count = -1.0
	_short = false

## 尾巴给扯了一下（tether.gd）：身子一抖，眼睛回头看 to 那儿 sec 秒。只是看，灯和路线都不变
func look_back(to: Vector2, sec: float) -> void:
	if state == SLEEP: return
	_glance_at = to
	_glance = sec
	_shake(spec["机身"]["刹抖"])

## x 那儿响了：背着它飞的，停一下，掉头飞过去看。跟滑子一个钟的、守着桌子那阵子的只回头看，不改路
func turn_back(x: float) -> void:
	if rule.has("shut") and _parked(_t) >= 0.0: return      # 正停着看，看完再说
	if state == FLY and not rule.has("sync") and not rule.has("steady") and (x - at.x) * way < 0.0: _about = true

## 桌上少了一件：正巡街的那只（rule.watch）回头一看，掉头赶回来。守桌子的那两趟不用赶，本来就在跟前
func missed(where_: Vector2) -> void:
	if not own_.has("watch") or rule.has("steady") or state != FLY or _lap != 0: return
	look_back(where_, 1.3)
	turn_back(where_.x)
	_rush = absf(where_.x - at.x) > HURRY_TO or _about

## 不是她：飞回去接着巡
## 给清掉了（tether.gd）：残骸接上，机身这一帧就没了；灰天、长影子、嗡声、缩着的人慢慢还回来，还完自己走
func die() -> void:
	led = null
	_power = 0.0
	_arrive()
	_go(DOWN)

func bait_over() -> void:
	_off0 = _off
	_up0 = _up
	_dark = 0.0
	_go(BACK)

## 第 i 个躲的地方，脚站在哪。板桥底下那个站在沟里，别的站在路上
func _stand(i: int) -> Vector2:
	if i < 0: return home + Vector2(rule.retry.first[0], rule.retry.first[1])
	if rule.stops[i] is Array: return home + Vector2(rule.stops[i][0], rule.stops[i][1])
	var x: float = home.x + float(rule.stops[i])
	return Vector2(x, land(x))

func _under_bridge(i: int) -> bool:
	return i >= 0 and roof(_stand(i).x) != 0.0 and _covered(_stand(i) - home)

func _free_her() -> void:
	var p: CharacterBody2D = main.player
	p.carried = false
	p.carry_fn = Callable()
	p.frozen = false
	main.busy = false
	if state in [LIFT, BITE, AWAY, LOWER]:
		main.fade.modulate.a = 0.0
		main.fade.color = _black

## 罩住、吸起来、咬住抖两下、横着飞、放下、落地，再在头顶停着看，几秒见 FIRST、AGAIN。她的位置在 _pin() 里写：等机身走完这一帧
func _carry(dt: float) -> void:
	var p: CharacterBody2D = main.player
	_st += dt
	if state in [BITE, AWAY]: _rattle(dt)
	var line: float = home.x + float(where(_t)[0])
	var back: float = 14.0 * p.facing                             # 后领在她身后这么远，机身要偏过去才是直着吊
	match state:
		GRAB:
			var k := _soft(_st / float(_sec.grab))
			_low = lerpf(float(rule.light_w) / 2.0, 20.0, k)
			_off = lerpf(_off0, _from.x - line, k)
			_reach = move_toward(_reach, 0.0, dt * 200.0)            # 正钩着牛的话，先收回来
			if _st >= float(_sec.grab):
				_black = main.fade.color
				main.fade.color = INK
				law.sfx("rope_throw", 0.8, -4.0)                         # 钩子从肚子里放下来
				_up0 = minf(_from.y - 14.0 - HOOK - NECK - _lens(), 0.0)      # 她站在房顶上，离灯口太近：机身自己往上让
				_go(LIFT)
		LIFT:
			var k := _soft(_st / float(_sec.lift))
			_off = _from.x - back * k - line
			_up = _up0 * k
			_reach = HOOK * _soft((_st / float(_sec.lift) - 0.4) / 0.6)
			if _st >= float(_sec.lift):
				law.sfx("wire_scrape")
				_shake(spec["机身"]["铃抖"])
				_search()
				_go(BITE)
		BITE:
			_reach = HOOK - _jog
			if _st < float(_sec.bite): return
			_go_v = 0.0
			_go(AWAY)
		AWAY:
			var far: float = float(_sec.away)
			_go_v = minf(_go_v + 260.0 / far * dt, 150.0)
			_off += _toward * _go_v * dt
			_reach = HOOK - _jog
			main.fade.modulate.a = _soft((_st - far + float(_sec.dim) + 0.03) / float(_sec.dim))
			if _st < far: return
			_from = _stand(_stop)
			_from.y = area.floor_y(_from.x, _from.y, 20.0)
			_perch = INF
			if absf(land(_from.x) - _from.y) > 40.0: _perch = _from.y
			var table: Dictionary = law.table_of(str(rule.get("seize", "")))      # 画面正暗着：偷来的摆到查人的桌上，能再偷回来
			if not table.is_empty():
				_bag = law.frisk(table.key).taken
				_bag_to = table.key
				_bag_put = table.rect
				law.send(table, _bag)
			_shaken = -1.0
			_jog = 0.0
			_reach = HOOK
			_go(LOWER)
			law.sfx("lift_creak", 0.85, -4.0)                        # 天亮回来以前先听见绳子吱一声，人在往下放
			_down(line, back)
			_place()
			_swing = -4.0 * _toward
			_swing_v = 0.0
			_pin(0.0)
			main.snap_cam()
		LOWER:
			_down(line, back)
			main.fade.modulate.a = 1.0 - _soft(_st / float(_sec.dim))
			if _st < float(_sec.lower): return
			main.fade.modulate.a = 0.0
			main.fade.color = _black
			_land_x = p.position.x - _from.x
			_go(LAND)
		LAND:
			if _st >= FALL and _st - dt < FALL: law.sfx("pat")
			_let_up(line, dt)
			if _st < float(_sec.land): return
			if not _under_bridge(_stop):
				p.position = _from
				p.look.hide_now()
				if "_t" in p.look and p.look.hide_state() == 1: p.look._t = 0.12      # 她正蹲着：从半蹲接着往下蜷，不先站直
			elif p.look.get("b") != null and p.look.b.has_method("rise"): p.look.b.rise()      # 桥底下不用变：从蹲着慢慢站直
			_jolt = 9.0
			_go(HOVER)
		HOVER:
			_let_up(line, dt)
			_jolt += dt
			for a in ["left", "right", "up", "down", "jump", "hide"]:
				if _jolt < 0.2 or not p.look.disguised() or not p._tapped(a): continue
				_jolt = 0.0
				_tip = -1.0 if a == "left" else 1.0 if a == "right" else 0.0
				law.sfx("cup_clink")
			if _st >= float(_sec.hover):
				_free_her()
				if _under_bridge(_stop) or p.look.hide_state() == p.look.FREE:
					p.place(_from + Vector2(0, -0.5))
					if p.look.has_method("let_go") and not _under_bridge(_stop): p.look.let_go()
				else:                                      # 她已经是变好的样子，place() 会把它拆掉，所以只放好位置
					p.position = _from + Vector2(0, -0.5)
					p.safe_pos = p.position
					p.collision_mask = p.MASK_NORMAL
					p.on_path = -1
					p.stood = -1
					p.locked = true
				law.truce = maxf(law.truce, _dark)
				_off0 = _off
				_up0 = _up
				if _bag.is_empty(): _go(BACK)
				else:
					_sx = line + _off
					_toward = signf(_bag_put.get_center().x - _sx)
					_go_v = 0.0
					_gone = -1.0
					_reach = 0.0
					_hung = true
					_go(SEND)
					law.sfx("rope_throw", 0.8, -4.0)                 # 和放钩子那声一样
					var gap: float = absf(_bag_put.get_center().x - _from.x)      # 镜头跟着布包让一让：看得见拎去哪边，近的看得见落在桌上。她一按键就还回来
					law.let_see(Vector2(_toward * minf(gap, GLIMPSE), 0.0), maxf(gap / 260.0, 0.8) + 1.5 if not _far_desk(_from.x) else 1.0, 0.4)

# ---------------------------------------------------------------- 抖两下，掉出来
## 刚咬住：看看这一回会掉什么。不扣东西的那只、这一片没桌子的，不抖
func _search() -> void:
	var to: float = _stand(_stop).x - _from.x
	_toward = signf(to) if absf(to) > 40.0 else float(way)
	_loot.clear()
	_rung = 0
	_ticked = -1.0
	if law.table_of(str(rule.get("seize", ""))).is_empty(): return
	_shaken = 0.0
	var all: Dictionary = law.loot()
	for id: String in all: for i: int in int(all[id]): _loot.append(id)

## 第 i 件从大衣里掉出来是第几秒。画面暗下去之前全收进去，件数多就挨得紧些
func _falls_at(i: int) -> float:
	var room: float = float(_sec.bite) + float(_sec.away) - float(_sec.dim) - float(_sec.flight) - 0.08
	return 0.08 + minf(0.14, maxf(room, 0.0) / maxf(_loot.size() - 1, 1)) * i

## 抖：钩子猛地往上提两下再坠回来，她跟着蹦
func _rattle(dt: float) -> void:
	if _shaken < 0.0: return
	var was: float = _shaken
	_shaken += dt
	var one: float = float(_sec.shake)
	_jog = 7.0 * sin(PI * fmod(_shaken, one) / one) if _shaken < 2.0 * one else 0.0
	for i: int in 2:
		if was <= i * one and _shaken > i * one:
			_shake(spec["机身"]["铃抖"])
			_swing_v += 70.0 * (1.0 if i == 0 else -1.0)
			if i == 1 or _loot.is_empty(): law.sfx("pat")
	while _rung < _loot.size() and _shaken >= _falls_at(_rung):          # 掉一件响一声，挨得太紧的并成一声
		if _shaken - _ticked > 0.06:
			law.sfx("clay_bell" if _loot[_rung] == "copper_bell" else "small_click")
			_ticked = _shaken
		_rung += 1

## 什么都没掉：歪头歪了几成
func _cock() -> float:
	if _shaken < 0.0 or not _loot.is_empty(): return 0.0
	var s: float = _shaken - 2.0 * float(_sec.shake)
	var all: float = float(_sec.cock)
	return smoothstep(0.0, all * 0.25, s) * (1.0 - smoothstep(all * 0.8, all, s))

## 第 i 件这会儿在哪（离钩尖多远）。先从大衣里往下掉，再给兜上来，到了钩子上顺着链条收进机身。INF = 还没掉、收进去了
func _falling(i: int) -> Vector2:
	var u: float = (_shaken - _falls_at(i)) / float(_sec.flight)
	if u <= 0.0 or u >= 1.0: return Vector2.INF
	var f: float = main.player.facing
	var a: Vector2 = Vector2(f * 13.0, 20.0)
	if u >= 0.75: return Vector2(0, -(HOOK - 22.0) * (u - 0.75) / 0.25)
	u /= 0.75
	var b: Vector2 = a + Vector2(f * (47.0 if i % 2 == 0 else -65.0), 64.0)
	return a * (1.0 - u) * (1.0 - u) + b * 2.0 * u * (1.0 - u)

# ---------------------------------------------------------------- 送到桌上去
## 合着灯，钩子放下来，布包挂在上头，往桌子那边飞。近的飞到桌子上头松手，远的飞出镜头就算送到
func _deliver(dt: float) -> void:
	_st += dt
	_power = 1.0 - _soft(_st / 0.08)
	_low = float(rule.light_w) / 2.0
	var go: float = _st - 0.35
	if go > 0.1: _perch = INF
	var to: float = _bag_put.get_center().x
	var near: bool = absf(to - _from.x) <= NEAR_DESK
	if _gone >= 0.0:
		_gone += dt
		_reach = move_toward(_reach, TRIP_HOOK, dt * 90.0)
	else:
		_reach = HOOK * _soft(_st / 0.35)
		if go > 0.0 and near:
			var sec: float = maxf(absf(to - _from.x) / 260.0, 0.8)
			var k: float = _soft(go / sec)
			_sx = lerpf(_from.x, to, k)
			_up = lerpf(_up0, clampf(_bag_put.position.y - _lens() - HOOK - (BAG_FOOT - BAG_EAR).y - 12.0, 0.0, 70.0), k)
			if go >= sec + 0.1:
				_hung = false
				_drop = {"at": _bag_at(), "v": 0.0, "y": _bag_put.position.y, "t": -1.0}
				_gone = 0.0
				law.sfx("wire_scrape")
		elif go > 0.0:
			_go_v = minf(_go_v + 420.0 * dt, 340.0)
			_sx += _toward * _go_v * dt
			_up = _up0 * (1.0 - _soft(go / 1.2))
			if _tour < 0 and (absf(_sx - main.cam_pos.x - VIEW.x / 2.0) > VIEW.x / 2.0 + 120.0 or go > 4.0):
				_arrive()
				_gone = 0.0
	if _tour < 0 and _hung and go > 0.0 and absf(_sx - main.cam_pos.x - VIEW.x / 2.0) > VIEW.x / 2.0 + 60.0 and _far_desk(_from.x) and _tour_ok(): _tour_go(0)
	_off = _sx - home.x - float(where(_t)[0])
	if _gone < (0.7 if near else 0.6): return
	_off0 = _off
	_up0 = _up
	_trip = true
	_go(BACK)

# ---------------------------------------------------------------- 桌子在远处：头一回切去看一眼
## 她在 x，镜头让一让也看不见桌子
func _far_desk(x: float) -> bool:
	return absf(_bag_put.get_center().x - x) > (330.0 if _toward < 0.0 else 380.0)

## 能不能演：她站着、没进屋、没在忙别的、没被别的飞碟提着
func _tour_ok() -> bool:
	var p: CharacterBody2D = main.player
	if main.flag(str(TOUR.flag)) or main.busy or p.frozen or p.carried or p.state != "ground" or p.stun > 0.0 or law.carrying != null or main.fade.modulate.a > 0.0: return false
	if area.town != null and area.town.indoors(p.feet()): return false
	return not law.drones.any(func(d: Variant) -> bool: return is_instance_valid(d) and d._holding())

func _tour_go(leg: int) -> void:
	_tour = leg
	_tour_t = 0.0
	_tour_dark = main.fade.modulate.a
	if leg != 0: return
	main.busy = true
	main.player.frozen = true
	main.player.velocity = Vector2.ZERO
	main.fade.color = INK
	law._new_road = {}

func _touring(dt: float) -> void:
	_tour_t += dt
	var k: float = _soft(_tour_t / float(TOUR.fade))
	main.fade.modulate.a = lerpf(_tour_dark, 1.0, k) if _tour in [0, 2] else 1.0 - k
	match _tour:
		0: if k >= 1.0: _tour_there()
		1:
			var skip: bool = _tour_t > 0.3 and ["left", "right", "up", "down", "jump", "hide", "interact"].any(func(a: String) -> bool: return main.player._tapped(a))
			if not _bag.is_empty() or not _drop.is_empty() and _drop.t < 0.3: _tour_dark = _tour_t      # 摆出来是第几秒
			if skip or _tour_t > _tour_dark + float(TOUR.stay) or _tour_t > float(TOUR.most): _tour_go(2)
		2: if k >= 1.0: _tour_back()
		3: if k >= 1.0: _tour_end()

## 全黑：镜头到桌子跟前，它从她那边飞进来，已经飞了一半
func _tour_there() -> void:
	var to: float = _bag_put.get_center().x
	for d: Variant in law.drones:                                     # 那边街上要是正有一只，趁黑让它飞到另一头，别两只叠着
		if not is_instance_valid(d) or d == self or d.state != d.FLY or absf(d.at.x - to) > 340.0: continue
		for i: int in 40:
			if absf(d.home.x + float(d.where(d._t + i)[0]) - to) < 500.0: continue
			d._t += i
			break
	_from.x = to - _toward * 208.0
	_up0 = 0.0
	_st = 0.71
	_deliver(0.0)
	_place()
	law.cam_away = Vector2(to - 240.0 + main.FOOT_X, _bag_put.end.y) - main.player.position
	law.cam_off = law.cam_away
	main.snap_cam()
	_tour_go(1)
	_tour_dark = 0.0

## 全黑：镜头还给她，它从画面外头往回飞
func _tour_back() -> void:
	_arrive()
	law.cam_away = Vector2.INF
	law.cam_off = Vector2.ZERO
	main.snap_cam()
	_sx = main.player.position.x + _toward * 380.0
	_off = _sx - home.x - float(where(_t)[0])
	_off0 = _off
	_up0 = 0.0
	_up = 0.0
	_trip = true
	_go(BACK)
	_tour_go(3)
	main.busy = false
	main.player.frozen = false
	law.truce = maxf(law.truce, 1.0)
	main.open_up(str(TOUR.flag))

func _tour_end() -> void:
	if _tour < 3:                                                     # 演到一半这一片没了
		law.cam_away = Vector2.INF
		law.cam_off = Vector2.ZERO
		main.busy = false
		main.player.frozen = false
	_tour = -1
	main.fade.modulate.a = 0.0
	main.fade.color = _black

## 布包底下正中在哪（挂在钩尖上）
func _bag_at() -> Vector2:
	return eye.round() + Vector2(roundf(_swing * clampf(_reach / HOOK, 0.0, 1.0)), roundf(_reach)) + BAG_FOOT - BAG_EAR

## 布包往桌上落，搁稳了一会儿，里头的摆出来
func _settle_bag(dt: float) -> void:
	if _drop.is_empty(): return
	if _drop.t < 0.0:
		_drop.v += 520.0 * dt
		_drop.at.y += _drop.v * dt
		if _drop.at.y < _drop.y: return
		_drop.at.y = _drop.y
		_drop.t = 0.0
		if not law.unseen(_drop.at): law.sfx("pat")
		return
	_drop.t += dt
	if _drop.t >= 0.3 and not _bag.is_empty(): _hand_over()
	if _drop.t >= 0.6: _drop = {}

func _hand_over() -> void:
	if not _bag.is_empty() and is_instance_valid(law): law.landed(_bag_to, _bag)
	_bag = {}

## 不管演到哪儿，当场算送到
func _arrive() -> void:
	_hand_over()
	_hung = false
	_drop = {}

## 放下来：从 70 像素高到离地 8 像素，机身跟着降，一边降一边刹住
func _down(line: float, back: float) -> void:
	var k: float = 1.0 - pow(1.0 - clampf(_st / float(_sec.lower), 0.0, 1.0), 2.0)
	_off = _from.x - back - 24.0 * _toward * (1.0 - k) - line
	_up = _from.y - lerpf(70.0, 8.0, k) - HOOK - NECK - _lens()

## 松开她：钩子收回去，机身回到她正上方平时那么高
func _let_up(line: float, dt: float) -> void:
	if _st > 0.12 or state == HOVER: _reach = move_toward(_reach, 0.0, dt * 130.0)
	_off = lerpf(_off, _from.x - line, minf(dt * 4.0, 1.0))
	_up = lerpf(_up, _level_up(), minf(dt * 3.0, 1.0))

## 停在她头上的时候灯口该高低多少：放在房顶上的，和在街上时离地一样高
func _level_up() -> float:
	return 0.0 if is_inf(_perch) else _perch - home.y - float(rule.get("level", 400.0))

## 钩尖在世界哪里
func _tip_at() -> Vector2:
	return eye.round() + Vector2(roundf(_swing), roundf(HOOK - _jog))

## 后领在哪。换回旧主角（--old-octo）的时候没有这几个姿势，就只是吊着
func _nape() -> Vector2:
	var look: Node2D = main.player.look
	return look.nape() if look.has_method("nape") else main.player.feet() + Vector2(-14.0 * main.player.facing, -NECK)

func _pose(stage: String) -> void:
	if main.player.look.has_method("hooked"): main.player.look.hooked(stage)

## 她在哪、演哪个姿势。机身已经摆好了，后领对准钩尖
func _pin(dt: float) -> void:
	var p: CharacterBody2D = main.player
	match state:
		GRAB: p.position = _from + Vector2(0, -3.0 * _soft(_st / float(_sec.grab)))
		LIFT:
			var k: float = minf(_st / float(_sec.lift), 1.0)
			var hung: Vector2 = p.position + _tip_at() - _nape()
			p.position = (_from + Vector2(0, -3.0)).lerp(hung, k * k * (3.0 - 2.0 * k)) + Vector2(sin(_st * 7.0) * 1.5 * k * (1.0 - k), 0)
		BITE, AWAY, LOWER:
			_pose("bite" if state == BITE else "fly" if state == AWAY else "down")
			p.position += _tip_at() - _nape()
		LAND:
			var k: float = minf(_st / FALL, 1.0)
			_pose("land" if k >= 1.0 else "down")
			p.position = _from + Vector2(_land_x * (1.0 - k), -8.0 * (1.0 - k * k) - 0.5 * k * k)
		HOVER:
			if _under_bridge(_stop) and p.look.has_method("_play"): p.look._play("idle", 0)          # 已经落地，不查被拎住时的后领握点
			p.position = _from + Vector2(0, (-5.0 * sin(PI * minf(_jolt / 0.24, 1.0)) if _tip == 0.0 else 0.0) - 0.5)
	if dt > 0.0: p.look.tick(dt)

## 灯灭一下，亮着飞回刚才的地方
func _home(dt: float) -> void:
	_st += dt
	var sec := maxf(absf(_off0) / float(rule.retry.home_speed), float(rule.retry.home_min))
	_off = _off0 * (1.0 - _soft(_st / sec))
	_low = float(rule.light_w) / 2.0
	_up = _up0 * (1.0 - _soft(_st / sec))
	_reach = 0.0 if not _trip else TRIP_HOOK * (1.0 - _soft((_st / sec - 0.7) / 0.3))      # 空着回来的，快到了才把钩子收上去
	if _st > 0.1: _perch = INF                                 # 灯正灭着
	_power = maxf(1.0 - _soft(_st / 0.08), _soft((_st - _dark + 0.12) / 0.12) * (1.0 - smoothstep(20.0, 60.0, absf(_up))))      # 还在高处的，飞低了灯才亮
	if rule.has("shut") or rule.has("lid"): _power = maxf(1.0 - _soft(_st / 0.08), 0.0)      # 合着眼飞回去
	if _trip: _power = 0.0                                     # 送完东西黑着回来
	if _st >= maxf(sec, _dark):
		_off = 0.0
		_up = 0.0
		_power = 0.0 if _trip else 1.0
		_warm = 0.0 if _trip else 9.0
		if _trip and _level() > 0.5 and absf(at.x - main.player.position.x) < float(spec["机身"]["铃"]): _bell()      # 灯要亮了
		_trip = false
		if rule.has("shut") and _parked(_t) >= 0.0: _t -= _parked(_t)      # 回来正赶上停着：从头抖一遍眼皮再睁
		_go(FLY)

# ================================================================ 每帧
func _physics_process(dt: float) -> void:
	_clock += dt
	_peep_in(dt)
	_look_over(dt)
	_second_look()
	_rounds()
	_ease_in()
	if state in [FLY, BACK, SEND]: _t += dt * _dwell(dt) * _keep_time()          # 提着她的时候这一趟先停着
	if state == FLY and _warm < WARM:                      # 灯慢慢亮：0.9 成以前看不见人
		_warm += dt
		_power = _soft((_warm - WARM + 0.6) / 0.6)
	_settle_bag(dt)
	if state == FLY: _watch(dt)
	elif state == SEND: _deliver(dt)
	elif state == SLEEP: _sleep(dt)
	elif state == BACK:
		_home(dt)
		_watch(dt)
	elif state == BAIT:
		_st += dt
		if is_instance_valid(led): led.fly(_st, dt)
		else: bait_over()
	if _tour >= 0: _touring(dt)
	var held: bool = _holding()
	if held: _carry(dt)
	if state == FLY and rule.has("shut"): _power = _wink()
	if state == FLY and rule.has("lid"): _power = led.lamp() if is_instance_valid(led) else 0.0
	_doubt_her(dt)
	_heave(dt)
	_mien(dt)
	_place()
	_toll(dt)
	var v := (eye.x - _was) / maxf(dt, 0.001)
	if absf(v) > 1500.0: v = 0.0                           # 换到路口上空那一下，线不甩
	_was = eye.x
	_swing_v += ((clampf(-v * 0.06, -8.0, 8.0) - _swing) * 60.0 - _swing_v * 6.0) * dt
	_swing = clampf(_swing + _swing_v * dt, -8.0, 8.0)
	if held and _holding(): _pin(dt)
	_sway(v, dt)
	_lag_v += (-(_lag + v * 0.11) * 30.0 - _lag_v * 2.2) * dt
	_lag += _lag_v * dt

## 机身歪多少：往哪边飞哪边低，起步更低，急刹翘起来再晃回去。刹住那一下、铃响那一下抖两三格
func _sway(v: float, dt: float) -> void:
	_bank(v, dt)
	var b: Dictionary = spec["机身"]
	var d: float = (eye.x - main.player.position.x) * way         # 负的 = 还没到她头上
	if _told != 0 and (way != _told or state != FLY): _told = 0      # 掉过头了
	_tell()
	_late()
	if _told != 0: pass
	elif d > 0.0 or d < -float(rule.warn): _rang = false
	elif not _rang and state == FLY and not rule.has("lid") and d > -float(b["铃"]) - (140.0 if _rush else 0.0) and _level() > 0.5: _bell()      # 赶路的快，远一点就响

func _bank(v: float, dt: float) -> void:
	var b: Dictionary = spec["机身"]
	_slow = lerpf(_slow, v, minf(dt * 8.0, 1.0))
	var push: float = clampf((v - _slow) * 8.0, -90.0, 90.0)
	var want: float = clampf(v * float(b["飞"]) + push * float(b["冲"]), -6.0, 6.0)
	var own: Dictionary = rule.get("mien", {})
	_lean_v += ((want - _lean) * float(own.get("弹", b["弹"])) - _lean_v * float(own.get("收", b["收"]))) * dt
	_lean = clampf(_lean + _lean_v * dt, -7.0, 7.0)
	_jar += dt
	_glance = maxf(_glance - dt, 0.0)
	if absf(v) > 55.0: _fast = true
	elif _fast and absf(v) < 18.0:
		_fast = false
		_shake(b["刹抖"])

## 它的那几下铃
func _ring() -> void:
	_rings += 1
	var i := 0
	for s: Variant in _voice("ring"):
		_knell.append([float(s), float(_voice("pitch")), i == 0 or _rings < 2 or not rule.has("calm")])      # calm：来回快的那只，头一回响几下暗几下，往后只暗头一下
		i += 1

func _voice(k: String) -> Variant:
	return (rule.get("voice", {}) as Dictionary).get(k, VOICE[k])

## 到点的铃响出来
func _toll(dt: float) -> void:
	var x: float = main.player.position.x - home.x
	if _level() < 0.5 or x < float(rule.from) - 460.0 or x > float(rule.to) + 460.0: _rings = 0      # 走到听不见的地方了
	for k: Array in _knell:
		k[0] -= dt
		if k[0] <= 0.0:
			law.sfx("clay_bell", k[1], -6.0 if _rings >= TIRED else 0.0)
			if k[2]: _dips.append(0.0)
	_knell = _knell.filter(func(k: Array) -> bool: return k[0] > 0.0)

## 天光跟着铃暗了几成：一只一个点子，机身还没进画面，看天就认得出是哪只
func _dip(dt: float) -> float:
	var long: float = float(DIP[0]) / pow(float(_voice("pitch")), 2.0)
	var most := 0.0
	for i in _dips.size():
		_dips[i] += dt
		var k: float = _dips[i] / long
		most = maxf(most, smoothstep(0.0, 0.25, k) * (1.0 - smoothstep(0.35, 1.0, k)))
	_dips = _dips.filter(func(t: float) -> bool: return t < long)
	return most * (0.5 if _rings >= (2 if rule.has("calm") else TIRED) else 1.0)

## 它往哪边走。拎着东西的时候看桌子在哪边
func heading() -> int:
	if state == DOWN: return 1 if at.x > main.player.position.x else -1
	return int(signf(_toward)) if state == SEND and _toward != 0.0 else way

## 她变好了，它盯过了，灯也走开了：身子往回一探，眼睛转回来瞪着她，铃轻响一下，她变的东西跟着抖，然后才真走。
## 只动机身和眼：灯在地上照旧往前走，什么时候照到谁都不变
func _doubt_her(dt: float) -> void:
	var p: CharacterBody2D = main.player
	var past: float = (at.x - p.position.x) * way
	var sure: bool = state == FLY and p.look.disguised() and _level() > 0.5 and not _in and _power > 0.9 and not rule.has("shut") and not rule.has("lid")
	if _doubt >= 0.0:
		_doubt += dt
		if _doubt >= float(DOUBT[1]) or not sure: _doubt = -1.0
		return
	if not sure or absf(past) > 120.0: _eyed = 0.0
	elif lit(p.feet()): _eyed += dt
	if _eyed < 0.3 or past < float(DOUBT[0]): return
	_eyed = -9.0                                               # 这一趟只来一回
	_doubts += 1
	if _doubts % 2 == 0 or _about or _again != 0 or _count >= 0.0: return
	_doubt = 0.0
	look_back(p.feet() - Vector2(0, 16), float(DOUBT[1]))
	law.sfx("clay_bell", float(_voice("pitch")) * 0.85)

func _shake(how: Array) -> void:
	_jar = 0.0
	_jars = how

func _process(dt: float) -> void:
	var p: Vector2 = main.player.feet()
	var want: float = 0.0 if _lost_her() or state in [SLEEP, DOWN] else weight(at.x - p.x) * _level() * (led.heavy() if rule.has("lid") and is_instance_valid(led) else 1.0)
	if rule.has("shut") and state == FLY: want *= lerpf(EYE_SHUT, 1.0, _power)      # 一睁眼天就黑，合上又亮回来
	press = move_toward(press, want, dt * (FADE_OUT if state == DOWN else 3.0 if absf(want - press) < 0.1 else 1.4))                  # 她被放回路口、换了地方的时候也是慢慢变
	var q: Dictionary = spec["先后"]
	var still: float = lerpf(smoothstep(0.0, float(q["布"]), press), smoothstep(float(q["布回"][0]), float(q["布回"][1]), press), ebb)
	if rule.has("shut") and state == FLY:                      # 木头人：眼睛一合上街上的人就动，眼皮一抖又都停住
		still = 0.0 if _parked(_t) < 0.0 else smoothstep(0.0, float(q["布"]), press)
		still = move_toward(quiet, still, dt * 5.0)
	elif rule.has("hush") and state == FLY:                    # 来回很短的：灯到跟前才缩，一过去就松。不然人一直缩着
		var gap: float = (at.x - p.x) * way
		still = move_toward(quiet, 1.0 if press > 0.05 and gap > -float(rule.hush[0]) and gap < float(rule.hush[1]) else 0.0, dt * 5.0)
	quiet = still
	if state == DOWN:
		ebb = move_toward(ebb, 1.0, dt * 2.0)
		if press <= 0.0: queue_free()
	law.weigh()
	_sing(dt)
	_scare(dt)
	_shiver()
	_render_patrol(dt, p)

func _render_patrol(dt: float, p: Vector2) -> void:
	var mid: Vector2 = area.origin + VIEW / 2.0
	var near := absf(at.x - mid.x) < FAR and absf(at.y + 60.0 - mid.y) < 400.0
	_show(near or press > 0.0)
	if not visible: return
	_beam.position = Vector2(at.x - 120.0, at.y).round()
	_beam.visible = near and _power > 0.0
	_loose.visible = _hung or not _drop.is_empty()
	if _loose.visible: _loose.queue_redraw()
	_bright.visible = _shaken >= 0.0
	if _bright.visible: _bright.queue_redraw()
	_hull.position = eye.round()
	if int(_jar / 0.05) < _jars.size(): _hull.position += Vector2(_jars[int(_jar / 0.05)][0], _jars[int(_jar / 0.05)][1])
	_eye.position = _hull.position
	_wire.position = _hull.position
	if rule.has("lid") and is_instance_valid(led): for n: Node2D in [_hull, _eye, _wire]: n.rotation = led.turns() * PI / 2.0
	var dip: float = _dip(dt)
	_drain.visible = press > 0.001 or dip > 0.0              # 来回短的那两只，铃响的时候天还没开始暗
	_copy.visible = _drain.visible
	_drain.position = area.origin
	_sand.visible = press > 0.0
	_sand.position = area.origin
	if near:
		var where_ := _under()
		where_["clock"] = _clock
		_push(_beam, where_)
		if _drain.visible: _push(_drain, where_)
		if _sand.visible: _push(_sand, where_)
		_look_out()
	if state == DOWN: for n: Node2D in [_hull, _eye, _wire, _chain, _claw]: n.hide()
	if press > 0.0:
		var line := _across()
		line["clock"] = _clock
		line["her"] = p.round()
		line["corner"] = area.origin
		line["power"] = _power if near else 0.0
		line["aim"] = roundf(at.x)
		_push(_sand, line)
		_push(_drain, line)
		_push(_drain, {"way": float(way), "dark": _power})
	if _drain.visible: _push(_drain, {"much": press, "blink": float(DIP[1]) * dip, "corner": area.origin, "lens": eye.round(), "ebb": ebb, "her": p.round(), "power": _power if near else 0.0, "eyed": 0.0 if state == DOWN else 1.0})
	_push(_rim, {"k": smoothstep(0.35, 0.8, press)})
	_rim.queue_redraw()
	_left += dt
	if _left < BEAT: return
	_left = fmod(_left, BEAT)
	_cast.queue_redraw()
	_dust.queue_redraw()

func _show(on: bool) -> void:
	visible = on

## 灯底下的地和板，给两份着色器
func _under() -> Dictionary:
	var l := eye.round()
	var mid := roundf(at.x)
	var ground := PackedFloat32Array()
	var above := PackedFloat32Array()
	for i in 121:
		var x := mid - 120.0 + i * 2.0
		ground.append(land(x))
		above.append(roof(x))
	return {"lens": l, "aim": mid, "ground_y": land(mid), "half_low": _low, "power": _power, "land": ground, "roof": above}

## 这一屏从左到右的地和顶，每 4 像素一个
func _across() -> Dictionary:
	var ground := PackedFloat32Array()
	var above := PackedFloat32Array()
	for i in 121:
		var x: float = area.origin.x + i * 4.0
		ground.append(land(x))
		above.append(roof(x))
	return {"line_y": ground, "line_top": above}

## 路面：灯底下最低的那层地（板桥底下就是沟底）
func land(x: float) -> float:
	if not is_inf(_perch): return _perch
	var i := roundi(x)
	if not _land.has(i):
		var low := -INF
		for y in area.floors_at(i):
			var h: float = y - home.y
			if h > float(rule.lens_y) + 90.0 and h < float(rule.lens_y) + float(rule.get("deep", 200.0)): low = maxf(low, y)
		if low == -INF: return home.y + float(rule.get("level", 400.0)) + 8.0              # 路还没算好、出了这一段
		_land[i] = low
	return _land[i]

## 挡住灯的顶：cover 里那两处头上的平台
func roof(x: float) -> float:
	var i := roundi(x)
	if not _roof.has(i):
		var top := 0.0
		for q in _tops: if i >= q[0].x and i <= q[1].x: top = lerpf(q[0].y, q[1].y, (i - q[0].x) / maxf(q[1].x - q[0].x, 1.0))
		_roof[i] = top
	return _roof[i]

func _sing(_dt: float) -> void:
	if _hum == null:
		if DisplayServer.get_name() == "headless" or not ResourceLoader.exists(HUM): return
		_hum = AudioStreamPlayer.new()
		_hum.stream = load(HUM)
		if _hum.stream is AudioStreamWAV:                         # 首尾接得上，一直转
			_hum.stream.loop_mode = AudioStreamWAV.LOOP_FORWARD
			_hum.stream.loop_end = roundi(_hum.stream.get_length() * _hum.stream.mix_rate)
		_hum.volume_db = -80.0
		add_child(_hum)
		_hum.play()
	_hum.volume_db = linear_to_db(maxf(press * press, 0.0001)) - 4.0
	_strain = move_toward(_strain, 1.0 if state in [GRAB, LIFT, BITE] else 0.0, _dt * 1.6)      # 往上提她的时候使着劲，嗡声拔高，飞开再落回来
	_hum.pitch_scale = (0.92 + 0.08 * press + 0.2 * _strain) * (0.45 + 0.55 * press if state == DOWN else 1.0) * float(_voice("hum"))

# ================================================================ 画
## 东西的长影子：倒着铺在土坡上，背着飞碟的灯歪过去。灯远就又长又斜，灯到了头顶缩成脚边一小摊；直着往下铺会像倒影
func _draw_cast() -> void:
	if press <= 0.0 or _power <= 0.0: return
	var view := Rect2(area.origin, VIEW).grow(50.0)
	var look: Node2D = main.player.look
	for n in [look.get("_fake"), look.get("_spr")]: if n is Sprite2D and n.is_visible_in_tree(): _throw(n, main.player.feet() + Vector2(0, 1), view)
	for group in [main.residents, main.patrols]:
		for n in group: if is_instance_valid(n) and n.look: _throw(n.look._spr, n.position, view)
	if area.town:
		for p in area.town.props:
			if p.node == null or str(p.spec.get("house", "")) != "" or not is_instance_valid(p.node): continue
			var size: Vector2 = p.node.texture.get_size()
			_throw(p.node, p.node.position + Vector2(size.x / 2.0, size.y), view)

func _throw(s: Sprite2D, foot: Vector2, view: Rect2) -> void:
	if s == null or s.texture == null or s.centered or not view.has_point(foot) or absf(land(foot.x) - foot.y) > 14.0: return
	var q: Dictionary = spec["长影"]
	var st: float = lerpf(q["长"][0], q["长"][1], press)
	var away := foot.x - eye.x
	st *= lerpf(0.22, 1.0, smoothstep(0.0, 80.0, absf(away)))
	var lean: float = clampf(away / 45.0, -1.0, 1.0) * float(q["歪"]) * (0.75 + 0.25 * press)
	var from: Rect2 = s.region_rect if s.region_enabled else Rect2(Vector2.ZERO, s.texture.get_size())
	var p: Vector2 = (s.global_position + s.offset).round()
	from.size.y = minf(from.size.y, foot.y - p.y)                  # 脚底下面的不要
	if from.size.y <= 0.0: return
	var up := foot.y - p.y
	var flip := s.flip_h
	var all := s.texture.get_size()                                # 着色器要的四个数，见 drone_cast.gdshader
	_cast.draw_set_transform_matrix(Transform2D(Vector2(-1.0 if flip else 1.0, 0), Vector2(-lean * st, -st), Vector2(p.x + (from.size.x if flip else 0.0) + lean * st * up, foot.y + st * up)))
	_cast.draw_texture_rect_region(s.texture, Rect2(Vector2.ZERO, from.size), from, Color((from.position.y + from.size.y) / all.y, from.size.y / all.y, from.position.x / all.x, float(q["深"]) * press * s.modulate.a))
	_cast.draw_set_transform_matrix(Transform2D.IDENTITY)

static func _h(n: float) -> float:
	var v := sin(n * 12.9898) * 43758.5453
	return v - floorf(v)

## 沙：三层一共几颗算好，一颗一个小方块，位置和颜色都在着色器里算
func _sow() -> void:
	var layers: Array = spec["沙"]
	var a := PackedVector4Array()
	var b := PackedVector3Array()
	var all := 0
	for g: Dictionary in layers:
		a.append(Vector4(float(g["隔"]), float(g["叠"]), float(g["高"]), float(g["命"])))
		b.append(Vector3(float(g["大"]), float(g["浓"]), float(all)))
		all += (ceili(VIEW.x / float(g["隔"])) + 5) * int(g["叠"])
	var quad := ArrayMesh.new()
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = PackedVector2Array([Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)])
	arr[Mesh.ARRAY_TEX_UV] = PackedVector2Array([Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)])
	arr[Mesh.ARRAY_INDEX] = PackedInt32Array([0, 1, 2, 0, 2, 3])
	quad.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr, [], {}, Mesh.ARRAY_FLAG_USE_2D_VERTICES)
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_2D
	many.mesh = quad
	many.instance_count = all
	for i in all: many.set_instance_transform_2d(i, Transform2D.IDENTITY)
	many.custom_aabb = AABB(Vector3(-20, -20, -1), Vector3(VIEW.x + 40.0, VIEW.y + 40.0, 2))          # 位置在着色器里才有，告诉它一直在屏幕上
	_sand = MultiMeshInstance2D.new()
	_sand.multimesh = many
	_sand.z_index = area.chen_z + 4
	var m := ShaderMaterial.new()
	m.shader = load("res://planets/scripts/drone_dust.gdshader")
	_sand.material = m
	add_child(_sand)
	_push(_sand, {"lay_a": a, "lay_b": b, "near_far": Vector2(float(spec["最重"]), _far()), "home_x": home.x, "bright": hue["沙亮"], "dim": hue["沙暗"]})

## 灯扫过她变成的东西：微微发抖
func _shiver() -> void:
	var look: Node2D = main.player.look
	var fake: Sprite2D = look.get("_fake") as Sprite2D
	var on: bool = fake != null and state in [FLY, HOVER, BACK] and look.disguised() and (state == HOVER or _doubt >= 0.0 or lit(main.player.feet()))
	var beat := floorf(_clock / 0.1)
	_totter(fake if on and state == HOVER else null)
	if on:
		_shook = fake
		fake.offset.x = (1.0 if _h(beat) > 0.5 else -1.0) if _h(beat + 0.3) < float(spec["先后"]["抖"]) else 0.0
	elif is_instance_valid(_shook):
		_shook.offset.x = 0.0
		_shook = null

## 头顶停着的时候按了键：罐子踮着底边，左一下右一下晃，越晃越小，自己站稳。只歪样子，不还原
func _totter(fake: Sprite2D) -> void:
	if fake == null:
		if is_instance_valid(_tilted):
			_tilted.position = _seat
			_tilted.rotation = 0.0
		_tilted = null
		return
	if _tilted != fake:
		_tilted = fake
		_seat = fake.position
	var a := 0.0
	if _jolt < 1.1: a = (_tip * 0.26 if _tip != 0.0 else 0.09) * exp(-3.2 * _jolt) * sin(14.0 * _jolt)
	var foot := Vector2(5.0 * signf(a), 0.0)                  # 往哪边歪就踮着哪边的底
	fake.rotation = a
	fake.position = foot + (_seat - foot).rotated(a)

## 她变成的东西的亮边，盖在人那一层上头一点
func _draw_rim() -> void:
	var look: Node2D = main.player.look
	var fake: Sprite2D = look.get("_fake") as Sprite2D
	if press < 0.35 or fake == null or fake.texture == null or not fake.is_visible_in_tree() or not look.disguised(): return
	_rim.draw_set_transform((fake.global_position + fake.offset).round(), fake.rotation)
	_rim.draw_texture(fake.texture, Vector2.ZERO)
	_rim.draw_set_transform(Vector2.ZERO)

## 歇着的鸟：它一进 520 像素就全飞了，背着它飞；它走了，颜色和布都回来以后，再从同一边滑回来落下。刚落下、它还在远处晃，先不理
func _scare(dt: float) -> void:
	var d: float = at.x - main.player.position.x
	var away := d * way > 0.0
	if _flee < 0.0:
		_rest += dt
		if press > 0.0 and not away and (_rest > 1.5 or absf(d) < 300.0):
			_flee = 0.0
			_back = -1.0
			_flee_way = -signf(d)
		return
	_flee += dt
	if _back >= 0.0:
		_back += dt
		if _back > 3.4:
			_flee = -1.0
			_rest = 0.0
	elif _flee > 3.0 and (press <= 0.0 or away and absf(d) > float(spec["先后"]["鸟回"])): _back = 0.0

func _draw_birds() -> void:
	var c: Color = hue["鸟"]
	var spots: Array = rule.get("birds", spec["鸟"])
	for i in spots.size():
		var p := home + Vector2(spots[i][0], spots[i][1])
		var go := _flee - 0.12 * i - 0.25 * _h(i + 3.0)
		if _back >= 0.0: go = minf(go, 2.6 * (1.0 - _soft((_back - 0.2 * i) / 2.2)))
		if go <= 0.0:
			_dust.draw_rect(Rect2(p + Vector2(-1, -2), Vector2(3, 2)), c)
			_dust.draw_rect(Rect2(p + Vector2(1 if _h(i) > 0.5 else -2, -3), Vector2(2, 1)), c)
			continue
		if go > 8.0: continue
		p = (p + Vector2(_flee_way * (26.0 * go + 34.0 * go * go), -58.0 * go - 10.0 * go * go + 4.0 * sin(go * 9.0 + i) * minf(go, 1.0))).floor()
		var up: Array = WING[(int(go * 10.0) + i) % 4]
		for dx in 5: _dust.draw_rect(Rect2(p.x + dx - 2, p.y + up[dx], 1, 1), c)

## 这一帧该画哪几格，变了才重画。颜色跟着时段走，眼睛自己发亮
func _look_out() -> void:
	var b: Dictionary = spec["机身"]
	var her: Node2D = main.player
	var row: int = clampi(roundi(((heel if heel > 0.0 else _lean + _rock) + 6.0) / 2.0), 0, 6)
	if heel > 8.0 and not steep.is_empty(): row = 7 + clampi(roundi((heel - float(steep["歪"][0])) / 5.0), 0, 2)
	if rule.has("lid") and state == FLY and is_instance_valid(led): row = clampi(3 + int(led.tilt()), 0, 6)
	var rim: float = led.rim() - _hull.position.y if rule.has("lid") and state == FLY and is_instance_valid(led) else INF
	if rim != _rim_at:                                        # 坐在烟囱口里：低过砖沿的那几行不画
		_rim_at = rim
		_hull.queue_redraw()
		_eye.queue_redraw()
	var cock: float = _cock()                                 # 什么都没掉：歪一下头，往飞的反面歪
	if cock > 0.0: row = clampi(3 - roundi(3.0 * cock * _toward), 0, 6)
	var leaf: int = int(_clock * 10.0) % 4
	var hot: float = clampf(seen, 0.0, 1.0) if state in [FLY, BACK] else 1.0 if state in [GRAB, LIFT, BITE, AWAY] else 0.0
	# 眼皮：越起疑眯得越紧，盯着一只变好的罐子也眯；抓的时候睁大
	var past: float = (at.x - her.position.x) * way
	var stare: bool = state in [FLY, HOVER] and her.look.disguised() and absf(at.x - her.position.x) < 60.0 and _level() > 0.5 and not _in
	var lid: int = 0 if state in [GRAB, LIFT, BITE, AWAY] else 3 if stare or hot >= float(b["疑"][1]) else 2 if hot >= float(b["疑"][0]) else 1
	if state == HOVER and _jolt < 0.18 or state == FLY and not rule.has("shut") and hot < float(b["疑"][0]) and fposmod(_clock, float(b["眨"][0])) < float(b["眨"][1]): lid = 4
	# 瞳仁看着灯正照的地方；起了疑就转到她身上。灯灭的时候看前头
	var to := Vector2(lerpf(at.x, her.position.x, minf(hot * 3.0, 1.0)) - eye.x, land(at.x) - eye.y)
	var back: bool = _glance > 0.0 and state == FLY and hot < float(b["疑"][0])
	if back: to = _glance_at - eye
	var see: float = clampf(to.x / 50.0, -0.9, 0.9)
	var low: int = 2 if absf(see) < 0.5 else 1
	if back and lid == 1: lid = 2                             # 眯起来看
	if _power < 0.5:
		see = 0.9 * (_toward if state == SEND and _gone < 0.0 else -_toward if _trip or state == SEND else float(way))
		low = 0
	if state == FLY and hot < float(b["疑"][0]) and not stare or _halt > 0.0:      # 自己的小动作，起了疑、盯着她的时候不做
		if _dart != INF and not back:
			see = _dart
			low = 1
		if _squint >= 0 and lid != 4: lid = _squint
	if _peep >= 0.0 and _at_porch():                       # 往门里张望：右、左，再回到正中
		see = 0.9 * sin(TAU * _peep / PEEP)
		low = 2
		lid = 2
	if _count >= 0.0 and hot < float(b["疑"][0]):            # 低头数桌上的东西：眯着，左一件右一件
		see = clampf((_desk_x - eye.x) / 50.0, -0.5, 0.5) + 0.4 * sin(TAU * _count / 0.9)
		low = 2
		lid = 2
	if cock > 0.0:                                           # 眯着看她
		low = 2
		lid = 2
	if state == BAIT and is_instance_valid(led) and led.has_method("stare"):      # 上过当，盯着布包看（tether.gd）
		var look: Array = led.stare()
		if not look.is_empty():
			see = float(look[0])
			low = int(look[1])
			lid = int(look[2])
	var red: int = 2 if hot >= float(b["红"][1]) else 1 if hot >= float(b["红"][0]) else 0
	var pin: bool = state == HOVER or _halt > 0.0 and _halt_all - _halt > 0.08 or stare and past > -22.0 and past < 30.0 or red == 2      # 正盯着：瞳仁缩一下
	var cell: int = (red * 2 + int(pin)) * 15 + low * 5 + clampi(roundi((see + 0.9) / 0.45), 0, 4)
	var face: Array = [row, leaf, lid, cell]
	if state == SLEEP: face = _sleep_face(face)
	if rule.has("shut") and _shut_lid() >= 0: face[2] = _shut_lid()
	if rule.has("lid") and state in [FLY, BACK]: face[2] = 4 if state == BACK or not is_instance_valid(led) else led.lids() if led.lids() >= 0 else face[2]
	if face != _face:
		_face = face
		_hull.queue_redraw()
		_eye.queue_redraw()
	_wire.queue_redraw()
	var tint: Vector3 = main.air._tints.get("lit", Vector3.ONE) if is_instance_valid(main.air) and main.air.on else Vector3.ONE
	_hull.modulate = Color(tint.x, tint.y, tint.z)
	_wire.modulate = _hull.modulate
	_loose.modulate = _hull.modulate
	for n: Node2D in [_chain, _claw]:
		n.visible = _reach > 17.0
		n.position = eye.round()
		n.modulate = _hull.modulate
		if n.visible: n.queue_redraw()
	var bright: float = 0.35 + 0.65 * _power
	_eye.modulate = Color(bright, bright, bright)
	_wire.visible = state != SLEEP or _doze >= DOZE_UP           # 趴着的时候断线压在身子底下
	if state != SLEEP: return
	var up_: float = smoothstep(0.0, 1.2, _doze)                 # 太阳爬上来，机身慢慢亮
	var dim: float = lerpf(float(nest.kit["睡"]["机身乘"]), 1.0, up_)
	_hull.modulate = Color(tint.x * dim, tint.y * dim, tint.z * dim)
	var q: Array = nest.kit["睡"]["眼乘"]
	_eye.modulate = Color.WHITE if _doze >= 1.5 else Color(q[0], q[1], q[2])

## 四张图里取一格，灯心对着自己的原点。x、w：只取格子里从哪儿起多宽的一条
func _cel(on: Node2D, pic: String, col: int, row: int, off := Vector2.ZERO, x := 0.0, w := 0.0) -> void:
	var b: Dictionary = spec["机身"]
	var size := Vector2(b["格"][0], b["格"][1])
	if w == 0.0: w = size.x
	var h: float = clampf(_rim_at + float(b["灯心"][1]) - off.y, 0.0, size.y)      # 平时 _rim_at 是 INF，整格都画
	if h < 1.0: return
	var tex: Texture2D = soot if pic == "煤灰" else _pics[pic]
	if row > 6:
		tex = steep[pic]
		row -= 7
	on.draw_texture_rect_region(tex, Rect2(off + Vector2(x - float(b["灯心"][0]), -float(b["灯心"][1])), Vector2(w, h)), Rect2(Vector2(col * size.x + x, row * size.y), Vector2(w, h)))

func _draw_hull() -> void:
	if _face[0] < 0: return
	_cel(_hull, "机身", _face[1], _face[0])
	if soot != null: _cel(_hull, "煤灰", 0, _face[0])
	_cel(_hull, "眼皮", _face[2], _face[0])

## 眼和断线没有歪的格子，跟着机身挪一两像素，才不会从眼窝里、边圈上错开
func _tip_of(x: float, y: float) -> Vector2:
	var b: Dictionary = spec["机身"]
	var arm := Vector2(x - float(b["绕"][0]), y - float(b["绕"][1]))
	return (arm.rotated(deg_to_rad(float(b["歪"][_face[0]] if _face[0] < 7 else steep["歪"][_face[0] - 7]))) - arm).round()

func _draw_eye() -> void:
	if _face[0] < 0: return
	_cel(_eye, "眼", _face[3] % 15, _face[3] / 15, _tip_of(62.0, 56.0))

## 钩子图里取一条：放下来多长取最近的一档，多出来的上头那截藏在机身里。from、to = 从钩尖往上数第几行到第几行
func _hook_part(on: Node2D, from: float, to: float) -> void:
	var long_: Array = _hooks["长"]
	var row: int = 0
	while row < long_.size() - 1 and float(long_[row]) < _reach: row += 1
	var swings: Array = _hooks["甩"]
	var bend: float = _swing * clampf(_reach / HOOK, 0.0, 1.0)
	var col: int = clampi(roundi(bend / 4.0) + 2, 0, swings.size() - 1)
	var size: Vector2 = Vector2(_hooks["格"][0], _hooks["格"][1])
	var tip: float = float(_hooks["灯心"][1]) + float(long_[row])
	var reach: float = roundf(_reach)
	var top: float = minf(to, reach - 17.0)                      # 灯口下 17 像素以上是机身
	if top < from: return
	var wide: float = roundf(bend - float(_hooks["尖"][row][col][0]))
	on.draw_texture_rect_region(_pics["钩子"], Rect2(wide - float(_hooks["灯心"][0]), reach - top, size.x, top - from + 1.0), Rect2(col * size.x, row * size.y + tip - top, size.x, top - from + 1.0))

func _draw_chain() -> void:
	_hook_part(_chain, 8.0, 99.0)

## 掉出来的东西。世界坐标
func _draw_loot() -> void:
	if _shaken < 0.0: return
	var tip: Vector2 = _tip_at()
	var coat: Node = area.get_node_or_null("看包")              # 借它那圈亮边（coat.gd 的 _cut：图标、有东西的那块、四周各大一格的白边）
	for i: int in _loot.size():
		var by: Vector2 = _falling(i)
		if by == Vector2.INF: continue
		var a: float = 1.0 - smoothstep(0.85, 1.0, (_shaken - _falls_at(i)) / float(_sec.flight))
		var foot: Vector2 = (tip + by + Vector2(0, 5)).round()
		var t: Texture2D = law.icon(_loot[i])
		if t != null and coat != null and coat.has_method("_cut"):
			var c: Array = coat._cut(_loot[i])
			_bright.draw_texture(c[2], foot - Vector2(roundf(t.get_width() / 2.0), t.get_height()) + (c[1] as Rect2).position - Vector2.ONE, Color(1.0, 0.88, 0.64, a))
		law._put_icon(_bright, _loot[i], foot, a)

## 挂着的和正往下落的布包。世界坐标
func _draw_loose() -> void:
	if not _pics.has("布包"): return
	if _hung: _loose.draw_texture_rect_region(_pics["布包"], Rect2(_bag_at() - BAG_FOOT, BAG_CELL), Rect2(Vector2(3.0 * BAG_CELL.x, 0), BAG_CELL))
	if _drop.is_empty(): return
	var col: float = 3.0 if _drop.t < 0.0 else 1.0 if _drop.t < 0.1 else 2.0 if _drop.t < 0.2 else 0.0
	_loose.draw_texture_rect_region(_pics["布包"], Rect2(Vector2(_drop.at).round() - BAG_FOOT, BAG_CELL), Rect2(Vector2(col * BAG_CELL.x, 0), BAG_CELL), Color(1, 1, 1, 1.0 - smoothstep(0.3, 0.6, float(_drop.t))))

func _draw_claw() -> void:
	_hook_part(_claw, 0.0, 7.0)

## 西边一截扯断的缆绳，东边一只陶铃，各跟各那头
func _draw_wire() -> void:
	if _face[0] < 0: return
	var col: int = clampi(roundi((_lag + 1.5 * sin(_clock * 2.1) + 10.0) / 2.0), 0, 10)
	_cel(_wire, "断线", col, 0, _tip_of(31.0, 45.0), 0.0, 62.0)
	_cel(_wire, "断线", col, 0, _tip_of(95.0, 45.0), 62.0, 62.0)
