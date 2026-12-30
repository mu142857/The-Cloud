"""贴身前面的一层（跟街一样快）：扶手、玻璃栏板、扶梯朝外的那块护板。细、疏、不挡脸。坐标是世界坐标。"""
import math, numpy as np
from .kit import K, rng, M
from .parts import *
from .fx import note
from . import ground as GR
from oscar_mall import layout as L
def fence(c, x0, x1, y, h=15, gap=46, l=5.4):
    """铜栏：一根连着的扶手，下面一根细的，隔一段一根落地的柱"""
    c.rect(x0, y - h, x1, y - h + 3, "copper", l); c.rect(x0, y - h, x1, y - h + 1, "copper", l + 3.4); c.rect(x0, y - h + 2, x1, y - h + 3, "copper", l - 2.4); c.rect(x0, y - h // 2, x1, y - h // 2 + 1, "copper", l - .6)
    n = max(1, round((x1 - x0) / gap))
    for i in range(n + 1): x = round(x0 + (x1 - x0 - 3) * i / n); c.rect(x, y - h, x + 3, y + 1, "copper", l); c.rect(x, y - h, x + 1, y + 1, "copper", l + 3); c.rect(x - 1, y - 2, x + 4, y + 1, "copper", l + .8)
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
def mid():
    """地铁口到金楼这一段"""
    ox, oy = 180, 1020; c = room(2620, 760); X = lambda n: (L.N[n][0] - ox, L.N[n][1] - oy)
    GR.handrail(c, *[v + d for v, d in zip(X("厅东"), (4, 4))], *[v + d for v, d in zip(X("拱廊西"), (-2, 4))], 22, 6, 5)
    GR.handrail(c, *[v + d for v, d in zip(X("上街梯脚"), (2, 3))], *[v + d for v, d in zip(X("上街梯口"), (-2, 3))], 22, 6, 5)
    GR.handrail(c, *[v + d for v, d in zip(X("消防梯脚"), (-3, 3))], *[v + d for v, d in zip(X("消防折"), (2, 3))], 22, 4, 5); GR.handrail(c, *[v + d for v, d in zip(X("消防折"), (2, 3))], *[v + d for v, d in zip(X("外廊西"), (-2, 3))], 22, 5, 5)
    GR.handrail(c, *[v + d for v, d in zip(X("矮顶阶"), (2, 3))], *[v + d for v, d in zip(X("店顶西"), (-2, 3))], 22, 4, 5)
    for s, a, b in ((1, "高台西脚", "高台西"), (-1, "高台东脚", "高台东")): GR.handrail(c, X(a)[0] + s * 4, X(a)[1] + 3, X(b)[0] - s * 2, X(b)[1] + 3, 22, 5, 5.6)
    fence(c, 1090 - ox, 1172 - ox, 1380 - oy + 3); fence(c, 716 - ox, 1234 - ox, 1170 - oy + 2); fence(c, 862 - ox, 934 - ox, 1590 - oy + 3)
    for a, b, y in GR.RAILS: topbar(c, a - ox, b - ox, y - oy)
    lifthead(c, 500 - ox, 1621 - oy, 1674 - oy)
    N = dict(L.N); L.N = {k: (v[0] - ox, v[1] - oy) for k, v in N.items()}
    try: escal(c, "扶梯西脚", "扶梯西口", 0)
    finally: L.N = N
    return c, ox, oy
def shift(f, ox, oy):
    """L.N 里的点换成这张画布的坐标，画完换回来"""
    N = dict(L.N); L.N = {k: (v[0] - ox, v[1] - oy) for k, v in N.items()}
    try: f()
    finally: L.N = N
def east():
    """广场东到会员厅"""
    ox, oy = 2840, 940; c = room(1960, 700); X = lambda n: (L.N[n][0] - ox, L.N[n][1] - oy); h = lambda a, b, d=22, n=5: GR.handrail(c, X(a)[0], X(a)[1] + 3, X(b)[0], X(b)[1] + 3, d, n, 5)
    h("金街梯脚", "金街梯头"); h("会员街西", "金街东"); h("办公廊西", "金廊东", 22, 3); h("卸货东", "卸货梯口", 22, 6); shift(lambda: escal(c, "扶梯东脚", "扶梯东口", 0), ox, oy)
    fence(c, 3300 - ox, 3428 - ox, 1170 - oy + 2); fence(c, 3470 - ox, 4180 - ox, 1170 - oy + 2, 15, 60); [lifthead(c, 4600 - ox, t - oy, b - oy) for t, b in ((1258, 1374), (1072, 1154))]
    return c, ox, oy
def sky():
    """天桥靠我们这边的扶手，跟着桥面起伏；金檐到楼顶、天台那几段梯子的扶手"""
    ox, oy = 1240, 640; c = room(3120, 560); f = lambda x: round(L.bridge_y(x)) - oy
    for x in range(1258, 3606):
        y = f(x) + 3; c.rect(x - ox, y - 15, x - ox + 1, y - 12, "copper", 5.4); c.rect(x - ox, y - 15, x - ox + 1, y - 14, "copper", 9); c.rect(x - ox, y - 13, x - ox + 1, y - 12, "copper", 3); c.rect(x - ox, y - 6, x - ox + 1, y - 5, "copper", 4.8)
    for x in range(1258, 3606, 59): y = f(x) + 3; c.rect(x - ox, y - 15, x - ox + 3, y + 1, "copper", 5.4); c.rect(x - ox, y - 15, x - ox + 1, y + 1, "copper", 8.4)
    for a, b, n in (("金梯脚", "金梯头", 6), ("外梯脚", "楼顶东", 7)): p, q = L.N[a], L.N[b]; GR.handrail(c, p[0] - ox, p[1] + 3 - oy, q[0] - ox, q[1] + 3 - oy, 22, n, 5)
    return c, ox, oy
