"""见习律师事务所里的人：客户鹈鹕（一副会动的架子，姿势全是参数），和最后推门进来的兜帽见习律师。
灯跟着屋子坐标算，所以走进来的每一步都单独打光：从门口的冷光一直走到台灯底下。
oscar_office_export.py 叫它出图，主角由游戏里的 Hero 自己画。"""
import math

import numpy as np

from oscar_office_kit import K, W, curve, form, rim, tri

SEAT_X = 335.0            # 客户坐着时身子正中
FEET = 228


def facets(seed, cx, cy, amp):
    r = np.random.default_rng(seed); return tri(lambda a, b: r.uniform(-amp, amp, np.broadcast(a, b).shape), cx, cy, seed)


_COAT, _POUCH = facets(301, 9, 11, .3), facets(303, 8, 8, .25)


def mix(a, b, t): return tuple(p + (q - p) * t for p, q in zip(a, b))


def leg(k, hip, foot, l, lift=0.0, toe=0.0, sit=0.0):
    """腿：大腿藏在大衣里，膝盖以下一根细骨头，底下一片大蹼。lift 抬脚时蹼尖往下耷。"""
    hx, hy = hip; fx, fy = foot
    knee = (mix((hx, hy), (fx, fy), .5)[0] - 2.5 - 3 * sit, (hy + fy) / 2 - 1 - 6 * sit) if not sit else (fx, hy + 1)
    if sit: pts = [(hx, hy), mix((hx, hy), knee, .6), (knee[0], knee[1] + 2), (fx, fy - 6)]
    else: pts = [(hx, hy), knee, (fx, fy - 6)]
    form(k, k.tube(pts, 2.6, 1.7), "beak", l - .5, .5)
    d = lift * .5
    k.poly([(fx - 2, fy - 7), (fx + 2, fy - 7), (fx + 4, fy - lift * .2), (fx - 14 + d, fy + min(0, -lift * .1 + toe)), (fx - 15 + d, fy - 2 + d), (fx - 7, fy - 4)], "beak", l - .3, "F", .5)
    k.line([(fx - 2, fy - 6), (fx - 14 + d, fy - 1 + d * .5)], "beak", l + .9, 1, "T", .5); k.line([(fx, fy - 5), (fx - 5, fy - 1)], "beak", l - 1.3)


def pelican(x=0.0, sit=1.0, walk=None, up=0.0, lean=0.0, head=(0, 0), pitch=0.0, open_=0.0, fill=1.0, wing="desk", far=None, blink=False, crest=0.0, papers=True, back=False, squash=0.0):
    """朝左。x 整个人往右挪几格；walk 走到第几步（一整圈是 1）；up 身子抬几格；lean 肩膀往前（负）往后；head 头挪几格；
    pitch 嘴抬（正）低几度；open_ 下巴张开几度；fill 喉囊装了几成；wing/far 近处、远处那只翅膀的手在哪；back 脸转到右边。"""
    k = K(); o = SEAT_X + x; st = 1 - sit; q = 0.0
    if walk is not None: q = abs(math.sin(walk * math.tau)) * 1.6
    rise = 13 * st + up - q; g = lambda *p: [(o + a - SEAT_X + lean * np.clip((205 - b) / 40, 0, 1.2), b - rise + squash * np.clip((b - 165) / 45, 0, 1) * 0) for a, b in p]
    hip = 206 - rise
    # 腿
    for i, (dx, l) in enumerate(((7, -1.1), (0, 0))):
        if sit > .5: leg(k, (o - 7 + dx, 206 - rise), (o - 22 + dx, FEET), l, sit=1)
        else:
            f, h = o - 6 + dx * .6 - 15 * sit, 0.0
            if walk is not None:
                w = (walk + i * .5) % 1.0
                if w < .6: f += -13 + 26 * (w / .6)                                     # 踩着地：身子往左走，脚往后退
                else: v = (w - .6) / .4; f += 13 - 26 * (v * v * (3 - 2 * v)); h = 7 * math.sin(v * math.pi)
            leg(k, (o - 3 + dx * .8, hip), (f, FEET - h), l, h)
    form(k, k.blob(g((349, 196), (358, 201), (366, 211), (361, 213), (353, 210), (346, 206))), "feather", -1.4)      # 尾巴
    sh = g((333, 181))[0]
    if far: arm(k, (sh[0] - 4, sh[1] - 1), (o + far[0], far[1] - rise * .2), -1.1, far[2] if len(far) > 2 else 1)
    coat = k.blob(g((333, 166), (343, 168), (351, 177), (355 + squash, 191), (353 + squash, 208), (340, 211), (322, 210), (316 - squash, 203), (315 - squash * .5, 188), (320, 174)))
    form(k, coat, "coat", np.roll(_COAT, int(x), 1), left=.36, right=.74)
    k.shade(k.area(g((338, 184), (347, 208), (352, 208))) & coat, -.9); k.shade(k.path(g((337, 185), (345, 207))) & coat, .8)
    for z, l in ((((323, 182), (330, 197), (327, 211), (322, 211)), -.8), (((331, 180), (336, 194), (337, 211), (332, 211), (332, 196)), -.55), (((326, 181), (331, 194), (330, 209)), .7)):
        k.shade((k.area(g(*z)) if len(z) > 3 else k.path(g(*z))) & coat, l)                                                   # 肚子把前襟撑开，褶从扣子往下岔
    k.shade(k.area(g((316, 207), (326, 210), (340, 207), (354, 201), (354, 213), (316, 213))) & coat, -.5)
    k.line(g((329, 197), (340, 199)), "coat", -1.5); k.line(g((329, 196), (340, 198)), "coat", 1.2, 1, "T")                      # 口袋盖
    k.line(g((321, 180), (318, 194), (320, 208)), "coat", -1.6)
    for y in (195, 202): a = g((317, y))[0]; k.rect(a[0] - 1, a[1], a[0] + 1, a[1] + 2, "brass", -.4, "L")
    # 头的位置先定，脖子再从领口送过去
    hx, hy = g((323, 146))[0]; hx += head[0]; hy += head[1]
    s = -1 if back else 1; c = g((336, 172))[0]
    if back: hx = c[0] + 6 + head[0]
    n = [c, (c[0] + 5, c[1] - 14), (mix(c, (hx, hy), .75)[0] + 7 * s + (3 if back else 0), hy + 3), (hx + 3 * s, hy + 1)]
    neck = k.tube(n, 8.2, 6.2); form(k, neck, "feather", .4, left=.5, right=.86, top=.1, low=1.1); m = mix(n[1], n[2], .45); k.shade(k.area([(m[0] - 6, m[1] - 2), (m[0] - 1, m[1] + 3), (c[0], c[1] - 1), (c[0] - 5, c[1] - 5)]) & neck, -.8)
    face(k, hx, hy, s, pitch, open_, fill, blink, crest, papers, neck)
    sc = k.blob(g((320, 173), (327, 168), (339, 167), (347, 171), (346, 178), (333, 181), (321, 179))); k.shade(np.roll(sc, 2, 0) & ~sc & coat, -1.1); form(k, sc, "plum", .4, top=.25, low=.8); k.shade(k.path(g((322, 176), (332, 175), (344, 172))) & sc, -1.4)
    # 近处的翅膀当手
    if wing == "desk": wing = (-35, 187, 1)
    if wing == "side": wing = (-11, 207 - rise, 0)
    if wing: arm(k, (sh[0] + 6, sh[1] - 1), (o + wing[0], wing[1]), .5, wing[2] if len(wing) > 2 else 1)
    a = k.solid(); rim(k, a & (np.arange(W) > o - 7), 1, 0, 1.3); return k


def arm(k, sh, hand, l, spread=1):
    """袖子两段，从肩到肘到腕，肘往下坠；腕子上一圈紫边，伸出来的三根飞羽是手指头，spread 张开几分。"""
    sx, sy = sh; hx, hy = hand; d = math.hypot(hx - sx, hy - sy); far = max(0, 30 - d); ex, ey = (sx + hx) / 2 + far * .35 + 2, (sy + hy) / 2 + 3 + far * .5
    a = k.tube([(sx, sy), (ex, ey), (hx + (sx - hx) * .16, hy + (sy - hy) * .16)], 8.2, 5.0)
    k.shade(np.roll(a, 2, 0) & ~a & k.solid(), -1.2); form(k, a, "coat", l, left=.2, right=.8 if d > 30 else 1.2, top=.34, low=.8); k.shade(k.path([(sx + 2, sy + 3), (ex, ey + 2), (hx + (sx - hx) * .3, hy + 2)]) & a, -.9)
    vx, vy = hx - ex, hy - ey; v = math.hypot(vx, vy) + 1e-6; vx, vy = vx / v, vy / v; nx, ny = -vy, vx
    p = lambda u, w: (hx + vx * u + nx * w, hy + vy * u + ny * w)
    for i, (w, n) in enumerate(((3.4, 8), (0, 11), (-3.4, 9))):                        # 三根宽飞羽，根上并着，尖上才分开
        z = w * (1 + spread * .28); k.poly([p(-3, w + 2.4), p(4, z + 2.6), p(n - 1, z + 1.6), p(n + 1, z), p(n - 1, z - 1.6), p(4, z - 2.4), p(-3, w - 2.4)], "feather", l + (.1, -.4, .5)[i], "L")
    for w, n in ((1.8, 8), (-1.8, 9)): k.line([p(3, w * 1.1), p(n, w * (1.15 + spread * .3))], "feather", l - 2.2)
    k.line([p(1, -4.6), p(7, -4.6 - spread * .6)], "feather", l + 1.5, 1, "T")
    k.poly([p(-5, -5.6), p(-1, -5.2), p(-1, 5.2), p(-5, 5.6)], "plum", l, "L"); k.line([p(-1, -5), p(-1, 5)], "plum", l + 1.2)


def face(k, hx, hy, s, pitch, open_, fill, blink, crest, papers, neck):
    """头、嘴、喉囊。喉囊是一只皮口袋，挂在下巴上：fill 0 瘪着贴住下巴，1 装满小票，1.6 是倒吸一口气鼓起来。"""
    a0 = math.radians(-pitch); a1 = math.radians(-pitch + open_)                         # 朝左的嘴，抬起来是顺时针
    def P(u, v, a=a0):                                                                   # u 往嘴尖，v 往下
        x, y = -u, v; ca, sa = math.cos(-a), math.sin(-a); return hx + s * (x * ca - y * sa), hy + x * sa + y * ca
    H = lambda u, v: (hx + s * u, hy + v)
    for i, z in enumerate(([(4, -7), (10, -13), (12, -12), (9, -5)], [(6, -6), (15, -9), (16, -7), (10, -2)], [(8, -3), (17, -3), (17, -1), (10, 2)])):       # 冠羽，慌的时候竖起来
        z = [H(u - crest * (j in (1, 2)) * (1.2 + i), v - crest * (j in (1, 2)) * (2.5 + i * 1.6)) for j, (u, v) in enumerate(z)]; k.poly(z, "feather", .4, "F", .8); k.line(z[:3], "feather", 1.6, 1, "L", .8)
    head = k.blob([H(-8, 1), H(-6, -5), H(0, -8), H(7, -6), H(10, 1), H(7, 7), H(-2, 7), H(-7, 5)]); form(k, head, "feather", .9, left=.55, right=.9, top=.14, low=1.1)
    k.l[(k.n == 3) & (head | neck)] += 1.5; k.shade(np.roll(head, 1, 0) & ~head & neck, -1.0)
    # 下巴那根细骨头，喉囊挂在它底下
    J = lambda u, v: P(u, v, a1); n = 11; us = np.linspace(1, 39, n); top = [J(u, 4 + u * .19) for u in us]
    d = [(.8 + 17.5 * fill) * math.sin(math.pi * min(1, (i / (n - 1)) ** .62)) ** .8 * (1.0 if fill < 1.2 else 1.12) + 1.6 for i in range(n)]
    low = [J(u, 4 + u * .19 + w) for u, w in zip(us, d)]
    if open_ > 3: k.poly([P(2, 3), P(38, 11), J(38, 12), J(2, 5)], "pouch", -3.6, "F", .35); k.poly([P(6, 5), P(24, 8), J(20, 9), J(6, 5)], "pouch", -2.6, "F", .5)
    sack = k.blob(top + low[::-1], 3); form(k, sack, "pouch", np.roll(_POUCH, int(hx), 1) - .2 + (.5 if fill > 1.2 else 0), left=.5, right=.84, top=.05, low=.80)
    if fill > .5:
        for u, v, w in ((27, 6, 8), (6, 6, 8)): z = k.path([J(u, 4 + u * .19 + v), J(u - 3, 4 + u * .19 + v + w * fill)]); k.shade(z & sack, -.9); k.shade(np.roll(z, 1, 1) & sack, .6)
        if papers: k.shade(k.area([J(23, 17), J(11, 14), J(10, 19), J(21, 22)]) & sack, .6)
        if fill > 1.2: k.shade(k.blob([J(30, 14), J(20, 12), J(14, 17), J(22, 22)]) & sack, 1.1)                       # 鼓起来的皮发亮
    else:
        for i in (3, 5, 7): z = k.path([top[i], mix(top[i], low[i], .9)]); k.shade(z & sack, -1.3)                       # 瘪着的褶
    k.line([J(3, 4.5), J(39, 11.6)], "beak", -.9)
    if papers and fill > .6:
        for z, l in (([(22, 6), (25, 14), (19, 16), (16, 6)], .5), ([(14, 4), (15, 11), (10, 12), (9, 4)], -.2)): z = [P(u, v) for u, v in z]; k.poly(z, "paper", l, "L"); k.line([z[1], z[2]], "paper", -1.4); k.line([mix(z[0], z[1], .6), mix(z[3], z[2], .7)], "slate", .3)
    bill = k.area([P(6, -3), P(16, 0), P(30, 5), P(41, 8), P(42, 14), P(39, 15), P(38, 11), P(28, 9), P(14, 5), P(4, 4)]); k.put(bill, "beak", -.1, "L", .85)
    k.line([P(6, -3), P(16, 0), P(30, 5), P(41, 8)], "beak", 1.3, 1, "T"); k.line([P(5, 3), P(14, 5), P(28, 9), P(37, 10)], "beak", -1.9); k.line([P(41, 11), P(41, 14)], "rust", .8, 1, "L")
    # 眼圈、眼睛、没睡好的眉毛
    k.put(k.blob([H(-7, 0), H(-4, -4), H(2, -3), H(2, 2), H(-4, 3)]), "pouch", .4, "L")
    if blink: k.line([H(-4, 0), H(0, 0)], "ink", .2, 1, "F", 0)
    else: a = H(-2, -1); k.rect(a[0] - 1, a[1] - 1, a[0] + 2, a[1] + 2, "ink", -1, "F", 0); k.rect(a[0] - 1, a[1] - 1, a[0], a[1], "paper", 3, "L")
    k.line([H(-6, -3 - crest * 2), H(-2, -5 - crest), H(2, -5)], "plum", -.8, 1, "F", .3); k.line([H(-3, 2), H(1, 2)], "plum", .2)


# ---------------------------------------------------------------- 动作：每一格一套参数，100 毫秒一格

def breath(i, n): return .5 - .5 * math.cos(i / n * math.tau)


def acts():
    """名字 -> 每一格的参数。喉囊里的东西掏出来以前用 idle / talk，掏完以后用 idle0 / talk0。"""
    A = {}; step = 4.5; n = 57
    A["walk"] = [dict(x=250 - i * step + 2, sit=0, walk=i / 8, wing="side", pitch=2 * math.sin(i / 4 * math.tau), head=(1.5 * math.sin(i / 8 * math.tau * 2 + 1), .8 * math.sin(i / 4 * math.tau))) for i in range(n - 1)] + [dict(x=0, sit=0, wing="side")]
    A["sit"] = [dict(sit=0, wing="side", pitch=-5, head=(0, 1)), dict(sit=.35, wing="side", lean=-3, pitch=-8, head=(-1, 2)), dict(sit=.8, wing="side", lean=-2, squash=1, pitch=-3), dict(sit=1, up=-1, squash=3, wing=(-24, 192), pitch=-9, fill=1.1, head=(0, 2)), dict(up=1, wing=(-32, 187), pitch=4, head=(0, -1)), dict(pitch=0)]
    for name, f, p in (("idle", 1.0, True), ("idle0", .16, False)):
        A[name] = [dict(up=round(breath(i, 12)), head=(0, round(breath(i - 2, 12) * .9)), fill=f * (1 + .05 * math.sin(i / 12 * math.tau)), blink=i == 9, papers=p) for i in range(12)]
    for name, f, p in (("talk", 1.0, True), ("talk0", .16, False)):
        A[name] = [dict(open_=o, pitch=t, fill=f + (.08 if o > 6 else 0), head=(h, 0), papers=p, wing=(-35 + w, 187 - v)) for o, t, h, w, v in ((0, 0, 0, 0, 0), (9, 3, 0, 0, 1), (4, 1, -1, 1, 3), (11, 4, -1, 2, 5), (2, 1, 0, 1, 3), (8, 2, 0, 0, 1))]
    A["take"] = [dict(wing=(-30, 183), pitch=3), dict(open_=10, pitch=8, wing=(-27, 172), head=(1, -1)), dict(open_=22, pitch=12, wing=(-26, 160), head=(2, -2)), dict(open_=26, pitch=12, wing=(-22, 156), head=(2, -2), fill=1.05),
                 dict(open_=26, pitch=11, wing=(-20, 155), head=(1, -2), fill=1.12), dict(open_=24, pitch=13, wing=(-24, 160), head=(2, -3), fill=.9), dict(open_=20, pitch=10, wing=(-30, 168), fill=.6, papers=False), dict(open_=12, pitch=4, wing=(-38, 180), lean=-3, fill=.35, papers=False), dict(open_=5, pitch=-3, wing=(-43, 187), lean=-4, fill=.2, papers=False), dict(open_=0, pitch=-2, wing=(-40, 187), lean=-2, fill=.16, papers=False), dict(fill=.16, papers=False)]
    A["fret"] = [dict(fill=.16, papers=False, crest=1, head=(h, -1), pitch=t, open_=o, wing=(-3 + h, 141), far=(-20 + h, 140), lean=h * .7) for h, t, o in ((-3, 3, 6), (-1, 5, 10), (2, 6, 4), (3, 3, 9), (2, 4, 5), (-2, 5, 11))]
    A["roar"] = [dict(fill=.16 + f, papers=False, crest=1, up=u, lean=-6, head=(-3, h), pitch=t, open_=o, wing=(-44, 184), far=(-52, 181)) for u, h, t, o, f in ((1, 0, 8, 14, 0), (2, -1, 13, 20, .2), (2, -1, 10, 9, .1), (3, -2, 14, 22, .25), (2, -1, 11, 12, .1), (1, 0, 9, 18, .15))]
    A["peer"] = [dict(fill=.16, papers=False, head=(-4, 5 + round(breath(i, 8) * .8)), pitch=-16, lean=-3, wing=(-40, 187), blink=i == 6) for i in range(8)]
    A["lay"] = [dict(fill=.16, papers=False, head=(-2, 3), pitch=-10, lean=-3, wing=(-38 - i, 186)) for i in (0, 2, 5, 7, 5, 3)]
    A["wave"] = [dict(fill=.16, papers=False, head=(0, -1), pitch=2, open_=o, wing=(a, b)) for o, a, b in ((0, -26, 178), (7, -20, 168), (3, -8, 166), (8, -18, 168), (2, -6, 165), (6, -20, 170))]
    A["hitch"] = [dict(fill=.16, papers=False, up=u, squash=z, head=(0, h), wing=(-31, 188)) for u, z, h in ((0, 0, 0), (3, -1, -1), (4, -1, -1), (1, 1, 1), (-1, 2, 2), (0, 0, 0))]
    A["squeeze"] = [dict(fill=.16, papers=False, up=round(breath(i, 14)), squash=-2, lean=-1, head=(-1, 1 + round(breath(i - 3, 14) * .9)), pitch=-6, blink=i in (8,), wing=(-34, 187)) for i in range(14)]
    A["turn"] = [dict(fill=.16, papers=False, squash=-2, head=(3, -4), pitch=6, wing=(-34, 187)), dict(fill=.16, papers=False, squash=-2, back=True, head=(-8, -13), pitch=4, wing=(-34, 187), crest=.5), dict(fill=.16, papers=False, squash=-2, back=True, head=(-6, -14), pitch=5, wing=(-34, 187), crest=1)]
    return A
