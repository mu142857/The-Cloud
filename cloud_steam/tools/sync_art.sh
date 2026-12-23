#!/bin/zsh
# tools/sync_art.sh：把 ../云/art 里冰脉城各区域的图层和 walk.json 拷进新工程（美术流水线还在旧工程里跑）。
# 只拷每个区域根目录的 png 和 walk.json，不拷 _design / _preview。改完图重跑一次即可。
cd "$(dirname "$0")/.."
SRC=../云/art
for a in snow_spindle snow_quarters snow_solarium snow_stair snow_orefold snow_deepvein snow_fan snow_heat snow_power snow_waste; do
  mkdir -p art/areas/$a
  rsync -a --delete --include='*.png' --include='walk.json' --exclude='*' "$SRC/$a/" "art/areas/$a/"
done
echo synced
