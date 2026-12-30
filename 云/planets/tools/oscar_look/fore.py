"""最近的一层：大块、暗、有自己的形和一道边光，走得比街快。每件都不是色块：叶簇、石纹、绒绳、灯罩都看得见"""
import math, numpy as np
from .kit import K, rng, M
from .parts import *
from . import ground as GR
def dark(c, k=.42, d=-.2, top=4.6): c.l[:] = np.where(c.m > 0, np.clip(c.l * k + d, 0, top), 0); c.g *= .4; return c
def privet():
    """两丛矮的，中间断开，一高一低；朝灯那边的叶子接得到一点光"""
    c = room(230, 52)
    for x0, x1, top, sd in ((8, 104, 22, 5), (30, 74, 12, 9), (148, 214, 28, 6)):
        r = rng(sd, 3); w = x1 - x0
        for k in range(int(w * 1.7)):
            u = r.random(); x = x0 + u * w; b = top + (52 - top) * (1 - math.sin(math.pi * min(1, max(0, u)))) * .7; y = r.uniform(b, 54); q = r.uniform(3.4, 6.2); l = 3.9 - (y - b) / 7 + (x < x0 + w * .45) * .9 + r.uniform(-.7, .7); c.poly([(x - q, y + 1), (x - q * .2, y - q * .7), (x + q, y - q * .3), (x + q * .3, y + q * .6)], "hedge", max(0, l)); l > 2.6 and c.line([(x - q, y), (x - q * .2, y - q * .7), (x + q, y - q * .3)], "hedge", min(6, l + 1.6))
    return c
def palm():
    """贴着镜头垂下来的几片棕榈叶，从一只铜盆里斜着伸进画面"""
    c = room(210, 170); r = rng(17); X, Y = 34, 176
    for k, (dx, dy, sag) in enumerate(((60, 150, 30), (112, 128, 52), (150, 84, 62), (20, 128, 10), (168, 40, 50))):
        P = [(X + dx * u, Y - dy * math.sin(u * 1.75) + sag * u * u) for u in np.linspace(0, 1, 16)]; l = 2.2 + k % 2 * .8
        for (x, y), (x2, y2), u in zip(P, P[1:], np.linspace(0, 1, 15)):
            h = 26 * math.sin(math.pi * min(1, .16 + u * .84)) + 3; a = math.atan2(y2 - y, x2 - x)
            for s in (-1, 1): e = (x + math.cos(a + s * 1.1) * h, y + math.sin(a + s * 1.1) * h + h * .3); c.poly([(x, y), (x2, y2), e], "hedge", max(0, l - (s > 0) * 1.3 + r.uniform(-.3, .3))); s < 0 and c.line([(x, y), e], "hedge", l + 1.8)
        c.line(P, "hedge", 5, 2)
    return c
def pans():
    """后厨头顶那根挂锅的横杆，锅底朝着镜头"""
    c = room(190, 74); c.rect(0, 10, 190, 15, "copper", 2); c.rect(0, 10, 190, 11, "copper", 6)
    for x, r, l in ((28, 17, 2.6), (76, 23, 2), (124, 15, 3), (164, 20, 2.2)): c.rect(x - 2, 6, x + 3, 74 - 2 * r - 2, "copper", l); c.rect(x - 2, 6, x - 1, 74 - 2 * r - 2, "copper", l + 3); y = 73 - r; c.oval(x + .5, y, r, r, "copper", l); a = c.disc(x + .5, y, r, r); u = (xx - x) / r + (yy - y) / r; c.shade(a & (u < -.75), 1.6); c.shade(a & (u > .7), -1); c.oval(x + .5, y, r * .62, r * .62, "copper", l - .8); c.line([(x - r * .8, y - r * .5), (x - r * .3, y - r * .92), (x + r * .3, y - r * .95)], "copper", l + 4)
    return c
def ingots():
    """一只推车，码着三层金条，盖布掀开一半"""
    c = room(176, 110); r = rng(3)
    for j in range(3):
        for i in range(4): x, y = 26 + i * 32 + j * 5, 76 - j * 17; l = 3.4 - i * .4; i < 4 - j * .5 and (c.poly([(x, y), (x + 5, y - 15), (x + 26, y - 15), (x + 31, y)], "gold", l), c.rect(x + 5, y - 15, x + 26, y - 12, "gold", l + 2.6), c.poly([(x, y), (x + 5, y - 15), (x + 8, y - 15), (x + 5, y)], "gold", l + 1.2))
    c.poly([(106, 22), (150, 30), (166, 62), (168, 80), (128, 80), (120, 52), (98, 34)], "wine", 1.8); c.poly([(106, 22), (124, 25), (136, 54), (140, 80), (128, 80), (120, 52), (98, 34)], "wine", 3.2); c.rect(14, 77, 170, 86, "copper", 2); c.rect(14, 77, 170, 78, "copper", 6)
    for x in (40, 142): c.oval(x + .5, 98, 11, 11, "cloth", 1.6); c.oval(x + .5, 98, 6, 6, "copper", 4); c.oval(x - 1, 96, 2.4, 2.4, "gold", 7)
    return c
def bigurn():
    """贴着镜头的大石瓶，瓶里一丛叶子探出来"""
    c = room(130, 190); t = K(130, 190); x, y = 64, 190
    pts = [(-.5, 1), (-.62, .97), (-.5, .92), (-.34, .84), (-.44, .74), (-.92, .52), (-1, .36), (-.72, .18), (-.3, .08), (-.34, .04), (-.56, .02), (-.56, 0)]; w, h = 34, 84; a = t.area([(x + p * w, y - q * h) for p, q in pts] + [(x - p * w, y - q * h) for p, q in pts[::-1]]); u = (xx - x) / w; t.put(a, "stone", 5 + np.select([u < -.72, u < -.4, u < -.12, u < .3, u < .66], [.2, 3.4, 1.6, 0, -1.6], -2.6))
    for q in (.9, .74, .36, .08): b = a & (np.abs(yy - (y - q * h)) < 1.6); t.shade(b, 1.6); t.shade(np.roll(b, 2, 0) & a, -1.6)
    for k in np.linspace(-.8, .8, 9): t.shade(a & (yy > y - h * .7) & (yy < y - h * .4) & (np.abs(u - k * (.7 + .3 * np.sin((yy - y + h * .7) / h * 6))) < .03), -1.6)
    dark(t, .5); boughs(c, x + 2, y - h - 2, 34, 70, 3, 3.3, 6.1); c.m[c.m == M["leaf"]] = M["hedge"]; c.over(t); return c
def lantern():
    """头顶垂下来的一盏六角大灯：黑铜架子，玻璃里一团亮；吊着的，会晃"""
    c = room(74, 128); x = 36; c.rect(x, 0, x + 2, 34, "copper", 2.4); c.rect(x, 0, x + 1, 34, "copper", 4.6)
    c.poly([(x - 7, 40), (x + 9, 40), (x + 26, 56), (x - 24, 56)], "copper", 1.6); c.poly([(x - 7, 40), (x - 1, 40), (x - 8, 56), (x - 24, 56)], "copper", 3.4); c.oval(x + 1, 37, 5, 5, "copper", 3)
    c.poly([(x - 21, 58), (x + 23, 58), (x + 15, 108), (x - 13, 108)], "amber", 6.6); c.oval(x + 1, 84, 11, 17, "amber", 9); c.oval(x + 1, 86, 6, 11, "amber", 11)
    for a, b in ((-21, -13), (-8, -5), (9, 6), (23, 15)): c.line([(x + a, 58), (x + b, 108)], "copper", 2.2 if a > 0 else 3.6, 3 if abs(a) > 10 else 2)
    c.rect(x - 24, 55, x + 27, 59, "copper", 2.6); c.rect(x - 24, 55, x + 27, 56, "copper", 6); c.rect(x - 15, 107, x + 18, 111, "copper", 2.4); c.rect(x - 15, 107, x + 18, 108, "copper", 5.6); c.poly([(x - 8, 111), (x + 10, 111), (x + 1, 124)], "copper", 2); return c
def rope():
    """两根大铜柱挂一条绒绳：绳往下坠，绒面上有一道亮"""
    c = room(230, 96)
    f = lambda x: 26 + 44 * (1 - ((x - 115) / 97) ** 2)
    for o, w, l in ((4, 9, 1.4), (2, 7, 2.6), (0, 3, 4.4)): c.line([(x, f(x) + o - 2) for x in range(18, 213, 5)], "wine", l, w)
    for x in range(26, 210, 9): c.line([(x, f(x) - 2), (x + 3, f(x) + 6)], "wine", 1.2)
    for x in (16, 214):
        c.rect(x - 4, 22, x + 5, 96, "copper", 2.4); c.rect(x - 4, 22, x - 1, 96, "copper", 4.8); c.rect(x + 2, 22, x + 5, 96, "copper", 1.2); c.rect(x - 7, 26, x + 8, 32, "copper", 3.4); c.rect(x - 7, 26, x + 8, 27, "copper", 7); c.oval(x + .5, 14, 9, 9, "copper", 2.8); c.oval(x - 2, 11, 5, 5, "copper", 5.6); c.oval(x - 3, 10, 2, 2, "gold", 9)
    return c
def pier():
    """一根贴着镜头的大石柱：凹槽一道深一道亮，朝灯那侧接着暖光，柱脚三道线"""
    c = room(60, 300); a = c.box(8, 0, 52, 300); u = (xx - 30) / 22; c.put(a, "stone", 2.2 + np.select([u < -.8, u < -.5, u < -.1, u < .3, u < .7], [2.6, 1.6, .7, 0, -.8], -1.5))
    for q in range(12, 50, 7): c.rect(q, 0, q + 2, 278, "stone", 1.2 - (q - 12) / 40); c.rect(q + 2, 0, q + 3, 278, "stone", 4.4 - (q - 12) / 13)
    s = xx + yy * .8; c.shade(a & (s % 170 < 22), .8); c.rect(8, 0, 9, 278, "copper", 6.4)
    for y, h, w, l in ((276, 5, 26, 4), (281, 8, 24, 2.4), (289, 11, 29, 3.2)): c.rect(30 - w, y, 30 + w, y + h, "stone", l); c.rect(30 - w, y, 30 + w, y + 1, "stone", l + 2.6); c.rect(30 + w * .4, y + 1, 30 + w, y + h, "stone", l - 1.2)
    return c
def fringe():
    """头顶店棚垂下来的一道：绒布一折一折，边上一道金线，坠着穗"""
    c = room(300, 58); n = 10; w = 30
    for i in range(n):
        x = i * w; a = c.area([(x, 0), (x + w, 0), (x + w, 34), (x + w * .5, 46), (x, 34)]); u = (xx - x) / w; c.put(a, "wine", 1.6 + np.select([u < .16, u < .42, u < .6, u < .84], [1.6, .2, 1.3, -.4], -1.2) - yy * .012); c.line([(x, 34), (x + w * .5, 46), (x + w, 34)], "gold", 4.6, 2); c.rect(x + w * .5 - 1, 46, x + w * .5 + 2, 55, "gold", 3.4); c.rect(x + w * .5 - 1, 46, x + w * .5, 55, "gold", 6)
    c.rect(0, 26, 300, 28, "gold", 3.6); return c
def trolley():
    """旅馆的行李车：铜管弯成的鸟笼架，下头码着三只皮箱，搭着一件外套"""
    c = room(190, 170); t = 34; L_, R_ = 22, 168
    for o, l in ((6, 1.4), (3, 2.6), (0, 5)): c.line([(L_ + o, 150), (L_ + o, 60), (L_ + 8 + o * .6, 36 + o), (L_ + 34, 18 + o), (95, 12 + o), (R_ - 34, 18 + o), (R_ - 8 - o * .6, 36 + o), (R_ - o, 60), (R_ - o, 150)], "copper", l, 3)
    c.oval(95.5, 8, 6, 6, "copper", 3); c.oval(94, 6, 3, 3, "gold", 7)
    for x, y, w, h, m, l in ((34, 146, 96, 34, "wood", 2.6), (48, 112, 78, 26, "wine", 2.4), (60, 86, 44, 18, "copper", 2.2)):
        a = c.area([(x + 2, y), (x, y - 2), (x, y - h + 3), (x + 3, y - h), (x + w - 3, y - h), (x + w, y - h + 3), (x + w, y - 2), (x + w - 2, y)]); c.put(a, m, l - (yy - y + h) / h * .8 + (xx < x + w * .4) * .6); c.shade(a & ~np.roll(a, 1, 0), 2.6); c.shade(a & ~np.roll(a, 1, 1), 1.8); c.shade(a & (((xx - x) + (yy - y)) % 61 < 9), .7)
        for q in (.2, .78): c.rect(x + w * q, y - h, x + w * q + 5, y, "wood", 1.4); c.rect(x + w * q, y - h, x + w * q + 1, y, "wood", 3.6); c.rect(x + w * q, y - h * .56, x + w * q + 5, y - h * .56 + 4, "gold", 5)
        c.line([(x + w * .4, y - h), (x + w * .43, y - h - 5), (x + w * .57, y - h - 5), (x + w * .6, y - h)], "wood", 2.6, 2)
    c.rect(18, 146, 173, 154, "copper", 2); c.rect(18, 146, 173, 147, "copper", 6)
    for x in (38, 152): c.oval(x + .5, 161, 8, 8, "cloth", 1.6); c.oval(x + .5, 161, 4, 4, "copper", 4)
    return c
def planter():
    """矮矮一只铜花箱，里头一丛低叶子"""
    c = room(200, 84); boughs(c, 58, 52, 34, 46, 5, 3.3, 6.1); boughs(c, 112, 54, 38, 52, 6, 3.3, 6.1); boughs(c, 156, 52, 28, 34, 7, 3.3, 6.1); c.m[c.m == M["leaf"]] = M["hedge"]; c.l[c.m > 0] = np.clip(c.l[c.m > 0], 0, 5)
    a = c.box(18, 46, 184, 84); c.put(a, "copper", 2.4 - (xx - 18) / 166 * 1.2); c.rect(14, 42, 188, 49, "copper", 2.8); c.rect(14, 42, 188, 43, "copper", 6.6); c.rect(14, 48, 188, 49, "copper", 1)
    for x in range(26, 176, 38): c.rect(x, 54, x + 30, 82, "copper", 1.6); c.rect(x, 54, x + 30, 55, "copper", .4); c.poly([(x + 3, 80), (x + 15, 58), (x + 27, 80)], "copper", 2.8); c.poly([(x + 15, 58), (x + 27, 80), (x + 15, 80)], "copper", 1.8)
    return c
PIECES = {"行李车": trolley, "花箱": planter, "树篱": privet, "石瓶": bigurn, "吊灯": lantern, "绒绳": rope, "石柱": pier, "棚沿": fringe, "棕榈": palm, "铜锅": pans, "金条车": ingots}
HANG = {"吊灯", "棚沿", "铜锅"}; SWAY = {"吊灯"}; SP = 1.32
# 哪一件、镜头正中走到世界 x 时它在画面正中往右 dx、这一层街的脚底 y、往下多挪几格
PLACE = [("行李车", 370, -214, 1750, 40), ("吊灯", 700, -170, 1750, 0),
 ("花箱", 300, 190, 1590, 22), ("石柱", 1790, -70, 1590, 0), ("绒绳", 1010, 186, 1590, 14), ("棕榈", 1500, -190, 1590, 10),
 ("棕榈", 820, -170, 1170, 24), ("花箱", 1010, 176, 1170, 18),
 ("棚沿", 1020, -170, 1380, 0), ("花箱", 1210, 200, 1380, 16), ("吊灯", 1500, 180, 1380, 0),
 ("树篱", 1610, -176, 1190, 4), ("石瓶", 1900, 196, 1190, 44), ("树篱", 2330, -190, 1190, 4), ("石瓶", 2380, 206, 1190, 30), ("树篱", 2700, 150, 1190, 4), ("石瓶", 3090, -200, 1190, 40),
 ("树篱", 2330, -176, 1040, -4), ("石瓶", 2590, 200, 1040, 40),
 ("棚沿", 3440, 200, 1350, 0), ("石柱", 3680, -196, 1350, 0), ("绒绳", 3880, 190, 1350, 14), ("棕榈", 4120, -180, 1350, 14),
 ("棕榈", 3420, -186, 1170, 14), ("吊灯", 3760, 60, 1170, 0), ("石瓶", 4080, 196, 1170, 40), ("花箱", 3560, -186, 985, 20), ("石瓶", 3960, 204, 800, 44),
 ("棕榈", 4440, -196, 1230, 18), ("绒绳", 4480, 196, 1450, 16), ("花箱", 4420, -176, 1045, 24),
 ("石柱", 1960, -200, 1630, 0), ("金条车", 2360, 196, 1630, 36), ("吊灯", 2690, -186, 1630, 0),
 ("石柱", 3110, 196, 1590, 0), ("铜锅", 3440, 178, 1590, 0), ("行李车", 3760, -196, 1590, 52), ("吊灯", 4060, 196, 1590, 0)]
def spot(name, x, dx, y, up, im_h):
    top = y - 203; return x + dx, (top - 30 if name in HANG else top - 14 if name == "石柱" else top + 270 + 14 - im_h) + up
