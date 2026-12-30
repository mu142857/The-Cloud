"""西边：最老的住家楼、洗衣房、古董典藏店、洗澡水礼品店；楼上是小隔间和夜班宿舍；屋顶有水箱、望台。"""
from .kit import Can, rng
from .parts import *
from . import layout as L
from .base import moved, vista, mist

def pot(c, x, y, h, k=0, m="clay", l=6):
    """陶瓦镇的罐子：左亮右暗，肩上一道浅釉"""
    w = h * (.42, .34, .52, .3)[k % 4]
    pts = [(x - w * .42, y), (x - w * .9, y - h * .3), (x - w, y - h * .52), (x - w * .7, y - h * .76), (x - w * .36, y - h * .86), (x - w * .5, y - h), (x + w * .5, y - h), (x + w * .36, y - h * .86), (x + w * .7, y - h * .76), (x + w, y - h * .52), (x + w * .9, y - h * .3), (x + w * .42, y)]
    c.poly(pts, m, l); c.poly([(x + w * .2, y), (x + w * .5, y - h * .5), (x + w * .3, y - h * .84), (x + w * .7, y - h * .76), (x + w, y - h * .52), (x + w * .9, y - h * .3), (x + w * .42, y)], m, l - 2)
    c.poly([(x - w * .86, y - h * .5), (x - w * .6, y - h * .74), (x - w * .4, y - h * .74), (x - w * .6, y - h * .4)], m, l + 2); c.rect(x - w * .5, y - h, x + w * .5, y - h + 1, m, l + 2.4)
    if k % 2 == 0: c.rect(x - w * .92, y - h * .56, x + w * .92, y - h * .48, m, l - 1.4)
    else: c.line([(x + w * .5, y - h * .94), (x + w * 1.15, y - h * .8), (x + w * .9, y - h * .5)], m, l - 1)
    if k == 2: c.poly([(x - w * .1, y - h * .86), (x + w * .1, y - h * .6), (x - w * .05, y - h * .4), (x + w * .02, y - h * .4), (x + w * .18, y - h * .62), (x, y - h * .86)], m, l - 3)      # 裂过，拿铜补的

def tenement(c):
    """最高的老楼：一家一格窗，格格不一样，看得出谁醒着"""
    x0, x1, y0, y1 = 36, 462, 620, 1112
    wall(c, x0, y0, x1, y1, "stone", 2.7, .4, -.9, 5, .3, 1.6)
    c.rect(x0, y0 - 6, x1 + 4, y0, "stone", 3.6); c.rect(x0, y0 - 6, x1 + 4, y0 - 5, "stone", 5)
    lit = {(2, 1): "person", (5, 3): "plant", (7, 0): "curtain", (3, 4): "blind", (9, 2): "shelf", (8, 4): "curtain", (9, 0): "curtain", (0, 3): "blind"}; r = rng(19)
    for f in range(11):
        y = 322 + f * 72
        if y < y0: continue
        if y > 1040: break
        band(c, x0, x1, y + 52, 5, "stone", 3.2, 4, 1.4)
        for i in range(5):
            x = x0 + 26 + i * 82; k = lit.get((f, i)); w = 34 if i % 2 == 0 else 24; v = 9.4 if k and f % 2 else 8
            window(c, x, y + 4, w, 34, "stone", 3, v if k else 0, f * 9 + i, (1 if w < 30 else 2, 1), "amber", k)
            if i % 2 == 0 and r.random() < .55: balcony(c, x - 7, y + 46, w + 14, 3.2, f * 5 + i)
            elif r.random() < .5: ac(c, x + w - 12, y + 41, 3.2)
    pipe(c, x0 + 14, y0, y1, 5, "iron", 3); pipe(c, x0 + 178, y0, y1, 4, "iron", 2.6); pipe(c, x1 - 14, y0, y1, 4, "copper", 3)
    # 楼门：铁皮雨棚、信箱、门缝里一条光
    c.rect(88, 1018, 142, 1112, "stone", 1.6); c.rect(93, 1024, 137, 1112, "wood", 3.2); c.rect(93, 1024, 95, 1112, "wood", 5); c.rect(114, 1024, 116, 1112, "wood", 1); c.rect(134, 1024, 137, 1112, "wood", 1.8)
    for a in (98, 119): c.rect(a, 1032, a + 13, 1060, "amber", 6.4, True); c.rect(a, 1032, a + 13, 1036, "amber", 8, True); c.rect(a + 6, 1032, a + 7, 1060, "wood", 1); c.rect(a, 1070, a + 13, 1102, "wood", 2.2); c.rect(a, 1101, a + 13, 1102, "wood", 4.6)
    band(c, 80, 150, 1008, 8, "iron", 3, 9, 2.4); lx, ly = lantern(c, 160, 1000, 10); c.cone(lx, ly, 1112, 7, 34, .9, 2)
    for i in range(3):
        for j in range(4): c.rect(40 + i * 13, 1040 + j * 10, 51 + i * 13, 1048 + j * 10, "copper", 3 + (i * 3 + j) % 3 * .6); c.rect(40 + i * 13, 1040 + j * 10, 51 + i * 13, 1041 + j * 10, "copper", 5.6)
    c.rect(38, 1080, 80, 1083, "iron", 2); 
    # 底层一间修东西的小铺：卷帘拉到一半，里头还亮着
    c.rect(338, 1034, 436, 1112, "stone", 1.6); c.rect(338, 1034, 436, 1036, "stone", 4.4); c.rect(344, 1040, 430, 1112, "wood", 2, True); c.rect(344, 1076, 430, 1112, "amber", 5.6, True); c.poly([(344, 1076), (430, 1076), (430, 1086), (344, 1096)], "amber", 7.2, True)
    c.rect(348, 1098, 412, 1102, "wood", 2, True); c.rect(352, 1102, 356, 1112, "wood", 1.4, True); c.rect(404, 1102, 408, 1112, "wood", 1.4, True); c.oval(360, 1086, 374, 1098, "wood", 2, True); c.poly([(384, 1098), (386, 1088), (398, 1088), (401, 1098)], "wood", 2.4, True); c.line([(379, 1098), (377, 1084)], "wood", 1.6, 1, True)
    for q in range(1040, 1078, 6): c.rect(344, q, 430, q + 5, "iron", 2.9 - (q - 1040) * .02); c.rect(344, q, 430, q + 1, "iron", 4.4); c.rect(344, q + 5, 430, q + 6, "iron", 1.2)
    c.stains(344, 1040, 430, 1076, 9, 23, -.8, (8, 30)); c.rect(344, 1076, 430, 1078, "copper", 6); c.grain(344, 1042, 430, 1074, 1, (17, 6), .3, 24); band(c, 332, 442, 1026, 8, "copper", 3.6, 8, 2.4); c.cone(387, 1112, 1124, 44, 52, .9, 2)
    # 消防梯的两块台子
    for a, b, y in ((184, 238, 1040),): deck(c, a, b, y, "iron", 2.8, 8, 0)
    for q, w, h in ((200, 22, 30), (226, 16, 22), (246, 26, 18)): sack(c, q, 1115, w, h, "cloth", 2.6)

def laundry(c):
    """洗衣房：一排圆窗，通宵亮着；热气从墙上的铜管口出来"""
    x0, x1, y0, y1 = 528, 694, 952, 1112
    wall(c, x0, y0, x1, 1172, "tile", 3, .3, -.8, 7, .2, .6)
    c.rect(x0, 1066, x1, 1172, "tile", 2.2); c.rect(x0, 1064, x1, 1067, "copper", 5)
    c.rect(540, 990, 640, 1066, "iron", 1); c.rect(543, 993, 637, 1064, "amber", 6.6, True); c.poly([(543, 993), (637, 993), (637, 1010), (543, 1022)], "amber", 8, True)
    for i in range(3):                                                  # 三台大滚筒
        x = 560 + i * 31; c.rect(x - 14, 1016, x + 14, 1064, "stone", 6, True); c.rect(x - 14, 1016, x + 14, 1018, "stone", 9, True); c.rect(x + 11, 1018, x + 14, 1064, "stone", 4, True); c.oval(x - 10, 1030, x + 10, 1050, "iron", 2, True); c.oval(x - 8, 1032, x + 8, 1048, "amber", 9, True)
        c.poly([(x - 7, 1044), (x - 2, 1036), (x + 4, 1041), (x + 7, 1038), (x + 5, 1046), (x, 1048)], ("cloth", "rose", "plum")[i], 4, True); c.rect(x - 10, 1021, x - 4, 1024, "copper", 7, True); c.rect(x + 4, 1021, x + 8, 1024, "amber", 12, True)
    c.rect(588, 990, 590, 1066, "iron", 1.4); c.cone(590, 1070, 1112, 46, 58, .9, 2)
    c.rect(650, 1000, 688, 1112, "iron", 1.4); c.rect(653, 1003, 685, 1112, "copper", 3); c.rect(656, 1008, 682, 1060, "amber", 6.4, True); c.poly([(656, 1008), (682, 1008), (682, 1020), (656, 1034)], "amber", 7.6, True); c.rect(656, 1066, 682, 1106, "copper", 2.2); c.rect(679, 1062, 681, 1076, "copper", 8)
    awning(c, 534, 692, 974, 17, "moss", 3.8, "stone", seed=3); hpipe(c, 530, 694, 960, 5, "copper", 4); 

def antique(c):
    """大奥斯卡古董典藏店：全街最贵的橱窗，里面只摆七只陶瓦镇的罐子，每只各有一盏灯"""
    x0, x1, y0, y1 = 700, 968, 962, 1162
    wall(c, x0, y0, x1, y1, "wood", 2.6, .2, -.6, 11, .16, .4)
    pier(c, x0, y0, y1, 17, "copper", 4, 9, 16); pier(c, x1 - 17, y0, y1, 17, "copper", 3.6, 9, 16); pier(c, 886, y0, y1, 12, "copper", 3.6, 9, 16)
    band(c, x0 - 3, x1 + 3, 984, 10, "copper", 5, 9, 3)
    wx0, wx1, wy0, wy1 = 726, 878, 1006, 1118
    c.rect(wx0 - 6, wy0 - 6, wx1 + 6, wy1 + 6, "copper", 5); c.rect(wx0 - 6, wy0 - 6, wx1 + 6, wy0 - 5, "copper", 8); c.rect(wx1 + 2, wy0 - 5, wx1 + 6, wy1 + 6, "copper", 3); c.rect(wx0 - 2, wy0 - 2, wx1 + 2, wy1 + 2, "wood", 1)
    c.rect(wx0, wy0, wx1, wy1, "plum", 2.4)                             # 绒布的底，褶子一条条竖着
    r = rng(8); x = wx0
    while x < wx1: w = int(r.integers(5, 12)); c.rect(x, wy0, min(x + w, wx1), wy1, "plum", 2 + r.uniform(0, 1.6)); c.rect(min(x + w, wx1) - 2, wy0, min(x + w, wx1), wy1, "plum", 1); x += w
    for s in (-1, 1):                                                   # 两边拉开的幕
        e = wx0 if s < 0 else wx1
        for k in range(4): c.poly([(e, wy0), (e - s * (26 - k * 6), wy0), (e - s * (20 - k * 5), wy0 + 34), (e - s * (9 - k * 2), wy0 + 62), (e - s * (13 - k * 3), wy1), (e, wy1)], "rose", 2.6 + k * .9 * (1 if k % 2 else .2))
    shelf = [(762, 1064, 26, 1), (800, 1056, 34, 2), (842, 1064, 24, 0), (748, 1112, 22, 0), (778, 1112, 30, 3), (816, 1112, 36, 2), (852, 1112, 25, 1)]
    for x, y, h, k in shelf:
        c.poly([(x - 4, wy0 if y < 1080 else 1070), (x + 4, wy0 if y < 1080 else 1070), (x + 17, y), (x - 17, y)], "plum", 5); c.poly([(x - 2, wy0 if y < 1080 else 1070), (x + 2, wy0 if y < 1080 else 1070), (x + 11, y), (x - 11, y)], "plum", 6.4)
        c.rect(x - 14, y, x + 14, y + 5, "marble", 5); c.rect(x - 14, y, x + 14, y + 1, "marble", 9); c.rect(x - 14, y + 4, x + 14, y + 5, "marble", 2.4); pot(c, x, y, h, k, "clay", 7.4); c.k[y - h:y + 6, x - 18:x + 18] = True
    c.rect(wx0, 1069, wx1, 1071, "copper", 6); c.add(c.mask([(wx1 - 44, wy0 + 6), (wx1 - 20, wy0 + 6), (wx1 - 70, 1068), (wx1 - 94, 1068)]), .8, None)
    c.shade(wx0, wy0, wx1, wy0 + 5, -1.6); c.rect(wx0 - 9, wy1 + 6, wx1 + 9, wy1 + 11, "copper", 5.6); c.rect(wx0 - 9, wy1 + 6, wx1 + 9, wy1 + 7, "copper", 9); c.cone(802, wy1 + 11, 1162, 70, 82, 1, 2)
    for i in range(4): a = wx0 + i * 39; c.rect(a, wy1 + 15, a + 34, y1 - 12, "wood", 2); c.rect(a, y1 - 13, a + 34, y1 - 12, "wood", 4.6)
    # 门：窄、深、有台阶；门上吊着一只铜罐子当招牌
    c.rect(903, 1018, 947, y1, "wood", 1); c.rect(907, 1024, 943, y1, "copper", 3.4); c.rect(907, 1024, 910, y1, "copper", 5.6); c.poly([(912, 1096), (912, 1040), (925, 1030), (938, 1040), (938, 1096)], "amber", 6.6, True); c.poly([(912, 1040), (925, 1030), (938, 1040), (938, 1052), (912, 1066)], "amber", 8, True); c.rect(925, 1030, 926, 1096, "copper", 2.4); c.rect(914, 1106, 937, 1152, "copper", 2.4); c.rect(940, 1088, 942, 1102, "copper", 9)
    c.rect(899, 1156, 951, 1163, "marble", 4.6); c.rect(899, 1156, 951, 1157, "marble", 8)
    c.line([(926, 996), (926, 1002)], "iron", 3); pot(c, 926, 1021, 19, 2, "copper", 7)

def soap(c):
    """洗澡水礼品店：门头上搁着一只真的浴缸，水从缸沿淌下来；橱窗里一排排小瓶子"""
    x0, x1, y0, y1 = 980, 1192, 966, 1162
    wall(c, x0, y0, x1, y1, "rose", 2.4, .3, -.7, 13, .18, .6)
    pier(c, x0, y0, y1, 11, "plum", 3.4, 7, 12); pier(c, x1 - 11, y0, y1, 11, "plum", 3, 7, 12)
    a, b, t, u = 998, 1118, 1034, 1118
    c.rect(a - 5, t - 5, b + 5, u + 5, "copper", 4.4); c.rect(a - 5, t - 5, b + 5, t - 4, "copper", 7); c.rect(a, t, b, u, "amber", 5.4, True); c.poly([(a, t), (b, t), (b, t + 16), (a, t + 34)], "amber", 6.8, True)
    r = rng(12)
    for j, y in enumerate((1060, 1086, 1116)):                          # 三层架子，瓶子高矮肥瘦都有，水是一种浑的金绿色
        c.rect(a, y, b, y + 2, "copper", 3, True); c.rect(a, y, b, y + 1, "copper", 7, True); x = a + 5
        while x < b - 8:
            w, h = int(r.integers(5, 9)), int(r.integers(10, 19)); m = str(r.choice(["water", "water", "moss", "rose"])); v = 6 + r.uniform(-1, 1.5)
            c.poly([(x, y), (x, y - h * .6), (x + w * .3, y - h * .75), (x + w * .3, y - h), (x + w * .7, y - h), (x + w * .7, y - h * .75), (x + w, y - h * .6), (x + w, y)], m, v - 2, True); c.rect(x, y - h * .5, x + w, y, m, v, True); c.rect(x + 1, y - h * .55, x + 2, y - 1, m, v + 3.4, True); c.rect(x + w * .3, y - h - 1, x + w * .7 + 1, y - h + 1, "copper", 8, True); x += w + int(r.integers(2, 6))
    c.rect(a - 8, u + 5, b + 8, u + 9, "copper", 5); c.rect(a - 8, u + 5, b + 8, u + 6, "copper", 8); c.cone((a + b) / 2, u + 9, 1162, 56, 66, 1, 2)
    c.rect(1130, 1026, 1174, y1, "plum", 1); c.rect(1134, 1030, 1170, y1, "rose", 4); c.rect(1134, 1030, 1137, y1, "rose", 6.4); c.oval(1140, 1040, 1164, 1072, "copper", 6); c.oval(1142, 1042, 1162, 1070, "amber", 7.6, True); c.rect(1140, 1084, 1164, 1150, "rose", 3); c.rect(1140, 1149, 1164, 1150, "rose", 6); c.rect(1165, 1092, 1168, 1102, "copper", 9)
    awning(c, 990, 1180, 1006, 20, "rose", 4.6, "marble", seed=5)
    c.poly([(1034, 978), (1138, 978), (1134, 992), (1124, 1001), (1048, 1001), (1038, 992)], "marble", 7); c.poly([(1100, 979), (1137, 979), (1134, 992), (1124, 1001), (1090, 1001)], "marble", 4.6); c.rect(1031, 975, 1141, 979, "marble", 9); c.rect(1031, 975, 1141, 976, "marble", 12); c.rect(1050, 1001, 1056, 1006, "copper", 6); c.rect(1116, 1001, 1122, 1006, "copper", 4.6)
    c.k[974:1007, 1030:1142] = True; c.line([(1130, 975), (1130, 962), (1122, 962), (1122, 967)], "copper", 6, 2)
    for i in range(4):                                                  # 门口等开门的绳栏
        x = 1004 + i * 34; c.rect(x, 1138, x + 2, 1166, "copper", 5); c.rect(x - 1, 1136, x + 3, 1139, "copper", 8); c.rect(x - 3, 1165, x + 5, 1168, "copper", 3.6)
        if i < 3: cable(c, x + 2, 1143, x + 34, 1143, 6, "rose", 5, 2)

def upstairs(c):
    """楼上：小隔间一人一扇门；夜班宿舍的上下铺"""
    x0, x1, y0, y1 = 462, 884, 776, 936
    wall(c, x0, y0, x1, y1, "stone", 2.8, .3, -.8, 21, .3, 1.2)
    band(c, x0, x1, 798, 5, "stone", 3.4, 5, 1.6)
    doors = [(548, "moss", 0, 1), (596, "wood", 0, 0), (700, "plum", 1, 1), (748, "copper", 0, 0), (796, "stone", 1, 0), (844, "wood", 0, 1)]
    for i, (x, m, on, mat) in enumerate(doors):
        c.rect(x - 2, 852, x + 28, 933, "stone", 1.4); c.rect(x, 854, x + 26, 933, m, 3.4); c.rect(x, 854, x + 2, 933, m, 5.2); c.rect(x + 23, 854, x + 26, 933, m, 2); c.rect(x + 5, 892, x + 21, 926, m, 2.4); c.rect(x + 5, 925, x + 21, 926, m, 4.8); c.rect(x + 20, 890, x + 22, 893, "copper", 9)
        c.rect(x + 5, 861, x + 21, 880, "amber" if on else "iron", 8 if on else 1, bool(on)); 
        if on: c.rect(x + 5, 861, x + 21, 867, "amber", 9.6, True); c.rect(x + 12, 861, x + 13, 880, m, 2); c.cone(x + 13, 881, 932, 9, 15, .7, 1)
        c.rect(x + 3, 842, x + 23, 849, "iron", 1); c.rect(x + 3, 842, x + 23, 843, "stone", 5)
        if mat: c.rect(x + 1, 932, x + 25, 935, "plum", 5); 
        for k in range(i % 3): c.poly([(x + 30 + k * 6, 936), (x + 30 + k * 6, 932), (x + 33 + k * 6, 930), (x + 35 + k * 6, 936)], "wood", 5 - k)      # 门口的鞋
    for x in (578, 730, 826): c.rect(x, 816, x + 13, 832, "iron", 2.6); c.rect(x, 816, x + 13, 817, "iron", 5); c.oval(x + 3, 819, x + 10, 826, "stone", 5)      # 电表
    hpipe(c, x0, x1, 808, 4, "copper", 3.4); hpipe(c, x0 + 60, x1, 834, 3, "iron", 3); pipe(c, 668, 800, 936, 4, "iron", 3)

def dorm(c):
    """夜班宿舍：坐在两家店的屋顶上"""
    x0, x1, y0, y1 = 930, 1206, 741, 956
    wall(c, x0, y0, x1, y1, "plum", 2.6, .2, -.8, 23, .26, 1.4); pier(c, x0, 760, y1, 12, "plum", 3.2, 6, 8); pier(c, x1 - 12, 760, y1, 12, "plum", 3, 6, 8); band(c, x0 - 2, x1 + 2, 834, 6, "plum", 3.6, 5, 2)
    a, b, t, u = 956, 1066, 858, 928
    c.rect(a - 4, t - 4, b + 4, u + 4, "iron", 2.4); c.rect(a, t, b, u, "amber", 5, True); c.poly([(a, t), (b, t), (b, t + 13), (a, t + 28)], "amber", 6.2, True)
    for i in range(3):                                                  # 上下铺：有人蒙着头睡，有一张空着刚起来
        x = a + 5 + i * 35
        for y in (886, 918):
            c.rect(x - 2, y, x + 30, y + 3, "iron", 1.4, True); c.rect(x - 2, y - 14, x, u, "iron", 1.4, True); c.rect(x + 28, y - 14, x + 30, u, "iron", 1.4, True)
            if (i, y) != (1, 918): c.poly([(x, y), (x + 1, y - 6), (x + 7, y - 8), (x + 13, y - 5), (x + 25, y - 6), (x + 28, y)], ("cloth", "moss", "stone")[(i + y) % 3], 5, True); c.oval(x + 1, y - 9, x + 8, y - 3, "wood", 3, True)
            else: c.poly([(x, y), (x + 10, y - 2), (x + 18, y - 7), (x + 28, y - 2), (x + 28, y)], "cloth", 7, True)
    # 刚起来的那个坐在床沿上低着头；床头挂着的工服、一双靴子、窗台上的杯子
    c.poly([(1000, 918), (1002, 907), (1008, 902), (1016, 903), (1020, 910), (1021, 918)], "wood", 2, True); c.oval(1009, 893, 1021, 905, "wood", 2.2, True); c.line([(1012, 895), (1008, 889)], "wood", 2.2, 2, True); c.line([(1018, 894), (1021, 888)], "wood", 2.2, 2, True); c.poly([(1012, 918), (1021, 918), (1021, 928), (1016, 928), (1015, 922)], "wood", 1.6, True)
    for q, m, h in ((989, "moss", 19), (1025, "cloth", 23), (1059, "rose", 17)): c.poly([(q - 4, 862), (q, 859), (q + 4, 862), (q + 5, 862 + h), (q, 860 + h), (q - 5, 863 + h)], m, 4, True); c.poly([(q + 1, 860), (q + 4, 862), (q + 5, 862 + h), (q + 1, 861 + h)], m, 2.6, True)
    c.rect(963, 922, 968, 928, "wood", 1.6, True); c.rect(970, 922, 975, 928, "wood", 1.6, True); c.rect(1050, 923, 1055, 928, "pale", 7, True); c.poly([(1034, 928), (1035, 921), (1041, 921), (1042, 928)], "copper", 4, True)
    c.rect(1010, 858, 1011, 866, "iron", 1, True); c.rect(1005, 866, 1016, 869, "amber", 12, True)
    c.cone(1010, u + 4, 953, 50, 58, .8, 1); c.rect(a - 7, u + 4, b + 7, u + 7, "plum", 5)
    c.rect(1100, 868, 1136, y1, "iron", 1); c.rect(1103, 871, 1133, y1, "moss", 3); c.rect(1103, 871, 1106, y1, "moss", 5); c.rect(1109, 880, 1127, 898, "amber", 6.4, True); c.rect(1109, 912, 1127, 946, "moss", 2.2); lx, ly = lantern(c, 1155, 846, 12); c.cone(lx, ly, 953, 7, 30, .9, 2)
    for i, x in enumerate((960, 1010, 1060, 1110, 1160)): window(c, x, 778, 22, 34, "plum", 3, 8 if i == 3 else 0, 70 + i, (1, 1), "amber", "person")

def tank(c):
    # 水箱：铁箍、木板，漏水的地方长了苔
    for x in (512, 552, 596): post(c, x, 722, 778, 7, "iron", 2.6)
    for a, b in ((516, 556), (556, 600)): c.line([(a, 776), (b, 728)], "iron", 2); c.line([(b, 776), (a, 728)], "iron", 2)
    c.rect(500, 716, 616, 723, "iron", 3); c.rect(500, 716, 616, 717, "iron", 5.4); c.rect(506, 632, 610, 716, "wood", 3); r = rng(4)
    for x in range(506, 610, 9): u = (x - 506) / 104; c.rect(x, 632, x + 9, 716, "wood", 4.4 - u * 3 + r.uniform(-.4, .4)); c.rect(x + 8, 632, x + 9, 716, "wood", 1.4)
    for y in (644, 672, 700): c.rect(504, y, 612, y + 3, "iron", 4); c.rect(504, y, 612, y + 1, "iron", 6); c.rect(590, y, 612, y + 3, "iron", 2)
    c.poly([(500, 633), (558, 604), (616, 633)], "iron", 3); c.line([(500, 632), (558, 604)], "iron", 6); c.poly([(558, 604), (616, 633), (572, 633)], "iron", 1.8); c.stains(520, 700, 600, 740, 9, 3, 1, (8, 22)); pipe(c, 604, 716, 800, 4, "copper", 3)

def washline(c):
    for x, m, h in ((650, "cloth", 26), (672, "stone", 31), (697, "plum", 24), (716, "moss", 30), (742, "cloth", 22)): c.poly([(x, 744), (x + 18, 745), (x + 17, 744 + h), (x + 10, 746 + h), (x + 1, 743 + h)], m, 4.4); c.poly([(x + 12, 745), (x + 18, 745), (x + 17, 744 + h), (x + 11, 746 + h)], m, 2.8)
    cable(c, 640, 742, 772, 742, 3, "iron", 4); c.rect(771, 738, 774, 778, "iron", 3.4)
    c.rect(637, 738, 640, 778, "iron", 3.4)

def pots(c):
    for x in (812, 838): c.poly([(x, 777), (x + 2, 764), (x + 18, 764), (x + 20, 777)], "clay", 3.6); [c.line([(x + 10, 764), (x + 10 + q, 746 + abs(q))], "moss", 3.4 + (q % 3) * .6) for q in (-9, -5, -1, 3, 8)]      # 屋顶的菜盆

def lookout(c):
    # 望台：老信号房改的，百叶窗后头有人养鸽子
    x0, x1 = 986, 1226; wall(c, x0, 582, x1, 742, "wood", 2.5, .3, -.7, 31, .3, 1); pier(c, x0, 590, 742, 10, "wood", 3, 0, 6); pier(c, x1 - 10, 590, 742, 10, "wood", 2.8, 0, 6)
    for y in range(596, 736, 11): c.rect(x0 + 12, y, 1060, y + 1, "wood", 1.6)
    for i in range(3): x = 1110 + i * 34; window(c, x, 622, 24, 46, "wood", 3, 8.4 if i == 1 else 0, 90 + i, (0, 3), "amber", "blind")
    for i in range(4): c.rect(1006 + i * 13, 640, 1015 + i * 13, 652, "iron", .6); c.rect(1004 + i * 13, 652, 1017 + i * 13, 654, "wood", 5)
    for x, y in ((1008, 640), (1034, 640), (1048, 594)): c.poly([(x, y + 12), (x + 1, y + 7), (x + 4, y + 4), (x + 6, y + 5), (x + 7, y + 8), (x + 11, y + 11), (x + 8, y + 12)], "stone", 5.4)
    deck(c, 950, 1250, 570, "wood", 3.2, 12, 58, 8)
    for a, b in ((976, 990), (1236, 1222)): c.line([(a, 582), (b, 640)], "wood", 3, 3)
    c.rect(1196, 545, 1199, 568, "iron", 4); c.poly([(1184, 540), (1212, 532), (1214, 538), (1187, 547)], "copper", 5.6); c.line([(1184, 540), (1212, 532)], "copper", 9); c.rect(970, 480, 973, 568, "iron", 3); cable(c, 972, 482, 1150, 552, 14, "iron", 3)

def lift_cage(c, x, y0, y1, stops, w=48, m="iron", back=()):
    """电梯井：铁笼子，四根角钢，中间看得见缆绳；停的地方有门框和灯"""
    a, b = x - w // 2, x + w // 2; c.rect(a, y0, b, y1, "iron", 1)
    for a1, b1 in back: mist(c, a, a1, b, b1, x, None, None, 1.8, 4)
    for y in range(int(y0) + 14, int(y1), 38): c.rect(a, y, b, y + 2, m, 2.6); c.rect(a, y, b, y + 1, m, 4); c.line([(a + 5, y + 2), (b - 6, y + 37)], m, 1.8)
    for q in (-3, 3): c.rect(x + q, y0, x + q + 1, y1, m, 3)
    for q, v in ((a, 3.6), (b - 5, 2.6)): c.rect(q, y0, q + 5, y1, m, v); c.rect(q, y0, q + 1, y1, m, v + 2); c.rect(q + 4, y0, q + 5, y1, m, v - 1.8)
    c.rect(a - 5, y0 - 26, b + 5, y0, m, 3); c.rect(a - 5, y0 - 26, b + 5, y0 - 25, m, 5.6); c.oval(x - 11, y0 - 22, x + 11, y0 - 2, "copper", 3.6); c.oval(x - 8, y0 - 19, x + 8, y0 - 5, "iron", 1); c.rect(x - 1, y0 - 21, x + 1, y0 - 3, "copper", 5); c.rect(x - 9, y0 - 13, x + 9, y0 - 11, "copper", 5)
    for y in stops:
        c.rect(a - 3, y - 84, b + 3, y - 76, "copper", 4.4); c.rect(a - 3, y - 84, b + 3, y - 83, "copper", 8); c.rect(x - 8, y - 82, x + 8, y - 78, "amber", 11, True); c.rect(a - 3, y - 76, a + 2, y, "copper", 4.4); c.rect(b - 2, y - 76, b + 3, y, "copper", 3.4); c.shade(a + 3, y - 74, b - 3, y, .8, True)

def stair_yard(t): t.rect(470, 936, 530, 1112, "stone", 1.4)

def draw(c):
    # 城脚：老楼、洗衣房
    moved(c, 470, stair_yard, tenement, laundry)
    moved(c, 470, upstairs, keep=(462, 770, 696, 940)); pier(c, 684, 1250, 1410, 12, "stone", 3.2, 6, 8)
    # 中街：两家店；店顶上是水箱和宿舍，宿舍顶上是望台
    moved(c, 210, antique, soap); moved(c, 390, tank, dx=230); moved(c, 390, pots, dx=58); moved(c, 210, dorm)
    deck(c, 462, 700, 1250, "stone", 3.2, 12, 0, 2); moved(c, 470, washline, dx=-104)
    deck(c, 696, 1262, 1170, "stone", 3.2, 13, 0, 3); deck(c, 922, 1212, 955, "stone", 3.2, 12, 0, 4); moved(c, 210, lookout)
    vista(c, 214, 334, 1446, 1584, 45, 262, 40)                          # 老楼底下的过街门洞：消防梯的影子落在雾光上
    vista(c, 604, 688, 1294, 1408, 46, None, 20, kind="衣", flat=True)
    deck(c, 346, 712, 1410, "iron", 3, 13, 88, 11)
    street(c, 0, 960, 1590, "stone", 3.2, 24, 8, 31); street(c, 700, 1802, 1380, "stone", 3.3, 24, 8, 32)
    steps(c, L.N["外廊东"], L.N["店街西"], "iron", 3.8); steps(c, L.N["广场西"], L.N["店顶东"], "step", 3.8)
    for a, b in (("消防梯脚", "消防折"), ("消防折", "外廊西"), ("矮顶阶", "店顶西")): steps(c, L.N[a], L.N[b], "iron", 3)
    for x, y in ((290, 1590), (1420, 1380)):
        for q, yy in globe_post(c, x, y - 2, 112, 2.8, 1, 12): c.cone(q, yy, y - 6, 8, 36, .9, 2); c.pool(q, y + 2, 44, 6, .8, 1)
