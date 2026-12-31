"""石工：砖、平台、石阶、扶手、扶梯，全城统一用这一套。12-30 起，先用在报亭那一带。
明暗在这里都按「画出来差一档」算：step(c, 哪些格, 差几档)。石缝最多暗一档，满墙有疏有密，不铺成网。
四种石头：big 楼面的磨光大石；side 平台前沿的长条石；tread 台阶侧墙，一层石头一级台阶那么高；old 地下几层的小块旧石。"""
import math, numpy as np
from .kit import K, rng, M
from .parts import *
from . import parts as PA
S1 = 1 / 1.3                                                             # stage.dusk 把石头的反差放大 1.3 倍，这里除回去
def step(c, a, d): a = a & (c.m == M["stone"]); c.l[a] += d * S1
KIND = {"big": ((24, 18), 58), "side": ((99,), 62), "terr": ((19, 26), 66), "tread": ((10,), 30), "old": ((13, 16, 11), 34), "pier": ((18, 12), 40)}
def soft(r, n, k):
    """一串慢慢变的数，-1 到 1"""
    p = r.uniform(-1, 1, n // k + 3); return np.interp(np.arange(n) / k, np.arange(len(p)), p)
def ashlar(c, x0, y0, x1, y1, l=4.0, kind="big", seed=0, fall=(.3, -.5), mask=None, busy=.5, up=False):
    """一片石头。12-30 作者：别随机撒石块，学小奥斯卡。现在按光分大面，画法在 plane.py"""
    from . import plane; a = c.box(x0, y0, x1, y1); plane.masonry(c, a & mask if mask is not None else a, l, kind, seed * 7 + int(x0) % 97)
def runs(c, x0, x1, y, n, seed=0, long=(12, 46)):
    """檐口底下淌下来的水痕：上宽下窄，长短不一"""
    r = rng(seed, 5)
    for i in range(n):
        x = int(r.uniform(x0, x1)); w = int(r.integers(2, 6)); h = int(r.uniform(*long))
        for k in range(w): e = int(h * (1 - abs(k - w * .4) / w) * r.uniform(.7, 1)); step(c, c.box(x + k, y, x + k + 1, y + e), -1)
def damp(c, x0, x1, y, h=12, seed=0):
    """墙脚返潮：一条高低不平的深色"""
    x0, x1 = round(x0), round(x1); from . import plane; e = (h * .62 + plane.zig(601, h * .4, 5, 12, plane.L.W))[np.clip(np.arange(c.w) + plane.HERE[0], 0, plane.L.W - 1)]; a = c.box(x0, y - h - 4, x1, y); step(c, a & (PA.yy >= y - e), -.6); step(c, a & (PA.yy >= y - e * .5), -.5)
def deck(c, x0, x1, y, h=26, seed=0, l=4.2, ends=(0, 0), worn=(), low=True):
    """一段平台的前沿：磨圆的石棱、一排长条石、一道金线、挑出来的檐口和底下的影子，几样一样长。
    ends：两头 0 接进墙里，1 自己收住（转角石，檐口跟着转过去）。worn：常有人走的几段，石棱磨得更亮"""
    x0, x1 = round(x0), round(x1); ashlar(c, x0, y + 3, x1, y + h, l, "side" if h < 32 else "terr", seed, (.1, -.2), busy=.62); B = lambda a, b, u, v: c.box(a, b, u, v)
    c.rect(x0, y, x1, y + 2, "stone", l + 3.2); c.rect(x0, y + 2, x1, y + 3, "stone", l + 1.6); r = rng(seed, 3); x = x0 + 20
    for a, b in worn: c.rect(max(a, x0), y, min(b, x1), y + 1, "stone", l + 4.4)
    while x < x1 - 8: c.rect(x, y, x + 1, y + 3, "stone", l + 1); r.random() < .3 and c.rect(x + 1, y, x + 1 + int(r.integers(2, 5)), y + 1, "stone", l + 1.6); x += int(r.integers(38, 66))      # 石棱上的缝和磕口
    c.rect(x0, y + h, x1, y + h + 1, "gold", 6.8); c.rect(x0, y + h + 1, x1, y + h + 3, "stone", l + 1); 
    if low: c.rect(x0, y + h + 3, x1, y + h + 10, "stone", l - 1.6); c.rect(x0, y + h + 9, x1, y + h + 10, "stone", l - 2.4)
    else: from . import plane; plane.belly(c, x0, x1, y + h + 3)
    if low:
        t = y + h + 10; c.rect(x0, t, x1, t + 2, "stone", 7); c.rect(x0, t + 2, x1, t + 6, "stone", 5); c.rect(x0, t + 2, x1, t + 3, "stone", 6.4); c.rect(x0, t + 6, x1, t + 8, "stone", 6); c.rect(x0, t + 8, x1, t + 9, "stone", 3)
    from . import plane; plane.stub(c, x0, x1, y, h, bool(ends[0]) + 2 * bool(ends[1]))
def shadow(c, x0, x1, y, h=6):
    """檐口投在墙上的影子，和别处同一种画法"""
    from . import plane; plane.cast(c, x0, x1, y, h)
def pier(c, x0, x1, y0, y1, l=4.8, seed=0, foot=True, cap=True):
    """墙垛：左棱亮，右边沉下去，一层层长石短石错着砌；有垛头和两级脚"""
    from . import plane; plane.corner(c, x0, x1, y0, y1, l - 1.4, seed, 1 if plane.SRC[0] > (x0 + x1) / 2 else -1)      # 和别处的墩子同一种画法
    if cap: molding(c, x0, x1, y0, ((2, 7.6, 4), (4, 5, 3), (2, 6.4, 1)), cast=4)
    if foot: damp(c, x0, x1, y1 - 12, 9, seed); [(c.rect(x0 - o, a, x1 + o, b, "stone", 4.8), c.rect(x0 - o, a, x1 + o, a + 1, "stone", 7.4), c.rect(x1 + o - 4, a + 1, x1 + o, b, "stone", 3)) for o, a, b in ((2, y1 - 14, y1 - 8), (5, y1 - 8, y1))]
def stairs(c, x0, y0, x1, y1, n, F, l=4.5, seed=0, foot=True, flush=False):
    """石阶（全城的大石阶和街梯都是它）：低头 (x0, y0)，高头 (x1, y1)，侧墙一直砌到 F。
    每级：踏面磨亮的棱往外突一格，棱下一道影，踢面退在里头；踏步石底下压一道线，再往下是侧墙。flush：台阶是从墙上长出来的，侧墙和墙是同一面，不投影子"""
    s = 1 if x1 > x0 else -1; dx, dy = (x1 - x0) / n, (y0 - y1) / n; top = np.full(c.w, 1e9); xs = np.arange(c.w); T = []
    for i in range(n): p, q = sorted((round(x0 + dx * i), round(x0 + dx * (i + 1)))); y = round(y0 - dy * (i + 1)); top[(xs >= p) & (xs < q)] = y; T.append((p, q, y))
    a = (PA.yy >= top) & (PA.yy < F); flush or c.shade(np.roll(a, (5, 3), (0, 1)) & ~a & (PA.yy < F), -1.2); ashlar(c, min(x0, x1), round(y1), max(x0, x1), F, l - .5, "tread", seed, (.3, -.5), a, .42, True)
    for i, (p, q, y) in enumerate(T):
        k, d = (p - 1, q) if s > 0 else (p, q + 1); h = round(dy); g = min(F, y + h); c.rect(p, y + 2, q, min(F, y + 7), "stone", l + .6); c.rect(p, min(F, y + 7), q, min(F, y + 8), "stone", l - 1.6)      # 踏步石：一整条的端头
        c.rect(k, y, d, y + 1, "stone", l + 3.8); c.rect(k, y + 1, d, y + 2, "stone", l + 2.2); c.rect(p, y + 2, q, y + 3, "stone", l - 1.2)
        e = p if s > 0 else q - 2; c.rect(e, y + 3, e + 2, g, "stone", l + (1.6 if s > 0 else -1.4)); m = (p + q) // 2; (i * 7 + seed) % 5 < 2 and c.rect(m - 2, y, m + 3, y + 1, "stone", l + 4.8)                  # 中间踩得最亮
    if foot: b = c.box(min(x0, x1), F - 7, max(x0, x1), F) & (PA.yy > top + 9); damp(c, min(x0, x1), max(x0, x1), F - 7, 9, seed); c.put(b, "stone", l); c.put(b & (PA.yy < F - 6), "stone", l + 2.2)
def pitch(x0, y0, x1, y1): return lambda x: y0 + (y1 - y0) * (x - x0) / (x1 - x0)
def slant(c, f, a, b, d, h, m, l, w=None):
    """顺着坡走的一根料：一列一列画，斜度整齐，不断口。d 比坡线低几格，h 厚几格"""
    a, b = sorted((round(a), round(b)))
    for x in range(max(0, a), min(c.w, b)): y = math.floor(f(x) + .5) + d; z = math.floor(f(x + 1) + .5) + d; c.rect(x, min(y, z + 1), x + 1, max(y, z - 1) + h, m, l)      # 陡的地方多画一格，不断成点
def newel(c, x, y, h=30, m="copper"):
    """扶手起头和收尾的大柱"""
    c.rect(x - 3, y - h, x + 4, y, m, 5.2); c.rect(x - 3, y - h, x - 2, y, m, 8.6); c.rect(x + 2, y - h, x + 4, y, m, 3.2); c.rect(x - 1, y - h + 7, x + 1, y - 9, m, 3.8); c.rect(x - 5, y - 5, x + 6, y, m, 5.4); c.rect(x - 5, y - 5, x + 6, y - 4, m, 8.4); c.rect(x + 3, y - 4, x + 6, y, m, 3.4)
    c.rect(x - 4, y - h - 2, x + 5, y - h + 1, m, 6); c.rect(x - 4, y - h - 2, x + 5, y - h - 1, m, 9); c.oval(x + .5, y - h - 4.5, 3, 3, "gold", 6.4); c.oval(x, y - h - 5, 2, 2, "gold", 8.8)
def rail(c, x0, y0, x1, y1, n, h=17, every=2, m="copper", clear=14):
    """石阶的扶手：立柱一根根落在踏面正中，扶手四格厚，两头各接在一根大柱上"""
    s = 1 if x1 > x0 else -1; dx, dy = (x1 - x0) / n, (y0 - y1) / n; f = lambda x: y0 - dy - (x - x0 - dx / 2) * dy / dx; a, b = x0 - s * 3, x1 + s * 3
    # 柱顶一列一列停在扶手底面，不冒平头
    for i in range(every - 1, n - 1, every):
        x = round(x0 + dx * (i + .5))
        if abs(x - b) < clear: continue                                        # 离大柱太近的不立，不挤在一处
        y = round(y0 - dy * (i + 1)); [c.rect(q, math.floor(f(q) + .5) - h + 3, q + 1, y, m, 8 if q < x else 5) for q in range(x - 1, x + 2)]; c.rect(x - 2, y - 2, x + 3, y, m, 5.8); c.rect(x - 2, y - 2, x + 3, y - 1, m, 8)
    slant(c, f, a, b, -h // 2 + 1, 1, m, 7); slant(c, f, a, b, -h // 2 + 2, 1, m, 3.4)
    for d, t, l in ((0, 1, 9.2), (1, 1, 6.6), (2, 1, 5), (3, 1, 2.8)): slant(c, f, a, b, d - h, t, m, l)
    newel(c, round(a), round(y0), 30); newel(c, round(b), round(y1), 28)
def iron(c, x0, y0, x1, y1, n, l=4.2, hold=None, toe=16):
    """铁梯：一块侧板斜着上去，踏板一片片搁在板上头，踢面是空的。低头一块铸铁脚，高头一块钉在楼沿上的托板。hold：[(在哪, 撑到哪层)] 中间的细铁柱。toe：铸铁脚往前伸多长，别伸出脚下那块台子"""
    s = 1 if x1 > x0 else -1; dx, dy = (x1 - x0) / n, (y0 - y1) / n; f = pitch(x0, y0, x1, y1); a, b = sorted((x0, x1))
    for x, F in hold or (): t = math.floor(f(x)) + 16; c.rect(x - 2, t, x + 3, F, "stone", l); c.rect(x - 2, t, x - 1, F, "stone", l + 2.6); c.rect(x + 1, t, x + 3, F, "stone", l - 1.6); c.rect(x - 6, F - 4, x + 7, F, "stone", l + .4); c.rect(x - 6, F - 4, x + 7, F - 3, "stone", l + 3); c.rect(x - 5, t, x + 6, t + 4, "copper", 5); c.rect(x - 5, t, x + 6, t + 1, "copper", 7.4)
    k = type(c)(c.w, c.h); [slant(k, f, a, b, d, h, m, v) for d, h, m, v in ((4, 14, "stone", l), (4, 1, "stone", l + 3), (5, 1, "stone", l + 1.4), (15, 1, "stone", l - 1.6), (16, 1, "copper", 7), (17, 1, "copper", 4))]
    k.m[round(y0):] = 0; q = k.m > 0; c.shade(np.roll(q, (5, 3), (0, 1)) & ~q & (PA.yy < y0), -1.2); c.over(k)      # 斜梁落地的那一截切平；影子落在身后的墙上
    for i in range(5, n, 5): x = round(x0 + dx * i); y = math.floor(f(x) + .5); c.rect(x, y + 6, x + 1, y + 15, "stone", l - 1.4); c.rect(x + 1, y + 6, x + 2, y + 15, "stone", l + 1.6)      # 一块块侧板拼起来的缝
    for i in range(n):
        p, q = sorted((round(x0 + dx * i), round(x0 + dx * (i + 1)))); y = round(y0 - dy * (i + 1)); c.rect(p - 1, y, q + 1, y + 1, "stone", 8); c.rect(p - 1, y + 1, q + 1, y + 2, "stone", 5); c.rect(p, y + 2, q, y + 3, "stone", 2.4); u = (p + q) // 2
        c.rect(u, y + 3, u + 2, math.floor(f(u) + .5) + 5, "stone", l + .8)                # 踏板底下的小撑
    p, q = sorted((x0 - s * 4, x0 + s * toe)); c.rect(p, y0 - 5, q, y0, "copper", 4.8); c.rect(p, y0 - 5, q, y0 - 4, "copper", 7.8); c.rect(q - 2, y0 - 4, q, y0, "copper", 3)
    # 高头：梯子在楼板前头，斜梁顶在一块钉在楼板前沿的窄端板上。端板从最后一级踏板底下到梁底，朝光一道亮边，背光一道暗边，影子落在楼板上；铜底边收在端板脚的铜条上
    e = x1 - 3 if s > 0 else x1 - 2; t, u = round(y1) + 2, math.floor(f(x1) + .5) + 19; step(c, c.box(e + 5, t + 1, e + 8, u + 2), -1.4); step(c, c.box(e + 1, u, e + 7, u + 2), -1.4)
    c.rect(e, t, e + 5, u, "stone", l + 1.2); c.rect(e, t, e + 1, u, "stone", l + 3.4); c.rect(e + 4, t, e + 5, u, "stone", l - 2.2); c.rect(e, u - 3, e + 5, u, "copper", 5); c.rect(e, u - 3, e + 5, u - 2, "copper", 7.6)
def escalator(c, a, b, seed=0):
    """扶梯近的这一面。梯级归 crowd.gd 的 Treads 画，在它后面走。a 低头 b 高头。
    从上往下：黑橡胶扶手带（两头是整圆转回来）→ 玻璃栏板和铜夹子 → 梯级旁的裙板 → 一格格的侧板 → 底下一条灯 → 铜底边；两头各一块踏板接地，低头一扇检修门"""
    (x0, y0), (x1, y1) = a, b; s = 1 if x1 > x0 else -1; f = pitch(x0, y0, x1, y1); n = abs(x1 - x0); A = lambda t: x0 + s * t; g = lambda x: y0 if (x - x0) * s < 0 else y1 if (x - x1) * s > 0 else f(x); e0, e1 = A(-20), A(n + 20)
    lo = lambda x: min(g(x) + 21, y0 + 4)                                   # 低头那一截坐进地里，不悬着
    for x in range(min(e0, e1), max(e0, e1)):
        y = math.floor(g(x) + .5); t = (x - x0) * s; z = math.floor(lo(x) + .5)
        if t > n: z = y + 21
        c.rect(x, y, x + 1, z, "stone", 4.4)
        for d, h, m, l in ((-1, 1, "copper", 8), (0, 1, "copper", 5), (1, 1, "stone", 2.6), (2, 1, "stone", 6.4)): c.rect(x, y + d, x + 1, min(z, y + d + h), m, l)
        c.rect(x, z - 1, x + 1, z, "copper", 3.4)
        if z < y0 + 3: c.rect(x, z - 5, x + 1, z - 4, "stone", 2.4); c.rect(x, z - 4, x + 1, z - 3, "amber", 5.4 + (t % 96 > 14) * 1.4); c.rect(x, z - 3, x + 1, z - 2, "stone", 5.4); c.rect(x, z - 2, x + 1, z - 1, "copper", 5.4)
    for t in range(48, n + 1, 36): x = A(t); y = math.floor(g(x) + .5); c.rect(x, y + 4, x + 1, y + 15, "stone", 2.4); c.rect(x + 1, y + 4, x + 2, y + 15, "stone", 6); [c.rect(x + q, y + 6 - (q * s * 2) // 3, x + q + 1, y + 7 - (q * s * 2) // 3, "copper", 7) for q in (-3, 4)]
    p, q = sorted((A(n + 20), A(n + 18))); c.rect(p, y1 + 2, q, y1 + 21, "copper", 5.4); c.rect(p, y1 + 2, p + 1, y1 + 21, "copper", 7.4)      # 高头的侧板封口
    x = A(72); y = math.floor(g(x) + .5)                                    # 检修门：跟着坡歪的一块板，一只锁眼
    for q in range(22): z = math.floor(g(A(60 + q)) + .5); u = A(60 + q); c.rect(u, z + 5, u + 1, z + 14, "stone", 3.4 if 0 < q < 21 else 2.2); c.rect(u, z + 5, u + 1, z + 6, "stone", 2.2); c.rect(u, z + 13, u + 1, z + 14, "stone", 5.6)
    c.rect(A(77), math.floor(g(A(77)) + .5) + 8, A(77) + 2, math.floor(g(A(77)) + .5) + 10, "gold", 8)
    R = 17                                                                  # 扶手带离梯级多高
    P = [A(t) for t in range(0, n + 1, 60)]
    for x in P: y = math.floor(g(x) + .5); c.rect(x - 1, y - R + 3, x + 1, y - 1, "copper", 5); c.rect(x - 1, y - R + 3, x, y - 1, "copper", 8); c.rect(x - 2, y - 3, x + 2, y - 1, "copper", 6.4)
    for i in range(1, len(P) - 1, 2):                                       # 玻璃上只留几道竖的反光
        for o, w in ((9, 3), (15, 1)):
            for q in range(w): u = P[i] + s * (o + q); y = math.floor(g(u) + .5); c.rect(u, y - R + 5, u + 1, y - 3, "glass", 6)
    for d, l in ((0, 5.4), (1, 3.2), (2, 2), (3, 1)): [c.rect(x, math.floor(g(x) + .5) - R + d, x + 1, math.floor(g(x) + .5) - R + d + 1, "cloth", l) for x in range(min(A(-16), A(n + 16)), max(A(-16), A(n + 16)))]
    for X, Y, e in ((A(-16), y0, -s), (A(n + 16), y1, s)):
        o = c.disc(X, Y - R + 7.5, 7.5, 7.5); i = c.disc(X, Y - R + 7.5, 4.5, 4.5); h = (PA.xx - X) * e >= 0; k = o & ~i & h; c.put(k, "cloth", 2); c.put(k & (PA.yy < Y - R + 3), "cloth", 4); c.put(i & h, "copper", 4.6)
        p, q = sorted((X, X - e * 16)); c.rect(p, Y - R + 12, q, Y - R + 15, "cloth", 1.4); p, q = sorted((X + e * 8, X - e * 14)); c.rect(p, Y - 2, q, Y, "copper", 6); c.rect(p, Y - 2, q, Y - 1, "copper", 8.8)
