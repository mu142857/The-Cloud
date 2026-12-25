"""猫娘星球 6 号「猫薄荷田」（代号 bh）· 分层像素图。没接进游戏。

出图：python3 tools/cat_planet/bh/bh_art.py   （只要 numpy、PIL、scipy）
画图库和天空、远山、大炮、远处镇子四层直接用窝街的（tools/cat_planet/street/），所以两个场景的天和光是同一套。
本文件只画这片田自己的：中景（田往远处铺开）、主层、前景。

作者（Lyu）12-25 定的方向：要仙境花园的感觉，不要人；猫薄荷到处都是，缠在树上。
所以这一版没有人物：树干上一圈圈绕着猫薄荷，树冠底下垂着淡紫的花穗，树和树之间挂着藤，斜着几道光柱，飘着花粉。
光（同一天第三条意见「整体光照不够梦幻」）：黄昏刚过的紫天和大月亮，所有层压成暗紫蓝，花和项圈的灯自己发光带光晕，月光柱、萤火。天和四层远景在这里另出一份压暗的，不再直接用窝街的图。
还留着的：田边挂项圈的桩子（第一只项圈从这儿拿）、挂在大树横枝上的一大一小两个秋千座、大树上的瞭望台和卷着的绳梯。
"""
import sys, math
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'street'))
from kit import *
import street_art as S
from street_art import (CREAM, CREAMD, YEL, YELD, PINK, PINKD, ROPE, ROPEW, WOOD, WOODD, DARK, DARK2, IRON, TECH, TECHD,
                        STONE, STONED, EARTH, EARTHD, CY, CYD, CYX, WARM, WARMD, GLASS, WHITE, RED, BLUE, LILAC, INK,
                        CYRGB, WARMRGB, HAZE, q, cloth, scribble, sisal, cylk)

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'art' / 'cat_planet' / 'bh'
G = 226
MW = 1200

# ---------------------------------------------------------------- 颜色
# 全星球唯一的绿：灰一点的薄荷绿，亮处偏黄，暗处偏青。花穗是很淡的紫白。
LEAF = Mat(.62, .070, 138, lo=-5, hi=4, warm=(.085, 105), cool=(.05, 190))
LEAFD = Mat(.50, .062, 150, lo=-5, hi=3, warm=(.08, 110), cool=(.05, 200))
STEM = Mat(.42, .050, 160, lo=-3, hi=2)
BLOOM = Mat(.80, .040, 310, lo=-2, hi=2); BLOOMD = Mat(.68, .055, 305, lo=-2, hi=2)
HAY = Mat(.72, .070, 96, lo=-5, hi=3)
SOIL = Mat(.40, .038, 50); SOILD = Mat(.33, .036, 30)
BARK = Mat(.47, .036, 48, lo=-5, hi=3, warm=(.06, 80), cool=(.045, 300))
CAN = Mat(.58, .068, 142, lo=-6, hi=4, warm=(.09, 108), cool=(.05, 200))            # 树冠
MOSS = Mat(.56, .070, 128, lo=-4, hi=3)
PETAL = Mat(.86, .030, 20, lo=-2, hi=1)                                               # 零星的粉白小花
MOTE = oklch(.95, .05, 95); SHAFT = oklch(.95, .06, 88)


def gy(x):
    """田的地面：很缓的起伏。"""
    x = np.asarray(x, float)
    return np.rint(G + 1.6 * np.sin(x / 71. + .6) + 1.2 * np.sin(x / 29. + 2.))


# ---------------------------------------------------------------- 地面和地下
CRACK_X = 668


def ground(c):
    X, Y = c.XX, c.YY
    GY = gy(X)
    # 左边：广场铺过来的石板，到 x=58 断掉，最后一块翘着
    slab = (X < 58) & (Y >= G) & (Y <= G + 6)
    edges = np.array([0, 19, 41, 58]); i = np.searchsorted(edges, X)
    k = q((cellrand(i, 1, 4) - .5) * 1.6) + 1. * (Y == G) - 1. * (Y >= G + 4) - 1.2 * (np.isin(X, edges) & (Y > G)) - 1. * spots(X, Y * 3, 9, 6, 8, .5)
    soil = (Y >= np.where(X < 58, G + 7, GY)) & ~slab
    lay_ = np.floor((Y - G + 2.5 * wave(X, 37, 2)) / 7)
    ks = q((cellrand(lay_, 2, 6) - .5) * 1.8 - (Y - G) / 18. + .7 * bnoise(X, Y, 13, 4, 9)) - 1. * spots(X, Y, 6, 3, 12, .66) + 1. * (cellrand(X, Y, 14) < .012)
    c.put(soil, SOIL, ks)
    c.put(slab, STONE, k)
    c.put(c.poly([(50, G + 1), (61, G - 2), (63, G + 1), (60, G + 6), (50, G + 6)]), STONE, 0)          # 翘起来的那块
    c.put(c.rect(51, G - 1, 60, G - 1) & c.poly([(50, G + 1), (61, G - 2), (63, G + 1), (60, G + 6), (50, G + 6)]), STONE, 1)
    # 草皮：最上面两三格是绿的，往下是一层根
    turf = (X >= 58) & (Y >= GY) & (Y <= GY + 2 + (cellrand(X, 1, 31) < .4))
    c.put(turf, LEAFD, np.where(Y == GY, 0., -2.) - 1. * (cellrand(X, Y, 32) < .3))
    roots = (X >= 58) & (Y > GY + 2) & (Y < GY + 9 + 4 * wave(X, 9, 33)) & (cellrand(X, np.floor(Y / 3), 34) < .16)
    c.put(roots & soil, SOIL, 2)
    for x, y, w in ((120, 250, 9), (301, 258, 7), (566, 247, 11), (700, 259, 6), (873, 252, 9)):          # 石头
        m = c.ell(x, y, x + w, y + w * .55); c.put(m, STONED, q(-2 + 1.6 * relief(m, 3)))
    # 右边：窝街的石板从 x=MW-60 开始
    slab2 = (X >= MW - 60) & (Y >= G) & (Y <= G + 6)
    e2 = np.array([MW - 60, MW - 37, MW - 15, MW]); i2 = np.searchsorted(e2, X)
    c.put((X >= MW - 60) & (Y >= G) & (Y < G + 12), SOIL, -1)
    c.put(slab2, STONE, q((cellrand(i2, 1, 5) - .5) * 1.6) + 1. * (Y == G) - 1. * (Y >= G + 4) - 1.2 * (np.isin(X, e2) & (Y > G)))
    fr = (X >= MW - 60) & (X <= MW - 52) & (Y >= G - 1) & (Y <= G + 1); c.put(fr, YEL, np.where(Y == G - 1, 1., -1.) - 1. * (X.astype(int) % 2))   # 绒布路面的毛边
    return GY


# ---------------------------------------------------------------- 猫薄荷
def catnip(c, x, base, h, lean, r, k0=0, bloom=True):
    """一棵：细茎，一对一对的小叶，顶上一小穗淡紫的花。lean 是顶端往旁边歪多少格。"""
    n = max(2, int(h))
    for i in range(n):
        t = i / max(1, n - 1); px = int(round(x + lean * t * t)); py = int(base - i)
        c.put(c.pts([(px, py)]), STEM, k0)
        if i > 1 and i % 3 == (int(x) % 3) and i < n - 1:
            lw = 3 if (t < .5 and h > 14) else (2 if (t < .8 and h > 8) else 1)
            c.put(c.pts([(px - j, py - (j > 1)) for j in range(1, lw + 1)]), LEAF, k0 + 1)            # 朝光的那片亮
            c.put(c.pts([(px + j, py - (j > 1)) for j in range(1, lw + 1)]), LEAFD, k0)
    tx, ty = int(round(x + lean)), int(base - n)
    if bloom and h > 7:
        c.put(c.pts([(tx, ty), (tx, ty - 1), (tx + (1 if lean >= 0 else -1), ty)]), BLOOMD, k0)
        c.put(c.pts([(tx, ty - 2)] + ([(tx, ty - 3)] if r.uniform() < .5 else [])), BLOOM, k0 + 1)
    else:
        c.put(c.pts([(tx, ty)]), LEAF, k0 + 1)


def field_row(c, x0, x1, seed, hmin, hmax, k0=0, step=2.2, flat=(), mass=6, push=()):
    """一排猫薄荷。flat=[(xa, xb, 剩多高的比例)] 被人躺平的地方；push=[(x, 半径)] 被热气吹得往外倒的地方。"""
    X, Y = c.XX, c.YY; r = np.random.default_rng(seed)
    GYv = gy(np.arange(c.W))
    # 先垫一层叶子的底，免得透出后面
    top = gy(X) - mass - 2.5 * wave(X, 5, seed) - 1.5 * wave(X, 2.3, seed + 1)
    for xa, xb, f in flat:
        top = np.where((X >= xa) & (X <= xb), gy(X) - mass * f, top)
    m = (X >= x0) & (X <= x1) & (Y >= top) & (Y < gy(X))
    k = k0 - 1 + q(1.1 * bnoise(X, Y, 4, 3, seed + 2)) + 1. * (Y <= top + 1) - 1. * (Y >= gy(X) - 2)
    c.put(m, LEAFD, k)
    c.put(m & (cellrand(X, Y, seed + 3) < .10) & (Y <= top + 3), LEAF, k0 + 1)
    x = x0 + r.uniform(0, step)
    while x < x1:
        h = r.uniform(hmin, hmax); lean = r.uniform(-2.5, 2.5)
        for xa, xb, f in flat:
            if xa <= x <= xb: h *= f; lean = (3.5 if x > (xa + xb) / 2 else -3.5) * (1 - f) + lean * f
            elif xa - 7 <= x < xa: lean -= 3
            elif xb < x <= xb + 7: lean += 3
        for px, rad in push:
            d = x - px
            if abs(d) < rad: f = 1 - abs(d) / rad; lean += math.copysign(7 * f, d); h *= (1 - .45 * f)
        if h >= 2.5:
            catnip(c, x, GYv[int(min(c.W - 1, max(0, x)))] - 1, h, lean, r, k0 + int(r.integers(-1, 1)), bloom=r.uniform() < .38)
        x += r.uniform(step * .5, step * 1.5)


# ---------------------------------------------------------------- 挂项圈的桩子
def collar(c, x, y, big=True, lit=CY, seed=0):
    """挂着的项圈：一个垂下来的环，底下坠着亮着的盒子。x,y 是挂点。"""
    w, h = (9, 11) if big else (6, 7)
    ring = c.ell(x - w / 2, y, x + w / 2, y + h); inner = c.ell(x - w / 2 + 2, y + 2, x + w / 2 - 2, y + h - 2)
    ring &= ~inner
    c.put(ring, TECHD, np.where(c.XX < x, 1., -1.))
    c.put(c.rect(x - 2, y + h - 2, x + 2, y + h), TECH, np.where(c.YY == y + h - 2, 2., 0.))
    c.put(c.rect(x - 1, y + h - 1, x, y + h - 1), lit, 0)
    c.glow(x, y + h - 1, (6, 3), CYRGB if lit is CY else WARMRGB, (.10, .22))


def post(c, x, top, seed, lean=0, pegs=()):
    """一根旧木桩，歪一点。pegs=[(高度, 朝哪边 -1/1)] 木钉。返回每个木钉的挂点。"""
    X, Y = c.XX, c.YY; base = int(gy(x)) + 2
    cx = x + lean * (base - Y) / max(1, base - top)
    m = (np.abs(X - cx) <= 2.8) & (Y >= top) & (Y <= base)
    k = np.select([X - cx < -1.6, X - cx < .9], [1., 0.], -1.) - 1. * spots(X, Y, 3, 13, seed, .55) - 1. * (cellrand(X, np.floor(Y / 7), seed + 1) < .18)
    c.put(m, WOOD, k); c.add(m & (Y <= top + 1), 1.)
    c.put(m & (Y >= base - 3) & (cellrand(X, Y, seed + 2) < .5), LEAFD, -1)                               # 桩脚长了苔
    out = []
    for hgt, sd in pegs:
        py = base - hgt; px = int(round(x + lean * hgt / max(1, base - top)))
        c.put(c.rect(min(px + sd * 3, px + sd * 7), py, max(px + sd * 3, px + sd * 7), py + 1), WOODD, np.where(Y == py, 1., -1.))
        out.append((px + sd * 7, py + 2))
    return out


def stakes(c):
    """田边一排桩子，挂满项圈，各自还亮着。最后一根挂的是保安的帽子和电棍。"""
    r = np.random.default_rng(61)
    spec = [(78, 74, -1.5, [(66, -1), (52, 1), (34, 1)]),
            (104, 58, 1, [(50, 1), (32, -1)]),
            (131, 88, 0, [(80, -1), (78, 1), (62, 1), (46, -1), (30, 1)]),            # 最高的一根挂得最满
            (157, 50, 2, [(42, 1)]),
            (181, 70, -1, [(62, -1), (58, 1), (40, 1), (24, -1)]),
            (207, 62, 1.5, [(52, 1), (34, -1)])]
    for i, (x, h, lean, pegs) in enumerate(spec):
        hk = post(c, x, int(gy(x)) - h, 70 + i, lean, pegs)
        for j, (hx, hy) in enumerate(hk):
            small = r.uniform() < .35
            collar(c, hx, hy, big=not small, lit=WARMD if (i, j) == (2, 3) or (i, j) == (4, 1) else CY)           # 有一只在闪黄灯：电快没了
    # 一只项圈掉在地上，还亮着
    x = 143; y = int(gy(x)) - 3
    c.put(c.rect(x, y + 1, x + 7, y + 2), TECHD, 0); c.put(c.pts([(x + 3, y + 2)]), CY, 0); c.glow(x + 3, y + 2, (4, 2), CYRGB, (.10, .2))
    # 目镜挂在桩顶：一片青色的半透明小方片
    t = int(gy(104)) - 58
    c.put(c.rect(105, t - 6, 111, t - 1), CYX, 1); c.put(c.rect(106, t - 5, 107, t - 5), CY, 0); c.put(c.rect(102, t, 107, t), TECHD, 0)
    X, Y = c.XX, c.YY


# ---------------------------------------------------------------- 树
def tree(c, x, h, seed, lean=0., w0=13, crown=(), boughs=(), vine=True, k0=0, hang=1., base=None):
    """一棵缠满猫薄荷的树。x 树脚，h 树干高，lean 树梢往旁边歪多少。
    boughs=[(从树干多高分出去(0..1), 伸到的 dx, 伸到的 dy(负=往上), 粗)]；crown=[(dx, dy, rx, ry)] 相对树梢的一团团叶子，先写的在后面。
    hang：树冠底下垂的花穗多密。返回 (树干掩码, 每一行树干中线, 每根枝的点列)。"""
    X, Y = c.XX, c.YY; r = np.random.default_rng(seed)
    base = int(gy(x)) + 2 if base is None else base
    P = spline([(x, base), (x + lean * .12 + r.uniform(-3, 3), base - h * .34), (x + lean * .55 + r.uniform(-3, 3), base - h * .68), (x + lean, base - h)], False, 14)
    cxs = np.interp(np.arange(c.H), P[::-1, 1], P[::-1, 0])                 # 每一行树干中线在哪
    t = np.clip((base - Y) / h, 0, 1)
    half = w0 / 2 * (1 - .45 * t) + 5 * np.clip(1 - (base - Y) / 9., 0, 1) ** 2 + .8 * wave(Y, 7, seed)   # 往上变细，脚下撑开
    cx_ = np.interp(Y, np.arange(c.H), cxs)
    trunk = (np.abs(X - cx_) <= half) & (Y <= base) & (Y >= base - h)
    u = (X - cx_) / np.maximum(half, 1)
    bark = np.select([u < -.62, u < -.15, u < .35, u < .72], [1., 2., 0., -1.], -2.)
    groove = (cellrand(np.floor((X - cx_) / 2.), np.floor(Y / 11. + (X - cx_) * .3), seed + 1) < .30)
    c.put(trunk, BARK, bark - 1. * groove - 1. * spots(X, Y, 4, 17, seed + 2, .6) + k0)
    knot = c.ell(x + lean * .3 - 2, base - h * .45, x + lean * .3 + 2, base - h * .45 + 5) & trunk; c.put(knot, BARK, -3 + k0)
    c.put(trunk & (Y > base - 7) & (cellrand(X, Y, seed + 3) < .55) & (u < .3), MOSS, k0 - 1 + 1. * (cellrand(X, Y, seed + 4) < .4))   # 树脚的苔
    # 枝
    bl = []
    for f, dx, dy, bw in boughs:
        sy = base - h * f; sx = float(np.interp(sy, np.arange(c.H), cxs))
        B = spline([(sx, sy), (sx + dx * .35, sy + dy * .55 - 3), (sx + dx * .72, sy + dy * .92), (sx + dx, sy + dy)], False, 12)
        for i in range(len(B) - 1):
            wv = max(1.5, bw * (1 - .6 * i / len(B)))
            m = c.line([B[i], B[i + 1]], int(round(wv)))
            c.put(m & ~trunk, BARK, np.where(Y < (B[i][1] + B[i + 1][1]) / 2 - wv * .2, 1., -1.) - 1. * (cellrand(X // 3, Y, seed + 5) < .2) + k0)
        bl.append(B)
    # 树冠：一团一团，后面的暗，前面的亮；每团底下暗、顶上亮
    tx, ty = x + lean, base - h
    blobs = []
    for i, (dx, dy, rx, ry) in enumerate(crown):
        n = 9; pts = []
        for j in range(n):
            a = 2 * math.pi * j / n; rr = r.uniform(.82, 1.12)
            pts.append((tx + dx + math.cos(a) * rx * rr, ty + dy + math.sin(a) * ry * rr * (.9 if math.sin(a) > 0 else 1.)))
        m = c.blob(pts, 8)
        depth = i / max(1, len(crown) - 1)                                      # 0 最后面
        rel = relief(m, ry * .55)
        tex = q(1.1 * bnoise(X, Y, 5, 4, seed + 10 + i)) + 1. * ((cellrand(X, Y, seed + 30 + i) < .10) & (rel > 0)) - 1. * (cellrand(X, Y, seed + 50 + i) < .08)
        under = -1.5 * np.clip((Y - (ty + dy)) / ry, 0, 1)
        c.put(m, CAN, q(2.3 * rel + under) + tex - 2 + q(1.8 * depth) + k0)
        ed = grow(m, 1) & ~m; c.put(ed & (cellrand(X, Y, seed + 70 + i) < .35), CAN, -1 + q(1.8 * depth) + k0)       # 边上散的叶子
        c.put(m & (cellrand(X, Y, seed + 90 + i) < .022) & (rel > -.1), BLOOM, 0); c.put(m & (cellrand(X, Y, seed + 91 + i) < .012), BLOOMD, 0)   # 叶子里开的花
        blobs.append((m, depth))
    # 垂下来的花穗：从每团叶子的下沿挂下来，长短不齐，像紫藤
    for m, depth in blobs:
        bot = m & ~np.roll(m, -1, 0); ys, xs = np.nonzero(bot)
        order = np.argsort(xs); nxt = -99
        for idx in order:
            xx, yy = int(xs[idx]), int(ys[idx])
            if xx < nxt: continue
            nxt = xx + int(r.integers(3, 8))
            if r.uniform() > (.55 + .25 * depth) * hang: continue
            L = int(r.integers(5, 15 + int(10 * depth)))
            st = int(r.integers(1, 4))
            c.put(c.rect(xx, yy + 1, xx, yy + st), STEM, k0)
            for i in range(L):
                wd = 2 if i < L * .55 else 1
                sway = int(round(.8 * math.sin(i / 4. + xx)))
                c.put(c.pts([(xx + sway, yy + st + 1 + i)]), BLOOM, (1 if i < L * .3 else 0) + min(0, k0))
                if wd == 2: c.put(c.pts([(xx + sway + 1, yy + st + 1 + i)]), BLOOMD, (0 if i % 2 else -1) + min(0, k0))
                if i % 3 == 1 and wd == 2: c.put(c.pts([(xx + sway - 1, yy + st + 1 + i)]), BLOOM, 1 + min(0, k0))
    # 缠在树干上的猫薄荷：一圈一圈往上绕，只画绕到前面的半圈
    if vine:
        for yy in range(base - 3, int(base - h * .92), -1):
            ph = (base - yy) / 5.2 + seed
            if math.cos(ph) < -.25: continue
            hw = float(half[yy, 0])
            px = int(round(cxs[yy] + math.sin(ph) * (hw + .6)))
            c.put(c.pts([(px, yy), (px, yy - 1)]), LEAFD, k0)
            if yy % 2 == 0: c.put(c.pts([(px - 1, yy - 1), (px - 2, yy - 2)]), LEAF, 1 + k0); c.put(c.pts([(px + 1, yy - 1)]), LEAFD, -1 + k0)
            if r.uniform() < .16: c.put(c.pts([(px + 1, yy - 2), (px + 1, yy - 3)]), BLOOMD, 0); c.put(c.pts([(px + 1, yy - 4)]), BLOOM, 1)
    return trunk, cxs, bl


def garland(c, xa, ya, xb, yb, sag, seed, k0=0, drops=True):
    """两棵树之间垂着的一条猫薄荷藤，挂满花穗。"""
    r = np.random.default_rng(seed)
    f = lambda x: ya + (yb - ya) * (x - xa) / (xb - xa) + sag * 4 * ((x - xa) / (xb - xa)) * (1 - (x - xa) / (xb - xa))
    for x in range(int(xa), int(xb) + 1):
        y = int(round(f(x)))
        c.put(c.pts([(x, y)]), STEM, k0)
        if x % 2 == 0: c.put(c.pts([(x, y - 1)] + ([(x + 1, y - 2)] if x % 6 == 0 else [])), LEAF, 1 + k0)
        if x % 3 == 0: c.put(c.pts([(x, y + 1)]), LEAFD, k0)
        if drops and r.uniform() < .22:
            L = int(r.integers(3, 11))
            for i in range(L):
                c.put(c.pts([(x, y + 2 + i)]), BLOOM if i < L * .5 else BLOOMD, (1 if i == 0 else 0) + min(0, k0))
                if i < L * .5 and L > 5: c.put(c.pts([(x + 1, y + 2 + i)]), BLOOMD, min(0, k0))


# ---------------------------------------------------------------- 秋千：挂在大树的横枝上
def swing(c, bough):
    """一大一小两个座，绳子上爬了藤。bough 是那根横枝的点列。"""
    X, Y = c.XX, c.YY
    by = lambda x: float(np.interp(x, bough[:, 0], bough[:, 1]))
    def seat(cx, w, drop, rope_w, tilt=0, seed=0):
        yb = int(gy(cx)) - drop; r = np.random.default_rng(seed)
        for sx in (-1, 1):
            x = cx + sx * (w // 2 - 1); ya = int(by(x)) + 1
            rp = c.line([(x, ya), (x + tilt, yb + sx * (tilt // 2))], rope_w)
            c.put(rp, ROPE, np.where((Y.astype(int) % 3) == 0, -1., 0.))
            c.put(c.rect(x - 1, ya - 3, x + rope_w - 1, ya), ROPE, np.where(Y < ya - 1, 1., -1.))                  # 绕在枝上的一圈
            for yy in range(ya + 2, ya + int((yb - ya) * (.75 if sx < 0 else .45))):                              # 顺着绳子往下爬的藤
                if yy % 3 == 0: c.put(c.pts([(x + (1 if (yy // 3) % 2 else -1), yy)]), LEAF, 1)
                if r.uniform() < .08: c.put(c.pts([(x + 1, yy), (x + 1, yy + 1)]), BLOOM, 0)
        pl = c.poly([(cx - w // 2 - 2 + tilt, yb - tilt // 2), (cx + w // 2 + 2 + tilt, yb + tilt // 2), (cx + w // 2 + 2 + tilt, yb + 3 + tilt // 2), (cx - w // 2 - 2 + tilt, yb + 3 - tilt // 2)])
        c.put(pl, WOOD, np.where(Y <= yb + abs(tilt) // 2, 2., -1.))
        c.put(pl & (np.abs(X - cx - tilt) < w * .3) & (Y <= yb + abs(tilt) // 2), CREAM, 2)                        # 坐亮的那一道
    seat(CRACK_X, 30, 24, 2, seed=1)
    seat(CRACK_X + 42, 12, 34, 1, tilt=2, seed=2)


def lookout(c, x, y, cxs):
    """大树上的瞭望台：一块板、一圈矮栏杆、一只铃；通掉毛坡的绳梯卷在板子边上，还没放下来。"""
    X, Y = c.XX, c.YY; cx = int(cxs[y])
    plank = c.rect(cx - 30, y, cx + 26, y + 2); c.put(plank, WOOD, np.where(Y == y, 2., -1.) - 1. * (X.astype(int) % 13 == 0))
    for sx, n in ((-1, 26), (1, 22)): c.put(c.line([(cx + sx * n, y + 3), (cx + sx * 5, y + 20)], 2), WOODD, 0)        # 斜撑
    for px in range(cx - 29, cx + 27, 11): c.put(c.rect(px, y - 10, px, y - 1), WOOD, 0)
    c.put(c.rect(cx - 30, y - 11, cx + 26, y - 10), WOOD, np.where(Y == y - 11, 1., -1.))
    c.cast(plank, 0, 3, 1.5)
    roll = c.ell(cx - 41, y - 3, cx - 30, y + 8); c.put(roll, ROPE, q(1.6 * relief(roll, 4)) - 1. * (((X + Y).astype(int)) % 3 == 0))
    c.put(c.ell(cx - 37, y + 1, cx - 34, y + 4), WOODD, -1)
    c.put(c.rect(cx - 36, y + 8, cx - 36, y + 16) | c.rect(cx - 32, y + 8, cx - 32, y + 13), ROPE, -1); c.put(c.rect(cx - 36, y + 12, cx - 32, y + 12), WOOD, 0)
    bell = c.poly([(cx + 20, y - 24), (cx + 23, y - 24), (cx + 25, y - 18), (cx + 18, y - 18)]); c.put(bell, YEL, np.where(X < cx + 21, 1., -1.))
    c.put(c.rect(cx + 21, y - 27, cx + 21, y - 25), ROPE, 0); c.put(c.pts([(cx + 21, y - 17)]), IRON, 0)
    garland(c, cx - 30, y - 10, cx + 26, y - 10, 3, 77)


# ---------------------------------------------------------------- 主层
def meadow_flowers(c, seed, x0, x1, dens=.012):
    """草上零星的粉白小花和淡紫的花。"""
    X, Y = c.XX, c.YY
    ok = (c.mid == LEAFD.id) | (c.mid == LEAF.id)
    ok &= (X >= x0) & (X <= x1) & (Y > gy(X) - 26) & (Y < gy(X))
    c.put(ok & (cellrand(X, Y, seed) < dens), PETAL, 0)
    c.put(ok & (cellrand(X, Y, seed + 1) < dens * .6), BLOOM, 1)


def boulder(c, x, w, h, seed):
    X, Y = c.XX, c.YY; b = int(gy(x + w / 2)) + 2
    m = c.blob([(x, b), (x + w * .08, b - h * .7), (x + w * .4, b - h), (x + w * .8, b - h * .8), (x + w, b - h * .2), (x + w, b)], 8) & (Y <= b)
    rel = relief(m, h * .5)
    c.put(m, STONED, q(2.0 * rel) - 1. * spots(X, Y, 6, 5, seed, .55))
    c.put(m & (rel > .25) & (cellrand(X, Y, seed + 1) < .7) & (Y < b - h * .45), MOSS, q(1.2 * bnoise(X, Y, 4, 3, seed + 2)))
    return m


def build_main():
    back = Lay(MW, 270); X, Y = back.XX, back.YY
    ground(back)
    worn = [(60, 222, .5), (CRACK_X - 22, CRACK_X + 60, .45)]
    field_row(back, 62, MW - 62, 99, 20, 34, k0=-1, flat=worn, mass=16, step=1.9)          # 最后面一排最高，暗
    # 树（后面的先画）
    tree(back, 392, 118, 11, lean=-10, w0=9, k0=-1, crown=[(-18, 6, 30, 20), (16, 2, 28, 18), (0, -10, 26, 17)], boughs=[(.62, 22, -18, 4)], hang=.8)
    tree(back, 848, 132, 12, lean=14, w0=10, k0=-1, crown=[(-22, 8, 30, 19), (20, 4, 32, 20), (-2, -12, 30, 18)], boughs=[(.6, -26, -20, 4)], hang=.8)
    field_row(back, 62, MW - 62, 100, 14, 26, k0=0, flat=worn, mass=11, step=2.0)
    stakes(back)
    tree(back, 286, 150, 21, lean=12, w0=14, crown=[(-34, 12, 34, 22), (30, 10, 36, 22), (-8, -6, 40, 24), (14, -18, 30, 18), (-22, 20, 26, 16)],
         boughs=[(.55, -34, -22, 5), (.66, 36, -20, 5)])
    tB, cB, bB = tree(back, 584, 172, 22, lean=-8, w0=17, crown=[(-40, 14, 36, 24), (50, 8, 34, 22), (2, -8, 46, 26), (-20, -24, 32, 20), (30, -22, 30, 18), (96, 18, 30, 18), (130, 26, 24, 15)],
                      boughs=[(.50, 158, -26, 8), (.62, -44, -26, 6)])
    swing(back, bB[0])
    garland(back, 622, int(np.interp(622, bB[0][:, 0], bB[0][:, 1])) + 4, 738, int(np.interp(738, bB[0][:, 0], bB[0][:, 1])) + 3, 2, 36)   # 横枝底下挂的一串
    tD, cD, _ = tree(back, 1040, 186, 23, lean=6, w0=20, crown=[(-48, 16, 40, 26), (46, 14, 40, 26), (0, -6, 52, 28), (-24, -26, 36, 22), (26, -28, 34, 20), (-70, 34, 26, 16), (72, 32, 26, 16)],
                     boughs=[(.52, -60, -28, 7), (.58, 62, -30, 7)])
    lookout(back, 1040, int(gy(1040)) - 84, cD)
    # 树和树之间垂着的藤
    garland(back, 318, 108, 372, 124, 10, 31); garland(back, 420, 116, 548, 92, 20, 32)
    garland(back, 760, 112, 836, 104, 14, 33); garland(back, 880, 100, 980, 92, 18, 34)
    garland(back, 212, 168, 270, 120, 12, 35, drops=False)                                   # 从桩子爬到树上的一根
    boulder(back, 470, 34, 20, 41); boulder(back, 498, 18, 11, 42); boulder(back, 930, 28, 15, 43)
    field_row(back, 62, MW - 60, 101, 11, 22, k0=0, flat=worn, mass=8)
    meadow_flowers(back, 110, 60, MW - 60)
    front = Lay(MW, 270)
    field_row(front, 60, MW - 60, 202, 5, 13, k0=1, step=2.4, mass=4, flat=[(a, b, .6) for a, b, _ in worn])
    meadow_flowers(front, 120, 60, MW - 60, dens=.02)
    return back, front


def flatten_main(back, front):
    im = Image.fromarray(back.render())
    im.alpha_composite(Image.fromarray(front.render()))
    return im


# ---------------------------------------------------------------- 中景：花园往远处铺开
M_F1 = Mat(.66, .058, 136, lo=-4, hi=3); M_F2 = Mat(.60, .055, 146, lo=-4, hi=3)


def build_mid():
    c = Lay(960, 270); X, Y = c.XX, c.YY
    per = lambda k, ph: np.sin(X / 960 * 2 * np.pi * k + ph)
    for i, (y0, mat, k0) in enumerate(((176, M_F1, 1), (190, M_F1, 0), (203, M_F2, 0))):
        h = y0 - 4 * per(2 + i, .7 + i) - 2 * per(5 + i, 2. * i)
        m = Y > h
        c.put(m, mat, k0 + 1. * (Y <= h + 1) - 1. * (Y > h + 5) - 1. * spots(X, Y * 2, 17, 5, 600 + i, .5))
        c.put(m & (Y <= h + 8) & (cellrand(X, Y, 610 + i) < .06), BLOOM, 0)
        c.put(m & (Y <= h + 8) & (cellrand(X, Y, 615 + i) < .02), PETAL, 0)
        tuft = (Y > h - 2 - 1.5 * (cellrand(X, 1, 620 + i) < .5)) & (Y <= h) & (cellrand(X // 2, 1, 630 + i) < .55); c.put(tuft, mat, k0 + 1)
        if i == 0:                                                        # 最远一道坡上的小树
            for x in range(40, 960, 97):
                hh = 46 + (x * 13) % 26
                tree(c, x + (x * 7) % 31, hh, 800 + x, lean=((x * 5) % 13) - 6, w0=5, k0=1, vine=False, hang=.5, base=int(y0 - 4 * math.sin(x / 960 * 4 * math.pi + .7)) + 3,
                     crown=[(-12, 4, 17, 11), (11, 3, 16, 10), (0, -6, 18, 11)])
        if i == 1:
            for x, hh, ln in ((150, 96, 8), (470, 110, -10), (700, 88, 6), (905, 104, -6)):
                tree(c, x, hh, 900 + x, lean=ln, w0=8, vine=True, hang=.9, base=int(y0) + 6,
                     crown=[(-24, 8, 28, 17), (22, 6, 28, 17), (0, -8, 32, 18), (-8, -20, 22, 13)], boughs=[(.6, 26 if ln < 0 else -26, -16, 3)])
            garland(c, 170, 118, 440, 108, 22, 951); garland(c, 500, 104, 690, 126, 18, 952)
    return c.render(fog=(HAZE, .34))


# ---------------------------------------------------------------- 前景
F_GR = Mat(.33, .050, 168, lo=-3, hi=3); F_GR2 = Mat(.40, .055, 158, lo=-3, hi=3); F_BL = Mat(.56, .055, 308, lo=-2, hi=2); F_BL2 = Mat(.46, .055, 300, lo=-2, hi=2)
FW = 1152


def build_front():
    c = Lay(FW, 270); X, Y = c.XX, c.YY
    def clump(x0, x1, seed, hmax):
        r = np.random.default_rng(seed)
        for i in range(int((x1 - x0) / 2.5)):
            x = x0 + i * 2.5 + r.uniform(-1, 1); t = (x - x0) / (x1 - x0); h = hmax * (.35 + .65 * math.sin(math.pi * t)) * r.uniform(.6, 1)
            lean = r.uniform(-.25, .25) * h
            Pp = spline([(x, 272), (x + lean * .3, 272 - h * .55), (x + lean, 272 - h)], False, 6)
            mat = F_GR if r.uniform() < .6 else F_GR2
            c.put(c.line(Pp, 2 if h > hmax * .55 else 1), mat, int(r.integers(-1, 2)))
            for j in range(3, len(Pp) - 2, 3):
                px, py = Pp[j]; c.put(c.pts([(px - 2, py - 1), (px - 3, py - 1), (px + 2, py - 1), (px + 3, py - 2)]), mat, 0)
            tx, ty = Pp[-1]; c.put(c.rect(tx - 1, ty - 4, tx, ty), F_BL, int(r.integers(-1, 1)))
    clump(-20, 130, 1, 58); clump(560, 650, 2, 30); clump(900, 1020, 3, 50)
    # 从画面顶上垂下来的枝叶和花穗，压暗，当画框
    def canopy(x0, x1, seed, depth):
        r = np.random.default_rng(seed)
        top = -8 + depth * np.clip(np.sin(np.clip((X - x0) / (x1 - x0), 0, 1) * np.pi), 0, 1) ** .7 + 6 * wave(X, 17, seed) + 3 * wave(X, 6, seed + 1)
        m = (X >= x0) & (X <= x1) & (Y < top)
        c.put(m, F_GR, q(1.0 * bnoise(X, Y, 6, 4, seed + 2)) - 1. * (Y > top - 4) + 1. * (cellrand(X, Y, seed + 3) < .07))
        x = x0 + 3
        while x < x1 - 2:
            yy = int(top[0, int(min(FW - 1, max(0, x)))]); L = int(r.integers(8, 30))
            if yy > 2 and r.uniform() < .8:
                c.put(c.rect(x, yy, x, yy + 2), F_GR, -1)
                for i in range(L):
                    sw = int(round(math.sin(i / 5. + x)))
                    c.put(c.pts([(x + sw, yy + 3 + i)]), F_BL, 1 if i < L * .4 else 0)
                    if i < L * .6: c.put(c.pts([(x + sw + 1, yy + 3 + i)]), F_BL2, 0)
                    if i < L * .35 and L > 14: c.put(c.pts([(x + sw - 1, yy + 3 + i)]), F_BL, 0)
            x += int(r.integers(4, 10))
    canopy(-10, 210, 11, 32); canopy(690, 900, 12, 26)
    return c.render()


# ---------------------------------------------------------------- 梦幻的光
# 作者（Lyu）12-25：「整体光照不够梦幻」。做法：天换成黄昏刚过的紫，所有层乘一层暗紫蓝；
# 花穗、小花和项圈的灯不乘（自己发光），再在它们周围叠两圈硬边的光晕；加一轮大月亮、月光柱和萤火。
DUSK = [(.24, .050, 280), (.27, .058, 285), (.30, .066, 290), (.34, .072, 296), (.38, .078, 304), (.43, .082, 314),
        (.48, .084, 326), (.53, .084, 340), (.58, .082, 355), (.63, .080, 12), (.67, .078, 28)]
MOON = oklch(.96, .035, 95); MOONX, MOONY, MOONR = 318, 74, 25
GLOW_L = oklch(.86, .07, 310); GLOW_C = oklch(.88, .085, 196); FLY = oklch(.95, .10, 105)


def build_sky(W=480, moon_x=MOONX):
    """天不跟镜头走，游戏里就是一屏宽、一个月亮。拼整片田的长图时另出一张同样宽的（W=MW），免得一屏的天平铺出第二个月亮。"""
    H = 270; MOONX = moon_x
    YY, XX = np.mgrid[0:H, 0:W].astype(float)
    cols = np.array([oklch(*c) for c in DUSK], np.uint8)
    t = (YY / 205.) ** .85 * (len(DUSK) - 1) + .35 * np.sin(XX / 480 * 2 * np.pi + YY * .02) + .25 * np.sin(XX / 480 * 6 * np.pi + 1.3)
    a = cols[np.clip(t.astype(int), 0, len(DUSK) - 1)].astype(float)
    r = np.random.default_rng(3)
    for i in range(70 * W // 480):                                          # 星星：越往上越多
        x, y = int(r.uniform(0, W)), int(r.uniform(0, 120) ** 1.0 * r.uniform(.2, 1))
        a[y, x] = a[y, x] * .35 + np.array(oklch(.95, .02, 250), float) * .65
    cl_hi, cl_lo = np.array(oklch(.62, .08, 10), float), np.array(oklch(.36, .07, 310), float)       # 云：下沿被余晖照成粉的
    for (cx, cy, w, h) in [(cx + k * 480, cy, w, h) for k in range(W // 480 + 1) for (cx, cy, w, h) in ((90, 78, 120, 6), (400, 58, 130, 7), (210, 126, 170, 5), (430, 150, 110, 4), (60, 160, 130, 4))]:
        d = ((XX - cx) / w) ** 2
        top = cy - h * (1 - d) * (.6 + .4 * np.sin(XX * .11 + cy)) - 1.2 * np.sin(XX * .31 + cy)
        bot = cy + h * .45 * (1 - d) + .8 * np.sin(XX * .23)
        m = (d < 1) & (YY > top) & (YY < bot)
        a[m] = cl_lo; a[m & (YY > bot - 2 - (h > 5))] = cl_hi
    d = np.hypot(XX - MOONX, YY - MOONY)                                    # 月亮和三圈硬边的晕
    for rad, al in ((MOONR + 30, .10), (MOONR + 17, .14), (MOONR + 7, .22)):
        m = d <= rad; a[m] = a[m] * (1 - al) + np.array(MOON, float) * al
    a[d <= MOONR] = MOON
    for (mx, my, mr) in ((-8, -6, 6), (7, 4, 4), (-3, 10, 3), (10, -10, 2)):  # 月面上几块淡的影
        m = (np.hypot(XX - MOONX - mx, YY - MOONY - my) <= mr) & (d <= MOONR); a[m] = oklch(.91, .035, 90)
    return np.dstack([a.round().astype(np.uint8), np.full((H, W), 255, np.uint8)])


def emissive(a):
    """这一层里自己发光的格子：淡紫的花、粉白的小花、青色的灯。按颜色认。"""
    r, g, b = [a[..., i].astype(int) for i in range(3)]
    lilac = (b - g > 8) & (r - g > 2) & (r + g + b > 430)
    cyan = (g - r > 28) & (b - r > 28) & (r + g + b > 400)
    return (lilac | cyan) & (a[..., 3] > 0), cyan & (a[..., 3] > 0)


def dusk(a, mul, lift=(0, 0, 0), glow=True, keep=1.):
    """整层压成暗紫蓝，发光的不压，周围叠两圈光晕。a 是 RGBA 数组。"""
    out = a.astype(float); op = a[..., 3] > 0
    em, cy = emissive(a) if glow else (np.zeros(op.shape, bool), np.zeros(op.shape, bool))
    dark = op & ~em
    out[dark, :3] = out[dark, :3] * np.array(mul) + np.array(lift)
    if keep < 1.: out[em, :3] = out[em, :3] * keep + out[em, :3] * np.array(mul) * (1 - keep)
    if glow:
        for src, col in ((em & ~cy, GLOW_L), (cy, GLOW_C)):
            n1 = grow(src, 2) & ~src & op & ~em; n2 = grow(src, 5) & ~grow(src, 2) & op & ~em
            out[n1, :3] = out[n1, :3] * .74 + np.array(col, float) * .26
            out[n2, :3] = out[n2, :3] * .89 + np.array(col, float) * .11
    out[..., :3] = np.clip(out[..., :3], 0, 255)
    return out.round().astype(np.uint8)


BEAMS = ((376, 26, 48), (462, 14, 36), (656, 34, 54), (738, 12, 34), (986, 30, 50), (1032, 10, 34), (1156, 22, 44), (1356, 18, 36))   # (顶上的 x, 落地时的宽, 浓度)
BEAM = oklch(.985, .03, 95); SLOPE = -.55      # 月亮的颜色；比黄昏的天亮，从上到下都看得见


def beam_masks():
    """每道月光：从画面最顶上（天上）往左下斜着照下来（月亮在右上），越往下越宽一点，照到草地那一行为止，不进土里。"""
    YY, XX = np.mgrid[0:270, 0:MW].astype(float); GY = gy(XX)
    out = []
    for x0, w, al in BEAMS:
        wy = w * (.55 + .45 * np.clip(YY / 226., 0, 1))
        u = XX - (x0 + YY * SLOPE) + wy / 2
        m = (u > 0) & (u < wy) & (YY < GY)
        core = m & (u > wy * .3) & (u < wy * .64)
        out.append((m, core, al, x0, w))
    return out, YY, XX, GY


def light_pools(a):
    """光柱落地的地方：照到的草和花亮一档，脚下的草皮上一片比光柱宽一点的光斑。直接改主层的图。"""
    out = a.astype(float); op = a[..., 3] > 0
    beams, YY, XX, GY = beam_masks()
    for m, core, al, x0, w in beams:
        near = m & op & (YY > GY - 30)
        out[near, :3] = out[near, :3] * .90 + np.array(BEAM, float) * .10
        c2 = core & op & (YY > GY - 30); out[c2, :3] = out[c2, :3] * .93 + np.array(BEAM, float) * .07
        cx = x0 + 226 * SLOPE
        pool = (np.abs(XX - cx) < w / 2 + 5) & (YY >= GY) & (YY <= GY + 1) & op
        out[pool, :3] = out[pool, :3] * .70 + np.array(BEAM, float) * .30
        rim = (np.abs(XX - cx) < w / 2 + 11) & (YY >= GY) & (YY <= GY) & op & ~pool
        out[rim, :3] = out[rim, :3] * .82 + np.array(BEAM, float) * .18
    return np.clip(out, 0, 255).round().astype(np.uint8)


def build_light():
    """叠在主层上面的一层光：只有月光柱（硬边、很淡，上浓下淡分三档）。不动。跟主层一起走。
    光柱里的尘、花粉、萤火是会动的，单独在 particles() 里。"""
    a = np.zeros((270, MW, 4), np.uint8)
    beams, YY, XX, GY = beam_masks()
    for m, core, al, x0, w in beams:
        fade = np.select([YY < 80, YY < 150], [1., .92], .84)
        a[m, :3] = BEAM
        a[..., 3] = np.where(m, np.maximum(a[..., 3], (al * fade).round()), a[..., 3]).astype(np.uint8)
        a[..., 3] = np.where(core, np.maximum(a[..., 3], ((al + 16) * fade).round()), a[..., 3]).astype(np.uint8)
    return a


# ---------------------------------------------------------------- 会动的：光尘、花粉、萤火
# 作者（Lyu）12-25：「闪光点以及萤火虫……应该是在缓慢的动的……他们应该是单独的元素」。
# 每一粒都是单独的元素，位置只由时间算出来；所有周期都是整圈数，所以 LOOP 帧以后正好回到原处。
LOOP, FPS = 120, 12                                   # 10 秒一个循环
DUST_C = oklch(.95, .03, 250); POLLEN_C = oklch(.9, .05, 310)


def make_particles():
    """生成一次，存成 particles.json 给游戏用。坐标是主层 main.png 里的。"""
    r = np.random.default_rng(7); P = []
    for bi, (x0, w, al) in enumerate(BEAMS):                                 # 光柱里的尘：顺着光慢慢往下飘，一明一灭
        for i in range(int(w * 2.0)):
            P.append(dict(kind='dust', beam=bi, s0=float(r.uniform(0, 1)), off=float(r.uniform(-.45, .45)), turns=1,
                          sway=float(r.uniform(.5, 2.)), sway_k=int(r.integers(1, 4)), ph=float(r.uniform(0, 6.283)), tw_k=int(r.integers(2, 6))))
    for i in range(120):                                                     # 花粉：很慢地横着飘，上下浮
        P.append(dict(kind='pollen', x=float(r.uniform(60, MW - 60)), y=float(r.uniform(60, 220)), ax=float(r.uniform(4, 12)), ay=float(r.uniform(2, 6)),
                      kx=1, ky=int(r.integers(1, 3)), ph=float(r.uniform(0, 6.283)), ph2=float(r.uniform(0, 6.283)), tw_k=int(r.integers(1, 4))))
    for i in range(46):                                                      # 萤火：绕着一小圈懒懒地飞，亮一阵暗一阵
        P.append(dict(kind='fly', x=float(r.uniform(80, MW - 80)), y=float(r.uniform(128, 214)), ax=float(r.uniform(6, 16)), ay=float(r.uniform(3, 8)),
                      kx=int(r.integers(1, 3)), ky=int(r.integers(1, 4)), ph=float(r.uniform(0, 6.283)), ph2=float(r.uniform(0, 6.283)), tw_k=int(r.integers(2, 5))))
    return P


def particle_state(p, f):
    """第 f 帧这一粒在哪、多亮（0..1）。"""
    T = 2 * math.pi * f / LOOP
    if p['kind'] == 'dust':
        x0, w, al = BEAMS[p['beam']]
        s = (p['s0'] + p['turns'] * f / LOOP) % 1.
        y = 4 + s * 220; wy = w * (.55 + .45 * y / 226.)
        x = x0 + y * SLOPE + p['off'] * wy + p['sway'] * math.sin(p['sway_k'] * T + p['ph'])
        b = .5 + .5 * math.sin(p['tw_k'] * T + p['ph']); b *= min(1., s * 8, (1 - s) * 8)      # 刚进光里和快落地时淡
        if y >= gy(x) - 1 or abs(x - (x0 + y * SLOPE)) > wy / 2: b = 0.
        return x, y, b
    x = p['x'] + p['ax'] * math.sin(p['kx'] * T + p['ph']); y = p['y'] + p['ay'] * math.sin(p['ky'] * T + p['ph2'])
    if p['kind'] == 'pollen': return x, y, .45 + .55 * (.5 + .5 * math.sin(p['tw_k'] * T + p['ph2']))
    return x, y, max(0., math.sin(p['tw_k'] * T + p['ph'])) ** .6


def particles_frame(P, f):
    """第 f 帧所有会动的小东西画成一张 RGBA（主层大小）。"""
    a = np.zeros((270, MW, 4), np.uint8)
    def px(x, y, rgb, al):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < MW and 0 <= y < 270 and al > a[y, x, 3]: a[y, x] = (*rgb, int(al))
    for p in P:
        x, y, b = particle_state(p, f)
        if b <= .08: continue
        if p['kind'] == 'dust': px(x, y, DUST_C, 60 + 180 * b)
        elif p['kind'] == 'pollen': px(x, y, POLLEN_C, 50 + 150 * b)
        else:
            if b > .35:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): px(x + dx, y + dy, FLY, 80 * b)
            if b > .7:
                for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2), (1, 1), (-1, 1), (1, -1), (-1, -1)): px(x + dx, y + dy, FLY, 30 * b)
            px(x, y, FLY, 255 * min(1., b * 1.4))
    return a


LAYERS = [('sky', 0.), ('ridge', .06), ('far', .18), ('midfar', .38), ('mid', .62), ('main', 1.), ('light', 1.), ('motes', 1.), ('front', 1.4)]


def compose(L, cam, w=480):
    out = Image.new('RGBA', (w, 270))
    for name, f in LAYERS:
        im = L[name]; off = int(round(cam * f)) % im.width if name != 'sky' else 0
        t = Image.new('RGBA', (w, 270)); x = -off
        while x < w: t.paste(im, (x, 0)); x += im.width
        out = Image.alpha_composite(out, t)
    return out


if __name__ == '__main__':
    (OUT / '_preview').mkdir(parents=True, exist_ok=True)
    L = {}
    L['sky'] = build_sky()
    L['ridge'] = dusk(S.build_ridge(), (.40, .32, .52), lift=(14, 8, 24), glow=False)
    L['far'] = dusk(S.build_far(), (.34, .31, .50), lift=(10, 6, 20), glow=False)
    L['midfar'] = dusk(S.build_midfar(), (.31, .29, .47), lift=(8, 5, 16), glow=False)
    L['mid'] = dusk(build_mid(), (.33, .39, .53), lift=(5, 4, 12), keep=.7)
    back, front = build_main()
    L['main'] = light_pools(dusk(np.array(flatten_main(back, front)), (.34, .43, .57)))
    L['light'] = build_light()
    L['front'] = dusk(build_front(), (.26, .28, .46), keep=.55)
    P = make_particles()
    L['motes'] = particles_frame(P, 0)                                       # 静止预览用第 0 帧；游戏里照 particles.json 自己画
    L = {k: Image.fromarray(v) for k, v in L.items()}
    for k, im in L.items():
        if k != 'motes': im.save(OUT / f'{k}.png')
    import json
    (OUT / 'particles.json').write_text(json.dumps(dict(loop_frames=LOOP, fps=FPS, beams=[dict(x_top=x, width=w, slope=SLOPE) for x, w, _ in BEAMS],
        colors=dict(dust=DUST_C, pollen=POLLEN_C, fly=FLY), particles=P), ensure_ascii=False, indent=1))
    Lw = dict(L); Lw['sky'] = Image.fromarray(build_sky(MW, 800))
    strip = compose(Lw, 0, MW); strip.save(OUT / '_preview' / '整片田.png')
    strip.resize((MW * 3, 810), Image.NEAREST).save(OUT / '_preview' / '整片田_3倍.png')
    for cam in (0, 360, 720):
        im = compose(L, cam); im.save(OUT / '_preview' / f'cam_{cam}.png'); im.resize((1440, 810), Image.NEAREST).save(OUT / '_preview' / f'cam_{cam}_3倍.png')
    for i, x in enumerate(range(0, MW, 240)): strip.crop((x, 0, x + 240, 270)).resize((960, 1080), Image.NEAREST).save(f'/tmp/bh_z{i}.png')
    # 动图：镜头停在 cam=360，只有光尘、花粉、萤火在动。2 倍。
    if '--gif' in sys.argv:
        cam = 360; frames = []; pal = None
        base = Image.new('RGBA', (480, 270))
        for name, f_ in LAYERS[:7]:
            im = L[name]; off = int(round(cam * f_)) % im.width if name != 'sky' else 0
            t = Image.new('RGBA', (480, 270)); x = -off
            while x < 480: t.paste(im, (x, 0)); x += im.width
            base = Image.alpha_composite(base, t)
        fr = Image.new('RGBA', (480, 270)); off = int(round(cam * 1.4)) % L['front'].width; x = -off
        while x < 480: fr.paste(L['front'], (x, 0)); x += L['front'].width
        for f in range(LOOP):
            m = Image.fromarray(particles_frame(P, f)).crop((cam, 0, cam + 480, 270))
            im = Image.alpha_composite(Image.alpha_composite(base, m), fr).convert('RGB').resize((960, 540), Image.NEAREST)
            if pal is None: pal = im.quantize(200, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
            frames.append(im.quantize(palette=pal, dither=Image.Dither.NONE))            # 全片一套颜色，背景不闪
        frames[0].save(OUT / '_preview' / '光尘和萤火_2倍.gif', save_all=True, append_images=frames[1:], duration=int(1000 / FPS), loop=0)
