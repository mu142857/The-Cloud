"""廊桥：望楼到交易所屋顶。桥身照 layout.bridge_y 一列一列画；立柱、柱脚、支座、桥墩都是正的，不跟着弧线歪。
从上往下谁压着谁：顶棚 → 铜柱 → 桥面 → 桥身（弧梁）→ 铸铁支座 → 墩头或墙垛上的托台 → 墩身 → 基座 → 地面。
两头各一座石头门亭：顶棚和扶手收在亭子的墙上，桥面和平台接在一条伸缩缝上，亭子坐在一根从楼面立上来的墙垛上。"""
import math, numpy as np
from .kit import K, rng, M
from .parts import *
from . import parts as PA
from .ground import wall, slab, drop, candle
from oscar_mall import layout as L
W0, E0 = 1256, 3604                                                      # 两条伸缩缝：桥身在这里头，门亭在外头
PIERS = ((1800, 1190), (3020, 1190))
HEAD = 56                                                                # 门亭多宽
def bays():
    """铜柱站在哪：三跨各自匀分，桥墩正上方一定有一根。返回 (柱子, 柱子中间)"""
    out = []; n = [W0, *[p for p, _ in PIERS], E0]
    for a, b in zip(n, n[1:]): k = round((b - a) / 60); out += [round(a + (b - a) * i / k) for i in range(k)]
    out.append(E0); return out, [(a + b) // 2 for a, b in zip(out, out[1:])]
def depth(x):
    """弧梁在这一列有多厚：墩子上最厚，跨中最薄，到门亭又厚回来一些，好压在支座上"""
    n = [W0, *[p for p, _ in PIERS], E0]; e = [.62, 1, 1, .62]
    for i in range(3):
        if x <= n[i + 1] or i == 2: u = min(1, max(-1, (x - n[i]) / (n[i + 1] - n[i]) * 2 - 1)); return 9 + 34 * abs(u) ** 2.4 * e[i + (u > 0)]
def shoe(c, x, y, h=5):
    """铸铁支座：上下两块板夹一根滚轴"""
    c.rect(x - 6, y, x + 6, y + 1, "copper", 7.6); c.rect(x - 4, y + 1, x + 4, y + h - 1, "copper", 3); c.rect(x - 2, y + 1, x + 1, y + h - 1, "copper", 7); c.rect(x - 7, y + h - 1, x + 7, y + h, "copper", 5.6)
def skyway():
    ox, oy = 1220, 620; c = room(2430, 572); X = lambda v: v - ox; w = c.w; yy, xx = PA.yy, PA.xx
    yf = np.array([L.bridge_y(x + ox) for x in range(w)]) - oy; D = np.floor(yf + .5).astype(int); R = (xx >= X(W0) - 18) & (xx < X(E0) + 18); C = (xx >= X(W0)) & (xx < X(E0))
    band = lambda a, b, m, l, q=C: c.put(q & (yy >= D + a) & (yy < D + b), m, l); rib, mid = bays()
    # 桥墩：墩身、墩头、基座
    for p, g in PIERS:
        q, F = X(p), g - oy; t = D[q] + 8 + 43 + 7; wall(c, q - 13, t, q + 14, F, 4.4, 27, 22, p, (.9, -.5), .12); c.shade(c.box(q + 7, t, q + 14, F), -1.3); c.rect(q - 13, t, q - 11, F, "stone", 7.4)
        for o, l in ((-5, 2.8), (-4, 5.8), (2, 2.8), (3, 5.8)): c.rect(q + o, t + 26, q + o + 1, F - 52, "stone", l)
        molding(c, q - 13, q + 14, t, ((3, 7.6, 9), (5, 5, 7), (2, 6.6, 4), (4, 4.4, 2)), cast=6)
        for a, b, l, h in ((F - 38, F - 10, 4.7, 21), (F - 10, F, 5, 25)): c.rect(q - h, a, q + h + 1, b, "stone", l); c.rect(q - h, a, q - h + 2, b, "stone", l + 2.4); c.rect(q + h - 5, a, q + h + 1, b, "stone", l - 1.8)
        c.rect(q - 25, F - 10, q + 26, F - 9, "stone", 7.4); molding(c, q - 21, q + 22, F - 43, ((2, 7.8, 3), (3, 5.2, 1)), cast=3); c.rect(q - 13, F - 31, q + 12, F - 16, "stone", 3.6); c.rect(q - 13, F - 31, q + 12, F - 30, "stone", 2.2); c.rect(q - 13, F - 17, q + 12, F - 16, "stone", 6)
    # 背后那一排：柱子和栏杆
    for x in mid: x = X(x); c.rect(x, D[x] - 72, x + 2, D[x], "copper", 3)
    band(-22, -21, "copper", 3.4)
    # 顶棚
    band(-88, -78, "glass", 4.4); band(-88, -84, "glass", 5.3)
    for a, b in list(zip(rib, rib[1:]))[1::3]: c.shade(c.area([(X(a) + 14, 0), (X(a) + 30, 0), (X(a) + 30, 200), (X(a) + 14, 200)]) & (c.m == M["glass"]) & ((xx - X(a) - 14 + (yy - D + 88)) < 18), 1.6)
    for x in sorted(rib[1:-1] + mid): x = X(x); c.rect(x, D[x] - 88, x + 1, D[x] - 78, "copper", 6)
    for a, b, l in ((-92, -91, 9), (-91, -90, 7.4), (-90, -87, 5.2), (-88, -87, 3.4), (-78, -77, 9), (-77, -75, 5.6), (-75, -73, 4.4), (-73, -72, 2.4)): band(a, b, "copper", l)
    # 前面那一排铜柱：柱脚是平的，坐在桥面上
    band(-20, -19, "copper", 9); band(-19, -18, "copper", 5)
    for x in rib[1:-1]:
        x = X(x); d = D[x]; c.rect(x - 2, d - 72, x + 3, d, "copper", 5); c.rect(x - 2, d - 72, x - 1, d, "copper", 8.4); c.rect(x + 1, d - 72, x + 3, d, "copper", 3)
        for s in (-1, 1): c.line([(x + s * 3, d - 52), (x + s * 4, d - 60), (x + s * 8, d - 67), (x + s * 15, d - 71)], "copper", 7 if s < 0 else 4.6, 2)
        c.rect(x - 3, d - 55, x + 4, d - 53, "copper", 7); f = min(D[x - 4], D[x + 4]); c.rect(x - 4, f - 7, x + 5, max(D[x - 4], D[x + 4]), "copper", 5); c.rect(x - 4, f - 7, x + 5, f - 6, "copper", 8.8); c.rect(x + 2, f - 6, x + 5, max(D[x - 4], D[x + 4]), "copper", 3.4)
    # 桥身：一格一格的铸板，底下一道金弦
    h = np.array([depth(x + ox) for x in range(w)]); bot = np.floor(yf + 8 + h + .5).astype(int); body = R & (yy >= D + 8) & (yy < bot); c.put(body, "stone", 4.5 - (yy - D - 8) * .03); c.shade(body & (yy < D + 11), -1.6)
    edge = np.array([X(v) for v in rib]); k = np.clip(np.searchsorted(edge, xx[0], "right") - 1, 0, len(edge) - 2); lx, rx = edge[k], edge[k + 1]; inn = lambda g: (xx >= lx + 4 + g) & (xx < rx - 3 - g) & (yy >= D + 13 + g) & (yy < bot - 5 - g) & (bot - D > 25) & C
    a, b = inn(0), inn(1); c.put(b, "stone", 3.3); c.put(a & ~b & (yy < D + 14), "stone", 1.6); c.put(a & ~b & (yy >= bot - 6), "stone", 5.8); c.put(a & ~b & (xx >= rx - 4), "stone", 5.2); c.put(a & ~b & (xx < lx + 5), "stone", 1.8)
    for x in rib[1:-1]: x = X(x); c.shade(body & (xx == x), -1.6); c.shade(body & (xx == x + 1), 1)
    for a, l in ((0, 8), (1, 5.6), (2, 3.6)): c.put(R & (yy == bot + a - 1), "gold", l)
    # 墩子上那一段：一块方石接住两边的弧，底下两只支座
    for p, g in PIERS:
        q = X(p); d = D[q]; b = d + 8 + 43; c.rect(q - 12, d + 8, q + 13, b + 2, "stone", 4.8); c.rect(q - 12, d + 8, q - 10, b + 2, "stone", 7.4); c.rect(q + 8, d + 8, q + 13, b + 2, "stone", 3); c.rect(q - 12, d + 8, q + 13, d + 10, "stone", 2.6); c.rect(q - 12, b, q + 13, b + 2, "gold", 5.6); c.rect(q - 12, b, q + 13, b + 1, "gold", 8)
        c.oval(q + .5, d + 28, 8, 9, "copper", 3.4); c.oval(q + .5, d + 27.5, 7, 8, "gold", 5.4); c.oval(q - .5, d + 26.5, 5, 6, "gold", 7); c.poly([(q, d + 22), (q + 4, d + 28), (q, d + 33), (q - 4, d + 28)], "copper", 3.4)
        [shoe(c, q + s, b + 2) for s in (-13, 14)]
    # 桥面
    for a, b, l in ((0, 1, 8.6), (1, 2, 7.2), (2, 6, 5.2), (6, 7, 7), (7, 8, 3)): band(a, b, "stone", l)
    band(4, 5, "gold", 7.4)
    return c, ox, oy
def head(c, x0, V, F, s, D, th=13, bands=()):
    """门亭和它底下的墙垛。x0 门亭左边；V 平台；F 墙垛落在哪层；s = 1 桥在右边、-1 在左边；D 每一列的桥面；th 平台前沿多厚，和接着的那块一样"""
    yy, xx = PA.yy, PA.xx; x1 = x0 + HEAD; j = x1 if s > 0 else x0; a, b = (x0 + 4, x1 - 20) if s > 0 else (x0 + 20, x1); m = (x0 + x1) // 2
    # 墙垛：从楼面一直到平台底下
    wall(c, a, V + 20, b, F, 4.6, 32, 20, x0, (.7, -.5), .12); c.rect(a, V + 20, a + 2, F, "stone", 7.4); c.shade(c.box(b - 6, V + 20, b, F), -1.3)
    # 托台：伸出去接桥，上头一只支座
    e = j + s * 12; f = b if s > 0 else a; y = V + 41; w = abs(e - f)
    for t0, t1, u0, u1 in ((5, 13, .84, .84), (13, 25, .58, .58), (25, 40, .32, .32)):      # 一层层收进去的牛腿石，每层下沿凹一道弧
        for k in range(t0, t1):
            v = max(0, (k - t0 - 3) / (t1 - t0 - 3)); z = round(w * (u0 - .2 * (1 - math.sqrt(max(0, 1 - v * v))))); p, q = sorted((f, f + s * z)); c.rect(p, y + k, q, y + k + 1, "stone", 4.6 - (k - t0) * .1 - t0 * .03 + (k == t0) * 1.6 - (k == t1 - 1) * 1.6); z > 2 and c.rect(q - 2 if s > 0 else p, y + k, q if s > 0 else p + 1, y + k + 1, "stone", 2.8 if s > 0 else 7)
    c.rect(min(f, e + s), y, max(f, e + s), y + 5, "stone", 5.2); c.rect(min(f, e + s), y, max(f, e + s), y + 1, "stone", 8.4); c.rect(min(f, e + s), y + 4, max(f, e + s), y + 5, "gold", 6.4)
    p, r = sorted((f, j)); c.rect(p, V + 20, r, y - 5, "stone", 1.8); c.rect(p, y - 5, r, y, "stone", .8); shoe(c, j + s * 3, y - 5)
    # 平台的前沿一直走到伸缩缝，墙垛顶上一圈线脚接着它
    slab(c, x0, x1, V, 23, 4.4, th); molding(c, a, b, V + th + 10, ((2, 7, 3), (3, 5, 1)), cast=4)
    for t in bands: slab(c, a - 4, b + 4, t, 21, 4.4, 12); molding(c, a, b, t + 22, ((2, 7, 2), (3, 5, 0)), cast=4)
    c.rect(a - 5, F - 9, b + 5, F, "stone", 4.8); c.rect(a - 5, F - 9, b + 5, F - 8, "stone", 7.8); c.rect(a - 5, F - 9, a - 3, F, "stone", 7); c.rect(b + 1, F - 8, b + 5, F, "stone", 3); c.rect(a - 2, F - 14, b + 2, F - 9, "stone", 5); c.rect(a - 2, F - 14, b + 2, F - 13, "stone", 7.4)
    # 门亭：两根方墩夹一个拱门
    T = V - 98; o = c.box(m - 16, V - 58, m + 16, V) | (c.disc(m, V - 58, 16, 16) & (yy < V - 58)); body = c.box(x0 + 1, T, x1 - 1, V) & ~o; k = K(c.w, c.h); wall(k, x0 + 1, T, x1 - 1, V, 4.7, 19, 12, x0 + 3, (.6, -.3), .1); k.m[~body] = 0; c.over(k)
    ring = lambda r: (c.disc(m, V - 58, r, r) & (yy < V - 58)); c.put(ring(20) & ~ring(16), "stone", 6.2 - (xx - m) * .05); c.put(ring(20) & ~ring(19), "stone", 3.2); c.put(ring(17) & ~ring(16), "gold", 7 - (xx - m) * .06); c.rect(m - 3, V - 80, m + 3, V - 72, "stone", 7.4); c.rect(m + 1, V - 79, m + 3, V - 72, "stone", 4)
    for l, r in ((x0 + 1, m - 16), (m + 16, x1 - 1)):
        c.rect(l, V - 58, l + 1, V, "stone", 7.6); c.rect(r - 3, V - 58, r, V, "stone", 3); c.rect(l - 1, V - 60, r + 1, V - 56, "stone", 5.6); c.rect(l - 1, V - 60, r + 1, V - 59, "stone", 8.2); c.rect(l - 1, V - 57, r + 1, V - 56, "stone", 2.8); c.rect(l - 2, V - 8, r + 2, V, "stone", 5); c.rect(l - 2, V - 8, r + 2, V - 7, "stone", 7.8); c.rect(r, V - 7, r + 2, V, "stone", 3)
    c.rect(x0 + 1, T, x0 + 2, V - 60, "stone", 7.6); c.rect(x1 - 4, T, x1 - 1, V - 60, "stone", 3)
    y = molding(c, x0, x1, T - 9, ((2, 8, 4), (4, 5.2, 3), (3, 6.4, 1)), cast=4); c.rect(x0 - 3, T - 4, x1 + 3, T - 3, "gold", 6.8)
    c.rect(x0 + 5, T - 17, x1 - 5, T - 9, "stone", 4.8); c.rect(x0 + 5, T - 17, x1 - 5, T - 16, "stone", 7.6); c.rect(x0 + 5, T - 17, x0 + 6, T - 9, "stone", 7); c.rect(x1 - 8, T - 16, x1 - 5, T - 9, "stone", 3)
    w = [(x0 + 7, T - 17), (x0 + 10, T - 21), (m - 9, T - 30), (m - 2, T - 35), (m + 2, T - 35), (m + 9, T - 30), (x1 - 10, T - 21), (x1 - 7, T - 17)]; g = c.area(w); c.put(g, "copper", 4.6); c.shade(g & (xx < m - 6 + (yy - T + 17) * .5), 2); c.shade(g & (xx > m + 10 - (yy - T + 17) * .5), -1.3); c.put(g & ~np.roll(g, 1, 0), "copper", 7.8); c.rect(x0 + 6, T - 18, x1 - 6, T - 17, "copper", 8)
    [c.line([(m + q, T - 33), (m + q * 4, T - 28), (m + q * 7, T - 18)], "copper", 3 if q > 0 else 5.8) for q in (-2, 2)]; c.rect(m - 1, T - 40, m + 1, T - 34, "gold", 6); c.oval(m, T - 42, 3, 3, "gold", 8.4); drop(c, m, V - 74, 6)
    # 桥这边：顶棚钉在墙上的铜条、桥面上的伸缩缝
    y = int(D[min(max(j, 0), len(D) - 1)]); c.rect(j - (s > 0), y - 94, j + (s < 0) + 1, y - 70, "copper", 7); p = j - 1 if s > 0 else j - 4
    c.rect(p, y, p + 5, y + 1, "gold", 8); c.rect(j, y, j + 1, y + 21, "stone", .6)
def head_w():
    """望楼那头。墙垛从花房旁边的屋面（1170）立上来，穿过花房顶那层（955）"""
    ox, oy = 1180, 620; c = room(120, 552); D = np.array([round(L.bridge_y(x + ox)) - oy for x in range(120)]); head(c, W0 - HEAD - ox, 780 - oy, 1170 - oy, 1, D, bands=(955 - oy,)); x = W0 - 36 - ox; PA.sconce; candle(c, x, 1170 - oy - 86); return c, ox, oy
def head_e():
    """交易所那头。墙垛就是那栋楼的外墙角，落在金檐的屋面（985）"""
    ox, oy = 3570, 640; c = room(120, 346); D = np.array([round(L.bridge_y(x + ox)) - oy for x in range(120)]); head(c, E0 - ox, 800 - oy, 985 - oy, -1, D, 12); return c, ox, oy
def rail():
    """靠我们这边的扶手：柱子和后面那排铜柱对齐，两头收在门亭前的短柱上"""
    ox, oy = 1240, 640; c = room(3120, 560); yy, xx = PA.yy, PA.xx; D = np.array([round(L.bridge_y(min(3620, x + ox))) - oy for x in range(c.w)]) + 3; A = (xx >= W0 + 3 - ox) & (xx < E0 - 3 - ox)
    for a, b, l in ((-15, -14, 9), (-14, -13, 5.4), (-13, -12, 3), (-6, -5, 4.8)): c.put(A & (yy >= D + a) & (yy < D + b), "copper", l)
    r, m = bays()
    for x in sorted(r[1:-1] + m): x -= ox; d = D[x]; c.rect(x - 1, d - 15, x + 2, d + 1, "copper", 5.4); c.rect(x - 1, d - 15, x, d + 1, "copper", 8.4); c.rect(x - 2, d - 1, x + 3, d + 2, "copper", 6)
    for x in (W0 + 3 - ox, E0 - 7 - ox): d = D[x + 2]; c.rect(x, d - 18, x + 5, d + 2, "copper", 5.2); c.rect(x, d - 18, x + 1, d + 2, "copper", 8.6); c.rect(x + 3, d - 17, x + 5, d + 2, "copper", 3.2); c.rect(x - 1, d - 19, x + 6, d - 17, "copper", 8); c.oval(x + 2.5, d - 21, 2.4, 2.4, "gold", 8.4); c.rect(x - 1, d, x + 6, d + 3, "copper", 6)
    return c, ox, oy
