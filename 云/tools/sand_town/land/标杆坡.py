"""碎瓦坡标杆：坡面、脚边、最前。标杆坡.py 坡 | 脚边 | 最前。"""
from 标杆 import *
a0, b0 = DUMP
def TH(x): return 98 * np.sin(np.pi * np.clip((x - a0) / (b0 - a0), 0, 1) ** 1.5) ** .8
def sf(x): return float(surf(np.array(float(x))))
def ang(x, d=6): return math.degrees(math.atan((sf(x + d) - sf(x - d)) / (2 * d)))
def flat(S, x, y, w, th, deg, M, z, k=0, seed=0):       # 一片平瓦的侧面：断口是斜茬
    r = np.random.default_rng(seed); u, v = rotp(S.X, S.Y, x, y, deg); m = (np.abs(v) < th / 2) & (u > -w / 2 + r.uniform(0, .5) * (v + th / 2)) & (u < w / 2 - r.uniform(0, .8) * (th / 2 - v)); S.put(z - .5 * (v > th * .2), m, M, k, over=True); return m
def face(S, x, y, w, h, deg, M, z, k=0, seed=0):        # 一片瓦的正面：掉了一角，中间微微鼓
    r = np.random.default_rng(seed); u, v = rotp(S.X, S.Y, x, y, deg); c = r.uniform(.25, .7); m = (np.abs(u) < w / 2) & (np.abs(v) < h / 2) & (u * c + v < h * .5 + .8 * wave(u, 3, seed)); S.put(z + .9 * np.sqrt(np.clip(1 - (2 * u / w) ** 2, 0, 1)), m, M, k, over=True); S.stain(m & (v < -h / 2 + 1.3), None, .7); return m
def arch(S, x, y, R, th, deg, M, z, k=0, seed=0, half=1.):  # 弯瓦的断面：半个圈，朝上扣或者仰着
    u, v = rotp(S.X, S.Y, x, y, deg); q = np.hypot(u, v * 1.15); m = (q < R) & (q > R - th) & (v < R * (1 - half) + .4 * wave(u, 3, seed)); S.put(z + (R - np.abs(u)) * .12, m, M, k, over=True); S.put(z - 4, (q <= R - th) & (v < 0), Mat(.36, .045, 24, 0), -.4, over=False); return m
def shard(S, x, y, R, w, deg, M, z, k=0, seed=0):       # 罐子上掉下来的一大块：弧面，带一截口沿
    u, v = rotp(S.X, S.Y, x, y, deg); m = (np.abs(u) < w / 2 - .22 * np.maximum(v, 0) + .9 * wave(v, 4, seed)) & (v > -R * .5) & (v < R * .5 - .10 * np.abs(u) + 1.1 * wave(u, 4, seed + 1)); S.put(z + 1.8 * np.sqrt(np.clip(1 - (2 * u / w) ** 2, 0, 1)), m, M, k, over=True); S.put(z + 3.2, m & (v < -R * .5 + 2.2), M, k + .4, over=True); S.stain(m & (np.abs(v + R * .5 - 5) < .7), None, -.7); return m
def pipe(S, x0, y0, x1, y1, w, M, z, seed=0):           # 陶管：一头有箍，断口黑洞洞
    a, v, m = S.rod(x0, y0, x1, y1, w, M, z=z, seed=seed, flat=.5, grain=False); ln = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / ln, (y1 - y0) / ln; S.rod(x1 - ux * 4.5, y1 - uy * 4.5, x1, y1, w + 3, M, z=z + 1, flat=.5, k=.3, grain=False); S.rod(x1 - ux * 1.2, y1 - uy * 1.2, x1 + ux * .4, y1 + uy * .4, w - 1.5, Mat(.30, .035, 24, 0), z=z + 6, k=-.6, grain=False)
def yr(i, r, dl=0): L, C, h = YEARS[i % 10]; return Mat(L + dl + .02 * r.normal(), C * r.uniform(.85, 1.12), h + r.uniform(-6, 6), .25, (5, 3))
CALM = ((2752, 2786), (2886, 2938))                      # 踩平了的两段，歇眼睛
def calm(x): return max(bumpx(np.array(float(x)), a, b, 7) for a, b in CALM)
def cast_(S, *a): return __import__('标杆光').cast(S, *a)
def slope():
    from 剖面二 import potbank
    x0, y0 = 2290, 92; S = Relief(x0, y0, 970, 450, base=400); X, Y = S.X, S.Y; G = surf(X); D = Y - G; th = (TH(X) + 3 + 2 * wave(X, 9, 501)) * (1 - sm(b0 - 46, b0 + 4, X)); t = np.clip((X - a0) / (b0 - a0), 0, 1); base = (D > -.2) & (D < th) & (X > a0 - 2) & (X < b0 + 6) & (th > 4); f = np.clip(D / np.maximum(th, 1), 0, 1); R = np.round(G)
    sec, slift = potbank(S, None, D, (Y > R) & (X < 3250) & ~hollow(X, Y, R))
    # 底子：压实了的旧瓦和土，越深越暗，不抢眼
    S.put(6.2 + 2.6 * (1 - f) + .5 * wn(X, Y, 41, 13, 502), base, Mat(.475, .060, 34, .2, (27, 7)), over=True); S.stain(base & (f > .52 + .07 * wave(X, 31, 504)), Mat(.425, .050, 28, .2, (31, 9)), 0)
    # 坡底下压实的旧瓦：贴着坡面密，往下越来越稀、越来越暗，一层一层都顺着当年的坡
    rb = np.random.default_rng(77); bed = []
    for _ in range(420):
        x = rb.uniform(a0 + 10, b0 - 4); T_ = float(TH(np.array(x))); u_ = rb.beta(1.1, 2.3) * .95
        if T_ > 14 and .16 < u_ and math.sin(x / 19. + 9 * u_) + .5 * math.sin(x / 7.3) > -.35: bed.append((u_, x, sf(x) + u_ * T_))
    for u_, x, y in sorted(bed, reverse=True): q_ = rb.choice([3, 4, 6, 9]); sl = math.degrees(math.atan2(sf(x + 6) - sf(x - 6), 12)) * (1 - .35 * u_); M = yr(int(x / 31 + 4 * u_), rb, -.09 - .10 * u_); flat(S.view(x - 11, y - 9, x + 11, y + 9), x, y, q_, 2 + .15 * q_, sl + rb.normal() * 9, M.new(C=M.C * (1 - .45 * u_)), 9, -.2, int(x * 7))
    r = np.random.default_rng(51); P = []
    # 深处：碎、暗、一层一个颜色；一窝密一窝疏，不铺满
    for _ in range(1500):
        x = r.uniform(a0 + 5, b0); u = r.uniform(.10, .92) ** 1.15; T = float(TH(np.array(x)))
        if T < 8 or bnoise(np.array([[x]]), np.array([[u * 60]]), 27, 9, 506)[0, 0] < .10 + .42 * u: continue
        P.append((u, x, T))
    for u, x, T in sorted(P, reverse=True):
        y = sf(x) + u * T; i = int(u * 7 + .8 * float(wave(np.array(x), 57, 95))); dg = ang(x) * (1 - .35 * u) + r.normal() * 12; w = r.choice([3, 4, 5, 7, 10], p=[.14, .24, .26, .22, .14]); M = yr(i, r, -.035 - .075 * u); flat(S.view(x - 12, y - 12, x + 12, y + 12), x, y, w * 1.4, max(2.2, w * .40), dg, M, 11 + r.uniform(0, 1.6), r.uniform(-.5, .3), int(x * 7))
    for _ in range(150): x = r.uniform(2640, 3050); T = float(TH(np.array(x))); u = 1 + r.normal() * .045; y = sf(x) + u * T; q_ = bnoise(np.array([[x]]), np.array([[3.]]), 23, 9, 507)[0, 0]; q_ > -.15 and flat(S.view(x - 10, y - 10, x + 10, y + 10), x, y, r.choice([3, 5, 8]) * 1.3, r.uniform(2, 3.4), math.degrees(math.atan2(float(TH(np.array(x + 5)) - TH(np.array(x - 5))) + sf(x + 5) - sf(x - 5), 10)) + r.normal() * 14, yr(int(x / 23), r, -.10), 9, -.2, int(x * 5))
    # 塌下去的一块：皮掀了，露出底下的黑土，碎渣流到下面
    q = np.hypot((X - 2716 - .45 * D) / 27, (D - 17) / 14) + .22 * bnoise(X, Y, 8, 6, 510); cav = base & (q < 1.02) & (D > 4.5 + 1.2 * wave(X, 6, 511)); S.dig(cav, 9 * np.clip((1.02 - q) * 3, 0, 1)); S.stain(cav & (q < .92), Mat(.395, .045, 30, .6, (8, 5)), -.2); S.stain(cav & (q < .92) & (D < 11), None, -.7)
    for _ in range(46): x = 2742 + r.normal() * 15; y = sf(x) + 28 + abs(r.normal()) * 13 + (x - 2742) * .1; flat(S, x, y, r.uniform(2.5, 6), r.uniform(1.6, 2.8), ang(x) + r.normal() * 30, yr(r.integers(0, 10), r, -.05), 12 + r.uniform(0, 1), r.uniform(-.4, .4), int(x * 9))
    # 表皮：中等的瓦一片搭一片，朝坡下滑；踩平的地方只有细土
    x = a0 + 4.
    while x < b0 - 4:
        c = calm(x); w = r.uniform(6, 13) if c < .5 else r.uniform(3, 6); g = sf(x)
        if c < .5 or r.uniform() < .35:
            for j in range(3): xx = x + r.uniform(-3, 3); yy = sf(xx) + 9.5 - 3 * j + r.uniform(-.8, .8); flat(S.view(xx - 12, yy - 12, xx + 12, yy + 12), xx, max(yy, sf(xx) + 2.0), w * r.uniform(.8, 1.2), r.uniform(2.6, 4), ang(xx) + r.normal() * (7 if j < 2 else 4), yr(int(x / 41) + j, r, -.01 * (2 - j)), 13 + .9 * j, r.uniform(-.4, .4), int(xx * 11))
        x += w * r.uniform(.55, .9)
    for a, b in CALM: k = bumpx(X, a, b, 6); m = base & (D < 6.5 * k + 1.2 * wave(X, 9, 520)) & (k > .1); S.put(15.5 - .25 * D + .5 * wn(X, Y, 11, 3, 521), m, Mat(.640, .064, 44, .5, (13, 3)), over=True); S.stain(m & (D < 1.3), None, .8)
    # 大件：每一处都不一样。滚得最远的是最大的，所以坡脚的比坡顶大
    B = Mat(.605, .078, 40, .5, (7, 4)); BF = Mat(.70, .058, 66, .4, (7, 4)); GN = Mat(.565, .045, 108, .5, (7, 4)); PK = Mat(.63, .070, 26, .4, (7, 4)); DK = Mat(.455, .040, 26, .5, (6, 4))
    # ① 倒瓦的豁口：刚倒的，一摞没散开的瓦斜插着
    for j in range(6): flat(S, 2606 + j * 3.1, sf(2606 + j * 3.1) - 2.0 + .3 * j, 17, 2.9, ang(2620) - 34 + 3 * j, B.new(L=.60 + .02 * (j % 3)), 17 + .4 * j, 0, 600 + j)
    arch(S, 2642, sf(2642) + 3, 7.5, 2.6, 26, BF, 19, 0, 610); shard(S, 2666, sf(2666) + 1, 11, 14, 48, PK, 18, 0, 611); arch(S, 2655, sf(2655) + 9, 6, 2.4, 40, B, 17, 0, 612)
    # ② 塌口上沿悬出来的大瓦、伸出来的陶管
    flat(S, 2700, sf(2700) + 1.0, 26, 4.2, ang(2700) - 7, BF, 19, 0, 620); flat(S, 2690, sf(2690) + 5, 17, 3.4, ang(2690) + 5, B, 18, 0, 621); pipe(S, 2698, sf(2698) + 27, 2737, sf(2737) - 5, 11, Mat(.615, .074, 44, .4, (9, 3)), 13, 622); shard(S, 2740, sf(2740) + 13, 13, 15, 14, GN, 17, -.2, 623)
    # ③ 半只罐子：裂过一回，有人用铁锔子锔上了，又在里头种了瓜（瓜苗单独出图）
    px, py = 2816, sf(2816); pr = [(0, 12), (3, 12), (5, 10.5), (12, 15.5), (22, 17), (31, 13), (36, 9)]; JM = Mat(.70, .050, 72, .15, (13, 9)); chip = lambda u, v: v < np.interp(u, [-12, -3, 0, 5, 9, 13, 17], [-2, -1, 3, 9, 10, 6, 5]) + .8 * wave(u, 3, 630)
    v_, u, v, ok = jar(S, px, py - 14, pr, JM, 4, 16, chip, Mat(.34, .040, 28, .3), 1, .72, 3.0); gone = ~ok & (np.abs(u) < 17) & (v > -1) & (v < 14); v_.put(17, (v > 8) & (v < 13) & (u > 0) & (u < 13) & ~ok, SOIL[2], .5, over=True); v_.put(v_.Z + 1, ok & (np.roll(gone, 1, 0) | np.roll(gone, -1, 1)), Mat(.80, .040, 74), .5, over=True)
    dr = 8.5 + 3.4 * wave(u, 4.6, 631) + 5 * np.clip(wave(u, 3.2, 633), 0, 1); GR_ = Mat(.53, .056, 128, .2, (5, 5)); v_.stain(ok & (v < dr), GR_, 0); v_.stain(ok & (np.abs(v - dr + 1) < .8), GR_, .8); v_.stain(ok & (v < dr) & (np.abs(u + 7) < 1), None, 1.6)
    ck = u + 6.4 + .10 * v - 1.6 * wave(v, 8, 632); v_.stain(ok & (np.abs(ck) < .55) & (v > 9), DK, -1.0)
    for q in (14, 20, 26): v_.put(v_.Z + 1, ok & (np.abs(v - q) < .7) & (np.abs(ck) < 2.6), Mat(.42, .012, 60), .4, over=True)
    v_.stain(ok & (np.abs(v - 16 - .3 * wave(u, 9, 634)) < .6), None, -.5); v_.stain(ok & (np.abs(v - 23.5 - .3 * wave(u, 11, 635)) < .6), None, -.45); v_.stain(ok & (v > 30 + 1.5 * wave(u, 5, 636)), Mat(.60, .060, 46, .2, (5, 4)), -.2); S.stain(cast_(S, px + 8, px + 15, py + 18, 22, .62) & (S.I >= 0), None, -1.1)
    for j, (x, dx, w) in enumerate(((2797, 8, 9), (2804, 16, 11), (2832, 5, 10), (2838, 13, 12), (2826, 20, 12))): flat(S, x, sf(x) + dx, w, 3.4, ang(x) + (-20, 6, 14, -8, 4)[j], (B, BF, PK, B, GN)[j], 21, 0, 640 + j)
    # ④ 仰着扣着的大弯瓦，三片挨着、一片翘起来
    for x, R_, d, M, dg in ((2852, 9, 4, B, 28), (2866, 7.5, 5, BF, 36), (2878, 10, 8, PK, 30)): arch(S, x, sf(x) + d, R_, 3, dg, M, 18, 0, int(x))
    face(S, 2861, sf(2861) + 17, 15, 10, 38, GN.new(L=.60), 17, 0, 650); flat(S, 2884, sf(2884) - 3.4, 15, 3, ang(2884) - 27, B, 20, .2, 651)
    # ⑤ 坡脚：滚得最远的都是大块。半个缸口、一只几乎好的矮罐、一片立着的屋脊瓦
    shard(S, 2958, sf(2958) + 6, 19, 25, 40, B, 18, 0, 660); jar(S, 2990, sf(2990) - 6, [(0, 6), (2.6, 6), (4, 5), (9, 10), (16, 11), (22, 7.5)], GN.new(L=.60), 24, 18, None, None, 2, .5, 2.4); face(S, 3012, sf(3012) + 9, 20, 13, 31, BF, 17, 0, 661); flat(S, 2974, sf(2974) + 14, 22, 4, ang(2974) - 4, PK, 19, 0, 662); arch(S, 3030, sf(3030) + 5, 11, 3.4, 22, B, 18, 0, 663); flat(S, 3044, sf(3044) + 1.5, 15, 3.4, 9, BF, 19, 0, 664); shard(S, 3052, sf(3052) + 13, 13, 16, -20, PK, 16, -.3, 665)
    # 剖面里：两只没碎的整罐，压在底下几十年了
    for cx, d, tl, M in ((2782, 36, 64, Mat(.505, .055, 40, .5, (7, 4))), (2894, 62, 118, Mat(.48, .036, 92, .5, (7, 4)))): jar(S, cx, sf(cx) + d, [(0, 5), (2, 5), (3.6, 4.2), (8, 9), (15, 10.4), (23, 6)], M, tl, 13, None, None, cx, .4, 2.)
    for x, h, tl in ((2941, 50, 3), (2997, 47, -4)): S.rod(x, sf(x) + 5, x + tl, sf(x) - h, 3, LOG, z=12, w1=2.2, seed=x, wob=.4); S.dome(x, sf(x) + 1, 6, 3.4, 3, SOIL[1], z=13, seed=x, rough=.3)
    S.rod(2603, sf(2603) + 4, 2606, 103, 3.4, LOG, z=9, w1=2.6, seed=7, wob=.5); S.rod(2607, 107, 2592, 104, 2.4, LOG, z=11, w1=1.6, seed=8); S.rod(2604, 116, 2598, 106, 1.6, LOG, z=8)
    from 剖面二 import stair; from 镇 import STEPS; stair(S, *STEPS[1], 41)
    lip = (S.I >= 0) & (Y < G - .2); S.lift = np.where(lip, .3, np.where(base, .45 - 1.5 * sm(.06, .60, f) + .5 * sm(.8, 1, f), slift)); S.light(gain=.86, amb=-.05, T=22); im = S.paint(None); im[~base & (X < 2324 + 26 * bnoise(X, Y, 37, 9, 801) + 8 * bnoise(X, Y, 9, 4, 802)) & (D > 0)] = 0; al = im[..., 3] > 0; low = (D > 5) & base; core = al.copy(); [core.__iand__(np.roll(al, k, ax)) for k in (1, -1) for ax in (0, 1)]; im[low & ~core] = 0; bsave(im, x0, y0, '坡')
def feet():                                             # 脚边：盖住触手尖的瓦茬、土块。草另外单独出图，要会动
    x0, y0 = 1440, -270; S = Relief(x0, y0, 1660, 950, base=400); r = np.random.default_rng(71); n = 0; tot = 0; x = 2526.
    while x < 3096:
        c = calm(x); w = r.uniform(4, 14) * (.6 if c > .5 else 1)
        if not 2806 < x + w / 2 < 2826:
            n += 1; tot += w; k = max(1, int(w / 4.2))
            for j in range(k):
                xx = x + (j + .5) * w / k + r.uniform(-.8, .8); g = sf(xx); up = r.uniform(2, 4.4) * (1 - .4 * abs(j - (k - 1) / 2) / max(1, k / 2)); kind = r.uniform(); V = S.view(xx - 9, g - 9, xx + 9, g + 6); dg = ang(xx) if x > 2592 else 0
                if xx > 2590 and xx < 3066 and kind < .72 and c < .5: flat(V, xx, g + 1 - up * .5, r.uniform(5, 9), up + 1, dg + r.normal() * 13, yr(r.integers(0, 9), r, .0), 5 + j, .2, int(xx * 5))
                else: V.dome(xx, g + 1, r.uniform(2.6, 4.6), up, 2.6, SOIL[0].new(L=.61 + .03 * r.normal()), z=5, seed=int(xx * 3), rough=.3)
        x += w + r.choice([11, 17, 26, 39], p=[.3, .3, .25, .15]) * r.uniform(.8, 1.2)
    # 台阶的三个内角：一点土
    (xa, ya), (xb, yb) = STAIR[-2:]
    for i in (3, 8, 14): sx = xa + (xb - xa) * i / 26; sy = round(ya + (yb - ya) * (i + .5) / 26); V = S.view(sx - 1, sy - 9, sx + 9, sy + 1); V.dome(sx + 2, sy, 3.6, 2.4, 1.4, Mat(.60, .036, 52, 0), z=4, seed=i, rough=.3); V.grass(sx + 2, sy, 6, 5, DRYG, i, z=6)
    below = S.Y > surf(S.X) + 2; S.I[below & (S.X > 2520)] = -1; S.Z[S.I < 0] = EMPTY; S.light(gain=.9, amb=0, T=8); im = S.paint(None); Image.fromarray(im).save(BG / 'feet.png'); bsave(im, x0, y0, '脚边'); print('脚边', n, '簇，占', round(tot / 570, 2))
def line_front(X): return surf(2790 + (np.asarray(X, float) - 2790) / 1.35)      # 这条线以上会挡住章鱼
FD = Mat(.268, .036, 8, .15, (17, 9)); FD2 = Mat(.300, .042, 16, .15, (13, 8)); FD3 = Mat(.245, .030, 358, .15, (13, 8))
def front():
    x0, y0 = 2480, 60; S = Relief(x0, y0, 1160, 460, base=400); X, Y = S.X, S.Y; r = np.random.default_rng(81); F = line_front(X); fl = lambda x: float(line_front(np.array(float(x))))
    def mound(cx, w, up, seed, z=2):                    # 一堆：顶不超过不挡人的线
        d = np.abs(X - cx) / w; top = F + 15 - up + 44 * d ** 1.4 + 2.4 * wave(X, 17, seed) + 1.4 * wave(X, 6, seed + 1); m = (Y > top) & (Y < F + 175); S.put(z + 1.6 * wn(X, Y, 13, 8, seed + 2), m, FD, over=True); q = np.random.default_rng(seed)
        for _ in range(int(w * 1.15)):
            x = cx + q.normal() * w * .8; y = float(np.interp(x, X[0], top[0])) + abs(q.normal()) * q.choice([5, 40], p=[.8, .2]) + 2; flat(S.view(x - 14, y - 14, x + 14, y + 14), x, y, q.uniform(9, 21), q.uniform(3.4, 6), 25 + q.normal() * 20, (FD, FD2, FD3)[q.integers(0, 3)], z + 4 + q.uniform(0, 2), q.uniform(-.3, .3), int(x))
        return lambda x: float(np.interp(x, X[0], top[0]))
    def twig(x, y, ln, dg, w, seed, dep=0):             # 枯枝：一折一折的，越往外越细
        q = np.random.default_rng(seed)
        for i in range(4):
            a = math.radians(dg); x2, y2 = x + math.cos(a) * ln, y - math.sin(a) * ln; S.rod(x, y, x2, y2, w, FD3, z=12, w1=w * .74, grain=False)
            if dep < 2 and i > 0: twig(x2, y2, ln * .62, dg + q.choice([-1, 1]) * q.uniform(28, 52), w * .62, seed * 3 + i, dep + 1)
            x, y = x2, y2; w *= .74; dg += q.uniform(-24, 24); ln *= .86
            if w < .9: break
    # A 坡顶右下：碎瓦堆，插着一根枯枝
    t = mound(2690, 24, -37, 90); arch(S, 2680, t(2680) + 4, 13, 4.6, 12, FD2, 10, 0, 1); shard(S, 2712, t(2712) + 3, 19, 22, 30, FD2, 10, 0, 2); twig(2664, t(2664) + 8, 13, 112, 3.6, 7)
    # B 破缸口：一只大缸只剩上半圈，横在镜头边
    q_ = 2966; jar(S, q_, fl(q_) + 66, [(0, 17), (5, 17), (7, 12), (13, 12), (19, 21), (30, 28), (44, 27), (62, 16)], FD2.new(L=.315), -34, 9, lambda u, v: v < np.interp(u, [-18, -12, -7, -2, 3, 8, 18], [-2, -1, 5, 8, 4, -1, -2]) + .8 * wave(u, 3.4, 101), FD3.new(L=.195), 3, .5, 5); t = mound(q_ + 10, 30, -92, 100, 26); S.grass(q_ - 26, t(q_ - 26) + 5, 17, 8, FD3, 102, z=40, lean=-.3); shard(S, q_ + 40, t(q_ + 36) + 1, 13, 14, 34, FD2, 34, 0, 103)
    # C 坡脚：立着的屋脊瓦和一截陶管
    t = mound(3146, 32, -12, 110); shard(S, 3126, t(3126) + 2, 24, 22, -18, FD2, 11, 0, 111); arch(S, 3140, t(3140) + 8, 11, 4.4, -14, FD, 14, 0, 112); pipe(S, 3148, t(3148) + 20, 3180, t(3170) + 4, 15, FD2, 13, 115)      # 往左让开，别挡下坑的台阶
    # D 坑沿：高草和一根枯枝
    t = mound(3392, 32, -4, 120); [S.grass(x, t(x) + 5, h, 9, FD3 if x % 2 else FD2, x, z=12, lean=l) for x, h, l in ((3368, 22, -.2), (3379, 30, .1), (3390, 25, .3), (3403, 18, .2), (3417, 23, .4))]; twig(3432, t(3432) + 8, 16, 118, 4.2, 13)
    full = S.I >= 0; rimm = full & ~(np.roll(full, 2, 0) & np.roll(full, 1, 1)); S.lift = np.where(rimm, 1.5, 0); S.light(gain=.42, amb=-.1, T=12); bsave(S.paint(None), x0, y0, '最前')
if __name__ == '__main__': [dict(坡=slope, 脚边=feet, 最前=front)[k]() for k in sys.argv[1:]]
