"""地底下：地铁厅、下层拱廊（便宜摊、排队的人）、喷泉泵房、卸货通道。先填实，再把屋子挖出来。"""
import numpy as np
from .kit import Can, rng
from .parts import *
from .west import lift_cage, pot
from . import layout as L
from .base import moved, vista, mist
from .mid import hatch

def vault(c, x0, x1, y0, y1, bay, m, l, seed):
    """拱廊：一跨一跨的砖拱，后墙在暗里，拱券受光"""
    c.rect(x0, y0, x1, y1, m, l); c.fall(x0, y0, x1, y1, -1.2, .7, 4, seed); c.grain(x0, y0, x1, y1, .9, (13, 5), .4, seed); c.stains(x0, y0, x1, y1, int((x1 - x0) / 20), seed, -.8, (10, 60))
    x = x0
    while x < x1 - 30:
        b = min(x + bay, x1); w = b - x
        for o, d in ((0, 2), (5, .4), (9, -1.8)):                       # 拱券三道线脚
            c.fill(ring(c, x + 9, b - 9, y0 + 8, 46, o, 5), m, l + d)
        c.cutfill = None; pier(c, x - 9, y0 + 34, y1, 20, m, l + 1, 7, 12); x += bay
    pier(c, x1 - 11, y0 + 34, y1, 14, m, l + .6, 7, 12)

def ring(c, x0, x1, y0, h, o, t):
    """半个扁拱圈的一条：外缘往里 o，宽 t"""
    import math
    cx, a = (x0 + x1) / 2, (x1 - x0) / 2; n = 26; up = [(cx - (a - o) * math.cos(math.pi * i / n), y0 + h - (h - o) * math.sin(math.pi * i / n)) for i in range(n + 1)]
    dn = [(cx - (a - o - t) * math.cos(math.pi * i / n), y0 + h - (h - o - t) * math.sin(math.pi * i / n)) for i in range(n + 1)]
    return c.mask(up + dn[::-1])

def floor(c, x0, x1, y, m="stone", l=3, seed=0):
    c.rect(x0, y - 8, x1, y + 14, m, l); c.rect(x0, y - 8, x1, y - 7, m, l - 1.4); c.grain(x0, y - 7, x1, y + 14, .8, (18, 3), .5, seed); c.rect(x0, y + 14, x1, y + 15, m, l + 1.6); c.rect(x0, y + 15, x1, y + 22, m, l - 1); c.rect(x0, y + 22, x1, y + 24, m, 0)

def metro(c):
    x0, x1, y0, y1 = 226, 796, 1380, 1502
    c.rect(x0, y0, x1, y1, "tile", 3); c.fall(x0, y0, x1, y1, -.9, .5, 4, 3); c.grain(x0, y0, x1, y1, .8, (16, 8), .3, 4); c.rect(x0, 1470, x1, y1, "moss", 2.4); c.rect(x0, 1468, x1, 1471, "copper", 4.4); c.stains(x0, y0, x1, y1, 30, 5, -.8, (14, 70))
    c.rect(x0, y0, x1, y0 + 9, "iron", 2); c.rect(x0, y0 + 8, x1, y0 + 9, "iron", 4)
    # 通站台的口：黑洞洞的下行口，这里接列车那边
    c.poly([(236, 1502), (236, 1416), (248, 1400), (306, 1400), (318, 1416), (318, 1502)], "tile", 5); c.poly([(242, 1502), (242, 1420), (252, 1406), (302, 1406), (312, 1420), (312, 1502)], "iron", .4)
    for k in range(6): q = 1450 + k * 9; c.poly([(244 + (5 - k) * 3, q), (310 - (5 - k) * 3, q), (310 - (4 - k) * 3, q + 9), (244 + (4 - k) * 3, q + 9)], "tile", 1.5 + (5 - k) * .55); c.rect(245 + (5 - k) * 3, q, 309 - (5 - k) * 3, q + 1, "tile", 3.2 + (5 - k) * .8)
    c.poly([(262, 1450), (262, 1430), (268, 1424), (286, 1424), (292, 1430), (292, 1450)], "pale", 4.6); c.poly([(262, 1450), (262, 1436), (292, 1430), (292, 1450)], "pale", 6.4); c.rect(262, 1449, 292, 1450, "pale", 9)
    for s in (0, 1): c.line([((248, 306)[s], 1492), ((262, 292)[s], 1444)], "copper", 5.4, 2)
    for k in range(5): a = 236 + 0; c.rect(236, 1424 + k * 16, 242, 1425 + k * 16, "tile", 3.6); c.rect(312, 1424 + k * 16, 318, 1425 + k * 16, "tile", 3)
    c.line([(242, 1502), (242, 1420), (252, 1406), (302, 1406)], "tile", 7); c.rect(256, 1388, 298, 1398, "iron", 1.4); c.rect(259, 1390, 295, 1396, "amber", 8.6, True)
    # 检票口、长椅、走不准的钟
    for x in (560, 596, 632): c.rect(x, 1464, x + 12, 1504, "iron", 3.4); c.rect(x, 1464, x + 12, 1465, "iron", 6.4); c.rect(x + 9, 1466, x + 12, 1504, "iron", 1.8); c.rect(x + 3, 1470, x + 7, 1473, "amber", 10, True); c.line([(x + 12, 1480), (x + 27, 1482)], "copper", 6, 2)
    c.rect(400, 1484, 462, 1488, "wood", 4.6); c.rect(400, 1484, 462, 1485, "wood", 7); c.rect(406, 1488, 410, 1503, "iron", 3); c.rect(452, 1488, 456, 1503, "iron", 3); c.rect(402, 1466, 460, 1476, "wood", 3.8); c.rect(402, 1466, 460, 1467, "wood", 6)
    c.rect(692, 1408, 750, 1458, "copper", 3.4); c.rect(692, 1408, 750, 1409, "copper", 6.6); c.rect(696, 1412, 746, 1454, "wood", 2)                      # 线路图：几条铜线都通到中间那一颗
    for q in ([(700, 1448), (712, 1436), (721, 1433)], [(700, 1420), (712, 1428), (721, 1433)], [(742, 1450), (732, 1440), (721, 1433)], [(742, 1418), (730, 1424), (721, 1433)]): c.line(q, "copper", 6)
    c.rect(719, 1431, 724, 1436, "gold", 13)
    for x in (366, 440, 520, 612, 706):
        c.rect(x - 14, 1389, x + 14, 1392, "iron", 3); c.rect(x - 12, 1392, x + 12, 1394, "pale" if x != 612 else "iron", 11 if x != 612 else 2, x != 612)
        if x != 612: c.cone(x, 1394, 1502, 13, 44, .9, 2, False)
    c.rect(x0 - 10, y0 - 6, x0, 1510, "stone", 1)
    # 往上去的一段：高高的斜厅，墙砖顺着台阶一阶一阶往上错，楼上的暖光从尽头淌下来
    hall = [(784, 1380), (836, 1318), (966, 1190), (966, 1362), (790, 1520)]; c.poly(hall, "tile", 2.6); bm = c.mask(hall)
    c.grain(790, 1190, 966, 1510, .8, (15, 7), .3, 33)
    for k in range(9):                                                 # 墙裙：和台阶一样斜
        x = 790 + k * 20; y = 1492 - k * 17.8; c.poly([(x, y - 34), (x + 20, y - 52), (x + 20, y + 4), (x, y + 22)], "moss", 2.2 + k * .12)
    c.line([(790, 1457), (966, 1300)], "copper", 5, 3); c.line([(790, 1459), (966, 1302)], "copper", 2.6)
    for pts, d in (([(966, 1196), (966, 1352), (846, 1458), (872, 1344), (916, 1262)], .9), ([(966, 1218), (966, 1352), (890, 1418), (906, 1330)], 1.1), ([(966, 1250), (966, 1352), (926, 1386), (934, 1310)], 1.1)): c.add(c.mask(pts), d, True)
    c.line([(782, 1381), (836, 1317), (966, 1189)], "iron", 3.4, 6); c.line([(782, 1378), (836, 1314), (966, 1186)], "iron", 5.4)
    for x, y in ((826, 1346), (892, 1280)):                            # 斜顶上吊着两盏长灯
        c.rect(x - 1, y - 18, x, y, "iron", 3); c.poly([(x - 14, y + 11), (x + 13, y - 14), (x + 15, y - 11), (x - 12, y + 14)], "pale", 10.5, True); c.add(c.mask([(x - 13, y + 14), (x + 15, y - 10), (x + 40, y + 92), (x - 26, y + 146)]), .8, False)
    for x, y in ((816, 1408), (872, 1352)):                            # 墙上两只框：一只里头是罐子的影子，一只空了
        c.poly([(x, y), (x + 30, y - 27), (x + 30, y + 13), (x, y + 40)], "copper", 4); c.poly([(x + 3, y + 1), (x + 27, y - 21), (x + 27, y + 11), (x + 3, y + 34)], "plum" if x < 850 else "iron", 2.6)
        if x < 850: pot(c, x + 15, y + 20, 22, 2, "clay", 5.4)

def keeper(c):
    """拱廊底下、楼梯背后：看站的人住的一小间。床、一盏灯、晾着的衣服，三只舍不得卖的罐子"""
    x0, x1, y0, y1 = 992, 1150, 1408, 1488
    c.poly([(x0 - 7, y1 + 7), (x0 - 7, y0 + 14), (x0 + 8, y0 - 4), (x1 - 8, y0 - 4), (x1 + 7, y0 + 14), (x1 + 7, y1 + 7)], "stone", 2.8)
    room = [(x0, y1), (x0, y0 + 16), (x0 + 12, y0 + 3), (x1 - 12, y0 + 3), (x1, y0 + 16), (x1, y1)]; c.poly(room, "wood", 2.5); c.grain(x0 + 4, y0 + 16, x1 - 4, y1, .9, (13, 5), .35, 71); c.stains(x0 + 4, y0 + 14, x1 - 4, y1, 9, 72, -.7, (10, 40))
    c.rect(x0, 1464, x1, y1, "moss", 2.2); c.rect(x0, 1462, x1, 1464, "wood", 4)
    lx, ly = lantern(c, 1062, y0 + 12, 12); c.cone(lx, ly, y1, 7, 46, 1, 3)
    c.rect(1078, 1474, 1138, 1480, "cloth", 4.6); c.rect(1078, 1474, 1138, 1475, "cloth", 7); c.poly([(1078, 1474), (1082, 1467), (1096, 1466), (1100, 1474)], "pale", 6); c.poly([(1100, 1480), (1104, 1472), (1136, 1471), (1139, 1485), (1106, 1486)], "plum", 4); c.poly([(1100, 1480), (1104, 1472), (1118, 1472), (1112, 1482)], "plum", 5.4)
    for q in (1079, 1135): c.rect(q, 1466, q + 3, y1, "iron", 4)
    c.rect(1004, 1444, 1046, 1447, "wood", 5); c.rect(1004, 1444, 1046, 1445, "wood", 7.4)
    for q, h, k in ((1012, 15, 0), (1025, 19, 2), (1038, 12, 1)): pot(c, q, 1444, h, k, "clay", 5.6)
    c.rect(1010, 1472, 1034, 1475, "wood", 5); c.rect(1012, 1475, 1015, y1, "wood", 3); c.rect(1029, 1475, 1032, y1, "wood", 3); c.oval(1017, 1465, 1026, 1472, "copper", 6); c.line([(1026, 1468), (1030, 1465)], "copper", 6)
    c.line([(1082, y0 + 14), (1112, y0 + 19), (1144, y0 + 16)], "iron", 5)
    for q, w, h, m in ((1090, 12, 17, "moss"), (1108, 9, 13, "rose"), (1124, 13, 19, "cloth")): c.poly([(q, 1426), (q + w, 1426), (q + w - 1, 1426 + h), (q + w // 2, 1424 + h), (q + 1, 1427 + h)], m, 4.4); c.poly([(q + w - 4, 1426), (q + w, 1426), (q + w - 1, 1426 + h), (q + w - 4, 1425 + h)], m, 3)
    c.rect(x0 - 7, y1, x1 + 7, y1 + 7, "stone", 3.2); c.rect(x0 - 7, y1, x1 + 7, y1 + 1, "stone", 5)

def stall(c, x, w, kind, seed):
    """拱洞里的便宜摊：一张案子、一块布、一盏灯。各卖各的"""
    y = 1342; r = rng(seed, x); m = ("wood", "plum", "moss", "copper")[seed % 4]
    lx, ly = lantern(c, x + w // 2, 1246, 12); c.cone(lx, ly, 1342, 7, w * .62, 1, 3)
    c.shade(x - 2, y - 2, x + w + 6, y, -1.4); c.rect(x, y - 34, x + w, y - 30, "wood", 5.4); c.rect(x, y - 34, x + w, y - 33, "wood", 8); q = x
    while q < x + w: t = int(r.integers(6, 13)); b = min(q + t, x + w); c.poly([(q, y - 30), (b, y - 30), (b, y - 5 + r.integers(-3, 3)), ((q + b) / 2, y - 3), (q, y - 6)], m, 3.6 + r.uniform(-.6, 1)); c.rect(b - 2, y - 30, b, y - 6, m, 2); q = b
    if kind == "汤":
        for i in range(2): a = x + 12 + i * 30; c.poly([(a, y - 34), (a - 2, y - 50), (a + 24, y - 50), (a + 22, y - 34)], "iron", 4); c.rect(a - 3, y - 52, a + 25, y - 49, "iron", 6.6); c.rect(a + 16, y - 49, a + 22, y - 35, "iron", 2.4); c.rect(a, y - 51, a + 22, y - 50, "amber", 8, True)
        for i in range(4): c.poly([(x + w - 26 + i % 2, y - 34 - i * 4), (x + w - 28, y - 38 - i * 4), (x + w - 12, y - 38 - i * 4), (x + w - 14, y - 34 - i * 4)], "clay", 6 + i % 2)
    elif kind == "旧货":
        for i in range(6): a = x + 4 + i * (w - 12) // 6; pot(c, a + 4, y - 34, int(r.integers(9, 16)), int(r.integers(0, 4)), ("clay", "stone", "copper")[i % 3], 5.4)
    elif kind == "鞋":
        for i in range(5): a = x + 4 + i * (w - 10) // 5; h = int(r.integers(6, 11)); c.poly([(a, y - 34), (a, y - 34 - h), (a + 4, y - 34 - h), (a + 5, y - 38), (a + 10, y - 36), (a + 10, y - 34)], ("wood", "plum", "copper")[i % 3], 5); c.rect(a, y - 34 - h, a + 4, y - 33 - h, "wood", 7.6)
        for i in range(4): c.rect(x + 8 + i * 14, 1262, x + 9 + i * 14, 1276, "iron", 4); c.poly([(x + 5 + i * 14, 1290), (x + 6 + i * 14, 1276), (x + 11 + i * 14, 1276), (x + 12 + i * 14, 1286), (x + 16 + i * 14, 1290)], "wood", 4.6)
    elif kind == "灯泡":
        for i in range(7): a = x + 4 + i * (w - 10) // 7; on = i in (1, 5); c.oval(a, y - 44, a + 7, y - 37, "amber" if on else "pale", 12 if on else 4.6, on); c.rect(a + 2, y - 37, a + 5, y - 34, "copper", 6)
    else:
        for i in range(3): sack(c, x + 4 + i * (w // 3), y - 34, w // 3 - 5, int(r.integers(11, 18)), "wood", 4.6)

def arcade(c):
    x0, x1, y0, y1 = 938, 1772, 1210, 1342
    vault(c, x0, x1, y0, y1, 166, "wood", 2.7, 61)
    # 后墙：每跨不一样 —— 楼梯口、摊、关了的铺面、水管间
    stall(c, 1196, 66, "汤", 1); stall(c, 1356, 70, "旧货", 2); stall(c, 1522, 66, "鞋", 3)
    c.rect(1618, 1258, 1690, 1342, "iron", 1.2)
    for y in range(1262, 1338, 6): c.rect(1621, y, 1687, y + 5, "iron", 2.6); c.rect(1621, y, 1687, y + 1, "iron", 4)
    c.rect(1640, 1290, 1662, 1306, "wood", 5); c.rect(1640, 1290, 1662, 1291, "wood", 7.6); c.line([(1642, 1303), (1660, 1294)], "iron", 2)
    # 去领号的小窗：队就是排给它的
    c.rect(1290, 1268, 1340, 1318, "iron", 2.6); c.rect(1290, 1268, 1340, 1269, "iron", 5.6); c.rect(1295, 1274, 1335, 1310, "amber", 7.4, True); c.poly([(1295, 1274), (1335, 1274), (1335, 1282), (1295, 1292)], "amber", 9, True); c.poly([(1306, 1310), (1308, 1298), (1315, 1293), (1322, 1298), (1324, 1310)], "wood", 2, True); c.oval(1309, 1283, 1321, 1296, "wood", 2, True)
    for x in range(1300, 1335, 7): c.rect(x, 1274, x + 1, 1310, "iron", 2)
    c.rect(1286, 1310, 1344, 1315, "copper", 6); c.rect(1286, 1310, 1344, 1311, "copper", 9.4); c.cone(1315, 1316, 1342, 22, 36, 1.2, 2)
    hpipe(c, x0, x1, 1222, 6, "copper", 3.2); hpipe(c, x0 + 60, x1, 1232, 4, "iron", 2.8); lx, ly = lantern(c, 974, 1226, 14, "iron"); c.cone(lx, ly, 1342, 7, 46, .9, 2)
    floor(c, 944, 1766, 1350, "stone", 3, 71); c.pool(1230, 1350, 52, 5, 1, 1); c.pool(1391, 1350, 54, 5, 1, 1); c.pool(1555, 1350, 52, 5, 1, 1)
    # 上街的楼梯间：从拱顶一直挖到街面


def pump(c, x, y, i):
    """喷泉的泵：蜗壳铸铁的身子、一圈螺栓、正中的端盖；左边出水管往上接总管，右边一台带散热片的电机，用皮带轮连着"""
    R = 24; cx, cy = x, y - 34
    c.poly([(x - 34, y), (x - 26, y - 10), (x + 62, y - 10), (x + 68, y)], "stone", 2.4); c.rect(x - 26, y - 10, x + 62, y - 9, "stone", 5)
    c.poly([(cx - R - 1, cy + 4), (cx - R - 1, 1300), (cx - R + 12, 1300), (cx - R + 12, cy - 12)], "copper", 3.6); c.rect(cx - R - 1, 1300, cx - R + 2, cy + 4, "copper", 6); c.rect(cx - R - 4, 1312, cx - R + 15, 1317, "copper", 5); c.rect(cx - R - 4, 1312, cx - R + 15, 1313, "copper", 8)
    c.oval(cx - R, cy - R, cx + R, cy + R, "copper", 2.6); c.oval(cx - R, cy - R, cx + R - 4, cy + R - 4, "copper", 4.2); c.oval(cx - R + 3, cy - R + 3, cx + R - 9, cy + R - 9, "copper", 5.4); c.oval(cx - R + 7, cy - R + 7, cx + R - 5, cy + R - 5, "copper", 3)
    c.oval(cx - 14, cy - 14, cx + 14, cy + 14, "iron", 3); c.oval(cx - 14, cy - 14, cx + 11, cy + 11, "iron", 4.4); c.oval(cx - 11, cy - 11, cx + 12, cy + 12, "iron", 2.6)
    for k in range(8): a = k * math.pi / 4 + .3; bx, by = cx + math.cos(a) * 18.5, cy + math.sin(a) * 18.5; c.rect(bx - 1, by - 1, bx + 2, by + 2, "copper", 1.4); c.rect(bx - 1, by - 1, bx + 1, by, "copper", 8 if a > 2.6 else 5)
    c.oval(cx - 5, cy - 5, cx + 5, cy + 5, "copper", 6); c.oval(cx - 3, cy - 4, cx + 1, cy, "copper", 9)
    c.poly([(cx - 18, cy + 20), (cx + 18, cy + 20), (cx + 22, y - 10), (cx - 22, y - 10)], "copper", 2)
    mx = x + 32; c.rect(cx + 14, cy - 3, mx, cy + 4, "iron", 5); c.rect(cx + 14, cy - 3, mx, cy - 2, "iron", 8)
    c.rect(mx, cy - 15, mx + 28, cy + 15, "moss", 3); c.rect(mx, cy - 15, mx + 28, cy - 12, "moss", 6); c.rect(mx, cy + 9, mx + 28, cy + 15, "moss", 1.6)
    for k in range(5): c.rect(mx + 3 + k * 5, cy - 11, mx + 5 + k * 5, cy + 12, "moss", 1.4)
    c.rect(mx + 28, cy - 11, mx + 33, cy + 11, "iron", 2.4); c.rect(mx + 28, cy - 11, mx + 29, cy + 11, "iron", 5); c.rect(mx + 3, cy + 15, mx + 25, y - 10, "iron", 1.6); c.rect(mx + 8, cy - 20, mx + 19, cy - 15, "moss", 4); c.line([(mx + 13, cy - 20), (mx + 13, 1312)], "iron", 3, 2)
    gx, gy = cx + 12, 1326; c.line([(gx, gy + 6), (gx - 4, cy - R + 5)], "copper", 5, 2); c.oval(gx - 7, gy - 7, gx + 7, gy + 7, "copper", 5.6); c.oval(gx - 5, gy - 5, gx + 5, gy + 5, "amber", 8.6, True); c.line([(gx, gy), (gx + 3, gy - 3 + i)], "iron", 0)

def pumps(c):
    x0, x1, y0, y1 = 1794, 2822, 1266, 1382
    c.rect(x0, y0, x1, y1, "moss", 2.3); c.fall(x0, y0, x1, y1, .5, -.7, 4, 81); c.grain(x0, y0, x1, y1, .9, (18, 8), .4, 82); c.stains(x0, y0, x1, y1, 60, 83, -.8, (12, 70))
    for x in range(x0, x1, 128): pier(c, x, y0 + 6, y1, 18, "stone", 2.6, 9, 12)
    for x in (1900, 2090, 2400, 2560, 2740):                            # 广场地漏里漏下来的金光：一条条斜下来
        c.rect(x - 20, y0, x + 20, y0 + 4, "gold", 11, True)
        c.rect(x - 24, y0 - 1, x + 24, y0 + 2, "iron", 3); c.rect(x - 24, y0 + 4, x + 24, y0 + 6, "iron", 2.6); c.rect(x - 7, y0, x - 5, y0 + 5, "iron", 1); c.rect(x + 6, y0, x + 8, y0 + 5, "iron", 1)
        c.cone(x, y0 + 5, 1390, 19, 34, 1.1, 3)
    hpipe(c, x0, x1, 1278, 13, "copper", 4, 96); hpipe(c, x0, x1, 1297, 6, "iron", 3.2, 60); hpipe(c, x0 + 90, x1, 1306, 4, "iron", 2.8, 50)
    for i, x in enumerate((1990, 2236, 2482, 2676)): pump(c, x, 1384, i)
    for x, w, h in ((1868, 30, 22), (2330, 26, 19), (2362, 22, 28)): crate(c, x, 1384, w, h, 3.6, "wood", x)
    # 走道：一条厚铁板，前沿一根角钢，底下每隔一段一根撑脚伸进水里
    c.rect(x0, 1382, x1, 1404, "iron", 2.6); c.grain(x0, 1383, x1, 1396, .8, (22, 4), .4, 85); c.rect(x0, 1396, x1, 1397, "iron", 5.6); c.rect(x0, 1397, x1, 1401, "iron", 3.2); c.rect(x0, 1401, x1, 1404, "iron", 0)
    c.rect(x0, 1404, x1, 1440, "water", 1.2); c.grain(x0, 1405, x1, 1440, 1, (40, 2), .5, 84)
    for x in range(x0 + 40, x1, 118): c.rect(x, 1404, x + 6, 1420, "iron", 1.6); c.rect(x, 1404, x + 1, 1420, "iron", 3.6); c.rect(x - 5, 1420, x + 11, 1421, "water", 3.4)
    r = rng(86)
    for x in (1900, 2090, 2400, 2560, 2740):                            # 金光落在水里：一段段左右错开的宽窄条，越往下越散
        for k in range(9): w = 25 - k * 1.8 + r.uniform(-4, 5); q = x + r.uniform(-4, 4) * (1 + k * .25); y = 1406 + k * 3; c.poly([(q - w, y + 1), (q - w * .5, y), (q + w * .7, y), (q + w, y + 1), (q + w * .4, y + 2), (q - w * .6, y + 2)], "amber", 6.4 - k * .42)

def well(c, pts, seed):
    """扶梯穿过楼板的斜井：砖砌的井壁，顶上漏下来街上的光，越往下越暗；几道横着的铁撑"""
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]; x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys); t = Can(c.w, c.h); t.rect(x0, y0, x1, y1, "stone", 2.6); t.fall(x0, y0, x1, y1, 1.8, -.6, 5, seed); t.grain(x0, y0, x1, y1, .9, (14, 6), .5, seed)
    for y in range(y0 + 16, y1, 34): t.rect(x0, y, x1, y + 4, "iron", 2.6); t.rect(x0, y, x1, y + 1, "iron", 4.8); t.shade(x0, y + 4, x1, y + 8, -.8)
    b, a = t.mask(pts); keep = np.zeros((c.h, c.w), bool); keep[b] = a; t.m[~keep] = 0; c.paste(t, 0, 0)

def loading(c):
    """卸货道：左边是码头门，中间一台吊着货的行车，右边半开的库房里堆着从各颗星球运来的东西"""
    x0, x1, y0, y1 = 2836, 4226, 1210, 1342
    c.rect(x0, y0, x1, y1, "stone", 2.5); c.fall(x0, y0, x1, y1, -.8, .6, 4, 91); c.grain(x0, y0, x1, y1, .9, (22, 9), .35, 92); c.stains(x0, y0, x1, y1, 60, 93, -.8, (12, 70))
    c.rect(x0, 1306, x1, 1342, "copper", 2.2); c.rect(x0, 1304, x1, 1307, "copper", 4.6); c.grain(x0, 1307, x1, 1342, .9, (20, 6), .4, 94)      # 墙裙：旧铜红漆，被车撞得一块一块
    for x in range(x0 + 60, x1, 174): pier(c, x, y0 + 14, y1, 22, "stone", 3.2, 10, 16); c.rect(x - 2, 1318, x + 24, 1323, "amber", 4.4); c.rect(x - 2, 1328, x + 24, 1333, "amber", 3.6)
    c.rect(x0, y0, x1, y0 + 14, "iron", 2.4); c.rect(x0, y0 + 13, x1, y0 + 14, "iron", 5); c.rect(x0, y0 + 6, x1, y0 + 8, "iron", 3.6)
    doors = [(3090, "exch"), (3438, "shut"), (3786, "open"), (3960, "shut")]
    for x, k in doors:
        c.rect(x - 6, 1240, x + 118, 1342, "iron", 1); c.rect(x - 6, 1237, x + 118, 1245, "copper", 4.8); c.rect(x - 6, 1237, x + 118, 1238, "copper", 8); c.rect(x - 6, 1245, x - 1, 1342, "copper", 4); c.rect(x + 113, 1245, x + 118, 1342, "copper", 3)
        if k == "open":
            c.rect(x, 1246, x + 112, 1342, "amber", 4.6, True); c.poly([(x, 1246), (x + 112, 1246), (x + 112, 1262), (x, 1286)], "amber", 5.8, True)
            for y in range(1246, 1262, 4): c.rect(x, y, x + 112, y + 3, "iron", 3, True); c.rect(x, y, x + 112, y + 1, "iron", 5, True)      # 卷到一半的帘
            for a, w, h, y in ((4, 34, 30, 1342), (40, 26, 38, 1342), (8, 28, 22, 1312), (70, 38, 26, 1342), (76, 24, 24, 1316)):
                c.rect(x + a, y - h, x + a + w, y, "wood", 2.6, True); c.rect(x + a, y - h, x + a + w, y - h + 1, "wood", 6, True); c.rect(x + a, y - h, x + a + 2, y, "wood", 4.4, True); c.rect(x + a, y - h // 2, x + a + w, y - h // 2 + 2, "wood", 1.4, True)
            pot(c, x + 50, 1304, 18, 0, "clay", 4); c.cone(x + 56, 1300, 1342, 56, 74, .8, 1)
        else:
            for y in range(1248, 1338, 7): c.rect(x, y, x + 112, y + 6, "iron", 2.6 + (k == "exch") * .5); c.rect(x, y, x + 112, y + 1, "iron", 4.6); c.rect(x, y + 6, x + 112, y + 7, "iron", .8)
            c.grain(x, 1290, x + 112, 1338, 1, (22, 7), .3, x); c.stains(x, 1250, x + 112, 1338, 8, x, -.8, (14, 60)); c.rect(x + 48, 1333, x + 64, 1337, "copper", 7)
            c.poly([(x + 20, 1300), (x + 34, 1293), (x + 38, 1306), (x + 30, 1320), (x + 22, 1314)], "iron", 1.8); c.line([(x + 20, 1300), (x + 22, 1314), (x + 30, 1320)], "iron", 5)
    for x in (2946, 3266, 3614, 3930, 4140): lx, ly = lantern(c, x, 1222, 12, "iron", True); c.cone(lx, ly, 1342, 9, 58, .9, 3)
    for x, w, h, y, s in ((2990, 36, 28, 1343, 1), (3028, 28, 40, 1343, 2), (2996, 26, 20, 1315, 9), (3300, 42, 32, 1343, 3), (3344, 30, 22, 1343, 4), (3306, 32, 24, 1311, 5), (3642, 44, 34, 1343, 6), (3690, 30, 24, 1343, 7), (3650, 24, 18, 1309, 11), (4082, 38, 32, 1343, 8), (4124, 26, 20, 1343, 9)): crate(c, x, y, w, h, 4, "wood", s)
    for x, k in ((3240, 0), (3252, 2), (3734, 1)): pot(c, x, 1343, 20 + k * 4, k, "clay", 5.4)
    # 行车：铁轨上一只小车，两根链子吊着一网货，离地一人高
    x = 3560; c.rect(x - 22, 1217, x + 22, 1227, "copper", 4.4); c.rect(x - 22, 1217, x + 22, 1218, "copper", 7.6); c.oval(x - 18, 1212, x - 10, 1220, "iron", 5); c.oval(x + 10, 1212, x + 18, 1220, "iron", 5); c.line([(x - 6, 1227), (x - 6, 1252)], "iron", 5); c.line([(x + 6, 1227), (x + 6, 1252)], "iron", 4)
    c.poly([(x - 5, 1250), (x + 5, 1250), (x + 24, 1272), (x + 26, 1290), (x + 14, 1300), (x - 14, 1300), (x - 26, 1290), (x - 24, 1272)], "wood", 3.4); c.poly([(x + 4, 1251), (x + 24, 1272), (x + 26, 1290), (x + 14, 1300), (x + 6, 1300)], "wood", 2)
    for a in (-22, -11, 0, 11, 22): c.line([(x + a * .2, 1251), (x + a, 1274), (x + a * .6, 1300)], "iron", 5)
    c.line([(x - 25, 1274), (x, 1280), (x + 25, 1274)], "iron", 5); c.line([(x - 26, 1288), (x, 1293), (x + 26, 1288)], "iron", 4)
    x = 3506; c.rect(x, 1326, x + 52, 1330, "iron", 4.4); c.rect(x, 1326, x + 52, 1327, "iron", 7); c.line([(x, 1328), (x - 10, 1296)], "iron", 4.6, 2); c.oval(x + 5, 1330, x + 15, 1341, "iron", 2.4); c.oval(x + 38, 1330, x + 48, 1341, "iron", 2.4); crate(c, x + 20, 1326, 26, 18, 4.4, "wood", 3)
    hpipe(c, x0, x1, 1230, 5, "copper", 3)
    floor(c, 2844, 4206, 1350, "stone", 3, 95)
    for x in range(2850, 4200, 240): c.rect(x, 1352, x + 170, 1355, "amber", 3.4)                                     # 地上磨掉一半的黄线
    c.grain(2844, 1351, 4206, 1356, 1.2, (16, 3), .9, 98, "amber")
    for x in (2946, 3266, 3614, 3842, 4140): c.pool(x, 1350, 62, 5, 1, 1)
    well(c, [(2876, 1342), (3150, 1210), (3218, 1210), (3010, 1330), (2990, 1342)], 61)
    c.poly([(4196, 1342), (4344, 1210), (4350, 1182), (4462, 1182), (4262, 1350), (4206, 1350)], "stone", 1.8); c.grain(4206, 1182, 4462, 1350, .8, (14, 7), .3, 99)

def shafts(c):
    lift_cage(c, 500, 1186, 1752, (1250, 1750), back=((1264, 1404), (1424, 1584))); c.rect(1709, 1414, 1732, 1586, "iron", .6); c.rect(1709, 1414, 1711, 1586, "iron", 3); c.rect(1730, 1414, 1732, 1586, "iron", 2)

def escalator(c, a, b):
    """自动扶梯：两道斜的护板夹着，中间会动的梯级是单独一张（lift.gd 画）"""
    (x0, y0), (x1, y1) = a, b
    c.poly([(x0 - 18, y0 + 14), (x0, y0 + 3), (x1, y1 + 3), (x1 + 18, y1 + 3), (x1 + 18, y1 + 17), (x1 + 2, y1 + 22), (x0 + 8, y0 + 24)], "iron", 2.6); c.line([(x0 + 8, y0 + 23), (x1 + 2, y1 + 21)], "iron", .6, 2); c.line([(x0, y0 + 9), (x1, y1 + 9)], "copper", 5, 2); c.line([(x0, y0 + 11), (x1, y1 + 11)], "copper", 3)
    n = 12
    for i in range(1, n): x = x0 + (x1 - x0) * i / n; y = y0 + (y1 - y0) * i / n; c.line([(x, y + 12), (x, y + 20)], "iron", 1.4)

def mouths(c):
    """楼梯从街上下去的口子：开在街面靠里那一侧，前面那条路是完整的。三面矮栏，柱头上一盏小灯。flip：楼梯往左上来的"""
    for x0, x1, y, X0, X1, m, l, k, kerb, back, flip in ((826, 966, 1590, 0, 960, "stone", 3.2, 31, 8, 8, 0), (1080, 1222, 1380, 700, 1802, "stone", 3.3, 32, 8, 8, 0), (1468, 1606, 1190, 1246, 3232, "stone", 3.6, 21, 9, 6, 0),
      (3106, 3244, 1190, 1246, 3232, "stone", 3.6, 21, 9, 6, 1), (3126, 3266, 1350, 3034, 4296, "marble", 3.4, 52, 9, 8, 0), (4334, 4466, 1450, 4344, 4800, "stone", 3.4, 53, 8, 8, 0)):
        t = Can(L.W, L.H); street(t, X0, X1, y, m, l, 24, kerb, k, back); s = max(x0, X0), min(x1, X1)
        for n in "mlek": getattr(c, n)[y + 1:y + 33, s[0]:s[1]] = getattr(t, n)[y + 1:y + 33, s[0]:s[1]]
        a, b = (x0 + 14, x0 + 66) if flip else (x1 - 66, x1 - 14); p, q = (b, a) if flip else (a, b)                       # p 矮的一头，q 高的一头（人出来的那边）
        c.rect(a, y - 7, b, y + 1, "iron", .3); c.rect(a, y - 7, b, y - 6, "stone", 6); c.rect(p - 3, y - 30, p, y, "iron", 3.4); c.rect(q, y - 58, q + 3, y, "iron", 3.4); c.rect(q, y - 58, q + 1, y, "iron", 5.6); c.rect(a - 3, y - 30, b, y - 27, "iron", 3); c.rect(a - 3, y - 30, b, y - 29, "iron", 5.6); c.rect(a, y - 17, b, y - 16, "iron", 3)
        c.poly([(q - 4, y - 64), (q + 7, y - 64), (q + 9, y - 58), (q - 6, y - 58)], "copper", 5); c.rect(q - 4, y - 58, q + 7, y - 55, "amber", 12, True)

def draw(c):
    def rooms(t):
        metro(t); t.cut(760, 1100, 990, 1376); keeper(t); arcade(t); pumps(t); loading(t); t.cut(4207, 1100, 4500, 1400)
        floor(t, 238, 776, 1510, "tile", 3.2, 97)
        for x in (366, 440, 520, 706): t.pool(x, 1510, 46, 5, .9, 1, False)
        t.rect(476, 1500, 524, 1512, "iron", 2)
    moved(c, 240, rooms)
    vista(c, 3570, 3674, 1484, 1582, 47, None, 16, kind="车", flat=True)
    well(c, [(3040, 1454), (3110, 1384), (3262, 1384), (3176, 1454)], 62); c.poly([(1090, 1452), (1128, 1412), (1216, 1412), (1176, 1452)], "wood", 1.8)      # 扶梯、台阶穿过楼板的洞
    c.poly([(4196, 1582), (4300, 1484), (4462, 1484), (4270, 1592), (4206, 1592)], "stone", 1.6); c.grain(4206, 1484, 4462, 1590, .8, (14, 7), .3, 99)
    shafts(c)
    for a, b, k, l in (("厅东", "拱廊西", "step", 3.4), ("上街梯脚", "上街梯口", "iron", 3.6), ("泵房西", "泵房西阶", "iron", 3.4), ("泵房东", "泵房东阶", "iron", 3.4), ("卸货东", "卸货梯口", "iron", 3.4), ("金街梯脚", "金街梯头", "iron", 3.6)): steps(c, L.N[a], L.N[b], k, l)
    for x in range(800, 951, 6):                                     # 楼梯肚子：石头一层层往上码，靠看站人那间屋的一侧亮一点
        y = 1780 - int((x - 790) * .97); c.shade(x, y, x + 6, 1752, .3 + (x - 800) / 260)
    # 一皮皮大石头，整皮的缝；补过的几块贴着缝，不撒短条
    for n, q in enumerate(range(1650, 1752, 17)):
        a = max(800, 790 + round((1780 - q) / .97) + 6)
        if a > 930: continue
        c.shade(a, q, 951, q + 1, -.6); e = a + 12 + (n * 23) % 34
        while e < 944: c.shade(e, q + 1, e + 1, min(q + 17, 1752), -.45); e += 44 + (e * 7 + n) % 9
        if n % 2: b = min(a + 12 + (n * 23) % 34, 930); c.shade(b + 1, q + 1, min(b + 44, 951), min(q + 17, 1752), .5)
    escalator(c, L.N["扶梯东脚"], L.N["扶梯东口"]); escalator(c, L.N["扶梯西脚"], L.N["扶梯西口"])
    for x, y0, y1 in ((1720, 1380, 1590), (1184, 955, 1170), (1080, 780, 955), (3700, 800, 985)):       # 直梯
        up = 0 if y0 == 1380 else 18; c.shade(x + 7, y0, x + 10, y1, -1)
        for q in (-7, 5): c.rect(x + q, y0 - up, x + q + 2, y1, "iron", 4.6); c.rect(x + q + 1, y0 - up, x + q + 2, y1, "iron", 2.4)
        for y in range(y0 + 4, y1, 8): c.rect(x - 6, y, x + 6, y + 2, "iron", 5.6); c.rect(x - 6, y + 1, x + 6, y + 2, "iron", 2.6)
    t = Can(L.W, L.H); street(t, 0, 960, 1590, "stone", 3.2, 24, 8, 31); deck(t, 346, 712, 1410, "iron", 3, 13, 88, 11)       # 井架在街面和外廊后头穿过去
    for y, h in ((1590, 33), (1407, 16)):
        for n in "mlek": getattr(c, n)[y:y + h, 470:530] = getattr(t, n)[y:y + h, 470:530]
    mouths(c); hatch(c, 1720, 1380)
