"""里头的墙。照《云》里作者认可的石墙画（小奥斯卡 cloud.md 四、质感）：
大墙面是几道竖着的受光面，交界弯着走，朝光那侧贴一道断断续续的亮唇；面里只有两三格一团的小色团和往下淌的淡水痕，几乎看不见缝。
石块只在墙角、洞口边、柱脚露一片，大小不一、边是歪的。不铺砖。明暗按半档走，比 kit 细一倍。"""
import numpy as np
from PIL import Image
from oscar_terminal.kit import K, M, N, NAMES, noise, rng, words, rgb
def image(c, R):
    """和 K.image 一样，只是石头的明暗多分一倍的档，相邻两档差得小，墙才不会一块一块跳"""
    st = c.m == M["stone"]; l = np.where(st, np.floor(c.l * 2 + .5) / 2, np.floor(c.l + .5)) - c.j; l = np.clip(l, 0, N - 1); lo = np.floor(l).astype(int); hi = np.minimum(lo + 1, N - 1); f = (l - lo)[..., None]
    q = R[c.m, lo] * (1 - f) + R[c.m, hi] * f
    for t, n in ((c.q, "warp"), (c.a, "lamp")): k = np.clip(np.floor(t * 6 + .5) / 6, 0, .85)[..., None]; q = q * (1 - k) + (R[M[n], lo] * (1 - f) + R[M[n], hi] * f) * k
    return Image.fromarray(np.dstack([np.floor(rgb(q) + .5), (c.m > 0) * 255.]).astype(np.uint8))
def grain(c, b, seed, k=1.0):
    """小色团和竖水痕。疏密跟着一层慢变化走，有的地方干净，有的地方脏"""
    h, w = c.h, c.w; d = noise(h, w, 46, 38, seed + 1); n = noise(h, w, 2.6, 2.0, seed + 2); v = noise(h, w, 2.4, 34, seed + 3); e = noise(h, w, 30, 52, seed + 4); u = np.zeros((h, w)); u[n > .80 - np.clip(d, 0, 1) * .5] = .5; u[n < -.80 + np.clip(-d, 0, 1) * .5] = -.5; u[v < -.56 - e * .55] -= .4; u[v > .74 - e * .3] += .3; c.l[b] += (u * k)[b]
def face(c, x0, y0, x1, y1, l, seed=0, w=46, tilt=.34, fall=(-.5, .2), k=1.0):
    """一面大墙。fall：顶上、脚下各加多少"""
    r = rng(seed, x0, 5); b = c.put(c.box(x0, y0, x1, y1), "stone", l); X, Y = np.arange(c.w), np.arange(c.h); big = noise(c.h, c.w, 88, 70, seed + 9); xs, x = [], x0 - int(r.integers(0, w // 2))
    while x < x1 + w: xs.append(x); x += int(w * r.uniform(.6, 1.45))
    E = []
    for i, x in enumerate(xs):                                                                      # 交界线：慢慢晃，偶尔拐一下
        z = noise(c.h, 3, 9, 27, seed * 31 + i)[:, 1] * 9 + noise(c.h, 3, 9, 8, seed * 37 + i)[:, 1] * 2.4; E.append(np.round(x + z))
    g = np.zeros((c.h, c.w), int)
    for e in E: g += c.X >= e[:, None]
    t = np.array([r.uniform(-1, 1) for _ in range(len(xs) + 2)]); t = np.where(np.arange(len(t)) % 2, np.abs(t), -np.abs(t)); c.nx[b] = (t[g] * tilt)[b]; c.l[b] += (big * .3 + t[g] * .34 + fall[0] + (fall[1] - fall[0]) * np.clip((Y[:, None] - y0) / max(1, y1 - y0), 0, 1))[b]
    for i, e in enumerate(E):
        m = noise(c.h, 3, 9, 15, seed * 41 + i)[:, 1]
        for y in range(max(0, y0), min(c.h, y1)):
            q = int(e[y])
            if x0 < q < x1 - 1 and m[y] > -.12: c.l[y, q] += .5; c.l[y, q - 1] -= .35
    wx, wy = noise(c.h, c.w, 21, 27, seed + 11), noise(c.h, c.w, 24, 19, seed + 12); c.cx[b] += (wx * 13)[b]; c.cy[b] += (wy * 13)[b]; grain(c, b, seed, k); return b
def patch(c, p, seed): return c.blob(p) & (noise(c.h, c.w, 5, 4, seed) > -.86)
def rubble(c, b, seed=0, w=21, h=12, l=.1):
    """抹灰掉了，露出底下的石块：大小不一，边是歪的，有几块并成一整块。灰皮有厚度，上沿往里投一道影"""
    b = b & (c.m == M["stone"])
    if not b.any(): return
    r = rng(seed, 8); P = []; ys, xs = np.nonzero(b); y = ys.min() - h; j = 0
    while y < ys.max() + h * 2:
        x = xs.min() - w + (w // 2 if j % 2 else 0); hh = h * r.uniform(.8, 1.25)
        while x < xs.max() + w * 2: P.append((x + r.uniform(-.24, .24) * w, y + r.uniform(-.2, .2) * h, len(P))); x += w * r.uniform(.7, 1.4)
        y += hh; j += 1
    P = [(x, y, (P[i - 1][2] if i and r.random() < .16 else k)) for i, (x, y, k) in enumerate(P)]; Q = np.array(P); d = np.stack([((c.X - x) / w) ** 2 + ((c.Y - y) / h) ** 2 for x, y, _ in P]); o = d.argmin(0); g = Q[o, 2].astype(int); lev = {k: r.choice((-.35, 0, .1, .5)) for k in set(g[b])}
    v = np.zeros((c.h, c.w)); s = np.zeros((c.h, c.w), bool)
    for k in lev: v[g == k] = lev[k]
    s[:-1] |= g[:-1] != g[1:]; s[:, :-1] |= g[:, :-1] != g[:, 1:]; top = np.zeros_like(s); top[1:] = s[:-1] & ~s[1:]; c.nx[b] *= .3; c.l[b] += (v + l + .15)[b]; gone = noise(c.h, c.w, 13, 9, seed + 4) < -.42
    c.l[b & s & ~gone] -= .7; c.l[b & top & ~gone] += .4; up = np.zeros_like(b); up[1:] = b[1:] & ~b[:-1]; up2 = np.zeros_like(b); up2[1:] = up[:-1] & b[1:]; dn = np.zeros_like(b); dn[1:] = ~b[1:] & b[:-1]
    c.l[up] -= .8; c.l[up2] -= .4; c.l[dn & (c.m == M["stone"])] += .5
def soften(c, r=11, k=.8, skip=None):
    """打完光再走一遍：哪一块都不许比身边一圈的平均暗过 k 档。墙上就不会有黑窟窿，柱子背光那条边也不会压成黑线"""
    b = (c.m == M["stone"]).astype(float); f = lambda a: _box(_box(a, r, 0), r, 1); a = f(c.l * b) / np.maximum(f(b), 1e-3); q = b > 0
    if skip is not None: q &= ~skip
    c.l[q] = np.maximum(c.l[q], (a - k)[q])
def _box(a, r, ax):
    p = np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in (0, 1)], mode="edge").cumsum(ax); n = a.shape[ax]; t = lambda i, j: np.take(p, range(i, j), ax); return (t(2 * r + 1, 2 * r + 1 + n) - t(0, n)) / (2 * r + 1)
def crack(c, p, seed=0, twig=()):
    """一条细裂缝：连着的，歪着走，右边贴一点亮。twig：从第几段岔出去，岔到哪"""
    r = rng(seed, 3)
    def go(a, b_):
        n = max(2, int(max(abs(b_[0] - a[0]), abs(b_[1] - a[1])) / 5)); q = [a] + [(a[0] + (b_[0] - a[0]) * i / n + r.uniform(-1.8, 1.8), a[1] + (b_[1] - a[1]) * i / n) for i in range(1, n)] + [b_]; m = c.path(q) & (c.m == M["stone"]); s = np.zeros_like(m); s[:, 1:] = m[:, :-1]; c.l[m] -= 1.0; c.l[s & ~m & (c.m == M["stone"])] += .4
    for a, b_ in zip(p, p[1:]): go(a, b_)
    for i, e in twig: go(p[i], e)
def seep(c, x, y, n, w=6, seed=0, k=.6):
    """渗出来的水：一条舌头，越往下越窄，两边洇开的边比中间浅。起头那里有几点霉"""
    r = rng(seed, x); z = noise(n + 2, 3, 9, 11, seed)[:, 1] * 2.2
    for i in range(n):
        t = i / n; a = w * (.55 + .45 * np.sin(min(1, t * 3) * 1.57)) * (1 - t ** 1.6 * .85); q = x + z[i]; m = c.box(round(q - a), y + i, round(q + a) + 1, y + i + 1) & (c.m == M["stone"]); c.l[m] -= k * (1 - t * .5)
        if a > 2.4: c.l[c.box(round(q - a) - 1, y + i, round(q - a), y + i + 1) & (c.m == M["stone"])] += .3
    for _ in range(int(w * 1.4)): u, v = r.uniform(-w, w), abs(r.normal(0, 4)); c.l[c.disc(x + u, y + v, r.uniform(.9, 2.1), r.uniform(.8, 1.4)) & (c.m == M["stone"])] -= .35
def damp(c, x0, x1, y, h, seed=0, k=.55):
    """墙脚返潮：上沿高低不平，留一道浅浅的白碱"""
    z = np.round(y - h * (.62 + .38 * noise(3, c.w, 19, 9, seed)[1] + .2 * noise(3, c.w, 5, 9, seed + 1)[1])); m = c.box(x0, 0, x1, y) & (c.m == M["stone"]) & (c.Y >= z[None]); c.l[m] -= k; e = m & (c.Y < z[None] + 1) & (noise(c.h, c.w, 11, 90, seed + 2) > -.2); c.l[e] += k + .4
def ghost(c, x0, y0, x1, y1, seed=0, nails=True):
    """旧匾摘走以后的印子：底下的墙没熏黑，浅一点；四个钉眼往下淌锈"""
    q = c.box(x0, y0, x1, y1); r = rng(seed, 2)
    for u, v in ((x0, y0), (x1 - 1, y0), (x0, y1 - 1), (x1 - 1, y1 - 1)): q &= ~c.disc(u, v, r.uniform(1.4, 3), r.uniform(1.2, 2.4))
    q &= noise(c.h, c.w, 7, 5, seed) > -.8; q &= c.m == M["stone"]; c.l[q] += .95; e = np.zeros_like(q); e[1:] = q[:-1] & ~q[1:]; c.l[e] -= .35
    if nails:
        for u, v in ((x0 + 4, y0 + 3), (x1 - 5, y0 + 3), (x0 + 4, y1 - 4), (x1 - 5, y1 - 4)): n = int(r.integers(3, 6)) + (4 if v > y0 + 4 else 0); c.l[c.box(u, v, u + 2, v + 1)] -= 1.2; c.l[c.box(u, v + 1, u + 1, v + n)] -= .35
def pier(c, x, y0, y1, w, l, seed=0, bev=6, foot=16, cuts=(), over=3):
    """壁柱：正面一个大面，两边各斜进去一条。棱磨圆了，缺几个口。脚上坐一块墩子"""
    b = face(c, x - w, y0, x + w, y1, l, seed, 200, .06, (-.45, .2), .55); r = rng(seed, 6); c.nx[b & (c.X < x - w + bev)] = -.55; c.nx[b & (c.X >= x + w - bev)] = .55; e = noise(c.h, 3, 9, 13, seed + 3)[:, 1]
    for y in range(max(0, y0), y1):
        for s, q in ((1, x - w + bev), (-1, x + w - bev - 1)):
            if 0 <= q < c.w: c.l[y, q] += .4 * (e[y] * s > -.3)
    for y in cuts:                                                                                    # 石料接头：只有半截看得见
        a = int(r.integers(x - w, x)); n = int(w * r.uniform(.8, 1.4)); c.l[y, a:min(x + w, a + n)] -= .7; c.l[y + 1, a:min(x + w, a + n)] += .35
    for _ in range(5): v = int(r.integers(y0 + 6, y1 - foot - 6)); s = r.choice((x - w, x + w - 1)); m = c.disc(s, v, r.uniform(1.6, 3), r.uniform(2, 4)) & b; c.nx[m] = 0; c.ny[m] = .15; c.l[m] -= .15
    c.shade(c.box(x + w, y0, x + w + 3, y1), -.3)
    if foot: ledge(c, x - w - over, x + w + over, y1 - foot, foot, l + .5, seed + 1); ledge(c, x - w - over + 1, x + w + over - 1, y1 - foot - 4, 4, l + .7, seed + 2)
def ledge(c, x0, x1, y, h, l, seed=0, under=4):
    """横着的一条石头：顶面接光，角磨掉，底下的影子淡淡两档，不描线"""
    b = c.box(x0, y, x1, y + h); r = rng(seed, 9)
    for u, v in ((x0, y), (x1 - 1, y), (x1 - 1, y + h - 1), (x0, y + h - 1)): b &= ~c.disc(u, v, r.uniform(.6, 1.9), r.uniform(.6, 1.5)) if h > 4 else np.ones_like(b)
    c.put(b, "stone", l); z = noise(3, c.w, 8, 9, seed)[1]; c.l[b] += (noise(c.h, c.w, 26, 9, seed + 1) * .3)[b]
    for q in range(max(0, x0), min(c.w, x1)):
        t = 2 if z[q] > -.45 else 1; c.ny[y:y + t, q] = -1
        if z[q] < -.88: c.l[y, q] -= .6
    grain(c, b, seed + 5, .8); c.l[b & (c.Y >= y + h - max(1, h // 4))] -= .4; c.shade(c.box(x0 + 1, y + h, x1 - 1, y + h + 2), -.5); c.shade(c.box(x0 + 2, y + h + 2, x1 - 2, y + h + under), -.3)
def niche(c, x, y0, y1, w, l, seed=0):
    """暗龛：拱顶，凿进去一尺厚。里头原来供着谁，搬走了，墙上剩个没熏黑的影子，座还在"""
    out = c.box(x - w, y0 + w, x + w, y1) | (c.disc(x - .5, y0 + w, w, w) & (c.Y < y0 + w + 1)); W = w + 6; ring = (c.box(x - W, y0 + w, x + W, y1) | (c.disc(x - .5, y0 + w, W, W) & (c.Y < y0 + w + 1))) & ~out; rubble(c, ring, seed, 13, 10, .25)
    c.put(out, "stone", l - .9); c.l[out] += (noise(c.h, c.w, 30, 40, seed) * .25)[out]; inn = np.roll(out, 5, 1) & out; c.l[out & ~inn] -= .1; c.nx[out & ~inn] = .8; r_ = out & ~(np.roll(out, -5, 1)); c.l[r_] += .55; c.nx[r_] = -.8; t = out & ~np.roll(out, 5, 0); c.l[t] -= .5
    s = (c.blob([(x - 8, y1), (x - 7, y1 - 18), (x - 10, y1 - 30), (x - 8, y1 - 37), (x, y1 - 40), (x + 7, y1 - 37), (x + 9, y1 - 30), (x + 6, y1 - 18), (x + 8, y1)]) | c.disc(x - 1, y1 - 44, 5, 6)) & out; c.l[s] += .85; grain(c, out, seed + 3, .7)
    ledge(c, x - 11, x + 11, y1 - 9, 9, l + .1, seed + 4, 0); ledge(c, x - w - 8, x + w + 8, y1, 6, l + .8, seed + 6)
