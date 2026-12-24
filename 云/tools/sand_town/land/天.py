"""sky 480×270 不动；plain 640×540，左右接得上，镜头走 1 它走 .12。很平很空：几道叠着的低土坎，越远越淡，一棵树，别的什么都没有。"""
from 浮雕 import *
AIR = np.array(from_lch(.880, .034, 62)[:3], float); far = lambda c, t: tuple((np.array(from_lch(*c)[:3], float) * (1 - t) + AIR * t).round().astype(int))
def fill(im, m, c): im[m] = (*c, 255)
def sky():
    Y, X = np.mgrid[0:270, 0:480].astype(float); im = np.zeros((270, 480, 4), np.uint8); t = Y / 205 + .020 * fnoise(X, Y * 3, 130, 60, 5); R = [(.790, .046, 236), (.812, .043, 232), (.834, .039, 227), (.855, .031, 222), (.874, .020, 218), (.890, .013, 70), (.902, .027, 72), (.910, .038, 78)]; lv = np.clip(np.floor(t * len(R)), 0, 7).astype(int)
    for i, c in enumerate(R): fill(im, lv == i, from_lch(*c)[:3])
    for cx, cy, w, h in ((74, 38, 96, 12), (138, 46, 58, 7), (296, 24, 74, 7), (404, 62, 92, 11), (452, 69, 46, 6), (232, 84, 66, 5), (28, 98, 52, 4), (352, 112, 88, 4)):      # 扁云，底平顶鼓，越靠近地平线越扁
        dx = (X - cx) / w; top = h * np.clip(1 - np.abs(dx) ** 2.2, 0, 1) * (.72 + .30 * wave(X + cx, 15, 3) + .18 * wave(X + cx, 6, 4)); bot = 1.8 * np.clip(1 - dx ** 2, 0, 1) + .8 * wave(X, 11, 6); d = cy - Y; m = (np.abs(dx) < 1) & (d < top) & (d > -bot) & (top > 1); f = np.clip((cy - 60) / 60, 0, 1); body = d + 2.2 * wave(X + d * 2, 10, 8) > top * .34
        fill(im, m, from_lch(.864 + .012 * f, .024, 330 + 60 * f)[:3]); fill(im, m & body, from_lch(.905, .018, 60)[:3]); fill(im, m & body & (d > top - 2.4 - .8 * wave(X, 6, 9)), from_lch(.940, .020, 82)[:3])
    out_png(im, 'sky')
def plain():
    W = 640; Y, X = np.mgrid[0:GH, 0:W].astype(float); im = np.zeros((GH, W, 4), np.uint8); w_ = lambda cell, s: wave(X, cell, s, wrap=int(W / cell))
    bn = lambda cu, cv, s, yy: fnoise(X, yy + 200, cu, cv, s, wrap=W // cu)
    B = ((146, 1.2, .78, 160), (151, 1.6, .69, 128), (158, 2.2, .61, 160), (170, 2.6, .54, 128), (190, 3.2, .47, 160), (222, 4., .41, 128), (268, 5, .35, 160), (326, 6, .30, 128))
    for i, (y0, a, t, cell) in enumerate(B):
        e = y0 + a * w_(cell, 3 + i) + a * .35 * w_(cell / 4, 13 + i); m = Y > e; L_, C_, h_ = .675 - .006 * i, .070 + .001 * i, 47 - .8 * i; fill(im, m, far((L_, C_, h_), t)); d = Y - e; s = 7 + 5 * i
        n = bn(80, s, 31 + i, d) + .35 * bn(40, s * .45, 41 + i, d) + .12 * bn(20, 4, 47 + i, d); fill(im, m & (n > .42), far((L_ + .026, C_ - .004, h_ + 5), t)); fill(im, m & (n < -.52), far((L_ - .022, C_, h_ - 4), t)); fill(im, m & (n < -.80), far((L_ - .040, C_, h_ - 6), t))
        fill(im, m & (d < 1.1 + .22 * i + .4 * w_(20, 5)), far((L_ + .058, C_ - .010, h_ + 10), t)); fill(im, m & (d >= 1.1 + .22 * i + .4 * w_(20, 5)) & (d < 2.2 + .6 * i + .8 * w_(20, 6)) & (w_(64, 61 + i) > -.2), far((L_ + .022, C_ - .004, h_ + 4), t))
        if i >= 4:                                      # 近一点的土坎底下：一道道冲出来的小沟，高低不齐，挨着坎边
            cut = (np.mod(X + 5 * w_(40, 71 + i), 640) % (23 + 4 * i) < 1.2 + .3 * i) & (d > 2 + .5 * i) & (d < (5 + 2.2 * i) * (.6 + .5 * w_(20, 81 + i))) & (w_(80, 91 + i) > .05); fill(im, m & cut, far((L_ - .035, C_, h_ - 6), t))
    def tree(cx, y0, k, t):                             # 远远的一棵树：几团叶子，一根歪干
        fill(im, (np.abs(X - cx - .1 * (y0 - Y)) < .8 * k) & (Y < y0 + 1) & (Y > y0 - 9 * k), far((.50, .04, 40), t))
        for bx, by, rx, ry in ((0, -12, 8, 4.4), (-5, -10, 5, 3), (6, -9.4, 5, 2.8)): q = np.hypot((X - cx - bx * k) / (rx * k), (Y - y0 - by * k) / (ry * k)) + .22 * wave(X * 1.3 + Y, 3, 4); fill(im, q < 1, far((.56, .055, 104), t)); fill(im, (q < 1) & (X - cx - bx * k + (Y - y0 - by * k) * 1.6 < -1), far((.64, .055, 104), t))
    tree(420, 152, .9, .52); tree(148, 223, 1.7, .38); out_png(im, 'plain'); assert (im[400:, :, 3] == 255).all()
sky(); plain()
