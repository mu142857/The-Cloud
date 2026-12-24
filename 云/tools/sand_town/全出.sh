#!/bin/zsh
# 「槐树下」九栋 + 车马店、通铺、坯棚 + 窑坡（两条窑、烟囱、窑棚）+ 小物件，再拼图、量一遍
cd "${0:h}"; PY="/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python"
for i in gang mian pi yan piao bank liang tuo shu che pu peng; do "$PY" -B 房子脚本/$i.py & done; wait
"$PY" -B 窑坡/前窑.py & "$PY" -B 窑坡/后窑.py & "$PY" -B 小物件.py & wait
"$PY" -B 窑坡/小件.py && "$PY" -B 街拼.py && "$PY" -B 窑坡/坡拼.py && "$PY" -B 查.py && "$PY" -B 窑坡/查.py
