"""第二版 · 乙：切开看整栋楼。井只比轿厢宽几格，两边是各层的房间。
python -B -m oscar_terminal.cab_b"""
from .stuff import *
from . import lift as A, folk2, hero as HE
from .parts import tiles, slabs, mould, lamp, column
from .things import bag, heap
from .sky import far_layers
from .shot2 import board, bench
from .cab_a import dup, OUT, _f
PITCH, SLAB = 128, 16; S0, S1, CUT = 160, 320, 9                           # 层距、楼板厚、井的左右、井墙切面厚
TOPF = 6; H_ = PITCH * 6; FC = 188                                         # 画布从 6 层顶到 1 层；轿厢地板在屏幕第几行
RATE = {"天": .05, "城": .15, "井壁": .94, "管": .97, "各层": 1.0}
DOOR = {6: 0, 5: 1, 4: 0, 3: 1, 2: 0, 1: 1}                                # 门开在左 0 还是右 1，和总布局一致
def fy(f): return (TOPF - f + 1) * PITCH - SLAB                            # 这一层地面在画布哪一行
_c = {}
def put(c, who, x, y, L, fl=False, dim=0, **o):
    p, f = folk2.person(who, fl, **o); X, Y = x - 60, y - f; c.shade(c.disc(x, y + 1, 20, 1.8), -1.2); p.cx += X; p.cy += Y; light(p, L, .45, 1.35, .5, .4); p.cx -= X; p.cy -= Y; p.l[p.m > 0] -= dim; c.over(p, X, Y)
def pend(c, x, y0, y): c.rect(x, y0, x + 1, y, "iron", 3); c.round(c.area([(x - 3, y), (x + 4, y), (x + 10, y + 7), (x - 9, y + 7)]), "stone", 4.4, 3); c.rect(x - 10, y + 7, x + 11, y + 9, "brass", 5.6); c.put(c.disc(x + .5, y + 9.5, 5, 3.6) & (c.Y > y + 9), "lamp", 10.4, 0)
def sill(c, x0, x1, y):                                                    # 地面：受光的一条亮沿，下头是切开的楼板
    c.rect(x0, y, x1, y + 2, "stone", 5); c.ny[y, x0:x1] = -1; c.rect(x0, y + 2, x1, y + 3, "brass", 4.4)
def win(c, x0, y0, x1, y1):
    c.rect(x0 - 4, y0 - 4, x1 + 4, y1 + 4, "stone", 3.6); bevel(c, x0 - 4, y0 - 4, x1 + 4, y1 + 4, 3, False); c.m[c.box(x0, y0, x1, y1)] = 0; m = (x0 + x1) // 2
    for x in (m - 1,): vbar(c, x, y0, y1, 3, 2.6)
    [hbar(c, x0, x1, y, 2, 2.8) for y in (y0 + (y1 - y0) // 3,)]; c.rect(x0 - 7, y1 + 3, x1 + 7, y1 + 7, "stone", 4.8); c.ny[y1 + 3, x0 - 7:x1 + 7] = -1
def room(c, f, side):
    """一层的一边。每边 151 格宽，各有各的墙、灯、家什"""
    b = fy(f); a = b - PITCH + SLAB; x0, x1 = (0, S0 - CUT) if side == 0 else (S1 + CUT, 480); X = lambda u: x0 + u; L = []; P = []
    c.cx[a:b] = np.floor(c.X[a:b] / 8) * 8 + 4; c.cy[a:b] = np.floor(c.Y[a:b] / 8) * 8 + 4
    if f == 4:
        tiles(c, x0, a, x1, b - 30, 4.2, 15, 10, 23 + side, fall=(-.4, .1)); c.rect(x0, b - 38, x1, b - 31, "stone", 3.8); c.ny[b - 38, x0:x1] = -.9; slabs(c, x0, b - 30, x1, b, 2.7, 44, 24, 5 + side); mould(c, x0, x1, b - 32, [(2, 4, 0), (3, 3, 0)], "stone", 3)
        if side == 0: win(c, X(8), a + 14, X(54), b - 46); pend(c, X(96), a, a + 14); L = [Light(X(96), a + 26, 2.5, 48, 24, "a")]; P = [("moth", X(127), 1, {}), ("snail", X(74), 0, {})]; bag(c, X(24), b - 9, 26, 17, 0, "leather", 4.6, 5); bag(c, X(26), b - 23, 20, 12, 0, "red", 4.4, 9)
        else:
            win(c, X(90), a + 14, X(136), b - 46); pend(c, X(48), a, a + 12); L = [Light(X(48), a + 24, 2.2, 46, 24, "a")]; P = [("trio", X(28), 1, {}), ("yak", X(82), 1, {})]
            for i in range(2): u = X(108 + i * 26); wood(c, u, b - 34, u + 22, b - 20, 3.6, i, "wood", False); bevel(c, u, b - 34, u + 22, b - 20, 1, False); c.rect(u - 1, b - 15, u + 23, b - 11, "wood", 4.6); c.ny[b - 15, u - 1:u + 23] = -1; vbar(c, u + 1, b - 11, b, 3, 2.8, "iron"); vbar(c, u + 18, b - 11, b, 3, 2.8, "iron")
    if f == 3:
        slabs(c, x0, a, x1, b, 3.0, 50, 28, 12 + side); hbar(c, x0, x1, b - 72, 2, 3.8); mould(c, x0, x1, a, [(4, 3.6, 2), (3, 2.8, 0)], "stone", 4)
        if side == 0:                                                      # 柜台：两个窗口，只亮一个
            for i, on in ((0, 0), (1, 1)):
                u = X(16 + i * 66); c.rect(u - 4, b - 88, u + 50, b - 34, "brass", 3.6); bevel(c, u - 4, b - 88, u + 50, b - 34, 2, False); c.rect(u, b - 84, u + 46, b - 34, "lamp" if on else "wood", 5.4 if on else 1.2, 0 if on else .3)
                if on:
                    for k in range(5): wood(c, u + 3, b - 82 + k * 9, u + 44, b - 81 + k * 9, 4, k, "wood", False, 0); [c.rect(u + 4 + j * 5, b - 80 + k * 9 + (j * 7 + k) % 3, u + 8 + j * 5, b - 73 + k * 9, ("bone", "red", "leather", "bone", "hide")[(j * 3 + k * 2) % 5], 4.2 - (j + k) % 3 * .6, 0) for j in range(8)]
                else: wood(c, u, b - 84, u + 46, b - 34, 2.4, 9, "wood"); [c.shade(c.box(u, b - 84 + k * 6, u + 46, b - 83 + k * 6), -1) for k in range(1, 9)]
            P = [("stilt", X(24), 0, {})]; L = [Light(X(105), b - 56, 2.0, 44, 20, "a")]; _c["clerk"] = (X(105), b - 34)
        else: pend(c, X(66), a, a + 14); L = [Light(X(66), a + 26, 2.3, 46, 24, "a")]; P = [("kettle", X(46), 1, {}), ("cactus", X(106), 1, {})]; win(c, X(122), a + 24, X(146), b - 46)
    if f == 5:
        tiles(c, x0, a, x1, b - 62, 3.4, 15, 10, 40 + side); [panel(c, X(i * 50), b - 60, X(i * 50 + 50), b - 6, 3.2, 70 + i + side * 3, "leather", False) for i in range(3)]; wood(c, x0, b - 64, x1, b - 59, 4, 3, up=False); c.ny[b - 64, x0:x1] = -.9; wood(c, x0, b - 6, x1, b, 2.8, 4, up=False)
        u = X(108 if side == 0 else 44); lamp(c, u, a + 34, 4, True, 0); c.rect(u - 5, a + 28, u + 6, a + 30, "brass", 4.6); L = [Light(u, a + 36, 1.7, 40, 20, "a")]
        if side == 0:                                                      # 两层铺，睡着人
            for y in (b - 16, b - 62): wood(c, X(6), y, X(92), y + 6, 4, y, "wood", False); c.ny[y, X(6):X(92)] = -1; c.shade(c.box(X(6), y + 6, X(92), y + 10), -1.2)
            [vbar(c, X(v), b - 100, b, 3, 3) for v in (6, 90)]
            for y, m in ((b - 16, "red"), (b - 62, "warp")):
                c.round(c.blob([(X(14), y), (X(15), y - 8), (X(26), y - 9), (X(28), y)]), "bone", 5.4, 3); q = c.blob([(X(26), y), (X(28), y - 12), (X(44), y - 17), (X(62), y - 13), (X(80), y - 10), (X(87), y)]); c.round(q, m, 3.6, 5); [c.shade(c.path([(X(v), y - 13), (X(v + 6), y)], 2) & q, -1) for v in (38, 56, 72)]
                c.round(c.disc(X(24), y - 11, 7, 6), "hide" if m == "red" else "gill", 4.6, 3); c.line([(X(19), y - 11), (X(22), y - 10)], "wood", 1)
            P = [("hermit", X(122), 0, {})]
        else: P = [("bat", X(110), 0, dict(hang=True)), ("yak", X(32), 0, {})]; bag(c, X(78), b - 9, 30, 17, 0, "leather", 4.4, 2); bag(c, X(80), b - 24, 24, 13, 0, "stone", 4.4, 6)
    if f == 2:
        tiles(c, x0, a, x1, b - 28, 4.2, 15, 10, 60 + side); slabs(c, x0, b - 28, x1, b, 3, 44, 22, 8); mould(c, x0, x1, b - 30, [(2, 4, 0), (3, 3, 0)], "stone", 3)
        if side == 0: c.round(c.box(X(6), a, X(104), a + 12), "stone", 3.6, 4); c.rect(X(0), a + 12, X(110), a + 17, "brass", 4.4); c.rect(X(8), a + 17, X(102), a + 19, "warp", 11, 0); heap(c, X(2), X(112), b, b - 44, 4); L = [Light(X(55), a + 24, 2.2, 50, 26, "q")]; P = [("pangolin", X(128), 1, {})]
        else:
            for r_ in range(3):
                y = b - 14 - r_ * 30
                for i in range(4): bag(c, X(24 + i * 34), y - 9, 24 + (i * 5 + r_ * 3) % 7, 16 + (i + r_) % 3 * 2, 0, ("leather", "red", "hide", "stone", "leather")[(i * 2 + r_) % 5], 3.6 - (i * 7 + r_ * 3) % 4 * .3, i + r_ * 5)
                wood(c, X(4), y, X(146), y + 4, 4.2, r_, "wood", False); c.ny[y, X(4):X(146)] = -1; c.shade(c.box(X(4), y + 4, X(146), y + 8), -1.2)
            [vbar(c, X(v), b - 98, b, 4, 3, "wood") for v in (3, 74, 144)]; lamp(c, X(75), a + 10, 4, True, 0); L = [Light(X(75), a + 14, 1.8, 50, 24, "a")]
    if f in (1, 6): tiles(c, x0, a, x1, b, 3.6, 15, 10, f + side); L = [Light(X(75), a + 30, 1.6, 50, 24, "a")]
    sill(c, x0, x1, b); drip(c, X(12 + f * 17), a + 2, 26 + f * 4, 5, f + side, "水"); return L, P, b
def house():
    """六层的房间、楼板、井墙切面，画成一整条。井和窗是洞"""
    c = K(480, H_); jobs = [(room(c, f, s), f) for f in range(1, 7) for s in (0, 1)]
    for y0, y1 in ((0, H_),):
        for f in range(1, 7):
            for s in (0, 1):
                (L, P, b) = jobs[(f - 1) * 2 + s][0]; x0, x1 = (0, S0) if s == 0 else (S1, 480); a = b - PITCH + SLAB; k = dup(c); light(k, [Light(q.x, q.y, q.p * .72, q.r, q.z, q.tint) for q in L], .5, 1.3, .5); r = c.box(x0, a, x1, b + 3)
                for n in ("l", "q", "a"): getattr(c, n)[r] = getattr(k, n)[r]
    for f in range(1, 7):                                                  # 楼板切面：上面石板、中间碎砖和灰浆、底下一根铁梁
        y = fy(f)
        for x0, x1 in ((0, S0), (S1, 480)):
            c.m[y + 3:y + SLAB, x0:x1] = 0; r = rng(f, x0); c.rect(x0, y + 3, x1, y + 11, "cloth", 1.7); x = x0
            n = noise(c.h, c.w, 7, 3, f + x0); m = noise(c.h, c.w, 26, 9, f + 3); b = c.box(x0, y + 3, x1, y + 11); c.l[b] += (np.round(n * 2) / 2 * .8 + m * .7)[b]; c.shade(c.box(x0, y + 3, x1, y + 4), -.8)
            while x < x1:                                                  # 灰浆里零散几块大石子，大小、高低、间隔都不一样
                w = int(r.integers(4, 12)); h = r.uniform(1.6, 3.4); v = y + 7 + r.uniform(-1, 1.4); c.round(c.blob([(x, v), (x + w * .3, v - h), (x + w * .8, v - h * .8), (x + w, v + .5), (x + w * .6, v + h * .8)]) & b, "cloth", 2.3 + r.random() * .7, 2, .5, False); x += w + int(r.integers(6, 34))
            c.rect(x0, y + 11, x1, y + SLAB, "iron", 2.2); c.shade(c.box(x0, y + 11, x1, y + 12), .9); c.shade(c.box(x0, y + 14, x1, y + SLAB), -.8); [c.round(c.disc(q, y + 13.4, 1.6, 1.6), "iron", 3.4, 1) for q in range(x0 + 17, x1, 46)]
    for s, (x0, x1) in enumerate(((S0 - CUT, S0), (S1, S1 + CUT))):        # 井墙：一块块砖的断面，朝井那边贴一条铁
        c.m[:, x0:x1] = 0; bricks(c, x0, 0, x1, H_, "cloth", 2.7, 9, 8, 3 + s, seam=-2); e = S0 - 2 if s == 0 else S1; c.rect(e, 0, e + 2, H_, "iron", 2.6)
        for f in range(1, 7):
            b = fy(f)
            if DOOR[f] == s:                                               # 门洞：过梁、关着的折门侧面、门槛、呼叫钮
                c.m[c.box(x0, b - 84, x1, b)] = 0; c.rect(x0 - 3, b - 90, x1 + (3 if s else 0), b - 84, "brass", 4.2); bevel(c, x0 - 3, b - 90, x1 + (3 if s else 0), b - 84, 1, False); g = S0 - 5 if s == 0 else S1 + 1; vbar(c, g, b - 84, b, 4, 4.6); [c.rect(g - 1, y, g + 5, y + 2, "brass", 5.4) for y in (b - 70, b - 49, b - 28, b - 8)]
                u = x0 - 12 if s == 0 else x1 + 5; c.rect(u, b - 50, u + 7, b - 38, "brass", 4.4); bevel(c, u, b - 50, u + 7, b - 38, 1, False); c.rect(u + 2, b - 47, u + 5, b - 44, "lamp", 7, 0); c.rect(u + 2, b - 43, u + 5, b - 40, "iron", 1); sill(c, x0, x1, b); u = x0 - 24 if s == 0 else x1 + 4
                c.rect(u, b - 109, u + 19, b - 91, "iron", 1.4); bevel(c, u, b - 109, u + 19, b - 91, 1, False); from .tower import GLYPH; [c.rect(u + 5 + int(p[0] * .7), b - 107 + int(p[1] * .7), u + 5 + round(p[2] * .7), b - 107 + round(p[3] * .7), "bone", 6, .2) for p in GLYPH[f]]
    for (L, P, b), f in jobs:
        for who, x, fl, o in P: put(c, who, x, b if who != "bat" else b - 14, L, bool(fl), .9, **o)
    x, y = _c["clerk"]; q = K(480, H_); put(q, "angler", x, y + 22, [Light(x + 8, y - 60, 1.6, 40, 20, "a")]); q.m[y:] = 0; c.over(q); b = c.box(x - 23, y, x + 23, y + 4); u = x - 27; c.rect(u, y, u + 54, y + 5, "stone", 5); c.ny[y, u:u + 54] = -1; [vbar(c, x - 19 + i * 9, y - 50, y - 12, 1, 4) for i in range(5)]; return c.image()
def shaft():
    """井后墙。砖、水渍、每层刷着数字，两盏检修灯"""
    W_ = S1 - S0; c = K(W_, H_ + 80); bricks(c, 0, 0, W_, c.h, "cloth", 2.8, 20, 9, 7); from .tower import GLYPH
    n = noise(c.h, W_, 4, 3, 6)
    for f in range(1, 7):
        y = fy(f) - 92; b = np.zeros((c.h, W_), bool); [b.__setitem__((slice(y + p[1] * 2, y + p[3] * 2), slice(66 + p[0] * 2, 66 + p[2] * 2)), True) for p in GLYPH[f]]; b &= n > -.35; c.m[b] = M["bone"]; c.l[b] += .9; v = fy(f) + 2; c.rect(0, v, W_, v + 9, "iron", 2.6); bevel(c, 0, v, W_, v + 9, 2, False); [drip(c, x, v + 8, 26, 6, x + f, "锈") for x in (58 + f * 9, 146)]; drip(c, 100 + f * 5, v + 10, 70, 7, f, "水"); drip(c, 4, v - 60, 60, 4, f, "油"); drip(c, W_ - 4, v - 80, 70, 4, f, "油")
    L = []
    for f in range(1, 7): y = fy(f) - 34; c.rect(142, y - 6, 149, y + 7, "iron", 2.6); c.put(c.disc(145.5, y + .5, 2.6, 4.6), "lamp", 7, 0); c.rect(143, y - 1, 145, y + 2, "lamp", 9, 0); c.rect(142, y + 1, 149, y + 2, "iron", 2.4, 0); L.append(Light(145, y, .9, 24, 14, "a"))
    light(c, L, .4, 1.3, .5); return c.image()
def pipes():
    from .cab_a import pipe; a, b = pipe(); o = [Image.new("RGBA", (34, H_)) for _ in "ab"]
    for q, p in zip(o, (a, b)): [q.paste(p, (0, y)) for y in range(0, H_, 500)]
    return o
C0, C1 = 167, 313; I0, I1 = 172, 308; CT = FC - 94                          # 轿厢外沿、内沿、天花板
DOME = Light(240, CT + 16, 3.0, 44, 24, "a"); PO = Light(258, FC - 40, 2.0, 34, 24, "a")
def cab():
    c = K(); wood(c, I0, CT, I1, FC, 3.3, 5); tin(c, I0, CT, I1, CT + 13, 17, 3.7, 6); wood(c, I0, CT + 13, I1, CT + 17, 3.6, 5, up=False); bevel(c, I0, CT + 13, I1, CT + 17, 1, False); c.shade(c.box(I0, CT + 17, I1, CT + 19), -1.1)
    for i, (a, b) in enumerate(((I0, 214), (214, 266), (266, I1))): panel(c, a, CT + 19, b, FC - 40, 3.4, 20 + i)
    for i, (a, b) in enumerate(((I0, 206), (206, 240), (240, 274), (274, I1))): panel(c, a, FC - 32, b, FC - 6, 3.2, 30 + i, burr=False)
    wood(c, I0, FC - 40, I1, FC - 32, 3.6, 8, up=False); bevel(c, I0, FC - 40, I1, FC - 32, 1, False); c.shade(c.box(I0 + 3, FC - 35, I1 - 3, FC - 32), -1.1); hbar(c, I0 + 3, I1 - 3, FC - 39, 4, 4.4); [(c.rect(x, FC - 40, x + 4, FC - 33, "brass", 4), bevel(c, x, FC - 40, x + 4, FC - 33, 1, False)) for x in (180, 238, 296)]
    mirror(c, 224, CT + 27, 256, CT + 47, None); A.dial_face(c, 194, CT + 34, 11); A.needle(c, 194, CT + 34, 11, 3.5)
    x, y = 283, CT + 25; c.rect(x, y, x + 15, y + 30, "brass", 4); bevel(c, x, y, x + 15, y + 30, 1, False)
    for i in range(6): c.rect(x + 3 + i % 2 * 5, y + 4 + i // 2 * 8, x + 7 + i % 2 * 5, y + 9 + i // 2 * 8, "lamp" if i == 2 else "iron" if i == 0 else "bone", 7 if i == 2 else 1.4 if i == 0 else 5.4, 0 if i == 2 else .4)
    wood(c, I0, FC - 6, I1, FC, 2.7, 4, up=False)
    c.rect(231, CT + 13, 250, CT + 16, "brass", 5); c.put(c.disc(240.5, CT + 16, 8, 6) & (c.Y > CT + 16), "lamp", 10.6, 0); c.shade(c.disc(240.5, CT + 16, 8, 6) & ~c.disc(240, CT + 16, 6, 4.4) & (c.Y > CT + 16), -1.6)
    f = c.box(I0, FC, I1, FC + 5); wood(c, I0, FC, I1, FC + 5, 4.8, 9, "wood", False); c.ny[FC, I0:I1] = -1; c.l[f] += (np.round(np.clip(1 - np.abs(c.X - 240) / 60, 0, 1) * 2) / 2)[f]; [c.shade(c.box(q, FC, q + 1, FC + 5), -1.4) for q in (208, 251, 282)]
    # 外壳：左右两根立柱、底梁、顶梁，刷绿漆的槽钢
    for a, b in ((C0, I0), (I1, C1)): c.rect(a, CT - 8, b, FC + 12, "stone", 3.4); bevel(c, a, CT - 8, b, FC + 12, 1, False); rough(c, c.box(a, CT, b, FC), .8, 3, 18, a)
    c.rect(C0, FC + 5, C1, FC + 14, "stone", 3); bevel(c, C0, FC + 5, C1, FC + 14, 2, False); rough(c, c.box(C0, FC + 7, C1, FC + 12), .8, 18, 3, 4); hbar(c, C0, C1, FC + 5, 2, 4.6); c.rect(C0, CT - 9, C1, CT, "stone", 3.2); bevel(c, C0, CT - 9, C1, CT, 2, False); rough(c, c.box(C0, CT - 7, C1, CT - 2), .8, 18, 3, 5); [c.round(c.disc(x, y, 1.7, 1.7), "stone", 4.6, 1) for y in (CT - 4.6, FC + 9.4) for x in (176, 211, 268, 304)]; hbar(c, C0, C1, CT - 1, 2, 4)
    # 轿顶：检修口、槽钢横担、绳头板、四根钢丝绳；轿底：两根托梁、安全钳、垂下去的软电缆
    c.rect(184, CT - 13, 206, CT - 9, "iron", 3); bevel(c, 184, CT - 13, 206, CT - 9, 1, False); hbar(c, 191, 199, CT - 15, 2, 4)
    for a, b in ((218, 222), (258, 262)): c.rect(a, CT - 24, b, CT - 9, "iron", 3.2); bevel(c, a, CT - 24, b, CT - 9, 1, False)
    c.rect(212, CT - 30, 268, CT - 22, "iron", 3.4); bevel(c, 212, CT - 30, 268, CT - 22, 2, False); rough(c, c.box(214, CT - 28, 266, CT - 24), .8, 9, 3, 7); [c.round(c.disc(x, CT - 26, 1.6, 1.6), "iron", 5, 1) for x in (218, 262)]
    for x in (231, 236, 243, 248): c.round(c.box(x - 1, CT - 37, x + 3, CT - 30), "brass", 4, 1); vbar(c, x, 0, CT - 37, 2, 3.4 + (x % 2) * .4, "iron")
    for x in (C0 - 4, C1): c.round(c.box(x, CT - 6, x + 4, CT + 4), "iron", 3.6, 1); c.round(c.box(x, FC + 3, x + 4, FC + 13), "iron", 3.6, 1); c.rect(x, CT - 9, x + 4, CT - 6, "brass", 4.6)      # 油杯和导靴，夹着导轨
    for a, b in ((190, 200), (280, 290)): c.rect(a, FC + 14, b, FC + 20, "iron", 2.8); bevel(c, a, FC + 14, b, FC + 20, 1, False)
    c.rect(186, FC + 20, 294, FC + 24, "iron", 2.6); bevel(c, 186, FC + 20, 294, FC + 24, 1, False); c.round(c.box(228, FC + 14, 252, FC + 30), "iron", 3, 3); c.round(c.box(233, FC + 30, 247, FC + 34), "rust", 2.6, 2); c.line(curve([(272, FC + 24), (273, FC + 40), (277, 250), (276, 275)], False), "leather", 2.4, 2); return c
def weight(): c = K(38, 74); [c.rect(a, 0, a + 3, 74, "iron", 3) for a in (0, 35)]; y = 8; [(c.rect(3, y + sum(H[:i]), 35, y + sum(H[:i + 1]), "iron", 2.8 + (i % 2) * .5), bevel(c, 3, y + sum(H[:i]), 35, y + sum(H[:i + 1]), 1, False)) for H in ((13, 18, 11, 16),) for i in range(4)]; c.rect(0, 0, 38, 7, "stone", 3); bevel(c, 0, 0, 38, 7, 2, False); rough(c, c.m > 0, .8, 8, 5, 3); light(c, [Light(40, 10, .8, 60, 20, "a")], .4, 1.2, .3); return c.image()
def assets():
    if "house" not in _c: _c.update(house=house(), shaft=shaft(), pipe=pipes(), cab=cab(), weight=weight(), sky=tuple(q.image() for q in far_layers(480, 262, 6, 240)))
    return _c
RIDERS = (("hermit_sit", 200, False, {}),)
def frame(up, t=0., riders=RIDERS, hero=None):
    """up：轿厢地板高出 3 层地面多少格"""
    a = assets(); im = Image.new("RGBA", (480, 270), (4, 7, 6, 255)); base = fy(3) - FC - up                      # 画面顶在画布哪一行
    HE.paste(im, a["sky"][0], 0, 0); HE.paste(im, a["sky"][1], 0, round(up * RATE["城"]) - 20)
    s = Image.new("RGBA", (S1 - S0, 270)); yy = lambda n: -round(fy(3) - FC - up * RATE[n])
    HE.paste(s, a["shaft"], 0, yy("井壁")); p = [q for q in a["pipe"]]; HE.paste(s, p[0], 16, yy("管")); HE.paste(s, _f("cactus")().crop((43, 0, 75, 112)), 17, round(330 * t + up) % 700 - 330); HE.paste(s, p[1], 16, yy("管"))
    wy = round(96 + 1.94 * (up - 20)); q = Image.new("RGBA", s.size); d = np.array(q); d[:max(0, min(270, wy)), [119, 124]] = (74, 82, 76, 255); d[:max(0, min(270, wy)), [120, 125]] = (34, 40, 38, 255); s.alpha_composite(Image.fromarray(d)); HE.paste(s, a["weight"], 104, wy)      # 配重：轿厢上去多少它下来多少
    g = np.array(s).astype(float); Y, X = np.mgrid[:270, :S1 - S0] + .5; k = np.full((270, S1 - S0), .62)          # 轿厢透出来的光、各层门缝的光
    for cy, r, v in ((CT - 12, 34, .5), (FC + 26, 28, .35)): k += v * np.clip(1 - np.abs(Y - cy) / r, 0, 1) * np.clip(1.2 - np.abs(X - 80) / 90, 0, 1)
    for f in range(1, 7): cy = fy(f) - 42 - (fy(3) - FC - up); u = X if DOOR[f] == 0 else S1 - S0 - X; k += .85 * np.clip(1 - u / 90, 0, 1) * (np.abs(Y - cy) < 42 - u * .12)
    g[..., :3] *= np.minimum(np.floor(k * 8 + .5) / 8, 246 / np.maximum(1, g[..., :3].max(2)))[..., None]; HE.paste(im, Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)), S0, 0)
    if "rail" not in a: r = K(4, H_); vbar(r, 0, 0, H_, 3, 3.4, "iron"); [r.rect(0, y, 4, y + 5, "iron", 4.6) for y in range(40, H_, 64)]; light(r, [], .3); a["rail"] = r.image()
    for x in (S0 + 3, S1 - 6): HE.paste(im, a["rail"], x, -round(base))
    HE.paste(im, a["house"], 0, -round(base)); c = dup(a["cab"]); hx = 262; h = hero or HE.stand(hx, FC + 1, True); spr, (sx, sy) = HE.pose(h); L = [DOME]; light(c, [DOME, PO], .5, 1.3, .5); m = np.zeros((270, 480), bool); on = np.array(spr)[..., 3] > 0; ys, xs = np.nonzero(on); ok = (ys + sy < 270); m[ys[ok] + sy, xs[ok] + sx] = True; shadow(c, m & (c.Y < FC), 5, 4, -.9); c.shade(c.disc(hx, FC + 2, 25, 1.8), -1.2)
    for who, x, fl, o in riders: put(c, who, x, FC + 1, L, fl, **o)
    im.alpha_composite(c.image()); HE.paste(im, HE.lit(np.array(spr), L, sx, sy, .84), sx, sy); return im
if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True); im = frame(78, .3).convert("RGB"); im.save(OUT / "乙_切开看整栋楼.png"); im.resize((1920, 1080), 0).save(OUT / "乙_切开看整栋楼_4倍.png")
