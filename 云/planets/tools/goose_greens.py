"""鼓楼的鹅。菜根扎在 (7,12)，抖动时手不动。另两格是一片菜叶、缺个口的菜叶。"""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT.parents[2] / "AI Oscar"))
from oscarkit.canvas import Canvas

dst = ROOT / "planets/art/newlook/领鹅菜叶.png"
assert dst.relative_to(ROOT).as_posix() not in json.loads((ROOT / "art/手改清单.json").read_text())["files"]
# 照凉沟「摘下来的菜」向阳面，叶背比包里的 greens 暗两档。
ink = dict(k="35301d", d="475023", s="617130", m="88993c", l="b7c55b",
           y="e7e09e", w="fff4ca", a="da994b", r="903d24")
kit = Canvas(64, 16)


def stamp(x, y, rows):
    for j, row in enumerate(rows):
        for i, hue in enumerate(row):
            if hue != ".":
                kit.rect(x+i, y+j, x+i, y+j, ink[hue])


for i in (0, 1):
    x = 16 * i
    stamp(x+4, i, [
        "..ylm.", ".yllms", "ylmmsd", "lmlsdd", ".slsdk", ".mlsd.", "..msd.", "..ymd.",
    ])
    stamp(x, 3-i, [
        ".ylm...", "yllsm..", "lylmsd.", ".mymss.", ".dsylsd", "..kdlmd", "....ksm",
    ])
    stamp(x+7, 2+i, [
        "....yll.", "..yllmms", ".ylmmlss", ".mmslmdk", ".sslmsd.", "smlsdd..", "dlsdk...",
    ])
    stamp(x+5, 8, [
        "slymd.", ".myls.", ".waar.", ".rrrk.", ".ywm..", ".adk..",
    ])
stamp(33, 4, [
    ".......yylm.", ".....ylllmm.", "...yllmmmlms", "..yllsmylssd",
    ".ymmsylmsdd.", ".sslymmdd...", ".lyssdd.....", "wmk.........",
])
stamp(49, 4, [
    ".....y......", "....ylm.....", "...yllsd....", "..yllms.....",
    ".ymmsylm....", ".sslymsd....", ".lyssd......", "wmk.........",
])
kit.save(dst)
