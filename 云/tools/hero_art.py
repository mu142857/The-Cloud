"""主角的正式形象（作者 12-24：「类似人性的章鱼怪，直立行走但是有很多腿在外边，身穿一个大衣，
其中有两个手戴着手套，缺爱，星际通缉犯，杀手，应该是一个很可爱但是又很阴险的脸」）。

    python3 tools/hero_art.py [输出目录]

光从左上来，右边背光处勾一道冷光。不描边、不用纯黑纯白、没有半透明；每一格的颜色都来自下面的色阶。
八条触手：两条进袖子戴手套，三条撑地走路，两条在底下自己牵着自己的手，一条在背后藏着刀。
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

W, H = 272, 316


def hx(s):
    return [tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) for c in s.split()]


RAMPS = {
    # 皮肤从 octo.png 那套砖红来，亮部加了两级，立绘才有得过渡
    'skin': hx('4a2234 6b2f3c 8c4040 a9553f c26d4b d78a5e e8ab7c'),
    'pale': hx('7d3c44 a4594f c68066 dfa582 f0c8a2 f6dcbc'),               # 吸盘、触手里侧
    'coat': hx('141c2a 1b2a35 253b40 32504c 446758 5e8168 82a07c'),
    'line': hx('2a1626 43203a 60304a 7e4458 9c5c66'),                       # 大衣里子
    'glove': hx('6f6474 958a90 bdb2a8 ddd3bf efe7d3 f7f1e2'),
    'brass': hx('4e3432 805638 b4843f dcb35c f3dc95'),
    'steel': hx('343a50 56627a 8595a4 b9c6c8 e6ecdf'),
    'heart': hx('5a1c34 8a2c40 b9434a d9675a'),
    'eye': hx('8d6a5c c9a988 ecd9b2 f8efd4'),
    'iris': hx('6a3420 a85f24 dc9632 f5c95c'),
    'ink': hx('1e1424 33203a'),
    'leaf': hx('24423c 3c6848 64905a 98b872'),
    'petal': hx('7a4a68 b0748a dca4aa f3d0c8'),
}
NAMES = list(RAMPS)


def spline(P, closed=True, n=14):
    P = np.array(P, float)
    m, out = len(P), []
    for i in range(m if closed else m - 1):
        g = (lambda k: P[k % m]) if closed else (lambda k: P[min(max(k, 0), m - 1)])
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        for t in np.arange(n) / n:
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed:
        out.append(P[-1])
    return np.array(out)


LIGHT = np.array([-.5, -.62, .6])
LIGHT /= np.linalg.norm(LIGHT)


class Cv:
    """每格记「哪条色阶、第几级」，所以影子就是往下降一级，不会调出色阶外的颜色。"""

    def __init__(s, w=W, h=H):
        s.w, s.h = w, h
        s.r = np.full((h, w), -1)
        s.l = np.zeros((h, w), int)
        s.Y, s.X = np.mgrid[0:h, 0:w].astype(float)

    def poly(s, pts, smooth=True, clip=None):
        k = 6
        p = spline(pts) if smooth else np.array(pts, float)
        im = Image.new('L', (s.w * k, s.h * k))
        ImageDraw.Draw(im).polygon([((x + .5) * k, (y + .5) * k) for x, y in p], fill=255)
        m = np.asarray(im, float).reshape(s.h, k, s.w, k).mean((1, 3)) > 127
        return m if clip is None else m & clip

    def ell(s, x, y, a, b, deg=0, clip=None):
        t = np.radians(deg)
        u, v = (s.X - x) * np.cos(t) + (s.Y - y) * np.sin(t), -(s.X - x) * np.sin(t) + (s.Y - y) * np.cos(t)
        m = (u / a) ** 2 + (v / b) ** 2 <= 1
        return m if clip is None else m & clip

    def shade(s, m, dx, dy, n=1, only=None):
        """m 往 (dx,dy) 投一道影子。"""
        k = ndi.shift(m.astype(int), (dy, dx), order=0) > 0
        k &= ~m & (s.r >= 0)
        if only is not None:
            k &= only
        s.l[k] = np.maximum(0, s.l[k] - n)

    def put(s, m, ramp, lv, cast=None, n=1):
        if cast:
            s.shade(m, *cast, n)
        s.r[m] = NAMES.index(ramp)
        s.l[m] = np.clip(lv[m] if isinstance(lv, np.ndarray) else lv, 0, len(RAMPS[ramp]) - 1)
        return m

    def add(s, m, d):
        for i, n in enumerate(NAMES):
            k = m & (s.r == i)
            s.l[k] = np.clip(s.l[k] + d, 0, len(RAMPS[n]) - 1)

    def line(s, pts, ramp, lv, clip=None, smooth=True):
        p = spline(pts, False, 30) if smooth else np.array(pts, float)
        m = np.zeros((s.h, s.w), bool)
        for (x0, y0), (x1, y1) in zip(p[:-1], p[1:]):
            n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
            for t in np.arange(n + 1) / n:
                x, y = int(round(x0 + (x1 - x0) * t)), int(round(y0 + (y1 - y0) * t))
                if 0 <= x < s.w and 0 <= y < s.h:
                    m[y, x] = True
        if clip is not None:
            m &= clip
        return s.put(m, ramp, lv) if ramp else m

    def fold(s, pts, w, d, clip):
        """褶：两头尖中间宽的一道，把底下的颜色升 / 降 d 级。"""
        c = spline(pts, False)
        t = np.gradient(c, axis=0)
        t /= np.linalg.norm(t, axis=1)[:, None] + 1e-6
        nrm = np.stack([-t[:, 1], t[:, 0]], 1)
        q = np.linspace(0, 1, len(c))
        hw = (w / 2 * np.sin(np.pi * (.06 + .94 * q)) ** .8)[:, None]
        s.add(s.poly(np.vstack([c + nrm * hw, (c - nrm * hw)[::-1]]), False, clip), d)

    # ---- 体积
    def inflate(s, m, it=500):
        """把一块平的形鼓起来，返回法线点光（0~1）。"""
        ys, xs = np.where(m)
        y0, y1, x0, x1 = ys.min() - 1, ys.max() + 2, xs.min() - 1, xs.max() + 2
        k = np.pad(m, 2)[y0 + 2:y1 + 2, x0 + 2:x1 + 2]
        u = np.zeros(k.shape)
        for _ in range(it * 4):
            v = np.pad(u, 1)
            u = np.where(k, (v[:-2, 1:-1] + v[2:, 1:-1] + v[1:-1, :-2] + v[1:-1, 2:] + 1) / 4, 0)
        z = ndi.gaussian_filter(np.sqrt(u * 2), 1.0)
        gy, gx = np.gradient(z)
        n = np.sqrt(gx ** 2 + gy ** 2 + .6)
        v = (-gx * LIGHT[0] - gy * LIGHT[1] + .77 * LIGHT[2]) / n
        out = np.zeros((s.h, s.w))
        yy, xx = np.where(k)
        ok = (yy + y0 >= 0) & (yy + y0 < s.h) & (xx + x0 >= 0) & (xx + x0 < s.w)
        out[yy[ok] + y0, xx[ok] + x0] = v[yy[ok], xx[ok]]
        return out

    def tube(s, pts, ramp='skin', lo=0, hi=6, cups=0, cast=(2, 3), cupstart=.2, n=1, clip=None):
        """一条变粗细的软管：点 (x, y, 半径)。cups = ±1 哪一边长吸盘。"""
        c = spline(pts, False, 24)
        d = np.full((s.h, s.w), 9e9)
        near = np.zeros((s.h, s.w), int)
        for i, (x, y, r) in enumerate(c):
            e = np.hypot(s.X - x, s.Y - y) / max(r, .6)
            k = e < d
            d[k], near[k] = e[k], i
        m = d <= 1
        if clip is not None:
            m &= clip
        cx, cy, cr = c[near, 0], c[near, 1], np.maximum(c[near, 2], .6)
        nx, ny = (s.X - cx) / cr, (s.Y - cy) / cr
        nz = np.sqrt(np.clip(1 - nx ** 2 - ny ** 2, 0, 1))
        v = nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2]
        lv = np.clip(np.round(lo + (v + .55) / 1.5 * (hi - lo)), lo, hi).astype(int)
        s.put(m, ramp, lv, cast, n)
        if cups:
            t = np.gradient(c[:, :2], axis=0)
            t /= np.linalg.norm(t, axis=1)[:, None] + 1e-6
            side = (s.X - cx) * -t[near, 1] + (s.Y - cy) * t[near, 0]
            under = m & (side * cups / cr > .42)
            s.put(under, 'pale', np.clip(lv - 1, 0, 4))
            L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c[:, :2], axis=0), axis=1))]
            q = L[-1] * cupstart
            while q < L[-1] - 2:
                i = min(np.searchsorted(L, q), len(c) - 1)
                x, y, r = c[i]
                px, py = x - t[i, 1] * cups * r * .74, y + t[i, 0] * cups * r * .74
                a = max(1.0, r * .36)
                k = s.ell(px, py, a, a) & m
                s.put(k, 'pale', 4)
                if a > 1.7:
                    s.put(s.ell(px + .3, py + .3, a * .5, a * .5) & m, 'pale', 1)
                q += max(3.2, r * .98)
        return m

    def im(s):
        a = np.zeros((s.h, s.w, 4), np.uint8)
        for i, n in enumerate(NAMES):
            k = s.r == i
            a[k, :3] = np.array(RAMPS[n])[np.minimum(s.l[k], len(RAMPS[n]) - 1)]
        a[s.r >= 0, 3] = 255
        return Image.fromarray(a)


# ================================================================ 手套
def glove(c, palm, fingers, seams, cuff, cast=(2, 3)):
    """手套：整只手是一块干净的形，只在指缝压一道浅灰（作者 12-23：手不要内部黑线、少阴影、不要木偶感）。"""
    c.tube([(x, y, 6.4) for x, y in cuff[0]], 'glove', 2, 4, cast=cast)
    m = c.poly(palm)
    for P in fingers:
        q = spline(P, False, 20)
        for x, y, r in q:
            m |= np.hypot(c.X - x, c.Y - y) <= r
    v = c.inflate(m, 80)
    c.put(m, 'glove', np.clip(np.round(1.4 + v * 4.2), 2, 5).astype(int), cast)
    core = ndi.binary_erosion(m, iterations=3)
    c.l[core] = np.maximum(c.l[core], 4)
    for P in seams:
        c.line(P, 'glove', 2, m)
    c.tube([(x, y, 3) for x, y in cuff[1]], 'glove', 2, 5, cast=(1, 2))


# ================================================================ 脸
#           左眼皮高  右眼皮高  眉斜  眼珠(dx,dy)  瞳孔(宽,高)  嘴
FACES = {
    '平时': dict(lid=(-.50, -.22), slant=.24, look=(2.4, .6), pup=(10.4, 7.0), mouth='smirk'),
    '装可怜': dict(lid=(-1.2, -1.2), slant=-.26, look=(0, -1.0), pup=(11.6, 10.8), mouth='pout', tear=1),
    '起杀心': dict(lid=(-.14, -.14), slant=.42, look=(1.5, 3.4), pup=(10.4, 3.0), mouth='grin'),
    '得手了': dict(lid=(9, 9), slant=0, look=(0, 0), pup=(7, 5), mouth='cat'),
    '被夸了': dict(lid=(-1.2, -1.2), slant=-.12, look=(0, 0), pup=(11.8, 11.6), mouth='o', blush=1, love=1),
    '没人理': dict(lid=(-.05, -.05), slant=-.22, look=(-4, 3.6), pup=(9.4, 6.6), mouth='sad'),
}


def face(c, head, f, ox=0, oy=0):
    f = FACES[f]
    EY = [(118 + ox, 85 + oy, 18.0, 17.5, -1), (166 + ox, 85 + oy, 16.5, 17.0, 1)]
    for i, (x, y, a, b, sgn) in enumerate(EY):
        # 眼睛长在两个鼓包上
        bump = c.ell(x, y - 1, a + 4, b + 4) & head
        lid_v = c.inflate(c.ell(x, y - 1, a + 4, b + 4), 100)
        c.shade(bump, 1, 2, 1, head)
        c.put(bump, 'skin', np.clip(np.round(1.6 + lid_v * 3.6), 2, 5).astype(int))
        ball = c.ell(x, y, a, b)
        if f['lid'][i] > 2:                                      # 眯成一道弯
            for d, l in ((0, 0), (1, 0), (2, 1)):
                c.line([(x - a + 2, y + 5 + d), (x - 6, y - 2 + d), (x + 1, y - 4 + d), (x + 7, y - 1 + d), (x + a - 2, y + 5 + d)], 'skin', l)
            continue
        c.put(ball, 'eye', 2)
        c.put(c.ell(x - 3, y - 1, a - 5, b - 4), 'eye', 3)
        c.put(ball & ~c.ell(x, y - 2.4, a, b), 'eye', 1)
        lx, ly = x + f['look'][0], y + f['look'][1]
        ir = 14.2
        iris = c.ell(lx, ly, ir, ir) & ball
        c.put(iris, 'iris', 1)
        c.put(c.ell(lx, ly + 1.2, ir - 1.6, ir - 2) & ball, 'iris', 2)
        c.put(c.ell(lx + 1.5, ly + 4.5, ir - 5, ir - 6.5) & ball, 'iris', 3)
        pw, ph = f['pup']
        pup = (np.abs((c.X - lx) / pw) ** 2.8 + np.abs((c.Y - ly) / ph) ** 2.4 <= 1) & ball      # 章鱼的横瞳孔
        if f.get('love'):                                        # 有人夸他一句，瞳孔就变成心
            hu, hv = np.abs(c.X - lx) / 9.6, (ly + 1 - c.Y) / 9.6
            pup = (hu ** 2 + (hv * 1.1 - .72 * np.sqrt(hu)) ** 2 <= .8) & ball
        c.put(pup, 'ink', 0)
        c.put(pup & (c.Y > ly + ph * .45), 'ink', 1)
        # 上眼皮：斜着压下来，往中间低 = 坏
        cut = y + f['lid'][i] * b + (c.X - x) * -sgn * f['slant']
        lid = ball & (c.Y < cut)
        c.put(lid, 'skin', np.clip(np.round(1.2 + lid_v * 3.6), 2, 4).astype(int))
        c.put(ball & (c.Y >= cut) & (c.Y < cut + 1.6), 'skin', 0)
        c.add(ball & (c.Y >= cut + 1.6) & (c.Y < cut + 3.6) & (c.r == NAMES.index('eye')), -1)
        hy = max(ly - 4, cut[int(y), int(np.clip(lx - 4, 0, c.w - 1))] + 3.5)
        c.put(c.ell(lx - 5, hy, 3.6, 3.0) & ball, 'eye', 3)
        c.put(c.ell(lx + 5.5, ly + 3.4, 1.7, 1.5) & ball, 'eye', 2)
        # 睫毛一样的眼角，黑眼圈
        ex = x + sgn * (a - 1)
        c.line([(x - 8, y + b + 2.4), (x, y + b + 3.4), (x + 8, y + b + 2.4)], 'skin', 2, head)
        if f.get('tear'):
            c.put(c.ell(x + sgn * 4, y + b - 1.5, 4, 2.4) & ball, 'steel', 3)
            c.put(c.ell(x + sgn * 4 - 1, y + b - 2, 1.6, .9) & ball, 'steel', 4)
    # 腮红
    for x, y in ((104 + ox, 111 + oy), (180 + ox, 110 + oy)):
        n = 2 if f.get('blush') else 1
        for k in range(3):
            c.line([(x + k * 4 - 5, y + 2), (x + k * 4 - 3, y - 2)], 'heart', 3, head, False)
            if n > 1:
                c.line([(x + k * 4 - 4, y + 2), (x + k * 4 - 2, y - 2)], 'heart', 3, head, False)
    x, y = 143 + ox, 112 + oy
    k = f['mouth']
    if k == 'smirk':
        for d in (0, 1):
            c.line([(x - 11 + d * 3, y - 1), (x - 5, y + 2 + d), (x + 3, y + 2 + d), (x + 10, y - 3 + d), (x + 13 - d, y - 7 + d)], 'skin', 0)
        c.put(c.poly([(x + 3, y + 1), (x + 8, y - 1), (x + 6.5, y + 5)], False), 'eye', 3)
        c.line([(x + 13, y - 8), (x + 14, y - 5)], 'skin', 1)
    elif k == 'pout':
        c.line([(x - 5, y + 2), (x - 3, y), (x, y - 1), (x + 3, y), (x + 5, y + 2)], 'skin', 0)
        c.line([(x - 3, y + 4), (x + 3, y + 4)], 'skin', 1)
    elif k == 'grin':
        g = c.poly([(x - 15, y - 5), (x - 7, y - 1), (x, y), (x + 8, y - 1), (x + 16, y - 7), (x + 11, y + 4), (x, y + 8), (x - 9, y + 5)])
        c.put(g, 'ink', 0)
        for i in range(8):
            q = x - 13 + i * 3.7
            c.put(c.poly([(q, y - 6), (q + 3.7, y - 6), (q + 1.8, y + 3.4)], False) & g, 'eye', 3)
            c.put(c.poly([(q + 1.8, y + 9), (q + 5.4, y + 9), (q + 3.6, y + 3)], False) & g, 'eye', 2)
    elif k == 'cat':
        c.line([(x - 12, y - 4), (x - 8, y), (x - 4, y), (x, y - 4), (x + 4, y), (x + 8, y), (x + 12, y - 4)], 'skin', 0)
        c.put(c.poly([(x + 4, y + 1), (x + 8, y + 1), (x + 6, y + 5)], False), 'eye', 3)
    elif k == 'o':
        c.put(c.ell(x, y + 1, 4, 3.4), 'ink', 0)
        c.put(c.ell(x, y + 2.6, 2.4, 1.5), 'heart', 2)
        c.put(c.poly([(x + 1, y - 2), (x + 4, y - 2), (x + 2.6, y + 1.6)], False), 'eye', 3)
    elif k == 'sad':
        c.line([(x - 9, y + 3), (x - 5, y + .4), (x + 1, y), (x + 6, y + 1), (x + 10, y + 5)], 'skin', 0)


HEAD = [(150, 8), (178, 20), (194, 46), (196, 78), (191, 105), (171, 122), (143, 128), (114, 124), (95, 111), (86, 95), (76, 81),
        (63, 65), (60, 44), (74, 22), (108, 7)]


def head(c, expr='平时', ox=0, oy=0):
    m = c.poly([(x + ox, y + oy) for x, y in HEAD])
    v = c.inflate(m)
    c.put(m, 'skin', np.clip(np.round(-.1 + v * 5.6), 1, 5).astype(int), (3, 5), 2)
    inn = ndi.binary_erosion(m, iterations=6)
    lit = c.ell(141 + ox, 107 + oy, 41, 15) & inn
    c.l[lit] = np.maximum(c.l[lit], 3)
    lit = c.ell(133 + ox, 104 + oy, 24, 12) & inn
    c.l[lit] = np.maximum(c.l[lit], 4)
    # 斑：大的几块 + 小点，跟着头的弧度；正面留干净
    for x, y, a, b, d in [(75, 46, 7, 5, -50), (92, 32, 6, 4, -25), (110, 22, 3.4, 2.4, -10), (71, 62, 4, 2.8, 40), (165, 38, 7, 4.6, 40),
                          (178, 56, 4, 5.5, 0), (150, 22, 3.6, 2.4, 15), (90, 58, 3, 2.2, 0), (80, 66, 2, 1.5, 0)]:
        k = c.ell(x + ox, y + oy, a, b, d) & m
        c.add(k, -1)
        if a > 4:
            c.add(c.ell(x + ox + 1, y + oy + 1, a - 2.4, b - 2, d) & m, 0)
    # 额头高光
    c.put(c.ell(122 + ox, 38 + oy, 9, 3.6, -14) & m, 'skin', 6)
    c.put(c.ell(107 + ox, 44 + oy, 2.6, 1.8, -20) & m, 'skin', 6)
    # 头顶那道旧疤，缝过
    c.line([(140 + ox, 44 + oy), (150 + ox, 50 + oy), (157 + ox, 60 + oy)], 'skin', 1)
    for x, y in ((143, 46), (149, 50), (154, 56)):
        c.line([(x - 2 + ox, y + 3 + oy), (x + 3 + ox, y - 3 + oy)], 'skin', 1, None, False)
    # 背光边的冷光
    edge = m & ~(ndi.shift(m.astype(int), (-1, -1), order=0) > 0) & (c.X > 150 + ox)
    c.put(edge, 'petal', 0)
    face(c, m, expr, ox, oy)
    return m


# ================================================================ 全身
def knife(c, x, y, deg):
    t = np.radians(deg)
    T = lambda u, v: (x + u * np.cos(t) - v * np.sin(t), y + u * np.sin(t) + v * np.cos(t))
    c.put(c.poly([T(-3.6, -7), T(3.6, -7), T(4, -30), T(0, -41), T(-2.8, -32)], False), 'steel', 3, (1, 2))
    c.put(c.poly([T(.6, -7), T(3.6, -7), T(4, -30), T(0, -41)], False), 'steel', 1)
    c.line([T(-3, -8), T(-2.6, -31), T(0, -40)], 'steel', 4, None, False)
    c.put(c.poly([T(-7, -8), T(7, -8), T(7, -4.6), T(-7, -4.6)], False), 'brass', 3)
    c.line([T(-6, -5), T(7, -5)], 'brass', 1, None, False)
    c.put(c.poly([T(-2.4, -4), T(2.4, -4), T(2.4, 12), T(-2.4, 12)], False), 'line', 2)


def flower(c, x, y):
    """蔫了一片花瓣的小花"""
    c.line([(x, y), (x + 1, y - 10), (x - 1, y - 20), (x + 1, y - 27)], 'leaf', 1)
    c.line([(x + 1, y), (x + 2, y - 10), (x, y - 20), (x + 2, y - 27)], 'leaf', 2)
    c.put(c.poly([(x + 1, y - 13), (x + 8, y - 19), (x + 12, y - 17), (x + 7, y - 12)]), 'leaf', 2)
    c.line([(x + 2, y - 13), (x + 10, y - 17)], 'leaf', 3)
    fx, fy = x + 2, y - 31
    for i in range(6):
        t = np.radians(i * 60 - 80)
        r = 7
        if i == 2:
            continue
        c.put(c.ell(fx + np.cos(t) * r, fy + np.sin(t) * r, 5, 3.7, i * 60 - 80), 'petal', 3 if i in (0, 5, 4) else 2, (1, 1))
        c.line([(fx, fy), (fx + np.cos(t) * 8, fy + np.sin(t) * 8)], 'petal', 1, None, False)
    c.put(c.ell(fx, fy, 3.6, 3.4), 'brass', 3)
    c.put(c.ell(fx + 1, fy + 1, 2, 1.8), 'brass', 2)
    c.put(c.ell(x + 15, y - 21, 3.8, 2.4, 40), 'petal', 2)              # 掉下来的那片


def coat(c):
    m = c.poly([(100, 118), (84, 124), (76, 140), (74, 165), (68, 195), (58, 226), (54, 243), (74, 250), (96, 252), (118, 249), (130, 236),
                (137, 236), (150, 249), (172, 253), (196, 249), (210, 241), (203, 216), (194, 188), (190, 160), (188, 138), (178, 124), (162, 118)])
    # 大面：圆桶一样左亮右暗
    t = (c.X - (131 + (c.Y - 180) * .02)) / (56 + (c.Y - 120) * .16)
    lv = np.where(t < -.86, 3, np.where(t < -.38, 4, np.where(t < .22, 3, np.where(t < .7, 2, 1))))
    c.put(m, 'coat', lv, (2, 5), 2)
    return m


def body(expr='平时'):
    c = Cv()
    # 背后藏刀的那条
    c.tube([(172, 218, 11), (214, 222, 10), (243, 202, 8.6), (252, 172, 7.2), (247, 142, 5.8), (250, 122, 4.8)], hi=4, cups=1, cupstart=.35)
    knife(c, 252, 106, 8)
    c.tube([(249, 130, 5), (258, 122, 4.4), (260, 111, 3.8), (253, 106, 3.4), (246, 111, 2.8), (249, 117, 2.2)], hi=5, cast=(1, 2))
    # 大衣里子
    ins = c.poly([(72, 236), (110, 225), (160, 225), (196, 236), (190, 254), (134, 252), (78, 254)])
    c.put(ins, 'line', 0)
    # 后面一条腿（暗一档）
    c.tube([(108, 236, 10), (98, 262, 9), (78, 280, 7), (58, 284, 5), (46, 277, 3.4), (49, 270, 2)], hi=3, cups=-1, cupstart=.4)
    # 前面两条腿
    c.tube([(94, 238, 12), (84, 264, 11), (70, 288, 8.4), (46, 299, 6), (26, 296, 4.2), (20, 286, 3), (27, 281, 1.8)], cups=-1, cupstart=.4)
    c.tube([(178, 238, 12), (190, 264, 11), (204, 288, 8.4), (226, 299, 6), (244, 294, 4.2), (248, 284, 3), (241, 280, 1.8)], hi=5, cups=1, cupstart=.4)
    # 中间两条：自己牵着自己，触手尖交叉着绕成一颗心
    A = [(111, 234, 11.5), (101, 258, 10.4), (104, 281, 8.4), (120, 293, 6.4), (138, 290, 5), (151, 280, 4.2), (153, 270, 3.6), (146, 265, 3), (138, 270, 2.2)]
    B = [(272 - x, y, r) for x, y, r in A]
    c.tube(B, hi=5)
    c.tube(A, cast=(1, 2))
    c.tube(B[-4:], hi=5, cast=(1, 1))
    m = coat(c)
    # 下摆开口：两片往外翻，露里子
    for side, P in ((-1, [(130, 178), (127, 205), (118, 249), (126, 251), (134, 236), (134, 200)]), (1, [(133, 178), (137, 205), (150, 249), (142, 251), (135, 236), (133, 200)])):
        c.put(c.poly(P) & (m | ins), 'line', 2 if side > 0 else 1)
    # 褶
    for P, w, d in [([(86, 178), (80, 205), (70, 240)], 6, -1), ([(100, 180), (99, 210), (92, 250)], 5, -1), ([(94, 182), (90, 210), (82, 246)], 4, 1),
                    ([(113, 180), (113, 210), (108, 250)], 3.4, -1), ([(154, 180), (160, 210), (168, 252)], 5, -1), ([(148, 182), (152, 214), (158, 250)], 3, 1),
                    ([(174, 178), (184, 208), (192, 250)], 6, -1), ([(167, 182), (175, 214), (180, 250)], 3, 1), ([(96, 168), (108, 164), (118, 156)], 3.4, -1),
                    ([(98, 160), (106, 150), (110, 138)], 3, -1), ([(170, 168), (160, 162), (152, 152)], 3.4, -1)]:
        c.fold(P, w, d, m)
    # 下摆的线脚
    for x in range(58, 208, 5):
        k = c.poly([(x, 200), (x + 3, 200), (x + 3, 270), (x, 270)], False) & m & (c.r == NAMES.index('coat'))
        ys = np.where(k)[0]
        if len(ys):
            c.add(k & (c.Y == ys.max() - 5), 1)
    # 门襟和扣子
    c.line([(131, 130), (132, 152), (131, 178)], 'coat', 0, m)
    for x, y in ((120, 158), (143, 158), (113, 198), (152, 199)):
        c.put(c.ell(x + .6, y + 1, 3.2, 3.2), 'coat', 0)
        c.put(c.ell(x, y, 2.8, 2.8), 'brass', 2)
        c.put(c.ell(x - .8, y - .8, 1.4, 1.4), 'brass', 4)
    # 腰带
    b = c.poly([(74, 168), (100, 173), (131, 175), (165, 173), (192, 167), (193, 178), (165, 184), (131, 186), (100, 184), (73, 179)], False)
    lv = np.where(c.X < 96, 3, np.where(c.X < 150, 2, 1))
    c.put(b, 'coat', lv, (0, 3), 1)
    c.line([(74, 168), (100, 173), (131, 175), (165, 173)], 'coat', 5, b)
    c.add(c.poly([(74, 177), (100, 182), (131, 184), (165, 182), (193, 176), (193, 180), (131, 188), (73, 181)], False) & b, -1)
    c.put(c.poly([(124, 172), (140, 172), (140, 188), (124, 188)], False), 'brass', 2, (2, 2))
    c.put(c.poly([(127, 175), (137, 175), (137, 185), (127, 185)], False), 'coat', 1)
    c.line([(124, 172), (140, 172)], 'brass', 4, None, False)
    c.line([(124, 172), (124, 188)], 'brass', 3, None, False)
    c.line([(132, 180), (140, 180)], 'brass', 4, None, False)
    c.put(c.poly([(150, 180), (158, 181), (165, 204), (160, 208), (154, 204)], False), 'coat', 2, (2, 2))     # 带子头
    c.line([(150, 180), (154, 204)], 'coat', 4, None, False)
    # 口袋：塞着偷来的怀表
    c.put(c.poly([(78, 203), (103, 208), (102, 215), (76, 210)], False), 'coat', 4, (1, 2))
    c.line([(78, 203), (103, 208)], 'coat', 6, None, False)
    c.put(c.poly([(164, 209), (190, 203), (192, 210), (166, 216)], False), 'coat', 2, (1, 2))
    c.line([(164, 209), (190, 203)], 'coat', 4, None, False)
    P = spline([(88, 207), (89, 218), (96, 224), (103, 216), (106, 186)], False, 9)
    for i, (x, y) in enumerate(P):
        c.put((np.abs(c.X - round(x)) + np.abs(c.Y - round(y)) < .5), 'brass', 4 if i % 3 == 0 else 2)
    # 心口的补丁：缝上去的半颗心
    hp = c.poly([(166, 145), (164, 142), (160, 140.6), (156, 142), (154.6, 146), (156, 151), (160, 156), (166, 161), (172, 156), (176, 151), (177.4, 146), (176, 142), (172, 140.6), (168, 142)])
    crack = c.line([(166, 144), (168, 148), (164, 151), (168, 155), (165, 163)], None, 0, hp, False)
    c.put(hp, 'heart', 2, (1, 1))
    c.put(hp & (c.X + c.Y * .8 < 278), 'heart', 3)
    c.put(hp & (c.X + c.Y > 326), 'heart', 1)
    c.put(crack, 'coat', 0)
    for x, y, u, v in ((153, 147, 157, 148), (156, 156, 159, 153), (175, 156, 172, 153), (179, 147, 175, 148), (164, 154, 169, 152)):
        c.line([(x, y), (u, v)], 'glove', 3, None, False)
    # 袖子
    def sleeve(P, hi):
        k = c.tube(P, 'coat', 1, hi, cast=(3, 4))
        return k
    a = sleeve([(90, 132, 12), (74, 152, 12), (62, 176, 11.5), (55, 198, 11.5)], 5)
    for P in ([(82, 158), (72, 160), (64, 156)], [(76, 170), (66, 171), (56, 166)], [(68, 188), (60, 188), (50, 184)]):
        c.fold(P, 3.4, -1, a)
        c.fold([(x, y - 3) for x, y in P], 2, 1, a)
    c.tube([(45, 194, 5.2), (54, 198, 5.4), (64, 200, 5.2)], 'coat', 2, 5, cast=(1, 2))
    # 垂着的手
    glove(c, [(47, 207), (59, 207), (64, 216), (63, 229), (53, 233), (42, 229), (42, 216)],
          [[(46, 226, 4.4), (43.5, 233, 4.4), (44, 238, 4.4)], [(53, 228, 4.6), (52.5, 236, 4.6), (53, 241.5, 4.5)], [(60, 226, 4.4), (61.5, 233, 4.4), (62, 238, 4.3)],
           [(59, 214, 4.4), (66, 219, 4.3), (69, 226, 4.1)]],
          [[(48.4, 230), (48, 242)], [(57.4, 230), (57.6, 242)], [(63, 222), (65, 231)]], ([(54, 203), (53, 209)], [(46, 206), (53, 208), (60, 207)]))
    a = sleeve([(177, 133, 12), (192, 152, 12.5), (199, 176, 12), (214, 178, 11.5), (221, 165, 11)], 4)
    for P in ([(190, 172), (199, 176), (209, 172)], [(185, 166), (194, 166), (203, 160)], [(206, 188), (208, 180), (205, 172)]):
        c.fold(P, 3.4, -1, a)
    c.tube([(212, 163, 5.2), (221, 162, 5.4), (231, 164, 5.2)], 'coat', 2, 5, cast=(1, 2))
    # 递花的手：三根指头一圈圈握住花梗，拇指搭在上头
    flower(c, 214, 126)
    glove(c, [(216, 126), (229, 126), (234, 136), (232, 148), (226, 154), (216, 153), (211, 142)],
          [[(226, 131, 4.4), (218, 130, 4.4), (212, 131, 4)], [(226, 139, 4.5), (217, 138.5, 4.5), (210, 139, 4.1)], [(226, 147, 4.3), (218, 146.5, 4.3), (212, 147, 3.9)],
           [(230, 133, 4.4), (227, 124, 4.2), (221, 118, 3.7)]],
          [[(207, 135), (214, 134.6), (221, 135)], [(207, 143), (214, 142.8), (220, 143)], [(216, 126), (221, 125), (226, 130), (227, 135)]],
          ([(222, 158), (222, 152)], [(215, 155), (222, 156.4), (229, 156)]))
    # 立起来的领子：后面一圈
    col = c.poly([(86, 128), (82, 108), (90, 100), (110, 112), (170, 112), (190, 98), (200, 106), (194, 128), (170, 138), (110, 138)])
    c.put(col, 'coat', 1)
    c.put(col & (c.X < 104), 'coat', 2)
    hd = head(c, expr)
    # 前面两片翻领
    L = c.poly([(82, 106), (90, 101), (96, 112), (110, 122), (131, 131), (127, 142), (118, 150), (108, 138), (92, 134), (84, 122)], False)
    c.put(L, 'coat', 4, (2, 3))
    c.put(c.poly([(96, 112), (110, 122), (131, 131), (128, 140), (108, 128)], False) & L, 'coat', 3)
    c.line([(82, 106), (90, 101), (96, 112), (110, 122), (131, 131)], 'coat', 6, None, False)
    c.line([(86, 121), (94, 131), (109, 135), (118, 146)], 'coat', 5, L)
    R = c.poly([(200, 105), (191, 99), (184, 111), (168, 122), (131, 131), (136, 142), (146, 150), (157, 138), (180, 134), (194, 124)], False)
    c.put(R, 'coat', 2, (2, 3))
    c.put(c.poly([(184, 111), (168, 122), (131, 131), (134, 139), (160, 131), (188, 116)], False) & R, 'coat', 3)
    c.line([(200, 105), (191, 99), (184, 111), (168, 122), (131, 131)], 'coat', 5, None, False)
    c.line([(192, 121), (179, 130), (157, 135), (146, 146)], 'coat', 1, R)
    return c


# ================================================================ 游戏里的小人（480×270 那一档，朝右）
SW, SH, FOOT = 80, 72, (38, 66)
#  六条在外面的触手：根 x、节拍、远近
LEGS = [(30, .50, 1), (45, .0, 1), (28, .0, 0), (35, .66, 0), (42, .33, 0), (48, .83, 0)]


def small(kind, i, n):
    c = Cv(SW, SH)
    ph = i / n
    G = FOOT[1]
    if kind == 'walk':
        bob = [0, 1, 1, 0, -1, -1, 0, 1][i % 8] if n == 8 else 0
        sway = np.sin(ph * 2 * np.pi)
        lean = 1
    else:
        bob = [0, 0, 1, 1, 1, 0][i % 6]
        sway, lean = 0, 0
    y = bob
    far = [q for q in LEGS if q[2]]
    near = [q for q in LEGS if not q[2]]

    def leg(q, hi):
        x, p, _ = q
        if kind == 'walk':
            t = (ph + p) % 1
            if t < .6:                                           # 撑地，往后走
                fx, fy = x + 9 - t / .6 * 18, G
            else:                                                # 抬起来往前甩
                k = (t - .6) / .4
                fx, fy = x - 9 + k * 18, G - np.sin(k * np.pi) * 6
            kx = (x + fx) / 2 + 2.4
            tip = -3.4 if t < .6 else -2.2 - 2 * np.sin((t - .6) / .4 * np.pi)
            c.tube([(x, 47 + y, 3.1), (kx, (47 + y + fy) / 2 + 1, 2.7), (fx, fy - 1.4, 1.8), (fx + tip, fy - 1 - (t > .6) * 1.5, 1.2), (fx + tip - 1.6, fy - 2.6, .8)], lo=0, hi=hi, cast=(1, 1))
        else:
            d = (x - 38.5) / 9.5
            w = np.sin(ph * 2 * np.pi + p * 6) * .7
            fx = x + d * 9
            c.tube([(x, 47 + y, 3.2), (x + d * 3, 56, 2.9), (fx, G - 1.6, 2), (fx + np.sign(d) * 3.4, G - 1.6, 1.3), (fx + np.sign(d) * 5.2, G - 4 + w, .8)], lo=0, hi=hi, cast=(1, 1))
    for q in far:
        leg(q, 2)
    # 远处那只手
    ax = 48 + lean - sway * 5
    c.tube([(45, 32 + y, 3), (48 + lean - sway * 2, 38 + y, 3), (ax, 43 + y, 2.8)], 'coat', 0, 2)
    c.put(c.ell(ax, 46 + y, 2.5, 2.7), 'glove', 2)
    c.put(c.ell(ax - .5, 45.4 + y, 1.6, 1.8), 'glove', 3)
    c.put(c.poly([(27, 48 + y), (50, 48 + y), (48, 51 + y), (29, 51 + y)], False), 'line', 0)
    for q in near:
        leg(q, 5)
    # 大衣
    k = -sway * 1.2
    m = c.poly([(33, 28 + y), (29, 32 + y), (28, 40 + y), (24 + k, 50 + y), (31 + k, 52 + y), (39, 51.4 + y), (47 + k, 52 + y), (53 + k, 50 + y), (49, 40 + y), (49, 32 + y), (45, 28 + y)])
    c.put(m, 'coat', np.where(c.X < 30, 4, np.where(c.X < 40, 3, np.where(c.X < 47, 2, 1))), (0, 2), 2)
    c.fold([(33, 42 + y), (31, 47 + y), (29 + k, 53 + y)], 2, -1, m)
    c.fold([(46, 42 + y), (48, 47 + y), (49 + k, 53 + y)], 2, -1, m)
    c.put(c.poly([(43, 42 + y), (45.4 + k, 53 + y), (40.5 + k, 53 + y)], False) & m, 'line', 2)
    b = m & (c.Y >= 39 + y) & (c.Y <= 41 + y)
    c.put(b, 'coat', 1)
    c.put(m & (c.Y == 39 + y) & (c.X < 41), 'coat', 4)
    c.put((np.abs(c.X - 43) <= 1) & (np.abs(c.Y - 40 - y) <= 1), 'brass', 3)
    c.put((c.X == 43) & (c.Y == 40 + y), 'coat', 0)
    c.put((c.X == 41) & (c.Y == 36 + y) | (c.X == 45) & (c.Y == 36 + y), 'brass', 3)
    # 近处的胳膊
    ax = 31 + sway * 6
    c.tube([(33, 32 + y, 3.3), (31 + sway * 2, 38 + y, 3.3), (ax, 43.4 + y, 3.1)], 'coat', 2, 5, cast=(1, 1))
    c.put(c.ell(ax, 47 + y, 2.9, 3.1), 'glove', 3, (1, 1))
    c.put(c.ell(ax - .6, 46.4 + y, 2, 2.2), 'glove', 4)
    c.put(c.ell(ax + 2.6, 46 + y, 1.1, 1.7), 'glove', 3)
    c.put((np.abs(c.X - round(ax)) <= 2) & (c.Y == 44 + y), 'glove', 5)
    # 头：晚半拍
    hy = y + ([0, 0, 1, 1, 0, 0, 0, 0][i % 8] - y if kind == 'walk' else (1 if i in (3, 4) else 0) - y)
    hy, dx = hy + 0, lean
    c.put(c.poly([(29, 31 + y), (28, 26 + y), (32, 25 + y), (48, 25 + y), (52, 26 + y), (50, 32 + y)], False), 'coat', 1)
    P = [(41, .6), (48, 3.6), (52.8, 10), (53.8, 19), (51.4, 26.6), (44, 30), (36.6, 29.6), (31.4, 26.4), (29, 21.4), (26, 16.6), (24.4, 10.6), (27, 4.6), (33.4, 1)]
    m = c.poly([(px + dx, py + hy) for px, py in P])
    v = c.inflate(m, 60)
    c.put(m, 'skin', np.clip(np.round(-.1 + v * 5.6), 1, 5).astype(int), (1, 1))
    lit = c.ell(42 + dx, 25 + hy, 9, 3.6) & ndi.binary_erosion(m)
    c.l[lit] = np.maximum(c.l[lit], 3)
    for a, b_, w, h in ((28, 11, 1.6, 1.2), (33, 7, 1.2, .9), (47, 9, 1.6, 1.2), (28, 15, .8, .8)):
        c.add(c.ell(a + dx, b_ + hy, w, h) & m, -1)
    c.put(c.ell(36 + dx, 8 + hy, 2, .7) & m, 'skin', 6)
    shut = kind == 'blink'
    for x0, w in ((37, 5), (46, 5)):                             # 眼睛 5×5，上面斜着压一道眼皮
        X, Y = x0 + dx - 2, 17 + hy
        inn = x0 == 37
        rows = (['.....', 'ddddd', 'dddd.', '.....', '.....'] if shut else
                (['dd...', 'wkdd.', 'wkkid', 'wkkio', '.wio.'] if inn else ['...dd', '.ddkd', 'dkkio', 'wkkio', '.wio.']))
        if shut:
            rows = ['.....', '.....', 'd...d', '.ddd.', '.....']
        for j, row in enumerate(rows):
            for q, ch in enumerate(row):
                if ch != '.':
                    r_, l_ = {'d': ('skin', 0), 'w': ('eye', 3), 'k': ('ink', 0), 'i': ('iris', 2), 'o': ('iris', 3)}[ch]
                    c.put((c.X == X + q) & (c.Y == Y + j), r_, l_)
        if not shut:
            c.put((c.X == X + 1) & (c.Y == Y + 2 - (0 if not inn else 1)), 'eye', 3)
    for q, w in ((39, 24), (40, 25), (41, 25), (42, 25), (43, 25), (44, 24), (45, 23)):
        c.put((c.X == q + dx) & (c.Y == w + hy), 'skin', 0)
    c.put((c.X == 43 + dx) & (c.Y == 26 + hy), 'eye', 3)
    c.put(((c.X == 33 + dx) | (c.X == 50 + dx)) & (c.Y == 23 + hy), 'heart', 3)
    # 领子
    L = c.poly([(28, 25 + y), (30, 23.4 + y), (33, 27 + y), (42, 31 + y), (39, 34 + y), (30, 31 + y)], False)
    c.put(L, 'coat', 4, (1, 1))
    c.line([(28, 25 + y), (30, 23.4 + y), (33, 27 + y), (42, 31 + y)], 'coat', 5, None, False)
    c.put(c.poly([(54, 25 + y), (52, 23.6 + y), (50, 27 + y), (42, 31 + y), (45, 34 + y), (52, 31 + y)], False), 'coat', 2, (1, 1))
    c.put((np.abs(c.X - 47) + np.abs(c.Y - 35 - y) <= 1), 'heart', 2)
    return c.im()


SMALL = [('idle', i, 6) for i in range(6)] + [('blink', 0, 6)] + [('walk', i, 8) for i in range(8)]


def bust(expr):
    """只要头和领子的一张，表情用"""
    return body(expr).im().crop((52, 0, 203, 156))


def preview(out):
    """设计图和在砂岩镇里走路的动图，只给人看，不进游戏。"""
    from PIL import ImageFont
    root = Path(__file__).resolve().parent.parent
    pv = out / '_preview'
    pv.mkdir(exist_ok=True)
    (pv / '.gdignore').touch()
    f = lambda n: ImageFont.truetype(str(root / 'fonts/PixelFont.ttf'), n)
    full, faces, st = (Image.open(out / n) for n in ('hero_full.png', 'hero_faces.png', 'hero_small.png'))
    up = lambda im, k: im.resize((im.width * k, im.height * k), 0)
    S = Image.new('RGBA', (1500, 1080), (206, 176, 160, 255))
    d = ImageDraw.Draw(S)
    d.rectangle([0, 1000, 836, 1080], fill=(170, 124, 112))
    S.alpha_composite(up(full, 3), (12, 104))
    d.text((36, 30), '云', font=f(48), fill=(74, 34, 52))
    d.text((100, 48), '星际通缉犯、杀手、缺爱', font=f(24), fill=(122, 60, 62))
    for i, k in enumerate(FACES):
        x, y = 852 + i % 3 * 212, 30 + i // 3 * 262
        d.rectangle([x, y, x + 203, y + 214], fill=(158, 132, 134))
        S.alpha_composite(up(faces.crop((151 * i + 38, 46, 151 * i + 140, 153)), 2), (x, y))
        d.text((x + 102, y + 236), k, font=f(24), fill=(74, 34, 52), anchor='mm')
    for j, k in enumerate((0, 7, 9, 12)):
        S.alpha_composite(up(st.crop((SW * k, 0, SW * k + SW, SH)), 3), (836 + j * 156, 556))
    d.text((1168, 796), '游戏里的大小（放大 3 倍）', font=f(24), fill=(74, 34, 52), anchor='mm')
    town = Image.open(root / 'art/sand_town/_preview/槐树下_外面.png').convert('RGBA')
    gy = 434                                                      # 街面
    shot = town.crop((560, 330, 880, 450))
    shot.alpha_composite(st.crop((0, 0, SW, SH)), (150 - FOOT[0], gy - 330 - FOOT[1]))
    S.paste(up(shot, 2).crop((0, 0, 628, 232)), (852, 826))
    S.convert('RGB').save(pv / '主角设计图.png')
    frames = []
    bg = town.crop((480, 190, 960, 460))
    seq = [('walk', i % 8, 40 + i * 3.75) for i in range(56)] + [('idle', i // 2 % 6, 250) for i in range(20)] + [('blink', 0, 250)] * 2 + [('idle', i // 2 % 6, 250) for i in range(12)]
    idx = {(a, b): i for i, (a, b, _) in enumerate(SMALL)}
    mix = Image.new('RGBA', (480, 270 + SH * 4), (190, 150, 130, 255))       # 调色板里多给主角留颜色
    mix.paste(bg, (0, 0))
    for j in range(4):
        mix.alpha_composite(st.crop((SW * j * 2, 0, SW * (j * 2 + 6), SH)), (0, 270 + SH * j))
    pal = mix.convert('RGB').quantize(256, dither=0)
    for a, b, x in seq:
        im = bg.copy()
        q = idx[(a, b)]
        im.alpha_composite(st.crop((SW * q, 0, SW * q + SW, SH)), (round(x) - FOOT[0], gy - 190 - FOOT[1]))
        frames.append(up(im, 2).convert('RGB').quantize(palette=pal, dither=0))
    frames[0].save(pv / '在镇上走路.gif', save_all=True, append_images=frames[1:], duration=100, loop=0)


if __name__ == '__main__':
    out = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / 'art/characters/hero')
    out.mkdir(parents=True, exist_ok=True)
    body().im().save(out / 'hero_full.png')
    sheet = Image.new('RGBA', (151 * len(FACES), 156))
    for i, k in enumerate(FACES):
        sheet.paste(bust(k), (151 * i, 0))
    sheet.save(out / 'hero_faces.png')
    st = Image.new('RGBA', (SW * len(SMALL), SH))
    for i, a in enumerate(SMALL):
        st.paste(small(*a), (SW * i, 0))
    st.save(out / 'hero_small.png')
    preview(out)
