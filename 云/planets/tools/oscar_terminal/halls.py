"""六层整层，一层一张长图。横坐标：画布第 0 列在厅的最左头（2、4、6 层厅在井左）或电梯间最左头（1、3、5 层厅在井右），一格就是一格世界。
宽度从 layout.py 来：厅宽 + 466（226 井和井壁，240 是电梯间另一半屏）。脚下那条线一律在第 238 行。
层：天 .05 / 远楼 .15 / 里屋 .40（隔着窗口门洞看见的另一间）/ 墙和人 1.00 / 前景 1.25。每层只有这一个数。
2、4 层照用已经认可的大厅和电梯间，不重画，只接上左头、开口子；1、3、5、6 层整层一面墙一次画。"""
from .fit import *
from .shot1 import put_person, corners, reflect, beam
from .layout import FLOORS as LAY
from .sky import towers, sky as sky_, window
from . import shot1 as S1, shot2 as S2, shot3 as S3, floors as W, folk2, hero as HE, lift as A, folk
from .things import trolley, coatrack, heap
from . import near as N_
FL, H = 238, 278
RATE = {"天": .05, "楼": .15, "里": .40, "墙": 1.0, "前": 1.25}
WIDE = {f: q["w"] + 466 for f, q in LAY.items()}; LOB = {f: (0 if q["side"] > 0 else WIDE[f] - 480) for f, q in LAY.items()}
def spot(f, n): return next(LOB[f] + 240 + LAY[f]["side"] * (141 + u) for m, u, _ in LAY[f]["spots"] if m == n)
PF = 320
def fw(f): return round((WIDE[f] - 480) * 1.25) + 480 + PF * 2
def at(cam, sx): return round(sx + cam * 1.25 + PF)                        # 镜头在 cam 时，要它出现在屏幕第 sx 列，前景画布上该画在哪
class Hall:
    """一层的全部图层"""
    def __init__(s, f): s.f, s.w, s.lob, s.sky, s.rooms, s.rays, s.L, s.pick = f, WIDE[f], LOB[f], None, [], [], [], 0
LID = {"yak": (11, 55, 3, "wool", 5.2), "stilt": (5, 95, 2, "bone", 5.4), "trio": (7, 72.6, 3, "hide", 5.4)}
def person(c, who, x, L, y=FL, flip=False, dim=0, flat=0, phase=None, sleep=False, **o):
    p, f = folk2.person(who, False if sleep else flip, phase, **o)
    if sleep and who in LID: u, v, n, m, l = LID[who]; X, Y = 60 + round(u), f - round(v); p.put(p.box(X - n, Y - 2, X + n, Y + 2) & (p.m > 0), m, l); p.put(p.box(X - n + 1, Y + 1, X + n, Y + 2) | p.box(X - n, Y, X - n + 1, Y + 1), m, 1.2)      # 眼皮合上，底下一道弯弯的缝
    if sleep and flip: p.flip()
    p.l -= dim; dy = y - f; p.cx += x - 60; p.cy += dy; c.shade(c.disc(x, FL + 2, 22, 2) & (c.Y > FL + 2), -.9); light(p, L, .42, 1.3, .55, .45); p.cx -= x - 60; p.cy -= dy; S1.merge(p, flat, 0) if flat else None; c.over(p, x - 60, dy)
def two(w, hor, seed, city=True):
    """窗外两层：天和星、楼"""
    s = sky_(w, H, hor, seed, False, False); c = K(w, H); r = noise(H, w, 50, 9, seed + 8)
    if city: towers(c, -4, w, hor + 30, 58, 92, "far", 5.6, seed + 7, .03, 1); c.shade(c.Y > hor - 14 + r * 6, .7); towers(c, -8, w, hor + 34, 38, 70, "far", 3.2, seed + 12, .08, 1.6); c.shade(c.Y > hor + 4 + r * 5, .8); c.rect(0, hor + 33, w, H, "far", 2)
    return s.image(), c.image()
def glare(w, glass):
    """玻璃上那道斜光长在窗上，跟墙走"""
    a = np.zeros((glass.shape[0], w, 4), np.uint8); X, Y = np.arange(w)[None], np.arange(glass.shape[0])[:, None]; a[glass & (((X + Y * .8) % 97) < 9)] = (150, 190, 170, 16); return Image.fromarray(a)
def cuts(w, lamps, n, seed):
    """大面的交界躲开灯：每盏灯正对着一整面，光圈才是圆的"""
    r = rng(seed, 4); o = []; last = 0; q = sorted(lamps) + [w + 60]; i = 0
    for x in q:
        a = last
        while x - 40 - a > n * .7: a += int(n * r.uniform(.6, 1.1)); a < x - 48 and o.append((a, float(r.uniform(.3, .9) * (1 if i % 2 else -1)))); i += 1
        if x < w: o += [(x - 40 - int(r.integers(0, 9)), .06), (x + 42 + int(r.integers(0, 9)), float(r.uniform(.3, .8) * (1 if i % 2 else -1)))]; i += 1
        last = x + 48
    return tuple(o)
def door_in(c, f):
    """把这一层的电梯门套、指针盘、层号、呼叫钮画进整层的墙"""
    k = K(480, H); W.surround(k, f); c.over(k, LOB[f]); return k
def cut_door(c, f, L):
    x = LOB[f]; c.m[c.box(x + W.G0, W.GT, x + W.G1, 230)] = 0; k = K(480, H); W.sill(k); light(k, [Light(g.x - x, g.y, g.p, g.r, g.z, g.tint) for g in L], .5, 1.2, .5); c.over(k, x)
def toe(f):
    """2、4 层电梯间的画布只有 270 行，底下再补 8 行地面：同一张整层的地，同一套灯"""
    g = V.sub(V.whole(f)[1], V.HALL[f], V.HALL[f] + 480, 0, H); light(g, V.lamps(f, V.HALL[f]), *V.FLOOR[f]); return g.image().crop((0, 270, 480, H))
def hall(f):
    if f not in _h: _h[f] = (one, two_, three, four, five, six)[f - 1]()
    return _h[f]
_h = {}
def stack(w, ims, h=H):
    o = Image.new("RGBA", (w, h)); [HE.paste(o, i, x, y) for i, x, y in ims]; return o
# ---- 2 接收大厅和行李处 ----
def two_():
    s = Hall(2); D = 66; L = S1.lamps() + [S1.WARM, S1.WARM2]; big = S1.hall(None, True, 1.0, True, False); lob = W.lobby(2); im = stack(s.w, [(big, D, 0), (lob.image(), D + 700, 0), (toe(2), D + 700, 270)])
    # 左头：行李滑道的口子。石头门套，里头一条传送带，皮帘子挡着上半截
    c = K(72, H); jamb(c, 0, 0, 68, FL, 3, 5, 3); jamb(c, -4, FL - 14, 14, FL, 3.2, 6, 2); jamb(c, 56, FL - 14, 72, FL, 3.2, 7, 2); jamb(c, 6, 100, 66, 114, 3.8, 8, 2); words3(c, ("行李", "BAGGAGE", "BAGAGES"), 35, 42, "stone", 5.8, 14, (4, 0, 0), -1.4); c.shade(c.box(6, 114, 66, 118), -.9); hbar(c, 0, 68, 142, 5, 4.4); c.rect(14, 114, 57, FL, "iron", .8); hole = c.box(14, 114, 57, 210)
    k = K(72, H); X = 14
    for w, h, m in ((8, 57, 2.9), (9, 62, 3.4), (8, 60, 3), (9, 55, 3.5), (9, 61, 3.1)): q = k.box(X, 114, X + w - (X < 48), 114 + h); k.put(q, "leather", m); k.nx[q] = ((k.X - X - w / 2) / w * 1.2)[q]; k.l[q] += (noise(H, 72, 5, 21, X) * .6)[q]; k.shade(k.box(X, 112 + h, X + w, 114 + h), -.7); X += w
    k.shade(k.box(14, 114, 57, 119), -1); k.rect(12, 210, 59, 214, "iron", 3.4); k.ny[210, 12:59] = -1; k.rect(12, 214, 59, FL, "iron", 1.8); [k.round(k.disc(x, 219, 3.4, 3.4), "iron", 3.6, 2) for x in (18, 29, 41, 53)]; hbar(k, 12, 59, 226, 3, 3.4, "brass"); k.rect(12, FL - 5, 59, FL, "iron", 2.6); bag(k, 34, 200, 31, 20, 0, "rust", 3.8, 3)
    G = V.lamps(2, -D); GL = [Light(g.x + D, g.y, g.p * .8, g.r, g.z, g.tint, g.cone, .3, g.wide) for g in S1.lamps()]; V.fine(c); light(c, GL + [Light(35, 150, .7, 40, 20, "a")], *V.FACE[2]); light(k, GL + [Light(35, 190, .8, 40, 20, "a")], .4, 1.2, .5); c.m[hole] = 0; c.over(k)
    g = K(72, H); V.ground(g, 0, 72, FL, 2.2, 31); light(g, GL, *V.FLOOR[2]); g.shade(g.box(12, FL + 3, 60, FL + 7), -.8); c.over(g); e = c.image().crop((0, 0, 68, H)); HE.paste(im, e, 0, 0)
    # 行李架上头开一扇窗，看得见后头的分拣间
    x0, x1, y0, y1 = 480 + D, 582 + D, 86, 140; c = K(s.w, H); jamb(c, x0 - 8, y0 - 8, x1 + 8, y1 + 4, 3.6, 41, 2); c.rect(x0 - 2, y0 - 2, x1 + 2, y1, "iron", 1.4); jamb(c, x0 - 11, y1 + 2, x1 + 11, y1 + 7, 4.4, 42, 1); [vbar(c, x, y0, y1, 3, 3, "iron") for x in (x0 + 33, x0 + 70)]; q = c.box(x0, y0, x1, y1) & (c.m == M["iron"]) & (c.nx == 0); V.fine(c); light(c, V.lamps(2, -D), *V.FACE[2]); c.m[q] = 0; a = np.array(im); b = np.array(c.image()); on = b[..., 3] > 0; a[on] = b[on]; a[q] = 0; sh = np.zeros_like(q); sh[y1 + 7:y1 + 11, x0 - 9:x1 + 9] = True; a[sh, :3] = a[sh, :3] * .84; im = Image.fromarray(a)
    s.rooms = [(sorting(420, 120), (x0 + x1) // 2, 60, 60), (sorting(420, 120), 36, 128, 26)]; s.wall = im; s.L = V.lamps(2, -D) + [Light(g.x + D, g.y, g.p, g.r, g.z, g.tint, g.cone, g.spill, g.wide) for g in S1.lamps()]; s.pick = 210; s.amb = .8
    n = K(fw(2), H); hose(n, [(at(66, 474) + a, y) for a, y in ((20, -8), (12, 40), (-6, 86), (-2, 124), (14, 134), (26, 112), (24, 60), (40, -8))], 6, "iron", 1.6); trolley(n, at(66, -34), 280, 1.2); heap_front(n, at(420, 60)); column(n, at(480, 240), -4, 284, 54, 1.4, cap=False, base=False, band=(56, 62)); trolley(n, at(766, 392), 288, 1.5, seed=9); light(n, [Light(at(66, 226), 90, 1.4, 90, 40, "q"), Light(at(560, 250), 118, 1.3, 90, 50, "a"), Light(at(766, 122), 118, .9, 90, 50, "a")], .08, .9, .35, .4); s.front = n.image(); return s
def heap_front(c, x):
    """贴着镜头的一小堆行李，只露上半截"""
    for i, (dx, y, w, h, m, k) in enumerate(((0, 262, 62, 40, "leather", "箱"), (52, 268, 48, 32, "olive", "布"), (18, 238, 44, 24, "teal", "箱"), (-34, 270, 40, 30, "rust", "箱"))): bag(c, x + dx, y, w, h, 0, m, 1.7 - i * .1, 13 + i, k, i != 2)
# ---- 4 候车厅 ----
def four():
    s = Hall(4); D = 14; o = S2.layers(); im = stack(s.w, [(o["墙"], -D, 8)]); gl = stack(s.w, [(o["反光"], -D, 8)])
    t = V.sub(V.whole(4)[0], 0, S2.WIDE, 0, 16); g = K(S2.WIDE, 16); g.rect(0, 0, S2.WIDE, 16, "night", 1); [window(t, 50 + i * 124, 140 + i * 124, 0, 16, g, 3) for i in range(6)]; q = (t.k == 0) & (t.m == M["night"])      # 楼面在 238 行时，顶上多露出来的 8 行
    for x, n in ((157, 90), (406, 70)): V.seep(t, x, 0, 16, 5, x)
    V.fine(t); light(t, V.lamps(4), *V.FACE[4]); corners(t, .9, 190 + S2.D_, 158, end=S2.WIDE); t.m[q] = 0; m = K(S2.WIDE, 16); [m.rect(x, 0, x + 1, 16, "iron", 3) for x in (360, 844, 522, 587)]; light(m, S2.L, .3, 1, .3); t.over(m); HE.paste(im, t.image().crop((0, 0, S2.WIDE, 8)), -D, 0)
    k = K(s.w, H); clock(k, 791, 92, 21, (4, 41)); k.rect(786, 114, 797, 118, 'brass', 3.6); light(k, [Light(830, 78, 1.1, 60, 30, 'a')], .5, 1.2, .4); im.alpha_composite(k.image())      # 候车厅的大钟，挂在队尾和电梯之间那面墙上
    lob = W.lobby(4); a = lob.image(); b = np.array(a); gs = (lob.m == M["night"]) | (((lob.m == M["lamp"]) | (lob.m == M["bone"])) & (lob.box(18, 6, 84, FL - 76) | lob.box(398, 6, 464, FL - 76))); b[gs] = 0; HE.paste(im, Image.fromarray(b), s.lob, 0); HE.paste(im, toe(4), s.lob, 270)
    # 左头：一根半露的石墩，正好让开第一扇窗
    c = K(60, H); pier(c, 0, 24, 0, FL, 2.8, 51, 14, (168,)); V.fine(c); light(c, [Light(g.x - D, g.y + 8, g.p, g.r, g.z, g.tint, g.cone, g.spill) for g in S2.L], *V.FACE[4]); HE.paste(im, c.image().crop((0, 0, 27, H)), 0, 0)
    pad = lambda i: stack(i.width, [(i.crop((0, 60, i.width, 61)).resize((i.width, 8), 0), 0, 0), (i, 0, 8)]); sk = np.array(o["天"]); top = np.zeros((8, sk.shape[1], 4), np.uint8); top[:] = np.median(sk[0], 0); s.sky = (Image.fromarray(np.vstack([top, sk])), stack(o["城"].width, [(o["城"], 0, 8)])); s.gl = gl; s.wall = im; s.L = [Light(g.x - D, g.y + 8, g.p, g.r, g.z, g.tint, g.cone, g.spill, g.wide) for g in S2.L] + [Light(s.lob + 120, 74, 2.8, 58, 26, "a"), Light(s.lob + 372, 42, 1.6, 50, 24, "a")]; s.pick = 196; s.rays = [(x + S2.D_ - D, w, k, (92, 62, 24), n) for x, w, k, n in S2.RAYS] + [(462 + S2.D_ - D, 3, .25, (92, 62, 24), 20)]
    n = K(fw(4), H); N_.palm(n, at(196, 40)); trolley(n, at(196, 378), 288, 1.8, seed=5); bench_back(n, at(700, 60)); light(n, [Light(at(196, 150), 88, 2.3, 60, 24, "a", 1.3, .22), Light(at(196, 200), -60, .34, 160, 80, "q"), Light(at(640, 340), 70, 1.6, 90, 40, "a")], .1, 1.1, .3, .9); s.front = n.image(); return s
def bench_back(c, x):
    """近景：一排长椅的背，椅背上搭着一件大衣"""
    for i in range(3): X = x + i * 58; c.round(c.box(X, 244, X + 54, 262), "wood", 1.8, 3); c.round(c.box(X, 266, X + 54, 284), "wood", 1.5, 3); [c.round(c.box(X + v, 238, X + v + 5, 284), "iron", 1.7, 2) for v in (3, 46)]
    b = c.round(c.blob([(x + 66, 240), (x + 80, 236), (x + 104, 238), (x + 110, 256), (x + 107, 290), (x + 62, 290), (x + 62, 258)]), "olive", 1.8, 5); [c.shade(c.path([(x + v, 246), (x + v - 3, 288)], 3) & b, -.7) for v in (76, 92)]
# ---- 3 柜台 ----
def three():
    s = Hall(3); f = 3; w = s.w; c = K(w, H); face(c, 0, 0, w, FL, 3.1, 12, 'marble', 76, .18, (-.4, .1), .9, cut=cuts(w, (104, 404), 76, 12), wave=34); hbar(c, 0, w, FL - 116, 2, 3.8); c.shade(c.box(0, FL - 114, w, FL - 112), -.6); dado(c, 0, w, FL - 30, FL, 2.6, 13, False); hbar(c, 0, w, FL - 12, 2, 3.4); x9 = w - 28
    band(c, 0, w, 14, 12, 3.7, 61); c.shade(c.box(0, 0, w, 14), -1.2); face(c, 0, 28, w, 52, 4.3, 62, w=96, fall=(-.3, .1)); c.shade(c.box(0, 28, w, 33), -.6); hbar(c, 0, w, 52, 2, 4.2); c.shade(c.box(0, 54, w, 57), -.8); V.tiles(c, 424, 34, ((0, 2), (1, 2)), 2); V.crack(c, [(150, 54), (145, 70), (151, 88), (146, 106)], 4); V.crack(c, [(1040, 28), (1036, 40), (1041, 52)], 6)
    B = ((500, 556, "板"), (576, 652, "亮"), (672, 730, "半"), (750, 854, "报"), (873, 901, "小"), (920, 976, "帘"), (996, 1056, "板")); T = FL - 46
    # 台子以上：一排窗口，石柱隔开；台子以下：一条长石台
    c.shade(c.box(484, 96, x9, T), -.4); band(c, 482, x9, 84, 12, 3.6, 63); E = [484] + [(a[1] + b[0]) // 2 for a, b in zip(B, B[1:])] + [x9 - 9]
    face(c, 482, T + 6, x9, FL, 2.9, 64, "marble", 66, .22, (.2, -.4), 1, .24); rows = []
    for a, b in zip(E, E[1:]): b_ = (a + 11, T + 14, b - 11, FL - 13); c.shade(c.box(*b_), -.5); bevel(c, *b_, 2, True)
    for i, x in enumerate(E): jamb(c, x - 7, 96, x + 7, T, 3.3, 70 + i, 2); jamb(c, x - 9, T - 10, x + 9, T, 3.5, 80 + i, 1); jamb(c, x - 8, T + 6, x + 8, FL, 3.2, 90 + i, 2)
    c.rect(482, FL - 8, x9, FL, "marble", 2.6); grain(c, c.box(482, FL - 8, x9, FL), 66); c.ny[FL - 8, 482:x9] = -1; hbar(c, 484, x9, FL - 20, 3, 4.2); [(c.rect(x - 2, FL - 21, x + 3, FL - 8, "brass", 3.4), bevel(c, x - 2, FL - 21, x + 3, FL - 8, 1, False)) for x in (512, 606, 742, 860, 948, 1050)]; c.shade(c.box(484, FL - 17, x9, FL - 14), -.8)
    holes = []
    for a, b, k in B:
        y0 = 104
        if k == "小": y0 = 148; c.rect(a - 6, 96, b + 6, 144, "marble", 2.6); panel(c, a - 5, 98, b + 5, 142, 2.8, a, "leather", False)
        if k == "板": wood(c, a, y0, b, T, 2.4, a, "wood"); m = (a + b) // 2; panel(c, a, y0, m, T, 2.5, a, "leather", False); panel(c, m, y0, b, T, 2.4, a + 1, "leather", False); hbar(c, m - 9, m + 9, 152, 3, 4.6)
        if k == "半": shutter(c, a, y0, b, T, 7, .58); holes.append((a, 147, b, T))
        if k == "帘": shutter(c, a, y0, b, T, 9, .9)
        if k == "亮": holes.append((a, y0, b, T))
        if k == "报": holes.append((a, y0, b, T))
        if k == "小": holes.append((a, y0, b, T))
        frame(c, a, y0, b, T)
        if k == "亮": [vbar(c, a + 8 + i * 14, y0, T - 24, 2, 4.2) for i in range(5)]; hbar(c, a, b, T - 26, 3, 4.4); hbar(c, a, b, y0 + 18, 2, 4)
        if k == "报": [vbar(c, v, y0, T, 3, 4) for v in (a + 32, a + 70)]; hbar(c, a, b, y0 + 20, 2, 4)
        if k == "小": hbar(c, a, b, T - 16, 2, 4.4); vbar(c, (a + b) // 2 - 1, y0, T - 16, 2, 4.2)
    band(c, 480, x9 + 2, T - 1, 7, 4.9, 65, 6); hbar(c, 480, x9 + 2, T + 5, 2, 4.8); mail(c, 482, x9, 62, ((566, 100, 0), (740, 100, 1), (862, 100, 0), (984, 100, 1)), hide=(545, 678)); pier(c, x9, w, 0, FL, 3.2, 95, 14, (60,)); pier(c, 470, 488, 26, FL, 3.3, 96, 14, (88,)); clock(c, 802, 70, 15, (4, 41)); W.pend(c, 612, 0, 0, r=1) if 0 else None
    plate(c, 551, 30, 677, 80, 14); words3(c, ("回程票", "RETURN TICKETS", "BILLETS RETOUR"), 614, 33, "bone", 6.2, 14)
    # 台面上的东西
    bell_(c, 640, T - 1); bag(c, 716, T - 5, 18, 8, 0, "bone", 5, 3, "卷"); c.round(c.box(838, T - 13, 848, T - 1), "ochre", 4.6, 2); c.rect(840, T - 16, 846, T - 13, "brass", 5); [c.rect(934 + i % 2, T - 3 - i * 2, 956 - i % 3, T - 1 - i * 2, "bone", 5.6 - i % 2, .8) for i in range(6)]
    # 电梯间：左边一排叫号的小机器，右边一盏壁灯
    k = door_in(c, 3); num(c, 84, FL); wood(c, 14, FL - 22, 70, FL - 17, 4.2, 5, "wood", False); c.ny[FL - 22, 14:70] = -1; [vbar(c, v, FL - 17, FL, 4, 3, "iron") for v in (18, 62)]; bag(c, 32, FL - 31, 22, 17, 0, "plum", 4, 5)
    L = [Light(612, 146, 2.6, 52, 22, "a"), Light(802, 150, .9, 50, 22, "a"), Light(887, 166, 1.1, 24, 14, "a"), Light(404, 116, 2.0, 52, 24, "a"), Light(104, 116, 1.7, 50, 24, "a"), Light(1000, 40, .6, 90, 40, "a"), Light(700, 30, .6, 120, 50, "a")]; s.L = L
    V.fine(c); light(c, L, *FACE3); corners(c, .9, 640, 150)
    for a, y0, b, y1 in holes:
        q = c.box(a, y0, b, y1) & ((c.m == M["marble"]) | (c.m == M["wood"]) | (c.m == M["stone"])) & (c.Y < T - 1); c.m[q & ~(c.box(716 - 10, T - 12, 716 + 10, T))] = 0
    g = K(w, H); V.ground(g, 0, w, FL, 2.2, 3); light(g, L, *V.FLOOR[2]); g.shade(g.box(484, FL + 3, x9, FL + 7), -.9); V.pool(g, 612, FL, 60, .9); c.over(g); cut_door(c, 3, L)
    m = K(w, H); sconce(m, 404, 116, -1); sconce(m, 104, 116, 1); c.rect(884, 150, 891, 153, "lamp", 10, 0); light(m, L[3:5], .3, 1, .3); c.over(m); s.K = c.__class__(1, 1); s.lobby_k = V.sub(c, 0, 480, 0, 270)
    bk = K(w, H); paper(bk, 784, T + 2); light(bk, L[:3], .5, 1.2, .5); s.behind = bk.image(); person(c, "stilt", 664, L, flip=True, dim=.2); person(c, "mossling", spot(3, "森林旅客"), L, dim=.2); person(c, "hermit", 906, L, dim=.4, flip=True); person(c, "cairn", 1012, L, dim=1.2, flat=.3, flip=True)
    of = office(330, 120); s.rooms = [(of, 614, 88, 42), (dark(of, .2), 701, 92, 33), (dark(of, .34), 802, 90, 56), (dark(of, .5), 887, 98, 18)]; s.wall = c.image(); s.pick = 500; A_ = (92, 62, 24); s.rays = [(600, 4, .5, A_, 30), (622, 6, .7, A_, 38), (404, 3, .3, A_, 20), (802, 3, .2, A_, 18)]
    n = K(fw(3), H); rope(n, [at(480, -40 + i * 96) for i in range(3)], 298, 60, "red", 1.7, 4); N_.forms(n, at(330, 226)); plant(n, at(0, 452)); rope(n, [at(626, 250 + i * 96) for i in range(3)], 298, 60, "red", 1.7, 4); light(n, [Light(at(500, 112), 120, 1.6, 80, 40, "a"), Light(at(100, 304), 110, 1.2, 80, 40, "a")], .1, 1, .35, .5); s.front = n.image(); return s
FACE3 = (.55, 1.3, .5)
def dark(im, k): a = np.array(im); a[..., :3] = a[..., :3] * k; return Image.fromarray(a)
def num(c, x, fl):
    """取号机：细脚、圆肚子，吐着半张号"""
    vbar(c, x - 2, fl - 34, fl - 3, 5, 3.4, "iron"); c.round(c.disc(x + .5, fl - 1, 9, 3) & (c.Y < fl), "iron", 3, 2); c.round(c.box(x - 10, fl - 58, x + 11, fl - 32), "red", 4, 4); c.rect(x - 7, fl - 54, x + 8, fl - 46, "iron", 1); c.rect(x - 5, fl - 53, x + 6, fl - 47, "warp", 5.4, 0); c.rect(x - 4, fl - 41, x + 5, fl - 39, "iron", .8); c.rect(x - 3, fl - 40, x + 4, fl - 33, "bone", 6.4); c.rect(x - 11, fl - 60, x + 12, fl - 57, "brass", 4.8)
def plant(c, x):
    """近景：一盆没人浇水的大叶子"""
    c.round(c.blob([(x - 26, 252), (x + 26, 252), (x + 20, 290), (x - 20, 290)]), "rust", 1.6, 6)
    for a, h, d, l in ((-30, 74, -1, 1.2), (24, 86, 1, 1.5), (-10, 104, -1, 1.8), (10, 60, 1, 1.4), (-44, 40, -1, 1.5), (42, 48, 1, 1.2)):
        q = [(x, 252), (x + a * .3, 252 - h * .6), (x + a * .8, 252 - h)]; c.round(c.tube(q, 2, 1.4, 20), "moss", l, 1); X, Y = q[-1]; b = c.round(c.blob([(X - d * 6, Y + 6), (X + d * 2, Y - 13), (X + d * 24, Y - 12), (X + d * 36, Y + 8), (X + d * 16, Y + 12)]), "moss", l + .4, 5); c.shade(c.path([(X, Y), (X + d * 16, Y - 2), (X + d * 34, Y + 7)], 1) & b, -.9)
# ---- 5 过夜廊 ----
def five():
    s = Hall(5); w = s.w; c = K(w, H); lob = W.lobby(5); J = 478; t = FL - 116; CE = 54
    V.face(c, J, CE, w, t, 3.5, 47, w=88, fall=(-.6, .15)); V.damp(c, J, w, t, 22, 48, .45); r = rng(J, 5); x = J; i = 0
    while x < w: q = int(r.integers(34, 52)); q = w - x if w - x - q < 26 else q; panel(c, x, t + 5, x + q, FL - 48, 3.1 + r.normal(0, .15), 260 + i, "leather", False); panel(c, x, FL - 44, x + q, FL - 7, 2.9 + r.normal(0, .15), 290 + i, "leather", False); x += q; i += 1
    wood(c, J, t - 1, w, t + 6, 4.2, 13, up=False); c.ny[t - 1, J:w] = -.9; c.shade(c.box(J, t + 6, w, t + 9), -.9); wood(c, J, FL - 48, w, FL - 44, 3.8, 16, up=False); wood(c, J, FL - 7, w, FL, 2.7, 14, up=False); bevel(c, J, FL - 7, w, FL, 1, False)
    V.crack(c, [(800, 68), (795, 84), (801, 100), (797, 118)], 4); V.seep(c, 1066, 68, 44, 5, 5); V.tiles(c, 892, 88, ((0, 2), (0, 3), (1, 2)), 4)
    wins = ((640, 700), (748, 786)); g = K(w, H); g.rect(0, 0, w, H, "night", 1)
    for a, b in wins: window(c, a, b, 82, 112, g, 2 if b - a > 50 else 1, (), l=3.2)
    glass = (c.k == 0) & (c.m == M["night"])
    berth(c, 514, 604, FL, (("teal", "gill"), ("red", "hide")), 128, True); curtain(c, 566, 602, FL - 124, FL - 62, "moss", 3, 4)
    berth(c, 818, 910, FL, (("ochre", "hide"), None), 128); curtain(c, 822, 906, FL - 124, FL - 60, "red", 2.9, 6, 1.2, (872, FL - 88, 40)); 
    berth(c, 1096, 1186, FL, (None, ("plum", "moss")), 128); curtain(c, 1100, 1128, FL - 124, FL - 62, "teal", 2.8, 9); curtain(c, 1102, 1182, FL - 58, FL - 14, "moss", 2.7, 11, 1.2)
    pillows(c, 938, 1040, FL); c.round(c.box(1048, FL - 40, 1082, FL), "wood", 3.4, 3); wood(c, 1045, FL - 43, 1085, FL - 39, 4.6, 8, "wood", False); c.ny[FL - 43, 1045:1085] = -1; panel(c, 1050, FL - 37, 1080, FL - 5, 3, 9, "leather", False); bell_(c, 1058, FL - 43); c.rect(1068, FL - 46, 1080, FL - 43, "bone", 5.6)
    slippers(c, 616, FL); slippers(c, 924, FL, "red"); loft(c, J, w, CE, 9)
    for x, m in ((480, 1), (612, 0), (806, 0), (922, 0), (1200, 1)):
        q = 16 if m else 9; wood(c, x - q // 2, CE + 14, x + q - q // 2, FL, 3.8, x, "leather"); bevel(c, x - q // 2, CE + 14, x + q - q // 2, FL, 2, False, .8); bracket(c, x + q - q // 2, CE + 14, 1); bracket(c, x - q // 2, CE + 14, -1) if x > 500 else 0; wood(c, x - q // 2 - 2, FL - 10, x + q - q // 2 + 2, FL, 3.6, x + 1, "leather"); bevel(c, x - q // 2 - 2, FL - 10, x + q - q // 2 + 2, FL, 1, False)
    wood(c, 472, 0, 488, FL, 3.8, 3, "leather"); bevel(c, 472, 0, 488, FL, 2, False, .8); wood(c, 469, FL - 12, 491, FL, 3.8, 4, "leather"); bevel(c, 469, FL - 12, 491, FL, 1, False); wood(c, 1208, 0, w, FL, 3.4, 7, "leather"); bevel(c, 1208, 0, w + 4, FL, 3, False, .8)
    L = [Light(122, 94, 1.9, 44, 20, "a"), Light(392, 94, 2.2, 50, 22, "a"), Light(724, 100, 1.9, 46, 20, "a"), Light(872, 150, 1.0, 36, 18, "a"), Light(1062, 106, 2.0, 46, 20, "a"), Light(560, 88, .7, 40, 20, "a"), Light(670, 60, .4, 60, 40, "q")]; s.L = L
    V.fine(c); light(c, L, *V.FACE[5]); c.m[glass] = 0; m = K(w, H); sconce(m, 724, 98, -1); sconce(m, 1062, 104, 1); light(m, [L[2], L[4]], .3, 1, .3); c.over(m); c.m[:, :472] = 0
    # 楼面：电梯间还是磨石，过了柱子是木地板，上头铺一条旧地毯
    g = K(w, H); r = rng(5, 5); x = 488
    for j, (y, h) in enumerate(((FL + 3, 9), (FL + 12, 12), (FL + 24, 18))):
        x = 484 - j * 17
        while x < w: q = int(r.integers(70, 150)); wood(g, max(484, x), y, min(w, x + q), y + h, 2.2 - j * .3 + r.normal(0, .12), x + j, "leather", False); g.shade(g.box(x + q - 1, y, x + q, y + h), -.9); x += q
        g.shade(g.box(484, y, w, y + 1), .6); g.shade(g.box(484, y + h - 1, w, y + h), -.9)
    wood(g, 484, FL, w, FL + 3, 4.4, 77, "leather", False); g.ny[FL, 484:] = -1; q = g.box(508, FL - 1, 1190, FL + 2); g.put(q, "red", 3.6); g.l[q] += (np.round(noise(H, w, 17, 3, 5) * 2) / 2 * .6)[q]; g.shade(g.box(508, FL + 1, 1190, FL + 2), -1.4); [g.rect(v, FL - 1, v + 4, FL + 2, "ochre", 3.8) for v in (508, 1186)]; g.rect(480, FL, 486, H, "brass", 3.4); bevel(g, 480, FL, 486, H, 1, False)
    light(g, L, *V.FLOOR[5]); c.over(g); im = stack(w, [(lob.image(), 0, 0)]); lg = K(480, H); W.ground(lg, 5, 0, 480, FL); light(lg, L, *V.FLOOR[5]); HE.paste(im, lg.image().crop((0, 270, 480, H)), 0, 270); 
    p = c; person(p, "trio", 786, L, dim=.9, flat=.35, sleep=True); person(p, "stilt", 742, L, dim=.4, flat=.2, sleep=True); person(p, "cairn", 692, L, dim=.4, blink=1); person(p, "yak", spot(5, "叫醒一位"), L, dim=.4, sleep=True); person(p, "hermit", 1104, L, dim=.5, flip=True)
    HE.paste(im, c.image(), 0, 0); s.wall = im; s.sky = two(560, 112, 21); s.gl = glare(w, glass); s.pick = 520; A_ = (84, 56, 22); s.rays = [(724, 4, .45, A_, 22), (1062, 4, .4, A_, 20), (392, 3, .3, A_, 18)]
    n = K(fw(5), H); lantern(n, at(400, 40)); N_.drape(n, at(620, 246), 16, 88, 262, "ochre", 1.5, 21, 158, .25); cot(n, at(746, 420)); N_.airing(n, at(210, 310), 20, 92, 23); light(n, [Light(at(520, 210), 100, 1.4, 90, 50, "a"), Light(at(746, 316), 104, 1.3, 90, 50, "a"), Light(at(180, 212), 94, 1.1, 90, 50, "a")], .1, 1.1, .35, .6); s.front = n.image(); return s
def slippers(c, x, fl, m="teal"): S3.shoe(c, x, fl, m, 4.4, 10); S3.shoe(c, x + 8, fl, m, 4.8, 10)
def lantern(c, x):
    """近景：吊在梁上的一盏灭了的灯，和一串换洗的袜子"""
    c.rect(x, -4, x + 2, 34, "iron", 1.8); c.round(c.box(x - 9, 34, x + 11, 40), "brass", 2.2, 2); c.round(c.blob([(x - 8, 40), (x + 10, 40), (x + 14, 56), (x + 8, 74), (x - 6, 74), (x - 12, 56)]), "glass", 1.8, 5); c.round(c.box(x - 7, 73, x + 9, 78), "brass", 2, 2)
def cot(c, x):
    """近景：床头的铁栏杆，搭着一条毯子"""
    c.round(c.tube([(x, 286), (x, 222), (x + 10, 208), (x + 96, 208), (x + 106, 222), (x + 106, 286)], 4, 4, 30), "iron", 1.6, 3); [vbar(c, x + v, 212, 286, 4, 1.4, "iron") for v in (26, 52, 78)]
    b = c.round(c.blob([(x + 40, 206), (x + 60, 202), (x + 92, 204), (x + 98, 214), (x + 100, 262), (x + 88, 266), (x + 70, 262), (x + 52, 268), (x + 38, 264), (x + 36, 214)]), "red", 1.6, 6); [c.shade(c.path([(x + v, 212), (x + v - 2, 262)], 3) & b, -.7) for v in (54, 74, 88)]; c.shade(c.box(x + 36, 246, x + 102, 252) & b, .9)
# ---- 6 出发口 ----
def six():
    s = Hall(6); w = s.w; X6 = spot(6, "门"); S3.DX, S3.DY = X6, FL - 18; c = K(w, H); d = 60; e = 14; Y0 = FL - 24
    V.face(c, 0, 0, w, Y0, 3.8, 41, fall=(-1.1, .25)); V.band(c, 0, w, FL - 67, 8, 3.4, 42); V.damp(c, 0, w, FL - 29, 22, 43); V.tiles(c, 171 + d, 28, ((0, 1), (0, 2), (0, 1)), 1); V.tiles(c, 400 + d, 132, ((0, 2), (0, 3), (0, 3), (0, 2)), 2); V.tiles(c, 700, 182, ((2, 1), (0, 3), (0, 3)), 3); V.crack(c, [(424 + d, 0), (418 + d, 18), (425 + d, 37), (420 + d, 53), (423 + d, 80)], 4, ((2, (436 + d, 49)),)); V.crack(c, [(966, 0), (961, 20), (968, 41), (963, 60)], 7)
    V.dado(c, 0, w, Y0, FL, 2.4, 44); g = K(w, H); g.rect(0, 0, w, H, "night", 1)
    for a, b in ((94, 152), (516, 574), (636, 694)): window(c, a, b, 0, 162, g, 2, (46, 106))
    glass = (c.k == 0) & (c.m == M["night"]); column(c, 218, 0, FL, 26, 2.8, cap=False, band=(167,)); [words(c, t, 271, y, "stone", 2.8, 12, q, 1, "m", 0) for t, y, q in (("出发", 86, 6), ("DEPARTURES", 106, 0), ("DÉPARTS", 123, 1))]; V.seep(c, 422 + d, 78, 74, 5, 5); V.seep(c, 180, 0, 80, 5, 6); V.seep(c, 980, 30, 80, 5, 8); pier(c, 0, 26, 0, FL, 2.8, 47, 14, (167,))
    dead(c, 1032, FL); door_in(c, 6); L = [Light(X6, 186, 1.7, 40, 22, "q", None, 1, 12), Light(124, 34, .4, 120, 60, "q"), Light(545, 34, .42, 110, 60, "q"), Light(665, 34, .42, 110, 60, "q"), Light(846, 150, .55, 90, 50, "a", None, 1, 40)]; s.L = L
    light(c, L, .5, 1.3, .6); corners(c, 1.5, X6 - 10, 174, end=700); S3.door(c); S3.door_glow(c); V.fine(c); c.m[glass] = 0
    g = K(w, H); V.ground(g, 0, w, FL, 1.8, 15)
    for i in range(2): x = 58 + i * 11; y = S3.DY + i * 9; g.rect(X6 - x, y, X6 + x, y + 9, "stone", 2.4); g.rect(X6 - x, y, X6 + x, y + 2, "stone", 3.8); g.ny[y:y + 2, X6 - x:X6 + x] = -1; g.rect(X6 - x, y + 2, X6 + x, y + 3, "stone", 1.6)
    light(g, L + [Light(X6, S3.DY - 10, .5, 30, 16, "q", None, 1, 16)], .5, 1.1, .6); g.rect(286, FL, 290, FL + 2, "brass", 7); b = K(w, H)
    for x, m, l, W_, t in ((422, "leather", 4, 10, 0), (429, "leather", 4.4, 10, 0), (445, "olive", 4, 8, 9), (452, "olive", 4.6, 8, 9), (468, "red", 4.4, 7, 0), (473, "red", 5, 7, 0)): S3.shoe(b, x, FL, m, l, W_, t)
    rope(b, (500, 548, 604, 652), FL, 34); rope(b, (706, 748), FL, 34); light(b, L, .5, 1.4, .6); c.over(g); c.over(b); cut_door(c, 6, L); s.lobby_k = V.sub(c, s.lob, s.lob + 480, 0, 270); S3.going(c, "stilt", X6 - 5, S3.DY); put_person(c, "trio", 260, FL, L)
    s.wall = c.image(); s.sky = two(560, 192, 9); s.gl = glare(w, glass); s.pick = 146; T = (36, 84, 74); s.rays = [(X6 + a, h, k, T, n) for a, h, k, n in ((-34, 2, .4, 20), (-21, 4, .6, 30), (-4, 8, 1.0, 46), (13, 4, .75, 38), (26, 3, .5, 27), (41, 2, .35, 17))]
    n = K(fw(6), H); coatrack(n, at(60, 26), 298, 1.4); N_.shoes(n, at(60, 436)); trolley(n, at(440, 40), 286, 1.5, seed=12); light(n, [Light(at(60, 300), 186, 1.7, 40, 22, "q", None, 1, 12), Light(at(60, 60), 34, .4, 120, 60, "q"), Light(at(400, 200), 40, .7, 120, 60, "q")], .1, 1.1, .4, .6); s.front = n.image(); return s
def dead(c, x, fl):
    """另一扇出发的门：早就不亮了，用两块木板封着"""
    for h, w_, m, l in ((112, 38, "stone", 3.0), (106, 33, "stone", 2.2), (101, 29, "brass", 2.6), (98, 26.5, "stone", 1.8)): c.put(c.box(x - w_, fl - h + w_, x + w_, fl) | (c.disc(x, fl - h + w_, w_, w_) & (c.Y < fl - h + w_)), m, l)
    q = c.box(x - 24, fl - 95 + 24, x + 24, fl) | (c.disc(x, fl - 71, 24, 24) & (c.Y < fl - 71)); c.put(q, "warp", 1.1, .5); n = noise(c.h, c.w, 3, 44, 9); c.l[q] += np.round(n * 2)[q] / 2 * .5; c.shade(q & (c.Y < fl - 88), -.5)
    for y, l, s_ in ((fl - 66, 3.4, 5), (fl - 36, 3.0, 9)): c.shade(c.box(x - 33, y + 10, x + 33, y + 13), -.9); wood(c, x - 34, y, x + 34, y + 10, l, s_, "wood", False); bevel(c, x - 34, y, x + 34, y + 10, 1, False); [c.rect(v, y + 4, v + 2, y + 6, "iron", 4.4) for v in (x - 30, x + 28)]
# ---- 1 地铁口 ----
def one():
    s = Hall(1); w = s.w; c = K(w, H); x9 = w - 26; face(c, 0, 0, w, FL, 2.9, 3, 'marble', 72, .18, (-.4, .1), .9, cut=cuts(w, (98, 392, 584, 766), 72, 3), wave=34); face(c, 0, FL - 88, w, FL - 58, 4.5, 4, w=70, fall=(.1, -.1)); hbar(c, 0, w, FL - 90, 2, 4.4); c.shade(c.box(0, FL - 88, w, FL - 86), -.7); hbar(c, 0, w, FL - 58, 2, 3.8); dado(c, 0, w, FL - 26, FL, 2.5, 5, False, 80)
    bays = ((240, 226, 92), (584, 92, 74), (766, 74, 66), (952, 96, 80), (1106, 46, 52)); ar = np.zeros((H, w), bool)
    for x, rx, ry in bays: ar |= c.disc(x, 112, rx, ry) & (c.Y < 113)
    up = (c.Y < 112) & ~ar; c.put(up, "marble", 2.7); V.grain(c, up, 9); big = noise(H, w, 60, 40, 8); c.l[up] += (big * .4 + noise(H, w, 30, 26, 18) * .3)[up]; c.cx[up] += (noise(H, w, 21, 27, 14) * 12)[up]; c.cy[up] += (noise(H, w, 24, 19, 15) * 12)[up]; q = up & ~np.roll(up, -3, 0); c.l[q] += 1.5; q2 = up & (np.roll(ar, 3, 1) | np.roll(ar, -3, 1)) & ~q; c.l[q2] += .9; dn = ar & (np.roll(up, 5, 0)); c.shade(dn, -.8); c.shade(ar & np.roll(up, 2, 0), -.6); inn = ar & (c.Y < 112); c.l[inn] -= (.25 * np.clip((112 - c.Y + noise(H, w, 26, 30, 19) * 14) / 60, 0, 1) * (c.Y < 104))[inn]
    for x, rx, ry in bays[:3]: y = 112 - ry; q = c.area([(x - 9, y - 9), (x + 10, y - 9), (x + 7, y + 7), (x - 6, y + 7)]); c.shade(np.roll(q, 3, 0) & ~q, -.8); c.round(q, 'marble', 4.2, 2)      # 拱心石
    for i, x in enumerate((476, 680, 846, 1058)): pier(c, x - 11, x + 11, 100, FL, 3.3, 20 + i, 14, (FL - 92,)); jamb(c, x - 15, 98, x + 15, 108, 3.9, 30 + i, 2); c.shade(c.box(x - 13, 108, x + 13, 111), -.8)
    [(jamb(c, a, 105, b, 114, 3.6, 60 + b, 2), c.shade(c.box(a, 114, b - (a < 9), 117), -.8)) for a, b in ((-6, 17), (1149, x9 + 4))]      # 两头的拱落在石托上
    pier(c, x9, w, 0, FL, 3.2, 40, 14, (FL - 92,)); V.crack(c, [(300, 0), (295, 12), (302, 24)], 4); V.seep(c, 1034, 60, 70, 5, 5, .4); V.seep(c, 130, 50, 80, 5, 7, .4); V.tiles(c, 700, FL - 88, ((0, 1), (0, 2), (0, 2)), 1)
    # 站台门：拱洞里两扇铜框玻璃门，一扇开着；上头半圆的亮窗
    x0, x1 = 892, 1012; m = 952; y0 = 116; jamb(c, x0 - 12, y0 - 6, x0, FL, 3.7, 50, 3); jamb(c, x1, y0 - 6, x1 + 12, FL, 3.7, 51, 3); jamb(c, x0 - 14, y0 - 12, x1 + 14, y0, 4.0, 52, 2); hole = c.box(x0, y0, x1, FL); fan = c.disc(m, y0 - 12, 58, 50) & (c.Y < y0 - 12); ring_ = c.disc(m, y0 - 12, 66, 58) & (c.Y < y0 - 12) & ~fan; c.put(ring_, "marble", 3.7); V.grain(c, ring_, 12); c.l[ring_ & ~np.roll(ring_, 1, 0)] += 1; c.put(fan, "lamp", 5.4, .1); d_ = np.hypot(c.X - m, (c.Y - y0 + 12) * 1.15); c.l[fan] += (np.round(np.clip(1.4 - d_ / 34, -1, 1.4) * 2) / 2 * 1.5 + noise(H, w, 9, 24, 61) * .9 + noise(H, w, 22, 14, 62) * .7)[fan]
    for a in (-1, 0, 1): 
        X = m + a * 27; vbar(c, X - 1, y0 - 12 - (50 if a == 0 else 44), y0 - 12, 3, 3.6)
    e2 = c.disc(m, y0 - 12, 24, 20) & ~c.disc(m, y0 - 12, 21.4, 17.4) & (c.Y < y0 - 12); c.put(e2, "brass", 4); c.shade(fan & np.roll(~fan, 2, 0), -1)
    plate(c, 838, 26, 926, 70, None) if 0 else None; ticketbox(c, spot(1, "售票机") - 18, FL); mapboard(c, 712, 118, 812, 176); turnstile(c, 862, FL); door_in(c, 1); bin_(c, 652, FL); stand(c, 1038, FL); kiosk(c, 1096, 1152, 120, FL)
    P = ((98, 96, 34), (392, 84, 30), (584, 92, 38), (766, 96, 46)); L = [Light(x, y + 12, 2.5, 56, 26, "a") for x, y, _ in P] + [Light(m, 176, 2.6, 60, 26, "a", None, 1, 40), Light(1106, 120, .8, 40, 24, "a")]; s.L = L
    T_ = lambda x, cx, rx, ry: round(112 - ry * math.sqrt(1 - ((x - cx) / rx) ** 2)); P = ((98, 96, T_(98, *bays[0])), (392, 84, T_(392, *bays[0])), (584, 92, 45), (766, 96, 53)); [W.pend(c, x, t, y, "brass", 11) for x, y, t in P]; [c.round(c.box(x - 3, t, x + 4, t + 4), "brass", 4.2, 1) for x, y, t in P]; V.fine(c); lampk = c.m == M["lamp"]; light(c, L, .55, 1.3, .5); corners(c, .8, 700, 150); c.m[hole] = 0
    k = K(w, H)                                                            # 门扇
    for a, b in ((x0, m - 26), (m + 28, x1)): 
        for u, v in ((a, a + 6), (b - 6, b)): vbar(k, u, y0, FL, 6, 3.8)
        hbar(k, a, b, y0, 5, 4.2); hbar(k, a, b, FL - 44, 4, 4.2); k.rect(a + 6, FL - 40, b - 6, FL - 8, "stone", 3); bevel(k, a + 6, FL - 40, b - 6, FL - 8, 2, True); k.rect(a, FL - 8, b, FL, "brass", 3.4); bevel(k, a, FL - 8, b, FL, 1, False)
    k.round(k.box(m - 36, FL - 76, m - 32, FL - 52), "brass", 5.4, 1); k.round(k.box(m + 34, FL - 76, m + 38, FL - 52), "brass", 5.4, 1); light(k, [Light(m, 170, 1.8, 60, 26, "a", None, 1, 30)], .4, 1.3, .5); c.over(k)
    pl = K(w, H); plate(pl, m - 82, 18, m + 82, 38, 0); words(pl, "地铁", m - 54, 21, "bone", 6.6, 12, 4, .5, "m", -1.6); words(pl, "METRO", m - 4, 21, "bone", 6, 12, 2, .5, "m", -1.6); words(pl, "MÉTRO", m + 50, 21, "bone", 6, 12, 2, .5, "m", -1.6); light(pl, L, .5, 1.2, .4)
    g = K(w, H); V.ground(g, 0, w, FL, 2.2, 21); light(g, L, *V.FLOOR[2]); V.pool(g, m, FL, 78, 1.1); c.over(g); cut_door(c, 1, L); s.lobby_k = V.sub(c, 0, 480, 0, 270); c.over(pl)
    person(c, "hermit_sit", 104, L, dim=.4); person(c, "snail", 694, L, dim=.2, phase=.2); person(c, "angler", spot(1, "赶车的") + 34, L, phase=.12); person(c, "kettle", 560, L, dim=.3)
    s.wall = c.image(); from .stop import through; s.rooms = [(through(), m, FL - 128, 64)]; s.pick = 690; A_ = (96, 66, 26); s.rays = [(m - 14, 5, .7, A_, 40), (m + 4, 8, .9, A_, 44), (m + 22, 4, .6, A_, 34), (584, 4, .45, A_, 26), (766, 4, .45, A_, 26), (392, 3, .4, A_, 22), (98, 3, .4, A_, 22)]
    n = K(fw(1), H); column(n, at(560, 200), -4, 284, 56, 1.4, cap=False, base=False, band=(56, 62)); railing(n, at(700, -40), at(700, 110)); railing(n, at(330, 60), at(330, 230)); light(n, [Light(at(560, 206), 100, 1.7, 90, 40, "a"), Light(at(90, 262), 100, 1.5, 90, 40, "a"), Light(at(100, 292), 100, 1.4, 90, 40, "a")], .1, 1.1, .35, .5); s.front = n.image(); return s
def bin_(c, x, fl): c.shade(c.box(x + 9, fl - 24, x + 14, fl), -.8); c.round(c.blob([(x - 9, fl - 26, 1), (x + 9, fl - 26, 1), (x + 7, fl, 1), (x - 7, fl, 1)]), "iron", 3.4, 4); c.rect(x - 10, fl - 28, x + 11, fl - 25, "brass", 4.6); [c.shade(c.box(x + v, fl - 24, x + v + 1, fl - 2), -.9) for v in (-4, 1, 5)]; c.round(c.blob([(x - 5, fl - 28), (x - 3, fl - 34), (x + 4, fl - 33), (x + 6, fl - 28)]), "bone", 5.6, 2)
def stand(c, x, fl):
    """伞架，插着两把没人要的伞"""
    for a, m, h in ((-3, "red", 46), (4, "teal", 40)): c.round(c.blob([(x + a - 3, fl - h + 10), (x + a + 3, fl - h + 10), (x + a + 2, fl - 4), (x + a - 1, fl - 4)]), m, 3.8, 2); c.round(c.tube([(x + a, fl - h + 11), (x + a, fl - h + 2), (x + a + 2, fl - h - 1), (x + a + 5, fl - h + 1)], 1.2, 1.1, 14), "wood", 4.8, 1)
    c.round(c.box(x - 9, fl - 20, x + 11, fl), "iron", 3, 3); c.rect(x - 10, fl - 22, x + 12, fl - 19, "brass", 4.6); c.rect(x - 10, fl - 3, x + 12, fl, "brass", 3.4)
def railing(c, x0, x1):
    """近景：进站口的铜栏杆"""
    c.round(c.box(x0, 240, x1, 248), "iron", 2.6, 3); hbar(c, x0, x1, 264, 4, 2, "iron")
    for x in (x0, (x0 + x1) // 2, x1): c.round(c.box(x - 5, 238, x + 6, 284), "iron", 2.2, 3); c.rect(x - 6, 236, x + 7, 239, "brass", 3.2); c.round(c.disc(x + .5, 230, 7, 7), "brass", 3.4, 3)
# ---- 拼一屏 ----
_g = {}
def gate(f):
    """电梯门洞里：轿厢停着，折门合着。借 trip.py 的厅里那一头"""
    if f not in _g:
        from . import trip as T
        if f in (1, 3, 6): W._c["H", f] = hall(f).lobby_k; W._c["HL", f] = [Light(g.x - LOB[f], g.y, g.p, g.r, g.z, g.tint, g.cone, g.spill, g.wide) for g in hall(f).L]
        t = T.S(f, "厅", 100, [], []); t.h = HE.stand(-400, FL + 2, False); _g[f] = t.hall().crop((W.G0, 0, W.G1, 270))
    return _g[f]
def view(f, cam, h=None, amb=.8, front=True, people=True):
    """镜头左边在 cam 的那一屏"""
    s = hall(f); im = Image.new("RGBA", (480, H), (5, 8, 7, 255)); mid = (s.w - 480) / 2; far = lambda i, k: HE.paste(im, i, 240 - i.width // 2 - round((cam - mid) * RATE[k]), 0)
    if s.sky: far(s.sky[0], "天"); far(s.sky[1], "楼")
    for i, hx, y, half in s.rooms:                                               # 里屋：只在自己那个口子后头露出来
        a, b = max(0, hx - half - cam), min(480, hx + half - cam)
        if b > a: X = 240 - i.width // 2 - round((cam - hx + 240) * RATE["里"]); im.paste(i.crop((a - X, 0, b - X, i.height)), (a, y))
    if getattr(s, "behind", None): HE.paste(im, s.behind, -cam, 0)
    HE.paste(im, gate(f), s.lob + W.G0 - cam, 0); HE.paste(im, s.wall, -cam, 0)
    if getattr(s, "gl", None): HE.paste(im, s.gl, -cam, 0)
    if h: HE.put(im, h, s.L, amb, cam)
    im = Image.fromarray(reflect(np.array(im), FL + 3, H, [(x - cam, w, k, c, n) for x, w, k, c, n in s.rays], .2))
    if front: HE.paste(im, s.front, -round(cam * RATE["前"]) - PF, 0)
    return im.crop((0, 0, 480, 270))
