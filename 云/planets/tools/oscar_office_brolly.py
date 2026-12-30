"""第二单的桌面近景：免费的伞撑开、倒扣在桌上，从上往下正着看进去，八片伞面，伞柄朝着人。
转动不在游戏里转图，每 3 度画一张，30 张转满 90 度就从头接上（布是一深一浅两种颜色轮着来）。光不跟着转，只有布转。"""
import math

import numpy as np

from oscar_office_bench import Flat, net, paint
from oscar_office_kit import IDX, K, form, rng

C = (240, 214)                 # 伞杆正中在屏上哪儿
R = 198                        # 伞骨有多长
BOX = (36, 10, 444, 270)       # 伞那一格在屏上占哪块
STEP, TURNS = 3, 30
ROWS = (162, 145, 128, 111)    # 条款一行一行离伞心多远（字的正中）
OPEN = (.965, .91, .84, .75, .64, .52, .40, .29, .20, .13)      # 收伞一格一格还撑着几成
SEG = (84, 28)                 # 账单一格多大
_N = net(520, 520, 31, 27, .55, 2500)


def polar(w, h, c):
    y, x = np.mgrid[:h, :w].astype(float); dx, dy = x + .5 - c[0], y + .5 - c[1]; return dx, dy, np.hypot(dx, dy) + 1e-6, np.degrees(np.arctan2(dx, -dy))


def canopy(rot=0.0, o=1.0, marks=True):
    """rot 顺时针转了几度；o 还撑开几成。"""
    x0, y0, x1, y1 = BOX; k = K(x1 - x0, y1 - y0); c = (C[0] - x0, C[1] - y0); dx, dy, r, th = polar(k.w, k.h, c); f = (th - rot + 22.5) % 360; i = (f // 45).astype(int); a = f % 45 - 22.5; u = a / 22.5; sag = 1 - o
    rim = R * o * (1 - (.095 + .62 * sag) * (1 - np.abs(u) ** (2 - .7 * sag))); s = r < rim; dark = i % 2 == 0
    q = math.radians(-rot); nx = (dx * math.cos(q) - dy * math.sin(q)) / max(.3, o) ** .6; ny = (dx * math.sin(q) + dy * math.cos(q)) / max(.3, o) ** .6; n = _N[np.clip(ny + 260, 0, 519).astype(int), np.clip(nx + 260, 0, 519).astype(int)]
    k.put(s & dark, "silk", 0, "F", 1); k.put(s & ~dark, "paper", 0, "F", .92)
    # 布在两根骨头中间绷着、往下兜：挨着骨头两边一明一暗，朝哪边亮看它在伞的哪一侧
    side = np.sign(u) * np.sin(np.radians(th - np.where(u > 0, -1, 1) * 0)); edge = np.clip((np.abs(u) - .46) / .54, 0, 1); lean = np.where(np.sin(np.radians(th)) * u > 0, -1, 1)
    l = n * .75 + .30 + .75 * np.cos(np.radians(th)) * (r / R) - 1.5 * np.clip(1 - r / 60, 0, 1) - lean * edge * .62 - (edge > .74) * .35
    l -= sag * 1.1 * (np.abs(u) < .34) * np.clip(r / 60, 0, 1) - sag * .8 * (np.abs(np.abs(u) - .62) < .16); k.l[s] += l[s]
    hem = s & (r > rim - 5); k.shade(hem, -.75); k.shade(s & (r > rim - 6) & (r <= rim - 5), .8); k.shade(s & (r > rim - 1.2), 1.0)
    if marks:                                                                                                    # 印着的小字，没转到灯下只看得出是字
        w = r * np.cos(np.radians(a)); v = r * np.sin(np.radians(a))
        for j, d in enumerate(ROWS):
            t = (d * math.tan(math.radians(22.5)) - 13) * (1, .94, .97, .62)[j]; z = s & (np.abs(w - d * o) < 1.1) & (v < t * o - (i * 7 + j * 5) % 11) & (v > -t * o + (i * 5 + j * 3) % 7); k.put(z & dark, "silk", 1.7 + n * .5, "F", .9); k.put(z & ~dark, "slate", .6 + n * .5, "F", .8)
    # 水珠：跟着布走
    g = rng(2600)
    for _ in range(17):
        ba, br, bs = g.uniform(0, 90), R * math.sqrt(g.uniform(.10, .86)), g.uniform(1.2, 2.7)
        for w_ in range(4):
            t = math.radians(ba + 90 * w_ + rot); x, y = c[0] + br * o * math.sin(t), c[1] - br * o * math.cos(t)
            if not (3 < x < k.w - 4 and 3 < y < k.h - 4) or not s[int(y), int(x)]: continue
            d = k.disc(x, y, bs, bs * .9); k.shade(np.roll(d, 1, 0) & s, -.7); k.put(d & s, "silk", .9, "F", .8); k.rect(x - bs * .5, y - bs * .6, x - bs * .5 + 1, y - bs * .6 + 1, "paper", 3.0, "T")
    # 伞骨：一根槽铁，里半截外头再套一根撑杆，接头上一颗铆钉
    for j in range(8):
        t = math.radians(22.5 + 45 * j + rot); sx, sy = math.sin(t), -math.cos(t); P = lambda d, e=0.0: (c[0] + sx * d - sy * e, c[1] + sy * d + sx * e); lit = 1 if sx < .2 else -1
        for e, l in ((lit * 2, -1.7), (lit * 2.8, -1.2)): k.shade(k.path([P(12, e), P(R * o - 3, e)]) & s, l)
        k.line([P(10), P(R * o + 1)], "metal", .7, 2); k.line([P(10, -lit * .8), P(R * o, -lit * .8)], "metal", 2.4, 1, "T")
        k.poly([P(9, -2.4), P(96 * o, -2), P(96 * o, 2), P(9, 2.4)], "metal", -.2); k.line([P(9, -lit * 2), P(96 * o, -lit * 1.6)], "metal", 2.0, 1, "T"); k.line([P(12, 0), P(90 * o, 0)], "dark", .9, 1, "F", .5)
        k.put(k.disc(*P(96 * o), 3.2), "brass", .2); k.put(k.disc(P(96 * o)[0] - .8, P(96 * o)[1] - .9, 1.2), "brass", 2.2, "T")
        k.put(k.disc(*P(R * o + 2), 2.6), "metal", .9); k.put(k.disc(P(R * o + 2)[0] - .7, P(R * o + 2)[1] - .8, 1), "metal", 3.2, "T")
    # 兜在当中的一洼水，和滑套
    if o > .5:
        yy, xx = np.mgrid[:k.h, :k.w]; w = k.blob([(c[0] + (26 + 7 * math.sin(j * 2.3)) * math.cos(j / 9 * math.tau), c[1] + (24 + 6 * math.sin(j * 1.7 + 1)) * math.sin(j / 9 * math.tau)) for j in range(9)]) & np.isin(k.m, [IDX["silk"], IDX["paper"]]); k.put(w, "silk", -.8 + n * .4, "F", .9); k.shade(w & ~np.roll(w, 1, 0), 2.4)
    d = k.disc(*c, 14); k.shade(np.roll(np.roll(d, 3, 0), 2, 1) & ~d, -1.5); form(k, d, "metal", .2, left=.4, right=.75, top=.2, low=.85); e = k.disc(*c, 9.5); k.put(e, "metal", -1.0); k.shade(e & ~np.roll(e, 1, 0), 2.0)
    im = paint(k); m = k.m > 0; sh = np.zeros_like(m); sh[12:, 9:] = m[:-12, :-9]; sh &= ~m; im[sh] = (6, 9, 10, 120); return im


def leaf(rot=0):
    """灯下那一片擦掉小字的样子，字由游戏写。只留小字那几行所在的地方。"""
    a, b = canopy(rot, 1, False), canopy(rot, 1, True); x0, y0, _, _ = BOX; m = np.zeros(a.shape[:2], bool); m[:C[1] - y0 - 90, C[0] - x0 - 70:C[0] - x0 + 70] = True; a[~(m & (a != b).any(-1))] = 0; return a[:, C[0] - x0 - 70:C[0] - x0 + 70][:C[1] - y0 - 90]


def handle():
    """弯把朝着人，正着看是横过来的一截木头。伞杆正中在 (46, 16)。"""
    k = K(64, 40); a = k.tube([(46, 16), (36, 12), (22, 13), (12, 20), (10, 27)], 7, 6); form(k, a, "wood", 1.5, 1, left=.3, right=.86, top=.26, low=.78); k.shade(k.path([(48, 11), (36, 7), (22, 8), (11, 14)]) & a, 1.6); k.shade(k.path([(46, 20), (36, 17), (24, 18), (15, 25)]) & a, -1.0)
    d = k.disc(10, 27, 5.2, 4.6); k.put(d, "wood", .3); k.put(k.disc(10, 27, 3.2, 2.8), "wood", 1.7, "T"); b = k.disc(46, 16, 4); k.put(b, "brass", .6); k.shade(b & ~np.roll(b, 1, 0), 1.6); im = paint(k); m = k.m > 0; sh = np.zeros_like(m); sh[6:, 4:] = m[:-6, :-4]; im[sh & ~m] = (6, 9, 10, 130); return im


METER = (70, 48)               # 计价器一格；小窗 (9, 23) 起，50 宽 17 高；账单从右边 (66, 21) 出来


def meter(ring=0, off=False):
    k = K(*METER); b = k.blob([(4, 17), (8, 13), (60, 13), (65, 17), (66, 41), (62, 45), (7, 45), (3, 41)], 3); k.put(b, "brass", 0); k.l[b] += (net(*METER, 21, 17, .5, 2700))[b]; k.shade(b & ~np.roll(b, 1, 0), 1.7); k.shade(b & ~np.roll(b, 1, 1), .8); k.shade(b & ~np.roll(b, -1, 0), -1.9); k.shade(b & ~np.roll(b, -1, 1), -1.4)
    k.rect(8, 21, 60, 41, "brass", -1.7); k.rect(9, 22, 59, 40, "ink", -.2 if off else .5, "F", .1); k.l[22:40, 9:59] += net(50, 18, 23, 11, .4, 2710); k.rect(8, 41, 60, 42, "brass", 1.2, "T"); k.rect(63, 20, 67, 39, "dark", .4, "F", .4)
    for x, y in ((7, 17), (61, 17)): k.rect(x, y, x + 2, y + 2, "brass", -1.6); k.rect(x, y, x + 1, y + 1, "brass", 1.6)
    y = 3 - ring; g = k.area([(24, 13), (25, y + 5), (29, y + 1), (34, y), (39, y + 1), (43, y + 5), (44, 13)]); form(k, g, "brass", .7 + ring * .5, 1, left=.36, right=.7, top=.2, low=.95); k.rect(32, y - 2 if y > 2 else 0, 36, y + 1, "brass", 1.4, "T"); k.rect(23, 12, 45, 14, "brass", -1.3); k.line([(48, 13), (47 - ring * 3, 7)], "metal", 1.0, 2); k.put(k.disc(47 - ring * 3, 6, 2.2), "metal", 1.6)      # 铃和小锤
    im = paint(k); m = k.m > 0; sh = np.zeros_like(m); sh[4:, 3:] = m[:-4, :-3]; im[sh & ~m] = (6, 9, 10, 130); return im


def seg(v=0):
    """账单一格：左边撕口半断不断，下沿一道实心的红。"""
    w, h = SEG; k = K(w, h + 4); k.rect(0, 0, w, h, "paper", 0); k.l[:h] = net(w, h, 27, 25, .5, 2800 + v) + .2; k.rect(0, 0, w, 1, "paper", 1.1, "T"); k.rect(0, h - 1, w, h, "paper", -1.3); k.rect(0, h - 5, w, h - 1, "rust", .6); k.rect(0, h - 5, w, h - 4, "rust", 1.7, "T")
    k.rect(0, 0, 1, h, "paper", -1.5); k.rect(1, 0, 2, h, "paper", .9, "L"); k.m[0:3, 0:1] = 0; k.m[h - 3:h, 0:1] = 0; k.rect(0, h, w, h + 3, "ink", -1, "F", 0); im = paint(k); s = k.m == IDX["ink"]; s[:h] = False; im[s] = (6, 9, 10, 110); return im


SHUT = (330, 190)              # 收好的伞那一格，伞杆底端 (伞尖) 起点见 lying()


def lying(f=1.0):
    """伞收拢以后往右上倒下去：f 是倒到几成，0 还竖着。伞尖在 (18, 150)，倒平以后伞把在右上。"""
    k = K(*SHUT); q = math.radians(-24); L = 286 * f; T = (22, 150); P = lambda u, v=0.0: (T[0] + math.cos(q) * u * f - math.sin(q) * v, T[1] + math.sin(q) * u * f + math.cos(q) * v)
    k.line([P(150), P(262)], "metal", .3, 4); k.line([P(150, -1.5), P(262, -1.5)], "metal", 2.4, 1, "T"); k.line([P(-12), P(8)], "metal", .6, 4)
    n = 22; w = lambda t: 4 + 19 * math.sin(min(1, t * 1.06) * math.pi * .60) ** .85; ln = 192
    side = lambda s, a=1.0, b=0.0: [P(ln * i / n, s * w(i / n) * a + b) for i in range(n + 1)]
    body = k.area(side(-1) + side(1)[::-1]); k.put(body, "silk", 0, "F", 1)
    lo = -1.0; seams = []
    for j, (hi, m, l) in enumerate(((-.62, "silk", 1.5), (-.30, "paper", .5), (.02, "silk", .4), (.34, "paper", -.8), (.66, "silk", -.9), (1.0, "silk", -1.9))):
        tw = lambda i, s: w(i / n) * (s + .32 * (i / n - .55) * (1 - abs(s)))
        z = k.area([P(ln * i / n, tw(i, lo)) for i in range(n + 1)] + [P(ln * i / n, tw(i, hi)) for i in range(n, -1, -1)]) & body; k.put(z, m, l + net(*SHUT, 25, 19, .5, 2900 + j), "F", .95); seams.append(k.path([P(ln * i / n, tw(i, hi)) for i in range(n + 1)]) & body); lo = hi
    for e in seams[:-1]: k.shade(e, -1.3); k.shade(np.roll(e, 1, 0) & body & ~e, .8)                                  # 褶缝最后描，不然被下一条布盖成一点一点的
    for j, v in enumerate((-17, -9, 0, 8, 15)): a, b = P(ln - 2, v), P(ln + 9 + (j % 2) * 3, v * .86); k.line([a, b], "metal", .8, 2); k.put(k.disc(*b, 2.2), "metal", 1.8)                      # 八根骨头的尖
    a = k.area([P(104, -23), P(113, -23), P(115, 23), P(106, 23)]) & body; k.put(a, "brass", -.5); k.shade(a & ~np.roll(a, 1, 1), 1.3); k.put(k.disc(*P(110, -4), 3), "brass", 1.6)                               # 捆带
    if f > .55:
        h = k.tube([P(258), P(284), P(300, 6), P(302, 20), P(292, 28)], 6.4, 5.6); form(k, h, "wood", 1.3, 1, top=.28, low=.76); k.put(k.path([P(256, -5), P(256, 5)], 4) & k.solid(), "brass", .6)
    im = paint(k); m = k.m > 0; sh = np.zeros_like(m); sh[7:, 4:] = m[:-7, :-4]; im[sh & ~m] = (6, 9, 10, 125); return im


def puddle():
    """收伞时泼出来的水：当中一大摊，外头溅着几小摊，都带一道亮边。"""
    k = K(300, 150); g = rng(3000)
    for cx, cy, rx, ry, s in ((140, 88, 92, 34, 1), (236, 54, 26, 11, 2), (44, 40, 20, 9, 3), (262, 104, 15, 7, 4), (30, 112, 12, 6, 5), (188, 134, 17, 7, 6)):
        a = k.blob([(cx + rx * (1 + .22 * math.sin(j * 2.1 + s)) * math.cos(j / 11 * math.tau), cy + ry * (1 + .25 * math.cos(j * 1.7 + s * 2)) * math.sin(j / 11 * math.tau)) for j in range(11)]); k.put(a, "silk", 0, "F", .8); k.l[a] += net(300, 150, 37, 15, .6, 3010 + s)[a]; k.shade(a & ~np.roll(a, 1, 0), 2.6); k.shade(a & ~np.roll(a, -1, 0), 1.0)
    im = paint(k); im[..., 3] = np.where(im[..., 3] > 0, 150, 0); return im
