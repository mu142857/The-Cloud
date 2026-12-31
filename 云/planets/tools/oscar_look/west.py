"""西头：老街（夜班职员的街）、公寓外廊、快梯屋顶、茶座、玻璃花房、望楼。
老街：上夜班以前来刮个脸、买束花。先看理发店三面亮着的镜子。
外廊：客房走道，门口摆着等人来擦的皮鞋。先看半开的那扇门。
快梯屋顶：电梯到头的地方，坐着等人。先看铜亭子，别的都让给天。
茶座：交易员收了工上来喝一杯。先看玻璃花房，整条街只有它是一只亮的玻璃盒子。
望楼：城西最高的地方，一只对着金楼的望远镜。"""
import math, numpy as np
from .kit import K, rng, M
from .parts import *
from .fx import note
from . import goods
from .ground import *
from .scenes import crowd
def ladder(c, x, y0, y1, w=7):
    """铜爬梯：两根立柱、一格一格的横档，隔一段用铜扣钉在墙上"""
    c.shade(c.box(x - w + 2, y0, x + w + 3, y1), -.9)
    for y in range(round(y1) - 7, round(y0) + 4, -9): c.rect(x - w, y, x + w, y + 2, "copper", 5); c.rect(x - w, y, x + w, y + 1, "copper", 8)
    for q in (-w - 1, w - 1): c.rect(x + q, y0, x + q + 3, y1, "copper", 4.6 - (q > 0) * .8); c.rect(x + q, y0, x + q + 1, y1, "copper", 8 - (q > 0))
    for y in range(round(y0) + 14, round(y1) - 8, 46): [c.rect(x + q, y, x + q + 5, y + 4, "gold", 6) for q in (-w - 2, w - 2)]
def roofsteps():
    """从快梯的屋顶上到茶座：一小段石梯，靠着茶座楼的转角"""
    c = room(110, 150); pilaster(c, 62, 56, 134, 16, "stone", 4.6); flight(c, 6, 112, 84, 32, 9, 4.8); return c, 632, 1138
def hatch():
    """检修梯：从下层街贴着墙爬上店街，顶上一个铜口子"""
    c = room(30, 236); ladder(c, 15, 3, 218); c.rect(3, 8, 28, 11, "copper", 7); c.rect(3, 11, 28, 13, "copper", 4); return c, 1705, 1372
def cage(c, x, y0, y1, w=27, shut=True):
    """电梯井穿过一层楼的那一截：铜笼子，里头看得见石墙、导轨、钢索"""
    c.rect(x - w - 4, y0, x + w + 5, y1, "stone", 2.4); frame(c, x - w - 2, y0, x + w + 3, y1, 4, "copper", 5.2); wall(c, x - w + 2, y0 + 4, x + w - 1, y1, 3.4, 27, 19, 6, (1.4, -1.2), .1); c.dim(x - w + 2, y0 + 4, x - w + 6, y1, -1.4)
    for q in (-20, 18): c.rect(x + q, y0 + 4, x + q + 3, y1, "copper", 3.4); c.rect(x + q, y0 + 4, x + q + 1, y1, "copper", 6)
    for q in (-3, 3): c.rect(x + q, y0 + 4, x + q + 1, y1, "stone", 1)
    if shut:                                                            # 不停的那几层：井口拦着一道花栅
        for q in range(-22, 24, 9): c.rect(x + q, y1 - 78, x + q + 2, y1, "gold", 4.6); c.rect(x + q, y1 - 78, x + q + 1, y1, "gold", 7.4)
        for i in range(5): q = -22 + i * 9; c.line([(x + q, y1 - 40), (x + q + 5, y1 - 54), (x + q + 10, y1 - 40), (x + q + 5, y1 - 26), (x + q, y1 - 40)], "gold", 6)
        for y in (y1 - 79, y1 - 6): c.rect(x - w + 2, y, x + w - 1, y + 3, "gold", 5); c.rect(x - w + 2, y, x + w - 1, y + 1, "gold", 8.6)
def barber(c, x0, x1, y0, y1):
    """理发店：三面圆角大镜子，三把皮椅，镜子上头各一排灯泡；当中那位正围着白布刮脸"""
    a = c.box(x0, y0, x1, y1); k = np.floor(np.clip((yy - y0) / (y1 - y0), 0, 1) * 5) / 4; c.put(a, "copper", 4.4 + k * .8); W = x1 - x0; n = 3; w = W / n
    c.rect(x0, y1 - 22, x1, y1, "wood", 4); c.rect(x0, y1 - 22, x1, y1 - 20, "stone", 9)
    for i in range(n):
        cx = round(x0 + (i + .5) * w); r = round(w * .36); t = y0 + 15; m = c.disc(cx + .5, t + r * .55, r, r * .6) | c.box(cx - r, t + r * .5, cx + r + 1, y1 - 26); o = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1); c.put(o, "gold", 6.8 - (xx > cx) * 1.4); c.put(m, "amber", 7 - np.floor(np.clip((yy - t) / 40, 0, 1) * 3) * .7); s = (xx - cx) + (yy - t) * .7; c.shade(m & (s > -4) & (s < 6), 1.6); c.shade(m & (s > 10) & (s < 13), 1.2)
        for q in range(-2, 3): c.oval(cx + q * w * .16 + .5, y0 + 7, 2.2, 2.2, "amber", 11)
        for q, h, mm in ((-9, 8, "wine"), (-4, 6, "stone"), (6, 9, "gold"), (10, 6, "glass")): c.rect(cx + q, y1 - 22 - h, cx + q + 3, y1 - 22, mm, 6); c.rect(cx + q, y1 - 22 - h, cx + q + 1, y1 - 22, mm, 9)
        b = y1; c.rect(cx - 2, b - 9, cx + 3, b, "gold", 6); c.rect(cx - 9, b - 2, cx + 10, b, "gold", 7.4); c.rect(cx - 10, b - 14, cx + 11, b - 8, "wine", 5); c.rect(cx - 10, b - 14, cx + 11, b - 13, "wine", 8); c.poly([(cx - 9, b - 14), (cx + 10, b - 14), (cx + 9, b - 36), (cx - 8, b - 36)], "wine", 4); c.poly([(cx - 9, b - 14), (cx - 3, b - 14), (cx - 3, b - 36), (cx - 8, b - 36)], "wine", 6.4); c.rect(cx - 5, b - 42, cx + 6, b - 37, "wine", 5.4); c.rect(cx - 13, b - 21, cx - 9, b - 18, "gold", 7); c.rect(cx + 10, b - 21, cx + 14, b - 18, "gold", 5)
    crowd(c, [("羊2", round(x0 + W * .5) - 20, y1, 0, 1, "r", .5)]); cx = round(x0 + W * .5); c.oval(cx + 1, y1 - 40, 6, 6.4, "skin", 6); c.oval(cx - 1, y1 - 42, 3.6, 4, "skin", 8); c.poly([(cx - 9, y1 - 34), (cx + 11, y1 - 34), (cx + 15, y1 - 8), (cx - 13, y1 - 8)], "cloth", 8.4); c.poly([(cx + 3, y1 - 34), (cx + 11, y1 - 34), (cx + 15, y1 - 8), (cx + 5, y1 - 8)], "cloth", 6.4); c.rect(cx - 4, y1 - 38, cx + 6, y1 - 35, "cloth", 10.6)
def pole(c, x, y0, y1, turn=0):
    """理发店门口那根转着的彩条筒（这里画第 0 格，转起来归 stir.gd）"""
    note("pole", x, y0, y1 - y0); c.rect(x - 5, y0, x + 6, y1, "gold", 3); u = (xx - x + 4) / 9; a = c.box(x - 4, y0 + 5, x + 5, y1 - 5); s = np.floor(((yy - y0) + (xx - x) * .9 + turn) / 5) % 3; c.put(a, "cloth", 8.6 - np.abs(u - .3) * 3); q = a & (s == 0); c.put(q, "wine", 6.6 - np.abs(u - .3) * 3); q = a & (s == 1); c.put(q, "stone", 5.8 - np.abs(u - .3) * 3)
    for y in (y0, y1 - 5): c.rect(x - 6, y, x + 7, y + 5, "gold", 6); c.rect(x - 6, y, x + 7, y + 1, "gold", 9.4)
    c.oval(x + .5, y0 - 3, 4, 4, "gold", 7); c.oval(x - .5, y0 - 4, 2, 2, "gold", 10)
def flowers(c, x0, x1, y0, y1):
    """花店：一级一级的木阶，一桶一桶的花挤着摆，颜色只在酒红、粉、米白里走"""
    a = c.box(x0, y0, x1, y1); c.put(a, "amber", 3 + np.floor((yy - y0) / (y1 - y0) * 4) * .7); r = rng(x0, 77); c.shade(a & (np.hypot((xx - (x0 + x1) / 2) / 40, (yy - y0) / 40) < 1), 1.4)
    for j, (b, s) in enumerate(((y1 - 44, 13), (y1 - 22, 15), (y1, 17))):
        c.rect(x0, b, x1, b + 2, "wood", 6); c.rect(x0, b + 2, x1, b + 4, "wood", 2); x = x0 + 4 + j * 3
        while x < x1 - 9:
            m, l = [("wine", 6.4), ("leaf", 8), ("cloth", 9), ("wine", 4.6), ("skin", 8.6), ("leaf", 6)][int(r.integers(6))]; h = r.integers(8, 13); c.poly([(x - 5, b - 9), (x + 6, b - 9), (x + 4, b), (x - 3, b)], "stone", 5.4); c.poly([(x - 5, b - 9), (x - 1, b - 9), (x - 1, b), (x - 3, b)], "stone", 7.6)
            for q in range(5): c.line([(x, b - 8), (x + (q - 2) * 2.2, b - 8 - h * .7)], "leaf", 1.6)
            for q in range(9): u, v = r.uniform(-7, 7), r.uniform(-h - 3, -h + 5); c.oval(x + u, b - 6 + v, 2, 1.8, m, l + (u < 0) * 1.2 - (v > -h + 2) * 1.4)
            x += s + int(r.integers(-2, 3))
def shoes(c, x, y, m="cloth", l=3, up=False):
    """一双摆在门口的鞋"""
    for q in (0, 9):
        c.poly([(x + q, y), (x + q, y - 5), (x + q + 3, y - 5), (x + q + 8, y - 2), (x + q + 8, y)], m, l); c.line([(x + q, y - 5), (x + q + 3, y - 5), (x + q + 7, y - 3)], m, l + 3.6); c.rect(x + q, y - 1, x + q + 8, y, "cloth", 1)
        if up: c.rect(x + q, y - 12, x + q + 4, y - 4, m, l); c.rect(x + q, y - 12, x + q + 1, y - 4, m, l + 3)
def room_door(c, x, y, w=30, h=66, n="", ajar=0, l=3.8):
    """客房门：深木板、铜号牌、门楣上一条横窗。ajar：开了一条缝，光漏在地上"""
    c.rect(x - w // 2 - 4, y - h - 14, x + w // 2 + 4, y, "stone", 5); c.rect(x - w // 2 - 4, y - h - 14, x + w // 2 + 4, y - h - 12, "stone", 8); c.rect(x + w // 2 + 2, y - h - 12, x + w // 2 + 4, y, "stone", 3); c.rect(x - w // 2, y - h - 11, x + w // 2, y - h - 2, "amber" if ajar else "glass", 7.4 if ajar else 2.4); c.rect(x, y - h - 11, x + 1, y - h - 2, "wood", 3); c.rect(x - w // 2, y - h, x + w // 2, y, "wood", l); c.rect(x - w // 2, y - h, x - w // 2 + 1, y, "wood", l + 2.4)
    for q0, q1 in ((.1, .46), (.56, .92)): c.rect(x - w // 2 + 5, y - h + h * q0, x + w // 2 - 5, y - h + h * q1, "wood", l - 1.2); c.rect(x - w // 2 + 5, y - h + h * q1 - 1, x + w // 2 - 5, y - h + h * q1, "wood", l + 2)
    c.oval(x + w // 2 - 4, y - h * .46, 1.8, 1.8, "gold", 9)
    if ajar: c.rect(x - w // 2, y - h, x - w // 2 + ajar, y, "amber", 8); c.rect(x - w // 2, y - h, x - w // 2 + 2, y, "amber", 10); c.rect(x - w // 2 + ajar, y - h, x - w // 2 + ajar + 2, y, "wood", l + 3)
    n and text(c, n, x, y - h + 1, "gold", 8, 12, 0)
def bigpane(c, x0, x1, y, j):
    """公寓正中那一列客厅的大窗"""
    on = j in (1, 2); frame(c, x0 - 3, y - 46, x1 + 3, y + 2, 3, "copper", 5); g = c.box(x0, y - 43, x1, y - 1); c.put(g, "amber" if on else "glass", (5 if on else 2) + np.floor((yy - y + 43) / 43 * 3) * .8)
    if on: t = K(c.w, c.h); chandelier(t, (x0 + x1) // 2, y - 40, 18, 1); crowd(t, [(("河马2", "长颈2")[j - 1], (x0 + x1) // 2 + (9 if j == 1 else -8), y + 30, 0, 1, "l", .4)]); t.m[~g] = 0; c.over(t); goods.curtain(c, x0, x0 + 8, y - 43, y - 1, 0); goods.curtain(c, x1 - 8, x1, y - 43, y - 1, 1)
    [c.rect(x0 + (x1 - x0) * q, y - 43, x0 + (x1 - x0) * q + 2, y - 1, "copper", 4.6) for q in (.33, .66)]; c.rect(x0, y - 30, x1, y - 29, "copper", 5); gleam(c, x0, y - 43, x1, y - 1, j, .9); molding(c, x0 - 6, x1 + 6, y + 2, ((2, 7.4, 1), (3, 4.6, 0)), cast=3); balustrade(c, x0 - 4, x1 + 4, y + 2, 13, "copper", 4.6, 6, 200)
def landing(c, x0, x1, p0, p1, y, F):
    """歇脚台：台板压着一道垫石，垫石压着墩子，墩子两级脚落地"""
    from . import plane as PL; PL.corner(c, p0, p1, y + 18, F, 4.2, 77, 1); PL.foot(c, p0, p1, F, 4.2); slab(c, x0, x1, y, 5, 4.2, 9)
    for o, a, b in ((5, 19, 23), (2, 23, 26)): c.rect(p0 - o, y + a, p1 + o, y + b, "stone", 5); c.rect(p0 - o, y + a, p1 + o, y + a + 1, "stone", 7); c.rect(p1 + o - 3, y + a + 1, p1 + o, y + b, "stone", 3.2)
    c.shade(c.box(p0, y + 26, p1, y + 29), -1)
def oriel(c, x0, x1, T, B):
    """凸出来的一条窗间墙：从檐口底下一整根下来，两边的棱不断；底下一道收口的线脚，三只牛腿托着，牛腿脚踩在二楼的腰线上"""
    c.rect(x0, T, x1, B, "stone", 4.8); c.rect(x0, T, x0 + 2, B, "stone", 7); c.rect(x1 - 3, T, x1, B, "stone", 3); c.shade(c.box(x1, T, x1 + 5, B), -1.4); c.shade(c.box(x1 + 5, T, x1 + 8, B), -.6)
    c.shade(c.box(x0 + 3, B + 5, x1 + 5, B + 14), -1.5)                 # 底下背光的一截
    for x in (x0 + 2, (x0 + x1) // 2 - 4, x1 - 11): [c.rect(x + i, B + 5 + a, x + 9 - i, B + 5 + b, "stone", 4.8 - i * .5) for i, (a, b) in enumerate(((0, 4), (4, 7), (7, 9)))]; c.rect(x, B + 5, x + 1, B + 9, "stone", 7); c.rect(x + 1, B + 9, x + 2, B + 12, "stone", 6.4); c.rect(x + 7, B + 6, x + 9, B + 9, "stone", 2.8)
    for o, a, b, l in ((1, 0, 2, 5.4), (3, 2, 5, 4.6)): c.rect(x0 - o, B + a, x1 + o, B + b, "stone", l); c.rect(x0 - o, B + a, x1 + o, B + a + 1, "stone", l + 2.4); c.rect(x1 + o - 3, B + a + 1, x1 + o, B + b, "stone", 3)
    c.rect(x0 - 3, B + 4, x1 + 3, B + 5, "stone", 2.4)
def hotel(c, X0, X1, T, F, rows, dx=34):
    """公寓的墙面：每隔两扇一根壁柱，窗有亮有暗，亮着的有人、有帘子"""
    wall(c, X0, T, X1, F, 3.8, 48, 28, 17, (.2, -.3)); r = rng(X0, T); who = iter(("鹭3", "兔2", "鼹", "蛾3", "鸮", "牛2", "蜗牛3") * 3)
    cols = list(range(X0 + 18, X1 - 22, dx)); bay = len(cols) // 2
    b0, b1, B = cols[bay] - 8, cols[bay + 1] + 26, rows[-1] + 10; oriel(c, b0, b1, T - 14, B)          # 一直顶到檐口底下
    for j, y in enumerate(rows):
        for i, x in enumerate(cols):
            if i in (bay, bay + 1): bigpane(c, cols[bay], cols[bay + 1] + 18, y, j) if i == bay else None; continue
            if (i + j * 3) % 7 == 5: continue                              # 空着的一格，墙歇一歇
            on = r.random() < .42; frame(c, x - 3, y - 42, x + 21, y + 2, 3, "copper", 4.6); g = c.box(x, y - 39, x + 18, y - 1); c.put(g, "amber" if on else "glass", (4.8 if on else 2) + np.floor((yy - y + 39) / 39 * 3) * .7); k = r.random()
            if on and k < .5: t = K(c.w, c.h); crowd(t, [(next(who), x + 9, y + 20, 0, 1 if k < .25 else -1, "l", .4)]); t.m[~g] = 0; c.over(t)
            if on and k > .4: goods.curtain(c, x, x + 6, y - 39, y - 1, 0); goods.curtain(c, x + 13, x + 18, y - 39, y - 1, 1)
            c.shade(g & (yy < y - 35), -1.8); c.rect(x + 9, y - 39, x + 10, y - 1, "copper", 4); c.rect(x, y - 24, x + 18, y - 23, "copper", 5); gleam(c, x, y - 39, x + 18, y - 1, x + y, .9); molding(c, x - 5, x + 23, y + 2, ((2, 7.4, 1), (2, 4.6, 0)), cast=3)
            if j % 2 == 0: c.poly([(x - 5, y - 45), (x + 9, y - 53), (x + 23, y - 45)], "stone", 5.4); c.line([(x - 5, y - 45), (x + 9, y - 53), (x + 23, y - 45)], "stone", 8.4); c.rect(x - 6, y - 45, x + 24, y - 42, "stone", 5.8); c.rect(x - 6, y - 45, x + 24, y - 44, "stone", 7.6); c.rect(x - 6, y - 43, x + 24, y - 42, "stone", 3)      # 三角楣坐在一条横石上，横石压着窗框
def old_street():
    """x 0–730，y 1040–1612。老街 550，歇脚台 470，外廊 370，快梯屋顶 210"""
    oy = 1040; c = room(730, 572); F, P, G, R = 550, 470, 370, 210; t0 = G + SLAB
    # 公寓：八层窗，只画看得见的
    from . import plane as P_; P_.face(c, c.box(0, 52, 344, 66)); hotel(c, 0, 344, 66, F, (128, 196, 264, 332), 40); molding(c, 0, 346, 40, ((3, 7.4, 6), (4, 5, 3), (3, 6.4, 3), (2, 4, 0)), cast=0); balustrade(c, 0, 344, 40, 16, "stone", 4.4, 8, 86); P_.cast(c, 0, 344, 52, 7)
    e = c.box(341, 66, 344, F); c.shade(e, 1.5); c.shade(c.box(340, 66, 341, F), -.9); molding(c, 0, 346, 356, ((2, 7.4, 3), (5, 4.8, 1), (2, 6.4, 2)), cast=6); c.rect(0, 363, 344, 364, "gold", 6.8)
    wall(c, 0, 365, 344, F, 3.7, 52, 30, 19, (.1, -.6)); c.rect(0, F - 12, 344, F, "stone", 2.8); c.rect(0, F - 12, 344, F - 11, "stone", 6)
    # 西头：廊子到这里断开，外头是城
    opening(c, 0, 58, 392, F, None, 22); column(c, 66, 372, F, 18, "stone", 4.6, True, "gold", .1)
    # 门厅：一对铜门，左右各一扇看得见钥匙格子的窗
    fascia(c, 84, 224, 384, 20, "公寓", "wine"); door2(c, 132, 178, 424, F, 4.6)
    for x0, x1, who in ((86, 120, "鸮2"),):
        frame(c, x0, 422, x1, F - 14, 3); coffer(c, x0 + 3, x1 - 3, 425, F - 17, x0, 5); who and crowd(c, [(who, (x0 + x1) // 2, F - 16, 0, 1, "l", .5)])
        if not who:
            for i in range(4):
                for j in range(5): q, y = x0 + 5 + i * 6, 440 + j * 11; c.rect(q, y, q + 5, y + 9, "wood", 2.4); c.rect(q + 1, y + 2, q + 3, y + 6, "gold", 8 - (i + j) % 3)
        c.rect(x0 + 3, F - 38, x1 - 3, F - 17, "wood", 3.6); c.rect(x0 + 3, F - 38, x1 - 3, F - 36, "gold", 7); gleam(c, x0 + 3, 425, x1 - 3, F - 38, x0, 1)
    for x in (126, 184): column(c, x, 414, F, 12, "stone", 4.6, False, "gold", .1)
    from . import bays, plane; bays.loggia(c, 254, 330, 388, F, 61, plane.SRC[0])      # 12-30：梯子后头的空墙打通，后面是城
    # 外头那道梯：两段折上去。歇脚台 210–264，压在一根落地的墩子上；墩子就是后头那道敞廊的左边那根墙垛加厚的一截。
    # 台子左沿离门柱 16 格，中间是墙；左头的望柱和扶手在 rails.mid，人站在它后头
    flight(c, 330, F, 254, P, 10, 4.6); landing(c, 210, 264, 224, 254, P, F); flight(c, 254, P, 350, G, 12, 4.8, 9)
    # 楼缝：公寓和理发店中间，从地到天
    c.m[c.cut(346, 0, 470, G)] = 0; balustrade(c, 352, 470, G, 21, "stone", 4.4, 8, 200)
    # 理发店，头顶是外廊的地
    wall(c, 344, t0, 730, F, 3.8, 40, 25, 29, (0, -.5)); c.rect(344, F - 9, 730, F, "stone", 2.9); c.rect(344, F - 9, 730, F - 8, "stone", 6.2); slab(c, 346, 700, G, 9); molding(c, 346, 700, t0, ((2, 6.8, 0), (4, 4.6, 0)), cast=5)
    fascia(c, 356, 468, 404, 20, "理发", "wood", 412); q = shopbox(c, 372, 468, 430, F, 5, 16); barber(c, *q); gleam(c, q[0], q[2], q[1], q[3], 4, .6); pole(c, 361, 446, 496)
    # 快梯的井
    cage(c, 500, t0 + 6, F); cage(c, 500, R + SLAB, G)
    # 花店：门口的桶摆到街上来
    for i in range(8): w = 17; x = 548 + i * w; m, l = ("leaf", 5) if i % 2 == 0 else ("cloth", 8.4); c.poly([(x, 428), (x + w, 428), (x + w, 438), (x + w * .5, 443), (x, 438)], m, l); c.rect(x, 428, x + w, 429, m, l + 1.8)
    fascia(c, 544, 676, 406, 20, "花", "wood"); q = shopbox(c, 552, 646, 446, F, 5, 12); flowers(c, *q); gleam(c, q[0], q[2], q[1], q[3], 7, .8); room_door(c, 664, F, 22, 74, "", 0, 4.6); c.dim(548, 443, 684, 450, -1.4)
    for x in (540, 686): column(c, x, t0 + 6, F, 14, "stone", 4.6, True, "gold", .1)
    # 外廊：三扇客房门，一扇开着缝
    wall(c, 530, R + SLAB, 706, G, 3.9, 44, 26, 33, (.1, -.4)); c.rect(530, G - 8, 706, G, "stone", 2.9); c.rect(530, G - 8, 706, G - 7, "stone", 6); molding(c, 470, 704, R + SLAB, ((2, 6.8, 0), (4, 4.6, 0)), cast=5)
    room_door(c, 560, G, 30, 66); room_door(c, 612, G, 30, 66, "", 8); room_door(c, 664, G, 30, 66); shoes(c, 572, G); shoes(c, 676, G, "wine", 4, True); wash(c, 586, G - 58, 15, 26, 1.5); arm(c, 586, G - 66); wash(c, 638, G - 58, 15, 26, 1.5); arm(c, 638, G - 66)
    # 快梯屋顶：一座铜顶的亭子罩着井口；往东一级矮墙，两盆柏树，一张长椅
    c.m[c.cut(470, 0, 730, R)] = 0; slab(c, 464, 660, R, 11); x = 500; cage(c, x, R - 92, R, 27, False); c.rect(x - 33, R - 100, x + 34, R - 90, "copper", 4.8); molding(c, x - 32, x + 33, R - 102, ((2, 8.4, 3), (4, 5.4, 1), (2, 7, 2)), "copper", cast=3); a = c.disc(x + .5, R - 102, 31, 27) & (yy < R - 102); u = (xx - x) / 31; c.put(a, "copper", 4.6 + np.select([u < -.6, u < -.2, u < .25, u < .6], [2, 1.2, 0, -1], -2)); [c.shade(a & (np.abs(u - k * np.sqrt(np.clip(1 - ((R - 102 - yy) / 27) ** 2, 0, 1))) < .035), -1.6) for k in (-.66, -.3, .1, .5, .8)]; c.rect(x - 2, R - 136, x + 3, R - 128, "gold", 7); c.oval(x + .5, R - 139, 3, 3, "gold", 9)
    balustrade(c, 540, 640, R, 18, "stone", 4.4, 8, 200); cypress(c, 552, R, 46, 9, 21); bench(c, 592, R); c.m[c.cut(704, 0, 730, 330)] = 0; c.m[c.cut(700, G - 40, 730, F + 22)] = 0
    slab(c, 0, 700, F, 15); stopper(c, 38, F, 44); return c, 0, oy
def bench(c, x, y):
    c.rect(x - 20, y - 11, x + 21, y - 8, "wood", 6); c.rect(x - 20, y - 11, x + 21, y - 10, "wood", 9); [(c.rect(x - 20, y - q, x + 21, y - q + 3, "wood", 5), c.rect(x - 20, y - q, x + 21, y - q + 1, "wood", 7.6)) for q in (24, 18)]
    for q in (-18, 16): c.rect(x + q, y - 25, x + q + 2, y, "copper", 5); c.rect(x + q, y - 25, x + q + 1, y, "copper", 8); c.line([(x + q, y - 17), (x + q + (6 if q < 0 else -5), y - 17)], "copper", 7)
def table(c, x, y, lit=False, cups=2, chairs=(-1, 1)):
    """茶座：铺白布的小圆桌，两把弯脚铜椅；有人坐的那张点着灯"""
    for s in chairs: X = x + s * 21; c.rect(X - 6, y - 15, X + 7, y - 12, "copper", 7); c.line([(X - 5, y - 12), (X - 6, y)], "copper", 5.4); c.line([(X + 5, y - 12), (X + 6, y)], "copper", 4); q = X + s * 6; c.line([(q, y - 13), (q + s, y - 31), (q - s * 1, y - 35)], "copper", 7, 2); c.line([(q - s * 3, y - 14), (q - s * 2, y - 28), (q, y - 33)], "copper", 5)
    c.rect(x - 1, y - 20, x + 2, y, "copper", 5); c.poly([(x - 14, y - 24), (x + 15, y - 24), (x + 12, y - 9), (x + 7, y - 12), (x + 2, y - 8), (x - 4, y - 12), (x - 10, y - 8)], "cloth", 7.4); c.poly([(x - 14, y - 24), (x - 5, y - 24), (x - 6, y - 11), (x - 10, y - 8)], "cloth", 9.6); c.rect(x - 15, y - 25, x + 16, y - 23, "cloth", 10)
    for i in range(cups): q = x - 8 + i * 15; c.rect(q - 2, y - 28, q + 3, y - 25, "cloth", 10.4)
    if lit: c.rect(x, y - 34, x + 1, y - 25, "gold", 7); c.poly([(x - 5, y - 32), (x + 6, y - 32), (x + 3, y - 39), (x - 2, y - 39)], "amber", 9.6); c.rect(x - 5, y - 33, x + 6, y - 32, "amber", 11)
def glasshouse(c, X0, X1, T, F):
    """玻璃花房：石头矮墙、铜骨架、一格格大玻璃，里头亮着，棕榈和垂藤挤到玻璃上。整栋楼只有它是透亮的"""
    a = c.box(X0, T, X1, F); W, H = X1 - X0, F - T; cx = (X0 + X1) // 2; k = np.hypot((cells(xx, X0, W / 8) - cx) / (W * .52), (cells(yy, T, H / 4) - (F - 60)) / (H * .8)); c.put(a, "amber", 6.6 - np.floor(np.clip(k, 0, 1.3) * 5) * .8); r = rng(91)
    t = K(c.w, c.h)
    for x, h, s in ((X0 + 34, 120, 1), (X0 + 78, 76, 0), (cx + 8, 150, 1), (X1 - 62, 92, 0), (X1 - 26, 134, 1)):      # 棕榈：细干，叶子往四面弯下来
        t.line([(x, F), (x + 3, F - h * .5), (x, F - h)], "wood", 3.4, 4); t.line([(x - 1, F), (x + 2, F - h * .5), (x - 1, F - h)], "wood", 6)
        for i in range(11):
            u = math.pi * (.02 + .96 * i / 10); L_ = r.uniform(26, 38); P = [(x + math.cos(u) * L_ * q, F - h - math.sin(u) * L_ * q * 1.05 + 22 * q * q) for q in np.linspace(0, 1, 7)]; l = 2.4 + (math.cos(u) < 0) * 1.6 + r.uniform(-.4, .6); up = [(p, y - 3.4 * math.sin(q * 3.14)) for (p, y), q in zip(P, np.linspace(0, 1, 7))]; dn = [(p, y + 4.6 * math.sin(q * 3.14)) for (p, y), q in zip(P, np.linspace(0, 1, 7))]; t.poly(up + dn[::-1], "leaf", l); t.line(up, "leaf", l + 2.2)
    for i in range(16): x = r.uniform(X0 + 8, X1 - 8); boughs(t, x, F - r.uniform(2, 16), r.uniform(12, 20), 16, i, 3.3, 6.1, (0, -1), 1.6)
    for i in range(9): x = X0 + 14 + i * 29; h = r.uniform(18, 54); t.line([(x, T), (x + 2, T + h * .6), (x, T + h)], "leaf", 3); [t.oval(x + r.uniform(-4, 5), T + h * q, 3, 2.4, "leaf", 3.4 + r.uniform(-.6, 1.6)) for q in np.linspace(.1, 1, 9)]
    t.m[~a] = 0; c.over(t); [globe(c, x, T + 40 + (i % 2) * 16, 5) or c.rect(x, T, x + 1, T + 32 + (i % 2) * 16, "copper", 4) for i, x in enumerate((X0 + 56, cx - 24, X1 - 84))]
    s = (xx - X0) + (yy - T) * .6                                         # 玻璃：几道斜着扫过去的反光
    for p, w in ((18, 26), (52, 6), (170, 18), (236, 9)): c.shade(a & (s > p) & (s < p + w), .9)
    n = 8
    for i in range(n + 1): x = round(X0 + W * i / n); c.rect(x - 1, T, x + 2, F, "copper", 4.4); c.rect(x - 1, T, x, F, "copper", 7.6)
    for y in (T + 46, T + 108, F - 62): c.rect(X0, y, X1, y + 2, "copper", 4.4); c.rect(X0, y, X1, y + 1, "copper", 7.6)
    for i in range(n): x = X0 + W * i / n; w = W / n; [c.line([(x + 1, T + 46), (x + w * .5, T + 34), (x + w - 1, T + 46)], "copper", 7), c.line([(x + 1, T + 47), (x + w * .5, T + 35), (x + w - 1, T + 47)], "copper", 4)]
    stone(c, X0 - 3, F - 16, X1 + 3, F, 4.4, 34, 16, 3, sheen=(), vein=.2); c.rect(X0 - 4, F - 18, X1 + 4, F - 15, "stone", 7.4); c.rect(X0 - 4, F - 18, X1 + 4, F - 17, "stone", 9.4)
    d0, d1 = cx - 32, cx + 1; c.rect(d0 - 4, F - 84, d1 + 4, F, "copper", 5); c.rect(d0 - 4, F - 84, d1 + 4, F - 82, "copper", 9); c.rect(d0, F - 80, d1, F, "amber", 7.6); c.shade(c.box(d0, F - 80, d1, F) & (((xx - d0) + (yy - F) * .6) % 26 < 8), 1.2); [c.rect(x, F - 80, x + 2, F, "copper", 5) for x in (d0, (d0 + d1) // 2, d1 - 2)]; c.rect(d0, F - 24, d1, F - 22, "copper", 6); c.rect((d0 + d1) // 2 - 3, F - 44, (d0 + d1) // 2 - 1, F - 34, "gold", 10); c.rect((d0 + d1) // 2 + 3, F - 44, (d0 + d1) // 2 + 5, F - 34, "gold", 8)
def telescope(c, x, y):
    """投币望远镜：三脚铜架，筒子斜着对准东边那座金楼"""
    for q, l in ((-10, 5), (0, 7), (9, 4)): c.line([(x, y - 30), (x + q, y)], "copper", l, 2)
    c.rect(x - 3, y - 36, x + 4, y - 28, "copper", 6); c.rect(x - 3, y - 36, x - 1, y - 28, "copper", 9); c.poly([(x - 18, y - 36), (x - 16, y - 42), (x + 22, y - 56), (x + 26, y - 47)], "gold", 5.4); c.poly([(x - 17, y - 39), (x - 16, y - 42), (x + 22, y - 56), (x + 23, y - 53)], "gold", 9); c.poly([(x + 20, y - 57), (x + 25, y - 59), (x + 30, y - 47), (x + 25, y - 45)], "gold", 7); c.line([(x + 28, y - 57), (x + 31, y - 48)], "glass", 11, 2); c.rect(x - 22, y - 40, x - 16, y - 35, "wood", 4)
def roofs():
    """x 690–1290，y 680–1170。茶座 490，花房顶 275，望台 100。脚下的楼板归店街那张画"""
    ox, oy = 690, 680; c = room(600, 510); F, S, V = 490, 275, 100; X = lambda v: v - ox
    glasshouse(c, X(934), X(1168), S + 24, F); c.m[c.cut(X(1171), S, X(1200), F)] = 0
    # 花房顶：石头檐口，四面敞着的望楼立在上面
    slab(c, X(926), X(1226), S, 21, 4.4, 12); t = molding(c, X(930), X(1222), S + 22, ((2, 7, 2), (3, 5, 0)), cast=5); ladder(c, X(1184), S - 14, F)
    balustrade(c, X(930), X(964), S, 19, "stone", 4.4, 8, 200); balustrade(c, X(972), X(1026), S, 19, "stone", 4.4, 8, 200); balustrade(c, X(1140), X(1170), S, 19, "stone", 4.4, 8, 200)
    for a, b in ((972, 1026), (1042, 1122), (1138, 1206)): m = (a + b) / 2; hw = (b - a) / 2 + 2; q = c.box(X(a) - 2, V + 24, X(b) + 2, V + 52) & ~c.disc(X(m), V + 58, hw - 1, 30); wall(c, 0, 0, 1, 1); c.put(q, "stone", 4.4); e = q & ~(np.roll(q, -1, 0) & np.roll(q, 1, 1) & np.roll(q, -1, 1)) & c.disc(X(m), V + 58, hw + 1, 32); c.put(e, "gold", 7)
    for q in (964, 1034, 1130): column(c, X(q), V + 22, S, 16, "stone", 4.6, True, "gold", .1)
    drop(c, X(999), V + 28, 10); drop(c, X(1172), V + 28, 10); ladder(c, X(1080), V - 14, S)
    # 望台：东头接廊桥的门亭和墙垛，画在 bridge.py
    slab(c, X(954), X(1256), V, 23, 4.4, 13)
    balustrade(c, X(962), X(1066), V, 20, "stone", 4.6, 8, 96); balustrade(c, X(1096), X(1200), V, 20, "stone", 4.6, 8, 132); telescope(c, X(1158), V); lamppost(c, X(980), V, 84); cypress(c, X(1030), V, 44, 9, 31)
    # 茶座：三张桌，只有一张还点着灯
    balustrade(c, X(716), X(926), F, 21, "stone", 4.4, 8, 100); table(c, X(768), F, True); table(c, X(842), F, False, 1, (1,)); cypress(c, X(724), F, 60, 11, 35); topiary(c, X(900), F, 38, .8)
    c.m[F:] = 0; return c, ox, oy
