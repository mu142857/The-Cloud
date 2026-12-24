"""窑棚：焦叔守窑的地方，三根柱子撑一片旧瓦，没有墙。用房子那套画法画，再放进 lower。顶 3590～3760，y 764 能走；檐口 792。"""
from 窑库 import *; from 房库 import *
X0, W, WH, RH, BASE = 3590, 170, 64, 28, 856
def draw():
    b = Home('peng_', '窑棚', W, WH, RH); INDI = Mat(.50, .040, 275, .4)
    b.froof(tile(T_OLD.new(L=.655, C=.056, h=38), old=.25, gone=[(118, 20, 10, 7)], fresh=[(40, 12, 14, 8)]), e0=-8, e1=W + 8, r0=0, r1=W, seed=4, dep=1.)
    for x, w in ((6.5, 6), (88.5, 5), (164.5, 6)): b.post(x, Z0 + 4, -2, WH - 3, w, OAK.new(L=.50)); b.bbox(x - 5, x + 5.4, -2, 4.4, Z0, Z0 + 9, Mat(.60, .036, 52, .5, (5, 4)), b=1.4)      # 柱脚垫石
    b.bbox(-4, W + 4, WH - 8, WH - 3.4, Z0 + 1, Z0 + 6, OAK.new(L=.52)); b.rafters(b, WH - 5.6, Z0 - 7, 2., 14, W - 6, 15, 23, 5) if False else b.rafters(WH - 5.6, x0=14, x1=W - 6, lo=16, hi=24, seed=5)
    for x0, x1, y0, y1 in ((10, 21, 45, 56), (85, 74, 44, 56), (92, 103, 44, 56), (161, 150, 45, 56)): b.stay((x0, y0, Z0 + 3), (x1, y1, Z0 + 3), 2.4, OLD_)      # 斜撑
    # 左边挂一张旧草帘挡太阳，下沿卷了一截
    p = Pad(56, 40); X, Y = p.X, p.Y; m = (X > 3 + .7 * wave(Y, 5, 2)) & (X < 50 + .8 * wave(Y, 6, 3)) & (Y > 7 + 1.2 * wave(X, 9, 4) + .8 * wave(X, 2.4, 5)) & (Y < 37); p.put(m, STRAW_.new(L=.66, C=.058, h=76), np.round(1.1 * wave(X, 2.7, 6) + .5 * wave(Y, 7, 7) - .9 * (np.abs(np.mod(Y + .8 * wave(X, 13, 8), 12) - 5) < .8) - 1.1 * (Y > 34))); p.put((X > 2) & (X < 52) & (np.abs(Y - 7.4 - .5 * wave(X, 20, 3)) < 2.4), STRAW_.new(L=.68, C=.06), .8 - 1.8 * (Y < 6.6) + .5 * wave(X, 3, 9)); b.sprite(38, 23, Z0 + 9, p.spr())
    # 梁上挂的：水壶（垂到棚下的小火上过夜）、一串辣椒、他的外衣
    iron = Mat(.46, .014, 30, .3); p = Pad(16, 30); p.bar(8, 14, 8, 30, 1.2, iron); p.lathe(8, 0, [(0, 4), (2, 5.6), (6, 5.4), (9, 3)], iron.new(L=.44)); q = np.hypot(p.X - 8, (p.Y - 9) * 1.1); p.put((q > 4.6) & (q < 6) & (p.Y > 9), iron, .5); p.bar(12, 5, 15, 9, 1.8, iron); b.sprite(81, 29, Z0 - 2, p.spr())
    p = Pad(12, 26); p.bar(6, 2, 6, 25, 1., ROPE); r = np.random.default_rng(4)
    for y in np.arange(4, 20, 1.9): a = r.uniform(-1, 1); p.put(np.hypot((p.X - 6 - 2.4 * a) / 2., (p.Y - y) / 2.6) < 1, Mat(.51, .125, 32, 0), .8 - 1.6 * (p.X > 6 + 2.4 * a))
    b.sprite(103, 32, Z0 - 2, p.spr())
    b.sprite(143, 22, Z0 + 2, coat(INDI, 18, 29, 4).spr())
    # 靠着中间柱子的长火钩和灰耙；柱子上钉一块板，烧一天划一道
    b.stay((96, 1, Z0 + 1), (92, 54, Z0 + 1), 1.7, iron); b.stay((91, 54, Z0 + 1), (97, 55, Z0 + 1), 1.7, iron); b.stay((103, 1, Z0 - 1), (95, 47, Z0 - 1), 2., OLD_); b.bbox(98, 110, -.5, 3.4, Z0 - 2, Z0 + 1, OLD_.new(L=.52), b=.6)
    p = Pad(12, 13); p.put((p.X > 1) & (p.X < 11) & (p.Y > 1 + .4 * wave(p.X, 3, 1)) & (p.Y < 12), OLD_.new(L=.62), .5 * wave(p.X, 3, 2) - .7 * (p.Y < 2)); [p.dark((np.abs(p.X - x - .16 * (p.Y - 6)) < .55) & (p.Y > 4) & (p.Y < 9.6 - .6 * (i % 2)), -2.4) for i, x in enumerate((3.2, 5, 6.8, 8.4))]; b.sprite(88.6, 34, Z0 - 1, p.spr())
    im = b.nospeck(b.lit(set())); base = b.H - b.D; L = Image.new('RGBA', (BW, BH)); L.paste(Image.fromarray(im.astype(np.uint8)), (X0 - b.ox - BX, BASE - base - BY)); return L
