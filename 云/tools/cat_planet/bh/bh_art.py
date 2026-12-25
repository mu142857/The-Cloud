"""猫娘星球 6 号「猫薄荷田」（代号 bh）· 分层像素图。没接进游戏。

出图：python3 tools/cat_planet/bh/bh_art.py   （只要 numpy、PIL、scipy）
画图库和天空、远山、大炮、远处镇子四层直接用窝街的（tools/cat_planet/street/），所以两个场景的天和光是同一套。
本文件只画这片田自己的：中景（田往远处铺开）、主层、前景。

主梗：项圈一进田就响，所以全挂在田边桩子上，人都躺在田里；保安追进来也躺下了（帽子扣在脸上）。
口子和小房间照总房间图第二版（docs/猫娘星球/房间表.md）：桩子、草垛顶的瞭望台、秋千和底下的地缝。
人物是占位：大个子、小个子都是本文件用形状堆的，等人物线程定稿再换。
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
FUR_O = Mat(.66, .085, 58, lo=-5, hi=3); FUR_G = Mat(.58, .028, 262, lo=-5, hi=3); FUR_C = Mat(.78, .042, 76, lo=-5, hi=3)
DENIM = Mat(.47, .050, 228, lo=-4, hi=3); NAVY = Mat(.36, .042, 258, lo=-3, hi=3); TEE = Mat(.55, .085, 18, lo=-4, hi=3)
SHELL = Mat(.76, .020, 95, lo=-6, hi=3); SHELLD = Mat(.58, .026, 240, lo=-5, hi=3); SCORCH = Mat(.36, .028, 30, lo=-3, hi=2)
PAD = Mat(.70, .050, 330, lo=-4, hi=3)


def gy(x):
    """田的地面：很缓的起伏。"""
    x = np.asarray(x, float)
    return np.rint(G + 1.6 * np.sin(x / 71. + .6) + 1.2 * np.sin(x / 29. + 2.))


# ---------------------------------------------------------------- 地面和地下
CRACK_X = 673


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
    # 秋千底下的地缝：小猫洞，通暖管道。缝里透着暖光，底下一截管子
    cx = CRACK_X; g0 = int(gy(cx))
    cw = 1.2 + (Y - g0) * .16 + 1.5 * wave(Y, 5, 41)
    crack = (np.abs(X - cx - 2.5 * wave(Y, 7, 42)) < cw) & (Y >= g0) & (Y < 262)
    c.put(crack, DARK, -2 + 1. * (X < cx - 1))
    c.tint(crack & (Y > g0 + 8), WARMRGB, .16); c.tint(crack & (Y > g0 + 20), WARMRGB, .2)
    pipe = c.rect(cx - 40, 258, cx + 46, 266)
    c.put(pipe, WARMD.new(L=.62, C=.07, emis=False), np.select([Y == 258, Y <= 260, Y <= 263], [1., 2., 0.], -2.) - 1. * spots(X, Y, 11, 3, 43, .6))
    for x in (cx - 30, cx + 34): c.put(c.rect(x, 257, x + 4, 267), TECHD, np.where(Y <= 259, 1., -1.))
    c.glow(cx, 258, (16, 9), WARMRGB, (.10, .14), clip=soil & ~pipe, sy=.7)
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
    # 牌子：「进田请摘项圈」——画一个项圈和一个往右的箭头
    X, Y = c.XX, c.YY
    px, py = 24, G - 50
    c.put(c.rect(px + 14, py + 20, px + 16, G), WOOD, np.where(X == px + 14, 1., -1.))
    bd = c.rect(px, py, px + 31, py + 21); c.put(bd, CREAM, q(.7 * bnoise(X, Y, 9, 6, 81)) - 1. * spots(X, Y, 6, 8, 82, .6))
    c.put(bd & ~shrink(bd, 1), WOOD, np.where((Y == py) | (X == px), 1., -1.))
    ring = c.ell(px + 4, py + 4, px + 14, py + 13) & ~c.ell(px + 6, py + 6, px + 12, py + 11); c.put(ring, INK, 0)
    c.put(c.pts([(px + 9, py + 13)]), CYD, 0)
    c.put(c.rect(px + 17, py + 8, px + 24, py + 9) | c.poly([(px + 24, py + 5), (px + 28, py + 8.5), (px + 24, py + 12)]), RED, 0)
    scribble(c, px + 4, py + 16, 24, 2, INK, 83, gap=2, on=bd)
    c.cast(bd, 1, 2, 1.)
    # 桩脚边：公文包、饭盒、一双脱下来的小靴子
    y = int(gy(110))
    bag = c.rrect(110, y - 9, 122, y - 1, 1); c.put(bag, WOODD, np.where(Y == y - 9, 1., 0.) - 1. * (X > 117)); c.put(c.rect(114, y - 11, 118, y - 10), WOODD, -1); c.put(c.pts([(116, y - 6)]), YEL, 1)
    y = int(gy(160))
    box_ = c.rrect(158, y - 6, 167, y - 1, 1); c.put(box_, YEL, np.where(Y == y - 6, 1., -1.)); c.put(c.rect(158, y - 4, 167, y - 4), YELD, -1)
    y = int(gy(186))
    for bx in (183, 189): c.put(c.rect(bx, y - 6, bx + 2, y - 1) | c.rect(bx, y - 2, bx + 4, y - 1), WOODD, np.where(Y < y - 4, 0., -1.))


def guard_gear(c):
    """保安的东西：帽子留在最右那根桩顶（其实扣在她脸上，这里挂的是电棍和哨子）。"""
    x = 207; t = int(gy(x)) - 62
    c.put(c.rect(x + 8, t + 12, x + 9, t + 36), NAVY, np.where(c.XX == x + 8, 1., -1.))                   # 电棍
    c.put(c.rect(x + 8, t + 12, x + 9, t + 14), YEL, 0); c.put(c.pts([(x + 8, t + 36)]), CYD, 0)


# ---------------------------------------------------------------- 大个子（占位）
def giant(c, x0, d, fur, cl, seed, arm='flop', cap=False, strap=True, belt=False):
    """仰面躺着的巨型女性，侧面看。x0 是头顶那一端，d=1 头朝左，d=-1 头朝右。arm: flop / up。
    返回 (整个人的掩码, 肚皮最高点 (x, y))。"""
    X, Y = c.XX, c.YY
    g = lambda x: float(gy(x0 + d * x))
    P = lambda pts: [(x0 + d * x, g(x) - h) for x, h in pts]
    def ell(xa, ha, xb, hb):
        a, b = x0 + d * xa, x0 + d * xb; yb_ = g((xa + xb) / 2)
        return c.ell(min(a, b), yb_ - hb, max(a, b), yb_ - ha)
    allm = np.zeros((c.H, c.W), bool)
    def part(m, mat, depth, k0=0., gain=2.0):
        nonlocal allm
        c.add(grow(m, 1) & ~m & allm, -1.5)                    # 压在别的部位上：底下那圈暗一点，分得开
        c.put(m, mat, q(gain * relief(m, depth)) + k0); allm |= m
    # 尾巴：从身子底下绕出来，尖儿翘着
    tail = c.curve(P([(84, 3), (100, 4), (110, 10), (112, 20), (108, 26)]), 4, 8); part(tail, fur, 2, -1)
    # 远的那条腿：膝盖支着
    far = c.blob(P([(72, 4), (78, 20), (90, 34), (98, 30), (100, 14), (104, 2), (94, 0), (90, 12), (84, 2)]), 8); part(far, cl, 5, -1)
    farfoot = ell(96, 0, 108, 7); part(farfoot, fur, 3, -1)
    # 身子：胸、鼓起来的肚子
    torso = c.blob(P([(20, 1), (19, 16), (28, 27), (42, 33), (58, 39), (72, 35), (82, 23), (86, 2)]), 10); part(torso, fur, 11)
    belly_x = 58
    # 衣服小一号：上衣只盖到肚子一半，肚皮露一截，再往下是裤腰
    xr = (X - x0) * d
    top_ = torso & (xr > 36 + 2 * np.sin(Y / 4.)) & (xr < (70 if belt else 60) + 2 * np.sin(Y / 3.))
    c.put(top_, cl, q(2.0 * relief(torso, 11)) - 1. * spots(X, Y, 9, 7, seed, .58))
    c.add(top_ & ~np.roll(top_, d, 1), -2.); c.add(top_ & ~np.roll(top_, -d, 1), -1.)
    pant = torso & (xr > 75)
    c.put(pant, cl, q(2.0 * relief(torso, 11)) - 1.)
    c.add(pant & ~np.roll(pant, d, 1), 1.)
    if belt: c.put(torso & (xr >= 70) & (xr < 73), YEL, q(1.5 * relief(torso, 11))); c.put(c.pts(P([(71, 37)])), CY, 0)
    else: c.put(c.pts(P([(66, 34)])), fur, -3)                                                              # 肚脐
    if strap:
        sm = c.line(P([(40, 30), (26, 22)]), 2) & torso; c.put(sm, cl, 0); c.put(c.pts(P([(40, 31)])), YEL, 1)
    # 近的那条腿：伸直，脚掌竖着
    leg = c.blob(P([(70, 2), (72, 18), (88, 17), (104, 13), (112, 12), (113, 1)]), 8); part(leg, cl, 6)
    c.add(leg & ~np.roll(leg, -d * 1, 1) & torso, 0)
    foot = ell(108, 0, 120, 19); part(foot, fur, 4)
    for i, tx in enumerate((110, 114, 118)): c.put(c.pts(P([(tx, 19 + (i == 1))])), fur, 1)                  # 三个脚趾
    c.put(c.pts(P([(117, 9), (119, 12), (119, 6)])), PINK, 0)                                              # 肉垫
    cuff = leg & ((X - x0) * d > 103) & ((X - x0) * d < 107); c.add(cuff, 1.)
    c.cast(leg, 0, -1, 0)
    # 头：后脑勺贴地，脸朝天
    ear2 = c.poly(P([(5, 16), (-1, 29), (13, 22)])); part(ear2, fur, 2, -1)
    head = ell(-1, 0, 27, 25); part(head, fur, 8)
    ear = c.poly(P([(-1, 6), (-9, 15), (2, 17)])); part(ear, fur, 2)
    c.put(c.poly(P([(-1, 9), (-6, 14), (1, 15)])), PINKD, 0)
    muz = ell(12, 20, 25, 30); part(muz, WHITE, 3, 0, 1.2)
    c.put(c.pts(P([(18, 30), (19, 30)])), PINKD, 0)                                                         # 鼻头
    c.put(c.pts(P([(22, 24), (23, 25), (24, 25)])), INK, 0)                                                 # 嘴角往上翘
    c.put(c.pts(P([(25, 23), (26, 22), (26, 21)])), PINK, 1)                                                # 舌头挂在外面
    if cap:                                                                                                 # 保安帽扣在脸上
        cp = c.blob(P([(6, 22), (8, 31), (20, 35), (30, 31), (31, 22)]), 8); part(cp, NAVY, 4)
        c.put(cp & (Y >= np.rint(np.vectorize(g)((X - x0) * d) - 25)) & (Y <= np.rint(np.vectorize(g)((X - x0) * d) - 23)), YEL, 0)
        brim = c.poly(P([(28, 22), (37, 20), (37, 23), (28, 25)])); part(brim, NAVY, 2, -2)
        c.put(c.pts(P([(18, 30)])), CYD, 0)
    else:
        c.put(c.pts(P([(5, 20), (6, 21), (7, 21), (8, 20)])), INK, -1)                                    # 眯着的眼
        for j in (0, 1, 2): c.put(c.pts(P([(11 + j * 2, 31 + j)])), WHITE, 1)                                # 胡子
    c.add(torso & grow(head, 2) & ~head, -1.)                                                               # 下巴底下的影
    # 胳膊
    if arm == 'up':
        am = c.line(P([(33, 22), (36, 40), (39, 58)]), 9); part(am, fur, 5)
        paw = ell(33, 55, 46, 67); part(paw, fur, 4)
        c.put(c.pts(P([(37, 66), (37, 65), (41, 67), (41, 66)])), fur, -2)
        tip = (40, 67)
    else:
        am = c.curve(P([(35, 22), (40, 12), (50, 6), (60, 5)]), 9, 8); part(am, fur, 5)
        paw = ell(56, 0, 69, 11); part(paw, fur, 4)
        c.put(c.pts(P([(66, 3), (67, 6), (66, 9)])), fur, -2)
        tip = (62, 11)
    c.cast(am | paw, d, 2, 1., on=torso | leg)
    # 毛尖：只长在朝天的轮廓外面
    r = np.random.default_rng(seed)
    furm = (c.mid == fur.id) & allm
    topedge = furm & ~np.roll(furm, 1, 0) & ~np.roll(allm, 1, 0)
    ys, xs = np.nonzero(topedge)
    for y, x in zip(ys, xs):
        if r.uniform() < .45 and y > 1:
            c.mid[y - 1, x] = fur.id; c.lev[y - 1, x] = c.lev[y, x]; allm[y - 1, x] = True
    # 身上的斑：几道深色横纹，只在背光那边
    st = furm & (((X - x0) * d + Y * .4).astype(int) % 9 < 2) & (c.lev < 0) & (cellrand(X // 2, Y // 2, seed + 4) < .5)
    c.add(st, -1.)
    bx = x0 + d * belly_x
    return allm, (bx, int(g(belly_x) - 39)), (x0 + d * tip[0], int(g(tip[0]) - tip[1]))


# ---------------------------------------------------------------- 秋千
def swing(c, x0=640):
    """一大一小两个座的秋千。架子是两根缠麻绳的柱子和一根横梁；两块座板都磨得发亮，小的那块更亮。"""
    X, Y = c.XX, c.YY
    xl, xr = x0, x0 + 96; top = G - 104
    for x in (xl, xr):
        b = int(gy(x)) + 1
        sisal(c, x - 3, x + 3, top + 4, b, 300 + x, worn=[(b - 44, b - 22)])
        c.put(c.rect(x - 5, b - 3, x + 5, b), WOOD, np.where(Y == b - 3, 1., -1.))
        for sx in (-1, 1): c.put(c.line([(x + sx * 4, top + 40), (x + sx * 18, b)], 2), WOOD, -sx * 1. - (sx > 0))       # 斜撑
    beam = c.rect(xl - 9, top, xr + 9, top + 5)
    c.put(beam, WOOD, np.select([Y == top, Y <= top + 2], [2., 0.], -1.) - 1. * spots(X, Y, 14, 3, 311, .55) - 1. * (X.astype(int) % 23 == 0))
    c.cast(beam, 1, 2, 1.)
    def seat(cx, w, drop, rope_w, tilt=0, seed=0):
        ya = top + 6; yb = G - drop
        for sx in (-1, 1):
            x = cx + sx * (w // 2 - 1); xb = x + tilt
            rp = c.line([(x, ya), (xb, yb + sx * (tilt // 2))], rope_w)
            c.put(rp, ROPE, np.where((Y.astype(int) % 3) == 0, -1., 0.))
            hand = rp & (Y > yb - 24) & (Y < yb - 10); c.put(hand, ROPEW, 1)                               # 手抓的地方磨白了
            c.put(c.rect(x - 1, ya - 2, x + rope_w - 1, ya), IRON, 0)
        pl = c.poly([(cx - w // 2 - 2 + tilt, yb - tilt // 2), (cx + w // 2 + 2 + tilt, yb + tilt // 2), (cx + w // 2 + 2 + tilt, yb + 3 + tilt // 2), (cx - w // 2 - 2 + tilt, yb + 3 - tilt // 2)])
        c.put(pl, WOOD, np.where(Y <= yb + abs(tilt) // 2, 2., -1.))
        shine = pl & (np.abs(X - cx - tilt) < w * .3) & (Y <= yb + abs(tilt) // 2); c.put(shine, CREAM, 2)   # 坐亮的那一道
        return (cx + tilt, yb)
    big = seat(x0 + 33, 30, 26, 2)
    # 小的那个：被大的荡飞过，翻过横梁绕了一圈，现在吊得老高，歪着
    sx = x0 + 73
    for dx in (-5, 5):
        c.put(c.rect(sx + dx - 1, top - 2, sx + dx, top + 6), ROPE, np.where(Y < top, 1., -1.))                 # 绕在梁上的那一圈
        c.put(c.line([(sx + dx, top + 6), (sx + dx + 3, top + 30 + (dx > 0) * 3)], 1), ROPE, np.where((Y.astype(int) % 3) == 0, -1., 0.))
    pl = c.poly([(sx - 6, top + 29), (sx + 10, top + 33), (sx + 10, top + 36), (sx - 6, top + 32)]); c.put(pl, WOOD, np.where(Y <= top + 31 + (X - sx + 6) * .25, 2., -1.))
    c.put(pl & (np.abs(X - sx - 2) < 4) & (Y <= top + 31 + (X - sx + 6) * .25), CREAM, 2)
    small = (sx + 2, top + 30)
    # 座板底下的地：草秃了，两块，一大一小
    for cx, w in ((x0 + 33, 34), (x0 + 73, 14)):
        yy = gy(X); m = (np.abs(X - cx) < w / 2 + 2 * wave(X, 4, cx)) & (Y >= yy) & (Y <= yy + 1)
        c.put(m, SOIL, np.where(Y == yy, 2., 0.))
    # 地缝里冒上来的热气
    for i, (dx, dy) in enumerate(((0, -4), (-1, -7), (1, -10), (2, -14), (1, -18))):
        c.tint(c.rect(CRACK_X + dx - 1, int(gy(CRACK_X)) + dy - 1, CRACK_X + dx + (i % 2), int(gy(CRACK_X)) + dy), WARMRGB, .5 - i * .08)
    return big, small


# ---------------------------------------------------------------- 稻草人和信
def scarecrow(c, sx):
    """稻草人：套着保安的旧制服和帽子。本来是吓唬人别进田的，现在胳膊上也挂了项圈。能躲。"""
    X, Y = c.XX, c.YY; sy = int(gy(sx)) + 1
    c.put(c.rect(sx, sy - 70, sx + 1, sy), WOOD, np.where(X == sx, 1., -1.)); c.put(c.rect(sx - 19, sy - 54, sx + 20, sy - 53), WOOD, np.where(Y == sy - 54, 1., -1.))
    coat = c.poly([(sx - 14, sy - 57), (sx + 15, sy - 57), (sx + 13, sy - 26), (sx + 15, sy - 20), (sx - 12, sy - 21), (sx - 11, sy - 28)])
    c.put(coat, NAVY, q(1.6 * relief(coat, 6)) + q(1.0 * wave(X + Y * .2, 5, 650)) - 1. * spots(X, Y, 6, 9, 651, .55))
    c.put(c.rect(sx, sy - 55, sx, sy - 24), NAVY, -2); c.put(c.pts([(sx + 2, sy - 48), (sx + 2, sy - 41), (sx + 2, sy - 34)]), YEL, 0)
    for a, b in ((sx - 21, sx - 15), (sx + 16, sx + 22)):                                     # 袖口露出来的草
        c.put(c.rect(a, sy - 56, b, sy - 51), HAY, np.where(Y < sy - 54, 1., -1.) - 1. * (X.astype(int) % 2))
    fr = c.rect(sx - 12, sy - 20, sx + 14, sy - 17) & (cellrand(X, Y, 652) < .6); c.put(fr, HAY, -1)
    hd = c.ell(sx - 8, sy - 74, sx + 9, sy - 57); c.put(hd, HAY, q(1.8 * relief(hd, 5)) - 1. * (cellrand(X, Y // 2, 653) < .2))
    c.put(c.pts([(sx - 3, sy - 66), (sx - 2, sy - 67), (sx - 4, sy - 67), (sx + 4, sy - 66), (sx + 5, sy - 67), (sx + 3, sy - 67)]), INK, 0)     # 画上去的两个叉眼
    c.put(c.rect(sx - 2, sy - 62, sx + 3, sy - 62), INK, 0)
    cap_ = c.rrect(sx - 8, sy - 80, sx + 9, sy - 73, 2); c.put(cap_, NAVY, np.where(Y < sy - 78, 1., -1.)); c.put(c.rect(sx - 8, sy - 74, sx + 9, sy - 74), YEL, 0)
    c.put(c.rect(sx + 9, sy - 74, sx + 14, sy - 73), NAVY, -2)
    c.cast(cap_, 0, 2, 1., on=hd)
    collar(c, sx - 17, sy - 52, big=True); collar(c, sx + 18, sy - 52, big=False)


def letters(c):
    """邮差的信：撒在他旁边的草上。"""
    for x, y, t in ((424, 3, 0), (433, 6, 1), (441, 2, 0), (358, 4, 1)):
        yy = int(gy(x)) - y
        m = c.poly([(x, yy), (x + 6, yy - t), (x + 6, yy + 3 - t), (x, yy + 3)]); c.put(m, SH_W, np.where(c.YY <= yy, 1., -1.)); c.put(c.pts([(x + 4, yy + 1 - t)]), RED, 0)


# ---------------------------------------------------------------- 小个子（占位）
SKIN = Mat(.80, .055, 58, lo=-3, hi=2); SOCK = Mat(.86, .02, 90, lo=-3, hi=1); SHOE = Mat(.42, .05, 45, lo=-2, hi=2)
HAIR_P = Mat(.47, .06, 282, lo=-3, hi=2); HAIR_O = Mat(.60, .10, 52, lo=-3, hi=2); HAIR_K = Mat(.31, .03, 262, lo=-2, hi=2)
SH_W = Mat(.84, .028, 88, lo=-3, hi=1); SH_N = Mat(.40, .055, 250, lo=-3, hi=2); SH_Y = Mat(.76, .10, 90, lo=-3, hi=2)
PT_T = Mat(.42, .05, 215, lo=-3, hi=2); PT_K = Mat(.33, .035, 290, lo=-2, hi=2)


def boy(c, x0, base, d, hair, shirt, pants, pose='cross', item=None):
    """躺着的小个子，侧面看，约 46 格长。x0 是头顶那端，base 是身子底下那一行，d=1 头朝左。
    pose: cross 枕着胳膊翘二郎腿 / flat 摊平 / loaf 团成一团（睡在别人肚皮上）。"""
    X, Y = c.XX, c.YY
    P = lambda pts: [(x0 + d * x, base - h) for x, h in pts]
    allm = np.zeros((c.H, c.W), bool)
    def part(m, mat, k=0.):
        nonlocal allm
        c.put(m, mat, k); allm |= m
    def ell(xa, ha, xb, hb):
        a, b = x0 + d * xa, x0 + d * xb
        return c.ell(min(a, b), base - hb, max(a, b), base - ha)
    if pose == 'loaf':
        tail = c.curve(P([(26, 1), (32, 0), (35, 3), (33, 7)]), 2, 6); part(tail, hair)
        body = ell(8, 0, 30, 12); part(body, shirt)
        part(body & ((X - x0) * d > 22), pants)
        head = ell(0, 0, 12, 11); part(head, hair)
        part(c.poly(P([(1, 8), (0, 14), (5, 10)])) | c.poly(P([(7, 10), (9, 15), (11, 9)])), hair)
        c.put(c.pts(P([(1, 10), (9, 12)])), PINK, 0)
        face = head & ((X - x0) * d > 4) & (Y > base - 8); part(face, SKIN)
        c.put(c.pts(P([(7, 5), (8, 5), (9, 5)])), INK, -1)                               # 闭着的眼
        c.put(c.pts(P([(10, 3)])), PINK, 0)
        part(c.rect(*sorted((x0 + d * 11, x0 + d * 15)), base - 2, base - 1)[..., :] & c.rect(min(x0 + d * 11, x0 + d * 15), base - 2, max(x0 + d * 11, x0 + d * 15), base - 1), SKIN)   # 垫在脸底下的手
    else:
        tail = c.curve(P([(24, 0), (31, -1), (37, 1), (41, 5), (40, 9)]) if pose == 'flat' else P([(24, 0), (30, -1), (37, 0), (44, 1), (48, 4)]), 2, 6)
        part(tail, hair)
        if pose == 'cross':
            part(c.line(P([(25, 4), (32, 14)]), 4), pants)                                 # 支着的大腿
            part(c.line(P([(32, 14), (36, 5)]), 3), SOCK); part(c.line(P([(36, 5), (36, 1)]), 3), SOCK)
            part(c.rect(min(x0 + d * 35, x0 + d * 40), base - 1, max(x0 + d * 35, x0 + d * 40), base), SHOE)
            part(c.line(P([(26, 6), (33, 15)]), 3), pants, -1)                             # 另一条腿搭在膝盖上
            part(c.line(P([(33, 16), (42, 18)]), 3), SOCK)
            part(c.poly(P([(42, 16), (46, 17), (46, 23), (43, 23)])), SHOE)
        else:
            part(c.rect(min(x0 + d * 24, x0 + d * 34), base - 6, max(x0 + d * 24, x0 + d * 34), base - 1), pants)
            part(c.rect(min(x0 + d * 35, x0 + d * 42), base - 5, max(x0 + d * 35, x0 + d * 42), base - 1), SOCK)
            part(c.poly(P([(43, 0), (46, 0), (46, 9), (43, 8)])), SHOE)
        torso = c.rrect(min(x0 + d * 10, x0 + d * 26), base - 8, max(x0 + d * 10, x0 + d * 26), base, 2); part(torso, shirt)
        part(torso & ((X - x0) * d >= 22), pants)
        head = ell(0, 0, 12, 12); part(head, hair)
        part(c.poly(P([(0, 5), (-4, 11), (3, 10)])) | c.poly(P([(2, 9), (1, 16), (7, 12)])), hair)       # 耳朵
        c.put(c.pts(P([(-1, 8), (-2, 9), (3, 12)])), PINK, 0)
        face = head & ((X - x0) * d - 4 + (Y - (base - 6)) * -.9 > 3); part(face, SKIN)
        c.put(c.pts(P([(8, 9), (9, 9)])), INK, -1)                                         # 闭着的眼
        c.put(c.pts(P([(10, 7)])), PINK, 0)                                               # 脸上一点红
        c.put(c.pts(P([(12, 8)])), INK, 0)                                                # 张着的嘴
        # 胳膊：枕在脑后，胳膊肘朝天
        part(c.line(P([(13, 8), (9, 15)]), 2), shirt); part(c.line(P([(9, 15), (4, 12)]), 2), SKIN)
        if item == 'horn':                                                              # 看田的人：喇叭冲着天
            horn = c.poly(P([(12, 10), (15, 10), (23, 22), (11, 24)])); part(horn, YEL)
            c.put(horn & (Y <= base - 22), YELD, -1)
            part(c.line(P([(17, 8), (16, 13)]), 2), SKIN)
        elif item == 'sprig':
            part(c.line(P([(17, 8), (20, 12)]), 2), SKIN)
    # 朝天的边亮一格，贴地的边暗一格
    top = allm & ~np.roll(allm, 1, 0); bot = allm & ~np.roll(allm, -1, 0)
    c.add(top, 1.); c.add(bot, -1.)
    return allm


# ---------------------------------------------------------------- 草垛和瞭望台
def haystack(c, cx=1020):
    """晒干的猫薄荷堆成的大草垛，顶上搭了一块板当瞭望台：看田的人负责喊「该回去上班了」，他自己躺着喊。
    通掉毛坡的绳梯卷在台子边上，还没放下来。"""
    X, Y = c.XX, c.YY; b = int(gy(cx)) + 1; w, h = 132, 92
    m = c.ell(cx - w / 2, b - h, cx + w / 2, b + h * .55) & (Y <= b)
    m |= c.ell(cx - w / 2 - 6, b - 14, cx + w / 2 + 6, b + 12) & (Y <= b)                                   # 底下塌出来一圈
    straw = ((X * 3 + Y * 7 + (7 * wave(Y, 9, 702)).astype(int)).astype(int) % 5 == 0)
    k = q(2.4 * relief(m, 26)) + q(.9 * bnoise(X, Y, 15, 9, 701)) - 1. * straw + 1. * (cellrand(X, Y, 703) < .06) - 1. * spots(X, Y, 13, 9, 704, .62)
    c.put(m, HAY, k)
    c.put(m & (cellrand(X, Y, 705) < .05) & spots(X, Y, 17, 11, 709, .25) & (Y > b - h + 10), LEAFD, 0)                                    # 没干透的几根
    c.put(m & (cellrand(X, Y, 706) < .004), BLOOMD, 0)
    # 压草的绳网：两道横的，几道竖的，随着草垛鼓
    for yy, sag in ((b - 62, 5), (b - 30, 4)):
        ln = m & (np.abs(Y - (yy + sag * ((X - cx) / (w / 2)) ** 2)) < .6); c.put(ln, ROPE, -1); c.add(np.roll(ln, 1, 0) & m, -1.)
    for dx in (-44, -16, 14, 42):
        ln = m & (np.abs(X - (cx + dx * (1 + .25 * (Y - (b - h)) / h))) < .6) & (Y > b - h + 6); c.put(ln, ROPE, -1)
    # 边上翘出来的草
    r = np.random.default_rng(707)
    edge_ = m & ~np.roll(m, 1, 0); ys, xs = np.nonzero(edge_)
    for y, x in zip(ys, xs):
        if r.uniform() < .30: c.put(c.pts([(x, y - 1)] + ([(x + int(r.integers(-1, 2)), y - 2)] if r.uniform() < .4 else [])), HAY, 1)
    # 底下掏出来的洞：能躲人。洞口露着一截尾巴
    hole = c.ell(cx - 50, b - 22, cx - 30, b + 10) & (Y <= b); c.put(hole, DARK2, np.where(Y < b - 14, -2., -1.))
    c.put(grow(hole, 1) & m & ~hole & (Y < b - 12), HAY, -2)
    c.put(c.curve([(cx - 38, b - 2), (cx - 30, b - 1), (cx - 25, b - 4), (cx - 26, b - 8)], 2, 6), HAIR_K, 0)
    # 台子：一块长板，两根撑子，一根杆子挂着铃
    ty = b - h - 2
    plank = c.rect(cx - 34, ty, cx + 30, ty + 2); c.put(plank, WOOD, np.where(Y == ty, 2., -1.) - 1. * (X.astype(int) % 17 == 0))
    for x in (cx - 30, cx + 26): c.put(c.rect(x, ty + 3, x + 1, ty + 12) & ~np.zeros_like(m), WOODD, 0)
    c.cast(plank, 0, 3, 1.5, on=m)
    pole = c.rect(cx + 24, ty - 34, cx + 25, ty); c.put(pole, WOOD, np.where(X == cx + 24, 1., -1.))
    c.put(c.rect(cx + 18, ty - 34, cx + 25, ty - 33), WOOD, 0)
    bell = c.poly([(cx + 17, ty - 32), (cx + 20, ty - 32), (cx + 22, ty - 26), (cx + 15, ty - 26)]); c.put(bell, YEL, np.where(X < cx + 18, 1., -1.)); c.put(c.pts([(cx + 18, ty - 25)]), IRON, 0)
    flag = c.poly([(cx + 26, ty - 34), (cx + 38, ty - 31), (cx + 26, ty - 27)]); c.put(flag, LEAF, q(1.0 * wave(X, 4, 708)))
    # 卷着的绳梯：挂在台子左头
    roll = c.ell(cx - 44, ty - 2, cx - 33, ty + 9); c.put(roll, ROPE, q(1.6 * relief(roll, 4)) - 1. * (((X + Y).astype(int)) % 3 == 0))
    c.put(c.ell(cx - 40, ty + 2, cx - 37, ty + 5), WOODD, -1)
    c.put(c.rect(cx - 39, ty + 9, cx - 39, ty + 17) | c.rect(cx - 35, ty + 9, cx - 35, ty + 14), ROPE, -1); c.put(c.rect(cx - 39, ty + 13, cx - 35, ty + 13), WOOD, 0)
    c.cast(roll, 1, 2, 1., on=m)
    return m, (cx - 28, ty - 1)


# ---------------------------------------------------------------- 主层
def build_main():
    back = Lay(MW, 270); X, Y = back.XX, back.YY
    ground(back)
    GA, GB, GC = 236, 548, 770                        # 三个大个子头顶那一端
    flats = [(GA - 8, GA + 124, .22), (366, 420, .3), (GB - 124, GB + 8, .22), (GC - 8, GC + 124, .22), (896, 950, .3), (60, 222, .45), (632, 742, .5)]
    field_row(back, 62, MW - 62, 99, 22, 38, k0=-2, flat=[(a, b, .72) for a, b, _ in flats], mass=16, step=1.8)
    field_row(back, 62, MW - 62, 100, 16, 30, k0=-2, flat=[(a, b, .45) for a, b, _ in flats], mass=10, step=2.0)
    field_row(back, 62, MW - 60, 101, 11, 22, k0=-1, flat=flats, mass=8)
    stakes(back); guard_gear(back)
    swing(back, 640)
    scarecrow(back, 596)
    hm, deck = haystack(back, 1030)
    m1, belly1, _ = giant(back, GA, 1, FUR_O, DENIM, 501)                                     # 橘的，背带裤；肚皮上团着一个小个子
    boy(back, belly1[0] - 16, belly1[1] + 3, 1, HAIR_P, SH_W, PT_T, 'loaf')
    boy(back, 370, int(gy(392)) - 5, 1, HAIR_O, SH_N, SH_N, 'cross')                          # 邮差：信撒了一地
    m2, _, _ = giant(back, GB, -1, FUR_G, NAVY, 502, cap=True, strap=False, belt=True)         # 保安：帽子扣在脸上
    m3, _, tip3 = giant(back, GC, 1, FUR_C, TEE, 503, arm='up', strap=False)                   # 米色的：举着一枝猫薄荷看
    r = np.random.default_rng(55)
    catnip(back, tip3[0], tip3[1] + 2, 15, 2, r, k0=1)
    boy(back, 900, int(gy(922)) - 5, 1, HAIR_K, SH_Y, PT_K, 'flat')
    boy(back, deck[0], deck[1], 1, HAIR_O, SH_W, PT_T, 'cross', item='horn')                  # 看田的人
    letters(back)
    front = Lay(MW, 270)
    field_row(front, 60, MW - 60, 202, 5, 12, k0=0, step=2.6, mass=4, flat=[(a, b, .6 if b - a > 60 else .25) for a, b, _ in flats])
    return back, front


def flatten_main(back, front):
    im = Image.fromarray(back.render())
    im.alpha_composite(Image.fromarray(front.render()))
    return im


# ---------------------------------------------------------------- 中景：田往远处铺开
M_F1 = Mat(.66, .058, 136, lo=-4, hi=3); M_F2 = Mat(.60, .055, 146, lo=-4, hi=3)
M_WOOD = S.M_WOOD; M_DK = S.M_DK


def build_mid():
    c = Lay(960, 270); X, Y = c.XX, c.YY
    per = lambda k, ph: np.sin(X / 960 * 2 * np.pi * k + ph)
    # 三道缓坡，一道比一道近、一道比一道深；每道上面是一垄一垄的
    for i, (y0, mat, k0) in enumerate(((178, M_F1, 1), (190, M_F1, 0), (203, M_F2, 0))):
        h = y0 - 4 * per(2 + i, .7 + i) - 2 * per(5 + i, 2. * i)
        m = Y > h
        rows = (((X + (Y - h) * (3 + i) * np.sign(X - 480 + 200 * i) * .0) + (Y - h) * 2.2).astype(int) % (7 + 2 * i) == 0)
        c.put(m, mat, k0 + 1. * (Y <= h + 1) - 1. * (Y > h + 5) - 1. * rows * 0 - 1. * spots(X, Y * 2, 17, 5, 600 + i, .5))
        c.put(m & (Y <= h + 6) & (cellrand(X, Y, 610 + i) < .035), BLOOM, 0)
        tuft = (Y > h - 2 - 1.5 * (cellrand(X, 1, 620 + i) < .5)) & (Y <= h) & (cellrand(X // 2, 1, 630 + i) < .55); c.put(tuft, mat, k0 + 1)
    base = 203
    # 草垛：圆的，拦腰一道绳
    for x, w in ((96, 30), (128, 22), (440, 34)):
        hgt = int(w * .78); m = c.ell(x, base - hgt, x + w, base + hgt * .4) & (Y <= base + 2)
        c.put(m, HAY, q(1.8 * relief(m, 8)) - 1. * (cellrand(X, Y // 2, x) < .25)); c.put(m & (np.abs(Y - (base - hgt * .45)) < 1), M_WOOD, -1)
    # 远处也躺着人：只看得见肚皮、耳朵尖和翘着的脚
    for x, w, fur_ in ((214, 34, FUR_G), (446, 30, FUR_O), (640, 38, FUR_C), (760, 28, FUR_O), (906, 32, FUR_G)):
        yb = base + 1; m = c.ell(x, yb - w * .36, x + w, yb + w * .3) & (Y <= yb)
        c.put(m, fur_, q(1.4 * relief(m, 6)))
        c.put(c.poly([(x - 3, yb), (x - 5, yb - 8), (x + 3, yb - 5)]) | c.rect(x + w - 1, yb - 9, x + w + 2, yb), fur_, -1)
        c.put(m & (Y > yb - 3), M_F2, 1)
    # 远处一排桩子，一个个小青点
    for x in range(20, 960, 37):
        hh = 9 + (x * 7) % 6; c.put(c.rect(x, 197 - hh - int(4 * math.sin(x / 960 * 4 * math.pi + .7)) - 18, x, 198 - int(4 * math.sin(x / 960 * 4 * math.pi + .7)) - 18), M_WOOD, 0)
        if x % 3: c.put(c.pts([(x + 1, 197 - hh + 3 - int(4 * math.sin(x / 960 * 4 * math.pi + .7)) - 18)]), CYD, 0)
    return c.render(fog=(HAZE, .30))


# ---------------------------------------------------------------- 前景
F_GR = Mat(.33, .050, 168, lo=-3, hi=3); F_GR2 = Mat(.40, .055, 158, lo=-3, hi=3); F_BL = Mat(.52, .050, 310, lo=-2, hi=2)
F_DK = S.F_DK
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
    clump(-20, 120, 1, 60); clump(900, 1010, 3, 52)
    return c.render()


LAYERS = [('sky', 0.), ('ridge', .06), ('far', .18), ('midfar', .38), ('mid', .62), ('main', 1.), ('front', 1.4)]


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
    L['sky'] = Image.fromarray(S.build_sky()); L['ridge'] = Image.fromarray(S.build_ridge())
    L['far'] = Image.fromarray(S.build_far()); L['midfar'] = Image.fromarray(S.build_midfar())
    L['mid'] = Image.fromarray(build_mid())
    back, front = build_main()
    L['main'] = flatten_main(back, front)
    L['front'] = Image.fromarray(build_front())
    for k in ('mid', 'main', 'front'): L[k].save(OUT / f'{k}.png')
    strip = compose(L, 0, MW); strip.save(OUT / '_preview' / '整片田.png')
    strip.resize((MW * 3, 810), Image.NEAREST).save(OUT / '_preview' / '整片田_3倍.png')
    for cam in (0, 360, 720):
        im = compose(L, cam); im.save(OUT / '_preview' / f'cam_{cam}.png'); im.resize((1440, 810), Image.NEAREST).save(OUT / '_preview' / f'cam_{cam}_3倍.png')
    for i, x in enumerate(range(0, MW, 240)): strip.crop((x, 30, x + 240, 270)).resize((960, 960), Image.NEAREST).save(f'/tmp/bh_z{i}.png')
