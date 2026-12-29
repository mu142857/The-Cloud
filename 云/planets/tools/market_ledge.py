"""集市近处秤架下的挑台。秤的 206×292 原稿不动，挑台接在 (16,286)，托住三只脚。"""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT.parents[2] / "AI Oscar"))
from oscarkit.canvas import Canvas

dst = ROOT / "planets/art/newlook/秤架挑台.png"
assert dst.relative_to(ROOT).as_posix() not in json.loads((ROOT / "art/手改清单.json").read_text())["files"]
c = Canvas(182, 30)
ink, core, grain, sun, cut, light = "220809", "361510", "50241f", "72442e", "8f5d3c", "cc986e"

# 两端的梁头伸进拱墙，箍带压住斜撑的榫。
for x, d in [(18, 1), (161, -1)]:
    c.rect(x+12*d-6, 10, x+12*d+6, 26, ink)
    c.rect(x+12*d-5, 14, x+12*d+4, 27, core)
    c.rect(x+12*d-5, 23, x+12*d+3, 24, grain)
    c.rect(x+12*d-4, 27, x+12*d+4, 28, ink)
    for i, color in enumerate([ink, core, sun, grain, grain, core, ink]):
        c.line(x-4*d, 10+i, x+10*d, 22+i, color)
    c.rect(x-5, 8, x+5, 17, ink)
    c.rect(x-4, 9, x+3, 15, grain)
    c.rect(x-4, 12, x-3, 15, sun)
    c.rect(x-2, 13, x+2, 14, core)

c.poly([(2, 6), (181, 5), (179, 12), (172, 14), (8, 14), (1, 12)], ink)
for x, end, y in [(0, 37, 5), (38, 75, 6), (76, 120, 5), (121, 143, 6), (144, 179, 5)]:
    c.rect(x, y, end, 11, core)
    c.rect(x, y, end-1, y+1, sun)
    c.line(x, y, x+6, y, cut)
    c.line(x+2, y+2, end-4, y+2, grain)
    c.line(x+7, 10, end-5, 10, grain)
    c.line(end-2, y, end, y+3, ink)
    c.line(x+1, 11, x+8, 11, ink)
for x in (8, 45, 91, 128, 174):
    c.rect(x-2, 5, x+2, 13, ink)
    c.rect(x-1, 5, x+1, 11, "382621")
    c.line(x-1, 5, x+1, 5, sun)
    c.line(x, 9, x+1, 9, cut)
for x in (19, 105, 161):
    c.rect(x-7, 5, x+7, 7, ink)
    for y in (1, 3, 5):
        c.line(x-5, y, x+6, y-1, core)
        c.line(x-4, y+1, x+5, y, sun)
        c.line(x-4, y+1, x-2, y+1, cut)
    c.line(x-1, 1, x+2, 6, grain)
    c.line(x, 1, x+3, 6, cut)
    c.line(x, 1, x+1, 2, light)
c.save(dst)
