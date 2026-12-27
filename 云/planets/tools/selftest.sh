#!/bin/zsh
# tools/selftest.sh：自测分九十一份跑（headless，不开窗口），打出问题、各自最后一行和用时。日志在 $TMPDIR/cloud_selftest_<名字>.log。
#   snow 雪原（晨）；canyon 砂岩星球用晨走；octo 砂岩星球用章鱼怪走；hide 躲藏、变身、按键、爬梯；patrol 三种巡逻的人和三个居民
#   ground 章鱼贴地的新画法（默认不开，这一份加了 --newocto）：触手贴地、影子、停下和落地的晃、环境光、脚边的草
#   陶瓦镇「槐树下」四份：walk 每条路、每一跳、任意两处走得通；roof 高处都下得来；room 进出屋、前墙、屋里的看守；prop 每件小东西旁边躲一次
#   陶瓦镇其余的块五份，查的东西一样：walk2 walk3 roof2 room2 prop2；seam 块和块的八个接头来回跑、出镇的两头停得住、瓜棚上的瞌叔
#   暗渠四份：qu_walk、qu_walk2（上面、底下各一份）路、梯子、从陶瓦镇按 ↑ 进来绕一圈；qu_prop 躲；qu_misc 高处、进屋、井口的光、木盆
#   上下台阶和梯子五份：steps 槐树下；steps2 陶瓦镇其余的块；qu_steps 暗渠；ji_steps0～1 赶集路和集市。每一处上下各来一遍，早按 40、20 像素，晚按 20 像素，只按 ↑ / ↓，走、快走、跳着来
#   赶集路和集市二十五份：ji_walk0～13 按地方从西到东切成十四段，查的和陶瓦镇的 walk 一样；ji_roof、ji_hide、ji_room 高处、躲、进屋；
#     ji_ways 每一屏都能换层、棚顶 / 桥洞 / 河床各从西口走到东口；ji_long 从陶瓦镇一口气跑过来；ji_market 摊子四段开合、路人、最挤处一帧多久
#   场景互动四份（碎瓦坡，docs/场景互动.md）：touch_react 每种碰一次；touch_break 碎了走远再回来；touch_laps 来回四十趟；touch_extra 坡上没摆的几种、警察听见响声
#   光和空气一份 air（docs/光和空气.md）：没有漏挂的、四段推对、来回跑节点不增长
#   背景一份 jing：8 层的位置照式子、盖得满；坡后面几层跨块不断不跳；最前面的剪影按街换；进屋时贴在外墙的东西跟着淡；来回跨块七趟节点数不涨
#   新背景一份 newlook（加了 --newlook）：22 层走到哪都不露底不露边，会动的 28 件，进画面前读好、走远了放掉，来回七趟节点数不涨
#   新地面一份 newground（加了 --newlook）：有新图的都换了、旧影子不叠、光柱是加法、从飞船跑到下街东头不缺图
#   新前景两份（加了 --newlook，front_selftest.gd）：front 会晃、走过带一下、进屋淡掉、不挡门口和落脚点、一帧多久；law_front 警察的眼睛被挡不超过 0.3 秒
#   新房子一份 fang（加了 --newlook，fang_selftest.gd）：图和位置换了、旧墙上的东西不在了、屋顶一路跳得过去、补瓦和屋里小物件上的光
#   新暗渠两份（加了 --newlook）：zha 地面和水换了、换了地方站的人、7 号水闸每一拍（zha_selftest.gd）；zha_under 井口的光、灯、木盆
#   凉沟七份（加了 --newlook）：lg 图、黑道口的镜头、绞盘、木盆、菜筐（lg_selftest.gd）；lg_walk0～2 从西到东切成三段，每条路、每一跳；lg_steps0～1 上下台阶和梯子；lg_room 四间屋
#   房间一份 view：每片地方算在哪一间、镜头不出框、换房镜头慢慢移过去、掉出去回得来；堵着的路打通（站错边、动作、存档、再进来）；每间房的声音叠着淡
#   镜头一份 foot：每片地方脚底在屏幕上多高（开阔地 224，街上和地下 203），走过交界镜头不跳
#   绕圈四份（假的小地图，没有就先用 tools/ringmap_make.py 造）：lap、far 近的一圈和远的一圈各绕几圈；scar 接缝上看不看得出、人和东西跟不跟得过来；road 路口按 ↑ 往里走，和梯子、门挨着谁先
#   警察和偷窃十二份（前五份在试手场地，tools/yard_make.py 造的）：law_sight 看见；law_chase 追、甩掉、哨声；law_caught 被抓、拿回来、换块；law_ways 三种过法；law_steal 偷一轮；law_town 真的陶瓦镇里那一个警察；
#     真的集市六份：law_market 四段警察各在哪；law_rob 三个摊子各偷一次；law_pinch 被抓送到桥头、把东西拿回来；law_jiway0～2 棚顶 / 桥洞 / 河床带着警察走通
#   大地图三份（假的大地图，没有就先用 tools/bigmap_make.py 造）：run 从头跑到尾；turn 折返、东西和人记不记得住；edge 块边上躲、进屋、追、爬
#   另外先用 tools/check_blocks.py 查图的大小和内存
# 整套换成新样子再跑：EXTRA=--newlook tools/selftest.sh touch（EXTRA 里的参数每份都加）。
# 只跑一片：tools/selftest.sh ji 只跑名字以 ji 开头的；qu、law 这些一样。不写就全跑。
# 作者在用电脑时不跑，跑到一半他回来了就停掉，退出码 3（tools/author_gate.zsh 写了为什么）。作者亲口说了「去测试」才在最前面加 --作者说去测试。
# 平时改完只跑碰到的那一两份（写名字的开头）；整套只在作者不在，或者他说了「去测试」时跑。
# 最多 2 份同时跑，跑完一份补下一份，慢的排前面。
# 每份限 60 秒。Claude 在后台、作者在前台玩游戏、又开着低电量模式时，macOS 会把这些进程压成后台优先级（ps 里 PRI 4，平时 31），
# 慢好几倍，不是测试卡住：这段时间不算进 60 秒（10 秒看一次），结果里会写压了几秒。不管怎样满 240 秒都杀掉。
# 和 gt_headless.sh 用同一把锁，整组只占一次。有一条没通过、有脚本报错、或者哪一份到时间没跑完，都返回非 0。
me=${0:A}
source ${me:h}/../../tools/author_gate.zsh
cd ${me:h}/..
[[ $1 == --all ]] || { gate_enter "$@" && shift; }
export JOBS LIMIT HARD
export LOGS=${TMPDIR:-/tmp}
# 自测用的工程：里面大多是指回这里的链接，project.godot 多一行——工作线程只开 2 条。默认十条，物理引擎每一帧都要把它们全叫醒再等回来，
# 没活也白等，占掉三成时间。游戏本身的设置不动
PROJ=$LOGS/cloud_planets_selftest
GODOT=($GODOT_APP --headless --audio-driver Dummy --path $PROJ)
JOBS=${JOBS:-2}; (( JOBS > 2 )) && JOBS=2      # 别再往上加，见 author_gate.zsh
LIMIT=${LIMIT:-60}      # 秒，只算正常优先级的时间
HARD=${HARD:-240}      # 秒，全算
ALL=(touch_react touch_break touch_laps touch_extra ji_steps0 ji_steps1 qu_steps steps2 steps ji_walk0 ji_walk1 ji_walk2 ji_walk3 ji_walk4 ji_walk5 ji_walk6 ji_walk7 ji_walk8 ji_walk9 ji_walk10 ji_walk11 ji_walk12 ji_walk13 ji_roof0 ji_roof1 ji_hide0 snow hide canyon octo walk2 walk3 qu_walk qu_walk2 qu_prop qu_misc lap far scar run walk prop2 seam turn road edge prop patrol room roof2 room2 roof ground air jing newlook newground front fang zha zha_under lg lg_walk0 lg_walk1 lg_walk2 lg_steps0 lg_steps1 lg_room locks view foot ji_hide1 ji_ways0 ji_ways1 ji_ways2 ji_long0 ji_long1 ji_room ji_market law_jiway0 law_jiway1 law_jiway2 law_pinch law_ways law_steal law_caught law_chase law_rob law_sight law_town law_market law_front)      # 从慢到快
ONLY=${ONLY:-}
[[ $1 == [a-z]* ]] && ONLY=$1
export ONLY
ALL=(${(M)ALL:#${ONLY}*})
typeset -A ARGS
ARGS=(
  snow   "--selftest --planet=snow"
  canyon "--selftest --planet=canyon --look=chen"
  octo   "--selftest --planet=canyon --look=octo"
  hide   "--hidetest=move --planet=canyon"
  patrol "--hidetest=patrol --planet=canyon"
  ground "--hidetest=ground --newocto --planet=sand"
  walk   "--towntest=walk --planet=sand"
  roof   "--towntest=roof --planet=sand"
  room   "--towntest=room --planet=sand"
  prop   "--towntest=hide --planet=sand"
  walk2  "--towntest=walk --rest --slice=0/2 --planet=sand"
  walk3  "--towntest=walk --rest --slice=1/2 --planet=sand"
  roof2  "--towntest=roof --rest --planet=sand"
  room2  "--towntest=room --rest --planet=sand"
  prop2  "--towntest=hide --rest --planet=sand"
  seam   "--towntest=seam --planet=sand"
  qu_walk "--towntest=walk --in=qu --slice=0/2 --planet=sand"
  qu_walk2 "--towntest=walk --in=qu --slice=1/2 --planet=sand"
  qu_prop "--towntest=hide --in=qu --planet=sand"
  qu_misc "--towntest=roof,room,under --in=qu --planet=sand"
  ji_walk0 "--towntest=walk --in=ji --slice=0/14 --planet=sand"
  ji_walk1 "--towntest=walk --in=ji --slice=1/14 --planet=sand"
  ji_walk2 "--towntest=walk --in=ji --slice=2/14 --planet=sand"
  ji_walk3 "--towntest=walk --in=ji --slice=3/14 --planet=sand"
  ji_walk4 "--towntest=walk --in=ji --slice=4/14 --planet=sand"
  ji_walk5 "--towntest=walk --in=ji --slice=5/14 --planet=sand"
  ji_walk6 "--towntest=walk --in=ji --slice=6/14 --planet=sand"
  ji_walk7 "--towntest=walk --in=ji --slice=7/14 --planet=sand"
  ji_walk8 "--towntest=walk --in=ji --slice=8/14 --planet=sand"
  ji_walk9 "--towntest=walk --in=ji --slice=9/14 --planet=sand"
  ji_walk10 "--towntest=walk --in=ji --slice=10/14 --planet=sand"
  ji_walk11 "--towntest=walk --in=ji --slice=11/14 --planet=sand"
  ji_walk12 "--towntest=walk --in=ji --slice=12/14 --planet=sand"
  ji_walk13 "--towntest=walk --in=ji --slice=13/14 --planet=sand"
  ji_roof0 "--towntest=roof --in=ji --slice=0/2 --planet=sand"
  ji_hide0 "--towntest=hide --in=ji --slice=0/2 --planet=sand"
  ji_long0 "--towntest=long --in=ji --slice=0/2 --planet=sand"
  ji_roof1 "--towntest=roof --in=ji --slice=1/2 --planet=sand"
  ji_hide1 "--towntest=hide --in=ji --slice=1/2 --planet=sand"
  ji_long1 "--towntest=long --in=ji --slice=1/2 --planet=sand"
  ji_ways0 "--towntest=ways --in=ji --slice=0/3 --planet=sand"
  ji_ways1 "--towntest=ways --in=ji --slice=1/3 --planet=sand"
  ji_ways2 "--towntest=ways --in=ji --slice=2/3 --planet=sand"
  ji_room "--towntest=room --in=ji --planet=sand"
  ji_market "--towntest=market --in=ji --planet=sand"
  steps  "--towntest=steps --planet=sand"
  steps2 "--towntest=steps --rest --planet=sand"
  qu_steps "--towntest=steps --in=qu --planet=sand"
  ji_steps0 "--towntest=steps --in=ji --slice=0/2 --planet=sand"
  ji_steps1 "--towntest=steps --in=ji --slice=1/2 --planet=sand"
  touch_react "--touchtest=react --planet=sand --entry=sand_yaopo/坡顶"
  touch_break "--touchtest=break --planet=sand --entry=sand_yaopo/坡顶"
  touch_laps "--touchtest=laps --planet=sand --entry=sand_yaopo/坡顶"
  touch_extra "--touchtest=extra --planet=sand --entry=sand_yaopo/坡顶"
  air    "--airtest --planet=sand"
  jing   "--towntest=jing --planet=sand"
  newlook "--towntest=newlook --newlook --planet=sand"
  newground "--towntest=newground --newlook --planet=sand"
  front  "--towntest=front --newlook --planet=sand"
  fang   "--towntest=fang --newlook --planet=sand"
  zha    "--towntest=zha --newlook --planet=sand"
  zha_under "--towntest=under --in=qu --newlook --planet=sand"
  law_front "--lawtest=front --newlook --planet=sand"
  lg     "--towntest=lg --newlook --planet=sand"
  lg_walk0 "--towntest=walk --in=gou --slice=0/3 --newlook --planet=sand"
  lg_walk1 "--towntest=walk --in=gou --slice=1/3 --newlook --planet=sand"
  lg_walk2 "--towntest=walk --in=gou --slice=2/3 --newlook --planet=sand"
  lg_steps0 "--towntest=steps --in=gou --slice=0/2 --newlook --planet=sand"
  lg_steps1 "--towntest=steps --in=gou --slice=1/2 --newlook --planet=sand"
  lg_room "--towntest=room --in=gou --newlook --planet=sand"
  locks  "--towntest=locks --newlook --locks --planet=sand"
  view   "--towntest=view --planet=sand"
  foot   "--towntest=foot --planet=sand"
  lap    "--ringtest=lap --planet=sand --map=res://planets/test/ringmap/map.json"
  far    "--ringtest=far --planet=sand --map=res://planets/test/ringmap/map.json"
  scar   "--ringtest=seam --planet=sand --map=res://planets/test/ringmap/map.json"
  road   "--ringtest=road --planet=sand --map=res://planets/test/ringmap/map.json"
  run    "--streamtest=run --planet=sand --map=res://planets/test/bigmap/map.json"
  turn   "--streamtest=turn --planet=sand --map=res://planets/test/bigmap/map.json"
  edge   "--streamtest=edge --planet=sand --map=res://planets/test/bigmap/map.json"
  law_town "--lawtest=town --planet=sand"
  law_market "--lawtest=market --planet=sand"
  law_rob "--lawtest=rob --planet=sand"
  law_pinch "--lawtest=pinch --planet=sand"
  law_jiway0 "--lawtest=jiway0 --planet=sand"
  law_jiway1 "--lawtest=jiway1 --planet=sand"
  law_jiway2 "--lawtest=jiway2 --planet=sand"
  law_sight "--lawtest=sight --planet=sand --map=res://planets/data/maps/police_yard.json"
  law_chase "--lawtest=chase --planet=sand --map=res://planets/data/maps/police_yard.json"
  law_caught "--lawtest=caught --planet=sand --map=res://planets/data/maps/police_yard.json"
  law_ways "--lawtest=ways --planet=sand --map=res://planets/data/maps/police_yard.json"
  law_steal "--lawtest=steal --planet=sand --map=res://planets/data/maps/police_yard.json"
)

# 自己叫自己，锁已经拿到了，别单独跑
if [[ $1 == --all ]]; then
  gate_check || exit 3
  pool_start() {
    local log="$LOGS/cloud_selftest_$1.log"
    case $1 in
      import) $GODOT_APP --headless --audio-driver Dummy --path .. --import > "$log" 2>&1 & ;;
      compile) $GODOT --quit-after 3 -- --planet=canyon > "$log" 2>&1 & ;;
      *) $GODOT --fixed-fps 60 -- ${=ARGS[$1]} ${=EXTRA} > "$log" 2>&1 & ;;
    esac
  }
  pool_end() {
    local more= slow=${3%.*}; (( slow > 2 )) && more="，其中 $slow 秒被系统压在后台"
    printf "SECONDS %.0f 秒%s\n" $2 "$more" >> "$LOGS/cloud_selftest_$1.log"
  }
  for p in import compile $ALL; do rm -f "$LOGS/cloud_selftest_$p.log"; done
  # 假的地图：没有，或者造它的脚本、「槐树下」的数据比它新，就重造（约半分钟，只在这时候）
  made=0
  for m in bigmap ringmap; do
    [[ -f test/$m/map.json && ! tools/${m}_make.py -nt test/$m/map.json && ! art/areas/sand_huaishu/walk.json -nt test/$m/map.json ]] && continue
    python3 -B tools/${m}_make.py && made=1
  done
  (( made )) && { gate_pool 1 240 240 import || exit 3; }
  # 测试副本只装星球模块和共用的导入缓存，不复制主线，也不启用主线的 DevWarp。
  mkdir -p $PROJ/planets
  ln -sfn "$PWD/../.godot" "$PROJ/.godot"
  for n in art audio fonts test; do ln -sfn "$PWD/$n" "$PROJ/planets/$n"; done
  for n in scripts data scenes; do rsync -a --delete "$n/" "$PROJ/planets/$n/"; done
  sed -e '/^DevWarp=/d' -e '/^config\/icon=/d' -e 's|res://scenes/main.tscn|res://planets/scenes/main.tscn|' ../project.godot > "$PROJ/project.godot"
  print -r -- $'\n[threading]\nworker_pool/max_threads=2' >> "$PROJ/project.godot"
  # 先看脚本编不编得过，编不过就不往下跑了
  gate_pool 1 120 240 compile || exit 3
  cp "$LOGS/cloud_selftest_compile.log" "$OUT/"
  [[ "$(<$LOGS/cloud_selftest_compile.log)" == *ERROR* ]] && exit 1
  gate_pool $JOBS $LIMIT $HARD $ALL; back=$?
  cp "$LOGS"/cloud_selftest_*.log "$OUT/"
  exit $back
fi

gate_check || exit 3
(( $#ALL )) || { echo "没有名字以 $ONLY 开头的"; exit 1; }
# 结果趁锁还在手里时抄一份再看：锁一放，别的对话就可能开跑下一套，把日志清掉
export OUT="$LOGS/cloud_selftest_out.$$.$EPOCHSECONDS"
mkdir -p "$OUT"
trap 'rm -rf "$OUT"' EXIT
/usr/bin/lockf -k $GATE_LOCK $me --all; back=$?
ORDER=(touch_react touch_break touch_laps touch_extra air jing newlook newground front fang zha zha_under lg lg_walk0 lg_walk1 lg_walk2 lg_steps0 lg_steps1 lg_room locks view foot steps steps2 qu_steps ji_steps0 ji_steps1 snow canyon octo hide patrol ground walk roof room prop walk2 walk3 roof2 room2 prop2 seam qu_walk qu_walk2 qu_prop qu_misc ji_walk0 ji_walk1 ji_walk2 ji_walk3 ji_walk4 ji_walk5 ji_walk6 ji_walk7 ji_walk8 ji_walk9 ji_walk10 ji_walk11 ji_walk12 ji_walk13 ji_roof0 ji_roof1 ji_hide0 ji_hide1 ji_ways0 ji_ways1 ji_ways2 ji_long0 ji_long1 ji_room ji_market lap far scar road run turn edge law_sight law_chase law_caught law_ways law_steal law_town law_market law_rob law_pinch law_jiway0 law_jiway1 law_jiway2 law_front)
# 整理结果只起一个进程（原来每份十来个 grep、sed）
python3 -B tools/selftest_sum.py $back "$OUT" ${ORDER:*ALL}; ok=$?
(( ok == 3 )) && exit 3
python3 -B tools/check_blocks.py || ok=1
python3 -B tools/ground_make.py --check || ok=1
(( ok )) && echo "有问题，看上面" || echo "全部通过"
exit $ok
