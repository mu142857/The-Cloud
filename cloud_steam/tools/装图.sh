#!/bin/zsh
# tools/装图.sh [区 …]：把 云/ 里画好的图装进游戏。几个人的图落在同几张 main.png、lower.png 上，后跑的会盖掉先跑的，所以只跑这一条，别单跑里头哪一步。
#   区 = 集市 暗渠 陶瓦镇 屋里：踩上去会动的零件（云/art/sand_town/踩上去会动/<区>/），写了的才拷；不写就只更新已经装过的。
# 跑完要导入、编译。中间哪一步没跑成就停，后面的不跑。一次只许一个人跑。
cd "${0:A:h}/.." || exit 1
lock=${TMPDIR:-/tmp}/cloud_装图.lock
mkdir "$lock" 2>/dev/null || { echo "有人在装图（$lock）"; exit 1 }
trap 'rmdir "$lock"' EXIT
out=${TMPDIR:-/tmp}/cloud_装图_一步.log
to=art/newlook/踩上去会动
r() { local t=$SECONDS; echo "== $*"; "$@" > $out 2>&1; local c=$?; tail -${last:-3} $out; (( c )) && { echo "没跑成（$c）：$*"; tail -30 $out; exit 1 }; echo "   $((SECONDS - t)) 秒"; }
src() { [[ -e tools/先不换/$1 ]] && echo tools/先不换/$1 || echo ../云/art/sand_town/$1 }      # 还没审过的，用 tools/先不换/ 里那版（和 moved.py 的 held() 一样）
for q in 集市 暗渠 陶瓦镇 屋里; do
  [[ -e $to/$q/件.json || " $* " == *" $q "* ]] || continue
  mkdir -p $to/$q && cp $(src 踩上去会动/$q/图.png) $(src 踩上去会动/$q/件.json) $to/$q/ && echo "零件：$q" || exit 1
done
mkdir -p art/newlook/lamps; for f in 件.json 灯身.png 火苗.png 灶火.png 光.png 光_贴地.png 圆灯.png; do cp $(src 街影/屋里的灯/$f) art/newlook/lamps/ || exit 1; done      # 屋里的灯（scripts/morning.gd）
# 茶馆的圆灯：新屋里墙上那只往东挪了 18 格，灯的数还没跟上。等 云/ 里的 件.json 改了，这句自己就不起作用，可以删（sand-build 12-25）
python3 -c 'import json; p = "art/newlook/lamps/件.json"; d = json.load(open(p)); o = {("圆灯", 9087, 547), ("光", 9076, 536)}; h = [q for q in d if (q["图"], *q["在"]) in o]; [q["在"].__setitem__(0, q["在"][0] + 18) for q in h if len(h) == 2]; json.dump(d, open(p, "w"), ensure_ascii=False, indent=1)' || exit 1
r python3 -B tools/newlook_art.py            # 地面、房子、小物件（会先找拆掉梯子的那张：jishi_art.py、moved.py）
r python3 -B ../云/tools/sand_town/门/装门.py 装      # 门洞、井口、窖口，贴在地面和前墙上
r python3 -B tools/jing_make.py              # 跨块的图、棚架。要在装门后头：傍晚地上的光照贴好井口的地面算，板车照拆集市.py 收了车辕的那张
r python3 -B tools/locks_make.py             # 堵着的九处，从最新的底图上剪
r python3 -B tools/ground_make.py            # 脚踩在哪一行
last=6 r python3 -B tools/check_blocks.py    # 每一屏多少 MB
last=9 r python3 -B tools/moved.py             # 原图又改过、拆过梯子的那张没跟上的，念出来
echo "装好了，还要导入、编译"
