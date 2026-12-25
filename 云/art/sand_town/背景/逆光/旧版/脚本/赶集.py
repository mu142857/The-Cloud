"""赶集路：瓜地到集市口，两屏半。  赶集.py [景] [地] [件] [--交]   赶集.py 看 cx名 …
坐标是槐树下的本地坐标；块 sand_ganji 左上角 (4040, 40)，1200×620。
  景：背景往东接的几张（老的一张不动），一块有洞的大石头把远的小集市挡过去，后头露出近的大集市
  地：main（路、车辙、干沟、两处塌口）、cliff（沟的后壁）、平地、影      件：lower（翻了的牛车、门板、歇脚石、挂东西的杆）和九件小东西"""
import sys, json; from pathlib import Path; from 铺地 import *; from 影子 import layer as shadow_layer
PX, PY, PW, PH = 4040, 40, 1200, 620; ART = CLOUD / 'art/sand_town'; OUTN = SC / 'new/陶瓦镇/sand_ganji'; OUTR = ART / '逆光/陶瓦镇/sand_ganji'
WALK = [(4, 370.0), (150, 372), (330, 356), (420, 356), (480, 372.8), (520, 384), (560, 404), (610, 407.0), (660, 410), (730, 392), (790, 372), (800, 370.5), (940, 350), (1040, 352), (1196, 367.6)]
GX, GY = [4032] + [x + PX for x, y in WALK] + [5240, 5300, 5340, 5440, 5560], [409.9] + [y + PY for x, y in WALK] + [408, 409, 409, 411, 411]
def G_(xs): xs = np.asarray(xs, float); return np.where(xs < 4040, ground(np.minimum(xs, 4032.)), np.round(np.interp(xs, GX, GY)))
def g1(x): return float(G_(np.array([float(x)]))[0])
DOOR = 412; W3 = Mat(.52, .055, 40, .3, (9, 3))
# ---------------------------------------------------------------- 地
import 新土 as XT; _plane = XT.plane
def warp(B, g):                                         # 脚下顺着坡走，越靠近镜头越平：不然车辙和笔触跟着沟弯，像布褶子
    xs = np.arange(B.x0 - 400, B.x0 + B.w + 400) + .5; k = np.exp(-(np.arange(-330, 331) / 150.) ** 2); gs = np.convolve(G_(xs), k / k.sum(), 'same')[400:400 + B.w]; gs = g + (gs - g) * sm(4040, 4140, B.xs); d = B.Y - g[None]; w = sm(0, 22, d); return np.where(d < 0, d, np.maximum(d * (1 - w) + (B.Y - gs[None]) * w, np.minimum(d, 3)))
def plane_(B, m, g, **k):
    keep = B.Y; B.Y = 405. + warp(B, g); _plane(B, m, np.full(B.w, 405.), **k); B.Y = keep
XT.plane = plane_
def ruts(B, g):                                         # 车辙：两道深的一路压过去，几道旧的岔开又并回来；沟底湿土翻出来，朝光那边一道亮棱
    X = B.X; d = warp(B, g); k0 = sm(4030, 4190, X) * (1 - .85 * np.clip(1 - np.abs(X - 4680) / 190, 0, 1) ** .5); m = B.pm
    R = [(9, 3.6, 1., 41, 3.0), (25, 4.6, 1., 43, 3.6), (16, 2.2, .55, 47, 9), (37, 4.4, .6, 53, 8)]
    for o, w, k, sd, am in R:
        c = o + am * wave(X, 310, sd) + 1.5 * wave(X, 67, sd + 1) + .7 * wave(X, 17, sd + 2); ww = w * (.75 + .35 * wave(X, 53, sd + 3) + .25 * bn(X, 0 * X, 9, 9, sd + 4)); z = d - c; a = k * k0 * np.clip(1.1 + .9 * wave(X, 140, sd + 5), .25 if k > .9 else 0, 1)
        on = m & (z >= 0) & (z < ww) & (a > .18); lab = KG.rgb2lab(B.a[on][:, :3]); lab[:, 0] = np.maximum(lab[:, 0] - (.13 + .13 * a[on]) * (1 - .45 * (z / np.maximum(ww, 1))[on]), .2); lab[:, 1] += .010; B.a[on, :3] = KG.lab2rgb(lab); B.rel['辙'] |= on
        lp = m & (z >= ww) & (z < ww + 1.3) & (a > .3) & (bn(X, B.Y, 13, 5, sd + 6) > -.35); lab = KG.rgb2lab(B.a[lp][:, :3]); lab[:, 0] = np.minimum(lab[:, 0] + .10 * a[lp], .95); B.a[lp, :3] = KG.lab2rgb(lab); B.rel['辙边'] |= lp
        up = m & (z < 0) & (z > -1.8 - 1 * bn(X, B.Y, 7, 3, sd + 7)) & (a > .45) & (bn(X, B.Y, 19, 3, sd + 8) > .1); shade(B, up, -.05)
    for x in np.arange(4110, 5236, 19.):                 # 牛蹄印：两瓣，踩在两道辙中间，有一段没一段
        r = lambda i: float(cellrand(int(x), i, 640)); x_ = x + 6 * r(1); i = int(x_) - B.x0
        if not 0 <= i < B.w or 4500 < x < 4860 or wave(np.array(x), 170, 641) < -.25: continue
        y = g[i] + 17.5 + 3 * r(2); o = m & ((np.hypot((X - x_) / 1.9, (B.Y - y) / 1.3) < 1) | (np.hypot((X - x_ - 3.6) / 1.9, (B.Y - y + .4) / 1.3) < 1)); shade(B, o, .30)
def soil_(B):
    X, Y, xs = B.X, B.Y, B.xs; g = G_(xs + .5); Gd = np.broadcast_to(g, X.shape); C = Board(B.x0, B.y0, B.w, B.h)
    lip = np.minimum(hollow(xs, 4196, 150, 122, 13, 660), hollow(xs, 5134, 128, 140, 12, 670)); near = np.where(xs < 4040, lips(xs, g), 999); lip = np.minimum(lip, near)
    D0 = np.clip(Y - Gd, 0, 999); fm, dp = bank(B, g, lip, v0=.17 + .15 * np.exp(-D0 / 30.), fall=0, cm=.88, bands_=SOLID); purple(B, fm); calm(B, fm, .48 * sm(12, 46, D0))
    # 沟底：晒裂的泥，卵石，门板的影子横在上头
    dt = (X > 4524) & (X < 4838); h_ = np.maximum(Gd - DOOR, 0); d = Y - Gd; bed = B.pm & dt
    cool = lambda z, k: (shade(B, z, k), warm_(B, z, k))
    cool(bed & (d >= 0), np.clip(h_ / 38, 0, 1) * np.clip(1 - d / 60, 0, 1) * .16); sh = h_ / 2.1; w = (2.6 + 2.2 * h_ / 38) * np.clip(np.minimum(X - 4524, 4838 - X) / 40, 0, 1) ** .6; e = bn(X, Y, 11, 3, 645) * (1 + sh / 9); band = bed & (np.abs(d - sh - w - e) < w) & (h_ > 3); cool(band, .40 + 0 * X)
    ruts(B, g)
    r = np.random.default_rng(646)
    P = sorted([(r.normal(4658, 58), r.uniform() ** 1.6) for _ in range(46)], key=lambda q: q[1])
    def st(S):
        for i, (x, u) in enumerate(P):
            if not 4562 < x < 4778: continue
            k = 1.6 + 4.6 * u * r.uniform(.6, 1) + 1.2; S.dome(x, g1(x) + 2 + 34 * u, k * 1.35, k * .8, 3.2, STN.new(L=.60 + .05 * (i % 3), h=(40, 54, 30)[i % 3]), z=4 + 6 * u, seed=i + 650, rough=.35)
    for i, (x, u) in enumerate(P): k = 2.8 + 4.6 * u; shade(B, bed & (np.hypot((X - x + 1) / (k * 1.5), (Y - g1(x) - 4 - 34 * u - k * .5) / (k * .55)) < 1), .30)
    relic(B, st, base=.42, up=.40, clip=bed & (d > 1.5), rim=lambda S: wave(S.X, 7, 652) > -.2)
    # 塌口里：左边是老路，石板上磨出两道槽；右边是谁掉的一摞碗
    if fm.any():
        hit = fm & (dp > 4)
        def old(S):
            q = np.random.default_rng(661); x = 4108.; i = 0
            while x < 4290:
                w = q.uniform(17, 31); y = 441 + 2.5 * wave(np.array(x), 90, 662) + q.uniform(-1, 1) + (5 if i == 3 else 0); S.slab(x, y, x + w - 1.6, y + q.uniform(8, 11), 6, STN.new(L=.60 + .06 * q.uniform(-1, 1), h=q.choice([36, 48, 58])), z=5, seed=i + 663, rough=1.1, k=q.uniform(-.3, .4)); x += w; i += 1
            for cx in (4171, 4214): S.dig((np.abs(S.X - cx) < 5.4) & (S.Y < 441 + 2.5 * wave(S.X, 90, 662) + 4.2 * np.sqrt(np.clip(1 - ((S.X - cx) / 5.4) ** 2, 0, 1))), 9, None, -1.6)
        relic(B, old, base=.30, up=.34, clip=hit & (X < 4400), rim=lambda S: (S.Y > 436) & (np.abs(S.X - 4190) < 46) & (wave(S.X, 11, 664) > -.3))
        def bowls(S):
            for i in range(6):
                a = .42; cx, cy = 5110 + 5.2 * i, 440 + 2.1 * i; jar(S, cx, cy, [(0, 11.5 - .3 * i), (3, 11), (6.5, 7.6), (9, 4.6), (10.4, 4.6)], CLAYJ.new(L=.60 + .05 * (i % 2), h=(40, 58, 28)[i % 3]), a - 1.57 + .1 * (i % 2), 6 + 1.1 * i, None, None, i + 670, .5, 1.6)
            jar(S, 5160, 446, [(0, 10), (3, 10), (6.5, 7), (9, 4.4), (10, 4.4)], CLAYJ.new(L=.68, h=52), 2.7, 9, lambda u, v: (u > 3) & (v < 6), HOLLOW_, 678, .5, 1.6)
            for i, (x, y, w, t) in enumerate(((5092, 452, 6, .3), (5146, 458, 5, -.4), (5174, 455, 4, .8))): S.poly([(x - w, y), (x - w * .3, y - 3), (x + w, y - 2 - 2 * t), (x + w * .5, y + 2.4)], 8, CLAYJ.new(L=.70 - .04 * i), .2)
        relic(B, bowls, base=.34, up=.36, clip=hit & (X > 4900), rim=lambda S: wave(S.X, 7, 679) > .1)
    # 沟的后壁：背着太阳，上沿晒硬的壳，底下一条条夹层
    wall = (X > 4512) & (X < 4850) & (Y >= 411 + np.round(.7 * wave(X, 37, 680))) & (Y < Gd + 2); face(C, wall, .34 - .10 * np.exp(-(Y - 411) / 5.) + .05 * bn(X, Y, 60, 30, 681) + .10 * np.exp(-(Gd - Y) / 5.), FACE, dark=.18, warm=1.1, rough=1.3, rib=.14, gain=.20, gl=((4590, 412, 452, 2, 8, 4), (4726, 412, 446, 2, 7, 3)))
    t = wall & ~KG.shift(wall, 0, 1, False); C.put(t & (wave(X, 19, 682) > -.5), RIM2)
    fl = np.zeros_like(B.a); fl[B.flat & (Y >= Gd)] = 255; return B, C, fl
def warm_(B, z, k):                                     # 黄土压暗会发绿，往红褐里拉
    z = z & (B.a[..., 3] > 0); lab = KG.rgb2lab(B.a[z][:, :3]); q = np.broadcast_to(k, z.shape)[z] * np.clip((.80 - lab[:, 0]) / .3, 0, 1); lab[:, 1] += .075 * np.minimum(q, .5); lab[:, 2] -= .02 * q; B.a[z, :3] = KG.lab2rgb(lab)
HOLLOW_ = Mat(.315, .036, 22, .2, (13, 7))
def purple_(B, fm):
    z = fm & (B.a[..., 3] > 0); lab = KG.rgb2lab(B.a[z][:, :3]); L = lab[:, 0]; T = KG.rgb2lab(np.array([[26, 7, 16], [32, 10, 18], [39, 13, 20], [45, 15, 21], [51, 17, 22]], np.uint8)[None])[0]; dk = L < .27; i = np.clip(np.round((L - .13) / .14 * 4), 0, 4).astype(int); lab[dk] = T[i[dk]]; B.a[z, :3] = KG.lab2rgb(lab)
# ---------------------------------------------------------------- 件
def grass_(S, L):
    for x, h, n, s in L: S.grass(x, g1(x) + 1, h, n, Mat(.60, .085, 66 + 9 * (s % 3), 0), s, 14, .15 * (s % 3 - 1))
def lower_():
    B = Board(PX, PY, PW, PH); X, Y = B.X, B.Y
    # 歇脚石：和路边的山一种土，坐了多少年，顶上磨平了
    ln = lambda P: np.interp(Y, [p[1] for p in P], [p[0] for p in P]) + 1.6 * bn(X * 0 + 3, Y, 9, 9, 700) + 1.2 * wave(Y, 11, 701)
    a, b = ln([(5003, 357), (4999, 361), (4992, 371), (4997, 379), (4989, 387), (4984, 396)]), ln([(5088, 357), (5092, 361), (5098, 368), (5094, 377), (5103, 386), (5108, 397)]); gr = np.broadcast_to(G_(B.xs + .5), X.shape); m = (X > a) & (X < b) & (Y >= 358) & (Y < gr + 2)
    u = (X - a) / (b - a); face(B, m, .60 - .13 * (Y - 358) / 40 + .10 * np.exp(-(Y - 358) / 4.) - .16 * np.exp(-(gr - Y) / 5.) - .10 * sm(.75, 1, u) + .06 * bn(X, Y, 21, 9, 702), seq(705, ((2, 4), (6, 11), (11, 17)), p=(.12, .30, .32, .02, .20, .04)), dark=.22, warm=.9, rough=1.2, rib=.16, gain=.24, gl=((5037, 366, 400, 1.2, 4, 4),))
    B.put(m & (Y < 359), RIM2); B.put(m & (Y < 359) & (X > 5012) & (X < 5078), RIM); lab = KG.rgb2lab(B.a[m & (Y == 359)][:, :3]); lab[:, 0] += .10; B.a[m & (Y == 359), :3] = KG.lab2rgb(lab)
    lf = m & ~KG.shift(m, 1, 0, False) & (bn(X, Y, 9, 5, 703) > -.1); B.put(lf & (Y < 392), RIM2)
    # 翻了的牛车
    def cart(S):
        W, D = W3.new(L=.60), W3.new(L=.50); y0 = 370; bot = 396
        for i, (ya, yb) in enumerate(((375, 381.6), (382.2, 388.6), (389.2, 396.5))): S.slab(4257 + i * .6, ya, 4338 - i, yb, 4, W.new(L=.60 - .03 * i, h=40 - 3 * i), z=5, seed=711 + i, rough=.4)
        S.dig((np.hypot((S.X - 4316) / 9, (S.Y - 386) / 4.6) + .3 * bn(S.X, S.Y, 5, 4, 710) < 1), 7, HOLLOW_, -1.2); S.dig((np.abs(S.X - 4283 - 2 * wave(S.Y, 5, 709)) < .8) & (S.Y > 376) & (S.Y < 389), 3, None, -1.4)      # 侧板破了个洞，裂一道
        for x in (4262, 4289, 4304, 4331): S.slab(x, 374, x + 4, 398, 5, D.new(L=.52), z=8, seed=x, rough=.3)
        for i, (p, q) in enumerate(((4254, 4283), (4284, 4309), (4310, 4340))): S.slab(p, y0, q, y0 + 5.4, 6, W.new(L=.62 + .03 * (i % 2)), z=9, seed=713 + i, rough=.15)
        S.rod(4256, 391, 4203, 404, 4, W, z=9, w1=3, seed=717); S.rod(4262, 397, 4212, 409, 4, D, z=7, w1=3, seed=718); S.rod(4206, 401, 4217, 409, 2.6, W, z=11, seed=719, grain=False)
        S.slab(4290, y0 + 4, 4302, y0 + 10, 4, D.new(L=.46), z=11, seed=720); S.rod(4296, y0 + 7, 4362, 367, 5, D, z=5, seed=721)
        cx, cy, R = 4362, 368, 29.5; q = np.hypot(S.X - cx, S.Y - cy); S.put(9 + 1.4 * np.cos((q - R + 2.6) * 1.1), (q < R) & (q > R - 5.4), W.new(L=.63)); S.stain((q < R - 4) & (q > R - 5.4), D, -.5)
        an = np.arctan2(S.Y - cy, S.X - cx); S.dig((q > R - 5.6) & (np.mod(an + .3, math.pi / 3) < .045), 2, None, -1)
        for i in range(8):
            t = .22 + i * math.pi / 4
            if i == 3: S.rod(cx + 5 * math.cos(t), cy + 5 * math.sin(t), cx + 14 * math.cos(t), cy + 14 * math.sin(t), 3, W, z=8, seed=730, w1=2, grain=False); continue      # 断了一根
            S.rod(cx + 4 * math.cos(t), cy + 4 * math.sin(t), cx + (R - 4) * math.cos(t), cy + (R - 4) * math.sin(t), 3, W.new(L=.58 + .03 * (i % 3)), z=8, seed=730 + i, grain=False)
        S.dome(cx, cy, 6.4, 6.4, 5, D.new(L=.58), z=10, seed=740); S.dome(cx, cy, 2.6, 2.6, 2, D.new(L=.42), z=14, seed=741)
        M = Mat(.72, .070, 74, .3, (5, 2)); r = np.random.default_rng(742)      # 搭在轮子上的硬草席：顶是平的
        S.slab(4340, 336, 4384, 340.6, 5, M, z=14, seed=743, rough=.1); [S.rod(x, 337, x, 340, 1, M.new(L=.60), z=18.5, grain=False) for x in np.arange(4346, 4383, 7.)]
        for x in np.arange(4340.5, 4351, 1.6): S.rod(x, 339, x - r.uniform(0, 1.6), 339 + r.uniform(8, 13), 1.5, M.new(L=.68 + r.uniform(-.06, .05)), z=13, grain=False)
        for x in np.arange(4374, 4384, 1.6): S.rod(x, 339, x + r.uniform(0, 1.6), 339 + r.uniform(5, 10), 1.5, M.new(L=.68 + r.uniform(-.06, .05)), z=13, grain=False)
        for i in range(110):                              # 撒出来的干草
            x = r.normal(4252, 19); y = g1(x) + 1 - 13 * max(0, 1 - ((x - 4252) / 32) ** 2) * r.uniform() ; t = r.normal() * .5; S.rod(x, y, x + 8 * math.cos(t), y - 5 * abs(math.sin(t)), 1.4, M.new(L=.70 + r.uniform(-.09, .06)), z=16 + i * .02, grain=False)
        grass_(S, ((4244, 9, 6, 1), (4392, 11, 7, 2), (4338, 7, 5, 3)))
    relic(B, cart, base=.32, up=.42, rim=lambda S: (S.Y < 372) | (wave(S.X, 9, 750) > .15), clip=Y < gr + 2)
    # 干沟上的旧门板：四扇，哪家的都有；底下两根撑木，一道横梁
    def doors(S):
        BM = W3.new(L=.46)
        # 沟里还靠着一扇没用上的：横着放，看得见门面，褪色的红漆、两格门心、一只门环
        RD = Mat(.56, .110, 30, .3, (7, 4)); a, b, t, q = 4627, 4666, 420, 451; S.slab(a, t, b, q, 4, RD.new(L=.50), z=3, seed=755, rough=.3); [S.dig((S.X > x0) & (S.X < x1) & (S.Y > t + 4.5) & (S.Y < q - 6), 2.4, RD.new(L=.62, C=.085, h=36), .1) for x0, x1 in ((a + 4, a + 17), (a + 21, b - 4))]; S.stain((S.X > a) & (S.X < b) & (S.Y > t) & (S.Y < q) & (bn(S.X, S.Y, 9, 5, 757) > .45), W3.new(L=.62), 0); u = np.hypot(S.X - a - 19, S.Y - t - 13); S.put(9, (u < 4) & (u > 2.2), IRON_, .9); S.put(10, u < -1, IRON_); S.dome(a + 19, t + 9, 2, 2, 2, IRON_, z=10, seed=758)
        for x, dx in ((4574, -5), (4579, 6), (4722, -6), (4729, 5)): S.rod(x + dx, g1(x + dx) + 1, x, 418, 4.4, BM.new(L=.50), z=4, seed=x)
        for x in (4577, 4726): S.slab(x - 11, 418.5, x + 11, 422, 4, BM, z=6, seed=x)
        L = ((4512, 4592, 6.4, Mat(.62, .100, 32, .3, (13, 3))), (4594, 4668, 7.6, Mat(.66, .055, 66, .3, (13, 3))), (4666, 4751, 5.6, Mat(.72, .055, 52, .3, (13, 3))), (4753, 4844, 7., Mat(.56, .085, 24, .3, (13, 3))))
        for i, (a, b, h, M) in enumerate(L):
            S.slab(a, 412, b, 412 + h, 4, M, z=8 + (i == 1), seed=760 + i, rough=.35, bev=1.); S.stain((S.X > a + 1) & (S.X < b - 1) & (S.Y > 412 + h - 2.2) & (S.Y < 412 + h) & (S.Z > 7), M.new(L=M.L - .10), -.3); S.stain((S.X > a) & (S.X < b) & (S.Y > 412) & (S.Y < 412 + h) & (S.Z > 7) & (bn(S.X, S.Y, 17, 3, 765 + i) > .42), W3.new(L=.64), .1)
            for x in (a + 2, b - 3.4): S.dig((np.abs(S.X - x) < .7) & (S.Y > 413) & (S.Y < 412 + h - 1), 2, None, -1)      # 门边的榫
        for x, yy in ((4540, 418.4), (4700, 417.6), (4802, 419)): S.rod(x, yy - 1, x, yy + 2, 1.6, IRON_, z=13, grain=False); q = np.hypot(S.X - x, S.Y - yy - 4.6); S.put(12, (q < 4) & (q > 2.3), IRON_, .8)      # 门环朝下挂着
        S.rope([(4590, 411.4), (4589, 420), (4597, 420.6), (4597, 411.4)], 0, 1.7, None, 17)
        grass_(S, ((4506, 9, 7, 4), (4850, 11, 8, 5), (4862, 7, 5, 6)))
    relic(B, doors, base=.33, up=.42, rim=lambda S: S.Y < 413.5, clip=(Y >= 412) & ((X < 4524) | (X > 4840) | True) & (Y < gr + 1) | (Y < 412) & ((X < 4512) | (X > 4842)))
    # 杆子：路上捡着的东西都挂在这儿，等人来认
    def pole(S):
        x, g = 4900, g1(4900); S.rod(x, g + 2, x + 5, g - 92, 4.6, W3.new(L=.56), z=6, w1=3.4, seed=780, wob=.8); S.rod(x - 15, g - 74, x + 23, g - 79, 3, W3.new(L=.60), z=8, seed=781); S.rod(x + 1, g - 71, x + 7, g - 82, 2, HEMP_, z=12, grain=False)
        S.dome(x + 5, g - 92, 8, 3, 3, Mat(.72, .07, 74, .3, (4, 2)), z=10, seed=782); S.dome(x + 5, g - 94.6, 4, 3.4, 4, Mat(.70, .07, 74, .3, (4, 2)), z=10, seed=783)      # 草帽
        C1 = Mat(.60, .13, 34, .2, (5, 4)); S.poly([(x - 15, g - 74), (x - 8, g - 75), (x - 7, g - 58), (x - 10, g - 54), (x - 11, g - 58), (x - 14, g - 55)], 9, C1); S.stain((S.X < x - 11) & (S.Y < g - 55) & (S.Y > g - 74), None, -.5)      # 红头巾
        for dx, l, k in ((13, 9, 0), (20, 12, 1)): S.rod(x + dx, g - 77, x + dx, g - 77 + l, 1.1, HEMP_, z=9, grain=False)
        S.dome(x + 13, g - 66, 3, 2.6, 3, Mat(.66, .09, 70, .2, (4, 3)), z=10, seed=785); S.dome(x + 13, g - 61, 4.4, 4.4, 4, Mat(.66, .09, 66, .2, (4, 3)), z=10, seed=786)      # 葫芦
        S.poly([(x + 18, g - 65), (x + 22, g - 65), (x + 23, g - 59), (x + 28, g - 57), (x + 28, g - 55), (x + 18, g - 55)], 9, Mat(.50, .06, 38, .2, (4, 3)))      # 一只鞋
        grass_(S, ((4896, 10, 7, 7), (4907, 7, 5, 8)))
    relic(B, pole, base=.34, up=.42, rim=lambda S: wave(S.Y, 9, 790) > -.4, clip=Y < gr + 2)
    from 布和厚度 import cloth, side, RED; g = g1(4900); im = B.a; k = (X > 4884) & (X < 4895) & (Y > g - 73); im[k] = 0; cloth(im, 4885 - PX, round(g - 74) - PY, 8, 20, RED, n=1.5, amp=1.8, droop=0, end=.25, psi=1., d=-1, tear=1, seed=21, hang=lambda s: -1.2 * s)      # 红头巾：搭在横杆上垂下来
    for x0, x1, y0_, y1_, d in ((4250, 4336, 366, 412, 1), (4896, 4932, 260, 400, -1)): c = im[y0_ - PY:y1_ - PY, x0 - PX:x1 - PX]; c[:] = side(c, d, .8, seed=x0)
    relic(B, lambda S: grass_(S, ((4982, 12, 8, 9), (5112, 9, 6, 10), (5104, 13, 7, 11), (4132, 9, 6, 12), (5214, 8, 6, 13), (4452, 8, 6, 14))), base=.36, up=.42, rim=lambda S: wave(S.X, 3, 791) > 0, clip=Y < gr + 1)
    return B
IRON_ = Mat(.42, .030, 30, .2, (4, 3)); HEMP_ = Mat(.68, .06, 70, 0)
from 布和厚度 import side
def props_():                                           # 九件小东西：位置大小和灰盒一样，等小东西那边画正式的再换
    J = {p['id']: p for p in json.loads((CLOUD / 'docs/砂岩星球/赶集路.json').read_text())['props']}; O = {}; ST_ = Mat(.72, .070, 74, .3, (5, 2)); SK = Mat(.74, .066, 64, .3, (5, 4))
    def mk(n, f, **k):
        p = J[n]; w, h = p['w'], p['h']; B = Board(0, 0, w, h); relic(B, lambda S: f(S, w, h), **{**dict(base=.36, up=.42, rim=lambda S: S.Y < h * .6), **k}); x_ = round(p['left']) - 6000 + PX + w / 2; O[n] = (side(B.a, -1 if x_ > 4900 else 1, 1.35 if n in ('掉在路上的木箱', '沟里的破缸', '路边的草席卷') else 1.1, seed=len(O) + 31), round(p['left']) - 6000 + PX, round(p['foot']) - h - 500 + PY + 1)
    mk('掉在路上的罐', lambda S, w, h: (jar(S, 10, 1, [(0, 5.4), (2.4, 5.4), (4, 4.6), (9, 8.6), (14, 9.4), (20, 7.6), (25, 5)], CLAYJ, 0, 6, None, None, 801, .6, 2.2), S.stain((np.abs(S.Y - 11 - .8 * wave(S.X, 7, 802)) < 1), CLAYJ.new(L=.80, C=.05, h=70), .3)))
    def tiles(S, w, h):
        for i, (x, y) in enumerate(((1, 15), (11, 15), (21, 15), (4, 10.4), (14, 10.4), (9, 5.8), (18, 6))): S.slab(x, y, x + 10, y + 4.4, 4, CLAYJ.new(L=.60 + .04 * (i % 3), h=34 + 5 * (i % 3)), z=5 + i * .3, seed=i + 805, rough=.6, k=.3 * (i % 2)); S.dig((np.hypot(S.X - x - 5, S.Y - y - 5.2) < 3) & (S.Y < y + 4.4), 3, None, -1.4)
        S.poly([(24, 9), (31, 13.6), (29, 15), (22, 11.6)], 9, CLAYJ.new(L=.68), .2)
    mk('掉在路上的瓦', tiles)
    def sack(S, w, h): S.dome(15, 18, 14, 10.5, 9, SK, z=4, seed=811, rough=.12, sq=2.5); S.dome(14, 7.4, 6, 4, 5, SK, z=8, seed=812, rough=.2); S.rod(8.6, 9.6, 20, 10.4, 2, HEMP_, z=15, grain=False); [S.rod(14 + a, 10, 14 + a * 2.6, 17 + abs(a), 1.2, SK, z=12.6, k=-.9, grain=False) for a in (-4, -1, 3)]; S.slab(17, 17, 23, 22, 1, SK.new(L=.64, C=.08, h=44), z=13, seed=813)
    mk('掉在路上的麻袋', sack)
    def bask(S, w, h):
        S.poly([(1, 4), (23, 3), (20, 23.4), (4, 23.4)], 5, ST_.new(L=.62)); X, Y = S.X, S.Y; i, j = np.floor(X / 4), np.floor(Y / 3); S.Z[S.I >= 0] += (1.6 * np.abs(np.sin((X + 2 * (j % 2)) * math.pi / 4)))[S.I >= 0]; S.dig(np.mod(Y, 3) < 1, .8, None, -.4); S.rod(1, 4.6, 23, 3.6, 3, ST_, z=9, grain=False); S.dig(np.hypot(X - 16, (Y - 16) * 1.1) < 3.6 + bn(X, Y, 3, 3, 815), 6, HOLLOW_, -1)
    mk('沟里的筐', bask)
    mk('沟里的破缸', lambda S, w, h: jar(S, 14, 1, [(0, 10), (3, 10), (5, 9), (12, 13), (18, 13.6), (26, 11), (33, 7.6)], CLAYJ.new(L=.58, C=.09, h=34), 0, 6, lambda u, v: u + .55 * v < 1.5 * wave(v, 7, 820) + .9 * wave(v, 3, 821) - 2.2, HOLLOW_, 822, .6, 2.6))
    def melon(S, w, h):
        S.dome(12, 11.4, 11.6, 9, 9, Mat(.60, .115, 132, .2, (5, 4)), z=4, seed=825, sq=2.2); u = (S.X - 12) / np.maximum(11.6 * np.sqrt(np.clip(1 - ((S.Y - 11.4) / 9) ** 2, .05, 1)), 1); S.stain((np.mod(np.arcsin(np.clip(u, -.99, .99)) * 2.4 + .3 * wave(S.Y, 5, 826) + 9, 1) < .30), Mat(.72, .08, 104, .1, (5, 4)), .1); S.rod(12, 3.4, 15, .6, 1.8, W3, z=14, grain=False)
    mk('掉在路上的瓜', melon, dark=.2, warm=3.2)
    def box(S, w, h):
        W = W3.new(L=.60); [S.slab(1, 2 + 7.8 * i, 31, 9.4 + 7.8 * i, 5, W.new(L=.58 + .035 * (i % 2)), z=5, seed=830 + i, rough=.3) for i in range(3)]; [S.slab(x, 1, x + 4.4, 25.6, 5, W.new(L=.54), z=8, seed=834 + x, rough=.2) for x in (2, 26)]; S.rope([(16, 1.4), (16, 25)], 0, 1.8, HEMP_, 12); S.rope([(13, 1), (19, 3)], 0, 1.8, HEMP_, 13); S.dig((np.hypot(S.X - 22, S.Y - 6) < .9), 3, None, -1.5)
    mk('掉在路上的木箱', box)
    def mat_(S, w, h): S.rod(7, 33.6, 9, 2, 11, ST_, z=5, seed=840, grain=False); S.rod(18, 33.6, 17, 5, 12, ST_.new(L=.66, h=66), z=7, seed=841, grain=False); X, Y = S.X, S.Y; S.stain(np.mod(Y + .12 * X, 3) < 1, None, -.45); [S.rod(a, y, b, y + .4, 1.6, HEMP_.new(L=.52, h=36), z=15, grain=False) for a, b, y in ((2.6, 13.6, 11), (12, 24, 12), (2, 13, 25), (12, 24.6, 26))]; q = np.hypot((X - 17) / 6, (Y - 5) / 2.4); S.put(16, q < 1, ST_.new(L=.56), .2); S.put(15, q < .5, HOLLOW_, -.8, over=True)
    mk('路边的草席卷', mat_)
    def rock(S, w, h): S.dome(14, 13, 13.4, 11, 8, STN.new(L=.58, h=36), z=3, seed=850, rough=.22, sq=2.4); S.dome(25, 16, 6.4, 5.4, 5, STN.new(L=.62, h=48), z=8, seed=851, rough=.3); X, Y = S.X, S.Y; S.stain(np.abs(Y - 11 - .15 * X - 1.2 * wave(X, 9, 852)) < 1.2, STN.new(L=.72, h=60), .2)
    mk('路边的石头', rock); return O
# ---------------------------------------------------------------- 影子
def shadows(B, low, O):
    o = np.zeros((B.h, B.w)); keep, DG.relief = DG.relief, SH.ZERO; T = np.zeros((PH, 1500, 4), np.uint8); T[:, 40:40 + PW] = low; T[:, 40:40 + PW][DOOR - PY - 3:, 470:812] = 0; T[330:, :][:, 40 + 470:40 + 812] = 0; BIG = ((4196, 4394, 4300), (4884, 4932, 4900), (4980, 5114, 5046)); L = [(T[:, x0 - PX + 40:x1 - PX + 40], x0, PY, cx) for x0, x1, cx in BIG] + [(a, x, y, x + a.shape[1] / 2) for a, x, y in O.values()]
    for im, x, y, cx in L:
        l = DG.Lay(1.); foot = int(g1(cx)); ox, oy = int(cx - 240), foot - 224; a = np.zeros((270, 480, 4), np.uint8); yy0 = max(oy, y); s = im[yy0 - y:max(0, oy + 270 - y)]; b = np.zeros((l.h, l.w), bool); h, w = s.shape[:2]; X0 = int(x - ox + l.off); b[yy0 - oy:yy0 - oy + h, X0:X0 + w] = s[:, :max(0, l.w - X0), 3] > 0; wl = G_(l.grid()[0][0] + ox + .5) - oy; sx = 205 + (4500 - 4300) * 0; S = DG.cast(l, b, wl, 240, sx=240 + (0 if x < 4300 else 0) + (205 - 200) + (-60 if cx > 4900 else 40)); q0 = int(ox - l.off - B.x0), oy - B.y0; p, q, r, t = max(q0[0], 0), max(q0[1], 0), min(q0[0] + l.w, B.w), min(q0[1] + l.h, B.h)
        o[q:t, p:r] = np.maximum(o[q:t, p:r], S[q - q0[1]:t - q0[1], p - q0[0]:r - q0[0]])
    DG.relief = keep; return shadow_layer(B, o)
import 定稿 as DG, 影子 as SH
# ---------------------------------------------------------------- 背景往东接
def far():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / '背景')); import 逆光 as N; N.CX1 = 5000; J = []; BG_ = N.OUT_; old = {q['名']: q for q in json.loads((BG_ / '层.json').read_text())['层']}; D = OUTN / '背景'; D.mkdir(parents=True, exist_ok=True)
    def save(n, a, x, y, base, **k): Image.fromarray(a).save(D / f'{n}.png'); J.append(dict(名=n, 接在=base, 速=k.pop('速', old[base]['速']), x=int(x), y=int(y), 宽=a.shape[1], 高=a.shape[0], **k))
    for n in ('天', '云丝', '远山', '沙尘', '光晕'):      # 平的几层：从接口倒着照一段，接口上一个像素都不差
        a = np.array(Image.open(BG_ / f'{n}.png').convert('RGBA')); q = old[n]; need = int(np.ceil(480 + (N.CX1 - N.CX0) * q['速'][0])) + 2 - a.shape[1]; save(f'{n}_东', a[:, ::-1][:, :need].copy(), a.shape[1], q['y'], n, **({'叠亮': True} if q.get('叠亮') else {}))
    def cut_(l): ys, xs = np.nonzero(l.a[..., 3]); return l.a[ys.min():, xs.min():].copy(), xs.min(), ys.min()
    S = lambda v, cx: N.sun(v, cx)
    q_, N.qiao = N.qiao, lambda *a, **k: None; N.CX1 = 4140; a = N.shachen()[0].a[old['沙尘']['y']:]; N.qiao, N.CX1 = q_, 5000; o = np.array(Image.open(BG_ / '沙尘.png').convert('RGBA')); df = (a != o).any(-1); xs = np.nonzero(df.any(0))[0]; print('去掉小集市后不一样的 x', xs.min(), xs.max(), a.shape == o.shape); save('沙尘_没有小集市', a, 0, old['沙尘']['y'], '远山', 速=old['沙尘']['速'], 说明='垫在「沙尘」底下，和它一样大，只少了小集市那座桥和楼。镜头 cx 4350→4430（小的那座正好走到大石头后头）把「沙尘」从不透明淡到全透明，小的就换成近处那座大的，往回走再淡回来')
    l = N.B('远坡'); P = lambda *a, **k: N.liang(l, *N.shan(l, *a, **k)); market(N, l, 3290, 207, S(.42, 4700), 2.55)
    P([(2930, 215), (3010, 210), (3120, 206), (3260, 205), (3420, 208), (l.w + 60, 209)], 233, S(.42, 4600), v0=.50, th=(3, 7), s=24, step=4, jag=4); a, x, y = cut_(l); save('远坡_东', a, x, y, '远坡')
    l = N.B('近坡'); arch(N, l, S(.70, 4340)); a, x, y = cut_(l); save('近坡_东', a, x, y, '近坡')
    (D / '层.json').write_text(json.dumps(dict(说明='背景往东接的几张。算法和 背景/逆光/层.json 一样：屏幕 = (x - round((cx+2060)*横), y - round((cy-181)*竖))。每一张画在「接在」那一层的后头一位（压在它上面），原来的图不用动。管到镜头 cx 5000。', 层=J), ensure_ascii=False, indent=1)); print([(q['名'], q['x'], q['宽']) for q in J])
def market(N, l, x, y, sx, k, air=.17):                 # 近的集市：同一座桥、同一座楼，大了一倍，看得见鼓、棚子上的条、挂出来的东西
    N.qiao(l, x, y, sx, k, air); w = l.win(x - 100 * k, x + 100 * k); w.a[:] = 0; X, Y = w.grid(); u, v = (X - x) / k, (Y - y) / k; D = [N.mix(G[i], air) for i in range(19)]; t = -15 - 4 * np.clip(1 - (u / 66) ** 2, 0, 1); C_ = lambda L, C, h: N.mix(lch(L, C, h), air)
    # 桥洞边一圈拱石，桥墩脚下泡黑的一截
    for c, r_ in ((-58, 6), (-42, 7.5), (-24.5, 8.6), (-4.5, 9.6), (16.5, 9.6), (36.5, 8.6), (54, 7)):
        q = np.hypot((u - c) / r_, np.minimum(v + 2, 0) / (r_ * 1.1)); an = np.arctan2(v + 2, u - c); z = (q >= 1) & (q < 1 + 2.2 / r_) & (v < -1.5); w.put(z, D[9]); w.put(z & (np.mod(an * r_ * .55, 1) < .22), D[7]); w.put((q >= 1) & (q < 1 + .7 / r_) & (v < -4), D[12])
    # 棚子：条子布，前沿一排布穗；底下摊子和人的影子
    for i, (a, ww, h) in enumerate(((-64, 8, 6), (-54, 7, 5), (-45, 9, 8), (-34, 7, 5), (-25, 9, 7), (14, 9, 8), (25, 7, 5), (34, 10, 8), (46, 7, 5), (55, 8, 6))):
        top = t - h + .8; z = (np.abs(u - a - ww / 2) < ww / 2 + 1.0) & (v > t - h - .4) & (v < t - h + 2.4); c = ((.60, .12, 30), (.78, .08, 78), (.60, .07, 120), (.82, .035, 80), (.72, .10, 54))[(i * 3) % 5]; w.put(z & (np.mod(u - a, 2.4) < 1.1), C_(c[0] - .16, c[1], c[2])); w.put((np.abs(u - a - ww / 2) < ww / 2 + 1.0) & (v >= t - h + 2.4) & (v < t - h + 3.3) & (np.mod(u - a, 1.6) < 1.0), C_(*c))
        for j_, (p, hh) in enumerate(((1.6, 3.2), (4.2, 2.6), (6.2, 3.4))):
            if p > ww - 1 or (i + j_) % 3 == 2: continue
            q = (np.abs(u - a - p) < .75) & (v > t - hh) & (v < t); w.put(q, D[3]); w.put(np.hypot(u - a - p, v - t + hh) < .8, D[(5, 7)[j_ % 2]])
        w.put((np.abs(u - a - .3) < .22) | (np.abs(u - a - ww + .3) < .22), D[4]) if False else None
    # 楼上的鼓，两层檐口，窗，靠楼的长梯
    a = -6; du, dv = u - a, v + 56.; z = (np.abs(du) < 5) & (v > -61) & (v < -52.6); w.a[z & (np.hypot(du, dv) < 3.2)] = 0
    body = (np.abs(du) < 4.6) & (np.abs(dv) < 3.3 - .055 * du ** 2); w.put(body, C_(.47, .12, 30)); w.put(body & (dv < -1.4), C_(.60, .13, 34)); w.put(body & (np.abs(du) > 3.7), C_(.84, .05, 76)); w.put(body & (np.abs(np.abs(du) - 3.1) < .3) & (np.mod(dv, 1.2) < .6), C_(.82, .08, 74)); [w.put((np.abs(du - sg * (2.2 + .35 * (v + 53))) < .4) & (v > -53.4) & (v < -51), D[5]) for sg in (-1, 1)]      # 横着架的红漆大鼓
    lx = 1 - .02 * (v + 40); w.put((np.abs(np.abs(u - a - 8.6) - 1.0) < .22) & (v > -50) & (v < t), D[5]); w.put((np.abs(u - a - 8.6) < 1.0) & (np.mod(v, 2.) < .42) & (v > -50) & (v < t), D[5])
    # 拉旗的绳子，从楼顶斜下去
    for (x0, y0), (x1, y1), n in (((2, -52), (62, -27), 19), ((-14, -52), (-63.5, -26), 15)):
        s_ = np.clip((u - x0) / (x1 - x0), 0, 1); yy = y0 + (y1 - y0) * s_ + 5.5 * 4 * s_ * (1 - s_) * .5; on = (s_ > 0) & (s_ < 1); w.put(on & (np.abs(v - yy) < .24), D[7]); f = np.mod(s_ * n, 1); hh = 2.7 * (1 - np.abs(f - .5) / .36); z = on & (hh > 0) & (v > yy) & (v < yy + hh); ii = np.floor(s_ * n).astype(int)
        for j_, c in enumerate(((.66, .12, 32), (.84, .07, 80), (.72, .10, 56), (.86, .03, 80), (.62, .06, 118))): w.put(z & (ii % 5 == j_), C_(*c))
    for px in (62, -63.5): w.put((np.abs(u - px) < .35) & (v > -27.5) & (v < t), D[5])
    # 吊在桥外头的筐和布
    for c, ln in ((-50.5, 7), (-15, 9), (6, 6), (27, 11), (45.5, 5)): z = (np.abs(u - c) < .22) & (v > t) & (v < t + ln); w.put(z, D[6]); w.put((np.abs(u - c) < 1.7 - .25 * (v - t - ln)) & (v > t + ln) & (v < t + ln + 2.6), D[5]); w.put((np.abs(u - c) < 1.7) & (np.abs(v - t - ln - .2) < .25), N.mix(RIM2, air))
    l.lay(w)
def arch(N, l, sx):                                     # 路边那块有洞的大石头：走过去的时候，太阳正好从洞里照过来
    x0 = 4484; P = [(x0, 214), (x0 + 24, 190), (x0 + 40, 150), (x0 + 56, 112), (x0 + 84, 97), (x0 + 130, 93), (x0 + 176, 98), (x0 + 214, 112), (x0 + 240, 134), (x0 + 262, 168), (x0 + 296, 194), (x0 + 350, 210)]
    w, e, hot, rim, air = N.shan(l, P, 241, sx, v0=.32, near=.34, air=.17, th=(2, 30), s=30, fold=9., jag=10, step=9, R=110, side=.15, cap=9, cut=9., rim=.22, dip=.10); f = w.a.copy(); N.liang(l, w, e, hot, rim, air)
    X, Y = l.grid(); c = x0 + 138 + 5 * wave(Y, 31, 243); u = (X - c) / (43 + 4 * wave(Y, 17, 244) + 2 * wave(Y, 6, 245)); top = 131 + 5 * wave(X, 29, 246) + 2 * wave(X, 9, 247); hole = (np.abs(u) < 1) & (Y > top + 26 * np.abs(u) ** 3) & (Y < 215); on = l.a[..., 3] > 0; r = hole & on; l.a[r] = 0
    m = l.a[..., 3] > 0; ed = m & (KG.shift(r, 0, -1, False) | KG.shift(r, 1, 0, False) | KG.shift(r, -1, 0, False)); l.put(ed & (Y < 200) & (bn(X, Y, 9, 7, 248) > -.45), N.mix(RIM2, .05)); N.liang(l, *N.shan(l, [(4590, 220), (4640, 214), (4760, 211), (4900, 213), (l.w + 60, 214)], 251, sx, v0=.24, near=.26, air=.05, th=(4, 9), s=40, fold=2., jag=4, dip=.0))
# ---------------------------------------------------------------- 看
def screen(cx, foot, D, octo=True, px=None):
    cy = int(foot - 224); im = np.zeros((270, 480, 4), np.uint8); im[..., 3] = 255; im = Image.fromarray(im); H_ = ART / '背景/逆光'; old = json.loads((H_ / '层.json').read_text())['层']; new = json.loads((D / '背景/层.json').read_text())['层']
    def lay(p, q):
        nonlocal im
        t = Image.open(p).convert('RGBA'); f = 1 - float(np.clip((cx - 4350) / 80, 0, 1)) if q['名'] == '沙尘' else 1; f < 1 and t.putalpha(t.getchannel('A').point(lambda v: round(v * f))); C_ = Image.new('RGBA', (480, 270)); C_.paste(t, (q['x'] - round((cx + 2060) * q['速'][0]), q['y'] - round((cy - 181) * q['速'][1])))
        if q.get('叠亮'): A, T = np.array(im), np.array(C_); m = T[..., 3] > 0; A[m, :3] = np.minimum(255, A[m, :3].astype(int) + T[m, :3]); im = Image.fromarray(A)
        else: im.alpha_composite(C_)
    for q in old: lay(H_ / f"{q['名']}.png", q); [lay(D / f"背景/{n['名']}.png", n) for n in new if n['接在'] == q['名']]
    bgd = np.array(im); T_ = lambda p, x, y: p.exists() and im.alpha_composite(big(Image.open(p).convert('RGBA'), x - cx, y - cy))
    AR_ = CLOUD.parent / 'cloud_steam/art/areas'; Q = ART / '逆光/陶瓦镇/sand_tukeng'; LW = Image.fromarray(DG.backlit(rgba(ART / '陶瓦镇/sand_tukeng/lower.png'), 560, bounce=1.15)) if (ART / '陶瓦镇/sand_tukeng/lower.png').exists() else None
    T_(Q / 'cliff.png', 3100, 220); LW and im.alpha_composite(big(LW, 3100 - cx, 220 - cy)); T_(Q / 'main.png', 3100, 220)
    for n in ('cliff', 'lower', 'main'): T_(AR_ / f'sand_ji_s1/{n}.png', 5240, -292)
    T_(D / '东头_接长.png', 5240, 340)
    for n in ('cliff', 'main', '影', 'lower'): T_(D / f'{n}.png', PX, PY)
    J = json.loads((D / 'props/位置.json').read_text()); [T_(D / f'props/{n}.png', *v) for n, v in J.items()]
    if octo:
        px = px or cx + 200; l = DG.Lay(0); fy_ = foot - cy; o = DG.octo_lit(); l.paste(o, px - cx - 48, fy_ - 60); wl = G_(np.arange(480.) + cx + .5) - cy; keep, DG.relief = DG.relief, SH.ZERO; s = DG.cast(l, l.a[..., 3] > 0, wl, px - cx, sx=205); DG.relief = keep; A = np.array(im); d = np.mgrid[0:270, 0:480][0] - wl[None]; lab = KG.rgb2lab(A[..., :3]); k = (s > .1) & (d >= 0) & (not on_plat(px, foot)); lab[k, 0] = lab[k, 0] * (1 - .62 * np.round(s[k] * 5) / 5); lab[k, 1] += .008; A[k, :3] = KG.lab2rgb(lab)[k]; im = Image.fromarray(A); im.alpha_composite(big(Image.fromarray(o), int(px - cx - 48), int(fy_ - 60)))
    a = np.array(im); hole = int((a[..., :3].sum(-1) == 0).sum()); return a[..., :3], hole
def on_plat(px, foot): return abs(g1(px) - foot) > 6
def big(t, x, y): C_ = Image.new('RGBA', (480, 270)); C_.paste(t, (int(x), int(y))); return C_
if __name__ == '__main__':
    A = sys.argv[1:]; OUTN.mkdir(parents=True, exist_ok=True); (OUTN / 'props').mkdir(exist_ok=True)
    if '景' in A: far()
    if '件' in A:
        q = lower_(); Image.fromarray(q.a).save(OUTN / 'lower.png'); O = props_(); [Image.fromarray(a).save(OUTN / f'props/{n}.png') for n, (a, x, y) in O.items()]; (OUTN / 'props/位置.json').write_text(json.dumps({n: [int(x), int(y)] for n, (a, x, y) in O.items()}, ensure_ascii=False))
    if '地' in A:
        B, C, fl = soil_(Board(PX - 40, PY, PW + 280, PH)); J = json.loads((OUTN / 'props/位置.json').read_text()); O = {n: (rgba(OUTN / f'props/{n}.png'), *v) for n, v in J.items()}; s = shadows(B, rgba(OUTN / 'lower.png'), O)
        for n, a in (('main', B.a), ('cliff', C.a), ('平地', fl), ('影', s)): Image.fromarray(a[:, 40:40 + PW]).save(OUTN / f'{n}.png'); n == 'main' and Image.fromarray(a[300:, 40 + PW:]).save(OUTN / '东头_接长.png')
    if '查' in A:
        D = OUTR; a = {n: rgba(D / f'{n}.png') for n in ('main', 'cliff', 'lower', '影', '平地')}; print('尺寸', {n: q.shape[:2] for n, q in a.items()}, '半透明', [n for n, q in a.items() if set(np.unique(q[..., 3])) - {0, 255}]); xs = np.arange(PW) + PX + .5; g = G_(xs) - PY; top = (a['main'][..., 3] > 0).argmax(0); print('地面线差', (top - g).min(), (top - g).max())
        for n, x0, x1, y in (('门板', 4512, 4844, 412), ('车板', 4254, 4340, 370), ('车轮上', 4340, 4384, 336), ('歇脚石', 5000, 5090, 358)): q = a['lower'][:, x0 - PX:x1 - PX, 3] > 0; q = q[y - PY - 2:]; t = q.argmax(0) - 2; print(n, '差', t.min(), t.max(), '空列', int((~q.any(0)).sum()), '高出一格以上的列', int((t < -1).sum()))
        m = a['main'][..., 3] > 0; u = np.arange(PH)[:, None] >= g[None]; print('地里漏的像素', int((u & ~m).sum()), '；沟里门板下到地面之间漏的', int(((np.arange(PH)[:, None] >= 413 - PY) & ~u & ~(a['cliff'][..., 3] > 0) & ~(a['lower'][..., 3] > 0) & (np.arange(PW)[None] > 480) & (np.arange(PW)[None] < 800)).sum()))
        L = rgba(ART / '逆光/陶瓦镇/sand_tukeng/main.png'); A1, B1 = L[190:560, -1, :3].astype(float), a['main'][370:740, 0, :3].astype(float); n = min(len(A1), len(B1)); d = lambda p, q: np.abs(p[:n] - q[:n]).mean(); print('瓜地接缝色差', round(d(A1, B1), 1), '旁边', round(d(L[190:560, -2, :3].astype(float), A1), 1)); E_ = rgba(D / '东头_接长.png'); print('东头接缝', round(np.abs(E_[80:, 0, :3].astype(float) - a['main'][380:, -1, :3]).mean(), 1), E_.shape)
    if '看' in A:
        L = []; (SC / 'k').mkdir(exist_ok=True)
        for v in A[A.index('看') + 1:]: x, *f = (float(t) for t in v.split(',')); foot = f[0] if f else g1(x); a, h = screen(int(x) - 200, foot, OUTN); L.append(a); Image.fromarray(a).save(SC / f'k/赶_{int(x)}.png'); report(v, a); h and print('  全黑像素', h)
        c = 2 if len(L) > 1 else 1; W = Image.new('RGB', (c * 964, -(-len(L) // c) * 544)); [W.paste(Image.fromarray(a).resize((960, 540), 0), (i % c * 964, i // c * 544)) for i, a in enumerate(L)]; W.save(SC / 'k/拼.png')
