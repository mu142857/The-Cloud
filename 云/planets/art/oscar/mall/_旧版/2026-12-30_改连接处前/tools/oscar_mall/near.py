"""和街一样快、但在人前面的一层：栏杆、台阶扶手、拱廊前排的柱子、天桥前栏。细的、疏的，不挡脸。"""
from .kit import Can, rng
from .parts import *
from . import layout as L
from .mid import bridge_y, BALC

def guard(c, a, b, y, h=17, m="iron", l=2.2, step=40):
    rail(c, a, y, b, y, h, m, l, step, "none")
    c.line([(a, y - h // 2), (b, y - h // 2)], m, l + .4)

def slope(c, a, b, h=20, l=2.2, m="iron", off=4):
    p, q = L.N[a], L.N[b]
    if p[0] > q[0]: p, q = q, p
    
    rail(c, p[0], p[1] + off, q[0], q[1] + off, h, m, l, 34, "none")

def pillar(c, x, y0, y1, w, m, l):
    """拱廊前排的方柱：站在近处，全黑，只有朝灯那边的棱亮"""
    c.rect(x, y0, x + w, y1, m, l); c.rect(x, y0, x + 2, y1, m, l + 2.6); c.rect(x + w - 6, y0, x + w, y1, m, l - .8); c.grain(x, y0, x + w, y1, .8, (9, 7), .35, x)
    for y, h in ((y0 + 26, 8), (y1 - 26, 26)): c.rect(x - 4, y, x + w + 4, y + h, m, l + .3); c.rect(x - 4, y, x + w + 4, y + 1, m, l + 3); c.rect(x - 4, y + h - 1, x + w + 4, y + h, m, 0)
    c.rect(x + 7, y0 + 52, x + w - 9, y1 - 40, m, l - .6); c.rect(x + 7, y1 - 41, x + w - 9, y1 - 40, m, l + 1.8)

def draw():
    c = Can(L.W, L.H)
    for x in (1010, 1268, 1500, 1700): pillar(c, x, 1448, 1616, 24, "wood", .9)
    for x in (2934, 3216, 3500, 3764, 4070): pillar(c, x, 1452, 1616, 22, "iron", .9)
    for a, b, y in ((354, 684, 1414), (474, 630, 1254), (722, 1172, 1174), (930, 1068, 959), (1092, 1172, 959), (962, 1240, 784), (3300, 4210, 1174), (4336, 4574, 1234), (3440, 3690, 989), (4354, 4574, 1049), (3712, 4140, 804)): guard(c, a, b, y)
    for a, b in (("消防梯脚", "消防折"), ("消防折", "外廊西"), ("矮顶阶", "店顶西"), ("金梯脚", "金梯头"), ("外梯脚", "楼顶东"), ("金街梯脚", "金街梯头"), ("卸货东", "卸货梯口"), ("厅东", "拱廊西"), ("上街梯脚", "上街梯口")): slope(c, a, b)
    c.cut(4300, 1420, 4480, 1484); c.cut(1080, 1340, 1215, 1414); c.cut(3110, 1150, 3170, 1224); c.cut(860, 1550, 980, 1624)      # 楼梯口上面那段在街面后头，扶手不画到前面来
    for a, b in (("扶梯东脚", "扶梯东口"), ("扶梯西脚", "扶梯西口")):        # 扶梯：近的这道护板和扶手
        (x0, y0), (x1, y1) = L.N[a], L.N[b]; n = 22; at = lambda u: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u)
        # 桁架身子：上弦、下弦、一格一格的斜撑，中间衬着暗铁板；玻璃护板只剩几道立框和一条反光；最上面是黑胶扶手
        c.poly([(x0 - 14, y0 + 4), (x0, y0 + 2), (x1, y1 + 2), (x1 + 14, y1 + 2), (x1 + 14, y1 + 20), (x1, y1 + 20), (x0 + 24, y0 + 13), (x0 - 14, y0 + 13)], "iron", 1.3)
        for i in range(1, n): (p, q), (g, h) = at(i / n), at((i + 1) / n); i % 2 and c.line([(p, q + 5), (g, h + 17)], "iron", 3.2, 2); i % 2 or c.line([(p, q + 17), (g, h + 5)], "iron", 2.4, 2)
        c.line([(x0 - 14, y0 + 4), (x0, y0 + 2), (x1, y1 + 2), (x1 + 14, y1 + 2)], "iron", 4.6, 3); c.line([(x0 - 4, y0 + 1), (x1 + 4, y1 + 1)], "copper", 7); c.line([(x0 + 24, y0 + 14), (x1, y1 + 19), (x1 + 14, y1 + 19)], "iron", 3.6, 2)
        for i in range(0, n + 1, 2): x, y = at(i / n); c.rect(x, y - 15, x + 2, y + 2, "iron", 2.6); c.rect(x, y - 15, x + 1, y + 2, "iron", 4.8)
        for i in range(1, n, 4): (p, q), (g, h) = at(i / n), at((i + .7) / n); c.line([(p, q - 5), (g - 4, h - 11)], "tile", 5)
        for i in range(2, n, 5): x, y = at(i / n); c.rect(x - 1, y - 3, x + 5, y - 1, "amber", 9, True)                            # 踢脚边上隔一段一盏小灯
        c.line([(x0 - 16, y0 - 14), (x0 - 4, y0 - 17), (x1 + 4, y1 - 17), (x1 + 14, y1 - 15)], "iron", 1.4, 3); c.line([(x0 - 16, y0 - 15), (x0 - 4, y0 - 18), (x1 + 4, y1 - 18), (x1 + 14, y1 - 16)], "iron", 5.6)
    c.cut(3130, 1290, 3300, 1384); c.cut(1480, 1130, 1640, 1224)
    for a, b in ((1246, L.MID - BALC - 4), (L.MID + BALC + 4, 3618)):      # 吊桥的近栏
        for x in range(a + 6, b - 4, 29): y = round(bridge_y(x)); c.rect(x, y - 15, x + 2, y + 6, "iron", 2.4); c.rect(x, y - 15, x + 1, y + 6, "iron", 4)
        for o, l, w in ((-16, 5, 1), (-15, 1.6, 1), (-7, 3, 1), (5, 3, 2)): c.line([(x, round(bridge_y(x)) + o) for x in range(a, b, 6)] + [(b, round(bridge_y(b)) + o)], "iron", l, w)
    y = 730; a, b = L.MID - BALC + 14, L.MID + BALC - 14                    # 金阳台的近栏：鼓肚小柱，压一道厚金条，只到主角的腰
    for i, x in enumerate(range(a, b - 6, 9)): c.rect(x, y - 9, x + 4, y + 4, "gold", 5); c.rect(x, y - 9, x + 1, y + 4, "gold", 10); c.rect(x - 1, y - 5, x + 5, y + 1, "gold", 6.4); c.rect(x + 3, y - 5, x + 5, y + 1, "gold", 3)
    for x in range(a, b, 94): c.rect(x - 1, y - 13, x + 9, y + 5, "gold", 6.6); c.rect(x - 1, y - 13, x + 2, y + 5, "gold", 11); c.rect(x + 6, y - 13, x + 9, y + 5, "gold", 3.4)
    c.rect(a - 4, y - 14, b + 4, y - 9, "gold", 8); c.rect(a - 4, y - 14, b + 4, y - 13, "gold", 14); c.rect(a - 4, y - 10, b + 4, y - 9, "gold", 3.6); c.rect(a - 4, y + 3, b + 4, y + 6, "gold", 6)
    for s in (-1, 1): guard(c, *sorted((L.MID + s * 60, L.MID + s * 372)), 1046, 17, "copper", 3)
    return c
WET = [(0, 930, 1590), (704, 1790, 1380), (1262, 3230, 1190), (3110, 4290, 1350), (4350, 4800, 1450)]      # 湿地：左、右、脚底 y
