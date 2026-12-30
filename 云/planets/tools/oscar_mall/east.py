"""东边金融街：卡卡币柜台、证券交易所、会员柜台、办公室，和尽头那栋黑楼。"""
from .kit import Can, rng
from .parts import *
from .west import lift_cage
from . import layout as L
from .base import moved

def kaka(c):
    """卡卡币：门脸像保险柜。厚铁皮、一排锁死的卷帘，只有一个巴掌大的窗口亮着"""
    x0, x1, y0, y1 = 3372, 3536, 938, 1102
    wall(c, x0, y0, x1, y1, "copper", 2.4, .3, -.8, 3, .3, 1); pier(c, x0, y0, y1, 14, "iron", 3.2, 8, 12); pier(c, x1 - 14, y0, y1, 14, "iron", 3, 8, 12)
    band(c, x0 - 4, x1 + 4, 962, 13, "copper", 4.4, 8, 3)
    for x in range(x0 + 10, x1 - 8, 20): c.oval(x, 965, x + 8, 973, "copper", 7); c.oval(x + 1, 966, x + 8, 973, "copper", 4.6)
    for a in (3392, 3484):                                              # 卷帘，底下磕瘪了
        c.rect(a - 3, 990, a + 39, y1, "iron", 1)
        for y in range(993, y1 - 4, 6): c.rect(a, y, a + 36, y + 5, "iron", 2.8); c.rect(a, y, a + 36, y + 1, "iron", 4.4); c.rect(a, y + 5, a + 36, y + 6, "iron", 1)
        c.rect(a, y1 - 7, a + 36, y1 - 2, "iron", 4); c.rect(a + 14, y1 - 10, a + 22, y1 - 6, "copper", 6)
    c.rect(3434, 984, 3478, y1, "iron", 3.4); c.rect(3434, 984, 3436, y1, "iron", 5.6); c.rect(3475, 984, 3478, y1, "iron", 1.6); c.oval(3441, 990, 3471, 1020, "iron", 1.6); c.oval(3443, 992, 3469, 1018, "copper", 6); c.oval(3447, 996, 3469, 1018, "copper", 3.8); c.rect(3454, 995, 3458, 1015, "copper", 8); c.rect(3446, 1003, 3466, 1007, "copper", 7.4)
    c.rect(3440, 1030, 3472, 1056, "iron", 1); c.rect(3443, 1033, 3469, 1053, "amber", 9, True); c.rect(3443, 1033, 3469, 1038, "amber", 11, True); c.poly([(3449, 1053), (3451, 1044), (3456, 1039), (3461, 1044), (3463, 1053)], "wood", 2, True)
    for x in range(3447, 3468, 5): c.rect(x, 1033, x + 1, 1053, "iron", 2)
    c.rect(3436, 1056, 3476, 1060, "copper", 6); c.rect(3436, 1056, 3476, 1057, "copper", 10); c.cone(3456, 1060, 1102, 15, 26, 1.1, 2)
    for x in (3398, 3430, 3482, 3514): c.rect(x, 1078, x + 2, 1106, "iron", 4); c.rect(x - 1, 1076, x + 3, 1079, "copper", 7)
    for a, b in ((3400, 3430), (3484, 3514)): c.rect(a, 1084, b, 1086, "iron", 5); c.rect(a, 1094, b, 1096, "iron", 4)
    # 楼上：兑账的小间
    wall(c, x0, 745, 3552, 926, "copper", 2.2, .3, -.6, 6, .3, 1.2); band(c, x0, 3552, 838, 6, "copper", 3.6, 5, 2)
    for i in range(4): window(c, 3392 + i * 38, 776, 24, 44, "copper", 3, 7.6 if i == 2 else 0, 40 + i, (1, 2), "amber", "shelf"); window(c, 3392 + i * 38, 858, 24, 44, "copper", 3, 8.4 if i == 0 else 0, 50 + i, (1, 2), "amber", "person")

def exchange(c):
    """奥斯卡证券交易所：街上最大的一栋。六根通顶的扁柱，门洞两层楼高；墙上刻着一条往上走的曲线，走到顶就没地方走了"""
    x0, x1, y0, y1 = 3552, 4206, 556, 1102
    wall(c, x0, y0, x1, y1, "marble", 2.6, .5, -.9, 9, .3, 1.4)
    P = [3552, 3664, 3776, 3946, 4058, 4170]
    # 上层：三层高的长窗，窗里是夜班的灯和人影
    for i, (a, b) in enumerate(zip(P, P[1:])):
        a += 40; b -= 6; w = b - a
        if i == 2:
            continue
        window(c, a + 8, 766, w - 16, 130, "marble", 3, 6.4 if i in (1, 3) else 0, 5 + i, (2, 4), "amber", "none", True)
        if i in (1, 3):
            for k in range(3): x = a + 14 + k * 17; c.rect(x, 876, x + 12, 880, "wood", 2, True); c.poly([(x + 1, 876), (x + 2, 866), (x + 6, 862), (x + 10, 866), (x + 11, 876)], "wood", 2.6, True); c.oval(x + 3, 855, x + 9, 863, "wood", 2.6, True); c.rect(x + 5, 768, x + 6, 790 + k * 5, "wood", 3, True); c.rect(x + 1, 790 + k * 5, x + 11, 793 + k * 5, "amber", 11, True)
        if i in (1, 3): quotes(c, a + 4, 968, b - 4, 1060, i)
        else: window(c, a + 8, 972, w - 16, 84, "marble", 3, 5.6 if i in (0, 4) else 0, 25 + i, (2, 2), "amber", "blind", True)
        c.rect(a + 6, 1074, b - 6, 1090, "marble", 2); c.rect(a + 6, 1089, b - 6, 1090, "marble", 5)
    # 顶上的石板：曲线浮雕
    c.rect(3600, 604, 4164, 700, "marble", 2); c.rect(3600, 604, 4164, 606, "marble", .8); c.rect(3600, 698, 4164, 700, "marble", 5.4); c.grain(3602, 607, 4162, 697, .8, (26, 9), .3, 15)
    pts = [(3616, 686), (3668, 676), (3704, 681), (3752, 660), (3790, 668), (3846, 640), (3884, 652), (3946, 622), (3986, 633), (4050, 606), (4150, 606)]
    c.poly(pts + [(4150, 697), (3616, 697)], "marble", 2.8); c.line([(x, y + 3) for x, y in pts], "copper", 3, 3); c.line(pts, "copper", 8.6, 3); c.line([(x, y - 1) for x, y in pts], "copper", 11)
    for x, y in pts[1:-1]: c.rect(x, y + 4, x + 1, 697, "marble", 1.8)
    for i, x in enumerate(P): pier(c, x, 584, y1, 36, "marble", 3.8, 16, 24, True); c.rect(x - 4, 1062, x + 40, 1102, "marble", 3.6); c.rect(x - 4, 1062, x + 40, 1063, "marble", 6.6); c.rect(x + 32, 1064, x + 40, 1102, "marble", 1.8); c.poly([(x + 6, 588), (x + 18, 596), (x + 30, 588), (x + 30, 592), (x + 18, 600), (x + 6, 592)], "copper", 7)
    band(c, x0 - 8, x1 + 8, 712, 18, "marble", 4.4, 10, 3.4); c.rect(x0 - 8, 722, x1 + 8, 724, "copper", 6); c.rect(x0 - 8, 724, x1 + 8, 725, "copper", 3)
    band(c, x0 - 10, x1 + 10, 572, 14, "marble", 4.2, 8, 3.4)
    # 正门
    gx, a, b = 3879, 3826, 3932; c.shade(b + 14, 960, b + 22, y1, -1.4); c.rect(a - 14, 954, b + 14, y1, "marble", 4.6); c.rect(a - 14, 954, a - 10, y1, "marble", 7); c.rect(b + 8, 954, b + 14, y1, "marble", 2.6); c.rect(a - 18, 948, b + 18, 956, "copper", 5.4); c.rect(a - 18, 948, b + 18, 949, "copper", 10)
    c.rect(a, 966, b, y1, "iron", 1); c.rect(a + 3, 969, b - 3, 1000, "amber", 6.6, True); c.poly([(a + 3, 969), (b - 3, 969), (b - 3, 978), (a + 3, 988)], "amber", 8, True)
    for k in range(-4, 5): c.line([(gx, 1000), (gx + k * 15, 968)], "copper", 4)
    c.rect(a, 1000, b, 1005, "copper", 6); c.rect(a, 1000, b, 1001, "copper", 10); 
    for k in range(4):                                                  # 旋转门：四扇玻璃一格比一格暗
        x = a + 4 + k * 25; c.rect(x, 1006, x + 23, y1, "amber", 7.4 - abs(k - 1) * .9, True); c.poly([(x, 1006), (x + 23, 1006), (x + 23, 1030), (x, 1052)], "amber", 8.6 - abs(k - 1) * .9, True); c.rect(x + 22, 1005, x + 25, y1, "copper", 4); c.rect(x, 1090, x + 23, y1, "copper", 3.4); c.rect(x, 1060, x + 23, 1062, "copper", 7)
    c.poly([(a + 34, 1090), (a + 34, 1058), (a + 39, 1048), (a + 45, 1048), (a + 49, 1058), (a + 49, 1090)], "wood", 2, True); c.oval(a + 37, 1038, a + 47, 1050, "wood", 2, True)
    c.cone(gx, 1005, 1102, 56, 88, .7, 1); c.pool(gx, 1114, 120, 8, 1, 2)
    for s in (-1, 1): lx, ly = lantern(c, gx + s * 82, 1000, 12, "copper", True); c.cone(lx, ly, 1100, 9, 30, 1, 2)
    for q in range(3): c.rect(a - 22 + q * 5, 1090 + q * 5, b + 22 - q * 5, 1096 + q * 5, "marble", 4) if False else None

def quotes(c, x0, y0, x1, y1, i):
    """门两边各一块行情牌，铜框、翻牌的。左边是一格格的高低柱，右边是一行行名字和价钱；只有几格亮着"""
    r = rng(i, 71); c.shade(x0 - 1, y1 + 5, x1 + 4, y1 + 10, -1.2); c.rect(x0 - 3, y0 - 5, x1 + 3, y1 + 5, "copper", 4.4); c.rect(x0 - 3, y0 - 5, x1 + 3, y0 - 4, "copper", 8); c.rect(x0 - 3, y0 - 4, x0 - 1, y1 + 5, "copper", 6); c.rect(x1 + 1, y0 - 4, x1 + 3, y1 + 5, "copper", 2.6); c.rect(x0, y0, x1, y1, "iron", .8)
    c.poly([(x0 + 6, y0 - 5), (x1 - 6, y0 - 5), (x1 - 14, y0 - 11), (x0 + 14, y0 - 11)], "copper", 5.2); c.rect(x0 + 14, y0 - 12, x1 - 14, y0 - 11, "copper", 8.4)
    if i == 1:
        y = y1 - 14; x = x0 + 5
        while x < x1 - 6:                                              # 高低柱：一根细芯、一截实身，跌的那几根是暗红的
            up = r.random() < .68; h = int(r.integers(9, 24)); y = min(y1 - 10, max(y0 + 20, y + (-1 if up else .8) * int(r.integers(5, 14)))); m, l = ("amber", 8.6) if up else ("rose", 6)
            c.rect(x + 1, y - h // 2 - 5, x + 2, y + h // 2 + 5, m, l - 2.6, True); c.rect(x, y - h // 2, x + 4, y + h // 2, m, l, True); c.rect(x + 3, y - h // 2, x + 4, y + h // 2, m, l - 2.4, True); x += 6
        for q in (y0 + 24, y0 + 48, y0 + 72): c.rect(x0 + 1, q, x1 - 1, q + 1, "iron", 2.2) if False else None
    else:
        for j, y in enumerate(range(y0 + 5, y1 - 8, 11)):                 # 翻牌：每行一条长的名字、一条短的价钱，中间一道折缝
            on = j in (1, 4); a = x0 + 4; e = x0 + int((x1 - x0) * .60)
            c.rect(a, y, x1 - 4, y + 8, "iron", 2.4); c.rect(a, y + 4, x1 - 4, y + 5, "iron", .6)
            w = int(r.integers(14, e - a - 6)); c.rect(a + 2, y + 2, a + 2 + w, y + 6, "amber" if on else "copper", 8 if on else 5.4, on)
            w = int(r.integers(9, 16)); c.rect(x1 - 6 - w, y + 2, x1 - 6, y + 6, "rose" if j == 5 else "amber" if on else "copper", 7 if on else 5, on or j == 5); c.rect(a, y + 4, x1 - 4, y + 5, "iron", .8)
    c.poly([(x0, y0), (x0 + 14, y0), (x0, y0 + 26)], "iron", 2.6)

def member(c):
    """会员柜台：右边铺着毯子的大门给会员；左边那扇矮门给别人，封了一半，门口就是下货道的楼梯"""
    x0, x1, y0, y1 = 4352, 4570, 938, 1142
    wall(c, x0, y0, x1, y1, "plum", 2.5, .3, -.7, 17, .24, .8); pier(c, x0, y0, y1, 13, "copper", 3.6, 8, 14); pier(c, x1 - 13, y0, y1, 13, "copper", 3.2, 8, 14); pier(c, 4432, y0, y1, 11, "copper", 3.4, 8, 14); band(c, x0 - 3, x1 + 3, 962, 10, "copper", 4.6, 8, 3)
    a, b = 4456, 4546; c.rect(a - 6, 990, b + 6, y1, "copper", 4.4); c.rect(a - 6, 990, b + 6, 991, "copper", 9); c.rect(a, 996, b, y1, "amber", 5, True); c.poly([(a, 996), (b, 996), (b, 1020), (a, 1044)], "amber", 6.4, True)
    for q in range(a + 6, b - 6, 13):                                    # 后墙一格格的存单柜
        for w in range(1034, 1096, 9): c.rect(q, w, q + 12, w + 8, "amber", 3.6 - (w - 1034) * .014, True); c.rect(q, w, q + 12, w + 1, "amber", 5, True); c.rect(q + 5, w + 4, q + 7, w + 5, "amber", 7, True)
    c.poly([(4486, 1110), (4488, 1090), (4495, 1084), (4507, 1084), (4514, 1090), (4516, 1110)], "wood", 2, True); c.oval(4493, 1068, 4509, 1086, "wood", 2.4, True); c.line([(4496, 1070), (4489, 1060), (4485, 1062)], "wood", 2.4, 2, True); c.line([(4506, 1070), (4513, 1060), (4517, 1062)], "wood", 2.4, 2, True); c.rect(4503, 1075, 4506, 1078, "amber", 12, True)
    c.rect(4464, 1104, 4538, 1108, "copper", 8, True); c.rect(4464, 1104, 4538, 1105, "copper", 11, True); c.rect(4466, 1108, 4536, y1 - 2, "wood", 3.4, True); c.rect(4466, 1108, 4536, 1111, "wood", 1.6, True)
    for q in (4470, 4487, 4504, 4521): c.rect(q, 1114, q + 13, 1136, "wood", 2.4, True); c.rect(q, 1135, q + 13, 1136, "wood", 5.6, True); c.poly([(q + 6, 1118), (q + 10, 1125), (q + 6, 1132), (q + 2, 1125)], "copper", 5, True)
    for q, h in ((4520, 9), (4526, 5), (4478, 4)): c.rect(q, 1104 - h, q + 5, 1104, "amber", 9, True); c.rect(q, 1104 - h, q + 5, 1105 - h, "amber", 12, True); c.rect(q + 3, 1105 - h, q + 5, 1104, "amber", 7, True)
    for s in (-1, 1):                                                   # 绒帘子
        e = a if s < 0 else b
        for k in range(6): c.poly([(e, 996), (e - s * (40 - k * 6), 996), (e - s * (30 - k * 5), 1050), (e - s * (13 - k * 2), 1078), (e - s * (18 - k * 3), y1), (e, y1)], "rose", 2.2 + (k % 2) * 1.6 + k * .2, True)
        c.rect(min(e, e - s * 15), 1075, max(e, e - s * 15), 1080, "copper", 9, True)
    c.rect(4499, 996, 4500, 1012, "iron", 1, True); c.poly([(4490, 1012), (4510, 1012), (4514, 1018), (4486, 1018)], "amber", 13, True)
    c.rect(a, 988, b, 1002, "wood", 1.4)                                # 檐子底下的横梁：不让灯光从花边缝里漏成一排点
    awning(c, a - 10, b + 10, 976, 15, "rose", 4, None, seed=9); c.rect(a + 6, 1140, b - 6, 1176, "rose", 4.4); c.rect(a + 6, 1140, a + 8, 1174, "copper", 6); c.rect(b - 8, 1140, b - 6, 1174, "copper", 5); c.cone(4501, 1100, 1142, 40, 52, .8, 1)
    c.rect(4380, 1066, 4418, y1, "iron", 1); c.rect(4383, 1069, 4415, y1, "wood", 2.6); c.rect(4383, 1069, 4385, y1, "wood", 4.4); c.rect(4389, 1078, 4409, 1086, "amber", 7, True); c.poly([(4378, 1092), (4420, 1082), (4421, 1088), (4379, 1099)], "wood", 5); c.poly([(4378, 1118), (4420, 1112), (4421, 1118), (4379, 1125)], "wood", 4.4)
    for x, y in ((4382, 1094), (4415, 1085), (4382, 1119), (4415, 1114)): c.rect(x, y, x + 2, y + 2, "iron", 7)
    window(c, 4376, 992, 44, 40, "plum", 3, 0, 7, (2, 1))

def office(c):
    """办公室：灯全开着，一人守一摞纸"""
    x0, x1, y0, y1 = 4330, 4660, 752, 926
    wall(c, x0, y0, x1, y1, "stone", 2.7, .3, -.7, 27, .26, 1); band(c, x0, x1, 836, 6, "stone", 3.4, 5, 2)
    for j, y in enumerate((776, 856)):
        for i in range(3):
            x = x0 + 18 + i * 74; on = (i + j * 2) % 3 != 1; window(c, x, y, 58, 44, "stone", 3, 7 + (i == j) * 1.4 if on else 0, 60 + i + j * 5, (3, 0), "amber", "none")
            if on:
                c.rect(x + 1, y + 31, x + 57, y + 34, "wood", 2, True); r = rng(i, j)
                for k in range(4): q = x + 5 + k * 13; h = int(r.integers(3, 15)); c.rect(q, y + 31 - h, q + 8, y + 31, "marble", 8, True); c.rect(q + 5, y + 31 - h, q + 8, y + 31, "marble", 5, True)
                q = x + 30; c.poly([(q - 7, y + 31), (q - 5, y + 22), (q, y + 19), (q + 5, y + 22), (q + 7, y + 31)], "wood", 2, True); c.oval(q - 4, y + 11, q + 4, y + 20, "wood", 2, True); c.rect(x + 12, y, x + 13, y + 7, "iron", 1, True); c.rect(x + 7, y + 7, x + 18, y + 9, "amber", 13, True)
    ac(c, 4400, 906, 3.4); ac(c, 4480, 826, 3.2); pipe(c, 4336, 760, 926, 4, "iron", 3)

def blackend(c):
    """尽头：一栋没有灯的楼和一道关着的大铁门，城还没完，只是不让再往前"""
    x0, x1, y0, y1 = 4644, 4800, 330, 1142
    wall(c, x0, y0, x1, y1, "iron", 2, .3, -.7, 37, .3, 1.6)
    for x in range(x0 + 4, x1, 26): c.rect(x, y0, x + 7, y1, "iron", 2.8); c.rect(x, y0, x + 1, y1, "iron", 4.4); c.rect(x + 7, y0, x + 9, y1, "iron", .8)
    for y in range(y0 + 40, 900, 74): c.rect(x0, y, x1, y + 6, "iron", 2.4); c.rect(x0, y, x1, y + 1, "iron", 4)
    c.rect(4690, 760, 4699, 790, "amber", 8, True); c.rect(4690, 760, 4699, 768, "amber", 9.6, True)
    c.rect(4660, 960, 4800, y1, "iron", 1); c.rect(4664, 966, 4800, y1, "iron", 2.6); band(c, 4654, 4800, 950, 12, "iron", 3.4, 9, 2.4)
    for x in range(4668, 4800, 22): c.rect(x, 972, x + 17, y1 - 4, "iron", 2); c.rect(x, 972, x + 1, y1 - 4, "iron", 4.6); c.rect(x + 15, 972, x + 17, y1 - 4, "iron", .8)
    for y in (1010, 1090): c.rect(4664, y, 4800, y + 6, "iron", 3.4); c.rect(4664, y, 4800, y + 1, "iron", 5.6)
    # 锈从铆钉往下淌，几块换过的旧板，门缝拿链子锁着；门边一盏值夜的灯
    c.grain(4666, 974, 4798, y1 - 6, 1.1, (17, 21), .3, 38); c.stains(4666, 1016, 4798, y1 - 6, 16, 39, .9, (14, 60)); c.stains(4666, 966, 4798, 1090, 14, 40, -.9, (16, 70))
    for a, b, t, u, m, l in ((4668, 4685, 1052, 1086, "iron", 3), (4734, 4773, 1040, 1088, "wood", 2.8), (4756, 4773, 976, 1008, "copper", 2.4)): c.rect(a, t, b, u, m, l); c.rect(a, t, b, t + 1, m, l + 2.2); c.rect(b - 2, t + 1, b, u, m, l - 1.2); c.stains(a, u, b, u + 26, 3, a, -.7, (8, 24)); c.grain(a, t + 2, b - 2, u, 1, (12, 5), .4, t)
    c.rect(4732, 972, 4735, y1 - 4, "iron", .4); c.line([(4722, 1072), (4730, 1079), (4738, 1078), (4746, 1070)], "iron", 6, 2); c.rect(4729, 1078, 4739, 1088, "copper", 6); c.rect(4729, 1078, 4739, 1079, "copper", 9); c.rect(4736, 1080, 4739, 1088, "copper", 3.6)
    lx, ly = lantern(c, 4690, 992, 12, "iron"); c.cone(lx, ly, 1142, 8, 40, 1, 3); c.pool(4690, 1148, 44, 5, 1, 2)

def clock(c):
    # 屋顶：交易所的钟和天线、办公室楼顶的风机
    c.rect(3880, 470, 3990, 552, "marble", 3); c.fall(3880, 470, 3990, 552, .4, -.8, 3, 3); c.rect(3874, 464, 3996, 472, "marble", 4); c.rect(3874, 464, 3996, 465, "marble", 7); c.oval(3906, 482, 3964, 540, "copper", 4); c.oval(3910, 486, 3960, 536, "amber", 8.6, True); c.poly([(3913, 500), (3926, 489), (3948, 489), (3958, 503)], "amber", 10, True)
    c.line([(3935, 511), (3935, 492)], "iron", 0, 2); c.line([(3935, 511), (3923, 518)], "iron", 0, 2); c.rect(3980, 473, 3990, 552, "marble", 1.6)
    for x in range(4080, 4082): c.rect(x, 430, x + 1, 552, "iron", 4)
    for y, w in ((444, 14), (462, 20), (484, 26)): c.rect(4081 - w, y, 4081 + w, y + 2, "iron", 4)

def fans(c):
    for x in (4390, 4440, 4500): c.rect(x, 712, x + 36, 742, "iron", 2.8); c.rect(x, 712, x + 36, 713, "iron", 5); c.rect(x + 31, 713, x + 36, 742, "iron", 1.6); c.oval(x + 6, 716, x + 28, 738, "iron", 1.2); c.line([(x + 10, 720), (x + 24, 734)], "iron", 4, 2); c.line([(x + 24, 720), (x + 10, 734)], "iron", 3, 2)

def between(c):
    """交易所和会员柜台之间夹着的窄楼"""
    wall(c, 4206, 906, 4352, 1142, "stone", 2.2, .2, -.8, 51, .3, 0); band(c, 4200, 4356, 902, 8, "stone", 3.6, 5, 2)
    for y in (984,): window(c, 4236, y, 30, 40, "stone", 2.8, 6, y, (1, 1), "amber", "curtain"); balcony(c, 4286, y + 44, 46, 3, y)

def draw(c):
    moved(c, 300, between, member, office, blackend, fans); moved(c, 240, kaka, exchange, clock)
    lift_cage(c, 4600, 940, 1452, (1045, 1230, 1450), back=((1060, 1226), (1244, 1446)))
    deck(c, 3250, 4230, 1170, "marble", 4.2, 14, 74, 42, ((3800, 3960),)); deck(c, 4316, 4656, 1230, "marble", 4, 14, 74, 41)
    deck(c, 3364, 3774, 985, "iron", 3, 13, 0, 43); deck(c, 4322, 4656, 1045, "stone", 3.2, 12, 0, 44); deck(c, 3546, 4214, 800, "marble", 4, 14, 0, 45)
    street(c, 3034, 4296, 1350, "marble", 3.4, 24, 9, 52); street(c, 4344, 4800, 1450, "stone", 3.4, 24, 8, 53)
    steps(c, L.N["广场东"], L.N["金廊西"], "step", 4, "marble"); steps(c, L.N["会员街西"], L.N["金街东"], "step", 3.8); steps(c, L.N["办公廊西"], L.N["金廊东"], "iron", 3.4)
    steps(c, L.N["金梯脚"], L.N["金梯头"], "iron", 3); steps(c, L.N["外梯脚"], L.N["楼顶东"], "iron", 3)
    for x in (3590, 4180):
        for q, yy in globe_post(c, x, 1348, 116, 3, 2, 12): c.cone(q, yy, 1344, 8, 32, .8, 2)
