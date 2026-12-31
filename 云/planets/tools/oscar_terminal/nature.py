"""别的星球漏进来的东西：石头、树根、藤、雪堆、冰挂、云、芦苇、蘑菇、沙、水。每一样都长在、压在、挂在一件实物上。
只画形和材质，明暗照旧交给 light() 按光源算。"""
import math, numpy as np
from scipy import ndimage as ndi
from .kit import *
from .stuff import hbar, vbar, bevel, wood, rough
from . import walls as V
def tube(c, p, r0, r1=None, n=12):
    """粗细渐变的软管。只在一小块里算，长画布上也快"""
    r1 = r0 if r1 is None else r1; q = curve(p, False, n); b = np.zeros((c.h, c.w), bool); N_ = max(1, len(q) - 1)
    for i, (x, y) in enumerate(q):
        r = max(.72, r0 + (r1 - r0) * i / N_); a, d, e, f = max(0, int(x - r - 1)), min(c.w, int(x + r + 2)), max(0, int(y - r - 1)), min(c.h, int(y + r + 2))
        if d > a and f > e: b[e:f, a:d] |= (c.X[e:f, a:d] - x) ** 2 + (c.Y[e:f, a:d] - y) ** 2 <= r * r
    return b
def frame(c, inn, out, m, l, seed=0, n=5, o=3, k=1.0):
    """一圈门框：inn 是洞，out 是外轮廓。朝洞的那道棱冲着洞里的光，外沿那道棱往外翻"""
    b = out & ~inn; di = ndi.distance_transform_edt(~inn); do = ndi.distance_transform_edt(out); gy, gx = np.gradient(ndi.gaussian_filter(di, 1.2)); g = np.hypot(gx, gy) + 1e-6
    c.put(b, m, l, k); u = np.clip(1 - (di - .5) / n, 0, 1); v = np.clip(1 - (do - .5) / o, 0, 1); c.nx[b] = ((-u + v) * gx / g)[b]; c.ny[b] = ((-u + v) * gy / g)[b]; c.l[b & (do < 1.5)] += .5; V.grain(c, b, seed, .7); return b
def stones(c, b, seed, sx=22, sy=14, l=0., bulge=.8, gap=1.0, add=True):
    """粗凿的石头：一块块大小不等，缝最多暗一档，受光那侧一道亮唇。盖在已经上好料的面上"""
    ys, xs = np.nonzero(b)
    if not len(ys): return
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; Q = (slice(y0, y1), slice(x0, x1)); r = rng(seed, 17); P = []; j = 0; y = y0 - sy
    while y < y1 + sy:
        x = x0 - sx * (1.2 if j % 2 else .7)
        while x < x1 + sx: P.append((x + r.uniform(-.28, .28) * sx, y + r.uniform(-.3, .3) * sy)); x += sx * r.uniform(.75, 1.4)
        y += sy * r.uniform(.8, 1.15); j += 1
    P = np.array(P); X = c.X[Q] + noise(c.h, c.w, 9, 8, seed + 3)[Q] * 3.2; Y = c.Y[Q] + noise(c.h, c.w, 11, 7, seed + 4)[Q] * 2.6; d1 = np.full(X.shape, 1e9); d2 = d1.copy(); i1 = np.zeros(X.shape, int)
    for i, (px, py) in enumerate(P): d = np.hypot((X - px) / sx, (Y - py) / sy); s = d < d1; d2 = np.where(s, d1, np.minimum(d2, d)); i1 = np.where(s, i, i1); d1 = np.where(s, d, d1)
    e = (d2 - d1) * min(sx, sy) * .62; t = b[Q]; lev = r.normal(0, .3, len(P)); edge = np.clip(1 - e / 4.5, 0, 1); L_ = c.l[Q]; L_[t] += (lev[i1] + l)[t]
    nx, ny = c.nx[Q], c.ny[Q]; nx[t] += ((X - P[i1, 0]) / sx * edge * bulge * 1.5)[t]; ny[t] += ((Y - P[i1, 1]) / sy * edge * bulge * 1.5)[t]; seam = t & (e < gap) & (noise(c.h, c.w, 13, 10, seed + 6)[Q] > -.55); L_[seam] -= .9; lip = np.roll(np.roll(seam, 1, 0), 1, 1) & t & ~seam; L_[lip] += .5
def mossy(c, b, seed, amt=.2, m="moss", l=3.4, deep=5):
    """苔：长在朝上的面和背光的缝里，一团一团，厚的地方盖住石头"""
    up = b & ~np.roll(b, 1, 0); d = np.zeros((c.h, c.w)); q = up.copy(); n = noise(c.h, c.w, 13, 9, seed) + noise(c.h, c.w, 5, 4, seed + 1) * .5
    for i in range(deep): d[q & (d == 0)] = deep - i; q = np.roll(q, 1, 0) & b
    t = b & ((d / deep + n * .8 > 1.05 - amt) | (n > 1.25 - amt)); t = V.thick(t); c.m[t] = M[m]; c.l[t] = l + (np.round(noise(c.h, c.w, 4, 3, seed + 5) * 2) / 2 * .8)[t]; e = t & ~np.roll(t, 1, 0); c.l[e] += .9; f = np.roll(t, 1, 0) & b & ~t; c.l[f] -= .7; return t
def root(c, p, r0, r1=1.2, seed=0, m="root", l=3.6, moss=.35, n=12, end=None):
    """一条根：粗头圆的，越走越细；顺着身子有长纹，朝上的地方长苔"""
    b = tube(c, p, r0, r1, n); b = b if end is None else b & (c.Y < end); c.round(b, m, l, max(2, r0 * .8)); z = noise(c.h, c.w, 3, 3, seed + 2); q = curve(p, False, n); w = r0 > 3
    if w:
        for s in (-.45, .1, .5):                                              # 树皮的长纹顺着根走
            o = []
            for i in range(0, len(q), 3): a = q[max(0, i - 2)]; d = q[min(len(q) - 1, i + 2)]; h = math.hypot(d[0] - a[0], d[1] - a[1]) + 1e-6; r = r0 + (r1 - r0) * i / len(q); o.append((q[i][0] - (d[1] - a[1]) / h * r * s, q[i][1] + (d[0] - a[0]) / h * r * s))
            t = c.path(o, 1) & b & (noise(c.h, c.w, 19, 19, seed + int(s * 20)) > -.4); c.l[t] -= .8; c.l[np.roll(t, 1, 0) & b & ~t] += .35
        if moss: mossy(c, b, seed + 9, moss, "moss", 3.6, max(2, int(r0 * .7)))
    return b
def strand(c, p, w0, w1=1., m="stalk", l=4.6):
    """贴着墙爬的细菌丝：一条连续的窄带，上边亮、下边暗，中间不碎。细到两格以下就只剩一条线"""
    q = curve(p, False, 14); n = len(q); d = []
    for i in range(n): a, e = q[max(0, i - 3)], q[min(n - 1, i + 3)]; d.append(abs(e[0] - a[0]) > abs(e[1] - a[1]))
    P = [(int(np.floor(x)), int(np.floor(y))) for x, y in q]; L = [P[0]]                      # 一格一格走，拐弯处补一格，让前后两格有一条边贴着
    for x, y in P[1:]:
        while L[-1] != (x, y): u, v = L[-1]; L.append((u + int(np.sign(x - u)), v) if abs(x - u) >= abs(y - v) else (u, v + int(np.sign(y - v))))
    a, b, e = (np.zeros((c.h, c.w), bool) for _ in range(3)); m_ = len(L)
    for i, (x, y) in enumerate(L):
        h = d[min(n - 1, i * n // m_)]; w = w0 + (w1 - w0) * i / m_
        for k in range(max(1, round(w))):
            u, v = (x, y + k) if h else (x + k, y)
            if 0 <= u < c.w and 0 <= v < c.h: (a if k == 0 else b)[v, u] = True
    s = a | b; c.shade(np.roll(s, (2, 1), (0, 1)) & ~s, -.6); c.put(b, m, l - .9); c.put(a, m, l + .2); c.k[s] = .5; return s
def leaf(c, x, y, a, n, m="moss", l=4., w=2.2):
    """一片叶子：两头收尖，中间一道脊，脊两边差一档"""
    X, Y = x + math.cos(a) * n, y + math.sin(a) * n; nx, ny = -math.sin(a), math.cos(a); b = c.area([(x, y), (x + math.cos(a) * n * .45 + nx * w, y + math.sin(a) * n * .45 + ny * w), (X, Y), (x + math.cos(a) * n * .45 - nx * w, y + math.sin(a) * n * .45 - ny * w)]); c.put(b, m, l); c.l[b & (((c.X - x) * nx + (c.Y - y) * ny) * (1 if ny > 0 else -1) < 0)] += .8
def vine(c, x, y, n, seed=0, sway=6, l=3.4, big=6):
    """垂下来的藤：从 (x, y) 挂下 n 行，叶子左一片右一片，越往下越小"""
    r = rng(seed, x, y); z = noise(n + 2, 3, 9, 26, seed + x)[:, 1] * sway * np.linspace(0, 1, n + 2); p = [(x + z[i], y + i) for i in range(n)]
    s = c.path(p, 1); c.put(s, "root", 2.9); c.k[s] = .35; i = int(r.integers(2, 6)); k = 1
    while i < n: v = 1 - i / n * .5; leaf(c, p[i][0], p[i][1], (.35 if k > 0 else math.pi - .35) + r.uniform(.1, .7) * k, big * v * r.uniform(.75, 1.15), "moss", l + r.normal(0, .4), 2.1 * v + .4); k = -k; i += int(r.integers(4, 9))
def fern(c, x, y, seed=0, h=22, n=5, l=3.6, m="moss"):
    """蕨：一丛从一个根上散开，叶轴弯下去，小叶一对对变短"""
    r = rng(seed, x)
    for i in range(n):
        t = (i + .5) / n * 2 - 1 + r.uniform(-.12, .12); H_ = h * r.uniform(.75, 1.1) * (1 - abs(t) * .3); q = curve([(x + t * 2, y), (x + t * h * .45, y - H_ * .75), (x + t * h * 1.0, y - H_ * (.72 - abs(t) * .35))], False, 12)
        for j in range(3, len(q)): 
            u = j / len(q); w = max(1, round(3.4 * (1 - u) + .6)); X, Y = q[j]
            if j % 2: b = c.area([(X, Y), (X - w - 1, Y + 1), (X - w, Y + 2)]) | c.area([(X, Y), (X + w + 1, Y + 1), (X + w, Y + 2)]); c.put(b, m, l + (1 - u) * -.6 + (t < 0) * .4)
        b = c.path(q, 1); c.put(b, m, l + .9)
def heap(c, x0, x1, top, bot, m, l, seed=0, k=1.0, rib=.5, depth=20, step=9):
    """堆着的东西（雪、沙）：top(x) 是脊线，bot(x) 是它压在地上的前沿。脊上最亮，坡朝哪边吃哪边的光；顺着坡有几道连着的浅纹"""
    X = np.arange(c.w); T = np.round(np.array([top(x) if x0 <= x < x1 else 1e6 for x in X])); B = np.round(np.array([bot(x) if x0 <= x < x1 else -1 for x in X])); b = (c.Y >= T[None]) & (c.Y < B[None])
    c.shade((c.Y >= B[None]) & (c.Y < B[None] + 3) & (c.X >= x0) & (c.X < x1), -.8); t = np.where(T > 1e5, np.nan, T); s = np.gradient(ndi.gaussian_filter1d(np.interp(X, X[~np.isnan(t)], t[~np.isnan(t)]), 5)); d = c.Y - T[None]; f = np.clip(1 - d / 7, 0, 1); c.put(b, m, l, k)
    c.nx[b] = np.broadcast_to(np.clip(s * .9, -.42, .42)[None], b.shape)[b]; c.ny[b] = (-.25 - .75 * f)[b]; c.l[b] += (np.where(d < 1, .8, 0) - np.clip(d / depth, 0, 1.4))[b]; z = noise(3, c.w, 31, 9, seed)[1] * 3 + noise(3, c.w, 11, 9, seed + 1)[1] * 1.2; r = rng(seed, 8); y = step * .7
    while y < 46: g = (noise(3, c.w, 37, 9, seed + int(y))[1] > .05) & (np.abs(s) < .5); e = b & (np.floor(d - y - z[None] * (y / 20)) == 0) & g[None]; c.l[e] += rib; c.l[np.roll(e, 1, 0) & b] -= rib * .5; y += step * r.uniform(.7, 1.4)
    n = noise(c.h, c.w, 5, 3, seed + 6); c.l[b & V.thick(n > .75)] += .4; f = noise(c.h, c.w, 40, 8, seed + 7) + noise(c.h, c.w, 13, 5, seed + 8) * .6; c.l[b] += (np.round(f * 2) / 2 * .5)[b]; return b
def lump(pts, seed=0, amp=1.5, sp=17):
    """把几个点连成一条顺的脊线，带一点不齐"""
    P = np.array(curve(pts, False, 16)); z = noise(3, 4000, sp, 9, seed)[1]; return lambda x: float(np.interp(x, P[:, 0], P[:, 1])) + z[int(x) % 4000] * amp
def icicles(c, xs, y, seed=0, big=20, m="ice", fade=(0, 0)):
    """冰挂：根连着根，长长短短；左边一道亮，尖上透光。y 可以是一个数，也可以是函数（贴着斜的檐口）"""
    r = rng(seed, 5); x0, x1 = xs; x = x0; g = noise(3, c.w, 29, 9, seed)[1]; Y = y if callable(y) else (lambda q: y)
    rim = [(x_, Y(x_)) for x_ in range(int(x0), int(x1))]; thin = lambda q: min(1, (q - x0 + 1) / fade[0] if fade[0] else 1, (x1 - q) / fade[1] if fade[1] else 1); [c.rect(a, v - 1, a + 1, v - 1 + round((3 + (g[a] > 0)) * thin(a)), "snow", 6.6) for a, v in rim if thin(a) > .2]
    while x < x1 - 2:
        w = int(r.integers(2, 6)); h = big * max(.12, .5 + g[min(c.w - 1, int(x))] * .7) * r.uniform(.45, 1.1) * (w / 4.5) * thin(x); t = Y(x + w / 2)
        for i in range(int(h)): f = 1 - i / h; a = x + w / 2 - w / 2 * f; b_ = max(a + 1, x + w / 2 + w / 2 * f); q = c.rect(a, t + i, b_, t + i + 1, m, 5.0 - f * .6, 1); c.l[t + i if isinstance(t, int) else int(t + i), int(round(a))] += 1.7
        x += w + int(r.integers(0, 4)) + (int(r.integers(5, 16)) if g[min(c.w - 1, int(x))] < -.2 else 0)
def snowcap(c, x0, x1, y, seed=0, h=5, over=2, l=6.6, fade=(5, 5)):
    """积在横木上的雪：顶上鼓、两头挂下来一点，压着木头的地方一道影"""
    z = noise(3, c.w, 15, 9, seed)[1]; z2 = noise(3, c.w, 7, 9, seed + 2)[1]; X = np.arange(c.w); e = np.clip(np.minimum((X - x0) / fade[0], (x1 - 1 - X) / fade[1]), 0, 1) ** .5; t = np.round(y - (h + z * h * .45) * e); u = np.round(y + np.clip(z2 * 3, 0, over) * e); inn = (X >= x0) & (X < x1); b = (c.Y >= t[None]) & (c.Y < u[None]) & inn[None]; c.shade(np.roll(b, 2, 0) & ~b, -1); c.put(b, "snow", l); d = c.Y - t[None]; c.ny[b] = -np.clip(1 - d / 4, .1, 1)[b]; c.l[b & (d < 1)] += .8; c.l[b & (c.Y >= u[None] - 1)] -= 1.2; return b
def banks(c, x0, x1, rows, m="mist", l=6.2, seed=0, t=0., only=None, small=()):
    """云：和云层那颗星球的云一个画法。一道道云边前后压着，每道边是大小不等的弧，弧顶亮，往下三四档就沉进暗里；两头越走越薄，最后贴着地没了。
    rows：每道云的 (脊线在第几行, 厚多少, 亮几档, 两头缩进多少)，从后往前。t：翻到一圈的几成，每个弧自己鼓一点、歪一点。only：只画哪几道；small：哪几道用小弧"""
    X = np.arange(c.w); mid = (x0 + x1) / 2
    for k, (y, h, d, cut) in enumerate(rows):
        if only is not None and k not in only: continue
        r = rng(seed, k); r2 = rng(seed + 99, k); a, b = x0 + cut, x1 - cut; u = np.clip(1 - np.abs((X - (a + b) / 2) / ((b - a) / 2)) ** 2.4, 0, 1); env = y + (1 - u) * h * .8 + noise(3, c.w, 47, 9, seed + k)[1] * 4; T = env + 6.; L_ = np.zeros(c.w); x = a - 10
        while x < b + 10:
            w = r.choice([5, 8, 11, 14] if k in small else [7, 11, 16, 23]) * r.uniform(.8, 1.25); p_ = t * math.tau + r2.uniform(0, 6.28); v = (X - x - w - math.cos(p_) * 1.8) / w; q = np.abs(v) < 1; H_ = w * r.uniform(.42, .62) * (1 + .13 * math.sin(p_)); y_ = env + 4 - H_ * np.sqrt(np.clip(1 - v * v, 0, 1)); s = q & (y_ < T); T = np.where(s, y_, T); L_ = np.where(s, r.normal(0, .2) - v * .45, L_); x += w * r.uniform(.75, 1.35)
        L_ = np.convolve(np.pad(L_, 6, "edge"), np.ones(13) / 13, "valid"); T = np.round(T); e = (c.Y >= T[None]) & (c.Y < np.round(env + h * u + noise(3, c.w, 13, 9, seed + 7 + k)[1] * 2)[None]) & (u > .02)[None]; z = c.Y - T[None] + noise(c.h, c.w, 9, 3, seed + 11 + k) * 1.6; c.shade(np.roll(e, -2, 0) & ~e, -.5); c.put(e, m, l + d, .55)
        c.l[e] += (np.where(z < 1.2, 1.3, np.where(z < 3.4, .4, np.where(z < 6.5, -.7, np.where(z < 11, -1.6, -2.3)))) + L_[None])[e]; c.ny[e] = -np.clip(1 - z / 8, .05, .8)[e]; c.nx[e] = np.broadcast_to(np.sign(X - mid)[None] * -.12, e.shape)[e]
        for _ in range(int((b - a) / 26)):                                  # 云身里再压几道短的弧，一样是上亮下暗
            q = r.uniform(a + 20, b - 20); w = r.uniform(8, 19); p_ = t * math.tau + r2.uniform(0, 6.28); v = (X - q - math.cos(p_) * 1.6) / w; y_ = np.round(env + r.uniform(.28, .62) * h + math.sin(p_) * .9 - w * .4 * np.sqrt(np.clip(1 - v * v, 0, 1))); s = (np.abs(v) < 1)[None] & e & (c.Y >= y_[None]) & (c.Y < y_[None] + 5); c.l[s] += np.where(c.Y - y_[None] < 1, 1.5, np.where(c.Y - y_[None] < 3, .8, .2))[s]
def reeds(c, x0, x1, y, n, seed=0, h=(40, 86), m="reed", l=5., lean=0., head=.5):
    """芦苇：一丛一丛，不等距。秆往上收，叶子从秆上斜着分出来、尖上弯下去；根部一圈湿暗"""
    r = rng(seed, x0, 7); C = [r.uniform(x0, x1) for _ in range(max(1, n // 5))]
    for i in range(n):
        X = C[i % len(C)] + r.normal(0, (x1 - x0) * .07 + 2); H_ = r.uniform(*h) * r.uniform(.7, 1); t = r.normal(lean, .13); L_ = l + r.normal(0, .5) - (i < n * .4) * 1.0; p = [(X, y), (X + t * H_ * .35, y - H_ * .5), (X + t * H_, y - H_)]; b = tube(c, p, 1.25, .75, 14); c.put(b, m, L_); c.l[b & np.roll(~b, 1, 1)] += .7
        for j in range(int(r.integers(1, 4))): v = r.uniform(.25, .75); s = -1 if r.random() < .5 else 1; a = curve(p, False, 14)[int(v * 28)]; n_ = H_ * r.uniform(.22, .38); q = tube(c, [a, (a[0] + s * n_ * .5, a[1] - n_ * .55), (a[0] + s * n_, a[1] - n_ * .35)], 1.3, .6, 10); c.put(q, m if r.random() < .6 else "moss", L_ + .3); c.l[q & ~np.roll(q, 1, 0)] += .7
        if r.random() < head: a = p[-1]; q = c.blob([(a[0] - 2, a[1] + 6), (a[0] - 1.6, a[1] - 4), (a[0] + .5, a[1] - 8), (a[0] + 2.4, a[1] - 3), (a[0] + 2, a[1] + 6)]); c.round(q, "reed", L_ - 1.2, 2)
def shroom(c, x, y, h, w, seed=0, lean=0, l=4.6, cap="cap", stalk="stalk", spots=True):
    """一朵蘑菇：柄从根上鼓一点，伞底下看得见菌褶，伞面上几点白斑"""
    r = rng(seed, x, 3); X, Y = x + lean, y - h; s = tube(c, [(x, y), (x + lean * .2, y - h * .5), (X, Y)], max(1.2, w * .1), max(1, w * .075), 12) | c.disc(x, y - 1, max(1.6, w * .15), max(1.2, w * .09)) & (c.Y < y); c.round(s, stalk, l, 2); u = c.disc(X, Y, w * .46, max(1.5, w * .1)); c.put(u, stalk, l - 1.6); gl = np.round(noise(3, c.w, 2.4, 9, seed + 5)[1] * 2) / 2; c.l[u] += (gl[None] * np.ones((c.h, 1)))[u] * .45; c.l[u & (np.abs(c.X - X) > w * .3)] -= .5
    b = c.blob([(X - w * .5, Y + w * .03), (X - w * .45, Y - w * .16), (X - w * .22, Y - w * .32), (X + w * .05, Y - w * .37), (X + w * .3, Y - w * .29), (X + w * .47, Y - w * .13), (X + w * .5, Y + w * .03), (X, Y - w * .02)]); c.round(b, cap, l, max(2, w * .16)); e = b & ~np.roll(b, -1, 0); c.l[e] += .5
    if spots and w > 12: 
        for i in range(int(w / 6)): q = c.disc(X + r.uniform(-.34, .34) * w, Y - w * r.uniform(.08, .27), r.uniform(.8, max(1, w * .055)), r.uniform(.7, max(.9, w * .035))) & b; c.put(q, stalk, l + 2.4)
def shelf(c, x, y, w, s=1, l=4.4, seed=0):
    """层菌：半边长进墙里、木头里，一层压一层往外伸。s：往哪边长"""
    for i, k in enumerate((1, .74, .5)):
        W_ = w * k; Y = y - i * max(3, w * .26); b = (((c.X - x) / W_) ** 2 + ((c.Y - Y) / max(2, W_ * .34)) ** 2 <= 1) & ((c.X - x) * s >= -1) & (c.Y <= Y + 1); c.shade(np.roll(b, (3, s), (0, 1)) & ~b, -.9); c.round(b, "cap", l - i * .2, 3); d = np.hypot((c.X - x) / W_, (c.Y - Y) / max(2, W_ * .34)); c.l[b & (d > .8)] += 1.1; c.l[b & (d > .45) & (d < .58)] -= .5; c.l[b & (c.Y > Y)] -= 1.2
def pool(c, x, y, half, k, tint, seed=3, reach=30):
    """门里的光落在地上（V.pool 的样子，颜色随门）"""
    V.pool(c, x, y, half, k, tint, seed, reach); b = V.on(c) & (c.Y > y + 2) & (np.abs(c.X - x) < half * 3); c.t[b] = M[tint]
