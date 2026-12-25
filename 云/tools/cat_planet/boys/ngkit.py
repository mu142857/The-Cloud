# 抄自暖管道线程（分支 claude/project-thread-3ifxgz 的 tools/cat_planet/ng/kit.py）。
"""猫窝街道（猫娘宝宝星球）分层图的小画图库。纯 numpy + PIL + scipy，云端能跑，不依赖 oscarkit。

和 tools/cat_planet/catkit.py 的区别：画布大小不写死；每个像素记「材质 + 明暗档」，最后一次性上色，
所以影子可以后压（档数减几档），不会把颜色压脏。上色的办法照 tools/sand_town/渲染器.py 的 color()：
一档 = OKLCh 亮度 .042，亮处往暖黄靠、暗处往紫褐靠。这样和砂岩星球是同一种明暗手感。

规矩（docs/codex_新星球简报.md 第 3 节）：硬边、不描边、不用纯黑纯白、光从左上来、正侧面不许透视。
"""
import math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

LX, LY = -0.62, -0.78                      # 光从左上来
STEP = .042


def oklch(L, C, h):
    a, b = C * math.cos(math.radians(h)), C * math.sin(math.radians(h))
    l_ = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m_ = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s_ = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    rgb = (4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_,
           -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_,
           -0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076147010 * s_)
    out = []
    for c in rgb:
        c = min(1., max(0., c))
        c = 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
        out.append(int(round(min(1., max(0., c)) * 255)))
    return tuple(out)


# ---------------------------------------------------------------- 材质
MATS = []
KLO, KHI = -9, 7


class Mat:
    """L C h：中间档的颜色。emis=自己发光，不吃影子。warm/cool：亮处、暗处往哪个色相靠。"""

    def __init__(s, L, C, h, emis=False, lo=-7, hi=5, warm=(.075, 78), cool=(.052, 320)):
        s.L, s.C, s.h, s.emis, s.lo, s.hi, s.warm, s.cool = L, C, h, emis, lo, hi, warm, cool
        s.id = len(MATS); MATS.append(s); s._lut = None

    def new(s, **k):
        d = dict(L=s.L, C=s.C, h=s.h, emis=s.emis, lo=s.lo, hi=s.hi, warm=s.warm, cool=s.cool); d.update(k)
        return Mat(**d)

    def col(s, k):
        k = int(min(s.hi, max(s.lo, k)))
        pol = lambda C, h: (C * math.cos(math.radians(h)), C * math.sin(math.radians(h)))
        mix = lambda p, r, t: (p[0] * (1 - t) + r[0] * t, p[1] * (1 - t) + r[1] * t)
        Lz = s.L + k * STEP * (1. if k < 0 else .82); p = pol(s.C, s.h)
        p = mix(p, pol(*s.cool), min(.55, -k * .105)) if k < 0 else mix(p, pol(*s.warm), min(.34, k * .10))
        return oklch(min(.955, max(.20, Lz)), math.hypot(*p), math.degrees(math.atan2(p[1], p[0])) % 360)

    def lut(s):
        if s._lut is None:
            s._lut = np.array([s.col(k) for k in range(KLO, KHI + 1)], np.uint8)
        return s._lut


# ---------------------------------------------------------------- 噪声
def cellrand(i, j, seed):
    T = np.random.default_rng(seed).uniform(0, 1, (61, 61))
    return T[np.asarray(j).astype(int) % 61, np.asarray(i).astype(int) % 61]


def wave(u, cell, seed):
    T = np.random.default_rng(seed).uniform(-1, 1, 64); a = np.asarray(u, float) / cell
    i = np.floor(a).astype(int); f = a - i; f = f * f * (3 - 2 * f)
    return T[i % 64] * (1 - f) + T[(i + 1) % 64] * f


def bnoise(u, v, cu, cv, seed):
    """圆团的噪声，-1..1。"""
    T = np.random.default_rng(seed).uniform(-1, 1, (64, 64))
    a, b = np.asarray(u, float) / cu, np.asarray(v, float) / cv
    i, j = np.floor(a).astype(int), np.floor(b).astype(int); x, y = a - i, b - j
    x, y = x * x * (3 - 2 * x), y * y * (3 - 2 * y)
    q = lambda di, dj: T[(j + dj) % 64, (i + di) % 64]
    return (q(0, 0) * (1 - x) + q(1, 0) * x) * (1 - y) + (q(0, 1) * (1 - x) + q(1, 1) * x) * y


def spots(u, v, cu, cv, seed, th):
    return bnoise(u, v, cu, cv, seed) + .25 * bnoise(u + 9, v + 5, cu * .37, cv * .37, seed + 1) > th


def spline(P, closed=True, n=12):
    P = np.array(P, float); m, out = len(P), []
    for i in range(m if closed else m - 1):
        g = (lambda k: P[k % m]) if closed else (lambda k: P[min(max(k, 0), m - 1)])
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        for t in np.arange(n) / n:
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed:
        out.append(P[-1])
    return np.array(out)


# ---------------------------------------------------------------- 一层
class Lay:
    def __init__(s, W, H):
        s.W, s.H = W, H
        s.mid = np.full((H, W), -1, np.int16); s.lev = np.zeros((H, W), np.float32)
        s.YY, s.XX = np.mgrid[0:H, 0:W].astype(np.float32)
        s.post = []                                    # 上完色以后再叠的光：(mask, rgb, t)

    # ---- 掩码
    def _new(s):
        im = Image.new('L', (s.W, s.H), 0); return im, ImageDraw.Draw(im)

    def poly(s, pts):
        im, d = s._new(); d.polygon([(float(x), float(y)) for x, y in pts], fill=255); return np.array(im) > 0

    def ell(s, x0, y0, x1, y1):
        im, d = s._new(); d.ellipse((x0, y0, x1, y1), fill=255); return np.array(im) > 0

    def rect(s, x0, y0, x1, y1):
        m = np.zeros((s.H, s.W), bool)
        m[max(0, int(round(y0))):max(0, int(round(y1)) + 1), max(0, int(round(x0))):max(0, int(round(x1)) + 1)] = True
        return m

    def rrect(s, x0, y0, x1, y1, r):
        im, d = s._new(); d.rounded_rectangle((x0, y0, x1, y1), r, fill=255); return np.array(im) > 0

    def line(s, pts, w=1):
        im, d = s._new(); d.line([(float(x), float(y)) for x, y in pts], fill=255, width=w); return np.array(im) > 0

    def blob(s, P, n=12):
        return s.poly(spline(P, True, n))

    def curve(s, P, w=1, n=12):
        return s.line(spline(P, False, n), w)

    def pts(s, P):
        m = np.zeros((s.H, s.W), bool)
        for x, y in P:
            x, y = int(round(x)), int(round(y))
            if 0 <= x < s.W and 0 <= y < s.H: m[y, x] = True
        return m

    # ---- 画
    def put(s, mask, mat, k=0.):
        s.mid[mask] = mat.id
        s.lev[mask] = np.broadcast_to(np.asarray(k, np.float32), (s.H, s.W))[mask]

    def add(s, mask, dk):
        """改明暗档，不换材质。发光的不动。"""
        em = np.array([m.emis for m in MATS] + [False])
        ok = mask & (s.mid >= 0) & ~em[s.mid]
        s.lev[ok] += np.broadcast_to(np.asarray(dk, np.float32), (s.H, s.W))[ok]

    def cast(s, mask, dx, dy, n=2., on=None, grow=0):
        """mask 往 (dx,dy) 挪过去，落在别的东西上的那块压暗 n 档。on 限定落在哪。"""
        sh = np.zeros_like(mask)
        ys, xs = np.nonzero(mask); ys2, xs2 = ys + dy, xs + dx
        ok = (ys2 >= 0) & (ys2 < s.H) & (xs2 >= 0) & (xs2 < s.W); sh[ys2[ok], xs2[ok]] = True
        if grow: sh = ndi.binary_dilation(sh, iterations=grow)
        sh &= ~mask
        if on is not None: sh &= on
        s.add(sh, -n); return sh

    def clear(s, mask):
        s.mid[mask] = -1

    def glow(s, cx, cy, rs, rgb, ts, clip=None, sy=1.):
        """一圈圈硬边的光晕：rs 从外到里的半径，ts 对应的浓度。上完色以后叠。"""
        for r, t in zip(rs, ts):
            m = (s.XX - cx) ** 2 + ((s.YY - cy) / sy) ** 2 <= r * r
            if clip is not None: m = m & clip
            s.post.append((m, rgb, t))

    def tint(s, mask, rgb, t):
        s.post.append((mask, rgb, t))

    def render(s, fog=None):
        """fog=(rgb, t)：空气透视，整层朝这个颜色靠。"""
        out = np.zeros((s.H, s.W, 4), np.uint8)
        k = np.clip(np.rint(s.lev), KLO, KHI).astype(int) - KLO
        for m in MATS:
            z = s.mid == m.id
            if z.any():
                kk = np.clip(k[z], m.lo - KLO, m.hi - KLO)
                out[z, :3] = m.lut()[kk]; out[z, 3] = 255
        a = out[..., 3] > 0
        for mask, rgb, t in s.post:
            z = mask & a
            out[z, :3] = np.clip(out[z, :3].astype(float) * (1 - t) + np.array(rgb, float) * t, 0, 255).round().astype(np.uint8)
        if fog:
            out[a, :3] = (out[a, :3].astype(float) * (1 - fog[1]) + np.array(fog[0], float) * fog[1]).round().astype(np.uint8)
        return out


# ---------------------------------------------------------------- 形体的明暗
def dist(mask):
    return ndi.distance_transform_edt(mask)


def relief(mask, depth=8., blur=1.1):
    """把一块形状当成鼓起来的垫子：边缘圆、中间平。返回 -1..1，正 = 朝光。"""
    d = ndi.distance_transform_edt(mask)
    t = np.clip(d / depth, 0, 1)
    h = ndi.gaussian_filter(np.sqrt(t * (2 - t)) * depth, blur)
    gy, gx = np.gradient(h)
    return np.where(mask, -(gx * LX + gy * LY), 0.)


def edge(mask, dx, dy):
    """mask 里朝 (dx,dy) 方向紧挨着外面的那一圈。"""
    sh = np.roll(np.roll(mask, dy, 0), dx, 1)
    return mask & ~sh


def grow(mask, n=1):
    return ndi.binary_dilation(mask, iterations=n)


def shrink(mask, n=1):
    return ndi.binary_erosion(mask, iterations=n)


def dashes(P, on=2, off=2, phase=0):
    """沿折线每隔几格取点：缝线。P 是 spline 出来的点列。返回整数点。"""
    out, acc, last = [], phase, None
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) * 2))
        for t in np.arange(n) / n:
            p = (int(round(x0 + (x1 - x0) * t)), int(round(y0 + (y1 - y0) * t)))
            if p != last:
                last = p; acc += 1
                if acc % (on + off) < on: out.append(p)
    return out


def save(arr, path, scale=1):
    im = Image.fromarray(arr)
    if scale > 1: im = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
    im.save(path); return im
