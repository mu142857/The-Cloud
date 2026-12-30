"""橱窗里和厅里的东西"""
import math, numpy as np
from .parts import *
from .fx import note
def vase(c, x, y, h, m="stone", l=5.5, w=None):
    w = w or h * .36; p = [(-.35, 1), (-.22, .9), (-.3, .8), (-.85, .62), (-1, .42), (-.7, .18), (-.42, .04), (-.5, 0)]; L_ = [(x + a * w, y - b * h) for a, b in p]; R_ = [(x - a * w, y - b * h) for a, b in p[::-1]]; a = c.area(L_ + R_); u = (xx + .5 - x) / w; c.put(a, m, l + np.select([u < -.55, u < -.2, u < .1, u < .5], [.6, 2.8, 1, -.6], -2)); c.rect(x - w * .4, y - h, x + w * .4 + 1, y - h + 1, m, l + 3); c.shade(a & (np.abs(yy - (y - h * .5)) < 1), 0, 0, .8); c.shade(a & (np.abs(yy - (y - h * .32)) < .6), -1.4)
def gclock(c, x, y, h=52):
    w = 8; c.rect(x - w, y - 5, x + w, y, "wood", 4); c.rect(x - w, y - 5, x + w, y - 4, "wood", 7); c.rect(x - 5, y - h * .66, x + 5, y - 5, "wood", 4.6); c.rect(x - 5, y - h * .66, x - 4, y - 5, "wood", 7.4); c.rect(x - 3, y - h * .6, x + 3, y - 9, "glass", 2.6); c.rect(x, y - h * .6, x + 1, y - 18, "gold", 7); c.oval(x + .5, y - 17, 2.6, 2.6, "gold", 9); c.rect(x - 7, y - h * .92, x + 7, y - h * .66, "wood", 5); c.rect(x - 7, y - h * .92, x - 6, y - h * .66, "wood", 8); c.poly([(x - 8, y - h * .92), (x, y - h), (x + 8, y - h * .92)], "wood", 6); c.oval(x + .5, y - h * .79, 5.4, 5.4, "gold", 7); c.oval(x + .5, y - h * .79, 4, 4, "cloth", 10); c.line([(x, y - h * .79 - 3), (x, y - h * .79), (x + 2, y - h * .79 + 1)], "cloth", 1)
def picture(c, x, y, w, h, seed=0):
    frame(c, x, y, x + w, y + h, 3, "gold", 6); a = c.box(x + 3, y + 3, x + w - 3, y + h - 3); c.put(a, "sky", 5 + (yy - y) / h * 4); r = rng(seed, 2)
    for m, k, l in (("glass", .5, 5), ("stone", .66, 3.6), ("leaf", .8, 3)): c.put(a & c.area([(x, y + h)] + [(x + w * i / 5, y + h * (k + r.uniform(-.13, .13))) for i in range(6)] + [(x + w, y + h)]), m, l)
    c.put(a & c.disc(x + w * .68, y + h * .36, 3, 3), "amber", 10)
def chair(c, x, y):
    c.poly([(x - 9, y - 30), (x + 7, y - 30), (x + 8, y - 14), (x - 9, y - 14)], "gold", 5.4); c.poly([(x - 7, y - 28), (x + 5, y - 28), (x + 6, y - 15), (x - 7, y - 15)], "wine", 4.6); c.poly([(x - 7, y - 28), (x - 3, y - 28), (x - 4, y - 15), (x - 7, y - 15)], "wine", 6.6); c.rect(x - 10, y - 15, x + 10, y - 10, "wine", 5.4); c.rect(x - 10, y - 15, x + 9, y - 14, "wine", 8); c.rect(x - 10, y - 10, x + 10, y - 8, "gold", 6.4)
    for q in (-9, 7): c.poly([(x + q, y - 8), (x + q + 3, y - 8), (x + q + (2 if q < 0 else 3), y), (x + q + (0 if q < 0 else 1), y)], "gold", 6 if q < 0 else 4)
def horn(c, x, y):
    """留声机"""
    c.rect(x - 9, y - 9, x + 9, y, "wood", 4.4); c.rect(x - 9, y - 9, x + 9, y - 8, "wood", 7.6); c.rect(x - 6, y - 6, x + 6, y - 5, "gold", 6); c.rect(x - 7, y - 11, x + 7, y - 9, "cloth", 1.4); c.line([(x + 6, y - 10), (x + 9, y - 16), (x + 4, y - 20)], "gold", 7, 2)
    c.poly([(x + 5, y - 21), (x + 1, y - 17), (x - 12, y - 20), (x - 15, y - 29), (x - 9, y - 37), (x - 1, y - 33)], "gold", 5.6); c.poly([(x - 15, y - 29), (x - 9, y - 37), (x - 6, y - 29), (x - 12, y - 20)], "gold", 3); c.line([(x - 12, y - 20), (x - 15, y - 29), (x - 9, y - 37)], "gold", 9.4); c.line([(x - 8, y - 35), (x - 1, y - 32), (x + 4, y - 21)], "gold", 8.4)
def tophat(c, x, y, s=1.0, m="cloth", l=3.4, tall=True):
    h = (13 if tall else 8) * s; w = 7 * s; c.poly([(x - w * 1.05, y - h), (x + w * 1.05, y - h), (x + w * .9, y - 2), (x - w * .9, y - 2)], m, l); c.poly([(x - w * .86, y - h), (x - w * .3, y - h), (x - w * .28, y - 2), (x - w * .7, y - 2)], m, l + 3); c.poly([(x + w * .4, y - h), (x + w * 1.05, y - h), (x + w * .9, y - 2), (x + w * .4, y - 2)], m, l - 1.4); c.rect(x - w * .9, y - 5, x + w * .9, y - 2, "wine", 5.4); c.rect(x - w * 1.6, y - 2, x + w * 1.6, y, m, l + .6); c.rect(x - w * 1.6, y - 2, x + w * .6, y - 1, m, l + 4)
def curtain(c, x0, x1, y0, y1, side=0, m="wine", l=4.4):
    """收在一边的绒帘：几道软褶、上头垂幔、金穗"""
    W = x1 - x0; t = (xx - x0) / W; v = l + np.select([(t % .34) < .08, (t % .34) < .18, (t % .34) < .27], [2.2, .6, -1], -2) - (yy - y0) / (y1 - y0) * .8; e = x1 if side == 0 else x0; b = x0 if side == 0 else x1; k = (y1 - y0); c.put(c.area([(b, y0), (e, y0), (b + (e - b) * .75, y0 + k * .4), (b + (e - b) * .38, y0 + k * .62), (b + (e - b) * .52, y1), (b, y1)]), m, v); q = b + (e - b) * .4; c.rect(min(b, q), y0 + k * .6, max(b, q), y0 + k * .6 + 2, "gold", 7.4)
def valance(c, x0, x1, y, h=8, n=5, m="wine", l=5):
    W = (x1 - x0) / n
    for i in range(n): x = x0 + i * W; c.poly([(x, y), (x + W, y), (x + W, y + h * .5), (x + W * .75, y + h), (x + W * .3, y + h), (x, y + h * .5)], m, l); c.poly([(x + W * .1, y), (x + W * .45, y), (x + W * .5, y + h * .8), (x + W * .3, y + h * .9)], m, l + 1.8); c.line([(x, y + h * .5), (x + W * .3, y + h), (x + W * .75, y + h), (x + W, y + h * .5)], "gold", 7)

def vault(c, x, y, r):
    """金库的大圆门：外圈铜环、一圈栓、钢蓝的门面、当中舵轮"""
    t = np.arctan2(yy + .5 - y, xx + .5 - x); d = np.hypot(xx + .5 - x, yy + .5 - y); lit = -np.cos(t - .8)                         # 左上亮
    q = np.floor(lit * 2.4 + .5) / 2.4
    for R, m, l, k in ((r, "stone", 3, 1.4), (r - 2, "copper", 5, 2.4), (r - 7, "copper", 3, -2.2), (r - 8, "stone", 5, 1.6), (r - 14, "stone", 3.6, -1.6), (r - 15, "stone", 5.2, 1)): c.put(d <= R, m, l + q * k)
    a = d <= r - 16; s = (xx - x) + (yy - y) * .7; c.shade(a & (s > -14) & (s < -4), 1.8); c.shade(a & (s > 0) & (s < 3), 1.4)
    for i in range(12): u = i * math.pi / 6; bx, by = x + math.cos(u) * (r - 4.6), y + math.sin(u) * (r - 4.6); c.rect(bx - 1, by - 1, bx + 2, by + 2, "gold", 5); c.rect(bx - 1, by - 1, bx + 1, by, "gold", 9)
    for i in range(6): u = i * math.pi / 3 + .26; w = r * .36; c.line([(x, y), (x + math.cos(u) * w, y + math.sin(u) * w)], "gold", 7.4 if i in (2, 3, 4) else 5, 2); c.oval(x + math.cos(u) * w + .5, y + math.sin(u) * w + .5, 2.2, 2.2, "gold", 8.6 if i in (2, 3, 4) else 6)
    c.put((d < r * .24) & (d > r * .15), "gold", 6 + q * 2.4); c.oval(x + .5, y + .5, r * .13, r * .13, "gold", 9)
def boxes(c, x0, y0, nx, ny, w=13, h=9, seed=0):
    """保管箱墙：每只都有框、锁眼和自己的反光；开着的一只透出里头"""
    r = rng(seed, x0); c.rect(x0 - 2, y0 - 2, x0 + nx * w + 1, y0 + ny * h + 1, "copper", 3)
    for i in range(nx):
        for j in range(ny):
            x, y = x0 + i * w, y0 + j * h; l = 4.2 + r.uniform(-.5, .5) + (1.6 if (i * w + j * h * 1.2) % 70 < 15 else 0); c.rect(x, y, x + w - 1, y + h - 1, "copper", l); c.rect(x, y, x + w - 1, y + 1, "copper", l + 2.2); c.rect(x, y, x + 1, y + h - 1, "copper", l + 1.2); c.rect(x + w - 2, y + 1, x + w - 1, y + h - 1, "copper", l - 1.6)
            if (i, j) in ((nx - 2, 1),): c.rect(x, y, x + w - 1, y + h - 1, "wood", .6); c.rect(x + 2, y + h - 4, x + w - 3, y + h - 1, "gold", 8); c.rect(x + 3, y + h - 5, x + 7, y + h - 4, "gold", 10)
            else: c.rect(x + w // 2 - 1, y + h // 2, x + w // 2 + 1, y + h // 2 + 1, "gold", 8.6)
def counter(c, x0, x1, y, h=26, m="wood"):
    """木柜台：台面石头的，前脸一格格镶板"""
    c.rect(x0, y - h, x1, y, m, 4); c.rect(x0 - 2, y - h - 3, x1 + 2, y - h, "stone", 7); c.rect(x0 - 2, y - h - 3, x1 + 2, y - h - 2, "stone", 9.6); c.dim(x0, y - h, x1, y - h + 2, -2)
    for x in range(int(x0) + 3, int(x1) - 12, 17): c.rect(x, y - h + 4, x + 13, y - 5, m, 3); c.rect(x, y - h + 4, x + 13, y - h + 5, m, 1.6); c.rect(x + 12, y - h + 4, x + 13, y - 5, m, 6); c.rect(x, y - 6, x + 13, y - 5, m, 6.4); c.shade(c.area([(x + 2, y - 6), (x + 6, y - 6), (x + 11, y - h + 5), (x + 7, y - h + 5)]), 1.2)
    c.rect(x0, y - 3, x1, y, "gold", 5.4); c.rect(x0, y - 3, x1, y - 2, "gold", 8)
def grille(c, x0, x1, y0, y1):
    """柜台上的铜栅：上头拱起来，竖条，中间一个小窗口"""
    frame(c, x0, y0, x1, y1, 2, "gold", 5.6); a = c.box(x0 + 2, y0 + 2, x1 - 2, y1); c.put(a, "amber", 6 + (yy - y0) / (y1 - y0) * 1.4)
def bars(c, x0, x1, y0, y1):
    for x in range(int(x0) + 3, int(x1) - 2, 4): c.rect(x, y0, x + 1, y1, "gold", 6.4)
    c.rect(x0, y0 + 5, x1, y0 + 6, "gold", 7.4)
def revolve(c, x0, x1, y0, y1):
    """旋转门：一只玻璃圆筒，当中的门扇，弧面的反光一条条竖着"""
    note("revolve", x0, y0, x1 - x0, y1 - y0); W = x1 - x0; u = (xx + .5 - x0) / W; a = c.box(x0, y0 + 8, x1, y1); c.put(a, "amber", 4.4 + np.select([u < .1, u < .24, u < .5, u < .8], [-2.4, 2.4, .4, -.8], -2.4) + (yy - y0) / (y1 - y0)); c.shade(a & (u > .3) & (u < .36), 2); c.shade(a & (u > .84) & (u < .9), 2.6)
    for q, l in ((0, 7.4), (.27, 6.6), (.5, 8), (.74, 5), (1, 3.4)): x = x0 + q * (W - 2); c.rect(x, y0 + 8, x + 2, y1, "copper", l); c.rect(x, y0 + 8, x + 1, y1, "copper", l + 2)
    c.rect(x0, y1 - 14, x1, y1 - 12, "copper", 6); c.rect(x0 + W * .3, y1 - 30, x0 + W * .33, y1 - 20, "gold", 10); c.rect(x0 + W * .57, y1 - 30, x0 + W * .6, y1 - 20, "gold", 8); molding(c, x0 - 2, x1 + 2, y0, ((2, 8, 2), (4, 5.6, 0), (2, 7, 1)), "copper", cast=2)

def escalator(c, xa, ya, xb, yb, rail=19):
    """扶梯：石头和铜包的斜身子、锯齿的踏步、透得过去的玻璃栏板、黑扶手，栏板脚下一条灯"""
    k = (yb - ya) / (xb - xa); d = abs(xb - xa); f = lambda x: ya + (x - xa) * k; s = 1 if xb > xa else -1; sl = math.hypot(1, k)
    under = 15; c.poly([(xa - s * 8, ya + 3), (xa, ya), (xb, yb), (xb + s * 8, yb), (xb + s * 8, yb + under * .8), (xb, yb + under + 2), (xa + s * under * .6, ya + 3)], "stone", 4.4); q = lambda t, h=1, m="copper", l=6: c.line([(xa, ya + t), (xb, yb + t)], m, l, h)
    a = c.area([(xa, ya), (xb, yb), (xb, yb + under + 2), (xa + s * under * .6, ya + 3)]); c.shade(a & (((xx - xa) * s + (yy - ya)) % 34 < 1), -1.6); c.shade(a & (((xx - xa) * s + (yy - ya) * .2) % 90 < 18), 1.4)
    c.line([(xa + s * under * .6, ya + 3), (xb, yb + under + 2)], "copper", 7, 2); q(4, 2, "copper", 5); q(3, 1, "amber", 10)
    n = int(d / 7)
    for i in range(n): x = xa + (xb - xa) * i / n; w = (xb - xa) / n; y, e = f(x), f(x + w); c.poly([(x, y + 3), (x, e), (x + w - s, e), (x + w - s, e + 3)], "cloth", 2.6); c.rect(min(x, x + w - s), e, max(x, x + w - s) + 1, e + 1, "copper", 8.4); c.rect(min(x, x + s), e + 1, max(x, x + s), y, "cloth", 4.6)
    g = c.area([(xa, ya - 2), (xb, yb - 2), (xb, yb - rail), (xa, ya - rail)]); u = (xx - xa) * s; c.shade(g, .5); c.shade(g & ((u - yy * .5) % 40 < 8), 1.3); c.shade(g & ((u - yy * .5 - 12) % 40 < 2), 1)
    for i in range(1, 5): x = xa + (xb - xa) * i / 5; c.rect(x, f(x) - rail, x + 1, f(x) - 1, "copper", 7)
    for t, m, l in ((rail, "cloth", 1.6), (rail + 1, "cloth", 4.4), (rail - 2, "copper", 6.6)): c.line([(xa - s * 9, ya - t), (xa, ya - t), (xb, yb - t), (xb + s * 9, yb - t)], m, l, 1)
    for X, Y, e in ((xa, ya, -s), (xb, yb, s)): c.line([(X + e * 9, Y - rail - 1), (X + e * 12, Y - rail + 3), (X + e * 12, Y - 6), (X + e * 8, Y - 3)], "cloth", 2.4, 2); c.rect(min(X, X + e * 11), Y - 3, max(X, X + e * 11), Y, "copper", 5.4)
