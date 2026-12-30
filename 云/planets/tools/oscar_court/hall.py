"""候审长廊：一条横着的长路。灯是投币的，亮一阵就灭；等的人凑在还亮着的灯底下。画 600 宽，定调图取其中一屏。"""
import math, numpy as np
from PIL import Image
from .look import *
from . import people as P
from . import stone as S
from oscar_terminal import hero as HE
FL, WIDE, HOME = 226, 600, 40
PIL = [30, 170, 310, 450, 590]; BAY = [100, 240, 380, 520]
def lamps(): return [Light(116, 86, 2.7, 50, 28, "a", 1.12, .05, 10), Light(396, 96, 1.7, 44, 28, "a", 1.1, .04, 8)]
def shelves():
    """墙洞后头的卷宗库：架子一层一层上去，看不到顶。整层比墙退得远"""
    c = K(WIDE, 270); c.rect(0, 0, WIDE, 270, "night", .8); r = rng(5)
    for y in range(6, 130, 21):
        x = 0
        while x < WIDE:
            w = int(r.integers(3, 8)); h = int(r.integers(10, 17))
            if r.random() < .12: x += int(r.integers(4, 12)); continue
            m = ("bone", "hide", "olive", "teal", "bone")[int(r.integers(5))]; c.rect(x, y + 18 - h, x + w, y + 18, m, .9 + r.uniform(-.4, .5) + y / 130); c.shade(c.box(x + w - 1, y + 18 - h, x + w, y + 18), -.7)
            if r.random() < .4: c.rect(x + 1, y + 21 - h, x + w - 1, y + 23 - h, "bone", 2)
            x += w
        c.rect(0, y + 18, WIDE, y + 21, "wood", 1.4 + y / 120); c.shade(c.box(0, y + 20, WIDE, y + 21), -1)
    for x in range(20, WIDE, 88): c.rect(x, 0, x + 4, 270, "wood", 1.2)
    for a in (205, 217): c.rect(a, 0, a + 2, 140, "wood", 2.2)
    for y in range(4, 140, 9): c.rect(205, y, 219, y + 1, "wood", 2.3)
    light(c, [Light(116, 60, .7, 60, 40, "a"), Light(396, 60, .4, 60, 40, "a")], .4, 1, .2); return c
def wall(L):
    """大墙面抹过灰，只在洞口边、柱脚和凳子上头露几片石头"""
    c = K(WIDE, 270); S.face(c, 0, 0, WIDE, FL, 2.1, 4, 44, .3, (-.55, .1))
    for i, p in enumerate(([(46, 118), (62, 118), (70, 128), (62, 142), (50, 150), (44, 146)], [(186, 150), (200, 146), (214, 158), (226, 180), (184, 180)], [(276, 119), (298, 119), (298, 160), (290, 168), (284, 150), (272, 134)], [(326, 146), (338, 140), (350, 156), (366, 164), (372, 180), (324, 180)], [(412, 119), (438, 119), (438, 150), (428, 144), (420, 132)], [(466, 152), (480, 148), (492, 164), (500, 180), (464, 180)])): S.rubble(c, S.patch(c, p, i), 20 + i, 19, 11)
    S.damp(c, 0, WIDE, FL, 62, 7)
    S.ghost(c, 258, 124, 288, 143, 3); S.crack(c, [(352, 118), (356, 134), (350, 147), (357, 163), (354, 178)], 5, ((2, (341, 156)),)); S.seep(c, 354, 120, 58, 6, 6); S.crack(c, [(216, 118), (212, 131), (217, 142)], 8); S.seep(c, 78, 121, 34, 4, 9, .45); S.seep(c, 530, 121, 50, 5, 4)
    for i, x in enumerate(BAY):                                                                     # 墙洞：石过梁，两边凿出厚度，框是一块块不一样长的石料
        a, b = x - 43, x + 43; q = c.box(a - 6, 14, a, 114) | c.box(b, 14, b + 6, 114); c.put(q, "stone", 2.3); c.l[q] += (noise(270, WIDE, 9, 24, x) * .3)[q]; S.grain(c, q, x, .8); r = rng(x, 4)
        for s in (a - 6, b):
            y = 30 + int(r.integers(0, 12))
            while y < 106: c.l[y, s:s + 6] -= .6; c.l[y + 1, s:s + 6] += .3; y += int(r.integers(17, 34))
        S.ledge(c, a - 9, b + 9, 4, 12, 2.4, x); c.rect(a, 16, a + 5, 112, "stone", 1.1); c.rect(b - 5, 16, b, 112, "stone", 2.1); S.grain(c, c.box(a, 16, a + 5, 112) | c.box(b - 5, 16, b, 112), x + 1, .7); S.ledge(c, a - 8, b + 8, 112, 7, 3.0, x + 2, 6); c.m[c.box(a + 5, 16, b - 5, 112)] = 0
    for i, x in enumerate(PIL):
        S.pier(c, x, 0, FL, 15, 2.1, 50 + i, 6, 12, ((38, 111), (64,), (25, 96), (52, 124), (80,))[i]); S.seep(c, x + (4, -5, 6, -3, 2)[i], (0, 20, 0, 60, 10)[i], (70, 52, 96, 58, 60)[i], 4, x, .45)
    light(c, L, .5, 1.2, .3, cap=3.4); w = c.m == M["stone"]; c.l[w] = np.maximum(c.l[w], 1.2 - .3 * (c.Y[w] < 60)); S.soften(c); u = c.box(0, 209, WIDE, FL); c.l[u] = np.minimum(c.l[u] - .6, 1.4); return c
def bench(L):
    """一条长凳从头通到尾，没有断过。坐的人多的地方磨凹了"""
    c = K(WIDE, 270); c.rect(0, 178, WIDE, 200, "wood", 1.9); n = noise(270, WIDE, 30, 3, 6) * .6; b = c.box(0, 178, WIDE, 200); c.l[b] += n[b]; c.shade(c.box(0, 188, WIDE, 189), -1.4); c.ny[189, :] = -.6; c.rect(0, 176, WIDE, 179, "wood", 2.9); c.ny[176] = -1; c.rect(0, 200, WIDE, 203, "wood", .8)
    x = 0
    for x in range(WIDE): d = sum(1.6 * math.exp(-((x - q) / 13) ** 2) for q in (70, 142, 206, 262, 340, 372, 418)); y = 203 + round(d); c.rect(x, y, x + 1, 209, "wood", 3.4 + (d > .8) * .8); c.ny[y, x] = -1
    c.rect(0, 209, WIDE, 212, "wood", 1)
    for x in range(8, WIDE, 70): c.rect(x, 212, x + 9, FL, "stone", 1.5); c.rect(x - 2, FL - 3, x + 11, FL, "stone", 2); c.shade(c.box(x + 7, 212, x + 9, FL), -1); c.shade(c.box(x, 212, x + 9, 214), -1)
    light(c, L, .5, 1.3, .5); return c
def tree(L):
    """森林星那位抱来的一盆苗。等到今天，已经长到灯上头去了"""
    c = K(WIDE, 270); X = 136; f = lambda p: [(X + a, FL - b) for a, b in p]; r = rng(12)
    t = c.tube(f([(0, 16), (-2, 50), (4, 92), (-3, 132), (2, 170), (0, 232)]), 6.4, 3.6); c.round(t, "wood", 3.3, 4)
    for p, a, b in (([(1, 88), (8, 103), (18, 113), (30, 118)], 3.6, 1.2), ([(-1, 118), (-9, 135), (-20, 146), (-34, 150)], 3.6, 1.2), ([(0, 152), (8, 167), (20, 178), (36, 182)], 3.4, 1.2)): b_ = c.tube(f(p), a, b); c.round(b_ | t, "wood", 3.3, 4)
    for i in range(16): y = 22 + i * 11; c.shade(c.path(f([(-4 + i % 3 * 3, y), (-3 + i % 3 * 3, y + 9)])) & t, -1.4)
    for x, y, a, b, l in ((-30, 196, 22, 16, 3.6), (30, 200, 26, 17, 3.4), (0, 212, 30, 18, 3.6), (-38, 158, 17, 11, 4.2), (36, 184, 18, 11, 4), (33, 122, 13, 8, 4.6), (-8, 186, 24, 13, 4.4)):
        q = np.zeros((270, WIDE), bool)
        for k in range(20): u, v = r.uniform(-1, 1), r.uniform(-1, 1); q |= c.disc(X + x + u * a * .8, FL - y + v * b * .7, r.uniform(4, 7), r.uniform(3, 5))
        c.round(q, "moss", l - .9, 5)
        for k in range(int(a * 1.7)):                                                                 # 一片一片的叶子，下沿一片一片垂着
            u, v = r.uniform(-1, 1), r.uniform(-1, 1); s = c.blob([(X + x + u * a - 3, FL - y + v * b), (X + x + u * a, FL - y + v * b - 2), (X + x + u * a + 3, FL - y + v * b), (X + x + u * a, FL - y + v * b + 4)]); c.shade(s & q, r.choice((-.8, .7, 1.1)))
    c.round(c.area(f([(-15, 24), (15, 24), (12, 0), (-12, 0)])), "rust", 3.4, 4); c.round(c.box(X - 17, FL - 29, X + 17, FL - 22), "rust", 4, 2); c.shade(c.path(f([(4, 22), (7, 14), (4, 8), (8, 0)])), -2); [c.round(c.tube(f(p), 2, 1.2), "wood", 4.4, 1) for p in ([(3, 28), (9, 30.5), (14, 28), (16, 20), (14, 10), (18, 1)], [(-4, 28), (-11, 30.5), (-18, 28), (-19, 18), (-17, 8), (-23, 1)])]     # 盆早就撑裂了，根爬出来
    for x, y in ((-34, 1), (-48, 0), (26, 1), (44, 0), (-70, 25), (-22, 25)): c.put(c.blob(f([(x - 3, y), (x, y + 2), (x + 3, y), (x, y - 1)])), "moss", 4.6)
    light(c, L, .3, 1.35, .3, cap=3.2); k = c.m == M["wood"]; c.l[k] = np.maximum(c.l[k], 1.5); return c      # 枝子背光那面最暗到这儿，枝根不出黑点
def marks(c, x, L):
    """壁柱上一道一道的身高：小跳鼠从那么矮，量到现在"""
    for i, (y, w) in enumerate(((9, 9), (13, 7), (18, 10), (22, 8), (27, 11), (30, 7), (36, 10), (41, 9), (47, 12))): c.rect(x - 6, FL - 18 - y, x - 6 + w, FL - 17 - y, "bone", 5.4 - (i < 4) * .8, .6)
def scarf(c, L):
    """蟾蜍织的那条，从坐下织到今天，顺着长凳一路铺到黑里去"""
    for x in range(168, 366):
        y = 201 + round(1.4 * math.sin(x / 17) + (1.6 if 196 < x < 280 else 0)); c.rect(x, y, x + 1, y + 6, "red", 2.9 + (x // 7 % 2) * .7, .9)
        if 226 < x < 240: c.rect(x, y + 6, x + 1, y + 16 + (x % 3 == 0) * 2, "red", 2.4, .9)
def draw(R="甲", people=True, hx=262, cam=HOME):
    L = lamps(); RR = SCHEME[R]; s = shelves(); im = Image.new("RGBA", (WIDE, 270), (0, 0, 0, 255)); q = s.image(RR); im.paste(q, (0, 0)); w = wall(L); g = K(WIDE, 270); marks(g, 450, L)
    for i, x in enumerate(PIL): g.rect(x - 14, 138, x + 14, 152, "bone", 3.4); g.rect(x - 14, 151, x + 14, 152, "bone", 2); [g.rect(x + u, 139, x + u + 1, 140, "rust", 3) for u in (-13, 12)]; words(g, f"{41 + i:03d}", x + 1, 137, "iron", .4, 14, 1, .3, "m", 0)
    for x, v, on in ((116, .4, 1), (256, 0, 0), (396, .8, 1), (536, 0, 0)): meter(g, x - 32, 134, v, on); g.rect(x - 32, 119, x - 31, 132, "iron", 2.4)
    light(g, L, .5, 1.2, .35); w.over(g); w.over(bench(L))
    if people:
        t = K(WIDE, 270); scarf(t, L); light(t, L, .5, 1.2, .4); w.over(t)
        person(w, P.who("mossling", sit=(4, 9)), 78, 211, L); person(w, P.sprite(P.sleeper, True), 236, 204, L, .5); person(w, P.sprite(P.toad, True), 352, FL, L)
        person(w, P.who("trio", True), 408, FL, L); person(w, P.sprite(P.baby, up=True), 440, FL, L); person(w, P.sprite(P.files, n=8, seed=5), 44, FL, L, .4)
    w.over(tree(L)); l = K(WIDE, 270)
    for x, y, on in ((116, 86, 1), (256, 90, 0), (396, 96, 1), (536, 92, 0)): shade_lamp(l, x, y, on)
    light(l, [], .3, 1, .3); f = K(WIDE, 270); floor(f, FL, 3, 1.7); f.cy[:] = np.minimum(f.cy, FL + 6); light(f, L, .4, 1.1, .3, cap=1.5); w.over(f); w.over(l); q = S.image(w, RR); im.alpha_composite(q)
    col = (150, 150, 118) if R == "甲" else (120, 132, 168); im = cone(im, 116.5, 89, FL, 12, 62, col, .17); im = cone(im, 396.5, 99, FL, 12, 54, col, .11)
    if hx: hero(im, HE.stand(hx, FL, True), L + [Light(hx, 40, .5, 90, 60, "a")], R, .72)
    im = wetfloor(im, FL, .2, [(116, 5, .9), (128, 2, .6), (396, 4, .55), (384, 2, .4)], (1, 1, .84) if R == "甲" else (.8, .88, 1.1)); n = K(WIDE, 270)
    for x0, x1, y in (): n.round(n.area([(x0, y + 3), (x0 + 3, y), (x1 - 2, y + 1), (x1, y + 5), (x1 - 1, 271), (x0, 271)]), "wood", .9, 3); [n.shade(n.box(x0, q, x1, q + 1), -.5) for q in range(y + 7, 270, 7)]
    for i, (a, b, h) in enumerate(((-8, 48, 11), (-10, 43, 9), (-6, 52, 12), (-12, 40, 9), (-9, 46, 10))):                  # 最前面一摞卷宗，镜头擦着它过去
        y = 270 - sum((11, 9, 12, 9, 10)[:i + 1]); q = n.area([(cam + a, y + 1), (cam + b - 3, y), (cam + b, y + 3), (cam + b, y + h - 2), (cam + b - 3, y + h), (cam + a, y + h)]); n.round(q, "wood", 1.1, 3); n.rect(cam + a, y + 3, cam + b - 3 - i % 2, y + h - 2, "bone", .35); n.ny[y, cam:cam + b - 3] = -1; n.rect(cam + 26 + i, y, cam + 29 + i, y + h, "wood", 1.7); n.put(n.blob([(cam + b - 9, y + h - 3), (cam + b + 3, y + h - 1), (cam + b + 2, y + h + 4), (cam + b - 8, y + h + 2)]), "bone", .9) if i in (1, 3) else None
    n.rect(cam + 466, 0, cam + 480, 270, "stone", .7); n.rect(cam + 466, 0, cam + 468, 270, "stone", 1.7); [n.shade(n.box(cam + 466, y, cam + 480, y + 1), -.6) for y in (40, 88, 137, 190, 244)]; light(n, [Light(396, 96, 1, 44, 24, "a")], .05, .8, .3, .7); im.alpha_composite(n.image(RR)); return im.crop((cam, 0, cam + 480, 270)).convert("RGB")
