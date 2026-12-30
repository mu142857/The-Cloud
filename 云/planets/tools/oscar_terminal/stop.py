"""折跃站的地铁站台。和 1 层是同一座楼：墨绿石墙、奶白瓷砖腰线、铜件、暖灯。
  python -B -m oscar_terminal.stop 看 出图.png [镜头左沿 ...]      拼几屏看
  python -B -m oscar_terminal.stop 出                              写进 planets/art/oscar/terminal/platform/ 和 planets/data/oscar_terminal_platform.json
坐标是站台自己的（0 到 760），画布往左多画 140、往右多画 140：左边那段给车窗外，右边那段给 1 层门里。
定死的数和金融街站台一样：脚下 218，车门 592，开场镜头左沿 280，车身左沿 291、右沿 634、顶 85、底 217。
从后往前：对面站台那面墙 .40 / 中间那排柱子 .65 / 拱廊和地 1 / 车 / 左头那面墙 1（里屋 .40）/ 前景 1.25。"""
import sys, json, math, numpy as np
from PIL import Image
from .fit import *
from .things import trolley
from . import walls as V, shot1 as S1, hero as HE, floors as W, folk2, near as N_
from .fit import office
X0, WW, HH, BASE, FOOT = -140, 1040, 270, 208, 218
CAR, END, PIT = (291, 85, 634, 217), 297, 303                                 # 车；左头那面墙到哪一列
PIERS = [-176, -20, 136, 292, 448, 604, 760, 916]                          # 拱廊的墩子，隔 156
RX, RY, SPRING, TOP = 66, 66, 98, 32
RATE = dict(far=.40, mid=.65, room=.40, front=1.25)
FAR_X, MID_X = -248, -403                                                  # 这两张图在镜头 0 时贴在屏幕第几列；镜头 -620 到 900 都盖得住
FAR_W, MID_W = 1100, 1470
DOOR, BOOTH, PF = 118, 248, 320
SIGN = (461, 19, 589, 44)                                                  # 站名牌，正中 526，挂在第二个拱前面
OUT = ROOT / "planets/art/oscar/terminal/platform"; DATA = ROOT / "planets/data/oscar_terminal_platform.json"
A = lambda x, y, p, r, z, *k: Light(x, y, p, r, z, "a", *k)
def at(x): return x - X0
def arch(c, x, y, rx, ry, low):
    """拱洞：上头半圆，底下直着落到 low"""
    return (c.disc(x, y, rx, ry) & (c.Y < y)) | c.box(x - rx, y, x + rx, low)
def ring_(c, x, y, rx, ry, w, l=3.7, seed=0):
    """一圈拱石：外沿一道亮棱，里沿压着洞口的影子，正中一块拱心石，两只脚落在墩头上"""
    o = arch(c, x, y, rx + w, ry + w, y); i = arch(c, x, y, rx, ry, y); q = o & ~i; c.shade(np.roll(o, 3, 0) & ~o & (c.Y < y), -.7); c.put(q, "marble", l); V.grain(c, q, seed + 4, .8)
    c.l[q & ~np.roll(o, 1, 0)] += 1.2; c.l[q & np.roll(i, -1, 0) & ~i] -= .7; c.nx[q] = (np.clip((c.X - x) / rx, -1, 1) * -.35)[q]
    r = rng(seed, x)
    for a in (-1.15, -.72, -.31, .33, .7, 1.12): a += r.uniform(-.05, .05); u, v = math.sin(a), -math.cos(a); p = c.path([(x + u * rx, y + v * ry), (x + u * (rx + w), y + v * (ry + w))]) & q; c.l[p] -= .6      # 拱石之间的缝，只有几道
    k = c.area([(x - 8, y - ry - w - 3), (x + 9, y - ry - w - 3), (x + 6, y - ry + 3), (x - 5, y - ry + 3)]); c.shade(np.roll(k, 3, 0) & ~k, -.8); c.round(k, "marble", 4.2, 2)
def beam_(c, x0, x1, y1, seed):
    """顶上一道过梁：石头，底沿压一根铜条"""
    face(c, x0, 0, x1, y1, 2.6, seed, "marble", 120, .1, (-.5, .1), .8); hbar(c, x0, x1, y1 - 4, 2, 4.2); c.shade(c.box(x0, y1, x1, y1 + 3), -1); c.shade(c.box(x0, y1 + 3, x1, y1 + 6), -.5)
# ---------------------------------------------------------------- 对面站台那面墙（.40）
_c = {}
def far():
    """对面站台：奶白瓷砖墙，绿石壁柱，一盏盏吊灯，长椅。有两处不是墙：一条横着过去的通道，一个黑的隧道口，里头远远亮着一盏信号灯"""
    if "far" in _c: return _c["far"]
    w = FAR_W; c = K(w, HH); fl = 172; face(c, 0, 0, w, fl, 3.4, 105, w=74, fall=(-1.2, .3), wave=30); face(c, 0, 0, w, 40, 2.6, 106, "marble", 90, .14, (-.5, .1), .8, wave=20)
    hbar(c, 0, w, 40, 2, 3.6); c.shade(c.box(0, 42, w, 47), -.8); face(c, 0, fl - 30, w, fl, 2.5, 107, "marble", 70, .2, (.2, -.2)); band(c, 0, w, fl - 34, 5, 3.4, 108); L = []
    holes = ((372, 34, "通"), (690, 40, "洞"), (1010, 34, "通"), (90, 40, "洞"))
    for x, h, k in holes:
        low = fl if k == "通" else fl + 26; y = 96; q = arch(c, x, y, h, h + 6, low); ring_(c, x, y, h, h + 6, 7, 3.2, x); [jamb(c, a, y, a + 7, fl, 3.1, x + a, 2) for a in (x - h - 7, x + h)]
        if k == "通":                                                     # 通道：后头还有一截墙，吊着灯
            c.put(q, "tile", 3.0, .9); V.grain(c, q & (c.m == M["tile"]), x); c.shade(q & (c.Y < 66), -1); c.put(q & (c.Y > fl - 26), "marble", 2.4); c.put(q & (c.Y > fl - 28) & (c.Y < fl - 25), "marble", 3.8); c.shade(q & (c.X < x - h + 7), -1.3); c.shade(q & np.roll(~q, 5, 0) & (c.Y < y), -1.1)
            for u in (x - 11, x + 15): c.put(c.box(u, 56, u + 1, 76) & q, "iron", 1.6)
            for u in (x - 11, x + 15): c.put(c.area([(u - 3, 76), (u + 4, 76), (u + 7, 81), (u - 6, 81)]), "brass", 3.4); c.rect(u - 4, 81, u + 5, 83, "lamp", 10.6, 0)
            L.append(A(x + 2, 92, 1.5, 34, 20))
        else:                                                              # 隧道：一圈套一圈，越往里越黑
            for i, (d, l) in enumerate(((0, 1.5), (8, 1.0), (15, .5), (21, .1))): z = arch(c, x + i, y + i * 5, h - d, h + 6 - d, low); c.put(z & q, "marble", l, .5 - i * .12)
            c.rect(x + 12, 112, x + 14, 124, "iron", 1.6, .3); c.rect(x + 10, 104, x + 16, 113, "iron", 1.2, .3); c.rect(x + 12, 106, x + 14, 108, "warp", 9, 0); c.rect(x + 12, 110, x + 14, 111, "red", 3, 0)
    skip = lambda x, d: any(abs(x - a) < h + d for a, h, _ in holes)
    for x in (20, 168, 246, 306, 452, 536, 608, 776, 858, 934, 1086): column(c, x, 0, fl, 13, 2.9, cap=False, band=(fl - 32,)); c.rect(x - 9, 40, x + 10, 46, "marble", 3.8); bevel(c, x - 9, 40, x + 10, 46, 1, False)
    for x in (206, 276, 494, 572, 752, 816, 896): c.rect(x, 42, x + 1, 62, "iron", 2); c.round(c.box(x - 2, 42, x + 3, 45), "brass", 4, 1); c.put(c.area([(x - 3, 62), (x + 4, 62), (x + 9, 68), (x - 8, 68)]), "brass", 3.8); c.rect(x - 5, 68, x + 6, 71, "lamp", 10.8, 0); L.append(A(x, 80, 1.7, 40, 24))
    for x, n in ((474, 46), (796, 44), (190, 42)): c.shade(c.box(x + 2, fl - 14, x + n, fl), -.5); wood(c, x, fl - 24, x + n, fl - 20, 3.8, x, "wood", False); wood(c, x, fl - 13, x + n, fl - 9, 4.4, x + 1, "wood", False); [c.rect(x + v, fl - 24, x + v + 3, fl, "iron", 2.6) for v in (4, n - 7)]
    for a, b, m in ((546, 598, "ochre"), (880, 926, "teal")):             # 两张旧海报
        c.shade(c.box(a + 2, 124, b - 8, 127), -.8); c.rect(a, 84, b - 10, 124, "wood", 3); bevel(c, a, 84, b - 10, 124, 1, False); c.rect(a + 2, 86, b - 12, 122, m, 5); rough(c, c.box(a + 2, 86, b - 12, 122), .8, 9, 7, a); c.put(c.disc((a + b) // 2 - 5, 100, 10, 9), "bone", 6); c.put(c.area([(a + 2, 122), (a + 2, 114), (a + 14, 108), (a + 24, 113), (b - 12, 107), (b - 12, 122)]), m, 2.6)
    # 对面站台的边、轨道沟
    c.rect(0, fl, w, fl + 2, "marble", 4.4); c.ny[fl] = -1; c.rect(0, fl + 2, w, fl + 4, "brass", 3.6); q = c.box(0, fl + 4, w, HH) & (c.m == 0) | c.box(0, fl + 4, w, HH) & (c.m > 0); q &= ~np.logical_or.reduce([arch(c, x, 96, h, h + 6, fl + 26) for x, h, k in holes if k == "洞"]); c.put(q, "marble", 1.7); V.grain(c, q, 77); c.shade(c.Y > fl + 16, -.7)
    V.fine(c); light(c, L, .5, 1.2, .5)
    for who, x, f in (("kettle", 520, 0), ("cairn", 751, 1), ("mossling", 842, 1), ("hermit", 224, 1)):           # 对面等车的，隔得远，压平压暗
        p, fy = folk2.person(who, bool(f), .2); p.cx += x - 60; p.cy += fl - fy; light(p, L, .4, 1.1, .5, .4); S1.merge(p, .55, .8); c.over(p, x - 60, fl - fy)
    c.l[c.m > 0] -= .5; _c["far"] = c.image(); return _c["far"]
# ---------------------------------------------------------------- 中间那排柱子（.65）
def mid():
    """两条轨道中间的铁柱：绿漆，铜箍，顶上一道工字梁，底下一截矮墙"""
    if "mid" in _c: return _c["mid"]
    w = MID_W; c = K(w, HH); c.rect(0, 0, w, 22, "iron", 1.5); hbar(c, 0, w, 20, 3, 2.7, "iron"); c.shade(c.box(0, 9, w, 11), .6); r = rng(5); L = []
    x = 34; k = 0
    while x < w:
        column(c, x, 22, 196, 9, 2.1, cap=False, base=False, band=(60, 150))
        for s in (-1, 1):                                                 # 柱头两边的弯托，从柱身长出来托着梁
            q = c.tube([(x + s * 4, 47), (x + s * 7, 36), (x + s * 15, 27), (x + s * 21, 22)], 1.9, 1.5, 20); c.put(q, "iron", 2.3); c.l[q & ~np.roll(q, 1, 0)] += .9
        jamb(c, x - 9, 186, x + 10, 196, 2.4, k, 2); x += int((132, 118, 146, 124)[k % 4]); k += 1
    face(c, 0, 196, w, HH, 1.4, 9, "marble", 90, .1, (.2, -.6)); c.rect(0, 194, w, 197, "marble", 2.9); c.ny[194] = -1
    V.fine(c); light(c, [A(x, 70, .55, 60, 40) for x in range(60, w, 210)], .4, 1.2, .5); _c["mid"] = c.image(); return _c["mid"]
# ---------------------------------------------------------------- 拱廊和地（1.0）
def lamps_(): return [A(at(x + 5), 56, 1.75, 40, 22) for x in PIERS] + [A(at(592), 176, 1.1, 44, 24, None, 1, 14)]
def arcade():
    """铁轨这边那排拱廊，和站台的地。洞是空的，看得见后头两层"""
    if "arcade" in _c: return _c["arcade"]
    w = WW; c = K(w, HH); lit = [at(x) for x in PIERS]; cut = []
    for i, x in enumerate(lit): cut += [(x - 34, .06), (x + 36, (.5, -.45)[i % 2])]
    face(c, 0, 0, w, BASE, 3.1, 121, "marble", 78, .18, (-.5, .2), .9, cut=tuple(cut), wave=30); hole = np.zeros((HH, w), bool)
    for i, (a, b) in enumerate(zip(lit, lit[1:])): m = (a + b) // 2; ring_(c, m, SPRING, RX, RY, 7, 3.6, 130 + i); hole |= arch(c, m, SPRING, RX, RY, BASE - 24)
    for i, x in enumerate(lit):
        pier(c, x - 12, x + 12, SPRING + 8, BASE, 3.3, 140 + i, 14, (150,)); jamb(c, x - 16, SPRING - 2, x + 16, SPRING + 8, 3.9, 150 + i, 2); c.shade(c.box(x - 13, SPRING + 8, x + 13, SPRING + 11), -.8)
    # 洞底下一截矮墙，压一条石头
    for i, (a, b) in enumerate(zip(lit, lit[1:])): dado(c, a + 12, b - 12, BASE - 24, BASE, 2.5, 160 + i, False, 60); hbar(c, a + 12, b - 12, BASE - 12, 2, 3.2)
    beam_(c, 0, w, 14, 125); V.seep(c, at(700), 14, 20, 4, 5, .4); V.seep(c, at(220), 14, 24, 4, 6, .4); V.crack(c, [(at(641), 14), (at(636), 25), (at(642), 37)], 4)
    L = lamps_(); V.fine(c); light(c, L, .55, 1.3, .5); c.m[hole] = 0
    k = K(w, HH)                                                           # 洞口里沿的厚度：左边、顶上背光
    for a, b in zip(lit, lit[1:]): m = (a + b) // 2; q = arch(k, m, SPRING, RX, RY, BASE - 24); e = q & ~arch(k, m + 1, SPRING + 3, RX - 2, RY - 1, BASE); k.put(e, "marble", 1.5); k.l[e & (k.X > m)] += 1.4
    light(k, L, .3, .8, .5); c.over(k); m = K(w, HH)
    for x in lit: V.sconce(m, x + 5, 53, 1)
    light(m, L, .3, 1, .3); c.over(m); c.over(floor_(L)); _c["arcade"] = c; return c
def floor_(L):
    """站台的地。墙根下是一样的磨石；车停的那段往下是轨道沟，边上一条石头、一道铜的安全线"""
    w = WW; g = K(w, HH); V.ground(g, 0, w, BASE, 2.3, 171); e = at(PIT)
    g.rect(e, BASE, w, FOOT - 1, "iron", .8); rough(g, g.box(e, BASE, w, FOOT - 1), .6, 22, 3, 3); g.shade(g.box(e, BASE, w, BASE + 2), -.5); hbar(g, e, w, FOOT - 5, 2, 4.2, "iron")
    q = g.put(g.box(e, FOOT - 1, w, FOOT + 3), "marble", 4.4); g.l[q] += (np.broadcast_to(noise(3, w, 19, 9, 4)[1] * .5, g.l.shape))[q]; g.ny[FOOT - 1, e:] = -1; g.shade(g.box(e, FOOT + 2, w, FOOT + 3), -.8); q = g.put(g.box(e, FOOT + 6, w, FOOT + 8), "brass", 4.6); g.l[q] += (np.broadcast_to(noise(3, w, 40, 9, 8)[1] * .3, g.l.shape))[q]; g.shade(g.box(e, FOOT + 8, w, FOOT + 9), -.7)
    g.rect(e, FOOT + 3, w, FOOT + 6, "marble", 2.5)
    q = g.put(g.box(e - 5, BASE + 1, e, FOOT + 3), "marble", 4.0); g.nx[BASE + 1:FOOT + 3, e - 5] = -.8; g.shade(g.box(e - 1, BASE + 1, e, FOOT - 1), -1.2); g.shade(g.box(e - 5, FOOT + 2, e, FOOT + 3), -.8); g.rect(e - 5, FOOT + 3, e, FOOT + 6, "marble", 2.5)      # 边石在沟头拐个弯，往里收到墙脚
    g.rect(e - 8, BASE + 1, e - 5, FOOT + 6, "marble", 2.5); g.rect(e - 10, BASE + 1, e - 8, FOOT + 8, "brass", 4.2); g.rect(e - 10, FOOT + 6, e, FOOT + 8, "brass", 4.6); g.shade(g.box(e - 10, FOOT + 8, e, FOOT + 9), -.7); r = rng(17); x = e + 40
    while x < w: g.l[FOOT - 1:FOOT + 3, x] -= .8; g.l[FOOT - 1:FOOT + 3, min(w - 1, x + 1)] += .4; x += int(r.integers(52, 104))      # 边石的接缝
    light(g, L, *V.FLOOR[2]); V.pool(g, at(DOOR), BASE, 70, 1.1, reach=44); V.pool(g, at(592), FOOT, 34, .9, reach=34); return g
# ---------------------------------------------------------------- 左头那面墙（1.0，在车前面）
def wall():
    """车头停在这面墙后头。墙上：去大厅的门、站务室的小窗。窗底下留给售票机"""
    if "wall" in _c: return _c["wall"]
    w = END; c = K(w + 12, HH); m = DOOR; h = 50; y0 = 92
    face(c, 0, 0, w, BASE, 3.0, 181, "marble", 72, .18, (-.4, .1), .9, cut=((14, .06), (58, -.4), (176, .3), (190, .06), (228, -.4)), wave=34); face(c, 0, BASE - 88, w, BASE - 58, 4.5, 182, w=70, fall=(.1, -.1)); hbar(c, 0, w, BASE - 90, 2, 4.4); c.shade(c.box(0, BASE - 88, w, BASE - 86), -.7); hbar(c, 0, w, BASE - 58, 2, 3.8); dado(c, 0, w, BASE - 26, BASE, 2.5, 183, False, 80)
    # 门：和大厅那边是同一副，石头门套、半圆亮窗、铜框玻璃门
    a0, a1 = m - h, m + h; ring_(c, m, y0 - 12, h - 2, 42, 7, 3.7, 184); fan = arch(c, m, y0 - 12, h - 2, 42, y0 - 12); c.put(fan, "lamp", 5.4, .1); d_ = np.hypot(c.X - m, (c.Y - y0 + 12) * 1.15); c.l[fan] += (np.round(np.clip(1.4 - d_ / 34, -1, 1.4) * 2) / 2 * 1.5 + noise(HH, c.w, 9, 24, 61) * .9 + noise(HH, c.w, 22, 14, 62) * .7)[fan]
    for a in (-1, 0, 1): vbar(c, m + a * 24 - 1, y0 - 12 - (42 if a == 0 else 37), y0 - 12, 3, 3.6)
    e2 = c.disc(m, y0 - 12, 21, 18) & ~c.disc(m, y0 - 12, 18.4, 15.4) & (c.Y < y0 - 12); c.put(e2, "brass", 4); c.shade(fan & np.roll(~fan, 2, 0), -1)
    jamb(c, a0 - 12, y0 - 2, a0, BASE, 3.7, 185, 3); jamb(c, a1, y0 - 2, a1 + 12, BASE, 3.7, 186, 3); jamb(c, a0 - 15, y0 - 12, a1 + 15, y0, 4.0, 187, 2); c.shade(c.box(a0 - 12, y0, a1 + 12, y0 + 2), -.7); hole = c.box(a0, y0, a1, BASE)
    # 站务室的小窗：石头窗套，铜栏，窗台上一只壶
    b0, b1, t, s = BOOTH - 21, BOOTH + 21, 56, 116; ring_(c, BOOTH, t + 21, 21, 21, 6, 3.6, 188); [jamb(c, a, t + 21, a + 6, s, 3.5, 189 + a, 2) for a in (b0 - 6, b1)]; band(c, b0 - 10, b1 + 10, s, 7, 4.2, 190); hole2 = arch(c, BOOTH, t + 21, 21, 21, s)
    beam_(c, 0, w, 20, 194); pier(c, w - 18, w, 0, BASE, 3.4, 191, 14, (BASE - 92,)); jamb(c, w - 21, 22, w, 32, 3.9, 192, 2); c.shade(c.box(w - 18, 32, w, 35), -.8); pier(c, 0, 12, 0, BASE, 3.2, 193, 14, (BASE - 92,)); V.seep(c, 206, 20, 40, 5, 5, .4); V.crack(c, [(186, 20), (181, 34), (187, 49), (183, 60)], 6)
    L = [A(36, 92, 1.7, 44, 24), A(198, 92, 1.7, 44, 24), A(m, 160, 1.6, 50, 26, None, 1, 34), A(BOOTH, 96, .7, 34, 20)]; V.fine(c); light(c, L, .5, 1.05, .45); c.m[hole | hole2] = 0
    k = K(c.w, HH)                                                         # 门扇：两扇都往两边折着
    for a, b in ((a0, a0 + 25), (a1 - 25, a1)):
        for u, v in ((a, a + 5), (b - 5, b)): vbar(k, u, y0, BASE, 5, 3.8)
        hbar(k, a, b, y0, 5, 4.2); hbar(k, a, b, BASE - 42, 4, 4.2); k.rect(a + 5, BASE - 38, b - 5, BASE - 8, "stone", 3); bevel(k, a + 5, BASE - 38, b - 5, BASE - 8, 2, True); k.rect(a, BASE - 8, b, BASE, "brass", 3.4); bevel(k, a, BASE - 8, b, BASE, 1, False)
    for u in (a0 + 26, a1 - 30): k.round(k.box(u, BASE - 72, u + 4, BASE - 50), "brass", 5.4, 1); [k.rect(u + (-2 if u < m else 3), v, u + (1 if u < m else 6), v + 2, "brass", 4.4) for v in (BASE - 70, BASE - 54)]
    [vbar(k, x, t + 1, s, 2, 3.6) for x in (BOOTH - 8, BOOTH + 6)]; hbar(k, b0, b1, t + 34, 2, 3.8); k.m[~(hole2 | k.box(a0, y0, a1, BASE))] = 0
    e = (hole2 & ~arch(k, BOOTH + 1, t + 24, 19, 21, s)) & (k.m == 0); k.put(e, "marble", 1.4)
    k.round(k.disc(BOOTH + 14.5, s - 5, 5, 4.4), "brass", 4.6, 2); k.rect(BOOTH + 13, s - 11, BOOTH + 16, s - 9, "brass", 5.6); k.round(k.tube([(BOOTH + 10, s - 5), (BOOTH + 7, s - 8)], 1, .8), "brass", 4.6, 1); k.rect(BOOTH + 10, s - 1, BOOTH + 20, s, "brass", 3)
    light(k, [A(m, 156, 1.8, 60, 26, None, 1, 30), A(BOOTH, 80, 1.2, 36, 20)], .4, 1.3, .5); c.over(k); p = K(c.w, HH); [V.sconce(p, x, 90, g) for x, g in ((34, 1), (200, -1))]; plate(p, m - 47, 22, m + 47, 40, None); light(p, L, .4, 1.1, .35); c.over(p); c.m[BASE:] = 0; _c["wall"] = c, L; return _c["wall"]
def lobby_small():
    """门里：1 层大厅的一角，隔着一段路看。奶白腰线、墨绿墙，正中就是那部电梯，指针盘亮着"""
    w, h = 500, 116; c = K(w, h); fl = h - 3; face(c, 0, 0, w, fl, 2.9, 201, "marble", 60, .18, (-.5, .1), .9, wave=20); face(c, 0, fl - 60, w, fl - 40, 4.3, 202, w=56, fall=(.1, -.1)); hbar(c, 0, w, fl - 62, 2, 4); hbar(c, 0, w, fl - 40, 2, 3.6); dado(c, 0, w, fl - 18, fl, 2.4, 203, False, 60); x = 178
    [pier(c, v - 7, v + 7, 0, fl, 3.1, 204 + v, 9, (fl - 63,)) for v in (30, 104, 252, 330, 420)]; ring_(c, x, 44, 34, 28, 5, 3.6, 205); [jamb(c, a, 44, a + 6, fl, 3.6, 206 + a, 2) for a in (x - 40, x + 34)]; q = arch(c, x, 44, 34, 28, fl); c.put(q, "leather", 1.6, .3); c.put(q & (c.Y < 44), "lamp", 3.0, .1); z = q & (c.Y < 44); c.l[z] += np.round(np.clip(1.3 - np.hypot(c.X - x, (c.Y - 44) * 1.2) / 24, 0, 1.3) * 3)[z] / 3 * 1.6; band(c, x - 34, x + 34, 42, 5, 3.8, 207); c.put(c.disc(x + .5, 34, 11, 11) & (c.Y < 40), "bone", 6, .4); c.shade(c.disc(x + .5, 34, 11, 11) & ~c.disc(x + .5, 34.6, 9.4, 9.4) & (c.Y < 40), -3); c.line([(x, 38), (x - 6, 31)], "red", 4)
    c.rect(x - 34, 48, x + 34, 52, "brass", 2.6); z = c.box(x - 34, 52, x + 34, fl)
    for i in range(-3, 9):                                                 # 折门合着：交叉的铜条，后头是黑的井
        for s in (-1, 1): X = x - 34 + i * 11.5 if s > 0 else x + 34 - i * 11.5; c.put(c.path([(X, 52), (X + s * 31, fl)]) & z, "brass", 2.9 + (s > 0) * .7)
    for u in (x - 34, x - 1, x + 31): vbar(c, u, 52, fl, 3, 3.6)
    L = [A(x, 80, 1.6, 40, 20, None, 1, 20)]
    for u in (67, 141 - 76, 214, 292, 376): c.rect(u, 0, u + 1, 22, "iron", 2); c.put(c.area([(u - 3, 22), (u + 4, 22), (u + 8, 28), (u - 7, 28)]), "brass", 3.6); c.rect(u - 4, 28, u + 5, 31, "lamp", 11, 0); L.append(A(u, 40, 1.7, 40, 22))
    from .things import bag; bag(c, 226, fl - 8, 24, 15, 0, "rust", 4, 3); bag(c, 240, fl - 6, 16, 11, 0, "teal", 4, 6)
    c.rect(0, fl, w, fl + 1, "marble", 5); c.rect(0, fl + 1, w, h, "marble", 2.6); V.fine(c); light(c, L, .55, 1.2, .5); c.l[c.m > 0] -= .3; return c.image()
def post():
    """读卡器的铁柱子，立在门边的地上"""
    c = K(24, 60); c.round(c.box(9, 10, 14, 52), "iron", 3.6, 2); c.rect(6, 6, 18, 10, "brass", 4.6); bevel(c, 6, 6, 18, 10, 1, False); c.round(c.box(5, 50, 19, 54), "iron", 3, 2); c.rect(4, 53, 20, 55, "brass", 3.6); light(c, [A(-20, 20, 1.2, 40, 20)], .4, 1.2, .5); return c.image()
def front():
    w = round(280 * 1.25) + 480 + PF * 2; n = K(w, HH); q = lambda cam, sx: round(sx + cam * 1.25 + PF)
    N_barrier(n, q(0, -30), q(0, 74)); column(n, q(0, 338), -4, 284, 46, 1.4, cap=False, base=False, band=(56, 62)); trolley(n, q(280, 424), 290, 1.5, seed=9); light(n, [A(q(0, 36), 92, 1.4, 90, 44), A(q(0, 354), 54, 1.6, 90, 44), A(q(280, 480), 54, 1.3, 90, 44)], .1, 1.1, .35, .5); return n.image()
def N_barrier(c, x0, x1):
    from .halls import railing
    railing(c, x0, x1)
RAYS = [(592, 6, .7, (96, 66, 26), 30), (584, 3, .5, (96, 66, 26), 24), (604, 3, .45, (96, 66, 26), 22), (DOOR - 12, 5, .7, (96, 66, 26), 36), (DOOR + 5, 8, .9, (96, 66, 26), 40), (DOOR + 21, 4, .6, (96, 66, 26), 30), (691, 4, .3, (80, 60, 26), 18), (709, 3, .25, (80, 60, 26), 14)]
def wall_im():
    """墙脚那一小段地跟着墙走，盖在车前面：墩子才是踩在地上，不是悬在轨道沟上"""
    a = np.array(wall()[0].image()); f = np.array(floor_(lamps_()).image()); a[BASE:FOOT + 4, 280:PIT] = f[BASE:FOOT + 4, at(280):at(PIT)]; return Image.fromarray(a)
def stage(shift=0):
    """拱廊和地，灯在地上拉出来的长光长在地里"""
    im = np.array(arcade().image()); al = im[..., 3].copy(); o = S1.reflect(im, FOOT + 9, HH, [(at(x), w, k, c, n) for x, w, k, c, n in RAYS], 0, 0, WW); o[..., 3] = al; return Image.fromarray(o)
ROOMS = None
def rooms():
    global ROOMS
    if not ROOMS: a = np.array(office(330, 70)); a[..., :3] = a[..., :3] * .62; ROOMS = [(lobby_small(), DOOR, 92, 50), (Image.fromarray(a), BOOTH, 52, 21)]
    return ROOMS
def car():
    im = Image.open(ROOT / "art/flashback/train_car.png").convert("RGBA").crop((0, 0, 343, 132)).transpose(Image.FLIP_LEFT_RIGHT); return im
def sign():
    """站名牌：搪瓷底、铜边，左边一格站号。名字由脚本写，三种语言"""
    x0, y0, x1, y1 = SIGN; c = K(480, HH); d = x0 - 160; plate(c, x0 - d, y0, x1 - d, y1, 12); c.shade(c.m == M['stone'], -.7); c.rect(x0 - d + 22, y0 + 2, x0 - d + 23, y1 - 2, "brass", 4); words(c, "01", x0 - d + 12, y0 + 5, "bone", 6.4, 12, 1, .5, "m", -1.6); light(c, [A(453 - d, 54, 1.4, 60, 30), A(609 - d, 54, 1.4, 60, 30)], .5, 1.2, .4); im = Image.new("RGBA", (WW, HH)); HE.paste(im, c.image(), at(d), 0); return im
def view(cam, train=True, left=True, fr=True, h=None, w=480, back=None):
    """镜头左沿在 cam 的那一屏"""
    im = Image.new("RGBA", (w, HH), (5, 8, 7, 255)); p = lambda i, x, y=0: HE.paste(im, i, x, y)
    b = cam if back is None else back; p(far(), FAR_X - round(b * RATE["far"])); p(mid(), MID_X - round(b * RATE["mid"])); p(_c.setdefault("stage", stage()), X0 - cam); p(_c.setdefault("sign", sign()), X0 - cam)
    if train: p(car(), CAR[0] - cam, CAR[1])
    if left:
        for i, hx, y, half in rooms():
            a, b = max(0, hx - half - cam), min(w, hx + half - cam)
            if b > a: X = 240 - i.width // 2 - round((cam - hx + 240) * RATE["room"]); p(i.crop((a - X, 0, b - X, i.height)), a, y)
        p(_c.setdefault("wall_im", wall_im()), -cam)
        k = machine("kiosk").crop((0, 0, 52, 80)); p(k, BOOTH - 26 - cam, FOOT - 78); p(_c.setdefault("post", post()), 625 - 12 - cam, FOOT - 55); p(machine("reader").crop((0, 0, 16, 30)), 617 - cam, 148)
    if h: HE.put(im, h, lit_(), .8, cam)
    if fr: im = Image.fromarray(S1.reflect(np.array(im), FOOT + 9, HH, [], .2)); p(_c.setdefault("front", front()), -round(cam * 1.25) - PF)
    return im
def lit_(): return [Light(g.x + X0, g.y, g.p, g.r, g.z, g.tint) for g in lamps_()] + wall()[1]
def through():
    """1 层站台门里看见的：就是这个站台。门正中对着 616 那一列：左半边是亮着的车门，右半边是拱洞和对面站台"""
    a = view(616 - 264, left=False, fr=False, w=520, back=372).crop((0, 218 - 128, 520, 218 + 22)); b = np.array(a).astype(float); b[..., :3] *= .92; return Image.fromarray(b.astype(np.uint8))
INKS = {                                                                   # 金融街那台的蓝灰，从暗到亮 → 这一站的墨绿。铜、纸、灯一个颜色不动
 "0a0f19": "080e0c", "11101c": "0c1411", "141b25": "0e1814", "1d1f2e": "13201b", "1e2631": "15241e", "29333e": "1b2e26", "343f4b": "22382e", "404d58": "2a4337", "4c5a66": "324d3f", "596874": "3d5a49", "657782": "4a6854", "738590": "5a7862", "80949f": "708b73", "8ea3ae": "8a9f86"}
SCREEN = (14, 20, 38, 38)                                                  # 售票机的屏，一格不改
def machine(name):
    """售票机、读卡器：形状照搬 art/oscar/metro/ 那台，只换壳子的颜色"""
    a = np.array(Image.open(ROOT / f"planets/art/oscar/metro/{name}.png").convert("RGBA")); o = a.copy(); rgb = lambda h: [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    for k, v in INKS.items(): o[(a[..., :3] == rgb(k)).all(2) & (a[..., 3] > 0), :3] = rgb(v)
    if name == "kiosk":
        x0, y0, x1, y1 = SCREEN
        for f in range(a.shape[1] // 52): o[y0:y1, f * 52 + x0:f * 52 + x1] = a[y0:y1, f * 52 + x0:f * 52 + x1]
    assert (o[..., 3] == a[..., 3]).all(); return Image.fromarray(o)
def lamps_out():
    """给主角打光用的灯单"""
    return [[36, 92, 100, "#ffcd82"], [198, 92, 100, "#ffcd82"], [DOOR, 150, 96, "#ffcd82"], [297, 58, 92, "#ffcd82"], [453, 58, 92, "#ffcd82"], [609, 58, 92, "#ffcd82"], [592, 142, 97, "#ffcd82"], [735, 70, 100, "#ffcd82"]]
def export():
    OUT.mkdir(parents=True, exist_ok=True); s = stage(); g = s.copy(); HE.paste(g, sign(), 0, 0); crop = lambda i, a, b: i.crop((at(a), 0, at(b), HH))
    put = lambda i, n: (i.save(OUT / f"{n}.png", optimize=True), print(n, i.size))
    put(far(), "far"); put(mid(), "mid"); put(crop(g, 0, 760), "stage"); put(wall_im(), "wall"); put(front(), "front"); put(post(), "post"); put(machine("kiosk"), "kiosk"); put(machine("reader"), "reader"); put(crop(g, -140, 820), "stop"); put(view(280, train=False, left=False, fr=False), "stop_screen")
    for (i, _, _, _), n in zip(rooms(), ("room_hall", "room_booth")): put(i, n)
    i = through(); i.save(ROOT / "planets/art/oscar/terminal/1/room0.png", optimize=True); print("1/room0", i.size)
    DATA.write_text(json.dumps(dict(_note="tools/oscar_terminal/stop.py 写的，别手改。位置都是站台坐标；far、mid 是 [镜头 0 时贴在屏幕第几列, 倍率]", w=760, foot=FOOT, door=DOOR, far=[FAR_X, RATE["far"]], mid=[MID_X, RATE["mid"]], front=[-PF, RATE["front"]], rooms=[dict(img=n, x=x, y=y, half=h, rate=RATE["room"]) for (i, x, y, h), n in zip(rooms(), ("room_hall", "room_booth"))], post=[625 - 12, FOOT - 55], sign=[SIGN[0] + 24, SIGN[1] + 2, SIGN[2] - SIGN[0] - 25, SIGN[3] - SIGN[1] - 6], exit=[DOOR - 45, 23, 90, 16], booth=BOOTH, stop=X0, lamps=lamps_out()), ensure_ascii=False, indent=1))
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "看": v = [int(x) for x in a[2:]] or [0, 140, 280]; o = Image.new("RGBA", (480, 276 * len(v))); [o.paste(view(c, h=HE.stand(c + 200, FOOT)), (0, i * 276)) for i, c in enumerate(v)]; o.resize((o.width * 2, o.height * 2), 0).save(a[1])
    if a[0] == "出": export()
    if a[0] == "机器": OUT.mkdir(parents=True, exist_ok=True); [machine(n).save(OUT / f"{n}.png", optimize=True) for n in ("kiosk", "reader")]
