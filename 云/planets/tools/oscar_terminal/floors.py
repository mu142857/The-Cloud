"""六层在电梯两头的样子，都从 layout.py 读尺寸。
beyond(f)：站在轿厢里，从栅门看出去的那一层；lobby(f)：站在厅里，看电梯门的那一屏；strip()：整口井的井壁，一条到底。
同一层的两张图用同一套墙、灯、家什；镜头反过来，左右也反过来。"""
import numpy as np
from .stuff import *
from .parts import lamp
from .walls import column
from .things import bag, heap
from .layout import FLOORS as F, PIPE, TOP as YTOP, BOTTOM
from .tower import GLYPH
from .things import hose
from . import lift as A, walls as V
G0, G1, GT, FL = 158, 322, 68, 238; OPEN = 154; GW = G1 - G0
BW, BH, BF = 220, 290, 230                                                 # beyond 的画布；地面在第几行
BX = (BW - GW) // 2                                                        # 门洞左边对着画布第几列
def pend(c, x, y0, y, m="stone", r=10): c.rect(x, y0, x + 1, y, "iron", 3); c.round(c.area([(x - 3, y), (x + 4, y), (x + r, y + 7), (x - r + 1, y + 7)]), m, 4.4, 3); c.rect(x - r, y + 7, x + r + 1, y + 9, "brass", 5.6); c.put(c.disc(x + .5, y + 9.5, r / 2, 3.6) & (c.Y > y + 9), "lamp", 10.4, 0)
def win(c, x0, y0, x1, y1, cols=2, rows=(.3,)):
    """高窗：外头是黑天。石头窗套有厚度，铜条把玻璃分开"""
    c.rect(x0 - 4, y0 - 4, x1 + 4, y1 + 4, "stone", 3.4); bevel(c, x0 - 4, y0 - 4, x1 + 4, y1 + 4, 3, False); b = c.box(x0, y0, x1, y1); c.put(b, "night", 1.3 + np.round(np.clip((c.Y - y0) / max(1, y1 - y0) + noise(c.h, c.w, 38, 26, 71) * .17 + noise(c.h, c.w, 12, 6, 72) * .04, 0, 1) * 3) / 3 * .8, .1); r = rng(x0, y1)
    X = x0
    while X < x1: w = int(r.integers(5, 13)); h = int(r.integers(6, 30)); q = c.box(X, y1 - h, X + w, y1) & b; c.put(q, "night", .7, .1); [c.put(c.box(X + 1 + a * 3, y1 - h + 3 + d * 5, X + 2 + a * 3, y1 - h + 5 + d * 5) & q, "lamp", 4.6, 0) for a in range(w // 3) for d in range(h // 5) if r.random() < .2]; X += w + int(r.integers(0, 3))
    [c.put(c.box(a, d, a + 1, d + 1) & b, "bone", 6, 0) for a, d in zip(r.integers(x0, x1, 6), r.integers(y0, y0 + (y1 - y0) // 2, 6))]; w = (c.X - x0) + (c.Y - y0) * .6; c.shade(b & (w > 9) & (w < 17), .5)
    [vbar(c, x0 + (x1 - x0) * i // cols - 1, y0, y1, 2, 3) for i in range(1, cols)]; [hbar(c, x0, x1, int(y0 + (y1 - y0) * q), 2, 3) for q in rows]; c.rect(x0 - 7, y1 + 3, x1 + 7, y1 + 7, "stone", 4.6); c.ny[y1 + 3, x0 - 7:x1 + 7] = -1; c.shade(c.box(x0 - 5, y1 + 7, x1 + 5, y1 + 11), -1)
def rack(c, x0, x1, fl, n=2):
    """行李处的旧木架子"""
    k = max(1, (x1 - x0) // 32); c.rect(x0, fl - n * 30, x1, fl, "wood", 1.6)
    for r_ in range(n):
        y = fl - 4 - r_ * 30
        for i in range(k): w = 22 + (i * 5 + r_ * 3) % 6; bag(c, x0 + (x1 - x0) * (i * 2 + 1) // (2 * k), y - 9, w, 15 + (i + r_) % 3 * 2, 0, ("leather", "red", "hide", "stone", "leather", "olive")[(i * 2 + r_ * 3) % 6], 4 - (i * 7 + r_ * 3) % 4 * .3, i + r_ * 5)
        wood(c, x0 - 2, y, x1 + 2, y + 4, 4.2, r_ + x0, "wood", False); c.ny[y, x0 - 2:x1 + 2] = -1; c.shade(c.box(x0, y + 4, x1, y + 7), -1.2)
    wood(c, x0 - 3, fl - n * 30 - 3, x1 + 3, fl - n * 30 + 1, 4.6, 5, "wood", False); [vbar(c, v, fl - n * 30, fl, 4, 3.4, "wood") for v in (x0 - 2, x1 - 2)]
def counter(c, x, fl, on=True):
    """一个窗口：铜框、栅条、里头的票格"""
    c.rect(x - 4, fl - 96, x + 50, fl - 40, "brass", 3.6); bevel(c, x - 4, fl - 96, x + 50, fl - 40, 2, False); c.rect(x, fl - 92, x + 46, fl - 40, "lamp" if on else "wood", 5.2 if on else 1.2, 0 if on else .3)
    if on:
        for k in range(5): c.rect(x + 3, fl - 84 + k * 9, x + 44, fl - 83 + k * 9, "wood", 3, .1); [c.rect(x + 4 + j * 5, fl - 90 + k * 9 + (j * 7 + k) % 3, x + 8 + j * 5, fl - 84 + k * 9, ("bone", "red", "leather", "bone", "hide")[(j * 3 + k * 2) % 5], 4.2 - (j + k) % 3 * .6, 0) for j in range(8) if (j * 5 + k * 3) % 7]
    else: wood(c, x, fl - 92, x + 46, fl - 40, 2.4, 9, "wood"); [c.shade(c.box(x, fl - 92 + k * 6, x + 46, fl - 91 + k * 6), -.8) for k in range(1, 9)]
    [vbar(c, x + 5 + i * 9, fl - 92, fl - 52, 1, 4) for i in range(5)]; hbar(c, x, x + 46, fl - 53, 2, 4.2); c.rect(x - 8, fl - 41, x + 54, fl - 36, "stone", 5); c.ny[fl - 41, x - 8:x + 54] = -1; c.shade(c.box(x - 6, fl - 36, x + 52, fl - 32), -1)
def skin(c, f, x0, x1, y0, fl):
    """一层的墙：六层六样，都是 walls.py 的画法。大面、水痕、返潮在这里，露几块瓷砖、哪里裂在 wear()"""
    cut = V.CUT[5] if x1 - x0 == 480 else None                              # 整屏宽的只有 5 层走这里；2、4 层的电梯间从 V.whole() 裁
    if f == 6: V.face(c, x0, y0, x1, fl - 24, 3.7, 61, fall=(-.6, .1)); V.band(c, x0, x1, fl - 67, 8, 3.4, 62); V.damp(c, x0, x1, fl - 29, 24, 63); V.dado(c, x0, x1, fl - 24, fl, 2.4, 64)
    if f == 5:
        t = fl - 116; V.face(c, x0, y0, x1, t, 3.5, 40, fall=(-.5, .15), cut=cut); V.damp(c, x0, x1, t, 22, 41, .45); r = rng(x0, 5); x = x0; i = 0
        while x < x1: w = int(r.integers(34, 52)); w = x1 - x if x1 - x - w < 26 else w; panel(c, x, t + 5, x + w, fl - 48, 3.1 + r.normal(0, .15), 200 + i, "leather", False); panel(c, x, fl - 44, x + w, fl - 7, 2.9 + r.normal(0, .15), 230 + i, "leather", False); x += w; i += 1
        wood(c, x0, t - 1, x1, t + 6, 4.2, 3, up=False); c.ny[t - 1, x0:x1] = -.9; c.shade(c.box(x0, t + 6, x1, t + 9), -.9); wood(c, x0, fl - 48, x1, fl - 44, 3.8, 6, up=False); wood(c, x0, fl - 7, x1, fl, 2.7, 4, up=False); bevel(c, x0, fl - 7, x1, fl, 1, False)
    if f == 4: V.face(c, x0, y0, x1, fl - 24, 4.4, 33, fall=(-.5, .1)); V.band(c, x0, x1, fl - 67, 8, 3.8, 34); V.damp(c, x0, x1, fl - 29, 24, 35); V.dado(c, x0, x1, fl - 24, fl, 2.6, 36)
    if f == 3: V.face(c, x0, y0, x1, fl, 3.1, 12, "marble", 76, .18, (-.4, .1), .9); hbar(c, x0, x1, fl - 116, 2, 3.8); c.shade(c.box(x0, fl - 114, x1, fl - 112), -.6); V.dado(c, x0, x1, fl - 30, fl, 2.6, 13, False); hbar(c, x0, x1, fl - 12, 2, 3.4)
    if f == 2: V.face(c, x0, y0, x1, fl - 27, 4.3, 41, fall=(-.6, .1)); V.band(c, x0, x1, fl - 92, 8, 4.2, 44); V.damp(c, x0, x1, fl - 32, 28, 45); V.dado(c, x0, x1, fl - 27, fl, 3, 46)
    if f == 1: V.face(c, x0, y0, x1, fl, 2.9, 3, "marble", 72, .18, (-.4, .1), .9); V.face(c, x0, fl - 88, x1, fl - 58, 4.5, 4, w=70, fall=(.1, -.1)); hbar(c, x0, x1, fl - 90, 2, 4.4); c.shade(c.box(x0, fl - 88, x1, fl - 86), -.7); hbar(c, x0, x1, fl - 58, 2, 3.8); V.dado(c, x0, x1, fl - 26, fl, 2.5, 5, False, 80)
def wear(c, f, fl, where):
    """旧的地方：露出来的瓷砖只在门框边、墙角、墙裙上头；整面墙一根裂缝、两三道水痕"""
    if where == "厅":
        if f == 2: V.tiles(c, 84, fl - 163, ((3, 1), (2, 2), (2, 2), (3, 1)), 1); V.tiles(c, 337, fl - 62, ((0, 1), (0, 3), (0, 2)), 2); V.tiles(c, 445, fl - 62, ((1, 2), (0, 3), (0, 3)), 3); V.crack(c, [(388, 0), (384, 17), (390, 32), (385, 49), (389, 60)], 4, ((2, (400, 44)),)); V.seep(c, 46, 0, 74, 6, 5); V.seep(c, 389, 56, 58, 5, 6); V.seep(c, 468, fl - 82, 34, 4, 7)
        if f == 4: V.tiles(c, 91, fl - 97, ((0, 1), (0, 2), (0, 3)), 1); V.tiles(c, 337, fl - 172, ((0, 2), (0, 2), (0, 1)), 2); V.crack(c, [(388, 0), (383, 15), (389, 33), (384, 50)], 4, ((1, (374, 28)),)); V.seep(c, 106, 0, 58, 5, 5); V.seep(c, 384, 48, 62, 5, 6)
        if f == 5: V.tiles(c, 0, fl - 146, ((0, 1), (0, 2), (0, 3)), 1); V.tiles(c, 337, fl - 166, ((0, 1), (0, 2), (0, 1)), 2); V.crack(c, [(60, 0), (55, 16), (61, 31), (56, 47)], 4, ((1, (70, 27)),)); V.seep(c, 57, 44, 60, 6, 5); V.seep(c, 440, 0, 88, 6, 6); V.seep(c, 356, 0, 46, 4, 7)
    else:                                                                  # 栅门外：看得见 28 到 192 这一段
        if f == 6: V.tiles(c, 28, fl - 59, ((0, 2), (0, 3), (0, 1)), 1); V.seep(c, 184, fl - 156, 78, 5, 5)
        if f == 5: V.tiles(c, 165, fl - 146, ((1, 1), (0, 2), (0, 3)), 1); V.seep(c, 60, fl - 160, 40, 5, 5)
        if f == 4: V.tiles(c, 28, fl - 97, ((0, 1), (0, 2), (0, 2)), 1); V.crack(c, [(118, fl - 170), (113, fl - 152), (119, fl - 135), (115, fl - 118)], 4); V.seep(c, 116, fl - 122, 50, 5, 5)
        if f == 3: V.crack(c, [(110, 66), (106, 80), (111, 96), (107, 112)], 4); V.seep(c, 108, 116, 60, 5, 5, .4)
        if f == 2: V.tiles(c, 172, fl - 162, ((1, 1), (0, 2), (0, 2), (1, 1)), 1); V.tiles(c, 28, fl - 52, ((0, 1), (0, 3)), 2); V.seep(c, 48, fl - 84, 44, 4, 5); V.seep(c, 126, fl - 170, 74, 5, 6)
        if f == 1: V.tiles(c, 28, fl - 87, ((0, 1), (0, 2), (0, 2)), 1); V.seep(c, 122, fl - 56, 28, 4, 5, .4)
def ground(c, f, x0, x1, fl): V.ground(c, x0, x1, fl, 2.2 if f != 5 else 2.0, f)
_c = {}
# 每一层照进轿厢的光：颜色、多亮
GLOW = {6: ("a", 1.5), 5: ("a", .9), 4: ("a", 2.7), 3: ("a", 1.7), 2: ("q", 2.6), 1: ("a", 2.2)}
def furnish(c, f, fl, X):
    """家什和灯。X(u)：这一层里离门正中 u 格远（往厅里看的右手为正）在画布哪一列。返回灯"""
    if f == 6:
        x = X(-14); q = c.X - x; h = fl - 6
        for w, l, m in ((44, 3.2, "stone"), (39, 2.2, "stone"), (35, 4, "brass"), (32, 2.6, "stone")): c.put(((np.abs(q) < w) & (c.Y > h - 74) & (c.Y < h)) | (c.disc(x, h - 74, w, w) & (c.Y < h - 73)), m, l)
        d = ((np.abs(q) < 26) & (c.Y > h - 74) & (c.Y < h)) | (c.disc(x, h - 74, 26, 26) & (c.Y < h - 73)); n = noise(c.h, c.w, 3, 40, 9); c.put(d, "warp", 6 + np.round((n + 1 - np.abs(q) / 20 + (c.Y - h + 60) / 50) * 2) / 2, 0); c.rect(x - 52, fl - 6, x + 52, fl, "stone", 3.6); c.ny[fl - 6, x - 52:x + 52] = -1
        for i, (m, l) in enumerate((("leather", 4), ("leather", 4.4), ("red", 4.6))): c.round(c.blob([(X(48) + i * 9, fl), (X(48) + i * 9, fl - 5), (X(52) + i * 9, fl - 4), (X(56) + i * 9, fl)]), m, l, 2)
        return [Light(x, h - 50, 2.4, 52, 24, "q")]
    if f == 5:
        x = X(-34); V.sconce(c, x, fl - 134, 1); y = fl - 18; a, b = X(4), X(100); a, b = min(a, b), max(a, b)
        for y, m in ((fl - 16, "red"), (fl - 66, "teal")):                # 两层铺
            wood(c, a, y, b, y + 6, 4, y, "wood", False); c.ny[y, a:b] = -1; c.shade(c.box(a, y + 6, b, y + 11), -1.2); u = a + 10
            c.round(c.blob([(u, y), (u + 1, y - 9), (u + 13, y - 10), (u + 15, y)]), "bone", 5.4, 3); q = c.blob([(u + 12, y), (u + 14, y - 13), (u + 32, y - 19), (u + 50, y - 14), (u + 66, y - 11), (u + 74, y)]) & c.box(a, 0, b, y); c.round(q, m, 3.4, 5); [c.shade(c.path([(u + v, y - 14), (u + v + 6, y)], 2) & q, -1) for v in (24, 42, 58)]; c.round(c.disc(u + 10, y - 12, 7, 6), "hide" if m == "red" else "gill", 4.6, 3); c.line([(u + 5, y - 12), (u + 8, y - 11)], "wood", 1)
        [vbar(c, v, fl - 108, fl, 4, 3.4, "leather") for v in (a, b - 4)]; return [Light(x, fl - 132, 1.9, 40, 20, "a")]
    if f == 4:
        a, b = sorted((X(18), X(76))); win(c, a, max(4, fl - 331), b, fl - 76, 3, (.27, .52, .77)); x = X(-30); pend(c, x, 0, fl - 150, r=13); return [Light(x, fl - 138, 2.9, 58, 26, "a")]
    if f == 3:
        a = min(X(-60), X(-14)); counter(c, a, fl, True); a = min(X(18), X(64)); counter(c, a, fl, False); return [Light(X(-37), fl - 66, 1.8, 42, 18, "a"), Light(X(40), fl - 150, .7, 60, 26, "a")]
    if f == 2:
        a, b = sorted((X(10), X(90))); rack(c, a, b, fl, 2); x = X(-6); V.sconce(c, x, fl - 118, 1); return [Light(X(-120), fl - 110, 2.7, 80, 34, "q"), Light(x, fl - 116, 1.7, 44, 22, "a")]
    if f == 1:
        q = c.Y < fl - 128; arch = q & ~c.disc(X(0), fl - 104, 118, 62); c.put(arch, "marble", 2.6); V.grain(c, arch, 9); c.shade(arch & c.disc(X(0), fl - 104, 121, 65), 1.6); x = X(44); a = x - 18
        c.round(c.box(a, fl - 74, a + 36, fl), "stone", 4.2, 4); c.rect(a, fl - 74, a + 36, fl - 71, "brass", 5); c.rect(a + 5, fl - 64, a + 31, fl - 46, "iron", 1.2); c.rect(a + 7, fl - 62, a + 29, fl - 48, "warp", 5.6, 0); [c.rect(a + 7, fl - 59 + i * 4, a + 29 - i * 5, fl - 58 + i * 4, "iron", 1, 0) for i in range(3)]; c.rect(a + 8, fl - 40, a + 28, fl - 37, "iron", .8); c.rect(a + 11, fl - 38, a + 20, fl - 32, "bone", 6.4); [c.rect(a + 8 + i * 7, fl - 26, a + 12 + i * 7, fl - 22, "brass", 5.4) for i in range(3)]      # 售票机
        x = X(-24); pend(c, x, fl - 162, fl - 146, "brass", 11); return [Light(x, fl - 132, 2.7, 58, 26, "a")]
def lights(f): beyond(f); return _c["L", f]
def beyond(f):
    if ("B", f) in _c: return _c["B", f]
    if f > 2: from . import worlds as WL; _c["B", f], _c["L", f] = WL.across(f); return _c["B", f]      # 3 到 6 层：新房子（worlds.py）
    up = f in UP; fl = TALL if up else BF; c = K(BW, fl + BH - BF); s_ = 1 if f in (2, 4, 5) else -1; X = lambda u: BW // 2 + s_ * round(u * .92); skin(c, f, 0, BW, 0, fl); wear(c, f, fl, "外"); L = furnish(c, f, fl, X); above(c, f, fl) if up else None; ground(c, f, 0, BW, fl)
    light(c, L + ([Light(82, fl - 262, 1.3, 70, 30, "a")] if f == 4 else [Light(90, fl - 230, 1.5, 80, 30, "q")] if f == 2 else []), .5, 1.3, .5); y = fl - BF; _c["L", f] = [Light(g.x, g.y - y, g.p, g.r, g.z, g.tint) for g in L]; im = c.image(); _c["B", f] = im.crop((0, y, BW, y + BH))
    if up: m = round(TALL - (F[f]["y"] - sum(UP[f]) / 2)) - 75; _c["U", f] = im.crop((0, m, BW, m + 170))
    return _c["B", f]
TALL = 400                                                                 # 2、4 两层是高厅：对面那堵墙从地面到小窗里看见的上半截，一张画布一次画完
def upper(f):
    if f == 4: from . import worlds as WL; return WL.high()
    beyond(f); return _c["U", f]                                 # 高厅的上半截，从井壁上那扇小窗里看见
def above(c, f, fl):
    """只有小窗里才看得见的高处"""
    if f == 4: V.band(c, 0, BW, fl - 354, 9, 3, 5); return
    o = K(BW, c.h); y0 = fl - 360; U = K(BW, 170); _machine(U); o.over(U, 0, y0); c.over(o)
def _machine(c):
    c.round(c.box(60, 0, 112, 134), "stone", 3.6, 14); rough(c, c.box(60, 0, 112, 134), .9, 14, 9, 8); [(c.shade(c.box(x, 0, x + 1, 130), -.9), c.shade(c.box(x + 1, 0, x + 2, 130), .6)) for x in (78, 97)]; c.rect(64, 48, 76, 78, "iron", 2.4); bevel(c, 64, 48, 76, 78, 1, False); [c.rect(66, y, 74, y + 2, "iron", 1) for y in (53, 60, 67)]; c.round(c.disc(88, 60, 7.4, 7.4), "brass", 4.2, 2); c.put(c.disc(88, 60, 5, 5), "bone", 5.6, .3); c.line([(88, 60), (91, 57)], "iron", 1); [c.round(c.disc(x, y, 1.6, 1.6), "iron", 4.2, 1) for x in (64, 74, 86, 98, 108) for y in (36, 112)]; drip(c, 102, 104, 22, 6, 4, "锈"); [(c.rect(56, y, 116, y + 7, "brass", 4.2), bevel(c, 56, y, 116, y + 7, 2, False)) for y in (22, 96)]
    # 收口：机身落进一圈铜箍，箍下面是一截往里收的铁罩，罩口再包一道铜边。喇叭在底下大厅里，这里只是它背后那一头
    for i in range(12): w = 24 - i; b = c.box(86 - w, 136 + i, 86 + w, 137 + i); c.put(b, "iron", 3.2 - i * .1); c.nx[b] = ((c.X - 86) / w * .8)[b]
    c.rect(56, 130, 116, 137, "brass", 4.2); bevel(c, 56, 130, 116, 137, 2, False); c.rect(71, 147, 101, 151, "brass", 4); bevel(c, 71, 147, 101, 151, 1, False); c.rect(74, 151, 98, 152, "iron", .8)
    # 两根软管：上头从天花板下来，下头拐进机身侧面的铜接口
    for i in range(2):
        y = 58 + i * 26; hose(c, [(140 + i * 18, -6), (142 + i * 18, y - 26), (136 + i * 16, y - 6), (118, y)], 2.6, "iron", 3); c.rect(112, y - 4, 119, y + 5, "brass", 4.4); bevel(c, 112, y - 4, 119, y + 5, 1, False)
UP = {4: (770, 850), 2: (1650, 1740)}                                      # 小窗在井壁上的上下沿（世界坐标）
STONE = {6: ("grit", 3.6), 5: ("leather", 4), 4: ("lime", 4.6), 3: ("slate", 3.2), 2: ("stone", 4.4), 1: ("brass", 3.4)}
def strip():
    """整口井朝着栅门的这一面，宽 GW。各层开口、小窗是洞"""
    if "S" in _c: return _c["S"]
    c = K(GW, BOTTOM - YTOP); y_ = lambda y: y - YTOP; bricks(c, 0, 0, GW, c.h, "cloth", 3.4, 22, 10, 5, seam=.15); L = []; n = noise(c.h, GW, 4, 3, 6); big = noise(c.h, GW, 60, 70, 21); c.l += np.round(big * 2) / 2 * .5; holes = []
    for f in range(1, 7):
        s = y_(F[f]["y"]); t = s - OPEN; m, l = STONE[f]; holes.append((t, s))
        c.rect(0, t - 12, GW, t, m, l); bevel(c, 0, t - 12, GW, t, 2, False); rough(c, c.box(0, t - 10, GW, t - 2), .8, 18, 4, f); c.shade(c.box(0, t - 14, GW, t - 12), -1)                         # 过梁：各层料子不同
        if f in (3, 1): hbar(c, 0, GW, t - 6, 2, 4.6)
        if f == 2: [c.shade(c.box(x, t - 12, x + 1, t), -1.3) for x in (31, 77, 128)]
        c.rect(0, s, GW, s + 2, "brass", 5); c.ny[s, :] = -1; c.rect(0, s + 2, GW, s + 11, "stone", 3); rough(c, c.box(0, s + 2, GW, s + 11), .9, 12, 4, 7 + f); c.shade(c.box(0, s + 2, GW, s + 3), .8)
        c.rect(0, s + 11, GW, s + 20, "iron", 2.6); bevel(c, 0, s + 11, GW, s + 20, 2, False); [c.round(c.disc(x, s + 15.5, 2, 2), "iron", 3.8, 1) for x in (41 + f * 3, 101, 150)]; c.shade(c.box(0, s + 20, GW, s + 26), -1); c.shade(c.box(0, s + 20, GW, s + 23), -.8)
        drip(c, 47 + f * 4, s + 18, 26 + f * 3, 5, f, "锈"); drip(c, 70 - f * 3, s + 24, 60 + f * 8, 8, f + 4, "水"); b = np.zeros((c.h, GW), bool); [b.__setitem__((slice(s + 32 + p[1] * 3, s + 32 + p[3] * 3), slice(92 + p[0] * 3, 92 + p[2] * 3)), True) for p in GLYPH[f]]; b &= n > -1.75; c.m[b] = M["bone"]; c.l[b] += 2.5
        L.append(Light(GW / 2, t - 8, .8 * GLOW[f][1] / 2, 26, 12, GLOW[f][0], None, 1, 60)); L.append(Light(GW / 2, s + 8, .8 * GLOW[f][1] / 2, 26, 12, GLOW[f][0], None, 1, 60))
    for f, (a, b) in UP.items():
        a, b = y_(a), y_(b); c.rect(34, a - 6, GW, b + 6, "stone", 3.6); bevel(c, 34, a - 6, GW + 4, b + 6, 4, False); c.rect(34, b + 2, GW, b + 7, "stone", 4.8); c.ny[b + 2, 34:] = -1; L.append(Light(100, (a + b) / 2, .9, 40, 14, GLOW[f][0], None, 1, 40)); drip(c, 66 + f * 5, b + 7, 40, 7, f, "水"); holes.append((a, b))
    for y in (460, 1190, 1525, 2110): c.rect(34, y_(y), GW, y_(y) + 5, "iron", 2.8); hbar(c, 34, GW, y_(y), 5, 2.8, "iron"); drip(c, 70 + y % 40, y_(y) + 5, 26, 7, y, "锈")
    light(c, L, .42, 1.3, .55); o = c
    for i, (a, b) in enumerate(holes): o.m[a:b, (40 if i > 5 else 0):] = 0
    k = K(GW, c.h)                                                         # 小窗上的铁栅、门洞两边的门套
    for f, (a, b) in UP.items(): [vbar(k, x, y_(a), y_(b), 2, 2.6, "iron") for x in range(54, GW, 22)]; hbar(k, 40, GW, y_((a + b) // 2), 2, 2.6, "iron")
    for f in range(1, 7): m, l = STONE[f]; s = y_(F[f]["y"]); [(k.rect(x, s - OPEN, x + 5, s, m, l - .4), bevel(k, x, s - OPEN, x + 5, s, 1, False)) for x in (0, GW - 5)]
    light(k, L, .5, 1.2, .5); o.over(k); _c["S"] = o.image(); return _c["S"]
def pipe():
    """接收管：井壁左边一条，从塔顶下来，到 1560 用一只铸铁弯头钻进墙里"""
    if "P" in _c: return _c["P"]
    h = PIPE[1] - YTOP; a = K(34, h + 46); u = np.abs(a.X - 17) / 15; a.put((u < 1) & (a.Y < h), "warp", 3.4 - np.round(u * 3) / 3 * 1.6, 0); r = rng(3); [a.shade(a.box(x, y, x + 2, y + n), .8) for x in (9, 14, 21, 24) for y, n in zip(np.cumsum(r.integers(120, 330, 9)), r.integers(60, 170, 9))]
    c = K(34, h + 46); vbar(c, 0, 0, h, 3, 3.4, "iron"); vbar(c, 31, 0, h, 3, 3.6, "brass")
    for y in range(30, h, 125): c.rect(0, y, 34, y + 8, "iron", 3.2); bevel(c, 0, y, 34, y + 8, 2, False); hbar(c, 0, 34, y + 3, 2, 4.6)
    c.round(c.blob([(0, h - 6, 1), (34, h - 6, 1), (34, h + 26), (24, h + 42), (8, h + 42), (0, h + 26)]), "iron", 3.2, 9); c.rect(0, h - 8, 34, h - 1, "brass", 4.2); bevel(c, 0, h - 8, 34, h - 1, 2, False); [c.round(c.disc(x, h + 4, 1.6, 1.6), "iron", 4.6, 1) for x in (6, 17, 28)]
    light(c, [Light(17, y, .7, 60, 24, "q") for y in range(60, h, 120)], .35, 1.1, .4); g = np.array(c.image()); e = g[..., 3] == 0; e[:, [i for i in range(34) if not 6 <= i < 9]] = False; e[h:] = False; g[e] = (190, 236, 220, 60); _c["P"] = (a.image(), Image.fromarray(g)); return _c["P"]
# ---- 厅里 ----
CALL = 350                                                                 # 呼叫钮在屏幕哪一列
def surround(c, f):
    """电梯门四周。门是同一扇，门套各长各的"""
    a, b, t = G0 - 14, G1 + 14, GT - 14; m, l = STONE[f]
    if f == 5:
        for x0, x1 in ((a, G0), (G1, b)): wood(c, x0, t, x1, FL, 4, x0); bevel(c, x0, t, x1, FL, 3, False, .8); wood(c, x0 - 2, FL - 12, x1 + 2, FL, 3.8, x0 + 1); bevel(c, x0 - 2, FL - 12, x1 + 2, FL, 1, False)
        wood(c, a - 4, t - 4, b + 4, GT, 4.2, 8, up=False); bevel(c, a - 4, t - 4, b + 4, GT, 3, False, .8)
    else:
        for x0, x1 in ((a, G0), (G1, b)):
            V.jamb(c, x0, t, x1, FL, l + .3, x0 + f); V.jamb(c, x0 - 2, FL - 14, x1 + 2, FL, l, x0 + f + 1, 2)
            if f == 2: hbar(c, x0, x1, FL - 90, 3, 4.8); c.shade(c.box(x0, FL - 87, x1, FL - 86), -.8)      # 和墙上那道腰线同一高，两头正好收在门套边上
        V.jamb(c, a - 5, t - 5, b + 5, GT, l + .5, f); c.shade(c.box(a, GT - 16, b, GT - 15), -.6)
    c.rect(G0 - 2, GT - 2, G1 + 2, GT, "brass", 4.6); [c.rect(x, GT, x + 2, FL - 1, "brass", 4) for x in (G0 - 2, G1)]; c.shade(c.box(a - 3, GT, a, FL), -.8); A.dial_face(c, 240, t - 5, 16)
    # 楼层号、呼叫钮
    x = CALL - 9; c.shade(c.box(x + 1, 95, x + 21, 124), -1); c.rect(x, 94, x + 20, 122, "iron", 1.4); bevel(c, x, 94, x + 20, 122, 1, False); [c.rect(x + 4 + p[0], 98 + p[1], x + 4 + p[2], 98 + p[3], "bone", 6.4, .2) for p in GLYPH[f]]
    x = CALL - 5; c.rect(x, 164, x + 11, 186, "brass", 4.4); bevel(c, x, 164, x + 11, 186, 1, False); [c.put(c.disc(x + 5.5, y, 3.6, 3.6), "iron", 1.4, .3) for y in (170, 180)]; [c.put(c.disc(x + 5.5, y, 2.2, 2.2), "bone", 5, .4) for y in (170, 180)]
def lobby(f):
    """厅里那一屏（2、4、5 三层）。门洞是洞"""
    if ("H", f) in _c: return _c["H", f]
    if f == 5: c = K(); skin(c, f, 0, 480, 0, FL); g = K(); ground(g, f, 0, 480, FL)
    else: c, g = (V.sub(q, V.HALL[f], V.HALL[f] + 480) for q in V.whole(f))
    wear(c, f, FL, "厅"); L = []
    if f == 2:
        rack(c, 14, 104, FL, 2); V.sconce(c, 122, FL - 122, 1); column(c, 432, 0, FL, 24, 3.2, cap=False, band=(FL - 88,)); L = [Light(500, FL - 120, 2.6, 90, 40, "q"), Light(122, FL - 120, 1.9, 48, 22, "a"), Light(240, 60, .8, 60, 20, "a", None, 1, 40)]
    if f == 4: win(c, 18, 6, 84, FL - 76, 3, (.25, .62)); win(c, 398, 6, 464, FL - 76, 3, (.25, .62)); pend(c, 120, 0, 62, r=13); pend(c, 372, 0, 30, r=11); L = [Light(120, 74, 2.8, 58, 26, "a"), Light(372, 42, 1.6, 50, 24, "a")]
    if f == 5:
        V.sconce(c, 122, 92, 1); V.sconce(c, 392, 92, -1); a, b = 8, 98
        X = lambda u: 240 + u; furnish_bunk(c, a, b, FL); L = [Light(122, 94, 1.9, 44, 20, "a"), Light(392, 94, 2.2, 50, 22, "a")]
    surround(c, f); A_ = L if f == 5 else V.lamps(f, V.HALL[f]); light(c, A_, *V.FACE[f]); light(g, A_, *V.FLOOR[f]); c.over(g); c.m[c.box(G0, GT, G1, 230)] = 0; k = K(); sill(k); light(k, L, .5, 1.2, .5); c.over(k); _c["HL", f] = L; _c["H", f] = c; return c
def furnish_bunk(c, a, b, fl):
    for y, m in ((fl - 16, "red"), (fl - 66, "teal")):
        wood(c, a, y, b, y + 6, 4, y, "wood", False); c.ny[y, a:b] = -1; c.shade(c.box(a, y + 6, b, y + 11), -1.2); u = a + 8
        c.round(c.blob([(u, y), (u + 1, y - 9), (u + 13, y - 10), (u + 15, y)]), "bone", 5.4, 3); q = c.blob([(u + 12, y), (u + 14, y - 13), (u + 32, y - 19), (u + 50, y - 14), (u + 66, y - 11), (u + 74, y)]) & c.box(a, 0, b, y); c.round(q, m, 3.4, 5); [c.shade(c.path([(u + v, y - 14), (u + v + 6, y)], 2) & q, -1) for v in (24, 42, 58)]; c.round(c.disc(u + 10, y - 12, 7, 6), "hide" if m == "red" else "gill", 4.6, 3); c.line([(u + 5, y - 12), (u + 8, y - 11)], "wood", 1)
    [vbar(c, v, fl - 108, fl, 4, 3.4, "leather") for v in (a, b - 4)]
def sill(c): c.rect(G0, 230, G1, FL, "brass", 3.2); bevel(c, G0, 230, G1, FL, 2, False); rough(c, c.box(G0, 232, G1, FL - 1), .8, 14, 3, 14)
if __name__ == "__main__":
    o = Image.new("RGB", (6 * 170, 200 + 3 * 0), (5, 7, 6)); S = strip(); o = Image.new("RGB", (1000, 760), (5, 7, 6))
    for i, f in enumerate((6, 5, 4, 3, 2, 1)):
        b = beyond(f); y = BF - OPEN - 20; q = Image.new("RGBA", (GW, 230), (4, 7, 6, 255)); q.paste(b.crop((BX, BF - OPEN, BX + GW, BF)), (0, 24)); s = S.crop((0, F[f]["y"] - YTOP - OPEN - 24, GW, F[f]["y"] - YTOP + 52)); q.alpha_composite(s); o.paste(q, (i * 166, 0))
    for i, f in enumerate((2, 4, 5)): q = Image.new("RGBA", (480, 270), (4, 7, 6, 255)); q.alpha_composite(lobby(f).image()); o.paste(q.convert("RGB"), ((i % 2) * 490, 240 + i // 2 * 275)) if i < 2 else o.paste(q.convert("RGB"), (0, 515))
    for i, f in enumerate((4, 2)): u = upper(f); o.paste(u.convert("RGB"), (500 + i * 230, 520))
    o.save("/private/tmp/claude-501/s/185641076374/scratchpad/f.png"); o.resize((2000, 1520), 0).save("/private/tmp/claude-501/s/185641076374/scratchpad/f2.png")
