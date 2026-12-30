"""构件：瓷砖墙、绿石、铜线脚、柱子、楼板、灯。全是正面，不画侧墙。"""
import math, numpy as np
from .kit import K, M, rng, noise, words
def tiles(c, x0, y0, x1, y1, l=3.4, tw=15, th=10, seed=0, m="tile", fall=(.5, -.7), worn=0, hole=None, calm=0.):
    """用旧了的瓷砖。每块是一个整面：深浅差一点，光按砖心算，所以光走过去是一块块暗下来的。
    砖缝成片地有、成片地没有：有的那片每块砖四条边都齐，没有的那片是一整面，不留半截线"""
    r = rng(seed, x0, y0); H = max(1, y1 - y0); c.put(c.box(x0, y0, x1, y1), m, l); tone = noise(c.h, c.w, 90, 60, seed + 3) * .42; quiet = noise(c.h, c.w, 74, 38, seed + 9); nx, ny = -(-(x1 - x0) // tw), -(-(y1 - y0) // th)
    at = lambda i, j: (min(c.h - 1, max(0, int(y0 + j * th + th / 2))), min(c.w - 1, max(0, int(x0 + i * tw + tw / 2)))); S = np.array([[quiet[at(i, j)] > calm for i in range(nx + 1)] for j in range(ny + 1)])
    for _ in range(2): n = sum(np.pad(S, 1, "edge")[1 + a:S.shape[0] + 1 + a, 1 + b:S.shape[1] + 1 + b].astype(int) for a in (-1, 0, 1) for b in (-1, 0, 1)); S = n > 4      # 孤零零一两块有缝的并进旁边
    for j in range(ny):
        for i in range(nx):
            x, y = x0 + i * tw, y0 + j * th; a, b, p, q = max(0, x), max(0, y), min(c.w, x + tw, x1), min(c.h, y + th, y1); w = r.random(); g = r.normal(0, .08); ux, uy = r.uniform(-3, 3), r.uniform(-2, 2)
            if p <= a or q <= b: continue
            s = (slice(b, q), slice(a, p)); k = l + fall[0] + (fall[1] - fall[0]) * (y - y0) / H + tone[at(i, j)] + g + (.4 if w > .965 else -.42 if w < .025 else 0); c.l[s] = k; c.cx[s] = x + tw / 2 + ux; c.cy[s] = y + th / 2 + uy
            if q == y + th and (S[j, i] or S[j + 1, i]): c.j[q - 1, a:p] = 1
            if p == x + tw and (S[j, i] or S[j, i + 1]): c.j[b:q, p - 1] = 1
            if w < worn and p - a > 12:                                     # 崩了一角，露出底下的灰
                z = int(r.integers(3, 6)); t = r.random() < .5
                for v in range(z): e = z - v; (c.l.__setitem__((slice(q - 1 - v, q - v), slice(a, a + e)), k - 1.7) if t else c.l.__setitem__((slice(b + v, b + v + 1), slice(p - e, p)), k - 1.7))
def stain(c, x, y, n, w=3, seed=0, d=-.8, only="tile"):
    """从钉子、檐口往下淌的水渍：上宽下窄，边上不齐"""
    r = rng(seed, x, y); a = np.zeros((c.h, c.w), bool); X = float(x)
    for i in range(n):
        k = max(1, round(w * (1 - i / n) ** .7)); X += r.choice((-.3, 0, 0, .3)); yy = int(y + i)
        if 0 <= yy < c.h: a[yy, max(0, int(X - k / 2)):max(0, int(X - k / 2) + k)] = True
    c.shade(a, d, only)
def slabs(c, x0, y0, x1, y1, l=3.2, sw=44, sh=22, seed=0, m="stone", vein=.5, fall=(.3, -.5), rough=1.0):
    """磨过的绿石板：大块，慢变的深浅，几条石纹，板边吃光"""
    r = rng(seed, x0, y0); c.put(c.box(x0, y0, x1, y1), m, l); n = noise(c.h, c.w, 26, 9, seed + 1) * .5 + noise(c.h, c.w, 7, 4, seed + 2) * .32; n = n * rough; H = max(1, y1 - y0); row = 0; y = y0
    while y < y1:
        x = x0 - (int(sw * .45) if row % 2 else 0)
        while x < x1:
            w = int(sw * r.uniform(.8, 1.25)); a, b, p, q = max(0, x, x0), max(0, y, y0), min(c.w, x + w, x1), min(c.h, y + sh, y1)
            if p > a and q > b:
                s = (slice(b, q), slice(a, p)); c.l[s] = l + fall[0] + (fall[1] - fall[0]) * (y - y0) / H + r.uniform(-.3, .3) + n[s]; c.cx[s] = np.floor((c.X[s] - x) / 9) * 9 + x + 4; c.cy[s] = np.floor((c.Y[s] - y) / 8) * 8 + y + 4; c.ny[b, a:p] = -.9; c.nx[b:q, a:a + 1] = -.6; c.l[q - 1:q, a:p] -= 1; c.l[b:q, p - 1:p] -= .9
                if r.random() < vein and w > 20:
                    X = a + r.uniform(4, w * .6); k = r.uniform(.4, 1.3)
                    for yy in range(b + 1, q - 1):
                        X += k + r.uniform(-.5, .5)
                        if a < X < p - 1: c.l[yy, int(X)] += .9
            x += w
        y += sh; row += 1
def mould(c, x0, x1, y, rows, m="stone", cast=5):
    """线脚。rows = [(厚, 亮, 往外挑几格)]；顶面吃光，底下压暗，再往墙上投影"""
    t = y
    for h, l, o in rows:
        b = c.rect(x0 - o, t, x1 + o, t + h, m, l); c.ny[max(0, t):t + 1, max(0, x0 - o):x1 + o] = -1; c.l[max(0, t):t + 1, max(0, x0 - o):x1 + o] += .9
        if h > 2: c.ny[t + h - 1:t + h, max(0, x0 - o):x1 + o] = .8; c.l[t + h - 1:t + h, max(0, x0 - o):x1 + o] -= .9
        t += h
    if cast: c.shade(c.box(x0, t, x1, t + cast), -.8); c.shade(c.box(x0, t, x1, t + max(1, cast // 2)), -.7)
    return t
def column(c, x, y0, y1, w, l=3.4, m="stone", cap=True, base=True, band=()):
    """圆柱：按弯面分成一条条，朝哪边的光都吃得对"""
    h = w / 2; b = c.box(x - h, y0, x + h, y1); t = np.clip((c.X - x) / h, -1, 1); st = np.round(t * 4) / 4; n = noise(c.h, c.w, 3, 40, int(x)) * .3; c.put(b, m, l + n); c.nx[b] = (st * .95)[b]; c.shade(b & (np.abs(t) > .86), -.7); c.cy[b] = (np.floor(c.Y / 14) * 14 + 7)[b]
    for i in range(int(y0) + 44, int(y1) - 20, 52): c.shade(c.box(x - h, i, x + h, i + 1), -.8); c.ny[i + 1:i + 2, max(0, int(x - h)):int(x + h)] = -.7
    for y in band: ring(c, x, y, w + 4, 5)
    if cap:
        for k, (d, H, q) in enumerate(((7, 4, .8), (5, 3, .2), (2, 5, -.2))): y = y0 + (0, 4, 7)[k]; ring(c, x, y, w + d * 2, H, "brass" if k == 1 else m, l + q)
        c.shade(c.box(x - h, y0 + 12, x + h, y0 + 18), -1)
    if base:
        for d, H, a in ((2, 4, 12), (4, 3, 8), (6, 5, 5)): ring(c, x, y1 - a, w + d * 2, H, m, l + .2)
def ring(c, x, y, w, h, m="brass", l=4):
    b = c.box(x - w / 2, y, x + w / 2, y + h); t = np.round(np.clip((c.X - x) / (w / 2), -1, 1) * 4) / 4; c.put(b, m, l); c.nx[b] = (t * .9)[b]; c.ny[max(0, int(y)):int(y) + 1, max(0, int(x - w / 2)):int(x + w / 2)] = -.9; c.l[b & (c.Y > y + h - 1)] -= 1.2; c.shade(c.box(x - w / 2 + 1, y + h, x + w / 2 - 1, y + h + 2), -.9)
def rivets(c, xs, y, m="brass", l=6):
    for x in xs: c.rect(x, y, x + 2, y + 2, m, l - 1.2); c.rect(x, y, x + 1, y + 1, m, l + 1.4)
def ledge(c, x0, x1, y, D=7, l=4, m="stone", under=10):
    """一层楼面的前沿：磨亮的地皮、铜边、下头的厚度"""
    c.rect(x0, y, x1, y + 2, m, l + 1.6); c.ny[max(0, y):y + 2, max(0, x0):x1] = -1; c.rect(x0, y + 2, x1, y + 3, "brass", 4.6); slabs(c, x0, y + 3, x1, y + 3 + D, l - .6, 58, D, int(x0 + y), m); c.rect(x0, y + 3 + D, x1, y + 3 + D + under, m, l - 2.2); c.shade(c.box(x0, y + 3 + D, x1, y + 5 + D), -.8)
def lamp(c, x, y, r=5, on=True, drop=0):
    """奶白的球灯：铜帽、玻璃球。亮的时候也只是一小团"""
    if drop: c.line([(x, y - r - drop), (x, y - r)], "iron", 2.4)
    c.rect(x - 2, y - r - 3, x + 3, y - r + 1, "brass", 5); b = c.disc(x + .5, y + .5, r, r)
    if on: c.put(b, "lamp", 9.6, 0); c.put(b & ~c.disc(x - .5, y - 1, r * .8, r * .78), "lamp", 7.6, 0); c.put(c.disc(x - .5, y - 1, r * .42, r * .42), "lamp", 11, 0)
    else: c.round(b, "glass", 4.4, 2); c.rect(x - 2, y - 2, x, y - 1, "glass", 9)
def rail(c, x0, x1, y, h=20, gap=9, l=4.4, m="brass"):
    """栏杆：圆扶手、细立杆，立杆都接到楼面"""
    for x in range(int(x0), int(x1) + 1, gap): c.rect(x, y - h, x + 1, y, m, l - 1.4)
    c.rect(x0, y - h - 2, x1 + 1, y - h, m, l + .8); c.ny[max(0, y - h - 2), max(0, int(x0)):int(x1) + 1] = -1; c.rect(x0, y - 4, x1 + 1, y - 3, m, l - .8)
def steps(c, x0, y0, n, dx, dy, y1, l=3.8, m="stone", face=1):
    """台阶：踏面亮一条，踢面暗。face=1 往右下，-1 往左下"""
    for i in range(n):
        x = x0 + i * dx * face; y = y0 + i * dy; a, b = (x, x + dx) if face > 0 else (x - dx, x); slabs(c, a, y, b, y1, l - .8 - i * .03, 60, 40, i + int(x0), m, .2, (0, 0)); c.l[max(0, y):y1, max(0, b - 1):b] += .5; c.rect(a, y, b, y + 2, m, l + 1.2); c.ny[max(0, y):y + 2, max(0, a):b] = -1; c.rect(a, y + 2, b, y + 3, m, l - 1.8); e = b - 1 if face > 0 else a; c.rect(e, y + 2, e + 1, min(y1, y + dy + 2), m, l - 1.6)
def clear(c, x0, y0, x1, y1, tw=15, th=10):
    """写字的那几块砖不留缝，免得缝和笔画搅在一起。按整块砖收，边上的缝还是齐的"""
    c.j[y0 // th * th:-(-y1 // th) * th - 1, x0 // tw * tw:-(-x1 // tw) * tw - 1] = 0
