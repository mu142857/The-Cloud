"""坡上的土墙平顶屋（桥西坡.py 用）：正面，墙脚宽一点，边角让风磨圆，墙皮一块一块掉色，顶上勾亮。每间单独给尺寸，不套模子。"""
import math; from 新土 import *
def mud(B, L, air, haze, sd):
    """L 里从后往前画。一间 = dict(x, w, t 顶, b 脚, c=(亮,彩,色相), 窗=[(dx,dy,w,h)], 门=(dx,w,h), 顶=[...], 椽=(dx0,dx1), 塔=窄缝风口)"""
    X, Y = B.X.astype(float), B.Y.astype(float); C1, C2 = [KG.lab2rgb(haze(KG.rgb2lab(np.array([q])[..., :3].astype(np.uint8)), air * .6))[0] for q in (RIM, RIM2)]
    def paint(m, lab_): B.a[m, :3] = KG.lab2rgb(np.clip(haze(lab_, air), [.1, -1, -1], [.95, 1, 1]))[m]; B.a[m, 3] = 255
    def flat(m, l, c, h): lab = np.zeros(X.shape + (3,)); lab[..., 0] = l; lab[..., 1] = c * math.cos(math.radians(h)); lab[..., 2] = c * math.sin(math.radians(h)); paint(m, lab)
    def rim(m, k=0, thin=.0): e = m & ~np.roll(m, 1, 0); B.put(e & (bn(X, Y, 13, 4, sd + k) > -.62 + thin), C2); B.put(e & (bn(X, Y, 9, 4, sd + k + 1) > .05 + thin), C1)
    def cast(m, n=3, s=.06): z = np.zeros(m.shape, bool); [z.__ior__(np.roll(np.roll(m, i, 1), i // 2, 0)) for i in range(1, n + 1)]; z &= ~m & (B.a[..., 3] > 0); l = KG.rgb2lab(B.a[z][:, :3]); l[:, 0] -= s * (1 - air); B.a[z, :3] = KG.lab2rgb(l)
    for i, H in enumerate(L):
        x, w, t, b = H['x'], H['w'], H['t'], H['b']; l0, c0, h0 = H['c']; s = sd + 37 * i; r = np.random.default_rng(s); hh = b - t; lean = H.get('斜', .035); ed = lambda k: .9 * wave(Y, 19, s + k) + .5 * wave(Y, 6, s + k + 1)
        dy = Y - t; xl = x - lean * dy + ed(1) + 1.8 * np.exp(-np.maximum(dy, 0) / 1.6); xr = x + w + lean * dy + ed(3) - 1.8 * np.exp(-np.maximum(dy, 0) / 1.6); dip = 1.1 * bn(X, 0 * Y, 21, 9, s + 5) + .5 * bn(X, 0 * Y, 6, 9, s + 6) + (1.5 if H.get('角') else 0) * ((X > x + 5) & (X < x + w - 5)); m = (X >= xl) & (X < xr) & (Y >= np.round(t + dip)) & (Y < b)
        g0 = B.a[..., 3] > 0; tp_ = np.where(g0.any(0), g0.argmax(0), B.h) + B.y0; ap = np.clip(np.minimum(X - x + 9, x + w + 9 - X) / 9, 0, 1); z = (X > x - 9) & (X < x + w + 9) & (Y >= b - 3 + 9 * (1 - ap) ** 1.5 + 1.2 * bn(X, 0 * Y, 7, 9, s + 20)) & (Y < tp_[None] + 1) & ~g0      # 墙脚伸到坡外头的地方，底下垫上土
        if z.any() and H.get('垫', 1): src = np.clip(tp_[None] + 6 + 0 * Y, 0, B.h - 1).astype(int); xi = np.broadcast_to(np.arange(B.w), X.shape); B.a[z] = B.a[src, xi][z]; B.a[z, 3] = 255; e = z & ~np.roll(g0 | z, 1, 0) & (bn(X, Y, 9, 4, s + 21) > .2); B.put(e, C2)
        for q in H.get('顶', ()):                         # 先画屋顶上的东西，墙再盖住它们的脚
            k = q[0]; px = x + q[1]
            if k == '圆': rx, ry = q[2], q[3]; z = (((X + .5 - px) / rx) ** 2 + ((Y - t - 2) / ry) ** 2 < 1) & (Y < t + 3); u = (X - px) / rx * .7 + (Y - t) / ry * .5; flat(z, np.round((l0 + .05 - .11 * u + .03 * bn(X, Y, 9, 5, s + 8)) / .03) * .03, c0, h0); rim(z, i)
            if k == '管':
                for j, (o, g, wd) in enumerate(q[2]): z = (np.abs(X + .5 - px - o) < wd / 2) & (Y >= t - g) & (Y < t + 3); flat(z, .47 - .05 * (X > px + o), .085, 42); z2 = (np.abs(X + .5 - px - o) < wd / 2 + 1) & (Y >= t - g - 2) & (Y < t - g); flat(z2, .60, .08, 48); rim(z2, i + j, -.4)
            if k == '罐': [(lambda z: (flat(z, .50 - .06 * (X > px + o + 1), .08, 44), rim(z, i, -.4)))((((X + .5 - px - o) / g) ** 2 + ((Y - t + g) / (g * 1.25)) ** 2 < 1)) for o, g in q[2]]
            if k == '棚': wd, g = q[2], q[3]; [flat((np.abs(X + .5 - px - o) < .8) & (Y >= t - g) & (Y < t + 2), .33, .04, 40) for o in (1, wd - 1)]; y_ = t - g + 1.6 * np.sin(np.clip((X - px) / wd, 0, 1) * math.pi) + .7 * bn(X, 0 * Y, 5, 9, s); z = (X >= px - 2) & (X < px + wd + 2) & (Y >= y_) & (Y < y_ + 3.4 + 1.2 * bn(X, 0 * Y, 4, 9, s + 1)); flat(z, .56 + .06 * bn(X, Y, 4, 2, s + 2), .06, 62); rim(z, i, -.2)
            if k == '绳': wd, g = q[2], q[3]; [flat((np.abs(X + .5 - px - o) < .8) & (Y >= t - g) & (Y < t + 2), .34, .04, 40) for o in (0, wd)]; ln = lambda u: t - g + 1 + 3.2 * np.sin(np.clip(u, 0, 1) * math.pi); u = (X + .5 - px) / wd; flat((u > 0) & (u < 1) & (np.abs(Y + .5 - ln(u)) < .5), .36, .03, 40); [flat((X >= px + a_) & (X < px + a_ + b_) & (Y >= ln(u)) & (Y < ln(u) + h_ + .8 * bn(X, 0 * Y, 4, 9, s + 3)), l_ - .05 * (np.mod(X - px - a_, 4) < 1.2), c_, hu) for a_, b_, h_, l_, c_, hu in q[4]]
        if H.get('塔'):                                   # 矮风塔：上半截开几道窄风口
            y0, n = H['塔']; 
        cast(m); u = (X - x) / w; p = np.sign(bn(X, Y, 17, 8, s + 9)) * np.minimum(np.abs(bn(X, Y, 17, 8, s + 9)), 1); v = l0 + .045 * (u < .16 + .05 * bn(X, Y, 5, 9, s + 10)) - .06 * (u > .86 + .04 * bn(X, Y, 5, 9, s + 11)) + .035 * p + .02 * bn(X, Y, 5, 2.4, s + 12) + .04 * np.exp(-np.maximum(dy, 0) / 5) - .035 * np.clip(1 - (b - Y) / 12, 0, 1); v = np.round(v / .028) * .028; hu = h0 + 7 * (bn(X, Y, 26, 11, s + 13) > .25) - 5 * (bn(X, Y, 19, 9, s + 14) > .4)
        lab = np.stack([v, c0 * np.cos(np.radians(hu)), c0 * np.sin(np.radians(hu))], -1); paint(m, lab); rim(m, i)
        chip = m & (bn(X, Y, 8, 3.2, s + 15) > .92 - .1 * (Y > b - 16)) & (dy > 5); flat(chip, l0 - .055 - .03 * (np.mod(Y, 3) < 1), c0 + .025, h0 - 8)      # 掉了皮，露出里头的土坯
        if H.get('椽'): [flat((X >= x + o) & (X < x + o + 2) & (Y >= t + 6 + round(r.uniform(-.6, .6))) & (Y < t + 8), .30, .04, 35) or flat((X >= x + o + 1) & (X < x + o + 3) & (Y >= t + 8) & (Y < t + 10 + r.integers(0, 2)) & m, l0 - .06, c0, h0) for o in np.cumsum(r.uniform(5, 9.5, 40)) + H['椽'][0] if o < H['椽'][1]]
        for dx, d_, ww, wh in H.get('窗', ()):
            a_, y_ = x + dx, t + d_; z = (X >= a_) & (X < a_ + ww) & (Y >= y_) & (Y < y_ + wh); flat(z, .235 + .05 * (Y - y_ > wh * .6), .035, 30); flat((X >= a_ - 1) & (X < a_ + ww + 1) & (Y >= y_ - 2) & (Y < y_), l0 - .10, c0, h0 - 6); flat((X >= a_ - (dx % 2)) & (X < a_ + ww + 1) & (Y >= y_ + wh) & (Y < y_ + wh + 1), l0 + .13, c0, h0 + 6)
        if H.get('塔'): y0, n = H['塔']; sw = (w - 6) / n; [flat((X >= x + 3 + j * sw + .5) & (X < x + 3 + (j + 1) * sw - 1.2) & (Y >= t + 5) & (Y < t + y0 - (j % 2)), .27, .04, 32) for j in range(n)]; z = (X >= x - 2) & (X < x + w + 2) & (Y >= t + y0 + 2) & (Y < t + y0 + 4); flat(z, .40, .05, 40); flat((X >= x - 4) & (X < x + w + 5) & (Y == t + y0 + 6), .30, .04, 38)
        if H.get('鸽'):                                   # 鸽子塔：一排排小洞，疏密不齐
            for j in range(4):
                for q in range(int((w - 8) / 6)):
                    if r.uniform() < .84: a_ = x + 5 + q * 6 + (j % 2) * 2; y_ = t + 9 + j * 7; flat((X >= a_) & (X < a_ + 3) & (Y >= y_) & (Y < y_ + 3) & ((X != a_) | (Y != y_)), .24, .035, 30); flat((X >= a_) & (X < a_ + 3) & (Y == y_ + 3), l0 + .10, c0, h0)
        if H.get('门'): dx, ww, wh = H['门']; z = (X >= x + dx) & (X < x + dx + ww) & (Y >= b - wh + 2.5 * ((X + .5 - x - dx - ww / 2) / (ww / 2)) ** 2) & (Y < b); flat(z, .24, .035, 30); z2 = z & (X < x + dx + ww * .55); H.get('帘') and flat(z2 & (Y < b - 3), *H['帘'])
RED, TAN, SAND, ROSE = (.500, .078, 40), (.560, .066, 54), (.615, .062, 62), (.545, .062, 34); CL_ = lambda *q: [(a, b, h, l, c, hu) for a, b, h, (l, c, hu) in q]; WH, PK, OC = (.80, .025, 70), (.66, .065, 28), (.66, .085, 66)
NEAR = [   # 后一，图里坐标；从后往前
    dict(x=214, w=40, t=160, b=222, c=ROSE, 窗=[(8, 14, 4, 6), (24, 16, 4, 5)], 顶=[('管', 30, [(0, 9, 4), (6, 5, 4)])]),
    dict(x=196, w=52, t=180, b=222, c=TAN, 角=1, 椽=(2, 46), 窗=[(9, 16, 5, 6)], 门=(32, 9, 17), 帘=(.58, .07, 30)), dict(x=246, w=27, t=191, b=222, c=RED, 窗=[(10, 10, 4, 5)], 顶=[('罐', 8, [(0, 3), (7, 2.4)])]),
    dict(x=300, w=33, t=98, b=182, c=ROSE, 塔=(20, 4), 斜=.02, 窗=[(20, 34, 5, 7)]),
    dict(x=326, w=42, t=124, b=182, c=SAND, 窗=[(7, 14, 5, 7), (25, 15, 5, 7)], 椽=(1, 36), 顶=[('绳', 6, 28, 13, CL_((4, 6, 8, WH), (12, 5, 6, PK), (19, 5, 9, WH)))]), dict(x=288, w=47, t=143, b=182, c=TAN, 角=1, 窗=[(30, 11, 5, 6)], 门=(10, 10, 19), 帘=(.62, .08, 60)),
    dict(x=374, w=48, t=106, b=165, c=RED, 窗=[(8, 15, 5, 7), (30, 13, 5, 7)], 顶=[('管', 12, [(0, 14, 4), (7, 9, 4)])]), dict(x=404, w=47, t=122, b=165, c=TAN, 角=1, 窗=[(10, 13, 6, 7)], 门=(28, 10, 20), 帘=(.60, .065, 28), 椽=(3, 42), 顶=[('棚', 18, 24, 11)]),
    dict(x=560, w=54, t=98, b=160, c=ROSE, 窗=[(9, 15, 5, 7), (22, 15, 5, 7), (42, 20, 4, 5)], 顶=[('管', 40, [(0, 12, 4), (6, 16, 4), (12, 8, 4)])]), dict(x=536, w=44, t=122, b=160, c=SAND, 椽=(3, 38), 窗=[(27, 12, 5, 6)], 门=(9, 9, 18), 帘=(.56, .08, 40)),
    dict(x=634, w=70, t=112, b=160, c=TAN, 窗=[(10, 13, 5, 7), (50, 13, 5, 7)], 顶=[('圆', 30, 19, 21)]), dict(x=596, w=50, t=131, b=160, c=RED, 角=1, 窗=[(10, 9, 5, 6), (31, 10, 4, 5)], 顶=[('罐', 8, [(0, 3), (7, 2.5), (15, 3.2)])]),
    dict(x=714, w=34, t=70, b=160, c=TAN, 塔=(21, 4), 斜=.02, 窗=[(8, 38, 5, 7), (20, 54, 5, 7)]), dict(x=690, w=40, t=122, b=160, c=ROSE, 窗=[(9, 11, 5, 6)], 门=(24, 9, 18)), dict(x=742, w=50, t=108, b=160, c=RED, 椽=(6, 44), 窗=[(14, 14, 5, 7), (32, 14, 5, 7)], 顶=[('绳', 10, 34, 12, CL_((5, 7, 7, OC), (16, 5, 9, WH), (24, 5, 6, WH)))]), dict(x=780, w=52, t=128, b=160, c=SAND, 角=1, 门=(12, 10, 19), 帘=(.55, .07, 32), 窗=[(33, 10, 5, 6)]),
    dict(x=858, w=39, t=46, b=160, c=SAND, 鸽=1, 斜=.05, 角=1, 窗=[(15, 52, 6, 9)]), dict(x=838, w=32, t=132, b=160, c=RED, 窗=[(12, 9, 5, 6)]),
    dict(x=916, w=62, t=104, b=160, c=RED, 窗=[(10, 14, 5, 7), (27, 14, 5, 7), (46, 22, 4, 5)], 顶=[('棚', 28, 28, 11)]), dict(x=894, w=36, t=127, b=160, c=TAN, 门=(12, 10, 18), 帘=(.64, .07, 64)),
    dict(x=992, w=74, t=104, b=160, c=TAN, 窗=[(12, 16, 5, 7), (52, 15, 5, 7)], 椽=(24, 52), 顶=[('罐', 6, [(0, 3.2), (8, 2.6)])]), dict(x=966, w=40, t=128, b=160, c=ROSE, 角=1, 窗=[(9, 10, 5, 6), (25, 11, 4, 5)]),
    dict(x=1062, w=48, t=124, b=160, c=SAND, 窗=[(30, 12, 5, 6)], 门=(11, 9, 18), 顶=[('圆', 22, 13, 13)]), dict(x=1098, w=30, t=138, b=160, c=RED, 窗=[(12, 8, 4, 5)])]
def far(ridge, sd=11):
    """后二：远，小，只剩块面和窗洞。顺着坡顶一簇一簇，簇和簇之间露天。"""
    r = np.random.default_rng(sd); L = []; G = [(258, 58, 1), (306, 60, 2), (384, 78, 3), (476, 60, 2), (548, 108, 4), (672, 84, 4), (770, 104, 3), (888, 96, 3), (998, 70, 2)]; CS = [RED, TAN, SAND, ROSE]; k = 0
    for gi, (x0, wd, n) in enumerate(G):
        big = []; sm_ = []; xs = np.linspace(0, wd - 22, n) + r.uniform(-3, 3, n)
        for j in range(n):
            w = int(r.integers(20, 32)); h = int(r.integers(26, 40) + 6 * (j == n // 2)); x = int(x0 + xs[j]); b = int(max(ridge(x), ridge(x + w))) + 6; wn = [(int(r.integers(4, 7)), int(r.integers(8, 11)), 3, 4), (int(r.integers(13, 17)), int(r.integers(8, 13)), 3, 4)][:int(r.integers(1, 3))]; d = dict(x=x, w=w, t=b - h, b=b, c=CS[k % 4], 窗=wn); k += 1 + int(r.integers(0, 2)); big.append(d)
        for x in np.arange(x0 + r.uniform(4, 12), x0 + wd, r.uniform(26, 38)): w = int(r.integers(17, 28)); h = int(r.integers(15, 21)); x = int(x); b = int(max(ridge(x), ridge(x + w))) + 9; sm_.append(dict(x=x, w=w, t=b - h, b=b, c=CS[k % 4], 窗=[(5, 6, 3, 3)] if k % 2 else (), 门=(w - 9, 5, 9) if k % 3 else None)); k += 1
        q = big[n // 2]
        if gi in (1, 6): q['顶'] = [('圆', q['w'] / 2, 9, 9)]
        elif gi == 4: q.update(w=17, t=q['t'] - 18, 塔=(11, 3), 窗=[(6, 24, 3, 4)], 斜=.02)
        elif gi in (2, 7): q['顶'] = [('管', 5, [(0, 9, 3), (5, 6, 3)])]
        elif gi in (3, 5): q['顶'] = [('棚', 4, 14, 7)]
        L += sorted(big, key=lambda d: d['b']) + sorted(sm_, key=lambda d: d['b'])
    return L
