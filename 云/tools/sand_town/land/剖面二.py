"""坡底下切开的地：一层一层的土，里面埋着老街、灰坑、塌掉的地窖、树根、骨头。东西成窝，别处安静；越深越暗。"""
from 标杆 import *
from 标杆光 import calm
SOILS = [Mat(.545, .066, 42, .15, (31, 9)), Mat(.575, .056, 48, .15, (37, 7)), Mat(.515, .068, 36, .15, (43, 11)), Mat(.475, .058, 31, .15, (51, 13)), Mat(.575, .038, 58, .3, (17, 5)), Mat(.440, .052, 32, .15, (47, 13)), Mat(.412, .046, 30, .15, (47, 13))]
BONE = Mat(.74, .030, 76, 0); HOLLOW = Mat(.315, .036, 22, .2, (13, 7)); STONE_ = ROCKG.new(L=.54); CHAR = Mat(.33, .02, 25, 0)
def lines(X):
    e = .55 * dip(X); q = sm(2850, 3085, X); L = [186 + e, 209 + e, 254 + .8 * e + 4 * wave(X, 61, 531), 322 + e + 2.5 * wave(X, 27, 533) + 1.2 * wave(X, 7, 534), 335 + e + 5 * wave(X, 43, 532) + 2 * wave(X, 11, 535), 404 + 1.2 * e + 3 * wave(X, 53, 536)]; return [l + a * q for l, a in zip(L, (168, 170, 152, 118, 118, 92))]      # 往土坑那头，几层土一起往下斜
def strata(S, m, L, D, seed=550):                        # 几层土，返回明暗
    X, Y = S.X, S.Y; k = sum((Y > l).astype(int) for l in L); lift = np.zeros(X.shape)
    for i, M in enumerate(SOILS): q = m & (k == i); S.put(6 + (2.4 if i == 4 else 0) + .5 * wn(X, Y, 61, 17, 543), q, M, over=True); lift += np.where(q, calm(X, Y - (L[i - 1] if i else L[0] - 60), seed + i, 110, 13) * (.8 if i != 4 else .3), 0)
    for i, l in enumerate(L):
        if i != 3: d = Y - l; lift += np.where(m & (d > 0) & (d < 1.6 + wave(X, 31, seed + 20 + i)) & (wave(X, 57, seed + 30 + i) > -.45), -1.0, 0) + np.where(m & (d > -2) & (d <= 0) & (wave(X, 43, seed + 40 + i) > .1), .8, 0)
    return k, lift + np.where(m, -.25 - .9 * sm(30, 260, D) + .8 * (D < 7), 0)
def ashpit(S, m, x0, y, w, h=9):                         # 灰坑：中间厚两头尖，底下压一道炭
    X, Y = S.X, S.Y; y = y - .0022 * (X - x0) ** 2 * h / 9; th = h * np.clip(1 - ((X - x0) / w) ** 2, 0, 1) + 1.1 * wave(X, 9, 560) - .5; q = m & (np.abs(X - x0) < w) & (np.abs(Y - y - 1) < th / 2); S.stain(q, Mat(.545, .022, 52, .3, (11, 3)), 0); S.stain(q & (Y > y + th / 2 - 1), CHAR, 0); S.stain(q & (th > 4) & (np.abs(Y - y + 1.4 - .6 * wave(X, 9, 561)) < .6), Mat(.62, .022, 60, 0), 0)
def paving(S, f, xa, xb, seed):                          # 埋在下面的老街：踩实的黑土上铺石板，大大小小挤在一起，有陷下去的、有翘起来的
    r = np.random.default_rng(seed); X, Y = S.X, S.Y; g = f(X); bed = (X > xa - 5) & (X < xb + 4) & (S.I >= 0); S.stain(bed & (Y > g - 1) & (Y < g + 5.5 + 1.5 * wave(X, 17, seed)), Mat(.42, .040, 34, .2, (13, 4)), 0); S.stain(bed & (Y > g + 1) & (Y < g + 2.2) & (wave(X, 11, seed + 1) > 0), CHAR, 0); x = xa
    while x < xb:
        w = r.choice([4, 7, 11, 14]) + r.uniform(0, 2); y = float(f(np.array(x))) + r.choice([0, 0, .8, 1.6]); h = r.uniform(4, 5.6); S.slab(x, y - h, x + w - .3, y + .8, 2, Mat(.62 + .03 * r.normal(), .044, 54 + 8 * r.normal(), .25, (7, 3)), z=7.5, k=.3, seed=int(x), rough=.45); x += w
def footing(S, x, y, n, seed):                           # 老房子剩下的一截墙：外皮抹过泥，断口露砖，屋顶的瓦塌在墙根，地面一道烧过的黑线
    r = np.random.default_rng(seed); X, Y = S.X, S.Y; w = n * 8.; top = y - np.interp(X, [x, x + .12 * w, x + .3 * w, x + .5 * w, x + .62 * w, x + .8 * w, x + w], [26, 30, 29, 20, 19, 9, 4]) + 1.1 * wave(X, 5, seed); W = (X > x + .5 * wave(Y, 9, seed)) & (X < x + w) & (Y > top) & (Y < y); S.put(9, W, Mat(.565, .060, 44, .2, (9, 5)), over=True)
    skin = W & (X < x + .52 * w + 3 * wave(Y, 9, seed + 1) + 2 * wave(Y, 4, seed + 2)); S.put(10.4, skin, Mat(.628, .048, 56, .25, (13, 7)), 0, over=True); S.stain(skin & (Y > y - 7 + 1.5 * wave(X, 7, seed + 7)), Mat(.52, .056, 40, .2, (7, 4)), 0); ck = np.abs(X - x - .24 * w - .16 * (Y - y) - 1.4 * wave(Y, 7, seed + 8)) < .6; S.stain(skin & ck & (Y < y - 8), None, -1.2)
    for j in range(7):
        for i in range(n + 2):
            a = x + .40 * w + i * 7.4 + (j % 2) * 3.4 - 6; b = y - 4.4 * j
            if a + 3 < x + w and b - 4.4 > float(np.interp(a + 3.5, X[0], top[0])) - 1.4 and not skin[int(np.clip(b - 2 - Y[0, 0], 0, S.h - 1)), int(np.clip(a + 3 - X[0, 0], 0, S.w - 1))]: S.slab(a, b - 4.2, a + 6.8 + r.uniform(-.8, .4), b - .3, 1.4, Mat(.575 + .022 * r.normal(), .066, 40, .25, (4, 3)), z=9.2, k=r.uniform(-.4, .5), seed=seed + 9 * j + i, rough=.35)
    tp = np.clip((x + w + 50 - X) / 30, 0, 1); fl = (X > x - 2) & (tp > 0) & (S.I >= 0); S.stain(fl & (np.abs(Y - y - .8 - 1.2 * wave(X, 23, seed + 5)) < 1.2 * tp) & (wave(X, 7, seed + 9) > -.75 + .9 * (1 - tp)), Mat(.40, .034, 28, 0), 0); S.stain(fl & (Y > y + 1.6) & (Y < y + 1.6 + (3.4 + wave(X, 13, seed + 6)) * tp), Mat(.47, .070, 32, .2, (11, 4)), 0)
    for i in range(15): a = x + w * .62 + abs(r.normal()) * 17; b = y - 1.5 - max(0, 9 - .42 * (a - x - w * .6)) * r.uniform(0, 1); slab_ = rotp(X, Y, a, b, r.normal() * 22 + 14); S.put(10 + .25 * i, (np.abs(slab_[0]) < r.uniform(3, 5.4)) & (np.abs(slab_[1]) < 1.25), Mat(*[(.60, .072, 38), (.54, .062, 30), (.64, .054, 54)][i % 3], .2, (4, 3)), r.uniform(-.3, .7), over=True)
def rockband(S, m, k, L, xs):                            # 石灰岩那一层：裂成大块
    X, Y = S.X, S.Y; q = m & (k == 4); [S.dig(q & (np.abs(X - x - 2.4 * wave(Y, 7, int(x) % 97)) < .8), 2.4, None, -.9) for x in xs]; S.stain(q & (Y - L[3] < 1.6), None, .9)
def cellar(S, m, cx, cy, w, lift):                       # 塌掉的小地窖：顶拱还在，里面歪着两只罐、一根断梁
    X, Y = S.X, S.Y; d = cy - .72 * w * np.sqrt(np.clip(1 - ((X - cx) / w) ** 2, 0, 1)); room = m & (np.abs(X - cx) < w) & (Y > d) & (Y < cy + 9 + 1.5 * wave(X, 7, 571)); S.dig(room, 13, HOLLOW, -.2); rim = m & ~room & (np.abs(X - cx) < w + 4) & (Y > d - 4.4) & (Y < cy - 1); S.put(9, rim, Mat(.575, .066, 38, .3, (4, 3)), over=True); an = np.arctan2(cy - Y, (X - cx) * .72); S.dig(rim & (np.mod(an * 6.2, 1) < .15), 1.6, None, -.3)
    jar(S, cx - 12, cy - 8, [(0, 3.4), (2, 3.4), (3.4, 3), (7, 7), (12, 7.6), (17, 5)], Mat(.56, .050, 74, .3, (5, 4)), -8, -1, None, None, 1, .5, 1.8); jar(S, cx + 16, cy + 5, [(0, 3), (2, 3), (3, 2.6), (6, 5.6), (10, 6), (14, 4)], Mat(.53, .068, 36, .3, (5, 4)), 74, -1, None, None, 2, .5, 1.6); S.rod(cx - 23, cy + 8, cx + 6, cy - 11, 2.6, LOG, z=0, seed=5); lift += np.where(room & (X > cx - 4 + .5 * (Y - cy)) & (Y > cy - 2), .9, 0)
def rootdown(S, x, y, ln, a, w=2.4):
    for i in range(int(ln / 6)):
        a2 = a + .5 * float(wave(np.array(i * 5. + x), 7, 580)); nx, ny = x + 6 * math.cos(a2), y + 6 * math.sin(a2); M = Mat(.44, .040, 44, 0); S.rod(x, y, nx, ny, w, M, z=7, w1=w * .86, grain=False)
        if i % 2 == 0: S.rod(nx, ny, nx + (5 if i % 4 else -5), ny + 5, w * .55, M, z=6.6, w1=.6, grain=False)
        x, y, w = nx, ny, w * .86
def bones(S, x, y):                                     # 一副小兽的骨头，侧着蜷在土里：头、弯着的脊、肋、一条后腿
    P = [(x + 9 * i, y - 7 * math.sin(i * .72 + .3)) for i in range(5)]; [S.rod(*p, *q, 2.4, BONE, z=8, grain=False) for p, q in zip(P, P[1:])]
    for i in range(6): u = .7 + i * .42; a, b = x + 9 * u, y - 7 * math.sin(u * .72 + .3); S.rod(a, b, a - 2, b + 6, 1.3, BONE, z=8, grain=False); S.rod(a - 2, b + 6, a - .4, b + 10 - abs(i - 2.5), 1.1, BONE, z=8, grain=False)
    S.dome(x - 5, y + 1, 5.4, 3.8, 3, BONE, z=8, rough=.1); S.dome(x - 11, y + 3, 3.6, 2, 2, BONE, z=8); S.put(4, np.hypot(S.X - x + 6, S.Y - y - .5) < 1.2, HOLLOW, over=True); S.rod(*P[-1], x + 41, y + 9, 2, BONE, z=8, grain=False); S.rod(x + 41, y + 9, x + 34, y + 13, 1.7, BONE, z=8, grain=False)
def holes(S, pts): [S.put(3, np.hypot((S.X - x) / 1.7, S.Y - y) < 1.05, Mat(.31, .035, 24, 0), over=True) for x, y in pts]
def crust(S, m, D, xa, xb):                             # 脚踩出来的一层：硬、发亮，下面一道暗缝，嵌着踩碎的瓦
    X, Y = S.X, S.Y; h = 4 + 1.6 * wave(X, 37, 590) + .8 * wave(X, 9, 591); q = m & (X > xa) & (X < xb); S.stain(q & (D < h), Mat(.60, .060, 44, .2, (19, 3)), .2); S.stain(q & (D >= h) & (D < h + 1.6 + .8 * wave(X, 13, 592)), Mat(.45, .056, 34, 0), 0); r = np.random.default_rng(593)
    for c in (2476, 2487, 2541, 2583, 2590, 2596): u, v = rotp(X, Y, c, float(np.interp(c, X[0], (Y - D)[0])) + h[0][int(c - X[0, 0])] - 1, r.normal() * 12); S.put(8, q & (np.abs(u) < r.uniform(2, 4)) & (np.abs(v) < 1.1), Mat(*YEARS[c % 10], .2, (4, 3)), .4, over=True)
def lens(S, m, pts, th, seed, n):                        # 更早倒的一车碎瓦，一薄层，顺着当时的坡躺着
    r = np.random.default_rng(seed); X, Y = S.X, S.Y; px, py = zip(*pts)
    for i in range(n):
        t = np.clip(r.beta(2, 2), 0, 1); x = px[0] + t * (px[-1] - px[0]); y = float(np.interp(x, px, py)) + r.normal() * th * math.sin(math.pi * t) * .5; sl = math.degrees(math.atan2(float(np.interp(x + 4, px, py) - np.interp(x - 4, px, py)), 8)); u, v = rotp(X, Y, x, y, sl + r.normal() * 9); L_, C, h = YEARS[int(r.integers(10))]; S.put(7.4 + .02 * i, m & (np.abs(u) < r.choice([2, 3, 5])) & (np.abs(v) < r.choice([1, 1.4])), Mat(L_ - .05, C, h, .2, (4, 3)), r.uniform(-.4, .5), over=True)
def stoneheap(S, x, y, n, sp, seed): r = np.random.default_rng(seed); [S.dome(x + r.normal() * sp, y + r.normal() * sp * .4, q * 1.35, q, q * .8, STONE_, z=7, seed=seed + i, rough=.25) for i in range(n) for q in [r.uniform(3, 4.6) if i == 0 else r.uniform(1, 2.4)]]
def stair(S, A, B, n, seed, tread=Mat(.70, .046, 60, .25, (7, 2)), body=BRICKO.new(L=.535, C=.062, amp=.25, cell=(5, 3)), deep=15):      # 贴着土砌的一道台阶：踏板往外探一点，磨圆了边，底下压着影子；后面是砌进土里的砖，越往里越零碎
    (xa, ya), (xb, yb) = A, B; X, Y = S.X, S.Y; r = np.random.default_rng(seed); d = 1 if yb > ya else -1; hh = abs(yb - ya) / n
    for i in range(n):
        x0, x1 = xa + (xb - xa) * i / n, xa + (xb - xa) * (i + 1) / n; y = round(ya + (yb - ya) * (i + .5) / n); e = x1 if d > 0 else x0; ln = deep * r.uniform(.55, 1.25); u = (e - X) * d
        for j in range(2):
            q = 0.; b0_ = y + 3 + j * hh / 2
            while q < ln + (3 if j else 0): w = r.uniform(4.5, 8); S.put(11 - .22 * q, (u >= q) & (u < q + w - .7) & (Y >= b0_) & (Y < b0_ + hh / 2 - .6) & (Y > y), body.new(L=body.L + .022 * r.normal() - .0016 * q, h=body.h + 5 * r.normal()), r.uniform(-.3, .3) - .03 * q + (.7 if d < 0 and q == 0 else 0), over=True); q += w
    for i in range(n):
        x0, x1 = xa + (xb - xa) * i / n, xa + (xb - xa) * (i + 1) / n; y = round(ya + (yb - ya) * (i + .5) / n); e = x1 if d > 0 else x0; u = (e - X) * d; w = abs(x1 - x0) + 4; worn = r.uniform() < .3; t = (u > -2.2) & (u < w + 1.5) & (Y >= y) & (Y < y + 4) & ~((u < -1) & (Y >= y + 2.4)) & ~((u < -1.2) & (Y < y + .9))
        S.stain((u > -.5) & (u < w + 1) & (Y >= y + 3) & (Y < y + 5.2) & (S.I >= 0), None, -1.6 if d > 0 else -.7); S.put(17, t, tread.new(L=tread.L + .018 * r.normal()), 0, over=True); S.stain(t & (Y < y + 1.1), None, 1.2 if not worn else .5); S.stain(t & (Y >= y + 2.6), None, -1.1)
def oldpipe(S, m, x, y, n, sl, seed, lift):              # 埋着的陶管，一节套一节；断了一节，水渗下去，土是湿的，长了苔
    X, Y = S.X, S.Y; r = np.random.default_rng(seed); M = Mat(.585, .066, 40, .25, (9, 4))
    for i in range(n):
        x0 = x + 21 * i; y0 = y + sl * 21 * i + (1.6 if i > n - 2 else 0); x1 = x0 + 21; y1 = y0 + sl * 21
        if i == n - 2: ex, ey = x0 + 9, y0 + sl * 9; S.rod(x0, y0, ex, ey, 8, M, z=8, grain=False); S.poly([(ex - 1, ey - 4), (ex + 3, ey - 2), (ex + 1, ey), (ex + 4, ey + 2), (ex - 1, ey + 4)], 9, HOLLOW, 0, over=True); wet = m & (Y > ey + 2) & (Y < ey + 6 + 26 * np.clip(1 - np.abs(X - ex - 6) / 17, 0, 1) * (1 + .7 * wave(X, 6, seed))) & (np.abs(X - ex - 6) < 17); lift += np.where(wet, -.9, 0); S.dome(ex + 7, ey + 5, 5, 2.4, 2, Mat(.52, .066, 118, .4, (3, 2)), z=8, rough=.4); S.dome(ex + 13, ey + 7, 3, 1.8, 2, Mat(.56, .070, 114, .4, (3, 2)), z=8, rough=.4); [flatten(S, ex + a, ey + b, 4, r.normal() * 40, M) for a, b in ((8, 1), (12, 4), (5, 8))]; continue
        S.rod(x0, y0, x1, y1, 8, M, z=8, grain=False); S.rod(x0 - 1, y0, x0 + 3, y0 + sl * 4, 10.4, M.new(L=.62), z=9, grain=False)
def flatten(S, x, y, w, dg, M): u, v = rotp(S.X, S.Y, x, y, dg); S.put(9, (np.abs(u) < w / 2) & (np.abs(v) < 1.3), M, .3, over=True)
def potbank(S, m, D, solid):                             # 碎瓦坡底下这一段
    X, Y = S.X, S.Y; L = lines(X); at = lambda i, x: (lambda v: v if np.ndim(v) else float(v))(np.interp(x, X[0], np.median(L[i], 0))); m = solid & (Y > np.interp(X, [2300, 2320, 2400, 2446, 2456], [221, 215, 193, 171, 140]) + 1.5 * wave(X, 19, 540)) & (X > 2300 + 6 * wave(Y, 23, 541)) & (Y < 520 + 8 * wave(X, 23, 542)); k, lift = strata(S, m, L, D); lift = lift.copy(); crust(S, m, D, 2454, 2572); lens(S, m, ((2462, 181), (2484, 173), (2506, 171), (2536, 178)), 6, 594, 46); lens(S, m, ((2632, 236), (2660, 243), (2694, 262), (2716, 278)), 6, 595, 50)
    ashpit(S, m, 2404, at(2, 2404) - 4, 40, 8); ashpit(S, m, 2532, at(1, 2532) + 26, 44); ashpit(S, m, 2664, at(2, 2664), 30, 7); paving(S, lambda x: at(1, x), 2392, 2540, 3); footing(S, 2548, at(1, 2570) + 1, 5, 90); rockband(S, m, k, L, (2478, 2506, 2551, 2571, 2618, 2660, 2688, 2741, 2790, 2836, 2861, 2902, 2934, 2985, 3022, 3041, 3078, 3112, 3131, 3163, 3208)); [S.dome(x, at(4, x) + d, a, b, 4, SOILS[4], z=7, seed=x, rough=.3) for x, d, a, b in ((2640, 9, 7, 5), (2651, 14, 3.6, 2.8))]
    cellar(S, m, 2606, 287, 27, lift); [rootdown(S, *q) for q in ((2563, 150, 46, 1.5), (2569, 150, 28, 1.2), (2512, 149, 30, 1.8))]; holes(S, ((2480, 247), (2485, 252), (2478, 257), (2700, 372), (2706, 377))); bones(S, 2700, 296); [stoneheap(S, *q) for q in ((2494, 300, 7, 9, 11), (2740, 420, 9, 12, 12), (2846, 436, 6, 9, 13), (2560, 372, 5, 8, 14))]; oldpipe(S, m, 3000, 410, 5, .04, 31, lift); return m, lift
