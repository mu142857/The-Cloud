"""墙洞的手要的四样：碎陶片、作废通知、一摞瓦、税单；再加盖过章的陶片的大图。python3 -B 四样小东西.py
→ 云/art/items/<名>.png（最大 9 格，手里、包里）、云/art/steal/item_<名>.png（30 格以内，偷东西的界面）。光从左上来，不描边。
纸上不写字，只有几道看不清的横线。item_stamped_shard.png 是在 item_shard.png 上盖一个红印。"""
from pathlib import Path
from PIL import Image, ImageDraw
A = Path(__file__).resolve().parents[2] / "art"
色 = dict(a="d39c7c", b="b57f67", c="a56e5b", d="945d50", e="75433a", w="efe7d6", v="cfc2b0", p="efe4cd", q="d9c9ad", r="b9a68b", t="94826f", R="b2321f", S="8c2419", y="e2c08c", z="c79f6b", x="a27c50",
          A="e58a5c", B="c4623c", C="9c452b", D="74301f", E="4c2018")
h = lambda k: tuple(bytes.fromhex(色[k])) + (255,)
小 = {
    "shard_scrap": """
....ab...
..awvbc..
.abwvcdab
.bbccdawv
abb.eabbd
bccdbwvce
.dde.dde.""",
    "notice": """
ppppppq.
pttttqqq
pqqqqqqR
pttqqRRS
pqqRRSqq
qRRSttqr
RSqqqqrw
qqqqqrww
.rrrrrw.""",
    "tax_bill": """
yyyyyz
yxxxyz
yyyyyz
zzzzzx
yRRRRz
yRyyRz
yRyyRz
yRRRRx
z.zz.x""",
    "roof_tile": """
..AAABB..
.ABBBBBC.
ABEEEEBCD
A.AAAB.CD
.ABBBBBC.
ABEEEEBCD
A.AAAB.CD
.ABBBBBC.
ABEEEEECD""",
}


def 写(名, 图):
    l = 图.strip("\n").split("\n"); im = Image.new("RGBA", (max(map(len, l)), len(l)))
    for y, r in enumerate(l):
        for x, k in enumerate(r):
            if k != ".": im.putpixel((x, y), h(k))
    im.save(A / f"items/{名}.png")


def 存(im, 名): im = im.crop(im.getbbox()); assert max(im.size) <= 30, (名, im.size); im.save(A / f"steal/item_{名}.png")


def 片(d, 点, 白=None):
    """一片碎陶：底下一道厚，朝左上的边亮，白 = 上过釉的那一道"""
    d.polygon([(x + 1, y + 2) for x, y in 点], fill=h("e"), outline=h("e")); d.line([*点, 点[0]], fill=h("e"), width=3)      # 先垫一圈暗的，和后头的分开
    d.polygon([(x, y + 2) for x, y in 点], fill=h("e")); d.polygon([(x, y + 1) for x, y in 点], fill=h("d")); d.polygon(点, fill=h("b"))
    if 白: d.line(白, fill=h("w"), width=2); d.line([(x + 1, y + 1) for x, y in 白], fill=h("v"), width=1)
    n = len(点)
    for i in range(n):
        (x0, y0), (x1, y1) = 点[i], 点[(i + 1) % n]; 外 = (y1 - y0, -(x1 - x0))      # 顺时针走，外法线
        d.line([(x0, y0), (x1, y1)], fill=h("a" if 外[0] + 外[1] < -2 else "c" if 外[0] + 外[1] > 2 else "b"))


def 碎陶():
    im = Image.new("RGBA", (32, 32)); d = ImageDraw.Draw(im)
    片(d, [(11, 5), (19, 2), (23, 8), (17, 12), (10, 11)], [(12, 8), (20, 5)])      # 后头三片
    片(d, [(22, 12), (27, 10), (29, 16), (24, 18)])
    片(d, [(3, 13), (10, 12), (13, 17), (7, 21), (2, 18)])
    片(d, [(14, 15), (21, 13), (25, 19), (19, 24), (12, 21)], [(15, 18), (22, 16)])      # 前头压着的
    片(d, [(25, 22), (28, 20), (29, 24), (26, 25)]); 片(d, [(5, 24), (10, 22), (12, 25), (7, 27)])
    存(im, "shard_scrap")


def 通知():
    im = Image.new("RGBA", (32, 32)); d = ImageDraw.Draw(im)
    d.polygon([(5, 3), (23, 1), (26, 24), (20, 29), (7, 29)], fill=h("q")); d.polygon([(5, 3), (17, 2), (12, 29), (7, 29)], fill=h("p")); d.line([(5, 3), (23, 1)], fill=h("w")); d.line([(5, 3), (7, 28)], fill=h("w")); d.line([(23, 2), (25, 23)], fill=h("r")); d.line([(8, 29), (20, 29)], fill=h("r"))
    for i, (x0, x1) in enumerate(((9, 19), (9, 21), (9, 17), (10, 21), (10, 20), (10, 15))): y = 7 + i * 3 + (i > 0); d.line([(x0, y), (x1, y)], fill=h("t")); im.putpixel((x0 + 3 + i % 4, y), h("q"))
    for k, c in ((0, "R"), (1, "R"), (2, "R"), (3, "S")): d.line([(6, 20 + k), (24, 10 + k)], fill=h(c))      # 作废：一道红杠斜着盖过去，墨没沾匀
    for x, y in ((9, 19), (15, 16), (16, 17), (20, 13)): im.putpixel((x, y), h("q"))
    d.polygon([(26, 24), (20, 29), (19, 23)], fill=h("w")); d.line([(19, 23), (26, 24)], fill=h("r")); d.line([(19, 24), (20, 29)], fill=h("v"))      # 右下角卷起来
    存(im, "notice")


def 税单():
    im = Image.new("RGBA", (32, 32)); d = ImageDraw.Draw(im)
    for y0, y1, k, 亮 in ((1, 9, "y", "p"), (10, 19, "z", "y"), (20, 28, "y", "p")): d.rectangle([7, y0, 24, y1], fill=h(k)); d.line([(7, y0), (24, y0)], fill=h(亮)); d.line([(24, y0), (24, y1)], fill=h("x"))      # 折过三折
    d.line([(7, 1), (7, 28)], fill=h("p")); d.rectangle([10, 4, 21, 5], fill=h("x")); d.line([(10, 8), (17, 8)], fill=h("x"))
    for y, x1 in ((12, 21), (14, 19), (16, 21)): d.line([(10, y), (x1, y)], fill=h("x"))
    d.rectangle([12, 18, 20, 26], fill=h("p"), outline=h("R")); d.line([(13, 26), (20, 26)], fill=h("S")); d.line([(20, 19), (20, 26)], fill=h("S"))      # 等着盖章的空格子
    for x in range(8, 25, 3): im.putpixel((x, 28), (0, 0, 0, 0))                  # 从本子上撕下来的那排孔
    存(im, "tax_bill")


def 瓦():
    im = Image.new("RGBA", (32, 32)); q = im.load()
    for i in range(4):                                                        # 四片筒瓦扣在一起，从最底下那片往上摞
        cx, 底, R, 厚 = 15 + (0, 1, 0, -1)[i], 29 - i * 5, 13, 3
        for x in range(32):
            u = (x + .5 - cx - .5) / R
            if abs(u) > 1: continue
            顶 = round(底 - 11 * (1 - u * u) ** .5)
            for y in range(顶, 底 + 1):
                k = y - 顶
                if k < 厚: c = "A" if k == 0 and u < .35 else "B" if u < .1 or k == 0 and u < .75 else "C" if u < .7 else "D"
                elif k == 厚: c = "D"
                elif i == 0 and k < 厚 + 5: c = "E"
                else: continue
                q[x, y] = h(c)
    for x, y in ((6, 9), (7, 9), (20, 18), (21, 18), (9, 23)):                 # 掉过一点皮
        if q[x, y][3]: q[x, y] = h("a")
    存(im, "roof_tile")


def 盖章():
    im = Image.open(A / "steal/item_shard.png").convert("RGBA"); q = im.load(); 印 = ["RRRRRR", "R.RR.R", "RRRRRR", "R.RR.S", "RRSSSS"]
    for y, l in enumerate(印):
        for x, k in enumerate(l):
            X, Y = 章[0] + x, 章[1] + y
            if k != "." and q[X, Y][3]: q[X, Y] = h(k)
    im.save(A / "steal/item_stamped_shard.png")


def 已缴():      # 盖好章的税单：空框里盖上红印，印盖歪了一点，出了框
    im = Image.open(A / "items/tax_bill.png").convert("RGBA"); q = im.load()
    for x, y, k in ((2, 6, "R"), (3, 6, "R"), (2, 7, "R"), (3, 7, "S"), (4, 8, "S"), (3, 8, "S")): q[x, y] = h(k)
    im.save(A / "items/tax_paid.png")
    im = Image.open(A / "steal/item_tax_bill.png").convert("RGBA"); q = im.load(); X, Y = 6, 17
    for y, l in enumerate((".RRRRRRR.", "RRRRRRRRR", "RR.....RR", "RRRRRRRRR", "RRR...RRR", "RRRRRRRRS", "RR.....SS", "RRRRRRRSS", ".RSSSSSS.")):
        for x, k in enumerate(l):
            if k != "." and X + x < im.width: q[X + x, Y + y] = h(k)
            elif 0 < y < 8: q[X + x, Y + y] = h("p")
    im.save(A / "steal/item_tax_paid.png")


章 = (13, 18)
if __name__ == "__main__":
    for n, g in 小.items(): 写(n, g)
    碎陶(); 通知(); 税单(); 瓦(); 盖章(); 已缴()
