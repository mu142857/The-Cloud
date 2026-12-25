"""老瘪棚里挂着的：铜铃、塞了布的铜铃、锅，还有包里那只小铜铃。python3 -B tools/junk_make.py → art/newlook/junk/*.png、art/items/copper_bell.png。scripts/junk_bell.gd 用。
字母是一档档的颜色，暗到亮。棚里的光从板缝那道亮线来，在铃的左边，所以都是左边亮。"""
from pathlib import Path
from PIL import Image
C = dict(zip("abcdef", [(58, 28, 26), (98, 46, 32), (142, 70, 40), (186, 104, 54), (222, 148, 82), (250, 206, 138)]))      # 铜
C |= dict(zip("uvwx", [(38, 28, 32), (62, 48, 50), (92, 74, 70), (138, 112, 98)]))                                         # 铁
C |= dict(zip("mnop", [(116, 84, 70), (166, 128, 102), (206, 170, 134), (234, 206, 168)]))                                 # 布
BELL = """
....cdb....
...d...b...
...cdcb....
..eedccb...
..fedccb...
..fedccbb..
..fedccbb..
.eedddcbb..
.fedddccbb.
feeeddccbba
dccccbbbbaa
....dc.....
....cb.....
"""
STUFF = BELL.replace("....dc.....\n....cb.....", "..ponnnmm..\n...onnmm...\n....nm.....")
PAN = """
.....wv......
.....xw......
.....wv......
.....xw......
....xwwv.....
..xxwwwvvv...
.xwwvvvvvvvu.
.xwvvvuuvvvu.
xwvvuuuuuvvuu
xwvvuuuuuuvuu
xwvvuuuuuuvuu
xwwvvuuuuvvuu
.xwwvvvvvvvu.
.vwwwvvvvvuu.
..vvwwvvvuu..
....vvuuu....
"""
ICON = """
...db...
..edcb..
..fdcb..
..fdcb..
.fedcbb.
feddccba
.dccbba.
...dc...
"""
def make(rows, to):
    rows = rows.strip("\n").split("\n"); w = max(map(len, rows)); im = Image.new("RGBA", (w, len(rows)))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c != ".": im.putpixel((x, y), (*C[c], 255))
    to.parent.mkdir(parents=True, exist_ok=True); im.save(to); print(to.name, im.size)
R = Path(__file__).resolve().parent.parent / "art"
make(BELL, R / "newlook/junk/铜铃.png"); make(STUFF, R / "newlook/junk/铜铃_塞布.png"); make(PAN, R / "newlook/junk/锅.png"); make(ICON, R / "items/copper_bell.png")

# 他不在的时候（晌午）也看得出这儿有人住：梁上留着空绳头，地上搁着他的坐垫。
# 绳头：挂铃的那个活扣还打着，底下两股散了
END = """
...h...
..hhg..
..h.g..
..h.g..
..hhg..
...hg..
...hg..
..h.gg.
..h..g.
.h...g.
"""
C |= {"g": (132, 98, 72), "h": (178, 140, 102)}
make(END, R / "newlook/junk/空绳头.png")
# 坐垫：四格，他坐着压扁 → 走了自己鼓回来，当中一直有个坐出来的坑。板缝那道光从右肩爬上来，斜着落到左脚边，和地上那道接着
import math
W, H, N = 32, 11, 4
DIM = [(50, 24, 22), (76, 40, 32), (106, 60, 44), (138, 84, 58), (170, 112, 78), (204, 148, 104)]
LIT = [(232, 184, 116), (252, 228, 170)]
sheet = Image.new("RGBA", (W * N, H))
for f in range(N):
    tall = (4.0, 6.4, 8.2, 9.6)[f]; sink = (.3, 1.2, 1.9, 2.4)[f]
    def edge(x): u = (x + .5) / W * 2 - 1; return (1 - abs(u) ** 4.5) ** .5 * tall - sink * math.exp(-((u + .05) * 2.6) ** 2)
    top = {x: H - max(1, round(edge(x))) for x in range(W)}
    for x, y0 in top.items():
        u = (x + .5) / W * 2 - 1
        for y in range(y0, H):
            v = (y - y0) / max(tall, 1); round_ = 4.1 - 4.4 * v - (1.5 * abs(u) ** 3 if u < 0 else .5 * abs(u) ** 3)      # 上边最亮，往下收进暗里
            if y == H - 1: round_ = .2                                   # 压着地的那一线
            patch = 5 <= x + (y - 5) * .3 <= 11 and v > .22 and v < .75
            if patch: round_ -= 1.0
            if abs(x - 17 - (y - y0) * .5) < .6 and .12 < v < .6 and f: round_ -= .9      # 坐出来的褶，从坑里往下散
            sheet.putpixel((f * W + x, y), (*DIM[max(0, min(5, round(round_)))], 255))
    a, b = W - 5, 3                                                    # 光：右肩 → 左脚边
    last = None
    for x in range(a, b - 1, -1):
        q = (a - x) / (a - b); y = max(top[x], round(top[a] + (H - 1 - top[a]) * q ** 1.7))
        for yy in range(min(last, y) if last is not None else y, y + 1): sheet.putpixel((f * W + x, max(yy, top[x])), (*LIT[1 if q < .55 else 0], 255))
        last = y
sheet.save(R / "newlook/junk/坐垫.png"); print("坐垫.png", sheet.size)
