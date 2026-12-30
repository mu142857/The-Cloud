"""空墙换成的东西（12-30）：能打通的打通，能开窗的开窗。窗形一处一样，不重复用半圆窗。
loggia 平梁敞廊 · ribbon 一条扁窗 · blinds 打烊的银行窗 · shutter 半卷的铜门 · store 拍卖行的库房 · loft 金库点钞台的二层 · alcove 圆门停靠的凹间 · sidebay 卡卡币的西窗
先定接头：窗框压着墙，窗台托着窗框；梁压在两头的托石上，托石长在墙垛上，墙垛一直落到地。"""
import numpy as np
from .kit import rng, K
from . import parts as PA, goods, plane as PL
from .rock import put, step, half, noise
def loggia(c, x0, x1, y0, F, seed, src, rail=22, l=3.4, w=11, low=0):
    """敞廊：两根墙垛落地，一条平梁，梁下两角各一块三级托石。后头就是城"""
    for a, b, s in ((x0 - w, x0, 1), (x1, x1 + w, -1)): PL.corner(c, a, b, y0 - 9, F, l + (.3 if (src - x0) * s > 0 else -.3), seed + a % 7, 1 if src > a else -1); q = c.box(a - 1, F - 8, b + 1, F); put(c, q, half(l + .5)); put(c, q & (PA.yy < F - 7), l + 2)
    c.m[c.cut(x0, y0, x1, F)] = 0; q = c.box(x0 - w - 2, y0 - 10, x1 + w + 2, y0); PL.planes(c, q, l + .6, l - .6, seed, src, 40, .5, .6, .6, 0); put(c, q & (PA.yy < y0 - 9), l + 2.6); put(c, q & (PA.yy >= y0 - 2), l - 1.6)
    for s, x in ((1, x0), (-1, x1)):
        for i, (o, h) in enumerate(((13, 5), (8, 10), (4, 16))): z = c.box(min(x, x + s * o), y0 + (0, 5, 10)[i], max(x, x + s * o), y0 + h); put(c, z, half(l + .2 - i * .4)); put(c, z & (PA.yy >= y0 + h - 1), .9)
    if low:                                                                # 前头要放长椅的：一道矮墙加压顶，不用花瓶柱
        q = c.box(x0, F - low, x1, F); PL.planes(c, q, l - .4, l - 1.4, seed + 3, src, 34, .5, .6, .6, 0); q = c.box(x0, F - low - 4, x1, F - low); put(c, q, half(l + 1 - (PA.yy - F + low + 4) * .3)); put(c, q & (PA.yy < F - low - 3), l + 3); step(c, c.box(x0, F - low, x1, F - low + 2), -1)
    else: PA.balustrade(c, x0, x1, F, rail, "stone", 4, 8, 97)
def pane(c, x0, x1, y0, y1, near, m="amber"):
    a = c.box(x0, y0, x1, y1); d = np.floor((PA.yy - y0) / max(1, y1 - y0) * 4); put(c, a, half(1.4 + near * 4.2 - d * .55 + noise(c, 17, 6, int(x0)) * .4), m); return a
def ribbon(c, x0, x1, y0, y1, n, mid, seed):
    """银行门厅上头：高台的侧面开一条扁窗，两扇一组，组和组之间一块牛腿托着高台的边"""
    W = (x1 - x0) / n; r = rng(seed)
    for i in range(n):
        a, b = round(x0 + i * W + 9), round(x0 + (i + 1) * W - 9); k = max(.12, 1 - abs((a + b) / 2 - mid) / 330) * (.35 if r.random() < .22 else 1); q = c.box(a - 3, y0 - 3, b + 3, y1 + 1); put(c, q, half(3 - (PA.yy - y0) * .03)); put(c, q & (PA.yy < y0 - 2), 1.2); pane(c, a, b, y0, y1, k * .62); m = (a + b) // 2
        put(c, c.box(a, y0, b, y0 + 3), 1); put(c, c.box(m - 1, y0, m + 1, y1), 2.6); [put(c, c.box(v, y0 + 3, v + 1, y1), 1.6, "copper") for v in ((a + m) // 2, (m + b) // 2)]
        z = c.box(a - 5, y1 + 1, b + 5, y1 + 4); put(c, z, half(4.2 - (PA.yy - y1) * .5)); put(c, z & (PA.yy < y1 + 2), 6.2)
    for i in range(n + 1):
        x = round(x0 + i * W); s = 1 if mid > x else -1
        for j, (o, p, q) in enumerate(((5, y0 - 6, y0 + 4), (4, y0 + 4, y0 + 13), (3, y0 + 13, y1 + 1))): z = c.box(x - o, p, x + o, q); put(c, z, half(4.6 - j * .5 + np.where((PA.xx - x) * s > 0, .4, -.5))); put(c, z & (PA.yy < p + 1), 6.4 - j * .5); put(c, z & (PA.yy >= q - 1), 1.6)
def blinds(c, x0, x1, y0, y1, seed, down=.62):
    """打烊了的银行窗：同一种铜框，里头帘子放下大半，只剩底下一截灯"""
    PA.frame(c, x0 - 4, y0 - 4, x1 + 4, y1, 4, "copper", 4.6); a = pane(c, x0, x1, y0, y1, .95); goods.counter(c, x0, x1, y1, 20); e = round(y0 + (y1 - 22 - y0) * down); n = 3; w = (x1 - x0) / n
    for i in range(n):
        p, q = round(x0 + i * w), round(x0 + (i + 1) * w); z = c.box(p, y0, q, e + (0, 5, 0)[i]); f = np.floor(((PA.xx - p) + noise(c, 9, 30, seed + i) * 1.5) % 9); put(c, z, half(np.where(f < 2, 4.6, np.where(f < 6, 3.6, 2.6)) - (PA.yy - y0) / 40), "wine"); h = e + (0, 5, 0)[i]; put(c, c.box(p, h - 2, q, h), 7, "gold"); put(c, c.box(p, h, q, h + 3) & a, 3.4, "amber")
        if i: c.rect(p - 1, y0, p + 1, y1 - 20, "copper", 4); c.rect(p - 1, y0, p, y1 - 20, "copper", 7)
    PA.gleam(c, x0, y0, x1, y1 - 22, seed, .7)
def shutter(c, x0, x1, y0, F, gap, l=4.2):
    """半卷的铜门：石头门边落地，卷筒压在门边上，门帘停在半腰；底下漏出库房的灯和几只箱子"""
    for a, b, s in ((x0 - 9, x0, 1), (x1, x1 + 9, -1)): PL.corner(c, a, b, y0, F, 3.8, 91 + a % 5, s); q = c.box(a - 1, F - 7, b + 1, F); put(c, q, 4.4); put(c, q & (PA.yy < F - 6), 6)
    a = c.box(x0, F - gap, x1, F); d = np.hypot((PA.xx - (x0 + x1) / 2) / 40, (PA.yy - F + gap) / 44); put(c, a, half(8.4 - np.floor(d * 5) * 1.0), "amber")
    for x, w, h, v in ((x0 + 5, 19, 15, 4.4), (x0 + 9, 13, 26, 3.8), (x1 - 23, 17, 19, 3.6)): c.rect(x, F - h, x + w, F - (0 if h != 26 else 15), "wood", v); c.rect(x, F - h, x + w, F - h + 1, "wood", v + 3); c.rect(x + w - 3, F - h + 1, x + w, F - (0 if h != 26 else 15), "wood", v - 1.6); c.rect(x + 3, F - h + 5, x + w - 5, F - h + 6, "wood", v - 1.4)
    b = c.box(x0, y0 + 12, x1, F - gap); s = ((PA.yy - y0) % 7); u = (PA.xx - x0) / (x1 - x0); put(c, b, half(np.where(s < 1, l + 1.6, np.where(s < 5, l, l - 1.4)) - np.floor(np.abs(u - .3) * 4) * .5), "copper"); c.rect(x0, F - gap - 4, x1, F - gap, "copper", l + 1); c.rect(x0, F - gap - 4, x1, F - gap - 3, "copper", l + 4); m = (x0 + x1) // 2; c.rect(m - 6, F - gap - 3, m + 7, F - gap - 1, "gold", 7.4)
    q = c.box(x0 - 11, y0, x1 + 11, y0 + 13); v = (PA.yy - y0) / 13; put(c, q, half(np.select([v < .1, v < .4, v < .75], [8, 5.6, 4.4], 2.6)), "copper"); step(c, c.box(x0 - 9, y0 + 13, x1 + 9, y0 + 17), -1)
def store(c, x0, x1, y0, y1, seed):
    """拍卖行的库房：一扇切角的高窗，里头是还没轮到的货"""
    k = 11; o = lambda e: c.area([(x0 - e, y1), (x0 - e, y0 + k), (x0 + k - e * .4, y0 - e), (x1 - k + e * .4, y0 - e), (x1 + e, y0 + k), (x1 + e, y1)]); q = o(7); put(c, q, half(4 - (PA.xx - x0) / (x1 - x0) * .8)); put(c, q & ~np.roll(q, 1, 0), 6.2); put(c, o(3), 5, "copper"); a = o(0); t = K(c.w, c.h); PA.coffer(t, x0, x1, y0, y1, seed, 4.4)
    t.rect(x0, y1 - 58, x1, y1 - 55, "wood", 6.4); t.rect(x0, y1 - 55, x1, y1 - 53, "wood", 2); goods.picture(t, x0 + 6, y1 - 90, 29, 31, 5); goods.vase(t, x1 - 15, y1 - 58, 25); goods.picture(t, x0 + 19, y1 - 41, 36, 38, 9); t.rect(x0 + 5, y1 - 30, x0 + 30, y1, "wood", 6); t.rect(x0 + 5, y1 - 30, x0 + 30, y1 - 29, "wood", 9); t.rect(x0 + 27, y1 - 29, x0 + 30, y1, "wood", 4); t.poly([(x0 + 8, y1 - 2), (x0 + 13, y1 - 29), (x0 + 19, y1 - 29), (x0 + 14, y1 - 2)], "wood", 7.2); t.rect(x0 + 5, y1 - 17, x0 + 30, y1 - 16, "wine", 6); t.rect(x0 + 20, y1 - 30, x0 + 21, y1, "wine", 6); goods.chair(t, x1 - 14, y1)
    t.m[~a] = 0; c.over(t); m = (x0 + x1) // 2; c.rect(m, y0, m + 2, y1, "copper", 4); c.rect(m, y0, m + 1, y1, "copper", 7); PA.gleam(c, x0, y0 + k, x1, y1 - 58, seed, .8); z = c.box(x0 - 10, y1, x1 + 10, y1 + 4); put(c, z, half(4.4 - (PA.yy - y1) * .6)); put(c, z & (PA.yy < y1 + 1), 7)
def loft(c, x0, x1, y0, y1, seed):
    """点钞台的二层：钱袋一架一架码到顶，一只鼹鼠在铜栏杆后头搬"""
    from .scenes import crowd
    a = c.box(x0, y0, x1, y1); t = K(c.w, c.h); r = rng(seed); t.put(a, "amber", 2.8 + np.floor((PA.yy - y0) / (y1 - y0) * 4) * .7)
    for i, x in enumerate(range(x0, x1, 41)):
        for y in (y0 + 24, y0 + 47): t.rect(x, y, x + 41, y + 2, "wood", 5.6); t.rect(x, y + 2, x + 41, y + 4, "wood", 1.6)
        for y in (y0 + 24, y0 + 47):
            p = x + 6
            while p < x + 31:
                w = int(r.integers(9, 13)); h = int(r.integers(9, 14)); v = 3.8 + r.uniform(-.4, .5)
                if r.random() < .8: t.poly([(p, y), (p - 1, y - h * .45), (p + w * .36, y - h * .8), (p + w * .3, y - h), (p + w * .7, y - h), (p + w * .64, y - h * .8), (p + w, y - h * .45), (p + w - 1, y)], "wood", v + 1.6); t.poly([(p + 1, y - 1), (p, y - h * .42), (p + w * .36, y - h * .74), (p + w * .42, y - 1)], "wood", v + 3); t.rect(p + w * .32, y - h * .82, p + w * .68, y - h * .82 + 1, "gold", 7)
                p += w + 1
        t.rect(x, y0, x + 4, y1, "wood", 4.4); t.rect(x, y0, x + 1, y1, "wood", 6.6)
    crowd(t, [("鼹2", x0 + 98, y1 + 6, 0, -1, "l", .5)]); t.m[~a] = 0; c.over(t); y = y1 - 17
    for x in range(x0 + 5, x1 - 2, 9): c.rect(x, y, x + 1, y1, "copper", 6)
    c.rect(x0, y - 2, x1, y, "copper", 5); c.rect(x0, y - 2, x1, y - 1, "copper", 8.4); c.dim(x0, y0, x1, y0 + 5, -1.6)
def alcove(c, x0, x1, y0, F, seed):
    """圆门停着的凹间：墙往里退一截，后墙顶上一排铁栅，过道的灯透过来。圆门停在它前头"""
    k = 14; o = lambda e: c.area([(x0 - e, F), (x0 - e, y0 + k), (x0 + k, y0 - e), (x1 - k, y0 - e), (x1 + e, y0 + k), (x1 + e, F)]); q = o(7); put(c, q, half(3.4 + (PA.xx - x0) / (x1 - x0) * .7)); put(c, q & ~np.roll(q, 1, 0), 5.4); a = o(0); PL.planes(c, a, 1.8, 1, seed, x1, 30, .4, .5, .7, 0); put(c, a & ~np.roll(a, (6, 6), (0, 1)), .6)
    p, w, y = x0 + 16, x1 - 16, y0 + 9; z = c.box(p, y, w, y + 25); put(c, z, half(5.4 - np.floor(np.abs(PA.xx - (x1 - 40)) / 26) * .9 - (PA.yy - y) * .03), "amber"); [put(c, c.box(x, y, x + 2, y + 25), 1.6) for x in range(p + 6, w - 2, 9)]; put(c, c.box(p, y + 12, w, y + 14), 1.8); s = c.box(p - 3, y + 25, w + 3, y + 28); put(c, s, 3); put(c, s & (PA.yy < y + 26), 4.6)
def sidebay(c, x0, x1, y0, F, seed):
    """卡卡币的西窗：和正中那扇同一家，窄一点；绒布前头一架铜天平"""
    from .ground import shopbox
    from .east import stacks
    q = shopbox(c, x0, x1, y0, F, 5.2, 18); a = c.box(q[0], q[2], q[1], q[3]); f = np.floor((PA.xx - q[0]) % 14); put(c, a, half(np.where(f < 3, 3.8, np.where(f < 9, 3, 2.2)) - (PA.yy - q[2]) / 60), "wine"); b = q[3]; m = (q[0] + q[1]) // 2; c.rect(q[0], b - 9, q[1], b, "wood", 4.6); c.rect(q[0], b - 9, q[1], b - 7, "gold", 8)
    c.rect(m - 6, b - 12, m + 7, b - 9, "copper", 6); c.rect(m, b - 47, m + 2, b - 12, "gold", 6.4); c.rect(m, b - 47, m + 1, b - 12, "gold", 9); c.rect(m - 15, b - 45, m + 17, b - 43, "gold", 7.6); c.oval(m + 1, b - 48, 2.4, 2.4, "gold", 9)
    for s, h in ((-1, 25), (1, 21)):
        x = m + 1 + s * 14; [c.line([(x, b - 43), (x + e, b - h)], "gold", 5.4) for e in (-6, 6)]; c.rect(x - 7, b - h, x + 8, b - h + 2, "gold", 7.4); c.rect(x - 5, b - h + 2, x + 6, b - h + 3, "gold", 4.4); [c.rect(x - 3, b - h - 2 - j * 2, x + 4, b - h - j * 2, "gold", 8 - j % 2 * 2) for j in range(1 if s > 0 else 3)]
    goods.valance(c, q[0], q[1], q[2], 8, 3); PA.gleam(c, q[0], q[2], q[1], q[3], seed, .8)
