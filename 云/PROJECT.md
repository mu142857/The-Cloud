# 《云》The Cloud · 项目总览与改动记录

> **所有协作者（人 / 任何 AI）开始改东西前先读这份文件，改完在最下面「改动记录」追加一条。**
> 这里只放「现在是什么状态、谁改了什么」；详细设计、夜测报告仍在 `docs/` 里，下面给了索引。

---

## 1. 项目是什么

- Godot 4.7（GL Compatibility），像素风 2D 叙事冒险。视口 480×270，`canvas_items` 拉伸，默认窗口 1440×810。
- 一句话剧情：晨要找朋友画过的那头大象，飞船一路坏一路修，每到一个星球就离大象更近一点（见 `docs/剧情简版.md`）。
- 设计原则（摘自 `docs/forest_chapter.md`「硬规矩」）：零门槛艺术作品，**不是小游戏合集**；没有失败、没有计时；听声音的地方必须同时有画面提示；晨的动画永远 100ms 一帧；硬边像素、不描边、不用纯黑纯白。

## 2. 目录速查

| 路径 | 内容 |
|---|---|
| `scenes/main.tscn` → `scripts/main.gd` | 启动：读设置后进 `scenes/level_forest.tscn` |
| `scripts/level_forest.gd` | **主关卡**（约 5000 行）：耳机提示 → 标题 → 下落 → 坠毁开场 → 起身 QTE → 交给剧本引擎；也负责章节切换、调试参数 |
| `scripts/title_cloud.gd` | 标题背景（云层小镇）+ 点开始后往下落到森林 |
| `scripts/getup_qte.gd` | 坠毁后连按 Q 起身（本2兔写的） |
| `scripts/story_runner.gd` / `story_world.gd` / `story_dialogue.gd` | 剧本引擎，读 `data/story_*.json` |
| `scripts/chapter_flow.gd` | 章节顺序：森林 → 飞行一 → 河流篇 → 终章 |
| `scripts/city_rain.gd` (+`.gdshader`) | 柔边细雨粒子（城市闪回、开场雨共用） |
| `scripts/dev_panel.gd` | F12 / F8 开发者面板（跳节拍、传送、探索） |
| `scripts/qa_text.gd` / `qa_live.gd` + `tools/qa_all.sh` | 自动 QA（字量、闪现、叠字、软锁），说明见 `docs/QA_自动检查.md` |
| `data/` | 剧本 JSON、物品表、成就、制作人员 |
| `art/` `audio/` `fonts/` | 素材；`tools/*.py` 生成部分美术 |
| `docs/` | 设计文档、夜测报告、台词表 |

## 3. 当前进度（2026-11-07）

| 部分 | 状态 | 文档 |
|---|---|---|
| 开场（耳机 → 标题 → 下落 → 坠毁 → 起身） | 可玩，11-07 调整了下落天气和节奏（见改动记录） | `level_forest.gd` 文件头注释 |
| 第一章 森林（木星） | 从头到「未完待续」卡能跑通 | `docs/forest_chapter.md` |
| 飞行一（驾驶舱） | 可玩 | `docs/flight_sky_contract.md`、`docs/phone_and_cockpit_contract.md` |
| 第二章 河流篇 | 可玩，四种开头 | `docs/river_plan.md`、`docs/river_rooms_contract.md`、`docs/第二章_*.md` |
| 终章 + 结局 + 尾声 | 三个结局都能到「全剧终」 | `docs/第三章计划.md`、`docs/river_and_beyond.md` |
| 闪回（四次） | 可玩 | `docs/闪回_实现说明.md` |
| 已知待定事项 | **大象还没有图**（最大一项）；其余见夜测汇总「要你定的」 | `docs/夜测_11-05_汇总.md` |
| 英文翻译 | 部分（未翻的回落中文） | `docs/en_translation_brief.md`、`docs/en_glossary.md` |

最近一次全量回归：11-05 夜（`tools/qa_all.sh`），0 闪现 0 叠字 0 软锁。

## 4. 协作约定

- 新增或修改玩家可见内容时，默认在同一次改动中同步更新简体中文（`zh`）、英语（`en`）和法语（`fr`），包括剧情、界面、物品、提示和网页加载文案。只本地化玩家看到的文本，代码标识、资源路径和格式占位符保持原样。
- 仓库根目录 `The-Cloud/` 是 git 仓库（origin: github.com/mu142857/The-Cloud）；`docs/forest_chapter.md` 约定 AI 不要 git commit，提交由人来做。改代码前先读要改的那个文件的文件头注释，项目习惯把「为什么这么做 + 作者原话 + 日期」写在注释里，新改动沿用。
- 改完至少跑：`--story_check`（剧本）和相关段落的 `--stage=` / `--beat=` 截图；大改跑 `tools/qa_all.sh`。
- 开场相关调试：`--stage=title|crash|play`，`--qa_live`（`QA_CAMJUMP` 等镜头跳检查）。
- 在下面「改动记录」追加：日期、谁（人名或 AI 名）、改了哪些文件、为什么、怎么验证 / 还没验证什么。

---

## 5. 改动记录（新的写在最上面）

### 2026-12-23 · Claude（桌面会话）· 合入 main 最新版；偷窃试玩窗口改到左下角

- 作者：「pull 最新的版本，然后把偷盗迷你游戏放在左下角，摸鱼的时候游玩」。
- 把 `origin/main`（494e05b）合进偷窃原型分支，只有本文件冲突，两边的改动记录都保留。
- `scripts/steal_test.gd`：试玩窗口从屏幕右下角改到左下角（任务栏上方，离边 24 像素），- / = 切倍数时也贴着左下角。玩法没动。
- 作者：「能不能做到置顶」→ `scripts/steal_test.gd` 的试玩窗口始终显示在其他窗口上面。只影响这个试玩场景，正式游戏不变。
- `scripts/steal.gd` `_draw_bag()`：修第三版的显示错误。负高的矩形是原地翻转，位置却填了 `AREA.end.y`，背包底图和两条皮带挡板画到了屏幕外（挡板看不见但照样会弹开钩子）。
- 验证：`--import` 无报错；`steal_test.tscn -- --auto` 偷光 6 件，剩 41 秒；主场景 headless 跑 1800 帧无脚本报错；开窗口看过位置和画面。没跑 `qa_all.sh`。

### 2026-12-09（四） · Claude（桌面会话）· 偷窃原型第三版：手从包底伸进来、蓄力发射、卡通手套，关掉被发现

- 作者：「没那么容易被发现」「钩子顶端应该是卡通手套，有几帧抓取的动画」「默认从屏幕底部出发」「决定方向以后根据蓄力决定抓取的速度」「把被发现这个设定暂时删除」。
- `scripts/steal.gd`：
  - `DETECTION := false`：「!」、被发现次数、走神条、石子 / 露脸都不显示也不起作用（代码留着，改回 true 就回来）。摊主还是会自己转头（只是动画）。
  - 出发点改到包底正中（`ORIGIN` 240,254），拉链开口画在包的下边。包整个上下翻：`bag_inside.png` 倒着画，`DIVIDERS` 和东西位置都按 y' = 348 − y 翻过，难度布局不变（蓝石头还是要借右墙）。瞄准范围改成往上的 −172°～−8°。
  - 蓄力：按住空格蓄力（1 秒满），松开发射；伸出去的速度 150～520 像素/秒。左栏换成操作提示 + 竖的蓄力条（满了闪）。
  - 手套：`GLOVE` 三帧像素图（张开 / 半握 / 握拳，14×14，写在代码里，本机 Python 没有 PIL 跑不了 steal_art.py）。蓄力时手指抖（越满越快）；伸出去张开；碰到东西或伸到头停 0.2 秒合拢成拳再收回；抓着东西握拳，空手半握。
  - 修了自动玩：角度变成负数后 `best_a >= 0` 判断失效，永远不出手。
- `tools/steal_art.py`：文件头注明包图被翻着画、claw.png 不用了。
- 验证：Godot 4.7.2 headless 编译无报错；`steal_test.tscn -- --auto` 一轮偷光 6 件（含蓝石头），剩 41 秒。**没开窗口看过画面**：手套像素图、翻过来的包、蓄力条都要作者实际看一眼。
- 已知设计问题：现在蓄满永远最好（只有速度，没有代价），之后可能要给满蓄力加点代价，或者做成来回摆的力度条。

### 2026-12-09（四） · Claude（桌面会话）· 修游戏打不开：偷窃脚本编译报错

- 作者反馈「游戏打不开了」。原因：`scripts/steal.gd` 第 690 行 `var sx := round(...)`，`round()` 返回 Variant，项目把「从 Variant 推断类型」的警告当错误，整个脚本编译失败，连带 `steal_test.gd` 也加载不了。
- 改成 `roundf(...)`，只动了这一行。
- 验证：Godot 4.7.2 headless `--check-only` 检查 `steal.gd` / `steal_test.gd` / `main.gd` 无报错；`--import` 全项目无报错；`main.tscn` 和 `steal_test.tscn` 各跑 300 帧无报错。没有开窗口实际试玩。

### 2026-12-09（四） · Claude（云端会话）· 偷窃原型第二版：只用键盘、瞄准变慢、美术换成项目风格

- 作者试玩第一版：「手感太差，应该是不能用鼠标……纯粹键盘瞄准，不然太简单，然后瞄准需要慢一点」「这个美术……和游戏本体的美术风格完全不符合」。
- `scripts/steal.gd`：
  - 去掉鼠标（瞄准、点按钮都没了）。←→ / A D 瞄准 35°/秒，按住 Shift 12°/秒微调；空格发射，1 石子，2 露脸。
  - 摊主用河流市集的 `art/characters/vendor`（待机 4 帧、100ms 一帧），看包时朝右，走神时转过去；头上的「!」、被丑到的波浪线跟着它。
  - 包里的东西换成现有物品图标（通勤卡、一瓶河水、音乐盒、蓝色石头、铜铃、弹簧，先借用，正式版换成摊主自己的），碰撞大小按图标算。
  - 面板、格子用 UITheme 的深青绿；偷到的东西在右边显示成 20×20 小格（和驾驶舱托板一样）。
- 新增 `tools/steal_art.py` → `art/steal/`：包里面（衬布斜纹、包口阴影、缝线、皮革包边、隔层皮带）、黄铜拉链齿 / 拉头、钩爪、石子，颜色取自背包重画。`--preview 目录` 拼一张整屏示意图，`docs/偷窃_预览.png` 就是它。
- 验证：还是没有 Godot。Python 照搬反弹代码，换了碰撞大小后 6 件都打得到（蓝色石头、弹簧至少反弹 1 次）。新图第一次打开编辑器会自动导入。

### 2026-12-09（三） · Claude（云端会话）· 偷窃最小原型

- 作者：「先做偷窃的最小原型吧……任务的立绘在最上方，然后中间是游戏区域，左边和右边或许有空间去放置一些道具和其他的状态栏」。
- 新增 `scripts/steal.gd`（玩法全在这一个文件，规则和操作写在文件头）：
  - 拉链转场（纯黑底，拉头从左拉到右，两排齿散开，立绘 + 游戏区从下面滑上来；结束时反过来）；
  - 上：目标立绘（占位小人，看包时眼睛朝下）+ 走神条；中：背包（游戏区）；左：道具（石子 ×4、露脸 ×1）；右：倒计时 60 秒、被发现次数、偷到的东西；
  - 自由瞄准（鼠标或 ←→），激光只画到第一次反弹后一小段（L 键画全，测试用）；钩爪碰包壁 / 隔层反弹，最多 3 次；东西越重收得越慢；
  - 钩爪在包里、对方又在看包，头上的「!」涨满 = 被发现：东西掉回去，三次就结束这一轮；
  - 6 件东西（金表、水瓶、旧书、宝石、罐头、钥匙），价值隐藏，结算画面给测试看。宝石在隔层后面，得借右墙反弹；钥匙压在横板下面。
  - 文字中英法三语。声音先借项目里现成的（拉链声暂时用 `wire_scrape`，要补真的拉链声）。
- 新增 `scripts/steal_test.gd` + `scenes/steal_test.tscn`：单独试玩（F6），右下角 480×270 小窗口，- / = 切倍数，M 静音，`-- --auto` 自动玩打 `STEAL_QA`。
- 验证：容器里没有 Godot，**没有在引擎里跑过**。用 Python 照搬了反弹 / 瞄准的代码，确认 6 件东西都有角度打得到（宝石最少反弹 1 次，钥匙最少 1 次）。第一次打开请先看有没有报错。

### 2026-12-09（二） · Claude（云端会话）· 小偷设计稿：所有物品都能烧能换、珍宝警告、描述里的「了解到的信息」

- 作者：「只要是物品就可以烧，就可以交换。但是主动送给他的物品……珍宝的闪光标签，在交换或者在烧掉的时候，还会弹出一个警告」「物品描述里面，会自动的加上……根据对话和了解信息以后的数据……中横线的小列表形式」。
- `docs/小偷玩法_设计.md`：第四节改成这一版（去掉赃物 / 珍藏两套规则）；第五节加「了解到的信息」（flag 打开、三语、不显示数字）。
- 只改了文档。

### 2026-12-09 · Claude（云端会话）· 弹射滑翔作废，主机制改成小偷玩法（设计稿）

- 作者：「之前那个发射火箭的想法可以作废了」「弹射滑翔的代码我们可以删掉了」。新设定：主角云是星际通缉犯、小偷、巨丑无比；主玩法像黄金矿工（倒计时、墙壁反弹、激光瞄准、注意力条：先吸引注意再偷）；拉链拉开当转场；追逐时随时伪装成场景、看得到淡红色视线锥、碰到进 QTE；隐藏货币（物品 × 地方 1～5 价值表，作者来填）。
- 删掉：`scripts/launch_glide.gd`、`scripts/glide_test.gd`、`scenes/glide_test.tscn`、`tools/glide_art.py`、`art/glide/ship.png`、`docs/弹射滑翔_原型.md`。下面 12-08 的三条记录留着当历史，里面提到的文件都已经不在了。
- `scripts/story_runner.gd`：去掉 `launch_glide` 步骤（COCKPIT_STEPS、分派、校验），和 12-08 之前完全一样。
- 新增 `docs/小偷玩法_设计.md`：已定的内容、给作者的建议（标了「待定」）、价值表格式和示例行（示例是占位）。
- 没有代码，没有在引擎里跑过。

### 2026-12-08（三） · Claude（云端会话）· 弹射滑翔第三版：照 Alto / 滑雪大冒险 / Burrito Bison 的手感重做

- 作者：「手感太怪了……参考 Alto's Adventure、滑雪大冒险，还有牛头猛男小熊软糖的游戏，他们的手感就很好」。
- `scripts/launch_glide.gd` 重写：
  - 收翅膀不再丢横向速度（第二版最怪的地方），只是重力变大往下扎。
  - 加起伏的缓坡地形：顺着坡落地加速；下坡加速、上坡减速；冲过坡顶飞起来；滑到停下才结束。
  - 地上点空格跳（花 10% 速度）。
  - 会弹的蘑菇 / 大嘴鸟 / 云团（掉得越快弹得越高）；石头撞上掉速。
  - 镜头飞得越高拉得越远；弹起顿帧 + 震屏；扬土、气流。
- `docs/弹射滑翔_原型.md` 按第三版重写（学了哪些手感、操作、数值、模拟结果）。
- Python 模拟修掉「狂按跳白赚能量」「冲过坡顶飞不起来」。
- **没验证**：仍然没有 Godot，没进游戏。

### 2026-12-08（二） · Claude（云端会话）· 弹射滑翔第二版：翅膀 = 空格

- 作者试玩第一版：「现在差很多，需要能够有一个滑翔的感觉，最开始应该弹出去很多……如果不展开翅膀，就几乎九十度朝地面飞，但是如果按了空格键，就会展开滑翔功能……先去掉那些升级功能」。
- `scripts/launch_glide.gd` 重写：
  - 发射更猛（能到 500～740 像素高）。
  - 按住空格 = 展开翅膀滑翔（速度稳在约 140、约 3.5 比 1 往下）；松开 = 收翅膀，几乎垂直往下掉。
  - 收着翅膀砸到障碍物 = 往前上方 55° 弹出去（掉得越快弹得越远）；张着翅膀撞上 = 掉速。
  - 翅膀用代码画在船背上，张开 / 收起有 0.12 秒动画。
  - 去掉改装、零件、推进；落地只显示距离 + 弥洛一句话，空格再弹。
- `scripts/glide_test.gd`：自动玩的输出去掉零件 / 改装。`docs/弹射滑翔_原型.md` 按第二版重写。
- Python 照脚本逻辑模拟：一直滑翔约 700 米（靠顺风第 12 轮过）；砸得准的自动玩第 1 轮就过。
- **没验证**：仍然没有 Godot，没进游戏。

### 2026-12-08 · Claude（云端会话）· 弹射滑翔主机制原型（飞船版）

- 作者想要一个有学习曲线的主机制：「把主角通过某种方式发射出去……在天空中滑翔，看到障碍物以后可以按键去踩在障碍物上然后弹射起步」「就直接飞船呢，尝试一下」。
- 新文件：
  - `scripts/launch_glide.gd`：藤蔓弹弓发射 → 滑翔（俯仰、失速、推进）→ 空格往下踩障碍物弹起（碎石 / 云团 / 大嘴鸟 / 金属残骸）→ 落地进弥洛修理台花零件改装 → 再弹。飞到 1000 米通过。界面文字中英法三语。
  - `scripts/glide_test.gd` + `scenes/glide_test.tscn`：单独试玩（F6），`-- --auto` 自动玩。不管设置是不是全屏，都开成右下角 480×270 小窗口（作者在办公室测）；- / = 切 1～4 倍，M 静音，`-- --scale=2` 指定倍数。
  - `tools/glide_art.py` → `art/glide/ship.png`：驾驶舱远景船缩小、翻成机头朝右。
  - `docs/弹射滑翔_原型.md`：玩法、数值、和「没有失败」硬规矩的冲突（要作者定）、以后怎么铺到各章。
- `scripts/story_runner.gd`：`COCKPIT_STEPS` 挂上 `launch_glide`（剧本里还没用），校验里认 `goal`。
- 数值用 Python 照脚本逻辑模拟调过（不踩的玩法第 11 轮靠顺风能过，踩得准的 8 轮）。
- **没验证**：这台机器装不上 Godot，没跑 `--check-only`、没进游戏、没看画面、没听声音。第一次打开先看有没有脚本错误。

### 2026-12-07 · Claude · Steam 版新工程 + 场景设计文档
- 新开 Steam 版工程 `../cloud_steam/`（本工程不动），接了冰脉城十个区域：晨能走、跳、爬梯、进门，headless 自测 581 项全过。详情看那边的 `PROJECT.md`。美术还在本工程画，改完到那边跑 `tools/sync_art.sh`。
- 新文档 `docs/场景设计原则.md`（作者要的探索欲：起伏、超屏结构、远处地标、渐变、建筑分等级、可爬；先设计再画三步和关卡）；`docs/雪原地下城_地图.md` 第二版（按区分、系统一间、只定逻辑）；`docs/codex_新星球简报.md` 加第 8 节（Codex 负责场景设计）。

### 2026-12-07 · Codex · 灯骨湖矿洞光影返修

- 修改 `tools/snow_deepvein_art.py` 与 `art/snow_deepvein/`。去掉吊轮实心底和钢梁整圈暗线，磅房、东西闸嵌入岩肩。按层重画冰光、湖岸倒影、远处采场、近处冰缘和矿灯。保留行走数据与场景脚本。
- 第 3 至 7 轮共 70 对同机位图均有像素变化。七层无悬空块，8141 个落脚点无空洞或待机遮挡。隔离工程首次持续按下越过支路锚点，调整测试按键后重新导入并走通 24 个节点，19229 次图层检查最大偏差 0。小奥斯卡十四镜无 FAIL，仍有色块密度等 WARN。未做有窗口验收。 [同机位对照](art/snow_deepvein/_preview/冰光返修/前后对照.png) · [主路动图](art/snow_deepvein/_preview/行走与攀爬.webp) · [逐轮问题和联测](art/snow_deepvein/_preview/冰光返修/返修记录.md)

### 2026-12-07 · Codex · 雪原地下城扩建 · 吊轮井

- 重画地表和五层地下街景。主街撤去公开直梯，靠门进东西井、三条生活街与初照台。井口保留货梯。门边按住 Tab 显示中、英、法路牌，随游戏设置选一语。
- `tools/snow_spindle_art.py`、`art/snow_spindle/`、`scenes/snow_spindle_test.tscn`、`scripts/snow_spindle_test.gd` 和 `docs/区域设计/snow_spindle.md`。三轮 30 对。第三轮抽查移动画面发现悬空，增加随行轿厢并改为站姿。重新导入，复测五段上下行共 860 个移动帧，轿厢均贴合脚点。十区共 197 个路段、41 组双向门、5 个单向出口。正式素材同步至隔离工程。首次沙盒证书错误，临时按键脚本类型错误。修正后重跑导入和全套无窗口联测，87 入口、82 回程、139 项设备和权限断言通过，视差最大测量误差 0。未接正篇，未运行整部剧情。 [画面](art/snow_spindle/_preview/final_1920.png) · [全城走法](art/snow_spindle/_preview/扩城/十区门路.md) · [自查和联测](art/snow_spindle/_preview/交付与逐轮自查全文.md)

### 2026-12-07 · Codex · 雪原地下城扩建 · 归班街

- 三街各连续走 2316 像素。冷街有晾衣、冰窟和当铺，中街有学校、排屋和配给棚，暖街有果树、花园和商廊。九扇门双向通行。
- `tools/snow_quarters_art.py`、`art/snow_quarters/`、`scenes/snow_quarters_test.tscn`、`scripts/snow_quarters_test.gd` 和 `docs/区域设计/snow_quarters.md`。两轮 24 对，另做分层和构件复核。住户、摊贩是静态画面。 [画面](art/snow_quarters/_preview/final_1920.png) · [全城走法](art/snow_spindle/_preview/扩城/十区门路.md) · [自查和联测](art/snow_spindle/_preview/交付与逐轮自查全文.md)

### 2026-12-07 · Codex · 雪原地下城扩建 · 初照台

- 地下公园接溜冰场、托灯铜掌和广场。穿过票厅到地下影戏院。断电切换人造日光，冰上滑手往返。
- `tools/snow_solarium_art.py`、`art/snow_solarium/`、`scenes/snow_solarium_test.tscn`、`scripts/snow_solarium_test.gd` 和 `docs/区域设计/snow_solarium.md`。两轮 16 对。影片是静态画格，未加音轨。剧院口草叶会掠过衣摆。 [画面](art/snow_solarium/_preview/final_1920.png) · [全城走法](art/snow_spindle/_preview/扩城/十区门路.md) · [自查和联测](art/snow_spindle/_preview/交付与逐轮自查全文.md)

### 2026-12-07 · Codex · 雪原地下城扩建 · 井壁暗梯

- 按作者希望把梯子移进两个独立暗井。西井换居住层，东井验票下工业和矿层。相机跟随各自的竖井，窗外可以看见对街。
- `tools/snow_stair_art.py`、`art/snow_stair/`、`scenes/snow_stair_test.tscn`、`scripts/snow_stair_test.gd` 和 `docs/区域设计/snow_stair.md`。三轮 21 对。测试了东西换层、断电和许可，保留原有设施里的维修梯。 [画面](art/snow_stair/_preview/final_1920.png) · [全城走法](art/snow_spindle/_preview/扩城/十区门路.md) · [自查和联测](art/snow_spindle/_preview/交付与逐轮自查全文.md)

### 2026-12-07 · Codex · 雪原地下城扩建 · 矿背斜

- 重建井壁、晶簇和运矿桥，增加通灯骨湖的东西口。旧直梯改作八对检修门。绞索台门直通下层旧矿。
- `tools/snow_orefold_art.py`、`art/snow_orefold/`、`scenes/snow_orefold_test.tscn`、`scripts/snow_orefold_test.gd` 和 `docs/区域设计/snow_orefold.md`。三轮 20 对。救援架末段重接，旧矿单向落点保留。 [画面](art/snow_orefold/_preview/final_1920.png) · [全城走法](art/snow_spindle/_preview/扩城/十区门路.md) · [自查和联测](art/snow_spindle/_preview/交付与逐轮自查全文.md)

### 2026-12-07 · Codex · 雪原地下城扩建 · 灯骨湖

- 从凿岩面走完运矿站、冰湖和冰脊后由热隙返回。宽 7040，主路约 7144 像素，岔路可下探旧衣台、上观冰檐。
- `tools/snow_deepvein_art.py`、`art/snow_deepvein/`、`scenes/snow_deepvein_test.tscn`、`scripts/snow_deepvein_test.gd` 和 `docs/区域设计/snow_deepvein.md`。两轮 28 对。布局初稿缺标注，已保留原图并补标。 [画面](art/snow_deepvein/_preview/final_1920.png) · [全城走法](art/snow_spindle/_preview/扩城/十区门路.md) · [自查和联测](art/snow_spindle/_preview/交付与逐轮自查全文.md)

### 2026-12-07 · Codex · 倾钟埠西绞轮断梁和七层复查

- 作者发现辐孔后的梁像被截断。改了 `tools/fungal_bellworks_art.py` 和 `art/fungal_bellworks/`。后梁与绞轮共用轴心，另修梯脚托座、地磅基座、废箍、远船扶手、旧堤、吊钩和近草根。未改路线、门或其他房间的画面。
- 外景第九、十轮留下 13 对前后镜头。七层按四倍分成 77 块审阅。常规 `--check` 增加构件检查，`--audit` 核对导出层并另存可见分块。旧图 61 个梁颈截面中有 16 个不完整，修后为零。14 张外景分层与预览独立复绘一致。干净副本无窗口巡检四区 37 段、过门 11 次，16 张纹理一致，未见视差误差或引擎报错。风格检查仍有碎色等警告。
- [拆下轮子前后](art/fungal_bellworks/_preview/花潮返修/绞轮接头/取下轮子看后梁.png) · [七层和构件复核](art/fungal_bellworks/_preview/花潮返修/分层审查/记录.md) · [四区验收](art/fungal_bellworks/_preview/质感精修/运行验证/正式验收.md)

### 2026-12-07 · Codex · 真菌星倾钟埠的卸料钟、地磅和分拣井

- 更新 `tools/fungal_bellworks_art.py`、`tools/fungal_weighhouse_art.py`、`tools/fungal_dropwell_art.py`、对应的分层和预览，以及本区设计与进度记录。外景把菌洲和步道分层，撤掉挡水的沉船，重画破口、绞轮、寄生根和检修梯。手车由低坡进地磅，工人由左窗领票。井底能看见洗渣水流过缺齿的栅栏。
- 外景八轮、磅房和分拣井各两轮。核过 60 对四倍全景、独立复绘的 31 张图和 16 张实际加载纹理。四区按原配置在干净副本中无窗口导入，走了 37 段、过门 11 次，无引擎报错或警告。风格检查仍有色数和碎色等警告。沿用原路线，设备是静态画面，未做战斗或开窗验证。
- [卸料钟前后](art/fungal_bellworks/_preview/花潮返修/钟脚_同位对照.png) · [逐轮问题原文与证据](art/fungal_bellworks/_preview/花潮返修/逐轮问题与核对.md) · [路线动画](art/fungal_bellworks/_preview/行走与攀爬.webp) · [引擎验收](art/fungal_bellworks/_preview/质感精修/运行验证/正式验收.md)

### 2026-12-07 · Codex · 倾钟埠外景与三间室内质感精修

- 外景六轮，浮桶宿舍、工人磅房、分拣井各四轮。远水与浅滩分层，票秤镇后街隔水分成修筏棚、绞盘房和晾货间。重画钟根后的废船舷板、上梯的破铸耳与钟顶平台。原有路线与门位不变。
- 修正按 E 过门时旧场景处理按键的顺序。四区在干净临时目录使用原项目配置运行 headless，实走 37 段并过门 11 次。16 张引擎纹理与交付 PNG 的可见像素及透明度一致。没有打开游戏窗口或验证战斗。
- [中景改前改后](art/fungal_bellworks/_preview/质感精修/中景同位对照.png) · [十八轮问题清单与四倍证据](art/fungal_bellworks/_preview/质感精修/本轮自查全文.md) · [引擎验收](art/fungal_bellworks/_preview/质感精修/运行验证/正式验收.md)


### 2026-12-07 · Codex · 峡谷翻层故岸

- 从洗砂浅滩走进翻卷的古河床，可经低洞或折返登岸，路线高差 671 像素。上岸通风筛的高锚，下岸通卸料口，西侧水闸决定验色房的水往哪里流。
- 新区域 `canyon_foldshore` 的设计、原尺寸布局、双稿选择、行走线、各轮问题和像素对照均在对应目录。已用项目 headless 脚本导入并加载，验证路线与相关入口。未在窗口手玩。

### 2026-12-07 · Codex · 峡谷风筛天阶

- 从卷起的卸料布走到主筛，沿绳梯登上高锚。路线高差 635 像素，高、低两扇门各回到故岸同一高度的路。
- 新区域 `canyon_windstairs` 的设计、原尺寸布局、双稿选择、行走线、各轮问题和像素对照均在对应目录。已用项目 headless 脚本导入并加载，验证路线与相关入口。未在窗口手玩。

### 2026-12-07 · Codex · 峡谷验色房

- 浅滩前门和风阶后门夹着一座验色房。穿过水碗和干瓷样墙可以换路，工人的水碗会随故岸水闸改变。
- 新区域 `canyon_colorhouse` 的设计、原尺寸布局、双稿选择、行走线、各轮问题和像素对照均在对应目录。已用项目 headless 脚本导入并加载，验证路线与相关入口。未在窗口手玩。

### 2026-12-07 · Codex · 冰脉城中央吊轮井

- 五层城市由 458 像素导轮、公共折梯和货梯贯通，工牌、通行证和断电各有不同的进矿路。
- 新区域 `snow_spindle` 的设计、原尺寸布局、双稿选择、行走线、各轮问题和像素对照均在对应目录。已用项目 headless 脚本导入并加载，验证路线与相关入口。未在窗口手玩。

### 2026-12-07 · Codex · 冰脉城矿背斜

- 从换班口抵达斜钻机、旧矿和地热裂隙，路线高差 944 像素。
- 新区域 `snow_orefold` 的设计、原尺寸布局、双稿选择、行走线、各轮问题和像素对照均在对应目录。已用项目 headless 脚本导入并加载，验证路线与相关入口。未在窗口手玩。

### 2026-12-07 · Codex · 冰脉城废料压缩站

- 两条滑道单向入站，暖排气管回地表，空运罐单向通往真菌星。
- 新区域 `snow_waste` 的设计、原尺寸布局、双稿选择、行走线、各轮问题和像素对照均在对应目录。已用项目 headless 脚本导入并加载，验证路线与相关入口。未在窗口手玩。

### 2026-12-07 · Codex · 冰脉城地热发电站

- 断开总闸后扫描门失效、货梯停止，维修梯接暖站与矿车。
- 新区域 `snow_power` 的设计、原尺寸布局、双稿选择、行走线、各轮问题和像素对照均在对应目录。已用项目 headless 脚本导入并加载，验证路线与相关入口。未在窗口手玩。

### 2026-12-07 · Codex · 冰脉城融冰供暖站

- 热与水共用阀廊，分流连动冷层与高管温室。
- 新区域 `snow_heat` 的设计、原尺寸布局、双稿选择、行走线、各轮问题和像素对照均在对应目录。已用项目 headless 脚本导入并加载，验证路线与相关入口。未在窗口手玩。

### 2026-12-07 · Codex · 冰脉城通风竖井

- 切断风机后可穿过叶轮，井底通工人居民区。
- 新区域 `snow_fan` 的设计、原尺寸布局、双稿选择、行走线、各轮问题和像素对照均在对应目录。已用项目 headless 脚本导入并加载，验证路线与相关入口。未在窗口手玩。

### 2026-12-07 · Codex · 真菌星倾钟埠

- 菌林经过漏料沟和票秤镇抵达倾倒的卸料钟。主路高差 706 像素，三座小房间可进入。
- 新区域 `fungal_bellworks` 的设计、原尺寸布局、双稿选择、行走线、各轮问题和像素对照均在对应目录。已用项目 headless 脚本导入并加载，验证路线与相关入口。未在窗口手玩。

### 2026-12-07 · Codex · 漏斗背面分拣井

- 419 像素爬高，井口回卸料钟，中层门通磅房。
- 新区域 `fungal_dropwell` 的设计、原尺寸布局、双稿选择、行走线、各轮问题和像素对照均在对应目录。已用项目 headless 脚本导入并加载，验证路线与相关入口。未在窗口手玩。

### 2026-12-07 · Codex · 工人磅房

- 磅房街门、夹层与井口有可走路线。
- 新区域 `fungal_weighhouse` 的设计、原尺寸布局、双稿选择、行走线、各轮问题和像素对照均在对应目录。已用项目 headless 脚本导入并加载，验证路线与相关入口。未在窗口手玩。

### 2026-12-07 · Codex · 浮桶宿舍

- 废料桶改成双铺住宅，能从票秤镇进屋、上床沿再返回原路。
- 新区域 `fungal_raftloft` 的设计、原尺寸布局、双稿选择、行走线、各轮问题和像素对照均在对应目录。已用项目 headless 脚本导入并加载，验证路线与相关入口。未在窗口手玩。

### 2026-12-07 · Codex · 蘑菇星废弃工人小镇

- 新增 `fungal_town_ruin` 的生成脚本、七层贴图和独立行走场景。屋顶和窗菌调用花潮定稿的伞与柄画法。倒桶、发光污液、工人消洗间和远处抓斗在同一条 1920 宽旧街上，平台只画外观。自选能同时看全工房和处理站的很亮稿。
- 两轮四倍自查分别六项和七项，原图、清单、像素差和 MD5 在 `art/fungal_town_ruin/_preview/selfcheck/`。零悬空，三个镜头均 0 FAIL、6 WARN。一次隔离 headless 导入和一次场景加载，验证行走、落脚、七层位移与孢子漂移；未开窗口。

### 2026-12-07 · Codex · 雪原地下城上层居民区

- 新增 `snow_upper` 生成脚本、七层贴图和测试场景。冷丁香冰壁里凿出的矿工住舱背靠通风井，配给牌与装矿车分别落在住区和运矿路上。巷道宽 1920，独立主层平台只画外观。
- 很亮稿留下吊笼后的井口。两轮四倍自查各六项，三镜头比较和 MD5 在 `art/snow_upper/_preview/selfcheck/`。无悬空，风格检查各镜头为 0 FAIL，5／4／5 WARN。用隔离项目进行一次 headless 导入和一次场景加载，验证行走、脚点和七层位移。未开窗口。

### 2026-12-07 · Codex · 重画雪原针叶林的冻瀑地段

- 保留原雪原定稿白天的天、山脊、远林三层（逐像素比对一致），恢复双层细雪和近岸深色云杉。重画两级岩槛、露出背岩的冰帘、堆在潭口的碎冰与压在冰面下的倒影。很亮稿保留了冰脚与晨之间的距离。旧版预览留在 `art/snowfield_icefall/_preview/previous_ice_teeth/`。
- 两轮四倍自查各六项，清单、原图和像素差留在 `selfcheck/`。三镜头均无悬空，风格检查各有五项警告、零项失败。首次 headless 测试发现 GDScript 类型推断错误，修正后重新导入和加载均无报错，七层位移、飘雪和落脚通过。

### 2026-12-07 · Codex · 峡谷新增「狭缝峡谷」

- 新增 `tools/canyon_slot_art.py`、`art/canyon_slot/` 和对应的测试场景与脚本。沿用原峡谷很亮档左斜光及 Strata 沉积层，把岩层映射到冲刷出的弯壁上；峡缝光尘位于晨背后。自选很亮的转弯稿。
- 两轮四倍自查各 6 项，三镜头 MD5 和像素差保存在 `_preview/selfcheck/audit.json`。悬空 0，风格检查三镜头 0 FAIL、分别 6/6/5 WARN。临时隔离工程各跑一次 headless 导入和场景加载，CANYON_SLOT_QA PASS，落脚和八层位移验证通过。未开窗口。

### 2026-12-07 · Codex · 雪原新增「冻住的瀑布」

- 新增 `tools/snowfield_icefall_art.py`、`art/snowfield_icefall/` 和对应的测试场景与脚本。沿用定稿阴天、右上光和雪压针叶树，新增分流冰帘、片岩崖、结冰潭和碎冰足；自选很亮档。
- 两轮四倍自查各 6 项。三镜头每轮像素差、MD5 和前后图均存入 `_preview/selfcheck/`。悬空 0，风格检查每镜 0 FAIL、5 WARN。隔离工程一次 headless 导入与加载，ICEFALL_QA PASS，移动、落脚和实际视差均通过，未开窗口。

### 2026-12-07 · Codex · 巨菌沼泽「花潮」重绘

- 重写 `tools/fungal_codex_art.py` 和 `art/fungal_codex/` 七层像素美术，沿用 `scenes/fungal_codex_test.tscn`。前一版缺墨绿色，这次用莓红花伞、垂丝凝露、墨绿芦叶和浮叶岛。试三套构图，自选很亮档。旧图留在 `_preview/previous/`。
- `scripts/fungal_codex_test.gd` 保留两组漂移孢子，给亮芯添两档微光。`--qa` 加测镜头往返中七层的实际位移。
- `_preview/selfcheck/` 留有两轮四倍改图、清单与像素差。第一轮修褶根、垂丝和水线，第二轮调整日轮与晨的留白、湿苔和泥岸。三个镜头绿系面积 16.77% / 18.42% / 17.43%（OKLCh h 125–200°，C > .02）。悬空 0，block_room 检查每镜 0 FAIL、6 WARN，涉及色数、色相与碎色块。
- 仅在白名单临时工程用 `tools/gt_headless.sh` 跑一次导入和一次场景加载，日志无报错，FUNGAL_QA PASS。落脚误差 0，最大层位移误差小于 0.001 像素。只看了 Python 合成图，未开窗口看动态。

### 2026-12-07 · Claude（巨菌沼泽对比会话）· 巨菌沼泽（fungal_claude）视差小样，两轮 4 倍自查

- 新增 `tools/fungal_claude_art.py` → `art/fungal_claude/*.png`（sky + ridge / distant / far / midfar / mid / main / front，比例同峡谷），`scenes/fungal_claude_test.tscn`、`scripts/fungal_claude_test.gd`（+ Godot 生成的 `.uid`）。晨在苔岸上左右走；孢子是运行时画的（两层，慢慢往上飘、微微发光），不烤进图层。没改共用文件。
- **身份色**：品红 / 暗紫（OKLCh h 300→352，暗部偏紫、亮部偏品红；菌盖彩度 .08~.12，和雪原低彩度的冷丁香分开）。互补色只有岸上几簇发光的黄绿小菌。
- **造型**：细高微弯的巨型伞菌（宽平伞盖 + 凸顶 + 鳞片、下垂的菌环、泡在水里的菌托、拱形菌褶），钟形菌丛，高脚杯菌，枯树上的层孔菌；全部立在镜子一样的水里，倒影逐行错开、被水纹打断。比例靠一棵枯树读出「比树还高」。
- **选档**：出了三档缩略稿（`_preview/thumbs/`；选档时的初稿在 `thumbs/选档时的初稿/`），这次不等作者、自己挑了「很亮 · 雾里的上午」：作者前两颗都选最亮档；晨身后那一条亮度中位 .74、色相 325（斗篷 L .39~.55、h 18~37），晨是清楚的暖色暗剪影。中亮档晨身后只有 .56，和斗篷贴得太近；夜光是备选档。`--preset mid|glow` 可换。
- **交付预览**：`art/fungal_claude/_preview/final_cam_0.png`、`final_cam_300.png`、`final_cam_640.png`（480×270，晨在屏幕 x=200，叠了一帧孢子）、`final_1920.png`（cam 0 放大 4 倍）、`layers.png`（逐层叠）。
- **自查**：`_preview/selfcheck/round1_问题清单.md`（10 条：菌褶条形码和横贯的发光线、杯菌发黑、岸面横带和滴漆样垂苔、岸上粉色「药丸」、苔丘像飞碟、晨身后风纹太多、鳞片像噪点、倒下的菌柄像木板、柄上像窗户、太阳像靶子）和 `round2_问题清单.md`（7 条：苔丘贴水的长亮线、菌柄像长凳、钟菌像帐篷、云描边、前景挡晨、倒影太重、杯菌抢晨）；对照图 `round1_*.png`、`round2_*.png`（左改前右改后，4 倍），改前改后的整张在 `r1_before/`、`r1_after/`、`r2_before/`、`r2_after/`。
- **验证**：悬空自检全 0；alpha 只有 0/255。风格检查器（block_room）0 FAIL；WARN 是色数、孤立像素：都在远处 1~3 像素宽的细菌柄边上（空气透视逐行混色），4 倍看不出噪点。`tools/gt_headless.sh` 跑过 `--import` 和场景 400 帧，无报错。没开窗口，孢子的动态没看过。

### 2026-12-07 · Codex · 巨菌沼泽（fungal_codex）可走小样与两轮自查

- 新增 `tools/fungal_codex_art.py`、`art/fungal_codex/`、`scenes/fungal_codex_test.tscn` 和 `scripts/fungal_codex_test.gd`。七层视差，晨可以左右走，孢子在两层间上升、漂移并微微发光。暗葡萄紫到品红，贝壳伞、钟菌、老棚菌和叠生耳菌各有侧面轮廓，倒影附着在所在图层的水线上。
- 自选「很亮」档，保留亮雾和晨的砖红轮廓。按作者反馈从当时三张最终叠图重新做两轮 4 倍自查，压深菌柄根脚、水边石头和近处植物，再修遮挡、湿泥边缘与暖色倒影。清单、改前/改后全图和对照在 `art/fungal_codex/_preview/selfcheck/`。
- **图像验证**：按镜头 0 / 300 / 640，第一轮分别改动 88,160 / 88,040 / 87,755 个原尺寸像素，第二轮改动 12,286 / 16,899 / 20,124。最终三张图与第二轮改后图逐像素吻合，最终 4 倍图与第二轮改后 cam 0 文件逐字节一致。菌体悬空自检为 0，风格检查无硬性失败，色数与细碎色块仍有警告。
- **运行验证**：在隔离工程里用 `tools/gt_headless.sh` 执行一次 `--import` 和一次场景加载。七层贴图导入完成，场景自检 `FUNGAL_QA PASS`，模拟向右走 230 像素、向左走 264 像素，脚底误差 0，镜头与孢子坐标变化通过。macOS 证书读取、编辑器设置及用户日志写入有运行环境报错。没开窗口看动态画面。

### 2026-12-02（六） · Claude（锈红峡谷会话）· 峡谷定为「很亮」档，修奶沙线和方块山顶

- 作者选了「很亮」：`tools/canyon_art.py` 的 `PRESET` 改成 `"bright"`，`art/canyon/*.png` 现在是这一档。中亮和夜景 ember 只在 `_preview` 存档：`_preview/mid/`、`_preview/ember/`，第三轮的「很亮」在 `_preview/bright_round3/`。
- **奶沙层**：原来又直又亮、宽度一样，像画上去的线。现在厚度沿 x 胀缩（0~5 像素，有的地方断开），上沿多一层短的起伏，颜色压到只比相邻岩层亮一档左右。奶沙层单独用一个随机源，其他岩层的层序不变。
- **平顶山、拱门顶太方**：顶边加了 V / U 形缺口，两个顶角多半塌掉一块（剩一级更低的台）；崖侧加了光滑的凹进和凸出；崖边挂一两块快掉下来的石块（斜缝、往外歪 1 像素）。拱门顶用的是同一套。
- **验证**：悬空自检全 0。改前 / 改后在 `_preview/selfcheck/`（`0_cam000_before_after.png`、`1_mesa_4x.png`、`2_arch_4x.png`），上一轮的对照挪到 `selfcheck/round3/`。`gt_headless.sh` 跑过 `--import` 和场景 400 帧，无报错。没开窗口。

### 2026-12-02（五） · Claude（锈红峡谷会话）· 峡谷第三轮：改日景两档，岩石换成彩色沉积岩层

- **原因**（主会话转来作者的话）：「为啥都这么黑啊」——「主角亮、背景暗」是森林关的规矩，新星球不用。另外上一轮照河流篇石柱的做法画，石柱和河流篇太像。
- **改动**：
  - `tools/canyon_art.py` 重写：
    - 两档亮度：`mid` 是太阳刚落、天还亮；`bright` 是低角度斜阳、接近白天，有投影。`PRESET = "mid"` 写进 `art/canyon/`，`--preset bright` 换另一档。
    - 岩石语言：每层图共用一套沉积岩层，同一层里几座山的层线对得上。岩层分成几大段地层组：锈红、赭、暗紫褐，中间偶尔夹一条奶沙标志层。硬组是带竖向冲蚀沟的块状崖，软组是一层层的薄层斜坡，所以平顶山侧面自然成台阶；轮廓跟着软硬一凸一凹。
    - 光影：用圆润的高度场打光，分 5 档；暗部偏紫，不发黑。另有横向的风蚀浅凹槽和单向的交错层理。孤峰减到 3 根。
    - 主层：谷底沙面、干河床的淡色泥片，加两丛灰绿沙蒿当互补色。
    - 晨靠空气透视分开：越近地面越往淡紫灰的沙尘里褪，她身后比斗篷亮、色相偏紫，她是一个暖的暗剪影。
  - `scripts/canyon_test.gd`：晨身上的光改成日景（淡紫天光 + 左上方暖边光）；风沙改成浅沙色。
  - 夜景 ember 存档在 `art/canyon/_preview/ember/`：图层、预览和当时的脚本（`.txt`）都在。
- **验证**：两档都过了悬空自检（全 0）。晨背后亮度中位：mid .66、bright .75（斗篷 .39~.55）。预览在 `art/canyon/_preview/{mid,bright}/`。改前 / 改后对照在 `_preview/selfcheck/`，每张三栏：ember、mid、bright。`gt_headless.sh` 跑过 `--import` 和场景 400 帧，无报错。没开窗口。

### 2026-12-02（四） · Claude（雪原会话）· 雪原提亮：作者选定「阴天白天」为默认

- 作者：「为啥都这么黑啊」。新星球不用照森林关「主角亮、背景暗」压暗，晨靠暗的砖红压在亮雪上跳出来。出了暮光（中亮）、阴天白天（很亮）两档，**作者选了阴天白天**。
- `tools/snowfield_art.py` 加 `--time day|night|dusk`（`MODES` 表，默认 day）。画法全一样，只换三样：
  - 天空和远处褪色的目标明度（按高度）。
  - 东西的明度映射（`remap`，单调分段线性）：针叶、树干还是深的，雪拉到 0.7~0.85。
  - 天光强弱、星星、近岸雪坡、前景剪影、前景雪堆、飘雪的明度。
- 亮雪的彩度收了一点，免得发粉；夜景最亮 0.6，不受影响。冷丁香配色没换。
- 图放在哪：
  - `art/snowfield/*.png` = 阴天白天（天 0.70~0.82，雪最亮 0.83，晨身后那一条中位 0.70，干净）。
  - 存档：`art/snowfield/alt/night/` = 第一、二轮的极夜，逐像素和当时一样；`art/snowfield/alt/dusk/` = 暮光（天顶 0.38，地平线天光约 0.8，雪最亮 0.75）。
  - 预览：`art/snowfield/_preview/day/`、`night/`、`dusk/`（cam_0 / cam_300 / cam_640、layers、chen_size_x4）。缩略稿和 selfcheck 还在 `_preview/` 根目录。
- `scenes/snowfield_test.tscn` 不加参数就是白天（贴图路径不变，暗角强度 0.55 → 0.2）。`scripts/snowfield_test.gd` 的飘雪默认换成白天的近白色；`--time=night|dusk` 运行时换成 `alt/` 里的七层图，飘雪颜色、暗角跟着换。
- 验证：三档悬空自检 0；三套图重新生成后和换位置前逐像素一样。`gt_headless.sh` 跑过 `--import` 和一次默认（白天）场景加载（240 帧），无报错。**没开窗口看过**。

### 2026-12-02（三） · Claude（锈红峡谷会话）· 峡谷第二轮：岩石造型、纹理、谷底重做

- **原因**（主会话转来）：岩石像人造的（砖楼、栏杆柱）；纹理像信号故障（横向拖影、错位条纹）；主层地面是一条平黑带；晨在拱门前时斗篷和岩石色相太近；远山是一整块色块。配色仍用 ember。
- **改动**：
  - `tools/canyon_art.py`：造型和上色照河流篇石柱的做法重写。
    - 造型：边缘用随机游走，加上风化缺口；孤峰细长、不对称，顶上压一块比柱身宽的扁石板；平顶山侧面是岩层台阶，山脚是碎石坡，顶边破碎；拱门顶一头高一头低，洞不规则。
    - 上色：只分几块大面，面的分界是折线。加了帽岩压在柱身上的自投影、几条带弧度的岩层线（层间只差一点颜色）、竖向裂缝和扁凹坑。
    - 新增 `distant` 层（视差 0.11），远山脚下加一条偏冷的淡沙尘带。中景后面加起伏的谷底。主层是沙面、岸的沉积层和卵石，x≈560 有一段下凹 5 像素的干裂河床。
    - 晨身后那一带压冷压暗：亮度中位 .206→.188，色相 14°→355°。
  - `scenes/canyon_test.tscn`：加 `Distant` 层。`scripts/canyon_test.gd`：`ground_y` 加河床下凹，和 Python 那边逐点核对过，一致。
- **验证**：自检全过（悬空 0、晨背后亮度统计）。改前 / 改后的 4 倍对照在 `art/canyon/_preview/selfcheck/`，第一轮的对照挪到 `selfcheck/round1/`。`gt_headless.sh` 跑过 `--import` 和场景 400 帧（晨自动走过河床），无报错。没开窗口。

### 2026-12-02（二） · Claude（雪原会话）· 雪原近景大树去「斑马纹」

- 反馈：近景几棵大云杉每层积雪一样宽、一样间距，每棵树都一样，像斑马纹。只改 `tools/snowfield_art.py` 的 `snow_tree` 和主层的树表，重生成 `art/snowfield/main.png`，其他六层逐像素没变，配色没动。
- `snow_tree` 加了 `vary` / `bend` / `dead` 三个参数，只有主层的大树开（`vary=1`），中景、远景照旧。新加的变化走另一条随机数，不打乱原来的。
  - 每根枝随机一种：压满雪（更厚、坠得更低，三成枝头垂一团雪）/ 普通 / 雪少（只剩一段）/ 几乎没雪（露出暗针叶、枝往上弹）。枝长也各不一样。
  - 太陡的那段不放雪（挂不住）。有雪的地方至少 2 像素厚，免得读成亮细线。贴着树干漏出的空洞填成暗针叶。树尖补一根连续的细锥。
- 六棵树拉开：高胖云杉 / 半枯稀疏云杉（`dead=0.45`，枯枝零星一小截雪）/ 顶被雪压弯的窄冷杉（`bend=-12`，矮到 205，弯顶露在画面里）/ 压满雪的大胖云杉 / 矮胖小云杉 / 细高冷杉。
- 主层积雪最亮一档从 L 0.60 压到 0.52。
- 验证：悬空自检 0；晨身后那一条中位 L 0.167。`gt_headless.sh` 跑过 `--import` 和一次场景加载（240 帧），无报错。改前 / 改后对照：`art/snowfield/_preview/selfcheck/6~10_第二轮_*.png`。**没开窗口看过**。

### 2026-12-02 · Claude（雪原会话）· Steam 版新星球「雪原针叶林」场景小样

- **新增**（没改任何旧文件）：`tools/snowfield_art.py`（生成 `art/snowfield/` 七层：sky 480 宽，ridge / far / midfar / mid / main / front 960 宽、左右无缝，视差系数同森林）、`scenes/snowfield_test.tscn`（照 forest_test 的 Parallax2D 叠法，晨能左右走）、`scripts/snowfield_test.gd`（forest_test.gd 写死了森林的光柱和光照，所以另写；地面函数和图里的一样，含冻溪那段凹下去 4 像素）。
- **画面**：极夜，没有月亮，光是地平线下透上来的一圈天光（屏幕 x≈340）。远到近：雪山（前后叠、右坡受光）→ 长小云杉的缓坡 → 结冰的湖（对岸一线雪松和它们的倒影）→ 近岸一丛丛压雪的云杉、冷杉、被雪裹住的「雪怪」树 → 晨走的雪地（大云杉、盖雪石头、倒木、枯草、朝镜头流过来的冻溪）→ 近黑的前景大云杉和雪堆。飘雪由 `snowfield_test.gd` 运行时画（后面一层 1 像素、前面一层 2 像素，硬边，`--nosnow` 关掉）。
- **配色**：三张缩略稿 `art/snowfield/_preview/thumb_lilac|dusk|silver.png`，选了「冷丁香夜」：暗部 h≈282 偏蓝紫，亮部 h≈324 丁香，彩度 0.034~0.044，颜色全由 `col(L)` 按明度算。互补色只有枯草的淡赭（h≈80，彩度压到 0.036）。没选暮光：雪偏玫瑰色，和晨的砖红斗篷色相太近，也撞云层星的玫瑰紫。没选银灰：太像母星城市的灰。背景最亮 L≈0.60（树顶积雪），晨身后那一条中位 L≈0.167。
- **晨**：没调 `set_env`（`chen.gd` 的 ENVS 没有雪原这项，shader 默认不染色）。暗角材质在本场景里覆盖成丁香色（共用 shader 没动）。
- **验证**：`tools/snowfield_art.py` 自带 alpha 检查、悬空自检（全 0）、晨背后亮度统计和预览（`art/snowfield/_preview/`，有 `.gdignore`；改前改后的 4 倍对照在 `selfcheck/`）。`gt_headless.sh` 跑过 `--import` 和一次场景加载（晨自动走 2 秒、240 帧），日志无报错。**没开窗口看过实际效果**，飘雪的速度、密度、视差都只是写了，没看过。

### 2026-12-02 · Claude（锈红峡谷会话）· Steam 版新星球「锈红峡谷」场景小样

- **新增**（没改任何旧文件）：`tools/canyon_art.py`（生成 `art/canyon/` 七层：sky 480 宽，其余 960 宽、左右无缝）、`scenes/canyon_test.tscn`（照 forest_test 的 Parallax2D 叠法，晨能左右走）、`scripts/canyon_test.gd`（照 forest_test.gd 抄的，那个写死了森林的光柱和光照预设）。
- **配色**：三张缩略稿（`art/canyon/_preview/thumbs/`），选了 A「余晖刚落」。梅子紫的天，地平线一道压暗的余烬。石头暗部是暗紫褐（h≈352），受光的左沿是锈红（h≈40），两端色相差约 48°。远层有三处很暗的冷青色光点，是全屏唯一的互补色。背景最亮 L≈.43，晨斗篷 L .39~.55；晨身后那一条中位 L≈.17。
- **晨的光**：`chen.gd` 的 ENVS 里没有峡谷，这次不改共用脚本。所以 `canyon_test.gd` 先 `set_env("cloud")`（同样是左边低处的余晖），再换成自己的 `CANYON_ENV`：脚下不出云丝，斗篷暗部偏暗紫褐。进正式关卡时把它挪进 ENVS。风沙由 `canyon_test.gd` 里的 SandDrift 在运行时画。
- **验证**：`tools/canyon_art.py` 自带悬空自检（全 0）、晨背后亮度统计和预览（`art/canyon/_preview/`，有 `.gdignore`）。`gt_headless.sh` 跑过 `--import` 和一次场景加载（晨自动走 2 秒、180 帧），日志无报错。**没开窗口看过实际效果**，风沙、晨的染色都只是写了，没看过。

### 2026-11-12 · Codex · 确立三语同步更新约定

- 在 `AGENTS.md` 和 `PROJECT.md` 中明确新增或修改玩家可见文本时默认同步更新中、英、法三语。已核对两处措辞一致。

### 2026-11-12 · Codex · 法语本地化与像素地球语言入口

- 标题左下角改为无文字的 13×13 像素地球图标。弹窗可用鼠标或键盘选择 English、中文、Français，Esc 或点外侧关闭。设置面板同步当前语言。网页首次用浏览器语言，桌面首次用系统语言，支持地区变体，其他语言回落英文。手动选择会保存。
- 为四章主线、支线、物品、日记、成就、制作人员及游戏界面补法语文本。旧存档的日记按原文补译；保留划线和标记。像素字体补了法语引号。B 站加载页同步语言偏好。
- Godot 4.7.2 验证了标题弹窗、键盘操作、语言持久化和旧日记补译。四章通过 `--story_check`，法语自动游玩覆盖各章主流程与三个结局。法语文本通过 `--qa_text` 的字宽检查。网页版加载页语言逻辑通过 JavaScript 检查，未做完整 Web 导出测试。

### 2026-11-08（二十二） · Claude（结局回看会话）· 终章燃料条显示「无限」+ 落地后不显示燃料
- **原因**：飞行一新版的永燃之木 flag `flight1_wood_power` 只在 `flight1_meteor` 那步清。F8 / 跳节拍 / 读档跳过陨石段，flag 就一直留着；flag 是全局的，跨章不清，所以终章燃料条也画成「无限」。燃料数值不读这个 flag，760 门槛照常判定。
- **改动**：
  - `cockpit_meteor.gd` 的 `play()` 一开头就清 flag（本2兔的文件，只加 1 行注释过的）。
  - `level_forest._build_story` 进飞行一以外的章节一律清。
  - `_update_fuel_bar` 的 `infinite` 只在 `chapter == "flight1"` 时生效。
  - 作者看芦苇地截图说「这个场景不应该有燃料显示」：`chapter_flow` 的 final 加 `"fuel_rooms": ["cockpit"]`，新函数 `level_forest._fuel_room_ok()`。终章只在驾驶舱显示燃料条，落地后的芦苇地 / 小镇 / 尾声 / 列车连左上角火苗一起藏。森林、飞行一不写 fuel_rooms，不受影响。
- **验证**（headless）：四章 story_check 0 错。终章三条结局各跑一遍（带 `--barter_seed=flight1_wood_power` 模拟泄漏），飞行一 `--story_chain` 连到终章。结果见 `docs/夜测_11-05_汇总.md` 11-08 这一条。

### 2026-11-08（二十一） · Claude (compress-river) · 绿柜子随时给密封圈、南桥后出密封圈目标、旧街「回泥芙家」
- `story_river.json`：
  - 热点 `wh_cabinet_seal` 的 need 清空，删掉 `wh_cabinet_look`。
  - `dock_plate_12` 末尾加 `if !river_seal_got → seal_quest_start`，`south_back` 里的那条去掉。
  - 新热点 `home_shortcut`，配同名 scene：旧街 → 泥芙家二楼，方格转场，need `river_got_head`。
  - 浮箱子机制没动。
- `tools/story_to_txt.py`：认得 `music` 步骤，说明同步更新；重新导出了第二章剧本。
- 验证 headless：river story_check 0 错；auto qa_live 0，到 END_CARD。

### 2026-11-08 · Claude (ch1-dance) · 兔子舞步「挡住兔子，跳舞就看不清」
- headless 量出来的：鹿被带到 `c1_rabbit_deer` 4495，兔子在 4516，鹿的身子压在兔子身上（开跳前那段对话里和跳舞时都是）。对话框本身没压到兔子：兔子 / 晨说话时框在 y119–158，兔子加箭头从 y162 起。
- `c1_rabbit_deer` 改成 4400，`c1_deer_go` 的淡入点改成晨 4365、鹿 4390：鹿停在晨身后。
- `rabbit_dance.gd`：晨走到 FACE_DIST 以后，谁（鹿 / 母兔 / 弥洛，或剧本 `clear`）的身子碰到兔子或晨，就走到晨身后或兔子身后（`_clear_stage`，量的是不透明像素）。
- `story_dialogue.gd` 加 `keep_clear`（只在 `_place_box` 里加了几行）：舞步期间框要是碰到兔子 + 头顶那排箭头，就挪到它上面，上面放不下就放到它下面。舞步期间剧本没有台词，这条是防以后加台词。
- 自动玩时打 `RABBIT_QA stage_before / stage_after / box_probe` 和 `RABBIT_QA_SUMMARY`。验证：森林自动玩两场舞 box_hits=0、overlaps=0，0 脚本错；story_check 0 错；rabbit_dance_test PASS。画面没看过。

### 2026-11-08（二十） · Claude (ch1-fx) · 选项箭头「▸」字体里没有 → 画进字体
- 作者截图：选项前的箭头显示成「25b8」框框。`tools/level1_font.py` 加 EXTRA：按点阵格把 ▸（4×7，7 像素宽）、同宽空白 U+2007、♪、▶ 画进 `fonts/PixelFont_ui.ttf`，原有字形不动。
- `UITheme.MARK` / `MARK_OFF`：`story_dialogue`、`burn_pick`、`cockpit_nav`、`cockpit_keepsake` 的选中标记统一用它；没选中的行用同宽空白，选中切换时字不跳。
- `story_runner._choice` 自动玩时打 `QA_CHOICE`（选项文字 + 字体里有没有 MARK）。
- 验证 headless：`--import` 后四个新字 has_char 都是 true；森林自动玩 8 次选项 font_has_mark=true（含鹿要背包 c1_ask_bag），STORY_DONE；四章 story_check 0 错。画面没看过。

### 2026-11-08（十九） · Claude (ch1-fx) · 全盘去白噪声
- 作者：「不要有白噪声……不要，有也极端小声」。`tools/forest_story_sfx.py` 开头加规矩和 `HUSH` / `soft` / `under` / `rub`：垫在下面的噪声层删掉（乘 0，随机数不变，其余音效逐字节不变），声音本身是噪声的低通到 2 kHz，收音机沙沙压到 -30 dB。改了 forest_story_sfx、flight1_sfx、river_sfx、flight_sfx、level1_sfx、choice_sfx；river_sfx / level1_sfx 不再覆盖已换成录音的 `river_flow` / `rain_loop`。
- 重新生成 60 个 `audio/sfx/*.wav` 并 `--headless --import`；录音、音乐、ambient 都没动。表（每个文件 RMS、2k / 4k 以上占比前后）在 `docs/夜测_11-05_汇总.md`「全盘去白噪声」。
- 验证 headless：四章自动玩 + qa_audio，飞行一 / 河流 / 终章全 0；森林 4 条在没碰的 qte_rise / flashback_tense 上（别人的代码）。没听过。

### 2026-11-08（二十一） · Claude（结局回看会话）· 终章云层星配乐 gymnopedie1.wav
- 作者：「没有就搜索裸体圆舞曲 no1」。用的是萨蒂 Gymnopédie No.1，Robin Alciatore 钢琴演奏（Musopen 的录音，Wikimedia Commons 标公有领域）。来源、许可和没选的几份见 `docs/第三章计划.md` 〇·三；版权说明写在 `data/credits.json` 的 `_音乐版权`，不上屏。
- 新文件 `audio/music/gymnopedie1.wav`（+ `.import`）：44.1k 16bit，去掉开头 1.7 秒空白，结尾加 0.7 秒渐弱，181 秒，32 MB，导入后 6.5 MB。`bgm.gd` TRACKS 加 `gymnopedie1`（-9 dB，整首循环）。
- `story_final.json` 在 `ending1`（芦苇地）和 `ending3`（云层小镇）的往前一冲之后各加一步 `music gymnopedie1 fade 3`，黑屏里和飞船配乐交叉。芦苇地这条一直放到尾声进树屋，由原来的那步交叉到 forest。小镇这条一直放到结局回看，由回看交叉到 forest，再接 theme。回母星那条没动。
- 验证 headless：`--chapter=final --story_check` 0 错。三条结局各跑 `--story_auto` + `qa_audio` 到 CREDITS_DONE，hard_start / hard_stop / jump / gap 全 0，脚本错误 0。没人耳听过。

### 2026-11-08（二十） · Claude (compress-river) · 河流篇配乐 river.wav
- 本2兔交的 `une barque d'ocean.wav` 放到 `audio/music/river.wav`，导入设置照 forest。`bgm.gd` TRACKS 加 `river`（-10 dB，整首循环）。`story_river.json` 加了两步：`start_river` 开头淡入 4 秒，`depart` 里 `end_chapter` 前淡出 3 秒。
- `audio/sfx/tools_clink.wav.import` 的 `loop_mode` 从 0 改成 2，和其他环境循环声一样，解决工具摊循环声每 5 秒硬重开的问题。
- 验证 headless：river story_check 0 错；auto-play 加 qa_audio 跑到 END_CARD，hard_start / hard_stop / jump / gap 全 0。

### 2026-11-08（十九） · Claude (compress-river) · 妮芙 → 泥芙，全仓库改回原稿写法
- 作者：剧情姐原稿叫泥芙，「全部给我改回去」。用脚本把中文文本里的「妮芙」改成「泥芙」，共 2220 处、84 个文件：`data/*.json`、`scripts/*.gd`（只动中文字符串和注释）、`docs/`、`tools/*.py`、`art/` 里 json 的注释，还有本文件。`docs/剧情改动/3_妮芙的三分钟.md` 已经 `git mv` 成 `3_泥芙的三分钟.md`。
- 没改的：英文 Niff 和标识符 niff；`docs/qa/night_1105/` 两张截图的文件名和 `.import`；文档里引用这两个截图文件名的 3 处。替换前的清单和备份在共享笔记 `nifu_rename_1108/`。
- 验证 headless：6 个改过的 json 都过了 `json.tool`；19 个 .gd 跑 check-only 0 错；森林、飞行一、河流、终章的 `--story_check` 都是 0 错。

### 2026-11-08（十八） · Claude (ch1-fx) · 飞行一：漏气的嘶嘶声一直响到章节结束
- 作者：「当飞船被撞了，或者自主出现故障时，这个管道炸裂的声音会一直存在，直到章节结束」。原因：`hiss_thin.wav` 导入时开了循环，却被当一次性音效放（`cockpit_debris.gd` 撞出漏点时的 `_play`、剧本 `flight1_leak` 的 `sfx`）；循环流不发 `finished`，`queue_free` 永远等不到。
- `story_runner.gd`：新加 `_sfx_loop_once`，`_sfx` 遇到循环导入的一次性音效只放一遍，快完时淡出再删（`sec` 可指定时长）。河流 `river_salvage` 沉下去的 `water_hollow` 同一个问题，一起好了。`cockpit_debris.gd` 的 `_play` 也走它；撞出那一下标 `qa_attack_until`（故意硬起音）。自测开关 `--no_leak_fix`。`tools/qa_audio.gd` 加 `--track=名字`。
- 验证 headless：飞行一自动玩、`--debris_full --no_leak_fix` 不修等到结束，`hiss_thin` 撞出那声 2.6 秒内淡掉，持续的嘶嘶修好 / 段落结束后淡掉，结束时 0 个在响；音频 flag 0。河流 `water_hollow` 放一遍就停。没听过。

### 2026-11-08（十七） · Claude · 烧东西界面：文字换成燃料条 + 预览增加量 + 绿线数字
- 作者：「与其说文字显示燃料和所需要的值，不如直接利用现有的燃料条和绿色条，也就是，每一个物品选择的时候，都会直观的显示会增加这个燃料条增加多少，绿色条的位置用一个简单的数字指示」。
- `burn_pick.gd`：去掉标题下那行「燃料 当前 / 250」；真烧（`burn: true` 且燃料开着）时标题下画一条燃料条（`_draw_bar`，照 `fuel_bar.gd` 的颜色和画法：火苗、1 像素暗轨、3 像素琥珀色填充、没满的玫瑰色虚点，宽 200）。选中哪件，填充后面就接一段一闪一闪的亮色到「烧完会到的地方」，头上一根短刻度；绿线 = `go_at`（250），下面标数字；已经过线或选中那件烧完能过线，数字变亮。飘着的物品往下挪 8 像素，不压数字。弥洛那次（交给她、不真烧）不画条。
- 验证：**没验证**，本机没有 Godot；要看条和标题、飘着的物品挤不挤，数字 14 号字在绿线下面是否居中。

### 2026-11-08（十六） · Claude · 飞行一：燃料烧慢一点；绿线一点点降到 0 = 到达
- 作者：「绿线应该是会一点一点降低的，现在的燃料下降速度过快，感觉已经是有漏洞以后的速度了，降低正常燃料下降速度」「我的设想中，绿线降低到0，就是到达目的地」。
- `story_flight1.json` `flight1_debris`：`drain` 4 → 1.5（撞了的 12、漏点的 2 不动）。
- `cockpit_debris.gd`（燃料模式且写了 safe）：绿线从 safe（150）随 `_t` 匀速降到 0，降到 0 的时刻 = 最后一波排好的时间 + `ARRIVE_PAD`（5 秒，约 38 秒）；每帧写 `fuel_safe`，燃料条上的线跟着往左走；燃料低于线照样要按 F 回货舱（添燃料时 `_t` 停，线也停）。到 0：设 `fuel_safe` 0（线消失）、不再烧、隐藏添燃料提示，碎石过完就收尾（没修的漏点算修好）。波次比线先排完：零星补单块碎石直到线到 0。
- 数：250 起，一路不被撞约剩 194，不用回货舱；被撞几下才会掉到线下。
- 验证：JSON 能解析。**没验证**：本机没有 Godot，没跑 `--check-only` 和游戏内；要看线往左走得顺不顺（按整数移动）、到 0 时收尾和碎石最后那排是否对得上。

### 2026-11-08（十五） · Claude · 飞行一陨石过场：冒烟、爆炸、颤抖、永燃之木掉下去
- 作者：「设计一个飞船冒烟，爆炸，颤抖的动画，符合现有美术风格，有一个永燃之木掉下去的画面」。
- 新 `scripts/cockpit_meteor.gd`（剧本步骤 `cockpit_meteor`，挂法同 `cockpit_dash`），约 7 秒：拉到船外远景（`far_out`，船一直小幅颤）→ 货舱（远景船后半截偏下）炸开：白点 → 火球 → 断开的火环，碎片崩飞、大晃、船往下一沉再弹回 → 船身上画出裂口（黑洞 + 左上翻起的亮边 + 闪的火边），之后一直往右后方冒烟、冒火星 → 永燃之木从裂口崩出来，翻着往右后方掉出画面，身上那圈暖光一闪一闪、拖一串光点 → 又炸两小下 → 拉回剖面。
- 不新画图：船 = `art/cockpit/ship_out/`；烟 / 火星 / 碎片 = `scripts/puffs.gd`（开场坠毁同一套硬边像素圆，烟比开场亮一档，天太暗）；木头 = `art/level1/wood.png` + `wood_glow.png`（森林里捡它那张）。爆炸、裂口按像素画、4 档淡出。
- 接线：`story_runner.gd` 的 `COCKPIT_STEPS` / 步骤分派 / `_validate_cockpit`；`cockpit_room.gd` 加 `out_layer()`（远景层，特效挂在这里才跟着镜头抖和船上下挪）；`story_flight1.json` `flight1_meteor` 在警报声后、清 `flight1_wood_power` 前插 `{"do": "cockpit_meteor"}`（看完木头掉下去，燃料条才从 ∞ 变 40）；`tools/story_to_txt.py` 认这一步。
- 离线预览：`docs/陨石过场_预览.png`（Python 按代码里的位置拼的三帧静态图：炸开 / 木头崩出 / 翻着掉下去；不是游戏截图，没有晃动和碎片）。
- 验证：JSON 能解析。**没验证**：本机没有 Godot，没跑 `--check-only` 和游戏内；要看：裂口位置 `HOLE`（0.71, 0.80）是不是正好在货舱那块、节奏长短、音效音量（`alarm_broken` / `debris_bump` / `metal_clank` / `fire_flare` 都是现成的）。

### 2026-11-08（十五） · Claude · 全流程静态检查 + gitignore
- 作者：「快速的过一遍整个的游戏流程，确定没有 bug」。本机没有 Godot，用 Python 静态扫了四章剧本（goto / 选项 / 热点 / 目标的 scene、flag 有没有地方设、物品在不在表、include 合并），没有断链、没有缺物品、没找到软锁。
- 查出来的「动力值文档过期」「SEED 漏全家福 / 永燃之木」已由（十二）（十三）改好，核对过。
- 仓库根 `.gitignore` 加 `__pycache__/`（`tools/__pycache__/` 不再出现在 git status）。
- **没验证 / 要人看**：飞行一只走主线（600）时，陨石后要先烧掉 ≥210，躲碎石 40 秒基础 -160、漏点和撞击另扣，撞得多可能烧光坠毁回标题（和「没有失败」原则冲突）——要在有 Godot 的机器上跑 `tools/qa_all.sh` 的 `live_main` 看。醒来点 `chen_bye` 离飞船 116，`c1_launch` range 120，余量小。

### 2026-11-08（十四） · Claude · F12 跳过第一章 = 主线 + 现有支线全做完
- 作者：「f12 跳的那里就默认我们完成了所有主线和支线就可以」。
- `chapter_flow.gd` `SEED`：flags 补 `c1_side_open`、`c1_out2` 和大嘴鸟的 `sb_toucan_met` / `sb_toucan_mama` / `sb_toucan_done`（叫了妈妈那一版）；背包加 `sb_toucan_feather`。兔子练舞（`c1_rabbit_helped` + 兔子皮毛）本来就在。跳到飞行一时背包能烧的 = 750。
- 隐藏的支线不算（游戏里现在没有）；接回来时要一起补进 SEED（注释里写了）。
- 验证：**没验证**，本机没有 Godot。

### 2026-11-08（十三） · Claude · F12 跳到飞行一背包里没有全家福
- 作者：「全家福为什么不能烧掉」「我是从 f12 跳关过去的」。全家福本身能烧（keepsake_burn 150）；是 `chapter_flow.gd` 的 `SEED`（直接进飞行一 / 后面章节时的背包）漏了它。补上 `family_photo` 和 `glowing_wood`（修完飞船弥洛还回来的）。
- `story_flight1.json` `flight1_meteor`：旁白说永燃之木掉出去了，加 `take glowing_wood`（原来没拿，正常玩下来一直留在背包里）。
- 影响：F12 跳河流篇 / 终章时背包里也会多全家福（SEED 当时假设飞行一烧的是蓝色石头）。
- 验证：JSON 能解析。**没验证**：本机没有 Godot，没进游戏。

### 2026-11-08（十二） · Claude · 删透明种子 / 纸条；飞行一烧到 250 出「继续前行」
- 作者：「透明种子和纸条我觉得有点多余，这两个删除，也就是说主线600……按照250这个先来，只要燃烧超过了这个线，就可以继续了，具体就会有一个继续前行的按钮出现，然后进入二阶段，障碍物会变多，如果再次受伤就需要扔掉其他东西了」。
- **删种子 / 纸条**：`story_forest.json` `c1_photo` 不再给（flag 名 `c1_seed` 不改，门和目标还看它）；`chapter_flow.gd` SEED 去掉两件；`dev_names.json` 标签。终章 `story_final.json` 跟着改：`cab_think` 去掉看种子；结局一 `e1_sit`、结局三 `e3_bench` 末尾直接设 `final_e1_seed_done` / `final_e3_seed_done`（跳过种种子）；尾声 `epi_miluo_seed` 直接 `epi_miluo_end`（弥洛不再问种子）。旧场景都留着没删。`final_paper` 的烧物品列表里还写着 `clear_seed`，背包里没有就不摆，不用改。
- **飞行一**：`burn_pick.gd` 新参数 `go_at`：repeat 时不自动停，标题下一行「燃料 当前 / 250」，到线后变暖色、右下角出「继续前行」（F 或点它），可以接着烧或者走；自动玩 / 跳节拍到线就走。`story_flight1.json` 的 `flight1_hold`（陨石后第一次烧）和躲碎石里的 `refuel` 都从 `until_at: 300` 改成 `go_at: 250`。
- 「二阶段障碍变多、再受伤要再扔东西」：现在就是这样——陨石前 `PLAN_CRUISE` 3 波，烧完后的 `flight1_debris` 11 波；撞了燃料漏得快，低于绿线 150 按 F 回货舱再烧。没改波次。
- 动力值：主线 600 / 练舞 700 / 加大嘴鸟 750（`docs/待更新列表.md` 已更新）。
- 验证：JSON 都能解析。**没验证**：本机没有 Godot，没跑 `--check-only`、`--story_check` 和游戏内；要看「继续前行」按钮和按键提示一行挤不挤（英文、中文）、F 在货舱里会不会和别的按键冲突、终章结局一 / 三跳过种子后目标「回飞机」「回住处」是否马上出现。

### 2026-11-08（十一） · Claude · 大嘴鸟支线重新打开
- 作者：「大嘴鸟的游戏可以玩么，可以玩我就加进去」。11-05 夜测第一关标「正常」，代码 / 图都在，不依赖坡地。
- 支线 3 从 `data/forest_side_b.json` 拆到新文件 `data/forest_side_on_toucan.json`（场景 12、热点 4、目标 1、物品尾羽）；`forest_side_b.json` 只剩坡地。`story_forest.json` 加 `"include": "res://data/forest_side_on_"`（`include_pending` 留着，恢复全部的方法写在 `_include_note` 和 `docs/待更新列表.md`）。
- `tools/overlay_layout_check.py`：大嘴鸟的选项改读新文件，坡地仍读 `forest_side_b.json`。
- 动力值：现在能玩的全做完 = 940（主线 790 + 兔子皮毛 100 + 尾羽 50）。
- 验证：三份 JSON 能解析、py 能编译。**没验证**：本机没有 Godot，没跑 `--story_check` 和游戏内。

### 2026-11-08（十） · Claude · 第一章支线先隐藏 + 主线动力值统计
- 作者：「这些支线都先暂时隐藏吧，放到一个待更新列表里面……统计一下目前第一章主线的动力值，做完一半支线的动力值，做完全部支线的动力值」。
- `data/story_forest.json`：顶层 `include` → `include_pending`（加 `_include_note`），`forest_side_a/b.json` 不再合进来：6 条支线的热点、「（可选）」目标、提示都不出现。恢复 = 改回 `include`。
- 新建 `docs/待更新列表.md`：列出隐藏的支线、各自给什么、隐藏后还留着的摆设 / flag 分支，以及动力值统计（只走主线 790，陪兔子练舞 890；一半支线约 +280；全部支线 +395 → 1185 / 1285；飞行一要烧到 300）。
- 验证：JSON 能解析；动力值按物品表 `keepsake_burn` 静态算。**没验证**：本机没有 Godot，没跑 `--story_check` 和游戏内，要看森林里大嘴鸟 / 老松树 / 小屋那些摆设没有热点以后是否还冒「靠近提示」。

### 2026-11-08（九） · Claude · 第二次回忆杀（公交）挪到出门
- 作者：「公交车这个就出门之后吧，出门以后可以直接触发这个公交车场景，等醒来正好是在飞船旁边」。
- `data/story_forest.json`：`c1_photo` 去掉闪回（看完大象画直接弥洛给种子）；`c1_out2`（拿完种子点门）改成：闪回 2（station / door）→ 黑着换到森林 `chen_bye`、鹿在 `deer_ship`、两人对脸 → 睁眼 → 森林 BGM → 直接 `c1_home_bye`（鹿道别、给笔记本、`c1_ready`）。写法照第一次闪回（`blackout` 包住 `fade_to`）。
- 影响：原来「修好后出门 → 鹿在树屋门口 → 支线窗口二 → 跟鹿回飞船」这段没了；`c1_go_home` / `c1_home_alone` / `c1_reexit_2` / `c1_reenter_2` 不会再触发（醒来就 `c1_ready`），没删。森林里的支线（要 `c1_side_open`）道别后还能去做。`dev_names.json` 两处标签跟着改。
- 验证：两份 JSON 能解析。**没验证**：本机没有 Godot，没跑 `--story_check` 和游戏内；要看睁眼时镜头是否正对飞船和鹿、`chen_bye` 位置离飞船够不够近（`c1_launch` range 120）。

### 2026-11-08（九） · Claude · 修船这段：永燃之木还给晨、给全家福和告白信
- 作者：交给弥洛后她说「来吧帮我一把，帮我把这个东西修好」→ 修好 →「感谢你帮我的忙，我有几个东西要交给你」→ 还永燃之木（无尽的能源，不用再烧自己和别人的东西）→ 全家福（收集树胶时看到的）→「还有……」「还有这个」→ 告白信（离别礼物，希望你不要忘记我……）；告白信描述改「记录着少女的青涩」。
- `data/story_forest.json` `c1_fix`：删掉进炉子 / 「……只发光，不发热。」那段；撬两块地板留在修船前（台词没提，保留是因为飞行一要用作无关燃料）；修完按上面的顺序 show_item + give + 台词。全家福以前现行流程不发，现在在这里发。
- `data/items.json` `miluo_letter`：desc 中文「记录着少女的青涩。」/ 英文 "It holds the bashfulness of a young girl."
- `glowing_wood` desc 按作者改为「炽热，颤抖，永无止境。」/ "Blazing, trembling, never-ending."
- 验证：两个 JSON 能解析；没装 Godot，没跑 `--story_check` 和游戏内。

### 2026-11-08（八） · Claude · 第二次回忆杀：公交结尾压短
- 作者：「第二次回忆杀，公交车这里太长了，很简短的一小块就可以」。
- `scripts/flashback.gd` `_end_door`：靠站刹车加快（新常量 `TRAIN_BRAKE` 190→420，站牌位置跟着算）；关门后等待 0.8→0.25 秒；车起步更快（`_train_step` "go" 加速 120→320），且**不再等整辆车开出画面**才黑，起步 0.5 秒后就收字、0.9 秒（原 1.4）淡黑。整段从约 8–10 秒缩到约 3–4 秒。被抓（`caught` + door）也走这段，一起变短。
- 未进游戏实测，只改了时长参数。

### 2026-11-08（七） · Claude · 标题界面「继续游戏」+ 章节存档
- 作者：「可以给游戏加一个继续游戏的按钮么，这个逻辑会不会有 bug，帮我检查一下」。
- 检查结果：原来**没有任何存档**，章节进度只在内存（Engine meta `CARRY_META`），关掉游戏就没了；「返回标题」也会清掉。另外发现一个旧 bug：标题界面用方向键选中「制作人员」再按 Enter，会直接开始新游戏（`gate_event` 在 GUI 之前把 Enter 全接成 `_on_start`）。
- `scripts/chapter_flow.gd`：新 `write_save` / `saved_chapter` / `has_save` / `load_save`，存到 `user://save.cfg`（ConfigFile，带 version）。**只在换章时存**（`go()` 里，存的就是带去下一章的那份 StoryState），所以存档点 = 飞行一 / 河流篇 / 终章的开头；第一关森林中途退出没有存档。命令行 / 调试跑（`GameSettings.no_save`）不写。新游戏不删存档（下次换章才覆盖），打通也留着（可以回终章试别的结局）。
- `scripts/level_forest.gd`：有存档时「开始游戏」上面多一个「继续游戏」（同款样子和悬停横线，按钮建法抽成 `_make_title_btn`，悬停动画抽成 `_title_btn_tick`）；点了淡到黑、读存档放进 Engine meta、`hard_reload`，走和换章一样的 `_start_chapter`（不出章节卡）。存档读不出来就把按钮藏掉。键盘：有存档时不选任何按钮按 Enter = 继续；方向键先选中「继续」；选中哪个按钮 Enter 就按哪个（修了上面那个旧 bug）。
- `scripts/i18n.gd`：`continue` = Continue / 继续游戏。
- 未在 Godot 里跑（本机没有 Godot）。要看：没存档时标题和原来一样；打完森林进飞行一后退出重开，出现「继续游戏」，点了从飞行一开头开始、背包和 flag 都在；章节中途「返回标题」再继续 = 从这一章开头；三个按钮的位置（150 / 172 / 196）在中英文下好不好看。

### 2026-11-08（六） · Claude · 练舞支线可以长按 Esc 退出
- 作者：「兔子的迷你游戏卡住了就出不来，按 Esc 在下方显示长按 Esc 退出这个支线迷你游戏；非支线时按 Esc 是正常的暂停菜单」。
- `scripts/rabbit_dance.gd`：新剧本键 `quit_ok`。写了的话，开跳后按 Esc 屏幕下方淡出「长按 Esc 退出练舞」，下面一条随按住填满，按住 `QUIT_HOLD`（1 秒）退出；松手条清零，2.5 秒后那行字淡掉。退出不给奖励、不设 sets，轮数存着（这一轮从头），兔子示范 / 等按键都会立刻停下。走的是 story_runner 已有的 `quitted` / `can_quit` / `quit_scene`（煮锅、来客册同一套）：`level_forest._esc_is_back` 看到 can_quit 就不开设置；设置 / 背包开着时 Esc 照旧归面板。
- `data/story_forest.json`：练舞的 mechanic 加 `quit_ok` + `quit_scene: c1_rabbit_practice_quit`（新 scene：音乐换回森林，兔子一句「……没关系，我再自己想想。首领想好了再来。」（补写，等审），母兔往右走回远处淡掉）。下次再跟兔子说话还是走 c1_rabbit_offer → 练舞。主线比舞没写 quit_ok：Esc = 暂停菜单。
- 文档 `docs/forest_chapter.md` 加了一条。
- 未在 Godot 里跑（本机没有 Godot）。要看：Esc 在练舞时确实不开暂停菜单、主线比舞时照常开；下方那行字放在电影黑边（26 高）上面，看位置合不合适、会不会和对话框那一带撞；退出后兔子再说话、母兔离开是否顺。

### 2026-11-08（五） · Claude · 兔子舞步降难度：主线 3 4 4 5，练舞快 4 / 快 4 / 变速 5 / 正常 6
- 作者：「兔子这一条线太难了，主线就是 3 4 4 5 就可以，支线就是速度更快的 4 4，然后带有变速的 5，和正常的 6」。
- `scripts/rabbit_dance.gd`：默认 SEQS 改成 3、4、4、5 步（箭头给法不变：有 / 渐隐 / 无 / 无，同一步错超过两次重新给）。新剧本键 `"speed"`：每轮一项，数 = 整轮快几倍，一串数 = 每一下各自的倍数（变速）；只管兔子示范的节奏和淡没，玩家跟跳仍不计时。快的时候兔子动作帧跟着播快（`npc_generic.gd` 新 `anim_rate`，跳完复位）。`--story_check` 查 speed。
- `data/story_forest.json` 练舞 `c1_rabbit_practice`：seqs 4、4、5、6 步，`speed: [1.4, 1.4, [0.8, 0.8, 1.5, 1.5, 1.0], 1.0]`（第三轮慢慢快快正常）。
- `scripts/rabbit_dance_test.gd`：步数、speed 规则测试，run 的按键序列跟着改。文档 `docs/forest_chapter.md`、`docs/剧情改动/第一关新版_实现规格.md` 同步。
- 未在 Godot 里跑（本机没有 Godot），`rabbit_dance_test` 也没跑。要看：1.4 倍和 1.5 倍时兔子动作看不看得清、是不是太快；旧存档在练舞第 3 轮中途的，现在会接着跳第 3 轮（变成 5 步的变速轮），然后多一轮 6 步。

### 2026-11-08（四） · Claude · 练舞支线「你看那边」母兔出现在左边
- 作者：「你看那边往后有 bug，母兔子在左边，应该伴随镜头移动，出现在最右边」。
- 原因：`c1_rabbit_doe` 是 4700（右墙 4550 外面，只给镜头看）；`story_runner._clear_x`（人和人不叠）在墙里挑空地时连目标点 x 自己也因为在墙外被剔掉，于是挑了墙里最近的空地 = 兔子左边。练舞开头母兔「从右边跑过来」也是同一个问题（先冒在左边再往右走）。
- 改：`scripts/story_runner.gd` `_clear_x`：目标点本身没压到人就照原样站，墙外也行；需要挪开时的空地仍只在墙里找。剧本没动。
- 未在 Godot 里跑（本机没有 Godot）。要看：镜头移到 4700 时右边背景有没有画到；别的剧本有没有 walk / show 到墙外、以前被这里拉回墙里的（现在会真的走到墙外）——可以 `--overlap_log` 看 `KEEP_CLEAR` 少了哪些。

### 2026-11-08 · Claude · 支线做完：划掉 → 慢慢消失 → 下面的上移

- 作者「当完成了一个任务以后，被划掉以后，可以慢慢的消失，然后把空出来的位置留给其他任务，其他任务上移」。
- `level_forest.gd`：`_hud_side` 从一个 RichTextLabel 改成 Control 容器，一条支线一行（`_side_rows` / `_side_order`，新函数 `_sync_side_rows` / `_side_add_row` / `_side_fade_out` / `_side_remove`）。新支线淡入、排最下；做完的划掉，停 1.2 秒（SIDE_DONE_HOLD），0.8 秒淡出，下面的 0.35 秒滑上来；条件没了（送还的东西烧了）直接淡出不划。读档进来时已经做完的不显示。以前森林里做完的会一直划着挂在那，其他章节做完直接没了，现在都走这个动画。对话框遮挡判断改看 `_side_text`；self_modulate 不往子节点传，所以改成一行行设。
- `qa_live.gd` `_softlock()`：QA_SIDE 改读 `level._side_text`（原来判断 `is Label`，RichTextLabel 本来就对不上，一直是空的）。
- 验证：**没验证**，这台机器没装 Godot，没跑 `--check-only` / 游戏内看动画。行高写死 14px（11 号字），一行太长会被截不会换行。

### 2026-11-07 · Claude · B 站 Toy 封面 A–D、图标 A–C、八个场景的「截图」，`tools/toy_cover.py`

- 出到 `../宣传素材/`：`封面_4x3_A/B.png`（480×360 ×4 = 1920×1440）、`图标_1x1_A/B.png`（250×250 ×3 = 750×750），`缩略检查/` 里是 300px 宽的缩略图（信息流那么大，看字清不清）。
- A：云层星黄昏，晨 ×2 站在木栈桥（`art/cloud_town/deck_main.png` 右边那截，镜像）桥头回头看，远处云海地平线上奥斯卡的大象按明度映成深靛紫剪影（像帽子），「云」在左上角的天上。B：标题页那座风帆小镇（照 `art/town/room.json` 的层和视差取广场那一屏，cam 770），晨 ×2 站在广场前景。图标 A 是余晖 + 大象剪影 + 云，图标 B 是晨的头 + 云。
- 做法：纯 Pillow，不开 Godot；只读 art/ 的图（手改清单里的象只读不写、不缩放）。背景整体提亮一档（伽马 0.66、黑垫成深紫，封面不要黑边暗角），A 和图标去掉 `art/cloud/wash.png`（云海里那块固定的黑色大云台）。字用 `fonts/PixelFont.ttf` 14 号点阵一格一像素，×10 / ×2 NEAREST 放大，加一格靛紫描边。画布比 270 高的部分往上补天（sky 顶色 + 撒星）。
- 参数：`--version A|B|all`、`--title`、`--sub`、`--out`、`--no-icon`。改字、换帧、挪位置改脚本里 `cover_a / cover_b / icon_a / icon_b` 就行。
- **C / D 版（作者看完 A/B：字要英文、主角换泥芙、要参考图那种大头）**：不画新角色（画过一张 `art/promo/niff_portrait.png`，作者否了，已删）。把游戏里泥芙的待机帧（`niff_swim.png` 帧 0，头到胸口 21×26 那截）NEAREST ×14 放大占左边 61%，一个像素不改；右边两行像素字 The / Cloud；底是河岸月夜 `river_bank` 1500 那屏，提亮后压一点、微虚。D 版再把晨 idle 帧头到胸口那截同样 ×14 放她右肩旁。图标 C = 她的头 16×16 ×32 = 512。
- **截图 `../宣传素材/截图/`（480×270 ×3 = 1440×810，不加 UI 和字）**，底图和 NPC 都按游戏数据摆：`Room` 类照 `room_stage.gd` 读 room.json（层 / tile / 视差 / z / alpha / objects 默认帧 / 折线 ground），`river_water` 和 `river_moonpath` 两个 shader 在 TIME=0 的那一帧用 numpy 静态算了，sway 原图画；森林没有 room.json，按 `level_forest.tscn` 的 Parallax2D（CRASH_DX −960）和 `story_world.gd` 的雾公式拼；驾驶舱按 `cockpit_room.gd`（sky_final cloud_sea + cockpit_back (75,60) + 物件帧 0 + 终章 copilot/tools）；芦苇地的芦苇按 reeds.json rows 静止角度贴图集、白鹭按 fauna.json、fg.png scroll 1.6。
  - 01 兔子 4516 + 母兔 4558 朝左、晨 4478（作者看过第一版说森林不好：雾压到 0.18、加游戏的暗角 Overlay，整体暗绿、树干清楚，按他做的森林封面）；01b 改成树屋**室内**（treehouse_back + treehouse.json 物件 + room_light，前墙不画，晨在桌椅旁）；02 鹿 4480 + 晨 4432 面对面 + 雾墙；03b 泥芙家室内（river_home kind=house 挂在河岸 1570，origin = (x−w/2, 地面+1−高)，桌子 two_bowls_water、标签 on、来客册 drying，晨 154 / 泥芙 212，home_light 盖在人下面）；03 河岸阿汀 1110、晨 1200、泥芙 1318（hover 2）、右边是亮灯的人家；04 鼠妈 1095 守锅、晨 1129；05 楼梯间水母 396（z −2 在柜台后）；05b 水底仓库绿柜子那屏（水母和绿柜子不在同一个房间，拆成两张）；06 驾驶舱：游戏里没有「整只大象在窗外云上」的状态，这张是按作者要的画面把 elephant.png 做成深色剪影放在 cs_mid 云顶；07 云层小镇镇民 862 + 晨 896 + 围观 crowd_night 1116；08 芦苇地 cl 1440、晨 1700（默认没有 NPC，只有白鹭）。
- 跑法：`python3 tools/toy_cover.py --version C`、`--shots`（全部）或 `--shots 06_驾驶舱_云层星`。
- **角色卡排版**（作者 11-08：「文字和角色保持一点距离，名字长的字体小一点」）：名字不再压角色，和角色之间空 100 像素；字号按名字长度定：16 号点阵（大写 9 格）整数倍放大，倍数取「名字宽 ≤ 那半边可用宽（8% 边距到角色边减间距）」和「字母高 ≤ 27% 画面高」里小的，大象那张按实际露出的部分算。Milo ×32（288 高）、Light ×27、Nimbus ×28、Niff ×21、??? ×26 左右。
- **云层小镇的「棕色」**（作者 11-08 指出，角色卡 05 / 分割条 04 / 截图 07 / 封面 B 都有）：原因是 `scripts/cloud_town.gd` 运行时把 `streaks`、`wash` 两层设成 `BLEND_MODE_ADD`（cloud_test.tscn 同），`spires` 只取前 181 行，room.json 里没写；Pillow 按普通透明叠，`wash.png` 那块深色大云台就成了一块棕板。`Room` 类加了 `ROOM_LAYER_FIX`（blend=add 用加法、rows 截行），`cloud_scene` 同改，四张重出。角色卡名字缩到 512 号（292 高，27%），字色各取自己场景里已有的像素色：Milo 森林雾青绿 #6e8e78、Niff 鲸鱼壳青 #49cdde、??? 芦苇黄 #f2cb40、Light 晨头发淡紫 #d5deff、Nimbus 镇上花圃粉 #ecc4d4。
- **分割条**（`--dividers`，11-08）：作者要的「很长但不宽」是横着的分割线，竖图那五张删了，改出 `../宣传素材/分割条/01_森林 … 06_列车.png`（1920×320 = 960×160 ×2）：各场景按游戏图层直接拼成 960 宽（Room / forest_shot / reed_scene 加了 size 参数，钉在屏幕上的 480 宽天空横向接着铺），再取地平线附近 160 行；列车车厢是 480 宽的剖面，镜像接成两节。
- **角色卡第四版 + 星图英文 + 竖图 04 重拼**（11-08）：名字改 Milo / Niff / ??? / Light / Nimbus（文件 01_Milo、04_Light），字号到「半个屏幕」：Milo 760 号（434 高，40%），其余按宽度压到 640 / 608 / 512，名字在下层、角色盖在字上，左右交错都看着中间（Milo、大象在右朝左，Niff、Light、Nimbus 在左朝右），泥芙的鲸鱼壳和羊的背从左边出血一点免得盖住首字母。星图地名换成 paper_view 的英文（Home / Forest / River / Clouds / Town / Reeds）。竖图 04 原来的问题：小镇下面是云海不是地，把底边 12 行往下平铺出一大块黑；中间那块固定的黑色大云台（wash）正好压在人后面；右边的塔被裁半。改成 cl=700 从路灯起那段完整街景（路灯、带阳台的塔、亮窗的房子、长椅、镇民），上面多接 90 行天到 360 高、不接地；所有竖图接天那段上下翻一下，渐变和场景第 0 行接得上。
- **星图 + 竖图**（`--extra`，11-08）：`../宣传素材/截图/星图.png` 照 `scripts/paper_view.gd`：树屋门口那一屏盖 DIM 0.78，paper_map.png ×2 居中上提 6，地名用 PixelFont_ui 14 号墨色 (40,48,104) 80 宽居中；`../宣传素材/竖图/01_森林 … 05_芦苇地.png`（540×1080）：从森林树屋门口 / 河岸泥芙家 / 水底仓库绿柜子 / 云层小镇广场 / 芦苇地各裁 180×360 ×3，上面接该场景天空层最上 45 行（水底那张从 deep.png 左边取，躲开亮斑），下面把地面 12 行往下接。顺手修了 forest_shot：treehouse_front 在晨后面（之前盖住了门口的晨）。
- **角色卡**（`../宣传素材/角色卡/`，1920×1080，`--cards`）：作者 11-07 晚改主意，场景截图不再补（已出的留着），改成五张角色卡：左边 pixel.ttf 大名字（272 号、大写约 155 像素高；米白 #f4efe4，芦苇地那张浅底用深色 #1e2a26；不描边不垫条；8% 边距、垂直 44%），右边角色待机帧 NEAREST ×19（晨 50 格 → 950 高，88%），脚踩同一条基线 1020，背景用该场景现成图层叠好后原色 ×4（作者 11-08：压暗了看不清，改回原色；描边也去掉了）。01 Miluo（森林树屋外）、02 Niff（河岸月夜）、03 ???（大象，芦苇地；同一倍数 2584 宽，从右边进来只露头那半截，出血裁掉）、04 Chen（母星城市 + 人流剪影）、05 Nimbus = 云层镇民 townsfolk_art（作者定名 Nimbus）。名字按作者定的：Miluo / Niff / ???（大象是梦里的那只，没名字）/ Chen / Nimbus；注意游戏 i18n 里弥洛是 Milo，卡上按作者要的写 Miluo。
- **00 母星城市 / 00b 列车**：00 按 `scripts/flashback.gd` 拼第一次闪回：city_test 六层楼（屏幕 y = 世界 y − 40）+ 五排兜帽人流（tscn 的人数 / 脚底行 / tint 或 ramp 参数，ramp 照 `city_crowd_ramp.gdshader` 映射）+ 晨跑步帧在屏幕 x 300 + 照片 icon_drawing 在 PAPER_Y 190 + 纸箱三只和路障（`_build_obstacle` 的偏移）+ 七条触手（把 `_spine / _tentacle` 搬成 Python，在 t=0、_front = 晨 − 30、grab 0.5 那一帧）+ 左边整片压黑 + 暗角。00b 按 `scripts/home_train.gd`：sky + 作者 city 四层按车速退（t=4 秒）+ 高架桥面路灯 + car / glass + 光束加法（被楼挡的 0.35，occlusion.json）+ 乘客吊环第 0 帧，晨在 train_seat=305；chen.gd 没有坐姿帧，游戏里 sit 退回待机，所以是站着的。
- **itch.io Banner**（`../宣传素材/banner_960x400.png` + `_无字.png`，480×200 ×2）：作者的想法「角色一排、左右各几个、中间标题、城市背景」。下半截是 `scenes/city_test.tscn` 那套城市层（cam_y 175 → 屏幕 y = 世界 y − 40）压暗偏冷、顶部渐隐进夜空；上半截深冷渐变 + stars.png + 作者云层的 far.png 压暗，elephant.png 压暗 40% 当远景剪影站在云上、标题后面。十个角色全 1×、站同一条地面线：左边朝右 晨 / 兔子首领 / 鹿 / 大嘴鸟 / 弥洛，右边朝左 泥芙 / 阿汀 / 鼠妈 / 水母 / 云层镇民。标题字体 `小游戏/无引擎小样/assets/pixel.ttf`（The 24 淡紫、Cloud 48 白），和作者自己做的封面字形最接近。`--banner`。
- 没 commit。

### 2026-11-08 · Claude · 树屋三件：送还前低动力，做完换 100~130 的奖励

- 作者「房间里面的这些物品……完成任务之前，都是一些动力很低的物品，比如说20 到50，完成支线任务以后可以变成100到130」；问了以后：「能升级的升级，能换的换，不要不给奖励」，提前烧掉 = 支线直接关掉。
- `data/items.json`：return_radio / return_sign / return_lamp 加 `fuel_kind: unrelated` + `keepsake_burn` 30 / 40 / 25（还是 quest 类，不能拿去换东西）。
- `data/forest_side_a.json`：三件都是送回原处，所以都是「换」：收音机 → 旧菜单 keepsake_burn 30→120；路标原来什么都不给 → 新物品 `sa_ticket`「半张车票」115（日记里本来就写了底座旁的半张车票；**图标暂借 icon_card.png，要画新的**）；油灯 → 小屋钥匙改成能烧，110。
- 提前烧掉：三条送还目标的 not 加 `burned_return_*`，小吃棚 / 路标底座 / 小屋三个热点也加（烧了就不能再交互，不会去 take 一件没有的东西）。`story_runner.gd` `side_objectives()`：not 里的 burned_* 设上了就整条不显示（不显示成划掉）。
- 注意：现在森林里拿到这三件以后其实没有能烧东西的地方（唯一的 burn_pick 是玩具熊，在 c1_need_wood 之前），所以「提前烧」目前只是先备着；飞行一的 burn_held kind unrelated 会把背包里这些（含奖励）一起烧掉当动力。森林燃料条只是显示，做完三条能多 345。
- 验证：JSON 都能解析，目标 / 热点条件打印核对过。**没验证**：没装 Godot，没跑 `--story_check` 和游戏内。

### 2026-11-08 · Claude · 飞行一新流程：永燃之木无限 → 大陨石 → 货舱烧东西 → 燃料一直在烧、绿线补、烧光坠毁

- 作者：永燃之木无限能量，上飞机先开一段燃料不降；剧情杀被大陨石砸中、永燃之木掉落；转到货舱、放 bgm、必须选烧什么；之后燃料一直在烧，烧到底坠毁、丢失所有材料；碰到碎石一段时间漏得更快；燃料条上有绿色安全线，低于就要再加。作者定：坠毁 = 坏结局（回标题）；低于绿线按键进货舱；漏气维修保留；飞够一段距离结束。
- `data/story_flight1.json`：`start_flight1` 设 `flight1_wood_power`、燃料 500/500、安全线 150 → 新 `flight1_cruise`（debris_steer plan cruise：三波轻的 + 躲不开的大陨石，不扣燃料）→ 新 `flight1_meteor`（清 wood_power，燃料 40，两句旁白）→ 新 `flight1_hold`（配乐 space_choice、走到转化装置、burn_pick 加到 300、两句规则旁白）→ `flight1_debris`（drain 4/s、撞后 3 秒 +12/s、每个没修的漏点 +2/s、safe 150、refuel burn_pick 加到 300、crash → 新 `flight1_crash`：丢光能烧的、两句旁白、game_over）→ 漏气日记 → `flight1_seat` 直接接 `flight1_after_burn`。旧的 reroute / materials / fuel_choice 不再走（没删）。objectives 重写。
- `scripts/cockpit_debris.gd`：PLAN_CRUISE / meteor 波（缝也塞满，撞上大晃闪白、设 flight1_meteor）；燃料模式（drain / hit_drain / hit_sec / leak_drain / safe / refuel / crash）；低于绿线船下方闪提示，按 F 暂停碎石、弹 refuel 的 burn_pick（配乐换 space_choice，回来换回 flight_theme）；没东西可烧时提示改「已经没有能烧的了」；烧到 0 坠毁、返回 crash scene。cruise 没漏气时提示只写「↑ ↓ 躲开碎石」。测试参数 `--fuel_drain=n`。
- `scripts/fuel_bar.gd`：绿色安全线（StoryState 的 fuel_safe）、低于安全线填充闪玫瑰色且数字常显；`infinite`（flag flight1_wood_power）满格流光、写「无限」（像素字体的 ∞ 画歪了）。`level_forest.gd` 每帧把 safe / infinite 传过去。
- `scripts/story_runner.gd`：fuel 步骤 `safe`；新步骤 `game_over`（黑掉、停配乐、回标题，同倔强的灵魂那条路）；`take` 的 `all_burnable`；story_check 认 debris_steer 的 crash。`scripts/burn_pick.gd`：`until_at`。`scripts/chapter_flow.gd` SEED flags 加 c1_fuel_bar。
- `outputs/云 第一章完整剧本.docx` 第 08 节重写。
- 验证：四章 `--story_check` 0 错误；flight1 `--story_auto` 正常走完；`--fuel_drain=40` 触发一次补燃料后走完；`--fuel_drain=200` 两次补燃料后烧光坠毁、GAME_OVER；`--debris_full` 连拍看了无限 → 陨石 → 货舱 → 燃料下降 → 补燃料的画面；final `--story_auto` 照常。**没验证**：真人手感（drain 4/s、加到 300 是否合适）、坠毁后真的回到标题（自动玩不回标题）、货舱目前用的是驾驶舱里的转化装置（没有单独的货舱美术）。

### 2026-11-08 · Claude · 支线没触发就不在左下角显示

- 作者「只要没有和对应的物品交互，就应该显示的是，在蛇女的小屋里寻找可以燃烧的物品……每一条支线，如果没有触发，就不显示，如果触发了，就会在左下角显示这个任务线的下一步」。
- 原因：老松树 / 大嘴鸟 / 坡地雾三条支线的 objectives 只要 c1_side_open（一出门）就显示，没等玩家去碰。
- `data/forest_side_a.json`：`sa_pine` 场景开头设 `sa_pine_met`；「给老松树接一罐松脂」need 加 `sa_pine_met`。
- `data/forest_side_b.json`：`sb_toucan_hello` 开头设 `sb_toucan_met`、`sb_slope_go` 开头设 `sb_slope_met`；「陪大嘴鸟接果子」「去坡地的雾里看看」need 各加对应 flag。
- 收音机 / 路标 / 油灯三条本来就是拿到（sa_has_*）才显示，不动。
- 验证：两份 JSON 能解析；Python 按 `side_objectives()` 的规则模拟：屋里 / 出门后没碰任何东西只显示「在弥洛的小屋里寻找其他可以燃烧的物品」，碰了哪条才多出哪条。**没验证**：这台机器没装 Godot，没跑 `--story_check` 和游戏内截图。

### 2026-11-08 · Claude · 飞行一边躲边修二改：保持剖面视角整体缩小，三个漏点在窗 / 副驾驶座 / 工具箱；烧物品时放 space_choice

需求（作者）：「修飞机不对，保持这个视角，但是飞机缩小，窗外，副驾驶，和工具位置分别对应了三个要修的点」；「开始烧物品的时候应该触发 space choice 这个 bgm」。

- `scripts/cockpit_debris.gd`：有 `leaks` 时不再拉到船外远景、也不再画那个 7 像素小人——镜头把剖面整体缩到 0.6 倍、船挪到屏幕 78%（1.5 秒缓入缓出），舱里、晨、物件都在；晨本人 ←→ 走，走到漏点按住 E 修（播 repair，修时不走），↑↓ 照样躲。碎石碰撞按缩小后的船身轮廓（`_scale_hull`）。漏点：橙色裂口一闪一闪 + 往外扩的方框 + 白汽 + 嘶嘶声；站上去晨头顶出「E」和进度条。碎石提前量约 1.72 秒。
- `scripts/cockpit_room.gd`：加 `view_z / view_p / view_t`；`scripts/level_forest.gd` 的 `_update_camera` 在驾驶舱里照它缩放、平移镜头（船上下挪仍按屏幕像素）。
- `data/story_flight1.json`：leaks 改成 `{"t", "at"}`：6 秒 cockpit_window、15.5 秒 cockpit_copilot、24 秒 cockpit_toolbox。
- `scripts/story_runner.gd` `_burn_pick`：`burn: true`（放进转化装置烧）时开始放 space_choice、选完 2.5 秒淡出；第一关交玩具熊给弥洛那种不放。
- 验证：flight1 `--story_check`、`--story_auto`、`--debris_full`（三处都修好，43.8 秒）、final `--story_auto` 跑通无报错；截图看过缩小后的剖面和工具箱漏点。**没验证**：真人手感；0.6 倍非整数缩放下像素会有点不均匀（原来远景用的是重画的图，这里是直接缩）；BGM 只看了代码路径没听。

### 2026-11-08 · Claude · 飞行一删「这次不错」；小鹿临走送笔记本（150），烧了就不再写日记

- 作者「飞行，这次不错别刚夸完就出事这里删掉，把停顿也删掉……默认小鹿在临走之前给我们一个笔记本……如果烧掉就是150，如果不烧掉，那么就会默认往笔记本里面写一些东西，如果烧掉以后就不会写或者新增了」。
- `data/story_flight1.json` `start_flight1`：删掉那句 inner 和它前面的 relax + 1.5 秒 + 拍控制台，窗外换景后直接进碎石。
- `data/items.json` `journal`：改名「小鹿的笔记本」、新描述、keepsake_burn 120 → 150（id 不变，终章 burn_journal 等照旧）。
- `data/story_forest.json` `c1_bye_mom` / `c1_bye_child`：鹿加一句「这个本子给你……回来念给咱听」+ give journal。
- `scripts/story_runner.gd`：`_journal` 不再在背包没日记时凭空补一本；没有笔记本（森林里拿到之前、烧掉之后）就不写不新增。新 `_journal_writable()`，`journal_mark` / `journal_strike` 没本子就跳过（不警告、不弹提示）。结局里给的借来的纸（borrowed_paper）照旧能写。**副作用**：森林支线的三条日记（收音机 / 路标 / 油灯）在拿到笔记本之前，现在不会写。
- `scripts/chapter_flow.gd` SEED（直接进 flight1 的起点）owned 加 journal。
- `outputs/云 第一章完整剧本.docx`：07 加鹿送笔记本，08 删那句内心话，加笔记本规则说明，燃烧列表加笔记本，森林那三条日记删掉。
- 验证：四章 `--story_check` 0 错误；`--chapter=flight1 --story_auto` 跑通，最后背包里还有 journal。没测烧掉笔记本那条路（自动玩先烧玩具熊）。
- **发现但没改**：飞行一燃烧要的量 = 现有燃料 + 背包里无关材料合计 + 100（`fuel need_held`），可 11-07 以后 `flight1_materials` 不再先把无关材料自动烧掉，结果烧完玩具熊（100）还差，自动玩一路烧了熊、兔子皮毛、两块地板、告白信 5 件。待作者定是改回先自动烧无关材料，还是把需要的量改成「+100」。

### 2026-11-08 · Claude · 左上角支线去掉圆点；树屋支线写隐晦，点一件解锁一条

- 作者「支线任务……把列表形式的点去掉，同时这里要写的更隐晦一点，写，在蛇女的小屋里面寻找其他可以燃烧的物品，每点击一个，就解锁一个新的物品」。
- `level_forest.gd` `_update_objective()`：支线每行前面的「•  」去掉（含「陪兔子练舞」）。
- `data/forest_side_a.json`：objectives 最前面加「在弥洛的小屋里寻找其他可以燃烧的物品」（need c1_need_wood，not sa_house_searched；游戏里叫弥洛，没用「蛇女」）。sa_radio_get / sa_sign_get / sa_lamp_get 末尾加 count：三个 sa_has_* 都有就设 sa_house_searched（这条划掉）。三条送还支线（收音机 / 路标 / 油灯两条）去掉 need 里的 c1_side_open，在树屋里一拿到就立刻多出来，不用等出门。
- `outputs/云 第一章完整剧本.docx` 支线总说明补了一句。
- 验证：forest `--story_check` 0 错误；`--beat=c1_need_wood`、`--beat=sa_has_radio` 截图（拿收音机后多出「把收音机送回小吃棚」）。没测三件都拿完后划掉的样子。

### 2026-11-08 · Claude · 对话选项确认时的音效 + 特效

需求（作者）：每次选一个对话选项都要有音效和视觉触发；音效要空灵。
- 音效：新 `audio/sfx/choice_ring.wav`（`tools/choice_sfx.py` 生成，只用标准库）：两个玻璃钟音 A5→E6 往上一个五度、每个音一对微失谐正弦慢慢「呼吸」、垫一口高频气声、长尾混响。2.6 秒，峰值 -6 dBFS，播放 -9 dB。想换素材直接替换同名文件。
- 特效：`scripts/story_dialogue.gd` 的 `_menu_choose` 对 lines（对话选项）改走 `_line_chosen_fx`：选中那句字亮到发白再回落、底框染晨的紫红；一道细光从左扫到右；箭头处荡开两圈像素水波；9 粒 1 像素光点往上飘着闪着淡掉；没选的几句同时淡出。特效挂在对话界面上，菜单关掉后还飘约 0.6 秒。菜单关闭等待从 0.3 改 0.38 秒。道具选择条（items）不变，还是 tick + 闪一下。
- 验证：Godot 4.7.2 headless `--import` 导入成功、`--check-only` 通过；`--story_check`（forest）无问题；`--story_auto --qa_live --auto_to=c1_child` 跑过问背包选项，无 SCRIPT ERROR。没开窗口看实际画面、没听实际效果。

### 2026-11-08（三）· Claude · 兔子名字渐变（兔子 → 兔子首领王 → 普通兔子）、跳舞前晨自动站到兔子正对面、练舞时母兔跑来右边观战

需求（作者）：对话框一开始显示「兔子」，兔子说自己是首领时停住、名字渐变成「兔子首领王」，被打败以后变成「普通兔子」；不管哪一场跳舞，晨都自动走到正对兔子、固定距离的位置；第二次（练舞）母兔从右边跑过来，站在右边观战。

- 说话人改名：`story_runner.gd` 新 `speaker_def(who)`（speakers 的 `by_flag`，后面的优先），`_say` 和两处 murmur 用它；`say` 的 `"rename": flag`：先记旧名字再设 flag（快进也设上），把新名字交给 `dlg.say(..., rename_to)`。`story_dialogue.gd`：`_rename()` 等字打完 0.45 秒 → 旧名字 4 档淡出 → 换字、框重新量宽摆位 → 新名字带一点暖黄 4 档淡入再回原色；`_rename_lock` 期间确认键被吞掉，翻不到下一句；`_show_line` 把名字 alpha 复原。`docs/forest_chapter.md` 写了格式。
- `data/story_forest.json`：speakers.rabbit 加 `by_flag`（`c1_rabbit_chief` 兔子首领王 / `c1_rabbit_plain` 普通兔子）；「……我是首领。来比比舞步。」带 rename `c1_rabbit_chief`；比舞赢了以后加一句兔子「……我输了。永燃之木，归你了。」带 rename `c1_rabbit_plain`（补写，added）。`chapter_flow.gd` SEED 加这两个 flag。
- `scripts/rabbit_dance.gd`：开跳前晨总是走到兔子正对面 `FACE_DIST`（64）像素（站原来那一侧，墙外就换另一侧），两边互相转身；剧本的 `chen_at` 不再用（两处 mechanic 都去掉了；marker `c1_rabbit_chen` 留着没删）。
- 练舞 `c1_rabbit_practice`：开跳前母兔在右边远处（4700）出现、跑（speed 120）到兔子右边 `c1_rabbit_doe_near`（4545 → 4558），转向兔子观战；练完不再另走一次。
- **没在 Godot 里跑过**，待验证：名字渐变时框宽度变化的那一下跳不跳、渐变期间连按确认是否真的吞掉、自动玩（auto_delay）能否过去；英文名「Rabbit Chief King」作者看要不要改；晨走到 4452 时鹿（4495）会不会叠在中间；母兔 4558 在墙外 8 像素，靠近能不能出「母兔」提示。

### 2026-11-08（二）· Claude · 兔子舞步第二轮箭头改成「完整出现再淡没」；兔子原地等、靠近说话；母兔在右边远处、新图；练舞支线拿到永燃之木后才出现

需求（作者）：第二轮箭头应该还是完整呈现、但渐渐消失；鹿带去找兔子时兔子不该凭空出现，应该本来就在原地，靠近才能说话；「你看那边」往右看，母兔在远处；母兔按当前美术风格重画，蝴蝶结加得自然一点；练舞支线拿到永燃之木才出现。

- `scripts/rabbit_dance.gd`：fade 轮每个箭头都照常完整冒出来；跳到第 ceil(n/2) 下时前半段的箭头开始慢慢淡没（`STEP_SEC × 1.6`），之后每冒一个先完整亮 0.35 秒再 0.6 秒淡没，示范跳完一排都看不见。`_fade_row(hold, sec)`。
- `data/story_forest.json`：
  - 顶层 `residents` 加兔子（`c1_rabbit` 4516，朝左）：一直站在林子深处，鹿带过来时已经在那儿。`c1_rabbit` 去掉 show。
  - `c1_deer_go` 不再自动走到兔子面前、不再直接进 `c1_rabbit`，改成一句晨的独白；新 hotspot `c1_rabbit_meet`（at rabbit，need `c1_to_rabbit`、not `c1_got_wood`）靠近按键说话；新目标「跟兔子说说话」。
  - `c1_rabbit_challenge` 拿到永燃之木后直接 `c1_rabbit_leave`（设 `c1_rabbit_done`）；练舞要再跟兔子说话（原有 hotspot `c1_rabbit_practice` → `c1_rabbit_offer`）。「下次吧」改去新 scene `c1_rabbit_later`（一句台词，不再重跑 leave 把鹿挪回门口）；练完也不再 goto leave。
  - 「你看那边」：母兔先在右边远处淡入（`c1_rabbit_doe` 4375 → 4700，在 `wall_right` 4550 外面，晨走不过去），兔子和晨都转向右边，镜头过去再回来，再转回来。练完母兔走到兔子旁边（新 marker `c1_rabbit_doe_near` 4545），之后才能跟她说话。
- 母兔新图：`tools/rabbit_doe_art.py`（借 `tools/rabbit_art.py` 的画法，`py -3.14 tools/rabbit_doe_art.py [--preview 目录]`）→ `art/characters/rabbit_doe/rabbit_doe.png/json`。毛色比首领浅暖一点、耳朵往后收、一根睫毛，蝴蝶结画在像素里系在耳根上、跟着呼吸动，只有 idle。`npc_generic.gd` `art_for` / `has_own_doe_art()` 看到就用；`story_runner.gd` `_generic`、`ending_montage.gd` 有新图时不再贴 Polygon2D 蝴蝶结。
- **没在 Godot 里跑过**（本机没有 Godot），待验证：编辑器打开一次让 `rabbit_doe.png` 生成 .import（导出版需要）；`--story_check`；`--beat=c1_rabbit` 一带：兔子在原地、靠近出「兔子」提示、鹿站 4495 有没有挡；母兔 4700 那里画面有没有地面 / 背景（墙外），镜头能不能过去；练完母兔走到 4545 和兔子挤不挤；第二轮箭头淡没的节奏。

### 2026-11-08 · Claude · 燃料条平时只画条；左上角去掉「主线 / 支线」；对话中可开背包

- 作者「燃烧值进度条只有收到新的东西的时候，才会显示细节，不然的话只显示进度条本身，不显示数字和透明黑色背景。左上角支线和主线去掉这几个字。在对话当中应该随时可以点击背包或者按下 tab 打开背包，不会打断对话」。
- `scripts/fuel_bar.gd`：平时只画火苗 + 进度条；第一次出现 / 数变了 → 数字和半透明黑底淡入，滚完停 `DETAIL_HOLD`（2.5 秒）淡掉。读档 / 换章进来第一次 `set_fuel` 直接是现在的数，不从 0 滚。布局不变（数字淡掉的地方留空，条不跳）。
- `scripts/level_forest.gd`：目标行去掉「主线 · 」前缀，支线块去掉「支线」标题；没有主目标时的「主线已完成」改「目标已完成」。
- 对话中开背包：`_bag_ok_in_story()`（剧情在播、屏幕上是对话 / 旁白，不是道具选择条、特写、小游戏，右上角背包按钮在）时 Tab / B / I 或点背包按钮打开；开着时对话停在原地，关掉接着点。这次开的背包只看不「查看 / 使用」（不另起剧本打断对话）；关掉还原晨原来能不能走（鹿带路的自由走）。
- 验证：Godot 4.7.2 `--check-only` 两个脚本 0 错。**没在窗口里试过**：对话中按 Tab / 点背包、关掉后对话接着；燃料条数字淡入淡出的时机。

### 2026-11-08 · Claude · 闪回 1：三个障碍（Q / E / 左右交替）；触手碰到 = 关灯声 + 黑屏 3 秒

- 作者「触手回忆剧情杀的时候，应该是黑屏三秒钟才对的，触碰到的一瞬间，请你加上这个关灯音效，障碍物这里，应该有三个，一个是按 q，一个是按 e，还有一个是需要来回按左右才行」。
- `scripts/flashback.gd`：`OBSTACLES` 三个（路障 Q / 纸箱 E / 路障 ← → 交替，第三个复用路障图）；`_ob_key` 判按键对不对，`_set_qkeys` 按障碍建起身同款键帽（左右是两个并排）；`_lights_out`：关灯声、直接全黑、音乐雨心跳全掐、黑 3 秒。
- 新素材 `audio/sfx/light_off.mp3`（拷自 `story-jam/Assets/Sound Effects/open light.mp3`）。**还没导入**，需要用编辑器打开一次项目。
- **没在 Godot 里跑过**，待验证：F8「闪回 1」三个障碍的按键、左右交替手感、关灯那一下和 3 秒黑。

### 2026-11-08 · Claude · 鹿问背包选项调整；弥洛讲世界观 + 燃料条第一次出现

- 作者：妈妈线也要有「我好像有一个背包？」；孩子线「妈妈，你有没有见过一个背包？」改成「妈妈。我需要一个背包。」，后面对话按逻辑来。弥洛在「我是……晨」之后讲世界观（500 动力、手里能烧的不多、要一件至少 100 动力的东西），这里第一次出现燃烧值进度条，以后一直在屏幕上方；作者先说从这里开始大象的画和地图也能烧（150），随后改口「还是不让烧掉吧，就不用给燃烧值了」——最终保持不能烧。
- `data/story_forest.json`：`c1_ask_bag` 选项改（「我好像有一个背包？」去掉 need c1_child；孩子线新句跳新 scene `c1_ask_bag_need`，鹿用「咱 / 孩子」的口气回）；`c1_woke_b` 加弥洛三句（替换原「把小鹿送给你的玩具给我」），中间设 flag `c1_fuel_bar` + 等 1.6 秒`data/dev_names.json` 补名字。
- `data/items.json`：`elephant_drawing` 仍是 `no_burn`（只更新了 _note），不进任何燃烧选择。
- 新 `scripts/fuel_bar.gd`：上方正中的燃料条，画法照搬 `flight_hud.gd` 的进度条（暗轨道 + 琥珀填充 + 没满的玫瑰色虚点和刻度，满了亮绿），右边「有 / 要」。`level_forest.gd` 的 `_update_fuel_bar` / `fuel_bar_value`：flag 设上那一刻淡入、数字从 0 滚上去；森林 = 背包里所有能烧的动力合计 / 500，飞行段 = 燃料 / 需要；黑边放下时挪到黑边下面，对话框盖到就让开；显示时藏掉左上角旧的「火苗 x / y」。`chapter_flow.gd` 的 C1_FLAGS 带上 `c1_fuel_bar`（飞行一接着显示，河流篇 hud_fuel=false 不显示）。
- `scripts/burn_pick.gd`：名字后面标「· 动力 N」（玩家要能看出够不够 100），确认框只用名字。
- `outputs/云 第一章完整剧本.docx` 同步（02 鹿的选项、04 弥洛三句 + 燃料条（100 / 500））。
- 验证：forest / flight1 `--story_check` 0 错误；`--beat=c1_need_wood` 截图看燃料条（当时照片还算 150，显示 250 / 500；撤回后弥洛这里应是 100 / 500）；`--beat=c1_run --story_auto` 走到 burn_pick 截图（标「动力 100」）。**没验证**：撤回照片燃烧值后没重新截图；燃料条第一次出现的淡入手感、飞行一里燃料条和躲碎石画面会不会互相挡。

### 2026-11-08 · Codex · 起身、闪回和兔子舞步共用 QTE 音效

- 按作者要求，把试听的 `qte_rise.wav` 放进 `audio/sfx/`，以 PCM 导入。由 `scripts/qte_audio.gd` 共用切段，前五个音每段 0.4 秒，第六段从 2.0 秒起播放。
- `qte_fx.gd` 保留起身的五下蓄力和第六下释放。`flashback.gd` 的两处障碍各用七次蓄力映射五级，第八下释放。冲刺按追逐进度提高音级，逃脱时释放。`rabbit_dance.gd` 按对时叠加蓄力音，最后一步释放，原来的方向音和按错提示照常播放。
- Godot 验证了切点、连按取消淡出和释放自然结束。坠毁起身连拍、兔子舞步回归、闪回推障、追逐逃脱和被抓分支，以及四章 `--story_check` 通过。实机雨声和配乐下的音量待试听。

### 2026-11-08 · Claude · 闪回 1 推障碍的 QTE 改成起身同款：只有键帽、同样的特效和音效

- 作者「这里的 qte 不需要有文字描述，同理只显示按键即可，而且最好和游戏开头起身的 qte 一样视觉效果和音效」。
- `scripts/flashback.gd`：追照片那次的提示不再画「狂按 E 推开」，改成和 `getup_qte.gd` 一样的 E 键帽（下方正中 y 226、呼吸、按下压 1 像素亮边）；每个障碍建一份 `qte_fx.gd`（`_ob_fx_new`，CanvasLayer 56），按下 = 光圈 / 火星 / 蓄力光，推开 = 释放；被碰到 / 兜底推倒时收掉。声音沿用已接好的 `_qte_audio`。
- `scripts/qte_fx.gd`：加 `silent`（只画不播声音）和 `press(n, key, total)`。起身 QTE 调用方式不变。
- **没在 Godot 里跑过**，待验证：F8「闪回 1」撞上障碍看键帽和特效、推开那一下的释放。

### 2026-11-08 · Codex · 起身 QTE 音效试听

- 在仓库根目录的 `outputs/qte_rise.wav` 提供合成试听版。五级玻璃钟声按 C4、D4、E4、G4、A4 上行，第三下起渐加气流，第六下用 C 大和弦和上飘的光点声收尾。
- 检查 WAV 的六个起音、五级音高、结尾静音和文件格式。总长 3.500 秒，44.1 kHz / 16 bit 立体声，峰值 −3.50 dBFS。游戏内混音待试听。

### 2026-11-08 · Claude · 第一次闪回：看画后渐黑 → 睁眼进；玩家自己走；触手看不见就加速、进画面就放慢

- 作者「查看大象的画以后，应该有一个渐变过渡到黑的过程，然后黑屏直接睁眼效果到这个回忆杀区域……玩家自主操控……触手保持缓慢匀速前进，当玩家走的太远，就会加速，等到达玩家视角在放慢」。
- `scripts/paper_view.gd`：新参数 `"out": "black"`，收起时整屏 1.6 秒压到全黑，再铺剧本黑幕、拿掉这一层。
- `scripts/flashback.gd`：新参数 `"enter": "lids"`（`_intro_lids`，从黑里睁眼到街上）；第一次（`_photo`）晨交给玩家操控（障碍前收回、推开后还回）；新 `_photo_tentacles`（画面外加速到 360、进画面慢回 52 匀速）；追到照片前被碰到 = 卷住直接黑。
- `data/story_forest.json` `c1_drawing`：paper_view 加 `out: black`，flashback 加 `enter: lids`。`docs/闪回_实现说明.md` 第十二节。
- **没在 Godot 里跑过**（本机没有 Godot），待验证：`--check-only`、F8「闪回 1」实际看渐黑 / 睁眼 / 触手进出的节奏和难度。

### 2026-11-08 · Claude · 起身 QTE 按键特效 + 蓄力 / 释放音效接口

- 作者：要一个 QTE 按下的视觉特效 + 一个「逐渐升华，最后直接释放」的音效（音效由作者另外生成）。
- 新 `scripts/qte_fx.gd`（挂在关卡下自己的 CanvasLayer 39，键帽 40 的下面一层；释放后放完自己收掉，QTE 中途被跳过就跟着收）：
  - 第 1~5 下：键帽外弹一圈 1 像素切角方框往外扩、迸几颗 1 像素火星，越往后越远越亮越多；键帽外贴一圈「蓄力光」越攒越亮（最多 3 层）。
  - 第 6 下（释放）：蓄力光收掉，键帽外光圈扩开，晨脚下一圈像素椭圆贴地扩开，一把火星往上飘（混几颗晨的紫红），全屏极淡浅灰绿闪一下。
  - 全部硬边像素、不描边、最亮色 = 键帽亮边色，不用纯白。
  - 声音：`audio/sfx/qte_rise.wav|.ogg`（还没有，没文件静默）。前 5 下各播蓄力的第 i 级（每级 0.4s，末尾 60ms 淡出），第 6 下从 `RELEASE_AT`=2.0s 播到尾。
- `getup_qte.gd`：建 / 调 qte_fx（press / release / cancel 三处），+16 行。
- 音效需求写在 `docs/QTE_音效需求.md`（可以直接复制给 ChatGPT）。
- 验证：`--stage=crash --shots` 连拍看了整段 QTE（按键光圈、蓄力光、释放椭圆和火星都在位置上）；放了一个临时测试 wav 跑过一遍声音切段，无报错（测试 wav 已删）。**真实音效拿到后还没听过**。

### 2026-11-08 · Claude · 转圈只留启动加载，耳机 / 雨声黑屏不放

- 作者先要雨声黑屏也放转圈（假加载），又说耳机提示时不能有，最后「耳机过后还是不加了，影响听力」。最终：只有启动加载时有。
- 转圈抽成 `scripts/loading_spin.gd`（Sprite2D：`show_spin()` / `hide_spin()` 转完当前一圈再淡出），`main.gd` 用它；`level_forest.gd` 恢复原样，没有转圈。
- 没在 Godot 里跑过。

### 2026-11-08 · Claude · 启动加载：左下角泥芙转圈

- 作者「最开始黑屏加载这里，可以在左下角放一个鲸鱼妹妹转圈的动画，正好表示游戏正在加载」。
- `scripts/main.gd`：第一关从同步 `change_scene_to_file` 改成 `ResourceLoader.load_threaded_request` 后台加载；等的时候左下角（离边 8 像素）播 `niff_spin.png`（4 帧 100ms 循环，缩到 0.5 倍约 45 像素，nearest）。加载不到 0.15 秒就不出现；出现了就转完当前一圈再淡出（0.2 秒）才切场景。底色同 boot_splash。线程加载失败就退回原来的同步切换。
- 局限：关卡 `_ready` 在主线程跑，切过去那一瞬动画会停；引擎自己的启动画面（boot splash）之前那段不归游戏管。
- **没在 Godot 里跑过**（本机没有 Godot），待验证：启动看左下角转圈、0.5 倍缩小后像素是否难看（不行就改 `SPIN_SCALE` 为 1）、调试参数 `--stage=` 等照常生效。

### 2026-11-08 · Codex · 按新版剧情重新导出第一章剧本

- 更新 `outputs/云 第一章完整剧本.docx`，补入起身独白、问背包的新选项与回应、手动开包、追照片、燃烧教程、兔子舞步和飞行一的边躲边修与逐件燃烧。主线写到「第一章结束」，支线与可选互动随后单列。
- 对照现行 JSON 核查 139 个场景的中文内容，用 Word 检查 12 页排版。燃烧后的日记保留当前默认条目：玩具熊和全家福都没烧时，仍会写成烧了通勤卡。

### 2026-11-08 · Claude · 左上角主线 / 支线显示修正，去掉露出来的「\n」

- 作者「主线，支线显示有问题，还有换行符显示出来了」。`level_forest.gd` `_update_objective()`：
  - 支线那一块拼字时写成了 `"\\n"`（字面反斜杠 + n），屏幕上「支线」和每一条之间露出 `\n`，改成真正的换行。
  - 修好飞船以后原来把划掉的「修好飞船」塞进支线那一块（暗色小字，夹在主线和「支线」标题之间，像一条支线），同时主线那行写「主线已完成」，可后面还要「出发，回飞船」。现在：修好了、下一条主线还没出来时，主线那行写「主线 · 修好飞船（完成）」，支线那一块只放支线。
- 验证：本机没找到 Godot，没跑起来看，需要进游戏看一眼左上角。

### 2026-11-08 · Claude · 飞行一躲碎石：船更小、看得更远、更难；边躲边修漏气，不再停剧情

需求（作者）：起飞后的躲子弹场景，飞船再缩小、屏幕更早显示障碍物、增加难度；同时操作左右、维修和上下；维修不要任何剧情停顿。

- `scripts/cockpit_debris.gd`：远景船 0.65 → 0.55（最小那档图）、停在屏幕 80%（原 73%），碎石进画面到撞船头约 1.88 秒（原约 1.65）；碎石速度 FAR_SLOW 0.9 → 1.0；PLAN 9 波 → 11 波（换道间隔都是 2.8 秒）。终章 final_debris 也用同一套远景参数（跟着变小变快）。
- 新玩法 `leaks`（剧本参数）：远景小船上剖开一条船舱，里面一个 7 像素的小晨；漏点在船壳上闪橙光、往外喷白汽、嘶嘶响。←→ / A D 走过去，按住 E 约 0.7 秒修好（修的时候不能走，↑↓ 照样躲）。每个没修的漏点让船上下挪慢 35%（最慢 40%），不扣燃料、不会输；波次排完了还有漏就继续来零星单块，修完才收尾，超时兜底算修好。
- 顺手修了：「7 秒后提示淡出」原来每帧都调，后面重新亮的提示（含终章黑窗那句）会被立刻掐掉；改成只淡一次。
- `data/story_flight1.json`：flight1_debris 加 `leaks`（6 / 15.5 / 24 秒各漏一处），躲完直接进新 scene `flight1_leak_done`（设 flight1_leak / flight1_leak_fixed、漏点 prop 设 fixed、日记一条 toast）→ flight1_seat。原来的 flight1_leak（停下来找漏点）/ flight1_leak_fix（走过去修 + 独白）不再播，没删。
- 验证：`--story_check`（flight1）通过；`--story_auto`（flight1、final）跑通无报错；`--debris_full` 自动玩 3 处漏全修、44 秒；截了两张远景图看过。**没验证**：真人手感（难度、小晨是否看得清、E 键手感）。

### 2026-11-08 · Claude · 鹿对话：问背包加第二个选项「我好像有一个背包？」

需求（作者）：选了「我也不知道我是谁」以后，问背包那里除了「妈妈，你有没有见过一个背包？」再加一个「我好像有一个背包？」。
改动：`data/story_forest.json` 的 `c1_ask_bag` 选项加一条（need c1_child，跳 `c1_ask_bag_have`，鹿回「背包？……啊，我刚刚在那边看到了一个！ / 说不定就是你的……」）；原来选项后面「设 c1_asked_bag、鹿带路」那段拆成 `c1_ask_bag_go`，两边都 goto 过去。`data/dev_names.json` 补了两个新场景名。未进游戏实测。

### 2026-11-08 · Claude · 兔子舞步：箭头一轮比一轮少、加第四轮、同一步错多了箭头重新出现

需求（作者）：第一轮有箭头指引；第二轮跳到一半以后箭头渐变隐藏，要自己看兔子；第三轮纯隐藏；加一个第四轮也是纯隐藏、更长一点。辅助：同一个步骤失败超过两次，指引箭头重新浮现。

- `scripts/rabbit_dance.gd`：
  - 默认 `SEQS` 加第四轮（6 步：↓ → ↑ ← ↓ ↑）。森林 `c1_rabbit_challenge` 用默认，所以正式比赛变四轮；`c1_rabbit_practice` 自带三轮 seqs，没加轮，但同样按 show / fade / hidden 给箭头。
  - `round_mode(step, i)`：第 1 轮 show、第 2 轮 fade、之后 hidden；剧本可写 `"hide": [...]` 逐轮指定（`--story_check` 会检查）。fade：兔子跳到第 ceil(n/2) 下时，已给出的箭头 4 档淡没，后面的不再给。没给出的箭头透明占位，玩家按对时 `_reveal` 冒出来（亮）。
  - 辅助：`act()` 按错时记 `s.fails["轮:步"]`；`assisted(s)` = 这一轮有哪一步错了超过 `ASSIST_AFTER`(2) 次，即同一步第三次错后，这一轮接下来的示范和跟跳都按 show 给箭头（打印 `RABBIT_ASSIST`）。换一轮重新算。
  - `finished()` 也看 `done`：以前存的三轮已跳完（round = 3, done）不会回来跳第四轮。
  - `_clear_row` 淡出时乘原 alpha，透明占位的箭头不会闪一下。
- `scripts/rabbit_dance_demo.gd`：demo 改成 `retry: true`（不再错三次自动过，能试到辅助），状态栏 `x / 4`。
- `scripts/rabbit_dance_test.gd`：加规则测试（四轮、show/fade/hidden、hide 覆盖、同一步错三次才辅助、不同步不累加、换轮重算、旧 done 存档）；run 测试补第四轮的键。
- 文档：`docs/forest_chapter.md`、`docs/剧情改动/第一关新版_实现规格.md` 对应描述。
- **没在 Godot 里跑过**（本机没有 Godot），待验证：`rabbit_dance_test.gd` headless 全 PASS；开 demo（F12 → R）实际看第二轮淡没的时机、第三轮按对时箭头冒出来、同一步错三次后箭头回来；`--story_check`。

### 2026-11-08 · Claude · 片头 CG 跑完直接到背包前（删掉飞船到背包那段真实距离）

需求（作者）：从飞船到背包有一段距离，credit 本身已经是额外的循环，不需要这段真实距离；不能影响背景衔接。

- `scripts/c1_loop.gd`：新增 `_cash_loop()`，CG 卷完（`_tick_cg` 里 `_cg_left == 0`）时把跑步机虚拟位移 d 里的一圈（960）兑换成真实位移：晨、镜头（含 `_cam_override`）x += 960、`reset_smoothing`，所有视差层 `scroll_offset += 960 × scroll_scale`，d -= 960。Main / 地面都是 960 一圈，这一帧画面不变（和 `_place_world` 挪 `CRASH_DX` 同一招）。CG 至少卷 2880，所以每次都会兑换；自动玩也走跑步机 CG，一样生效。
- `scripts/run_credits.gd`：`Roll.shift_world(dx)`，还在屏幕上、钉在世界里的名字（非 sky）跟着挪，屏幕上不动。
- `data/story_forest.json`：跑完晨落在 520～584（看从跑步机还是从左边直接冲进 `c1_run`），背包一组锚点整体 +120：`c1_bag` 520→640、`c1_bag_wall` 470→590、`c1_bag_view` 440→560、`c1_deer_bag` 600→720，跑完再走约 40～100 像素就捡到。
- 没处理：`--beat` 直接跳过 `c1_run` 的那些节拍，晨的位置照旧（要多走这段）；跳的那一帧背包、鹿会直接出现在画面里（镜头 1.25 倍时）。
- **没在 Godot 里跑过**（本机没有 Godot），待验证：`--beat=c1_follow` 按 Shift 跑完 CG，看跳那一帧远景 / 前景 / 地面 / 名字有没有动，`C1LOOP cash` 打出来的 x；再往回走到飞船看远景是否连续。

### 2026-11-08 · Claude · 背包：描述挪到格子下面

需求（作者）：描述直接放在背包格子下面（格子只剩三行，下面空着），漂浮的道具往下平移一点。

- `level_forest.gd`：名字 + 燃烧值一行在 `BAG_NAME_Y` = 118（格子下面），描述从 136 到背包底（70 高），两者都从 x = 10 开始、332 宽（整个背包那么宽）。物品飘的中心 `BAG_FLOAT_AT` (236, 57) → (236, 68)，即格子右边那一整块的正中。「查看 / 使用」按钮位置不变。
- `qa_text.gd`：背包描述宽度检查 212 → 332，日记一条 200 → 320。
- 没在 Godot 里跑过，待验证：中英文截图看描述换行、四行左右能不能滚到底，飘的东西会不会碰到「查看」按钮。

### 2026-11-08 · Claude · 背包：拖动换位置

需求（作者）：物品可以随意切换位置，长按即可拖动。后来改：不要长按，直接拖动就可以。

- 改版：不再等 0.3 秒，按下以后鼠标挪动超过 `BAG_DRAG_PX`（3 像素）就拿起来；只点不动 = 照常选中。下面一条里的 `BAG_HOLD` 已删。

- `level_forest.gd`：格子 `gui_input` → `_bag_slot_input`；在有东西的格子上按住左键 `BAG_HOLD`（0.3 秒）拿起来，图标跟着鼠标（`_bag_ghost`），原格子图标变淡，鼠标下面那格提亮；松开在别的有东西的格子上 = 两件互换，在空格上 = 挪到最后一件后面（`Inventory.owned` 一直从第一格往后排、不留空），不在格子上 = 放回去。换的是 `Inventory.owned` 的顺序本身，存档 / 下次打开都保持。背包关掉时正在拖的取消。只做了鼠标，键盘没有拖动。
- 没在 Godot 里跑过，待验证：拖起来的灵敏度、拖到空格、拖到格子外、拖动中按 Tab 关背包。

### 2026-11-08 · Claude · 背包改版：三行格子、物品飘着展示、去掉分类后缀

需求（作者）：背包格子只留前三行；物品描述里的后缀（纪念品、任务道具这些）全删；物品展示从静态改成选烧什么时那套动态模板；去掉物品展示的边框，描述从格子第三行的高度开始，合理用满背包空间。

- `level_forest.gd`：`BAG_SLOTS` 24 → 12（4 × 3）。右上那块带框的静态大图（Panel + TextureRect）换成没有框的 `Sprite2D`，中心 `BAG_FLOAT_AT`（格子前两行那么高），每帧 `_bag_float_tick` 用 `burn_pick.float_pose` 翻着飘，换一件时从下面浮上来；放大整数倍，最多 4 倍、高 ≤ 44、宽 ≤ 80（不碰「查看 / 使用」按钮）。名字和燃烧值放在 `BAG_NAME_Y` = 88（格子第三行），描述从 106 一直到背包底（`DESC_H` 88 → 100，上下滚动小三角跟着挪）。删掉名字旁边的【纪念品】/【任务】和稀有度那一行；`_burn_line` 只给能烧的材料写「燃烧值 +n」，纪念品「烧掉可得」、「任务物品」、「私人物品，不能烧」都不写。
- `burn_pick.gd`：飘的动法抽成 `static func float_pose(...)`，选烧什么和背包共用（动法本身没变）。
- 风险：同时拿着超过 12 样东西时，第 13 样以后在背包里看不到（没做翻页）。
- 没在 Godot 里跑过（本机没有 Godot），待验证：`--beat=c1_need_wood --open_bag=elephant_drawing` 中英文截图，看飘的范围、名字行、描述到底部有没有出界，日记长文能不能滚到最后。

### 2026-11-08 · Claude · 捡到背包不再自动打开，第一次打开也能关

需求（作者）：最开始见到背包以后，应该指引玩家手动打开背包（一句话提示用 Tab 打开；用右上角打开也行），取消第一次打开没有关闭按钮的设定。

- `bag_pickup.gd`：背包特写收起后不再设 `_bag_after_story`，不自动打开背包；剧本 `c1_got_bag` 原有的 `key_prompt`「按 Tab 打开背包」（until photo）接着出，直到看完大象画。
- `level_forest.gd`：撤掉 11-07（七）那条的关闭叉部分——`_bag_refresh()` 里关闭叉一直显示；`_close_panels()` / `_open_settings()` 不再因为 `_first_photo_pending()` 拦着关背包、开设置。燃烧值那一行（火焰 + 数字）看照片之前照旧藏着；大象画的高亮、看照片前不能用别的物品照旧。
- 没在 Godot 里跑过，待验证。

### 2026-11-08 · Claude · 只有一个对话选项时放屏幕正中

- 作者「孩子，把你的背包给我这一句话，也要显示在屏幕的中央，即使只有一个选择，不然不知道要点击」。
- `scripts/story_dialogue.gd` `_open_menu`（lines 分支）：选项只有一个时不走 `_menu_dodge`，框收窄到字宽（最多 308）、放在屏幕正中（240, 135）。两个以上的选项照旧。影响所有过滤后只剩一个选项的 `choice`（目前就是第一关问背包两条线）。
- 验证：Godot `--check-only` 通过；**还没在游戏里看过**（正中可能压到人，要看一眼）。

### 2026-11-08 · Claude · 对话选项：箭头不再挤动文字

- 作者「选择的时候，右箭头会出现，但是不会影响选项本身的文字排版」。
- `scripts/story_dialogue.gd`（`_open_menu` 的 lines 分支、`_menu_style`、`_menu_rect`）：选项文字固定缩进一个「▸ 」宽，箭头改成每行一个单独的小 label 放在缩进里，选中才显示；文字本身不再带箭头/空格前缀，换选项时不跳、折行也对齐。点击范围把缩进那格也算进去，和原来一样大。
- 验证：未在游戏里看过，需要进一个对话选项确认箭头位置。

### 2026-11-08 · Claude · 说话音效（鹿 / 蛇女 / 兔子首领）

- 作者「开始加说话音效，22小鹿，23蛇女，25老鼠首领」（「老鼠首领」作者确认 = 森林里自称首领的兔子 `rabbit`）。
- 新素材 `audio/sfx/voice/voice_deer.ogg` / `voice_miluo.ogg` / `voice_rabbit.ogg`（dmochas dialogue bleeps pack 的 bleep022 / 023 / 025，用 ogg 版；wav 版是 32 位浮点）。
- `scripts/story_dialogue.gd`：`say` / `murmur` 多一个 `voice` 参数（说话人 id），`VOICES` 表里有的人打字时每 2 个字哔一声（标点空格不响、音高 ±6%、-8 dB、SFX 总线），补全 / 关框立刻停。`story_runner.gd`、`river_salvage.gd` 调用处把 `who` 传进去。以后加人只要往 `VOICES` 里加一行。
- 验证：`--import`、`--story_check` 无报错。**还没实际听过**音量和间隔，需要在游戏里听一下再调 `VOICE_DB` / `VOICE_EVERY`。

### 2026-11-08 · Codex · 去掉主标题阴影

- 按作者要求，在 `scripts/level_forest.gd` 移除标题画面主标题的文字阴影。
- Godot `--story_check` 完成，已用 `--stage=title` 截图确认中英文主标题均无阴影。

### 2026-11-08 · Claude · 测试用快进 / 跳过快捷键，F12 传送页加大节点跳关

- **快捷键**（`scripts/dev_panel.gd`，只在 debug 构建，面板开不开都管用）：按住 **Ctrl** = 全局 ×6 快进（`Engine.time_scale`，对话每句立刻自动推进，选项不替你选）；**F9** = 快进开 / 关（跨跳关保留，左上角「▶▶ 快进」，开关页也有）；**F10** = 跳过这一段（结局回看 / 驾驶舱小游戏走现有的 `dev_skip`）。之前只有开关页「跳过对话」，没有快捷键；坠毁开场、标题仍按作者规矩对玩家不可跳，快进只是让它们播得快。
- **F12 传送页**：地图下面按章列出「跳到大节点」按钮（读 `data/dev_names.json` 的 `beats`，节拍页删掉以后这些只给自测用），加「跳到下一章开头」。`beats` 新增**终章**：开场 / 选去处 / 结局一落地 / 坐下看大象 / 尾声 / 尾声城市列车 / 结局三 / 回母星；分支的标 `"end": true`，自测接着玩到章节结尾而不是下一个大节点。
- 验证（Godot 4.7.2 headless，本机在 `%LOCALAPPDATA%\Temp	he-cloud-godot-472\`）：`--check-only` 0 错；`--dev_test` 新加的「F9 开 / 关」检查 ok（真的按键进 viewport，time_scale、对话 auto_delay、左上角字都对，F10 空按不报错），开关 7 个、大节点 40 个。终章 7 个大节点逐个 `--chapter=final --beat=… --story_auto`：都跳到了、都自动玩到 final_done、0 脚本错误（原来想用的「找地方种种子」`final_e1_seed_todo` 跳不到——快进时种子被烧掉了——换成 `final_e1_met`）。**已有问题（不是这次改的，干净的 HEAD 一样）**：`--dev_test` 跳到森林第 2 个大节点 `c1_follow` 以后自动玩不跟鹿，触发倔强结局（`C1LOOP ending → STUBBORN_END`）退出，后面的大节点都没测到。Ctrl 按住、真窗口里的手感没人试过。

### 2026-11-07（十一）· Claude（elephant-sister 会话）· 大象背面航线图第二版、小兔子 / 小水母原尺寸图

- **大象背面的航线图**（作者 11-06：「不应该是简笔画，而是不同星球的地图」；11-07：「小镇我以为属于云层星」「芦苇地为什么不叫 xx 星」）：新工具 `tools/paper_map_art.py` 出 `art/forest_story/paper_map.png`。现在是五颗星：母星 → 森林星 → 绕开碎石带 → 河流星 → 云层星（云海上有大象，云里立着小镇的尖塔），云层星底下分三路：小镇 / 芦苇星 / 回母星。「芦苇星」是占位名，等作者定。`scripts/paper_view.gd` 的 `BACK_LABELS` 翻到背面时叠地名（中英文）。驾驶舱小航图跟着改（`tools/cockpit_final_art.py` 的 `travel_map()` → `art/cockpit/cockpit_map.png`）。
- **小兔子、小水母**（终章会话要的，结局回看用）：新工具 `tools/rabbit_kit_art.py`、`tools/jellyfish_small_art.py`，出 `art/characters/rabbit_kit/` 和 `art/characters/jellyfish_small/`。引擎看到这两个文件夹就不再缩放兔子、大水母，第一章兔子家的三只小兔子也一起换了。
- 验证：headless `--story_check` 森林、终章 0 错误，预览都是 Python 合成的。**没开窗口**：翻面时地名的位置、蒙太奇里小水母的高低、第一章小兔子站位，留到「去测试」。明细见 `docs/夜测_11-05_汇总.md`。

### 2026-11-07（十）· Claude（终章会话）· 结局回看蒙太奇

- 作者要「回看过往」：三个去处的结局最后、全剧终之前，先母星列车，再每个支线 NPC 一镜（兔子、大嘴鸟、鹿、弥洛的小屋、阿汀、鼠妈、水母、泥芙），每镜约 3.4 秒，按 flag 分「做了任务 / 没做」两版，不可跳过，约 41 秒。
- 新 `scripts/ending_montage.gd`；`story_runner.gd` 加 `montage` 步骤（`_montage`、`montage_ui`）；`level_forest.gd` 回看时 Esc、齿轮不开设置；`npc_generic.gd` 加 `art_for`（小兔子有自己的图就不缩）；`data/story_final.json` 两处 `end_chapter` 前加 `{"do": "montage"}`。
- 验证：headless story_check 0 错；三个去处加全支线 seed 各自动玩到制作人员，AUDIO_QA、QA_LIVE 全 0。明细见 `docs/第三章计划.md` 〇·二、`docs/夜测_11-05_汇总.md` 末尾。没开窗口，画面还没人看过。

### 2026-11-07（九）· Claude（ch1-story 会话）· 森林删通讯器、晨的独白减量

- **删通讯器**（作者：「手机没有用，删掉」）：`data/story_forest.json` 的 `luggage` 去掉物品 `communicator` 和 `phone_open`；`revisit` 删号码 / 发送失败那几句；`farewell` 删存联系人一整段（连同鹿进屋那句）。都在旧流程场景里，新第一章原本就播不到。森林没有 `phone_*` / `msg_*` flag。
- **晨的独白要少、留下的打在屏幕上**（作者全局规则）：只动新第一章。`forest_side_a.json` 删车票两句，四个「做完再点」的点标 `retired`；三处「看一眼」和残骸那句改 `inner` fade。`story_forest.json` 删 4 条和左上角目标重复的闲置提示，顶层加 `"hints_inner": true`。`scripts/story_runner.gd` 的 `_update_nudge` 看到它就把晨的提示交给 `_inner`，不出对话框；别的章想一样，在剧本顶层加这一行。
- 验证（headless）：`--story_check` 0 错；妈妈线、孩子线 `--story_auto --qa_live` 全过。闲置提示走屏幕字那条路没跑到。详见 `docs/夜测_11-05_汇总.md` 末尾两条。

### 2026-11-07（八）· Claude（Cowork）· 第一次闪回（追照片）重做：障碍狂按 E、照片进背包、触手一碰就黑

需求（作者）：刚进闪回不出触手，只有场景；跑一段以后照片从右边飘过来，玩家一直追它；中间碰到障碍要按很多次 E 才能过，障碍按现有像素风格画；追到照片后物品加进背包（复用右上角背包那个飞进去的动画），出「获得地图」；然后触手从左边快速靠近，碰到晨的一瞬间直接黑屏。

- `scripts/flashback.gd`（只改第一次，`_photo = id == 1`；二～四次没动）：
  - 开头不涌触手、不回头看、没有冲刺；晨自己往右跑。`PHOTO_AT` 2.2 秒后照片从屏幕右边外慢慢飘进来，在她前面飘。
  - 两个障碍（`OBSTACLES`：1150 施工路障、2450 一摞三只纸箱）。撞上就停、出「狂按 E 推开」（提示挪到 y 122，在头顶，不压人）；按 `OB_NEED` = 8 下推开：每下障碍晃一下、往前挪一格、她往前顶一下、扬尘；最后一下路障拍倒在地（换倒地图）往前滑，纸箱散开。鼠标 / 触屏点按也算。`OB_GUARD` 40 秒不按会自己倒（只防软锁）。
  - 过了最后一个障碍 `CATCH_AFTER` 1.6 秒，照片落回她手里，飞进右上角背包（和剧本 `give` 同一条轨迹：先跳一下再划弧，背包弹一下、`level.bag_bump()` 的「嗒」），出「获得：地图」。
  - 停 0.5 秒，晨回头，触手从画面左边缘外 1 秒内越来越快地扑过来（心跳、紧张音乐拉满），碰到她直接全黑（不淡），之后接原来的剧本（看照片、翻到地图……）。
  - 删了原来的空格跳栏（`_barriers` / `_vault`）。新增测试参数 `--fb_shots=目录`、`--fb_shot_every=秒`（闪回里定时存截图）。
- `tools/flashback_obstacle_art.py`（新）→ `art/flashback/obstacle_barrier.png`、`obstacle_barrier_down.png`、`obstacle_box_a/b/c.png`：照 `city_art.py` / `flashback_train_art.py` 的城市灰，1 倍像素、无描边，暖色只给警示灯和纸箱。
- `data/story_forest.json`：`c1_drawing` 的 flashback 加 `"got": {"zh": "地图", "en": "Map"}`（「获得：%s」用的名字；没写 got 的旧 `went_wrong_first` 只是照片淡掉，不飞背包）。
- 验证：云端 Godot 4.7，`--beat=c1_got_bag --fb_dev=1 --story_auto --fb_full` 按真实时长跑并每 0.2 秒截图：照片 2.2 秒飘进来，路障 / 纸箱各 8 下推开，照片进背包、出「获得：地图」，触手扑过来碰到即黑，接着 `paper_view` → `c1_woke`，0 个脚本报错，全程约 22 秒。快速自动玩（×0.4）也通。森林 `--story_check` 0 错误。手感（8 下够不够、障碍大小）和声音没人实机试过；推的时候城市前景的黑车偶尔会挡住提示约 1 秒（作者之前说前景不动，没改）。

### 2026-11-07（九）· Claude（Code）· 飞船烧东西改成自己挑：背包里所有能烧的，选一个烧一个（burn_pick 加 kind / burn / repeat / until_fuel / after）

需求（作者）：喜欢燃烧教程里熊翻着飘的画面；飞船选烧什么时不要自动烧，也不是二选一——背包里所有能烧的都能选，选一个烧一个（多选多），物品框在最下方，中间是悬空翻转的那一件。
- `scripts/burn_pick.gd` 新增可选字段：`kind`（只列这一类 fuel_kind）、`burn`（确认后真的从背包烧掉，走 `_burn_held`：加燃料、设 burned_*、提示）、`repeat`（一件接一件挑）、`until_fuel`（燃料够了就停；烧光了也停）、`after`（{物品: scene}，烧完播那段台词，只放台词不要 goto）。每轮前 `_reset()` 清界面。不写这些字段的旧用法（第一关熊）不变。
- `story_runner.gd`：`_burn_held` 认 `no_closeup`（burn_pick 自带烧的动画，不叠特写）。
- `data/story_flight1.json`：`flight1_materials` 不再自动烧无关物品，只走到转化装置、设 fuel_short / flight1_fuel_low，然后 goto `flight1_fuel_choice`；`flight1_fuel_choice` = 旁白「放进转化装置的东西，无法取回。」→ `burn_pick {burn, repeat, until_fuel, after}`（背包里所有能烧的）→ flag `flight1_burned` → `flight1_after_burn`。小熊「对不起。」/ 全家福「……我会记起来的。」改放进 `flight1_after_deer_bear` / `flight1_after_family_photo`。旧的 `burn_deer_bear` / `burn_family_photo` / `burn_blue_stone` 等分支留在文件里，不再走到。
- 没跑：本机没有 godot，只确认 JSON 能解析。**没实机试**，请跑 `--story_check` 和飞行段。注意：燃料需求（`need_held`）按「现有 + 全部无关物品 + 100」算，所以不烧够无关物品、又没烧大件私人物品时燃料不会到，会一直挑到烧光。

### 2026-11-07（八）· Claude（Cowork）· 第一次闪回（追照片）重做：障碍狂按 E、照片进背包、触手一碰就黑

需求（作者）：刚进闪回不出触手，只有场景；跑一段以后照片从右边飘过来，玩家一直追它；中间碰到障碍要按很多次 E 才能过，障碍按现有像素风格画；追到照片后物品加进背包（复用右上角背包那个飞进去的动画），出「获得地图」；然后触手从左边快速靠近，碰到晨的一瞬间直接黑屏。

- `scripts/flashback.gd`（只改第一次，`_photo = id == 1`；二～四次没动）：
  - 开头不涌触手、不回头看、没有冲刺；晨自己往右跑。`PHOTO_AT` 2.2 秒后照片从屏幕右边外慢慢飘进来，在她前面飘。
  - 两个障碍（`OBSTACLES`：1150 施工路障、2450 一摞三只纸箱）。撞上就停、出「狂按 E 推开」（提示挪到 y 122，在头顶，不压人）；按 `OB_NEED` = 8 下推开：每下障碍晃一下、往前挪一格、她往前顶一下、扬尘；最后一下路障拍倒在地（换倒地图）往前滑，纸箱散开。鼠标 / 触屏点按也算。`OB_GUARD` 40 秒不按会自己倒（只防软锁）。
  - 过了最后一个障碍 `CATCH_AFTER` 1.6 秒，照片落回她手里，飞进右上角背包（和剧本 `give` 同一条轨迹：先跳一下再划弧，背包弹一下、`level.bag_bump()` 的「嗒」），出「获得：地图」。
  - 停 0.5 秒，晨回头，触手从画面左边缘外 1 秒内越来越快地扑过来（心跳、紧张音乐拉满），碰到她直接全黑（不淡），之后接原来的剧本（看照片、翻到地图……）。
  - 删了原来的空格跳栏（`_barriers` / `_vault`）。新增测试参数 `--fb_shots=目录`、`--fb_shot_every=秒`（闪回里定时存截图）。
- `tools/flashback_obstacle_art.py`（新）→ `art/flashback/obstacle_barrier.png`、`obstacle_barrier_down.png`、`obstacle_box_a/b/c.png`：照 `city_art.py` / `flashback_train_art.py` 的城市灰，1 倍像素、无描边，暖色只给警示灯和纸箱。
- `data/story_forest.json`：`c1_drawing` 的 flashback 加 `"got": {"zh": "地图", "en": "Map"}`（「获得：%s」用的名字；没写 got 的旧 `went_wrong_first` 只是照片淡掉，不飞背包）。
- 验证：云端 Godot 4.7，`--beat=c1_got_bag --fb_dev=1 --story_auto --fb_full` 按真实时长跑并每 0.2 秒截图：照片 2.2 秒飘进来，路障 / 纸箱各 8 下推开，照片进背包、出「获得：地图」，触手扑过来碰到即黑，接着 `paper_view` → `c1_woke`，0 个脚本报错，全程约 22 秒。快速自动玩（×0.4）也通。森林 `--story_check` 0 错误。手感（8 下够不够、障碍大小）和声音没人实机试过；推的时候城市前景的黑车偶尔会挡住提示约 1 秒（作者之前说前景不动，没改）。

### 2026-11-07（九）· Claude（Code）· 飞船烧东西改成自己挑（burn_pick 加 kind / burn / repeat）

需求（作者）：喜欢燃烧教程里熊翻着飘的画面；飞船选烧什么时不要自动烧，让玩家选，物品框在最下方，中间是悬空翻转的那一件。
- `scripts/burn_pick.gd`：新增可选字段 `"kind"`（只列 `fuel_kind` 是这一类的，如 unrelated）、`"burn": true`（确认后真的从背包烧掉：走 `_burn_held`，加燃料 + 提示）、`"repeat": true`（一件接一件挑，直到没有可烧的）。每一轮前 `_reset()` 清界面。没写这些字段的旧用法（第一关熊）行为不变。
- `story_runner.gd`：`_burn_held` 认 `no_closeup`（burn_pick 自己已经有烧的动画，不再叠特写）。
- `data/story_flight1.json`：`flight1_materials` 里原来自动烧的 `burn_held {kind: unrelated}` 换成 `burn_pick {kind: unrelated, burn, repeat}`，去掉紧跟着的 `converter_burn` 音效（burn_pick 自带火声）。
- 没有跑：本机没有 godot，JSON 解析通过，**没实机试**；请跑一次 `--story_check` 和飞行段。`flight1_fuel_choice`（deer_bear / family_photo 二选一）仍是原来的托板界面，没动。

### 2026-11-07（八）· Claude（Cowork）· 选烧什么的新模板 burn_pick（第一次：弥洛要玩具熊）

需求（作者）：第一次教程选烧什么要有个好模板——用闪回里旋转的地图（照片）那套动法，让小熊在天上飘；上方写「选择你要烧掉的物品」，最下方一排能烧的物品，选的时候显示简介；回车弹出「是否要烧毁 xx」，选了就触发动画、交给蛇女。不是「给 / 不给」两个选项。

- 新文件 `scripts/burn_pick.gd`（剧本步骤 `burn_pick`，用法写在文件头）：整屏压暗；上方标题；中间选中的那件放大 4 倍，按 `flashback.gd` 里照片的动法翻着飘（前后晃、上下两层正弦、rotation、scale.x 窄宽翻面），换一件时从下面浮上来；下面名字 + 简介（物品 desc）；最下方一排格子（驾驶舱托板同样式），←/→ 或鼠标挑。回车 / E / 空格 / 单击 → 确认框「要烧掉「名字」吗？」烧掉 / 再想想（Esc = 再想想）。确认后：写了 `to` 就沿弧线飞到那个人跟前、缩回原大小淡掉；没写 `to` 就就地烧掉（变暖、散火星）。然后 goto `scenes[物品]`，没有就 `then`。能烧 = `keepsake_burn` / `burn` > 0（大象照片、地图这些不出现）。
- `story_runner.gd`：`STEPS` 加 `burn_pick`、`_burn_pick()`；跳节拍 / 可达性 / `--story_check`（`_would_progress`、`_reach`、`_falls_through`、房间推断、`_would_progress_flags`、validate）都认它的 `scenes` + `then`。
- `data/story_forest.json`：`c1_woke_b` 的「给你 / 不给」换成 `{"do": "burn_pick", "id": "c1_bear_pick", "to": "miluo", "scenes": {"deer_bear": "c1_bear_give"}, "then": "c1_bear_b"}`；前面两句旁白照旧；`c1_bear_keep` 删了（`dev_names.json` 里那条也删了）。`c1_bear_give` 没动（take → 弥洛「开个玩笑的」→ 还回来）。
- 验证（云端 Godot 4.7，电脑上最新的改动覆盖 git HEAD）：四章 `--story_check` 0 错误；`--beat=c1_got_bag --story_auto` 中英文截图：标题、熊翻着飘、简介、确认框、熊飞到弥洛手边、`c1_bear_give` → `c1_bear_b` 正常；临时多塞 4 件东西测了一排 5 格、换选、「再想想」回去再确认（`--story_auto=full --burn_pick_back`，测完删掉了）；`--story_auto --qa_live --main_only` 森林跑完，softlock 0，overlap 4 条都是原来就有的（片头名字、成就条）。**没实机手感**：熊翻面时有一瞬间很窄（和照片同样的 0.2 倍），觉得怪可以把 `_process` 里 0.6 + 0.4·cos 调小幅度。

### 2026-11-07 · Codex · 导出第一章完整剧本

- 生成 `outputs/云 第一章完整剧本.docx`。主线从开场写到飞行一的「第一章结束」，之后单列森林支线、隐藏结局和可选互动。保留当前台词、选项及回应，方括号概述演出和小游戏。
- 对照现行 JSON 核查 138 个场景的中文内容，使用 Word 渲染检查 12 页排版。全家福的燃料分支按需持有标注，现行开场流程未发放该物品。

### 2026-11-07（八）· Claude（Cowork）· 跟鹿那段原地循环 + 结局「倔强的灵魂」；片头 CG 改回自动跑

需求（作者）：CG 开始以后自动跑，不用一直按 Shift（推翻（六）里「按住 Shift 才播」）；从走路那里就无限循环，往回走无所谓，往前走必须按 Shift 跑才能出去；走一段时间还不跑就出「如果不奔跑的话，或许就再也出不去了……」；那句出来了还不跑，就让回忆的触手追上来，碰到之前直接结束，弹成就「倔强的灵魂」，重新开始游戏。

- 新 `scripts/c1_loop.gd`（level_forest `_ready` 里建，节点名 C1Loop）：c1_follow 之后、c1_run 之前，晨走到 c1_run_go 左边 40 像素（x -440）再往前走就上「跑步机」：世界 x 钉住（`chen.intro_run`），虚拟位移 d 往前加，所有 Parallax2D 按自己的 scroll_scale 往后卷 dd×scale（和镜头真的往前走一样），脚按 `ground_fn(x + d)` 贴地。地面和 Main 都是 960 一圈，所以 d 是 960 整数倍时画面和世界完全对得上。
  - 跑步机上按 Shift 跑起来 → 直接播 c1_run（CG）；从左边一路 Shift 跑过来的照旧撞 c1_run 的 hotspot。
  - 往回走：先倒着卷回上一个整圈再放开，然后真的在世界里往左走（残骸还在原地）。
  - 往前走累计 18 秒 → 潜意识字「如果不奔跑的话，或许就再也出不去了……」；再往前走 15 秒 → 结局。
  - 自动玩（--story_auto / --autoplay）不上跑步机、不出结局。
- 新 `scripts/c1_stubborn_end.gd`：结局。晨被锁住继续往前走，左边一团黑里伸出触手（画法、颜色直接照 flashback.gd 的触手），越追越快，心跳（heartbeat.mp3）越来越快越响，bgm 和鸟叫退下；触手尖离她 20 像素时整屏一下黑、声音全停 → flag `c1_stubborn` → 成就卡 → 4.2 秒后 `title_after_credits()` 回标题重新开始。
- `data/achievements.json`：加 `stubborn_soul`（倔强的灵魂 / Stubborn Soul，all: c1_stubborn）。
- `scripts/run_credits.gd`：去掉（六）的 Shift 门控和「Shift」键帽；intro 有 C1Loop 时 `loop.cg_begin(时长)`，CG 在跑步机上自动跑，速度算好让结束时 d 正好是整圈（至少卷 2880），放开以后无缝；没有 C1Loop 时退回原来的 tween。c1_run 删掉切 theme 的那步（（六）做的）保留。
- 验证（云端 Godot 4.7，`--beat=c1_follow`，模拟按键）：只按 → ：晨钉在 -440，d 一直涨，18 秒出那句，再 15 秒触手追上，黑屏 + 成就卡「Stubborn Soul」，然后重新载入（截图核对过）；走 7 秒后按 Shift：进 c1_run，CG 自动跑，结束 d = 4800（5 圈），晨接着跑到背包、c1_got_bag 正常；走 7 秒后按 ←：卷回 d = 960 后在世界里往左走到墙。`--story_check` 0 错误，`--story_auto --beat=c1_follow` 跑完整章。

### 2026-11-07 · Codex · 导入新版中英文物品描述

- 按审核表的物品 ID 和来源更新 `items.json`、`items_later.json`、`forest_side_a.json`、`forest_side_b.json` 的 62 条描述，包括照片背面的地图和修好后的音乐盒。终章的日记首页和借来的纸使用 `items_later.json` 中优先注册的主表版本。
- Godot headless 逐条通过背包详情核对 62 条中英文，森林、飞行一、河流和终章的 `--story_check` 均完成。

### 2026-11-07（七）· Claude（Cowork）· 第一次打开背包不显示关闭叉和燃烧值

需求（作者）：最开始打开背包的时候，默认不显示背包的关闭按钮和火焰 icon，从第二次手动打开背包才可以关闭。

- `level_forest.gd`：`_bag_refresh()` 里按 `_first_photo_pending()` 藏起右上角的关闭叉（`_bag_w["close"]`）和燃烧值那一行（火焰 + 数字，`_bag_w["total_row"]`）。「第一次」= 捡到背包后自动打开、必须先看大象照片的那一次（这时 Esc / Tab / 点背包图标本来就关不掉）；看完照片（`c1_chase_done`）以后再手动打开，叉和燃烧值照常显示、能关。
- 验证：云端 Godot 4.7（以电脑上最新的 3 个改动脚本覆盖 git HEAD）`--beat=c1_got_bag --open_bag=elephant_drawing` 截图：没有叉、没有火焰；`--beat=c1_need_wood` 同样打开：叉和火焰都在。`--story_check` 完成。

### 2026-11-07（六）· Claude（Cowork）· 奔跑片头：不换 bgm，按住 Shift 才播

需求（作者）：c1_run 自动播制作人员那段不要切 bgm，保留森林的；必须按住 Shift 跑才往下播，不跑就停；地图本来是循环的，原地无缝循环跑，跑完接着玩，不用往回走一大段。

- `data/story_forest.json`：c1_run 删掉 `{"do": "music", "track": "theme", "fade": 0.8}`，森林 bgm（c1_crash 起的）接着放。
- `scripts/run_credits.gd`（intro 模式的 `_forest_loop`）：原来是一个固定时长的 tween 自动卷背景、自动跑。现在每帧看 Shift：
  - 按住 → 晨原地跑（`intro_run`，世界 x 不变），Far / MidFar / Mid / Main / Front 按进度往后卷，名字的钟（`Roll.gate`）走；
  - 松开 → 晨按惯性停下，背景和名字一起停住（名字整个冻住）；停 0.6 秒后屏幕下方出「Shift」键帽（和 Q 键帽同样式），跑起来淡掉；
  - 进度和名字共用一个钟，播完时每层正好卷整数圈（1/1/2/3/4），放回原 offset 不跳；晨站在进 c1_run 的位置接着玩。自动玩当成一直按着。
- 验证（云端 Godot 4.7，`--beat=c1_follow`，模拟按住 Shift + →）：进 c1_run 后晨 x 一直是 -509；中途松开 3 秒，Main 的 offset 和名字的钟都停住、键帽亮到 1.0；再按住继续；满 18 秒（Main 卷 2880 = 3 圈）后 offset 回到 0，晨接着跑到背包、`c1_got_bag` 正常触发。`--story_check` 0 错误。

### 2026-11-07 · Codex · 等下落滚动结束再进电影视角

- `level_forest.gd` 用标题背景的 `finished()` 接坠毁过场。低帧率下标题背景会放慢滚动，固定倒计时可能在落到底前切走。
- Godot headless 固定 60 / 15 FPS 验证：下落途中有雨丝、闪光和雷声，滚动结束后才拉黑边，黑边到位约两秒后飞船入场，起身提示只有 Q，雨丝随按键淡出。`--story_check` 完成。闪光和雨丝的实际观感待实机确认。

### 2026-11-07（五）· Claude（Cowork）· 标题画面：塔不动，云平滑漂

需求（作者）：标题画面塔的图层不应该动；后面云层的移动要平滑。

- `title_cloud.gd`：`DRIFT` 6 → 0。原来镜头 50 秒一个来回左右漂 ±6 像素，塔、房子、风车（town_far / town_back 等 scroll > 0 的层）都跟着视差晃；现在镜头定住，只有云层按 room.json 里自己的 `drift` 漂。
- `room_stage.gd`：新增 `smooth_drift`（默认 false，游戏里的房间不受影响）。标题打开它：有 drift 的层用小数位置，不再每帧取整，慢云不再一格一格跳（canvas_items 拉伸下能走到 1/3 游戏像素）。
- 验证：云端 Godot 4.7 `--stage=title` 连续 12 秒记录各层 x：town_far / town_back / spires 一直不变；streaks / far / midfar / mid / near 按小数连续移动。

### 2026-11-07（四）· Claude（Cowork）· 耳机提示 → 标题这段不能跳过

需求（作者）：开场从耳机提示到标题画面，不能用空格跳过（之前 INTRO 阶段按空格 / 回车 / 点击会直接 `_skip_to_title()`）。

- `level_forest.gd` 的 `_input`：`S.INTRO` 只吞掉确认键，不再跳到标题。`S.HEADPHONES` 本来就不能跳。`_skip_to_title()` 保留给 `--stage=title` 等调试入口。
- 本次以电脑上最新的 `level_forest.gd` 为底改（里面已有别人 11-07 加的「返回标题不再出耳机提示」等改动，原样保留）。
- 验证：云端 Godot 4.7 从启动跑起，在耳机和 INTRO 阶段各按几次空格，状态都没有提前跳到 TITLE，按原来的节奏进标题。

### 2026-11-07（三）· Claude（Cowork）· 修复起身 QTE 卡死

现象（作者）：QTE 变得特别卡。
原因：电脑上的 `getup_qte.gd` 是（二）的新版，会调用 `level.qte_weather / qte_thunder`；但 `level_forest.gd` 还是（一）的旧版，没有这两个函数（（二）的写回没有真正落盘）。
每按一次 Q 都报 `Nonexistent function 'qte_weather'`，`press()` 在报错处中途退出，最后一下也走不到 `_chen_get_up()`，晨永远站不起来；雷每 3 秒再报一次错。
在云端用 Godot 4.7 复现：旧组合 QTE 跑满 60 秒不结束；修好后正常起身。性能对比（同一台机器、软件渲染、自动连按）：改动前后 QTE 每帧耗时基本一样，不是性能问题。

- 重新写回 `level_forest.gd`（第二版，带 `qte_weather / qte_thunder`），并回读核对过 md5 一致。
- `getup_qte.gd`：调用这两个函数前先 `has_method` 检查，以后两个文件再不同步也只是没有天气变化，不会卡死。
- **注意**：如果 Godot 编辑器里开着 `level_forest.gd`，外部改动后编辑器会提示重新加载，要选「重新加载」（Reload），别选「重新保存」，否则会用编辑器里的旧内容覆盖。

### 2026-11-07（二）· Claude（Cowork）· 雨和雷在按 Q 的过程中逐渐停

需求（作者）：雨点和雷在按 Q 的过程中消失（原来 QTE 一开始雨就 2.2 秒淡掉，雨声在落地时就淡掉了）。

- `level_forest.gd`：`_begin_getup_qte` 不再一开始收雨；新增 `qte_weather(k)`（雨丝透明度 + 雨声按 k 降，0 时收掉）和 `qte_thunder(k)`（闪电亮度、雷声音量随 k 降，越往后越远）。`_start_crash` 里雨声（`_title_rain`）不再随小镇淡出，改为保持在 `CRASH_RAIN_DB = -9`；`_skip_crash` 跳过时把雨声淡掉。
- `getup_qte.gd`：每按一次 `qte_weather` 降一档（1 → 约 0.2），站起来那一下 1.4 秒停完；没站起来时每 2.4~3.6 秒一声雷（第一声在 1.2 秒）。

验证：gdtoolkit 语法解析通过；**还没实机跑**。

### 2026-11-07 · Claude（Cowork）· 开场下落天气 + 坠毁节奏 + QTE 去文字

需求（作者）：从云层落到森林的途中就要下雨，同时打雷、屏幕闪光，符合现有美术；落到底停住后再进电影视角，等 2 秒飞船才进来；起身 QTE 不要文字，只显示一个 Q 键。

`scripts/level_forest.gd`
- 新增 `OpeningSky` CanvasLayer（`_opening_sky_layer()`）：开场雨不再挂在 `Overlay`（第 10 层，会被第 11 层的标题小镇盖住），而是单独一层——下落时第 12 层（盖过小镇、在 UI 20 和黑边下），小镇释放后（`_title_bg_off`）降到第 9 层（和原来一样在暗角 / 闪电冷光下面）。同层有一块 `SkyFlash` 冷光。
- `_start_descent`：下落 12% 开始下雨（先 0.45 透明度，40% 起加到满）；三次闪电 + 雷：30%（远、暗，雷晚 0.45 秒）→ 52%（全黑段）→ 70%（近、最亮，原来的那声 `thunder_near_1` 前面）。
- `_apply_flash`：下落时闪电同时提亮标题小镇的 `_root`（同样的青蓝增益 `FLASH_GAIN`）和 `SkyFlash`（`SKY_FLASH_A = 0.22`）。
- `_start_crash`：落到底后黑边滑入 `BARS_SEC = 0.8`，再等 `SHIP_WAIT = 2.0` 秒飞船进场（`SHIP_AT = 2.8`，原来 2.75 且中间夹着三次闪电）。三次闪电只在跳关直接到坠毁（`_descended == false`，如 `--stage=crash`）时保留。`ALIEN_GETUP_AT` 改为相对 `SHIP_AT`。

`scripts/getup_qte.gd`
- 去掉「连续按 Q 站起来 n / 6」文字；改成下方正中一个 Q 键帽（和互动提示「E」同样式：深青底、浅灰绿 1px 边、14 号像素字）。淡入、轻微呼吸；每按一下下压 1px、边框亮一下；起身时淡出。

验证：两个文件用 gdtoolkit 过了语法解析；**还没在 Godot 里实机跑**。待看：下落途中雨的密度和闪光强度是否合适、`--qa_live` 的 `QA_CAMJUMP` 是否仍为 0、键帽位置是否压到下黑边。
