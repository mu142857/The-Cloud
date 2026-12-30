"""见习律师事务所第二位客户：一只刺猬，和那把免费的伞。跟鹈鹕一样是会动的架子，姿势全是参数，每一步单独打光。
伞是真的八根伞骨：open_ 一变，伞骨往外撑，布跟着绷紧或者塌进两根骨头中间。oscar_office_export.py 叫它出图。"""
import math

import numpy as np

from oscar_office_kit import IDX, K, W, form, rim, tri

SEAT_X = 335.0
FEET = 228
UP, DOWN = 206, 217            # 坐着、站着时大衣下摆在哪一行。腿短，坐上椅子反而高了
MEND = lambda a, b, t: tuple(p + (q - p) * t for p, q in zip(a, b))


def facets(seed, cx, cy, amp):
    r = np.random.default_rng(seed); return tri(lambda a, b: r.uniform(-amp, amp, np.broadcast(a, b).shape), cx, cy, seed)


_COAT, _FUR, _SILK = facets(401, 8, 10, .3), facets(403, 6, 6, .3), facets(405, 10, 8, .28)


# ---------------------------------------------------------------- 伞

RIB, POLE = 41.0, 60.0         # 一根伞骨多长；手到伞顶多远


def brolly(k, hand, ang=0.0, open_=1.0, strip=0, sway=0.0, wet=0, hook=True, spin=0.0):
    """hand 握着的地方；ang 往右歪几度，180 就是伞尖朝下。strip 计价器吐出来的账单多长；wet 从伞沿往下淌的水走到第几格。"""
    q = math.radians(ang); c, s = math.cos(q), math.sin(q); P = lambda u, v: (hand[0] + u * c + v * s, hand[1] + u * s - v * c)       # u 横着，v 顺着伞杆往上
    if hook:                                                                                                   # 弯把
        h = [P(0, 4), P(0, -8), P(1, -13), P(5, -15), P(8, -12), P(8, -9)]; k.line(h, "wood", .9, 3, "F"); k.line([(x - 1, y) for x, y in h[:4]], "wood", 2.4, 1, "L")
    k.line([P(0, 4), P(0, POLE)], "metal", .6, 2); k.line([(P(0, 4)[0], P(0, 4)[1]), P(0, POLE)], "metal", 2.0, 1, "L")
    th = math.radians(5 + 69 * open_); r, d = RIB * math.sin(th), RIB * math.cos(th); sag = 1 - open_; bow = .62 + .20 * open_
    def rib(f, n=8):                                                                                           # 第 f 根骨头，f 是绕着伞杆转到几度（弧度）
        x, y = r * math.cos(f), 3.2 * math.sin(f) * open_; o = []
        for i in range(n + 1): t = i / n; e = 1 - (1 - t) ** (1 / bow) if t < 1 else 1; o.append((x * (t * .30 + .70 * math.sin(t * math.pi / 2)), POLE - d * (t * .25 + .75 * t * t) - y * t))
        return o
    fs = [math.tau * (i + .5 + spin) / 8 for i in range(9)]
    def panel(i, back):
        a, b = rib(fs[i]), rib(fs[i + 1]); m = (fs[i] + fs[i + 1]) / 2; mx = r * math.cos(m) * (1 - .55 * sag); my = POLE - d * (.90 - .30 * sag) - 3.2 * math.sin(m) * open_ + 3.4 * open_ * (1 if not back else .3)
        e0, e1 = a[-1], b[-1]; edge = [(e0[0] * (1 - t) ** 2 + 2 * (2 * mx - (e0[0] + e1[0]) / 2) * t * (1 - t) + e1[0] * t * t, e0[1] * (1 - t) ** 2 + 2 * (2 * my - (e0[1] + e1[1]) / 2) * t * (1 - t) + e1[1] * t * t) for t in (.15, .3, .5, .7, .85)]
        z = k.area([P(*p) for p in a + edge + b[::-1]]); mat = ("silk", "paper")[i % 2]; side = math.cos(m) * c
        l = (-1.2 if back else 1.35 - .95 * max(0, side) + .35 * max(0, -side)) - (.1 if mat == "paper" else 0) - sag * .3; k.put(z, mat, l + _SILK, "U" if back else ("T" if abs(ang) < 60 else "F"), .8); return a, b, z, edge
    if open_ < .12:
        n = 13; w = lambda t: 1.2 + 5.6 * math.sin(min(1, t * 1.12) * math.pi * .62) ** .9; top, end = POLE - 1, POLE - RIB
        z = k.area([P(-w(i / n), top - (top - end) * i / n) for i in range(n + 1)] + [P(w(i / n), top - (top - end) * i / n) for i in range(n, -1, -1)]); k.put(z, "silk", .7 + _SILK, "F", .85)
        for t, m, l in ((-.62, "silk", 1.5), (-.15, "paper", -.1), (.30, "paper", -1.0), (.72, "silk", -1.0)):
            q0 = k.area([P(0, top)] + [P(w(i / n) * (t - .24 + .55 * (i / n - .5)), top - (top - end) * i / n) for i in range(n + 1)] + [P(w(i / n) * (t + .20 + .55 * (i / n - .5)), top - (top - end) * i / n) for i in range(n, -1, -1)]) & z; k.put(q0, m, l, "F", .85)
        for t in (-.9, -.3, .3, .85): a = P(5.6 * t, end + 1); b = P(5.0 * t, end - 3); k.line([a, b], "metal", 1.4)                       # 伞骨的尖从布底下露出来
        v = POLE - RIB * .55; k.line([P(-6, v), P(6, v + 1)], "brass", -.6, 2)                                            # 捆带
        k.line([P(0, POLE - 1), P(0, POLE + 5)], "metal", .8, 2)
    for i in range(8 if open_ >= .12 else 0):
        if math.sin((fs[i] + fs[i + 1]) / 2) > 0: panel(i, True)
    front = [i for i in range(8) if math.sin((fs[i] + fs[i + 1]) / 2) <= 0] if open_ >= .12 else []
    for i in sorted(front, key=lambda i: -abs(math.cos((fs[i] + fs[i + 1]) / 2))):
        a, b, z, edge = panel(i, False)
        k.shade(k.path([P(*p) for p in [a[-1]] + edge + [b[-1]]]) & z, -.9)                                      # 布边卷着，暗一道
        for g, v in ((a, .8), (b, -.7)): k.shade(k.path([P(*p) for p in g]) & z, v)                              # 骨头把布顶起来：朝光一道亮，背光一道暗
        if sag > .25: k.shade(k.path([P(*MEND(a[2], b[2], .5)), P(*edge[2])]) & z, -1.1)                       # 收起来的布往里塌的那道折
    for i in front + [f + 1 for f in front[-1:]]:
        t = rib(fs[i % 9])[-1]; x, y = P(*t); k.rect(x - .5, y - .5, x + .5, y + 1.5, "metal", 1.8, "F")
    if front: k.line([P(0, POLE - 1), P(0, POLE + 5)], "metal", .8, 2); k.line([P(-1, POLE - 1), P(2, POLE - 1)], "brass", .4, 2)
    # 计价器：夹在伞杆上的小铜盒，账单从底下吐出来，自己打着卷
    b = P(0, 12); k.rect(b[0] - 4, b[1] - 4, b[0] + 5, b[1] + 4, "brass", -.5, "F"); k.rect(b[0] - 4, b[1] - 4, b[0] + 5, b[1] - 3, "brass", 1.2, "T"); k.rect(b[0] - 2, b[1] - 1, b[0] + 3, b[1] + 1, "ink", .6, "F", 0)
    if strip:
        pts = []; x, y = b[0] + 1, b[1] + 4
        for i in range(int(strip)): pts.append((x + sway * (i / 10) ** 1.5 + 1.6 * math.sin(i / 5.5 + 1), y + i))
        z = np.zeros_like(k.solid())
        for i, (px, py) in enumerate(pts): z |= k.box(px - 1.5, py, px + 2.5, py + 1)
        k.put(z, "paper", .3 + .9 * np.sin(np.arange(k.h) / 5.5 + 1)[:, None] * np.ones(k.w), "F", .9)
        px, py = pts[-1]; e = k.disc(px + 3, py + 1, 3.4); k.put(e, "paper", -.2, "F", .9); k.put(k.disc(px + 3, py + 1, 1.5), "paper", -1.8, "F", .6)      # 末了一个卷
    if wet and front:                                                                                                    # 伞沿的水聚成一滴，往下掉
        for i, j in ((front[0], 0), (front[len(front) // 2], 2), (front[-1] + 1, 4)):
            x, y = P(*rib(fs[i % 9])[-1]); f = (wet + j) % 7; k.rect(x, y + 2 + f * f * .8, x + 1, y + 4 + f * f * .8 + min(2, f * .5), "silk", 3.6, "F", .5)


def splash(k, at, n, seed, reach, lift=0.0):
    """甩出去的水：大大小小几颗，越远越小。"""
    r = np.random.default_rng(seed)
    for i in range(n):
        a = r.uniform(-2.9, -.25); d = reach * r.uniform(.55, 1.1); x, y = at[0] + d * math.cos(a) * 1.5, at[1] + d * math.sin(a) * .8 + reach * reach * .012 - lift; w = 2 if d < reach * .75 else 1; k.rect(x, y, x + w, y + 2, "silk", 3.4, "F", .6)


# ---------------------------------------------------------------- 刺猬

def boot(k, x, y, s, l, tilt=0.0):
    """雨靴。x, y 是脚底正中；tilt 脚尖往下耷几度。"""
    q = math.radians(tilt); c, n = math.cos(q), math.sin(q); P = lambda u, v: (x - s * (u * c - v * n), y + u * n + v * c)
    a = k.blob([P(-4, -10), P(2, -10), P(3, -5), P(8, -4), P(9, -1), P(7, 0), P(-4, 0), P(-5, -4)], 4); form(k, a, "boot", l, .7, top=.18, low=.86); k.line([P(-4, 0), P(8, 0)], "wood", -.4); k.shade(k.path([P(-4, -9), P(2, -9)]) & a, -1.2); k.line([P(4, -4), P(6, -3)], "boot", l + 1.8, 1, "T")


def paw(k, sh, hand, l, grip=True):
    sx, sy = sh; hx, hy = hand; d = math.hypot(hx - sx, hy - sy); e = max(0, 22 - d); m = ((sx + hx) / 2 + e * .1, (sy + hy) / 2 + 2 + e * .55)
    a = k.tube([(sx, sy), m, MEND((hx, hy), m, .22)], 6.2, 4.3); k.shade(np.roll(a, 2, 0) & ~a & k.solid(), -1.2); form(k, a, "coatb", l, left=.24, right=.78, top=.32, low=.82)
    k.shade(k.path([(sx, sy + 2), MEND(m, (hx, hy), .4)]) & a, -.8); v = math.hypot(hx - m[0], hy - m[1]) + 1e-6; ux, uy = (hx - m[0]) / v, (hy - m[1]) / v
    c = k.path([(hx - ux * 5 - uy * 4, hy - uy * 5 + ux * 4), (hx - ux * 5 + uy * 4, hy - uy * 5 - ux * 4)], 2) & (a | k.disc(hx - ux * 5, hy - uy * 5, 5)); k.put(c, "coatb", l + 1.2, "F")
    z = k.blob([(hx - 4, hy - 2), (hx - 1, hy - 4), (hx + 3, hy - 3), (hx + 4, hy + 1), (hx + 1, hy + 4), (hx - 3, hy + 3)], 4); form(k, z, "blush", l + .3, left=.4, right=.8, top=.3, low=.85)
    if grip:
        for i in (-1, 1): k.shade(k.path([(hx - 3, hy + i), (hx, hy + i)]) & z, -1.5)
    else:
        for i in (-3, 0, 3): k.line([(hx + ux * 2 - uy * i, hy + uy * 2 + ux * i), (hx + ux * 6 - uy * i * 1.2, hy + uy * 6 + ux * i * 1.2)], "blush", l + .8 - abs(i) * .2, 2)


def hog(x=0.0, by=UP, s=1, walk=None, up=0.0, lean=0.0, head=(0, 0), nod=0.0, jaw=0.0, eye=1.0, look=0, perk=0.0, near=(-19, -20), far=None, gun=None, hop=0.0, dangle=0.0, squash=0.0, water=None, legs=True, soaked=0.0, puddle=0.0):
    """s=1 朝左，-1 朝右。by 大衣下摆在哪一行；head 头挪几格；nod 低头几度；jaw 张嘴几格；eye 眼睁几成；look 眼珠往后转；perk 刺竖起来几成；
    near / far 近处远处那只手（相对身子正中、相对下摆）；gun 伞的参数，hand 不写就在近处那只手里；soaked 淋透了，刺全贴下来。"""
    k = K(); o = SEAT_X + x; b = by - up - hop; bob = 0.0
    if walk is not None: bob = abs(math.sin(walk * math.tau)) * 1.4; b -= bob
    g = lambda *p: [(o + s * (u + lean * min(1.3, max(0, -v / 34))), b + v) for u, v in p]
    hd = lambda u, v: g((u, v))[0]
    # 水洼：伞尖底下
    if puddle: k.put(k.disc(hd(44, 0)[0], FEET + .5, 9 * puddle, 1.6), "silk", 1.4, "T", .7)
    arms_far = lambda: far and paw(k, hd(-3, -26), hd(*far), -1.0)
    def stand(**g):                                                                                            # sink：桶沿在哪一行，往下的伞看不见
        sink = g.pop("sink", 0)
        if not sink: return brolly(k, **g)
        z = K(); brolly(z, **g); z.m[sink:] = 0; k.over(z)
    um = None
    if gun: um = dict(gun); layer = um.pop("layer", "mid"); um.setdefault("hand", hd(*near)); um["ang"] = um.get("ang", 0) * s; um["sway"] = um.get("sway", 0) * s
    if um and layer == "back": stand(**um)
    # 腿
    if legs:
        for i, (dx, l) in enumerate(((6, -1.0), (-2, 0))):
            if by <= UP + 4 and walk is None: fx, fy, t = o + s * (dx - 7 - dangle * (1 - 2 * i)), b + 15 - abs(dangle) * .3, 14 + dangle * 3 * (1 - 2 * i)
            else:
                f = h = t = 0.0
                if walk is not None:
                    w = (walk + i * .5) % 1.0
                    if w < .55: f = -6 + 12 * w / .55
                    else: v = (w - .55) / .45; f = 6 - 12 * (v * v * (3 - 2 * v)); h = 4.5 * math.sin(v * math.pi); t = 18 * math.sin(v * math.pi)
                fx, fy = o + s * (dx * .7 - 2 + f), FEET - h - hop
            form(k, k.tube([(o + s * dx * .8, b - 3), (fx + s * 1, fy - 8)], 4, 3.4), "coatb", l - 1.6); boot(k, fx, fy, s, l, t)
    # 背上的刺：先一层底，再一排一排往后倒的尖。湿了就耷下来
    rows = []; drop = .55 * soaked - .22 * perk
    base = k.blob(g((-6, -57), (4, -59), (14, -54), (21, -42), (24, -27), (24, -10), (19, -3), (8, -8), (3, -30), (-5, -46))); k.put(base, "quill", -.9 + _FUR, "F", .7)
    arc = lambda t: MEND(MEND((-8, -53), (20, -66), t), MEND((20, -66), (24, -4), t), t)
    for r_, (inn, n) in enumerate(((0, 13), (5, 12), (10, 10), (15, 8))):
        for i in range(n):
            t = (i + .5 * (r_ % 2)) / (n - 1); 
            if t > 1: continue
            u, v = arc(t); cu, cv = 2, -26; d = math.hypot(u - cu, v - cv); e = (d - inn) / d; u, v = cu + (u - cu) * e, cv + (v - cv) * e
            a = math.atan2(v - cv, u - cu) + .50 + drop; L = (10.5 - r_ * .8) * (1 + .22 * perk) * (1 - .12 * soaked) + ((i * 7 + r_ * 3) % 4 - 1.5) * .8; nx, ny = -math.sin(a), math.cos(a); ca, sa = math.cos(a), math.sin(a)
            lit = (.9, -.1, .5, -.5)[(i * 3 + r_) % 4] + (.9 if t < .35 else 0)
            z = [(u - nx * 2.1, v - ny * 2.1), (u + ca * L, v + sa * L), (u + nx * 2.1, v + ny * 2.1)]; k.poly(g(*z), "quill", lit - .2 * r_, "T" if t < .45 else "F", .85)
            k.line(g((u + ca * L * .55, v + sa * L * .55), (u + ca * L, v + sa * L)), "fur", lit * .7 - .5 - (1.2 if t > .7 else 0), 1, "T" if t < .45 else "F", .8)
    if um and layer == "mid" and far: arms_far()
    if um and layer == "mid": stand(**um)
    if far and not (um and layer == "mid"): arms_far()
    # 雨衣：大一号，下摆撑开，背后让刺顶着
    q = squash; coat = k.blob(g((-7, -35), (3, -37), (11, -31), (15 + q, -18), (18 + q, -3), (14 + q, 1), (0, 2), (-13 - q, 1), (-16 - q, -3), (-13 - q * .6, -16), (-10, -28)))
    form(k, coat, "coatb", np.roll(_COAT, int(x), 1), left=.34, right=.74, top=.12, low=.9)
    for z, l in ((((-6, -34), (-9, -18), (-10, 1)), -1.5), (((-5, -34), (-8, -18), (-9, 1)), 1.0), (((4, -26), (7, -12), (5, 1)), -.9), (((5, -26), (8, -12), (6, 1)), .7), (((12, -20), (13, -8), (11, 1)), -.8)): k.shade(k.path(g(*z)) & coat, l)
    k.shade(k.area(g((-15, -4), (16, -5), (18, 2), (-16, 2))) & coat, -.5); k.shade(k.path(g((-16, -1), (0, 1), (17, -1))) & coat, .9)
    for v in (-25, -15, -6): a = hd(-11 - (v + 25) * .1, v); k.rect(a[0], a[1], a[0] + 2, a[1] + 2, "brass", .2, "F")
    k.line(g((1, -14), (9, -15)), "coatb", -1.3); k.line(g((1, -15), (9, -16)), "coatb", 1.3, 1, "T")
    # 头
    hx, hy = hd(-6 + head[0], -43 + head[1]); face(k, hx, hy, s, nod, jaw, eye, look, soaked, perk)
    # 领子盖住下巴根
    c = k.blob(g((-13, -36), (-4, -33), (8, -34), (13, -38), (14, -32), (5, -27), (-8, -28), (-14, -32))); k.shade(np.roll(c, 2, 0) & ~c & coat, -1.1); form(k, c, "coatb", .7, top=.3, low=.8); k.shade(k.path(g((-12, -33), (-2, -30), (11, -33))) & c, -1.2)
    if um and layer == "front": stand(**um)
    if near: paw(k, hd(3, -25), hd(*near), .4, grip=bool(um))
    if water: splash(k, **water)
    a = k.solid(); rim(k, a & (np.arange(W) > o - 4), 1, 0, 1.2); return k


def face(k, hx, hy, s, nod, jaw, eye, look, soaked, perk):
    q = math.radians(nod); c, n = math.cos(q), math.sin(q)
    def H(u, v): return hx + s * (u * c + v * n), hy - u * n + v * c                                         # u 负的朝嘴尖，nod 正的低头
    e = k.blob([H(5, -14), H(10, -15), H(13, -10), H(10, -5), H(5, -6)], 4); form(k, e, "fur", -.7, top=.2); k.put(k.blob([H(7, -12), H(10, -12), H(11, -9), H(8, -7)], 4), "blush", -.8, "F")            # 耳朵
    j = [H(-19, 6 + jaw * .7), H(-13, 7 + jaw), H(-3, 9 + jaw * .4), H(4, 6), H(-4, 3), H(-17, 4)]
    if jaw > .5: k.poly([H(-20, 4), H(-4, 3), H(-3, 8 + jaw * .4), H(-18, 5 + jaw)], "ink", .6, "F", .1); k.poly([H(-15, 5 + jaw * .5), H(-6, 5 + jaw * .3), H(-7, 7 + jaw * .4), H(-14, 6 + jaw * .7)], "blush", -.4, "F", .5)
    z = k.blob(j, 4); form(k, z, "fur", -.8, top=.05, low=.6)
    f = k.blob([H(-2, -13), H(6, -11), H(10, -3), H(8, 5), H(0, 8), H(-9, 7), H(-17, 5.5), H(-23, 4), H(-24, 1), H(-19, -2), H(-12, -6), H(-8, -11)]); form(k, f, "fur", .2 + _FUR, left=.42, right=.84, top=.16, low=.86); m = lambda *p: k.blob([H(*t) for t in p], 4) & f
    k.shade(m((-21, -1), (-13, -5), (-7, -3), (-9, 1), (-17, 2)), .8)                                             # 鼻梁亮
    b = m((-12, 2), (-5, 0), (1, 3), (-3, 7), (-10, 6)); k.m[b] = IDX["blush"]; k.shade(b, .7)                       # 冻红的脸
    k.shade(m((-22, 3), (-12, 4), (-11, 7), (-20, 6)), -.5); k.shade(m((4, -10), (10, -6), (10, 4), (4, 7), (5, 0)), -.8)     # 腮帮往后暗下去
    k.shade(m((-7, -12), (1, -13), (5, -10), (-2, -7), (-8, -7)), .5); r = m((-10, -5), (-5, -7), (0, -4), (0, 0), (-5, 1), (-10, -1)); k.shade(r, -.9)      # 眼窝
    k.line([H(-22, 5), H(-14, 6.5), H(-8, 6)], "quill", .4)                                                    # 嘴缝
    z = k.blob([H(-26, 1), H(-24, -2), H(-20, -2), H(-19, 1), H(-22, 4), H(-25, 3)], 4); k.put(z, "dark", -.5, "F", .1); k.shade(z & ~np.roll(z, 1, 0), 1.6); x, y = H(-23, -1); k.rect(x - 1, y, x + 1, y + 1, "paper", 1.2, "T")            # 湿鼻头
    x, y = (int(round(v)) for v in H(-5 + look * 2.4, -3)); h = round(4.4 * eye)
    if h <= 1: k.line([H(-7, -2), H(-3, -2)], "ink", .4, 1, "F", 0)
    else:
        k.rect(x - 1, y + 2 - h, x + 2, y + 2, "ink", -.6, "F", 0); g0 = x - 1 if (s > 0) == (look <= 0) else x + 1; k.rect(g0, y + 2 - h, g0 + 1, y + 3 - h, "paper", 3.6, "F"); k.rect(x, y + 2, x + 2, y + 3, "blush", -.6, "F")
    v = -8 - perk * 2 - (eye > 1) * 1; k.line([H(-9, v + .6 - perk), H(-5, v), H(0, v + 2.6 - perk)], "quill", .1, 1, "F", .6); k.line([H(-7, 1), H(-3, 1)], "blush", -1.1)
    # 额头上搭下来的几撮刺，淋湿了就贴着脸
    for i, (u, w) in enumerate(((-6, -12), (-2, -14), (3, -14), (8, -12), (11, -7))): L = 8 + 3 * soaked; a = math.radians(-52 + i * 17 + soaked * (60 if i > 1 else 118 - 17 * i) - perk * 14); tip = H(u + L * math.cos(a), w + L * math.sin(a)); k.poly([H(u - 2, w + 2), tip, H(u + 3, w + 2)], "quill", (.9, .2, .7, 0, .4)[i], "T", .85); k.line([MEND(H(u, w), tip, .55), tip], "fur", -.2, 1, "T", .8)


# ---------------------------------------------------------------- 动作：每一格一套参数，100 毫秒一格

def breath(i, n): return .5 - .5 * math.cos(i / n * math.tau)


SPEED, CYCLE = 4.0, 6          # 小短腿：一格走四格远，六格换一轮脚
LAP = (-12, -14)               # 伞收了以后横着搁在腿上，伞尖朝后，水从那头滴下去


def lap(ang=99, **k): return dict(ang=ang, open_=0.0, layer="front", strip=k.pop("strip", 13), **k)


def acts():
    """名字 -> 每一格的参数。撑着伞用 idle / talk，收了伞用 idle0 / talk0，站在门口用 idle1 / talk1。"""
    A = {}; hold = dict(near=(-17, -27)); sw = lambda i, n=12: 1.6 * math.sin(i / n * math.tau)
    n = int(252 / SPEED); A["walk"] = []
    for i in range(n + 1):
        x = 252 - i * SPEED; tuck = max(0, 1 - i / 9); e = tuck * tuck * (3 - 2 * tuck)
        A["walk"].append(dict(x=max(0, x), by=DOWN, walk=i / CYCLE, head=(.8 * math.sin(i / CYCLE * math.tau + 1), .6 * math.sin(i / CYCLE * 2 * math.tau)), **hold, gun=dict(ang=-6 - 34 * e + 2 * math.sin(i / CYCLE * math.tau), open_=1 - .45 * e, strip=24, sway=3 + 1.5 * math.sin(i / CYCLE * math.tau), wet=1 + i % 7 if i > 6 else 0), water=dict(at=(SEAT_X + x - 14, 122), n=9, seed=7, reach=14 + (i - 7) * 12) if 7 <= i <= 9 else None))
    A["walk"][-1] |= dict(x=0, walk=None)
    h = lambda **k: hold | k
    A["sit"] = [dict(by=DOWN, **hold, head=(0, 2), squash=2, gun=dict(ang=-3, strip=24, sway=0), up=-1), dict(by=DOWN, **hold, squash=3, up=-3, head=(-1, 3), gun=dict(ang=2, strip=24, sway=-2)), dict(by=UP, **hold, up=2, squash=-1, gun=dict(ang=-9, open_=1.05, strip=24, sway=4), perk=.5), dict(by=UP, **hold, up=6, squash=-2, head=(0, -1), gun=dict(ang=-6, open_=1.07, strip=24, sway=5), perk=.6, dangle=2), dict(by=UP, **hold, up=1, gun=dict(ang=-1, open_=1.0, strip=24, sway=0), dangle=-2), dict(by=UP, **hold, up=-2, squash=3, head=(0, 2), nod=8, eye=0, gun=dict(ang=3, open_=.93, strip=24, sway=-3)), dict(by=UP, **hold, squash=1, dangle=2, gun=dict(ang=-1, open_=.98, strip=24, sway=-1)), dict(by=UP, **hold, gun=dict(ang=0, strip=24, sway=1), dangle=-1)]
    A["idle"] = [dict(up=round(breath(i, 14)), head=(0, round(breath(i - 2, 14) * .9)), eye=0 if i == 10 else 1, dangle=1.6 * sw(i, 14), **hold, gun=dict(ang=.8 * math.sin(i / 14 * math.tau), strip=24, sway=1.4 * sw(i - 2, 14), wet=1 + i % 7)) for i in range(14)]
    mouth = ((0, 0, 0), (4, -2, 0), (2, 0, -1), (5, -3, -1), (1, 0, 0), (4, -1, 0))
    A["talk"] = [dict(jaw=j, nod=t, head=(q, 0), **hold, far=(-16 - i % 3 * 2, -17 - (i % 2) * 2), gun=dict(ang=(0, 1, 2, 1, 0, -1)[i], strip=24, sway=(0, 1, 2, 2, 1, 0)[i], wet=1 + i % 7)) for i, (j, t, q) in enumerate(mouth)]
    # 把伞整把倒过来搁到桌上：往前一翻，伞尖落在台灯边上
    P = [(-17, -29, -14, 1.0, 0), (-20, -34, -46, .98, 0), (-25, -40, -84, .95, 6), (-31, -42, -122, .96, 14), (-36, -40, -152, 1.0, 26), (-39, -36, -174, 1.03, 35), (-40, -34, -181, .97, 39), (-40, -35, -180, 1.0, 39)]
    def flip(a, b, q, o, h, **g): t = math.radians(q); return dict(near=(a, b), gun=dict(ang=q, open_=o, hand=(SEAT_X + a - h * math.sin(t), UP + b + h * math.cos(t)), layer="mid") | g)          # h：手离弯把多远
    A["offer"] = [dict(flip(a, b, q, o, h, strip=24 if i < 4 else 34, sway=(1, 2, 2.5, 2, 1.5, -1, 0, 0)[i] * (1 if i < 3 else -1)), far=(a + 4, b + 8) if i > 2 else None, lean=-min(6, i * 1.4), head=(-min(3, i), 0), water=dict(at=(292, 178), n=8, seed=11, reach=8 + (i - 5) * 11) if i in (5, 6) else None) for i, (a, b, q, o, h) in enumerate(P)]
    A["peer"] = [dict(flip(-40, -35, -180 + .6 * math.sin(i / 8 * math.tau), 1, 39, strip=34, sway=0), far=(-36, -28), lean=-6, head=(-4, 1 + round(breath(i, 8) * .8)), nod=12, eye=0 if i == 5 else 1) for i in range(8)]
    two = dict(near=LAP)
    A["idle0"] = [dict(up=round(breath(i, 14)), head=(0, round(breath(i - 2, 14) * .9)), eye=0 if i in (6,) else 1, dangle=1.2 * sw(i, 14), near=(LAP[0], LAP[1] + round(breath(i, 14))), gun=lap()) for i in range(14)]
    A["talk0"] = [dict(jaw=j, nod=t, head=(q, 0), **two, gun=lap()) for j, t, q in mouth]
    A["still"] = [dict(**two, gun=lap(), look=-.6, nod=(6, 8, 9, 9, 9, 9, 8, 6)[i], eye=(1, 1, 1, 1, 0, 1, 1, 1)[i]) for i in range(8)]                             # 低头看着不响了的伞
    # 又撑开：从背后绕上来，「嘭」，叮，僵住，赶紧收了
    S = [(-12, -17, 92, 0), (-14, -22, 62, 0), (-16, -27, 28, 0), (-17, -29, 4, .05), (-17, -29, -5, .55), (-17, -27, 2, 1.10), (-17, -27, -2, .96), (-17, -27, 0, 1.02)] + [(-17, -27, 0, 1.0)] * 7 + [(-17, -28, 1, .5), (-17, -29, 10, .05), (-16, -26, 40, 0), (-14, -20, 76, 0), (-12, -14, 102, 0), (-12, -14, 98, 0)]
    A["pop"] = [dict(near=(a, b), gun=dict(ang=q, open_=o, layer="mid" if q < 35 else "front", strip=13 + (0 if i < 9 else 10), sway=(3 if i in (5, 6) else 0)), eye=(1 if i < 5 else 1.3 if i < 15 else 0 if i < 17 else 1), perk=(0 if i < 5 else 1 if i < 15 else .4 if i < 18 else 0), jaw=(1 if 8 <= i < 15 else 0), up=(1 if i in (5, 6) else 0), look=(.5 if 10 <= i < 14 else 0), water=dict(at=(SEAT_X - 17, 126), n=16, seed=5, reach=16 + (i - 5) * 13) if 5 <= i <= 7 else None) for i, (a, b, q, o) in enumerate(S)]
    A["gaze"] = [dict(jaw=j, nod=-10 + t, head=(3 + q, -1), look=1, **two, gun=lap()) for j, t, q in mouth]                                                         # 斜眼看窗外
    # 跳下椅子，拎着伞往右走，走到水桶边上
    lug = dict(near=(-9, -20)); carry = lambda i: dict(ang=118 + 3 * math.sin(i / CYCLE * math.tau), open_=0.0, strip=13, layer="front", sway=1)
    A["down"] = [dict(near=(-12, -16), gun=lap(96), lean=-3, up=1), dict(near=(-12, -18), gun=lap(94), up=5, squash=-1, perk=.3), dict(by=DOWN, near=(-12, -18), gun=lap(100), up=5, squash=-1), dict(by=DOWN, near=(-12, -15), up=-2, squash=3, gun=lap(106), head=(0, 2), eye=0), dict(by=DOWN, s=-1, near=(-10, -18), gun=dict(carry(0), ang=126)), dict(by=DOWN, s=-1, **lug, gun=carry(0))]
    m = int(144 / SPEED); A["out_a"] = [dict(x=i * SPEED, by=DOWN, s=-1, walk=i / CYCLE, **lug, gun=carry(i), head=(0, .6 * math.sin(i / CYCLE * 2 * math.tau))) for i in range(m + 1)]; A["out_a"][-1]["walk"] = None
    X = 144
    d = lambda a, b, q, **g: dict(x=X, by=DOWN, s=-1, near=(a, b), gun=dict(carry(0), ang=q, **g.pop("gun", {}))) | g
    A["drop"] = [d(-14, -32, 134), d(-18, -54, 164, up=2, nod=-4), d(-22, -66, 180, up=3, nod=-10), d(-22, -58, 181, up=1, nod=-4, gun=dict(sink=211)), d(-22, -49, 181, nod=6, gun=dict(sink=211)), dict(x=X, by=DOWN, s=-1, near=(-20, -40), nod=8), dict(x=X, by=DOWN, s=-1, near=(-12, -18), nod=2), dict(x=X, by=DOWN, near=(-10, -14))]
    A["idle1"] = [dict(x=X, by=DOWN, up=round(breath(i, 12)), near=(-10, -13), eye=0 if i == 8 else 1, head=(0, round(breath(i - 2, 12) * .9))) for i in range(12)]
    A["talk1"] = [dict(x=X, by=DOWN, jaw=j, nod=t, head=(q, 0), near=(-14 - i % 2, -17 - i % 3)) for i, (j, t, q) in enumerate(mouth)]
    m2 = int(108 / SPEED); A["out_b"] = [dict(x=X + i * SPEED, by=DOWN, s=-1, walk=i / CYCLE, near=(-10 + 3 * math.sin(i / CYCLE * math.tau), -13), head=(0, .6 * math.sin(i / CYCLE * 2 * math.tau))) for i in range(m2 + 1)]
    return A


def passer(i):
    """窗外：她没打伞，刺全贴在背上，低着头往家走。"""
    return dict(x=0, by=DOWN, walk=i / CYCLE, soaked=1, nod=16, head=(-1, 3), eye=.5, near=(-9, -14))
