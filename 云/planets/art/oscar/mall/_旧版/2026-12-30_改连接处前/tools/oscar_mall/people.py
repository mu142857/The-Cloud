"""街上的人：都不是人类。八种身子，灰度档画的，颜色走 路人色.png（每种人、每个地方一行：最暗、最亮、受光边）。
一格里存两份光：红 = 光从图的左边来，绿 = 从右边来。走近哪盏灯就用朝那边的一份，身上一大块亮、一大块暗，亮边只在朝灯那侧（做法照 oscar_station_people.py）。
每种一行：前 8 格走路（朝右），后 4 格站着。每格 80×104，脚底在最后一行。"""
import math, numpy as np
from PIL import Image, ImageDraw
CW, CH, WALK, IDLE = 80, 104, 8, 4
DK, LO, MD, HI, TOP, WET, RIM = 34, 58, 96, 134, 172, 200, 255

class P:
    def __init__(s, k=.86, L=-1): s.a = np.zeros((CH, CW), np.uint8); s.k = k; s.L = L
    def f(s, pts, v, oval=False, line=0):
        k = s.k; im = Image.fromarray(s.a); d = ImageDraw.Draw(im); pts = [(round(40 + (x - 40) * k), round(CH - 1 - (CH - 1 - y) * k)) for x, y in pts]; line = max(1, round(line * k)) if line else 0
        if oval: d.ellipse(pts, fill=v)
        elif line: d.line(pts, fill=v, width=line)
        else: d.polygon(pts, fill=v)
        s.a = np.array(im)

def near(q, n): return np.convolve(np.pad(q, n // 2, "edge"), np.ones(n) / n, "valid")
def light(a, L, k=.86, low=26):
    """给一格灰度人打光。L = -1 光从左上来，1 从右上来。low：离地多高以下不勾亮边"""
    on = a > 0; H, W = a.shape; g = np.minimum(a, 172).astype(float)
    if not on.any(): return a
    yy, xx = np.mgrid[:H, :W].astype(float); solid = np.pad(on.astype(int), 2); fat = sum(np.roll(solid, (i, j), (0, 1)) for i in (-2, -1, 0, 1, 2) for j in (-2, -1, 0, 1, 2))[2:-2, 2:-2] >= 13
    core = on & fat; rows = np.nonzero(core.any(1))[0]; lo = np.array([np.nonzero(core[y])[0].min() for y in rows], float); hi = np.array([np.nonzero(core[y])[0].max() for y in rows], float)
    lo, hi = (np.interp(np.arange(H), rows, near(q, 7))[:, None] for q in (lo, hi)); u = np.clip((xx - (lo + hi) / 2) / np.maximum(4, (hi - lo) / 2), -1.3, 1.3) * L
    top = rows.min(); v = np.clip((yy - top) / (H - top), 0, 1); edge = -.30 + .95 * v
    g += np.where(u > edge, 34 - 26 * v, np.where(u > edge - .34, -6 - 10 * v, -34 - 14 * v)); g = np.clip(g, 32, 184)
    r = 2; q = np.pad(on.astype(float), r); q = sum(np.roll(q, (i, j), (0, 1)) for i in range(-r, r + 1) for j in range(-r, r + 1))[r:-r, r:-r]; gy, gx = np.gradient(q); face = (-gx * L * .78 + gy * .62) / (np.hypot(gx, gy) + 1e-6)
    pad = np.pad(on, 1); out = on & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:]); ok = out & fat & (H - yy > low) & (face > .62); seen = np.zeros_like(ok)
    for y, x in zip(*np.nonzero(ok)):                                      # 零碎几格不勾，免得成点子
        if seen[y, x]: continue
        st, grp = [(y, x)], []; seen[y, x] = True
        while st:
            b, c = st.pop(); grp.append((b, c))
            for p in range(max(0, b - 1), min(H, b + 2)):
                for z in range(max(0, c - 1), min(W, c + 2)):
                    if ok[p, z] and not seen[p, z]: seen[p, z] = True; st.append((p, z))
        if len(grp) >= 6: b, c = np.array(grp).T; g[b, c] = np.where((face[b, c] > .8) & (v[b, c] < .5), RIM, WET)
    return np.where(on, g, 0).astype(np.uint8)

def legs(p, x, hip, t, stride, w, foot, v=DK, bend=.3, idle=False):
    for k, vv in ((1, v), (0, v + 14)):
        a = t * 2 * math.pi + k * math.pi; dx = 0 if idle else math.sin(a) * stride; up = 0 if idle else max(0, math.cos(a)) * 5
        fx, fy = x + dx + (k * 4 - 2 if idle else 0), CH - 1 - up; kx, ky = x + dx * .4 + up * .8, hip + (CH - hip) * .52
        p.f([(x, hip), (kx, ky), (fx, fy - 2)], vv, line=w); p.f([(fx - w * .6, fy - 3), (fx + foot, fy - 2), (fx + foot, fy), (fx - w * .6, fy)], vv)

def coat(p, x, top, bot, w0, w1, sw, v=MD, lean=0):
    """大衣：左亮右暗，两道斜褶，下摆跟着步子摆"""
    q = [(x - w0 + lean, top), (x + w0 + lean, top), (x + w0 * 1.15 + lean * .6, top + (bot - top) * .3), (x + w1 + sw, bot - 1), (x + w1 * .3 + sw, bot + 1), (x - w1 * .5 + sw, bot - 1), (x - w1 + sw * .6, bot + 1), (x - w0 * 1.2 + lean * .6, top + (bot - top) * .35)]
    p.f(q, v); m = top + (bot - top) * .3; R = [(x + w0 + lean, top), (x + w0 * 1.15 + lean * .6, m), (x + w1 + sw, bot - 1)]; E = [(x - w0 + lean, top), (x - w0 * 1.2 + lean * .6, m), (x - w1 + sw * .6, bot)]; k = -p.L; far, lit = (R, E) if k > 0 else (E, R)
    p.f([(x + k * w0 * .3 + lean, top)] + far + [(x + k * w1 * .35 + sw, bot)], v - 30); p.f([lit[0], (x - k * w0 * .5 + lean, top + 1), (x - k * w0 * .7, bot - 12), lit[2], lit[1]], v + 28)
    p.f([(x - w0 * .1, top + (bot - top) * .4), (x + w0 * .25, top + (bot - top) * .42), (x + sw, bot - 2), (x - w1 * .2 + sw, bot - 3)], v - 22)

def arm(p, x, y, ln, t, v, w=5, amp=9, idle=False, k=0):
    a = 0 if idle else math.sin(t * 2 * math.pi + k * math.pi) * amp; p.f([(x, y), (x + a * .5 - 1, y + ln * .5), (x + a, y + ln)], v, line=w); p.f([(x + a - 2, y + ln - 1), (x + a + 3, y + ln + 4)], TOP, True); return x + a, y + ln

def snail(p, t, b, idle):
    legs(p, 36, 74, t, 7, 6, 7, idle=idle); arm(p, 41, 52, 20, t, DK, 5, 7, idle, 1); p.f([(12, 36 + b), (36, 64 + b)], LO, True); p.f([(15, 38 + b), (31, 57 + b)], MD, True); p.f([(19, 43 + b), (28, 53 + b)], LO, True); p.f([(22, 46 + b), (26, 50 + b)], HI, True)
    coat(p, 38, 42 + b, 86, 8, 11, math.sin(t * 6.28) * 2 * (not idle)); p.f([(34, 44 + b), (36, 26 + b), (42, 20 + b), (50, 21 + b), (54, 27 + b), (50, 32 + b), (45, 33 + b), (45, 44 + b)], HI); p.f([(44, 33 + b), (52, 31 + b), (54, 27 + b), (46, 28 + b), (42, 44 + b), (45, 44 + b)], LO)
    s = math.sin(t * 6.28) * 1.4
    for x in (43, 49): p.f([(x, 22 + b), (x + 2 + s, 9 + b)], MD, line=2); p.f([(x + s, 5 + b), (x + 5 + s, 10 + b)], TOP, True)
    x, y = arm(p, 36, 50 + b, 21, t, MD + 10, 5, 7, idle); p.f([(x - 5, y + 4), (x + 8, y + 4), (x + 9, y + 15), (x - 6, y + 15)], LO); p.f([(x - 5, y + 4), (x + 8, y + 4)], TOP, line=1)

def frog(p, t, b, idle):
    legs(p, 40, 82, t, 9, 8, 10, idle=idle); arm(p, 52, 66, 18, t, DK, 6, 8, idle, 1); coat(p, 39, 56 + b, 92, 17, 19, math.sin(t * 6.28) * 2 * (not idle), MD + 6)
    p.f([(18, 60 + b), (20, 46 + b), (28, 38 + b), (46, 37 + b), (58, 43 + b), (63, 50 + b), (59, 57 + b), (44, 62 + b), (26, 63 + b)], HI); p.f([(30, 63 + b), (44, 62 + b), (59, 57 + b), (63, 50 + b), (46, 53 + b), (30, 54 + b)], LO); p.f([(44, 52 + b), (62, 50 + b)], DK, line=1)
    p.f([(42, 30 + b), (53, 42 + b)], TOP, True); p.f([(47, 34 + b), (51, 38 + b)], DK, True); p.f([(33, 33 + b), (42, 42 + b)], MD, True)
    x, y = arm(p, 27, 64 + b, 17, t, MD + 16, 7, 7, idle); p.f([(x - 9, y + 3), (x + 9, y + 3), (x + 10, y + 14), (x - 10, y + 14)], DK + 10); p.f([(x - 9, y + 3), (x + 9, y + 3)], TOP, line=1); p.f([(x - 3, y), (x + 3, y + 3)], MD, line=1)

def heron(p, t, b, idle):
    legs(p, 36, 62, t, 12, 3, 9, LO, idle=idle); coat(p, 35, 32 + b, 70, 9, 13, math.sin(t * 6.28) * 2 * (not idle), MD, 1); p.f([(22, 62 + b), (12, 74 + b), (24, 72 + b), (32, 66 + b)], LO)
    n = 2 * math.sin(t * 12.56) * (not idle); p.f([(32, 36 + b), (33, 24 + b), (40, 16 + b), (39 + n, 8 + b), (45 + n, 7 + b), (46 + n, 16 + b), (41, 24 + b), (43, 36 + b)], HI); p.f([(41, 24 + b), (46 + n, 15 + b), (44 + n, 9 + b), (40, 20 + b), (38, 36 + b), (43, 36 + b)], LO)
    p.f([(37 + n, 4 + b), (47 + n, 13 + b)], TOP, True); p.f([(45 + n, 7 + b), (66 + n, 11 + b), (46 + n, 12 + b)], TOP - 20); p.f([(46 + n, 10 + b), (66 + n, 11 + b), (46 + n, 12 + b)], LO); p.f([(38 + n, 5 + b), (28 + n, 3 + b), (38 + n, 8 + b)], MD)
    p.f([(29, 33 + b), (45, 33 + b), (46, 40 + b), (30, 41 + b)], TOP - 14); p.f([(30, 40 + b), (25, 58 + b), (30, 59 + b), (35, 41 + b)], HI); arm(p, 34, 42 + b, 17, t, MD + 14, 4, 6, idle)

def moth(p, t, b, idle):
    legs(p, 38, 76, t, 7, 4, 6, idle=idle); s = math.sin(t * 6.28) * 2 * (not idle)
    p.f([(34, 34 + b), (20, 44 + b), (12 + s, 82), (18 + s, 90), (26, 86), (32 + s, 93), (40, 86), (46 + s, 91), (52 + s, 84), (48, 46 + b), (43, 34 + b)], MD); p.f([(42, 34 + b), (48, 46 + b), (52 + s, 84), (46 + s, 91), (40, 86), (38, 60 + b)], LO); p.f([(32, 36 + b), (21, 46 + b), (14 + s, 80), (20 + s, 84), (27, 58 + b)], HI)
    p.f([(18, 62 + b), (26, 71 + b)], LO, True); p.f([(20, 64 + b), (24, 69 + b)], TOP, True); p.f([(30, 30 + b), (48, 41 + b)], TOP - 22, True); p.f([(32, 18 + b), (50, 34 + b)], HI, True); p.f([(42, 21 + b), (50, 31 + b)], LO, True); p.f([(45, 23 + b), (49, 28 + b)], WET, True)
    for q in ((40, -4), (45, 6)): p.f([(q[0], 20 + b), (q[0] + q[1] * .6, 10 + b), (q[0] + q[1] * 1.8 + s * .5, 4 + b)], HI, line=2)

def bull(p, t, b, idle):
    legs(p, 38, 76, t, 9, 10, 9, idle=idle); arm(p, 55, 44, 30, t, DK, 9, 8, idle, 1); coat(p, 38, 30 + b, 88, 20, 19, math.sin(t * 6.28) * 1.6 * (not idle), MD - 4, 1); p.f([(18, 34 + b), (24, 25 + b), (44, 23 + b), (58, 32 + b), (56, 42 + b), (36, 38 + b), (20, 44 + b)], HI)
    p.f([(40, 15 + b), (60, 33 + b)], MD + 14, True); p.f([(52, 24 + b), (67, 27 + b), (68, 34 + b), (56, 36 + b)], MD); p.f([(64, 28 + b), (68, 34 + b), (56, 36 + b), (57, 32 + b)], DK); p.f([(45, 17 + b), (39, 8 + b), (45, 5 + b), (44, 9 + b), (51, 16 + b)], TOP); p.f([(56, 17 + b), (60, 8 + b), (66, 8 + b), (62, 12 + b), (60, 19 + b)], TOP - 30); arm(p, 23, 42 + b, 32, t, MD + 8, 9, 8, idle)

def axo(p, t, b, idle):
    legs(p, 40, 88, t, 6, 5, 6, idle=idle); coat(p, 40, 68 + b, 96, 7, 10, math.sin(t * 6.28) * 1.5 * (not idle), HI - 10)
    for s in (-1, 1):
        for k in range(3): p.f([(41 + s * 9, 60 + b), (41 + s * (17 + k), 50 + k * 7 + b + math.sin(t * 6.28 + k))], MD if s < 0 else LO, line=3)
    p.f([(29, 50 + b), (54, 70 + b)], TOP - 24, True); p.f([(44, 54 + b), (54, 69 + b)], LO, True); p.f([(46, 57 + b), (49, 61 + b)], DK, True); p.f([(33, 53 + b), (40, 58 + b)], TOP, True); arm(p, 36, 74 + b, 11, t, HI, 4, 5, idle)

def goat(p, t, b, idle):
    legs(p, 38, 74, t, 8, 5, 5, idle=idle); arm(p, 45, 46, 24, t, DK, 5, 8, idle, 1); coat(p, 38, 36 + b, 92, 11, 14, math.sin(t * 6.28) * 2.4 * (not idle), MD - 8, 2)
    p.f([(31, 38 + b), (35, 26 + b), (44, 19 + b), (52, 22 + b), (61, 32 + b), (58, 37 + b), (49, 34 + b), (47, 44 + b)], HI); p.f([(49, 34 + b), (58, 37 + b), (61, 32 + b), (50, 28 + b), (44, 42 + b), (47, 44 + b)], LO); p.f([(56, 37 + b), (57, 46 + b), (53, 38 + b)], MD)
    p.f([(44, 20 + b), (38, 11 + b), (28, 11 + b), (24, 18 + b)], TOP, line=3); p.f([(48, 21 + b), (45, 9 + b), (36, 6 + b)], TOP - 30, line=2); p.f([(40, 25 + b), (31, 29 + b), (40, 30 + b)], MD); x, y = arm(p, 34, 44 + b, 26, t, MD + 12, 5, 8, idle); p.f([(x, y - 14), (x + 3, CH - 1)], TOP - 40, line=2)

def jelly(p, t, b, idle):
    for k in range(5):
        x = 30 + k * 5; s = math.sin(t * 6.28 + k * 1.3) * 3; p.f([(x, 74), (x + s, 86), (x + s * 1.6 + 2, CH - 1)], (LO, DK, LO, DK, DK)[k], line=4)
    coat(p, 40, 50 + b, 84, 9, 14, math.sin(t * 6.28) * 2 * (not idle), MD); p.f([(20, 48 + b), (21, 34 + b), (28, 24 + b), (40, 20 + b), (52, 24 + b), (60, 35 + b), (61, 48 + b), (54, 44 + b), (48, 50 + b), (41, 45 + b), (34, 50 + b), (27, 44 + b)], HI)
    p.f([(44, 21 + b), (52, 24 + b), (60, 35 + b), (61, 48 + b), (54, 44 + b), (48, 50 + b), (50, 34 + b)], LO); p.f([(26, 30 + b), (36, 23 + b), (32, 32 + b), (26, 40 + b)], TOP); p.f([(40, 34 + b), (46, 41 + b)], WET, True); arm(p, 35, 56 + b, 20, t, MD + 16, 4, 6, idle)

SCALE = [.88, .84, .90, .86, .92, .84, .88, .86]
KINDS = [snail, frog, heron, moth, bull, axo, goat, jelly]
def cell(i, f, L):
    p = P(SCALE[i], L); idle = f >= WALK; t = f / WALK if not idle else 0
    KINDS[i](p, t, (1 if f % 4 in (1, 2) else 0) if not idle else (1 if f - WALK in (1, 2) else 0), idle); return light(p.a, L, SCALE[i])
def two(pair):
    """两份光拼成一张：红 = 左边来的，绿 = 右边来的"""
    a, b = pair; o = np.zeros(a.shape + (4,), np.uint8); o[..., 0] = a; o[..., 1] = b; o[..., 3] = (a > 0) * 255; return o
def sheet():
    im = np.zeros((CH * len(KINDS), CW * (WALK + IDLE), 4), np.uint8)
    for i in range(len(KINDS)):
        for f in range(WALK + IDLE): im[i * CH:(i + 1) * CH, f * CW:(f + 1) * CW] = two([cell(i, f, L) for L in (-1, 1)])
    return Image.fromarray(im)
LAW = [0, 1, 3, 6]                                                       # 兜帽大街那张图里用到的几行
def lawyers(hood):
    """律师是作者画的兜帽人：原来画死的亮边去掉，照同一套光重打"""
    w, h = hood.width // 8, hood.height // 10; a = np.array(hood); g = np.where(a[..., 3] > 127, np.maximum(a[..., 0], 1), 0); o = np.zeros((h * len(LAW), w * 8, 4), np.uint8)
    for r, k in enumerate(LAW):
        for f in range(8): q = g[k * h:k * h + h, f * w:f * w + w].astype(np.uint8); q = np.where(q > 190, 110, q); o[r * h:r * h + h, f * w:f * w + w] = two([light(q, L) for L in (-1, 1)])
    return Image.fromarray(o)

# 谁在哪：走的人在两头都有门或台阶的一段平地上来回；站着的人各有各的事。y 是脚底
# [种类, 走 x0, x1, y, 速度, 起点(0-1), 明暗组]；种类 "律师" 用兜帽大街那张图
MOVERS = [["律师3", 3420, 4180, 1344, 34, .36, "金"], ["律师0", 3420, 4180, 1344, 34, .7, "金"], [6, 3420, 4180, 1345, 27, .02, "金"],
 ["律师6", 1630, 1980, 1184, 32, .3, "广场"], [2, 1300, 3080, 1185, 30, .12, "广场"], [4, 1630, 3080, 1185, 22, .66, "广场"], [5, 1300, 3080, 1186, 36, .4, "广场"], [3, 1630, 3080, 1184, 26, .88, "广场"],
 [0, 60, 780, 1584, 20, .5, "老街"], [7, 760, 1680, 1374, 24, .25, "店"], [1, 760, 1680, 1375, 22, .75, "店"], [6, 760, 1680, 1374, 28, .5, "店"],
 [4, 2900, 4150, 1584, 24, .3, "后勤"], [1, 2900, 4150, 1585, 26, .8, "后勤"], [3, 370, 680, 1404, 22, .6, "楼上"], [5, 740, 1160, 1164, 26, .4, "楼上"], [2, 3310, 4200, 1164, 30, .5, "楼上"], [6, 1300, 3560, None, 28, .15, "桥"], ["律师1", 1300, 3560, None, 33, .62, "桥"]]
STAND = [[0, 1272, 1583, 1, "队"], [5, 1240, 1584, 1, "队"], [4, 1196, 1583, 1, "队"], [2, 1152, 1583, 1, "队"], [6, 1114, 1584, 1, "队"], [1, 1070, 1583, 1, "队"], [7, 1030, 1584, 1, "队"], [3, 1436, 1583, -1, "队"], [4, 1602, 1583, -1, "队"],
 [1, 432, 1740, 1, "地铁"], [3, 676, 1741, 1, "地铁"], [2, 780, 1373, -1, "店"], [5, 806, 1373, -1, "店"], [7, 1012, 1372, 1, "店"], [6, 1082, 1373, 1, "店"], [0, 2080, 1034, 1, "台"], [2, 2684, 1034, -1, "台"], [3, 2236, 1185, 1, "广场"], [5, 2270, 1186, -1, "广场"],
 [1, 3462, 1344, 1, "金"], [4, 3800, 1344, 1, "金"], [6, 4424, 1442, 1, "店"], [0, 1190, 773, 1, "楼上"], [7, 3680, 794, -1, "楼上"], [4, 3552, 1583, -1, "后勤"]]
# 明暗组：最暗、最亮、受光边（线性 0-255）。人比主角暗，主角才跳得出来
TONES = {"金": ("#100b0b", "#4c382b", "#a37b45"), "广场": ("#140d09", "#5c4122", "#c8974a"), "台": ("#1a1108", "#6e4c20", "#e0b45c"), "老街": ("#0c090a", "#3e302e", "#8c6a48"), "店": ("#0f0a0b", "#4c3630", "#a07248"), "队": ("#100a08", "#523928", "#a8723c"),
         "后勤": ("#0c0a0a", "#443530", "#8e6e48"), "楼上": ("#0b090a", "#3a302f", "#80664e"), "地铁": ("#090c0c", "#3a4440", "#8a9486"), "桥": ("#090708", "#30261f", "#94713a")}
def hx(s): return np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], float)
HUE = [(1, 1, 1), (.86, 1.04, .96), (1.12, .96, .92), (1.05, .92, 1.0), (1, 1, 1), (1.16, .92, .90), (.92, 1.0, .94), (.9, .98, 1.0)]      # 每种人的衣服偏一点自己的颜色
def dye(k, kind=0):
    """一种人在一个地方的三个颜色"""
    lo, hi, rm = map(hx, TONES[k]); hu = np.array(HUE[kind % 8]); return np.clip(np.stack([lo * hu, hi * hu, rm]), 0, 255).round()
def tone(im, pal, side=0.0):
    """folk.gdshader 里是同一套：side = 右边来的光占几成"""
    lo, hi, rm = pal; a = np.array(im); f = lambda g: np.where(g > 248, rm, np.where(g > 190, hi * .5 + rm * .5, lo + (hi - lo) * np.clip((g - 30) / 146, 0, 1)))
    a[..., :3] = f(a[..., 0:1].astype(float)) * (1 - side) + f(a[..., 1:2].astype(float)) * side; return Image.fromarray(a)
def side_of(lamps, x, y):
    """光从哪边来：0 左，1 右；灯在头顶是中间几档。crowd.gd 里是同一套"""
    pull = tot = 0.0
    for lx, ly in lamps:
        if abs(ly - y) > 46: continue
        g = lx - x; n = 1 / (1 + (g / 90) ** 2); pull += n * g / (abs(g) + 24); tot += n
    return 0.0 if not tot else math.floor(min(1, max(0, .5 + pull / tot * 1.6)) * 4 + .5) / 4
