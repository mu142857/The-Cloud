# 《云》Steam 版工程

2026-12-07 开。旧的 jam / B 站 Toy 版在 `../云`，**不动它**。Steam 版是空洞骑士式的相连房间、非线性、横版物理移动、部分星球有战斗。
现在接了**雪原星 · 冰脉城十个区域**和**砂岩星球（红土峡谷）五个区域**，能走、跳、爬梯、进门。雪原里是晨，砂岩星球里是章鱼怪，它会躲藏变身。两颗星球之间还不通，用启动参数选。
砂岩星球换了新设计（一个能自由逛的陶瓦镇），先搭了其中一块**「槐树下」**，图全是正式的，整图看 `docs/槐树下_正式版.png`；旧的五个区域以后不用，先留着。
整颗星球会比现在大很多，所以改成**一块一块边走边加载**，做法见 `docs/大地图_边走边加载.md`。

## 怎么跑

- 编辑器打开本目录，F5。从 `snow_spindle`（中央吊轮井）冷层出发。
- 最省事：在 Godot 编辑器里双击打开 `scenes/sand.tscn`，按 F6（运行当前场景），直接进砂岩星球的陶瓦镇。按 F5 进的还是雪原。
- 看新样子（逆光的天、地面和地下，房子还是旧的）：打开 `scenes/sand_new.tscn` 按 F6，或者在命令后面加 `--newlook`
- 直接站到碎瓦坡：`/Applications/Godot.app/Contents/MacOS/Godot --path . -- --planet=sand --entry=sand_yaopo/坡顶`；关掉光和空气加 `--noair`；房子周围第 91～100 遍的东西还没点头，加 `--later` 才画
- 陶瓦镇整个镇子（在本目录里跑，会开窗口）：`/Applications/Godot.app/Contents/MacOS/Godot --path . -- --planet=sand`，从飞船旁边出发往右走；直接到「槐树下」再加 `--entry=sand_huaishu/下街西口`
- 直接到赶集路、集市、暗渠（都会开窗口）：
  - 赶集路：`/Applications/Godot.app/Contents/MacOS/Godot --path . -- --planet=sand --entry=sand_ganji/路西头 --part=afternoon`
  - 集市：`/Applications/Godot.app/Contents/MacOS/Godot --path . -- --planet=sand --entry=sand_ji_s1/西口 --part=afternoon`
  - 暗渠：`/Applications/Godot.app/Contents/MacOS/Godot --path . -- --planet=sand --entry=sand_qu_s1/上西口`
  - 走着去：陶瓦镇一直往右就是赶集路和集市；暗渠在车马店、河沟、集市底下的水窖三处按 ↑ 往里走。默认是晌午，`--part=morning / afternoon / evening` 换时段。
- 警察和偷东西的试手场地（会开窗口）：`/Applications/Godot.app/Contents/MacOS/Godot --path . -- --planet=sand --map=res://data/maps/police_yard.json`，后面加 `--part=morning` / `--part=afternoon` 换一天里的一段，默认晌午。
- 砂岩星球旧的谷底：`/Applications/Godot.app/Contents/MacOS/Godot --path . -- --planet=canyon`
  后面还能加：`--who=rest:<名字>` 临时换巡逻的人的长相；`--nopatrol` 不放巡逻的人；`--look=chen` / `--look=octo` 临时换主角的样子。 砂岩新画面的主角现在是穿大衣的章鱼，`--old-octo` 换回老章鱼；`--newocto` 换上章鱼贴地的新画法（还没做完，开窗口可能刷 ERROR，见改动记录）。
- 换了电脑或者第一次打开，先跑一次 `tools/gt_headless.sh 100 /tmp/imp.log --import`，不然字体和图加载不了、程序会空转。
- 键位：←/→ 或 A/D 走，Shift 快走，空格 / Z / K 跳（松手早跳得低），↑/↓ 或 W/S 爬梯，E 进门（没梯子时 ↑ 也行），E 操作机关，Tab 换路牌语言。
- 分岔口（同一边分出一条往上、一条往下的路）：走到岔口按住 ↑ 走上面那条，按住 ↓ 走下面那条，不按走最平的。
- 台阶：站在台阶脚或者台阶口 40 像素以内，只按 ↑ / ↓ 就自己走过去、一直走到头；松手就停，到头也停（手松开再按才接着爬旁边的梯子）。边走边按也行，早按、走过头一点都接得上。只按左右就从台阶前面走过去。台阶上能跳，跳起来能落在台阶上，按着 ↓ 跳是穿下去。
- ↓ / S 只管往下，按这个顺序认：站在梯子口（没按左右）→ 下梯子；台阶口 → 走下台阶；在分岔口 → 走下面那条；站在平台上 → 点一下就落下去；
  普通地面、底下没有地面的平台 → 什么都不发生。写在 `player.gd` 的 `down_does()`，屏幕提示也读它。晨和章鱼怪一样。
- 章鱼怪：X / J 躲（1.1 秒变成身边的东西），再按一次，或者松开左右再按左右，就出来。空中、梯子上、起跳前蓄力的 0.1 秒里不能躲；躲着的时候进不了门、碰不了开关。
- 两条路打叉的地方（街尾的台阶穿过窑棚的顶、晒场的坡穿过窑顶）：脚下是哪条就沿哪条走，跳一下换到上面那条，按 ↓ 换到下面那条。
- 进屋（陶瓦镇）：站在门口按 ↑ 或 E 进，前墙淡掉；走出房子范围，或者回到门口按 ↓，就出来。从地窖爬梯子上来直接进拉坯铺。
- 摊前按 E 说话，选买 / 偷 / 走开。偷的时候鼠标瞄准、点一下伸手，X / J / Esc 收手走人。查人的桌边按 E 拿回一件。
- 左下角有中英法提示：平时是基本键位，站在能往下 / 能选路的地方会多出「↑ 上台阶」「↓ 下台阶」「↓ 下梯子」「↓ 跳下去」「↓ 走下面」「↑ 走上面」。

### ↑ 和 ↓ 谁先

- **站着按 ↑**：脚下的梯子（7 像素以内）→ 门、往里走的路口 → 40 像素以内的台阶和梯子，哪个近去哪个。
- **站着按 ↓**：脚下的梯子 → 出门、往外走的路口 → 40 像素以内的台阶 → 分岔口往下的那条 → 从平台落下去。前面有一样能做，就不会从平台掉下去。
- **按着左右再按 ↑ / ↓**：路上先碰到哪个就是哪个；台阶或岔路和梯子挨在 16 像素以内时，台阶先。往台阶走着按 ↑，路过门口不会进门。
- 写在 `player.gd` 的 `_steps()`、`down_does()`、`up_does()`，提示读的也是后两个，改规矩只改那里。

## 自测（headless；作者在用电脑时一律不跑）

- **作者 15 分钟内碰过键盘鼠标，或者最前面开着游戏，什么自测都不许跑，也不许开 Godot，headless、导入都算。** 12-24 自测让他的电脑整机卡死两次（16:31、20:31），
  只能长按电源：系统在后台启动新进程时卡住了，而那时的 `selftest.sh` 一秒要起好几个小命令。
- 会开 Godot 的脚本开头都有一道闸（`tools/author_gate.zsh`）：在用就只说一句「作者在用电脑，不跑」，退出码 3；跑到一半他回来了，10 秒内把自己开的停掉。
- 只有作者亲口说「去测试」，才在最前面加 `--作者说去测试` 放行。别的对话转述的不算。
- 平时改完只跑碰到的那一两份；整套只在作者不在，或者他说了「去测试」时跑。没跑到的列成单子写进改动记录，别为了测它去绕过闸。
- 写新脚本：别每秒起 `sleep`、`ps`、`grep`，用 zsh 自带的（`zselect`、`zsh/files`）；要开 Godot 走 `tools/gt_headless.sh`，别自己直接开；跑别处的工程前面写 `GT_PROJ=那个文件夹`。

```bash
tools/selftest.sh
```

分八十二份，最多 2 份同时跑，跑完一份补下一份。12-24 还是 4 份同时跑的时候整套 5 分多钟，改成 2 份以后没量过，其中一大半的份被系统压在后台，电脑空着时会快很多，没量到（试过同时 6 份，作者在玩游戏时反而慢一倍）。测的是抄出来的一份脚本和数据，跑到一半别人改代码不影响。作者在前台玩游戏、又开着低电量模式时，系统会把它压到后台，要几分钟，所以放后台跑别干等。每份限 60 秒（被压在后台的时间不算，结果里会写压了几秒），满 240 秒一定杀掉。每一份多少项看它自己最后一行。脚本报错也算没通过。只要一条命令、一行结果就用 `tools/gt_headless.sh 60 /tmp/self.log -- --selftest`（加 `--planet=canyon` 只测一颗）。

查：每个区域的出生点站得住；镜头走到四角每层图都盖满；每条地面路两个方向走得通、脚在路上；每个分岔口附近按 ↑/↓ 不会从两条路中间掉下去；
每架梯子上下爬得通；每段平台的两头和中间只点一下 ↓ 都落得下去、底下是空的不会掉；每个门口站得住；每扇门真的过一次。有连接表的星球再加：从出发点走着去每个区域再回来；不瞬移地把每条路、梯子、门的两个方向都走一遍。
躲藏那份（`--hidetest`，`scripts/hide_selftest.gd`）查：五个区域每条路的两头和中间各躲一次，变出来的东西贴着地；↓ 和 X 各管各的；砂岩星球每个高处只照着屏幕提示走，都能下到地面；冲着死胡同的墙跑跳翻不过去；
往上往下爬梯和挂着都用新画的帧。
巡逻那份：三种人各自能发现她（反应时间对）、追上弹开、只露一下脸不会追、蜷到一半被看见弹回来、躲好以后盯着看也认不出、跑掉以后走回原位、从左到右躲得过去。
「槐树下」四份（`--towntest=walk / roof / room / hide`，`scripts/town_selftest.gd`）查：整个镇子 124 个地方任意两处都走得通，再从头到尾不瞬移走一遍；每一跳至少两个起跳点跳得到；高处每隔 24 像素站一次，按 ↓ 都下得来；
九栋房子进出、前墙淡掉和恢复、路过不会误进、一进门不会顺手爬上楼梯；粮水铺的看守看不见路过的人；每件小物件旁边躲一次，变出来的就是它，颜色全是它自己的。
只测一片：`tools/selftest.sh ji`（集市）、`qu`（暗渠）、`law`（警察），写名字的开头就行。
集市二十五份（后面加 `--in=ji`）：走路按地方从西到东切成十四段；`ways` 查每一层每一屏都看得到换层的口子，棚顶、桥洞、河床各从西口按键走到东口；`long` 从陶瓦镇一口气跑到东口；`market` 查摊子四段开合、收了摊架子还踩得住、进屋门前的路人淡掉，再量最挤一屏画多少东西。
镇子其余几块同样四份（后面加 `--rest`），再加一份 `--towntest=seam`：八个接头从头到尾来回跑，脚不离地、镜头不跳、图都到了；出镇两头停得住，挡着的是画出来的东西；瓜棚上的瞌叔不理街上的人，追人不会走到半空。
绕圈四份（`--ringtest=lap / far / seam / road`，`scripts/ring_selftest.gd`，用 `test/ringmap/`）查：挪回去前后屏幕上每样东西都没动；两圈各往左往右跑两圈多；人、小物件、开着的门过接缝；路口来回、和梯子、门挨着时谁先。
大地图三份（`--streamtest=run / turn / edge`，`scripts/stream_selftest.gd`）用一片假的大地图（`test/bigmap/`，没有就自动造，不进仓库）查：从最西跑到最东，图都赶在进画面之前到；来回折返不反复读、该放的都放掉；小物件拿走、挪到别的块都记得住；
人走远了下场、回来接着刚才的事；踩着接缝躲、进出接缝边的房子、看守追过接缝、顺着跨块的梯子爬到底。故意弄坏五处试过，都抓得到。
警察十二份（`--lawtest=town` 用真的陶瓦镇，查四段各在哪、睡着凑近没事、坡上往两边抓；另外五份 `--lawtest=sight / chase / caught / ways / steal`，`scripts/law_selftest.gd`，在试手场地里跑，要加 `--planet=sand --map=res://data/maps/police_yard.json`）查：看见 → 吹哨 → 追的顺序和时间，变好了认不出、被看着变没用；换层甩掉、凑近也认不出、哨声只叫附近同一层的；
被抓只丢偷来的、画面不跳、东西拿得回来，走远换块再回来队形不乱；棚顶、后巷、正面变身三种过法按键走通；偷一整轮、包满、偷的时候被看见。
真的集市六份（只加 `--planet=sand`）：`market` 四段警察各在哪、居民反复上下场节点不涨；`rob` 三个摊子各偷一次；`pinch` 被抓送到桥头，再趁他睡着拿回来；`jiway0 / 1 / 2` 棚顶、桥洞、河床在下午六个警察底下按键走到东口。
最后一行 `SELFTEST PASS checks=… fails=0`。

调试：`-- --area=<区域> --entry=<节点> --probe=right`，按住方向 90 帧，打印位置和碰到的东西。

## 结构

| 文件 | 干什么 |
|---|---|
| `scripts/main.gd` | 入口：区域加载、镜头（横竖跟随，晨在屏幕 (200,203)，0.12 秒平滑）、门（淡出淡入）、flag、提示、自测 |
| `scripts/area.gd` | 从 `art/areas/<id>/walk.json` + 图层现搭一个区域：视差、碰撞、梯子、门、开关、分岔口 |
| `data/maps/sand.json` | 陶瓦镇这颗星球由哪些块拼成。**加一块改这里**，改完跑 `tools/check_blocks.py` |
| `scripts/worldmap.gd` | 把各块的数拼成一份：换算坐标、名字前加块名、焊接缝 |
| `scripts/stream.gd` | 图：走近了在后台读，走远了放掉 |
| `scripts/people.gd` | 谁在场：巡逻的人和居民跟着块上下场，记得做到哪了（所有星球都走这里） |
| `scripts/stream_selftest.gd`、`tools/bigmap_make.py` | 大地图的自测和它用的假地图 |
| `tools/check_blocks.py` | 查每张图多大、盖不盖得满、最多同时占多少内存 |
| `tools/huaishu_art.py` | 把「槐树下」的正式图接进来，出整图 |
| `scripts/town.gd` | 能进出的房子：分层、前墙淡出、小物件、变身从小物件里认（陶瓦镇用） |
| `scripts/crowd.gd` | 街上的路人和守摊的，读 `data/maps/sand_ji.json` |
| `scripts/under.gd` | 黑的地方：暗、井口的光、水、木盆，读 `data/maps/sand_qu.json` |
| `tools/daqu.py` | 把设计那边一个大区的 json 切成块、算出跳和落的公用部分 |
| `tools/jishi_build.py`、`tools/anqu_build.py` | 生成赶集路和集市、生成暗渠（walk.json 和色块） |
| `tools/town_map.py` | 出整图：`陶瓦镇`、`暗渠`、`集市`，集市后面可以加时段 |
| `scripts/town_selftest.gd` | 陶瓦镇、暗渠、集市的自测 |
| `tools/huaishu_build.py` | 读 `../云/docs/砂岩星球/槐树下.json`，生成 `sand_huaishu` 的 walk.json（不要手改）。换正式图看 `docs/槐树下_换图说明.md` |
| `scripts/player.gd` | 只管移动：CharacterBody2D，走 / 跳 / 爬梯 |
| `scripts/look.gd` | 「长什么样」的接口，开头写了外形能从 player 读什么 |
| `scripts/look_chen.gd` | 晨的外形：动画照旧工程（100ms 一帧，快慢只改速度）+ 身上的光、头发光晕、脚下阴影 |
| `scripts/look_octo.gd` | 章鱼怪的外形 + 躲藏变身。帧号全从 `art/octo/octo.json` 读；现在是走法 C（八条触手一起跑），换图只要重新同步 |
| `scripts/look_octo_new.gd`、`octo_rig.gd`、`ground.gd`、`feet.gd` | 章鱼贴地的新画法，**默认不用**，加 `--newocto` 才换上。`ground.gd` 读 `data/ground.json`（`tools/ground_make.py` 量的画出来的地面） |
| `scripts/octo_mimic.gd` | 变身的算法，从 `../云/scripts` 拷来的，**别在这里改** |
| `scripts/patrol.gd` | 巡逻的人：休息 / 踱步 / 站岗三种行为，视线提示 |
| `scripts/police.gd` | 帝国警察一个人怎么想：看见、吹哨、追、跟丢了找、凑近看、回岗 |
| `scripts/law.gd` | 警察的公家事：谁跟谁一组、时间表、哨声传给谁、抓到送哪、查人的桌子、摊子。整个游戏那一份包也在这里（`main.eco`） |
| `scripts/stall_talk.gd`、`steal_game.gd`、`steal_text.gd`、`steal_screen.gdshader` | 摊前说话；偷窃小游戏，从 `../云/scripts/steal.gd` 搬来改的，原文件没动 |
| `scripts/law_selftest.gd`、`tools/yard_make.py` | 警察和偷窃的自测，和它们用的试手场地 |
| `tools/whistle_sfx.py` | 合成警哨声 |
| `scripts/resident.gd` | 居民：歇一会儿、做招牌动作，背筐的会慢慢走；不看她、不抓人 |
| `scripts/patrol_look.gd` | 巡逻的人和居民长什么样：读 `art/patrol/<名字>/`，换人不用改代码 |
| `tools/pack_sheets.py` | 把章鱼怪和巡逻的人的图从 `../云` 拷来，重排成多行（最宽 4096 以内），逐帧和原图对一遍 |
| `scripts/hide_selftest.gd` | 躲藏的自测 |
| `scripts/area_fx.gd` | 运行时画的小效果：风沙、狭缝漏光、筛布漏沙、两处水 |
| `data/world.json` | **有哪些星球、区域，从哪里出发，门怎么连**，每颗星球用谁的样子（`look`），巡逻的人（`patrols` 谁在哪，`patrol_rules` 所有数值），门牌和提示的字。改房间图改这里 |
| `art/areas/` | 从 `../云/art` 拷过来的，**别在这里改图**，改了旧工程的图跑 `tools/sync_art.sh canyon`（或 `snow`）。`canyon` 会连章鱼怪、巡逻人的图和 `octo_mimic.gd` 一起拷 |
| `tools/canyon_walk.py` | 生成砂岩星球五份 walk.json（谷底、狭缝按地面公式；其余在 Codex 的基础上修），walk.json 不要手改 |
| `tools/link_map.py` | 按 world.json 画连接图 → `docs/连接图_canyon.png` |
| `data/wayfinding.json` | 路牌三语（Codex 的） |

### walk.json 怎么变成物理

Codex 交的是「节点 + 折线」的图（原来是让晨沿线走的）。这里转成真的碰撞：
- walk / stairs → 单向地面；platform → 单向平台（按 ↓ 落下）。每条路一个 StaticBody2D。
- ladder / lift → 攀爬段。梯子一头没有地面（比如顶上就是门），晨挂在梯子上不松手。lift 要通行证、没断电。
- 地面的死胡同端点外 6 像素立墙，高 44；砂岩星球在 walk.json 里写了 `wall_h: 90`（跳 46~49 像素，44 的墙跳得过去）；带 requires 的路没开时，两头往里 6 像素立墙。
- 分岔口：同一个节点往同一边出去两条以上的路时，晨在附近只留一条有碰撞（见上面的键位）。

- 折返点（两条路在同一边、另一边是空的）写进 `fold_walls` 会立墙；平台想让人走出去跳下来，端点写进 `open_ends`。
- 换路只在两条路相差 8 像素以内时换，离折返点太远按 ↑ 不会掉下去，只是还走原来那条。

### 砂岩星球怎么连

![连接图](docs/连接图_canyon.png)

谷底（出发，`landing`）→ 右 → 狭缝峡谷 → 右 → 翻层故岸 → 三条路：颜料房的门进验色房；岸顶、岸底各通风筛天阶的高处、低处。验色房后门也通风筛天阶。
门全是双向，都在 `world.json` 的 `links`，每条写了出处。谷底左边在《星球设定与房间表》里通「崖脚」，那个房间还没有，已登记 `open: false`，现在是一堵看不见的墙。

### 陶瓦镇「槐树下」

- 它是大地图的第一块。1440×540，上街、下街、屋顶、竹架、地窖，不切画面。布局全来自设计那边的 `槐树下.json`，改了就重跑 `tools/huaishu_build.py` 和 `--import`。
- 游戏里这颗星球是一个区域 `sand`，节点、房子、小物件的名字前面带块名：`sand_huaishu/下街西口`。`world.json` 里的人照旧写 `sand_huaishu` 和这一块自己的坐标。
- `walk.json` 比别的区域多四样：`houses`（房子的范围、门）、`props`（小物件）、`moves`（跳、落、进出门，自测和找路用）、路上的 `house`（进了屋才有的楼板和梯子）。
- 门是按 ↑ 才进，不是走过就进：街从每扇门口过，走过就算的话整条街的墙会一路开合，楼板也会忽然挡住跳跃。想让某一栋走进范围就开，去掉它的 `enter`。
- 人在 `world.json` 的 `sand`。`house` = 在屋里，巡逻的人写了它，就只看得见进了这间屋的人；`fades` = 坐在哪家门前，跟着那面前墙淡。
- 一天四段只留了接口：每个人写 `when`，`main.set_part("noon")` 换一段的人，启动参数 `--part=`。现在只有晌午有人，光没有变。
- 八个接头都通了，见下面。

### 陶瓦镇其余几块

![整个镇子](docs/陶瓦镇_整张.png)

- 从西到东：飞船和装车台、车马店、桥和河沟 → 槐树下 → 通铺、窑棚、两条窑、碎瓦坡 → 土坑、瓜地。上面是晒场，地下从河沟的水洞一直通到土坑。块、位置在 `data/maps/sand.json`，布局全来自设计那边的 `陶瓦镇其余部分.json`，改了就重跑 `tools/taowa_build.py` 和 `--import`。
- 全是正式图了，只有飞船还是色块（烘在 `sand_zhenxi/lower.png` 里）。美术再改图，跑 `tools/taowa_art.py`，见 `docs/陶瓦镇_换图说明.md`。
- 地图两头被塌下来的土（镇子西边 `sand_lan_xi`）和草垛（集市东口外 `sand_lan_dong`）拦着，各是单独一小块，那边做好以后从 `data/maps/sand.json` 删掉就通了。往里走的口：车马店口、沟里通暗渠；瓜地口还只登记在 `exits`，没有提示。
- 通铺和凉了的窑有两扇门，写 `doors`。窑里那架梯子通到地下的老窑；人在窑里时，窑顶上那几条路暂时没有（路上写 `closed_in`），不然往上一跳就穿出去了。
- 晒场西头是敞着的崖边，走出去会落到上街。

### 陶瓦镇的背景和跨块的图

- `tools/jing_make.py` 从 `../云/art/sand_town/` 把三批图裁掉空边拷进 `art/jing/`，数写进 `data/maps/sand_jing.json`：`背景/`（8 层加牛车）、`标杆_碎瓦坡/`（后二、后一、最前）、`标杆_镇里/`（房子周围一层层的东西）。画的人改了图就重跑它，再 `--import`。
- 背景由 `scripts/backdrop.gd` 摆，有两套，只读一套：旧的 8 层（`far`），`--newlook` 的逆光 7 层加往东接长的 8 张（`far_new`，来自 `背景/逆光/` 和 `逆光/陶瓦镇/sand_ganji/背景/`，天和光晕同速，云丝和光晕是加法）。图由 `stream.gd` 整套来去。旧的只画到出镇的地方，新的画到赶集路尽头：镜头再往东 320 像素慢慢换回原来的 `sky`、`plain`。集市用的还是原来那套，暗渠没有。
- 跨块的大图是 `scripts/stream.gd` 的 `wides`：不属于哪一块，按自己的框走近了读、走远了放，所以过块不断。每张写 `over`（在哪一层上面几格）、`speed`、`fade_y`（镜头高低到哪儿淡入、淡出）、`look`（只在新样子 / 旧样子里有）、`add`（叠亮）、`fades`（进哪栋房子时跟前墙一起淡）。要往两层中间插东西，在 `jing_make.py` 里加一行就行。
- 从后到前：天色 云远 云近 极远山 远处 远地 中景（牛车）近坡 → 后二 → 后一 → cliff upper → 崖影 街后 → lower → 各处的「后」→ main → 房子、小物件 → 影子、挂在外墙上的 → 人 → 章鱼 → 各处的「前」→ front → 最前。
- 不开窗口看一屏：`python3 tools/town_map.py 屏 2520 10 看.png`，两个数是镜头左上角（「槐树下」的坐标）。没有光、没有会动的东西。

### 赶集路、集市、暗渠（色块）

![集市](docs/集市_整张.png)

![暗渠](docs/暗渠_整张.png)

- 集市是一座大桥，上下四层：棚顶、街面、桥洞里的木廊、河床，底下还有水窖通暗渠。暗渠摆在镇子上空，和陶瓦镇、集市三个路口连成一个能绕的圈。
- 布局全来自设计那边的 `赶集路.json`、`集市.json`、`暗渠.json`。改了就重跑 `tools/jishi_build.py`（前两个）或 `tools/anqu_build.py`，再 `--import`、`tools/ground_make.py`、`tools/town_map.py 集市`。换正式图看 `docs/暗渠和集市_换图说明.md`。
- 摊子 30 个，一天四段各自开合。木架子一直在，收了摊也能踩。换时段用 `main.set_part()`。
- 路人（`scripts/crowd.gd`）只是背景：不挡路、不看她、不进存档。哪段多挤写在数据里，下午最挤。
- 集市和暗渠有名字的人由 `jishi_build.py` 写进 `world.json` 的 `residents`，别手改，重跑会整批换掉。
- 通到还没做的大区的口：集市东口是草垛；暗渠东边两个口和岔渠口在 `anqu_build.py` 里用塌土堵着。

### 巡逻的人

- 谁在哪写在 `world.json` 的 `patrols`；视距、反应时间、追的速度、停多久这些数全在 `patrol_rules`，每一项的意思写在文件开头，单个人也能单独改。
- 休息：大部分时间闭眼（头上 z），抬头前冒点点、视线慢慢伸出来，再看几秒。踱步：走到头停一下再转身。站岗：左右转头，转头前视线一闪一闪，转头那一下两边都看不见。
- 看见以后：起疑（?，视线从眼睛那头一颗颗变橙）→ 认出来（!，变红）→ 追；躲开视线会慢慢忘掉。追丢了站着找一下，走回原位。
- 换人：图放在 `../云/art/characters/<名字>/`，改 `who`，跑 `tools/sync_art.sh canyon`。json 格式写在 `patrol_look.gd` 开头。
- 新人物的图按走 26、追 64 画的，改这两个数脚会滑（背筐的 `sand_porter` 走 18）。

### 帝国警察

- 人在哪、桌子、落点、摊子写在 `world.json` 星球里的 `police`，格式在 `scripts/law.gd` 开头，样子照 `data/maps/police_yard.json` 抄。所有数在 `police_rules`。
- 巡逻两人一组：走约 150 像素停一下，后面那个回头看身后；到头一个先转、另一个后转。查人的守口子：站着左右看，坐着看一会儿低头一会儿，写 `nap` 就是午睡。管事的坐在屋里，看见她先喊人，再站起来慢慢走过来抓；她一出屋就坐回去。
- 陶瓦镇有一个：早上在飞船旁边走，晌午在车马店楼上睡，下午坐在桥头盖章，傍晚看牛车进镇。**数据别手改**，设计改了重跑 `tools/police_data.py`，它把陶瓦镇和集市的两份 json 抄进 `world.json`。
- 集市早上 4 个、晌午 2 个、下午 6 个、傍晚没有。被抓送到桥头外面，东西扣在桥头查人的桌上，晌午他睡着时好拿。三个能偷的摊子：罐子、布、菜，傍晚收摊。
- 摆警察要避开这三种：警察守在死路口、她只有警察身后才有梯子、两头都有警察而中间没梯子。这时她只有约 0.9 秒，过了 1.2 秒多半跑不掉，等他追起来就一定跑不掉，跳也跳不过去。
  她身后留一架梯子，或者 340 像素以上的路就没事。重量一次：`--lawtest=trap`，环境变量 `TRAP=梯子 / 死路 / 两头 / 晚跳 / 多宽`。
- 近处有东西响，叫 `law.noise(在哪响, 传多远)`：同一层醒着的警察往那边看 1 秒，不走过去；同一个人 6 秒内不重复看。
- 坡上抓人一律朝下坡拖。她在上坡那边，就先从他脚边滑到下坡，他转过身再抓。正拖着的时候换时段，会当场放开她。
- 偷东西时的问答在 `data/steal_talk_sand.json`，三个砂岩摊主一人一套，一句一行，是建议稿。格式和 `data/steal_talk.json`（本2兔写的萝卜摊主那套）一样，没写在里面的人用萝卜那套。
- 摊主说的话在 `data/stall_talk.json`，每人三句，是建议稿。半身像原稿放 `../云/art/steal/<人>/portrait_*.png`，`tools/pack_sheets.py` 拷进来，没有就用萝卜摊主的。
- 从停下盯住到开始追：都是约 1.6 秒。追 112 像素/秒，她走 150、快走 225。拉开 190 像素、上下差 60 像素、或者变好了，他就跟丢，走到最后看见她的地方找。
- 平时的位置全由时间表按时间算，所以走远下场、换块、回来都接得上。
- 换长相：图放 `../云/art/characters/empire_*`，重跑 `python3 tools/pack_sheets.py` 再 `--import`；谁用哪张写在 `police_rules.who`。
- 物品的小图标放 `art/items/<物品>.png` 就会自动用上，现在一张都没有，全是小色块。

### 换角色、接躲藏变身

- 换外形：写一个 `extends "res://scripts/look.gd"` 的脚本，`player.set_look(它)`，或者登记到 `main.gd` 开头的 `LOOKS`，再在 `world.json` 的星球里写 `look`。碰撞盒大小由外形的 `body_size()` 定。
  `player.motion()` 给 idle / run / stop / crouch（蓄力）/ jump / fall / climb / hang，`player.slope` 给脚下的坡（往上为正）。
- 变身要的三样：`area.mimic_source(player.position)` → `{src 主层整张图, src_off 左上角世界坐标, src_repeat, ground_fn 地面高度函数}`，字段名和 `octo.gd` 对着。
  地面函数从她站的那层开始往两边跟，换了地方要重新取。会躲的外形再实现 `can_hide / hide_state / disguised / hide_now / come_out / cancel_hide`，`player.gd` 会自动接上 X / J 键、躲着时锁住移动。
  已拿真的 `octo_mimic.gd` 在五个新区域跑过 `grab` + `morph`，每次 50~300 毫秒，所以放在后台线程，趁蜷起来的 0.6 秒算完。

**以后给 Codex 的要求**：路的两头要落在真的地面节点上；梯子两头要是地面节点或门；同一边分岔的两条路，离开节点 40 像素内要拉开 20 像素以上的高差。长远看，有战斗的区域要交实心地形（多边形），不要只交线。

## 还没做的

- 晨缺「跳起 / 下落」「爬梯」动作，现在借走路帧和待机帧（要请奥斯卡画，见记忆「动作需求少而精」）。
- Codex 测试场景里的效果只接了风扇转子：灯、暖气、扫描门、货梯厢、雾、冰上滑手、断电换图都还没接。
- 各区域的特殊镜头（换层井的固定两屏、风扇井的纵向重映射等）没接，现在一律跟随。
- 存档、战斗、对话都还没有。
- 陶瓦镇：飞船、大烟囱会动的烟没人画。盐湖、大石头、地坑村、凉沟没做，口子拦着。
- 赶集路、集市、暗渠全是色块。警察走过来时人往两边让、坐着看热闹的人、滴水的声音没做。没有图、先用别的动作顶的：敲鼓的补袜子；说书的、老瘪早上睡觉（现在早上不在）。羊是色块，拔牙的没有。
- 近处这一圈一直往右走绕回来：引擎能做，正式地图还没连成。
- 大地图：真窗口里要看的四件写在 `docs/大地图_边走边加载.md` 最后。以后打包正式版要把 `test/` 排除掉。
- 陶瓦镇：水桶（x 1234）被墩子挡住一半，要露出来得挪一个，没动。
- 陶瓦镇：一天四段、堵屋顶的洞、让驼叔背走都没做。墙上的影子（`_墙影.png`）没接。真窗口里要看的：前墙淡得快不快、按 ↑ 进门顺不顺手、屋顶一级级跳的手感。
- 真菌星还没接；废料站的「运往真菌星」门暂时不通。雪原和砂岩星球之间没有路（飞船 / 降落都没做）。
- 警察和偷窃缺：卖布的、卖菜的半身像；摊主的台词等作者改；买东西只是最简单的一版。
- 砂岩星球旧谷底三个巡逻的人是给作者试玩的，追上只弹开。
- 章鱼怪在最陡的石阶（故岸 58~62 度）上用的是 30 度那套图，触手和坡面对不齐。身上没加峡谷的光和影子（晨有）。
- 雪原死胡同的墙还是 44 高，晨跳得过去，会掉出地图再被送回来。改法同砂岩星球（`wall_h`），没动。
- 作者 12-24 开窗口玩过砂岩星球一次，之后改的键位只跑过 headless。Claude 没开过窗口，等作者说「去测试」。砂岩星球要在窗口里看的：晨身上的光和阴影、风沙和漏光的浓淡、折返石阶按 ↑ 的手感；章鱼怪走路换坡、爬梯子的观感，变身的过程和睁眼伸触手，巡逻人的视线点点和头上的记号，左下角的提示字，↓ 和 X 顺不顺手。

### 砂岩星球图上的问题（图在 `../云/art`，没改）

- `canyon_foldshore/main.png`：晾砖台右端（x≈942，y 809→872）没画楼梯，Codex 原来的路在那里是走空气。现在改成走到台边跳下去，只能从左边梯子上来。要能从右边上去得补画楼梯。
- `canyon_foldshore/front.png`：前景暗土堆有几处竖直的硬切口，高 45 像素左右，图内 x = 612、1165、1732、2137、2650、3480。
- `canyon_windstairs/main.png`：两个工人画死在主层里（x≈783 和 1608），不会动；将来章鱼怪在旁边躲，会连人一起变。
- `canyon_colorhouse/main.png`：墙和物件是一整张不透明的图，变身认不出单件东西，只会变成地面鼓包。想在屋里变成罐子、箱子，要把物件分到单独一层。

## 改动记录

### 2026-12-25 · Claude（sand-touch）· 凉沟的大藤会荡，火盆的提示，飞船抖两下
- 新的 `scripts/vines.gd`（`main.gd` 加一行）：凉沟最靠前的 17 根藤，碰到会荡开再荡回来，没碰到只在风里微微动，一屏明显在动的最多三处。手感在 `tools/vine_sim.py`，两边要一起改。要重跑 `lianggou_make.py`、`lianggou_dusk.py` 才看得见。
- `coat.gd`：站在火盆跟前、包里有东西、还没烧过，出「B 看包」那句。
- `brazier.gd`、`fire_cast.gd`：烧够那一下船身抬一格、停、再抬；舷窗、火光跟着挪，船前的土不动。
- 只过了语法检查，没在游戏里看过，没自测。

### 2026-12-25 · Claude（sand-design）· 不偷的人也走得通了
- 新 `scripts/gang_jar.gd`：缸婆收陶罐，头一只两串陶片，第二只一串，睡一觉又收。她接过去、重数一遍、敲两下缸，图全是现成的。新词一句 `hint_jar_give`（建议）。她的钱 6 → 7 串（`economy.json`），铜铃没给以前留四串买铃。
- 新 `scripts/steam_wave.gd`：头一天进面铺，蒸姨举着漏勺摇两下，睡过一觉就没有了。
- `pot_wheel.gd` 的 `can_make()`：每睡一觉多拉一只坯。`jar_cart.gd` 的 `talk()`：包里没有陶片，还章不算办完，有了再来盖。
- `main.gd` 加两行建它们，提示名单加「给缸婆的罐子」。
- 编译过，没自测，没进游戏。

### 2026-12-25 · Claude（sand-build）· 第十一趟：傍晚走一遍（sand-far）
- 背景和坡后头的图层可以各写各的傍晚颜色了：`jing_make.py` 的 `FAR_DUSK`、`HILL_DUSK`。背景的由 `backdrop.gd` 记下、`sun.gd` 的 `_push()` 乘；坡后头两张走 `stream.gd` 的 `_wide_tone()`，走得比地面慢的改成除以「远」。`town_map.py` 同步了。
- 集市后排的 `DUSK` 换了数；傍晚的沙墙、近沙，远处那条沙路换了图（`moved.py` 的 `LATER`）。
- 没导入，没编译，没在游戏里看过。

### 2026-12-25 · Claude（sand-air）· 飞碟灯照出来的长影子

- 灯到头顶时不再直直往下铺成倒影：远了斜出去，近了缩成脚边一小摊，越远越窄越碎，颜色往暖褐里压。改 `drone.gd` 的 `_throw()`，新文件 `drone_cast.gdshader`。试画：`云/tools/sand_town/街影/飞碟的长影.py`。
- 编译过；着色器没在游戏里跑过，没进游戏看过。

### 2026-12-25 · Claude（sand-build）· 第十一趟：飞船单独成一张，西边的塌石
- 飞船从 sand_zhenxi 的 lower 里拆出来了。`jing_make.py` 的 `ship()` 给 `sand_jing.json` 的 wide 加：飞船、船前的土（lower+1），坑、影、飞船影（main+1），同一层照表里先后画。要抖、要飞走，挪「飞船.png」那条。
- lower 换成没飞船的那张，在 `moved.py` 的 `LATER`。原来的 lower 或影子重出过，`jing_make.py` 会停下，要先重跑 `云/tools/sand_town/land/飞船抠出来.py`。
- 塌石两张在 `art/newlook/rubble/`，由 `rubble.gd` 画。
- 没导入，没编译，没在游戏里看过。

### 2026-12-25 · Claude（sand-police）· 大烟囱上坐着的飞碟（总开关关着，玩家还看不见）
- 新：`scripts/lid.gd`、`data/lid.json`。大秤倒了以后，一只飞碟坐在窑坡大烟囱口上，烟从矮烟囱的门洞喷出来，坡顶和老土洞走不通。推一只罐子堵门洞，自己再变成罐子挨着它，飞碟就给顶上天。标记 `yao_lid_gone`。
- **总开关是 `lid.json` 的 `on`，现在 `false`**：飞碟、烟、墙都不建，和以前一样。sand-design 核过卡不卡死再改成 `true`。
- 飞碟还是 `drone.gd` 那一只（`rule.lid`），在哪、灯亮几成、眼皮多大回头问 `lid.gd`。镜头抬高走 `law.gd` 的弹簧。
- 多一个路口：老窑井脚通旧渠西头，要有 `yao_lid_gone` 才通（`locks_make.py` 和 `sand_locks.json` 都手加了这一条，没重跑脚本）。
- 那个路口开着的时候挪到砖墙跟前（`lid.json` 的 `gates`）：老窑底 (1981, 606)，旧渠西头 (2234, -1298)。
- 砖墙在 `scripts/lid_wall.gd`：飞碟清了以后，她头一回走到哪一边跟前，当着她的面冲开，记 `yao_wall_seen`。图从 `云/art/sand_town/老窑砖墙/` 整个拷进 `art/newlook/lid/` 再导入就用上；没拷以前不画也不挡。
- 飞碟的灯照到她、她没躲着，叫 `look.in_light()`（`drone.gd` 的 `_watch`），抓帽檐往上看。只管样子。
- 卖布的一天只有一块布（`economy.json`）。
- 单独查过语法，没进游戏，没跑自测。四样图还没有，单子在 `云/docs/砂岩星球/做法_第二只卡路口的飞碟.md` 最后。

### 2026-12-25 · Claude（sand-air）· 四间屋的灯挪了位置（等审）
- `data/sun/taowa.json` 里 bu、piao、bank、pi 的「晚灯」改了。`art/newlook/lamps/` 和 `art/sun/` 还是旧位置，要一起装、重烘。

### 2026-12-25 · Claude（octo-anim）· 她三样干站着的补上动作
- `look_hero.gd` 加 `in_light()`（站着被飞碟的灯照着，等 `drone.gd` 叫）、`work(名字, 秒, 点)`（动手开路九处，等 `opens.gd` 叫，东西晚 0.3 秒再动）；端着碗骑粮袋自己认，不用接。
- `hero.png` 多第 15 行，`ride.png` 多 `sack_bowl` 110 格，旧格子一格没变。编译过，没在游戏里看过。

### 2026-12-25 · Claude（sand-houses）· 三个小图标

- `art/items/` 加三张小图标：stamped_shard（盖过章的陶片）、blue_stone（蓝色石头）、commute_card（通勤卡）。.import 已经有了；没在游戏里看过。

### 2026-12-25 · Claude（sand-design）· 茶馆二楼第二天起有人听书
- `day.gd` 的 `_other()` 多立一个 `slept_once`（睡过一觉就有，不进存档）。`world.json` 茶馆二楼加两位茶客，晌午、下午在。
- `tale_stop.gd`：两位茶客会仰，大坑改用抬头瞪眼那格。编译过，没跑自测，没在游戏里看过。

### 2026-12-25 · Claude（sand-beings）· 飞碟来了，街上的人会缩、会松开
- 播放在 `resident.gd` 的 `_ducks()`、路人在 `crowd.gd` 的 `_stopped()`；`pickings.gd`、`candy_cap.gd`、`my_pots.gd` 各改一两行。细节见 `云/PROJECT.md` 同名那条。
- `art/patrol` 换了 14 个人的图和 json，格子排法变了，先导入再开。
- 五个脚本 --check-only 过了；缩、停、松开、接着做，用假飞碟在后台走了一遍。没进游戏看过。

### 2026-12-25 · Claude（sand-touch）· 火盆接上五个动作、推塌石
- `brazier.gd`、`coat.gd`：转身、烤火、扔、舍不得、抬头看船都接到 `look_hero.gd` 的 `turn_to`、`tending`、`by_fire`、`gaze`。舍不得的那件在她手里时包里还有，再按 E 才烧。
- 新 `scripts/rubble.gd`：飞船西边的塌石，走到头还往左顶就掉一撮沙、小石子磕一下。图要放 `art/newlook/rubble/`，没放就不出来。
- 编译过，没在游戏里看过。

### 2026-12-25 · Claude（sand-build）· 第十一趟上半补：垂根和葡萄会晃、两姐妹家和姥姥家地上的光
- 都过审了，从 `tools/先不换/` 放开，重跑 `lianggou_make.py`、`lianggou_dusk.py`。葱家还压着，等小修。
- 没导入，没编译，没在游戏里看过。

### 2026-12-25 · Claude（sand-build）· 第十一趟上半：没审的退回去压住
- 上半六样在第十趟收口时已经装了。这回把混进来的没审的图退回审过那版：凉沟三家屋里的光、会晃的垂根、葱家小桌。
- `lianggou_dusk.py`：抠过的傍晚图也认 `tools/先不换/`，以前不认。
- `tools/先不换/说明.txt` 头一行写「正在装 / 装完了」，提交、编译前先看它。底下写着压了什么、什么时候放。
- 没导入，没编译，没在游戏里看过。

### 2026-12-25 · Claude（sand-design）· 把干粮还给数哥、说书的卖关子时变身
- 新 `scripts/extra_pack.gd`：第三天晌午把一包干粮放在数哥脚边，他再数一遍，抱进粮水铺。抱起来那一下收掉 `robbed_dage` 并存档：大个不再回头看，第五天数哥不来，再偷又会来。老存档不用转。
- 新 `scripts/tale_stop.gd`：说书的卖关子时（`suspense` 第 0.4 到 2.4 秒），她在台前变身，他指着她接着讲，听的人仰一下。
- `main.gd` 的 `load_area()` 加两行。没有新图、新词、新存档项。编译过，没跑自测，没在游戏里看过。

### 2026-12-25 · Claude（sand-police）· 蓝石头换布，布不管哪儿来的都裹得住赃物
- `economy.json` 卖布的加 `"swaps": {"blue_stone": "cloth"}`，菜单里会多一条「给 蓝色石头」。他的布卖完了就换不了，睡一觉补货。
- 被抓搜身：包里有布就只扣一块布，偷的、买的、换的都算，有偷来的布先扣偷来的。`economy.gd` 的 `seize()`、`law.gd` 的 `loot()`。身上没有偷来的东西，布不会给收走。
- 单独查过语法，没进游戏，没跑自测。

### 2026-12-25 · Claude（sand-touch）· 门让开的边收窄、垂根和葡萄活了、拉坯的盘子
- 进门墙让开的那条边 0.62 → 0.3：`door.gd` 的 BAND、`door_part.gdshaderinc` 的 PART_BAND、`../云/tools/sand_town/门/让开.py`，三处要一样。
- `hang.gd` 吊着的多一种 `pin`：两头都拴着，只鼓当中（凉沟的垂根）。`tools/hang_sim.py` 跟着改了。
- `pot_wheel.gd`：盘子、触手、泥水不再自己乘 `_tone`，air.gd 已经染过了。泥那份留着。
- 编译过，没在游戏里看过。

### 2026-12-25 · Claude（sand-air）· 火盆的光、圆灯的光跟着晃、灯不再被天色压两遍（等审）
- 新文件 `scripts/fire_cast.gd`、`fire_cast.gdshader`：火盆的光叠在飞船和沙地上，数从 `brazier.gd` 的 `glow()` 来；人身上那层是 `sun.gd` 的 `by_fire()`，算法在 `sun.gdshaderinc`。没有火盆的图就没有光。
- `morning.gd`：茶馆圆灯亮的那片和光跟着 `hang.gd` 晃；灯身算屋里的颜色，火苗自己亮。
- `day.gd`、`economy.gd`：睡过以后，过了晌午再进客栈才到傍晚；天亮把「收过几件」清掉。
- 脚本编译过，着色器没真跑过，没在游戏里看过。

### 2026-12-25 · Claude（sand-build）· 第十趟收口：矮影子、前景切边、远景第 3 轮、客栈睡觉、葡萄会晃
- `tools/先不换/` 清空了，一张都没压。
- `jing_make.py`：风蚀石下边贴住屏幕边；崖顶的窗从 `远景层次/崖顶.json` 进；`fourth()` 那批前景（沉石等）也认 `moved.held()`，以前换了图它不跟。
- `moved.py` 的 `LATER` 加了前景切边四张。客栈睡觉的两张图由 `newlook_art.py` 从 `街影/客栈睡觉/` 拷，和 `day.json` 的「窗里的天」是一套。
- 没导入，没编译，没在游戏里看过。

### 2026-12-25 · Claude（octo-anim）· 蹲在台阶上，两条触手踩在两级上
- `look_hero.gd` 的 `_prop()` 重写：原来两条直着撑下去，像高跷。现在膝弯鼓着，一前一后踩在两级上，台阶面由 `_treads()` 现量。编译过，没在游戏里看过。

### 2026-12-25 · Claude（sand-houses）· 进门出门墙淡掉那一下
- `indoor.gdshader`：外沿不再有短齿和白框，压暗的墙留一点纹路，屋顶罐子底下的亮线去掉，凉沟的屋子底下不多照。
- `stream.gd`：出门时等墙长回来，前景的大件才回来，和进门一样。`world.json`：八个站在门口不让开的人加了 `fades`。
- 凉沟四间的 `前墙.png` 换了，露出屋檐的木头。两个脚本编译过；没在游戏画面里看过。

### 2026-12-25 · Claude（sand-design）· 三条断了的线接上，只动数据
- `data/economy.json`：砂岩星球十个收陶片的人也收盖过章的陶片，一串当两串；卖菜的肯拿瓜干换罐子（`swaps`）。`economy_selftest.gd` 508 行跟着改。
- `data/nooks.json`：鸽子窝收铜珠子、弹簧、新钱，不再收音乐盒（留给糖嫂）。
- json 都验过能读。没跑自测，没在游戏里看过。由来 → `../云/docs/砂岩星球/每根线两头.md`。

### 2026-12-25 · Claude（octo-anim）· 主角在火盆边上的动作
- `look_hero.gd` 新加 `turn_to()`（一愣、转身、低头看）、`tending()`（warm 烤火 / throw 扔进去 / loath 舍不得，缩回来抱住）、`by_fire()`（拉大衣时往后退，别挡住火盆）、`tend_at()`。等 sand-touch 接。
- `hero.png` 加了第 14 行（8 格），旧的没变，要重新导入。编译过，没在游戏里看过。
- 飞船比她矮，`gaze` 看船顶抬不了头，要看尾翼上头的天：(-1594, 300)。

### 2026-12-25 · Claude（sand-build）· 第十趟下半：最后七间屋里、豆架会晃、沟30 叶子、晒场脚下的土、灯挪好
- 屋里换完 16 间。凉沟三家屋里吊着的也会晃了，傍晚用抠过的那份。
- `tools/moved.py` 的 `LATER` 加了沟30 两张前景叶子。`jing_make.py`、`lianggou_make.py`、`装图.sh` 读什么都先认 `tools/先不换/`（图和 json 都认）。
- 灯图和 `data/sun/taowa.json` 的「晚灯」是一套，要一起换，再跑 `sun_bake.py`。
- 凉沟重出的次序：`装图.sh` 拷屋里的件 → `lianggou_make.py` → `lift_dry.py` → `lianggou_dusk.py` → `sun_bake.py`。
- 没导入，没编译，没在游戏里看过。

### 2026-12-25 · Claude（sand-things）· 音乐盒给糖嫂、街上的草会倒、又十处吊着的会晃、四张长凳能站
- 音乐盒给了糖嫂，摆在糖摊上转着响，她跟着晃头，响到傍晚收摊；走近听得见，走远没有，飞碟来了照样响。`candy_cap.gd`、`main.gd` 多记一个 `candy_day`、`world.json` 糖嫂那条拆成给了和没给两份；`art/patrol/sand_candy` 多三格。
- 街上的草 `tools/touch_grass.py`：11 块地 224 丛，用碎瓦坡那 18 种。镇上原来画死的方块草，新样子里不画了（`jing_make.py` 里叫它的 `old_out`），小石子留着。写 `touch_草_*.json`。
- `tools/swing.py` 加十处会晃的（面铺后头塔中间的旗被屋顶挡死，撤了，换成集市台阶口横梁上的帘子，这一处要再导入一次），另加 `FILL`：抠走以后会露洞的小地方照旁边的墙色补。
- 长凳 `tools/touch_bench.py`：水铺、客栈、茶馆外、茶铺四张能跳上去，凳面往下弯一两格（`touch_things.gd` 的 `Bench`）。站的平台写在 `sand_new.json`。
- 街上小罐小缸的响声：全街一秒最多两声，同一件三秒内不再响（`touch.gd` 的 `small`，`touch.json` 的 `again`）。
- 验过：`touch.gd`、`touch_things.gd`、`candy_cap.gd`、`main.gd` 语法没错；糖嫂、响声、长凳用假场景跑过。没导入、没进游戏、没听声音、没跑自测。凳子高 15 上下，飞碟和巡逻的人碰到它会怎样没试。

### 2026-12-25 · Claude（sand-police）· 摊主缩着的时候不叫他换动作
- `pickings.gd` 的 `_cowed()`：摊主正缩、缩着、正松开，就不再叫他换动作，松开以后接着刚才的；松开那一下算平常，不算没看见。有 `cower` 图的人才算，现在图还没装，游戏里没有变化。查过语法，没进游戏。

### 2026-12-25 · Claude（sand-police）· 井里在吼，后门跟着跳
- 集市河床那口井，人离井底 700 像素以内听得见大喝水的在吼，越近越响（最远 −34 分贝，井底 −18）。数在 `data/ears.json` 的 `well`，`ears.gd` 的 `_sing()`。
- 井边那头牛（晌午、下午在）吼起来转头看井，吼完转回来。`ears.gd` 的 `_ox_turn()`。
- 井底的后门还闩着的时候，每吼一声跳两下，门闩跳起来又落下。`cellar_door.gd` 的 `_shudder()`。外头正推着、正在抽闩、门开了都不跳。
- 清了大喝水的，三样都停。单独查过语法，没进游戏，没跑自测，响度没听过。

### 2026-12-25 · Claude（sand-touch）· 飞船边的火盆（代码，等图）
- 新 `scripts/brazier.gd`、`data/brazier.json`（`on` 改 false 就整个没有）。站在火盆 40 像素以内拉开大衣，E 是扔进火里。火高、四扇舷窗跟着存档里的 `fuel` 走。没有 `art/newlook/brazier/件.json` 就不出来。
- `coat.gd` 留了口子：area 底下的节点有 `wants()`、`hint()`、`take()`，站在它跟前挑好的就交给它。
- `economy.gd` 加 `burn_at(k)`：烧包里第 k 条。`economy.json`：砂岩星球 `fuel_to_leave` 6 → 24，稀泥重量 4 → 1。`economy_selftest.gd` 四处照着改了，没跑。
- `main.gd`：建火盆一行，`KEPT` 加 `fire_met`。`world.json` 加 `hint_coat_fire`。
- 只编译过，没在游戏里看过。飞船晃没做。

### 2026-12-25 · Claude（sand-air）· 进屋以后不该露出来的
- `air_life.gd`：草籽和近处的烟到了开着的屋子就淡掉。`indoor.gd`：飞碟从开着的屋子跟前过，机身和灯柱压暗，眼睛不压。
- `inn_bed.gd`：屋里的颜色只由 air.gd 挂的材质乘。**自己画在屋里的东西别再乘一遍 `air.now["屋里"]`**，除非自己带了材质。
- 只查过语法，没进游戏。

### 2026-12-25 · Claude（sand-police）· 第二天飞碟更难躲、摊前菜单不能躲灯
- 西街飞碟睡过一觉以后，飞过偷过的摊子 170 像素，抖一下、响一声，掉头回来看一眼再接着走。`drone.gd` 的 `_second_look()`，哪几摊问 `law.marked()`，数是 `drones.json` 的 `again`，用新工具 `tools/again_watch.py` 核。
- 陶瓦镇飞碟早上也来，还是大秤清了才有。
- 站在摊前，灯心飞到离她 175 像素（照到她以前 1.5 秒），菜单自己合上，她抬头看；灯走了才打得开。`drone.gd` 的 `nears()`、`law.gd` 的 `_look_up()`、`stall_talk.gd` 的 `shut()`。已经在偷的不管，照旧是灯照到才抽手。
- 单独查过语法，没进游戏，没跑自测。

### 2026-12-25 · Claude（sand-touch）· 葡萄桥、豆架、屋里吊着的傍晚、碰响
- `hang.gd`：「吊着」多了 `tie`（吊在哪座桥上，桥歪它就荡）和 `eve`（傍晚那份，跟着凉沟的灯淡入）；「扎根的」多了叶子抖；`nudge` 连照着光的那张一起挪。
- 碰响：`hang.json` 的 `loud`（多快才响）、`twice`（多快才有第二声）、`quiet`（隔多久才许再响）。别用 `tools_clink`，它有五秒。
- `lianggou_dusk.py`：三家傍晚的整间图，游戏里那份 屋里/件.json 带 `eve` 才换成抠过的。要先拷件再跑它。
- `hang_sim.py` 多了「葡萄」「豆架」两段；`hang_town.py` 遇到吊着的、扎根的跳过。
- 没在游戏里看过，响声没听过。

### 2026-12-25 · Claude（sand-air）· 屋里的灯挪了十间
- `data/sun/taowa.json` 的「晚灯」照新的屋里图改了，要和 `art/newlook/lamps/` 一起换，再重跑 `sun_bake.py`，不然灯和光错开。

### 2026-12-25 · Claude（octo-anim）· 主角在台阶上：触手只搭高一级，蹲下只歪一半
- `hero_body.gd` 新加 `_one_up()`，只管站着，走路迈几级没动。`look_hero.gd` 的 `_slope()` 在台阶上减半，斜坡照旧；`_prop()` 让低的那边两条触手撑下去踩着台阶，帽子大致放平，变东西之前收回来（`_propped()`）。编译过，没在游戏里看过。

### 2026-12-25 · Claude（octo-anim）· 主角拧大秤的水嘴：拧不动、拧得动
- `look_hero.gd` 新加 `twisting("slip" 或 "turn", 第几秒)`、`twist_hand()`，等 sand-lift 在 `big_scale.gd` 里叫。她站在 x=5916、脚底 y=274、脸朝右。
- `hero.png` 加了第 13 行（13 格），旧的没变，要重新导入。编译过，没在游戏里看过。


### 2026-12-25 · Claude（sand-police）· 被机器吹倒能早点起来
- `ears.gd`、`drinker.gd`：落地用 `look.tumbled()`（滚半圈坐住、扶帽子），坐满从 2.2 秒改成 1.2 秒。`flood.gd`：趴着还起不来的时候按键，撑起来甩甩水再趴下（`nod`）。
- `tether.gd`：走过去顶着活板半秒，和跳起来撞一下一样，飞碟回头看；按着不放只算一回。
- `cellar_door.gd`：暗渠那头加「推推看」，门缝的光宽一格，门闩那段不亮，然后才出「从里头闩着」。
- `pickings.gd`：飞碟来了摊主停住的时候算平常，不再按停下那一刻算。
- `ears.gd`、`drinker.gd`：坐了 0.4 秒以后，按方向、跳、躲就起来，和大耳朵一样（数据里的 `early`）。小耳朵第四回等老鼠来带的那次除外。
- `flood.gd`：第二回被冲走起，趴 0.8 秒以后按键就起来，站在石墩上等水退。第几回看 `washed_n`，不进存档。
- `drone.gd` 的 `looms()`、`law.gd` 的 `looming(x)`：飞碟的灯离 x 330 像素算来了，过了 130 像素算走了。`pickings.gd`：摊主有 `cower` 这段动作以后，缩着就算看不见摊子；现在还没有图，不起作用。
- `tools/ears_players.py`、`tools/drinker_players.py` 改成按 `early` 试玩。单独查过语法，没进游戏，没跑自测。

### 2026-12-25 · Claude（sand-build）· 第十趟装图：九间新屋里、屋里吊着的会晃、灯、凉沟第 2 轮
- 屋里九间：茶馆、敲鼓的家、布庄、药铺、客栈、面铺、瓦匠家、拉坯铺、车马店。客栈的 `inn/床头小灯.png` 连着背后的墙，由 `tools/newlook_art.py` 跟着一起换。
- 屋里吊着的东西由 `hang.gd` 画（`踩上去会动/屋里/件.json`），**别再当小物件登记**，会重影。
- 凉沟远处多三层：远谷、远瀑（6 格）、远河（12 格）；`lianggou.gd` 的远景能放多格的图了（`_build_far`、`_show_far`）。小图多了低崖、豆架、垂根。
- 暗渠护墙、碎瓦山、沟30 水边、集市东头接缝、槐树下埋着的三只缸，都换成过审的。屋里的灯在 `art/newlook/lamps/`，`装图.sh` 会拷。
- 罐蟹旁边的麻袋往东 19 格，影子由 `jing_make.py` 一起挪；它现在先核一遍再写文件，不会写到一半停下。
- `tools/hang_rest.py` 认得吊着的了，拼图里才有它们。`tools/装图核对.py` 多看护墙、低崖、豆架和六间屋里（晌午、傍晚），共 62 处。
- 茶馆的圆灯往东挪 18 格，挂回墙上那根绳子：先写在 `装图.sh` 里，等 `云/` 的数改了那句可以删。`tools/town_map.py` 的灯和灶火改看装好的那份。
- 还压着没换的在 `tools/先不换/`，为什么写在里头的 `说明.txt`。凉沟三家屋里的东西先不晃：傍晚那张还没抠，会重影。
- 没导入、没编译、没在游戏里看过。

### 2026-12-25 · Claude（octo-anim）· 主角跳起来时脚下留一小块影子
- `sun.gd` 的 `_shadows()`：主角在大太阳底下也有脚边那块短影子，离地越高越靠它（长影子会甩出去看不见）。短影子不再高出地面线。`sun_puddle.gdshader` 多一个 `warm`（暖棕），`COLOR.a` = 掺几成，只有主角用。
- `look_hero.gd`：半空量地也填平假坑。编译过，没在游戏里看过，着色器没查过。


### 2026-12-25 · Claude（sand-police）· 桌上少一件就掉头
- `drone.gd`：西街那只巡街的时候，桌上少一件就掉头赶回来（`missed()`，`law.gd` 的 `_mind()` 叫）。赶路是平常的 3 倍快（`HURRY`），离桌子 150 像素以内照平常飞。守桌子的两趟不变。
- 新工具 `tools/cower_check.py`：摊主见飞碟来缩着，够不够偷一件。`tools/desk_watch.py` 加了巡街那一趟。
- 单独查过语法，没进游戏，没跑自测。

### 2026-12-25 · Claude（sand-touch）· 看包挤着挂、豆架会晃
- `coat.gd`：每片九格；摆不下时让被压的那件露得最多，抽 150 包十六件全满的，最少露三成七。
- `hang.gd` 加一种 `rooted`（扎根的，越高越软）；`dangle` 能带声音、能一直飘。数在 `data/hang.json`。
- `tools/lianggou_make.py`：`件.json` 里有的不再写进 `still`（豆架）。
- 编译过，没在游戏里看过。

### 2026-12-25 · Claude（octo-anim）· 主角的脚底和影子对上画出来的地
- `sun.gd`：身上带 `ground` 的（只有主角）脚下短影子一列一列照地铺（`_under()`），台阶上一级一段，板子到头就断；长影子的坡最多到 1。`air.gd` 的 `_her_floor()` 问 `look_hero.gd` 的 `land_y(x)`、`on_land()`。
- `look_hero.gd`：`_even()` 填平量出来的假坑假包；`_slope()` 让缩着的身子照一带的坡歪，帽子在台阶上不再裂开。新加 `shake_head()`（`coat.gd` 叫的）；删了 `carry_bowl()`、`hand_over()`。
- `tools/ground_make.py`：不再把板子底下的屋顶、平台上摆的罐子和铺盖当成地。`ground_new.json` 变了 31 条路，`ground.json` 没变。
- `hero.png` 第 12 排多了第 5、6 格（摇头），要重新导入。编译过，没在游戏里看过。


### 2026-12-25 · Claude（sand-police）· 被抓那一圈看得见了
- `drone.gd`：咬住抖两下，偷来的一件件掉出来、收进机身；没赃物就歪一下头；赶集路那只不扣也不抖。放开她以后钩着布包（`art/newlook/tether/布包.png`）送去桌子，700 像素以内飞到桌上放下，更远的飞出镜头算送到，再黑着灯回来。
- 几秒写在 `drone.gd` 的 `FIRST`（4.7 秒）、`AGAIN`（2.65 秒）；第几次看 `law.nabbed`，五只合着记，睡一觉清零，不进存档。`drone.json` 里 `retry.hover` 飞碟不再用。
- `law.gd`：`send()`、`landed()`、`lying()`，还在路上的东西算在桌上、但看不见也拿不着。包满了拿不下就停手。`law.wary` 换掉 `robbed_desk`，多停 0.7 秒只到睡觉。
- `data/drones.json` 西街加 `watch`：桌上有赃物时巡一趟街、守两趟桌子。空当用 `tools/desk_watch.py` 核。
- 单独查过语法，没进游戏，没跑自测。

### 2026-12-25 · Claude（sand-beings）· 滚叔往回拖、老瘪转身、咚伯躺着露出鼓槌
- `scripts/jar_cart.gd`：缸往东走时滚叔用 `pull`，往西还是 `push`。单独查过语法，没报错。
- `art/patrol/`：`sand_gunshu` 37 格、`sand_guanxie` 走路 8 格换了、`sand_junkman` 42 格（多了 `turn`，等 sand-lift 接）、`sand_drummer` 56 格（`look_bowl`、`sniff` 审过，名字写上了）；`art/newlook/noodle/空碗.png` 三格，每格 26×18，等 sand-lift 接。要导入。
- 没进游戏。

### 2026-12-25 · Claude（sand-air）· 睡醒进货，第三天换地方，第二天起每段 3 分钟
- `economy.gd` 的 `restock()`：睡醒把每个人的货和钱包补回 economy.json 的数，`once` 里的（水嘴把手、铜铃、弹簧）不补。
- `day.gd` 的 `_other()`：第三、五、七天立 day.json「隔天」的四个标记，人用 `if` / `unless` 认；傍晚茶馆减人在「隔天少人」，`crowd.gd` 自己看。
- 睡过以后每段 3 分钟，变天那一分钟另算；出过门再进客栈，一口气补到傍晚。
- 编译过；规矩用小脚本算过，没进游戏。

### 2026-12-25 · Claude（sand-touch）· 屋里吊着的会晃
- `hang.gd` 加一种 `dangle`：屋里的没有风，人走过才荡；没写 `house` 的是露天的，另外有风。手感在 `data/hang.json` 的「吊着」。
- `tools/moved.py` 的屋名单补全了，拆过的「室内」图才装得进来。
- 编译过，没装，没在游戏里看过。

### 2026-12-25 · Claude（sand-air）· 凉沟三家屋里的傍晚
- 灯晕打毛，火苗会晃（`tools/lianggou_dusk.py` 多认一种「火苗」），葱家桌腿提亮。源图在 `云/art/sand_town/凉沟/傍晚/`，还没装：要跑 lianggou_dusk.py、导入、check_blocks.py。没进游戏看过。

### 2026-12-25 · Claude（sand-air）· 屋里的灯，傍晚的门
- 34 盏看得见的灯（吊碗、铁笼、搁板、小碟），火傍晚一盏一盏点上：`云/tools/sand_town/街影/屋里的灯.py` 出图和 件.json，并把光的中心写回 `data/sun/taowa.json`「屋」的「晚灯」；`morning.gd` 从 `art/newlook/lamps/` 读（没装就跳过）。
- 集市十栋补上傍晚的灯，窗跟着亮。
- `sun_room.gdshader`：本来就亮的窗、帘子不再被灯乘成一片白；`sun_bake.py` 灯晕的边改毛；`sun.json` 傍晚「屋灯」调暖一点。
- 还差：灯的图要拷进 `art/newlook/lamps/`；车马店、大缸茶铺、罐子铺、敲鼓的家、茶馆要再烘一次。只在拼图里看过，着色器没编译，没进游戏。

### 2026-12-25 · Claude（sand-police）· 粮行街飞碟闭着眼飞
- `data/drones.json` 多一个键 `shut`：路上合眼没有灯，停在两头才睁。`hold` 里前 `warn` 秒是抖眼皮。只有粮行街那只用。
- `drone.gd`：`_wink()` 管灯亮几成，`_shut_lid()` 管眼皮，`_parked()` 是停稳几秒了。以后改飞碟的走法要连着 `tools/drone_drops.py` 一起改。
- 语法过了，没在游戏里跑过。

### 2026-12-25 · Claude（sand-things）· 音乐盒顺着渠漂过来，引她去渠尾；五个小图标
- 新脚本 `scripts/music_box.gd`（`flood.gd` 建，`law.gd` 接 E 和提示），数在 `data/flood.json` 的 `lure`：水窖后门开了以后，空罐子、趴着螃蟹的木板、音乐盒先后往西漂；浪把盒子带到最西那块石墩边，按 E 拿走。存档记 `box_stuck`、`box_got`。
- 图 `art/newlook/box/`、`art/items/` 的 music_box、medicine、noodles、ration、spring，都是 `../云/tools/sand_town/音乐盒.py` 出的；声音 `tools/box_sfx.py`（`box_*.wav`）。滚筒停的那一下，`box_sfx.py` 和 `music_box.gd` 的 `STOP` 要一样。
- 水渠 2370～2640 是断的，盒子改从 2336 冒出来，和做法页不同。
- 验证：三个脚本 `--check-only` 没报错；真脚本配假场景跑通四遍（三种浪的时间、没有浪）。没进游戏看过，没听过声音，没跑自测。给糖嫂那段还没做。

### 2026-12-25 · Claude（sand-lift）· 面端在手里了
- `noodle.gd` 接上 `look_hero.gd` 的 `carrying()`、`bowl_at()`、`bowl_tip()`、`wave_up()`：端、递、接、洒、端起来各放各的一段。吃空的碗搁在地上，走远了才收。
- `gang_bell.gd`：递铃也用同一套伸手的动作。
- `lift.gd`：手里端着面坐吊篮，站着不坐下。
- 晌午叫老瘪进棚，没有跑的图时，等他被前景或者主角挡住的那一下才淡掉，最多等 12 秒（`PEEK`）。
- 热面这条线：被抓时碗从手里弹出去、翻个儿、落地才碎才响（`noodle.gd` 的 `_smash()`、`_tumble()`、`_shatter()`；面还是当场就没）；咚伯脚边一直搁着空碗，她在近处时每敲三回他看一次，她端着面从楼下走过他探头闻（`_hint_at()`）；老瘪起跑先转身 0.1 秒，推门轻轻磕一声。
- 两个最薄的卡时机各加一层（`云/docs/砂岩星球/做法_最薄的两个.md`）：大秤的闸绳绕了三道，盘子空着、绳子耷拉的时候按住解，袋子落盘还没松手就被扯倒、绕回去一道（`big_scale.gd` 的 `ROPE`、`_untying()`）；大喝水的台阶上多一团水草，挨着石头的下一口就糊在网上，停下来 0.7 秒咳出来，跑早了连人一起喷回去（`drinker.gd` 的 `_wad`，数在 `drinker.json` 的 `wad`，改完跑 `tools/drinker_players.py`）。罐子摊卖空时顶罐子的空手回来（`pickings.gd`）。编译过，没进游戏。
- 端着热面拧水嘴：先把碗搁在背后那侧，拧完自己端起来（`noodle.gd` 的 `lay_by()`、`take_up()`，`big_scale.gd` 的 `_wresting()` 叫）。卖罐子的卖空、大喝水的还在，换一句「卖完了」（`stall_talk.json` 的 `empty_well`）。缸婆摇的铃颜色只归材质乘一遍，她在屋里就用屋里的材质（`gang_bell.gd`）。
- 摊子卖空：菜单里没有「偷」和「蹲下」（`stall_talk.gd` 的 `_list()`）；罐子摊地上的罐子淡掉、顶罐子的不再送来，布叠没了，菜桌和菜筐空了，进货以后都回来（`pickings.gd` 的 `sold_out()`）。大耳朵还在时，卖菜的换一句「卖完了」（`stall_talk.json` 的 `empty_ear`）。
- 陶罐能换热面（`noodle.json` 的 `swap`）；抬镜头看咚伯，招手和闻面合起来只有一回（存档 `seen_up`）。
- 水嘴没把手也能拧：手打滑，方头杆转半圈弹回来，滴一滴水；「差一个把手」删了，换成「拧拧看」（`big_scale.gd` 的 `_wresting()`、`_rod()`，手的动作在 `look_hero.gd` 的 `twisting()`）。有把手时先走到杆子左边站好，套上去再转。
- 三只滑子盯住她，热面的碗都不摔（`noodle.gd` 的 `_nabbed()`）。
- Q 整个去掉，机关只按 E。跟前有机关，E 先归机关；地上的东西站到机关够不着的地方再捡，放下时 `coat.gd` 的 `_handy()` 会挪到捡得着的地方。加新的「按 E」的东西，和机关隔开 30 格以上，隔不开就先问 `area.action_near()`。罐口偷听要闸板抬起来以后才行（`pipe_ear.gd`）；「叫他放绳」往西挪了 8 格。
- 吊篮空罐子翻过来、老瘪坐垫鼓起来有很轻的声音（`lift.json` 的「空罐子翻」「空罐子磕」，`junk_bell.gd` 的 `_puff()`）。
- 吊篮没水时：她一坠，空罐子在提梁里翻过来，罐口朝她，露出干底；陶管上有湿印，一颗水珠从崖洞口滑到管口再滴下去（`lift.gd` 的 `_tilting()`、`_soak()`，数在 `data/lift.json` 的 `dry`）。图是 `tools/lift_dry.py` 出的 `干.png`，凉沟的图重出以后要再跑一遍。
- 老瘪的棚：晌午他不在，梁上留空绳头，地上搁坐垫；他坐着垫子压扁，走了自己鼓回来（`junk_bell.gd`，图在 `tools/junk_make.py`）。
- 六样玩法改成看得见的：他弯腰时触手尖自己探出罐口勾一勾，「按住 E 摸他的包」变成罐子也出得来了（偷成过就不出）；缸婆没铃时数两遍敲一下缸，包里有铃从她身前过，她把手伸出来摊着；咚伯欠着鼓，她到楼底下他先举起槌子，头一回镜头抬上去看一眼；什么时候挥手都等她进了老瘪的棚再敲，最多等 90 秒（`patience`）；没见过咚伯不提自己吃面；删掉「要听鼓，在底下招招手」。
- 晌午的面搁在咚伯脚底往前 30，起身后放 `noodle_hot_bed` / `noodle_warm_bed`，图装上就用。
- 晌午叫鼓，老瘪不再淡掉：听见槌子磕，触角弹起来，抱着货从旧货堆跑到棚门口（每秒 90，约 5.9 秒），推门进去坐下，鼓才敲。她先在棚里等着的话，他跑过敞着的前墙时跟着墙不画，到门口再露出来。`door.gd` 的门多认一个 `guest`（别人推门），`junk_bell.gd` 等他坐下才认他。
- 端着面变身：变身照旧当场缩，碗自己落到脚边，越落越快（0.2 秒），着地晃两下；缩到一半弹回来就半空捞住。
- 查过：改到的脚本语法没报错。没进游戏。

### 2026-12-25 · Claude（sand-beings）· 滚叔、罐蟹、被钩的牛的图装进来
- 新的 `art/patrol/sand_gunshu/`、`art/patrol/sand_guanxie/`（没有 `_素`，光画在图里）、`art/newlook/tether/牛.png`、`牛.json`。要导入。
- `art/patrol/sand_drummer/` 加长到 46 格（喝面、嚼干粮、晌午起身和躺回去、凉了不接），`art/patrol/sand_junkman/` 加长到 41 格（run）。老格子没变，要导入。
- 没编译，没进游戏。

### 2026-12-25 · Claude（sand-police）· 罐蟹挪地方
- 罐蟹挪到 4409（`data/jar_show.json`，cue 跟着改 4101），不给前景布棚的杆子挡；旁边的麻袋和影子往东挪了 19 格（sand-build）。拴牛的桩子改到 4486（`data/tether.json`）。
- `jar_show.gd` 多一段 OX：灯离开罐子，等飞碟钩过牛、松开、飞走（`past` 80），罐子才冒眼睛；她没看见牛被钩就等下一趟。
- 语法过了，没在游戏里跑过。

### 2026-12-25 · Claude（sand-touch）· 看包
- 新文件 `coat.gd`：B 拉开大衣，左右挑，E 放在脚边，再按 E 捡回来。放下的记在 `memory.laid`，进存档。装不下时主角自己拉开看一眼、摇摇头（`economy.gd` 的 `full`）。「装不下」那句字不出了。「B 看包」只在头一回偷到东西以后出 8 秒。
- 手柄 Y 也是看包。这是全游戏头一个手柄键，走路、跳都还没配。
- `player.gd` 加 `hands`：左右键不走路，但不算过场，灯照样看见。以后要「站着做事、照样会被抓」的都用它，别用 `frozen`。
- `economy.gd` 加 `lay`、`lift_up`：放哪条就是哪条，偷来的捡回来还是偷来的。
- 编译过，没在游戏里跑过。

### 2026-12-25 · Claude（sand-build）· 装图第九趟：凉沟五件、远景补两层、飞碟的窝、瓦匠家的灶

- 凉沟补了葡萄、盆水光、卡住的盆、接水、滴水（`lianggou_make.py`，坐标读 `云/art/sand_town/凉沟/走一遍/位置.json`）。
- 远景多两层：「谷东」在河谷前面，「路东」在空气后面；凉沟亮缝、平顶山、沙影换新。
- 有几张是在原图上又加了几笔、另存一张的（远景五张、瓦匠家的「室内」）。没去盖 `云/` 的原图，对照表是 `tools/moved.py` 的 `LATER`，装图时自动用后头那张。
- 赶集路「掉在路上的麻袋」新样子里往东挪 19（`sand_new.json`），影子在 `jing_make.py` 里跟着挪：原来的地方让给罐蟹。
- 飞碟的窝在 `art/newlook/nest/`，瓦匠家灶里的火在 `art/newlook/morning/`。
- 崖上旧护墙、鼓楼崖脚的石头（`sand_yaopo` 的 cliff），土里的大石和两段旧墙（`sand_yaopo`、`sand_tu_zhong`、槐树下的 main）。
- `stream.gd` 的 `_faces()` 多问一句 `law.keep_clear()`：赶集路罐蟹那场戏演着的时候，前景让开（sand-police 要的）。
- 织毯架一格 0.18 秒，跟着木廊沉（sand-touch 改的 `hang.gd`）。集市查人桌跟前不站路人（`jishi_build.py`，「桥头」那段的 clear）。
- `tools/先不换/` 里有接水、滴水两张：`云/` 里是还没审的第 2 轮。
- 只做了静态检查。没导入、没编译、没进游戏看过。

### 2026-12-25 · Claude（sand-lift）· 铜铃给缸婆，阿瓢嘟囔，三处换话
- 新 `scripts/gang_bell.gd`：清了大耳朵，把铜铃给缸婆，换四串陶片，存档记 `gang_bell_given`。以后她每数完一遍摇一下，老瘪坐在旁边就竖触角听。
- `jar_line.gd`：阿瓢六句嘟囔，词在 `jar_line.json` 的 `mutter`；`mutter_again` = 同一句隔几秒才再说。
- `pipe_ear.gd`：`count_day`、`bell_day` 时换第一、三句，这两个标记等 `day.gd` 来记。
- `stall_talk.json` 加 `hello_wise`（偷过他以后的招呼）、`robbed_alone`（卖菜的边上没有鹅）。
- 菜窖那只手的图装好了，`cellar_hand.gd` 不用改。
- 查过：导入和语法没报错。没进游戏，没听声音。

### 2026-12-25 · Claude（octo-anim）· 主角端碗、挥手、拉开大衣、拉帽子睡觉；四个居民换成动物
- `look_hero.gd` 新加：`wave_up()`、`bowl_at()`（`noodle.gd` 叫的），底下是 `carrying(哪段, 秒)`；`show_coat(看哪边)`（2 = 摇头）、`coat_open()`、`coat_boxes()`（`coat.gd` 叫的，每片里子 24×26）；`asleep()`（客栈里团着睡）。
- `hero.png` 加了第 10～12 三行，旧的十行没变，要重新导入。
- `art/patrol/` 的 `sand_pacer`、`sand_porter`、`sand_dozer`、`sand_dunzi` 换成竹节虫、骆驼、猫头鹰、河狸。动作和格数没变，眼睛坐标跟着新图走。要重新导入。
- 编译 0 错，没进过游戏。

### 2026-12-25 · Claude（sand-lift）· 一碗热面能玩了；舀好的罐子挤紧
- 新 `scripts/noodle.gd`、`data/noodle.json`、`art/newlook/noodle/碗.png`：睡过一觉以后跟蒸姨要面，端到鼓楼给咚伯，他欠一回鼓。进度存在 `memory.noodle`。
- 热气是一层随时算的图，画在主角后面，算法和 `云/tools/sand_town/一碗热面.py` 一样，改一边要改另一边。
- 晌午叫他敲：`noodle.gd` 把咚伯换到鼓楼顶、老瘪换进棚里，`drum.gd` 的 `call_out(n)` 一下一下敲，`junk_bell.gd` 照旧踩 `beat`。人走远了用 `people.turn_over()` 换回来。
- `player.gd` 加 `brim`：手里端着东西，按 Shift 也跑不快。
- `jar_line.gd`：舀好的罐子往东最多到 `heap`，挤着放，不压大秤前头那位；席子多出来的卷起来。
- 缺图：主角端碗和挥手、老瘪抱货跑、咚伯起身、躺回去、不接。脚本里都留了名字，图到了自己用上。
- 查过：导入和语法没报错。没进游戏，没听声音。

### 2026-12-25 · Claude（sand-police）· 跟着大缸走连起来核；绳姨晌午的新动作
- `jar_cart.gd`：缸停稳了滚叔才咳，两声对着颈圈撑开的两下；赶鹅早 1.8 秒咳（原来 1.4），咳得完才歪；往回走改成倒着拖，人不换边；推的格子跟着缸走的远近。
- `drone.gd`：早上给桌上的动静闹醒的西街飞碟，到了桌边往东走一截再掉头看一回才走。
- `mud_bag.gd`、`world.json`：绳姨晌午坐着垫绳（`sit_bag`），没瓜干拍袋子摇头（`pat`），换完起身把绳子套上肩（`rise`）。
- `jar_show.json` 的罐蟹换成 `sand_guanxie`（图还没拷）；`law.keep_clear()` 给前景问：罐蟹正演着的那一块别挡，`stream.gd` 还要接一行。
- 鹅给吓着的叫声改名 `goose_fright.wav`，`goose_honk.wav` 归车棚顶那只鹅，已照 `tools/nook_sfx.py` 还原。
- 只做了编译检查。

### 2026-12-25 · Claude（sand-things）· 街上的罐子筐箱碰了会晃，吊着的人走过会荡
- 新脚本 `tools/touch_street.py`：街上本来就有的 205 件小物件（含桥底六个摊子上吊的）出歪着的几格，写 `data/maps/touch_街_*.json`、`art/newlook/touch/街/`，登记在 `sand_new.json` 的 `touch`（`worldmap.gd` 读）。位置不写死，照它现在摆的地方，挪了不用重跑；换了图要重跑。手感是 `data/touch.json` 里「街_」那 8 条。
- `touch_things.gd` 的 `Jar`：认 `follow`；`far` 是 0 的只出声，不惊动警察和大喝水的。
- `sway.gd` 加 `_feel()`：她走过碰到、或者落在头顶的梁上棚顶上，吊着的荡几下自己停。
- `tools/swing.py` 加六张：牌坊、竹架后、竹架墙、龙窑后、通铺后、晒场后。
- 还没做的单子在笔记夹 `打回/交活_还不会动的_第1轮.txt`。
- 验证：四个脚本 `--check-only` 没报错；真脚本配假场景跑过全部 205 件；中午、傍晚拼过图。没进游戏走过，没听过声音，没跑自测。

### 2026-12-25 · Claude（sand-touch）· 板子沉的时候带着跨块的大图
- `hang.gd`：`Deck` 认 `hold`，`hung()` 能按层名或图名找。编译过，没在游戏里看过。`集市/件.json` 要重拷才生效。

### 2026-12-25 · Claude（sand-police）· 大缸过石板缝颠一下；桌子、赶鹅、罐子三场对了一遍
- `jar_cart.gd`：轮子压过石板缝（`jar_cart.json` 的 `seams`，照街面图量的），缸和布棚颠一下，带轻的木头响（`cart_seam0～2.wav`）；推着走的时候咳，滚叔身子震两下。
- `jar_show.gd`：她扭头看 1.6 秒再转回来；半路给抓走、没看着，就等下一趟重演，不记存档。
- `law.gd`：区域重建以后再对一遍该来哪几只飞碟（傍晚托了拿章，西街那只会漏掉）；刚从桌上拿走就给抓了，不再响、不再数。
- `nest.gd`：清掉的飞碟没有窝。
- 只做了编译检查。

### 2026-12-25 · Claude（sand-touch）· 满姨托泥时不画苍蝇
- `pot_wheel.gd`：扶泥的时候满姨换一张去掉苍蝇的图，松手换回来。编译过，没在游戏里看过。

### 2026-12-25 · Claude（sand-build）· 装图第八趟：织毯架、暗渠的土和三处、菜窖、洞口那层水、没人用的图

- 新接上的：木廊底下的织毯架和织毯的人（`sand_ji.json`，由 `jishi_build.py` 出；原来那袋「木廊的麻袋」藏了）；暗渠头顶脚下的土八块；菜圃、圆印、陶槽和水；渔网、吊灯；取土坑前的矮石头（「沉石」）；菜窖亮着的墙洞、伸出来的手、换来的东西，五样小东西在 `art/items/`；早上的火和烟在 `art/newlook/morning/`；集市两头岸脚、竖井的土；暗渠下层三屏和水窖那束光。
- 跨块的大图可以写 `"unless": "<旗子>"`：旗子亮了就不画（`stream.gd`、`town_map.py`）。土坑洞口那层水用它，岔渠底的闸板抬开（`wet_wall`）就没了。
- 摊主可以写 `"look": 7` 指定用哪一号人（`crowd.gd`、`crowd_spots.py`）。
- 修了 `jishi_build.py`：重出地图会把赶集路的闸口挪到错的地方。它还会把 `data/world.json` 重排一遍，跑完要还原。
- 新工具：`tools/装图核对.py`（装完抽四十来屏跟原稿并排，错 4 格量一遍，傍晚也有，十秒左右）；`tools/没人用的图.py`（单子出在 `云/docs/砂岩星球/打磨/没人用的图.md`，只列不删）。
- 还没审过、云/ 里又已经换掉的图，把审过的那版放进 `tools/先不换/`，装图时先认它，说明在那个文件夹的 `说明.txt`。
- 只做了静态检查。没导入、没编译、没进游戏看过。

### 2026-12-25 · Claude（sand-air）· 窑坡和晾棚的早上，歪烟早上扳直

- 早上加两处：窑坡细管三根冒烟、棚顶渗一缕；瓦匠家墙上的管子冒烟、带栅栏的窗亮，进屋跟着前墙一起淡。图在 `../云/art/sand_town/街影/早上/`，还没装。
- 平时往右歪的七张烟，早上往回扳直一点、150 毫秒一格，不用新图。数在 `data/day.json`「早上的烟」，`scripts/morning.gd` 管，`tools/town_map.py` 拼图一样。
- 水窖东头那束光（sand-key 画的）登记了傍晚：`data/air_new.json`「漏」加一处。
- 瓦匠家屋里加一只小灶：灶身画进「室内」那张（整张换，还没装），火早上才有。
- 查过编译，看过拼图，没进过游戏。

### 2026-12-25 · Claude（sand-police）· 飞碟早上趴在窝里睡（代码，等图）
- 新的 `scripts/nest.gd`：窝、太阳爬上机身那层亮、草屑。图放 `art/newlook/nest/`，有 `件.json` 里写的那只才建窝；没有图，飞碟照旧巡逻。
- `drone.gd` 多一个状态 `SLEEP`：西街、东街、粮行街三只早上睡着，灯灭、不看人。机身在镜头里露全了才醒，手碰到桌上的东西也醒；每个早上只醒一次（`law.risen`，不进存档）。东街那只睁着眼等到滑子的拍子对上才起飞。
- 只做了编译检查。

### 2026-12-25 · Claude（sand-houses）· 没人叫你去的后三处接进来了
- `scripts/nook_town.gd`：桥墩里头（红门爬到罐子铺的近路）、烟囱里头的豆子、车棚顶的鹅。由 `nook.gd` 带上，`main.gd` 没动。
- `data/nooks.json` 的 `rooms` 换了写法：`floors` 几层、`ladders`、`gates` 几个出口，`house` 是外头那一头在哪栋屋里。
- 两件小物件进区域时拿掉：「墩台二的木箱」「车棚顶的筐」。
- 晌午她进了烟囱，槐树下的豆子就藏起来（`visible`），过了晌午照旧。
- 新图 14 张、`goose_honk.wav`、`basket_rub.wav` 还没导入；没导之前这三处不出现。
- 往 `town` 里直接加节点，先写好 `order` 号，加完按号挪位置，不然房子图排不了、每个入口都报错；`--check-only` 查不出来。罐子铺的活板就栽在这儿，已改。
- 只做了编译检查和拼图，没进游戏看。

### 2026-12-25 · Claude（sand-police）· 看懂能躲：赶集路的罐蟹（代码，等图）
- 新的 `scripts/jar_show.gd`、`data/jar_show.json`：赶集路口立着一只罐子，飞碟的灯扫过不理，灯走了它长脚走掉。只演一回，存档 `saw_jar`。`sand_crowd_11` 有了 `jar`、`out`、`in` 三个动作才建。
- `drone.cue()`：把飞碟的一趟拨到某个时刻正好到某处，镜头外头才拨。
- `tools/cart_sfx.py`：滚叔的咳、鹅叫。
- 罐蟹走过去有碎脚步（`tools/crab_sfx.py` → `crab_walk.wav`）；它从她身后走到另一边，她站着的话脸转过去一次。
- 只做了编译检查。

### 2026-12-25 · Claude（octo-anim）· 蹲着拽、被浪卷走、低头时帽子在最前头
- 蹲着拽：`look_hero.gd` 的 `hauling(at, pull, high)` 传了头顶高度（低于 46）就蹲着拽，蹲稳以后高 36；在矮的地方走路每帧叫 `ducking(high)`。图在 `hero.png` 第 8 行 10～14、第 9 行 10～13。
- 被浪卷走：`look.washed("roll" / "hop" / "lie" / "up")`，`ride.png` 多了 29 格，原来 359 格没变。
- 低头进门那套的第 2～5 格重画：帽子压在最前头，背和袖子不再盖住它。改了 `hero.png`，要重新导入。
- 编译 0 错。没进过游戏，动图是照代码推算的。

### 2026-12-25 · Claude（sand-air）· 第一天每段最少待 4 分钟

- 没睡过的时候，清得再快，天也是一段一段走，每段最少待 4 分钟（`data/day.json` 的「最少几分钟」），没到先欠着。三台都清了、她走进赶集客栈，4 秒内补到傍晚（「补到傍晚」）；天正变到一半也接着补。
- 存档现在一直记着走到第几段（`day`），以前睡过才记。老存档没记过，照清了几台算。这一段待了多久不存，读档从头数。
- 改了 `scripts/day.gd`、`scripts/main.gd` 存读档那几行。查过编译，规矩另外写小脚本算过五种走法，没进过游戏。

### 2026-12-25 · Claude（sand-police）· 大缸接图、赶鹅早歪半秒、睡过一觉才开始
- 赶鹅：灯到以前 1.4 秒咳、0.8 秒歪，歪 2.7 秒；停下来时来不及咳就等下一趟。站着不动次次被抓，往前挪次次过（`大缸_走一趟.py`）。
- 小职员要在客栈睡过一觉才开口（`--jarcart` 试手感的时候不管）。
- 绳扣横过整张桌子，章放桌子右头，解开以后飞进包里。
- 只做了编译检查。

### 2026-12-25 · Claude（sand-air）· 进客栈会报错的一行

- `scripts/inn_bed.gd` 读屋里的颜色，把 Vector3 当成数组接，一进客栈就会报错，只查编译看不出来（sand-touch 发现的）。改成 Vector3。别的脚本读 `air.now` 的地方查过，没有同样的。
- 飞碟早上睡觉改成三只（西街、东街、粮行街），赶集路那只不睡；窝三个样子（压扁的、好的、歪着塌了一块的），图在 `云/art/sand_town/街影/飞碟的窝/`，sand-police 来接。

### 2026-12-25 · Claude（sand-things）· 涨水着色器修好、头一次看浪自己站住；傍晚收摊三样；带布棚的大缸（没进游戏看过）
- `flood.gdshader`：`E`、`PI`、`TAU` 是 Godot 自带的常数，不能当变量名，已改。`flood.gd`：去掉看不见的墙，她走到 x 1640 自己站住看一回浪，数在 `flood.json` 的 `first`；看过记 `canal_seen`，进存档；被卷着的四段都用 `look.washed`。
- `sand_new.json`：面铺桌凳、缸婆两口缸、晒场的坯，傍晚各换一张 `_收`。
- `art/newlook/cart/`、`art/items/stamp.png`：给 `jar_cart.gd`，等滚叔的图齐了才会建。

### 2026-12-25 · Claude（sand-lift）· 老瘪的铃松了几道会记住
- `junk_bell.gd`：松到第几道存进 `memory.bell_knots`，跟包一起存，换图、读档回来接着松。拿到手，或者他听见两声把铃摘下来，才清掉。
- 查过：两个脚本语法没报错。没进游戏。

### 2026-12-25 · Claude（sand-police）· 粗绳的数、叶帘挪 3 格、桌子边上的飞碟
- `data/slider.json` 的 `vine.rope` 换成 `沟口_12_粗绳`（照抄 `绳单走.json`）。换那张图要重量。
- `leaf_hide.gd`：躲好以后能挪的从 4 像素改成 3。缝收窄以后重量过，到 4 四张都有切掉一只眼的时候。
- 扣东西的桌子：灯照着的时候手还在桌上，和走动一样，0.35 秒就看见（`law.hand_out()`）；解绳扣那阵子不算。
- 拿铜铃：背着桌子飞的飞碟停一下，掉头飞过来（`drone.turn_back()`）。跟滑子一个钟的、守桌子那阵子的只回头看。
- 只做了编译检查。

### 2026-12-25 · Claude（sand-lift）· 吊篮四种声音、铜珠子、罐口、漏的那只罐子
- 吊篮加了跳进筐、绳子吱呀、撞筐帮、拉草帘四种声音（`tools/lift_sfx.py`）。公共函数挪到 `tools/sfx_kit.py`，热面的放碗、喝面在 `tools/noodle_sfx.py`。
- 小耳朵吐的东西从 `blue_stone` 换成新物品 `copper_bead`；`blue_stone` 只剩鸽子窝那一颗。
- `pipe_ear.gd` 听罐口的右边收到 3862，不和闸板抢 E。
- 排队的罐子改成五只不一样的，3 号漏水。不开游戏看动图：`tools/jar_line_look.py`。
- 一碗热面只做了碗、热气和临时动图（`云/tools/sand_town/一碗热面.py`），玩法没写。
- 查过：导入没报错，改到的脚本语法没报错。没进游戏，没听声音。

### 2026-12-25 · Claude（sand-touch）· 拉坯写进游戏，湿印子闸板补三样
- 满姨铺子里站到转盘左边，触手自己搭上去，按 E 开始，左右两个键扶泥，从头到尾不出字，歪的也收。中途走开，泥留在盘上慢慢停，回来接着扶。开局一只，每清一台大机器再加一只；做完给一只现成的陶罐，能跟阿瓢换把手。她拉的那只存进 `memory.pots`，过一段天在顶姐头上、缸婆跟前看得见，歪的顶姐会端下来看两秒。新的 `pot_wheel.gd`、`my_pots.gd`、`clay.gd`、`clay.gdshader`、`tools/clay_sfx.py`、`art/newlook/clay/转盘.png`；`main.gd` 加两行、KEPT 加 `pots`、`hint_text()` 加一行。`touch.gd` 去掉变身时前一次扬土（octo-anim 要的，墩那一下自己有土）。
- 湿印子闸板：涌水退了留两摊水；梯子踹一脚再一格一格掉下来；敲三下湿的，她歪头听墙里的水声（`wall_water.wav`）。
- 只编译过，没在游戏里跑过，`clay.gdshader` 也没编译过。

### 2026-12-25 · Claude（sand-police）· 跟着大缸走（代码，等图）
- 新的 `scripts/jar_cart.gd`、`data/jar_cart.json`：小职员托她拿章，滚叔推缸，棚子的影子挡灯，鹅挡道。图没齐不建；`--jarcart` 用现成的图顶着试手感。
- `drones.json` 可以写 `while`：办某件事的那阵子改飞哪一段，出了镜头才换（`law.gd` 的 `_errands`、`drone.gd` 的 `reroute`）。
- 集市的桌子那阵子拴着绳扣，按住 4.5 秒一次全拿走（`law.gd` 的 `_tied`）。
- `economy.stamp_all()`：小职员把她包里能盖的全盖一回。
- 存档：`clerk_asked`、`clerk_stamp`、`clerk_done`。
- 图在 `art/newlook/cart/`（大缸、绳扣）和 `art/items/stamp.png`；`大缸.json` 可以再写「平」（到平地换哪两列）、「轮」（配 `轮.png`，走多远转多少）。滚叔的图没到就不建。
- 改了数要重跑 `../云/docs/砂岩星球/打通路/` 的 `大缸_核.py` 和 `大缸_走一趟.py`。只做了编译检查。

### 2026-12-25 · Claude（sand-build）· 装图第七趟（三）：暗渠三处、头顶的土、叶帘的图放回
- 装进去：暗渠的菜圃、圆印、陶槽和它的三张水（`jing_make.py` 的 `grown("三处")`），暗渠头顶和两层中间的土，渔网和吊灯的新位置，石拱拿掉。
- 葡萄桥四张叶帘的 32 张图放回 `art/newlook/lianggou/叶帘/`：原来每跑一次 `lianggou_make.py` 就被它当没用的删掉。现在它只清自己写过的文件夹。
- 还没审的拦在 `tools/先不换/`：`凉沟/沟底/5_崖身`，`逆光/集市/sand_ji_x1、x2、x4` 的 main。`jishi_art.py` 查坡背土过没过期时，拦着的不算。
- 新工具 `tools/装图核对.py`：刚装的和原稿并排，再错位去量。这回 24 屏（傍晚 4 屏）都是一格不差。
- check_blocks、fade_check、moved 都没有问题。没编译，没导入，没进游戏看。

### 2026-12-25 · Claude（sand-far）· 暗渠渔网、吊灯再换一次位置

- `tools/jing_make.py` 的 MOVE 按 sand-key 定的坐标改：渔网 2110（ref 1900）、吊灯 871（ref 780）。露出大陶管和旧渡槽的三个拱。要重跑一次 jing_make 才进游戏。
- 只查了脚本语法，没开 Godot，没自测。

### 2026-12-25 · Claude（sand-air）· 早上才生的灶火、刚起的直烟柱

- 早上才有，出了镜头才来才走：槐树后头那栋两根细管子冒直烟、两扇窗亮；崖里两只白灶窝生火冒烟；大坑二坑在通铺门口烙饼那堆火。脚本 `scripts/morning.gd`。
- 图和坐标在 `云/art/sand_town/街影/早上/`（`件.json` 一行一件，`云/tools/sand_town/街影/早上.py` 出的），还没拷进来，没有图的时候什么都不画。大坑二坑早上挪地方，要跟着改 `早上.py`。
- `tools/town_map.py --时段 morning` 会画这些。
- 早上贴地的薄雾试过，批了不做，游戏里没有。
- 查过 morning、main 两个脚本能编译。没进过游戏。

### 2026-12-25 · Claude（sand-things）· 渠尾涨水：大喝水的每吼一口，一道浪漫过渠边的路（没编译、没进游戏看）
- `scripts/flood.gd`（`law.gd` 建，图没导入就不建）、`scripts/flood.gdshader`（水）、`data/flood.json`（数）、`art/newlook/flood/`（石墩、螃蟹、两张水纹）、`tools/flood_sfx.py`（`audio/sfx/flood_*.wav`）。
- 四块石墩是 `flood.gd` 开场时登记进 `area.floor_paths` 的平台路，不在 `walk.json` 里。改石墩位置要改 `data/flood.json`，再用 `../云/docs/砂岩星球/打通路/涨水_核.py` 重算。
- 被卷着的样子等 `look_hero.gd` 的 `washed("roll" / "lie" / "up")`，没有时用现成的姿势。

### 2026-12-25 · Claude（sand-houses）· 没人叫你去的三处接进来了
- `scripts/nook.gd`、`data/nooks.json`：石缝鸽子窝、东崖风筝、大树后头。图在 `art/newlook/nooks/`，原图在 `../云/art/sand_town/沙漠房子/待审/没人叫你去/`，改了要重拷。
- 里头的小间是运行时摆在地图底下空处的一张 480×270 图，加进 `area.book.rooms` 和 `gates`，进出走 `main.travel` 和 `mouth.gd`。要再加一间，在 `nooks.json` 的 `rooms` 里写一条。
- 蓝石头 `blue_stone` 拿走没换亮的进去，三只鸽子在凉沟里一路跟着叫。铜铃故意不收。
- 做过的事记在 `memory.opened`，名字都以 `nook_` 开头。
- 鸽子的声音是 `tools/nook_sfx.py` 合成的，两个 wav 还没导入。
- 只做了编译检查和拼图，没进游戏看。

### 2026-12-25 · Claude（sand-lift）· 排队的罐子、菜窖的手、小耳朵清掉也能拔
- 排队的罐子：`scripts/jar_line.gd`，数在 `data/jar_line.json`，罐子的图由 `tools/jar_line_make.py` 出。变成罐子排在水铺门口的草席上，轮到她、阿瓢弯腰时按住 E 摸把手。阿瓢 = `art/patrol/sand_apiao`，人写在 world.json，源头在 `jishi_build.py`。
- 水铺菜单去掉「偷」（`stall_talk.gd`），买和拿罐子换照旧。
- 菜窖的手：`scripts/cellar_hand.gd`，新物品五样，进度存 `memory.hand_gave`。图没装进 `art/newlook/cellar/` 之前它自己不建。
- `ears.gd`：大喝水的清掉以后，小耳朵肚里的东西照样能拔。
- 查过：改到的脚本语法都没报错。没进游戏，没跑自测，没听声音。

### 2026-12-25 · Claude（sand-police）· 赶集路飞碟装上了
- 图在 `art/newlook/tether/`，从这一版起活板真的拦路，清了飞碟才通。原图在 `../云/art/sand_town/拴飞碟/`，改了要重拷。杆的位置听 `tether.json` 的 `pole`，不听 件.json 的注。
- 跳起来碰立着的板子（`tether.gd` 的 `_bump_board`）：板子晃、缆绳颤（`_hum`），飞碟回头看（`drone.gd` 的 `look_back`，只动眼睛）。
- 落平后缆绳一直轻轻晃（`_breeze`）；扬土比换残骸早 0.08 秒（`_puff`）。
- 桥底下自动弯腰（`_stoop`），拽用 `look_hero.gd` 蹲着的那套；手摸到绳头（`HAND`）才扯得动。
- 路人排队：`crowd.gd` 自己看 `_open`，这边不用叫它。
- 只做了编译检查，图还没导入过，没进游戏看。

### 2026-12-25 · Claude（sand-build）· 装图第七趟（二）：葡萄桥粗绳、前景改数、桥头第一个人
- 葡萄桥那根粗绳自己成了一层（`沟口_12_粗绳`，横速 1，跟地面走），从近处的前景里拿出来了。`data/slider.json` 的 `vine.rope` 要一起换成 `绳单走.json` 的 `rope`（sand-police），不换滑子会骑在空气上。
- 吊板抬了 20，石锚还原到 [9192, 772]，照 `会动.json`。
- `crowd.gd`：活板一落平，排头那个 0.2 秒就迈步，快一倍走到残骸跟前（`sand_ji.json` 的 `gate.first`，镇 4800）回头看 2.2 秒，再照平常的快慢走。5.5～8.6 秒走到。后面的照旧。
- 核对：十四屏，刚装的和原稿并排，在 `云/docs/砂岩星球/打磨/装图核对/`。原稿只用原画师自己写的坐标拼，再上下左右各错 4 格去量，十四屏都是不错位的时候最像。
- check_blocks、fade_check、moved 都没有问题。没编译，没导入，没进游戏看。

### 2026-12-25 · Claude（sand-build）· 装图第七趟（一）：后墙、倒影、甩绳
- 装进去：地窖、土洞、土坑、槐树下的后墙，暗渠八块的后墙和水里的倒影，岔渠底少一只罐口，凉沟傍晚三行颜色，光影重烘。`tools/先不换/` 空了。
- 棚杆、线轴的位置照 `会动.json` 往下沉了 28 和 84 格。
- 老吊桥打结：`opens.gd` 的 `_tie_on` 挪进 `_physics_process`，每个物理帧叫 `look.tossing(t, sec)`；绳子从 `look.toss_tip()` 画起，0.42 秒飞出去、0.7 秒搭上；0.95、1.4 秒两下拽到底各响一声。绳子浅色那段调暗，在浅色天上不再像虚线。
- 赶集路桥西头排队的往东收了收，一共不过六个（`sand_ji.json` 的 `gate.a`，源头在 `jishi_build.py`）。
- 查过：check_blocks 没有问题（最多 207 MB），fade_check 4771 处都没有停在半透明上。没编译，没导入，没进游戏看。

### 2026-12-25 · Claude（sand-police）· 活板接图、查人桌、偷来的布
- 赶集路飞碟（`tether.gd`、`drone.gd`）：机身最多歪到 20 度（`heel`、`steep`，图是 `机身_斜`、`眼皮_斜`）；扬土用图；栽下来时布包掉回桥上，绳子还连着；牛的图可以晚到。图还在 `云/art/sand_town/拴飞碟/`，过审后拷进 `art/newlook/tether/` 才会建。
- 查人桌（`law.gd` 的 `_desk`、`_mind`）：按住 E 够着拿，0.55 秒一件。看桌子的是飞碟（`drone.gd` 的 `guard`、`_look_over`）：少了一件，下一趟停在桌子上头数 1.8 秒；拿过一回（存档 `robbed_desk`）每趟多停 0.7 秒。桌子的新颜色是 `art/newlook/desk.png`，`tools/desk_iron.py` 出。新画面里没有警察，别再照警察写。
- 偷来的布（`law.frisk`，`economy.seize` 的 only）：被抓时只扣这一块布，别的偷来的留着。买来的布不算。
- 尺叔被偷了先抖开量一遍；脆哥赖鹅，鹅叫回去（`pickings.json` 的 `blame`）。
- 只做了编译检查。`law_selftest.gd` 两处拿桌上东西的改成按住，没跑。

### 2026-12-25 · Claude（octo-anim）· 变身第 2 轮：倒着退、墩一下、贴着坡
- 半路（0.42～0.6 秒）被看见：`look_hero.gd` 的 `_undo` 记住变到哪，倒着退回一团再站起来，还是 0.25 秒弹开。
- 变完墩一下：`hero_morph.gd` 的 `bump()` 出三张（矮两格、口沿右、口沿左），一张 0.07 秒；两边脚底发 `touched` 的 "land" 扬土。有人看着就不晃。
- 贴坡：`_land_at()` 是真的坡（封在 24 格，原来 7 格），`aim_of()` 定每一列放多低：高的站直、埋掉不超过四成半，宽矮的顺坡躺。帽子跟着 `tilt()` 歪不过 7 格。
- 圆顶的（土包、倒扣的船）没有口，帽子整顶陷进去（`sunk()`）。
- 只做了编译检查，没进游戏看。

### 2026-12-25 · Claude（sand-air）· 天走起来：先变光再换人，四段各有各的光，客栈睡一觉
- 总开关是 `data/day.json` 的「走」，**现在是 true，天会走**。改成 false 就一直是晌午，和以前一样。
- 规矩照 `../云/docs/砂岩星球/时辰表.md`：开头早上，清几台大机器就是第几段。`scripts/day.gd` 分两步：光先走 60 秒（`day.sky`，用 `main.light_part()` 问），走完才换 `main.part`，人、摊子、飞碟离镜头两屏以外或她刚换了地方才换班。
- 四段的颜色在 `day.json` 的「光」；没写的数照「几成」在晌午和傍晚中间。太阳高低（日低）和天色（天）现在是单独的数，不再跟「夜」绑在一起。
- 三台清完、到了傍晚，去客栈二楼铺盖边按 E 睡一觉（`scripts/inn_bed.gd`，窗里先暗、出星星再黑屏），醒来早上，以后 6 分钟走一段，到傍晚停住。大个和瞌叔（patrols）也跟着换班。存档多了 `slept`、`day`。
- `tools/town_map.py --时段 morning/afternoon` 拼出来就是这两段的颜色。
- 九个脚本单独查过编译，没进游戏，没自测，没提交。

### 2026-12-25 · Claude（sand-touch）· 坑壁上的湿印子和岔渠底的闸板（第 7 处）能打通了（没自测、没导入）

- `scripts/wet_gate.gd`（新，`law.gd` 建）、`data/wet_gate.json`、`art/newlook/wet_gate.png`：岔渠底按住抬闸板，1.5 秒，没到头松手就滑下来；到头卡住，水涌一股、退掉，干沟慢慢来水，记 `wet_wall`。土坑那头敲湿墙渗水珠、敲干墙掉灰；头一回从洞里钻出来，梯子放下去，记 `wet_ladder`。
- `data/doors.json` 的 mouths 加一对洞口；`sand_locks.json` 和 `locks_make.py` 的那条路口从「洞口台东」挪到「坑壁梯顶」。`world.json` 加两个词：抬、敲。
- 图还没导入时这一处当没有，不影响别的。

### 2026-12-25 · Claude（sand-build）· 装图第六趟：暗渠两批、第四轮前景、桥头排队、几处漏洞
- 暗渠（`jing_make.py` 的 `grown`，读 `云/…/暗渠整段/待审`）：坑、陶管、拱、棚、滴水、后门、火苗、陶片坡、护墙。后门的灯写进 `data/sun/taowa.json`。
- 第四轮前景（`jing_make.py` 的 `fourth`，数照抄 `会动.json`）：泥燕窝和燕子、染线、量水石柱、鱼篓、石锚、棚杆、线轴、芦苇、吊板（傍晚那层也跟着晃）、锔钉。鼓楼顶回头看得见的远镇也接了，三股窑烟会飘。吊板、线轴、棚杆还要再让一点，改好 `会动.json` 重跑一次 `jing_make.py` 就行。
- 葡萄桥的粗绳：`lianggou_make.py`、`lianggou.gd`、`lianggou_look.py` 先认得它了，图还没拷。
- 染线让她走过去会摆：`stream.gd` 的 `_shove`。
- 赶集路的活板立着时，路人在桥西头排队，落了板一个个从桥面过去，头三个回头看残骸。数在 `sand_ji.json` 的 `gate`（`jishi_build.py` 出），走法在 `crowd.gd` 的 `_watch_gate`、`leave`；`crowd_spots.py` 跟着改了，拼图加 `--活板` 能看。它自己去问 `tether.gd`，图没齐就照平常。
- 葱爷没绳结时摇头、指对岸（`top_bridge` 重出）。他说话和绳结的位置原来没换成世界坐标，改了（`opens.gd`）。
- 漏洞：从凉沟梯子上往左跳会掉进集市、绕过大秤，立了一道看不见的墙挡住（`sand_new.json` 的 `walls`，`worldmap.gd`、`area.gd` 读）；土坑西边的石阶改成坡；坑壁梯锁住，记 `wet_ladder`。
- 水窖井盖四条缝漏光；老吊桥没放下时，西头挂着两三块旧板。
- 审过的凉沟四张、镇上地底的土六张都放行了。`tools/先不换/` 里剩什么看里头的说明。
- 还是旧图的：地窖那一带的崖面、暗渠的水面倒影，等 `拆陶瓦镇.py`、`拆暗渠.py` 重跑。
- 都没编译，没进游戏看。

### 2026-12-25 · Claude（sand-far）· 会晃的前景接上大风（没导入、没自测、没提交）
- `sway.gd`：一件里的每块可以写 `gust`（大风多动几成）、`period`（自己的快慢）、`kick`（她跑过带一下，挪几格），`blow` 多一个 `shove`。不写就和原来一样。`tools/swing.py` 是同一套算法，两边要一起动。
- `jing_make.py`：`SWUNG` 读 `云/art/sand_town/前景/重画/会晃/会晃.json`，图别手改，重跑 `会晃.py`。`MOVE` 加了破盆、渔网、吊灯，`HOLD` 放进石拱。

### 2026-12-25 · Claude（sand-police）· 五只飞碟半路被打断的情况读了一遍
- `drone.gd`：进了屋灯就照不到（`_covered` 先问 `town.indoors`）。原来在车马店、糖铺、布庄、客栈、粮行里，隔着屋顶也会被钩走。正钩着牛的时候来抓她，钩子先收回去。
- `tether.gd`：没拴绳就拽、趁它提着布包走开，布包会永远不落地，赶集路再也打不通，修了。她走远了不响、镜头不震；桥一颤，布包、桩子、站在桥上的她一起颠；板子落在她头上会把她弹开。
- 她在灯跟前躲进门，灯停在门口两秒往里张望（`_peep_in`）再走；她在屋里、它又没在张望的时候不压着她（`_lost_her`）。不然客栈里 `day.gd` 的 `_quiet()` 永远不成立，睡不了。
- 睡觉画面全黑时 `law.gd` 叫每只 `overnight()`：半截的收掉，东街那只放到刚从客栈门口往西走开，斜绳滑子一起拨。
- 赶集路活板不再看 `ji_scale_gone`：先清了大秤再读档，板子照样立着。
- 只读代码推的，查过语法，没进游戏试。

### 2026-12-25 · Claude（octo-anim）· 变身去掉硬跳，推缸换成手掌
- 变身：触手先盘好，帽子最后扣（`look_hero.gd` 的 `LEAD`，传给 `hero_body.gd` 的 `curl(k, lead)`）；触手尖跟着缩的进度收和长（`curl_tip`），不再一帧没掉；缩的 14 格之间按 `SINK` 补上中间的高低；变回来站过头 3 格再落稳。总时长没动。
- `hero_morph.gd`：窄口的东西，帽子提前慢慢捏窄。
- 推缸：两只手掌竖着贴在缸上（`hero.png` 第十排，要重新导入）。
- 坐吊篮、坐盆里用同一套 `curl`，高低也补了中间格，没单独看。只做了编译检查，没进游戏看。

### 2026-12-25 · Claude（sand-police）· 晌午能拿瓜干跟绳姨换泥袋
- `mud_bag.gd`：`on_mud` 的那个能换了（`_hand`、`_giving`：接过去、咬一口、挪两下、起身转身、抽袋子、走回架子边）。没有瓜干拍两下、摇头、说一句。偷的那条路没动。
- 袋子已经没了的，她晌午不再悬空坐着，直接站在架子边拽绳（`_to_work`）。
- `drinker.gd` 的 `_draw_hers` 不再给晌午单算位置，都问 `mud_bag.gd` 的 `at()`、`col()`。`world.json` 加 `ask_mud`、`rope_sit` 三语。
- 查过语法，没进游戏看。

### 2026-12-25 · Claude（sand-lift）· 吊篮有声音了；下午也敲鼓、老瘪下午回棚；小渠接糖
- `tools/lift_sfx.py`（新）合成八个 `audio/sfx/lift_*.wav`：绳子吱、轮子咬住、到头一顿、刹车、滴水，循环的有轮子、放水、灌水。哪一刻放、多响在 `data/lift.json` 的 `sounds`。陶铃用现成的 `clay_bell.wav`。新 wav 要导入一次，没导入就没声，不报错。
- `lift.gd` 的喇叭挂在 `main` 上，换地图时淡出。水和轮子的声音按绳放了多长变远。`lift_sim.py` 跟着改了。
- `world.json`：敲鼓的早上、下午、傍晚都敲；老瘪晌午在外头，下午、傍晚在棚里，铃这两段都能偷。敲鼓的站位改成手写的，`jishi_build.py` 重跑不冲掉。
- `kid_candy.gd`：小渠坐着接糖的 `sit_candy` 有图了自己用，还没画。
- 只查过语法，没试玩，没人听过。

### 2026-12-25 · Claude（sand-touch）· 车马店小门里的光（没自测）

- `art/newlook/areas/sand_zhenxi/houses/che/前墙.png`：只换了小拱门里头那一块，出图脚本是 `云/tools/sand_town/门/路口画.py`。要重新导入。

### 2026-12-25 · Claude（octo-anim）· 变身接顺了，推缸的手错开
- 变身总时长没动（变过去 1.1 秒、变回来 0.5 秒，0.6 秒前被看见照样弹回来）。缩好以后不再干等：`look_hero.gd` 的 `SOFT`（0.42 秒）起就开始变，后台没算完就晚一点，最晚到 `CURL`。`_fold()` 管缩的快慢，变回来一口气站起来。
- `hero_morph.gd`：帽子按东西的口有多宽来坐，窄口的罐子不再悬空；沉下去时捏到口那么窄；比东西高的身子先收到口那么宽。
- 推缸：两只手套上下错开（`hero.png` 第十排，要重新导入），满缸时近处的触手跟着压低，不盖住手。
- 只做了编译检查，没进游戏看。

### 2026-12-25 · Claude（sand-touch）· 三件能变的接口两行（没自测）

- `touch.gd`：单子里写了 `"dust": false` 的（集市石板街、赶集路木桥），跑、跳、落地都不扬土。`touch_things.gd`：件上的 `turns_to` 传给 `town.gd`，她变出来用单画的那套。`sand.json` 登记由 sand-build 加。

### 2026-12-25 · Claude（sand-beings）· 六个新路人、盖盖自己的图、大个挠头；墨哥和老瘪

- `art/patrol/`：路人 11 12 13 16 17 18 换了新模样；`crowd.gd` 的 `KIN` 换成新的，只剩 01 和 15 算一样（`tools/crowd_spots.py` 同步）。
- 新图 `sand_gaigai`（盖盖，55 格，`pluck` 2），`world.json` 里他的 `who` 改成它，`jishi_build.py` 的 `OWN` 也加了。路人 14 没动。
- `world.json`：檐哥 358 → 318，原来半截身子悬在草棚外头。
- 墨哥、老瘪换成豪猪、蜣螂；大个多了 `scratch`。
- `art/patrol/` 又换了八份图，动作名和原来的格号没变：`sand_niu`（连 `newlook/stable_door.png`）、`sand_canalkid`（多了 `sit_candy`）、`sand_drummer`、`sand_cowman`、`sand_jarkeeper`、`sand_pickpocket`、`sand_teller`，新的 `sand_apiao`（带 `把手.png`，json 有 `handle`、`mouth`）。`world.json`：小渠晌午 894 → 900，哞叔早和晌午 370 → 380，鞭叔晌午 1420 → 1374；赶集路（`sand_huaishu`）四行牛换成 `sand_niu_duanjiao`（新图）。绳姨多了 `sit_bag`、`pat`、`rise`，`mud_bag.gd` 还没接。新添的 `_素.png` 要导入一次。
- 檐哥换成树懒、郎中换成啄木鸟；糖嫂多了 `look` `look_back` `bar` `count`，葱爷多了 `refuse` `peek`（`locks_make.py` 要重跑）；`art/newlook/candy/糖把子_横.png` 换了。
- 图要让 Godot 导入一次。`crowd.gd` 查过语法，没编译整个游戏，没自测。

### 2026-12-25 · Claude（sand-touch）· 车马店的小门有牛顶着，窗外傍晚跟着变色（代码和图在 be14d35f 里，没自测）

- 第 4 处路：`scripts/stable_door.gd` + `data/stable_door.json`，`law.gd` 建、`law.shut()` 问。镇上推不动，牛尾巴从门缝扫出来；暗渠那头拔草喂牛，牛起身，门开，旗子 `stable_door`。图没导入时不挡路。
- 图由 `云/tools/sand_town/门/车马店后门.py --装` 出，别手改 `art/newlook/stable_door.*`；`车马店后门_看.py` 用同一份数拼图和动图。
- `sun_room.gdshader` 多一个 `mul_sky`：屋里画着的窗外、地上晒着的亮处，傍晚乘外面的颜色，灯底下的不算。中午不变。
- `door.gd` 的 `AIRY`：坯棚大半是空的，外面暗几成手动压成平方。`让开.py` 里有同一个数，要改两边一起改。
- `--check-only` 四个脚本过，着色器编译过；按键、存档、走进走出没在游戏里试过。

### 2026-12-25 · Claude（sand-lift）· 大个数错了挠头；顶姐不挡糖缸
- `patrol.gd`：数出五口（多了你变的那口）愣 0.7 秒，再挠头 1.4 秒，才从头数。粮袋少一包时也用同一套，图已经装上了。
- 顶姐从 148 走到 166～188，放罐子的地方跟着挪（`data/pickings.json` 的 porter），每趟路短了，歇得久一点，间隔差不多。`tools/jishi_build.py` 一起改了，重跑不会退回去。
- 糖缸到罐子摊那一截，路人不在那儿站着（`sand_ji.json` 西半条街的 `clear`），走过去可以。
- 只查过语法，没试玩。

### 2026-12-25 · Claude（sand-air）· 地底下照得到天的地方，傍晚都跟着变

- `data/air_new.json` 的「井筒」：「框」是暗渠的井筒，「地面」是暗渠的地面，「漏」是水窖、菜窖、旧土洞里井口漏进来的光（中间、横竖半径），「露天」是干沟底和土坑底。新挖了井或坑，在这儿加一条；着色器里最多 8、6、3 条。
- `tools/town_map.py`：`world()` 照着改；远处的窑烟、风筝傍晚漏染，补上。
- 中午不变，不用重烘。着色器没编译。

### 2026-12-25 · Claude（octo-anim）· 主角甩绳套绳结；使足劲的脸
- `look_hero.gd` 加 `tossing(t, sec)`（每帧叫）和 `toss_tip()`（触手尖的世界坐标，绳子从这儿画）。`hero.png` 第 9 行多了 4～9 格，要重新导入。`opens.gd` 还没换成它。

### 2026-12-25 · Claude（sand-police）· 赶集路的飞碟能清掉；老吊桥滑子搬进石洞；叶帘傍晚；陶瓦镇飞碟晚点来

- 新脚本 `tether.gd`，数在 `data/tether.json`：板桥东头的活板给飞碟的缆绳吊着挡住路，把布包拴在桥桩上、躲到桥底下拽绳，飞碟来钩，提不走，栽下来板子落成路（记 `gj_drone_down`）。图在 `art/newlook/tether/`，**还没到，没到就整段不建，路是通的**。
- `drone.gd` 多一个状态 `BAIT` 和 `led`、`tug`，给 tether.gd 用。图到了以后赶集路那只只飞到 5000，现在还照原来的飞到 5420。
- `drones.json` 多两个键：`if` 记了才来（陶瓦镇那只等大秤清掉），`gone` 记了就不来。打通一处，`law.gd` 当场重排飞碟。
- 老吊桥滑子照 sand-build 的数：家在石洞 960，停着没灯，两座桥的滑子露面前 1.6 秒绳子抖两下、画边上透一点光；绳子和结画在她身后；撞结发信号 `hit(side)`。两座桥的绳子撞结时会颤。
- 飞碟放人：陶瓦镇 −430 改到桥面上（原来算到沟里去了）；活板立着时只放回她那一边。`tools/drone_drops.py` 列每个放人点、灯多久再照到。
- 叶帘换成窄缝那版，傍晚叠一层暖边。`drinker.json` 第三堵墙顶改成 −1452。
- 语法都查过，没编译整个游戏，没在画面里看过。新图要导入。

### 2026-12-25 · Claude（sand-lift）· 没水时吊篮不动；糖嫂的糖能买；小渠拿糖换话
- `lift.gd`：没有 `pump_gone` 时筐停在上头，人踩进去坠 6 像素又咬住。开关是 `data/lift.json` 凉沟码头的 `needs`，删掉那一行就一直能坐。新图 `art/newlook/lianggou/吊篮/干.png`（`tools/lift_dry.py`）要导入一次。`lift_sim.py 没水` 能出动图。`lg_selftest.gd` 坐筐前先记 `pump_gone`。
- `candy_cap.gd`：糖嫂看着你时轻点 E 是买（两串陶片，`economy.json` 的 `asks`），按住会被拦；她看别处时按住 E 才是拿。顶罐子的走的那段往东挪 28，不挡糖缸。
- 新脚本 `kid_candy.gd`：给小渠一块糖，换「它吼的时候我才跑。」记 `qu_told`，之后白听；清掉大喝水的以后不再提。
- 只查过语法，没试玩。

### 2026-12-25 · Claude（octo-anim）· 主角推缸、往头顶挂铃；被吹倒的脸重画
- `look_hero.gd` 加 `pushing(dir, speed)`（每帧叫，越慢越使劲）和 `hang_up(at)`（叫一次，0.7 秒）。两个都是身子自己让开，`player.position` 不动。`hero_body.gd` 加 `aft`：触手往身后多踩几格，换步时拖着地。
- `art/hero/hero.png` 多了第 9 行（推缸 4 格），`ride.png` 被吹倒那几格重画，都要重新导入。

### 2026-12-25 · Claude（sand-build）· 老吊桥要先打结、第五趟装图、重烘光（没编译、没导入新图、没在游戏里看过）

- 老吊桥：没打结时叫葱爷放绳，他不肯，喊一句，镜头跟过去看滑子（`opens.gd` 的 `_refuse`）。桥西头按住 E 打结：把桩上那截绳甩上去、套住粗绳、拽紧（`_tie_on`、`Toss`），要按 1.6 秒，松手就算了；滑子在近处时打不了。打好记 `top_knot`，进存档，绳子一直拴着。桥早就放下来的旧存档不用打。
- 数据：`sand_locks.json` 的 actions 多了 `tie`、`need`、`refuse`、`say` 四种写法，说明在 `opens.gd` 开头。葱爷的 `refuse`、`peek` 两段图来了以后，重跑 `locks_make.py top_bridge` 就会用上；没来之前拿 `no` 那段顶着。
- 站在桥西头推一下、站在镇口绳梯底下拽一下，镜头会去看那头的动静（`look_no`）。
- 装了：上街石阶、大土崖、桥底左坡、街底小坑、旧土洞锚、坡背土、街影、赶集路篷布、风蚀石、会晃的 17 件、花盆、岔渠底罐口、凉沟干瀑布、水窖冰砖。
- `lianggou_make.py` 也先问 `tools/先不换/`。现在拦着：地窖脚下六张 main、凉沟沟口两边的崖四张；水窖水里的石头第 2 轮在 `jing_make.py` 的 `alive()` 里跳过。
- `sun_bake.py` 重跑，结果和提交里的一样。

### 2026-12-25 · Claude（sand-touch）· 每一扇门：墙从门洞往四周化开（只查过语法，没导入、没在游戏里看过、没提交）

- `door.gd`：前墙切成小格，从门洞往外一格格淡掉；屋里的光（`indoor.gdshader`）和窗光（`sun_window.gdshader`）跟同一条边走，算法在新的 `door_part.gdshaderinc`。主角一直画在墙前面，一直是实的。
- 门多高低头低到多高：`door.gd`、`mouth.gd` 每格把高传给 `look_hero.gd` 的 `door_pose`。窑里先低头，再摊平。
- 钻洞的黑边换成两张：`mouth.gdshader` 画黑，新的 `mouth_rim.gdshader` 乘一层暖褐，亮的地方不发灰。`door_edge.gdshader` 没人用，删了。
- 葱家、两姐妹家、茶馆屋里那块纯色亮窗画上了窗框和外头。


### 2026-12-25 · Claude（sand-lift）· 偷到塞布的铜铃会记一笔；岔渠底的罐口能贴上去听

- `junk_bell.gd`：拿走塞了布的那只时记 `bell_stuffed`，给大耳朵那段读（抽掉布才响）。够铃时站在铃左边，按下去自己挪到离铃 13 格。
- 新脚本 `pipe_ear.gd`：岔渠底的罐口，按 E 听街坊说一句，每来一次换一句，轮到第几句进存档（`memory.jar_talk`）。字在 `world.json` 的 `jar_say_*`，声音 `tools/pipe_talk.py` 合成。
- 语法查过，没试玩，没听过。两个新声音要导入一次。

### 2026-12-25 · Claude（sand-police）· 滑子碰到绳结掉头；老吊桥上头多一根粗绳和一只滑子

- 葡萄桥粗绳两头各有一个绳结：滑子不刹车，撞停、往回弹一下、咔一声，再掉头。一趟几秒没变。
- 新脚本 `slider_knot.gd`：画绳结和老吊桥上头那根粗绳，管那一声。`粗绳.png` 是从葡萄桥那根裁的；`绳结.png` 还没有，没有就不画。声音 `tools/slider_sfx.py` 合成。
- `slider.gd` 多一只 `top`（`law.slider_top`，数在 `data/slider.json`）：从画外西边滑过整座桥。记了 `top_knot` 就在西头掉头。`opens.gd` 问 `can_tie()`、`come()`、`spot()`。
- 语法查过，没编译整个游戏，没在画面里看过。图和声音要导入一次。

### 2026-12-25 · Claude（sand-lift）· 糖嫂的糖能偷：碰掉盖盖的帽子，跟在帽子后头走

- 新脚本 `candy_cap.gd`，晌午和下午。帽子每秒约 190～220，走路 150 跟在后头没事，按 Shift 225 她就盯上你。帽子滚过缸口后她的头朝左，这时按住 E 一秒拿糖，记 `robbed_tangsao`。
- 帽子撞上皮货的木箱弹回来、转两圈倒下。盖盖在陶碗棚底下等西街飞碟的灯走开才去捡。
- 图和声音 `tools/cap_make.py`。`world.json` 加了居民盖盖和三句提示。糖嫂、盖盖的新动作等图，名字对上自己换。
- 老瘪的铃：够铃改用 octo-anim 的 `reach_up`。
- 语法查过，没试玩。新图新声音要导入一次。

### 2026-12-25 · Claude（sand-beings）· 面铺四位换成外星动物；路人按长相分组

- `art/patrol/` 的大坑（河马）、二坑（鹈鹕）、小职员（狐獴）、满姨（鳄鱼）换了新图和动作，动作名没变。各多一张 `_素.png`，要导入一次。满姨旧的 throw、wheel 去掉了，没有人用。
- `data/world.json`：蒸姨 287 → 304，脸不再被挡。
- `crowd.gd` 加了 `KIN`：长得像的路人归一组，一屏里不出两个同组的。`tools/crowd_spots.py` 照着改了，跑它能数还剩几对。
- 没编译整个游戏，没自测，只看过 Python 拼图。

### 2026-12-25 · Claude（sand-air）· 暗渠的井筒和地面傍晚跟着变橙

- 暗渠那一间整个按地底下算颜色，傍晚井筒和亮沙还是米白。`air.gdshader` 的 `wells`、`crust` 把晒得到的亮处挑出来，乘傍晚的颜色。框写在 `data/air_new.json` 的「井筒」，加井要在这儿加一条（最多 7 条，再多要改着色器里的数组）。
- `tools/town_map.py` 的 `world()` 照着改了。中午不变。
- 着色器重名先用 `../云/tools/sand_town/街影/查重名.py` 查。没编译。

### 2026-12-25 · Claude（octo-anim）· 主角往后仰着拽东西、踮起来往高处够（没开 Godot、没编译）
- `look_hero.gd` 加 `hauling(at, pull)`（每个物理帧叫，不叫就收，`mud_bag.gd` 在用）和 `reach_up(at, sec)`（再叫一次就是拽一下，给 `junk_bell.gd`）。触手走哪是现算的（`_path`），盖掉 5 号触手平时的弯。
- `hero.png` 多了第 8 行：0～3 后仰四档，4～7 攥着触手的手，8、9 踮着仰头。画法在 `../云/art/sand_town/主角/_design/tug_sim.py`，`tools/hero_make.py` 重跑过，要重新导入。

### 2026-12-25 · Claude（sand-build）· 老吊桥换上葱爷；前景停下来不再半透明；没审过的图装图时拦住（没开 Godot、没编译、没提交）

- `tools/locks_make.py` 的 `top_bridge()` 重写：没有绞盘了，葱爷坐着拽绳、松手、站起来、坐到小凳上，照 `云/…/待审/堵路/9_老吊桥/件.json` 的「拍」画。放 6.9 秒。`r.more` 的 `look_till`（镜头什么时候往回收）`opens.gd` 的 `press()` 会读。按键的字「叫他放绳」。
- `tools/jing_make.py` 的 `REST`：稻草人、风蚀石、篷布什么时候淡，改到走不到的高度。`tools/fade_check.py` 沿能走的路每 20 像素查一遍有没有停在半透明上的，前景动过就跑一次。
- `tools/先不换/`：`云/` 里换掉了、还没审过的图，这儿存着审过的那版，路径一样，`装图.sh` 先认这儿的（`moved.py` 的 `held()`）。审过了把那张删掉再装。
- 干瀑布（`sand_lg_di` 的 cliff）装上了，要重新导入。
- 岔渠底的罐口登记在 `sand_new.json` 的 `sand_qu_x3`，图从 `云/…/待审/没人叫你去/` 拿（`newlook_art.py` 的 `SPOTS`），下一趟 `装图.sh` 才进游戏。
- `python3 -B tools/moved.py`：念出「先不换」的名单，再查「抠好的」有没有比原图旧。旧的话新画的进不了游戏，要先重跑 `云/tools/sand_town/踩上去会动/拆<区>.py`。`装图.sh` 最后自己会跑它。

### 2026-12-25 · Claude（sand-air）· 暗渠格栅光慢慢晃

- `sun_beam.gdshader` 的 `drift`：一个框里的光亮暗慢慢走，形状不动。框写在 `data/sun/taowa.json` 块里的「晃」，左上加宽高，镇坐标。现在只有暗渠 1830 那口井有。
- 没编译。不用重烘。

### 2026-12-25 · Claude（octo-anim）· 进矮门真的弯腰扶帽子；被大耳朵吸、吹倒 1.2 秒；滑子过来她画在轮架前面（没开 Godot、没编译）
- `hero.png` 多了第 7 行：0～5 弯腰低头、一只手扶帽子，帽顶离脚底 57/51/46/41/36/31（`look_hero.gd` 的 `STOOP`）；6～9 大耳朵吸气，大衣和帽檐往前飘。`tools/hero_make.py` 重跑，老格子没变，要重新导入。
- `door_pose(pose, k, i, wide, high)`：high = 门洞顶离脚底几像素，放得下多高就弯到多高。弯下去 0.03 秒一格，直起来 0.045 秒一格。不给 high 就按老的 0～3 档。
- `look.sucked()`：站着被往里吸，每个物理帧叫一次。`big_ear.gd` 还没叫（sand-things）。
- `look.tumbled()`：1.6 秒改成 1.2 秒，放哪几格写在 `TUMBLE`。没放完就把她放下，会从坐低的样子接着站直；头 0.4 秒别放。`big_ear.json` 的 daze、early 要跟着改（sand-things）。
- 斜绳上蹲低绕紧时 `_spr.z_index = 4`，比滑子的轮架高一层。

### 2026-12-25 · Claude（sand-police）· 葡萄桥四张叶帘接上了

- 图在 `art/newlook/lianggou/叶帘/`，从 `云/art/sand_town/凉沟/叶帘/` 原样拷的；那边覆盖了要再拷一次。要重新导入，没导入之前 `law.gd` 不建它。
- `leaf_hide.gd`：钻进来 0.48 秒叶子合上、人站住，才算躲好。松了手钻进来的头 0.3 秒，照到不算（`slider.gd` 问 `fresh()`）。
- 躲好以后轻点左右能挪 4 像素，还算躲着；按过 0.2 秒、按着跑或者跳，就走出去。4 是量出来的：到 6 缝会切掉一只眼。（缝收窄以后改成 3，见最上面那条。）
- 傍晚先用白天的图乘暗。语法查过，没编译整个游戏，没在画面里看过。

### 2026-12-25 · Claude（sand-air）· 布的影子跟着布晃，站在棚顶上亮边不减

- `air.gdshader` 的 `shade`：集市影子图里透明度 250 的是布的影子，照风左右挪边，地上的纹路不动。风由 `air.gd` 用 `sway.gd` 的 `wave()` 算好推进去。
- 遮罩下半张蓝色的第一行记棚顶比框底高几格，`sun.gdshaderinc` 的 `shed_in()` 读它。
- `air.gd` 读 `layer` 标记，没有的当空的（第 48、49 次编译的报错）。
- 没编译。影子图和遮罩要重装重烘。

### 2026-12-25 · Claude（sand-lift）· 鼓楼的鼓有声了；漏粮的沙沙声；她在粮水铺变成专门画的缸

- 新脚本 `drum.gd`：早上、傍晚一回三下，跟着敲鼓的手，远近和进屋会变。老瘪的铃改读它的 `beat`。鼓和沙沙声都是 `tools/drum_sfx.py` 合成的。
- `sack.gd`：漏粮的沙沙声，漏多少响多少。
- 小物件可以写 `turns_to`：她照着它变时，用 `art/newlook/<名字>_0～2.png` 三张专门画的（平时、触手尖勾一下、有人看着）。粮水铺四口缸用了，改在 `town.gd`、`look_hero.gd`。
- 语法查过，没试玩，没听过。五个声音、三张图要导入一次。

### 2026-12-25 · Claude（sand-police）· 拽泥袋时退开一步；警察不再看垫石

- `mud_bag.gd`：拽的时候主角退到离袋子 44 像素，脸朝袋子，不听走路键；松手、按方向键或跳就停。袋子到 25 像素以内拎起来收进大衣。
- 往后仰的姿势等 octo-anim 在 `look_hero.gd` 加 `hauling(at, pull)`；没有就还用 `reach()`。
- `law.gd` 的 `things_near` 跳过名字里有「垫石_」的。
- 泥袋改成浅土色：原稿在 `云/tools/sand_town/大喝水的/小件.py`，过审了，已跑 `tools/drinker_pack.py` 装进来，包里那张 `art/items/wet_mud.png` 也换了。
- 语法查过，没编译整个游戏，没在画面里看过。

### 2026-12-25 · Claude（sand-lift）· 老瘪的铜铃能偷；大个摸缸有声、会发现少了一包

- 新脚本 `junk_bell.gd`：傍晚跟着鼓点按 E 松绳子，三下拿走。鼓点看棚顶掉灰、锅和铃晃。没按中他停手听，两秒里再响就把铃摘走，她出门再进来又挂回去。拿成记 `robbed_laobie`，下回的铃塞了布。图 `tools/junk_make.py`。老瘪账上的铜铃改成两只。
- `grain_shop.gd`：大个摸缸的闷响、直腰的杖头点地，门外也听得见（`tools/jar_sfx.py` 合成）。少了一包，等她再进屋时他会愣住、找、重数（`patrol.gd` 的 `short`）。
- `--check-only` 有语法错时退出码也是 0，要看日志里有没有 error。
- 语法查过，没试玩。新图新声音要导入一次。鼓声欠着。

### 2026-12-25 · Claude（sand-air）· 影子变淡不发灰，棚底下亮边减暗，集市十块打开

- 地上画死的长影子漫天沙时变淡，深色跟着往暖褐走：`air.gdshader` 的 `pale`，`air.gd` 多一份材质，`town_map.py` 的 `warm()` 照它。
- `data/sun/taowa.json` 十块多一项「棚」，`sun_bake.py` 烘在遮罩的蓝色里，`shed_at()` 读它，`sun_body`、`hero_sun` 的亮边最暗剩三成。
- 集市十块去掉「先别开」。`air.gd`：遮罩还没烘出来的块当没填。
- 没编译，没进游戏。等重烘。

### 2026-12-25 · Claude（sand-police）· 绳姨那袋稀泥可以偷了

- 新脚本 `scripts/mud_bag.gd`，`drinker.gd` 建它、画袋子；数在 `data/drinker.json` 的 `mud`，六句词在 `data/world.json`（`hint_drag`、`rope_*`）。
- 头一回：她两手拉绳的时候，在袋子边按住 E 拽过来，算偷来的。她手一空回头追 44 像素，追上了抢回去，变成东西她认不出。
- 被偷过以后（`robbed_sand_roper`，进存档）：她踩着袋子、不再走开，要趁她直起身的 1.1 秒里拽出来。
- 拿瓜干换改成点一下 E，她手忙的时候也能换。原来她手忙时按一下就白拿，没有了。
- 袋子只在看不见的时候添上或收走。语法查过，没编译整个游戏，没在画面里看过。

### 2026-12-25 早 · Claude（sand-build）· 装图第 4 趟：三处堵路、前景第 7、8 轮、桥底木、垫石、洞口不再重影（没导入、没编译、没开 Godot、没提交）
- **洞口**（`lianggou.gd` 的 `_show_veil`、`_shade`）：外崖先淡进黑里，黑再散开露出洞里的石头，不会各露一半叠成重影；路不经过黑（`lg_mouth.json` 的 `floor`）。`tools/lianggou_look.py --崖` 的数跟着改了意思，站位换成穿大衣的主角。
- **活板、短井、沟底梯**换正式图。沟底梯的绳拴在梯子脚上，跟着晃（`opens.gd` 的 `Tie`，`locks_make.py` 的 `Reel.tie`）。糖嫂往右挪 14。
- **垫石十块**在 `sand_new.json` 的 `more` 里，名字是「垫石_…」，`mimic: false`。数照 `云/art/sand_town/垫石/垫石.json`，`float_check.py` 不再把上面那十件往土里按。
- **桥底木、坡背土**由 `jishi_art.py` 的 `LATE` 直接读 `云/…/沙漠房子/待审/集市/`。`逆光/集市` 的 main 比坡背土新就会停下，先重跑 `集市_坡背土.py`。
- **会晃的前景有了傍晚层**：`jing_make.py` 的 `hang()` 照同一刀切，`stream.gd` 的 `_follow` 让它跟着晃。`LOOSE` 是底边散开的三件；`STAY` 里只剩风蚀石，等新图。
- 街影 54 张、平色三处、旧土洞光柱第 2 轮都在里面，太阳光全装完以后烘了一次。最挤处 201 MB。

### 2026-12-25 · Claude（octo-anim）· 主角被吹落地：滚半圈坐住、扶正帽子、站起来

- `look_hero.gd` 加 `tumbled()`：`player.carried` 时每个物理帧叫一次，不叫就收，全长 1.6 秒。给大耳朵吹她用。
- `ride.png` 末尾加 14 格，旧格子没变；画法在 `云/art/sand_town/主角/_design/tumble_sim.py`，用 `tools/ride_make.py` 出图，要重新导入。
- 坐着的几格按平地画。没在 Godot 里看过，也还没编译。

### 2026-12-25 · Claude（sand-lift）· 粮水铺的大个会巡缸，粮袋上的干粮能偷

- `patrol.gd` 多一种 `tally`：站着回头看 → 走到缸前 → 摸缸数绳结（那几格看不见人）→ 耳朵动 → 直起腰 → 下一口，一轮约 27 秒。站位在 `world.json` 大个那行的 `stops`。
- 屋里多三口缸（`sand_new.json` 的 more）；她变成缸混在里头，他会多摸一口、愣一下、重数。
- 新脚本 `grain_shop.gd`、新图 `art/newlook/grain/干粮.png`（`tools/ration_make.py`）：按 E 拿一包，出了门才算；被抓就放回去。偷成过记 `robbed_dage`，下回他每次直起腰先回头看。`economy.gd` 加 `put_back`。
- `police.gd` 继承 `patrol.gd`：给 patrol 加名字先查子类，这次 `GO` 撞过一回，改成 `TO_JAR`。
- `newlook_art.py`：云/ 里没有原稿的小物件，`_光.png` 也留着不删。
- 没编译、没自测。

### 2026-12-25 · Claude（octo-anim）· 走斜绳第 1 轮：前后绕绳、中间垂着、滑子来了蹲低

- 前后各两条触手绕绳一圈多，走一步松一条再绕上（走快了一前一后各松一条）；中间两条垂着找平衡。
- `hero.png` 第 6 行第 3～10 格是新画的胳膊：弯着肘张开五格、蹲低三格。画法在 `云/art/sand_town/主角/_design/rope_sim.py`，要重新导入。
- 滑子靠近或绳子在弹：身子坐低 7 格、绳圈绕紧。躲着时前后四条仍绕着绳子。
- 代码在 `look_hero.gd` 的 `_wire()` 和 `hero_body.gd` 的 `_balance()`；平地走路新旧一个像素不差。没在 Godot 里看过。

### 2026-12-25 · Claude（sand-police）· 大喝水的会打瞌睡，残骸分两层；被吊走往深褐里暗（五个脚本查过语法，没开画面、没提交）
- `drinker.gd`：三口没碰上人就睡一口（`_doze`、`_nap_cell`，数在 `drinker.json` 的 `nap`），睡着和惊醒都算「停」。`law.napping()` 给 `ears.gd` 和 `roaring()` 问；`law.noise()` 会转给它。残骸 `前`、晾布画在 `_fore`（人前头）。泥袋、拧着的网在 `小件.png`。
- `tools/drinker_pack.py`：多出 睡、网1、网2、泥、残骸 和 `小件.png`。存档多一条 `net_rim`。
- `drone.gd`、`slider.gd`、`law.gd`：换地方时往 `INK`（深褐，和 `mouth.gdshader` 一个色）里暗，前后各 0.35 秒。头顶停 0.8 秒；又被同一只抓到，横飞减半。

### 2026-12-25 · Claude（sand-lift）· 两口井的井壁改成砖；井架加斜撑和垫脚石；招牌动作真的放满几遍（没编译没试玩，没提交）
- 井壁：`tools/locks_make.py` 的 `deep()` / `brick()`，重出 sand_qu_s1、s2、x2 的 cliff。原来最上面 35 行近白，梯子一挡像漏了天。
- 井架：`tools/well_beam.py` → `art/newlook/drinker/井架.png`。
- `scripts/resident.gd`：`times` 大于 1、图又不循环的，以前第二遍起停在最后一格；现在每遍从头放，中间歇 0.6～1.2 秒（`_gap`）。

### 2026-12-25 · Claude（octo-anim）· 鼓楼斜绳上，主角的触手绕着绳子抓（没开 Godot、没自测）
- `hero_body.gd`：`cord` 是哪一段是绳子，`_coil()` 让踩住的触手尖绕一圈；`look_hero.gd` 的 `_wire()` 每帧从 `slider.gd` 读绳子画在哪一行；`hero_legs.gdshader` 让绳子挡住绕到后头的半圈。
- 平地走路和改以前逐像素比过，一样。绳子晃着、坠着的时候没看过。

### 2026-12-25 · Claude（sand-lift）· 吊粮袋：触手自己够一下洞口当提示，墙外的东西进屋会让开（没编译没试玩，没提交）
- 只改 `scripts/sack.gd`：骑上去 1.5 秒没按互动键，触手自己够一下洞口，最多两回，按过就不再做。钩竿、土坯兜单独一层，跟着粮行前墙一起淡。
- 欠着：漏粮的沙沙声。

### 2026-12-25 · Claude（sand-police）· 被飞碟抓到会钩着飞一段（没编译、没开 Godot、没提交）
- `drone.gd`：吸起来 → 钩子咬住后领 → 横着飞 1.1 秒 → 蒙土色 → 放下 → 落地才变罐子。机身的高低由 `_up` 管，她的位置在 `_pin()` 里写，后领对准钩尖。
- 钩子的图和数在 `art/newlook/drone/钩子.png`、`钩子.json`，姿势叫 `look_hero.gd` 的 `hooked()`、`nape()`。
- `drone_air.gdshader`：眼睛被前景挡住时，布上不再露出一块红斑。

### 2026-12-25 · Claude（sand-lift）· 绳姨会走了，两口井有了横梁和井绳（没开 Godot，没编译没试玩，没提交）
- `resident.gd`：写了 from / to 的人可以两头各做各的：`act_to`、`times_to`、`back`，写法在文件头上。现在只有绳姨用，她的新图装上才生效。
- `drinker.gd`：泥袋按她的 at 和 `mud` 算，不跟着人跑；`_draw_wells()` 画横梁和井绳，数在 `data/drinker.json` 的 wells，图由 `tools/well_beam.py` 出，别手改。wells 的 x 要等于绳姨的 at + 所在块 - 18，挪她就要一起改。
- `sand_new.json` 去掉绳姨下午那条挪位；`lift.gd` 多叫一句 `basket_feel`。

### 2026-12-25 · Claude（sand-touch）· 29 扇房门换新主角以后重看一遍（62742276 编译过；之后 `door.gd` 的 `act.step` 那几行没编译。没自测）
- **`door.gd`**：她缩身子原来只看门洞多宽，帽子会被门楣切平。现在高宽都看，一档一档缩、一档一档直起来；门开在屋子边上的照窄的那边算。老章鱼的走法没变。
- **`look_hero.gd`**：凉了的窑里，披风尾巴和触手不伸到墙外；出门还在墙后时不站直。
- **`indoor.gdshader`**：屋顶最上面两行亮边跟着外面一起暗。
- **摆放**：银行门前的花栏往西 80（写在 `jing_make.py` 的 `MOVE`）；糖铺顶罐子的、菜铺的鹅、歇脚屋的绳姨跟着墙让开；大个、数哥、缸掌柜离门口远一点。
- 看门用 `云/tools/sand_town/门/六刻.py`、`切掉多少.py`、`谁挡着.py`，不开 Godot。**改 `door.gd` 的走法，`六刻.py` 要跟着改。** 凉沟四间、洞口、活板、井还没看。

### 2026-12-25 · Claude（sand-police）· 大喝水的换正式图，滑子、大秤补改（62742276 编译过；之后叶帘那几行没编译。没自测）
- **大喝水的**：`drinker.gd` 改用 `art/newlook/drinker/`，由 `tools/drinker_pack.py` 从 `云/art/sand_town/大喝水的/动/` 拼成一张，那边重出就再跑。泥袋还是替身。摊平以后她踩着皮的上沿走，碰撞没变。
- **滑子**：斜绳会往下坠、会晃，人、轮子、布都问 `slider.gd` 的 `_sag()`；葡萄桥那只会抬头让开帽子，傍晚亮板偏白。
- **大秤**：小钩抓袋子、扔袋子用正式图；倒地的灰由 `tools/scale_dust.py` 修边，重拷 `倒_前`、`倒_后` 以后要再跑。
- **叶帘**：`leaf_hide.gd` 写好了规矩，图没过审，没有 `art/newlook/lianggou/叶帘/叶帘.json` 就不建。
- `jishi_build.py` 重跑不再冲掉九个人手改过的站位（`OWN`）。

### 2026-12-25 · Claude（octo-anim）· 主角第 5 轮：被钩着飞、骑粮袋、坐吊篮接进代码（已随 62742276 提交、编译过，没自测）
- `tools/ride_make.py` 出 `art/hero/ride.png` 和 `data/hero_ride.json`（345 格，姿势在 `云/art/sand_town/主角/_design/ride_sim.py`），别手改。改了姿势重跑它，再导入。
- `look_hero.gd` 新加 `basket_feel`、`on_sack`、`hooked(bite/fly/down/land)`、`nape()`。吊篮和粮袋那头已经在叫；飞碟那头还没接。
- `hero_sun.gdshader`：判断身子边缘的门槛 0.5 改成 0.3，分成两层的姿势中间才不会多出一道亮边。
- 飞碟的钩子和链条：`art/newlook/drone/钩子.png`，尺寸和钩尖位置在 `云/art/sand_town/飞碟/钩子.json`。

### 2026-12-25 · Claude（sand-air）· 集市能有长影子了（数据填好、先关着，没编译没自测）
- `data/sun/taowa.json` 填了集市十块和四「处」，都写着「先别开」，烘出遮罩以前游戏里和现在一样。
- `sun.gd`、`sun_shadow.gdshader`：「处」能写「石」「影浓」，石头街上的人影少一点红；`air.gd`：块能写「照旧」，水窖和菜窖里的人照平常画。
- 棚、摊、柱、布、房子的影子图和挂法在 `云/art/sand_town/街影/`，等审过再装。写法在 `docs/太阳光.md`。

### 2026-12-25 · Claude（sand-lift）· 粮行的吊粮袋能骑了（没开 Godot，没编译没试玩，没提交）
- 新的 `scripts/sack.gd`，`main.gd` 的 `load_area()` 加一行建它。走到袋子边按跳骑上，按住互动键捂洞，X/J 或 ↓ 松手；到顶跳上房顶，袋子自己换满的回来。
- 数和零件在 `data/sack.json`、`art/newlook/sack/图.png`，由 `云/tools/sand_town/集市/吊粮袋/装.py` 出，别手改。
- `sand_jing.json` 去掉旧的三件（吊粮的梁、吊着的粮袋、漏下来的粮），`jing_make.py` 里跳过它们。

### 2026-12-25 早 · Claude（sand-build）· 装图第 3 趟：井盖、粮包、洞口、深井的光（没导入、没编译、没开 Godot、没提交）
- **井盖、粮包**换成正式图，都是 `locks_make.py` 直接调 sand-houses 的画法。井盖：光跟着盖子的右沿一条条照进井里。前景的仙人掌往西挪了 136，原来正好盖住冲下来的茶桌（`jing_make.py` 的 `MOVE`）。
- **东西塌下来，旁边的人会躲**：`sand_locks.json` 每一处能写 `startle`，写法看 `opens.gd` 的 `_startle`，人那边是 `resident.gd` 的 `startle()`，用的都是图里现成的格子。大台阶：驼叔、缸婆、二坑、檐哥；井盖：绳姨、小渠。落地时贴地的灰往两边推开（`locks_make.py` 的 `shove()`），镜头不晃。
- **洞口**：黑道两头代码画的三层黑换成石壁和厚边的图（`sand_lg.json` 的 `rim`）；洞外的崖画到 x 500，只淡不暗；西口那片暖光画在石壁上了，`cave_eyes.gdshader` 里不再加。水道石壁尽头、旧渠口断木跟着进来。
- **太阳光重烘过一次**：深井的光柱单独一张，盖着时井底是暗的。烘完以后 `data/sun/taowa.json` 又被改了，还要再烘一次。
- 影子不许比地亮（`jing_make.py` 拷 `影_*.png` 那几行）：赶集路 4082～4322 的零碎亮点是地面换过、影子图还是旧的，和烘光没关系。

### 2026-12-25 · Claude（octo-anim）· 主角第 4 轮：三样静图等审，门洞圆卷进了游戏（圆卷已随 cff587eb 提交、编译过，没自测；静图没提交）
- 挤最矮的门洞时触手卷成三个圆卷（`hero_body.gd` 的 `rolls()`，`look_hero.gd` 在 `_door_i == 3` 时叫）。被飞碟吊走、坐吊篮、骑粮袋只有静图，在 `云/art/sand_town/主角/第4轮_*`，还没接。

### 2026-12-25 早 · Claude（sand-build）· 装图第 1、2 趟；三处堵着的路换正式图（第 1 趟编译过；第 2 趟没导入、没编译、没开 Godot、没提交）
- **装进去的**：火和烟会动（`jing_make.py` 的 `alive()`）、陶瓦镇和屋里踩上去会动的、停车棚三辆车、新鼓楼、倒扣的大陶缸、坡顶陶铃的绳、前景第 5 轮过了审的十三件和凉沟十四张。没装：渠底土、飞船圆环、风蚀石（打回了）。
- **往下掉时提前读**（`stream.gd`）：平时上下多看 380，掉得快的时候再往下多看 300。平时就多看那么远要 221 MB，超了。
- **大台阶、绳梯、旧土洞**：`locks_make.py` 直接调 sand-houses 的画法，一拍一拍重画。大台阶一垛接一垛滑下去，四垛落在墙根，三垛摔散；绳梯一路滚开，粗绳头慢半拍；旧土洞整堆土变形往坑里淌，没抽的断木跟着冲下去、埋住半截。
- **短井、绳梯放到底**以后归 `hang.gd` 画（`opens.gd` 的 `_give()`），踩上去会晃。交接那一拍一个像素不差。
- 补头尾的六件，左上角和大小读 `重画/补头尾/补头尾.json`；凉沟前景先找 `重画/凉沟/`，`云/` 里的底稿没动。

### 2026-12-25 早 · Claude（sand-police）· 滑子上葡萄桥和鼓楼斜绳、大秤补三处、居民挪位（没开 Godot、没提交）
- 滑子（骑在绳子上来回滑的大眼睛）两只：葡萄桥和鼓楼斜绳。`scripts/slider.gd`，数在 `data/slider.json`，图在 `art/newlook/slider/`，law.gd 的 `_fly()` 建。灯照亮的板（斜绳是绳子自己）就是会被看见的那一段；背后全瞎，变好了不看。绳子压弯靠读屏幕（`slider_rope`、`slider_wire` 两个 gdshader），前面各有一个 BackBufferCopy。大秤倒地推开灰、残骸眼睛灭、网压暗、她抬头看它；淘叔、糖嫂挪位，菜嫂早上在葡萄桥西头种菜；`jishi_build.py` 重跑不再冲掉淘叔、绳姨、糖嫂在 world.json 里的站位。斜绳那只还没编译，都没自测。

### 2026-12-25 早 · Claude（sand-touch）· 屋里 11 架梯子、大树上能站的树枝踩上去会动，等审（没装、没编译、没开 Godot、没提交）
- `area.gd` 的 `_build_hang` 多一区「屋里」、多一层 `in@块/房子`（和「室内」那张同一层，前墙盖着它）；`air.gd` 给它屋里的光。
- `hang.gd` 多一种 `Bough`（树枝），手感在 `data/hang.json` 的「树枝」；拴在枝上的秋千、陶铃由 `hung()` 跟着挪。`tools/hang_sim.py` 有同样的一份，改一边要改另一边。
- 镇口绳梯的零件换成「堵着的九处」的正式图，名字和位置没变。
- 装图：`tools/装图.sh 陶瓦镇 屋里`。看图：`tools/hang_town.py 比 … --屋里`。要在游戏里看：进屋时梯子的明暗，秋千跟不跟树枝。

### 2026-12-25 · Claude（sand-lift）· 凉沟换新土、旧渠口淌水（没开 Godot、没导入、没自测、没提交）
- 照 sand-land 沟土第 2 轮的原稿重跑 `tools/lianggou_make.py`：水道、沟底两张崖身和「洞外的崖」换新；多挂一样会动的 `水道_旧渠水`（8 格，100 毫秒一格，人在它前面）。
- `art/newlook/lianggou/水道_旧渠水.png` 是新图，要导入。崖身以后再换，重跑同一个脚本就行。

### 2026-12-25 · Claude（octo-anim）· 主角接入第 3 轮：被抓、挤门洞、凉窑起跳（没开 Godot、没导入、没编译、没自测、没提交）
- **被飞碟吸、被提着走**单独画了：大衣上翻、手按帽子、触手蹬两下再耷拉。`hero_body.gd` 多了 `hang` 这一种姿势，图在 `art/hero/hero.png` 第 6 行。
- **挤窄门洞**侧身压帽子，三档，图在第 7 行。**凉窑**摊平时画面上最多跳起 5 像素，帽子不顶窑顶；`player.gd` 没动。
- `hero_sun.gdshader`：灯照到的地方偏暖一点，不然她在屋里偏蓝。
- `hero.png` 现在 1200×532，要重新导入。`tools/hero_make.py` 做图要用 `云/art/sand_town/主角/_design/caught_sim.py`，别删。

### 2026-12-25 · Claude（sand-police）· 飞碟、大秤、小耳朵换正式图；清掉大喝水的以后有变化（这一批最后几处没编译，没开 Godot、没自测、没提交）
- **飞碟**：机身四张图在 `art/newlook/drone/`，会歪、会眨眼、起疑眯眼、抓人全红。她变好了灯就慢下来，正中停一下再走（`drone_look.json` 的 盯.停灯）。光束盖得住亮沙，不断开（灯.盖）。`tools/drone_look.py` 多了 `--傍晚`、`--抓 秒`、`--她 图`。
- **大秤**：零件在 `art/newlook/scale/`；倒下来逐格照 `零件.json`；残骸只在大秤不在画面里时换上。
- **小耳朵**：图在 `art/newlook/ears/`。上层的管子抬了 18 像素（`ears.json` 的 roof），新主角戴帽子站得下。吐出来的两件东西捡过进存档（`gift_ear_low`、`gift_ear_high`）。
- **清掉大喝水的以后**：渠尾的水 45 秒里涨 5 像素（`drinker.json` 的 rise；木盆跟着 `under.gd` 的 swell 浮高）；淘叔说一句就收工（`tao_told`）；晌午绳姨坐在泥袋上吃饭，拿不走。
- **三处偷**：布上的影子照她的身高算，蹲下整个落到布底下；菜桌三张跟着存货换；脆哥先转头再换边。布叠、菜桌、放在地上的罐子搬到 `art/newlook/pickings/`：放在 `areas/` 里会被 `tools/newlook_art.py` 清掉，而且不报错。
- **注意**：`tools/jishi_build.py` 会重写 `world.json` 里暗渠的居民，再跑它，淘叔、绳姨新加的几条就没了。包和钱还没进存档。
- **只有开窗口才知道**：灯停那一下久不久；涨水看不看得出接缝；小耳朵竖起来快不快；淘叔那句话出来得早不早。

### 2026-12-25 · Claude（sand-air）· 深井的光跟着盖子走（没编译、没开 Godot、没重烘、没提交）
- `sun.gd`：块里写了「盖」的，开关是 0 时那一框换成地底的明暗，人站在盖着的井底不再发亮；没人管的开关算开着，旧画面不变。数据里写了开关、图还没烘的，跳过不报错。
- `sun_bake.py` 认三个新字，写在光柱那一条里：`去`（归开关管的那框，不进整张）、`只`（开关只要这一框）、`压`（这一框压暗几成）。以后光柱重画，拆法还在。
- `data/sun/taowa.json`：深井拆成开关「深井」；短井井身那条光柱压到四成，一直压到水面。
- **还差一步**：重跑 `sun_bake.py` 再导入，这两条光柱才真的分开、变暗。等禁令解了和别的一起烘。

### 2026-12-25 早 · Claude（sand-build）· 堵着的路第 2 轮：短井深井的光、坯垛、三处「怎么打开」、挪人（没编译、没导入、没开 Godot、没提交）
- 短井、深井的井壁越往下越暗，只有井口一小截照着太阳（`locks_make.py` 的 `deep()`）。深井盖着的时候，底下的光柱、水上的碎光、傍晚地上的橙都灭，推开时慢慢亮（`needs`）。游戏里那条光柱归 `sun.gd`，要等 sand-light 在 `taowa.json` 拆出开关「深井」。
- 从底下看得出上头盖着东西：深井和活板有板缝漏光、掉土粒，九秒、七秒一回，站在底下听得见。
- 坯垛滑下来堆在缸婆两边，不压着她。
- 怎么打开：大台阶「拉绳子」才通，「搬一块坯」会滑回去；塌土三根断木头，只有压着土的那根抽了才通，站到跟前土会簌簌掉；短井要等大喝水的吼，没等到会叫一声弹回去。
- 人：路人不再站在梯口、活板和能按的地方；糖水摊的往左让 20；大秤立着时西腿外头站一个过秤的；水窖后门打通以后，小渠早上、绳姨傍晚在那边（`if` / `unless`）。
- 碰过：`opens.gd` `area.gd` `stream.gd` `crowd.gd` `people.gd` `locks_selftest.gd`（没跑）、`locks_make.py` `jing_make.py` `newlook_art.py` `town_map.py` `jishi_build.py`（没重跑，`sand_ji.json`、`world.json` 只改了那几行）。
- 跑过：`装图.sh 集市 暗渠` 到底，`check_blocks.py` 没问题，最挤 197 MB；`float_check.py` 0 件悬空；`打通路_核.py` 原稿和 `--游戏` 都通过。

### 2026-12-25 早 · Claude（sand-lift）· 凉沟傍晚的灯会晃、飞絮会飘（没编译、没导入、没开 Godot、没提交）
- 傍晚十盏灯换成一格一格会晃的（`lianggou_dusk.py` 读 `云/art/sand_town/会动/灯/`），`lianggou.gd` 的 `_show_small` 每帧挑格。茶灶那盏原来等于没有光，照现在的茶棚重画过。
- 新脚本 `scripts/fluff.gd`：飞絮一颗颗飘，代替 `11_飞絮` 那张定图（少载约 6.4 MB）。范围和层次在 `sand_lg.json` 的 `gou.fluff`，由 `lianggou_make.py` 写。
- 半路大布上的补丁重画：有褶、有针脚。删了没人用的 `hint_basket`。`云/docs/砂岩星球/` 里 16 号堵路（码头的菜筐）删掉，别的号码不动，`打通路_核.py` 两种都通过。
- `lianggou_look.py` 跟着会画灯的格和飞絮（`--秒` 换时刻）。`check_blocks.py` 没问题，最挤 197 MB。

### 2026-12-25 早 · Claude（sand-lift）· 吊篮和半路的新背景接进凉沟（没编译、没导入、没开 Godot、没提交）
- `lianggou.gd`：旧菜筐整套删了，换成 `lift.gd`；码头外头的两排棚顶换成半路四层加炊烟。大布的中线以上画沟里的天，以下露出镇上的天（`_draw_mouth`）。
- 太阳：沟里的天随镜头往下挪一点，镇上的天整片往右挪 94（`_town_drift`，只看横着离鼓楼多远，2600 像素松完），布过的时候两边对齐。影子的方向还照原来的太阳算。
- 离开鼓楼：近的一层先淡，远的后淡（`spec.way.leave`）。傍晚的颜色在 `lianggou_dusk.py` 的 `own`。
- `sand_lg.json` 少了 `basket`、`out_fade`、「筐绞盘」，多了 `way`、`lift`、草席和脚蹬的走线；小物件少了「等着装的菜」「绞盘边的绳堆」。
- 工具跟着改：`check_blocks.py`、`lianggou_look.py`（会画吊篮和半路，加了 `--没吊篮`、`--没外头`、`--没远处`）、`lift_sim.py`、`town_map.py`（`--只背景`；太阳的挪动；`locks` 里没有 `reel` 的跳过）、`lg_selftest.gd` 的 `_basket()` 按新吊篮重写，没跑。
- 跑过：`check_blocks.py` 没问题，最挤 203 MB；`lift_sim.py 查` 都对。要先导入新图，再跑 `ground_make.py`。

### 2026-12-25 早 · Claude（sand-touch）· 茶棚的火和热气、鸽子、井底倒影；陶瓦镇会动的梯子和板（没编译、没开 Godot、没提交）
- 凉沟远处两座小桥、两根横绳的头补了桩，原来有的断在半空（`云/tools/sand_town/凉沟/远桥头.py`，重出远景后要再跑）。查线头用 `云/tools/sand_town/踩上去会动/线头.py`。
- `tools/lianggou_look.py --晚` 不认得新的几层，补上了。
- 凉沟：炉火、茶壶热气、两处水帘换成会动的，跟着茶棚一起沉。十五只鸽子会啄、会往洞口飞走（`touch_things.gd` 的 Bird，图里写了 `out` 的才这样），`worldmap.gd` 沟里也接 `touch`。
- 井底水里的梯子倒影由 `sun.gd` 每帧照梯子当下的样子画，原来画死的从水里拿掉了。`hang.gd` 多了 `locked`（打通以后才出来的梯子，叫 `unlock(名字)`）和 `dips()`。
- 陶瓦镇、赶集路 19 样在 `云/art/sand_town/踩上去会动/陶瓦镇/`，07:18 装了。
- 没验：编译、导入、每帧花多少时间。短井下半截和镇口绳梯还没接到开锁上。

### 2026-12-25 早 · Claude（octo-anim）· 主角接入第 2 轮：抬头、伸手拿、踩吊桥、坐木盆、钻凉窑（没编译，没开 Godot，没提交）
- `hero_legs` 里撞名的 `LIGHT` 改成 `SUN_SIDE`；触手、大衣要的数改放一张 184×3 的数据贴图（`look_hero.gd` 每帧填），不占 uniform。每格放什么写在 `hero_legs.gdshader` 开头。
- `look_hero.gd` 新函数，别的脚本先问 has_method 再叫：`gaze(点)` 抬头看（每帧叫）、`reach(点, 几秒)` 伸触手拿、`drape(沿宽, 沿高, 水高)` 坐盆时触手搭沿外头（每帧叫）。
- 矮屋自动坐低、凉窑里摊平了钻，照 `LOW`、`KILN` 两个常量认房子；加了矮屋要往里添。
- 变身时她的那一半继续走 `hero_sun`，`hero_morph.gd` 的 `morph()` 现在一步返回两张。
- `hero.png` 多了站着抬头的 9 格和一行摊平的大衣，都从 `tools/hero_make.py` 来。`law.gd`、`under.gd` 各加几行。
- 验过：`hero_body.gd`、`hero_morph.gd` 翻成 Python 跑过、出图看过，凉窑贴在真的窑里看过。没验：`look_hero.gd` 整份、着色器编译、真的吊桥、傍晚和地道里变身、每帧耗时。


### 2026-12-25 早 · Claude（sand-police）· 塌井里大喝水的，小耳朵第 2 轮（没编译，没开 Godot，没提交）
- 新 `scripts/drinker.gd`、`data/drinker.json`：趴在塌井东半边，喝 3 秒、停 2.5、吼 4，上面桥和底下渠道都堵着。两种清法：站在西沿趁它喝的时候推一袋稀泥；趁它停的时候跑到管口拧走滤网。清掉记 `pump_gone`，小耳朵跟着睡。图全是代码画的替身。
- 问它堵没堵用 `law.choked()`，问这会儿吼没吼用 `law.roaring()`。
- 小耳朵：被喷吹回这一层进来的那头，两只竖着听到下一声吼；连着 4 次，老鼠拽着她跑过去；拔了接头会从管子里吐出一样东西；淘叔挪到两只中间，塞着耳朵淘。
- 调节拍改 json，再跑 `python3 -B tools/drinker_players.py`、`python3 -B tools/ears_players.py`，规矩和脚本要一致。
- 物品加了 `wet_mud` 一袋稀泥，还没有小图。

### 2026-12-25 早 · Claude（octo-anim）· 主角换成穿大衣的章鱼，接进新画面（没开 Godot，没提交）
- 新画面里默认是她，`--old-octo` 换回老章鱼，旧画面还是老章鱼。碰撞、走多快、跳多高、躲多久一个数没动。
- `scripts/look_hero.gd` 管接 player 和别的脚本；`hero_body.gd` 只算六条触手怎么动；`hero_morph.gd` 算变身；`hero_legs / hero_coat / hero_climb.gdshader` 画在一张 184×150 的小画布上，`_spr` 拿这张画布当贴图，所以太阳、影子、倒影、飞碟都不用改；`hero_sun.gdshader` 是她自己的一份光。
- 图：`art/hero/hero.png`、`ball.png`，用 `python3 -B tools/hero_make.py` 从 `../云` 的原图做出来，要改去那边改。帽子像素的透明度是 254，着色器靠它认帽子，别把图重新存成别的格式。
- 别人的文件只加了几行：`main.gd` `_wear`、`air.gd` `_wear`、`sun.gd` `_body_mat`、`data/sun.json` 的「主角」。
- 验证：动作和变身的脚本翻成 Python 跑过、出图看过。没验：Godot 里的编译和运行、光、每帧花多少时间。`hide_selftest.gd`、`law_selftest.gd` 查的是老章鱼的帧号，跑它们要加 `--old-octo`。
- 还没专门动作、先顶着的：吊篮、绳子、被吸、被提着、偷东西蹲下、伸手拿、抬头看秤。凉窑压扁钻过去没做。

### 2026-12-25 早 · 显存 229 → 197 MB；风一阵一阵走过去；前景换层不变灰；赶集路的沙和七件新前景（没编译、没导入、没开 Godot、没自测、没提交）
- **远景按需读**：`backdrop.gd` 的 `wants()`，哪张快进画面才读哪张，原来整套 48 MB 一起读，集市那头现在 21 MB。`stream.back_state` 改成算出来的。
- **会晃的只存一张图**：新的 `scripts/sway.gd` 现画，`tools/swing.py` 只出零件。摊_花布 从 3014×91 变成 80×86。
- 凉沟竖着放图的距离 600 → 460：人在集市时不再留着沟里的远崖。
- **风**：和吹草的是同一阵，十到十六秒一回，从西往东走。画好七格的 31 件也跟着它。
- **前景换层**：挂着的往上提，立着的往下沉，不再半透明；过渡短的都放长到 40 格。
- 接了 sand-far 的近沙、石山，和 货堆、篷布、一筐瓜、石榴、鱼干、旧鼓、花盆，傍晚的暖橙裁紧了叠。`近沙高` 直接读它的 `天.json`。
- 三家的人挪开门口：小职员、写信的、老瘪（`world.json`）。
- 自测跟着改了 `front`、`fang`、`town` 三份，没跑。

### 2026-12-25 · Claude（sand-police）· 布叠、布上的影子、大秤那两袋、小耳朵编译
- `pickings.gd`：卖布的脚边一叠布，偷一次少一块（图 `art/newlook/areas/sand_ji_s2/props/布叠_*.png`）；布上的影子换成她当下那一格的轮廓，蹲下就沉下去（`pickings_cloth.gdshader`）。
- `big_scale.gd`：解闸绳那条路，盘上两袋倒之前滑下来滚到地上，不再一下不见。
- `ears.gd`：变量全写明类型，修三处推断不出类型的。都没编译。

### 2026-12-25 · Claude（sand-police）· 小耳朵第 1 轮
- 新 `scripts/ears.gd`、`data/ears.json`，由 `law.gd` 建：暗渠 x 2920～3470 上下两层各两只，只听不看，大喝水的吼的时候过；每层一只老鼠先演一遍。拔掉东头松了的接头，那一层就清掉，存 `qu_ear_low`、`qu_ear_high`。
- `law.gd` 加 `roaring()`：大喝水的是不是在吼，短井的梯子也用它。
- `tools/ears_players.py` 推三种玩家；`tools/roar_make.py` 合成吼声替身 `audio/sfx/drinker_roar.wav`，要导入。图全是代码画的替身。没编译，没在游戏里跑过。

### 2026-12-25 · Claude（sand-air）· 泥筐的明暗跟着它那层走
- `air.gd` 的 `_hang`：挂在「后一」那层上的泥筐，速度改成读 `touch.gd` 的 `_deep_at`，不再写死 (0.82, 1.0)。没编译。

### 2026-12-25 · Claude（sand-air）· 门第 4 轮：屋前的路、起跳进门
- `indoor.gdshader`：屋前那段路亮到房子两头不再一刀切，往外淡六档（`spill`）。
- `door.gd`：刚按了跳还没离地就进门，那一跳作废。
- 门怎么走：`door.gd`（进出屋）、`mouth.gd`（钻洞换地方），数据 `data/doors.json`，图 `art/newlook/doors.png`，都由 `云/tools/sand_town/门/装门.py 装` 出。**前墙、集市和暗渠几张底图从 `云/` 重出以后，要再跑一次它**，不然门洞会被盖掉。
- 没编译，没在游戏里跑过。集市五处井口和水窖后门的新图还没装。

### 2026-12-25 早 · 九处堵着的路接进游戏（没编译、没导入、没开 Godot、没自测、没提交）
- 一开始就堵着：大台阶的坯、绳梯、旧土洞、短井、深井盖、活板、粮包、沟底梯、老吊桥。按一下就通，动作当场放完，留下的东西一直在，写进存档。从堵着的那头按，东西晃一下、掉点渣，又回去。
- 图和动作全由 `tools/locks_make.py` 出，写法在 `docs/大地图_边走边加载.md`「堵着的路，从一边打通」。零件都是现成的图剪的，缺的图单子在交活里。
- `opens.gd`：放动作、出声音、叫镜头挪过去看（`main.gd` 的 `_cam_target`）。吊桥和沟底梯堵着时从 `hang.gd` 的 `things` 里拿走，放完还回去，`hang.gd` 没改。
- `area.gd`：堵着的路不算岔口、不挡别的路的墙；路口（`roads`）也认 `requires`。`sand_new.json` 的 `paths` 能写 `was`，把一条路中间插一个点。
- 坑壁洞口 ↔ 岔渠口那条路加了，等 `wet_wall`，现在没有东西能打开它，所以走不进去。
- 新存档一进来就少走很多路。想看全通的：自测默认全通；自己玩的旧存档里没有这九个名字，也会堵上。

### 2026-12-25 早 · 三处偷、飞碟抓到以后（没编译、没导入、没开 Godot、没自测、没提交）
- **三处偷** `scripts/pickings.gd`，`law.gd` 的 `_fly()` 建；一轮几秒、哪几秒看不见写在 `data/pickings.json`。在摊前选「偷」那一下问 `chance()`，传给 `steal_game.gd` 的 `first_attn`（0.95 / 0.75 / 0.45）。居民听它的靠 `resident.gd` 的 `lead()`。偷过一次记 `robbed_<谁>`，进存档，他会换一套防法。
- 摊前多一项「蹲下」（`player.duck`），只有早上、下午在卖布的那里有。
- 小物件可以写 `stock: [谁, 什么, 至少几件]`，摊主货不够就不摆（`town.gd`）。
- `world.json`：加了顶罐子的；没人要的鹅晌午、下午在菜摊边上。
- **大秤换图的钩子**：`big_scale.gd` 最底下 `_draw_kit()` 起。把 `云/art/sand_town/大秤/零件/` 拷成 `art/newlook/scale/` 再导入就换成图，没拷是色块。排队的人往西让，落地镜头也抖。没编译。
- **水窖后门**：图拷进来了；图不在的时候门不挡路。
- **三处偷第 2 轮**：顶罐子的从 x 108 搬到摊边，最久等 13 秒左右；`steal_game.gd` 的 `cue` 让包拉开头 1.8 秒看得出挑对没有；蹲下由 `law.gd` 的 `_may_duck()` 每帧管。鹅、顶罐子的、牲口市晌午那头牛写进 `tools/jishi_build.py`。
- **飞碟的光**：顶和墙的边外头虚着暗下去（`drone.gdshaderinc` 和 `tools/drone_look.py` 一起改的）。
- **警察**：晌午补两处，陶瓦镇的在车马店外走，集市西街有一对。
- **大秤**：走近时镜头抬 25 像素（`big_scale.gd` 的 `look_up()`，`law.gd` 加到镜头上）。
- **水窖后门**：`cellar_door.gd` 改成贴图，读 `art/newlook/cellar_door.png` 和 `.json`，图还没拷进来。
- **飞碟**：抓到以后在头顶停 1.5 秒，再灯灭 0.3 秒、亮着飞回去，路上照样抓；同一处连着第三次放她过去。数在 `drone.json` 的 `retry`。

### 2026-12-25 夜 · 主角换成大衣章鱼：只有样板，还没接（没改这边任何代码和图）
- 样板在 `../云/art/sand_town/主角/`。后来已经接进游戏，见上面同一天早上那条。
- 接的时候要做：碎瓦坡主层里画死的两只罐子剪出来放到人前面；算一张「太阳露出来几成」的表；触手别每帧用脚本一格格画（照代码估一帧 4～8 毫秒，没测）；留一个启动参数换回老章鱼。
- 她站直 66 格，凉了的窑里头（槐树下 x 1836～2430）净高只有 44～57，会露出窑顶；15 间屋的楼下或单层矮 2 格。

### 2026-12-25 夜 · 飞碟、大秤、水窖后门（没编译、没导入、没开 Godot、没自测、没提交）
只有新画面、主角会躲的时候才有；`--nopatrol`、`--lawtest…`、`--nodrone` 都不放，路是通的。三样都由 `scripts/law.gd` 的 `_fly()` 建。设计 → `云/docs/砂岩星球/玩法_第一段.md`；数 → `data/drone.json`（`tools/drone_data.py` 从设计稿抄，别手改，设计改了再跑一次）。
- **飞碟** `scripts/drone.gd`：赶集路上空来回飞。光里不动 1.5 秒、在动 0.35 秒看见；捞起来放回上一个躲的地方，约 2.1 秒还手，偷来的不扣。
- **压迫感**：长相和轻重全在 `data/drone_look.json`，着色器 `drone_beam`、`drone_air`、`drone.gdshaderinc`。有多近是一个数 `main.air.press`（0～1，只有飞碟写），灯、长影子、前景的布、路人、居民、环境声自己去读；是 0 的时候和原来一样。改样子先用 `tools/drone_look.py` 拼动图看，它和游戏里算法一样，改一边要改另一边。
- **大秤** `scripts/big_scale.gd`：堵在牌坊。两种清法（水嘴灌缸、松闸绳），最后同一段倒下来；存档只看 `ji_scale_gone`。现在全是色块，每样画在自己的函数里，等图一样样换。残骸顶能踩：`sand_new.json` 的 `sand_ji_s1` 加了一条平台，`bare: true` = 没开的时候也不立墙（`area.gd` 认这个词）。
- **卖水的** `water_seller`：把手 `tap_handle` 能买、能偷、能拿陶罐换（`economy.json` 的 `swaps`，摊前菜单多一项「给」）。台词 `stall_talk.json`、偷窃问答 `steal_talk_sand.json` 都是建议稿，等作者改。
- **水窖后门** `scripts/cellar_door.gd`：从集市那头拔门闩，暗渠那头只说「从里头闩着」。
- **第 2 轮**：机身近了沉下来、停住盯她，灯照在地上的快慢不变（规矩只看 `at`，机身画在 `eye`）；先压过来的大影子在 `drone_air.gdshader` 里；沙粒全在 `drone_dust.gdshader` 的顶点里算；她变成的东西有亮边（`drone_rim.gdshader`）。布和人停没停看 `air.hush`，不看 `press`。三种玩家闯飞碟：`tools/drone_players.py`。大秤要倒之前会等她走回来。5210 多了三只瓦罐（新图，要导入）。
- 别的脚本想往 `area.actions` 塞一件按 E 的事：写 `by: 自己`，`opens.gd` 会来问 `why_not()`、叫 `run()`。`crowd.gd` 的 `over` 换某一段的密度，`leave()` 让一段人排着队走开。
- 要重跑：`tools/ground_make.py`（多了一条平台）。

### 2026-12-25　吊着的东西会晃，傍晚前景的边有光（没开 Godot，没自测，还没导入）
- **会晃**：新画面里 36 件挂着的（灯笼、布、皮子、衣裳、棚布、四件前景）从图里抠出来算成几格，拴着的那行不动。哪几件、晃多少在 `tools/swing.py`，`tools/jing_make.py` 重跑时自己做，源图没动。会晃的图名字后面多了「_动」，不动的架子留在原名。来回经过一样的姿势只存一格，最挤的一屏 229 MB（线是 230）。
- **伞**：`jing_make.py` 的 `NUDGE` 让前景的伞往左挪 165 像素，弯把子不再和摊子的横梁钩在一起。
- **傍晚**：`scripts/air.gdshader` 的前景那支，朝太阳的亮边（红过 0.66 的像素）乘太阳底下的颜色，别处照旧乘「近」；`tools/town_map.py`、`tools/lianggou_look.py` 同步。
- 自测跟着改：`front_selftest.gd` 的格数照单子数，`town_selftest.gd` 的十九张摊子照层名数。都没跑。
- 没做的：茶馆的壶牌、小伞要先补绳；粮袋、鸟笼、旧货布的小旗还不动；五间屋的进出等新门进来再看。

### 2026-12-25 夜 · 吊篮从零重做，交一个样板（样板已通过，12-25 早接进游戏，见上面）
- 新脚本 `scripts/lift.gd`、数据 `data/lift.json`：水罐当配重，自己一上一下运货；看水罐高低和水剩多少跳进去，坐着走。板头底下两扇草席帘子，筐过去时让开、过完弹平，跳空了落在上面爬回来；筐不在就拉红拉手叫它，最多等五秒（第 3 轮改的）。
- `tools/lift_sim.py`（不开 Godot 出静图、动图、「查」）和 `tools/lift_paint.py`。手感在这里调，`lift.gd` 一段段照着翻的，改一边要改另一边。
- 帘子和小兜接在 `hang.gd` 的吊桥上（`lift.gd` 里的 `Mat`、`Wing`）；`hang.gd`、`lianggou.gd` 都没动。
- 图和怎么接：`云/art/sand_town/凉沟/吊篮/`，先看里面的 `接入说明.md`。跑过「查」：都对；没跑任何自测。

### 2026-12-25 夜 · 凉沟的吊桥、梯子、码头板接进游戏了（没编译、没导入、没开 Godot、没提交）
- `scripts/lianggou.gd` 的 `_build_hang()` 建 `scripts/hang.gd`；主层图里已经抠掉它们，**停着的样子也由 hang.gd 画**。换图：云/tools/sand_town/凉沟/拆桥.py → `tools/lianggou_make.py` → `云/tools/sand_town/凉沟/傍晚.py 灯` → `tools/lianggou_dusk.py` → `tools/ground_make.py` → 导入。
- 桥和码头板重新画过（板子有厚度、各不同；桥头加了拴扶手的桩）。居民踩上去也动，由 hang.gd 自己找人，别的脚本不用改。
- `tools/hang_rest.py`：给看图、量地面的工具拿「停着的样子」。凉沟里要整张地面的工具都从这儿拿，别只读 main.png。

### 2026-12-25 夜 · 接新图：集市前景和后排、五间屋、陶家、高风车和木架（没开 Godot、没导入、没提交）
- 集市前景换成八件新画的：一筐瓜、伞、挂着的席子重画，旧鼓、石榴、花盆、辣椒蒜、鱼干是新的；平色的大罐、歪柱、筐、篷布、粗柱拿掉。后排八段重出，多了高风车和东口木架（只是看的，不能踩）。
- 屋里：布庄、糖铺、罐子铺、客栈、菜铺；陶家的屋身、前墙和窗光；糖铺的灯照得大一圈。
- 同一次重跑也带进了远处那批：近沙（晌午和傍晚）、后一、后二、木滑槽和木斗、远坡、四只风筝；`沙尘_集` 删了。`查视差.py` 没毛病。
- `newlook_art.py` 核对位置时不算斜坡上往下沉的几像素；`src_check.py` 认得换掉的五件旧前景。地面高低表重算过，只有陶家脚下四段颜色变了。
- 查过：悬空 0 件；前景的淡出规矩 57 件都对；镇上、集市、暗渠的源图没有过期的；跟着镜头读的大图同时最多 43 MB，和接之前比全部图只多 3 MB。
- **没接**：18 个路人（要重画）。凉沟三张 `main.png` 是 sand-touch 接吊桥改的，不在这一批。

### 2026-12-25 夜 · 突然变化清一遍（没开 Godot、没自测）
- **前景一跳就闪没**：28 件前景按镜头高度淡，过渡只有十几二十像素，可是原地跳一下镜头就抬 41 像素，于是整件闪没又闪回来。改成看她最后站稳的那层地（`stream.gd` 的 `_hold`），换层用半秒淡；跳的那一下贴住屏幕的边（`_stick`）。
- 给警察的脸让开：0.2 秒改成 0.45 秒，提前 18 像素。
- 路人从她在的那栋屋前面走过：原来到边上一下子没了，改成 24 像素里慢慢淡（`crowd.gd` 的 `_past`）。
- 沙墙：从房顶上看会在坡后面凭空多一条。改成从屏幕底下自己升起来、落下去（`sky.gd` 的 `beyond`）。远处的小集市 26 像素淡完，放宽到 230。
- 查过没事的：小集市和河谷在 4940 换、天在 4500 换，每条路每个高度沙都盖得严严的，一个像素都不跳。
- 自测里「天的几层左右盖满」会误报沙墙和近沙（它们不满一屏，两头斜着升落）：改成查图边露没露出来，前面的层整条挡死才算对（`town_selftest.gd`，没跑）。按最后的数另算过，自测会走到的和她走得到的镜头都露 0 格。

### 2026-12-25 夜 · 远近层的速度全走一遍（没开 Godot、没自测、没提交）
- 尘河 .12→.065，沙墙 .036/.05→.069/.06，近沙 .40/.20→.50/.30；沙尘在镜头 x 4940 和小集市一起收掉，河谷后头就没有比它快的了；`沙尘_集` 从头到尾一格都露不出来，拿掉；沙墙冒头那下从 0 格长出来。凉沟的飞絮挪到地后面。
- 木滑槽的槽头接了一只倒碎瓦的木斗，斗脚站在窑顶上。
- 查速度的脚本：`云/tools/sand_town/把关/查视差.py`，十几秒，不开 Godot。整张表和「换图藏在哪」在 `云/art/sand_town/背景/逆光/接入说明.md`「视差」。
- **等导入**（重跑 `jing_make.py`）：近沙的新图新速度、木滑槽和木斗、风筝和牵线的人、`后二`、`后一`。导入前近沙还是旧速度，`查视差.py` 会报 4 处，都是它。
- 验证：按导入以后的数，`查视差.py` 没毛病；十二屏加暗渠地上八屏拼图看过。
- 改了 `tools/jing_make.py`、`tools/town_map.py`、`tools/lianggou_make.py`（飞絮一个数）、`data/sky.json`、`data/maps/sand_jing.json`、`data/maps/sand_lg.json`（飞絮一个数）；`town_selftest.gd` 里背景层数 22 → 21，没跑过。

### 2026-12-25 · 吊桥、梯子、码头木板踩上去会动：凉沟样板（没接进游戏、没开 Godot、没提交）
- 作者：「经典吊桥问题，这种最好才上去会有物理效果，会震动，那每根绳子不应该是直接画死的，包括之前的梯子，木板，都得改。」先做截图里那座桥、旁边两架木梯和一架绳梯、盆码头。
- 新文件：`scripts/hang.gd`（游戏里用的，还没接）、`data/hang.json`（手感的数）、`tools/hang_sim.py`（同一套算法的模拟，出动图和检查）。两边的算法一一对应，改一边要改另一边。
- 动图和拆好的图在 `云/art/sand_town/凉沟/踩上去会动/`，看里面的 `说明.md`。现有脚本一个没动。
- 验证（`python3 tools/hang_sim.py 查`，全过）：停着时和原画一个像素不差；脚一直在板面上；绳不断、不变粗细；桥 1 秒左右、绳梯不到 2 秒静下来；乱跑乱跳一分钟、桥上再加三个居民都不炸。
- 没验证：`hang.gd` 能不能编译、一帧花多少时间、接进去以后的样子。等作者看过动图再接、再铺开。

### 2026-12-25 · 黑道两头的切换重做，斜坡上的东西不再悬空（没开 Godot、没自测）
- **黑道东口**：洞里镜头最右停在图的边上（沟 x 520），没有空黑了。快到门帘镜头就往外滑，只跟着人的 x 走，停下就停、退回去按原路倒着走。洞外先亮得发白，走过门帘 0.9 秒收回正常，洞里反过来黑下去；她在门口是逆光的剪影。平黑揭开那套删了。
- **黑道西口**：洞外的崖改到她后面（原来盖在她前面，会把她竖着切掉半边），一边淡一边暗。身后的崖跟着暗，洞口的光往里照一百多像素。直边用照着崖缝描的厚边盖住。
- 数全在 `data/maps/lg_mouth.json`（手改，注释写在开头），明暗在 `scripts/cave_eyes.gdshader`，代码在 `lianggou.gd`「黑道两头」那段。`sand_lg.json` 里的 veil 去掉了，`lianggou_make.py` 一起改了。预览：`tools/lianggou_look.py 图 0 0 --跟 --脚 x y --掀 几成 --崖 几成`。
- **斜坡上的东西**：新检查 `tools/float_check.py`，东西的底边和画出来的路面一列一列比，人、摊子、集市的货、凉沟单摆的、前景都算。**以后摆东西、改路面都要跑**，有悬空就退出 1。原来差 2 像素以上的有 16 件（13 件小物件、两个人、一件是误报的碎光），现在 0。
- 小物件的改法：低的那头着地，高的那头埋进土，埋住的那截裁掉。`--写` 算好存进 `data/maps/sand_sink.json`（19 件，只管新画面），`worldmap.gd` 的 `_sunk` 挪、`town.gd` 的 `_buried` 裁。变成它用的还是整张图，她的伪装本来就一列一列跟着坡走。被碰走、挪走以后整张都露出来。
- 绳姨傍晚挪到歇脚屋前面的平地，下午往下站 3 像素（`people.gd` 多认一个 lift）。
- 全星球别的切换口过了一遍：除了集市老桥两头桥面土和崖硬接（归重画老桥那件），都没有竖直边和露空。表和要画的图在共享笔记 `切换和悬空_给sand-land的单子.md`。
- 改前改后：`../云/art/sand_town/定调一屏/切换/`。没在游戏里看过，`lg_selftest.gd` 的黑道口那段照新的改了、没跑。

### 2026-12-25 · Claude（sand-far）· 窑坡往下走的视差改对，那一屏的轮廓分开

- `后二`、`后一` 竖着也慢下来（.50、.70，原来写死 1），横速改成 .78、.88，不再比后面的近坡慢。土房和砖堆不跟着地一起冲了，坡底看得见远处的集市。
- 土房和砖堆往右 120、往下 10，裂石山整个露出来。
- 上面这些只动代码和数据，**重开就能看**：`stream.gd`（`_wide_at`）、`touch.gd`（吊着的泥筐跟着走）、`sand_jing.json`、`touch_suiwapo_new.json`，还有 `jing_make.py`、`touch_make.py`、`town_map.py`。
- 木滑槽从「后一」里拆出来放回主层，不再从柱子上滑开。**导入前游戏里它还是歪的。** `jing_make.py` 已经接好，`sand_jing.json` 里先没写，免得缺图。
- 改图的部分只放在 `云/`，**没进 `cloud_steam/art`**：滑槽单独一张，风筝线有人牵着了（三个外星居民、一根木桩），土房断口的白点连成一条线。要重跑 `jing_make.py` 再导入。
- 整张速度表、换了哪几张图：`云/art/sand_town/背景/逆光/接入说明.md`「视差」。改前改后：`云/art/sand_town/定调一屏/视差/`。
- 没开 Godot，没跑自测，没提交。

### 2026-12-25 · Claude（sand-air）· 进屋以后屋外压暗，镜头往屋子中心收（没开 Godot，等重开游戏看）

- 作者：「进屋后能不能让外边变黑一点，感觉进屋的效果远不如森林的好」。只有新画面有，旧画面不变，没加图片，不用重新导入。
- 新的 `scripts/indoor.gd`、`indoor.gdshader`：最上面盖一张一屏大的片，只乘颜色，屋里那块照「室内」那张图空出来。屋外剩两成多，深暖褐；傍晚剩三成。墙的剖面和屋檐分四档暗下去，天上不留边。不在屋里就不画。
- 陶家、泉眼那间、大窑外头本来就黑，只压 0.55、0.6、0.8 成（`SOFT`）。
- 压几成只看门开了几成（`town.gd` 的 `open`，和前墙同一个数），所以折返、上屋顶、从一栋进另一栋、同一栋换房间都是连着的。出门、上屋顶那不到半秒，片照她的轮廓空着，她不跟着暗。
- 屋外的警察提亮 2.2 倍再压，看得出在哪；他和居民从开着的屋子跟前走过时自己压暗，不会像站在屋里。
- 镜头：`town.gd` 的 `lean()`，横着往屋子正中收 0.55，和森林树屋一样；大窑比一屏宽，不收。`area.cam_at`、`main._cam_at` 多了一个 `dx`，不写就和原来一样。
- 样子：`../云/art/sand_town/定调一屏/进屋/对照.png`，三十一栋都拍了。是拿真的着色器离屏画的。
- 没验的：GDScript 没在 Godot 里编过，进出的快慢、她和警察走动时的样子要在游戏里看。
- 要调：多暗改 `indoor.gd` 的 `DARK`、`DUSK`，警察多亮改 `SEEN`，镜头收多少改 `town.gd` 的 `LEAN`。

### 2026-12-25 · Claude（sand-build）· 只按 ↑ 上到桥头会从桥和台阶中间掉下去

- 凉沟「东崖二台 → 吊桥东头」：自测报「停在 (10016,523)」，其实没有东西挡她，是在绕圈：快到桥头掉下去、落到一台、又走上来，数到最后一帧正好经过那儿。日志里的位置和速度只是**最后一帧**的，别当成一直停在那儿。
- 原因：自己走台阶快到头时会松劲刹车，那几帧 `update_forks` 把按着的 ↑ 当成「在岔口选上面那条」，离桥头还有十来像素就换到桥面，桥面比脚高太多，两条都踩不住。
- 改在 `player.gd` 的 `_move()`：自己走着台阶、松劲的那几帧（`going`），按着的 ↑ / ↓ 不拿去选岔口。边走边按左右选路的不变。集市「大台阶口」「茶馆台阶口」有几个起点也是这个毛病，一起好了。
- 没开 Godot：照 4.7.2 的物理源码把走路算了一遍，改之前和日志一模一样（位置、速度、离地 52 帧）；全地图台阶一万三千多趟，坏的从 44 趟降到 2 趟，剩的 2 趟是起点踩在旁边另一道更近的下坡上，不是毛病。真机没跑。

### 2026-12-25 · Claude（sand-air）· newlook 那 73 条是自测旧了，天不用补

- 白天镜头低到 456 往下，天的底边差画面最下面一两行，全被背景自己的远坡、近坡挡死：每个镜头位置都算过，露 0 格。**近坡、远坡的底边别改短、别挖洞**，集市桥底下就靠它们挡。
- `town_selftest.gd` 的 `_newlook()`：天底下差的那几行，改成查每一格有没有实层挡住；「人在集市里背景该放掉」改成到凉沟沟口才放掉，因为新背景已经铺到集市最东头。没重跑。

### 2026-12-25 · Claude（sand-build）· 只按 ↑ 上陡台阶会停在半腰

- **更正**：下面说的不是「东崖二台 → 吊桥东头」没走到的原因，真原因见上面「从桥和台阶中间掉下去」那条。
`player.gd` 是大家共用的，还没重跑。停住的原因是照代码推的，没在 Godot 里看到那几帧。
- `_steps()`：上陡台阶时身子会离地一帧两帧，原来一离地就当松了手；一帧地上一帧空中交替，速度就掉到 0。现在脚还在正走着的那道台阶边上就接着走；跳起来、按着 ↓ 穿下去照旧算离开。凉沟东崖二台 → 吊桥东头（坡 1.3）报的就是这个。
- 自测「没到」时多报速度和离地几帧。`lg_steps` 切成 `lg_steps0～1` 和 `lg_room`，台阶和梯子轮着分，一共九十一份。

### 2026-12-25 · Claude（sand-build）· 第三批自测报的错：查法旧了四处，走线补一处

还没重跑。
- **拉坯铺顶左 → 大台阶**：屋顶头挪过以后，起跳点跟着挪到 602。`_fresh`（`worldmap.gd`、`fresh.py`）里新画面写的 move，a、b、how 都一样的就盖掉旧的。
- **集市五个摊子**：开着、收了两张都在，四个时段正好轮流。自测按不带块名的名字找，所以找到 0 张；「旧摊子还叠着」那条因为同样的原因一直是空查，一起改了。
- **三个屋顶脚下没有画**：图的上沿和走线差 0 像素。新房子的屋檐画在「前墙」那张上，自测只看屋身。糖铺、布庄、菜铺以前是靠后面那排远房子混过去的。查法换成 `town_selftest.gd` 的 `footed()`，`fang` 也用它；用 Python 照同一条规则看过 60 条屋顶，没有空的。
- **暗渠露不露背景**（`view`）：新画面里暗渠上头本来就看得见天（`sand_new.json` 的 `back`），自测还按旧画面查。
- **`zha_under` 走进光里**：太阳光管的块里改问 `sun.in_beam()`，光外该是假、光里该是真。

### 2026-12-25 · Claude（sand-build）· 第一轮自测报的错：凉沟三处走不通、拉坯铺屋顶

都还没重跑。
- **死胡同的挡墙**（`area.gd`）：墙一律 90 高，凉沟三处从上面那条路里穿过去，上面的人也给挡住。新加 `_headroom()`：头上有别的路横过去，墙就只到那条路底下 2 像素。旧画面里离得近的只有晒场台阶口一处，只会变矮不会变高。
- **拉坯铺新屋顶**（`sand_new.json`）：左头 594 挪到 602。原来离大台阶只有 3 像素，站在那儿往右走会被台阶带到上街去。`ground_new.json` 跟着重出。
- **小台三左 ↔ 石坎三口**：上去是往左跳过一条缝，数据里算成了原地往上跳；回来改成站在台阶上按着 ↓ 跳、穿下来。改在 `lianggou_make.py`，`sand_lg_di/walk.json` 照同一套规则改的（没重跑脚本，免得拷进新图），对过一致。
- **凉沟远景**（`lianggou.gd`）：滚到画面外头的不再摆出来，也就不会算成缺图。
- 自测改的：晌午不亮的灯和傍晚的屋里不算「没出来」；`fang` 的长梯名字补上块名；`zha` 的 `tub` 在用它的函数里声明；`zha_under` 站在太阳光管的块里只查没被再压暗；`lg_walk` 切成 `lg_walk0～2` 和 `lg_steps`，一共八十九份。

### 2026-12-25 · Claude（sand-air）· 太阳光的着色器编不过，修了

- `sun.gdshaderinc` 的 `plain_at()`：for 的条件不能拿 `float(…)` 这种类型名开头，Godot 会当成在声明变量。换成 `i < int(plain_grounds) - 1`，结果一样。显卡直接编没这毛病，所以离屏画的时候没发现。
- 其余 19 个着色器扫过，没有第二处。改完**还没在 Godot 里重跑**。
- `zha_under` 的「走进光里人没变亮」是自测还在量 `modulate`；填好太阳光的块里人归着色器照，`modulate` 固定是 1。离屏画过，光外 77、光里 123。

### 2026-12-25 · Claude（sand-build）· 第三轮前景接进来；没编译过的脚本从头读了一遍；测试单重排

- **前景**：`件/` 和 `接入_wide.json` 整个重拷，57 件（招牌去掉，撑木从老窑挪到暗渠）。`jing_make.py` 的 `MOVE` 清空，可以直接跑了。凉沟沟口、半腰的近前景和傍晚跟着重出。
- `docs/源图核对.md` 重出，包括这轮 21 张地面：没有过期的。最挤处 215 MB，没变。
- **读脚本**：12-24 20:25 那次导入以后写的、改的都读了。`lianggou.gd` 一处循环变量和参数重名，会让整个工程编不过，改了；`i.set` 改成 `i["set"]`。
  自测里五处旧数会误报，改了：镇上光柱 3 张、照着光的小物件 13 件、染布不数前景那匹、前景换两个站的地方、暗渠底下看见的张数。
- `docs/等着测的.md` 整份重排：十步，每步限多久、报错先看哪；最底下加了「最可能出错的地方」。
- 没改的：翻倒的车和暗渠撑木上垂着的绳圈看着像绞索，等 sand-things 改源图。
- 导入成功后第一次编译报错：`lianggou.gd:208` 的 `var cam := area.origin - at` 推不出类型，已写明 `Vector2`。所有脚本的 `:=` 都推了一遍类型，没有别的同类错。
- 作者说了「去测试」，图和数据从这儿冻结：测完以前别跑会从 `云/` 重出图的脚本。sand-houses 新交的集市前景和后排没接，写在测试单第 1 步。
- 没导入、没在 Godot 里跑过。

### 2026-12-25 · Claude（sand-build）· 镇上的地面图重接

- 重拷 9 张：槐树下、镇西、窑坡的 main 和 cliff，土坑三块的 main。和源图一格不差，轮廓没变。
- 太阳光和傍晚的光斑照新图重出过，一张没变；`data/ground_new.json` 重量过。
- 只拼屏看过，没导入、没在 Godot 里跑过。

### 2026-12-25 · Claude（sand-build）· 集市的地面图重接

- 重拷 12 张：集市十块的 main、`sand_ji_x4` 的 cliff（桥洞后头多了一副拆了一半的船架）、`sand_lan_dong` 的 main（集市最东头的竖缝没了）。水窖的拱顶现在一跨一跨。
- main 的轮廓一格没变，能走的地面高低没变；`data/ground_new.json` 重量过，只是脚下的颜色跟着新图换了。游戏里没有哪儿记着洞顶的高度，不用改。
- 只拼屏看过，没导入、没在 Godot 里跑过。

### 2026-12-25 · Claude（sand-build）· 集市的摊子和小物件、四个外星居民、傍晚井口的光

- **集市小物件**：桥底下 13 个摊子、96 件小物件换成新图（`云/art/sand_town/逆光/集市小件/`），摊子的位置照新图挪。五个摊子多了收摊的样子，写在 `sand_new.json` 的 `more`，没写进 `walk.json`：旧画面没有这五张图，写进去旧画面会缺图。能变、能躲的 96 件图的大小和位置和原来一样。
- **四个外星居民**：焦叔、缸婆、蒸姨、豆子。蒸姨挪到 287、朝左。谷底也有豆子和缸婆，新图是逆光的深褐色，放在谷底冷紫的清晨里像贴上去的，所以谷底先留旧人形（`art/patrol/sand_kid_old`、`sand_counter_old`，等谷底的人也换了就删）。
- **集市那把大伞**：淡入的高度正好卡在街面上，一直停在半透明。改成下到桥底才淡掉。
- **赶集路尽头的小集市**：起沙晚了，沙上头漂着一截塔顶。沙改成 4540 起、4720 就盖过塔，也不再左右翻。
- **傍晚井口的光**：光柱在游戏里本来就会变橙，是拼图脚本没算；但它落在地上、水上的那块亮是画死的，游戏里也还是晌午的白，这次修了。`tools/town_map.py` 的傍晚现在和游戏一样算（地底下和街上乘的不一样）。
- 没导入、没在 Godot 里跑过，GDScript 只核过括号。要测的写进了 `docs/等着测的.md`。

### 2026-12-25 · Claude（sand-build）· 打磨第二轮的地面和屋里合进新画面

- **地面**：重拷 17 张 main、cliff（镇上七块、暗渠四块、集市 `sand_ji_x1`），四张近岸重裁。下街后面的崖不再是一条条横纹；镇41、渠17 的洞顶换了形状；渠边的石头和坡接得上了；赶集路接集市的土色接直了。
- **屋里和后层**：瓦匠家、粮水铺、歇脚屋的屋里（屋顶破口没了，光从后墙的窗、砖花和水窖来），歇脚屋的长凳，竹架、拉坯铺后头的小门和衣裳，屋顶后面那排。`竹架_后` 的位置往左 6 格，`jing_make.py` 自己量的。
- **查过**：高低表重量了，只有上街下窑口那段台阶每级的边挪了几格，不影响踩；全图走线没有新空的。改前改后并排看了九屏，接缝没有露。最挤的地方还是 215 MB。源图核对 0 张过期。没导入、没测。

### 2026-12-25 · Claude（sand-build）· 集市整个接进新画面：老桥、十一栋房子、摊子、棚顶、后排、前景

- **桥和地面**：十块全换。远处换成桥洞后头的河谷和过桥断开的两张坡；街往上爬 83 像素，远处的山跟着补（`sky.gd` 的 `rise()`）。
- **房子**：糖铺、布庄、罐子铺、敲鼓的家、客栈、菜铺、粮行、写信的、药铺、老瘪的棚、茶馆，外墙、屋里、屋里的光都有了。被桥挡住的地方拷进来时抠掉。
- **摊子、棚、后排**：走 `stream.gd` 的跨块大图，多了 `when` `dusk` `stand` 三种写法。旧摊子用 `sand_new.json` 的 `hide` 藏起来。傍晚后排照 sand-houses 的数乘，点着的灯笼不乘。
- **远处的小集市**：原来镜头 5180 才收，和真集市的停车棚（4967 露出来）同框了两百多像素。改成 4940 收，沙提前到 4600 起；河谷同一刻换上来。算过，换的时候一个点都不露。
- **太阳光**：`sun_bake.py` 每栋房子都核对文件夹，拿错重名的就停。集市只登记了屋里的光，街上的长影子还没有，归 sand-light。
- **查过**：集市 173 条走线两万多列，脚下没画的 0 处；最挤的地方 215 MB（镜头 7620, −245），上次 207；去掉人和没换图的小物件，拼的画面和验收过的样张比了五屏，差不到万分之五。源图核对没有说不清的。
- **还是旧图**：集市有 117 张小物件没有新图，多在河床、木廊和两头的棚底下，其中 13 个是摊子（剃头、糖水、写信、木廊的面、牲口、草药、补鞋、鸟笼、旧货两处、缝补、船上拆的、街上一块布）。
- 新文件 `tools/jishi_art.py`。自测改了 `newlook`、`front`、`ji_market`、`newground`。**没导入，GDScript 一次没跑过**，只查过括号。

### 2026-12-25 · Claude（sand-build）· 第三轮打磨合图：新天、前景全开、凉沟屋里的傍晚

- **天**：重跑 `jing_make.py`，尘河的云加宽走快、赶集路的沙墙和几团沙光、`影浓` 新数（x 4040～4940）都进了 `data/sky.json`。没改代码。
- **前景**：十二段全接，50 件（原来 17 件）。旧的「最前」剪影和土坑那块自己的 `front.png` 都让开了。照真镜头沿每条路算过：走路最久被挡过半 0.48 秒，站着不超过三成。为这个把滑轮架、龙舌兰、水车各挪了 10 像素；窑口抬高 10，因为源图上沿是切平的。都写在 `jing_make.py` 的 `MOVE`。
- **凉沟**：重跑 `lianggou_make.py`；葱家、姐妹家、姥姥家的傍晚接上了（`lianggou_dusk.py`、`lianggou.gd` 的 `_build_small()`、`_home()`）。白天桌上的葱是画在桌子里的，傍晚那两张也拼成一张。
- **内存**：最挤的地方 207 MB，在集市那头，上次 201。多的是凉沟傍晚的图和新背景，那儿没有新前景。
- **集市的药铺和龙窑重名**，都叫 `yao`，龙窑的源图被盖掉过一次，sand-houses 已恢复，药铺的图改放 `成品/药铺_yao/`。游戏里两间在不同的块，不撞。`newlook_art.py`、`src_check.py` 认得这个名字了，位置对不上的房子一张不拷。
- 自测：`front` 认十二段、多看七个块；`lg` 的 `_evening()` 加三家屋里。`docs/等着测的.md` 整份重排过，照着从上到下做。
- **没导入，GDScript 一次没跑过**，只查过括号。集市的老桥没接，等房子和棚子一起。

### 2026-12-25 · Claude（sand-air）· 赶集路的影子晚一屏再淡，核了一遍

- sand-far 把 `影浓` 改成 4040 起淡、4440～4560 剩一成半、4940 回来。代码都从 `data/sky.json` 读，只有 `docs/太阳光.md` 抄着旧数，改了。**`data/sky.json` 还是旧的，等 sand-build 重跑 `tools/jing_make.py` 才换。**
- 照新数算过：光的方向每 4 像素最多挪 3.2（自测门槛 4）；镜头 4500 换天那一刻沙墙还是整屏盖满；沙墙轮廓一格没变，近沙照旧。罐子、柴堆、板车的影子浓了以后拼屏看过，方向没问题。没导入、没跑。

### 2026-12-25 · Claude（sand-build）· 凉沟的傍晚接上了；人在屋里抓不到屋外的梯子

- **凉沟傍晚**：每层乘自己的颜色，跟着镜头高低慢慢变；崖缝那张天、码头外的天换成傍晚的，七秒里叠着淡过去，换完放掉白天那张；十块灯和窗亮起来，进了那间屋跟着前墙淡。走出凉沟（往西进暗渠、坐筐往下）慢慢换回镇上的颜色。
  - 新文件：`tools/lianggou_dusk.py`、`data/maps/sand_lg_dusk.json`、`art/newlook/lianggou_dusk/`（12 张，4.1 MB）。画的人改了傍晚只重跑这一支，白天的图不碰。
  - 改了 `lianggou.gd`（`dusk()` 那一节）和 `air.gd`（`_tint()`，那四个颜色从 `_push()` 里挪出来）。泉眼的木盆以前傍晚不变暗，一起补了。
  - 看一屏：`tools/lianggou_look.py … --晚 1`。十二屏和 sand-far 的预览逐像素比过，只差吊灯的火和水里的倒影那几个点。
- **瓦匠家的长梯**：`area.gd` 的 `ladder_at` 加了一条，人在屋里时，没写 `house` 的梯子一律抓不到。长梯在 `sand_new.json` 里加了 `fades`，进屋淡掉。整颗星球的梯子都对过，没有哪间屋靠屋外的梯子上屋顶；集市敲鼓的家右墙外那架有同样的毛病，一起好了。
- 自测：`fang` 加 `_outside_ladders()`，`lg` 加 `_evening()`。**没导入，GDScript 一次没跑过**，只查过括号。

### 2026-12-25 · Claude（sand-build）· 凉沟第三次的白天图，漂叶改成四组

- 重跑 `lianggou_make.py`：近崖的大石头和它的倒影、沟42、43 那面崖。大小位置、走线没动，查挡还是 0 步。
- 水道的漂叶从四组一模一样改成四组各不一样（`leaves.groups`），改了 `lianggou.gd` 的 `_draw_leaves()`、`lianggou_make.py`、`lianggou_look.py`。
- 傍晚的图也齐了（`云/art/sand_town/凉沟/傍晚/说明.md`），**没接**：等主对话点头，还要动 sand-light 的 `air.gd`。
- **没导入，没在 Godot 里跑过**，`_draw_leaves()` 只看过括号和预览。

### 2026-12-25 · Claude（sand-build）· 第一轮打磨的图全合进来了

- 凉沟重跑 `lianggou_make.py`：前景让开路、崖缝里的光、筐、鸽子、四间屋、水道、黑道。`云/tools/sand_town/凉沟/查挡.py` 查过，挡人 0 步。以前漏接的两盏吊灯（姥姥家、姐妹家门口）火光会闪了。
- 屋里：镇上十三间、暗渠三间都换了。暗渠屋里十件占位家具换成新图，`newlook_art.py` 现在先找 `成品/屋里的东西/`，屋里的家具不用在 `位置.json` 登记，位置照 walk.json。
- 面铺锅上的热气接上了，进屋跟着前墙收掉。凉了的窑灯从八盏变两盏，`sun_bake.py` 重跑过，只有这一栋的光变了。
- **瓦匠家靠墙的长梯没加进屋淡掉**：它没标属于哪栋，她在屋里走到右头（x 1013～1027，楼上楼下都行）按 ↑ 会爬上它，从屋顶出去；淡掉就成了爬看不见的梯子。要淡得先改 `area.gd` 的 `ladder_at`，让她在屋里时抓不到屋外的梯子。
- 新工具 `tools/src_check.py`：把出图脚本重跑一遍，查源图和游戏里的对不对得上，单子在 `docs/源图核对.md`。这次没有过期的，没接的都写了为什么。
- **没导入，没在 Godot 里跑过。** 测的时候多看两样：热气、吊灯。

### 2026-12-25 · Claude（sand-light）· 镇42 的光接到井口，画死的影子重烘

- sand-land 把镇42 那道土压暗了，光柱从地面的口子（y 408）一条直线接到坑底，斜度和宽窄照原来下半截。跨着碎瓦坡和土坑两块，补在 `tools/sun_beams.py`，`云/` 的原图没动。
- 照 `云/` 现在的图重跑了 `jing_make.py` 和 `sun_bake.py`：赶集路的罐子和板车影子、几块崖面换新。上一条说的「画完要再跑一遍」已经跑了。
- 走线、碰撞没动。**没导入，没在 Godot 里跑过**。

### 2026-12-25 · Claude（sand-build）· 打磨第一轮的尾巴：八张地面、赶集路的影子

- sand-land 又换了 8 张：cliff（槐树下、窑坡、土坑、暗渠 s3 和 x3）、main（槐树下、窑坡、土坑）；`art/jing/新/影_ganji.png` 也换了。只换图，走线、碰撞没动。
- 地面高低表重量过，只有三段台阶的踏面挪了一点（槐树下 4、10，窑坡 4）。
- **没导入，没在 Godot 里跑过。** `tools/sun_bake.py`（归 sand-light）要再跑一遍。

### 2026-12-25 · Claude（sand-build）· 打磨第一轮：地面、前景、小物件、凉沟重拷

- 只换图和摆法，走线、碰撞没动。地面是 sand-land 的（镇和暗渠的 main、cliff、upper，远山_东，暗渠三张近岸）；前景和小物件是 sand-things 的：镇上前景 28 件减到 17 件，槐树下 17 件小物件、标杆那几件压暗，竹架上挂的布换新（`jing_make.py` 认 `竹架_墙`）。
- 凉沟重跑了 `lianggou_make.py`：沟 y 2080 那条断口接上了，上半截的崖换新。菜筐绳子那头挂上了秤砣，筐下去它上来。
- `lianggou_look.py`：闸口的闸板以前没画出来，是工具的毛病，改好了，游戏里没这个问题。
- **没导入，没在 Godot 里跑过**，要测的还是 `docs/等着测的.md` 里那几份。
- 地面换了，`tools/sun_bake.py`（归 sand-light）要再跑一遍，影子才对得上。面铺的 `热气_动.png` 还没接。

### 2026-12-25 · Claude（sand-light）· 接上新的天，集市也有背景了，光柱补接头

- 新画面换成 sand-far 的天：镇上尘河，土坑到赶集路起沙，集市高台。走法、傍晚都照 `云/art/sand_town/背景/天/说明.md`，数在 `data/sky.json`，代码是新的 `scripts/sky.gd`、`sky.gdshader`。背景一直画到集市最东头（镜头 x 10360），以前走到 5000 就换回旧远景。
- 旧的一圈圈的天、云丝、光晕、`sun_sky.gdshader` 都删了。
- 影子、亮边跟着新太阳。赶集路漫天沙时长影子淡到一成半，画在地上的影子一起淡。
- 赶集路尽头会同时看见两座集市：远处小的那座裁成单独一层，近处起一道沙盖住它，盖严了才收掉（镜头 x 5180）。往回走也一样。
- 光柱只补接头（`tools/sun_beams.py`）：镇10、36、37 井口那一折，镇39 断在半空的顶，镇38 灯的硬圈，镇33 石阶右边那块不知哪来的光去掉。`云/` 的原图没动。
- **没导入，没在 Godot 里跑过**，要测的在 `docs/等着测的.md`。画死在崖面里的影子要改的，单子给了 sand-land。
- `云/` 里前景、地面、房子当时正有人在重画，这次的 `art/jing`、`art/sun` 是照提交 79be68b7 的底图出的。他们画完要再跑一遍 `jing_make.py` 和 `sun_bake.py`。

### 2026-12-24 · Claude（sand-build）· 打磨第一轮：地面、暗渠近岸、下街六栋的新图

- 只换图，走线、碰撞、尺寸没动。sand-land 的 15 张 main、8 张 cliff；暗渠 x2、x3、x4 的近岸（框变大，多了盖住水头直边的土石坡）。
- 房子那边压好的也一起进来了（重跑脚本自动拷的）：面铺、缸婆家、拉坯铺、瓦匠家、漂姐家、银行，还有后排和街后几张。
- `ground_new.json` 只有采样的颜色变了。**没导入，没在 Godot 里跑过**。
- 还没接：面铺的 `热气_动.png`（八格，叠在前景前面，进屋一起收）。

### 2026-12-24 · Claude（sand-build）· 新画面：凉沟接进来了

- 四块 `sand_lg_kou / yao / di / an`（沟口、半腰、沟底、暗渠来的两条道），只有新画面有。旧画面水闸那头照旧堵着。**没导入，没在 Godot 里跑过**，新脚本编不编得过也还不知道。
- 能走的一圈：渠头上面的崖缝 → 黑道 → 出口台 → 沟口 / 沟底 → 泉眼 → 水道 → 绞盘，摇开 7 号水闸 → 渠头。没开闸时底下那条走不过去，先走黑道。
- 会动的都在 `scripts/lianggou.gd`：慢的远处、泉眼的水和倒影、绞盘、灯、漂叶、门帘、前景、菜筐。图和数由 `tools/lianggou_make.py` 从 `云/` 出，写在 `data/maps/sand_lg.json`；`云/` 改了图就重跑它，再跑 `tools/ground_make.py`。
- 摇绞盘（按 E）叫 `sluice.pull()`，沟里的水照 `[1,1,2,3,3,4,5,6,6,7]` 一拍一拍落，和闸那边同时到底。
- 黑道钻出来：外头先全黑，过了门帘 0.45 秒掀开，镜头趁这会儿滑 240 像素，退回去再盖上。传送、进星球不滑。
- 木盆：泉眼那只和暗渠共用一条水路。闸关着漂到闸前停住、人下来；开了一路漂到陶瓦镇底下。
- 菜筐（4 号捷径）：松刹车倒空，以后在码头头上、鼓楼顶按 ↑ 坐，筐在另一头先叫过来，半路 ↑ / ↓ 掉头。做成坐的东西，不是走线里的升降梯。
- 渠头以前往东多接的 260 像素去掉了（现在那儿是凉沟），`art/jing/新/渠/` 少了 5 张图。
- 太阳光没开：这四块在 `data/sun/` 里没填，自动不开，不用另外写。居民、傍晚的灯、鸽子、大缸传送没做。
- 看一屏：`python3 -B tools/lianggou_look.py 出图.png 镜头x 镜头y`（沟坐标），`--开` 闸开了、`--筐 N` 筐下去多少、`--掀` 黑道掀几成、`--屋 id`、`--镇` 垫上镇子。露底的地方是洋红，会数出来。
- 自测新加 `lg`、`lg_walk`，一共八十六份；`zha`、`zha_under` 照新木盆改了。
- 图的问题，要画的那边重出：半腰和沟底在沟 y 2080 那条线上对不上（x 2210 往右，码头顶上），上面是褐色石头，下面是红石头和给切平的叶子。`出半腰.py` 用的是 `di.npz`，沟底出图用的是后来改过的 `pu.npz`，多半是这个原因。
- 图里没有：秤砣绳底下的石头，只画了绳。

### 2026-12-24 · Claude（sand-light）· 新画面：太阳光按块默认打开，16 栋新房子的窗和灯登记了

- 开新画面就有太阳光，不用再加 `--sun`；`--nosun` 关掉对比。陶瓦镇、赶集路、暗渠开了，集市 10 块没填，照原来的画法。旧画面没动。
- 走进没填的块前 60 像素，身上的明暗、亮边、影子慢慢换过去，不跳。以后在 `data/sun/taowa.json` 填一块就多开一块；想先关掉哪块写 `"先别开": true`。
- 光柱、开闸的光、暗渠里人的明暗，改成问 `air.sun_at(哪里)` 归谁管，不会两边都画或者都不画。暗渠 10 张光柱图逐像素比过，不叠两层。
- 陶瓦镇 13 栋、暗渠 3 栋的窗、门口、灯照 `成品/<id>/说明.json` 自动登记，名字改成「块/屋」（两处都有 gang）。傍晚只有靠着灯的窗亮。水闸的光换成新图 `开闸光.png`。暗渠上头太阳的位置和背景对齐了。
- 居民可以每人两张图：`<名>_素.png` 放进来就自动认，`tools/pack_sheets.py` 会一起拷。图还没接；路人还不认。
- 天和远景整颗星球一套，所以集市傍晚的天也会变成傍晚。
- 自测：写了没跑，也没导入，单子在 `docs/等着测的.md`。只用 Python 离屏把着色器画了几屏看过。

### 2026-12-24 · Claude（sand-build）· 新画面：上街五栋、车马店、歇脚屋、淘渠人家、晒场染布

- 八栋换成新图，走线、门、梯子都没变。陶瓦镇和暗渠的房子到这里全换完了，旧画面没动。
- 上街墙根的东西换成新的（挂在旧墙上的剪掉了），按房子切开，进哪栋哪栋的淡。`车马店_墙`、`车马店_影` 和上街几张旧影子留给旧画面。屋脊上两只鸽子挪到矮烟囱口和银行棚下的罐子上。
- 晒场染布换成七匹，会晃：上沿不动，越往下摆得越多，七格是 `tools/jing_make.py` 从一张图错行做的；半干那匹少晃一半。绳和杆不动。
- 淘家窗里的灯一天到晚亮。`云/` 只读，`暗渠.json` 里那盏还写着只有傍晚，是 `tools/anqu_new.py` 出数时改的，旧画面还是傍晚才亮。
- 自测：`fang` 加了染布和上街墙根，`zha` 加了淘家的灯；`newground` 数光柱、查旧影子的两条改成不算暗渠，不然会误报。**都没跑过**，也没导入。
- 没做：暗渠三间屋里的家具（茶铺的桌凳罐、歇脚屋的水罐长凳、淘家的水缸灶桌被卷木箱）还是旧图，比屋里亮很多。稻草人在游戏里还没摆，不用重拷。

### 2026-12-24 · Claude（sand-build）· 新画面：暗渠、7 号水闸、瓦匠家、通铺、坯棚、龙窑

- 暗渠八块换成逆光的地面、小物件，水、波光、灯火会动；上头露出陶瓦镇那套远处的天（低 24 像素）；东头多接 260 像素，水闸能摆到画面中间。大缸茶铺也换了新图。只在新画面里，旧画面没动。
- 新画面不再盖一层暗，暗画在图里了。井和灯照新的数：短井盖住了，只剩地上一片碎光；灯多了四盏一直点着的。坐盆照旧。
- 小物件照新图挪了位置，四件换到隔壁那块（仍记在原来的块里，坐标写到块外面）；淘叔、绳姨、小渠共四段换了地方站。
- 7 号水闸 `scripts/sluice.gd`：关着漏水；开闸 2.4 秒，闸外的水头 0.9 秒匀着落 7 像素；开了记 `lg_sluice`，一直开着。**凉沟没接，现在没人摇得到绞盘**，接的时候叫 `pull()`，凉沟的水面读 `head()`。先看效果：启动参数加 `--planet=sand --newlook --entry=sand_qu_x4/渠头 --开闸`，走到渠头 2 秒后自己开一次，不写存档。
- 数据：`tools/anqu_new.py` 出 `data/maps/sand_qu_new.json` 和 `art/newlook/anqu/`；`sand_new.json` 多了 `layers`、`views`、`people` 三样写法。
- 瓦匠家屋顶改成圆拱，靠墙的长梯往上接两格；通铺、坯棚、龙窑走线不变。`通铺_墙`（毯子、烟囱、辣椒、咸鱼、洗脸架）留给旧画面。`龙窑_后` 用 `成品/崖上罐架/` 那张，`逆光/标杆_镇里/_层/` 里同名的还是旧瓦顶。
- `tools/check_blocks.py` 有一条查图大小的被注释吞了、不会报，修好了，故意改错两处验过。
- `tools/town_map.py 屏` 能看暗渠了，`--拍 N` 看水闸开到第 N 拍。用它拼了暗渠八屏、开闸八拍、四栋房子的外面和屋里来看。
- 新自测 `zha`、`zha_under`，一共八十四份。**没导入，没在 Godot 里跑过**，新脚本编不编得过也还不知道。
- 没做：暗渠的前景（等通知）；淘家和歇脚屋没有新图，在新暗渠里还是灰色块；太阳光那份要改的写在 `docs/等着测的.md`。

### 2026-12-24 · Claude（sand-build）· 新画面：下街三栋新房子和屋里照着光的小物件

- 缸婆家、面铺、拉坯铺换成沙漠土房（`云/art/sand_town/沙漠房子/成品/`），只在新画面里。旧画面的 `walk.json`、图、清单核对过，一样没变。
- 屋顶走线照「甲」：缸婆家一层 325；面铺 311，右头多一垛瓦坯 298；横杆右头直接接上面铺屋顶；拉坯铺 263，走斜板下到梯脚。屋顶晾坯架和湿罐抬高 9。
- 新画面和旧画面不一样的数都在 `data/maps/sand_new.json`，`scripts/worldmap.gd` 的 `_fresh` 叠上去，`tools/fresh.py` 是给脚本用的同一套。
- 七件屋里的小物件加了「照着光」的样子：在原位才亮，推开、补上瓦就换回平常的；变成它的时候不带光。
- 贴着旧墙画的几层留给旧画面。崖上后排、街后、缸婆家后、拉坯铺后、竹架后、晒场后，和镇子远处的「后一」「后二」换成逆光的。
- 前景重拷：「车辕」改名「翻倒的车」，旧图删了；镇西的撑脚换成会晃的。同时换上点过头的远坡、「后二」、四只风筝，还有几块重画过的 lower、upper。
- `tools/check_blocks.py` 不认会晃的前景（一条好几格），会报错，改好了。最挤的地方 116 MB。
- 新自测 `fang`（`scripts/fang_selftest.gd`），一共八十二份。**没导入，没跑过**；要测什么、按什么顺序，在 `docs/等着测的.md`。
- 没做：加 `--sun` 时，`data/sun/taowa.json` 里 `mian` 还是旧房子的位置和窗，另外两栋也没按新图登记；照 `成品/<id>/说明.json` 改。屋里的光已经画在图里，别再照一遍。

### 2026-12-24 · Claude（sand-build）· 新画面的前景：镇西、下街、赶集路头

- 接了 28 件（镇西 10、下街 12、赶集路 6），横速 1.25 和 1.6 两档。会晃，她走过草和布会带一下；下地窖、上屋顶、进屋就淡掉。只在新画面里，旧画面没动。
- 前景碰到警察的眼睛或者他身前那一块，那一件 0.2 秒淡掉，他走开 0.3 秒回来，别的不动。集市的警察也一样。
- 新画面里旧的让开了：`最前_树下` 那张剪影，镇西和「槐树下」两块自己的 `front.png`。上街、碎瓦坡、土坑还没接，旧的还在。
- 写法在 `docs/大地图_边走边加载.md`「前景」。`tools/town_map.py 屏` 也画前景了。
- 新加自测两份：`front`、`law_front`（`scripts/front_selftest.gd`），一共八十一份。
- **还没导入，也一份自测没跑过**（作者在用电脑）。先导入再开新画面，不然前景不显示。只用 Python 照同一份数据拼了六屏，和样张的位置对得上。
- 等能跑时要做：`python3 -B tools/jing_make.py`（会顺便换上四只新风筝、碎瓦坡的「后二」和远坡，都点过头了；改完没导入前别开新画面，图会花）→ 导入 → `front`、`law_front`、新画面的 `air`、`newground`、`newlook`、`walk`、`hide`、`law_town`。

### 2026-12-24 · Claude（sand-build）· 自测脚本：作者在用电脑就不跑，少起进程

- 起因：自测让作者的电脑今天整机卡死两次（16:31、20:31）。规矩写在上面「自测」那一节。
- 新加 `tools/author_gate.zsh`：看作者在不在，加上开 Godot、盯着、到点杀掉。`selftest.sh`、`gt_headless.sh`、`economy_test.sh` 都改用它，`云/tools/` 的 `gt_headless.sh`、`qa_all.sh` 也是（那边放了一样的一份）。
- `selftest.sh`：同时跑的从 4 份降到 2 份；原来每份每秒起一个 `sleep` 一个 `ps`，现在整套每 10 秒起两个（每分钟多看一次最前面是不是游戏）；
  链接还对就不重做；收尾原来每份十来个 `grep` / `sed`，换成一个 `tools/selftest_sum.py`。
- `tools/sun_shot.py` 和 `云/tools/sand_town/小东西/变身看.py` 原来自己拿锁开 Godot，改成去叫 `gt_headless.sh`，一样过闸。改完没跑过。
- 停掉脚本时 Godot 也跟着停。原来会留在后台继续跑，还占着锁。
- 验证：语法用 `zsh -n` 查过；闸和盯进程那段用不开 Godot 的空任务试过（跑完补下一份、到点杀掉、作者在就停、上头的脚本没了也停）。**改完以后还没有真的跑过一份自测。**

### 2026-12-24 · Claude · 暗渠上下两层的太阳光填好了，等新图接进来

- `data/sun/taowa.json` 加了暗渠 8 块。上层是长影子和沙尘，塌井坑里背阴；下层六口井的光柱、碎光、四盏小灯照 sand-land 的图，颜色强弱没动。
- 新做了人在水里的倒影：`scripts/sun_dip.gdshader`。站在渠边才有，跟着水波抖。
- 开闸的绿光留好了开关：`air.sun.switch("水闸", 0～1)`。
- 新图没进 `art/newlook/areas/sand_qu_*` 以前这 8 块不生效，旧画面照旧。换图时要做的几件事写在 `docs/太阳光.md`「暗渠」。
- 没做：大缸茶铺的影子（等它盖好）；黑水塘坡顶挪完要再核一遍。
- 合成图以前把光柱叠了好几遍，偏亮，这次修了，图也重出了。游戏里没有这个问题。
- 自测：小场地 279 项、`--airtest` 三种（旧画面、`--newlook`、加 `--sun`）、`--towntest=newlook` 都过。之后只把暗渠里人身上的亮度调高了一点（`data/sun/taowa.json` 的「微光」和灯），小场地重跑 279 项也过了。没跑整套，没开过窗口。

### 2026-12-24 · Claude · 赶集路的太阳光填好了，长斜板、坑壁梯子附近核过

- `data/sun/taowa.json` 加了 `sand_ganji`：翻了的车、杆子、歇脚石挡光，门板底下背阴，人的影子走到画好的影子里就停。路是起伏的，沙尘贴着地走；车顶、石头顶、门板上是脚下一小条短影子。
- 东头拦路的草垛跟着地图挪到集市东口外，原来还占着赶集路开头。
- 晒场的崖面、长斜板、台阶现在算背阴，以前整条上街都算晒得到。坑壁梯子和黑洞口的土台本来就对。
- 修了一处：远景往东接长以后，开着 `--sun` 时接上的那条天和光晕不跟着变傍晚，光晕还偏了 20 行。
- 长影子换短影子以前会跳一下，现在 32 像素里慢慢换。
- 光柱的颜色和强弱、水边的倒影都没动。
- 太阳光还是要加 `--sun`，还差什么才能默认开写在 `docs/太阳光.md`。
- 自测：和上面暗渠那条一起跑的，都过。

### 2026-12-24 · Claude · 新画面的远处换了一批图：远处的小集市有旗、有烟、有人赶路

- 只在新画面里（`scenes/sand_new.tscn`）。会动的从 23 件变成 28 件：集市的旗绳、石头上的旗、小集市的旗和烟，还有六个在桥上赶路的（牵驴、挑担、牛车……）；东边两辆大牛车撤了。
- 走近集市时，小集市连同它的旗、烟、人一起淡掉，正好躲在有洞的大石头后面。写法：件写 `fades`，就跟着它那一层淡。
- 镇西、赶集路和两张崖面也重拷了最新的。
- 自测：`newlook` 加了桥上的人脚不离桥、淡的时候一起淡。没开过窗口。

### 2026-12-24 · Claude · 新地面接上了；坑壁梯子和长斜板能走；每片地方有自己的镜头框；堵着的路能打通、会存档

- **新地面**：打开 `scenes/sand_new.tscn` 按 F6，从飞船一直到集市口，天、地面、崖面、地下全是逆光的新图，房子还是旧的。走近集市时，远处的小集市会换成近处那座大的。旧画面不变。接图的办法看 `docs/陶瓦镇_换图说明.md`。
- **两条路**：晒场的长斜板当梯子爬，新旧画面都有；土坑后壁的梯子和两个土台只有新画面有。崖上的白色小路没接，等画那边去掉。
- **一间房**：镜头框、背景、环境声、掉没掉出去，都按人在哪一间算，换房时慢慢移。陶瓦镇、赶集路、集市、暗渠四间。暗渠搬到了镇子上空，走法没变。
- **打通和存档**：推开、打开、放下来三种，能只许从一边打通，写进存档。游戏里现在一处都没有，等凉沟。两样的写法都在 `docs/大地图_边走边加载.md`。
- 集市按新设计加了「鼓楼筐口」。自动挑的落点以前会贴着屋檐边，改了 `tools/daqu.py`，集市里有十几处落点挪了几像素。
- 自测多三份：`newground`、`view`，`walk2` 太慢，拆出 `walk3`。
- 验证：旧画面整套过了；新画面跑了走路、台阶、躲藏、屋顶、小物件、互动、光和暗渠这些，也过了。电脑忙的时候新画面的 `walk`、`walk3` 会超过 60 秒的限时，单独跑没问题。
- 没做：真窗口里没看过；声音文件没有；凉沟的镜头下挪和洞口遮黑没写。


### 2026-12-24 · Claude · 滚着的罐子、挪了位置的碎瓦脚下有影子了

- `touch.gd` 加了 `shades()`，太阳光（`--newlook --sun`）每帧来拿，在脚下画一小条。没动过的不给，它们的影子画在地上了。平时不开太阳光就没有。
- 坡上碎了、挪了 36 件时，拿一次 0.1 毫秒。
- 自测：影子的检查加在 `touch_break` 里；互动四份都过，`break`、`extra` 是开着太阳光跑的。没开过窗口，影子画出来什么样没看过。

### 2026-12-24 · Claude · 暗渠搬到地上那一圈以后，光照旧算地底下

- `air.gd`：这一屏的光以哪儿为准，改成问 `area.room_at()` 是哪间房（原来按 x 问哪一圈，分不出暗渠）。太阳光（`--sun`）不跟着换，一直以槐树下左上角为准，不然暗渠会照成槐树下的样子。
- `air_selftest.gd` 加了一段：进暗渠算地底下，出来换回去。四份自测都过，没开过窗口。

### 2026-12-24 · Claude · 陶瓦镇不靠房子的地方都有光了；傍晚窗子会亮，屋里照屋里的光

- `data/sun/taowa.json`：29 块里填好 6 块（镇西、槐树下的地下和下街、窑坡和碎瓦坡、土坑、两头），4 块不用填，赶集路、集市、暗渠 19 块等新地面。光柱、灯、漏光的位置都照 sand-land 画的。
- 光不叠两层：`光柱.png` 由太阳光来画，地图别再当一层图画；`影.png` 要当一层图画。
- 傍晚只有太阳的光柱变红，洞里的灯不变；窗子一扇一扇亮；进了屋按屋里的灯和窗算，没有沙尘和长影子。旧面铺试通了，新房子来了改 `taowa.json` 的「屋」就行。
- 小物件和碎瓦坡会动的东西也挂上了。
- 试光场地 `scenes/sun_test.tscn` 换成陶瓦镇的真地面，十个地方，面铺能进能出。
- 还是加 `--newlook --sun` 才开。改了 `air.gd`、`sun.gd` 和它的着色器、`sun_bake.py`，没动 main / area / player / town / touch。
- 自测：小场地 99 项过；`--airtest` 旧画面、`--newlook`、`--newlook --sun` 和 `newlook` 四份都过。没跑整套，没开过窗口。

### 2026-12-24 · Claude · 碎瓦坡的罐子和小碗滚起来都有画好的图了

- 口朝下的罐、浇水的小碗换上画好的 8 格和罐底，以前是 90 度翻转顶着的。
- `tools/touch_make.py --逆光` 出新画面（`--newlook`）用的那份，扬尘的颜色也从逆光的坡面取；不加出旧画面的。坡顶两只大罐以前在新画面里一晃就变回旧颜色，改好了。
- 罐子滚得快时乱翻：图 100 毫秒换一格，小罐子一格能转过半圈。现在画面上每格最多转 90 度。
- 从坡上跑到木桥上急停，尘土会顺着坡度掉到桥板底下，改成最低落到脚下那条线。
- 自测：互动四份在旧画面和新画面（`--newlook`）都过。这两个毛病各加了一条检查，去掉修正都会报。没开过窗口。

### 2026-12-24 · Claude · 会动的太阳光做成整个陶瓦镇能用的一份（scripts/sun.gd）

- 朝太阳的亮边、进影子变暗、光柱里变亮、影子跟着太阳转、沙尘，章鱼、居民、警察、路人、能推的小东西都能用。先在小场地做通：`scenes/sun_test.tscn` 按 F6，Tab 换开阔地 / 下街 / 旧土洞，E 换傍晚。
- 哪里是影子、哪里有光柱写在 `data/sun/taowa.json`，颜色写在 `data/sun.json`。怎么填、怎么接看 `docs/太阳光.md`。
- 游戏里默认没开。接线在 `air.gd` 里，加 `--newlook --sun` 才有；正式的块还没填，填完再改成默认。`main.gd`、`area.gd`、`player.gd` 没动。
- 新画面的四段颜色另开了一份 `data/air_new.json`（没有云影，只有晌午和傍晚），跟着 `--newlook` 走；旧画面的 `air.json` 没动。
- 自测：小场地 47 项过了；`--airtest` 旧画面、`--newlook`、`--newlook --sun` 三种都过了。一屏 21 个人每帧 CPU 0.2～0.4 毫秒、显卡不到 0.1。没开过窗口。

### 2026-12-24 · Claude · 陶瓦镇的逆光新背景（--newlook）；每片地方自己的脚底高度

- 新背景七层、会动的 23 件（牛车和沙、窑烟、风筝、远鸟）接好了，放在 `--newlook` 后面，默认还是旧的。新场景 `scenes/sand_new.tscn`，编辑器里打开按 F6 直接看。地面、房子、光的新图到了也挂在 `main.newlook` 这一个开关上，齐了再改成默认。
- 开着的时候 `air.gd` 不给这七层挂旧的光。地面、房子、人还是旧光，所以现在看是新旧混着的。
- 背景的图改成后台读：镜头离得到它还有一屏半就开始读，走远了整套放掉（新的 13 MB，旧的 16 MB）。人在集市里头和暗渠里就不占内存了。
- 光晕那张图最上面一行还有东西，镜头走到上街时会露出平平的一道顶边，`tools/jing_make.py` 拷的时候往上补了 10 行，原图没动。
- 脚底在屏幕上多高跟着地方变：镇西、碎瓦坡往东到赶集路 224，别处和地底下 203。写在 `data/maps/sand.json` 的 `views`，算法在 `area.gd` 的 `foot_at()`：只看人站在哪，左右 240、上下 90 像素里慢慢变过去，站着不动镜头就不动。对新旧背景都有效。
- 自测多两份：`newlook`、`foot`。整套 76 份一起跑过了 74 份；`walk2` 被系统压在后台、满 240 秒被杀，`ji_market` 的一帧时间超了，两份单独重跑都过。
- 没做：没开过窗口。集市那一段的新背景还没有，镜头出镇再往东 320 像素换回原来的远景。

### 2026-12-24 · Claude · 定稿颜色的试走场景 scenes/sand_look.tscn（街上三屏 + 草棚）

- 编辑器里打开 `scenes/sand_look.tscn` 按 F6。甲和云影不做了。怎么看、和定稿差在哪，写在 `../云/art/sand_town/定调试走/说明.md`，合成图也在那儿。
- 用哪套图写在 `data/sand_look.json`，层和颜色都在 `art/sand_look/<哪一套>/look.json`，脚本里不写颜色。
- 和游戏本体不相干，只借了 `look_octo.gd`。文件：`scripts/sand_look*`、`art/sand_look/`、`data/sand_look.json`、`tools/sand_look_bake.py`（出图）、`tools/sand_look_shot.py`（合成）。
- 自测：headless 开这个场景，后面加 `-- --looktest`。没开过窗口。

### 2026-12-24 · Claude · 台阶能上能下了；陶瓦镇换上新背景、碎瓦坡、房子周围的新图、光和会动的东西

- 作者说「楼梯不能上下」。最明显的一处：下街大台阶从大树到上街的上半截，图上是台阶，数据里写成了平台，站在上街按 ↓ 走不下来。现在算台阶（`tools/huaishu_build.py`）。
- 台阶的按键重做，写在上面「键位」和「↑ 和 ↓ 谁先」。
- 接进来三批图，见上面「陶瓦镇的背景和跨块的图」。碎瓦坡的地面、崖面和全镇重画过的地面也重拷了；「槐树下」、窑坡、土坑、镇西口都是新的。
- 光和空气接进 `main.gd`（`--noair` 关掉），碎瓦坡 81 件会动的东西也接上了。
- 新场景 `scenes/sand.tscn`，编辑器里打开按 F6 直接进陶瓦镇。
- 退出时漏节点：现在不漏了，来回跨七个地方七趟，节点数不涨。
- 自测多十一份：`steps` 五份（每一处台阶、梯子上下各来一遍）、`jing` 背景和跨块的图、`air`、`touch` 四份。整套 74 份：最后一遍过了 73 份，没过的是 `ji_market` 里「一帧多久」那一项（18 毫秒，限 8 毫秒），那时电脑忙、它被压在后台；单独再跑四次都过，1.4～3.6 毫秒。
- 对着整张图查过一遍「画着台阶或梯子、却走不了的」，坐标是「槐树下」那块的：土坑后壁的梯子（3559, 561～636）；晒场到上街那块长斜板（1010～1055, 5～180），像能走的坡；漂姐家屋顶上的小梯子（335～347, 20～42）；坡顶到窑棚后面崖上的白色小路（1775～1870, 10～200）。都没有路，要改画或者定下来接。
- 最前面的剪影底边是平的，镜头往下到地洞、坑里时先淡掉，不会悬在半空。
- 集市里有几处平台紧挨着台阶，那里按 ↓ 是走下台阶；落下去的点往旁边挪了（`tools/daqu.py`）。
- 没做：真窗口里没看过；章鱼上下台阶的动作没动；第 91～100 遍的东西只有加 `--later` 才画。

### 2026-12-24 · Claude · 居民下场时不再漏掉小凳

- `resident.gd`：以前每个居民都先造一张小凳，站着的人用不上，下场也不放，越玩越多。现在只有写了 `seat` 的才造，跟着人一起放掉。
- `law_market` 加了一条：居民上下场五百多人次，节点和孤儿节点都不涨；换回旧写法会报出来。没开过窗口。

### 2026-12-24 · Claude · 砂岩星球的光和空气：云影、树荫光斑、沙尘、烟和鸟、一天四段（后来接进去了，见最上面）

- 说明看 `docs/光和空气.md`，参数全在 `data/air.json`。原图没动，`--noair` 整个关掉。先摆了「槐树下」的大树和碎瓦坡两处，四段颜色是建议，等作者挑。
- 新文件：`scripts/air*`、`tools/air_bake.py`、`tools/air_look.py`、`art/air/`。接进 `main.gd` 要加两行，等同意；在临时副本里接上跑过，全套自测和 `--airtest` 都过。
- 看效果：`../云/art/sand_town/光和空气/_preview/交付/`，是照同一套公式合成的，没开过窗口，帧率和真的画面还没看过。

### 2026-12-24 · Claude · 章鱼贴地：新画法先收着，游戏默认还是原来的画法

- **现在**：`scripts/look_octo.gd` 和做贴地之前逐字一样，平时就用它，没有后台画图，也不会每帧新建贴图。新画法在 `scripts/look_octo_new.gd`，启动参数加 `--newocto` 才换上（`main.gd` 的 `_wear()`）。
- **为什么收着**：作者开窗口跑 `--planet=sand`，刷了 23 条 `Attempting to use an uninitialized RID (rid_owner.h:247)`，前两次没有。那段时间接进画面的只有新画法。
  **原因没查实**。怀疑的是：新画法每画一张就新建两张贴图、丢掉旧的，同时 `stream.gd` 在后台线程读图；`gl_compatibility` 下后台线程建的贴图要排队才真正建好，两边撞上就可能碰到还没建好的编号。headless 没有真显卡，照不出这种错。
- **已经改掉的**：她和影子各一张贴图，只建一次，之后用 `update()` 换内容；后台线程只算 `Image`，不碰贴图。headless 和开窗口走同一条路。改成一条路以后，自测马上抓到一个以前漏掉的错（画过的图存满清空时，正要用的那张也没了），也修了。
- **恢复之前要做**：① 作者同意以后，开窗口用 `--newocto` 跑一遍，确认那串 ERROR 没了，再设成默认；还有的话，先不加这个参数跑一次作对比。② 画一张闲时 6 毫秒，电脑忙的时候量到过 31～57 毫秒，要在真窗口里看卡不卡。
- **新画法做到哪**：触手贴坡、贴台阶、在屋脊头上搭下去，上坡前压、下坡后坐，停下晃、落地沉、站久了摸，影子，太阳 / 树荫 / 屋里 / 地窖四种光，都写好了，自测过了。
  **还剩**：脚边的草和碎瓦（`scripts/feet.gd` 会读 `art/areas/<块>/feet.png`，图在 `../云/art/sand_town/标杆_碎瓦坡/`，还没拷）；屋脊头搭下去的那截、树荫的颜色改过以后没再看过图；改前改后并排图和三张动图没出。
- 新文件：`scripts/octo_rig.gd`、`ground.gd`、`feet.gd`、`ground_selftest.gd`，`tools/octo_rig.py`（出 `art/octo/octo_body.png`、`octo_rig.json`），`tools/ground_make.py`（出 `data/ground.json`，**换了地形图要重跑**，自测会查有没有过期）。
- 验证：默认画法跑整套，62 份过了 61 份。没过的是 `walk2`（碎瓦坡烟囱脚 → 窑后门口走不通），那块的 `walk.json` 当时有人在改，之后单独重跑通过。`--newocto` 单独跑了躲藏变身、被抓拖走、贴地三份，都过。
  另外 `ji_long0`、`ji_long1` 打出了 ERROR：`town_selftest.gd` 468 行要找 `sand_ji_x1/坡脚`，地图里没有这个名字；不是章鱼的事，没动。没开过窗口。

### 2026-12-24 · Claude · 集市的警察和三个能偷的摊子接好了，三种过法走得通

- 棚顶、桥洞、河床，下午六个警察都在的时候按键从西口走到东口，没被看见、没吹哨，每个警察都从旁边经过。
- 罐子、布、菜三摊各偷了一次。在西街、东街、鼓楼、桥头被抓，都送到桥头外面，东西上桌，拿得回来。
- `law.gd`：换时段时旧的桌子、凳子会多画一次刷报错，改成先藏起来再删。
- `steal_game.gd`：自测时不放音效，不然退出时声音没放完会报错。平时照常有声。
- 自测加六份 `law_market / law_rob / law_pinch / law_jiway0～2`，只跑警察用 `tools/selftest.sh law`，十二份全过。没开过窗口。

### 2026-12-24 · Claude · 场景互动写好了：碎瓦坡 81 件东西对章鱼有反应（后来接进去了）

- 草和枯枝会倒会弹，松瓦会沉，碎瓦被快走带下坡，轻罐子会滚（会晃的罐一路滚到坑上的木桥，坡顶两只大的只晃），从高处踩会碎，布和绳子会被带起来，鸟和小虫会躲。尘土分起步、急停、落地、下坡。
- 碎了的、挪了的记在存档里。罐子还能变。响声会让近处平静的警察看一眼。没加碰撞线，没改 `player.gd`。
- 新文件：`scripts/touch.gd`、`touch_things.gd`、`touch_selftest.gd`，`data/touch.json`，`tools/touch_make.py`、`touch_film.py`。说明看 `docs/场景互动.md`。
- 接线在 `area.gd`、`worldmap.gd`、`town.gd`、`main.gd`、`sand.json`、`selftest.sh`，和碎瓦坡的新背景一起上的。
- 验证：互动四份自测在接好线的拷贝里全过，故意弄坏四处都抓得到。原有 31 份：30 份通过（octo、walk、暗渠两份电脑挤，放宽时间才跑完；接头那份用新版重跑也过）。
  `walk2` 整份 170 秒没跑完，切段跑都过。窑坡那段在 13:45 的旧快照里从烟囱脚走不到窑后门口，不接互动也一样；用新版重跑，接和不接都通过。
- 章鱼原来的画法和 `--newocto` 新画法都跑过互动四份自测。拍片工具两种都能拍。
- 没开过窗口：手感、声音、镜像的画没人看过。

### 2026-12-24 · Claude · 暗渠、赶集路、集市搭好了（色块），陶瓦镇往东一直走就到

- 暗渠：从车马店、河沟、集市的水窖三个口按 ↑ 进去，能绕一圈出来。井口有光，渠里有水，能坐木盆漂。底下暗，人和梯子看得清。
- 赶集路和集市：东头的草垛挪到了集市东口外。上下四层，每一屏都有换层的地方；棚顶、桥洞、河床三条路都从西口按键走到了东口。
- 30 个摊子一天四段开合，路人下午最多，一共 153 个。最挤的一屏（西半条街）路人 20、有名字的 3、警察 2，共 52 张图。不开窗口量的，一帧 1.2 毫秒，其中路人 0.24 毫秒；被系统压在后台时是 5.3 毫秒。显卡那边要多久没量。
- 集市 11 个、暗渠 4 个有名字的人，还有牛和鹅，都按时段换地方。
- 修：桥洞里的屋子建在木廊上，门口按 ↓ 会从木廊掉下去，现在是出门；站在棚顶变成鼓包，会露出黑洞，现在变成布的颜色；整图脚本能出各个时段。
- 修：镇上的旗子每一帧都从硬盘重读一遍图，旗越多越慢。站在镇子里一帧 5.1 毫秒，降到 1.6 毫秒。
- 自测加了集市二十五份，能只跑一片。没开过窗口。

### 2026-12-24 · Claude · 三个砂岩摊主各有一套问答；警察听得见响声；补量三种跑不掉的情况

- 偷东西时的问答在 `data/steal_talk_sand.json`，中英法，都是建议稿。原来萝卜摊主那套没动。自测会查格式、字宽、字库。
- `law.noise()`：给场景互动（`touch.gd`）用，罐子踢翻了，近处的警察看一眼。
- 量了梯子在警察身后、死胡同、两头都有警察。集市主街现在的设计都没踩到。没开过窗口。

### 2026-12-24 · Claude · 偷东西的图标和卖罐子的半身像接上了

- 七样东西的小图标、包里的大图、卖罐子的半身像。原稿在 `../云/art/`，重画了就重跑 `tools/pack_sheets.py`。
- 偷窃小游戏的背景换成白天的砂岩集市，三个摊主共用；去掉灯光和飞虫。卖布的、卖菜的人像还是萝卜摊主，等作者看过卖罐子的再画。
- 修：英语、法语的摊主名太长，把「走神」条挤没了。名牌改成只写卖什么（Jars、Jarres），中文不变。

### 2026-12-24 · Claude · 陶瓦镇有了第一个帝国警察，坡上抓人对得齐了

- 照设计放了一个，四段各有各的事。现在默认是晌午，他在车马店楼上睡着，走到跟前也不醒。桥头多了一张扣东西的桌子和一面旗。
- 坡上抓人改成朝下坡拖。补了一个会卡死的毛病：正被拖着时换时段，她会再也动不了。
- 量了反应时间（查人的，试手场地，离他 40～125 像素）：站着不动，从被看见到被抓 1.7～2.4 秒，平均 2.0 秒。快走着逃，最晚 1.5～2.3 秒才动身也跑得掉。重量一次用 `--lawtest=race`。
- 摊主的话搬到 `data/stall_talk.json`。自测加一份 `law_town`，共 27 份。没开过窗口。

### 2026-12-24 · Claude · 陶瓦镇全换成正式图；自测退出时那句报错修好，整套快了

- 图：四块地形、垫土、出镇两头、四栋房子、46 件小物件、店嫂 / 鞭叔 / 焦叔都接上了，「槐树下」也换了最新的一版。接图用新的 `tools/taowa_art.py`。车马店里多一头拴着的牛（`world.json` 的「店里的牛」）。
- 去掉色块台阶「晒场台阶上半截」，正式崖面里已经画了；`taowa_build.py` 里写死的三处补丁也去掉了，全读设计那边的数据。
- 自测偶尔报 `DummyTexture were leaked at exit`：不是游戏漏图。不开窗口时引擎用的假显卡不许两条线程同时动图，后台读图撞上主线程放图就会记丢一条。`stream.gd` 只在不开窗口时让主线程等一下后台，等掉的时间不算进计时；真窗口照旧边走边读。压力测试读放约一万七千次，没再出现。
- `town.gd`、`stream.gd` 每帧少算了很多不在跟前的东西；提示字没变就不重新排版。
- 自测：`lap` 拆成 lap / far / scar，整套二十一份；结果趁锁还在时抄走，不会被别的对话下一套清掉。进出屋那份先等图读完再查；出镇两头改成「往里 45 像素之内有东西挡着」，因为正式图的土堆和草垛是斜的。

### 2026-12-24 · Claude · 帝国警察和偷窃小游戏，先放在一块试手场地里

- 新增 `scripts/police.gd`、`law.gd`、`stall_talk.gd`、`steal_game.gd`、`steal_text.gd`、`steal_screen.gdshader`、`law_selftest.gd`，`data/steal_talk.json`、`art/steal/`、`audio/sfx/`，`tools/yard_make.py`、`whistle_sfx.py`。规则见上面「帝国警察」。
- 被抓：拎起来走两步，蒙一层土色，放到这一片外面；只扣偷来的，摆到查人的桌上，能再拿回来。
- 偷窃小游戏从 `../云` 搬来，原文件没动。去掉自带的市集，拉链直接拉开眼前这条街；偷的是这个摊主真有的货，进包记成偷来的；偷的时候街上照走，被警察看见手会马上抽出来。
- 改了共用文件：`people.gd`（多一种人）、`player.gd`（过场里自己走、被拎着）、`patrol.gd`（视线点不变色的开关，默认关）、`patrol_look.gd`（新动作名、手的位置）、`world.json`（`police_rules`、两句提示）、`tools/pack_sheets.py`（连 `empire_*` 一起拷）。
- 被抓时警察和章鱼的图一格配一格，两边 json 的 `grip`（攥住的点）叠在一起，见 `law.gd` 的 `_hold_on()`。改 grab / hold / carry / putdown 的帧数要两边一起改。`look_octo.gd` 加了 `held()`、`let_go()`。
- 警察抓人的动作用的是第二版图：两手攥在胸口拖着走。第一版手臂伸直斜举，像行礼，已经从工程里去掉，**以后也不许这样画**。
- `main.gd` 加了三处：镜头往摊主那边挪、摊前和桌边的提示、`main.eco`。`tools/selftest.sh` 加了五份，共 26 份。
- 正式地图没放人。只跑了 headless 和叠图，没开过窗口。

### 2026-12-24 · Claude · 经济规则：偷来的标记、被警察扣下、从桌上拿回来（还没接进游戏）

- `scripts/economy.gd` 新增 `seize(桌子)`、`on_table(桌子)`、`take_back(桌子, 东西, 个数)`、`count_stolen(东西)`、`stolen()`，还有只用钱买时该付多少的 `cash_for(人, 东西)`，用法写在文件里。桌上的顺序固定，读档以后也一样。`steal()` 偷到的自动记成偷来的，偷来的钱也算。
- 标记跟着东西走，离开包就没了：卖掉、换出去以后不算，买回来也不算；从桌上拿回来仍算。同一样东西先出手偷来的，不多占格子。
- 存档带上了包、标记和桌上的东西；没有桌子的旧存档照样能读。别的规则没变。
- 验证：`tools/economy_test.sh` 全过（砂岩星球 2072 项、样板星球 2032 项），新加了 `_police` 一组，乱来的机器人也会随机被抓、随机拿回来。跑太久才杀掉的时限从 60 秒放到 120 秒，机器挤的时候不误报。
- 背包归谁管，和 sand-police 说定了：整个游戏只用一个 `economy.gd` 实例，挂在 `main.eco`，由它那边接。

### 2026-12-24 · Claude · 陶瓦镇接成一整个镇子（其余几块是色块），地图能绕圈、能往里走

- 新的几块：镇西口、窑坡、晒场、土坑，加上垫底的土和两头拦路的东西，和「槐树下」八个接头全接上，中间不切画面。整个镇子 6200×1050，图在 `docs/陶瓦镇_整张.png`。四间新屋都能进，45 件小物件能变，多了五个人。
- 「槐树下」的图、数据、人都没动。游戏改成从飞船旁边出发。
- 走路的规则改了四处，旧地图 13 个岔口的走法查过，一个没变：
  岔口往哪边去看前面 40 像素的坡，不只看第一小段；两条路打叉时沿着脚下那条走；陡台阶上离岔口 12 像素也换得过去；六十度的陡台阶上身子不再一抖一抖。
- 高处的瞌叔追人不会走出瓜棚（`world.json` 里写 `keep`）。鼓包在陡坡上、平台尽头不再露黑洞。
- 大地图能绕一圈回来、能按 ↑ 往里走，写法在 `docs/大地图_边走边加载.md`，只在假地图里验证过，没接进正式地图。远景改成以「槐树下」的街面为准，在「槐树下」里看和以前一样。
- 改了设计稿两处写法：晒场那块裁掉和「槐树下」叠着的 30 像素；晒场西头改成敞开，走出去落到上街。
- 自测从十二份加到十九份，全过。只跑了 headless 和叠图，没开过窗口。

### 2026-12-24 · Claude · 经济数据换成陶瓦镇和集市的铺子（还没接进游戏）

- `data/economy.json`：砂岩星球只剩平常买卖和一间银行，11 个人，每人写了 `place`（「大区 地方」）；多了面、陶罐、盐、菜、布、糖、药、瓜干 8 样东西，红砖换成瓦，水不再稀罕。撕通知、印章、掀抽屉这些招搬进 `later.planet`（样板星球），只有自测用。
- `scripts/economy.gd` 三处小改：银行数据里写了 `notice` 才有通知可撕；`queue` 可以不写；某样东西别人都不要、只有一个人喜欢，也能卖给他。
- `scripts/economy_selftest.gd`：`later` 那份改成拿样板星球顶替来跑。机器人那条换了查法：原来看「第几步以后不再赚」，铺子多了以后它凑齐最后几件太晚，会误报；现在直接和「全星球所有东西加起来」比，机器人也改得更会赚。
- 验证：`tools/economy_test.sh` 全过（砂岩星球 2030 项、样板星球 2006 项，15～30 秒）。没跑 `tools/selftest.sh`：别的脚本没动，也没有谁用到这几个文件。

### 2026-12-24 · Claude · 大地图边走边加载，「槐树下」换上正式图

- 一颗星球现在可以由很多块拼成，走近了在后台加载，走远了放掉，全程不切画面。加一块只改 `data/maps/sand.json`。做法、每块多大、占多少内存、实测数字见 `docs/大地图_边走边加载.md`。
- 路、梯子、碰撞全程都在，只有图和人跟着块进出，所以看守追过块边、人站在接缝上都不断。岔口、梯子、地面高度改成只看脚边的，地图再大每帧也不变慢。
- 被拿走、挪动的小物件记在 `main.memory`。人走远了下场，回来时按离开的时间接着做。
- 「槐树下」123 张正式图全接上了（七层背景、九栋房子、60 件小物件带影子），面铺屋顶漏下来的光也有了。下地窖时前景会淡掉。
- 雪原和旧五个区域没有改走法，只是人的上下场统一搬到了 `people.gd`。
- 自测十二份全过。只跑了 headless 和叠图，没开过窗口。

### 2026-12-24 · Claude · 整套自测不再误报「没跑完」

- 现象：九份一起跑，雪原到 60 秒被杀，单独跑又全过。
- 原因有两层：九份一起开太挤；更主要的是 macOS 会把 Claude 这边的进程压成后台优先级（PRI 从 31 掉到 4），慢好几倍，只开 3 份也照样超时。
- `tools/selftest.sh` 改成最多 4 份同时跑，慢的先开；60 秒只算正常优先级的时间，另有 240 秒总上限。检查一项没减。
- 连跑两遍整套，九份全过：42 秒、79 秒（第二遍四份最慢的各有 44 秒被压在后台）。把上限调小试过，到点会杀掉、报「没跑完」、返回失败。

### 2026-12-24 · Claude · 陶瓦镇「槐树下」色块版：能走、能进屋、能躲

- 新区域 `sand_huaishu`，`--planet=sand` 进。九栋房子能进，56 件小物件能变，十三个角色（含一头牛）全用现成的图；背景、房子、物件是色块。
- 新增 `scripts/town.gd`、`scripts/town_selftest.gd`、`tools/huaishu_build.py`、`docs/槐树下_换图说明.md`。`patrol.gd` 多了「守在屋里」。
- 背筐的人接上新画的转身（`turn` 放完 1.2 秒再翻面）。「槐树下」晌午他站着歇脚，要看转身去旧谷底。
- 移动改了几处，两颗星球都受影响：落平台时，离开原来那层 14 像素就能接住下一层（原来固定 0.25 秒，隔得近的会穿过去）；按着左右在分岔口按 ↓ 只选路，不会从台阶上掉下去；站在两条路接头上脚不再悬空几像素。
- 搭的时候改过、设计那边已经照着改进 `槐树下.json` 的：墩子从 1200 挪到 1224（画人的说明里要求的，不然牛头撞水桶）；满姨按地面 400 放；大台阶到拉坯铺屋顶那一跳没算，屋顶左头在上半段台阶正下方 13 像素，往上跳只会落在台阶上，要去屋顶就在台阶上按 ↓。
- 自测九份 1321 + 590 + 590 + 715 + 119 + 487 + 74 + 105 + 360 项全过。只跑了 headless 和叠图，没开窗口。

### 2026-12-24 · Claude · 谷底六个人全用新画的

- 巡逻的默认全换成新人物：休息 `sand_dozer`、踱步 `sand_pacer`、站岗 `sand_sentry`。借来的 keeper 删掉了。
- 居民三个写在 `world.json` 的 `residents`：小孩抛陶片（92）、老人数陶片（430）、背筐的在 655～735 之间慢慢走。没有对话。背筐的没画转身，到头歇一下直接翻面。
- 头上的「!」「?」往上挪，离帽子和杆子顶端至少 6 格，自测会查。
- 自测改成五份：1321 + 590 + 590 + 715 + 117 项全过。只跑了 headless 和叠图，没开窗口。

### 2026-12-24 · Claude · 章鱼爬梯新动作，巡逻的人分三种

- 章鱼怪换成最新的图（走法 C，八条一起跑），爬梯和挂着换成专门画的 `climb` / `climb_hang`，往下爬倒着放；停手先收到第 0 帧再挂住。
- 图在同步时重排：章鱼怪从 13824×80 变成 1056×1120，帧号不变，逐帧和原图核对过。`../云` 的原图没动。
- 巡逻的人重写成休息 / 踱步 / 站岗三种，数值集中在 `world.json` 的 `patrol_rules`。谷底各放一个，都看不到出发点和两头的门。
- 作者说这颗星球是白天、不用手电筒：视线改成从眼睛出发、朝头的方向的几串淡点。
- 人物 json 的格式定下来了：`eyes` 每帧 [x, y] 或 null，`look` 每帧度数（往下为正，180 = 扭头看身后）。站岗的人身子不动只转头，中间经过正脸那一帧。
- 新画的三个人（`sand_dozer`、`sand_pacer`、`sand_sentry`）已经能直接换上；下一条里已全部换上。
- 自测六份 1321 + 590 + 590 + 715 + 87 + 89 项全过。只跑了 headless，外加叠 PNG 看过，没开窗口。
- 顺带发现：`snow_deepvein/front.png` 宽 9664、`main.png` 宽 7040，雪原还有三张超过 4096，差的显卡会显示不出来，这次没动。

### 2026-12-24 · Claude · 经济规则：两种钱、银行、买卖（还没接进游戏）

- 新增 `data/economy.json`（钱、汇率、价值、谁收什么、反应，三语；数值是初稿，人是占位）、`scripts/economy.gd`（纯规则，不画界面）、`scripts/economy_selftest.gd`。设计见 `../云/docs/经济系统.md`，等作者看过再接。现有脚本一个没改。
- 作者 12-24 定：钱是看得见的实物，不显示数字（`show_numbers` 只留给调试）；砂岩星球要简单，只留「本地人收陶片、窗口收新钱、银行一大堆换一枚、撕通知」。别的招在 `economy.json` 的 `later`，平时不生效。
- 自测约 10 秒，不开窗口：`tools/economy_test.sh`（简单版 1926 项、加上 later 1948 项，全过）：换钱绕圈不赚、倒手不赚、没钱也飞得走、存档读回来一样、三语齐全。没放进 `tools/selftest.sh`。
- 以后接的时候：背包、火、存档现在都在 `economy.gd` 自己的状态里（`s`），接之前先定背包归谁管。

### 2026-12-24 · Claude · 躲藏换成 X / J，↓ 只管往下

- 作者试玩：「关于下平台，这个上去了就下不来，因为下平台的按键和躲藏一样」。先在自测里复现：站在平台上只按 ↓，五段平台除了梯子口全下不来。
- 躲藏改用 X / J（原来没有别的用处）。↓ 只管往下，平台上单按就落，不用配跳。原来那套 ↓ 的优先级规则和 ↓+跳 都删了。雪原的晨也一样。
- 平台底下没有地面时按 ↓ 不会掉出去；平台和台阶接头的地方也落得下去。
- 左下角提示会跟着站的地方变，三语。
- 自测加了平台下落、每个高处照提示下来：四份 1321 + 590 + 590 + 722 项全过。只跑了 headless。

### 2026-12-24 · Claude · 砂岩星球换成章鱼怪，接上躲藏变身

- 砂岩星球的主角换成章鱼怪（`look_octo.gd`）：待机、眨眼、起步、走、停、两档上下坡、跳跃各段。雪原还是晨，默认出发点没变。
- 走法用 B「踮脚溜」（`../云` 00:04 重出的图）。跑着落地照那边的新规矩：压扁一帧，借起步第二帧撑起来一半，再接着走。
- 躲藏变身接进五个区域，用真实的主层图和地面高度；在坡上变，伪装会一列一列贴着坡。验色房没分层，只会变成地面鼓包（已知）。
- 屏幕左下角有中英法提示。（当时躲藏和往下都用 ↓，已改，见上一条记录。）
- 谷底放了一个【临时】巡逻的人：看见就追，跑得掉，躲好了认不出，追上只把它弹开。比旧的 `hide_guard.gd` 多了比高低、每个人视距可以不同。
- 砂岩星球看不见的墙从 44 加高到 90，原来跳得过去。
- 自测加了章鱼怪走全程和躲藏两份：原来的 1830 项照过，新加 568 + 665 项全过。只跑了 headless，外加把实际帧叠成 PNG 看过坡、梯子和变身，没开窗口。

### 2026-12-23 · Claude · 接进砂岩星球五个红土峡谷区域

- 新增 `canyon`（谷底，出发点）、`canyon_slot`、`canyon_foldshore`、`canyon_windstairs`、`canyon_colorhouse`，启动参数 `--planet=canyon`。雪原的默认出发点、门、图都没动。
- 门和区域表搬进 `data/world.json`；砂岩星球只认 `links`，雪原还用自己 walk.json 的 `doors`。
- walk.json 的修改（都在 `tools/canyon_walk.py`，写了原因）：谷底、狭缝按公式采样；故岸往西接到画面边、石阶改从真正的落脚处分岔、晾砖台右端走空气的路去掉、三个折返点立墙。天阶、验色房原样能用。
- `chen.gd` 拆成 `player.gd`（移动）和 `look.gd` / `look_chen.gd`（外形）。晨身上的光用 `CANYON_ENV`；风沙、狭缝漏光、筛布漏沙、水槽水盂从旧工程搬来。
- `area.gd` 能给变身算法主层图、左上角、地面函数（`mimic_source`）。
- 顺手修了雪原也有的两个毛病：离折返点差几像素就按 ↑ 会从两条路中间掉下去（有时掉出地图）；陡坡上碰撞盒的角着地，人看着浮起来几像素，现在外形贴着坡面。门开在梯子头上时，进门直接抓住梯子。
- 自测加了反向走、镜头四角、分岔口、每扇门真过、连续走遍整颗星球：1830 项全过（原来 581 项）。只跑了 headless，没开窗口。
- 发现 `../云/art/snow_deepvein` 的七张图比这边新，没有同步（不在这次的活里）；要更新就跑 `tools/sync_art.sh snow` 再自测。

### 2026-12-07 · Claude · 开新工程，接冰脉城十个区域
- 新工程骨架、晨的物理移动、区域加载、门、开关、分岔口、headless 自测（581 项全过）。
