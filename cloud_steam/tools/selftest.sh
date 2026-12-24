#!/bin/zsh
# tools/selftest.sh：自测分三十一份跑（headless，不开窗口），打出问题、各自最后一行和用时。日志在 $TMPDIR/cloud_selftest_<名字>.log。
#   snow 雪原（晨）；canyon 砂岩星球用晨走；octo 砂岩星球用章鱼怪走；hide 躲藏、变身、按键、爬梯；patrol 三种巡逻的人和三个居民
#   陶瓦镇「槐树下」四份：walk 每条路、每一跳、任意两处走得通；roof 高处都下得来；room 进出屋、前墙、屋里的看守；prop 每件小东西旁边躲一次
#   陶瓦镇其余的块四份，查的东西一样：walk2 roof2 room2 prop2；seam 块和块的八个接头来回跑、出镇的两头停得住、瓜棚上的瞌叔
#   暗渠四份：qu_walk、qu_walk2（上面、底下各一份）路、梯子、从陶瓦镇按 ↑ 进来绕一圈；qu_prop 躲；qu_misc 高处、进屋、井口的光、木盆
#   绕圈四份（假的小地图，没有就先用 tools/ringmap_make.py 造）：lap、far 近的一圈和远的一圈各绕几圈；scar 接缝上看不看得出、人和东西跟不跟得过来；road 路口按 ↑ 往里走，和梯子、门挨着谁先
#   警察和偷窃六份（前五份在试手场地，tools/yard_make.py 造的）：law_sight 看见；law_chase 追、甩掉、哨声；law_caught 被抓、拿回来、换块；law_ways 三种过法；law_steal 偷一轮；law_town 真的陶瓦镇里那一个警察
#   大地图三份（假的大地图，没有就先用 tools/bigmap_make.py 造）：run 从头跑到尾；turn 折返、东西和人记不记得住；edge 块边上躲、进屋、追、爬
#   另外先用 tools/check_blocks.py 查图的大小和内存
# 最多 JOBS 份同时跑，跑完一份补下一份，慢的排前面。
# 每份限 60 秒。Claude 在后台、作者在前台玩游戏、又开着低电量模式时，macOS 会把这些进程压成后台优先级（ps 里 PRI 4，平时 31），
# 慢好几倍，不是测试卡住：这段时间不算进 60 秒，结果里会写压了几秒。不管怎样满 240 秒都杀掉。
# 和 gt_headless.sh 用同一把锁，整组只占一次。有一条没通过、有脚本报错、或者哪一份到时间没跑完，都返回非 0。
cd "$(dirname "$0")/.."
export JOBS LIMIT HARD
export LOGS=${TMPDIR:-/tmp}
# 自测用的工程：里面大多是指回这里的链接，project.godot 多一行——工作线程只开 2 条。默认十条，物理引擎每一帧都要把它们全叫醒再等回来，
# 没活也白等，占掉三成时间。游戏本身的设置不动
PROJ=$LOGS/cloud_selftest_proj
APP=/Applications/Godot.app/Contents/MacOS/Godot
GODOT=($APP --headless --audio-driver Dummy --path $PROJ)
JOBS=${JOBS:-4}
LIMIT=${LIMIT:-60}      # 秒，只算正常优先级的时间
HARD=${HARD:-240}      # 秒，全算
ALL=(snow hide canyon octo walk2 qu_walk qu_walk2 qu_prop qu_misc lap far scar run walk prop2 seam turn road edge prop patrol room roof2 room2 roof law_ways law_steal law_caught law_chase law_sight law_town)      # 从慢到快
typeset -A ARGS
ARGS=(
  snow   "--selftest --planet=snow"
  canyon "--selftest --planet=canyon --look=chen"
  octo   "--selftest --planet=canyon --look=octo"
  hide   "--hidetest=move --planet=canyon"
  patrol "--hidetest=patrol --planet=canyon"
  walk   "--towntest=walk --planet=sand"
  roof   "--towntest=roof --planet=sand"
  room   "--towntest=room --planet=sand"
  prop   "--towntest=hide --planet=sand"
  walk2  "--towntest=walk --rest --planet=sand"
  roof2  "--towntest=roof --rest --planet=sand"
  room2  "--towntest=room --rest --planet=sand"
  prop2  "--towntest=hide --rest --planet=sand"
  seam   "--towntest=seam --planet=sand"
  qu_walk "--towntest=walk --in=qu --slice=0/2 --planet=sand"
  qu_walk2 "--towntest=walk --in=qu --slice=1/2 --planet=sand"
  qu_prop "--towntest=hide --in=qu --planet=sand"
  qu_misc "--towntest=roof,room,under --in=qu --planet=sand"
  lap    "--ringtest=lap --planet=sand --map=res://test/ringmap/map.json"
  far    "--ringtest=far --planet=sand --map=res://test/ringmap/map.json"
  scar   "--ringtest=seam --planet=sand --map=res://test/ringmap/map.json"
  road   "--ringtest=road --planet=sand --map=res://test/ringmap/map.json"
  run    "--streamtest=run --planet=sand --map=res://test/bigmap/map.json"
  turn   "--streamtest=turn --planet=sand --map=res://test/bigmap/map.json"
  edge   "--streamtest=edge --planet=sand --map=res://test/bigmap/map.json"
  law_town "--lawtest=town --planet=sand"
  law_sight "--lawtest=sight --planet=sand --map=res://data/maps/police_yard.json"
  law_chase "--lawtest=chase --planet=sand --map=res://data/maps/police_yard.json"
  law_caught "--lawtest=caught --planet=sand --map=res://data/maps/police_yard.json"
  law_ways "--lawtest=ways --planet=sand --map=res://data/maps/police_yard.json"
  law_steal "--lawtest=steal --planet=sand --map=res://data/maps/police_yard.json"
)

# 下面两个是脚本自己叫自己用的，别单独跑：不拿锁
if [[ $1 == --one ]]; then
  log="$LOGS/cloud_selftest_$2.log"
  zmodload zsh/datetime
  t=$EPOCHREALTIME
  $GODOT --fixed-fps 60 -- ${=ARGS[$2]} > "$log" 2>&1 & g=$!
  # 每秒看一眼：正常优先级的时间满 60 秒，或者总共满 240 秒，就杀掉
  used=0; slow=0
  while kill -0 $g 2>/dev/null; do
    sleep 1
    pri=$(ps -o pri= -p $g) || break
    if (( pri < 20 )); then (( slow++ )); else (( used++ )); fi
    (( used >= LIMIT || used + slow >= HARD )) && { kill -9 $g; break; }
  done
  wait $g 2>/dev/null
  printf "SECONDS %.0f 秒%s\n" $(( EPOCHREALTIME - t )) "$( (( slow > 2 )) && echo "，其中 $slow 秒被系统压在后台" )" >> "$log"
  exit 0
fi
if [[ $1 == --all ]]; then
  for p in compile $ALL; do rm -f "$LOGS/cloud_selftest_$p.log"; done
  # 假的地图：没有，或者造它的脚本、「槐树下」的数据比它新，就重造（约半分钟，只在这时候）
  made=0
  for m in bigmap ringmap; do
    [[ -f test/$m/map.json && ! tools/${m}_make.py -nt test/$m/map.json && ! art/areas/sand_huaishu/walk.json -nt test/$m/map.json ]] && continue
    python3 tools/${m}_make.py && made=1
  done
  (( made )) && $APP --headless --audio-driver Dummy --path . --import > "$LOGS/cloud_selftest_import.log" 2>&1
  mkdir -p $PROJ
  find $PROJ -maxdepth 1 -type l -delete
  for n in *(D); do [[ $n == (project.godot|scripts|data|scenes) ]] || ln -s "$PWD/$n" "$PROJ/$n"; done
  # 这三个是抄一份：跑到一半有别的对话在改代码，各份测的也还是同一个版本
  for n in scripts data scenes; do rsync -a --delete $n/ $PROJ/$n/; done
  { cat project.godot; print '\n[threading]\n\nworker_pool/max_threads=2' } > $PROJ/project.godot
  # 先看脚本编不编得过，编不过就不往下跑了
  $GODOT --quit-after 3 -- --planet=canyon > "$LOGS/cloud_selftest_compile.log" 2>&1
  cp "$LOGS/cloud_selftest_compile.log" "$OUT/"
  grep -q ERROR "$LOGS/cloud_selftest_compile.log" && exit 1
  print -l $ALL | xargs -P $JOBS -n 1 tools/selftest.sh --one
  cp "$LOGS"/cloud_selftest_*.log "$OUT/"
  exit 0
fi

# 结果趁锁还在手里时抄一份再看：锁一放，别的对话就可能开跑下一套，把日志清掉
export OUT=$(mktemp -d "$LOGS/cloud_selftest_out.XXXXXX")
trap 'rm -rf "$OUT"' EXIT
/usr/bin/lockf -k /tmp/the_cloud_godot.lock tools/selftest.sh --all
ok=0
python3 tools/check_blocks.py || ok=1
grep ERROR "$OUT/cloud_selftest_compile.log" && { echo "脚本有错，没往下跑"; exit 1; }
for p in snow canyon octo hide patrol walk roof room prop walk2 roof2 room2 prop2 seam qu_walk qu_walk2 qu_prop qu_misc lap far scar road run turn edge law_sight law_chase law_caught law_ways law_steal law_town; do
  log="$OUT/cloud_selftest_$p.log"
  grep -E "^FAIL|ERROR|^NOTE|^AREA|^TOUR|^HIDE|^TOWN|^RING|^STREAM|^LAW" "$log" | sed "s/^/[$p] /"
  sec=$(sed -n "s/^SECONDS //p" "$log")
  grep "^SELFTEST" "$log" | sed "s/^/[$p] /; s/$/  ${sec}/" | grep . || echo "[$p] 没跑完（${sec}）"
  grep -q "^SELFTEST PASS" "$log" && ! grep -q "ERROR" "$log" || ok=1
done
[[ $ok == 0 ]] && echo "全部通过" || echo "有问题，看上面"
exit $ok
