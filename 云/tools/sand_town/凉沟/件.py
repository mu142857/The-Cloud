"""主层的部件：崖身、木台、路面、绳桥、梯子、叶团、布。全用沟坐标，贴到 层 上。"""
from 铺 import *; from 远 import 根, 转
from 土 import 屋
W = [lch(*c) for c in ((.17, .026, 84), (.24, .036, 86), (.32, .046, 88), (.42, .056, 92), (.56, .070, 96), (.74, .082, 99), (.94, .062, 96))]      # 木头，背着绿光
绳 = [lch(*c) for c in ((.24, .036, 84), (.38, .050, 88), (.58, .066, 92), (.86, .072, 98))]
藤皮 = [lch(*c) for c in ((.15, .026, 126), (.20, .034, 122), (.27, .046, 118), (.35, .058, 115), (.45, .070, 112), (.80, .092, 108))]
根皮 = [lch(*c) for c in ((.15, .026, 74), (.21, .036, 78), (.28, .046, 82), (.37, .056, 88), (.47, .066, 94), (.82, .086, 102))]
朝 = lambda x: 1 if x < 日 else -1                                                       # 亮在哪边
def 窗画(L, x0, y0, x1, y1): return L.窗(int(x0), int(y0), int(x1), int(y1))
# ---------------------------------------------------------------- 崖身
def 岩面(K, m, sd, cell=(54, 44), warp=9):
    """把一片崖切成一个个岩面。返回：每个面朝亮缝的多少(-1～1)、面里自己的斜度、离接缝多远、接缝朝哪边。"""
    X, Y = K.XX, K.YY; a, b = cell; wx, wy = X + (K.FB(40, 26, sd + 1) - .5) * warp * 4 + (K.NZ(9, 6, sd + 2) - .5) * warp, Y + (K.FB(46, 24, sd + 3) - .5) * warp * 3 + (K.NZ(8, 5, sd + 4) - .5) * warp * .6; i, j = np.floor(wx / a).astype(int), np.floor(wy / b).astype(int); H = lambda i, j, k: np.modf(np.abs(np.sin(i * 127.1 + j * 311.7 + k * 74.7 + sd) * 43758.5453))[0]; D1 = np.full(X.shape, 1e9); D2 = D1.copy(); T = np.zeros(X.shape); G = T.copy()
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            p, q = i + di, j + dj; dx, dy = wx - (p + .15 + .7 * H(p, q, 1)) * a, wy - (q + .15 + .7 * H(p, q, 2)) * b; d = np.hypot(dx / a, dy / b); n = d < D1; D2 = np.where(n, D1, np.minimum(D2, d)); T = np.where(n, H(p, q, 3) * 2 - 1, T); G = np.where(n, dx / a, G); D1 = np.where(n, d, D1)
    return T, G, (D2 - D1) * min(a, b)
def 崖身(L, 块, sd=71):
    """块=[多边形…]。边用噪声推得一凸一凹；朝亮缝的边和朝上的面亮，肚子里几乎黑。整条沟一张画布，四块接得上。"""
    K, q = 窗画(L, L.x0, L.y0, L.x0 + L.w, L.y0 + L.h); X, Y = K.XX, K.YY; H, W_ = X.shape; b = bands(q, sd, (6, 16), 4.); hard = np.array([-1, 2, -3, 4, 0, 2])[b]; dx = (K.FB(60, 34, 72) - .5) * 26 + (K.NZ(16, 7, 73) - .5) * 9; dy = (K.FB(44, 30, 74) - .5) * 14 + (K.NZ(11, 9, 75) - .5) * 5; m = np.zeros((H, W_), bool); iy, ix = np.mgrid[0:H, 0:W_]
    for p, fl in 块:                                                                    # fl：平的顶在哪一行（路面），那上头不许鼓出来
        z = K.P(p); s_ = np.where(X < 日, 1, -1); z2 = z[np.clip(iy + dy.astype(int), 0, H - 1), np.clip(ix + (dx - hard * s_).astype(int), 0, W_ - 1)]
        if fl is not None: z2 &= Y >= (fl(X) if callable(fl) else fl)
        m |= z2
    f = box(m * 1., 9); g = box(m * 1., 3); gx = shift(f, -5, 0, 0) - shift(f, 5, 0, 0); gy = shift(f, 0, -5, 0) - shift(f, 0, 5, 0); sun = np.where(X < 日, -gx, gx); up = np.clip(gy, 0, 1); ed = np.clip((1 - f) * 2, 0, 1)
    v = .19 + .32 * np.clip(sun, 0, 1) * ed**.6 + .20 * up * ed + (K.FB(34, 26, 76) - .5) * .30 + (K.NZ(12, 4, 77) - .5) * .10 - .05 * np.clip(-gy, 0, 1); v *= 插(Y.ravel(), (0, 2.3), (900, 1.95), (1300, 1.65), (1640, 1.45), (1780, 1.36), (1860, 1.30), (3200, 1.28)).reshape(Y.shape)
    T1, G1, D1 = 岩面(K, m, sd + 5); T2, _, D2 = 岩面(K, m, sd + 9, (21, 15), 5); s_ = np.where(X < 日, 1, -1); near = np.clip(np.exp(-np.abs(X - 日) / 900.), .3, 1); v += (T1 * .19 + G1 * s_ * .17 + T2 * .065) * (.55 + .8 * near); g3 = K.NZ(16, 13, sd + 14); 缝 = (D1 < 1.5) & (g3 > .40) | (D2 < .8) & (T1 < .2) & (g3 > .66); v = np.where(缝, v * .55 - .02, v); v = np.where(shift(缝, 1, 1, False) & ~缝 & (T1 > -.3), v + .07, v)      # 一个个岩面、缝、缝边上一线亮
    湿 = np.clip((K.NZ(7, 130, sd + 15) - .60) * 5, 0, 1) * np.clip((K.NZ(60, 90, sd + 16) - .40) * 4, 0, 1) * 插(Y.ravel(), (0, 0), (1000, .2), (1300, 1), (3200, 1)).reshape(Y.shape); v -= 湿 * .07
    T = table(0, 1., .16, .7).astype(float); i = clean(tone(np.clip(v, 0, .999), NV), 1, m); yy = np.floor((Y + (K.NZ(90, 24, 78) - .5) * 40) / 30) * 30 + 15; u, inv = np.unique(yy[m], return_inverse=True); A = np.array([lch(*插(t, (500, (.37, .050, 58)), (1000, (.335, .048, 78)), (1400, (.30, .046, 112)), (1700, (.31, .044, 140)), (1830, (.30, .043, 148)), (2300, (.29, .043, 150)))) for t in u], float)[inv]; q.a[m, :3] = np.clip(T[b[m], i[m]] * .52 + A * .48, 0, 255).astype(np.uint8); q.a[m, 3] = 255
    gl = np.clip(T1 * .8 + G1 * s_ * .7 + .18, 0, 1) * near * 插(Y.ravel(), (0, .2), (900, .6), (1300, 1), (3200, 1)).reshape(Y.shape); lv = np.floor(np.clip(gl * 3.4 + (K.NZ(9, 5, sd + 17) - .5) * .8, 0, 3)) / 3; z = m & (lv > 0) & ~缝; u = rgb2lab(q.a[z][:, :3]); w = lv[z]; u[:, 0] += .078 * w; u[:, 1] -= .034 * w; u[:, 2] += .024 * w; q.a[z, :3] = lab2rgb(u)      # 朝亮缝的面接一点绿光
    z = m & (湿 > .55) & (K.NZ(3, 11, sd + 18) > .60); u = rgb2lab(q.a[z][:, :3]); u[:, 0] += .10; u[:, 1] -= .022; u[:, 2] += .006; q.a[z, :3] = lab2rgb(u)      # 湿痕里一截一截的反光
    L.贴(K, q); return m
# ---------------------------------------------------------------- 走的面
def 路面(L, x0, x1, y, h=8, sd=1, lit=(1200, 2400), 尖=(0, 0)):
    """石头和土的台面：上头一线亮、长青苔，下沿不齐。尖=两头收多少。"""
    K, q = 窗画(L, x0 - 8, y - 6, x1 + 8, y + h + 14); X, Y = K.XX, K.YY; n = line1(K.CW, 9, sd)[None]; hh = h + (n - .5) * 7; hh = hh * np.clip((X - x0 + 2) / max(尖[0], 1), .2, 1) * np.clip((x1 + 2 - X) / max(尖[1], 1), .2, 1); g = (X >= x0) & (X <= x1) & (Y >= y) & (Y < y + hh); lm = 亮(K)
    v = .28 + .30 * lm * np.exp(-(Y - y) / 5) + (K.NZ(9, 3, sd + 2) - .5) * .42; K.rock(q, g, v, bands(q, sd + 3, (5, 12), 3.), lch(*插(y, (900, (.40, .052, 96)), (1400, (.37, .055, 126)), (1900, (.36, .055, 136)))), .55, .17, .8)
    moss = g & (Y < y + 2.4 + (line1(K.CW, 7, sd + 4) - .4)[None] * 7) & (K.NZ(14, 9, sd + 5) > .30); q.put(moss, GR[0, 3]); q.put(moss & (K.NZ(4, 2, sd + 6) > .55), GR[1, 4]); t = g & (Y < y + 1); q.put(t, GR[1, 5]); q.put(t & (K.NZ(8, 5, sd + 7) > .42), GR[1, 7]); q.put(t & (lm > .75) & (K.NZ(6, 5, sd + 8) > .42), GR[1, 9]); L.贴(K, q)
def 棍(q, K, a, b, w, c=2, rim=None, sd=0):
    """一根木头：有圆的明暗，不是一条色带。"""
    (x0, y0), (x1, y1) = a, b; d = np.hypot(x1 - x0, y1 - y0) + 1e-6; nx, ny = -(y1 - y0) / d, (x1 - x0) / d; u = (K.XX - x0) * nx + (K.YY - y0) * ny; t = ((K.XX - x0) * (x1 - x0) + (K.YY - y0) * (y1 - y0)) / d; u = u + (np.interp(t.ravel(), np.arange(int(d) + 3), line1(int(d) + 3, 12, int(x0 * 3 + y0) % 9973) - .5).reshape(t.shape)) * 1.4; m = (np.abs(u) <= w / 2) & (t >= -.5) & (t <= d + .5)
    if abs(ny) > abs(nx): s = 1 if ny > 0 else -1
    else: s = -朝((x0 + x1) / 2) * (1 if nx > 0 else -1)
    e = u * s; q.put(m, W[c]); q.put(m & (e > w * .18), W[max(c - 1, 0)]); q.put(m & (K.NZ(3 if abs(ny) < abs(nx) else 11, 11 if abs(ny) < abs(nx) else 3, int(x0 + y0 + sd) % 9973) > .66), W[max(c - 1, 0)]); r = m & (e < -w / 2 + 1.1); q.put(r, W[min(c + 2, 6) if rim is None else rim]); return m
def 板台(L, x0, x1, y, sd=1, th=7, 头=(12, 19), 木=2, 边=True):
    """一排厚木板铺的台子，正面看：板边一条，底下露一排圆木头，粗细间隔都不一样，有几块板翘、有一块换过新的。"""
    K, q = 窗画(L, x0 - 6, y - 4, x1 + 6, y + th + 16); X, Y = K.XX, K.YY; r = np.random.RandomState(sd); x = x0 + r.uniform(4, 9); lm = 亮(K)
    while x < x1 - 4:                                                                    # 先画底下的圆木头
        R = r.uniform(2.6, 4.4); cy = y + th + R - .5; d = np.hypot(X - x, Y - cy); s = 朝(x); q.put(d < R + 1, W[0]); q.put(d < R, W[2]); q.put((d < R) & ((X - x) * s > .3), W[3]); q.put((d < R) & (d > R - 1.3) & ((X - x) * s > R * .35) & (Y < cy + 1), W[5]); q.put(d < .8, W[0]); x += r.uniform(*头)
    x = x0; k = 0
    while x < x1:
        w = r.uniform(13, 30); dy = r.choice([0, 0, 0, 1]); c = 木 + r.choice([0, 0, 1, -1]) + (k == 3); z = (X >= x) & (X < min(x + w, x1)) & (Y >= y) & (Y < y + th + dy); q.put(z, W[np.clip(c, 1, 4)]); q.put(z & (K.NZ(16, 1.6, sd + k) > .62), W[np.clip(c - 1, 0, 4)]); q.put(z & (Y >= y + th + dy - 2), W[np.clip(c - 1, 0, 3)]); q.put(z & (X < x + 1), W[0]); q.put(z & (np.abs(X - x - 3) < .6) & (Y == y + 3), W[0]); x += w; k += 1
    t = (X >= x0) & (X < x1) & (Y == y); q.put(t, W[5]); q.put(t & (lm > .8) & (K.NZ(9, 3, sd + 40) > .36), W[6]); q.put((X >= x0) & (X < x1) & (Y == y + 1) & (K.NZ(11, 3, sd + 41) > .6), W[4]); L.贴(K, q)
def 梯(L, x, y0, y1, kind='木', sd=1, 高=11):
    """x 是中线。顶上多出一截好抓。"""
    K, q = 窗画(L, x - 16, y0 - 高 - 6, x + 17, y1 + 4); X, Y = K.XX, K.YY; r = np.random.RandomState(sd + x); s = 朝(x); lm = 亮(K).mean(); hi = 5 if lm > .5 else 4
    if kind == '绳':
        sw = np.sin((Y - y0) / 23.) * 1.2
        for o in (-6, 6): m = np.abs(X - x - o - sw) < .8; m &= (Y > y0 - 高) & (Y < y1); q.put(m, 绳[1]); q.put(m & ((Y % 3) < 1), 绳[2])
        y = y0 + 3
        while y < y1 - 2: k = r.choice([0, 0, 1, -1]); z = (np.abs(X - x - np.sin((y - y0) / 23.) * 1.2) < 8.5) & (np.abs(Y - y - k * (X - x) / 9) < 1.2); q.put(z, W[2]); q.put(z & (Y < y - k * -(X - x) / 9), W[hi]); y += r.uniform(8.4, 9.6)
    else:
        for o in (-6, 6): 棍(q, K, (x + o + r.uniform(-.6, .6), y0 - 高 + r.uniform(-3, 2)), (x + o + r.uniform(-.6, .6), y1), 3, 2, hi)
        y = y0 + 2
        while y < y1 - 3:
            k = r.uniform(-.06, .06); z = (np.abs(X - x) < 8.2) & (np.abs(Y - y - k * (X - x)) < 1.2); q.put(z, W[3 if r.rand() > .15 else 4]); q.put(z & shift(~z, 0, 1, True), W[hi]); q.put(shift(z, 0, 1, False) & ~z & (np.abs(X - x) < 5) & q.M(), W[0]); y += r.uniform(7.6, 9.2)
        for yy in (y0 - 4, y1 - 9): q.put((np.abs(np.abs(X - x) - 6) < 2.4) & (np.abs(Y - yy) < 1.6), 绳[2])      # 绑绳
    L.贴(K, q)
def 桥(Lb, Lf, pts, sd=1, 扶=24, 垂=9):
    """绳桥。Lb：后头那根扶手绳；Lf：桥板。板一块块搭着，有歪的有缺角的，逆着光是黑的，上头一线亮。"""
    f = lambda x: np.interp(x, *zip(*pts)); x0, x1 = pts[0][0], pts[-1][0]; ys = [p[1] for p in pts]; r = np.random.RandomState(sd); K, q = 窗画(Lb, x0 - 12, min(ys) - 扶 - 14, x1 + 12, max(ys) + 24); X, Y = K.XX, K.YY; g = lambda x: f(x) - 扶 + 垂 * np.sin(np.pi * (x - x0) / (x1 - x0))**1.0
    q.put(K.line([(x, g(x)) for x in np.arange(x0, x1 + 1, 4)]), 绳[1]); q.put(K.line([(x, g(x) - 1) for x in np.arange(x0, x1 + 1, 4)]) & (K.NZ(9, 9, sd) > .5), 绳[3]); x = x0 + 8
    while x < x1 - 4: k = r.uniform(-2, 2); q.put(K.line([(x, g(x)), (x + k, f(x + k) + 2)]), 绳[1]); q.put((np.abs(X - x) < 1.4) & (np.abs(Y - g(x)) < 1.6), 绳[2]); x += r.uniform(14, 26)
    Lb.贴(K, q); K, q = 窗画(Lf, x0 - 12, min(ys) - 8, x1 + 12, max(ys) + 30); X, Y = K.XX, K.YY; F = np.interp(X, *zip(*pts))
    for o, c in ((7, 0), (5, 1)): q.put(K.line([(x, f(x) + o + 3 * np.sin(np.pi * (x - x0) / (x1 - x0))) for x in np.arange(x0, x1 + 1, 4)], 2), 绳[c])
    x = x0; k = 0
    while x < x1:
        w = r.uniform(5, 9.5); th = r.choice([4, 4, 5, 6]); c = r.choice([1, 2, 2, 3]); z = (X >= x) & (X < min(x + w, x1)) & (Y >= np.round(F)) & (Y < np.round(F) + th); q.put(z, W[c]); q.put(z & (Y >= np.round(F) + th - 1), W[max(c - 1, 0)]); q.put(z & (Y < np.round(F) + 1), W[5 if r.rand() > .22 else 6]); q.put(z & (Y >= np.round(F) + 1) & (Y < np.round(F) + 2) & (r.rand() > .6), W[4]); x += w + r.choice([0, 1, 1, 1]); k += 1
        if r.rand() < .16: q.put((np.abs(X - x) < .7) & (Y > F + 3) & (Y < F + r.uniform(8, 18)), 绳[1])
    Lf.贴(K, q)
def 绳子(L, pts, c=1, hi=2, sd=1, w=1):
    xs, ys = zip(*pts); K, q = 窗画(L, min(xs) - 6, min(ys) - 6, max(xs) + 6, max(ys) + 6); m = K.line(pts, w); q.put(m, 绳[c]); q.put(m & ((K.XX + K.YY * 2) % 5 < 2), 绳[hi]); L.贴(K, q)
def 弧(a, b, sag, n=30): return [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + sag * 4 * t * (1 - t)) for t in np.linspace(0, 1, n)]
def 撑(L, a, b, w=5, c=1):
    K, q = 窗画(L, min(a[0], b[0]) - 8, min(a[1], b[1]) - 8, max(a[0], b[0]) + 8, max(a[1], b[1]) + 8); 棍(q, K, a, b, w, c, 4); L.贴(K, q)
# ---------------------------------------------------------------- 叶
亮叶 = {111, 112, 122, 123, 135, 155, 182, 185, 187, 203}              # 正接着亮缝的几团才发亮，别处都是暗绿的整团
def 团(L, x0, x1, y0, bot, vines=(), z=(5, 8), sd=1, dens=1., calm=False, core=.40, edge=.60, vz=None, bud=.15, 大=(), dl=0., rim=.09, sway=6, warm=None, 顶=0, 顶线=None):
    """一大团：mass 加一排垂下来的条。vines=[(x,长)…] 或 [(x,y,长)…]；大=[(x,y,半张多长,歪,色族)…] 看得见叶脉的大叶子。"""
    B = max([b for _, b in bot] + [v[-1] + (v[1] if len(v) == 3 else y0) for v in vines] + [y0]) + 40; xs = [x0, x1] + [v[0] for v in vines] + [b[0] for b in 大]; K, q = 窗画(L, min(xs) - 44, y0 - 44, max(xs) + 44, B); y = K.Ye(sd); y.warm = warm; dim = sd < 400 and sd not in 亮叶 and not calm; 亮团 = not calm and not dim; calm = True; core, edge = (.44, .14) if dim else (.40, .52) if 亮团 else (core, edge); 台_ = 30 < sd < 70; lt = np.clip(亮(K) * (.40 if dim or 台_ else .54) + (.30 if dim or 台_ else .40) + dl, 0, 1); vz = vz or (z[0] * .85, z[1] * .9)
    if bot and 顶:                                                                       # 长在崖上的一团：顶上也不齐，两头低下去
        lf, tp = y.leaf, line1(int(x1 - x0) + 3, 17, sd); y.leaf = lambda x, yy, zz, *a, **k: None if yy < y0 + 顶 * (.1 + .7 * tp[int(np.clip(x - x0, 0, x1 - x0))] + 1.5 * abs((x - x0) / (x1 - x0) - .5)**2.2 * 2) else lf(x, yy, zz, *a, **k); y.mass(x0, x1, y0, bot, z, dens); y.leaf = lf
    elif bot and 顶线:                                                                    # 顺着斜的树枝或者崖沿长：顶线(x) 往上不许有叶子
        lf, tp = y.leaf, line1(int(x1 - x0) + 3, 9, sd); y.leaf = lambda x, yy, zz, *a, **k: None if yy < 顶线(x) + 5 * tp[int(np.clip(x - x0, 0, x1 - x0))] else lf(x, yy, zz, *a, **k); y.mass(x0, x1, y0, bot, z, dens); y.leaf = lf
    elif bot: y.mass(x0, x1, y0, bot, z, dens)
    for v in vines: x, yy, n = v if len(v) == 3 else (v[0], y0, v[1]); y.vine(x, yy, n, vz, 1.32, sway, bud=bud)
    K.calm(y, q, lt, 日, core, edge, hi=.74); L.贴(K, q)      # 里头一整块暗，只有朝亮缝的外沿亮，亮到浅黄绿为止，不到米白
    if 大:
        K, q = 窗画(L, min(b[0] for b in 大) - 40, min(b[1] for b in 大) - 40, max(b[0] for b in 大) + 40, max(b[1] for b in 大) + 40); y = K.Ye(sd + 1); lt = np.clip(亮(K) * .54 + .40 + dl, 0, 1)
        for x, yy, zz, a, f in 大: y.stem |= K.line([(x, yy), (x + a * 6, yy - zz * .9)]); y.leaf(x, yy, zz, a, f, GRAPE if zz >= 9 else IVY, 0.)
        y.out(q, lt, ((0, 1), (1, .88), (2, .64), (3, .48)), sun=日, rim=.06, sh=.07, soft=0., hi=.72); L.贴(K, q)
def 垂(L, x0, x1, y, n, sd, z=(4, 6.4), gap=(7, 15), dl=0., bud=.2, k=None, 底=True):
    """台子底下一排垂下来的：靠一头长、一头短，中间断开几处。"""
    r = np.random.RandomState(sd); x = x0 + 2; vs = []; k = r.uniform(.2, .8) if k is None else k; skip = r.uniform(.15, .85), r.uniform(.05, .12)
    while x < x1: u = (x - x0) / (x1 - x0); (abs(u - skip[0]) > skip[1]) and vs.append((x, y, n * (.22 + .78 * np.exp(-((u - k) / .28)**2)) * r.uniform(.55, 1))); x += r.uniform(*gap)
    P_ = [x0 + (x1 - x0) * t for t in np.linspace(0, 1, 7)]; 团(L, x0, x1, y - 2, [(p, y + r.uniform(1, n * .26)) for p in P_] if 底 else [], vs, z, sd, .8, bud=bud, dl=dl)
def 青(L, x0, x1, y, w, sd, dl=0.):
    """石台上往上长的几丛小草叶。"""
    r = np.random.RandomState(sd); K, q = 窗画(L, x0 - 16, y - 30, x1 + 16, y + 10); Y_ = K.Ye(sd); x = x0
    while x < x1: Y_.bush(x, y + 2, r.uniform(*w), r.uniform(4, 11), (2.4, 4.4), 1.); x += r.uniform(12, 46)
    Y_.out(q, np.clip(亮(K) * .5 + .32 + dl, 0, 1), sun=日, rim=.12); L.贴(K, q)
def 须(L, pts, w, sd, pal, sun, n=5, 长=(18, 60)):
    """粗根上岔出来的细根，往下垂、慢慢变细。"""
    r = np.random.RandomState(sd); p = np.array(pts, float)
    for i in range(n): t = r.uniform(.12, .9) * (len(p) - 1); k = int(t); a = p[k] + (p[min(k + 1, len(p) - 1)] - p[k]) * (t - k); h = r.uniform(*长); d = r.uniform(-.5, .5) * h; 根(L, [(a[0], a[1], .9), (a[0] + d * .35, a[1] + h * .35, .7), (a[0] + d * .5, a[1] + h * .7, .45), (a[0] + d, a[1] + h, .14)], w * r.uniform(.24, .42), sd * 10 + i, pal, sun)
def 粗根(L, pts, w, sd, pal, sun=1, n=5): 须(L, pts, w, sd, pal, sun, n); 根(L, pts, w, sd, pal, sun)
def 崖台(L, ts, sd=1):
    """崖上探出来的小石台：一线亮、底下一片影子，上头长一丛，往下挂几条。"""
    for i, (x0, x1, y, n) in enumerate(ts):
        K, q = 窗画(L, x0 - 30, y - 12, x1 + 30, y + 40); K.shelf(q, x0, x1, y, sd + i * 3, .09, 5); L.贴(K, q)
        if n: 团(L, x0 + 4, x1 - 4, y - 7, [(x0 + 4, y + 2), ((x0 + x1) / 2, y + 9), (x1 - 4, y + 3)], [(x0 + (x1 - x0) * t, y, n * f) for t, f in ((.18, .5), (.34, 1), (.5, .7), (.78, .35))], (4, 6.4), sd * 7 + i, .9, True, .46, .5, 顶=5)
# ---------------------------------------------------------------- 布
布色 = dict(白=((.52, .036, 96), (.68, .044, 98), (.82, .046, 100), (.93, .040, 98), (.975, .026, 96)), 粉=((.38, .060, 30), (.50, .076, 34), (.63, .080, 40), (.77, .074, 52), (.91, .052, 74)), 黄=((.44, .072, 70), (.57, .088, 76), (.70, .096, 82), (.83, .090, 88), (.94, .060, 94)), 红=((.30, .086, 28), (.40, .108, 32), (.51, .114, 38), (.66, .100, 48), (.86, .066, 68)), 麻=((.36, .042, 74), (.48, .052, 80), (.61, .060, 86), (.75, .062, 92), (.90, .050, 96)), 绿=((.30, .044, 146), (.40, .058, 140), (.52, .068, 132), (.68, .078, 120), (.86, .068, 106)))
def 布片(q, K, f, x0, x1, n, c='白', sd=1, 边=None, 形=None, 厚=0.):
    """搭在绳上的一块布：上沿跟着绳子 f(x)，往下垂成几道褶，下边不齐；薄的地方透光。形：'衫' 有两只袖子，'裤' 两条腿。"""
    r = np.random.RandomState(sd); X, Y = K.XX, K.YY; F = np.interp(X, np.arange(x0 - 12, x1 + 13), [f(t) for t in np.arange(x0 - 12, x1 + 13)]); u = (X - x0) / (x1 - x0); g = line1(K.CW, 7, sd)[None]; hem = n + (line1(K.CW, 11, sd + 1)[None] - .5) * 6 + 2.4 * np.sin(u * 5 + sd); d = Y - F; nar = d / n * (x1 - x0) * .06; m = (X >= x0 + nar) & (X <= x1 - nar * .6) & (d >= 0) & (d < hem)
    if 形 == '衫': m |= (d >= 0) & (d < 11 - np.abs(X - (x0 + x1) / 2) * .1) & (X > x0 - 7) & (X < x1 + 7); m &= ~((np.abs(u - .5) < .16) & (d < 2.5))
    if 形 == '裤': m &= ~((np.abs(X - (x0 + x1) / 2 - 1 + d * .03) < .9 + d / n * 1.6) & (d > n * .30))
    s = 朝((x0 + x1) / 2); fold = np.sin(u * (x1 - x0) / 4.2 + g * 4 + d * .03); v = .56 + .20 * fold * np.clip(d / 7, .25, 1) + .10 * s * (u - .5) - .10 * d / n + (g - .5) * .20 - 厚; P_ = [lch(*t) for t in 布色[c]]; q.idx(m, clean(tone(np.clip(v, 0, .999), 5), 1, m), P_)
    if 边: z = m & (d > hem - 边[1] - 边[2]) & (d < hem - 边[2]); q.put(z, lch(*布色[边[0]][2])); q.put(z & (v > .6), lch(*布色[边[0]][3]))
    e = m & ~shift(m, -s, 0, False); q.put(e, P_[4]); q.put(m & (d < 1.2), P_[1]); q.put(m & ~shift(m, 0, -1, False) & (fold < 0), P_[0]); return m
