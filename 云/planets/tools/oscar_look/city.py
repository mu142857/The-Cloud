"""纸醉金迷的夜：天是这颗星球的黑，城市映上来的光晕是粉红的，越贴楼顶越金（作者：不要暗红）。结构照作者的 art/city。三屏共用
"night" 九档就是三边共用的色板，第几档就是第几格；"hull" 是远楼：近的是近黑的剪影，远的带一点暗红"""
import math, numpy as np
from .kit import K, rng
from .parts import xx, yy

def glow(R, bumps, H=(16, 40), base=.12):
    """光晕有多亮：每一列自己的高度和亮度，楼密的地方高、亮，楼疏的地方低。R：楼顶大概在哪一行"""
    X = np.arange(480.); d = np.full(480, base)
    for x, w, k in bumps: d += k * .8 * np.exp(-((X - x) / (w * 1.9)) ** 2)
    d = np.clip(d, 0, 1); return d, H[0] + (H[1] - H[0]) * d, np.full(480, float(R))
def rag(r, amp, w):
    """一条参差的边：几种长短的平台叠在一起"""
    o = np.zeros(480)
    for s, k in ((1, 1), (.45, .5), (.2, .3)):
        x = -int(r.integers(0, 9)); v = r.uniform(-1, 1)
        while x < 480: q = max(2, int(r.uniform(.4, 1.6) * w * s)); v = .4 * v + r.uniform(-1, 1); o[max(0, x):max(0, x + q)] += v * amp * k; x += q
    return o
def sky(c, R, bumps, seed=1, H=(16, 40)):
    """每往下一档的边都是自己的一条碎边；过了楼顶再往下，光又一档档收回去（楼缝里不能是一整块平红）"""
    d, h, r0 = glow(R, bumps, H); r = rng(seed); lv = np.zeros((270, 480)); top = 3.6 + 4.6 * d; r0 = r0 + rag(r, 3, 70)
    for k in range(1, 9): u = 1 - (k / top) ** .95; e = r0 - h * 1.25 * u + rag(r, 1.5 + 2.6 * (1 - k / 9), 46 - k * 3); lv[yy >= e[None]] = k
    for k in range(1, 6): lv -= yy >= (r0 + 6 + k * 13 + rag(r, 3, 40))[None]
    for i in range(16):                                                     # 边上飘着的几丝，亮一档
        x = r.uniform(0, 470); j = int(np.clip(x, 0, 479)); y = r0[j] - h[j] * r.uniform(.15, 1.15); w = r.uniform(12, 46)
        if d[j] > .25: s = c_line(x, y, w, r); lv[s] += 1
    c.put(c.box(0, 0, 480, 270), "night", np.clip(lv, 0, 8)); return lv
def c_line(x, y, w, r):
    a = np.zeros((270, 480), bool); y = int(y)
    if 1 < y < 268: a[y, max(0, int(x)):max(0, int(x + w))] = True; a[y + 1, max(0, int(x + w * .2)):max(0, int(x + w * .7))] = True
    return a
def cloud(c, x, y, w, h, seed, lit=1.0, g=0.0, side=0):
    """低云：前后几缕叠着，上头融进黑天，底边一层层亮起来。side：金楼在哪边（1 右、-1 左），越靠近它越金"""
    r = rng(seed, x); rows = int(h)
    for part in range(3):                                                   # 三缕，一缕比一缕低一点、短一点
        px = x + w * (0, .3, .1)[part] + r.uniform(-4, 4); pw = w * (.8, .7, .5)[part]; py = y + (0, .42, .78)[part] * h; ph = h * (.75, .6, .4)[part]
        q = (xx - px) / pw; k = np.clip(np.sin(np.pi * np.clip(q, 0, 1)), 0, 1) ** .7; bot = py + rag(r, 1, 18)[None] * .8; top = bot - ph * k * (.75 + .25 * np.sin(q * 11 + part)) + rag(r, 1.2, 10)[None] * .7
        near = np.clip(1.15 - np.abs((x + (w if side > 0 else 0)) - xx) / w, 0, 1) if side else .7; b = (yy > top) & (yy <= bot) & (q > 0) & (q < 1) & (c.m == 2); u = np.clip((bot - yy) / np.maximum(1, bot - top), 0, 1)     # 0 是云底
        v = 1 + np.floor((1 - u) ** 1.5 * (4.2 * lit * near * k + 1)); c.l[b] = np.maximum(np.minimum(c.l, 2), v)[b] if part else v[b]
        if g: s = b & (v >= 3); c.g[s] = g * near[s]

def block(c, x, y0, w, y1, l, seed, win=(2, 3, 2, 3), groups=2, glow=5.4, rim=1.0, crown=False):
    """一栋金融楼：一级级退台、竖线条、窗一列列。亮着的窗成组，一栋一两组，其余黑着。rim：朝着光晕那几条棱亮多少"""
    r = rng(seed, x, w); ww, wh, gx, gy = win; n = int(r.integers(1, 4)); m = "hull"; parts = []
    for i in range(n, -1, -1): q = w * (1 - i * .2) if n else w; dy = (n - i) * r.uniform(12, 26) * (w / 60); parts.append((x + (w - q) / 2, y0 + (0 if i == n else dy), q))
    for i, (a, t, q) in enumerate(parts):
        a, t, q = round(a), round(t), round(q); c.rect(a, t, a + q, y1, m, l); c.rect(a, t, a + max(1, q // 16), y1, m, l + rim * .6); c.rect(a + q - max(2, q // 6), t, a + q, y1, m, l - .7); c.rect(a - 1, t, a + q + 1, t + 1, m, l + rim)
        if crown and i == 0: c.rect(a + 3, t + 1, a + q - 3, t + 2, "amber", glow - 1.4)
    a0, q0 = round(x), round(w); pitch = ww + gx; k = (q0 - 6) // pitch; ox = a0 + (q0 - (k * pitch - gx)) // 2; fl = wh + gy; rows = int((y1 - y0) // fl) + 1; lit = np.zeros((max(1, k), rows + 1), bool)
    for _ in range(groups): i, j = int(r.integers(0, max(1, k - 2))), int(r.integers(2, max(3, min(rows, 17)))); p, q = int(r.integers(2, 5)), int(r.integers(1, 4)); lit[i:i + p, j:j + q] |= r.random(lit[i:i + p, j:j + q].shape) < .82
    for i in range(k):
        X = ox + i * pitch; T = min((p[1] for p in parts if round(p[0]) + 2 <= X and X + ww <= round(p[0]) + round(p[2]) - 2), default=y1) + 6
        if i % 2 == 0 or ww > 2: c.rect(X, T, X + ww, y1, m, l - .8)              # 黑着的窗连成一道竖槽，不一格格画，免得满墙点阵
        for j in range(rows):
            Y = round(y0 + j * fl)
            if T <= Y < y1 and lit[i, j]: c.rect(X, Y, X + ww, Y + wh, "amber", glow - (r.random() < .3) * 1.3)
    a, t, q = parts[0]; a, t, q = round(a), round(t), round(q); cx = a + q // 2; z = r.random()
    if z < .42: h = w * r.uniform(.3, .6); c.poly([(cx - q * .22, t), (cx + q * .22, t), (cx + 1, t - h * .55), (cx, t - h * .55)], m, l); c.line([(cx - q * .22, t), (cx, t - h * .55)], m, l + rim); c.rect(cx, t - h, cx + 1, t - h * .5, m, l + rim * .6)
    elif z < .62: c.oval(cx, t, q * .28, q * .24, m, l); c.shade(c.disc(cx - 1, t - 1, q * .28, q * .24) & ~c.disc(cx + 1, t + 1, q * .28, q * .24) & c.box(0, 0, 480, t), rim * .8); c.rect(cx, t - q * .5, cx + 1, t - q * .2, m, l)

def haze(c, y, h, d, dens, seed):
    """楼缝里从街上漫上来的红光：下头厚，楼密的地方厚"""
    g = rng(seed, 3)
    for i in range(4):
        x = 0; e = np.zeros(480)
        while x < 480: w = int(g.integers(12, 60)); e[x:x + w] = y + h * i / 4 + g.uniform(-4, 4); x += w
        c.shade(yy >= (e + (1 - dens) * h * .7)[None], d / 4)

def district(R=100, seed=1, bumps=(), far=(-8, 34), mid=(6, 60), near=None, tall=(), tower=None, clouds=(), H=(16, 40), hz=1.0):
    """整片夜里的金融区。R：最密处的楼顶在哪一行；bumps：哪里楼密 (x, 宽, 多亮)；tower：金楼站的地方 (x0, x1)，它背后不垫红、也不堆楼"""
    c = K(); sky(c, R, bumps, seed, H); r = rng(seed, 9); d = glow(R, bumps, H)[0]
    assert c.m[0, 0] == 2
    for q in clouds: cloud(c, *q)
    for (lo, hi), l, w, win, gl, gap, f, rim, grp in ((far, 3.0, (20, 40), (1, 2, 2, 2), 6.2, (-4, 6), 1.9, 1.2, 6), (mid, 1.7, (32, 58), (2, 3, 2, 3), 6.8, (0, 26), 1.5, 1.6, 6)) + (((near, 1, (56, 92), (3, 5, 3, 4), 7, (8, 50), .9, 1.3, 6),) if near else ()):
        t = K(); x = -r.uniform(0, 30); i = 0
        for q in tall if l == 1.7 else (): block(t, q[0], q[1], q[2], 270, q[3], q[4], win, 9, gl, 1.6, True)
        while x < 480:
            q = int(r.uniform(*w)); k = d[int(np.clip(x + q / 2, 0, 479))]; y = R + lo + (hi - lo) * r.random() * .6 + (1 - k) * (hi - lo) * .6                # 楼疏的地方矮下去
            if tower and x + q > tower[0] and x < tower[1]: y = max(y, R + 60)
            block(t, int(x), int(y), q, 270, l + r.uniform(-.2, .2), seed * 7 + i * 3 + int(l * 10), win, grp, gl, rim, r.random() < .25); x += q + r.uniform(*gap); i += 1
        haze(t, R + 34, 120, f * hz, d, seed + int(l)); c.over(t)
    return c
