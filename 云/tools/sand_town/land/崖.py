"""cliff：下街背后的土崖、大台阶、晒场的坡和台阶、地窖后壁和两架竖井里的梯子。写在这里的每样东西都在 _design/设计.md 的表里。"""
from 浮雕 import *
S = Relief(y0=174, h=232, base=400); X, Y = S.X, S.Y
def dip(x): return 7 * wave(x, 310, 3) + 3 * wave(x, 97, 4) + 1.3 * wave(x, 23, 5) + .7 * wave(x, 7, 6)
# ---- 土的几层：上面松而浅，硬层凸出来，软层被水冲成竖沟，一条白泥，底下又硬又暗
TOP = Mat(.640, .040, 54, .5, (23, 7)); HARD = Mat(.640, .043, 52, .5, (27, 5)); SOFT = Mat(.592, .052, 43, .6, (13, 21)); WHITE = Mat(.685, .040, 68, .5, (21, 4)); FIRM = Mat(.578, .046, 40, .6, (24, 7)); FOOT = Mat(.588, .048, 44, .6, (19, 8))
ADO = Mat(.630, .044, 54, .3); DAMP = Mat(.545, .040, 38, .4, (6, 14)); MOSS = Mat(.575, .042, 96, .4, (5, 8)); SOOTY = Mat(.525, .036, 34, .4, (12, 9)); HOLE = Mat(.40, .034, 26, .3, (9, 7)); TREAD = Mat(.700, .040, 60, .4, (9, 3)); RAM = Mat(.648, .044, 54, .4, (21, 6))
SAG = Mat(.565, .052, 42, .3); SAGL = Mat(.640, .044, 56, .3); SAGD = Mat(.505, .040, 34, .3)
quiet = np.clip(bumpx(X, 700, 862, 14) * (Y < 276) + bumpx(X, 925, 1036, 10) + .8 * bumpx(X, 306, 372, 14) * (Y > 236) * (Y < 402), 0, 1); busy = 1 - .72 * quiet
def ribs(x, y, seed, lo=9, hi=26):                      # 雨水冲出来的一道道竖棱：棱是圆的，沟是尖的，宽窄高低都不一样
    e = np.cumsum(np.random.default_rng(seed).uniform(lo, hi, 160)) - 60; q = x + 3.6 * wave(y, 41, seed + 1) + 1.3 * wave(y, 12, seed + 2); i = np.clip(np.searchsorted(e, q), 1, 159); w = e[i] - e[i - 1]; f = (q - e[i - 1]) / w; r = cellrand(i, 3, seed + 3)
    return (np.sqrt(np.clip(1 - (2 * f - 1) ** 2, 0, 1)) - .78) * w * .20 * (.25 + 1.0 * r), r, f
def crack(pts, w=1.3, d=5., seed=0):                    # 一道裂缝：一根连着的折线，越往下越细
    for i, ((x0, y0), (x1, y1)) in enumerate(zip(pts, pts[1:])):
        ln = math.hypot(x1 - x0, y1 - y0); a = ((X - x0) * (x1 - x0) + (Y - y0) * (y1 - y0)) / ln; b = (-(X - x0) * (y1 - y0) + (Y - y0) * (x1 - x0)) / ln + .9 * wave(Y, 7, seed + 5); t = (i + np.clip(a / ln, 0, 1)) / (len(pts) - 1); S.dig((np.abs(b) < w * (1 - .55 * t)) & (a > -.8) & (a < ln + .8), d * (1 - .4 * t))
def gully(x0, y0, y1, w0, w1, d, seed=0, wob=3.5):      # 一道冲沟：越往下越宽，沟底发湿，两边的土往里塌
    t = np.clip((Y - y0) / (y1 - y0), 0, 1); c = x0 + wob * wave(Y, 47, seed) + 1.2 * wave(Y, 13, seed + 1); w = w0 + (w1 - w0) * t + 1.6 * wave(Y, 17, seed + 2); q = np.abs(X - c) / w; m = (q < 1) & (Y > y0) & (Y < y1); S.dig(m, d * (1 - q ** 1.5) * sm(0, .12, t)); S.stain(m & (q < .42), DAMP, .1); return c
def cliffbody():
    D = Y - dip(X); m = (X > 190 + 1.6 * wave(Y, 23, 2) - 9 * sm(300, 402, Y) + 6 * bumpx(Y, 200, 250, 16) - 1.) & (Y >= 180); z = 3. * wn(X, Y, 71, 52, 11) * busy + 1.5 * wn(X, Y, 25, 19, 12) * busy + .5 * fnoise(X, Y, 9, 7, 14) * busy + (Y - 180) / 220 * 7
    z = z - 16 * (1 - np.sqrt(np.clip(1 - np.clip((214 - X) / 26, 0, 1) ** 2, 0, 1)))        # 西头的崖角是圆的
    gone = bnoise(X, D * .6, 57, 60, 21)                                                      # 硬层有几段已经塌了
    h1 = sm(206, 209, D + 1.2 * wave(X, 9, 31)) * (1 - sm(221, 224, D + 2.4 * wave(X, 14, 32) + 1.2 * wave(X, 5, 33))) * sm(-.45, -.2, gone); z = z + 4.6 * h1 * (.5 + .5 * busy)
    r, rr, rf = ribs(X, Y, 41, 7, 41); soft = sm(216 + 16 * rr, 238 + 16 * rr, D) * (1 - sm(262 + 22 * rr, 298, D + 4 * wave(X, 9, 39))); amp = np.clip(.25 + 1.1 * bnoise(X, Y, 120, 70, 45) + .7 * bumpx(X, 1040, 1420, 30) + .5 * bumpx(X, 240, 440, 30), .12, 1.25) * busy; z = z + r * soft * amp
    r2, _, _ = ribs(X, Y, 47, 17, 44); fm = sm(304, 312, D); j = np.floor((D + 1.2 * wave(X, 21, 50)) / 9.5); bed = (cellrand(j, 3, 51) - .5) * 2.6 * fm * (D < 356) * busy; z = z + bed + r2 * .55 * fm * busy
    z = z - 1.6 * bumpx(D, 296, 305, 1.2) + 8 * sm(352, 402, Y + 4 * wave(X, 53, 55)) ** 1.6
    S.put(z, m & (D < 209), TOP, over=True); S.put(z, m & (D >= 206), SOFT, over=True); S.put(z, m & (h1 > .35), HARD, over=True); S.put(z, m & (D >= 296.5) & (D < 305), WHITE, over=True); S.put(z, m & (D >= 305), FIRM, over=True); S.put(z, m & (Y + 4 * wave(X, 53, 55) + 1.4 * wave(X, 9, 56) > 366), FOOT, over=True)
    n = bnoise(X, Y, 33, 9, 61); S.stain(m & (D < 206) & (n > .42), None, .8); S.stain(m & (D > 236) & (D < 292) & (bnoise(X, Y, 19, 33, 62) > .5), None, -.7); S.stain(m & (D > 306) & (bnoise(X, D, 53, 5, 63) > .42), None, .75)
    for i, (x, y, w) in enumerate(((262, 214, 5), (452, 330, 5), (474, 372, 6), (876, 300, 5), (1003, 215, 6), (1100, 204, 4), (1236, 325, 6), (1254, 332, 4), (1406, 318, 5), (1180, 350, 5), (1068, 332, 4), (1352, 208, 5), (668, 206, 5), (210, 268, 5))): S.dome(x, y, w * (.8 + .5 * (i * 7 % 5) / 4), w * (.5 + .34 * (i * 3 % 4) / 3), 3.4, (ROCKG, HARD, ROCKG.new(L=.60, C=.044, h=38))[i % 3], k=-.4, seed=i, rough=.4)      # 露头的石头，大小位置一个个定
def street_edge(x0, x1, y, seed, mats=None):            # 上街路面的断口：一片挨一片的扁石头和碎瓦
    r = np.random.default_rng(seed); x = x0; mats = mats or [TREAD, TREAD.new(L=.68, h=52), TREAD.new(L=.72, C=.03), T_BUFF.new(L=.71)]
    while x < x1:
        w = r.uniform(7, 17); h = r.uniform(3.2, 5.2)
        if r.uniform() < .86: q = (X > x) & (X < min(x + w - .7, x1)) & (Y >= y) & (Y < y + h - 1.1 * (np.abs(X - x - w / 2) > w * .38)); S.put(np.full(X.shape, S.under(min(x1, x + w / 2), y + 5, 1) + 3.2) - 1.2 * (X > x + w - 2), q, mats[r.integers(0, len(mats))], r.uniform(-.6, .7) + .8 * (Y < y + 1), over=True)
        x += w
def flight(a, b, n, foot, wall, tread, z=15., k=0., cap=3.4, seed=0, right=0.):      # 一段台阶，正面看：每级一条踏面，下面是墙身
    r = np.random.default_rng(seed); st = []
    for i in range(n):
        x0, x1 = a[0] + (b[0] - a[0]) * i / n, a[0] + (b[0] - a[0]) * (i + 1) / n; y = a[1] + (b[1] - a[1]) * (i + .5) / n; st.append((x0, x1, round(y)))
    bot = lambda x: foot(x) if callable(foot) else foot; FN = z + 1.6 * fnoise(X, Y, 31, 23, seed + 5) + .6 * fnoise(X, Y, 11, 8, seed + 6) + (Y - b[1]) / 60; BX = bot(X)
    for i, (x0, x1, y) in enumerate(st):
        last = i == n - 1; m = (X >= round(x0)) & (X < round(x1) + (right * np.clip((Y - y) / 90, 0, 1) if last else 0)) & (Y >= y) & (Y < BX); S.put(FN, m, wall, k, over=True)
    for i, (x0, x1, y) in enumerate(st):      # 踢面：每级左边那道立着的边接光，和踏面连成一条折线
        S.put(z + 4.2, (X >= round(x0) - 1) & (X < round(x0) + 2.4) & (Y >= y) & (Y < min(y + 11, foot if not callable(foot) else 401)), wall, .9, over=True)
    for i, (x0, x1, y) in enumerate(st):
        c = cap + r.uniform(-.6, .9); o = r.uniform(1., 2.6); m = (X >= round(x0) - (i > 0) * 0 - 1) & (X < round(x1) + o) & (Y >= y) & (Y < y + c - .9 * (X > x1)); m &= (X >= round(x0)) | (Y > y + 1); S.put(z + 5.2 - 1.6 * (Y > y + c - 1.4), m, tread, r.uniform(-.5, .6) + .7 * (Y < y + 1), over=True)
    return st
def bigstairs():
    A, B, C = NODE['大台阶脚'], NODE['大台阶中段'], NODE['大台阶顶']; ft = lambda x: 402 + 0 * x
    lt = lambda x: np.interp(x, [A[0] - 8, B[0], C[0]], [402, B[1], C[1]]); S.stain((X > A[0] - 6) & (X < C[0]) & (Y < lt(X) + 5) & (Y > lt(X) - 15 - 5 * wave(X, 17, 12)) & (Y > 190), None, -.8)      # 台阶和崖的夹角里积的灰、返的潮
    st = flight(A, B, 16, ft, RAM, TREAD, seed=3) + flight(B, C, 12, ft, RAM, TREAD, seed=4, right=7); top = lambda x: np.interp(x, [s[0] for s in st] + [st[-1][1]], [s[2] for s in st] + [st[-1][2]])
    body = (X > A[0]) & (X < 688) & (Y > top(X) + 6) & (Y < 402) & (S.Z > 11)
    lf = np.floor((Y + 1.6 * wave(X, 33, 8)) / 12.5); g = (Y + 1.6 * wave(X, 33, 8)) / 12.5 - lf; S.stain(body, None, (cellrand(lf, 3, 9) - .5) * 1.1); S.dig(body & (g < .10) & (wave(X + lf * 37, 17, 10) > -.35), 1.5)      # 夯土：一板一板
    # 上半段的墙身是拿烧坏的匣钵和缸横着垒的：一只只圆底朝外，缝里塞泥
    r = np.random.default_rng(23); y = 396.; row = 0
    while y > 186:
        x = 592 + (row % 2) * 6 + r.uniform(-2, 2)
        while x < 690:
            q = r.uniform(5.2, 7.6); inside = top(min(x, 679)) + 11 < y - q * .6 and x + q < 683 + (y - 180) * .06 and x > 592 + 9 * math.sin(y / 23.)
            if inside and r.uniform() < .93:
                M = [SAG, SAG, SAGL, SAGD][r.integers(0, 4)]; e = S.dome(x + r.uniform(-.8, .8), y + r.uniform(-1, 1), q, q * .93, 3.4, M, z=15.5, k=r.uniform(-.5, .5), sq=2.3); u = r.uniform()
                if u < .30: S.dig(((X - x) / (q - 2)) ** 2 + ((Y - y) / (q - 2.2)) ** 2 < 1, 4.6, SAGD, -.9)      # 口朝外的，里头是空的
                elif u < .5: S.dig(np.abs(np.hypot(X - x, Y - y) - q * .55) < .7, 1.1)
            x += q * 2 + r.uniform(-.2, 1.)
        y -= 11.6; row += 1
    # 台阶底下掏的小棚口：过梁、门洞，里头靠着扫帚和旧缸
    x0, x1, y0 = 584, 616, 352; m = (X > x0) & (X < x1) & (Y > y0 + 4 * ((X - 600) / 16) ** 2) & (Y < 402); S.dig(m, 14, HOLE, -.4 - 1.1 * sm(402, 356, Y)); S.slab(x0 - 6, y0 - 7, x1 + 7, y0 - 1, 3, LOG, z=17, seed=5)
    S.rod(590, 399, 596, 360, 1.8, PLANK, z=4, k=-.6); [S.rod(588.5 + i * 1.3, 401, 590.2 + i * .5, 389, 1.6, STRAW_, z=5, k=-.9 - .4 * (i > 1), grain=False) for i in range(4)]
    for cx, rw, h, M in ((608, 6.5, 20, SAGD), ): t = np.clip((401 - Y) / h, 0, 1); w = np.interp(t, [0, .3, .62, .86, 1], [.6, .92, 1, .62, .72]) * rw; S.put(3 + np.sqrt(np.clip(w * w - (X - cx) ** 2, 0, None)), (np.abs(X - cx) < w) & (Y < 401) & (Y > 401 - h), M, -.5)
def works():                                            # 崖上人用出来的痕迹
    # 漂姐家倒水的陶管 + 湿印 + 草
    x = 437; c = gully(x, 206, 400, 3., 6.5, 3.2, 71, 2.2); wet = (np.abs(X - c) < 5.5 + 3.5 * wave(Y, 19, 73) + 5 * sm(280, 400, Y)) & (Y > 200); S.stain(wet & (Y > 204), DAMP, .2); S.stain(wet & (bnoise(X, Y, 7, 13, 74) > .30) & (Y > 226), MOSS, .1)
    S.rod(x, 180, x, 191, 7.4, T_OLD.new(L=.655), z=5, k=-.2); S.rod(x, 189, x, 203, 6.6, T_BURN.new(L=.62), z=4, k=-.2); S.slab(x - 5, 187.4, x + 5, 190.4, 3, T_OLD.new(L=.66), z=6); S.dig((np.abs(X - x) < 2.6) & (Y > 201.4) & (Y < 203.2), 4, HOLE, -1)
    for gx, gy, h, n, sd_ in ((432, 238, 8, 6, 1), (443, 264, 7, 5, 2)): S.grass(gx, gy, h, n, seed=sd_, z=S.under(gx, gy, 2) + 1)
    # 搭在崖沿上晒的席子，两块石头压着
    M = STRAW_.new(L=.690, C=.050, h=76, tex=lambda u, v, s: .5 * np.sign(np.sin(v * 1.35)) * (wave(u, 9, s) > -.5) - .8 * (np.mod(u + 1.2 * wave(v, 13, s), 12.5) < 1)); bot = 226 + 1.6 * wave(X, 11, 81) + 3 * (X > 326); m = (X > 296 + .6 * wave(Y, 9, 82)) & (X < 333 - .9 * wave(Y, 8, 83)) & (Y >= 181) & (Y < bot); S.put(S.under(314, 214, 6) + 1.6 + 1.1 * wave(X, 8.5, 84) * sm(184, 210, Y), m, M, -.35 - .5 * (Y > bot - 2), over=True); S.dome(302, 181.5, 5.5, 3.4, 4, ROCKG, z=9, seed=3, rough=.15); S.dome(326, 182, 6, 3.6, 4, ROCKG, z=9, seed=4, rough=.15)
    # 面铺烟囱熏的
    for r_, k, M in ((1.35, -.55, None), (1., -.65, None), (.66, -.6, None)): q = np.hypot((X - 273 - .10 * (238 - Y)) / (15 + .20 * np.clip(240 - Y, 0, 99)), (Y - 212) / 33) + .30 * bnoise(X, Y, 14, 11, 91) + .14 * bnoise(X, Y, 5, 4, 92); S.stain((q < r_) & (Y > 185) & (Y < 262), M, k)
    # 塌过、拿土坯补上的一块（拉坯铺顶上）
    j = np.floor((Y + .8 * wave(X, 21, 97)) / 7); x_ = X + (j % 2) * 7 + 3 * cellrand(j, 1, 98); i = np.floor(x_ / 14.5); fx, fy = x_ - i * 14.5, (Y + .8 * wave(X, 21, 97)) - j * 7; m = np.hypot(((i + .5) * 14.5 - (j % 2) * 7 - 3 * cellrand(j, 1, 98) - 716) / 29, (j * 7 + 3.5 - 227) / 19) + .30 * (cellrand(i, j, 95) - .5) < 1; m &= Y > 203; S.stain(m, ADO, (cellrand(i, j, 96) - .5) * 1.1 - .75 * ((fx < 1) | (fy < 1))); S.Z[m] = 1.2 * cellrand(i, j, 94)[m] + (Y[m] - 180) / 31
    # 两家中间那道深沟、踩光的脚窝、沟底的石头
    gully(871, 188, 400, 3.5, 8, 6.5, 101, 3.); [S.dig(np.hypot((X - 886 - sx) / 4.2, (Y - y) / 2.6) < 1, 3, None, -.3) for y, sx in ((197, -3), (209, 3.5), (222, -3), (236, 3), (249, -3.5), (262, 3))]; [S.dome(x, y, w, w * .72, 4.5, ROCKG, k=-.2, seed=x, rough=.2) for x, y, w in ((866, 397, 7), (878, 398, 6), (872, 391, 5), (890, 399, 4))]
    # 撑崖的木桩：三根桩顶着几块横板，板缝里漏出松土
    x0, x1 = 1052, 1146; m = (X > x0 - 4) & (X < x1 + 6) & (Y > 200) & (Y < 262); S.dig(m, 1.6 * bumpx(X, x0, x1, 4))
    for i, (ya, yb, xa, xb) in enumerate(((207, 218, x0 - 4, 1109), (209, 219, 1112, x1 + 6), (244, 255, x0 + 2, x1 - 4))): S.slab(xa, ya, xb, yb, 3, PLANK, z=2.4, k=(-.3, .1, -.2)[i], seed=i + 7, rough=.8)
    for i, (xa, xb, w, yt) in enumerate(((1066, 1063, 7, 194), (1131, 1129, 6, 198))): S.rod(xa, yt, xb, 401, w, LOG, z=5.5, k=.1, w1=w + 1.5, seed=i + 2, wob=.5); S.dome(xa, yt + 1, w * .62, 2.4, 3, LOG, z=8, k=.6)
    # 小龛：放着油灯和一只碗
    x, y = 1210, 236; m = (np.abs(X - x) < 11) & (Y < y) & (Y > y - 13 - 6.5 * np.sqrt(np.clip(1 - ((X - x) / 11.5) ** 2, 0, 1))); S.dig(m, 11, HOLE, .5 - .8 * sm(y, y - 16, Y)); S.stain((np.abs(X - x - 1.5) < 4 + 3 * wave(Y, 5, 3) + .3 * (y - 19 - Y)) & (Y < y - 19) & (Y > y - 36), None, -.9); S.slab(x - 14, y, x + 14, y + 3.4, 4, TREAD, z=5, k=-.2, seed=4)
    for cx, prof, h, M in ((x - 4, [3.6, 4.2, 2.4, 1.6], 7, SAGL), (x + 5, [2, 3.2, 4], 4, T_BUFF)): t = np.clip((y - Y) / h, 0, 1); w = np.interp(t, np.linspace(0, 1, len(prof)), prof); S.put(-1 + np.sqrt(np.clip(w * w - (X - cx) ** 2, 0, None)), (np.abs(X - cx) < w) & (Y < y) & (Y > y - h), M, .2)
    # 东头断了一节的落水管，水自己冲出一道沟
    x = 1394; S.rod(x, 180, x, 196, 7, T_OLD.new(L=.65), z=5, k=-.2); S.slab(x - 4.6, 193, x + 4.6, 196, 3, T_OLD.new(L=.66), z=6); gully(x - 1, 198, 400, 3.5, 10, 7, 111, 4.)
    # 泥场后墙：白泥往里挖进去一长条，顶上是硬土檐，留着镐印
    e = 322 + 3 * wave(X, 31, 121) + 1.3 * wave(X, 7, 122); f = 374 + 4 * wave(X, 43, 123); q = bumpx(X, 1158, 1420, 7) * sm(e - 2, e + 1.5, Y) * (1 - sm(f - 10, f + 6, Y)); S.dig(q > .02, 9 * q); S.stain((q > .3) & (Y < 352 + 3 * wave(X, 23, 125)), WHITE.new(L=.640, C=.044, h=56), 0)
    r = np.random.default_rng(5)
    for _ in range(26): cx, cy = r.normal(1352, 26), r.uniform(330, 364); L_ = r.uniform(5, 10); a = r.uniform(-.25, .25); u = (Y - cy); v = (X - cx) - (a - .55) * u; S.dig((np.abs(v) < 1.7 * (1 - np.abs(u) / L_)) & (np.abs(u) < L_), 1.7)      # 镐印都往一个方向斜
    # 砌死的旧窑口
    x, y0 = 1262, 402; R = 21; arch = lambda k: (np.abs(X - x) < R + k) & (Y > 372 - np.sqrt(np.clip((R + k) ** 2 - (X - x) ** 2, 0, None)) * .95) & (Y < y0); S.put(8., arch(6) & ~arch(0), SAG.new(L=.60), 0, over=True); an = np.arctan2(372 - Y, X - x); S.dig(arch(6) & ~arch(0) & (np.mod(an * 9.2 + .3, 1.) < .15) & (Y < 373), 1.6); S.dig(arch(6) & ~arch(0) & (np.mod(Y, 9) < 1) & (Y >= 373), 1.6); S.put(1.2, arch(0), ADO.new(L=.595), 0, over=True); j = np.floor(Y / 7.5); xx = X + (j % 2) * 6.5; i = np.floor(xx / 13); S.dig(arch(0) & ((xx - i * 13 < 1) | (Y - j * 7.5 < 1)), 1., None, 0); S.stain(arch(0), None, (cellrand(i, j, 5) - .5) * 1.2); S.dig(arch(0) & (np.hypot((X - x - 9) / 5.5, (Y - 362) / 4) + .3 * wave(X, 3, 2) < 1), 6, HOLE, -.6); S.stain((np.abs(X - x + 2) < 12 + 4 * wave(Y, 5, 1)) & (Y < 346) & (Y > 326 + 4 * wave(X, 5, 2)), None, -.9)
    # 裂缝：只在空处
    crack([(1173, 188), (1174, 199), (1171, 207), (1172, 219), (1169, 226)], 1.5, 4.5, 3); crack([(1341, 226), (1340, 239), (1343, 251), (1342, 270)], 1.1, 3.2, 5); crack([(1019, 196), (1016, 212), (1021, 230)], 1.1, 4, 7); crack([(226, 206), (229, 232), (224, 262), (228, 296)], 1.3, 4, 8)
    for x, y, h, n, sd_ in ((468, 226, 8, 7, 1), (680, 0, 0, 0, 0)):      # 硬层顶上、崖缝里长的草
        if h: S.grass(x, y, h, n, DRYG.new(L=.62, C=.048) if sd_ % 2 else GR.new(L=.56, C=.045), sd_, z=S.under(x, y, 3) + 1)
    for x, h, n, sd_ in ((222, 9, 8, 1), (360, 6, 6, 2), (442, 11, 10, 3), (460, 7, 6, 4), (848, 7, 7, 5), (1036, 10, 9, 6), (1186, 12, 11, 7), (1200, 7, 6, 8), (1330, 9, 8, 9), (1424, 8, 8, 10)): S.hang(x, 184, h, n, GR.new(L=.555, C=.046, h=100 - sd_), sd_, z=8.5)
def slope_():                                            # 晒场的坡：晒得最久，比下面浅、灰；左头塌成圆肩
    T = Relief(base=180, h=190); X, Y = T.X, T.Y; SL = Mat(.735, .034, 62, .5, (25, 9)); SL2 = Mat(.700, .040, 54, .5, (19, 11)); SLH = Mat(.752, .038, 64, .4, (27, 6)); DP = Mat(.655, .036, 48, .4, (6, 12))
    d = Y - 5 * wave(X, 230, 131) - 2 * wave(X, 61, 132) - .8 * wave(X, 11, 133); lx = 954 - 24 * sm(20, 180, Y) + 4 * wave(Y, 33, 134) + 1.6 * wave(Y, 9, 135); top = 9 + 2.2 * wave(X, 47, 136) + .8 * wave(X, 9, 137) + 26 * (1 - sm(952, 992, X)) ** 2; m = (X > lx) & (Y > top) & (Y < 181)
    r, _, _ = ribs(X, Y, 141, 14, 38); z = 2.6 * fnoise(X, Y, 67, 41, 142) + 1.2 * fnoise(X, Y, 21, 15, 143) + .4 * fnoise(X, Y, 8, 6, 146) + (Y - 10) / 170 * 9 - 15 * (1 - np.sqrt(np.clip(1 - np.clip((lx + 24 - X) / 24, 0, 1) ** 2, 0, 1))) + r * .5 * bumpx(d, 74, 118, 9) * (bnoise(X, Y, 90, 50, 144) > -.1) + 3.4 * sm(48, 50, d) * (1 - sm(61, 63.5, d + 2 * wave(X, 13, 145))) * sm(-.35, -.1, bnoise(X, Y * .3, 64, 60, 147))
    T.put(z, m, SL, over=True); T.put(z, m & (d > 63), SL2, over=True); T.put(z, m & (d > 48) & (d < 62) & (bnoise(X, Y * .3, 64, 60, 147) > -.25), SLH, over=True); T.stain(m & (bnoise(X, Y, 37, 11, 148) > .45), None, .7); T.stain(m & (d > 66) & (bnoise(X, Y, 33, 7, 149) > .5), None, .6)
    globals()['S'], keep = T, S; o = globals()['X'], globals()['Y']; globals()['X'], globals()['Y'] = X, Y
    for gx, w0, w1, dd, sd_ in ((1405, 3, 9, 6, 152),): c = gx + 4 * wave(Y, 47, sd_) + 1.4 * wave(Y, 12, sd_ + 1); y0 = 60 if gx > 1400 else 14; t = np.clip((Y - y0) / (180 - y0), 0, 1); q = np.abs(X - c) / (w0 + (w1 - w0) * t); T.dig((q < 1) & (t > 0), dd * (1 - q ** 1.5) * sm(0, .2, t)); T.stain((q < .4) & (t > 0), DP, .2)
    a, b = NODE['晒场台阶脚'], NODE['晒场台阶口']; st = flight(a, b, 14, 181, RAM.new(L=.700, C=.036, h=58), Mat(.745, .034, 64, .4, (9, 3)), z=17, seed=151, right=5); tp = lambda x: np.interp(x, [s[0] for s in st] + [st[-1][1]], [s[2] for s in st] + [st[-1][2]])
    body = (X > a[0]) & (X < 1372) & (Y > tp(X) + 6) & (Y < 181) & (T.Z > 12); j = np.floor((Y + wave(X, 25, 161)) / 8); xx = X + (j % 2) * 8 + 4 * cellrand(j, 1, 162); i = np.floor(xx / 17); old = np.hypot((X - 1354) / 13, (Y - 128) / 15) + .35 * bnoise(X, Y, 11, 9, 163) < .8; T.stain(body & old, ADO.new(L=.685, C=.038), (cellrand(i, j, 164) - .5) * 1.1); T.dig(body & old & ((xx - i * 17 < 1) | (Y + wave(X, 25, 161) - j * 8 < 1)) & (cellrand(i, j, 165) > .12), .7)
    x0, x1 = 1322, 1350; m = (X > x0) & (X < x1) & (Y > 146 + 9 * ((X - 1336) / 14) ** 2) & (Y < 180); T.dig(m, 12, HOLE.new(L=.46), -.4 - .8 * sm(180, 146, Y))      # 台阶底下的小拱洞，关着木栅
    for i, bx in enumerate((1325.5, 1331, 1336.2, 1342, 1347)): T.rod(bx, 180, bx + (.6 if i % 2 else -.4), 147 + 9 * ((bx - 1336) / 14) ** 2, 2.5, PLANK.new(L=.64), z=10, seed=i)
    T.slab(1322, 168, 1350, 171, 1.6, PLANK.new(L=.62), z=12, seed=4)
    # 台阶上半截：从台阶口一直上到晒场，嵌在坡里切出来的一条槽里，和下半截同样的踏步
    n2 = 7; ux0, uy0, ux1, uy1 = 1367, 64, 1430, 10; ln = lambda x: np.interp(x, [ux0, ux1], [uy0, uy1]); gap = (X > ux0 - 1 + 1.2 * wave(Y, 9, 171)) & (X < 1437) & (Y < ln(X) + 5) & (Y > np.maximum(ln(X) - 19 - 1.5 * wave(X, 9, 173) + 9 * sm(1385, 1367, X), 11 + 1.2 * wave(X, 7, 174))); T.dig(gap, 7, SL2.new(L=.655), -.35)
    for i in range(n2):
        a0, a1 = round(ux0 + 9 * i), round(ux0 + 9 * (i + 1)) + (3 if i == n2 - 1 else 0); y = round(uy0 + (uy1 - uy0) * (i + .5) / n2); kk = (.2, -.3, .1, -.1, .35, -.2, 0)[i]
        T.put(15, (X >= a0) & (X < a1) & (Y >= y) & (Y < y + 13 - 2 * (X > a1 - 2)), RAM.new(L=.700, C=.036, h=58), kk * .6, over=True); T.put(18.4, (X >= a0 - 1) & (X < a0 + 2.2) & (Y >= y) & (Y < y + 9), RAM.new(L=.700, C=.036, h=58), .9, over=True); T.put(20 - 1.4 * (Y > y + 2.4), (X >= a0 - 1) & (X < a1 + (1, 2, 1.4, 1, 2, 1, 1)[i]) & (Y >= y) & (Y < y + (3.4, 4, 3, 3.8, 3.2, 4, 3.4)[i]), Mat(.745, .034, 64, .4, (9, 3)), kk + .7 * (Y < y + 1), over=True)
    # 从坡顶溜瓦下来的木滑槽：两块长板钉成的，架在三根矮桩上，底下掉了几片碎的
    P0, P1 = (1014, 13), (1062, 172); dx, dy = P1[0] - P0[0], P1[1] - P0[1]; L0 = math.hypot(dx, dy); av = ((X - P0[0]) * dx + (Y - P0[1]) * dy) / L0; pv = ((X - P0[0]) * dy - (Y - P0[1]) * dx) / L0; on = (av > 0) & (av < L0) & (np.abs(pv) < 6.2); jn = np.floor(av / 43 + .3); WD = OLDW.new(L=.665, C=.040, tex=None)
    for t in (.30, .62, .88): px, py = P0[0] + dx * t, P0[1] + dy * t; T.slab(px - 9, py - 2, px + 9, py + 2, 4, LOG.new(L=.60), z=10, seed=int(t * 9)); T.rod(px - 7, py, px - 8, py + 9, 3, LOG.new(L=.57), z=9, seed=2)
    T.put(14.5, on, WD.new(L=.61), (cellrand(jn, 1, 182) - .5) * .8 + .25 * wave(av, 21, 183), over=True); T.put(19, on & (np.abs(pv) > 3.8), WD, (cellrand(jn, 2, 184) - .5) * .7, over=True); T.dig(on & (np.mod(av / 43 + .3, 1) < .025), 1.2, None, -.6)
    for i, (x, y, w) in enumerate(((1066, 178, 4.5), (1074, 179, 3.4), (1059, 179, 3), (1069, 174, 3.6), (1080, 180, 2.4))): T.slab(x - w, y - 1.8, x + w, y + 1.2, 2.2, [T_OLD, T_BUFF, T_NEW][i % 3].new(L=.68), z=T.under(x, y, 2) + 1.5, seed=i, k=(.2, -.3, .1)[i % 3], rough=.4)
    # 坡腰一丛龙舌兰，抽了一根花茎
    for i, (ax, ay, R_) in enumerate(((1252, 74, 13), (1270, 79, 8.5))):
        for j_, an in enumerate((-1.45, 1.4, -1.1, 1.05, -.72, .7, -.36, .34, .02)): T.rod(ax + 1.5 * math.sin(an), ay, ax + R_ * math.sin(an), ay - R_ * (.35 + .75 * math.cos(an)), 3.6 if R_ > 10 else 2.8, Mat(.63 - .02 * (j_ % 3), .036, 148, .2), z=T.under(ax, ay, 3) + 4 + j_ * .3, w1=.9, k=(.3, -.5, .1)[j_ % 3], grain=False)
    T.rod(1253, 66, 1257, 34, 1.9, Mat(.66, .05, 108, 0), z=22, w1=1.4, grain=False)
    for i, (x, y, w) in enumerate(((1257, 33, 2.6), (1253.6, 37, 2.2), (1260.4, 38, 2.4), (1254, 43, 1.9), (1259.6, 45, 1.8))): T.dome(x, y, w, w * .7, 2, Mat(.74, .075, 88, 0), z=23, seed=i, k=.2)
    for x, y, h, n, sd_ in ((985, 24, 7, 8, 1), (1052, 13, 8, 9, 2), (1150, 12, 6, 8, 3), (1232, 10, 9, 11, 4), (1306, 11, 6, 6, 5), (1190, 50, 7, 7, 7)): T.grass(x, y + 1, h, n, DRYG.new(L=.72, C=.045), sd_, z=T.under(x, y + 2, 3) + 1)
    for r_ in D_['rooms']:
        x, y, w, h = r_['rect']
        if y + h < 200 and x > 850: occ_rect(T, x - 7, y - r_['roof']['h'], x + w + 7, y + h, 15)
    T.light(gain=.62); im = T.paint(1.6 * np.clip(1 - (180 - Y) / 40, 0, 1) * T.dark); globals()['S'] = keep; globals()['X'], globals()['Y'] = o; im[181:] = 0; return im
def cellar():                                           # 地窖后壁：左头老水道、中间泥窖、右头旧土洞。暗，但分得出东西
    T = Relief(y0=396, h=144, base=510); X, Y = T.X, T.Y; W0 = Mat(.405, .030, 24, .15, (43, 13), lo=-4); W1 = Mat(.385, .026, 8, .15, (47, 11), lo=-4); W2 = Mat(.400, .034, 30, .15, (43, 13), lo=-4)
    a, b = bumpx(X, -40, 420, 60), bumpx(X, 1190, 1500, 40); z = 3.4 * fnoise(X, Y, 57, 41, 171) + 1.2 * fnoise(X, Y, 25, 18, 172) + .3 * fnoise(X, Y, 9, 7, 173)
    z = z + a * (2.6 * wave(Y + 5 * wave(X, 83, 174) + 1.5 * wave(X, 19, 175), 10, 176))      # 水磨出来的横纹
    T.put(z, np.ones(X.shape, bool), W0, over=True); T.put(z, a + .55 * bnoise(X, Y, 61, 27, 178) + .2 * bnoise(X, Y, 17, 11, 179) - .6 * (a < .02) > .5, W1, over=True); T.put(z, b + .55 * bnoise(X, Y, 53, 25, 180) + .2 * bnoise(X, Y, 15, 11, 181) - .6 * (b < .02) > .5, W2, over=True); T.stain(bnoise(X, Y, 43, 13, 177) > .4, None, .7)
    r = np.random.default_rng(6)                        # 泥窖：镐印，一片一片的，朝一个方向
    for cx, cy, n in ((640, 462, 9), (800, 458, 7), (1010, 460, 10), (1130, 468, 6), (870, 470, 5)):
        for _ in range(n): x, y = cx + r.normal(0, 22), cy + r.normal(0, 9); L_ = r.uniform(5, 9); u = Y - y; v = X - x + .6 * u; T.dig((np.abs(v) < 1.8 * (1 - np.abs(u) / L_)) & (np.abs(u) < L_), 1.8)
    for x, w, sd_ in ((575, 5, 1), (985, 6, 2), (1155, 4, 3)): c = x + 3 * wave(Y, 31, sd_ + 180); T.stain((np.abs(X - c) < w + 2 * wave(Y, 11, sd_ + 184)) & (Y > 440), Mat(.375, .024, 10, .3, (5, 12), lo=-4), .2)      # 渗水
    yl = 497 + .8 * wave(X, 61, 190) - (510 - 513) * 0; fade = sm(330, 500, X); yl = yl + 13 * fade ** 1.5; m = X < 520; T.stain(m & (Y > yl), Mat(.370, .020, 0, .3, (15, 4), lo=-4), 0); T.stain(m & (np.abs(Y - yl) < 1.1) & (bnoise(X, Y, 23, 9, 192) > -.55 + .9 * fade), Mat(.45, .024, 36, .2, lo=-4), .3)      # 水线
    x, y = 372, 484; m = (np.abs(X - x) < 15) & (Y > y - 15 * np.sqrt(np.clip(1 - ((X - x) / 15.5) ** 2, 0, 1))) & (Y < 512); rim = (np.abs(X - x) < 20) & (Y > y - 20 * np.sqrt(np.clip(1 - ((X - x) / 20.5) ** 2, 0, 1))) & (Y < 512) & ~m; T.put(5., rim, SAGD.new(L=.46), 0, over=True); an = np.arctan2(y - Y, X - x); T.dig(rim & (np.mod(an * 6.1 + .2, 1) < .16) & (Y < y), 1.8); T.dig(m, 12, HOLE.new(L=.33, lo=-3), 0); [T.rod(bx, 512, bx, 470, 2.2, Mat(.44, .04, 34, 0), z=0) for bx in (363, 371.5, 380)]      # 老水道的石拱口，竖着几根锈铁条
    for i, (x, w, lean) in enumerate(((600, 6, 1), (740, 7, -1.5), (896, 6, 1), (1060, 7, 2), (1200, 6, -1))):      # 撑木，顶着一块横板
        T.rod(x + 3 + lean, 443, x + 3, 514, w, LOG.new(L=.505, lo=-5), z=6, seed=i + 20, wob=.6, w1=w + 1); T.slab(x - 14 - 3 * (i % 2), 437, x + 21 + 4 * (i == 1), 443.5, 5, PLANK.new(L=.53, lo=-5), z=6, seed=i + 3)
        if i in (1, 3): T.rod(x + 3, 470, x + 17, 444, 3.6, LOG.new(L=.49, lo=-5), z=5, seed=i)
    x, y = 1094, 466; m = (np.abs(X - x) < 10) & (Y < y) & (Y > y - 10 - 6 * np.sqrt(np.clip(1 - ((X - x) / 10.5) ** 2, 0, 1))); T.dig(m, 9, HOLE.new(L=.33), .2); T.slab(x - 12, y, x + 12, y + 3, 3, PLANK.new(L=.52), z=3); t = np.clip((y - Y) / 8, 0, 1); w = np.interp(t, [0, .5, .8, 1], [2.6, 3.6, 1.8, 2.4]); T.put(-1 + np.sqrt(np.clip(w * w - (X - x + 3) ** 2, 0, None)), (np.abs(X - x + 3) < w) & (Y < y) & (Y > y - 8), SAGL.new(L=.55), 0)
    for i, (x, y, w) in enumerate(((68, 470, 8), (236, 458, 6), (300, 476, 5), (482, 466, 7), (530, 480, 5), (1252, 466, 7), (1398, 474, 8), (1420, 462, 5))): T.dome(x, y, w, w * .66, 4, ROCKG.new(L=.47, C=.02, lo=-4), k=-.2, seed=i, rough=.2)
    for i, (x, h, bx) in enumerate(((455, 40, 9), (541, 30, -7), (1236, 34, 8), (146, 26, -5))):      # 从上面扎下来的树根，分两三叉
        R_ = Mat(.455, .034, 40, 0); T.rod(x, 432, x + bx * .5, 436 + h * .45, 3.4, R_, z=5, w1=2.4, wob=.6, seed=i, grain=False); T.rod(x + bx * .5, 436 + h * .45, x + bx, 436 + h, 2.4, R_, z=5, w1=1.3, wob=.7, seed=i + 5, grain=False); T.rod(x + bx * .3, 436 + h * .25, x - bx * .7, 436 + h * .72, 2.2, R_, z=5, w1=1.3, wob=.5, seed=i + 9, grain=False)
    T.occ[(Y < roofline(X)) & (np.abs(X - 1330) > 11) & (np.abs(X - 830) > 11)] = 22
    day = np.exp(-(((X - 1330 - (Y - 402) * .25) / (15 + (Y - 402) * .10)) ** 4)); T.sunk = day      # 1330 的洞口落下来的一道天光；西口透进一点光；拉坯铺的洞口盖着，只有一点
    west = np.clip(1 - X / 150, 0, 1) ** 1.6; T.lift = 2. * np.floor(day * 3.2) / 3 + 2.2 * west + .3 * np.exp(-((X - 1330) / 95) ** 2) + .7 * np.exp(-((X - 830) / 40) ** 2) - .5 * sm(470, 440, Y)
    globals()['S'], keep = T, S; o = globals()['X'], globals()['Y']; globals()['X'], globals()['Y'] = X, Y
    for x, (yt, yb) in ((830, (396, 513)), (1330, (396, 517))): ladder_(T, x, yt, yb, LOG.new(L=.56, lo=-5), 9)
    globals()['S'] = keep; globals()['X'], globals()['Y'] = o; T.light(gain=.62, amb=-.5, T=14); return T.paint(None)
def ladder_(T, x, y0, y1, mat, z, seed=0):              # 梯子：两根歪一点的木杆，一根根横档绑上去
    r = np.random.default_rng(int(x) + seed); y = y0 + 5.
    while y < y1 - 3: T.rod(x - 6, y + r.uniform(-.5, .5), x + 6.5, y + r.uniform(-.5, .5), 2.3, mat, z=z + 1.4, k=.25, seed=int(y)); y += r.uniform(7.2, 8.8)
    for a, q in ((-5, 1), (5, 2)): T.rod(x + a, y0, x + a, y1, 2.7, mat, z=z, k=.2, seed=q)
def shaded():
    p = PREV / '_层' / '树.png'
    if p.exists(): a = np.array(Image.open(p))[174:406, :, 3] > 0; S.occ[a] = np.maximum(S.occ[a], 13)
    _shaded()
def _shaded():                                           # 房子、树、竹架投在崖上的影子：它们不在这一层，只当遮光的板子
    for r in D_['rooms']:
        x, y, w, h = r['rect']; o = r['roof']['overhang']; k = r['roof']
        if y + h < 200: continue
        if k['shape'] == 'gable':
            for i in range(8): t = i / 8; occ_rect(S, x - o + (w / 2 + o) * t, y - k['h'] * (t + .125), x + w + o - (w / 2 + o) * t, y + 4, 17)
        else: occ_rect(S, x - (o if k['h'] else 0), y - k['h'], x + w + (o if k['h'] else 0), y + h, 17)
    occ_rect(S, 1032, 281, 1440, 285, 19); [occ_rect(S, x, 284, x + 5, 402, 17) for x in (1046, 1170, 1294, 1412)]; occ_rect(S, 882, 180, 884, 276, 9); occ_rect(S, 889, 180, 891, 276, 9); occ_rect(S, 0, 181, 192, 186, 8)
if __name__ == '__main__':
    part = sys.argv[1] if len(sys.argv) > 1 else 'all'; T_ = LAND / '_preview' / '_层'; T_.mkdir(exist_ok=True)
    if part in ('all', '坡'): Image.fromarray(slope_()).save(T_ / '坡.png')
    if part in ('all', '窖'): Image.fromarray(cellar()).save(T_ / '窖.png')
    if part in ('all', '崖'):
        cliffbody(); street_edge(188, GW, 180, 5); bigstairs(); works(); shaded(); S.light(gain=.72)
        im = S.paint(2.2 * np.clip(1 - (400 - Y) / 60, 0, 1) * S.dark); im[(Y > 403) | ((np.abs(X - 1330) < 11) & (Y > 400))] = 0; Image.fromarray(im).save(T_ / '崖.png')
    if part in ('all', '合'):
        im = Image.new('RGBA', (GW, GH)); im.alpha_composite(Image.open(T_ / '坡.png')); q = np.array(Image.open(T_ / '窖.png')); yy, xx = np.mgrid[396:540, 0:GW]; q[yy < np.round(line_at(STREET, xx)) + 2] = 0; im.alpha_composite(Image.fromarray(q), (0, 396)); im.alpha_composite(Image.open(T_ / '崖.png'), (0, 174)); out_png(im, 'cliff')
