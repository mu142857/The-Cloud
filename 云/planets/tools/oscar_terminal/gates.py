"""八扇星球门。每扇门的形状、料子都不同，门洞里是那颗星球自己的图（far.world），光也是那颗星球的颜色。
共同的一样东西：门槛都是站里那条铜，铜里嵌着一线折跃光，说明它们是同一套机器。
每扇门分三步：框（画在墙上，和墙一起打光）→ 洞（打完光挖掉）→ 上头（长在框上、挡在洞前面的藤、根、雪）。"""
import math, numpy as np
from .nature import *
from . import far as F
FL = 238
GLOW = {"forest": (0, 92, 80, 110, 1.0), "river": (18, 40, 90, 90, .9)}
class Gate:
    """一扇门：id、正中、洞的顶、洞半宽、光、牌子、门里的图往上挪几行"""
    def __init__(s, id, x, top, half, tint, sign, words, dy=-6, cx=240, wx=None): s.id, s.x, s.top, s.half, s.tint, s.sign, s.words, s.dy, s.cx, s.wx = id, x, top, half, tint, sign, words, dy, cx, wx; s.hole = None; s.L = []; s.rays = []
    def room(s, w=560):
        """门里那一间：图宽 w，正中对着门正中"""
        im = F.world(s.id, 480, s.wx); o = Image.new("RGBA", (w, 270)); a = round(w / 2 - s.cx); [o.alpha_composite(q, (max(0, x), 0), (max(0, -x), 0)) for q, x in ((im.transpose(0), a - 480), (im.transpose(0), a + 480), (im, a)) if x < w and x > -480]; o = o.crop((0, s.top - 2 - s.dy, w, FL - s.dy)); g = GLOW.get(s.id); return F.glow(o, w / 2 + g[0], g[1], *g[2:]) if g else o
def sill(c, x, w, y=FL):
    """门槛：一条铜，正中嵌一线折跃光"""
    c.rect(x - w, y - 4, x + w, y, "brass", 3.6); bevel(c, x - w, y - 4, x + w, y, 1, False); c.rect(x - w + 4, y - 3, x + w - 4, y - 2, "warp", 7.4, 0)
def tag(c, x, y, t, m="slate", l=2.4, ink="bone", hang=None, frame_="brass"):
    """三语牌子。(x, y) 是牌子顶边正中。hang：从第几行吊下来；没有就是两颗钉子钉在墙上。返回 (左, 上, 右, 下)"""
    f = ImageFont.truetype(str(FONT), 12); w = max(28 * len(t[0]) // 2 + 6, *(sum(int(f.getlength(q)) for q in s) for s in t[1:])) + 12; a, b = round(x - w / 2), round(x + w / 2); z = y + 44
    if hang is not None: [(vbar(c, v, hang, y + 1, 1, 3.2, "iron"), c.rect(v - 1, y - 2, v + 2, y + 1, "brass", 4.4)) for v in (a + 7, b - 8)]
    c.shade(c.box(a + 2, z, b + 3, z + 4), -.9); c.rect(a, y, b, z, m, l); rough(c, c.box(a, y, b, z), .4, 24, 7, a); bevel(c, a, y, b, z, 2, False)
    if frame_: c.rect(a, y, b, y + 1, frame_, 4.6); c.rect(a, z - 1, b, z, frame_, 3)
    [c.rect(v, y + 3, v + 1, y + 4, "iron", 5) for v in (a + 3, b - 4)] if hang is None else 0
    words(c, t[0], x, y + 3, ink, 6.4, 12, 4, .5, "m", -1.4); words(c, t[1], x, y + 17, ink, 5.6, 12, 0, .5, "m", -1.2); words(c, t[2], x, y + 30, ink, 5.6, 12, 0, .5, "m", -1.2); return a, y, b, z
# ---- 森林：根从门里顶出来，把石头门框顶裂了 ----
def forest(x): return Gate("forest", x, 88, 50, "leafl", None, ("森林", "FOREST", "FORÊT"), -4, 176, 0)
def forest_frame(c, g):
    x = g.x; w = np.round(noise(c.h, 3, 9, 13, 5)[:, 1] * 1.6)[:, None]; g.hole = ((c.disc(x + 1, g.top + 46, 47, 46) & (c.Y < g.top + 46)) | (np.abs(c.X - x - w) < 47) & (c.Y >= g.top + 46)) & (c.Y < FL)
    out = ((c.disc(x + 1, g.top + 46, 66, 64) & (c.Y < g.top + 46)) | (np.abs(c.X - x + w) < 65) & (c.Y >= g.top + 46)) & (c.Y < FL)
    # 门框外头是一堵老毛石墙墩，上沿塌得高低不平
    z = noise(3, c.w, 19, 9, 11)[1] * 7 + noise(3, c.w, 7, 9, 12)[1] * 2.5; top = 58 + np.abs(np.arange(c.w) - x) ** 1.35 * .075 + z; wall = (c.Y > top[None]) & (np.abs(c.X - x + noise(c.h, 3, 9, 17, 13)[:, 1][:, None] * 5) < 88) & (c.Y < FL)
    c.shade(np.roll(wall, 5, 1) & ~wall, -.8); c.put(wall, "slate", 3.0); V.grain(c, wall, 14); up = wall & ~np.roll(wall, 1, 0) & (c.Y < 80) & (np.abs(c.X - x) < 84); c.ny[up] = -1; c.l[up] += .8; stones(c, wall, 15, 25, 15, 0, .9); mossy(c, wall, 16, .42, "moss", 3.2, 7)
    frame(c, g.hole, out, "slate", 4.0, 17, 5, 3); b = out & ~g.hole; stones(c, b, 18, 24, 17, .1, .5); mossy(c, b, 19, .3, "moss", 3.6, 5)
    # 顶裂的那一道：右上角的石头被推开，缝里是黑的
    q = c.blob([(x + 28, g.top + 12), (x + 38, g.top - 2), (x + 46, g.top - 22), (x + 53, g.top - 21), (x + 47, g.top), (x + 39, g.top + 17)]); c.put(q, "slate", .5, .3)
    g.L = [Light(x, 176, 2.3, 58, 26, "leafl", None, 1, 16), Light(x, 110, .8, 50, 24, "leafl", None, 1, 20)]; g.rays = [(x - 22, 5, .5, (40, 88, 54), 30), (x + 2, 10, .75, (40, 88, 54), 36), (x + 27, 4, .4, (40, 88, 54), 26)]; sill(c, x, 50)
def forest_over(c, g):
    x = g.x
    for v, h in ((x - 84, 26), (x + 74, 22)): fern(c, v, FL + 1, v, h)            # 地上两丛蕨在根后头
    for p, a, b, s, e in (([(x + 40, FL + 1), (x + 47, 208), (x + 44, 170), (x + 52, 132), (x + 45, 100), (x + 49, 66), (x + 64, 34), (x + 58, -8)], 9.5, 6, 1, FL + 1), ([(x - 38, FL + 2), (x - 48, 216), (x - 57, 184), (x - 50, 146), (x - 60, 108), (x - 48, 76), (x - 18, 64), (x + 16, 74), (x + 38, 92)], 8.5, 3, 2, FL + 1),
        ([(x - 57, 120), (x - 72, 92), (x - 70, 58), (x - 86, 28), (x - 82, -8)], 5.5, 3.5, 3, None), ([(x + 50, 74), (x + 70, 68), (x + 92, 78), (x + 116, 70), (x + 132, 78)], 4.2, 1.2, 4, None)): root(c, p, a, b, s * 7, end=e)
    for p, a, b, s in (([(x + 41, 222), (x + 58, 230), (x + 78, 234), (x + 104, FL + 1), (x + 131, FL + 3)], 6, 1.4, 5), ([(x + 44, 226), (x + 62, 236), (x + 80, FL + 6), (x + 93, FL + 12)], 5, 1.6, 6), ([(x - 40, 224), (x - 58, 231), (x - 80, 233), (x - 101, FL), (x - 122, FL + 4)], 6, 1.4, 7), ([(x - 42, 228), (x - 54, FL + 2), (x - 68, FL + 9), (x - 88, FL + 13)], 4.6, 1.4, 8), ([(x + 36, 226), (x + 22, 233), (x + 6, 234), (x - 9, FL)], 4, 1.2, 9), ([(x - 36, 230), (x - 22, 236), (x - 12, FL + 5)], 3.4, 1.2, 10)): root(c, p, a, b, s * 7)
    for v, y, n in ((x - 34, 74, 44), (x - 21, 66, 24), (x + 6, 70, 33), (x + 24, 80, 19), (x + 62, 70, 58), (x - 78, 60, 70), (x + 84, 74, 36)): vine(c, v, y, n, v)
    for v, y, h in ((x - 66, 70, 15), (x + 96, FL + 2, 15), (x + 22, 58, 14)): fern(c, v, y, v, h)
# ---- 河岸：一轮圆门，水从门里漫出来 ----
def river(x): return Gate("river", x, 98, 69, "moon", None, ("河岸", "RIVERBANK", "RIVAGE"), 62, 318, 0)
def river_frame(c, g):
    x = g.x; cy = 166; g.hole = c.disc(x, cy, 67, 67) & (c.Y < FL - 10); out = c.disc(x, cy, 86, 86) & (c.Y < FL)
    z = noise(c.h, 3, 9, 21, 31)[:, 1][:, None] * 4; T = 60 + noise(3, c.w, 40, 9, 32)[1] * 3; wall = (np.abs(c.X - x + z) < 98) & (c.Y > T[None]) & (c.Y < FL); c.shade(np.roll(wall, 5, 1) & ~wall, -.8); c.put(wall, "slate", 2.7); V.grain(c, wall, 33); stones(c, wall, 34, 34, 12, 0, .7); up = wall & ~np.roll(wall, 1, 0) & (c.Y < 80) & (np.abs(c.X - x) < 84); c.ny[up] = -1; c.l[up] += 1
    V.band(c, x - 101, x + 101, 54, 9, 3.8, 35, 5, "slate"); mossy(c, c.box(x - 101, 54, x + 101, 63), 36, .5, "moss", 3.4, 5)
    c.shade(out & ~g.hole, 0); b = frame(c, g.hole, out, "slate", 4.4, 37, 6, 4); a = np.arctan2(c.Y - cy, c.X - x); r = rng(38); t = -math.pi; lev = c.l.copy() * 0
    while t < math.pi:                                                     # 一圈楔形石，宽窄不同，缝朝着圆心
        w = r.uniform(.17, .3); q = b & (a >= t) & (a < t + w); c.l[q] += r.normal(0, .3); d = np.hypot(c.X - x, c.Y - cy); e = b & (np.abs(a - t) * d < .75) & (d > 71); c.l[e] -= .9; c.l[np.roll(e, 1, 1) & b & ~e] += .4; t += w
    y = FL - 34; wet = (wall | out) & ~g.hole & (c.Y > y + noise(3, c.w, 17, 9, 39)[1][None] * 5); c.l[wet] -= .7; mossy(c, wet, 40, .55, "moss", 2.6, 4)
    for i, (h, w) in enumerate(((10, 78), (5, 92))): c.rect(x - w, FL - h, x + w, FL - h + 6, "slate", 3.2); c.ny[FL - h, x - w:x + w] = -1; c.l[FL - h, x - w:x + w] += 1.2
    g.L = [Light(x + 6, 150, 2.2, 60, 28, "moon", None, 1, 20), Light(x, 212, 1.3, 50, 24, "moon", None, 1, 30)]; g.rays = [(x - 40, 4, .5, (52, 96, 140), 26), (x - 14, 6, .8, (62, 112, 156), 36), (x + 9, 12, 1.0, (70, 122, 164), 40), (x + 36, 5, .6, (52, 96, 140), 30), (x + 66, 3, .35, (40, 80, 120), 22)]
    c.rect(x - 60, FL - 13, x + 60, FL - 9, "brass", 3.4); bevel(c, x - 60, FL - 13, x + 60, FL - 9, 1, False)
def river_over(c, g):
    x = g.x
    for v, n in ((x - 88, 40), (x - 70, 26), (x + 66, 34), (x + 90, 52), (x - 97, 62)): vine(c, v, 60, n, v + 1, 4, 2.8, 5)
    fern(c, x - 92, FL + 1, 5, 18, 5, 3); reeds(c, x + 82, x + 99, FL + 1, 6, 6, (24, 44), "moss", 3.2)
def river_live(c, g, t=0.):
    """水：盖住门槛，从两级台阶上一层层摊下来，再在地上漫开。t：晃到一圈的几成"""
    w_ = math.sin(t * math.tau); w2 = math.cos(t * math.tau); x = g.x; X = np.arange(c.w); z = noise(3, c.w, 9, 9, 41)[1]; z2 = noise(3, c.w, 23, 9, 42)[1]
    for y0, y1, w, l in ((FL - 13, FL - 10, 64, 5.4), (FL - 10, FL - 5, 68, 3.6), (FL - 5, FL, 80, 3.4)):
        e = w + z2 * 5 + z * 2; b = (np.abs(X - x)[None] < e[None]) & (c.Y >= y0) & (c.Y < y1); c.put(b, "moon", l, .35); n = np.roll(noise(c.h, c.w, 24, 1.3, 43 + y0), round(w_ * 5), 1) + np.roll(noise(c.h, c.w, 9, 1.1, 44 + y0), round(w2 * 3), 1) * .4; c.l[b] += (np.round(n * 2) / 2 * .7)[b]; c.l[b & (c.Y < y0 + 1)] += 1.5
    b0 = np.abs(X - x) / 126. + z2 * .10; t = np.clip(1 - b0 ** 2, 0, 1) ** .5; B = FL + np.round(t * 24 + z * 1.4 * (t > 0)); b = (c.Y >= FL - 1) & (c.Y < B[None]) & (t > .02)[None]; c.put(b, "slate", 1.7, .3); c.q[b] = .5; c.t[b] = M["moon"]
    n = np.roll(noise(c.h, c.w, 40, 2.6, 44), round(w2 * 6), 1); fall = np.clip(1 - np.abs(c.X - x) / 110, 0, 1); c.l[b & (n > .45)] += .6; c.l[b] += (fall * 1.5 * np.clip(1 - (c.Y - FL) / 30, 0, 1))[b]
    for k, (dx, w) in enumerate(((-38, 3), (-17, 5), (4, 9), (27, 4), (45, 3))):      # 月光和门洞在水里拉成几缕竖的
        p_ = t * math.tau; W_ = w * (.7 + .3 * np.sin(c.Y * 1.3 + k + p_)); q = b & (np.abs(c.X - x - dx - np.round(np.sin(c.Y * .9 + k * 2 + p_) * 1.4)) < W_) & (c.Y < FL + 8 + w * 1.6); c.l[q] += 2.2; c.q[q] = .8
    ed = b & ~np.roll(b, -1, 0); g_ = noise(3, c.w, 21, 9, 45)[1] > -.3; c.l[ed & g_[None]] += 1.2; c.shade(np.roll(b, 2, 0) & ~b & (c.Y > FL), -.6)
# ---- 芦苇地：芦苇捆扎成的尖拱，门槛缝里也长 ----
def reed(x): return Gate("reed", x, 70, 50, "noon", None, ("芦苇地", "REED FIELDS", "ROSELIÈRE"), 14, 150, 700)
def para(c, x, w, top, y1=FL): v = np.clip((c.Y - top) / (y1 - top), 0, 1); return (np.abs(c.X - x) < w * v ** .56) & (c.Y > top) & (c.Y < y1)
def bundle(c, p, r, seed=0, l=4.6, ties=()):
    """一捆芦苇：顺着捆的方向一根根的细纹，隔一段勒一道绳，勒住的地方细下去"""
    q = curve(p, False, 14); b = np.zeros((c.h, c.w), bool); u = np.zeros((c.h, c.w)); s_ = np.zeros((c.h, c.w)); D = np.full((c.h, c.w), 1e9); n = len(q)
    for i, (x, y) in enumerate(q):
        t = i / (n - 1); k = 1 - .2 * max([math.exp(-((t - v) * 40) ** 2) for v in ties] + [0]); a = q[max(0, i - 1)]; e = q[min(n - 1, i + 1)]; h = math.hypot(e[0] - a[0], e[1] - a[1]) + 1e-6; X0, X1, Y0, Y1 = max(0, int(x - r - 3)), min(c.w, int(x + r + 4)), max(0, int(y - r - 3)), min(c.h, int(y + r + 4))
        if X1 <= X0 or Y1 <= Y0: continue
        S = (slice(Y0, Y1), slice(X0, X1)); dx, dy = c.X[S] - x, c.Y[S] - y; d = np.hypot(dx, dy); m_ = d < np.minimum(D[S], r * k + .3); D[S] = np.where(m_, d, D[S]); b[S] |= m_; u[S] = np.where(m_, (-dx * (e[1] - a[1]) + dy * (e[0] - a[0])) / h / r, u[S]); s_[S] = np.where(m_, t, s_[S])
    c.round(b, "reed", l, max(2, r * .8)); g = noise(3, 400, 1.6, 9, seed)[1]; L_ = g[np.clip((u + 1.2) * 14 + 40 * 0, 0, 399).astype(int)]; w = noise(c.h, c.w, 9, 9, seed + 3); c.l[b] += (np.round(L_ * 2) / 2 * .75 + w * .3)[b]
    for v in ties: t = b & (np.abs(s_ - v) < 1.7 / n * 1.6); c.put(t, "leather", 3.6); c.nx[t] = 0; c.l[t & (u < -.2)] += .9; c.l[t & (u > .5)] -= .8; c.shade(b & ~t & (np.abs(s_ - v) < 2.8 / n * 1.6), -.7)
def reed_frame(c, g):
    x = g.x; g.hole = para(c, x, 47, g.top); w1 = 86; mat = para(c, x, w1, g.top - 36) & ~g.hole
    c.shade(np.roll(mat, 5, 1) & ~mat, -.8); c.put(mat, "reed", 2.9); n = noise(c.h, c.w, 2.2, 33, 51); c.l[mat] += (np.round(n * 2) / 2 * .55)[mat]                     # 编席的墙：竖着的苇秆，几道横绑
    for y, j in ((100, 0), (133, 1), (163, 2), (199, 3)): q = mat & (np.abs(c.Y - y - noise(3, c.w, 29, 9, 52 + j)[1][None] * 2) < 1.6); c.put(q, "leather", 3.4); c.l[q & ~np.roll(q, 1, 0)] += 1; c.shade(np.roll(q, 2, 0) & mat & ~q, -.7)
    e = lambda s, w, t: [(x + s * w * v ** .56, t + (FL - t) * v) for v in (1, .84, .66, .48, .3, .15, .05, .0)]
    for s in (-1, 1): q = e(s, w1, g.top - 36); bundle(c, q[:-1] + [(x - s * 9, g.top - 56)], 7, 53 + s, 4.0, (.12, .33, .55, .78, .93))
    for s in (1, -1): q = e(s, 52, g.top - 6); bundle(c, q[:-1] + [(x - s * 6, g.top - 22)], 6, 56 + s, 5.0, (.09, .27, .49, .7, .92))
    r = rng(57)
    for i in range(15): t = r.uniform(-1, 1); a = tube(c, [(x + t * 5, g.top - 50), (x + t * 13, g.top - 66), (x + t * 24, g.top - 70 - r.uniform(0, 12) + abs(t) * 8)], 1.3, .7, 8); c.put(a, "reed", 4.6 + r.normal(0, .7))      # 尖上散开的一把
    g.L = [Light(x, 180, 2.5, 60, 26, "noon", None, 1, 14), Light(x, 112, 1.0, 50, 24, "noon", None, 1, 8)]; g.rays = [(x - 24, 5, .55, (120, 112, 62), 28), (x - 2, 11, .9, (132, 124, 70), 38), (x + 24, 5, .6, (120, 112, 62), 30)]; sill(c, x, 48)
def reed_live(c, g, t=0.):
    a, b = (.035 * math.sin(t * math.tau + p) for p in (0, 1.3)); x = g.x; reeds(c, x - 92, x - 47, FL + 1, 17, 61, (36, 84), "reed", 5.2, -.10 + a); reeds(c, x + 46, x + 82, FL + 1, 14, 62, (30, 74), "reed", 5.0, .12 + b); reeds(c, x - 46, x - 24, FL, 6, 63, (18, 44), "moss", 4.4, -.05 + a, .2); reeds(c, x + 18, x + 42, FL, 5, 64, (14, 34), "moss", 4.4, .1 + b, .2)
def reed_over(c, g):
    x = g.x
    for a, b in ((x - 98, x - 40), (x + 36, x + 90)): crackfloor(c, a, b, a)
def crackfloor(c, x0, x1, seed):
    """地砖缝：东西从这道缝里长出来，缝口翻起一点土"""
    X = np.arange(c.w); z = noise(3, c.w, 5, 9, seed)[1]; e = np.clip(np.minimum(X - x0, x1 - X) / 14, 0, 1); T, B = FL - np.round(e * (1 + z * 1.6)), FL + np.round(e * (1.6 + noise(3, c.w, 8, 9, seed + 1)[1] * 1.4)); b = (c.Y >= T[None]) & (c.Y < B[None]) & ((X >= x0) & (X < x1))[None]; c.put(b, "root", 2.2); c.l[b] += (np.round(noise(c.h, c.w, 3, 2, seed + 2) * 2) / 2 * .8)[b]; u = b & ~np.roll(b, 1, 0); g = u & (noise(3, c.w, 7, 9, seed + 3)[1] > -.1)[None]; c.m[g] = M["moss"]; c.l[g] = 3.6
# ---- 真菌地：一朵大蘑菇长成了门 ----
def fungal(x): return Gate("fungal", x, 92, 48, "spore", None, ("真菌地", "FUNGAL GROUNDS", "TERRES FONGIQUES"), -2, 128)
def fungal_frame(c, g):
    x = g.x; v = np.clip((c.Y - g.top) / (FL - g.top), 0, 1); w = 45 * np.sin(np.clip(v * 2.2, 0, math.pi / 2)) ** .5 + np.clip((v - .72) / .28, 0, 1) ** 2 * 5; g.hole = (np.abs(c.X - x) < w) & (c.Y > g.top) & (c.Y < FL)
    o = w + 15 + np.clip((v - .55) / .45, 0, 1) ** 2 * 19 + noise(c.h, 3, 9, 16, 71)[:, 1][:, None] * 1.5; out = (np.abs(c.X - x) < o) & (c.Y > g.top - 12) & (c.Y < FL); c.shade(np.roll(out, 5, 1) & ~out, -.8); b = frame(c, g.hole, out, "stalk", 4.2, 72, 6, 6); n = noise(c.h, c.w, 2.6, 46, 73); c.l[b] += (np.round(n * 2) / 2 * .6)[b]; c.l[b & (n > .82)] -= .6
    for s in (-1, 1):                                                      # 菌环：柄上一圈翻下来的裙边，下沿一缕缕的
        q = c.blob([(x + s * 44, 126), (x + s * 56, 123), (x + s * 66, 129), (x + s * 70, 143), (x + s * 66, 147), (x + s * 60, 144), (x + s * 55, 149), (x + s * 49, 145), (x + s * 44, 147)]) & ~g.hole; c.shade(np.roll(q, 3, 0) & ~q, -.7); c.round(q, "stalk", 4.6, 4); c.l[q & (np.floor(c.X) % 5 == 0) & (c.Y > 134)] -= .7
    g.L = [Light(x, 178, 2.2, 60, 26, "spore", None, 1, 14), Light(x, 108, 1.5, 56, 26, "spore", None, 1, 40)]; g.rays = [(x - 26, 5, .5, (112, 62, 108), 28), (x - 1, 11, .85, (126, 72, 118), 38), (x + 25, 5, .5, (112, 62, 108), 30)]; sill(c, x, 50)
def fungal_over(c, g):
    x = g.x; y = g.top - 2; W_ = 102                                      # 伞盖：压在两根柄上，底下是一排菌褶
    u = c.blob([(x - W_ + 6, y + 2), (x - 60, y - 12), (x, y - 15), (x + 60, y - 12), (x + W_ - 6, y + 2), (x + 66, y + 9), (x, y + 13), (x - 66, y + 9)]); c.put(u, "stalk", 2.6); a = np.round((c.X - x) / (1 + np.abs(c.Y - (y - 30)) * .012)); c.l[u & (np.mod(a + noise(3, c.w, 6, 9, 74)[1][None] * 2, 5) < 1.6)] -= .8; c.ny[u] = .9; c.l[u & (c.Y > y + 7)] += .5
    P = [(x - W_, y + 4), (x - W_ + 7, y - 14), (x - 72, y - 38), (x - 30, y - 53), (x + 14, y - 56), (x + 60, y - 45), (x + W_ - 12, y - 19), (x + W_, y + 4), (x + 78, y - 3), (x + 30, y - 9), (x - 28, y - 9), (x - 78, y - 3)]; b = c.blob(P); c.round(b, "cap", 4.6, 13); n = noise(c.h, c.w, 26, 11, 75); c.l[b] += (np.round(n * 2) / 2 * .5)[b]; e = b & ~np.roll(b, -1, 0); c.l[e] += .9
    d = (c.Y - (y - 4)) + ((c.X - x) / W_) ** 2 * -10; k = b & (np.abs(d + 13 + noise(3, c.w, 21, 9, 76)[1][None] * 3) < .8); c.l[k] -= .7; r = rng(77)
    for i in range(19): px, py = x + r.uniform(-.86, .86) * W_, y - r.uniform(12, 50); q = c.disc(px, py, r.uniform(2, 6), r.uniform(1.4, 3.4)) & b; c.put(q, "stalk", 6.2); c.l[q & ~np.roll(q, 1, 0)] += .8; c.shade(np.roll(q, 1, 0) & b & ~q, -.7)
    for v, h, w, s, ln in ((x - 84, 34, 26, 1, -5), (x - 97, 19, 17, 2, -4), (x - 73, 15, 13, 3, 3), (x + 82, 26, 22, 4, 5), (x + 96, 43, 30, 5, 8), (x + 73, 13, 12, 6, -2), (x + 112, 16, 15, 7, 3)): shroom(c, v, FL + 1, h, w, s, ln)
    for v, h, w, s in ((x - 60, 196, 13, -1), (x + 58, 172, 11, 1), (x + 66, 208, 14, 1)): shelf(c, v, h, w, s, 4.4, h)
# ---- 猫娘星：麻绳缠的门柱，抓得稀烂；猫睡在门槛上 ----
def cat(x): return Gate("cat", x, 98, 46, "peach", None, ("猫娘星", "CATFOLK WORLD", "MONDE DES CHATS"), 6, 240, 352)
def cat_frame(c, g):
    x = g.x; t = g.top; g.hole = (((np.abs(c.X - x) < 44) & (c.Y > t + 22)) | (c.disc(x, t + 26, 44, 28) & (c.Y < t + 26))) & (c.Y < FL) & (c.Y > t + 2)
    for s in (-1, 1):                                                      # 过梁上两只耳朵：木架子蒙着布，里子是粉的
        X = x + s * 40; q = c.blob([(X - 17, t - 14), (X - 13 + s * 2, t - 34), (X + s * 6, t - 55, 1), (X + 13 + s * 2, t - 33), (X + 18, t - 14)]); c.shade(np.roll(q, (3, 4), (0, 1)) & ~q, -.8); c.round(q, "hide", 4.6, 6); i = c.blob([(X - 9, t - 15), (X - 6 + s, t - 30), (X + s * 5, t - 43, 1), (X + 7 + s, t - 29), (X + 10, t - 15)]); c.round(i, "cap", 4.4, 4, 1, False)
    for a, b, s in ((x - 66, x - 43, -1), (x + 43, x + 66, 1)):               # 门柱：麻绳一圈圈缠着
        c.shade(c.box(b, t, b + 5, FL), -.8); c.rect(a, t - 4, b, FL, "hide", 4.4); q = c.box(a, t - 4, b, FL); u = (c.X - (a + b) / 2) / ((b - a) / 2); c.nx[q] = (u * .9)[q]; y = np.mod(c.Y + u * 1.6 + noise(c.h, c.w, 9, 11, a)[:] * .9, 5); c.l[q & (y < 1)] -= .9; c.l[q & (y >= 1) & (y < 2)] += .5; V.grain(c, q, a + 3, .8)
        for y0, y1, w, d in ((132, 178, 15, 0), (182, 219, 12, 6)):         # 抓烂的地方：绳断了，露出里头的木头，断头往下耷拉
            m = (a + b) / 2 + s * -2; z = noise(c.h, 3, 9, 7, a + y0)[:, 1] * 4; h = (np.abs(c.X - m - z[:, None]) < w / 2 * np.sin(np.clip((c.Y - y0) / (y1 - y0), 0, 1) * math.pi) ** .4 + .5) & (c.Y > y0) & (c.Y < y1); c.put(h, "wood", 4.6); n = noise(c.h, c.w, 2, 26, a + 5); c.l[h] += (np.round(n * 2) / 2 * .5)[h]; r = rng(a, y0)
            for k in range(4): p = m - w * .36 + k * w * .25; e = c.path([(p + 2, y0 + 6 + r.uniform(0, 5)), (p + 1, (y0 + y1) / 2), (p - 2, y1 - 5 - r.uniform(0, 9))], 1) & q; c.put(e, "wood", 1.4); c.l[np.roll(e, 1, 1) & h & ~e] += 1.4
            for k in range(7): p = m + r.uniform(-w * .6, w * .6); yy = y0 + r.uniform(4, y1 - y0); n_ = r.uniform(6, 15); e = c.path([(p, yy), (p + r.uniform(-3, 3), yy + n_ * .6), (p + r.uniform(-5, 5), yy + n_)], 1); c.put(e, "hide", 5.4 + r.normal(0, .5))
        wood(c, a - 3, FL - 9, b + 3, FL, 4.2, a, "wood", False); bevel(c, a - 3, FL - 9, b + 3, FL, 1, False)
    wood(c, x - 72, t - 16, x + 72, t + 2, 4.6, 81, "wood", False); bevel(c, x - 72, t - 16, x + 72, t + 2, 2, False); arch = c.box(x - 44, t + 2, x + 44, t + 28) & ~g.hole; wood(c, x - 44, t + 2, x + 44, t + 28, 3.6, 82, "wood", False) if 0 else c.put(arch, "wood", 3.6); c.l[arch] += (np.round(noise(c.h, c.w, 38, 2, 83) * 2) / 2 * .5)[arch]; c.l[arch & np.roll(g.hole, -1, 0)] += 1
    for X, y, n_ in ((x - 57, t - 13, 4), (x + 16, t - 14, 5), (x + 48, t - 12, 3)):                                          # 过梁上几道爪印，四条一组
        for k in range(n_): e = c.path([(X + k * 5, y + k % 2), (X + k * 5 - 3, y + 7), (X + k * 5 - 4, y + 13)], 1); c.put(e, "wood", 1.6); c.l[np.roll(e, 1, 1) & ~e] += 1
    g.L = [Light(x, 178, 2.3, 60, 26, "peach", None, 1, 14), Light(x, 126, .9, 48, 24, "peach", None, 1, 16)]; g.rays = [(x - 25, 5, .5, (126, 88, 52), 28), (x - 3, 11, .85, (138, 98, 60), 36), (x + 24, 5, .5, (126, 88, 52), 28)]; sill(c, x, 46)
def cat_over(c, g): return
def cat_live(c, g, t=0., ear=0, eye=0, low=0):
    """门槛上睡着的猫：团成一团，下巴搁在自己尾巴上。ear 耳朵往外撇几格，eye 睁开的那只眼（1 一条缝、2 睁开），low 呼气时背矮几格"""
    x, y = g.x - 4, FL - 3; o = K(90, 60); X, Y = 45, 50
    o.round(o.blob([(X - 26, Y), (X - 29, Y - 9), (X - 22, Y - 19), (X - 6, Y - 25 + low), (X + 12, Y - 23 + low), (X + 24, Y - 14), (X + 27, Y - 5), (X + 22, Y)]), "rust", 4.9, 7); st = noise(60, 90, 5, 30, 84)
    for v in (-15, -8, 0, 8): q = o.path([(X + v - 1, Y - 25 + low), (X + v + 2, Y - 18 + low), (X + v + 1, Y - 13)], 2) & (o.m == M["rust"]); o.l[q] -= 1.3
    o.round(tube(o, [(X + 25, Y - 7), (X + 23, Y - 1), (X + 8, Y + .5), (X - 12, Y), (X - 23, Y - 2)], 3.6, 2.6), "rust", 5.0, 3); [o.shade(o.box(X + v, Y - 5, X + v + 3, Y + 4) & (o.m == M["rust"]) & (o.Y > Y - 5), -1.1) for v in (14, 4, -6)]
    hd = o.blob([(X - 34, Y - 8), (X - 33, Y - 15), (X - 26, Y - 19), (X - 17, Y - 18), (X - 12, Y - 12), (X - 14, Y - 5), (X - 23, Y - 2), (X - 31, Y - 4)])
    for e in ([(X - 34, Y - 13), (X - 34 - ear, Y - 24 + ear, 1), (X - 26, Y - 18)], [(X - 21, Y - 18), (X - 14, Y - 24, 1), (X - 12, Y - 13)]): o.round(o.area([(a[0], a[1]) for a in e]), "rust", 4.6, 2)
    o.round(hd, "rust", 5.4, 5); o.put(o.blob([(X - 29, Y - 6), (X - 25, Y - 9), (X - 19, Y - 8), (X - 17, Y - 5), (X - 23, Y - 3)]), "bone", 6.4)
    for v in (X - 30, X - 21):
        if v == X - 21 and eye: o.rect(v, Y - 11 - (eye > 1), v + 4, Y - 10, "leaf_" if 0 else "spore" if 0 else "lamp", 9, 0); o.rect(v + 1, Y - 11 - (eye > 1), v + 3, Y - 10, "leather", .4, 0); o.line([(v, Y - 11 - (eye > 1)), (v + 4, Y - 11 - (eye > 1))], "leather", .8) if eye == 1 else None
        else: o.line([(v, Y - 11), (v + 2, Y - 10), (v + 4, Y - 11)], "leather", .8)
    o.rect(X - 25, Y - 8, X - 23, Y - 7, "cap", 4); c.shade(c.box(x - 28, y - 1, x + 30, y + 2), -.8); c.over(o, round(x - X), round(y - Y + 1))
# ---- 雪原：原木搭的人字门，雪从门里灌进来 ----
def snow(x): return Gate("snow", x, 104, 58, "frost", None, ("雪原", "SNOWFIELD", "PLAINE DE NEIGE"), -2, 215)
def trap(c, x, w0, w1, y0, y1): v = (c.Y - y0) / (y1 - y0); return (np.abs(c.X - x) < w0 + (w1 - w0) * v) & (c.Y > y0) & (c.Y < y1)
def log(c, p, r, seed=0, m="ashw", l=4.4, ends=True):
    """一根原木：树皮剥了，长长的裂纹，两头看得见年轮"""
    b = tube(c, p, r, r, 20); a, e = p[0], p[-1]; c.round(b, m, l, r * .8); h = math.hypot(e[0] - a[0], e[1] - a[1]); ux, uy = (e[0] - a[0]) / h, (e[1] - a[1]) / h; s = (c.X - a[0]) * ux + (c.Y - a[1]) * uy; t = -(c.X - a[0]) * uy + (c.Y - a[1]) * ux; g = noise(60, 900, 41, 1.6, seed); v = g[np.clip(t + 30, 0, 59).astype(int), np.clip(s + 40, 0, 899).astype(int)]; c.l[b] += (np.round(v * 2) / 2 * 1.0)[b]; c.l[b & (v > .55)] -= .9; kn = b & (noise(c.h, c.w, 9, 7, seed + 7) > .82); c.l[kn] -= .9; w2 = b & (noise(c.h, c.w, 15, 11, seed + 8) > .3); c.m[w2 & (v < 0)] = M["leather"]
    if ends:
        for q in (a, e): d = c.disc(q[0], q[1], r * .92, r * .92); c.put(d, "hide", 5); c.l[d & ~c.disc(q[0], q[1], r * .66, r * .66)] -= .8; c.l[c.disc(q[0], q[1], r * .3, r * .3)] -= .9
def snow_frame(c, g):
    x = g.x; g.hole = trap(c, x, 34, 56, g.top, FL); out = trap(c, x, 45, 68, g.top - 11, FL); c.shade(np.roll(out, 6, 1) & ~out, -.9); c.put(out & ~g.hole, "ashw", 2.4)
    for s in (-1, 1): log(c, [(x + s * 62, FL + 3), (x + s * 33, 82)], 8, 91 + s, ends=False); log(c, [(x + s * 80, FL + 3), (x + s * 71, 196)], 5, 93 + s, l=3.8, ends=False)
    log(c, [(x - 62, 98), (x + 63, 97)], 8.5, 95); [c.round(c.box(x + s * 38 - 4, 88, x + s * 38 + 4, 108), "hide", 4.2, 2) for s in (-1, 1)]; [c.shade(c.box(x + s * 38 - 4, y, x + s * 38 + 4, y + 1), -1) for s in (-1, 1) for y in (92, 97, 102)]      # 皮绳把横梁捆在两根斜木上
    g.L = [Light(x, 180, 2.4, 64, 28, "frost", None, 1, 18), Light(x, 126, 1.0, 50, 24, "frost", None, 1, 14)]; g.rays = [(x - 30, 4, .3, (86, 104, 124), 20)]; sill(c, x, 58)
def snow_over(c, g):
    x = g.x; snowcap(c, x - 70, x + 71, 90, 96, 8, 3); icicles(c, (x - 32, x + 34), 105, 97, 17); icicles(c, (x - 66, x - 46), 105, 98, 24); icicles(c, (x + 45, x + 66), 105, 99, 22)
    heap(c, x - 168, x + 196, *snow_shape(g), "snow", 5.4, 102)
def ragged(f, s):
    """压在地上的那条边：一舌一舌往前淌，不是一条直线"""
    return lambda x: f(x) + 1.9 * math.sin(x * .19 + s) * math.sin(x * .061 + s * 2) + 1.2 * math.sin(x * .43 + s * 3) * math.sin(x * .11 + s)
def snow_shape(g):
    """脊线和压在地上的前沿。前沿在门正下方收上来，人从那儿进"""
    x = g.x; return lump([(x - 168, FL + 9), (x - 128, FL + 2), (x - 92, FL - 12), (x - 66, FL - 25), (x - 44, FL - 21), (x - 16, FL - 9), (x + 12, FL - 7), (x + 40, FL - 18), (x + 64, FL - 32), (x + 88, FL - 24), (x + 124, FL - 9), (x + 160, FL + 3), (x + 197, FL + 10)], 100), ragged(lump([(x - 168, FL + 10), (x - 130, FL + 13), (x - 92, FL + 14), (x - 58, FL + 9), (x - 20, FL + 8), (x + 20, FL + 8), (x + 58, FL + 9), (x + 94, FL + 15), (x + 140, FL + 14), (x + 197, FL + 11)], 101, 2.0, 15), 101)
# ---- 云层：旧飞艇的舱门，云从里头漫到地上 ----
def cloud(x): return Gate("cloud", x, 96, 62, "dusk", None, ("云层", "CLOUD DECK", "MER DE NUAGES"), 30, 178)
def octo(c, x, y, w, h, k): return (np.abs(c.X - x) < w) & (np.abs(c.Y - y) < h) & (np.abs(c.X - x) / w + np.abs(c.Y - y) / h < k)
def cloud_frame(c, g):
    x = g.x; cy = 166; g.hole = octo(c, x, cy, 60, 70, 1.52) & (c.Y < FL); out = octo(c, x, cy, 80, 90, 1.5) & (c.Y < FL); c.shade(np.roll(out, 6, 1) & ~out, -.9); mid_ = octo(c, x, cy, 68, 78, 1.51)
    b = frame(c, mid_, out, "verdi", 4.2, 111, 3, 4); n = noise(c.h, c.w, 9, 30, 112); c.l[b] += (np.round(n * 2) / 2 * .5)[b]; q = b & (noise(c.h, c.w, 12, 9, 113) > .5); c.m[q] = M["iron"]; frame(c, g.hole, mid_, "brass", 4.6, 114, 4, 2)
    A_ = ((-1, .0), (-.52, .94), (.52, .94), (1, .0))                       # 八块铜绿的板，拼缝开在八个角上，每道缝两边各一颗大铆钉
    for s in (-1, 1):
        for a, b_ in (((s * 70, -36), (s * 80, -45)), ((s * 34, -79), (s * 39, -91)), ((s * 70, 36), (s * 80, 45))): e = c.path([(x + a[0], cy + a[1]), (x + b_[0], cy + b_[1])], 1); c.shade(e, -1.2); c.shade(np.roll(e, 1, 0) & ~e, .6)
        for u, v in ((74, -22), (74, 20), (55, -62), (70, -46), (24, -83), (74, 52)): c.round(c.disc(x + s * u + .5, cy + v + .5, 2.2, 2.2), "brass", 5, 1)
    c.round(c.box(x - 13, cy - 94, x + 14, cy - 80), "brass", 4.2, 3); c.round(c.disc(x + .5, cy - 87, 4.4, 4.4), "iron", 2, 2); c.put(c.disc(x + .5, cy - 87, 2.6, 2.6), "dusk", 8.4, 0)      # 顶上一盏信号灯
    g.L = [Light(x - 8, 172, 2.1, 62, 28, "dusk", None, 1, 20), Light(x, 116, .8, 50, 24, "dusk", None, 1, 20)]; g.rays = [(x - 34, 5, .4, (104, 58, 90), 24), (x + 6, 12, .5, (112, 62, 92), 30)]; sill(c, x, 50)
def cloud_over(c, g): return
def cloud_live(c, g, t=0., only=None):
    x = g.x; banks(c, x - 168, x + 164, ((FL - 17, 25, -.9, 44), (FL - 8, 17, -.4, 14), (FL - 1, 10, 0, 0), (FL + 3, 7, .3, 40)), "mist", 4.6, 121, t, only, (2, 3))
# ---- 砂岩星：出发口的大门 ----
def canyon(x): return Gate("canyon", x, 64, 58, "amber", None, ("砂岩星", "SANDSTONE", "GRÈS"), -2, 330)
def canyon_frame(c, g):
    """叠涩的大门：一层层往里收，石头是砂岩，一道道横着的岩层"""
    x = g.x; Y1 = FL - 18; E_ = lambda k, s: np.round(noise(c.h, 3, 9, 17 + k * 5, 130 + k + s * 9)[:, 1] * (2.4 - k * .4))[:, None]
    def arch(w0, w1, top, rr, k=0):                                             # 往下撑开的门形，肩膀磨圆了
        v = np.clip((c.Y - top) / (Y1 - top), 0, 1); w = w0 + (w1 - w0) * v + np.where(c.X < x, E_(k, 0), E_(k, 1)); u = np.clip((c.Y - top) / rr, 0, 1); return (np.abs(c.X - x) < w - rr * .9 * (1 - np.sqrt(np.clip(1 - (1 - u) ** 2, 0, 1)))) & (c.Y > top + noise(3, c.w, 17, 9, 128)[1][None] * 2) & (c.Y < Y1)
    g.hole = arch(40, 53, g.top, 26); S = [arch(94, 106, 6, 30, 1), arch(73, 85, 26, 28, 2), arch(55, 67, 46, 27, 3)]; c.shade(np.roll(S[0], 7, 1) & ~S[0], -.9)
    for i, b in enumerate(S):
        q = frame(c, S[i + 1] if i < 2 else g.hole, b, "dune", 2.3 + i * .6, 131 + i, 5, 4); z = noise(3, c.w, 60, 9, 135 + i)[1] * 5 + noise(3, c.w, 14, 9, 136 + i)[1] * 1.2; r = rng(136, i); y = 8 + r.uniform(0, 8)
        while y < Y1:                                                      # 岩层：厚薄差很多，层线有起伏，只有软的那几层往里凹
            h = r.choice([6, 11, 19, 28]) * r.uniform(.8, 1.2); s_ = r.random() < .3; a = q & (c.Y >= y + z[None]) & (c.Y < y + h + z[None]); c.l[a] += -.7 if s_ else r.normal(.1, .25); f = q & (np.floor(c.Y - y - z[None]) == 0) & (noise(3, c.w, 23, 9, 160 + int(y))[1] > -.35)[None]; c.l[f] -= .6; c.l[np.roll(f, 1, 0) & q & ~f] += .5; y += h
        n = noise(c.h, c.w, 2.6, 34, 140 + i); c.l[q & (n > .68)] -= .5; c.l[q & (n < -.75)] += .4; o_ = noise(c.h, c.w, 5, 4, 145 + i); c.l[q & V.thick(o_ > .74)] += .5; c.l[q & V.thick(o_ < -.8)] -= .5
        V.crack(c, [(x + (-1) ** i * (96 - i * 20), 60 + i * 26), (x + (-1) ** i * (90 - i * 20), 84 + i * 26), (x + (-1) ** i * (97 - i * 20), 112 + i * 26)], i) if 0 else None
    g.L = [Light(x, 168, 2.3, 76, 30, "amber", None, 1, 26), Light(x, 100, 1.2, 60, 26, "amber", None, 1, 20)]; g.rays = [(x - 48, 5, .5, (128, 82, 38), 26), (x - 26, 7, .75, (150, 98, 48), 34), (x + 2, 14, 1.1, (168, 112, 58), 42), (x + 30, 7, .8, (150, 98, 48), 36), (x + 56, 4, .45, (128, 82, 38), 24)]
    c.rect(x - 56, Y1 - 4, x + 56, Y1, "brass", 3.8); bevel(c, x - 56, Y1 - 4, x + 56, Y1, 1, False); c.rect(x - 50, Y1 - 3, x + 50, Y1 - 2, "warp", 7.4, 0)
def canyon_over(c, g):
    """两级台阶，沙子从门里漫下来，在台阶上搭成舌头，到地上摊开成两道沙脊"""
    x = g.x
    for i, (y, w) in enumerate(((FL - 18, 74), (FL - 9, 92))): b = c.put(c.box(x - w, y, x + w, y + 9), "dune", 3.0); V.grain(c, b, 151 + i); c.l[c.box(x - w, y, x + w, y + 1)] += 1.6; c.ny[y, x - w:x + w] = -1; c.l[c.box(x - w, y + 6, x + w, y + 9)] -= .8; bevel(c, x - w, y, x + w, y + 9, 1, False)
    heap(c, x - 176, x + 170, *canyon_shape(g), "dune", 4.0, 154, rib=.4, depth=26)
def canyon_shape(g):
    x = g.x; return lump([(x - 176, FL + 9), (x - 140, FL + 1), (x - 112, FL - 13), (x - 88, FL - 27), (x - 68, FL - 30), (x - 50, FL - 25), (x - 30, FL - 20), (x - 4, FL - 18), (x + 22, FL - 19), (x + 44, FL - 25), (x + 62, FL - 32), (x + 78, FL - 30), (x + 96, FL - 19), (x + 120, FL - 5), (x + 144, FL + 3), (x + 170, FL + 9)], 152, 1.1), ragged(lump([(x - 176, FL + 10), (x - 120, FL + 15), (x - 92, FL + 13), (x - 58, FL + 9), (x - 20, FL + 8), (x + 24, FL + 8), (x + 58, FL + 9), (x + 96, FL + 13), (x + 124, FL + 15), (x + 170, FL + 10)], 153, 1.8, 15), 153)
LIVE = {n: globals().get(n + "_live") for n in ("forest", "river", "reed", "fungal", "cat", "snow", "cloud", "canyon")}
SHAPE = {"snow": snow_shape, "canyon": canyon_shape}
INSIDE = {"forest": 231, "river": 225, "reed": 231, "fungal": 231, "snow": 228, "cloud": 223, "canyon": 216}      # 走进门里以后脚在哪一行：刚好让门槛、雪、水盖住
MAKE = {n: (globals()[n], globals()[n + "_frame"], globals()[n + "_over"]) for n in ("forest", "river", "reed", "fungal", "cat", "snow", "cloud", "canyon")}
if __name__ == "__main__":                                                  # 八扇门排开看
    import sys; names = sys.argv[2:] or list(MAKE); o = Image.new("RGB", (len(names) * 260, 278))
    for i, n in enumerate(names):
        c = K(260, 278); V.face(c, 0, 0, 260, FL, 3.2, 3, "marble"); V.ground(c, 0, 260, FL, 2.2, 3); g = MAKE[n][0](130); MAKE[n][1](c, g); light(c, g.L, .5, 1.25, .5, cap=4.4); pool(c, g.x, FL, g.half * 1.2, .9, g.tint); c.m[g.hole] = 0; t = K(260, 278); MAKE[n][2](t, g); LIVE[n](t, g) if LIVE[n] else None; light(t, g.L, .42, 1.3, .5); im = Image.new("RGBA", (260, 278), (0, 0, 0, 255)); q = g.room(); im.paste(q, (130 - q.width // 2, g.top - 2)); im.alpha_composite(c.image()); im.alpha_composite(t.image()); o.paste(im.convert("RGB"), (i * 260, 0))
    o.save(sys.argv[1])
