"""全镇脚下的土：底子、路面、每个地方底下埋着什么。剖面.py（两头）和 路.py（中间）都用它。
底子只有几道顺着层走的长笔和断断续续的层缝；东西成窝，别处留空。每个地方讲一件事。"""
from 剖面二 import *
from 标杆光 import calm, inpoly, beam, lash
SALT = Mat(.79, .018, 74, .2, (9, 2)); SAND = Mat(.665, .058, 54, .2, (13, 4)); PACK = Mat(.655, .058, 48, .15, (19, 3)); STRAW = Mat(.62, .070, 82, .5, (5, 2)); DARKS = Mat(.40, .040, 32, .2, (17, 5)); WATER = Mat(.70, .042, 215, .2, (13, 2)); RED = Mat(.505, .105, 34, .2, (19, 5)); GREY = Mat(.56, .016, 62, .2, (17, 3)); DAMP = Mat(.455, .036, 58, .15, (31, 7)); SOFTC = Mat(.60, .034, 74, .15, (29, 7))
def f0(x): return float(surf(np.array(float(x))))
def basecoat(S, m, D, seed=900):                          # 底子：几道长笔、层缝
    X, Y = S.X, S.Y; S.K[m] += (.75 * calm(X, D, seed, 120, 12))[m]; I = S.I; up = np.vstack([I[:1], I[:-1]]); edge = m & (up != I) & (up >= 0) & (D > 3); e2 = np.vstack([edge[:1] * False, edge[:-1]]) & m; dn = np.vstack([edge[1:], edge[-1:] * False]) & m
    S.K[edge & (wave(X, 57, seed + 1) > -.4)] -= .9; S.K[e2 & (wave(X, 31, seed + 2) > .2)] -= .6; S.K[dn & (wave(X, 43, seed + 3) > .1)] += .7
def band(S, m, x0, x1, y, th, M, seed, k=0, z=None):      # 一层夹在土里的东西，两头收尖，厚薄不匀
    X, Y = S.X, S.Y; e = np.clip((X - x0) / 26, 0, 1) * np.clip((x1 - X) / 26, 0, 1); h = th * e ** .5 * (1 + .35 * wave(X, 23, seed) + .2 * wave(X, 7, seed + 1)); q = m & (e > 0) & (np.abs(Y - y(X)) < h / 2); S.stain(q, M, k) if z is None else S.put(z, q, M, k, over=True); return q
def rutband(S, m, x0, x1, dy, th, M, ruts, seed):          # 切开的旧路：上面压着一对一对的车辙，辙里积了黑泥
    X, Y = S.X, S.Y; y = surf(X) + dy + 1.2 * wave(X, 61, seed); dip_ = sum(np.clip(1 - ((X - r) / 5.5) ** 2, 0, 1) * 4.2 for c in ruts for r in (c, c + 27)); e = np.clip((X - x0) / 22, 0, 1) * np.clip((x1 - X) / 22, 0, 1); h = th * e ** .4 * (1 + .25 * wave(X, 19, seed + 1)); q = m & (e > 0) & (Y > y + dip_) & (Y < y + dip_ * .75 + h); S.put(8, q, M, .1, over=True); S.stain(q & (Y < y + dip_ + 1.1), None, .9); S.stain(m & (e > 0) & (Y >= y - .4) & (Y <= y + dip_), DARKS, 0); S.stain(m & (e > 0) & (Y >= y + dip_ * .75 + h) & (Y < y + dip_ * .75 + h + 1.3) & (wave(X, 13, seed + 2) > -.4), None, -1)
def cobble(S, m, x0, x1, dy, seed, lo=3, hi=6.5, gap=.1):  # 卵石铺的路
    r = np.random.default_rng(seed); x = x0
    while x < x1:
        w = r.uniform(lo, hi); y = f0(x) + dy + r.uniform(-.8, .8)
        if r.uniform() > gap: S.dome(x + w, y, w, w * r.uniform(.5, .66), 3, ROCKG.new(L=.575 + .035 * r.normal(), C=.034, h=r.choice([34, 48, 60])), z=8, k=r.uniform(-.3, .3), seed=int(abs(x)) + seed, rough=.2)
        x += 2 * w - .6
def pitcut(S, m, x, w, d, seed, M=DARKS, lift=0):          # 挖过又填上的坑，边清楚
    X, Y = S.X, S.Y; u = np.abs(X - x - 1.5 * wave(Y, 13, seed)) / w; q = m & (u < 1) & (Y > surf(X) + 4) & (Y < surf(X) + 4 + (d - 4) * np.clip(1 - u ** 3.4, 0, 1) + 1.2 * wave(X, 9, seed + 1)); S.put(5, q, M, lift, over=True); return q
def sherds(S, q, n, seed, ms=None, size=(2, 5), up=0.):    # 往一块地方里填碎陶，大的先放
    r = np.random.default_rng(seed); j, i = np.nonzero(q)
    if not len(j): return
    for k in range(n): t = r.integers(len(j)); x, y = S.X[j[t], i[t]], S.Y[j[t], i[t]]; w = r.uniform(*size); u, v = rotp(S.X, S.Y, x, y, r.normal() * 22); L_, C, h = YEARS[int(r.integers(10))]; S.put(8 + .02 * k, q & (np.abs(u) < w) & (np.abs(v) < r.choice([1., 1.5])), (ms[int(r.integers(len(ms)))] if ms else Mat(L_ - .04, C, h, .2, (4, 3))), r.uniform(-.5, .5) + up, over=True)
def halo(S, m, x, y, r, seed): q = np.hypot(S.X - x, (S.Y - y) * 1.15) / r + .10 * wave(np.arctan2(S.Y - y, S.X - x) * 9, 5, seed); S.K[m & (q < 1)] -= .7; S.K[m & (q < .68)] -= .6
def urn(S, x, y0, s, M, seed, dark=False):                 # 埋着的缸，口朝上
    jar(S, x, y0, [(a * s, b * s) for a, b in ((0, 8), (2.4, 8), (4, 6.6), (10, 12), (18, 13.4), (28, 10), (34, 6))], M, 0, 6, None, None, seed, .55, 2.6 * s)
# ---- 路面
def cutrow(S, G, x0, x1, tol=1.):                          # 踩低的地方：最上面一行拿掉（只在还贴着线的地方）
    X, Y = S.X, S.Y; q = (X > x0) & (X < x1) & (Y > G) & (Y < G + 1) & (np.abs(G + 1 - surf(X)) <= tol); S.I[q] = -1; S.Z[q] = EMPTY; return (X > x0) & (X < x1) & (Y > G + 1) & (Y < G + 2)
def dirtroad(S, m, G, x0, x1, seed, ruts=(), puddles=(), tol=1.):   # 土路：厚薄不匀的硬壳，车辙，水洼
    X, Y = S.X, S.Y; D = Y - G; r = np.random.default_rng(seed); q = m & (X > x0) & (X < x1); h = 3.6 + 1.5 * wave(X, 41, seed) + .8 * wave(X, 11, seed + 1); S.put(13, q & (D < h), PACK, .1, over=True); S.stain(q & (D < 1.1) & (wave(X, 17, seed + 2) > -.55), None, 1.); S.stain(q & (D >= h) & (D < h + 1.4 + wave(X, 19, seed + 3)), None, -1.)
    for x, w in ruts:
        u = (X - x) / w; dp = 5.5 * np.clip(1 - u * u, 0, 1); S.stain(q & (D < dp + 1.5) & (np.abs(u) < 1.15), Mat(.52, .050, 38, .2, (9, 3)), 0); c = cutrow(S, G, x - w * .75, x + w * .75, tol); S.stain(c & (X < x - w * .2), None, -1.4); S.stain(q & (D < 1) & (u > .75) & (u < 1.3), None, 1.)
    for x, w in puddles: c = cutrow(S, G, x - w, x + w, tol); S.stain(q & (np.abs(X - x) < w + 3) & (D < 6 * np.clip(1 - ((X - x) / (w + 4)) ** 2, 0, 1) + 1), Mat(.44, .042, 40, .15, (9, 3)), 0); S.put(12, c | (q & (D >= 2) & (D < 3) & (np.abs(X - x) < w * .6)), WATER, 0, over=True); S.stain(c & (np.abs(X - x + w * .3) < w * .3), Mat(.86, .020, 210, 0), 0)
    for _ in range(int((x1 - x0) / 34)): x = r.uniform(x0, x1); S.dome(x, float(surf(np.array(x))) + r.uniform(1.5, 4), r.uniform(1.4, 3.2), r.uniform(1, 1.8), 1.6, STONE_, z=13, seed=int(abs(x)), rough=.25)
TILES = [Mat(.725, .042, 62, 0), Mat(.69, .048, 52, 0), T_BUFF.new(L=.735, C=.045), Mat(.68, .030, 68, 0), T_BURN.new(L=.66)]
def street(S, m, G, x0, x1, seed, doors=(), bricks=(), puddles=(), bare=(), skip=()):      # 街面：门口是磨凹的长条石，补过的地方是一排立砌的砖，中间有水洼、有踩秃的土
    X, Y = S.X, S.Y; D = Y - G; r = np.random.default_rng(seed); q = m & (X > x0) & (X < x1)
    for a, b in skip: q = q & ~((X > a) & (X < b))
    S.put(12.5, q & (D < 6 + 1.6 * wave(X, 27, seed) + .8 * wave(X, 7, seed + 1)), Mat(.505, .054, 40, .15, (13, 3)), 0, over=True); S.stain(q & (D < 1), None, .9); busy = [(a - w / 2, a + w / 2) for a, w in (*doors, *bricks)] + [(a - w, a + w) for a, w in puddles] + list(bare); x = x0
    while x < x1:
        w = r.choice([5, 8, 12, 17], p=[.25, .35, .28, .12]) + r.uniform(0, 3)
        hit = next((b for a, b in busy if x + w > a and x < b), None)
        if hit: x = hit + r.uniform(1, 3); continue
        if r.uniform() < .88: h = r.uniform(3.4, 7) if w < 12 else r.uniform(3, 4.4); tl = r.uniform(-1, 1) * 1.3; t = q & (X >= x) & (X < x + w - .8) & (D < h - 1.2 * (np.abs(X - x - w / 2) > w * .36)) & (D > max(0, tl) * np.clip((X - x) / w, 0, 1) + max(0, -tl) * np.clip((x + w - X) / w, 0, 1) - .1); M = TILES[int(r.integers(5))]; S.put(15 - 1.4 * (D > h - 1.6) - 1. * (X > x + w - 2.2), t, M, r.uniform(-.6, .4), over=True); S.stain(t & (np.vstack([t[:1] * False, t[:-1]]) == 0), None, .9); S.stain(q & (X >= x) & (X < x + w) & (D >= h) & (D < h + 1.3), None, -1.1)
        x += w + r.choice([0, .6, 3.5], p=[.6, .28, .12])
    for x, w in doors:
        u = (X - x) / (w / 2); t = q & (np.abs(u) < 1) & (D < 6 - 1.2 * (np.abs(u) > .94)); S.put(15.5 - 1.5 * (D > 4.6), t, Mat(.70, .030, 66, .2, (15, 3)), 0, over=True); c = cutrow(S, G, x - w * .27, x + w * .27, 1.); S.stain(c, None, 1.2); S.stain(t & (D < 3) & (np.abs(u) < .6), None, .5); S.stain(q & (np.abs(u) < 1.02) & (D >= 6) & (D < 7.4), None, -1.3); S.stain(t & (np.abs(X - x - w * .2 - .6 * wave(Y, 3, int(abs(x)))) < .5), None, -1.4)
    for x, w in bricks:
        a = x - w / 2; i = 0
        while a < x + w / 2: S.slab(a, float(np.interp(a, X[0], G[0])) + r.choice([0, 0, .9]), a + 3.7, float(np.interp(a, X[0], G[0])) + 7 + r.uniform(-.6, .6), 2, Mat(.60 + .03 * r.normal(), .085, 36 + 6 * r.normal(), .2, (3, 3)), z=14, seed=int(abs(a)), rough=.2); a += 4; i += 1
    for x, w in puddles: c = cutrow(S, G, x - w, x + w); S.stain(q & (D < 7 * np.clip(1 - ((X - x) / (w + 4)) ** 2, 0, 1)), Mat(.43, .040, 40, .15, (9, 3)), 0); S.put(12, c | (q & (D >= 2) & (D < 3) & (np.abs(X - x) < w * .6)), WATER, 0, over=True); S.stain(c & (np.abs(X - x + w * .3) < w * .3), Mat(.86, .020, 210, 0), 0)
    for a, b in bare: S.stain(q & (X > a) & (X < b) & (D < 2.6), PACK, .1); S.stain(q & (X > a) & (X < b) & (D >= 2.6) & (D < 3.8), None, -.8)
# ---- 一个地方一件事
def saltlake(S, m):                                        # 飞船外：这儿从前是盐湖边。一道一道的盐，干裂的泥，一条大鱼，一只烂在泥里的小船
    X, Y = S.X, S.Y; D = Y - surf(X); r = np.random.default_rng(11); L1 = lambda x: surf(x) + 21 + 2 * wave(x, 71, 911); L2 = lambda x: surf(x) + 45 + 2.4 * wave(x, 83, 912)
    q = m & (X < -1236) & (Y > surf(X) + 7) & (Y < L1(X)); S.stain(q, Mat(.60, .044, 56, .12, (37, 5)), 0); x = -1960.
    while x < -1240:                                       # 泥裂：上宽下尖，灌满了亮沙，两边的泥皮翘起来
        ln = r.uniform(8, 14); t = (Y - surf(X) - 7) / ln; S.stain(m & (t > 0) & (t < 1) & (np.abs(X - x - 1.4 * wave(Y, 7, int(-x))) < 2.4 * (1 - t) + .3), DARKS, -.2); S.stain(m & (t > .12) & (t < .7) & (np.abs(X - x - .4 - 1.4 * wave(Y, 7, int(-x))) < 1.1 * (1 - t)), SAND, .3); S.stain(m & (np.abs(Y - surf(X) - 7.6 + .10 * np.abs(X - x)) < .9) & (np.abs(X - x) < 6) & (np.abs(X - x) > 2.4), None, 1.); x += r.choice([9, 14, 21, 33])
    band(S, m, -1990, -1225, L1, 3.8, SALT, 913, .2, 9); band(S, m, -1960, -1290, L2, 2.6, SALT, 916, -.4, 8.5); S.stain(m & (Y > L1(X) + 1.6) & (Y < L1(X) + 4) & (X < -1236) & (wave(X, 17, 918) > -.3), None, -.9)
    for x in (-1874, -1761, -1648, -1522, -1463, -1306): [S.poly([(x + a, float(L1(np.array(x + a))) + 1), (x + a + 2.4, float(L1(np.array(x + a))) - b), (x + a + 4, float(L1(np.array(x + a))) + 1)], 10, SALT, .6, over=True) for a, b in ((0, 3.4), (4, 5), (8, 2.6))]      # 结出来的盐花
    fx, fy = -1592., 438.; P = [(fx + 9 * i, fy + 2.2 * math.sin(i * .8)) for i in range(9)]; [S.rod(*a, *b, 2, BONE, z=8, grain=False) for a, b in zip(P, P[1:])]      # 大鱼
    for i in range(14): u = .7 + i * .5; x, y = fx + 9 * u, fy + 2.2 * math.sin(u * .8); h = 11 * math.sin(math.pi * min(1, (u + 1.6) / 9.5)); [S.rod(x, y, x + 3.4, y + s * h, 1.1, BONE, z=8, grain=False) for s in (-1, 1)]
    S.poly([(fx - 21, fy + 3), (fx - 13, fy - 7), (fx, fy - 9), (fx + 4, fy - 1), (fx, fy + 8), (fx - 12, fy + 8)], 9, BONE, .1, over=True); S.poly([(fx - 21, fy + 3), (fx - 9, fy + 1.6), (fx - 11, fy + 4)], 6, HOLLOW, 0, over=True); S.put(6, np.hypot(X - fx + 8, Y - fy + 3.6) < 1.5, HOLLOW, 0, over=True); S.stain(m & (np.abs(X - fx + 1 - .3 * (Y - fy)) < .6) & (np.abs(Y - fy) < 8), None, -1.3); tx, ty = P[-1]; [S.rod(tx, ty, tx + 13, ty + s, 1.2, BONE, z=8, grain=False) for s in (-10, -6, -1.5, 5, 9)]
    # 小船：船帮塌了一头，肋条还在，舱里灌满沙
    hull = [(-1376, 424), (-1366, 441), (-1346, 452), (-1312, 455), (-1286, 449), (-1270, 434), (-1262, 418)]; inside = inpoly(S, [*hull, (-1274, 424), (-1300, 433), (-1340, 432)]); S.put(6, m & inside, SAND.new(L=.60), 0, over=True); S.stain(m & inside & (np.mod(Y + 3 * wave(X, 29, 920), 7) < 1.2) & (wave(X, 23, 921) > -.2), None, -.7)
    for i, t in enumerate(np.linspace(.12, .88, 7)): x = -1376 + 114 * t; yb = float(np.interp(x, *zip(*hull))); yt = float(np.interp(x, [-1376, -1340, -1300, -1274, -1262], [424, 432, 433, 424, 418])) - (3 if i % 3 else -4); S.rod(x, yb, x + (-3 + 6 * t), yt, 2.2, LOG.new(L=.47), z=8, seed=i)
    for k, d in ((0, 0), (1, -5)): [S.rod(a[0], a[1] + d, b[0], b[1] + d, 3.6 - k, LOG.new(L=.50 - .03 * k, C=.05), z=10 - k, seed=int(-a[0]) + k) for a, b in zip(hull, hull[1:]) if not (k and a[0] < -1360)]
    S.rod(-1262, 419, -1257, 408, 4, LOG.new(L=.53), z=11, seed=4)
def scorch(S, G):                                          # 飞船落地的地方：土烧成了黑玻璃，往外推出一道土
    X, Y = S.X, S.Y; D = Y - G; a, b = SHIP[0] + 8, SHIP[0] + 148; e = bumpx(X + 3 * wave(X, 9, 930), a, b, 8); q = (S.I >= 0) & (D < 10 * e + 1.6 * e * wave(X, 13, 931)); S.stain(q, Mat(.375, .030, 330, .3, (9, 3)), -.2); S.stain(q & (D > 6 * e), Mat(.44, .070, 30, .2, (9, 3)), 0); gl = q & (D < 5 * e) & (bnoise(X, Y, 7, 2.4, 932) > .34); S.stain(gl, Mat(.60, .030, 250, 0), .3)
    for x, ln in ((a + 18, 16), (a + 47, 22), (a + 83, 14), (a + 116, 19)): S.stain((S.I >= 0) & (np.abs(X - x - 2.5 * wave(Y, 9, int(-x)) - .2 * (Y - G)) < .8) & (D > 2) & (D < ln), DARKS, -1)
def yard(S, m):                                            # 装车台：搬掉在地上的货，一年一年踩进土里。一坑碎罐，三只埋着存粮的缸，桩子脚下垫的石头
    X, Y = S.X, S.Y; band(S, m, -1250, -985, lambda x: surf(x) + 8, 4, STRAW.new(L=.555), 940); S.stain(m & (np.abs(Y - surf(X) - 8) < 2) & (X > -1240) & (X < -995) & (np.mod(X * .9 + 5 * wave(X, 7, 941), 5) < 1), STRAW, .9)
    q = pitcut(S, m, -1176, 40, 50, 942); lay = Y - surf(X); sherds(S, q & (lay > 12), 190, 943, size=(2.4, 6.4)); S.stain(q & (np.abs(lay - 26 - 2 * wave(X, 19, 944)) < 1.8), GREY, 0)
    jar(S, -1196, 424, [(0, 5), (2, 5), (4, 4), (10, 9), (18, 10), (26, 6)], Mat(.60, .066, 40, .25, (5, 4)), 72, 8, None, None, 1, .5, 2); jar(S, -1160, 420, [(0, 4), (2, 4), (3.4, 3.2), (8, 7), (14, 7), (20, 4)], Mat(.64, .040, 72, .25, (5, 4)), -118, 8, lambda u, v: v > 14 + 2 * wave(u, 4, 3), HOLLOW, 2, .5, 1.8)
    for x, s, M, sd in ((-1100, 1.05, Mat(.565, .070, 36, .2, (9, 6)), 1), (-1066, .86, Mat(.60, .044, 64, .2, (9, 6)), 2), (-1036, .98, Mat(.52, .060, 30, .2, (9, 6)), 3)): y = f0(x) + 9; urn(S, x, y, s, M, sd); S.rod(x - 9 * s, y - 1, x + 9 * s, y - 1.6, 2.6, PLANK.new(L=.58), z=12, seed=sd)
    ck = m & (np.hypot((X + 1058) / 4.6, (Y - 432) / 7) < 1 + .3 * wave(X + Y, 5, 945)); S.put(4, ck, HOLLOW, 0, over=True); g = (Y > 436 - .35 * np.clip(X + 1058, -30, 8)) & (X > -1062) & (X < -1036 - .3 * (Y - 440)) & (Y < 449 + 1.5 * wave(X, 7, 946)) & (Y > 430 + .55 * (X + 1058)); S.put(9, m & g, STRAW.new(L=.70, C=.075, h=78), .2, over=True)      # 缸破了，粮食淌出来
    for x in (-1256, -1140, -1010): [S.dome(x + a, f0(x) + b, w, w * .6, 3, STONE_, z=9, seed=int(-x) + i, rough=.25) for i, (a, b, w) in enumerate(((-7, 5, 5), (3, 6, 6), (-2, 12, 5), (9, 11, 4)))]
    stoneheap(S, -1008, 446, 6, 10, 947)
def oldroads(S, m):                                        # 车马店：路垫了又垫。三条旧路压在一起，都有车辙；一只散了的轮子、一只马掌
    X, Y = S.X, S.Y; gone = m & (np.hypot(X + 676, (Y - 451) * 1.6) > 27); G5 = gone & ~((X > -672) & (X < -582) & (np.abs(Y - np.interp(X, [-664, -630, -604, -590], [449, 440, 424, 404])) < 9))
    for x0, x1, dy, th, M, ruts, sd in ((-1000, -512, 29, 4.6, PACK.new(L=.60), (-948, -868, -770, -560), 950), (-985, -530, 60, 4, PACK.new(L=.55, C=.050), (-912, -806, -724), 960)): rutband(S, G5, x0, x1, dy, th, M, ruts, sd)
    for a, b in ((-975, -738), (-655, -528)): cobble(S, G5, a, b, 45, int(-a), gap=.08)
    S.stain(G5 & (np.abs(Y - surf(X) - 50 - 1.2 * wave(X, 21, 955)) < 1.2) & (X > -980) & (X < -528) & (wave(X, 9, 956) > -.4), None, -1.); band(S, G5, -965, -905, lambda x: surf(x) + 19, 5, STRAW.new(L=.50, C=.055), 957); band(S, G5, -560, -500, lambda x: surf(x) + 15, 4, GREY, 958)
    cx, cy = -932, 436; W = LOG.new(L=.56, C=.050); a_ = np.arctan2(Y - cy, X - cx); q = np.hypot(X - cx, Y - cy); ring = (q < 17) & (q > 13.6) & ~((a_ > -.9) & (a_ < -.1)); S.put(11, m & (q < 18) & (Y > cy - 19), DARKS, 0, over=True); S.put(14, m & ring, W, 0, over=True); [S.rod(cx, cy, cx + ln * math.cos(t), cy + ln * math.sin(t), 2.4, W.new(L=.53), z=12, seed=i) for i, (t, ln) in enumerate(((.3, 14), (1.2, 14), (2.2, 14), (3.3, 14), (4.3, 14), (5.3, 7)))]; S.dome(cx, cy, 4, 4, 3, W, z=14); S.stain(m & (q >= 13.6) & (q < 14.6), None, -.8)
    hx, hy = -704, 437; q = np.hypot(X - hx, Y - hy); S.put(12, m & (q < 5.6) & (q > 3.2) & ~((np.abs(X - hx) < 2.6) & (Y > hy)), Mat(.44, .030, 40), .3, over=True)
    S.stain(m & (np.abs(X + 791) < 118) & (np.abs(Y - surf(X) - 24.6) < 1.6), None, -1.1)      # 石头地基压出来的影子
def bank(S, m):                                            # 河沟两岸：泥是湿的。根往水那边伸，一层一层的淤泥，田螺壳，渗水的缝
    X, Y = S.X, S.Y
    for a, b, sd in ((-520, -300, 970), (-190, 6, 975)):
        for i, (dy, th, M) in enumerate(((445, 4, Mat(.56, .034, 68, .2, (17, 3))), (470, 6, Mat(.40, .030, 74, .2, (21, 4))), (492, 3.4, Mat(.56, .034, 70, .2, (17, 3))), (523, 7, Mat(.385, .028, 80, .2, (21, 4))))): band(S, m, a, b, lambda x, dy=dy: dy + 4 * wave(x, 91, sd + i) + .05 * (x - a), th, M, sd + i)
    for x, y, ln, an, w in ((-44, 404, 44, 1.9, 3.), (-38, 404, 58, 1.45, 3.2), (-70, 438, 26, 2.2, 2.2), (-466, 402, 40, 1.2, 3), (-474, 402, 52, 1.6, 3.2), (-455, 402, 30, .9, 2.2)): rootdown(S, x, y, ln, an, w)
    for x, y in ((-52, 481), (-44, 484), (-60, 485), (-484, 452), (-476, 455)): S.dome(x, y, 2.8, 2.2, 2, Mat(.74, .030, 70, 0), z=8); S.stain(np.hypot(X - x - .6, Y - y) < .9, DARKS, 0)
    for x, y0, ln in ((-92, 497, 22), (-82, 497, 15), (-442, 474, 20)): q = m & (np.abs(X - x - 1.5 * wave(Y, 9, int(-x))) < 1.6 + 2.6 * np.clip((Y - y0) / ln, 0, 1)) & (Y > y0) & (Y < y0 + ln); S.stain(q, Mat(.42, .045, 130, .2, (5, 5)), 0); S.stain(q & (np.abs(X - x - 1.5 * wave(Y, 9, int(-x))) < .6), Mat(.66, .040, 205, 0), 0)
def jarpit(S, m):                                          # 缸婆家和面铺：底下埋着三口腌菜的缸，一坑摔坏的碗，灶底下的灰，一条漏水的下水管
    X, Y = S.X, S.Y
    for x, s, M, sd in ((52, .92, Mat(.55, .064, 34, .2, (9, 6)), 1), (81, .78, Mat(.59, .046, 60, .2, (9, 6)), 2), (106, .88, Mat(.50, .050, 26, .2, (9, 6)), 3)): y = f0(x) + 10; halo(S, m, x, y + 15, 22 * s, sd); urn(S, x, y, s, M, sd); S.dome(x, y - 1, 8.4 * s, 2.6, 3, (T_BUFF.new(L=.66), Mat(.62, .070, 38, 0), PLANK.new(L=.58))[sd - 1], z=13)
    q = pitcut(S, m, 162, 27, 38, 980); lay = Y - surf(X); sherds(S, q & (lay > 9), 120, 981, size=(2, 5.4)); [S.put(12, m & (np.hypot(X - x, (Y - y) * 1.25) < w) & (Y > y) & ~((np.hypot(X - x, (Y - y) * 1.25) < w - 1.6) & (Y < y + w * .55)), M, .4, over=True) for x, y, w, M in ((152, 419, 6, TILES[0]), (168, 424, 5, Mat(.62, .070, 40, 0)), (159, 430, 5, TILES[3]))]
    for i, (dy, th, M) in enumerate(((9, 4, GREY), (13.5, 3, CHAR), (18, 4, GREY.new(L=.50)), (22, 3, RED))): band(S, m, 246 + 4 * i, 330 - 6 * i, lambda x, dy=dy: surf(x) + dy + 2.4 * (1 - ((x - 288) / 40) ** 2), th, M, 984 + i)
    q = pitcut(S, m, 402, 19, 32, 990, DARKS.new(L=.43)); [S.rod(x, y, x + 9, y + d, 1.4, BONE, z=9, grain=False) for x, y, d in ((392, 423, 2), (398, 428, -2), (404, 418, 3))]; [S.dome(x, y, 3, 2, 2, SALT.new(L=.72), z=9, rough=.2) for x, y in ((394, 416), (410, 425), (400, 432))]
def claypit(S, m):                                         # 泥场：养着泥的坑，木板围着，一层软泥一层草；旁边压着一摞没烧就塌了的瓦坯
    X, Y = S.X, S.Y; g = surf(X); a, b = 1092, 1196; q = m & (X > a) & (X < b) & (Y > g + 1) & (Y < g + 37 - 2.4 * wave(X, 37, 1000)); S.put(4, q, SOFTC, 0, over=True)
    for i, (dy, M, th) in enumerate(((8, SOFTC.new(L=.66), 5), (16, DAMP, 4), (22, SOFTC.new(L=.555, h=60), 5), (30, Mat(.52, .062, 40, .2, (21, 5)), 6))): S.stain(q & (np.abs(Y - g - dy - 1.6 * wave(X, 41, 1001 + i)) < th / 2 * (1 + .3 * wave(X, 17, 1005 + i))), M, 0)
    for i in range(20): x = a + 6 + i * 4.9; S.stain(q & (np.abs(Y - g - 12.5 - 1.6 * wave(X, 41, 1001) - 1.4 * wave(X, 5, 1010)) < .7) & (np.abs(X - x) < 1.6), STRAW, .6)
    cut = q & (Y < g + 1 + 9 * np.clip((X - 1150) / 10, 0, 1) - 0) & (X < 1182) & (X > 1148); S.stain(cut & (Y > g + 6), None, -.5)
    for x in (a, b): S.rod(x, float(np.interp(x, X[0], g[0])) - 1 + 2, x, float(np.interp(x, X[0], g[0])) + 43, 4.4, LOG.new(L=.52), z=13, seed=int(x))
    for i, dy in enumerate((5, 15, 25, 34)): x0_, x1_ = (a - 11, a - 1); S.slab(x1_ - 2, f0(a) + dy, x1_ + 1, f0(a) + dy + 7, 3, PLANK.new(L=.52), z=11, seed=i); S.slab(b, f0(b) + dy, b + 3, f0(b) + dy + 7, 3, PLANK.new(L=.50), z=11, seed=i + 9)
    S.stain(m & (Y > g + 38) & (Y < g + 46 + 3 * wave(X, 13, 1012)) & (X > a - 6) & (X < b + 10), None, -.9)
    r = np.random.default_rng(1013)
    for i in range(26): t = i / 26; x = 1032 + 38 * r.uniform(-1, 1) * (1 - .35 * t); y = f0(x) + 33 - 21 * t + r.uniform(-1.4, 1.4); an = r.normal() * 14; u, v = rotp(X, Y, x, y, an); q_ = m & (np.hypot(u / 7, (v - 1.5) / 4.4) < 1) & (np.hypot(u / 5.2, (v - 3.2) / 3.4) > 1) & (v < 2.4); S.put(8 + .1 * i, q_, Mat(.62 + .02 * r.normal(), .040, 62, .2, (5, 3)), r.uniform(-.3, .5), over=True)
    band(S, m, 1212, 1300, lambda x: surf(x) + 22, 6, SOFTC.new(L=.56), 1015); stoneheap(S, 1264, 432, 6, 9, 1016)
def kilnfoot(S, m, D):                                     # 窑底下：烤红的土裂成一根一根，下面一道黑、一道灰，一年一道；旧窑砖、流下来又冻住的釉
    X, Y = S.X, S.Y; a, b = KILN; e = bumpx(X, a - 8, b - 40, 12); th = (25 - 9 * np.clip((X - a) / (b - a), 0, 1) + 3 * wave(X, 47, 91)) * e; q = m & (D < th) & (th > 2); S.put(7, q, RED, 0, over=True); S.stain(q & (D < th * .42), RED.new(L=.575, C=.115, h=42), 0); r = np.random.default_rng(1020); x = a
    while x < b - 40: ln = r.uniform(8, 20); S.stain(q & (np.abs(X - x - 1.8 * wave(Y, 8, int(x))) < .75) & (D > 2) & (D < ln), None, -1.8); x += r.choice([7, 11, 16, 24])
    for i, (dy, t, M) in enumerate(((3, 3.4, CHAR), (8, 4.4, GREY), (13, 2.4, CHAR), (18.5, 5, GREY.new(L=.505)), (24, 2, RED))): o = th + dy + 1.4 * wave(X, 37, 1021 + i); g_ = np.clip(1 - np.abs(X - (1990 + 40 * i)) / (190 - 26 * i), 0, 1) ** .4; S.stain(m & (th > 3) & (np.abs(D - o) < t / 2 * g_ * (1 + .3 * wave(X, 19, 1030 + i))) & (g_ > 0), M, 0)
    for i, (x, dy) in enumerate(((1868, 44), (1878, 47), (1872, 39), (1888, 42), (2152, 43), (2163, 46), (2158, 38))): y = f0(x) + dy + 6; S.slab(x, y - 3, x + 9.6, y + 2.2, 3, BRICKO.new(L=.55 + .02 * (i % 3), C=.080), z=9, seed=i, rough=.4); i % 3 == 0 and S.stain((np.abs(X - x - 4) < 2.6) & (Y < y + 1) & (Y > y - 3.4), Mat(.50, .050, 140, 0), .2)
    for x in (1938, 1951, 2066, 2079, 2091): y = f0(x) + 14; ln = 13 + (x * 7) % 9; S.rod(x, y, x + 1, y + ln, 2.8, Mat(.48, .052, 136, .2, (3, 5)), z=10, w1=1.8, k=.4, grain=False); S.dome(x + 1, y + ln, 2, 2.2, 2, Mat(.52, .052, 136, 0), z=10, k=.4)
def oldkiln(S, m, cx, cy):                                 # 坡里埋着更早的一座小窑：拱还在，灰还在，里头一只忘了拿出来的罐
    X, Y = S.X, S.Y; q = np.hypot((X - cx) / 40, np.minimum(Y - cy, 0) / 27); b = m & (np.abs(X - cx) < 52) & (Y < cy + 9); S.stain(b & (q < 1.24), RED.new(L=.46), 0); S.stain(b & (q >= 1.24) & (q < 1.36), DARKS, 0); S.put(4, b & (q < .8) & (np.abs(X - cx) < 32), HOLLOW.new(L=.345), 0, over=True); ring = b & (q < 1) & (q > .78) & (np.abs(X - cx) < 40); an = np.arctan2((cy - Y) * 1.5, X - cx); S.put(12, ring, BRICKO.new(L=.565, C=.080), over=True); S.dig(ring & (np.mod(np.where(Y < cy, an * 7.6, Y / 5), 1) < .16), 1.4, None, -.4)
    S.put(6, b & (np.abs(X - cx) < 31) & (Y > cy + 1 - 5 * np.clip(1 - ((X - cx + 9) / 20) ** 2, 0, 1) + 1.2 * wave(X, 7, 1040)), GREY, 0, over=True); jar(S, cx + 11, cy - 14, [(0, 4), (2, 4), (3.4, 3), (8, 7.4), (14, 8), (20, 5)], Mat(.60, .060, 44, .25, (5, 4)), 9, 6, None, None, 5, .5, 1.8); S.stain(b & (q < .8) & (X - cx > 6 + .9 * (Y - cy + 20)) & (Y > cy - 16), None, .7)
def melonbed(S, m):                                        # 瓜地：翻松的黑土，瓜根往下扎；埋着不上釉的水罐，水自己渗出来；一条鼹鼠的道
    X, Y = S.X, S.Y; g = surf(X); D = Y - g; r = np.random.default_rng(1050); q = m & (X > 3776); h = 15 + 3.4 * np.abs(wave(X, 13, 1051)) + 2 * wave(X, 47, 1052); S.stain(q & (D < h) & (D > 1), Mat(.415, .044, 40, .3, (7, 4)), 0); S.stain(q & (D < 5) & (wave(X, 9, 1053) > .1), Mat(.50, .054, 42, .2, (7, 3)), .3); S.stain(q & (D >= h) & (D < h + 1.4) & (wave(X, 23, 1054) > -.4), None, -.9)
    for x, s, M, sd in ((3828, .74, Mat(.60, .074, 40, .2, (7, 5)), 1), (3916, .66, Mat(.575, .066, 34, .2, (7, 5)), 2), (3998, .76, Mat(.60, .070, 44, .2, (7, 5)), 3)): y = f0(x) + 5; halo(S, m, x, y + 14, 25, sd + 9); urn(S, x, y, s, M, sd); S.dome(x, y - .6, 6, 2, 3, STONE_, z=13, rough=.2); S.stain(np.hypot((X - x) / 11, Y - y - 17) < 1.1, None, -.6)
    for x, ln, a in ((3800, 34, 1.7), (3851, 40, 1.4), (3860, 24, 1.9), (3888, 38, 1.7), (3946, 44, 1.5), (3952, 26, 1.1), (3972, 32, 1.8), (4032, 40, 1.5)): rootdown(S, x, f0(x) + 1, ln, a, 1.9)
    P = [(3776, 452), (3806, 449), (3836, 455), (3868, 453), (3890, 446)]; [S.dig(m & (np.hypot(X - a[0] - (b[0] - a[0]) * t / 7, (Y - a[1] - (b[1] - a[1]) * t / 7) * 1.1) < 3.6), 0, HOLLOW, 0) for a, b in zip(P, P[1:]) for t in range(8)]; S.put(6, m & (np.hypot((X - 3892) / 8, (Y - 446) / 5.4) < 1), HOLLOW, 0, over=True); S.dome(3891, 448, 5, 3, 3, Mat(.40, .020, 40, .2, (3, 3)), z=8); S.dome(3886.6, 449, 1.4, 1, 1, Mat(.66, .06, 20, 0), z=9)
    for x, y in ((3934, 424), (3985, 426), (4020, 421)): [S.rod(x + 3 * i, y + 1.4 * math.sin(i * 1.7), x + 3 * i + 3, y + 1.4 * math.sin(i * 1.7 + 1.7), 1.4, Mat(.64, .072, 24, 0), z=9, grain=False) for i in range(3)]
def sandbed(S, m):                                         # 土坑两边的黄泥：斜着叠的老沙层，夹着白泥团，烂掉的木桩
    X, Y = S.X, S.Y; w = np.mod(Y - .42 * X + 5 * wave(X, 53, 1060), 15); a = bnoise(X, Y, 71, 19, 1061) > -.05; S.stain(m & a & (w < 1.2), None, -.8); S.stain(m & a & (w > 2) & (w < 3), None, .7)
