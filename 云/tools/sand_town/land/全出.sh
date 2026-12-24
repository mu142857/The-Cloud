#!/bin/zsh
# 把「槐树下」的层图和小物件全部重出一遍，再拼图、检查。互不相干的一起跑。
cd "$(dirname "$0")" || exit 1
PY="/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python"
r() { "$PY" -B "$@" || { echo "没跑成：$*"; touch /tmp/land_fail.$$; } }
( ( r 架和树.py 树; r 架和树.py 下 上 前 & r 崖.py 崖 & wait ) & r 崖.py 坡 & r 崖.py 窖 & r 路.py & r 天.py & r 小件.py & wait )      # 崖要读树的影子，所以排在树后面
if [ -e /tmp/land_fail.$$ ]; then rm -f /tmp/land_fail.$$; exit 1; fi
"$PY" -B 崖.py 合 || exit 1
"$PY" -B 拼.py & p=$!; "$PY" -B 检查.py; c=$?; wait $p || exit 1; exit $c
