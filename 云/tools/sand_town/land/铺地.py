"""铺全镇：main（走的地面、切开的土）和 cliff 层里地下、河沟、土坑的后墙。soil(B) 返回 {'main','cliff','光柱','平地'}，坐标是本地坐标。
每段埋什么照 docs/一百遍/地面_每段讲什么.md。洞里每一段有一处亮的来源：西口、两架梯子的井、老窑的通风井、三盏灯、东头的老井。"""
from 试三屏 import *; import 试三屏 as T3; import 梯和树 as TS; T3.CX, T3.NC = -1262, 9; import 镇 as ZH; from 背崖 import put_ya, YA
from 剖面二 import bones, cellar as tomb, footing, paving; from 地下 import oldkiln
BEAMS = ((834, 402, 17), (1334, 400, 17), (2032, 508, 20)); LAMPS = ((1662, 34, .9), (2352, 36, 1.), (2716, 27, .75))      # 光柱：井口 x、从哪一行开始、半宽；灯：x、离地多高、多亮
WOODU = Mat(.50, .055, 40, .3, (9, 3)); BRICKU = Mat(.60, .090, 36, .3, (4, 3))
CAVEQ = seq(57, ((5, 8), (11, 18), (20, 30)), p=QUIET)
PITB = seq(77, ((3, 6), (10, 16), (20, 32)), p=(.25, .27, .10, .17, .17, .04))
def fy(x): return float(np.round(cavef(np.array(float(x)))))
def gy(x): return float(ground(np.array([float(x)]))[0])
def roof(X, Gd): return np.maximum(roof2(X), np.where((X > 3236) | (X < 0), np.maximum(Gd + 11, surf(X) + 8), Gd + 24 + 3 * wave(X, 31, 500) + 1.5 * wave(X, 9, 501)))
def light(X, Y):                                        # 洞里这一点有多亮，0～1
    L = .95 * np.exp(-np.clip(X + 100, 0, 999) / 62.) + 0 * Y
    for x, y0, w in BEAMS: q = X - x - (Y - y0) * SL; L = np.maximum(L, np.exp(-(q / 42.) ** 2) * sm(y0 - 8, y0 + 16, Y))
    for x, h, k in LAMPS: d = np.hypot(X - x, (Y - fy(x) + h) * 1.1); L = np.maximum(L, k * (np.exp(-(d / 36) ** 2) + .58 * np.exp(-d / 56.)))
    return np.clip(L, 0, 1)
def lips(xs, g):                                        # 每一列的平地断在脚下多深
    L = np.full(xs.shape, 999.); w = 3 * wave(xs, 47, 510) + 1.6 * wave(xs, 13, 511) + .8 * wave(xs, 5, 512); s = np.round(13 + w); st = (xs > -12) & (xs < 1770) | (xs > 3056) & (xs < 3122); L = np.where(st, s, L); L = np.where((xs >= 1770) & (xs < 2600), np.round(6 + .7 * w), L); L = np.where((xs >= 2600) & (xs <= 3056), 3, L); L = np.where((xs >= -480) & (xs <= -12) | (xs >= 3122) & (xs <= 3764), 3 + np.round(.4 * w), L)
    o = np.minimum(np.minimum(hollow(xs, -1560, 168, 146, 13), hollow(xs, -1258, 92, 100, 15, 170)), np.where(xs > 3764, np.interp(xs, [3764, 3786, 3850, 3925, 3965, 4010], [6, 13, 16, 19, 34, 84]) + w + 1.6 * np.round(1.5 * wave(xs, 23, 515)), 999)); edge = np.where(xs < 0, np.clip(np.abs(xs + 480) / 1.6, 0, 80), 99) + 9 + w; return np.where((xs < -480) | (xs > 3764), np.minimum(o, np.where(edge < 70, np.round(edge), 999)), L)
def soil(B):
    X, Y = B.X, B.Y; xs = B.xs; g = ground(xs + .5); Gd = np.broadcast_to(g, X.shape); F = np.round(cavef(X)); R = np.round(roof(X, Gd)); tun = (X > -114) & (X < 3298)
    hol = tun & (Y >= R) & (Y < F) & (Y > Gd + 3); hol |= (X > DOME[0]) & (X < DOME[1]) & (Y > domey(X)) & (Y < F); hol |= (np.abs(X - VENT) < 11) & (Y > Gd + 5) & (Y < 520); hol |= (np.abs(X - 830) < 11.2) & (Y > Gd + 4) & (Y < F); hol |= (np.abs(X - 1330) < 11.2) & (Y >= Gd) & (Y < F); C = Board(B.x0, B.y0, B.w, B.h); A = np.zeros((B.h, B.w, 4), np.uint8); L = light(X, Y); sol = (Y >= Gd) & ~hol
    if sol.any():
        up = sol & (~tun | (Y < F)); lip = lips(xs, g); D0 = np.clip(Y - Gd, 0, 999); vs = .17 + .15 * np.exp(-D0 / 30.) - .075 * tun * sm(16, 50, D0); fm, dp = bank(B, g, lip, v0=vs, fall=0, cm=.88, bands_=SOLID); purple(B, fm); B.a[~up] = 0; B.flat &= up; near_ = np.where(tun & (R > Gd), np.clip(R - Y, 0, 99), 99.); shade(B, up & (near_ < 8 + 3 * bn(X, Y, 17, 7, 513)), .16); shade(B, up & (near_ < 3.5), .16)
        for x, y0, w in BEAMS: z = up & (Y > y0) & ((np.abs(np.abs(X - x + 4) - 12.5) < 1.6)); B.put(z & (Y < y0 + 30 + 9 * wave(X, 3, 514)) & (X > x), G[12])      # 井壁朝光那一侧
        fl = tun & (Y >= F); dd = Y - F; ze = sm(2640, 2950, X); th = 15 + 11 * ze + (4 + ze) * wave(X, 31, 234) + 2 * (1 - ze) * wave(X, 9, 235); pool = np.zeros(X.shape)
        for x, y0, w in BEAMS: cx = x + (fy(x + 50) - y0) * SL; pool = np.maximum(pool, 1.75 - (((X - cx - dd * .4) / (w * 2.3)) ** 2 + ((dd - 5) / 10.) ** 2 + .8 * bn(X, Y, 9, 3.5, 232)))
        lamp = np.zeros(X.shape)
        for x, h, k in LAMPS: lamp = np.maximum(lamp, k * 1.15 - (((X - x - 4) / 31.) ** 2 + ((dd - 3) / 7.) ** 2 + .6 * bn(X, Y, 9, 3.5, 233)) * .6)
        pool = np.maximum(pool, 1.5 - ((X + 114) / 46.) ** 2 - ((dd - 4) / 10.) ** 2 - .6 * bn(X, Y, 11, 3.5, 236)); n = fb(X, Y, 40, 5, 233); q = .21 - .04 * sm(2700, 2950, X) + .22 * L * np.clip(1 - dd / 30, 0, 1) + .11 * n - .003 * dd + .07 * (dd < 2); q = np.where(pool > .15, np.maximum(q, .40 + .16 * n), q); q = np.where(pool > .55, .62 + .16 * n, q); q = np.where(pool > .95, .90 + .14 * n - .014 * dd, q); face(B, fl & (dd >= th), .10 - .0004 * dd, SOLID, dark=.16, warm=.6, gain=.14, cm=.96); B.idx(fl & (dd < th), q, G, 1); shade(B, fl & (dd >= th) & (dd < th + 2), .3)
        # 洞外两头的深处：和洞底下同一套土，交界画成一道斜的断层
        xw, xe = -114 - .42 * (Y - 562) + 5 * wave(Y, 31, 602) + 1.5 * wave(Y, 7, 603), 3300 + .40 * (Y - 640) + 5 * wave(Y, 37, 604) + 1.5 * wave(Y, 7, 605); od = (B.a[..., 3] > 0) & (Y > Gd + 12) & ((X <= -114) & (X > xw) & (Y > 566) | (X >= 3298) & (X < xe) & (Y > 642)); face(B, od, .10 - .0004 * (Y - 560) * (X < 0) - .0004 * (Y - 630) * (X > 0), SOLID, dark=.16, warm=.6, gain=.14, cm=.96); calm(B, od, .6 + 0 * X)
        for e_, a_ in ((xw, X < 0), (xe, X > 3200)): shade(B, (B.a[..., 3] > 0) & a_ & (np.abs(X - e_) < 1.1) & (Y > Gd + 12) & (Y > 566) & (bn(X, Y, 19, 17, 606) > -.1), .26)
        calm(B, up & fm & tun, .60 * sm(20, 58, Y - Gd)); calm(B, sol & fm & ~tun & ~od & (X > -700), .48 * sm(12, 46, Y - Gd)); calm(B, fl & (dd >= th), .6 + 0 * X); rubble(B, up & fm & tun & (Y > Gd + 24) | fl & (dd >= th + 3) | od | sol & fm & ~tun & (X > 3300) & (Y > 440))      # 洞上洞下的土都安静下来，让洞里抢眼
        LP = KG.ramp([(.26, .050, 20), (.40, .080, 30), (.54, .105, 42), (.68, .110, 54), (.80, .095, 66)], 9); z = fl & (dd < th) & (lamp > .12); B.idx(z, np.clip(lamp, 0, 1.05) * .80 + .12 * n - .012 * dd, LP, 1)
        crumbs(B, fl & (dd < th), F); buried(B, up & fm, dp, g, R); stairs(B); water(B, g)
    if hol.any(): cave_wall(C, hol, L, F, R, A)
    if B.x0 < 10 and B.x0 + B.w > -480: river(C, Gd)
    if B.x0 < 3790 and B.x0 + B.w > 3095: pit(C, Gd)
    if B.x0 < 3320 and B.x0 + B.w > 2950: east(B, C, A)
    if B.x0 < 3320 and B.x0 + B.w > 2950: lab = KG.rgb2lab(B.a[..., :3]); w_ = (X > 3262) & (X < 3298) & (Y > F + 3) & (Y < F + 26) & (B.a[..., 3] > 0) & (lab[..., 0] > .33); B.idx(w_, .19 + .05 * bn(X, Y, 13, 4, 607), G, 1)      # 洞东头地底下露的一角浅土，压回去
    shards_(B, sol & (~tun | (Y < F)))
    gap = (X > 2950) & (X < 3310) & (Y >= Gd + 2) & (B.a[..., 3] == 0) & (C.a[..., 3] == 0); C.put(gap, G[1])      # 两张拼的地方差一两个像素，补成暗的
    fl_ = np.zeros_like(B.a); fl_[B.flat] = 255; out = {'main': B.a, 'cliff': C.a, '光柱': A, '平地': fl_}
    if B.x0 < -720 and hasattr(B, 'pm'): import 影子 as SH; d_ = Y - Gd; ln_ = np.where((X > -1545) & (X < -1290), 44., 20.); out['影'] = SH.layer(B, TS.west_shadow(B), np.clip((d_ - 2) / ln_, 0, 1))
    return out
def purple(B, fm):                                      # 露天塌口里最暗的地方：偏紫的暗褐，和影子同一套，不要血红。#1a0710～#331116 五档
    w = np.maximum(1 - sm(-560, -480, B.X), sm(3790, 3880, B.X)) * (1 - sm(450, 500, B.Y)); z = fm & (B.a[..., 3] > 0) & (w > .02)
    if not z.any(): return
    lab = KG.rgb2lab(B.a[z][:, :3]); L = lab[:, 0]; T = KG.rgb2lab(np.array([[26, 7, 16], [32, 10, 18], [39, 13, 20], [45, 15, 21], [51, 17, 22]], np.uint8)[None])[0]; dk = L < .27; i = np.clip(np.round((L - .13) / .14 * 4), 0, 4).astype(int); out = lab.copy(); out[dk] = T[i[dk]]
    k = np.clip((.40 - L) / .13, 0, 1)[:, None] * .7; md = ~dk; out[md, 1:] = (lab[:, 1:] * (1 - k) + k * np.array([.040, .010]))[md]; w = w[z][:, None]; B.a[z, :3] = KG.lab2rgb(lab * (1 - w) + out * w)
def calm(B, m, k):                                      # 浅的夹层往下压：比 .25 亮的部分收掉 k 成
    m = m & (B.a[..., 3] > 0)
    if m.any(): lab = KG.rgb2lab(B.a[m][:, :3]); q = np.broadcast_to(k, m.shape)[m]; lab[:, 0] -= q * np.maximum(lab[:, 0] - .27, 0); lab[:, 0] += .022 * q; q = np.clip(q * 1.25, 0, 1)[:, None] * .5; lab[:, 1:] = lab[:, 1:] * (1 - q) + q * np.array([.036, .012]); B.a[m, :3] = KG.lab2rgb(lab)
def rubble(B, m):                                       # 断层：不是一刀直缝，是一道斜着的碎带，挤碎的小石块有亮有暗，裂口时有时无
    X, Y = B.X, B.Y; near = geo(X, Y)[1]; w = 1.5 + 2.2 * bn(X, Y, 23, 31, 860); z = m & (near < w); c = bn(X, Y, 5, 3.2, 861); lab = KG.rgb2lab(B.a[z][:, :3]); lab[:, 0] += np.where(c[z] > .30, .050, np.where(c[z] < -.25, -.050, 0)); B.a[z, :3] = KG.lab2rgb(lab)
    shade(B, m & (near < .8) & (bn(X, Y, 9, 14, 862) > .05), .20)
def crumbs(B, m, F):                                    # 洞地上掉的渣
    for x in np.arange(math.floor(B.x0 / 23.) * 23, B.x0 + B.w, 23):
        r = lambda i: float(cellrand(int(x // 23), i, 520)); x_ = x + 20 * r(1); i = int(x_) - B.x0
        if r(2) > .5 or not 0 <= i < B.w: continue
        y = F[0, i] + 3 + 9 * r(3); w = 1.4 + 2.4 * r(4); o = m & (((B.X - x_) / (w * 1.4)) ** 2 + ((B.Y - y) / (w * .7)) ** 2 < 1); B.put(o, G[3]); B.put(o & ~KG.shift(o, 0, 1, False), G[7])
# ---------------------------------------------------------------- 土里埋的，一个地方一件
def buried(B, m, dp, g, R):
    X, Y = B.X, B.Y; on = lambda a, b: B.x0 < b and B.x0 + B.w > a; hit = m & (dp > 3)
    if on(-1840, -760): west_things(B, m, dp, None)
    if on(20, 200):                                     # 三口腌菜缸，两口的盖子磨亮了，一口的盖子长了草
        def f(S): [jar(S, x, gy(x) + 11, [(a * s, b * s) for a, b in ((0, 8), (2.4, 8), (4, 6.6), (9, 12), (16, 13.4), (24, 11), (30, 6))], M, 0, 6, None, None, i, .55, 2.2) for i, (x, s, M) in enumerate(((58, .95, CLAYJ), (95, .82, CLAYJ.new(L=.72, C=.075, h=60)), (133, 1.02, CLAYJ.new(L=.58, C=.09, h=34))))]
        relic(B, f, base=.27, up=.26, clip=(X > 0) & (Y > gy(95) + 9))
        for x, w, k in ((58, 10, 1), (95, 9, 1), (133, 10, 0)):
            y = gy(x) + 8; o = (np.abs(X - x) < w) & (np.abs(Y - y - .5) < 2.2 - .9 * ((X - x) / w) ** 2); B.idx(o, (.86 if k else .46) - .10 * (Y - y) + .05 * bn(X, Y, 7, 2, 530), G); B.put(o & (np.abs(X - x) < 1.5) & (Y < y), G[17 if k else 8])
            if not k: [B.put((np.round(X) == round(x + d + (t * s_ * .3))) & (Y == y - 2 - t), G[(6, 7, 9)[t % 3]]) for d, s_, h in ((-6, -1, 5), (-3, 0, 7), (0, 1, 4), (4, 1, 6), (6, 0, 4)) for t in range(h)]
    if on(200, 450):                                    # 倒面汤的管子裂了一道缝，草根全往那儿长
        def f(S):
            for i in range(7): x = 226 + 28 * i; y = 422 + .035 * (x - 226) + (1.4 if i > 3 else 0); S.rod(x, y, x + 28, y + 1, 8, CLAYJ.new(L=.62, C=.08), z=8, seed=i, grain=False); S.rod(x - 1, y, x + 3, y, 10.6, CLAYJ.new(L=.68, C=.08), z=9, seed=i, grain=False)
        relic(B, f, base=.27, up=.30, clip=hit); ck = hit & (np.abs(X - 338 - 2.2 * wave(Y, 5, 531)) < 1) & (np.abs(Y - 426) < 5); B.put(ck, G[0]); w_ = hit & (np.hypot((X - 340) / 26, (Y - 436) / 13) + .35 * bn(X, Y, 11, 7, 532) < 1) & (Y > 429); shade(B, w_, .22)
        relic(B, lambda S: [rootline(S, x, 410, ln, a, 1.8, s, z=12) for x, ln, a, s in ((296, 44, .38, 1), (312, 32, .62, 2), (331, 18, 1.2, 3), (352, 20, 2.0, 4), (372, 36, 2.6, 5), (390, 52, 2.75, 6))], base=.40, up=.25, clip=hit)
    if on(470, 640):                                    # 槐树的根绕过一块大石头，钻穿窖顶
        relic(B, lambda S: S.dome(560, 427, 17, 10, 7, STN, z=5, seed=4, rough=.25), base=.30, up=.36, clip=hit)
        relic(B, lambda S: ([S.rod(*a, *b, w, ROOT.new(L=.56), z=12, w1=w1, seed=int(a[0]), wob=.6, grain=False) for a, b, w, w1 in (((548, 402), (538, 418), 7, 5.6), ((538, 418), (541, 434), 5.6, 4.6), ((541, 434), (550, 452), 4.6, 3.6), ((568, 402), (581, 416), 6.4, 5), ((581, 416), (580, 436), 5, 4), ((580, 436), (571, 454), 4, 3), ((538, 418), (512, 429), 4, 2.4), ((512, 429), (490, 432), 2.4, 1.2), ((581, 416), (608, 424), 3.6, 2), ((608, 424), (630, 431), 2, 1))]), base=.32, up=.30, clip=m | (B.flat & (Y > gy(560) + 3)))
    if on(730, 880):                                    # 从窖里扛上来的泥，梯子口踩成一层
        D = Y - g[None]; h = 7.5 * np.clip((X - 748) / 60, 0, 1) ** .7 * np.clip((874 - X) / 34, 0, 1) ** .7 + 1.1 * wave(X, 13, 533); z = (D >= 2) & (D < h) & (B.a[..., 3] > 0); B.idx(z, .66 - .06 * D + .16 * bn(X, Y, 17, 4, 534), KG.ramp([(.30, .062, 14), (.46, .070, 18), (.60, .066, 24), (.76, .055, 36)], 8), 1)
    if on(1080, 1210):                                  # 木板围着的一坑泥，一层软泥一层草
        q = (B.a[..., 3] > 0) & (X > 1098) & (X < 1192) & (Y > gy(1140) + 5) & (Y < gy(1140) + 33 + 2 * wave(X, 23, 535)); d = Y - gy(1140) - 5; TM = KG.ramp([(.24, .050, 22), (.36, .056, 28), (.48, .054, 36), (.62, .048, 50)], 9); sg = 3.4 * np.cos((X - 1145) / 47. * 1.45) + 1.2 * wave(X, 19, 537); d = d - sg; B.idx(q, .70 - .021 * d + .20 * bn(X, Y, 37, 6, 538) + .10 * bn(X, Y, 11, 3, 539), TM, 2); B.put(q & (d < 0), G[1]); B.put(q & (d >= 0) & (d < 1.2) & (bn(X, Y, 23, 3, 536) > -.2), G[11]); B.put(q & (np.abs(np.abs(X - 1145) - 46) < 1.6 + bn(X, Y, 5, 9, 535)), G[1])
        for y_, a0, a1, sd in ((12, 1100, 1172, 1), (21, 1122, 1191, 2)):
            for i in range(26): c_ = lambda k: float(cellrand(i, k, 680 + sd)); x_, yy_ = a0 + (a1 - a0) * c_(1), gy(1140) + y_ + 2.2 * wave(np.array(a0 + (a1 - a0) * c_(1)), 41, 690 + sd) + 3 * (c_(2) - .5); ln_ = 2 + 5 * c_(3); t_ = (c_(4) - .5) * .9; B.put(q & (np.abs(X - x_) < ln_ / 2) & (np.abs(Y - yy_ - (X - x_) * t_) < .6), G[9 + int(5 * c_(5))])
        relic(B, lambda S: ([S.rod(x, gy(x) + 2, x, gy(x) + 42, 5, WOODU.new(L=.58), z=13, seed=int(x)) for x in (1096, 1194)], [S.slab(a, gy(1140) + 34 + (i % 2), b, gy(1140) + 38, 3, WOODU, z=9, seed=i) for i, (a, b) in enumerate(((1097, 1128), (1129, 1166), (1167, 1193)))]), base=.27, up=.32)
    if on(1210, 1300):                                  # 天天在这儿冲牛，水渗下去，一直洇到底下的窖
        w_ = 13 + 9 * sm(402, 440, Y) + 5 * wave(Y, 17, 540); z = (B.a[..., 3] > 0) & (np.abs(X - 1254 - 4 * wave(Y, 23, 541)) + 5 * bn(X, Y, 9, 9, 542) < w_) & (Y > gy(1254) + 9 + 4 * wave(X, 9, 546)) & (Y < R); shade(B, z, .26); shade(B, z & (np.abs(X - 1254) + 6 * bn(X, Y, 8, 8, 543) < w_ * .6), .14)
    if on(1500, 1600):                                  # 床底下挖的小窖：两瓶酒，一条毯子
        x, y = 1546, 442; o = hit & (np.abs(X - x) < 21 + 1.5 * wave(Y, 7, 544)) & (Y < y) & (Y > y - 17 - 3 * np.sqrt(np.clip(1 - ((X - x) / 21) ** 2, 0, 1)) + 1.2 * wave(X, 7, 545)); B.put(o, G[0]); B.put(o & (Y > y - 6), G[1]); BT = Mat(.44, .07, 34, .2, (3, 3)); 
        def f(S): [(S.rod(a, y, a, y - 8, 6, M, z=5, grain=False), S.rod(a, y - 7, a, y - 13, 2.4, M, z=5, grain=False)) for a, M in ((x - 13, BT), (x - 5, BT.new(L=.52, h=62)))]; [S.dome(x + 9 + dx, y - 1 - dy, w, 3, 3, Mat(.66, .09, 30 + 12 * k, .2, (4, 2)), z=5 + k, seed=k, rough=.1) for k, (dx, dy, w) in enumerate(((0, 0, 10), (-1, 4, 8.5)))]
        relic(B, f, base=.30, up=.30, clip=o); B.put(hit & (Y >= y) & (Y < y + 1.5) & (np.abs(X - x) < 22), G[8])
    if on(1620, 1790):                                  # 烧裂的匣钵一摞摞往外堆，堆成了坡脚
        def f(S):
            r2 = np.random.default_rng(1040)
            for c, (x, y, n, tl) in enumerate(((1642, 446, 3, 5), (1664, 449, 4, -4), (1688, 446, 2, 84), (1716, 448, 4, 9), (1739, 441, 3, -13), (1764, 436, 2, 71))):
                for i in range(n): u, v = __import__('标杆').rotp(S.X, S.Y, x, y, tl); b = v + 9.4 * i; q = (np.abs(u - .8 * (i % 2)) < 9.4 - .5 * ((i + c) % 3)) & (b > -9) & (b < 0) & ~((i == n - 1) & (b < -9 + 6 * np.clip(wave(u, 5, c + 7) + .4 * np.sign(u), 0, 1))); S.put(6 + .5 * np.sqrt(np.clip(100 - u * u, 0, None)), q, CLAYJ.new(L=.62 + .03 * r2.normal(), C=.085, h=(34, 42, 52)[(c + i) % 3]), 0, over=True); S.stain(q & (b < -7.4), None, 2); S.stain(q & (b > -1.4), None, -2.4)
        relic(B, f, base=.26, up=.22, clip=hit)
    if on(1772, 1920):                                  # 每烧完一年扒一次灰，一道黑一道白
        D = Y - g[None]; TA = KG.ramp([(.18, .034, 24), (.28, .040, 30), (.38, .040, 38), (.50, .038, 50)], 8)
        for i, (cx, d0, w_, h_) in enumerate(((1830, 13, 30, 4.6), (1862, 20, 34, 6.), (1822, 29, 20, 4.))):
            u = (X - cx - 5 * bn(X, Y, 19, 4, 650 + i)) / w_; e = np.clip(1 - np.abs(u) ** 2.4, 0, 1); d = D - d0 - 1.3 * wave(X, 23, 655 + i); z = hit & (d >= 0) & (d < h_ * e * (1 + .4 * wave(X, 11, 660 + i))); B.idx(z, .62 - .10 * i - .06 * d + .16 * bn(X, Y, 13, 3, 665 + i), TA, 0); B.put(hit & (d < 0) & (d > -1.2 * e) & (e > .3) & (wave(X, 9, 670 + i) > .1), G[3])
    if on(1900, 2110):                                  # 老窑的砖拱
        ar = (X > DOME[0] - 9) & (X < DOME[1] + 9); dm = domey(np.clip(X, DOME[0] + .5, DOME[1] - .5)); q = np.hypot((X - 2005) / 93., np.minimum(Y - 550, 0) / 60.); rg = m & ar & (q >= 1) & (q < 1.13) & (Y < 556) & (np.abs(X - VENT) > 12); an = np.arctan2((550 - Y) * 1.5, X - 2005) * 27; B.put(rg, G[5]); j = np.mod(an, 1); B.idx(rg & (j > .14), .27 + .10 * cellrand(np.floor(an), 1, 549) + .10 * (q > 1.10), KG.ramp([(.17, .05, 20), (.32, .085, 30), (.48, .095, 38), (.62, .085, 48)], 9))
    if on(2150, 2280): relic(B, lambda S: oldkiln(S, m, 2214, 300), base=.27, up=.34, clip=hit)
    if on(2430, 2600):                                  # 烟囱歪过一回，脚下塞了一排石头
        relic(B, lambda S: [S.dome(x, gy(x) + d, w, w * .7, 4, STN.new(L=.62 + .05 * (i % 3)), z=6, seed=i, rough=.3) for i, (x, d, w) in enumerate(((2436, 14, 5), (2445, 13, 7), (2458, 15, 6), (2468, 13, 5), (2479, 14, 8), (2451, 22, 5), (2472, 22, 4)))], base=.32, up=.36, clip=hit)
    if on(2540, 3070):                                  # 碎瓦坡底下：老街、半堵墙、小地窖、小兽
        W = np.where(m, 1, 0) > 0; rm = hit & (np.abs(X - 2622) < 27) & (Y > 300 - 19 * np.sqrt(np.clip(1 - ((X - 2622) / 27) ** 2, 0, 1))) & (Y < 309); B.put(rm, G[0]); rs = lambda x: 195 + .20 * (np.asarray(x) - 2380.) + 3 * wave(np.asarray(x) * 1., 61, 551)
        def f(S): bg = Relief(S.x0, S.y0, S.w, S.h, base=400); stump(S, 2556, 232, 6, 5, 90); tomb(S, W, 2622, 300, 27, 0 * S.X); bones(S, 2706, 330)
        relic(B, f, base=.27, up=.30, clip=hit & (Y > g[None] + 40))
def shards_(B, up):                                     # 碎瓦坡：标杆那张坡面照用，只换成逆光；越往里越暗
    if B.x0 > 3130 or B.x0 + B.w < 2530: return
    from 标杆坡 import TH
    a = rgba(CLOUD / 'art/sand_town/标杆_碎瓦坡/main.png'); x, y = 1440 - B.x0, -270 - B.y0; S = np.zeros((B.h, B.w, 4), np.uint8); over4(S, a, x, y); X, Y = B.X, B.Y; D = Y - surf(X + .5); th = TH(X) + 3 + 2 * wave(X, 9, 501); z = (S[..., 3] > 127) & (X > 2560) & (X < 3120) & (D < np.maximum(th * np.clip((3066 - X) / 40, 0, 1), np.where(X < 2600, 7, 6))); S[~z] = 0; E = backlit(S, 480 - B.y0, bounce=.5, rim=False, base=.21, reach=400); lab = KG.rgb2lab(E[..., :3]); k = np.clip((.80 - lab[..., 0]) / .35, 0, 1); lab[..., 2] *= 1 - .26 * k; lab[..., 1] = np.maximum(lab[..., 1], -.01) + .010 * k; E[..., :3] = KG.lab2rgb(lab); E[..., 3] = S[..., 3]; B.paste(E, B.x0, B.y0); B.flat &= ~z; d = np.clip(D / np.maximum(th, 8), 0, 1.2); shade(B, z & (D > 0), .60 * np.clip(d - .10, 0, .75)); t = z & ~KG.shift(z, 0, 1, False); B.put(t & (wave(X, 11, 552) > -.45), RIM2); B.put(t & (wave(X, 13, 553) > .25), RIM)
def over4(im, a, x, y):
    h, w = im.shape[:2]; p, q, r, s = max(x, 0), max(y, 0), min(x + a.shape[1], w), min(y + a.shape[0], h)
    if r > p and s > q: im[q:s, p:r] = a[q - y:s - y, p - x:r - x]
def stairs(B):                                          # 沟东石阶、坑两边的台阶：越往下砖越新；石阶底下压着更早的木台阶
    L = [s for s in STEPS if min(s[0][0], s[1][0]) - 20 < B.x0 + B.w and max(s[0][0], s[1][0]) + 20 > B.x0]
    if not L: return
    def st(S):
        for (xa, ya), (xb, yb), n in L:
            dn = 1 if yb > ya else -1; old = xa < 0
            for i in range(n):
                x0, x1 = xa + (xb - xa) * i / n, xa + (xb - xa) * (i + 1) / n; y = round(ya + (yb - ya) * (i + .5) / n); w = 0 if old else sm(400, 740, y); M = STN.new(L=.60) if old else Mat(.62, .085 + .035 * w, 38, .3, (5, 3)); a_, b_ = (round(x0) - 13, round(x1)) if dn > 0 else (round(x0), round(x1) + 13); q = (S.X >= a_) & (S.X < b_) & (S.Y >= y + 2) & (S.Y < y + 9.6); S.put(4 - .5 * (S.Y > y + 7.6), q, M, -.6, over=False)
                for jx in np.arange(a_ + (i % 2) * 3.5, b_, 9 if old else 7): S.dig((np.abs(S.X - jx) < .6) & q, 1.5, None, -1)
                r = 1.4 * (1 - w); e = x1 if dn > 0 else x0; S.put(6 - 1.5 * (S.Y > y + 1.6), (S.X >= round(x0) - 2) & (S.X < round(x1) + 2) & (S.Y >= y + (np.abs(S.X - e - dn) < r) * 1.) & (S.Y < y + 2.6), Mat(.80, .055, 62, .2, (7, 2)), 0, over=True)
    g = np.broadcast_to(ground(B.xs + .5), B.X.shape); relic(B, st, base=.40, up=.40, rim=lambda S: wave(S.X, 7, 240) > -.5, clip=B.Y >= g); B.flat &= ~((B.X > 3119) & (B.X < 3764) | (B.X > -124) & (B.X < -8))
    if B.x0 < 0 and B.x0 + B.w > -130: relic(B, lambda S: [S.rod(-104 + 27 * i, 566 - 37 * i, -80 + 27 * i, 564 - 37 * i, 5 - i % 2, WOODU.new(L=.46), z=5, w1=(1.5, 4, 2, 4)[i], seed=i) for i in range(4)], base=.26, up=.3, clip=(B.Y > g + 13) & (B.a[..., 3] > 0))
def stump(S, x, y, n, rows, seed):                       # 老房子剩下的一截土坯墙：上头豁的，倒下来的几块躺在墙根，底下一道烧过的地
    r = np.random.default_rng(seed); top = [rows * (1 - (i / n) ** 1.7) + r.uniform(-.9, .9) for i in range(n + 1)]
    for j in range(rows):
        for i in range(n):
            if j < top[i] and not (j == 2 and i == n // 2): a = x + 9.4 * i + 4.4 * (j % 2) + r.uniform(-.5, .5); S.slab(a, y - 5.6 * (j + 1), a + 8.6, y - 5.6 * j - .8, 3, Mat(.66 + .05 * r.normal(), .062, r.choice([42, 50, 60]), .3, (4, 3)), z=6 + r.uniform(0, 1), seed=int(a) + j, rough=.6)
    for i in range(5): a = x + n * 6 + 9 * i + r.uniform(-3, 3); S.poly([(a - 4, y - 1), (a - 3, y - 5), (a + 3, y - 4.4 + r.uniform(-1, 1)), (a + 4.4, y)], 6, Mat(.62, .06, 48, .3, (4, 3)), r.uniform(-.5, .5))
    S.put(3, (S.X > x - 7) & (S.X < x + n * 9 + 26) & (np.abs(S.Y - y - .8 - .8 * wave(S.X, 17, seed)) < 1), Mat(.30, .03, 26, 0), -1, over=True)
WAT = KG.ramp([(.17, .055, 14), (.21, .066, 18), (.25, .074, 22), (.30, .080, 25), (.35, .082, 28), (.41, .080, 31), (.50, .074, 36), (.66, .068, 40), (.83, .050, 48)], 16)
def water(B, g):                                        # 沟里剩下的一洼水：映着后面那片崖，暗红褐，比墙还暗一档；天光只有两三道断开的粉米色横线；两头是湿泥，没有圈
    if B.x0 > -140 or B.x0 + B.w < -372: return
    X, Y = B.X, B.Y; d = Y - g[None]; e = np.clip((X + 357) / 26, 0, 1) * np.clip((-160 - X) / 46, 0, 1); top = 2.2 + .5 * wave(X, 23, 625) + 2.5 * (1 - np.clip(e * 3, 0, 1)); bot = 2 + 11.5 * e ** .45 + 1.6 * wave(X, 37, 626) + .8 * wave(X, 9, 627); z = (e > 0) & (d >= top) & (d < bot)
    en = np.clip(1 - np.minimum(X + 366, -146 - X) / 40, 0, 1); mud = (X > -368 + 3 * wave(d, 5, 628)) & (X < -146) & (d >= 1) & (d < bot + 1 + 5 * en + 1.8 * wave(X, 13, 629)) & ~z & ((en > .05) | (d < top)); B.idx(mud, .23 + .06 * bn(X, Y, 13, 3, 630) + .10 * (d < 2) * en, KG.ramp([(.17, .036, 10), (.24, .046, 18), (.32, .052, 26), (.42, .055, 32)], 9), 1)
    u = np.clip((d - top) / np.maximum(bot - top, 1), 0, 1); q = .50 - .20 * u + .17 * bn(X, d, 47, 2.6, 631) + .07 * bn(X, d, 13, 1.5, 632) - .16 * (d < top + 1)      # 崖壁的倒影：横着抹开的几层暗红
    for x, w, h, v, s in ((-341, 4.4, 8, .86, .3), (-308, 17, 9, .06, .1), (-263, 5, 11, .12, .3), (-205, 3.4, 9, .12, .3), (-189, 18, 5, .70, .5)):      # 白鹭、暗渠口、桥桩、旧桩、木盆船
        k = (np.abs(X - x - 1.5 * np.round(1.4 * wave(d, 3, int(-x)))) < w * (1 - s * u)) & (d >= top) & (d < top + h) & ((d < top + 3) | (np.mod(np.floor(d) + (cellrand(np.floor(X / 5), np.floor(d), 633) > .75), 4) >= 1)); q = np.where(k, v - (.03 * (d - top) if v > .3 else 0) + .04 * bn(X, d, 7, 2, 634), q)
    for x0, x1, r, v in ((-298, -214, 4, .97), (-280, -226, 7, .90), (-318, -262, 9, .74)):      # 天光
        c = r + .45 * wave(X, 43, 640 + r); t = np.clip(np.minimum(X - x0, x1 - X) / 14, 0, 1); k = (X > x0) & (X < x1) & (np.abs(d - np.round(c) - .5) < .5 + .8 * (t > .9) * (bn(X, 0 * Y, 9, 9, 641 + r) > .1)) & (bn(X, 0 * Y, 21, 9, 645 + r) + .4 * bn(X, 0 * Y, 5, 9, 649 + r) > -.42 + .3 * (1 - t)); q = np.where(k, v - .10 * (1 - t), q)
    B.idx(z, np.clip(q, 0, .99), WAT, 0); B.flat &= ~(z | mud)
def prop(S, x, w, R0, lean=0, cap=15, brace=0): y = fy(x); t = R0(x); S.rod(x + lean, y - w / 2 + 1, x + 1.5, t - 2, w, WOODD.new(L=.54), z=8, seed=int(x), w1=w * .86); S.rod(x - cap, t + 4, x + cap + 3, t + 2.6, 6.4, WOODD.new(L=.58), z=9, seed=int(x) + 1); brace and S.rod(x + 1, t + 25, x + 14 * brace, t + 6, 3.4, WOODD.new(L=.55), z=7, seed=int(x) + 2)
def cave_wall(C, hol, L, F, R, A):
    X, Y = C.X, C.Y; on = lambda a, b: C.x0 < b and C.x0 + C.w > a; w1 = bumpx(X, -90, 400, 60); inn = hol & (X < 3090); R0 = lambda x: float(roof(np.array([float(x)]), ground(np.array([x + .5])))[0])
    kiln = (X > DOME[0] - 2) & (X < DOME[1] + 2) & (Y > domey(np.clip(X, DOME[0] + .5, DOME[1] - .5)) - 1); face(C, inn, .33 + .32 * L + .04 * bn(X, Y, 70, 44, 221), CAVEQ, dark=.18, warm=.5, rough=1.2, gain=.13, rib=.05, cm=.80)
    if on(2560, 3090): mid = cavef(X) - 34 + 7 * wave(X, 140, 222) + 2.5 * wave(X, 37, 223); hh = np.interp(X, [2560, 2900, 2960, 3060], [0, 5, 8, 15]) * (1 + .16 * wave(X, 29, 224)) + 1.2 * wave(X, 7, 225) - 1.5 * (X < 2800); u = (Y - mid) / np.maximum(hh, .1); se = inn & (np.abs(u) < 1) & (hh > .8); T = KG.ramp([(.24, .046, 26), (.36, .046, 34), (.50, .042, 44), (.66, .034, 62), (.82, .034, 74), (.93, .03, 84)], 14); B_ = .36 + .34 * L * 1.15; C.idx(se, B_ - u * .06 + .10 * fb(X, Y, 23, 7, 229), T, 1); shade(C, inn & ~se & (np.abs(u) < 1 + 2.4 / np.maximum(hh, 1)) & (u > 0) & (hh > .8), .24)
    if on(-120, 460):                                   # 旧水道：水磨出来的横槽，齐腰一道水垢；锈断了一根的栅门
        yl = np.round(cavef(X) - 21 + .8 * wave(X, 61, 190)); fd = np.clip((430 - X) / 120, 0, 1); shade(C, inn & (Y > yl + 2) & (bn(X, Y, 37, 5, 560) > .6 - .9 * fd), .13 * 1); z = inn & (np.abs(Y - yl) < 1.7 + .9 * wave(X, 23, 561) + .5 * wave(X, 7, 562)) & (bn(X, 0 * Y, 41, 9, 563) > -.5 + .9 * (1 - fd)) & (X < 430); C.idx(z, .50 + .40 * L + .10 * bn(X, Y, 9, 3, 564), G)
        def f(S):
            X, Y = S.X, S.Y; x, y, b = 372, fy(372) - 28, fy(372); m = (np.abs(X - x) < 15) & (Y > y - 15 * np.sqrt(np.clip(1 - ((X - x) / 15.5) ** 2, 0, 1))) & (Y < b); rm = (np.abs(X - x) < 20) & (Y > y - 20 * np.sqrt(np.clip(1 - ((X - x) / 20.5) ** 2, 0, 1))) & (Y < b) & ~m; S.put(5., rm, BRICKU, 0, over=True); an = np.arctan2(y - Y, X - x); S.dig(rm & (np.mod(an * 5.1 + .2, 1) < .13) & (Y < y), 2); S.dig(rm & (np.mod(Y, 8) < 1) & (Y >= y), 2); S.put(-8, m, Mat(.20, .03, 24, 0), -6, over=True); IR = Mat(.50, .075, 34, .3, (3, 4)); [S.rod(bx, b, bx + d, y0, 2.4, IR, z=3, seed=int(bx), grain=False) for bx, d, y0 in ((361, 0, y - 10), (367, 0, y - 14), (378, 0, y - 13), (383, 0, y - 9))]; S.rod(372.5, y - 14, 373.5, y + 3, 2.4, IR, z=3, w1=1, grain=False); S.rod(371, b, 368.5, b - 8, 2.4, IR, z=4, w1=1, grain=False); S.rod(359, y + 6, 386, y + 6, 2.2, IR, z=4, grain=False)
        relic(C, f, base=.27, up=.30, amb=.4 * L, warm=.6, clip=hol)
    if on(560, 760):                                    # 泥窖：刮平的一块墙，谁家拿走一坨泥就划一道，有一家划得特别多
        x0, y0 = 664, fy(690) - 49; q = inn & (X > x0 + 2 * wave(Y, 9, 565)) & (X < x0 + 62 + 2 * wave(Y, 11, 566)) & (Y > y0 + 1.5 * wave(X, 13, 567)) & (Y < y0 + 30 + 2 * wave(X, 17, 568)); C.idx(q, .42 + .08 * fb(X, Y, 27, 5, 569) + .22 * L, G, 2)
        for j, n in enumerate((4, 2, 19, 3)):
            for i in range(n):
                xx, yy = x0 + 9 + (i % 12) * 3.4 + (i % 12) // 4 * 2 + 1.0 * cellrand(i, j, 570), y0 + 5 + (j + (j > 2) + (i > 11)) * 5.2; C.put(q & (np.round(X - .12 * (Y - yy)) == round(float(xx))) & (Y >= yy) & (Y < yy + 3.4), G[2])
            C.put(q & (np.hypot(X - x0 - 4, Y - y0 - 6.5 - (j + (j > 2)) * 5.2) < (1.6, 1.3, 1.6, 1.2)[j]), G[(12, 4, 14, 3)[j]])
    if on(1190, 1330):                                  # 上面冲牛的水滴下来，滴出一根小石笋，旁边放了只盆接水
        z = inn & (np.abs(X - 1256 - 3 * wave(Y, 19, 571)) < 7 + 4 * bn(X, Y, 9, 13, 572)); shade(C, z, .24)
        def f(S): b = fy(1256); [S.dome(1256 + dx, b, w, h, 4, Mat(.74, .040, 66, .3, (3, 5)), z=6 + i, seed=i, rough=.15) for i, (dx, w, h) in enumerate(((0, 6, 6), (.6, 4, 12), (.3, 2.4, 17)))]; t = np.clip((b - S.Y) / 7, 0, 1); S.put(6 + np.sqrt(np.clip((9 + 3 * t) ** 2 - (S.X - 1276) ** 2, 0, None)) * .5, (np.abs(S.X - 1276) < 9 + 3 * t) & (S.Y < b) & (S.Y > b - 7), CLAYJ, 0)
        relic(C, f, base=.34, up=.40, amb=.3 * L, warm=.6); C.put((np.abs(X - 1276) < 10) & (Y == fy(1276) - 6), G[14]); [C.put((X == 1256) & (np.abs(Y - fy(1256) + d) < 1.5), G[15]) for d in (30, 46)]
    lampY = lambda x, h: fy(x) - h
    def props(S):
        for x, w, ln_, cap, br in ((598, 7, 1, 16, 0), (762, 8, -2, 18, 1), (968, 7, 1, 13, -1), (1122, 8, 2, 17, 0), (1452, 7, -1, 15, 1), (1662, 8, 0, 18, 0), (2134, 7, 1, 14, 1), (2352, 8, -1, 17, 0), (2560, 7, 2, 15, -1), (2806, 8, 0, 19, 0)):
            if on(x - 40, x + 40): prop(S, x, w, R0, ln_, cap, br)
        if on(1590, 1690): y, t = fy(1636), R0(1636); S.rod(1634, y - 2, 1641, y - 33, 7, WOODD.new(L=.48), z=6, seed=5); S.rod(1629, t + 2, 1626, t + 27, 7, WOODD.new(L=.48), z=6, seed=6, w1=5); [S.rod(1626 + i * 2, t + 26, 1625 + i * 3, t + 31 + i % 2 * 3, 1.6, WOODD.new(L=.62), z=7, w1=.8, grain=False) for i in range(3)]; [S.rod(1641 - i * 2, y - 32, 1643 - i * 3, y - 37 - i % 2 * 2, 1.6, WOODD.new(L=.62), z=7, w1=.8, grain=False) for i in range(3)]      # 断了的那根，没人敢抽掉
        for x, a, b in ((830, 404, 0), (1330, 402, 0), (2030, 0, 0)):
            if on(x - 20, x + 20): put_ya(S); YA.ladder_(S, x, a or gy(2030) + 6, fy(x) - .5, WOODD.new(L=.62), 9)
    relic(C, props, base=.23, up=.18, amb=.50 * L - .03, warm=.5, clip=hol | (np.abs(X - 1330) < 12), rim=lambda S: L > .55)
    if on(1890, 2110) and kiln.any(): oldwall(C, inn & kiln, L)
    if on(2130, 2460):                                  # 薄薄一层贝壳：西边那片湖从前一直到这儿
        yy = cavef(X) - 41 + 4 * wave(X, 97, 573) + 1.4 * wave(X, 19, 574); e = np.clip((X - 2150) / 40, 0, 1) * np.clip((2452 - X) / 60, 0, 1); z = inn & (np.abs(Y - yy) < 2.4 * e + .8 * wave(X, 13, 575)) & (np.abs(X - 2352) > 6); C.idx(z, .27 + .36 * L + .06 * bn(X, Y, 7, 3, 576), G)
        for c, n in ((2262, 5), (2388, 7)):
            for i in range(n):
                r = lambda k: float(cellrand(int(c), i * 9 + k, 577)); x = c + (i - n / 2) * 6.4 + 3 * (r(1) - .5)
                if not on(x - 9, x + 9): continue
                y = float(np.interp(x, C.xs, yy[0])) + 9 * (r(2) - .5); w = 2.4 + 2.8 * r(3); u, v = (X - x) / w, (Y - y) / (w * .8) * (1 if r(5) > .35 else -1); o = inn & (u * u + v * v < 1) & (v < .30); C.idx(o, .42 + .50 * L - .20 * (np.mod(np.arctan2(u, .5 - v) * 3.2, 1) < .3), KG.ramp([(.30, .04, 30), (.50, .045, 40), (.70, .040, 56), (.92, .034, 78)], 9), 0)
    for x, h, k in LAMPS:                               # 灯：挂在柱子上的小油灯；中间最暗的那段是墙上抠的小窝
        if not on(x - 40, x + 40): continue
        y = lampY(x, h); x_ = x + (9 if h > 30 else 0)
        if h < 30: nn = (np.abs(X - x_) < 9) & (Y < y + 5) & (Y > y - 6 - 6 * np.sqrt(np.clip(1 - ((X - x_) / 9.5) ** 2, 0, 1))); C.idx(nn, .62 - .035 * np.hypot(X - x_, Y - y), G); C.put((np.abs(X - x_) < 11) & (np.abs(Y - y - 5.5) < 1), G[13])
        else: C.put((Y == round(y - 9)) & (X > x) & (X < x_ + 1), G[3]); C.put((X == x_) & (Y >= y - 9) & (Y < y - 4), G[3])
        bd = (np.abs(X - x_) < 3.6 - .5 * np.abs(Y - y - 3)) & (Y >= y + 1) & (Y < y + 5); C.put(bd, G[7]); C.put(bd & (Y == y + 1), G[12]); C.put((np.abs(X - x_) + .5 * np.abs(Y - y + 1.5) < 1.7) & (Y < y + 1), G[18]); C.put((X == x_) & (Y >= y - 5) & (Y < y), RIM); d = np.hypot(X - x_, Y - y); A_ = hol & (d < 27 + 4 * bn(X, Y, 13, 13, 580)); add(A, A_, (20, 13, 6)); add(A, hol & (d < 15 + 2 * bn(X, Y, 9, 9, 581)), (34, 24, 12)); add(A, hol & (d < 7), (40, 30, 16))
    for i, (x0, y0, w) in enumerate(BEAMS):             # 光柱
        if not on(x0 - 40, x0 + 110): continue
        q = X - x0 - (Y - y0) * SL; m2 = hol & (Y > y0 + 6) & (Y < F) & (np.abs(q) < np.minimum(w, 9 + .5 * (Y - y0)) + .8 * wave(Y, 23, 582)); add(A, m2, (46, 34, 19)); nn = 3 * bn(X, Y, 40, 60, 260 + i); add(A, m2 & (q > -9 + nn) & (q < 7 + 1.4 * nn), (40, 30, 16)); gl_ = np.hypot((X - x0 - (fy(x0 + 50) - y0) * SL) / 1.9, F - Y); add(A, hol & (Y < F) & (gl_ < 15 + 4 * bn(X, Y, 11, 7, 641)), (26, 18, 9)); r = np.random.default_rng(261 + i)
        for _ in range(34):
            y = int(r.uniform(R[0].min() if i < 2 else 512, fy(x0) - 3)); x = int(x0 + r.uniform(-.8, .8) * w + (y - y0) * SL); a_, b_ = x - C.x0, y - C.y0
            if 0 <= a_ < C.w and 0 <= b_ < C.h and hol[b_, a_]: A[b_, a_] = (100, 84, 56, 255)
    m2 = hol & (X < -20 - (F - Y) * .5) & (X > -114) ; add(A, m2, (22, 15, 8))
    for x in np.arange(math.floor(C.x0 / 37.) * 37, C.x0 + C.w, 37):      # 洞顶垂下来的干根
        r = lambda i: float(cellrand(int(x), i, 583)); x_ = int(x + 30 * r(1)); i = x_ - C.x0
        if r(2) > .5 or not 1 <= i < C.w - 2 or not hol[:, i].any() or DOME[0] < x_ < DOME[1] or x_ > 2940: continue
        y0 = int(np.argmax(hol[:, i])) + C.y0; h = int(6 + 17 * r(3)); px = float(x_); s_ = 1 if r(4) > .5 else -1
        for t in range(h): px += .22 * s_ + .25 * math.sin(t * .45 + x); a_, b_ = int(round(px)) - C.x0, y0 + t - C.y0; (0 <= a_ < C.w - 1 and 0 <= b_ < C.h) and C.a.__setitem__((b_, a_), (*G[9 if L[b_, a_] > .5 else 2], 255))
    if on(530, 600): relic(C, lambda S: [rootline(S, x, R0(x) - 3, ln, a, w, s, z=9, M=ROOT.new(L=.50)) for x, ln, a, w, s in ((550, 46, 1.4, 3.6, 21), (571, 34, 1.75, 3, 22), (560, 22, 1.5, 2, 23))], base=.27, up=.25, clip=hol)      # 槐树的根，从顶上接着往下
def add(A, m, c): A[m, :3] = np.minimum(255, A[m, :3].astype(int) + np.array(c)); A[m, 3] = 255
def oldwall(C, m, L):                                   # 老窑：发黑的砖；最后一窑烧过了头，釉顺着墙淌下来冻住，墩子拿它当挂钩
    X, Y = C.X, C.Y; yy = Y + .9 * wave(X, 41, 590); j = np.floor(yy / 6.5); xx = X + np.mod(j, 2) * 7.5 + 4 * cellrand(j, 1, 421); i = np.floor(xx / 15); gp = (np.mod(yy, 6.5) < 1) | (np.mod(xx, 15) < 1); c = cellrand(i, j, 591); T = KG.ramp([(.16, .036, 20), (.24, .055, 24), (.34, .075, 30), (.46, .085, 38), (.60, .080, 50), (.76, .060, 66)], 12); hi = np.clip((Y - 505) / 90, 0, 1)
    v = .16 + .10 * hi + .10 * (c - .5) + .42 * L + .06 * fb(X, Y, 23, 9, 592); fallen = (c > .93); C.idx(m, v - .08 * (gp & (bn(X, Y, 23, 15, 593) > -.25)) - .10 * fallen, T, 1); GZ = KG.ramp([(.24, .05, 50), (.38, .07, 62), (.55, .085, 74), (.75, .07, 86), (.93, .04, 92)], 9)
    for k, (x, w, ln_) in enumerate(((1938, 4, 32), (1947, 2.6, 17), (1966, 4.6, 41), (2072, 3, 24), (2083, 4.6, 33))): yt = float(domey(np.array(float(x)))); c_ = x + 1.2 * wave(Y, 11, 430 + k); t = (Y - yt) / ln_; ww = w * np.where(t < .8, 1 - .55 * t, .56 + 1.1 * np.sqrt(np.clip(.04 - (t - .9) ** 2, 0, 1))); z = m & (t > 0) & (t < 1.09) & (np.abs(X - c_) < ww); C.idx(z, .34 + .35 * L + .16 * (X < c_ - .3 * w) - .10 * (X > c_ + .4 * w), GZ, 0); C.put(z & (np.abs(X - c_ + .4 * w) < .6) & (np.abs(t - .55) < .3), GZ[7])
    f0 = fy(1950); y1 = float(domey(np.array(1966.))) + 41
    def f(S):
        LN = Mat(.78, .040, 66, .2, (5, 6)); q = (np.abs(S.X - 1966 - .8 * wave(S.Y, 9, 594)) < 5.5 - 2.5 * (S.Y < y1 + 3)) & (S.Y > y1 - 2) & (S.Y < y1 + 23 + 1.5 * wave(S.X, 5, 595)); S.put(6 + 1.2 * wave(S.X, 5, 596), q, LN, 0); S.stain(q & (np.abs(S.Y - y1 - 18) < 1), Mat(.55, .1, 30, 0), 0); xx, y2 = 2083, float(domey(np.array(2083.))) + 33; S.rod(xx, y2 - 2, xx + 1, y2 + 15, 1.7, WOODD.new(L=.66), z=6, grain=False); S.dome(xx + 1, y2 + 17, 3.6, 2.8, 3, CLAYJ.new(L=.6), z=6)
        [S.dome(1948 + dx, f0 + 1, w, h_, 5, Mat(.74, .080, 74, .4, (4, 2)), z=4, seed=i, rough=.25, k=(0, -.4, .3)[i % 3]) for i, (dx, w, h_) in enumerate(((0, 26, 8), (-15, 13, 6), (17, 14, 5)))]; S.put(12, (np.abs(S.X - 1952) < 17) & (S.Y > f0 - 7 + .5 * wave(S.X, 9, 597)) & (S.Y < f0 - 1.5 - 1.5 * wave(S.X, 7, 598)), Mat(.60, .10, 34, .2, (5, 3)), 0)
    relic(C, f, base=.33, up=.34, amb=.30 * L, warm=.6, clip=m)
# ---------------------------------------------------------------- 河沟、土坑的后壁
def river(C, Gd):
    X, Y = C.X, C.Y; rim = 401.6 + .9 * wave(X, 37, 301) + .5 * wave(X, 9, 302); xm = (X > -114); m = (X > -474) & (X < 6) & (Y > rim) & (Y < Gd + 3) & (C.a[..., 3] == 0); d = Y - rim
    if not m.any(): return
    G_ = ((-404, 412, 548, 2, 13, 7), (-244, 410, 552, 2, 17, 9), (-86, 408, 480, 2, 9, 6), (-168, 440, 552, 2, 8, 5)); v = .53 - .0016 * d - .26 * np.exp(-d / 6.) + .12 * np.exp(-(554 - Y) / 14.) + .05 * bn(X, Y, 90, 50, 600); face(C, m, v, PITB, gl=G_, dark=.19, warm=1.15, rough=1.4, rib=.08, gain=.16, cm=.88)
    for i, (y, k) in enumerate(((452, .5), (478, .7), (500, .85), (519, .95), (534, 1))): z = m & (np.abs(Y - y - 1.3 * wave(X, 57, 313 + i)) < .6 + .6 * k) & (bn(X, 0 * Y, 37, 5, 314 + i) > .15 - .45 * k); lab = KG.rgb2lab(C.a[z][:, :3]); lab[:, 0] = np.minimum(lab[:, 0] + .05 + .06 * k, .92); lab[:, 1:] *= .8; C.a[z, :3] = KG.lab2rgb(lab)      # 一年比一年低的水线
    BR = [Mat(.62, .060, 44, .3, (5, 4)), Mat(.68, .055, 54, .3, (5, 4)), Mat(.56, .065, 36, .3, (5, 4))]
    def f(S):                                           # 暗渠口：石头砌的拱；上一座桥锯断的旧桩
        X, Y = S.X, S.Y; x, y, b = -308, 517, 552; q0 = lambda k: (np.abs(X - x) < 18 + k) & (Y > y - np.sqrt(np.clip((18 + k) ** 2 - (X - x) ** 2, 0, None)) * 1.06) & (Y < b); ring = q0(8) & ~q0(0); an = np.arctan2(y - Y, X - x); k = np.where(Y < y, np.floor(an * 3.9), 20 + np.floor(Y / 9) + 9 * (X > x)); [S.put(12, ring & (np.mod(k, 3) == i), BR[i], 0, over=True) for i in range(3)]; S.dig(ring & np.where(Y < y, np.mod(an * 3.9, 1) < .10, np.mod(Y, 9) < 1), 2.4); S.put(-6, q0(0), Mat(.22, .03, 24, 0), -5, over=True)
        for j, (a, b_, h_, k_) in enumerate(((-352, -334, 13, 0), (-350, -338, 9, 12), (-281, -262, 12, 0), (-280, -268, 8, 11), (-262, -247, 8, 0))): S.slab(a, 552 - h_ - k_, b_, 552 - k_, 5, BR[j % 3], z=9, seed=j + 3, rough=1.1)
        for i, (x_, y_, w) in enumerate(((-446, 441, 8), (-206, 456, 9), (-64, 446, 8))): S.rod(x_, float(ground(np.array([x_ + .5]))[0]) + 2, x_ + 1.5, y_, w, WOODU.new(L=.56), z=9, seed=i); S.slab(x_ - w / 2 + 1, y_ - 1, x_ + w / 2 + 2, y_ + 2.4, 3, Mat(.80, .06, 66, .2, (3, 2)), z=12, seed=i, rough=.2)
    relic(C, f, base=.36, up=.40, rim=lambda S: wave(S.X, 9, 601) > .1, clip=(X > -474) & (X < 6) & (Y < Gd + 1) & ~(xm & (Y > 560)), dark=.19)
    from 背崖 import reeds; relic(C, lambda S: [reeds(S, x, float(ground(np.array([x + .5]))[0]) + 1, h, n, sd) for x, h, n, sd in ((-368, 44, 7, 21), (-352, 27, 4, 22), (-232, 34, 5, 23), (-134, 52, 7, 24), (-122, 30, 4, 25))], base=.36, up=.40, rim=lambda S: S.Y < 540)
def pit(C, Gd):
    X, Y = C.X, C.Y; m = (X > 3112) & (X < 3772) & (Y > 401 + .8 * wave(X, 41, 501)) & (Y < Gd + 3)
    if not m.any(): return
    low_ = sm(520, 740, Y); wet = bn(X, Y, 41, 60, 214) + .3 * bn(X, Y, 11, 9, 215) > .12; G_ = ((3262, 440, 640, 3, 14, 6), (3398, 420, 690, 4, 20, 8), (3548, 410, 640, 3, 17, 8), (3668, 430, 560, 2, 12, 6)); face(C, m, .43 - .13 * low_ - .10 * sm(3300, 3130, X) - .05 * sm(3430, 3330, X) + .10 * sm(3560, 3740, X) * (1 - low_) + .06 * bn(X, Y, 90, 50, 216) - .09 * (wet & (Y > 500) & (Y < 612)), PITB, dark=.19, warm=1.15, rough=1.5, rib=.09, gain=.17, gl=G_, cm=.88)
    cut_ = m & (Y > 505) & (Y < 612); i = np.floor((X + .32 * Y + 2 * wave(Y, 19, 217)) / 10.5); f = np.mod(X + .32 * Y + 2 * wave(Y, 19, 217), 10.5); on = cut_ & (bn(X, Y, 43, 31, 219) > -.05); j = np.floor((Y + 13 * cellrand(i, 2, 218)) / 15); len_ = 6 + 9 * cellrand(i, j, 221); pv = np.mod(Y + 13 * cellrand(i, 2, 218), 15); k_ = on & (cellrand(i, j, 222) > .68) & (pv < len_); shade(C, k_ & (f > 1) & (f < 8), .09); shade(C, k_ & (f <= 1.2), .13); shade(C, k_ & (pv > len_ - 1.4) & (f < 7), .08)
    # 灰泥层，顶上渗水，没流到底就干了，留下一道道白碱
    e = 634 + 7 * wave(X, 90, 610) + 2 * wave(X, 21, 611); T = KG.ramp([(.24, .054, 24), (.36, .058, 30), (.50, .056, 38), (.66, .046, 52), (.82, .040, 68), (.93, .03, 82)], 14); z = m & (Y > e) & (Y < e + 52 + 6 * wave(X, 61, 612)); u = (Y - e) / 52; C.idx(z, .46 - .16 * u + .11 * fb(X, Y, 31, 8, 613) - .10 * (np.mod(X - .5 * Y + 4 * wave(Y, 21, 614), 10) < 1.4) * (bn(X, Y, 31, 21, 615) > 0), T, 1); shade(C, m & (Y > e - 2) & (Y < e + 3), .24)
    for x in np.arange(3300, 3640, 17):
        r = lambda i: float(cellrand(int(x), i, 616))
        if r(1) > .55 or not C.x0 - 20 < x < C.x0 + C.w + 20: continue
        x_ = x + 12 * r(2); ln_ = 14 + 34 * r(3); y0 = float(np.interp(x_, C.xs, e[0])) + 3; w = 1 + 1.6 * r(4); s = z & (np.abs(X - x_ - 1.4 * wave(Y, 17, int(x))) < w * (1 - .7 * np.clip((Y - y0) / ln_, 0, 1))) & (Y > y0) & (Y < y0 + ln_); C.idx(s & (bn(X, Y, 3, 9, 618) > -.45 + .02 * (Y - y0)), .66 - .008 * (Y - y0) + .06 * bn(X, Y, 3, 7, 617), T, 0)
    def f(S):                                           # 老房子的墙脚；中间留着量深浅的土柱
        stump(S, 3560, 476, 9, 6, 95)
    relic(C, f, base=.36, up=.38, clip=m & (Y < 486), dark=.20)
    cx = 3452; w = np.interp(Y, [398, 420, 503, 566, 640, 742], [15, 12.5, 14.5, 16, 21, 27]) + 1.8 * wave(Y, 23, 541) + .8 * wave(Y, 7, 542); u = (X - cx - 3 * wave(Y, 90, 543)) / w; p = (np.abs(u) < 1) & (Y > 398 + 1.6 * wave(X, 9, 544)) & (Y < Gd + 3); sd = m & ~p & (u > -1.25) & (u < 1.5) & (Y > 402); shade(C, sd, .18); face(C, p, .62 - .20 * np.abs(u) ** 2 - .12 * sm(560, 740, Y) - .10 * (u > .35), FACE, dark=.20, warm=1.2, rough=1.3, gain=.24, cm=.9); t = p & ~KG.shift(p, 0, 1, False) & (Y < 402); C.put(t, RIM)
    for i, y in enumerate((440, 478, 516, 554, 592, 630, 668, 706)): ln_ = (7, 5, 5, 9, 5, 5, 9, 5)[i]; z = p & (np.abs(Y - y) < 1) & (X > cx - ln_ - 1 + 3 * wave(np.array(y * 1.), 90, 543)) & (X < cx + ln_ - 1 + 3 * wave(np.array(y * 1.), 90, 543)); C.put(z, G[2]); C.put(KG.shift(z, 0, 2, False) & p, G[14])
    for i in range(11): x_, h = cx - 11 + 2.2 * i, 4 + 7 * float(cellrand(i, 1, 618)); [C.put((np.round(X) == round(x_ + (i - 5) * .07 * t_)) & (Y == 398 - t_), G[(6, 9, 12, 14)[min(3, int(t_ * 4 / h))]]) for t_ in range(int(h))]
    def g_(S): S.rod(3496, 744, 3500, 684, 2.4, Mat(.55, .05, 40, .2, (3, 5)), z=30, seed=1, grain=False); S.rod(3492, 690, 3508, 688, 3, WOODD.new(L=.7), z=31, seed=2); [S.rod(x, Gy + 2, x + 1, Gy - 34 - 5 * (i % 2), 4.4, WOODD.new(L=.58), z=12, seed=i) for i, (x, Gy) in enumerate(((3650, 596), (3664, 572), (3678, 548), (3694, 526)))]; [S.rod(3642 + 13 * i, 584 - 23 * i + d, 3660 + 13 * i, 570 - 23 * i + d + (d % 3), 2.2, WOODD.new(L=.66 - .05 * (d % 2)), z=14 + d % 3, seed=i * 7 + d, w1=1.4, wob=.8, grain=False) for i in range(4) for d in (-14, -9, -5, 0, 4)]
    relic(C, g_, base=.36, up=.36, clip=(Y < Gd + 1) & (X > 3112)); TS.pit_ladder(C, m & (Y < Gd))
def east(B, C, A):                                      # 旧土洞东头：就是 024 那张，按像素分到两层
    keep = T3.STEPS; T3.STEPS = keep[:1]; E, K = cave(); b0 = E.a.copy(); cave_things(E, K); T3.STEPS = keep; X, Y = E.X, E.Y; ch = (E.a != b0).any(-1); lid = ch & (Y < 407) & (X > 3046) & (X < 3096); mn = lid | K['sol'] & (X >= 2960) & (X < 3296) & (Y >= K['F']) & (Y < K['F'] + 25); bk = (K['hol'] | K['well']) & ~lid & (X >= 2960) & (X < 3302)
    for D, m in ((B, mn), (C, bk)):
        T = E.a.copy(); T[~m] = 0; q = np.zeros_like(D.a); over4(q, T, E.x0 - D.x0, E.y0 - D.y0); z = q[..., 3] > 0
        if D is C:                                      # x 2960 往右 85 像素：两种画法一笔一笔咬着换过去，颜色也慢慢过去，不留竖缝
            t_ = np.clip((D.X - 2962) / 84., 0, 1); own = z & (D.a[..., 3] > 0) & (t_ < 1); la, lb = KG.rgb2lab(D.a[own][:, :3]), KG.rgb2lab(q[own][:, :3]); k_ = np.clip(t_ + 1.7 * t_ * (1 - t_) * bn(D.X, D.Y, 37, 4, 870), 0, 1)[own]; k_ = (np.round(k_ * 5) / 5)[:, None]; q[own, :3] = KG.lab2rgb(la * (1 - k_) + lb * k_)
        D.a[z] = q[z]
    q = (B.a[..., 3] > 0) & (B.X > 3130) & (B.X < 3260) & (B.Y > 622) & (B.Y < 652); q &= (B.a[..., :3] @ np.array([.299, .587, .114])) > 150; B.a[q, :3] = np.minimum(255, B.a[q, :3].astype(int) + np.array([10, 13, 14]))      # 光落地的那一片再亮一点
    a = np.zeros((E.h, E.w, 3), np.uint8); beam_(a, E, K); q = np.zeros((E.h, E.w, 4), np.uint8); q[..., :3] = a; q[..., 3] = np.where(a.any(-1), 255, 0); z = np.zeros_like(A); over4(z, q, E.x0 - B.x0, E.y0 - B.y0); m = z[..., 3] > 0; A[m] = z[m]; wl = np.zeros((E.h, E.w, 4), np.uint8); wl[K['well'] & (Y >= K['G']) & ~lid] = 255; z = np.zeros_like(A); over4(z, wl, E.x0 - B.x0, E.y0 - B.y0); B.a[z[..., 3] > 0] = 0
def beam_(a, E, K):
    X, Y = E.X, E.Y; m = K['hol'] & K['shaft']; t = np.zeros((E.h, E.w, 3), int); t[m] += (34, 25, 14); nn = 3.5 * bn(X, Y, 40, 60, 260); t[K['hol'] & (K['q'] > 3062 + nn) & (K['q'] < 3075 + nn * 1.4)] += (24, 17, 9); r = np.random.default_rng(261)
    for _ in range(44):
        y = int(r.uniform(515, 622)); x = int(3056 + r.uniform(4, 27) + (y - 401) * SL); i, j = x - E.x0, y - E.y0
        if K['hol'][j, i]: t[j, i] = (100, 84, 56)
    a[:] = t
