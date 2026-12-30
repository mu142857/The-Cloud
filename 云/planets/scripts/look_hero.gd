extends "res://planets/scripts/look.gd"
## 主角现在的样子：戴礼帽、穿大衣的章鱼，六条触手每一帧自己找落脚的地方。启动参数 --old-octo 换回老章鱼（look_octo.gd）。
## 怎么动在 hero_body.gd（只算数），这里管三件事：看 player 在干什么 → 叫哪个动作；把算好的数交给着色器画；躲藏变身。
## 画：一张 184×150 的小画布（SubViewport），里面三四层铺满的方块，各用一个着色器（hero_legs / hero_coat / hero_climb）；
##   画好的整张交给 _spr，所以太阳光、影子、倒影、飞碟的光这些认 _spr 的地方都不用改。脚底在画布的 (92, 100)。
## 碰撞、走多快、跳多高、躲多久全照老章鱼，一个数没动。图从 tools/hero_make.py 来。
## 【12-25 写的，只在 Python 里对过样子，还没在 Godot 里跑过。】

signal hid
signal shown
signal failed                       # 被看见，没躲成
signal touched(at: Vector2, what: String, power: float)      # 触手尖落地，touch.gd 拿去扬灰

const BODY := preload("res://planets/scripts/hero_body.gd")
const MORPH := preload("res://planets/scripts/hero_morph.gd")
const MIMIC := preload("res://planets/scripts/octo_mimic.gd")
const GROUND := preload("res://planets/scripts/ground.gd")
const SHEET := preload("res://planets/art/hero/hero.png")
const BALL := preload("res://planets/art/hero/ball.png")
const TIP := preload("res://planets/art/octo/octo_tip.png")
const RIDE := "res://planets/art/hero/ride.png"      # 被钩着飞、骑粮袋、坐吊篮，tools/ride_make.py 出的，怎么排的写在它开头
const RIDE_BOOK := "res://planets/data/hero_ride.json"
const LEGS := preload("res://planets/scripts/hero_legs.gdshader")
const COAT := preload("res://planets/scripts/hero_coat.gdshader")
const CLIMB := preload("res://planets/scripts/hero_climb.gdshader")
const SIZE := Vector2i(184, 150)
const FOOT := Vector2(92, 100)
const HALF := 92                    # 往两边看多远的地
const MS := 0.1
const CURL := 0.6                   # 缩成一团几秒，这段里被看见就弹回来
const SOFT := 0.42                   # 第几秒开始看得出在变。缩好就接着变，不干等；到 CURL 之前照样会被看见弹回来
const LEAD := 2.3                    # 变身时触手比身子快：先把触手收好，帽子最后扣下来
const SINK := [4, 3, 6, 16, 26, 34, 37, 38, 38, 38, 37, 37, 37, 37]      # 缩的那 14 格，帽顶各在第几行
const TURN := 0.5                   # 变样子几秒，已经认不出了
const AIR_MIN := 0.08
const LOW := {"sand_huaishu/gang": 2.0, "sand_huaishu/tuo": 2.0, "sand_huaishu/pi": 2.0, "sand_huaishu/yan": 2.0, "sand_huaishu/piao": 2.0, "sand_huaishu/bank": 2.0, "sand_zhenxi/che": 2.0,
	"sand_yaopo/pu": 2.0, "sand_yaopo/peng": 2.0, "sand_ji_s2/bu": 2.0, "sand_ji_s3/gu": 2.0, "sand_ji_s3/zhan": 2.0, "sand_ji_s4/liang2": 2.0, "sand_ji_x4/cha": 2.0, "sand_qu_x2/tao": 2.0}      # 屋顶比她矮几格，进去自己坐低
const KILN := "sand_yaopo/yao"      # 凉了的窑：矮 9～22 格，摊平了钻
const STOOP := [66, 57, 51, 46, 41, 36, 31]      # 进矮门弯腰弯到第几格，帽顶离脚底多高。图是 hero.png 第 7 行，../云/art/sand_town/主角/_design/stoop_sim.py 画的
const SQUAT := 5                     # 蹲着拽弯到第几格
const PEGS := [-1172, -1160, -1149, -1138, -1127, -1119, -1109]      # 凉沟码头柱子上的脚蹬，照图量的（世界坐标）
const VINE := [-1208, -1198, -1190, -1179, -1171, -1160, -1148, -1140, -1129, -1117, -1109, -1098, -1089, -1080]      # 凉沟缝口那根粗藤上的抓手（世界坐标，云/art/sand_town/凉沟/缝藤/位置.json）
const PRESS := [27, 23, 16, 13, 11]              # 弯到这一格，搭着门框的触手尖离脚底多高
const SQUASH := [0, 2, 4, 6, 7, 8, 9]             # 弯到这一格，下摆往下坐几格
const FOLD := [45, 34, 50, 38, 31, 42, 48]      # 坐低的时候先叠掉大衣哪几行
const GRIP := {"held_up": [[-14, -32], [-10, -35], [-7, -38]], "held": [[-5, -38], [-5, -38], [-5, -38], [-5, -38], [-5, -37], [-5, -37], [-5, -37], [-5, -37]],
	"held_walk": [[-5, -37], [-5, -38], [-5, -38], [-5, -37], [-5, -37], [-5, -38], [-5, -38], [-5, -37]], "held_down": [[-8, -32]]}      # 后领被攥住的那一点，和老章鱼同一个地方
const EYES := [[Color8(236, 217, 178), Color8(245, 201, 92), Color8(245, 201, 92), null, null, null, null, null, null, Color8(245, 201, 92), Color8(245, 201, 92), null, Color8(236, 217, 178)],
	[null, Color8(220, 150, 50), Color8(220, 150, 50), null, null, null, null, null, null, Color8(220, 150, 50), Color8(220, 150, 50), null, null]]
const TIP_SIZE := 12

var seen_fn: Callable
var watcher_fn: Callable
var state := FREE
var last := {}                      # 上一次变成了什么
var b := BODY.new()

var _vp := SubViewport.new()
var _under: ColorRect               # 触手（大衣底下的）
var _coat: ColorRect
var _over: ColorRect                # 触手（盖在大衣前面的）
var _front: ColorRect               # 缩起来时的帽子、脸、手
var _arms: ColorRect                # 爬梯子时的大衣和胳膊
var _shade := Node2D.new()          # 触手底下压着的一点暗
var _spr := Sprite2D.new()
var _tip := Sprite2D.new()
var _fake := Sprite2D.new()
var _eyes := Node2D.new()
var _data := PackedVector4Array()    # 交给着色器的数，184×3，每格放什么写在 hero_legs.gdshader 开头
var _data_tex: ImageTexture
var _her: Array = []                # 变的每一步里还是她的那部分，184×150，脚底和小画布对齐

var _tick := -1                     # 这个物理帧算过了没有
var _on := false                    # 放到地上过没有
var _was := Vector2.INF             # 上一帧脚底
var _seen_at := Vector2.INF         # 上回量地面时在哪
var _seen_by := ""
var _pose := ["", 0]                # 被带着走的时候别人叫放的姿势
var _low := 0.0
var _tub := Vector3.ZERO            # 坐在盆里：沿多宽、沿多高、水多高
var _tub_on := false
var _line := PackedFloat32Array()   # 没算吊桥往下沉的地面
var _roof := Vector2.ZERO           # 屋顶矮几格、要不要摊平
var _inward := 0.0                  # 摊平了有半件大衣宽，离墙头不够就往里挪几格画
var _ends := Vector2(-INF, INF)     # 摊平着钻的这间，两头的墙在哪：披风尾巴和触手别伸到墙外
var _up := 0.0                      # 抬头抬到几成，0～2
var _gaze := Vector2.INF
var _gaze_t := 0.0
var _take := Vector2.INF            # 伸手拿：东西在哪
var _take_t := 0.0
var _take_sec := 0.0
var _take_back := -1.0
var _door := ""
var _door_was := 9.0                 # 按下进门多久了：触手搭着门框的那一下从这儿数
var _door_i := 0                    # 进矮门弯到第几格，0 = 站直
var _door_to := 0                   # 该弯到第几格，一格一格过去
var _door_t := 0.0
var _suck := 0.0                    # 大耳朵在吸气：吸了多久，0 = 没吸
var _sucked := false
const BOWL := [Vector2(58, 48), Vector2(58, 48), Vector2(58, 49), Vector2(64, 49), Vector2(55, 46), Vector2(57, 48), Vector2(62, 54), Vector2(64, 60), Vector2(65, 65), Vector2(65, 65), Vector2(62, 48), Vector2(67, 47)]      # 端着碗的每一格，碗底正中在哪，照 carry_sim.py
const TWIST := [Vector2(50, 48), Vector2(55, 48), Vector2(55, 48), Vector2(54, 48), Vector2(52, 38), Vector2(15, 38), Vector2(50, 39), Vector2(50, 35), Vector2(50, 36), Vector2(47, 45), Vector2(50, 46), Vector2(55, 45), Vector2(47, 47)]      # 拧水嘴每一格近处那只手的正中
const BOWL_TIP := {3: 3.0, 4: -2.0}
const FLINCH := [Vector2(55, 52), Vector2(57, 59), Vector2(58, 65)]      # 吓一跳那三格的碗底，照 mid_sim.py
const LINING := [Rect2(9, 36, 24, 26), Rect2(47, 36, 24, 26)]      # 大衣全开，两片里子挂东西的地方，照 coat_sim.py
const TUMBLE := [0, 1, 2, 3, 4, 6, 8, 9, 11, 13]      # 被吹落地放哪几格（ride.png 的 tumble 有 14 格）
var _door_wide := 1.0
var _haul := Vector3.ZERO           # 拽东西：抓着哪（世界坐标），使几成劲
var _haul_ask := false
var _haul_low := false                # 蹲着拽
var _haul_let := false                # 蹲着、刚松手
var _duck := 0.0                     # 头顶有多高，这一帧叫过才不是 0
var _ducked := false
var _haul_k := 0.0                  # 触手出去几成了，0 = 没在拽
var _haul_lean := 0.0               # 仰了几档，0～3，慢慢跟上使的劲
var _haul_late := 0.0               # 帽子晚半拍
var _reach_at := Vector2.INF              # 往高处够哪（世界坐标）
var _up_left := 0.0                 # 还停几秒
var _up_k := 0.0
var _up_aside := false
var _toss := -1.0                    # 甩绳甩到第几秒，-1 = 没在甩
var _toss_ask := false
var _toss_sec := 1.6
var _toss_k := 0.0                   # 触手出来几成
var _toss_at := Vector2.INF          # 触手尖在哪（世界坐标）
var _push_ask := false
var _push := Vector2.ZERO            # 往哪边推、东西走多快
var _push_k := 0.0                   # 压上去几成了
var _push_t := 0.0                   # 蹬到哪儿了，1 = 蹬完一下
var _up_tug := 1.0                  # 上一回拽了多久
var _far_path := PackedVector2Array()      # 推东西的时候远处那条
var _path := PackedVector2Array()   # 那条触手走哪几个点，空的就照平时的弯
var _anim := 0.0
var _air_t := 0.0
var _vy := 0.0
var _scruff := false                 # 被抓着：后领攥在警察手里，不是吸在光里
var _ck := 0.0                      # 坐在筐里、盆里缩了几成
var _top := 0.0                     # 正爬的梯子头在哪
var _ladder_x := INF

var _cup := "hold"                  # 端着碗放到哪一段
var _cup_t := 0.0
var _cup_ask := false
var _cup_i := -1                    # 端碗放哪一格，-1 = 没端
var _twist := ""                    # 正拧水嘴：slip 拧不动、turn 拧得动
var _twist_t := 0.0
var _tend := ""                      # 火盆边上：warm 烤一下 / throw 扔进去 / loath 舍不得
var _tend_t := 0.0
var _tend_at := Vector2.ZERO          # 盆口正中
var _tend_from := Vector2.INF         # 东西原来在哪
var _tend_cut := Rect2()
var _tend_on := false                 # 这一拍真在演
var _tend_cell := Vector2(-1, 0)      # 身子用哪一格，-1 = 照平时
var _thing := Sprite2D.new()          # 手里那件，夹在大衣和手中间
var _thing_at := Vector2.INF          # 它的正中在哪，没拿着是 INF
var _thing_part := Rect2(0, 0, 1, 1)   # 露出来哪一截（占整件的几成）：塞进怀里、递到别人手里的时候一格一格盖住
var _pick := -1.0                      # 正蹲下捡东西，第几秒
var _pick_at := Vector2.INF            # 东西原来在哪（底边正中，世界坐标）
var _stall := false                    # 付钱：对面是摊主的手
var _clay := 0                         # 扶着泥坯：1 = 搭着　2 = 往前推　3 = 往回拢
var _clay_ask := 0
var _clay_lean := 0.0
var _brace := 0.0                      # 拽的时候触手往前蹬几格
var _fire := Vector2.INF              # 火盆在旁边：拉大衣、烤火的时候往后让一让
var _yield := 0.0                      # 让了几格，往背后是正
var _yield_f := 1                      # 让的时候脸朝哪
var _yield_v := 0.0                    # 这一拍挪多快
var _turn := -1.0                     # 转身到第几秒
var _turn_dir := 1
var _turn_low := true
var _twist_i := -1                   # 放第 13 行哪一格，-1 = 没在拧
var _no := -1.0                     # 摇头摇到第几秒
var _wave := -1.0                   # 挥手挥到第几秒
var _open_ask := false
var _open_side := 0
var _open_k := 0.0                  # 大衣拉开几成
var _open_up := false               # 正在拉开，不是在合
var _open_from: Array = [Vector2(0, 11)]      # 拉开那 0.25 秒依次放哪几格
var _flinch := -1                   # 顶着矮顶洒了面，吓一跳：哪种弯法，-1 = 没有
var _aside := INF                   # 叫她站到哪儿（世界坐标 x），见 stand_aside()
var _nap := false
var _nap_t := 0.0                   # 帽子拉了多久
var _wash := ""                    # 被浪卷着到哪一段
var _ask := ""                      # 这一帧别人叫的是哪套：hook 被钩着 / sack 骑粮袋 / sit 坐吊篮
var _ride := ""                     # 正演着哪套，"" = 没有
var _ride_t := 0.0
var _stage := ""                    # 被钩着：bite 咬住 / fly 飞 / down 往下放 / land 踩到地
var _sack := Vector2.ZERO           # 剩几成、捂没捂
var _press := 0.0                   # 触手伸过去捂了几成
var _seat := Vector3.ZERO           # 离筐中线多远、筐荡的速度、往回缩了几成
var _rim := 0.0                      # 筐歪着：右沿比中线低几像素
var _late := Vector4.ZERO           # 身子晚几格、它的速度、帽子晚几格、它的速度
var _beat := 0                      # 坐着的时候放到第几个 0.1 秒
var _sit := Vector2i.ZERO           # 这 0.1 秒里身子、帽子各晚几格
var _ride_book := {}
var _ride_img: Image
var _ride_tex: Array[ImageTexture] = []      # 身子、垫在后头的、盖在前头的
var _ride_now := [-1, -1, -1]
var _ride_flip := false
var _behind := Sprite2D.new()       # 袋子后头的触手，低两层
var _lash := Sprite2D.new()         # 躲在绳子上：变成的东西后头，还绕着绳子的那四条
var _airy := 1.0                    # 她站的地方风多大：0 屋里和地底下，1 街上，2 风口（WINDY）
var _airy_now := 1.0                 # 进屋出屋慢慢变
var _tag_x := 0.0                    # 帽檐上的小牌子荡到哪、多快
var _tag_v := 0.0
var _neck_x := 0.0                   # 远处那片领子，同上
var _neck_v := 0.0
var _vel_was := 0.0
var _flick := 1.0
# 转身：头先转正（大衣还朝旧的那边），再是大衣转正（头已经朝新的那边），各 4 个物理帧，然后才是整个朝新的那边。
# 只换画。player.facing、速度、碰撞在按下去那一帧就是新的
const SPIN := 8.0 / 60.0
const SPIN_CELLS := {"站": Vector2(10, 4), "碗": Vector2(12, 4), "绳": Vector2(11, 6)}      # 每样两格，头一格朝旧的那边画。hero.png，照 turn_sim.py
const SPIN_LOW := Vector2(9, 7)      # 弯着腰的只有正面一格：加上弯到第几格（1～4）
const SPIN_BOWL := Vector2(43, 46)   # 转的时候碗底在哪
var _face := 0                       # 上一帧朝哪边，0 = 还没画过
var _spin := -1.0                    # 转到第几秒，-1 = 没在转
var _spun_now := false               # 这一帧画的是不是转身那几格
# 松手停下来：手臂从摆到一半的地方先收一格，再站好；起步从手贴着身子的那格走起
const SETTLE := {7: 8, 9: 8, 10: 9, 11: 12, 12: 8, 13: 8, 14: 13}
var _pace := 8                       # 走路走到第几格
var _pace_from := -1.0               # 这趟从 b.walked 等于几开始走的，-1 = 没在走
var _settle_t := 9.0
var _loose := Vector3.ZERO           # 这 0.1 秒画的：衣摆、牌子、领子
var _tilt := 0                      # 走绳子：胳膊这 0.1 秒歪到第几格，-2～2
var _ahead := Sprite2D.new()        # 搭在筐外头的触手和手，高两层
var _t := 0.0                       # 躲：这一段放了多久
var _back := 0.0                    # 没躲成：缩到几成弹回来的
var _curl_at := Vector2.ZERO
var _curled := false
var _job := -1
var _job_out := {}
var _frames: Array = []
var _undo := 0.0                     # 变了个底被看见：从变到的那一步倒着放回去
var _bump := []                       # 变完那一下的三张：墩矮、口沿歪过来、歪过去
var _bump_t := 9.0
var _high := 0                          # 变成的东西多高
var _wide := Vector2i.ZERO            # 变成的东西左右两边离脚心多远
var _from := SOFT                     # 这一次从第几秒开始变的（后台没算完就晚一点，最晚到 CURL）
var _rest: Array = []
var _own: Array = []                # 有专门画的样子（town.gd 的 turns_to）：[触手尖勾一下, 有人看着缩回去]。没有是空的
var _dark := Color.BLACK
var _eye_at := Vector2i(-1, -1)
var _eye_two := false
var _eye_open := 0
var _eye_d := 0
var _look := 0
var _act_t := 0.0
var _t_mix := 0.0                     # 上一次画到变的第几秒
var _tip_side := 1
var _tip_edge := 0
var _pad := 0
var _drops := PackedInt32Array()
var _lean := PackedFloat32Array()     # 脚心左右各 30 格，地顺下来低几格（_slope 算的）
var _lean_at := INF
var _lit_ask := false               # 被飞碟的灯照着：照了几秒、灯走了还剩几秒、现在第几格
var _lit_t := 0.0
var _lit_out := 0.0
var _lit_i := -1
# 走着、跳着、端着碗被照到：腾不出手，脖子一缩、帽檐一压，照走不误。跑出来了头转正、往背后看一眼、再转回来。
# 都只换头，步子还是原来那一格（hero.png 第 18～21 行，照 shy_sim.py）。速度、朝向、能不能动都不碰
const PEEK := 0.5                    # 看一眼多久：0.1 正脸，0.3 往后，0.1 正脸
var _shy := -1.0                     # 缩了几秒，-1 = 没缩
var _shy_out := 0.0                  # 灯离开几秒了
var _peek := -1.0
var _lit_x := INF                    # 飞碟在哪边，没人说就当在背后
var _work := ""                     # 正在动手开哪一处、第几秒、那一处站的点
var _work_t := 0.0
var _work_cell := -1
var _rx := 2                        # 坐吊篮：在筐里的第几档
var _soot := -1.0                   # 一脸灰，第几秒；-1 = 没有
var _ear := Vector2.INF             # 正贴着哪个罐口听
var _ear_t := 0.0
var _pay := -1.0                    # 付钱，第几秒
var _hand_at := Vector2.INF         # 递东西：那只手在哪
var _snatch := -1.0                 # 从高处拿下来，第几秒
var _lift_up := 0.0                 # 身子抬高几格，负的是蹲低
var _lift := -1                     # 抱东西用第 10 行哪一格
var _pay_tex: Array[Texture2D] = [null, null]
var _pay_cut: Array[Rect2] = [Rect2(), Rect2()]
var _work_slow := false             # 推完了慢慢走回原地，不然后头的触手跟不上
var _push_low := 0.0
var _stuck_at := Vector2.INF           # 推不动：手掌贴在哪，这一帧叫过才有
var _stuck_t := 0.0
var _stuck_again := false
var _stuck_i := -9                     # 演到哪一格：-2、-1 手正抬起来，0～14 = hero.png 第 29 行，-9 没在推
var _stuck_up := Vector2.ZERO           # 手正抬起来的那一格
var _stuck_dx := 0.0                   # 身子挪开几格，手掌才正好贴上
var _work_at := Vector2.ZERO
var _front_new := false
var _tuck_was := 0.0
var _haul_in := 0.0                     # 蹲着拽上几秒了
var _cell_was := Vector2.ZERO           # 上一帧身子本来那格（不算垫的）
var _cell_now := Vector2.ZERO           # 这一格画的是哪格大衣、摆在哪
var _place_now := Vector3.ZERO
var _kind := "站"                        # 上一格是哪一类姿势
var _mids: Array = []                   # 还要垫的中间格
var _mid_t := 0.0
var _props := {}                     # 撑在台阶上的是哪几条，各多粗
var _stair := 0                      # 脚下是台阶：低的那边在 -1 左 1 右，0 = 不是台阶
var _shades: Array[Vector3] = []    # 暗的一段：左、上、多长

func _init() -> void:
	_data.resize(SIZE.x * 3)
	_data_tex = ImageTexture.create_from_image(_data_image())
	_drops.resize(MIMIC.CW)
	_lean.resize(61)

func _ready() -> void:
	_vp.size = SIZE
	_vp.transparent_bg = true
	_vp.disable_3d = true
	_vp.gui_disable_input = true
	_vp.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	_vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(_vp)
	_under = _layer(LEGS)
	_coat = _layer(COAT)
	_arms = _layer(CLIMB)
	_over = _layer(LEGS)
	_front = _layer(COAT)
	for c in [_over, _front, _arms]: c.hide()
	_thing.centered = false
	_thing.region_enabled = true
	_thing.hide()
	_vp.add_child(_thing)
	_vp.move_child(_thing, _front.get_index())
	_shade.name = "脚下"
	_shade.draw.connect(_draw_shade)
	add_child(_shade)
	for s: Sprite2D in [_tip, _behind, _lash, _spr, _ahead, _fake]:
		s.centered = false
		add_child(s)
	_behind.z_index = -2
	_ahead.z_index = 2
	_behind.hide()
	_ahead.hide()
	_lash.hide()
	_spr.texture = _vp.get_texture()
	_spr.position = -FOOT
	_tip.region_enabled = true
	_tip.hide()
	_fake.hide()
	_eyes.draw.connect(_draw_eyes)
	add_child(_eyes)

func _layer(s: Shader) -> ColorRect:
	var c := ColorRect.new()
	c.size = SIZE
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var m := ShaderMaterial.new()
	m.shader = s
	if s != LEGS: m.set_shader_parameter("sheet", SHEET)
	if s != CLIMB: m.set_shader_parameter("data", _data_tex)
	c.material = m
	_vp.add_child(c)
	return c

func _data_image() -> Image:
	return Image.create_from_data(SIZE.x, 3, false, Image.FORMAT_RGBAF, _data.to_byte_array())

func _exit_tree() -> void:
	_finish_job()

func body_size() -> Vector2:
	return Vector2(10, 40)

func tall() -> float:
	return 62.0

func outline() -> Rect2:
	if _fake.visible: return Rect2(_wide.x - 1, -_high, _wide.y - _wide.x + 3, _high)      # 变成的那件东西
	if b.mode == "curl": return Rect2(-17, -lerpf(66.0, 38.0, clampf(b.curl_k, 0.0, 1.0)), 34, lerpf(66.0, 38.0, clampf(b.curl_k, 0.0, 1.0)))
	return super()

func jump_delay() -> float:
	return MS

# ---------------------------------------------------------------- 每个物理帧
func tick(dt: float) -> void:
	var f := Engine.get_physics_frames()
	if _tick == f or player == null or player.area == null: return
	_tick = f
	_t += dt
	var at: Vector2 = player.feet() - Vector2(0, 1)      # 最后一行空的
	if not _on or absf(at.x - _was.x) > 40.0 or absf(at.y - _was.y) > 40.0: _jumped(at)
	if state == FREE: _free(dt, at)
	elif state == HIDDEN:
		if b.cord != Vector2.ZERO:                           # 绳子还在晃，绕着的跟着
			_wire(at, dt)
			b.curl(1.0)
		_hidden(dt)
	else: _play_seq(at)
	_was = at
	_pose = ["", 0]
	_nap = false
	_tub_on = _tub != Vector3.ZERO
	_tub = Vector3.ZERO
	_spr.z_index = 4 if state == FREE and b.mode == "ground" and b.cord != Vector2.ZERO and b.brace > 0.3 else 0      # 滑子的轮架在高三层：压到跟前时她画在轮架前头，不被盖成一团
	if not _riding(dt): _show()

## 被拎着、坐在筐里和船上的时候 player 不叫 tick，自己跑
func _physics_process(dt: float) -> void:
	tick(dt)

func _jumped(at: Vector2) -> void:
	if _on and absf(at.y - _was.y) < 6.0 and absf(at.x - _was.x) > 400.0:      # 绕了一整圈
		b.shift(at - _was)
		_curl_at += at - _was
		_feel(at, true)
		return
	_on = true
	_face = 0
	if state != FREE: return
	b.facing = player.facing
	_feel(at, true)
	b.put(at)

## 脚下的地面。走出六格、换了一条路才重新量
func _feel(at: Vector2, now := false) -> void:
	if _tick % 6 == 0 or now or _door != "": _roof = _under_roof()
	var by := "%s%d" % [player.state, player.stood if player.stood >= 0 else player.on_path]
	if not now and by == _seen_by and absf(at.x - _seen_at.x) < 6.0 and absf(at.y - _seen_at.y) < 6.0: return
	_seen_by = by
	_seen_at = at
	b.ground_x = roundi(at.x) - HALF
	if player.state == "ground":
		b.ground = GROUND.line(player.area, at + Vector2(0, 1), player.stood if player.stood >= 0 else player.on_path, HALF)
		_even(b.ground)
		_line = b.ground.duplicate()
		return
	b.ground.resize(HALF * 2 + 1)
	b.ground.fill(INF)
	for i in range(HALF - 52, HALF + 52, 2):
		var best := INF
		var x := b.ground_x + i
		if x >= 0 and x < player.area._columns.size():
			for c: Vector2 in player.area.column(x):
				if c.x < at.y - 6.0 or c.x - 9.0 > best or not player.area.is_open(player.area.floor_paths[int(c.y)]): continue
				best = minf(best, c.x + GROUND.bump(player.area, int(c.y), x))
		best = roundf(best) if best < at.y + 90.0 else INF
		b.ground[i] = best
		b.ground[i + 1] = best
	_even(b.ground)

## 量出来的地里有些假坑、假包：一下子差三格以上、两边一样高、坑不到十四格宽、包不到七格宽的，填平（那是板缝和立着的小东西，不是地）
static func _even(ys: PackedFloat32Array) -> void:
	var i := 1
	while i < ys.size() - 1:
		var on := ys[i - 1]
		if on != INF and ys[i] != INF and absf(ys[i] - on) >= 3.0:
			var way := signf(ys[i] - on)
			for w in range(1, mini(14 if way > 0.0 else 7, ys.size() - i)):
				var g := ys[i + w]
				if g == INF: break
				if (g - on) * way > 2.0: continue
				if absf(g - on) <= 2.0: for k in w: ys[i + k] = on
				break
		i += 1

## 这一带的地顺下来是个什么坡：每列取左右各 8 格的平均，比脚心那列低几格。缩着的身子照它歪，一级一级的台阶不会把帽子扯开。
## 落差超过 10 格的只算 10 格，出了边的照边上那列。台阶上只歪一半
func _slope() -> void:
	_lean_at = b.px
	_lean.fill(0.0)
	_stair = 0
	var c := b.floor_at(b.px)
	if c == INF: return
	var ys := PackedFloat32Array()
	ys.resize(77)
	for way: int in [-1, 1]:
		var last := 0.0
		for i in 39:
			var g := b.floor_at(b.px + i * way)
			if g != INF: last = clampf(g - c, -10.0, 10.0)
			ys[38 + i * way] = last
	var steps := 0
	for i in range(18, 58): if absf(ys[i + 1] - ys[i]) >= 4.0: steps += 1
	var part := 1.0 - 0.25 * mini(steps, 2)
	var sum := 0.0
	for i in 16: sum += ys[i]
	for i in 61:
		sum += ys[i + 16]
		_lean[i] = sum / 17.0 * part
		sum -= ys[i]
	if steps > 1: _stair = int(signf(ys[58] - ys[18]))

## 台阶上撑着的样子有几成：缩到一半撑开；躲的时候马上要变成东西，缩到底之前收回来，接得上变身的第一格
func _propped() -> float:
	if _stair == 0: return 0.0
	return smoothstep(0.35, 0.65, b.curl_k) * (1.0 - smoothstep(0.88, 1.0, b.curl_k) if state != FREE else 1.0)

## 缩在台阶上：身子只歪一半，低的那边两条触手一前一后踩在两级上，膝弯往外鼓，尖儿卷一点搭在台阶面上
func _prop() -> void:
	_props.clear()
	if _lean_at != b.px: _slope()
	var e := _propped()
	if e <= 0.0 or b.roped(b.px) or _tub_on: return
	var left: bool = _stair * b.facing < 0
	var steps := _treads()
	for n in steps.size():
		var i: int = ([4, 0] if left else [5, 2])[n]          # 近处那条踩远一级，远处那条踩近一级
		var l := b.legs[i]
		var at := steps[n]
		var bend := [Vector2(5, -3), Vector2(at.x, -9), Vector2(at.x + 7.0, at.y - 11.0)] if n == 0 else [Vector2(3, -2), Vector2(at.x - 1.0, -4), Vector2(at.x + 3.0, at.y - 8.0)]
		_props[i] = 1.0 + 0.6 * e
		for j in BODY.N:
			var u := j / (BODY.N - 1.0)
			var p: Vector2 = bend[0].bezier_interpolate(bend[1], bend[2], at + Vector2(-1.0, -1.5), minf(u / 0.73, 1.0))
			if u > 0.73:
				var w := (u - 0.73) / 0.27
				p = at + Vector2(-1.0 + 7.0 * sin(w * 1.5), -1.5 + 0.6 * sin(w * 3.1) - 2.6 * w * w * w)
			p.x *= _stair
			p.y -= roundf(_drop_at(roundi(p.x)) * b.curl_e)          # 画的时候每一列会跟着身子歪，先减掉
			l.nodes[j] = l.nodes[j].lerp(Vector2(b.px, b.py) + p, e)
		l.tip = l.nodes[BODY.N - 1]

## 低的那边够得着的台阶面，远的在前，最多两级：离脚底中线几格（面的正中往里一格半）、低几格
func _treads() -> Array[Vector2]:
	var out: Array[Vector2] = []
	var from := 4
	for dx in range(5, 40):
		if absf(b.floor_at(b.px + dx * _stair) - b.floor_at(b.px + (dx - 1) * _stair)) < 3.0: continue
		var y := b.floor_at(b.px + from * _stair) - 1.0 - b.py
		if from >= 5 and dx - 1 >= from and y <= 26.0: out.push_front(Vector2((from + dx - 1) / 2.0 - 1.5, y))
		from = dx
	return out.slice(0, 2)

## 她脚底下画出来的地在哪（世界坐标），影子照它铺。悬空的地方是 INF
func land_y(x: float) -> float:
	var g := b.floor_at(x)
	return g + _spr.global_position.y + FOOT.y - b.py if g != INF else INF      # 踩着的板往下沉了几格也算上

## land_y 这会儿准不准：爬着、被拎着的时候地是旧的
func on_land() -> bool: return b.mode in ["ground", "curl", "air"] and not player.carried and _spr.visible

## 屋顶矮几格、要不要摊平了钻
func _under_roof() -> Vector2:
	_ends = Vector2(-INF, INF)
	var town: Node2D = player.area.town
	if town == null: return Vector2.ZERO
	var feet: Vector2 = player.feet()
	for id: String in town._here:
		var h: Dictionary = town.houses[id]
		if not h.inside and not (town.door and town.door.leaving(id)) or not town.in_rooms(h, feet): continue
		var name_: String = town.real(id)
		if name_ == KILN:
			if not h.inside or town.door and town.door.entering(id): return Vector2.ZERO      # 过门洞是弯着腰，进去了才摊平
			_ends = Vector2(h.spec.rooms[0][0], h.spec.rooms[-1][2])
			return Vector2(0, 1)
		if name_ == "sand_huaishu/yan" and feet.y < float(h.spec.rooms[0][3]) - 40.0: return Vector2(6, 0)      # 瓦匠家楼上顶着街面
		return Vector2(float(LOW.get(name_, 0.0)), 0)
	return Vector2.ZERO

## 摊平了起跳：窑顶只比帽子高七格，画出来最多窜五格。人真跳多高没改
func _under_kiln(at: Vector2) -> Vector2:
	var g := b.floor_at(at.x)
	if b.flat <= 0.0 or g == INF: return at
	var up := maxf(g - 1.0 - at.y, 0.0)
	return Vector2(at.x, at.y + (up - 5.0 * (1.0 - exp(-up / 8.0))) * smoothstep(0.2, 0.7, b.flat))

## 吊桥、木板：每块板这会儿多高。整个人往下沉几格由 hang.gd 加，这里只管别处的板比脚下这块高多少
func _planks(at: Vector2) -> void:
	if _line.size() != b.ground.size(): return
	var all: Array = player.area.hangs.duplicate()
	if player.area.gou and player.area.gou.get("hang"): all.append(player.area.gou.hang)
	for h in all:
		if not is_instance_valid(h): continue
		var x: float = at.x - h.where.x
		for t in h.things:
			if not t.here: continue
			var f: float = t.floor_y(x)
			if f == INF or absf(f - (at.y + 1.0 - h.where.y)) > 4.0: continue
			var mine: int = t.stand(x) - roundi(f)
			for i in range(HALF - 46, HALF + 46, 2):
				var q := b.ground_x + i + 0.5 - float(h.where.x)
				var g: float = t.floor_y(q)
				if g == INF: continue
				var more := float(t.stand(q) - roundi(g) - mine)
				b.ground[i] = _line[i] + more
				b.ground[i + 1] = _line[i + 1] + more
			b.planks()
			return

## 鼓楼到客栈的斜绳：脚下换成绳子画在哪一行，触手就绕上去抓。整个人跟着沉几格由 slider.gd 加，这里只管别处比脚下高多少
func _wire(at: Vector2, dt: float) -> void:
	var was := b.cord != Vector2.ZERO
	b.cord = Vector2.ZERO
	var people: Variant = player.get_parent().get("people")
	var w: Variant = people.law.slider_wire if people and is_instance_valid(people.law) else null
	var hit := 0.0
	if player.state == "ground" and is_instance_valid(w):
		var x: float = at.x - w.base.x
		if x > float(w.rule.from) and x < float(w.rule.to) and absf(w._road(x) - (at.y + 1.0 - w.base.y)) < 6.0:
			b.cord = Vector2(float(w.rule.tie[0]), float(w.rule.tie[1])) + Vector2(w.base.x, w.base.x)
			var mine := roundf(w._sag(x))
			for i in range(HALF - 60, HALF + 61):
				var q := b.ground_x + i + 0.5
				if b.roped(q): b.ground[i] = w._cord_y(q - w.base.x) - mine + w.base.y
			if b.mode == "ground": b.planks()
			if absf(w.at.x - x) < 64.0 or absf(w._bob_v) > 16.0: hit = 1.0      # 滑子压过来，或者绳子正在弹
	b.brace = move_toward(b.brace, hit, dt / (0.18 if hit > b.brace else 0.55)) if b.cord != Vector2.ZERO else 0.0
	if b.cord == Vector2.ZERO and was:
		if player.state == "ground": _feel(at, true)
		else: b.off_rope()

## 筐底、船底、升降台：脚下就一小块平的
func _flat(at: Vector2, half: int) -> void:
	_seen_at = Vector2.INF
	b.ground_x = roundi(at.x) - HALF
	b.ground.resize(HALF * 2 + 1)
	b.ground.fill(INF)
	for i in range(HALF - half, HALF + half + 1): b.ground[i] = roundf(at.y) + 1.0

## 风口：坡顶、桥上。哪一块地图、块里的哪个框。屋里和地底下不用写，自己认
const WINDY := {"sand_yaopo": [Rect2(900, 300, 440, 180)], "sand_zhenxi": [Rect2(1480, 100, 488, 330)], "sand_lg_kou": [Rect2(40, 360, 1580, 90), Rect2(300, 770, 1080, 90)]}

func _how_airy(at: Vector2) -> float:
	var a: Node2D = player.area
	if a.town and a.town.indoors(player.feet()): return 0.0
	var air: Node = a.main.air if a.main else null
	if air and air.under(at - air.home) > 0.5: return 0.0
	for q in a.book.blocks:
		if WINDY.has(q.id) and q.rect.has_point(at):
			for r: Rect2 in WINDY[q.id]: if r.has_point(at - q.rect.position): return 2.0
	return 1.0

## 和草、布同一阵风（touch.gd 的 wind()）
func _gust_at(at: Vector2) -> float:
	var all: Array = player.area.touches
	if all.is_empty(): return 0.0
	var t: Node2D = all[0]
	for q: Node2D in all: if absf(q.position.x - at.x) < absf(t.position.x - at.x) and q.position.x <= at.x: t = q
	return t.wind(at.x - t.position.x)

## 衣摆、小牌子、领子：风吹、走起来往后拖、停下来往前荡。每帧算，0.1 秒才换一次画
func _breeze(dt: float, at: Vector2) -> void:
	if _tick % 6 == 0: _airy = _how_airy(at)
	_airy_now = move_toward(_airy_now, _airy, dt * 2.5)
	var gale := maxf(_airy_now - 1.0, 0.0)
	b.wind = _gust_at(at) * (0.6 * minf(_airy_now, 1.0) + 0.5 * gale) + gale * (0.45 + 0.2 * sin(_t * 9.0))
	var jolt := clampf(b.vel - _vel_was, -60.0, 60.0)
	if absf(b.vel) < absf(_vel_was): b._hem_v -= jolt * 0.24      # 人停了，衣摆还往前荡，来回两下
	_vel_was = b.vel
	for q in b.landed:
		_tag_v += _flick * 7.0
		_flick = -_flick
	_tag_v += ((b.wind * 1.4 - clampf(b.vel * 0.01, -1.2, 1.2) + sin(b.clock * 1.1) * 0.6 - _tag_x) * 170.0 - _tag_v * 2.6) * dt - jolt * 0.2
	_tag_x = clampf(_tag_x + _tag_v * dt, -2.4, 2.4)
	_neck_v += ((b.wind * 1.2 - _neck_x) * 260.0 - _neck_v * 7.0) * dt - jolt * 0.35
	_neck_x = clampf(_neck_x + _neck_v * dt, -1.4, 2.4)

func _free(dt: float, at: Vector2) -> void:
	_breeze(dt, at)
	_inward = move_toward(_inward, clampf(at.x, _ends.x + 23.0, _ends.y - 25.0) - at.x if b.flat > 0.0 and _ends.x + 48.0 < _ends.y else 0.0, 48.0 * dt)
	at.x += _inward
	_working()
	b.facing = player.facing
	_spinning(dt)
	b.grab = Vector2.INF
	b.squat = 0.0
	b.sneak = false
	b.press = false
	b.narrow = minf(_door_wide, clampf(minf(at.x - _ends.x, _ends.y - at.x) / 30.0, 0.5, 1.0))
	b.low = _roof.x
	_ducking()
	_door_t += dt
	if b.flat > 0.0: _door_i = _door_to                       # 摊平着的时候看不见弯腰，先弯好等着
	elif _door_i != _door_to and _door_t >= (0.03 if _door_to > _door_i else 0.045):      # 弯下去两帧一格，直起来三帧一格
		_door_i += signi(_door_to - _door_i)
		_door_t = 0.0
	if player.carried or player.state != "ground":
		_door_i = 0
		_haul_k = 0.0
		_up_k = 0.0
		_push_k = 0.0
		_stuck_i = -9
		_stuck_dx = 0.0
		_toss_k = 0.0
		_lit_i = -1
		_lit_t = 0.0
		_lit_out = 0.0
		if player.carried:
			_shy = -1.0
			_peek = -1.0
		_tend_off()
		b.aft = 0.0
		_path.clear()
	if not player.carried: b.tuck = -float(SQUASH[_door_i])
	if _roof.y > 0.0 and not player.carried and player.state != "climb": b.flat = minf(maxf(b.flat, 0.55) + dt / 0.3, 1.0)      # 弯到底 ↔ 摊平：中间过两格半摊的
	else: b.flat = b.flat - dt / 0.22 if b.flat > 0.55 else 0.0
	if b.flat > 0.0 and not player.carried: b.tuck = 0.0
	if player.carried or player.state == "climb": b.off_rope()
	_look_up(dt, at)
	_handling(dt)
	_suck = _suck + dt if _sucked and player.state == "ground" and not player.carried else 0.0
	_sucked = false
	if player.carried:
		_carried(dt, at)
		return
	if b.mode == "curl": b.curl_end()
	_ck = 0.0
	var m: String = player.motion()
	if player.state == "climb":
		_shying(dt, false)
		_lit_ask = false
		if player.ladder.get("kind", "") == "lift":
			b.shift(Vector2(0, at.y - _was.y) if _was != Vector2.INF else Vector2.ZERO)
			_flat(at, 24)
			b.walk(dt, at, 0.0, 0, false)
			return
		_rungs()
		b.climb(dt, at)
		return
	_feel(at)
	if player.state == "ground": _planks(at)
	_wire(at, dt)
	_reaching(dt, at)
	at.x -= _halting(dt)
	at.x = _back_off(dt, at.x)                               # 先让开，后面的触手才从让开以后的身子上长出来
	at = _hauling(dt, at)
	_work = ""
	at = _upping(dt, at)
	at = _pushing(dt, at)
	at = _stucking(dt, at)
	at = _twisting(at)
	at = _tossing(dt, at)
	_tending(dt, at)
	_ear = Vector2.INF
	_lighting(dt)
	if player.state == "ground" and _door_i == 0 and b.flat <= 0.0:      # 触手的根跟着画出来的那一格走：垫着半蹲，就别先落到底
		if _own_low() and b.tuck <= 0.0: b.tuck = -_hem_of(_mids[0])
		if _lift >= 0 or _cup_i >= 6: b.tuck = maxf(b.tuck, _tuck_was - 3.0)
		if _open_k > 0.0 and _tend == "" and _mids.is_empty() and b.tuck <= 0.0: b.tuck = -4.0 if _opening().y == 10.0 else -float(HEM_LOW[int(_opening().x)]) if _opening().y == 17.0 and _opening() != GRAB else 0.0        # 大衣还没合上，先别蹲
	_tuck_was = b.tuck
	if b.mode == "climb":
		_ladder_x = INF
		b.let_go(at.y <= _top + 3.0)
		if _kind == "底" and at.y <= _top + 3.0: _kind = "顶"
	if b.mode == "hang": b.land(0.0)
	if m in ["jump", "fall"]:
		_air_t += dt
		if m == "jump" or _air_t >= AIR_MIN or b.mode == "air":
			_vy = player.velocity.y
			b.fly(dt, _under_kiln(at), _vy)
			return
	else: _air_t = 0.0
	if b.mode == "air":
		b.pos = at
		b.land(maxf(_vy, 0.0))
		var hard := clampf(_vy / 420.0, 0.0, 1.0)
		for l in b.legs: if l.i % 2 == 0: touched.emit(l.goal if l.st != BODY.GRIP else l.tip, "land", hard)
	if m == "crouch":
		b.crouch(dt, at, player.velocity.x, player.duck and player.frozen)
	else:
		_pressing(dt, at)
		var step: int = player.axis() if player.axis() != 0 else player.auto
		if (_kind == "顶" or not _mids.is_empty() and _mids[0] == Vector2(0, 28)) and absf(b.pos.x - at.x) < 24.0: b._off_x = (b.pos.x - at.x) * exp(dt * 14.0)      # 爬到顶，手还撑在地沿上：身子先别往前挪，不然手掌在地上蹭
		b.walk(dt, at, player.velocity.x + _yield_v, step if step != 0 else int(signf(_yield_v)), player.held("run"))
		if not _path.is_empty(): b.legs[5].shown = _path.duplicate()
		if _push_k > 0.0: b.legs[2].shown = _far_path.duplicate()
	for p in b.landed: touched.emit(p + Vector2(0, 1), "step" if m != "stop" else "slide", clampf(absf(player.velocity.x) / 225.0, 0.0, 1.0))

## 换了边就开始转。转到一半又按回来：正脸接着转回去，不从头来
func _spinning(dt: float) -> void:
	_spun_now = false
	if _face == 0 or player.carried or player.state == "climb" or BALL.get_width() < MIMIC.CW * 3 or SHEET.get_height() < 1900:      # 最后一条：新图还没导入，转身那几格是空的，照旧一下翻过去
		_face = player.facing
		_spin = -1.0
	elif player.facing != _face:
		_face = player.facing
		_spin = SPIN * 0.5 if _spin >= 0.0 and _spin < SPIN * 0.5 else 0.0
		var calm := 1.0 - clampf(absf(player.velocity.x) / 150.0, 0.0, 0.7)
		b._hem_v -= _face * 30.0 * calm                       # 衣摆、帽子、牌子都落在后头，转过去了才跟上来
		b._hatx_v -= _face * 16.0 * calm
		_tag_v -= _face * 30.0
	elif _spin >= 0.0:
		_spin += dt
		if _spin >= SPIN - 0.001: _spin = -1.0

## 转身的时候画朝哪边：[朝哪边, 贴图往右几格, 翻不翻, 第几格]
func _spun(kind: String) -> Array:
	_spun_now = true
	var late := _spin >= SPIN * 0.5 - 0.001
	var way := _face if late else -_face
	return [way, 51.0 if way < 0 else 54.0, int(way < 0), SPIN_CELLS[kind] + Vector2(float(late), 0.0)]

## 被别人带着走：carry_fn 里叫了哪个姿势就演哪个；什么都没叫的是被飞碟吸着
func _carried(dt: float, at: Vector2) -> void:
	var v := (at - _was) / dt if absf(at.x - _was.x) < 40.0 and absf(at.y - _was.y) < 40.0 else Vector2.ZERO
	var how: String = _pose[0]
	if how != "curl" and b.mode == "curl":
		b.curl_end()
		_ck = 0.0
	if _ask in ["tumble", "wash"]:                                      # 被吹落地：图放着的时候，底下先站好等着接
		_feel(at)
		if b.mode != "ground":
			b.pos = at
			b.land(0.0)
		b.walk(dt, at, 0.0, 0, false)
		return
	if how == "" or GRIP.has(how):                           # 吸在光里、被吹着走 / 被警察提着后领
		_feel(at)
		_scruff = how != ""
		b.hang(dt, at, 3.0 if _scruff else 6.0)
		return
	if how in ["jump_rise", "jump_fall"]:
		_feel(at)
		b.fly(dt, at, v.y)
		_vy = v.y
		return
	b.shift(at - _was if v != Vector2.ZERO else Vector2.ZERO)      # 筐动她不动：触手跟着筐走
	_flat(at, 15)
	b.narrow = 0.55
	if b.mode in ["air", "climb", "hang"]:
		b.pos = at
		b.land(maxf(_vy, 0.0) if b.mode == "air" else 0.0)
	if how == "curl":
		if b.mode != "curl": b.curl_begin()
		_ck = move_toward(_ck, 0.31 if _tub != Vector3.ZERO else 1.0 if _nap else clampf(_low, 0.0, 0.7), dt / 0.45)      # 眼睛一直睁着往外看，不缩到底；盆沿高，脸得露在沿上头
		b.curl(_ck)
		b.clock += dt
		if _tub != Vector3.ZERO: b.drape(_tub.x, _tub.y, _tub.z, smoothstep(0.08, 0.3, _ck))
	elif how == "jump_crouch": b.crouch(dt, at, 0.0, true)
	else: b.walk(dt, at, 0.0, 0, false)

## 推门：触手尖搭在真门框上（洞两边各有三格宽的框）。人还在往门口正中挪、腰在往下弯，尖一直搭着，跟着脸往下滑一点，不挡脸；
## 弯到卷成圆卷才松开。门洞在哪问 door.gd，问不到就照老样子搭在身前
func _pressing(dt: float, at: Vector2) -> void:
	_door_was += dt
	b.press = _door in ["touch", "fold"] and _door_was < 0.4 and _door_i < 5 and not b.sneak
	if not b.press: return
	var g := at + Vector2(player.facing * 13.0, -float(PRESS[_door_i]))
	var d: Node2D = player.area.town.door if player.area.town else null
	if d and not d.act.is_empty():
		var q: Rect2 = d.act.way.hole
		g.x = q.end.x + 1.0 if player.facing > 0 else q.position.x - 2.0
	b.grab = g.lerp(at + Vector2(player.facing * 17.0, -5.0), smoothstep(0.24, 0.4, _door_was))      # 门开了，顺着放下来

# ---------------------------------------------------------------- 梯子每一档在哪
func _rungs() -> void:
	var l: Dictionary = player.ladder
	var x: float = player.area.ladder_x(l, clampf(player.position.y, l.top.y, l.bottom.y))
	_top = l.top.y
	b.lx = x
	if _ladder_x == l.top.x and b.rungs.size() > 0:
		return
	_ladder_x = l.top.x
	b.rungs = PackedFloat32Array()
	b.half = 5.2
	if str(l.get("a", "")).ends_with("脚蹬口"):               # 一根独柱子，两边钉着脚蹬：触手缠柱子，手抓脚蹬
		b.half = 0.0
		for y: int in PEGS: b.rungs.append(float(y))
		return
	if str(l.get("a", "")).ends_with("缝口"):                 # 一根粗藤：也是缠着正中，手抓藤上的疙瘩
		b.half = 0.0
		for y: int in VINE: b.rungs.append(float(y))
		return
	var all: Array = player.area.hangs.duplicate()
	if player.area.gou and player.area.gou.get("hang"): all.append(player.area.gou.hang)
	var wide := 0.0
	for h in all:                                            # 会晃的梯子写着每一档在哪。一条梯子由两件接起来的（短井），两件的档都要
		if not is_instance_valid(h): continue
		for t in h.things:
			if not t.d.has("rungs"): continue
			var y0 := maxf(float(t.d.y0) + h.where.y, l.top.y)
			var y1 := minf(float(t.d.y1) + h.where.y, l.bottom.y)
			var y := (y0 + y1) / 2.0
			if y1 <= y0 or absf(player.area.ladder_x(l, y) - h.where.x - t.mid(y - h.where.y)) >= 7.0: continue
			for g: Dictionary in t.d.rungs:
				b.rungs.append(float(g.y) + h.where.y)
				wide += float(g.cell[2])
	if b.rungs.size() > 0:
		b.rungs.sort()
		b.half = clampf(wide / b.rungs.size() / 2.0 - 2.0, 4.0, 9.0)
		return
	var n := maxi(roundi((l.bottom.y - l.top.y) / 8.5), 2)      # 画死在墙上的：匀着分
	for i in n: b.rungs.append(roundf(l.top.y + (i + 0.5) * (l.bottom.y - l.top.y) / n))

# ---------------------------------------------------------------- 别人叫的姿势
func _play(anim: String, i: int) -> void:
	_pose = [anim, i]
	_low = 0.62

## 坐在盆里：两条触手搭到沿外头，一条拖在水里。wide = 沿离正中多远，rim、water = 沿和水面比脚底高几格。每帧叫
func drape(wide: float, rim: float, water: float) -> void:
	_tub = Vector3(wide, rim, water)

## 抬头看高处的一点（世界坐标）。每帧叫，不叫了头自己放下来。背对着、在走、在爬的时候不理
func gaze(at: Vector2) -> void:
	_gaze = at
	_gaze_t = 0.15

func _look_up(dt: float, at: Vector2) -> void:
	_gaze_t -= dt
	var see: bool = _gaze_t > 0.0 and not player.carried and player.state == "ground" and not player.duck and b.flat < 0.02 and absf(b.vel) < 8.0
	if see: see = _gaze.y < at.y - 60.0 and ((_gaze.x - at.x) * player.facing > 0.0 or absf(_gaze.x - at.x) < 24.0)
	_up = move_toward(_up, 2.0 if see else 0.0, dt / 0.12)

## 伸手拿：近处一条触手从大衣底下贴着地摸过去。at = 要摸的那一点（离她脚底 40 格以内才够得着）；sec = 拿多久，0 = 一直摸着，等 reach(Vector2.INF) 才收回来
func reach(at: Vector2, sec := 0.0) -> void:
	if at == Vector2.INF:
		if _take != Vector2.INF and _take_back < 0.0: _take_back = 0.0
		return
	_take = at
	_take_t = 0.0
	_take_sec = sec
	_take_back = -1.0

func _reaching(dt: float, at: Vector2) -> void:
	if _take == Vector2.INF: return
	if player.state != "ground" or absf(player.velocity.x) > 40.0:
		_take = Vector2.INF
		return
	_take_t += dt
	var f := 1.0 if _take.x >= at.x else -1.0
	var goal := _take
	var near := Vector2(goal.x - f * 9.0, at.y - 1.0)
	var p := (at + Vector2(f * 11.0, -1.0)).lerp(near, smoothstep(0.0, 0.3, _take_t)).lerp(goal, smoothstep(0.3, 0.55, _take_t))
	var u := _take_t - 0.55
	if u > 0.0:                                              # 在里头翻，隔两秒缩回来一点，怕被看见
		var c := fmod(u, 2.4)
		p += Vector2(sin(u * 6.0) * 2.5 * f, 2.0 - 2.0 * cos(u * 4.7)) - Vector2(f * 7.0, -4.0) * smoothstep(1.8, 1.95, c) * (1.0 - smoothstep(2.15, 2.4, c))
		if _take_sec > 0.0 and u > _take_sec and _take_back < 0.0: _take_back = 0.0
	if _take_back >= 0.0:
		_take_back += dt
		p = p.lerp(at + Vector2(f * 6.0, -9.0), smoothstep(0.0, 0.28, _take_back))
		if _take_back >= 0.3:
			_take = Vector2.INF
			return
	var r := b.root_of(b.legs[5])
	b.grab = r + (p - r).limit_length(BODY.STRETCH - 1.0)
	b.sneak = true

## 往后仰着拽一样沉的东西，每个物理帧叫一次，不叫就收。at = 触手抓着的那一点（离她脚底中线 15～40 格），pull = 使几成劲 0～1。
## 触手 0.5 秒摸到。站在地上、facing 朝着东西。high = 头顶上有多高，不到 46 就蹲着拽，帽顶不过 36；不叫了先松手，再直起腰
func hauling(at: Vector2, pull: float, high := 99.0) -> void:
	_haul_ask = true
	_haul_low = high < 46.0
	if _haul_low: ducking(high)
	_haul = Vector3(at.x, at.y, clampf(pull, 0.0, 1.0))

## 扶着转盘上的泥坯，每个物理帧叫一次，不叫就收：两只手搭在盘沿上护着，一条触手立起来贴着泥。at = 触手尖贴着的那一点，
## push = 往哪边使劲：1 往前推　-1 往回拢　0 只搭着
func cupping(at: Vector2, push := 0) -> void:
	hauling(at, 0.0)
	_clay_ask = 1 if push == 0 else 2 if push > 0 else 3

## 端着一碗热面，每个物理帧叫一次，不叫手就放下。碗不在图里：碗底正中问 bowl_at()，碗口往前歪几格问 bowl_tip()。how 是哪一段，t 是这一段放到第几秒：
## hold 端着（站、走、跳、弯腰进门、爬梯子自己分）　spill 洒了一下，0.45 秒　down 放到脚边 / up 端起来，都是 0.5 秒
## give 递出去，0.1 秒送到头，一直停着　take 把手收回来，0.2 秒，放完就别再叫了
func carrying(how := "hold", t := 0.0) -> void:
	_cup = how
	_cup_t = t
	_cup_ask = true

## 碗底正中那一格在哪（世界坐标，那一格的左上角），没端着是 INF。画的时候在 _process 里拿，才跟得上这一帧
func bowl_at() -> Vector2:
	if _cup_i >= 0 and _ride == "sack" and _spr.visible and _ride_book.first.has("sack_bowl"): return _spr.to_global(Vector2(54.0, 98.0 - roundf(_sack.x * 10.0)))
	if _cup_i >= 0 and _ride == "sit" and _spr.visible and _ride_book.first.has("sit_bowl"):
		var q: Array = _ride_book.sit_bowl_at[_rx]
		return _spr.to_global(Vector2(q[0], q[1] + _rim_at(int(q[0]), clampi(roundi(_rim * 4.0), -31, 31))))      # 碗搁在沿上，沿歪它也跟着
	if _cup_i < 0 or _ride != "" or not _spr.visible or b.mode in ["curl", "hang"]: return Vector2.INF
	var c: Vector2 = BOWL[_cup_i] if _flinch < 0 else FLINCH[_flinch]
	if _spun_now and _spin >= 0.0: c = SPIN_BOWL if _cup_i < 6 else SPIN_BOWL + Vector2(0, [7, 16, 18][_cup_i - 6])      # 转身：碗收到身前，跟着手换到那一边
	if b.mode == "climb": c = Vector2(18, 43 + roundf(b.bob + b.breath))
	return _cell_to(c)

func bowl_tip() -> float: return (BOWL_TIP.get(_cup_i, 0.0) if _flinch < 0 else -2.0) * b.facing

## 仰着头，举手挥两下，叫一次，1 秒。走开、跳起来就算了；手里端着碗不理
func wave_up() -> void:
	_wave = 0.0

## 站着拧大秤的水嘴，每个物理帧叫一次，不叫就收手。t = 第几秒。她站在方头杆后头 17 格，脸朝着它，杆顶离脚底 19 格。
## slip 拧不动，1.15 秒：0.1 握住，0.4 手打滑（杆弹回来），往后一趔趄，0.75 起看自己的手。turn 拧得动，0.8 秒：0.1 把手按上去，0.2～0.5 转过去，0.6 松手
func twisting(how: String, t: float) -> void:
	_twist = how
	_twist_t = t

## 近处那只手这会儿在哪（世界坐标），没在拧是 INF
func twist_hand() -> Vector2:
	return _cell_to(TWIST[_twist_i]) if _twist_i >= 0 and _spr.visible else Vector2.INF

## 站着把大衣往两边拉开，每个物理帧叫一次，不叫就合上。look_at：-1 低头看左边那片，1 看右边那片，0 正中（照屏幕上的左右），2 闭着眼摇头（装不下了）
func show_coat(look_at := 0) -> void:
	_open_ask = true
	_open_side = look_at

func coat_open() -> float: return _open_k

## 全开的时候，左右两片里子能挂东西的框（世界坐标，屏幕上左边的在前），各 24×26。全开以后框不动，动的是头和衣摆
func coat_boxes() -> Array[Rect2]:
	var out: Array[Rect2] = []
	for i in 2:
		var q: Rect2 = LINING[i if b.facing > 0 else 1 - i]
		var a := _cell_to(q.position + Vector2(0.0 if b.facing > 0 else q.size.x - 1.0, 0.0))
		out.append(Rect2(a, q.size))
	return out

## 站着闭上眼摇摇头，叫一次，半秒多。走开就算了
func shake_head() -> void:
	_no = 0.0

## 团着睡：缩到底，两只手把帽子拉下来盖住眼睛，半秒，然后只剩身子慢慢起伏。每个物理帧叫一次，和 _play("curl", 0) 一样用
func asleep() -> void:
	_play("curl", 0)
	_nap = true

## hero.png 一格里（不算上头空的四行）的第几列、第几行，在世界的哪儿
func _cell_to(c: Vector2) -> Vector2:
	var way: int = _spun("站")[0] if _spun_now and _spin >= 0.0 else b.facing
	return _spr.to_global(Vector2(FOOT.x + (c.x - 38.0) * way, 34.0 + c.y))

## 拧到哪一格；打滑那下整个人往后让 5 格，触手自己跟上，看着手的时候再挪回来
func _twisting(at: Vector2) -> Vector2:
	var t := _twist_t
	if _twist != "" and b.flat <= 0.02 and not player.carried and player.state == "ground" and absf(player.velocity.x) < 40.0:
		if _twist == "slip":
			_twist_i = int(t / 0.1) if t < 0.5 else 5 if t < 0.65 else 6 if t < 0.75 else 7 if t < 0.95 else 8
			at.x -= roundf(5.0 * smoothstep(0.4, 0.55, t) * (1.0 - smoothstep(0.75, 1.1, t))) * player.facing
		else: _twist_i = 0 if t < 0.1 else 1 if t < 0.2 else 9 if t < 0.3 else 10 if t < 0.4 else 11 if t < 0.6 else 12
	_twist = ""
	return at

func _handling(dt: float) -> void:
	var still: bool = b.flat <= 0.02 and not player.carried and player.state == "ground"
	var going: bool = absf(player.velocity.x) > 40.0
	_twist_i = -1
	_cup_i = -1
	_flinch = -1
	if _cup_ask and b.flat <= 0.02:
		var t := _cup_t
		if _cup == "up": t = 0.4999 - t
		match _cup:
			"spill": _cup_i = 3 if t < 0.1 else 4 if t < 0.3 else 5
			"down", "up": _cup_i = 6 if t < 0.1 else 7 if t < 0.2 else 8 if t < 0.35 else 9
			"give": _cup_i = 10 if t < 0.1 else 11
			"take": _cup_i = 11 if t < 0.1 else 10
			_: _cup_i = 6 if _door_i == 1 else 7 if _door_i in [2, 3] else 8 if _door_i > 3 else clampi(roundi(b.bob) + 1, 0, 2) if absf(b.vel) > 8.0 or b.mode == "air" else [0, 0, 1, 2, 2, 1][int(_t / 0.25) % 6]
		if _door_i > 0 and _cup in ["spill", "down", "up"]: _cup_i = maxi(_cup_i if _cup != "spill" else 0, 6 if _door_i == 1 else 7 if _door_i < 4 else 8)      # 顶矮的地方洒了、放下碗，也不许站直
		if _door_i > 0 and _cup == "spill" and t < 0.3: _flinch = _cup_i - 6
		if still and _door_i == 0 and _cup_i in [6, 7, 8, 9]: b.tuck = -float([1, 4, 8, 8][_cup_i - 6])
	_cup_ask = false
	if _wave >= 0.0:
		_wave += dt
		if _wave >= 1.0 or going or not still or _cup_i >= 0 or _door_i > 0: _wave = -1.0
	if _tend != "": _open_ask = _open_k > 0.0 and (_tend == "throw" or _tend == "loath" and _tend_t < 0.8)      # 开着就先别合，舍不得了才合上抱住
	if _tend != "": _open_side = player.facing
	if _open_ask and _tend == "" and _cup_i < 0:             # 她拉开大衣了：手里那样已经收好，不浮在大衣前头
		_pay = -1.0
		_snatch = -1.0
	if _open_ask and _open_k <= 0.0: _open_from = COAT_IN.get(_kind, [Vector2(0, 11)]) + [GRAB, Vector2(1, 11), Vector2(2, 11)]
	_open_up = _open_ask
	_open_k = move_toward(_open_k, float(_open_ask), dt / (0.25 if _open_ask else 0.18))
	if going or not still or _cup_i >= 0 or _wave >= 0.0 or _door_i > 0: _open_k = 0.0
	_open_ask = false
	if _no >= 0.0 and _open_k <= 0.0:                        # 大衣还在合，等合上了再摇
		_no += dt
		if _no >= 0.56: _no = -1.0
	if going or not still or _cup_i >= 0 or _wave >= 0.0 or _door_i > 0: _no = -1.0
	_nap_t = _nap_t + dt if _nap and b.mode == "curl" and b.curl_k >= 0.97 else 0.0

## 大衣拉到一半，这会儿是哪一格。合上还是原来那三格
func _opening() -> Vector2:
	if not _open_up: return Vector2(int(_open_k * 3.0), 11)
	return _open_from[mini(int(_open_k * _open_from.size() + 0.001), _open_from.size() - 1)]

func _show_handling(x: float, left: int) -> void:
	var cell := Vector2(_cup_i, 10) if _flinch < 0 else Vector2(8 + _flinch, 17)
	if _cup_i < 0 and _wave >= 0.0: cell.x = 12 if _wave < 0.1 or _wave >= 0.9 else 13 + int((_wave - 0.1) / 0.2) % 2
	elif _cup_i < 0 and _open_k <= 0.0: cell = Vector2(5 + int(_no / 0.14) % 2, 12)
	elif _cup_i < 0 and _open_k < 1.0: cell = _opening()
	elif _cup_i < 0:                                         # 全开：身子一格，头另一格盖在上头
		var beat := int(_t / 0.35) % 4
		cell = Vector2(3 + beat, 11)
		var way := _open_side * b.facing
		var head := 0 if way == 0 else 1 if way == -1 else 2 if way == 1 else 3 + int(_t / 0.14) % 2
		_put(_front, {"place": Vector3(x, 30.0 + float(beat > 1), left), "cell": Vector2(head, 12), "bend": 0.0, "sway": 0.0, "push": Vector2.ZERO, "puff": 0.0, "lean": 0.0, "sit": 0.0, "hat": Vector2.ZERO})
	if _spin >= 0.0 and (_cup_i >= 0 and _cup_i <= 2 or _low_cup()) and _flinch < 0:
		var q := _spun("碗")
		if _cup_i > 2: q[3] = Vector2(1 + _cup_i, 15)           # 弯着腰端着碗：只有正脸一格
		_show_still(_shy_cell(q[3]) if _cup_i > 2 else q[3], Vector3(q[1], 30.0, q[2]), b.hem_x * q[0])
		return
	var hem := b.hem_x * b.facing if cell.y == 10 and cell.x < 6 else 0.0
	if cell.y == 10 and cell.x < 3 and _head_row() > 0: cell = Vector2(cell.x + [0, 12, 6][_head_row() - 18], 21)
	if _rest_cell.x >= 0.0 and cell.y == 10.0 and cell.x < 3.0: cell = _rest_cell
	if SHEET.get_height() >= 2128: cell = _shy_cell(cell)      # 端着、放下、洒到一半，被照到都要缩头
	_show_still(cell, Vector3(x, 30.0, left), hem)

## 在矮门洞里弯着腰端着碗，没在放下、没在洒
func _low_cup() -> bool:
	return _door_i > 0 and _cup_i >= 6 and _cup_i <= 8 and not _cup in ["spill", "down", "up"]

## 站着被飞碟的灯照着，每个物理帧叫一次，不叫就收：眼睛一睁、两只手抓住帽檐，把帽子拽下来往上瞄，缩着发抖；灯走了掀起帽檐斜眼看一下。
## 走动、跳、手里有事的时候不演
func in_light() -> void:
	_lit_ask = true

## 飞碟在哪儿（世界坐标的 x），跟 in_light 一起叫。不叫也行，就当它在背后
func in_light_from(x: float) -> void:
	_lit_x = x

func _shying(dt: float, free: bool) -> void:
	var able: bool = SHEET.get_height() >= 1900 and state == FREE and not player.carried and b.mode in ["ground", "air", "climb"] and b.flat <= 0.02
	if _lit_ask and able and not free:
		_shy = maxf(_shy, 0.0) + dt
		_shy_out = 0.0
		_peek = -1.0
	elif _shy >= 0.0:
		_shy += dt
		_shy_out += dt
		if not able or free and _lit_ask: _shy = -1.0
		elif _shy_out >= 0.1 and _shy >= 0.2:                 # 光边上一进一出，别一闪一闪的
			_shy = -1.0
			if b.mode != "climb" and _door_i == 0 and (_lit_x == INF or signf(_lit_x - b.pos.x) != float(b.facing)): _peek = 0.0      # 它在前头就不用回头了
			_lit_x = INF
	elif _peek >= 0.0:
		_peek += dt
		if _peek >= PEEK - 0.001 or not able or _spin >= 0.0: _peek = -1.0

## 第 25 行每一格是照谁画的，和 busy_sim.py 的 FEAR 一样
const FEAR: Array[Vector2] = [Vector2(2, 17), Vector2(6, 17), Vector2(12, 24), Vector2(13, 24), Vector2(14, 24), Vector2(6, 10), Vector2(7, 10), Vector2(8, 10),
	Vector2(10, 7), Vector2(11, 7), Vector2(12, 7), Vector2(13, 7), Vector2(7, 15), Vector2(8, 15), Vector2(9, 15)]
const SPILT: Array[Vector2] = [Vector2(3, 10), Vector2(4, 10), Vector2(5, 10), Vector2(8, 17), Vector2(9, 17), Vector2(10, 17)]      # 碗洒到一半，在第 27 行 8～13

## 手里有事的时候被照到：腾得出一只手的按帽子，腾不出的只缩头（hero.png 第 22～24 行，照 busy_sim.py）。没这一格就照旧
func _shy_cell(c: Vector2) -> Vector2:
	if _shy < 0.0: return c
	if SHEET.get_height() >= 2128 and FEAR.has(c): return Vector2(FEAR.find(c), 25)
	if SHEET.get_height() >= 2128 and SPILT.has(c): return Vector2(SPILT.find(c) + 8, 27)
	if c.y == 7.0 and c.x < 6.0: return Vector2(c.x + 8.0, 14)      # 弯着腰过矮门：手本来就按着帽子，只缩头
	if _shy < 0.1 or _shy_out > 0.0:                         # 头先缩，手后到；放下来也先松手
		if c.y == 6.0 and c.x >= 3.0 and c.x < 8.0: return Vector2(c.x - 3.0, 24)
		if c.y == 9.0 and c.x < 4.0: return Vector2(c.x + 5.0, 24)
		if c.y == 14.0 and c.x >= 2.0 and c.x < 5.0: return Vector2(c.x + 7.0, 24)
		if c.y == 14.0: return c
	match int(c.y):
		6: if c.x >= 3.0 and c.x <= 10.0: return Vector2(c.x - 3.0, 22)
		8: if c.x < 4.0: return Vector2(c.x + 8.0, 23)
		9: if c.x < 4.0: return Vector2(c.x + 8.0, 22)
		10: if c.x == 10.0 or c.x == 11.0: return Vector2(c.x - 4.0, 23)
		14: if c.x >= 2.0 and c.x <= 7.0: return Vector2(c.x - 2.0, 23)
	return c

## 弯着腰走着被照到，吓得停半拍：画出来的她在原地顿 0.12 秒，再赶上来，最多落后 6 格。player.position 照走
var _halt := 0.0
func _halting(dt: float) -> float:
	if _door_i > 0 and _shy >= 0.0 and _shy < 0.12 and player.state == "ground": _halt = clampf(_halt + player.velocity.x * dt, -6.0, 6.0)
	else: _halt = move_toward(_halt, 0.0, 30.0 * dt) if player.state == "ground" else 0.0
	return roundf(_halt)

## 换头：缩着在第几行，回头的正脸、往后看在第几行；没这回事就是 0
func _head_row() -> int:
	if _shy >= 0.0: return 18
	if _rest_head > 0: return _rest_head
	if _peek >= 0.0: return 19 if _peek < 0.1 or _peek >= PEEK - 0.1 else 20
	return 0

func _lighting(dt: float) -> void:
	var free: bool = player.state == "ground" and not player.carried and absf(player.velocity.x) <= 40.0 and b.flat <= 0.02 and _door_i == 0 and _cup_i < 0 \
			and _path.is_empty() and _take == Vector2.INF and _tend_cell.x < 0.0 and _open_k <= 0.0 and _suck <= 0.0 and _wave < 0.0 and not player.duck
	var soft: bool = SHEET.get_height() >= 2128
	if soft and _lit_ask and free and _lull == "松" and _rest_t < 0.45: _lit_t = 0.6      # 帽子还拽着呢，灯又回来了：接着缩，不用再吓一跳
	_shying(dt, free)
	if _lit_ask and free:
		if _lit_t <= 0.0: b._hat_v -= 26.0
		_lit_t += dt
		_lull = ""
		_lit_out = 0.5 if _lit_t > 0.3 else 0.0
	else:
		if soft and _lit_out > 0.0 and free and player.axis() == 0 and not b.roped(b.pos.x):      # 绳子上、正要走的，照旧只瞟一眼
			_lit_out = 0.0
			_rest_go("松")
		_lit_out = maxf(_lit_out - dt, 0.0) if free else 0.0
		if not _lit_ask: _lit_t = 0.0
	_lit_i = -1
	if free and _lit_ask: _lit_i = 0 if _lit_t < 0.15 else 1 if _lit_t < 0.6 else 1 + int(_lit_t / MS) % 2
	elif _lit_out > 0.0: _lit_i = 3
	_lit_ask = false
	if _lit_i >= 0:
		b.tuck = -float([1, 5, 6, 2][_lit_i])
		if _lit_i < 3: b.narrow = minf(b.narrow, 0.6)         # 触手也往里收
	_resting(dt, (free or _lull == "烤" and player.state == "ground" and not player.duck and _door_i == 0 and _cup_i < 0 and _take == Vector2.INF and _open_k <= 0.0) and _lit_i < 0 and _shy < 0.0, soft)

## 累和怕。站久了：回头看一眼、叉着腰换个撑法，轮着来；跑久了停下来喘两口，跑得更久摘帽子扇一扇；端碗、推东西久了，松开一只手甩一甩；
## 飞碟走了：肩膀先松，帽子扶正，再看一眼天。都隔很久才来一次，一按键就断。只换画，不耽误任何事。
## 每一行：到第几秒、哪一格（hero.png）、下摆低几格。x = -1 是照平时站着画，第三个数换成：19 正脸、20 往后看、0 照常
const LULL := {
	"看": [[0.3, Vector2(-1, 0), 19], [1.3, Vector2(-1, 0), 20], [1.6, Vector2(-1, 0), 19], [2.1, Vector2(-1, 0), 0], [2.22, Vector2(2, 27), 0], [3.2, Vector2(3, 27), 0], [3.32, Vector2(2, 27), 0]],
	"水": [[0.15, Vector2(4, 27), 1], [1.9, Vector2(5, 27), 3], [2.1, Vector2(4, 27), 1]],
	"货": [[0.7, Vector2(6, 27), 1], [2.3, Vector2(7, 27), 1], [2.6, Vector2(6, 27), 1]],
	"烤": [[3.0, Vector2(-1, 0), 0]],
	"歪": [[0.8, Vector2(0, 26), 1], [1.6, Vector2(1, 26), 2], [2.4, Vector2(0, 26), 1], [3.2, Vector2(1, 26), 2], [4.0, Vector2(0, 26), 1], [4.8, Vector2(1, 26), 2], [5.4, Vector2(0, 26), 1]],
	"喘": [[0.1, Vector2(2, 17), 4], [0.5, Vector2(2, 26), 4], [0.85, Vector2(3, 26), 1], [1.25, Vector2(2, 26), 4], [1.6, Vector2(3, 26), 1], [2.05, Vector2(2, 26), 4], [2.4, Vector2(3, 26), 1], [2.5, Vector2(1, 17), 1]],
	"扇": [[0.1, Vector2(2, 17), 4], [0.5, Vector2(2, 26), 4], [0.85, Vector2(3, 26), 1], [0.95, Vector2(5, 17), 2], [1.05, Vector2(7, 26), 1], [1.2, Vector2(8, 26), 0], [1.35, Vector2(4, 26), 1], [1.5, Vector2(5, 26), 1], [1.65, Vector2(4, 26), 1], [1.8, Vector2(5, 26), 1],
		[1.95, Vector2(4, 26), 1], [2.1, Vector2(5, 26), 1], [2.3, Vector2(4, 26), 1], [2.5, Vector2(7, 26), 1], [2.75, Vector2(8, 26), 0], [2.85, Vector2(5, 17), 2]],
	"松": [[0.45, Vector2(6, 26), 3], [0.55, Vector2(0, 17), 1], [0.9, Vector2(7, 26), 1], [1.2, Vector2(8, 26), 0], [1.32, Vector2(0, 27), 0], [2.1, Vector2(1, 27), 0], [2.22, Vector2(0, 27), 0], [2.32, Vector2(8, 26), 0], [2.42, Vector2(5, 17), 2]],
	"碗近": [[0.12, Vector2(9, 26), 0], [0.24, Vector2(10, 26), 0], [0.36, Vector2(9, 26), 0], [0.48, Vector2(10, 26), 0], [0.6, Vector2(9, 26), 0]],
	"碗远": [[0.12, Vector2(11, 26), 0], [0.24, Vector2(12, 26), 0], [0.36, Vector2(11, 26), 0], [0.48, Vector2(12, 26), 0], [0.6, Vector2(11, 26), 0]],
	"推": [[0.12, Vector2(13, 26), 0], [0.24, Vector2(14, 26), 0], [0.36, Vector2(13, 26), 0], [0.48, Vector2(14, 26), 0], [0.6, Vector2(13, 26), 0]]}
const HAT_OFF := false               # 跑很久以后摘帽子扇风（露出光头）：作者点头以前关着，跑多久都只喘三口
const STILL_FIRST := 10.0            # 站着不动多久头一次，后来隔多久
const STILL_GAP := Vector2(16, 26)
const RAN := Vector2(10, 22)         # 跑多久要喘、要扇（秒，按平常的速度算，快走算得快）
const HELD := Vector2(9, 18)         # 端着、推着多久头一次甩手，后来隔多久
var _lull := ""
var _rest_t := 0.0
var _rest_cell := Vector2(-1, 0)
var _rest_head := 0
var _still_t := 0.0
var _still_next := STILL_FIRST
var _still_n := 0
var _ran := 0.0
var _held_t := 0.0
var _held_next := HELD.x
var _held_n := 0
var _held_dir := 0

## 她站在什么跟前：摊子（脸朝着摊主）、火盆（脸朝着火）、水边。都不是就是「看」
func _sight() -> String:
	var a: Node2D = player.area
	var f: Vector2 = player.feet()
	if a == null or a.main == null or a.main.people == null: return "看"
	for q: Dictionary in a.main.people.law.stalls:
		if absf(f.x - float(q.stand)) < 18.0 and absf(f.y - float(q.y)) < 12.0 and (float(q.at) - f.x) * player.facing > 0.0: return "货"
	_pot = a.get_node_or_null("火盆")
	if _pot != null and absf(_pot.foot.x - f.x) <= 40.0 and absf(_pot.foot.y - f.y) < 12.0 and (_pot.foot.x - f.x) * player.facing > 0.0: return "烤"
	var under: Node2D = a.underfoot                          # 脚跟前有没有水，wet.gd 的 surface()
	return "水" if is_instance_valid(under) and is_instance_valid(under.water) and under.water.surface(f) < INF else "看"

var _pot: Node = null                # 正对着烤的火盆
var _warmed := false                 # 烤完手收回来那一下不算她动过：下一样照样隔久一点

func _rest_go(what: String) -> void:
	_lull = what
	_rest_t = 0.0

func _resting(dt: float, free: bool, soft: bool) -> void:
	_rest_cell.x = -1.0
	_rest_head = 0
	b.askew = false
	var on: bool = player.state == "ground" and not player.carried and b.flat <= 0.02 and state == FREE
	var bowl: bool = on and _cup_i >= 0 and _cup_i <= 2 and _cup == "hold" and _door_i == 0 and _shy < 0.0 and _spin < 0.0
	var shove: bool = on and _push_k >= 1.0 and _shy < 0.0 and _spin < 0.0
	var calm: bool = soft and free and on and player.axis() == 0 and absf(player.velocity.x) < 1.0 and _spin < 0.0 and _peek < 0.0 and _twist_i < 0 and not b.roped(b.pos.x) and _push_k <= 0.0 and _haul_k <= 0.0 and not player.locked and not player.frozen and not player.hands
	if bowl or shove:
		if player.axis() != _held_dir and _lull != "": _lull = ""      # 换了方向、停下来：手马上放回去
		_held_dir = player.axis()
		_held_t += dt
		if soft and _held_t >= _held_next and _lull == "":
			_rest_go("推" if shove else "碗近" if _held_n % 2 == 0 else "碗远")
			_held_n += 1
			_held_next = _held_t + HELD.y
	else:
		_held_t = 0.0
		_held_next = HELD.x
	if on and absf(player.velocity.x) > 60.0: _ran = minf(_ran + dt * absf(player.velocity.x) / player.RUN_SPEED, 40.0)
	elif player.state == "ground" and not calm: _ran = maxf(_ran - dt * 3.0, 0.0)
	_still_t = _still_t + dt if calm else 0.0
	if player.axis() != 0 or player.state != "ground": _warmed = false
	if not calm: _still_next = STILL_GAP.x if _warmed else STILL_FIRST
	elif _lull == "" and _still_t > 0.12 and _ran >= RAN.x:  # 站稳了再喘
		_rest_go("扇" if HAT_OFF and _ran >= RAN.y else "喘")
		_ran = 0.0
	elif _lull == "" and _still_t >= _still_next:
		_rest_go(_sight() if _still_n % 2 == 0 else "歪")
		_still_n += 1
		_still_next = _still_t + lerpf(STILL_GAP.x, STILL_GAP.y, fposmod(_still_n * 0.618, 1.0))
	if calm and _lull == "": _ran = maxf(_ran - dt * 3.0, 0.0)
	if _lull == "": return
	if not (bowl and _lull.begins_with("碗") or shove and _lull == "推" or calm and not _lull.begins_with("碗") and _lull != "推"):
		_lull = ""
		return
	var list: Array = LULL[_lull]
	_rest_t += dt
	if _rest_t >= float(list[-1][0]):
		_lull = ""
		return
	var i := 0
	while _rest_t >= float(list[i][0]): i += 1
	_rest_cell = list[i][1]
	if _rest_cell.x < 0.0: _rest_head = int(list[i][2])
	elif calm: b.tuck = -float(list[i][2])
	b.askew = _lull == "歪" and _rest_t < 5.0
	if _lull == "烤":
		if is_instance_valid(_pot):
			_warmed = true
			tending("bask", _rest_t, _pot.mouth)
		else: _lull = ""

## 头顶上只有 high 这么高，弯着腰，走着也行。每个物理帧叫一次，不叫就直起来
func ducking(high: float) -> void:
	_duck = high

func _ducking() -> void:
	if _duck > 0.0: _door_to = stoop(_duck)
	elif _ducked and _haul_k > 0.0: _duck = 36.0                # 手还没收回来，先别站
	elif _ducked: _door_to = 0
	_ducked = _duck > 0.0
	_duck = 0.0

func _hauling(dt: float, at: Vector2) -> Vector2:
	_path.clear()
	if _haul_ask: _clay = _clay_ask
	_clay_ask = 0
	var on: bool = _haul_ask and player.state == "ground" and absf(player.velocity.x) <= 40.0 and (not _haul_low or _door_i == SQUAT)
	_haul_let = _haul_low and not _haul_ask
	_haul_ask = false
	_haul_k = move_toward(_haul_k, float(on), dt / (0.22 if not on or _work != "" else 0.5))
	var want := _haul.z * 3.0 if on else 0.0
	var was := _haul_lean
	_haul_lean = lerpf(_haul_lean, want, 1.0 - exp(-dt * 14.0))
	_haul_in = _haul_in + dt if _haul_low and _haul_k > 0.5 else 0.0
	if _haul_low: _haul_lean = minf(_haul_lean, floorf(_haul_in / MS))      # 蹲着一格一格往后坐，不一下坐到底
	_haul_late = lerpf(_haul_late, clampf((_haul_lean - was) / dt * 0.12, -1.0, 1.0), 1.0 - exp(-dt * 12.0))
	_brace = 0.0
	if _haul_k <= 0.0: return at
	_take = Vector2.INF
	if _clay > 0:                                            # 推就往前探一格，拢就往后让两格
		_clay_lean = move_toward(_clay_lean, [0.0, 0.0, 1.0, -2.0][_clay] * float(on), dt / 0.06)
		at.x += player.facing * roundf(_clay_lean)
		b.tuck = roundf(4.0 * smoothstep(0.4, 0.7, _haul_k))      # 踮一点，手才搭在盘面上，不是盘沿底下
	elif not _haul_low:                                      # 往后坐：身子退几格，触手往前蹬住
		var back := roundf(_haul_lean)
		if b.floor_at(at.x - player.facing * (back + 12.0)) < INF: at.x -= player.facing * back
		_brace = -2.0 * back
	var f := float(player.facing)
	var e := smoothstep(0.0, 1.0, _haul_k)
	var goal := Vector2(_haul.x, _haul.y)
	var from := at + (Vector2(f * (11.0 - 1.4 * roundf(_haul_lean)), -9.0) if _haul_low else Vector2(f * 12.0, -16.0 - 0.6 * roundf(_haul_lean)))
	var tip := (at + Vector2(f * 15.0, -5.0)).lerp(goal, e)
	var sag := lerpf(7.0, 1.0, clampf(_haul_lean / 1.5, 0.0, 1.0))      # 没使劲是垂着的，使上劲就绷直
	var last := from
	for i in BODY.N:
		var u := i / (BODY.N - 1.0)
		var p := from.lerp(tip, u) + Vector2(0.0, sin(u * PI) * sag)
		p.y = minf(p.y, b.floor_at(p.x) - 2.0) if b.floor_at(p.x) != INF else p.y
		_path.append(p)
	if _clay > 0:                                            # 从下摆底下出来，顺着盘沿过去，立起来贴着泥
		for i in BODY.N:
			var u := i / (BODY.N - 1.0)
			_path[i] = (at + Vector2(f * 11.0, -13.0)).bezier_interpolate(at + Vector2(f * 17.0, -7.0), tip + Vector2(-f * 7.0, 12.0), tip, u)
	b.grab = tip
	b.narrow = 0.75                                          # 前头别的触手站拢，别和拽的那条搅在一起
	return at

## 踮起来往高处够：触手从大衣底下绕到身前往上伸，够到 at（离脚底 45～65 格，在她脸朝的那边 8～18 格最好看）停 sec 秒，自己收回来。
## 停着的时候再叫一次就是拽一下，sec 重新算；at 给 Vector2.INF 马上收
func reach_up(at: Vector2, sec := 1.7) -> void:
	if at == Vector2.INF:
		_up_left = 0.0
		return
	if _up_k > 0.6: _up_tug = 0.0
	_reach_at = at
	_up_left = sec
	_up_aside = false

## 往正头顶上挂东西，叫一次，一共 0.7 秒：0.35 秒触手够到 at，停一下，0.42 秒往回收。at 离脚底 60～70 格，正上方就行，
## 她自己往后让一步（player.position 不动），不然帽子会挡住
func hang_up(at: Vector2) -> void:
	reach_up(at, 0.42)
	_up_aside = true

func _upping(dt: float, at: Vector2) -> Vector2:
	var on: bool = _up_left > 0.0 and player.state == "ground" and absf(player.velocity.x) <= 40.0
	_up_left = maxf(_up_left - dt, 0.0) if on else 0.0
	_up_tug += dt
	_up_k = move_toward(_up_k, float(on), dt / (0.35 if on else 0.28))
	if _up_k <= 0.0 or _haul_k > 0.0: return at
	_take = Vector2.INF
	var f := float(player.facing)
	var e := smoothstep(0.0, 1.0, _up_k)
	if _up_aside: at.x -= f * roundf(clampf(13.0 - (_reach_at.x - at.x) * f, 0.0, 14.0) * e)
	b.tuck = roundf(7.0 * e)
	b.narrow = lerpf(1.0, 0.6, e)
	var tug := 4.0 * sin(clampf(_up_tug / 0.24, 0.0, 1.0) * PI)
	var goal := _reach_at + Vector2(0.0, tug)
	var out := maxf((goal.x - at.x) * f + 3.0, 20.0)
	# 从下摆底下出来，往外一拐，贴着身子往上，到顶再弯回来搭住
	var a := at + Vector2(f * 9.0, -15.0)
	var c1 := at + Vector2(f * (out + 6.0), -9.0)
	var c2 := Vector2(at.x + f * (out + 3.0), goal.y - 6.0)
	var low := at + Vector2(f * 17.0, -4.0)
	for i in BODY.N:
		var u := i / (BODY.N - 1.0)
		var p := a.bezier_interpolate(c1, c2, goal, u)
		_path.append(a.bezier_interpolate(a + Vector2(f * 6.0, 2.0), low + Vector2(f * 1.0, -8.0), low, u).lerp(p, e))
	b.grab = b.root_of(b.legs[5]) + (_path[BODY.N - 1] - b.root_of(b.legs[5])).limit_length(BODY.STRETCH - 1.0)
	return at

## 把绳子甩上去套住头顶的粗绳，再拽紧，每个物理帧叫一次，不叫就收。t = 甩到第几秒，sec = 一共几秒（最少 1.3）。
## 0～0.36 蹲下往后收，0.42 绳子从触手尖上飞出去，0.7 搭上，后头拽两下，第二下拽到底不松。绳子从 toss_tip() 往外画
func tossing(t: float, sec := 1.6) -> void:
	_toss_ask = true
	_toss = t
	_toss_sec = sec

## 触手尖在哪（世界坐标），绳子攥在这儿。没在甩就是 INF
func toss_tip() -> Vector2: return _toss_at if _toss_k > 0.0 else Vector2.INF

## 拽到几成：第一下拽了松一半，第二下拽到底
func _tug() -> float:
	var u := (_toss - 0.72) / maxf(_toss_sec - 0.72, 0.1)
	return smoothstep(0.08, 0.26, u) - 0.75 * smoothstep(0.34, 0.5, u) + 0.75 * smoothstep(0.58, 0.76, u)

## 触手甩的几个样子：第几秒，两个弯的地方、尖儿，都从脚底中线量，往前是正
const WHIP := [[0.0, Vector2(17, -8), Vector2(25, -10), Vector2(21, -17)], [0.3, Vector2(24, -2), Vector2(32, -20), Vector2(17, -21)], [0.42, Vector2(24, -2), Vector2(42, -26), Vector2(31, -45)],
	[0.52, Vector2(26, -6), Vector2(30, -50), Vector2(17, -73)], [0.7, Vector2(27, -6), Vector2(23, -46), Vector2(16, -63)]]

func _tossing(dt: float, at: Vector2) -> Vector2:
	var on: bool = _toss_ask and player.state == "ground" and b.flat <= 0.02
	_toss_ask = false
	_toss_k = move_toward(_toss_k, float(on), dt / (0.1 if on else 0.25))
	if _toss_k <= 0.0: return at
	_take = Vector2.INF
	var f := float(player.facing)
	var e := smoothstep(0.0, 1.0, _toss_k)
	var up := smoothstep(0.32, 0.46, _toss)                  # 弹上去几成
	var pull := _tug()
	b.tuck = roundf((lerpf(-5.0 * smoothstep(0.0, 0.25, _toss), 6.0, up) - 6.0 * smoothstep(0.6, 0.8, _toss) - 5.0 * pull) * e)
	b.narrow = 0.75
	at.x += f * roundf((lerpf(-3.0 * smoothstep(0.0, 0.25, _toss), 2.0, up) - 6.0 * pull) * e)
	var i := 0
	while i < WHIP.size() - 2 and _toss >= WHIP[i + 1][0]: i += 1
	var k := smoothstep(0.0, 1.0, (_toss - WHIP[i][0]) / (WHIP[i + 1][0] - WHIP[i][0]))
	var c1: Vector2 = WHIP[i][1].lerp(WHIP[i + 1][1], k)
	var c2: Vector2 = WHIP[i][2].lerp(WHIP[i + 1][2], k)
	var tip: Vector2 = WHIP[i][3].lerp(WHIP[i + 1][3], k)
	c1 = c1.lerp(Vector2(26, -2), pull)
	c2 = c2.lerp(Vector2(22, -32), pull)
	tip = tip.lerp(Vector2(17, -50), pull)
	_path.clear()
	var a := Vector2(9.0, -15.0 - b.tuck)
	for j in BODY.N:
		var u := j / (BODY.N - 1.0)
		var p := a.lerp(Vector2(17, -4), u).lerp(a.bezier_interpolate(c1, c2, tip, u), e)
		_path.append(at + Vector2(p.x * f, p.y))
	_toss_at = _path[BODY.N - 1]
	b.grab = b.root_of(b.legs[5]) + (_toss_at - b.root_of(b.legs[5])).limit_length(BODY.STRETCH - 1.0)
	return at

## 火盆边上的三段，每个物理帧叫一次，不叫就收。t = 这一段第几秒。at = 盆口正中（世界坐标），离她脚底中线 40 格以内，她脸朝着它。太近了她自己往后让：
## warm 1.9 秒：伸一条触手到盆边烤，1.1 火缩一下，1.2 触手猛地缩回来，甩两下　throw 0.62 秒：触手接住东西，往后一收，0.36 脱手
## bask 3 秒：站久了自己烤一烤，不烫着
## loath 舍不得：触手把东西送到火边，停住，0.8 往回一缩，大衣合上，1.06 抱在怀里，一直抱着等下一步；抱着的时候改叫 throw 就是真扔
## tex、cut = 那件东西的图和要用的那一块，拿在手里的时候由这里画。from = 它原来挂着的正中，抱着接着扔的不用给
func tending(how: String, t: float, at: Vector2, tex: Texture2D = null, cut := Rect2(), from := Vector2.INF) -> void:
	_tend = how
	_tend_t = t
	_tend_at = at
	_tend_from = from
	_tend_cut = cut
	if tex != null:
		_thing.texture = tex
		_thing.region_rect = cut

## 在火盆边上拉着大衣的时候，每个物理帧叫一次：大衣拉开一边有 35 格宽，会挡住火盆，她自己往后退到离盆 50 格，不叫了走回来（player.position 不动）。
## tending 的时候不用叫，它自己会让
func by_fire(at: Vector2) -> void: _fire = at

## 手里那件的正中在哪（世界坐标），没拿着、脱手了是 INF。throw 过了 0.36 秒，东西从上一次问到的地方飞出去
func tend_at() -> Vector2: return _thing_at

## 听见动静，一愣，眨一下眼，转过去低头看，叫一次，0.7 秒。dir = 往哪边，low = 转过去以后低不低头（看远处、看高处给 false）。player.facing 由这里在 0.15 秒改。走开就算了
func turn_to(dir: int, low := true) -> void:
	_turn = 0.0
	_turn_low = low
	_turn_dir = dir
	b._hat_v -= 26.0

## 触手的几个样子：第几秒，两个弯的地方、尖儿，都从脚底中线量，往前是正
const REST := [Vector2(17, -6), Vector2(21, -9), Vector2(17, -4)]

func _tend_keys(g: Vector2) -> Array:
	var over := [Vector2(g.x * 0.8, -2), Vector2(g.x - 8.0, g.y - 8.0), g]      # 从底下伸出去，在盆边弯过来
	match _tend:
		"bask": return [[0.0] + REST, [0.5] + over, [2.5] + over, [3.0] + REST]
		"warm": return [[0.0] + REST, [0.45] + over, [1.2] + over, [1.3, Vector2(21, -4), Vector2(27, -19), Vector2(13, -23)], [1.65, Vector2(21, -4), Vector2(26, -16), Vector2(14, -19)], [1.9] + REST]
		"throw": return [[0.0] + REST, [0.12, Vector2(20, -4), Vector2(27, -10), Vector2(19, -15)], [0.28, Vector2(24, -2), Vector2(31, -9), Vector2(14, -12)],
			[0.37, Vector2(22, -4), Vector2(29, -30), Vector2(clampf(g.x * 0.7, 15.0, 24.0), -35)], [0.46, Vector2(24, -4), Vector2(34, -27), Vector2(31, -22)], [0.62] + REST]
	return [[0.0] + REST, [0.12, Vector2(20, -4), Vector2(27, -10), Vector2(19, -15)], [0.5] + over, [0.62, over[0], over[1] + Vector2(1, 3), g + Vector2(2, 3)], [0.8] + over, [1.0, Vector2(23, -3), Vector2(29, -12), Vector2(19, -15)], [1.2] + REST]

## 动手打通一处路，按下去以后每个物理帧叫一次，不叫就收。flag = 哪一处（WORK 里的名字），t = 按下去第几秒，at = 那一处站的点（世界坐标）。
## 手要先够到：东西等 WORK_LEAD 秒再动。没有这一处就什么都不演
const WORK_LEAD := 0.3
## 每一处：[脸朝哪边，身子站到离那个点几格，[[从第几秒，到第几秒，干什么，在哪（从那个点量）], …]]。东西几时动、动到哪，照 data/locks/ 的图量的
const WORK := {
	"goods_stairs": [-1, 0, [[0.0, 0.55, "haul", -17, -8], [0.75, 1.1, "wide"], [1.1, 2.8, "down"]]],
	"rope_ladder": [-1, 10, [[0.0, 0.5, "haul", -4, 0], [0.8, 2.2, "down"]]],
	"old_tunnel": [-1, 0, [[0.0, 0.42, "haul", -17, -16], [0.6, 1.1, "wide"], [1.1, 2.4, "down"]]],
	"short_well": [-1, 4, [[0.0, 0.5, "haul", -13, -4], [0.7, 1.7, "down"]]],
	"well_lid": [-1, 20, [[0.0, 1.05, "push"], [1.45, 1.85, "wide"]]],
	"hatch": [-1, 25, [[0.0, 0.78, "low"], [0.95, 1.4, "wide"]]],
	"goods_lift": [-1, 4, [[0.0, 0.42, "haul", -12, -11], [0.5, 0.85, "gaze", -8, -90], [0.95, 1.5, "turn"], [1.5, 2.2, "gaze", 34, -50]]],
	"gully_ladder": [-1, 0, [[0.0, 0.6, "haul", -34, -23], [0.8, 2.4, "down"]]],
	"lg_sluice": [1, -18, [[0.0, 1.3, "crank", 22, -34], [1.4, 2.4, "gaze", 40, -130]]],      # 在轮子左边，攥住左下那根把手往上掀；轮子每拍顺着转 5.6 度，也晚 0.3 秒
	# 旁边另外能按的、水窖后门。"grip" 后头是手跟着走的点：[第几秒, 往右, 往下]；"lift" 后头是那一块的底离地几格
	"lift": [-1, 18, [[0.0, 1.55, "lift", [[0.3, 0], [0.4, 3], [0.56, 16], [0.76, 22], [1.4, 22], [1.46, 19]]], [1.55, 2.0, "drop"], [2.0, 3.0, "down"]]],
	"log_b": [-1, 2, [[0.0, 0.62, "haul", -15, -6], [0.75, 1.6, "down"]]],
	"log_c": [-1, 0, [[0.0, 0.62, "haul", -19, -6], [0.75, 1.6, "down"]]],
	"cellar_bar": [-1, 36, [[0.0, 1.7, "grip", [[0.3, 19, -19], [0.44, 19, -23], [0.58, 22, -12], [0.72, 24, -10], [0.85, 20, -18], [1.0, 11, -22], [1.25, 3, -22], [1.45, -2, -22], [1.65, -5, -22]]]]],
	"cellar_try": [-1, 6, [[0.0, 0.75, "grip", [[0.3, -13, -24], [0.34, -15, -24], [0.42, -13, -24], [0.54, -13, -24], [0.57, -15, -24], [0.62, -13, -24]]], [0.85, 1.3, "wide"]]],
	"top_bridge": [1, 0, [[0.0, 0.1, "wave"], [1.1, 3.0, "look_up"]]],
}

func work(flag: String, t: float, at: Vector2) -> void:
	_work = flag if WORK.has(flag) else ""
	_work_t = t
	_work_at = at

func _working() -> void:
	_work_cell = -1
	_lift = -1
	_lift_up = 0.0
	if _work == "" or player.state != "ground" or player.carried: return
	var q: Array = WORK[_work]
	var way: int = q[0]
	if _work == "top_bridge": way = 1 if player.position.x < _work_at.x else -1
	var flag_try := _work == "cellar_try"
	for s: Array in q[2]:
		if _work_t < s[0] or _work_t >= s[1]: continue
		match s[2]:
			"haul": hauling(_work_at + Vector2(s[3], s[4]), smoothstep(0.16, WORK_LEAD, _work_t))
			"push": pushing(way, 25.0)
			"crank":
				var turn := deg_to_rad(135.0 + 5.6 * clampf(floorf((_work_t - WORK_LEAD) / MS + 0.001), 0.0, 10.0))
				hauling(_work_at + Vector2(s[3], s[4]) + 25.0 * Vector2(cos(turn), sin(turn)), smoothstep(0.16, WORK_LEAD, _work_t))
			"grip":
				var to := _along(s[3])
				hauling(_work_at + to, 0.0 if flag_try or _work_t > 0.8 else smoothstep(0.16, WORK_LEAD, _work_t))
			"lift":                                          # 蹲下抱起来，手一直托在那一块底下
				var up := _along(s[3]).x
				_lift = 8 if up < 2.0 else 7 if up < 6.0 else 12 if up < 11.0 else 6 if up < 15.0 else 10      # 12 = 半蹲那一格
				_lift_up = clampf(up - 18.0, 0.0, 4.0) if _lift == 10 else -6.0 if _lift == 12 else -float([1, 4, 8][_lift - 6])
			"drop": _lift = 3 if _work_t < s[0] + 0.1 else 4 if _work_t < s[0] + 0.25 else 5
			"low":                                           # 东西才到膝盖高：蹲下去推
				pushing(way, 25.0)
				_push_low = 8.0
			"wave": if _wave < 0.0: wave_up()
			"look_up": gaze(player.position + Vector2(67 * way, -92))
			"gaze": gaze(_work_at + Vector2(s[3], s[4]))
			"wide": _work_cell = 0
			"down": _work_cell = 1
			"turn": _work_cell = 0
	if q[2].any(func(s: Array) -> bool: return s[2] == "turn" and _work_t >= s[0]): way = -way
	player.facing = way

## 沿着一串 [第几秒, 往右, 往下] 走到现在这一秒的哪儿
func _along(keys: Array) -> Vector2:
	var i := 0
	while i < keys.size() - 2 and _work_t >= keys[i + 1][0]: i += 1
	var k := clampf((_work_t - keys[i][0]) / (keys[i + 1][0] - keys[i][0]), 0.0, 1.0)
	return Vector2(lerpf(keys[i][1], keys[i + 1][1], k), lerpf(keys[i][2], keys[i + 1][2], k) if keys[i].size() > 2 else 0.0)

## 给烟喷了一脸灰，叫一次，2.6 秒：闭着眼愣住，睁开眨两下，甩头抖掉，摘下帽子倒一倒，戴回去。走开、跳起来就算了。
## 被推着退（player.position 自己挪）的时候也能演
func sooty() -> void:
	_soot = 0.0
	b._hat_v -= 26.0

## 贴着墙上的罐口听，每个物理帧叫一次，不叫就收。at = 罐口正中（世界坐标），离她脚底三十几格高最合适。她自己往后让到离罐口 19 格，歪过身子凑上去
func listening(at: Vector2) -> void:
	_ear = at

## 在摊前付钱，叫一次，1.7 秒：从怀里摸出钱，两只手捧着递出去，0.55 钱没了，0.65 买的东西落到手心里，抱回怀里。
## coin、got = 钱和东西的图，cut 是要用的那一块；got 给 null 就是没东西（喝的），收回手就完。她脸要朝着摊主
## to = 摊主的手心（世界坐标），给了的话：她退到伸手正好碰着，0.45～0.6 秒钱滑进他手里，0.65～0.82 秒东西从他手里滑过来。不给就照原来的
func paying(coin: Texture2D, coin_cut: Rect2, got: Texture2D, got_cut: Rect2, to := Vector2.INF) -> void:
	_pay = 0.0
	_pick = -1.0
	_stall = to != Vector2.INF
	_hand_at = to
	_pay_tex = [coin, got]
	_pay_cut = [coin_cut, got_cut]

## 给墙洞里那只手递东西（give），或者捧着手等它给，叫一次。at = 给：它的手心；接：那样东西的底（世界坐标）。她自己退到够得着的地方、踮起来，脸朝着它。
## give：0.55 秒东西离手，0.95 秒收手。接：0.65 秒东西落到手心里，抱回怀里，1.7 秒完
func handing(at: Vector2, tex: Texture2D, cut: Rect2, give: bool) -> void:
	paying(tex if give else null, cut, null if give else tex, cut)
	_stall = false
	_hand_at = at
	if absf(at.x - player.position.x) > 3.0: player.facing = int(signf(at.x - player.position.x))

## 踮起来把高处的东西拿下来，叫一次，1.6 秒。at = 那样东西的正中（世界坐标，离脚底 45～65 格）。0.4 秒触手够到，东西从这时候起画在她这儿，
## 跟着触手下来，塞进怀里
func snatching(at: Vector2, tex: Texture2D, cut: Rect2) -> void:
	if absf(at.x - player.position.x) > 3.0: player.facing = int(signf(at.x - player.position.x))
	reach_up(at, 0.42)
	_up_aside = true
	_snatch = 0.0
	_pay = -1.0
	_pay_tex = [tex, null]
	_pay_cut = [cut, Rect2()]

## 一脸灰的时候放哪几格，一格 0.1 秒
const SOOT := [0, 0, 0, 0, 1, 1, 0, 1, 0, 1, 1, 2, 3, 2, 3, 10, 11, 4, 4, 5, 4, 5, 4, 6, 6, 6]

func _doing(dt: float, at: Vector2) -> void:
	if _soot >= 0.0:
		_tend_cell = Vector2(SOOT[mini(int(_soot / MS + 0.001), SOOT.size() - 1)], 16)
		_soot += dt
		if _soot >= SOOT.size() * MS: _soot = -1.0
		_pay = -1.0
	elif _pay >= 0.0:
		var t := _pay
		_pay += dt
		if t >= (0.95 if _pay_tex[1] == null else 1.7):
			_pay = -1.0
			return
		var dig: bool = _pay_tex[0] != null and t < 0.2       # 手伸进怀里掏
		_tend_cell = Vector2(4, 14) if dig else Vector2(1, 14) if t < 0.12 else Vector2(1, 17) if t < 0.27 and _pay_tex[0] != null else Vector2(11, 10) if t >= 0.3 and t < 0.8 else Vector2(10, 10) if t < 0.95 else Vector2(1, 17) if t < 1.05 else Vector2(3, 14) if t < 1.45 else Vector2(4, 14)
		if _tend_cell.y == 17.0: b.tuck = -1.0
		var i := 0 if t < 0.62 else 1
		if _hand_at != Vector2.INF and _tend_cell.y == 10.0:      # 高的踮脚，低的蹲下去捧
			var high := at.y - _hand_at.y
			if high < 14.0: _tend_cell.x = 6.0
			b.tuck = roundf((clampf(high - 12.0, -8.0, 0.0) if high < 14.0 else clampf(high - 19.0, -2.0, 7.0)) * smoothstep(0.12, 0.3, t) * (1.0 - smoothstep(0.8, 0.95, t)))
		if _pay_tex[i] == null or t < 0.1 or i == 1 and t < 0.65 or i == 0 and not _stall and t >= 0.55: return
		_hold_up(_pay_tex[i], _pay_cut[i])
		var half := _tend_cut.size / 2.0
		var palm := _cell_to(BOWL[int(_tend_cell.x)] if _tend_cell.y == 10.0 else Vector2(56, 47)) - Vector2(0, half.y + maxf(b.tuck, 0.0) if _tend_cell.y != 10.0 else half.y + b.tuck)
		if t < 0.3 and i == 0:                               # 从怀里带出来，不凭空出现在手上
			_thing_at = _in_coat(smoothstep(0.2, 0.1, t), 46.0) if dig else _in_coat(0.0, 46.0).lerp(palm, smoothstep(0.17, 0.27, t))
		elif t < 0.95:
			_thing_at = palm
			var k := 0.0
			if _stall: k = smoothstep(0.45, 0.6, t) if i == 0 else 1.0 - smoothstep(0.65, 0.82, t)
			elif i == 0 and _hand_at != Vector2.INF: _thing_at = palm.lerp(_hand_at - Vector2(0, half.y), smoothstep(0.42, 0.55, t))
			elif _hand_at != Vector2.INF: _thing_at = (_hand_at - Vector2(0, half.y)).lerp(palm, smoothstep(0.65, 0.78, t))
			else: _thing_at.y -= 5.0 * (1.0 - smoothstep(0.65, 0.75, t)) * float(i)
			if k > 0.0:                                      # 过了他手心的那一截，让他的手盖住
				var f := float(b.facing)
				_thing_at = palm.lerp(Vector2(_hand_at.x + f * (half.x + 1.0), _hand_at.y - half.y), k)
				var out := clampf((f * (_hand_at.x - _thing_at.x) + half.x) / _tend_cut.size.x, 0.0, 1.0)
				_thing_part = Rect2(0.0 if f > 0.0 else 1.0 - out, 0.0, out, 1.0)
		else: _thing_at = palm.lerp(_in_coat(smoothstep(1.45, 1.65, t), 47.0 if t < 1.45 else 46.0), smoothstep(0.93, 1.08, t))
	elif _pick >= 0.0: _picking(dt, at)
	elif _snatch >= 0.0:
		_snatch += dt
		if _snatch >= 1.6: _snatch = -1.0
		if _snatch < 0.4 or _pay_tex[0] == null: return
		_hold_up(_pay_tex[0], _pay_cut[0])
		_thing_at = _in_coat(smoothstep(1.35, 1.55, _snatch), 47.0 if _snatch < 1.2 else 46.0)
		if _up_k > 0.3 and not _path.is_empty():             # 触手卷着往下送，快到了往怀里拐，不掉过头再弹回来
			var tip := _path[BODY.N - 1]
			_thing_at = tip.lerp(_thing_at, 1.0 - smoothstep(0.3, 0.6, _up_k) if tip.y < _thing_at.y else 1.0) if _snatch > 0.45 else tip
		else: _tend_cell = Vector2(3 if _snatch < 1.2 else 4, 14)
	elif _ear != Vector2.INF:
		_ear_t += dt
		var u := fmod(_ear_t, 3.6)
		_tend_cell = Vector2(7 if _ear_t < 0.5 or u > 3.2 else 9 if u > 1.8 and u < 2.3 else 8, 16)
		if absf(at.x - _ear.x) > 26.0: _tend_cell.x = -1.0      # 还没退到
	if _tend_cell.y == 16.0 and _tend_cell.x >= 0.0: b.narrow = minf(b.narrow, 0.7)      # 触手收拢，根藏在下摆里
	if _ear == Vector2.INF: _ear_t = 0.0

func _hold_up(tex: Texture2D, cut: Rect2) -> void:
	_thing.texture = tex
	_tend_cut = cut

## 抱在怀里的那件，正中在哪。k = 塞进去几成：往下沉，沉过手臂的那一截不露
func _in_coat(k: float, row: float) -> Vector2:
	var half := _tend_cut.size / 2.0
	var down := roundf(k * _tend_cut.size.y)
	_thing_part = Rect2(0.0, 0.0, 1.0, 1.0 - down / _tend_cut.size.y)
	return _cell_to(Vector2(49, row)) + Vector2(1 if b.facing < 0 else 0, down) - half * Vector2(b.facing, 1.0)

## 蹲下捡东西，塞进怀里。叫一次，1.35 秒，走开就断。at = 那样东西的底边正中（世界坐标，左右 16 格以内，比她脚底高低几格都行，水里的也行），
## 叫的时候把地上那件收掉，从这时候起画在她这儿。脚钉在原地：触手往两边折开，身子坐下去，一条触手贴着地把东西拨起来，手接住，站直。
## 每一行：到第几秒、哪一格、下摆低几格、触手折开几成。下去 0.3 秒，起来 0.2 秒
const PICK := [[0.1, Vector2(2, 17), 4, 0.15], [0.2, Vector2(6, 17), 6, 0.45], [0.3, Vector2(12, 24), 7, 0.8], [0.7, Vector2(13, 24), 8, 1.0], [0.8, Vector2(14, 24), 8, 1.0],
	[0.9, Vector2(6, 17), 6, 0.45], [1.0, Vector2(1, 17), 1, 0.0], [1.15, Vector2(3, 14), 0, 0.0], [1.35, Vector2(4, 14), 0, 0.0]]
const PICK_HOLD := {Vector2(13, 24): Vector2(60, 57), Vector2(14, 24): Vector2(55, 56), CROUCH: Vector2(56, 54), Vector2(1, 17): Vector2(51, 47)}      # 每一格两只手中间，东西的底边在哪

func picking(at: Vector2, tex: Texture2D, cut: Rect2) -> void:
	var q := [at + Vector2(cut.size.x / 2.0 - roundf(cut.size.x / 2.0), 0), tex, cut]      # 和 coat.gd 画地上那件对齐，接过来的一下不挪
	if _pick >= 0.0: _picks.append(q)
	else: _pick_go(q, 0.0)

## 上一样还没收好又捡：排着队，还在原地画着。人还蹲着就先塞进怀里、手再伸下去；已经站起来的、要转身的，收好了再蹲
const STOW := 0.22
var _picks := []                       # 等着捡的：[底边正中, 图, 用哪一块]
var _wait: Array[Sprite2D] = []        # 它们还在地上的样子
var _stow := -1.0                      # 蹲着往怀里塞，第几秒
var _poke := Vector2.ZERO              # 触手尖这会儿在哪

func _pick_go(q: Array, from: float) -> void:
	var at: Vector2 = q[0]
	var tex: Texture2D = q[1]
	var cut: Rect2 = q[2]
	if absf(at.x - player.position.x) > 2.0: player.facing = int(signf(at.x - player.position.x))
	_take = Vector2.INF
	_pay = -1.0
	_snatch = -1.0
	_stow = -1.0
	_pick = from
	_pick_at = at
	_pay_tex = [tex, null]
	_pay_cut = [cut, Rect2()]

func _picking(dt: float, at: Vector2) -> void:
	var t := _pick
	if not _picks.is_empty():
		var next: Array = _picks[0]
		if _stow < 0.0 and t >= 0.8 and t < 0.9 and (next[0].x - player.position.x) * b.facing > -2.0: _stow = 0.0
		if _stow >= STOW or t >= 1.32:
			_picks.pop_front()
			_pick_go(next, 0.3 if _stow >= STOW else 0.0)
			t = _pick
	if _stow < 0.0: _pick += dt
	if t >= 1.35:
		_pick = -1.0
		return
	var i := 0
	while t >= float(PICK[i][0]): i += 1
	if _stow >= 0.0: i = 4
	_tend_cell = PICK[i][1]
	b.tuck = -float(PICK[i][2])
	b.squat = PICK[i][3]
	if _pay_tex[0] == null: return
	_hold_up(_pay_tex[0], _pay_cut[0])
	var half := _tend_cut.size / 2.0
	var up := Vector2(0, half.y)
	var held: Vector2 = _cell_to(PICK_HOLD.get(_tend_cell, Vector2(60, 57))) - up
	if _stow >= 0.0:
		var in_ := smoothstep(0.06, STOW - 0.02, _stow)
		_thing_at = held.lerp(_in_coat(in_, 55.0), smoothstep(0.0, 0.08, _stow))
	elif t >= 1.0: _thing_at = (_cell_to(PICK_HOLD[Vector2(1, 17)]) - up).lerp(_in_coat(smoothstep(1.15, 1.32, t), 47.0 if t < 1.15 else 46.0), smoothstep(0.98, 1.05, t))
	else: _thing_at = (_pick_at - up).lerp(held, smoothstep(0.42, 0.64, t))
	if t < 0.08 or t >= 0.92: return
	var f := float(b.facing)                                 # 触手：贴着地伸过去，托着底送到手里，再放回来
	var rest := at + Vector2(f * 21.0, -2.0)
	var tip := _poke
	if _stow >= 0.0:                                         # 塞的时候触手已经伸到下一样跟前了
		var next: Array = _picks[0]
		tip = _poke.lerp(rest.lerp(next[0] + Vector2(f * (next[2].size.x / 2.0 + 2.0), -1.0), smoothstep(0.1, 0.38, 0.3)), smoothstep(0.0, STOW, _stow))
		_stow += dt
	else:
		tip = rest.lerp(_thing_at + Vector2(f * (half.x + 2.0), half.y - 1.0), smoothstep(0.1, 0.38, t) * (1.0 - smoothstep(0.66, 0.88, t)))
		_poke = tip
	var a := at + Vector2(f * 9.0, -6.0)
	_path.clear()
	for j in BODY.N: _path.append(a.bezier_interpolate(at + Vector2(f * 13.0, -1.5), Vector2(lerpf(a.x, tip.x, 0.8), minf(at.y - 1.0, tip.y + 7.0)), tip, j / (BODY.N - 1.0)))
	b.grab = b.root_of(b.legs[5]) + (tip - b.root_of(b.legs[5])).limit_length(BODY.STRETCH - 1.0)

func _show_waiting() -> void:
	if _pick < 0.0: _picks.clear()                           # 走开了：剩下的已经在包里，不再画
	while _wait.size() < _picks.size():
		var n: Sprite2D = _thing.duplicate()
		_thing.add_sibling(n)
		_wait.append(n)
	for i in _wait.size():
		var n := _wait[i]
		n.visible = i < _picks.size() and b.mode == "ground" and b.flat <= 0.02
		if not n.visible: continue
		var at: Vector2 = _picks[i][0]
		n.texture = _picks[i][1]
		n.region_rect = _picks[i][2]
		n.position = (at - Vector2(n.region_rect.size.x / 2.0, n.region_rect.size.y)).round() - Vector2(b.px, b.py) + FOOT

## 要在旁边先放下手里的东西再动手：身子挪到世界坐标 x 那儿（40 格以内），每个物理帧叫一次，不叫就走回来。aside() 是这会儿挪了几格，右是正
func stand_aside(x: float) -> void: _aside = x
func aside() -> float: return -float(_yield_f) * roundf(_yield)

## 离火盆太近就退开：烤火要 34 格，拉大衣要 50 格
func _back_off(dt: float, x: float) -> float:
	var f := float(player.facing)
	if player.facing != _yield_f:                            # 转了身，让开的那几格还在原处，不跟着翻到另一边
		_yield = -_yield
		_yield_f = player.facing
	var to := _tend_at if _tend != "" else _fire
	var want := 0.0
	if to != Vector2.INF and player.state == "ground" and absf(player.velocity.x) <= 40.0:
		want = clampf((34.0 if _tend in ["warm", "bask"] else 50.0) - (to.x - x) * f, 0.0, 40.0)
		if not (b.floor_at(x - f * (want + 14.0)) < INF): want = minf(want, 14.0)      # 背后没地了
	_fire = Vector2.INF
	if _work != "" and player.state == "ground": want = clampf((x - _work_at.x - float(WORK[_work][1])) * f, 0.0, 40.0) if _work_t < float(WORK[_work][2][0][1]) else 0.0      # 手松开就走回来
	if _ear != Vector2.INF and player.state == "ground" and _work == "": want = clampf(19.0 - (_ear.x - x) * f, 0.0, 40.0)
	if _pay >= 0.0 and _hand_at != Vector2.INF and _work == "": want = clampf((24.0 if player.feet().y - _hand_at.y < 15.0 else 29.0) - (_hand_at.x - x) * f, 0.0, 40.0)
	if _aside != INF and player.state == "ground" and _work == "": want = clampf((x - _aside) * f, -40.0, 40.0)
	_aside = INF
	if _work != "" or _tend != "" or want > 0.0: _work_slow = _work != ""
	var was := _yield
	_yield = move_toward(_yield, want, (50.0 if _work_slow and want < _yield else 95.0) * dt)
	_yield_v = -f * (_yield - was) / dt
	return x - f * roundf(_yield)

func _tend_off() -> void:
	_tend = ""
	_tend_on = false
	_tend_cell.x = -1.0
	_thing_at = Vector2.INF
	_turn = -1.0
	_soot = -1.0
	_pay = -1.0
	_snatch = -1.0
	_pick = -1.0
	if player.carried or player.state == "climb": _yield = 0.0

func _tending(dt: float, at: Vector2) -> void:
	var still: bool = player.state == "ground" and absf(player.velocity.x) <= 40.0 and b.flat <= 0.02 and _door_i == 0 and _cup_i < 0
	var how := _tend
	if not still: return _tend_off()
	_tend_on = how != ""
	_tend_cell.x = -1.0
	_thing_at = Vector2.INF
	_thing_part = Rect2(0, 0, 1, 1)
	if _turn >= 0.0 and how == "": return _turning(dt)
	_turn = -1.0
	if how == "":
		_doing(dt, at)
		if _tend_cell.x < 0.0 and _work_cell >= 0: _tend_cell = Vector2(_work_cell, 14)
		if _tend_cell.x < 0.0 and _lift >= 0:
			_tend_cell = Vector2(_lift, 10) if _lift != 12 else CROUCH
			b.tuck = roundf(_lift_up)
	else:
		_soot = -1.0
		_pay = -1.0
	if how == "": return
	_take = Vector2.INF
	var t := _tend_t
	var f := float(player.facing)
	var g := Vector2(maxf((_tend_at.x - at.x) * f - 8.0, 13.0), _tend_at.y - at.y - 7.0)
	var keys := _tend_keys(g)
	_tend = ""
	var i := 0
	while i < keys.size() - 2 and t >= keys[i + 1][0]: i += 1
	var k := smoothstep(0.0, 1.0, (t - keys[i][0]) / (keys[i + 1][0] - keys[i][0]))
	var c1: Vector2 = keys[i][1].lerp(keys[i + 1][1], k)
	var c2: Vector2 = keys[i][2].lerp(keys[i + 1][2], k)
	var tip: Vector2 = keys[i][3].lerp(keys[i + 1][3], k)
	if how == "warm":
		var near := smoothstep(0.4, 0.55, t) * (1.0 - smoothstep(1.15, 1.2, t))      # 翻过来翻过去地烤
		tip += Vector2(sin(t * 9.0) * 1.5, cos(t * 9.0) * 2.0) * near
		c2.y += sin(t * 9.0 + 1.0) * 3.0 * near
		tip.x += 3.5 * sin((t - 1.3) * 38.0) * smoothstep(1.28, 1.32, t) * (1.0 - smoothstep(1.4, 1.7, t))      # 烫着了，甩两下
		_tend_cell = Vector2(0 if t >= 1.2 and t < 1.55 else 1, 14)
	elif how == "bask":                                      # 不烫着的：翻过来翻过去烤一会儿，慢慢收回来
		var near := smoothstep(0.4, 0.7, t) * (1.0 - smoothstep(2.2, 2.6, t))
		tip += Vector2(sin(t * 5.0) * 1.5, cos(t * 5.0) * 2.0) * near
		c2.y += sin(t * 5.0 + 1.0) * 3.0 * near
		_tend_cell = Vector2(1, 14)
	elif how == "throw":
		_tend_cell = Vector2(1, 14)
		if _open_k <= 0.0: b.tuck = roundf(-3.0 * smoothstep(0.1, 0.26, t) * (1.0 - smoothstep(0.28, 0.38, t)))
		if t < 0.36: _thing_at = _held_at(at, f, tip, t)
	elif t < 1.06:
		tip.x += 0.8 * sin(t * 45.0) * smoothstep(0.5, 0.55, t) * (1.0 - smoothstep(0.75, 0.8, t))      # 停在火边，手在抖
		_tend_cell = Vector2(1 if t < 0.92 else 2, 14)
		_thing_at = _held_at(at, f, tip, t)
	else:
		_tend_cell = Vector2(3 if t < 1.7 else 4, 14)
		_thing_at = _cell_to(Vector2(49, 47 if t < 1.7 else 46)) + Vector2(1 if f < 0.0 else 0, 0) - _tend_cut.size / 2.0 * Vector2(f, 1.0)
	if not how in ["warm", "bask"] and t >= 1.2: return                    # 抱住了，触手踩回地上
	_path.clear()
	var a := Vector2(9.0, -15.0)
	for j in BODY.N:
		var p := a.bezier_interpolate(c1, c2, tip, j / (BODY.N - 1.0))
		_path.append(at + Vector2(p.x * f, p.y))
	b.grab = b.root_of(b.legs[5]) + (_path[BODY.N - 1] - b.root_of(b.legs[5])).limit_length(BODY.STRETCH - 1.0)

## 触手尖上的那件：头 0.12 秒从原来挂着的地方落到尖儿上
func _held_at(at: Vector2, f: float, tip: Vector2, t: float) -> Vector2:
	var here := at + Vector2(tip.x * f, tip.y + 2.0 - _tend_cut.size.y / 2.0)
	var from := _tend_from if _tend_from != Vector2.INF else _cell_to(Vector2(49, 46)) - _tend_cut.size / 2.0 * Vector2(f, 1.0)
	var u := clampf(t / 0.12, 0.0, 1.0)
	return Vector2(lerpf(from.x, here.x, u), lerpf(from.y, here.y, u * u))

func _turning(dt: float) -> void:
	_turn += dt
	if _turn >= (0.7 if _turn_low else 0.2) or _open_k > 0.0:
		_turn = -1.0
		return
	if _turn >= 0.15 and player.facing != _turn_dir:
		player.facing = _turn_dir
		b.facing = _turn_dir
		_spinning(0.0)
	if _turn >= 0.1 and _turn < 0.2: b.tuck = -2.0
	_tend_cell = Vector2(-1, 14) if _spin >= 0.0 else Vector2(0, 14) if _turn < 0.1 else Vector2(6, 0) if _turn < 0.15 else Vector2(1, 14)      # -1：正在转，照转身那两格画

func _show_tend(x: float, left: int) -> void:
	var hug := _tend_cell.y == 14.0 and _tend_cell.x >= 2.0
	var place := Vector3(x, 30.0 if hug else 30.0 + roundf(b.bob) - (0.0 if (_lift >= 0 or _pick >= 0.0 or _tend_cell.y == 17.0) and b.tuck < 0.0 else b.tuck), left)
	_show_still(_shy_cell(_tend_cell), place, b.hem_x * b.facing)
	_put(_coat, {"hat": Vector2(roundf(b.hat_x * b.facing), roundf(b.hat))})
	if hug: _put(_front, {"place": place, "cell": _shy_cell(_tend_cell + Vector2(3, 0)), "bend": 0.0, "sway": 0.0, "push": Vector2.ZERO, "puff": 0.0, "lean": 0.0, "sit": 0.0, "hat": Vector2.ZERO})

## 顶着大东西往前推，每个物理帧叫一次，不叫就收。dir = 往哪边推（-1 / 1），speed = 东西这一刻走多快，越慢越使劲，0 = 顶着没动。
## 东西离她脚底中线 3 格（最近的边）、肚子最鼓的地方离地 15 格。身子自己往后让 11 格，player.position 不用管
func pushing(dir: int, speed: float) -> void:
	_push_ask = true
	_push = Vector2(dir, absf(speed))

func _pushing(dt: float, at: Vector2) -> Vector2:
	var on: bool = _push_ask and player.state == "ground" and b.flat <= 0.02
	_push_ask = false
	_push_k = move_toward(_push_k, float(on), dt / 0.22)
	if _push_k <= 0.0:
		b.aft = _brace
		_push_t = 0.0
		_push_low = 0.0
		return at
	_take = Vector2.INF
	_push_t = fposmod(_push_t + maxf(_push.y, 8.0) * dt / 20.0, 1.0)      # 走 20 格蹬一下
	var f := float(player.facing)
	var e := smoothstep(0.0, 1.0, _push_k)
	b.aft = lerpf(9.0, 15.0, _strain()) * e                          # 越沉后头的触手踩得越远，蹬得直
	b.tuck = -roundf((lerpf(1.0, 4.0, _strain()) + _push_low) * e)   # 越沉压得越低
	at.x += f * roundf((-11.0 + _shove() * lerpf(1.0, 3.0, _strain())) * e)
	_path.clear()
	_far_path.clear()
	var edge := 14.0 - _shove() * lerpf(1.0, 3.0, _strain())        # 东西最近的边离身子几格
	for far: bool in [false, true]:                          # 从下摆底下出来，往前一拱，尖儿贴着东西的肚子往上弯
		var a := at + Vector2(f * (8.0 if far else 9.0), -14.0 - maxf(b.tuck, -5.0))
		var tip := at + Vector2(f * (edge + (4.0 if far else 11.0)), -17.0 if far else lerpf(-9.0, -5.0, _strain()))      # 近处这条跟着身子一起低，不盖住下面那只手
		var c1 := at + Vector2(f * (edge + 1.0), -8.0 if far else -3.0)
		var c2 := at + Vector2(f * (edge + (5.0 if far else 13.0)), -9.0 if far else lerpf(-3.0, -1.0, _strain()))
		var low := at + Vector2(f * 15.0, -2.0)
		for i in BODY.N:
			var u := i / (BODY.N - 1.0)
			var p := a.lerp(low, u).lerp(a.bezier_interpolate(c1, c2, tip, u), e)
			if far: _far_path.append(p)
			else: _path.append(p)
	b.grab = _path[BODY.N - 1]
	return at

## 推不动的东西，每个物理帧叫一次，不叫就松手。at = 手掌贴上去的那一点：x 是东西朝着她的那条边（世界坐标，东西自己的头一列），y 是手按多高；离脚底 18 格以下蹲下去用齐膝的，18～35 齐胸，36 以上齐眉。
## t = 按下去第几秒，again = 紧接着又推一回（短一半）。手掌先贴上，STUCK_HIT 秒咬牙使劲，东西晃、声音从这时候起；STUCK_LONG 秒演完，自己松手、退半步。一按左右就松手，不拦着她走。
## 身子自己挪到手掌正好贴上的地方（16 格以内），player.position 不用管；player.facing 外头先转好。
const STUCK := [[-2, -1, 0, 1, 2, 3, 2, 3, 1, 4, 4, 4], [-1, 0, 1, 2, 1, 4]]
const STUCK_HIT := [0.4, 0.3]
const STUCK_LONG := [1.2, 0.6]
const STUCK_DROP := [0, 1, 3, 4, 1, 7, 8, 9, 10, 7, 0, 1, 3, 4, 1]      # 每一格身子放低几格，stuck_sim.py 的 DROP
const STUCK_AFT := [2, 7, 13, 15, 6, 5, 9, 14, 16, 7, 2, 7, 13, 15, 6]    # 后头的触手往后蹬开几格
const STUCK_FAR := 30.0                                   # 手掌贴着的那条边离身子正中几格
const STUCK_MID := [28.0, 10.0, 42.0]                     # 两只手掌正中间离脚底几格：齐胸、齐膝、齐眉
func shoving(at: Vector2, t: float, again := false) -> void:
	_stuck_at = at
	_stuck_t = t
	_stuck_again = again

func _stucking(dt: float, at: Vector2) -> Vector2:
	var q: Array = STUCK[int(_stuck_again)]
	var n := int(_stuck_t / MS + 0.001)
	var on: bool = _stuck_at != Vector2.INF and n < q.size() and player.axis() == 0 and player.state == "ground" and b.flat <= 0.02 and _door_i == 0 and _shy < 0.0 and SHEET.get_height() >= 2280
	var f := float(player.facing)
	if on:
		_take = Vector2.INF
		var high := at.y - _stuck_at.y
		var pose := 1 if high < 18.0 else 0 if high < 36.0 else 2
		var low := pose == 1
		_stuck_i = q[n] + (5 * pose if q[n] >= 0 else 0)
		_stuck_dx = move_toward(_stuck_dx, clampf(_stuck_at.x - f * STUCK_FAR - at.x, -16.0, 16.0), dt * 80.0)
		if _stuck_i >= 0:
			b.aft = STUCK_AFT[_stuck_i]
			b.tuck = clampf(roundf(high - STUCK_MID[pose]), -3.0, 4.0) - STUCK_DROP[_stuck_i]
		else:
			_stuck_up = (Vector2(2, 17) if low else Vector2(1, 17)) if _stuck_i == -2 else CROUCH if low else Vector2(3, 17)
			b.tuck = -float(HEM_LOW[int(_stuck_up.x)])
	else:
		if _stuck_i != -9: _stuck_dx = _stuck_dx - f * 4.0 if _stuck_dx * f > 0.0 else _stuck_dx - f * 2.0      # 松手，退半步
		_stuck_i = -9
		var free: bool = player.axis() != 0 or absf(player.velocity.x) > 1.0 or player.motion() != "idle"
		if free: _stuck_dx = move_toward(_stuck_dx, 0.0, dt * 60.0)
	_stuck_at = Vector2.INF
	at.x += roundf(_stuck_dx)
	return at

## 有多沉，0～1：空缸走 40、满缸走 20
func _strain() -> float: return clampf((40.0 - _push.y) / 20.0, 0.0, 1.0)

## 这一下蹬到几成：猛地蹬直，慢慢松回来
func _shove() -> float: return smoothstep(0.0, 0.3, _push_t) * (1.0 - smoothstep(0.45, 1.0, _push_t))

## 坐吊篮：low 缩了几成，lift_y 脚离筐底多高
func in_basket(low: float, lift_y: float) -> void:
	_pose = ["jump_fall" if lift_y > 2.0 else "curl" if low > 0.02 else "idle", 0]
	_low = low * 0.65
	if lift_y <= 2.0 and low < 0.5: _ask = "sit"      # 过了一半帘子就动了，换成缩成一团的
	_seat.z = low / 0.5

## 筐怎么动，每个物理帧先叫它再叫 in_basket。rx 离筐中线多远，sway、sway_v 荡开几像素和速度，tilt 右沿比中线低几像素，lift_v 上下的速度
func basket_feel(rx: float, _sway: float, sway_v: float, tilt: float, _lift_v: float) -> void:
	_seat.x = rx
	_rim = tilt
	_seat.y = sway_v

## 骑粮袋，每个物理帧叫一次。full 剩几成，hold 捂没捂着洞。player.position = 绳结
func on_sack(full: float, hold: bool, _v := 0.0) -> void:
	_ask = "sack"
	_sack = Vector2(clampf(full, 0.0, 1.0), float(hold))

## 被飞碟钩着后领，每个物理帧叫一次，不叫就是吸在光里。stage：bite 钩子咬住（0.4 秒）/ fly 横着飞 / down 往下放 / land 触手踩到地、膝弯下去（down 落到离地 8 像素就换 land，同时把 player.position 直接放到地面上，差的 8 像素画在图里了）
func hooked(stage: String) -> void:
	_ask = "hook"
	if stage == _stage and _ride == "hook": return
	_stage = stage
	_ride_t = 0.0

## 被吹落地，每个物理帧叫一次，第一次叫算落地那一刻，不叫就收：往背后仰过去、弹回来坐住、扶正帽子、站起来，一共 1.2 秒。
## 想提前起来（按了键）就把她放下（player.carried = false），她当场接着站直；头 0.4 秒还仰在地上，别放。
## 身子往背后滚（player.facing 不变），脚底在 player.feet()。前 0.4 秒往背后滑十几像素更像真的，不滑也行
func tumbled() -> void:
	_ask = "tumble"

## 被浪卷着，每个物理帧叫一次，不叫就收，player.carried 要是 true。stage：
## roll 在水里打滚、伸手够漂走的帽子，1.2 秒一圈，循环 / hop 甩上石墩，0.3 秒，抓住帽子扣回头上 / lie 趴着喘，循环 / up 甩水、扶正帽子、站起来，1 秒整。
## 不叫 hop，从 roll 直接到 lie 也行。脚底在 player.feet()，水由外头盖在她前面。按 player.facing = 1 画的，人往西走
func washed(stage: String) -> void:
	_ask = "wash"
	if stage == _wash and _ride == "wash": return
	_wash = stage
	_ride_t = 0.0

## 站着被大耳朵往里吸，每个物理帧叫一次，不叫就收：大衣下摆和帽檐往脸朝着的那边飘，一只手按帽子。要站在地上、没被带着走
func sucked() -> void:
	_sucked = true

## 钩子该咬在哪（世界坐标）：后领
func nape() -> Vector2:
	return player.feet() + Vector2(-14 * player.facing, -38)

# ---------------------------------------------------------------- 三套画好的姿势，一格一格放，永远 0.1 秒一格
func _riding(dt: float) -> bool:
	var kind := _ask if player.carried and state == FREE else ""
	_ask = ""
	if kind != "" and _ride_img == null:
		if not ResourceLoader.exists(RIDE): return false
		_ride_img = _rgba(load(RIDE))
		_ride_book = JSON.parse_string(FileAccess.get_file_as_string(RIDE_BOOK))
		for i in 3: _ride_tex.append(ImageTexture.create_from_image(Image.create_empty(SIZE.x, SIZE.y, false, Image.FORMAT_RGBA8)))
		_behind.texture = _ride_tex[1]
		_ahead.texture = _ride_tex[2]
	if kind != _ride:
		if (_ride == "tumble" or _ride == "wash" and _wash == "up") and _spr.texture == _ride_tex[0]: b.rise()      # 没放完就按键起来了：从坐低的样子接着站直
		_ride = kind
		_ride_t = 0.0
		_beat = -1
		_press = 0.0
		_late = Vector4.ZERO
		if kind == "":
			_behind.hide()
			_ahead.hide()
			if _spr.texture == _ride_tex[0]: _spr.texture = _vp.get_texture()
	if kind == "": return false
	_ride_t += dt
	var n := int(_ride_t / MS + 0.001)
	if kind == "tumble" and n >= TUMBLE.size():                          # 图放完了：剩下的是她自己站直
		if _spr.texture == _ride_tex[0]:
			_spr.texture = _vp.get_texture()
			b.rise()
		return false
	var first: Dictionary = _ride_book.first
	var at := (player.feet() as Vector2).round()
	if kind == "hook":
		at = Vector2(b.px, b.py)
		var i := mini(n, 3) if _stage == "bite" else 4 + n % 6 if _stage == "fly" else 16 + mini(n, 3) if _stage == "land" else 10 + n if n < 2 else 12 + (n - 2) % 4
		_lay(0, int(first.hook) + i, player.facing < 0)
	elif kind == "tumble": _lay(0, int(first.tumble) + int(TUMBLE[n]), player.facing < 0)
	elif kind == "wash":
		var i := n % 12 if _wash == "roll" else 12 + mini(n, 2) if _wash == "hop" else 15 + n / 3 % 4 if _wash == "lie" else 19 + mini(n, 9)
		_lay(0, int(first.wash) + i, player.facing < 0)
	elif kind == "sack":
		_press = move_toward(_press, _sack.y, dt / 0.2)
		var v := n / 3 % 2 if _press < 0.25 else 2 if _press < 0.75 else 3 + n / 3 % 2
		var i := int(first.get("sack_bowl", first.sack) if _cup_i >= 0 else first.sack) + (roundi(_sack.x * 10.0) * 5 + v) * 2
		_lay(1, i, false)
		_lay(0, i + 1, false)
	else:                                                    # 筐荡过去，身子晚一点到，帽子再晚一点
		var want := clampf(-_seat.y * 0.09, -3.0, 3.0)
		_late.y += ((want - _late.x) * 90.0 - _late.y * 9.0) * dt
		_late.x = clampf(_late.x + _late.y * dt, -3.0, 3.0)
		_late.w += ((_late.x - _late.z) * 70.0 - _late.w * 6.0) * dt
		_late.z = clampf(_late.z + _late.w * dt, -5.0, 5.0)
		if n != _beat:
			_beat = n
			_sit = Vector2i(roundi(_late.x), clampi(roundi(_late.z - _late.x), -2, 2))
		var rx: Array = _ride_book.rx
		var k := 0
		for j in rx.size(): if absf(float(rx[j]) - _seat.x) < absf(float(rx[k]) - _seat.x): k = j
		_rx = k
		if _cup_i >= 0 and first.has("sit_bowl"):            # 端着碗：碗搁在筐沿上，压着它不让洒，不往回缩
			_lay(0, int(first.sit_bowl) + k * 21 + (_sit.x + 3) * 3 + clampi(_sit.y, -1, 1) + 1, false)
			_lay(2, int(first.out_bowl) + k * 4 + n / 3 % 4, false, _rim)
		elif _seat.z > 0.02:
			var p := 0 if _seat.z < 0.5 else 1
			_lay(0, int(first.sit_in) + k * 2 + p, false)
			_lay(2, int(first.out_in) + k * 2 + p, false, _rim)
		else:
			_lay(0, int(first.sit) + k * 35 + (_sit.x + 3) * 5 + _sit.y + 2, false)
			_lay(2, int(first.out) + k * 4 + n / 3 % 4, false, _rim)
	_vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	_shade.hide()
	_fake.hide()
	_spr.texture = _ride_tex[0]
	_spr.position = at - FOOT - _me() + Vector2(float(_ride_flip), 0)
	_spr.show()
	_behind.visible = kind == "sack"
	_ahead.visible = kind == "sit"
	for s: Sprite2D in [_behind, _ahead]:
		s.position = _spr.position
		s.material = _spr.material
	return true

## 把第 i 格贴到 184×150 的画布上：which 0 身子 1 后头 2 前头。朝左就翻过来，脚心那一列差一格，_riding 里补。
## rim：筐右沿比中线低几像素。手和触手搭在沿上，沿歪多少它们一列一列跟着高低（和 lift.gd 画筐是同一个算法）
func _lay(which: int, i: int, flip: bool, rim := 0.0) -> void:
	if which == 0 and flip != _ride_flip:
		_ride_flip = flip
		_ride_now[0] = -1
	var tip := clampi(roundi(rim * 4.0), -31, 31)
	if _ride_now[which] == i * 64 + tip + 32: return
	_ride_now[which] = i * 64 + tip + 32
	var c: Array = _ride_book.cells[i]
	var im := Image.create_empty(SIZE.x, SIZE.y, false, Image.FORMAT_RGBA8)
	var from := 0
	while from < int(c[2]):
		var dy := _rim_at(int(c[4]) + from, tip)
		var to := from + 1
		while to < int(c[2]) and _rim_at(int(c[4]) + to, tip) == dy: to += 1
		im.blit_rect(_ride_img, Rect2i(int(c[0]) + from, int(c[1]), to - from, int(c[3])), Vector2i(int(c[4]) + from, int(c[5]) + dy))
		from = to
	if flip: im.flip_x()
	_ride_tex[which].update(im)

## 画布第 x 列的筐沿，比她坐的那儿低几格
func _rim_at(x: int, tip: int) -> int:
	return roundi(tip / 4.0 * (roundf(_seat.x) + x - FOOT.x) / 28.0) - roundi(tip / 4.0 * _seat.x / 28.0) if tip != 0 else 0

func held(anim: String, i: int) -> Vector2:
	_pose = [anim, i]
	return held_at(anim, i)

func held_at(anim: String, i: int) -> Vector2:
	var g: Array = GRIP[anim]
	return Vector2(float(g[posmod(i, g.size())][0]), float(g[posmod(i, g.size())][1]))

func let_go() -> void:
	if state != FREE: return
	b.land(200.0)

## 进出门：touch 近处那条搭着门沿 / fold 弯着腰从洞里过 / out 出来了直起腰 / "" 完了。
## high = 门洞顶离脚底几像素，每帧给（touch 的时候就给，一按就开始弯）：放得下多高就弯到多高，弯到底 0.2 秒，直起来 0.3 秒。不给就按 i：0 站直、1～3 越来越低
func door_pose(pose: String, _k: float, i := 0, wide := 64.0, high := -1.0) -> bool:
	if pose == "touch" and _door != "touch": _door_was = 0.0
	_door = pose
	_door_to = [0, 1, 3, 5][clampi(i, 0, 3)] if pose in ["fold", "out"] else 0
	if pose != "" and high >= 0.0:
		_door_to = stoop(high)
	_door_wide = clampf(wide / 60.0, 0.35, 1.0) if pose == "fold" else 1.0
	return true

## 头顶上只有 high 这么高，要弯到第几格
func stoop(high: float) -> int:
	var i := 0
	while i < STOOP.size() - 1 and float(STOOP[i]) > high: i += 1
	return i

## 进了屋，腰直起来了没有（窑里的是摊平了没有）
func risen(high: float) -> bool:
	return b.flat >= 1.0 or b.flat <= 0.0 and _door_i == 0 and stoop(high) == 0

# ---------------------------------------------------------------- 交给着色器
func _put(c: ColorRect, d: Dictionary) -> void:
	if c == _front: _front_new = true
	if c == _coat and d.has("cell"):
		if not d.has("tag"): d.merge({"tag": 0.0, "collar": 0.0})      # 别的姿势照原图
		_cell_now = d["cell"]
		_place_now = d["place"]
	for k: String in d: c.material.set_shader_parameter(k, d[k])

## 这个节点这一帧在哪。上下由 player 刚写好；左右不算：那是门、棚子后来加的，桥往下沉也是后来加的，画要跟着它们一起挪
func _me() -> Vector2:
	return player.position + Vector2(0, position.y)

func _show() -> void:
	var lash: bool = b.cord != Vector2.ZERO and b.mode == "curl" and _fake.visible
	_lash.visible = lash
	var draw := lash or _spr.visible and _spr.texture == _vp.get_texture()
	_vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS if draw else SubViewport.UPDATE_DISABLED
	_shade.visible = _spr.visible
	if not draw: return
	if lash:
		_lash.texture = _vp.get_texture()
		_lash.material = _spr.material
		_lash.position = Vector2(b.px, b.py) - FOOT - _me()
	else: _spr.position = Vector2(b.px, b.py) - FOOT - _me()
	var climb := b.mode == "climb"
	var curl := b.mode == "curl"
	var f := b.facing
	var left := int(f < 0)
	var x := 51.0 if f < 0 else 54.0
	# 触手
	var tug: bool = not _path.is_empty() and b.mode == "ground" and b.flat <= 0.02 and (_door_i == 0 or _haul_low and _door_i == SQUAT)
	var roll: bool = _door_i >= 5 and b.mode == "ground" and not (tug and _haul_k > 0.5)                  # 最矮的门洞：卷成三个圆卷
	if roll: b.rolls()
	_props.clear()
	if curl:
		_lean_at = INF
		_prop()
	for l in b.legs:
		var thin: float = (2.1 if l.i == 4 else 1.6) if climb else 1.15 if l.i == 5 and _pick >= 0.0 else 1.8 if l.i == 5 and not _path.is_empty() and b.mode == "ground" else _props.get(l.i, 1.0)      # 拽着、够着的那条使着劲，尖儿也粗一点
		var long: float = b.tube(l, _data, thin)
		var where := 0.0
		if roll or b.squat > 0.0: where = 3.0
		elif _rest_cell.x >= 0.0 and _push_k <= 0.0: where = 1.0      # 衣摆窄，触手的根别从边上冒出来
		elif l.i == 5 and b.press: where = 4.0
		elif l.i == 5 and (_up_k > 0.0 or _toss_k > 0.0 or _tend_on) and not _path.is_empty(): where = 3.0
		elif _clay > 0 and _haul_k > 0.0 and l.i != 5: where = 1.0
		elif _stuck_i >= 0 or _push_k > 0.0 and l.i not in [2, 5] or _toss_k > 0.0 and l.i != 5: where = 1.0      # 往后蹬着地的几条，根不许从大衣后头冒出来
		elif climb or b.mode == "hang" or (_door_i > 0 or _suck > 0.0) and not curl: where = 1.0
		elif curl: where = 1.0 if b.curl_e < 0.1 and b.flat < 0.5 else 3.0 if l.far else 2.0
		elif l.i == 5 and b.grab != Vector2.INF: where = 4.0
		if curl and (_tub_on and l.i in [3, 5] or l.hold > 0.0 or _props.get(l.i, 1.0) > 1.25): where = 3.0
		if where == 0.0 and b.mode == "ground": b.under_hem(l, _data)
		_data[SIZE.x * 2 + l.i] = Vector4(float(l.far), long, where, 0.0 if lash and l.i in [1, 4] else 1.0)
		var a := Vector2(INF, INF)
		var z := Vector2(-INF, -INF)
		for j in BODY.P:
			var p := _data[l.i * BODY.P + j]
			a = a.min(Vector2(p.x, p.y) - Vector2(p.z, p.z))
			z = z.max(Vector2(p.x, p.y) + Vector2(p.z, p.z))
		_data[SIZE.x * 2 + 6 + l.i] = Vector4(floorf(a.x), floorf(a.y), ceilf(z.x), ceilf(z.y))
	var hem := b.hem()
	var down := maxf(b.curl_e if curl else 0.0, b.flat)         # 压低了几成
	if curl: hem = FOOT.y + roundf(b.curl_gy * b.curl_e) + roundf(lerpf(-13.0, -1.0, down))
	var dip: bool = _pick >= 0.0 and _pick_at.y > b.pos.y + 3.0 and not _path.is_empty()      # 触手伸到岸沿底下、水里去捞，别在地面那儿切断
	var cut: bool = not climb and not curl and not dip and not (b.over and b.legs.any(func(l: BODY.Leg) -> bool: return l.st != BODY.GRIP))
	_lean_at = INF
	for i in SIZE.x:
		var g := b.floor_at(b.px - FOOT.x + i)
		var d := _drop_at(i - int(FOOT.x)) if down > 0.0 else 0
		var rope: float = g - b.py + FOOT.y if b.roped(b.px - FOOT.x + i) and g != INF else 999.0
		_data[SIZE.x + i] = Vector4(g - b.py + FOOT.y if g != INF and rope == 999.0 else 999.0, roundf(d * b.curl_e) if curl else 0.0, roundf(d * down), rope)
	if climb:
		var n := 0
		for y in b.rungs:
			if absf(y - b.py) >= 60.0 or n >= 12: continue
			_data[SIZE.x * 2 + 12 + n] = Vector4(roundf(y) - b.py + FOOT.y, 0, 0, 0)
			n += 1
		for i in range(n, 12): _data[SIZE.x * 2 + 12 + i] = Vector4(-999, 0, 0, 0)
	_data_tex.update(_data_image())
	var both := {"hem": hem, "cut": cut}
	_over.visible = curl or b.grab != Vector2.INF and _pick < 0.0 and not (_clay > 0 and _haul_k > 0.0)      # 扶着泥：触手在两只手后头
	_thing.visible = _thing_at != Vector2.INF and b.mode == "ground" and b.flat <= 0.02
	if _thing.visible:
		var from := (_tend_cut.size * _thing_part.position).round()
		var size := (_tend_cut.size * _thing_part.end).round() - from
		_thing.region_rect = Rect2(_tend_cut.position + from, size)
		_thing.position = (_thing_at - _tend_cut.size / 2.0).round() + from - Vector2(b.px, b.py) + FOOT
		_thing.visible = size.x >= 1.0 and size.y >= 1.0
	_show_waiting()
	_put(_under, both)
	_put(_under, {"last": 3 if curl else 5 if _over.visible else 6, "order_a": Vector4(0, 1, 2, 4 if climb else 3), "order_b": Vector2(3 if climb else 4, 5)})
	if climb:
		_put(_under, {"ladder": Vector4(roundf(b.lx) - b.px + FOOT.x, b.half, 0, 1)})
	else: _put(_under, {"ladder": Vector4.ZERO})
	if _over.visible:
		_put(_over, both)
		_put(_over, {"first": 3 if curl else 5, "last": 6})
	# 大衣
	_coat.visible = not climb
	_arms.visible = climb
	_front_new = false
	_front.visible = curl or b.flat > 0.02 or _open_k >= 1.0 or _tend_cell.x >= 2.0 and _tend_cell.y == 14.0 and _open_k <= 0.0 or tug and (_haul_k > 0.5 and not _haul_let or _toss_k > 0.5 and _toss > 0.76)
	if lash:
		for c: CanvasItem in [_coat, _arms, _front]: c.hide()
	elif climb: _show_arms(x, left)
	elif b.mode == "hang": _show_caught(x, left)
	elif curl:
		var n := maxi(roundi(clampf(b.curl_k, 0.0, 1.0) * 13.0), roundi(minf(b.flat * 1.5, 1.0) * 8.0))
		var wide := b.flat * (1.0 - clampf(b.curl_k * 3.0, 0.0, 1.0))      # 摊平着缩起来：衣摆先收回来
		var part := clampf(b.curl_k, 0.0, 1.0) * 13.0 - n         # 两格之间差得多的，补上中间的高低，不一跳十格
		var next := clampi(n + int(signf(part)), 0, 13)
		var mid := roundf(absf(part) * (SINK[next] - SINK[n])) if absf(part) <= 0.5 and n < 14 else 0.0
		_show_low(Vector2(x, 30.0 + roundf(b.curl_gy * b.curl_e) + mid), left, n, wide, 0.0)
	elif b.flat > 0.02:
		_anim += get_physics_process_delta_time()
		var n := roundi(minf(b.flat * 1.5, 1.0) * 8.0)
		if b.flat >= 1.0: n += roundi(sin(b.walked * 0.11))              # 一伸一缩
		var trail := _behind_her()
		if _spin >= 0.0:                                     # 掉头：拖在后头的大衣先收拢，翻过去，再往另一边摊开
			var q := _spun("站")
			x = q[1]
			left = q[2]
			f = q[0]
			trail = minf(trail, 0.55 + 0.4 * absf(1.0 - 2.0 * _spin / SPIN))
		_show_low(Vector2(x, 30.0 + roundf(b.bob * 0.5)), left, n, minf(b.flat, trail), roundf(b.flat * (3.0 if absf(b.vel) > 8.0 else 1.0)) * f)
	elif _lit_i >= 0 and b.mode == "ground": _show_still(Vector2(_lit_i, 15), Vector3(x, 30.0, left), 0.0)
	elif _rest_cell.x >= 0.0 and _push_k <= 0.0 and _cup_i < 0 and b.mode == "ground": _show_still(_rest_cell, Vector3(x, 30.0, left), b.hem_x * f)
	elif _twist_i >= 0: _show_still(Vector2(_twist_i, 13), Vector3(x, 30.0, left), 0.0)
	elif _cup_i >= 0 or _wave >= 0.0 or _open_k > 0.0 or _no >= 0.0: _show_handling(x, left)
	elif _tend_cell.x >= 0.0 and b.mode == "ground": _show_tend(x, left)
	elif _door_i > 0 and _door_i < 5 and _spin >= 0.0 and b.mode == "ground" and not (tug and _haul_k > 0.5): _show_still(_shy_cell(SPIN_LOW + Vector2(_door_i, 0)), Vector3(_spun("站")[1], 30.0, _spun("站")[2]), 0.0)
	elif _door_i > 0 and b.mode == "ground" and not (tug and _haul_k > 0.5): _show_still(_shy_cell(Vector2(_door_i - 1, 7)), Vector3(x, 30.0, left), 0.0)
	elif _suck > 0.0 and b.mode == "ground": _show_still(Vector2(6 + int(_suck / MS) % 4, 7), Vector3(x, 30.0, left), 0.0)
	elif _stuck_i != -9 and b.mode == "ground": _show_still(Vector2(_stuck_i, 29) if _stuck_i >= 0 else _stuck_up, Vector3(x, 30.0 - (b.tuck if _stuck_i >= 0 else 0.0), left), 0.0)
	elif tug and _haul_k > 0.5: _show_haul(x, left)
	elif tug and _toss_k > 0.5: _show_toss(x, left)
	elif tug and _push_k > 0.4 and _rest_cell.x >= 0.0: _show_still(_rest_cell, Vector3(x, 30.0 - b.tuck, left), 0.0)
	elif tug and _push_k > 0.4: _show_still(_shy_cell(Vector2(clampi(roundi(_strain() + _shove() * (1.0 + _strain())), 0, 3), 9)), Vector3(x, 30.0 - b.tuck, left), 0.0)
	elif tug and _up_k > 0.3: _show_still(Vector2(8 if _up_k < 0.8 else 9, 8), Vector3(x, 30.0 - b.tuck, left), 0.0)
	else: _show_coat(x, left)
	_between()
	if not _front_new: _front.hide()                         # 这一格没人动过它：上一个姿势的手，不许留着
	_shadow_spots()

## 身后离窑头的墙还有多远，披风就摊几成：全摊开往后拖 34 格，少一档 25，再少一档 16
func _behind_her() -> float:
	var far := b.pos.x - _ends.x if b.facing > 0 else _ends.y - b.pos.x
	return 1.0 if far >= 36.0 else 0.8 if far >= 27.0 else 0.6

## 压低了的样子：n = 缩成一团的第几格；wide = 大衣摊开几成；ahead = 脑袋往前探几格
func _show_low(at: Vector2, left: int, n: int, wide: float, ahead: float) -> void:
	var still := {"sway": 0.0, "push": Vector2.ZERO, "puff": 0.0, "lean": 0.0, "sit": 0.0, "hat": Vector2.ZERO}
	_put(_coat, still)
	_put(_front, still)
	var cell := Vector2(n, 2)
	var front := _spin >= 0.0 and _spin < SPIN * 0.5 - 0.001 and b.mode != "curl" and n >= 7 and n <= 9      # 贴着地掉头：前一半头转正
	if wide >= 0.9: cell = Vector2(2 + posmod(int(b.walked / 6.0 + _anim * 4.0), 8), 4)
	elif wide > 0.7: cell = Vector2(1, 4)
	elif wide > 0.5: cell = Vector2(0, 4)
	_put(_coat, {"cell": cell, "place": Vector3(at.x, at.y, left), "bend": 1.0})
	var head := Vector2(n, 3) if not front else Vector2(n - 3, 15)
	if _nap_t > 0.0:                                         # 睡着：帽子拉下来，喘气一上一下
		head = Vector2(9 + mini(int(_nap_t / MS), 4), 11)
		if _nap_t > 0.6 and sin((_nap_t - 0.6) * 1.8) > 0.0: at.y -= 1.0
	_put(_front, {"cell": head, "place": Vector3(at.x + ahead, at.y, left), "bend": 1.0 - 0.6 * _propped() if b.mode == "curl" else 0.5})      # 台阶上帽子和脸大致放平

func _show_coat(x: float, left: int) -> void:
	_anim += get_physics_process_delta_time()
	if int(_anim / MS) != int((_anim - get_physics_process_delta_time()) / MS): _loose = Vector3(b.hem_x, roundf(_tag_x), _neck_x)
	var i := int(_anim / 0.2)
	var fr := 6 if i % 19 == 18 else i % 6
	if b.mode == "air": fr = 7 if b.puff > 0.5 else 0
	elif absf(b.vel) > 8.0:
		if _pace_from < 0.0: _pace_from = b.walked - 14.0
		_pace = 7 + int((b.walked - _pace_from) / 14.0) % 8
		_settle_t = 0.0
		fr = _pace
	else:
		_pace_from = -1.0
		if _settle_t < MS and SETTLE.has(_pace): fr = SETTLE[_pace]
		_settle_t += get_physics_process_delta_time()
	var sit := roundi(b.sit)
	var rows := PackedFloat32Array()
	for k in clampi(sit, 0, 7): rows.append(FOLD[k])
	rows.sort()
	while rows.size() < 7: rows.append(999.0)
	var f := float(b.facing)
	var cell := Vector2(fr, 0)
	if fr < 7 and _up >= 1.5: cell = Vector2(8 + i % 6, 1)
	elif fr < 7 and _up >= 0.5: cell = Vector2(5 + i % 6 / 2, 1)
	if b.roped(b.pos.x) and b.mode == "ground":              # 走绳子：胳膊张开找平衡；绳子在晃就蹲低
		if int(_anim / MS) != int((_anim - get_physics_process_delta_time()) / MS): _tilt = roundi(b.tilt * 2.0)
		cell = Vector2(5 + _tilt, 6) if b.brace < 0.5 else Vector2(9 + roundi(sin(_anim * 9.0)), 6)
	var turning := _spin >= 0.0
	if cell.y == 0.0 and _head_row() > 0: cell.y = _head_row()
	if not turning: cell = _shy_cell(cell)
	if turning:
		var q := _spun("绳" if cell.y == 6.0 else "站")
		f = q[0]
		x = q[1]
		left = q[2]
		cell = q[3]
	_put(_coat, {"place": Vector3(x, 30.0 + roundf(b.bob), left), "cell": cell, "bend": 0.0, "sway": _loose.x * f, "collar": 0.0 if turning else roundf(_loose.z * f), "tag": _loose.y * f, "push": b.push if f > 0.0 else Vector2(b.push.y, b.push.x),
		"puff": 0.0 if b.puff <= 0.3 else 1.0 if b.puff <= 0.7 else 2.0, "lean": roundf(b.lean * f), "sit": float(maxi(sit, 0)), "hat": Vector2(roundf(b.hat_x * f), roundf(b.hat) + (3.0 if turning and _shy >= 0.0 else 0.0)), "fold": rows})

## 被抓着：大衣翻上去的那几格（第 5 行）。帽子有手按着，不自己晃
func _show_caught(x: float, left: int) -> void:
	var t := b.hung
	var i := 0
	if _scruff: i = 8 + int(t / 0.2) % 2 if t < 0.8 else 10 if t < 1.0 else 11 + int((t - 1.0) / 0.2) % 4
	else: i = int(t / 0.1) if t < 0.2 else 2 + int((t - 0.2) / 0.1) % 6
	var cell := Vector2(i, 5)
	if not _scruff and t < 0.5 and SHEET.get_height() >= 1900: cell = Vector2([3, 4, 5, 9, 10][mini(i, 4)], 21)      # 刚吸住：眼睛睁圆
	_show_still(cell, Vector3(x, 30.0, left), b.hem_x * b.facing if _scruff and t >= 1.0 else 0.0)

## 整格照放，只有下摆能甩
## 换姿势时中间垫一格（0.1 秒），手和帽子不一下子跳过去。只换画，时间、碰撞、触手都不等它
const CROUCH := Vector2(6, 17)            # 半蹲，站和蹲到底的正中间
const BETWEEN := {"站灯": [Vector2(0, 17)], "捧灯": [Vector2(0, 17)], "抱灯": [Vector2(0, 17)], "推灯": [Vector2(3, 17)], "听灯": [Vector2(5, 17)], "低灯": [Vector2(2, 17)],
	"站捧": [Vector2(1, 17)], "捧站": [Vector2(1, 17)], "站抱": [Vector2(0, 26)], "抱站": [Vector2(0, 26)], "站推": [Vector2(1, 17), Vector2(3, 17)], "推捧": [Vector2(3, 17)],
	"站低": [Vector2(2, 17)], "低站": [Vector2(2, 17)], "捧低": [Vector2(2, 17)], "低捧": [Vector2(2, 17)], "抱低": [Vector2(2, 17)], "低抱": [Vector2(1, 17)],
	"站深": [Vector2(2, 17), CROUCH, Vector2(7, 10)], "深站": [Vector2(7, 10), CROUCH, Vector2(2, 17)], "捧深": [CROUCH], "深捧": [Vector2(7, 10), CROUCH], "深灯": [Vector2(7, 10), CROUCH], "灯深": [CROUCH], "深抱": [Vector2(7, 10), CROUCH],
	"开深": [Vector2(2, 17), CROUCH, Vector2(7, 10)], "开低": [Vector2(2, 17), CROUCH], "开推": [Vector2(1, 17), Vector2(3, 17)],
	"拽低": [Vector2(1, 17), CROUCH, Vector2(7, 10)], "拧低": [Vector2(2, 17), CROUCH, Vector2(7, 10)], "推够": [Vector2(3, 17), Vector2(1, 17)],
	"蹲弯": [Vector2(9, 10)], "放弯": [Vector2(9, 10)], "放站": [Vector2(9, 10), CROUCH],
	"站拽": [Vector2(1, 17)], "拽站": [Vector2(1, 17)], "推抱": [Vector2(3, 17)], "够抱": [Vector2(4, 17)], "够站": [Vector2(2, 27)], "够捧": [Vector2(4, 17)], "够灯": [Vector2(4, 17)],
	"站听": [Vector2(5, 17)], "听站": [Vector2(5, 17)], "听捧": [Vector2(5, 17)], "拧站": [Vector2(1, 17)], "拧灯": [Vector2(1, 17)],
	"站甩": [Vector2(2, 27)], "甩站": [Vector2(2, 27)], "松站": [Vector2(4, 17)], "弯站": [Vector2(1, 28)], "吸站": [Vector2(1, 28)], "推站": [Vector2(1, 17)], "重站": [Vector2(3, 17), Vector2(1, 17)],
	"半站": [Vector2(2, 17)], "矮站": [CROUCH, Vector2(2, 17)], "顶站": [Vector2(0, 28)], "底站": [Vector2(4, 17)], "底跳": [Vector2(4, 17)], "低跳": [CROUCH, Vector2(2, 17)], "半跳": [Vector2(2, 17)], "矮跳": [CROUCH, Vector2(2, 17)], "眉站": [Vector2(0, 29), Vector2(1, 17)]}      # 重：使着劲推的　半、矮：蹲下捡到一半走开　顶、底：刚从梯子头上、梯子脚下来　跳：起跳，人已经在半空

## 拉开大衣一共 0.25 秒，不另外多垫：头一格看刚才在做什么，接着 GRAB 是两只手刚把衣襟往外带、衣摆还合着
const GRAB := Vector2(7, 17)
const COAT_IN := {"深": [Vector2(7, 10), CROUCH], "低": [Vector2(2, 17)], "推": [Vector2(3, 17)], "抱": [Vector2(1, 17)], "捧": [Vector2(1, 17)]}
const HEM_LOW := [1, 1, 4, 2, 2, 2, 6]      # 第 17 行每一格衣摆低几格，触手的根跟着

func _kind_of(c: Vector2) -> String:
	if _open_k > 0.0: return "开"
	if c.y == 25.0: c = FEAR[int(c.x)]
	var r := int(c.y)
	if r == 27 and c.x >= 8.0: c = SPILT[int(c.x) - 8]
	elif r == 27: return "站" if c.x == 2.0 or c.x == 4.0 or c.x == 6.0 else "歇"
	r = int(c.y)
	if r == 26: return "站" if c.x < 2.0 or c.x == 3.0 else "低" if c.x == 2.0 else "捧" if c.x >= 9.0 and c.x < 13.0 else "推" if c.x >= 13.0 else "歇"
	if r == 29: return "矮" if c.x >= 5.0 and c.x < 10.0 else "推"
	if r <= 1 or r >= 18 and r <= 20: return "站"
	if r == 21: return "捧"
	if r == 24 and c.x >= 12.0: return "低"
	if r == 14 and c.x >= 8.0: return "弯"
	if r == 24: return "站" if c.x < 5.0 else "推" if c.x < 9.0 else "抱"
	if r == 22: return "站" if c.x < 8.0 else "推"
	if r == 23: return "抱" if c.x < 3.0 else "捧" if c.x < 8.0 else "拽"      # 12、13 是咬牙拽
	if r == 7: return "弯" if c.x < 6.0 or c.x >= 10.0 else "吸"
	if r == 4 and c.x >= 10.0: return "站" if c.x < 12.0 else "捧"
	if r == 8: return "拽" if c.x < 4.0 else "够" if c.x in [8.0, 9.0] else "放" if c.x == 14.0 else "蹲" if c.x >= 10.0 else ""
	if r == 9: return "推" if c.x < 4.0 else "甩" if c.x < 8.0 else ""
	if c == CROUCH: return "半"
	if r == 10 and c.x < 12.0: return "深" if c.x in [8.0, 9.0] else "低" if c.x in [6.0, 7.0] else "捧"
	if r == 11 or r == 12: return "开"
	if r == 13: return "拧"
	if r == 14: return "站" if c.x < 2.0 else "抱"
	if r == 15 and c.x >= 7.0: return "低"
	if r == 15: return "灯" if c.x < 3.0 else "松"
	if r == 16 and c.x in [7.0, 8.0, 9.0]: return "听"
	return ""

## 垫的这格衣摆低几格，触手的根跟着
func _hem_of(c: Vector2) -> float: return 4.0 if c.y == 10.0 else float(HEM_LOW[int(c.x)]) if c.y == 17.0 else 1.0 + 2.0 * c.x if c.y == 28.0 and c.x < 2.0 else 0.0 if c.y == 29.0 else 1.0

## 垫的这格自己画着蹲多低。推东西、递接东西的时候是外头慢慢放低的，跟着外头走
func _own_low() -> bool:
	return not _mids.is_empty() and _pay < 0.0 and _push_k <= 0.0

func _between() -> void:
	var now := _kind_of(_cell_now) if _coat.visible and b.mode == "ground" and b.flat <= 0.02 else ""
	if b.mode == "curl" and b.curl_k < 0.2: now = "站"       # 从罐子变回来，快站直了
	if b.mode == "climb": now = "底"
	var was := _cell_was
	_cell_was = _cell_now
	if now != _kind:
		var key := _kind + now
		if key == "低站" and (was.y == 24.0 or was == Vector2(7, 10)): key = "矮站"
		elif key == "推站" and was.y == 29.0 and was.x >= 10.0: key = "眉站"
		elif key == "推站" and was.x >= 2.0: key = "重站"
		elif now == "" and b.mode == "air": key = _kind + "跳"
		var on: bool = not _mids.is_empty() and _kind + now in ["低深", "深低"]      # 接着往下蹲，没垫完的照垫
		if not on: _mids = BETWEEN.get(key, []).duplicate() if not (_lift >= 0 and _kind in ["低", "深", "捧"]) else []      # 搬着东西不垫：手得跟着东西走
		if SHEET.get_height() < 2204: _mids = _mids.filter(func(c: Vector2) -> bool: return c.y < 26.0)      # 新图还没导入，后几行是空的
		if not on: _mid_t = 0.0
		if _lift >= 0 and now == "深" and _work_t < 0.1: _mids = BETWEEN["站深"].duplicate()      # 不管刚才在做什么，搬坯都这样蹲下去
		if _cup == "up" and _cup_i >= 0 and now == "深": _mids = [CROUCH, Vector2(7, 10)]      # 碗在地上等着，手 0.2 秒要到
		_kind = now
	if _door_i > 0 and _kind != "弯": _mids = []             # 顶矮，不许站起来
	if absf(player.velocity.x) > 40.0 and _mids.size() > 2: _mids = _mids.slice(-2)      # 走开了，别弯着腰滑出去；只留一格的话，帽子一下跳十八格
	if _mids.is_empty(): return
	_show_still(_mids[0], Vector3(_place_now.x, 30.0 - maxf(b.tuck, 0.0), _place_now.z) if _own_low() else _place_now, 0.0)
	_front_new = false
	_mid_t += get_physics_process_delta_time()
	if _mid_t >= MS - 0.001:
		_mids.pop_front()
		_mid_t = 0.0

func _show_still(cell: Vector2, place: Vector3, sway: float) -> void:
	_put(_coat, {"place": place, "cell": cell, "bend": 0.0, "sway": sway, "push": Vector2.ZERO, "puff": 0.0, "lean": 0.0, "sit": 0.0, "hat": Vector2.ZERO})

## 往后仰着拽：身子一格，攥着触手的手另一格画在触手前头
func _show_haul(x: float, left: int) -> void:
	var i := clampi(roundi(_haul_lean), 0, 3)
	if _clay > 0:                                            # 扶着泥：两只手在前头护着，不攥触手
		_show_still(_shy_cell(Vector2(11 if _clay == 2 else 10, 10)), Vector3(x, 30.0 - b.tuck, left), 0.0)
		_front.hide()
		return
	var hand := Vector2(i + 10, 9) if _haul_low else Vector2(i + 4, 8)
	_show_still((Vector2(i + 10, 23) if i >= 2 and not _haul_low and _shy < 0.0 and SHEET.get_height() >= 1900 else _shy_cell(Vector2(i + 10 if _haul_low else i, 8))) if not _haul_let else Vector2(14, 8), Vector3(x, 30.0, left), 0.0)
	_put(_coat, {"hat": Vector2(roundf(_haul_late), 0.0)})
	_put(_front, {"place": Vector3(x, 30.0, left), "cell": hand, "bend": 0.0, "sway": 0.0, "push": Vector2.ZERO, "puff": 0.0, "lean": 0.0, "sit": 0.0, "hat": Vector2.ZERO})

func _show_toss(x: float, left: int) -> void:
	var i := 0 if _toss < 0.38 else 1 if _toss <= 0.76 else 2 if _tug() < 0.5 else 3
	var place := Vector3(x, 30.0 - b.tuck, left)
	_show_still(Vector2(4 + i, 9), place, 0.0)
	if i > 1: _put(_front, {"place": place, "cell": Vector2(6 + i, 9), "bend": 0.0, "sway": 0.0, "push": Vector2.ZERO, "puff": 0.0, "lean": 0.0, "sit": 0.0, "hat": Vector2.ZERO})

func _show_arms(x: float, left: int) -> void:
	var near: PackedVector2Array = b.arm(b.hands[0])
	var far: PackedVector2Array = b.arm(b.hands[1])
	var hold := func(h: BODY.Hand) -> float: return float(h.hold and h.t >= 1.0)
	var grip := Vector3(near[13].x, near[13].y, hold.call(b.hands[0]))
	if _cup_i >= 0:                                          # 端着碗爬：近处那只手在身后托着，远处的手和触手抓梯子
		for i in 13: near[i] = Vector2(34, 39).bezier_interpolate(Vector2(27, 46), Vector2(24, 55), Vector2(18, 51), i / 12.0)
		grip = Vector3(18, 48, 0)
	elif _shy >= 0.0:                                        # 爬着被照到：近处那只手松开梯子按帽子，触手和远处的手照抓
		var up := smoothstep(0.0, 0.14, _shy) * (1.0 - smoothstep(0.0, 0.1, _shy_out))
		for i in 13: near[i] = near[i].lerp(Vector2(34, 39).bezier_interpolate(Vector2(21, 47), Vector2(18, 36), Vector2(23, 26), i / 12.0), up)
		grip = Vector3(lerpf(grip.x, 24.0, up), lerpf(grip.y, 23.0, up), 1)
	_put(_arms, {"place": Vector3(x, 30.0 + roundf(b.bob + b.breath), left), "sway": b.hem_x * b.facing, "look_up": clampi(roundi(b.look_up), 0, 2) if _shy < 0.0 else 13, "nod": clampf(roundf(b.hat), -1.0, 1.0) if b.look_up < 1.0 else 0.0,
		"near_arm": near.slice(0, 13), "far_arm": far.slice(0, 13), "near_hand": grip, "far_hand": Vector3(far[13].x, far[13].y, hold.call(b.hands[1]))})

## 离脚心 dx 的那一列，地面比脚心那列低几格
## 离脚心 dx 那一列的地比脚下低几格，不封在 7 格（宽的东西两头差得多）
func _land_at(dx: int) -> int:
	if b.roped(b.px): return 0
	var c := b.floor_at(b.px)
	var g := b.floor_at(b.px + clampi(dx, -30, 30))
	return clampi(roundi(g - c), -24, 24) if g != INF and c != INF else 0

func _drop_at(dx: int) -> int:
	if b.roped(b.px): return 0                               # 绳子上：身子是正的，不顺着坡歪
	if _lean_at != b.px: _slope()
	return clampi(roundi(_lean[clampi(dx, -30, 30) + 30] - _lean[30]), -7, 7)

# ---------------------------------------------------------------- 触手底下压着的一点暗：只画在有地的那几列，最多两行
func _shadow_spots() -> void:
	var was := _shades.duplicate()
	_shades.clear()
	if b.mode in ["ground", "curl", "hang"]:
		var dark := PackedByteArray()
		dark.resize(SIZE.x)
		for l in b.legs:
			var n := b.shape(l)
			for j in n.size():
				var i := int(n[j].x - b.px + FOOT.x)
				var g := b.floor_at(n[j].x)
				if g == INF or g - n[j].y > 4.0 or b.roped(n[j].x): continue
				for k in range(maxi(i - 2, 0), mini(i + 3, SIZE.x)): dark[k] = 1
		var i := 0
		while i < SIZE.x:
			var g := b.floor_at(b.px - FOOT.x + i)
			var k := i
			while k < SIZE.x and dark[k] == 1 and b.floor_at(b.px - FOOT.x + k) == g: k += 1
			if k > i and g != INF: _shades.append(Vector3(b.px - FOOT.x + i, g, k - i))
			i = maxi(k, i + 1)
	_shade.position = -_me()
	if was != _shades: _shade.queue_redraw()

func _draw_shade() -> void:
	for s in _shades:
		_shade.draw_rect(Rect2(s.x, s.y, s.z, 1), Color(0.20, 0.08, 0.10, 0.42))
		if s.z > 4.0: _shade.draw_rect(Rect2(s.x + 1, s.y + 1, s.z - 2, 1), Color(0.20, 0.08, 0.10, 0.22))

# ---------------------------------------------------------------- 躲
func can_hide() -> bool:
	return true

func hide_state() -> int:
	return state

func disguised() -> bool:
	return state == HIDDEN or state == CURLING and _t >= CURL

func _watched() -> bool:
	return seen_fn.is_valid() and bool(seen_fn.call())

func hide_now() -> void:
	if state != FREE: return
	_feel(player.feet() - Vector2(0, 1), true)
	if player.state == "ground": _planks(player.feet() - Vector2(0, 1))      # 桥、吊床踩着是弯的，变的东西照弯的摆
	_wire(player.feet() - Vector2(0, 1), 0.0)
	_begin_curl()
	if _watched():                  # 有人盯着：蜷一下就弹回来
		_bounce(0.0)
		return
	_finish_job()
	_lean_at = INF
	for i in MIMIC.CW: _drops[i] = _drop_at(i - MIMIC.FX)
	_pad = 0
	var land := PackedInt32Array()                           # 真的坡。身子歪不过 7 格，变成的东西要贴着地
	for i in MIMIC.CW: land.append(_land_at(i - MIMIC.FX))
	for i in MIMIC.CW: _pad = maxi(_pad, maxi(-_drops[i], -land[i]))
	var feet: Vector2 = player.feet()
	var job := player.area.mimic_source(feet) as Dictionary
	job["x"] = feet.x
	var both := _rgba(BALL)                                  # 三块：朝右缩好的她；同一个位置上整顶帽子和牌子（手没挡着的样子）；朝左缩好的她。缩好的两块就是她最后一格的样子，一个点不差，接上去不闪
	var three := both.get_width() >= MIMIC.CW * 3
	for i in 2:
		var im := both.get_region(Rect2i((2 if i == 0 and player.facing < 0 and three else i) * MIMIC.CW, 0, MIMIC.CW, MIMIC.CH))
		if player.facing < 0 and (i == 1 or not three):                     # 帽子那块翻过来，脚心还在 FX 那一列
			im.flip_x()
			var o := Image.create_empty(MIMIC.CW, MIMIC.CH, false, Image.FORMAT_RGBA8)
			o.blit_rect(im, Rect2i(0, 0, MIMIC.CW - 1, MIMIC.CH), Vector2i(1, 0))
			im = o
		job["ball" if i == 0 else "full"] = im
	job["tip"] = _rgba(TIP)
	job["tip_side"] = 1 if int(feet.x) % 2 == 0 else -1
	job["drops"] = _drops.duplicate()
	job["land"] = land
	job["pad"] = _pad
	_job_out = {}
	_job = WorkerThreadPool.add_task(_compute.bind(job, _job_out))
	_bump_t = 9.0
	state = CURLING
	_t = 0.0

func _begin_curl() -> void:
	_spin = -1.0
	_settle_t = 9.0
	if _shy >= 0.0: _peek = 0.0                               # 被照着躲起来的：变回来先往背后看一眼
	_shy = -1.0
	b.grab = Vector2.INF
	b.vel = 0.0
	b.curl_begin()
	_curl_at = player.feet() - Vector2(0, 1)
	_curled = true

func _bounce(k: float) -> void:
	state = OPENING
	_back = maxf(k, 0.35)
	_t = 0.0 if k <= 0.0 else 0.15
	_undo = 0.0
	failed.emit()

static func _rgba(t: Texture2D) -> Image:
	var im := t.get_image()
	if im.is_compressed(): im.decompress()
	im.convert(Image.FORMAT_RGBA8)
	return im

## 在后台线程里跑：只碰 Image，不碰节点和贴图
static func _compute(job: Dictionary, out: Dictionary) -> void:
	var got: Dictionary
	var flat := job.ball.duplicate() as Image                  # 帽子的透明度是 254，octo_mimic 不认，给它一张补满的
	if job.has("prop"): got = {"img": MIMIC._on_canvas(job.prop if job.has("own") else MIMIC.resize(job.prop)), "kind": "prop", "id": job.prop_id, "x": job.prop_x, "size": job.prop.get_size()}
	elif job.has("mound"): got = {"img": MIMIC._mound(job.src, job.src_off, job.x, job.ground_fn, flat, false), "kind": "ground", "x": job.x, "size": Vector2i.ZERO}
	else: got = MIMIC.grab(job.src, job.src_off, job.x, job.ground_fn, flat, job.src_repeat)
	var goal: Image = got.img
	var soft: bool = got.get("kind", "") == "ground"          # 土包跟着坡走；东西站直了，底下埋进坡里
	var aim := MORPH.aim_of(goal, job.land, soft)
	var more := 0
	for x in MIMIC.CW: more = maxi(more, maxi(job.drops[x], maxi(job.land[x], aim[x])))
	var imgs := []
	var her := []
	var steps: Array = MORPH.morph(job.ball, goal, job.get("full"))
	var lean := MORPH.tilt(goal, aim)
	for k in steps.size():
		var up := clampf(k / 9.0, 0.0, 1.0)
		imgs.append(MORPH.settle(steps[k][1], job.drops, aim, job.land, up, job.pad, more))
		if steps[k][0] == null: continue
		var part := MORPH.settle(steps[k][0], job.drops, lean, job.land, up, job.pad, more)
		if steps[k][2] >= 0: MORPH.sunk(part, imgs[-1], steps[k][2])
		var all := Image.create_empty(SIZE.x, SIZE.y, false, Image.FORMAT_RGBA8)      # 放到和小画布一样大的一张上：光、影子接着用同一份
		all.blit_rect(part, Rect2i(Vector2i.ZERO, part.get_size()), Vector2i(int(FOOT.x) - MIMIC.FX, int(FOOT.y) - MIMIC.FY - job.pad))
		her.append(all)
	out.her = her
	var ramp: Array = MIMIC.ramp(goal)
	var eye: Vector2i = MIMIC.eye_spot(goal, 13, 3)
	out.two = eye.x >= 0
	out.eye = eye if out.two else MIMIC.eye_spot(goal, 4, 3)
	out.eye_d = aim[clampi(out.eye.x + 2, 0, MIMIC.CW - 1)] if out.eye.x >= 0 else 0
	out.land = job.land
	out.breathe = MORPH.settle(MIMIC.breathe(goal), job.drops, aim, job.land, 1.0, job.pad, more)
	out.own = [] if not job.has("own") else job.own.slice(1).map(func(im: Image) -> Image: return MORPH.settle(MIMIC._on_canvas(im), job.drops, aim, job.land, 1.0, job.pad, more))
	out.tip = MIMIC.recolor(job.tip, ramp)
	out.dark = ramp[0]
	out.edge = _find_tip_edge(goal, job.tip_side)
	out.side = job.tip_side
	out.imgs = imgs
	out.bump = MORPH.bump(goal, soft).map(func(im: Image) -> Image: return MORPH.settle(im, job.drops, aim, job.land, 1.0, job.pad, more))
	var box := goal.get_used_rect()
	out.wide = Vector2i(box.position.x - MIMIC.FX, box.end.x - 1 - MIMIC.FX)
	out.high = MIMIC.FY - box.position.y + 1
	out.last = got

## 触手尖贴着哪条边伸出来：看离地 3～9 像素那几行，伪装的边在哪
static func _find_tip_edge(im: Image, side: int) -> int:
	var edge := -1
	for y in range(MIMIC.FY - 8, MIMIC.FY - 1):
		for k in MIMIC.CW:
			var x: int = MIMIC.CW - 1 - k if side > 0 else k
			if im.get_pixel(x, y).a > 0.5:
				if edge < 0 or (x - edge) * side < 0: edge = x
				break
	return (edge if edge >= 0 else MIMIC.FX) - MIMIC.FX

func _finish_job() -> void:
	if _job >= 0: WorkerThreadPool.wait_for_task_completion(_job)
	_job = -1

func _take_job() -> void:
	if _job < 0: return
	_finish_job()
	last = _job_out.last
	_frames = _job_out.imgs.map(func(im: Image) -> ImageTexture: return ImageTexture.create_from_image(im))
	_her = _job_out.her.map(func(im: Image) -> ImageTexture: return ImageTexture.create_from_image(im))
	_bump = _job_out.bump.map(func(im: Image) -> ImageTexture: return ImageTexture.create_from_image(im))
	_wide = _job_out.wide
	_high = _job_out.high
	_drops = _job_out.land
	_rest = [_frames[-1], ImageTexture.create_from_image(_job_out.breathe)]
	_own = _job_out.own.map(func(im: Image) -> ImageTexture: return ImageTexture.create_from_image(im))
	_tip.texture = ImageTexture.create_from_image(_job_out.tip)
	_dark = _job_out.dark
	_eye_at = _job_out.eye
	_eye_two = _job_out.two
	_eye_d = _job_out.eye_d
	_tip_side = _job_out.side
	_tip_edge = _job_out.edge

func come_out() -> void:
	if state != HIDDEN: return
	_tuck()
	state = OPENING
	_bump_t = 9.0
	_back = 1.0
	_t = 0.0

func cancel_hide() -> void:
	if state == FREE: return
	_finish_job()
	_tuck()
	state = FREE
	_t = 0.0
	_show_her()
	if _curled: b.curl_end()
	_curled = false
	_on = false                      # 可能已经被挪到别处了，下一帧重新站好

func _show_tex(t: Texture2D) -> void:
	_spr.hide()
	_fake.show()
	_fake.texture = t
	_fake.position = _feet_row() + Vector2(-MIMIC.FX, -MIMIC.FY - _pad)

## 变到第几步：还是她的那部分放在 _spr（和平时同一份太阳光），已经是东西的那部分放在 _fake，两张叠着
func _show_mix(k: float) -> void:
	var i := clampi(int(k * _frames.size()), 0, _frames.size() - 1)
	_show_tex(_frames[i])
	if i >= _her.size(): return
	_spr.texture = _her[i]
	_spr.position = _feet_row() - FOOT
	_spr.show()
	_shade.modulate.a = 1.0 - float(i) / _her.size()          # 脚下那点暗慢慢没掉，不是一下子没

func _show_her() -> void:
	_fake.hide()
	_spr.texture = _vp.get_texture()
	_spr.show()
	_shade.modulate.a = 1.0

## 变成的东西最底下一行在哪（这个节点里的坐标）
func _feet_row() -> Vector2:
	return Vector2(b.px, b.py + b.curl_gy) + (player.feet() - Vector2(0, 1) - _curl_at) - _me()

func _follow(at: Vector2) -> void:
	if at != _curl_at: b.shift(at - _curl_at)
	_curl_at = at

## 第 t 秒缩到几成：往下坐的那一截照原来的快慢，后头收拢的快一点，SOFT 秒正好缩到底
func _fold(t: float) -> float:
	return t / CURL if t < 0.27 else minf(lerpf(0.45, 1.0, (t - 0.27) / (SOFT - 0.27)), 1.0)

## 站起来，u 0～1。看得见的动静都在 0.45 往下，前头那截快点过去；站过头三格，再落回去
func _unfold(u: float) -> float:
	u = clampf(u, 0.0, 1.0)
	return lerpf(1.0, 0.45, u / 0.25) if u < 0.25 else lerpf(0.45, 0.08, (u - 0.25) / 0.47) if u < 0.72 else 0.08 * (1.0 - (u - 0.72) / 0.28)

## 变完那一下：墩到地上，两边脚底各冒一点土
func _thump() -> void:
	_bump_t = 0.0
	for x: int in [_wide.x, _wide.y]:
		touched.emit(_curl_at + Vector2(x, 1 + _drops[clampi(x + MIMIC.FX, 0, MIMIC.CW - 1)]), "land", 0.15)

func _show_bump(dt: float) -> void:
	_show_tex(_bump[mini(int(_bump_t / 0.07), 2)])
	_bump_t += dt

func _play_seq(at: Vector2) -> void:
	_follow(at)
	if b.cord != Vector2.ZERO: _wire(at, get_physics_process_delta_time())
	if state == CURLING:
		if _t < CURL:
			if _watched():                                   # 还没蜷好就被看见
				var got := _job < 0                          # 已经开始变了
				_finish_job()
				_bounce(minf(_fold(_t), 0.99))                 # 满 1 会被当成自己变回来
				if got: _undo = (_t_mix - _from) / (CURL + TURN - _from)
				return
			if _job >= 0 and (_t < SOFT or not WorkerThreadPool.is_task_completed(_job)):
				b.curl(_fold(_t), LEAD)
				return
		if _job >= 0:
			_take_job()
			_from = _t
			b.curl(1.0, LEAD)
		_t_mix = _t
		var p := (_t - _from) / (CURL + TURN - _from)
		if p * _frames.size() < _frames.size() - 1: _show_mix(p)
		else:
			if _bump_t > 1.0: _thump()
			_show_bump(get_physics_process_delta_time())
		if _t >= CURL + TURN - 0.001:
			state = HIDDEN
			_act_t = 0.0
			hid.emit()
		return
	var k := 0.0
	if _back >= 1.0:                                         # 变回来：倒着放，快一倍
		var u := _t / 0.24
		if u < 1.0 and not _frames.is_empty():
			_show_mix(1.0 - u)
			return
		k = _unfold((_t - 0.24) / 0.26)
	elif _t < 0.15: k = _back * _t / 0.15
	else:
		var back := _undo * 0.24                               # 倒回去和自己变回来一样快；总共还是 0.25 秒弹开
		if _t - 0.15 < back:
			_show_mix(_undo * (1.0 - (_t - 0.15) / back))
			return
		k = _back * _unfold((_t - 0.15 - back) / (0.25 - back))
	_show_her()
	b.curl(k, LEAD)
	if _t >= (0.5 if _back >= 1.0 else 0.4):
		state = FREE
		_curled = false
		b.curl_end()
		_t = 0.0
		if _back >= 1.0: shown.emit()

## 变好以后：没人看就喘气、睁眼瞄一瞄、伸一截触手；一有人看就一动不动
func _hidden(dt: float) -> void:
	if _watched():
		_act_t = 0.0
		_tuck()
		_show_tex(_own[1] if not _own.is_empty() else _rest[0])
		return
	if _bump_t < 0.21:                         # 刚墩下去，口沿还在晃
		_show_bump(dt)
		return
	_act_t += dt
	var c := fmod(_act_t, 7.0)
	if not _own.is_empty():                    # 破绽都画在图里了，不另外睁眼、伸触手
		_show_tex(_own[0] if fmod(c, 3.5) > 2.9 else _rest[1] if fmod(_act_t, 1.6) > 1.0 else _rest[0])
		return
	_show_tex(_rest[1] if fmod(_act_t, 1.6) > 1.0 else _rest[0])
	var e := 0
	if c > 1.2 and c < 4.2: e = 1 if c < 1.35 or c > 4.05 or (c > 2.8 and c < 2.9) else 2
	_look = 0
	if watcher_fn.is_valid():
		var wx: float = watcher_fn.call()
		if not is_nan(wx): _look = signi(int(wx - player.position.x))
	if c > 2.9 and c < 3.5: _look = -_look if _look != 0 else 1
	_eye_open = e
	_eyes.queue_redraw()
	var out := 0
	if c > 4.8 and c < 6.6: out = clampi(int(minf(c - 4.8, 6.6 - c) / MS) * 3, 0, 9)
	_tip.visible = out > 0
	if out > 0:
		_tip.region_rect = Rect2(int(_act_t / (MS * 1.5)) % 4 * TIP_SIZE, 0, TIP_SIZE, TIP_SIZE)
		_tip.flip_h = _tip_side < 0
		_tip.position = _feet_row() + Vector2(_tip_edge - TIP_SIZE + 1 + out if _tip_side > 0 else _tip_edge - out, 1 - TIP_SIZE + _drops[clampi(_tip_edge + MIMIC.FX, 0, MIMIC.CW - 1)])

func _tuck() -> void:
	_eye_open = 0
	_tip.hide()
	_eyes.queue_redraw()

func _draw_eyes() -> void:
	if state != HIDDEN or _eye_open == 0 or _eye_at.x < 0: return
	var o := _feet_row() + Vector2(_eye_at) - Vector2(MIMIC.FX - _look, MIMIC.FY - _eye_d)
	if _fake.texture == _rest[1]: o.y += 1
	for k in (2 if _eye_two else 1):
		for x in range(k * 9, k * 9 + 4):
			for y in 3:
				if _eye_open == 1 and y < 2: continue
				var c: Variant = EYES[y - 1][x] if y > 0 and _eye_open == 2 else null
				_eyes.draw_rect(Rect2(o + Vector2(x, y), Vector2.ONE), c if c is Color else _dark)
