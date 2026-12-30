"""高窗外头：这颗星的黑天、几颗星、压得很低的楼，一条高架线从楼间过。以后拆成 天 / 远 / 中 三层，速度固定，越远越慢"""
import math, numpy as np
from .kit import *
def towers(c, x0, x1, base, lo, hi, m, l, seed, lit=.1, rim=1.0, win="lamp"):
    r = rng(seed, 3); x = x0
    while x < x1:
        w = int(r.integers(13, 30)); h = int(r.uniform(lo, hi)); t = base - h; c.rect(x, t, x + w, base, m, l); c.rect(x, t, x + 1, base, m, l + rim * .7); c.rect(x, t, x + w, t + 1, m, l + rim); k = r.random()
        if k < .3: a = w // 4; c.rect(x + a, t - 7, x + w - a, t, m, l); c.rect(x + a, t - 7, x + w - a, t - 6, m, l + rim); c.rect(x + w // 2, t - 15, x + w // 2 + 1, t - 7, m, l + rim * .5)
        elif k < .5: c.rect(x + 3, t - 5, x + 10, t, m, l); c.rect(x + 3, t - 5, x + 10, t - 4, m, l + rim * .8); c.rect(x + 4, t - 7, x + 9, t - 5, m, l)
        c.rect(x + w - 3, t + 1, x + w, base, m, l - .8)
        for yy in range(t + 5, base - 3, 6):
            for xx in range(x + 3, x + w - 4, 5):
                q = r.random()
                if q < lit: c.rect(xx, yy, xx + 2, yy + 2, win, 4.6 + (q < lit * .3) * 1.6, 0)
                elif q < .5: c.rect(xx, yy, xx + 2, yy + 2, m, l - .7)
        x += w + int(r.integers(-3, 5))
def sky(w=480, h=270, hor=150, seed=1, train=True, city=True):
    c = K(w, h); c.rect(0, 0, w, h, "night", 1); r = rng(seed); n = noise(h, w, 60, 7, seed + 2) + noise(h, w, 19, 4, seed + 5) * .5; g = np.clip((c.Y - (hor - 92) + noise(h, w, 66, 34, seed + 9) * 11 + noise(h, w, 17, 9, seed + 10) * 2.5) / 92, 0, 1); c.l += np.floor(g ** 1.5 * 6 + .3); b = (n - np.clip((44 - c.Y) / 26, 0, 1) > .34) & (c.Y < hor - 8 + noise(h, w, 40, 9, seed + 11) * 5); c.l[b] += 1.2; c.l[b & ~np.roll(b, 1, 0)] += 1
    for i in range(int(w * .22)): x, y = int(r.uniform(0, w)), int(r.uniform(0, 1) ** 1.3 * (hor - 40)); v = r.random(); (not b[y, x]) and c.rect(x, y, x + 1, y + 1, "night", 11 if v > .85 else 8 if v > .5 else 6)
    if not city: return c
    towers(c, -4, w, hor + 30, 58, 92, "far", 5.6, seed + 7, .03, 1); f = noise(h, w, 50, 9, seed + 8); c.shade(c.Y > hor - 14 + f * 6, .7)
    towers(c, -8, w, hor + 34, 38, 70, "far", 3.2, seed + 12, .08, 1.6)
    if train:
        y = hor - 12; c.rect(0, y, w, y + 2, "far", 5); c.rect(0, y + 2, w, y + 5, "far", 1); [c.rect(x, y + 5, x + 3, hor + 40, "far", 1.2) for x in range(12, w, 46)]
        for k in range(3): x = 232 + k * 31; c.rect(x, y - 8, x + 29, y, "far", 1.2); c.rect(x, y - 8, x + 29, y - 7, "far", 4); [c.rect(x + 3 + i * 8, y - 6, x + 10 + i * 8, y - 3, "lamp", 5.4 + (i + k) % 2, 0) for i in range(3)]
    c.shade(c.Y > hor + 4 + f * 5, .8); return c
def far_layers(w, hor, seed, x):
    """高窗外头拆成两层：天和星（倍率 .05），楼和高架线（.15）。x 是列车停在哪儿"""
    s = sky(w, 270, hor, seed, False, False); c = K(w, 270); towers(c, -4, w, hor + 30, 58, 92, "far", 5.6, seed + 7, .03, 1); f = noise(270, w, 50, 9, seed + 8); c.shade(c.Y > hor - 14 + f * 6, .7); towers(c, -8, w, hor + 34, 38, 70, "far", 3.2, seed + 12, .08, 1.6); train_(c, hor, x); c.shade(c.Y > hor + 4 + f * 5, .8); return s, c
def train_(c, hor, x0):
    y = hor - 12; w = c.w; c.rect(0, y, w, y + 2, "far", 5); c.rect(0, y + 2, w, y + 5, "far", 1); [c.rect(x, y + 5, x + 3, hor + 40, "far", 1.2) for x in range(12, w, 46)]
    for k in range(3): x = x0 + k * 31; c.rect(x, y - 8, x + 29, y, "far", 1.2); c.rect(x, y - 8, x + 29, y - 7, "far", 4); [c.rect(x + 3 + i * 8, y - 6, x + 10 + i * 8, y - 3, "lamp", 5.4 + (i + k) % 2, 0) for i in range(3)]
def window(c, x0, x1, y0, y1, s, cols=3, rows=(), sx=0, l=3.6):
    """高窗：凿进墙里的绿石洞口、铜框、细窗棂，窗台往外挑。s 是外头那张图"""
    c.rect(x0 - 6, y0, x1 + 6, y1 + 3, "stone", l); c.rect(x0 - 6, y0, x0 - 5, y1, "stone", l + 1.2); c.nx[max(0, y0):y1, max(0, x0 - 6)] = -.8; c.rect(x1 + 5, y0, x1 + 6, y1, "stone", l - 1.4); c.rect(x0 - 2, y0, x1 + 2, y1, "stone", l - 2.2); c.rect(x1, y0, x1 + 2, y1, "stone", l - .4)
    a = c.box(x0, y0, x1, y1)
    for n in ("m", "l", "q", "a"): v = getattr(s, n); v = np.roll(v, sx, 1); getattr(c, n)[a] = v[a]
    c.k[a] = 0; w = x1 - x0; c.rect(x0, y0, x0 + 2, y1, "brass", 2.6); c.rect(x1 - 2, y0, x1, y1, "brass", 2)
    for i in range(1, cols): x = x0 + round(w * i / cols); c.rect(x - 1, y0, x + 1, y1, "brass", 2.2); c.rect(x - 1, y0, x, y1, "brass", 3.4)
    for y in rows: c.rect(x0, y, x1, y + 2, "brass", 2.2); c.rect(x0, y, x1, y + 1, "brass", 3.6)
    g = (((c.X + c.Y * .8) % 97) < 9) & a & (c.k == 0) & np.isin(c.m, [M["night"], M["far"]]); c.l[g] += .8                                              # 玻璃上一道斜的反光
    c.rect(x0 - 9, y1, x1 + 9, y1 + 3, "stone", l + 1.4); c.ny[y1:y1 + 1, max(0, x0 - 9):x1 + 9] = -1; c.rect(x0 - 7, y1 + 3, x1 + 7, y1 + 6, "stone", l - .4); c.shade(c.box(x0 - 7, y1 + 6, x1 + 7, y1 + 11), -1)
