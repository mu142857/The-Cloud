"""正中：广场、高台、大台阶、柱廊大门、喷泉的石头部分、天桥。水在 water.py。"""
from .kit import Can, rng
from .parts import *
from . import layout as L
G = L.MID

def column(c, x, y0, y1, w, l, seed):
    """圆柱：竖着分五条亮暗，左边吃光；柱头两层、柱础两层，根上被台沿的灯照亮"""
    c.shade(x + w, y0, x + w + 9, y1, -2); r = rng(seed, x)
    for a, b, d in ((0, .1, 1), (.1, .3, 3.8), (.3, .54, 1.2), (.54, .78, -1.6), (.78, .93, -3.6), (.93, 1, -1.6)): c.rect(round(x + w * a), y0, round(x + w * b), y1, "gold", l + d)
    for q in (.22, .47, .71): c.rect(round(x + w * q), y0 + 14, round(x + w * q) + 1, y1 - 16, "gold", l - 1.6)
    for f, d in ((.62, .9), (.36, 1.1), (.16, .9)): t = y1 - (y1 - y0) * f * r.uniform(.9, 1.1); c.add(c.mask([(x, y1), (x, t + 8), (x + w * .5, t), (x + w, t + 12), (x + w, y1)]), d)
    c.rect(x - 5, y0, x + w + 5, y0 + 5, "gold", l + 2); c.rect(x - 5, y0, x + w + 5, y0 + 1, "gold", 14); c.rect(x - 3, y0 + 5, x + w + 3, y0 + 10, "gold", l + .5); c.rect(x - 1, y0 + 10, x + w + 1, y0 + 12, "gold", l + 2.4); c.rect(x - 1, y0 + 12, x + w + 1, y0 + 13, "gold", l - 2)
    c.rect(x - 3, y1 - 12, x + w + 3, y1 - 6, "gold", l + 2.6); c.rect(x - 6, y1 - 6, x + w + 6, y1, "gold", l + 3.4); c.rect(x - 6, y1 - 6, x + w + 6, y1 - 5, "gold", 15); c.rect(x + w - 2, y1 - 12, x + w + 6, y1 - 1, "gold", l)

def portal(c):
    """正门：关着的两扇铜金大门，一格格浮雕；门头一道扇形"""
    x0, x1, y0, y1 = G - 42, G + 42, 908, 1032
    c.rect(x0 - 12, y0 - 16, x1 + 12, y1, "gold", 7.4); c.rect(x0 - 12, y0 - 16, x0 - 8, y1, "gold", 10.5); c.rect(x1 + 7, y0 - 16, x1 + 12, y1, "gold", 4.5); c.rect(x0 - 12, y0 - 16, x1 + 12, y0 - 14, "gold", 14)
    c.rect(x0 - 3, y0 - 5, x1 + 3, y1, "gold", 1.6)
    for k in range(9):                                               # 门头的扇
        a, b = G - 40 + k * 80 / 9, G - 40 + (k + 1) * 80 / 9; m = (a + b) / 2; up = 24 - abs(k - 4) * 2.6
        c.poly([(G + (a - G) * .3, y0 + 25), (a, y0 + 25 - up * .8), (m, y0 + 24 - up), (b, y0 + 25 - up * .8), (G + (b - G) * .3, y0 + 25)], "gold", 8 + (k % 2) * 2 - k * .35)
    c.rect(x0, y0 + 25, x1, y0 + 29, "gold", 11); c.rect(x0, y0 + 25, x1, y0 + 26, "gold", 15); c.rect(x0, y0 + 28, x1, y0 + 29, "gold", 4)
    for s in (0, 1):
        a = x0 + s * 42; c.rect(a, y0 + 29, a + 42, y1, "gold", 5.6 - s * .8)
        c.rect(a, y0 + 29, a + 2, y1, "gold", 8.5); c.rect(a + 40, y0 + 29, a + 42, y1, "gold", 3)
        for j in range(4):
            for i in range(2):
                p, q = a + 5 + i * 17, y0 + 34 + j * 23; c.rect(p, q, p + 14, q + 19, "gold", 3.4); c.rect(p, q + 17, p + 14, q + 19, "gold", 8.6 - s); c.rect(p + 12, q, p + 14, q + 18, "gold", 7 - s)
                c.poly([(p + 2, q + 15), (p + 7, q + 3), (p + 12, q + 15)], "gold", 6.4 - s); c.poly([(p + 7, q + 3), (p + 12, q + 15), (p + 7, q + 15)], "gold", 4.6 - s)
    c.rect(G - 1, y0 + 29, G + 1, y1, "gold", 1)
    for s in (-1, 1): c.rect(G + s * 6 - 1, y0 + 66, G + s * 6 + 2, y0 + 88, "gold", 12); c.rect(G + s * 6 + 1, y0 + 67, G + s * 6 + 2, y0 + 88, "gold", 7)

def podium(c):
    """大楼的底座：柱廊、正门、檐部。宽过一屏，只有这里站得到跟前"""
    x0, x1 = G - 352, G + 352
    c.rect(x0 + 20, 880, x1 - 20, 1034, "gold", 3.2); c.fall(x0 + 20, 884, x1 - 20, 1034, -1.6, 1.2, 4, 2); c.grain(x0 + 20, 884, x1 - 20, 1034, .8, (16, 7), .2, 4)
    xs = [G + s * q for q in (64, 142, 220, 298) for s in (-1, 1)]
    for q in (103, 181, 259):                                         # 柱间的长窗：黑玻璃，里面有一点点楼梯间的光
        for s in (-1, 1):
            x = G + s * q - 14; c.rect(x - 4, 906, x + 32, 1012, "gold", 5.4); c.rect(x - 4, 906, x + 32, 907, "gold", 9); c.rect(x, 910, x + 28, 1008, "iron", .6)
            c.poly([(x, 910), (x + 17, 910), (x, 952)], "iron", 2); c.poly([(x + 28, 960), (x + 28, 1008), (x + 8, 1008)], "iron", 1.4)
            for k in (9, 18): c.rect(x + k, 910, x + k + 1, 1008, "gold", 3.4)
            for k in (934, 966): c.rect(x, k, x + 28, k + 2, "gold", 4.4)
            c.rect(x - 6, 1008, x + 34, 1012, "gold", 8.6); c.rect(x - 6, 1008, x + 34, 1009, "gold", 12)
            c.cone(x + 14, 1012, 1034, 12, 20, 1, 1)
    portal(c)
    c.shade(x0, 884, x1, 900, -2); c.shade(x0, 884, x1, 890, -1.5)
    for i, x in enumerate(xs): column(c, x - 13, 884, 1034, 26, 6.6 if abs(x - G) < 200 else 6, i)
    for s in (-1, 1):                                                 # 两头的墩子
        a, b = sorted((G + s * 326, G + s * 372)); l = 6.6 if s < 0 else 5
        c.shade(b, 850, b + 6, 1034, -1.6); c.rect(a, 846, b, 1036, "gold", l); c.rect(a, 846, a + 5, 1036, "gold", l + 2.2); c.rect(b - 7, 846, b, 1036, "gold", l - 2.4)
        for f, d in ((.7, 1), (.42, 1.2), (.18, 1)): t = 1036 - 180 * f; c.add(c.mask([(a, 1036), (a, t + 10), (a + 12, t), (b - 7, t + 18), (b, t + 30), (b, 1036)]), d)
        for q in (872, 996): c.rect(a, q, b, q + 3, "gold", l + 2.6); c.rect(a, q + 3, b, q + 4, "gold", l - 2.4)
        c.rect(a + 12, 890, b - 14, 984, "gold", l - 1.6); c.rect(a + 12, 890, a + 14, 984, "gold", l - 3); c.rect(a + 12, 982, b - 14, 984, "gold", l + 2.4)
        for k in range(5): c.poly([(a + 16, 978 - k * 17), ((a + b - 2) / 2, 966 - k * 17), (b - 18, 978 - k * 17), (b - 18, 973 - k * 17), ((a + b - 2) / 2, 961 - k * 17), (a + 16, 973 - k * 17)], "gold", l + 1.4)
    # 檐部：三道，一道比一道往外，上面压着一排低矮的女儿墙
    c.rect(x0, 866, x1, 884, "gold", 7); c.rect(x0, 866, x1, 867, "gold", 11); c.rect(x0, 874, x1, 875, "gold", 4.6); c.rect(x0, 881, x1, 884, "gold", 3.6)
    for i in range(int(x0) + 10, int(x1) - 14, 22): c.poly([(i, 881), (i + 7, 869), (i + 14, 881)], "gold", 9); c.poly([(i + 7, 869), (i + 14, 881), (i + 7, 881)], "gold", 5.4)
    band(c, x0 - 22, x1 + 22, 850, 16, "gold", 8.6, 8, 5); c.rect(x0 - 22, 852, x1 + 22, 854, "gold", 12); c.rect(x1 + 14, 852, x1 + 22, 865, "gold", 6)
    c.rect(x0 - 8, 832, x1 + 8, 850, "gold", 5); c.rect(x0 - 8, 830, x1 + 8, 834, "gold", 8.6); c.rect(x0 - 8, 830, x1 + 8, 831, "gold", 14); c.fall(x0 - 8, 835, x1 + 8, 850, -1, 2, 3, 8)
    for x in xs + [G - 349, G + 349]: c.rect(x - 9, 824, x + 9, 850, "gold", 8); c.rect(x - 9, 824, x - 6, 850, "gold", 11); c.rect(x + 5, 824, x + 9, 850, "gold", 5); c.rect(x - 11, 821, x + 11, 825, "gold", 10); c.rect(x - 11, 821, x + 11, 822, "gold", 15)

BALC = 330                                                          # 金阳台半宽
def setback(c):
    """金楼的一圈退台，和天桥一样高：下面一层鼓座，上面是大阳台，阳台后头一排柱子和关着的长窗。天桥从两头接上来"""
    D = 730; x0, x1 = G - BALC, G + BALC
    # 鼓座：一块块凹下去的金板，板上一把扇；灯藏在底座的女儿墙后头，往上打
    c.rect(x0 + 8, D, x1 - 8, 852, "gold", 4.4)
    for i in range(11):
        a = x0 + 24 + i * 57; b = a + 42; m = (a + b) // 2; v = 5.4 - (i - 5) * .12
        c.rect(a, D + 22, b, 830, "gold", v - 2.4); c.rect(a, D + 22, b, D + 25, "gold", 1.4); c.rect(a, D + 22, a + 3, 830, "gold", 1.8); c.rect(b - 2, D + 25, b, 830, "gold", v + 1.6)
        if i % 5 == 0:                                                  # 只有正中和两头三块刻着扇
            for k in (-2, 2, -1, 1, 0): c.poly([(m, 822), (m + (k - .46) * 8.2, D + 40 + abs(k) * 7), (m + k * 8.2, D + 35 + abs(k) * 7), (m + (k + .46) * 8.2, D + 40 + abs(k) * 7)], "gold", v + (2 if k < 1 else -.2)); c.line([(m + (k - .46) * 8.2, D + 40 + abs(k) * 7), (m + k * 8.2, D + 35 + abs(k) * 7)], "gold", 12 if k < 1 else 8)
        else: c.rect(a + 9, D + 34, b - 8, 818, "gold", v - .8); c.rect(a + 9, D + 34, b - 8, D + 36, "gold", 2); c.rect(b - 10, D + 36, b - 8, 818, "gold", v + 1.2); c.poly([(a + 9, 800), (b - 8, D + 44), (b - 8, D + 58), (a + 9, 816)], "gold", v + .9)
        for f, d in ((.8, 1), (.5, 1.2), (.24, 1.2)): c.add(c.mask([(a - 6, 832), (a - 2, 832 - 78 * f), (m, 832 - 86 * f), (b + 2, 832 - 70 * f), (b + 6, 832)]), d)
    for i in range(12): a = x0 + 9 + i * 57; c.shade(a + 14, D + 18, a + 18, 850, -1.6); c.rect(a, D + 18, a + 14, 850, "gold", 6.4); c.rect(a, D + 18, a + 4, 850, "gold", 10); c.rect(a + 10, D + 18, a + 14, 850, "gold", 3.2); c.add(c.mask([(a, 850), (a, 790), (a + 7, 782), (a + 14, 796), (a + 14, 850)]), 1.8)
    # 阳台后头的墙和柱子
    w = 262; T = 640; c.rect(G - w, T, G + w, D, "gold", 3.4); c.fall(G - w, T + 8, G + w, D, -1.6, 1.8, 4, 31)
    for i in range(8):
        x = G - 238 + i * 68; c.rect(x - 4, T + 20, x + 38, D - 6, "gold", 4.8); c.rect(x, T + 24, x + 34, D - 8, "iron", .5); c.poly([(x, T + 24), (x + 20, T + 24), (x, T + 58)], "iron", 1.8); c.poly([(x + 34, D - 34), (x + 34, D - 8), (x + 14, D - 8)], "iron", 1.2)
        c.rect(x + 16, T + 24, x + 18, D - 8, "gold", 4.6); c.rect(x, T + 46, x + 34, T + 48, "gold", 4.6); c.rect(x - 6, D - 9, x + 40, D - 4, "gold", 8.4); c.rect(x - 6, D - 9, x + 40, D - 8, "gold", 12)
    for i in range(9): column(c, G - 272 + i * 68 - 8 + 0, T + 6, D, 16, 6.8 if i < 5 else 6.2, 60 + i)
    c.shade(G - w, T + 14, G + w, T + 22, -1.6); band(c, G - w - 16, G + w + 16, T - 10, 18, "gold", 8, 8, 5); c.rect(G - w - 16, T - 8, G + w + 16, T - 5, "gold", 12.4); c.rect(G + w + 8, T - 8, G + w + 16, T + 7, "gold", 5)
    for i in (0, 1, 2, 6, 7, 8): x = G - 272 + i * 68; c.poly([(x - 9, T - 10), (x - 7, T - 20), (x, T - 27), (x + 7, T - 20), (x + 9, T - 10)], "gold", 9.4 if i < 5 else 7.6); c.poly([(x, T - 27), (x + 7, T - 20), (x + 9, T - 10), (x, T - 10)], "gold", 5.4); c.line([(x - 7, T - 20), (x, T - 27)], "gold", 14)
    # 阳台板：厚，上沿一道奶白
    c.shade(x0, D + 17, x1, D + 26, -1.6); c.rect(x0 - 6, D - 3, x1 + 6, D + 17, "gold", 7.4); c.rect(x0 - 6, D - 3, x1 + 6, D, "gold", 9.4); c.rect(x0 - 6, D, x1 + 6, D + 2, "gold", 14); c.rect(x0 - 6, D + 8, x1 + 6, D + 9, "gold", 4); c.rect(x0 - 6, D + 13, x1 + 6, D + 17, "gold", 3.4); c.rect(x1 - 4, D + 2, x1 + 6, D + 16, "gold", 4.4)
    for i in range(x0 + 8, x1 - 8, 22): c.poly([(i, D + 13), (i + 5, D + 9), (i + 10, D + 13)], "gold", 9)
    for s in (-1, 1):                                                 # 两头的灯墩：桥的主缆锚在这上面
        x = G + s * (BALC - 6); c.rect(x - 12, D - 52, x + 12, D, "gold", 7.4); c.rect(x - 12, D - 52, x - 7, D, "gold", 11); c.rect(x + 6, D - 52, x + 12, D, "gold", 3.6); c.rect(x + 10, D - 52, x + 11, D, "gold", 5.6); c.add(c.mask([(x - 12, D), (x - 12, D - 26), (x, D - 34), (x + 12, D - 22), (x + 12, D)]), 1.4)
        c.rect(x - 15, D - 58, x + 15, D - 52, "gold", 9); c.rect(x - 15, D - 58, x + 15, D - 57, "gold", 15); c.rect(x - 14, D - 8, x + 14, D, "gold", 9.4); c.rect(x - 14, D - 8, x + 14, D - 7, "gold", 14)
        c.poly([(x - 9, D - 72), (x + 9, D - 72), (x + 5, D - 64), (x + 6, D - 58), (x - 6, D - 58), (x - 5, D - 64)], "copper", 6); c.poly([(x - 8, D - 72), (x - 5, D - 82), (x, D - 90), (x + 5, D - 82), (x + 8, D - 72)], "amber", 12.6, True); c.poly([(x - 4, D - 72), (x, D - 84), (x + 4, D - 72)], "amber", 15, True)

def spill(c):
    """大楼的光落到别处：湿地上一汪一汪的金，台阶一级一道金边，喷泉和石墙朝着楼的面都暖过来"""
    import numpy as np
    b = (slice(1030, 1196), slice(1780, 3020)); st = c.m[b] == M["marble"]; c.k[b] |= st & (c.l[b] > 3.2)
    for a, e in ((L.N["高台西脚"], L.N["高台西"]), (L.N["高台东脚"], L.N["高台东"])):
        n = round((a[1] - e[1]) / 8)
        for i in range(n):
            x, z = sorted((a[0] + (e[0] - a[0]) * i / n, a[0] + (e[0] - a[0]) * (i + 1) / n)); y = a[1] + (e[1] - a[1]) * (i + .5) / n; l = 6.6 + 5 * i / n; c.rect(x, y, z + 1, y + 2, "gold", l); q = x if e[0] > a[0] else z - 1; c.rect(q, y + 1, q + 2, y + 9, "gold", l - 2.4)
    r = rng(91)
    for i in range(15):                                               # 湿石板上的金：几大片扁的，越靠中间越亮，别处留着石头
        x = G + (i - 7) * 74 + r.uniform(-26, 26); d = abs(x - G) / 620; w = r.uniform(46, 104) * (1.05 - d * .5); y = 1186 + (i * 7 % 5) * 5.4; h = r.uniform(2.4, 4.4)
        c.poly([(x - w, y), (x - w * .55, y - h), (x + w * .6, y - h * .9), (x + w, y), (x + w * .4, y + h), (x - w * .6, y + h * .8)], "gold", 8.2 - d * 3.2)
    c.rect(G - 560, 1214, G + 560, 1215, "gold", 7.4); c.rect(G - 820, 1214, G - 560, 1215, "gold", 5.4); c.rect(G + 560, 1214, G + 820, 1215, "gold", 5.4)

def terrace(c):
    """高台：深绿石头砌的，正面做成一层层往下跌的水；金光从上面漫下来，只到上半截"""
    x0, x1 = 2010, 2790
    c.rect(x0, 1032, x1, 1200, "marble", 3); c.fall(x0, 1050, x1, 1190, .9, -1.2, 4, 7); c.grain(x0, 1050, x1, 1190, .9, (22, 9), .35, 8); c.stains(x0, 1052, x1, 1180, 46, 9, -.8, (12, 60))
    for i in range(x0 + 14, x1 - 20, 92):
        if abs(i + 12 - G) > 250: pier(c, i, 1052, 1190, 22, "marble", 3.6, 8, 14)
    for s in (-1, 1):                                                  # 两边的壁龛，里头是铜盆
        x = G + s * 312; c.poly([(x - 20, 1168), (x - 20, 1096), (x - 13, 1080), (x, 1073), (x + 13, 1080), (x + 20, 1096), (x + 20, 1168)], "marble", 1); c.line([(x - 21, 1168), (x - 21, 1096), (x - 13, 1079), (x, 1072), (x + 13, 1079)], "marble", 5.4)
        c.poly([(x - 15, 1128), (x + 15, 1128), (x + 9, 1138), (x + 4, 1141), (x + 5, 1160), (x - 5, 1160), (x - 4, 1141), (x - 9, 1138)], "copper", 4.4); c.line([(x - 15, 1128), (x + 15, 1128)], "copper", 8); c.poly([(x + 3, 1130), (x + 14, 1130), (x + 8, 1138), (x + 4, 1141), (x + 5, 1160), (x + 1, 1160)], "copper", 2.6)
    c.rect(x0 - 6, 1032, x1 + 6, 1052, "marble", 5.4); c.rect(x0 - 6, 1032, x1 + 6, 1040, "marble", 6.4); c.rect(x0 - 6, 1040, x1 + 6, 1041, "marble", 10); c.rect(x0 - 6, 1046, x1 + 6, 1047, "marble", 3.4); c.rect(x0 - 6, 1050, x1 + 6, 1052, "marble", 2)
    c.k[1032:1053, x0 - 6:x1 + 6] = True; c.shade(x0, 1052, x1, 1060, -1.6)
    for i in range(6): c.pool(G - 301 + (i // 2) * 0 + (i * 120), 1036, 34, 4, 1, 1)

BOWLS = [(1062, 66, 24), (1094, 132, 27), (1128, 222, 25)]      # 三级水盘：上沿 y、半宽、多深
RIM = (1160, 338)                                                   # 大池子：池沿 y、半宽

def bowl(c, y, hw, t, foot, l):
    """一只贝壳口的石盘：盘底是弧的，一瓣一瓣从脚往外张，左边吃光右边背光，中间收成一根束腰的柱脚"""
    import math
    n = max(5, round(hw / 13)) | 1; f = lambda u: y + 5 + t * (1 - abs(u) ** 2.3)                       # u = -1..1 → 盘底的弧
    neck = hw * .26
    c.poly([(G - neck * 1.5, foot), (G - neck * .8, y + t + (foot - y - t) * .45), (G - neck * 1.1, y + t - 2), (G + neck * 1.1, y + t - 2), (G + neck * .8, y + t + (foot - y - t) * .45), (G + neck * 1.5, foot)], "marble", l - 1.2)
    c.poly([(G - neck * 1.5, foot), (G - neck * .8, y + t + (foot - y - t) * .45), (G - neck * 1.1, y + t - 2), (G - neck * .5, y + t - 2), (G - neck * .4, foot)], "marble", l + .6)
    c.poly([(G - hw + 2 * hw * i / 48, y) for i in range(49)] + [(G + hw - 2 * hw * i / 48, f(1 - i / 24)) for i in range(49)], "marble", l - .6)
    for i in range(n):
        a, b = -1 + 2 * i / n, -1 + 2 * (i + 1) / n; m = (a + b) / 2; k = lambda u, q: G + hw * u * q
        bot = f(m); lit = l + 1.4 - (m + 1) * 1.5
        c.poly([(k(a, 1), y + 3), (k(b, 1), y + 3), (k(b, .97), y + 3 + (f(b) - y) * .45), (k(m, .9), bot - 1), (k(a, .97), y + 3 + (f(a) - y) * .45)], "marble", lit)
        c.poly([(k(m, 1), y + 3), (k(b, 1), y + 3), (k(b, .97), y + 3 + (f(b) - y) * .45), (k(m, .9), bot - 1)], "marble", lit - 1.7)
        c.line([(k(a, 1), y + 4), (k(a, .97), y + 3 + (f(a) - y) * .45)], "marble", lit + 1.6)
    c.poly([(G - hw - 5, y - 2), (G + hw + 5, y - 2), (G + hw + 3, y + 4), (G - hw - 3, y + 4)], "marble", l + 2.6); c.rect(G - hw - 5, y - 2, G + hw + 5, y - 1, "marble", l + 6.4); c.rect(G - hw - 3, y + 3, G + hw + 3, y + 4, "marble", l - 1.4)
    c.k[y - 3:y + 8, G - hw - 6:G + hw + 6] = True

def fountain(c):
    """喷泉的石头：墙上一道大半圆的凹龛，里头三级贝壳水盘，底下一口比一屏还宽的池子"""
    import math
    arc = lambda r, ry: [(G - r, 1192)] + [(G - r * math.cos(math.pi * i / 30), 1150 - ry * math.sin(math.pi * i / 30)) for i in range(31)] + [(G + r, 1192)]
    c.poly(arc(262, 92), "marble", 4.4); c.poly(arc(256, 87), "marble", 2.4); c.poly(arc(248, 80), "marble", 1.2); c.line(arc(263, 93)[1:-1], "marble", 7)
    for i in range(1, 12):                                               # 龛里往中间收的凹槽
        u = math.pi * i / 12; x, y = G - 246 * math.cos(u), 1150 - 78 * math.sin(u); c.poly([(x - 3, y + 2), (x + 3, y + 2), (G - 160 * math.cos(u) + 2, 1160), (G - 160 * math.cos(u) - 2, 1160)], "marble", 2 - (i / 12) * .8)
    for k in (2, 1, 0): y, hw, t = BOWLS[k]; bowl(c, y, hw, t, 1164 if k == 2 else BOWLS[k + 1][0], 5.8 - k * .4)
    y, hw = RIM                                                          # 池沿：厚、两道线脚，两头圆
    c.poly([(G - hw + 6, y - 9), (G + hw - 6, y - 9), (G + hw, y + 1), (G - hw, y + 1)], "water", 2.6)
    c.poly([(G - hw - 8, y), (G + hw + 8, y), (G + hw + 9, y + 7), (G + hw + 3, y + 11), (G + hw + 3, y + 24), (G + hw + 10, y + 32), (G - hw - 10, y + 32), (G - hw - 3, y + 24), (G - hw - 3, y + 11), (G - hw - 9, y + 7)], "marble", 5)
    c.rect(G - hw - 8, y, G + hw + 9, y + 1, "marble", 11); c.rect(G - hw - 8, y + 1, G + hw + 9, y + 3, "marble", 7.4); c.rect(G - hw - 7, y + 8, G + hw + 7, y + 11, "marble", 2.6); c.rect(G - hw - 3, y + 11, G + hw + 4, y + 13, "marble", 3); c.rect(G - hw - 9, y + 26, G + hw + 9, y + 27, "marble", 7)
    for i in range(int(G - hw) + 6, int(G + hw) - 30, 52): c.rect(i, y + 13, i + 38, y + 23, "marble", 3.4); c.rect(i, y + 22, i + 38, y + 23, "marble", 6); c.rect(i, y + 13, i + 1, y + 23, "marble", 2); c.poly([(i + 4, y + 21), (i + 19, y + 15), (i + 34, y + 21)], "marble", 4.8)
    c.k[y - 1:y + 12, G - hw - 9:G + hw + 9] = True; c.grain(G - hw, y + 3, G + hw, y + 30, .8, (14, 3), .3, 6)

def grand_side(c, a, b):
    """大台阶的侧面：斜着一条厚边石，下面分成三块镶板，越往里越高；近大楼的那块吃到金光"""
    s = 1 if b[0] > a[0] else -1; Yl = lambda x: a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0])
    X = lambda u: a[0] + s * u; q = lambda u: (X(u), Yl(X(u)))
    n = 180
    c.poly([(X(14), a[1] + 6), (q(20)[0], q(20)[1] + 14), (q(n)[0], q(n)[1] + 14), (X(n), a[1] + 6)], "marble", 2.6)
    for u0, u1, l in ((52, 92, 2.2), (98, 136, 2.8), (142, 176, 3.4)):
        p = [(X(u0), a[1] - 6), (X(u0), q(u0)[1] + 28), (X(u1), q(u1)[1] + 28), (X(u1), a[1] - 6)]; c.poly(p, "marble", l - 1.6); c.line([p[0], p[1], p[2]], "marble", l - 2.2); c.line([p[2], p[3], p[0]], "marble", l + 2)
        i = [(X(u0 + 5), a[1] - 11), (X(u0 + 5), q(u0 + 5)[1] + 36), (X(u1 - 5), q(u1 - 5)[1] + 36), (X(u1 - 5), a[1] - 11)]; c.poly(i, "marble", l + .4); c.line([i[0], i[1], i[2]], "marble", l + 2.4)
        c.poly([((i[0][0] + i[2][0]) / 2, i[0][1]), (i[2][0], (i[2][1] + i[3][1]) / 2), i[3]], "marble", l - .6)
    for o, l in ((7, 5), (10, 4), (13, 2)): c.line([(q(8)[0], q(8)[1] + o), (q(n)[0], q(n)[1] + o)], "marble", l, 3 if o < 13 else 2)
    c.rect(*sorted((X(12), X(n))), 0, 0, "marble", 0) if False else None
    c.rect(min(X(10), X(n)), a[1] - 4, max(X(10), X(n)), a[1] + 2, "marble", 3.6); c.rect(min(X(10), X(n)), a[1] - 4, max(X(10), X(n)), a[1] - 3, "marble", 6)
    x0, x1 = sorted((X(90), X(n))); c.k[b[1]:a[1], x0:x1] |= (c.l[b[1]:a[1], x0:x1] > 3.6)

def plaza(c):
    street(c, 1246, 3232, 1190, "stone", 3.6, 24, 9, 21, 6)
    for x, w, d in ((G, 420, 1), (G, 250, 1), (1720, 60, .8), (3090, 60, .8)): c.pool(x, 1202, w, 11, d, 1)
    for a, b in ((L.N["高台西脚"], L.N["高台西"]), (L.N["高台东脚"], L.N["高台东"])):
        steps(c, a, b, "grand", 5.4, "marble"); s = 1 if b[0] > a[0] else -1; grand_side(c, a, b)
        # 台阶外侧的矮墙和两头的灯墩
        for x, y, h in ((a[0] - s * 14, a[1], 40), (b[0] - s * 4, b[1], 34)):
            c.rect(x - 11, y - h, x + 11, y + 1, "marble", 4.6); c.rect(x - 11, y - h, x - 8, y + 1, "marble", 6.6); c.rect(x + 6, y - h, x + 11, y + 1, "marble", 2.6); c.rect(x - 14, y - h - 4, x + 14, y - h, "marble", 6); c.rect(x - 14, y - h - 4, x + 14, y - h - 3, "marble", 10); c.rect(x - 13, y - 7, x + 13, y + 1, "marble", 4); c.rect(x - 13, y - 7, x + 13, y - 6, "marble", 7)
            c.poly([(x - 6, y - h - 4), (x - 4, y - h - 12), (x - 9, y - h - 20), (x + 9, y - h - 20), (x + 4, y - h - 12), (x + 6, y - h - 4)], "copper", 5); c.poly([(x + 2, y - h - 4), (x + 1, y - h - 12), (x + 3, y - h - 20), (x + 9, y - h - 20), (x + 4, y - h - 12), (x + 6, y - h - 4)], "copper", 3)
            c.poly([(x - 7, y - h - 20), (x - 5, y - h - 30), (x, y - h - 38), (x + 5, y - h - 30), (x + 7, y - h - 20)], "amber", 12.6, True); c.poly([(x - 4, y - h - 20), (x, y - h - 33), (x + 4, y - h - 20)], "amber", 15, True)
    for x in (1330, 1690, 1775, 3040, 3190):                                 # 广场两边的街灯
        for q, yy in globe_post(c, x, 1188, 118, 3, 2 if x in (1775, 3040) else 1, 12): c.cone(q, yy, 1184, 8, 34, .8, 2)
    for a, b in ((1290, 1500), (1626, 1700), (1742, 1806), (2992, 3066)): baluster(c, a, b, 1184, 24, "stone", 2.6)
    for x in (1280, 1660, 3070): planter(c, x, 1186)

def hatch(c, x, y):
    """检修口：掀起来的铁盖子，露出梯子头"""
    c.rect(x - 12, y - 2, x + 13, y + 36, "iron", .3); c.poly([(x - 14, y - 1), (x - 18, y - 24), (x - 15, y - 26), (x - 11, y - 2)], "iron", 4); c.line([(x - 18, y - 24), (x - 14, y - 1)], "iron", 6); c.rect(x - 14, y - 2, x - 11, y + 2, "copper", 6); c.rect(x + 11, y - 2, x + 15, y + 2, "copper", 5)

def planter(c, x, y):
    """石盆里一棵修剪过的树：城里唯一的绿，也是黑的"""
    r = rng(x, 9); c.rect(x - 2, y - 58, x + 1, y - 18, "wood", 2.4); c.rect(x - 2, y - 58, x - 1, y - 18, "wood", 4)
    for i in range(9): a, b = x + r.integers(-13, 12), y - 62 + r.integers(-18, 12); q = r.integers(6, 11); c.poly([(a - q, b + 2), (a - q * .6, b - q * .7), (a + q * .4, b - q * .8), (a + q, b), (a + q * .5, b + q * .7), (a - q * .5, b + q * .6)], "moss", 2.2 + r.uniform(-1, 1) + (1 if a > x and x < G or a < x and x > G else 0))
    c.poly([(x - 15, y - 20), (x + 15, y - 20), (x + 11, y), (x - 11, y)], "stone", 3); c.poly([(x + 5, y - 19), (x + 15, y - 19), (x + 11, y), (x + 4, y)], "stone", 1.8); c.rect(x - 17, y - 23, x + 17, y - 18, "stone", 4); c.rect(x - 17, y - 23, x + 17, y - 22, "stone", 7)

bridge_y = L.bridge_y
def cable_y(x):
    """主缆：外头两跨拉到望台和交易所屋顶的锚墩，里头两跨拉到金楼阳台两头的灯墩"""
    if x < 1790: u = (x - 1262) / 528; return 712 - 140 * u ** 1.7
    if x > 3010: u = (3606 - x) / 596; return 732 - 160 * u ** 1.7
    u = (610 - abs(x - G)) / (610 - BALC); return 572 + 92 * u + 46 * u * (1 - u)                      # 里头这一跨落到金阳台两头的灯墩上

def bridge(c):
    """天桥：两座铁塔吊着的一条薄桥，西头搭在望台上，东头落在交易所屋顶。到金楼就断开，接上它那圈退台，人从金阳台上走过去，再上另一半"""
    for x in (1790, 3010):                                             # 塔架
        c.rect(x - 15, 575, x - 9, 1184, "iron", 1.8); c.rect(x - 15, 575, x - 14, 1184, "iron", 4); c.rect(x + 9, 575, x + 15, 1184, "iron", 1.2); c.rect(x + 9, 575, x + 10, 1184, "iron", 3)
        for y in range(600, 1170, 44): c.line([(x - 10, y), (x + 9, y + 40)], "iron", 1.4, 2); c.line([(x + 9, y), (x - 10, y + 40)], "iron", 1.8, 2); c.rect(x - 14, y - 3, x + 14, y, "iron", 2.6)
        c.rect(x - 20, 568, x + 20, 576, "iron", 3); c.rect(x - 20, 568, x + 20, 569, "iron", 5.6); c.rect(x - 3, 540, x + 3, 568, "iron", 2); c.rect(x - 4, 536, x + 4, 541, "amber", 11, True)
        c.rect(x - 22, 1150, x + 22, 1190, "stone", 3); c.rect(x - 22, 1150, x + 22, 1151, "stone", 6); c.rect(x + 14, 1151, x + 22, 1190, "stone", 1.6); c.grain(x - 22, 1152, x + 22, 1190, .8, (9, 5), .3, x)
    for x, y in ((1262, 780), (3606, 800)):                             # 锚墩
        c.poly([(x - 9, y), (x - 6, y - 72), (x + 6, y - 72), (x + 9, y)], "iron", 2.6); c.line([(x - 9, y), (x - 6, y - 72)], "iron", 5, 2); c.rect(x - 9, y - 76, x + 10, y - 70, "iron", 3.4); c.rect(x - 9, y - 76, x + 10, y - 75, "iron", 6)
    for a, b in ((1262, G - BALC), (G + BALC, 3606)): c.line([(x, cable_y(x)) for x in range(a, b, 8)] + [(b, cable_y(b))], "iron", 3.4, 2)
    for x in range(1308, 3600, 58): abs(x - 1790) > 24 and abs(x - 3010) > 24 and abs(x - G) > BALC + 8 and c.line([(x, cable_y(x)), (x, bridge_y(x) + 4)], "iron", 2.4)
    for x in range(1246, 3622, 2):
        if abs(x - G) < BALC: continue
        y = round(bridge_y(x)); c.rect(x, y - 2, x + 2, y + 18, "iron", 1.8); c.rect(x, y, x + 2, y + 1, "iron", 6); c.rect(x, y + 1, x + 2, y + 5, "iron", 3); c.rect(x, y + 5, x + 2, y + 6, "iron", .4); c.rect(x, y + 15, x + 2, y + 16, "iron", 3.4)
    for x in range(1252, 3610, 29):
        if abs(x + 14 - G) < BALC + 14: continue
        y = round(bridge_y(x)); c.rect(x, y + 5, x + 3, y + 17, "iron", 3); c.rect(x + 3, y + 6, x + 8, y + 17, "iron", .6); c.line([(x + 3, y + 16), (x + 28, y + 6)], "iron", 3)

def draw(c):
    setback(c); podium(c); terrace(c); fountain(c); plaza(c); spill(c); bridge(c)
