"""法官：陆龟。伸着头是开庭，缩回去是休庭。三格共用一个身子，脖子是同一条皮、同样多的褶子，只是越缩挤得越密。
坐标同 folk：脚底正中 (0,0)，x 往右、y 往上，脸朝右。画板比别人宽，头伸得出去。"""
import math, numpy as np
from oscar_terminal.folk import F, CX, FY
from oscar_terminal.kit import K, M, curve, noise, rng
SKIN = "olive"
# 每一格：脖子中线（从壳里往头走）、两头的粗细、头挪了多少、领口塌了多少、假发后头那几卷的位置（x, y, 半径）
FRAMES = (
 dict(neck=[(8, 23), (17, 21), (27, 20.5), (36, 24), (42, 32), (46, 41)], r=(9.8, 5.6), head=(0, 0), sag=0, rolls=[(36, 41, 4.4), (33, 36, 4.2), (28.6, 32.6, 4), (23.6, 31.6, 3.5)]),
 dict(neck=[(5, 23), (12, 21.5), (19, 21), (25, 24), (29, 30), (31, 36)], r=(10.2, 6.8), head=(-15, -6), sag=2, rolls=[(20.6, 35.6, 4.4), (17, 33, 4.2), (12.4, 34.4, 3.8), (8.4, 37.6, 3.3)]),
 dict(neck=[(0, 23), (5, 22.4), (10, 22), (15, 22), (19, 22)], r=(10.8, 10), head=(-28, -14.6), sag=4, rolls=[(9.4, 30.6, 4.2), (10.4, 24.8, 4.1), (13.8, 19.6, 4), (19, 16.6, 3.8)], hid=True))
def between(t):
    """第 t 格，可以不是整数：0 伸着，1 缩一半，2 全缩进去。脖子重新均分成六点再插，头进了壳口才换成 hid 那副样子"""
    if t in (0, 1, 2): return FRAMES[int(t)]
    i = int(t); f = t - i; a, b = FRAMES[i], FRAMES[i + 1]; g = lambda p, q: (np.array(p) * (1 - f) + np.array(q) * f)
    def six(p): q = np.array(curve(p, False, 16)); s = np.r_[0, np.hypot(*np.diff(q, axis=0).T).cumsum()]; u = np.linspace(0, s[-1], 6); return np.c_[np.interp(u, s, q[:, 0]), np.interp(u, s, q[:, 1])]
    return dict(neck=[tuple(q) for q in g(six(a["neck"]), six(b["neck"]))], r=tuple(g(a["r"], b["r"])), head=tuple(g(a["head"], b["head"])), sag=float(g(a["sag"], b["sag"])), rolls=[tuple(q) for q in g(a["rolls"], b["rolls"])], hid=t > 1.8)
def pose(t, up=0.):
    """up：喘气时头和假发抬起来多少"""
    a = dict(between(t)); n = [list(q) for q in a["neck"]]
    for i, q in enumerate(n): q[1] += up * i / (len(n) - 1)
    a["neck"] = [tuple(q) for q in n]; a["head"] = (a["head"][0], a["head"][1] + up); a["rolls"] = [(x, y + up * .7, r) for x, y, r in a["rolls"]]; a["sag"] = a["sag"] - up * .8; return a
LEN = 58.; CREASE = (7, 11.6, 18, 27.5)                       # 褶子在皮上的位置：近壳的密，近头的疏。皮一共这么长
def strip(c, p, r0, r1):
    """沿中线的一条皮：每个格子在第几寸（0 到 1）、离中线多远（-1 上沿到 1 下沿）"""
    q = np.array(curve([(CX + x, FY - y) for x, y in p], False, 16)); d = np.stack([(c.X - x) ** 2 + (c.Y - y) ** 2 for x, y in q]); i = d.argmin(0); s = np.r_[0, np.hypot(*np.diff(q, axis=0).T).cumsum()]; u = s / s[-1]; g = np.gradient(q, axis=0); g /= np.hypot(*g.T)[:, None]; n = np.stack([-g[:, 1], g[:, 0]], 1)
    dx, dy = c.X - q[i, 0], c.Y - q[i, 1]; v = dx * n[i, 0] + dy * n[i, 1]; along = dx * g[i, 0] + dy * g[i, 1]; r = r0 + (r1 - r0) * u[i] ** .8; return u[i], v, r, n[i], (np.abs(along) < 2.2), s[-1]
def neck(f, a, hole):
    """脖子：根粗头细，一条连着的弧。皮有多长是死的，露在外头的短了，多出来的就堆成褶。壳口近我们这一边的厚边挡着脖子，所以口外头左边不画"""
    c = f.c; u, v, r, n, ok, L = strip(c, a["neck"], *a["r"]); w = np.clip(v / r, -1, 1); tight = 1 - L / 62; bend = u + w ** 2 * 2.6 / L; pos = [.06 + (q / LEN - .1) * 1.06 for q in CREASE]
    t = np.ones_like(u) * .5; amp = np.zeros_like(u)
    for i, q in enumerate(pos):                                                                       # 每两道褶之间是一卷鼓起来的皮：靠壳那头接光，往下一道缝里沉
        e = pos[i + 1] if i + 1 < len(pos) else q + .2; g = (bend >= q) & (bend < e); t[g] = ((bend - q) / (e - q))[g]; amp[g] = 1 - i * .13
    roll = np.sin(np.clip(t, 0, 1) * np.pi); b = ok & (np.abs(v) <= r + roll * amp * (1.1 + tight)); left = np.where(hole.any(1), hole.argmax(1), int(CX + 15))[:, None]; b &= c.X >= left; c.put(b, SKIN, 4.5); c.nx[b] = (n[..., 0] * w * .9)[b]; c.ny[b] = (n[..., 1] * w * .9)[b]
    c.l[b] += ((.4 - t) * 2.5 * amp * (amp > 0))[b]
    for i, q in enumerate(pos): g = b & (np.abs((bend - q) * L) < .86) & (w > -.86 + (i % 2) * .2) & (w < .95 - (i % 3) * .1); c.l[g] -= (1.35 + tight * .3) * (1 - i * .12)
    dep = np.clip(1 - (c.X - left) / 8., 0, 1); c.l[b] -= (dep * 2.0)[b]; c.l[b & hole & np.roll(hole & ~b, 3, 0)] -= .8; return b
def wattle(f, a):
    """下巴底下那层松皮：从下颌挂到胸口，两道长褶顺着往下走"""
    X, Y = a["head"]; k = 1 if X == 0 else .55; c = f.c; o = [q.copy() for q in (c.nx, c.ny, c.l)]; was = c.m == M[SKIN]
    w = f.R([(53 + X, 35 + Y), (49 + X, 28 + Y * .9), (43.4 + X * .95, 20.4 + Y * .6), (37 + X * .8, 14), (27 + X * .6, 10), (24 + X * .5, 16), (34 + X * .8, 24 + Y * .4), (42 + X, 36 + Y)], SKIN, 4.0, 4)
    e = w & was; c.nx[e] = (o[0] * .75 + c.nx * .25)[e]; c.ny[e] = (o[1] * .75 + c.ny * .25)[e]; c.l[e] = (o[2] * .55 + c.l * .45)[e]      # 跟脖子连成一片，只在下沿翻出来
    for p, d in (([(49 + X, 33 + Y), (47 + X, 26 + Y * .9), (41 + X * .9, 18 + Y * .5), (33 + X * .7, 12)], -1.0), ([(45.5 + X, 33 + Y), (43 + X, 27 + Y * .8), (38 + X * .9, 20 + Y * .5), (31 + X * .7, 15)], -.8)): m = f.c.path(f.P(p), 1, True) & w; f.c.l[m] += d; q = np.roll(m, -1, 1) & w & ~m; f.c.l[q] += .5 * k
    return w
def shell(f):
    """壳：一大块弧面，上头六片甲。甲缝是凹下去的软线，缝的下沿接一点光；每片当中再鼓一点"""
    c = f.c; b = f.R([(-46, 0), (-47, 13), (-40, 30), (-25, 43), (-7, 47), (6, 44), (14, 38), (18, 22), (17, 0)], "wood", 2.7, 11)
    for x, y, rx, ry in ((-31, 27, 9, 7), (-16, 34, 9, 7), (-1, 34, 7, 7), (-33, 14, 7, 5), (-17, 16, 9, 6), (-2, 17, 7, 7)): c.l[c.disc(CX + x, FY - y, rx, ry) & b] += .3; c.l[c.disc(CX + x + 1, FY - y - 1, rx * .55, ry * .5) & b] += .25
    for z in ([(-42, 21), (-34, 20), (-25, 24), (-12, 25), (4, 25)], [(-25, 24), (-25, 33), (-21, 43)], [(-8, 25), (-9, 35), (-6, 46)], [(-26, 23), (-26, 16), (-25, 10)], [(-9, 25), (-9, 17), (-10, 10)], [(-46, 9), (-30, 10), (-12, 9.6), (4, 9), (17, 9)]):
        g = c.path(f.P(z), 1, True) & b; c.l[g] -= .95; q = (np.roll(g, 1, 0) | np.roll(g, 1, 1)) & b & ~g; c.l[q] += .4
    return b
def mouth(f):
    """壳口：翻起来的一圈厚边，外沿接光，里沿往下折；里头是黑的"""
    c = f.c; rim = f.R([(4, 42), (11, 43.5), (18, 39), (22.5, 31), (23, 20), (19.5, 10), (13, 4), (6, 5), (2.4, 13), (1.4, 25), (2, 35)], "wood", 4.1, 3); hole = c.blob(f.P([(10, 38.6), (15, 37), (18.4, 31), (19.4, 22), (17, 13), (12.6, 8), (8.6, 10), (6.4, 17), (6, 27), (7.2, 35)]))
    inner = (np.roll(hole, -1, 1) | np.roll(hole, 1, 0)) & rim & ~hole; c.l[inner] -= .8; c.put(hole, "wood", .5, .15); return rim, hole
def curl(f, x, y, r, l=6.6):
    """假发的一卷：鼓的，当中一个窝，下沿压暗"""
    q = f.O(x, y, r, r * .86, "bone", l, 3); f.S([(x - r * .45, y + .3), (x + r * .45, y + .3), (x, y - r * .42)], -1.5, q); return q
def cast(f, b, on, dx=1, dy=2, d=-1.3): q = np.roll(np.roll(b, dy, 0), dx, 1) & ~b & on; f.c.shade(q, d)
def collar(f, a):
    """领口：绕着脖子根的一圈厚布。从壳口下沿兜过脖子底下，再往上收到胸前"""
    s = a["sag"]; c = f.c
    r = f.R([(-9, 0), (-6, 9), (1, 15 - s * .5), (12, 11 - s * .6), (24, 9 - s), (34, 11 - s), (41, 9 - s * .5), (44, 0)], "cloth", 2.0, 7)
    for x0, y0, x1 in ((15, 9, 11), (36, 9, 39)): f.fold(r, x0, y0 - s * .6, x1, 1, 4, -.8)
    b = f.R([(0, 19 - s * .4), (4, 12.6 - s * .7), (12, 7.4 - s * .8), (22, 5.6 - s * .8), (32, 7.6 - s), (37.6, 12 - s), (39.4, 15 - s), (37.6, 16.6 - s), (31.6, 13.4 - s), (22, 11.8 - s), (14, 12.8 - s), (8, 17 - s), (4.4, 22 - s * .6)], "cloth", 3.5, 3)
    u = np.roll(b, 2, 0) & r & ~b; c.l[u] -= .9; g = c.path(f.P([(4, 17 - s * .6), (12, 10 - s * .8), (22, 8.4 - s), (33, 11 - s)]), 1, True) & b; c.l[g] -= .5; return r | b
def jabot(f, a):
    """白领巾：打结压在领口上，下头两片往两边散"""
    s = a["sag"]
    for p, l in (([(25.6, 11 - s), (22, 5 - s * .4), (22.4, 0), (29.6, 0), (30, 6 - s * .4), (29.4, 11 - s)], 5.2), ([(28, 11 - s), (28.4, 5 - s * .4), (30, 1), (36, 2), (34.4, 7 - s * .4), (31.6, 11.4 - s)], 5.9)): q = f.R(p, "bone", l, 2); x = sum(t[0] for t in p) / len(p); f.fold(q, x, 9 - s, x - .6, 1, 1.8, -.7)
    f.R([(24.8, 13 - s), (28.4, 14 - s), (32.2, 13.4 - s), (32, 9.8 - s), (28.4, 9 - s), (25, 9.8 - s)], "bone", 6.3, 2)
def head(f, X, Y):
    g = lambda p: [(x + X, y + Y) + tuple(t) for x, y, *t in p]; s = SKIN
    h = f.c.round(f.c.blob(f.P(g([(39, 37), (39, 45), (44, 50.5), (52, 50.5), (58, 46.5), (61.5, 41), (61, 36.4), (57, 34.6), (50, 32.6), (43, 32.6)]))), s, 5, 5, 1.0, False)
    f.S(g([(42, 35.6), (52, 36.4), (61, 37), (56, 33), (44, 31)]), -.9, h); f.L(g([(60.6, 37.6), (56, 38.2), (51, 37.4), (48.4, 35.6)]), s, 2.0); f.S(g([(57, 45), (61, 41.5), (61, 38.6), (57.5, 39.6)]), .7, h); f.D(58.4 + X, 42.4 + Y, .8, .7, s, 1.6)      # 喙、嘴角往下撇、鼻孔
    f.S(g([(47.6, 45.4), (56, 45.2), (55, 40.4), (49, 40.4)]), -.6, h); f.D(52.4 + X, 42.4 + Y, 1.7, 1.2, s, .8); f.L(g([(49.4, 44), (52.4, 44.4), (55.6, 43.2)]), s, 6.2); f.L(g([(49.6, 40.6), (52, 39.8), (54.6, 40.4)]), s, 3); return h      # 耷拉着的眼皮、眼袋
def wig(f, a, on):
    """假发：前额压一圈，后脑勺两排卷，再顺着脖子的弧垂下去。压着脖子和脸的地方落一道影"""
    c = f.c; X, Y = a["head"]; g = lambda p: [(x + X, y + Y) for x, y in p]; crown = [(38, 38), (34.6, 43), (35.4, 50), (40.6, 55.4), (48.4, 57), (55, 54.4), (56.4, 49.6), (52, 48.2), (47.6, 46.4), (46, 42)]
    row = [(44, 54.6, 3.4), (38.6, 51.4, 3.8), (36.6, 46, 4)]; side = [(43.6, 43.6, 3.7), (42.2, 38, 3.7), (41, 33, 3.3)]
    if a.get("hid"): side = [(54.6, 47, 3.8), (53.4, 41.4, 3.9), (49.6, 36.4, 3.8), (45.4, 41, 3.8)]      # 没有脸撑着了，两边的卷往中间塌，把壳口堵上
    every = [(x, y, r) for x, y, r in a["rolls"]] + [(x + X, y + Y, r) for x, y, r in row + side]
    P = c.blob(f.P(g(crown)))
    for x, y, r in every: P = P | c.disc(CX + x, FY - y, r, r * .9)
    cast(f, P, on, 1, 3, -1.2); cast(f, P, on, 1, 1, -.5); f.c.round(c.blob(f.P(g([(41, 48), (38, 44), (38, 36), (43, 32), (50, 35), (54, 42), (54, 48)] if a.get("hid") else [(41, 48), (38, 44), (38, 36), (43, 32), (46, 40), (46, 48)]))), "bone", 5, 2, 1.0, False)
    for x, y, r in a["rolls"][::-1]: curl(f, x, y, r)
    f.R(g(crown), "bone", 6.5, 5)
    for p in ([(42.4, 51), (46, 53.4), (50.6, 53.6), (54.6, 51.4)], [(43.6, 48.4), (47.4, 50.4), (52, 50.6)]): m = c.path(f.P(g(p)), 1, True); c.l[m & (c.m == M["bone"])] -= .8; q = np.roll(m, 1, 0) & (c.m == M["bone"]) & ~m; c.l[q] += .4
    for x, y, r in row[::-1] + side[::-1]: curl(f, x + X, y + Y, r, 6.9)
def gavel(f):
    f.R([(43, 0, 1), (61, 0, 1), (60, 3, 1), (44, 3, 1)], "wood", 3, 1); f.T([(40, 13), (50, 8)], 1.4, 1.4, "wood", 5, 1); f.R([(45, 4, 1), (59, 4, 1), (59, 12, 1), (45, 12, 1)], "wood", 5, 4); [f.R([(x, 3, 1), (x + 3, 3, 1), (x + 3, 13, 1), (x, 13, 1)], "wood", 6.4, 3) for x in (44, 57)]
def hand(f):
    """按着槌柄的一只爪：手背一团，三个厚趾头搭在柄上"""
    f.T([(33, 8), (37, 9), (40, 11)], 3.4, 2.8, "cloth", 2.6, 3); f.R([(37.4, 9.4), (37.6, 14), (41, 16.4), (45, 15), (46, 11.6), (43, 9)], SKIN, 4.6, 3)
    for x, y in ((41, 11.4), (43.6, 10.8), (46, 11)): f.O(x, y, 1.6, 2.4, SKIN, 5, 2)
def tortoise(o=None):
    a = pose((o or {}).get("frame", 0), (o or {}).get("up", 0.)); f = F(); f.c = K(150, 112); c = f.c; shell(f); rim, hole = mouth(f); hid = a.get("hid", False); L = lambda n: c.m == M[n]
    neck(f, a, hole)
    if not hid: wattle(f, a); face = head(f, *a["head"])
    q = collar(f, a); cast(f, q, L("wood"), 1, 1, -.5); jabot(f, a); wig(f, a, L(SKIN) | (L("wood") if hid else False)); near = lambda ax: np.any([np.roll(c.m > 0, k, ax) for k in (1, 2)], 0) & np.any([np.roll(c.m > 0, -k, ax) for k in (1, 2)], 0); c.put((c.m == 0) & near(0) & near(1) & c.box(0, 0, 150, FY - 12), SKIN, 2.4, .5); q = L(SKIN); q &= ~face if not hid else True; c.l[q] = np.maximum(c.l[q], 1.9 - .9 * hid); gavel(f); hand(f); return f
