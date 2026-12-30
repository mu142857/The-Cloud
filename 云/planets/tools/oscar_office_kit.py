"""见习律师事务所的画板。每格只记：什么材料、比材料本来的样子亮几档、朝哪一面、在不在灯的影子里。
颜色最后一起算：窗外的冷光是底，桌上那盏灯是唯一的亮处，一档一档往外退，没有平滑渐变，也没有软光圈。
oscar_office_art.py 用它画屋子，改灯的位置只改这里的 LAMP，全屋的亮面和影子一起跟着走。"""
import math

import numpy as np
from PIL import Image, ImageDraw

W, H = 640, 270
LAMP = (238.0, 164.0)          # 灯泡在哪（屋子坐标）
FLOOR = 228                    # 脚踩的那一行

# 材料：本来亮几档、彩度、色相（OKLCh）
MAT = dict(
    wall=(3.0, .008, 185), panel=(2.5, .016, 168), wood=(2.9, .027, 62), dark=(1.2, .010, 200),
    paper=(5.2, .014, 95), manila=(4.3, .036, 82), slate=(3.4, .026, 235), rust=(3.1, .050, 32),
    moss=(3.2, .032, 152), plum=(3.0, .030, 350), metal=(3.2, .009, 215), brass=(4.0, .062, 80),
    cloth=(2.2, .012, 220), skin=(4.0, .06, 60), feather=(5.6, .012, 80), beak=(5.0, .085, 62),
    pouch=(4.6, .062, 48), coat=(3.0, .040, 318), glass=(3.2, .055, 158), card=(5.0, .070, 82), ink=(1.0, .02, 260),
    silk=(3.5, .036, 188), quill=(2.5, .026, 52), fur=(5.1, .046, 68), blush=(4.3, .066, 34), coatb=(3.1, .024, 246), boot=(4.0, .070, 78),
    ass=(3.7, .014, 48),
)
NAMES = ["none"] + list(MAT)
IDX = {n: i for i, n in enumerate(NAMES)}
FACE = dict(F=0, T=1, L=2, R=3, U=4)

_A1 = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]])
_A2 = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]])
_B1, _B2 = np.linalg.inv(_A1).T, np.linalg.inv(_A2).T


def oklab(c):
    c = np.asarray(c, float) / 255
    c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    return np.cbrt(c @ _A1.T) @ _A2.T


def rgb(o):
    c = np.clip((o @ _B2) ** 3 @ _B1, 0, 1)
    return np.floor(np.clip(np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055), 0, 1) * 255 + .5)


def ab(c, h):
    return np.array([c * math.cos(math.radians(h)), c * math.sin(math.radians(h))])


def rng(*k):
    h = 2166136261
    for v in k:
        h = ((h ^ (int(v * 13) & 0xffffffff)) * 16777619) & 0xffffffff
    return np.random.default_rng(h)


def curve(pts, closed=True, n=7):
    p = np.array(pts, float); k = len(p)
    at = (lambda i: p[i % k]) if closed else (lambda i: p[min(max(i, 0), k - 1)])
    out = []
    for i in range(k if closed else k - 1):
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
        for t in np.arange(n) / n:
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out if closed else out + [p[-1]])


def tri(f, cx=17, cy=13, seed=1):
    """在抖过的三角网上取样再补直：一档和一档的分界是一段段直线，像剪纸，不是圆圈。"""
    r = np.random.default_rng(seed); gx, gy = W // cx + 3, H // cy + 3
    jx, jy = r.uniform(-.3, .3, (gy, gx)) * cx, r.uniform(-.3, .3, (gy, gx)) * cy
    xs, ys = np.arange(gx) * cx + jx, np.arange(gy)[:, None] * cy + jy
    v = f(np.clip(xs, 0, W - 1), np.clip(ys, 0, H - 1))
    y, x = np.mgrid[:H, :W].astype(float); i, j = (y // cy).astype(int), (x // cx).astype(int); u, w = x / cx - j, y / cy - i
    a, b, c, d = v[i, j], v[i, j + 1], v[i + 1, j], v[i + 1, j + 1]
    return np.where(u + w < 1, a + (b - a) * u + (c - a) * w, d + (c - d) * (1 - u) + (b - d) * (1 - w))


class Light:
    """灯照在每一种朝向上各有多亮，0..1。上下两头都漏光，灯罩那一圈挡住。"""

    def __init__(s, on=1.0, tilt=0.0):
        """tilt：灯罩歪了几度，正的是底口朝右。上下两个光锥跟着一起转。"""
        lx, ly = LAMP
        y, x = np.mgrid[:H, :W].astype(float); dx, dy = x + .5 - lx, y + .5 - ly; d = np.hypot(dx, dy) + 1e-3
        att = tri(lambda a, b: 1 / (1 + (np.hypot((a - lx) * .84, (b - ly) * 1.08) / 58) ** 2))
        q = math.radians(tilt); ax, ay = dx * math.cos(q) - dy * math.sin(q), dx * math.sin(q) + dy * math.cos(q)
        turn = np.degrees(np.arctan2(np.abs(ax), ay))                         # 0 是正下方，180 是正上方
        down = np.where(turn < 102, 1.0, np.where(turn < 106, .5, 0))
        up = np.where(turn > 153, .86, np.where(turn > 148, .45, 0))
        cone = np.maximum(np.maximum(down, up), .06)
        s.cone, s.att = cone, att
        front = att ** .9
        s.f = np.stack([front, att ** .7 * np.clip(dy / d * 1.7, 0, 1), att ** .75 * np.clip(dx / d * 1.35, 0, 1),
                        att ** .75 * np.clip(-dx / d * 1.35, 0, 1), att ** .75 * np.clip(-dy / d * 1.35, 0, 1)]) * cone * on
        s.shadow = np.ones((H, W))

    def cast(s, solid, keep=.0, only=None):
        """solid 里的东西挡在灯前面，后头那一片就暗下去。"""
        y, x = np.mgrid[:H, :W].astype(float); hit = np.zeros((H, W), bool)
        for t in np.linspace(.03, .97, 90):
            px = (LAMP[0] + (x - LAMP[0]) * t).astype(int); py = (LAMP[1] + (y - LAMP[1]) * t).astype(int)
            hit |= solid[np.clip(py, 0, H - 1), np.clip(px, 0, W - 1)]
        if only is not None:
            hit &= only
        s.shadow = np.where(hit, np.minimum(s.shadow, keep), s.shadow)


def ambient(x, y):
    """窗外漏进来的冷光：窗在右边，越往左、越往上越暗。"""
    q = 1.5 * np.exp(-((x - 412) / 150) ** 2) * np.exp(-((y - 150) / 95) ** 2)
    door = .7 * np.exp(-((x - 592) / 60) ** 2) * np.exp(-((y - 130) / 80) ** 2)
    return q + door + .30 - .9 * np.clip((70 - y) / 70, 0, 1) - .25 * np.clip((y - 200) / 60, 0, 1) + .25 * np.sin(x / 31 + y / 47)


AMB = tri(ambient, 23, 17, 5)
STEP, GROUND = .062, .112


class K:
    def __init__(s, w=W, h=H):
        s.w, s.h = w, h
        s.m = np.zeros((h, w), int); s.l = np.zeros((h, w)); s.n = np.zeros((h, w), int); s.take = np.ones((h, w)); s.amb = np.ones((h, w))

    # 形状
    def box(s, x0, y0, x1, y1):
        a = np.zeros((s.h, s.w), bool); a[max(0, round(y0)):max(0, round(y1)), max(0, round(x0)):max(0, round(x1))] = True; return a

    def area(s, pts):
        im = Image.new("1", (s.w, s.h)); ImageDraw.Draw(im).polygon([(round(x), round(y)) for x, y in pts], fill=1); return np.array(im)

    def blob(s, pts, n=7):
        return s.area(curve(pts, True, n))

    def disc(s, cx, cy, rx, ry=None):
        y, x = np.mgrid[:s.h, :s.w]; return ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / (ry or rx)) ** 2 <= 1

    def path(s, pts, w=1):
        im = Image.new("1", (s.w, s.h)); ImageDraw.Draw(im).line([(round(x), round(y)) for x, y in pts], fill=1, width=w); return np.array(im)

    def tube(s, pts, r0, r1=None):
        r1 = r0 if r1 is None else r1; q = curve(pts, False, 8); y, x = np.mgrid[:s.h, :s.w]; m = np.zeros((s.h, s.w), bool)
        for i, (a, b) in enumerate(q):
            r = r0 + (r1 - r0) * i / (len(q) - 1); m |= (x + .5 - a) ** 2 + (y + .5 - b) ** 2 <= r * r
        return m

    # 上料
    def put(s, a, m, l=0.0, n="F", take=1.0):
        s.m[a] = IDX[m]; s.l[a] = l[a] if isinstance(l, np.ndarray) else l; s.n[a] = FACE[n]; s.take[a] = take; s.amb[a] = 1; return a

    def rect(s, x0, y0, x1, y1, m, l=0.0, n="F", take=1.0): return s.put(s.box(x0, y0, x1, y1), m, l, n, take)
    def poly(s, pts, m, l=0.0, n="F", take=1.0): return s.put(s.area(pts), m, l, n, take)
    def line(s, pts, m, l=0.0, w=1, n="F", take=1.0): return s.put(s.path(pts, w), m, l, n, take)

    def shade(s, a, d, only=None):
        a = a & (s.m > 0)
        if only: a = a & np.isin(s.m, [IDX[q] for q in ([only] if isinstance(only, str) else only)])
        s.l[a] += d

    def dim(s, x0, y0, x1, y1, d, only=None): s.shade(s.box(x0, y0, x1, y1), d, only)
    def hide(s, a, take): s.take[a & (s.m > 0)] *= take

    def over(s, o):
        a = o.m > 0
        for q in ("m", "l", "n", "take", "amb"): getattr(s, q)[a] = getattr(o, q)[a]

    def solid(s): return s.m > 0

    def color(s, light, gain=7.2, amb=None, cap=11, air=0.0):
        """light 是 Light 或 None。gain：灯最亮能抬几档。air：往雾里褪多少，远的东西用。"""
        table = np.array([[0, 0, 0]] + [MAT[n] for n in NAMES[1:]], float)
        base, c, h = table[s.m, 0], table[s.m, 1], np.radians(table[s.m, 2])
        y, x = np.mgrid[:s.h, :s.w]
        lamp = np.zeros((s.h, s.w)) if light is None else light.f[s.n, y, x] * s.take * light.shadow
        a = AMB if amb is None else amb
        dark = base * .62 + s.l * .8 + a * s.amb
        l = np.clip(np.floor(dark + lamp * (gain + .35 * base + s.l * .55) + .5), 0, cap)
        warm = np.floor(np.clip(lamp * 1.9, 0, 1) * 4 + .5) / 4
        L = GROUND + STEP * l
        room, glow = ab(.0115, 203), ab(.054, 76)
        q = np.stack([L, c * np.cos(h) * (.30 + .095 * l), c * np.sin(h) * (.30 + .095 * l)], -1)
        for i in (0, 1):
            q[..., i + 1] += room[i] * (1 - warm) * (.5 + .1 * l) + glow[i] * warm * np.clip(L * 1.35, 0, 1) * np.clip((1.02 - L) * 3.2, .35, 1)
        if air:
            fog = np.array([.2, *ab(.012, 190)]); q = q * (1 - air) + fog * air
        return np.dstack([rgb(q), (s.m > 0) * 255.]).astype(np.uint8)


def over(o, s, x=0, y=0):
    """把一张 RGBA 盖到 o（RGB 浮点）上。"""
    H0, W0 = o.shape[:2]; h, w = s.shape[:2]; a, b, c, d = max(0, x), max(0, y), min(W0, x + w), min(H0, y + h)
    if a >= c or b >= d: return
    p = s[b - y:d - y, a - x:c - x]; k = p[..., 3:] / 255.0; o[b:d, a:c] = o[b:d, a:c] * (1 - k) + p[..., :3] * k


def form(k, a, m, l=0.0, take=1.0, left=.32, right=.70, top=.16, low=.86):
    """把一块剪影分成面：每一行分左、正、右，每一列再分出顶和底。灯和冷光照这几面各自算。"""
    k.put(a, m, l, "F", take); y, x = np.nonzero(a)
    if not len(y): return a
    lo, hi = np.full(k.h, 9999), np.full(k.h, -1); np.minimum.at(lo, y, x); np.maximum.at(hi, y, x)
    up, dn = np.full(k.w, 9999), np.full(k.w, -1); np.minimum.at(up, x, y); np.maximum.at(dn, x, y)
    def soft(v, on, n=5):
        i = np.nonzero(on)[0]; q = np.interp(np.arange(len(v)), i, v[i]); return np.convolve(np.pad(q, n // 2, "edge"), np.ones(n) / n, "valid")
    lo, hi, up, dn = soft(lo.astype(float), hi >= 0), soft(hi.astype(float), hi >= 0), soft(up.astype(float), dn >= 0), soft(dn.astype(float), dn >= 0)
    u = (x - lo[y]) / np.maximum(1, hi[y] - lo[y]); v = (y - up[x]) / np.maximum(1, dn[x] - up[x])
    n = np.where(v < top, FACE["T"], np.where(v > low, FACE["U"], np.where(u + .22 * v < left, FACE["L"], np.where(u + .15 * v > right, FACE["R"], FACE["F"]))))
    k.n[y, x] = n; k.l[y, x] += np.select([n == FACE["T"], n == FACE["R"], n == FACE["U"]], [.5, -.7, -.9], 0)
    return a


def rim(k, a, dx, dy, l, take=0.0):
    """贴着轮廓一格的冷亮边：窗外的光从背后勾一下。"""
    e = a & ~np.roll(np.roll(a, -dx, 1), -dy, 0); k.l[e] += l; k.take[e] = np.minimum(k.take[e], take) if take < 1 else k.take[e]; return e
