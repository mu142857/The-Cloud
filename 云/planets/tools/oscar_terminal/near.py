"""前景里每层自己的东西（第九轮换上的）：过夜廊的帘子、柜台的单据架、候车厅窗边的大叶子、出发口的鞋架。都压暗，贴着镜头走，一屏里不到一秒就过去。"""
from .fit import *
from .shot3 import shoe
def fall_(c, x0, w, top, hem, m, l, seed, tie=None, pull=.5, n=6, slack=2):
    """一幅挂着的布。每一行单算左右两边在哪：杆上最宽，往下收；tie：在第几行被带子拢住；hem：下摆大概到哪。
    褶子跟着两边一起收，所以越往拢住的地方越密；每一褶自己有长短，下摆就不齐。返回这块布"""
    r = rng(seed, 7); Y = c.Y - top; H_ = hem - top; e = np.zeros(c.h)
    for y in range(c.h):
        v = y - top
        if tie: t = tie - top; e[y] = 0 if v < 0 else math.sin(min(1, v / t) * math.pi / 2) ** 2.2 if v <= t else 1 - .42 * (1 - math.exp(-(v - t) / 26))
        else: e[y] = .16 * min(1, max(0, v) / H_)
    sag = np.array([math.sin(y * .043 + seed) * 1.6 + math.sin(y * .101 + seed * 2) * .9 for y in range(c.h)]) * np.clip((np.arange(c.h) - top) / 30, 0, 1)
    a = np.round(x0 + e * w * .56 * pull * 2 * .5 + sag)[:, None]; b = np.round(x0 + w - e * w * .56 * (2 - pull * 2) * .5 + np.roll(sag, 17) * .8)[:, None]; u = (c.X - a) / np.maximum(1, b - a)
    ed = np.cumsum(r.uniform(.6, 1.5, n)); ed = np.concatenate([[0], ed / ed[-1]]); i = np.clip(np.searchsorted(ed, np.clip(u, 0, .999), "right") - 1, 0, n - 1); f = (u - ed[i]) / (ed[i + 1] - ed[i]); drop = r.integers(-6, 7, n) + np.linspace(0, r.uniform(-9, 9), n); low = hem + np.round(drop[i] + np.sin(np.clip(f, 0, 1) * math.pi) * 3)
    up = top + np.round(np.sin(np.clip(f, 0, 1) * math.pi) * slack); q = (u >= 0) & (u < 1) & (c.Y > up) & (c.Y < low); c.shade(np.roll(q, 5, 1) & ~q, -.6); c.put(q, m, l)
    lv = r.normal(0, .22, n); c.nx[q] = ((f - .5) * 1.6)[q]; c.l[q] += (np.where(f < .16, -1.0, np.where(f > .86, -.55, .3)) + lv[i])[q]; k = noise(c.h, c.w, 5, 34, seed + 3); c.l[q] += (np.round(k * 2) / 2 * .4)[q]
    c.shade(q & (c.Y > low - 5) & (c.Y < low - 2), .5); c.shade(q & (c.Y > low - 2), -.7); c.shade(q & (c.Y < top + 9), -.6)
    if tie: d = np.clip(1 - np.abs(c.Y - tie) / 15, 0, 1); c.l[q] -= (d * .6)[q]
    return q, a[:, 0], b[:, 0], [round(float(x0 + w * v)) for v in ed]
def bar(c, x0, x1, y, up=-6):
    """挂帘子的木杆：两头各有一根木吊，从顶上的梁里下来，杆子穿在吊脚的铁箍里，头上一粒木球。
    颜色比木廊的墙浅一截，上沿一道亮边，底下一道暗边：贴着哪面墙都看得出是一整根"""
    for x in (x0, x1): c.rect(x - 3, up, x + 4, y - 4, "wood", 3.0); c.shade(c.box(x - 3, up, x - 1, y - 4), 1.3); c.shade(c.box(x + 2, up, x + 4, y - 4), -1.4); c.shade(c.box(x, up, x + 1, y - 9), -.5)
    q = c.box(x0 - 9, y - 3, x1 + 10, y + 3); c.rect(x0 - 9, y - 3, x1 + 10, y + 3, "wood", 3.3); n = noise(c.h, c.w, 23, 2, int(x0) + 5); c.shade(q & (n > .45), .4); c.shade(q & (n < -.5), -.4); c.shade(c.box(x0 - 9, y - 3, x1 + 10, y - 2), 2.0); c.shade(c.box(x0 - 9, y - 2, x1 + 10, y - 1), .8); c.shade(c.box(x0 - 9, y + 1, x1 + 10, y + 2), -1.0); c.shade(c.box(x0 - 9, y + 2, x1 + 10, y + 3), -1.9)
    [c.round(c.disc(x, y, 4.6, 4.6), "wood", 3.6, 3) for x in (x0 - 11, x1 + 12)]
    for x in (x0, x1):                                                      # 铁箍：抱着杆子，上头一只耳朵拿钉子咬住木吊
        c.rect(x - 4, y - 10, x + 5, y - 5, "iron", 3.2); c.rect(x - 5, y - 5, x + 6, y + 5, "iron", 3.2); c.shade(c.box(x - 5, y - 5, x + 6, y - 4), 1.8); c.shade(c.box(x - 5, y - 5, x - 4, y + 5), 1.1); c.shade(c.box(x + 5, y - 4, x + 6, y + 5), -1.3); c.shade(c.box(x - 5, y + 4, x + 6, y + 5), -1.5); c.rect(x, y - 8, x + 2, y - 6, "brass", 5)
        c.shade(c.box(x + 6, y - 2, x + 8, y + 3), -1.1)
def rings(c, xs, y, near):
    """套在杆上的铜环，从正面看是一个窄窄的圈：右半边绕到杆子后头，左半边压在杆子前头。先画后半圈，再画杆，最后画前半圈"""
    for x in xs:
        o = c.disc(x + .5, y + 2.5, 3.6, 7.6) & ~c.disc(x + .5, y + 2.5, 1.7, 5.6); q = o & ((c.X <= x) if near else (c.X > x)); c.put(q, "brass", 4.6 if near else 3.4); c.shade(q & (c.Y < y - 2), 1.0)
        if near: c.shade(c.box(x - 1, y - 3, x + 1, y + 3) & (c.m == M["wood"]), -1.0)
def drape(c, x, y, w, hem, m, l, seed, tie, pull=.3):
    """床帘：穿在杆上，半腰拿绳子拢住"""
    e = rng(seed, 7).uniform(.6, 1.5, 6).cumsum(); xs = [min(x + w - 4, max(x + 3, round(float(x + w * v)))) for v in [0, *(e / e[-1])]]; rings(c, xs, y, False); bar(c, x - 9, x + w + 8, y); q, a, b, ed = fall_(c, x, w, y + 7, hem, m, l, seed, tie, pull); rings(c, xs, y, True); A_, B_ = int(a[tie]), int(b[tie]); k = c.blob([(A_ - 1, tie - 3), ((A_ + B_) / 2, tie), (B_ + 1, tie - 4), (B_ + 1, tie + 2), ((A_ + B_) / 2, tie + 6), (A_ - 1, tie + 3)]); c.round(k, "ochre", 2, 2)
    X = B_ - 5; c.round(c.disc(X, tie + 2, 3.4, 3.4), "ochre", 2.3, 2); [c.round(c.tube([(X, tie + 3), (X + d, tie + 12), (X + d * 1.4, tie + h)], 1.4, 1.8, 14), "ochre", 1.9, 1) for d, h in ((-3, 24), (2, 29))]
def airing(c, x, y, w, seed):
    """杆上晾着的床单和毯子：一条长的搭在后头，一条短的压在前头，都从杆上翻过来，两头不一样长"""
    bar(c, x - 9, x + w + 8, y); fall_(c, x + 3, round(w * .6), y - 2, 172, "hide", 1.5, seed, n=5, slack=0); fall_(c, x + round(w * .42), round(w * .56), y - 3, 128, "rust", 1.5, seed + 4, n=5, slack=0)
    for a, b, m, l in ((x + 3, x + round(w * .44), "hide", 1.9), (x + round(w * .42), x + round(w * .98), "rust", 1.9)): c.round(c.blob([(a, y + 3), (a + 1, y - 4), ((a + b) / 2, y - 5), (b - 1, y - 4), (b, y + 3)]), m, l, 3)
def forms(c, x, seed=3):
    """单据架：旧木格子，一格一种单子，有的塞满了，有的抽空了；顶上一根插票的铁钎，扎着一摞用过的"""
    W_, T = 78, 118; x1 = x + W_; wood(c, x, T, x1, 290, 1.1, seed, "wood"); r = rng(seed, 11); rows = (0, 27, 51, 80, 108, 140); cols = ((0, 24, 52, 78), (0, 31, 78), (0, 22, 47, 78), (0, 39, 78), (0, 26, 78))
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        for u, v in zip(cols[i], cols[i][1:]):
            X0, X1, Y0, Y1 = x + u + 3, x + v - 2, T + a + 4, T + b; c.rect(X0, Y0, X1, Y1, "wood", .5, .4); y = Y1; full = r.uniform(.15, .9) * (Y1 - Y0 - 4); k = int(r.integers(0, 3))
            while Y1 - y < full:                                                # 一沓一沓平放的单子：每沓厚薄、进出都不一样，纸边朝外
                h = int(r.integers(3, 8)); l_, r_ = X0 + int(r.integers(0, 5)), X1 - int(r.integers(0, 6)); m = ("bone", "hide", "bone", "ochre", "wool")[k % 5]; k += int(r.integers(1, 4)); y -= h; q = c.box(l_, y, r_, y + h); c.put(q, m, 1.7 + r.normal(0, .2), .8); c.ny[y, l_:r_] = -1; c.shade(c.box(l_, y + h - 1, r_, y + h), -.9)
                if r.random() < .35: Z = int(r.integers(l_ + 2, max(l_ + 3, r_ - 9))); c.shade(c.box(Z, y + 1, Z + 7, y + h - 1), .8)
                if r.random() < .22: Z = r_ - 9; c.round(c.blob([(Z, y, 1), (Z + 9, y, 1), (Z + 10, y + 6), (Z + 8, y + 11), (Z + 1, y + 9)]), m, 2.1, 2)      # 最上一张从格子里耷拉出来
            c.shade(c.box(X0, Y0, X1, Y0 + 3), -.6)
    for i, y in enumerate(rows[:-1]): wood(c, x, T + y, x1, T + y + 4, 1.9, seed + i, "wood", False); c.ny[T + y, x:x1] = -1
    for i in range(5):
        for v in cols[i][1:-1]: wood(c, x + v - 2, T + rows[i] + 4, x + v + 3, T + rows[i + 1], 1.7, v, "wood")
    for v in (x - 1, x1 - 4): wood(c, v, T - 5, v + 5, 290, 1.9, v, "wood"); bevel(c, v, T - 5, v + 5, 290, 1, False)
    X = x + 52; c.round(c.disc(X, T - 1, 11, 3) & (c.Y < T), "iron", 2, 2); vbar(c, X - 1, T - 34, T - 2, 2, 2.4, "iron")
    for i in range(7): d = (0, 2, -1, 1, -3, 2, 0)[i]; y = T - 4 - i * 3; q = c.blob([(X - 11 + d, y, 1), (X + 10 + d, y - 1, 1), (X + 11 + d, y + 2), (X - 10 + d, y + 3)]); c.put(q, "bone" if i % 3 else "hide", 2.2 - (i % 2) * .5, .8)
    bag(c, x + 19, T - 10, 22, 11, 0, "leather", 1.8, 6)
def blade(c, p, w, l, rib=1.0, tear=()):
    """一片长叶子：顺着叶脉两边鼓出来，尖上收拢；几处撕开的口子"""
    q = curve(p, False, 16); n = len(q); b = np.zeros((c.h, c.w), bool)
    for i, (x, y) in enumerate(q): u = i / (n - 1); r = w * math.sin(min(1, u * 1.06) * math.pi) ** .62 * (1 - .35 * u); r *= .55 if any(abs(u - t) < .012 for t in tear) else 1; b |= (c.X - x) ** 2 + (c.Y - y) ** 2 <= max(.8, r) ** 2
    c.round(b, "moss", l, 4); s = c.path(q, 1) & b; c.shade(s, rib); c.shade(np.roll(s, 1, 0) & b & ~s, -.6)
def palm(c, x):
    """候车厅窗边的大叶子：种在一只掉了瓷的盆里，朝着窗长，叶子比人高"""
    for p, w, l, t in ((((x - 4, 236), (x - 22, 150), (x - 62, 104), (x - 88, 124)), 11, 1.0, (.7,)), (((x + 6, 236), (x + 20, 140), (x + 52, 84), (x + 86, 92)), 12, 1.1, (.6, .8)), (((x, 236), (x - 8, 130), (x - 30, 52), (x - 58, 36)), 12, 1.4, (.72,)), (((x + 3, 236), (x + 12, 120), (x + 16, 40), (x + 38, 8)), 12, 1.5, (.55, .85)), (((x + 8, 238), (x + 36, 190), (x + 70, 168), (x + 92, 186)), 10, 1.5, ()), (((x - 6, 238), (x - 34, 196), (x - 62, 186), (x - 78, 206)), 9, 1.6, (.75,))): blade(c, p, w, l, .9, t)
    for a in (-6, 0, 6): c.round(c.tube([(x + a, 250), (x + a * .6, 206)], 3, 2, 16), "moss", 1.5, 2)
    c.round(c.blob([(x - 33, 250, 1), (x + 34, 250, 1), (x + 27, 292), (x - 26, 292)]), "stone", 2.0, 8); c.round(c.box(x - 36, 243, x + 37, 252), "stone", 2.4, 3); c.put(c.blob([(x + 9, 252), (x + 22, 252), (x + 19, 262), (x + 12, 259)]), "hide", 2.2)
def shoes(c, x, seed=2):
    """出发口的鞋架：走了的人留下的鞋，摆得整整齐齐；最上头那层还空着一双的位置"""
    W_, T = 88, 152; r = rng(seed, 5); [wood(c, v, T - 8, v + 6, 292, 1.7, v, "wood") for v in (x, x + W_ - 6)]; [bevel(c, v, T - 8, v + 6, 292, 1, False) for v in (x, x + W_ - 6)]
    M_ = (("leather", "red", None), ("olive", "leather", "plum"), ("rust", "teal", "leather"), ("hide", "olive", "red"))
    for i in range(4):
        y = T + 22 + i * 30; wood(c, x + 3, y, x + W_ - 3, y + 5, 2.0, i + seed, "wood", False); c.ny[y, x + 3:x + W_ - 3] = -1; c.shade(c.box(x + 6, y + 5, x + W_ - 6, y + 9), -.8)
        for j in range(3):
            if M_[i][j]: Z = x + 16 + j * 25 + int(r.integers(-2, 3)); t = int(r.choice([0, 0, 6])); shoe(c, Z, y, M_[i][j], 1.7, 11, t); shoe(c, Z + 8, y, M_[i][j], 2.1, 11, t)
    c.round(c.disc(x + 3, T - 11, 4, 4), "brass", 2.4, 2); c.round(c.disc(x + W_ - 3, T - 11, 4, 4), "brass", 2.4, 2)
