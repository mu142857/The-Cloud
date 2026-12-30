import math, numpy as np
from pathlib import Path
from PIL import Image
from .kit import K, rng, M
from .parts import *
from . import city, folk, goods
ROOT = Path(__file__).resolve().parents[3]
def crowd(c, who):
    for kind, x, y, step, face, lit, warm in who: o = folk.person(kind, step, face, lit, warm); c.over(o, x - 48, y - 98)
def hero(im, x, y, flip=False, k=1.0):
    h = Image.open(ROOT / "planets/art/hero/hero.png").convert("RGBA").crop((0, 0, 80, 76)); h = h.transpose(0) if flip else h; im.alpha_composite(h, (x - 40, y - 58))
def footing(c, who, y):
    """脚下一小块影子"""
    for w in who: c.shade(c.area([(w[1] - 11, y), (w[1] + 12, y), (w[1] + 17, y + 3), (w[1] - 6, y + 3)]), -1.6)

def dusk(c, d, keep=()):
    """入夜：石头、人、木头整体沉下去，灯和金子留着"""
    a = c.m == M["stone"]; c.l[a] = 5 + (c.l[a] - 5) * 1.3 - d                 # 受光面更亮、背光面往午夜蓝走
    c.shade(np.ones((270, 480), bool), -d * .8, only=["wine", "wood", "cloth", "skin", "leaf"])
def foreground(c, a, d=3.4):
    """最近的一层：只剩大块的暗形和一道边光"""
    c.l[a] = np.clip(c.l[a] - d, 0, 5)
def near_tree(c, x, y, s):
    o = K(); topiary(o, x, y, 44, s); a = o.m > 0; o.l[a] = np.clip(o.l[a] * .36 - .2, 0, 3.2); c.over(o)
def low_city(c, x0, x1, y, G, s, lit=.7):
    """金楼两边矮下去的石头翼楼：露出上头的红楼"""
    stone(c, x0, y, x1, G, 4.4, 30, 20, s, (.4, -.3), vein=0); c.dim(x0, y, x0 + 2, G, .8)
    for q in range(x0 + 7, x1 - 9, 15) if G - y > 24 else ():
        frame(c, q, y + 12, q + 11, min(G, y + 44), 2, "copper", 4.6); g = c.box(q + 2, y + 14, q + 9, min(G, y + 44)); on = rng(q, y).random() < lit; c.put(g, "amber" if on else "glass", (5.4 if on else 3) + (yy - y - 14) / 30 * 2); c.shade(g & (yy < y + 17), -2); c.rect(q + 5, y + 14, q + 6, min(G, y + 44), "copper", 4); y + 46 < G and c.rect(q - 1, y + 44, q + 12, y + 46, "stone", 6.6)
    molding(c, x0, x1, y - 6, ((2, 7, 4), (2, 5, 2), (3, 5.6, 0)), cast=4); balustrade(c, x0, x1, y - 6, 11, step=6, post=40)

def plaza():
    G = 222; X = 300; c = city.district(80, 4, ((132, 26, .5), (176, 20, .75), (436, 22, .45), (474, 20, .8)), H=(18, 52), far=(-20, 18), mid=(0, 44), tower=(206, 392), clouds=((146, 30, 92, 15, 3, 1, .45, 1), (362, 17, 96, 17, 5, 1, .45, -1))); sky0 = c.m.copy(), c.l.copy()
    low_city(c, 118, 192, 158, G, 3); low_city(c, 408, 482, 158, G, 5)
    # 金楼
    shaft(c, X - 60, X + 61, -20, 26, 6, 4.4, 10, 24, 3, 2.6)
    molding(c, X - 64, X + 65, 26, ((3, 7, 3), (2, 5, 1), (3, 6, 0)), "gold", cast=3)
    shaft(c, X - 84, X + 85, 34, 66, 8, 4.8, 11, 30, 4, 2.4); molding(c, X - 85, X - 65, 32, ((2, 7.6, 2), (3, 5, 0)), "gold", cast=2); molding(c, X + 65, X + 86, 32, ((2, 7.6, 2), (3, 5, 0)), "gold", cast=2)
    for x in range(X - 79, X + 88, 20): sconce(c, x, 62, .6, False)
    coffer(c, X - 110, X + 111, 88, 192, 2, 5.2)
    for x in (X - 75, X - 15, X + 45): chandelier(c, x + 15, 112, 24, 2)
    for x in range(X - 105, X + 111, 15): c.rect(x, 88, x + 2, 192, "copper", 4.4); c.rect(x, 88, x + 1, 192, "copper", 7)
    for y in (106, 150): c.rect(X - 110, y, X + 111, y + 2, "copper", 4); c.rect(X - 110, y, X + 111, y + 1, "copper", 7)
    for x in range(X - 105, X + 100, 30): gleam(c, x + 7, 88, x + 30, 192, x, .9)
    c.dim(X - 110, 84, X + 111, 94, -2.4); c.dim(X - 110, 94, X + 111, 99, -1.2)
    for i in range(8): column(c, X - 105 + i * 30, 86, 192, 14, "gold", 4.6, True, "gold", .1, 0, True, 2.4)
    t = molding(c, X - 116, X + 117, 64, ((3, 8, 6), (2, 5.4, 4), (2, 7, 2)), "gold", cast=0); dentil(c, X - 116, X + 117, t, "gold", 6.4); c.rect(X - 116, t + 4, X + 117, 86, "gold", 4.6); c.rect(X - 116, 85, X + 117, 86, "gold", 8); c.rect(X - 116, t + 4, X + 117, t + 5, "gold", 3)
    for x in range(X - 104, X + 100, 26): c.rect(x, t + 7, x + 20, 83, "gold", 3.6); c.rect(x, 82, x + 20, 83, "gold", 7.4); c.rect(x, t + 7, x + 20, t + 8, "gold", 2.2)
    # 大台阶：淡蓝石，每级的棱吃到金光
    for i in range(7):
        y = 192 + i * 4.3; w = 118 + i * 5; c.rect(X - w, y, X + w, y + 5, "stone", 4.8 - i * .1, 0, 0); c.rect(X - w, y, X + w, y + 1, "stone", 8); c.rect(X - 104 - i * 3, y, X + 104 + i * 3, y + 1, "copper", 8.6 - i * .35); c.rect(X - 100 - i * 3, y + 1, X + 100 + i * 3, y + 2, "stone", 6.6); c.rect(X - w, y + 4, X + w, y + 5, "stone", 2.6)
    for s in (-1, 1): x = X + s * 126; stone(c, x - 9, 188, x + 9, G, 5, 18, 16, 3, vein=0); molding(c, x - 9, x + 9, 184, ((2, 8, 3), (2, 6, 1)), cast=3); urn(c, x, 184, .8)
    # 左边的银行：磨光石、两根大柱、铜框大玻璃
    stone(c, 0, 0, 118, G, 4.6, 44, 25, 7); c.dim(114, 0, 118, G, -1.8); c.dim(117, 0, 118, G, 0, 0, .7)
    frame(c, 28, 78, 90, G - 6, 4); coffer(c, 32, 82, 86, G - 6, 5, 5.8); chandelier(c, 59, 100, 26, 3)
    crowd(c, [("蛤蟆", 52, 206, 0, 1, "l", .5)]); goods.counter(c, 32, 86, G - 6, 22)
    for x in (45, 58, 72): c.rect(x, 82, x + 2, G - 6, "copper", 4); c.rect(x, 82, x + 1, G - 6, "copper", 7)
    c.rect(32, 148, 86, 151, "copper", 5); c.rect(32, 148, 86, 149, "copper", 8); gleam(c, 32, 82, 86, 148, 3, 1); gleam(c, 32, 151, 86, G - 6, 4, 1); c.dim(32, 82, 86, 87, -2); c.dim(32, 82, 35, G - 6, -1.6)
    for x in (12, 104): column(c, x, 62, G, 22, "stone", 5, True, "gold", .35)
    t = molding(c, 0, 118, 24, ((3, 7.6, 7), (3, 5.4, 4), (2, 7, 2)), cast=0); dentil(c, 0, 120, t, "stone", 6, 5, 3, 5); stone(c, 0, t + 5, 118, 62, 4.8, 60, 30, 9, (0, 0), vein=0); c.rect(0, 60, 119, 62, "gold", 7); c.rect(0, 61, 119, 62, "gold", 4); c.dim(0, t + 5, 118, t + 7, -1.6)
    text(c, "奥斯卡银行", 58, 43)
    dusk(c, 1.2); c.dim(0, 0, 118, 24, -.5, only="stone")
    gild(c, 124, 140, 194, G, 4.6); gild(c, 406, 140, 476, G, 4.6, side=-1); gild(c, 60, 20, 126, 62, 5.4); gild(c, 92, 62, 118, G, 5); rosy(c, 115, 62, 118, 170, -1, 5); rosy(c, 116, 62, 118, 140, -1, 6)
    # 喷泉
    pool = 62; c.rect(X - 7, 166, X + 7, 206, "stone", 4.6); c.rect(X - 7, 166, X - 3, 206, "stone", 7); c.rect(X + 3, 166, X + 7, 206, "stone", 2.6); water(c, X - 34, X - 10, 166, 206, 3, 5); water(c, X + 11, X + 35, 166, 206, 9, 5); water(c, X - 36, X - 22, 166, 207, 5); water(c, X + 22, X + 37, 166, 207, 6); c.rect(X - 4, 140, X + 4, 160, "stone", 5.2); c.rect(X - 4, 140, X - 2, 160, "stone", 7.4); water(c, X - 20, X - 9, 139, 160, 7); water(c, X + 9, X + 21, 139, 160, 8); bowl(c, X, 160, 38, 13, 4.8); bowl(c, X, 133, 21, 9, 4.8)
    for s in (-1, 1): c.line([(X, 119), (X + s * 5, 114), (X + s * 11, 118), (X + s * 15, 132)], "glass", 8.6, 2); c.line([(X, 118), (X + s * 5, 113), (X + s * 11, 117)], "glass", 11, 1)
    c.rect(X - 2, 110, X + 2, 133, "glass", 8.6); c.rect(X - 1, 108, X, 128, "glass", 11); urn(c, X, 133, .5)
    c.rect(X - pool + 4, 202, X + pool - 4, 209, "glass", 4.6)
    for i in range(18): r = rng(i, 5); x = X - pool + 6 + r.uniform(0, 104); c.rect(x, 203 + i % 5, x + r.uniform(5, 14), 204 + i % 5, "glass", r.uniform(6, 10.4))
    stone(c, X - pool, 208, X + pool, G, 4.8, 26, 14, 8, (.4, -.6), vein=0); molding(c, X - pool, X + pool, 206, ((2, 7.6, 4), (2, 5.6, 2)), cast=3); c.rect(X - pool, G - 3, X + pool, G - 1, "gold", 6)
    topiary(c, 452, G, 46, .9); lamppost(c, 196, G, 88); lamppost(c, 404, G, 88)
    who = [("鹭", 132, G, 3, 1, "r", .4), ("牛", 168, G, 0, 1, "r", .4), ("蜗牛", 382, G, 2, -1, "l", .4), ("蛾", 424, G, 3, -1, "l", .4), ("蛤蟆", 464, G, 0, -1, "l", .3)]
    crowd(c, who); floor(c, G, 1, 3.4); gild(c, 130, G, X, 270, 4, .5, "copper"); gild(c, X, G, 470, 270, 4, .5, "copper", -1); q = xx * .5 + (yy - G) * 2.2; c.shade(c.box(0, G + 2, 480, 270) & ((q % 97) < 20), .8); reflect(c, G, 45, 1, far=(c.m == sky0[0]) & (c.l == sky0[1])); wetglow(c, 116, 186, G, 262, 3); wetglow(c, 408, 484, G, 262, 8); footing(c, who, G)
    hedge(c, -14, 92, 249, 3, 1)
    im = c.image(); hero(im, 230, G); return im

def street():
    U, G, D = 56, 164, 256; c = city.district(48, 11, ((44, 20, .2), (158, 30, .5), (226, 14, .3), (318, 34, .8), (384, 22, .4), (470, 24, .4)), H=(14, 36), far=(-26, 2), mid=(-14, 30), clouds=((206, 17, 88, 9, 2, .7),), hz=.3); X = lambda k: np.arange(*k)
    # 对街：缺口里看见的蓝石楼和红楼
    low_city(c, 290, 404, 138, 200, 9, .15)
    # ---- 上一层：退进去的柱廊，后面是红的城
    for x in (18, 74, 130): column(c, x, -24, U, 14, "stone", 4.6, True, "gold", .5)
    # ---- 交易所
    stone(c, 0, U + 10, 178, G, 4.6, 42, 24, 21); c.dim(174, U + 10, 178, G, -1.6)
    for x0, x1 in ((26, 58), (120, 152)):
        frame(c, x0, U + 26, x1, G - 5, 3); coffer(c, x0 + 3, x1 - 3, U + 29, G - 5, x0, 5.6); chandelier(c, (x0 + x1) // 2, U + 44, 16, 2); c.rect((x0 + x1) // 2, U + 29, (x0 + x1) // 2 + 1, G - 5, "copper", 6); c.rect(x0 + 3, G - 42, x1 - 3, G - 40, "copper", 6); gleam(c, x0 + 3, U + 29, x1 - 3, G - 5, x0, 1.1); c.dim(x0 + 3, U + 29, x1 - 3, U + 33, -2)
    c.rect(66, U + 26, 112, G, "stone", 1.6); coffer(c, 68, 110, U + 28, G, 4, 5.4); chandelier(c, 89, U + 34, 22, 1); goods.revolve(c, 71, 107, G - 58, G)
    for x in (14, 66, 112, 164): column(c, x, U + 24, G, 14, "stone", 5, True, "gold", .4)
    c.rect(0, U + 10, 178, U + 24, "stone", 5); c.rect(0, U + 23, 178, U + 24, "gold", 6.6); frame(c, 16, U + 10, 162, U + 23, 2, "copper", 5); c.rect(18, U + 12, 160, U + 21, "wine", 1.2)
    for s, x, m, l in (("卡卡币", 40, "amber", 8.6), ("+12", 71, "gold", 6.8), ("金", 96, "amber", 8.6), ("-3", 112, "wine", 7.4), ("云", 136, "amber", 8.6), ("+5", 151, "gold", 6.8)): text(c, s, x, U + 10, m, l, 12, 0)
    # ---- 古董店
    stone(c, 178, U + 10, 290, G, 4.2, 38, 22, 23, vein=.2); c.dim(286, U + 10, 290, G, -1.6); c.dim(289, U + 10, 290, G, 0, .6)
    for x in (182, 278): pilaster(c, x, U + 14, G, 9, "wood", 4.4)
    c.rect(180, U + 14, 288, U + 28, "wood", 4); c.rect(180, U + 14, 288, U + 15, "wood", 7); c.rect(180, U + 27, 288, U + 28, "gold", 7); text(c, "老东西", 235, U + 15)
    frame(c, 193, U + 36, 276, G - 14, 3); a = c.box(196, U + 39, 273, G - 14); c.put(a, "wood", 4.4 + (yy - U - 39) / 56 * 1.6); [c.rect(x, U + 39, x + 1, G - 22, "wood", 3) for x in range(203, 273, 11)]; c.shade(a & c.area([(222, U + 39), (250, U + 39), (268, G - 14), (206, G - 14)]), 1.9, 0, .2); c.shade(a & c.area([(230, U + 39), (242, U + 39), (254, G - 14), (218, G - 14)]), 1.3, 0, .2); c.rect(196, G - 22, 273, G - 14, "wood", 5); c.rect(196, G - 22, 273, G - 21, "wood", 8)
    goods.picture(c, 226, U + 45, 24, 18, 3); goods.gclock(c, 212, G - 21, 50); goods.vase(c, 230, G - 21, 20, "stone", 6); goods.horn(c, 254, G - 21); goods.vase(c, 268, G - 21, 13, "wine", 5.4)
    goods.curtain(c, 196, 207, U + 39, G - 14, 0); goods.curtain(c, 264, 273, U + 39, G - 14, 1); goods.valance(c, 196, 273, U + 39, 7, 5); gleam(c, 196, U + 39, 273, G - 14, 9, .9)
    stone(c, 191, G - 12, 278, G, 4.6, 29, 12, 5, vein=0); awn = (190, 279, U + 29, 13); n = 9
    for i in range(n): w = (awn[1] - awn[0]) / n; x = awn[0] + i * w; m, l = ("wine", 5.6) if i % 2 == 0 else ("skin", 10); c.poly([(x, awn[2]), (x + w, awn[2]), (x + w, awn[2] + 9), (x, awn[2] + 9)], m, l); c.poly([(x, awn[2] + 9), (x + w, awn[2] + 9), (x + w * .8, awn[2] + 13), (x + w * .2, awn[2] + 13)], m, l - 1.6); c.rect(x, awn[2], x + w, awn[2] + 1, m, l + 1.8)
    c.dim(193, U + 42, 276, U + 46, -1.4)
    # ---- 右边：帽子店
    stone(c, 404, U + 10, 480, G, 4.4, 40, 24, 25, vein=.2); c.dim(404, U + 10, 407, G, 1.6, .5); frame(c, 414, U + 34, 490, G - 10, 3); a = c.box(417, U + 37, 480, G - 10); c.put(a, "amber", 4.4 + (yy - U - 37) / 60 * 2.6)
    for y in (U + 60, G - 32, G - 11): c.rect(417, y, 480, y + 2, "wood", 5); c.rect(417, y, 480, y + 1, "wood", 8); c.dim(417, y + 2, 480, y + 5, -1.6)
    for x, y, q, l, h in ((430, U + 60, "cloth", 2.6, 1), (454, U + 60, "wine", 4, 0), (474, U + 60, "cloth", 4.4, 1), (438, G - 32, "stone", 4, 0), (464, G - 32, "cloth", 2.6, 1), (430, G - 11, "wood", 5, 0), (452, G - 11, "cloth", 3, 1), (474, G - 11, "wine", 4, 1)): goods.tophat(c, x, y, .95, q, l, bool(h))
    gleam(c, 417, U + 37, 480, G - 10, 5, 1.1); c.rect(408, U + 12, 480, U + 28, "wood", 4); c.rect(408, U + 12, 480, U + 13, "wood", 7); c.rect(408, U + 27, 480, U + 28, "gold", 7); text(c, "帽子店", 446, U + 14)
    # ---- 上层的楼板和玻璃栏板
    who = [("蛤蟆", 98, U, 0, 1, "r", .2), ("蜗牛", 252, U, 0, 1, "r", .2)]; crowd(c, who); [topiary(c, x, U, 34, .72, "gold") for x in (172, 212, 452)]
    for x0, x1 in ((0, 296), (396, 480)): glassrail(c, x0, x1, U, 19, 37); molding(c, x0, x1, U, ((2, 8.4, 3), (4, 5.6, 1), (2, 7, 2), (2, 4.4, 0)), cast=5); c.rect(x0, U + 6, x1, U + 7, "gold", 7)
    # ---- 下一层：金库门厅
    L_ = G + 16; stone(c, 0, L_, 480, D, 3.8, 48, 26, 31, (-.5, .4), vein=.2)
    goods.vault(c, 72, D - 38, 36); goods.boxes(c, 124, L_ + 14, 7, 6, 13, 9, 3); c.rect(122, L_ + 68, 216, D, "stone", 3.4); c.rect(122, L_ + 68, 216, L_ + 69, "gold", 6)
    goods.grille(c, 242, 316, L_ + 14, D - 24); crowd(c, [("蛤蟆", 282, D - 10, 0, 1, "l", .4)]); goods.bars(c, 242, 316, L_ + 14, D - 26); goods.counter(c, 238, 320, D, 26); text(c, "卡卡币", 279, L_ + 1)
    frame(c, 400, L_ + 14, 470, D - 8, 3); a = c.box(403, L_ + 17, 467, D - 8); c.put(a, "amber", 4 + (yy - L_) / 60 * 2.6)
    for x, m in ((414, "wine"), (434, "stone"), (455, "gold")): goods.vase(c, x, D - 9, 30 if m != "stone" else 40, m, 5)
    goods.valance(c, 403, 467, L_ + 17, 9, 4); gleam(c, 403, L_ + 17, 467, D - 8, 3, 1.2)
    for x in (18, 226, 388, 476): column(c, x, L_, D, 16, "stone", 4.6, False, "gold", .1)
    for x in (128, 200, 352): c.rect(x, L_, x + 1, L_ + 6, "copper", 6); globe(c, x, L_ + 9, 4); c.lamp(x, L_ + 12, 36, 60, .9, .25)
    c.dim(0, L_, 480, L_ + 5, -1.8)
    # ---- 街面：磨光石的厚板，切口镶金
    floor(c, G, 5, 4, rows=(4, 5), wide=(40, 60), gold=(0,), y1=G + 11); c.rect(0, G + 11, 480, G + 16, "stone", 3); c.rect(0, G + 11, 480, G + 12, "gold", 7.4); c.rect(0, G + 15, 480, G + 16, "stone", 1)
    goods.escalator(c, 300, G, 396, U)
    crowd(c, [("鹭", 350, 109, 2, 1, "l", .2)]);
    dusk(c, 1.2); c.dim(0, G + 16, 480, 270, -.8)
    c.dim(404, U + 30, 480, G, -1.3, only=["amber", "wood"]); c.dim(26, U + 26, 58, G, -1.4, only="amber"); c.dim(120, U + 26, 152, G, -1.1, only="amber"); c.dim(403, L_ + 14, 467, D, -1.6, only="amber"); c.dim(240, L_ + 14, 316, D, -.7, only="amber")
    for x in (128, 200, 352): globe(c, x, L_ + 9, 4)
    who = [("牛", 40, G, 3, 1, "r", .3), ("蜗牛", 128, G, 2, -1, "l", .4), ("蛾", 386, G, 3, 1, "r", .4)]; low = [("蜗牛", 338, D, 0, -1, "l", .4), ("羊", 366, D, 0, -1, "l", .4), ("蛾", 180, D, 2, -1, "l", .3)]; crowd(c, who + low); footing(c, who, G)
    lamppost(c, 184, G, 78); lamppost(c, 410, G, 78)
    floor(c, D, 6, 3.4, rows=(5, 12), wide=(44, 70)); reflect(c, D, 11, 3, 2, 2.4, low=5.2); reflect(c, G, 10, 3, 2, 2.6, low=5.6)
    hedge(c, 424, 494, 259, 11, -1)
    im = c.image(); hero(im, 288, G); return im

def bridge():
    G = 196; c = city.district(88, 23, ((76, 22, .35), (128, 26, .7), (168, 18, .5), (246, 26, .95), (300, 16, .3)), H=(18, 56), far=(-20, 20), mid=(-8, 44), near=(66, 130), tower=(306, 480), tall=((178, 34, 58, 1.8, 77), (262, 66, 44, 2, 13)), clouds=((234, 34, 94, 17, 4, 1, .45, 1), (60, 54, 96, 10, 6, .6))); X = 392
    c.rect(238, 74, 266, 82, "amber", 7); [c.rect(x, 74, x + 1, 82, "hull", 2) for x in range(238, 267, 4)]; c.rect(236, 72, 268, 74, "hull", 3); c.rect(236, 82, 268, 85, "hull", 1); c.rect(236, 82, 268, 83, "hull", 3)
    # ---- 金楼中段：右边整整一片
    shaft(c, X - 66, 490, -10, 54, 7, 4.2, 11, 27, 41, 2.8); molding(c, X - 70, 490, 54, ((3, 8, 3), (3, 5.4, 1), (2, 7, 0)), "gold", cast=4)
    shaft(c, X - 84, 490, 62, G - 6, 8, 4.4, 12, 30, 43, 3.2)
    shaft(c, X - 96, 490, G + 14, 280, 8, 3, 13, 30, 47, 1.4, .3); c.dim(X - 96, G + 14, 490, G + 28, -1.6)
    for x in range(X - 60, 480, 20): sconce(c, x, 50, .6, False)
    # 大门：拱顶、铜框、里头的水晶灯
    a = c.disc(X - 22, G - 66, 34, 30) | c.box(X - 56, G - 66, X + 12, G); c.put(a, "gold", 7 - (xx - X + 56) / 68 * 3); a = c.disc(X - 22, G - 65, 30, 26) | c.box(X - 52, G - 65, X + 8, G); c.put(a, "gold", 3); b = c.disc(X - 22, G - 64, 27, 23) | c.box(X - 49, G - 64, X + 5, G); k = K(); coffer(k, X - 52, X + 8, G - 92, G, 3, 5.8); chandelier(k, X - 22, G - 72, 28, 3); k.m[~b] = 0; c.over(k)
    c.poly([(X - 27, G - 100), (X - 17, G - 100), (X - 19, G - 87), (X - 25, G - 87)], "gold", 7.4); c.poly([(X - 27, G - 100), (X - 24, G - 100), (X - 24, G - 87), (X - 25, G - 87)], "gold", 10); c.rect(X - 28, G - 102, X - 16, G - 99, "gold", 9)
    for x in (-34, -23, -11): c.rect(X + x, G - 64, X + x + 2, G, "copper", 4); c.rect(X + x, G - 64, X + x + 1, G, "copper", 7)
    c.rect(X - 49, G - 66, X + 5, G - 63, "copper", 5); c.rect(X - 49, G - 66, X + 5, G - 65, "copper", 8.6)
    for q in np.linspace(math.pi, 2 * math.pi, 7)[1:-1]: c.line([(X - 22, G - 65), (X - 22 + math.cos(q) * 26, G - 65 + math.sin(q) * 22)], "copper", 6, 1)
    gleam(c, X - 49, G - 63, X + 5, G, 3, 1); topiary(c, X - 74, G, 40, .8, "gold"); [(c.rect(x - 1, G - 52, x + 2, G - 46, "copper", 4), globe(c, x, G - 58, 4)) for x in (X - 62, X + 18)]
    # ---- 左边的蓝石楼，连廊从它肚子里出来
    stone(c, 0, 0, 52, 270, 4.8, 36, 25, 51, (.4, -.5)); c.dim(49, 0, 52, 270, -1.4); c.dim(51, 0, 52, 270, 0, .7)
    for y in (28, 236): molding(c, 0, 52, y, ((2, 7.6, 5), (3, 5.4, 3), (2, 7, 1)), cast=5)
    pilaster(c, 4, 40, 230, 9, "stone", 5); pilaster(c, 38, 40, 230, 9, "stone", 5)
    frame(c, 16, 62, 36, 178, 3); coffer(c, 19, 33, 65, 175, 3, 5.2); chandelier(c, 26, 84, 12, 2); c.rect(26, 65, 27, 175, "copper", 6)
    for y in (100, 138): c.rect(19, y, 33, y + 2, "copper", 6)
    gleam(c, 19, 65, 33, 175, 2, 1.2); molding(c, 14, 38, 178, ((2, 8, 2), (3, 5, 0)), cast=4); c.dim(19, 65, 33, 69, -2)
    c.dim(X + 16, 0, 480, G, -1.5, only="amber"); c.dim(X - 70, 0, 480, 54, -1, only=["amber", "gold"]); c.dim(X - 84, 60, X - 58, 180, -1.3, only="amber")
    for x in (X - 9 + 45, X + 67): banner(c, x, 72, 128, 13, "wine", 4.4)
    dusk(c, 1.1); c.dim(52, 116, 298, G, -.8, only="amber")
    c.shade(c.box(X - 100, 120, X - 50, G), 1.6, 0, .15, "leaf")
    # ---- 连廊
    w = [("鹭", 109, G, 2, 1, "r", .2), ("蜗牛", 233, G, 2, -1, "r", .5), ("蛤蟆", 194, G, 0, 1, "r", .4)]; glassway(c, 46, 300, G, 80, 42)
    for x in (88, 172, 256): c.rect(x + 1, G - 74, x + 2, G - 58, "copper", 6); globe(c, x + 1, G - 53, 4)
    c.rect(54, G, 300, G + 2, "wine", 6.4); c.rect(54, G, 300, G + 1, "wine", 8); c.rect(54, G + 2, 300, G + 3, "gold", 7.6)
    crowd(c, w); hero_at = 151
    gild(c, 150, G + 2, 302, G + 9, 5); gild(c, 10, 0, 60, 60, 5.6)
    # ---- 金楼的大阳台：连廊到这里敞开
    molding(c, 298, 490, G, ((3, 8.4, 4), (3, 6, 2), (3, 4.6, 0), (2, 7.6, 2), (5, 4.4, -2)), "gold", cast=7)
    for x in range(308, 480, 28): c.poly([(x, G + 11), (x + 9, G + 11), (x + 7, G + 19), (x + 3, G + 25), (x, G + 25)], "gold", 5.4); c.poly([(x, G + 11), (x + 3, G + 11), (x + 2, G + 25), (x, G + 25)], "gold", 8)
    crowd(c, [("牛", 428, G, 0, -1, "l", .6), ("蛾", 463, G, 2, -1, "l", .6)]); balustrade(c, 300, 480, G, 15, "gold", 5.4, 7, 56)
    hedge(c, -14, 74, 246, 5, 1)
    im = c.image(); hero(im, hero_at, G); return im
ALL = {"一_广场": plaza, "二_商业街": street, "三_连廊": bridge}
