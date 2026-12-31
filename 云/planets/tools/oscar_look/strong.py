"""金库的圆钢门（关着的）和旁边凹间里的一排保险柜。
光：门顶上一盏罩灯往下照，加上左上来的底光。钢面一圈圈往里收：每下一级，左上的沿投一道暗，右下的沿接一道亮。明暗都写「画出来的那一档」，由 rock.put 换算。"""
import math, numpy as np
from .kit import M, rng
from .parts import *
from .rock import half, put
def door(c, cx, cy, R, F):
    X, Y = xx - cx, yy - cy; d = np.hypot(X, Y) + .35; a = np.arctan2(Y, X); u = (X * .55 + Y * .84) / np.maximum(d, 1); below = yy < F
    ring = lambda r0, r1: (d > r0) & (d <= r1) & below
    fall = np.clip((Y + R) / (2 * R), 0, 1); lit = lambda k: -np.floor(u * k * 2 + .5) / 2                          # 朝左上的一面亮
    c.shade(np.roll((d <= R + 10) & below, (5, 5), (0, 1)) & (d > R + 10) & below, -1.3)
    # 石头门套：十八块楔石；铜圈：一圈铆钉
    put(c, ring(0, R + 10), half(4.4 + lit(1.3))); put(c, ring(R + 8.6, R + 10), half(6 + lit(1.8))); put(c, ring(R, R + 1.6), 2.2)
    k = (a * 9 / math.pi) % 1; c.shade(ring(R + 1.6, R + 8.6) & (np.abs(k - .5) * d * math.pi / 9 < .6), -1.1); n = np.floor(a * 9 / math.pi + .5) % 18; c.shade(ring(R + 1.6, R + 8.6) & np.isin(n, (2, 7, 11, 16)), -.5)
    put(c, ring(0, R), 4 + lit(1.5), "copper"); put(c, ring(R - 1.6, R), 6.2 + lit(2), "copper"); put(c, ring(R - 10.4, R - 9), 2.4 - lit(1.4), "copper")
    for i in range(18):
        t = i * math.pi / 9 + math.pi / 18; x, y = round(cx + math.cos(t) * (R - 5.4)), round(cy + math.sin(t) * (R - 5.4)); l = 5.4 - (math.cos(t) * .55 + math.sin(t) * .84) * 1.2
        if y < F - 2: c.rect(x - 1, y - 1, x + 2, y + 2, "copper", l); c.rect(x - 1, y - 1, x + 1, y, "copper", l + 2); c.rect(x + 1, y + 1, x + 2, y + 2, "copper", l - 2.4)
    # 门缝：窄窄一圈黑
    r = R - 10.4; put(c, ring(0, r), .6)
    # 第一级：厚门边；第二级：装门闩的那圈；第三级：门心
    A = r - 1.8; B, C, D = A - 9, A - 28, A - 33
    step = lambda r0, l, q: (put(c, ring(0, r0), half(l + lit(q) + (.5 - fall) * 1.4)), put(c, ring(r0 - 1.5, r0), half(l + 1.5 + lit(1.6))))
    down = lambda r0, w: put(c, ring(r0 - w, r0), half(1.7 - lit(1.5)))                                               # 往里收的那道竖面：左上在影里，右下接着光
    step(A, 5.2, .8); down(B, 2.4); step(B - 2.4, 4, .5); down(C, 2.4); step(C - 2.4, 5, .6); put(c, ring(D - 3.4, D - 2.4), half(3 - lit(.8))); put(c, ring(D - 4.4, D - 3.4), half(5.6 + lit(.8)))
    # 钢面上磨出来的光：从正中散开的几片扇面，不是斜杠
    for t, w, v in ((-2.2, .2, .9), (-1.86, .06, .6), (-.9, .13, .6), (1.0, .16, .5), (2.5, .1, .4)): z = np.abs((a - t + math.pi) % (2 * math.pi) - math.pi) < w; [c.shade(z & q, v / 1.3) for q in (ring(B + 1, A - 1.5), ring(C + 1, B - 3.9), ring(0, C - 3.9))]
    # 门闩：十二根粗钢销，从门心那圈伸进门边里，两头各一只铜箍
    for i in range(12):
        t = i * math.pi / 6 + math.pi / 12; ca, sa = math.cos(t), math.sin(t); p = X * ca + Y * sa; q = -X * sa + Y * ca; nx, ny = -sa, ca; s = 1 if nx * .55 + ny * .84 > 0 else -1; q = q * s          # q 大的一侧背光
        L0, L1 = C + 1, B + 3; z = (p > L0) & (p < L1) & below; c.shade(z & (q > 4.5) & (q < 7.5) & (p < B - 2.4), -1); b = z & (np.abs(q) <= 4.5)
        put(c, b, half(5 + np.select([q < -3.4, q < -1.4, q < .6, q < 2.6], [.6, 2, .5, -.8], -2) - (ca * .55 + sa * .84) * .5))
        for e0, e1 in ((L0, L0 + 3), (B - 5.4, B - 1.4)): z = (p > e0) & (p < e1) & (np.abs(q) <= 5.6) & below; put(c, z, 4.4 + np.select([q < -3.4, q < -1.2, q < 2], [1, 2.6, .2], -1.8), "copper")
        put(c, (p > L1 - 1.2) & (p <= L1) & (np.abs(q) <= 4.5) & below, 2)
    # 舵轮：影子先落在钢面上，再一圈粗轮、五根辐、五只把手
    w = D - 9; H = [(-math.pi / 2 + i * 2 * math.pi / 5) for i in range(5)]
    def wheel(ox, oy, f):
        x, y = X - ox, Y - oy; e = np.hypot(x, y)
        for t in H:
            ca, sa = math.cos(t), math.sin(t); p = x * ca + y * sa; q = -x * sa + y * ca; s = 1 if -sa * .55 + ca * .84 > 0 else -1; f((p > 0) & (p < w) & (np.abs(q) <= 1.6), q * s, "arm"); f((p > w) & (p < w + 9) & (np.abs(q) <= 1.6 + (p > w + 3) * 1), q * s, "grip")
        f((e > w - 2.4) & (e < w + 2), (e - w) * np.where(u > 0, 1, -1), "rim"); f(e < 8.4, u * e / 4, "hub")
    wheel(3, 4, lambda z, q, k: c.shade(z & (d < C - 2.4), -1.2))
    wheel(0, 0, lambda z, q, k: put(c, z, {"arm": 5, "grip": 5.6, "rim": 5.6, "hub": 5.4}[k] + np.select([q < -.6, q < .7], [1.8, .3], -1.8), "gold"))
    put(c, d < 5, 6.6 + lit(1.4), "gold"); put(c, d < 2.4, 3.4, "gold"); put(c, np.hypot(X + 1.5, Y + 2) < 1.6, 9, "gold")
def hinge(c, x, cy, R, cx):
    """门左边一根竖轴，三节轴套；两条厚铁臂搭到门边上，铆住"""
    for s in (-1, 1):
        y = cy + s * 27; e = cx - math.sqrt((R - 13) ** 2 - 27 ** 2) + 13; c.shade(c.box(x + 6, y + 6, e + 1, y + 9), -1.1)
        put(c, c.box(x, y - 6, e, y + 6), half(4.6 - (yy - y) * .16)); put(c, c.box(x, y - 6, e, y - 5), 7); put(c, c.box(x, y + 4, e, y + 6), 2.4); put(c, c.box(e - 1, y - 5, e, y + 6), 2.6)
        for q in (x + 13, e - 5): c.rect(q - 1, y - 2, q + 2, y + 1, "copper", 5); c.rect(q - 1, y - 2, q + 1, y - 1, "copper", 7.6); c.rect(q + 1, y, q + 2, y + 1, "copper", 2.6)
    u = (xx + .5 - x) / 7; c.shade(c.box(x + 7, cy - 42, x + 11, cy + 48), -1.2)
    put(c, c.box(x - 6, cy - 44, x + 6, cy + 44), 1.2)
    for y0, y1, w in ((cy - 44, cy - 15, 7), (cy - 14, cy + 14, 6), (cy + 15, cy + 44, 7)): z = c.box(x - w, y0, x + w, y1); put(c, z, half(4.6 + np.select([u < -.7, u < -.3, u < .1, u < .5], [.5, 2.4, .8, -.8], -2.2))); put(c, z & (yy < y0 + 1), half(6 - np.maximum(u, 0) * 2)); put(c, z & (yy >= y1 - 1), 1.6)
    for y0, y1 in ((cy - 49, cy - 44), (cy + 44, cy + 49)): z = c.box(x - 5, y0, x + 5, y1); put(c, z, 4.6 + np.select([u < -.3, u < .1], [2.4, .6], -1.6), "copper")
def lamp(c, x, y0, y, F):
    """门顶上的罩灯：短杆吊在檐口底下，光一级一级落在门面上"""
    q = np.hypot((xx - x) * .86, yy - y)                                       # 光是一圈一圈的弧，顺着门的圆走
    for k, v in ((112, .4), (78, .5), (50, .5), (30, .4)): c.shade((q < k) & (yy > y) & (np.hypot(xx - x, yy - y - 84) < 95) & (yy < F - 10), v)
    c.rect(x, y0, x + 2, y - 8, "copper", 3); c.rect(x, y0, x + 1, y - 8, "copper", 6)
    c.poly([(x - 4, y - 8), (x + 5, y - 8), (x + 15, y), (x - 14, y)], "copper", 4); c.poly([(x - 4, y - 8), (x - 1, y - 8), (x - 7, y), (x - 14, y)], "copper", 6.6); c.poly([(x + 3, y - 8), (x + 5, y - 8), (x + 15, y), (x + 9, y)], "copper", 2.4)
    c.rect(x - 14, y, x + 16, y + 1, "copper", 7.4); c.rect(x - 11, y + 1, x + 13, y + 3, "amber", 10.6); c.rect(x - 5, y + 3, x + 7, y + 4, "amber", 9)
def lockers(c, x0, x1, y0, y1, n=3, seed=0):
    """凹间里一排三只落地的保险柜：钢皮、包边、一只转盘一根把手。压在影里，不和大门抢"""
    r = rng(seed, 3); W = (x1 - x0) / n; c.shade(c.box(x0, y0 - 3, x1 + 4, y1), -.8)
    for i in range(n):
        a, b = round(x0 + i * W), round(x0 + (i + 1) * W) - 2; put(c, c.box(a, y0, b, y1), 3 - i * .2); put(c, c.box(a, y0, b, y0 + 2), 4.8); put(c, c.box(a, y0, a + 1, y1), 4.4); put(c, c.box(b - 3, y0 + 2, b, y1), 1.9); m = round(y0 + (y1 - y0) * .42)
        for p, q in ((y0 + 6, m), (m + 4, y1 - 5)):
            put(c, c.box(a + 4, p, b - 5, q), 1.4); put(c, c.box(a + 5, p + 1, b - 5, q), half(3.4 - i * .25 - (yy - p) / 90)); put(c, c.box(a + 5, p + 1, b - 6, p + 2), 4.6); put(c, c.box(a + 5, p + 1, a + 6, q - 1), 4.2); put(c, c.box(b - 7, p + 2, b - 5, q), 2.2); put(c, c.box(a + 5, q - 1, b - 5, q), 2)
            s = (xx - a) + (yy - p) * .7; z = c.box(a + 7, p + 3, b - 8, q - 2); w = 13 + r.uniform(-3, 5); c.shade(z & (s > w) & (s < w + 7), .5); c.shade(z & (s > w + 10) & (s < w + 12), .4)
            for h in (p + 6, q - 9): c.rect(a + 2, h, a + 5, h + 4, "copper", 3); c.rect(a + 2, h, a + 5, h + 1, "copper", 5)
            t, h = b - 14, (p + q) // 2 + 1; put(c, np.hypot(xx - t, yy - h - 1) < 4.4, 1.8); put(c, np.hypot(xx - t, yy - h) < 3.6, 4, "copper"); put(c, np.hypot(xx - t + .6, yy - h + .8) < 2.2, 6, "copper"); c.rect(t, h - 3, t + 1, h, "copper", 1.4)
            c.rect(t - 1, h + 7, t + 2, h + 14, "copper", 3); c.rect(t - 1, h + 7, t, h + 14, "copper", 6)
