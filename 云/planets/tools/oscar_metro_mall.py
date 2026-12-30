"""地铁窗外的商业城：暗紫红的云、粉铜色的霭、退台带尖顶的金融楼、金楼、站台。由 oscar_metro_art.py 调用（mall）。

颜色和楼的长法照 docs/奥斯卡商业城/定调/ 三张图（planets/tools/oscar_look/，只读，2026-12-29 抄来 block 和画板），
金楼的轮廓照 docs/奥斯卡商业城/整张.png，站台照 planets/docs/奥斯卡商业城站台_红金定调.png。
天和楼存成「第几档」：红 = 定调色阶的第几级 + 2，绿 = 第几扇窗，蓝 = 这扇窗暗一点。云边、霭边都画在图里，颜色表不再按高度变。
"""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import oscar_metro_stone as st

N = 12
A1 = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]])
A2 = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]])
SRC = {
    "sky": "1b1019 2d1620 431f2d 5b2b38 764045 955550 b56f5e d08c72 e6ad8a f5cfa6",
    "gold": "260c18 481623 70292a 984a31 bb6b39 d6904a e7b167 f2cf90 fbe6b8 fff7df",
    "amber": "4a1f1d 7c3b22 b0632b d98d3d f0b75c fbd98a ffeeb8 fffbe4",
    "glass": "181a2b 222a40 2f3e57 43586f 5f7a8a 8aa5ad bccfce e6eee2",
}
NAMES = ["none"] + list(SRC)
M = {n: i for i, n in enumerate(NAMES)}


def lab(c):
    c = np.asarray(c, float) / 255
    return np.cbrt(np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4) @ A1.T) @ A2.T


def unlab(o):
    c = np.clip((o @ np.linalg.inv(A2).T) ** 3 @ np.linalg.inv(A1).T, 0, 1)
    return np.floor(np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055) * 255 + .5)


RAMP = np.zeros((len(NAMES), N, 3))
for _n, _s in SRC.items():
    _a = np.array([lab([int(q[i:i + 2], 16) for i in (0, 2, 4)]) for q in _s.split()])
    RAMP[M[_n]] = unlab(np.stack([np.interp(np.linspace(0, len(_a) - 1, N), range(len(_a)), _a[:, i]) for i in range(3)], 1))


def rng(*k):
    h = 2166136261
    for v in k:
        h = ((h ^ (int(v * 13) & 0xffffffff)) * 16777619) & 0xffffffff
    return np.random.default_rng(h)


class K:
    """每格记材料和第几档（0..11，可以是小数，最后取整）。"""

    def __init__(s, w, h=270):
        s.w, s.h = w, h
        s.m, s.l = np.zeros((h, w), np.uint8), np.zeros((h, w))
        s.yy, s.xx = np.mgrid[:h, :w]

    def box(s, x0, y0, x1, y1):
        a = np.zeros((s.h, s.w), bool)
        a[max(0, round(y0)):max(0, round(y1)), max(0, round(x0)):max(0, round(x1))] = True
        return a

    def area(s, pts):
        im = Image.new("1", (s.w, s.h))
        ImageDraw.Draw(im).polygon([(round(x), round(y)) for x, y in pts], fill=1)
        return np.array(im)

    def put(s, a, m, l):
        s.m[a] = M[m]; s.l[a] = l[a] if isinstance(l, np.ndarray) else l

    def rect(s, x0, y0, x1, y1, m, l): s.put(s.box(x0, y0, x1, y1), m, l)
    def poly(s, pts, m, l): s.put(s.area(pts), m, l)
    def oval(s, cx, cy, rx, ry, m, l): s.put(((s.xx + .5 - cx) / rx) ** 2 + ((s.yy + .5 - cy) / ry) ** 2 <= 1, m, l)

    def shade(s, a, d, only=None):
        a = a & (s.m > 0)
        if only: a &= s.m == M[only]
        s.l[a] += d

    def level(s): return np.clip(np.floor(s.l + .5), 0, N - 1).astype(int)

    def rgba(s):
        a = np.zeros((s.h, s.w, 4), np.uint8)
        a[..., :3] = RAMP[s.m, s.level()]; a[..., 3] = np.where(s.m > 0, 255, 0); a[s.m == 0] = 0
        return a


# ================================================================ 天和楼

WIDE = 960


def sky():
    """上头暗酒红，一层层亮到车顶上方的粉铜。云是一条条长的硬边，底下吃着城里的光。天不动，只画一屏，两边多留一点。"""
    c = K(WIDE); r = rng(23); hz = 104
    ys, ls = [0, hz * .35, hz * .7, hz, 270], [1.9, 2.8, 4.7, 7, 7.4]
    c.put(np.ones((270, WIDE), bool), "sky", np.floor(np.interp(c.yy, ys, ls) + .5))
    for i in range(1, 7):                                             # 每两档之间的边就是云的边
        y = float(np.interp(i + .5, ls[:4], ys[:4])); x = -30
        while x < WIDE:
            w, h = r.uniform(50, 130), r.uniform(3, 9)
            c.shade(c.area([(x, y), (x + w * .2, y - h * .6), (x + w * .55, y - h), (x + w, y - 1), (x + w * .8, y + 2), (x + w * .3, y + 3)]), .9)
            x += w * r.uniform(.7, 1.5)
    for k in range(18):                                               # 长云：暗的身子、亮的肚子
        y = hz * r.uniform(.1, .86); x = -60 + k * 57 + r.uniform(-20, 20); w = r.uniform(80, 210); h = r.uniform(4, 11)
        up = [(x + w * t, y - h * (math.sin(math.pi * t) ** .7) * (.7 + .5 * math.sin(t * 17 + k))) for t in np.linspace(0, 1, 12)]
        c.shade(c.area(up + [(x + w * .8, y + h * .3), (x + w * .2, y + h * .25)]), -.9)
        c.shade(c.area([(x + w * .1, y), (x + w * .9, y - 1), (x + w * .78, y + h * .32), (x + w * .24, y + h * .3)]), 1.5)
    return c


def block(c, x, y0, w, y1, l, seed, win=(2, 3, 2, 3), lit=.4, glow=6.4, top=None, rib=True):
    """一栋金融楼：正中一截最高，两边一级级退下来；竖线条的墙，窗一列列往上，亮着的成片。top：spire / dome / flat，不写就抽签。"""
    r = rng(seed, x, w); ww, wh, gx, gy = win; n = int(r.integers(1, 4)); parts = []
    for i in range(n, -1, -1):
        q = w * (1 - i * .2); dy = (n - i) * r.uniform(12, 26) * (w / 60)
        parts.append((x + (w - q) / 2, y0 + (0 if i == n else dy), q))
    for i, (a, t, q) in enumerate(parts):
        a, t, q = round(a), round(t), round(q)
        c.rect(a, t, a + q, y1, "sky", l); c.rect(a, t, a + max(1, q // 14), y1, "sky", l + 1); c.rect(a + q - max(2, q // 7), t, a + q, y1, "sky", l - .8)
        c.rect(a - 1, t, a + q + 1, t + 1, "sky", l + 1.8); c.rect(a, t + 2, a + q, t + 3, "sky", l - .9)
        if i == 0:
            c.rect(a + 2, t + 1, a + q - 2, t + 2, "amber", glow - 1); c.shade(c.box(a, t + 3, a + q, t + 9), .7)
    a0, q0 = round(parts[-1][0]), round(parts[-1][2]); pitch = ww + gx; k = (q0 - 6) // pitch; ox = a0 + (q0 - (k * pitch - gx)) // 2
    for i in range(k):
        X = ox + i * pitch
        Y = min((round(p[1]) for p in parts if p[0] + 2 <= X and X + ww <= p[0] + p[2] - 2), default=y1) + 6
        Y = y0 + ((Y - y0) // (wh + gy) + 1) * (wh + gy)
        if rib and i % 3 == 2: c.rect(X + ww + gx // 2, Y - 3, X + ww + gx // 2 + 1, y1, "sky", l + .8)
        on = r.random() < lit
        while Y < y1:
            if r.random() < .24: on = r.random() < lit
            b = on and r.random() < .86
            c.rect(X, Y, X + ww, Y + wh, "amber" if b else "sky", glow - (r.random() < .3) * 1.6 if b else l - 1.1)
            Y += wh + gy
    a, t, q = parts[0]; cx = round(a + q / 2); z = r.random()
    top = top or ("spire" if z < .5 else "dome" if z < .68 else "flat")
    if top == "spire":
        h = w * r.uniform(.4, .8)
        c.poly([(cx - q * .22, t), (cx + q * .22, t), (cx + 1, t - h * .55), (cx, t - h * .55)], "sky", l + .3)
        c.poly([(cx - q * .22, t), (cx - q * .05, t), (cx, t - h * .55)], "sky", l + 1.3)
        c.rect(cx, t - h, cx + 1, t - h * .5, "sky", l + 1); c.rect(cx, t - h, cx + 1, t - h + 1, "amber", 9)
    elif top == "dome":
        c.oval(cx, t, q * .3, q * .26, "sky", l + .2); c.oval(cx - q * .08, t - 1, q * .16, q * .18, "sky", l + 1.2)
        c.rect(cx, t - q * .5, cx + 1, t - q * .2, "sky", l + 1)


def fog(c, y, h, d, seed):
    """一层霭：长长的折边，越往下越厚。头尾同一个高度，接得上。"""
    g = rng(seed, 3)
    for i in range(4):
        base = y + h * i / 4; pts, x = [(0, 275), (0, base)], g.uniform(24, 70)
        while x < WIDE - 30:
            v = base + g.uniform(-4, 4); w = g.uniform(24, 70)
            pts += [(x, v), (min(WIDE - 10, x + w), v + g.uniform(-1, 1))]; x += w
        c.shade(c.area(pts + [(WIDE, base), (WIDE, 275)]), d / 4)


def fold(t):
    """伸出右边的那栋楼接到左边去。"""
    o = K(WIDE); o.m[:] = t.m[:, :WIDE]; o.l[:] = t.l[:, :WIDE]
    n = t.w - WIDE; on = t.m[:, WIDE:] > 0
    o.m[:, :n][on] = t.m[:, WIDE:][on]; o.l[:, :n][on] = t.l[:, WIDE:][on]
    return o


def row(tops, l, wide, win, lit, glow, gap, seed, named=(), keep=(), cap=None):
    """一排楼。named：点名的几栋 (x, 顶, 宽, 档, 种子, 顶的样子)；别的楼绕开 keep 那几段。"""
    t = K(WIDE + 200); r = rng(seed, 9); x, i = 0.0, 0
    while x < WIDE - 12:
        q = int(r.uniform(*wide)); y = r.uniform(*tops)
        if any(x < b and x + q > a for a, b in keep):
            x += 6; continue
        block(t, int(x), int(y), q, 270, l + r.uniform(-.3, .3), seed * 7 + i * 3, win, lit, glow, cap and cap[i % len(cap)])
        x += q + r.uniform(*gap); i += 1
    for a, y, q, v, sd, tp in named:
        block(t, a, y, q, 270, v, sd, win, lit, glow, tp)
    return fold(t)


def pack(c, seed=1):
    """画板 → 档位图。窗：一扇一个号，小号先亮；屋檐的灯条和塔尖的灯一直亮着。"""
    import oscar_metro_art as art
    r = np.random.default_rng(seed)
    lv = c.level() + 2; a = np.zeros((270, WIDE, 4), np.uint8); a[..., 0] = lv * 16 + 8
    am = c.m == M["amber"]; g, n = art.groups(am)
    for i, (sy, sx) in enumerate(_boxes(g, n), 1):
        m = g[sy, sx] == i; h, w = m.shape
        if h == 1:                                                    # 灯条、塔尖
            a[sy, sx, 0][m] = 15 * 16 + 8 if w == 1 else 8
            continue
        left = lv[sy.start, max(0, sx.start - 1)]
        a[sy, sx, 0][m] = max(1, min(13, left - 1)) * 16 + 8
        a[sy, sx, 1][m] = r.integers(2, 118); a[sy, sx, 2][m] = 255 if c.l[sy, sx][m].mean() < 6 else 0
    a[..., 3] = np.where(c.m > 0, 255, 0); a[c.m == 0] = 0
    return a


def _boxes(g, n):
    lo = np.full((n + 1, 2), 9999); hi = np.zeros((n + 1, 2), int)
    ys, xs = np.nonzero(g); k = g[ys, xs]
    for d, v in ((0, ys), (1, xs)):
        np.minimum.at(lo[:, d], k, v); np.maximum.at(hi[:, d], k, v)
    return [(slice(lo[i, 0], hi[i, 0] + 1), slice(lo[i, 1], hi[i, 1] + 1)) for i in range(1, n + 1)]


def bridge(c, x0, x1, y):
    """两栋楼之间的空中连廊：一排亮窗，上下各一道檐。"""
    c.rect(x0, y, x1, y + 8, "amber", 7)
    for x in range(x0 + 3, x1, 4): c.rect(x, y, x + 1, y + 8, "sky", 2.4)
    c.rect(x0 - 2, y - 2, x1 + 2, y, "sky", 5.4); c.rect(x0 - 2, y + 8, x1 + 2, y + 11, "sky", 2.6); c.rect(x0 - 2, y + 8, x1 + 2, y + 9, "sky", 5)


def city(save):
    save(pack(sky()), "mall_sky")
    a = row((54, 92), 6.0, (16, 34), (1, 2, 2, 2), .2, 5.4, (-3, 10), 5); fog(a, 70, 60, 1.2, 5)
    save(pack(a, 2), "mall_ridge")
    a = row((40, 98), 5.0, (24, 46), (1, 2, 2, 2), .34, 7.2, (0, 14), 11, named=((196, 30, 40, 4.8, 3, "spire"), (560, 26, 44, 4.8, 8, "spire"))); fog(a, 80, 80, 1.7, 7)
    save(pack(a, 3), "mall_far")
    a = row((66, 128), 2.9, (34, 66), (2, 3, 2, 3), .42, 6.8, (4, 34), 23, keep=((300, 430), (118, 270)),
            named=((300, 26, 60, 3, 77, "dome"), (388, 58, 44, 3.6, 13, "spire"), (820, 40, 52, 3.2, 21, "spire")))
    bridge(a, 361, 388, 80); fog(a, 92, 80, 1.8, 9)
    save(pack(a, 4), "mall_midfar")
    a = row((88, 150), 1.6, (56, 92), (3, 5, 3, 4), .36, 6.6, (12, 60), 31, keep=((96, 262),), cap=("flat", "dome", "flat")); fog(a, 150, 80, .8, 11)
    save(pack(a, 5), "mall_mid")


def table():
    """商业城这一套的颜色：档位直接就是定调的色阶，不按高度变。返回 270×(16×6)。"""
    out = np.zeros((270, 16 * 6, 4), np.uint8); out[..., 3] = 255
    s, g = RAMP[M["sky"]], RAMP[M["amber"]]
    for i in range(6):
        for v in range(16):
            out[:, i * 16 + v, :3] = g[7] if v == 15 else g[5] if v == 0 else s[min(11, max(0, v - 2))]
    for v in range(16):                                               # 路边的电杆、桥栏：最近，最暗，带一点酒红
        out[:, 80 + v, :3] = s[max(0, min(3, (v - 4) // 2))]
    return out


# ================================================================ 金楼

GOLD_C = 76                                                           # 中线在图里的 x


def gold(save):
    """商业城正中那座楼，隔着几条街看见的样子：石台基、两层柱廊、两级通高的竖线条楼身、灯笼层、盔顶、尖。
    墙是实的，窗在柱子之间；每一级檐口上站一排灯，往上照，所以每一段都是脚下亮、往上暗。"""
    c = K(2 * GOLD_C + 1, 200); C = GOLD_C; r = rng(41)

    def col(x0, x1, y0, y1, v, up=2.0):
        """一根柱子或一片墙：左边受光，右边背光。"""
        n = x1 - x0
        for i in range(n):
            u = (i + .5) / n
            d = (1.8 if i == 0 else .5 if u < .45 else 0 if u < .7 else -1.6) if n > 2 else (1.2 if i == 0 else -.8)
            for y in range(y0, y1):
                c.m[y, x0 + i] = M["gold"]; c.l[y, x0 + i] = v + d + up * math.floor((y - y0) / max(1, y1 - y0) * 6) / 5

    def panes(x0, x1, y0, y1, floor, on=.55):
        """一列窗：窗、窗下的金板，一层一层。亮的多，成片。"""
        lit = r.random() < on; y = y1
        while y > y0:
            t = max(y0, y - floor)
            if r.random() < .4: lit = r.random() < on
            c.rect(x0, t, x1, y, "gold", 1.4 + 1.2 * (y - y0) / (y1 - y0))
            c.rect(x0, t + 1, x1, t + 2, "gold", 3.4)
            if y - t > 4:                                             # 窗下那块金板比窗暗，窗才是一扇一扇竖着的
                c.rect(x0, t + 3, x1, y, "amber" if lit else "glass", 5.8 + (r.random() < .4) if lit else 2.4)
                if lit: c.rect(x0, t + 3, x1, t + 4, "amber", 3.4)
            y = t

    def ledge(hw, y, lamps=0, thick=4):
        """檐口：一道亮边、一道面、一道暗，底下压影子。上头站一排灯。"""
        a, b = C - hw - 2, C + hw + 3
        c.rect(a, y, b, y + 1, "gold", 10); c.rect(a, y + 1, b, y + thick - 1, "gold", 7); c.rect(a + 1, y + thick - 1, b - 1, y + thick, "gold", 3)
        c.shade(c.box(a + 2, y + thick, b - 2, y + thick + 2), -1.6)
        c.shade(c.box(b - 5, y, b, y + thick), -1.4)
        for i in range(lamps):
            x = round(C - hw + 1 + i * (2 * hw - 2) / (lamps - 1))
            c.rect(x - 1, y - 2, x + 2, y - 1, "amber", 10); c.rect(x, y - 1, x + 1, y, "gold", 6)

    def shaft(y0, y1, hw, plan, floor, v):
        """楼身：plan 从中线往外排 (从, 到, w 窗 / p 柱)。"""
        c.rect(C - hw, y0, C + hw + 1, y1, "gold", 2.4)
        for a, b, kind in plan:
            for s in (-1, 1):
                x0, x1 = (C + a, C + b) if s > 0 else (C - b + 1, C - a + 1)
                if kind == "w": panes(x0, x1, y0, y1, floor)
                else: col(x0, x1, y0, y1, v + (.4 if s < 0 else -.5))
        col(C - 1, C + 2, y0, y1, v)

    # 台基和两层柱廊
    for y0, y1, hw, n, v in ((106, 124, 46, 9, 4.6), (128, 140, 56, 11, 4.4), (145, 200, 68, 9, 4.6)):
        c.rect(C - hw, y0, C + hw + 1, y1, "gold", 2)
        gap = (2 * hw + 1 - 5) / (n - 1)
        for i in range(n - 1):
            x0, x1 = round(C - hw + i * gap + 5), round(C - hw + (i + 1) * gap)
            c.rect(x0, y0, x1, y1, "gold", 1.6)
            m = c.box(x0 + 1, y0 + 3, x1 - 1, y1); c.put(m, "amber", 5.2 + 1.6 * (c.yy > (y0 + y1) / 2)); c.rect(x0 + 1, y0 + 3, x1 - 1, y0 + 4, "amber", 3)
            q = (x0 + x1) // 2; c.rect(q, y0 + 3, q + 1, y1, "gold", 2.4)
            if y1 - y0 > 30: c.rect(x0 + 1, y0 + 14, x1 - 1, y0 + 15, "gold", 3)
        for i in range(n):
            x = round(C - hw + i * gap); col(x, x + 5, y0, y1, v - 1.6 * (i / (n - 1)) + .8, 1.2)
            c.rect(x - 1, y0, x + 6, y0 + 2, "gold", 7.5 - 1.4 * i / (n - 1))
    ledge(68, 140, 0, 5); ledge(56, 124, 12)
    # 楼身：下面一段宽，两边的塔矮一截；上面一段窄
    lower = ((2, 4, "w"), (4, 6, "p"), (6, 8, "w"), (8, 14, "p"), (14, 16, "w"), (16, 18, "p"), (18, 20, "w"), (20, 30, "p"))
    shaft(60, 104, 29, lower, 9, 4.4)
    for s in (-1, 1):                                                 # 矮的角塔：顶上两级
        x0 = C + 20 if s > 0 else C - 29
        c.m[56:66, x0 + (s > 0):x0 + 9 + (s > 0)] = 0
        c.rect(x0 + 3, 58, x0 + 7, 61, "gold", 8 if s < 0 else 6); c.rect(x0 + 1, 61, x0 + 9, 66, "gold", 6 if s < 0 else 4.4); c.rect(x0 + 1, 61, x0 + 9, 62, "gold", 9 if s < 0 else 7)
        c.rect(x0, 66, x0 + 10, 67, "gold", 10 if s < 0 else 8); c.shade(c.box(x0, 67, x0 + 10, 69), -1.4)
    ledge(46, 102, 9)
    upper = ((2, 4, "w"), (4, 6, "p"), (6, 8, "w"), (8, 13, "p"), (13, 15, "w"), (15, 21, "p"))
    shaft(37, 58, 20, upper, 7, 4.8); ledge(22, 57, 5, 3)
    # 灯笼层
    c.rect(C - 15, 27, C + 16, 36, "gold", 2)
    for i in range(5):
        x = C - 15 + i * 7; col(x, x + 3, 27, 35, 5.4 - .4 * i, 1)
        if i < 4: c.rect(x + 3, 29, x + 7, 35, "amber", 6.4); c.rect(x + 3, 29, x + 7, 30, "amber", 4); c.rect(x + 5, 29, x + 6, 35, "gold", 3)
    ledge(17, 34, 4, 3)
    for s in (-1, 1):
        x = C - 17 if s < 0 else C + 15
        c.rect(x, 24, x + 3, 27, "gold", 7 if s < 0 else 5); c.rect(x, 23, x + 3, 24, "gold", 10)
    # 盔顶：一片片竖着的棱，往中间越来越高，正中一扇拱窗
    for i in range(-12, 13):
        h = [22, 22, 21, 20, 19, 18, 17, 15, 14, 12, 11, 8, 5][abs(i)]
        rib = abs(i) % 3
        v = (7.4 if i < 0 else 5.4) - (1.8 if rib == 1 else 0) + (.8 if rib == 0 else 0) - max(0, i) * .12
        c.rect(C + i, 27 - h, C + i + 1, 27, "gold", v); c.rect(C + i, 27 - h, C + i + 1, 28 - h, "gold", min(10.4, v + 2.4))
    c.rect(C - 3, 12, C + 4, 26, "gold", 3); c.rect(C - 2, 11, C + 3, 12, "gold", 3); c.rect(C - 2, 13, C + 3, 25, "amber", 8); c.rect(C - 1, 12, C + 2, 13, "amber", 8)
    c.rect(C, 12, C + 1, 25, "gold", 5); c.rect(C - 2, 19, C + 3, 20, "gold", 5); c.rect(C - 14, 26, C + 15, 27, "gold", 9)
    c.rect(C - 1, 4, C + 2, 7, "gold", 7); c.rect(C - 1, 4, C, 7, "gold", 9)
    c.rect(C, 0, C + 1, 4, "gold", 9)
    a = c.rgba(); air = RAMP[M["sky"]][5]                              # 隔着霭：越往下越厚，三档，只掺一点
    for y0, y1, k in ((0, 96, .07), (96, 126, .16), (126, 200, .22)):
        m = a[y0:y1, :, 3] > 0; q = a[y0:y1][m].astype(float); q[:, :3] = q[:, :3] * (1 - k) + air * k; a[y0:y1][m] = q.astype(np.uint8)
    save(a, "gold")


# ================================================================ 站台

ARCH = [123 + 160 * i for i in range(5)]
PIER = [43 + 160 * i for i in range(6)]
SCONCE = [203, 523, 843]
HANG = [123, 443]
SLIT = 895                                                            # 最右头一扇窄拱窗，和站台里售票机上面那扇一样
SIGN = [(214, 21), (694, 21)]


def platform(save, people):
    """从车里看出去的商业城站台：一面淡蓝磨光石墙，一扇接一扇的大拱窗，窗里就是红的天。柱子、檐口、站牌和出了车门那一屏一样。"""
    p = st.Pic(); g = np.random.default_rng(21); B = st.box
    edge = [14, 43] + [q for a in ARCH for q in (a - 40, a, a + 40, a + 80)] + [SLIT - 16, SLIT + 16, 946]
    lamps = [(x, 71, 72, 30, 6.2) for x in SCONCE]
    st.marble(p, edge, [11, 32, 53, 75, 98], 4.8, g, lamps)
    st.marble(p, edge, [98, 126, 154, 182, 208], 4.2, g)
    for x in ARCH:
        st.window(p, x, 98, 68, 168, 24, (57,))
    st.window(p, SLIT, 68, 25, 132, 12, (68, 100)); st.moulding(p, SLIT - 30, SLIT + 31, 132, (12, 8, 5, 2)); p.shade(B(SLIT - 28, 136, 58, 4), -1.6)
    p.r(14, 166, 932, 42, st.MARBLE, 2.6); st.moulding(p, 14, 946, 164, (9, 6, 3, 1))
    st.moulding(p, 14, 946, 196, (9, 6, 3)); p.r(14, 206, 932, 2, st.MARBLE, .6)
    for i in range(0, 932, 40):                                       # 窗台下的石板，一块一块深浅不同
        p.shade(B(14 + i, 168, 39, 28), float(g.uniform(-.4, .9))); p.shade(B(53 + i, 168, 1, 28), -1.4); p.shade(B(54 + i, 168, 1, 28), 1.2)
    st.cornice(p, 10, 950)
    for x in SCONCE: st.sconce(p, x, 71)
    for x in PIER:
        if x not in SCONCE: st.pilaster(p, x - 7, 14, 11, 208)
    for x in (14, 934): st.pilaster(p, x, 12, 11, 208)                # 两头各收一根柱子
    # 地面：磨光石，一道铜的安全线，横缝越近越宽
    p.r(0, 208, 960, 62, st.STONE, 2.6); p.r(0, 208, 960, 1, st.STONE, 6); p.r(0, 209, 960, 2, st.STONE, 1.4)
    for y, v in ((214, 1.6), (221, 1.6)): p.r(0, y, 960, 1, st.STONE, v); p.r(0, y + 1, 960, 1, st.STONE, 3.6)
    for x in range(-20, 960, 48): p.line(x, 211, x - 14, 226, st.STONE, 1.6)
    for x in ARCH: p.shade(st.mask([(x - 34, 210), (x + 34, 210), (x + 48, 226), (x - 20, 226)]), 1.2); p.red[B(x - 50, 210, 100, 16)] = .35
    for x in SCONCE: p.shade(st.mask([(x - 14, 210), (x + 14, 210), (x + 22, 226), (x - 22, 226)]), 2); p.gold[B(x - 22, 210, 44, 16)] = .4
    p.r(0, 226, 960, 1, st.COPPER, 10); p.r(0, 227, 960, 1, st.COPPER, 6); p.r(0, 228, 960, 42, st.MARBLE, .6)
    for x in HANG: st.lamp(p, x)
    for x, y in SIGN: sign(p, x, y)
    a = np.zeros((270, 960, 3)); p.onto(a)
    a = np.dstack([a, np.where(p.m > 0, 255, 0)]).astype(np.uint8)
    for x, y in SIGN: number(a, "02", x + 3, y + 5)
    a[p.m == 0] = 0
    people(a)
    a[:208, :10] = 0; a[:208, 950:] = 0
    save(a, "stop_central")


def sign(p, x, y, w=138, h=25):
    """吊牌：铜框、深色瓷面、左边一格站号。和站台定调图同一块。"""
    C, F = st.COPPER, st.COOL
    for q in (x + 20, x + w - 23):
        p.r(q, 11, 3, y - 11, C, 5); p.r(q, 11, 1, y - 11, C, 9); p.r(q - 3, y - 3, 9, 3, C, 7); p.r(q - 3, y - 3, 9, 1, C, 12)
    p.r(x, y, w, h, C, 7); p.r(x, y, w, 1, C, 13); p.r(x, y, 1, h, C, 11); p.r(x, y + h - 1, w, 1, C, 2); p.r(x + w - 1, y, 1, h, C, 4)
    p.r(x + 2, y + 2, w - 4, h - 4, C, 3); p.r(x + 3, y + 3, w - 6, h - 6, F, 3)
    p.poly([(x + 60, y + 3), (x + 84, y + 3), (x + 70, y + h - 3), (x + 46, y + h - 3)], F, 3.9)
    p.r(x + 3, y + 3, w - 6, 1, F, 1); p.r(x + 25, y + 3, 1, h - 6, C, 8)


def number(a, s, x, y):
    import oscar_metro_art as art
    f = ImageFont.truetype(str(art.ROOT / "fonts/PixelFont_ui.ttf"), 14); im = Image.new("1", (22, 20)); d = ImageDraw.Draw(im); d.fontmode = "1"
    d.text(((22 - f.getlength(s)) // 2, 0), s, font=f, fill=1)
    m = np.asarray(im); a[y:y + 20, x:x + 22, :3][m] = (217, 168, 89)
