"""主角的正式形象（作者 12-24：「类似人性的章鱼怪，直立行走但是有很多腿在外边，身穿一个大衣，
其中有两个手戴着手套，缺爱，星际通缉犯，杀手，应该是一个很可爱但是又很阴险的脸」）。

    python3 tools/hero_art.py [输出目录] [试玩截图的目录，给了才重出 _preview]

光从左上来，右边背光处勾一道冷光。不描边、不用纯黑纯白、没有半透明；每一格的颜色都来自下面的色阶。
八条触手：两条进袖子戴手套，五条摊在地上撑着，一条在背后藏着刀。
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
import hero_head as hh

W, H, TOP = 276, 338, 16                             # TOP：画布顶上多留的一截，给帽子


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
    'glass': hx('15121e 211d31 34314a 5a5d7a 98a1b6'),                       # 墨镜
    'glow': hx('4a2420 7c4320 b87a2c'),                                   # 隔着镜片透出来的眼睛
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

    def __init__(s, w=W, h=H, top=0):
        s.w, s.h, s.top = w, h, top                   # 坐标 y=0 在画布第 top 行
        s.r = np.full((h, w), -1)
        s.l = np.zeros((h, w), int)
        s.Y, s.X = np.mgrid[0:h, 0:w].astype(float)
        s.Y -= top
        s.warp = None                                 # 给了就先把点变一变再画：手、袖子、五官摆别的姿势用
        s.shadow = np.zeros((h, w), bool)            # 触手压着地的地方，另存一张影子

    def at(s, pts):
        """点 (x, y[, 半径]) 过一遍变形"""
        return pts if s.warp is None else [tuple(s.warp(*q[:2])) + tuple(q[2:]) for q in pts]

    def poly(s, pts, smooth=True, clip=None):
        k = 6
        pts = s.at(pts)
        p = spline(pts) if smooth else np.array(pts, float)
        im = Image.new('L', (s.w * k, s.h * k))
        ImageDraw.Draw(im).polygon([((x + .5) * k, (y + s.top + .5) * k) for x, y in p], fill=255)
        m = np.asarray(im, float).reshape(s.h, k, s.w, k).mean((1, 3)) > 127
        return m if clip is None else m & clip

    def ell(s, x, y, a, b, deg=0, clip=None):
        x, y = s.at([(x, y)])[0]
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
        pts = s.at(pts)
        p = spline(pts, False, 30) if smooth else np.array(pts, float)
        m = np.zeros((s.h, s.w), bool)
        for (x0, y0), (x1, y1) in zip(p[:-1], p[1:]):
            n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
            for t in np.arange(n + 1) / n:
                x, y = int(round(x0 + (x1 - x0) * t)), int(round(y0 + (y1 - y0) * t)) + s.top
                if 0 <= x < s.w and 0 <= y < s.h:
                    m[y, x] = True
        if clip is not None:
            m &= clip
        return s.put(m, ramp, lv) if ramp else m

    def fold(s, pts, w, d, clip):
        """褶：两头尖中间宽的一道，把底下的颜色升 / 降 d 级。"""
        c = spline(s.at(pts), False)
        t = np.gradient(c, axis=0)
        t /= np.linalg.norm(t, axis=1)[:, None] + 1e-6
        nrm = np.stack([-t[:, 1], t[:, 0]], 1)
        q = np.linspace(0, 1, len(c))
        hw = (w / 2 * np.sin(np.pi * (.06 + .94 * q)) ** .8)[:, None]
        w, s.warp = s.warp, None                      # 点已经变过了
        s.add(s.poly(np.vstack([c + nrm * hw, (c - nrm * hw)[::-1]]), False, clip), d)
        s.warp = w

    def cloth(s, m, axis, folds, ramp='coat', lo=0, hi=5, cast=(2, 3), n=1, bulge=.55):
        """一片布：先按里头的身子（axis = 中线 [(x, y, 半宽)]）给一个很扁的弧面，再叠上褶子的高低，统一打一遍光。
        褶 = (点, 宽, 高)：脊线是尖的，向光一面缓、背光一面陡，布才是挂着的而不是充了气的。"""
        a = spline(s.at(axis), False, 24)
        d2 = [np.hypot(s.X - x, s.Y - y) for x, y, _ in a]
        i = np.argmin(d2, 0)
        t = np.gradient(a[:, :2], axis=0)
        t /= np.linalg.norm(t, axis=1)[:, None] + 1e-6
        u = ((s.X - a[i, 0]) * -t[i, 1] + (s.Y - a[i, 1]) * t[i, 0]) / a[i, 2]
        z = np.sqrt(np.clip(1.15 - u ** 2, .02, None)) * a[i, 2] * bulge
        for P, w, h in folds:
            q = spline(s.at(P), False, 16)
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
        c = spline(s.at(pts), False, 24)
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
                k = (np.hypot(s.X - px, s.Y - py) <= a) & m
                s.put(k, 'pale', 4)
                if a > 1.7:
                    s.put((np.hypot(s.X - px - .3, s.Y - py - .3) <= a * .5) & m, 'pale', 1)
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
    """手套：cuff = (手腕那截触手从哪到哪, 手套口卷边)。整只手是一块干净的形，只在指缝压一道浅灰（作者 12-23：手不要内部黑线、少阴影、不要木偶感）。"""
    # 手套只到手腕：手套口和袖口之间露着一截触手（作者 12-24：「手腕之后不应该是白色的而是章鱼的触手能够看到一点」）
    cloth = c.r == NAMES.index('coat')
    w = c.tube([(x, y, 5.2) for x, y in cuff[0]], 'skin', 2, 5, cast=cast, clip=~cloth)      # 从袖口里伸出来，不盖住袖子
    c.add(w & ndi.binary_dilation(cloth, iterations=2), -1)      # 袖口压在上面的影子
    m = c.poly(palm)
    for P in fingers:
        q = spline(c.at(P), False, 20)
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


# 说话的口型：嘴的轮廓（离嘴中间多远）、舌头多低（0 = 看不见）
TALK = {
    'small': ([(-10, 1), (-3, 1.6), (5, .6), (12, -2.4), (8, 3), (1, 5), (-6, 3.6)], 0),
    'mid': ([(-11, 0), (-3, .8), (5, -.4), (13, -3.6), (11, 3), (3, 8.4), (-6, 6)], 7.4),
    'wide': ([(-13, -2), (-4, 0), (5, -1.4), (15, -6), (13, 4), (4, 12.6), (-7, 9)], 10.6),
    'round': ([(-4, 1), (1, -.6), (6, 0), (8, 4), (5, 8.4), (0, 8.4), (-4, 5)], 7.6),
}


def cheeks(c, head):
    # 颧骨底下凹进去一块，鼻梁两侧，法令纹：成年人的脸
    for P, d in (([(98, 98), (106, 104), (116, 112), (124, 121), (112, 120), (102, 111)], -1), ([(172, 100), (166, 106), (160, 113), (155, 121), (164, 118), (172, 108)], -1),
                 ([(136, 88), (139, 84), (142, 88), (141, 99), (136, 99)], -1)):
        c.add(c.poly(P) & head, d)


EYES = [(119, 89, 14.0, 11.4, -1), (156, 90, 11.8, 10.8, 1)]


def face(c, head, f):
    f = FACES[f]
    EY = EYES
    cheeks(c, head)
    c.put(c.ell(EY[1][0], EY[1][1], EY[1][2] + 2.4, EY[1][3] + 2) & ~head, 'skin', 1)      # 远处那只眼鼓出脸外，外头还包着一圈眼皮
    head = c.r >= 0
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
    mouth(c, head, f['mouth'])


def mouth(c, head, k):
    """前三种闭嘴 / 半闭是表情自带的，后四种是说话的口型。"""
    x, y = 137, 112
    if k in TALK:
        P, tongue = TALK[k]
        g = c.poly([(x + u, y + v) for u, v in P])
        c.put(g, 'ink', 0)
        if tongue:
            c.put(c.ell(x + 1, y + tongue, 6, 3.4) & g, 'heart', 1)
            c.put(c.ell(x, y + tongue - .6, 3, 1.4) & g, 'heart', 2)
        top = g & ~(ndi.shift(g.astype(int), (1, 0), order=0) > 0)
        c.put(top, 'skin', 0)
        c.put(c.poly([(x + 4, y - 1), (x + 9, y - 2.6), (x + 7.6, y + 4.6)], False), 'eye', 3)      # 那颗小尖牙一直在
    elif k == 'smirk':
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


HX, HY = 124, 65                                         # 颅骨中间在头那张画布上的位置，五官按它对齐
SPOTS = [(-40, -2, -22, 7), (-36, 14, -52, 6), (-41, 18, -20, 4), (-30, 40, -56, 5), (-34, 34, -28, 3.4), (-22, 52, -44, 4), (-42, 4, -40, 3), (-38, 26, -4, 2.6),
         (-36, 30, -74, 4), (40, 30, 8, 3), (-32, 38, -8, 2)]


@lru_cache(None)
def skull3d(w, h, ox, oy, k, th):
    return hh.render(w, h, ox, oy, k, True, th)


def levels(v, lo, hi, n=5):
    return ndi.median_filter(np.clip(np.round(lo + (v + .22) / 1.2 * (hi - lo)), lo, hi).astype(int), n)


def hat(c, mat, lit, sh, q, pose=hh.REST, hang=True):
    """宽檐旧礼帽，套在头上、往前压低。帽檐被打穿过一个洞，吊牌还没剪：偷来的。"""
    x, y, z = q
    c.put(mat == hh.FELT, 'hat', levels(lit, 1, 4))
    c.put(mat == hh.BAND, 'band', levels(lit, 0, 2))
    k = mat == hh.BRIM
    c.put(k, 'hat', levels(lit, 1, 3) - (sh & k))
    up = ~(ndi.shift(k.astype(int), (1, 0), order=0) > 0) & k
    r = np.hypot(x / 66, z / np.where(z > 0, 72, 67))
    c.add(k & (r > .93) & (lit > .35), 1)                        # 帽檐的包边
    c.put((mat == hh.BAND) & (ndi.shift((mat == hh.FELT).astype(int), (1, 0), order=0) > 0), 'band', 3)
    hole = k & ((x - 34) ** 2 + (z - 52) ** 2 < 20)
    c.put(k & ((x - 34) ** 2 + (z - 52) ** 2 < 40), 'hat', 4)    # 弹孔
    c.put(hole, 'hat', 0)
    P = [hh.project(p, True, pose)[:2] + (HX, HY) for p in ((47, -6, 8), (58, -8, 8), (66, -9, 8))]
    ex, ey = P[-1]
    if not hang:                                                 # 说话时吊牌自己晃，另外画
        c.line(P, 'glove', 1, None, False)
        return ex, ey
    c.line(P + [(ex + 1, ey + 7), (ex, ey + 15)], 'glove', 1)    # 吊牌
    t = c.poly([(ex - 4, ey + 16), (ex, ey + 13), (ex + 5, ey + 15), (ex + 7, ey + 28), (ex - 2, ey + 30)], False)
    c.put(t, 'glove', 3, (1, 1))
    c.put(t & (c.X > ex + 4), 'glove', 2)
    c.put(c.ell(ex + .6, ey + 16.6, 1, 1), 'glove', 0)
    c.line([(ex - 1, ey + 21.6), (ex + 4, ey + 21)], 'heart', 1, t, False)
    c.line([(ex, ey + 25.6), (ex + 5, ey + 25)], 'glove', 0, t, False)


def sunglasses(c, how):
    """墨镜（试戴，作者 12-24）：镜片、鼻梁、镜腿都按头的坐标摆，跟着头转。how = '戴好' 或 '滑下来'。"""
    dy, dz = (14, 5) if how == '滑下来' else (0, 0)
    at = lambda x, y, z: tuple(hh.project((x, y + dy, z + dz))[:2] + (HX, HY))
    bow = lambda x: 54 - (x / 38) ** 2 * 12
    lens = lambda k, P: c.poly([at(k * x - (4 * (1 - x / 39) if k > 0 else 0), y, bow(x)) for x, y in P], False)      # 远处那片往鼻梁多包一点，不漏眼睛
    T = [at(-39, 13, 42), at(-46, 8 - dy * .4, 16), at(-46, -2 - dy, -14)]      # 镜腿往后伸，尾巴掖在帽檐底下
    for d in (0, 1, 2):
        c.line([(x, y + d) for x, y in T], 'glass', 2 if d == 0 else 0, None, False)
    eye = (c.r == NAMES.index('iris')) | (c.r == NAMES.index('eye')) & (c.l > 1)
    lit = (c.r == NAMES.index('iris')) & (c.l > 1)
    F = [(4, 10), (20, 7), (39, 8), (39, 16), (36, 26), (28, 32), (17, 32), (9, 27), (5, 18)]
    G = [(7, 12.4), (20, 10), (36.4, 11), (36.4, 16), (33.6, 24.6), (27, 29.4), (18, 29.4), (11, 25), (7.6, 18)]
    fr = lens(-1, F) | lens(1, F)
    c.put(fr | c.poly([at(-6, 11, 54), at(6, 11, 54), at(6, 15, 54), at(-6, 15, 54)], False), 'glass', 1, (1, 2))
    top = fr & ~(ndi.shift(fr.astype(int), (1, 0), order=0) > 0)
    c.put(top & (c.X < 150), 'glass', 3)
    for k in (-1, 1):
        g = lens(k, G)
        c.put(g, 'glass', 0)
        x0, y0 = at(k * 22, 20, bow(22))
        c.put(g & (c.Y > y0 + 5), 'glass', 1)
        c.put(g & eye, 'glow', 0)
        c.put(g & lit, 'glow', 1)
        u = (c.X - x0) + (c.Y - y0) * .8                         # 斜着的一道反光，硬边
        c.put(g & (u > -13) & (u < -8), 'glass', 3 if k < 0 else 2)
        c.put(g & (u > -6) & (u < -4.4), 'glass', 3 if k < 0 else 2)


def skin(c, m, lit, p):
    c.put(m, 'skin', levels(lit, 1, 5))
    for x, y, z, r in SPOTS:
        d = np.sqrt((p[0] - x) ** 2 + (p[1] - y) ** 2 + (p[2] - z) ** 2)
        c.add(m & (d < r + 1), -1)
        if r > 4:
            c.add(m & (d < r - 2), 1)


def scar(c, m):
    c.line([(105, 104), (110, 110), (116, 114)], 'skin', 0, m)   # 左脸一道旧疤，缝过
    for x, y in ((106, 106), (110, 110), (114, 113)):
        c.line([(x - 1, y + 2), (x + 2, y - 2)], 'skin', 0, m, False)


def shadows(c, m, lit, sh, nk, dark=False):
    # 脖子比脸退后一层：紧挨下巴的一圈最暗，往下才透出一点光
    under = nk & (ndi.shift((m & ~nk).astype(int), (9, 3), order=0) > 0)
    c.l[nk] = np.where(under, 0, np.clip(levels(lit, 1, 4) - 1, 1, 2))[nk]
    # 帽檐投下来的影子是照着光算出来的，硬边
    k = m & ~nk & (sh | ((c.Y < 92) & (c.X > 100) if dark else False))
    s = k & (c.r == NAMES.index('skin')) & (c.l > 0)
    c.l[s] = np.maximum(1, c.l[s] - 2)
    on = c.r >= 0
    edge = on & ~(ndi.shift(on.astype(int), (-1, -1), order=0) > 0) & (c.X > 150) & (c.Y > 78) & (c.r == NAMES.index('skin'))
    c.put(edge, 'petal', 0)
    return k


def head(body, neck, expr='平时', shades=None, dx=9, dy=-12):
    """头和帽子的立体在 hero_head.py，这里上颜色、画五官，再整个放到身子上。"""
    mat, lit, sh, q, p, nk = skull3d(W, 170, HX, HY, 1., 1.5)
    c = Cv(W, 170)
    m = mat == hh.SKIN
    skin(c, m, lit, p)
    face(c, m, expr)
    scar(c, m)
    k = shadows(c, m, lit, sh, nk, FACES[expr].get('dark'))
    c.add(k & (c.r == NAMES.index('eye')) & (c.l < 3), -1)
    if shades:
        sunglasses(c, shades)
    hat(c, mat, lit, sh, q)
    # 放到身子上
    y0 = body.top + dy
    r, l = np.full_like(body.r, -1), np.zeros_like(body.l)
    r[y0:170 + y0, dx:] = c.r[:, :W - dx]
    l[y0:170 + y0, dx:] = c.l[:, :W - dx]
    on = (r >= 0) & ((body.Y < 108) | neck)                      # 脖子往下伸进领口，只从领口里看得见
    body.shade(on, 3, 5, 2)
    body.r[on], body.l[on] = r[on], l[on]
    return on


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
def knife(c, x, y, deg, coil=None):
    """刀。coil = 画刀把之前 / 之后各调一次的函数（缠在刀把上的触手：后半圈垫在刀把后面，前半圈压在前面）"""
    t = np.radians(deg)
    T = lambda u, v: (x + u * np.cos(t) - v * np.sin(t), y + u * np.sin(t) + v * np.cos(t))
    if coil:
        coil(T, False)
    c.put(c.poly([T(-3.6, -7), T(3.6, -7), T(4, -30), T(0, -41), T(-2.8, -32)], False), 'steel', 3, (1, 2))
    c.put(c.poly([T(.6, -7), T(3.6, -7), T(4, -30), T(0, -41)], False), 'steel', 1)
    c.line([T(-3, -8), T(-2.6, -31), T(0, -40)], 'steel', 4, None, False)
    c.put(c.poly([T(-7, -8), T(7, -8), T(7, -4.6), T(-7, -4.6)], False), 'brass', 3)
    c.line([T(-6, -5), T(7, -5)], 'brass', 1, None, False)
    c.put(c.poly([T(-2.4, -4), T(2.4, -4), T(2.4, 23), T(-2.4, 23)], False), 'line', 2)
    c.put(c.poly([T(-2.4, -4), T(-.8, -4), T(-.8, 23), T(-2.4, 23)], False), 'line', 3)
    c.put(c.poly([T(-3.2, 23), T(3.2, 23), T(2.4, 26.4), T(-2.4, 26.4)], False), 'brass', 2)      # 刀把尾上的铜头
    c.line([T(-3, 23.4), T(2, 23.4)], 'brass', 3, None, False)
    if coil:
        coil(T, True)


def flower(c, x, y, base=0.0, droop=-118.0):
    """一朵蔫了的花（作者 12-25：不要掉下来的那一瓣，「直接改成一朵蔫了的花，也就是说垂下来一点」）。
    (x, y) 是攥在手里的那一点；base = 手歪了几度，花梗从手里出来时跟着歪；droop = 梗尖最后朝哪（0 朝上，-90 朝左，±180 朝下）。
    梗越往上越软，所以弯都在上半截；花头挂在梗尖上，花瓣合拢着往下耷拉。说话立绘里 droop 来回变，就是花头在晃。"""
    w, c.warp = c.warp, None
    D = lambda t: np.array([np.sin(np.radians(t)), -np.cos(np.radians(t))])
    P, th = [np.array([x, y], float)], []
    for i in range(9):
        t = base + (droop - base) * (i / 8) ** 2.3
        th.append(t)
        P.append(P[-1] + D(t) * (5.4 if i < 6 else 3.4))
    S = [tuple(q) for q in P]
    c.line([(q[0] + 1, q[1]) for q in S], 'leaf', 1)
    c.line(S, 'leaf', 2)
    # 一片叶子，也耷拉着
    l0, ld = P[4], D(th[4] + (62 if droop < base else -62))
    l1, l2 = l0 + ld * 6 + (0, 2), l0 + ld * 10 + (0, 6)
    c.put(c.poly([tuple(l0), tuple(l1 + (0, -2.2)), tuple(l2), tuple(l1 + (0, 1.6))]), 'leaf', 2)
    c.line([tuple(l0), tuple(l1), tuple(l2)], 'leaf', 3)
    # 花头：花托，五片合拢的花瓣，靠外的两片在后面暗一档
    tip, t = P[-1], th[-1]
    g = np.array([0, 1.0])                                        # 花瓣没劲了，越靠外越往下坠
    for k, lv in ((-2, 1), (2, 2), (-1, 2), (1, 3), (0, 3)):
        d = D(t + k * 34)
        q = tip + d * (7.6 - abs(k) * .7) + g * abs(k) * 1.4
        c.put(c.ell(q[0], q[1], 6.4 - abs(k) * .5, 3.4 - abs(k) * .25, np.degrees(np.arctan2(d[1] + abs(k) * .25, d[0]))), 'petal', lv, (1, 1) if k == 0 else (0, 0))
        c.line([tuple(tip + d * 3), tuple(q + d * 3)], 'petal', max(lv - 1, 0), None, False)
    e = tip + D(t) * 3.2
    c.put(c.ell(e[0], e[1], 2.9, 2.6), 'brass', 3)
    c.put(c.ell(e[0] + .8, e[1] + .8, 1.7, 1.5), 'brass', 2)
    c.put(c.ell(tip[0], tip[1], 2.3, 2.0), 'leaf', 1)
    c.put(c.ell(tip[0] - .5, tip[1] - .5, 1.3, 1.1), 'leaf', 2)
    c.warp = w


def coat(c):
    """旧风衣：肩是斜的，腰里勒住，往下直直地垂。轮廓用折线，布薄，不鼓。"""
    m = c.poly([(110, 118), (95, 124), (88, 132), (90, 150), (93, 172), (89, 190), (81, 220), (72, 247), (82, 250), (93, 248), (103, 252), (116, 250),
                (125, 253), (135, 251), (145, 254), (158, 251), (170, 253), (183, 249), (197, 250), (190, 222), (181, 192), (177, 172),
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


def body(expr='平时', shades=None):
    c = Cv(top=TOP)
    knife_arm(c)
    ins = lining(c)
    for q in LEGS:
        leg(c, *q)
    torso(c, ins)
    left_sleeve(c)
    left_hand(c)
    right_sleeve(c)
    right_hand(c)
    collar_back(c)
    head(c, collar_hole(c), expr, shades)
    collar_front(c)
    return c


def knife_arm(c):
    """背后藏刀的那条。尖儿不是捏着刀，是一圈圈缠在刀把上（作者 12-24：「让触手缠绕住刀把」）"""
    R, PITCH, V0, TURNS = 4.0, 8.4, 21.8, 2.75

    def at(T, q):                                                # 螺旋上的一点：q = 转了几圈
        return (*T(R * np.sin(q * 2 * np.pi), V0 - q * PITCH), 3.5 - q * .42)

    def coil(T, front):
        k = -.25
        while k < TURNS:                                          # 每半圈一段：-¼ 到 ¼ 圈在前面，¼ 到 ¾ 圈在后面
            a, b, f = k, min(k + .5, TURNS), int(round(k * 2 + .5)) % 2 == 0
            if f == front:
                P = [at(T, a + (b - a) * j / 4) for j in range(5)]
                if front:
                    c.tube(P, hi=5, lo=1, cast=(1, 2))
                else:
                    c.tube(P, hi=2, cast=(0, 0))
            k += .5
        if front:                                                 # 尖儿从最上面一圈探出来，往外翘
            x0, y0, r0 = at(T, TURNS)
            c.tube([(x0, y0, r0), T(-R - 2.6, V0 - TURNS * PITCH - 2.4) + (1.9,), T(-R - 5.4, V0 - TURNS * PITCH + .6) + (1.3,)], hi=5, lo=1, cast=(1, 1))

    x0, y0 = 251, 104
    t = np.radians(8)
    T = lambda u, v: (x0 + u * np.cos(t) - v * np.sin(t), y0 + u * np.sin(t) + v * np.cos(t))
    e = at(T, -.25)
    c.tube([(172, 218, 11), (214, 222, 10), (243, 202, 8.6), (253, 174, 7.2), (247, 148, 5.8), (e[0] - .6, e[1] + 7, 4.8), e], hi=4, cups=1, cupstart=.35)
    knife(c, x0, y0, 8, coil)


def lining(c):
    ins = c.poly([(86, 226), (118, 190), (150, 190), (184, 226), (188, 249), (134, 251), (80, 249)], False)
    return c.put(ins, 'coat', 0)                      # 下摆里头照不到光的那一圈


def torso(c, ins):
    """没有胳膊和领子的大衣"""
    m = coat(c)
    # 下摆：一道线脚，边上磨毛了几处
    for x in range(72, 200):
        k = (c.X == x) & m & (c.r == NAMES.index('coat')) & (c.Y > 200)
        ys = np.where(k)[0]
        if len(ys):
            if x % 6 < 4:
                c.add(k & (c.Y == ys.max() - c.top - 5), -1)
            if x % 23 in (3, 4, 11):
                c.r[ys.max(), x] = -1 if c.r[min(ys.max() + 1, H - 1), x] < 0 else c.r[ys.max(), x]
    # 门襟和扣子
    c.line([(131, 130), (132, 152), (131, 178)], 'coat', 0, m)
    c.line([(132, 186), (133, 220), (135, 252)], 'coat', 0, m)   # 下摆是合上的（作者 12-24：底下露出来的那块不需要），只留一道门襟
    c.line([(131, 186), (132, 220), (134, 252)], 'coat', 4, m & (c.Y > 196))
    for x, y in ((112, 163), (118, 196), (146, 197)):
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


# 袖子里是触手，不是胳膊（作者 12-24：「手臂应该更符合触手而不是手臂」）：一条顺着弯的软管，没有手肘。点 = (x, y, 半径)，最后一点是袖口。
L_ARM = [(96, 127, 11.5), (85, 146, 11.5), (76, 166, 11.2), (71, 185, 10.6), (72, 203, 10)]
R_ARM = [(176, 128, 11.5), (187, 149, 11.5), (197, 170, 11.5), (209, 182, 11.2), (221, 177, 10.6), (224, 162, 10)]


def sleeve(c, path, lo=1, hi=5):
    P = spline(c.at(path), False, 10)
    w, c.warp = c.warp, None                                     # 中线先变好，轮廓跟着中线走，怎么摆都是一条顺的管子
    t = np.gradient(P[:, :2], axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None] + 1e-6
    nr = np.stack([-t[:, 1], t[:, 0]], 1)
    m = np.zeros((c.h, c.w), bool)
    for x, y, r in P:
        m |= np.hypot(c.X - x, c.Y - y) <= r
    (ex, ey, er), (tx, ty) = P[-1], t[-1]
    along = (c.X - ex) * tx + (c.Y - ey) * ty
    end = np.hypot(c.X - ex, c.Y - ey) <= er * 2.2               # 只在袖口附近算数：袖子弯回来时，肩膀那头也会落在袖口平面的「外面」，不能一起截掉
    m &= ~(end & (along > 0))                                    # 袖口齐齐地截平
    # 褶：一圈一圈横着的，弯的里侧挤得密、鼓得高
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, :2], axis=0), axis=1))]
    turn = np.gradient(np.unwrap(np.arctan2(t[:, 1], t[:, 0])), L + np.arange(len(L)) * 1e-6)
    folds, q = [], 13.0
    while q < L[-1] - 12:
        i = int(np.searchsorted(L, q))
        (x, y, r), k = P[i], turn[i]
        sd = np.sign(k) if abs(k) > .004 else (1 if len(folds) % 2 else -1)
        a, b = P[i, :2] + nr[i] * sd * r * .95, P[i, :2] - nr[i] * sd * r * .2 + t[i] * 2.5
        folds.append(([tuple(a), tuple((a + b) / 2 - t[i]), tuple(b)], 4.4, 2.4 + min(abs(k) * 60, 2.2)))
        q += 12 - min(abs(k) * 110, 5.5)
    c.cloth(m, [tuple(v) for v in P[::4]], folds, lo=lo, hi=hi, cast=(3, 4))
    band = m & end & (along > -9) & (along <= -4)                      # 袖口一条平的襻带
    side = (c.X - ex) * nr[-1][0] + (c.Y - ey) * nr[-1][1]
    c.put(band, 'coat', np.where(side * (1 if nr[-1][0] < 0 else -1) > 0, min(hi, 4), 3), (0, 1))
    c.put(m & end & (along > -1.2), 'coat', 1)
    bx, by = np.array([ex, ey]) - t[-1] * 6.5 + nr[-1] * er * .5 * (1 if nr[-1][0] > 0 else -1)
    c.put((np.hypot(c.X - bx, c.Y - by) <= 1.2) & m, 'brass', 3)
    c.warp = w
    return m


def left_sleeve(c):
    sleeve(c, L_ARM)


def left_hand(c):
    glove(c, [(65, 215), (77, 215), (82, 224), (81, 237), (71, 241), (60, 237), (60, 224)],
          [[(64, 234, 4.4), (61.5, 241, 4.4), (62, 246, 4.4)], [(71, 236, 4.6), (70.5, 244, 4.6), (71, 249.5, 4.5)], [(78, 234, 4.4), (79.5, 241, 4.4), (80, 246, 4.3)],
           [(77, 222, 4.4), (84, 227, 4.3), (87, 234, 4.1)]],
          [[(66.4, 238), (66, 250)], [(75.4, 238), (75.6, 250)], [(81, 230), (83, 239)]], ([(72, 200), (71, 218)], [(64, 214), (71, 216), (78, 215)]))


def right_sleeve(c, hi=4):
    sleeve(c, R_ARM, hi=hi)


FLOWER = (214, 126)                                  # 花攥在手里的哪一点


def right_hand(c, bloom=True):
    """递花的手：三根指头一圈圈握住花梗，拇指搭在上头。bloom=False 不画花（说话立绘里花是单独一层，会晃）"""
    if bloom:
        flower(c, *FLOWER)
    glove(c, [(216, 118), (229, 118), (234, 128), (232, 140), (226, 146), (216, 145), (211, 134)],
          [[(226, 123, 4.4), (218, 122, 4.4), (212, 123, 4)], [(226, 131, 4.5), (217, 130.5, 4.5), (210, 131, 4.1)], [(226, 139, 4.3), (218, 138.5, 4.3), (212, 139, 3.9)],
           [(230, 125, 4.4), (227, 116, 4.2), (221, 110, 3.7)]],
          [[(207, 127), (214, 126.6), (221, 127)], [(207, 135), (214, 134.8), (220, 135)], [(216, 118), (221, 117), (226, 122), (227, 127)]],
          ([(223, 162), (222, 143)], [(215, 147), (222, 148.4), (229, 148)]))


def collar_back(c):
    """领子：后面一圈贴着后颈，脖子插在里头，前面两片再包过来"""
    c.put(c.poly([(99, 124), (97, 106), (103, 102), (133, 106), (163, 101), (169, 105), (168, 124), (150, 138), (133, 146), (114, 138)], False), 'coat', 0)
    c.line([(97, 106), (103, 102), (133, 106), (163, 101), (169, 105)], 'coat', 2, None, False)


def collar_hole(c):
    return c.poly([(101, 100), (166, 100), (165, 112), (152, 128), (133, 151), (114, 130), (102, 114)], False)


def collar_front(c):
    # 前襟的驳头，再压上两片尖领子：都是平的一片布，只有翻折线和边
    c.put(c.poly([(114, 132), (124, 142), (133, 151), (133, 173), (124, 161), (112, 156), (116, 149), (108, 144)], False), 'coat', 3, (1, 2))
    c.line([(108, 144), (116, 149), (112, 156), (124, 161), (133, 173)], 'coat', 1, None, False)
    c.put(c.poly([(152, 130), (142, 141), (133, 151), (133, 173), (146, 161), (156, 155), (151, 149), (158, 143)], False), 'coat', 2, (1, 2))
    c.line([(133, 151), (133, 173)], 'coat', 0, None, False)
    c.line([(114, 132), (124, 142), (133, 151)], 'coat', 5, None, False)
    c.line([(152, 130), (142, 141), (133, 151)], 'coat', 3, None, False)
    L = c.poly([(97, 106), (101, 108), (105, 119), (114, 130), (123, 140), (113, 142), (103, 152), (95, 138), (92, 122)], False)
    c.put(L, 'coat', 4, (2, 3))
    c.put(c.poly([(105, 119), (114, 130), (123, 140), (113, 142), (103, 152), (104, 134)], False) & L, 'coat', 3)
    c.line([(97, 106), (101, 108), (105, 119), (114, 130), (123, 140)], 'coat', 5, None, False)
    c.line([(94, 124), (97, 137), (103, 148), (112, 139)], 'coat', 2, L, False)
    R = c.poly([(169, 105), (166, 108), (162, 119), (153, 129), (144, 139), (153, 141), (163, 150), (171, 137), (174, 121)], False)
    c.put(R, 'coat', 2, (2, 3))
    c.put(c.poly([(162, 119), (153, 129), (144, 139), (153, 141), (163, 150), (163, 134)], False) & R, 'coat', 3)
    c.line([(169, 105), (166, 108), (162, 119), (153, 129), (144, 139)], 'coat', 4, None, False)
    c.line([(172, 122), (169, 136), (163, 146), (154, 139)], 'coat', 1, R, False)
    paper(c)


# ================================================================ 游戏里的小人（480×270 那一档，朝右）
SW, SH, FOOT = 80, 72, (38, 66)


def small(kind, i, n, shades=False):
    """只有帽子、头、大衣和手；露在外面的六条触手由 scripts/hero_legs.gd 现算现画，垫在这张图后面。"""
    c = Cv(SW, SH)
    sway = np.sin(i / n * 2 * np.pi) if kind == 'walk' else 0
    y = [0, 0, 1, 1, 1, 0][i % 6] if kind == 'idle' else 0
    lean = 1 if kind == 'walk' else 0
    # 袖子里是触手：手甩得比袖子中段晚半拍，所以整条是一道弯，不是直棍子；站着的时候也轻轻左右荡
    late = np.sin(i / n * 2 * np.pi - .9) if kind == 'walk' else [0, .17, .17, 0, -.17, -.17][i % 6] if kind == 'idle' else 0
    # 远处那只手
    ax = 50 + lean - late * 5.5
    c.tube([(45, 31 + y, 2.4), (47.6 + lean - sway * 2.6, 37.6 + y, 2.4), (ax, 43 + y, 2.2)], 'coat', 0, 2)
    c.put(c.ell(ax, 47 + y, 2.5, 2.5), 'glove', 2)
    c.put(c.ell(ax - .5, 46.4 + y, 1.6, 1.6), 'glove', 3)
    c.put((np.abs(c.X - round(ax)) <= 1) & (c.Y == 44 + y), 'skin', 2)
    # 大衣
    k = -sway * 1.2
    m = c.poly([(35, 28 + y), (31, 31 + y), (31.4, 39 + y), (30, 44 + y), (26.6 + k, 52), (33 + k, 52.6), (39, 53.2), (46 + k, 52.8), (51.6 + k, 52), (48.4, 44 + y), (47, 39 + y),
                (48, 31 + y), (44, 28 + y)], False)
    c.put(m, 'coat', np.where(c.X < 31, 4, np.where(c.X < 40, 3, np.where(c.X < 46, 2, 1))), (0, 2), 2)
    for P, d in (([(33, 42 + y), (32, 47 + y), (30 + k, 54)], -1), ([(37, 42 + y), (36.4, 47 + y), (35 + k, 54)], 1), ([(46, 42 + y), (47, 47 + y), (48 + k, 54)], -1)):
        c.fold(P, 2, d, m)
    c.line([(43, 42 + y), (43 + k * .6, 53)], 'coat', 0, m, False)
    b = m & (c.Y >= 39 + y) & (c.Y <= 41 + y)
    c.put(b, 'coat', 1)
    c.put(m & (c.Y == 39 + y) & (c.X < 41), 'coat', 4)
    c.put((np.abs(c.X - 43) <= 1) & (np.abs(c.Y - 40 - y) <= 1), 'brass', 3)
    c.put((c.X == 43) & (c.Y == 40 + y), 'coat', 0)
    c.put((c.X == 41) & (c.Y == 36 + y) | (c.X == 45) & (c.Y == 36 + y), 'brass', 3)
    # 近处的胳膊
    ax = 31 + late * 6.5
    c.tube([(33.4, 31 + y, 2.5), (30.8 + sway * 2.6, 37.6 + y, 2.6), (ax, 43.4 + y, 2.4)], 'coat', 2, 5, cast=(1, 1))
    c.put(c.ell(ax, 48 + y, 2.9, 2.9), 'glove', 3, (1, 1))
    c.put(c.ell(ax - .6, 47.4 + y, 2, 2), 'glove', 4)
    c.put(c.ell(ax + 2.6, 47 + y, 1.1, 1.7), 'glove', 3)
    c.put((np.abs(c.X - round(ax)) <= 1) & (c.Y >= 44 + y) & (c.Y <= 45 + y), 'skin', 4)      # 袖口和手套之间露着触手
    c.put((np.abs(c.X - round(ax)) <= 1) & (c.Y == 44 + y), 'skin', 2)
    c.put(c.poly([(32, 27 + y), (48, 27 + y), (48, 33 + y), (41, 35 + y), (32, 33 + y)], False), 'coat', 0)
    # 头和帽子：同一个立体，缩小了照
    h, d = (1 if kind == 'idle' and i in (3, 4) else 0), lean
    mat, lit, sh, q, p, nk = skull3d(SW, SH, 37 + d, 15 + h, .24, 3.4)
    m = (mat == hh.SKIN) & (c.Y < 35 + y) & ((c.Y < 31 + y) | (c.X > 32))
    lv = levels(lit, 1, 5, 3)
    c.put(m, 'skin', np.where(nk, 1, np.where(sh, np.maximum(1, lv - 2), lv)))
    for x, w in ((27, 20), (29, 25)):
        c.add(c.ell(x + d, w + h, 1, 1) & m, -1)
    pal = {'d': ('skin', 0), 'w': ('eye', 2), 'k': ('ink', 0), 'i': ('iris', 2), 'o': ('iris', 3)}
    R = {'a': ['dd...', 'wkdd.', 'wiiod', '.dd..'], 'b': ['..dd', 'ddkw', 'iiow', '.dd.']}
    if kind == 'blink':
        R = {'a': ['.....', '.....', 'ddddd', '.....'], 'b': ['....', '....', 'dddd', '....']}
    for k, x0 in (('a', 34), ('b', 43)):
        for jj, row in enumerate(R[k]):
            for u, ch in enumerate(row):
                if ch != '.':
                    c.put((c.X == x0 + d + u) & (c.Y == 19 + h + jj), *pal[ch])
    for x, w in ((37, 26), (38, 27), (39, 27), (40, 27), (41, 27), (42, 26), (43, 25)):
        c.put((c.X == x + d) & (c.Y == w + h), 'skin', 0)
    c.put((c.X == 42 + d) & (c.Y == 27 + h), 'eye', 3)
    if shades:
        for x0, w in ((34, 5), (42, 5)):
            c.put((c.X >= x0 + d) & (c.X < x0 + w + d) & (c.Y >= 19 + h) & (c.Y <= 22 + h) & ~((c.Y == 22 + h) & ((c.X == x0 + d) | (c.X == x0 + w - 1 + d))), 'glass', 0)
            c.put((c.X == x0 + 1 + d) & (c.Y == 20 + h) | (c.X == x0 + 2 + d) & (c.Y == 19 + h), 'glass', 4 if x0 < 40 else 3)
        c.put((c.X >= 28 + d) & (c.X <= 42 + d) & (c.Y == 19 + h) & ((c.X < 34 + d) | (c.X > 38 + d)), 'glass', 1)
    k = mat == hh.FELT
    c.put(k, 'hat', levels(lit, 1, 4, 3))
    c.put(mat == hh.BAND, 'band', levels(lit, 0, 2, 3))
    k = mat == hh.BRIM
    c.put(k, 'hat', 2)
    c.put(k & (c.X < 36 + d), 'hat', 3)
    c.put(k & ~(ndi.shift(k.astype(int), (-1, 0), order=0) > 0), 'hat', 1)
    c.line([(51 + d, 12 + h), (52 + d, 16 + h)], 'glove', 1, None, False)
    c.put((c.X >= 51 + d) & (c.X <= 53 + d) & (c.Y >= 17 + h) & (c.Y <= 20 + h), 'glove', 3)
    c.put((c.X == 52 + d) & (c.Y == 19 + h), 'heart', 1)
    # 领子（作者 12-25：「静止不动的时候……衣领还是缺少细节」）：一圈立起来的旧风衣领。每边三块：
    # 贴着脖子竖起来的领座（露的是领里，暗）、翻下来的上领、底下的驳头；上领和驳头之间一道缺口，翻折的边磨得发亮。
    sk = c.r == NAMES.index('skin')
    for sx in (-1, 1):                                            # -1 左边（迎光），1 右边（背光，整体暗一两档）
        X = lambda v: 40.5 + sx * v                               # v = 离领口正中多远
        lit = sx < 0
        stand = c.poly([(X(10.2), 25.6 + y), (X(7.8), 25.6 + y), (X(6), 28.6 + y), (X(9.4), 30.4 + y)], False)
        c.put(stand, 'coat', 2)
        up = c.poly([(X(10.4), 26.8 + y), (X(7.8), 27 + y), (X(4.2), 31.2 + y), (X(7.2), 33.6 + y), (X(10.8), 30.6 + y)], False)
        c.put(up, 'coat', 4 if lit else 3, (1, 1))
        lap = c.poly([(X(7.8), 33.4 + y), (X(4), 31.6 + y), (X(-.4), 35.4 + y), (X(3.8), 38.6 + y), (X(7.8), 35.8 + y)], False)
        c.put(lap, 'coat', 4 if lit else 2, (1, 1))
        c.line([(X(8.2), 27 + y), (X(4.6), 31 + y)], 'coat', 5 if lit else 4, None, False)             # 翻折的边，磨亮了
        c.line([(X(3.4), 32.4 + y), (X(.2), 35.2 + y)], 'coat', 5 if lit else 3, None, False)
        c.line([(X(8), 33.6 + y), (X(4.6), 31.8 + y)], 'coat', 2 if lit else 0, None, False)           # 上领和驳头之间的缺口
        c.put((c.X == round(X(9.6))) & (c.Y == 26 + y), 'coat', 4 if lit else 3)                       # 领座顶上的一点亮
        c.put((c.X == round(X(5.6))) & (c.Y == 36 + y), 'coat', 3 if lit else 1)                       # 驳头上一针线脚
        c.add(sk & (ndi.shift(up | lap | stand, (1, -sx), order=0) > 0) & ~(up | lap | stand), -1)     # 领子压在脖子上的影子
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
    d.rectangle([0, 927, 836, 1080], fill=(170, 124, 112))
    S.alpha_composite(up(Image.open(out / 'hero_full_shadow.png'), 3), (4, 60))
    S.alpha_composite(up(full, 3), (4, 60))
    d.text((36, 30), '云', font=f(48), fill=(74, 34, 52))
    d.text((100, 48), '星际通缉犯、杀手、缺爱', font=f(24), fill=(122, 60, 62))
    for i, k in enumerate(FACES):
        x, y = 852 + i % 3 * 212, 30 + i // 3 * 262
        d.rectangle([x, y, x + 203, y + 213], fill=(158, 132, 134))
        S.alpha_composite(up(faces.crop((160 * i + 22, 45, 160 * i + 124, 152)), 2), (x, y))
        d.text((x + 102, y + 236), k, font=f(24), fill=(74, 34, 52), anchor='mm')
    for j, (t, y0) in enumerate(((104, 72), (166, 92))):
        S.paste(up(shots[t].crop((142, y0, 298, y0 + 116)), 2), (852 + j * 316, 556))
    S.alpha_composite(up(full.crop((128, 138, 204, 189)), 4), (852, 806))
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
