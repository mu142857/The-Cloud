"""暗渠白鱼。16×12，朝右，中央是脊骨。两帧摆尾、出水、弓背、扎水。"""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT.parents[2] / "AI Oscar"))
from oscarkit.canvas import Canvas

dst = ROOT / "planets/art/newlook/anqu/白鱼.png"
assert dst.relative_to(ROOT).as_posix() not in json.loads((ROOT / "art/手改清单.json").read_text())["files"]
# 洞顶油灯的暖鳞光、腹下冷反光。鱼眼极小，靠两瓣尾巴的剪影认朝向。
palette = dict(w="fff8d4", y="eed6a1", s="c2d8c9", b="83b4aa", d="659890", k="55685e")
frames = [
    (1, 2, [
        ".....bb",
        "y....bsyyww",
        ".yy.bsswwwsw",
        "..ssswssyywkw",
        ".bbbsbbbbsssy",
        ".b...dbbsybb",
        ".......db",
    ]),
    (2, 2, [
        ".....b",
        "....bsyyww",
        ".yybsswwwsw",
        ".bsswssyywkw",
        ".bsbbbbsssy",
        "bbs.dbbsyb",
        "b.....by",
    ]),
    (2, 0, [
        ".........w",
        ".......wwsw",
        ".....yywwkw",
        "...bbsswssy",
        "...bswsssb",
        "....ssybb",
        "...bsbby",
        "...sbd",
        "yb.sb",
        ".bys",
        "...by",
        "....b",
    ]),
    (1, 1, [
        ".....bb",
        ".....bsyyww",
        "....bswwwwsw",
        "...bswssyyskw",
        "...ssbbbbsssy",
        "y.bsbd..bybb",
        ".yyb....d",
        "b.bs",
        "....b",
    ]),
    (2, 0, [
        "...by",
        "y.bs",
        ".ysb",
        "...ys",
        "...bssy.b",
        "....swwyb",
        "...ybbsswy",
        ".....bbswwy",
        "......bssws",
        ".......bskw",
        "........bsw",
        ".........s",
    ]),
]
c = Canvas(16 * len(frames), 12)
for n, (dx, dy, rows) in enumerate(frames):
    for y, row in enumerate(rows, dy):
        for x, pixel in enumerate(row, dx):
            assert x < 16 and y < 12
            if pixel != ".":
                i = 16 * n + x
                c.rect(i, y, i, y, palette[pixel])
c.save(dst)
