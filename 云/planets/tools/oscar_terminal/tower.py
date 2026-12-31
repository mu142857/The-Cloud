"""塔里固定的东西和一帧怎么拼。世界坐标见 layout.py。
从后往前：井壁 .80 → 接收管、导轨、配重 .92 → 轿厢、各层、人 1.0 → 门边的近柱 1.25。横着竖着都只乘这一个数。
管子里掉下来的人、配重、轿厢各有各的速度：那是它们自己在动，不算视差。"""
import math, numpy as np
from PIL import Image
from functools import lru_cache
from .kit import *
from .parts import *
from .things import bag
from . import layout as Y, lift as A, folk, folk2, hero as HE, shot1 as S1, shot2 as S2
G, S_ = 141, Y.SCREEN; R = Y.RATE; F = Y.FLOORS; PIPE_X = -46; WEIGHT_X = -173
_n = ("m", "l", "q", "a", "nx", "ny", "k", "j", "t", "cx", "cy")
def dup(c):
    o = K.__new__(K); o.w, o.h, o.X, o.Y = c.w, c.h, c.X, c.Y
    for n in _n: setattr(o, n, getattr(c, n).copy())
    return o
def lit(c, x, y, L, *k, **kw):
    """c 摆在屏幕 (x, y)，用屏幕坐标的灯打光"""
    c.cx += x; c.cy += y; light(c, L, *k, **kw); c.cx -= x; c.cy -= y; return c
class Inside(Light):
    """只照得到门这一侧。side=0：轿厢里；±1：那一层的电梯间里"""
    side = 0; ox = 0.
    def at(s, X, Y_): e, u, v = super().at(X, Y_); d = X - s.ox; return e * (np.abs(d) < G if not s.side else d * s.side >= G), u, v
# ———— 每层的电梯间：同一扇门、同一块指针盘，四周各长各的
AW, AH, AF = 96, 196, 150                                                  # 画布；楼面在第 150 行。画的时候一律门在右边，右边的层再翻过来
def wainscot(c, y, m="stone", l=3): slabs(c, 4, y, 89, AF, l, 40, 24, 5, m); mould(c, 4, 89, y - 4, [(2, 4.2, 0), (3, 3.2, 0)], m, 3)
def number(c, f, x, y):
    """楼层号：黑铁牌、骨白的大字，每笔 4 格粗"""
    c.rect(x, y, x + 20, y + 28, "iron", 1.4); c.rect(x, y, x + 20, y + 1, "brass", 5.4); c.rect(x, y + 27, x + 20, y + 28, "brass", 3.2)
    for q in GLYPH[f]: c.rect(x + 4 + q[0], y + 4 + q[1], x + 4 + q[2], y + 4 + q[3], "bone", 7.2, .4)
GLYPH = {1: ((5, 0, 8, 20), (2, 2, 5, 5), (2, 17, 11, 20)), 2: ((0, 0, 12, 3), (9, 0, 12, 11), (0, 8, 12, 11), (0, 8, 3, 20), (0, 17, 12, 20)), 3: ((0, 0, 12, 3), (9, 0, 12, 20), (3, 8, 12, 11), (0, 17, 12, 20)), 4: ((0, 0, 3, 12), (0, 9, 12, 12), (8, 0, 11, 20)), 5: ((0, 0, 12, 3), (0, 0, 3, 11), (0, 8, 12, 11), (9, 8, 12, 20), (0, 17, 12, 20)), 6: ((0, 0, 12, 3), (0, 0, 3, 20), (0, 8, 12, 11), (9, 8, 12, 20), (0, 17, 12, 20))}
def alcove(f):
    c = K(AW, AH); T = lambda l, a, b, **k: tiles(c, 4, a, 89, b, l, seed=f * 9, fall=(-.5, .1), **k)
    if f == 6: T(3.7, 12, AF); wainscot(c, 122, l=2.4)
    if f == 5: T(3.6, 12, 60); c.rect(4, 56, 89, AF, "wood", 3); [(c.rect(x, 56, x + 1, AF, "wood", 1.8), c.rect(x + 1, 56, x + 2, AF, "wood", 3.8)) for x in (22, 43, 61, 78)]; c.rect(4, 54, 89, 58, "wood", 4.6); c.ny[54, 4:89] = -1; n = noise(AH, AW, 4, 40, 3); c.shade(n > .4, .6, "wood"); c.shade(n < -.4, -.6, "wood")
    if f == 4: T(4.3, 12, AF); c.rect(4, 83, 89, 91, "stone", 3.8); wainscot(c, 126, l=2.6)
    if f == 3: slabs(c, 4, 12, 89, AF, 3.2, 42, 34, 12); c.rect(4, 48, 89, 51, "brass", 4.6); c.rect(4, 124, 89, 126, "brass", 4.2)
    if f == 2: T(4.1, 12, AF); c.rect(4, 58, 89, 66, "stone", 4.2); wainscot(c, 122, l=3)
    if f == 1: slabs(c, 4, 12, 89, AF, 2.8, 48, 30, 3); tiles(c, 4, 76, 89, 96, 4.4, 15, 10, 4); mould(c, 4, 89, 74, [(2, 4.4, 0)], "brass", 2)
    for i in range(1, 9): c.shade(c.box(4, 12, 89, 12 + i * 2), -.18)
    # 指针盘、楼层号、呼叫钮
    q = AF - 98; A.dial_face(c, 62, q, 13); number(c, f, 25, AF - 116)
    c.rect(66, AF - 58, 78, AF - 36, "brass", 4.4); c.shade(c.box(66, AF - 58, 78, AF - 57), 1.4); c.shade(c.box(66, AF - 37, 78, AF - 36), -1.4); c.put(c.disc(72, AF - 51, 3, 3), "iron", 1, .3); c.put(c.disc(72, AF - 43, 3, 3), "iron", 1, .3); c.put(c.disc(72, AF - 51, 2.2, 2.2), "bone", 5, .4); c.put(c.disc(72, AF - 43, 2.2, 2.2), "bone", 5, .4)
    # 门洞四周，每层不一样
    if f in (2, 4): column(c, 12, 12, AF, 13, 3.2 if f == 2 else 2.8, cap=False, band=(46,))
    if f == 3: c.rect(6, 12, 19, AF, "stone", 3.8); c.shade(c.box(6, 12, 7, AF), 1); c.shade(c.box(18, 12, 19, AF), -1.4); [c.rect(6, y, 19, y + 2, "brass", 4.6) for y in (30, 92, 140)]
    if f == 5: c.rect(6, 12, 17, AF, "wood", 4.2); c.shade(c.box(6, 12, 7, AF), 1); c.shade(c.box(16, 12, 17, AF), -1.4)
    if f == 6: c.rect(8, 12, 12, AF, "brass", 4); c.shade(c.box(8, 12, 9, AF), 1.4)
    if f == 1: c.put(c.box(4, 12, 24, 50) & ~c.disc(24, 50, 20, 34), "stone", 4.2); c.shade(c.box(4, 12, 24, 13), .8)
    # 顶板、门头箱、楼板。剖开的断面压暗，只有边上一道铜
    c.rect(20, 0, 91, 12, "stone", 2.4); n = noise(AH, AW, 11, 5, f); c.shade(c.box(20, 0, 91, 12) & (n > .35), .6); c.shade(c.box(20, 0, 91, 12) & (n < -.35), -.6); c.rect(20, 0, 92, 2, "stone", 4.4); c.rect(20, 11, 91, 13, "brass", 3.8); c.rect(4, 0, 20, 13, "stone", 2.2)
    c.rect(81, 13, 92, AF - A.DOOR + 1, "stone", 3.6); c.shade(c.box(81, 13, 82, AF - A.DOOR), 1); c.rect(81, AF - A.DOOR, 92, AF - A.DOOR + 3, "brass", 4.4)
    c.rect(0, AF, 92, AF + 2, "stone", 4.6); c.ny[AF:AF + 2, 0:92] = -1; c.rect(0, AF + 2, 92, AF + 3, "brass", 4.8); slabs(c, 0, AF + 3, 90, AF + 15, 2, 46, 12, f); c.rect(84, AF, 92, AF + 3, "brass", 5.6); c.rect(0, AF + 15, 90, AF + 17, "stone", 1.2); c.rect(4, AF + 17, 20, AH, "stone", 2)
    for x, d in ((28, 26), (66, 12)):                                      # 楼板底下的铁牛腿，长短不一，都接回墙里
        c.rect(20, AF + 17, x, AF + 21, "iron", 3); c.line([(20, AF + 17 + d), (x, AF + 20)], "iron", 2.6, 3)
    if F[f]["side"] > 0:
        c.flip()
        number(c, f, AW - 45, AF - 116)                                    # 字不能反，翻过来以后重写
    return c
alcove = lru_cache(None)(alcove)
def alcove_x(f): return -230 if F[f]["side"] < 0 else 230 - AW             # 画布左边在世界哪一列
def dial_at(f): return (62 if F[f]["side"] < 0 else AW - 62), AF - 98
@lru_cache(None)
def strip(side):
    """井壁那道剖面（210 到 226）和它外头的 14 格。厅从旁边过的时候露一条"""
    H_ = Y.BOTTOM - Y.TOP + 60; c = K(30, H_); c.rect(0, 0, 30, H_, "night", 2); n = noise(H_, 30, 9, 14, 3 + side); c.shade(n > .3, .7); c.shade(n < -.3, -.7)
    for y in range(0, H_, 1):
        if y % 31 == 0: h = 31; r = rng(y, side); c.rect(0, y, 16, y + h, "stone", 2.2 + r.uniform(-.4, .4)); c.shade(c.box(0, y, 16, y + 1), .8); c.shade(c.box(0, y + h - 1, 16, y + h), -.9); r.random() < .5 and c.shade(c.box(int(r.integers(5, 12)), y, 16, y + h), -.5)
    c.rect(0, 0, 2, H_, "stone", 4.2); c.rect(15, 0, 16, H_, "brass", 2.8)
    for f, d in F.items():
        if d["side"] != side: continue
        a, b = d["y"] - d["h"] - Y.TOP, d["y"] - Y.TOP; m, l = ("stone", 3) if f in (1, 3) else ("tile", 3.6); (slabs if m == "stone" else tiles)(c, 16, max(0, a), 30, b, l, 40 if m == "stone" else 15, 30 if m == "stone" else 10, f * 7); c.rect(16, max(0, a - 6), 30, max(0, a), "stone", 3.4); c.rect(16, b, 30, b + 2, "stone", 4.6); c.rect(16, b + 2, 30, b + 3, "brass", 4.8); c.rect(16, b + 3, 30, b + 14, "stone", 2)
        t, p = d["glow"]
        for y in range(max(0, a), b, 1): e = p * .7 / (1 + ((b - 70 - y) / 90) ** 2); c.l[y, 16:30] += round(e * 2) / 2 * 1.6; (c.a if t == "a" else c.q)[y, 16:30] = min(.7, e * .5)
    if side < 0: c.flip()
    return c.image()
@lru_cache(None)
def post(f):
    """门边的近柱：半人多高的一根铸铁柱，顶上一颗铜球，自己立在地上。主角跨门槛的时候它正好从前头过去，挡一下"""
    c = K(30, 130); X = 15; m = "wood" if f == 5 else "stone"; column(c, X, 16, 116, 12, 2.4, m, cap=False, base=False, band=(26, 84)); ring(c, X, 13, 16, 4, "brass", 4); c.round(c.disc(X, 8, 5.4, 5.4), "brass", 4.4, 3); ring(c, X, 106, 18, 4, m, 2.8); ring(c, X, 110, 22, 6, m, 2.4); light(c, [Light(X + (70 if F[f]["side"] < 0 else -70), 20, 1.0, 60, 26, "a")], .1, 1.5, .4, .8); return c.image()
POST_FOOT = 104                                                            # 柱脚比楼面低 12 格：它离我们更近
WALLS = {}
def big():
    if not WALLS: WALLS.update(wall=A.shaft_wall(), rails=A.rails(), weight=A.weight()); WALLS["in"], WALLS["out"], WALLS["elbow"], WALLS["y0"] = A.pipe()
    return WALLS
@lru_cache(None)
def fallers(skip=()):
    """管子里掉的：人都是倒着的，行李各歪各的。按这个次序一直循环，间隔有长有短。skip：这一趟车里已经有的，不再从旁边掉一个一样的"""
    L = [Light(60, 170, 1.3, 90, 40, "q"), Light(60, -40, .5, 90, 40, "q")]; o = []; y = 0
    def b(m, l, k, a, sd, w=30, h=19): c = K(60, 60); bag(c, 30, 32, w, h, a, m, l, sd, k); light(c, [Light(30, 100, 1.3, 70, 30, "q")], .4, 1.3, .55); return c.image()
    def p(w, **k):
        w = "trio" if w in skip else w; c, _ = folk2.person(w, hang=True, **k); light(c, L, .4, 1.3, .5); return c.image()
    for im, dx, gap in ((b("leather", 4.8, "箱", .5, 1), -14, 80), (p("angler"), 4, 150), (b("red", 4.8, "箱", -.7, 2), 16, 54), (b("ochre", 4.8, "布", .3, 3), -8, 130), (p("cactus"), -6, 170), (b("teal", 4.6, "箱", 1.0, 6), 14, 90), (p("moth"), 6, 190), (b("cloth", 4.8, "箱", -.3, 4), -18, 48), (b("olive", 4.8, "布", .8, 5), 12, 120), (p("snail"), 2, 160)):
        o.append((im, dx, y)); y += gap
    return o, y
FALL_V = 330                                                               # 管子里的人每秒掉多少格（管子这一层自己的格）
def glow_gain(x0, w, h, X, Y_, k=1.0):
    """轿厢自己带着一圈光，照亮经过的井壁。一块块地暗下来"""
    x = (np.arange(w) + x0) // 7 * 7 + 3; y = np.arange(h) // 6 * 6 + 3; d = np.hypot((x[None] - X) / 150, (y[:, None] - Y_) / 118); return np.floor(np.clip(1.25 - d, 0, 1) * 6 + .5) / 6 * k
HOLE = [(3, 6, 5, 255)]                                                    # 底色。查接缝的时候换成洋红，哪儿漏了一眼看见
def shaft(cx, cy, cab, wy, t, skip=()):
    """井里头那一片，返回 480×270。cab：轿厢地板在屏幕第几行（None 就是没有）"""
    o = big(); im = Image.new("RGBA", (480, 270), HOLE[0]); p = lambda i, x, y: HE.paste(im, i, x, y); r = R["井壁"]; q = R["管"]
    p(o["wall"], 240 - o["wall"].width // 2 - round(cx * r), S_ - 60 - round((cy - Y.TOP) * r)); py = S_ - round((cy - Y.TOP) * q); px = 240 - round(cx * q); p(o["rails"], px - Y.SHAFT, py)
    a = px + PIPE_X; p(o["in"], a - A.PX, py); fl, tot = fallers(skip)
    for im_, dx, y in fl:
        base = (y + FALL_V * t) % tot
        for n in range(-1, 5):
            Yp = round(base + n * tot); sy = py + Yp
            if -130 < sy < 280 and Yp < o["y0"] - 20: HE.paste(im, im_, a + dx - im_.width // 2, sy)
    p(o["out"], a - A.PX, py); p(o["elbow"], a + 4 - Y.SHAFT, py + o["y0"])
    wy_ = S_ + round((wy - cy) * q); x = px + WEIGHT_X - 20
    if -140 < wy_ - 100: d = np.array(im); [d.__setitem__((slice(0, max(0, wy_ - 100)), slice(max(0, x + u), max(0, x + u + 1))), (*c, 255)) for u, c in ((16, (107, 116, 108)), (17, (39, 46, 45)), (23, (107, 116, 108)), (24, (39, 46, 45)))]; im = Image.fromarray(d)
    p = lambda i, x, y: HE.paste(im, i, x, y); p(o["weight"], x, wy_ - 100)
    if cab is not None:
        d = np.array(im).astype(float); g = glow_gain(0, 480, 270, 240 - cx, cab - 80, .52)[..., None]; g[:, max(0, a - 48):max(0, a + 48)] *= .3; d[..., :3] = np.clip(d[..., :3] * (1 + g * np.array([.85, .7, .42])) + g * np.array([12, 9, 3]), 0, 255); im = Image.fromarray(d.astype(np.uint8))
    return im
def beyond(cx, cy, f, people=True):
    """厅：接收大厅、候车厅有整间的画，贴在门左边"""
    im = Image.new("RGBA", (480, 270)); y = S_ + F[f]["y"] - cy
    if f == 2: h = S1.hall(None, people, 1.0, False); HE.paste(im, h, 240 - 226 - S1.W1 - cx, y - S1.FL)
    if f == 4:
        c = 226 + S2.WIDE + cx - 240 + S2.OX; o = S2.layers(None, people)
        if y == S_: [HE.paste(im, o[n], S2.off(k, c), 0) for n, k in (("天", "天"), ("城", "城"))]
        x = np.arange(480) >= S2.off("墙", c) + S2.WIDE; d = np.array(im); d[:, x] = 0; im = Image.fromarray(d); HE.paste(im, o["墙"], S2.off("墙", c), y - S2.FL2); y == S_ and HE.paste(im, o["反光"], S2.off("墙", c), 0)
    return im
