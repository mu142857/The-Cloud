"""上一位见习律师：一头驴。招到你，他就能走了。朝右坐在主角那把椅子上，公用律师袍穿在他身上，墙上的挂钩是空的。
跟鹈鹕、刺猬一样是会动的架子，姿势全是参数，每一步单独打光。穿着袍子时耳朵折在兜帽里，摘下来才弹开。"""
import math

import numpy as np

from oscar_office_kit import IDX, K, W, form, tri

SEAT_X, FEET = 155.0, 228


def facets(seed, cx, cy, amp):
    r = np.random.default_rng(seed); return tri(lambda a, b: r.uniform(-amp, amp, np.broadcast(a, b).shape), cx, cy, seed)


_ROBE, _FUR, _VEST = facets(501, 10, 14, .32), facets(503, 7, 6, .28), facets(505, 8, 9, .28)
mix = lambda a, b, t: tuple(p + (q - p) * t for p, q in zip(a, b))


def gown(k, a, l, **g):
    """公用律师袍的布：黑，厚，灯照上去也亮不了多少。主角穿的那件（oscar_robe.py）是同一块。"""
    form(k, a, "cloth", l, .42, **g); k.take[a & (k.n == 2)] = .5


def leg(k, hip, knee, foot, l, lift=0.0):
    """旧西裤，膝盖鼓出来；底下是蹄子，不穿鞋。"""
    a = k.tube([hip, knee, (foot[0], foot[1] - 7)], 5.4, 3.6); form(k, a, "slate", l - .3); k.shade(k.path([mix(hip, knee, .4), knee, mix(knee, foot, .5)]) & a, -.9); fx, fy = foot
    k.put(k.tube([(fx, fy - 9), (fx, fy - 5)], 2.7), "ass", l - .2, "F"); k.poly([(fx - 3, fy - 6), (fx + 3, fy - 6), (fx + 5, fy - lift * .3), (fx - 3, fy - lift * .1)], "quill", l - .2); k.line([(fx - 2, fy - 5), (fx + 3, fy - 5)], "quill", l + 1.3, 1, "T")


def arm(k, sh, hand, l, robed, bend=1.0):
    """袖子到腕，露出一截前蹄。袍子的袖口是敞的，里头黑；衬衫的袖子卷到肘。"""
    sx, sy = sh; hx, hy = hand; d = math.hypot(hx - sx, hy - sy); slack = max(0, 34 - d); e = ((sx + hx) / 2 - slack * .3 * bend, (sy + hy) / 2 + 4 + slack * .45); vx, vy = hx - e[0], hy - e[1]; v = math.hypot(vx, vy) + 1e-6; vx, vy = vx / v, vy / v; p = lambda u, w: (hx + vx * u - vy * w, hy + vy * u + vx * w)
    f = k.tube([e, p(-2, 0)], 3.3, 2.8); form(k, f, "ass", _FUR + l); k.poly([p(-2, -3), p(4, -3.4), p(6, 0), p(4, 3.4), p(-2, 3)], "quill", l - .2); k.line([p(-1, -3), p(4, -3)], "quill", l + 1.5, 1, "T"); k.line([p(3, 0), p(6, 0)], "quill", l - 1.6)
    if robed:
        a = k.tube([(sx, sy), e, p(-9, 0)], 7.6, 6.4) | k.area([p(-12, -6), p(-5, -6.5), p(-4, 8), p(-13, 7)]); k.shade(np.roll(a, 2, 0) & ~a & k.solid(), -1.2); gown(k, a, np.roll(_ROBE, 7, 1) + l, left=.2, right=.8, top=.3, low=.8); k.put(k.area([p(-6, -5), p(-4, -4), p(-3, 6), p(-6, 6)]) & a, "dark", -1.0); k.shade(k.path([(sx + 2, sy + 4), (e[0], e[1] + 3), p(-9, 5)]) & a, -1.1); k.shade(k.path([p(-12, -5), p(-6, -6)]) & a, 1.0)
    else:
        a = k.tube([(sx, sy), mix((sx, sy), e, .6), mix((sx, sy), e, 1.08)], 6.2, 5.0); k.shade(np.roll(a, 2, 0) & ~a & k.solid(), -1.1); form(k, a, "paper", l - 1.0, left=.25, right=.75, top=.3, low=.8); c = mix((sx, sy), e, .98); k.shade(k.path([(sx + 1, sy + 4), mix((sx, sy), e, .7)]) & a, -1.2); k.shade(k.disc(c[0], c[1], 5.6) & a, .5); k.shade(k.path([(c[0] - 5, c[1] - 2), (c[0] + 4, c[1] - 4)]) & a, -1.5)


def ear(k, base, ang, n, l, wide=3.9, fold=0.0):
    """一片长叶子，根上卷着，里头粉灰，尖上发黑。ang 从正上方往后倒几度，fold 尖上再往下耷几度。"""
    pts = []; x, y = base; q = math.radians(-ang)
    for i in range(7): pts.append((x, y)); t = i / 6; a = q - math.radians(fold) * t * t; x += math.sin(a) * n / 6; y -= math.cos(a) * n / 6
    w = [wide * v for v in (.62, .95, 1.0, .95, .78, .5, .12)]; nx = [math.cos(q - math.radians(fold) * (i / 6) ** 2) for i in range(7)]; ny = [math.sin(q - math.radians(fold) * (i / 6) ** 2) for i in range(7)]
    a = k.area([(p[0] - v * c, p[1] - v * s) for p, v, c, s in zip(pts, w, nx, ny)] + [(p[0] + v * c, p[1] + v * s) for p, v, c, s in zip(pts, w, nx, ny)][::-1]); form(k, a, "ass", _FUR + l, top=.1)
    b = k.area([(p[0] - v * .15 * c, p[1] - v * .15 * s) for p, v, c, s in list(zip(pts, w, nx, ny))[1:6]] + [(p[0] + v * .68 * c, p[1] + v * .68 * s) for p, v, c, s in list(zip(pts, w, nx, ny))[1:6]][::-1]) & a; k.put(b, "blush", l - 1.3, "R"); k.shade(k.path(pts[1:5]) & b, -.9); k.put(k.disc(*pts[6], 3.2) & a, "quill", l + .2, "F")


def head(k, hx, hy, nod, ears, blink, jaw, robed, l=.0):
    """长脸，嘴头是白的。眼皮总耷着一半。"""
    q = math.radians(nod); c, s = math.cos(q), math.sin(q); P = lambda u, v: (hx + u * c - v * s, hy + u * s + v * c)
    if not robed: ear(k, P(-5, -6), 34 + 50 * (1 - ears) - nod * .3, 27, l - .9, 3.6, 26 * (1 - ears)); 
    skull = k.blob([P(-8, -1), P(-5, -7.5), P(2, -9), P(10, -6.5), P(19, -3.5), P(26, -3), P(29.5, 1), P(29, 6), P(24, 8.5), P(16, 7), P(9, 9.5), P(0, 10), P(-7, 6)], 5); form(k, skull, "ass", _FUR + l + .1, left=.18, right=.86, top=.2, low=.8)
    k.shade(k.area([P(1, 3), P(9, 2), P(14, 6), P(8, 9), P(0, 9)]) & skull, -.7); k.shade(k.path([P(8, -5), P(20, -2)]) & skull, .8)
    m = k.blob([P(19, -4), P(26, -4), P(31, 1), P(30, 7), P(24, 9), P(19, 6), P(17.5, 1)], 5) & skull; k.put(m, "feather", l - 1.1, "F"); k.n[m & np.roll(~m, 2, 0)] = 1; k.shade(k.area([P(20, 5), P(30, 4), P(29, 9), P(20, 9)]) & m, -.9); k.shade(k.path([P(18, -2), P(17, 3), P(19, 7)]) & skull, -.7)
    if jaw: k.poly([P(20, 6), P(28, 6), P(26, 7 + jaw), P(20, 7 + jaw * .6)], "dark", -1); k.poly([P(18, 7 + jaw * .5), P(26, 7 + jaw), P(24, 10 + jaw), P(17, 9 + jaw * .4)], "feather", l - 2.0)
    k.line([P(28.5, 5), P(24, 5.8), P(20, 5)], "ink", .4, 1, "F", .3); a = P(26, -.5); k.rect(a[0], a[1], a[0] + 2, a[1] + 1, "ink", .2, "F", .2)
    e = k.blob([P(1, -4), P(5, -6), P(9, -4), P(9, 0), P(4, 1.5), P(1, 0)], 4) & skull; k.put(e, "feather", l - 1.9, "F")                              # 眼圈
    x, y = P(5, -2); x, y = round(x), round(y)
    if blink: k.rect(x - 1, y + 1, x + 3, y + 2, "ink", .3, "F", 0)
    else: k.rect(x - 1, y, x + 3, y + 2, "paper", .6, "L"); k.rect(x + 1, y, x + 3, y + 2, "ink", -1, "F", 0); k.rect(x - 2, y - 1, x + 3, y, "ass", l - 1.6); k.rect(x - 1, y + 2, x + 2, y + 3, "blush", l - 1.6)
    if not robed:
        k.poly([P(-7, -3), P(-6, -10), P(-1, -13), P(5, -10), P(6, -6), P(1, -8), P(-3, -6)], "quill", l + .3); k.line([P(-4, -10), P(1, -11), P(4, -8)], "quill", l + 1.6, 1, "T"); ear(k, P(0, -7), 6 + 74 * (1 - ears) - nod * .3, 29, l + .3, 4.2, 30 * (1 - ears))
    return P


def held(k, at, sway=0.0, bottom=222, slack=0.0):
    """脱下来的袍子，两只手拎着肩膀展在身前：兜帽从领口往外耷着，两只空袖子垂在两边，下摆快到地。at 是两个肩膀的正中，slack 递出去以后近处那肩松下来几格。"""
    x, y = at; w = lambda v: sway * np.clip((v - y) / (bottom - y), 0, 1) ** 1.6; g = lambda *p: [(x + a + w(y + b), y + b) for a, b in p]; L = bottom - y; rough = np.roll(_ROBE, 5, 1)
    for s_, l in ((-1, .1), (1, -.5)):                                                                                             # 袖子：从肩头垂下来，袖口敞着
        z = slack if s_ < 0 else 0; e = k.area(g((s_ * 11, 1 + z), (s_ * 16, 3 + z), (s_ * 18.5, 20 + z), (s_ * 18, 35 + z), (s_ * 10.5, 36 + z), (s_ * 10, 16 + z))); gown(k, e, rough + l + .5, left=.2, right=.8, top=.1, low=.9); k.put(k.area(g((s_ * 17.5, 33 + z), (s_ * 11, 34 + z), (s_ * 11.5, 37 + z), (s_ * 17, 36.5 + z))), "dark", -1.0); k.shade(k.path(g((s_ * 12.5, 6 + z), (s_ * 12.5, 32 + z))) & e, -.9)
    b = k.area(g((-13, slack), (-6, 2 + slack * .4), (0, 4), (6, 2), (13, 0), (13.5, 14), (14, 30), (16, L - 3), (13, L), (8, L - 2), (3, L + 1), (-2, L - 1), (-7, L + 1), (-12, L - 1), (-16, L - 3), (-14.5, 30), (-13.5, 14))); k.shade(np.roll(b, 2, 1) & ~b & k.solid(), -.8); gown(k, b, rough + .7, left=.25, right=.8, top=.05, low=.97)
    for z, l in (([(-7, 5), (-11, L - 2), (-6, L - 1)], -1.2), ([(3, 8), (0, L - 1), (5, L)], -1.2), ([(9, 6), (9, L - 3), (12, L - 1)], -.9)): k.shade(k.area(g(*z)) & b, l)                          # 从肩上一路垂到底的大褶
    for z, l in (([(-10, 4), (-13, L - 5)], 1.0), ([(-3, 9), (-4, L - 3)], .9), ([(7, 7), (7, L - 4)], .8)): k.shade(k.path(g(*z)) & b, l)
    k.shade(k.path(g((-15, L - 3), (-6, L - 1), (4, L - 1), (15, L - 3))) & b, -.8)
    h = k.blob(g((-7.5, 1 + slack * .4), (0, -2.5), (7.5, 1), (8, 9), (4.5, 17), (0, 21), (-4.5, 17), (-8, 9 + slack * .4)), 6); k.shade(np.roll(h, 2, 0) & ~h & b, -1.3); gown(k, h, rough + 1.1, left=.25, right=.8, top=.12, low=.85); v = k.blob(g((-4.5, 3), (0, 1), (4.5, 3), (4, 9), (0, 13), (-4, 9)), 6) & h; k.put(v, "ink", -1.0, "F", 0); k.shade(h & ~v & np.roll(v, 1, 0), 1.1); k.shade(h & ~v & np.roll(v, 1, 1), .8)      # 兜帽，口朝外
    for z in (-13, 13): p = g((z, 1 + (slack if z < 0 else 0)))[0]; k.shade(k.disc(p[0], p[1] + 2, 3) & k.solid(), .7)


def case(k, at, l=0.0):
    """公文包，角磨白了，锁扣坏了一只，用绳子捆着。at 是提手。"""
    x, y = at; k.line([(x - 4, y + 5), (x - 3, y), (x + 3, y), (x + 4, y + 5)], "wood", l + .4, 2); a = k.blob([(x - 13, y + 5), (x, y + 4), (x + 13, y + 5), (x + 14, y + 14), (x + 12, y + 23), (x, y + 24), (x - 12, y + 23), (x - 14, y + 14)], 5); form(k, a, "wood", l + .7, top=.14, low=.88); k.shade(k.area([(x - 13, y + 5), (x + 13, y + 5), (x + 7, y + 13), (x - 6, y + 13)]) & a, .6); k.line([(x - 13, y + 7), (x - 6, y + 14), (x + 7, y + 14), (x + 13, y + 7)], "wood", l - 1.3); k.rect(x - 1, y + 13, x + 2, y + 16, "brass", l + .6, "L")
    k.line([(x + 6, y + 4), (x + 7, y + 14), (x + 6, y + 24)], "manila", l + .2); k.shade(k.disc(x - 12, y + 22, 3) & a, 1.4); k.shade(k.disc(x + 12, y + 22, 3) & a, .9)


def donkey(x=0.0, sit=1.0, walk=None, robed=True, up=0.0, lean=0.0, at=(0, 0), nod=30.0, ears=1.0, blink=False, jaw=0.0, near=(30, 187), far=None, hold=False, bag=None, sway=0.0, cowl=None):
    """朝右。at 头挪几格；nod 低头几度；near/far 两只前蹄在哪（相对身子正中，绝对行）；hold 近处胳膊上搭着袍子；bag 公文包的提手在哪，近处那只手提着它；cowl 袍子还穿着、兜帽已经放下来。"""
    cowl = robed if cowl is None else cowl
    k = K(); o = SEAT_X + x; st = 1 - sit; q = abs(math.sin(walk * math.tau)) * 1.4 if walk is not None else 0; rise = 17 * st + up - q; g = lambda *p: [(o + a + lean * np.clip((202 - b) / 42, 0, 1.2), b - rise) for a, b in p]; hip = 203 - rise
    for i, (dx, l) in enumerate(((4, -1.1), (-2, 0))):
        if sit > .5: leg(k, (o + dx - 2, 202 - rise), (o + 13 + dx, 201 - rise), (o + 11 + dx, FEET), l)
        else:
            f, h = o + dx, 0.0
            if walk is not None:
                w = (walk + i * .5) % 1
                if w < .6: f += 13 - 26 * w / .6
                else: v = (w - .6) / .4; f += -13 + 26 * v * v * (3 - 2 * v); h = 8 * math.sin(v * math.pi)
            leg(k, (o + dx * .8, hip), ((o + dx + f) / 2 + 3 + h * .5, (hip + FEET) / 2 - h * .4), (f, FEET - h), l, h)
    sh = g((-1, 171))[0]; fsh = (sh[0] + 6, sh[1] - 1)
    if bag and bag[1] > 202.5 and bag[0] < -12: case(k, (o + bag[0], bag[1]), -.5)            # 搁在地上的
    if far: arm(k, fsh, (o + far[0], far[1]), -1.1, robed)
    # 身子
    if robed:
        b = k.blob(g((-10, 167), (1, 161), (11, 167), (14, 182), (17, 197), (24, 206), (23, 221), (10, 223), (-6, 222), (-19, 224), (-20, 208), (-16, 188))) if sit > .5 else k.blob(g((-10, 167), (1, 161), (11, 167), (13, 184), (15, 208), (18, 232), (4, 235), (-8, 233), (-18, 235), (-16, 208), (-14, 186)))
        gown(k, b, np.roll(_ROBE, int(x), 1) + .3, left=.3, right=.76, low=.985); bot = 222 if sit > .5 else 233
        for z, l in (([(-5, 176), (-15, bot), (-9, bot)], -1.1), ([(5, 178), (4, bot), (10, bot)], -.9), ([(-12, 178), (-17, bot - 2)], .9), ([(1, 178), (-3, bot - 1)], .8), ([(11, 184), (17, bot - 3)], .7)): k.shade((k.area(g(*z)) if len(z) > 2 else k.path(g(*z))) & b, l)
        k.shade(k.path(g((-18, bot), (-6, bot - 1), (10, bot), (20, bot - 2))) & b, -.9); p = g((5, 180))[0]; k.rect(p[0], p[1], p[0] + 7, p[1] + 8, "manila", .5, "L"); k.rect(p[0] + 2, p[1] + 3, p[0] + 5, p[1] + 4, "slate", 0)
    else:
        b = k.blob(g((-9, 167), (0, 162), (9, 166), (12, 178), (12, 192), (9, 204), (-9, 204), (-12, 191), (-12, 176))); form(k, b, "paper", -1.0, left=.3, right=.74); v = k.area(g((-14, 172), (-4, 164), (5, 178), (6, 166), (14, 172), (14, 205), (4, 201), (1, 207), (-14, 203))) & b; form(k, v, "moss", _VEST - .2, left=.3, right=.74, top=.08, low=.9)
        k.shade(k.area(g((-4, 182), (-11, 204), (-4, 204))) & v, -.8); k.shade(k.path(g((-9, 174), (-11, 198))) & v, .8); k.line(g((5, 179), (4, 203)), "moss", -1.7); [k.rect(o + 5, y - rise, o + 7, y + 1 - rise, "brass", .2, "L") for y in (184, 191, 198)]
        k.poly(g((3, 168), (7, 168), (8, 181), (5, 186), (3, 180)), "rust", .3, "F"); k.line(g((3, 170), (4, 180)), "rust", 1.5, 1, "L"); k.line(g((-8, 205), (9, 205)), "wood", -.6)
    # 脖子、头
    hx, hy = g((7, 144))[0]; hx += at[0]; hy += at[1]; c = g((0, 170))[0]
    n = k.tube([c, (c[0] - 1, c[1] - 11), (hx - 2, hy + 3)], 7.4, 6.6); form(k, n, "ass", _FUR - .1, left=.3, right=.8, top=.05); 
    if not cowl:
        m = [(c[0] - 7, c[1] - 1), (c[0] - 9, c[1] - 12), (hx - 9, hy - 2), (hx - 4, hy - 8), (hx - 4, hy + 2), (c[0] - 5, c[1] - 10)]; k.poly(m, "quill", .2); k.line([m[0], m[1], m[2]], "quill", 1.4, 1, "L"); r = k.blob(g((-14, 172), (-15, 163), (-8, 158), (0, 163), (8, 164), (11, 171), (4, 177), (-6, 176)), 6) if robed else k.blob(g((-8, 170), (-6, 164), (2, 166), (8, 165), (9, 170), (3, 173), (-3, 172)), 5)
        if robed: gown(k, r, .8, top=.3); k.shade(k.path(g((-12, 168), (-3, 171), (7, 169))) & r, -1.2)
        else: form(k, r, "paper", -.2, top=.4)
    was = k.solid(); P = head(k, hx, hy, nod, ears, blink, jaw, cowl, .0 if cowl else 2.5)
    if not cowl:                                                                           # 灯在他左后头：后脑勺、耳朵、鬃毛、下巴底下勾一道暖边，脸上也沾一点
        z = k.solid(); yy = np.arange(270)[:, None]; up_ = z & (yy < hy + 22) & (np.arange(W) < hx + 34); e = up_ & (np.roll(~z, 1, 1)); under = up_ & np.roll(~z, -1, 0) & (np.arange(W) > hx + 2) & (yy > hy); k.put(e, "manila", 4.2, "F"); k.put(under & ~e, "manila", 2.6, "F"); k.put(up_ & np.roll(e, 1, 1) & ~e, "wood", 4.0, "F"); k.put(up_ & np.roll(under, -1, 0) & ~under & (k.m == IDX["ass"]), "wood", 3.2, "F")
        x, y = P(5, -2); x, y = round(x), round(y)
        if not blink: k.rect(x - 2, y - 1, x + 3, y, "ink", .4, "F", 0); k.rect(x - 2, y, x + 1, y + 2, "paper", 7, "F"); k.rect(x + 1, y, x + 3, y + 2, "ink", -1, "F", 0); k.rect(x + 1, y, x + 2, y + 1, "paper", 8, "F")
    if cowl:                                                                               # 兜帽：耳朵折在里头，顶上鼓着两个包
        H = lambda *p: [(hx + a, hy + b) for a, b in p]; t = nod * .12
        a = k.blob(H((10 + t, -11), (6, -16), (0, -18.5), (-6, -17.2), (-12, -17.8), (-17, -12), (-19, -3), (-18, 9), (-17, 22), (-6, 29), (6, 27), (11, 19), (7, 12), (1, 7), (-1, -1), (4, -7), (11 + t, -7)), 6); k.shade(np.roll(a, 2, 0) & ~a & k.solid(), -1.1); k.shade(np.roll(a, 3, 1) & ~a & k.solid(), -.9); gown(k, a, np.roll(_ROBE, 11, 1) + .7 + 1.3 * np.clip((hy + 2 - np.arange(270)[:, None]) / 14, 0, 1), left=.34, right=.86, top=.2, low=.84)
        for z, l in (([(-5, -14), (-8, -2), (-13, 9), (-10, -5)], -.8), ([(-15, 2), (-11, 18), (0, 25), (-7, 14)], -.9), ([(-13, -13), (-16, -4), (-15, 6)], .7), ([(5, 8), (-1, 15), (-10, 19)], .7), ([(-6, -17), (-5, -14)], -.7)): k.shade((k.area(H(*z)) if len(z) > 3 else k.path(H(*z))) & a, l)
        lip = a & np.roll(~a, -1, 1) & (np.arange(W) > hx - 2) & (np.arange(270)[:, None] > hy - 8) & (np.arange(270)[:, None] < hy + 20); k.shade(lip, 1.3)
        top = a & (np.roll(~a, 1, 0) | np.roll(~a, 1, 1) | np.roll(~a, -1, 1)) & (np.arange(270)[:, None] < hy + 14); k.shade(top, 1.7); k.shade(a & np.roll(top, 1, 0) & ~top, .6)      # 窗外的冷光顺着帽顶勾一道，不然沉进墙里
        v = k.solid() & np.roll(a, 3, 1) & ~a & (k.m == IDX["ass"]); k.shade(v, -1.2)
    # 近处的前蹄
    if hold:                                                                               # 先画袍子，两只前蹄捏在肩头上
        slack = max(0, near[1] - far[1]) if far else 0; held(k, (o + (near[0] + (far[0] if far else near[0] + 26)) / 2, min(near[1], far[1] if far else near[1])), sway, slack=slack)
        for q in ((far, -1.0), (near, .2)):
            if q[0]: hx_, hy_ = o + q[0][0], q[0][1]; k.poly([(hx_ - 3, hy_ - 3), (hx_ + 3, hy_ - 4), (hx_ + 4, hy_ + 1), (hx_ + 1, hy_ + 4), (hx_ - 3, hy_ + 2)], "quill", q[1]); k.line([(hx_ - 2, hy_ - 3), (hx_ + 3, hy_ - 3)], "quill", q[1] + 1.8, 1, "T")
    if bag and not (bag[1] > 202.5 and bag[0] < -12): case(k, (o + bag[0], bag[1]), .2)
    if near: arm(k, sh, (o + near[0], near[1]), .4, robed)
    k.l[k.n == 3] += 1.0; a = k.solid(); far_ = np.arange(W) > o - 9; e = a & far_ & (np.roll(~a, -1, 1) | np.roll(~a, 1, 0) & (np.arange(270)[:, None] < hy + 10)); k.l[e] += .9; k.take[e] *= .6; return k          # 窗那边勾过来的一道，顶上和右边连着，不断成点


WALK, STEP = 8, 5.4            # 几格走完两步，一格走几像素
SPOT, OUT = 124, 462           # 绕到桌前站哪儿，走到哪儿出门（都从椅子算）


def acts():
    """每个动作一格一格的参数，100 毫秒一格。"""
    A = {}; floor = dict(bag=(-21, 204)); s = lambda **k: floor | dict(nod=30, at=(3, 3)) | k; st = lambda **k: dict(x=SPOT, sit=0, nod=12) | k
    A["idle"] = [s(near=(30 + (0, 1, 2, 1, 0, 0, 1, 2, 2, 1, 0, 0)[i], 187), nod=30 + (0, 0, 0, 1, 2, 3, 4, 5, 6, 6, 2, 0)[i], at=(3, 3 + (0, 0, 0, 0, 0, 1, 1, 2, 2, 2, 1, 0)[i]), blink=5 <= i <= 9) for i in range(12)]          # 填着表，困得头往下掉
    A["see"] = [s(nod=n, at=(3, y)) for n, y in ((24, 2), (15, 1), (8, 0), (5, 0))]
    A["wait"] = [s(nod=5 + (i in (4, 5, 6)), at=(3, 0), blink=i == 9) for i in range(12)]
    A["point"] = [s(nod=n, at=(4, 1), near=(x, 186)) for n, x in ((10, 33), (16, 38), (20, 42), (20, 44), (18, 44))]
    A["rest"] = [s(nod=18 - (i > 5), at=(4, 1), near=(44, 186), blink=i == 8) for i in range(10)]
    A["turn"] = [s(nod=n, at=(3, 2), near=p) for n, p in ((18, (38, 185)), (22, (30, 185)), (25, (24, 186)), (26, (23, 184)), (24, (24, 183)), (20, (28, 186)), (12, (32, 187)), (6, (31, 187)))]          # 把桌上那块工牌翻个面
    A["rise"] = [dict(nod=22, at=(1, 2), near=(4, 196), **floor), dict(nod=26, at=(-1, 4), lean=-3, near=(-14, 203), **floor), dict(sit=.85, nod=24, at=(-1, 3), lean=-2, near=(-18, 202), bag=(-18, 202)), dict(sit=.6, nod=18, near=(-16, 199), bag=(-16, 199)), dict(sit=.45, nod=14, near=(-12, 199), bag=(-12, 199)), dict(sit=.2, nod=12, near=(-9, 200), bag=(-9, 200)), dict(sit=0, nod=10, near=(-7, 201), bag=(-7, 201))]
    def go(a, b, **k):
        n = round((b - a) / STEP); out = []
        for i in range(n + 1): w = i / WALK; z = 2.2 * math.sin(w * math.tau); out.append(dict(x=a + (b - a) * i / n, sit=0, walk=w, near=(-6 + z, 201), bag=(-6 + z, 201), nod=9 + 2 * math.cos(w * math.tau * 2)) | k)
        return out
    A["walk"] = go(0, SPOT); hands = lambda n, f, **k: st(robed=False, hold=True, near=n, far=f, **floor, **k)
    A["off"] = [st(near=(-7, 201), bag=(-7, 201)), st(near=(-17, 203), lean=-2, nod=18, **floor), st(near=(-8, 184), **floor), st(near=(6, 160), **floor), st(near=(9, 146), nod=16, **floor),
        st(near=(-3, 152), cowl=False, ears=.12, nod=16, **floor), st(near=(-9, 164), cowl=False, ears=.6, nod=12, **floor), st(near=(-2, 180), cowl=False, ears=1.12, nod=8, **floor), st(near=(8, 178), cowl=False, ears=.93, nod=8, blink=True, **floor), st(near=(8, 174), cowl=False, nod=12, **floor),
        hands((4, 180), (26, 180), nod=16, sway=-2), hands((11, 172), (36, 171), nod=14, sway=-4), hands((18, 166), (44, 165), sway=-2), hands((20, 166), (46, 165), sway=1)]
    A["hold"] = [hands((20, 166), (46, 165), sway=1.6 * math.sin(i / 10 * math.tau), blink=i == 7, ears=1 - .05 * (i in (3, 4))) for i in range(10)]
    A["give"] = [st(robed=False, near=n, far=f, nod=d, **floor) for n, f, d in (((24, 168), (46, 168), 14), ((16, 180), (32, 180), 12), ((4, 194), (18, 194), 10))]
    A["pick"] = [st(robed=False, near=(-12, 201), lean=-2, nod=16, **floor), st(robed=False, near=(-20, 204), lean=-3, nod=22, **floor), st(robed=False, near=(-14, 201), bag=(-14, 201), lean=-1, nod=14), st(robed=False, near=(-7, 201), bag=(-7, 201), nod=8)]
    A["out"] = go(SPOT, OUT, robed=False, nod=4); return A


def cloak(sway):
    """离了他的手、往主角身上落的那件，和 hold 里的是同一件。"""
    k = K(); held(k, (SEAT_X + SPOT + 33, 165), sway, slack=1); return k


def badge(turn):
    """桌沿上那块工牌：0 扣着，1、2 正翻起来，3 正面朝上，照片那格是空的。"""
    k = K(); x, y = 174, 189
    if turn == 1: k.poly([(x, y - 4), (x + 11, y - 5), (x + 11, y), (x, y)], "slate", .6, "T"); k.line([(x, y - 4), (x + 11, y - 5)], "paper", 1.6); return k
    if turn == 2: k.poly([(x, y - 8), (x + 11, y - 8), (x + 11, y), (x, y)], "paper", -.6); k.line([(x, y - 8), (x + 11, y - 8)], "paper", 2.0); return k
    k.poly([(x + 2, y - 5), (x + 12, y - 5), (x + 11, y), (x, y)], "paper" if turn else "slate", .8 if turn else .2, "T"); k.line([(x, y), (x + 11, y)], "dark", .4)
    if turn: k.poly([(x + 3, y - 4), (x + 5, y - 4), (x + 4, y - 2), (x + 2, y - 2)], "dark", 1.4, "T"); k.line([(x + 7, y - 4), (x + 10, y - 4)], "slate", -.6, 1, "T"); k.line([(x + 6, y - 2), (x + 8, y - 2)], "slate", -.6, 1, "T"); k.put(k.area([(x + 9, y - 2), (x + 11, y - 2), (x + 10, y), (x + 9, y)]), "rust", 1.2, "T")
    else: k.line([(x + 5, y - 4), (x + 8, y - 4)], "metal", 1.8, 1, "T")
    return k


def paper(stamped=0):
    """桌上那张入职的纸：压在一摞底稿上，朝主角那边翘起一个角。印过以后上头多一圈橘红的吸盘印。"""
    k = K(); k.poly([(260, 187), (290, 186), (291, 190), (259, 190)], "manila", -.4); k.line([(260, 188), (290, 188)], "manila", -1.8); k.poly([(263, 185), (287, 184), (292, 181), (293, 183), (288, 187), (262, 187)], "paper", .9, "T"); k.line([(263, 187), (288, 187), (293, 183)], "paper", -1.4); k.line([(267, 185), (276, 185)], "slate", .4)
    if stamped: k.poly([(280, 184), (285, 183), (286, 185), (281, 186)], "rust", 1.6, "T")
    return k
