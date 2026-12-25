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
