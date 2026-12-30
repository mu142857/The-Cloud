"""城基：整座商业城坐着的人工石台。一层层退上去，崖面上嵌着小铺、铁门、排水口。先画它，别的都长在它上面。
另有 moved()：老图纸上画好的一栋楼，整栋搬到新位置。"""
import math
import numpy as np
from .kit import Can, rng
from .parts import *
from . import layout as L

OLD_H = 1620
def moved(c, dy, *draws, dx=0, keep=None):
    """按老坐标画在一张空板上，再整张挪 (dx, dy) 贴过来。keep = (左, 上, 右, 下)：老坐标里只要这一块"""
    t = Can(L.W, OLD_H)
    for f in draws: f(t)
    if keep:
        a, b, e, g = keep; t.cut(0, 0, a, OLD_H); t.cut(e, 0, L.W, OLD_H); t.cut(0, 0, L.W, b); t.cut(0, g, L.W, OLD_H)
    c.paste(t, dx, dy)

def buttress(c, x, y0, y1, w=26, m="stone", l=3.2):
    """扶壁：上窄下宽，左边吃光，右边一整面暗，脚下一块墩石"""
    b = 9; c.add(c.mask([(x + w, y0 + 8), (x + w + 16, y0 + 24), (x + w + b + 16, y1), (x + w + b, y1)]), -1.2)
    c.poly([(x, y0), (x + w, y0), (x + w + b, y1), (x - b, y1)], m, l); c.poly([(x, y0), (x + 6, y0), (x + 3, y1), (x - b, y1)], m, l + 1.5); c.poly([(x + w - 9, y0), (x + w, y0), (x + w + b, y1), (x + w - 5, y1)], m, l - 1.5)
    c.grain(x - b, y0, x + w + b, y1, .9, (13, 8), .35, int(x)); r = rng(x, 3); y = y0 + 22
    while y < y1 - 20: u = (y - y0) / (y1 - y0) * b; c.shade(x - u, y, x + w * r.uniform(.4, .9), y + 1, -1.1); c.shade(x - u, y + 1, x + w * .4, y + 2, .8); y += int(r.integers(17, 30))
    c.rect(x - 4, y0 - 2, x + w + 4, y0 + 7, m, l + .8); c.rect(x - 4, y0 - 2, x + w + 4, y0 - 1, m, l + 3); c.rect(x - 3, y0 + 6, x + w + 3, y0 + 7, m, l - 2)
    c.rect(x - b - 4, y1 - 15, x + w + b + 4, y1, m, l + .2); c.rect(x - b - 4, y1 - 15, x + w + b + 4, y1 - 14, m, l + 2.6); c.rect(x + w + b - 5, y1 - 14, x + w + b + 4, y1, m, l - 1.6)

def stones(c, x0, y0, x1, y1, seed, m="stone", l=2.5):
    """石墙：大块石头，每块自己的深浅；缝只零星露几条。上头吃一点街上的光，往下暗"""
    c.rect(x0, y0, x1, y1, m, l); r = rng(seed, x0); y = y0
    while y < y1:
        h = int(r.integers(13, 23)); x = x0 - int(r.integers(0, 30))
        while x < x1:
            w = int(r.integers(26, 66)); d = r.choice([0, 0, 0, .35, -.3, .6]); a, b = max(x0, x), min(x1, x + w); c.shade(a, y, b, min(y1, y + h), d)
            if r.random() < .38: c.shade(a + 2, y, b - 3, y + 1, .9); c.shade(a, min(y1, y + h) - 1, b, min(y1, y + h), -.5)
            if r.random() < .3: c.shade(b - 1, y + 2, b, min(y1, y + h), -.5)
            x += w
        y += h
    c.fall(x0, y0, x1, y1, .5, -.8, 4, seed); c.grain(x0, y0, x1, y1, .9, (16, 7), .25, seed + 1); c.stains(x0, y0 + 2, x1, y1, int((x1 - x0) / 13), seed, -.9, (20, 90))

def door(c, x, y):
    """嵌在崖面里的铁门：石头凿出门洞，门缝底下漏一条光"""
    c.poly([(x - 22, y), (x - 22, y - 62), (x - 14, y - 74), (x + 14, y - 74), (x + 22, y - 62), (x + 22, y)], "stone", 4); c.poly([(x - 16, y), (x - 16, y - 58), (x - 10, y - 67), (x + 10, y - 67), (x + 16, y - 58), (x + 16, y)], "iron", .6)
    c.poly([(x - 13, y), (x - 13, y - 57), (x - 8, y - 63), (x + 13, y - 63), (x + 13, y)], "copper", 2.8); c.rect(x - 13, y - 57, x - 11, y, "copper", 5); c.rect(x + 10, y - 63, x + 13, y, "copper", 1.4)
    for q in (52, 30, 12): c.rect(x - 13, y - q, x + 13, y - q + 3, "iron", 3.4); c.rect(x - 13, y - q, x + 13, y - q + 1, "iron", 5.4)
    c.rect(x + 6, y - 26, x + 9, y - 21, "amber", 8, True); c.stains(x - 11, y - 50, x + 10, y, 5, x, -.8, (8, 26)); c.rect(x - 12, y - 2, x + 12, y, "amber", 7, True)

def spout(c, x, y, y1):
    """排水口：石头兽嘴，喷泉溢出来的水从这里往下淌，墙上拖一条湿印和青苔"""
    c.shade(x - 9, y + 6, x + 10, y1, -.9); c.poly([(x - 11, y - 8), (x + 11, y - 8), (x + 13, y + 3), (x + 7, y + 10), (x - 7, y + 10), (x - 13, y + 3)], "stone", 4.4); c.poly([(x + 3, y - 7), (x + 11, y - 8), (x + 13, y + 3), (x + 7, y + 10), (x + 2, y + 9)], "stone", 2.6); c.rect(x - 11, y - 9, x + 11, y - 7, "stone", 7)
    c.oval(x - 5, y - 1, x + 6, y + 8, "iron", .4); r = rng(x, 6)
    for o, l in ((-3, 4.4), (-1, 7), (1, 5.4), (3, 3.6)): c.line([(x + o, y + 5), (x + o + (o > 0), y + 26), (x + o * 1.5, y1 - int(r.integers(0, 14)))], "water", l)
    for _ in range(9): q = x + int(r.integers(-13, 12)); z = int(r.integers(y + 20, y1 - 6)); c.poly([(q, z), (q + 6, z - 2), (q + 9, z + 4), (q + 3, z + 7), (q - 1, z + 4)], "moss", 2.6 + r.uniform(-.6, .9))
    c.poly([(x - 14, y1), (x - 9, y1 - 4), (x + 10, y1 - 4), (x + 15, y1)], "water", 3)

def cave(c, x, w, y, h, kind, seed):
    """凿进崖里的小铺：拱口、两块门脸石、里头亮着；各做各的小买卖"""
    a, b = x, x + w; t = y - h; r = rng(seed, x)
    top = lambda o: [(a - o, y), (a - o, t + 18 - o)] + [((a + b) / 2 - (w / 2 + o) * math.cos(math.pi * i / 12), t + 18 - (18 + o) * math.sin(math.pi * i / 12)) for i in range(1, 12)] + [(b + o, t + 18 - o), (b + o, y)]
    c.poly(top(7), "stone", 4); c.line(top(7)[1:-1], "stone", 6.4); c.poly(top(1), "stone", 1); c.poly(top(0), "wood", 2.6, True); c.poly([(a, y), (a, t + 34), (a + w * .3, t + 10), (b - 6, t + 14), (b, t + 26), (b, y)], "amber", 3.8, True); c.poly([(a + 6, y), (a + w * .3, t + 22), (b - w * .3, t + 22), (b - 6, y)], "amber", 5, True)
    c.rect((a + b) / 2, t + 2, (a + b) / 2 + 1, t + 14, "iron", 1, True); c.poly([((a + b) / 2 - 6, t + 18), ((a + b) / 2 - 3, t + 13), ((a + b) / 2 + 4, t + 13), ((a + b) / 2 + 7, t + 18)], "amber", 13, True)
    for q in (t + 34, t + 52):
        c.rect(a + 5, q, b - 5, q + 2, "wood", 3, True); c.rect(a + 5, q, b - 5, q + 1, "wood", 7, True); i = a + 8
        while i < b - 12:
            g = int(r.integers(5, 10)); e = int(r.integers(5, 12))
            if kind == "钥匙": c.oval(i, q + 3, i + 5, q + 8, "copper", 8, True); c.rect(i + 2, q + 7, i + 3, q + 12, "copper", 7, True); g = 4
            elif kind == "钟": c.oval(i, q - e, i + e, q, "copper", 5, True); c.oval(i + 1, q - e + 1, i + e - 1, q - 1, "pale", 9 if r.random() < .3 else 6, True)
            else: c.rect(i, q - e, i + g, q, str(r.choice(["plum", "moss", "copper", "cloth"])), 4 + r.uniform(0, 2), True)
            i += g + int(r.integers(3, 7))
    c.rect(a, y - 24, b, y - 20, "wood", 6, True); c.rect(a, y - 24, b, y - 23, "wood", 9, True); c.rect(a, y - 20, b, y, "wood", 3); c.rect(a, y - 2, b, y, "wood", 1.6)
    for q in range(int(a) + 8, int(b) - 6, 17): c.rect(q, y - 17, q + 12, y - 4, "wood", 2.2); c.rect(q, y - 5, q + 12, y - 4, "wood", 4.6)
    k = b - 20; c.poly([(k - 9, y - 24), (k - 7, y - 37), (k, y - 41), (k + 7, y - 37), (k + 9, y - 24)], "wood", 1.8, True); c.oval(k - 6, y - 53, k + 7, y - 40, "wood", 2, True); c.poly([(k - 5, y - 47), (k - 13, y - 45), (k - 4, y - 43)], "wood", 2, True)
    c.cone((a + b) / 2, y - 20, y + 1, w * .5, w * .62, .7, 1)

def grate(c, x, y, w=34, h=24, lit=0):
    c.rect(x - 4, y - 4, x + w + 4, y + h + 4, "stone", 3.8); c.rect(x - 4, y - 4, x + w + 4, y - 3, "stone", 6); c.rect(x, y, x + w, y + h, "amber" if lit else "iron", lit or .6, bool(lit))
    for q in range(x + 4, x + w, 7): c.rect(q, y, q + 2, y + h, "iron", 1.4 if lit else 3)
    c.stains(x, y + h + 4, x + w, y + h + 40, 5, x, -.9, (12, 36))

def notices(c, x, y, seed):
    """贴了又撕的告示"""
    r = rng(seed, x)
    for i in range(6): a, b = x + int(r.integers(0, 40)), y + int(r.integers(0, 26)); w, h = int(r.integers(9, 16)), int(r.integers(11, 18)); m = str(r.choice(["cloth", "plum", "copper"])); c.poly([(a, b), (a + w, b + 1), (a + w - 1, b + h), (a + w * .4, b + h - 2), (a, b + h - 1)], m, 3.4 + r.uniform(0, 1.2)); c.line([(a, b), (a + w, b + 1)], m, 5.6); c.rect(a + 2, b + 5, a + w - 3, b + 7, m, 2.4)

def ledge(c, x0, x1, y, seed):
    """崖顶挑出来的压顶石，厚一尺，底下一排石托"""
    for i in range(int(x0) + 14, int(x1) - 12, 38): c.poly([(i, y + 8), (i + 13, y + 8), (i + 12, y + 14), (i + 7, y + 21), (i + 1, y + 22)], "stone", 2.8); c.line([(i, y + 8), (i + 1, y + 22)], "stone", 4.6)
    band(c, x0, x1, y, 9, "stone", 3.8, 9, 2.4)

def cliffs(c):
    # 实心的城基
    for x0, x1, y in ((0, 700, 1622), (690, 1802, 1412), (1240, 3234, 1223), (3030, 4300, 1383), (4290, 4800, 1482)): mass(c, x0, y, x1, L.H, x0 + 3)
    # 城脚 → 中街：崖脚，洗衣房和拱廊之间那一段
    stones(c, 690, 1412, 950, 1600, 5); ledge(c, 690, 950, 1412, 1); buttress(c, 716, 1436, 1584); buttress(c, 908, 1436, 1584, 24)
    door(c, 778, 1583); vista(c, 812, 898, 1456, 1584, 41, None, 34, kind="坡"); lx, ly = lantern(c, 778, 1480, 12, "copper"); c.cone(lx, ly, 1583, 8, 40, 1, 3); pipe(c, 750, 1436, 1590, 5, "copper", 3)
    # 中街 → 广场：西边那面，扶梯贴着它上去，墙里凿着三间小铺
    stones(c, 1192, 1190, 1802, 1392, 7); ledge(c, 1192, 1802, 1223, 2)
    for x in (1236, 1398, 1562, 1756): buttress(c, x, 1246, 1374, 24)
    door(c, 1208, 1373); cave(c, 1452, 88, 1373, 84, "钟", 3); cave(c, 1606, 66, 1373, 82, "钥匙", 4); door(c, 1722, 1373); vista(c, 1274, 1384, 1262, 1374, 42, None, 40, kind="桥"); hpipe(c, 1262, 1756, 1252, 5, "copper", 3)
    lx, ly = lantern(c, 1690, 1290, 12, "copper"); c.cone(lx, ly, 1373, 8, 30, 1, 3)
    # 中街 → 广场：东边那面
    stones(c, 3030, 1190, 3376, 1362, 9); stones(c, 3232, 1168, 3376, 1226, 10); ledge(c, 3030, 3240, 1223, 3)
    for x in (3052, 3196, 3338): buttress(c, x, 1246, 1344, 22)
    cave(c, 3104, 76, 1343, 80, "布", 6); vista(c, 3240, 3322, 1256, 1344, 44, 3296, 20, kind="闸", flat=True)
    # 金街 → 会员街：一小段矮崖
    stones(c, 4200, 1376, 4360, 1484, 11)

def girders(c, x0, x1, y0, y1, seed):
    """楼板的厚度：上一条街就压在这上头。一道道粗石梁，梁和梁之间是暗的凹格，零星有灯和旧管子"""
    r = rng(seed, x0); c.rect(x0, y1 - 9, x1, y1, "stone", 2.7); c.rect(x0, y1 - 9, x1, y1 - 8, "stone", 4.4); c.rect(x0, y1 - 2, x1, y1, "stone", .8); x = x0 + 10; last = x0 - 200
    while x < x1 - 40:
        w = int(r.integers(20, 27)); c.poly([(x, y0), (x + w, y0), (x + w - 4, y1 - 9), (x + 4, y1 - 9)], "stone", 2.5); c.poly([(x, y0), (x + 5, y0), (x + 8, y1 - 9), (x + 4, y1 - 9)], "stone", 3.8); c.poly([(x + w - 7, y0), (x + w, y0), (x + w - 4, y1 - 9), (x + w - 9, y1 - 9)], "stone", 1.4); c.grain(x + 2, y0, x + w - 2, y1 - 9, .8, (9, 6), .3, x)
        g = int(r.integers(58, 84)); c.shade(x + w, y0, x + g, y0 + 14, -.5)
        if r.random() < .3 and x - last > 330: last = x; grate(c, x + w + 12, y0 + 20, 22, 13, 4.6 if r.random() < .6 else 0)
        x += g
    hpipe(c, x0, x1, y0 + 9, 4, "iron", 2.6, 90)

def mist(c, x0, y0, x1, y1, seed, shape=None, lamp=None, base=3.0, top=7.0, kind=""):
    """垫在后面的一片雾光：远处的街，底下亮、上头沉，里头几栋楼只剩影子。前面的梁、梯子、人就都有了轮廓。
    shape = 洞口的多边形（不写就是方的）；lamp = 远处一盏灯的 x"""
    t = Can(L.W, L.H); r = rng(seed, x0); W, H = x1 - x0, y1 - y0; n = 6; t.rect(x0, y0, x1, y1, "sky", base)
    for i in range(1, n):
        y = y0 + H * i / n; x = x0; v = base + (top - base) * i / (n - 1)
        while x < x1: w = int(r.integers(22, 64)); t.rect(x, y + int(r.integers(-5, 6)), min(x + w, x1), y1, "sky", v); x += w
    x = x0 - int(r.integers(0, 16)); k = 0
    while x < x1:                                                        # 两排楼影：后排浅、前排深
        w = int(r.integers(18, 40)); h = H * r.uniform(.45, .85); y = y1 - h
        for f in (1, 2, 3): t.rect(x, y1 - h + h * (f - 1) / 3, x + w, y1, "sky", base - .9 + f * .75)
        for q in range(int(y) + 6, int(y1) - 14, 8):
            for a in range(x + 4, x + w - 5, 8):
                if r.random() < .3: t.shade(a, q, a + 4, q + 5, -.7)
        if r.random() < .8: a = x + 4 + int(r.integers(0, max(1, (w - 8) // 7))) * 7; q = int(y) + 6 + int(r.integers(0, max(1, int(h - 24) // 8))) * 8; t.rect(a, q, a + 3, q + 4, "amber", 7, True)
        x += w + int(r.integers(6, 26)); k += 1
    if lamp:
        t.rect(lamp, y1 - 62, lamp + 2, y1 - 3, "iron", 1.4); t.line([(lamp + 1, y1 - 60), (lamp + 9, y1 - 64), (lamp + 14, y1 - 63)], "iron", 1.4, 2); t.rect(lamp + 9, y1 - 62, lamp + 19, y1 - 60, "amber", 12, True); t.cone(lamp + 14, y1 - 60, y1, 5, 20, 1.1, 2, None)
    if kind == "坡":                                                      # 往上走的一道石阶，顶头一盏灯
        n = 9; s = (x1 - x0) / n
        for i in range(n): a = x0 + i * s; y = y1 - 6 - i * 6; t.rect(a, y, x1, y1, "stone", 1.7); t.rect(a, y, a + s + 1, y + 2, "stone", 5)
        t.rect(x1 - 24, y1 - 104, x1 - 22, y1 - 52, "iron", 1); t.poly([(x1 - 29, y1 - 104), (x1 - 17, y1 - 104), (x1 - 19, y1 - 110), (x1 - 27, y1 - 110)], "iron", 1); t.rect(x1 - 27, y1 - 104, x1 - 19, y1 - 98, "amber", 11, True); t.cone(x1 - 23, y1 - 98, y1 - 50, 5, 18, 1.2, 2, None)
    if kind == "桥":                                                      # 高架横过去，桥上停着一节亮灯的车
        y = y0 + H * .42; t.rect(x0, y, x1, y + 9, "iron", 1.2); t.rect(x0, y, x1, y + 1, "iron", 4)
        for a in range(int(x0) + 14, int(x1), 44): t.poly([(a, y + 9), (a + 12, y + 9), (a + 9, y1), (a + 3, y1)], "iron", 1.2)
        a = x0 + W * .3; t.rect(a, y - 18, x1, y, "iron", 1.5); t.rect(a, y - 18, x1, y - 17, "iron", 4)
        for q in range(int(a) + 5, int(x1), 13): t.rect(q, y - 13, q + 9, y - 6, "amber", 8, True)
    if kind == "车":                                                      # 站台外头一列货车，篷布鼓着
        for a in range(int(x0) - 20, int(x1), 62): t.rect(a - 6, y1 - 12, a + 62, y1 - 9, "iron", 1); t.rect(a, y1 - 26, a + 56, y1 - 10, "wood", 2.6); t.rect(a, y1 - 26, a + 56, y1 - 25, "wood", 5); [t.rect(a + q, y1 - 25, a + q + 2, y1 - 10, "wood", 1.6) for q in (12, 27, 42)]; t.poly([(a, y1 - 26), (a + 5, y1 - 40), (a + 24, y1 - 46), (a + 46, y1 - 42), (a + 56, y1 - 26)], "moss", 2.6); t.poly([(a, y1 - 26), (a + 5, y1 - 40), (a + 24, y1 - 46), (a + 17, y1 - 26)], "moss", 4); t.poly([(a + 30, y1 - 45), (a + 38, y1 - 44), (a + 40, y1 - 26), (a + 34, y1 - 26)], "moss", 1.6); t.line([(a + 1, y1 - 27), (a + 5, y1 - 40), (a + 24, y1 - 46), (a + 46, y1 - 42)], "iron", 4.4); t.oval(a + 6, y1 - 12, a + 16, y1 - 2, "iron", .8); t.oval(a + 40, y1 - 12, a + 50, y1 - 2, "iron", .8)
    if kind == "衣":                                                      # 两栋楼中间的一条窄巷，横着几道晾的衣裳
        t.rect(x0, y0, x0 + W * .22, y1, "plum", 2); t.rect(x1 - W * .16, y0, x1, y1, "plum", 1.4); t.rect(x0 + 4, y1 - 40, x0 + 13, y1 - 24, "amber", 7, True)
        a, b, y = x0 + W * .22, x1 - W * .16, y0 + 24; t.line([(a, y - 4), ((a + b) / 2, y + 2), (b, y - 2)], "iron", 1)
        for q, w, h, m, l in ((4, 11, 26, "plum", 3.4), (18, 7, 17, "cloth", 4), (28, 12, 30, "wood", 3)): t.poly([(a + q, y - 1), (a + q + w, y), (a + q + w + 1, y + h), (a + q + w * .5, y + h - 2), (a + q - 1, y + h + 1)], m, l); t.poly([(a + q + w * .6, y), (a + q + w, y), (a + q + w + 1, y + h), (a + q + w * .5, y + h - 2)], m, l - 1.2)
    if kind == "闸":                                                      # 一道拉下一半的铁栅，后头是亮着的街
        for a in range(int(x0) + 4, int(x1), 9): t.rect(a, y0, a + 2, y0 + H * .5, "iron", 1.2)
        t.rect(x0, y0 + H * .5 - 3, x1, y0 + H * .5 + 2, "iron", 1.6); t.rect(x0, y0 + H * .5 - 3, x1, y0 + H * .5 - 2, "iron", 4.4)
    t.rect(x0, y1 - 5, x1, y1, "sky", base + .4); t.rect(x0, y1 - 5, x1, y1 - 4, "sky", top + 1.2)
    t.rect(x0, y0, x1, y0 + 5, "sky", max(0, base - 1.6))                   # 洞口自己的影子
    if shape:
        b, a = t.mask(shape); keep = np.zeros((L.H, L.W), bool); keep[b] = a; t.m[~keep] = 0
    c.paste(t, 0, 0)

def arch(x0, x1, y0, y1, rise):
    return [(x0, y1), (x0, y0 + rise)] + [((x0 + x1) / 2 - (x1 - x0) / 2 * math.cos(math.pi * i / 14), y0 + rise - rise * math.sin(math.pi * i / 14)) for i in range(1, 14)] + [(x1, y0 + rise), (x1, y1)]

def vista(c, x0, x1, y0, y1, seed, lamp=None, rise=26, m="stone", kind="", flat=False):
    """墙上凿通的一个大洞，后头是雾光里的另一条街。flat = 过梁压着的方洞，两角斜着收"""
    f = (lambda g, z: [(x0 - g, y1), (x0 - g, y0 + z), (x0 + z, y0 - g), (x1 - z, y0 - g), (x1 + g, y0 + z), (x1 + g, y1)]) if flat else (lambda g, z: arch(x0 - g, x1 + g, y0 - g, y1, rise + z * .5))
    if flat: c.rect(x0 - 16, y0 - 15, x1 + 16, y0 - 2, m, 3.8); c.rect(x0 - 16, y0 - 15, x1 + 16, y0 - 14, m, 6); c.rect(x0 - 16, y0 - 4, x1 + 16, y0 - 2, m, 1.6); c.rect(x0 - 8, y0, x0, y1, m, 3.8); c.rect(x0 - 8, y0, x0 - 7, y1, m, 5.6); c.rect(x1, y0, x1 + 8, y1, m, 2.4)
    else:
        c.poly(f(9, 12), m, 3.6); c.line(f(9, 12)[1:-1], m, 6); n = 9; mx, my = (x0 + x1) / 2, y0 + rise
        for i in range(1, n): u = math.pi * i / n; c.line([(mx - (x1 - x0) / 2 * math.cos(u), my - rise * math.sin(u)), (mx - ((x1 - x0) / 2 + 9) * math.cos(u), my - (rise + 9) * math.sin(u))], m, 2.4)
    mist(c, x0, y0, x1, y1, seed, f(0, 10 if flat else 0), lamp, kind=kind); c.rect(x1 - 5, y0 + rise, x1, y1, m, 1.2); c.rect(x0, y0 + rise, x0 + 2, y1, m, 5)

def belly(c, x0, x1, y0, y1, seed):
    """街面底下露出来的那一截：下一层的梁、灯、窗、管子。一段一个样，亮的隔着放，压住画面最下头"""
    r = rng(seed, x0, 3); c.rect(x0, y0, x1, y1, "stone", 1.6); x = x0; last = ""
    while x < x1 - 8:
        k = str(r.choice([q for q in ("窗", "梁", "管", "拱", "屋", "管", "梁") if q != last])); last = k; w = min(x1 - x, int(r.integers(*{"窗": (76, 104), "梁": (60, 110), "管": (56, 92), "拱": (74, 100), "屋": (70, 88)}[k]))); a, b = x + 14, x + w; h = y1 - y0
        if b - a < 26: k = "梁"
        if k == "窗":
            c.rect(a, y0 + 8, b, y1, "wood", 1.6)
            for i, q in enumerate(range(a + 4, b - 18, 23)): lit = (i + seed) % 3 != 1; c.rect(q - 2, y0 + 10, q + 19, y0 + 31, "wood", 3.6); glass(c, q, y0 + 12, 17, 17, 6.4 + (i % 2) if lit else 0, seed + i); c.rect(q + 8, y0 + 12, q + 9, y0 + 29, "wood", 1.4); c.rect(q - 3, y0 + 30, q + 20, y0 + 33, "wood", 4.4)
        elif k == "拱":
            p = arch(a, b, y0 + 9, y1 + 2, 15); c.poly(arch(a - 5, b + 5, y0 + 4, y1 + 2, 18), "stone", 3); c.line(arch(a - 5, b + 5, y0 + 4, y1 + 2, 18)[1:-1], "stone", 5); c.poly(p, "copper", 2.4); m = (a + b) // 2; c.rect(m, y0 + 8, m + 1, y0 + 15, "iron", 1); c.poly([(m - 7, y0 + 19), (m - 3, y0 + 14), (m + 4, y0 + 14), (m + 8, y0 + 19)], "iron", 3); c.rect(m - 6, y0 + 19, m + 7, y0 + 21, "amber", 12, True); c.cone(m, y0 + 21, y1 + 12, 6, (b - a) * .46, 1.5, 3)
        elif k == "屋":
            c.rect(a, y0 + 7, b, y1, "wood", 2, True); c.poly([(a, y0 + 7), (b, y0 + 7), (b, y0 + 18), (a, y0 + 30)], "amber", 4.8, True); c.poly([(a, y0 + 30), (b, y0 + 18), (b, y1), (a, y1)], "amber", 3.6, True); q = a + 5
            while q < b - 12: u, v = int(r.integers(9, 17)), int(r.integers(8, 20)); c.rect(q, y1 - v, q + u, y1, "wood", 1.8, True); c.rect(q, y1 - v, q + u, y1 - v + 1, "wood", 6, True); q += u + int(r.integers(4, 16))
            for q in (a + (b - a) // 3, a + (b - a) * 2 // 3): c.rect(q, y0 + 7, q + 2, y1, "iron", 1.4)
        elif k == "管":
            for q, u, mm, l in ((y0 + 9, 8, "copper", 4.4), (y0 + 20, 5, "iron", 3.6), (y0 + 28, 6, "copper", 3.4)): hpipe(c, a - 4, b, q, u, mm, l, 40)
            m = (a + b) // 2
            if r.random() < .4: c.oval(m - 8, y0 + 5, m + 8, y0 + 21, "copper", 6); c.oval(m - 5, y0 + 8, m + 5, y0 + 18, "iron", 1); c.rect(m - 7, y0 + 12, m + 8, y0 + 14, "copper", 6); c.rect(m - 1, y0 + 6, m + 1, y0 + 20, "copper", 6)
        else:
            c.rect(a - 2, y0 + 6, b, y1, "plum", 2.4)
            for q in range(a + 4, b - 10, 26): c.poly([(q, y0 + 6), (q + 11, y0 + 6), (q + 9, y1), (q + 2, y1)], "stone", 2); c.poly([(q, y0 + 6), (q + 3, y0 + 6), (q + 4, y1), (q + 2, y1)], "stone", 4)
        # 段和段之间一根粗石墩
        c.poly([(x, y0), (x + 14, y0), (x + 11, y1), (x + 2, y1)], "stone", 3.2); c.poly([(x, y0), (x + 4, y0), (x + 5, y1), (x + 2, y1)], "stone", 5); c.poly([(x + 10, y0), (x + 14, y0), (x + 11, y1), (x + 8, y1)], "stone", 1.6); x += w
    c.rect(x0, y0, x1, y0 + 6, "stone", 1); c.rect(x0, y0 + 5, x1, y0 + 7, "stone", 3.4)

def draw(c):
    cliffs(c); pier(c, 1782, 1214, 1384, 24, "stone", 3.1, 9, 14)
    # 广场底下的城基：店街东头、金街西头走到头都看得见。凿着几道大拱，后头是喷泉的蓄水井和更深的街
    for x0, x1, k, sd, lamp in ((1838, 1966, "坡", 71, None), (2034, 2126, "", 72, 2060), (2898, 3008, "桥", 73, None), (2768, 2850, "", 74, 2790)):
        vista(c, x0, x1, 1290, 1412, sd, lamp, 40, kind=k)
        c.rect(x0 - 14, 1412, x1 + 14, 1420, "stone", 4); c.rect(x0 - 14, 1412, x1 + 14, 1413, "stone", 6.4); c.shade(x0 - 12, 1420, x1 + 16, 1428, -.8)      # 窗台一样的厚石沿，前面一道矮栏
        c.rect(x0, 1396, x1, 1398, "iron", 4.4)
        for q in range(x0 + 6, x1 - 2, 14): c.rect(q, 1398, q + 2, 1412, "iron", 2.6)
    for x in (1812, 1992, 2142, 2740, 2862): buttress(c, x, 1280, 1446, 24)
    lx, ly = lantern(c, 2004, 1318, 12, "copper"); c.cone(lx, ly, 1440, 8, 34, 1, 3); lx, ly = lantern(c, 2874, 1318, 12, "copper"); c.cone(lx, ly, 1440, 8, 34, 1, 3)
    vista(c, 4316, 4410, 1556, 1648, 75, 4344, 30, kind="闸"); buttress(c, 4274, 1580, 1660, 22)      # 卸货道尽头的墙：一道关着的水闸
    # 每条街底下的那一截：(左, 右, 顶, 底)
    for a, b, y0, y1, k in BELLY: belly(c, a, b, y0, y1, k)

BELLY = [(0, 236, 1622, 1664, 1), (966, 1082, 1412, 1452, 2), (1222, 1700, 1412, 1452, 3), (1256, 3040, 1223, 1264, 4), (3266, 4196, 1383, 1452, 5), (4464, 4800, 1482, 1526, 6), (1190, 1790, 1622, 1664, 7), (2830, 4290, 1622, 1664, 8), (150, 780, 1783, 1826, 9), (1806, 2830, 1462, 1507, 10)]
