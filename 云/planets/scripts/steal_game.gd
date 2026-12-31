extends Control
## 偷窃小游戏（本2兔做的，12-24 从 ../云/scripts/steal.gd 搬进来）。玩法、作者的原话、每个数为什么这么定都写在那边的文件头，这里只写不一样的地方。
##
## 操作（只有键盘）：←→ / A D 瞄准（按住 Shift 微调），按一下空格出手；飞的时候按 ←→ 往那边偏；↑↓ / W S 换要说的话，回车马上说；
##       被抓住手：← → 轮流按；X / Esc 收手不偷了。
##
## 和 ../云 不一样的：
##   - 没有自己的市集：拉链拉开的就是眼前这条街（_world，另开一只眼睛看同一个世界），街上的人在两片布上还在走。进来、回去都不黑、不切。
##   - 包里是这个摊主真有的东西（economy.gd 的 steal_list），偷到一件当场进自己的包，记成偷来的；包满了就掉回去。
##   - 警察（law.gd 每帧写 danger）：1 = 快走到跟前了，摊主先看见，会往那边瞟、说一句；2 = 看见了，手马上抽出来，拉链飞快合上，回到街上就得跑。
##   - 结算不显示隐藏价值。
## 新立绘优先用各自的分层半身像，找不到才回退到旧版。问答在 data/steal_talk_sand.json，砂岩星球的摊主一人一套。

signal closed
signal finished

# ---------------------------------------------------------------- 版面
const DAY := "jar_seller"
# 从对应房间的室内层取景。卖罐子的留在日晒的露天货架前。
const ROOMS := {
	"gangpo": ["huaishu/houses/gang", Rect2(35, 83, 118, 19)],
	"manyi": ["huaishu/houses/pi", Rect2(38, 91, 236, 38)],
	"zhengyi": ["huaishu/houses/mian", Rect2(25, 106, 157, 25)],
	"cloth_seller": ["ji_s2/houses/bu", Rect2(22, 43, 118, 19)],
	"greens_seller": ["ji_s4/houses/cai", Rect2(22, 50, 118, 19)]
}
const LINING := {"gangpo":Color("ffcfb0"), "manyi":Color("d1eaff"), "zhengyi":Color("ffdc93"),
	"cloth_seller":Color("cebcff"), "greens_seller":Color("c9efa5")}
# 集市保留 pickings 的远近难度。每组由好够到难够排列，普通时在自己的格子里打乱。
const STALL_POCKETS := {
	"jar_seller": {
		"straps":[Rect2(170,187,64,5),Rect2(225,126,64,5)],
		"spots":[Vector2(192,221),Vector2(283,186),Vector2(349,223),Vector2(132,177),Vector2(249,149),Vector2(348,132)]},
	"cloth_seller": {
		"straps":[Rect2(182,84,5,89),Rect2(260,84,5,89)],
		"spots":[Vector2(245,198),Vector2(164,216),Vector2(332,211),Vector2(204,127),Vector2(128,185),Vector2(355,104)]},
	"greens_seller": {
		"straps":[Rect2(114,205,64,5),Rect2(288,201,64,5)],
		"spots":[Vector2(213,216),Vector2(267,124),Vector2(166,184),Vector2(211,108),Vector2(291,160),Vector2(338,229)]}
}
const PORTRAIT := Rect2(4, 4, 472, 76)       # 944×152 像素，和 tools/steal_portrait_art.py 一致
const AREA := Rect2(92, 84, 296, 180)          # 改了要同步 tools/steal_art.py
const LEFT := Rect2(4, 84, 84, 180)
const RIGHT := Rect2(392, 84, 84, 180)
const ORIGIN := Vector2(240, 254)        # 手在包底开口里等着（包是倒着画的，开口在下边）

# ---------------------------------------------------------------- 数值
const TIME_LIMIT := 60.0
const HOOK_OUT := 180.0        # 伸出去的速度（像素 / 秒）：慢慢飞
const GRAB_SEC := 0.2          # 碰到东西（或伸到头）停一下，手指合拢
const STEER := 0.00226893      # 飞的时候按 ←→：每飞一个像素偏多少（0.13°，飞过整个包大约偏 20°）
const STEER_STEP := 6.0        # 微调时路线每隔多远留一个点
const HOOK_EMPTY := 460.0      # 空钩收回
const PULL_BASE := 300.0       # 抓着重量 1 的东西收回的速度；重量 w：PULL_BASE / (1 + PULL_K·(w-1))
const PULL_K := 0.55
const MAX_LEN := 560.0         # 钩绳最长
const MAX_BOUNCE := 3          # 最多反弹几次，再多就收回
const HOOK_R := 3.0
const STEP := 1.5              # 每一小步走多远（碰撞检测）
const AIM_MIN := -3.0019663    # 左上 172°（只能往包里打：从下往上，左上 172° 到右上 8°）
const AIM_MAX := -0.1396263    # 右上 8°
const AIM_SPEED := 0.6108652   # 35° / 秒
const AIM_FINE := 0.2094395    # 按住 Shift：12° / 秒


# 包里的隔层皮带（钩爪会弹开）：右上一道竖的把蓝色石头挡在后面，得借右墙反弹；左边一道横的挡着弹簧。
# 皮带画在 bag_inside.png 上，位置和 tools/steal_art.py 的 DIVIDERS 一样（改一边要改另一边）。
const DIVIDERS := [Rect2(312, 84, 5, 89), Rect2(104, 153, 64, 5)]

# 同一张皮包内衬。额外隔带从原图原尺寸取，绘制、碰撞、掉落用同一组位置。
# 顺序和 _his_things 一致：零钱、货物各一件、私人物、最后才是重复的货。
const POCKETS := {
	"gangpo": { # 两侧夹袋，中间放瓷器，一碰就响
		"straps": [Rect2(193, 84, 5, 89)],
		"spots": [Vector2(136, 180), Vector2(272, 136), Vector2(207, 197), Vector2(350, 127), Vector2(220, 106), Vector2(314, 210)],
		"rule": {"noise": {"jar": 0.30, "clay_bowl": 0.18}}},
	"manyi": { # 交错的碗架，端着东西回收慢些
		"straps": [Rect2(214, 150, 64, 5), Rect2(285, 197, 64, 5)],
		"spots": [Vector2(350, 229), Vector2(272, 205), Vector2(167, 201), Vector2(244, 113), Vector2(134, 124), Vector2(359, 144)],
		"rule": {"pull": 0.80, "noise": {"jar": 0.16, "clay_bowl": 0.25}}},
	"zhengyi": { # 面铺开口宽，忙起来总要腾手摸盐
		"straps": [],
		"spots": [Vector2(152, 110), Vector2(217, 200), Vector2(350, 111), Vector2(296, 189), Vector2(227, 125), Vector2(148, 222)],
		"rule": {"time": [50, 50, 50], "hand": {"first": 8, "gap": 7, "sec": 2.5, "inspect": "salt"}}}
}
var _dividers := DIVIDERS.duplicate()

# 六个放东西的位置（和 ../云 一样，隔层就是照它们摆的）。左上那处要绕过横皮带，右上那处要借墙反弹
const SPOTS := [Vector2(196, 198), Vector2(262, 134), Vector2(200, 102), Vector2(356, 102), Vector2(330, 220), Vector2(130, 140)]
const EASY := [Vector2(196, 198), Vector2(330, 220), Vector2(262, 134), Vector2(200, 102), Vector2(130, 140), Vector2(356, 102)]      # 同样六处，从好够到难够
const ITEM_R := 7.0            # 没有图的东西多大

const ART := "res://planets/art/steal/"
const NEW := "res://planets/art/steal/新/"             # 新画面的，见 _dress()
const DUSK := Color(0.80, 0.62, 0.56)          # 傍晚全黑下来时摊主身上乘的颜色
const LAMP_DARK := Color(0.72, 0.52, 0.42)     # 灯罩过来的时候街上的天光压成这个色
const LAMP_SEC := 0.5                          # 几秒暗下去、几秒亮回来
const LAMP_SFX := "lamp_near"                  # 灯来了单独一声：低，连着两下。tools/drone_sfx.py
const BUST := ["portrait_body", "portrait_basket", "portrait_arm", "portrait_head", "portrait_jaw", "portrait_eyes"]

# 名牌上写的，英法中。全名太长会把走神条挤没，所以像招牌一样只写卖什么；没写的用 economy.json 里的全名
const PLATES := {
	"jar_seller": ["Jars", "卖罐子的", "Jarres"],
	"cloth_seller": ["Cloth", "卖布的", "Tissus"],
	"greens_seller": ["Greens", "卖菜的", "Légumes"],
	"water_seller": ["Water", "卖水的", "Eau"],
}

const TXT := {
	"mark": ["Vendor", "摊主", "Marchand"],
	"distracted": ["Hooked", "走神", "Distrait"],
	"loot": ["Stolen", "偷到", "Volé"],
	"end_time": ["Time's up", "时间到", "Temps écoulé"],
	"end_all": ["Cleaned out", "偷光了", "Tout est pris"],
	"nothing": ["(nothing)", "（什么都没偷到）", "(rien)"],
	"end_quit": ["Hands off", "收手", "On arrête là"],
	"full": ["Bag full", "包满了", "Sac plein"],
	"again": ["Space: walk away", "空格 走开", "Espace : s'éloigner"],
	"stop": ["X: hands off", "X 收手", "X : arrêter"],
	"aim": ["Aim", "瞄准", "Viser"],
	"talk": ["Talk", "接话", "Parler"],
	"believes": ["The vendor now believes:", "摊主现在相信：", "Le marchand croit que :"],
	"tug": ["Wriggle!", "挣脱！", "Gigote !"],
	"touched": ["Handshakes: %d", "和他握手 %d 次", "Poignées de main : %d"],
	"space": ["Space", "空格", "Espace"],
	"nudge": ["steer it too", "飞着也能偏", "guide en vol"],
	"enter": ["Enter: now", "回车马上说", "Entrée : dire"],
	"grab": ["Grab", "出手", "Attraper"],
	"fine": ["Shift: slow", "Shift 微调", "Maj : précis"],
}

const C_BG := Color("#0b0b0e")          # 作者要「纯黑背景」；项目硬规矩不用纯黑，取一个看起来是黑的深色
const C_PANEL := Color(0.03, 0.06, 0.05, 0.92)   # 和 UITheme 的 Panel 一样
const C_EDGE := Color(0.3, 0.4, 0.35, 0.9)
const C_SLOT := Color(0.1, 0.16, 0.14, 0.85)      # 和 UITheme 的 Button 一样
const C_SLOT_OFF := Color(0.08, 0.1, 0.1, 0.6)
const C_TEXT := Color("#dfe8e2")        # = UITheme.TEXT
const C_DIM := Color("#8fa69a")         # = UITheme.TEXT_DIM
const C_WARM := Color("#e8b860")        # = UITheme.WARM
const C_LASER := Color("#e8604c")
const C_WARN := Color("#e0705a")
const C_OK := Color("#8fc4a2")
const C_ROPE := Color("#b89868")
const C_TAPE := Color("#2e2228")        # 拉链布带

const C_SHADOW := Color(0.05, 0.02, 0.06, 0.45)
const EYE_NEAR := Vector2(146, 68)       # 立绘里两只眼睛的中心（像素），和 tools/steal_portrait_art.py 一致
const EYE_FAR := Vector2(176, 68)
const EYE_SHIFT := [Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2(-3, 0), Vector2(1, -1), Vector2(0, -1)]   # 每种表情头错开多少
## 东西被偷走以后嘀咕一句，一人一句，偷一趟只说一回
const MUTTER := {
	"gangpo": ["I wrapped that one.", "那一只，我包了布的。", "Je l’avais emballée."],
	"manyi": ["Even cheaper than hers!", "比对面还便宜。白送。", "Moins cher qu’en face. Gratuit."],
	"zhengyi": ["One less bowl to wash.", "少洗一只碗。", "Un bol de moins à laver."],
	"jar_seller": ["Wasn't there one here?", "刚才这儿有一个吧？", "Il n'y en avait pas une, là ?"],
	"cloth_seller": ["Three inches lighter.", "轻了三寸。", "Plus léger de trois pouces."],
	"greens_seller": ["Who snapped off a leaf?", "谁掰走一片？", "Qui a cassé une feuille ?"],
}
## 飞碟的灯快照到跟前了
const COPS := ["Light's coming. Stand up straight.", "灯来了，站好。", "La lumière arrive. Tiens-toi droit."]
const JAW_SEQ := [1, 3, 2, 4, 1, 2, 3, 1, 4, 2]   # 说话时嘴的顺序：1 小开 2 半开 3 大开 4 圆嘴（0 = 闭，标点和空格时用）
const JAW_SEC := 0.1          # 一个口型多久
const MUTTER_ACT := ["listen", "stroke", "shrug"]      # 嘀咕的时候配哪个动作
const NECK := Vector2(157, 116)              # 歪头绕着这一点转，和 tools/steal_portrait_art.py 的 NECK 一致
const TILT := [-6.0, -3.0, 0.0, 3.0, 6.0]    # 歪头 5 档，portrait_head / portrait_jaw 一档一行
## 摊主的动作（作者 12-23：「头部和他的身体也分开……那个右手会做一些比划和动作，还是固定的几个帧就可以……可以有一点夸张」）
## 一步 = [空着的手用哪帧, 篮子哪帧, 头往右几像素, 头往下几像素, 歪头第几档, 身子往右几像素, 身子抬几像素, 多少秒]
##   手：0 垂着 1 半路 2、3 摊手 4、5、6 招手（伸 / 勾 / 握）7、8 竖指 9、10 比二 11、12 拢耳朵 13、14 捋胡子 15 甩手
##   篮子：0 搂着 1、2 敲手指 3、4 往上掂
## in 做一次，loop 一直重复到话说完，然后统一经过「半路」放下来。出手前先往反方向缩一下，才有劲。
const ACTS := {
	"show": {"in": [[0, 0, 1, 2, 3, 1, 0, 0.12], [1, 3, 0, 0, 2, 0, 1, 0.08], [3, 4, -3, -2, 1, -2, 3, 0.16], [2, 4, -2, -1, 1, -2, 2, 0.3]],
		"loop": [[3, 3, -3, 0, 1, -2, 1, 0.2], [2, 4, -1, -1, 2, -1, 2, 0.24], [3, 4, -3, -1, 0, -2, 2, 0.24], [2, 3, -2, 0, 1, -1, 1, 0.2]]},
	"beckon": {"in": [[0, 0, -1, 2, 1, -1, 0, 0.12], [1, 0, 0, 1, 2, 0, 0, 0.08], [4, 0, 3, 0, 3, 2, 1, 0.22]],
		"loop": [[5, 0, 3, 1, 3, 1, 1, 0.09], [6, 0, 1, 2, 2, 0, 0, 0.16], [5, 0, 2, 1, 2, 1, 0, 0.09], [4, 0, 4, 0, 3, 2, 1, 0.2]]},
	"point": {"in": [[0, 0, 0, 2, 2, 0, 0, 0.12], [1, 0, 0, 0, 2, 0, 1, 0.08], [7, 0, 2, -2, 3, 1, 3, 0.3]],
		"loop": [[8, 0, 2, 0, 4, 1, 2, 0.14], [7, 0, 1, -1, 3, 0, 2, 0.14], [8, 1, 2, 1, 4, 1, 1, 0.14], [7, 0, 1, -1, 2, 0, 2, 0.3]]},
	"two": {"in": [[0, 0, 1, 2, 3, 1, 0, 0.12], [1, 3, 0, 1, 2, 0, 0, 0.08], [10, 3, -2, -2, 1, -1, 3, 0.26]],
		"loop": [[9, 0, -1, 1, 1, -1, 0, 0.14], [10, 3, -2, -1, 0, -2, 2, 0.16], [9, 4, 0, 0, 2, 0, 1, 0.16], [10, 3, -1, -1, 1, -1, 2, 0.24]]},
	"listen": {"in": [[0, 0, 2, -2, 3, 1, 2, 0.16], [1, 0, 0, 0, 2, 0, 0, 0.08], [11, 0, -2, 1, 1, -1, 0, 0.14]],
		"loop": [[12, 0, -3, 2, 0, -3, 0, 0.45], [11, 0, -2, 1, 1, -2, 0, 0.3]]},
	"stroke": {"in": [[0, 3, 0, 1, 2, 0, 0, 0.12], [14, 0, 0, 2, 3, 0, 0, 0.14]],
		"loop": [[13, 1, 1, 2, 4, 0, 0, 0.28], [14, 0, 0, 3, 3, 0, 0, 0.26], [13, 2, 1, 2, 4, 0, 0, 0.28], [14, 0, 1, 3, 4, 0, 0, 0.26]]},
	"shrug": {"in": [[1, 0, 0, 3, 3, 0, 0, 0.12], [2, 3, 2, 3, 4, 0, 4, 0.36]],
		"loop": [[15, 0, 1, 1, 3, 1, 1, 0.12], [2, 0, 1, 1, 3, 0, 2, 0.14], [15, 0, 0, 1, 2, 1, 0, 0.14], [2, 0, 0, 0, 2, 0, 1, 0.3]]},
	# 没话说的时候：动静小，隔几秒来一个
	"tap": {"in": [[0, 1, 0, 1, 2, 0, 0, 0.11], [0, 2, 0, 1, 2, 0, 0, 0.11], [0, 0, 0, 1, 3, 0, 0, 0.14], [0, 1, 0, 0, 3, 0, 0, 0.11], [0, 2, 0, 1, 3, 0, 0, 0.11], [0, 0, 0, 0, 2, 0, 0, 0.5]]},
	"peek": {"in": [[0, 0, 2, 1, 3, 1, 0, 0.12], [0, 0, 4, 2, 4, 2, 0, 0.7], [0, 0, 3, 1, 3, 1, 0, 0.12]]},
	"lookout": {"in": [[0, 0, -2, 0, 1, -1, 0, 0.12], [0, 0, -4, 0, 1, -2, 0, 0.7], [0, 0, -1, -1, 2, 0, 1, 0.12]]},
	"heft": {"in": [[0, 0, 1, 2, 3, 0, 0, 0.12], [0, 3, 0, 0, 2, 0, 1, 0.08], [0, 4, 0, -1, 2, 0, 2, 0.14], [0, 3, 1, 1, 3, 0, 0, 0.1], [0, 0, 1, 2, 3, 0, 0, 0.14]]},
	"sway": {"in": [[0, 0, -1, 0, 1, 0, 0, 0.7], [0, 0, 0, 0, 2, 0, 0, 0.2], [0, 0, 1, 0, 3, 0, 0, 0.7]]},
}
const ACT_REST := [0, 0, 0, 0, 2, 0, 0, 0.1]
const ACT_DOWN := [1, 0, 0, 1, 2, 0, 0, 0.1]
const GLOVE_WRIST := Vector2(20, 41)     # glove.png 一帧 40×44，手腕这一点钉在袖子末端，手套绕着它转
const REACH := 13.5                      # 手腕到指根（= _tip，碰撞点）多远：glove.png 里 (41 - 14) / 2
const SOFT := 4.0                        # 袖子拐弯抹多圆
const TURN_LEN := REACH * 2.0             # 过弯时手腕花多长的路转过去
const CUFF := 5.0                        # 手腕到手套口
const WRIST := Vector2(240, 258)         # 没出手时手腕在哪（包口正中）

# ---------------------------------------------------------------- 对话
const TALK_PATH := "res://planets/data/steal_talk.json"             # 本2兔写的，萝卜摊主那套
const TALK_SAND := "res://planets/data/steal_talk_sand.json"        # 砂岩星球的摊主一人一套，格式一样；没写的人用上面那套
const DRIFT := 0.05            # 走神条每秒掉多少
const PEEK_SEC := 1.3          # 他低头看包看多久
const CUE_SEC := 1.8           # 街上那一下带进来多久
const PEEK_WARN := 0.25        # 低于这条线，条开始闪
const AGAIN_GAP := 3            # 隔几轮才把同一件事再问一遍；两次再问之间也隔这么久
const AGAIN_OK := 0.35         # 对得上，走神条加这么多
const AGAIN_BAD := -0.35       # 前后矛盾
const REACH_WRIST := Vector2(80, 396)    # reach.png 一帧 160×480，手腕在哪
const REACH_TIP := 26.0        # 手腕到手指中间（碰撞的圆心）多远
const REACH_R := 9.5           # 他的手（连着上面的胳膊）多粗：半径
const REACH_SEC := 7.0         # 第一次摸多久，之后每次多 REACH_MORE
const REACH_MORE := 1.5
const REACH_MAX := 11.0
const TUG_N := 7               # ← → 轮流按几下挣脱
const TUG_SEC := 2.8           # 这么久没挣脱，他就把东西拿回去
const HOOK_FLEE := 380.0       # 挣脱以后抓着东西逃回来的速度
const REACH_TALK := 1.5        # 聊得好一句，少摸这么久
const OPT := Rect2(10, 6, 164, 55)       # 选项框（立绘左边）

# ---------------------------------------------------------------- 过渡
const I18n := preload("res://planets/scripts/steal_text.gd")
const QUICK := ["seen", "caught"]      # 手一抽就走、不结算的两种收场。caught 只有 kit.strict 才有
const UITheme := I18n
const RUSH := 2.6              # 被看见以后收场、合拉链快几倍
const ENTER_SEC := 1.7         # 拉开市集进来一共多久
const LEAVE_SPEED := 1.2       # 回去时快一点
const FADE_SEC := 0.12         # 界面刚盖上来、快走的时候，和街上叠着化
const SETTLE_SEC := 0.6
const FLY_SEC := 0.45          # 偷到的东西飞进格子
const DIMMED := Color(0.42, 0.42, 0.46)  # 结算时包暗到这个程度

# ---------------------------------------------------------------- 状态
var mode := "idle"            # enter 拉开进来 / play / settle 收场 / result / leave 拉上回去
var law: Node                 # 街上的事都问它
var owner_id := ""            # economy.json 里的谁
var _eye_near := EYE_NEAR     # 新画面的摊主眼睛、脖子可以在别处（_dress）
var _eye_far := EYE_FAR
var _neck := NECK
var lamp_side := -1.0          # 飞碟的灯在哪一边：-1 左 1 右。law.gd 每帧写
var _lamp_k := 0.0             # 天光暗了几成：灯来了慢慢暗，走了慢慢亮
var _act_flip := false         # 这个动作左右反过来做：往右边瞟
var danger := 0               # 警察：0 没有 1 快到跟前了 2 看见了
var _warned := 0.0            # 刚提醒过，隔一会儿再说
var _took := []               # 这一趟偷到的（自测看）
var _auto := false            # steal_test.gd --auto：自己玩，给 QA 用
var _font: Font
var _phase_t := 0.0
var _off := Vector2.ZERO      # 现在画的这一组整体错开多少（_xf 用）
var _enter := 0.0             # 拉开到哪了（秒，0～ENTER_SEC）
var _zip_said := false        # 拉链声响过没有
var _dim := 0.0               # 结算时包暗下去多少
var _side := 0.0              # 两边面板退出去多少（0～1）
var _hand_dy := 0.0           # 手缩在包口下面多少
var _kick := Vector2.ZERO     # 碰壁时包震一下
var _dust: Array = []         # {p, v, t, c}
var _flyers: Array = []       # {k 第几格, from, t}
var _slot_t: Array = []       # 每格亮了多久
var _world: SubViewport       # 眼前这条街，拉链裂成两片的就是它
var _eye_cam: Camera2D

var _items: Array = []
var _time := TIME_LIMIT
var first_attn := 0.75       # 开场走神几成：平时 0.75，挑对了时候 0.95，他正盯着 0.45（law.gd 传）
var cue := "plain"           # 选「偷」那一下他看不看得见：blind / plain / stare
var rule: Dictionary = {}    # 这一回照哪一档（pickings.json 的 bag，law.gd 传）。空的就用这里原来的数
## 别的星球借用这一套时传的（金融街的店，见 scripts/oscar_mall/shops/steal.gd）。空的 = 砂岩星，每一处都走原来的路。有这几样：
##   talk 问答，格式同 steal_talk_sand.json；mutter 觉得轻了的那句 [英, 中, 法]
##   tex {名字: 图}，盖掉同名的图（bag_inside、reach）；items {东西: 图}
##   straps 隔层（已经画在包里子上了，只管碰撞），at {东西: 放在哪}
##   face 半身像：draw(这个界面, 左上角)、rows(一句话) → 几行、say_x(几行) → 话框左边
##   strict 被攥住没挣开 = 抓个正着：马上合上，_end 是 "caught"，不结算
var kit: Dictionary = {}
var _clock := TIME_LIMIT     # 怀表满的时候是几秒 = 挑准了时候能有几秒
var _self_in := INF          # 还有几秒他自己伸手进来（不是起疑）；INF = 他不会
var _peek_t := 0.0           # 自己伸手前低头看包，还剩几秒
var _clat_t := 9.0           # 抓到的罐子响了几秒了
var _clat_from := 0.0        # 响之前走神条有几成：掉下去的那一截还亮一会儿
var _cue_t := 0.0            # 包拉开以后过了几秒
var _attn := 0.0              # 走神条
var _look := 0.0              # 目标往哪看（<0 转过去，0 看包）
var _loot: Array = []
var _end := ""

var _aim := -PI / 2.0
var _show_full := false
var _grab_t := 0.0
var _hook := "idle"           # idle / out / grab / back
var _tip := ORIGIN
var _hand_a := -PI / 2.0      # 手套现在画成朝哪（追着 _hand_to() 转；不取模，转弯时不会忽左忽右）
var _aim0 := -PI / 2.0        # 这一发出手时的角度
var _turns: Array = []        # 每个反弹点（和微调时留的点）拐了多少（带正负），和 _path[1..] 一一对应
var _steer := 0.0             # 飞出去以后按着哪边：-1 左、1 右
var _bend := 0.0              # 微调拐了、还没记进 _turns 的
var _talk := {}
var _chat := "gap"            # gap / ask / pick / said / react / peek
var _chat_t := 0.0
var _chat_n := 0              # 聊了几轮
var _q := {}                  # 正在聊的这一题；自己起话头时没有 "q"
var _opts: Array = []
var _sel := 0
var _asked := {}              # 问过的题 / 说过的话头
var _facts := {}              # 选过的 set
var _fact_n := {}             # 哪一轮说的（隔一轮再问回来）
var _beliefs: Array = []
var _sus_t := 0.0             # 起疑的表情还剩多久
var _chosen := {}
var _said := {}               # 有 again 的题第一次答了什么：id → {"o": 选项, "n": 第几轮}
var _again_n := 0             # 上一次「再问一遍」是第几轮
var _reach := ""               # 他的手："" 不在 / in 伸进来 / feel 摸 / out 抽走
var _reach_t := 0.0           # 这一段过了多久
var _reach_left := 0.0        # 还要摸多久
var _reach_wait := -1.0       # 说漏嘴以后过一会儿才伸手（负的 = 没有）
var _inspect := ""            # 说漏嘴提起的东西，等这句话说完先去摸它
var _reach_n := 0             # 这一轮伸进来几次
var _rp := Vector2.ZERO       # 手指中间在哪
var _rp_to := Vector2.ZERO
var _reach_pat := 0.0         # 到了地方，在那里摸了多久
var _reach_grip := 0.0        # 刚碰到什么：攥一下
var _tug := 0                 # 挣了几下
var _tug_side := 0            # 上一下按的哪边（-1 左、1 右、0 还没按）
var _tug_t := 0.0             # 被抓住多久了
var _wig := 0.0               # 挣的时候手往哪边歪了几像素
var _caught_at := Vector2.ZERO
var _free := false            # 这一趟已经被抓过一次：回来的路上不再抓
var _touched := 0             # 抓住我们几次
var _alarm_t := 0.0           # 说漏嘴：条闪红还剩多久
var _dir := Vector2.DOWN
var _path: Array = []         # 起点 + 每个反弹点（收回时倒着走）
var _len := 0.0
var _bounces := 0
var _held := -1
var _floats: Array = []       # {s, p, t, c}
var _t := 0.0

var _cv: Node2D               # 真正画画的地方（960×540 的 SubViewport 里，放大 2 倍）
var _screen: TextureRect
var _blink_t := 2.0           # 还有多久眨眼；负的 = 正在眨
var _react_t := 0.0           # 起疑还剩多久
var _gaze := Vector2(0.4, 0.5)          # 眼珠看哪：x、y 都是 -1～1
var _gaze_to := Vector2(0.4, 0.5)
var _say := ""                # 正在说的话（空 = 没说话）
var _say_t := 0.0
var _muttered := false        # 这一趟嘀咕过了
var _act := ""                # 正在做的动作（ACTS 的键；空 = 站着）
var _act_i := 0
var _act_t := 0.0
var _act_loop := false
var _act_next := 1.5          # 没话说时隔多久动一下
var _pose: Array = ACT_REST
var _head_at := Vector2.ZERO  # 头、身子现在偏了几像素：往 _pose 里的数追，画的时候取整
var _body_at := Vector2.ZERO
var _tilt := 2.0
var _mouse_was := Vector2i.ZERO
var _mouse_still := 99.0      # 鼠标多久没动
var _follow_t := 6.0          # 正数：这一段跟着鼠标；负数：自己看别处

var _tex := {}                # 名字 → Texture2D（没有就是 null，画的时候退回色块）


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE      # 作者：不能用鼠标
	_font = UITheme.font()
	_talk = kit.talk if kit.has("talk") else talk_of(owner_id)
	for n in ["bag_inside", "zip_tooth_a", "zip_tooth_b", "zip_slider", "pebble", "glove", "sleeve", "panel_side", "frame_top",
			"slot", "key", "key_wide", "watch", "reach", "portrait_bg", "portrait_body", "portrait_basket", "portrait_arm", "portrait_head", "portrait_jaw", "portrait_eyes", "portrait_lamp"]:
		var from: String = ART + n + ".png"
		if n.begins_with("portrait_"):                     # 这个摊主自己的半身像：art/steal/<人>/portrait_*.png，没画就用萝卜摊主的
			var who_dir: String = DAY if n in ["portrait_bg", "portrait_lamp"] and not ResourceLoader.exists(ART + owner_id + "/" + n + ".png") else owner_id
			if ResourceLoader.exists(ART + who_dir + "/" + n + ".png"): from = ART + who_dir + "/" + n + ".png"
		_tex[n] = _load(from)
	_dress()
	_tex.merge(kit.get("tex", {}), true)
	if law.main.newlook and ROOMS.has(owner_id):
		_tex.room = load("res://planets/art/newlook/areas/sand_%s/室内.png" % ROOMS[owner_id][0])
	_world = SubViewport.new()                      # 同一个世界，另一只眼睛：提示、话框这些界面不会拍进去。要排在 vp 前头：同级的画布先来的先画，反过来第一帧是黑的
	_world.size = Vector2i(960, 540)
	_world.disable_3d = true
	_world.world_2d = get_viewport().world_2d
	_world.render_target_update_mode = SubViewport.UPDATE_DISABLED
	_world.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	add_child(_world)
	_eye_cam = Camera2D.new()
	_eye_cam.zoom = Vector2(2, 2)
	_world.add_child(_eye_cam)
	_eye_cam.make_current()
	var vp := SubViewport.new()
	vp.size = Vector2i(960, 540)
	vp.disable_3d = true
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	vp.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	add_child(vp)
	_cv = Node2D.new()
	_cv.scale = Vector2(2, 2)
	_cv.draw.connect(_paint)
	vp.add_child(_cv)
	_screen = TextureRect.new()
	_screen.texture = vp.get_texture()
	_screen.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_screen.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_screen.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_screen.visible = false
	_screen.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	var mat := ShaderMaterial.new()                 # 窗口铺满屏幕时不是整数倍，像素也要一样粗细
	mat.shader = preload("res://planets/scripts/steal_screen.gdshader")
	_screen.material = mat
	add_child(_screen)


## 新画面（陶瓦镇大太阳那套）：art/steal/新/<谁>/ 里有就用，再找 art/steal/新/，都没有照旧。旧画面不进来
##   半身像六张是一套：新的头和身子都有了才整套换，还缺的那张不画，不拿旧的人手人脸去凑
##   背景和挂着的陶片串是一套；portrait_bg_傍晚 叠在 portrait_bg 上头，街上天黑几成它露几成
##   眼睛不在老地方的，在 <谁>/位置.json 里写 {"eye_near": [x, y], "eye_far": [x, y], "neck": [x, y]}，没有那只眼就写 []
func _dress() -> void:
	if not law.main.newlook: return
	var his: bool = _new_path("portrait_head") != "" and _new_path("portrait_body") != ""
	var street: bool = _new_path("portrait_bg") != ""
	for n: String in _tex.keys():
		var path: String = _new_path(n)
		if n in BUST:
			if his: _tex[n] = _load(path)
		elif n in ["portrait_bg", "portrait_lamp"]:
			if street: _tex[n] = _load(path)
		elif path != "": _tex[n] = _load(path)
	if street: _tex["portrait_bg_傍晚"] = _load(_new_path("portrait_bg_傍晚"))
	var spot: String = NEW + owner_id + "/位置.json"
	if not his or not FileAccess.file_exists(spot): return
	var at: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(spot))
	_eye_near = _spot(at.get("eye_near"), EYE_NEAR)
	_eye_far = _spot(at.get("eye_far"), EYE_FAR)
	_neck = _spot(at.get("neck"), NECK)


## 没写用老地方，写了 [] 就是没有这只眼
func _spot(a: Variant, old: Vector2) -> Vector2:
	if a == null: return old
	var xy: Array = a
	return Vector2.INF if xy.is_empty() else Vector2(float(xy[0]), float(xy[1]))


func _eye_mid() -> Vector2:
	if not _eye_near.is_finite(): return _eye_far if _eye_far.is_finite() else EYE_NEAR
	return (_eye_near + _eye_far) * 0.5 if _eye_far.is_finite() else _eye_near


func _new_path(n: String) -> String:
	for dir: String in [NEW + owner_id + "/", NEW]:
		if ResourceLoader.exists(dir + n + ".png"): return dir + n + ".png"
	return ""


## 街上往傍晚走了几成：早上一点点，中午 0，下午三成多，傍晚 1。天正在变的时候跟着一起变
func _dusk() -> float:
	var air: Variant = law.main.air
	return air._mixed() if air and air.on else float(law.main.part == "evening")


## 傍晚压在摊主身上的颜色，跟背景用同一个数慢慢变。amount：压几成（眼睛只压一半，看得清往哪边瞟）。没有新的傍晚背景就不压
func _shade(amount := 1.0) -> Color:
	return Color.WHITE.lerp(DUSK, _dusk() * amount) if _tex.get("portrait_bg_傍晚") != null else Color.WHITE


## 灯罩过来的时候人身上跟着暗几成，比天光轻
func _lampshade(amount := 0.4) -> Color:
	return Color.WHITE.lerp(LAMP_DARK, _smooth(_lamp_k) * amount)


func _load(path: String) -> Texture2D:
	return load(path) as Texture2D if ResourceLoader.exists(path) else null


## 从眼前这幅画面开始拉
func open() -> void:
	I18n.lang = law.main.lang
	_new_round()
	_enter = 0.0
	_zip_said = false
	_follow_eye()
	_set_mode("enter")


## 另一只眼睛和游戏的镜头永远看同一处
func _follow_eye() -> void:
	_eye_cam.position = law.main.cam.position


func _tx(k: String) -> String:
	return I18n.row_text(TXT[k])


func _new_round() -> void:
	_items.clear()
	var spots := SPOTS.duplicate()
	spots.shuffle()
	var things := _his_things()
	var put: String = (rule.get("put", ["乱", "乱", "乱"]) as Array)[maxi(["blind", "plain", "stare"].find(cue), 0)]
	_dividers = DIVIDERS.duplicate()
	if POCKETS.has(owner_id):
		var pocket: Dictionary = POCKETS[owner_id]
		rule.merge(pocket.rule, true)
		_dividers.append_array(pocket.straps)
		spots = pocket.spots.duplicate()
		spots.reverse()
	else:
		if STALL_POCKETS.has(owner_id):
			var layout: Dictionary = STALL_POCKETS[owner_id]
			_dividers.append_array(layout.straps)
			spots = layout.spots.duplicate()
			if put == "乱": spots.shuffle()
		elif put != "乱": spots = EASY.duplicate()
		if put != "乱":
			if put == "近": spots.reverse()
			things.shuffle()
			var cash := func(q: Dictionary) -> bool: return law.eco.is_money(q["id"])
			things = things.filter(func(q): return not cash.call(q)) + things.filter(cash)
	if kit.has("straps"): _dividers = kit.straps.duplicate()
	for it: Dictionary in things:
		var at: Vector2 = kit.at[it["id"]] if kit.has("at") else spots.pop_back()
		var tex := _load(ART + "item_" + it["id"] + ".png")
		if law.main.newlook and _new_path("item_" + it["id"]) != "": tex = _load(_new_path("item_" + it["id"]))
		if kit.has("items"): tex = kit.items[it["id"]]
		_tex[it["id"]] = tex
		var tied: bool = it["id"] == "jar" and is_instance_valid(law.pickings) and _items.filter(func(q): return q["tied"]).size() < law.pickings.ties(owner_id)
		_items.append({"tied": tied, "id": it["id"], "name": it["name"], "w": it["w"], "v": it["v"], "pos": at, "home": at, "taken": false,
				"r": ITEM_R if tex == null else clampf(maxf(tex.get_width(), tex.get_height()) * 0.25, 6.0, 9.0)})
	var secs: Array = rule.get("time", [TIME_LIMIT, TIME_LIMIT, TIME_LIMIT])
	_clock = float(secs[0])
	_time = float(secs[maxi(["blind", "plain", "stare"].find(cue), 0)])
	_self_in = float(rule.hand.first) if rule.has("hand") else INF
	_peek_t = 0.0
	_clat_t = 9.0
	_attn = first_attn
	_cue_t = 0.0
	_chat_go("gap")
	_chat_n = 0
	_asked.clear()
	_facts.clear()
	_fact_n.clear()
	_said.clear()
	_again_n = 0
	_alarm_t = 0.0
	_reach = ""
	_reach_wait = -1.0
	_inspect = ""
	_reach_n = 0
	_reach_grip = 0.0
	_touched = 0
	_beliefs.clear()
	_opts = []
	_sus_t = 0.0
	_hand_a = -PI / 2.0
	_look = 0.0
	_react_t = 0.0
	_say = ""
	_muttered = false
	_act = ""
	_act_next = 1.5
	_pose = ACT_REST
	_loot.clear()
	_end = ""
	_floats.clear()
	_aim = -PI / 2.0
	_reset_hook()
	_enter = ENTER_SEC
	_dim = 0.0
	_side = 0.0
	_hand_dy = 0.0
	_kick = Vector2.ZERO
	_dust.clear()
	_flyers.clear()
	_slot_t.clear()
	_set_mode("play")


## 他包里能摆出来的：每样先摆一件，还有空位再摆第二件，最多六件
func _his_things() -> Array:
	var eco: RefCounted = law.eco
	var out: Array = []
	var have: Array = eco.steal_list(owner_id)
	for round_i in 6:
		for t: Dictionary in have:
			if out.size() >= SPOTS.size() or int(t["n"]) <= round_i:
				continue
			var nm: Dictionary = eco.data.items[t["id"]]["name"]
			out.append({"id": t["id"], "w": t["w"], "v": t["v"], "name": [nm["en"], nm["zh"], nm["fr"]]})
	return out


func _set_mode(m: String) -> void:
	mode = m
	_phase_t = 0.0
	if m == "leave" and law.has_method("closing"): law.closing()
	if _world != null:
		_world.render_target_update_mode = SubViewport.UPDATE_ALWAYS if m in ["enter", "leave"] else SubViewport.UPDATE_DISABLED


## 朝 a 这个角度时指根在哪：手腕不动，手绕着它转
func _start(a: float) -> Vector2:
	return WRIST + Vector2.from_angle(a) * REACH


func _reset_hook() -> void:
	_hook = "idle"
	_tip = _start(_aim)
	_path = [_tip]
	_turns = []
	_bend = 0.0
	_len = 0.0
	_bounces = 0
	_held = -1
	_free = false


# ================================================================ 每帧
func _process(delta: float) -> void:
	if _font == null or mode == "idle":
		return
	_t += delta
	if mode != "enter" or _enter > 1.0: _cue_t += delta
	_phase_t += delta
	for f in _floats:
		f["t"] += delta
	_floats = _floats.filter(func(f): return f["t"] < 1.2)
	_react_t = maxf(0.0, _react_t - delta)
	_sus_t = maxf(0.0, _sus_t - delta)
	_alarm_t = maxf(0.0, _alarm_t - delta)
	_blink_t -= delta
	if _blink_t < -0.22:
		_blink_t = randf_range(1.8, 4.5)
	_gaze_tick(delta)
	_say_tick(delta)
	_act_tick(delta)
	if law.main.newlook: _lamp_k = move_toward(_lamp_k, float(danger > 0), delta / LAMP_SEC)      # 结算那一页也跟着：天亮回来了，灯就过去了
	_screen.visible = true
	match mode:                      # 头尾 FADE_SEC 秒和街上叠着化：街上正好有谁的话框，也是淡掉、淡回来
		"enter":
			_enter = minf(ENTER_SEC, _enter + delta)
			if _enter > 0.2 and not _zip_said:
				_zip_said = true
				if cue == "blind" and owner_id == "jar_seller": _sfx("snore")          # 还没有这声，有了自己会响
				_sfx("wire_scrape")
			if _enter >= ENTER_SEC:
				_set_mode("play")
		"play":
			_play_tick(delta)
		"settle":
			_settle_tick(delta)
		"leave":        # 倒着走：两片合上，拉头拉回来，又是街上
			_enter = maxf(0.0, _enter - delta * (RUSH if _end in QUICK else LEAVE_SPEED))
			if _enter <= 0.0:
				mode = "idle"
				closed.emit()
				return
	_screen.modulate.a = _smooth(_enter / FADE_SEC)
	_follow_eye()
	_juice_tick(delta)
	_cv.queue_redraw()


## 眼神：鼠标在动就跟着它看（跟 5～8 秒），然后自己看 1～2 秒别处；鼠标停了也自己看。
## 用的是整个桌面上的鼠标位置，在别的窗口里干活时他也盯着。
func _gaze_tick(dt: float) -> void:
	var m := DisplayServer.mouse_get_position()
	_mouse_still = 0.0 if m != _mouse_was else _mouse_still + dt
	_mouse_was = m
	var was := _follow_t
	_follow_t -= dt
	var watching := _follow_t > 0.0 and _mouse_still < 3.0
	if was > 0.0 and _follow_t <= 0.0 or _follow_t > 0.0 and not watching and int(_t / 1.7) != int((_t - dt) / 1.7):
		_gaze_to = [Vector2(0.9, 0.9), Vector2(-0.9, 0.1), Vector2(0.9, -0.2), Vector2(0.0, 0.9), Vector2(0.1, 0.0)].pick_random()
	elif _follow_t < -1.6:
		_follow_t = randf_range(5.0, 8.0)
	if watching:
		var win := get_window()
		var k := minf(win.size.x / 480.0, win.size.y / 270.0)          # 窗口不是 16:9 时两边（或上下）有黑边
		var eye := (Vector2(win.size) - Vector2(480, 270) * k) * 0.5 \
				+ (PORTRAIT.position + Vector2(161, 0) + _eye_mid() * 0.5) * k
		var d := Vector2(m) - Vector2(win.position) - eye
		_gaze_to = d / (d.length() + 90.0)
	var to := _gaze_to
	if _cue_t < CUE_SEC and cue == "stare" and mode != "result":
		to = Vector2(0.1, 1.0)          # 没挑对时候：包一拉开他就正往下看
	elif mode == "result":
		to = _gaze_to if watching else Vector2.ZERO
	elif (_chat == "peek" or _reach == "in" or _peek_t > 0.0 or _clat_t < 0.6) and mode == "play" or _attn < PEEK_WARN and mode == "play" and int(_t * 0.9) % 2 == 0:
		to = Vector2(0.1, 1.0)          # 快不聊了：时不时往包那边瞟
	elif _react_t > 0.0:
		to = Vector2(0.1, 1.0) if _react_t > 0.5 else Vector2.ZERO       # 少了东西：先低头看包，再抬眼
	elif danger == 1:
		to = Vector2(lamp_side, 0.0)     # 往灯来的那边瞟
	elif _look < 0.0:
		to = Vector2(-1.0, 0.0)
	_gaze = _gaze.lerp(to, 1.0 - exp(-16.0 * dt))


## 收场：没收回来的手先收回来，他的手也抽走，两边面板退出去，包暗下去
func _settle_tick(dt: float) -> void:
	if _end in QUICK:              # 手一抽就走，不结算
		_side = minf(1.0, _side + dt * 5.0)
		_dim = _side
		_hand_dy = 60.0 * _side
		if _side >= 1.0:
			_hook = "idle"
			_reach = ""
			finished.emit()
			_sfx("wire_scrape", 0.3, 1.3)      # 合得快：从响的地方起，也放快一点
			_set_mode("leave")
		return
	_hook_tick(dt * 2.2)
	_hand_tick(dt)
	if _reach != "":
		_rp.y -= (120.0 + 900.0 * _phase_t) * dt
		if _rp.y < AREA.position.y - 45.0:
			_reach = ""
	var k := _smooth(_phase_t / SETTLE_SEC)
	_side = k
	_dim = k
	if _hook == "idle":
		_hand_dy = move_toward(_hand_dy, 60.0, (40.0 + _hand_dy * 7.0) * dt)
	if k >= 1.0 and _hand_dy >= 60.0 and _reach == "":
		_set_mode("result")
		finished.emit()


## 震动、布屑、飞进格子的东西
func _juice_tick(dt: float) -> void:
	_clat_t += dt
	_kick = _kick.lerp(Vector2.ZERO, 1.0 - exp(-18.0 * dt))
	for d in _dust:
		d["t"] += dt
		d["v"] = (d["v"] as Vector2) * exp(-3.0 * dt) + Vector2(0, 60.0 * dt)
		d["p"] += d["v"] * dt
	_dust = _dust.filter(func(d): return d["t"] < 0.45)
	for i in _slot_t.size():
		_slot_t[i] += dt
	for f in _flyers:
		f["t"] += dt
		if f["t"] >= FLY_SEC:
			_slot_t[f["k"]] = 0.0
			_sfx("drop_in")
	_flyers = _flyers.filter(func(f): return f["t"] < FLY_SEC)


## 从 p 往 dir 那边溅几粒
func _puff(p: Vector2, dir: Vector2, n: int, c: Color) -> void:
	for k in n:
		_dust.append({"p": p, "v": dir.rotated(randf_range(-0.9, 0.9)) * randf_range(18.0, 52.0), "t": randf_range(0.0, 0.15), "c": c})


## 两头慢中间快
func _smooth(x: float) -> float:
	var c := clampf(x, 0.0, 1.0)
	return c * c * c * (c * (c * 6.0 - 15.0) + 10.0)


func _ease(x: float) -> float:
	var c := clampf(x, 0.0, 1.0)
	return 1.0 - pow(1.0 - c, 3.0)


# 只读题时等玩家。选了回答或继续出手，就承担耗时和走神的代价。
# 动画、街上搜查和已伸进来的手始终继续。
func _reading() -> bool:
	return not _auto and _hook == "idle" and _chat in ["ask", "pick"]

func _play_tick(dt: float) -> void:
	if not _reading(): _time -= dt
	_warned = maxf(0.0, _warned - dt)
	if danger == 2:
		_finish("seen")
		return
	if danger == 1 and _warned <= 0.0 and _hook != "caught":
		_warned = 6.0
		_sus_t = 1.2
		if _chat in ["gap", "react"]:
			_say_line(COPS, "lookout")
			_chat_go("react")
		else:
			_float(I18n.row_text(COPS), Vector2(240, 100), C_WARM, 1.6)
			_play("lookout")
		_act_flip = lamp_side > 0.0
		_sfx(LAMP_SFX if law.main.newlook and ResourceLoader.exists("res://planets/audio/sfx/%s.wav" % LAMP_SFX) else "nav_alert")
	if _auto:
		_auto_tick()
	else:
		# 瞄准：只有键盘。角度从左上（-172°）到右上（-8°）：← 让手往左
		var turn := 0.0
		if Input.is_key_pressed(KEY_LEFT) or Input.is_key_pressed(KEY_A):
			turn -= 1.0
		if Input.is_key_pressed(KEY_RIGHT) or Input.is_key_pressed(KEY_D):
			turn += 1.0
		# 飞出去以后（作者 12-23：「飞出去以后按左右键，会有一个很轻微的偏移」）：只推这一发，不动下一发的瞄准
		_steer = turn if _hook == "out" else 0.0
		if _hook in ["out", "grab", "caught"]:
			turn = 0.0
		var spd := AIM_FINE if Input.is_key_pressed(KEY_SHIFT) else AIM_SPEED
		_aim = clampf(_aim + turn * spd * dt, AIM_MIN, AIM_MAX)
		if _hook == "idle":
			_tip = _start(_aim)
	if _hook != "caught":          # 被抓着的时候不逼着答话
		_chat_tick(dt)
	if not _reading(): _self_tick(dt)
	_reach_tick(dt)
	_hook_tick(dt)
	_hand_tick(dt)
	if _held >= 0:                 # 东西滑进手心，不是一下跳过去
		_items[_held]["pos"] = (_items[_held]["pos"] as Vector2).lerp(_held_pos(), 1.0 - exp(-30.0 * dt))
	if _time <= 0.0:
		_time = 0.0
		_finish("end_time")
	elif _items.all(func(it): return it["taken"]) and _hook == "idle" and _flyers.is_empty():
		_finish("end_all")


# ================================================================ 一心二用：边偷边聊
func _chat_go(st: String) -> void:
	_chat = st
	_chat_t = 0.0


func _chat_tick(dt: float) -> void:
	_chat_t += dt
	if not _reading(): _attn = maxf(0.0, _attn - DRIFT * dt)
	# 走神条见底：话说到一半也要停下来看一眼包（刚选完的那句让他先反应完）
	if not _reading() and _attn <= 0.0 and _reach == "" and _reach_wait < 0.0 and _chat in ["gap", "ask", "pick"]:
		_opts = []
		_say = ""
		_chat_go("peek")
		_sus_t = PEEK_SEC
		_play("peek")
		_sfx("nav_alert")
	match _chat:
		"gap":
			if _chat_t > 0.5 and _phase_t > 0.7:
				_next_talk()
		"ask":                    # 问题显示完整才接受选项输入
			if _say == "" or _say_t > _say.length() * _say_step():
				_open_pick()
		"pick":
			if _auto and _chat_t > 1.5:
				_sel = randi() % _opts.size()
				_choose()
		"said":
			if _chat_t > 0.7:
				_opts = []
				_say_line(_chosen["r"], _chosen.get("act", "stroke"))
				_attn = clampf(_attn + float(_chosen["d"]), 0.0, 1.0)
				if float(_chosen["d"]) < 0.0:
					_sus_t = 1.8
				if _chosen.has("lie"):
					_sus_t = 2.6
					_alarm_t = 1.2
					_reach_wait = 1.4          # 话说完，手就伸进来了
					_sfx("nav_alert")
				elif _chosen.has("inspect") and _reach == "":
					_inspect = _chosen.inspect
					_reach_wait = 1.4
				elif float(_chosen["d"]) >= 0.3 and _reach == "feel":
					_reach_left -= REACH_TALK
				_chat_go("react")
		"react":
			if _say == "":
				_chat_go("gap")
		"peek":
			if _chat_t > PEEK_SEC:       # 先低头看，再伸手
				_attn = 0.5
				_say_line(_talk["reach"].pick_random(), "peek")
				_reach_in()
				_chat_go("react")


## 下一题：先问和前面说过的话有关的；每三轮、或者他快不聊了的时候，轮到我们起话头
func _next_talk() -> void:
	_chat_n += 1
	_q = {}
	if _attn >= PEEK_WARN and _chat_n - _again_n >= AGAIN_GAP and _ask_again():
		return
	var follow: Array = []
	var fresh: Array = []
	for q: Dictionary in _talk["questions"]:
		if _asked.has(q["id"]):
			continue
		# 对上柜台里发生的事才追问，答漏嘴沿用 inspect 的预警和查包动作。
		if q.has("memory"):
			var counter: Dictionary = law.eco.s.places.get("canyon",{}).get("counter",{})
			var memory: String = q.memory
			if memory=="supper" and counter.get("supper",false):
				follow.append(q)
			elif memory==counter.get("paving",""):
				follow.append(q)
		elif not q.has("need"):
			fresh.append(q)
		elif _facts.has(q["need"]) and _chat_n - int(_fact_n[q["need"]]) >= 2:
			follow.append(q)
	if follow.is_empty() and (fresh.is_empty() or _chat_n % 3 == 0 or _attn < PEEK_WARN):
		var pool: Array = (_talk["topics"] as Array).filter(func(o): return not _asked.has(o["t"][0]))
		if pool.size() < 3:
			pool = (_talk["topics"] as Array).duplicate()
		pool.shuffle()
		_opts = pool.slice(0, 3)
		_open_pick()
		return
	_q = (follow if not follow.is_empty() else fresh).pick_random()
	_asked[_q["id"]] = true
	_opts = []
	_say_line(_q["q"], _q.get("act", "point"))
	_chat_go("ask")


## 把前面问过的一题再问一遍，三个答案一样，只有第一次说的那个对得上。没有够久以前的题 → false
func _ask_again() -> bool:
	for q: Dictionary in _talk["questions"]:
		if not _said.has(q["id"]) or _chat_n - int(_said[q["id"]]["n"]) < AGAIN_GAP:
			continue
		var first: Dictionary = _said[q["id"]]["o"]
		var opts: Array = []
		for o: Dictionary in q["opts"]:
			var d := o.duplicate()
			var same: bool = o["t"][0] == first["t"][0]
			d.erase("inspect")  # 追问只核对说法，不再按第一回的答案翻包
			d["d"] = AGAIN_OK if same else AGAIN_BAD
			d["act"] = "show" if same else "point"
			if same:
				d["r"] = _talk["again_ok"].pick_random()
				d.erase("belief")
			else:
				var row: Array = _talk["again_bad"].pick_random()
				d["r"] = [0, 1, 2].map(func(i): return row[i] % str(first["t"][i]).trim_suffix("。").trim_suffix("."))
				d["lie"] = first
			opts.append(d)
		_said.erase(q["id"])          # 一题只再问一次
		_again_n = _chat_n
		_q = {"id": q["id"], "opts": opts}
		_opts = []
		_say_line(q["again"], "stroke")
		_chat_go("ask")
		return true
	return false


func _open_pick() -> void:
	if _q.has("opts"):
		_opts = (_q["opts"] as Array).duplicate()
		_opts.shuffle()
	_sel = 0
	_sfx("choice_ring")
	_chat_go("pick")


func _choose() -> void:
	_chosen = _opts[_sel]
	_asked[_chosen["t"][0]] = true
	if _q.has("again"):
		_said[_q["id"]] = {"o": _chosen, "n": _chat_n}
	if _chosen.has("lie"):             # 改口了：第一次说的不算了
		var first: Dictionary = _chosen["lie"]
		_facts.erase(first.get("set", ""))
		_beliefs.erase(first.get("belief"))
		if _talk["liar"] not in _beliefs:
			_beliefs.append(_talk["liar"])
	if _chosen.has("set"):
		_facts[_chosen["set"]] = true
		_fact_n[_chosen["set"]] = _chat_n
	if _chosen.has("belief"):
		_beliefs.append(_chosen["belief"])
	_say = ""
	_sfx("ui_click")
	_chat_go("said")


# ================================================================ 他的手伸进包里摸
## 没起疑也自己伸手进来的（卖布的，老在包里摸料子）：先低头看 PEEK_SEC 秒，再进来。不打断说话
func _self_tick(dt: float) -> void:
	if _self_in == INF or _hook == "caught": return
	if _reach != "" or _reach_wait >= 0.0 or _chat == "peek":      # 已经进来了、正要进来：等抽走了再数
		_peek_t = 0.0
		return
	var was := _self_in
	_self_in -= dt
	_peek_t = _self_in if _self_in < PEEK_SEC else 0.0
	if was >= PEEK_SEC and _self_in < PEEK_SEC and _say == "": _play("peek")
	if _self_in > 0.0: return
	_peek_t = 0.0
	_inspect = rule.hand.get("inspect", "")
	_reach_in()
	_reach_left = float(rule.hand.sec)


func _reach_in() -> void:
	_reach_wait = -1.0
	if _reach == "in" or _reach == "feel":
		_reach_left += 3.0              # 已经在里面了：再多摸一会儿
		return
	_reach_n += 1
	_reach_left = minf(REACH_MAX, REACH_SEC + REACH_MORE * (_reach_n - 1))
	_reach_spot(_inspect)
	_inspect = ""
	_rp = Vector2(_rp_to.x, AREA.position.y - 30.0)
	_reach_go("in")
	_sfx("chair_drag")


func _reach_go(st: String) -> void:
	_reach = st
	_reach_t = 0.0
	_reach_pat = 0.0


## 提到的物品还在，就先摸那里。换地方时手不穿过竖隔带。
func _reach_spot(wanted := "") -> void:
	var left: Array = _items.filter(func(it): return not it["taken"])
	var lane := _reach_lane(_rp.x) if _reach == "feel" else Vector2(130, 290)
	if _reach == "feel":
		left = left.filter(func(it): return _reach_lane(it.pos.x) == lane)
	var p := Vector2(randf_range(lane.x, lane.y), randf_range(120, 190))
	if not left.is_empty() and randf() < 0.75:
		p = left.pick_random()["pos"] + Vector2(randf_range(-12, 12), randf_range(4, 18))
	if wanted != "":
		for it: Dictionary in left:
			if it.id == wanted:
				p = it.pos + Vector2(0, 6)
				break
	if _reach != "feel": lane = _reach_lane(p.x)
	_rp_to = p.clamp(Vector2(lane.x, 108), Vector2(lane.y, 200))


func _reach_lane(lane_x: float) -> Vector2:
	var lo := 108.0
	var hi := 370.0
	for strap: Rect2 in _dividers:
		if strap.size.x >= strap.size.y: continue
		if lane_x > strap.position.x: lo = maxf(lo, strap.end.x + 17.0)
		else: hi = minf(hi, strap.position.x - 16.0)
	return Vector2(lo, hi)


func _reach_tick(dt: float) -> void:
	_reach_grip = maxf(0.0, _reach_grip - dt)
	if _reach_wait >= 0.0:
		_reach_wait -= dt
		if _reach_wait < 0.0:
			_reach_in()
	if _reach == "":
		return
	_reach_t += dt
	if _hook == "caught":
		_caught_tick(dt)
		return
	match _reach:
		"in":
			_rp = _rp.lerp(_rp_to, 1.0 - exp(-5.0 * dt))
			if _reach_t > 0.8:
				_reach_go("feel")
		"feel":
			_reach_left -= dt
			if _reach_grip <= 0.0:                       # 攥着的时候停一下
				var v := (_rp_to - _rp) * 3.0
				_rp += v.limit_length(70.0) * dt
			if _rp.distance_to(_rp_to) < 3.0:
				_reach_pat += dt
				if _reach_pat > 0.9:
					_reach_pat = 0.0
					_reach_spot()
			if _reach_left <= 0.0:
				_float(I18n.row_text(_talk["done"].pick_random()), _bubble_at(), C_TEXT, 1.0)
				_reach_go("out")
				_sfx("chair_drag")
		"out":
			_rp.y -= (40.0 + 420.0 * _reach_t) * dt
			if _rp.y < AREA.position.y - 45.0:
				_reach = ""
				_attn = maxf(_attn, 0.45)
				if _self_in != INF: _self_in = float(rule.hand.gap)
	if _reach in ["in", "feel"] and _hook in ["out", "grab", "back"] and not _free \
			and _reach_near(_tip).distance_to(_tip) < REACH_R + HOOK_R:
		_catch()


# ---------------------------------------------------------------- 被他抓住，挣脱
func _catch() -> void:
	_hook = "caught"
	_tug = 0
	_tug_side = 0
	_tug_t = 0.0
	_wig = 0.0
	_caught_at = _tip
	_steer = 0.0
	_touched += 1
	law.eco.guard_pocket(owner_id)
	_reach_say("feel", 1.4)
	_sfx("pat")


## 两只手一起晃：每按一下往那边猛地一歪，再弹回来；他的拳头慢半拍跟着
func _caught_tick(dt: float) -> void:
	_tug_t += dt
	_wig = lerpf(_wig, 0.0, 1.0 - exp(-9.0 * dt))
	_tip = _caught_at + Vector2(_wig, -absf(_wig) * 0.3)
	# 他攥的是我们的手指，手掌露在外面
	_rp = _rp.lerp(_tip + Vector2.from_angle(_hand_a) * 9.0 + Vector2(0, 14), 1.0 - exp(-22.0 * dt))
	if _tug_t >= TUG_SEC:
		_let_go(false)


func _tug_key(side: int) -> void:
	if _hook != "caught" or side == _tug_side:      # 要左右轮流
		return
	_tug_side = side
	_tug += 1
	_wig = 5.0 * side
	_sfx("small_click")
	if _tug >= TUG_N:
		_let_go(true)


func _let_go(won: bool) -> void:
	if not won and kit.get("strict", false): return _finish("caught")
	_tip = _caught_at
	_hook = "back"
	_free = true
	_reach_grip = 0.45
	if won:
		_reach_say("free")
		_sfx("rope_throw")
	elif _held >= 0:
		_reach_left += 2.0
		_reach_say("take")
		_take_back()
	else:
		_reach_left += 2.0
		_reach_say("lose")
	_reach_spot()


## 他的手连胳膊是一条竖着的胶囊：离 p 最近的那一点
func _reach_near(p: Vector2) -> Vector2:
	return Vector2(_rp.x, minf(p.y, _rp.y))


func _take_back() -> void:
	var p: Vector2 = _items[_held]["pos"]
	p = p.clamp(AREA.position + Vector2(10, 10), AREA.end - Vector2(10, 26))
	for rr in _dividers:
		if (rr as Rect2).grow(8.0).has_point(p):         # 掉在皮带上够不着：放回老地方
			p = _items[_held]["home"]
	_items[_held]["pos"] = p
	_held = -1
	_sfx("pat")


func _reach_say(k: String, more := 1.0) -> void:
	_floats = _floats.filter(func(f): return f["c"] != C_WARM)      # 上一句还没飘走就换掉，不叠在一起
	_float(I18n.row_text(_talk[k].pick_random()), _bubble_at(), C_WARM, more)


## 包里飘的字放哪：他手的下面一点，左右不出包
func _bubble_at() -> Vector2:
	if _hook == "caught":          # 让开挣脱的提示框
		return Vector2(clampf(_tip.x, AREA.position.x + 82.0, AREA.end.x - 82.0), clampf(_tip.y + 40.0, 120.0, 240.0))
	return Vector2(clampf(_rp.x, AREA.position.x + 82.0, AREA.end.x - 82.0), clampf(_rp.y + 26.0, 120.0, 226.0))


func _finish(why: String) -> void:
	if mode != "play":
		return
	_end = why
	if why == "seen": law.eco.guard_pocket(owner_id)
	if _held >= 0:                 # 时间到，手里那件不算。头两回给灯赶出来：抓着的那件跟着手一起走，算她的
		var it: Dictionary = _items[_held]
		if why == "seen" and _hook != "caught" and rule.get("keep", false) and law.eco.steal(owner_id, it["id"]).ok:
			_took.append(it["id"])
			it["taken"] = true
			_loot.append(_held)
			_slot_t.append(9.0)
			_sfx("pickup")
		else: _take_back()
	if _hook in ["out", "grab", "caught"]:
		_hook = "back"
	_steer = 0.0
	_floats.clear()
	_set_mode("settle")
	_sfx("kitchen_timer" if why == "end_time" else "nav_alert" if why in QUICK else "hatch_close")


# ================================================================ 钩爪
func _fire() -> void:
	if mode != "play" or _hook != "idle":
		return
	_reset_hook()
	_hook = "out"
	_dir = Vector2.from_angle(_aim)
	_aim0 = _aim
	_sfx("rope_throw")


## 伸到头 / 抓到东西：停一下，手指合拢，再往回收
func _grab(hit: int) -> void:
	_held = hit
	_hook = "grab"
	_grab_t = 0.0
	if hit >= 0:
		_puff(_items[hit]["pos"], -_dir, 6, Color("#e8c98a"))
		if _items[hit]["tied"]:              # 线那头在他手指上：一扯就醒，低头来看
			_attn = 0.0
			_alarm_t = 1.2
			_sfx("tools_clink")
		elif rule.get("noise", {}).has(_items[hit]["id"]):      # 陶的，一抓就响：罐子晃、出声、条往下掉，同一下
			_clat_t = 0.0
			_clat_from = _attn
			_attn = maxf(0.0, _attn - float(rule.noise[_items[hit]["id"]]))
			_sfx("lid_clink" if _items[hit]["id"] == "jar" else "cup_clink")
			_puff(_items[hit]["pos"], Vector2.UP, 5, Color("#f0c890"))
			return
		_sfx("pickup")


## 往按着的那一边轻轻拐：向上飞、向下飞都是「按右就往右」；已经横着飞了就推不动
func _steer_by(s: float) -> void:
	var a := _steer * STEER * s * clampf(-_dir.y * 3.0, -1.0, 1.0)
	_dir = _dir.rotated(a)
	_bend += a
	if _tip.distance_to(_path[_path.size() - 1]) >= STEER_STEP:
		_path.append(_tip)
		_turns.append(_bend)
		_bend = 0.0


func _hook_tick(dt: float) -> void:
	match _hook:
		"out":
			var dist := HOOK_OUT * dt
			while dist > 0.0 and _hook == "out":
				var s := minf(STEP, dist)
				dist -= s
				var r: Array = _advance(_tip, _dir, s)
				var was := _dir
				_dir = r[1]
				if _steer != 0.0 and not r[2]:
					_steer_by(s)
				_tip = r[0]
				_len += s
				if r[2]:
					_path.append(_tip)
					_turns.append(_bend + angle_difference(was.angle(), _dir.angle()))
					_bend = 0.0
					_bounces += 1
					_kick = (was - _dir).normalized() * 1.6
					_puff(_tip + _kick, _dir, 5, Color("#8c7884"))
					_sfx("small_click")
					if _bounces > MAX_BOUNCE:
						_grab(-1)
						break
				var hit := _hit_item(_tip)
				if hit >= 0:
					_grab(hit)
				elif _len >= MAX_LEN:
					_grab(-1)
		"grab":
			_grab_t += dt
			if _grab_t >= GRAB_SEC:
				_hook = "back"
		"back":
			var speed := HOOK_EMPTY
			if _held >= 0:
				speed = HOOK_FLEE if _free else PULL_BASE * float(rule.get("pull", 1.0)) / (1.0 + PULL_K * float(int(_items[_held]["w"]) - 1))
			var d2 := speed * dt
			while d2 > 0.0 and _hook == "back":
				var target: Vector2 = _path[_path.size() - 1]
				var gap := _tip.distance_to(target)
				if gap <= d2:
					_tip = target
					d2 -= gap
					if _path.size() <= 1:
						_hook_home()
					else:
						_path.pop_back()
						_turns.pop_back()
				else:
					_tip += (target - _tip) / gap * d2
					d2 = 0.0


## 抓着的东西攥在拳头里：比指根再往手指那边一点
func _held_pos() -> Vector2:
	return _wrist() + Vector2.from_angle(_hand_a) * (REACH + 8.0)


## 手臂的折线：包口的手腕 → 起点 → 每个反弹点 → 指根
func _route() -> Array:
	var r: Array = [WRIST]
	if _hook != "idle":
		r.append_array(_path)
	r.append(_tip)
	return r


## 手腕在哪：顺着手臂从指根往回量 REACH。袖子画到这里为止，手套也钉在这里，所以怎么转都是连着的
func _wrist() -> Vector2:
	return _cut_route().back()


func _cut_route() -> Array:
	if _hook == "idle":
		return [WRIST]
	var r := _route()
	var left := REACH
	while r.size() > 1:
		var b: Vector2 = r[r.size() - 1]
		var a: Vector2 = r[r.size() - 2]
		var ln := a.distance_to(b)
		if ln > left:
			r[r.size() - 1] = b.move_toward(a, left)
			return r
		left -= ln
		r.pop_back()
	return r


## 手套该朝哪：出手的角度 + 走过的每个弯。一个弯不是一下拐完，指根离开它 TURN_LEN 这么远才拐完
## （手腕正好在弯上时拐了一半）；收回来时照原样倒着转。只会往一个方向转，所以不抽。
func _hand_to() -> float:
	if _hook == "idle":
		return _aim
	var a := _aim0
	var far := 0.0
	var from := _tip
	for i in range(_path.size() - 1, 0, -1):
		far += from.distance_to(_path[i])
		from = _path[i]
		a += float(_turns[i - 1]) * smoothstep(0.0, TURN_LEN, far)
	return a


func _hand_tick(dt: float) -> void:
	_hand_a = lerpf(_hand_a, _hand_to(), 1.0 - exp(-20.0 * dt))


func _hook_home() -> void:
	if _held >= 0:
		var it: Dictionary = _items[_held]
		if not law.eco.steal(owner_id, it["id"]).ok:      # 自己的包满了：掉回老地方
			it["pos"] = it["home"]
			_float(_tx("full"), ORIGIN + Vector2(0, -10), C_WARN)
			_reset_hook()
			return
		_took.append(it["id"])
		it["taken"] = true
		_loot.append(_held)
		_slot_t.append(9.0)
		_flyers.append({"k": _loot.size() - 1, "from": it["pos"], "t": 0.0})
		_float("+ " + I18n.row_text(it["name"]), ORIGIN + Vector2(0, -10), C_OK)
		_react_t = 1.6
		if _chat == "gap":          # 正聊着就不打断；空着才嘀咕
			_mutter()
	_reset_hook()


## 走一小步：碰包壁、碰隔层就反弹。返回 [新位置, 新方向, 这一步有没有反弹]
func _advance(p: Vector2, d: Vector2, s: float) -> Array:
	var np := p + d * s
	var bounced := false
	var lo := AREA.position + Vector2(HOOK_R, HOOK_R)
	var hi := AREA.end - Vector2(HOOK_R, HOOK_R)
	if np.x < lo.x:
		np.x = lo.x + (lo.x - np.x)
		d.x = absf(d.x)
		bounced = true
	elif np.x > hi.x:
		np.x = hi.x - (np.x - hi.x)
		d.x = -absf(d.x)
		bounced = true
	if np.y > hi.y:
		np.y = hi.y - (np.y - hi.y)
		d.y = -absf(d.y)
		bounced = true
	elif np.y < lo.y:
		np.y = lo.y + (lo.y - np.y)
		d.y = absf(d.y)
		bounced = true
	for rr in _dividers:
		var e: Rect2 = (rr as Rect2).grow(HOOK_R)
		if e.has_point(np):
			if p.x <= e.position.x or p.x >= e.end.x:
				d.x = -d.x
			else:
				d.y = -d.y
			np = p
			bounced = true
	return [np, d, bounced]


func _hit_item(p: Vector2) -> int:
	for i in _items.size():
		var it: Dictionary = _items[i]
		if it["taken"] or i == _held:
			continue
		if p.distance_to(it["pos"]) <= float(it["r"]) + HOOK_R:
			return i
	return -1


## 沿瞄准方向模拟一遍。limit_bounce 次反弹以后再走 tail 就停（预览）；
## 返回 {"pts": 折线, "hit": 碰到的东西（-1 没碰到）}
func _trace(dir: Vector2, limit_bounce: int, tail: float) -> Dictionary:
	var p := _start(dir.angle())
	var d := dir
	var pts: Array = [p]
	var length := 0.0
	var b := 0
	var left := tail
	while length < MAX_LEN:
		var r: Array = _advance(p, d, STEP * 2.0)
		p = r[0]
		d = r[1]
		length += STEP * 2.0
		if r[2]:
			pts.append(p)
			b += 1
			if b > MAX_BOUNCE:
				break
		if b >= limit_bounce:
			left -= STEP * 2.0
			if left <= 0.0:
				break
		var h := _hit_item(p)
		if h >= 0:
			pts.append(p)
			return {"pts": pts, "hit": h}
	pts.append(p)
	return {"pts": pts, "hit": -1}


# ================================================================ 自动玩（QA）
func _auto_tick() -> void:
	if _hook == "caught" and _tug_t > 0.17 * (_tug + 1):
		_tug_key(1 if _tug_side < 0 else -1)
	if _hook != "idle":
		return
	var best := -1.0
	var best_a := 0.0
	var found := false             # 角度现在是负的，不能拿 best_a >= 0 当「找到了」
	var a := AIM_MIN
	while a <= AIM_MAX:
		var tr: Dictionary = _trace(Vector2.from_angle(a), MAX_BOUNCE + 1, 0.0)
		var h: int = tr["hit"]
		# 擦着皮带角过去的不算：左右各偏一点也得打中同一件，不然差一帧就弹到别处去
		for e in [-0.012, 0.012]:
			if h >= 0 and _trace(Vector2.from_angle(a + e), MAX_BOUNCE + 1, 0.0)["hit"] != h:
				h = -1
		if h >= 0:
			var it: Dictionary = _items[h]
			var score := float(it["v"]) / float(it["w"])
			if score > best:
				best = score
				best_a = a
				found = true
		a += 0.0174533
	if found:
		_aim = best_a
		_hand_a = best_a
		_fire()


# ================================================================ 输入（只有键盘）
func _unhandled_key_input(event: InputEvent) -> void:
	if _auto:
		return
	var ke := event as InputEventKey
	if ke == null or ke.echo:
		return
	if not ke.pressed:
		return
	if mode == "play" and _hook == "caught":
		if ke.keycode in [KEY_LEFT, KEY_A]:
			_tug_key(-1)
		elif ke.keycode in [KEY_RIGHT, KEY_D]:
			_tug_key(1)
	match ke.keycode:
		KEY_SPACE:
			if mode == "result":
				_go_back()
			elif mode == "play" and _hook == "idle":
				_fire()
		KEY_R:
			if mode == "result":
				_go_back()
		KEY_UP, KEY_W, KEY_DOWN, KEY_S:
			if mode == "play" and _chat == "pick":
				_sel = posmod(_sel + (-1 if ke.keycode in [KEY_UP, KEY_W] else 1), _opts.size())
				_sfx("small_click")
		KEY_ENTER, KEY_KP_ENTER:
			if mode == "play" and _chat == "pick":
				_choose()
		KEY_X, KEY_J, KEY_ESCAPE:
			if mode == "play" and _hook != "caught":
				_finish("end_quit")
			elif mode == "result":
				_go_back()


## 结算看完：拉上拉链回街上
func _go_back() -> void:
	if _phase_t < 0.5:
		return
	_sfx("wire_scrape")
	_set_mode("leave")


# ================================================================ 声音（先借项目里现成的，拉链声要补）
## 挂在 law 上，不挂在界面上：界面走了，没放完的那一截照样放完，不掐断。from 从第几秒起，pitch 放快几倍
func _sfx(n: String, from := 0.0, pitch := 1.0) -> void:
	var path := "res://planets/audio/sfx/%s.wav" % n
	if DisplayServer.get_name() == "headless" or not ResourceLoader.exists(path):      # 自测跑得比声音快，退出时会报没放完
		return
	var a := AudioStreamPlayer.new()
	a.stream = load(path)
	a.bus = "SFX" if AudioServer.get_bus_index("SFX") >= 0 else "Master"
	a.volume_db = -6.0
	a.pitch_scale = pitch
	law.add_child(a)
	a.play(from)
	a.finished.connect(a.queue_free)


## more：多停几秒再飘走
func _float(s: String, p: Vector2, c: Color, more := 0.0) -> void:
	_floats.append({"s": s, "p": p, "t": -more, "c": c})


# ================================================================ 画
## 图是 960×540 密度的：按 0.5 画，左上角落在半格（= 一个像素）上
func _spr(n: String, at: Vector2, tint := Color.WHITE) -> void:
	var t: Texture2D = _tex.get(n)
	if t != null:
		_cv.draw_texture_rect(t, Rect2(_snap(at), t.get_size() * 0.5), false, tint)


func _spr_mid(n: String, center: Vector2, tint := Color.WHITE) -> void:
	var t: Texture2D = _tex.get(n)
	if t != null:
		_spr(n, center - t.get_size() * 0.25, tint)
	elif _tex.has(n):                                # 图还没画的东西：先一个小色块
		var c: Color = law.stand_in(n)
		var b := Rect2(_snap(center - Vector2(6, 6)), Vector2(12, 12))
		_cv.draw_rect(b, c.darkened(0.45) * tint)
		_cv.draw_rect(b.grow(-1.0), c * tint)
		_cv.draw_rect(Rect2(b.position + Vector2(2, 2), Vector2(4, 2)), c.lightened(0.35) * tint)


## 横着排的多帧图里的一帧
func _spr_frame(n: String, f: int, w: int, at: Vector2, tint := Color.WHITE) -> void:
	var t: Texture2D = _tex.get(n)
	if t != null:
		_cv.draw_texture_rect_region(t, Rect2(at, Vector2(w, t.get_height()) * 0.5), Rect2(f * w, 0, w, t.get_height()), tint)


func _snap(p: Vector2) -> Vector2:
	return (p * 2.0).round() / 2.0


func _paint() -> void:
	if _font == null:
		return
	_off = Vector2.ZERO
	_cv.draw_set_transform(Vector2.ZERO)
	_cv.draw_rect(Rect2(0, 0, 480, 270), C_BG)
	# 进来时各自错开一点就位：立绘从上、包从下、面板从两边，手最后伸上来
	var late := 1.0 - _ease((_enter - 0.8) / 0.9)
	var rise := _hand_dy + 40.0 * (1.0 - _ease((_enter - 1.05) / 0.65))
	if mode == "leave":                # 回去时底下是结算，不用再动一遍
		late = 0.0
	_group(Vector2(0, -14.0 * late))
	_draw_portrait()
	_group(Vector2(0, 16.0 * late + _breathe()) + _kick)
	_draw_bag(rise)
	if _side < 1.0:
		_group(Vector2(-16.0 * late - 96.0 * _side, 0))
		_draw_left()
		_group(Vector2(16.0 * late + 96.0 * _side, 0))
		_draw_right()
	_group(Vector2.ZERO)
	_draw_cue()
	for f in _flyers:                  # 偷到的东西划一道弧进格子
		var k := _smooth(f["t"] / FLY_SEC)
		var p := (f["from"] as Vector2).lerp(_slot_at(f["k"]) + Vector2(11, 11), k) - Vector2(0, 34.0 * sin(k * PI))
		_spr_mid(_items[_loot[f["k"]]]["id"], p + Vector2(1.5, 2), C_SHADOW)
		_spr_mid(_items[_loot[f["k"]]]["id"], p)
	for f in _floats:
		var k: float = maxf(0.0, f["t"] / 1.2)
		var c: Color = f["c"]
		c.a = 1.0 - k
		_text(f["s"], f["p"] - Vector2(0, 10.0 * k), c, HORIZONTAL_ALIGNMENT_CENTER)
	if (mode == "result" or mode == "leave") and _end not in QUICK:
		_draw_result()
	if mode == "enter" or mode == "leave":
		_draw_cover()


## 街上那一下跟着进来，一两秒就散：卖菜的飘几粒水雾，卖布的那块布的影子从包上掀过去。卖罐子的是整个包跟着鼾声起伏，见 _breathe()
func _draw_cue() -> void:
	if cue != "blind" or _cue_t >= CUE_SEC:
		return
	var left := CUE_SEC - _cue_t
	if owner_id == "greens_seller":
		for i in 70:
			var r := fposmod(sin(i * 12.9898 + 4.1) * 43758.5453, 1.0)
			var q := fposmod(sin(i * 78.233 + 1.7) * 24634.6345, 1.0)
			var p := Vector2(150.0 + 210.0 * r + 5.0 * sin(_cue_t * 2.0 + i), 40.0 + 120.0 * q + _cue_t * (22.0 + 34.0 * r))
			_cv.draw_rect(Rect2(_snap(p), Vector2(1.5, 1.0) if i % 4 == 0 else Vector2.ONE), Color(0.99, 0.94, 0.86, 0.8 * minf(left * 1.6, 1.0) * (0.5 + 0.5 * q)))
	elif owner_id == "cloth_seller":
		var up := _smooth(_cue_t / CUE_SEC)
		var x := AREA.position.x
		while x < AREA.end.x:
			var low := lerpf(208.0, 70.0, up) + 7.0 * sin(x / 41.0 + _cue_t * 2.6) + 3.0 * sin(x / 17.0 - _cue_t * 3.4)      # 布边一起一落
			for k in 3:                              # 边上虚三道
				var h := low - k * 5.0 - AREA.position.y
				if h > 0.0:
					_cv.draw_rect(Rect2(x, AREA.position.y, 2.0, roundf(h)), Color(0.13, 0.06, 0.07, 0.17))
			x += 2.0


## 卖罐子的还在打鼾：头一两秒整个包慢慢起、慢慢落
func _breathe() -> float:
	if cue != "blind" or owner_id != "jar_seller" or _cue_t >= CUE_SEC:
		return 0.0
	return -2.5 * sin(PI * clampf(_cue_t / CUE_SEC, 0.0, 1.0)) * absf(sin(PI * _cue_t / 0.8))


## 接下来画的这一组整体错开多少
func _group(off: Vector2) -> void:
	_off = off
	_xf(Vector2.ZERO)


## at / rot 用来画转过角度的东西（钩爪）
func _xf(at: Vector2, rot := 0.0) -> void:
	_cv.draw_set_transform(_snap(_off + at), rot)


## 市集这幅画沿着中间的拉链裂开（作者 12-23：「过渡有点问题，可以优化一下」）。一条时间线 _enter，回去时倒着走：
##   0～0.25 拉链浮出来 → 0.2～0.95 拉头从左划到右，后面的口子跟着张开 → 0.7～1.6 两片往上下退出屏幕，中间先开、两头跟上。
## 一列 3 像素：上半片、下半片各往外挪 g，边上缝着布带和齿，口子里落一道影子。
func _draw_cover() -> void:
	var market := _world.get_texture()
	var za := _smooth(_enter / 0.25)
	var sx := lerpf(12.0, 500.0, _smooth((_enter - 0.2) / 0.75))
	var open := clampf((_enter - 0.7) / 0.9, 0.0, 1.0)
	_cv.draw_rect(Rect2(0, 0, 480, 270), Color(C_BG, 0.7 * (1.0 - _smooth((_enter - 0.6) / 0.9))))     # 口子里先是暗的
	var mid := 135.0
	var x := 0.0
	var i := 0
	while x < 480.0:
		var d := sx - x
		var g := 0.0
		if d > 0.0:
			g = 20.0 * (1.0 - exp(-d / 80.0)) + 165.0 * _smooth(open * 1.3 - 0.3 * pow((x - 240.0) / 240.0, 2.0))      # 圆弧，中间不出尖角
		g = roundf(g * 2.0) / 2.0
		if g < mid:
			_cv.draw_texture_rect_region(market, Rect2(x, 0, 3, mid - g), Rect2(x * 2.0, g * 2.0, 6, (mid - g) * 2.0))
			_cv.draw_texture_rect_region(market, Rect2(x, mid + g, 3, mid - g), Rect2(x * 2.0, 270, 6, (mid - g) * 2.0))
		if g < mid + 10.0:
			for q in 3:                        # 布压在上面的影子
				var h := minf(g, 3.0 * (q + 1))
				_cv.draw_rect(Rect2(x, mid - g, 3, h), Color(0.01, 0.01, 0.03, 0.22))
			_cv.draw_rect(Rect2(x, mid - g - 7.0, 3, 7), Color(C_TAPE, za))
			_cv.draw_rect(Rect2(x, mid + g, 3, 7), Color(C_TAPE, za))
			_cv.draw_rect(Rect2(x, mid - g - 7.0, 3, 0.5), Color(0.42, 0.33, 0.36, za))
			_cv.draw_rect(Rect2(x, mid + g + 6.5, 3, 0.5), Color(0.08, 0.05, 0.07, za))
			if i % 2 == 0:
				_tooth(_tex.get("zip_tooth_a"), Vector2(x, mid - 3.0 - g), C_WARM, Color(1, 1, 1, za))
			else:
				_tooth(_tex.get("zip_tooth_b"), Vector2(x, mid - 1.0 + g), C_WARM, Color(1, 1, 1, za))
		x += 3.0
		i += 1
	_spr("zip_slider", Vector2(sx - 5.0, mid - 7.0), Color(1, 1, 1, za))


func _tooth(t: Texture2D, p: Vector2, fallback: Color, tint := Color.WHITE) -> void:
	if t != null:
		_cv.draw_texture_rect(t, Rect2(_snap(p), t.get_size() * 0.5), false, tint)
	else:
		_cv.draw_rect(Rect2(p.round(), Vector2(3, 4)), fallback * tint)


func _panel(r: Rect2) -> void:
	_cv.draw_rect(r, C_PANEL)
	_spr("panel_side", r.position)


## 头用哪一帧：0 睁眼 1 半闭 2 闭眼 3 往左瞟 4 起疑 5 看玩家
func _expr() -> int:
	if mode == "result":
		return 5
	if _cue_t < CUE_SEC and cue != "plain":
		return 4 if cue == "stare" else 2 if _cue_t < CUE_SEC - 0.15 else 1      # 看不见的时候眼睛闭着，再慢慢睁开
	if _blink_t < 0.0:
		return 2 if _blink_t < -0.07 and _blink_t > -0.16 else 1
	if _react_t > 0.0:
		return 4 if _react_t > 0.5 else 5
	if _sus_t > 0.0:
		return 4
	return 3 if _look < 0.0 else 0


## ---- 说话（作者 12-23：「这些立绘应该是有3到4帧张嘴说话的帧数的……嘴巴是在胡子里面的」）
## 少了东西，嘀咕一句；说过了就只做动作
func _mutter() -> void:
	var act: String = MUTTER_ACT.pick_random()
	var row: Array = kit.get("mutter", MUTTER.get(owner_id, []))
	if _muttered or row.is_empty(): return _play(act)
	_muttered = true
	_say_line(row, act)


## 说一句，配一个动作
func _say_line(row: Array, act: String) -> void:
	_say = I18n.row_text(row)
	_say_t = 0.0
	_play(act)


func _play(a: String) -> void:
	_act = a
	_act_flip = false
	_act_i = 0
	_act_t = 0.0
	_act_loop = false
	_pose = ACTS[a]["in"][0]


## 一步一步换帧；头和身子的位移用追的，几帧之内到位，所以不会一格一格地跳
func _act_tick(dt: float) -> void:
	if _act == "":
		_pose = ACT_REST
		_act_next -= dt
		if _act_next <= 0.0 and _say == "" and mode != "result":
			_act_next = randf_range(1.6, 3.6)
			_play(["tap", "peek", "lookout", "heft", "sway", "sway"].pick_random())
	else:
		_act_t += dt
		if _act_t >= float(_pose[7]):
			_act_t = 0.0
			_act_i += 1
			var d: Dictionary = ACTS[_act]
			var talking := _say != "" and _say_t < _say.length() * _say_step() + 0.5
			if not _act_loop and _act_i >= (d["in"] as Array).size():
				_act_loop = true
				_act_i = 0
			if not _act_loop:
				_pose = d["in"][_act_i]
			elif talking and d.has("loop"):
				_pose = d["loop"][_act_i % (d["loop"] as Array).size()]
			elif int(_pose[0]) > 1 and int(_pose[0]) not in [13, 14]:     # 捋胡子的手就在胸前，直接放下
				_pose = ACT_DOWN
			else:
				_act = ""
				_pose = ACT_REST
	var k := 1.0 - exp(-22.0 * dt)
	var side := -1.0 if _act_flip else 1.0
	_head_at = _head_at.lerp(Vector2(float(_pose[2]) * side, _pose[3]), k)
	_body_at = _body_at.lerp(Vector2(float(_pose[5]) * side, -float(_pose[6])), k)
	_tilt = lerpf(_tilt, 2.0 + (float(_pose[4]) - 2.0) * side, k)


## 一个字念多久：汉字一字一音，字母短得多
func _say_step() -> float:
	return 0.09 if I18n.lang == 0 else 0.035


func _say_tick(dt: float) -> void:
	if mode == "result":
		_say = ""
		return
	if _say != "":
		_say_t += dt
		if _chat not in ["ask", "pick"] and _say_t > _say.length() * _say_step() + 2.2:
			_say = ""
		return


## 嘴用哪一帧：念到标点、空格就合上
func _jaw() -> int:
	if _say == "":
		return 0
	var i := int(_say_t / _say_step())
	if i >= _say.length() or _say[i] in " .,!?…。，！？、'":
		return 0
	return JAW_SEQ[int(_say_t / JAW_SEC) % JAW_SEQ.size()]


## 把一句话切成不超过 w 宽的几行：有空格的按词切；汉字先找标点后面切，没有就按字切（标点不放行首）
func _wrap(text: String, w: float) -> Array:
	const PUNCT := "，。！？…、,.!?”»"
	var out: Array = []
	var line := ""
	for ch in text:
		line += ch
		if ch == " " or _font.get_string_size(line, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x <= w:
			continue
		var cut := line.rfind(" ")
		if cut < 0:
			cut = line.length() - 1
			for k in range(line.length() - 1, 2, -1):
				if line[k - 1] in PUNCT and line[k] not in PUNCT:
					cut = k
					break
			while cut > 1 and line[cut] in PUNCT:
				cut -= 1
		out.append(line.left(cut).strip_edges())
		line = line.substr(cut).strip_edges(true, false)
	out.append(line)
	return out


func _box(r: Rect2, edge := Color("#ba8a3e"), a := 1.0) -> void:
	_cv.draw_rect(r, Color(Color("#442e20"), a))
	_cv.draw_rect(r.grow(-0.5), Color(edge, a))
	_cv.draw_rect(r.grow(-1.0), Color(Color("#0a1415"), a))


## 话框：在他嘴的右边，字一个一个出来；框按整句一次开好（最多两三行），不跟着字变长
func _draw_say() -> void:
	var a := 1.0 - _side           # 收场时淡掉
	if _say == "" or a <= 0.0:
		return
	var rows: Array = kit.face.rows(_say) if kit.has("face") else _wrap(_say, 140.0)
	var w := 0.0
	for l: String in rows:
		w = maxf(w, roundf(_font.get_string_size(l, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x))
	var r := Rect2(Vector2(kit.face.say_x(rows) if kit.has("face") else 314.0, 8.0 if rows.size() > 1 else 14.0), Vector2(w + 14.0, 3.0 + 15.0 * rows.size()))
	_box(r, Color("#ba8a3e"), a)
	for k in 12:                  # 尖角：一行一行收到左下，指着嘴；左右各一像素金边
		var y := r.end.y - 1.0 + k * 0.5
		var x := r.position.x + 9.0 - k * 0.5
		var tw := 6.0 - k * 0.5
		_cv.draw_rect(Rect2(x - 0.5, y, tw + 1.0, 0.5), Color(Color("#ba8a3e"), a))
		_cv.draw_rect(Rect2(x, y, tw - 0.5, 0.5), Color(Color("#0a1415"), a))
	var left := int(_say_t / _say_step()) + 1
	for k in rows.size():
		_text((rows[k] as String).left(maxi(0, left)), r.position + Vector2(7, 1 + 15 * k), Color(C_TEXT, a), HORIZONTAL_ALIGNMENT_LEFT)
		left -= (rows[k] as String).length()


## 保留问题和全部选项，直到玩家亲自确认。
func _draw_opts() -> void:
	var a := 1.0 - _side
	if _opts.is_empty() or a <= 0.0 or mode not in ["play", "settle"]:
		return
	var said := _chat == "said"
	_box(OPT, Color("#ba8a3e"), a)
	for i in _opts.size():
		var on := i == _sel
		if said and not on:
			continue
		var at := OPT.position + Vector2(5, 3 + 17 * i)
		if on:
			_cv.draw_rect(Rect2(OPT.position.x + 1.5, at.y + 0.5, OPT.size.x - 3.0, 15), Color(Color("#7a4a24") if said else Color("#2f4a40"), a))
			for t in 5:           # 小三角
				_cv.draw_rect(Rect2(at.x - 1.5 + t * 0.5, at.y + 5.5 + t * 0.5, 0.5, 5.0 - t), Color(C_WARM, a))
		_text(I18n.row_text(_opts[i]["t"]), at + Vector2(5.0 if on else 2.0, 0), Color((C_WARM if said else C_TEXT) if on else Color("#c0cfc4"), a), HORIZONTAL_ALIGNMENT_LEFT)


func _draw_portrait() -> void:
	var o := PORTRAIT.position
	if kit.has("face"):
		kit.face.draw(self, o)
		_spr("frame_top", o)
		_draw_plate(o)
		return
	var sky := Color.WHITE.lerp(LAMP_DARK, _smooth(_lamp_k))
	var tone := _shade()
	var strings := tone * sky
	tone *= _lampshade()
	if _tex.has("room"):
		_cv.draw_texture_rect_region(_tex.room, PORTRAIT, ROOMS[owner_id][1], strings)
	else:
		_spr("portrait_bg", o, sky)
		if _tex.get("portrait_bg_傍晚") != null and _dusk() > 0.0: _spr("portrait_bg_傍晚", o, Color(sky, _dusk()))
		# 绳子上挂的一串串陶片：两帧，错开晃。白天的集市，没有灯光和飞虫（河流夜市那套在 ../云/scripts/steal.gd）
		for k in 4:
			var lx: float = [22.0, 118.0, 330.0, 448.0][k]
			var ly: float = [4.0, 7.0, 5.0, 2.0][k]
			_spr_frame("portrait_lamp", int(_t * 1.4 + k * 0.7) % 2, 28, o + Vector2(lx, ly), strings)
	# 摊主：呼吸 0 1 2 2 1 0，头比肩膀慢半拍；肩膀抬几个像素，头跟着抬
	var beat := int(_t / 0.22)
	var breath: int = [0, 0, 1, 2, 2, 2, 1, 0][beat % 8]
	var nod: int = [0, 0, 0, 1, 2, 2, 2, 1][beat % 8]
	var bo := o + Vector2(161, 0) + _body_at.round() * 0.5
	var arms := bo + Vector2(0, -0.5 * breath)
	_spr_cut("portrait_body", breath, bo, tone)
	_spr_cut("portrait_basket", int(_pose[1]), arms, tone)
	# 头：单独的一层，自己歪、自己探；说话张大嘴时跟着点一下
	var ex := _expr()
	var jw := _jaw()
	var row := clampi(roundi(_tilt), 0, TILT.size() - 1)
	var ho := bo + Vector2(_head_at.round()) * 0.5 + Vector2(0, -0.5 * nod + (0.5 if jw == 3 else 0.0))
	if _eye_near.is_finite(): _eye(ho, _turn(_eye_near, row) + EYE_SHIFT[ex], 0, 40, 7, Vector2(5, 2))
	if _eye_far.is_finite(): _eye(ho, _turn(_eye_far, row) + EYE_SHIFT[ex], 20, 48, 6, Vector2(4, 2))
	_spr_cell("portrait_head", ex, row, ho, tone)
	_spr_cell("portrait_jaw", jw, row, ho + EYE_SHIFT[ex] * 0.5, tone)
	_spr_cut("portrait_arm", 0 if _reach != "" else int(_pose[0]), arms, tone)       # 空着的手在最前面：要拢耳朵、捋胡子
	_spr("frame_top", o)
	_draw_plate(o)


## 画在半身像上头的：他说的话、名牌、选项、走神条
func _draw_plate(o: Vector2) -> void:
	_draw_say()
	# 名牌
	var who_name: Dictionary = law.eco.who(owner_id).get("name", {})
	var nm: String = I18n.row_text(PLATES[owner_id]) if PLATES.has(owner_id) else I18n.row_text([who_name["en"], who_name["zh"], who_name["fr"]]) if not who_name.is_empty() else _tx("mark")
	var nw := _font.get_string_size(nm, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x
	var plate := Rect2(o + Vector2(10, 54), Vector2(nw + 14, 17))
	_cv.draw_rect(plate, Color("#442e20"))
	_cv.draw_rect(plate.grow(-0.5), Color("#ba8a3e"))
	_cv.draw_rect(plate.grow(-1.0), Color("#0a1415"))
	_text(nm, plate.position + Vector2(7, 1), C_TEXT, HORIZONTAL_ALIGNMENT_LEFT)
	_draw_opts()
	var a := 1.0 - _side           # 收场时淡掉
	if a <= 0.0:
		return
	# 走神条：接在名牌后面
	var low := _attn < PEEK_WARN or _alarm_t > 0.0
	var lx2 := plate.end.x + 6.0
	_box(Rect2(plate.end.x + 1.0, plate.position.y, 163.0 - plate.end.x, plate.size.y), Color("#ba8a3e"), a)      # 垫一块底：白天的背景和浅衣服上看不清字
	_text(_tx("distracted"), Vector2(lx2, plate.position.y + 1), Color(C_WARN if low and int(_t * 6.0) % 2 == 0 else C_TEXT, a), HORIZONTAL_ALIGNMENT_LEFT)
	lx2 += roundf(_font.get_string_size(_tx("distracted"), HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x) + 5.0
	var bar := Rect2(lx2, plate.position.y + 5.0, 160.0 - lx2, 7)
	_box(bar.grow(1.0), C_WARN if low else Color("#ba8a3e"), a)
	var fill := roundf(bar.size.x * _attn * 2.0) * 0.5
	_cv.draw_rect(Rect2(bar.position, Vector2(fill, bar.size.y)), Color(C_WARN if low else Color("#5f9a7c"), a))
	_cv.draw_rect(Rect2(bar.position, Vector2(fill, 1.5)), Color(Color("#f0a890") if low else C_OK, a))
	if _clat_t < 0.7 and _clat_from > _attn:        # 罐子响，掉下去的那一截：亮着，往左缩没
		var gone := roundf(bar.size.x * lerpf(_clat_from, _attn, _smooth(maxf(_clat_t - 0.15, 0.0) / 0.55)) * 2.0) * 0.5
		if gone > fill: _cv.draw_rect(Rect2(bar.position + Vector2(fill, 0), Vector2(gone - fill, bar.size.y)), Color(C_WARN, a))
	if (_chat == "peek" or _peek_t > 0.0) and mode == "play":          # 他低头看包了
		var bang := o + Vector2(284, 8 - (1 if int(_t * 10.0) % 2 == 0 else 0))
		_cv.draw_rect(Rect2(bang - Vector2(1, 1), Vector2(5, 15)), Color("#442e20"))
		_cv.draw_rect(Rect2(bang, Vector2(3, 8)), C_WARN)
		_cv.draw_rect(Rect2(bang + Vector2(0, 10), Vector2(3, 3)), C_WARN)


## 名字这么长的时候，走神条还剩多宽（自测用）。l：0 英 1 中 2 法
func bar_room(nm: String, l: int) -> float:
	var word: String = TXT["distracted"][l]
	var w := func(t: String) -> float: return _font.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x
	return 160.0 - (PORTRAIT.position.x + 10.0 + w.call(nm) + 14.0 + 6.0 + roundf(w.call(word)) + 5.0)


static func talk_of(id: String) -> Dictionary:
	var mine: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(TALK_SAND))
	return mine[id] if mine.has(id) else JSON.parse_string(FileAccess.get_file_as_string(TALK_PATH))


func _turn(p: Vector2, row: int) -> Vector2:
	return (_neck + (p - _neck).rotated(deg_to_rad(TILT[row]))).round()


## 立绘的一格（300×152），第 row 行
func _spr_cell(n: String, col: int, row: int, at: Vector2, tint := Color.WHITE) -> void:
	var t: Texture2D = _tex.get(n)
	if t != null:
		_cv.draw_texture_rect_region(t, Rect2(at, Vector2(150, 76)), Rect2(col * 300, row * 152, 300, 152), tint)


## 身子 / 胳膊的一帧：图比立绘高 8 像素，抬起来时底下不露缝；多出来的裁掉，不画到框外面
func _spr_cut(n: String, f: int, at: Vector2, tint := Color.WHITE) -> void:
	var t: Texture2D = _tex.get(n)
	if t == null:
		return
	var h := clampf((PORTRAIT.end.y - at.y) * 2.0, 0.0, t.get_height())
	_cv.draw_texture_rect_region(t, Rect2(at, Vector2(150, h * 0.5)), Rect2(f * 300, 0, 300, h), tint)


## 一只眼睛：眼白垫底，眼珠按 _gaze 挪整数个像素；画在头的下面，多出来的部分被眼皮盖住
func _eye(head: Vector2, c: Vector2, white_x: int, ball_x: int, ball_w: int, reach: Vector2) -> void:
	var t: Texture2D = _tex.get("portrait_eyes")
	if t == null:
		return
	_cv.draw_texture_rect_region(t, Rect2(head + (c - Vector2(10, 6)) * 0.5, Vector2(10, 6)), Rect2(white_x, 0, 20, 12), _shade(0.5) * _lampshade(0.2))
	var at := c + (_gaze * reach).round() - Vector2(3, 4)
	_cv.draw_texture_rect_region(t, Rect2(head + at * 0.5, Vector2(ball_w, 8) * 0.5), Rect2(ball_x, 0, ball_w, 8), _shade(0.5) * _lampshade(0.2))


func _draw_bag(rise: float) -> void:
	var tint: Color = LINING.get(owner_id, Color.WHITE)
	tint = tint.lerp(DIMMED, _dim)
	var a := 1.0 - _dim            # 收场时东西淡掉，偷到的在结算里摆出来
	if _tex.get("bag_inside") != null:
		_spr("bag_inside", AREA.position, tint)
		for i in range(DIVIDERS.size(), 0 if kit.has("straps") else _dividers.size()):
			var strap: Rect2 = _dividers[i]
			var sample: Rect2 = DIVIDERS[0 if strap.size.y > strap.size.x else 1]
			var edge := Vector2(2, 0) if sample == DIVIDERS[0] else Vector2(0, 2)
			var src := Rect2((sample.position - AREA.position - edge) * 2, (strap.size + edge + Vector2(3, 3)) * 2)
			_cv.draw_texture_rect_region(_tex.bag_inside, Rect2(strap.position - edge, src.size * 0.5), src, tint)
	else:
		_cv.draw_rect(AREA, Color("#271d24"))
		for rr in _dividers:
			_cv.draw_rect(rr, Color("#8a5a36"))
	# 包口：下边一排拉开的拉链，正中是开口（手从这里伸进去）
	var ta: Texture2D = _tex.get("zip_tooth_a")
	var tb: Texture2D = _tex.get("zip_tooth_b")
	var zy := AREA.end.y + 1.0
	_cv.draw_rect(Rect2(AREA.position.x, zy, AREA.size.x, 5), C_TAPE)
	var x := AREA.position.x
	var i := 0
	while x < AREA.end.x - 3.0:
		var off := absf(x - ORIGIN.x)
		if off > 12.0:
			_tooth(ta if i % 2 == 0 else tb, Vector2(x, zy + (i % 2)), C_WARM, tint)
		x += 3.0
		i += 1
	_cv.draw_rect(Rect2(ORIGIN.x - 12, zy, 24, 5), C_BG)       # 开口：黑的，看得见是个口子
	# 东西：底下一片影子；隔一会儿有一件闪一下
	var glint := int(_t / 1.1) % _items.size()
	for idx in _items.size():
		var it: Dictionary = _items[idx]
		if it["taken"] or idx == _held:
			continue
		var p: Vector2 = it["pos"]
		_spr_mid(it["id"], p + Vector2(1.5, 2), Color(C_SHADOW, C_SHADOW.a * a))
		_spr_mid(it["id"], p, Color(1, 1, 1, a))
		if it["tied"]: _draw_string_to(p, a)
		if idx == glint and mode == "play":
			_glint(p + Vector2(-4, -4), fmod(_t, 1.1) / 0.45)
	# 瞄准（作者 12-23：「把瞄准线去掉，或者改成一个特别小的」）：指尖前面三个越来越淡的小点，只给方向，不指到东西
	if _hook == "idle" and mode == "play":
		var d := Vector2.from_angle(_hand_a)
		for k in 3:
			var ac := C_LASER
			ac.a = 0.9 - 0.27 * k
			_cv.draw_rect(Rect2(_snap(WRIST + d * (REACH + 11.0 + 4.0 * k)) - Vector2(0.5, 0.5), Vector2(1, 1)), ac)
		if _show_full:              # L：测试用，全路线
			var pts: Array = _trace(Vector2.from_angle(_aim), MAX_BOUNCE + 1, 0.0)["pts"]
			for k in range(pts.size() - 1):
				var n := int((pts[k] as Vector2).distance_to(pts[k + 1]) / 4.0)
				for q in n:
					_cv.draw_rect(Rect2(_snap((pts[k] as Vector2).lerp(pts[k + 1], float(q) / n)), Vector2(0.5, 0.5)), C_LASER)
	for m in _dust:
		var mc: Color = m["c"]
		mc.a = 1.0 - float(m["t"]) / 0.45
		_cv.draw_rect(Rect2(_snap(m["p"]), Vector2.ONE if m["t"] < 0.2 else Vector2(0.5, 0.5)), mc)
	if _hook != "caught":
		_draw_reach()
	if rise >= 40.0:               # 手还没伸上来
		return
	_group(_off + Vector2(0, rise))
	# 手臂：从屏幕底下穿过开口，顺着路线一直到手腕；手腕那一下是袖子在弯，手套绕着它转
	var line: Array = [Vector2(WRIST.x - (Vector2.from_angle(_aim).x * 7.0 if _hook == "idle" else 0.0), 284)]      # 手往左歪，小臂就往右靠一点
	line.append_array(_cut_route())
	var end := Vector2.from_angle(_hand_a)
	line.append(_wrist() + end * (CUFF + SOFT * 2.0))      # 多画一截直的在手套里，抹圆以后袖口还对得准
	_arm(line)
	# 抓着的东西先画，手指压在它上面
	if _held >= 0:
		var jolt := 2.5 * exp(-7.0 * _clat_t) * sin(38.0 * _clat_t)      # 响的那只在手里左右晃
		_spr_mid(_items[_held]["id"], _items[_held]["pos"] + Vector2(jolt, -absf(jolt) * 0.4))
		if _items[_held]["tied"]: _draw_string_to(_items[_held]["pos"], 1.0)
	_draw_glove()
	if _hook == "caught":             # 他的拳头攥在我们手上面
		_draw_reach()
		_draw_tug()


## 拴着的线：一头绕在罐口，一头从包的上沿出去，到他手指上
func _draw_string_to(p: Vector2, a: float) -> void:
	var c := Color(0.89, 0.78, 0.6, a)
	var top := Vector2(clampf(p.x + 18.0, AREA.position.x + 6.0, AREA.end.x - 6.0), AREA.position.y)
	var neck := p + Vector2(0, -5)
	var n := maxi(int(neck.distance_to(top)), 1)
	for i in n + 1:
		var k := float(i) / n
		_cv.draw_rect(Rect2(_snap(neck.lerp(top, k) + Vector2(3.0 * sin(k * PI), 0)), Vector2.ONE), c)
	_cv.draw_rect(Rect2(_snap(neck) + Vector2(-3, 0), Vector2(7, 1)), c)


## 挣脱的提示：手旁边两个键，该按哪个哪个亮；底下一条格子，满了就挣开；再底下一条细线是还剩多久
func _draw_tug() -> void:
	var c := _caught_at + Vector2(-58.0 if _caught_at.x > AREA.get_center().x else 58.0, -12.0)
	c.y = clampf(c.y, AREA.position.y + 24.0, AREA.end.y - 40.0)
	_box(Rect2(_snap(c - Vector2(30, 20)), Vector2(60, 50)))
	_text(_tx("tug"), c + Vector2(0, -19), C_WARM, HORIZONTAL_ALIGNMENT_CENTER)
	var next := _tug_side * -1
	if next == 0:
		next = -1 if int(_t * 5.0) % 2 == 0 else 1
	for sd: int in [-1, 1]:
		_key(_snap(c + Vector2(-8.0 + 11.0 * sd, 0.0)), 16, "←" if sd < 0 else "→", sd != next)
	for k in TUG_N:
		_cv.draw_rect(Rect2(_snap(c + Vector2(-24.0 + 7.0 * k, 20.0)), Vector2(6, 3)), C_OK if k < _tug else Color("#3a2c34"))
	_cv.draw_rect(Rect2(_snap(c + Vector2(-24, 25)), Vector2(48.0 * (1.0 - _tug_t / TUG_SEC), 1)), C_WARM)



## 他伸进来的手：高出包口的部分裁掉；底下一片影子
func _draw_reach() -> void:
	var t: Texture2D = _tex.get("reach")
	if _reach == "" or t == null:
		return
	var f := 0
	if _reach_grip > 0.0 or _reach == "out" or _hook == "caught":
		f = 2
	elif _rp.distance_to(_rp_to) > 8.0 and _reach == "feel":
		f = 4 if _rp_to.x > _rp.x else 3               # 往哪边探，手指就往哪边伸
	elif _reach == "feel":
		f = [1, 0, 5, 0, 1, 5][int(_reach_t / 0.16) % 6]
	var at := _snap(_rp - Vector2(0, REACH_TIP) - REACH_WRIST * 0.5)
	for q: Array in [[Vector2(3, 3), C_SHADOW], [Vector2.ZERO, _shade() * _lampshade()]]:
		var o: Vector2 = at + q[0]
		var cut := maxf(0.0, (AREA.position.y + 2.0 - o.y) * 2.0)
		if cut < 480.0:
			_cv.draw_texture_rect_region(t, Rect2(o + Vector2(0, cut * 0.5), Vector2(80, 240.0 - cut * 0.5)), Rect2(f * 160, cut, 160, 480.0 - cut), q[1])


## 布袖子：沿路线每 0.5 取一点，每个点和前后 SOFT 以内的点取平均（两遍），弯就圆了；
## 手怎么动，袖子的形状都是连着变的。再一片一片铺布，最后 SOFT * 2 那截在手套里，不铺
func _arm(line: Array) -> void:
	var t: Texture2D = _tex.get("sleeve")
	if t == null:
		return
	var pts := PackedVector2Array()
	var left := 0.0
	for i in range(line.size() - 1):
		var a: Vector2 = line[i]
		var b: Vector2 = line[i + 1]
		var ln := a.distance_to(b)
		while left < ln:
			pts.append(a.lerp(b, left / ln))
			left += 0.5
		left -= ln
	var n := int(SOFT / 0.5)
	pts = _soften(_soften(pts, n), n)
	var o := _snap(_off)
	for i in range(1, pts.size() - n * 2):
		var rot := (pts[i + 1] - pts[i - 1]).angle() + PI / 2.0
		_cv.draw_set_transform(o + pts[i], rot)
		_cv.draw_texture_rect_region(t, Rect2(-3.5, -1, 7, 2), Rect2(0, i % 28, 14, 4))
	_xf(Vector2.ZERO)


## 每个点换成前后 n 个点的平均；两头窗口对称地缩小，端点不动
func _soften(p: PackedVector2Array, n: int) -> PackedVector2Array:
	var sum := PackedVector2Array([Vector2.ZERO])
	for v in p:
		sum.append(sum[sum.size() - 1] + v)
	var out := PackedVector2Array()
	for i in p.size():
		var k := mini(n, mini(i, p.size() - 1 - i))
		out.append((sum[i + k + 1] - sum[i - k]) / float(k * 2 + 1))
	return out


## 四角星闪一下，k 0～1
func _glint(p: Vector2, k: float) -> void:
	if k >= 1.0:
		return
	var r: float = [0.5, 1.5, 2.5, 1.0][int(k * 4.0)]
	p = _snap(p)
	_cv.draw_rect(Rect2(p - Vector2(r, 0), Vector2(r * 2.0 + 0.5, 0.5)), Color("#fff4d0"))
	_cv.draw_rect(Rect2(p - Vector2(0, r), Vector2(0.5, r * 2.0 + 0.5)), Color("#fff4d0"))


## 手套（glove.png 是朝上画的，转到方向上）。帧：待机张开；
## 伸出去张开；抓的瞬间 张开 → 半握 → 握拳；抓着东西握拳，空手回来半握。
func _glove_frame() -> int:
	match _hook:
		"out":
			return 0
		"grab":
			var k := _grab_t / GRAB_SEC
			return 0 if k < 0.2 else (1 if k < 0.55 else 2)
		"back":
			return 2 if _held >= 0 else 1
		"caught":                      # 空手就一张一合地挣
			return 2 if _held >= 0 else (0 if _tug % 2 == 0 else 1)
	return 0


func _draw_glove() -> void:
	var t: Texture2D = _tex.get("glove")
	if t == null:
		return
	_xf(_wrist(), _hand_a + PI / 2.0)
	_cv.draw_texture_rect_region(t, Rect2(-GLOVE_WRIST * 0.5, Vector2(20, 19)), Rect2(_glove_frame() * 40, 0, 40, 38))      # 底下那截画死的袖子不要，用真的
	_xf(Vector2.ZERO)


func _draw_left() -> void:
	_panel(LEFT)
	_draw_help()


func _key(at: Vector2, w: float, label: String, down: bool) -> void:
	if down:
		at.y += 1.0
	_spr("key" if w < 20.0 else "key_wide", at, Color(0.82, 0.78, 0.74) if down else Color.WHITE)
	var tw := _font.get_string_size(label, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x
	_cv.draw_string(_font, _snap(Vector2(at.x + (w - tw) / 2.0, at.y - 0.5 + _font.get_ascent(14))), label, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color("#3a2c34"))


## 左边：三组键，每组底下一行小字
func _draw_help() -> void:
	var x := LEFT.position.x
	var mid := x + 42.0
	var y := LEFT.position.y + 10.0
	var fly := _hook == "out"
	_key(Vector2(x + 7, y), 16, "←", Input.is_key_pressed(KEY_LEFT) or Input.is_key_pressed(KEY_A))
	_key(Vector2(x + 24, y), 16, "→", Input.is_key_pressed(KEY_RIGHT) or Input.is_key_pressed(KEY_D))
	_text(_tx("aim"), Vector2(x + 44, y - 1), C_TEXT, HORIZONTAL_ALIGNMENT_LEFT)
	_text(_tx("nudge"), Vector2(mid, y + 17), C_WARM if fly else C_DIM, HORIZONTAL_ALIGNMENT_CENTER)      # 正飞着：亮起来提醒
	_text(_tx("fine"), Vector2(mid, y + 32), C_DIM, HORIZONTAL_ALIGNMENT_CENTER)
	y += 59.0
	_key(Vector2(x + 16, y), 52, _tx("space"), Input.is_key_pressed(KEY_SPACE))
	_text(_tx("grab"), Vector2(mid, y + 17), C_DIM if fly else C_TEXT, HORIZONTAL_ALIGNMENT_CENTER)
	y += 45.0
	_key(Vector2(x + 7, y), 16, "↑", Input.is_key_pressed(KEY_UP) or Input.is_key_pressed(KEY_W))
	_key(Vector2(x + 24, y), 16, "↓", Input.is_key_pressed(KEY_DOWN) or Input.is_key_pressed(KEY_S))
	_text(_tx("talk"), Vector2(x + 44, y - 1), C_WARM if _chat == "pick" else C_TEXT, HORIZONTAL_ALIGNMENT_LEFT)
	_text(_tx("enter"), Vector2(mid, y + 17), C_DIM, HORIZONTAL_ALIGNMENT_CENTER)
	_text(_tx("stop"), Vector2(mid, y + 36), C_WARM if danger > 0 and int(_t * 5.0) % 2 == 0 else C_DIM, HORIZONTAL_ALIGNMENT_CENTER)


## 拉链刚拉开的时候怀表上是几秒
func _time_at_open() -> float:
	return float((rule.get("time", [_clock, _clock, _clock]) as Array)[maxi(["blind", "plain", "stare"].find(cue), 0)])


func _draw_right() -> void:
	_panel(RIGHT)
	var mid := RIGHT.get_center().x
	var secs := int(ceil(_time))
	var hurry := secs <= 10 and int(_t * 4.0) % 2 == 0
	# 怀表：一圈光点 = 剩下的时间，指针跟着走
	var w := Vector2(mid - 18, RIGHT.position.y + 5)
	_spr("watch", w)
	var c := w + Vector2(18, 23)
	for k in 30:
		var dot := k * _clock / 30.0
		if dot >= secs and dot >= _time_at_open() and _cue_t < 1.9:      # 没等准时候，一拉开就少的那一截：红着，慢慢灭
			var b := (k + 0.5) / 30.0 * TAU
			_cv.draw_rect(Rect2(_snap(c + Vector2(sin(b), -cos(b)) * 9.5), Vector2(1, 1)), Color(C_WARN, 1.0 - _smooth((_cue_t - 0.7) / 1.2)))
		if dot < secs:
			var a := (k + 0.5) / 30.0 * TAU
			_cv.draw_rect(Rect2(_snap(c + Vector2(sin(a), -cos(a)) * 9.5), Vector2(0.5, 0.5) if secs > 10 else Vector2(1, 1)), C_WARN if secs <= 10 else C_WARM)
	var ha := _time / _clock * TAU
	var hd := Vector2(sin(ha), -cos(ha))
	var hl := 0.0
	while hl < 8.0:
		_cv.draw_rect(Rect2(_snap(c + hd * hl), Vector2(1, 1) if hl < 4.0 else Vector2(0.5, 0.5)), C_WARN if hurry else C_TEXT)
		hl += 0.5
	_cv.draw_rect(Rect2(c - Vector2(1, 1), Vector2(2, 2)), C_WARM)
	_text("%d" % secs, Vector2(mid, RIGHT.position.y + 43), C_WARN if hurry else C_TEXT, HORIZONTAL_ALIGNMENT_CENTER, 28)
	_text(_tx("loot") + "  %d / %d" % [_loot.size(), _items.size()], Vector2(mid, RIGHT.position.y + 100), C_DIM, HORIZONTAL_ALIGNMENT_CENTER)
	# 偷到的：两排三格，空格子一直在
	for k in 6:
		var at := _slot_at(k)
		_spr("slot", at)
		if k >= _loot.size() or _flyers.any(func(f): return f["k"] == k):
			continue
		_spr_mid(_items[_loot[k]]["id"], at + Vector2(11, 11))
		var lit := 1.0 - float(_slot_t[k]) / 0.35          # 刚落进来：亮一下
		if lit > 0.0:
			_cv.draw_rect(Rect2(at + Vector2(1, 1), Vector2(20, 20)), Color(1.0, 0.9, 0.62, 0.55 * lit))


func _slot_at(k: int) -> Vector2:
	return RIGHT.position + Vector2(7 + (k % 3) * 24, 120 + int(k / 3.0) * 25)


## 结算：立绘还在上面（盯着你看），下面压暗的包里摆出这一轮偷到的
func _draw_result() -> void:
	var step := [0]                # 一行一行出来，每行晚一点
	var show := func() -> float:
		step[0] += 1
		return 1.0 if mode == "leave" else _ease((_phase_t - 0.09 * (step[0] - 1)) / 0.35)
	var say := func(s: String, y: float, c: Color) -> void:
		var k: float = show.call()
		_text(s, Vector2(240, y + roundf(5.0 * (1.0 - k))), Color(c, k), HORIZONTAL_ALIGNMENT_CENTER)
	say.call(_tx(_end) if _end != "" else "", 94.0, C_WARM)
	var n := _loot.size()
	if n == 0:
		say.call(_tx("nothing"), 114.0, C_DIM)
	var x0 := 240.0 - (n * 25.0 - 3.0) / 2.0
	for i in n:
		var idx: int = _loot[i]
		var k: float = show.call()
		var at := Vector2(x0 + i * 25.0, 112.0 + 8.0 * (1.0 - k))
		_spr("slot", at, Color(1, 1, 1, k))
		_spr_mid(_items[idx]["id"], at + Vector2(11, 11), Color(1, 1, 1, k))
	# 刚才嘴里说出去的那些话（最多四条，留最后说的）
	var last := _beliefs.slice(maxi(0, _beliefs.size() - 4))
	if not last.is_empty():
		say.call(_tx("believes"), 138.0, C_DIM)
	for i in last.size():
		say.call(I18n.row_text(last[i]), 153.0 + 15.0 * i, C_TEXT)
	if _touched > 0:
		say.call(_tx("touched") % _touched, 217.0, C_DIM)
	say.call(_tx("again"), 234.0, C_WARM if int(_t * 2.0) % 2 == 0 else C_TEXT)


func _text(s: String, at: Vector2, c: Color, align: int, size := 14) -> void:
	var x := at.x
	var w := _font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
	if align == HORIZONTAL_ALIGNMENT_CENTER:
		x -= w / 2.0
	elif align == HORIZONTAL_ALIGNMENT_RIGHT:
		x -= w
	var base := at.y + _font.get_ascent(size)
	_cv.draw_string(_font, Vector2(round(x), round(base) + 1), s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, Color(0.01, 0.02, 0.02, c.a * 0.8))
	_cv.draw_string(_font, Vector2(round(x), round(base)), s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, c)
