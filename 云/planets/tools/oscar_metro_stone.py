"""商业城站台的石头、铜件、拱窗：给地铁窗外那段站台用，和 oscar_central_tone.py（红金定调）同一套画法、同一套颜色。

2026-12-29 20:00 从 oscar_central_tone.py 抄来的，只把画布改成 960 宽。那边以后改了柱子、檐口、站牌，这里要跟着再抄一次，
然后跑 oscar_metro_art.py mall。
"""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import city_art as ca  # noqa: E402

W, H = 960, 270
Y, X = np.mgrid[0:H, 0:W]


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def to_ok(c):
    c = np.asarray(c, float) / 255
    c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    m = c @ np.array([[.4122214708, .2119034982, .0883024619], [.5363325363, .6806995451, .2817188376], [.0514459929, .1073969566, .6299787005]])
    return np.cbrt(m) @ np.array([[.2104542553, 1.9779984951, .0259040371], [.7936177850, -2.4285922050, .7827717662], [-.0040720468, .4505937099, -.8086757660]])


def from_ok(o):
    m = (np.asarray(o) @ np.array([[1, 1, 1], [.3963377774, -.1055613458, -.0894841775], [.2158037573, -.0638541728, -1.2914855480]])) ** 3
    c = m @ np.array([[4.0767416621, -1.2684380046, -.0041960863], [-3.3077115913, 2.6097574011, -.7034186147], [.2309699292, -.3413193965, 1.7076147010]])
    c = np.clip(c, 0, 1)
    return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055) * 255


def grad(hexes, n=17):
    """按明度均匀取 n 档。"""
    o = np.array([to_ok(rgb(h)) for h in hexes])
    ls = np.linspace(o[0, 0], o[-1, 0], n)
    return np.round(from_ok(np.stack([np.interp(ls, o[:, 0], o[:, i]) for i in range(3)], 1)))


MARBLE, COPPER, STONE, COOL, SKY, WOOD = 1, 2, 3, 4, 5, 6
RAMP = {
    MARBLE: grad(["#131626", "#202739", "#2f3b4d", "#3b5163", "#4f697b", "#6d899b", "#96afbb", "#c6d2d0", "#f4e8cc"]),
    COPPER: grad(["#1a1520", "#38252a", "#653f31", "#935f3a", "#bd8646", "#d9a859", "#efc680", "#fbe6b8"]),
    STONE: grad(["#161828", "#262c3e", "#3d4456", "#62586a", "#957264", "#c99a62", "#efc680", "#fbe6b8"]),
    COOL: grad(["#12121d", "#1b1f2d", "#263043", "#344b55", "#56707a", "#8f9c98", "#d8c8a8", "#fbe6b8"]),
    SKY: grad(["#1f1424", "#371c2d", "#572a38", "#7e3f42", "#a45a4e", "#c27a60", "#dba27c", "#f0c98c"]),
    WOOD: grad(["#0f0e17", "#171522", "#232131", "#3b3038", "#6b4a35", "#b5803f", "#dcab5e", "#fbe6b8"]),
}
RED, GOLD = "#b8524c", "#eaa552"


class Pic:
    def __init__(s):
        s.m = np.zeros((H, W), int)
        s.v = np.zeros((H, W))
        s.red = np.zeros((H, W)); s.gold = np.zeros((H, W))      # 石头上染了几成暮色、几成灯光
        s.lit = np.zeros((H, W), bool)       # 自己发光，不受灯影响

    def fill(s, k, mat, v, lit=False):
        s.m[k] = mat
        s.red[k] = 0; s.gold[k] = 0
        s.v[k] = v[k] if isinstance(v, np.ndarray) else v
        s.lit[k] = lit

    def r(s, x, y, w, h, mat, v, lit=False):
        a, b, c, d = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
        if a < c and b < d:
            s.red[b:d, a:c] = 0; s.gold[b:d, a:c] = 0; s.m[b:d, a:c] = mat; s.v[b:d, a:c] = v; s.lit[b:d, a:c] = lit

    def poly(s, pts, mat, v, lit=False):
        s.fill(mask(pts), mat, v, lit)

    def line(s, x0, y0, x1, y1, mat, v, n=1):
        k = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(k + 1):
            s.r(round(x0 + (x1 - x0) * i / k), round(y0 + (y1 - y0) * i / k), n, 1, mat, v)

    def shade(s, k, d, only=None):
        k = k & (s.m > 0) & ~s.lit
        if only:
            k &= np.isin(s.m, only)
        s.v[k] += d

    def cut(s, k):
        s.m[k] = 0

    def onto(s, img):
        for m, ramp in RAMP.items():
            k = s.m == m
            img[k] = ramp[np.clip(np.round(s.v[k]), 0, len(ramp) - 1).astype(int)]
        for w, c in ((s.red, RED), (s.gold, GOLD)):
            k = (s.m > 0) & (w > 0) & ~s.lit
            base = img[k]; a = w[k][:, None]
            hue = rgb(c) * (base @ np.array([.3, .59, .11]))[:, None] / (rgb(c) @ np.array([.3, .59, .11]))      # 只换颜色，不改明暗
            img[k] = np.minimum(255, base * (1 - a) + hue * a)
        return img


def mask(pts):
    return ca._poly_mask(H, W, pts)


def box(x, y, w, h):
    return (X >= x) & (X < x + w) & (Y >= y) & (Y < y + h)


def arch(cx, spring, r):
    """拱形里每一点离中心线多远：起拱线以上按圆，以下按直边。"""
    return np.where(Y < spring, np.hypot(X + .5 - cx, Y + .5 - spring), np.abs(X + .5 - cx))


# ---------------------------------------------------------------- 材料

def glow(lamps):
    """壁灯照在墙上有多亮：只往上打，越高越散、越淡；碗底下漏一点。"""
    v = np.zeros((H, W))
    for cx, cy, reach, half, power in lamps:
        d = cy - Y; x = X + .5 - cx
        up = np.clip(1 - d / reach, 0, 1) ** 1.1 * np.exp(-(np.abs(x) / (half * (.5 + .8 * np.maximum(d, 0) / reach))) ** 2.4)
        v += power * np.where(d >= 0, up, .2 * np.exp(-(x / half) ** 2 - (d / 14) ** 2))
    return v


def marble(p, xs, ys, base, rng, lamps=(), slope=.7):
    """磨光石板。每块自己深浅不同，自己有几片斜的石纹，到石缝就断；整面墙的斜反光到了缝上错开几格。
    灯光也按石板走：一块板顺着石纹分成几片，每片按离灯多远整片抬几档。"""
    lit = glow(lamps)
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1):
            a, b, c, d = xs[i], ys[j], xs[i + 1], ys[j + 1]
            w, h = c - a, d - b
            k = box(a, b, w, h)
            p.fill(k, MARBLE, base + rng.uniform(-.5, .5))
            s = slope * rng.uniform(.8, 1.25)
            u = (X - a) + (Y - b) * s + 1.4 * np.sin((Y - b) * .33 + rng.uniform(0, 6)) + .8 * np.sin((X - a) * .5 + rng.uniform(0, 6))
            full = w + h * s
            # 石纹：宽窄不一的斜片，只差一档
            e = -rng.uniform(0, 8); n = 0
            while e < full:
                n += 1; wide = rng.uniform(4, 13)
                if n % 2:
                    p.shade(k & (u >= e) & (u < e + wide), rng.choice((.9, .9, -.8)))
                e += wide
            off = rng.uniform(-4, 4)
            p.shade(k & ((X + Y * .62 + off) % 118 < 30), 1)
            # 灯：每块板接到的光自己错开一点，明暗的边顺着石纹走，过了石缝就对不上
            if lamps:
                cuts = [-99] + [full * q + rng.uniform(-3, 3) for q in ((.34, .67) if w * h > 300 else (.5,))] + [9999]
                near = lit * .6 + rng.uniform(-.35, .35)
                for q0, q1 in zip(cuts, cuts[1:]):
                    f = k & (u >= q0) & (u < q1)
                    if f.any():
                        near[f] += .4 * lit[f].mean()
                g = np.round(np.where(k & (lit > .3), np.maximum(near, 0), 0))
                p.v[k] += g[k]; p.gold[k] = np.clip(g[k] * .12 - .08, 0, .62)
            p.shade(box(c - 1, b, 1, h), -1)
            p.shade(box(a, d - 1, w, 1), -1)
            p.shade(box(a, b, w - 1, 1), .8)


ROUND = ((-.82, 0), (-.5, 2.6), (-.18, 5.2), (.12, 3), (.45, .6), (.8, -1.8), (2, -.6))


def column(p, x, w, y0, y1, base=4.6, mat=COPPER):
    """圆的壁柱：左前最亮，往右沉下去，最右一道反光。"""
    for k in range(w):
        u = (k + .5) / w * 2 - 1
        p.r(x + k, y0, 1, y1 - y0, mat, base + next(v for t, v in ROUND if u < t))


def moulding(p, x0, x1, y, rows, mat=COPPER):
    for v in rows:
        p.r(x0, y, x1 - x0, 1, mat, v); y += 1
    return y


def pilaster(p, x, w, y0, y1, base=5.2):
    """柱头三级、柱身、柱脚三级；柱身在右边墙上投一条影子。"""
    p.shade(box(x + w, y0 + 6, 4, y1 - y0 - 6), -1.6, (MARBLE,))
    column(p, x, w, y0, y1, base, MARBLE)
    # 柱身三道凹槽：右边一条暗，紧挨着一条亮
    for u in (.3, .55, .78):
        p.shade(box(x + round(w * u), y0 + 14, 1, y1 - y0 - 30), -1.6)
    p.shade(box(x, y0 + 11, w, 3), -2)
    def block(o, yy, h, v):
        a, n = x - o, w + 2 * o
        p.r(a, yy, n, h, COPPER, v); p.r(a, yy, max(2, n // 4), h, COPPER, v + 2); p.r(a + n - n // 4, yy, n // 4, h, COPPER, v - 2)
        p.r(a, yy, n, 1, COPPER, v + 5); p.r(a, yy + h - 1, n, 1, COPPER, v - 3)
    block(3, y0, 4, base + 1.6); block(1, y0 + 4, 5, base + .6); block(2, y0 + 9, 2, base + 2)
    block(1, y1 - 16, 3, base + 2); block(2, y1 - 13, 5, base + .4); block(4, y1 - 8, 8, base + .2)


def sconce(p, cx, y):
    """壁灯的铜碗。墙上的光在 marble() 里按石板算。"""
    p.r(cx - 6, y - 1, 13, 1, COPPER, 16, True)
    p.r(cx - 8, y, 17, 1, COPPER, 13)
    for i, (o, h) in enumerate(((7, 2), (6, 2), (4, 1), (2, 2), (1, 3))):
        yy = y + 1 + (0, 2, 4, 5, 7)[i]
        column(p, cx - o, 2 * o + 1, yy, yy + h, 6)


def cornice(p, x0, x1):
    """顶上的檐口：整座站台一条，高低和线脚都一样；底下压一道影子。"""
    p.r(x0, 0, x1 - x0, 11, MARBLE, 1)
    for y, m, v in ((0, MARBLE, 2), (1, MARBLE, 4), (2, MARBLE, 1), (3, COPPER, 5), (4, COPPER, 11), (5, COPPER, 7), (6, COPPER, 5), (7, COPPER, 2), (8, MARBLE, 8), (9, MARBLE, 5), (10, COPPER, 3)):
        p.r(x0, y, x1 - x0, 1, m, v)
    p.shade(box(x0, 11, x1 - x0, 4), -2, (MARBLE,)); p.shade(box(x0, 15, x1 - x0, 3), -1, (MARBLE,))


def window(p, cx, spring, r, y1, step=27, rail=None):
    """拱窗：外圈石线脚，一道金线，往里退的窗洞，细铁棂。玻璃是挖空的，越大越好。窗洞朝外的面被暮色染红。"""
    d = arch(cx, spring, r)
    up = np.where(Y < spring, -(Y + .5 - spring) / np.maximum(1, d), 0)       # 1 = 拱顶
    side = np.where(Y < spring, (X + .5 - cx) / np.maximum(1, d), np.sign(X + .5 - cx))
    k = Y < y1
    p.fill(k & (d <= r + 5) & (d > r + 4), MARBLE, 2.)
    p.fill(k & (d <= r + 4) & (d > r + 1), MARBLE, np.round(7.6 + 1.6 * up - 1.6 * side))
    p.fill(k & (d <= r + 1) & (d > r - 1), COPPER, np.round(8.6 + 3 * up - 2.6 * side))
    p.fill(k & (d <= r - 1) & (d > r - 2), COPPER, 2.)
    z = k & (d <= r - 2) & (d > r - 7)
    p.fill(z, MARBLE, np.round(4.6 - 2.2 * up + 1.6 * side)); p.red[z] = .6
    z = k & (d <= r - 6) & (d > r - 7)
    p.fill(z, MARBLE, np.round(7 - 1.6 * up + 1.8 * side)); p.red[z] = .8
    q = r - 7
    g = k & (d <= q)
    p.cut(g)
    bars = np.zeros((H, W), bool); lip = bars.copy()
    n = int(q // step)
    for i in range(-n, n + 1):
        o = round(cx + i * step)
        bars |= box(o - 1, 0, 2, H); lip |= box(o, 0, 1, H)
    for y in rail or ():
        bars |= box(cx - q, y, 2 * q, 2); lip |= box(cx - q, y + 1, 2 * q, 1)
    p.fill(g & bars, MARBLE, 2.6); p.fill(g & lip, MARBLE, 5.); p.red[g & lip] = .7


def sign(p):
    """吊牌：铜框，深色瓷面。"""
    for x in (362, 458):
        p.r(x, 11, 3, 9, COPPER, 5); p.r(x, 11, 1, 9, COPPER, 9)
        p.r(x - 3, 18, 9, 3, COPPER, 7); p.r(x - 3, 18, 9, 1, COPPER, 12)
    x, y, w, h = 342, 21, 138, 25
    p.r(x, y, w, h, COPPER, 7); p.r(x, y, w, 1, COPPER, 13); p.r(x, y, 1, h, COPPER, 11); p.r(x, y + h - 1, w, 1, COPPER, 2); p.r(x + w - 1, y, 1, h, COPPER, 4)
    p.r(x + 2, y + 2, w - 4, h - 4, COPPER, 3); p.r(x + 3, y + 3, w - 6, h - 6, COOL, 3)
    p.poly([(x + 60, y + 3), (x + 84, y + 3), (x + 70, y + h - 3), (x + 46, y + h - 3)], COOL, 3.9)
    p.r(x + 3, y + 3, w - 6, 1, COOL, 1); p.r(x + 25, y + 3, 1, h - 6, COPPER, 8)


def lamp(p, x):
    p.r(x, 11, 2, 50, COPPER, 5); p.r(x, 11, 1, 50, COPPER, 9)
    for i, (o, h) in enumerate(((2, 3), (4, 2), (8, 3))):
        column(p, x + 1 - o, 2 * o, 58 + (0, 3, 5)[i], 58 + (0, 3, 5)[i] + h, 7)
    p.r(x - 6, 66, 14, 1, COPPER, 16, True)
