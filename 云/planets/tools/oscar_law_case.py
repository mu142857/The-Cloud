"""法务街上跟着走的那位律师手里的皮包，整只一张，跟着手走。
人是作者的 art/city/hood_100.png 第三排（垂着手提包的走法），像素一格不改；这里只画我们的包：law/file.png 那只的小号，
颜色和扣子照它，一格一格重画的，不是缩出来的。比斗篷窄，两边和底下都露得出斗篷。提手挂在作者画的那只手里。手在每一格的哪儿，直接从作者的图里量，包不自己另算位置。
  python -B planets/tools/oscar_law_case.py        # 出 planets/art/oscar/law/file_walk.png，打印要抄进 oscar_law.gd 的手的位置
"""
from pathlib import Path
import sys

import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[2]
LAW = ROOT / "planets/art/oscar/law"
ROW, CW, CH = 2, 72, 100
# 一个字母一种颜色。E T L 提手亮、中、暗，B D 铜扣和它底下的影；a–l 卷宗，m–w 包身，色号都是 file.png 里的
INK = dict(E="d98e58", T="a35635", L="703226", B="e1a85e", D="4a2222", a="fff1c4", b="e4ae6b", c="5b3027", d="987a61", e="3b3441", f="272439", g="f0d59f", h="1b2129", j="fcd592", k="ac6847", l="3e343b",
           m="7d4a35", n="dc9359", o="6f3424", p="a35736", q="763f2c", r="55302a", s="ffda8c", t="e5a860", u="69332b", v="e9ab61", w="bc8256")
CASE = """
.....EEEEEEEEE.....
...EETTTTTTTTTLL...
..ETTLLLLLLLLLTTL..
..ET...........TL..
..ETaaaaaabbbb.TL..
..ETadeedafffcgTL..
..ETahhhhafffcgTL..
..ETadejdafffcgTL..
..ETadeedaccccgTL..
.kETadlldaccccgTLk.
nBBBnnnnnnnnnnnBBBn
nDDDnnnnnnnnnnnDDDn
mppppppppppppppppoo
mmppppprsssrpppppoo
qmmpppprtttrppppooo
qqqqppprtttrpppoooo
oqqquuurtttruuuoooo
ooouuuurrrrruuuuooo
oooooqqqqqqqooooooo
ooooooooooooooooooo
oovwooooooooooovwoo
oowwooooooooooowwoo
ooooooooooooooooooo
""".split()


def hands():
    """作者那只手最高的一格：[(x, y)]，一格 72×100 里的坐标"""
    a = np.array(Image.open(ROOT / "art/city/hood_100.png").convert("RGBA")); out = []
    for f in range(8):
        c = a[ROW * CH:(ROW + 1) * CH, f * CW:(f + 1) * CW, 0]
        y, x = next((y, x) for y in range(46, 52) for x in range(31, 37) if (c[y, x:x + 2] == 130).all() and (c[y + 1, x:x + 2] == 130).all() and (c[y + 2, x - 1:x + 3] == 130).all())
        out.append((x, y))
    return out


def case():
    """提手两头落在包口的两只铜扣上，纸从提手中间冒出来。正中那一列（第 9 列）对着手"""
    o = np.zeros((len(CASE), len(CASE[0]), 4), np.uint8)
    for y, row in enumerate(CASE):
        assert len(row) == len(CASE[0]), (y, row)
        for x, c in enumerate(row):
            if c != ".": o[y, x] = (*bytes.fromhex(INK[c]), 255)
    return o


if __name__ == "__main__":
    Image.fromarray(case()).save(LAW / "file_walk.png"); print(hands())
    sys.path.insert(0, str(ROOT / "tools")); import city_art as ca
    Image.fromarray(ca.person_frame(CH, ca.HOOD_TYPES[ROW], 0.0, stand=True)[0]).save(LAW / "lawyer_stand.png")      # 停下来等她的时候，两只脚都踩着地
