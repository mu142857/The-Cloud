"""电梯的美术：轿厢（后头一张、前头一张）、折门、井壁、接收管、落客台、配重。剖面，正对着看，没有侧墙。
轿厢自己一张画布：正中 CX0、地板 CY0。轿厢要逐帧打光，所以这里只给没打光的 K；井壁和管子灯是死的，打好了再存。"""
import math, numpy as np
from PIL import Image
from .kit import *
from .parts import *
from . import layout as Y
CW, CH, CX0, CY0 = 300, 250, 150, 196                                      # 轿厢画布
IN, OUT_, CEIL, DOOR = 120, 136, 150, 112                                  # 里头半宽、外头半宽、顶多高、门洞多高
B = lambda c, u0, v0, u1, v1, m, l, k=1.0: c.rect(CX0 + u0, CY0 + v0, CX0 + u1, CY0 + v1, m, l, k)
def edge(c, u0, v0, u1, v1, d=1.2):
    """木板、铁板的边：上沿、左沿吃光，下沿、右沿压暗"""
    a = lambda *q: c.box(CX0 + q[0], CY0 + q[1], CX0 + q[2], CY0 + q[3]); c.shade(a(u0, v0, u1, v0 + 1), d); c.shade(a(u0, v0, u0 + 1, v1), d * .6); c.shade(a(u0, v1 - 1, u1, v1), -d); c.shade(a(u1 - 1, v0, u1, v1), -d * .8); c.ny[CY0 + v0, CX0 + u0:CX0 + u1] = -.9
def grain(c, u0, v0, u1, v1, seed, up=True):
    """木纹：顺着木头走的几道深浅，不满铺"""
    b = c.box(CX0 + u0, CY0 + v0, CX0 + u1, CY0 + v1); n = noise(c.h, c.w, 3.4 if up else 26, 30 if up else 2.6, seed) + noise(c.h, c.w, 9 if up else 60, 60 if up else 9, seed + 1) * .7; c.shade(b & (n > .55), .7, "wood"); c.shade(b & (n < -.6), -.7, "wood")
def board(c, u0, v0, u1, v1, l, seed):
    """一块凹进去的木芯板：外框高、里头低，框的内沿一圈影"""
    B(c, u0, v0, u1, v1, "wood", l); grain(c, u0, v0, u1, v1, seed); edge(c, u0, v0, u1, v1); q = 5; B(c, u0 + q, v0 + q, u1 - q, v1 - q, "wood", l - .7); grain(c, u0 + q, v0 + q, u1 - q, v1 - q, seed + 7); c.shade(c.box(CX0 + u0 + q, CY0 + v0 + q, CX0 + u1 - q, CY0 + v0 + q + 2), -1.2); c.shade(c.box(CX0 + u0 + q, CY0 + v1 - q - 1, CX0 + u1 - q, CY0 + v1 - q), 1.3)
DIAL = (-66, -119); PANEL = (86, -106)                                     # 指针盘圆心；操作盘左上角
def dial_face(c, x, y, r):
    """楼层指针的盘：半圆铜框、骨白的面、六个刻度"""
    up = c.Y < y; c.put(c.disc(x, y, r + 3, r + 3) & up, "brass", 5.4); c.put(c.disc(x, y + .5, r + 1, r + 1) & up, "brass", 2.6); c.put(c.disc(x, y, r, r) & up, "bone", 6.6, .5); c.put(c.disc(x, y + 3, r, r - 1) & up, "bone", 7.4, .5); c.rect(x - r - 4, y, x + r + 5, y + 3, "brass", 5.8); c.ny[y, x - r - 4:x + r + 5] = -1
    for i in range(6): t = math.pi * (1 - (i + .5) / 6); a, b = x + math.cos(t) * (r - 2.6), y - math.sin(t) * (r - 2.6); c.rect(round(a), round(b), round(a) + 2, round(b) + 2, "wood", 2.4, .3)
def needle(c, x, y, r, f):
    """指针。f 是层（1 到 6，带小数），一格一格描出来的，引擎里用成张的帧"""
    t = math.pi * (1 - (f - .5) / 6)
    for i in range(1, r * 2 - 5): a, b = x + math.cos(t) * i / 2, y - math.sin(t) * i / 2; c.rect(int(a), int(b), int(a) + (2 if i < r else 1), int(b) + 1, "red", 3.4, .3)
    c.put(c.disc(x, y - 1, 2.6, 2.6), "brass", 7.4)
FONT35 = {1: "010110010010111", 2: "110001010100111", 3: "110001010001110", 4: "101101111001001", 5: "111100110001110", 6: "011100110101010"}
def digit(c, n, x, y, m, l):
    for i, q in enumerate(FONT35[n]): q == "1" and c.rect(x + i % 3, y + i // 3, x + i % 3 + 1, y + i // 3 + 1, m, l, 0)
def panel(c, now=2, pick=None, can=Y.ALWAYS, glow=0):
    """操作盘：六颗钮从上到下。亮着的是现在这层；骨白的是能去的；黑的去不了；框住的是正要选的"""
    u, v = PANEL; B(c, u, v, u + 27, v + 70, "brass", 4.6); edge(c, u, v, u + 27, v + 70); n = noise(c.h, c.w, 6, 9, 5); c.shade(c.box(CX0 + u, CY0 + v, CX0 + u + 27, CY0 + v + 70) & (n > .4), .6); [B(c, u + a, v + b, u + a + 1, v + b + 1, "brass", 1.6) for a in (2, 24) for b in (2, 67)]
    for i in range(6):
        f = 6 - i; y = v + 5 + i * 10; on = f == round(now); B(c, u + 5, y, u + 14, y + 9, "iron", 1, .3)
        if f in can: B(c, u + 6, y + 1, u + 13, y + 8, "lamp" if on else "bone", 6.6 if on else 5.4, 0 if on else .5); digit(c, f, CX0 + u + 8, CY0 + y + 2, "wood", 0 if on else 1.6)
        else: B(c, u + 6, y + 1, u + 13, y + 8, "iron", 2.2, .4); digit(c, f, CX0 + u + 8, CY0 + y + 2, "iron", .4)
        B(c, u + 17, y + 3, u + 21, y + 6, "warp" if on else "iron", 7.4 if on else 1.4, 0)
        if pick == f: [B(c, *q, "bone", 11, 0) for q in ((u + 4, y - 1, u + 15, y), (u + 4, y + 9, u + 15, y + 10), (u + 4, y - 1, u + 5, y + 10), (u + 14, y - 1, u + 15, y + 10))]
    B(c, u + 11, v + 64, u + 16, v + 67, "iron", .6)
def car_back():
    c = K(CW, CH)
    # 门头那条：木板、线脚、指针盘
    for i, (a, b) in enumerate(((-120, -96), (-96, -36), (-36, 34), (34, 120))): board(c, a, -150, b, -119, 4.3, 3 + i)
    B(c, -120, -119, 120, -116, "brass", 5); c.ny[CY0 - 119, CX0 - 120:CX0 + 120] = -1; c.shade(c.box(CX0 - 120, CY0 - 117, CX0 + 120, CY0 - 116), -1.6)
    # 后壁的铜栏杆：立杆两根一对，中间留宽，看得见管子里的人，中间一道横杆，底下是木墙裙
    for x in (-119, -83, -76, -29, -22, 25, 32, 72, 118): B(c, x - 1, -116, x + 1, -27, "brass", 3.4); c.shade(c.box(CX0 + x - 1, CY0 - 116, CX0 + x, CY0 - 27), 1.6); B(c, x - 2, -116, x + 2, -113, "brass", 5); B(c, x - 2, -31, x + 2, -27, "brass", 4.4)
    B(c, -120, -58, 120, -54, "brass", 5.4); c.ny[CY0 - 58, CX0 - 120:CX0 + 120] = -1; c.shade(c.box(CX0 - 120, CY0 - 58, CX0 + 120, CY0 - 57), 2.4); c.shade(c.box(CX0 - 120, CY0 - 55, CX0 + 120, CY0 - 54), -1.6); [c.shade(c.box(CX0 + a, CY0 - 57, CX0 + b, CY0 - 56), 1.4) for a, b in ((-60, -22), (8, 52))]                                                             # 扶手：手摸得最多的两段最亮
    for i, (a, b) in enumerate(((-120, -58), (-58, 4), (4, 62), (62, 120))): board(c, a, -27, b, -5, 4.0, 20 + i)
    B(c, -120, -28, 120, -26, "brass", 4.6); c.ny[CY0 - 28, CX0 - 120:CX0 + 120] = -1
    B(c, -120, -6, 120, 0, "brass", 3.2); n = noise(c.h, c.w, 10, 3, 9); c.shade(c.box(CX0 - 120, CY0 - 6, CX0 + 120, CY0) & (n > .25), 1); c.shade(c.box(CX0 - 120, CY0 - 6, CX0 + 120, CY0) & (n < -.4), -1.2)
    for a, b, d in ((-101, -84, 17), (-78, -70, 11), (-30, -8, 19), (16, 22, 9), (71, 92, 15)): c.shade(c.box(CX0 + a, CY0 - d, CX0 + b, CY0 - d + 1), -1.3, "wood"); c.shade(c.box(CX0 + a + 3, CY0 - d + 1, CX0 + b - 2, CY0 - d + 2), .9, "wood"); c.shade(c.box(CX0 + a + 6, CY0 - d + 4, CX0 + b + 2, CY0 - d + 5), -1, "wood")      # 箱子角蹭出来的印子
    dial_face(c, CX0 + DIAL[0], CY0 + DIAL[1], 18); B(c, -120, -150, 120, -146, "wood", 2); return c
def car_front():
    """前头那圈：顶梁、两边门洞上的铁箱、地板、底下的横担和缓冲簧"""
    c = K(CW, CH)
    B(c, -OUT_, -168, OUT_, -150, "stone", 4.2); n = noise(c.h, c.w, 12, 6, 4); c.shade(c.box(CX0 - OUT_, CY0 - 168, CX0 + OUT_, CY0 - 150) & (n > .4), .6); c.shade(c.box(CX0 - OUT_, CY0 - 168, CX0 + OUT_, CY0 - 150) & (n < -.45), -.7); edge(c, -OUT_, -168, OUT_, -150)
    for a, b in ((-128, -86), (-80, -44), (-38, 38), (44, 80), (86, 128)): B(c, a, -164, b, -155, "stone", 3.3); c.shade(c.box(CX0 + a, CY0 - 164, CX0 + b, CY0 - 163), -1.1); c.shade(c.box(CX0 + a, CY0 - 156, CX0 + b, CY0 - 155), 1.4); c.shade(c.box(CX0 + a, CY0 - 164, CX0 + b, CY0 - 155) & (n > .3), .6)      # 顶梁上压出来的凹板，中间一块最长
    B(c, -OUT_ - 2, -171, OUT_ + 2, -167, "brass", 5); edge(c, -OUT_ - 2, -171, OUT_ + 2, -167); B(c, -OUT_, -152, OUT_, -149, "brass", 4)
    for s in (-1, 1):
        a, b = sorted((s * IN, s * OUT_)); B(c, a, -150, b, -DOOR, "stone", 4); edge(c, a, -150, b, -DOOR); B(c, a, -DOOR - 3, b, -DOOR, "brass", 4.6); e = s * IN - (s < 0); B(c, min(e, e + s), -150, max(e, e + s), -DOOR, "brass", 5.4)
        B(c, a + 3, -146, b - 3, -DOOR - 7, "stone", 3); c.shade(c.box(CX0 + a + 3, CY0 - 146, CX0 + b - 3, CY0 - 144), -1); c.shade(c.box(CX0 + a + 3, CY0 - DOOR - 8, CX0 + b - 3, CY0 - DOOR - 7), 1.3); B(c, a + 6, -132, b - 6, -128, "brass", 4.6)
        x = s * 84; B(c, x - 9, -178, x + 9, -170, "iron", 3.4); edge(c, x - 9, -178, x + 9, -170); B(c, x - 4, -183, x + 4, -178, "iron", 2.6)                                        # 导靴
    B(c, -34, -186, 34, -176, "iron", 3.6); edge(c, -34, -186, 34, -176); B(c, -24, -176, 24, -171, "iron", 2.4)
    for x in (-13, -5, 3, 11): B(c, x, -CY0, x + 2, -186, "iron", 3); c.shade(c.box(CX0 + x, 0, CX0 + x + 1, CY0 - 186), 1.8); B(c, x - 1, -190, x + 3, -185, "brass", 4.6)
    B(c, -OUT_, 0, OUT_, 2, "wood", 6.6); c.ny[CY0, CX0 - OUT_:CX0 + OUT_] = -1; B(c, -OUT_, 2, OUT_, 8, "wood", 4); grain(c, -OUT_, 2, OUT_, 8, 31, False); B(c, -OUT_, 8, OUT_, 10, "brass", 4.4); B(c, -OUT_, 10, OUT_, 18, "stone", 3.2); edge(c, -OUT_, 10, OUT_, 18)
    for x, w in ((-104, 7), (-72, 4), (-41, 9), (-12, 5), (28, 8), (63, 4), (97, 6)): B(c, x, 0, x + w, 1, "wood", 3.2); B(c, x + 1, 1, x + w - 1, 2, "wood", 2.4)                                # 箱子角在地板边上磕出来的坑
    for x in (-60, 60): B(c, x - 12, 18, x + 12, 23, "iron", 3); edge(c, x - 12, 18, x + 12, 23); [B(c, x - 7 + (i % 2) * 2, 23 + i * 3, x + 7 - (i % 2) * 2, 25 + i * 3, "iron", 4.4 - i * .3) for i in range(5)]
    B(c, -70, 18, 70, 21, "iron", 2.6); return c
def car_lamp(c, v):
    """顶灯：吊在一截铜管上，会跟着上下颠。v 是往下坠几格"""
    y = CY0 - 150; c.rect(CX0 + 11, y, CX0 + 13, y + 10 + v, "brass", 4); c.round(c.area([(CX0, y + 17 + v), (CX0 + 5, y + 9 + v), (CX0 + 19, y + 9 + v), (CX0 + 24, y + 17 + v)]), "stone", 4.6, 3); c.rect(CX0 - 1, y + 17 + v, CX0 + 26, y + 19 + v, "brass", 6); c.put(c.disc(CX0 + 12.5, y + 19 + v, 6, 5) & (c.Y > y + 19 + v), "lamp", 10.4, 0)
LEAF, NLEAF = 14, 8
def gate(c, x, y, s, f, m="stone"):
    """折门，从侧面看：八片铁板一节压一节。f=0 放到底，片和片之间漏着缝；f=1 全折到门头里去。s 往哪边鼓"""
    a = f * math.pi * .47; h = LEAF * math.cos(a); w = 7 * math.sin(a); t = y - DOOR; p = [(x + (s * w if i % 2 else 0), t + i * h) for i in range(NLEAF + 1)]
    for i in range(NLEAF):
        (x0, y0), (x1, y1) = p[i], p[i + 1]; b = c.area([(x0 - 2, y0), (x0 + 1, y0), (x1 + 1, y1 - 1), (x1 - 2, y1 - 1)]) | c.path([(x0 - 1, y0), (x1 - 1, y1 - 1)], 3); c.put(b, m, 4.6 - (i % 2) * 1.3 * min(1, f * 3)); c.nx[b] = -s * .7 if i % 2 else s * .3
        c.shade(c.box(x0 - 3, y0, x0 + 3, y0 + 1) & b, -1.8)
    if f < .12: c.shade(c.box(x - 3, t, x + 2, y) & (c.m > 0), .0); c.rect(x - 2, t, x + 1, y, m, 4.2); c.rect(x - 2 if s > 0 else x, t, x - 1 if s > 0 else x + 1, y, m, 6)      # 关严了就是一整条，片和片的接头只暗一点
    if f < .12: [c.shade(c.box(x - 2, round(t + i * LEAF), x + 1, round(t + i * LEAF) + 1), -.9) for i in range(1, NLEAF)]
    c.rect(x - 3, round(p[-1][1]) - 2, x + 3, round(p[-1][1]), "brass", 5.4)
class Slit(Light):
    """从折门缝里漏进来的光。关着的时候只有三片百叶漏光，折上去的那一截整个放光"""
    f = 0.; gx = gy = 0.
    def at(s, X, Y_):
        e, ux, uy = super().at(X, Y_); t = (s.gx - s.x) / np.where(np.abs(X - s.x) < 1, 1, X - s.x); g = s.y + (Y_ - s.y) * t; d = s.gy - g; h = LEAF * math.cos(s.f * math.pi * .47); hole = (d > 0) & (d < DOOR); shut = d > DOOR - NLEAF * h; n = (DOOR - d) / h; i = np.floor(n); slot = np.abs(n % 1 - .5) < np.select([i == 1, i == 4, i == 6], [.42, .22, .5], 0.)          # 八片里只有三片带百叶，宽窄不一，免得漏成一排梳子
        return e * np.where(hole & (~shut | (slot & (s.f < .5))), 1., .0) * (t > 0) * (t < 1), ux, uy
# ———— 井
def z_wall(): return round((Y.BOTTOM - Y.TOP) * Y.RATE["井壁"]) + 330
def shaft_wall():
    """井的后壁。绿砖、奶白瓷砖一段段换，检修灯左右错着，一盏照一小片；越靠中间越暗，好让管子和轿厢出来"""
    H_ = z_wall(); W_ = 2 * Y.SHAFT + 24; c = K(W_, H_); r = rng(77); y = 0; i = 0
    while y < H_:
        h = int(r.integers(150, 260)); slabs(c, 0, y, W_, min(H_, y + h), 2.2 if i % 2 else 2.6, 46, 25, 60 + i, "tile" if i % 2 else "stone", 0, (0, -.2), .6); y += h; i += 1
        if y < H_: mould(c, 0, W_, y - 7, [(2, 3.8, 0), (5, 2.8, 0), (2, 2, 0)], "stone", 6)
    for q in range(60, H_, 210): stain(c, 40 + (q * 7) % 330, q, 60, 4, q, -.7, ("tile", "stone"))
    for x in (26, W_ - 26):                                                # 墙上的线管，一段段卡住
        c.rect(x - 2, 0, x + 2, H_, "iron", 2.2); c.shade(c.box(x - 2, 0, x - 1, H_), 1.4); [c.rect(x - 4, q, x + 4, q + 4, "iron", 3.4) for q in range(40, H_, 128)]
    out = np.zeros((H_, W_), bool); L = []
    for i, q in enumerate(range(70, H_, 165)): x = 48 if i % 2 else W_ - 48; L.append(Light(x, q + 7, 1.5, 26, 13, "a")); c.rect(x - 5, q - 6, x + 6, q - 2, "iron", 3.6); c.put(c.disc(x + .5, q + 2, 4, 5), "lamp", 10, 0); [c.rect(x + a, q - 3, x + a + 1, q + 8, "iron", 2.6, .3) for a in (-5, 0, 5)]; c.rect(x - 5, q + 7, x + 6, q + 8, "iron", 3)
    for a in range(0, H_, 300):                                            # 灯只管附近，分段打，快
        s = slice(max(0, a - 0), min(H_, a + 300)); g = K(W_, s.stop - s.start)
        for n in ("m", "l", "q", "a", "nx", "ny", "k", "j", "cx", "cy"): setattr(g, n, getattr(c, n)[s].copy())
        light(g, [q for q in L if s.start - 170 < q.y < s.stop + 170] + [Light(W_ / 2, a + 150, .34, 70, 40, "q")], .5, 1.1, .6)
        for n in ("l", "q", "a"): getattr(c, n)[s] = getattr(g, n)
    return c.image()
PW = 130; PX = PW // 2
def pipe():
    """接收管：两根铜包铁的立边夹着玻璃，一圈圈铁箍。返回（里头、外头），人从中间掉。到底下往左拐进接收大厅"""
    H_ = round((Y.PIPE[1] - Y.TOP) * Y.RATE["管"]) + 250; a, b = K(PW, H_), K(PW, H_); r = rng(5); R = 46
    u = (a.X - PX) / R; a.put(np.abs(u) < 1, "warp", 1.9 - np.round(np.abs(u) * 4) / 4 * 1.3, 0)
    for i in range(26): x = int(PX + r.uniform(-.8, .8) * R); y = 0; L = int(r.integers(60, 220)); y = int(r.integers(0, H_)); a.shade(a.box(x, y, x + int(r.integers(1, 4)), y + L), .8)                            # 里头一直往下淌的光丝
    for s in (-1, 1): x = PX + s * (R + 3); b.rect(x - 4, 0, x + 4, H_, "iron", 3); b.rect(x - 4, 0, x - 2, H_, "iron", 4.4); b.rect(x - 1, 0, x + 1, H_, "brass", 4)
    for i, y in enumerate(range(30, H_, 88)):
        ring(b, PX, y, 2 * R + 22, 9, "iron", 3.8); b.rect(PX - R - 11, y, PX + R + 11, y + 1, "brass", 5.6); b.rect(PX - R - 11, y + 8, PX + R + 11, y + 9, "brass", 2.6); [b.rect(PX + q, y + 3, PX + q + 3, y + 6, "brass", 5) for q in (-49, -21, 14, 47)]
    light(b, [Light(PX, H_ / 2, .5, 50, 24, "q", None, 1, 0)], .4, 1.2, .5) if 0 else None
    q = b.m > 0; b.q[q & (np.abs(b.X - PX) < R + 2)] += .34; g = np.array(b.image())
    for x, w, k in ((PX - 33, 7, 26), (PX - 23, 2, 18), (PX + 28, 3, 16)): m = (np.arange(PW) >= x) & (np.arange(PW) < x + w); e = np.zeros((H_, PW), bool); e[:, m] = True; e &= g[..., 3] == 0; g[e] = (178, 226, 208, k)                                  # 玻璃上的两道反光
    # 拐弯：铁弯头，往左穿墙出去
    y0 = round((Y.PIPE[1] - Y.TOP) * Y.RATE["管"]); W_ = Y.SHAFT + PX; e = K(W_, 150); X = Y.SHAFT; o = (e.disc(X - 62, -6, 118, 122) & ~e.disc(X - 62, -6, 14, 18) & (e.X > X - 62) & (e.Y > -6)) | e.box(0, 12, X - 60, 117); d = np.where(e.X > X - 62, (np.hypot(e.X - X + 62, e.Y + 6) - 66) / 53, (e.Y - 64.5) / 53); e.put(o, "iron", 4.6 - np.round(np.abs(d) * 4) / 4 * 1.2 - np.round(np.clip(d, -1, 1) * 3) / 3 * .8)
    arc = e.X > X - 62; rr = np.hypot(e.X - X + 62, e.Y + 6); an = np.arctan2(e.Y + 6, e.X - X + 62); k = 5.2 - np.round(np.abs(d) * 4) / 4 * 2 - np.round(np.clip(d, -1, 1) * 2) / 2 * .6
    for t in (.04, .8, 1.56): w = o & arc & (np.abs(an - t) * rr < 3.4); e.put(w, "brass", k); w = o & arc & (np.abs(an - t - .001) * rr >= 3.4) & (np.abs(an - t - .001) * rr < 5); e.shade(w, -1)       # 法兰：三道，粗细一样
    for x in (96, 20): w = o & e.box(x, 0, x + 7, 130); e.put(w, "brass", k); e.shade(o & e.box(x + 7, 0, x + 9, 130), -1)
    w = o & (np.abs(d + .35) < .06); e.shade(w, 1.4, "iron"); e.q[o] = .16                                 # 弯面上顺着走的一道高光
    n = noise(150, W_, 14, 9, 3); e.shade(o & (n > .4), .6); e.shade(o & (n < -.4), -.6); a.m[y0 + 4:] = 0; g[y0 + 4:] = 0; return a.image(), Image.fromarray(g), e.image(), y0
def weight():
    """配重：铁框里码着一摞铁块，缺了一块拿砖头顶着"""
    c = K(40, 124); [(c.rect(x, 0, x + 1, 30, "iron", 4), c.rect(x + 1, 0, x + 2, 30, "iron", 2)) for x in (16, 23)]; c.rect(5, 26, 35, 32, "iron", 4); c.rect(5, 26, 8, 120, "iron", 3.8); c.rect(32, 26, 35, 120, "iron", 3)
    n = noise(124, 40, 7, 5, 4); y = 38
    for h, m, l, d in ((21, "iron", 3.4, 0), (16, "iron", 3, 1), (11, "leather", 3, -1), (28, "iron", 3.2, 0)):      # 四块，厚薄不一；第三块是拿木头垫的
        b = c.box(8 + d, y, 32 + d, y + h - 1); c.put(b, m, l); c.shade(b & (n > .3), .5); c.shade(b & (n < -.35), -.6); c.shade(c.box(8 + d, y, 32 + d, y + 1), 1.3); c.shade(c.box(8 + d, y + h - 2, 32 + d, y + h - 1), -1.1); c.shade(c.box(29 + d, y, 32 + d, y + h - 1), -.7); y += h
    c.round(c.disc(20, 24, 6, 6), "iron", 3.6, 2); c.put(c.disc(20, 24, 1.6, 1.6), "brass", 5)
    c.rect(5, 114, 35, 120, "iron", 4.4); light(c, [Light(20, 10, .7, 60, 30, "a")], .4, 1, .3); return c.image()
def rails():
    """导轨：两根工字铁，灯照到的地方亮一道"""
    H_ = round((Y.BOTTOM - Y.TOP) * Y.RATE["管"]) + 330; c = K(2 * Y.SHAFT, H_)
    for x in (82, 2 * Y.SHAFT - 82): c.rect(x - 4, 0, x + 4, H_, "iron", 2.4); c.rect(x - 1, 0, x + 1, H_, "iron", 6); c.rect(x + 1, 0, x + 2, H_, "iron", 1); [(c.rect(x - 9, y, x + 9, y + 6, "iron", 3.4), c.rect(x - 9, y, x + 9, y + 1, "iron", 5)) for y in range(54, H_, 176)]
    return c.image()
