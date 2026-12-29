"""窑坡烟囱的双胆火照。上半是旧铜管和两孔陶龛，下两排是火照里透出来的剪影。"""
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT.parents[2] / "AI Oscar"))
from oscarkit.canvas import Canvas

dst = ROOT / "planets/art/newlook/lid/双胆火照.png"
assert dst.relative_to(ROOT).as_posix() not in json.loads((ROOT / "art/手改清单.json").read_text())["files"]
c = Canvas(96, 208)
ink, core, clay, copper, rose, gold, pale = "280d0c", "421d15", "652c1a", "8e4826", "b56b38", "dc9954", "fedb8b"
black = "230e11"

# 图的 (24, 44) 就是矮烟囱中心、高度 0。回气管埋进大烟囱砖圈，最下面一截接门洞。
def tube(x, y0, y1):
    for i, color in enumerate([ink, rose, copper, clay, core, ink]):
        c.line(x-3+i, y0, x-3+i, y1, color)
    for y in range(y0+7, y1-2, 17):
        c.rect(x-4, y, x+3, y+3, ink)
        c.rect(x-3, y, x+2, y+1, clay)
        c.line(x-3, y, x, y, rose)
        c.put(x-2, y, gold)
        c.line(x-2, y+5, x-2, min(y1, y+9), copper)


tube(24, 112, 158)
tube(70, 3, 111)
for i, color in enumerate([ink, gold, copper, clay, core, ink]):
    c.line(39, 107+i, 70, 107+i, color)
for x in (61,):
    c.rect(x, 106, x+3, 113, ink)
    c.rect(x, 107, x+2, 110, clay)
    c.line(x,107,x+2,107,rose)
    c.put(x,108,gold)
for x,y in ((70,109), (24,153), (70,6)):
    for r,col in [(6,ink), (5,copper), (4,core), (2,ink)]:
        c.ellipse(x,y,r,r,col)
    c.line(x-3,y-4,x,y-4,gold)
    c.put(x-4,y-2,rose)
    c.put(x+1,y+2,clay)

# 砖砌的两个火眼，底有托木和两只三角撑。
base = c
c = Canvas(48, 148)
for x, d in ((5,1),(36,1)):
    for i,k in enumerate([clay,core,ink]):
        c.line(x,118+i,x+10*d,129+i,k)
for x in (14,34):
    for w,col in ((11,ink),(10,copper),(9,clay),(8,core),(7,black)):
        c.ellipse(x,101,w,w,col)
        c.rect(x-w,101,x+w-1,117,col)
    c.rect(x-7,99,x+6,115,black)
    c.rect(x-8,103,x-8,114,ink)
    for i in (-1,1):
        c.line(x+9*i,98,x+7*i,99,core)
        c.line(x+6*i,94,x+5*i,96,core)
    c.rect(x-2,90,x+1,94,core)
    c.rect(x-2,90,x,92,rose)
    c.line(x-7,94,x-4,92,rose)
    c.line(x-10,98,x-9,96,gold)
    c.line(x-10,101,x-10,108,copper)
    c.put(x-10,102,gold)
c.rect(0,115,47,119,ink)
c.rect(1,115,45,117,clay)
c.line(1,115,44,115,rose)
for x in [3,23,41]:
    c.rect(x,114,x+2,119,core)
    c.line(x,114,x+1,114,gold)
    c.put(x+1,117,rose)

base.a[:148,14:62][c.mask] = c.a[c.mask]
c = base

# 每格16×18。余火、罐腹烧红、火满、最亮、空胆进风。第二排是戴帽子的影子缩进罐里。
jar = [
    "................",
    "....aaaaaaaa....",
    "....bccccccd....",
    ".....cddddb.....",
    ".....cddddb.....",
    "....bcdddddb....",
    "...bacddddddb...",
    "..bacddddddddb..",
    "..bacddddddddb..",
    "..bcdddddddddb..",
    "..bcdddddddddb..",
    "...bcdddddddb...",
    "...bcdddddddb...",
    "....bcdddddb....",
    ".....cddddb.....",
    ".....bbbbbb.....",
    "................",
]
for n,pal in enumerate(((gold, copper, clay, core), (pale, rose, copper, clay),
                         ("fff0aa","ffbc50","f4802c","c34516"),
                         ("fffbd5","ffe081","ffb748","fa8124"),
                         (rose,clay,core,black))):
    for y,row in enumerate(jar):
        for i,a in enumerate(row):
            if a != ".":
                c.put(16*n+i,166+y,pal["abcd".index(a)])
    if n in (2,3):
        c.line(16*n+5,176,16*n+10,176,pal[1])
        c.line(16*n+6,177,16*n+10,177,pal[2])
        c.put(16*n+5,175,pal[0])

# 铁片小戏。帽檐下露两只亮眼，伸出的脚往中间卷，帽檐变成罐口。
for n in range(5):
    x,y = 8+16*n,184
    c.ellipse(x,y+9,8,9,clay)
    c.ellipse(x,y+9,7,8,"f38b2b")
    c.ellipse(x,y+9,6,7,"ffb841")
    if n == 4:
        for j,row in enumerate(jar):
            for i,ch in enumerate(row):
                if ch != ".": c.put(x+i-8,y+j,ink if ch!="a" else core)
        continue
    for direction in (-1,1):
        for k in range(2):
            ex=x+direction*(6-n-k*2)
            c.line(x+direction*(1+k),y+11,ex,y+15-n//2,ink)
            c.put(ex-direction,y+15-n//2,ink)
            c.put(ex+direction,y+14-n//2,ink)
    c.ellipse(x,y+10,3+n,3+n,ink)
    cy=y+6+n
    c.ellipse(x,cy+2,4,4,ink)
    c.rect(x-3,cy-4,x+2,cy-2,black)
    c.line(x-6,cy-1,x+5,cy-1,black)
    c.line(x-3,cy-2,x+2,cy-2,"842521")
    c.line(x-4,cy,x+3,cy,black)
    if n < 3:
        c.put(x-2,cy+1,pale)
        c.put(x+1,cy+1,pale)
c.save(dst)
