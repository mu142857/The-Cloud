#!/bin/zsh
# 「槐树下」以外的地形全部重出、切块、拼图、检查。先跑过 全出.sh。
cd "$(dirname "$0")" || exit 1
PY="/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python"; F=$(mktemp -d)
r() { "$PY" -B "$@" || { echo "没跑成：$*"; touch $F/x; } }
( r 剖面.py 坡 & r 剖面.py 西 & r 背崖.py 坡 & ( r 剖面.py 中; r 剖面.py 坑 ) & ( r 背崖.py 沟; r 背崖.py 坑 ) & ( r 镇物.py 西 架 墩 瓜 坡物 两头 前; r 小件二.py ) & wait )
[ -e $F/x ] && exit 1; "$PY" -B 切.py || exit 1; "$PY" -B 拼镇.py & p=$!; "$PY" -B 检查镇.py; c=$?; wait $p || exit 1; exit $c
