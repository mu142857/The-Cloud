#!/bin/sh
# 第二段 CG 整段出片：分五份同时算，再合成 1440×810 的 mp4。  sh tools/escape_cg/render2.sh 帧目录 输出.mp4 [--lang=zh|en|fr]
cd "$(dirname "$0")/../.." || exit 1
mkdir -p "$1"; rm -f "$1"/[0-9][0-9][0-9][0-9].png
P=""
for r in 0,240 240,500 500,680 680,800 800,1236; do python3 -B tools/escape_cg/cg2.py "$1" --only=$r $3 & P="$P $!"; done
for p in $P; do wait $p || { echo "有一份没算完"; exit 1; }; done
ffmpeg -v error -y -framerate 30 -i "$1/%04d.png" -vf "scale=iw*3:ih*3:flags=neighbor" -c:v libx264 -crf 16 -pix_fmt yuv420p -movflags +faststart "$2"
