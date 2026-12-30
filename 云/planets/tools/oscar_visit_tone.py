"""探监区 · 换颜色的两版定调图（2026-12-30）。作者选了乙；游戏用的图层由 oscar_visit_brick.py 写，它借这里的色阶和零件。

    "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" -B planets/tools/oscar_visit_tone.py

作者：「能不能有一点差异化，就是颜色和法务部和商业区不同？比如暗红色什么的？」
商业城的红在天上，这里的红在墙上：旧的、发棕的暗红。窗外是灰白的雾，没有红光，没有金。
甲「半截红墙」：下半截刷暗红油漆，上半截发灰的旧白墙，中间一道分界线。
乙「红砖」：整面旧红砖，砖缝发灰；铁件、门框、电话间是冷灰的铁。
布局、门、柜台、电话、能点的位置和 oscar_station_art.py 的 visit_stage() 一格不差；窗框、栅栏、长椅、铁门直接调它的函数，只换色阶。
写到 docs/奥斯卡探监区/定调/。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "planets/tools"))
import oscar_station_art as art  # noqa: E402
import oscar_station_preview as pv  # noqa: E402
from oscar_look import kit  # noqa: E402  只借 lab / rgb

DOC = ROOT / "docs/奥斯卡探监区/定调"
W, H = 1440, 270
Y, X = np.mgrid[0:H, 0:W]
N = 14


def hexes(s): return np.array([[int(q[i:i + 2], 16) for i in (0, 2, 4)] for q in s.split()], float)


def grade(s, n=N):
    """几个颜色按次序拉成 n 档。"""
    a = kit.lab(hexes(s)); t = np.linspace(0, len(a) - 1, n)
    return np.floor(kit.rgb(np.stack([np.interp(t, range(len(a)), a[:, i]) for i in range(3)], 1)) + .5)


RAMP = {
    "plaster": grade("1a1b1c 282929 393937 4c4b47 615e57 767167 8d8678 a69d8c c0b7a4"),      # 旧白墙：发灰、发黄
    "paint": grade("170d0d 251413 361b19 48231f 5a2d28 693934 794841 8c5d53 a47a6b"),        # 暗红油漆：偏棕
    "brick": grade("170f0f 281816 3a221f 4c2b27 5d3631 6c443d 7d554c 916d61 a9897b"),
    "mortar": grade("191a1b 292a2a 3a3a39 4c4b48 605d58 76716a 8f8980 aaa398"),
}
IRON = [tuple(int(v) for v in c) for c in grade("0d1012 171b1f 22292d 30393d 414b50 556164 6e7b79 8f9b97 b6bfb8 d9ddd2", 20)]      # 冷灰的铁、水泥
WARM = [tuple(int(v) for v in c) for c in grade("14100f 241b17 372a21 4d3b2c 675039 846848 a5855c c7a677 e2c596", 20)]            # 被窗口的暖灯照到的铁
LAMP = [(52, 37, 27), (72, 51, 34), (102, 72, 46), (140, 102, 60), (174, 136, 84), (216, 176, 116), (246, 208, 148)]            # 登记窗口里面
COLD = hexes("e4ebe6 b7c6c3")


class Patched:
    """借 oscar_station_art 的画法，只换它的色阶；画完换回去。"""
    def __enter__(s):
        s.keep = art.K, art.KW, art.A, art.RAMPS, art.WHERE
        art.K, art.KW, art.A = IRON, WARM, LAMP; art.RAMPS = [IRON, WARM, LAMP]
        art.WHERE = {tuple(c): (r, i) for r in art.RAMPS for i, c in enumerate(r)}

    def __exit__(s, *a): art.K, art.KW, art.A, art.RAMPS, art.WHERE = s.keep


# ---------------------------------------------------------------- 墙

class Wall:
    """整面墙，每格记材料和第几档（小数，最后取整）。"""
    def __init__(s):
        s.m = np.full((H, W), "plaster", object); s.l = np.zeros((H, W)); s.g = np.random.default_rng(77)

    def rgb(s):
        o = np.zeros((H, W, 3)); l = np.clip(np.floor(s.l + .5), 0, N - 1).astype(int)
        for n, r in RAMP.items():
            k = s.m == n; o[k] = r[l[k]]
        return o

    def blob(s, cx, cy, rx, ry, n=9, rough=.3):
        """一块不规则的多边形：补过的漆、潮气、磨损。"""
        t = np.sort(s.g.uniform(0, 2 * np.pi, n)); q = s.g.uniform(1 - rough, 1 + rough, n)
        return poly([(cx + np.cos(a) * rx * k, cy + np.sin(a) * ry * k) for a, k in zip(t, q)])

    def streak(s, x, y, n, w, d, m=None):
        """水痕：从高处往下淌，越往下越细，边是活的，不断开。"""
        c, half = float(x), w / 2
        for i in range(n):
            if i % 5 == 0: c += s.g.uniform(-.5, .5)
            h = half * (1 - (i / n) ** 2 * .85); a, b = int(round(c - h)), max(int(round(c - h)) + 1, int(round(c + h)))
            if y + i < H:
                k = np.zeros((H, W), bool); k[y + i, max(0, a):b] = True
                if m: k &= s.m == m
                s.l[k] += d


def noise(g, cell):
    """0 到 1 的慢噪声，格子之间直线过渡。"""
    a = g.random((H // cell + 3, W // cell + 3)); y, x = Y / cell, X / cell; i, j = y.astype(int), x.astype(int); u, v = y - i, x - j
    return (a[i, j] * (1 - v) + a[i, j + 1] * v) * (1 - u) + (a[i + 1, j] * (1 - v) + a[i + 1, j + 1] * v) * u


_n = [noise(np.random.default_rng(40 + c), c) for c in (3, 6, 12)]
RAGGED = _n[0] * .3 + _n[1] * .4 + _n[2] * .3


def chip(cx, cy, a, b, p=2., rough=1.7):
    """掉皮、抹灰的一块：边是碎的，有大有小的缺口，旁边带几粒碎屑。p 大就方一点。"""
    return np.abs((X - cx) / a) ** p + np.abs((Y - cy) / b) ** p + (RAGGED - .5) * rough * 2 < .8


def poly(p): return art.ca._poly_mask(H, W, [(round(x), round(y)) for x, y in p])
def box(x, y, w, h): return (X >= x) & (X < x + w) & (Y >= y) & (Y < y + h)


def rag(g, amp, w):
    """一条不直的边：隔一段拐一下，中间是斜的，不是方台阶。"""
    k = np.arange(-w, W + 2 * w, w); k = k + g.integers(-w // 3, w // 3 + 1, len(k)); return np.round(np.interp(np.arange(W), k, g.uniform(-amp, amp, len(k))))


def daylight(w):
    """墙上的明暗：屋顶底下沉，腰上最亮，墩子两边收进去；窗和灯旁边亮一点。都是折边的大块，不是渐变。"""
    g = np.random.default_rng(5); d = np.zeros((H, W))
    for y, v in ((22, -1.1), (32, -.9), (46, -.7), (60, -.5)): d += v * (Y < y + rag(g, 2.5, 46)[None])
    for y, v in ((176, -.5), (192, -.6)): d += v * (Y > y + rag(g, 2, 40)[None])
    for x in (400, 634, 662, 944, 966, 1354, 1374):                   # 墩子边上
        for n, v in ((16, -.6), (7, -.6)): d += v * (np.abs(X - x) < n + (np.interp(Y, [0, 40, 80, 120, 160, 200, 270], [2, 0, 3, 1, 3, 0, 0])).astype(int))
    for cx, cy, r, v in ((517, 118, 130, .7), (517, 118, 112, .6), (826, 110, 150, .7), (826, 110, 134, .5), (1290, 118, 84, .8), (1290, 118, 70, .7), (1160, 100, 90, .3)):
        a = np.linspace(0, 2 * np.pi, 12)[:-1]; q = g.uniform(.9, 1.08, 11)
        d += v * poly([(cx + np.cos(t) * r * k, cy + np.sin(t) * r * .62 * k) for t, k in zip(a, q)])
    for x in (420, 676, 930, 1010, 1180, 1330):                       # 高处斜着落下来的几道天光
        b = int(g.integers(16, 40)); d += .55 * poly([(x + 60, 12), (x + 60 + b, 12), (x + b - 28, 208), (x - 28, 208)])
    w.l += d


def half_red():
    """甲：上半截旧白墙，下半截暗红油漆，中间一道刷得不太直的深色线。"""
    w = Wall(); g = w.g; LINE = 126
    w.l[:] = 5.7
    for _ in range(90):                                               # 旧白墙：一片片补过的灰
        x, y = g.uniform(380, W), g.uniform(14, 124); w.l[w.blob(x, y, g.uniform(14, 52), g.uniform(7, 24))] += g.choice((-.6, -.45, .45, .5))
    edge = LINE + rag(g, .8, 26)[None]
    red = Y >= edge
    w.m[red] = "paint"; w.l[red] = 5.6
    for _ in range(70):
        x, y = g.uniform(380, W), g.uniform(132, 205); w.l[red & w.blob(x, y, g.uniform(16, 54), g.uniform(6, 20))] += g.choice((-.6, -.45, .5, .5))
    for x, y, a, b, v in ((404, 140, 26, 40, 1), (668, 136, 24, 34, 1.1), (706, 172, 58, 24, -.9), (952, 146, 16, 40, 1), (1000, 164, 44, 30, .9), (1146, 168, 38, 28, -1), (1262, 166, 52, 30, .8)):      # 后来补的漆：一块块方的，颜色对不上
        k = poly([(x, y + 1), (x + a, y - 1), (x + a + 1, y + b), (x - 1, y + b + 1)]) & red; w.l[k] += v; w.l[k & (X == x + a - 1)] -= .7
    daylight(w)
    # 漆面是油亮的：斜着的几条反光
    for x in range(384, W, 74):
        a = x + int(g.integers(-14, 14)); n = int(g.integers(5, 12)); w.l[poly([(a + 34, 128), (a + 34 + n, 128), (a + n, 204), (a, 204)]) & red] += .9
    # 分界线
    k = (Y >= edge - 2) & (Y < edge); w.m[k] = "paint"; w.l[k] = np.clip(w.l[k] - 5.2, 1.4, 4); k = (Y >= edge - 3) & (Y < edge - 2); w.l[k] += 1.1
    k = (Y >= edge) & (Y < edge + 1); w.l[k] += 1.4
    for x in g.integers(384, W, 16): w.streak(int(x), int(LINE), int(g.integers(5, 15)), 2, -1.3, "paint")      # 刷线时淌下来的几道
    # 墙头上的潮气、裂缝
    for x in g.integers(392, W, 46): w.streak(int(x), 14, int(g.integers(22, 96)), int(g.integers(2, 7)), -.8, "plaster")
    for x, y, pts in ((640, 60, 0), (690, 30, 1), (404, 34, 1), (952, 60, 0), (1361, 40, 1)): crack(w, x, y, 46, pts)
    # 掉了皮的地方：旧白墙掉到底下的水泥，红漆掉到底下的白灰
    for x, y, a, b in ((410, 92, 5, 7), (682, 78, 9, 7), (697, 104, 5, 5), (626, 40, 8, 6), (955, 98, 4, 8), (560, 34, 12, 4), (1362, 88, 5, 9)): peel(w, x, y, a, b, "mortar", -1.6)
    for x, y, a, b in ((676, 188, 8, 5), (407, 186, 5, 6), (628, 176, 4, 6), (957, 186, 5, 8), (760, 200, 14, 3), (930, 192, 8, 5), (1363, 180, 5, 7), (1030, 196, 9, 4), (1200, 192, 7, 5), (1090, 172, 5, 4)): peel(w, x, y, a, b, "plaster", -.6)
    # 椅背、膝盖、行李蹭出来的印子：齐腰一条，磨薄了，露一点底色
    for a, b, y in ((664, 702, 164), (400, 414, 170), (620, 634, 168), (982, 1082, 178), (1112, 1212, 180), (1242, 1342, 179), (712, 940, 186)):
        for _ in range((b - a) // 7):
            x, n = int(g.integers(a, b - 4)), int(g.integers(4, 20)); yy = y + int(g.integers(-5, 6))
            k = poly([(x, yy + 1), (x + n * .3, yy - 1), (x + n, yy), (x + n * .8, yy + 2)]) & (X < b); w.l[k & red] += g.choice((1.2, 1.9, -1.1))
    return w


def crack(w, x, y, n, way):
    """裂缝：一条连着的细线，拐几个弯，亮边在下。"""
    g = w.g; dx = 1 if way else -1; cx = x
    for i in range(n):
        w.l[min(H - 1, y + i), cx] -= 2
        if g.random() < .34: cx += dx; w.l[min(H - 1, y + i), cx] -= 2
        if g.random() < .08: dx = -dx


def peel(w, x, y, a, b, under, d):
    """掉皮：上沿的漆翘着、压一道影子，下沿露出漆的厚度，接一点光。"""
    k = chip(x, y, a, b); base = w.l[y, x]
    if under == "plaster": k &= w.m == "paint"
    near = chip(x, y, a * 1.5, b * 1.5) & ~k & (w.m != under); w.l[near] += .5
    w.m[k] = under; w.l[k] = base + d + (RAGGED[k] - .5) * 1.6
    up = k & ~np.roll(k, 1, 0); w.l[up] -= 1.3; lo = ~k & np.roll(k, 1, 0); w.l[lo] += .8


def bricks():
    """乙：旧红砖，一皮皮错缝。砖缝是灰的、和砖差不多亮，靠颜色分开，不画成深色网格；有的地方砖缝被灰糊平了。"""
    w = Wall(); g = w.g; bw, bh = 12, 5
    j = (Y - 12) // bh; off = np.where(j % 2, 6, 0); i = (X + off) // bw; inx, iny = (X + off) % bw, (Y - 12) % bh
    r = np.random.default_rng(3); R = r.random((60, W // bw + 3)); R2 = r.random((60, W // bw + 3))
    v = R[np.clip(j, 0, 59), i]; v2 = R2[np.clip(j, 0, 59), i]
    w.m[:] = "brick"; w.l[:] = 5.7 + np.select([v < .13, v < .3, v > .93, v > .74], [-1.7, -.8, 1.7, .8], 0)
    field = np.zeros((H, W))
    for _ in range(120): field[w.blob(g.uniform(380, W), g.uniform(12, 208), g.uniform(14, 54), g.uniform(8, 26))] += g.choice((-1, 1))
    w.l += np.clip(field, -1, 1) * .45
    seam = (inx == bw - 1) | (iny == bh - 1); full = field >= 0
    k = seam & (full | (v2 < .25)); w.m[k] = "mortar"; w.l[k] = 4.75 + .3 * np.clip(field[k], -1, 1)
    k = seam & ~(full | (v2 < .25)); w.l[k] = 5.7 + .45 * np.clip(field[k], -1, 1) - .5
    k = ~seam & (iny == 0) & (v2 > .72); w.l[k] += .9                 # 有的砖往外凸一点：上沿接光
    k = ~seam & (iny == bh - 2) & (v2 > .72); w.l[k] -= .8
    k = ~seam & (v2 < .05); w.l[k] -= 1.2                             # 崩了角的
    # 窗上头、高窗底下立着砌的一皮砖
    for x0, x1, y in ((410, 624, 70), (700, 952, 18)):
        k = box(x0, y, x1 - x0, 8); e = (X - x0) % 6; t = r.random(400)[(X - x0) // 6 % 400]
        w.m[k] = "brick"; w.l[k] = (6.4 + np.select([t < .25, t > .75], [-.9, .9], 0))[k]; q = k & ((e == 5) | (Y == y + 7)); w.m[q] = "mortar"; w.l[q] = 4.7
    # 补过的砖：新一点，齐；还有一块直接抹了水泥
    for x, y, a, b in ((672, 12 + 5 * 11, 2, 7), (402, 12 + 5 * 25, 1, 8), (560, 12 + 5 * 3, 5, 5), (952, 12 + 5 * 20, 1, 9), (736, 12 + 5 * 32, 5, 5), (1010, 12 + 5 * 31, 4, 6), (1270, 12 + 5 * 32, 4, 5)):
        k = (i >= (x + 6) // bw) & (i < (x + 6) // bw + a + (j % 2)) & (Y >= y) & (Y < y + b * bh)
        w.l[k & ~seam] = 6.6 + (v[k & ~seam] - .5) * .8; w.m[k & seam] = "mortar"; w.l[k & seam] = 5.5
    for x, y, a, b in ((690, 118, 9, 13), (1022, 186, 12, 9), (1188, 176, 13, 8), (476, 33, 18, 7), (1330, 190, 9, 8)):
        k = chip(x, y, a, b, 4, 1.1); w.m[k] = "mortar"; w.l[k] = 4.9 + (RAGGED[k] - .5) * 2.4
        e = k & ~np.roll(k, 1, 0); w.l[e] += 1; e = k & ~np.roll(k, -1, 0); w.l[e] -= 1.2
    daylight(w)
    for x in g.integers(392, W, 40): w.streak(int(x), 14, int(g.integers(30, 130)), int(g.integers(3, 9)), -.9)
    for x in g.integers(392, W, 26):                                  # 返碱：低处泛出来的白，沿着砖缝爬
        y = int(g.integers(182, 202)); k = w.blob(int(x), y, g.uniform(7, 20), g.uniform(3, 8)); w.m[k & seam] = "mortar"; w.l[k & seam] += 1.6; w.l[k & ~seam] += .6
    for x, y in ((404, 60), (694, 44), (956, 70), (1362, 60)): crack(w, x, y, 34, x % 2)
    return w


# ---------------------------------------------------------------- 站厅

def lay(p, w, k):
    """把墙铺进画布的 k 那些格。"""
    p.a[k, :3] = w[k]; p.a[k, 3] = 255; p.fix[k] = False


def soft(rgb, k, f):
    """灯和影子落在已经定了颜色的墙上：整块乘一下。"""
    rgb[k] = np.clip(rgb[k] * f, 0, 255)


def pier(p, wall, x, w, foot=208):
    """墩子：和墙同一种料，正面三块面，左边接光、右边进影子，看得出往前凸。"""
    f = wall.copy(); k = box(x, 12, w, foot - 12); n = w // 5
    if foot > 208: f[208:foot] = f[196:196 + foot - 208]
    for a, b, v in ((0, 2, 1.5), (2, 2 + n, 1.24), (2 + n, w - w // 3, 1.08), (w - w // 3, w - 2, .78), (w - 2, w, .5)): soft(f, box(x + a, 12, b - a, foot - 12), v)
    lay(p, f, k)
    p.r(x - 3, 12, w + 6, 5, IRON[5]); p.r(x - 3, 12, w + 6, 1, IRON[3]); p.r(x - 3, 16, w + 6, 1, IRON[9]); p.r(x - 2, 17, w + 4, 1, IRON[2])
    p.r(x - 2, foot - 14, w + 4, 14, IRON[4]); p.r(x - 2, foot - 14, w + 4, 1, IRON[8]); p.r(x - 2, foot - 13, 3, 13, IRON[6]); p.r(x + w - 5, foot - 13, 7, 13, IRON[3]); p.r(x - 2, foot - 2, w + 4, 2, IRON[2])


def slabs(p):
    """路沿里那条石板：一块一块深浅不一，零星磕了角。原来的画法每块上有两排短横，提亮以后像虚线，这里不要。"""
    g = np.random.default_rng(14); lv = g.choice((-1, 0, 0, 0, 1), W // 24 + 3)
    for y in range(210, art.FLOOR):
        for x in range(W):
            q = x + (y - 208) // 3; p.r(x, y, 1, 1, IRON[4] if q % 24 == 0 else IRON[7 - (y - 210) * 3 // (art.FLOOR - 210) + lv[q // 24]])
    for _ in range(26): x, y = int(g.integers(4, W - 8)), int(g.integers(211, 216)); p.r(x, y, int(g.integers(2, 6)), 1, IRON[5]); p.r(x + 1, y + 1, 2, 1, IRON[8])


def bouquet(p):
    """纸花，横搁在长椅上，位置不变。红墙前面：花头底下垫着摊开的浅色包装纸，花提亮成褪色的粉白。"""
    q = {"a": (138, 78, 78), "b": (198, 130, 122), "c": (228, 188, 172)}
    pap = hexes("4f4a42 756d5e 968c78 b3a88f").astype(int)
    p.poly([(828, 166), (848, 162), (866, 167), (888, 174), (888, 178), (828, 178)], pap[1])
    p.poly([(828, 166), (848, 162), (853, 170), (846, 178), (828, 178)], pap[0]); p.poly([(848, 162), (866, 167), (888, 174), (864, 173), (851, 171)], pap[3])
    p.poly([(853, 172), (866, 173), (888, 176), (888, 178), (852, 178)], pap[1]); p.poly([(853, 171), (866, 173), (884, 175), (856, 174)], pap[2])
    p.r(868, 168, 2, 10, q["a"]); p.r(868, 168, 1, 9, q["b"]); p.r(870, 178, 5, 1, q["a"])
    for y in (175, 177): p.r(888, y, 5, 1, (96, 112, 88))
    for x, y in ((842, 164), (839, 176), (831, 172), (848, 171)): p.r(x, y, 5, 2, (66, 84, 66)); p.r(x + 1, y, 3, 1, (106, 126, 96))
    for i, (x, y) in enumerate(((835, 173), (843, 173), (829, 168), (844, 165), (836, 166))):
        for j, row in enumerate(art.FLOWER[i % 2]):
            for k, ch in enumerate(row):
                if ch != ".": p.r(x + k, y + j, 1, 1, q[ch])


def booth(p, wall, i, rng, foot=None):
    """电话间：两片冷灰铁板隔出来，后墙就是外头那面红墙。尺寸和位置照 oscar_station_art.booth()。"""
    K = IRON; x = 966 + i * 130; c = x + 65; on = i == 2; f = wall.copy()
    k = box(x + 9, 58, 112, 150); soft(f, k, 1.06 if on else .88); soft(f, box(x + 9, 58, 112, 5), .5); soft(f, box(x + 9, 63, 112, 4), .75); soft(f, box(x + 9, 58, 5, 150), .62); soft(f, box(x + 9, 158, 112, 6), .6)
    if on:
        soft(f, poly([(c - 34, 84), (c + 34, 84), (c + 54, 150), (c - 54, 150)]), 1.14); soft(f, poly([(c - 40, 160), (c + 40, 160), (c + 48, 208), (c - 48, 208)]), 1.1)
    lay(p, f, k)
    if foot: foot(p, x + 9, 112)
    for a, e in ((x, 1), (x + 121, 0)):                                # 隔板：厚铁板，正面三道面，上中下三排铆钉
        p.r(a, 52, 9, 156, K[7]); p.r(a, 52, 1, 156, K[12]); p.r(a + 1, 52, 2, 156, K[9]); p.r(a + 6, 52, 2, 156, K[5]); p.r(a + 8, 60, 1, 148, K[2])
        for y in (72, 140, 192): p.r(a + 3, y, 2, 2, K[11]); p.r(a + 3, y + 2, 2, 1, K[3])
        for n, y in ((9, 96), (6, 166)): p.r(a + 4 - e, y, 2, n, K[4]); p.r(a + 4 - e, y + n, 1, 4, K[5])      # 掉漆
        p.r(a, 198, 9, 10, K[4]); p.r(a, 198, 9, 1, K[8])
    p.r(x, 50, 130, 8, K[6]); p.r(x, 50, 130, 1, K[13]); p.r(x, 51, 130, 1, K[9]); p.r(x, 57, 130, 1, K[2])
    d = (232, 236, 226) if on else K[14]
    p.r(c - 12, 62, 26, 17, K[5]); p.r(c - 12, 62, 26, 1, K[10]); p.r(c - 12, 78, 26, 1, K[2])      # 号码牌：一块搪瓷
    art.glyph(p, art.NUM["0"], c - 7, 66, d); art.glyph(p, art.NUM["123"[i]], c + 1, 66, d)
    p.r(c + 28, 60, 10, 7, K[4]); p.r(c + 28, 60, 10, 1, K[9]); p.r(c + 29, 62, 5, 4, K[1])
    p.r(c - 34, 80, 68, 3, K[4]); p.r(c - 34, 80, 68, 1, K[9])
    p.r(c - 30, 83, 60, 1, COLD[0].astype(int) if on else K[11], on); p.r(c - 29, 84, 58, 1, COLD[1].astype(int) if on else K[7], on)
    # 玻璃：对面是一样的隔间、一样的凳子，没有人
    gx, gw = c - 24, 74; b = 5 if on else 1
    p.r(gx - 3, 88, gw + 6, 62, K[7]); p.r(gx - 3, 88, gw + 6, 1, K[13]); p.r(gx - 3, 89, 1, 61, K[10]); p.r(gx + gw + 2, 89, 1, 61, K[3])
    p.r(gx, 91, gw, 57, K[4 + b]); p.r(gx, 91, gw, 2, K[2])
    p.r(gx + 7, 95, gw - 14, 40, K[5 + b]); p.r(gx + 7, 95, 1, 40, K[7 + b]); p.r(gx + gw - 8, 95, 1, 40, K[3 + b])
    p.r(gx + 12, 99, gw - 24, 17, K[11 + b]); p.r(gx + 12, 99, gw - 24, 5, K[9 + b]); p.r(gx + 12, 112, gw - 24, 4, K[10 + b])
    for u in range(gx + 21, gx + gw - 14, 10): p.r(u, 99, 2, 17, K[5 + b])
    p.r(gx + 11, 116, gw - 22, 2, K[7 + b]); p.r(gx, 135, gw, 1, K[7 + b]); p.r(gx, 136, gw, 12, K[4 + b])
    p.r(gx + 28, 128, 20, 3, K[7 + b]); p.r(gx + 28, 128, 20, 1, K[10 + b]); p.r(gx + 37, 131, 2, 14, K[6 + b]); p.r(gx + 32, 145, 12, 1, K[7 + b])
    m = p.box(gx, 93, gw, 55)
    for a, n in ((58, 13), (76, 5)): p.shade(m & p.pm([(gx + a, 91), (gx + a + n, 91), (gx + a + n - 40, 148), (gx + a - 40, 148)]), 1)      # 玻璃上斜着的反光：整片抬一档
    # 台板
    p.r(x + 11, 150, 108, 5, K[8 + 4 * on]); p.r(x + 11, 150, 108, 1, COLD[1].astype(int) if on else K[14]); p.r(x + 11, 154, 108, 1, K[4]); p.r(x + 11, 155, 108, 3, K[1])
    for u in (x + 22, x + 104):                                       # 两个托架：上头顶着台板，往下收窄，底下一块铁片钉在墙上
        for k in range(15): w = 5 - k // 4; p.r(u - w // 2 + 1, 155 + k, w, 1, K[6]); p.r(u - w // 2 + 1, 155 + k, 1, 1, K[10])
        p.r(u - 1, 168, 5, 5, K[5]); p.r(u - 1, 168, 5, 1, K[9]); p.r(u - 1, 173, 5, 1, K[1]); p.r(u + 1, 170, 1, 1, K[2])
    # 话机
    q = c - 53
    p.shade(p.box(q + 3, 99, 21, 39), 0); p.r(q + 2, 98, 22, 40, K[1])
    p.r(q, 96, 22, 40, K[7 + 2 * on]); p.r(q, 96, 22, 1, K[13 + 3 * on]); p.r(q, 97, 1, 39, K[11 + 3 * on]); p.r(q + 21, 97, 1, 39, K[3]); p.r(q, 135, 22, 1, K[3])
    p.r(q + 11, 100, 8, 5, K[2]); p.r(q + 12, 101, 6, 2, K[11])
    for a in range(3):
        for e in range(4): p.r(q + 11 + a * 3, 109 + e * 4, 2, 2, K[12]); p.r(q + 11 + a * 3, 111 + e * 4, 2, 1, K[3])
    h = (212, 222, 216) if on else K[14]; e = K[14 if on else 9]
    p.r(q + 1, 98, 9, 34, K[3]); p.r(q + 3, 102, 4, 26, h); p.r(q + 6, 102, 1, 26, e); p.r(q + 7, 103, 1, 24, K[2])
    for y in (98, 125): p.r(q, y + 1, 9, 5, h); p.r(q + 1, y, 7, 7, h); p.r(q + 7, y + 1, 2, 5, e); p.r(q + 1, y + 6, 7, 1, e)
    p.r(q + 1, 98, 7, 1, COLD[0].astype(int) if on else K[17])
    for k in range(17):
        t = k / 16; p.r(round(q + 4 + 13 * t), round(131 + 4 * 11 * t * (1 - t)), 2, 2, K[14 if on else 10])
    p.r(q + 16, 128, 2, 6, K[8])
    # 凳子
    p.r(c - 14, 181, 30, 4, K[9 + 2 * on]); p.r(c - 14, 181, 30, 1, K[15 + 3 * on]); p.r(c - 12, 185, 26, 2, K[2])
    p.r(c - 1, 187, 5, 20, K[7]); p.r(c - 1, 187, 2, 20, K[12]); p.r(c + 3, 187, 1, 20, K[3]); p.r(c - 8, 205, 18, 3, K[6]); p.r(c - 8, 205, 18, 1, K[11])
    if i == 0:
        for a, e, w, t in ((c + 18, 96, 14, 20), (c + 34, 101, 12, 16)):
            p.r(a, e, w, t, K[12]); p.r(a, e, w, 1, K[14]); p.r(a, e + t - 1, w, 1, K[9])
            for k, n in enumerate((8, 6, 9, 5)):
                if e + 4 + k * 4 < e + t - 2: p.r(a + 2, e + 4 + k * 4, min(n, w - 4), 1, K[7])
        p.poly([(c + 27, 112), (c + 31, 110), (c + 31, 115)], K[15])
    if i == 1:
        hx = c + 30
        for y, n in ((143, 6), (137, 7), (132, 6), (124, 8), (117, 6), (107, 7), (98, 14)): p.r(hx, y, n, 1, K[17 if n == 14 else 14])
        p.r(hx, 95, 1, 4, K[17]); p.r(hx + 13, 95, 1, 4, K[17])


def stage(kind, wall=None, foot=None):
    """后面那一整张：站台、墙、登记窗口、长椅、电话间、铁门。返回 (整张, 盖在站台上的人前面的墩子)。wall、foot：换成别的墙和踢脚。"""
    if wall is None: wall = (half_red if kind == "甲" else bricks)().rgb()
    with Patched():
        K = IRON; p = art.Art(W); rng = np.random.default_rng(21)
        art.track(p, 380, K); art.canopy(p, 0, 380, K)
        lay(p, wall, box(380, 12, W - 380, 196)); p.r(380, 0, W - 380, 12, K[3]); p.r(380, 10, W - 380, 1, K[7]); p.r(380, 11, W - 380, 1, K[1])
        art.walk(p, 0, W, K); slabs(p)
        for y in range(art.FLOOR + 5, H): p.r(0, y, W, 1, K[4 if y < 236 else 3])                    # 近处的水磨石地，倒影另外叠
        for y, xs in ((236, range(-20, W, 96)), (254, range(26, W, 96))):
            p.r(0, y, W, 1, K[2]); p.r(0, y + 1, W, 1, K[5])
            for x in xs: p.r(x, 223 if y == 236 else 238, 1, y - (223 if y == 236 else 238), K[2])
        p.r(380, 201, W - 380, 7, K[5]); p.r(380, 201, W - 380, 1, K[10]); p.r(380, 206, W - 380, 2, K[2])      # 踢脚：铁皮
        if foot: foot(p, 380, W - 380)
        for x, w in ((366, 34), (634, 28), (944, 22), (1354, 20)): pier(p, wall, x, w)
        art.office_window(p, rng)
        art.sign(p, 442, 48, 148, 27, K, (462, 566), top=12)
        art.big_window(p, rng)
        soft(p.a, box(702, 173, 240, 4) & ~p.fix & (p.a[..., 3] > 0), np.array([.6, .6, .6, 1]))
        # 高窗
        p.r(972, 19, 378, 27, K[6]); p.r(972, 19, 378, 1, K[10]); p.cut(976, 22, 370, 20)
        for k in range(1, 9): p.r(976 + k * 41, 22, 3, 20, K[5]); p.r(976 + k * 41, 22, 1, 20, K[11])
        for k, h in enumerate((11, 11, 8, 11, 0, 11, 11, 9, 11)):
            a, b = 976 + k * 41 + (3 if k else 0), (1346 if k == 8 else 976 + (k + 1) * 41)
            if h:
                p.r(a, 42 - h, b - a, h, K[11]); p.r(a, 42 - h, b - a, 1, K[7]); p.r(a, 38, b - a, 4, K[12])
                if k in (1, 5, 6): p.poly([(a + 6, 42), (a + 6 + h, 42 - h), (a + 15 + h, 42 - h), (a + 15, 42)], K[12])
        p.r(972, 42, 378, 4, K[7]); p.r(972, 42, 378, 1, K[13]); p.r(972, 46, 378, 2, K[1])
        for i in range(3): booth(p, wall, i, rng, foot)
        art.far_gate(p, rng)
        for y, h in ((13, 4), (18, 3)): p.r(400, y, 572, h, K[6]); p.r(400, y, 572, 1, K[10]); p.r(400, y + h - 1, 572, 1, K[2])
        p.r(968, 17, 4, 5, K[7]); p.r(968, 17, 1, 5, K[12]); p.r(968, 21, 4, 1, K[2])                      # 细的那根到高窗框这儿收头
        p.r(400, 13, 1040, 4, K[6]); p.r(400, 13, 1040, 1, K[10]); p.r(400, 16, 1040, 1, K[2])
        for x in range(416, 1440, 88): p.r(x, 12, 4, 10 if x < 960 else 6, K[7]); p.r(x, 12, 1, 10 if x < 960 else 6, K[12])
        art.ticket(p); art.bench(p); bouquet(p)
        art.sign(p, 70, 41, 144, 27, K, (88, 194), num="04", tint=K[16])
        p.a[:, 366:400][p.a[:, 366:400, 3] == 0] = tuple(K[4]) + (255,)
        art.lamp(p, 311, 14, 64, K, [tuple(int(v) for v in c) for c in COLD])
        S = lambda pts, d, to=None: p.shade(p.pm(pts), d, to)
        S([(268, 209), (356, 209), (366, 219), (258, 219)], 2); S([(286, 209), (338, 209), (344, 219), (280, 219)], 2)
        S([(430, 208), (606, 208), (622, 219), (414, 219)], 2, WARM); S([(462, 208), (580, 208), (590, 219), (452, 219)], 2)
        for k in range(3): a = 718 + k * 76; S([(a, 209), (a + 64, 209), (a + 58, 219), (a - 6, 219)], 3)
        S([(1244, 208), (1338, 208), (1350, 219), (1232, 219)], 4); S([(1262, 208), (1320, 208), (1328, 219), (1254, 219)], 3)
        n = art.Art(W); art.post(n, 14, K); pier(n, wall, 366, 34, 215)
    return p.a, n.a


# ---------------------------------------------------------------- 窗外：灰白的雾

def outdoors(v):
    """作者的城和监楼先照原样拼好，再整片换到灰白的雾里：只换明暗，不画新东西。"""
    g = v.a @ np.array([.3, .59, .11]); l = np.interp(g, [0, 8, 16, 28, 45, 70, 110, 170, 255], [.19, .245, .315, .395, .47, .555, .63, .72, .86])
    y = np.arange(H)[:, None]; veil = np.interp(y, [0, 30, 70, 110, 140, 175, 270], [.0, .08, .26, .36, .26, .1, 0]); l = l + (.63 - l) * veil      # 楼腰的雾最厚
    l = np.round(l / .024) * .024
    v.a = np.floor(kit.rgb(np.stack([l, np.full_like(l, -.006), np.full_like(l, -.002)], -1)) + .5)


# ---------------------------------------------------------------- 人

DYE = {n: (a.split(), r) for n, a, r in (
    ("walrus", "171b20 2b323b 495460 78838b", "b4bfbf"),      # 旧蓝灰
    ("heron", "1c1c1a 383732 5e5b52 918b7c", "c4c4b7"),       # 发黄的灰白
    ("toad_box", "1a1913 322f26 55503d 837a5b", "dcb980"),    # 旧橄榄
    ("tortoise", "161a19 2a322e 48544b 747f6e", "dcb980"),    # 灰绿
    ("hare", "151920 28323d 45525f 74838d", "bfcaca"),        # 洗旧的蓝
    ("ibex", "1c1916 393329 605747 908470", "bfcaca"),        # 卡其
    ("mice", "171b1b 2a3232 465150 738180", "bfcaca"),      # 灰青
)}


def tint_kiosk(name):
    a = np.asarray(Image.open(ROOT / f"planets/art/oscar/metro/{name}.png").convert("RGBA")).copy(); lum = a[..., :3] @ np.array([.3, .59, .11]) / 255
    a[..., :3] = np.array(IRON)[np.interp(lum, (0, .25, .6, 1), (1, 6, 11, 15)).round().astype(int)]; return a


# ---------------------------------------------------------------- 拼

_st = {}


def raw(fn):
    """oscar_station_art 里原来的画法，拿到图、不写文件。"""
    keep, got = art.Art.save, []
    art.Art.save = lambda p, name: got.append(p.a.copy())
    try: fn()
    finally: art.Art.save = keep
    return got[0]


def lift(a, k, add):
    """剪影不是死黑：雾里的东西整体抬一点。"""
    a[..., :3] = np.clip(a[..., :3] * k + np.array(add), 0, 255); return a


def view(kind, cam, hx=None, left=False, t=2., car=True, front=None, dark=.4):
    """照 oscar_station_preview.visit() 的次序和公式，只换颜色。"""
    if kind not in _st: _st[kind] = stage(kind)
    back, near = _st[kind]; v = pv.View(); D = pv.D; L = pv.load
    v.put(L("art/city/sky.png"), 0, -40)
    for n, r in (("ridge", .06), ("far", .18), ("midfar", .38)): v.tile(L(f"art/city/{n}.png"), cam * r, -40)
    k = round(cam * .5); v.put(raw(art.yard), -k, 0)
    rng = np.random.default_rng(9); y = L(D + "people/yard.png")
    for i in range(18):
        r, q = int(rng.integers(4)), int(rng.integers(8)); v.put(y[r * 11:r * 11 + 11, q * 14:q * 14 + 14][:, ::-1], i * 53 + rng.uniform(-8, 8) - k, 135, (.40, .42, .44))
    for yy in range(92, 166):
        u = (yy - 92) / 73; c = 537 - 90 * u; a, b = (int(np.clip(c + s * (2 + 30 * u) - k, 0, 480)) for s in (-1, 1))
        if b > a: v.a[yy, a:b] += np.array([.78, .86, .9]) * 25
    outdoors(v)
    v.put(lift(raw(art.fence), 1.3, (22, 24, 25)), -round(cam * .74), 0); v.put(back, -cam, 0)
    if car: pv.train(v, -46 - cam)
    ink = (222, 212, 190); pv.text(v, "探监区", 142 - cam, 54, ink); pv.text(v, "探监登记", 516 - cam, 60, ink)
    v.put(L("art/characters/empire_cha/empire_cha.png")[:42, :80][:, ::-1], 495 - cam, 111)
    keep = v.a.copy(); who = lambda n, l, x0=0, d=None: pv.Folk(v, cam, t, l, x0, four=DYE[d or n])
    pv.Folk(v, cam, t, [432], -120, lo=(.05, .06, .065), hi=(.22, .24, .25), rim=(.44, .47, .48)).hurry(780, 212, 1, 42, 20, 960)
    who("walrus", [432], -120).stroll("walrus", 300, 215, 1, 14, 20, 960); who("heron", [432], -120).stroll("heron", 620, 215, 1, 14, 20, 960)
    z = max(0, 383 - cam); v.a[:, z:] = keep[:, z:]
    v.put(near, -cam, 0)
    for n, l, x, f, w in (("toad_box", 530, 414, 212, 1), ("tortoise", 530, 478, 213, 1), ("hare", 770, 812, 214, 1), ("ibex", 770, 926, 212, -1), ("mice", 1291, 1090, 213, 1)): who(n, [l]).stay(n, x, f, w)
    v.cone(312 - cam, 70, 218, 12, 92, al=(.15, .08, 0)); v.cone(1291 - cam, 86, 214, 60, 112, al=(.11, .055, 0))
    v.a[218:219, max(0, 361 - cam):max(0, 405 - cam)] *= .4
    v.put(tint_kiosk("kiosk")[:, :52], 383 - cam - 26, 140); v.put(tint_kiosk("reader")[:, :16], 345 - cam - 8, 148)
    if hx: pv.hero(v, hx - cam, left)
    v.wet(218, near=.34, far=.16, tint=(.84, .88, .9), streak=.22, addm=.045, cam=cam)
    v.put(lift(raw(art.visit_front), 1.1, (15, 18, 20)), -(round(cam * 1.32) if front is None else front), 0); v.vig(dark, (.95, .95, .95)); return v.img()


SHOTS = (("一_站台和登记窗口", 180, 330), ("二_长椅和大窗", 620, 705), ("三_电话间", 960, 1236))
NAME = {"甲": "甲_半截红墙", "乙": "乙_红砖"}


def stats(n, im):
    g = np.asarray(im.convert("L")); print(n, "中位", np.median(g), "低于20 %", round((g < 20).mean() * 100), "最亮2%", np.percentile(g, 98))


def long(kind):
    """整站：三屏接起来。接缝都落在墙上，前景按整站的位置排，暗角不要。"""
    o = Image.new("RGB", (W, H))
    for x in range(0, W, 480): o.paste(view(kind, x, 705 if x == 480 else None, front=634 + x - 480, dark=0), (x, 0))
    return o


def three():
    """三站并排，两行两列，一格一格放大两倍；底下一行是缩小了看。"""
    a = [("商业城", pv.central(280, 592)), ("法务部", pv.law(480)), ("探监区 甲 半截红墙", view("甲", 620, 705)), ("探监区 乙 红砖", view("乙", 620, 705))]
    o = Image.new("RGB", (1960, 1310), (20, 20, 22)); d = ImageDraw.Draw(o); d.fontmode = "1"
    for i, (n, im) in enumerate(a):
        x, y = i % 2 * 980 + 10, i // 2 * 570; d.text((x, y + 14), n, font=pv.FONT, fill=(214, 214, 214), anchor="lm"); o.paste(im.resize((960, 540), 0), (x, y + 26))
        o.paste(im.resize((160, 90), Image.BOX), (10 + i * 180, 1180)); o.paste(im.convert("L").convert("RGB").resize((160, 90), Image.BOX), (980 + i * 180, 1180))
    d.text((10, 1162), "缩小", font=pv.FONT, fill=(214, 214, 214), anchor="lm"); d.text((980, 1162), "缩小、去色", font=pv.FONT, fill=(214, 214, 214), anchor="lm")
    o.save(DOC / "三站并排.png")


def main():
    DOC.mkdir(parents=True, exist_ok=True)
    for kind in NAME:
        for n, cam, hx in SHOTS: im = view(kind, cam, hx); im.save(DOC / f"{NAME[kind]}_{n}.png"); stats(kind + n, im)
        long(kind).save(DOC / f"{NAME[kind]}_整站.png")
    three()


if __name__ == "__main__":
    main()
