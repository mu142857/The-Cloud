"""石缝鸽子窝的穿孔铜珠，和原先的弹簧、新钱共用 16×16 的格子。"""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT.parents[2] / "AI Oscar"))
from oscarkit.canvas import Canvas

dst = ROOT / "planets/art/newlook/nooks/石缝_铜珠.png"
assert dst.relative_to(ROOT).as_posix() not in json.loads((ROOT / "art/手改清单.json").read_text())["files"]
c = Canvas(16, 16)
# 光从窝顶照进来，左上沿有白点，珠孔下沿反光，底面带一点暖色反射。
palette = dict(k="613122", s="833c25", r="b4572b", c="dd7b39",
               o="ffad54", h="ffe49a", w="ffecb3", b="4b231b")
for y, line in enumerate([
    "...ohhho...",
    "..hwwhhoc..",
    ".hwhoccocr.",
    ".oocskksrc.",
    "coorkbbkrrc",
    "cocrkbbkrrc",
    "ccrrshorssr",
    ".crrsrrssr.",
    ".rrrssssrc.",
    "..rsksrrr..",
    "...rsssr...",
], 4):
    for x, pixel in enumerate(line, 2):
        if pixel != ".":
            c.rect(x, y, x, y, palette[pixel])
c.save(dst)
