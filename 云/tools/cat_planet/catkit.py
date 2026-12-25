"""猫娘宝宝星球概念图的小画图库（纯 numpy + PIL + scipy，不依赖 oscarkit）。

规矩照 docs/codex_新星球简报.md 第 3 节：原生 480×270、硬边、不描边、不用纯黑纯白、
光从左上来，颜色都从 OKLCh 色阶里取，亮处偏暖、暗处偏冷紫。
"""
import math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

W, H = 480, 270
LX, LY = -0.62, -0.78                      # 光从左上来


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


def ramp(*lch):
    return np.array([oklch(*c) for c in lch], np.uint8)


def fade(R, to, t):
    """空气透视：整条色阶朝 to 这个颜色靠过去 t。"""
    return (R.astype(float) * (1 - t) + np.array(to, float) * t).round().astype(np.uint8)


# ---------------------------------------------------------------- 掩码
def _new():
    im = Image.new('L', (W, H), 0)
    return im, ImageDraw.Draw(im)


def poly(pts):
    im, d = _new(); d.polygon([(float(x), float(y)) for x, y in pts], fill=255); return np.array(im) > 0


def ell(x0, y0, x1, y1):
    im, d = _new(); d.ellipse((x0, y0, x1, y1), fill=255); return np.array(im) > 0


def rect(x0, y0, x1, y1):
    m = np.zeros((H, W), bool); m[max(0, int(y0)):max(0, int(y1) + 1), max(0, int(x0)):max(0, int(x1) + 1)] = True; return m


def rrect(x0, y0, x1, y1, r):
    im, d = _new(); d.rounded_rectangle((x0, y0, x1, y1), r, fill=255); return np.array(im) > 0


def line(pts, w=1):
    im, d = _new(); d.line([(float(x), float(y)) for x, y in pts], fill=255, width=w); return np.array(im) > 0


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


def blob(P):
    return poly(spline(P))


def curve(P, w=1, n=12):
    return line(spline(P, False, n), w)


YY, XX = np.mgrid[0:H, 0:W].astype(float)


# ---------------------------------------------------------------- 噪声
def noise(cell, seed, cy=None):
    cy = cy or cell
    r = np.random.default_rng(seed)
    gw, gh = int(W / cell) + 3, int(H / cy) + 3
    T = r.uniform(-1, 1, (gh, gw))
    a, b = XX / cell, YY / cy
    i, j = a.astype(int), b.astype(int); x, y = a - i, b - j
    x, y = x * x * (3 - 2 * x), y * y * (3 - 2 * y)
    return (T[j, i] * (1 - x) + T[j, i + 1] * x) * (1 - y) + (T[j + 1, i] * (1 - x) + T[j + 1, i + 1] * x) * y


def patches(cell, seed, cy=None):
    """色块派的墙面：两层噪声叠起来，量化以后是一团一团的。"""
    return noise(cell, seed, cy) + .45 * noise(cell * .45, seed + 7, (cy or cell) * .45)


# ---------------------------------------------------------------- 明暗
def relief(mask, depth=8., flat=0.):
    """把一块形状当成鼓起来的垫子打光：边缘圆、中间平。返回 -1..1，正 = 朝光。"""
    d = ndi.distance_transform_edt(mask)
    t = np.clip(d / depth, 0, 1)
    h = ndi.gaussian_filter(np.sqrt(t * (2 - t)) * depth, 1.1)
    gy, gx = np.gradient(h)
    l = -(gx * LX + gy * LY)
    return np.where(mask, l * (1 - flat), 0.)


def edge(mask, dx, dy):
    """mask 里朝 (dx,dy) 方向紧挨着外面的那一圈。"""
    sh = np.roll(np.roll(mask, dy, 0), dx, 1)
    return mask & ~sh


def grow(mask, n=1):
    return ndi.binary_dilation(mask, iterations=n)


def shrink(mask, n=1):
    return ndi.binary_erosion(mask, iterations=n)


class Cv:
    def __init__(s):
        s.a = np.zeros((H, W, 3), np.uint8)

    def put(s, mask, R, lvl):
        idx = np.clip(np.rint(np.broadcast_to(lvl, (H, W))), 0, len(R) - 1).astype(int)
        s.a[mask] = R[idx[mask]]

    def flat(s, mask, rgb):
        s.a[mask] = rgb

    def shade(s, mask, k=.74, tint=(.93, .88, 1.04)):
        """影子：压暗并偏冷紫。硬边。"""
        v = s.a[mask].astype(float) * k * np.array(tint)
        s.a[mask] = np.clip(v, 0, 255).round().astype(np.uint8)

    def lit(s, mask, rgb, t):
        v = s.a[mask].astype(float) * (1 - t) + np.array(rgb, float) * t
        s.a[mask] = np.clip(v, 0, 255).round().astype(np.uint8)

    def glow(s, cx, cy, rs, rgb, ts, clip=None):
        """一圈圈硬边的光晕：rs 从外到里的半径，ts 对应的浓度。"""
        for r, t in zip(rs, ts):
            m = (XX - cx) ** 2 + (YY - cy) ** 2 <= r * r
            if clip is not None:
                m &= clip
            s.lit(m, rgb, t)

    def save(s, path, scale=1):
        im = Image.fromarray(s.a)
        if scale > 1:
            im = im.resize((W * scale, H * scale), Image.NEAREST)
        im.save(path)
        return im


def text_mask(txt, font, size, x, y):
    from PIL import ImageFont
    im, d = _new(); d.fontmode = '1'
    d.text((x, y), txt, 255, font=ImageFont.truetype(font, size))
    return np.array(im) > 128
