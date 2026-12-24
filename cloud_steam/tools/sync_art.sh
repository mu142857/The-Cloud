#!/bin/zsh
# tools/sync_art.sh [snow|canyon|sand]：把 ../云/art 里各区域的图层拷进新工程（美术流水线还在旧工程里跑，那边只读不改）。
# 不写 = 全拷。sand = 陶瓦镇「槐树下」，见 tools/huaishu_art.py。只拷每个区域根目录的 png，不拷 _design / _preview。改完图重跑一次，再跑 tools/gt_headless.sh 100 日志 --import。
# 雪原的 walk.json 原样拷；砂岩星球的 walk.json 由 tools/canyon_walk.py 生成（那边缺两份，还有几处要修）。
cd "$(dirname "$0")/.."
SRC=../云/art
if [[ "${1:-snow}" == snow ]]; then
  for a in snow_spindle snow_quarters snow_solarium snow_stair snow_orefold snow_deepvein snow_fan snow_heat snow_power snow_waste; do
    mkdir -p art/areas/$a
    rsync -a --delete --include='*.png' --include='walk.json' --exclude='*' "$SRC/$a/" "art/areas/$a/"
  done
fi
if [[ "${1:-canyon}" == canyon ]]; then
  for a in canyon canyon_slot canyon_foldshore canyon_windstairs canyon_colorhouse; do
    mkdir -p art/areas/$a
    rsync -a --delete --include='*.png' --exclude='*' "$SRC/$a/" "art/areas/$a/"
  done
  # 章鱼怪和巡逻的人：一行到底的图重新排成多行（有些显卡最宽只认 4096），帧号不变，见 tools/pack_sheets.py
  python3 tools/pack_sheets.py || exit 1
  rsync -a ../云/art/characters/octo/octo_tip.png art/octo/
  rsync -a ../云/scripts/octo_mimic.gd scripts/
  python3 tools/canyon_walk.py
  rsync -a ../云/data/chen_heads.json data/
fi
if [[ "${1:-sand}" == sand ]]; then python3 tools/huaishu_art.py || exit 1; fi
echo synced
