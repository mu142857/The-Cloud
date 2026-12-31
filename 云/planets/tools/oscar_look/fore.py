"""最近的一层：离镜头很近的实物，大、暗，轮廓一眼认得出；只有朝光（左上）那条边接到一点暖，不和主角比亮。走得比街快。
每样东西都要有来处：吊着的看得见挂在哪根杆上，杆的两头有收头；车看得见轮子和车把；叶子看得见从哪只盆里长出来。
屏幕上主角的脚在第 203 行。立着的多半只占脚底以下，伸上去的只有细杆、叶尖和车把；吊着的只占最上面几十行。"""
import math, numpy as np
from .kit import K, rng, M
from .parts import *
from . import ground as GR
def curve(P, n=60):
    """过这些点的一条顺线（Catmull-Rom）"""
    P = [np.array(p, float) for p in P]; P = [P[0] * 2 - P[1], *P, P[-1] * 2 - P[-2]]; o = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for t in np.linspace(0, 1, n, endpoint=False): o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o + [P[-2]])
def near(c, P):
    """每一格离这条线多远、在线上走到几成、在线的哪一边（正 = 背光的右下那边）"""
    x0, y0 = np.maximum(P.min(0) - 14, 0).astype(int); x1, y1 = np.minimum(P.max(0) + 15, (c.w, c.h)).astype(int); d = np.full((c.h, c.w), 1e3); u = np.zeros_like(d); s = np.zeros_like(d)
    if x1 <= x0 or y1 <= y0: return d, u, s
    y, x = np.mgrid[y0:y1, x0:x1]; v = np.stack([x, y], -1)[:, :, None] - P[None, None]; q = np.hypot(v[..., 0], v[..., 1]); k = q.argmin(-1); T = np.gradient(P, axis=0); T /= np.maximum(np.hypot(*T.T), 1e-6)[:, None]; w = np.take_along_axis(v, k[..., None, None].repeat(2, -1), 2)[:, :, 0]; t = T[k]
    n = np.stack([-t[..., 1], t[..., 0]], -1); n *= np.where(n[..., :1] * .5 + n[..., 1:] * .86 > 0, 1, -1); z = (slice(y0, y1), slice(x0, x1)); d[z] = q.min(-1); u[z] = k / (len(P) - 1); s[z] = (w * n).sum(-1); return d, u, s
def tube(c, P, w, m, l, hi=2.2, n=60):
    """一根圆的杆或绳：上左亮、下右暗。w 半径"""
    P = curve(P, n); d, u, s = near(c, P); a = d <= w; v = s / w; c.put(a, m, l + np.select([v < -.45, v < .1, v < .6], [hi, .4, -.5], -1.3)); return a, u, s
def leaf(c, x, y, a, n, w, sag, m, l, lit=0):
    """一片长叶：从 (x, y) 往 a 方向长 n，梢往下坠 sag。中脉一边亮一档；lit：朝光的那条边"""
    t = np.linspace(0, 1, 9); X, Y = x + math.cos(a) * n * t, y + math.sin(a) * n * t + sag * t * t; g = w * np.sin(math.pi * np.minimum(1, .2 + t * .8)) ** .8; dx, dy = np.gradient(X), np.gradient(Y); h = np.maximum(np.hypot(dx, dy), 1e-6); nx, ny = -dy / h, dx / h
    s = 1 if nx.mean() * .5 + ny.mean() * .86 < 0 else -1; E = lambda k: list(zip(X + nx * g * k * s, Y + ny * g * k * s)); mid = list(zip(X, Y))
    c.poly(E(1) + mid[::-1], m, l + .8); c.poly(E(-1) + mid[::-1], m, l)
    if lit: c.line(E(1)[1:-1], m, lit)
def bush(c, x, y, rx, ry, seed, m="hedge", size=(7, 12)):
    """一大丛：里头整个是暗的，外头一层层叶子，越往外越小；只有左上那圈叶尖接到光"""
    r = rng(seed, 3); c.put(c.disc(x, y, rx * .82, ry * .8) & (yy <= y), m, 0)
    n_ = int(rx * 2.2)
    for k in range(n_):
        a = r.uniform(-math.pi, 0); q = .12 + .83 * math.sqrt(k / n_); X, Y = x + math.cos(a) * rx * q, y + math.sin(a) * ry * q; f = -(math.cos(a) * .55 + math.sin(a) * .84); n = r.uniform(*size); top = q > .8 and f > .62
        leaf(c, X, Y, a + r.uniform(-.7, .7), n, n * .24, r.uniform(1, 5), m, int(r.random() < .42) if q < .66 else 0 if f < -.1 else 1 if q < .8 or f < .5 else 2, 4 if top and r.random() < .62 else 0)
def drape(c, x0, x1, top, bot, T, B, m, l, deep=1.0):
    """搭着、垂着的布。top、bot：每一列的上沿下沿。T、B：每道褶在上头、下头的位置，褶从绷紧的地方散开"""
    a = (xx >= x0) & (xx < x1) & (yy >= top) & (yy < bot); k = np.clip((yy - top) / np.maximum(bot - top, 1), 0, 1); v = np.zeros((c.h, c.w)); T, B = np.array(T, float), np.array(B, float)
    for i in range(len(T) - 1):
        p, q = T[i] + (B[i] - T[i]) * k, T[i + 1] + (B[i + 1] - T[i + 1]) * k; u = (xx - p) / np.maximum(q - p, 1); z = (u >= 0) & (u < 1); v = np.where(z, np.select([u < .14, u < .4, u < .62, u < .86], [1.5, .7, -.1, -1], -1.7), v)
    c.put(a, m, l + v * deep * (.35 + .65 * np.minimum(1, k * 1.7)) - k * .5); return a
def post(c, x, y0, y1, w, m="copper", l=1.4, hi=3.6):
    """竖着的圆杆"""
    a = c.box(x - w, y0, x + w, y1); u = (xx + .5 - x) / w; c.put(a, m, l + np.select([u < -1 + 1.1 / w, u < -.3, u < .3], [hi, 1, 0], -.7))
def knob(c, x, y, r, m="copper", l=1.6, hi=5):
    d = np.hypot(xx - x, yy - y); u = ((xx - x) * .55 + (yy - y) * .84) / r; c.put(d <= r + .3, m, l + np.select([u < -.55, u < 0, u < .5], [1.9, .7, 0], -.6)); c.put(np.hypot(xx - x + r * .4, yy - y + r * .45) < r * .26, m, hi)
def bar(c, x0, x1, y, w=3, m="copper", l=1.4, hangs=()):
    """头顶一根横杆：两头圆头，由几根吊杆拉到画面外头"""
    for q in hangs: post(c, q, 0, y, 2, m, l, 2.6); c.rect(q - 5, y - w - 2, q + 5, y + w + 2, m, l + .4); c.rect(q - 5, y - w - 2, q + 5, y - w - 1, m, l + 2.4); c.rect(q - 5, y + w + 1, q + 5, y + w + 2, m, l - .8)
    u = (yy + .5 - y) / w; c.put(c.box(x0, y - w, x1, y + w), m, l + np.select([u < -.66, u < 0, u < .5], [2.8, .8, 0], -.8)); knob(c, x0 - 1, y - .5, w + 2.4, m, l + .2, 4.6); knob(c, x1, y - .5, w + 2.4, m, l + .2, 4)
def wheel(c, x, y, r, n=8):
    """辐条轮：轮圈、辐条、轴头。先画一层黑影，车底下就不透"""
    d = np.hypot(xx - x, yy - y); u = ((xx - x) * .55 + (yy - y) * .84) / np.maximum(d, 1); a = np.arctan2(yy - y, xx - x)
    for i in range(n): t = i * math.pi * 2 / n + .2; p = (xx - x) * math.cos(t) + (yy - y) * math.sin(t); q = -(xx - x) * math.sin(t) + (yy - y) * math.cos(t); s = 1 if -math.sin(t) * .55 + math.cos(t) * .84 > 0 else -1; c.put((p > 0) & (p < r - 2) & (np.abs(q) <= 1.5), "copper", 1.6 + np.where(q * s < -.5, 1.6, 0) - .4 * (p < r * .4))
    c.put((d <= r + .3) & (d > r - 4), "copper", 1.4 - np.floor(u * 2.4) * .4); c.put((d <= r + .3) & (d > r - .9) & (u < -.35), "copper", 4.6); c.put((d <= r - 3) & (d > r - 4) & (u > .4), "copper", 3.2); knob(c, x, y, 4.6, "copper", 2, 5)
def case(c, x, y, w, h, m, l):
    """一只皮箱：圆角、包角、两道皮带、提手；上沿接光"""
    a = c.box(x + 2, y - h, x + w - 2, y) | c.box(x, y - h + 2, x + w, y - 2); u = (xx - x) / w; v = (yy - y + h) / h; c.put(a, m, l + np.select([u < .03, u < .34, u < .72], [1.4, .5, 0], -.6) - np.floor(v * 3) * .3); c.put(a & (yy < y - h + 1), m, l + 2.6); c.put(a & (yy == round(y - h * .7)), m, l - .8); c.put(a & (yy == round(y - h * .7) + 1), m, l + .9); c.put(a & (yy >= y - 1), m, max(0, l - 1.2))
    for q in (.2, .76): X = x + round(w * q); c.rect(X, y - h, X + 5, y, "wood", .9); c.rect(X, y - h, X + 1, y, "wood", 2.4); c.rect(X, y - h, X + 5, y - h + 1, "wood", 4); c.rect(X + 1, y - h * .62, X + 5, y - h * .62 + 4, "copper", 3); c.rect(X + 1, y - h * .62, X + 5, y - h * .62 + 1, "copper", 5.4)
    for X, s in ((x, 1), (x + w, -1)): c.poly([(X + s, y - h + 7), (X + s, y - h + 2), (X + s * 7, y - h + 1)], "copper", 2.6); c.poly([(X + s, y - 7), (X + s, y - 2), (X + s * 7, y - 2)], "copper", 1.8)
def urnbody(c, x, y0, y1, w, m="stone", l=1.6):
    """石瓶：瓶口、细颈、鼓肚，肚子上一瓣瓣竖棱，朝光那侧一条亮"""
    t = np.linspace(0, 1, 60); pr = np.interp(t, [0, .04, .09, .2, .3, .42, .56, .72, .88, .94, 1], [.74, .78, .6, .42, .5, .86, 1, .92, .56, .46, .62]); W = np.interp(yy[:, 0], y0 + t * (y1 - y0), pr * w)[:, None]; a = (yy >= y0) & (yy < y1) & (np.abs(xx + .5 - x) < W); u = (xx + .5 - x) / W; k = (yy - y0) / (y1 - y0)
    v = l + np.select([u < -.78, u < -.45, u < -.1, u < .3, u < .7], [.9, 1.7, .8, 0, -.7], -1.1); f = (np.arcsin(np.clip(u, -1, 1)) / math.pi * 11) % 1; v += np.where((k > .36) & (k < .8), np.select([f < .16, f > .84], [-.8, .4], 0), 0); c.put(a, m, v); c.put(a & ~np.roll(a, 1, 1) & (k < .86), "copper", 3.8)
    for q, h in ((0, 3), (.3, 2), (.84, 2)): z = a & (yy >= y0 + q * (y1 - y0)) & (yy < y0 + q * (y1 - y0) + h); c.shade(z, .9); c.shade(np.roll(z, h, 0) & a, -.9)
# ---- 十二件
def ingots():
    """运金条的手推车：金条一层压一层砌成墙，每层错开半块；厚帆布盖住右半边，一角掀着。大辐条轮、右边一根推把"""
    c = room(196, 92); D = 42; r = rng(3)
    for x in (44, 138): c.put(np.hypot(xx - x, yy - D - 24) < 19, "hull", 0); wheel(c, x, D + 24, 20)
    tube(c, [(158, D + 4), (174, D - 2), (182, 22), (184, 9)], 2.6, "copper", 1.6, 2.4); tube(c, [(177, 8), (191, 7)], 3.4, "wood", 1.6, 2.4)
    n, h = 3, 12; c.poly([(20, D), (24, D - n * h + 3), (150, D - n * h + 3), (150, D)], "hull", .8)
    for j in range(n):
        y = D - j * h; W = 27; e = (1 - j % 2) * 13 - 9
        for i in range(-1, 6):
            x = 18 + e + i * W; p, q = max(x, 20 + j), min(x + W, 152)
            if q - p < 9: continue
            l = 3.7 + (j == n - 1) * .4 + .5 - i * .22 - (n - 1 - j) * .1 + r.uniform(-.15, .15); c.poly([(p, y - 1), (p + 2, y - h + 1), (q - 3, y - h + 1), (q - 1, y - 1)], "gold", l); c.poly([(p, y - 1), (p + 2, y - h + 1), (p + 5, y - h + 1), (p + 4, y - 1)], "gold", l + 1.1); c.poly([(q - 5, y - 1), (q - 5, y - h + 1), (q - 3, y - h + 1), (q - 1, y - 1)], "gold", l - .8)
            c.rect(p + 2, y - h + 1, q - 2, y - h + 2, "gold", l + (2.5 if j == n - 1 else 1.5)); c.rect(p, y - 2, q - 1, y - 1, "gold", l - 1.1); q - p > 20 and (c.rect((p + q) / 2 - 4, y - 7, (p + q) / 2 + 4, y - 4, "gold", l - .6), c.rect((p + q) / 2 - 4, y - 4, (p + q) / 2 + 4, y - 3, "gold", l + .8))
    # 车板
    c.rect(12, D, 166, D + 8, "wood", 1.6); c.rect(12, D, 166, D + 1, "wood", 5); c.rect(12, D + 6, 166, D + 8, "wood", .6)
    for x in (18, 88, 158): c.rect(x - 3, D, x + 3, D + 8, "copper", 2); c.rect(x - 3, D, x + 3, D + 1, "copper", 5.4)
    for x in (20, 152): x > 100 or (post(c, x - 4, D - 24, D, 2, "copper", 1.6, 3), knob(c, x - 4, D - 25, 3, "copper", 2, 5))
    # 帆布：左边一角掀着，搭在第三层金条上
    X = xx[0]; top = np.interp(X, [82, 90, 98, 112, 134, 148, 157, 163], [14, 6, 3, 2, 3, 3, 8, 24]); bot = np.interp(X, [82, 90, 100, 112, 126, 138, 152, 163], [20, 28, D - 4, D + 11, D + 15, D + 10, D + 15, D + 9])
    c.shade((xx > 76) & (xx < 158) & (yy > np.roll(top, -5)[None]) & (yy < np.roll(bot, -5)[None] + 3), -1.3)
    a = drape(c, 82, 163, top[None], bot[None], [60, 100, 121, 140, 152, 170], [74, 97, 116, 131, 149, 168], "wine", 1.7); q = yy - top[None]; c.put(a & (q < 9), "wine", 2.3 - (xx - 96) / 60); c.put(a & (q >= 9) & (q < 11), "wine", 3.2 - (xx - 96) / 40)      # 顶上是平铺着的，过了金条的边才往下折
    c.put(a & ~np.roll(a, 1, 0), "wine", 4.4); c.put(a & ~np.roll(a, -1, 0) & (yy > 12), "wine", .3)
    c.poly([(98, 3), (84, 13), (80, 23), (88, 32), (99, D - 3), (103, D - 10), (97, 23), (102, 10)], "wine", 2.8); c.poly([(84, 13), (80, 23), (88, 32), (90, 22)], "wine", 3.6); c.line([(97, 4), (84, 13), (80, 23)], "wine", 5); c.line([(102, 10), (97, 23), (103, D - 10)], "wine", .3)      # 掀回来的那一角，露出里子
    tube(c, [(106, D + 3), (122, D + 5), (142, D + 3), (162, D + 4)], 1.3, "wood", 1.6, 1.8); return c
def bracket():
    """吊灯的灯架：一根从街边立起来的铁杆，顶上往右挑一条铁臂，臂底下一道卷花撑着；灯钩在臂梢"""
    c = room(96, 330); x = 20; post(c, x, 40, 330, 4, "copper", 1, 3.2)
    for y in (96, 210): c.rect(x - 6, y, x + 6, y + 7, "copper", 1.6); c.rect(x - 6, y, x + 6, y + 1, "copper", 4.4); c.rect(x - 6, y + 5, x + 6, y + 7, "copper", .8)
    tube(c, [(x + 2, 86), (x + 8, 66), (x + 24, 55), (x + 43, 47)], 1.7, "copper", 1.2, 2); tube(c, [(x + 24, 57), (x + 31, 62), (x + 29, 69), (x + 23, 67), (x + 24, 63)], 1.4, "copper", 1.2, 1.8)
    bar(c, x + 2, x + 62, 46, 2, "copper", 1.3); knob(c, x, 35, 6, "copper", 1.6, 4.8); c.rect(x - 6, 41, x + 6, 50, "copper", 1.4); c.rect(x - 6, 41, x + 6, 42, "copper", 4.4)
    c.rect(HOOK - 2, 48, HOOK + 3, 51, "copper", 2); c.rect(HOOK - 2, 48, HOOK + 3, 49, "copper", 3.6); return c
HOOK = 66                                                              # 灯钩在灯架图的第几列
def lantern():
    """灯架上吊着的灯：黑铜架子，玻璃熏暗了，里头一小团火；风里晃"""
    c = room(47, 84); x = 23; c.rect(x - 1, 1, x + 1, 12, "copper", 1.4); c.rect(x - 1, 1, x, 12, "copper", 3.4)      # 第一行空着：fore.gd 会把吊着的东西第一行往上接长
    e = np.hypot(xx - x + .5, yy - 13); c.put((e < 4.4) & (e > 2), "copper", 2)
    c.poly([(x - 5, 17), (x + 4, 17), (x + 17, 30), (x - 18, 30)], "copper", 1.2); c.poly([(x - 5, 17), (x - 2, 17), (x - 8, 30), (x - 18, 30)], "copper", 2.6); c.poly([(x + 2, 17), (x + 4, 17), (x + 17, 30), (x + 9, 30)], "copper", .6); c.line([(x - 5, 17), (x - 18, 29)], "copper", 4.6)
    g = c.area([(x - 15, 34), (x + 14, 34), (x + 9, 68), (x - 10, 68)]); d = np.hypot((xx - x + .5) * 1.25, yy - 54); c.put(g, "amber", 3.6 - np.floor(d / 6.5) * .9); c.put(g & (np.hypot((xx - x + .5) * 1.9, yy - 55) < 7), "amber", 5.4); c.oval(x, 57, 2, 3.6, "amber", 7.4); s = xx + yy * .5; c.shade(g & (s > x + 12) & (s < x + 16), .8)
    for a, b, l in ((-15, -10, 3), (-5, -4, 1.4), (5, 3, 1.2), (14, 9, .8)): c.line([(x + a, 34), (x + b, 68)], "copper", l, 2)
    c.rect(x - 18, 30, x + 17, 34, "copper", 1.4); c.rect(x - 18, 30, x + 17, 31, "copper", 5); c.rect(x - 12, 67, x + 11, 71, "copper", 1.4); c.rect(x - 12, 67, x + 11, 68, "copper", 3.8); c.poly([(x - 8, 71), (x + 7, 71), (x + 2, 77), (x - 3, 77)], "copper", 1); knob(c, x - .5, 79, 2.6, "copper", 1.4, 3.6); return c
def palm():
    """一盆大棕榈：盆在画面最底下，露出盆口；叶子往两边弯出去，一片叶上几十条窄叶，挨着，往下坠"""
    c = room(272, 120); X, Y = 134, 78; r = rng(17); c.put(c.disc(X, Y + 2, 40, 22), "hedge", 0)
    F = [(-34, 68, 10, 1), (62, 64, 20, 1), (18, 62, 4, 0), (-80, 60, 32, 0), (112, 50, 46, 0), (100, 24, 48, 0), (-106, 34, 58, 0)]
    for k, (dx, up, sag, back) in enumerate(F):
        P = curve([(X + dx * .06, Y), (X + dx * .3, Y - up * .62), (X + dx * .68, Y - up * .86 + sag * .12), (X + dx, Y - up + sag)], 30); s = 1 if dx > 0 else -1; T = np.gradient(P, axis=0); N_ = 24
        for side in (-s, s):                                                # 先画底下那一排，再画上头一排
            for i in range(3, N_ + 1):
                u = i / N_; p = P[int(u * (len(P) - 1))]; t = T[int(u * (len(P) - 1))]; a = math.atan2(t[1], t[0]); n = (13 + 18 * math.sin(math.pi * min(1, u * .8 + .16))) * (.8 if back else 1) + r.uniform(-2, 2); q = a + side * (1.05 - u * .5) + r.uniform(-.07, .07); top = side != s
                leaf(c, p[0], p[1], q, n, 2.1, 9 + 5 * u, "hedge", (0 if back else 1) + (top and not back and dx < 0 and u > .3))
        leaf(c, P[-1][0], P[-1][1], math.atan2(T[-1][1], T[-1][0]), 16, 2, 6, "hedge", 1); d, u, z = near(c, P); c.put(d <= 1.6 - u * .8, "hedge", 2 if back else 4 if k == len(F) - 1 else 3)
    # 盆口
    for y0, y1, w, l in ((Y + 6, Y + 14, 46, 1.6), (Y + 14, Y + 40, 41, 1)): u = (xx + .5 - X) / w; c.put(c.box(X - w, y0, X + w, y1), "copper", l + np.select([u < -.9, u < -.55, u < 0, u < .55], [1.6, 1.4, .5, 0], -.7))
    c.rect(X - 46, Y + 6, X + 46, Y + 7, "copper", 4.8); c.rect(X - 46, Y + 13, X + 46, Y + 15, "copper", .3); c.shade(c.box(X - 40, Y + 4, X + 40, Y + 6), -1); return c
def rope():
    """两根粗铜柱挂一条绒绳。绳是两股拧的，中间坠下去；柱头只有一点反光"""
    c = room(236, 92); a, u, s = tube(c, [(22, 26), (64, 58), (118, 70), (172, 58), (214, 26)], 5.4, "wine", 1.3, 1.5); L_ = u * 236 + s * 1.5; k = (L_ % 13) / 13; c.shade(a & (k < .13), -.9); c.shade(a & (k > .13) & (k < .4) & (s < 1), .6)
    for x in (18, 218):
        post(c, x, 24, 92, 5, "copper", 1.3, 3); c.rect(x - 8, 22, x + 8, 30, "copper", 1.6); c.rect(x - 8, 22, x + 8, 23, "copper", 4.4); c.rect(x - 8, 28, x + 8, 30, "copper", .7); c.rect(x - 4, 17, x + 4, 22, "copper", 1.4); c.rect(x - 4, 17, x - 3, 22, "copper", 3.4); knob(c, x - .5, 10, 8.4, "copper", 1.6, 4.8)
        e = 1 if x < 100 else -1; c.rect(x + e * 8 - 2, 24, x + e * 8 + 2, 31, "copper", 2.4); c.rect(x + e * 8 - 2, 24, x + e * 8 + 2, 25, "copper", 4.6)
    return c
def privet():
    """矮铁栏后头两丛修过的树篱，一高一低，中间断开"""
    c = room(236, 60); bush(c, 62, 60, 52, 44, 5); bush(c, 96, 60, 30, 28, 8); bush(c, 192, 60, 34, 32, 6)
    for x in (12, 76, 140, 224): post(c, x, 30, 60, 3, "copper", 1.2, 2.8); knob(c, x - .5, 27, 4, "copper", 1.6, 4.4)
    for y in (38, 52): c.rect(12, y, 224, y + 3, "copper", 1); c.rect(12, y, 224, y + 1, "copper", 3.4)
    for x in (12, 76, 140, 224): post(c, x, 34, 60, 3, "copper", 1.2, 2.8)
    return c
def bigurn():
    """街边一只大石瓶，瓶口长出一蓬叶子，几条垂下来搭在瓶肩上"""
    c = room(132, 150); x, y = 66, 62; bush(c, x, y + 4, 46, 50, 6, size=(12, 20)); urnbody(c, x, y, 150, 40); r = rng(9)
    for i, (dx, n) in enumerate(((-26, 34), (-15, 22), (4, 28), (19, 40), (27, 24))):
        P = curve([(x + dx * .8, y - 4), (x + dx * 1.15, y + 4), (x + dx * 1.2, y + n * .6), (x + dx * 1.1, y + n)], 20); d, u, s = near(c, P); c.put(d < 1.1, "hedge", 1)
        for q in range(1, 9): p = P[min(len(P) - 1, int(q / 8 * (len(P) - 1)))]; leaf(c, p[0], p[1], (0 if q % 2 else math.pi) + r.uniform(.1, 1) * (1 if q % 2 else -1), r.uniform(6, 12), 2.8, 3, "hedge", 1 + (dx < 0), 4 if dx < 0 and not q % 2 and q < 5 else 0)
    return c
def planter():
    """石台上一只长铜槽，满满一槽低叶子，几朵暗红的花"""
    c = room(212, 88); [bush(c, X, 50, w, h, sd, size=(9, 15)) for X, w, h, sd in ((56, 46, 38, 5), (156, 44, 32, 7), (106, 48, 46, 6))]; r = rng(4)
    for i in range(7): X, Y = r.uniform(34, 178), r.uniform(18, 38); [leaf(c, X, Y, a, 5, 2, 0, "wine", 2 + (a > 3) * 1.2) for a in (0, 1.3, 2.5, 3.8, 5)]; c.rect(X - 1, Y - 1, X + 1, Y + 1, "gold", 3.4)
    a = c.area([(20, 50), (192, 50), (184, 88), (28, 88)]); u = (xx - 20) / 172; c.put(a, "copper", 1.3 + np.select([u < .06, u < .3, u < .7], [1.2, .6, 0], -.5) - (yy > 74) * .4)
    for q in range(8): X = 34 + q * 19; f = c.area([(X, 60), (X + 14, 60), (X + 13, 88), (X + 1, 88)]); c.put(f, "copper", .9 - q * .06); c.put(f & ((xx - X) < 2), "copper", .3); c.put(f & ((xx - X) > 11), "copper", 2.4 - q * .12)
    c.rect(14, 46, 198, 55, "copper", 1.7); c.rect(14, 46, 198, 47, "copper", 5); c.rect(14, 53, 198, 55, "copper", .4); c.rect(16, 55, 196, 57, "copper", .5); return c
def trolley():
    """旅馆的行李车：铜管弯成的提架，底板上两只皮箱、一只帽盒；底下露出轮子"""
    c = room(196, 118); D = 84
    a, u, s = tube(c, [(20, D), (20, 48), (26, 24), (50, 10), (98, 6), (146, 10), (170, 24), (176, 48), (176, D)], 3, "copper", 1.4, 2.6); knob(c, 98, 4, 4, "copper", 1.8, 4.8)
    case(c, 34, D, 92, 30, "wood", 1.6); case(c, 46, D - 30, 70, 22, "wine", 1.7); 
    tube(c, [(72, D - 52), (76, D - 57), (90, D - 57), (94, D - 52)], 1.8, "wood", 1.4, 2)
    x, w = 131, 36; u = (xx + .5 - x) / w; sh = np.select([u < .06, u < .22, u < .5, u < .78], [.8, 1.6, .5, -.2], -1)                 # 圆帽盒：盖子大一圈，一条缎带
    c.put(c.box(x, D - 26, x + w, D), "stone", 1.3 + sh); c.put(c.box(x - 2, D - 34, x + w + 2, D - 26), "stone", 1.8 + sh); c.rect(x - 2, D - 34, x + w + 2, D - 33, "stone", 4.6); c.rect(x, D - 26, x + w, D - 24, "stone", .4); z = c.box(x + 14, D - 34, x + 21, D); c.put(z, "wine", 1.8 + (xx < x + 16) * 1.2); c.rect(x + 14, D - 34, x + 21, D - 33, "wine", 4.4); [tube(c, [(x + 17, D - 35), (x + 17 + e * 5, D - 41), (x + 17 + e * 10, D - 37), (x + 17, D - 35)], 1.4, "wine", 1.8, 1.8) for e in (-1, 1)]
    c.rect(12, D, 184, D + 9, "copper", 1.4); c.rect(12, D, 184, D + 1, "copper", 5); c.rect(12, D + 7, 184, D + 9, "copper", .5)
    for x in (36, 160): c.rect(x - 4, D + 9, x + 4, D + 16, "copper", 1.2); c.rect(x - 4, D + 9, x - 3, D + 16, "copper", 3); d = np.hypot(xx - x, yy - D - 21); c.put(d < 10.3, "hull", 1); c.put((d < 10.3) & (d > 9) & (xx + yy < x + D + 18), "copper", 3.6); knob(c, x, D + 21, 5, "copper", 1.6, 4.4)
    return c
def pier():
    """一根贴着镜头的石柱，上下都出画面：七道凹槽，朝光那侧暖一线，背光那侧沉下去"""
    c = room(56, 372); a = c.box(6, 0, 50, 372); u = (xx + .5 - 28) / 22; c.put(a, "stone", 1.7 + np.select([u < -.62, u < -.2, u < .25, u < .65], [.9, .8, .2, -.4], -1))
    for i, (q, w) in enumerate(((10, 3), (15, 4), (21, 4), (27, 4), (33, 4), (39, 3), (44, 2))): v = 1.7 + (.7, .7, .3, .1, -.3, -.6, -.8)[i]; c.rect(q, 0, q + w, 372, "stone", v - .9); c.rect(q + w, 0, q + w + 1, 372, "stone", v + .9)
    c.rect(6, 0, 7, 372, "copper", 4.4); c.rect(7, 0, 8, 372, "stone", 3.4)
    for y in (118, 262): c.rect(6, y, 50, y + 1, "stone", .8); c.rect(7, y + 1, 40, y + 2, "stone", 2.8)           # 两节石料的接缝
    return c
def fringe():
    """头顶一道绒布棚沿：一根铜杆，两头圆头，三根吊杆拉上去；布从杆上垂下来，一褶一褶，底边弧形，滚一道暗金边，缀着密密的穗子"""
    c = room(316, 66); r = rng(8); x0, x1 = 14, 302; X = xx[0]; n = 6; w = (x1 - x0) / n; u = ((X - x0) / w) % 1; low = 44 + 7 * np.sin(math.pi * u); T = []; B = []
    for i in range(n):
        for a, b in ((0, 0), (.24, .2), (.5, .5), (.76, .8)): e = 0 if a == 0 else r.uniform(-.07, .07); T.append(x0 + (i + a + e) * w); B.append(x0 + (i + b + e * 1.6) * w)
    T.append(x1); B.append(x1); z = (xx >= x0) & (xx < x1); a = drape(c, x0, x1, np.full((1, c.w), 14.), low[None], T, B, "wine", 1.5, .8); f = z & (yy >= low[None]) & (yy < low[None] + 9); k = np.sin(xx * .31 + np.sin(xx * .13) * 1.6); c.put(f, "gold", 1.6 + (k > .2) * .6 - (yy - low[None] > 5) * .6 - (((xx - x0) / w) % 1 > .7) * .4); c.put(z & (yy >= low[None] - 1) & (yy < low[None] + 2), "gold", 3); c.shade(z & (yy >= 14) & (yy < 20), -.7)
    bar(c, x0 - 4, x1 + 4, 12, 3, "copper", 1.4, (40, 158, 276)); return c
def pans():
    """后厨头顶的挂锅架：横杆由两根吊杆拉着，四口铜锅挂在钩子上，锅底朝外，熏得发黑"""
    c = room(212, 90); bar(c, 12, 200, 12, 3, "copper", 1.3, (44, 166))
    for x, r, n in ((34, 17, 16), (84, 23, 10), (134, 15, 22), (178, 20, 14)):
        e = np.hypot(xx - x, yy - 17); c.put((e < 5) & (e > 2.4) & (yy >= 15), "copper", 2.4); c.put((e < 5) & (e > 4) & (yy >= 15) & (xx < x), "copper", 3.8); post(c, x + .5, 21, 22 + n, 2.4, "copper", 1.4, 2.8); y = 21 + n + r; d = np.hypot(xx - x, yy - y); u = ((xx - x) * .55 + (yy - y) * .84) / np.maximum(d, 1)
        c.put(d <= r + .3, "copper", 1.6 - np.floor(u * 2 + .5) * .45); c.put((d <= r + .3) & (d > r - .9) & (u < -.2), "copper", 4.8); c.put((d <= r - 3) & (d > r - 4.2), "copper", 1 + np.where(u > 0, 1.2, -.6)); q = d <= r - 4; c.put(q, "copper", 1.1 - np.floor(d / r * 3) * .15); s = np.hypot(xx - x + r * .3, yy - y + r * .35); c.put(q & (s < r * .42), "copper", 2); c.put(q & (d < r * .3) & (u > 0), "copper", .5); c.rect(x - 4, 19 + n, x + 5, 24 + n, "copper", 2); c.rect(x - 4, 19 + n, x + 5, 20 + n, "copper", 4)
    return c
PIECES = {"行李车": trolley, "花箱": planter, "树篱": privet, "石瓶": bigurn, "灯架": bracket, "吊灯": lantern, "绒绳": rope, "石柱": pier, "棚沿": fringe, "棕榈": palm, "铜锅": pans, "金条车": ingots}
HANG = {"吊灯", "棚沿", "铜锅"}; SWAY = {"吊灯"}; SOFT = {"花箱", "树篱", "石瓶", "棕榈"}; THIN = {"灯架"}; SP = 1.32        # SOFT：她从跟前过会被带一下；THIN：细杆，从她身前过不用变淡
def lamp_at(x, dx, y): return [("灯架", x, dx, y, 0), ("吊灯", x, dx + HOOK - 48, y, 48)]
# 哪一件、镜头正中走到世界 x 时它在画面正中往右 dx、这一层街的脚底 y、往下多挪几格。
# 一件东西从进画面到出画面，挡住的只是街上 x + dx × .758 前后各 58 格：都落在两家店中间的柱子和墙上，不压店面正中、金库门和店名
PLACE = [("行李车", 370, -214, 1750, -9), *lamp_at(700, -170, 1750),
 ("花箱", 350, 206, 1590, 22), ("石柱", 1790, -40, 1590, 0), ("绒绳", 1010, 186, 1590, 14), ("棕榈", 1640, -214, 1590, 12),
 ("棕榈", 900, -190, 1170, 12), ("花箱", 1010, 176, 1170, 18),
 ("棚沿", 1000, -198, 1380, 0), ("花箱", 1210, 200, 1380, 16), *lamp_at(1500, 128, 1380),
 ("树篱", 1610, -176, 1190, 2), ("石瓶", 1900, 196, 1190, 20), ("树篱", 2330, -190, 1190, 10), ("石瓶", 2380, 206, 1190, 34), ("树篱", 2700, 150, 1190, 2), ("石瓶", 3090, -200, 1190, 16),
 ("树篱", 2330, -176, 1040, -4), ("石瓶", 2590, 200, 1040, 16),
 ("棚沿", 3440, 200, 1350, 0), ("石柱", 3680, -26, 1350, 0), ("绒绳", 3570, -20, 1350, 14), ("棕榈", 4250, 66, 1350, 12),
 ("棕榈", 3420, -186, 1170, 12), *lamp_at(3640, 166, 1170), ("石瓶", 4080, 196, 1170, 16), ("花箱", 3560, -186, 985, 20), ("石瓶", 3960, 204, 800, 20),
 ("棕榈", 4440, -196, 1230, 12), ("绒绳", 4480, 196, 1450, 16), ("花箱", 4420, -176, 1045, 24),
 ("金条车", 2360, 196, 1630, 6), *lamp_at(2690, 150, 1630),
 ("石柱", 3110, 196, 1590, 0), ("铜锅", 3440, 178, 1590, 0), ("行李车", 3760, -196, 1590, -9), *lamp_at(4060, 196, 1590)]
def spot(name, x, dx, y, up, im_h):
    top = y - 203; return x + dx, (top - 30 if name in HANG else top - 14 if name == "石柱" else top - 30 if name == "灯架" else top + 270 + 14 - im_h) + up
