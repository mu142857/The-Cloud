#!/bin/zsh
# 全镇脚下重出一遍再切块：剖面四段、下街、河沟和晒场的崖。带参数就只出那几样。
cd "$(dirname "$0")" || exit 1
PY="/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python"; r() { "$PY" -B "$@" 2>&1 | tail -5; }
[ $# -eq 0 ] && set -- 西 坡 坑 中 路 沟崖 坡崖
for a in "$@"; do case $a in 路) r 路.py;; 沟崖) r 背崖.py 沟;; 坡崖) r 背崖.py 坡;; *) r 剖面.py $a;; esac & done; wait; r 切.py
