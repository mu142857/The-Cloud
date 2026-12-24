"""lower：大槐树、竹架、搭板、通上街的梯子、缸婆家旧片补的矮墙、通铺露出的一角。upper：吊水架。front：街近处的草和罐口。
架和树.py 树 | 下 | 上 | 前"""
from 浮雕 import *
T_ = PREV / '_层'; T_.mkdir(parents=True, exist_ok=True)
BARK = Mat(.520, .036, 48, .3, (5, 17)); LEAF = Mat(.590, .054, 112, .3, (7, 6)); BR = path('树枝左', '树枝右')
def tree():                                             # 槐树：一根粗干，两杈往上，一杈平着伸出去（能站，枝面 y=280）；叶子一团一团，缝里漏天
    S = Relief(420, 176, 220, 232, base=402); X, Y = S.X, S.Y; pts = []
    def limb(P, w0, w1, z=6, seed=0):                    # 圆的树枝：一串挨着的圆盘
        P = np.array(P, float); n = int(sum(np.linalg.norm(b - a) for a, b in zip(P, P[1:]))); t = np.linspace(0, len(P) - 1, n)
        for a in t:
            i = min(int(a), len(P) - 2); f = a - i; q = P[i] * (1 - f) + P[i + 1] * f; w = w0 + (w1 - w0) * a / (len(P) - 1); v = S.view(q[0] - w, q[1] - w, q[0] + w, q[1] + w); rr = np.hypot(v.X - q[0], v.Y - q[1]); v.put(z + .75 * np.sqrt(np.clip(w * w - rr * rr, 0, None)), rr < w, BARK)
    def cr(P, n=9): P = [np.array(p, float) for p in P]; P = [P[0]] + P + [P[-1]]; return [tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)) for a, b, c, d in zip(P, P[1:], P[2:], P[3:]) for t in np.linspace(0, 1, n, False)] + [tuple(P[-1])]
    limb(cr([(561, 404), (559, 372), (563, 344), (556, 318)]), 13, 9.5); limb(cr([(558, 322), (546, 296), (549, 266), (541, 236)]), 8, 2.5); limb(cr([(560, 326), (577, 304), (585, 280), (598, 256)]), 7, 2.2)
    limb(cr([(556, 324), (541, 303), (522, 289), (504, 285)]), 6.6, 4.4, 7); P_ = [(557, 318), (555, 308), (550, 298), (543, 290.5), (535, 287.2), (524, 286), (506, 284.8), (484, 284.1), (462, 283.3)]; W_ = [9, 9, 8.6, 8, 7.2, 6, 4.8, 4.1, 3.3]; [limb([p, q], u, v_, 7.6) for p, q, u, v_ in zip(P_, P_[1:], W_, W_[1:])];      # 能站的横枝：根部从树干里拐出来，枝面一直平到 x 535
    limb(cr([(577, 304), (571, 280), (575, 252)]), 3.4, 1.8)
    for a, b, w in ((548, 541, 6), (574, 583, 6.5), (561, 562, 7)): limb(cr([(561 + (a - 561) * .5, 386), (a, 396), (b, 404)]), w * .8, w * .55)      # 板根
    bark = S.I >= 0; gr = wave(X * 1.5 + 2.4 * wave(Y, 21, 2), 3., 5); S.dig(bark & (gr > .42) & (Y > 290), 1.1); S.dig(np.hypot((X - 566) / 3.6, (Y - 352) / 5.4) < 1, 3.4, BARK.new(L=.42), -.3); S.stain(bark & (np.abs(np.hypot((X - 566) / 5, (Y - 352) / 7) - 1) < .16), None, .9)      # 树皮的竖沟、一个树疤
    top = (X > 461) & (X < 539) & (Y < 280); S.I[top & (S.Y > 262) & (S.I >= 0) & (X < 520)] = -1; S.Z[S.I < 0] = EMPTY
    wood = S.I >= 0
    L_ = Relief(420, 176, 220, 232, base=402); back = [(470, 262, 25, 16, 0), (606, 268, 24, 14, 0), (498, 244, 27, 17, 2), (578, 238, 28, 17, 2), (532, 222, 32, 18, 3), (452, 280, 18, 10, 2), (520, 256, 24, 13, 4), (556, 258, 23, 14, 5), (596, 250, 22, 13, 5), (482, 266, 21, 10, 6), (618, 282, 15, 9, 3), (504, 226, 22, 12, 6), (560, 218, 24, 12, 6), (540, 240, 22, 12, 8)]
    rl = np.random.default_rng(77); LV = [LEAF.new(L=.585 + .012 * k, h=114 - 3 * k, amp=0) for k in range(-2, 3)]
    for i, (cx, cy, rx, ry, z) in enumerate(back):       # 先一个大团，再在上面一层层压小叶片团：下面的暗，左上的亮
        v = L_.view(cx - rx * 1.3, cy - ry * 1.3, cx + rx * 1.3, cy + ry * 1.3); q = np.hypot((v.X - cx) / rx, (v.Y - cy) / ry) + .13 * bnoise(v.X, v.Y, 9, 7, 40 + i); v.put(z + 5 + 11 * np.sqrt(np.clip(1 - q * q, 0, 1)), q < .9, LV[1], -.9, over=True)
        pts_ = sorted(((rl.uniform(-1, 1), rl.uniform(-1, 1)) for _ in range(int(rx * ry * .20))), key=lambda p: -p[1])      # 从下往上压
        for px, py in pts_:
            d_ = math.hypot(px, py)
            if d_ > 1.02: continue
            x, y = cx + px * rx, cy + py * ry; w = rl.uniform(3.2, 5.6) * (1 - .25 * d_); lit = -.55 * px * .6 - .95 * py; u = L_.view(x - w - 2, y - w - 2, x + w + 2, y + w + 2); uu = np.hypot((u.X - x) / w, (u.Y - y) / (w * .74)); uu = uu + .16 * np.sin(np.arctan2(u.Y - y, u.X - x) * 5 + px * 9); u.put(z + 7 + 10 * math.sqrt(max(0, 1 - min(d_, 1) ** 2)) + 3.4 * np.sqrt(np.clip(1 - uu * uu, 0, 1)), uu < 1, LV[int(np.clip(2 + 2 * lit + rl.normal() * .7, 0, 4))], 1.05 * lit + rl.uniform(-.25, .25), over=True)
    for M_, gain in ((S, .85), (L_, .72)): M_.light(gain=gain, T=12)
    a, b = S.paint(), L_.paint(hue=7); lm = L_.I >= 0; clear = (X > 459) & (X < 541) & (Y >= 279) & (Y < 290); lm &= ~(clear & wood)
    shade = lm & False; o = np.where((lm & ~((Y > 300)))[..., None], b, a).astype(np.uint8); show = wood & lm & (bnoise(X, Y, 9, 8, 7) > .18) & (Y > 236) & (Y < 300); o[show] = a[show]      # 叶缝里看得见枝干
    ys = np.pad(o[..., 3] > 0, 1); nn = sum(np.roll(np.roll(ys, i, 0), j, 1).astype(int) for i in (-1, 0, 1) for j in (-1, 0, 1))[1:-1, 1:-1]; o[nn < 4] = 0
    im = Image.new('RGBA', (GW, GH)); im.alpha_composite(Image.fromarray(o), (420, 176)); im.save(T_ / '树.png')
def lower():
    S = Relief(y0=174, h=232, base=401); X, Y = S.X, S.Y; B1 = BAMB; B2 = BAMB.new(L=.63); B3 = BAMB.new(L=.71, C=.056, h=82)
    def bam(x0, y0, x1, y1, w, M, z, seed): a, v, m = S.rod(x0, y0, x1, y1, w, M, z=z, seed=seed, wob=.35, grain=False); kn = np.mod(a + 7 * cellrand(seed, 3, 5), 23 + seed % 5); v.stain(m & (kn < 1.1), None, -1.2); v.stain(m & (kn > 1.1) & (kn < 2.3), None, .6)      # 竹节
    # 竹架：柱子两根一绑，间距不一；面是一排横着的竹子铺上板
    for i, (x, dx, h) in enumerate(((1046, 0, 0), (1170, 5, 0), (1294, 0, 0), (1412, -5, 0))):
        bam(x + 2 + (6 if i % 2 == 0 else -6), 284, x + 2 + (5 if i % 2 == 0 else -4), 401, 3.6, B2, 3, i * 5 + 1); bam(x + 2, 283, x + 2.6, 401, 5, B1, 6, i * 5 + 2)
        for yy in (300, 341): S.slab(x - 5, yy, x + 10, yy + 3.2, 1.4, HEMP.new(L=.56), z=9, seed=i, rough=.3)      # 绑竹子的麻绳
    bam(1030, 342.5, 1176, 341, 3.4, B2, 5.4, 31); bam(1288, 340.5, 1440, 342, 3.4, B2, 5.4, 32); bam(1368, 289, 1408, 339, 3.2, B2, 4.6, 34);
    S.slab(1032, 284.5, 1440, 288.6, 5, LOG.new(L=.55), z=5, seed=6, rough=.7)
    for i, x in enumerate((1040, 1112, 1137, 1201, 1262, 1311, 1378, 1396)): S.dome(x, 286.4, 2.6, 2.4, 2.4, B2.new(L=.60), z=10, k=(-.3, .1, -.6)[i % 3], seed=i)      # 横竹的断头，间距不匀
    xs = [1030, 1073, 1129, 1171, 1218, 1279, 1322, 1376, 1441]
    for i, (a, b) in enumerate(zip(xs, xs[1:])): S.slab(a, 280, b - .4, 284.6 + .5 * (i % 2), 9, OLDW.new(L=(.675, .655, .69, .66, .68, .665, .69, .65)[i], tex=None, C=.040), z=6, seed=i, k=.15, rough=.0, bev=1.3)
    S.K[(np.abs(Y - 280.5) < .6) & (X > 1030)] += .8
    M = STRAW_.new(L=.700, C=.056, h=78, tex=lambda u, v, s: .6 * wave(v, 2.6, s) - .75 * (np.mod(u + 2 * wave(v, 9, s), 11.5) < 1) * (wave(v, 7, s) > -.3)); bot = 331 + 1.6 * wave(X, 9, 3) - 9 * sm(1088, 1106, X); m = (X > 1057 + .7 * wave(Y, 7, 1)) & (X < 1107 - .8 * wave(Y, 9, 2)) & (Y > 288) & (Y < bot); S.put(8 + .8 * wave(X, 13, 4), m, M, -.2 - .6 * (Y > bot - 2), over=True)      # 挡太阳的草帘，右下角卷起来一点
    # 搭着的板
    for p0, p1, th, sd_ in (((158, 312), (240, 312), 4.4, 1), ((857, 271.6), (912, 280.2), 4.4, 2)):
        n = np.interp(X, [p0[0], p1[0]], [p0[1], p1[1]]) ; m = (X >= p0[0]) & (X < p1[0]) & (Y >= np.round(n)) & (Y < np.round(n) + th - .8 * (wave(X, 9, sd_) > .5)); S.put(9 - 1.4 * (Y > n + 3), m, OLDW.new(L=.66, tex=None, C=.038), .3 * wave(X, 11, sd_) + .7 * (Y < np.round(n) + 1), over=True)
    r = np.random.default_rng(3); y = 184.                # 通上街的梯子，绑在崖沿的木桩上
    while y < 274: S.rod(880, y + r.uniform(-.5, .5), 892.6, y + r.uniform(-.5, .5), 2.4, LOG.new(L=.60), z=5, k=.2, seed=int(y)); y += r.uniform(7.4, 8.8)
    for a, q in ((881, 1), (892, 2)): S.rod(a, 178, a - .4, 277.5, 3, LOG.new(L=.58), z=4, k=.2, seed=q, wob=.3)
    # 缸婆家的矮墙：土坯垒的，塌一块就拿碎陶片糊一块，墙头压着一溜旧片
    W = EARTH.new(L=.635, C=.052, h=54, tex=None); top = 364 + 0 * X; m = (X < 30.5 - 1.2 * wave(Y, 11, 5) * (Y > 370)) & (Y >= top) & (Y < 402); S.put(8 + 1.6 * fnoise(X, Y, 17, 13, 5) + .5 * fnoise(X, Y, 6, 5, 6) + (Y - 364) / 38 * 2, m, W, over=True)
    for i, (x, y, w, h, a, k) in enumerate(((5, 377, 4.4, 3.2, .3, 0), (11.5, 374, 3.8, 3., -.4, 1), (17.5, 377.5, 4.6, 3, .2, 2), (8, 383, 4., 3, -.2, 3), (15, 384, 4.2, 3.2, .5, 0), (22, 383, 3.6, 2.8, -.3, 1), (3, 386, 3, 2.6, .1, 2), (24.5, 376, 3, 2.6, .4, 3), (19, 390.5, 3.4, 2.6, -.2, 0))):      # 糊进去的碎陶片，弯的那面朝外
        ca, sa = math.cos(a), math.sin(a); u, v = (X - x) * ca + (Y - y) * sa, -(X - x) * sa + (Y - y) * ca; q = np.maximum(np.abs(u) / w + .35 * np.abs(v) / h, np.abs(v) / h) ; S.put(11 - .10 * u * u / 2, m & (q < 1), [T_BURN, T_BUFF, CLAY.new(L=.60, C=.07), T_GREY][k], (-.2, .1, -.1)[i % 3])
    for i, (a, b) in enumerate(((-3, 7), (7.5, 16), (16.5, 24), (24.5, 33))): S.slab(a, 364, b, 368.4 + .6 * (i % 2), 4, [T_OLD, T_BUFF, T_BURN, T_OLD][i], z=9, seed=i, rough=.0, k=.2)
    S.grass(28, 402, 8, 6, GR, 3, z=12); S.I[(X < 34) & (Y < 364)] = -1; S.Z[S.I < 0] = EMPTY
    S.occ[(X > 1032) & (Y > 280) & (Y < 284)] = 19; S.light(gain=.85, T=16); low = S.paint(1.6 * np.clip(1 - (400 - Y) / 40, 0, 1) * S.dark)
    im = Image.new('RGBA', (GW, GH)); im.alpha_composite(corner()); im.alpha_composite(Image.open(T_ / '树.png')); im.alpha_composite(Image.fromarray(low), (0, 174)); out_png(im, 'lower')
def corner():                                           # 东头通铺：真房子在「窑坡」那块，这里只接它伸过来的那一截，直接从 sand-houses 的成图裁
    im = Image.new('RGBA', (GW, GH)); d = OUT / 'pu'
    for n in ('屋身', '室内', '前墙'): q = Image.open(d / f'{n}.png').convert('RGBA').crop((0, 0, 28, 106)); im.alpha_composite(q, (1412, 294))
    return im
def upper():
    S = Relief(0, 88, 240, 318, base=401); X, Y = S.X, S.Y; W = LOG.new(L=.545); W2 = LOG.new(L=.50, C=.04)
    S.rod(98, 392, 34, 188, 4.4, W2, z=1, seed=3, wob=.5); S.rod(108, 392, 172, 190, 4.4, W2, z=1, seed=4, wob=.5)      # 两根斜撑，都落在中间那根粗柱脚上
    S.rod(103, 184, 103, 402, 8.5, W, z=4, seed=1, wob=.8, w1=9.5);
    S.slab(-3, 185, 193, 190, 4, W.new(L=.50), z=4, seed=8, rough=.8)
    for i, x in enumerate((12, 39, 58, 71, 118, 137, 163, 184)): S.dome(x, 187.6, 2.6, 2.4, 2.6, LOG.new(L=.62), z=7, k=(.1, -.4, .3)[i % 3], seed=i)
    xs = [-2, 24, 51, 74, 87, 121, 149, 171, 192]
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        if i != 3: S.slab(a, 180, b - .4, 184.8 + .5 * (i % 2), 8, OLDW.new(L=(.66, .64, .675, .65, .665, .64, .67, .655)[i], tex=None, C=.038), z=5, seed=i, k=.1, rough=0, bev=1.3)
    S.slab(74, 180, 86.6, 182.4, 6, OLDW.new(L=.62, tex=None), z=4, seed=3, rough=0)      # 走绳子的口子，留一条窄板人还能踩过去
    # 架子：两根立柱一根横梁，滑轮挂在梁下；绳子一头到漂姐手里 (92, 116)，一头吊着桶
    S.rod(64, 181, 66, 98, 5, W, z=3, seed=11, wob=.5); S.rod(124, 181, 121, 100, 5, W, z=3, seed=12, wob=.5); S.rod(56, 102, 131, 99, 5.4, W.new(L=.57), z=6, seed=13, wob=.4); S.rod(66, 124, 82, 103, 3.2, W2, z=4, seed=14); S.rod(121, 122, 107, 102, 3.2, W2, z=4, seed=15)
    cx, cy = 86, 109; q = np.hypot(X - cx, Y - cy); S.rod(86, 100, 86, 109, 2.2, IRON.new(L=.44, C=.02, h=40), z=9); S.put(8, (q < 6.6), OLDW.new(L=.60, tex=None), .2); S.put(6.4, (q < 4.6), OLDW.new(L=.54, tex=None), 0, over=True); S.put(9.5, q < 1.9, IRON.new(L=.42, C=.02, h=40), 0, over=True)
    HP = HEMP.new(L=.62, C=.042); S.rod(92, 109, 92, 118, 1.9, HP, z=10, grain=False); S.rod(80, 109, 80, 264, 1.9, HP, z=10, grain=False); m = np.abs(q - 6.2) < 1.; S.put(10, m & (Y < cy + .5), HP, .2)
    S.rope([(80, 264), (74.5, 273)], w=1.6, z=9, mat=HP); S.rope([(80, 264), (85.5, 273)], w=1.6, z=9, mat=HP); BK = OLDW.new(L=.565, C=.044, h=54, tex=lambda u, v, s: -.9 * (np.mod(u + 1, 4.3) < 1)); t = np.clip((Y - 272) / 15, 0, 1); w = 7.6 - 1.7 * t; b = (np.abs(X - 80) < w) & (Y > 272) & (Y < 287); S.put(5 + .9 * np.sqrt(np.clip(w * w - (X - 80) ** 2, 0, None)), b, BK); S.stain(b & ((np.abs(Y - 276.5) < 1.) | (np.abs(Y - 283.5) < 1.)), IRON.new(L=.46, C=.02, h=40), .3); S.stain(b & (Y < 273.6), OLDW.new(L=.64, tex=None), .4)
    S.rod(80, 287, 80, 291, 1.4, Mat(.80, .03, 220, 0), z=5, grain=False)
    S.light(gain=.9, T=12); im = Image.new('RGBA', (GW, GH)); im.alpha_composite(Image.fromarray(S.paint())  , (0, 88)); out_png(im, 'upper')
def front():                                            # 前景：贴着下街画面的底边（y 440~470），在阴影里、少细节，只在两头和空处
    S = Relief(0, 430, 1800, 42, base=470); X, Y = S.X, S.Y; g1, g2 = Mat(.47, .056, 104, 0, lo=-2), Mat(.52, .056, 92, 0, lo=-2)
    for x, h, n, s_ in ((56, 25, 9, 1), (72, 17, 7, 2), (44, 14, 6, 3), (596, 22, 8, 4), (612, 14, 6, 5), (1090, 17, 7, 6), (1356, 26, 9, 7), (1374, 18, 7, 8), (1560, 15, 7, 9), (1738, 25, 10, 11), (1757, 16, 8, 10)): [S.grass(x + dx_, 473, h * k_, n + 2, g1 if (s_ + dx_) % 2 else g2, s_ + dx_) for dx_, k_ in ((0, 1), (4, .72), (-5, .55))]
    for cx, prof, h, M in ((820, [15, 17, 13, 12, 14.5], 22, Mat(.445, .046, 38, .3, (5, 7), lo=-3)), (846, [9, 12, 12.5], 13, Mat(.475, .040, 50, .3, (5, 7), lo=-3)), (1520, [17, 18, 16, 17.5], 17, Mat(.44, .044, 34, .3, (5, 7), lo=-3))):
        t = np.clip((473 - Y) / h, 0, 1); w = np.interp(t, np.linspace(0, 1, len(prof)), prof); m = (np.abs(X - cx) < w) & (Y > 473 - h); S.put(2 + .8 * np.sqrt(np.clip(w * w - (X - cx) ** 2, 0, None)), m, M); S.stain(m & (Y < 473 - h + 2.4), None, .9); S.stain(m & (Y > 473 - h + 2.4) & (Y < 473 - h + 4), None, -1.)
    S.light(gain=.8, amb=-.4, T=8); im = Image.new('RGBA', (1800, GH)); im.alpha_composite(Image.fromarray(S.paint()), (0, 430)); out_png(im, 'front')
if __name__ == '__main__': [dict(树=tree, 下=lower, 上=upper, 前=front)[a]() for a in sys.argv[1:]]
