"""碎瓦坡标杆的光：受光面、背光面、拖在地上的影子、谷里的沙尘。太阳在左上，见 _design/设计.md。"""
from 标杆 import *
import 标杆 as B
def lut(img, amt, col, steps=6):                         # 往沙尘的颜色靠，一档一档的，没有半透明
    a = np.round(np.clip(amt, 0, 1) * steps) / steps; m = (img[..., 3] > 0) & (a > 0); f = img[..., :3].astype(float); f[m] = f[m] * (1 - a[m, None]) + np.array(col, float) * a[m, None]; img[..., :3] = np.round(f).astype(np.uint8); return img
def along(X, Y, deg): a = math.radians(deg); return X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a)
def calm(X, D, seed, big=90, thin=12):                   # 土面：大半是安静的，只有几道顺着地形走的长笔。D = 离地面线多远
    u = X + .4 * D; v = D + 3 * wave(u, 47, seed + 1); n = bnoise(u, v, big, thin, seed); q = bnoise(u, v, big * .45, thin * .5, seed + 2); return -.62 * (n > .50) - .5 * (n > .74) + .55 * (n < -.62) - .45 * ((q > .72) & (n < .3))
def inpoly(S, pts):
    c = np.zeros(S.X.shape, bool); n = len(pts)
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
        if y0 != y1: c ^= ((y0 > S.Y) != (y1 > S.Y)) & (S.X < (x1 - x0) * (S.Y - y0) / (y1 - y0) + x0)
    return c
def cast(S, xa, xb, yb, h, sl=0., k=1.1, taper=1.):      # 立着的东西拖在地上的影子：从脚底往右 k 倍高，顺着坡 sl
    L = h * k; w = (xb - xa) * taper; return inpoly(S, [(xa, yb - 1), (xb, yb - 1), (xb + L, yb + sl * L - .05 * h), (xb + L - w * .8, yb + sl * L + .10 * h + 1.5), (xa + 1, yb + 2.5)])
def pebbles(S, xs, line, seed, M, z=4, lo=1, hi=9):      # 碎石：成窝，一窝里大的带小的
    r = np.random.default_rng(seed)
    for cx, n in xs:
        for i in range(n): x = cx + r.normal() * 7; q = r.uniform(.8, 1.4) if i else r.uniform(2, 3.2); y = float(line(np.array(x))) + r.uniform(lo, hi); S.dome(x, y, q * 1.3, q, q * .9, M, z=z, seed=int(cx) + i, rough=.25)
P2 = [(2400, 330), (2640, 268), (2716, 214), (2750, 192), (2876, 189), (2900, 206), (2918, 197), (2950, 173), (2966, 171), (2986, 182), (3030, 226), (3076, 272), (3112, 306), (3160, 336), (3230, 364), (3330, 390), (3400, 402), (3430, 412)]
def p2(x): return line_at(P2, x) + 1.8 * wave(x, 41, 301) + 1.2 * wave(x, 13, 302) + .6 * wave(x, 5, 303)
DUSTC = (229, 196, 168)
def back2():
    x0, y0 = 2400, 70; S = Relief(x0, y0, 1030, 370, base=400); X, Y = S.X, S.Y; t = .40; g = p2(X); D = Y - g; m = D > 0; A = lambda M, d=0.: air(M, t + d); lift = np.zeros(X.shape)
    earth = A(Mat(.590, .066, 42, .15, (43, 13))); S.put(2 + .05 * D, m, earth, over=True); lift += np.where(m, calm(X, D, 610), 0)
    # 瓦山：左坡受光、右坡沉在影子里，山脊是一条折线
    rid = np.interp(Y, [165, 196, 222, 252, 288, 330], [2964, 2974, 2958, 2971, 2950, 2962]) + 2 * wave(Y, 7, 620); hp = m & (X > 2886) & (X < 3190) & (D < np.interp(X, [2886, 2920, 2960, 3010, 3080, 3190], [4, 74, 128, 112, 50, 6]) + 7 * wave(X, 15, 621)); S.put(4, hp, A(Mat(.56, .060, 38, .4, (11, 6))), over=True)
    B.wave = wave; shards(S, p2, 2900, 3170, 430, 331, t, (30, 88), (2.4, 5), z=5); shards(S, p2, 2896, 3120, 520, 332, t, (2, 52), (3, 7.5), z=6); out = m & ~hp & (X > 2880) & (X < 3200) & (bnoise(X, Y, 9, 6, 622) > -.25); S.put(2 + .05 * D, out, earth, over=True)
    sh = hp & (X > rid); lift += np.where(sh, -2.1 - .5 * (X > rid + 34), 0) + np.where(hp & ~sh, .7, 0) + np.where(sh & (bnoise(X, Y, 17, 7, 623) > .66), 1.4, 0)
    # 山脚的影子一直拖到谷里
    foot = inpoly(S, [(2960, 288), (3100, 292), (3200, 350), (3240, 372), (3120, 366), (2990, 330)]) & ~hp & m; lift += np.where(foot, -1.5, 0)
    # 老窑：半圆的窑身塌了右肩，烟囱还立着大半截
    top = np.interp(X, [2748, 2756, 2768, 2790, 2822, 2838, 2841, 2850, 2853, 2864, 2867, 2884], [194, 166, 151, 143, 142, 146, 155, 156, 166, 168, 180, 192]) + .9 * wave(X, 5, 320); body = (Y > top) & (Y < g + 6) & (X > 2748) & (X < 2884); u = (X - 2808) / 66; S.put(8 + 17 * np.sqrt(np.clip(1 - u * u, 0, 1)) + .05 * (Y - 150) + 1.1 * wn(X, Y, 15, 9, 322), body, A(BRICKO.new(L=.600, C=.066, amp=.25, cell=(17, 9))), over=True)
    pl = body & (bnoise(X, Y, 25, 14, 323) + .3 * bnoise(X, Y, 7, 5, 324) > .30); S.stain(pl, A(Mat(.675, .046, 58, .2, (15, 9))), .1); S.stain(body & ~pl & np.roll(np.roll(pl, 1, 0), 1, 1), None, -.8)
    r = np.random.default_rng(640)
    for i in range(34):                                   # 掉了皮的地方露出几块砖，不铺满
        x, y = r.uniform(2756, 2870), r.uniform(148, 188); j = int((Y[:, 0] - y > 0).argmax()); i0 = int(x - x0)
        if body[j, i0] and not pl[j, i0]: y = round(y / 4) * 4; S.slab(x, y, x + r.uniform(5, 7), y + 3, 1.3, A(BRICKO.new(L=.585 + .03 * r.normal(), C=.075)), z=S.Z[j, i0], k=r.uniform(-.5, .5), seed=i, rough=.2)
    for i, (x, y, w) in enumerate(((2832, 145, 8), (2841, 154, 8), (2846, 157, 6), (2851, 164, 8), (2858, 167, 6), (2864, 177, 7), (2870, 183, 6), (2762, 156, 6), (2757, 162, 5), (2890, 201, 7), (2899, 205, 6), (2881, 194, 7))): S.slab(x, y, x + w, y + 4, 3, A(BRICKO.new(L=.63 + .02 * (i % 3), C=.066)), z=15 - i * .6, seed=i, rough=.4)      # 断口的砖一块一块咬着
    q = np.hypot((X - 2812) / 13, np.minimum(Y - 171, 0) / 15); hole = (q < 1) & (np.abs(X - 2812) < 13) & (Y < g + 5); S.put(-6, hole, A(Mat(.33, .045, 24, .2, (7, 9)), -.16), 0, over=True); ring = (q >= 1) & (q < 1.32) & (np.abs(X - 2812) < 17.2) & (Y < g + 2) & (Y > 152); an = np.arctan2(171 - Y, X - 2812); S.put(27 - .5 * (np.mod(an * 4.4 + (Y > 171) * Y / 5.5, 1) < .16), ring, A(BRICKO.new(L=.645, C=.066)), over=True); lift += np.where(hole & (X > 2817 + .25 * (Y - 160)) & (Y > 166), 1.3, 0)      # 光斜着照进窑门，落在右边的门框里
    cx = 2777 - .035 * (Y - 160); w = 8.2 + .022 * (Y - 104); st = (np.abs(X - cx) < w + .4 * wave(Y, 6, 325)) & (Y > 104 + np.interp(X, [2768, 2773, 2776, 2781, 2787], [13, 3, 0, 9, 18]) + 1.2 * wave(X, 3, 326)) & (Y < 156); S.put(22 + 1.35 * np.sqrt(np.clip(w * w - (X - cx) ** 2, 0, None)), st, A(BRICKO.new(L=.615, C=.066, amp=.2)), over=True); S.stain(st & (bnoise(X, Y, 11, 13, 327) > .42), A(Mat(.68, .046, 58)), 0)
    for y in (124, 143): S.put(S.Z + 1.6, st & (np.abs(Y - y - .06 * (X - cx) ** 2 / w) < 1.5), A(Mat(.50, .02, 60)), over=True)
    # 影子：窑和烟囱往右拖，盖住半个山坳
    dk = (cast(S, 2862, 2884, 192, 44, .42, 1.15) | cast(S, 2806, 2822, 0, 1)) & m & ~hp; lift += np.where(dk, -1.7, 0); lift += np.where(m & (D < 3) & (X < 2880), .5, 0)
    # 小路：从窑门下来，绕过山脚
    PT = [(2812, 192, 5), (2822, 199, 4.6), (2846, 206, 3.6), (2866, 214, 3), (2868, 220, 2.6), (2848, 230, 2.8), (2830, 240, 2.6), (2834, 248, 2.6), (2862, 257, 2.8), (2884, 269, 2.6), (2886, 279, 2.6), (2878, 292, 2.8), (2892, 306, 3), (2936, 322, 3.2), (2996, 338, 3.6), (3080, 352, 4), (3170, 364, 4.6), (3262, 388, 5)]; wx = X + 2.2 * wave(Y, 17, 340); wy = Y + 1.6 * wave(X, 21, 341); pd = np.full(X.shape, 99.)
    for (ax, ay, aw), (bx, by, bw) in zip(PT, PT[1:]): q = np.clip(((wx - ax) * (bx - ax) + (wy - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1); pd = np.minimum(pd, np.hypot((wx - ax - q * (bx - ax)) * .55, wy - ay - q * (by - ay)) - (aw + q * (bw - aw)) * .5)
    pm = m & (pd < 0) & (D > 3); S.stain(pm, A(Mat(.650, .060, 46, .2, (17, 4))), .25); S.stain(m & (D > 3) & (pd >= 0) & (np.roll(pm, 1, 0)), None, -.8)
    for x, w_, s in ((2734, 13, 11), (2893, 8, 12)): bush(S, x, float(p2(np.array(float(x)))) + 1, w_, t - .10, s); lift += np.where(cast(S, x - 4, x + 5, float(p2(np.array(float(x)))) + 1, w_, .4) & m, -1.3, 0)
    pebbles(S, ((2742, 5), (2888, 7), (3098, 6), (3124, 4), (3216, 5)), p2, 650, A(Mat(.63, .050, 44)))
    for x, y in ((2770, 222), (2836, 252), (2905, 326), (3040, 372)): S.grass(x, y, 5, 9, A(SAGE.new(L=.55), -.05), x, z=7)
    S.rod(2964, 176, 2968, 134, 1.8, A(LOG), z=12)      # 旗子在 后二旗.py 里画，换完光再贴
    S.lift = lift; S.light(gain=.80, amb=.05, T=22); im = S.paint(None)
    hz = .62 * sm(300, 392, Y + 8 * wave(X, 53, 660) + 4 * wave(X, 17, 661)) * sm(2820, 2960, X) + .30 * sm(3010, 3130, X) * sm(210, 330, Y); im = lut(im, np.where(m | (S.I >= 0), hz, 0), DUSTC); bsave(im, x0, y0, '后二')
P1 = [(2480, 215), (2570, 176), (2650, 178), (2716, 203), (2772, 236), (2806, 260), (2830, 267), (2926, 272), (2952, 294), (2988, 330), (3030, 358), (3068, 377), (3110, 386), (3190, 391), (3290, 398), (3350, 412), (3420, 432)]
def p1(x): return line_at(P1, x) + 60 * sm(3362, 3408, x) + 1.6 * wave(x, 29, 401) + 1.0 * wave(x, 9, 402) + .5 * wave(x, 4, 403)
def beam(S, x0, y0, x1, y1, w, M, z, seed, worn=.0):     # 方木：上沿磨亮，下沿暗，有裂纹、有节疤
    r = np.random.default_rng(seed); ln = math.hypot(x1 - x0, y1 - y0); dg = math.degrees(math.atan2(y1 - y0, x1 - x0)); u, v = rotp(S.X, S.Y, x0, y0, dg); m = (u > 0) & (u < ln) & (np.abs(v) < w / 2 + .25 * wave(u, 11, seed)); S.put(z + 0 * u, m, M, 0, over=True); S.stain(m & (v < -w / 2 + 1.1), None, 1.0 + worn); S.stain(m & (v > w / 2 - 1.1), None, -1.1)
    if w > 4: S.stain(m & (np.abs(v - .6 - .5 * wave(u, 17, seed + 1)) < .5) & (wave(u, 13, seed + 2) > -.1), None, -1.0)
    return u, v, m
def lash(S, x, y, w, h, dg, z):                         # 绑绳：三圈，一头翘着
    u, v = rotp(S.X, S.Y, x, y, dg); m = (np.abs(u) < w / 2) & (np.abs(v) < h / 2); S.put(z + .6 * np.cos(u * 2.6), m, HEMP.new(L=.66), .4 * np.sign(np.cos(u * 2.6)), over=True)
def back1(chute=True, out=None, bin=True):                         # chute=False 不画滑槽；out 给个字典，就把滑槽占的格子放进去（滑槽.py 用）
    x0, y0 = 2480, 50; S = Relief(x0, y0, 940, 390, base=400); X, Y = S.X, S.Y; t = .05; g = p1(X); D = Y - g; m = D > 0; A = lambda M, d=0.: air(M, t + d); lift = np.zeros(X.shape); f1 = lambda x: float(p1(np.array(float(x)))); r = np.random.default_rng(421)
    S.put(2 + .04 * D, m, A(Mat(.525, .074, 38, .15, (41, 11))), over=True); lift += np.where(m, calm(X, D, 710, 80, 11), 0); S.stain(m & (D < 2.2 + wave(X, 9, 412)), A(Mat(.64, .062, 46, .2, (9, 3))), .6)
    fall = sm(2930, 2966, X) * (1 - sm(3050, 3110, X)); lift += np.where(m, -1.25 * fall * sm(2, 8, D) - .7 * sm(20, 90, D), 0)      # 朝右下落的那一面背光
    ed = m & (np.abs(D - 15 - 4 * wave(X, 47, 711)) < 1) & (X > 2812 + 5 * wave(Y, 7, 714)) & (X < 2934); S.stain(ed, None, -.8); lift += np.where(m & (D > 15 + 4 * wave(X, 47, 711)) & (X > 2790 + .9 * D + 6 * wave(Y, 17, 712)) & (X < 2962 - .5 * D + 6 * wave(Y, 13, 713)), -.55, 0)
    shards(S, p1, 2600, 2812, 210, 415, t, (1, 24), (2.6, 7), z=5); shards(S, p1, 2950, 3076, 190, 416, t, (1, 30), (2.6, 7.5), z=5)
    W = lambda k=0, d=0.: A(LOG.new(L=.535 + .025 * k, C=.044, h=54 + 3 * k, amp=.25, cell=(13, 3)), d)
    # 倒瓦的滑槽：三节搭接，接头绑绳；腿一高一低，有一条折了垫着石头
    was = S.I.copy(), S.Z.copy(), S.K.copy(), [*S.M], lift.copy()
    # 槽头的木斗：窑里烧坏的倒进来，顺着槽滑到坡上。脚站在窑顶，前面挡着那根吊筐的柱子
    if bin:
        beam(S, 2571, 92, 2567, 156, 3.4, W(-1), 4, 61); beam(S, 2597, 108, 2599, 156, 3.2, W(-2), 3, 62); beam(S, 2568, 134, 2598, 121, 2.2, W(-2), 4, 63)
        c = [A(Mat(*q[:3], .2, (4, 3))) for q in YEARS[:8]]; dark = A(Mat(.29, .045, 34))      # 斗里：一只口朝左的破罐、半只碗、几片弧着的碎片
        S.poly([(2600, 86), (2602, 78), (2606, 75), (2609, 77), (2612, 86)], 5, c[1], -.2, over=True); S.poly([(2566, 86), (2563, 80), (2566, 78.5), (2571, 81), (2573, 86)], 5, c[6], .1, over=True)
        S.dome(2582, 78, 9.5, 7.5, 7, c[4], z=6, seed=71); e = np.hypot((X - 2574) / 3.1, (Y - 77) / 5.2); S.put(14, e < 1, c[4], .9, over=True); S.put(14, e < .62, dark, 0, over=True); S.stain((np.abs(X - 2585 - .4 * (Y - 74)) < 1.1) & (Y > 70) & (Y < 78), c[2], .4)
        q = np.hypot((X - 2596) / 7.5, (Y - 75) / 9.5); S.put(9 - .3 * np.abs(X - 2596), (q < 1) & (Y > 75.5 + 1.4 * np.abs(wave(X, 5, 72))), c[0], .1, over=True); S.put(9, (q < 1) & (Y > 75) & (Y < 77.2) & (X < 2600), c[0], .9, over=True)
        hop = S.poly([(2563, 84), (2612, 84), (2609, 118), (2589, 118)], 9, W(0), 0, over=True)
        for y in (91.5, 99.5, 107.5): S.stain(hop & (np.abs(Y - y - .5 * wave(X, 15, int(y))) < .6), None, -2.4); S.stain(hop & (np.abs(Y - y - 1.2 - .5 * wave(X, 15, int(y))) < .6), None, .9)
        S.stain(hop & (Y > 99.5) & (Y < 107), None, -.6); S.stain(hop & (Y > 84) & (Y < 91), None, .25)
        beam(S, 2571, 84, 2592, 118, 3, W(1), 11, 64); beam(S, 2602, 84, 2602, 118, 3, W(1), 11, 65); beam(S, 2560, 84.5, 2615, 83.5, 4, W(2), 13, 66, .5)
    for i, (x, y) in enumerate(((2636, 127), (2676, 148), (2716, 168), (2752, 188))): b = f1(x) + 4; beam(S, x, y, x - 6, b, 3.2, W(-1), 4, x); beam(S, x + 4, y + 2, x + 11, b + 2, 2.6, W(-2), 3, x + 1); S.dome(x - 6, b, 4, 2.4, 2, A(STONE), z=5, seed=x, rough=.3); lift += np.where(cast(S, x - 7, x - 4, b, 20, .55) & m, -1.2, 0)
    beam(S, 2635, 156, 2676, 178, 2.4, W(-2), 5, 3); beam(S, 2678, 181, 2714, 177, 2.4, W(-2), 5, 4)
    for x in (2614, 2622, 2629, 2634, 2659, 2664, 2697, 2701, 2725, 2731): y = 107.5 + (x - 2604) * .497; S.poly([(x - 5, y), (x - 3, y - r.uniform(3, 6)), (x + 4, y - r.uniform(1, 4)), (x + 6, y + 3)], 8, A(Mat(*YEARS[x % 10], .2, (4, 3))), .5)
    for a, b, c, d, k in ((2604, 110, 2662, 139, 0), (2656, 136, 2714, 165, 1), (2708, 162, 2763, 189, 0)): beam(S, a, b + 3, c, d + 3, 9.5, W(k), 10, a, .3); beam(S, a, b - 1.4, c, d - 1.4, 2.6, W(k + 2), 13, a + 1, .8)
    for x, y in ((2659, 139), (2711, 165)): lash(S, x, y, 5, 13, 26, 15)
    for x, y in ((2640, 131), (2680, 151), (2737, 179)): beam(S, x + 2.4, y - 6, x - 2.4, y + 6, 3, W(-1), 14, x)
    u, v = rotp(X, Y, 2758, 187, 26); br = (u > 1.5 * wave(v, 1.7, 420) + 1.4) & (np.abs(v) < 9) & (u < 9) & (S.I >= 0) & (Y < g); S.I[br] = -1; S.Z[br] = EMPTY
    beam(S, 2783, 215, 2806, 264, 8, W(0), 9, 8, .3); beam(S, 2789, 213, 2812, 261, 2.6, W(2), 12, 9, .6); beam(S, 2768, 257, 2801, 249, 3, W(1), 12, 10)
    slid = S.I.copy(), S.Z.copy(); mine = (S.I != was[0]) | (S.Z != was[1])
    if not chute: S.I[:], S.Z[:], S.K[:] = was[:3]; S.M[:] = was[3]; lift = was[4]
    # 横躺的大缸：口沿有厚度，破口一圈亮茬，釉往下淌；缸里照进一块光，积了土、长了草
    M = A(Mat(.655, .050, 64, .25, (13, 9))); GL = A(Mat(.485, .046, 122, .3, (7, 7))); pr = [(0, 21), (5, 21), (7, 17.6), (12, 18), (24, 29), (42, 35), (58, 34), (70, 30), (79, 23), (85, 15), (88, 7)]; bite = lambda u, v: u < np.interp(v, [25, 28, 34, 39, 46, 52, 58, 64, 66], [-40, -25, -18, -7, -10, -5, -17, -23, -40]) + 1.2 * wave(v, 3.4, 430); inn = A(Mat(.40, .048, 30, .2, (9, 7)))
    v_, u, v, ok = jar(S, 2924, 266, pr, M, 100, 5, bite, inn, 1, .95, 5); ch = ~ok & (np.abs(u) < np.interp(v, [p[0] for p in pr], [p[1] for p in pr])) & (v > 0) & (v < 88); i0, j0 = v_.x0 - x0, v_.y0 - y0; lv = lift[j0:j0 + v_.h, i0:i0 + v_.w]
    edge = ok & (np.roll(ch, 1, 0) | np.roll(ch, -1, 1)); v_.put(v_.Z + 1.5, edge, A(Mat(.76, .046, 66)), .6, over=True); lv += np.where(ch & (u > -14 + .25 * (v - 30)) & (v < 58), 1.7, 0) + np.where(ch & (u < -14), -.9, 0)
    dr = 27 + 5 * wave(u, 9, 431) + 5 * np.clip(wave(u, 3.6, 432), 0, 1) * (u < 10); v_.stain(ok & (v < dr), GL, 0); v_.stain(ok & (np.abs(v - dr + 1) < .9), GL, .9); v_.stain(ok & (v < dr) & (np.abs(u + 9 - .1 * v) < 1.6), None, 1.5); v_.stain(ok & (np.abs(u + 17) < 1.4) & (v > 60) & (v < 76), None, .9)
    v_.put(v_.Z + .9, ok & (np.abs(v - 62 - .5 * wave(u, 13, 433)) < 1.5) & (u > -30), A(Mat(.62, .055, 56)), .2, over=True); v_.stain(ok & (np.abs(u - 7 + .22 * (v - 40) - 1.8 * wave(v, 7, 434)) < .6) & (v > 38) & (v < 74), None, -1.6); v_.stain(ok & (u > 14 + 3 * wave(v, 13, 435)), A(Mat(.56, .060, 46, .2, (11, 5))), -.2)
    hm = np.clip(1 - ((X - 2880) / 62) ** 2, 0, 1); bank = (Y > g + 1 - 5 * hm + 1.4 * wave(X, 8, 436)) & (Y < g + 14) & (hm > 0); S.put(12 + .5 * D, bank, A(Mat(.555, .072, 40, .15, (23, 7))), .2, over=True)
    lift += np.where(cast(S, 2900, 2930, f1(2912) + 2, 34, .75, 1.1) & m & (D > 1), -1.35, 0)
    for x, h in ((2832, 11), (2838, 8), (2866, 6), (2934, 12), (2941, 8)): S.grass(x, f1(x) + 2, h, 8, A(DRYG if x % 2 else GR), x, z=18)
    pebbles(S, ((2850, 5), (2946, 6), (3120, 7), (3204, 4)), p1, 720, A(Mat(.60, .044, 46)), 8)
    # 烧塌的一窑罐子：软下来粘成一坨，口沿还认得出，釉淌下来凝住
    for i, (x, y, rx, ry, L, C, h) in enumerate(((3012, 338, 14, 17, .52, .064, 32), (3031, 345, 13, 15, .60, .058, 48), (3022, 325, 11, 11, .47, .040, 18), (3047, 360, 12, 12, .555, .044, 112), (3002, 351, 11, 11, .46, .052, 26), (3037, 331, 8, 9, .64, .060, 56))):
        lean = (-.12, .10, .30, .05, -.25, .2)[i]; S.dome(x, y, rx, ry, rx * .95, A(Mat(L, C, h, .3, (9, 6))), z=6 + .8 * i, seed=440 + i, rough=.12, sq=2.4); ny = y - ry * .92; uu, vv = rotp(X, Y, x + lean * 6, ny, math.degrees(math.atan(lean)) * 1.4); S.put(16 + .8 * i + rx * .3, (np.abs(uu) < rx * .60) & (np.abs(vv) < 1.7), A(Mat(L + .06, C, h)), .6, over=True); S.put(12 + .8 * i + rx * .3, (np.abs(uu) < rx * .50) & (vv > 1.7) & (vv < 4), A(Mat(L - .07, C, h)), -.5, over=True)
    for x, y, l in ((3016, 344, 10), (3033, 350, 8), (3024, 333, 7), (3040, 337, 6), (3007, 352, 5)): S.rod(x, y, x + .8, y + l, 2.4, A(Mat(.62, .056, 118)), z=21, w1=1.6, k=.5, grain=False); S.dome(x + .8, y + l, 1.7, 1.7, 1.6, A(Mat(.62, .056, 118)), z=21)
    lift += np.where(cast(S, 3030, 3058, f1(3046) + 6, 30, .30, 1.1) & m, -1.2, 0)
    # 坑沿上的三脚架：三根杉木、顶上绑一把绳、挂着滑轮
    for a, b, w_, k in ((3160, 3153, 3.6, -2), (3124, 3150, 4.6, 0), (3184, 3155, 4.4, 1)): S.rod(a, f1(a) + 3, b, 296, w_, W(k), z=6 if k < 0 else 10, w1=3, seed=a, wob=.5); S.dome(a, f1(a) + 3, 5, 2.4, 2, A(STONE), z=8, seed=a, rough=.3); lift += np.where(cast(S, a - 2, a + 2, f1(a) + 3, 62, .06, 1.05) & m & (X > a + 3), -1.2, 0)
    lash(S, 3152.5, 304, 11, 5, 3, 16); lash(S, 3152, 308.5, 9, 3.4, -5, 17); S.rod(3158, 302, 3163, 299, 1.4, A(HEMP), z=17, grain=False); S.dome(3152, 314, 4, 4.4, 3, W(1), z=17); S.put(21, np.hypot(X - 3152, Y - 314) < 1.1, A(Mat(.36, .03, 40)), -.5, over=True)
    # 刚挖上来的泥：一大坨还湿着，铲痕是新的，上面插着铁锹；旁边两块切好的泥砖和一块盖泥的湿布
    cl = A(Mat(.545, .082, 40, .2, (17, 9))); cx = 3300; g0 = f1(cx); hh = np.interp(X, [3262, 3270, 3282, 3291, 3303, 3314, 3322, 3334, 3344], [0, 9, 17, 28, 31, 24, 19, 8, 0]) + .9 * wave(X, 7, 730); cm = (Y > g0 + 3 - hh) & (Y < g + 5) & (hh > 0) & (X > 3262) & (X < 3344); uu = (X - cx) / 44; S.put(9 + 16 * np.sqrt(np.clip(1 - uu * uu, 0, 1)) + 1.2 * wn(X, Y, 17, 11, 731), cm, cl, over=True)
    for i, (x, y, w, dg) in enumerate(((3288, 384, 13, -62), (3298, 379, 12, -70), (3279, 392, 11, -52), (3307, 386, 12, -78), (3292, 397, 12, -60))): u, v = rotp(X, Y, x, y, dg); q = cm & (np.abs(u) < w / 2) & (np.abs(v) < 3.6 - .12 * np.abs(u)); S.stain(q, None, .7 if x < 3304 else -.2); S.stain(cm & (np.abs(u) < w / 2) & (v > 3.4) & (v < 4.8), None, -1.1)
    lift += np.where(cm & (X > 3304 + .35 * (Y - 380) + 2 * wave(Y, 9, 732)), -1.5, 0) + np.where(cast(S, 3322, 3343, g0 + 4, 26, .06) & m & ~cm, -1.3, 0)
    S.rod(3301, 384, 3311, 335, 2.6, W(2), z=30, grain=False); S.rod(3307, 334, 3315, 336, 2.4, W(1), z=31, grain=False)
    for i, (x, y) in enumerate(((3246, 0), (3234, 0), (3240, -6))): S.slab(x, g0 + y - 4, x + 11, g0 + y + 1.6, 3, A(Mat(.56 + .02 * i, .076, 42, .2, (5, 3))), z=12 + i, seed=i + 740, rough=.4)
    ct = (Y > g0 + 2 - hh - .8) & (X > 3312) & (X < 3336) & (Y < g0 + 6 - .55 * hh + 1.6 * wave(X, 6, 733)); S.put(27 + 1.5 * wave(X - .3 * Y, 5, 734), ct, A(Mat(.66, .026, 80, .2, (5, 9))), over=True)
    for x, s_ in ((3216, 9), (3224, 12), (3352, 8), (3104, 8), (3098, 11), (2964, 9), (2700, 8), (3170, 6)): S.grass(x, f1(x) + 1, s_, 7, A(GR if x % 4 else DRYG), x, z=9)
    if out is not None: out['滑槽'] = mine & (S.I == slid[0]) & (S.Z == slid[1])
    S.lift = lift; S.light(gain=.88, amb=.0, T=24); im = S.paint(None); bsave(lut(im, np.where(m, .42 * sm(3080, 3130, X) * sm(6, 26, D) , 0), DUSTC), x0, y0, '后一')
STONE = Mat(.60, .032, 50, .3, (6, 5))
if __name__ == '__main__': [dict(后二=back2, 后一=back1)[k]() for k in sys.argv[1:]]
