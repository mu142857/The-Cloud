"""法院里头能走的两间，拆成层，写进 planets/art/oscar/court/。cd planets/tools && python3 -B -m oscar_court.rooms [h 长廊] [c 法庭] [n 只出最前面的卷宗]
长廊 960 宽：左头法庭小门，当中是定调图那 560 格原样不动，右头正门。法庭 660 宽：左边定调图原样，右边接旁听席和小门。
接的地方都在壁柱的边上：新的一段从柱子后面长出来，墙脚、窗台、长凳各自收头。地面一整条画，不接。
灯：长廊两盏亮着的各存一张「灭掉要减多少」，两盏灭着的各存一张「点亮要加多少」，游戏里按亮度乘上去。倒影不画死，游戏里照。"""
import json, math, sys, time, numpy as np
from PIL import Image
from .look import *
from . import people as P, stone as S, hall as A, court as T
from .export import frames, breath, BR, SH, QK, R as ease, mossling, sleeper, toad, stilt
OUT = P.g.ROOT / "planets/art/oscar/court"; RR = SCHEME["甲"]; INFO = {}; COL = (150, 150, 118)
HW, OFF, RX = 960, 120, 695                                                  # 长廊总宽；定调图挪到哪；右头从哪接（正好是壁柱左棱）
CW_, CX_ = 660, 457                                                          # 法庭总宽；从哪接（壁柱右棱）
at = lambda L, x0: [Light(g.x - x0, g.y, g.p, g.r, g.z, g.tint, g.cone, g.spill, g.wide) for g in L]
def save(im, n, xy=None, **k): OUT.mkdir(parents=True, exist_ok=True); im = im if isinstance(im, Image.Image) else Image.fromarray(im); im.save(OUT / f"{n}.png"); INFO[n] = {**({"at": [int(v) for v in xy]} if xy is not None else {}), **k}
def trim(a): ys, xs = np.nonzero(a[..., 3]); return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1], int(xs.min()), int(ys.min())
def rays(im, y0, rs, col=(1, 1, .84)):
    """地上那几道亮，不带倒影"""
    o = np.array(im).astype(float); H = o.shape[0]
    for y in range(y0 + 2, H):
        d = y - y0; off = int(round(math.sin(d * .9) * .8))
        for x, w, a in rs: r = rng(int(x), d // 3); ww = w * r.uniform(.5, 1.1); u = int(x + off + r.integers(-1, 2)); p, e = max(0, round(u - ww)), min(o.shape[1], round(u + ww)); o[y, p:e, :3] += np.array(col) * a * (1 - d / (H - y0)) * 40
    return Image.fromarray(np.clip(np.floor(o / 3 + .5) * 3, 0, 255).astype(np.uint8))
# ---------------------------------------------------------------- 两种门
def glow(c, q, x, y, lo, hi):
    """门那头的亮：从一处散开，边上不齐"""
    d = np.hypot((c.X - x) / 26, (c.Y - y) / 62) + noise(270, c.w, 13, 16, 21) * .16; return lo + hi * np.clip(1 - d, 0, 1)
def leafs(c, a, b, y0, y1, k, warm):
    """两扇铜门，k 是开到第几格。门外（或门里）的光从中间露出来"""
    p0, p1 = (a + b) // 2 - (1, 8, 14, 18, 20)[k], (a + b) // 2 + (3, 9, 14, 18, 20)[k]; v = np.clip((c.Y - y0) / (y1 - y0), 0, 1); q = c.box(p0, y0, p1, y1); u = np.abs(c.X + .5 - (p0 + p1) / 2) / max(1, p1 - p0)
    c.put(q, "lamp" if warm else "warp", glow(c, q, (a + b) / 2, y1, 1.7, 3.0), 0); r = rng(int(a), 3)
    if not warm:                                                                                      # 外头：对面楼的影子、路灯、斜着的雨
        for x, h in ((a + 6, 52), (a + 17, 74), (a + 30, 40), (a + 41, 66)): c.l[c.box(x - 6, y1 - h, x + 7, y1) & q] -= .9
        c.l[c.disc(b - 13, y0 + 36, 7, 7) & q] += .9; c.l[c.disc(b - 13, y0 + 36, 2.4, 2.4) & q] += 2.4
        for _ in range(26): x, y = r.uniform(a, b), r.uniform(y0, y1); c.l[c.path([(x, y), (x + 1.4, y + 7)]) & q] += .7
    else:
        c.l[c.box(a, y0 + 58, b, y0 + 61) & q] -= 1.2; c.l[c.box(a, y0 + 66, b, y1 - 8) & q] -= .7
    for x0, x1, s in ((a, p0, 1), (p1, b, -1)):
        if x1 <= x0: continue
        c.rect(x0, y0, x1, y1, "olive" if not warm else "wood", 2.6); w = c.box(x0, y0, x1, y1); c.l[w] += (noise(270, c.w, 4, 40, 5 + s) * .5)[w]
        if x1 - x0 > 9:
            for y, h in ((y0 + 5, .24), (y0 + 8 + (y1 - y0) * .26, .34), (y0 + 11 + (y1 - y0) * .62, .28)): y, h = round(y), round((y1 - y0) * h); c.rect(x0 + 3, y, x1 - 3, y + h, "olive" if not warm else "wood", 1.7); c.rect(x0 + 3, y + h - 1, x1 - 3, y + h, "olive" if not warm else "wood", 3.5); c.rect(x1 - 4, y, x1 - 3, y + h, "olive" if not warm else "wood", 3)
        e = p0 - 1 if s > 0 else p1; c.rect(e, y0, e + 1, y1, "bone" if not warm else "lamp", 4.6, .5); h = p0 - 5 if s > 0 else p1 + 3
        if x1 - x0 > 7: c.rect(h, y0 + 48, h + 2, y0 + 60, "brass", 5.6)
def single(c, a, b, y0, y1, k):
    """一扇木门，上半截嵌着磨砂玻璃，那头亮着。往里开，合页在左"""
    q = c.box(a, y0, b, y1); v = np.clip((c.Y - y0) / (y1 - y0), 0, 1); c.put(q, "lamp", glow(c, q, (a + b) / 2 + 4, y0 + 34, 1.6, 2.6), 0); c.l[q & (c.Y > y1 - 13 + np.abs(c.X - a - 10) * .12)] -= .9; c.l[q & (c.X > b - 7) & (c.Y > y1 - 40)] -= .7; w = (b - a, 25, 15, 8, 5)[k]; e = a + w
    c.rect(a, y0, e, y1, "wood", 3); m = c.box(a, y0, e, y1); c.l[m] += (noise(270, c.w, 3.4, 40, 8) * .7)[m]; c.rect(e - 1, y0, e, y1, "wood", 5)
    if w > 7:
        i = 4 if w > 20 else 2; g = c.box(a + i, y0 + 6, e - i, y0 + 42); c.put(g, "lamp", 4.6 - k * .5, .3); c.l[g] += (noise(270, c.w, 6, 5, 9) * .5)[g]; c.l[g & (c.Y < y0 + 8)] -= 1.4
        if w > 20: c.rect((a + e) // 2, y0 + 6, (a + e) // 2 + 1, y0 + 42, "wood", 3)
        c.rect(a + i, y0 + 42, e - i, y0 + 43, "wood", 4.4); c.rect(a + i, y0 + 50, e - i, y1 - 8, "wood", 2.6); pn = c.box(a + i, y0 + 50, e - i, y1 - 8); c.l[pn] += (noise(270, c.w, 2.6, 26, 12) * .8 + (c.Y - y0 - 68) * .012)[pn]; c.l[c.box(a + i, y0 + 50, e - i, y0 + 52)] -= .9; c.l[c.box(a + i, y0 + 50, a + i + 1, y1 - 8)] -= .6; c.rect(a + i, y1 - 9, e - i, y1 - 8, "wood", 4)
    c.rect(e - 5, y0 + 48, e - 3, y0 + 54, "brass", 6)
def jamb(c, a, b, y0, y1, seed):
    """石头门框：过梁压在两边门柱上，柱脚各坐一块墩子，下沿落地"""
    for s, x in ((-1, a - 9), (1, b)):
        q = c.box(x, y0 - 2, x + 9, y1); c.put(q, "stone", 2.7); c.nx[q & (c.X < x + 2)] = -.6; c.nx[q & (c.X >= x + 7)] = .6; S.grain(c, q, seed + s, .8); r = rng(seed, s + 4)
        for y in range(y0 + 16, y1 - 14, 23): y += int(r.integers(-4, 5)); c.l[y, x:x + 9] -= .5; c.l[y + 1, x:x + 9] += .3
        S.ledge(c, x - 2, x + 11, y1 - 10, 10, 2.9, seed + s, 0)
    S.ledge(c, a - 14, b + 14, y0 - 14, 13, 2.8, seed + 7, 5); S.ledge(c, a - 18, b + 18, y0 - 18, 5, 3.2, seed + 8, 3)
# ---------------------------------------------------------------- 长廊
LAMP = ((236, 86, 2.7, 50, 28, 1.12, .05, 10, 62, .17), (516, 96, 1.7, 44, 28, 1.1, .04, 8, 54, .11), (376, 90, 1.9, 46, 28, 1.1, .04, 8, 56, .13), (656, 92, 1.9, 46, 28, 1.1, .04, 8, 56, .13))      # 投币灯，前两盏平时亮着
GATE, SMALL = 905, 66                                                        # 正门、法庭小门的中线
def hall_lamps(on): return [Light(x, y, p, r, z, "a", c, s, w) for (x, y, p, r, z, c, s, w, _, _), o in zip(LAMP, on) if o] + [Light(848, 80, 2.0, 46, 26, "a", 1.1, .05, 8), Light(SMALL, 112, .8, 26, 18, "a"), Light(GATE, 176, .55, 40, 26, "q")]
def bay(c, x, seed):
    """一个墙洞，和 hall.wall 里的一样"""
    a, b = x - 43, x + 43; q = c.box(a - 6, 14, a, 114) | c.box(b, 14, b + 6, 114); c.put(q, "stone", 2.3); c.l[q] += (noise(270, c.w, 9, 24, seed) * .3)[q]; S.grain(c, q, seed, .8); r = rng(seed, 4)
    for s in (a - 6, b):
        y = 30 + int(r.integers(0, 12))
        while y < 106: c.l[y, s:s + 6] -= .6; c.l[y + 1, s:s + 6] += .3; y += int(r.integers(17, 34))
    S.ledge(c, a - 9, b + 9, 4, 12, 2.4, seed); c.rect(a, 16, a + 5, 112, "stone", 1.1); c.rect(b - 5, 16, b, 112, "stone", 2.1); S.ledge(c, a - 8, b + 8, 112, 7, 3.0, seed + 2, 6); c.m[c.box(a + 5, 16, b - 5, 112)] = 0
def finish(c, L, FL):
    light(c, L, .5, 1.2, .3, cap=3.4); w = c.m == M["stone"]; c.l[w] = np.maximum(c.l[w], 1.2 - .3 * (c.Y[w] < 60)); S.soften(c); return c
def right(L):
    """右头：一个墙洞、一根柱子、正门、伞桶、挂号的木牌"""
    w = HW - RX; L = at(L, RX); FL = A.FL; c = K(w, 270); S.face(c, 0, 0, w, FL, 2.1, 14, 44, .3, (-.55, .1)); [S.rubble(c, S.patch(c, p, 20 + i), 40 + i, 19, 11) for i, p in enumerate(([(36, 120), (60, 119), (64, 134), (52, 146), (38, 142)], [(104, 150), (126, 144), (138, 160), (136, 178), (104, 178)], [(168, 22), (188, 14), (206, 24), (200, 44), (176, 46)], [(238, 60), (250, 56), (250, 92), (240, 86)]))]
    S.damp(c, 0, w, FL, 56, 17); S.crack(c, [(196, 0), (201, 18), (195, 34), (202, 52), (198, 74)], 15, ((2, (212, 44)),)); S.seep(c, 199, 18, 60, 6, 16); S.seep(c, 92, 121, 44, 5, 18); S.ghost(c, 164, 54, 186, 84, 9)
    bay(c, 85, 61); a, b = GATE - RX - 24, GATE - RX + 24; S.pier(c, 15, 0, FL, 15, 2.1, 54, 6, 12, (80,)); S.pier(c, 155, 0, FL, 15, 2.1, 56, 6, 12, (44, 130)); S.pier(c, 262, 0, FL, 11, 1.9, 57, 5, 12, (96,)); S.seep(c, 151, 30, 80, 4, 5, .45); jamb(c, a, b, FL - 108, FL, 71); c.m[c.box(a, FL - 108, b, FL)] = 0
    finish(c, L, FL); return c
def left(L):
    """左头：法庭小门。门上头一道气窗，那边亮着"""
    w = 135; FL = A.FL; c = K(w, 270); S.face(c, 0, 0, w, FL, 2.1, 24, 40, .3, (-.55, .1)); [S.rubble(c, S.patch(c, p, 30 + i), 50 + i, 18, 11) for i, p in enumerate(([(22, 40), (44, 32), (50, 50), (40, 66), (24, 62)], [(94, 128), (112, 120), (120, 138), (112, 156), (96, 150)]))]
    S.damp(c, 0, w, FL, 56, 27); S.crack(c, [(106, 0), (101, 22), (108, 40), (103, 64)], 25); S.seep(c, 104, 24, 60, 5, 26); S.ghost(c, 86, 60, 116, 84, 19); a, b = SMALL - 18, SMALL + 18; S.pier(c, 6, 0, FL, 13, 2.0, 58, 6, 12, (60, 140)); jamb(c, a, b, FL - 88, FL, 72)
    q = c.box(a, 92, b, 106); c.put(c.box(a - 5, 88, b + 5, 110), "stone", 2.6); c.put(q, "lamp", 5.2, .2); c.l[q] += (noise(270, w, 7, 4, 3) * .6)[q]; [c.rect(x, 92, x + 2, 106, "iron", 1.6) for x in (a + 11, a + 23)]; c.rect(a, 92, b, 93, "iron", 1.2); c.rect(a - 6, 109, b + 6, 111, "stone", 3.6); c.m[c.box(a, FL - 88, b, FL)] = 0; finish(c, at(L, 0), FL); return c
def arm(c, x, FL=A.FL):
    """长凳的铁扶手：一条腿踩到地上，顶上搭一根木条"""
    c.rect(x, 184, x + 3, FL, "iron", 3.2); c.rect(x - 2, FL - 3, x + 5, FL, "iron", 3.8); c.rect(x - 2, 181, x + 5, 185, "wood", 4.4); c.ny[181, x - 2:x + 5] = -1; c.shade(c.box(x + 2, 185, x + 3, FL), -1)
def hall_static(on):
    L = hall_lamps(on); FL = A.FL; sh = at(L, OFF); im = Image.new("RGBA", (HW, 270), (0, 0, 0, 255)); s = A.shelves().image(RR); im.paste(s, (OFF, 0)); im.paste(s.crop((60, 0, 60 + HW - RX, 270)), (RX, 0))
    old = A.PIL; w = K(HW, 270); h = A.wall(sh); g = K(A.WIDE, 270); A.marks(g, 450, sh)
    for i, x in enumerate(A.PIL[:-1]): g.rect(x - 14, 138, x + 14, 152, "bone", 3.4); g.rect(x - 14, 151, x + 14, 152, "bone", 2); [g.rect(x + u, 139, x + u + 1, 140, "rust", 3) for u in (-13, 12)]; words(g, f"{41 + i:03d}", x + 1, 137, "iron", .4, 14, 1, .3, "m", 0)
    for x in (116, 256, 396, 536): meter(g, x - 32, 134, 0, False); g.rect(x - 32, 119, x - 31, 132, "iron", 2.4)
    light(g, sh, .5, 1.2, .35); h.over(g); b = A.bench(sh); e = K(A.WIDE, 270); [arm(e, x) for x in (22, 570)]; light(e, sh, .5, 1.3, .4); b.m[:, :22] = 0; b.m[:, 573:] = 0; h.over(b); t = K(A.WIDE, 270); A.scarf(t, sh); light(t, sh, .5, 1.2, .4); h.over(t); h.over(e); h.over(A.tree(sh)); w.over(h, OFF)
    r = right(L); w.m[:, RX:] = 0; w.over(r, RX); w.m[:, :135] = 0; w.over(left(L), 0)
    n = K(HW, 270); x0 = RX - 6; bucket(n, 947, FL); board(n, 812); light(n, L, .5, 1.2, .4); w.over(n); l = K(HW, 270)
    for (x, y, *_), o in list(zip(LAMP, on)) + [((848, 80), 1)]: shade_lamp(l, x, y, o)
    light(l, [], .3, 1, .3); f = K(HW, 270); floor(f, FL, 3, 1.7); f.cy[:] = np.minimum(f.cy, FL + 6); light(f, L, .4, 1.1, .3, cap=1.5); w.over(f); w.over(l); im.alpha_composite(S.image(w, RR)); rs = [(848, 4, .5), (860, 2, .35), (SMALL, 3, .3)]
    for (x, y, *_, r1, k), o in zip(LAMP, on):
        if o: im = cone(im, x + .5, y + 3, FL, 12, r1, COL, k); rs += [(x, 5, .9 * k / .17), (x + 12 * (1 if x < 400 else -1), 2, .6 * k / .17)]
    im = cone(im, 848.5, 83, FL, 12, 56, COL, .13); return rays(im, FL, rs)
def bucket(c, x, FL):
    """门边一只铁桶，插着三把滴水的伞，桶底下一小摊水"""
    for dx, y, m in ((-5, 176, "iron"), (0, 170, "cloth"), (5, 180, "plum")): c.round(c.area([(x + dx - 2, y + 8), (x + dx + 2, y + 8), (x + dx * .6 + 3, 206), (x + dx * .6 - 3, 206)]), m, 3, 2); c.rect(x + dx, y, x + dx + 1, y + 8, "wood", 4.6); c.rect(x + dx - 2, y - 1, x + dx + 1, y + 1, "wood", 5)
    c.round(c.area([(x - 10, 202), (x + 10, 202), (x + 8, FL), (x - 8, FL)]), "iron", 3.2, 5); c.rect(x - 11, 201, x + 11, 204, "iron", 4.6); c.rect(x - 9, 214, x + 9, 215, "iron", 2)
def board(c, x):
    """钉在柱子和正门之间的告示木牌：几张纸叠着钉，边角翘起来"""
    c.rect(x - 20, 132, x + 14, 168, "wood", 2.6); c.rect(x - 20, 132, x + 14, 134, "wood", 4); c.rect(x - 20, 166, x + 14, 168, "wood", 1.6)
    for a, b, w, h, m, l in ((-17, 137, 13, 17, "bone", 4), (-6, 141, 12, 20, "bone", 4.8), (3, 136, 9, 13, "hide", 4.2), (-15, 156, 9, 8, "bone", 3.6)): c.rect(x + a, b, x + a + w, b + h, m, l); c.shade(c.box(x + a + w - 1, b + 1, x + a + w, b + h), -.8); c.shade(c.box(x + a, b + h - 1, x + a + w, b + h), -.5); c.rect(x + a + w // 2, b, x + a + w // 2 + 1, b + 1, "rust", 5); [c.rect(x + a + 2, q, x + a + w - 2 - (q % 3), q + 1, m, l - 1.2) for q in range(b + 4, b + h - 3, 3)]
def trio(p, i):
    if p == "喘": return breath(BR[i], 20, 40)
    if p == "换": s = SH[i]; return lambda x, y: (s * 1.6 * ease(y, 6, 40), 0)
    s = QK[i]; return lambda x, y: (s * 1.3 * ease(y, 58, 72), 0)
def baby(p, i):
    if p == "喘": return breath(BR[i], 4, 10)
    if p == "换": h = (0, 3, 5, 4, 2, 0)[i]; return lambda x, y: (0, h)                                                      # 蹦一下，够墙上那道杠
    s = QK[i]; return lambda x, y: (s * 1.3 * (y > 20), 0)
def puff(p, i):
    if p == "喘": return breath(BR[i], 6, 24)
    s = (SH if p == "换" else QK)[i]; return lambda x, y: (s * 1.4 * ease(y, 8, 40), 0)
def sprites(who, L, W):
    rows = []
    for n, mv, base, flip, x, y, dim, lamp in who:
        o = []
        for c in frames(n, mv, base, flip): k = K(W, 270); person(k, c, x, y, L, dim); o.append(np.array(S.image(k, RR)))
        al = np.any([q[..., 3] > 0 for q in o], 0); ys, xs = np.nonzero(al); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; save(np.hstack([q[y0:y1, x0:x1] for q in o]), n, (x0, y0), cell=[int(x1 - x0), int(y1 - y0)], lamp=lamp); rows.append(n)
    return rows
HALLFOLK = (("hall_mossling", mossling, lambda **k: P.who("mossling", sit=(4, 9)), False, 198, 211, 0, 0), ("hall_sleeper", sleeper, lambda **k: P.sprite(P.sleeper), True, 356, 204, .5, 2), ("hall_toad", toad, lambda **k: P.sprite(P.toad), True, 472, A.FL, 0, 1),
            ("hall_trio", trio, lambda **k: P.who("trio"), True, 528, A.FL, 0, 1), ("hall_baby", baby, lambda **k: P.sprite(P.baby, up=True), False, 560, A.FL, 0, 1))
def door_sheet(fn, w, h, FL, x, name):
    """五格。门在自己那块画板上打光，光和墙上的一样"""
    o = []
    for k in range(5): c = K(w + 40, 270); fn(c, 20, 20 + w, FL - h, FL, k); light(c, [], .4, 1, .3, .35); o.append(np.array(S.image(c, RR))[FL - h:FL, 20:20 + w])
    save(np.hstack(o), name, (x - w // 2, FL - h), cell=[w, h])
def holes(im, boxes):
    a = np.array(im.convert("RGBA"))
    for x, w, h, FL in boxes: a[FL - h:FL, x - w // 2:x + w // 2] = 0
    return a
def near():
    """最前面的卷宗堆，镜头擦着它过去，比走道快一点。每捆：上下两片硬纸壳夹着一沓纸，布带勒进去，边角翘着；顶上接一点灯光，越往下越暗"""
    n = K(112, 58); r = rng(41); y = 58; grain = noise(58, 112, 9, 2.2, 6); wave = noise(58, 112, 2.2, 7, 7)
    for i, (a, b, h, m) in enumerate(((8, 100, 13, "wood"), (3, 93, 11, "hide"), (12, 97, 14, "wood"), (7, 82, 10, "hide"))):
        y -= h; k = .5 + i * .28; q = n.box(a + 2, y + 2, b - 2, y + h - 2); n.put(q, "bone", 1.0 + k); n.l[q] += (grain * .7)[q]; n.l[q & ((n.Y - y) % 3 == int(r.integers(0, 3))) & (wave > -.3)] -= .6; n.l[q & (n.X > b - 9)] -= .5; n.l[q & (n.Y < y + 4)] -= .5
        for t, u in ((y, 0), (y + h - 3, 1)):                                            # 纸壳：前沿受潮，高低不平，一头翘起来
            for x in range(a, b): d = int(round(wave[t % 58, x] * .5)) - (1 if x > b - 7 and not u else 0); n.put(n.box(x, t + d, x + 1, t + d + 3), m, 1.5 + k + grain[t % 58, x] * .5 - u * .5); n.l[n.box(x, t + d, x + 1, t + d + 1)] += .9 if not u else .3
        for x in (a + 17 + i * 3, b - 22 - i * 4): n.rect(x, y, x + 4, y + h, "plum" if i % 2 else "olive", 1.6 + k); n.rect(x, y, x + 1, y + h, "plum" if i % 2 else "olive", 2.5 + k); n.shade(n.box(x + 4, y + 2, x + 5, y + h - 2), -.6)
        if i in (0, 2): n.put(n.blob([(b - 13, y + h - 5), (b + 2, y + h - 3), (b + 5, y + h + 3), (b - 6, y + h + 1)]), "bone", 1.7 + k)
        n.shade(n.box(a, y + h, b, y + h + 2), -.7)
    n.put(n.blob([(24, y - 1), (46, y - 4), (52, y), (30, y + 2)]), "bone", 3.0); n.rect(33, y - 2, 43, y - 1, "bone", 2)
    light(n, [], .05, .8, .3, .4); save(n.image(RR), "near")
def hall():
    t = time.time(); full = np.array(hall_static((1, 1, 0, 0))).astype(int); save(holes(Image.fromarray(full.astype(np.uint8)), ((GATE, 48, 108, A.FL), (SMALL, 36, 88, A.FL))), "hall")
    for i in range(4):
        on = [1, 1, 0, 0]; on[i] ^= 1; b = np.array(hall_static(on)).astype(int); d = np.clip((full - b) * (1 if i < 2 else -1), 0, 255)[..., :3]; a = np.dstack([d, (d.any(-1)) * 255]).astype(np.uint8); a, x, y = trim(a); save(a, f"hall_lamp_{i}", (x, y), x=LAMP[i][0], y=LAMP[i][1], on=i < 2)
    L = hall_lamps((1, 1, 0, 0)); INFO["hall_folk"] = sprites(HALLFOLK, L, HW); k = K(HW, 270); person(k, P.sprite(P.files, n=8, seed=5), 164, A.FL, L, .4); a, x, y = trim(np.array(S.image(k, RR))); save(a, "hall_files", (x, y))
    door_sheet(lambda c, a, b, y0, y1, k: leafs(c, a, b, y0, y1, k, False), 48, 108, A.FL, GATE, "hall_gate"); door_sheet(single, 36, 88, A.FL, SMALL, "hall_door"); near(); INFO["hall"].update(wide=HW, floor=A.FL); print("长廊", round(time.time() - t, 1), "秒")
# ---------------------------------------------------------------- 法庭
CDOOR = 612
def court_lamps(): return T.lamps() + [Light(CDOOR, 108, 1.7, 36, 24, "a", 1.1, .05, 6), Light(512, 40, .5, 90, 60, "a")]
def gallery(L):
    """旁听席那头：接着后墙往右，一根柱子、一块搬空的匾、小门"""
    w = CW_ - CX_; FL = T.FL; c = K(w, 270); S.face(c, 0, 0, w, FL, 1.9, 39, 50, .3, (-1.0, .25)); [S.rubble(c, S.patch(c, p, 40 + i), 70 + i, 20, 12) for i, p in enumerate(([(14, 96), (34, 88), (46, 104), (40, 126), (18, 122)], [(56, 182), (78, 178), (84, 200), (60, 208)], [(178, 60), (196, 54), (198, 86), (182, 84)]))]
    S.damp(c, 0, w, 168, 26, 35, .4); S.damp(c, 0, w, FL, 40, 36); S.crack(c, [(64, 0), (59, 20), (66, 42), (61, 66)], 34, ((1, (74, 34)),)); S.seep(c, 62, 30, 90, 6, 33, .4); S.ghost(c, 22, 40, 62, 60, 35); S.ledge(c, -4, w, FL - 14, 14, 2.2, 13, 4); S.ledge(c, -4, w, 168, 5, 2.9, 12, 6)
    S.pier(c, 100, 0, FL, 16, 2.0, 35, 6, 16, (58, 130)); S.pier(c, w - 4, 0, FL, 12, 1.9, 37, 5, 16, (90,)); S.seep(c, 104, 20, 90, 5, 6, .4); c.shade(c.box(0, 0, 3, FL), -.3); a, b = CDOOR - CX_ - 18, CDOOR - CX_ + 18; jamb(c, a, b, FL - 88, FL, 73); c.m[c.box(a, FL - 88, b, FL)] = 0
    light(c, at(L, CX_), .5, 1.1, .2, cap=2.1); c.l[:FL] = np.maximum(c.l[:FL], 1.0 + .6 * np.clip(c.Y[:FL] / 110, 0, 1)); S.soften(c, 11, .75); return c
RAIL = (448, 552)
def rail(L):
    g = K(CW_, 270); FL = T.FL
    for x in range(452, RAIL[1], 24): g.rect(x, 196, x + 4, FL, "wood", 2.6); g.rect(x - 1, FL - 3, x + 5, FL, "wood", 3.2)
    g.rect(RAIL[0], 192, RAIL[1], 197, "wood", 3.6); g.ny[192, RAIL[0]:RAIL[1]] = -1; g.rect(RAIL[0] + 4, 206, RAIL[1] - 4, 209, "wood", 2.4); light(g, L, .4, 1.2, .3); return g
def court_static(lift=0):
    L = court_lamps(); FL, PX, PIT = T.FL, T.PX, T.PIT; im = Image.new("RGBA", (CW_, 270), (0, 0, 0, 255)); im.alpha_composite(S.image(T.back(L), RR)); im.alpha_composite(S.image(T.tower(L), RR)); im = pad(T.defence(im.crop((0, 0, 480, 270)), "甲", L, lift)); im.alpha_composite(S.image(gallery(L), RR), (CX_, 0))
    b = K(CW_, 270); b.rect(462, 196, 550, 199, "wood", 3); b.ny[196, 462:550] = -1; b.rect(462, 199, 550, 202, "wood", 1.6); [b.rect(x, 202, x + 5, FL, "wood", 1.8) for x in (466, 504, 542)]; light(b, L, .5, 1.2, .3); im.alpha_composite(b.image(RR))
    f = K(CW_, 270); floor(f, FL, 8, 1.7); f.rect(PX - 44, FL + 2, PX + 46, PIT, "stone", 1.2); f.rect(PX - 44, FL, PX + 46, FL + 2, "stone", 2.4); f.put(f.box(PX - 42, FL, PX + 44, PIT), "stone", 1.4); f.rect(PX - 42, PIT, PX + 44, PIT + 2, "stone", 3.6); f.ny[PIT, PX - 42:PX + 44] = -1; f.rect(PX - 44, FL, PX - 42, PIT, "stone", 3.2); f.rect(PX + 44, FL, PX + 46, PIT, "stone", 1.4); f.cy[:] = np.minimum(f.cy, FL + 10); light(f, L, .4, 1.1, .3, cap=1.7); im.alpha_composite(S.image(f, RR))
    l = K(CW_, 270); shade_lamp(l, PX, 132); shade_lamp(l, CDOOR, 106); light(l, [], .3, 1, .3); im.alpha_composite(l.image(RR)); im = cone(im, PX + .5, 135, PIT, 11, 44, (156, 156, 122), .2); im = cone(im, CDOOR + .5, 109, FL, 11, 46, (156, 156, 122), .12); return rays(im, PIT + 2, [(PX, 8, .5), (T.JX, 6, .16), (CDOOR, 4, .4)])
def pad(im): o = Image.new("RGBA", (CW_, 270), (0, 0, 0, 255)); o.paste(im, (0, 0)); return o
JUDGE = (172, 0, 306, 82); HOLD = [(0, 0), (0, .5), (0, 1), (0, .5)] + [(t, 0) for t in (.3, .6, .9, 1.2, 1.5, 1.75, 2)] + [(2, .8)]
JFOLK = (("court_stilt", stilt, lambda **k: P.who("stilt"), True, 474, T.FL, .5, -1), ("court_puff", puff, lambda **k: P.who("puff"), True, 512, T.FL, .4, -1), ("court_mossling", mossling, lambda **k: P.who("mossling", sit=(4, 9)), True, 541, 206, .4, -1))
def court():
    t = time.time(); im = court_static(); a = holes(im, ((CDOOR, 36, 88, T.FL),)); L = court_lamps(); b = S.image(T.back(L), RR); x0, y0, x1, y1 = JUDGE; o = []
    for f, up in HOLD: q = b.copy(); q.alpha_composite(S.image(T.seat(L, "陆龟", f, up), RR)); o.append(np.array(q)[y0:y1, x0:x1])
    save(np.hstack(o), "court_judge", (x0, y0), cell=[x1 - x0, y1 - y0]); save(a, "court", wide=CW_, floor=T.FL, pit=[T.PX - 42, T.PX + 44, T.PIT], dock=T.PX)
    u = np.array(court_static(1)); k = (u != np.array(im)).any(-1); k[:, 176:] = False; v = u * k[..., None]; v, x, y = trim(v); save(v, "court_defence", (x, y))
    d = K(480, 270); T.dock(d, L); light(d, L, .5, 1.35, .6); v, x, y = trim(np.array(d.image(RR))); save(v, "court_dock", (x, y)); v, x, y = trim(np.array(rail(L).image(RR))); save(v, "court_rail", (x, y)); INFO["court_folk"] = sprites(JFOLK, L, CW_); door_sheet(single, 36, 88, T.FL, CDOOR, "court_door"); print("法庭", round(time.time() - t, 1), "秒")
def main():
    f = OUT / "court.json"; INFO.update(json.loads(f.read_text()) if f.exists() else {}); w = sys.argv[1] if len(sys.argv) > 1 else "hc"
    if "h" in w: hall()
    if "c" in w: court()
    if "n" in w: near()
    INFO["where"] = dict(gate=GATE, small=SMALL, court_door=CDOOR); f.write_text(json.dumps(INFO, ensure_ascii=False, indent=1) + "\n")
if __name__ == "__main__": main()
