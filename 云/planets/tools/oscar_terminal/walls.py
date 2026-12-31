"""厅里的墙和地（第二版，12-30 打回以后）。画法照 oscar_court/stone.py，颜色是折跃站自己的。
一面墙先是几道竖着的大面，朝哪边就吃哪边的光，交界弯着走，朝光那侧一道亮边；面里只有小色团和淡淡的水痕，几乎看不见缝。
瓷砖只在墙角、门框边、墙裙上头露几块，缝最多暗一档。灯打在上面是一圈圈往外暗，不是方块。"""
import numpy as np
from .kit import *
from .stuff import bevel, hbar
def on(c): return np.isin(c.m, [M[n] for n in FINE])
def thick(q):
    """只留成团的：宽、高都不到两格的零星小点不要，免得像划痕"""
    e = q & np.roll(q, -1, 0); e &= np.roll(e, -1, 1); e |= np.roll(e, 1, 0); return e | np.roll(e, 1, 1)
def grain(c, b, seed, k=1.0):
    """小色团和往下淌的淡痕：有的地方干净，有的地方旧"""
    h, w = c.h, c.w; d = noise(h, w, 46, 38, seed + 1); n = noise(h, w, 3.6, 3.0, seed + 2); v = noise(h, w, 4.6, 40, seed + 3) + noise(h, w, 2.3, 23, seed + 5) * .35; e = noise(h, w, 26, 44, seed + 4); u = np.zeros((h, w))
    u[thick(n > .86 - np.clip(d, 0, 1) * .45)] = .5; u[thick(n < -.86 + np.clip(-d, 0, 1) * .45)] = -.5; w_ = np.round(noise(h, 3, 9, 9, seed + 7)[:, 1] * 1.6).astype(int); v = v[np.arange(h)[:, None], np.clip(np.arange(w)[None] + w_[:, None], 0, w - 1)]; u[v < -.72 - e * .55] -= .4; u[v > .86 - e * .3] += .3; c.l[b] += (u * k)[b]
def edge(h, x, r):
    """两道面的交界：几段直的折线，像剪纸，不是波浪。每 16 到 52 行拐一下，拐得不多"""
    y, q = [-9], [x + r.uniform(-3, 3)]; s = 1 if r.random() < .5 else -1
    while y[-1] < h + 60:                                                  # 每一段都要真的斜过去，不许有一长截几乎是竖直的：那看着就是两块墙拼的缝
        n = int(r.integers(14, 38)); y.append(y[-1] + n); q.append(q[-1] + s * max(n / 6, r.uniform(2.5, 7))); s = -s if r.random() < .75 else s; s = -1 if q[-1] > x + 5 else 1 if q[-1] < x - 5 else s
    return np.round(np.interp(np.arange(h), y, q))
def face(c, x0, y0, x1, y1, l, seed=0, m="plaster", w=84, tilt=.16, fall=(-.5, .2), k=.7, step=.17, cut=None, wave=0):
    """一面大墙。w 一道面多宽；tilt 面朝左朝右偏多少；fall 顶上、脚下各加多少；cut 自己定交界：((x, 右边这面朝哪、多亮), ...)，灯底下那面要正对着光；wave 上下变暗的那几档边界起伏多少行（0 是一条平线）"""
    r = rng(seed, x0, 5); b = c.put(c.box(x0, y0, x1, y1), m, l); big = noise(c.h, c.w, 88, 70, seed + 9); xs, x = [], x0 - int(r.integers(0, w // 2))
    while x < x1 + w: xs.append(x); x += int(w * r.uniform(.6, 1.45))
    g = np.zeros((c.h, c.w), int); E = []
    if cut: xs = [x for x, _ in cut]
    for x in xs: E.append(edge(c.h, x, r)); g += c.X >= E[-1][:, None]
    t = np.array([r.uniform(.25, 1) for _ in range(len(xs) + 2)]) * np.where(np.arange(len(xs) + 2) % 2, 1, -1)
    if cut: t = np.array([0.] + [q for _, q in cut] + [0.])
    c.nx[b] = (t[g] * tilt)[b]
    Y = c.Y + noise(c.h, c.w, 34, 40, seed + 21) * wave if wave else c.Y
    c.l[b] += (big * .3 + t[g] * step + fall[0] + (fall[1] - fall[0]) * np.clip((Y - y0) / max(1, y1 - y0), 0, 1))[b]
    for i, e in enumerate(E):
        q = noise(c.h, 3, 9, 19, seed * 41 + i)[:, 1]
        for y in range(max(0, y0), min(c.h, y1)):
            v = int(e[y]); s = 1 if t[min(i + 1, len(t) - 1)] > t[i] else -1             # 亮边贴在亮的那一面
            if x0 + 1 < v < x1 - 1 and q[y] > -.25: c.l[y, v - (s < 0)] += .5; c.l[y, v - (s > 0)] -= .25
    c.cx[b] += (noise(c.h, c.w, 21, 27, seed + 11) * 11)[b]; c.cy[b] += (noise(c.h, c.w, 24, 19, seed + 12) * 11)[b]; grain(c, b, seed, k); return b
def tiles(c, x, y, rows, seed=0, tw=15, th=10):
    """灰皮掉了，露出底下的旧瓷砖。rows：每行 (从第几块起, 几块)。灰皮的断边是歪的，有一点厚度；砖缝断断续续，最多暗一档"""
    r = rng(seed, x, y); b = np.zeros((c.h, c.w), bool)
    for j, (a, n) in enumerate(rows): b |= c.box(x + a * tw, y + j * th, x + (a + n) * tw, y + (j + 1) * th)
    z = noise(c.h, c.w, 6, 5, seed + 3); e = np.zeros_like(b, float); q = b.astype(float)
    for d in range(1, 4): e += q - np.minimum.reduce([np.roll(q, d, 0), np.roll(q, -d, 0), np.roll(q, d, 1), np.roll(q, -d, 1)])
    b &= ~((e > 0) & (e / 3 > .62 + z * .75)) & on(c)
    if not b.any(): return b
    i, j = np.floor((c.X - x) / tw).astype(int), np.floor((c.Y - y) / th).astype(int); lev = r.uniform(-.3, .25, (99, 99)); c.nx[b] *= .2; c.l[b] += lev[j[b] % 99, i[b] % 99] - .25
    show = noise(c.h, c.w, 11, 8, seed + 6) > -.45; u, v = np.mod(c.X - .5 - x, tw), np.mod(c.Y - .5 - y, th); s = b & show & ((u == tw - 1) | (v == th - 1)); c.l[s] -= .6; p = b & ~s & (v == 0) & (noise(c.h, c.w, 9, 8, seed + 8) > -.1); c.l[p] += .4
    up = b & ~np.roll(b, 1, 0); lf = b & ~np.roll(b, 1, 1); c.l[up] -= .5; c.l[lf & ~up] -= .3; dn = np.roll(b, 1, 0) & ~b & on(c); c.l[dn] += .4; return b
def crack(c, p, seed=0, twig=()):
    """一条细裂缝：连着的，歪着走，右边贴一点亮。twig：(从第几个拐点岔出去, 岔到哪)"""
    r = rng(seed, 3)
    def go(a, z):
        n = max(2, int(max(abs(z[0] - a[0]), abs(z[1] - a[1])) / 5)); q = [a] + [(a[0] + (z[0] - a[0]) * i / n + r.uniform(-1.8, 1.8), a[1] + (z[1] - a[1]) * i / n) for i in range(1, n)] + [z]; m = c.path(q) & on(c); s = np.roll(m, 1, 1) & ~m & on(c); c.l[m] -= .9; c.l[s] += .35
    for a, z in zip(p, p[1:]): go(a, z)
    for i, z in twig: go(p[i], z)
def seep(c, x, y, n, w=5, seed=0, k=.5):
    """渗水：一条舌头，越往下越窄，两边洇开的边浅一点"""
    r = rng(seed, x); z = noise(n + 2, 3, 9, 11, seed)[:, 1] * 2.2
    for i in range(n):
        t = i / n; a = w * (.55 + .45 * np.sin(min(1, t * 3) * 1.57)) * (1 - t ** 1.6 * .85); q = x + z[i]; m = c.box(round(q - a), y + i, round(q + a) + 1, y + i + 1) & on(c); c.l[m] -= k * (1 - t * .5)
        if a > 2.2: c.l[c.box(round(q - a) - 1, y + i, round(q - a), y + i + 1) & on(c)] += .3
def damp(c, x0, x1, y, h, seed=0, k=.5):
    """返潮：从墙裙往上洇，上沿高低不平，留一道浅浅的白碱"""
    z = np.round(y - h * (.5 + .5 * noise(3, c.w, 23, 9, seed)[1] + .2 * noise(3, c.w, 6, 9, seed + 1)[1])); m = c.box(x0, 0, x1, y) & on(c) & (c.Y >= z[None]); c.l[m] -= k; e = m & (c.Y < z[None] + 1) & (noise(c.h, c.w, 13, 90, seed + 2) > -.1); c.l[e] += k + .35
def band(c, x0, x1, y, h, l, seed=0, under=5, m="marble"):
    """横着的一条石头：顶面接光，角磨掉，隔很远才有一道接缝，影子两档"""
    r = rng(seed, 9); b = c.put(c.box(x0, y, x1, y + h), m, l); c.l[b] += (noise(c.h, c.w, 34, 9, seed + 1) * .35)[b]; z = noise(3, c.w, 13, 9, seed)[1]; Q = np.arange(c.w); inn = (Q >= x0) & (Q < x1)
    for d in range(2): s = inn & (z > (-9, -.35)[d]); c.ny[y + d, s] = (-1, -.6)[d]
    c.l[y, inn & (z < -.8)] -= .6; grain(c, b, seed + 5, .7); c.l[b & (c.Y > y + h - 1 - h // 5)] -= .5; x = x0 + int(r.integers(24, 90))
    while x < x1 - 8: c.l[y + 1:y + h, x] -= .7; c.l[y + 1:y + h, min(c.w - 1, x + 1)] += .4; x += int(r.integers(74, 150))
    c.cx[b] += (noise(c.h, c.w, 21, 27, seed + 11) * 7)[b]; q = c.box(x0, y + h, x1, y + h + 2) & on(c); c.l[q] -= .6; q = c.box(x0, y + h + 2, x1, y + h + under) & on(c); c.l[q] -= .3
def dado(c, x0, x1, y0, y1, l, seed=0, brass=True, w=74, m="marble"):
    """磨石墙裙：几道大面，一两根石纹，隔很远一道接缝。顶上压一条石头和一根铜线"""
    b = face(c, x0, y0, x1, y1, l, seed, m, w, .24, (.15, -.35), 1.0, .26); r = rng(seed, 4); x = x0 + int(r.integers(20, 80))
    while x < x1 - 10:
        c.j[y0:y1, x] = .5; c.l[y0:y1, x] -= .6; c.l[y0:y1, min(c.w - 1, x + 1)] += .5; X, d = x + r.uniform(12, 40), r.uniform(.5, 1.2)
        for y in range(y0 + 4, y1 - int(r.integers(1, 9))):
            X += d + r.uniform(-.5, .5)
            if X < x1 - 1: c.l[y, int(X)] += .5
        x += int(r.integers(86, 150))
    c.l[b & (c.Y > y1 - 3)] -= .5; band(c, x0, x1, y0 - 5, 5, l + 1.2, seed + 3, 4, m)
    if brass: hbar(c, x0, x1, y0 + 1, 1, 4.4)
def ground(c, x0, x1, y, l=2.2, seed=0, m="marble"):
    """楼面：踩亮的一条边、一根铜线，底下是磨光的石头，横着的深浅，隔很远一道接缝"""
    b = c.put(c.box(x0, y + 3, x1, c.h), m, l); a = noise(c.h, c.w, 58, 9, seed + 1); d = noise(c.h, c.w, 15, 4, seed + 2); c.l[b] += (np.round((a * .8 + d * .4) * 2) / 2 * .6 - (c.Y - y) / max(1, c.h - y) * .7)[b]; r = rng(seed, 4); x = x0 + int(r.integers(30, 90))
    while x < x1: c.j[y + 4:c.h, x] = .5; c.l[y + 4:c.h, x] -= .6; c.l[y + 4:c.h, min(c.w - 1, x + 1)] += .5; x += int(r.integers(84, 140))
    c.cx[b] += (noise(c.h, c.w, 13, 8, seed + 5) * 12)[b]; z = noise(3, c.w, 19, 9, seed + 7)[1]
    for i in range(2): q = c.put(c.box(x0, y + i, x1, y + i + 1), m, 4.8 - i * .4); c.l[q] += np.broadcast_to(z * .5, c.l.shape)[q]; c.ny[q] = -1
    c.rect(x0, y + 2, x1, y + 3, "brass", 4.6)
def pool(c, x, y, half, k, tint="a", seed=3, reach=30):
    """门里、灯下落在磨石地上的光：正中最亮，往两边、往下慢慢没了，竖着一缕缕的，边上不齐"""
    b = on(c) & (c.Y > y + 2); s = noise(3, c.w, 9, 9, seed)[1][None] * .1 + noise(3, c.w, 34, 9, seed + 1)[1][None] * .22; d = np.maximum(0, np.abs(c.X - x) - half * .55) / (half * .75); v = np.exp(-d ** 2 * 1.4) * (1 + s) * np.clip(1 - (c.Y - y) / reach, 0, 1) ** .8 * k
    v = np.floor(np.minimum(v, 1.1) * 6 + .5); c.l[b] = np.where(v > 0, np.round(c.l * 2) / 2 + v * .5, c.l)[b]; t = c.a if tint == "a" else c.q; t[b] = np.maximum(t, v / 14)[b]
def soften(c, r=11, k=1.0):
    """打完光再走一遍：哪里都不许比身边一圈暗过 k 档"""
    b = on(c).astype(float); f = lambda a: blur(a, r); a = f(c.l * b) / np.maximum(f(b), 1e-3); q = b > 0; c.l[q] = np.maximum(c.l[q], (a - k)[q])
def sconce(c, x, y, s=1, r=4, lit=True):
    """壁灯。(x, y) 灯泡正中，s：弯臂从哪边来（1 墙座在左）。
    接头：墙座两颗螺丝钉在墙上；弯臂从墙座正中的铜圈里出来，拱上去，垂下来插进灯口；灯口罩着灯泡的头"""
    X = x - s * 13; Y = y - r - 4
    p = c.box(X - 3, Y - 6, X + 4, Y + 9) | c.box(X - 4, Y - 4, X + 5, Y + 7) | c.box(X - 1, Y - 7, X + 2, Y + 10); c.shade(np.roll(p, (1, 2), (0, 1)) & ~p, -1); c.shade(np.roll(p, (2, 1), (0, 1)) & ~p, -.6); c.put(p, "brass", 3.4, .45); e = lambda dx, dy: p & ~np.roll(p, (dy, dx), (0, 1)); c.l[e(1, 0) | e(0, 1)] += 1.6; c.l[e(-1, 0) | e(0, -1)] -= 1
    [c.rect(X, v, X + 1, v + 1, "iron", .6, .2) for v in (Y - 4, Y + 6)]                       # 上下两颗螺丝
    b = c.disc(X + .5, Y + 1.5, 3, 3); c.put(b, "brass", 2.2, .3); c.put(c.disc(X + .5, Y + 1.5, 2.2, 2.2), "brass", 5.4, .4)      # 弯臂从这颗铜圈里出来
    a = c.tube([(X + .5, Y + 1.5), (X + s * 4.5, Y), (X + s * 6, Y - 5), (X + s * 8.6, Y - 7), (X + s * 11, Y - 6.6), (x + .5, Y - 3.6), (x + .5, Y)], 1.1, 1.1); c.shade(np.roll(a, (2, 1), (0, 1)) & ~a & ~b & ~p, -.6); c.put(a, "brass", 4.0, .4); up = a & ~np.roll(a, 1, 0); c.l[up] += 1.4; lo = a & ~np.roll(a, -1, 0) & ~up; c.l[lo] -= 1
    for i, h in enumerate((1, 2, 3, 3)): c.rect(x - h, Y + i, x + h + 1, Y + i + 1, "brass", (5.6, 4.6, 4.2, 3)[i], .35)       # 灯口罩住灯泡的头
    b = c.disc(x + .5, y + .5, r - .3, r + .6) & (c.Y > Y + 4)
    if lit: c.put(b, "lamp", 8.4, 0); c.put(b & c.disc(x + .5, y + .5, r * .74, r * .74), "lamp", 9.8, 0); c.put(b & c.disc(x + .5, y, r * .42, r * .42), "lamp", 11, 0)
    else: c.round(b, "glass", 4.4, 2)
def column(c, x, y0, y1, w, l=3.4, **k):
    """石柱：借 parts.column 的形，光改成顺着柱身慢慢变，不再一截一截的"""
    from . import parts; o = K(c.w, c.h); parts.column(o, x, y0, y1, w, l, **k); b = o.m == M["stone"]; o.m[b] = M["marble"]; o.cx[b], o.cy[b] = o.X[b], (o.Y + noise(c.h, c.w, 14, 17, x) * 6)[b]; grain(o, b, int(x) + 3, .6); q = np.zeros_like(b); q[:, 2:] = (o.m > 0)[:, :-2]; c.shade(q & (o.m == 0) & c.box(0, y0, c.w, y1), -.6); c.over(o)
def jamb(c, x0, y0, x1, y1, l, seed=0, n=3, m="marble"):
    """门套的一块石头：磨圆的棱一圈亮，正面一个大面，偶尔一道接缝，崩掉一两个角"""
    b = face(c, x0, y0, x1, y1, l, seed, m, 90, .1, (.1, -.1), .8, .12); bevel(c, x0, y0, x1, y1, n, False, .8); r = rng(seed, 6)
    if y1 - y0 > 60:
        for y in (y0 + (y1 - y0) * r.uniform(.28, .4), y0 + (y1 - y0) * r.uniform(.66, .78)): y = int(y); c.l[y, x0:x1] -= .7; c.l[y + 1, x0:x1] += .4
    return b
def fine(c):
    """画面里剩下的石头件（窗套、门圈、墙上的字）也按半档走，和墙一样细"""
    b = c.m == M["stone"]; c.m[b] = M["marble"]; grain(c, b, 77, .5)

# ---- 整层一面墙 ----
# 大厅和电梯间是同一间屋、同一面墙：在一张长画布上一次画完（大面、返潮、线脚、墙裙、楼面），两边各裁自己那段，接起来没有缝。
# 横坐标从大厅左头算起；电梯间接在大厅右头。2 层大厅 700 长，4 层 930 长（shot1、shot2）。
HALL = {2: 700, 4: 930}
CUT = {2: ((36, -.4), (84, .25), (168, -.35), (262, .3), (352, -.1), (416, .5)), 4: ((8, .4), (96, .1), (178, .7), (268, -.6), (344, .1), (392, -.5)), 5: ((30, .5), (74, 0.), (158, .6), (250, -.5), (346, .05), (438, -.6))}      # 电梯间三屏的大面：交界躲开灯，灯所在的那面正对着光
_w = {}
def cuts(x1, w, seed):
    r = rng(seed, 21); x, o, i = int(r.integers(10, w)), [], 0
    while x < x1 - 30: o.append((x, float(r.uniform(.25, 1) * (1 if i % 2 else -1)))); x += int(w * r.uniform(.6, 1.45)); i += 1
    return tuple(o)
def whole(f, fl=238):
    """2、4 两层的整面墙。脚下那条线在第 fl 行"""
    if f in _w: return _w[f]
    n = HALL[f]; c = K(n + 480, fl + 40); W_ = c.w; q = cuts(n, 84 if f == 2 else 96, 11 if f == 2 else 23) + tuple((n + x, t) for x, t in CUT[f])
    if f == 2: face(c, 0, 0, W_, fl - 27, 4.25, 11, fall=(-.75, .1), cut=q); band(c, 0, W_, fl - 92, 8, 4.2, 13); damp(c, 0, W_, fl - 32, 28, 12); dado(c, 0, W_, fl - 27, fl, 3, 14)
    if f == 4: face(c, 0, 0, W_, fl - 24, 4.4, 23, fall=(-.6, .1), cut=q); band(c, 0, W_, fl - 67, 8, 3.8, 24); damp(c, 0, W_, fl - 29, 24, 25); dado(c, 0, W_, fl - 24, fl, 2.6, 26)
    g = K(W_, fl + 40); ground(g, 0, W_, fl, 2.2 if f == 2 else 2.0, 9 if f == 2 else 12); _w[f] = (c, g); return _w[f]
def sub(c, x0, x1, y0=0, h=270):
    """裁一段下来"""
    o = K(x1 - x0, h); n = min(h, c.h - y0)
    for k in ("m", "l", "q", "a", "nx", "ny", "k", "j", "t"): getattr(o, k)[:n] = getattr(c, k)[y0:y0 + n, x0:x1]
    o.cx[:n] = c.cx[y0:y0 + n, x0:x1] - x0; o.cy[:n] = c.cy[y0:y0 + n, x0:x1] - y0; return o
# 两边共用的灯单，横坐标从大厅左头算起、竖坐标按楼面在 238 行：哪边打墙、打地都用全套，交界两边才是同一格颜色
LAMPS = {2: [Light(418, 118, 1.5, 46, 22, "a"), Light(612, 118, 1.2, 46, 22, "a"), Light(822, 118, 1.9, 48, 22, "a"), Light(940, 60, .8, 60, 20, "a", None, 1, 40), Light(1200, 118, 2.6, 90, 40, "q")]}
def share(f, near):
    """4 层大厅的灯在 shot2 里，用到时登记进来"""
    LAMPS[f] = near; return near
def lamps(f, x0=0, y0=0):
    if f == 4 and 4 not in LAMPS: from . import shot2
    return [Light(g.x - x0, g.y - y0, g.p, g.r, g.z, g.tint, g.cone, g.spill, g.wide) for g in LAMPS[f]]
FACE = {2: (.55, 1.3, .6), 4: (.5, 1.2, .5), 5: (.5, 1.3, .5)}; FLOOR = {2: (.5, 1.1, .45), 4: (.5, 1.1, .45), 5: (.5, 1.3, .5)}      # 墙、楼面各吃多少光，一层一套
