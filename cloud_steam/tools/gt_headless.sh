#!/bin/zsh
# tools/gt_headless.sh 秒数 日志文件 -- 参数... ：在锁里只跑 headless 的 Godot，超时直接杀掉。
# 作者在用电脑时不跑（tools/author_gate.zsh），退出码 3，日志里也只有这一句；作者亲口说了「去测试」才在最前面加 --作者说去测试。
# 「--」要原样传给 Godot（它后面的才是 OS.get_cmdline_user_args()），脚本不能吃掉它。
# 要跑别处的工程（抄出来的、临时搭的），前面写 GT_PROJ=那个文件夹。
# 11-05 原来放在临时目录的 gt.sh 随目录没了，挪进项目。只许这样跑（不开窗口、不截图）；
# 要开窗口截图的运行不走这个脚本，留到作者说「去测试」以后再单独做。
me=${0:A}
source ${me:h}/author_gate.zsh
cd ${me:h}/..
if [[ $1 == --in-lock ]]; then      # 自己叫自己，锁已经拿到了
  sec=$2; log=$3; shift 3
  gate_check > "$log" || { print -r -- "$(<$log)"; exit 3; }      # 排队可能排了很久，再看一次
  ARGS=("$@")
  pool_start() { $GODOT_APP --headless --audio-driver Dummy --fixed-fps 60 --path ${GT_PROJ:-.} $ARGS > "$log" 2>&1 & }
  pool_end() { (( $4 )) && echo "GT_TIMEOUT ${sec}s" >> "$log"; return 0; }
  gate_pool 1 $sec $sec godot || { echo "$GATE_WHY，停掉了" >> "$log"; exit 3; }
  exit 0
fi
gate_enter "$@" && shift
gate_check > "$2" || { print -r -- "$(<$2)"; exit 3; }
exec /usr/bin/lockf -k $GATE_LOCK $me --in-lock "$@"
