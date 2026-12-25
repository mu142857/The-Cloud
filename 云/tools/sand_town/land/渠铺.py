"""暗渠铺整条。  渠铺.py 铺 [x0 x1]   算好各层存进草稿区 _渠/ ；   渠铺.py 缩   整条缩略图；   渠铺.py 屏 名 x 脚   拼一屏
层：cliff 洞壁和井（人后面）  main 土、石沿、台阶  lower 东西  水_0…7  波光_0…7（叠亮）  近岸（人前面，速度 1）  光柱（叠亮，给 sand-light 当样子）"""
import os, sys, time; from 标杆 import rotp; from concurrent.futures import ProcessPoolExecutor; from 渠形 import *; from 背崖 import reeds; import 渠上; from 渠上 import Up
MOSS = KG.ramp([(.19, .030, 100), (.25, .042, 110), (.32, .056, 116), (.41, .070, 116), (.52, .084, 112), (.66, .092, 108)], 10)
LEAF = KG.ramp([(.22, .045, 128), (.34, .072, 124), (.50, .105, 118), (.68, .130, 112), (.82, .120, 106), (.92, .080, 100)], 12)
WFALL = KG.ramp([(.30, .022, 128), (.44, .028, 120), (.58, .032, 114), (.72, .034, 108), (.83, .034, 104), (.91, .028, 100)], 10); GATEW_ = KG.ramp([(.3, .03, 100), (.6, .036, 100), (.85, .03, 98)], 8); GATEW = Mat(.60, .034, 96, .5, (3, 22))
STL = KG.ramp([(.18, .034, 20), (.27, .044, 30), (.38, .050, 40), (.52, .055, 50), (.68, .058, 62), (.82, .054, 74), (.94, .040, 86)], 14); DK = KG.ramp([(.115, .028, 22), (.155, .034, 24), (.20, .040, 28), (.29, .050, 36), (.42, .058, 48)], 8)
STONE_ = Mat(.56, .040, 44, .3, (9, 4)); IRON = Mat(.42, .030, 30, .2, (4, 3)); RING = [Mat(.60, .075, 36, .3, (7, 3)), Mat(.55, .085, 30, .3, (7, 3)), Mat(.64, .060, 48, .3, (7, 3))]; HEMP_ = Mat(.60, .05, 60, 0); WICK = Mat(.62, .062, 66, .3, (5, 3)); BRK = Mat(.56, .085, 34, .3, (5, 3)); NF = 8
def tint(B, m, k, h, c, dl=0.):
    m = np.broadcast_to(m, B.X.shape) & (B.a[..., 3] > 0)
    if not m.any(): return
    lab = KG.rgb2lab(B.a[m][:, :3]); k = np.broadcast_to(k, B.X.shape)[m][:, None]; t = np.array([math.cos(math.radians(h)), math.sin(math.radians(h))]) * c; lab[:, 1:] = lab[:, 1:] * (1 - k) + t * k; lab[:, 0] = np.clip(lab[:, 0] + (np.broadcast_to(dl, B.X.shape)[m]), .12, .97); B.a[m, :3] = KG.lab2rgb(lab)
def fr(x): return float(F_(np.array([float(x)]))[0])
def rr(x): return float(R_(np.array([float(x)]))[0])
class Cell(Up):
    def __init__(s, x0, y0, w, h):
        s.B, s.C, s.D, s.E = (Board(x0, y0, w, h) for _ in range(4)); s.X, s.Y = s.B.X, s.B.Y; s.f = Form(s.X, s.Y); s.wet = wet(s.X); s.L, s.hs = field(s.X, s.Y); s.L = s.L * np.where(s.Y > 560, 1 - .70 * np.clip((s.X - 4818) / 30, 0, 1), 1); s.hs = s.hs * np.where((s.X > 4830) & (s.Y > 560), .5, 1)[..., None]; s.x0, s.y0, s.w, s.h = x0, y0, w, h
    def on(s, a, b, y0=-1e9, y1=1e9): return s.x0 < b and s.x0 + s.w > a and s.y0 < y1 and s.y0 + s.h > y0
    def warm(s, B, m, k=.55): lab = KG.rgb2lab(B.a[m][:, :3]); lab[:, 1:] += s.hs[m] * (k + .5 * s.L[m])[:, None]; B.a[m, :3] = KG.lab2rgb(lab)
    # ---------------------------------------------------------------- 实土
    def earth(s):
        B, X, Y, f = s.B, s.X, s.Y, s.f; m = f.solid & (Y >= f.G); pg = (X >= 3700) & (X < 4100); d = Y - np.where(pg, np.interp(X, [p[0] for p in PIT], [p[1] for p in PIT]), f.G); day = np.exp(-np.maximum(d, 0) / 34.); Y0 = B.Y
        for cx, cy, rx, ry in ((1040, 552, 74, 60), (597, 578, 125, 42), (3000, 610, 110, 52)):
            if s.on(cx - 3 * rx, cx + 3 * rx, cy - 3 * ry, cy + 3 * ry): B.Y = B.Y - .62 * (Y - cy) * np.exp(-((X - cx) / rx) ** 2 - ((Y - cy) / ry) ** 2)
        face(B, m, .13 + .13 * s.L + .34 * day, SOLID, dark=.17, warm=.6, rough=.9, gain=.15 + .06 * day, cm=.92, crack=False); B.Y = Y0; calm(B, m, np.clip(.62 - .4 * s.L - .6 * day, 0, 1))
        h = f.hole; near = np.zeros(X.shape); q = h.copy()
        for i in range(1, 11): q = q | KG.shift(q, 0, -1, False) | (KG.shift(q, 1, 0, False) | KG.shift(q, -1, 0, False) if i % 2 else False); near = np.where((near == 0) & q & ~h, i, near)      # 离洞多远（往上、往两边量）
        near = np.where(near == 0, 99, near); shade(B, m & (near < 9 + 3 * bn(X, Y, 17, 7, 2020)) & (d > 9), .16); shade(B, m & (near < 3) & (d > 9), .12)
        lip = m & KG.shift(h, 0, -1, False) & (d > 9); B.idx(lip & (s.L > .30 + .3 * bn(X, 0 * Y, 9, 9, 2021)) & (bn(X, Y, 15, 9, 2023) > .05), .24 + .42 * s.L, G, 0)      # 洞顶的下沿让光擦着
    def big(s):                                          # 土里埋的大东西：一屏最多一样，隔几屏留一屏空的
        B, X, Y, f = s.B, s.X, s.Y, s.f; ok = f.solid & (Y > f.G + 14); lit = .20 * s.L
        def trough(S):                                   # 断掉的旧渠：烧出来的大陶管，三截错开，断口露着里头
            for i, (xa, ya, xb, yb, sd) in enumerate(((505, 556, 566, 562, 1), (572, 571, 632, 583, 2), (646, 583, 690, 604, 3))):
                M = RING[i % 3].new(L=(.57, .52, .55)[i]); S.rod(xa, ya, xb, yb, 34, M, z=2, seed=sd, flat=.30); t = math.atan2(yb - ya, xb - xa)
                for k in (0, 1): cx, cy = (xa + 4 * math.cos(t), ya + 4 * math.sin(t)) if k == 0 else (xb - 3, yb - 2); (k == 0) and S.rod(cx + 19 * math.sin(t), cy - 19 * math.cos(t), cx - 19 * math.sin(t), cy + 19 * math.cos(t), 8, M.new(L=.60), z=11, seed=sd + 7, flat=.4)
                e = (S.X - xb) * math.cos(t) + (S.Y - yb) * math.sin(t); br = (e > -9 - 5 * bn(S.X, S.Y, 6, 5, 40 + i)) & (np.abs(-(S.X - xb) * math.sin(t) + (S.Y - yb) * math.cos(t)) < 13) & (e < 4); S.dig(br & (S.I >= 0), 9, Mat(.26, .035, 24, 0), -.6)
        def halfjar(S): jar(S, 1052, 506, [(0, 27), (5, 28), (9, 23), (22, 36), (44, 45), (66, 41), (86, 27), (94, 20)], CLAYJ.new(L=.56), .34, 2, lambda u, v: (u > 9 + 7 * bn(u, v, 11, 9, 51)) & (v < 74 + .5 * u), Mat(.30, .040, 28, .2, (7, 4)), 52, .30, 4.)      # 半只大缸：烧裂了，就地埋的
        def wall_(S):                                    # 塌了一面的砖墙：左边还站着，右边一块一块往下掉
            r = np.random.default_rng(61); ca, sa = math.cos(.16), math.sin(.16)
            for j in range(8):
                y = 648 - j * 9.4; x = 2952 + (j % 2) * 9 + r.uniform(-2, 2); n = int(7 - j * .6 - r.integers(0, 2) * (j > 3))
                for i in range(n):
                    if r.uniform() < .10 + .03 * j: continue
                    t = max(0, i - (4 - j * .4)); k = r.uniform(-.06, .06) + .13 * t; ux, uy = i * 19 + 3.5 * t, y - 648 + 3.2 * t * t + r.uniform(-.9, .9); k += .16; cx, cy = x + ux * ca - uy * sa, 640 + ux * sa + uy * ca; c_, s_ = math.cos(k), math.sin(k); q = [(-8.6, -3.8), (8.6 - r.uniform(0, 2), -3.8), (8.6, 3.8 - r.uniform(0, 1)), (-8.6, 3.8)]; S.poly([(cx + a * c_ - b * s_, cy + a * s_ + b * c_) for a, b in q], 5 + r.uniform(0, 1.6), BRK.new(L=.54 + r.uniform(-.07, .06), h=34 + r.uniform(-6, 12)), r.uniform(-.4, .4))
        def roots(S):                                    # 东头那边来的大树根
            for i, (x, y, a, w, n) in enumerate(((4796, 470, 2.55, 17, 215), (4800, 548, 2.35, 11, 150), (4790, 452, 2.95, 9, 190), (4806, 610, 2.5, 7, 80))):
                r = np.random.default_rng(700 + i); px, py, k = x, y, 0
                while k < n and py < 700: a += r.uniform(-.20, .20) + .05 * (2.5 - a); q = r.uniform(10, 17); w0 = w * (1 - k / n) ** .8 + 1.4; nx, ny = px + q * math.cos(a), py + q * math.sin(a); S.rod(px, py, nx, ny, w0, Mat(.50, .052, 42, .35, (9, 3)), z=4 + i, w1=w * (1 - min(k + q, n) / n) ** .8 + 1.4, seed=i * 40 + int(k), wob=.6, flat=.4); (r.uniform() < .55) and rootline(S, nx, ny, r.uniform(26, 60), a + r.choice([-1, 1]) * r.uniform(.5, 1.0), w0 * .4, 740 + i * 31 + int(k), z=3 + i, M=Mat(.48, .050, 42, .3, (9, 3))); px, py = nx, ny; k += q
        for a, b, y0, y1, fn in ((480, 720, 520, 640, trough), (980, 1130, 480, 640, halfjar), (2900, 3140, 540, 670, wall_), (4480, 4830, 430, 720, roots)):
            if not s.on(a, b, y0, y1): continue
            old = B.a.copy(); T = Board(B.x0, B.y0, B.w, B.h); relic(T, fn, base=.25, up=.24, amb=lit, clip=ok, dark=.17); m = T.a[..., 3] > 0
            if fn in (trough, halfjar):                  # 土盖住一部分：边上让土咬进来，底下埋着，缸里头填满
                q = m.copy(); dep = np.zeros(X.shape)
                for _ in range(9): q = q & KG.shift(q, 0, 1, False) & KG.shift(q, 0, -1, False) & KG.shift(q, 1, 0, False) & KG.shift(q, -1, 0, False); dep += q
                n = 1.0 * bn(X, Y, 23, 9, 2017) + .5 * bn(X, Y, 7, 4, 2018); cov = dep < (.4 + 2.0 * n)
                if fn is halfjar: u, v = rotp(X, Y, 1052, 506, .34); cov |= v > 62 + 9 * n - .25 * u; cov |= (u > 9 + 7 * bn(u, v, 11, 9, 51)) & (v > 27 + 4 * n + .35 * (u - 10))
                else: ax = np.interp(X, [505, 566, 632, 690], [556, 563, 581, 603]); cov |= (Y > ax + np.interp(X, [505, 566, 572, 632, 646, 690], [12, 9, 4, 7, 16, 18]) + 5 * n) | (X < 515 + 6 * n)
                m &= ~cov; sh_ = m & ~KG.shift(m, 0, -2, False)
                B.a[m] = T.a[m]; shade(B, sh_, .06); r_ = ~m & ok & (KG.shift(m, 0, 1, False) | KG.shift(m, 0, 2, False) | KG.shift(m, 1, 1, False)); shade(B, r_, .07)
            else: B.a[m] = T.a[m]
    # ---------------------------------------------------------------- 洞壁
    def wall(s):
        C, X, Y, f = s.C, s.X, s.Y, s.f; m = f.rooms & (Y >= f.G); T = Board(C.x0, C.y0, C.w, C.h); dip = .019 * X
        v = .27 + .50 * s.L + .05 * bn(X, Y, 70, 40, 2030); q = m.copy(); dep = np.zeros(X.shape)
        for i in range(12): q = q & KG.shift(q, 0, 1, False); dep += q
        v = v - .11 * np.exp(-dep / 5.) * (Y < f.F); T.X = X + 3170; T.Y = Y + dip - 210; face(T, m, v, CAVEQ, dark=.17, warm=.5, rough=1.5, gain=.17, rib=.06, cm=.88, crack=False); C.a[m] = T.a[m]; calm(C, m, np.where(f.tun & (Y < f.F - 100), .9, .62) * (1 - s.L)); tint(C, m, .32 * (1 - .7 * s.wet) * (1 - .5 * s.L), 34, .076)
        # 凿痕：只在几处，一片朝一个方向，长短轻重都不一样
        for i, (cx, cy, rx, ry, an, n) in enumerate(((330, 795, 50, 24, 1.05, 46), (705, 740, 46, 30, 1.95, 48), (1255, 790, 40, 24, 1.1, 38), (1700, 632, 44, 17, 2.0, 34), (2440, 775, 54, 26, 1.0, 50), (2690, 600, 34, 16, 2.05, 24), (3240, 742, 50, 30, 1.9, 46), (3700, 730, 40, 26, 1.05, 34), (1500, 930, 60, 20, 1.9, 40), (3190, 912, 30, 20, 1.1, 20))):
            if not s.on(cx - rx - 20, cx + rx + 20, cy - ry - 20, cy + ry + 20): continue
            r = np.random.default_rng(2300 + i)
            for _ in range(n):
                a, b = r.normal() * .5, r.normal() * .5; x, y = cx + a * rx, cy + b * ry; t = an + r.normal() * .10; l = r.uniform(4, 13) * (1.2 - .5 * math.hypot(a, b)); u = (X - x) * math.cos(t) + (Y - y) * math.sin(t); w = -(X - x) * math.sin(t) + (Y - y) * math.cos(t) + .02 * u * u; e = np.abs(u) < l / 2; shade(C, m & e & (np.abs(w) < .9), .13 + .05 * r.uniform()); hi = m & (np.abs(u) < l * .4) & (np.abs(w - 1.5) < .7); lab = KG.rgb2lab(C.a[hi][:, :3]); lab[:, 0] += .025 + .07 * s.L[hi]; C.a[hi, :3] = KG.lab2rgb(lab)
        # 从前的水位，越往下越湿
        t_ = f.tun & (Y > f.F - 60); d = f.F - Y
        for i, (h, k) in enumerate(((38, .5), (27, .75), (17, 1.))): z = t_ & (np.abs(d - h - 1.4 * wave(X, 67, 2035 + i)) < .7 + .4 * k) & (bn(X, 0 * Y, 47, 5, 2038 + i) > .05 - .35 * k); lab = KG.rgb2lab(C.a[z][:, :3]); lab[:, 0] += .03 + .05 * k * s.L[z]; lab[:, 1:] *= .75; C.a[z, :3] = KG.lab2rgb(lab)
        dl = d - 13 - 8 * s.wet - 5 * bn(X, 0 * Y, 33, 9, 2041) - 2 * bn(X, 0 * Y, 9, 9, 2042); z = t_ & (dl < 0); shade(C, z, .14); tint(C, z, .32 + .30 * s.wet, 150, .026)
        p = f.pond; dp = f.PF - Y; z = p & (dp < 24 + 7 * bn(X, 0 * Y, 33, 9, 2045)); shade(C, z, .12); tint(C, z, .5, 155, .026)
        dr = f.tun & (Y - f.R < (12 + 48 * s.wet) * np.clip(bn(X, 0 * Y, 7, 9, 2043) * 1.7 - .55, 0, 1) + 3 * bn(X, Y, 5, 9, 2044)); shade(C, dr, .12); tint(C, dr, .3 * s.wet, 140, .03); s.warm(C, m)
        mo = m & (X < 1040) & (Y > 900); shade(C, mo, np.clip((1040 - X) / 50, 0, 1) * .5); mo = f.cha & (X > 3225); shade(C, mo, np.clip((X - 3225) / 40, 0, 1) * .5)      # 通别处的口子，越往里越黑
        # 塌下来的土堆
        for z, amb in ((f.tal1, .30), (f.tal2, .40)):
            if z.any():
                T = Board(C.x0, C.y0, C.w, C.h); T.X = X; T.Y = Y * .55 + .2 * np.abs(X - (1476 if amb < .35 else 4176)) + 40; face(T, z, amb - .06 + .42 * s.L, SOLID, dark=.17, warm=.8, rough=3.2, gain=.26, cm=.95, crack=False); C.a[z] = T.a[z]; calm(C, z, .8 * (1 - s.L)); tint(C, z, .3, 36, .07); r = np.random.default_rng(90); jj = np.argwhere(z)
                a, b = (1360, 1620) if amb < .35 else (4040, 4332)
                def st(S, a=a, b=b, r=r):
                    for i in range(34):
                        x = r.uniform(a + 6, b - 6); y = r.uniform(fr(x) - 92, fr(x)); k = 2 + 5 * r.uniform() ** 2; S.dome(x, y, k * 1.4, k, 4, STONE_.new(L=.55 + r.uniform(-.05, .05), h=40 + r.uniform(-12, 14)), z=5, seed=i + 91, rough=.35, sq=2.6)
                top3 = z & ~KG.shift(z, 0, 2, False); relic(C, st, base=.28, up=.34, amb=.42 * s.L, clip=z & ~top3, dark=.17); s.warm(C, z)
                go = (X < 1480) if amb < .35 else (X > 4172); e = z & ~KG.shift(z, 0, 1, False) & go; C.idx(e, .38 + .54 * s.L + .10 * bn(X, Y, 9, 5, 2050), STL, 0); e = z & KG.shift(e, 0, 1, False) & go; C.idx(e, .28 + .50 * s.L, STL, 0)
        s.wells(); s.damp()
    def wells(s):
        C, X, Y, f = s.C, s.X, s.Y, s.f
        for x, (kind, k) in WELL.items():
            if not s.on(x - 40, x + 40): continue
            z = (np.abs(X + .5 - x) < 13) & f.well & ~f.rooms; u = (X + .5 - x) / 13; dn = np.clip((f.R - Y) / 180, 0, 1); lum = np.where(kind == '根', .5, k) * (.62 + .34 * dn); lum = lum * (np.where(Y > 632, .34, 1.) if x == 900 else .62 if x == 1190 else np.where(Y > f.OF, .30, 1.) if x == 1810 else .16 + .84 * np.clip((u + .18 * bn(X, Y, 5, 31, 2053) - .02) / .32, 0, 1) if x == 2800 else 1.); bow = 5 * np.sqrt(np.clip(1 - u * u, 0, 1)); un = u + .10 * bn(X, Y, 9, 22, 2049); jy = np.mod(Y - bow + 1.2 * bn(X, 0 * Y, 7, 9, 2048), 15); rc = cellrand(np.floor((Y - bow) / 15), 0 * Y + x, 2047)
            C.idx(z, .10 + lum * (.92 - .62 * np.abs(un) ** 1.7) + .07 * (rc - .5) + .05 * bn(X, Y, 5, 17, 2050) - (.13 * (jy < 1.1) - .07 * ((jy >= 1.1) & (jy < 2.2))) * (.5 + lum), KG.ramp([(.20, .040, 24), (.33, .055, 34), (.48, .066, 46), (.66, .070, 60), (.83, .060, 74), (.94, .040, 86)], 14), 1)
            def rings(S, x=x):                           # 陶圈：一节一节套上去，坏过的换成石头
                for i, y in enumerate(np.arange(380, 800, 15)):
                    for sd in (-1, 1): r = float(cellrand(np.array(i * 2.), np.array(float(x + sd)), 2051)); S.slab(min(x + sd * 13, x + sd * 19), y + (r - .5) * 1.4, max(x + sd * 13, x + sd * 19), y + 14.2, 4, STONE_ if r > .80 else RING[i % 3], z=3, seed=int(x + i * 7 + sd), rough=.5)
            relic(s.B, rings, base=.27, up=.34, amb=.34 * k * np.clip(1 - np.abs(np.abs(X - x) - 13) / 5, 0, 1) - .06, clip=f.solid & (Y < f.R - 1) & (Y > f.G + 2) & (np.abs(X + .5 - x) >= 13) & (np.abs(X - x) < 20), dark=.17)
        if s.on(3080, 3120, 780, 900):                    # 岔渠的竖井：砖圈从水里立起来
            z = f.sh; u = (X + .5 - 3100) / 13; C.idx(z & ~f.cha, .14 + .20 * (1 - np.abs(u) ** 1.7) + .05 * bn(X, Y, 5, 9, 2052) - .10 * (np.mod(Y - 4 * np.sqrt(np.clip(1 - u * u, 0, 1)), 9) < 1), STL, 1)
            relic(s.B, lambda S: [S.slab(a + r_, 789 + 9 * i, a + 7.6 + r_, 797.4 + 9 * i, 5, BRK.new(L=.52 + .05 * (i * 7 % 3 - 1), h=36 + 8 * (i % 2)), z=8, seed=i + 5) for i in range(11) for a in (3079.4, 3113) for r_ in (.8 * (i % 2),)], base=.28, up=.30, amb=.2 * s.L, clip=~f.sh & (Y > f.F + 1) & (Y < 882), dark=.17)
    def damp(s):
        C, X, Y, f, w = s.C, s.X, s.Y, s.f, s.wet; m = f.rooms & (Y > f.OF + 9); d = np.where(f.pond, f.PF - Y, f.F - Y); q = .8 * bn(X, Y, 23, 11, 2070) + .7 * bn(X, Y, 6, 5, 2071) + .3 * bn(X, Y, 3, 3, 2076) + .9 * np.exp(-np.maximum(d, 0) / 10.) + .9 * np.exp(-np.maximum(Y - f.R, 0) / 13.) - .75 * np.clip(np.minimum(d - 16, Y - f.R - 20) / 14, 0, 1) * (X < 4640) - (1.62 - 1.02 * w) - 1.4 * np.exp(-((X - 4560) / 26) ** 2) * (d > 14) - .6 * np.exp(-((X - 4200) / 150) ** 2); z = m & (q > 0) & (w > .12) & ~f.c2; C.idx(z, .12 + .60 * s.L + .20 * np.clip(q, 0, 1) + .12 * bn(X, Y, 4, 3, 2072), MOSS, 1); e = z & ~KG.shift(z, 0, -1, False) & (bn(X, Y, 3, 3, 2073) > 0); shade(C, e, .2)
        def fn(S):
            for i in range(int(s.x0 // 13) - 5, int((s.x0 + s.w) // 13) + 6):
                r = lambda k: float(cellrand(np.array(float(i)), np.array(float(k)), 2074)); x_ = 13 * (i + r(2)); ww = float(wet(x_))
                if r(1) > .04 + .55 * ww or x_ > 4715 or 4150 < x_ < 4460: continue
                rootline(S, x_, rr(x_) - 2, 7 + (12 + 48 * ww) * r(3) ** 1.6, math.pi / 2 + (r(4) - .5) * .5, 1.2 + 2.2 * ww * r(5) ** 2, 2075 + i, M=Mat(.52, .050, 44, .2, (5, 4)))
        if s.on(-60, 4860, 600, 790): relic(C, fn, base=.24, up=.24, amb=.42 * s.L, clip=f.tun, dark=.17)
        if s.on(4500, 4620): s.curtain()
    def curtain(s):                                      # 堵住井的树根：两三根粗的贴着井壁盘下来，细的从它们身上岔开，出了井口散成须
        C, X, Y, f = s.C, s.X, s.Y, s.f; ok = (f.well | f.tun) & (np.abs(X - 4560) < 60); M = Mat(.52, .052, 44, .3, (7, 4))
        def fn(S):
            for i, (a0, tw, w, y1, ph) in enumerate(((10.5, 1.0, 8, 716, 0), (-11, -.8, 6, 690, 1.1), (6, 1.6, 4.4, 737, 2.4), (-8, 1.3, 3.4, 671, 3.6), (11.5, -.4, 5.2, 664, 5.))):
                r = np.random.default_rng(900 + i); y = 372.; px = None
                while y < y1:
                    t = max(0, y - rr(4575)) / 40; u = a0 * math.cos((y - 372) * .021 * tw + ph * .3) * (1 + 1.1 * t) + r.normal() * .7; x = 4560 + u; k = 1 - (y - 372) / (y1 - 366); w_ = max(1.2, w * k ** .55)
                    if px: S.rod(*px, x, y, w_ + .3, M.new(L=.50 + .03 * (i % 3)), z=6 + 5 * math.sin((y - 372) * .021 * tw + ph) + i * .3, w1=w_, seed=i * 60 + int(y), grain=False, flat=.6)
                    if r.uniform() < .30: q = r.uniform(9, 34) * (.5 + .9 * (y > 610)); rootline(S, x, y, q, math.pi / 2 + r.normal() * .55, 1 + .22 * w_, 930 + i * 40 + int(y), z=8, M=M.new(L=.55))
                    px = (x, y); y += r.uniform(6, 11)
        relic(C, fn, base=.24, up=.36, amb=.34 * np.clip(s.L + .25 * f.well, 0, 1), clip=ok, dark=.17)
    # ---------------------------------------------------------------- 脚下
    def floors(s):
        B, X, Y, f = s.B, s.X, s.Y, s.f; r1 = lambda n: cellrand(np.floor(X / 60), 0 * X, n)
        def crust(F, m, th, seed, pal=STL):              # 一条沿：最上面让脚磨亮，往下暗，一块一块扁石头
            d = Y - F; q = m & (d >= 0) & (d < th); jw = 17 + 13 * r1(seed); jx = X + 1.2 * wave(Y, 5, 2061); j = np.floor(jx / jw); fx = jx - j * jw; r = cellrand(j, np.floor(X / 60), seed + 1); jn = fx < 1.2
            v = .28 + .50 * s.L + .10 * (r - .5) - .022 * d + .07 * bn(X, Y, 7, 3, 2063); v = np.where(d < 1, .46 + .50 * s.L + .06 * (r - .5), np.where(d < 2, v + .10, v)); v = np.where(jn & (d > 0), v - .16, v); v = np.where(d > th - 3, v * .55, v); B.idx(q, v, pal, 1); s.warm(B, q, .5); return q
        any_ = ~f.sh; H = f.W - f.F; run = f.span & ~f.sh; inj = (X >= 1744) & (X < 1984); q = crust(f.F, run & (Y < f.W + 1), np.where(H > 14, 12, H + 1), 2062); tint(B, q & (Y - f.F > 3), .45, 140, .03); crust(f.F, inj & ~f.jiao, 11, 2064)
        a, b, ya, yb, n = STEP
        if s.on(a, b): shade(B, (np.mod(X - a, (b - a) / n) < 1.1) & (X > a) & (X < b) & (Y >= f.F) & (Y < f.F + 7), .3)
        crust(f.OF, (X >= 1560) & (X < 2824) & ~f.well, 6, 2066); crust(632, (X >= 866) & (X < 984) & ~f.well, 5, 2068)
        crust(f.PF, (X >= 3300) & (X < 4000) & (f.PF > f.F + 16) & ~f.gut & f.solid | (X >= 3300) & (X < 4000) & (f.PF > f.F + 16) & f.solid, 9, 2070); crust(f.JF, (X >= 1004) & (X < 1958) & f.solid, 6, 2072); crust(f.CF, (X >= 3058) & (X < 3272) & f.solid, 6, 2074); z = (X >= 1360) & (X < 1560) & ~f.tun; crust(f.s1, z & f.solid & (f.s1 < f.R - 2), 6, 2076); crust(f.s2, (X >= 3900) & (X < 4330) & f.solid & (f.s2 < f.R - 2), 7, 2078)
        # 石槽：水从黑水塘头顶上走过去，底下几根石垛子撑着
        if s.on(3290, 4010):
            d = Y - f.F; g = f.gut & (Y >= f.F) & (Y < f.F + 25) & ~(f.pond & (d > 24)); B.a[f.gut & (d >= 0) & (d < 25), 3] = 0; r = lambda S: None; crust(f.F, f.gut & (d < 11), 11, 2062)
            j = np.floor((X + 3 * wave(Y, 9, 2090)) / 34); q = f.gut & (d >= 15) & (d < 25 + 1.6 * wave(X, 23, 2091)); fx = np.mod(X + 3 * wave(Y, 9, 2090), 34); B.idx(q, .30 + .44 * s.L + .10 * (cellrand(j, 0 * j, 2092) - .5) - .020 * (d - 15) + .07 * bn(X, Y, 9, 4, 2093) + .12 * (d < 16.5) - .18 * (fx < 1.2), STL, 1); tint(B, q, .35, 140, .034); mo = q & (d > 20 + 3 * bn(X, Y, 9, 5, 2094)) & (bn(X, 0 * Y, 19, 9, 2095) > .0); B.idx(mo, .16 + .4 * s.L + .1 * bn(X, Y, 4, 3, 2096), MOSS, 1)
            C = s.C
            def piers(S):
                for i, x in enumerate((3468, 3596, 3722, 3838)):
                    y0, y1 = fr(x) + 22, float(at(POND, x)) + 1; y = y1; rn = np.random.default_rng(i + 95)
                    while y > y0: h = rn.uniform(9, 15); w = 12 + 7 * np.exp(-(y - y0) / 12) + rn.uniform(-1.6, 1.6); S.slab(x - w, max(y - h, y0 - 2), x + w, y, 7, STONE_.new(L=.52 + rn.uniform(-.05, .05), h=44 + rn.uniform(-8, 20)), z=6, seed=int(y) + i, rough=1.2, bev=2.6); y -= h + .2
            relic(C, piers, base=.25, up=.30, amb=.40 * s.L - .02, clip=f.pond, dark=.17); mo = (C.a[..., 3] > 0) & f.pond & (np.abs(X - np.array([3468, 3596, 3722, 3838])[np.argmin(np.abs(X[..., None] - np.array([3468, 3596, 3722, 3838])), -1)]) < 20) & (f.PF - Y < 16 + 9 * bn(X, Y, 9, 7, 2097)); tint(C, mo, .6, 130, .04)
        # 井口和竖井上搭的板：人走在上面，梯子从板缝里穿过去
        for x, y in ((900, 632), (1810, float(at(OLDF, 1810))), (2300, 640), (2800, 632), (3100, 788)):
            if s.on(x - 16, x + 16, y - 9, y + 9): y = round(y); q = (np.abs(X + .5 - x) < 14) & (Y >= y) & (Y < y + 3); B.idx(q, np.where(Y == y, .80, .44) + .1 * bn(X, Y, 9, 2, 2098), STL, 0)
        # 水的两头、石槽的两头：一堵石头墙
        for i, (x, sd) in enumerate(((1744, -1), (1984, 1), (3290, -1), (4010, 1))):
            if not s.on(x - 24, x + 24): continue
            def end(S, x=x, sd=sd, i=i):
                rn = np.random.default_rng(i + 120); y = fr(x) + 11
                while y < fr(x) + 66: h = rn.uniform(9, 14); w = rn.uniform(11, 16); a, b = (x - 2, x + w) if sd < 0 else (x - w, x + 2); S.slab(a, y, b, y + h, 6, STONE_.new(L=.52 + rn.uniform(-.05, .05), h=46 + rn.uniform(-8, 16)), z=6, seed=int(y) + i, rough=1., bev=2.6); y += h - .3
            relic(B, end, base=.25, up=.28, amb=.30 * s.L, clip=f.solid | f.wm, dark=.17)
        if s.on(3290, 4010):
            mg = np.broadcast_to(f.magn, X.shape); un = np.roll(mg, 3, 0) & ~mg & (B.a[..., 3] > 0); shade(B, un, .14); d = Y - f.PF; P = np.pad(np.broadcast_to(f.PF, X.shape), ((0, 0), (1, 1)), 'edge'); jn = (P[:, 2:] != P[:, 1:-1]) & mg; k_ = np.floor(f.PF * 7.)
            B.idx(mg, np.where(d < 1, .52 + .46 * s.L, np.where(d < 2, .40 + .46 * s.L, .33 + .42 * s.L - .025 * d)) + .08 * (cellrand(k_ + 0 * X, 0 * X, 2099) - .5) + .06 * bn(X, Y, 7, 3, 2100) - .16 * (jn & (d > 0)) - .12 * (d > 7), STL, 1); s.warm(B, mg, .5); mo = mg & (d > 4) & (bn(X, Y, 7, 4, 2101) > .15); B.idx(mo, .18 + .4 * s.L, MOSS, 1)
        nb = f.solid & (f.span | f.gut) & (Y >= f.N) & (Y < f.N + 40) & (Y > f.F + 40); shade(B, nb & (Y > f.N + 2), .13); e = nb & (Y < f.N + 1); B.idx(e, .22 + .38 * s.L, G, 0)
        e = f.solid & (Y >= f.PW) & KG.shift(f.pw, 0, 1, False); B.idx(e, .24 + .3 * s.L, G, 0)
    # ---------------------------------------------------------------- 梯子、小东西、水闸
    def ladders(s):
        D, X, Y, f = s.D, s.X, s.Y, s.f; W = WOODD.new(L=.50)
        for x, y0, y1 in ((900, 392, fr(900)), (2300, 376, fr(2300)), (2800, 382, fr(2800)), (3100, 785, 950)):
            if not s.on(x - 12, x + 12, y0, y1): continue
            def lad(S, x=x, y0=y0, y1=y1): [S.rod(x + d, y1 + 1, x + d * .96, y0, 2.6, W, z=14, seed=int(x + d), grain=False) for d in (-6, 6)]; [S.rod(x - 7, y + .4 * (i % 2), x + 7, y - .4 * (i % 3), 2., W.new(L=.46 + .03 * (i % 3)), z=16, seed=i, grain=False) for i, y in enumerate(np.arange(y1 - 7, y0, -8.))]
            if x == 2800: relic(D, lambda S: (lad(S), S.rod(2810, 384, 2811, 712, 1.5, HEMP_, z=20, grain=False)), base=.20, up=.05, amb=-.06, clip=(Y >= y0) & (Y <= y1), dark=.16)
            else: s.rel(D, lad, base=.22, up=.26, clip=(Y >= y0) & (Y <= y1))
    def lamps(s):                                       # 人留下的小灯和旁边的东西
        C, X, Y, f = s.C, s.X, s.Y, s.f
        for x, k, v in FIRE:
            if not s.on(x - 90, x + 90): continue
            y = round(fire_y(x, k)); ln = lambda S, x=x, y=y: (S.dome(x, y + 2.5, 4.6, 2.4, 3, CLAYJ.new(L=.62), z=12, seed=int(x)), S.rod(x + 3, y + 1.6, x + 6.4, y + .4, 1.8, CLAYJ.new(L=.62), z=13, grain=False))
            if k == 0:
                so = f.tun & (np.abs(X - x - 3 * wave(Y, 17, x)) < 4 + .22 * (y - 11 - Y)) & (Y < y - 9) & (bn(X, Y, 9, 13, x + 1) > -.5); shade(C, so, .20 * np.clip(1 - (y - 11 - Y) / 40, 0, 1))
                def niche(S): q = (np.abs(S.X - x) < 8) & (S.Y > y - 12 + ((S.X - x) / 8) ** 2 * 6) & (S.Y < y + 4); S.put(0, q, Mat(.40, .06, 46, 0), -.3, over=True); S.slab(x - 11, y + 3.6, x + 11, y + 7.4, 4, STONE_, z=3, seed=5); ln(S)
                s.rel(C, niche)
            elif k == 1: s.rel(s.D, lambda S: (S.dome(x, y + 9, 13, 5, 7, STONE_.new(L=.54), z=6, seed=21, rough=.14, sq=2.6), ln(S)), clip=Y < y + 14)
            else:
                g = lambda q: float(at(JIAO, q))
                def left(S):                            # 歇过夜的地方：卷起来的草席，一只碗，靠墙的铁锹，钉子上挂的布
                    ln(S); S.rod(1356, g(1356) - 5, 1394, g(1394) - 5, 10, WICK.new(L=.58), z=8, seed=31, wob=.6); [S.rod(q, g(q) - 10, q + .6, g(q), 1.6, HEMP_, z=19, grain=False) for q in (1364, 1385)]; S.dome(1437, g(1437) - 2, 5, 3, 3, CLAYJ.new(L=.58, h=52), z=8, seed=33)
                    S.rod(1474, g(1474) - 1, 1466, g(1474) - 47, 2.4, WOODD.new(L=.56), z=7, seed=34, grain=False); S.poly([(1469.5, g(1474) - 13), (1476, g(1474) - 14), (1479, g(1474) - 3), (1475, g(1474)), (1471, g(1474) - 3)], 9, IRON.new(L=.50))
                    S.poly([(1322, g(1322) - 50), (1336, g(1322) - 52), (1339, g(1322) - 36), (1334, g(1322) - 22), (1330, g(1322) - 27), (1325, g(1322) - 19), (1321, g(1322) - 33)], 5, Mat(.50, .075, 30, .2, (3, 9))); [S.dig((np.abs(S.X - q - .10 * (S.Y - g(1322) + 40)) < .8) & (S.Y > g(1322) - 49), 1.6, None, -.5) for q in (1327, 1333)]
                s.rel(s.D, left, clip=f.jiao)
    def flame(s, i):                                    # 灯火：一跳一跳
        X, Y = s.X, s.Y; A = Board(s.x0, s.y0, s.w, s.h); P = KG.ramp([(.60, .150, 46), (.74, .150, 62), (.86, .120, 80), (.95, .070, 94)], 6)
        for x, k, v in FIRE:
            if not s.on(x - 9, x + 12): continue
            y = round(fire_y(x, k)); w_ = 2 * math.pi * i / NF; h = (7 if k == 1 else 6 if k == 0 else 3.6) + 1.1 * math.sin(w_ + x) + .6 * math.sin(2 * w_ + 1.3); sw = .8 * math.sin(w_ + .7 * x); t = (y + .5 - Y) / h; m = (t >= 0) & (t < 1) & (np.abs(X - x - 6 - sw * t ** 1.5 * 2) < (2.1 if k < 2 else 1.4) * np.sqrt(np.clip(np.sin(np.pi * np.clip(t + .12, 0, 1)), 0, 1)) + .15); A.idx(m, 1.0 - .75 * t ** 1.3, P, 0)
        return A.a
    def rel(s, B, fn, base=.26, up=.34, k=.46, a0=-.08, clip=None, edge=.30):
        T = Board(B.x0, B.y0, B.w, B.h); relic(T, fn, base=base, up=up, amb=k * s.L + a0, clip=clip, dark=.17); m = T.a[..., 3] > 0; e = m & ~KG.shift(m, 0, 1, False); P = np.pad(m, ((0, 0), (1, 1))); e2 = m & (~P[:, 2:] | ~P[:, :-2]) & ~e; lab = KG.rgb2lab(T.a[..., :3]); lab[..., 0] = np.minimum(lab[..., 0] + edge * s.L * e + .4 * edge * s.L * e2, .95); lab[..., 1:] += (s.hs * .6 + s.L[..., None] * np.array([.0, .02])) * (e | e2)[..., None]; T.a[..., :3] = KG.lab2rgb(lab); B.a[m] = T.a[m]; return m
    def things(s):
        D, X, Y = s.D, s.X, s.Y
        for p in J['props']:
            if p['inside'] or not s.on(p['left'] - 9, p['left'] + p['w'] + 9, p['top'] - 9, p['foot'] + 9): continue
            x0, y1 = p['left'], round(p['foot']); up_ = p['foot'] < 480; f_ = lambda S, p=p: prop(S, p, x0 + p['w'] / 2, y1); cl = (Y < y1 + 1) & (Y >= round(p['top'])) & (X >= round(x0)) & (X < round(x0) + p['w'])
            if up_: relic(s.E, f_, base=.38, up=.42, clip=cl, rim=lambda S, p=p: S.Y < p['top'] + p['h'] * .6, dark=.2)
            else:
                s.rel(s.E, f_, base=.27, up=.34, clip=cl)
                for lx, rr_ in ((2300, 190), (3390, 230), (2830, 110), (4200, 230)):      # 井光照过来，东西在墙上拖一条影子
                    dx = p['x'] - lx
                    if 20 < abs(dx) < rr_ and p['foot'] > 700: sg = 1 if dx > 0 else -1; hh = p['h'] * .72; t = (Y - (y1 - hh)) / hh; c_ = p['x'] + sg * (p['w'] * .30 + (1 - t) * min(abs(dx) * .30, 26)); z = s.f.tun & ~s.f.tal2 & (t > 0) & (Y < y1) & (np.abs(X - c_) < p['w'] * .44 * np.clip(1.25 * np.minimum(t * 3, 1), 0, 1) + bn(X, Y, 5, 5, 3060)); shade(s.C, z, np.where(z, .16 * (1 - abs(dx) / rr_ * .6), 0))
        n = (336, fr(336) - 44)                          # 不点了的灯龛，上头一片熏黑的
        if s.on(300, 370):
            C = s.C; sm_ = s.f.tun & (np.abs(X - 336 - 3 * wave(Y, 17, 3010)) < 5 + .22 * (n[1] - 12 - Y)) & (Y < n[1] - 11) & (bn(X, Y, 9, 13, 3011) > -.5); shade(C, sm_, .24 * np.clip(1 - (n[1] - 12 - Y) / 44, 0, 1))
            def niche(S): x, y = n; q = (np.abs(S.X - x) < 7) & (S.Y > y - 13 + ((S.X - x) / 7) ** 2 * 6) & (S.Y < y); S.put(0, q, Mat(.24, .03, 24, 0), -.6, over=True); S.slab(x - 10, y - .5, x + 10, y + 3.4, 4, STONE_, z=3, seed=5); S.dome(x + 2, y - 1.6, 3.6, 2, 2, CLAYJ.new(L=.60), z=5, seed=6)
            s.rel(C, niche)
        if s.on(1170, 1210) and s.y0 < 420:              # 1190 井口的木格栅
            gy = float(at(TOP, 1190)); s.rel(D, lambda S: (S.slab(1174, gy - 1, 1206, gy + 4, 5, WOODD.new(L=.60), z=16, seed=91, rough=.5), [S.dig((np.abs(S.X - 1177.5 - 5 * i) < 1.1), 7, Mat(.26, .03, 24, 0), -.5) for i in range(6)]))
        s.lamps()
        if s.on(420, 445): s.rel(D, lambda S: (S.rod(433, 380, 433.6, 700, 1.4, HEMP_, z=20, grain=False), S.poly([(426, 700), (441, 700), (439, 716), (428, 716)], 20, WOODD.new(L=.54)), S.rod(426, 700.6, 441, 700.6, 2, IRON, z=23, grain=False), S.rod(427.4, 710, 439.6, 710, 1.6, IRON, z=23, grain=False), S.rope([(427, 700), (433.6, 693), (440, 700)], 0, 1.3, HEMP_, 21)), clip=Y > s.f.G + 3)
        if s.on(2990, 3060): s.rel(D, lambda S: [S.dome(x, fr(3020) + y - ry * .55, rx, ry, 6, STONE_.new(L=.56 + .03 * (i % 3), h=38 + 8 * (i % 3)), z=6 + i * .3, seed=100 + i, rough=.18, sq=2.4) for i, (x, y, rx, ry) in enumerate(((2996, 0, 9, 6), (3009, 0, 8, 7), (3003, -9, 7, 5)))])
        if s.on(-40, 60): s.mouth()
        if s.on(4700, 4900): s.gate()
    def sluice(s):                                      # 7 号水闸：侧着的厚木板连着上头的绳子，一整张。x 4823～4837，脚下 10 像素泡在水里；开闸整张往上提 92
        T = Board(s.x0, s.y0, s.w, s.h)
        if not s.on(4800, 4860): return T.a
        X, Y, f = s.X, s.Y, s.f; y1 = fr(4830) + 10; y0 = y1 - 102
        def fn(S):                                      # 三块厚竖板拼的，晒白又泡绿的木头，跟红墙不是一个颜色；三道横档，水线以下发黑
            for a, b, L_ in ((4820, 4826.6, .68), (4826.8, 4833.6, .60), (4833.8, 4840, .53)): S.slab(a, y0 + (1 if a < 4826 else 0), b, y1, 7, GATEW.new(L=L_), z=9, seed=int(a), rough=.35, bev=1.6)
            for y in (y0 + 8, y0 + 40, y0 + 70): S.slab(4819.5, y, 4840.5, y + 6.5, 4, WOODD.new(L=.50, h=40), z=15, seed=int(y), rough=.4, bev=2); [S.dome(x, y + 3.2, 1.3, 1.3, 2, IRON.new(L=.66), z=20, seed=9) for x in (4823, 4830, 4837)]
            S.rod(4830, y0 + 4, 4830, y0 - 96, 2.6, HEMP_.new(L=.74), z=16, grain=False)
            for i in range(24): S.dig((np.abs(S.X - 4830) < 2) & (np.abs(S.Y - (y0 - 2 - 4 * i) - .7 * (S.X - 4830)) < .8), 1.2, None, -.7)
            S.rod(4824, y0 + 3, 4830, y0 - 6, 2, HEMP_.new(L=.66), z=18, grain=False); S.rod(4836, y0 + 3, 4830, y0 - 6, 2, HEMP_.new(L=.66), z=18, grain=False)
        s.rel(T, fn, base=.36, up=.42, k=.50, a0=.05, clip=(X >= 4820) & (X < 4840) & (Y < y1), edge=.26); on = (T.a[..., 3] > 0) & (Y >= y0); wl = y1 - 36 + 1.2 * wave(X, 7, 3233) + 1.2 * bn(X, Y, 3, 5, 3234); shade(T, on & (Y > wl), .36); shade(T, on & (Y > y1 - 18 + 3 * bn(X, Y, 4, 9, 3235)), .10); T.idx(on & (np.abs(Y - wl) < 1.1), .62 + .1 * bn(X, Y, 3, 3, 3236), GATEW_, 0)
        mz = on & (Y > wl - 3) & (bn(X, Y, 5, 9, 3230) + .5 * bn(X, Y, 3, 3, 3231) + .9 * np.exp(-(y1 - 8 - Y) / 9) > .75); T.idx(mz, .22 + .3 * bn(X, Y, 5, 4, 3232) + .2 * s.L, MOSS, 0); return T.a
    def high(s, A, i, H):                               # 板后头那一侧的水面：比平时高 H 像素（可以一列一个数）
        X, Y, f = s.X, s.Y, s.f; H = np.broadcast_to(H, X.shape); z = f.wm | ((Y < f.W) & (Y > f.F)); q = z & (X >= 4837) & (Y >= f.W - np.round(H)) & (Y < f.W + 4) & (H >= .5); d = Y - f.W + np.round(H); a = 2 * math.pi * i / NF; g = bn(X, Y * 3.1, 17, 3, 3260) * math.cos(a) + bn(X, Y * 3.1, 17, 3, 3261) * math.sin(a); A.idx(q, np.where(d < 1, .52, np.where(g > .75, .40, .16)) + .03 * bn(X, Y, 23, 3, 3262), KG.ramp([(.17, .030, 165), (.22, .036, 160), (.30, .044, 150), (.42, .056, 135), (.60, .070, 118)], 8), 0)
    def rush(s, i, p=None):                             # 提起来以后冲过来的一股：p 空着是一直在冲（循环）；p 从 0 到 1 是慢慢平下来
        X, Y, f = s.X, s.Y, s.f; A = Board(s.x0, s.y0, s.w, s.h)
        if not s.on(4560, 4960): return A.a
        a_ = i / NF; nz = 1 / math.hypot(1 - a_, a_); q_ = 1 if p is None else 1 - p; v = 11. if p is None else 7.; lp = lambda sx, sy, sd: (bn(X + v * i, Y, sx, sy, sd) * (1 - a_) + bn(X + v * (i - NF), Y, sx, sy, sd) * a_) * nz if p is None else bn(X + v * i, Y, sx, sy, sd); s.high(A, i, 7 * q_ * np.clip((X - 4834) / 26, 0, 1) ** .5)
        t = (4850 - X) / (270. if p is None else 270 + 40 * p); ks = Y - f.W; tp = -6 * q_ * np.exp(-((X - 4822) / 15) ** 2) - 3.2 * q_ * np.exp(-((X - 4780) / 24) ** 2) - 1.6 * q_ * np.exp(-((X - 4722) / 34) ** 2) + .8 * lp(7, 5, 3270); tp = np.maximum(tp, -4.5 - 9 * (X > 4797)); body = (X < 4848 + 3 * bn(X, Y, 9, 4, 3269)) & (X > 4560) & (ks >= tp) & (Y < f.N) & (t > 0) & (t < 1) & (Y > f.F + (X < 4798) * 5)
        deep = 4 + 26 * np.clip(1 - t, 0, 1) ** .7; e = 1 - np.maximum(ks, 0) / deep - .85 * t - (0 if p is None else 1.25 * p); n = .62 * lp(23, 2.2, 3271) + .40 * lp(9, 1.6, 3272); on = body & (n + 1.0 * e > .74); A.idx(on, .16 + .34 * e + .34 * n, WFALL, 0); hi = on & (n > .55 - .25 * e); A.idx(hi, .60 + .28 * n + .1 * e, WFALL, 0); cr = body & (ks < tp + 1.1) & (n + 1.1 * e > .95); A.idx(cr, .92 + .05 * n, WFALL, 0)
        r = np.random.default_rng(3280)
        for j in range(int(34 * q_)):                   # 溅起来的水珠
            u = ((i + j * 3) % NF) / NF; x = 4822 - 60 * r.uniform() ** 2 - 26 * u; y = float(W_(4800)) - 2 - 4 * r.uniform(8, 26) * u * (1 - u); a, b = int(x) - A.x0, int(y) - A.y0
            if 0 <= a < A.w and 0 <= b < A.h: A.a[b, a] = (*WFALL[7], 255); r.uniform() < .4 and a + 1 < A.w and A.a.__setitem__((b, a + 1), (*WFALL[6], 255))
        return A.a
    def lit(s):                                         # 开了闸才加的一层亮（叠亮）：绿光从右边水道里照过来
        X, Y, f = s.X, s.Y, s.f; A = np.zeros(X.shape + (3,)); n = 7 * bn(X, Y, 31, 11, 3240) + 4 * bn(X, Y, 9, 6, 3241); z0 = (f.tun | f.wm) & (Y < f.N)
        for lim, a in ((330, 14), (230, 16), (140, 18), (70, 20)): t = np.clip((5060 - X + 2 * n) / (lim + 60), 0, 1); z = z0 & (X > 4640) & (t < 1) & (np.abs(Y - f.F + 24 + n) < 26 + 46 * (1 - t)); A[z] += (np.array([.62, .92, .34]) * a)[None] * ((1 - t[z]) ** .5)[:, None]
        return np.clip(np.round(A / 6) * 6, 0, 255).astype(np.uint8)
    def mouth(s):                                        # 渠尾出口：外头的沟，亮
        C, X, Y, f = s.C, s.X, s.Y, s.f; ed = 41 + 3 * wave(Y, 23, 3001) + 1.2 * wave(Y, 7, 3002); o = f.tun & (X < ed); f0 = fr(20); Q = KG.ramp([(.62, .070, 40), (.74, .075, 50), (.84, .068, 62), (.91, .056, 74), (.955, .044, 86)], 9); C.idx(o, .80 + .16 * np.clip((f.F - Y) / 90, 0, 1) + .03 * bn(X, Y, 30, 9, 3003), Q, 1); far_ = o & (Y > f.F - 40 - 9 * wave(X, 37, 3004) - 3 * wave(X, 9, 3005) + .3 * X); C.idx(far_, .20 + .25 * np.clip((f.F - Y) / 50, 0, 1) + .14 * bn(X, Y, 40, 5, 3006), Q, 1)
        relic(C, lambda S: [reeds(S, x, f0 + 1, h, n, sd) for x, h, n, sd in ((9, 46, 6, 41), (24, 30, 4, 42), (-6, 54, 6, 43))], base=.24, up=.20, clip=o, dark=.30)
        def jamb(S):
            r = np.random.default_rng(31); y = f0 + 3
            while y > f0 - 96: h = r.uniform(6, 14); a = 37 + r.uniform(-4, 2) + 2.5 * math.sin(y * .05); S.slab(a, y - h, a + r.uniform(15, 25), y, 6, STONE_.new(L=.56 + r.uniform(-.06, .06), h=40 + r.uniform(-10, 14)), z=5, seed=int(y), rough=1.1, bev=2.4); y -= h + .2
        T = Board(C.x0, C.y0, C.w, C.h); relic(T, jamb, base=.24, up=.30, amb=.62 * np.clip((52 - X + 2 * bn(X, Y, 5, 7, 3007)) / 14, 0, 1), clip=f.tun, dark=.17); m = T.a[..., 3] > 0; lf = m & ~np.pad(m, ((0, 0), (1, 1)))[:, :-2]; T.a[lf, :3] = RIM2; C.a[m] = T.a[m]
    def gate(s):
        C, X, Y, f = s.C, s.X, s.Y, s.f; gx = GX; z = (Y >= f.R) & (Y < f.W + 10) & (X < 4798); shade(C, z & (X >= gx - 2) & (C.a[..., 3] > 0), .5); C.idx((X >= gx) & z, .75 + .25 * bn(X, Y, 17, 9, 3201), KG.ramp([(.55, .10, 122), (.72, .12, 116), (.86, .10, 110), (.95, .06, 104)], 6), 0)
        for i, (x, y, L_, a, v, wd, bd) in enumerate(TOPL): leaf(C, x, y, L_, a, v, wd, bd, clip=z)
        def fn(S):
            W = WOODD.new(L=.48)
            for i, y in enumerate(GAP[:-1]): d = (.9, 1.6, .7, 1.9, 1.0, .8, 1.3, .9, .9)[i]; S.slab(gx, y + d, 4790, y + 13.4, 5, W.new(L=(.50, .57, .46, .54, .49, .56, .47, .44, .42)[i], h=36 + 7 * (i % 3)), z=5 + (i * 5 % 3) * 1.1, seed=200 + i, rough=.7, bev=2.2); [S.dig((np.abs(S.X - x) < 1.1) & (np.abs(S.Y - y - 7.4) < 1.1), 2, IRON) for x in (4750, 4774)]
            for x in (4747, 4771): S.slab(x, GAP[0] - 6, x + 7, fr(4760) + 18, 5, W.new(L=.43), z=11, seed=x, rough=.5)
            r = np.random.default_rng(9); y = fr(4730) + 20
            while y > rr(4730) - 2: h = r.uniform(9, 15); S.slab(gx - 17 + r.uniform(-2, 2), y - h, gx + 3 + r.uniform(-1, 1), y, 7, STONE_.new(L=.54 + r.uniform(-.06, .05), h=44 + r.uniform(-8, 20)), z=9, seed=int(y), rough=1., bev=2.4); y -= h + .2
        relic(C, fn, base=.27, up=.34, amb=.20 * s.L - .02 - .10 * (X < gx + 4), clip=z, dark=.165); mz = z & (X > gx - 20) & (X < gx + 3) & (bn(X, Y, 9, 7, 3202) + .4 * bn(X, Y, 3, 3, 3203) > .1); C.idx(mz, .37 + .3 * bn(X, Y, 5, 4, 3204), MOSS, 0)
        for x, g, up, sd, n in ((4762, 3, False, 1, 7), (4741, 1, True, 2, 5), (4782, 5, False, 3, 5)):      # 板缝里挤进来的一簇：有的朝下搭着，有的让上头的板压住半片
            r = np.random.default_rng(sd + 60); y = GAP[g] + 1
            for i in range(n): a = (math.pi / 2 if not up else -math.pi / 2) + (i - (n - 1) / 2) * .42 + r.normal() * .16; L_ = r.uniform(5, 15); leaf(C, x + (i - (n - 1) / 2) * 2.6 + r.normal(), y - (4 if not up else -4) * r.uniform(0, 1), L_, a, r.uniform(.42, .92), r.uniform(.24, .44), r.normal() * .35, clip=z & ((Y >= y) if not up else (Y < y)))
        B = s.B; pl = (X >= gx - 18) & (X < 4821) & (Y >= f.F) & (Y < f.F + 5); d = Y - f.F; B.a[(X >= gx - 18) & (X < 4821) & (Y >= f.F + 5) & (Y < f.W + 9), 3] = 0; B.idx(pl, np.where(d < 1, .92, np.where(d < 2, .62, .40 - .05 * d)) + .10 * bn(X, Y, 19, 1.5, 3220) - .3 * (np.mod(X - 4722, 41) < 1.1), KG.ramp([(.20, .040, 34), (.32, .055, 40), (.46, .062, 50), (.64, .066, 66), (.84, .070, 88), (.93, .060, 98)], 12), 0); shade(C, (X >= gx - 18) & (X < 4821) & (Y >= f.F + 5) & (Y < f.F + 7), .22)
        def post(S):                                    # 板墙的另一头，石柱收在 4800
            r = np.random.default_rng(19); y = fr(4790) + 20
            while y > rr(4790) - 2: h = r.uniform(9, 15); S.slab(4785 + r.uniform(-2, 1.5), y - h, 4800 + r.uniform(-1.5, 1), y, 7, STONE_.new(L=.54 + r.uniform(-.06, .05), h=42 + r.uniform(-8, 18)), z=9, seed=int(y), rough=1.1, bev=2.6); y -= h + .2
        cz = (Y >= f.R) & (Y < f.W + 10); relic(C, post, base=.27, up=.32, amb=.26 * s.L * (X < 4792) - .02, clip=cz, dark=.17); mz = (X > 4782) & (X < 4802) & cz & (bn(X, Y, 9, 7, 3205) + .4 * bn(X, Y, 3, 3, 3206) > .2); C.idx(mz, .24 + .3 * bn(X, Y, 5, 4, 3207), MOSS, 0)
        slot = (X >= 4820) & (X < 4840) & (Y >= 562) & (Y < f.R + 2); B.a[slot, 3] = 0; sl2 = (X >= 4820) & (X < 4840) & (Y >= f.R - 4) & (Y < f.F); hole = slot | ((X >= 4796) & (X < 4842) & (Y >= f.F) & (Y < f.W + 10)); C.idx(hole, .10 + .10 * np.clip((Y - 600) / 60, 0, 1) * slot + .05 * bn(X, Y, 5, 13, 3250), DK, 1); C.a[..., :3] = np.where((pl2 := (X >= 4796) & (X < 4843) & (Y >= f.F) & (Y < f.F + 6))[..., None], 0, C.a[..., :3]); C.idx(pl2, np.where(Y - f.F < 1, .74, .40 - .05 * (Y - f.F)) + .08 * bn(X, Y, 9, 2, 3251) - .3 * (np.mod(X - 4823, 14) < 1), STL, 0); wz = f.tun & (Y < f.F); shade(C, wz & (X >= 4836), np.clip((4900 - X) / 60, 0, 1) * .20); shade(C, wz & (X >= 4813) & (X < 4836), .10 + .10 * (X > 4818))
        def frame(S):                                   # 闸槽两边的立石，顶上横一根滚木，绳子从它上头绕过去
            r = np.random.default_rng(81)
            for a, b in ((4811, 4820.5), (4839.5, 4849)):
                y = rr(4830) + 5
                while y > 560: h = r.uniform(10, 17); S.slab(a + r.uniform(-1.5, 1), y - h, b + r.uniform(-.4, .4), y, 7, STONE_.new(L=.52 + r.uniform(-.05, .05), h=42 + r.uniform(-8, 14)), z=8, seed=int(y + a), rough=.9, bev=2.4); y -= h + .2
            S.slab(4809, 551, 4851, 561, 7, WOODD.new(L=.50), z=12, seed=83, rough=.8, bev=2.4)
        u_ = np.minimum(X - 4820, 4839 - X); shade(C, sl2, .05 + .09 * (u_ < 2 + bn(X, Y, 3, 9, 3258)) + .10 * np.exp(-np.maximum(Y - f.R, 0) / 9.))      # 后墙上凹进去一条，看得见墙，提起来就不像还堵着
        def jamb(S):                                    # 洞里这一截：贴着后墙立的两道石槽，一直到路面
            r = np.random.default_rng(82)
            for a, b in ((4808, 4820.5), (4839.5, 4852)):
                y = fr(4830) + 1
                while y > rr(4830) - 8: h = r.uniform(11, 21); S.slab(a + r.uniform(-1.5, 1.5) * (a < 4830), y - h, b + r.uniform(-1.5, 1.5) * (a > 4830), y, 7, STONE_.new(L=.50 + r.uniform(-.05, .05), h=38 + r.uniform(-8, 10)), z=8, seed=int(y + a), rough=.9, bev=2.6); y -= h + .2
        relic(C, jamb, base=.24, up=.32, amb=.16 * s.L * (X < 4822), clip=(Y >= f.R - 6) & (Y < f.F) & ~sl2, dark=.17); mz = (X > 4806) & (X < 4854) & ~sl2 & (Y >= f.R) & (Y < f.F) & (bn(X, Y, 9, 11, 3255) + .4 * bn(X, Y, 3, 3, 3256) > .38); C.idx(mz, .20 + .3 * bn(X, Y, 5, 4, 3257), MOSS, 0)
        relic(B, frame, base=.27, up=.34, amb=.26 * np.exp(-np.maximum(rr(4830) - Y, 0) / 60.), clip=((Y < f.R + 7) & ~slot), dark=.17)
        def roll(S): S.dome(4830, 567, 7, 5, 5, WOODD.new(L=.60), z=14, seed=85, rough=.1); S.rod(4819, 567, 4841, 567, 2, IRON, z=12, grain=False)
        relic(B, roll, base=.30, up=.40, amb=.05, dark=.17)
    # ---------------------------------------------------------------- 会动的
    def comp(s): a = np.zeros((s.h, s.w, 3), np.uint8); [a.__setitem__(B.a[..., 3] > 0, B.a[B.a[..., 3] > 0][:, :3]) for B in (s.C, s.B, s.D)]; return a
    def water(s, i, src):
        X, Y, f = s.X, s.Y, s.f; A = Board(s.x0, s.y0, s.w, s.h); a_ = i / NF; nz = 1 / math.hypot(1 - a_, a_)
        def dn(x, y, sx, sy, seed, v=2.): return (bn(x + v * i, y, sx, sy, seed) * (1 - a_) + bn(x + v * (i - NF), y, sx, sy, seed) * a_) * nz      # 往左流，八格接回第一格
        if f.wm.any() or f.pw.any():
            for m, top, foot, still in ((f.wm, f.W, f.F, 0), (f.pw, f.PW, f.PF, 1)):
                if not m.any(): continue
                k = Y - top; v = 2. * (1 - still); row = np.floor(np.sqrt(np.maximum(k, 0) * 5.0)); amp = (.6 + k * .075) * (1 - .4 * still); dx = np.round(amp * 2.0 * dn(X, row * 7.3, 26, 5, 2082, v) + amp * dn(X, row * 7.3, 9, 5, 2083, v)).astype(int); sy = np.clip((foot - 1 - k * 1.95 + 1.2 * dn(X, row * 7.3, 15, 5, 2084, v)).astype(int) - s.y0, 0, s.h - 1); sx = np.clip(np.arange(s.w)[None] + dx, 0, s.w - 1)
                lab = KG.rgb2lab(src[sy, sx]); L = lab[..., 0]; L2 = .165 + np.maximum(L - .17, 0) * (.70 - .004 * k - .16 * still) - .0011 * k; dk = (.74 - .55 * np.clip((L - .42) / .35, 0, 1)) * (1 - .55 * np.clip((np.hypot(lab[..., 1], lab[..., 2]) - .115) / .03, 0, 1)); T = np.array([math.cos(math.radians(168)), math.sin(math.radians(168))]) * .040; lab[..., 1:] = lab[..., 1:] * (1 - dk[..., None]) * .95 + T * dk[..., None]; lab[..., 0] = np.round(np.clip(L2, .15, .95) * 34) / 34; A.put(m, KG.lab2rgb(lab)[m]) if False else A.a.__setitem__(m, np.concatenate([KG.lab2rgb(lab)[m], np.full((m.sum(), 1), 255)], 1).astype(np.uint8)); A.idx(m & (k < 1), .16 + 0 * X, MOSS, 0)
                for x, hw, br, hue, ch in (GLINT if not still else [(3420, 56, .60, 88, .035), (3661, 9, .95, 62, .090), (3661, 34, .34, 64, .075)]):
                    if not s.on(x - 3 * hw, x + 3 * hw): continue
                    fall = br * np.exp(-((X - x) / (hw * (1 + k * .012))) ** 2); r2 = np.floor(k / (1 + (k > 22))); n = .8 * dn(X, r2 * 9.1, 13 + .3 * k, 5, 2085, v) + .5 * dn(X, r2 * 9.1, 5, 5, 2086, v) + .45 * bn(X, Y, 60, 7, 2089); th = 1.02 - 1.02 * fall; g = m & (k >= 1) & (n > th) & (fall > .06); lb = np.zeros(X.shape + (3,)); lb[..., 0] = np.round(np.clip(.50 + .46 * fall + .10 * (n - th), .4, .965) * 14) / 14; lb[..., 1:] = np.array([math.cos(math.radians(hue)), math.sin(math.radians(hue))]) * ch; A.a[g, :3] = KG.lab2rgb(lb)[g]
                sk = m & (k > 1) & (dn(X, row * 5.7, 43, 5, 2087, v) > .30) & (dn(X, row * 5.7, 9, 5, 2088, v) > -.25) & (np.mod(row, 2) < 1); q = KG.rgb2lab(A.a[sk][:, :3]); q[:, 0] += .035 + .05 * s.L[sk]; q[:, 1:] += np.array([-.006, .006]); A.a[sk, :3] = KG.lab2rgb(q)
        for x, sd in ((1744, -1), (1984, 1), (3290, -1), (4010, 1)):      # 两头钻进石头洞里，往里越来越黑
            if s.on(x - 30, x + 30): e = f.wm & ~f.gut & ((X - x) * sd < 16 - .5 * np.abs(Y - f.W - 14) + 2 * bn(X, Y, 7, 3, 3024)) & ((X - x) * sd > -2); shade(A, e, .42)
        if s.on(2530, 2640): s.fall(A, i)
        s.leaves(A, i, ((4391, 24, 3),)); return A.a
    def drip(s, i):                                     # 关着闸才有的：板墙漏的水、闸板脚漏的水、水里漂的和卡着的叶子。开闸整层藏掉
        X, Y, f = s.X, s.Y, s.f; A = Board(s.x0, s.y0, s.w, s.h)
        if s.on(4820, 5080): s.high(A, i, 7)
        if s.on(4640, 4830): s.shoal(A)
        if s.on(4590, 4900): s.leak(A, i)
        s.leaves(A, i, ((4706, 13, 1), (4622, 31, 2)))
        if s.on(4790, 4870):
            y = fr(4822); r = np.random.default_rng(95)
            for j, (x, a, L_) in enumerate(((4822, 2.75, 13), (4821, 3.3, 11), (4823, 2.3, 9), (4818, 3.0, 8), (4836, .3, 10), (4838, -.2, 8))): leaf(A, x, y - 1.5 - (j % 3), L_, a, r.uniform(.45, .85), .36, r.normal() * .3, clip=Y < y)
        return A.a
    def shoal(s, A):                                    # 关着闸，板前的水浅，底下的泥和石头露出来一块；水一冲就没了
        X, Y, f = s.X, s.Y, s.f; W0 = float(W_(4790)); tp = W0 + 13 - 8 * np.exp(-((X - 4806) / 22.) ** 2) + 1.4 * wave(X, 19, 3290) + .8 * wave(X, 6, 3291); m = f.wm & (Y >= tp) & (X > 4768) & (X < 4836) & (Y < W0 + 13 + 1.5 * wave(X, 23, 3292)); A.idx(m, .22 + .16 * s.L + .06 * bn(X, Y, 9, 3, 3293) + .26 * (Y < tp + 1), KG.ramp([(.16, .030, 50), (.24, .036, 52), (.34, .044, 56), (.50, .056, 74), (.70, .060, 96)], 9), 0)
        def st(S): [S.dome(x, W0 + y, a, b, 6, STONE_.new(L=.50 + .03 * (k % 3), h=50 + 12 * (k % 2)), z=8 + k * .1, seed=300 + k, rough=.16, sq=2.4) for k, (x, y, a, b) in enumerate(((4790, 9, 8, 5), (4801, 7, 6, 4), (4815, 9, 7, 5)))]
        s.rel(A, st, base=.24, up=.30, clip=f.wm & (Y < W0 + 12), edge=.12)
    def leaves(s, A, i, L):
        X, Y, f = s.X, s.Y, s.f
        for x, d, sd in L:      # 漂着的叶子：水慢的角落里两三片叠在一块儿，跟着水一上一下
            if not s.on(x - 30, x + 30): continue
            r = np.random.default_rng(sd + 40); y0 = float(W_(x)) + d + (1 if (i + sd * 3) % NF < NF // 2 else 0)
            for j in range((4, 3, 2)[sd - 1]):
                L_ = r.uniform(7, 14); a = r.uniform(-.5, .5) + (math.pi if r.uniform() < .5 else 0); x1, y1 = x + r.normal() * 7, y0 + r.normal() * 2.4; q = f.wm & (np.abs(X - x1 - L_ / 2 * math.cos(a)) < L_ * .55) & (Y >= y1 + 1) & (Y < y1 + 3); shade(A, q, .3); leaf(A, x1, y1, L_, a, r.uniform(.45, .85) * (1.0, .75, .5)[sd - 1], r.uniform(.5, .7), r.normal() * .2, flat=2.2, clip=f.wm)
    def fall(s, A, i):                                   # 小水坎
        X, Y, f = s.X, s.Y, s.f; a_ = i / NF; nz = 1 / math.hypot(1 - a_, a_); dy = lambda sx, sy, seed, v: (bn(X, Y - v * i, sx, sy, seed) * (1 - a_) + bn(X, Y - v * (i - NF), sx, sy, seed) * a_) * nz
        def dam(S):
            r = np.random.default_rng(44); y = 812.
            while y < 860: h = r.uniform(8, 12); a = 2590 + r.uniform(-2, 2) + (y - 812) * .10; S.slab(a, y, a + r.uniform(13, 18), y + h, 6, STONE_.new(L=.50 + r.uniform(-.05, .05), h=60 + r.uniform(-10, 20)), z=6, seed=int(y), rough=1., bev=2.6); y += h - .4
        T = Board(A.x0, A.y0, A.w, A.h); relic(T, dam, base=.24, up=.30, amb=.46 * s.L - .02, clip=(Y < f.N) & (Y >= 811), dark=.17); m = T.a[..., 3] > 0; tint(T, m, .6, 130, .03); A.a[m] = T.a[m]
        c = 2594 + 1.4 * wave(Y, 7, 3110); t = np.clip((Y - 806) / 24, 0, 1); sh = (Y >= 806) & (Y < 832 + .10 * (2600 - X)) & (X > c - 5 - 9 * t ** .5) & (X < c + 6 + 1.6 * bn(X, Y, 5, 6, 3109)); A.idx(sh, .40 + .34 * dy(1.9, 19, 3111, 5.) + .20 * (1 - t) + .16 * (t > .75), WFALL, 0); lip = (Y >= 805) & (Y < 807) & (X > c - 5) & (X < c + 9); A.idx(lip, .74 + 0 * X, WFALL, 0)
        ph = 2 * math.pi * i / NF; fo = f.wm & (((X - 2577) / 31) ** 2 + ((Y - 833 - .10 * (2590 - X)) / 6.5) ** 2 + .9 * (bn(X, Y, 6, 2.4, 3113) * math.cos(ph) + bn(X, Y, 6, 2.4, 3118) * math.sin(ph)) < .8); A.idx(fo, .60 + .4 * (bn(X, Y, 5, 2, 3114) * math.cos(ph) + bn(X, Y, 5, 2, 3119) * math.sin(ph)), WFALL, 0)
        r = np.random.default_rng(5)
        for j in range(14):                              # 水珠：抛起来再落下
            u = ((i + j * 3) % NF) / NF; x = 2580 + r.normal() * 5 + r.uniform(-14, 9) * u; y = 829 - 4 * 17 * r.uniform(.4, 1) * u * (1 - u); p, q = int(x) - A.x0, int(y) - A.y0; (0 <= p < A.w and 0 <= q < A.h) and A.a.__setitem__((q, p), (*WFALL[7], 255))
    def leak(s, A, i):                                   # 水闸漏的水：贴着板往下淌，碰到横缝就散成两股，落到水面溅开
        X, Y, f = s.X, s.Y, s.f; a_ = i / NF; nz = 1 / math.hypot(1 - a_, a_); st = (bn(X, Y - 4. * i, 1.7, 11, 3301) * (1 - a_) + bn(X, Y - 4. * (i - NF), 1.7, 11, 3301) * a_) * nz; F1 = fr(4760); bot = float(W_(4760)) + 7; no = (Y >= f.F) & (Y < f.F + 5)
        for x, g, w, sd in ((4743, 4, 4, 1), (4763, 3, 6, 2), (4781, 5, 3, 3)):
            r = np.random.default_rng(sd + 330); S_ = []
            for j in range(w):                          # 一股一两像素宽，过一道板缝就挪一点，断断续续
                c = x + r.normal() * w * 1.05; y0 = GAP[g + int(r.integers(0, 2))] + 1; k = sum(np.where(Y > GAP[m_], r.uniform(-1.6, 1.6), 0) for m_ in range(g, 9)); cx = c + k + .7 * wave(Y, 13, 3310 + sd * 9 + j); wd = .25 + .75 * (j == 0) + .35 * wave(Y, 19, 3330 + j + sd * 5); sg = np.sin(2 * math.pi * ((Y - y0) / (17 + 9 * ((j + sd) % 4)) - a_) + j * 2.1 + sd) - .25 + .8 * bn(X * 0 + j * 9, Y, 9, 23, 3340 + sd)      # 一截一截往下走，八帧接得上
                q = (Y >= y0) & (Y < bot) & (np.abs(X + .5 - cx) < wd + .3) & ~no; A.idx(q & (sg > -.35), .34 + .15 * sg + .10 * (np.abs(X + .5 - cx) < .6), WFALL, 0); near = q & (sg <= -.35); A.idx(near & (bn(X, Y, 3, 9, 3345) > .2), .12, WFALL, 0); S_.append((c + r.uniform(-1.5, 1.5), .9 + .5 * (j % 2)))
            ph = 2 * math.pi * i / NF
            if sd == 3: S_ = S_ + [(4812, 2.6)]      # 闸板脚挤出来的一股
            if sd == 3:
                yb = Y - fr(4822) + 4 - .10 * (X - 4823) - np.maximum(4823 - X, 0) ** 2 * .115; jet = (X < 4824) & (X > 4808) & (np.abs(yb) < 1.5 + .5 * st) & (Y < bot); A.idx(jet, .42 + .18 * st + .12 * (X > 4819), WFALL, 0)
            for c0, w0 in S_:
                fo = f.wm & (((X - c0) / (5 + 2.2 * w0)) ** 2 + ((Y - bot - 1) / (1.6 + .5 * w0)) ** 2 + .8 * (bn(X, Y, 4, 2, 3211) * math.cos(ph) + bn(X, Y, 4, 2, 3216) * math.sin(ph)) < .8); A.idx(fo, .56 + .3 * bn(X, Y, 4, 2, 3212 + i % 3), WFALL, 0)
                for j in range(3): u = ((i + j * 3 + sd) % NF) / NF; p, q = int(c0 + (j - 1) * 6 * u * r.uniform(.6, 1.3)) - A.x0, int(bot - 26 * u * (1 - u)) - A.y0; (0 <= p < A.w and 0 <= q < A.h) and A.a.__setitem__((q, p), (*WFALL[7], 255))
    def ripple(s, i):                                    # 洞顶上晃的水光：几条连着的长线，贴着洞顶
        X, Y, f = s.X, s.Y, s.f; A = np.zeros(X.shape + (3,)); ph = 2 * math.pi * i / NF; gl = f.pond
        for x, rx, k, col in RIP:
            if not s.on(x - 2.2 * rx, x + 2.2 * rx): continue
            top = np.where(gl, f.F + 25, f.R); dn = Y - top; u = X + 5 * bn(X, Y, 37, 13, 2090); n = lambda q: bn(u, dn, 58, 7, q); a = np.abs(n(2400) + .42 * (n(2401) * math.cos(ph) + n(2402) * math.sin(ph))); fa = k * np.exp(-((X - x) / rx) ** 2); pw = fa * np.exp(-np.maximum(dn, 0) / 15.) * np.clip(.75 + .5 * bn(X, 0 * Y, 71, 9, 2403), .2, 1.1); z = (f.tun & ~f.tal2 | gl) & (dn >= 0) & (a < .15 * pw) & (pw > .16); lv = np.where(a < .065 * pw, 1.2, .55); A[z] += np.array(col)[None] * lv[z][:, None] * np.clip(.4 + pw[z] * .8, 0, 1.1)[:, None]
        return np.clip(A, 0, 255).astype(np.uint8)
    def beams(s):
        X, Y, f = s.X, s.Y, s.f; A = np.zeros(X.shape + (3,)); ins = f.rooms & (Y < np.where(f.pond, 9999, f.F)) | f.well
        for q in J['lights']:
            k = q['when']['noon']['k']; ln = q['when']['noon']['lean']; x, t0, y1 = q['x'], q['top'], q['bottom']
            if not s.on(x - 170, x + 170): continue
            top = t0 if x == 3990 else rr(x); hot = (112, 98, 70) if x != 3990 else (92, 80, 60); y1 = float(F_(x)) if x != 3990 else y1
            if x == 3990:                                # 塌井：天光顺着坡一直铺到水边
                t = np.clip((Y - 430) / 330, 0, 1); hw = 62 + 26 * t + 5 * bn(X, Y, 23, 41, 2102); d = np.abs(X - 4030 - 215 * t) / hw; z = (f.c2 | f.tun & (X > 4176) | f.tal2) & (Y < f.F)
                for lim, a in ((1.04, .13), (.88, .13), (.66, .13), (.40, .15)): A[z & (d < lim)] += np.array(hot) * a * k
                r = np.random.default_rng(3990)
                for _ in range(120): y = r.uniform(440, 750); x_ = 4030 + 215 * (y - 430) / 330 + r.normal() * 40; p, o = int(x_) - s.x0, int(y) - s.y0; (0 <= p < s.w and 0 <= o < s.h and z[o, p]) and A.__setitem__((o, p), np.array(hot) * 1.7)
                continue
            def dust(n, xa, xb, ya, yb, sd):
                r = np.random.default_rng(sd)
                for _ in range(n): g = r.uniform(); y = ya + (yb - ya) * g; x_ = xa + (xb - xa) * g + r.normal() * (6 + 16 * g); p, o = int(x_) - s.x0, int(y) - s.y0; (0 <= p < s.w and 0 <= o < s.h and ins[o, p]) and A.__setitem__((o, p), np.array(hot) * 1.9)
            fl = float(at(OLDF, x)); room = ~(f.well & ~f.rooms); H = np.array(hot)
            if x == 900:                                 # 平台接住：灯洞里一截完整的，底下只从板缝漏四条细的
                t = np.clip((Y - 574) / 58, 0, 1); d = np.abs(X + .5 - x) / (13 + 9 * t + 1.4 * bn(X, Y, 9, 37, 2100)); z = f.lamp
                for lim, a in ((1.04, .24), (.86, .26), (.60, .28)): A[z & (d < lim)] += H * a
                for o_, wd, ln_, st in ((-10, 1.1, -5, .62), (-3, .8, 1, .40), (3, 1.5, 3, .85), (10, 1.0, 10, .50)): t = (Y - 632) / 202.; c = x + o_ + ln_ * t; z = ins & (Y > 634) & (np.abs(X + .5 - c) < wd + 1.6 * t * wd + .4 * bn(X, Y, 5, 19, 2104)); A[z] += H[None] * st * (1 - .45 * t[z])[:, None]
                dust(12, x, x, 700, y1, 900); continue
            if x == 1190:                                # 格栅：没有圆锥，落到地上是一格一格的碎光
                r = np.random.default_rng(1190); z0 = f.tun & (Y < f.F) | f.span & (Y >= f.F) & (Y < f.F + 9); wob = 1.1 * bn(X, Y, 9, 5, 2106); hit = np.zeros(X.shape)
                for k_, (cy, th, n_) in enumerate(((-37, 5, 2), (-27, 6, 4), (-15, 7, 5), (-3, 6, 4), (5, 4, 5))):      # 五排，每排几块，越往边上越小越淡
                    for q_ in range(n_): cx = x + (q_ - (n_ - 1) / 2) * 17 + (k_ % 2) * 7 - 5 + r.normal() * 3; wd = r.uniform(4, 8.5); e_ = ((cx - x) / 44) ** 2; w_ = (np.abs(X - cx + .34 * (Y - y1 - cy) + wob) < wd * (1 - .4 * e_)) & (np.abs(Y - y1 - cy + .05 * (X - cx) + r.normal()) < th * .5 * r.uniform(.7, 1.1)); hit = np.maximum(hit, w_ * (.95 - .5 * e_) * r.uniform(.6, 1))
                A[z0] += H[None] * hit[z0][:, None] * np.array([1., .93, .78]); dust(10, x, x, 720, y1, 1190); continue
            if x == 1810:                                # 旧渠的底接住大半，下面只剩一个小缺口漏一点
                t = np.clip((Y - fl + 74) / 74, 0, 1); d = np.abs(X + .5 - x) / (13 + 17 * t + 1.6 * bn(X, Y, 9, 37, 2100)); z = f.old
                for lim, a in ((1.04, .20), (.9, .22), (.7, .22), (.45, .24)): A[z & (d < lim)] += H * a
                z = f.old & (Y >= fl - 5) & (np.abs(X - x) < 92) & (bn(X, Y, 19, 3, 2108) > -.7 + np.abs(X - x) / 70); A[z] += H * .28
                t = (Y - fl) / (y1 - fl); z = ins & (Y > fl + 2) & (np.abs(X + .5 - x - 6 - 5 * t) < 1.2 + 4.2 * t + .6 * bn(X, Y, 5, 23, 2101)); A[z] += H[None] * (.52 * (1 - .5 * np.clip(t[z], 0, 1)))[:, None]; dust(14, x, x, fl - 70, fl, 1810); continue
            if x == 2800:                                # 照不直：只有右边井壁亮，光贴着它斜着蹭下来
                for ya, yb, x0_, ln_, wa, wb, st in ((fl - 74, fl, 2807, 13, 5, 9, .75), (top, y1, 2808, 74, 5, 23, .80)):
                    t = np.clip((Y - ya) / (yb - ya), 0, 1); d = np.abs(X + .5 - x0_ - ln_ * t) / (wa + (wb - wa) * t + 1.6 * bn(X, Y, 9, 31, 2100)); z = ins & room & (Y >= ya) & (Y < yb)
                    for lim, a in ((1.04, .26), (.78, .26), (.46, .26)): k_ = z & (d < lim); A[k_] += H[None] * (a * st * (1 - .45 * t[k_]))[:, None]
                dust(16, 2808, 2880, top, y1, 2800); continue
            big = x == 3390; zones = [(top, y1, 13, 62 if big else q['w_bottom'] / 2)] + ([(fl - 74, fl, 13, 19)] if q['through_old'] else [])
            for ya, yb, w0, w1 in zones:
                t = np.clip((Y - ya) / (yb - ya), 0, 1); hw = w0 + (w1 - w0) * t + 1.6 * bn(X, Y, 9, 37, 2100); d = np.abs(X + .5 - x) / hw + .05 * bn(X, Y, 5, 23, 2101); z = ins & (Y >= ya) & (Y < yb) & room
                for lim, a in ((1.04, .18), (.92, .20), (.74, .20), (.55, .20), (.34, .22)): A[z & (d < lim)] += H * a * k * (1.08 if big else 1)
                dust(int((90 if big else 46) * k), x, x, ya + 4, yb - 6, int(x + ya))
        if s.on(0, 330):                                 # 渠口进来的天光：贴着水面往里铺，边上让墙的凹凸咬碎
            n = 9 * bn(X, Y, 31, 11, 3020) + 6 * bn(X, Y, 11, 6, 3021)
            for lim, a in ((285, 14), (215, 17), (150, 20), (92, 24)): t = np.clip((X - 40 + 2 * n) / lim, 0, 1); z = f.tun & (X > 44) & (t < 1) & (Y > f.F - 80 + 72 * t ** .8 + n); A[z] += (np.array([1., .74, .46]) * a)[None] * (1 - t[z])[:, None] ** .5
        if s.on(4500, 4740):
            for i, y in enumerate(GAP[:6]): k = (.5, 1, .4, 1, .6, .4)[i]; ln_ = 60 + 120 * k; t = np.clip((GX - 16 - X) / ln_, 0, 1); c = y + 1 + (GX - 16 - X) * (.05 + .05 * i) + 1.5 * bn(X, Y, 23, 9, 3023); z = f.tun & (X < GX - 16) & (t < 1) & (np.abs(Y - c) < 1.4 + 3.6 * t); A[z] += (np.array([.30, .95, .26]) * 40 * k)[None] * ((1 - t[z]) ** 1.2)[:, None]
        return np.clip(A, 0, 255).astype(np.uint8)
    def near(s):      # 老的草；现在以 磨土.py 调 水边.py 出的 近岸 为准
        B = Board(s.x0, s.y0, s.w, s.h); X, Y, f = s.X, s.Y, s.f; N = f.N; top_ = f.W + 4; ok = f.span & (Y > top_)
        for i, (x, r, h) in enumerate(NST):
            if s.on(x - 40, x + 40): q = ((X - x) / r) ** 2 + ((Y - N - 3) / (h + 3)) ** 2 + .30 * bn(X, Y, r * .7, h * .6, 2110 + i); m = (q < 1) & ok & (Y < N + 4); up = m & ~KG.shift(m, 0, 1, False); B.idx(m, .10 + .10 * bn(X, Y, 7, 4, 2120 + i), DK, 0); B.idx(up, .45 + .5 * s.L, DK, 0)
        for x, h, sd, dry in NLF:
            if not s.on(x - 50, x + 50): continue
            r = np.random.default_rng(sd); G_ = KG.ramp([(.13, .030, 26), (.17, .036, 30), (.24, .044, 38), (.38, .058, 50), (.58, .066, 64)], 8) if dry else KG.ramp([(.13, .026, 120), (.18, .036, 122), (.25, .050, 120), (.38, .075, 116), (.55, .095, 110)], 8); n = int(r.integers(6, 12)); base = float(at(MAIN, x)) + 56
            for i in range(n): a = -math.pi / 2 + (i - (n - 1) / 2) * r.uniform(.17, .27) + r.uniform(-.1, .1); L_ = h * r.uniform(.45, 1); bx = x + (i - (n - 1) / 2) * 1.7; dx, dy = X + .5 - bx, Y + .5 - base; u = (dx * math.cos(a) + dy * math.sin(a)) / L_; w = (-dx * math.sin(a) + dy * math.cos(a)) / L_ - .30 * (i - (n - 1) / 2) / 4 * u * u; m = (u > 0) & (u < 1) & (np.abs(w) < (.075 if dry else .13) * np.sqrt(np.clip(np.sin(np.pi * np.clip(u, 0, 1) ** .8), 0, 1))) & ok; B.idx(m, .12 + .34 * s.L * (w < 0) + .30 * s.L * u + .06 * (i % 3), G_, 0)
        if s.on(50, 125):                                # 拦草的木桩，立在水里
            f0 = fr(88)
            def po(S):
                for i, (x, t, w) in enumerate(((64, 3, 4.6), (76, 9, 4), (86, 1, 5), (98, 12, 3.8), (110, 6, 4.4))): S.rod(x, f0 + 36 + 3 * (i % 2), x + (i % 3 - 1) * 1.6, f0 + t + 2, w, WOODD.new(L=.46), z=22 + i * .2, seed=60 + i, w1=w * .8, wob=.5)
                for i, (a, b, y) in enumerate(((60, 113, 20), (58, 107, 28))): S.rod(a, f0 + y + 1.5, b, f0 + y - 1.5 + i, 2, WOODD.new(L=.50), z=27, seed=70 + i, wob=1.2, grain=False)
                r = np.random.default_rng(78)
                for i in range(24): x = r.uniform(60, 100); S.rod(x, f0 + 20 + r.uniform(-5, 5), x + r.uniform(-7, 7), f0 + 24 + r.uniform(0, 9), 1.4, Mat(.52, .05, 80, .2, (4, 3)), z=28, grain=False)
            relic(B, po, base=.26, up=.32, amb=.4 * s.L - .06, clip=Y > f.F + 1, dark=.17)
        return B.a
GX = 4736; GAP = [752 - 90 + 1 + 13.4 * i for i in range(10)]
TOPL = [(4744, 652, 15, 1.35, .60, .34, .2), (4752, 655, 11, 2.0, .78, .4, -.2), (4757, 650, 17, 1.6, .70, .30, .3), (4771, 652, 9, 1.1, .85, .42, 0), (4776, 650, 14, 1.9, .62, .36, .25), (4781, 652, 18, 1.45, .74, .28, -.3), (4795, 650, 12, 1.75, .66, .4, .1), (4799, 652, 16, 1.2, .8, .33, .2), (4762, 658, 7, 2.5, .9, .4, 0)]
RIP = [(150, 140, 1.0, (60, 42, 24)), (900, 78, .85, (54, 48, 30)), (1190, 60, .6, (54, 48, 30)), (1470, 90, .30, (40, 40, 28)), (2300, 76, .75, (54, 48, 30)), (2592, 58, .6, (34, 38, 28)), (2800, 92, .95, (56, 50, 32)), (3390, 100, .8, (54, 50, 32)), (3480, 110, .75, (40, 46, 30)), (4660, 100, 1.0, (34, 52, 22))]
NST = [(268, 13, 7), (284, 8, 4), (452, 17, 9), (742, 21, 8), (1062, 12, 6), (1330, 24, 10), (1352, 11, 5), (1640, 13, 6), (2074, 19, 8), (2420, 14, 7), (2436, 7, 4), (2618, 12, 8), (2968, 18, 9), (2990, 10, 5), (3222, 14, 7), (4080, 20, 9), (4350, 15, 8), (4366, 8, 4), (4640, 13, 6)]
NLF = [(6, 30, 53, 1), (240, 27, 51, 1), (468, 40, 52, 1), (806, 24, 57, 1), (1348, 36, 58, 1), (1590, 20, 59, 1), (2090, 26, 65, 1), (2404, 33, 66, 1), (3006, 38, 54, 1), (3180, 22, 67, 0), (4066, 30, 68, 0), (4338, 34, 61, 0), (4372, 18, 62, 0), (4622, 15, 63, 0), (4672, 32, 64, 0), (4898, 36, 69, 0)]
def leaf(B, x, y, L_, a, v, wd=.36, bd=0., flat=1., clip=None):      # 一片叶子：弯的筋，朝光半边亮；wd 多宽，bd 往哪边弯，flat 平躺在水上压扁多少
    X, Y = B.X + .5, B.Y + .5; dx, dy = X - x, (Y - y) * flat; u = (dx * math.cos(a) + dy * math.sin(a)) / L_; w = (-dx * math.sin(a) + dy * math.cos(a)) / L_ - bd * u * (1 - u) * 1.4; e = wd * np.clip(np.sin(np.pi * np.clip(u, 0, 1) ** .66), 0, 1) ** .7; m = (u >= -.02) & (u <= 1) & (np.abs(w) < e); m = m if clip is None else m & clip; B.idx(m, v + .16 * (w < 0) - .18 * (np.abs(w) < .45 / L_) * (L_ > 8) - .12 * u - .10 * (w > e * .55), LEAF, 0); return m
# ================================================================ 小东西，照 json 的大小
def basket(S, x, f, r_, h, hole=0):
    v = S.view(x - r_ - 3, f - h - 4, x + r_ + 3, f + 3); X, Y = v.X, v.Y; t = np.clip((f + 1 - Y) / h, 0, 1); R = r_ * (.70 + .30 * t); u = (X - x) / R; m = (np.abs(u) < 1) & (Y > f - h + 1) & (Y < f); th = np.arcsin(np.clip(u, -.99, .99)); q = np.floor((f - Y) / 3.2); wv = np.sin(th * 6 + 1.9 * q + .8 * np.sin(q * 2.3)); v.put(5 + 7 * np.sqrt(np.clip(1 - u * u, 0, 1)) + .35 * wv, m, WICK, -.42 * (np.mod(f - Y, 3.2) < 1) + .10 * wv - .7 * (u > .55) + .12 * np.sin(q * 5.1)); S.rod(x - r_ + .6, f - h + 1.5, x + r_ - .6, f - h + 1.5, 3, WICK.new(L=.66), z=14, grain=False)
    if hole: S.dig(np.hypot(S.X - x - 4, (S.Y - f + h * .5) * 1.1) < 4 + 1.6 * bn(S.X, S.Y, 3, 3, 311 + hole), 6, Mat(.24, .03, 24, 0), -.6)
def tub(S, x, f, w, h):
    M = WOODD.new(L=.56); r_ = w / 2; S.poly([(x - r_ + .5, f - h + 1), (x + r_ - .5, f - h + 1), (x + r_ * .76, f), (x - r_ * .76, f)], 6, M); X, Y = S.X, S.Y; k = (np.abs(X - x) < r_) & (Y > f - h) & (Y < f) & (S.I >= 0); u = (X - x) / (r_ * (1 - .24 * np.clip((Y - f + h) / h, 0, 1))); S.Z[k] += (7 * np.sqrt(np.clip(1 - u * u, 0, 1)))[k]; S.dig(k & (np.mod(np.arcsin(np.clip(u, -.99, .99)) * 3.4 + 20, 1) < .16), 1.4, None, -.8); S.rod(x - r_ + .5, f - h + 1.4, x + r_ - .5, f - h + 1.4, 3, M.new(L=.64), z=16, grain=False); [S.rod(x - r_ + 1 + (y - f + h) * r_ * .24 / h, y, x + r_ - 1 - (y - f + h) * r_ * .24 / h, y, 2, IRON, z=16, grain=False) for y in (f - h * .62, f - h * .2)]
def heap(S, x, f, w, h, M, seed, n=7):
    r = np.random.default_rng(seed); S.dome(x, f + h * .15, w * .48, h * 1.02, 8, M, z=4, seed=seed, rough=.22)
    for i in range(n): u = r.uniform(-.8, .8); S.dome(x + u * w * .42, f - h * .8 * (1 - u * u) * r.uniform(.2, 1), w * r.uniform(.06, .14), h * r.uniform(.08, .18), 3, M.new(L=M.L + r.uniform(-.05, .06)) if hasattr(M, 'L') else M, z=9, seed=seed + i, rough=.3)
def prop(S, p, x, f):
    k, n, w, h = p['kind'], p['id'], p['w'], p['h']; sd = sum(map(ord, n)) % 997; r = np.random.default_rng(sd); L0, R0_, T0 = x - w / 2, x + w / 2, f - h
    if k == 'jar':
        q = w / 2 - .4; M = CLAYJ.new(L=.56 + .08 * r.uniform(), h=(40, 52, 30, 60)[sd % 4]); pr = [(0, q * .56), (h * .08, q * .56), (h * .14, q * .46), (h * .32, q * .92), (h * .52, q), (h * .76, q * .80), (h, q * .52)]; jar(S, x, T0, pr, M, 0, 6, (lambda u, v: v < 5 + 5 * bn(u, v, 7, 5, sd) - .5 * u) if '破' in n else None, Mat(.26, .035, 24, 0) if '破' in n else None, sd, .6, 2.2)
        if sd % 3 == 0: S.stain((np.abs(S.X - x) < q) & (np.abs(S.Y - T0 - h * .42 - 1.2 * wave(S.X, 7, sd)) < 1.6) & (S.I >= 0), None, .8)
    elif k == 'basket': basket(S, x, f, w / 2, h, sd % 5 + 1 if '烂' in n or '旧' in n else 0); ('泥' in n) and S.dome(x, T0 + 1.5, w * .40, 3.2, 4, Mat(.46, .040, 34, .3, (6, 4)), z=9, seed=sd, rough=.2)
    elif k == 'tub': tub(S, x, f, w, h)
    elif k == 'clay':                                    # 晾成块的泥，码起来
        rows = max(2, int(h / 9))
        for j in range(rows):
            m = max(1, int((w - 3 * j) / 11)); q = (w - 4 * j) / m
            for i in range(m): a = L0 + 2 * j + i * q + r.uniform(-.5, .5); S.slab(a, f - (j + 1) * h / rows + r.uniform(0, 1), a + q - .8, f - j * h / rows, 5, Mat(.54 + r.uniform(-.05, .05), .058, 40, .3, (5, 4)), z=6 + j * .2, seed=sd + j * 9 + i, rough=1., bev=2.2)
    elif k == 'box' and '石板' in n: [S.slab(L0 + r.uniform(0, 3), f - (i + 1) * h / 3 + .5, R0_ - r.uniform(0, 3), f - i * h / 3, 5, STONE_.new(L=.54 + .04 * (i % 2)), z=6, seed=sd + i, rough=1., bev=2.) for i in range(3)]
    elif k == 'box':
        W = WOODD.new(L=.54); [S.slab(L0, T0 + i * h / 3 + .4, R0_, T0 + (i + 1) * h / 3, 4, W.new(L=.51 + .04 * ((i * 2 + sd) % 3)), z=6, seed=sd + i, rough=.7, bev=1.6) for i in range(3)]; [S.slab(a, T0, a + 4, f, 3, W.new(L=.47), z=10, seed=sd + 9, rough=.5) for a in (L0 + 1, R0_ - 5)]; S.poly([(R0_ - 11, T0), (R0_ - 3, T0), (R0_ - 5, T0 + 5)], 11, Mat(.24, .03, 24, 0)) if '漂' in n else None
    elif k == 'mud' and '水草' in n:
        for i in range(150): a = x + r.normal() * w * .30; y = f - 1 - h * .9 * max(0, 1 - ((a - x) / (w * .62)) ** 2) * r.uniform() ** .8; t = r.normal() * .6; q = r.uniform(5, 9); S.rod(a - q / 2, y, a + q / 2 * math.cos(t), y - q * .5 * abs(math.sin(t)), 1.4, Mat(.56 + r.uniform(-.1, .08), .055, 74 + r.uniform(-14, 12), .2, (4, 3)), z=6 + i * .02, grain=False)
    elif k == 'mud' and '石头' in n: [S.dome(x + (i - 1) * w * .27 + r.normal(), f - h * q * .5, w * (.26 if q > .7 else .2), h * q * .55, 7, (Mat(.54 + r.uniform(-.05, .05), .085, 34 + r.uniform(-6, 8), .3, (9, 5)) if f < 500 else STONE_.new(L=.54 + r.uniform(-.05, .05), h=40 + r.uniform(-8, 16))), z=5 + (i == 1), seed=sd + i, rough=.16, sq=2.5) for i, q in ((0, .62), (2, .72), (1, 1.))]
    elif k == 'mud': heap(S, x, f, w, h, Mat(.48, .050, 32, .3, (7, 4)), sd)
    elif k == 'wood' and '绳' in n: [S.rod(L0 + 4 + (i % 2), f - 2.4 - i * 3.2, R0_ - 4 - (i % 3), f - 2.4 - i * 3.2, 3.6, Mat(.58, .05, 60, .4, (3, 2)), z=8 + 2 * (i % 2), seed=sd + i, wob=.5) for i in range(int(h / 3.3))]
    elif k == 'wood': [S.slab(L0 + r.uniform(0, 4), f - (i + 1) * h / 4 + .3, R0_ - r.uniform(0, 5), f - i * h / 4, 4, WOODD.new(L=.50 + r.uniform(-.04, .06)), z=6 + i * .3, seed=sd + i, rough=.7, bev=1.5) for i in range(4)]
    elif k == 'tiles': [S.poly([(a - q, y + 1), (a - q * .6 + t, y - v), (a + q * .7 + t, y - v * .8), (a + q, y + 1)], 5, CLAYJ.new(L=.58 + .05 * (i % 3), h=34 + 8 * (i % 2)), .25 * (i % 2)) for i, (a, y, q, v, t) in enumerate(((x - w * .24, f, w * .24, h * .9, 3), (x + w * .20, f, w * .26, h * .62, -4), (x + w * .02, f, w * .30, h * .36, 2)))]
    elif k == 'table': S.slab(L0, T0, R0_, T0 + 4.4, 5, WOODD.new(L=.62), z=8, seed=sd, rough=.2); [S.slab(a, T0 + 4, a + 4, f, 4, WOODD.new(L=.52), z=5, seed=sd + 3, rough=.3) for a in (L0 + 3, R0_ - 7)]; S.rod(L0 + 5, f - h * .4, R0_ - 5, f - h * .4, 2, WOODD.new(L=.50), z=4, grain=False)
    else: K = Mat(.68, .060, 64, .3, (5, 4)); S.dome(x, f - h * .36, w * .48, h * .44, 9, K, z=4, seed=sd, rough=.12, sq=2.5); S.dome(x - 1, T0 + h * .16, w * .20, h * .15, 5, K, z=8, seed=sd + 1, rough=.2); S.rod(x - w * .19, T0 + h * .28, x + w * .19, T0 + h * .30, 2, HEMP_, z=15, grain=False)
# ================================================================ 出图
OUT = SC / '_渠'; PADW, PADH = 90, 90; LAY = ['cliff', 'main', 'lower', '近岸', '光柱'] + [f'水_{i}' for i in range(NF)] + [f'波光_{i}' for i in range(NF)]
def rect_(E, p):
    x, y, w, h = round(p['left']) - E.x0, round(p['top']) - E.y0, int(p['w']), int(p['h']) + 1; o = np.zeros((h, w, 4), np.uint8); a, b = max(x, 0), min(x + w, E.w); b > a and o.__setitem__((slice(0, min(h, E.h - y)), slice(a - x, b - x)), E.a[y:y + h, a:b]); return o
def cell(a):
    x0, y0, w, h, nf = a; s = Cell(x0 - PADW, y0 - PADH, w + 2 * PADW, h + PADH + 20); s.earth(); s.big(); s.wall(); top = y0 < 480
    if top: s.heaps(); s.banks(); s.cliff_(); s.pit_(); s.back_()
    s.floors(); top and s.ground_(); s.ladders(); s.things(); top and (s.planks(), s.nogreen()); c = s.comp(); sh = s.shadow(s.big_ + [(rect_(s.E, p), round(p['left']), round(p['top']), p['x']) for p in J['props'] if p['foot'] < 480 and not p['inside'] and s.on(p['left'] - 20, p['left'] + p['w'] + 20)]) if top else np.zeros_like(s.B.a); O = dict(cliff=s.C.a, main=s.B.a, lower=s.D.a, 件=s.E.a, 影=sh, 闸=s.sluice(), 开闸亮=s.lit(), 平地=np.where((s.T.flat & (s.Y >= s.f.G))[..., None], 255, 0).astype(np.uint8).repeat(4, -1) if top else np.zeros_like(s.B.a), 近岸=s.near(), 光柱=s.beams())
    for i in range(nf): O[f'水_{i}'] = s.water(i, c); O[f'波光_{i}'] = s.ripple(i); O[f'灯火_{i}'] = s.flame(i); O[f'漏水_{i}'] = s.drip(i); O[f'冲_{i}'] = s.rush(i); O[f'平_{i}'] = s.rush(i, (i + 1) / (NF + 1))
    return x0, y0, {k: v[PADH:PADH + h, PADW:PADW + w] for k, v in O.items()}
FW = 5060
def lay(nf=1, x0=0, x1=FW, y0=0, y1=1120):
    OUT.mkdir(exist_ok=True); jobs = [(x, y0, min(220, x1 - x), y1 - y0, nf) for x in range(x0, x1, 220)]; A = {}
    with ProcessPoolExecutor(int(os.environ.get("JOBS", 1))) as ex:
        for x, y, o in ex.map(cell, jobs):
            for k, v in o.items():
                f = OUT / f'{k}.npy'; A[k] = A[k] if k in A else np.load(f) if f.exists() else np.zeros((1120, FW, v.shape[2]), np.uint8); A[k][y:y + v.shape[0], x:x + v.shape[1]] = v
    [np.save(OUT / f'{k}.npy', v) for k, v in A.items()]
BGD = CLOUD / 'art/sand_town/背景/逆光'
def sky_(a, x0, y0):                                    # 只为看图：借镇上那套背景
    h, w = a.shape[:2]
    if y0 > 440: return
    im = Image.new('RGBA', (480, 270), (214, 178, 140, 255))
    for q in json.loads((BGD / '层.json').read_text())['层']:
        t = Image.open(BGD / f"{q['名']}.png").convert('RGBA'); C_ = Image.new('RGBA', (480, 270)); C_.paste(t, (q['x'] - round((x0 * .55 + 400 + 2060) * q['速'][0]), q['y'] - round((min(max(y0, 160), 230) - 205) * q['速'][1])))
        if q.get('叠亮'): A, T = np.array(im), np.array(C_); m = T[..., 3] > 0; A[m, :3] = np.minimum(255, A[m, :3].astype(int) + T[m, :3]); im = Image.fromarray(A)
        else: im.alpha_composite(C_)
    A = np.array(im)[..., :3]
    if (h, w) == (270, 480): a[:] = A
    else: k = min(h, 270 + 160); a[160:430] = np.tile(A, (1, w // 480 + 1, 1))[:, :w][:h - 160]; a[:160] = A[0, 0]
GATE, UP = '关', None                                              # 看图用：关 半 开
def merged(x0, y0, w, h, i=0, octo=None):
    a = np.zeros((h, w, 3), int); a[:] = (214, 178, 140); g = lambda k: np.load(OUT / f'{k}.npy', mmap_mode='r')[y0:y0 + h, x0:x0 + w]
    def over(n): q = g(n); m = q[..., 3] > 0; a[m] = q[m][:, :3]
    sky_(a, x0, y0); [over(n) for n in ('cliff', 'lower')]; up = UP if UP is not None else {'关': 0, '半': 46}.get(GATE, 92); q = np.load(OUT / '闸.npy', mmap_mode='r')[y0 + up:y0 + up + h, x0:x0 + w]; m = q[..., 3] > 0; a[:len(q)][m] = q[m][:, :3]; [over(n) for n in ('main', '影', '件')]; over(f'灯火_{i}'); a += g('光柱'); a += g('开闸亮') * (GATE in '平开'); a += g(f'波光_{i}'); a = np.minimum(a, 255)
    over(f'水_{i}'); GATE != '开' and over({'关': '漏水', '半': '冲', '平': '平'}[GATE] + f'_{i}')                                      # 水在人后头（闸板漏的水贴着板），近岸在人前头
    if octo is not None: octo.dip and octo.dip(a, g(f'水_{i}')); a = octo(a)
    over('近岸'); return a.astype(np.uint8)
OCT = rgba(KEY / '章鱼_逆光.png')
def screen(px, foot, cx=None, i=0):
    cx = int(np.clip(px - 200 if cx is None else cx, 0, FW - 480)); cy = int(round(foot)) - 203
    def oc(a): B = Board(cx, cy, 480, 270); B.a[..., :3] = a; B.a[..., 3] = 255; im = OCT.copy(); lab = KG.rgb2lab(im[..., :3]); lab[..., 0] = np.minimum(lab[..., 0], .80) * .92; im[..., :3] = KG.lab2rgb(lab); B.paste(im, px - 48, int(round(foot)) - 60); return B.a[..., :3].astype(int)
    def dip(a, wa):                                     # 章鱼在水里的倒影：游戏里要照这个算（人会走，不能画在图上）
        Y, X = np.mgrid[cy:cy + 270, cx:cx + 480]; k = Y - W_(X[0].astype(float))[None]; row = np.floor(np.sqrt(np.maximum(k, 0) * 5.)); amp = .6 + k * .075; dx = np.round(amp * 2 * bn(X + 2. * i, row * 7.3, 26, 5, 2082) + amp * bn(X + 2. * i, row * 7.3, 9, 5, 2083)).astype(int); u = X + dx - px + 48; v = 59 - np.round(k * 1.95 - 1.2 * bn(X + 2. * i, row * 7.3, 15, 5, 2084)).astype(int); ok = (wa[..., 3] > 0) & (k >= 1) & (u >= 0) & (u < 96) & (v >= 0) & (v < 64); q = np.zeros((270, 480, 4), np.uint8); q[ok] = OCT[np.minimum(v[ok], OCT.shape[0] - 1), u[ok]]; lab0 = KG.rgb2lab(a.astype(np.uint8)); ok &= (q[..., 3] > 0) & (lab0[..., 0] < .46)
        lab = KG.rgb2lab(q[..., :3]); lab[..., 0] = .165 + np.maximum(lab[..., 0] - .17, 0) * (.70 - .004 * k); lab[..., 1:] = lab[..., 1:] * .72 + np.array([-.039, .008]) * .28; a[ok] = KG.lab2rgb(lab)[ok]
    oc.dip = dip if abs(foot - float(at(MAIN, px))) < 8 else None; return merged(cx, cy, 480, 270, i, oc)
if __name__ == '__main__':
    A = sys.argv[1:]; t = time.time(); (SC / 'k').mkdir(exist_ok=True)
    if A[0] == '铺': lay(*map(int, A[1:])); print(round(time.time() - t, 1), '秒')
    if A[0] == '缩': y0, y1 = (int(A[1]), int(A[2])) if len(A) > 2 else (480, 1010); im = merged(0, y0, 4800, y1 - y0); W = np.zeros((2 * (y1 - y0) + 12, 2400, 3), np.uint8); W[:y1 - y0], W[y1 - y0 + 12:] = im[:, :2400], im[:, 2400:]; Image.fromarray(W).save(SC / 'k/渠_缩.png')
    if A[0] == '屏':
        for n, x, f in zip(A[1::3], A[2::3], A[3::3]): a = screen(int(x), float(f)); Image.fromarray(a).save(SC / f'k/渠屏_{n}.png'); Image.fromarray(a).resize((1920, 1080), 0).save(SC / f'k/渠大_{n}.png'); l = a @ np.array([.299, .587, .114]); print(n, '中', int(np.median(l)), '亮5', int(np.percentile(l, 95)), '暗占', round(float((l < 45).mean() * 100)))
    if A[0] == '动': n, x, f = A[1], int(A[2]), float(A[3]); S = [Image.fromarray(screen(x, f, i=i)).resize((960, 540), 0).convert('P', palette=Image.ADAPTIVE, colors=200) for i in range(NF)]; S[0].save(SC / f'k/{n}.gif', save_all=True, append_images=S[1:], duration=100, loop=0)
    if A[0] == '开闸':                                    # 关 → 提 → 冲 → 平 → 开，连成一张动图
        S = []
        for q, n, ups in (('关', 10, None), ('半', 24, True), ('半', 8, None), ('平', 8, None), ('开', 12, None)):
            for t in range(n): GATE = q; UP = (int(92 * t / (n - 1)) if ups else 92 if q == '半' else None); S.append(Image.fromarray(screen(4776, 752., i=t % 8)).resize((960, 540), 0).convert('P', palette=Image.ADAPTIVE, colors=160))
        S[0].save(SC / 'k/暗渠_水闸打开.gif', save_all=True, append_images=S[1:], duration=100, loop=0)
    if A[0] == '闸':
        for q in '关半平开': GATE = q; a = screen(4776, 752., i=3); Image.fromarray(a).resize((1920, 1080), 0).save(SC / f'k/闸_{q}.png')
    if A[0] == '拼': n = A[1:]; W = Image.new('RGB', (1920, 1088 * ((len(n) + 1) // 2) // 2 * 1)); [W.paste(Image.open(SC / f'k/渠屏_{q}.png').resize((956, 538), 0), (964 * (i % 2), 544 * (i // 2))) for i, q in enumerate(n)]; W.save(SC / 'k/渠_八.png')
