"""四层远景：亮缝、远崖、中崖、近崖。整条沟一次画完，四块共用。坐标是各层自己的。
甲8、丁9 两屏样张里的崖边、叶丛按速度换算过来，照样留在原处。"""
from 铺 import *
OUT = Path('/private/tmp/claude-501/s/787021551016/scratchpad/yuan')
def 主y(ly, vy): return (ly - 135) / vy + 135                                           # 这一行最常在主层哪个高度看见
def 大小(v, vy): return -50, -20, int(480 + v * 1300 + 90), int(270 + vy * 2890 + 40)
def 缝():
    """沟的尽头。上头宽、白，越往下越窄越绿。"""
    v, vy = .177, .25; x0, y0, w, h = 大小(v, vy); K = 布(x0, y0, w, h); L = 层('1_亮缝', v, vy, x0, y0, w, h); q = K.Q(''); X, Y = K.XX, K.YY; ym = 主y(Y, vy)
    wd = np.interp(Y, [0, 250, 389, 544, 729, 990], [46, 29, 24, 20, 11, 6]); xc = 329 + (line1(h, 60, 3)[:, None] - .5) * 18 + (line1(h, 17, 4)[:, None] - .5) * 5; d = np.clip(np.abs(X - xc) - wd, 0, 999); lm = np.clip(np.exp(-(d / np.interp(Y, [0, 300, 600, 800, 990], [170, 138, 150, 110, 62]))**.95) * np.interp(Y, [0, 389, 554, 729, 990], [1.08, 1.04, .98, .72, .46]), 0, 1)
    V = lm * .98 + (K.FB(26, 60, 5) - .5) * .12 + (K.NZ(9, 44, 6) - .5) * .04; V = np.where(d <= 0, .985 - .06 * K.NZ(30, 50, 9), V); q.idx(np.ones_like(X, bool), clean(tone(np.clip(V, 0, .999), 18), 1), BACK)
    转(q, lambda h_, l_: h_ + (色相(ym[q.M()]) - 126) * .75 * np.clip((.97 - l_) / .15, 0, 1) * (h_ > 96)); L.贴(K, q); return L
def 转(q, f, m=None): m = q.M() if m is None else m & q.M(); u = rgb2lab(q.a[m][:, :3]); C = np.hypot(u[:, 1], u[:, 2]); h = np.radians(f(np.degrees(np.arctan2(u[:, 2], u[:, 1])) % 360, u[:, 0])); q.a[m, :3] = lab2rgb(np.stack([u[:, 0], C * np.cos(h), C * np.sin(h)], -1))
def 石头(K, q, m, v, b, air, k, dark, sat_, cut, keep=.84, off=0):
    """带空气的崖。空气的颜色随深浅换：air(y) → (L,C,h)。每条夹层里颜色是一整条的，不是渐变。"""
    T = table(0, 1., dark, .9).astype(float); i = clean(tone(np.clip(v, 0, .999), NV), 1, m); row = np.floor((K.YY + (K.NZ(120, 30, 3) - .5) * 30) / 26) * 26 + 13; yy = row[m]; u, inv = np.unique(yy, return_inverse=True); A = np.array([lch(*air(t)) for t in u], float)[inv]
    c = rgb2lab(T[b[m], i[m]] * (1 - k) + A * k); C = np.hypot(c[:, 1], c[:, 2]) * sat_; h = np.degrees(np.arctan2(c[:, 2], c[:, 1])) % 360; t = 色相(np.array(cut(u)))[inv] + off
    h = h + (np.clip(t + (h - 112) * .45, h, 150) - h) * np.clip((keep - c[:, 0]) / .07, 0, 1) * np.clip((h - 60) / 25, 0, 1); h = np.radians(h); q.a[m, :3] = lab2rgb(np.stack([c[:, 0], C * np.cos(h), C * np.sin(h)], -1)); q.a[m, 3] = 255
def 崖(K, q, vy, 片, sd, air, k, v0, lit, th, dark=.19, a=7, b=3, w=22, keep=.84, tx=.8, off=0, 面=0):
    """片=[(左边的线或 None, 右边的线或 None)]：一片崖从哪条线到哪条线，朝亮缝的边亮。边一凸一凹，硬的夹层探出来。"""
    h, bb = K.CH, bands(q, sd + 3, th, 3.); hard = np.array([-1, 1.5, -2.5, 3, 0, 2])[bb]; m = np.zeros_like(K.XX, bool); D_ = np.full_like(K.XX, 99.); ys = np.arange(h) - K.MY + 0.; f1, f2 = K.FB(40, 34, sd + 5), K.NZ(14, 5, sd + 6)
    ln = lambda p, s_: (curve(ys, p) + (line1(h, 26, s_) - .5) * 2 * a + (line1(h, 6, s_ + 1) - .5) * 2 * b + (line1(h, 90, s_ + 2) - .5) * 2 * a)[:, None]
    for i, (l_, r_, *yy) in enumerate(片):
        lo = ln(l_, sd + 11 * i) + -hard if l_ else np.full_like(K.XX, -9e3); hi = ln(r_, sd + 11 * i + 5) + hard if r_ else np.full_like(K.XX, 9e3)
        z = (K.XX > lo) & (K.XX < hi)
        if yy: cw = np.median(hi - lo); u_ = (K.XX - (lo + hi) / 2) / cw; t = yy[0] + (line1(K.CW, 13, sd + 7 * i) - .5)[None] * 12 + np.interp(u_ * (-1)**i, [-.5, -.12, .06, .20, .34, .5], [.10, 0, .03, .20, .30, .62]) * cw + np.clip(np.abs(u_) - .36, 0, 1)**2 * cw * 3; z &= K.YY > t; D_ = np.where(z, np.minimum(D_, np.clip(K.YY - t, 0, 99) * 1.4), D_)
        m |= z; D_ = np.where(z, np.minimum(D_, np.minimum(K.XX - lo, hi - K.XX)), D_)
    if 面:
        import 件; T1, G1, D1 = 件.岩面(K, m, sd + 3, (46, 36), 8); g3 = K.NZ(14, 11, sd + 4); s_ = np.where(K.XX < 640, 1, -1); f1 = f1 + (T1 * .36 + G1 * s_ * .40) * 面; f1 = np.where((D1 < 1.3) & (g3 > .45), f1 - .55 * 面, f1)
    v = v0 + lit * np.exp(-D_ / w) + (f1 - .5) * .30 * tx + (f2 - .5) * .12 * tx - .05; 石头(K, q, m, v, bb, air, k, dark, 1., lambda u: 主y(u, vy), keep, off); return m
def 丛(L, spots, pal, z, sd, sunx, d=.07, h=3, dl=0.):
    """崖上的叶丛：先一道石台，再叶子。颜色照深浅换。"""
    for i, (x0, x1, y, hh, n) in enumerate(spots):
        K, q = L.窗(x0 - 40, y - hh * 2 - 30, x1 + 40, y + n * 1.4 + 40); K.shelf(q, x0 - 9, x1 + 9, y + 1, int(x0 * 3 + y) % 9973, d, h); t = 色相(主y(y, L.vy)) - 126; g = 插(主y(y, L.vy), (900, .04), (1800, 0.), (2200, -.05), (2700, -.07))
        K.far_bush(q, [(x0, x1, y, hh, n)], [lch(np.clip(a + g + dl - 插(主y(y, L.vy), (600, .05), (1500, .05), (1850, 0.)), .1, .95), b, np.clip(c + t * .8, 90, 164)) for a, b, c in pal], z, sd + i * 7, sunx(y)); L.贴(K, q)
def 排(sd, x0s, ys, w, hh, n):
    """顺着崖往下，一处一处挑地方长叶子：大小、远近都不一样，留空。x0s(y,r) 给出这一处的左右界。"""
    r = np.random.RandomState(sd); y = ys[0]; o = []
    while y < ys[1]: a, b = x0s(y, r); W = min(r.uniform(*w) * r.choice([.6, 1, 1.35]), b - a); c = r.uniform(a, max(a + 1, b - W)); o.append((int(c), int(c + W), int(y), int(r.uniform(*hh) * (.6 + .4 * W / w[1])), int(r.uniform(*n)))); y += r.uniform(.35, 1.25) * ys[2]
    return o
def 疏(sp, y0, sd):
    """y0 往下（沟底看得见的那一段）的叶台：隔一个留一个；留下的有大有小，有的几乎不垂、有的垂得很长。"""
    r = np.random.RandomState(sd); o = []; k = 0
    for x0, x1, y, h, n in sorted(sp, key=lambda t: t[2]):
        if y < y0: o.append((x0, x1, y, h, n)); continue
        k += 1
        if k % 2: g, t = ((.55, .25), (1.25, 1.7), (.8, .9), (.42, 2.1))[(k // 2 + sd) % 4]; c = (x0 + x1) / 2 + r.uniform(-8, 8); w = (x1 - x0) * g; o.append((int(c - w / 2), int(c + w / 2), y, max(3, int(h * (.5 + .5 * g))), int(max(8, n * t))))
    return o
def 小屋(L, x, y, kind, sd, pal, s=1., 灯=0):
    """很远的沙漠民居，六种。都有一道石台接着崖，不悬着：贴 = 半截嵌在崖里的平顶；挤 = 两三间挤在一起、一高一低；塔 = 带风塔的；棚 = 石台上一张席棚；洞 = 崖里凿的一排窗；灯 = 只看见一盏灯。
    x,y 是石台中间；s 大小；朝亮缝那边亮，另一边暗，屋顶一线亮，屋檐底下一线影。"""
    K, q = L.窗(x - 60, y - 60, x + 60, y + 50); X, Y = K.XX, K.YY; r = np.random.RandomState(sd); d = 1 if x < 400 else -1; F = [lch(*c) for c in ((.60, .15, 52), (.86, .11, 80))]
    def b(x0, y0, x1, y1, c): q.put((X >= round(x0)) & (X <= round(x1)) & (Y >= round(y0)) & (Y <= round(y1)), c if isinstance(c, tuple) or hasattr(c, 'dtype') else pal[c])
    def 间(cx, w, h, yb=y, win=1, door=1):
        x0, x1 = cx - w / 2, cx + w / 2; t = (Y >= round(yb - h)) & (Y <= yb); lean = (yb - Y) * .07; m = t & (X >= x0 + lean) & (X <= x1 - lean); q.put(m, pal[1]); e = (X - cx) * d; q.put(m & (e > w * (.05 + .1 * r.rand())), pal[2]); q.put(m & (Y == round(yb - h) + 1), pal[1]); b(x0 - 1, yb - h, x1 + 1, yb - h, 3); q.put(m & (e < -w / 2 + 2 + (yb - Y) * .07), pal[0]) if w > 9 else 0
        if door: c = cx + d * w * r.uniform(-.2, .15); b(c, yb - min(5, h - 3), c + 2 * s, yb, 0)
        if win: c = cx + d * w * .30; b(c, yb - h + 3, c + 1, yb - h + 4, F[1] if 灯 else 0)
    def 台(x0, x1, yy=y): n = line1(K.CW, 7, sd)[None]; m = (X >= x0) & (X <= x1) & (Y > yy) & (Y < yy + 2 + n * 5 * np.clip(np.minimum(X - x0, x1 - X) / 5, .15, 1)); q.put(m, pal[0]); q.put(m & (Y == yy + 1), pal[2])
    def 梯_(cx, y0, y1): [b(cx + o, y0, cx + o, y1, 0) for o in (0, 3)]; [b(cx + 1, yy, cx + 2, yy, 0) for yy in range(int(y0) + 1, int(y1), 3)]
    if kind == '贴': w = 21 * s; 台(x - w * .75, x + w * .8); 间(x, w, 9 * s); 间(x - d * w * .42, w * .5, 13 * s, win=0, door=0); [b(x + d * (w * .1 + i * 3), y - 9 * s - 2 - i % 2, x + d * (w * .1 + i * 3) + 1, y - 9 * s - 1, 0) for i in range(3)]      # 顶上几只罐子
    elif kind == '挤': 台(x - 22 * s, x + 23 * s); 间(x - 9 * s, 14 * s, 15 * s, win=1, door=0); 间(x + 3 * s, 13 * s, 9 * s); 间(x + 14 * s, 10 * s, 6 * s, win=0); 间(x - 8 * s, 8 * s, 6 * s, y - 15 * s, 0, 0); 梯_(x + 1, y - 15 * s, y - 9 * s)
    elif kind == '塔': 台(x - 14 * s, x + 15 * s); 间(x + d * 7 * s, 14 * s, 8 * s); 间(x - d * 4 * s, 8 * s, 25 * s, win=0, door=0); [b(x - d * 4 * s + o, y - 23 * s, x - d * 4 * s + o, y - 19 * s, 0) for o in (-1.6 * s, 1.4 * s)]
    elif kind == '棚': 台(x - 19 * s, x + 19 * s); [q.put(K.line([(x + a, y), (x + a * .9, y - 10 * s)]), pal[0]) for a in (-14 * s, 1, 14 * s)]; f = y - 10 * s + np.abs(X - x) * .07 + (line1(K.CW, 5, sd)[None] - .5) * 2; m = (np.abs(X - x) < 17 * s) & (Y >= np.round(f)) & (Y < f + 2.6); q.put(m, pal[1]); q.put(m & (Y == np.round(f)), pal[3]); [q.put(((X - x - a) / 2.4)**2 + ((Y - y + 2) / 3.)**2 < 1, pal[0]) for a in (-9 * s, -5 * s, 8 * s)]; b(x + 3, y - 9 * s, x + 7, y - 4 * s, 2)
    elif kind == '洞':
        for i, (dx, dy, w, h) in enumerate(((-11, -3, 4, 5), (-3, -6, 3, 4), (4, 0, 4, 6), (12, -4, 3, 4), (1, 9, 3, 4))): b(x + dx * s - 1, y + dy - h - 1, x + dx * s + w, y + dy - h - 1, 2); b(x + dx * s, y + dy - h, x + dx * s + w - 1, y + dy, 0); b(x + dx * s - 1, y + dy + 1, x + dx * s + w, y + dy + 1, 3); (i == 灯) and b(x + dx * s + 1, y + dy - 2, x + dx * s + w - 2, y + dy, F[1])
        台(x - 6, x + 22 * s, y + 1)
    elif kind == '灯': 台(x - 6, x + 6); b(x - 2, y - 6, x + 2, y, 0); b(x - 1, y - 4, x + 1, y, F[0]); b(x, y - 3, x, y - 1, F[1])
    L.贴(K, q)
def 线(L, pts, c, sag=0, flags=0, sd=1):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; K, q = L.窗(min(xs) - 8, min(ys) - 8, max(xs) + 8, max(ys) + sag + 20); (x0, y0), (x1, y1) = pts[0], pts[-1]; f = lambda t: (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)); q.put(K.line([f(t) for t in np.linspace(0, 1, 40)]), lch(*c)); L.贴(K, q); return f
def 远桥(L, a, b, sag, c0, c1):
    """横过去的一座小绳桥。"""
    f = 线(L, [a, b], c0, sag); g = 线(L, [(a[0], a[1] - 7), (b[0], b[1] - 7)], c0, sag + 1); K, q = L.窗(a[0] - 4, min(a[1], b[1]) - 12, b[0] + 4, max(a[1], b[1]) + sag + 8)
    for i, t in enumerate(np.linspace(0, 1, int((b[0] - a[0]) / 3))): x, y = f(t); q.put((np.abs(K.XX - round(x)) < 1.1) & (np.abs(K.YY - round(y) - (i % 7 == 3)) < 1), lch(*(c1 if i % 5 else c0))); (i % 5 == 0) and q.put(K.line([(x, y), g(t)]), lch(*c0))
    L.贴(K, q)
def 二():
    v, vy = .30, .35; S = 大小(v, vy); K = 布(*S); L = 层('2_远崖', v, vy, *S); q = K.Q(''); air = lambda ly: 插(主y(ly, vy), (500, (.87, .074, 90)), (1100, (.79, .090, 108)), (1500, (.765, .092, 114)), (1832, (.80, .096, 115)), (2195, (.62, .078, 142)), (2700, (.55, .070, 142)))
    左 = [(-20, 196), (120, 214), (260, 236), (380, 226), (480, 262), (559, 259), (634, 287), (694, 271), (764, 295), (899, 309), (1290, 330)]; 右 = [(-20, 640), (150, 610), (300, 596), (420, 566), (560, 580), (690, 530), (800, 506), (900, 500), (1290, 500)]
    崖(K, q, vy, [(None, 左), (右, None), ([(560, 352), (760, 350), (900, 346), (1290, 340)], [(560, 366), (760, 384), (900, 392), (1290, 400)], 770)], 21, air, .84, .40, .30, (5, 14), keep=.88); L.贴(K, q); s_ = lambda y: 330 + (y < 0)
    sp = [(253, 297, 668, 4, 22), (199, 283, 746, 7, 40), (275, 305, 800, 3, 12)] + 排(5, lambda y, r: (np.interp(y, *zip(*左)) - r.choice([30, 90, 150]), np.interp(y, *zip(*左)) + 8), (20, 640, 64), (24, 80), (3, 8), (10, 40)) + 排(6, lambda y, r: (np.interp(y, *zip(*右)) - 8, np.interp(y, *zip(*右)) + r.choice([50, 110, 220])), (40, 1180, 60), (16, 120), (3, 10), (6, 56)) + 排(8, lambda y, r: (180, 300), (830, 1200, 60), (24, 70), (3, 7), (10, 36))
    丛(L, sp, ((.60, .072, 142), (.67, .080, 132), (.74, .088, 124), (.85, .088, 113)), 2.5, 41, lambda y: 330)
    P_ = [lch(*c) for c in ((.46, .060, 88), (.64, .072, 84), (.74, .076, 88), (.92, .068, 98))]
    for x, y, k, sz, d_ in ((222, 424, '挤', 1.05, 0), (180, 250, '塔', .95, 0), (238, 722, '贴', .85, 1), (170, 590, '洞', .8, 2), (640, 474, '挤', .8, 1), (612, 300, '棚', .8, 0), (560, 742, '灯', 1, 0)): 小屋(L, x, y, k, x, P_, sz, d_)
    远桥(L, (238, 556), (580, 566), 26, (.58, .066, 110), (.66, .070, 104)); return L
def 三():
    v, vy = .45, .55; S = 大小(v, vy); K = 布(*S); L = 层('3_中崖', v, vy, *S); q = K.Q(''); air = lambda ly: 插(主y(ly, vy), (500, (.68, .080, 84)), (1100, (.60, .088, 110)), (1500, (.56, .088, 118)), (1832, (.585, .092, 126)), (2195, (.42, .066, 153)), (2700, (.36, .060, 150)))
    左 = [(-20, 96), (200, 120), (420, 160), (560, 132), (700, 172), (800, 156), (898, 192), (963, 224), (1023, 182), (1073, 194), (1133, 226), (1238, 248), (1500, 262), (1900, 262)]; 右 = [(-20, 960), (200, 940), (420, 886), (600, 900), (760, 838), (900, 822), (1040, 786), (1200, 770), (1400, 742), (1900, 730)]
    柱 = ([(700, 410), (898, 418), (1003, 404), (1083, 414), (1153, 396), (1238, 384), (1500, 372), (1900, 360)], [(700, 424), (900, 446), (1050, 452), (1150, 462), (1300, 470), (1500, 476), (1900, 480)], 806)
    柱2 = ([(100, 610), (500, 604), (800, 600)], [(100, 640), (500, 646), (800, 660)], 1180)
    崖(K, q, vy, [(None, 左), (右, None), 柱, 柱2], 23, air, .80, .30, .32, (5, 13)); L.贴(K, q); 叶色 = ((.36, .062, 150), (.44, .074, 141), (.53, .086, 130), (.72, .096, 114))
    sp = [(98, 224, 1055, 9, 50), (182, 218, 1003, 4, 18), (168, 248, 1155, 8, 36), (424, 480, 1061, 9, 58), (376, 420, 1149, 9, 44), (438, 470, 1216, 6, 22), (400, 432, 884, 6, 30)] + 排(15, lambda y, r: (np.interp(y, *zip(*左)) - r.choice([50, 130]), np.interp(y, *zip(*左)) + 12), (60, 960, 74), (40, 130), (5, 11), (16, 62)) + 排(16, lambda y, r: (np.interp(y, *zip(*右)) - 12, np.interp(y, *zip(*右)) + r.choice([60, 140, 240])), (60, 1900, 62), (40, 130), (5, 11), (16, 62)) + 排(18, lambda y, r: (150, 256), (1230, 1900, 80), (40, 100), (5, 10), (16, 50)) + 排(19, lambda y, r: ((362, 420), (430, 492))[r.randint(2)], (1290, 1900, 110), (26, 60), (5, 10), (16, 50))
    sp = 疏(sp, 1110, 1)
    丛(L, sp, 叶色, 3.7, 43, lambda y: 330 + .273 * 640, .085, 4)
    P_ = [lch(*c) for c in ((.33, .050, 84), (.48, .064, 80), (.60, .072, 84), (.88, .074, 96))]
    for x, y, k, sz, d_ in ((96, 652, '塔', 1.35, 0), (936, 700, '贴', 1.5, 1), (866, 1010, '洞', 1.2, 0)): 小屋(L, x, y, k, x + 3, P_, sz, d_)
    线(L, [(170 - 14, 933 - 3), (468, 933 - 5)], (.42, .06, 124), 74); 线(L, [(150, 716), (880, 660)], (.46, .062, 116), 96); 远桥(L, (168, 806), (420, 818), 22, (.36, .056, 118), (.48, .066, 104))
    for x0, y0, xs in ((0, 895, ((136, 90), (150, 116), (164, 96), (218, 60), (390, 50), (406, 78), (420, 60))), (0, 560, ((60, 90), (84, 130), (112, 70), (126, 100))), (0, 700, ((850, 90), (872, 140), (892, 76), (920, 110))), (0, 1010, ((780, 60), (800, 100), (826, 70)))):
        a, b = min(x for x, _ in xs), max(x for x, _ in xs); K, q = L.窗(a - 30, y0 - 10, b + 30, y0 + 190); y = K.Ye(43 + y0); [y.vine(x, y0, n + 30, (3, 4.6), 1.3, 5, bud=0.) for x, n in xs]; lm = np.exp(-(np.abs(K.XX - 480) / 230)); y.out(q, .30 + .44 * lm, sun=480, rim=.07, stem=(.40, .06, 126), air=lch(*air(y0 + 60)), k=.22); L.贴(K, q)
    豆架(L, 1400, [(392, 1262, 2, .62), (408, 1226, -3, .93), (425, 1246, 3, .74), (444, 1214, 1, 1.), (462, 1272, -4, .5)], [(1316, 2), (1278, 3)], 77, lambda K: .30 + .44 * np.exp(-(np.abs(K.XX - 480) / 230)), None)
    return L
def 豆架(L, y0, 杆, 绳, sd, lit, air):
    """沟底人家的豆架：几根竿子插在地里，高矮不一、有点歪，两道横绳扎着，豆藤从底下爬上去，有的爬到顶、有的才爬一半。"""
    a, b = min(p[0] for p in 杆), max(p[0] for p in 杆); K, q = L.窗(a - 30, min(p[1] for p in 杆) - 20, b + 30, y0 + 4); y = K.Ye(sd); r = y.r; C = [lch(*c) for c in ((.25, .040, 112), (.36, .052, 108), (.66, .078, 106))]; 上 = lambda p, t: (p[0] + p[2] * t, y0 + (p[1] - y0) * t)
    for i, p in enumerate(杆): z = K.line([上(p, 0), 上(p, 1)], 2); q.put(z, C[1]); q.put(z & ~shift(z, -1, 0, False), C[0])
    for h, s_ in 绳: P_ = [上(p, np.clip((y0 - h) / (y0 - p[1]), 0, 1)) for p in 杆]; [q.put(K.line([(u[0] + (v[0] - u[0]) * t, u[1] + (v[1] - u[1]) * t + s_ * 4 * t * (1 - t)) for t in np.linspace(0, 1, 9)]), C[2 if k % 2 else 1]) for k, (u, v) in enumerate(zip(P_, P_[1:])) if (y0 - u[1]) > (y0 - h) * .9 and (y0 - v[1]) > (y0 - h) * .9]
    for p in 杆:
        t = 0.
        while t < p[3]:
            x, yy = 上(p, t); z = r.uniform(3.2, 5.) * (1.1 - .45 * t); r.rand() < .84 and y.leaf(x + r.choice([-1, 1]) * z * r.uniform(.3, 1.), yy, z, r.normal(0, .6), 0 if r.rand() < .7 else 1); t += r.uniform(.022, .05)
        for _ in range(int(r.randint(1, 4))): x, yy = 上(p, r.uniform(.3, .9) * p[3]); q.put(K.line([(x + 3, yy), (x + 4, yy + r.randint(5, 9))]), C[2])      # 豆荚
    K.calm(y, q, np.clip(lit(K) + .1, 0, 1), 480, .44, .30, hi=.70); L.贴(K, q)
def 根(L, pts, w, sd, pal, sun=1):
    """一条粗树根：中间圆、两边暗，朝光一边一条断断续续的亮边，表皮有顺着走的纹。pts=[(x,y,粗)…]"""
    p = np.array(pts, float); n = int(np.hypot(*np.diff(p[:, :2], axis=0).T).sum() / 1.2) + 2; t = np.linspace(0, len(p) - 1, n); from_ = lambda k: curve(t, [(i, a) for i, a in enumerate(p[:, k])]); x, y, r = from_(0), from_(1), from_(2) * w; g = line1(n, 14, sd); k_ = min(w * 1.5, 13); x = x + (line1(n, 26, sd + 1) - .5) * 5 + (line1(n, 58, sd + 2) - .5) * k_; y = y + (line1(n, 47, sd + 3) - .5) * k_ * .8; r = r * (.66 + .40 * g + .50 * np.clip(line1(n, 21, sd + 4) - .52, 0, 1) * 2)      # 有粗有细、有疙瘩
    K, q = L.窗(x.min() - r.max() - 6, y.min() - r.max() - 6, x.max() + r.max() + 6, y.max() + r.max() + 6); H, W = K.XX.shape; best = np.full((H, W), 9.); side = np.zeros((H, W)); pos = np.zeros((H, W))
    dx, dy = np.gradient(x), np.gradient(y); L_ = np.hypot(dx, dy) + 1e-6
    for i in range(n):
        R = int(r[i]) + 2; cx, cy = int(round(x[i])) - K.x0, int(round(y[i])) - K.y0; s = (slice(max(cy - R, 0), cy + R + 1), slice(max(cx - R, 0), cx + R + 1)); u, v_ = K.XX[s] - x[i], K.YY[s] - y[i]; d = np.hypot(u, v_) / max(r[i], .6); z = d < best[s]; best[s][z] = d[z]; side[s][z] = ((u * -dy[i] + v_ * dx[i]) / L_[i] / max(r[i], .6))[z]; pos[s][z] = i
    m = best <= 1; f = np.where(pos * 0 + 1, side, 0); lx = np.interp(pos, np.arange(n), -dy / L_); ly = np.interp(pos, np.arange(n), dx / L_); c = f * (lx * sun * .8 - ly * .6); grain = noise(n + 2, 41, 16, 3.2, sd + 5)[np.clip(((f + 1) * 20), 0, 40).astype(int), np.clip(pos, 0, n - 1).astype(int)]
    v = .42 + c * .34 - np.clip(best - .55, 0, 1) * .30 + (grain - .5) * .55; N_ = len(pal) - 1; q.idx(m, clean(tone(np.clip(v, 0, .999), N_), 1, m), pal[:N_]); e = m & (~K.shift(m, -sun, 0, False) | ~K.shift(m, 0, 1, False)) & (c > .1) & (K.NZ(9, 9, sd + 8) > .40); q.put(e, pal[-1]); L.贴(K, q); return m
def 四():
    v, vy = .70, .80; S = 大小(v, vy); K = 布(*S); L = 层('4_近崖', v, vy, *S); q = K.Q(''); air = lambda ly: 插(主y(ly, vy), (500, (.50, .064, 72)), (1100, (.43, .066, 116)), (1832, (.36, .062, 148)), (2195, (.33, .050, 140)), (2700, (.28, .044, 140)))
    左 = [(-20, 26), (300, 40), (600, 60), (800, 44), (960, 84), (1100, 58), (1240, 92), (1323, 119), (1388, 97), (1448, 67), (1508, 77), (1568, 121), (1598, 149), (1663, 175), (1900, 140), (2700, 150)]; 右 = [(-20, 1360), (300, 1340), (600, 1310), (800, 1330), (1000, 1262), (1200, 1290), (1400, 1230), (1600, 1216), (1900, 1190), (2700, 1190)]
    台 = ([(1200, 380), (1500, 352), (1900, 330), (2700, 330)], [(1200, 430), (1500, 470), (1900, 510), (2700, 520)], 1640); 台2 = ([(1200, 720), (1500, 672), (1640, 664), (1900, 652), (2700, 640)], [(1200, 780), (1500, 776), (1640, 752), (1900, 762), (2700, 770)], 1512)
    崖(K, q, vy, [(None, 左), (右, None), 台, 台2], 25, air, .72, .15, .30, (6, 15), .18, tx=.9, off=4, 面=2.2); L.贴(K, q)
    皮 = [lch(*c) for c in ((.20, .028, 120), (.25, .034, 116), (.30, .042, 112), (.37, .050, 110), (.45, .058, 110), (.66, .080, 112))]
    for i, (p, w_) in enumerate((([(520, -20, 1.1), (548, 300, 1), (560, 700, .9), (572, 860, .8), (566, 1010, .8), (580, 1180, .55), (574, 1290, .3), (580, 1370, .12)], 6), ([(556, 660, .8), (590, 800, .7), (596, 960, .6), (610, 1100, .4), (606, 1190, .15)], 4), ([(1064, -20, 1), (1050, 420, 1), (1030, 760, .9), (1022, 1000, .8), (1034, 1180, .6), (1024, 1330, .45), (1030, 1470, .25), (1028, 1540, .1)], 6), ([(1330, 1010, 1), (1262, 1120, .9), (1214, 1250, .7), (1200, 1400, .5), (1206, 1500, .2)], 8))): 根(L, p, w_, 61 + i * 9, 皮, 1 if p[0][0] < 860 else -1)
    for i, (x, y, n, z) in enumerate(((566, 700, 120, 6), (572, 930, 150, 6), (590, 830, 110, 5), (1040, 560, 160, 6), (1024, 830, 120, 6), (1030, 1090, 170, 6), (1218, 1210, 100, 6))):      # 根上缠着藤，不是一根光棍
        K, q = L.窗(x - 40, y - 12, x + 40, y + n + 30); Y_ = K.Ye(300 + i * 3); [Y_.vine(x + d, y + abs(d), n * f, (z * .7, z), 1.1, 5, bud=.05) for d, f in ((0, 1), (-7, .55), (8, .7))]; Y_.out(q, .30 + .30 * np.exp(-np.abs(K.XX - 670) / 400), sun=670 if x < 670 else 700, rim=.08, stem=(.22, .03, 110), air=lch(*air(y)), k=.10); L.贴(K, q)
    sp = [(728, 786, 1524, 12, 34), (782, 842, 1546, 10, 50), (33, 121, 1524, 10, 44), (97, 185, 1608, 9, 26)] + 排(25, lambda y, r: (np.interp(y, *zip(*左)) - r.choice([60, 110]), np.interp(y, *zip(*左)) + 16), (100, 1420, 96), (56, 150), (7, 13), (20, 70)) + 排(26, lambda y, r: (np.interp(y, *zip(*右)) - 14, np.interp(y, *zip(*右)) + r.choice([80, 160])), (100, 2600, 84), (56, 150), (7, 13), (20, 74)) + 排(28, lambda y, r: ((300, 420), (430, 540))[r.randint(2)], (1700, 2600, 120), (40, 110), (7, 12), (18, 60)) + 排(29, lambda y, r: ((676, 770), (780, 880))[r.randint(2)], (1560, 2600, 120), (40, 110), (7, 12), (18, 60)) + 排(27, lambda y, r: (20, 180), (1720, 2600, 100), (60, 130), (7, 12), (18, 56))
    sp = 疏(sp, 1560, 2)
    丛(L, sp, ((.25, .046, 158), (.33, .058, 149), (.43, .074, 136), (.62, .092, 116)), 4.8, 47, lambda y: 330 + .523 * 640, .08, 5); return L
def 出图():
    import concurrent.futures as F; OUT.mkdir(parents=True, exist_ok=True)
    with F.ProcessPoolExecutor(4) as ex: R = list(ex.map(_一层, range(4)))
    return R
def 去飘(L, 最多=4000):
    """不挨着崖的叶子团删掉：一团只要跟石头不相连、又不大，就是悬在半空的。"""
    from collections import deque
    M = L.a[..., 3] > 0; H, W_ = M.shape; seen = np.zeros(M.shape, bool)
    for i, j in zip(*np.nonzero(M)):
        if seen[i, j]: continue
        Q = deque([(i, j)]); seen[i, j] = True; P_ = []
        while Q:
            a, c = Q.popleft(); P_.append((a, c))
            for u in range(max(a - 1, 0), min(a + 2, H)):
                for w in range(max(c - 1, 0), min(c + 2, W_)):
                    if M[u, w] and not seen[u, w]: seen[u, w] = True; Q.append((u, w))
        if len(P_) < 最多: y, x = zip(*P_); L.a[y, x] = 0; len(P_) > 40 and print('  去掉', L.n, min(x) + L.x0, min(y) + L.y0, len(P_))
def _一层(i): L = (缝, 二, 三, 四)[i](); i == 3 and 去飘(L); np.savez_compressed(OUT / f'{i}.npz', a=L.a, m=np.array([L.n, L.v, L.vy, L.x0, L.y0], object)); return L.n, L.a.shape
def 取():
    R = []
    for i in range(4): z = np.load(OUT / f'{i}.npz', allow_pickle=True); n, v, vy, x0, y0 = z['m']; L = 层(n, v, vy, x0, y0, z['a'].shape[1], z['a'].shape[0]); L.a = z['a']; R.append(L)
    return R
if __name__ == '__main__': print(出图()); R = 取(); save(表(R, (1000, 1213, 1427, 1640, 1853, 2067, 2280), (1040, 1297, 1553, 1810)), OUT / '看.png')
