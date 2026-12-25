"""地下发射场用的小画图库（numpy + PIL + scipy）。

和 ../catkit.py 一个路子（OKLCh 色阶、硬边、不描边、不用纯黑纯白），多了两样：
画布大小可以不是一屏；每一层带透明度，能一层一层单独存。
"""
import math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

W, H = 720, 405                 # 一屏半 × 一屏半，镜头 480×270 在里面走
YY, XX = np.mgrid[0:H, 0:W].astype(float)
XC, YC = XX + .5, YY + .5       # 像素中心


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
    """空气透视：整条色阶朝 to 靠过去 t。"""
    return (R.astype(float) * (1 - t) + np.array(to, float) * t).round().astype(np.uint8)


# ---------------------------------------------------------------- 掩码
def _new():
    im = Image.new('L', (W, H), 0)
    return im, ImageDraw.Draw(im)


def poly(pts):
    im, d = _new(); d.polygon([(float(x), float(y)) for x, y in pts], fill=255); return np.array(im) > 0


def ell(x0, y0, x1, y1):
    im, d = _new(); d.ellipse((x0, y0, x1, y1), fill=255); return np.array(im) > 0


def disc(cx, cy, r):
    return (XC - cx) ** 2 + (YC - cy) ** 2 <= r * r


def ring(cx, cy, r0, r1):
    d = (XC - cx) ** 2 + (YC - cy) ** 2
    return (d > r0 * r0) & (d <= r1 * r1)


def rect(x0, y0, x1, y1):
    """含两头：x0..x1, y0..y1。"""
    m = np.zeros((H, W), bool)
    m[max(0, int(y0)):max(0, int(y1) + 1), max(0, int(x0)):max(0, int(x1) + 1)] = True
    return m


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


def band(x0, y0, x1, y1, half):
    """斜着的一条：中线从 (x0,y0) 到 (x1,y1)，半宽 half。返回 (掩码, 横向 -1..1, 纵向 0..1)。"""
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy); ux, uy = dx / L, dy / L
    s = (XC - x0) * ux + (YC - y0) * uy
    t = -(XC - x0) * uy + (YC - y0) * ux
    return (s >= 0) & (s <= L) & (np.abs(t) <= half), t / half, s / L


def edge(mask, dx, dy):
    """mask 里朝 (dx,dy) 那边紧挨着外面的一圈。"""
    sh = np.roll(np.roll(mask, -dy, 0), -dx, 1)
    return mask & ~sh


def grow(mask, n=1):
    return ndi.binary_dilation(mask, iterations=n)


def shrink(mask, n=1):
    return ndi.binary_erosion(mask, iterations=n)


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


def speck(seed, p):
    return np.random.default_rng(seed).random((H, W)) < p


def facets(n, seed, sx=1., sy=1., box=None):
    """一块一块有棱角的面（凿出来的岩壁）：返回 (每格属于哪块, 每块一个 -1..1 的数, 块和块的缝)。"""
    r = np.random.default_rng(seed)
    x0, y0, x1, y1 = box or (0, 0, W, H)
    px = r.uniform(x0 - 20, x1 + 20, n); py = r.uniform(y0 - 20, y1 + 20, n)
    best = np.full((H, W), 1e18); idx = np.zeros((H, W), int)
    for k in range(n):
        d = ((XC - px[k]) * sx) ** 2 + ((YC - py[k]) * sy) ** 2
        m = d < best; best[m] = d[m]; idx[m] = k
    val = r.uniform(-1, 1, n)
    seam = (idx != np.roll(idx, 1, 0)) | (idx != np.roll(idx, 1, 1))
    return idx, val[idx], seam


# ---------------------------------------------------------------- 层
class Layer:
    def __init__(s, name=''):
        s.name = name
        s.a = np.zeros((H, W, 3), np.uint8)
        s.al = np.zeros((H, W), bool)

    def put(s, mask, R, lvl):
        idx = np.clip(np.rint(np.broadcast_to(lvl, (H, W))), 0, len(R) - 1).astype(int)
        s.a[mask] = R[idx[mask]]; s.al |= mask

    def flat(s, mask, rgb):
        s.a[mask] = rgb; s.al |= mask

    def cut(s, mask):
        s.al &= ~mask; s.a[mask] = 0

    def shade(s, mask, k=.74, tint=(.93, .90, 1.05)):
        """影子：压暗、偏冷紫，硬边。只动这一层已经有的格子。"""
        mask = mask & s.al
        v = s.a[mask].astype(float) * k * np.array(tint)
        s.a[mask] = np.clip(v, 0, 255).round().astype(np.uint8)

    def lit(s, mask, rgb, t):
        mask = mask & s.al
        v = s.a[mask].astype(float) * (1 - t) + np.array(rgb, float) * t
        s.a[mask] = np.clip(v, 0, 255).round().astype(np.uint8)

    def glow(s, cx, cy, rs, rgb, ts, clip=None):
        """一圈圈硬边的光晕。"""
        for r, t in zip(rs, ts):
            m = disc(cx, cy, r)
            if clip is not None:
                m &= clip
            s.lit(m, rgb, t)

    def paste(s, spr, x, y):
        """贴一张 RGBA 小图（0/255 的透明度直接盖，半透明的混进去）。"""
        h, w = spr.shape[:2]
        x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + w), min(H, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        sp = spr[y0 - y:y1 - y, x0 - x:x1 - x].astype(float)
        al = sp[..., 3:4] / 255.
        dst = s.a[y0:y1, x0:x1].astype(float)
        had = s.al[y0:y1, x0:x1][..., None]
        out = np.where(had, dst * (1 - al) + sp[..., :3] * al, sp[..., :3])
        on = al[..., 0] > 0
        s.a[y0:y1, x0:x1][on] = np.clip(out, 0, 255).round().astype(np.uint8)[on]
        s.al[y0:y1, x0:x1] |= sp[..., 3] >= 128

    def rgba(s):
        return np.dstack([s.a, np.where(s.al, 255, 0).astype(np.uint8)])

    def save(s, path):
        Image.fromarray(s.rgba()).save(path)


def stack(layers, bg=(0, 0, 0)):
    out = np.zeros((H, W, 3), np.uint8); out[:] = bg
    for l in layers:
        out[l.al] = l.a[l.al]
    return out


def big(arr, k):
    im = Image.fromarray(arr)
    return im.resize((im.size[0] * k, im.size[1] * k), Image.NEAREST)


def rot_sprite(spr, deg):
    """按 45° 的倍数转一张小图。90° 的倍数一个像素不差；45° 的用最近邻取样。"""
    deg %= 360
    if deg % 90 == 0:
        return np.rot90(spr, k=(-deg // 90) % 4).copy()
    h, w = spr.shape[:2]
    n = int(math.ceil(math.hypot(w, h))) + 2
    n += (n - w) % 2
    out = np.zeros((n, n, 4), np.uint8)
    a = math.radians(deg); ca, sa = math.cos(a), math.sin(a)
    yy, xx = np.mgrid[0:n, 0:n] + .5
    dx, dy = xx - n / 2, yy - n / 2
    u = dx * ca + dy * sa + w / 2
    v = -dx * sa + dy * ca + h / 2
    ok = (u >= 0) & (u < w) & (v >= 0) & (v < h)
    out[ok] = spr[v[ok].astype(int), u[ok].astype(int)]
    return out
