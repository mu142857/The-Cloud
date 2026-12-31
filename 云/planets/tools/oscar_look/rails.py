"""贴身前面的一层（跟街一样快）：扶手、玻璃栏板、扶梯朝外的那块护板。细、疏、不挡脸。坐标是世界坐标。"""
import math, numpy as np
from .kit import K, rng, M
from .parts import *
from .fx import note
from . import ground as GR, bridge, mason as MA
from oscar_mall import layout as L
def fence(c, x0, x1, y, h=15, gap=46, l=5.4, first=1):
    """铜栏：一根连着的扶手，下面一根细的，隔一段一根落地的柱"""
    c.rect(x0, y - h, x1, y - h + 3, "copper", l); c.rect(x0, y - h, x1, y - h + 1, "copper", l + 3.4); c.rect(x0, y - h + 2, x1, y - h + 3, "copper", l - 2.4); c.rect(x0, y - h // 2, x1, y - h // 2 + 1, "copper", l - .6)
    n = max(1, round((x1 - x0) / gap))
    for i in range(1 - first, n + 1): x = round(x0 + (x1 - x0 - 3) * i / n); c.rect(x, y - h, x + 3, y + 1, "copper", l); c.rect(x, y - h, x + 1, y + 1, "copper", l + 3); c.rect(x - 1, y - 2, x + 4, y + 1, "copper", l + .8)
def escal(c, a, b, top):
    """扶梯近的这块护板：磨光石的斜身子、铜边、玻璃栏板上几道斜光、深色扶手。梯级归 life 画，在它后面"""
    (x0, y0), (x1, y1) = L.N[a], L.N[b]; s = 1 if x1 > x0 else -1; f = lambda x: y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    q = c.area([(x0 - s * 16, y0 + 1), (x0, y0 - 1), (x1, y1 - 1), (x1 + s * 16, y1), (x1 + s * 16, y1 + 12), (x1, y1 + 19), (x0 + s * 22, y0 + 6), (x0 - s * 16, y0 + 6)]); c.put(q, "stone", 4.2); u = (xx - x0) * s + (yy - y0) * .3; c.shade(q & (u % 88 < 20), 1.2); c.shade(q & ((u - 24) % 88 < 4), .9); c.shade(q & (u % 44 < 1), -1.6)
    c.shade(q & ~np.roll(q, -1, 0), -1.6)
    for d, m, l in ((0, "gold", 7.8), (1, "gold", 5), (3, "amber", 9.4), (4, "stone", 3)): c.line([(x0 - s * 16, y0 + d), (x0, y0 - 1 + d), (x1, y1 - 1 + d), (x1 + s * 16, y1 + d)], m, l)
    c.line([(x0 + s * 22, y0 + 6), (x1, y1 + 19), (x1 + s * 16, y1 + 12)], "copper", 6.6, 2)
    n = 6
    for i in range(n + 1): x = round(x0 + (x1 - x0) * i / n); c.rect(x, f(x) - 17, x + 2, f(x), "copper", 5); c.rect(x, f(x) - 17, x + 1, f(x), "copper", 8)
    for i in range(n):                                                    # 玻璃：只画斜光，别处透过去
        x = x0 + (x1 - x0) * (i + .3) / n
        for o, w in ((0, 3), (6, 1)): c.line([(x + s * o, f(x + s * o) - 3), (x + s * (o + 7), f(x + s * (o + 7)) - 14)], "glass", 6.4, w)
    for d, l in ((-18, 1.8), (-17, 1.2), (-19, 5)): c.line([(x0 - s * 18, y0 + d + 4), (x0 - s * 10, y0 + d + 1), (x0, y0 + d), (x1, y1 + d), (x1 + s * 10, y1 + d + 1), (x1 + s * 18, y1 + d + 4)], "cloth", l, 2 if d == -17 else 1)
    for X, Y, e in ((x0, y0, -s), (x1, y1, s)): c.line([(X + e * 18, Y - 14), (X + e * 20, Y - 9), (X + e * 18, Y - 3)], "cloth", 2.4, 2); c.rect(min(X, X + e * 18), Y - 3, max(X, X + e * 18), Y + 1, "copper", 5.4)
def lifthead(c, x, t, b):
    """电梯门头：半圆的楼层盘，指针归 life 画（这里先停在底层）；底下一排竖格栅。轿厢从它后面过"""
    c.rect(x - 27, t, x + 28, b, "copper", 2.4); c.rect(x - 27, b - 4, x + 28, b, "copper", 5.6); c.rect(x - 27, b - 4, x + 28, b - 3, "copper", 9); y = b - 7; R = 22
    for q in range(x - 25, x + 27, 4): c.rect(q, t, q + 1, b - 4, "copper", 4.4)
    a = c.disc(x + .5, y, R, R) & (yy < y); c.put(a, "gold", 5.4 - (xx - x) / R * 1.4); a = c.disc(x + .5, y, R - 2, R - 2) & (yy < y); c.put(a, "gold", 2.4); a = c.disc(x + .5, y, R - 3, R - 3) & (yy < y); c.put(a, "amber", 7.4 - np.floor((y - yy) / 7) * .7); c.rect(x - R, y, x + R + 1, y + 2, "gold", 7.6)
    for k in range(5): u = math.pi * (.1 + .2 * k); c.line([(x + math.cos(u) * 14, y - 1 - math.sin(u) * 14), (x + math.cos(u) * 18, y - 1 - math.sin(u) * 18)], "wood", 1.4, 1)
    note("needle", x, y - 1); c.oval(x + .5, y - 1, 2.6, 2.6, "gold", 9)
def topbar(c, x0, x1, y, h=19, post=43):
    """上层敞廊的铜栏杆：人站在它后头"""
    for x in range(int(x0) + 2, int(x1), post): c.rect(x, y - h, x + 2, y, "copper", 4.6); c.rect(x, y - h, x + 1, y, "copper", 7.6)
    c.rect(x0, y - h, x1, y - h + 3, "copper", 5.4); c.rect(x0, y - h, x1, y - h + 1, "copper", 9); c.rect(x0, y - h + 2, x1, y - h + 3, "copper", 2.6); c.rect(x0, y - 7, x1, y - 6, "copper", 5)
def landrail(c, x0, x1, y, h=19):
    """歇脚台前沿的扶手：左头一根望柱，扶手和下面那根细杆平着接到折角的大柱上，高低、粗细和梯子的扶手一样"""
    for d, t, l in ((0, 1, 9.2), (1, 1, 6.6), (2, 1, 5), (3, 1, 2.8), (h // 2 + 1, 1, 7), (h // 2 + 2, 1, 3.4)): c.rect(x0, y - h + d, x1, y - h + d + t, "copper", l)
    x = x0; c.rect(x - 3, y - 20, x + 4, y, "copper", 5.2); c.rect(x - 3, y - 20, x - 2, y, "copper", 8.6); c.rect(x + 2, y - 20, x + 4, y, "copper", 3.2); c.rect(x - 5, y - 5, x + 6, y, "copper", 5.4); c.rect(x - 5, y - 5, x + 6, y - 4, "copper", 8.4); c.rect(x + 3, y - 4, x + 6, y, "copper", 3.4); c.rect(x - 4, y - 22, x + 5, y - 19, "copper", 6); c.rect(x - 4, y - 22, x + 5, y - 21, "copper", 9); MA.newel(c, x1, y, 30)      # 望柱矮一截、不顶灯球：人站住的时候不挡脸
def mid():
    """地铁口到金楼这一段"""
    ox, oy = 180, 980; c = room(2620, 800); X = lambda n: (L.N[n][0] - ox, L.N[n][1] - oy)
    for a, b, n in (("厅东", "拱廊西", 18), ("上街梯脚", "上街梯口", 21), ("消防梯脚", "消防折", 10), ("消防折", "外廊西", 12), ("矮顶阶", "店顶西", 9)): GR.handrail(c, *X(a), *X(b), n, 18 if b == "消防折" else 14)
    landrail(c, 217 - ox, L.N["消防折"][0] - 3 - ox, 1510 - oy)
    MA.rail(c, *X("高台西脚"), *X("高台西"), 15)
    fence(c, 1090 - ox, 1156 - ox, 1380 - oy + 3); fence(c, 716 - ox, 1164 - ox, 1170 - oy + 2, first=0); fence(c, 812 - ox, 866 - ox, 1590 - oy + 3)
    for a, b, y in GR.RAILS: topbar(c, a - ox + (12 if a == 700 else 0), b - ox, y - oy)
    lifthead(c, 500 - ox, 1621 - oy, 1674 - oy)
    N = dict(L.N); L.N = {k: (v[0] - ox, v[1] - oy) for k, v in N.items()}
    try: MA.escalator(c, L.N["扶梯西脚"], L.N["扶梯西口"])
    finally: L.N = N
    return c, ox, oy
def shift(f, ox, oy):
    """L.N 里的点换成这张画布的坐标，画完换回来"""
    N = dict(L.N); L.N = {k: (v[0] - ox, v[1] - oy) for k, v in N.items()}
    try: f()
    finally: L.N = N
def east():
    """广场东到会员厅"""
    ox, oy = 2760, 940; c = room(2040, 700); X = lambda n: (L.N[n][0] - ox, L.N[n][1] - oy); h = lambda a, b, n: GR.handrail(c, *X(a), *X(b), n)
    MA.rail(c, *X("高台东脚"), *X("高台东"), 15); MA.rail(c, *X("金街梯脚"), *X("金街梯头"), 16); h("会员街西", "金街东", 11); h("办公廊西", "金廊东", 7); h("卸货东", "卸货梯口", 15); MA.escalator(c, X("扶梯东脚"), X("扶梯东口"))
    fence(c, 3330 - ox, 3428 - ox, 1170 - oy + 2); fence(c, 3470 - ox, 4180 - ox, 1170 - oy + 2, 15, 60); [lifthead(c, 4600 - ox, t - oy, b - oy) for t, b in ((1258, 1374), (1072, 1154))]; GR.railend(c, 3764 - ox, L.N["金檐东"][1] - oy + 3)
    return c, ox, oy
def tops():
    """望台、花房顶的西头：外头就是天。和金檐东头同一方石墩，画在人前面，人走到头被它拦下，身子不出楼板"""
    ox, oy = 900, 740; c = room(120, 230); [GR.railend(c, L.N[k][0] - 19 - ox, L.N[k][1] - oy + 3) for k in ("望台西", "宿舍顶西")]; return c, ox, oy
def sky():
    """天桥靠我们这边的扶手，跟着桥面起伏；金檐到楼顶、天台那几段梯子的扶手"""
    c, ox, oy = bridge.rail()
    MA.rail(c, *[L.N["金梯脚"][i] - (ox, oy)[i] for i in (0, 1)], *[L.N["金梯头"][i] - (ox, oy)[i] for i in (0, 1)], 25, every=4)
    p, q = L.N["外梯脚"], L.N["楼顶东"]; GR.handrail(c, p[0] - ox, p[1] - oy, q[0] - ox, q[1] - oy, 26)
    return c, ox, oy
