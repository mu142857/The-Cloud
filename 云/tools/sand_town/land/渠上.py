"""暗渠上头：挖渠翻出来的泥堆、井口、塌井、崖脚那道黑缝。渠铺.py 的 Cell 从这儿接过去画 y 0～500。
坐标和 渠形.py 一样。房子（大缸茶铺、歇脚屋，连缸边的梯子、缸腰板、缸沿）不在这儿画。"""
from 渠形 import *; import 新土 as XT, 定稿 as DG, 影子 as SH
from 背崖 import reeds
OUTDR = seq(88, ((2, 5), (7, 12), (15, 26)), p=(.22, .22, .16, .16, .16, .08))
def top_(x): x = np.asarray(x, float); return np.where(x < 3900, at(TOP, np.minimum(x, 3700)), at(TOP2, np.maximum(x, 4100)))      # 地面，当塌井没有塌
def g1(x): return float(np.round(top_(x)))
def warp(B, g):                                         # 脚下顺着坡走，越靠近镜头越平
    xs = np.arange(B.x0 - 400, B.x0 + B.w + 400) + .5; k = np.exp(-(np.arange(-330, 331) / 150.) ** 2); gs = np.convolve(top_(xs), k / k.sum(), 'same')[400:400 + B.w]; d = B.Y - g[None]; w = sm(0, 22, d); return np.where(d < 0, d, np.maximum(d * (1 - w) + (B.Y - gs[None]) * w, np.minimum(d, 3)))
_P = XT.plane
def plane_(B, m, g, **k): keep = B.Y; B.Y = 405. + warp(B, g); _P(B, m, np.full(B.w, 405.), **k); B.Y = keep
def lip_(xs):                                           # 平地断在脚下多深。井口两边的土早塌了，露出井筒；塌井边上也是
    L = 49 + 5 * wave(xs, 97, 5001) + 2.5 * wave(xs, 29, 5002) + 1.2 * wave(xs, 9, 5003); n = 3 * wave(xs, 23, 5004) + 1.5 * wave(xs, 7, 5005)
    for i, w in enumerate(WELL): u = np.maximum(np.where(xs < w, (w - 21 - xs) * (1.1, .42, 5., .40, 2.4, .36, 6., .45)[i], (xs - w - 21) * (5., 3.6, .42, 1.7, .36, .48, .5, 4.5)[i]), 0); L = np.minimum(L, 11 + u + n)
    L = np.minimum(L, np.where(xs < 3900, 9 + np.maximum(3700 - xs, 0) * .62, 9 + np.maximum(xs - 4100, 0) * .5) + n); return np.round(np.maximum(L, 6))
EDGE = [(-20, 4694), (30, 4690), (52, 4676), (96, 4671), (104, 4656), (150, 4650), (188, 4655), (196, 4640), (246, 4631), (262, 4634), (270, 4618), (330, 4606), (366, 4598), (374, 4584), (440, 4560)]      # 东头的崖，朝左那条边：(y, x)
def edge(Y): return np.interp(Y, [p[0] for p in EDGE], [p[1] for p in EDGE]) + 3.4 * wave(Y, 27, 5010) + 1.6 * wave(Y, 9, 5011) + .8 * wave(Y, 4, 5012)
CLAY_ = CLAYJ.new(L=.56); BARK = Mat(.50, .050, 40, .35, (4, 9))
# 每一堆：左脚、几个顶点、右脚、种子、明暗。翻出来的泥一年一堆，老的塌平了，新的尖一点
HEAPS = [(40, [(120, 412), (170, 405), (214, 411)], 300, 1, .52), (372, [(410, 385), (446, 374), (470, 377), (502, 393)], 566, 2, .58), (650, [(706, 414), (742, 397), (780, 379), (806, 372), (838, 361), (858, 363), (890, 376)], 1010, 3, .56), (1060, [(1118, 386), (1160, 362), (1182, 357), (1214, 371), (1250, 392)], 1330, 4, .60), (1716, [(1764, 368), (1800, 351), (1822, 350), (1858, 369), (1900, 389)], 1990, 5, .56), (2150, [(2232, 379), (2262, 359), (2290, 352), (2330, 366), (2372, 392)], 2430, 6, .60), (2680, [(2742, 369), (2780, 356), (2812, 361), (2850, 379)], 2960, 7, .57), (3030, [(3090, 402), (3130, 398)], 3190, 8, .52), (3260, [(3330, 377), (3372, 357), (3402, 359), (3446, 381)], 3560, 9, .60), (4120, [(4170, 412), (4230, 398), (4262, 401), (4306, 413)], 4400, 10, .60)]
class Up:
    # 每口井旁边的土（人后头）：(x, y) 是顶上那条线，低于路的地方看不见。路的线一点没动
    BANKS = [([(262, 440), (290, 420), (326, 404), (372, 396), (450, 398), (512, 400), (566, 407), (622, 420), (664, 442)], 1),                      # 430：几乎是平的一片
             ([(930, 402), (962, 394), (1004, 396), (1052, 401), (1092, 397), (1134, 388), (1168, 383), (1212, 384), (1240, 381), (1246, 384), (1250, 405), (1262, 415), (1276, 424)], 2),      # 900 右边缓缓连到 1190；1190 右边塌了
             ([(1690, 426), (1704, 408), (1716, 392), (1734, 380), (1768, 374), (1796, 375), (1816, 390)], 3), ([(2050, 412), (2098, 402), (2152, 391), (2204, 379), (2246, 369), (2288, 368), (2350, 363), (2366, 366), (2371, 393), (2388, 404), (2402, 416)], 4),      # 2300 左边长长一道缓坡，右边塌
             ([(2652, 424), (2672, 402), (2700, 387), (2752, 378), (2836, 376), (2892, 380), (2950, 386), (3000, 396), (3048, 414)], 5),                  # 2800：高出来一大片平台
             ([(3282, 420), (3296, 411), (3309, 402), (3313, 374), (3330, 369), (3356, 374), (3380, 394)], 6), ([(4300, 420), (4350, 407), (4410, 393), (4470, 379), (4520, 365), (4552, 368), (4584, 390)], 7)]
    SCAR = [(1249, 1, 382), (2370, 1, 364), (3311, -1, 372)]      # 塌掉的断面：x、朝哪边、顶
    MUD = [(1888, 74, 38, 1), (3474, 84, 34, 2), (548, 46, 20, 3)]      # 新挖出来还没干的泥：x、宽、高
    def banks(s):
        C, X, Y, f = s.C, s.X, s.Y, s.f; x = X[0]
        for P, sd in s.BANKS:
            a, b = P[0][0], P[-1][0]
            if not s.on(a - 30, b + 60, 0, 480): continue
            tp = at(P, x) + 1.5 * wave(x, 33, 5300 + sd) + .9 * wave(x, 9, 5310 + sd) + .5 * wave(x, 4, 5320 + sd); m = (X >= a) & (X < b) & (Y >= np.round(tp)[None]) & (Y < f.G + 3); d = Y - tp[None]; h = np.maximum(f.G - tp[None], 1)
            if not m.any(): continue
            q_ = d + 3 * wave(X, 47, 5330 + sd); v = .80 - .30 * sm(0, 34, d) + .055 * bn(X + .8 * d, q_ * 2.2, 61, 7, 5340 + sd) + .04 * bn(X, q_, 17, 4, 5341 + sd) - .07 * (np.abs(np.mod(q_ + 60 * sd, 13) - 6) < 1.2) * (bn(X, Y, 43, 9, 5342 + sd) > .1); C.idx(m, v - .05, SANDB, 1)
            rl = m & (np.abs(X + .7 * d - 14 * np.round(X / 14) - 40 * bn(np.round(X / 14) * 9, 0 * Y, 11, 9, 5350 + sd)) < .8) & (d > 4) & (bn(X, Y, 37, 21, 5351 + sd) > .25); shade(C, rl, .06)      # 雨水从前冲的细沟
            sl = np.gradient(tp)[None]; e = m & (d < 1); C.put(e & (sl < .5) & (wave(X, 27, 5360 + sd) > -.7), RIM2); C.put(e & (sl < .05) & (wave(X, 17, 5361 + sd) > .0), RIM)
        for x0, sd, y0 in s.SCAR:
            if not s.on(x0 - 80, x0 + 80, 340, 460): continue
            g = lambda q: g1(q); r = np.random.default_rng(int(x0)); u = (X - x0) * sd; fc = (C.a[..., 3] > 0) & (u > -15 + 3 * bn(X, Y, 9, 7, 5370) - .25 * (Y - y0)) & (u < 4) & (Y > y0 + 4 + 2 * bn(X, Y, 11, 5, 5371)) & (Y < f.G + 2); shade(C, fc, .20 if sd > 0 else .10); shade(C, fc & (Y < y0 + 10), .10)      # 断面：右边断的背光，左边断的晒着
            def bl(S):                                  # 崩下来的土块，越远越小
                for i in range(22): t = r.uniform() ** 1.4; cx = x0 + sd * (2 + 62 * t); q = (9.5 * (1 - t) + 1.8) * r.uniform(.55, 1.1); y = g(cx) + 2 - q * .4 - r.uniform(0, 12) * (1 - t) ** 2; k = r.uniform(4, 6.99); n = int(k); an = r.uniform(0, 6.28); S.poly([(cx + q * r.uniform(.8, 1.15) * 1.25 * math.cos(an + 6.283 * j / n), y + q * r.uniform(.8, 1.1) * .85 * math.sin(an + 6.283 * j / n)) for j in range(n)], 4 + 4 * r.uniform(), Mat(.60 + r.uniform(-.05, .05), .075, 40 + r.uniform(-8, 10), .3, (6, 4)), r.uniform(-.5, .5))
            relic(C, bl, base=.40, up=.40, clip=Y < f.G + 2, rim=lambda S: wave(S.X, 7, 5372) > -.2, dark=.22)
        for x0, w, h, sd in s.MUD:
            if not s.on(x0 - w, x0 + w, 340, 460): continue
            def md(S):                                  # 湿泥：深褐，一坨一坨，倒下来就这样
                r = np.random.default_rng(sd + 5380); g = lambda q: float(top_(q)); M = Mat(.45, .056, 34, .25, (8, 4)); S.dome(x0, g(x0) + h * .12, w * .50, h * 1.05, 9, M, z=5, seed=sd, rough=.20, sq=1.8)
                for i in range(int(w / 3)): u = r.uniform(-1, 1); q = r.uniform(2.5, 7) * (1 - .4 * abs(u)); S.dome(x0 + u * w * .5, g(x0 + u * w * .5) - h * .86 * (1 - u * u) * r.uniform(.05, 1), q * 1.35, q, 4, M.new(L=.45 + r.uniform(-.05, .07)), z=9 + r.uniform(0, 2), seed=sd * 50 + i, rough=.3)
                if sd < 3: S.rod(x0 + 9, g(x0) - h * .55, x0 + 17, g(x0) - h - 25, 2.6, WOODD.new(L=.58), z=16, seed=sd, grain=False); S.rod(x0 + 13, g(x0) - h - 25.6, x0 + 21, g(x0) - h - 24, 2.2, WOODD.new(L=.58), z=17, grain=False)
            relic(C, md, base=.36, up=.40, clip=Y < f.G + 2, rim=lambda S: wave(S.X, 9, 5390) > -.1, dark=.20)
    def heaps(s):
        C, X, Y, f = s.C, s.X, s.Y, s.f; x = X[0]
        for a, P, b, sd, v0 in HEAPS:
            if not s.on(a - 4, b + 4, 0, 480): continue
            pts = [(a, g1(a) + 2)] + P + [(b, g1(b) + 2)]; k = np.exp(-(np.arange(-9, 10) / 4.) ** 2); xs = np.arange(s.x0 - 12, s.x0 + s.w + 12) + .5; tp = np.convolve(at(pts, xs), k / k.sum(), 'same')[12:-12] + 2.2 * wave(x, 31, 5020 + sd) + 1.2 * wave(x, 11, 5030 + sd) + .6 * wave(x, 4, 5040 + sd); m = (X >= a) & (X < b) & (Y >= np.round(tp)[None]) & (Y < f.G + 3) & ((X < 3702) | (X > 4098))
            if not m.any(): continue
            cx = min(P, key=lambda q: q[1])[0]; d = Y - tp[None]; h = np.maximum(f.G - tp[None], 1); T = Board(C.x0, C.y0, C.w, C.h); T.X = X + sd * 170; T.Y = Y * .5 + .30 * np.abs(X - cx) + 60 * sd
            GL_ = [(cx + (i - 2) * (b - a) * .15 + 9 * wave(np.array(i * 7.), 5, sd), g1(cx) - 40, g1(cx) + 20, 2, 9 + 3 * (i % 2), 5) for i in range(5)]
            v = v0 + .10 * np.exp(-d / 5.) - .14 * np.clip(d / 60, 0, 1) - .13 * np.exp(-np.maximum(f.G - Y, 0) / 6.) + .05 * bn(X, Y, 33, 13, 5050 + sd); face(T, m, v, OUTDR, dark=.22, warm=1.1, rough=1.7, gain=.19, cm=.92, crack=False); _ = 0; C.a[m] = T.a[m]
            gz, side = XT.gul(X, Y, 0, GL_); q = m & (np.abs(side) > .1); lab = KG.rgb2lab(C.a[q][:, :3]); lab[:, 0] = np.clip(lab[:, 0] + .055 * side[q] * (d[q] > 4), .16, .95); C.a[q, :3] = KG.lab2rgb(lab)
            sl = np.gradient(tp)[None]; e = m & (d < 1); C.put(e & (sl < .35) & (wave(X, 23, 5060 + sd) > -.6), RIM2); C.put(e & (sl < .1) & (np.abs(X - cx + 14) < 34) & (wave(X, 13, 5061 + sd) > -.4), RIM)
            def st(S, a=a, b=b, sd=sd):
                r = np.random.default_rng(sd + 500)
                for i in range(int((b - a) / 15)): x_ = r.uniform(a + 12, b - 12); y1_ = g1(x_) + 1; y = r.uniform(min(float(at(pts, x_)) + 7, y1_), y1_); q = 1.3 + 3.4 * r.uniform() ** 2.2; S.dome(x_, y, q * 1.4, q, 3, STN.new(L=.58 + r.uniform(-.05, .06), h=42 + r.uniform(-12, 16)), z=5, seed=i + sd * 40, rough=.3)
            relic(C, st, base=.40, up=.36, clip=m & (d > 3), rim=lambda S: wave(S.X, 7, 5062) > .2, dark=.22)
    def cliff_(s):                                      # 东头的崖：三块前后错开的大岩体，每块左边亮、右边背光；第二块和第三块当中裂着一道能钻进去的缝
        if not s.on(4540, 9999, 0, 480): return
        C, X, Y, f = s.C, s.X, s.Y, s.f; M_ = (Y < f.G + 3); g_ = float(g1(4790))
        E1 = edge(Y); E2 = np.interp(Y, [-20, 30, 40, 72, 120, 130, 176, 208, 222, 262, 300, 309, 372, 430], [4758, 4750, 4727, 4736, 4732, 4716, 4722, 4719, 4690, 4703, 4701, 4684, 4688, 4672]) + 2.6 * wave(Y, 31, 5400) + 1.4 * wave(Y, 9, 5401) + .7 * wave(Y, 4, 5402); E3 = np.interp(Y, [-20, 66, 78, 120, 180, 191, 236, 288, 300, 352, 430], [4836, 4830, 4808, 4817, 4815, 4788, 4803, 4801, 4786, 4788, 4792]) + 2.4 * wave(Y, 27, 5403) + 1.2 * wave(Y, 8, 5404) + .6 * wave(Y, 4, 5405)
        E4 = np.interp(Y, [-20, 108, 121, 170, 248, 262, 310, 430], [4972, 4962, 4934, 4946, 4940, 4908, 4922, 4912]) + 3 * wave(Y, 33, 5406) + 1.3 * wave(Y, 9, 5407)
        SPEC = [(E1, 105, 0, .74, 1, ((52, 17, 9), (190, 24, 7), (270, 12, 10))), (E2, 112, 37, .68, 2, ((38, 18, 11), (126, 13, 9), (216, 30, 13), (306, 15, 8))), (E3, 170, -29, .59, 3, ((74, 16, 10), (185, 32, 14), (295, 15, 9))), (E4, 210, 58, .50, 4, ((116, 18, 11), (256, 26, 12)))]
        for ed, wd, dy, v0, sd, LG in SPEC:
            m = (X > ed) & M_; u = X - ed
            if not m.any(): continue
            # 一块岩体上的几个大面：朝左的亮，转过去的暗，边是硬的
            j_ = u + 7 * bn(X, Y, 60, 90, 5410 + sd) + 3 * bn(X, Y, 13, 33, 5420 + sd); cut_ = np.cumsum([0, wd * .20, wd * .17, wd * .27, wd * .16, wd * .4, wd * .5]); k = np.clip(np.searchsorted(cut_, np.maximum(j_, 0), 'right') - 1, 0, 5); fv = np.array([.10, -.03, .055, -.12, -.05, -.14])[k]; fr_ = np.maximum(j_, 0) - cut_[k]
            v = v0 + fv - .19 * np.clip(u / wd, 0, 1.1) + .12 * np.exp(-np.maximum(u, 0) / 5.) - .05 * np.exp(-fr_ / 3.) * (k > 0) - .08 * np.exp(-np.maximum(f.G - Y, 0) / 12.) + .05 * bn(X, Y, 50, 40, 5430 + sd)
            # 岩层到裂口就错开：每块错得不一样多，块里头还有一处小错断
            ft = 14 * (u + .35 * (Y - 200) > wd * .52); T = Board(C.x0, C.y0, C.w, C.h); T.X = X + 300 * sd; T.Y = Y + dy + ft + (.05, -.09, .07, -.04)[sd - 1] * (X - 4700); face(T, m, v, FACE, dark=.20, warm=1.3, rough=1.7, rib=.04, gain=.22, cm=.86, crack=False); C.a[m] = T.a[m]; calm(C, m, .30 + 0 * X)
            fl = m & (np.abs(u + .35 * (Y - 200) - wd * .52 + 2 * wave(Y, 11, 5440 + sd)) < .8) & (bn(X, Y, 9, 31, 5441) > -.35); shade(C, fl, .16)
            for y0, dep, ou in LG:                      # 岩檐：顶上一条亮的，底下压着一片影子，越往右越浅
                yy = y0 + 3.5 * wave(X, 47, 5450 + y0) + 1.4 * wave(X, 11, 5451 + y0) + .10 * u; ln_ = wd * (.62 + .3 * math.sin(y0)); on = m & (u < ln_ + 9 * bn(X, Y, 9, 9, 5452)); t = (Y - yy); th = dep * np.clip(1.15 - u / ln_, 0, 1) ** .6 + 2.5 * bn(X, 0 * Y, 13, 9, 5453 + y0)
                shade(C, on & (t >= 0) & (t < th), .20); shade(C, on & (t >= 0) & (t < th * .5), .11); lip = on & (t >= -3) & (t < 0); lab = KG.rgb2lab(C.a[lip][:, :3]); lab[:, 0] = np.minimum(lab[:, 0] + np.where((t >= -3) & (t < -1.8), .15, .05)[lip] * np.clip(1.3 - u / ln_, 0, 1)[lip], .92); C.a[lip, :3] = KG.lab2rgb(lab)
            P = np.pad(m, ((0, 0), (1, 1))); lf = m & ~P[:, :-2]; br = wave(Y, 19, 5460 + sd) > (-.75 if sd < 3 else -.2); C.put(lf & (Y > 0) & br, RIM2); C.put(lf & (Y > 0) & (wave(Y, 31, 5461 + sd) > (.1 if sd < 3 else .5)), RIM)
            if sd < 4: nx = SPEC[sd][0]; z = m & (X > nx - 20) & (X <= nx + 1); shade(C, z, np.where(z, .20 * np.clip((X - nx + 20) / 16, 0, 1) ** 1.5, 0))      # 让前头那块挡着，光照不到
        # 那道缝：两块岩体当中，下头够一个人钻，越往上越挤，歪着裂上去。两边岩壁有厚度，岩层顺着拐进去，越往里越黑
        t = (g_ - Y) / 66.; kn = [-.2, .0, .3, .6, .85, 1.0, 1.2, 1.5, 1.9, 2.5]; lft = np.interp(t, kn, [4764, 4765, 4769, 4770, 4777, 4779, 4786, 4788, 4789, 4794]) + 1.8 * wave(Y, 17, 5470) + 1.1 * wave(Y, 6, 5471); rgt = np.interp(t, kn, [4814, 4813, 4808, 4809, 4803, 4804, 4796, 4796, 4793, 4794]) + 1.6 * wave(Y, 15, 5472) + 1.1 * wave(Y, 5, 5473); q = M_ & (X >= lft) & (X < rgt) & (Y < f.G + 1); dl, dr, wd_ = X - lft, rgt - X, rgt - lft
        el = np.where(dl < 1.3, 1.12, np.where(dl < wd_ * .16 + 1.5 * bn(X, Y, 5, 9, 5475), .80, np.where(dl < wd_ * .29 + 2 * bn(X, Y, 5, 9, 5476), .60, np.where(dl < wd_ * .42 + 2 * bn(X, Y, 5, 9, 5477), .42, .20)))); er = np.where(dr < wd_ * .07, .50, np.where(dr < wd_ * .16 + 1.5 * bn(X, Y, 5, 11, 5478), .34, .20)); lv = np.maximum(el, er); lv = np.where(t > .95, np.minimum(lv, .42), lv)
        lab = KG.rgb2lab(C.a[q][:, :3]); L0 = .5 * lab[:, 0] + .28; dk = lv[q] < .3; lab[:, 0] = np.where(dk, .115, np.clip(L0 * lv[q], .13, .80)); c = np.where(dk, .025, np.hypot(lab[:, 1], lab[:, 2]) * .9 + .01); h = np.where(dk, .35, .72); lab[:, 1], lab[:, 2] = c * np.cos(h), c * np.sin(h); C.a[q, :3] = KG.lab2rgb(lab)
        fl = q & (Y > g_ - 7 + 3 * bn(X, Y, 11, 3, 5479)) & (dl > 2) & (dr > 2); C.idx(fl, np.clip(.62 - .016 * np.abs(X - 4778) - .06 * np.maximum(g_ - 1 - Y, 0), .06, .7), SANDB, 1)      # 踩进去的沙，往里就看不见了
        up = M_ & (t >= 1.8) & (Y > 0); shade(C, up & (np.abs(X - E3 + 1.5) < 2.4 - .005 * (g_ - Y)) & (bn(X, Y, 5, 37, 5479) > -.8), .20)
        def rock(S, r, cx, y, q, z):                    # 一块有棱角的：左上几个面亮，右下几个面暗
            n = int(r.integers(6, 9)); an = r.uniform(0, 6.28); P = [(cx + q * 1.25 * r.uniform(.72, 1.12) * math.cos(an + 6.283 * j / n), min(y + q * .85 * r.uniform(.72, 1.12) * math.sin(an + 6.283 * j / n), g1(cx) + 3)) for j in range(n)]; h = (30, 36, 42, 26)[int(r.integers(4))]; L0 = .52 + r.uniform(-.04, .05); S.poly(P, z, Mat(L0 - .05, .085, h, .3, (9, 5)), 0)
            if q < 4: return
            c = (cx + r.uniform(-.1, .3) * q, y - r.uniform(-.05, .25) * q); grp = []
            for j in range(n): m0 = ((P[j][0] + P[(j + 1) % n][0]) / 2 - c[0], (P[j][1] + P[(j + 1) % n][1]) / 2 - c[1]); k = (-.55 * m0[0] - .8 * m0[1]) / (math.hypot(*m0) + .1); grp.append(2 if k > .45 else 1 if k > -.35 else 0)
            for j in range(n): S.poly([P[j], P[(j + 1) % n], c], z + .5 + .4 * grp[j], Mat(L0 + (-.13, -.01, .13)[grp[j]], .085, h + 4 * grp[j], .3, (9, 5)), 0)
        def rocks(S):                                   # 崖上掉下来的：跟崖一个颜色，几大块带一地碎的
            r = np.random.default_rng(5480)
            for x, q0, n in ((4646, 27, 26), (4724, 10, 13), (4757, 5, 9), (4836, 13, 17), (4915, 31, 26), (5012, 15, 13)):
                rock(S, r, x, g1(x) + 3 - q0 * .5, q0, 6)
                if q0 > 12: x_ = x + q0 * 1.35; rock(S, r, x_, g1(x_) + 3 - q0 * .28, q0 * .5, 9)
                for i in range(n):
                    q = 1.2 + q0 * .20 * r.uniform() ** 2; cx = x + r.normal() * q0 * 1.3
                    if 4768 < cx < 4810: continue
                    rock(S, r, cx, g1(cx) + 2 - q * .5, q, 11)
            for i in range(9): cx = r.uniform(4752, 4826); rock(S, r, cx, g1(cx) + 1, r.uniform(.9, 1.9), 12)
        relic(C, rocks, base=.38, up=.42, clip=Y < f.G + 2, rim=lambda S: wave(S.X, 9, 5091) > -.5, dark=.20)
    def pit_(s):                                        # 塌井：坑后头那面壁，太阳照进来一半
        if not s.on(3690, 4110, 380, 560): return
        C, X, Y, f = s.C, s.X, s.Y, s.f; tp = 421 + 1.6 * wave(X, 37, 5100) + .8 * wave(X, 9, 5101); m = (X > 3699) & (X < 4101) & (Y >= np.round(tp)) & (Y < f.G + 3) & ~f.c2; d = Y - tp; lit = np.clip((X - 3760 - (Y - 420) * .9 + 14 * bn(X, Y, 23, 13, 5102)) / 50, 0, 1); face(C, m, .28 + .34 * lit - .10 * np.exp(-d / 5.) - .10 * np.exp(-np.maximum(f.G - Y, 0) / 9.), FACE, dark=.19, warm=1.2, rough=1.4, gain=.24, rib=.10, gl=((3812, 424, 500, 2, 9, 5), (3990, 424, 500, 2, 8, 4)), crack=False); e = m & (d < 1); C.put(e & (wave(X, 17, 5103) > -.5), RIM2)
        def rings(S):                                   # 从前那口井剩下的半圈砖
            r = np.random.default_rng(5104)
            for j in range(5):
                for i in range(9 - j * 1): x = 3858 + (j % 2) * 7 + i * 13.5 + r.uniform(-1, 1); (r.uniform() < .82) and S.slab(x, 428 + j * 9, x + 12.6, 436.4 + j * 9, 5, BRK_.new(L=.56 + r.uniform(-.06, .06), h=36 + r.uniform(-6, 10)), z=6, seed=i + j * 11, rough=.8, bev=1.8)
        relic(C, rings, base=.26, up=.36, amb=.24 * lit, clip=m & (d > 4), dark=.2)
    def ground_(s):
        B, X, Y, f = s.B, s.X, s.Y, s.f; xs = s.X[0]; g = np.where((xs >= 3700) & (xs < 4100), 9999., np.round(top_(xs))); T = Board(B.x0, B.y0, B.w, B.h); L = lip_(xs); d = Y - np.where(g > 999, 0, g)[None]; ok = (g < 999)[None] & (d >= 0); XT.plane = plane_
        try: fm, dp = bank(T, np.where(g > 999, 424, g), L, bot=np.where(g > 999, 0, g + L + 13)[None], v0=.17 + .15 * np.exp(-np.clip(d, 0, 999) / 30.), fall=0, cm=.88, bands_=SOLID)
        finally: XT.plane = _P
        purple(T, fm); T.a[~np.broadcast_to(ok, X.shape)] = 0; w = f.well & (Y < f.G + L[None] + 14) & (d >= 0); T.a[w] = 0; pt = (T.a[..., 3] > 0) & (d >= 0) & (d < 9 - np.abs(X - 4768) * .10 + 2 * bn(X, Y, 23, 3, 5485)); T.idx(pt, np.clip(.86 - .035 * d - .004 * np.abs(X - 4778) + .05 * bn(X, Y, 19, 2, 5486), .2, .97), SANDB, 1); T.pm &= T.a[..., 3] > 0; T.flat &= T.a[..., 3] > 0; m = T.a[..., 3] > 0; B.a[m] = T.a[m]; s.T = T
        dk = m & (X > 4766); k = np.clip(1 - np.abs(X - 4790) / 24, 0, 1) * np.clip(1 - d / 16, 0, 1); zz = dk & (k + .35 * bn(X, Y, 11, 3, 5088) > .45); B.idx(zz, .34 - .22 * k + .06 * bn(X, Y, 9, 3, 5089), G, 0)
        # 坑里的土台阶：晒着的那一侧亮
        q = f.solid & (X >= 3700) & (X < 4100) & (Y >= f.G) & (Y < f.G + 9); dd = Y - f.G; lt = np.where(X > 3880, .30, .10); B.idx(q, np.where(dd < 1, .62, .44 - .035 * dd) + lt * (dd < 4) + .08 * bn(X, Y, 11, 4, 5110), G, 1)
        # 井口：一圈磨圆了的石头，上头搭着板
        for x, (kind, _) in WELL.items():
            if not s.on(x - 40, x + 40, 380, 460): continue
            y = g1(x)
            def curb(S, x=x, y=y): [S.slab(x + a, y + .2, x + b, y + 11, 6, STN.new(L=.60 + .03 * i, h=40 + 7 * (i % 2)), z=6, seed=int(x) + i, rough=.9, bev=2.6) for i, (a, b) in enumerate(((-34, -23.5), (-23, -13), (13, 22.5), (23, 32)))]
            relic(B, curb, base=.42, up=.36, clip=Y >= y, rim=lambda S, y=y: S.Y < y + 1, dark=.2)
            u = X + .5 - x; q = (np.abs(u) < 15) & (Y >= y) & (Y < y + 3); q &= (np.mod(u + 15.5, 10) >= (1 if kind == '盖着' else 2.4)); B.idx(q, np.where(Y == y, .90, .52 - .12 * (Y - y)) + .07 * bn(X, Y, 9, 2, 5111), STL_, 0)
    def back_(s):                                       # 站在人后头的大东西，每一样单独一张，好算影子
        X, Y = s.X, s.Y; s.big_ = []
        def one(a, b, foot, fn, **k):
            if not s.on(a, b, 0, 480): return
            T = Board(a, 0, b - a, 480); relic(T, fn, **{**dict(base=.34, up=.42, dark=.2, rim=lambda S: wave(S.X, 13, 5120) > -.6), **k}, clip=T.Y < np.round(top_(T.xs))[None] + 2); s.C.paste(T.a, a, 0); s.big_.append((T.a, a, 0, foot))
        def curbs(x):
            def fn(S): r = np.random.default_rng(x); y = g1(x); [S.slab(x + i * 9.4 - 24, y - 8 - r.uniform(0, 2), x + i * 9.4 - 15.4, y + 2, 6, STN.new(L=.60 + r.uniform(-.05, .05), h=42 + r.uniform(-10, 14)), z=5, seed=x + i, rough=1., bev=2.6) for i in range(5) if not (x == 1810 and i == 3)]
            return fn
        for x in (900, 1190, 1810, 2300, 2800, 3390): one(x - 40, x + 40, x, curbs(x))
        def cover(S): y = g1(430); [S.slab(408 + 3 * i, y - 4 - 3.4 * i, 452 - 2 * i, y - .6 - 3.4 * i, 4, WOODD.new(L=.58 + .03 * i), z=6 + i, seed=5130 + i, rough=.5) for i in range(2)]; S.dome(422, y - 11, 8, 5, 5, STN, z=9, seed=5133, rough=.2); S.dome(441, y - 10, 5.5, 4, 5, STN.new(L=.64), z=9, seed=5134, rough=.2)
        one(400, 462, 430, cover)
        def failed(S):                                  # 烧塌了、扔在这儿的一口大缸，半截陷在土里
            M = CLAYJ.new(L=.58, C=.088, h=38); jar(S, 2010, 366, [(0, 25), (5, 26), (9, 21), (22, 35), (46, 44), (70, 40), (92, 26), (104, 18)], M, 56, 4, lambda u, v: (np.hypot((v - 60) / 15, (u + 14) / 12) + .35 * bn(u, v, 7, 6, 5140) < 1) | (np.abs(u - 9 - 3 * wave(v, 13, 5142)) < .8) & (v > 26) & (v < 84), Mat(.27, .036, 26, .2, (7, 4)), 5141, .5, 4.5)
            for i, (x, w, h, t) in enumerate(((2126, 13, 22, .35), (2146, 9, 13, -.3))): y = g1(x) + 2; S.poly([(x - w, y), (x - w * .5 + t * 10, y - h), (x + w * .5 + t * 12, y - h * .8), (x + w, y)], 6, CLAYJ.new(L=.60 + .05 * i, h=36), .3)
        one(1880, 2170, 2020, failed, base=.44, up=.46)
        def rack(S):
            W = WOODD.new(L=.60); [S.rod(x, g1(x) + 1, x + .8 * (i % 2), 387, 4, W.new(L=.56 + .03 * i), z=5, seed=5150 + i, w1=3.4) for i, x in enumerate((2576, 2611, 2644))]; S.rod(2577, 417, 2610, 393, 2.4, W, z=4, seed=5154); S.slab(2570, 386, 2650, 390.4, 4, W.new(L=.66), z=9, seed=5155, rough=.3)
            for i, x in enumerate((2583, 2597, 2626)): S.slab(x, 390, x + (9, 11, 8)[i], (405, 400, 408)[i], 2, Mat(.66, .06, 60, .3, (3, 5)), z=8, seed=5156 + i, rough=1.2)
        one(2566, 2656, 2610, rack, rim=lambda S: S.Y < 387)
        def wall_(S):                                   # 晒化了的土墙，从前晾泥挡风的
            r = np.random.default_rng(5160); X_, Y_ = S.X, S.Y; tp = np.interp(X_, [3084, 3087, 3104, 3107, 3130, 3134, 3158, 3172, 3178, 3199, 3203, 3222, 3230, 3240], [410, 376, 374, 379, 378, 387, 390, 399, 391, 389, 396, 398, 407, 413]) + 1.6 * wave(X_, 13, 5161) + wave(X_, 5, 5162); m = (X_ > 3084 + 2 * wave(Y_, 11, 5163)) & (X_ < 3240) & (Y_ > tp); S.put(6 + 1.5 * bn(X_, Y_, 21, 11, 5164), m, Mat(.62, .075, 48, .35, (14, 5))); S.dig(m & (np.abs(X_ - 3166 - .35 * (Y_ - 390) - 2 * wave(Y_, 9, 5165)) < 1.4 + .12 * (410 - Y_)) & (Y_ < 408), 5, Mat(.40, .055, 34, 0), -.8); [S.dig(m & (np.abs(Y_ - y - 1.2 * wave(X_, 19, 5166 + i)) < .8) & (bn(X_, Y_, 17, 5, 5167 + i) > -.1), 2, None, -.8) for i, y in enumerate((384, 394, 404))]
        one(3080, 3246, 3162, wall_, base=.44, up=.40)
        def sweep(S):                                   # 吊水的长杆：一头压着石头，一头垂着空钩
            W = WOODD.new(L=.54); y = g1(3344); S.rod(3344, y + 2, 3342, 318, 7, W, z=6, seed=5170, w1=5, wob=.8); S.rod(3342, 336, 3352, 317, 3.4, W, z=7, seed=5171); S.rod(3282, 352, 3444, 268, 6, W.new(L=.58), z=9, seed=5172, w1=2.8, wob=1.2); S.dome(3287, 354, 9, 8, 6, STN.new(L=.60), z=11, seed=5173, rough=.2); S.rope([(3281, 347), (3293, 361)], 0, 1.6, HEMP2, 18); S.rope([(3294, 345), (3281, 360)], 0, 1.6, HEMP2, 18); S.rod(3440, 270, 3440, 352, 1.5, HEMP2, z=8, grain=False); S.rope([(3440, 352), (3443, 358), (3440, 361), (3437, 358)], 0, 1.6, Mat(.40, .03, 30, 0), 9); S.rope([(3337, 332), (3348, 327), (3338, 327), (3349, 333)], 0, 1.8, HEMP2, 16)
        one(3270, 3456, 3344, sweep, rim=lambda S: wave(S.X, 17, 5174) > -.3)
        def tree(S):                                    # 枯了多少年的一棵，根把井堵死了
            def br(x, y, a, w, n, d, r):
                k = 0
                while k < n:
                    q = r.uniform(8, 14); a += r.normal() * .17; nx, ny = x + q * math.cos(a), y + q * math.sin(a); w0 = max(1.2, w * (1 - .62 * k / n)); S.rod(x, y, nx, ny, w0 + .5, BARK, z=6 + d, w1=max(1.1, w * (1 - .62 * (k + q) / n)), seed=int(x * 3 + k), flat=.5)
                    if d < 3 and k > n * .28 and r.uniform() < .75: br(nx, ny, a + r.choice([-1, 1]) * r.uniform(.5, 1.0), w0 * .62, n * r.uniform(.4, .66), d + 1, r)
                    x, y = nx, ny; k += q
            r = np.random.default_rng(5183); y = g1(4560); br(4557, y + 3, -1.62, 25, 78, 0, r); br(4552, y - 66, -2.25, 13, 84, 1, r); br(4560, y - 70, -1.12, 15, 98, 1, r); br(4556, y - 40, -.62, 7, 46, 2, r)
            for i, (x, t, n) in enumerate(((4546, 2.75, 40), (4570, .40, 42), (4552, 2.45, 22), (4566, .75, 24))): S.rod(x, y - 9, x + n * math.cos(t), y + 1 + 2 * math.sin(t), 9 - i, BARK, z=7, w1=2.4, seed=5190 + i, wob=1.4, flat=.5)
            S.poly([(4538, y + 3), (4547, y - 14), (4550, y - 34), (4566, y - 34), (4569, y - 12), (4580, y + 3)], 6, BARK, 0)
        one(4440, 4680, 4558, tree, base=.27, up=.44, rim=lambda S: 0 * S.X > 1)
        if s.on(4440, 4680, 0, 480):                      # 只有最外面那一圈让太阳描亮，枝子交叉的地方不描
            T, a, *_ = s.big_[-1]; m = T[..., 3] > 0; P = np.pad(m, ((1, 0), (1, 0))); yy, xx = np.mgrid[0:480, a:a + T.shape[1]]; e = m & ~P[1:, :-1] & (wave(yy, 17, 5191) > -.5); T[e, :3] = RIM2; e = m & ~P[:-1, 1:] & (wave(xx, 11, 5192) > -.1); T[e, :3] = RIM2; s.C.paste(T, a, 0)
        def dry(S): [reeds(S, x, g1(x) + 1, h, n, sd) for x, h, n, sd in ((74, 40, 5, 61), (92, 28, 4, 62), (330, 22, 4, 63), (598, 34, 6, 64), (618, 22, 4, 65), (1046, 30, 6, 66), (1300, 24, 4, 67), (1940, 30, 5, 68), (2680, 24, 5, 69), (2990, 36, 6, 70), (3006, 24, 4, 71), (3612, 26, 5, 72)) if s.on(x - 40, x + 40)]
        relic(s.C, dry, base=.36, up=.26, clip=Y < s.f.G + 1, dark=.24)
    def planks(s):                                      # 塌井上头两块跳板
        if not s.on(3690, 4110, 410, 450): return
        def fn(S): W = WOODD.new(L=.60); S.slab(3694, 424, 3902, 428.6, 4, W, z=9, seed=5200, rough=.4); S.slab(3896, 424, 4106, 428.2, 4, W.new(L=.56), z=8, seed=5201, rough=.4); [S.rod(3899 + d, g1(3700) + 1, 3899 + d * 2.2, 504, 4, W.new(L=.52), z=5, seed=5202 + d) for d in (-5, 6)]; S.rod(3892, 462, 3908, 456, 2.4, HEMP2, z=11, grain=False)
        relic(s.D, fn, base=.40, up=.38, rim=lambda S: S.Y < 425, clip=s.Y >= 424, dark=.2)
    def nogreen(s):                                     # 从塌井往东一点绿都不许有：偏绿的黄拉回橙
        for B in (s.C, s.B):
            z = (B.a[..., 3] > 0) & (s.X > 3560) & (s.Y < s.f.G + 70) & ~s.f.c2; lab = KG.rgb2lab(B.a[z][:, :3]); c = np.hypot(lab[:, 1], lab[:, 2]); h = np.arctan2(lab[:, 2], lab[:, 1]); lim = 1.22 - .30 * np.clip((.72 - lab[:, 0]) / .3, 0, 1); q = h > lim; h = np.where(q, lim, h); lab[:, 1], lab[:, 2] = c * np.cos(h), c * np.sin(h); o = B.a[z]; o[q, :3] = KG.lab2rgb(lab)[q]; B.a[z] = o
    def shadow(s, items):                               # 影子：太阳在左后头，低，往右往前拉长
        B = s.T; o = np.zeros((B.h, B.w)); keep, DG.relief = DG.relief, SH.ZERO
        for im, x, y, cx in items:
            if not s.on(cx - 300, cx + 300, 0, 560): continue
            foot = int(g1(cx)); l = DG.Lay(1.); ox, oy = int(cx - 240), foot - 224; y0 = max(oy, y); q = im[y0 - y:max(0, oy + 270 - y)]; b = np.zeros((l.h, l.w), bool); h, w = q.shape[:2]; X0 = int(x - ox + l.off); c0 = max(0, -X0); b[y0 - oy:y0 - oy + h, X0 + c0:X0 + w] = q[:, c0:max(0, l.w - X0), 3] > 0; wl = np.round(top_(l.grid()[0][0] + ox + .5)) - oy; S = DG.cast(l, b, wl, 240, sx=196); u, v = int(ox - l.off - B.x0), oy - B.y0; p, t, r, n = max(u, 0), max(v, 0), min(u + l.w, B.w), min(v + l.h, B.h)
            if r > p and n > t: o[t:n, p:r] = np.maximum(o[t:n, p:r], S[t - v:n - v, p - u:r - u])
        DG.relief = keep; a = SH.layer(B, o); a[B.a[..., 3] == 0] = 0; return a
SANDB = KG.ramp([(.24, .055, 24), (.34, .076, 31), (.46, .090, 40), (.58, .094, 49), (.70, .088, 57), (.81, .070, 66), (.90, .050, 76)], 14); BRK_ = Mat(.58, .085, 36, .3, (5, 3)); HEMP2 = Mat(.60, .05, 60, 0); STL_ = KG.ramp([(.20, .040, 24), (.33, .055, 34), (.48, .066, 46), (.66, .070, 60), (.83, .060, 74), (.94, .040, 86)], 14)
