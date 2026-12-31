"""三家的包里子，592×360（界面里按一半大小画，和 art/steal/bag_inside.png 一样大）。隔层就画在里子上，位置从 book.py 的 straps 来，撞上去会弹开。
古董店：铺草的木箱，两块搁板；帽子店：圆帽盒，两道硬纸板；俱乐部：大衣的缎子里袋，三道袋口。"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from oscar_shops import book
from oscar_shops.faces import Cv, R, shape, cord, fold, ring, RIM, DARK
W, H = 592, 360
WOOD = R("wood", 0, 6.4); STRAW = R("gold", 1, 7.6); WINE = R("wine", 0, 5.4); CARD = R("cloth", .6, 8); PAPER = R("cloth", 1, 7); WOOL = R("wood", 0, 4.6); SLATE = R("stone", 0, 6); BRASS = R("gold", 2, 9.4)
box = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def flat(c, q, z, col, tone=0, **o): m = c.mask(q, False); return c.paint(m, np.broadcast_to(z, m.shape).astype(float), col, tone=tone, **{"rim": None, "edge": 0, **o})
def deep(c, m, top=2.2, side=1.4):
    """越往里（上面）越暗，两边贴着包壁的地方也暗。分档，不是渐变"""
    d = np.maximum(0, 1 - (c.V - 14) / 110) * top + np.maximum(0, 1 - np.minimum(c.U - 14, W - 14 - c.U) / 60) * side; c.add(m, -np.floor(d + c.noise(40, 26, 9) * .2 + .3).astype(int))
def straps(who): return [((x - 92) * 2, (y - 84) * 2, (x - 92 + w) * 2, (y - 84 + h) * 2) for x, y, w, h in book.SHOPS[who]["steal"]["straps"]]
def shade(c, x0, y0, x1, y1, d=2): c.add(c.mask(box(x0, y0, x1, y1), False), -d)
def crate():
    c = Cv(W, H); X = [0, 92, 214, 302, 436, 524, W]; r = np.random.default_rng(3)
    for i, (a, b) in enumerate(zip(X, X[1:])):
        z = c.noise(4, 60, 20 + i) * .5 + c.noise(9, 90, 40 + i) * .8 - 5 * np.exp(-((c.U - a) / 2.2) ** 2) - 5 * np.exp(-((c.U - b) / 2.2) ** 2); flat(c, box(a, 0, b, H), z, WOOD, -2.9 + r.uniform(-.3, .3) + c.noise(16, 60, 60 + i) * .5)
    for x, y in ((150, 92), (372, 210), (478, 66)): z = 3 * np.exp(-((c.U - x) / 9) ** 2 - ((c.V - y) / 15) ** 2); m = c.mask(ring(x, y, 10, 17, 14)); c.add(m, -1); c.add(c.mask(ring(x, y, 5, 9, 10)), -1)      # 木节
    deep(c, c.rid >= 0)
    for x0, y0, x1, y1 in straps("antique"):                                                                    # 搁板：上沿一道亮，底下一片影子；顶着箱壁那头搭在木条上
        shade(c, x0, y1, x1, y1 + 12, 2); z = c.noise(60, 3, 8) * .6; m = flat(c, [(x0, y0 - 1), (x1, y0 + (1 if x0 else -1)), (x1, y1), (x0, y1 + (1 if x0 else -1))], z, R("wood", 1.6, 8), -.6 + c.noise(40, 5, 12) * .5); c.add(m & (c.V < y0 + 2.4), 2); c.add(m & (c.V > y1 - 3), -1)
        e = x1 if x0 < 20 else x0; s = -1 if x0 < 20 else 1; shape(c, [(e, y0 + 2), (e + s * 7, y0 + 2), (e + s * 7, y1), (e, y1)], R("wood", 1, 7), .5, -.4)
    def hay(x, y, w, n, seed, up=1.0):
        q = np.random.default_rng(seed)
        for k in range(n): a = x + q.uniform(-w, w); t = q.uniform(-1, 1); l = q.uniform(14, 34); h = q.uniform(2, 15) * up * (1 - .5 * abs(a - x) / w); cord(c, [(a, y + 2, 2), (a + t * l * .5, y - h, 1.7), (a + t * l, y - h * q.uniform(.2, 1.1), 1.1)], STRAW, -2.6 + q.uniform(-.6, 1.2) + k / n * 1.2)
    hay(80, 356, 92, 80, 1, 1.5); hay(510, 356, 92, 76, 2, 1.5); hay(296, 360, 150, 60, 7, .7)
    for i, (x0, y0, x1, y1) in enumerate(straps("antique")): hay((x0 + x1) / 2 + (60 if x0 else -60), y0, 84, 34, 11 + i, .8)
    for q in (box(0, 0, W, 13), box(0, 0, 13, H), box(W - 13, 0, W, H)): x0, y0 = q[0]; x1, y1 = q[2]; v = y1 - y0 > x1 - x0; m = flat(c, q, c.noise(3, 60, 5) * .6 if v else c.noise(60, 3, 5) * .6, R("wood", 1, 7.4), -.5); c.add(m & ((c.U > x1 - 3) if v else (c.V < y0 + 3)), 1); shade(c, x1, 13, x1 + 8, H, 1) if v and x0 == 0 else None
    shade(c, 13, 13, W - 13, 24, 1)
    for x in (6, W - 7):
        for y in (8, 120, 236, 348): shape(c, ring(x, y, 3.6, 3.6, 9), BRASS, .8, -1)
    return c
def hatbox():
    c = Cv(W, H); u = (c.U - W / 2) / (W / 2); z = 60 * np.sqrt(np.maximum(.02, 1 - (u * .96) ** 2)) + c.noise(5, 9, 6) * .25; flat(c, box(0, 0, W, H), z, SLATE, -2.6)
    k = np.floor(np.degrees(np.arcsin(np.clip(u * .97, -1, 1))) / 11.5).astype(int)                                      # 盒壁是圆的：糊的条纹纸越靠边越窄
    for i in range(-9, 9): c.paint(q := c.mask(box(0, 0, W, H), False) & (k == i), z, SLATE, tone=(-1.7 if i % 2 else -2.5), rim=None, edge=0)
    deep(c, c.rid >= 0, 2.4, 1); m = c.mask([(0, 0), (W, 0), (W, 60), (520, 34), (400, 20), (296, 16), (192, 20), (72, 34), (0, 60)]); c.paint(m, c.puff(m, .3, 2), WINE, tone=-.6 + c.noise(40, 4, 2) * .4, rim=None, edge=0); cord(c, [(0, 60, 2.6), (72, 34, 2.8), (192, 20, 3), (296, 16, 3), (400, 20, 3), (520, 34, 2.8), (W, 60, 2.6)], BRASS, -1.2)
    for n, q in enumerate((([(0, 306), (22, 288), (44, 300), (62, 284), (84, 308), (108, 300), (126, 322), (150, 316), (166, 338), (192, 336), (214, 354), (214, 362), (0, 362)]), ([(W, 296), (566, 280), (546, 300), (522, 290), (504, 310), (476, 302), (456, 326), (428, 322), (408, 342), (384, 340), (372, 354), (372, 362), (W, 362)]))):      # 垫的薄棉纸，揉过的
        m = c.mask(q); z = 15 * np.abs(c.noise(30, 22, 5 + n)) + 8 * np.abs(c.noise(14, 11, 8 + n)) + 3 * np.abs(c.noise(6, 5, 9)); c.paint(m, c.puff(m, .5, 4) - z, R("cloth", 2, 10.4), tone=-1.5, rim=R("cloth", 8, 10, 3), edge=0)
    for x0, y0, x1, y1 in straps("hats"):                                                                          # 硬纸板：下头撕得不齐，靠光的一边露白茬
        shade(c, x1, 20, x1 + 12, y1, 2); m = c.mask([(x0 - 1, 14), (x1 + 1, 14), (x1, y1 - 8), (x1 - 2, y1), (x0 + 5, y1 - 3), (x0, y1 - 9)], False); c.paint(m, c.noise(5, 30, 3) * .6, CARD, tone=-1.2 + c.noise(6, 40, 7) * .6, rim=None, edge=0); c.add(m & (c.U > x1 - 3), 2); c.add(m & (c.U < x0 + 2), -1)
    for q in (box(0, 0, 11, H), box(W - 11, 0, W, H)): x0 = q[0][0]; m = flat(c, q, c.noise(4, 50, 5) * .5, WINE, .2); c.add(m & (c.U > q[2][0] - 3), 1); shade(c, 11, 40, 20, H, 1) if x0 == 0 else None
    return c
def pocket():
    c = Cv(W, H); a = c.U * .62 + c.V * .78; b = c.U * .78 - c.V * .62; w = c.noise(120, 70, 4) * 26; z = 7 * np.sin((b + w) / 25) * (1 + .5 * c.noise(90, 90, 7)) + 3 * np.sin((b * 1.3 + a * .25 + w * 1.6) / 15 + 1) * np.clip(c.noise(70, 90, 8) + .4, 0, 1); flat(c, box(0, 0, W, H), z, R("wine", 0, 6.6), -1.7)      # 缎子：几道长褶，从袋口拖到袋底
    deep(c, c.rid >= 0, 2.2, 1.2)
    for i, (x0, y0, x1, y1) in enumerate(straps("club")):                                                              # 小插袋的袋口：一道滚边，下面鼓出来一块
        d = 52 if i < 2 else 44; q = [(x0, y0 + 4), (x1, y0 + 4), (x1 - (2 if x0 < 20 else 9), y1 + d * .7), (x1 - 26, y1 + d), (x0 + 26, y1 + d), (x0 + (2 if x1 > W - 20 else 9), y1 + d * .7)]; m = c.mask(q); c.add(c.mask([(x + 4, y + 6) for x, y in q]) & ~m, -1); c.paint(m, c.puff(m, .22, 4) + z * .35, R("wine", .4, 7), tone=-1.7, rim=None, edge=1)
        [fold(c, [(x, y1 + 5), (x + s * 5, y1 + 18), (x + s * 12, y1 + 28)], m, -1) for x, s in ((x0 + 34, 1), (x1 - 34, -1), ((x0 + x1) / 2 + 8, 1))]
        shade(c, x0, y1, x1, y1 + 5, 2); e = 1.4 * i; cord(c, [(x0 + 3, y0 + 4, 4.6), ((x0 + x1) / 2, y0 + 5 + e, 4.8), (x1 - 3, y0 + 4, 4.6)], R("gold", 0, 6.6), .2)
    for q, v in ((box(0, 0, W, 14), 0), (box(0, 0, 14, H), 1), (box(W - 14, 0, W, H), 1)): x1, y1 = q[2]; m = flat(c, q, c.noise(3, 3, 5) * .7, WOOL, .3 + c.noise(5, 5, 6) * .7); c.add(m & ((c.U > x1 - 3) if v else (c.V < 3)), 1)      # 大衣的呢子边
    cord(c, [(14, H, 2.6), (14, 26, 2.6), (26, 14, 2.6), (W - 26, 14, 2.6), (W - 14, 26, 2.6), (W - 14, H, 2.6)], R("gold", 0, 7), .2); shade(c, 18, 18, W - 18, 26, 1); return c
BAG = {"antique": crate, "hats": hatbox, "club": pocket}
if __name__ == "__main__":
    from PIL import Image; import os
    o = Image.new("RGB", (W * 3, H)); [o.paste(BAG[n]().out().convert("RGB"), (i * W, 0)) for i, n in enumerate(BAG)]; o.save(os.environ["S"] + "/bg.png")
