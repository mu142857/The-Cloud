"""主角的正式形象（作者 12-24：「类似人性的章鱼怪，直立行走但是有很多腿在外边，身穿一个大衣，
其中有两个手戴着手套，缺爱，星际通缉犯，杀手，应该是一个很可爱但是又很阴险的脸」）。

    python3 tools/hero_art.py [输出目录] [试玩截图的目录，给了才重出 _preview]

光从左上来，右边背光处勾一道冷光。不描边、不用纯黑纯白、没有半透明；每一格的颜色都来自下面的色阶。
八条触手：两条进袖子戴手套，五条摊在地上撑着，一条在背后藏着刀。
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

W, H = 276, 322


def hx(s):
    return [tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) for c in s.split()]


RAMPS = {
    # 皮肤从 octo.png 那套砖红来，亮部加了两级，立绘才有得过渡
    'skin': hx('4a2234 6b2f3c 8c4040 a9553f c26d4b d78a5e e8ab7c'),
    'pale': hx('7d3c44 a4594f c68066 dfa582 f0c8a2 f6dcbc'),               # 吸盘、触手里侧
    'coat': hx('141c2a 1b2a35 253b40 32504c 446758 5e8168 82a07c'),
    'hat': hx('1a1826 262437 353349 4a475c 64606f 86808a'),
    'band': hx('3a1828 5e2434 86383e a8544c'),
    'line': hx('2a1626 43203a 60304a 7e4458 9c5c66'),                       # 大衣里子
    'glove': hx('6f6474 958a90 bdb2a8 ddd3bf efe7d3 f7f1e2'),
    'brass': hx('4e3432 805638 b4843f dcb35c f3dc95'),
    'steel': hx('343a50 56627a 8595a4 b9c6c8 e6ecdf'),
    'heart': hx('5a1c34 8a2c40 b9434a d9675a'),
    'paper': hx('8f8672 aaa08e c8bea9 e2dac8 f4efe4'),                      # 和「大象的画」那张纸同色
    'pen': hx('3a468c'),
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
        s.shadow = np.zeros((h, w), bool)            # 触手压着地的地方，另存一张影子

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

    def cloth(s, m, axis, folds, ramp='coat', lo=0, hi=5, cast=(2, 3), n=1, bulge=.55):
        """一片布：先按里头的身子（axis = 中线 [(x, y, 半宽)]）给一个很扁的弧面，再叠上褶子的高低，统一打一遍光。
        褶 = (点, 宽, 高)：脊线是尖的，向光一面缓、背光一面陡，布才是挂着的而不是充了气的。"""
        a = spline(axis, False, 24)
        d2 = [np.hypot(s.X - x, s.Y - y) for x, y, _ in a]
        i = np.argmin(d2, 0)
        t = np.gradient(a[:, :2], axis=0)
        t /= np.linalg.norm(t, axis=1)[:, None] + 1e-6
        u = ((s.X - a[i, 0]) * -t[i, 1] + (s.Y - a[i, 1]) * t[i, 0]) / a[i, 2]
        z = np.sqrt(np.clip(1.15 - u ** 2, .02, None)) * a[i, 2] * bulge
        for P, w, h in folds:
            q = spline(P, False, 16)
            D = np.stack([np.hypot(s.X - x, s.Y - y) for x, y in q])
            j = D.argmin(0)
            k = np.linspace(0, 1, len(q))[j]
            z += h * np.clip(1 - D.min(0) / (w * (.45 + .55 * k)), 0, 1) ** 1.35 * np.clip(np.minimum(k * 5, 1.25 - k * .6), 0, 1)
        gy, gx = np.gradient(ndi.gaussian_filter(z, 1.0))
        v = (-gx * LIGHT[0] - gy * LIGHT[1] + LIGHT[2]) / np.sqrt(gx ** 2 + gy ** 2 + 1)
        lv = np.clip(np.round(lo + (v + .12) / 1.06 * (hi - lo)), lo, hi).astype(int)
        lv = ndi.median_filter(ndi.median_filter(lv, 5), 3)                             # 去掉单颗的噪点，色块才干净
        return s.put(m, ramp, lv, cast, n)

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
# lid 左右眼皮盖到哪（-1 全睁，1 全闭），slant 眼皮往鼻梁斜多少，look 眼珠偏移，pup 横瞳孔半宽半高
FACES = {
    '平时': dict(lid=(-.12, -.02), slant=.30, look=(1.6, 1.2), pup=(6.4, 3.4), mouth='smirk'),
    '装可怜': dict(lid=(-.8, -.8), slant=-.24, look=(0, -.6), pup=(7.4, 6.2), mouth='pout', tear=1),
    '起杀心': dict(lid=(.12, .12), slant=.44, look=(1.0, 2.2), pup=(6.6, 1.5), mouth='grin', dark=1),
    '得手了': dict(lid=(9, 9), slant=0, look=(0, 0), pup=(7, 5), mouth='cat'),
    '被夸了': dict(lid=(-.72, -.72), slant=-.10, look=(0, 1.6), pup=(8, 8), mouth='o', love=1),
    '没人理': dict(lid=(.06, .06), slant=-.24, look=(-3, 2.4), pup=(5.8, 3), mouth='sad'),
}


def brim_y(x):
    """帽檐影子的下沿：压过眉骨，斜着往右低"""
    return 85 + (x - 142) * .09 - ((x - 142) / 46) ** 2 * 5


def face(c, head, f):
    f = FACES[f]
    EY = [(121, 89, 14.0, 11.4, -1), (161, 91, 13.0, 11.0, 1)]
    # 颧骨底下凹进去一块，鼻梁两侧，法令纹：成年人的脸
    for P, d in (([(98, 98), (106, 104), (116, 112), (124, 121), (112, 120), (102, 111)], -1), ([(185, 98), (176, 105), (168, 113), (162, 121), (174, 118), (183, 108)], -1),
                 ([(137, 88), (141, 84), (145, 88), (144, 99), (138, 99)], -1)):
        c.add(c.poly(P) & head, d)
    for x, y, a, b, sgn in EY:                                   # 眉骨和眼袋
        c.add(c.ell(x, y, a + 3.4, b + 3.6) & head, -1)
        k = c.ell(x + sgn, y + b + 3.6, a - 2, 3.2, sgn * -8) & head
        c.add(k, 1)
    for i, (x, y, a, b, sgn) in enumerate(EY):
        ball = c.ell(x, y, a, b)
        if f['lid'][i] > 2:                                      # 眯成一道弯
            c.put(ball & head, 'skin', 2)
            c.put(c.ell(x, y - 3, a - 1, b - 4) & head, 'skin', 3)
            for d, l in ((0, 0), (1, 0)):
                c.line([(x - a + 1, y + 4 + d), (x - 5, y - 1 + d), (x + 1, y - 2.4 + d), (x + 6, y - .4 + d), (x + a - 1, y + 4 + d)], 'skin', l)
            continue
        c.put(ball, 'eye', 2)
        lx, ly = x + f['look'][0], y + f['look'][1]
        ir = 9.6
        iris = c.ell(lx, ly, ir, ir) & ball
        c.put(iris, 'iris', 1)
        c.put(c.ell(lx, ly + 1, ir - 1.5, ir - 1.8) & ball, 'iris', 2)
        c.put(c.ell(lx + 1, ly + 4, ir - 4, ir - 5.4) & ball, 'iris', 3)
        pw, ph = f['pup']
        pup = (np.abs((c.X - lx) / pw) ** 2.8 + np.abs((c.Y - ly) / ph) ** 2.4 <= 1) & ball      # 章鱼的横瞳孔
        if f.get('love'):                                        # 有人夸他一句，瞳孔就变成心
            hu, hv = np.abs(c.X - lx) / 7.4, (ly + 1 - c.Y) / 7.4
            pup = (hu ** 2 + (hv * 1.1 - .72 * np.sqrt(hu)) ** 2 <= .85) & ball
        c.put(pup, 'ink', 0)
        cut = y + f['lid'][i] * b + (c.X - x) * -sgn * f['slant']
        lid = ball & (c.Y < cut)
        c.put(lid, 'skin', 2)
        c.put(lid & (c.Y < cut - 5) & (c.X < x + 3), 'skin', 3)
        c.put(ball & (c.Y >= cut) & (c.Y < cut + 2), 'skin', 0)
        # 眼皮和帽檐的影子落在眼白上
        c.add(ball & (c.Y >= cut + 2) & (c.Y < cut + 5.5) & (c.r == NAMES.index('eye')), -1)
        c.add(ball & ~c.ell(x, y - 2, a, b) & (c.r == NAMES.index('eye')), -1)
        hy = max(ly - 3, cut[int(y), int(np.clip(lx - 4, 0, c.w - 1))] + 3.6)
        c.put(c.ell(lx - 4, hy, 1.9, 1.6) & ball, 'eye', 3)
        if f.get('tear'):
            c.put(c.ell(x + sgn * 3, y + b - 1.4, 4, 2) & ball, 'steel', 3)
            c.put(c.ell(x + sgn * 3 - 1, y + b - 1.8, 1.6, .9) & ball, 'steel', 4)
    x, y = 143, 113
    k = f['mouth']
    if k == 'smirk':
        for d in (0, 1):
            c.line([(x - 13 + d * 3, y + 1), (x - 6, y + 3 + d), (x + 3, y + 2.4 + d), (x + 11, y - 2 + d), (x + 16 - d, y - 6 + d)], 'skin', 0, head)
        c.line([(x - 5, y + 7), (x + 1, y + 7.4), (x + 6, y + 6)], 'skin', 1)
        c.put(c.poly([(x + 5, y + 1), (x + 10, y - 1.4), (x + 8.4, y + 6)], False), 'eye', 3)
    elif k == 'pout':
        c.line([(x - 6, y + 3), (x - 3, y + 1), (x, y), (x + 3, y + 1), (x + 6, y + 3)], 'skin', 0)
        c.line([(x - 3, y + 6), (x + 3, y + 6)], 'skin', 1)
    elif k == 'grin':
        g = c.poly([(x - 19, y - 7), (x - 9, y - 2), (x, y - 1), (x + 9, y - 2), (x + 20, y - 9), (x + 14, y + 3), (x, y + 8), (x - 12, y + 4)])
        c.put(g, 'ink', 0)
        for i in range(10):
            q = x - 17 + i * 3.7
            c.put(c.poly([(q, y - 9), (q + 3.7, y - 9), (q + 1.8, y + 2.6)], False) & g, 'eye', 2)
            c.put(c.poly([(q + 1.8, y + 9), (q + 5.4, y + 9), (q + 3.6, y + 3)], False) & g, 'eye', 1)
    elif k == 'cat':
        c.line([(x - 14, y - 4), (x - 9, y + 1), (x - 4, y + 1), (x, y - 2), (x + 4, y + 1), (x + 9, y + 1), (x + 15, y - 5)], 'skin', 0)
        c.put(c.poly([(x + 5, y + 2), (x + 9, y + 2), (x + 7, y + 7)], False), 'eye', 3)
    elif k == 'o':
        c.put(c.ell(x, y + 2, 5, 3.6), 'ink', 0)
        c.put(c.ell(x, y + 4, 3, 1.4), 'heart', 1)
        c.put(c.poly([(x + 1, y - 2), (x + 4.4, y - 2), (x + 2.8, y + 2.4)], False), 'eye', 3)
    elif k == 'sad':
        c.line([(x - 11, y + 5), (x - 6, y + 1.4), (x + 1, y + 1), (x + 7, y + 2), (x + 12, y + 6)], 'skin', 0)


HEAD = [(146, 127), (126, 122), (110, 111), (99, 97), (86, 87), (70, 76), (59, 59), (58, 40), (68, 24), (88, 14), (114, 12), (146, 18), (174, 32), (187, 54), (189, 76),
        (184, 96), (171, 113), (160, 122)]
SPOTS = [(76, 44, 7, 5, -50), (94, 28, 5, 3.4, -25), (72, 62, 4, 3, 40), (92, 50, 3.4, 2.4, 0), (84, 70, 3, 2.2, 30), (106, 21, 2.4, 1.6, 0), (98, 82, 2.4, 1.8, 30), (66, 52, 1.6, 2, 0),
         (182, 82, 1.8, 3, 0), (175, 101, 2, 2.6, 30)]


def hat(c, hd):
    """宽檐旧礼帽，歪扣在前半个脑袋上，压得很低。帽檐被打穿过一个洞，吊牌还没剪：偷来的。"""
    Q = lambda P: [(150 + (x - 142) * .86 + (66 - y) * .10, 64 + (y - 66) * .86 + (x - 142) * .035) for x, y in P]
    q = lambda x: 150 + (x - 142) * .86
    crown = c.poly(Q([(97, 62), (98, 44), (102, 22), (112, 9), (126, 6), (139, 13), (152, 8), (168, 9), (180, 22), (186, 44), (190, 66), (144, 74)]))
    v = c.inflate(crown, 260)
    c.put(crown, 'hat', np.clip(np.round(.2 + v * 4.2), 1, 4).astype(int), (-3, 3), 1)
    c.fold(Q([(139, 12), (135, 24), (138, 38)]), 7, -1, crown)   # 帽顶捏出来的凹
    c.fold(Q([(104, 24), (110, 34), (120, 38)]), 4, -1, crown)
    c.fold(Q([(178, 26), (170, 36), (160, 40)]), 4, -1, crown)
    b = c.poly(Q([(96, 46), (142, 53), (187, 48), (190, 60), (143, 67), (95, 58)]), True, crown)
    c.put(b, 'band', np.where(c.X < q(118), 2, np.where(c.X < q(158), 1, 0)))
    c.line(Q([(97, 47), (142, 53.6), (186, 49)]), 'band', 3, b)
    brim = c.poly(Q([(66, 50), (84, 53), (100, 58), (142, 63), (184, 60), (206, 64), (218, 74), (206, 82), (180, 83), (142, 79), (104, 73), (76, 64), (64, 55)]))
    c.put(brim, 'hat', np.where(c.X < q(112), 3, np.where(c.X < q(172), 2, 1)), (-1, 4), 2)
    c.add(brim & ~(ndi.shift(brim.astype(int), (-4, 0), order=0) > 0), -1)
    top = brim & ~(ndi.shift(brim.astype(int), (1, 0), order=0) > 0)
    c.put(top & (c.X < q(100)) | top & (c.X > q(188)) & (c.X < q(204)), 'hat', 5)
    c.fold(Q([(80, 60), (110, 67), (146, 71)]), 3, 1, brim)
    x, y = Q([(199, 73)])[0]
    c.put(c.ell(x, y, 3, 2.2, 10), 'hat', 0)                     # 弹孔
    c.line([(x - 3, y - 2), (x, y - 3), (x + 3, y - 2)], 'hat', 4)
    c.line([(180, 58), (187, 66), (191, 78), (191, 85)], 'glove', 1)      # 吊牌
    t = c.poly([(187, 86), (191, 83), (196, 85), (199, 98), (190, 100)], False)
    c.put(t, 'glove', 3, (1, 1))
    c.put(t & (c.X > 196), 'glove', 2)
    c.put(c.ell(192, 86.6, 1, 1), 'glove', 0)
    c.line([(190.6, 91.6), (195, 91)], 'heart', 1, t, False)
    c.line([(191.6, 95.6), (196, 95)], 'glove', 0, t, False)


def head(c, expr='平时'):
    m = c.poly(HEAD)
    v = c.inflate(m, 320)
    c.put(m, 'skin', np.clip(np.round(-.3 + v * 5.6), 1, 5).astype(int), (3, 5), 2)
    for x, y, a, b, d in SPOTS:
        k = c.ell(x, y, a, b, d) & m
        c.add(k, -1)
        if a > 4:
            c.add(c.ell(x + 1.2, y + 1.2, a - 2.6, b - 2.2, d) & m, 1)
    c.put(c.ell(84, 27, 7, 2.6, -32) & m, 'skin', 6)
    c.put(c.ell(74, 35, 2, 1.5, -40) & m, 'skin', 6)
    lit = c.poly([(106, 100), (120, 103), (143, 100), (160, 103), (168, 108), (156, 119), (143, 122), (127, 118), (113, 110)]) & m
    c.l[lit] = np.maximum(c.l[lit], 3)
    face(c, m, expr)
    c.line([(107, 106), (112, 112), (118, 116)], 'skin', 0, m)   # 左脸一道旧疤，缝过
    for x, y in ((108, 108), (112, 112), (116, 115)):
        c.line([(x - 1, y + 2), (x + 2, y - 2)], 'skin', 0, m, False)
    # 帽檐的影子：硬边，盖过眉骨和上半只眼睛；往左一直斜到后脑
    k = m & (c.Y < brim_y(c.X) + (7 if FACES[expr].get('dark') else 0)) & (c.X > 98 + (c.Y - 70) * .3) & (c.Y > 56)
    c.add(k & (c.r == NAMES.index('skin')), -2)
    c.add(k & (c.r == NAMES.index('eye')) & (c.l < 3), -1)
    c.add(m & (c.X > 172 + (c.Y - 90) * -.5) & (c.r == NAMES.index('skin')), -1)
    edge = m & ~(ndi.shift(m.astype(int), (-1, -1), order=0) > 0) & (c.X > 160)
    c.put(edge, 'petal', 0)
    hat(c, m)
    return m


# ================================================================ 腿
#  每条：路径（x, y, 半径）、地面线（它自己趴着的那条线，越靠前越低）、吸盘在哪边、最亮到第几级。
#  先从下摆直着坠下来，落地的地方被身子压粗一点，剩下的摊在地上，尖儿贴着地打个弯。
LEGS = [
    ([(110, 236, 9), (105, 256, 8.8), (94, 268, 8.6), (75, 274, 6.8), (56, 274, 5), (42, 270, 3.6), (39, 264, 2.6), (46, 262, 1.7)], 279, -1, 3),
    ([(91, 236, 12), (84, 258, 12), (72, 278, 12.6), (52, 288, 10), (32, 291, 7.4), (15, 288, 5.4), (7, 281, 4), (13, 275, 2.8), (21, 277, 1.8)], 297, -1, 6),
    ([(176, 236, 12), (186, 258, 12), (203, 278, 12.4), (225, 287, 9.8), (244, 289, 7.2), (260, 285, 5.2), (266, 278, 3.7), (259, 273, 2.6), (251, 276, 1.7)], 295, 1, 5),
    ([(152, 236, 12.6), (156, 262, 12.6), (166, 288, 13.4), (184, 301, 11), (204, 304, 8.4), (222, 304, 6.2), (234, 299, 4.6), (231, 293, 3.4), (222, 293, 2.4), (217, 297, 1.7)], 312, 1, 5),
    ([(120, 236, 12.6), (116, 262, 12.6), (111, 288, 13.6), (94, 303, 11.2), (74, 308, 8.6), (56, 305, 6.4), (41, 308, 4.8), (31, 304, 3.6), (33, 298, 2.6), (40, 299, 1.8)], 315, -1, 6),
]


def leg(c, P, floor, cups, hi):
    c.shadow |= (leg_mask(c, P) & (c.Y > floor - 14))
    cl = c.Y <= floor
    c.tube(P, hi=hi, cups=cups, cupstart=.46, cast=(2, 3), clip=cl, n=1)
    m = leg_mask(c, P) & cl
    # 贴地那一溜压暗，肚皮底下没有光
    low = m & ~(ndi.shift(m.astype(int), (-2, 0), order=0) > 0) & (c.Y > floor - 5)
    c.add(low & (c.r == NAMES.index('skin')), -2)
    # 弯折处挤出来的皱
    x, y, r = P[2]
    d = -1 if P[3][0] < x else 1
    for k in range(3):
        c.fold([(x - d * r * .9, y - 9 + k * 5), (x - d * r * .4, y - 7 + k * 5), (x + d * r * .1, y - 8 + k * 5)], 2, -1, m)
    q = spline(P, False, 10)
    for i in range(14, len(q) - 24, 9):                          # 皮上的斑
        a = q[i]
        c.add(c.ell(a[0] - 2 + i % 4, a[1] - a[2] * .3, max(1, a[2] * .24), max(.8, a[2] * .17)) & m & (c.r == NAMES.index('skin')), -1)


def leg_mask(c, P):
    m = np.zeros((c.h, c.w), bool)
    for x, y, r in spline(P, False, 20):
        m |= np.hypot(c.X - x, c.Y - y) <= r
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
    """旧风衣：肩是斜的，腰里勒住，往下直直地垂。轮廓用折线，布薄，不鼓。"""
    m = c.poly([(110, 118), (95, 124), (88, 132), (90, 150), (93, 172), (89, 190), (81, 220), (72, 247), (82, 250), (93, 248), (103, 252), (116, 250),
                (125, 253), (130, 212), (134, 212), (145, 254), (158, 251), (170, 253), (183, 249), (197, 250), (190, 222), (181, 192), (177, 172),
                (181, 150), (184, 134), (176, 125), (160, 118)], False)
    c.cloth(m, [(135, 112, 50), (135, 172, 44), (134, 210, 54), (134, 256, 66)], [
        # 腰带以下：从勒紧的地方散开，长短粗细都不一样
        ([(100, 180), (95, 210), (80, 256)], 13, 8), ([(113, 181), (113, 212), (106, 256)], 12, 6), ([(121, 200), (121, 226), (119, 256)], 6, 3),
        ([(151, 181), (156, 214), (160, 256)], 12, 7), ([(168, 180), (178, 212), (188, 256)], 12, 7), ([(166, 212), (171, 234), (173, 256)], 6, 3),
        # 腰带以上：肩头往扣子拽、腰里挤出来的短褶
        ([(97, 130), (108, 146), (121, 157)], 7, 4), ([(95, 142), (103, 156), (117, 166)], 6, 3.5), ([(97, 170), (103, 162), (113, 158)], 4, 2.5),
        ([(112, 171), (114, 164), (120, 160)], 4, 2), ([(180, 140), (172, 156), (158, 170)], 6, 3), ([(152, 171), (150, 163), (143, 156)], 4, 2.5),
        ([(172, 171), (168, 165), (160, 162)], 4, 2)], hi=5, cast=(2, 4), n=2)
    return m


def paper(c):
    """胸口的口袋里塞着一张折起来的白纸。打开是那张大象的画（art/forest_story/drawing_closeup.png），所以翻起来的角上露着几笔蓝圆珠笔。"""
    c.put(c.poly([(153, 162), (150, 135), (168, 129), (175, 158)], False), 'paper', 2, (2, 2))
    fr = c.poly([(149, 162), (146, 139), (167, 133), (172, 160)], False)
    c.put(fr, 'paper', 4, (2, 2))
    c.put(fr & (c.X > 160 + (c.Y - 148) * .16), 'paper', 3)      # 对折过两回，留着十字折痕
    c.line([(157, 136), (161, 160)], 'paper', 2, fr, False)
    c.line([(146, 150), (171, 144)], 'paper', 2, fr, False)
    f = c.poly([(167.4, 133), (152, 137.4), (170, 151)], False)  # 翻起来的角
    c.put(f, 'paper', 2, (-1, 2))
    c.line([(152, 138), (170, 151)], 'paper', 1, None, False)
    for P in ([(158, 137), (162, 138), (165, 141), (166, 146)], [(163, 135), (166, 137), (168, 142)]):      # 露出来的是背和鼻子那几笔
        c.line(P, 'pen', 0, f)
    c.put(c.poly([(144, 156), (174, 151), (176, 157), (146, 162)], False), 'coat', 2, (0, 2))
    c.put(c.poly([(146, 162), (176, 157), (176, 164), (148, 168)], False) & (c.r == NAMES.index('paper')), 'coat', 2)
    c.line([(144, 156), (174, 151)], 'coat', 5, None, False)


def body(expr='平时'):
    c = Cv()
    # 背后藏刀的那条
    c.tube([(172, 218, 11), (214, 222, 10), (243, 202, 8.6), (252, 172, 7.2), (247, 142, 5.8), (250, 122, 4.8)], hi=4, cups=1, cupstart=.35)
    knife(c, 252, 106, 8)
    c.tube([(249, 130, 5), (258, 122, 4.4), (260, 111, 3.8), (253, 106, 3.4), (246, 111, 2.8), (249, 117, 2.2)], hi=5, cast=(1, 2))
    # 大衣里子
    ins = c.poly([(86, 226), (118, 190), (150, 190), (184, 226), (188, 249), (134, 251), (80, 249)], False)
    c.put(ins, 'line', 0)
    for q in LEGS:
        leg(c, *q)
    m = coat(c)
    # 下摆开口：两片往外翻，露里子
    for side, P in ((-1, [(130, 178), (127, 205), (118, 249), (126, 251), (134, 236), (134, 200)]), (1, [(133, 178), (137, 205), (150, 249), (142, 251), (135, 236), (133, 200)])):
        c.put(c.poly(P) & (m | ins), 'line', 2 if side > 0 else 1)
    # 下摆：一道线脚，边上磨毛了几处
    for x in range(72, 200):
        k = (c.X == x) & m & (c.r == NAMES.index('coat')) & (c.Y > 200)
        ys = np.where(k)[0]
        if len(ys):
            if x % 6 < 4:
                c.add(k & (c.Y == ys.max() - 5), -1)
            if x % 23 in (3, 4, 11):
                c.r[ys.max(), x] = -1 if c.r[min(ys.max() + 1, H - 1), x] < 0 else c.r[ys.max(), x]
    # 门襟和扣子
    c.line([(131, 130), (132, 152), (131, 178)], 'coat', 0, m)
    for x, y in ((121, 161), (118, 196), (146, 197)):
        c.put(c.ell(x + .6, y + .8, 2.6, 2.6), 'coat', 0)
        c.put(c.ell(x, y, 2.3, 2.3), 'brass', 1)
        c.put(c.ell(x - .5, y - .5, 1.3, 1.3), 'brass', 3)
    # 腰带
    b = c.poly([(92, 170), (108, 174), (131, 176), (158, 174), (178, 169), (179, 178), (158, 183), (131, 185), (108, 183), (91, 179)], False)
    c.put(b, 'coat', np.where(c.X < 104, 3, np.where(c.X < 148, 2, 1)), (0, 3), 1)
    c.line([(92, 170), (108, 174), (131, 176), (158, 174)], 'coat', 4, b, False)
    c.line([(91, 179), (108, 183), (131, 185), (158, 183), (179, 178)], 'coat', 0, b, False)
    for x, y in ((102, 171), (165, 171)):                         # 裤耳一样的布襻
        c.put(c.poly([(x, y - 2), (x + 3, y - 2), (x + 3, y + 13), (x, y + 13)], False), 'coat', 3 if x < 130 else 2, (1, 1))
    c.put(c.poly([(124, 172), (140, 172), (140, 188), (124, 188)], False), 'brass', 2, (2, 2))
    c.put(c.poly([(127, 175), (137, 175), (137, 185), (127, 185)], False), 'coat', 1)
    c.line([(124, 172), (140, 172)], 'brass', 4, None, False)
    c.line([(124, 172), (124, 188)], 'brass', 3, None, False)
    c.line([(132, 180), (140, 180)], 'brass', 4, None, False)
    c.put(c.poly([(149, 182), (155, 182), (160, 203), (157, 208), (152, 204)], False), 'coat', 2, (2, 2))     # 带子头
    c.line([(149, 182), (152, 204)], 'coat', 4, None, False)
    # 口袋：塞着偷来的怀表
    for P, l in (([(88, 200), (93, 199), (99, 219), (93, 221)], 3), ([(177, 201), (182, 202), (180, 222), (174, 220)], 1)):      # 斜插袋的袋口
        c.put(c.poly(P, False), 'coat', l, (2, 1))
        c.line([P[0], P[3]], 'coat', l + 1, None, False)
    P = spline([(94, 207), (98, 220), (105, 222), (110, 212), (111, 186)], False, 9)
    for i, (x, y) in enumerate(P):
        c.put((np.abs(c.X - round(x)) + np.abs(c.Y - round(y)) < .5), 'brass', 4 if i % 3 == 0 else 2)
    # 袖子：两片布，肘弯里挤褶，袖口一条平的襻带
    a = c.poly([(93, 125), (101, 130), (103, 146), (96, 160), (91, 178), (83, 204), (60, 202), (62, 184), (69, 164), (77, 146), (84, 131)], False)
    c.cloth(a, [(95, 124, 12), (86, 152, 13), (77, 178, 12), (70, 208, 12)], [
        ([(98, 153), (88, 158), (72, 160)], 5, 4), ([(95, 163), (84, 168), (69, 168)], 5, 4), ([(94, 168), (84, 178), (66, 180)], 5, 3.5),
        ([(90, 130), (84, 145), (80, 156)], 5, 3), ([(86, 186), (76, 193), (64, 194)], 4, 2.5)], lo=1, cast=(3, 4))
    k = c.poly([(60, 193), (86, 195), (85, 200), (60, 198)], False) & a
    c.put(k, 'coat', np.where(c.X < 72, 4, 3), (0, 1))
    c.line([(60, 202), (83, 204)], 'coat', 1, a, False)
    c.put(c.ell(79, 197, 1.2, 1.2), 'brass', 3)
    # 垂着的手
    glove(c, [(65, 207), (77, 207), (82, 216), (81, 229), (71, 233), (60, 229), (60, 216)],
          [[(64, 226, 4.4), (61.5, 233, 4.4), (62, 238, 4.4)], [(71, 228, 4.6), (70.5, 236, 4.6), (71, 241.5, 4.5)], [(78, 226, 4.4), (79.5, 233, 4.4), (80, 238, 4.3)],
           [(77, 214, 4.4), (84, 219, 4.3), (87, 226, 4.1)]],
          [[(66.4, 230), (66, 242)], [(75.4, 230), (75.6, 242)], [(81, 222), (83, 231)]], ([(72, 203), (71, 209)], [(64, 206), (71, 208), (78, 207)]))
    a = c.poly([(173, 126), (184, 129), (192, 142), (200, 158), (206, 167), (213, 157), (232, 164), (225, 178), (214, 191), (204, 196), (195, 192), (186, 178), (177, 160), (171, 144)], False)
    c.cloth(a, [(176, 124, 12), (187, 152, 12), (201, 181, 13), (213, 176, 12), (225, 156, 11)], [
        ([(204, 170), (196, 172), (184, 168)], 5, 4), ([(205, 171), (199, 180), (190, 183)], 5, 4), ([(206, 171), (208, 182), (206, 195)], 5, 4),
        ([(208, 168), (216, 176), (219, 185)], 4, 3), ([(178, 132), (186, 148), (190, 162)], 5, 3)], hi=4, cast=(3, 4))
    k = c.poly([(209, 163), (229, 171), (227, 176), (206, 167)], False) & a
    c.put(k, 'coat', np.where(c.X < 218, 3, 2), (0, 1))
    c.line([(213, 157), (232, 164)], 'coat', 1, a, False)
    c.put(c.ell(212, 167, 1.2, 1.2), 'brass', 3)
    # 递花的手：三根指头一圈圈握住花梗，拇指搭在上头
    flower(c, 214, 126)
    glove(c, [(216, 126), (229, 126), (234, 136), (232, 148), (226, 154), (216, 153), (211, 142)],
          [[(226, 131, 4.4), (218, 130, 4.4), (212, 131, 4)], [(226, 139, 4.5), (217, 138.5, 4.5), (210, 139, 4.1)], [(226, 147, 4.3), (218, 146.5, 4.3), (212, 147, 3.9)],
           [(230, 133, 4.4), (227, 124, 4.2), (221, 118, 3.7)]],
          [[(207, 135), (214, 134.6), (221, 135)], [(207, 143), (214, 142.8), (220, 143)], [(216, 126), (221, 125), (226, 130), (227, 135)]],
          ([(222, 158), (222, 152)], [(215, 155), (222, 156.4), (229, 156)]))
    # 立起来的领子：后面一圈
    col = c.poly([(97, 130), (90, 108), (93, 98), (103, 101), (112, 112), (170, 112), (187, 99), (196, 97), (197, 108), (188, 129), (168, 138), (112, 138)], False)
    c.put(col, 'coat', np.where(c.X < 104, 1, 0))
    c.line([(90, 108), (93, 98), (103, 101)], 'coat', 4, None, False)
    c.line([(187, 99), (196, 97), (197, 108)], 'coat', 3, None, False)
    hd = head(c, expr)
    # 前襟的驳头，再压上两片尖领子：都是平的一片布，只有翻折线和边
    c.put(c.poly([(110, 136), (131, 132), (133, 172), (124, 158), (113, 153), (117, 147)], False), 'coat', 3, (1, 2))
    c.line([(110, 136), (117, 147), (113, 153), (124, 158), (133, 172)], 'coat', 1, None, False)
    c.put(c.poly([(152, 134), (131, 132), (133, 172), (146, 159), (156, 151), (150, 146)], False), 'coat', 2, (1, 2))
    c.line([(131, 132), (133, 172)], 'coat', 0, None, False)
    L = c.poly([(90, 107), (98, 113), (110, 123), (131, 133), (121, 138), (108, 153), (97, 139), (91, 124)], False)
    c.put(L, 'coat', 4, (2, 3))
    c.put(c.poly([(110, 123), (131, 133), (121, 138), (108, 153), (107, 138)], False) & L, 'coat', 3)
    c.line([(90, 107), (98, 113), (110, 123), (131, 133)], 'coat', 5, None, False)
    c.line([(93, 126), (99, 138), (107, 148), (119, 135)], 'coat', 2, L, False)
    R = c.poly([(197, 105), (187, 112), (170, 123), (131, 133), (145, 137), (156, 151), (174, 140), (190, 124)], False)
    c.put(R, 'coat', 2, (2, 3))
    c.put(c.poly([(170, 123), (131, 133), (145, 137), (156, 151), (160, 134)], False) & R, 'coat', 3)
    c.line([(197, 105), (187, 112), (170, 123), (131, 133)], 'coat', 4, None, False)
    c.line([(188, 122), (172, 136), (156, 147), (147, 136)], 'coat', 1, R, False)
    paper(c)
    return c


# ================================================================ 游戏里的小人（480×270 那一档，朝右）
SW, SH, FOOT = 80, 72, (38, 66)


def small(kind, i, n):
    """只有帽子、头、大衣和手；露在外面的六条触手由 scripts/hero_legs.gd 现算现画，垫在这张图后面。"""
    c = Cv(SW, SH)
    sway = np.sin(i / n * 2 * np.pi) if kind == 'walk' else 0
    y = [0, 0, 1, 1, 1, 0][i % 6] if kind == 'idle' else 0
    lean = 1 if kind == 'walk' else 0
    # 远处那只手
    ax = 50 + lean - sway * 5
    c.tube([(45, 31 + y, 2.4), (47 + lean - sway * 2, 38 + y, 2.4), (ax, 43 + y, 2.2)], 'coat', 0, 2)
    c.put(c.ell(ax, 46 + y, 2.5, 2.7), 'glove', 2)
    c.put(c.ell(ax - .5, 45.4 + y, 1.6, 1.8), 'glove', 3)
    # 大衣
    k = -sway * 1.2
    m = c.poly([(35, 28 + y), (31, 31 + y), (31.4, 39 + y), (30, 44 + y), (26.6 + k, 52), (33 + k, 52.6), (39, 53.2), (46 + k, 52.8), (51.6 + k, 52), (48.4, 44 + y), (47, 39 + y),
                (48, 31 + y), (44, 28 + y)], False)
    c.put(m, 'coat', np.where(c.X < 31, 4, np.where(c.X < 40, 3, np.where(c.X < 46, 2, 1))), (0, 2), 2)
    for P, d in (([(33, 42 + y), (32, 47 + y), (30 + k, 54)], -1), ([(37, 42 + y), (36.4, 47 + y), (35 + k, 54)], 1), ([(46, 42 + y), (47, 47 + y), (48 + k, 54)], -1)):
        c.fold(P, 2, d, m)
    c.put(c.poly([(43, 42 + y), (45.4 + k, 54), (40.5 + k, 54)], False) & m, 'line', 2)
    b = m & (c.Y >= 39 + y) & (c.Y <= 41 + y)
    c.put(b, 'coat', 1)
    c.put(m & (c.Y == 39 + y) & (c.X < 41), 'coat', 4)
    c.put((np.abs(c.X - 43) <= 1) & (np.abs(c.Y - 40 - y) <= 1), 'brass', 3)
    c.put((c.X == 43) & (c.Y == 40 + y), 'coat', 0)
    c.put((c.X == 41) & (c.Y == 36 + y) | (c.X == 45) & (c.Y == 36 + y), 'brass', 3)
    # 近处的胳膊
    ax = 31 + sway * 6
    c.tube([(33.4, 31 + y, 2.5), (31.4 + sway * 2, 38 + y, 2.6), (ax, 43.4 + y, 2.4)], 'coat', 2, 5, cast=(1, 1))
    c.put(c.ell(ax, 47 + y, 2.9, 3.1), 'glove', 3, (1, 1))
    c.put(c.ell(ax - .6, 46.4 + y, 2, 2.2), 'glove', 4)
    c.put(c.ell(ax + 2.6, 46 + y, 1.1, 1.7), 'glove', 3)
    c.put((np.abs(c.X - round(ax)) <= 2) & (c.Y == 44 + y), 'glove', 5)
    # 头
    h, d = (1 if kind == 'idle' and i in (3, 4) else 0), lean
    c.put(c.poly([(29, 31 + y), (28, 26 + y), (32, 25 + y), (48, 25 + y), (52, 26 + y), (50, 32 + y)], False), 'coat', 1)
    bag = c.poly([(px + d, py + h) for px, py in [(36, 27), (31, 23), (25.6, 19.4), (22, 14), (21.4, 8), (24, 3.4), (30, 1), (37, 1.4), (42, 5), (44, 16)]])
    v = c.inflate(bag, 60)
    c.put(bag, 'skin', np.clip(np.round(-.2 + v * 5.4), 1, 5).astype(int))
    for x, w, a, b_ in ((25, 11, 1.4, 1.7), (30, 5, 1.6, 1.1), (27, 16.4, 1, 1), (31, 11, 1, .8)):
        c.add(c.ell(x + d, w + h, a, b_) & bag, -1)
    m = c.poly([(px + d, py + h) for px, py in [(32, 14), (42, 13), (52, 15), (52.4, 21), (49.6, 26.6), (43, 30), (36.6, 28.4), (32.4, 23)]])
    c.put(m, 'skin', np.where(c.X > 48 + d, 1, np.where(c.X < 34 + d, 2, 3)))
    c.put(m & (c.Y < 20 + h), 'skin', 1)                         # 帽檐的影子
    c.put(m & (c.Y >= 24 + h) & (c.X < 37 + d), 'skin', 2)
    pal = {'d': ('skin', 0), 'w': ('eye', 2), 'k': ('ink', 0), 'i': ('iris', 2), 'o': ('iris', 3)}
    R = {'a': ['dd...', 'wkdd.', 'wiiod', '.dd..'], 'b': ['...dd', '.ddkw', 'dioow', '..dd.']}
    if kind == 'blink':
        R = {'a': ['.....', '.....', 'ddddd', '.....'], 'b': ['.....', '.....', 'ddddd', '.....']}
    for q, x0 in (('a', 35), ('b', 44)):
        for jj, row in enumerate(R[q]):
            for u, ch in enumerate(row):
                if ch != '.':
                    c.put((c.X == x0 + d + u) & (c.Y == 19 + h + jj) & m, *pal[ch])
    for x, w in ((39, 25), (40, 26), (41, 26), (42, 26), (43, 26), (44, 26), (45, 25), (46, 24)):
        c.put((c.X == x + d) & (c.Y == w + h), 'skin', 0)
    c.put((c.X == 44 + d) & (c.Y >= 27 + h) & (c.Y <= 27 + h), 'eye', 3)
    # 帽子
    T = lambda P: [(45.4 + (x - 42) * .84 + (14 - w) * .1 + d, 14.6 + (w - 14) * .9 + (x - 42) * .04 + h) for x, w in P]
    cr = c.poly(T([(32, 13), (32.6, 7), (34, 2.4), (38, .6), (42, 2.4), (46, .8), (50, 3), (51.4, 8), (52.4, 14), (42, 15)]))
    c.put(cr, 'hat', np.where(c.X < 42 + d, 4, np.where(c.X < 50 + d, 3, 2)), (-1, 1), 1)
    c.fold(T([(42, 2), (41, 5), (42, 8)]), 2.4, -1, cr)
    bd = c.poly(T([(30, 9.6), (42, 11), (54, 9.6), (54, 13), (42, 14), (30, 13)]), True, cr)
    c.put(bd, 'band', np.where(c.X < 44 + d, 2, 1))
    br = c.poly(T([(24, 11), (29, 12), (42, 13.6), (54, 13.4), (59, 15.6), (55, 18), (42, 17.6), (30, 15.6), (24, 13)]))
    c.put(br, 'hat', np.where(c.X < 40 + d, 3, 2), (-1, 1), 1)
    c.put(br & ~(ndi.shift(br.astype(int), (-1, 0), order=0) > 0), 'hat', 1)
    c.put(br & ~(ndi.shift(br.astype(int), (1, 0), order=0) > 0) & (c.X < 38 + d), 'hat', 5)
    c.line([(53 + d, 15 + h), (54 + d, 19 + h)], 'glove', 1, None, False)
    c.put((c.X >= 53 + d) & (c.X <= 55 + d) & (c.Y >= 20 + h) & (c.Y <= 23 + h), 'glove', 3)
    c.put((c.X == 54 + d) & (c.Y == 22 + h), 'heart', 1)
    # 领子
    L = c.poly([(29, 25 + y), (31, 23.4 + y), (33, 27 + y), (42, 31 + y), (37, 35 + y), (31, 30 + y)], False)
    c.put(L, 'coat', 4, (1, 1))
    c.line([(29, 25 + y), (31, 23.4 + y), (33, 27 + y), (42, 31 + y)], 'coat', 5, None, False)
    c.put(c.poly([(53, 25 + y), (51, 23.6 + y), (49, 27 + y), (42, 31 + y), (46, 34 + y), (50, 30 + y)], False), 'coat', 2, (1, 1))
    c.put((c.X >= 46) & (c.X <= 48) & (c.Y >= 34 + y) & (c.Y <= 36 + y), 'paper', 4)
    c.put((c.X == 48) & (c.Y >= 35 + y) & (c.Y <= 36 + y), 'paper', 2)
    c.put((c.X >= 45) & (c.X <= 49) & (c.Y == 37 + y), 'coat', 3)
    return c.im()


SMALL = [('idle', i, 6) for i in range(6)] + [('blink', 0, 6)] + [('walk', i, 8) for i in range(8)]


def bust(expr):
    """只要头和领子的一张，表情用"""
    return body(expr).im().crop((56, 0, 216, 156))


def preview(out, film):
    """设计图和走路动图，只给人看，不进游戏。film = scenes/hero_test.tscn -- --film=目录 存下来的画面，主角总在 x=220 附近。"""
    from PIL import ImageFont
    root = Path(__file__).resolve().parent.parent
    pv = out / '_preview'
    pv.mkdir(exist_ok=True)
    (pv / '.gdignore').touch()
    f = lambda n: ImageFont.truetype(str(root / 'fonts/PixelFont.ttf'), n)
    full, faces = (Image.open(out / n) for n in ('hero_full.png', 'hero_faces.png'))
    shots = [Image.open(q).convert('RGB') for q in sorted(Path(film).glob('*.png'))][56:]       # 开头镜头还没跟上，不要
    up = lambda im, k: im.resize((im.width * k, im.height * k), 0)
    S = Image.new('RGBA', (1500, 1080), (206, 176, 160, 255))
    d = ImageDraw.Draw(S)
    d.rectangle([0, 920, 836, 1080], fill=(170, 124, 112))
    S.alpha_composite(up(Image.open(out / 'hero_full_shadow.png'), 3), (4, 100))
    S.alpha_composite(up(full, 3), (4, 100))
    d.text((36, 30), '云', font=f(48), fill=(74, 34, 52))
    d.text((100, 48), '星际通缉犯、杀手、缺爱', font=f(24), fill=(122, 60, 62))
    for i, k in enumerate(FACES):
        x, y = 852 + i % 3 * 212, 30 + i // 3 * 262
        d.rectangle([x, y, x + 203, y + 213], fill=(158, 132, 134))
        S.alpha_composite(up(faces.crop((160 * i + 36, 40, 160 * i + 138, 147)), 2), (x, y))
        d.text((x + 102, y + 236), k, font=f(24), fill=(74, 34, 52), anchor='mm')
    for j, (t, y0) in enumerate(((104, 72), (166, 92))):
        S.paste(up(shots[t].crop((142, y0, 298, y0 + 116)), 2), (852 + j * 316, 556))
    S.alpha_composite(up(full.crop((128, 122, 204, 173)), 4), (852, 806))
    draw = Image.open(root / 'art/forest_story/drawing_closeup.png').convert('RGBA')
    S.alpha_composite(draw, (1230, 850))
    d.text((1166, 1048), '胸口那张折起来的白纸，打开是大象的画', font=f(24), fill=(74, 34, 52), anchor='mm')
    S.convert('RGB').save(pv / '主角设计图.png')
    crop = [im.crop((90, 50, 410, 250)) for im in shots]
    mix = Image.new('RGB', (320, 800))
    for i in range(4):
        mix.paste(crop[len(crop) * i // 4], (0, 200 * i))
    pal = mix.quantize(255, dither=0)
    fr = [up(im, 2).quantize(palette=pal, dither=0) for im in crop]
    fr[0].save(pv / '触手找路.gif', save_all=True, append_images=fr[1:], duration=50, loop=0)


if __name__ == '__main__':
    out = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / 'art/characters/hero')
    out.mkdir(parents=True, exist_ok=True)
    c = body()
    c.im().save(out / 'hero_full.png')
    sh = np.roll(c.shadow, (3, 4), (0, 1)) & (c.Y >= 262)         # 地上的影子单独一张，颜色按放在哪儿的地面调
    a = np.zeros((H, W, 4), np.uint8)
    a[sh] = (122, 82, 84, 255)
    Image.fromarray(a).save(out / 'hero_full_shadow.png')
    sheet = Image.new('RGBA', (160 * len(FACES), 156))
    with ProcessPoolExecutor() as pool:
        for i, im in enumerate(pool.map(bust, FACES)):
            sheet.paste(im, (160 * i, 0))
    sheet.save(out / 'hero_faces.png')
    st = Image.new('RGBA', (SW * len(SMALL), SH))
    for i, a in enumerate(SMALL):
        st.paste(small(*a), (SW * i, 0))
    st.save(out / 'hero_small.png')
    if len(sys.argv) > 2:
        preview(out, sys.argv[2])
