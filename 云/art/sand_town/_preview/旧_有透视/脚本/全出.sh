#!/bin/zsh
# 两栋一起画（同时跑），再摆景。全出.sh 摆 = 背景不重画
cd "${0:h}"; PY="/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python"
"$PY" 房子脚本/potter.py & a=$!; "$PY" 房子脚本/tiler.py & b=$!; wait $a && wait $b || exit 1
"$PY" 拼景.py $1 & "$PY" 看.py potter & "$PY" 看.py tiler & wait
