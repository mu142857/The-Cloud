"""金楼的楼身。单独一张（跟着街走得比街慢），底下的柱廊和大台阶在 mid.py 里。
光：每一层退台的台沿上藏着一排朝上打的灯，照在柱子的下半截，越往上越暗；柱子左面亮、右面暗。没有光晕，亮的都是面。"""
from .kit import Can, rng
from .parts import band

TW, TH, TX, TY = 720, 1180, 360, 20

def pier(c, x, y0, y1, w, l, up, seed, crown=0):
    """一根通高的柱：三个面。up = 台沿的灯照上去多高"""
    r = rng(seed, x); a, b = max(1, round(w * .28)), max(1, round(w * .3))
    c.shade(x + w, y0, x + w + 3, y1, -1.6)
    c.rect(x, y0, x + w, y1, "gold", l); c.rect(x, y0, x + a, y1, "gold", l + 2.5); c.rect(x + w - b, y0, x + w, y1, "gold", l - 3)
    if w >= 9: c.rect(x + w - 2, y0, x + w - 1, y1, "gold", l - 1.4)                 # 背光那面最边上反回来的一线，金属才有的
    if w >= 9: c.rect(x + a, y0, x + a + 1, y1, "gold", l - .8)
    h = up * r.uniform(.82, 1.12)
    for f, d in ((1, 1.2), (.66, 1.3), (.36, 1.4), (.14, 1.0)):      # 一截一截的光，顶上是斜的
        t = y1 - h * f; s = w * .5
        c.add(c.mask([(x, y1), (x, t + s), (x + a, t), (x + w - b, t + s * .8), (x + w - b, y1)]), d)
        c.add(c.mask([(x + w - b, y1), (x + w - b, t + h * .16), (x + w - 1, t + h * .26), (x + w - 1, y1)]), d * .62)
    if crown:                                                          # 高出台沿的柱头，一级一级收
        k = 0; ww = w
        while ww > 3 and k < crown:
            c.rect(x + k * 2, y0 - 7 * (k + 1), x + w - k * 2, y0 - 7 * k, "gold", l + .6); c.rect(x + k * 2, y0 - 7 * (k + 1), x + k * 2 + max(1, a - k), y0 - 7 * k, "gold", l + 2.4)
            c.rect(x + w - k * 2 - max(1, b - k), y0 - 7 * (k + 1), x + w - k * 2, y0 - 7 * k, "gold", l - 1.2); c.rect(x + k * 2, y0 - 7 * (k + 1), x + w - k * 2, y0 - 7 * (k + 1) + 1, "gold", l + 4); k += 1; ww -= 4

def bay(c, x, y0, y1, w, l, up, seed, floor=27, lit=0):
    """两根柱中间：窗子三层连成一条长的，中间只隔细横档；每三层才有一块厚的金板，板上刻一朵扇。竖线走得通，也不会碎成一格格"""
    x, w = int(x), int(w); c.rect(x, y0, x + w, y1, "gold", l - 3.4); H = floor * 3; y = y1 - H
    while y > y0 - H:
        t = max(y0, y); b = y + H - 15
        if b > t:
            c.rect(x + 1, t, x + w - 1, b, "iron", .4); c.poly([(x + 1, t), (x + w * .62, t), (x + 1, t + (b - t) * .55)], "iron", 1.5); c.poly([(x + w - 1, b - (b - t) * .3), (x + w - 1, b), (x + w * .5, b)], "iron", 1.1)
            for k in (1, 2): q = y + (H - 15) * k // 3; q > t and (c.rect(x + 1, q, x + w - 1, q + 2, "gold", l - 2.8), c.rect(x + 1, q, x + w - 1, q + 1, "gold", l - 1.6))
            if w > 9: c.rect(x + w // 2, t, x + w // 2 + 1, b, "gold", l - 3)
            if w > 22: c.rect(x + w // 4, t, x + w // 4 + 1, b, "gold", l - 3.6); c.rect(x + w * 3 // 4, t, x + w * 3 // 4 + 1, b, "gold", l - 3.6)
            c.rect(x, t, x + w, t + 3, "iron", 0)
        near = max(0, 1 - (y1 - y - H) / max(1, up * 1.05)); g = l - 2.6 + round(near * 3) * 1.15; q = max(y0, b)
        c.rect(x, q, x + w, y + H, "gold", g); c.rect(x, q, x + w, q + 1, "gold", g + 2); c.rect(x, y + H - 1, x + w, y + H, "gold", g - 1.6)
        if w > 12 and b > y0:
            m = x + w // 2
            for i in range(-2, 3): e = min(w // 2 - 2, 11); c.poly([(m, y + H - 2), (m + (i - .45) * e / 2.4, b + 3 + abs(i) * 1.6), (m + (i + .45) * e / 2.4, b + 3 + abs(i) * 1.6)], "gold", g + (1.8 if i < 1 else .4))
        elif b > y0: c.poly([(x + w // 2, q + 2), (x + w - 1, y + H - 2), (x + w // 2, y + H - 2)], "gold", g - 1.1)
        y -= H

def tier(c, hw, y0, y1, n, l, up, seed, pw=11, crown=2, lit=.05, floor=27, thin=4):
    """一层退台：n 个开间，大小柱子交替"""
    L, R = TX - hw, TX + hw; w = (R - L - pw) / n
    for i in range(n): x = round(L + pw + w * i); bay(c, x, y0 + 8, y1, round(w) - pw + 1, l, up, seed + i, floor, lit)
    for i in range(n + 1):
        big = i in (0, n) or i % 2 == 0
        x = round(L + w * i); pier(c, x if big else x + thin // 2, y0 + (0 if big else 10), y1, pw if big else pw - thin, l + (.6 if big else 0), up * (1 if big else .75), seed + 40 + i, crown if big else 1)

def ledge(c, hw, y, h, l, seed, lamps=True, over=0):
    """台沿：厚的一道金边，上面一排藏灯的矮墙"""
    x0, x1 = TX - hw, TX + hw
    band(c, x0, x1, y, h, "gold", l, 10, 4); c.rect(x0, y + 1, x1, y + 3, "gold", l + 2.4)
    c.rect(x1 - 6, y + 1, x1, y + h - 1, "gold", l - 2); c.rect(x0, y + 1, x0 + 3, y + h - 1, "gold", l + 2)
    if lamps: c.rect(x0 + 4, y - 5, x1 - 4, y, "gold", l - 3); c.rect(x0 + 4, y - 5, x1 - 4, y - 4, "gold", 14)

def slab(c, x0, x1, y0, y1, l, up, seed, rib=0):
    """一大块平的金面：左边折一道亮、右边折一道暗，被台沿的灯从下面照成几大块斜面"""
    r = rng(seed, x0); w = x1 - x0; e = max(3, w // 7)
    c.shade(x1, y0, x1 + 5, y1, -2); c.rect(x0, y0, x1, y1, "gold", l); c.rect(x0, y0, x0 + e, y1, "gold", l + 3.2); c.rect(x1 - e, y0, x1, y1, "gold", l - 3.6); c.rect(x1 - 2, y0, x1 - 1, y1, "gold", l - 1.8)
    for f, d in ((1, 1.1), (.74, 1.2), (.5, 1.2), (.28, 1.1), (.12, .8)):
        h = up * f; k = w * r.uniform(.5, .9)
        c.add(c.mask([(x0, y1), (x0, y1 - h + k * .5), (x0 + e, y1 - h), (x1 - e, y1 - h + k), (x1 - e, y1)]), d); c.add(c.mask([(x1 - e, y1), (x1 - e, y1 - h * .7), (x1 - 1, y1 - h * .6), (x1 - 1, y1)]), d * .7)
    H = y1 - y0; k = w * .8                                             # 抛光的金板：斜着两道反光，一宽一窄
    for t0, t1, d in ((.30, .47, 1.7), (.52, .565, 1.3)): c.add(c.mask([(x0 + e, y0 + H * t0 + k), (x1 - e, y0 + H * t0), (x1 - e, y0 + H * t1), (x0 + e, y0 + H * t1 + k)]), d)
    for y in range(int(y1) - 46, int(y0) + 8, -46): c.shade(x0 + 1, y, x1 - 1, y + 1, -1.3); c.shade(x0 + 1, y + 1, x1 - 1, y + 2, .7)      # 一块块金板之间的缝
    if rib:
        for q in range(1, rib): x = x0 + w * q // rib; c.shade(x, y0, x + 1, y1, -1.6); c.shade(x + 1, y0, x + 2, y1, 1)

def draw():
    c = Can(TW, TH); Y = lambda y: y - TY
    # 640 往下的两层退台在 mid.py（和天桥、街一样快）；这里只留一条楼身往下插进底座后头，从旁边看过去不会比前面的退台宽
    tier(c, 146, Y(640), TH, 6, 5.4, 190, 12, 17, 0, 0, thin=6)
    tier(c, 146, Y(384), Y(640), 6, 6.4, 215, 13, 17, 3, 0, thin=6); ledge(c, 164, Y(640), 17, 8.4, 13)
    tier(c, 108, Y(262), Y(384), 4, 6.6, 125, 14, 17, 3, .0, thin=6); ledge(c, 124, Y(384), 15, 8.6, 14)
    for sg in (-1, 1):                                                  # 两肩转角的整块金面，歇眼睛的地方
        for a, b, base, w, up in ((108, 146, 640, 38, 230),):
            x0, x1 = sorted((TX + sg * a, TX + sg * b)); slab(c, x0, x1, Y(base - up + 6), Y(base) - 5, 7.4 if sg < 0 else 5.8, up * .8, a + sg, 3)
            c.rect(x0 - 2, Y(base - up), x1 + 2, Y(base - up) + 7, "gold", 9.4 if sg < 0 else 7); c.rect(x0 - 2, Y(base - up), x1 + 2, Y(base - up) + 1, "gold", 14)
    # 中间凸出来的一条，从门厅一直通到塔冠
    c.shade(TX + 48, Y(262), TX + 58, Y(640), -2.4)
    for base, top in ((640, 384), (384, 236)):
        slab(c, TX - 48, TX - 26, Y(top), Y(base), 8, (base - top) * .92, base, 0); slab(c, TX + 26, TX + 48, Y(top), Y(base), 6.4, (base - top) * .92, base + 1, 0)
        for i, x in enumerate((-26, -8, 10)): bay(c, TX + x, Y(top), Y(base), 16, 7.4, 170, base + x, 27, 0)
        for x in (-11, 8): pier(c, TX + x, Y(top), Y(base), 5, 8, 200, base + x, 0)
        y = Y(base); c.rect(TX - 54, y - 11, TX + 54, y, "gold", 10); c.rect(TX - 54, y - 11, TX + 54, y - 9, "gold", 15); c.rect(TX - 54, y - 3, TX + 54, y, "gold", 5); c.rect(TX + 44, y - 9, TX + 54, y, "gold", 7); c.shade(TX - 52, y, TX + 54, y + 6, -2.4)
    for y, k in ((640, 1.0), (384, .8)): fan(c, TX, Y(y) - 11, 46 * k)
    # 灯从底座往上打：越往上越沉，一层一档；高光不跟着沉
    import numpy as np
    for a, b, d in ((640, 1210, .5), (384, 640, -.9), (262, 384, -1.9)):
        q = c.l[Y(a):Y(b)]; q += np.where(q > 12.5, d * .4, d)
    n = c.l.copy(); crown(c, Y); q = c.l[:Y(262)]; q += np.where(q > 11, .3, .5)                       # 塔冠自己有灯，再亮一次
    return c

def fan(c, x, y, r):
    """每一道台沿中间立着的一把扇：七瓣，高低错开，左亮右暗"""
    import math
    for i in (0, 6, 1, 5, 2, 4, 3):
        a = (-66 + i * 22) * math.pi / 180; e = r * (1 - abs(i - 3) * .09); v = 11.6 - i * .95; t = 9.5 * math.pi / 180
        P = lambda q, m: (x + math.sin(q) * m, y - math.cos(q) * m); c.poly([P(a, r * .16), P(a - t, e * .8), P(a, e), P(a + t, e * .8)], "gold", v); c.poly([P(a, r * .16), P(a, e), P(a + t, e * .8)], "gold", v - 2.6); c.line([P(a - t, e * .8), P(a, e)], "gold", 15 if i < 4 else 12)
    c.rect(x - r * .5, y - 3, x + r * .5, y, "gold", 12)

def crown(c, Y):
    """塔冠：三级收分的扇形，一层卧室，尖顶。最高处只有一扇窗亮着"""
    for hw, a, b, n, l, up, s in ((88, 200, 262, 4, 6.6, 74, 31), (64, 158, 200, 3, 6.8, 56, 32)):
        tier(c, hw, Y(a), Y(b), n, l, up, s, 15, 3, 0, 30, 5)
    ledge(c, 100, Y(262), 13, 8.8, 5); ledge(c, 74, Y(200), 11, 9, 6)
    # 扇：左右各四片往外张的翅，一片压一片
    for k in range(4):
        d = 14 + k * 13; t = 92 + k * 17
        for sg in (-1, 1):
            q = [(TX + sg * d, Y(t)), (TX + sg * (d + 9), Y(t + 12)), (TX + sg * (d + 13), Y(196)), (TX + sg * (d - 2), Y(196))]
            c.poly(q, "gold", (9 if sg < 0 else 4.8) - k * .35); c.line([q[0], q[1], q[2]] if sg > 0 else [q[1], q[0]], "gold", 14 if sg < 0 else 11)
            c.poly([(TX + sg * (d + 3), Y(t + 16)), (TX + sg * (d + 8), Y(t + 20)), (TX + sg * (d + 10), Y(188)), (TX + sg * (d + 2), Y(188))], "gold", (11.6 if sg < 0 else 6.2) - k * .3)
    # 卧室那一层
    x0, x1 = TX - 25, TX + 25
    c.poly([(x0, Y(200)), (x0, Y(104)), (x0 + 6, Y(88)), (TX - 9, Y(74)), (TX + 9, Y(74)), (x1 - 6, Y(88)), (x1, Y(104)), (x1, Y(200))], "gold", 8.2)
    c.poly([(x1 - 9, Y(200)), (x1 - 9, Y(96)), (x1 - 6, Y(88)), (x1, Y(104)), (x1, Y(200))], "gold", 4.8); c.poly([(x0, Y(200)), (x0, Y(104)), (x0 + 6, Y(88)), (x0 + 7, Y(200))], "gold", 12)
    c.line([(x0, Y(104)), (x0 + 6, Y(88)), (TX - 9, Y(74))], "gold", 13); c.line([(TX + 9, Y(74)), (x1 - 6, Y(88)), (x1, Y(104))], "gold", 9)
    c.poly([(TX - 15, Y(168)), (TX - 15, Y(112)), (TX - 11, Y(99)), (TX, Y(92)), (TX + 11, Y(99)), (TX + 15, Y(112)), (TX + 15, Y(168))], "gold", 3)
    c.poly([(TX - 12, Y(166)), (TX - 12, Y(114)), (TX - 8, Y(103)), (TX, Y(97)), (TX + 8, Y(103)), (TX + 12, Y(114)), (TX + 12, Y(166))], "amber", 14.6, True)
    c.poly([(TX - 12, Y(166)), (TX - 12, Y(140)), (TX + 12, Y(132)), (TX + 12, Y(166))], "amber", 13.2, True)
    for sg in (-1, 1): c.poly([(TX + sg * 12, Y(166)), (TX + sg * 12, Y(112)), (TX + sg * 7, Y(116)), (TX + sg * 8, Y(140)), (TX + sg * 11, Y(152)), (TX + sg * 9, Y(166))], "amber", 9.5, True)
    c.rect(TX, Y(97), TX + 1, Y(166), "gold", 5); c.rect(TX - 12, Y(118), TX + 13, Y(119), "gold", 5)
    c.rect(TX - 19, Y(168), TX + 20, Y(172), "gold", 10); c.rect(TX - 19, Y(168), TX + 20, Y(169), "gold", 15); c.rect(TX - 17, Y(172), TX + 18, Y(174), "gold", 3)
    # 尖顶
    for a, b, w in ((62, 74, 7), (50, 62, 4), (24, 50, 2)):
        c.poly([(TX - w, Y(b)), (TX - w + 1, Y(a)), (TX + w - 1, Y(a)), (TX + w, Y(b))], "gold", 10); c.poly([(TX + w // 3, Y(b)), (TX + w // 3, Y(a)), (TX + w - 1, Y(a)), (TX + w, Y(b))], "gold", 6); c.line([(TX - w, Y(b) - 1), (TX - w + 1, Y(a))], "gold", 15)
        c.rect(TX - w - 1, Y(b) - 1, TX + w + 2, Y(b) + 1, "gold", 10)
